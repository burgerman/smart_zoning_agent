import asyncio
import json
from app.agents.search_agent.orchestrator import ZoningQueryOrchestrator

def test_zoning_agent(query: str):
    """
    Runs a test query through the ZoningQueryOrchestrator and prints the results.
    """
    orchestrator = ZoningQueryOrchestrator()
    print(f"\n--- Testing Query: {query} ---")
    
    try:
        response = orchestrator.run(query)
        print("\n--- AI Agent Answer ---")
        print(response.answer)
        
        print("\n--- Sources ---")
        for i, source in enumerate(response.sources):
            print(f"[{i+1}] Municipality: {source.municipality}")
            print(f"    URL: {source.source_url}")
            print(f"    Quote: {source.quote}")
            
    except Exception as e:
        print(f"Error during test: {e}")

if __name__ == "__main__":
    # Test cases for Waterloo
    queries = [
        "What are the building height restrictions in Waterloo?",
        "What is the minimum lot size for residential areas in Waterloo?",
        "Are ADUs or additional residential units permitted in Waterloo?"
    ]
    
    for q in queries:
        test_zoning_agent(q)
        print("="*50)
