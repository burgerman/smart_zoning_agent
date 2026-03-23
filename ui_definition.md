# UI Design Specification: Intelligent Zoning Agent (`ui.py`)

## 1. Overview
This specification defines a simple, modern, and high-impact user interface built with **Streamlit**. The UI serves as the frontend for the Municipal Zoning AI Agent, allowing users to ask natural language questions and receive reference-grounded answers with direct links to source PDF documents.

## 2. Visual Aesthetic & Style
- **Goal:** Professional, trustworthy, and "alive."
- **Theme:** Clean "Light Mode" default with a focus on typography and spacing.
- **Color Palette:** Professional blues (`#004A99`), slate grays, and high-contrast text for readability.
- **Layout:** Centered single-column for the main interaction, with a clean sidebar for metadata and examples.

## 3. Component Architecture

### A. Header Section
- **Title:** `🏙️ Smart Zoning Agent`
- **Subtitle:** "Reference-grounded answers to Canadian municipal land use questions."
- **Visuals:** A subtle gradient divider or a professional-looking header icon.

### B. Query Interface (Main)
- **Search Bar:** A prominent `st.text_input` with a placeholder like *"e.g., What is the building height limit in Waterloo R1 zone?"*
- **Action Button:** A "Search" button that triggers the API call.
- **Example Queries:** A set of clickable "pills" or a dropdown to quickly populate the search bar with common questions (Lot size, ADUs, Setbacks).

### C. Answer Display (Dynamic)
- **Loading State:** A clean spinner (`st.spinner`) with informative text like *"Consulting bylaws and regulations..."*
- **AI Response:** Displayed as a rich **Markdown** response within a card-like container. The response should leverage Markdown features (headers, bolding, bullet points, and tables) for high readability, with inline citations (URL links) clearly highlighted to ensure "groundedness."
- **Sources Section:** An expandable section (`st.expander`) titled **"📚 Sources & Verbatim Quotes"**.
    - Each source should show the **Municipality**, a link to the **Original PDF**, and the **Source Context Quote** in a blockquote format.

### D. Sidebar (Information)
- **About:** Brief description of the project and the RAG (Retrieval-Augmented Generation) technology used.
- **Database Status:** Simple metrics showing supported provinces (e.g., "Ontario") and indexed municipalities.
- **API Settings:** (Optional/Dev) Toggle for showing raw JSON response.

## 4. Interaction Flow
1. **User Input:** User types a question into the main search bar.
2. **API Request:** The UI sends a `POST` request to `http://localhost:8000/api/v1/zoning-query` with the `QueryRequest` schema.
3. **Wait State:** Streamlit shows a loading animation while the Multi-Agent orchestrator processes the query.
4. **Result Rendering:**
    - If successful: Render the `answer` string using `st.markdown()` to preserve rich formatting and populate the `Sources` expander.
    - If error: Display a user-friendly error message (e.g., "I couldn't find information on that specific topic. Try relaxing your search filters.")

## 5. Technical Requirements
- **Framework:** Streamlit
- **HTTP Client:** `httpx` or `requests` for communication with the FastAPI backend.
- **Environment:** Must read `BACKEND_URL` from `.env`.
- **State Management:** Use `st.session_state` to persist the last query and answer.
