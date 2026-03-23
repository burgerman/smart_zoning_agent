# API Specification: Municipal Zoning Query Endpoints (`main.py`)

## 1. Overview
This defines the FastAPI-based RESTful API entry point. Its primary role is to serve as a thin interface that delegates all core logic—analysis, retrieval, and synthesis—to the `ZoningQueryOrchestrator` in `@app/agents/search_agent/orchestrator.py`.

## 2. Global Configuration
* **Framework:** FastAPI
* **Routing Prefix:** `/api/v1`
* **CORS Middleware:** Required for frontend interaction.

## 3. Data Schemas
All data models are strictly defined in `@app/schemas.py`.
- **`QueryRequest`**: User query input.
- **`ZoningResponse`**: AI-generated answer with grounded `Source` citations.
- **`Source`**: Municipality name, PDF URL, and verbatim quote.

## 4. Endpoints

### POST /api/v1/zoning-query
**Description:** Submit a natural language question. The request is passed directly to the AI Agent orchestrator.
**Request:** `QueryRequest`
**Response:** `ZoningResponse`

### GET /api/v1/rules
**Description:** Direct access to filtered zoning records from the vector store.
**Query Parameters:**
- `municipality` (string, optional)
- `policy_type` (string, optional)
- `limit` (int, default=10)
**Response:** `list[Source]`

## 5. Cleanliness & Logic Separation
- **No Agent Logic in `main.py`**: The API routes must only handle HTTP-related tasks (input validation, status codes, error responses). 
- **Delegation**: The orchestrator is responsible for parsing intent, hybrid RAG search, and response generation. The response `answer` should be formatted as structured **Markdown** (e.g., using headers, bolding, and bullet points) to ensure maximum readability in the UI.
- **Statelessness**: The API layer remains thin and stateless.
