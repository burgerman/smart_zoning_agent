from typing import List, Dict, Any, Optional
from app.rag.vector_store import ZoningRAGStore
from app.schemas import QueryFilters

class ZoningRetriever:
    """
    Handles context retrieval from ChromaDB using hybrid search (vector + metadata).
    """
    def __init__(self):
        self.rag_store = ZoningRAGStore()

    def _build_where_clause(self, filters: QueryFilters) -> Optional[Dict[str, Any]]:
        """
        Maps QueryFilters fields to a ChromaDB-compatible metadata filter dictionary.
        """
        where_conditions = []
        
        # Filter mapping based on available metadata in ChromaDB
        if filters.municipality:
            where_conditions.append({"municipality": filters.municipality})
        if filters.policy_type:
            where_conditions.append({"policy_type": filters.policy_type})
        if filters.geographic_area:
            where_conditions.append({"geographic_area": filters.geographic_area})
        if filters.housing_restriction:
            where_conditions.append({"housing_restriction": filters.housing_restriction})

        if not where_conditions:
            return None
        
        # ChromaDB requires a specific structure for multiple filters
        if len(where_conditions) == 1:
            return where_conditions[0]
        
        return {"$and": where_conditions}

    def retrieve_context(self, query_text: str, filters: QueryFilters, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Performs a hybrid search and implements a fallback mechanism for robustness.
        """
        province = filters.province or "Ontario"
        where_clause = self._build_where_clause(filters)
        
        print(f"Executing hybrid search for {province} with filters: {where_clause}")
        
        results = self.rag_store.query_rules(
            province=province,
            query_text=query_text,
            query_filter=where_clause,
            n_results=top_k
        )
        
        # Check if results are empty or none
        is_empty = (
            not results or 
            not results.get("documents") or 
            len(results["documents"]) == 0 or
            not results["documents"][0]
        )

        # Zero-Results Fallback: Relax metadata constraints if no results found
        if is_empty and where_clause:
            print("No matches found with strict filters. Attempting relaxed search...")
            # Keep municipality/policy but drop more specific neighborhood/restriction filters
            relaxed_filters = QueryFilters(
                municipality=filters.municipality,
                policy_type=filters.policy_type,
                province=filters.province,
                is_general_question=True
            )
            relaxed_where = self._build_where_clause(relaxed_filters)
            
            results = self.rag_store.query_rules(
                province=province,
                query_text=query_text,
                query_filter=relaxed_where,
                n_results=top_k
            )

        # Transform raw ChromaDB response into a structured list for the generation agent
        formatted_context = []
        if results and results.get("documents") and results["documents"][0]:
            for i in range(len(results["documents"][0])):
                formatted_context.append({
                    "document": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else None
                })
        
        return formatted_context
