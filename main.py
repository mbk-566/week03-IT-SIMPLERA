import os
from fastapi import FastAPI, Request, Depends
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging_config import setup_logging, get_logger
from app.exceptions.custom_exceptions import register_exception_handlers
from app.database.db import init_db
from app.api.dependencies import get_db
from app.api.middleware import RateLimitingMiddleware, SecurityHeadersMiddleware, APILoggingMiddleware
from app.repositories.history_repo import HistoryRepository

# 1. Setup Logging (Must run before initializing loggers)
setup_logging()
logger = get_logger("application")

# 2. Initialize database tables
init_db()

# 3. Create FastAPI app
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="Enterprise Energy Forecasting & Analytics Platform using ML & PCA",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# 4. Configure Middlewares
# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom Middlewares (API telemetry logging, cybersecurity headers, sliding-window rate limit)
app.add_middleware(APILoggingMiddleware)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RateLimitingMiddleware)

# Register Custom Exception Handlers
register_exception_handlers(app)

# 5. Static files & Jinja Templates configuration
templates_path = os.path.join(os.path.dirname(__file__), "templates")
static_path = os.path.join(os.path.dirname(__file__), "static")

# Create directories if missing
os.makedirs(templates_path, exist_ok=True)
os.makedirs(static_path, exist_ok=True)

app.mount("/static", StaticFiles(directory=static_path), name="static")
templates = Jinja2Templates(directory=templates_path)

# 6. Import and Mount API Routers
from app.api.routers import predict, dashboard, system

app.include_router(predict.router)
app.include_router(dashboard.router)
app.include_router(system.router)

# 7. HTML Template Page Routes
@app.get("/", response_class=HTMLResponse)
def index_page(request: Request):
    """Renders the Home Landing Page."""
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "title": "Enterprise Energy AI - Home Overview"}
    )

@app.get("/dashboard", response_class=HTMLResponse)
def dashboard_page(request: Request):
    """Renders the Telemetry Dashboard page."""
    return templates.TemplateResponse(
        "dashboard.html",
        {"request": request, "title": "Analytics Dashboard - Enterprise Energy AI"}
    )

@app.get("/predict", response_class=HTMLResponse)
def prediction_page(request: Request, db: Session = Depends(get_db)):
    """Renders the Interactive Prediction Panel page."""
    recent_history = []
    try:
        import json
        records = HistoryRepository.get_prediction_history(db, limit=10)
        for r in records:
            recent_history.append({
                "id": r.id,
                "timestamp": r.timestamp.strftime("%H:%M:%S (%d %b)"),
                "model_version": r.model_version,
                "predicted_value": round(r.predicted_value, 3),
                "inference_time_ms": round(r.inference_time_ms, 2),
                "inputs": json.loads(r.inputs_json)
            })
    except Exception as e:
        logger.error(f"Failed to fetch recent history for page render: {str(e)}")
        
    return templates.TemplateResponse(
        "predict.html",
        {
            "request": request, 
            "title": "Predictor Terminal - Enterprise Energy AI",
            "history": recent_history
        }
    )

@app.get("/analytics", response_class=HTMLResponse)
def analytics_page(request: Request):
    """Renders the PCA Analytics & loading metrics visualization page."""
    return templates.TemplateResponse(
        "analytics.html",
        {"request": request, "title": "PCA Loadings Analytics - Enterprise Energy AI"}
    )

@app.get("/history", response_class=HTMLResponse)
def history_page(request: Request):
    """Renders the full paginated prediction logs list page."""
    return templates.TemplateResponse(
        "history.html",
        {"request": request, "title": "Predictions Audit Trail - Enterprise Energy AI"}
    )

@app.get("/health", response_class=HTMLResponse)
def health_page(request: Request):
    """Renders the Vercel-style System Health monitor status page."""
    return templates.TemplateResponse(
        "health.html",
        {"request": request, "title": "Systems Status Health - Enterprise Energy AI"}
    )

@app.get("/about", response_class=HTMLResponse)
def about_page(request: Request):
    """Renders the research background documentation and details page."""
    return templates.TemplateResponse(
        "about.html",
        {"request": request, "title": "About - Enterprise Energy AI"}
    )

# 8. HTML Global Exception Views Registering
@app.exception_handler(404)
async def custom_404_handler(request: Request, exc):
    return templates.TemplateResponse("404.html", {"request": request, "title": "404 - Not Found"}, status_code=404)

@app.exception_handler(500)
async def custom_500_handler(request: Request, exc):
    return templates.TemplateResponse("500.html", {"request": request, "title": "500 - Server Error"}, status_code=500)

logger.info("FastAPI Application fully loaded and ready to serve requests.")
