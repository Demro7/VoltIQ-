# VoltIQ — Smart Electricity Platform

VoltIQ is an end-to-end AI-powered system designed for Egyptian prepaid smart electricity meters. It reads prepaid meter LCD screen displays using computer vision, forecasts balance depletion timelines, detects technical anomalies/tampering, and answers user questions through a document Q&A Retrieval-Augmented Generation (RAG) assistant.

The project consists of three main services:
1. **CV Meter Reader Module** (`app.py` at root): A Streamlit web application showcasing the computer vision OCR pipeline.
2. **ElecPredict App** (`ElecPredict_App/`): A Flask dashboard serving consumption graphs, depletion simulator tools, hardware anomaly diagnostics, and a Flask API endpoint for OCR prediction.
3. **RAG Agent Microservice** (`RAG Agent/`): A FastAPI-based backend that handles document upload, chunking, vector database indexation (PGVector/Qdrant), and LLM-powered (Gemini/OpenAI/Cohere) Retrieval-Augmented Generation.

---

## System Architecture

```mermaid
graph TD
    User([User Mobile / Browser]) -->|Upload photo| Streamlit[Streamlit OCR Demo - Port 8501]
    User -->|Interactive dashboard & simulator| Flask[ElecPredict Web App - Port 5000]
    User -->|Ask documents Q&A| Flask
    Flask -->|Embeds chat frontend| RAG[RAG Agent FastAPI - Port 8000]
    
    subgraph CV Pipeline
        Streamlit -->|Runs pipeline| Preprocess[OpenCV Preprocessing]
        Preprocess -->|Crop & Perspective| PPOCR[PaddleOCR Engine]
    end

    subgraph RAG Agent Backend
        RAG -->|Store docs & metadata| DB[(PostgreSQL DB)]
        RAG -->|Generate Embeddings| LLM_API{Google Gemini / OpenAI / Cohere API}
        RAG -->|Vector Search| VDB[(PGVector / Qdrant)]
    end
```

---

## Component Directories

### 1. Computer Vision Meter Reader (`/`)
An engine that processes digital 7-segment display photos using detection and recognition pipelines:
- **Detection**: YOLOv8n locates display boundary boxes.
- **Preprocessing**: OpenCV handles contrast adaptive normalization (CLAHE), perspective rectification, ROI cropping, and adaptive thresholding.
- **Recognition**: PP-OCRv4 (PaddleOCR) serves as the primary engine with EasyOCR fallback.
- **Run Streamlit Demo**: `streamlit run app.py`

### 2. ElecPredict Web Application (`/ElecPredict_App`)
The primary user-facing interface, structured as a glassmorphic dashboard:
- **Depletion Forecast**: Uses a custom-trained XGBoost model to predict days until the balance hits zero.
- **Hardware Diagnostics**: Employs Random Forest and XGBoost classifiers combined with physical heuristics to identify anomalies (voltage sag/surge, earth leakage bypass, load mismatches).
- **AI Agent Page**: Integrates with the RAG microservice API to facilitate live document chat.
- **Run Flask Server**: `python ElecPredict_App/app.py` (Runs on port 5000)

### 3. RAG Agent (`/RAG Agent`)
A FastAPI backend providing document storage and semantic search capabilities:
- **Parsing & Chunking**: Extracts texts from PDFs or TXTs, segmenting them into paragraphs.
- **Vector DB Clients**: Supports both Qdrant and PGVector database providers.
- **Generative Models**: Interfaces with Google Gemini (default), OpenAI, or Cohere APIs to generate context-grounded responses.
- **Run FastAPI Server**: `uvicorn main:app --host 0.0.0.0 --port 8000` (Runs on port 8000)

---

## Local Setup

### 1. Install System Requirements
- Python 3.10 or 3.11 is recommended.
- Git, Docker, and Docker Compose (if using Docker database containers).
- CUDA Toolkit 11.8 & cuDNN 8.x (optional, for running local PaddleOCR on GPU).

### 2. Configure Virtual Environment
Set up a unified virtual environment at the project root:
```bash
# Create environment
python -m venv .venv

# Activate environment
# On Windows:
.venv\Scripts\activate
# On Linux/macOS:
source .venv/bin/activate

# Install main requirements
pip install -r requirements.txt

# Install ElecPredict requirements
pip install -r ElecPredict_App/requirements.txt

# Install RAG Agent requirements
pip install -r "RAG Agent/src/requirements.txt"
```

> [!NOTE]
> If using GPU for PaddleOCR (on Windows):
> ```bash
> pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118
> pip install paddlepaddle-gpu==2.6.2.post118 -f https://www.paddlepaddle.org.cn/whl/linux/mkl/avx/stable.html
> ```

---

## Environment Variables & Model Setup

All models used in the RAG Agent are **API-based** (no massive weights to download locally). You must configure your API keys in the `.env` file inside `RAG Agent/src/`.

1. Copy the example environment file:
   ```bash
   cp "RAG Agent/src/.env.example" "RAG Agent/src/.env"
   ```
2. Open `RAG Agent/src/.env` and configure:
   - **LLM API Keys**:
     - If using Google Gemini (Recommended/Default): Set `GEMINI_API_KEY` to your Google AI Studio key.
     - If using OpenAI: Set `OPENAI_API_KEY`.
     - If using Cohere: Set `COHERE_API_KEY`.
   - **Provider Selection**: Set `GENERATION_BACKEND` and `EMBEDDING_BACKEND` to your chosen provider (e.g. `GEMINI`, `OPENAI`, or `COHERE`).
   - **Vector Database**: Choose `VECTOR_DB_BACKEND=PGVECTOR` or `VECTOR_DB_BACKEND=QDRANT` and configure their connection strings.

---

## Running Databases with Docker

The project provides a complete Docker Compose environment to run Postgres (with pgvector), Qdrant, Prometheus, Grafana, and PG-Exporter.

To start the database stack:
```bash
cd "RAG Agent/docker"
docker-compose up -d
```

This starts:
- **PGVector (PostgreSQL)**: Port 5432
- **Qdrant Vector Database**: Port 6333
- **Prometheus (Metrics)**: Port 9090
- **Grafana (Dashboards)**: Port 3000

---

## Running the Application

To run the full integrated VoltIQ platform locally:

1. **Start the Database Stack**:
   ```bash
   cd "RAG Agent/docker"
   docker-compose up -d
   ```

2. **Start the RAG Agent API**:
   ```bash
   cd "../../RAG Agent/src"
   # Make sure your virtual environment is active
   uvicorn main:app --host 0.0.0.0 --port 8000
   ```

3. **Start the ElecPredict Flask Dashboard**:
   ```bash
   cd "../../ElecPredict_App"
   # Make sure your virtual environment is active
   python app.py
   ```
   Now visit **`http://localhost:5000`** in your browser. Navigating to the **AI Agent** tab will connect you directly to the document Q&A chatbot.

4. **Start the CV OCR Streamlit App (Optional Demo)**:
   ```bash
   cd ".."
   streamlit run app.py
   ```
   Visit **`http://localhost:8501`** to use the standalone computer vision demo.
