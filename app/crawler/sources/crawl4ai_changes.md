/# Crawl4AI Custom Enhancements Record

This file tracks the major modifications and additions made to the `crawl4ai` library within this environment.

## 1. Core Architecture Changes

### Browser Management (`browser_manager.py`)
- **Connection Caching**: Added `_CDPConnectionCache` to allow multiple `BrowserManager` instances to share a single CDP connection (Playwright + WebSocket), reducing overhead.
- **Browser Recycling**: Implemented `max_pages_before_recycle` logic. After serving a set number of pages, the browser version is bumped, and the old instance is drained and closed to reclaim memory.
- **Global Page Tracking**: Added `_global_pages_in_use` to prevent race conditions when reusing pages across different manager instances.
- **Isolated Contexts**: Enhanced `get_page` to support creation of isolated contexts even in CDP mode.

### Crawler Strategy (`async_crawler_strategy.py`)
- **Browser Adapters**: Introduced `BrowserAdapter` abstraction to seamlessly switch between standard `PlaywrightAdapter` and `UndetectedAdapter` (using Patchright).
- **MHTML Capture**: Added `capture_mhtml` using raw CDP commands.
- **Consent Popup Removal**: Added `remove_consent_popups` using a specialized JS snippet to handle GDPR/Cookie banners.
- **Shadow DOM Flattening**: Added `flatten_shadow_dom` to recursively serialize open shadow roots into the light DOM for full-page capture.

### Database & Caching (`async_database.py`, `cache_validator.py`)
- **Smart Cache**: Added `etag`, `last_modified`, and `head_fingerprint` columns to the database.
- **Validation Layer**: Added `CacheValidator` using `httpx` to perform HEAD/Conditional requests before launching a full browser.

## 2. New Modules & Features

### Adaptive Crawling (`adaptive_crawler.py`)
- Implements information foraging.
- **StatisticalStrategy**: Uses term frequency and saturation to stop crawling when new info yields diminish.
- **EmbeddingStrategy**: Uses LLM-generated synthetic queries to map a semantic space and measure coverage via cosine similarity.

### URL Seeding (`async_url_seeder.py`)
- Fast async discovery from Common Crawl (CC) and Sitemaps.
- Supports pattern matching, live-checks, and head-metadata extraction.
- **BM25 Scoring**: Integrated `rank_bm25` to score discovered URLs against a user query before crawling.

### Anti-Bot Detection (`antibot_detector.py`)
- Layered detection for Akamai, Cloudflare, PerimeterX, Datadome, etc.
- Structural integrity checks to catch "silent blocks" (near-empty renders).

### Table Extraction (`table_extraction.py`)
- **DefaultTableExtraction**: Scoring-based detection of data tables vs layout tables.
- **LLMTableExtraction**: Uses LLMs to reconstruct complex tables (rowspan/colspan) into clean JSON.

## 3. Link Analysis Enhancements (`content_scraping_strategy.py`, `link_preview.py`)
- **Intrinsic Scoring**: Links are now scored based on URL structure, text quality, and parent context.
- **Link Previews**: Optional head-content extraction for all discovered links to allow pre-filtering before the next hop.

## 4. Models & Configs
- **CrawlResult**: Added `tables`, `crawl_stats`, `cache_status`, and `head_fingerprint`.
- **SeedingConfig**: New config for the `aseed_urls` feature.
- **VirtualScrollConfig**: New config for handling infinite-scroll/virtualized lists.
