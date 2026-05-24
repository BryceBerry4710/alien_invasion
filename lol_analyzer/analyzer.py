"""
Statistical analysis engine.
Computes playstyle profile, champion strengths, matchup patterns,
and prepares a structured payload for Claude.
"""
from demo_data import compute_aggregates


# ── Playstyle archetypes ──────────────────────────────────────────────────────
ARCHETYPES = {
    "Hypercarry":  "Scales hard into late game, thrives in long games, high DPS output.",
    "Aggressive":  "Early-game dominant, seeks fights, snowballs from early leads.",
    "Safe Farmer": "Prioritises CS over skirmishes, patient lane phase.",
    "Teamfighter": "High assist counts, peaks in 5v5 teamfights.",
    "Mechanical":  "Outplays through mechanics, high kill contribution on complex champs.",
}

# ── Champion pools & their profiles ──────────────────────────────────────────
CHAMP_PROFILES = {
    "Jinx":         {"type": "Hypercarry", "difficulty": "Medium", "counterplay": "Mobility comps"},
    "Ezreal":       {"type": "Poke/Safe",  "difficulty": "High",   "counterplay": "All-in comps"},
    "Caitlyn":      {"type": "Lane bully", "difficulty": "Medium", "counterplay": "Assassins"},
    "Twitch":       {"type": "Hypercarry", "difficulty": "Medium", "counterplay": "Tanks/Engage"},
    "Tristana":     {"type": "Reset carry","difficulty": "Medium", "counterplay": "Lane bullies"},
    "Draven":       {"type": "Snowball",   "difficulty": "High",   "counterplay": "Poke lanes"},
    "Miss Fortune": {"type": "Teamfight",  "difficulty": "Low",    "counterplay": "Mobility"},
    "Lucian":       {"type": "Aggressive", "difficulty": "High",   "counterplay": "Poke ADCs"},
    "Kog'Maw":      {"type": "Hypercarry", "difficulty": "Medium", "counterplay": "Assassins"},
    "Vayne":        {"type": "Hypercarry", "difficulty": "High",   "counterplay": "Lane bullies"},
    "Xayah":        {"type": "Teamfight",  "difficulty": "Medium", "counterplay": "All-in"},
    "Aphelios":     {"type": "Hypercarry", "difficulty": "Very High","counterplay": "Aggressive"},
}

GOOD_MATCHUPS = {
    "Jinx":    ["Kog'Maw", "Twitch", "Miss Fortune", "Sivir"],
    "Ezreal":  ["Draven", "Jinx", "Xayah", "Aphelios"],
    "Caitlyn": ["Jinx", "Twitch", "Kog'Maw", "Miss Fortune"],
    "Draven":  ["Caitlyn", "Jinx", "Xayah", "Aphelios"],
    "Twitch":  ["Miss Fortune", "Sivir", "Ashe", "Jhin"],
}

BAD_MATCHUPS = {
    "Jinx":    ["Draven", "Caitlyn", "Lucian", "Kalista"],
    "Ezreal":  ["Caitlyn", "Miss Fortune", "Draven", "Lucian"],
    "Caitlyn": ["Draven", "Lucian", "Miss Fortune", "Kalista"],
    "Draven":  ["Ezreal", "Lucian", "Caitlyn", "Xayah"],
    "Twitch":  ["Draven", "Caitlyn", "Lucian", "Kalista"],
}


# ── Main entry point ──────────────────────────────────────────────────────────

def analyze(matches: list, mastery: list) -> dict:
    agg = compute_aggregates(matches)

    playstyle    = _detect_playstyle(agg, mastery)
    strengths    = _find_strengths(agg)
    weaknesses   = _find_weaknesses(agg)
    champ_recs   = _recommend_champions(playstyle, mastery, agg)
    matchup_tips = _matchup_analysis(mastery, matches)
    trend        = _performance_trend(matches)

    return {
        "summoner_stats":  agg,
        "playstyle":       playstyle,
        "strengths":       strengths,
        "weaknesses":      weaknesses,
        "champion_recs":   champ_recs,
        "matchup_tips":    matchup_tips,
        "performance_trend": trend,
        "mastery":         mastery,
        "match_history":   matches,
    }


# ── Playstyle detection ───────────────────────────────────────────────────────

