import chromadb
import os
from dotenv import load_dotenv

load_dotenv()
CHROMA_DB_PATH = os.environ.get("CHROMA_DB_PATH")

client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
collection = client.get_collection(name="ontario_rules")

print(f"Collection count: {collection.count()}")
results = collection.peek(limit=10)

for i in range(len(results['ids'])):
    print(f"ID: {results['ids'][i]}")
    print(f"Metadata: {results['metadatas'][i]}")
    print(f"Document: {results['documents'][i][:100]}...")
    print("-" * 20)
