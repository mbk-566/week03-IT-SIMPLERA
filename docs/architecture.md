# Platform Architecture & Developer Guide

## 1. Clean Architecture Design
This project is refactored into a clean production architecture, separating concern layers (Core configuration, Database entity schema, Machine Learning pipeline, and API router) to ensure maintainability, testing isolation, and robust deployment.

### Request Flow Diagram
```mermaid
graph TD
    Client[Web Browser / API Client] -->|HTTP Request| Middleware[Security Middlewares]
    Middleware -->|Rate Limit & Header Checks| Router[FastAPI Routers]
    Router -->|Pydantic Validation| InputModel[Pydantic Input Schema]
    Router -->|Service Request| Service[Model Inference Service]
    Service -->|Run Prediction| MLPipeline[Unified Scikit-Learn Pipeline]
    MLPipeline -->|1. Encoding| Encoder[SteelDataEncoder]
    Encoder -->|2. Scaling| Scaler[StandardScaler]
    Scaler -->|3. Dimension Reduction| PCA[PCA Transformer]
    PCA -->|4. Prediction| RF[RandomForestRegressor]
    Service -->|Success Response| Router
    Service -->|Audit Log| Telemetry[predictions.log]
    Router -->|Insert Log Record| Repository[History Repository]
    Repository -->|Write DB Session| SQLite[(SQLite Database)]
    Router -->|Render Template / JSON| Client
```

---

## 2. Directory Mappings
* **`app/core/`**: Central configuration, sliding-window rate limit counters, text input XSS sanitizers, and rotating file logging setup.
* **`app/database/`**: SQLAlchemy SQLite connection setup, database history entity model, and Pydantic request validator schemas.
* **`app/repositories/`**: History Repository class isolating database queries.
* **`app/services/`**: Model Inference Service handling caching of Scikit-Learn Pipeline objects, execution stopwatches, and prediction logs writing.
* **`app/ml/`**: Preprocessing encoder class, PCA plot generators, and model training orchestration scripts.
* **`app/api/`**: Middleware stack and API routes grouped by logic router files.
* **`templates/` & `static/`**: Clean HTML files and static css/js assets forming the Vercel-like glassmorphic frontend UI.
* **`tests/`**: Unit, integration, database, and pipeline tests.

---

## 3. Configuration Management
The system loads configurations dynamically via the `app/core/config.py` module. Environment variables can be defined in a `.env` file at the root:

```ini
# .env Example
PROJECT_NAME="Enterprise Energy AI Platform"
DATABASE_URL="sqlite:///E:/Week 3 IT Simplera/database.db"
RATE_LIMIT_PER_MIN=60
DEBUG=False
```

If no `.env` file exists, the system automatically falls back to default paths matching the workspace folder.
