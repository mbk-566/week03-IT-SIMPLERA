import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.db import Base
from app.database.models import PredictionHistory
from app.repositories.history_repo import HistoryRepository

# In-memory SQLite for isolated database testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

@pytest.fixture(name="db_session")
def fixture_db_session():
    """Sets up an in-memory SQLite database session for unit testing."""
    engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)

def test_add_prediction_record(db_session):
    """Tests writing a prediction audit entry to the database."""
    inputs = {"Lagging_Current_Power_Factor": 80.0, "NSM": 3600, "Load_Type": "Medium_Load"}
    
    record = HistoryRepository.add_prediction_record(
        db=db_session,
        model_version="production",
        inputs=inputs,
        predicted_value=45.28,
        inference_time_ms=0.08,
        client_ip="127.0.0.1"
    )
    
    assert record.id is not None
    assert record.model_version == "production"
    assert record.predicted_value == 45.28
    assert record.client_ip == "127.0.0.1"
    
    # Read back check
    db_record = db_session.query(PredictionHistory).filter(PredictionHistory.id == record.id).first()
    assert db_record is not None
    assert db_record.predicted_value == 45.28

def test_clear_prediction_history(db_session):
    """Tests clearing the logged predictions database."""
    # Write a test record
    inputs = {"Lagging_Current_Power_Factor": 80.0}
    HistoryRepository.add_prediction_record(
        db=db_session,
        model_version="production",
        inputs=inputs,
        predicted_value=12.0,
        inference_time_ms=0.1
    )
    
    # Assert counts
    assert HistoryRepository.get_predictions_count(db_session) == 1
    
    # Truncate
    HistoryRepository.clear_prediction_history(db_session)
    
    # Assert wiped
    assert HistoryRepository.get_predictions_count(db_session) == 0
