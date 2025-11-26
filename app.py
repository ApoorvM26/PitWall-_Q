"""
PitWall IQ - Formula 1 Intelligence Hub

Main Streamlit application entrypoint.
A lightweight, stateless F1 analytics dashboard with AI-powered chat.
"""

import streamlit as st

from core.config import APP_TITLE, APP_SUBTITLE, APP_ICON, APP_TAGLINE

# Page configuration must be the first Streamlit command
st.set_page_config(
    page_title="PitWall IQ",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        "Get Help": "https://github.com/yourusername/pitwall-iq",
        "Report a bug": "https://github.com/yourusername/pitwall-iq/issues",
        "About": """
        # 🏎️ PitWall IQ
        
        Your ultimate Formula 1 intelligence, analytics, and insights dashboard.
        
        **Features:**
        - Live driver & constructor standings
        - Race results and seasonal progress
        - Telemetry insights (pit stops, speeds)
        - Historical records & fun facts
        - AI-powered F1 chatbot
        
        *This is an unofficial, fan-made project.*
        """
    }
)

# Custom CSS for enhanced styling
st.markdown("""
<style>
    /* Main background and container styling */
    .stApp {
        background: linear-gradient(135deg, #0D0D0D 0%, #1A1A1A 50%, #0D0D0D 100%);
    }
    
    /* Racing stripe accent */
    .main .block-container {
        padding-top: 2rem;
        border-left: 3px solid #E10600;
    }
    
    /* Header styling */
    h1, h2, h3 {
        font-family: 'Titillium Web', 'Segoe UI', sans-serif;
        font-weight: 700;
    }
    
    h1 {
        color: #FFFFFF;
        text-shadow: 2px 2px 4px rgba(225, 6, 0, 0.3);
    }
    
    /* Metric card styling */
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #1A1A1A, #252525);
        padding: 1rem;
        border-radius: 10px;
        border: 1px solid #333;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
    }
    
    [data-testid="stMetricValue"] {
        color: #E10600;
        font-weight: 700;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D0D0D 0%, #1A1A1A 100%);
        border-right: 2px solid #E10600;
    }
    
    [data-testid="stSidebar"] .stMarkdown h1 {
        color: #E10600;
        font-size: 1.8rem;
    }
    
    /* Button styling */
    .stButton > button {
        background: linear-gradient(90deg, #E10600, #FF1E1E);
        color: white;
        border: none;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(225, 6, 0, 0.4);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #1A1A1A;
        border-radius: 8px 8px 0 0;
        border: 1px solid #333;
        color: #CCC;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(145deg, #E10600, #FF1E1E);
        color: white;
    }
    
    /* DataFrame styling */
    [data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background-color: #1A1A1A;
        border-radius: 8px;
    }
    
    /* Chat message styling */
    [data-testid="stChatMessage"] {
        background-color: #1A1A1A;
        border-radius: 10px;
        border: 1px solid #333;
    }
    
    /* Card-like containers */
    .element-container:has(.stMarkdown) {
        background-color: transparent;
    }
    
    /* Custom card class */
    .f1-card {
        background: linear-gradient(145deg, #1A1A1A, #252525);
        padding: 1.5rem;
        border-radius: 12px;
        border: 1px solid #333;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
    }
    
    /* News item styling */
    .news-item {
        padding: 1rem;
        border-left: 3px solid #E10600;
        margin-bottom: 0.5rem;
        background: #1A1A1A;
    }
    
    /* Footer styling */
    .footer {
        text-align: center;
        padding: 2rem;
        color: #666;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application entry point."""
    
    # Sidebar branding
    with st.sidebar:
        st.markdown(f"# {APP_ICON} PitWall IQ")
        st.markdown(f"*{APP_SUBTITLE}*")
        st.divider()
        
        # Quick stats in sidebar (if on dashboard)
        st.markdown("### 🏁 Quick Navigation")
        st.markdown("""
        Navigate using the pages in the sidebar above.
        
        - **Dashboard** - Live stats & insights
        - **Chatbot** - Ask F1 questions
        - **Sources** - Data attributions
        """)
        
        st.divider()
        st.markdown("---")
        st.caption("Made with ❤️ for F1 fans")
        st.caption("v1.0.0 | Unofficial Fan Project")
    
    # Main content - Landing page
    st.title(f"{APP_ICON} PitWall IQ")
    st.markdown(f"## *{APP_SUBTITLE}*")
    st.caption(APP_TAGLINE)
    
    st.markdown("""
    ---
    
    **PitWall IQ** brings together real-time F1 data, telemetry insights, historical records, 
    and an AI-powered chatbot into one sleek dashboard.
    
    ### 🚀 Get Started
    
    Use the **sidebar navigation** to explore:
    """)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="f1-card">
            <h3>📊 Dashboard</h3>
            <p>Live standings, race results, pit stop data, and season progress - all in real-time.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="f1-card">
            <h3>💬 F1 Chatbot</h3>
            <p>Ask anything about F1 - from stats queries to technical questions and race strategies.</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="f1-card">
            <h3>📚 Sources</h3>
            <p>Full transparency on all APIs and data sources powering this dashboard.</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick info
    st.markdown("### ⚡ Highlights")
    
    highlights_col1, highlights_col2 = st.columns(2)
    
    with highlights_col1:
        st.markdown("""
        **Zero Local Storage**
        - No database required
        - No files written at runtime
        - Pure API-driven data
        
        **Real-Time Data**
        - Live championship standings
        - Current race results
        - Up-to-date news feed
        """)
    
    with highlights_col2:
        st.markdown("""
        **AI-Powered Insights**
        - Smart query routing
        - F1-expert chatbot
        - Powered by Groq LLM
        
        **Comprehensive Stats**
        - Telemetry data
        - Historical records
        - Fun facts & trivia
        """)
    
    st.markdown("---")
    st.markdown(f"""
    <div class="footer">
        <h3 style="color: #E10600; margin-bottom: 0.5rem;">🏎️ PitWall IQ</h3>
        <p style="font-size: 1.1rem; font-style: italic; margin-bottom: 1rem;">{APP_SUBTITLE}</p>
        <p>An unofficial, fan-made project. All Formula 1 data, names, and trademarks belong to their respective owners.</p>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

