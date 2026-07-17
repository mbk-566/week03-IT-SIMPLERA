import os
from typing import List
from pydantic import Field

try:
    from pydantic_settings import BaseSettings, SettingsConfigDict
except ImportError:
    # Fallback to standard pydantic if pydantic-settings isn't installed
    from pydantic import BaseSettings
    class SettingsConfigDict:
        def __init__(self, *args, **kwargs): pass

class Settings(BaseSettings):
    """
    Application settings and environment configuration.
    Reads values from environment variables or .env file with default fallbacks.
    """
    # Project Info
    PROJECT_NAME: str = "Enterprise Energy AI Platform"
    API_V1_STR: str = "/api/v1"
    
    # Security
    ALLOWED_HOSTS: str = "*"
    # Convert comma separated string to list of origins
    CORS_ORIGINS: List[str] = ["*"]
    
    # Rate Limiting
    RATE_LIMIT_PER_MIN: int = 60
    
    # Database
    DATABASE_URL: str = "sqlite:///E:/Week 3 IT Simplera/database.db"
    
    # Model Paths
    PRODUCTION_MODEL_PATH: str = "E:/Week 3 IT Simplera/models/production_model.joblib"
    ACADEMIC_MODEL_PATH: str = "E:/Week 3 IT Simplera/models/academic_model.joblib"
    METRICS_SUMMARY_PATH: str = "E:/Week 3 IT Simplera/models/metrics_summary.json"
    DATASET_PATH: str = "E:/Week 3 IT Simplera/Week 2 (DataSet).xlsx"
    
    # Logging Directories
    LOGS_DIR: str = "E:/Week 3 IT Simplera/logs"
    
    # App State
    DEBUG: bool = False
    
    # Config dict for newer Pydantic V2
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore"
    }

# Instantiate settings
settings = Settings()
