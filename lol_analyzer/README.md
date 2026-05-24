# ⚔️ LoL Analyzer — AI-Powered Game Coach

Analyze your League of Legends match data with Claude AI. Get personalized coaching, champion recommendations, matchup tips, and performance insights — all based on your actual gameplay.

## Features

| Feature | Description |
|---|---|
| 📊 **Stats Dashboard** | Win rate, KDA, CS/min, damage, vision score across recent games |
| 🎯 **Playstyle Detection** | Auto-classifies you: Hypercarry, Aggressive, Safe Farmer, Teamfighter, Mechanical |
| 📈 **Performance Trend** | Are you improving or declining vs. your own baseline? |
| 🏆 **Champion Analysis** | Per-champion win rate, KDA, damage, ranked by games played |
| 🎮 **Champion Recs** | AI-recommended champions that match your playstyle |
| ⚔️ **Matchup Tracker** | Win rate against every lane opponent you've faced |
| 🤖 **Claude Coaching Report** | Full personalized coaching report from Claude AI |
| 💬 **Matchup Advisor** | Ask Claude for tips on any specific ADC vs ADC matchup |
| 🔬 **Champion Deep Dive** | Get per-champion coaching based on your actual stats |

## Quick Start

### 1. Clone & install

```bash
cd lol_analyzer
pip install -r requirements.txt
```

### 2. Configure your API keys

```bash
cp .env.example .env
```

Edit `.env`:

```env
# Get a free key at https://developer.riotgames.com
# ⚠️ Dev keys expire every 24h and are IP-restricted to your machine
RIOT_API_KEY=RGAPI-your-key-here

# Get a key at https://console.anthropic.com (for AI coaching)
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Your region (na1, euw1, kr, etc.)
REGION=na1
```

### 3. Run

```bash
bash start.sh
# or
python app.py
```

Open **http://localhost:5000** in your browser.

## Configuration

### Riot API Key Notes

- **Development keys** (RGAPI-...) expire every **24 hours** and are IP-restricted to your machine. Regenerate at [developer.riotgames.com](https://developer.riotgames.com) daily.
- **Production keys** are permanent and available after submitting a project for approval. Recommended if you plan to use this regularly.
- Without a key (or on error), the app runs in **Demo Mode** with realistic sample data.

### Claude AI Key

Add your `ANTHROPIC_API_KEY` from [console.anthropic.com](https://console.anthropic.com) to unlock:
- Full coaching report
- Real-time matchup advisor
- Champion deep dives

The app runs without it — AI buttons will show a friendly message.

## Architecture

```
lol_analyzer/
├── app.py              # Flask backend + API routes
├── config.py           # Environment config
├── riot_api.py         # Riot Games API client (with demo fallback)
├── demo_data.py        # Realistic sample data for demo mode
├── analyzer.py         # Stats analysis + playstyle detection engine
├── claude_insights.py  # Claude AI integration
├── templates/
│   └── index.html      # Frontend (dark LoL theme)
├── static/
│   ├── style.css       # Dark gold LoL aesthetic
│   └── app.js          # Frontend logic
├── .env.example        # Config template
└── start.sh            # One-command startup
```

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `GET /` | — | Web UI |
| `GET /api/health` | — | Health check + mode status |
| `GET /api/summoner?name=X&tag=Y` | — | Summoner info |
| `GET /api/analyze?name=X&tag=Y` | — | Full analysis |
| `POST /api/ai-report` | JSON | Full Claude coaching report |
| `POST /api/matchup-tip` | JSON | Quick matchup tips from Claude |
| `POST /api/champion-dive` | JSON | Champion-specific coaching |

## Supported Regions

`na1` · `euw1` · `eun1` · `kr` · `br1` · `la1` · `la2` · `oc1` · `tr1` · `ru` · `jp1`

---

*Not affiliated with Riot Games. League of Legends is a trademark of Riot Games, Inc.*
