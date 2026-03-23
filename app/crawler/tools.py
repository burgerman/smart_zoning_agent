import os
import re
import json
from app.crawler.constants import MUNICIPALITIES_SEED_PATH


def get_longest_common_prefix(raw_json:dict) -> str:
    # Step 1: Extract all the URLs
    results = raw_json.get("organic_results")
    if not results or not isinstance(results, list):
        return None
    top_3_results = results[:3]
    links = [item.get("link") for item in top_3_results if item.get("link")]
    if not links:
        return None
    # Step 2: Find the longest common part of URLs
    longest_common_url = os.path.commonprefix(links)
    print(longest_common_url)
    return longest_common_url

def get_municipality_location(raw_title, province="Ontario", country="Canada") -> str:
    patterns = r'town of|township of|city of|municipality of|county of|village of|united counties of'
    title = re.sub(patterns, '', raw_title)
    title = title.strip()
    location = title.title()+', '+province.title()+', '+country.title()
    return location

def lowercase_values(obj):
    if isinstance(obj, dict):
        return {k: lowercase_values(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [lowercase_values(item) for item in obj]
    elif isinstance(obj, str):
        return obj.lower()
    else:
        return obj

def load_municipality_dict() -> dict:
    if not os.path.exists(MUNICIPALITIES_SEED_PATH):
        raise FileNotFoundError(f"Municipalities seed file not found at {MUNICIPALITIES_SEED_PATH}.")
    with open(MUNICIPALITIES_SEED_PATH, 'r', encoding='utf-8') as file:
        municipality_list = json.load(file)
    municipality_dict = {str(item.get('title')).lower(): item.get('url') for item in municipality_list}
    # normalized_dict = lowercase_values(municipality_dict)
    return municipality_dict