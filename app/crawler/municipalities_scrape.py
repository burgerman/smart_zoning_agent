import requests
from bs4 import BeautifulSoup
import json
import os


def scrape_amo_municipalities():
    url = "https://www.amo.on.ca/about-us/municipal-101/ontario-municipalities"

    # Passing a standard User-Agent prevents basic anti-bot blocking
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }

    print(f"Fetching data from {url}...")
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Failed to retrieve the page: {e}")
        return

    # Parse the HTML
    soup = BeautifulSoup(response.text, 'html.parser')

    raw_municipalities = []
    accepted_municipalities = ["Town", "Township", "City", "Municipality", "County", "United Counties", "Village"]
    # Find all <a> tags with an href attribute
    count = 0
    for link in soup.find_all('a', href=True):
        href = link['href'].strip()
        name = link.get_text(strip=True)
        if not any(am in name for am in accepted_municipalities):
            continue
        # Filtering heuristic:
        # 1. Must be an external link (starts with http)
        # 2. Must not be an internal AMO link
        # 3. Must actually have text inside the tag
        if href.startswith('http') and 'amo.on.ca' not in href and name:
            raw_municipalities.append({
                "title": name,
                "url": href.replace('http:', 'https:')
            })
            count += 1

    # Deduplicate the list in case the page links to the same city multiple times
    unique_municipalities = list({m['title']: m for m in raw_municipalities}.values())

    # Save to JSON
    output_dir = "sources"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "ontario_municipalities_seed.json")
    with open(output_path, 'w+', encoding='utf-8') as f:
        json.dump(unique_municipalities, f, indent=4, ensure_ascii=False)

    print(f"Success! Extracted {len(unique_municipalities)} municipalities.")
    print(f"The number of municipalities is {count}.")
    print(f"Saved to: {os.path.abspath(output_path)}")


if __name__ == "__main__":
    scrape_amo_municipalities()