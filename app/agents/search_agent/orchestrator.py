from app.schemas import ZoningResponse
from app.agents.search_agent.analyzer import QueryAnalyzerAgent
from app.agents.search_agent.tools import ZoningRetriever
from app.agents.search_agent.answerer import ZoningAnswerAgent

class ZoningQueryOrchestrator:
    """
    Manages the full end-to-end agentic workflow by coordinating sub-agents.
    """
    def __init__(self):
        self.analyzer = QueryAnalyzerAgent()
        self.retriever = ZoningRetriever()
        self.answer_agent = ZoningAnswerAgent()

    def run(self, query: str) -> ZoningResponse:
        """
        Executes the multi-step workflow: Analysis -> Retrieval -> Generation.
        """
        print(f"Orchestrating query: {query}")
        
        # 1. Parsing and Metadata Extraction
        filters = self.analyzer.extract_filters(query)
        
        # 2. Hybrid RAG Search
        context = self.retriever.retrieve_context(query, filters)
        
        # 3. Reference-Grounded Synthesis
        return self.answer_agent.generate_answer(query, context)