def _detect_playstyle(agg: dict, mastery: list) -> dict:
    avg_kills    = agg["avg_kills"]
    avg_assists  = agg["avg_assists"]
    avg_deaths   = agg["avg_deaths"]
    avg_dmg      = agg["avg_damage_k"]
    avg_cs       = agg["avg_cs_pm"]

    # Score axes
    aggression   = min(10, avg_kills * 0.8 + avg_dmg * 0.15)
    teamplay     = min(10, avg_assists * 0.9)
    farming      = min(10, avg_cs * 1.1)
    safety       = max(0, 10 - avg_deaths * 1.2)

    # Primary archetype
    scores = {
        "Hypercarry":  farming * 0.6 + safety * 0.4,
        "Aggressive":  aggression * 0.7 + safety * 0.1,
        "Safe Farmer": farming * 0.8 + safety * 0.2,
        "Teamfighter": teamplay * 0.9 + aggression * 0.1,
        "Mechanical":  aggression * 0.5 + safety * 0.5,
    }
    primary = max(scores, key=scores.get)

    champ_types = [CHAMP_PROFILES.get(m["championName"], {}).get("type", "") for m in mastery[:3]]

    return {
        "primary":       primary,
        "description":   ARCHETYPES[primary],
        "axes": {
            "aggression": round(aggression, 1),
            "teamplay":   round(teamplay,   1),
            "farming":    round(farming,    1),
            "safety":     round(safety,     1),
        },
        "champion_affinity": champ_types,
    }


# ── Strength/weakness detection ───────────────────────────────────────────────

def _find_strengths(agg: dict) -> list[str]:
    s = []
    if agg["avg_kda"] >= 3.0:
        s.append(f"Excellent KDA ({agg['avg_kda']}) — you die infrequently and create value.")
    if agg["avg_cs_pm"] >= 8.5:
        s.append(f"Strong CSing ({agg['avg_cs_pm']}/min) — top-percentile gold income.")
    if agg["avg_vision"] >= 25:
        s.append(f"Good vision control ({agg['avg_vision']} avg) — aware of the map.")
    if agg["avg_damage_k"] >= 30:
        s.append(f"High damage output ({agg['avg_damage_k']}k avg) — impactful in teamfights.")
    top = [c for c in agg["by_champion"] if c["win_rate"] >= 60]
    if top:
        champs = ", ".join(c["champion"] for c in top[:3])
        s.append(f"Dominant on {champs} (≥60% win rate).")
    return s or ["Solid all-around performance — keep grinding!"]


def _find_weaknesses(agg: dict) -> list[str]:
    w = []
    if agg["avg_deaths"] >= 5.5:
        w.append(f"High average deaths ({agg['avg_deaths']}) — positioning or over-extending issues.")
    if agg["avg_cs_pm"] < 7.5:
        w.append(f"CS is below average ({agg['avg_cs_pm']}/min) — focus on last-hitting.")
    if agg["avg_vision"] < 18:
        w.append(f"Low vision score ({agg['avg_vision']}) — buy control wards more consistently.")
    if agg["win_rate"] < 50:
        w.append(f"Win rate of {agg['win_rate']}% — champion pool or decision-making may need review.")
    bad = [c for c in agg["by_champion"] if c["win_rate"] < 40 and c["games"] >= 3]
    if bad:
        champs = ", ".join(c["champion"] for c in bad[:2])
        w.append(f"Struggling on {champs} — consider benching or studying matchup guides.")
    return w or ["No glaring weaknesses detected — you're performing well across the board!"]


# ── Champion recommendations ──────────────────────────────────────────────────

