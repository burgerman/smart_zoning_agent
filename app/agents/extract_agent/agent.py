import asyncio
import os
import json
import hashlib
from typing import Optional
from google import genai
from google.genai import types, errors
from langchain_core.tools import tool
from deepagents import create_deep_agent
from dotenv import load_dotenv

from app.crawler.constants import MUNICIPALITIES_SEED
from app.agents.extract_agent.tools import GenAIFileManager, download_pdf
from app.schemas import MunicipalityDocumentExtract
from app.crawler.pdf_url_scrape import pdf_link_scrape
from app.rag.vector_store import ZoningRAGStore

load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# --- Tools for Extraction Agent ---

@tool
def download_zoning_pdf(url: str) -> str:
    """Downloads a municipal zoning PDF from a URL and returns the local file path."""
    return download_pdf(url)

@tool
async def upload_zoning_to_genai(local_path: str) -> str:
    """Uploads a PDF to the Google GenAI File API and returns its resource name."""
    client = genai.Client(api_key=GEMINI_API_KEY)
    file_manager = GenAIFileManager(client)
    genai_file = await file_manager.upload_and_wait(local_path)
    return genai_file.name

@tool
def extract_rules_from_file(file_name: str) -> MunicipalityDocumentExtract:
    """
    Uses Gemini to extract structured zoning data from an uploaded file resource.
    Extracts metrics like building height, lot size, and parking requirements.
    """
    client = genai.Client(api_key=GEMINI_API_KEY)
    file = client.files.get(name=file_name)
    
    prompt = (
        "Extract: minimum lot sizes, building heights, dwelling unit restrictions, "
        "parking mandates, permitted housing types, setbacks, and density regulations. "
        "Return a strict JSON format following the provided schema."
    )
    
    response = client.models.generate_content(
        model="gemini-2.5-pro", # Use a Pro model for complex document understanding
        contents=[
            types.Part.from_uri(file_uri=file.uri, mime_type=file.mime_type),
            prompt
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=MunicipalityDocumentExtract
        )
    )
    return response.parsed

@tool
def index_extracted_zoning_data(data: MunicipalityDocumentExtract, source_url: str) -> str:
    """Transforms extracted rules into individual vector documents and stores them in RAG."""
    rag_store = ZoningRAGStore()
    
    ids = []
    docs = []
    metadatas = []
    
    for rule in data.rules:
        id_seed = (
            f"{data.municipality_name}|"
            f"{rule.geographic_area}|"
            f"{rule.policy_type}|"
            f"{rule.metric_value}|"
            f"{source_url}"
        ).lower()
        
        rule_hash = hashlib.sha256(id_seed.encode()).hexdigest()
        municipality_slug = data.municipality_name.lower().replace(" ", "_")
        rule_id = f"{municipality_slug}_{rule.policy_type}_{rule_hash[:16]}"
        
        doc_content = (
            f"Municipality: {data.municipality_name}\n"
            f"Zone: {rule.geographic_area}\n"
            f"Policy: {rule.policy_type}\n"
            f"Restriction: {rule.housing_restriction}\n"
            f"Value: {rule.metric_value}\n"
            f"Context: {rule.source_context_quote}"
        )
        
        metadata = {
            "municipality": data.municipality_name,
            "province": data.province,
            "county_or_region": data.county_or_region,
            "policy_type": rule.policy_type,
            "geographic_area": rule.geographic_area,
            "housing_restriction": rule.housing_restriction,
            "source_url": source_url
        }
        
        ids.append(rule_id)
        docs.append(doc_content)
        metadatas.append(metadata)
        
    rag_store.upsert_rules(
        province=data.province,
        ids=ids,
        docs=docs,
        metadatas=metadatas
    )
    return f"Successfully indexed {len(data.rules)} rules for {data.municipality_name}."

@tool
async def cleanup_extraction_resources(local_path: Optional[str] = None, file_name: Optional[str] = None) -> str:
    """Deletes temporary local files and GenAI File API resources to save space."""
    if local_path and os.path.exists(local_path):
        os.remove(local_path)
    if file_name:
        client = genai.Client(api_key=GEMINI_API_KEY)
        client.files.delete(name=file_name)
    return "Cleanup completed."

# --- Extraction Agent Class ---

class ZoningAgent:
    def __init__(self, model_name: str = "google_genai:gemini-2.5-pro"):
        system_instruction = (
            "You are a specialized Data Extraction Agent for municipal zoning. "
            "Your task is to process a PDF from a given URL and index its regulations.\n\n"
            "MANDATORY SEQUENCE:\n"
            "1. download_zoning_pdf: Get the file locally.\n"
            "2. upload_zoning_to_genai: Prepare it for Gemini's deep parsing.\n"
            "3. extract_rules_from_file: Get the structured JSON data.\n"
            "4. index_extracted_zoning_data: Store the results for RAG search.\n"
            "5. cleanup_extraction_resources: ALWAYS delete temporary files and GenAI resources.\n\n"
            "If any step fails, report the error and ensure cleanup is attempted."
        )

        self.agent = create_deep_agent(
            model=model_name,
            tools=[
                download_zoning_pdf,
                upload_zoning_to_genai,
                extract_rules_from_file,
                index_extracted_zoning_data,
                cleanup_extraction_resources
            ],
            system_prompt=system_instruction
        )

    async def process_pdf(self, url: str):
        """
        Orchestrates the full lifecycle using the Deep Agent (Async).
        """
        print(f"Deep Extraction Agent processing: {url}")
        
        prompt = f"Please process the zoning PDF at this URL: {url}. Extract and index all zoning rules."
        
        try:
            # Use ainvoke for handling asynchronous tool calls
            result = await self.agent.ainvoke({"messages": [("user", prompt)]})
            
            last_message = result["messages"][-1].content
            print(f"Agent result: {last_message}")
            return last_message
        except Exception as e:
            print(f"Error during deep agent processing: {e}")
            raise e

async def main():
    for municipality in MUNICIPALITIES_SEED:
        unique_pdfs = await pdf_link_scrape(municipality=municipality, province="Ontario", country="Canada", query_term="zoning")
        if not unique_pdfs:
            print(f"No PDF links found for {municipality}.")
            continue
        
        agent = ZoningAgent()
        # For a quick test, we only process the first PDF
        for pdf_url in unique_pdfs[:1]:
            try:
                await agent.process_pdf(pdf_url)
            except Exception as e:
                print(f"Failed to process {pdf_url}: {e}")

if __name__ == "__main__":
    asyncio.run(main())
