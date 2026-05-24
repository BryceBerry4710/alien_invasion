"""
Realistic demo data simulating a Diamond-level ADC/mid main on NA.
All data follows the same schema as the real Riot API pipeline.
"""
import random

# ── Summoner profile ──────────────────────────────────────────────────────────
SUMMONER = {
    "gameName": "GalacticCarry",
    "tagLine": "NA1",
    "summonerLevel": 287,
    "profileIconId": 4895,
    "puuid": "demo-puuid-000",
    "region": "na1",
    "rank": "Diamond II",
    "lp": 47,
    "wins": 184,
    "losses": 163,
}

# ── Champion mastery ──────────────────────────────────────────────────────────
MASTERY = [
    {"championId": 222, "championName": "Jinx",       "masteryPoints": 487_321, "masteryLevel": 7},
    {"championId": 81,  "championName": "Ezreal",     "masteryPoints": 312_808, "masteryLevel": 7},
    {"championId": 51,  "championName": "Caitlyn",    "masteryPoints": 219_445, "masteryLevel": 6},
    {"championId": 29,  "championName": "Twitch",     "masteryPoints": 178_900, "masteryLevel": 6},
    {"championId": 18,  "championName": "Tristana",   "masteryPoints": 143_200, "masteryLevel": 6},
    {"championId": 119, "championName": "Draven",     "masteryPoints": 98_400,  "masteryLevel": 5},
    {"championId": 21,  "championName": "Miss Fortune","masteryPoints": 76_200,  "masteryLevel": 5},
    {"championId": 236, "championName": "Lucian",     "masteryPoints": 54_100,  "masteryLevel": 5},
]

# ── Match history template ─────────────────────────────────────────────────────
def _match(champ, role, kda, cs_pm, win, vs, dmg_k, gold, duration_m, patch, vs_champ, kills, deaths, assists):
    return {
        "champion": champ,
        "role": role,
        "kda": kda,
        "kills": kills,
        "deaths": deaths,
        "assists": assists,
        "cs_per_min": cs_pm,
        "win": win,
        "vision_score": vs,
        "damage_thousands": dmg_k,
        "gold_thousands": gold,
        "duration_minutes": duration_m,
        "patch": patch,
        "vs_champion": vs_champ,
        "items": _pick_items(champ),
        "first_blood": random.random() < 0.18,
        "pentakill": False,
        "quadrakill": random.random() < 0.05,
        "early_lead": (kills - deaths) > 0 if duration_m < 25 else None,
    }

_adc_items   = ["Kraken Slayer", "Galeforce", "Infinity Edge", "Navori Flickerblade", "Lord Dominik's"]
_build_map = {
    "Jinx":        ["Kraken Slayer", "Runaan's Hurricane", "Infinity Edge", "Lord Dominik's", "Mortal Reminder"],
    "Ezreal":      ["Trinity Force", "Essence Reaver", "Muramana", "Shadowflame", "Serylda's Grudge"],
    "Caitlyn":     ["Galeforce", "Kraken Slayer", "Infinity Edge", "Rapid Firecannon", "Lord Dominik's"],
    "Twitch":      ["Kraken Slayer", "Runaan's Hurricane", "Infinity Edge", "Mortal Reminder", "Wit's End"],
    "Tristana":    ["Galeforce", "Kraken Slayer", "Infinity Edge", "Stormrazor", "Lord Dominik's"],
    "Draven":      ["Kraken Slayer", "Essence Reaver", "Infinity Edge", "Lord Dominik's", "Mortal Reminder"],
    "Miss Fortune":["Galeforce", "Kraken Slayer", "Infinity Edge", "Mortal Reminder", "Serylda's Grudge"],
    "Lucian":      ["Trinity Force", "Kraken Slayer", "Navori Flickerblade", "Lord Dominik's", "Infinity Edge"],
}

def _pick_items(champ):
    return _build_map.get(champ, _adc_items)[:4]

