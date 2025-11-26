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
    initial_sidebar_state="auto",  # Collapsed on mobile, expanded on desktop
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

# Mobile viewport optimization
st.markdown("""
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, user-scalable=yes">
""", unsafe_allow_html=True)

# Custom CSS for enhanced styling with F1 racing visuals
st.markdown("""
<style>
    /* Import racing-style font */
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Titillium+Web:wght@400;600;700&display=swap');
    
    /* Main background with subtle racing grid pattern */
    .stApp {
        background: 
            linear-gradient(135deg, #0D0D0D 0%, #1A1A1A 50%, #0D0D0D 100%);
    }
    
    /* Mobile-first responsive design */
    * {
        box-sizing: border-box;
    }
    
    /* Better mobile scrolling */
    html, body {
        -webkit-overflow-scrolling: touch;
        overflow-x: hidden;
    }
    
    /* Checkered flag pattern for headers */
    .checkered-header {
        background: repeating-conic-gradient(#1a1a1a 0% 25%, #2a2a2a 0% 50%) 
                    50% / 20px 20px;
        padding: 1rem;
        border-radius: 8px;
        margin-bottom: 1rem;
    }
    
    /* Racing stripe accent */
    .main .block-container {
        padding: 1rem;
        border-left: 4px solid;
        border-image: linear-gradient(180deg, #E10600 0%, #FF1E1E 50%, #E10600 100%) 1;
    }
    
    /* Header styling with racing font - responsive */
    h1 {
        font-family: 'Orbitron', 'Titillium Web', sans-serif !important;
        font-weight: 900 !important;
        color: #FFFFFF !important;
        text-shadow: 2px 2px 4px rgba(225, 6, 0, 0.4);
        letter-spacing: 1px;
        font-size: clamp(1.5rem, 5vw, 2.5rem) !important;
        line-height: 1.2;
    }
    
    h2 {
        font-family: 'Titillium Web', sans-serif;
        font-weight: 700;
        font-size: clamp(1.2rem, 4vw, 2rem) !important;
    }
    
    h3 {
        font-family: 'Titillium Web', sans-serif;
        font-weight: 700;
        font-size: clamp(1rem, 3.5vw, 1.5rem) !important;
    }
    
    p {
        font-size: clamp(0.9rem, 2.5vw, 1rem);
        line-height: 1.6;
    }
    
    /* Racing number style for metrics - responsive */
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, #1A1A1A, #252525);
        padding: 0.75rem;
        border-radius: 10px;
        border: 1px solid #333;
        border-top: 3px solid #E10600;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.3);
        position: relative;
        min-height: auto;
    }
    
    [data-testid="stMetric"]::before {
        content: "🏁";
        position: absolute;
        top: -8px;
        right: 8px;
        font-size: clamp(0.9rem, 3vw, 1.2rem);
        opacity: 0.3;
    }
    
    [data-testid="stMetricValue"] {
        color: #E10600 !important;
        font-weight: 700;
        font-family: 'Orbitron', monospace;
        font-size: clamp(1.2rem, 4vw, 1.8rem) !important;
    }
    
    [data-testid="stMetricLabel"] {
        font-size: clamp(0.75rem, 2.5vw, 0.9rem) !important;
    }
    
    /* Sidebar with racing stripe - mobile responsive */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0D0D0D 0%, #151515 50%, #0D0D0D 100%);
        border-right: 3px solid #E10600;
    }
    
    [data-testid="stSidebar"]::before {
        content: "";
        position: absolute;
        top: 0;
        right: 0;
        width: 5px;
        height: 100%;
        background: repeating-linear-gradient(
            0deg,
            #E10600 0px,
            #E10600 10px,
            #FFFFFF 10px,
            #FFFFFF 20px
        );
    }
    
    [data-testid="stSidebar"] .stMarkdown h1 {
        color: #E10600;
        font-size: clamp(1.2rem, 4vw, 1.8rem) !important;
        font-family: 'Orbitron', sans-serif !important;
    }
    
    /* Mobile sidebar adjustments */
    @media (max-width: 768px) {
        [data-testid="stSidebar"][aria-expanded="true"] {
            width: 85vw !important;
        }
    }
    
    /* Racing-style buttons - mobile friendly */
    .stButton > button {
        background: linear-gradient(90deg, #E10600, #FF1E1E);
        color: white;
        border: none;
        font-weight: 600;
        font-family: 'Titillium Web', sans-serif;
        text-transform: uppercase;
        letter-spacing: 1px;
        transition: all 0.3s ease;
        position: relative;
        overflow: hidden;
        min-height: 44px; /* Touch-friendly size */
        font-size: clamp(0.8rem, 2.5vw, 1rem);
        padding: 0.5rem 1rem;
    }
    
    .stButton > button::after {
        content: "→";
        position: absolute;
        right: -20px;
        transition: right 0.3s ease;
    }
    
    /* Only apply hover effects on non-touch devices */
    @media (hover: hover) and (pointer: fine) {
        .stButton > button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(225, 6, 0, 0.5);
            padding-right: 30px;
        }
        
        .stButton > button:hover::after {
            right: 10px;
        }
    }
    
    /* Mobile tap feedback */
    .stButton > button:active {
        transform: scale(0.98);
    }
    
    /* Tab styling with racing feel */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: linear-gradient(90deg, #0D0D0D, #1A1A1A);
        padding: 5px;
        border-radius: 10px;
    }
    
    .stTabs [data-baseweb="tab"] {
        background-color: #1A1A1A;
        border-radius: 8px;
        border: 1px solid #333;
        color: #CCC;
        font-family: 'Titillium Web', sans-serif;
        text-transform: uppercase;
        font-size: 0.9rem;
        letter-spacing: 1px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(145deg, #E10600, #FF1E1E);
        color: white;
        border: none;
    }
    
    /* DataFrame styling */
    [data-testid="stDataFrame"] {
        border-radius: 10px;
        overflow: hidden;
        border: 1px solid #333;
    }
    
    /* Chat message styling */
    [data-testid="stChatMessage"] {
        background-color: #1A1A1A;
        border-radius: 10px;
        border: 1px solid #333;
        border-left: 3px solid #E10600;
    }
    
    /* Custom F1 card class - responsive */
    .f1-card {
        background: linear-gradient(145deg, #1A1A1A, #252525);
        padding: clamp(1rem, 3vw, 1.5rem);
        border-radius: 12px;
        border: 1px solid #333;
        border-top: 3px solid #E10600;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.2);
        position: relative;
        overflow: hidden;
        width: 100%;
    }
    
    .f1-card h3 {
        font-size: clamp(1rem, 4vw, 1.3rem) !important;
        margin-bottom: 0.5rem;
    }
    
    .f1-card p {
        font-size: clamp(0.85rem, 2.5vw, 1rem);
        margin-bottom: 0.5rem;
    }
    
    .f1-card::before {
        content: "";
        position: absolute;
        top: 0;
        right: 0;
        width: clamp(40px, 10vw, 60px);
        height: clamp(40px, 10vw, 60px);
        background: linear-gradient(135deg, transparent 50%, rgba(225, 6, 0, 0.1) 50%);
    }
    
    /* Racing flag decoration */
    .racing-header {
        position: relative;
        padding-left: 40px;
    }
    
    .racing-header::before {
        content: "🏎️";
        position: absolute;
        left: 0;
        font-size: 1.5rem;
    }
    
    /* News item styling */
    .news-item {
        padding: 1rem;
        border-left: 3px solid #E10600;
        margin-bottom: 0.5rem;
        background: linear-gradient(90deg, #1A1A1A, transparent);
    }
    
    /* Pit board style dividers */
    hr {
        border: none;
        height: 2px;
        background: linear-gradient(90deg, #E10600, transparent);
        margin: 2rem 0;
    }
    
    /* Footer styling */
    .footer {
        text-align: center;
        padding: 2rem;
        color: #888;
        font-size: 0.9rem;
        background: linear-gradient(180deg, transparent, rgba(225, 6, 0, 0.05));
        border-top: 1px solid #333;
        margin-top: 2rem;
    }
    
    /* Glowing effect for important elements */
    .glow-red {
        box-shadow: 0 0 15px rgba(225, 6, 0, 0.3);
    }
    
    /* Speed lines animation */
    @keyframes speedLines {
        0% { transform: translateX(-100%); }
        100% { transform: translateX(100%); }
    }
    
    .speed-lines::after {
        content: "";
        position: absolute;
        top: 50%;
        left: 0;
        width: 100%;
        height: 2px;
        background: linear-gradient(90deg, transparent, #E10600, transparent);
        animation: speedLines 2s infinite;
    }
    
    /* Checkered pattern for special sections */
    .checkered-bg {
        background-image: 
            linear-gradient(45deg, #1a1a1a 25%, transparent 25%),
            linear-gradient(-45deg, #1a1a1a 25%, transparent 25%),
            linear-gradient(45deg, transparent 75%, #1a1a1a 75%),
            linear-gradient(-45deg, transparent 75%, #1a1a1a 75%);
        background-size: 20px 20px;
        background-position: 0 0, 0 10px, 10px -10px, -10px 0px;
        background-color: #252525;
    }
    
    /* Racing position numbers */
    .position-badge {
        display: inline-block;
        width: 30px;
        height: 30px;
        background: linear-gradient(145deg, #E10600, #FF1E1E);
        color: white;
        font-family: 'Orbitron', monospace;
        font-weight: 700;
        text-align: center;
        line-height: 30px;
        border-radius: 5px;
        margin-right: 10px;
    }
    
    /* Tire compound colors */
    .tire-soft { color: #FF0000; }
    .tire-medium { color: #FFFF00; }
    .tire-hard { color: #FFFFFF; }
    
    /* ========================================================================= */
    /* MOBILE RESPONSIVE BREAKPOINTS */
    /* ========================================================================= */
    
    /* Tablets and below (768px) */
    @media (max-width: 768px) {
        .main .block-container {
            padding: 0.5rem;
            padding-top: 1rem;
        }
        
        /* Stack columns on mobile */
        [data-testid="column"] {
            width: 100% !important;
            flex: 100% !important;
            max-width: 100% !important;
            min-width: 100% !important;
        }
        
        /* Better spacing for mobile */
        h1 {
            margin-top: 0.5rem;
            margin-bottom: 0.5rem;
        }
        
        h2, h3 {
            margin-top: 0.75rem;
            margin-bottom: 0.5rem;
        }
        
        /* Smaller metric cards */
        [data-testid="stMetric"] {
            padding: 0.5rem;
            margin-bottom: 0.5rem;
        }
        
        /* Adjust card padding */
        .f1-card {
            padding: 1rem;
            margin-bottom: 0.75rem;
        }
        
        /* Smaller racing stripes */
        .f1-card::before {
            width: 30px;
            height: 30px;
        }
        
        /* Better chat input on mobile */
        [data-testid="stChatInput"] {
            font-size: 16px !important; /* Prevent zoom on iOS */
        }
        
        /* DataFrame scrolling */
        [data-testid="stDataFrame"] {
            font-size: 0.8rem;
        }
        
        /* Tab adjustments */
        .stTabs [data-baseweb="tab"] {
            font-size: 0.8rem;
            padding: 0.5rem 0.75rem;
        }
    }
    
    /* Small phones (480px) */
    @media (max-width: 480px) {
        .main .block-container {
            padding: 0.25rem;
        }
        
        h1 {
            letter-spacing: 0.5px;
        }
        
        [data-testid="stMetric"] {
            padding: 0.4rem;
        }
        
        .f1-card {
            padding: 0.75rem;
        }
        
        /* Smaller icons on mobile */
        .f1-card > div:first-child {
            font-size: 2rem !important;
        }
        
        /* Adjust button text */
        .stButton > button {
            font-size: 0.75rem;
            padding: 0.4rem 0.8rem;
            letter-spacing: 0.5px;
        }
    }
    
    /* Large screens - maximize space */
    @media (min-width: 1200px) {
        .main .block-container {
            max-width: 1400px;
            padding: 2rem 3rem;
        }
    }
    
    /* Touch device optimizations */
    @media (hover: none) and (pointer: coarse) {
        /* Larger touch targets */
        button, a, [role="button"] {
            min-height: 44px;
            min-width: 44px;
        }
        
        /* Prevent text selection on tap */
        .stButton > button {
            -webkit-tap-highlight-color: rgba(225, 6, 0, 0.3);
            user-select: none;
        }
        
        /* Better scroll */
        * {
            -webkit-overflow-scrolling: touch;
        }
    }
</style>
""", unsafe_allow_html=True)


