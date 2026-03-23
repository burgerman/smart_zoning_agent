# Architecture & Design Specification: Municipal Zoning AI Agent & RAG System

## 1. System Overview
This outlines the architecture for an AI Agent designed to automate the extraction of municipal zoning regulations from PDF documents. The system fetches PDFs from provided URLs, processes them using the Google GenAI File API, extracts highly specific zoning metrics using Gemini's native document understanding, and indexes the structured results into a local ChromaDB instance to enable Retrieval-Augmented Generation (RAG).

## 2. Core Technologies & Dependencies
* **Language:** Python 3.12+
* **LLM & Orchestration:** `google-genai` (Official Google GenAI SDK)
* **Target Model:** `gemini-2.5-pro` (Recommended for complex, long-document reasoning and structured extraction)
* **Vector Database:** `chromadb` (Local Persistent Client)
* **Embeddings:** Google GenAI Text Embeddings (`gemini-embedding-2-preview`), dimension (1536 for balanced performance)
* **HTTP/Downloading:** `httpx`
* **Validation/Schema:** `pydantic`
* **Resilience:** `tenacity` (For API rate limits and retries)

## 3. High-Level Architecture & Data Flow

1.  **Ingestion Phase:** Call function `pdf_link_scrape` in @app/crawler/pdf_url_scrape.py that returns a list of urls of PDF. Download the PDF to a temporary local file to handle large documents (100MB+) without memory exhaustion.
 ```python 
    import httpx
    import tempfile
    
    for pdf_url in unique_pdfs:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            with httpx.stream("GET", pdf_url) as r:
                for chunk in r.iter_bytes():
                    tmp.write(chunk)
            local_path = tmp.name
 ```
2. **Extraction Phase:**
    * The Agent uploads the file to the Google GenAI File API and waits for it to be `ACTIVE`. 
    * Gemini extracts key metrics like minimum lot sizes, building heights, dwelling unit restrictions, parking mandates, and permitted housing types.
 ```python
    prompt = "Extract: minimum lot sizes, building heights, dwelling unit restrictions, parking mandates, and permitted housing types. \
                Return: a strict JSON format"
    # Upload to File API (using local_path from Ingestion Phase)
    sample_doc = client.files.upload(file=local_path)
    
    # Poll for ACTIVE state (essential for large PDFs)
    while sample_doc.state.name == "PROCESSING":
        time.sleep(2)
        sample_doc = client.files.get(name=sample_doc.name)
    
    if sample_doc.state.name == "FAILED":
        raise Exception(f"File {sample_doc.name} failed to process")

    response = client.models.generate_content(
      model="gemini-2.5-pro",
      contents=[sample_doc, prompt],
      config=dict(response_mime_type="application/json", response_schema=MunicipalityDocumentExtract)
    )
    extracted_metrics = json.loads(response.text)
 ```
3**Transformation & Indexing Phase (RAG):**
    * The system creates individual vector chunks for *each specific rule* (rather than one chunk per document).
    * The categorical data (municipality, province, policy type, area) is attached as ChromaDB metadata.
    * **Province-Level Indexing:** Rules are stored in collections partitioned by province (e.g., `ontario_zoning_rules`, `bc_zoning_rules`). This keeps vector spaces manageable and logically grouped by provincial regulatory frameworks.
    * The Embedding module generates vectors for these chunks using `gemini-embedding-2-preview`.
    * ChromaDB stores the vectors and metadata locally (defined in @app/rag/vector_store.py).
4**Cleanup:** The system deletes the files from the Google GenAI File API to manage quotas and maintain security hygiene.

---

## 4. Module & Component Design

### Module 1: `pdf_ingestion.py` (Stream to Disk)
**Responsibility:** Securely stream PDF files from a list of URLs (returned by `pdf_link_scrape`) to temporary local storage.
* **Function:** `download_pdfs(urls: list[str]) -> dict[str, str]`
    * *Implementation:* Uses `httpx.stream("GET", url)` to write chunks to `tempfile.NamedTemporaryFile`.
    * *Resilience:* Uses `@retry` from `tenacity` for HTTP errors.

### Module 2: `genai_file_manager.py` (File API Lifecycle)
**Responsibility:** Manage the lifecycle of files in the Google GenAI environment.
* **Class:** `GenAIFileManager`
    * **Method:** `upload_and_wait(local_path: str) -> genai.types.File`
        * Uploads the PDF. Polls `client.files.get` until `state == "ACTIVE"`.
    * **Method:** `delete_file(file_name: str)`
        * Immediate cleanup to manage storage quotas.

### Module 3: `@app/agents/extract_agent/agent.py` (Extraction Agent)
**Responsibility:** Interface with Gemini to extract structured regulatory data.
* **Data Schema (Pydantic):**
    ```python
    class ZoningRule(BaseModel):
            policy_type: str = Field(description="One of: 'lot_size', 'building_height', 'parking_mandates', 'dwelling_restrictions', 'permitted_housing'")
            geographic_area: str = Field(description="The specific zone name, e.g., 'R-1 Residential'")
            housing_restriction: str = Field(description="e.g., 'Single-Family Only', 'ADUs Permitted'")
            metric_value: str = Field(description="The actual requirement, e.g., 'Maximum 35 feet'")
            source_context_quote: str = Field(description="Verbatim quote from the PDF for RAG grounding")

    class MunicipalityDocumentExtract(BaseModel):
            municipality_name: str
            province: str
            county_or_region: str
            rules: list[ZoningRule]
    ```
* **Class:** `ZoningAgent`
    * **Method:** `extract_zoning_data(file: genai.types.File) -> MunicipalityDocumentExtract`
        * Uses `client.models.generate_content` with `response_schema=MunicipalityDocumentExtract`.

### Module 4: `@app/rag/vector_store.py` (RAG Integration)
**Responsibility:** Transform extracted rules into individual vector documents.
* **Class:** `ZoningRAGStore`
    * **Method:** `upsert_extracted_data(data: MunicipalityDocumentExtract, source_url: str)`
        * *Logic:* Iterates through `data.rules`. Each rule becomes exactly one document.
        * *Metadata:* Attaches `municipality`, `province`, `policy_type`, and `source_url`.
        * *Implementation:* Calls `self.upsert_rules(...)` as defined in the RAG store.
---

## 5. Google GenAI Best Practices & Standards Applied

1.  **Stateless File Management:** By immediately deleting files via the File API after extraction, the system adheres to strict data privacy and quota management practices.
2.  **Deterministic Outputs:** Utilizing `response_schema` ensures the LLM returns an exact JSON structure, eliminating the need for brittle regex parsing of the model's output.
3.  **Source Grounding:** The `source_context_quotes` field in the schema ensures that whenever the RAG system retrieves data, it has the exact verbatim text from the PDF to cite, reducing hallucination risks during the "Generation" phase of RAG.
4.  **Asynchronous Polling:** The design explicitly accounts for the asynchronous nature of the File API by mandating a polling mechanism for the `ACTIVE` state before prompting the model.

## 6. Hard Requirements on Engineering
-   Validation: use **Pydantic** for schema of data model, all schemas should be defined in `@app/agents/schemas.py`
-   No hardcoded secrets
-   Ensure key steps are well commented against the logic
-   Strictly follow PEP 8 standards for Python code
-   Ensure high cohesion, low coupling
-   Modular, production-style code for AI Agent app
-   Ensure well-defined code structure