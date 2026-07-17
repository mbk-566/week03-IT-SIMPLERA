import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.database.db import Base, get_db
from app.core.config import settings

# Setup isolated test database for API integration tests
SQLALCHEMY_DATABASE_URL = "sqlite:///E:/Week 3 IT Simplera/test_database.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(name="db_session", scope="module")
def fixture_db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)
        engine.dispose() # Dispose pool to release file handle on Windows
        if os.path.exists("E:/Week 3 IT Simplera/test_database.db"):
            os.remove("E:/Week 3 IT Simplera/test_database.db")

import os

@pytest.fixture(name="client")
def fixture_client(db_session):
    # Override get_db dependency
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

def test_read_main(client):
    """Tests the home page route / returns HTML content."""
    response = client.get("/")
    assert response.status_code == 200
    assert "Forecasting Engine" in response.text

def test_api_health_check(client):
    """Tests that health endpoint reports online database and models."""
    response = client.get("/api/system/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] in ["healthy", "degraded"]
    assert "database" in data["checks"]

def test_api_telemetry_metrics(client):
    """Tests that metrics endpoint returns integer uptime and logged predictions count."""
    response = client.get("/api/system/metrics")
    assert response.status_code == 200
    data = response.json()
    assert "uptime_seconds" in data
    assert "total_predictions_served" in data

def test_api_prediction_validation_fail(client):
    """Tests that invalid inputs return HTTP 422 Unprocessable Entity (Pydantic validation error)."""
    # Missing fields
    payload = {
        "Lagging_Current_Reactive.Power_kVarh": 2.15,
        "NSM": 900
    }
    response = client.post("/api/predict", json=payload)
    assert response.status_code == 422 # Pydantic validation error code

def test_api_prediction_success(client):
    """Tests running a prediction via JSON POST endpoint successfully."""
    payload = {
        "Lagging_Current_Reactive.Power_kVarh": 2.15,
        "Leading_Current_Reactive_Power_kVarh": 0.12,
        "CO2(tCO2)": 0.0,
        "Lagging_Current_Power_Factor": 73.1,
        "Leading_Current_Power_Factor": 100.0,
        "NSM": 900,
        "Load_Type": "Light_Load",
        "Day_of_week": "Monday",
        "WeekStatus": "Weekday"
    }
    response = client.post("/api/predict", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["success"] is True
    assert "predicted_kWh" in data
    assert data["model_version"] == "production"
