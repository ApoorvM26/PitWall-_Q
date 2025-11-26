# PitWall-_Q
PitWall IQ is your all-in-one Formula 1 intelligence hub, combining live standings, race stats, telemetry insights, trivia, historical records, and news into one sleek dashboard. Featuring a smart F1 chatbot, PitWall IQ turns raw racing data into fast, clear, and interactive insights.

🏎️ PitWall IQ
Your ultimate Formula 1 intelligence, analytics, and insights dashboard.

PitWall IQ is a lightweight, high-performance Formula 1 analytics dashboard built with Streamlit. It brings together real-time standings, race insights, telemetry highlights, historical records, trivia, and fresh F1 news — all in one beautifully designed interface.

The app also includes an F1-aware conversational chatbot powered by a free-tier cloud LLM, letting you ask anything from stats queries to deep technical F1 questions.

Zero local storage. No heavy installs. No costs. Just pure racing intelligence.

🚀 Features
📊 F1 Overview Dashboard

Live driver & constructor standings

Race results and seasonal progress

Line charts for points evolution

Fastest pit stops & top-speed metrics

Curated historical records & iconic F1 stats

Fun facts refreshed from external trivia sites

Up-to-date F1 news from RSS/official sources

💬 F1 Chatbot

Free-tier hosted LLM (e.g., Groq / Hugging Face)

Understands F1 terminology & context

Automatically answers:

Stats questions (standings, wins, points)

General F1 knowledge

Tech, strategy, tyres, drivers, history, etc.

📚 Sources & Credits Page

Full transparency of all APIs, websites, and LLM providers used

Designed to keep data clear, verifiable, and open

🧱 Architecture Highlights

Frontend: Streamlit multipage application

No local storage: No DB, no caching files, no embeddings on disk

APIs used:

Ergast-like API for standings & results

OpenF1 / FastF1 for telemetry & race metrics

RSS/HTML parsing for news

Trivia, records, and fun facts scraped from external sources

LLM: Hosted free-tier model (via Groq/HF Inference)

Caching: Only in-memory via st.cache_data (ephemeral)

📦 Tech Stack

Python 3.10+

Streamlit

Requests

BeautifulSoup4

Pandas

🌐 Pages Overview
1. F1 Overview Dashboard

Live stats, charts, telemetry, trivia, historical records, and news.

2. F1 Chatbot

Ask questions about drivers, seasons, races, tyre strategies, histories, and technical terms.

3. Sources & Credits

Displays all APIs, websites, and LLM providers powering the app.

📝 Disclaimer

PitWall IQ is an unofficial, fan-made project.
All Formula 1 data, names, trademarks, and content belong to their respective owners.

💡 Future Enhancements

Driver & team comparison modules

Circuit-specific insights

Race-weekend mode with FP/Q/R coverage

AI-powered summaries for each GP weekend

Optional local RAG mode (still keeping it lightweight!)

Free-tier LLM API (Groq / Hugging Face)

No GPU needed. No Docker needed. No local models involved.
