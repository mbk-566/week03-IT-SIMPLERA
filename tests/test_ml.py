import os
import pytest
import numpy as np
import pandas as pd
from app.ml.pipeline import SteelDataEncoder, build_energy_pipeline, load_pipeline
from app.core.config import settings

def test_steel_data_encoder_columns():
    """Tests that the custom SteelDataEncoder outputs correct shapes and columns."""
    encoder_prod = SteelDataEncoder(is_production=True)
    encoder_acad = SteelDataEncoder(is_production=False)
    
    # 18 columns in academic, 17 columns in production
    assert len(encoder_prod.feature_columns_) == 17
    assert len(encoder_acad.feature_columns_) == 18
    assert "CO2(tCO2)" in encoder_acad.feature_columns_
    assert "CO2(tCO2)" not in encoder_prod.feature_columns_

def test_steel_data_encoder_transform():
    """Tests that input dictionaries are correctly one-hot encoded."""
    encoder = SteelDataEncoder(is_production=True)
    raw_input = {
        "Lagging_Current_Reactive.Power_kVarh": 2.15,
        "Leading_Current_Reactive_Power_kVarh": 0.12,
        "Lagging_Current_Power_Factor": 73.1,
        "Leading_Current_Power_Factor": 100.0,
        "NSM": 900,
        "Load_Type": "Light_Load",
        "Day_of_week": "Monday",
        "WeekStatus": "Weekday"
    }
    
    encoded = encoder.transform(raw_input)
    # Check shape: 1 row, 17 features
    assert encoded.shape == (1, 17)
    
    # Check numeric values matching input
    assert encoded[0][0] == 2.15
    assert encoded[0][1] == 0.12
    assert encoded[0][4] == 900
    
    # Check one-hot values
    # Load_Type_Light_Load is the 6th feature (5 numeric index offsets)
    # Let's find Load_Type_Light_Load index
    light_load_idx = encoder.feature_columns_.index("Load_Type_Light_Load")
    assert encoded[0][light_load_idx] == 1
    
    # Load_Type_Medium_Load should be 0
    medium_load_idx = encoder.feature_columns_.index("Load_Type_Medium_Load")
    assert encoded[0][medium_load_idx] == 0

def test_model_pipeline_loading():
    """Verifies that saved pipeline models exist and load correctly."""
    assert os.path.exists(settings.PRODUCTION_MODEL_PATH)
    assert os.path.exists(settings.ACADEMIC_MODEL_PATH)
    
    pipeline = load_pipeline(settings.PRODUCTION_MODEL_PATH)
    assert pipeline is not None
    assert len(pipeline.steps) == 4 # Encoder -> Scaler -> PCA -> Model