MATCH_HISTORY = [
    _match("Jinx",         "ADC",  "8/3/11", 9.2, True,  28, 38.4, 16.2, 34, "15.9", "Vayne",      8,  3, 11),
    _match("Ezreal",       "ADC",  "6/5/7",  8.7, False, 22, 24.1, 13.8, 28, "15.9", "Jhin",       6,  5,  7),
    _match("Jinx",         "ADC",  "12/2/8", 9.5, True,  31, 42.7, 17.1, 38, "15.9", "Caitlyn",   12,  2,  8),
    _match("Caitlyn",      "ADC",  "9/4/6",  8.9, True,  24, 29.3, 14.5, 30, "15.9", "Jinx",       9,  4,  6),
    _match("Twitch",       "ADC",  "3/7/4",  7.8, False, 18, 18.9, 11.2, 25, "15.8", "Draven",     3,  7,  4),
    _match("Jinx",         "ADC",  "10/5/9", 9.1, True,  27, 35.6, 15.8, 36, "15.8", "Tristana",  10,  5,  9),
    _match("Tristana",     "ADC",  "7/6/5",  8.4, False, 20, 26.8, 13.1, 31, "15.8", "Miss Fortune",7, 6,  5),
    _match("Draven",       "ADC",  "14/4/3", 9.8, True,  25, 44.2, 16.9, 28, "15.8", "Jinx",      14,  4,  3),
    _match("Jinx",         "ADC",  "5/8/12", 8.0, False, 32, 22.1, 12.4, 42, "15.7", "Ezreal",     5,  8, 12),
    _match("Ezreal",       "ADC",  "8/4/9",  8.6, True,  21, 28.4, 14.2, 33, "15.7", "Caitlyn",    8,  4,  9),
    _match("Jinx",         "ADC",  "11/3/7", 9.3, True,  29, 39.8, 16.4, 35, "15.7", "Kog'Maw",   11,  3,  7),
    _match("Miss Fortune",  "ADC", "6/5/8",  8.2, True,  23, 27.6, 13.7, 29, "15.7", "Lucian",     6,  5,  8),
    _match("Jinx",         "ADC",  "4/9/6",  7.9, False, 26, 19.3, 11.8, 39, "15.6", "Vayne",      4,  9,  6),
    _match("Caitlyn",      "ADC",  "10/2/11",9.4, True,  30, 33.7, 15.6, 32, "15.6", "Twitch",    10,  2, 11),
    _match("Twitch",       "ADC",  "15/6/8", 9.6, True,  22, 47.1, 17.8, 41, "15.6", "Jinx",      15,  6,  8),
    _match("Ezreal",       "ADC",  "7/5/6",  8.5, False, 20, 25.3, 13.4, 27, "15.6", "Draven",     7,  5,  6),
    _match("Jinx",         "ADC",  "9/4/10", 9.0, True,  28, 36.9, 15.9, 37, "15.5", "Miss Fortune",9, 4, 10),
    _match("Lucian",       "ADC",  "8/7/5",  8.3, False, 19, 23.8, 12.9, 26, "15.5", "Caitlyn",    8,  7,  5),
    _match("Jinx",         "ADC",  "13/1/6", 9.7, True,  34, 45.8, 17.4, 40, "15.5", "Kog'Maw",   13,  1,  6),
    _match("Draven",       "ADC",  "11/5/4", 9.4, True,  23, 41.3, 16.1, 29, "15.5", "Ezreal",    11,  5,  4),
]

# ── Pre-computed aggregate stats ───────────────────────────────────────────────
def compute_aggregates(matches):
    wins   = [m for m in matches if m["win"]]
    losses = [m for m in matches if not m["win"]]

    by_champ = {}
    for m in matches:
        c = m["champion"]
        if c not in by_champ:
            by_champ[c] = {"games": 0, "wins": 0, "kills": 0, "deaths": 0,
                           "assists": 0, "cs_per_min": [], "damage": []}
        by_champ[c]["games"]    += 1
        by_champ[c]["wins"]     += int(m["win"])
        by_champ[c]["kills"]    += m["kills"]
        by_champ[c]["deaths"]   += m["deaths"]
        by_champ[c]["assists"]  += m["assists"]
        by_champ[c]["cs_per_min"].append(m["cs_per_min"])
        by_champ[c]["damage"].append(m["damage_thousands"])

    champ_stats = []
    for champ, s in by_champ.items():
        d = max(s["deaths"], 1)
        champ_stats.append({
            "champion":   champ,
            "games":      s["games"],
            "win_rate":   round(s["wins"] / s["games"] * 100, 1),
            "kda":        round((s["kills"] + s["assists"]) / d, 2),
            "avg_kills":  round(s["kills"]   / s["games"], 1),
            "avg_deaths": round(s["deaths"]  / s["games"], 1),
            "avg_assists":round(s["assists"] / s["games"], 1),
            "avg_cs_pm":  round(sum(s["cs_per_min"]) / len(s["cs_per_min"]), 1),
            "avg_dmg_k":  round(sum(s["damage"])     / len(s["damage"]), 1),
        })
    champ_stats.sort(key=lambda x: x["games"], reverse=True)

    all_kills   = sum(m["kills"]   for m in matches)
    all_deaths  = sum(m["deaths"]  for m in matches)
    all_assists = sum(m["assists"] for m in matches)

    return {
        "total_games":   len(matches),
        "wins":          len(wins),
        "losses":        len(losses),
        "win_rate":      round(len(wins) / len(matches) * 100, 1),
        "avg_kda":       round((all_kills + all_assists) / max(all_deaths, 1), 2),
        "avg_kills":     round(all_kills   / len(matches), 1),
        "avg_deaths":    round(all_deaths  / len(matches), 1),
        "avg_assists":   round(all_assists / len(matches), 1),
        "avg_cs_pm":     round(sum(m["cs_per_min"] for m in matches) / len(matches), 1),
        "avg_vision":    round(sum(m["vision_score"] for m in matches) / len(matches), 1),
        "avg_damage_k":  round(sum(m["damage_thousands"] for m in matches) / len(matches), 1),
        "by_champion":   champ_stats,
        "role_breakdown": {"ADC": len(matches), "MID": 0, "JGL": 0, "TOP": 0, "SUP": 0},
        "patch_trend":   _patch_trend(matches),
        "recent_streak": _streak(matches),
    }

def _patch_trend(matches):
    patches = {}
    for m in matches:
        p = m["patch"]
        if p not in patches:
            patches[p] = {"games": 0, "wins": 0}
        patches[p]["games"] += 1
        patches[p]["wins"]  += int(m["win"])
    return [
        {"patch": p, "games": v["games"],
         "win_rate": round(v["wins"] / v["games"] * 100, 1)}
        for p, v in sorted(patches.items())
    ]

def _streak(matches):
    """Return current streak as +N (win) or -N (loss)."""
    if not matches:
        return 0
    last = matches[0]["win"]
    count = 0
    for m in matches:
        if m["win"] == last:
            count += 1
        else:
            break
    return count if last else -count
