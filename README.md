<img width="2295" height="3874" alt="image" src="https://github.com/user-attachments/assets/1243a009-c86d-41b6-b3ec-34789ec2e861" /># 🏎️ PitWall IQ

**Your Ultimate Formula 1 Intelligence, Analytics, and Insights Dashboard**

PitWall IQ is a lightweight, high-performance Formula 1 analytics dashboard built with Streamlit. It brings together real-time standings, race insights, telemetry highlights, historical records, trivia, and fresh F1 news — all in one beautifully designed interface.

The app also includes an F1-aware conversational chatbot powered by a free-tier cloud LLM, letting you ask anything from stats queries to deep technical F1 questions.

**Zero local storage. No heavy installs. No costs. Just pure racing intelligence.**

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)

---

## 🚀 Features

### 📊 F1 Overview Dashboard
- Live driver & constructor standings
- Race results and seasonal progress
- Line charts for points evolution
- Fastest pit stops & top-speed metrics
- Curated historical records & iconic F1 stats
- Fun facts refreshed from external trivia sites
- Up-to-date F1 news from RSS/official sources

### 💬 F1 Chatbot
- Free-tier hosted LLM (Groq / Llama 3.3)
- Understands F1 terminology & context
- Automatically answers:
  - Stats questions (standings, wins, points) via live data
  - General F1 knowledge via AI
  - Tech, strategy, tyres, drivers, history, etc.

### 📚 Sources & Credits Page
- Full transparency of all APIs, websites, and LLM providers used
- Designed to keep data clear, verifiable, and open

---

## 🏗️ Architecture

```
PitWall-IQ/
├── app.py                          # Main Streamlit entrypoint
├── pages/
│   ├── 01_F1_Overview_Dashboard.py # Dashboard page
│   ├── 02_F1_Chatbot.py            # Chatbot page
│   └── 03_Sources_and_Credits.py   # Sources page
├── core/
│   ├── config.py                   # Configuration & constants
│   └── cache.py                    # Caching utilities
├── data_sources/
│   ├── f1_api.py                   # Jolpica F1 API client
│   ├── telemetry.py                # OpenF1 API client
│   ├── news_web.py                 # RSS news fetcher
│   └── fun_facts_web.py            # Trivia & records
├── chat/
│   ├── llm_client.py               # Groq LLM client
│   └── router.py                   # Query routing logic
├── .streamlit/
│   └── config.toml                 # Streamlit theme
├── requirements.txt                # Python dependencies
└── README.md                       # This file
```

### Key Design Principles
- ✅ No database required
- ✅ No files written at runtime
- ✅ No local LLM server needed
- ✅ Pure API-driven data
- ✅ In-memory caching only (`st.cache_data`)

---

## 📦 Installation

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)

### Step 1: Clone the Repository
```bash
git clone https://github.com/yourusername/pitwall-iq.git
cd pitwall-iq
```

### Step 2: Create a Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Set Up Environment Variables

The chatbot requires a Groq API key for AI-powered responses (stats queries work without it).

**Get a free Groq API key:**
1. Visit https://console.groq.com/
2. Sign up (free, no credit card required)
3. Go to API Keys → Create new key

**Set the environment variable:**

```bash
# Windows (PowerShell)
$env:GROQ_API_KEY="your-api-key-here"

# Windows (CMD)
set GROQ_API_KEY=your-api-key-here

# macOS/Linux
export GROQ_API_KEY="your-api-key-here"
```

Or create a `.env` file (optional, requires `python-dotenv`):
```env
GROQ_API_KEY=your-api-key-here
```

### Step 5: Run the Application
```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## 🔧 Configuration

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | For chatbot AI | Your Groq API key |
| `GROQ_MODEL` | No | LLM model name (default: `llama-3.3-70b-versatile`) |

### Customization

Edit `core/config.py` to customize:
- Default season year
- Cache TTL (time-to-live) durations
- Team colors
- System prompts for chatbot
- API timeouts

---

## 🌐 Data Sources

| Source | Description | URL |
|--------|-------------|-----|
| **Jolpica F1 API** | Race results, standings, schedules | https://api.jolpi.ca/ergast/f1 |
| **OpenF1 API** | Telemetry, pit stops, car data | https://api.openf1.org/v1 |
| **RaceFans** | F1 news (RSS) | https://www.racefans.net/feed/ |
| **PlanetF1** | F1 news (RSS) | https://www.planetf1.com/feed/ |
| **Autosport** | F1 news (RSS) | https://www.autosport.com/rss/f1/news/ |
| **Groq** | LLM inference | https://groq.com |

---

## 📱 Screenshots

*(Coming soon)*

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## ⚠️ Disclaimer

**This is an unofficial, fan-made project.**

- PitWall IQ is not affiliated with, endorsed by, or connected to Formula 1, FIA, or any F1 team.
- All Formula 1 logos, trademarks, and content belong to their respective owners.
- Data is provided "as-is" from third-party APIs and may contain inaccuracies or delays.
- This project is for educational and entertainment purposes only.

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 💡 Future Enhancements

- [ ] Driver & team comparison modules
- [ ] Circuit-specific insights
- [ ] Race-weekend mode with FP/Q/R coverage
- [ ] AI-powered summaries for each GP weekend
- [ ] Tyre strategy visualizations
- [ ] Weather integration

---

## Architecture Diagram
<img width="2295" height="3874" alt="image" src="https://github.com/user-attachments/assets/69301519-f232-4789-a7a7-06bfefdc4749" />


**Built with ❤️ for F1 fans everywhere**

🏎️ *"If you no longer go for a gap that exists, you are no longer a racing driver."* - Ayrton Senna