def main():
    """Main application entry point."""
    
    # Sidebar branding with racing visuals
    with st.sidebar:
        # Logo area
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0;">
            <div style="font-size: 3rem; margin-bottom: 0.5rem;">🏎️</div>
            <h1 style="font-family: 'Orbitron', sans-serif; font-size: 1.5rem; margin: 0; letter-spacing: 2px;">
                PITWALL IQ
            </h1>
            <p style="font-size: 0.75rem; color: #E10600; letter-spacing: 2px; margin-top: 0.25rem;">
                RACE SMARTER
            </p>
        </div>
        """, unsafe_allow_html=True)
        
        # Racing stripe separator
        st.markdown("""
        <div style="display: flex; justify-content: center; margin: 0.5rem 0;">
            <div style="display: flex; gap: 2px;">
                <div style="width: 15px; height: 3px; background: #E10600;"></div>
                <div style="width: 15px; height: 3px; background: #FFF;"></div>
                <div style="width: 15px; height: 3px; background: #E10600;"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        
        # Quick navigation
        st.markdown("### 🏁 Navigation")
        st.markdown("""
        <div style="font-size: 0.9rem;">
            <p>📊 <strong>Dashboard</strong> - Live stats</p>
            <p>🤖 <strong>Chatbot</strong> - Ask anything</p>
            <p>📋 <strong>Sources</strong> - Credits</p>
        </div>
        """, unsafe_allow_html=True)
        
        st.divider()
        
        # Footer with racing elements
        st.markdown("""
        <div style="text-align: center; padding: 1rem 0; font-size: 0.75rem; color: #666;">
            <div style="margin-bottom: 0.5rem;">🏆 🏎️ 🏁</div>
            <p>Made with ❤️ for F1 fans</p>
            <p style="color: #444;">v1.0.0 | Unofficial Project</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Main content - Landing page with racing visuals
    
    # Hero section with racing theme
    st.markdown("""
    <div style="text-align: center; padding: 2rem 0;">
        <div style="font-size: 4rem; margin-bottom: 0.5rem;">🏎️</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.title(f"PitWall IQ")
    
    st.markdown(f"""
    <div style="text-align: center; margin-bottom: 2rem;">
        <p style="font-size: 1.8rem; font-weight: 300; color: #E10600; font-family: 'Orbitron', sans-serif; letter-spacing: 3px;">
            {APP_SUBTITLE}
        </p>
        <p style="font-size: 1rem; color: #888; margin-top: 0.5rem;">
            {APP_TAGLINE}
        </p>
    </div>
    """, unsafe_allow_html=True)
    
    # Animated racing stripe divider
    st.markdown("""
    <div style="display: flex; justify-content: center; margin: 1rem 0 2rem 0;">
        <div style="display: flex; gap: 3px;">
            <div style="width: 30px; height: 4px; background: #E10600;"></div>
            <div style="width: 30px; height: 4px; background: #FFFFFF;"></div>
            <div style="width: 30px; height: 4px; background: #E10600;"></div>
            <div style="width: 30px; height: 4px; background: #FFFFFF;"></div>
            <div style="width: 30px; height: 4px; background: #E10600;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    **PitWall IQ** brings together real-time F1 data, telemetry insights, historical records, 
    and an AI-powered chatbot into one sleek dashboard.
    """)
    
    st.markdown("### 🏁 Get Started")
    st.markdown("Use the **sidebar navigation** to explore:")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="f1-card">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📊</div>
            <h3 style="color: #E10600; font-family: 'Orbitron', sans-serif;">DASHBOARD</h3>
            <p>Live standings, race results, pit stop data, and season progress - all in real-time.</p>
            <div style="margin-top: 1rem; font-size: 0.8rem; color: #666;">
                🏆 Standings • 📈 Charts • ⏱️ Telemetry
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="f1-card">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🤖</div>
            <h3 style="color: #E10600; font-family: 'Orbitron', sans-serif;">AI CHATBOT</h3>
            <p>Ask anything about F1 - from stats queries to technical questions and race strategies.</p>
            <div style="margin-top: 1rem; font-size: 0.8rem; color: #666;">
                💬 Chat • 📚 Knowledge • ⚡ Instant
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="f1-card">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">📋</div>
            <h3 style="color: #E10600; font-family: 'Orbitron', sans-serif;">SOURCES</h3>
            <p>Full transparency on all APIs and data sources powering this dashboard.</p>
            <div style="margin-top: 1rem; font-size: 0.8rem; color: #666;">
                🔗 APIs • 📰 News • 🤝 Credits
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    # Racing flag divider
    st.markdown("""
    <div style="display: flex; justify-content: center; margin: 2rem 0;">
        <span style="font-size: 1.5rem;">🏁</span>
    </div>
    """, unsafe_allow_html=True)
    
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
        - Powered by Google Gemini
        
        **Comprehensive Stats**
        - Telemetry data
        - Historical records
        - Fun facts & trivia
        """)
    
    # Checkered flag finish line
    st.markdown("""
    <div style="display: flex; justify-content: center; margin: 2rem 0 1rem 0;">
        <div style="display: flex; flex-wrap: wrap; width: 200px;">
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
            <div style="width: 20px; height: 20px; background: #1A1A1A;"></div>
            <div style="width: 20px; height: 20px; background: #FFF;"></div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown(f"""
    <div class="footer">
        <div style="font-size: 2rem; margin-bottom: 0.5rem;">🏎️</div>
        <h3 style="color: #E10600; margin-bottom: 0.25rem; font-family: 'Orbitron', sans-serif; letter-spacing: 3px;">
            PITWALL IQ
        </h3>
        <p style="font-size: 1rem; color: #E10600; margin-bottom: 1rem; letter-spacing: 2px;">
            {APP_SUBTITLE}
        </p>
        <p style="font-size: 0.8rem; color: #666;">
            An unofficial, fan-made project.<br>
            All Formula 1 data, names, and trademarks belong to their respective owners.
        </p>
        <div style="margin-top: 1rem; font-size: 1.2rem;">
            🏆 🏁 🏎️ 🏁 🏆
        </div>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()

