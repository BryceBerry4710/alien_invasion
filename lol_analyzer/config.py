"""
Configuration for the LoL Game Analyzer.
Copy .env.example to .env and fill in your keys.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Always load .env from the same directory as this config file
_HERE = Path(__file__).parent
load_dotenv(_HERE / ".env")

# ── Riot API ─────────────────────────────────────────────────────────────────
RIOT_API_KEY = os.getenv("RIOT_API_KEY", "")
REGION = os.getenv("REGION", "na1")
REGION_ROUTING = {
    "na1": "americas",
    "br1": "americas",
    "la1": "americas",
    "la2": "americas",
    "euw1": "europe",
    "eun1": "europe",
    "tr1": "europe",
    "ru": "europe",
    "kr": "asia",
    "jp1": "asia",
    "oc1": "sea",
    "sg2": "sea",
    "ph2": "sea",
    "tw2": "sea",
    "th2": "sea",
    "vn2": "sea",
}
ROUTING = REGION_ROUTING.get(REGION, "americas")

# ── Anthropic / Claude API ───────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
CLAUDE_MODEL = "claude-opus-4-7"          # latest & most capable

# ── App ───────────────────────────────────────────────────────────────────────
DEMO_MODE = not bool(RIOT_API_KEY)         # auto-enable demo when no key
MATCH_HISTORY_COUNT = 20                   # matches to pull / simulate
