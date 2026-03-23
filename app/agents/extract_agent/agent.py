import asyncio
import os
import json
import hashlib
from google import genai
from google.genai import types, errors
from dotenv import load_dotenv

from app.crawler.constants import MUNICIPALITIES_SEED
from app.agents.extract_agent.tools import GenAIFileManager, download_pdf
from app.schemas import MunicipalityDocumentExtract
from app.crawler.pdf_url_scrape import pdf_link_scrape
from app.rag.vector_store import ZoningRAGStore

load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

# --- Extraction Agent ---

class ZoningAgent:
    def __init__(self, model_name: str = "gemini-3.1-flash-lite-preview"):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model_name = model_name
        self.file_manager = GenAIFileManager(self.client)
        self.rag_store = ZoningRAGStore()

    def extract_zoning_data(self, file: types.File) -> MunicipalityDocumentExtract:
        """
        Uses Gemini to extract structured zoning data from an uploaded file.
        """
        prompt = (
            "Extract: minimum lot sizes, building heights, dwelling unit restrictions, "
            "parking mandates, permitted housing types, setbacks, and density regulations. "
            "Return a strict JSON format following the provided schema."
        )
        
        print(f"Extracting zoning data from {file.name} using {self.model_name}...")
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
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
        except errors.ClientError as e:
            if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                print(f"CRITICAL: Gemini API Quota Exhausted (429). Stopping process.")
                raise e # Re-raise to be caught by the main loop
            raise e

    async def process_pdf(self, url: str):
        """
        Full lifecycle: download, upload, extract, index, and cleanup.
        """
        local_path = None
        genai_file = None
        try:
            # 1. Ingestion
            local_path = download_pdf(url)
            
            # 2. Upload
            genai_file = await self.file_manager.upload_and_wait(local_path)
            
            # 3. Extraction
            extracted_data = self.extract_zoning_data(genai_file)
            
            # 4. Indexing (RAG)
            self.upsert_extracted_data(extracted_data, url)
            
            print(f"Successfully processed {url}")
            return extracted_data
            
        finally:
            # 5. Cleanup
            if local_path and os.path.exists(local_path):
                os.remove(local_path)
            if genai_file:
                await self.file_manager.delete_file(genai_file.name)

    def upsert_extracted_data(self, data: MunicipalityDocumentExtract, source_url: str):
        """
        Transforms extracted rules into individual vector documents and stores them.
        """
        print(f"Indexing {len(data.rules)} rules for {data.municipality_name}, {data.province}...")
        
        ids = []
        docs = []
        metadatas = []
        
        for rule in data.rules:
            # Create a unique, stable ID based on rule content and source.
            # Including geographic_area and metric_value ensures uniqueness within the document.
            # Including source_url ensures different documents don't collide.
            id_seed = (
                f"{data.municipality_name}|"
                f"{rule.geographic_area}|"
                f"{rule.policy_type}|"
                f"{rule.metric_value}|"
                f"{source_url}"
            ).lower()
            
            # Using SHA-256 for better collision resistance
            rule_hash = hashlib.sha256(id_seed.encode()).hexdigest()
            
            # Keep a readable prefix for easier debugging in the database
            municipality_slug = data.municipality_name.lower().replace(" ", "_")
            rule_id = f"{municipality_slug}_{rule.policy_type}_{rule_hash[:16]}"
            
            # Create a descriptive document string for embedding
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
            
        self.rag_store.upsert_rules(
            province=data.province,
            ids=ids,
            docs=docs,
            metadatas=metadatas
        )

async def main():
    for municipality in MUNICIPALITIES_SEED:
        unique_pdfs = await pdf_link_scrape(municipality=municipality, province="Ontario", country="Canada", query_term="zoning")
        if not unique_pdfs:
            print(f"No PDF links found for {municipality}.")
            continue
        
        agent = ZoningAgent(model_name="gemini-3.1-flash-lite-preview")
        # For a quick test, we only process the first PDF
        for pdf_url in unique_pdfs[:1]:
            try:
                data = await agent.process_pdf(pdf_url)
                print("\n--- Extracted Data ---")
                print(json.dumps(data.model_dump(), indent=2))
            except errors.ClientError as e:
                if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                    print(f"Quitting due to API quota exhaustion for: {pdf_url}")
                    return # Exit the entire script
                print(f"Skipping PDF due to API error: {e}")
            except Exception as e:
                print(f"Error processing PDF {pdf_url}: {e}")

if __name__ == "__main__":
    asyncio.run(main())
