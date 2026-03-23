import os
from pathlib import Path
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.types import Collection
from chromadb.utils.embedding_functions import GoogleGeminiEmbeddingFunction
from dotenv import load_dotenv
from app.schemas import Source

load_dotenv()
GEMINI_API_KEY2 = os.environ.get("GEMINI_API_KEY2")

# --- Storage Configuration (Environment-Based) ---
CHROMA_DB_PATH = os.environ.get("CHROMA_DB_PATH")

class ZoningRAGStore:
    def __init__(
        self, 
        persist_directory: str | Path = CHROMA_DB_PATH,
        embedding_model: str = "gemini-embedding-2-preview",
        dimension: int = 1536
    ):
        """
        Initializes the ChromaDB persistent client with configurable embedding settings.
        
        Args:
            persist_directory: Local path for the ChromaDB storage.
            embedding_model: The Google GenAI model to use for embeddings.
            dimension: The vector dimension (e.g., 1536 for gemini-embedding-2-preview).
        """
        # Ensure persist_directory is a string for ChromaDB compatibility
        self.persist_directory = str(persist_directory)
        self.chroma_client = chromadb.PersistentClient(path=self.persist_directory)
        self.embedding_model = embedding_model
        self.dimension = dimension

    def get_embedding_function(self, task_type: str = "RETRIEVAL_DOCUMENT") -> GoogleGeminiEmbeddingFunction:
        """
        Configures the Gemini Embedding function using instance parameters.
        """
        return GoogleGeminiEmbeddingFunction(
            api_key_env_var="GEMINI_API_KEY2",
            model_name=self.embedding_model,
            dimension=self.dimension,
            task_type=task_type
        )

    def get_collection(self, province: str) -> Collection:
        """
        Retrieves or creates a collection for a specific province.
        """
        collection_name = f"{province.lower().replace(' ', '_')}_rules"
        
        # Ensure the embedding function is attached with the configured model and dimension
        emb_func = self.get_embedding_function(task_type="RETRIEVAL_DOCUMENT")
        
        return self.chroma_client.get_or_create_collection(
            name=collection_name,
            embedding_function=emb_func
        )

    def upsert_rules(self, province: str, ids: List[str], docs: List[str], metadatas: List[Dict[str, Any]]):
        """
        Upserts zoning rules into the province-specific collection.
        """
        collection = self.get_collection(province)
        collection.upsert(
            ids=ids,
            documents=docs,
            metadatas=metadatas
        )

    def query_rules(self, province: str, query_text: str, query_filter: Optional[Dict] = None, n_results: int = 3) -> Dict[str, Any]:
        """
        Performs a search in the province-specific collection.
        """
        collection = self.get_collection(province)
        
        results = collection.query(
            query_texts=[query_text],
            where=query_filter,
            n_results=n_results,
            include=["documents", "metadatas", "distances"]
        )
        return results

    def get_raw_rules(self, province: str, query_filter: Optional[Dict] = None, limit: int = 10) -> Dict[str, Any]:
        """
        Retrieves rules based solely on metadata filters (no vector search).
        Useful for data browsing and extraction.
        """
        collection = self.get_collection(province)
        results = collection.get(
            where=query_filter,
            limit=limit,
            include=["documents", "metadatas"]
        )
        return results


    @staticmethod
    def filter_build(municipality: Optional[str], \
                     policy_type: Optional[str], \
                     housing_restriction: Optional[str], \
                     geographic_area: Optional[str]) -> Dict[str, str]:
        custom_filter = {}
        if municipality:
            custom_filter["municipality"] = municipality
        if policy_type:
            custom_filter["policy_type"] = policy_type
        if housing_restriction:
            custom_filter["housing_restriction"] = housing_restriction
        if geographic_area:
            custom_filter["geographic_area"] = geographic_area
        return custom_filter

    @staticmethod
    def result_formatter(raw_rules : Dict[str, Any]) -> []:
        formatted_sources = []
        if raw_rules and raw_rules.get("documents"):
            for i in range(len(raw_rules["documents"])):
                meta = raw_rules["metadatas"][i]
                formatted_sources.append(Source(
                    municipality=meta.get("municipality", "Unknown"),
                    source_url=meta.get("source_url", ""),
                    quote=meta.get("source_context_quote", raw_rules["documents"][i])
                ))
        return formatted_sources