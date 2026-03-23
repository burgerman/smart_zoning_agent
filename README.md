# 🏙️ Smart Zoning Agent (Deep Agents Edition)

An autonomous multi-agent system designed to answer complex natural language questions about municipal land use policies and zoning regulations. It leverages the **Deep Agents SDK** for long-running, multi-step reasoning and Retrieval-Augmented Generation (RAG).

## 🚀 Key Features
- **Autonomous Planning**: Uses Deep Agents' internal reasoning loops to decompose complex zoning queries into actionable search steps.
- **High-Precision Extraction**: Powered by **Gemini 3.1 Pro**, the agent performs structured extraction from complex municipal PDF bylaws with superior accuracy.
- **Reference-Grounded Answers**: Every response is strictly synthesized from retrieved RAG context and includes inline citations with direct PDF links.
- **Scalable Ingestion**: An automated extraction agent manages the full lifecycle of document ingestion, from URL scraping to vector indexing in ChromaDB.

## 🎥 Demo

### **1. AI-Powered Zoning Query Interface**
The Smart Zoning Agent provides a modern, intuitive interface for natural language querying of municipal bylaws.
![UI Interface](demo_sources/UI_img.png)

### **2. Deep Agentic Reasoning & Retrieval**
The agent autonomously identifies required filters and synthesizes grounded answers with citations.
![Query Example 1](demo_sources/query_1.png)
![Query Example 2](demo_sources/query_2.png)

## 🏗️ Architecture
- **Agent Framework**: [Deep Agents SDK](https://github.com/langchain-ai/deepagents) (LangGraph + LangChain)
- **Primary Model**: `google_genai:gemini-3.1-pro-preview`
- **Backend**: FastAPI (Python 3.13)
- **Frontend**: Streamlit
- **Vector Store**: ChromaDB (Local Persistent Client)
- **Embeddings**: `gemini-embedding-2-preview` (1536 dimensions)
- **Data Ingestion**: Crawl4AI + Google GenAI File API

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.13+
- [uv](https://github.com/astral-sh/uv) (recommended) or `pip`

### 2. Installation
```bash
uv sync
```

### 3. Environment Setup
Create a `.env` file in the root directory:
```env
BACKEND_URL=http://localhost:8000
GEMINI_API_KEY=your_google_api_key_here
CHROMA_DB_PATH=./chroma_db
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

## 📂 Module Structure
- `app/agents/search_agent/`: The Query Orchestrator for RAG-based consultations.
- `app/agents/extract_agent/`: The Data Extraction Agent for PDF processing.
- `app/rag/`: Vector store management and embedding logic.
- `app/crawler/`: Tools for scraping municipal websites and PDF discovery.
