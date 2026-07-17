import csv
import io
import time
import json
from fastapi import APIRouter, Depends, HTTPException, Request, Form
from fastapi.responses import StreamingResponse, HTMLResponse
from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any

from app.api.dependencies import get_db, get_client_ip
from app.database.db import get_db as get_db_context
from app.database.schemas import PredictionInput, PredictionResponse, PredictionHistoryResponse
from app.repositories.history_repo import HistoryRepository
from app.services.inference import inference_service
from app.core.logging_config import get_logger

logger = get_logger("application")
router = APIRouter(prefix="/api/predict", tags=["Inference Engine"])

@router.post("", response_model=PredictionResponse)
def run_single_prediction(
    payload: PredictionInput,
    request: Request,
    model_version: str = "production", # 'production' or 'academic'
    db: Session = Depends(get_db),
    ip_addr: str = Depends(get_client_ip)
) -> PredictionResponse:
    """
    Executes a single prediction request.
    Validates inputs, executes the designated Scikit-Learn Pipeline,
    logs results to the database and returning predicted energy (kWh).
    """
    # Convert alias-populated Pydantic model to a standard dict matching model input names
    raw_inputs = payload.model_dump(by_alias=True)
    
    # Run prediction
    predicted_val, duration_ms = inference_service.predict(model_version, raw_inputs)
    
    # Log to SQLite prediction history database
    HistoryRepository.add_prediction_record(
        db=db,
        model_version=model_version,
        inputs=raw_inputs,
        predicted_value=predicted_val,
        inference_time_ms=duration_ms,
        client_ip=ip_addr
    )
    
    return PredictionResponse(
        predicted_kWh=predicted_val,
        model_version=model_version,
        inference_time_ms=duration_ms,
        timestamp=time.strftime("%Y-%m-%d %H:%M:%S") # will parse automatically into schema datetime
    )

@router.post("/form")
def run_form_prediction(
    request: Request,
    db: Session = Depends(get_db),
    ip_addr: str = Depends(get_client_ip),
    model_version: str = Form("production"),
    lagging_reactive: float = Form(..., alias="Lagging_Current_Reactive.Power_kVarh"),
    leading_reactive: float = Form(..., alias="Leading_Current_Reactive_Power_kVarh"),
    co2: Optional[float] = Form(None, alias="CO2(tCO2)"),
    lagging_pf: float = Form(..., alias="Lagging_Current_Power_Factor"),
    leading_pf: float = Form(..., alias="Leading_Current_Power_Factor"),
    nsm: int = Form(..., alias="NSM"),
    load_type: str = Form(..., alias="Load_Type"),
    day_of_week: str = Form(..., alias="Day_of_week"),
    week_status: str = Form(..., alias="WeekStatus")
):
    """
    Form-endpoint to support standard browser POST submissions.
    Saves results and returns structured HTML response or redirects.
    """
    raw_inputs = {
        "Lagging_Current_Reactive.Power_kVarh": lagging_reactive,
        "Leading_Current_Reactive_Power_kVarh": leading_reactive,
        "CO2(tCO2)": co2 if co2 is not None else 0.0,
        "Lagging_Current_Power_Factor": lagging_pf,
        "Leading_Current_Power_Factor": leading_pf,
        "NSM": nsm,
        "Load_Type": load_type,
        "Day_of_week": day_of_week,
        "WeekStatus": week_status
    }
    
    # Run prediction
    predicted_val, duration_ms = inference_service.predict(model_version, raw_inputs)
    
    # Save to history
    HistoryRepository.add_prediction_record(
        db=db,
        model_version=model_version,
        inputs=raw_inputs,
        predicted_value=predicted_val,
        inference_time_ms=duration_ms,
        client_ip=ip_addr
    )
    
    # Return structured prediction metadata for page insertion
    return {
        "success": True,
        "predicted_value": predicted_val,
        "inference_time_ms": duration_ms,
        "model_version": model_version
    }

@router.get("/history", response_model=List[PredictionHistoryResponse])
def get_history(
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db)
) -> List[PredictionHistoryResponse]:
    """Retrieves paginated list of previous predictions."""
    records = HistoryRepository.get_prediction_history(db, limit=limit, offset=offset)
    
    response = []
    for r in records:
        response.append(PredictionHistoryResponse(
            id=r.id,
            timestamp=r.timestamp,
            model_version=r.model_version,
            inputs=json.loads(r.inputs_json),
            predicted_value=r.predicted_value,
            inference_time_ms=r.inference_time_ms,
            client_ip=r.client_ip,
            session_id=r.session_id
        ))
    return response

