import os
import litellm
from dotenv import load_dotenv

load_dotenv()
api_key = os.environ.get("GEMINI_API_KEY")

print(f"Testing Gemini Embedding with key: {api_key[:10]}...")

try:
    response = litellm.embedding(
        model="gemini/gemini-embedding-2-preview",
        input=["Hello world"],
        api_key=api_key
    )
    print("Success!")
    print(f"Embedding size: {len(response.data[0]['embedding'])}")
except Exception as e:
    print(f"Error: {e}")
