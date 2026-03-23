# Architecture & Design Specification: Zoning Query AI Agent

## 1. System Overview
This agent is designed to answer complex natural language questions about municipal land use policies and zoning regulations. It uses a multi-step workflow:
1. **Query Parsing:** Extracts structured metadata filters from the user's prompt.
2. **Hybrid Retrieval:** Queries province-specific ChromaDB collections using combined semantic search and metadata filtering.
3. **Grounded Generation:** Synthesizes a response using retrieved context, ensuring every claim is backed by a specific reference.

## 2. Core Technologies & Dependencies
* **Language:** Python 3.12+
* **LLM SDK:** `google-genai`
* **Models:** 
    * `gemini-3.1-flash-lite-preview` (Fast query parsing and intent extraction)
    * `gemini-2.5-flash` (Reasoning and grounded answer synthesis)
* **Vector Database:** `chromadb` (Persistent Local Client)
* **Embeddings:** `gemini-embedding-2-preview` (1536 dimensions)
* **Validation:** `pydantic` (All schemas defined in `@app/agents/schemas.py`)

## 3. High-Level Data Flow

1. **Ingestion Check:** The system identifies the target `province` to select the correct ChromaDB collection (e.g., `ontario_rules`).
2. **Intent Extraction:** The `QueryAnalyzerAgent` parses the query into a `QueryFilters` object.
3. **Context Retrieval:** `ZoningRetriever` builds a ChromaDB `where` clause based on `QueryFilters`. 
4. **Answer Synthesis:** `ZoningAnswerAgent` receives the original query and the retrieved context (documents + metadata).
5. **Structured Output:** Returns a `ZoningResponse` containing the natural language `answer` and a list of `sources` (municipality, URL, and quote).

---

## 4. Module & Component Design

### Package Entry Point (`app/agents/search_agent/__init__.py`)
**Responsibility:** Export the `ZoningQueryOrchestrator` for high-level use.

### Module 1: Query Analyzer (`app/agents/search_agent/analyzer.py`)
**Responsibility:** Map natural language to structured database filters.
* **Logic:** Uses `gemini-3.1-flash-lite-preview` with `response_schema=QueryFilters`.
* **Schema:** `QueryFilters` in `app/agents/schemas.py`.

### Module 2: Zoning Retriever (`app/agents/search_agent/tools.py`)
**Responsibility:** Execute hybrid search against `ZoningRAGStore`.
* **Logic:** 
    1. Selects collection based on `province`.
    2. Maps `QueryFilters` to a ChromaDB `where` clause (dictionary).
    3. Returns a list of grounding context objects.

### Module 3: Answer Agent (`app/agents/search_agent/answerer.py`)
**Responsibility:** Generate the final grounded response.
* **Logic:** Uses `gemini-2.5-flash` with a system instruction to strictly follow the retrieved context.
* **Formatting:** Generates the `answer` in rich **Markdown** (using headers, bolding, bullet points, and tables) to ensure maximum readability in the UI.
* **Schema:** `ZoningResponse` in `app/agents/schemas.py`.

### Module 4: Orchestrator (`app/agents/search_agent/orchestrator.py`)
**Responsibility:** Coordinate the multi-step agentic workflow.
* **Logic:** Executes Analysis -> Retrieval -> Generation sequentially.

---

## 5. Error Handling & Strategy
* **Zero-Results Fallback:** If strict metadata filtering returns no results, the retriever should attempt a "relaxed" search by dropping specific filters (like `geographic_area`) while keeping `municipality` and `policy_type`.
* **Hallucination Guardrails:** The system prompt for the Answer Agent must explicitly forbid answering from internal knowledge if the RAG context is insufficient.

---

## Hard Requirements
-   Validation: use **Pydantic** for schema of data model, all schemas should be defined in `@app/agents/schemas.py`
-   No hardcoded secrets
-   Ensure key steps/processes are well commented against the logic
-   Strictly follow PEP 8 standards for Python code
-   Ensure high cohesion, low coupling
-   Modular, production-style code
-   Ensure well-defined code structure
