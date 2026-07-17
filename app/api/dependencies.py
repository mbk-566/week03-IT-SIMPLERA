from fastapi import Request
from sqlalchemy.orm import Session
from app.database.db import SessionLocal
from typing import Generator

def get_db() -> Generator[Session, None, None]:
    """
    FastAPI dependency injection to yield a database session.
    Closes the session after request lifecycle ends.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_client_ip(request: Request) -> str:
    """Helper dependency to resolve real client IP address from request headers."""
    if request.headers.get("x-forwarded-for"):
        return request.headers.get("x-forwarded-for").split(",")[0].strip()
    return request.client.host if request.client else "127.0.0.1"
