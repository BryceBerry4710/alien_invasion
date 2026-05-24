#!/usr/bin/env bash
# LoL Analyzer — startup script

set -e
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🎮 LoL Analyzer — AI-Powered Game Coach"
echo "========================================"

# Install deps if needed
if ! python3 -c "import flask" &>/dev/null; then
  echo "📦 Installing dependencies..."
  pip3 install -r requirements.txt -q
fi

# Check config
if [ -f .env ]; then
  source .env
  if [ -z "$RIOT_API_KEY" ] || [[ "$RIOT_API_KEY" == *"your-key"* ]]; then
    echo "⚠️  RIOT_API_KEY not set — running in Demo Mode"
  else
    echo "✅ Riot API key loaded"
  fi
  if [ -z "$ANTHROPIC_API_KEY" ] || [[ "$ANTHROPIC_API_KEY" == *"your-key"* ]]; then
    echo "⚠️  ANTHROPIC_API_KEY not set — AI features disabled"
  else
    echo "✅ Claude AI key loaded"
  fi
else
  echo "⚠️  No .env file found — running in Demo Mode"
  echo "   Copy .env.example to .env and add your keys"
fi

echo ""
echo "🚀 Starting server at http://localhost:5000"
echo "   Press Ctrl+C to stop"
echo ""

python3 app.py
