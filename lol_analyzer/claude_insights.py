"""
Claude-powered AI insights for the LoL analyzer.
Sends structured player data and asks for rich, personalised analysis.
"""
import anthropic
import json
from config import ANTHROPIC_API_KEY, CLAUDE_MODEL


client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)


SYSTEM_PROMPT = """You are an elite League of Legends coach with Diamond+ experience.
You analyze player data and give sharp, actionable, hyper-personalised feedback.

Rules:
- Be direct and specific — no fluff.
- Use bullet points and headers for readability.
- Give concrete champion names, item choices, rune pages, and macro tips.
- Reference the player's actual stats in your reasoning.
- Tone: confident, encouraging, like a coach who wants you to climb.
- Format: Markdown (the UI will render it).
"""

def generate_full_analysis(analysis_data: dict) -> str:
    """Generate a comprehensive AI coaching report."""
    stats    = analysis_data["summoner_stats"]
    playstyle = analysis_data["playstyle"]
    strengths = analysis_data["strengths"]
    weaknesses = analysis_data["weaknesses"]
    recs      = analysis_data["champion_recs"]
    trend     = analysis_data["performance_trend"]
    matchups  = analysis_data["matchup_tips"]

    prompt = f"""
## Player Data Summary

**Overall Stats (last {stats['total_games']} ranked games)**
- Win Rate: {stats['win_rate']}% ({stats['wins']}W / {stats['losses']}L)
- KDA: {stats['avg_kda']} ({stats['avg_kills']}/{stats['avg_deaths']}/{stats['avg_assists']})
- CS/min: {stats['avg_cs_pm']}
- Avg Damage: {stats['avg_damage_k']}k
- Avg Vision Score: {stats['avg_vision']}

**Detected Playstyle:** {playstyle['primary']}
- Aggression axis: {playstyle['axes']['aggression']}/10
- Teamplay axis: {playstyle['axes']['teamplay']}/10
- Farming axis: {playstyle['axes']['farming']}/10
- Safety axis: {playstyle['axes']['safety']}/10

**Champion Performance:**
{json.dumps([{k: v for k, v in c.items()} for c in stats['by_champion']], indent=2)}

**Performance Trend:** {trend['direction']}
- Recent KDA: {trend['recent_kda']} vs older KDA: {trend['older_kda']}
- Recent Win Rate: {trend['recent_wr']}% vs older: {trend['older_wr']}%

**Matchup Results:**
{json.dumps(matchups[:6], indent=2)}

---

Please provide a comprehensive coaching report with these sections:

## 1. 🎯 Playstyle Assessment
Analyze this player's playstyle in detail. What kind of player are they?

## 2. 💪 What You're Doing Right
Expand on these identified strengths with specific advice to amplify them:
{chr(10).join(f'- {s}' for s in strengths)}

## 3. ⚠️ Areas to Improve
Deep dive into these weaknesses with exact drills and habits to fix them:
{chr(10).join(f'- {w}' for w in weaknesses)}

## 4. 🏆 Champion Pool Advice
Based on their playstyle and stats, give specific advice about:
- Which champions to keep playing
- Which to cut from the pool
- 2-3 champions to try that match their style
Recommended champions: {', '.join(r['champion'] for r in recs)}

## 5. ⚔️ Matchup Guide
Top 3 hardest matchups from their data with specific counterplay tips.

## 6. 📈 Immediate Climb Tips
3-5 bullet points: the highest-leverage changes they can make RIGHT NOW to gain LP.

## 7. 🔮 Win Prediction
Based on their data, what is their theoretical ceiling this season and why?
"""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def generate_matchup_tip(my_champion: str, enemy_champion: str) -> str:
    """Quick single-matchup tip."""
    prompt = f"""Give a concise (4-6 bullet points) matchup guide for playing {my_champion} ADC
    against {enemy_champion} in the bot lane. Cover: lane phase, powerspikes,
    itemization adjustments, and win conditions. Be specific and actionable."""

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=400,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text


def generate_champion_deep_dive(champion: str, stats: dict) -> str:
    """Deep dive on a specific champion the player uses."""
    prompt = f"""The player has these stats on {champion}:
    Win Rate: {stats.get('win_rate','?')}%
    KDA: {stats.get('kda','?')}
    Avg CS/min: {stats.get('avg_cs_pm','?')}
    Games: {stats.get('games','?')}

    Give a focused coaching breakdown (5-7 bullet points) covering:
    - What the stats tell us about their playstyle on this champion
    - The optimal build path right now
    - Key mechanics and combos to master
    - Win conditions and when to pick this champion
    - One thing they're likely doing wrong based on the stats
    """

    message = client.messages.create(
        model=CLAUDE_MODEL,
        max_tokens=500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}],
    )
    return message.content[0].text
