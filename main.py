import os
from typing import List, Optional
from fastapi import FastAPI, APIRouter, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uvicorn

from app.schemas import QueryRequest, ZoningResponse, Source
from app.agents.search_agent.orchestrator import ZoningQueryOrchestrator
from app.rag.vector_store import ZoningRAGStore

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Intelligent Zoning Agent API",
    description="Thin API layer for querying municipal zoning regulations or land use policies via Multi-Agent + RAG.",
    version="0.1.0"
)

# CORS Middleware Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Adjust for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Components (Singleton-like) ---
orchestrator = ZoningQueryOrchestrator()
rag_store = ZoningRAGStore()

# --- API Router ---
router = APIRouter(prefix="/api/v1")

@router.post("/zoning-query", response_model=ZoningResponse)
def api_zoning_query(request: QueryRequest):
    """
    Delegates natural language queries to the ZoningQueryOrchestrator.
    Full multi-agent workflow: Parsing -> Retrieval -> Grounded Synthesis.
    Runs in a thread pool to avoid blocking the event loop.
    """
    try:
        return orchestrator.run(request.query)
    except Exception as e:
        print(f"Error in zoning-query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/rules", response_model=List[Source])
async def api_get_rules(
    municipality: Optional[str] = Query(None),
    policy_type: Optional[str] = Query(None),
    housing_restriction: Optional[str] = Query(None),
    geographic_area: Optional[str] = Query(None),
    province: str = Query("Ontario"),
    limit: int = Query(5, ge=1, le=50)
):
    """
    Directly retrieves structured records from the RAG store via metadata filters.
    Allows searching by municipality, policy type, housing restriction, and geographic area.
    """
    try:
        # Build filter
        where_filter = ZoningRAGStore.filter_build(municipality, policy_type, housing_restriction, geographic_area)

        # Call RAG store
        raw_results = rag_store.get_raw_rules(
            province=province,
            query_filter=where_filter if where_filter else None,
            limit=limit
        )
        
        # Format results into Source models
        formatted_results = ZoningRAGStore.result_formatter(raw_results)
        
        return formatted_results
        
    except Exception as e:
        print(f"Error in rules retrieval: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Include the router
app.include_router(router)

if __name__ == "__main__":
    # Allow port to be set via environment variable for cloud deployment
    port = int(os.environ.get("PORT", 8000))
    uvicorn.run("main:app", host="0.0.0.0", port=port, reload=True)
