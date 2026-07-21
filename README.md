<div align="center">

# ⚡ VoltIQ

**Computer vision meter reading, balance-depletion forecasting, and theft/anomaly detection for Egyptian prepaid electricity meters — with an AI agent you can ask questions to.**

نظام ذكاء اصطناعي لقراءة وتحليل عدادات الكهرباء مسبقة الدفع في مصر

[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue?logo=python&logoColor=white)](#prerequisites)
[![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)](ElecPredict_App)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](RAG%20Agent)
[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)](app.py)
[![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)](RAG%20Agent/docker)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](#contributing)

</div>

---

## Table of Contents

- [Why VoltIQ](#why-voltiq)
- [Quick Start](#quick-start)
- [Features](#features)
- [Architecture](#architecture)
- [Repository Structure](#repository-structure)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [1. Clone the repo](#1-clone-the-repo)
  - [2. Set up the CV + dashboard environment](#2-set-up-the-cv--dashboard-environment)
  - [3. Set up the RAG Agent environment](#3-set-up-the-rag-agent-environment)
  - [4. Configure environment variables](#4-configure-environment-variables)
  - [5. Start the data & monitoring stack (Docker)](#5-start-the-data--monitoring-stack-docker)
  - [6. Run the services](#6-run-the-services)
- [API Reference](#api-reference)
  - [ElecPredict Flask API](#elecpredict-flask-api-port-5000)
  - [RAG Agent FastAPI API](#rag-agent-fastapi-api-port-8000)
- [Sample Data](#sample-data)
- [Testing & Evaluation](#testing--evaluation)
- [Troubleshooting & FAQ](#troubleshooting--faq)
- [Project Status & Roadmap](#project-status--roadmap)
- [Screenshots](#screenshots)
- [Contributing](#contributing)
- [License](#license)
- [Acknowledgments](#acknowledgments)

---

## Why VoltIQ

Egypt's prepaid electricity meters are a fact of daily life — and a source of daily friction. Balances run out without warning, meter LCD screens are awkward to read and log manually, and there's no easy way for a household to tell whether a spike in consumption is a heatwave, a faulty appliance, or something worse like an earth-leakage fault or a tampered line.

VoltIQ is a graduation/portfolio project that tackles this end-to-end with three cooperating services:

1. **Read** the meter display from a phone photo using a computer vision + OCR pipeline.
2. **Predict** how many days are left until the balance hits zero, using a trained regression model.
3. **Detect** anomalies — voltage sag/surge, abnormal earth-leakage ratios, load/power mismatches — via ML classifiers layered with physical heuristics.
4. **Answer questions** about it all through a Retrieval-Augmented Generation (RAG) agent that can chat over uploaded documents (bills, manuals, reports).

---

## Quick Start

For the impatient — the condensed version of [Getting Started](#getting-started) below, assuming you already have Python 3.10/3.11 *and* 3.12 available and no GPU:

```bash
git clone https://github.com/Demro7/VoltIQ-.git && cd VoltIQ-

# CV + dashboard env
python3.11 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r ElecPredict_App/requirements.txt

# RAG Agent env (separate Python version — see note below)
cd "RAG Agent/src" && python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then add your GEMINI_API_KEY (or OPENAI/COHERE)

# start Postgres+pgvector only (skip the full monitoring stack for now)
cd ../docker && docker compose up -d pgvector

# run the RAG API, then the dashboard, in separate terminals
cd ../src && alembic upgrade head && uvicorn main:app --port 8000
cd ../../ElecPredict_App && python app.py
```

Visit **`http://localhost:5000`**. The full walkthrough — Docker monitoring stack, GPU setup, the standalone OCR demo — is in [Getting Started](#getting-started).

---

## Features

### 📷 Computer Vision Meter Reader
- OpenCV preprocessing pipeline: CLAHE contrast enhancement, perspective rectification, adaptive thresholding, ROI cropping.
- OCR ensemble: **PaddleOCR (PP-OCRv4)** as the primary engine with **EasyOCR** as a fallback, plus Arabic-Indic digit normalization.
- Confidence scoring and a "good / fair / poor" image-quality label so low-confidence reads are flagged, not silently trusted.
- Interactive **Streamlit** demo with a manual region-of-interest cropper and a full Arabic RTL UI.

### 🔮 Balance Depletion Forecasting
- A trained **XGBoost** regression model predicts *days until balance reaches zero*, using consumption history features (rolling averages, AC usage hours, seasonal patterns, etc.).
- For simulated "what-if" scenarios and standalone OCR-only predictions (where no consumption history exists yet), the API falls back to a physics-based calculation instead of the ML model, using Egypt's residential tariff tiers hardcoded in `ElecPredict_App/app.py`:

  | Tier | Rate (EGP/kWh) |
  |---|---|
  | 1 | 0.58 |
  | 2 | 0.68 |
  | 3 | 0.83 |
  | 4 | 1.25 |
  | 5 | 1.40 |
  | 6 | 1.50 |
  | 7 | 1.65 |

- Interactive glassmorphic dashboard to simulate different usage patterns and see how the forecast shifts.

### 🚨 Anomaly & Theft Detection
- Dual classifiers (**XGBoost** and **Random Forest**) trained on meter telemetry, selectable at request time.
- Physical-heuristic diagnostics layered on top of the ML prediction — e.g. dangerously low/high voltage, extreme earth-leakage ratio (possible grounding failure or line bypass), load/power mismatches — so the output is an explainable report, not just a probability.

### 🤖 AI Agent (RAG)
- **FastAPI** microservice that ingests PDF/TXT documents, chunks them, embeds them, and answers questions grounded in that content.
- Pluggable vector store: **PGVector** (Postgres) or **Qdrant**.
- Pluggable LLM/embedding backend: **Google Gemini** (default), **OpenAI**, or **Cohere**.
- Ships with a Docker Compose stack that also wires up **Prometheus** + **Grafana** dashboards and Postgres/node exporters for observability.

---

## Architecture

```mermaid
graph TD
    User([User — Browser / Phone])

    User -->|Upload meter photo| Streamlit["Streamlit CV Demo<br/>:8501"]
    User -->|Dashboard, forecast & anomaly simulator| Flask["ElecPredict Flask App<br/>:5000"]
    User -->|Ask questions| Flask

    subgraph CV["CV Pipeline"]
        Streamlit --> Preprocess["OpenCV Preprocessing<br/>(CLAHE · perspective · ROI crop)"]
        Preprocess --> OCR["PaddleOCR + EasyOCR fallback"]
    end

    Flask -->|/api/ocr| OCR
    Flask -->|/api/predict| Forecast["XGBoost Depletion Model"]
    Flask -->|/api/anomaly| Anomaly["XGBoost / Random Forest<br/>+ physical heuristics"]
    Flask -->|Embeds chat UI| RAG["RAG Agent — FastAPI<br/>:8000"]

    subgraph RAGBackend["RAG Agent Backend"]
        RAG -->|Store docs & metadata| DB[("PostgreSQL")]
        RAG -->|Embeddings & generation| LLM{{"Gemini / OpenAI / Cohere"}}
        RAG -->|Vector search| VDB[("PGVector or Qdrant")]
        RAG -.->|Metrics| Mon["Prometheus + Grafana"]
    end
```

> **Note:** Automatic display localization (YOLOv8n) is scaffolded (`detection/`) but not yet trained or wired into the pipeline — see [Project Status](#project-status--roadmap). Today, the region of interest is selected manually (crop tool) or defaults to the full frame before OCR runs.

---

## Repository Structure

```
VoltIQ-/
├── app.py                    # Streamlit demo — standalone CV/OCR pipeline
├── config.yaml               # Central config for detection/preprocessing/recognition
├── requirements.txt          # CV module dependencies (root)
│
├── preprocessing/            # OpenCV pipeline: crop, perspective correction, enhancement
├── recognition/              # PaddleOCR + EasyOCR wrappers and ensemble logic
├── detection/                # YOLOv8n detection — scaffolded, not yet implemented
├── evaluation/                # CER / sequence-accuracy metrics, quick_test & full eval CLIs
├── utils/                     # I/O helpers, visualization
├── tests/                     # pytest suite (preprocessing, recognition, path handling)
├── data/, models/, notebooks/ # Datasets, trained artifacts, exploratory notebooks
│
├── ElecPredict_App/           # Flask dashboard — forecasting + anomaly detection + AI Agent tab
│   ├── app.py
│   ├── templates/ , static/
│   ├── *.joblib               # Trained XGBoost / Random Forest models
│   └── requirements.txt
│
└── RAG Agent/                 # FastAPI RAG microservice
    ├── src/
    │   ├── main.py
    │   ├── routes/ , controllers/ , stores/ , models/
    │   └── .env.example
    ├── docker/                 # Compose stack: FastAPI, Nginx, PGVector, Qdrant, Prometheus, Grafana
    └── README.md
```

---

## Tech Stack

| Layer | Tools |
|---|---|
| Computer Vision | OpenCV, PaddleOCR (PP-OCRv4), EasyOCR, YOLOv8n *(planned)* |
| ML / Forecasting | XGBoost, scikit-learn, Random Forest, pandas, NumPy |
| Web / Serving | Streamlit, Flask, FastAPI, Uvicorn, Nginx |
| RAG / LLM | LangChain, PyMuPDF, Google Gemini, OpenAI, Cohere |
| Data | PostgreSQL + pgvector, Qdrant, Alembic migrations |
| Observability | Prometheus, Grafana, node-exporter, postgres-exporter |
| Infra | Docker, Docker Compose |

---

## Getting Started

### Prerequisites

- **Python 3.10 or 3.11** for the CV pipeline and ElecPredict dashboard (PaddleOCR/PyTorch GPU wheels are version-sensitive).
- **Python 3.12** for the RAG Agent (its own `README.md` specifies this explicitly).

  > These two requirements don't line up — the RAG Agent genuinely wants a newer Python than the CV stack is tested against. **Use two separate virtual environments** (one per service) rather than a single shared one; instructions below reflect that.

- Git, and Docker + Docker Compose if you want to run the database/monitoring stack in containers.
- *(Optional, for GPU-accelerated OCR)* CUDA 11.8 + cuDNN 8.x, or CUDA 12.x — check which PyTorch/PaddlePaddle wheel versions match your driver before installing.

### 1. Clone the repo

```bash
git clone https://github.com/Demro7/VoltIQ-.git
cd VoltIQ-
```

### 2. Set up the CV + dashboard environment

```bash
python3.11 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
pip install -r ElecPredict_App/requirements.txt
```

> **GPU users:** install the CUDA-matched wheels *before* the files above:
> ```bash
> pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
> pip install paddlepaddle-gpu==2.6.2.post118 -f https://www.paddlepaddle.org.cn/whl/linux/mkl/avx/stable.html
> ```
> If you don't have a CUDA GPU, set `use_gpu=False` (`config.yaml` and the `PaddleOCRReader(...)` calls in `app.py` / `ElecPredict_App/app.py`) before running — otherwise PaddleOCR will fail to initialize.

### 3. Set up the RAG Agent environment

```bash
cd "RAG Agent/src"
python3.12 -m venv .venv
source .venv/bin/activate

sudo apt update && sudo apt install libpq-dev gcc python3-dev   # needed to build psycopg2
pip install -r requirements.txt
cd ../..
```

### 4. Configure environment variables

The RAG Agent is the only service that needs API keys — everything else runs on local models/artifacts.

```bash
cp "RAG Agent/src/.env.example" "RAG Agent/src/.env"
```

Edit `RAG Agent/src/.env` and set:
- **`GEMINI_API_KEY`** (default backend), or `OPENAI_API_KEY` / `COHERE_API_KEY` if you'd rather use those.
- **`GENERATION_BACKEND`** / **`EMBEDDING_BACKEND`** — one of `GEMINI`, `OPENAI`, `COHERE`.
- **`VECTOR_DB_BACKEND`** — `PGVECTOR` or `QDRANT`, plus that backend's connection string.

### 5. Start the data & monitoring stack (Docker)

```bash
cd "RAG Agent/docker"
```

The compose file expects per-service env files under `docker/env/` and an `alembic.ini` inside `docker/minirag/`. These are gitignored, so a fresh clone won't have them — create them before the first run:

```bash
mkdir -p env
cp minirag/alembic.example.ini minirag/alembic.ini
```

If `docker/env/` already contains `.env.example.*` templates, copy each to its non-example name (`.env.example.app` → `.env.app`, and likewise for `postgres`, `grafana`, `postgres-exporter`). If those templates aren't there yet, create `env/.env.app`, `env/.env.postgres`, `env/.env.grafana`, and `env/.env.postgres-exporter` yourself — reuse the values you already set in `RAG Agent/src/.env` for the app one, and pick your own Postgres/Grafana credentials for the rest.

```bash
docker compose up --build -d
```

This brings up:

| Service | Port | Purpose |
|---|---|---|
| FastAPI (containerized) | `8000` | RAG Agent API |
| Nginx | `8080` | Reverse proxy in front of FastAPI |
| PGVector (PostgreSQL) | `5432` | Relational storage + vector search |
| Qdrant | `6333` / `6334` | Alternative vector store |
| Prometheus | `9090` | Metrics collection |
| Grafana | `3000` | Dashboards |
| node-exporter | `9100` | Host metrics |
| postgres-exporter | `9187` | Postgres metrics |

If you'd rather skip Docker for the app itself and just want the databases, only bring up `pgvector` and/or `qdrant` and run the FastAPI service locally instead (step 6 below).

### 6. Run the services

Run each in its own terminal (with the matching virtualenv activated):

```bash
# RAG Agent API — http://localhost:8000
cd "RAG Agent/src"
alembic upgrade head              # only needed the first time / after schema changes
uvicorn main:app --host 0.0.0.0 --port 8000

# ElecPredict dashboard — http://localhost:5000
cd ElecPredict_App
python app.py

# Standalone CV/OCR demo (optional) — http://localhost:8501
streamlit run app.py
```

Open `http://localhost:5000` for the main dashboard — its **AI Agent** tab talks to the RAG service running on port 8000.

---

## API Reference

### ElecPredict Flask API (port 5000)

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/` | Landing page |
| GET | `/dashboard` | Main dashboard UI |
| GET | `/ocr`, `/anomaly`, `/agent` | Individual feature pages |
| GET | `/api/meters` | All sample meter records, grouped by `meter_id` |
| POST | `/api/predict` | Balance-depletion forecast |
| POST | `/api/ocr` | Run the CV pipeline on an uploaded photo |
| POST | `/api/anomaly` | Anomaly/theft diagnostic report |

**`POST /api/ocr`** — `multipart/form-data`:

```bash
curl -X POST http://localhost:5000/api/ocr \
  -F "image=@meter_photo.jpg" \
  -F "bbox=[244,1672,1653,400]" \
  -F "reading_type=balance_egp"
```

`bbox` and `reading_type` are optional (defaults to the full image and `"balance_egp"`). Response:

```json
{
  "success": true,
  "meter_reading": "563.20",
  "reading_type": "balance_egp",
  "confidence": 0.94,
  "image_quality": "good",
  "bbox": [244, 1672, 1653, 400]
}
```

**`POST /api/predict`** — JSON body with consumption fields (`daily_kwh`, `balance_egp`, `current_tariff_tier`, plus optional history features like `rolling_mean_7`, `ac_count`). Response: `{"success": true, "prediction": 12.4}` (days remaining).

**`POST /api/anomaly`** — JSON body:

```json
{
  "model_type": "xgboost",
  "meter_id": "EGY-ALX-000002",
  "date": "2026-06-21",
  "current_voltage": 217.37,
  "earth_leakage_ratio": 0.0047
}
```

`model_type` is `"xgboost"` or `"random_forest"`. If `meter_id` + `date` match a record in `sample_meters.json`, its fields are used as defaults and overridden by whatever you pass in. Response:

```json
{
  "success": true,
  "prediction": 0,
  "probability": 4.2,
  "risk_level": "Low",
  "diagnostics": ["Voltage is stable: 217.37V.", "..."],
  "model_name": "XGBoost Classifier"
}
```

### RAG Agent FastAPI API (port 8000)

All routes are under the `/api/v1` prefix.

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/v1/` | Health check — returns app name/version |
| POST | `/api/v1/data/upload/{project_id}` | Upload a source document (PDF/TXT) |
| POST | `/api/v1/data/process/{project_id}` | Chunk an uploaded file — body: `file_id?`, `chunk_size` (default `1000`), `overlap_size`, `do_reset` |
| POST | `/api/v1/nlp/index/push/{project_id}` | Embed chunks and push them into the vector index — body: `do_reset` |
| GET | `/api/v1/nlp/index/info/{project_id}` | Vector collection info for a project |
| POST | `/api/v1/nlp/index/search/{project_id}` | Semantic search — body: `text`, `limit` (default `5`) |
| POST | `/api/v1/nlp/index/answer/{project_id}` | RAG-grounded answer — body: `text`, `limit`, `chat_history?` |

```bash
# Ask a question against project 1, after uploading + processing + indexing a document
curl -X POST http://localhost:8000/api/v1/nlp/index/answer/1 \
  -H "Content-Type: application/json" \
  -d '{"text": "What is my current tariff tier?", "limit": 5}'
```

`project_id` is an integer you choose — the RAG Agent creates the project on first use (`upload` → `process` → `push` → `search`/`answer`).

---

## Sample Data

- **`ElecPredict_App/sample_meters.json`** — 80 synthetic meter-day records used by the dashboard and the anomaly demo. Each record covers electrical telemetry (voltage, phase/earth current, power mismatch, earth-leakage ratio), billing fields (balance, tariff tier, monthly cost), and metadata (`region`, `location_type`, `season`). Regions are real Egyptian governorates (e.g. `"Alexandria"`), and `meter_id`s follow an `EGY-<GOV>-<NNNNNN>` pattern.
- **`data/eval_dataset.csv`** / **`data/eval_dataset_synthetic.csv`** — OCR evaluation sets, two columns: `image_path`, `ground_truth` (the correct digit string for that image). Used by `evaluation/run_eval.py` to compute character error rate and sequence accuracy.
- **`data/quick_test.csv`** / **`data/quick_test_synthetic.csv`** — smaller samples of the same format, for fast iteration via `evaluation/quick_test.py`.

---

## Testing & Evaluation

```bash
# Unit tests (preprocessing, recognition, path handling)
pytest tests/

# OCR evaluation against a labeled dataset (character error rate + sequence accuracy)
python -m evaluation.run_eval --help
python -m evaluation.quick_test --help
```

---

## Troubleshooting & FAQ

**"No module named 'paddleocr'" / similar `ImportError` when starting the Streamlit or Flask app.**
Run `pip install -r requirements.txt` in the environment you're using to launch that app — the CV modules (`preprocessing/`, `recognition/`) are shared but each entry point needs its own dependencies installed (see [step 2](#2-set-up-the-cv--dashboard-environment)).

**PaddleOCR hangs or fails to initialize on startup.**
Both `app.py` and `ElecPredict_App/app.py` construct `PaddleOCRReader(use_gpu=True)` by default. If you don't have a working CUDA setup, this will fail or hang. Set `use_gpu=False` in those calls (and in `config.yaml` under `recognition.paddleocr.use_gpu` / `recognition.easyocr.gpu`) to run on CPU — slower, but it works everywhere.

**`psycopg2` fails to build when installing the RAG Agent's requirements.**
It needs system headers first: `sudo apt update && sudo apt install libpq-dev gcc python3-dev` (see [step 3](#3-set-up-the-rag-agent-environment)).

**"Invalid bbox format" error from `/api/ocr` or the Streamlit cropper.**
`bbox` must be exactly four values, `[x, y, w, h]`, as a JSON array (when sent as a form field) or a 4-tuple (when calling `preprocess()` directly). Omit it entirely to run OCR on the full image instead.

**The RAG Agent connects but every answer says it has no context.**
Confirm you called the endpoints in order for a new `project_id`: upload → process (chunk) → push (index) → then search/answer. Skipping `process` or `push` leaves the vector collection empty.

**Docker Compose fails immediately with a missing file error.**
See [Known setup gaps](#project-status--roadmap) — the `docker/env/*.env.*` files and `docker/minirag/alembic.ini` aren't committed to the repo and need to be created manually on a fresh clone.

---

## Project Status & Roadmap

Being upfront about what's actually finished vs. in progress:

**Working today**
- OpenCV preprocessing pipeline (crop, perspective correction, enhancement).
- PaddleOCR + EasyOCR ensemble recognition, with confidence/quality scoring.
- XGBoost balance-depletion forecasting.
- XGBoost / Random Forest anomaly detection with physical-heuristic diagnostics.
- FastAPI RAG agent: document ingestion, chunking, embedding, and grounded Q&A.

**Scaffolded, not yet wired in**
- `detection/train.py`, `detection/predict.py`, `detection/export.py` — YOLOv8n auto-detection of the meter display is planned; the config (`config.yaml`) and requirements already account for it, but the training/inference logic isn't implemented yet. Meter-region selection is currently manual (Streamlit cropper) or full-frame.
- `models/` and `notebooks/` at the repo root are empty placeholders reserved for future exported models and exploratory notebooks.

**Known setup gaps**
- The Docker Compose stack for RAG Agent references `docker/env/*.env.*` template files and `docker/minirag/alembic.example.ini` that aren't present in a fresh clone (see step 5) — create them manually until this is fixed upstream.
- Python version requirements differ between the CV/dashboard stack (3.10/3.11) and the RAG Agent (3.12); there's no single shared virtualenv that satisfies both.
- `requirements.txt` (root) pins `paddlepaddle-gpu>=2.6,<3.0`, but `ElecPredict_App/requirements.txt` pins `paddlepaddle-gpu==3.2.2` — installing both into the same environment (as the original setup instructions suggested) means the second `pip install` silently overrides the first, and the CUDA 11.8 wheel referenced in the GPU setup note is built for the 2.6.x line, not 3.2.2. Keeping the two services in separate environments (as this README now recommends) sidesteps it; if you do want one shared environment, pick one `paddlepaddle-gpu` version deliberately and verify your CUDA setup matches it.

If you pick any of these up, a PR is very welcome — see [Contributing](#contributing).

---

## Screenshots

*Add a few screenshots or a short GIF here* — the meter-reading flow, the forecast/anomaly dashboard, and the AI Agent chat all make good visuals. Drop images into a `docs/` or `assets/` folder and reference them, e.g.:

```markdown
![Dashboard](docs/dashboard.png)
```

---

## Contributing

Issues and pull requests are welcome. If you're picking up something from the [roadmap](#project-status--roadmap) above, mentioning it in the issue/PR description helps avoid duplicate work.

1. Fork the repo and create a branch: `git checkout -b feature/your-feature`
2. Make your changes and add/update tests where relevant.
3. Open a pull request describing what changed and why.

---

## License

The **RAG Agent** module is MIT-licensed — see [`RAG Agent/LICENSE`](RAG%20Agent/LICENSE).

The rest of the repository doesn't currently have a license file. If you're the maintainer and want the whole project reusable under the same terms, consider adding a root-level `LICENSE` (MIT is a common, permissive choice that matches the RAG Agent module).

## Acknowledgments

- The RAG Agent is built on the **Mini-RAG** architecture, developed under the supervision of **Eng. Abu Bakr Soliman**.
- Meter reading relies on the excellent open-source **PaddleOCR** and **EasyOCR** projects.
- Forecasting and anomaly detection use **XGBoost** and **scikit-learn**.
