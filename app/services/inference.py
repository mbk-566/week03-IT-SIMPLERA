import time
import json
import os
from typing import Dict, Any, Tuple
import pandas as pd
from app.core.config import settings
from app.core.logging_config import get_logger, get_predictions_logger
from app.exceptions.custom_exceptions import ModelInferenceException
from app.ml.pipeline import load_pipeline

logger = get_logger("application")
pred_audit_logger = get_predictions_logger()

class ModelInferenceService:
    """
    Service layer handling ML inference.
    Loads and caches pipelines from disk and runs predictions.
    """
    def __init__(self):
        self._models = {}

    def get_model(self, model_version: str):
        """Loads and caches the requested model pipeline (Academic or Production)."""
        if model_version not in self._models:
            model_path = (
                settings.PRODUCTION_MODEL_PATH 
                if model_version == "production" 
                else settings.ACADEMIC_MODEL_PATH
            )
            
            if not os.path.exists(model_path):
                logger.error(f"Inference Model file not found at: {model_path}")
                raise ModelInferenceException(f"Pipeline model '{model_version}' not found on disk.")
                
            try:
                logger.info(f"Loading {model_version} model pipeline from disk...")
                self._models[model_version] = load_pipeline(model_path)
                logger.info(f"{model_version} model pipeline loaded successfully.")
            except Exception as e:
                logger.exception(f"Error loading {model_version} pipeline:")
                raise ModelInferenceException(f"Failed to load pipeline model '{model_version}': {str(e)}")
                
        return self._models[model_version]

    def predict(self, model_version: str, raw_input: Dict[str, Any]) -> Tuple[float, float]:
        """
        Runs energy prediction for a single row of input.
        Returns:
            Tuple[float, float]: (Predicted kWh consumption, Inference speed in ms)
        """
        pipeline = self.get_model(model_version)
        
        # Prepare inputs as DataFrame
        df_input = pd.DataFrame([raw_input])
        
        # Drop CO2 from inputs if running in production mode
        if model_version == "production" and "CO2(tCO2)" in df_input.columns:
            df_input = df_input.drop(columns=["CO2(tCO2)"])
            
        t_start = time.perf_counter()
        try:
            # The custom SteelDataEncoder inside our pipeline handles encoding, scaling, and PCA!
            prediction_array = pipeline.predict(df_input)
            predicted_value = float(prediction_array[0])
        except Exception as e:
            logger.exception(f"Inference error in model '{model_version}':")
            raise ModelInferenceException(f"Model prediction failed: {str(e)}")
            
        duration_ms = (time.perf_counter() - t_start) * 1000
        
        # 3. Telemetry Log to logs/predictions.log (JSON format for analytics ingestion)
        log_payload = {
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "model_version": model_version,
            "inputs": raw_input,
            "prediction_kWh": predicted_value,
            "latency_ms": duration_ms
        }
        pred_audit_logger.info(json.dumps(log_payload))
        
        return predicted_value, duration_ms

# Singleton instance
inference_service = ModelInferenceService()
