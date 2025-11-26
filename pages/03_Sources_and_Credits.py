"""
Sources & Credits Page

Displays attribution for all data sources, APIs, and tools used in PitWall IQ.
"""

import streamlit as st

from core.config import (
    APP_ICON,
    DATA_SOURCES_INFO,
    NEWS_RSS_FEEDS,
    FUN_FACTS_SOURCES,
    LLM_MODEL,
    F1_API_BASE_URL,
    OPENF1_API_BASE_URL,
)


# Page configuration
st.set_page_config(
    page_title="Sources & Credits | PitWall IQ",
    page_icon=APP_ICON,
    layout="wide",
    initial_sidebar_state="auto",  # Better for mobile
)

# Racing header
st.markdown("""
<div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
    <span style="font-size: 2.5rem;">📋</span>
    <div>
        <h1 style="margin: 0; font-family: 'Orbitron', sans-serif; letter-spacing: 2px;">SOURCES & CREDITS</h1>
        <p style="margin: 0; color: #E10600; font-size: 0.9rem; letter-spacing: 2px;">TRANSPARENCY & ATTRIBUTION</p>
    </div>
</div>
""", unsafe_allow_html=True)

# Racing stripe divider
st.markdown("""
<div style="display: flex; gap: 3px; margin-bottom: 1rem;">
    <div style="width: 30px; height: 3px; background: #E10600;"></div>
    <div style="width: 30px; height: 3px; background: #FFF;"></div>
    <div style="width: 30px; height: 3px; background: #E10600;"></div>
</div>
""", unsafe_allow_html=True)

st.markdown("Full transparency on all data sources and tools powering **PitWall IQ**")

st.divider()

# =============================================================================
# F1 DATA APIs
# =============================================================================
st.markdown("### 🏎️ F1 Data APIs")

col1, col2 = st.columns(2)

with col1:
    st.markdown("""
    <div style="background: linear-gradient(145deg, #1A1A1A, #252525); 
                padding: 1.5rem; border-radius: 12px; border: 1px solid #333;">
        <h4 style="color: #E10600; margin-top: 0;">Jolpica F1 API</h4>
        <p><strong>Purpose:</strong> Race results, driver/constructor standings, season schedules</p>
        <p><strong>Description:</strong> An Ergast-compatible API that provides comprehensive historical and current F1 data including race results, championship standings, lap times, and pit stops.</p>
        <p><strong>Base URL:</strong> <code>https://api.jolpi.ca/ergast/f1</code></p>
        <p><strong>Documentation:</strong> <a href="https://github.com/jolpica/jolpica-f1" target="_blank">GitHub Repository</a></p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div style="background: linear-gradient(145deg, #1A1A1A, #252525); 
                padding: 1.5rem; border-radius: 12px; border: 1px solid #333;">
        <h4 style="color: #E10600; margin-top: 0;">OpenF1 API</h4>
        <p><strong>Purpose:</strong> Real-time telemetry, pit stops, car data, session information</p>
        <p><strong>Description:</strong> Provides real-time and historical F1 telemetry data including car speeds, positions, pit stops, and detailed session data.</p>
        <p><strong>Base URL:</strong> <code>https://api.openf1.org/v1</code></p>
        <p><strong>Documentation:</strong> <a href="https://openf1.org" target="_blank">openf1.org</a></p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# =============================================================================
# NEWS SOURCES
# =============================================================================
st.markdown("### 📰 News Sources")

st.markdown("F1 news is aggregated from the following RSS feeds:")

news_cols = st.columns(len(NEWS_RSS_FEEDS))

for i, feed in enumerate(NEWS_RSS_FEEDS):
    with news_cols[i]:
        st.markdown(f"""
        <div style="background: linear-gradient(145deg, #1A1A1A, #252525); 
                    padding: 1rem; border-radius: 8px; border: 1px solid #333; text-align: center;">
            <h4 style="color: #E10600; margin-top: 0;">{feed['name']}</h4>
            <p><a href="{feed['url']}" target="_blank">RSS Feed</a></p>
        </div>
        """, unsafe_allow_html=True)

st.divider()

# =============================================================================
# TRIVIA & RECORDS
# =============================================================================
st.markdown("### 🎯 Trivia & Historical Records")

st.markdown("""
Fun facts and historical records are sourced from:

- **Wikipedia F1 Records** - Comprehensive list of Formula One driver and constructor records
- **F1 Official** - Official Formula 1 website statistics and records
- **Curated Collection** - Hand-picked facts verified against multiple sources

*Note: Records are cached and refreshed periodically. Some records may use curated data when web sources are unavailable.*
""")

st.divider()

# =============================================================================
# LLM PROVIDER
# =============================================================================
st.markdown("### 🤖 AI / LLM Provider")

st.markdown(f"""
<div style="background: linear-gradient(145deg, #1A1A1A, #252525); 
            padding: 1.5rem; border-radius: 12px; border: 1px solid #333;">
    <h4 style="color: #E10600; margin-top: 0;">Google Gemini</h4>
    <p><strong>Purpose:</strong> AI-powered chat responses for general F1 questions</p>
    <p><strong>Model:</strong> <code>{LLM_MODEL}</code></p>
    <p><strong>Description:</strong> Google Gemini provides advanced AI capabilities with multimodal understanding. The chatbot uses Gemini 2.5 Flash for fast, accurate responses to F1 knowledge questions, technical explanations, and historical context.</p>
    <p><strong>Website:</strong> <a href="https://ai.google.dev" target="_blank">ai.google.dev</a></p>
    <p><strong>API Docs:</strong> <a href="https://ai.google.dev/gemini-api/docs" target="_blank">Gemini API Docs</a></p>
</div>
""", unsafe_allow_html=True)

st.divider()

# =============================================================================
# TECH STACK
# =============================================================================
st.markdown("### 🛠️ Technology Stack")

tech_col1, tech_col2, tech_col3 = st.columns(3)

with tech_col1:
    st.markdown("""
    **Frontend**
    - Streamlit
    - Plotly (charts)
    - Custom CSS
    """)

with tech_col2:
    st.markdown("""
    **Data Processing**
    - Pandas
    - Requests
    - BeautifulSoup4
    - Feedparser
    """)

with tech_col3:
    st.markdown("""
    **AI/ML**
    - Google Gemini API
    - Custom routing logic
    """)

st.divider()

# =============================================================================
# DISCLAIMER
# =============================================================================
st.markdown("### ⚠️ Disclaimer")

st.warning("""
**This is an unofficial, fan-made project.**

- PitWall IQ is not affiliated with, endorsed by, or connected to Formula 1, FIA, or any F1 team.
- All Formula 1 logos, trademarks, and content belong to their respective owners.
- Data is provided "as-is" from third-party APIs and may contain inaccuracies or delays.
- This project is for educational and entertainment purposes only.
""")

st.divider()

# =============================================================================
# OPEN SOURCE
# =============================================================================
st.markdown("### 💻 Open Source")

st.markdown("""
PitWall IQ is built with open-source technologies and uses freely available APIs.

**Key Principles:**
- ✅ No database or persistent storage
- ✅ No files written at runtime
- ✅ Uses free-tier APIs only
- ✅ Fully client-side caching (in-memory)
- ✅ Privacy-respecting (no user data stored)

---

**Built with ❤️ for F1 fans everywhere**
""")

# Footer with version
st.caption("PitWall IQ v1.0.0 | Last Updated: 2024")

