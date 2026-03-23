import os
from typing import List
from google import genai
from google.genai import types
from dotenv import load_dotenv

from app.schemas import ZoningResponse

load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

class ZoningAnswerAgent:
    """
    Synthesizes a response grounded in retrieved RAG context using Gemini Flash.
    """
    def __init__(self, model_name: str = "gemini-2.5-flash"):
        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model_name = model_name

    def generate_answer(self, user_query: str, context: List[dict]) -> ZoningResponse:
        """
        Generates a reference-based answer grounded in retrieved context.
        """
        if not context:
            return ZoningResponse(
                answer="I couldn't find any zoning regulations matching your criteria in the database.",
                sources=[]
            )

        # Build a context string from retrieved RAG results
        context_blocks = []
        for i, item in enumerate(context):
            meta = item["metadata"]
            block = (
                f"--- Source {i+1} ---\n"
                f"Municipality: {meta.get('municipality')}\n"
                f"URL: {meta.get('source_url')}\n"
                f"Content: {item['document']}"
            )
            context_blocks.append(block)
        
        context_str = "\n\n".join(context_blocks)

        system_instruction = (
            "You are an expert municipal zoning consultant. Answer the user's question "
            "using ONLY the provided retrieved context. \n\n"
            "STRICT RULES:\n"
            "1. If the context does not contain the answer, state that you do not have the information.\n"
            "2. NEVER use outside knowledge or general reasoning not supported by the context.\n"
            "3. Cite every claim by including the source municipality and the EXACT PDF URL inline (e.g., '... according to the City of Waterloo (https://...)').\n"
            "4. Return a JSON response matching the ZoningResponse schema."
        )

        try:
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=f"User Query: {user_query}\n\nRetrieved Context:\n{context_str}",
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json",
                    response_schema=ZoningResponse
                )
            )
            return response.parsed
        except Exception as e:
            print(f"Error generating answer: {e}")
            return ZoningResponse(
                answer="An error occurred while generating the answer. Please try again.",
                sources=[]
            )
