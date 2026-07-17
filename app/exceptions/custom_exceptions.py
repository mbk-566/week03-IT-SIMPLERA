from fastapi import Request, FastAPI
from fastapi.responses import JSONResponse
from app.core.logging_config import get_logger

logger = get_logger("application")

class EnergyAIException(Exception):
    """Base exception for all platform exceptions."""
    def __init__(self, message: str, status_code: int = 500, detail: str = None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.detail = detail or message

class RateLimitException(EnergyAIException):
    """Exception raised when rate limit is exceeded."""
    def __init__(self, detail: str = "Rate limit exceeded. Please slow down."):
        super().__init__(message="Rate Limit Exceeded", status_code=429, detail=detail)

class DatabaseException(EnergyAIException):
    """Exception raised for database operations failures."""
    def __init__(self, detail: str):
        super().__init__(message="Database Error", status_code=500, detail=detail)

class ModelInferenceException(EnergyAIException):
    """Exception raised when model inference fails."""
    def __init__(self, detail: str):
        super().__init__(message="Model Inference Failure", status_code=500, detail=detail)

class ValidationException(EnergyAIException):
    """Exception raised when custom input validation fails."""
    def __init__(self, detail: str):
        super().__init__(message="Validation Error", status_code=400, detail=detail)

def register_exception_handlers(app: FastAPI) -> None:
    """Registers standard handlers for custom exceptions in a FastAPI application."""
    
    @app.exception_handler(EnergyAIException)
    async def energy_ai_exception_handler(request: Request, exc: EnergyAIException):
        logger.error(f"Platform Exception: {exc.message} - Detail: {exc.detail} (Status: {exc.status_code})")
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": exc.message,
                "detail": exc.detail
            }
        )

    @app.exception_handler(Exception)
    async def global_exception_handler(request: Request, exc: Exception):
        logger.exception(f"Unhandled Exception: {str(exc)}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": "Internal Server Error",
                "detail": "An unexpected error occurred. Please contact the administrator."
            }
        )
