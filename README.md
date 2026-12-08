# QualityGuard AI
## Intelligent Manufacturing Process Quality Control Agent

> **Predict Defects. Prevent Waste. Improve Quality.**

A complete, production-ready AI-powered web application for manufacturing quality control — featuring ML defect prediction, multi-agent AI orchestration, RAG-based knowledge retrieval, and a professional web dashboard built with HTML, CSS and JavaScript.

---

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Features](#features)
3. [Demo Data](#demo-data)
4. [Quick Start](#quick-start)
5. [Installation](#installation)
6. [Configuration](#configuration)
7. [Running the Application](#running-the-application)
8. [Training ML Models](#training-ml-models)
9. [API Reference](#api-reference)
10. [Project Structure](#project-structure)
11. [Colour Palette](#colour-palette)
12. [Troubleshooting](#troubleshooting)

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│          HTML / CSS / JavaScript Frontend (SPA)             │
│  Overview │ Monitoring │ Analytics │ Prediction │ AI Agents  │
│  AI Assistant │ Knowledge Base │ Reports │ Settings          │
│            Served by Flask on port 5000                      │
└──────────────────────┬──────────────────────────────────────┘
                       │  REST API (JSON)
┌──────────────────────▼──────────────────────────────────────┐
│                   Flask Backend (port 5000)                   │
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │ Agent        │  │ ML Pipeline  │  │ RAG System       │  │
│  │ Orchestrator │  │              │  │                  │  │
│  │              │  │ RandomForest │  │ ChromaDB         │  │
│  │  Agent 1:    │  │ Defect       │  │ SentenceXformers │  │
│  │  Monitoring  │  │ Predictor    │  │ Document Loader  │  │
│  │              │  │              │  │                  │  │
│  │  Agent 2:    │  │ Isolation    │  └──────────────────┘  │
│  │  Quality     │  │ Forest       │                        │
│  │              │  │ Anomaly Det. │  ┌──────────────────┐  │
│  │  Agent 3:    │  └──────────────┘  │ SQLite Database  │  │
│  │  Prediction  │                    │ (10 tables)      │  │
│  │              │  ┌──────────────┐  │ 60 batches       │  │
│  │  Agent 4:    │  │ Gemini API   │  │ 240 readings     │  │
│  │  Optimization│  │ (Reasoning & │  │ 54 predictions   │  │
│  └──────────────┘  │  Chat)       │  │ 10 alerts        │  │
│                    └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Features

| Feature | Status | Details |
|---|---|---|
| Professional Web Dashboard | ✅ | HTML/CSS/JS SPA, 9 pages, no build tools |
| Live Sensor Monitoring | ✅ | 5 machines, 8 parameters, auto-refresh |
| ML Defect Prediction | ✅ | Random Forest, **99.5% accuracy**, ROC-AUC 0.9953 |
| Anomaly Detection | ✅ | Isolation Forest + rule-based thresholds |
| Multi-Agent Pipeline | ✅ | 4 agents + orchestrator |
| Gemini AI Integration | ✅ | Reasoning + fast model with automatic fallbacks |
| RAG Knowledge Base | ✅ | ChromaDB + SentenceTransformers |
| AI Chatbot Assistant | ✅ | Context-aware Q&A with document sources |
| PDF/CSV Reports | ✅ | Downloadable from dashboard |
| REST API | ✅ | 18 endpoints, input validation, error handling |
| Demo Data | ✅ | 60 batches, 240 sensor readings, 54 predictions pre-loaded |

---

## Demo Data

The application auto-seeds realistic fake data on first run:

| Table | Records | Description |
|---|---|---|
| Machines | 5 | CNC Milling, Hydraulic Press, Conveyor, Injection Molder, Assembly Robot |
| Production Batches | 60 | 30 days of production history, varied defect rates |
| Sensor Readings | 240 | 48 readings per machine over 8 days |
| Defect Predictions | 54 | Mix of Normal (55%), Warning (30%), Critical (15%) |
| Anomaly Alerts | 10 | Temperature, vibration, pressure, speed anomalies |
| Quality Inspections | 40 | Visual, dimensional, functional inspection records |
| AI Recommendations | 5 | Corrective and preventive action records |
| Agent Logs | 20 | Pipeline execution history |

**To re-seed from scratch:**
```bash
# Delete the existing database first
del instance\qualityguard.db

# Then restart the app — it auto-seeds on startup
python run.py
```

**Or run the seeder manually:**
```bash
python -m backend.database.seed_demo_data
```

---

## Quick Start

```bash
# 1. Navigate to project
cd qualityguard-ai

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure Gemini API key
# Edit .env → set GEMINI_API_KEY=your_key_here

# 4. Train ML models (one-time, ~30 seconds)
python -m backend.ml.train_models

# 5. Start the application
python run.py
```

Open **http://localhost:5000** in your browser.

> Demo data is seeded automatically on the first startup.

---

## Installation

### Prerequisites
- Python 3.10 or 3.11
- pip

### Step 1: Create virtual environment (recommended)
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### Step 2: Install packages
```bash
pip install -r requirements.txt
```

### Optional packages (full RAG support)
```bash
pip install chromadb sentence-transformers
```
> Without these the AI assistant works via Gemini directly, without document retrieval context.

---

## Configuration

Edit your `.env` file:

```env
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_REASONING_MODEL=gemini-2.0-flash
GEMINI_FAST_MODEL=gemini-2.0-flash
FLASK_SECRET_KEY=change_this_to_a_random_secret
DATABASE_URL=sqlite:///qualityguard.db
FLASK_PORT=5000
DASHBOARD_API_URL=http://localhost:5000
```

### Getting a Gemini API Key
1. Visit https://aistudio.google.com/
2. Click **Get API key**
3. Copy it into your `.env` file as `GEMINI_API_KEY=...`

### Model Fallback Chain
If the primary model is unavailable, the system automatically tries:
1. `GEMINI_REASONING_MODEL` (your .env value)
2. `GEMINI_FAST_MODEL`
3. `gemini-1.5-flash`
4. `gemini-1.5-pro`

---

## Running the Application

### Single command (recommended)
```bash
python run.py
```
Then open **http://localhost:5000**

Flask serves both the REST API and the HTML/JS/CSS frontend from the same port.

---

## Training ML Models

```bash
# Train on auto-generated synthetic data (5,000 samples)
python -m backend.ml.train_models

# Train on your own CSV dataset
python -m backend.ml.train_models path/to/your_data.csv
```

### Required CSV columns for custom datasets
```
temperature, pressure, vibration, speed, humidity,
power_consumption, cycle_time, production_rate, is_defective
```

### Achieved model performance (on held-out test set)
```
Accuracy  : 99.50%
Precision : 99.71%
Recall    : 98.85%
F1-Score  : 99.28%
ROC-AUC   : 99.53%
```

---

## API Reference

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Health check |
| GET | `/api/dashboard/summary` | KPI summary (units, defects, alerts, machines) |
| GET | `/api/machines` | List all machines |
| GET | `/api/production` | Production batch history |
| GET | `/api/sensors/latest` | Current simulated sensor readings |
| GET | `/api/sensors/timeseries/<id>` | 24-hour time series for a machine |
| GET | `/api/quality/analytics` | Defect trends, risk distribution |
| GET | `/api/alerts` | Active anomaly alerts |
| POST | `/api/predictions` | Run ML defect prediction |
| POST | `/api/anomalies/detect` | Detect anomalies in sensor readings |
| POST | `/api/agents/run` | Run full 4-agent AI pipeline |
| POST | `/api/assistant/chat` | Gemini-powered AI chatbot |
| POST | `/api/documents/upload` | Upload knowledge document |
| GET | `/api/documents` | List indexed documents |
| GET | `/api/reports` | List generated reports |
| POST | `/api/reports/generate/csv` | Generate and download CSV report |
| POST | `/api/reports/generate/pdf` | Generate and download PDF report |

### Example — Defect Prediction
```bash
curl -X POST http://localhost:5000/api/predictions \
  -H "Content-Type: application/json" \
  -d '{
    "machine_id": "M001",
    "sensor_params": {
      "temperature": 95.0,
      "pressure": 6.5,
      "vibration": 4.0,
      "speed": 900,
      "humidity": 75,
      "power_consumption": 35,
      "cycle_time": 22,
      "production_rate": 65
    }
  }'
```

**Response:**
```json
{
  "defect_probability": 1.0,
  "risk_level": "Critical",
  "confidence_score": 1.0,
  "feature_importance": { "vibration": 0.25, "temperature": 0.20, ... },
  "explanation": "Sensor readings indicate critical deviations...",
  "models_available": true
}
```

---

## Project Structure

```
qualityguard-ai/
├── run.py                       ← Application entry point
├── requirements.txt
├── README.md
│
├── backend/
│   ├── app.py                   ← Flask factory + auto-seeding
│   ├── config.py                ← All settings from .env
│   ├── models/
│   │   └── db_models.py         ← 10 SQLAlchemy tables
│   ├── routes/
│   │   ├── dashboard_routes.py  ← Health, summary, sensors, analytics
│   │   ├── prediction_routes.py ← Predict, detect, run agents
│   │   ├── assistant_routes.py  ← Chat, document upload
│   │   └── report_routes.py     ← PDF and CSV generation
│   ├── agents/
│   │   ├── monitoring_agent.py  ← Agent 1
│   │   ├── quality_agent.py     ← Agent 2
│   │   ├── prediction_agent.py  ← Agent 3
│   │   ├── optimization_agent.py← Agent 4
│   │   └── orchestrator.py      ← Pipeline coordinator
│   ├── ml/
│   │   ├── data_generator.py    ← Synthetic dataset (5,000 samples)
│   │   ├── preprocessing.py     ← StandardScaler + SimpleImputer
│   │   ├── anomaly_detection.py ← Isolation Forest
│   │   ├── defect_prediction.py ← Random Forest + Calibration
│   │   ├── evaluation.py        ← Metrics: accuracy, ROC-AUC, F1
│   │   └── train_models.py      ← Training entry point
│   ├── rag/
│   │   ├── document_loader.py   ← PDF/TXT/CSV chunking
│   │   ├── embeddings.py        ← SentenceTransformer embeddings
│   │   ├── vector_store.py      ← ChromaDB CRUD
│   │   └── retrieval.py         ← RAG pipeline + Gemini Q&A
│   ├── services/
│   │   ├── gemini_client.py     ← Gemini API + fallback chain
│   │   └── sensor_service.py    ← Simulated IoT sensor data
│   └── database/
│       └── seed_demo_data.py    ← Demo data seeder
│
├── frontend/
│   ├── index.html               ← SPA shell with sidebar navigation
│   ├── css/
│   │   └── style.css            ← Full design system (warm coastal palette)
│   └── js/
│       ├── api.js               ← Flask API client
│       ├── utils.js             ← Toasts, badges, tabs, shimmer
│       └── app.js               ← All 9 pages (SPA router)
│
├── data/
│   ├── datasets/
│   │   └── manufacturing_data.csv  ← 5,000-sample training set
│   └── sample_documents/
│       └── manufacturing_reference.txt
│
├── models/                      ← Trained .joblib files
│   ├── defect_predictor.joblib
│   ├── anomaly_detector.joblib
│   ├── preprocessor_scaler.joblib
│   └── preprocessor_imputer.joblib
│
└── reports/                     ← Generated PDF/CSV reports
```

---

## Colour Palette

The dashboard uses a **Warm Coastal** design theme:

| Name | Hex | Used For |
|---|---|---|
| Warm Ivory Cream | `#FFF0DC` | Page background |
| Coastal Teal Blue | `#1686A8` | Primary actions, borders, headers |
| Powder Blue | `#8DB9F0` | Metric values, info accents |
| Soft Lavender | `#E9E8F8` | Info alerts, table headers |
| Deep Coastal Slate | `#1E3A4A` | Sidebar, topbar |
| Tropical Green | `#4DC995` | Success / normal status |
| Warm Amber | `#E8A838` | Warning states |
| Coral Red | `#E85858` | Critical / danger states |

---

## Troubleshooting

### "Cannot connect to backend" in browser
- Ensure `python run.py` is running
- Check port 5000 is not in use
- Open `http://localhost:5000/api/health` to verify backend

### "GEMINI_API_KEY is not set"
- Add your key to `.env`: `GEMINI_API_KEY=AIza...`
- Restart Flask after editing `.env`

### "Models not trained" warning on Defect Prediction page
```bash
python -m backend.ml.train_models
```

### Dashboard shows no production data
```bash
python -m backend.database.seed_demo_data
```

### chromadb / sentence-transformers errors
```bash
pip install chromadb sentence-transformers
```
> These are optional — the assistant works without them.

### Unicode errors on Windows
```bash
set PYTHONIOENCODING=utf-8
python run.py
```

### Reset all data (start fresh)
```bash
# Windows
del instance\qualityguard.db
python run.py   # auto-seeds fresh data
```

---

## Notes on Simulated Sensor Data

All sensor readings in **Live Monitoring** are generated by the built-in simulator.
They are clearly labelled as `"is_simulated": true` in all API responses.

To connect real IoT sensors, replace `generate_latest_readings()` in
[`backend/services/sensor_service.py`](backend/services/sensor_service.py)
with your data source. The database schema and all agents are already IoT-ready.

---

*QualityGuard AI — Built with Flask · Chart.js · Gemini API · scikit-learn*
