import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

from app.schemas import QueryFilters

load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

class QueryAnalyzerAgent:
    """
    Parses natural language queries into structured filters using Gemini Flash.
    """
    def __init__(self, model_name: str = "gemini-3.1-flash-lite-preview"):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model_name = model_name

    def extract_filters(self, user_query: str) -> QueryFilters:
        """
        Extracts structured filters from the user query.
        """
        prompt = (
            "Analyze the following user query about municipal zoning regulations. "
            "Extract search filters: municipality, province, policy_type, geographic_area, "
            "and housing_restriction. Set is_general_question to true if the question is "
            "broad or lacks specific filters."
        )
        
        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=f"{prompt}\n\nUser Query: {user_query}",
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=QueryFilters
                )
            )
            return response.parsed
        except Exception as e:
            print(f"Error extracting filters: {e}")
            # Robust fallback for processing errors
            return QueryFilters(is_general_question=True)
