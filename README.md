# 🏙️ Smart Zoning Agent

An intelligent multi-agent system designed to answer complex natural language questions about municipal land use policies and zoning regulations using Retrieval-Augmented Generation (RAG).

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.13+
- [uv](https://github.com/astral-sh/uv) (recommended) or `pip`

### 2. Installation
```bash
uv sync
```

### 3. Environment Setup
Create a `.env` file in the root directory (one has been created for you with defaults):
```env
BACKEND_URL=http://localhost:8000
GOOGLE_API_KEY=your_google_api_key_here
```

### 4. Running the Application

#### A. Start the Backend (FastAPI)
```bash
uv run fastapi dev main.py
```

#### B. Start the Frontend (Streamlit)
```bash
uv run streamlit run ui.py
```

## 🏗️ Architecture
- **Frontend:** Streamlit
- **Backend:** FastAPI
- **Agent Framework:** Custom Multi-Agent Orchestrator (Google Gemini 2.0 / 1.5)
- **Vector Store:** ChromaDB
- **Data Ingestion:** Crawl4AI
