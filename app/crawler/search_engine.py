import serpapi
import os
from dotenv import load_dotenv
from app.crawler.tools import get_municipality_location, get_longest_common_prefix

load_dotenv()
SERP_API_KEY = os.environ.get("SERP_API_KEY")

def get_start_url(raw_title=None, province=None, country=None, raw_site="https://www.*.ca", query_term="zoning") -> str:
    if raw_title is None:
        raise ValueError("The title of municipality must be provided")
    client = serpapi.Client(api_key=SERP_API_KEY)
    if province is not None and country is not None:
        location = get_municipality_location(raw_title, province, country)
    elif country is not None:
        location = get_municipality_location(raw_title, country)
    elif province is not None:
        location = get_municipality_location(raw_title, province)
    else:
        location = get_municipality_location(raw_title)
    site = raw_site.replace("https://", "")
    query = {
      "engine": "google",
      "q": f"""site:{site} intitle:"{query_term}""",
      "location": f"{location}",
      "hl": "en",
      "gl": "ca",
      "google_domain": "google.ca"
    }
    print(f"Query: {query}")
    results = client.search(query)
    start_url = get_longest_common_prefix(results)
    if start_url is None:
        raise ValueError("The start url not found. Please check the parameters of query")
    return start_url

