# Vision & Design Specification: Zoning Data Visualization & Dashboard (v3)

## 1. System Overview
The visualization system transforms raw zoning data into geographic and comparative insights. Version 3 specifically focuses on identifying **Patterns and Outliers** and providing **Comparison Tools** for municipal policy analysis. It uses a hybrid approach: **RAG Data Aggregation** for regional patterns and **Google Maps Grounding** for site-specific context.

## 2. Addressing Core Research Questions

### Theme 1: Visualizing Patterns & Outliers (Restrictiveness)
*   **The Problem:** Finding "Where are the most restrictive policies?"
*   **The Solution:** 
    *   **Backend:** The `ZoningRAGStore` executes a `get_all_municipality_summary` query.
    *   **Visualization:** A **Choropleth Map** (using Google Maps JS API) where each municipality is color-coded by its **Zoning Restrictiveness Index (ZRI)**. 
    *   **Outlier Detection:** A dedicated "Outliers Sidebar" that automatically lists the top 5 most and least restrictive municipalities in the current view.

### Theme 2: Comparison Tool (Housing Diversity)
*   **The Problem:** "Which municipalities allow multi-family housing?"
*   **The Solution:** 
    *   **UI Component:** A **Side-by-Side Comparison Matrix**. 
    *   **Action:** Users select two municipalities (e.g., City A vs. City B). The dashboard displays a "Housing Permission Table" comparing rules for ADUs, Duplexes, and Quadplexes.
    *   **Grounding:** Gemini uses Google Maps to provide a "Contextual Difference" insight (e.g., "City A allows duplexes near transit, while City B forbids them everywhere").

### Theme 3: Economic Impact (Parking Tax)
*   **The Problem:** "Where do parking requirements add the most cost?"
*   **The Solution:** 
    *   **Visualization:** A **Bubble Map** where the size of the bubble represents the "Parking Mandate Intensity" (Spaces per 1000 sq ft). 
    *   **Analysis:** A "Parking vs. Land Cost" chart that estimates the land area "lost" to parking based on municipal mandates.

## 3. Revised High-Level Architecture
1.  **Analytical Aggregator:** A backend service that pulls all rules across a province and calculates statistical distributions.
2.  **Scoring & Normalization Engine:** Converts "1 space per unit" into a normalized "Parking Intensity Score."
3.  **Multi-Agent Visualization Orchestrator:**
    *   `QueryAnalyzerAgent`: Parses the user's intent (e.g., "Compare Waterloo and Kitchener").
    *   `ZoningRetriever`: Fetches raw data for both cities.
    *   `SpatialAnalyzerAgent` (with Google Maps Grounding): Provides the "Why" behind the patterns and outliers.
4.  **Interactive Dashboard:** Streamlit-based UI with interactive comparison widgets.

## 4. Technical Component Design

### Module 1: `app/analysis/outlier_detector.py` (New)
**Responsibility:** Identify statistical anomalies in zoning data.
*   **Logic:** Calculates Z-scores for `lot_size` and `parking_mandates` across all municipalities in the database.

### Module 2: `app/vision/comparison_view.py` (New)
**Responsibility:** Render the side-by-side comparison table.
*   **Logic:** Aligns data from `ZoningRule` schemas for two different municipalities into a unified matrix.

### Module 3: `app/agents/search_agent/spatial_analyzer.py`
**Responsibility:** Use **Grounding with Google Maps** to explain the real-world implications of patterns.
*   **Example:** "Show me why Waterloo is an outlier for parking." -> Agent uses Google Maps to find nearby parking garages and transit, highlighting the redundancy of the local mandate.

## 5. Implementation Roadmap
1.  **Phase 1: Multi-City Aggregation.** Build the RAG query to pull all province-wide data.
2.  **Phase 2: Outlier Logic.** Implement the Z-score calculation for the Restrictiveness Index.
3.  **Phase 3: Comparison UI.** Build the Streamlit side-by-side comparison widget.
4.  **Phase 4: Google Maps Grounding Integration.** Connect the "Spatial Analyzer" to the map's drill-down action.

---

## 6. Hard Requirements
-   **Drill-down to Source:** Every cell in the comparison table must be clickable, revealing the verbatim source quote and URL.
-   **Statistical Validity:** Ensure outliers are calculated relative to the entire dataset (e.g., the top 10% of restrictive cities).
-   **Interactive Maps:** Use the **Google Maps JavaScript API** to allow users to toggle between "Restrictiveness," "Housing Variety," and "Parking Tax" layers.
