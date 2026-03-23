import chromadb
import os
from dotenv import load_dotenv

load_dotenv()
CHROMA_DB_PATH = os.environ.get("CHROMA_DB_PATH")

client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
collections = client.list_collections()

for col in collections:
    print(f"Collection: {col.name}, Count: {col.count()}")
