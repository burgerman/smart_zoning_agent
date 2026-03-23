# Architecture & Design Specification: Municipal Zoning Extraction Agent (Deep Agent SDK)

## 1. System Overview
This outlines the architecture for an AI Agent designed to automate the extraction of municipal zoning regulations from PDF documents. It uses the **Deep Agents SDK** to orchestrate the multi-step lifecycle of ingestion, GenAI-based parsing, and vector indexing.

## 2. Core Technologies & Dependencies
* **Language:** Python 3.12+
* **LLM & Orchestration:** `deepagents` (Agent Harness), `langchain-google-genai`
* **Parsing Engine:** `google-genai` (Official SDK for File API and document understanding)
* **Target Model:** `gemini-3.1-pro-preview` (Pro model for superior document reasoning)
* **Vector Database:** `chromadb`
* **Embeddings:** `gemini-embedding-2-preview`
* **Validation:** `pydantic`

## 3. High-Level Architecture & Data Flow (Deep Agent Workflow)

The agent autonomously manages the following sequence:

1. **Ingestion:** Downloads the PDF from a URL to a temporary local disk.
2. **File Preparation:** Uploads the local file to the Google GenAI File API and waits for the `ACTIVE` state.
3. **Structured Extraction:** Gemini parses the file natively (using the File API resource) into structured `MunicipalityDocumentExtract` JSON data.
4. **Vector Transformation:** Each extracted rule is transformed into a vector chunk with relevant municipality metadata.
5. **Persistence:** The chunks are indexed into province-specific collections in ChromaDB.
6. **Cleanup:** The agent ensures local temporary files and remote File API resources are deleted after processing.

---

## 4. Module & Component Design

### Orchestrator (`app/agents/extract_agent/agent.py`)
**Responsibility:** Defines the `ZoningAgent` and the tools it orchestrates.
* **Logic:** Uses `create_deep_agent` with a set of task-specific tools.
* **Tools:**
    * `download_zoning_pdf`: Fetches the document.
    * `upload_zoning_to_genai`: Prepares it for Gemini's document reasoning.
    * `extract_rules_from_file`: Performs the JSON extraction.
    * `index_extracted_zoning_data`: Handles vector storage.
    * `cleanup_extraction_resources`: Manages system hygiene.

### GenAI File Manager (`app/agents/extract_agent/tools.py`)
**Responsibility:** Low-level utility for managing the Google GenAI environment.

### RAG Integration (`app/rag/vector_store.py`)
**Responsibility:** Handles the storage and querying of zoning rules in ChromaDB.

---

## 5. Engineering Best Practices
- **Atomic Operations:** Each tool is responsible for one specific task in the pipeline.
- **State Management:** The Deep Agent tracks the current step in the workflow and handles retries or failures.
- **Security:** GenAI resources are ephemeral and deleted immediately after the task completion.
- **Source Grounding:** Verbatim quotes are extracted for every rule to ensure future RAG search results are accurate and verifiable.
