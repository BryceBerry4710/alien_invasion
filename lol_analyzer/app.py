"""
Flask backend for the LoL Game Analyzer.
"""
from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from config import DEMO_MODE, ANTHROPIC_API_KEY
import riot_api
import analyzer
import claude_insights

app = Flask(__name__)
CORS(app)

# ── Health ─────────────────────────────────────────────────────────────────────

@app.route("/api/health")
def health():
    return jsonify({
        "status": "ok",
        "demo_mode": DEMO_MODE,
        "claude_configured": bool(ANTHROPIC_API_KEY),
    })


# ── Summoner lookup ───────────────────────────────────────────────────────────

@app.route("/api/summoner")
def summoner():
    name = request.args.get("name", "GalacticCarry")
    tag  = request.args.get("tag",  "NA1")
    try:
        data = riot_api.get_summoner(name, tag)
        return jsonify({"ok": True, "data": data})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# ── Full analysis ─────────────────────────────────────────────────────────────

@app.route("/api/analyze")
def analyze_route():
    name = request.args.get("name", "GalacticCarry")
    tag  = request.args.get("tag",  "NA1")
    try:
        summoner_data = riot_api.get_summoner(name, tag)
        puuid         = summoner_data["puuid"]
        matches       = riot_api.get_match_history(puuid, 20)
        mastery       = riot_api.get_champion_mastery(puuid, 8)
        analysis      = analyzer.analyze(matches, mastery)
        analysis["summoner"] = summoner_data
        return jsonify({"ok": True, "data": analysis})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# ── Claude AI report ──────────────────────────────────────────────────────────

@app.route("/api/ai-report", methods=["POST"])
def ai_report():
    if not ANTHROPIC_API_KEY:
        return jsonify({
            "ok": False,
            "error": "ANTHROPIC_API_KEY not configured. Add it to your .env file."
        }), 400

    body = request.get_json(force=True)
    analysis_data = body.get("analysis_data")
    if not analysis_data:
        return jsonify({"ok": False, "error": "Missing analysis_data"}), 400

    try:
        report = claude_insights.generate_full_analysis(analysis_data)
        return jsonify({"ok": True, "report": report})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# ── Matchup tip ────────────────────────────────────────────────────────────────

@app.route("/api/matchup-tip", methods=["POST"])
def matchup_tip():
    if not ANTHROPIC_API_KEY:
        return jsonify({"ok": False, "error": "ANTHROPIC_API_KEY not configured."}), 400

    body    = request.get_json(force=True)
    my_champ = body.get("my_champion", "Jinx")
    enemy    = body.get("enemy_champion", "Draven")
    try:
        tip = claude_insights.generate_matchup_tip(my_champ, enemy)
        return jsonify({"ok": True, "tip": tip})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# ── Champion deep dive ─────────────────────────────────────────────────────────

@app.route("/api/champion-dive", methods=["POST"])
def champion_dive():
    if not ANTHROPIC_API_KEY:
        return jsonify({"ok": False, "error": "ANTHROPIC_API_KEY not configured."}), 400

    body    = request.get_json(force=True)
    champ   = body.get("champion")
    stats   = body.get("stats", {})
    if not champ:
        return jsonify({"ok": False, "error": "Missing champion"}), 400
    try:
        result = claude_insights.generate_champion_deep_dive(champ, stats)
        return jsonify({"ok": True, "dive": result})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500


# ── Frontend ──────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return render_template("index.html", demo_mode=DEMO_MODE,
                           claude_configured=bool(ANTHROPIC_API_KEY))


if __name__ == "__main__":
    app.run(debug=True, port=5000)
