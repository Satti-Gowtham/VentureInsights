import streamlit as st
import json
import os
import sys

# Ensure project root is in path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '../..'))
if project_root not in sys.path:
    sys.path.append(project_root)

# Import after path setup
try:
    from src.main import run_pipeline
except ImportError:
    pass # Might fail if dependencies not fully installed yet

st.set_page_config(page_title="VentureInsights", page_icon="🚀", layout="wide")

st.title("🚀 VentureInsights: Emerging Tech Trends")
st.markdown("Discover the next big thing from RSS feeds, GitHub, and more.")

st.sidebar.header("Controls")
if st.sidebar.button("Run Full Pipeline"):
    with st.spinner("Ingesting, Embedding, Clustering, and Summarizing... This may take a few minutes."):
        try:
            # Redirect stdout to capture logs if possible, or just run it
            # Importing here to ensure fresh run if module state is an issue
            from src.main import run_pipeline 
            run_pipeline()
            st.success("Pipeline completed successfully!")
            st.rerun()
        except Exception as e:
            st.error(f"Pipeline failed: {e}")

# Load Trends
data_path = os.path.join(project_root, "data", "trend_reports.json")
try:
    with open(data_path, "r") as f:
        trends = json.load(f)
except FileNotFoundError:
    trends = []

if not trends:
    st.info("No trend reports found. Click 'Run Full Pipeline' in the sidebar to generate insights.")
else:
    st.subheader(f"Found {len(trends)} Emerging Trends")
    
    # Grid layout
    cols = st.columns(2)
    for i, trend in enumerate(trends):
        col = cols[i % 2]
        with col:
            with st.container(border=True):
                st.subheader(trend.get('title', 'Untitled Trend'))
                st.caption(f"Relevance Score: {trend.get('score', 'N/A')}/10 | Signals: {trend.get('signal_count', 0)}")
                st.write(trend.get('summary', ''))
                
                if trend.get('key_takeaways'):
                    st.write("**Key Takeaways:**")
                    for pt in trend.get('key_takeaways'):
                        st.write(f"- {pt}")
                
                st.write(f"**Target Audience:** {trend.get('audience', 'General')}")
                
                if trend.get('example_urls'):
                    st.markdown("**Sources:**")
                    for url in trend.get('example_urls')[:3]:
                        st.markdown(f"- [{url}]({url})")
