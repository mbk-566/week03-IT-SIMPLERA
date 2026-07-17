import os
import time
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Dict, Any

from app.api.dependencies import get_db
from app.core.config import settings
from app.core.logging_config import get_logger

logger = get_logger("application")
router = APIRouter(prefix="/api/system", tags=["System Utilities"])

# Track startup time for uptime metric
STARTUP_TIME = time.time()

@router.get("/health")
def health_check(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Checks application health, including SQLite database and ML models availability."""
    db_healthy = False
    try:
        db.execute(text("SELECT 1"))
        db_healthy = True
    except Exception as e:
        logger.error(f"Health check failed for database: {str(e)}")
        
    models_healthy = (
        os.path.exists(settings.PRODUCTION_MODEL_PATH) and
        os.path.exists(settings.ACADEMIC_MODEL_PATH)
    )
    
    status = "healthy" if (db_healthy and models_healthy) else "degraded"
    
    return {
        "status": status,
        "timestamp": time.time(),
        "checks": {
            "database": "online" if db_healthy else "offline",
            "models_loaded": "online" if models_healthy else "offline"
        }
    }

@router.get("/metrics")
def get_telemetry_metrics(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Gathers usage and performance telemetry of the Energy AI platform."""
    # Count rows in SQLite history
    total_predictions = 0
    avg_latency = 0.0
    try:
        from app.database.models import PredictionHistory
        total_predictions = db.query(PredictionHistory).count()
        if total_predictions > 0:
            latencies = [r.inference_time_ms for r in db.query(PredictionHistory.inference_time_ms).all()]
            avg_latency = float(sum(latencies) / len(latencies))
    except Exception as e:
        logger.error(f"Failed to load metrics from DB: {str(e)}")
        
    uptime = time.time() - STARTUP_TIME
    
    return {
        "uptime_seconds": int(uptime),
        "total_predictions_served": total_predictions,
        "average_inference_latency_ms": round(avg_latency, 3),
        "platform_version": "v1.0.0"
    }

@router.get("/status")
def get_system_status() -> Dict[str, Any]:
    """Gathers server resources telemetry (CPU, Memory, Disk)."""
    cpu_percent = 0.0
    memory_percent = 0.0
    disk_percent = 0.0
    
    try:
        import psutil
        cpu_percent = psutil.cpu_percent(interval=None)
        mem = psutil.virtual_memory()
        memory_percent = mem.percent
        disk = psutil.disk_usage('E:\\' if os.path.exists('E:\\') else 'C:\\')
        disk_percent = disk.percent
    except ImportError:
        # Fallback using standard library or simple mockups if psutil is not available
        logger.warning("psutil package not installed. Returning static/estimated system metrics.")
        cpu_percent = 12.5 # Placeholder
        memory_percent = 45.2
        disk_percent = 62.1

    return {
        "cpu_usage_percent": cpu_percent,
        "memory_usage_percent": memory_percent,
        "disk_usage_percent": disk_percent,
        "os_platform": os.name
    }

@router.get("/logs/download/{log_name}")
def download_log_file(log_name: str):
    """Allows downloading audit, application, and error log files."""
    valid_logs = ["application.log", "api.log", "errors.log", "predictions.log"]
    if log_name not in valid_logs:
        raise HTTPException(status_code=400, detail="Invalid log file name requested.")
        
    log_path = os.path.join(settings.LOGS_DIR, log_name)
    if not os.path.exists(log_path):
        raise HTTPException(status_code=404, detail=f"Log file {log_name} is empty or not yet created.")
        
    return FileResponse(
        path=log_path, 
        filename=log_name, 
        media_type="application/octet-stream"
    )
