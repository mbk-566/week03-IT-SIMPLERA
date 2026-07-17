from fastapi import Request, Response
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from app.core.security import limiter
from app.core.logging_config import get_api_logger
import time

api_logger = get_api_logger()

class RateLimitingMiddleware(BaseHTTPMiddleware):
    """Middleware enforcing IP-based sliding-window rate limiting on all API routes."""
    async def dispatch(self, request: Request, call_next):
        # Allow documentation and templates without strict rate limits
        path = request.url.path
        if path.startswith("/static") or path in ["/docs", "/redoc", "/openapi.json"]:
            return await call_next(request)
            
        # Get client IP
        client_ip = request.client.host if request.client else "127.0.0.1"
        
        # Enforce rate limit
        allowed, remaining = limiter.is_allowed(client_ip)
        if not allowed:
            api_logger.warning(f"Rate limit exceeded for IP: {client_ip} on path: {path}")
            return JSONResponse(
                status_code=429,
                content={
                    "success": False,
                    "error": "Too Many Requests",
                    "detail": "Rate limit exceeded. Please limit requests to 60 per minute."
                },
                headers={"Retry-After": "60"}
            )
            
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(limiter.limit)
        response.headers["X-RateLimit-Remaining"] = str(remaining)
        return response

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Middleware injecting strict security headers to prevent Clickjacking, XSS, and sniff attacks."""
    async def dispatch(self, request: Request, call_next):
        response: Response = await call_next(request)
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-XSS-Protection"] = "1; mode=block"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "img-src 'self' data:; "
            "frame-ancestors 'none';"
        )
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        return response

class APILoggingMiddleware(BaseHTTPMiddleware):
    """Middleware logging HTTP request routing, latency, and status codes."""
    async def dispatch(self, request: Request, call_next):
        start_time = time.perf_counter()
        
        response = await call_next(request)
        
        latency = (time.perf_counter() - start_time) * 1000
        client_ip = request.client.host if request.client else "127.0.0.1"
        
        api_logger.info(
            f"IP: {client_ip} | Method: {request.method} | Path: {request.url.path} | "
            f"Status: {response.status_code} | Latency: {latency:.2f}ms"
        )
        return response
