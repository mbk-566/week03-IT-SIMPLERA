import os
import logging
from logging.handlers import RotatingFileHandler
from app.core.config import settings

def setup_logging():
    """
    Initializes rotating file loggers for different application concerns:
    - application.log (General app events)
    - api.log (HTTP requests & performance)
    - errors.log (Exceptions and stacktraces)
    - predictions.log (Audit logs of model inputs and outputs)
    """
    # Create logs directory
    os.makedirs(settings.LOGS_DIR, exist_ok=True)
    
    # Common formatters
    standard_formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s [%(name)s:%(lineno)d] - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    prediction_formatter = logging.Formatter(
        '[%(asctime)s] %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 1. Root/Application Logger (General events)
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    
    app_handler = RotatingFileHandler(
        os.path.join(settings.LOGS_DIR, "application.log"),
        maxBytes=10 * 1024 * 1024, # 10 MB
        backupCount=5,
        encoding='utf-8'
    )
    app_handler.setFormatter(standard_formatter)
    app_handler.setLevel(logging.INFO)
    root_logger.addHandler(app_handler)
    
    # Add stream handler for console outputs in development
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(standard_formatter)
    console_handler.setLevel(logging.INFO)
    root_logger.addHandler(console_handler)
    
    # 2. Errors Logger (Only WARNING and above)
    error_handler = RotatingFileHandler(
        os.path.join(settings.LOGS_DIR, "errors.log"),
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding='utf-8'
    )
    error_handler.setFormatter(standard_formatter)
    error_handler.setLevel(logging.WARNING)
    root_logger.addHandler(error_handler)
    
    # 3. API Http Traffic Logger
    api_logger = logging.getLogger("api_traffic")
    api_logger.setLevel(logging.INFO)
    api_logger.propagate = False # Do not dump to root/console to keep logs clean
    
    api_handler = RotatingFileHandler(
        os.path.join(settings.LOGS_DIR, "api.log"),
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding='utf-8'
    )
    api_handler.setFormatter(standard_formatter)
    api_logger.addHandler(api_handler)
    
    # 4. Predictions Telemetry Logger
    predictions_logger = logging.getLogger("predictions_audit")
    predictions_logger.setLevel(logging.INFO)
    predictions_logger.propagate = False
    
    pred_handler = RotatingFileHandler(
        os.path.join(settings.LOGS_DIR, "predictions.log"),
        maxBytes=10 * 1024 * 1024,
        backupCount=5,
        encoding='utf-8'
    )
    pred_handler.setFormatter(prediction_formatter)
    predictions_logger.addHandler(pred_handler)
    
    logging.info("Logging infrastructure initialized successfully.")

# Get logger functions for easy import
def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)

def get_api_logger() -> logging.Logger:
    return logging.getLogger("api_traffic")

def get_predictions_logger() -> logging.Logger:
    return logging.getLogger("predictions_audit")
