import datetime
from sqlalchemy import Column, Integer, Float, String, DateTime, Text
from app.database.db import Base

class PredictionHistory(Base):
    """
    SQLAlchemy model representing the history of energy predictions
    logged for auditing and dashboard telemetry.
    """
    __tablename__ = "prediction_history"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    model_version = Column(String(50), nullable=False) # 'production' or 'academic'
    inputs_json = Column(Text, nullable=False) # JSON-stringified dictionary of features
    predicted_value = Column(Float, nullable=False) # Predicted energy consumption in kWh
    inference_time_ms = Column(Float, nullable=False) # Stopwatch duration of prediction in ms
    client_ip = Column(String(50), nullable=True) # IP address of user initiating request
    session_id = Column(String(100), nullable=True) # Unique session cookie identifier
