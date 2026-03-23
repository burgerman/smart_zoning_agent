import asyncio
import time
import tempfile
import httpx
from typing import List, Dict
from tenacity import retry, stop_after_attempt, wait_exponential
from google import genai
from google.genai import types

# --- PDF Ingestion ---

@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def download_pdf(url: str) -> str:
    """
    Downloads a PDF from a URL to a temporary file and returns the local path.
    """
    print(f"Downloading PDF from: {url}")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        with httpx.stream("GET", url, follow_redirects=True) as r:
            r.raise_for_status()
            for chunk in r.iter_bytes():
                tmp.write(chunk)
        return tmp.name


def download_pdfs(urls: List[str]) -> Dict[str, str]:
    """
    Downloads multiple PDFs and returns a mapping of URL to local path.
    """
    results = {}
    for url in urls:
        try:
            local_path = download_pdf(url)
            results[url] = local_path
        except Exception as e:
            print(f"Failed to download {url}: {e}")
    return results


# --- GenAI File Manager ---

class GenAIFileManager:
    def __init__(self, client: genai.Client):
        self.client = client

    async def upload_and_wait(self, local_path: str) -> types.File:
        """
        Uploads a file to Google GenAI File API and waits for it to become ACTIVE.
        """
        print(f"Uploading {local_path} to GenAI File API...")
        file = self.client.files.upload(file=local_path)

        while file.state.name == "PROCESSING":
            print(f"File {file.name} is processing...")
            await asyncio.sleep(3)
            file = self.client.files.get(name=file.name)

        if file.state.name == "FAILED":
            raise Exception(f"File {file.name} failed to process")

        print(f"File {file.name} is now ACTIVE")
        return file

    async def delete_file(self, file_name: str):
        """
        Deletes a file from the GenAI File API.
        """
        print(f"Deleting file {file_name} from GenAI File API...")
        self.client.files.delete(name=file_name)