@router.post("/clear")
def clear_history(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Deletes all logged prediction history logs from database."""
    HistoryRepository.clear_prediction_history(db)
    return {"success": True, "message": "Prediction history logs cleared successfully."}

@router.get("/export/csv")
def export_history_to_csv(db: Session = Depends(get_db)):
    """Generates and downloads a CSV export file of prediction history logs."""
    records = HistoryRepository.get_prediction_history(db, limit=5000)
    
    # Write into file stream
    stream = io.StringIO()
    writer = csv.writer(stream)
    
    # Headers
    writer.writerow([
        "Record ID", "Timestamp", "Model Version", "Predicted Consumption (kWh)", 
        "Latency (ms)", "Client IP", "Input Features"
    ])
    
    for r in records:
        writer.writerow([
            r.id, r.timestamp.strftime("%Y-%m-%d %H:%M:%S"), r.model_version, 
            r.predicted_value, r.inference_time_ms, r.client_ip or "N/A", r.inputs_json
        ])
        
    response = StreamingResponse(iter([stream.getvalue()]), media_type="text/csv")
    response.headers["Content-Disposition"] = "attachment; filename=energy_prediction_history.csv"
    return response

@router.get("/export/pdf/{record_id}", response_class=HTMLResponse)
def get_printable_report(record_id: int, db: Session = Depends(get_db)):
    """Returns a highly polished print-optimized HTML receipt report for browser saving or printing."""
    # Find record
    from app.database.models import PredictionHistory
    record = db.query(PredictionHistory).filter(PredictionHistory.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Prediction record not found.")
        
    inputs = json.loads(record.inputs_json)
    
    # Build a clean HTML receipt
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Inference Report #{record.id}</title>
        <style>
            body {{ font-family: 'Inter', sans-serif; color: #1f2937; padding: 40px; line-height: 1.5; }}
            .card {{ border: 1px solid #e5e7eb; border-radius: 8px; padding: 24px; max-width: 600px; margin: 0 auto; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1); }}
            .header {{ border-bottom: 2px solid #ef4444; padding-bottom: 12px; margin-bottom: 20px; }}
            .header h1 {{ margin: 0; font-size: 20px; color: #111827; }}
            .header p {{ margin: 4px 0 0 0; color: #6b7280; font-size: 12px; }}
            .value {{ font-size: 32px; font-weight: bold; color: #ef4444; margin: 20px 0; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ padding: 8px; border-bottom: 1px solid #e5e7eb; text-align: left; font-size: 13px; }}
            th {{ color: #4b5563; font-weight: 500; }}
            .footer {{ margin-top: 30px; font-size: 11px; color: #9ca3af; text-align: center; }}
            @media print {{
                body {{ padding: 0; }}
                .card {{ box-shadow: none; border: none; }}
                .btn-print {{ display: none; }}
            }}
            .btn-print {{ display: block; width: 100px; margin: 20px auto 0 auto; padding: 8px 12px; background: #ef4444; color: white; border: none; border-radius: 4px; cursor: pointer; text-align: center; font-weight: 500; }}
        </style>
    </head>
    <body>
        <div class="card">
            <div class="header">
                <h1>ENERGY INFERENCE REPORT</h1>
                <p>Generated on {record.timestamp.strftime("%Y-%m-%d %H:%M:%S")} | ID: #{record.id}</p>
            </div>
            <div>Model Running Mode: <strong>{record.model_version.upper()}</strong></div>
            <div class="value">{record.predicted_value:.3f} kWh</div>
            <div>Inference Execution Time: <strong>{record.inference_time_ms:.2f} ms</strong></div>
            
            <h3>Input Parameter Diagnostics</h3>
            <table>
                <thead>
                    <tr><th>Parameter Name</th><th>Value</th></tr>
                </thead>
                <tbody>
    """
    for k, v in inputs.items():
        html_content += f"<tr><td>{k}</td><td>{v}</td></tr>"
        
    html_content += """
                </tbody>
            </table>
            <div class="footer">
                Enterprise Energy AI Platform. Telemetry audited by system.
            </div>
        </div>
        <button class="btn-print" onclick="window.print()">Print Report</button>
    </body>
    </html>
    """
    return html_content
