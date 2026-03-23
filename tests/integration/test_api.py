import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from main import app
from app.schemas import ZoningResponse, Source

client = TestClient(app)

@pytest.fixture
def mock_orchestrator():
    """Mock the ZoningQueryOrchestrator singleton."""
    with patch("main.orchestrator") as mock:
        yield mock

@pytest.fixture
def mock_rag_store():
    """Mock the ZoningRAGStore singleton."""
    with patch("main.rag_store") as mock:
        yield mock

def test_zoning_query_endpoint(mock_orchestrator):
    """
    Verifies that the POST /api/v1/zoning-query endpoint correctly 
    calls the orchestrator and returns a valid ZoningResponse.
    """
    # Define dummy response data
    mock_response = ZoningResponse(
        answer="In the City of Waterloo, the maximum building height in R-1 zones is 10.5 meters.",
        sources=[
            Source(
                municipality="City of Waterloo",
                source_url="https://www.waterloo.ca/media/ybpnbhdm/zoning-by-law-2018-050.pdf",
                quote="The maximum height for any primary building in the R-1 residential zone shall not exceed 10.5 meters."
            )
        ]
    )
    
    # Configure mock to return the dummy response
    mock_orchestrator.run.return_value = mock_response
    
    # Send request to the FastAPI endpoint
    response = client.post(
        "/api/v1/zoning-query",
        json={"query": "What is the building height limit in Waterloo R-1?"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert "answer" in data
    assert "sources" in data
    assert data["answer"] == mock_response.answer
    assert len(data["sources"]) == 1
    assert data["sources"][0]["municipality"] == "City of Waterloo"
    mock_orchestrator.run.assert_called_once_with("What is the building height limit in Waterloo R-1?")

def test_get_rules_endpoint(mock_rag_store):
    """
    Verifies that the GET /api/v1/rules endpoint correctly filters 
    records and returns a list of Source objects.
    """
    # Define dummy raw rules (mimicking ChromaDB .get() output)
    mock_raw_rules = {
        "documents": ["Rule document text"],
        "metadatas": [{
            "municipality": "Waterloo",
            "source_url": "https://www.waterloo.ca/media/ybpnbhdm/zoning-by-law-2018-050.pdf",
            "source_context_quote": "Exact quote from document"
        }]
    }
    
    # Define dummy formatted sources
    mock_sources = [
        Source(
            municipality="Waterloo",
            source_url="https://www.waterloo.ca/media/ybpnbhdm/zoning-by-law-2018-050.pdf",
            quote="Exact quote from document"
        )
    ]
    
    # Configure mocks
    # Note: filter_build is static, but we mock the rag_store instance methods
    mock_rag_store.get_raw_rules.return_value = mock_raw_rules
    # We must also mock the static formatter if we want to isolate, 
    # but since it's simple logic, we can just let it run or mock it.
    # To keep it simple, we mock the final result returned by the RAG store's utility functions
    # as they would be called in the route.
    
    with patch("app.rag.vector_store.ZoningRAGStore.result_formatter") as mock_formatter:
        mock_formatter.return_value = mock_sources
        
        # Send GET request with query parameters
        response = client.get(
            "/api/v1/rules",
            params={"municipality": "Waterloo", "policy_type": "building_height"}
        )
        
        # Assertions
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) == 1
        assert data[0]["municipality"] == "Waterloo"
        
        # Verify get_raw_rules was called with the expected filter
        expected_filter = {"municipality": "Waterloo", "policy_type": "building_height"}
        mock_rag_store.get_raw_rules.assert_called_once()
        args, kwargs = mock_rag_store.get_raw_rules.call_args
        assert kwargs["query_filter"] == expected_filter

def test_zoning_query_error_handling(mock_orchestrator):
    """
    Ensures that errors in the orchestrator are caught and returned as HTTP 500.
    """
    mock_orchestrator.run.side_effect = Exception("GEMINI_API_ERROR")
    
    response = client.post(
        "/api/v1/zoning-query",
        json={"query": "Invalid query"}
    )
    
    assert response.status_code == 500
    assert "GEMINI_API_ERROR" in response.json()["detail"]