def _recommend_champions(playstyle: dict, mastery: list, agg: dict) -> list[dict]:
    known = {m["championName"] for m in mastery}
    archetype = playstyle["primary"]

    candidates = {
        "Hypercarry":  [("Jinx","Strongest hypercarry in current meta."),
                        ("Kog'Maw","Shreds tanks — good in tank-heavy metas."),
                        ("Twitch","Invisible flanks + hypercarry scaling.")],
        "Aggressive":  [("Draven","Highest early-game damage of any ADC."),
                        ("Lucian","Aggressive skirmisher with strong lane."),
                        ("Miss Fortune","Oppressive lane + teamfight ultimate.")],
        "Safe Farmer": [("Ezreal","Safe poke, scales well, forgives positioning."),
                        ("Jinx","Minimal mechanical demands, huge payoff late."),
                        ("Caitlyn","Long range for safe laning phase.")],
        "Teamfighter": [("Miss Fortune","R is one of the best teamfight ultimates."),
                        ("Xayah","Feathers combo enables massive multi-kills."),
                        ("Jinx","Gets Excited passive rewards teamfight resets.")],
        "Mechanical":  [("Aphelios","Highest mechanical ceiling in ADC."),
                        ("Draven","Catching axes is the defining skill expression."),
                        ("Ezreal","Skillshot-based, rewards practice.")],
    }

    recs = []
    seen = set()
    for champ, reason in candidates.get(archetype, []):
        if champ not in seen:
            seen.add(champ)
            recs.append({
                "champion": champ,
                "reason":   reason,
                "already_play": champ in known,
                "profile":  CHAMP_PROFILES.get(champ, {}),
                "good_vs":  GOOD_MATCHUPS.get(champ, [])[:3],
                "bad_vs":   BAD_MATCHUPS.get(champ, [])[:3],
            })

    # Fill with high-mastery champs the player might be neglecting
    for m in mastery[:5]:
        champ = m["championName"]
        if champ not in seen:
            match_stat = next((c for c in agg["by_champion"] if c["champion"] == champ), None)
            if match_stat and match_stat["win_rate"] >= 55:
                seen.add(champ)
                recs.append({
                    "champion": champ,
                    "reason":   f"High mastery + {match_stat['win_rate']}% win rate — this is your carry pick.",
                    "already_play": True,
                    "profile":  CHAMP_PROFILES.get(champ, {}),
                    "good_vs":  GOOD_MATCHUPS.get(champ, [])[:3],
                    "bad_vs":   BAD_MATCHUPS.get(champ, [])[:3],
                })
    return recs[:5]


# ── Matchup analysis ──────────────────────────────────────────────────────────

def _matchup_analysis(mastery: list, matches: list) -> list[dict]:
    opp_results: dict[str, dict] = {}
    for m in matches:
        opp = m.get("vs_champion", "Unknown")
        if opp == "Unknown":
            continue
        if opp not in opp_results:
            opp_results[opp] = {"games": 0, "wins": 0}
        opp_results[opp]["games"] += 1
        opp_results[opp]["wins"]  += int(m["win"])

    tips = []
    for opp, res in sorted(opp_results.items(), key=lambda x: x[1]["games"], reverse=True):
        wr  = round(res["wins"] / res["games"] * 100, 1)
        tips.append({
            "opponent":  opp,
            "games":     res["games"],
            "win_rate":  wr,
            "verdict":   "Favourable" if wr >= 55 else ("Unfavourable" if wr < 45 else "Even"),
        })
    return tips


# ── Performance trend ─────────────────────────────────────────────────────────

def _performance_trend(matches: list) -> dict:
    if len(matches) < 4:
        return {"direction": "neutral", "note": "Not enough games."}

    half = len(matches) // 2
    recent = matches[:half]
    older  = matches[half:]

    def avg_kda(ms):
        k = sum(m["kills"]   for m in ms)
        d = sum(m["deaths"]  for m in ms)
        a = sum(m["assists"] for m in ms)
        return round((k + a) / max(d, 1), 2)

    def avg_wr(ms):
        return round(sum(m["win"] for m in ms) / len(ms) * 100, 1)

    rkda, okda = avg_kda(recent), avg_kda(older)
    rwr,  owr  = avg_wr(recent),  avg_wr(older)

    direction = "improving" if (rkda > okda and rwr >= owr - 5) else \
                "declining"  if (rkda < okda and rwr < owr - 5) else "stable"

    return {
        "direction":     direction,
        "recent_kda":    rkda,
        "older_kda":     okda,
        "recent_wr":     rwr,
        "older_wr":      owr,
        "note": (
            "📈 You're trending upward — keep it up!"    if direction == "improving" else
            "📉 Recent games are slipping — take a break or revisit fundamentals." if direction == "declining" else
            "➡️  Consistent performance — solid foundation."
        ),
    }
