# Architecture & Design Specification: Zoning Query AI Agent (Deep Agent SDK)

## 1. System Overview
This agent is designed to answer complex natural language questions about municipal land use policies and zoning regulations. It leverages the **Deep Agents SDK** to manage autonomous planning and hybrid retrieval in a single, unified agentic loop.

## 2. Core Technologies & Dependencies
* **Language:** Python 3.12+
* **LLM SDK:** `langchain-google-genai` & `deepagents`
* **Models:** 
    * `gemini-3.1-pro-preview` (Primary reasoning engine for both analysis and synthesis)
* **Vector Database:** `chromadb` (Persistent Local Client)
* **Embeddings:** `gemini-embedding-2-preview` (1536 dimensions)
* **Validation:** `pydantic` (All schemas defined in `app/schemas.py`)

## 3. High-Level Data Flow (Unified Agent Loop)

1. **User Query:** User asks a natural language question.
2. **Autonomous Reasoning:** The Deep Agent analyzes the query to identify required search filters (municipality, province, policy_type).
3. **Tool Execution:** The agent calls `retrieve_zoning_rules` with the extracted filters.
4. **Context Retrieval:** `ZoningRetriever` performs a hybrid search against ChromaDB.
5. **Grounded Synthesis:** The agent synthesizes the final response using the retrieved context, ensuring source grounding.
6. **Structured Output:** Returns a `ZoningResponse` object.

---

## 4. Module & Component Design

### Package Entry Point (`app/agents/search_agent/__init__.py`)
**Responsibility:** Export the `ZoningQueryOrchestrator`.

### Orchestrator (`app/agents/search_agent/orchestrator.py`)
**Responsibility:** Coordinates the Deep Agent lifecycle.
* **Logic:** Uses `create_deep_agent` with Gemini and custom tools.
* **Tools:** Includes `retrieve_zoning_rules` for RAG access.

### Zoning Retriever (`app/agents/search_agent/tools.py`)
**Responsibility:** Low-level interface for ChromaDB.
* **Logic:** Maps structured filters to ChromaDB `where` clauses and executes vector searches.

---

## 5. Error Handling & Strategy
* **Zero-Results Fallback:** The `retrieve_zoning_rules` tool includes logic to "relax" search filters if a strict search yields no results.
* **Hallucination Guardrails:** System instructions strictly forbid the agent from using internal knowledge when RAG context is unavailable.
