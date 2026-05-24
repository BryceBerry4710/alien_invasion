"""
Riot Games API client.
Auto-falls back to demo data when:
  - RIOT_API_KEY is not set
  - API returns an error (e.g. dev key is IP-restricted from cloud servers)
"""
import requests
import demo_data
from config import RIOT_API_KEY, REGION, ROUTING, DEMO_MODE

BASE  = f"https://{REGION}.api.riotgames.com"
ROUTE = f"https://{ROUTING}.api.riotgames.com"
HEADERS = {"X-Riot-Token": RIOT_API_KEY}


# ── Public API ────────────────────────────────────────────────────────────────

def get_summoner(game_name: str, tag_line: str) -> dict:
    if DEMO_MODE:
        s = dict(demo_data.SUMMONER)
        s["gameName"] = game_name
        s["tagLine"]  = tag_line
        return s

    try:
        # 1. Resolve Riot ID → PUUID
        r = requests.get(
            f"{ROUTE}/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}",
            headers=HEADERS, timeout=10
        )
        r.raise_for_status()
        account = r.json()

        # 2. Summoner by PUUID
        r2 = requests.get(
            f"{BASE}/lol/summoner/v4/summoners/by-puuid/{account['puuid']}",
            headers=HEADERS, timeout=10
        )
        r2.raise_for_status()
        summoner = r2.json()

        # 3. Ranked info
        r3 = requests.get(
            f"{BASE}/lol/league/v4/entries/by-summoner/{summoner['id']}",
            headers=HEADERS, timeout=10
        )
        r3.raise_for_status()
        leagues = r3.json()
        solo = next((l for l in leagues if l["queueType"] == "RANKED_SOLO_5x5"), {})

        return {
            "gameName":      game_name,
            "tagLine":       tag_line,
            "summonerLevel": summoner.get("summonerLevel", 0),
            "profileIconId": summoner.get("profileIconId", 1),
            "puuid":         account["puuid"],
            "region":        REGION,
            "rank":          f"{solo.get('tier','Unranked')} {solo.get('rank','')}".strip(),
            "lp":            solo.get("leaguePoints", 0),
            "wins":          solo.get("wins", 0),
            "losses":        solo.get("losses", 0),
        }

    except Exception as e:
        # Dev keys are IP-restricted — fall back gracefully with a warning
        print(f"[riot_api] API error ({e}), falling back to demo data")
        s = dict(demo_data.SUMMONER)
        s["gameName"] = game_name
        s["tagLine"]  = tag_line
        s["_demo_fallback"] = True
        return s


def get_match_history(puuid: str, count: int = 20) -> list[dict]:
    if DEMO_MODE or puuid == demo_data.SUMMONER["puuid"]:
        return demo_data.MATCH_HISTORY[:count]

    try:
        r = requests.get(
            f"{ROUTE}/lol/match/v5/matches/by-puuid/{puuid}/ids",
            params={"queue": 420, "count": count},   # 420 = ranked solo/duo
            headers=HEADERS, timeout=10
        )
        r.raise_for_status()
        match_ids = r.json()

        matches = []
        for mid in match_ids:
            r2 = requests.get(
                f"{ROUTE}/lol/match/v5/matches/{mid}",
                headers=HEADERS, timeout=10
            )
            if r2.status_code != 200:
                continue
            parsed = _parse_match(r2.json(), puuid)
            if parsed:
                matches.append(parsed)
        return matches

    except Exception as e:
        print(f"[riot_api] Match history error ({e}), falling back to demo data")
        return demo_data.MATCH_HISTORY[:count]


def get_champion_mastery(puuid: str, top: int = 8) -> list[dict]:
    if DEMO_MODE or puuid == demo_data.SUMMONER["puuid"]:
        return demo_data.MASTERY[:top]

    try:
        r = requests.get(
            f"{BASE}/lol/champion-mastery/v4/champion-masteries/by-puuid/{puuid}/top",
            params={"count": top},
            headers=HEADERS, timeout=10
        )
        r.raise_for_status()
        return [
            {
                "championId":    e["championId"],
                "championName":  e.get("championName", str(e["championId"])),
                "masteryPoints": e["championPoints"],
                "masteryLevel":  e["championLevel"],
            }
            for e in r.json()
        ]
    except Exception as e:
        print(f"[riot_api] Mastery error ({e}), falling back to demo data")
        return demo_data.MASTERY[:top]


# ── Private helpers ───────────────────────────────────────────────────────────

def _parse_match(raw: dict, puuid: str) -> dict | None:
    info = raw.get("info", {})
    me   = next((p for p in info.get("participants", []) if p["puuid"] == puuid), None)
    if not me:
        return None

    duration_m = info.get("gameDuration", 0) / 60
    cs = me.get("totalMinionsKilled", 0) + me.get("neutralMinionsKilled", 0)

    return {
        "champion":         me.get("championName", "Unknown"),
        "role":             _normalize_role(me.get("teamPosition", "")),
        "kills":            me.get("kills", 0),
        "deaths":           me.get("deaths", 0),
        "assists":          me.get("assists", 0),
        "kda":              f"{me['kills']}/{me['deaths']}/{me['assists']}",
        "cs_per_min":       round(cs / max(duration_m, 1), 1),
        "win":              me.get("win", False),
        "vision_score":     me.get("visionScore", 0),
        "damage_thousands": round(me.get("totalDamageDealtToChampions", 0) / 1000, 1),
        "gold_thousands":   round(me.get("goldEarned", 0) / 1000, 1),
        "duration_minutes": round(duration_m, 1),
        "patch":            ".".join(info.get("gameVersion", "?").split(".")[:2]),
        "vs_champion":      _find_lane_opponent(info, me),
        "items":            [_item_name(me.get(f"item{i}", 0)) for i in range(6) if me.get(f"item{i}", 0)],
        "first_blood":      me.get("firstBloodKill", False),
        "pentakill":        me.get("pentaKills", 0) > 0,
        "quadrakill":       me.get("quadraKills", 0) > 0,
        "early_lead":       (me.get("kills", 0) - me.get("deaths", 0)) > 0,
    }


def _normalize_role(pos: str) -> str:
    return {"BOTTOM": "ADC", "UTILITY": "SUP", "MIDDLE": "MID",
            "JUNGLE": "JGL", "TOP": "TOP"}.get(pos, pos or "UNK")


def _find_lane_opponent(info: dict, me: dict) -> str:
    my_team = me.get("teamId")
    my_pos  = me.get("teamPosition")
    for p in info.get("participants", []):
        if p.get("teamId") != my_team and p.get("teamPosition") == my_pos:
            return p.get("championName", "Unknown")
    return "Unknown"


def _item_name(item_id: int) -> str:
    return f"Item#{item_id}"
