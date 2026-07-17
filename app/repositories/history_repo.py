import json
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Dict, Any, Optional
from app.database.models import PredictionHistory
from app.core.logging_config import get_logger

logger = get_logger("application")

class HistoryRepository:
    """
    Data Repository for prediction logs.
    Handles all CRUD interactions with SQLite for inference tracking.
    """
    @staticmethod
    def add_prediction_record(
        db: Session,
        model_version: str,
        inputs: Dict[str, Any],
        predicted_value: float,
        inference_time_ms: float,
        client_ip: Optional[str] = None,
        session_id: Optional[str] = None
    ) -> PredictionHistory:
        """Saves a new inference query and result to history."""
        try:
            record = PredictionHistory(
                model_version=model_version,
                inputs_json=json.dumps(inputs),
                predicted_value=predicted_value,
                inference_time_ms=inference_time_ms,
                client_ip=client_ip,
                session_id=session_id
            )
            db.add(record)
            db.commit()
            db.refresh(record)
            return record
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to write prediction record to database: {str(e)}")
            raise

    @staticmethod
    def get_prediction_history(
        db: Session, 
        limit: int = 100, 
        offset: int = 0
    ) -> List[PredictionHistory]:
        """Fetches paginated list of predictions ordered by latest timestamp first."""
        return db.query(PredictionHistory)\
                 .order_by(desc(PredictionHistory.timestamp))\
                 .offset(offset)\
                 .limit(limit)\
                 .all()

    @staticmethod
    def get_predictions_count(db: Session) -> int:
        """Returns the total number of prediction records logged."""
        return db.query(PredictionHistory).count()

    @staticmethod
    def clear_prediction_history(db: Session) -> None:
        """Truncates all records from the prediction history table."""
        try:
            db.query(PredictionHistory).delete()
            db.commit()
            logger.info("Prediction history database cleared successfully.")
        except Exception as e:
            db.rollback()
            logger.error(f"Failed to clear prediction history: {str(e)}")
            raise

