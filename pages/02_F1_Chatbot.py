"""
F1 Chatbot Page

AI-powered F1 assistant that can:
- Answer stats questions using live API data
- Answer general F1 questions using LLM
- Maintain conversation context within the session
"""

import streamlit as st
from datetime import datetime

from core.config import APP_ICON, is_llm_configured, LLM_MODEL, CURRENT_YEAR
from core.cache import get_session_state, set_session_state, append_to_session_list, clear_session_key
from chat.router import route_query, get_quick_stats
from chat.llm_client import check_llm_health


# Page configuration
st.set_page_config(
    page_title="F1 Chatbot | PitWall IQ",
    page_icon=APP_ICON,
    layout="wide",
)

# Initialize chat history in session state
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

if "chat_initialized" not in st.session_state:
    st.session_state.chat_initialized = False


def get_welcome_message() -> str:
    """Generate a welcome message with current season stats."""
    stats = get_quick_stats()
    
    welcome = f"""👋 Welcome to **PitWall IQ** — *Race Smarter. Know Everything.*

I'm your AI-powered pit crew for F1 intelligence! I can help you with:
- 📊 **Live stats** - standings, results, points
- 🏎️ **Race info** - schedules, pit stops, speeds  
- 📚 **F1 knowledge** - history, rules, technical details
- 🤔 **General questions** - strategies, comparisons, predictions

"""
    
    if stats.get("driver_leader"):
        welcome += f"**{CURRENT_YEAR} Season Update:**\n"
        welcome += f"- 🏆 Driver Leader: {stats['driver_leader']}\n"
        if stats.get("constructor_leader"):
            welcome += f"- 🏭 Constructor Leader: {stats['constructor_leader']}\n"
        if stats.get("races_completed") is not None:
            welcome += f"- 🏁 Progress: {stats['races_completed']}/{stats['races_total']} races\n"
    
    welcome += "\n**Try asking:**\n"
    welcome += "- \"Who is leading the championship?\"\n"
    welcome += "- \"Show me the constructor standings\"\n"
    welcome += "- \"What makes Monaco such a challenging circuit?\"\n"
    welcome += "- \"Explain DRS and how it works\"\n"
    
    return welcome


def render_message(role: str, content: str, source: str | None = None):
    """Render a chat message with appropriate styling."""
    with st.chat_message(role, avatar="🏎️" if role == "assistant" else None):
        st.markdown(content)
        if source:
            source_label = "📊 Live Data" if source == "data" else "🤖 AI Response"
            st.caption(source_label)


# Racing header
st.markdown("""
<div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1rem;">
    <span style="font-size: 2.5rem;">🤖</span>
    <div>
        <h1 style="margin: 0; font-family: 'Orbitron', sans-serif; letter-spacing: 2px;">F1 CHATBOT</h1>
        <p style="margin: 0; color: #E10600; font-size: 0.9rem; letter-spacing: 2px;">YOUR AI-POWERED PIT CREW</p>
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

st.markdown("Ask me anything about Formula 1!")

# Sidebar with info and controls
with st.sidebar:
    st.markdown("### 🤖 Chatbot Status")
    
    # Check LLM status
    if is_llm_configured():
        with st.spinner("Checking AI status..."):
            health = check_llm_health()
        
        if health["available"]:
            st.success(f"✅ AI Active: {LLM_MODEL}")
        else:
            st.warning(f"⚠️ AI Limited: {health.get('error', 'Unknown')}")
    else:
        st.warning("⚠️ AI not configured")
        st.info("""
        To enable AI responses, set the `GROQ_API_KEY` environment variable.
        
        Stats queries will still work using live data!
        """)
    
    st.divider()
    
    st.markdown("### ℹ️ How It Works")
    st.markdown("""
    **Stats Questions** → Live API Data
    - Standings, results, schedules
    - Pit stops, lap times
    - No AI needed!
    
    **General Questions** → AI (Groq LLM)
    - History, rules, technical
    - Strategy, comparisons
    - Requires API key
    """)
    
    st.divider()
    
    # Clear chat button
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.chat_messages = []
        st.session_state.chat_initialized = False
        st.rerun()
    
    st.divider()
    
    st.markdown("### 💡 Example Questions")
    
    examples = [
        "Who is leading the 2024 championship?",
        "Show me constructor standings",
        "What's the next race?",
        "Fastest pit stops this season",
        "How does the points system work?",
        "Why is Monza called the Temple of Speed?",
    ]
    
    for example in examples:
        if st.button(example, key=f"example_{example}", use_container_width=True):
            # Add to chat
            st.session_state.chat_messages.append({
                "role": "user",
                "content": example,
                "timestamp": datetime.now().isoformat()
            })
            st.rerun()

# Main chat area
chat_container = st.container()

with chat_container:
    # Show welcome message if chat is empty
    if not st.session_state.chat_messages and not st.session_state.chat_initialized:
        render_message("assistant", get_welcome_message())
        st.session_state.chat_initialized = True
    
    # Display chat history
    for message in st.session_state.chat_messages:
        render_message(
            message["role"],
            message["content"],
            message.get("source")
        )
    
    # Process any pending user message (from example buttons)
    if st.session_state.chat_messages and st.session_state.chat_messages[-1]["role"] == "user":
        if "processed" not in st.session_state.chat_messages[-1]:
            user_message = st.session_state.chat_messages[-1]["content"]
            
            # Build conversation history for context
            history = []
            for msg in st.session_state.chat_messages[:-1]:  # Exclude current message
                history.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })
            
            # Get response
            with st.spinner("Thinking..."):
                response = route_query(user_message, history if history else None)
            
            # Mark as processed
            st.session_state.chat_messages[-1]["processed"] = True
            
            # Add assistant response
            if response["success"]:
                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": response["content"],
                    "source": response["source"],
                    "timestamp": datetime.now().isoformat()
                })
            else:
                error_content = response.get("error", "Sorry, I encountered an error processing your request.")
                st.session_state.chat_messages.append({
                    "role": "assistant",
                    "content": f"❌ {error_content}",
                    "source": response["source"],
                    "timestamp": datetime.now().isoformat()
                })
            
            st.rerun()

# Chat input
if prompt := st.chat_input("Ask me about F1..."):
    # Add user message
    st.session_state.chat_messages.append({
        "role": "user",
        "content": prompt,
        "timestamp": datetime.now().isoformat()
    })
    st.rerun()

# Footer
st.markdown("---")
st.caption(
    "💡 Tip: For the most accurate current standings and results, "
    "ask about specific data like \"driver standings\" or \"next race\"."
)

