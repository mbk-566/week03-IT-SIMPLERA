# Enterprise Energy AI Platform ⚡

[![Build Status](https://img.shields.io/badge/Build-passing-emerald.svg)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0-indigo.svg)]()
[![Python](https://img.shields.io/badge/Python-3.11-blue.svg)]()
[![License](https://img.shields.io/badge/License-MIT-purple.svg)]()
[![PCA Dimensions](https://img.shields.io/badge/PCA_Features-18_to_10-rose.svg)]()

The **Enterprise Energy AI Platform** is an enterprise-grade SaaS forecasting and analytics system built for the steel manufacturing industry. It runs optimized Scikit-Learn Random Forest regression models aligned with Principal Component Analysis (PCA) to predict electricity consumption (kWh) based on power factors, reactive currents, and scheduling characteristics.

---

## 📖 Table of Contents
1. [Platform Architecture](#platform-architecture)
2. [Target Leakage Resolution (CO₂ emissions)](#target-leakage-resolution)
3. [PCA & Dimensionality Reduction Insights](#pca--dimensionality-reduction-insights)
4. [Quick Start & Installation](#quick-start--installation)
5. [FastAPI Endpoints Mappings](#fastapi-endpoints-mappings)
6. [SaaS Glassmorphic User Interface](#saas-glassmorphic-user-interface)
7. [Testing & Verification](#testing--verification)
8. [Docker & Cloud Deployments](#docker--cloud-deployments)
9. [Developer Interview Q&A](#developer-interview-qa)

---

## 🏛️ Platform Architecture
This platform is built using **Clean Architecture** principles, enforcing a strict separation of concerns between data parsing, business services, database records, and API routes.

```text
E:\Week 3 IT Simplera\
├── app/
│   ├── main.py              # FastAPI app setup, middlewares, template views
│   ├── api/
│   │   ├── middleware.py    # IP rate limiter, security headers, access logger
│   │   ├── dependencies.py  # Thread-safe DB sessions & IP resolution
│   │   └── routers/
│   │       ├── dashboard.py # Overview statistics & telemetry compiler
│   │       ├── predict.py   # Prediction handlers & data exporters
│   │       └── system.py    # Health diagnostics & rotating logs downloader
│   ├── core/
│   │   ├── config.py        # Settings loader via Pydantic
│   │   ├── security.py      # In-memory sliding rate limiter & XSS string scrubber
│   │   └── logging_config.py# Rotating file loggers (application, errors, audit)
│   ├── database/
│   │   ├── db.py            # SQLite connection setup
│   │   ├── models.py        # SQLAlchemy history table schemas
│   │   └── schemas.py       # Pydantic schemas with aliases & validators
│   ├── ml/
│   │   ├── train.py         # Training pipelines (Academic vs. Production)
│   │   ├── pca.py           # Scree, Cumulative curves & loading heatmap compiler
│   │   └── pipeline.py      # SteelDataEncoder & custom pipeline builder
│   ├── services/
│   │   └── inference.py     # Model loading cache manager & stopwatch timers
│   └── repositories/
│       └── history_repo.py  # SQLite database data access layer (DAO)
├── templates/               # Glassmorphic responsive layouts
│   ├── base.html            # Shell sidebar wrapper
│   ├── health.html          # Server health metrics dashboard
│   ├── dashboard.html       # Analytics charts & performance matrices
│   └── predict.html         # Inference controllers & history log tables
├── static/                  # Static assets
│   ├── css/styles.css       # Vercel-inspired Glassmorphism tokens
│   ├── js/main.js           # AJAX fetcher, theme toggler & slider syncs
│   └── charts/              # Saved charts (scree, heatmap, hourly avg)
├── tests/                   # Pytest automated test suites
├── reports/                 # Markdown reports (PCA, Comparisons, Business)
└── models/                  # Cached Scikit-Learn unified joblib pipeline pickles
```

---

## 🚫 Target Leakage Resolution
During exploratory data analysis, we identified that the dataset feature `CO2(tCO2)` has a perfect linear correlation with the target variable `Usage_kWh`.
* **The Leakage Threat:** Carbon emissions are a physical consequence of electricity usage. They are computed and recorded *after* power is consumed. If `CO2(tCO2)` is passed as an input feature during future predictions, the model is using the target itself to forecast, causing extreme prediction failures in production.
* **The Platform Resolution:** We split training into two separate pipelines:
  1. **Academic Pipeline:** Retains `CO2(tCO2)` to replicate exact Week 2 parameters (RMSE ~1.14 kWh, $R^2 \approx 0.998$). Used for comparative diagnostics only. Saved in `models/academic_model.joblib`.
  2. **Production Pipeline (Default):** Excludes `CO2(tCO2)`. Trains, validates, and forecasts using only variables known *before* electricity consumption. Saved in `models/production_model.joblib`.
* **UI Indicator:** Clearly toggles between **Production Mode (Leakage-Free)** and **Academic Mode (Week 2 Baseline)**.

---

## 📉 PCA & Dimensionality Reduction Insights
We fit a custom preprocessing encoder class (`SteelDataEncoder`) followed by `StandardScaler` and `PCA` on the training set only.

* **Scree & Cumulative Threshold:** Out of 18 encoded variables (including categorical enums), **10 components are required to reach the 95% variance threshold** (capturing 95.72% variance).
* **Loadings Analysis:** 
  - **PC1 (Energy Load):** Dominated by lagging reactive power (+0.44) and maximum load cycles (+0.31).
  - **PC2 (Grid Efficiency):** Dominated by lagging power factor (+0.52) and leading reactive power (-0.46).
  - **PC3 (Scheduling):** Dominated by weekend statuses (+0.48) and Saturday/Sunday schedules.
* **Hardware Footprint Reduction:** Shrinking inputs from 18 to 10 features yields a **44% reduction in memory capacity** for storage data frames, optimizing edge IoT gateways and embedded microcontrollers.

---

## 🚀 Quick Start & Installation

### Option 1: Direct Local Installation

1. **Clone or navigate to the workspace**:
   ```bash
   cd "E:\Week 3 IT Simplera"
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Train Pipelines & Compile Charts**:
   ```bash
   python -m app.ml.train
   ```

4. **Start the Web Platform**:
   ```bash
   uvicorn main:app --reload
   ```
   Open your browser at [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

---

### Option 2: Docker Compose Setup

Run the entire platform inside a container with SQLite database and logs volume mounting:
```bash
docker-compose up --build
```
Open [http://localhost:8000/](http://localhost:8000/) on your browser.

---

## 🔌 FastAPI Endpoints Mappings

### Prediction Endpoints
* `POST /api/predict`: Runs real-time inference. Accepts JSON input (`PredictionInput` schema) and returns `PredictionResponse` JSON. Includes database logging.
* `POST /api/predict/form`: Parses standard HTML Form payloads, processes inference, logs to database, and returns JSON payload.
* `GET /api/predict/history`: Returns paginated lists of logged inferences from SQLite.
* `POST /api/predict/clear`: Wipes out prediction database records.
* `GET /api/predict/export/csv`: Stream downloads the full SQLite prediction log database as a CSV file.
* `GET /api/predict/export/pdf/{record_id}`: Renders a print-ready HTML page representing a receipt report for the selected inference.

### Dashboard & Diagnostics Endpoints
* `GET /api/dashboard/stats`: Returns statistical KPIs (means, max, peak hours) and precalculated model metrics from JSON.
* `GET /api/system/health`: Checks SQLite connection and model `.joblib` availability.
* `GET /api/system/status`: Returns server resources (CPU, Memory, Disk usage).
* `GET /api/system/logs/download/{log_name}`: Stream downloads rotating logs (`application.log`, `api.log`, `errors.log`, `predictions.log`).

---

## 🎨 SaaS Glassmorphic User Interface
Designed with rich Vercel and Stripe glassmorphic palettes, featuring:
* **Persisted Theme Switcher:** Dynamic Dark Theme (deep navy black) and Light Theme (crisp slate gray) toggles saved in browser local storage.
* **Live Hardware Status Bars:** Dynamically checks server CPU/RAM usage.
* **Control Sliders & Time Selectors:** Adjust input features dynamically. Automatically converts clock times into NSM seconds.
* **Inference Outputs Indicator:** Displays forecasted loads in styled green digits with active timing latency tracking.

---

## 🧪 Testing & Verification
We use `pytest` for unit and integration testing.

Run all tests:
```bash
pytest
```

---

## 🌐 Docker & Cloud Deployments

* **Render Deployment:** Mount SQLite database under `/app/database.db` and logs under `/app/logs`. Setup start command as `uvicorn main:app --host 0.0.0.0 --port 10000` (Render's default port variable).
* **AWS Deployment:** Package via Docker, upload to AWS ECR, and deploy on AWS ECS Fargate. Map persistent SQLite database files on AWS EFS (Elastic File System) volume binds.

---

## 🎙️ Developer Interview Q&A

### 1. What does the loading matrix tell us about features contribution?
The loading matrix details the linear combinations of original features that form each principal component. Looking at our loading heatmap, **PC1** is dominated by lagging reactive power and maximum load cycles, indicating it captures overall active energy consumption. **PC2** is dominated by plant power factors, meaning it models grid phase-shift efficiency. **PC3** is dominated by weekends, modeling scheduling behaviors.

### 2. Why did we isolate StandardScaler and PCA fits to the training split?
Fitting scaling and PCA on the entire dataset causes **data leakage**. The means, standard deviations, and eigenvectors of the test set would spill into training, leading to overly optimistic test metrics that fail to generalize on completely unseen real-world production inputs.

### 3. How does the in-memory rate limiter work?
The rate limiter (`IPRateLimiter` class) uses a sliding window algorithm. It caches request timestamps for each client IP in a local dictionary. Every request cleans up timestamps older than 60 seconds and verifies if the client has exceeded the threshold limit (e.g. 60 requests/minute), returning an HTTP 429 status code if blocked.
