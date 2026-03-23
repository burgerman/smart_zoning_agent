from crawl4ai import LLMConfig, AsyncWebCrawler, AdaptiveCrawler, AdaptiveConfig
import asyncio
import os
import json
import time
from google import genai
from google.genai import types, errors
from dotenv import load_dotenv

from app.crawler.tools import load_municipality_dict
from app.crawler.search_engine import get_start_url

load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

def score_link_locally(link: dict, query_term: str) -> float:
    """
    A fast, local heuristic to score the likely relevance of a PDF link.
    Used to pre-filter and sort before calling the LLM.
    """
    score = 0.0
    text = link.get('text', '').lower()
    url = link.get('url', '').lower()
    
    # Priority 1: High relevance keywords
    strong_keywords = ['consolidated', 'comprehensive', 'current', 'official']
    for k in strong_keywords:
        if k in text: score += 1.5
        if k in url: score += 1.0
        
    # Priority 2: Matches query and 'by-law'
    if query_term.lower() in text: score += 1.5
    if 'bylaw' in text or 'by-law' in text: score += 1.0
    
    # Priority 3: URL structure (prefer files directly in media or bylaws folders)
    if 'media/' in url or 'bylaws/' in url: score += 0.5
    
    # Penalize: Parts, schedules, and drafts (though already mostly filtered)
    neg_penalties = ['part', 'schedule', 'map', 'appendix', 'excerpt', 'draft', 'proposed', 'notice']
    for np in neg_penalties:
        if np in text: score -= 1.5
        if np in url: score -= 1.0
        
    return score

async def rank_and_filter_pdfs(collected_links: list[dict], query_term: str) -> list[str]:
    """
    Uses Gemini to filter and rank the most relevant PDF links from the crawled list.
    Focuses on finding the main text document rather than schedules or maps.
    Pre-sorts locally and limits candidates to avoid hitting token limits or 429s.
    Implements fast-fail for 429 errors.
    """
    if not collected_links:
        return []

    # 1. Local Pre-Scoring & Sorting
    scored_links = []
    for link in collected_links:
        score = score_link_locally(link, query_term)
        scored_links.append({'link': link, 'score': score})
    
    # Sort by score descending and take top 7 candidates
    top_candidates = sorted(scored_links, key=lambda x: x['score'], reverse=True)[:7]
    
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    # 2. Format top candidates for the prompt
    links_str = "\n".join([f"- URL: {c['link']['url']}\n  Anchor Text: {c['link']['text']}" for c in top_candidates])
    
    prompt = (
        f"Identify the primary consolidated text document for '{query_term}' (e.g., main Zoning By-law or Official Plan text). "
        f"Exclude maps, schedules, appendices, and amendments.\n\n"
        f"Links:\n{links_str}\n\n"
        f"Return JSON: {{'best_links': [list of top 2 URLs]}}"
    )
    
    try:
        # Fast-fail mechanism: No retries for 429, immediate fallback.
        response = client.models.generate_content(
            model="gemini-3.1-flash-lite-preview",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
            )
        )

        result = json.loads(response.text)
        best_links = result.get("best_links", [])
        
        # Validation: ensure URLs returned are from the candidate list
        valid_urls = [c['link']['url'] for c in top_candidates]
        filtered_best = [url for url in best_links if url in valid_urls]
        
        return filtered_best if filtered_best else [top_candidates[0]['link']['url']]
        
    except Exception as e:
        if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
            print("Gemini API 429 encountered. Fast-failing to local heuristic fallback.")
        else:
            print(f"Error filtering PDF links with LLM: {e}")
            
        # Immediate Fallback: return the top candidate from local scoring
        return [top_candidates[0]['link']['url']] if top_candidates else []

async def pdf_link_scrape(municipality="Waterloo", province="Ontario", country="Canada", query_term="zoning") -> list[str]:
    async with AsyncWebCrawler() as crawler:
        # Create an adaptive crawler (config is optional)
        config = AdaptiveConfig(
            strategy="embedding",
            embedding_llm_config=LLMConfig(
                provider='gemini/gemini-embedding-2-preview',
                api_token=GEMINI_API_KEY,
                temperature=0.0
            ),
            query_llm_config=LLMConfig(
                provider='gemini/gemini-2.5-flash',
                api_token=GEMINI_API_KEY,
                temperature=0.1
            ),
            n_query_variations=1,
            embedding_min_confidence_threshold=0.1,
            confidence_threshold=0.8,  # Stop when 80% confident (default: 0.7)
            max_pages=20,  # Reduced from 30 as targeted search is better
            top_k_links=5,  # Links to follow per page (default: 3)
            min_gain_threshold=0.05  # Minimum expected gain to continue (default: 0.1)
        )

        adaptive = AdaptiveCrawler(crawler, config)
        municipality_dict = load_municipality_dict()
        lowered_municipality = municipality.lower()
        raw_title = None
        raw_site = None
        for k, v in municipality_dict.items():
            if lowered_municipality in k:
                raw_title = k
                raw_site = v

        start_url = get_start_url(raw_title, province, country, raw_site, query_term)
        print(f"Start URL: {start_url}")
        
        unique_pdfs = []
        if not start_url.endswith(".pdf"):
            # Start crawling with a more specific query
            improved_query = f"Main consolidated {query_term} text PDF. Exclude maps, schedules, and appendices."
            
            result = await adaptive.digest(
                start_url=start_url,
                query=improved_query
            )

            # Extract PDF links from all crawled pages with enhanced heuristics
            print("\nCollecting potential PDF links...")
            collected_links = []
            
            # Use a set to keep track of seen URLs within this municipality's crawl
            seen_urls = set()
            
            keywords = ['zoning', 'bylaw', 'by-law', 'official plan', 'regulations']
            neg_keywords = ['schedule', 'map', 'appendix', 'index', 'excerpt', 'draft', 'amendment', 'proposed', 'notice', 'form', 'application', 'fee']

            for result in adaptive.state.knowledge_base:
                # Combine internal and external links
                all_links = result.links.get('internal', []) + result.links.get('external', [])
                for link in all_links:
                    href = link.get('href', '')
                    text = link.get('text', '').strip()
                    
                    if href.lower().endswith('.pdf') and href not in seen_urls:
                        lower_href = href.lower()
                        lower_text = text.lower()
                        
                        # Basic heuristic: must have at least one positive keyword and NO negative keywords
                        has_keyword = any(k in lower_href or k in lower_text for k in keywords)
                        has_neg = any(nk in lower_href or nk in lower_text for nk in neg_keywords)
                        
                        if has_keyword and not has_neg:
                            collected_links.append({'url': href, 'text': text})
                            seen_urls.add(href)

            if collected_links:
                print(f"Found {len(collected_links)} potential PDFs. Ranking with Gemini...")
                unique_pdfs = await rank_and_filter_pdfs(collected_links, query_term)
                
                print("\nTop ranked PDF links:")
                for pdf in unique_pdfs:
                    print(f"- {pdf}")
            else:
                print("No matching PDF links found in the crawled pages.")
        else:
            # If start_url is already a PDF, check if it fits the query
            if any(k in start_url.lower() for k in [query_term, 'bylaw', 'by-law']):
                unique_pdfs.append(start_url)
            else:
                print(f"Start URL is a PDF but doesn't seem to match {query_term}.")
                
        return unique_pdfs

async def main():
    pdfs = await pdf_link_scrape(municipality="Waterloo")
    print(f"\nFinal Result for Waterloo: {pdfs}")

if __name__ == "__main__":
    asyncio.run(main())