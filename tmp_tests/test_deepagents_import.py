from deepagents import create_deep_agent
from langchain_google_genai import ChatGoogleGenerativeAI
import os
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

try:
    llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", google_api_key=GEMINI_API_KEY)
    agent = create_deep_agent(model=llm)
    print("Successfully created deep agent!")
except Exception as e:
    print(f"Error: {e}")
