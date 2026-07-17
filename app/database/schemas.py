import datetime
from pydantic import BaseModel, Field, field_validator
from typing import Optional, Dict, Any, List

class PredictionInput(BaseModel):
    """
    Pydantic schema to validate client prediction requests.
    Supports aliases to match the original raw dataset column names exactly.
    """
    Lagging_Current_Reactive_Power_kVarh: float = Field(
        ..., 
        alias="Lagging_Current_Reactive.Power_kVarh", 
        description="Lagging Current Reactive Power (kVarh)",
        ge=0.0
    )
    Leading_Current_Reactive_Power_kVarh: float = Field(
        ..., 
        alias="Leading_Current_Reactive_Power_kVarh", 
        description="Leading Current Reactive Power (kVarh)",
        ge=0.0
    )
    CO2_tCO2: Optional[float] = Field(
        None, 
        alias="CO2(tCO2)", 
        description="CO2 emissions (tCO2). Only utilized in academic mode.",
        ge=0.0
    )
    Lagging_Current_Power_Factor: float = Field(
        ..., 
        alias="Lagging_Current_Power_Factor", 
        description="Lagging Current Power Factor (%)",
        ge=0.0, 
        le=100.0
    )
    Leading_Current_Power_Factor: float = Field(
        ..., 
        alias="Leading_Current_Power_Factor", 
        description="Leading Current Power Factor (%)",
        ge=0.0, 
        le=100.0
    )
    NSM: int = Field(
        ..., 
        alias="NSM", 
        description="Number of Seconds from Midnight",
        ge=0, 
        le=86400
    )
    Load_Type: str = Field(
        ..., 
        alias="Load_Type", 
        description="Load Type category"
    )
    Day_of_week: str = Field(
        ..., 
        alias="Day_of_week", 
        description="Day of the week name"
    )
    WeekStatus: str = Field(
        ..., 
        alias="WeekStatus", 
        description="Status of the week (Weekday/Weekend)"
    )

    # Validate enums
    @field_validator("Load_Type")
    @classmethod
    def validate_load_type(cls, v: str) -> str:
        valid = ["Light_Load", "Medium_Load", "Maximum_Load"]
        val_clean = v.strip()
        # Case-insensitive check, but return standardized version
        for option in valid:
            if option.lower() == val_clean.lower():
                return option
        raise ValueError(f"Load_Type must be one of {valid}")

    @field_validator("Day_of_week")
    @classmethod
    def validate_day_of_week(cls, v: str) -> str:
        valid = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        val_clean = v.strip()
        for option in valid:
            if option.lower() == val_clean.lower():
                return option
        raise ValueError(f"Day_of_week must be one of {valid}")

    @field_validator("WeekStatus")
    @classmethod
    def validate_week_status(cls, v: str) -> str:
        valid = ["Weekday", "Weekend"]
        val_clean = v.strip()
        for option in valid:
            if option.lower() == val_clean.lower():
                return option
        raise ValueError(f"WeekStatus must be one of {valid}")

    # Allow loading via field names as well as aliases
    model_config = {
        "populate_by_name": True,
        "json_schema_extra": {
            "example": {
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
        }
    }

class PredictionResponse(BaseModel):
    """Schema returned after a successful single prediction."""
    success: bool = True
    predicted_kWh: float
    model_version: str
    inference_time_ms: float
    timestamp: datetime.datetime

class PredictionHistoryResponse(BaseModel):
    """Schema for returning logged prediction records."""
    id: int
    timestamp: datetime.datetime
    model_version: str
    inputs: Dict[str, Any]
    predicted_value: float
    inference_time_ms: float
    client_ip: Optional[str]
    session_id: Optional[str]

    model_config = {
        "from_attributes": True
    }
