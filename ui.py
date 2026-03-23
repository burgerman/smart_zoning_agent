import os
import streamlit as st
import httpx
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY2")
# --- API Config ---
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")
API_ENDPOINT = f"{BACKEND_URL}/api/v1/zoning-query"

# Page Configuration
st.set_page_config(
    page_title="Smart Zoning Agent",
    page_icon="🏙️",
    layout="centered"
)

# Custom CSS for modern aesthetic
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stButton>button {
        background-color: #004A99;
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1.5rem;
    }
    .stExpander {
        border: 1px solid #dee2e6;
        border-radius: 5px;
        margin-top: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Session State Initialization ---
if "query_result" not in st.session_state:
    st.session_state.query_result = None
if "last_query" not in st.session_state:
    st.session_state.last_query = ""

# --- Sidebar (Information) ---
with st.sidebar:
    st.title("🏙️ About")
    st.markdown("""
    This agent provides reference-grounded answers to Canadian municipal land use questions using **Retrieval-Augmented Generation (RAG)**.
    
    It scans municipal bylaws and regulations to provide accurate, cited information.
    """)
    
    st.divider()
    
    st.subheader("📊 Database Status")
    st.info("📍 **Provinces:** Ontario\n\n✅ **Status:** Indexed & Online")
    
    st.divider()
    
    st.subheader("⚙️ API Settings")
    show_raw_json = st.toggle("Show raw JSON response", value=False)

# --- Header Section ---
st.title("🏙️ Smart Zoning Agent")
st.markdown("##### *Reference-grounded answers to Canadian municipal land use questions.*")
st.divider()

# --- Query Interface (Main) ---
# Example Queries for quick access
example_queries = [
    "Select an example query...",
    "What is the building height limit in Waterloo R1 zone?",
    "Are ADUs (Additional Dwelling Units) permitted in Toronto?",
    "What are the minimum lot size requirements for residential zones?",
    "What are the parking mandates for multi-family housing in Waterloo?"
]

selected_example = st.selectbox("Quick Search Examples:", example_queries)

# Use example query or manual input
query_input = st.text_input(
    "Ask a question about zoning laws:",
    value=selected_example if selected_example != example_queries[0] else "",
    placeholder="e.g., What is the building height limit in Waterloo R1 zone?"
)

search_button = st.button("Search")

# --- Logic: API Request ---
if search_button:
    if not query_input or len(query_input.strip()) < 3:
        st.warning("Please enter a valid query (at least 3 characters).")
    else:
        with st.spinner("Consulting bylaws and regulations..."):
            try:
                # Prepare payload
                payload = {"query": query_input}
                
                # Execute POST request
                response = httpx.post(API_ENDPOINT, json=payload, timeout=60.0)
                
                if response.status_code == 200:
                    st.session_state.query_result = response.json()
                    st.session_state.last_query = query_input
                else:
                    st.error(f"Error from server ({response.status_code}): {response.text}")
                    st.session_state.query_result = None
                    
            except httpx.ConnectError:
                st.error(f"Could not connect to the backend at {BACKEND_URL}. Is the FastAPI server running?")
            except Exception as e:
                st.error(f"An unexpected error occurred: {str(e)}")

# --- Answer Display (Dynamic) ---
if st.session_state.query_result:
    result = st.session_state.query_result
    
    # AI Response
    st.subheader("🤖 AI Response")
    st.markdown(result.get("answer", "No answer provided."))
    
    # Sources Section
    sources = result.get("sources", [])
    if sources:
        with st.expander("📚 Sources & Verbatim Quotes"):
            for idx, source in enumerate(sources):
                st.markdown(f"**Source {idx+1}: {source.get('municipality', 'Unknown Municipality')}**")
                st.markdown(f"[Original PDF Link]({source.get('source_url', '#')})")
                st.markdown(f"> {source.get('quote', 'No verbatim quote available.')}")
                if idx < len(sources) - 1:
                    st.divider()
    
    # Raw JSON (if enabled in sidebar)
    if show_raw_json:
        st.divider()
        st.subheader("📄 Raw JSON Response")
        st.json(result)

# Footer
st.divider()
st.caption("Powered by Smart Zoning Multi-Agent Orchestrator • 2026")
