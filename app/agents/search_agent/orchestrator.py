import os
from typing import List, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from deepagents import create_deep_agent
from dotenv import load_dotenv

from app.schemas import ZoningResponse, QueryFilters
from app.agents.search_agent.tools import ZoningRetriever

load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

@tool
def retrieve_zoning_rules(
    query_text: str,
    municipality: Optional[str] = None,
    province: Optional[str] = "Ontario",
    policy_type: Optional[str] = None,
    geographic_area: Optional[str] = None,
    housing_restriction: Optional[str] = None,
    is_general_question: bool = False
) -> str:
    """
    Retrieves specific municipal zoning rules from the database using hybrid search.
    
    Use this tool to find regulations about building height, lot size, parking, etc.
    Provide as many filters as possible to narrow down the search.
    """
    retriever = ZoningRetriever()
    filters = QueryFilters(
        municipality=municipality,
        province=province,
        policy_type=policy_type,
        geographic_area=geographic_area,
        housing_restriction=housing_restriction,
        is_general_question=is_general_question
    )
    
    results = retriever.retrieve_context(query_text, filters)
    
    if not results:
        return "No specific zoning regulations were found matching those criteria."
        
    context_blocks = []
    for i, item in enumerate(results):
        meta = item["metadata"]
        block = (
            f"--- Context Block {i+1} ---\n"
            f"Municipality: {meta.get('municipality')}\n"
            f"URL: {meta.get('source_url')}\n"
            f"Rule Content: {item['document']}"
        )
        context_blocks.append(block)
    
    return "\n\n".join(context_blocks)

class ZoningQueryOrchestrator:
    """
    Manages the full end-to-end agentic workflow using the Deep Agents SDK.
    """
    def __init__(self):
        # System instructions specialized for zoning consultation
        system_instruction = (
            "You are an expert municipal zoning consultant. Your goal is to answer questions about "
            "zoning regulations and land use policies in Canada (primarily Ontario).\n\n"
            "WORKFLOW:\n"
            "1. Extract relevant filters (municipality, policy type, etc.) from the user's query.\n"
            "2. Use the 'retrieve_zoning_rules' tool to fetch grounded information from the database.\n"
            "3. Synthesize a professional, Markdown-formatted answer using ONLY the retrieved context.\n\n"
            "STRICT RULES:\n"
            "1. If no relevant context is found, state that you do not have that information.\n"
            "2. NEVER use general knowledge about a city; only use the provided tool output.\n"
            "3. Cite every claim inline by including the municipality and the EXACT PDF URL.\n"
            "4. Format the final output according to the ZoningResponse schema."
        )

        # Using the official Pro model for superior reasoning and grounded synthesis
        self.agent = create_deep_agent(
            model="google_genai:gemini-3-flash-preview",
            tools=[retrieve_zoning_rules],
            system_prompt=system_instruction,
            response_format=ZoningResponse
        )

    def run(self, query: str) -> ZoningResponse:
        """
        Executes the agentic workflow to answer a user's zoning query.
        """
        print(f"Deep Agent Orchestrating query: {query}")
        
        # Invoke the Deep Agent
        # Note: deepagents' agent.invoke returns a dict containing messages and final output
        result = self.agent.invoke(
            {"messages": [("user", query)]}
        )
        
        # Extract the structured output from the agent's response
        if "structured_response" in result and result["structured_response"] is not None:
             return result["structured_response"]
        
        if "structured_output" in result and result["structured_output"] is not None:
             return result["structured_output"]
        
        # Fallback if structured_output is not directly in the result (depends on deepagents version)
        last_msg = result["messages"][-1]
        if hasattr(last_msg, "additional_kwargs") and "structured_output" in last_msg.additional_kwargs:
            return last_msg.additional_kwargs["structured_output"]
        
        if hasattr(last_msg, "parsed") and last_msg.parsed is not None:
            return last_msg.parsed

        return ZoningResponse(answer="Could not generate structured response.", sources=[])
