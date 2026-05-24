/* ── LoL Analyzer — Frontend Logic ─────────────────────────────────────── */

let globalAnalysis = null;

// ── Utility helpers ───────────────────────────────────────────────────────────

function $(id) { return document.getElementById(id); }

function setLoading(btnTextId, spinnerId, loading) {
  const t = $(btnTextId), s = $(spinnerId);
  if (!t || !s) return;
  t.style.opacity = loading ? '0.5' : '1';
  s.classList.toggle('hidden', !loading);
}

function showEl(id)  { const e = $(id); if (e) e.classList.remove('hidden'); }
function hideEl(id)  { const e = $(id); if (e) e.classList.add('hidden'); }

function wrClass(wr) {
  return wr >= 55 ? 'wr-good' : wr < 45 ? 'wr-bad' : 'wr-ok';
}

function wrColor(wr) {
  return wr >= 55 ? 'var(--win)' : wr < 45 ? 'var(--loss)' : 'var(--warn)';
}

// Very simple markdown renderer (headers, bold, lists, hr, code)
function renderMarkdown(md) {
  return md
    .replace(/^### (.+)$/gm,  '<h3>$1</h3>')
    .replace(/^## (.+)$/gm,   '<h2>$1</h2>')
    .replace(/^# (.+)$/gm,    '<h1>$1</h1>')
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/`([^`]+)`/g,     '<code>$1</code>')
    .replace(/^---$/gm,        '<hr/>')
    .replace(/^\* (.+)$/gm,    '<li>$1</li>')
    .replace(/^- (.+)$/gm,     '<li>$1</li>')
    .replace(/^\d+\. (.+)$/gm, '<li>$1</li>')
    .replace(/(<li>.*<\/li>\n?)+/g, m => `<ul>${m}</ul>`)
    .replace(/\n{2,}/g, '</p><p>')
    .replace(/^(?!<[h|u|p|l|h])/gm, '')
    .replace(/\n/g, '<br/>');
}

// ── Tab switching ─────────────────────────────────────────────────────────────

function switchTab(tab) {
  document.querySelectorAll('.tab').forEach(t => {
    t.classList.toggle('active', t.dataset.tab === tab);
  });
  document.querySelectorAll('.tab-content').forEach(c => {
    c.classList.toggle('active', c.id === `tab-${tab}`);
  });
}

// ── Load player ───────────────────────────────────────────────────────────────

async function loadPlayer() {
  const name = $('inp-name')?.value.trim() || 'GalacticCarry';
  const tag  = $('inp-tag')?.value.trim()  || 'NA1';

  setLoading('btn-search-text', 'btn-search-spinner', true);

  try {
    const res  = await fetch(`/api/analyze?name=${encodeURIComponent(name)}&tag=${encodeURIComponent(tag)}`);
    const json = await res.json();
    if (!json.ok) throw new Error(json.error || 'Request failed');

    globalAnalysis = json.data;
    renderAll(json.data);
    showEl('main-content');
  } catch (err) {
    alert(`❌ Error: ${err.message}`);
  } finally {
    setLoading('btn-search-text', 'btn-search-spinner', false);
  }
}

// ── Render all sections ───────────────────────────────────────────────────────

function renderAll(data) {
  renderSummoner(data.summoner, data.summoner_stats);
  renderKPIs(data.summoner_stats);
  renderPlaystyle(data.playstyle);
  renderTrend(data.performance_trend, data.summoner_stats);
  renderStrengthsWeaknesses(data.strengths, data.weaknesses);
  renderChampionTable(data.summoner_stats.by_champion);
  renderMastery(data.mastery);
  renderRecs(data.champion_recs);
  renderMatchups(data.matchup_tips);
  renderHistory(data.match_history);
}

// ── Summoner card ─────────────────────────────────────────────────────────────

function renderSummoner(s, stats) {
  $('summoner-name').textContent = `${s.gameName}#${s.tagLine}`;
  $('summoner-rank').textContent  = s.rank || 'Unranked';
  $('summoner-lp').textContent    = `${s.lp} LP`;
  $('summoner-level').textContent = `Lv ${s.summonerLevel}`;
  $('summoner-region').textContent = s.region?.toUpperCase() || 'NA';
  $('summoner-wl').textContent    = `${stats.wins}W / ${stats.losses}L — ${stats.win_rate}% WR`;
}

// ── KPIs ──────────────────────────────────────────────────────────────────────

function renderKPIs(s) {
  $('kpi-winrate').textContent = `${s.win_rate}%`;
  $('kpi-kda').textContent     = s.avg_kda;
  $('kpi-cs').textContent      = s.avg_cs_pm;
  $('kpi-dmg').textContent     = s.avg_damage_k;
  $('kpi-vision').textContent  = s.avg_vision;
  $('kpi-games').textContent   = s.total_games;

  // Color win rate
  $('kpi-winrate').style.color = wrColor(s.win_rate);
}

// ── Playstyle ─────────────────────────────────────────────────────────────────

function renderPlaystyle(p) {
  $('playstyle-archetype').textContent = p.primary;
  $('playstyle-desc').textContent      = p.description;

  const axes = [
    { label: 'Aggression', key: 'aggression', color: '#E74C3C' },
    { label: 'Teamplay',   key: 'teamplay',   color: '#3498DB' },
    { label: 'Farming',    key: 'farming',    color: '#27AE60' },
    { label: 'Safety',     key: 'safety',     color: '#F39C12' },
  ];

  const wrap = $('radar-wrap');
  wrap.innerHTML = axes.map(a => {
    const pct = Math.round(p.axes[a.key] * 10);
    return `
      <div class="radar-row">
        <div class="radar-label"><span>${a.label}</span><span>${p.axes[a.key]}/10</span></div>
        <div class="radar-bar-bg">
          <div class="radar-bar-fill" style="width:${pct}%;background:${a.color};"></div>
        </div>
      </div>`;
  }).join('');
}

// ── Trend ─────────────────────────────────────────────────────────────────────

function renderTrend(trend, stats) {
  const icons = { improving: '📈 Improving', declining: '📉 Declining', stable: '➡️ Stable' };
  const colors = { improving: 'var(--win)', declining: 'var(--loss)', stable: 'var(--warn)' };

  $('trend-indicator').textContent = icons[trend.direction] || trend.direction;
  $('trend-indicator').style.color = colors[trend.direction] || 'var(--text)';
  $('trend-note').textContent      = trend.note;

  $('trend-stats').innerHTML = `
    <div class="trend-stat">
      <div class="trend-stat-val">${trend.recent_kda}</div>
      <div class="trend-stat-lbl">Recent KDA</div>
    </div>
    <div class="trend-stat">
      <div class="trend-stat-val">${trend.older_kda}</div>
      <div class="trend-stat-lbl">Older KDA</div>
    </div>
    <div class="trend-stat">
      <div class="trend-stat-val" style="color:${wrColor(trend.recent_wr)}">${trend.recent_wr}%</div>
      <div class="trend-stat-lbl">Recent WR</div>
    </div>
    <div class="trend-stat">
      <div class="trend-stat-val" style="color:${wrColor(trend.older_wr)}">${trend.older_wr}%</div>
      <div class="trend-stat-lbl">Older WR</div>
    </div>`;

  const streak = stats.recent_streak || 0;
  const streakEl = $('streak-display');
  if (streakEl) {
    if (streak > 0) {
      streakEl.textContent = `🔥 ${streak}-game win streak`;
      streakEl.style.color = 'var(--win)';
    } else if (streak < 0) {
      streakEl.textContent = `💀 ${Math.abs(streak)}-game loss streak`;
      streakEl.style.color = 'var(--loss)';
    } else {
      streakEl.textContent = '—';
    }
  }
}

// ── Strengths / Weaknesses ────────────────────────────────────────────────────

function renderStrengthsWeaknesses(strengths, weaknesses) {
  $('strengths-list').innerHTML  = strengths.map(s => `<li>✅ ${s}</li>`).join('');
  $('weaknesses-list').innerHTML = weaknesses.map(w => `<li>⚠️ ${w}</li>`).join('');
}

// ── Champion Table ────────────────────────────────────────────────────────────

function renderChampionTable(champs) {
  const rows = champs.map(c => `
    <tr>
      <td style="color:var(--gold);font-weight:700">${c.champion}</td>
      <td>${c.games}</td>
      <td><span class="wr-pill ${wrClass(c.win_rate)}">${c.win_rate}%</span></td>
      <td>${c.kda}</td>
      <td>${c.avg_kills}/${c.avg_deaths}/${c.avg_assists}</td>
      <td>${c.avg_cs_pm}</td>
      <td>${c.avg_dmg_k}k</td>
    </tr>`).join('');

  $('champ-table-wrap').innerHTML = `
    <table class="champ-table">
      <thead><tr>
        <th>Champion</th><th>G</th><th>WR</th><th>KDA</th>
        <th>K/D/A</th><th>CS/m</th><th>Dmg</th>
      </tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
}

// ── Mastery ───────────────────────────────────────────────────────────────────

function renderMastery(mastery) {
  $('mastery-list').innerHTML = mastery.map((m, i) => `
    <div class="mastery-item">
      <div class="mastery-rank">${i + 1}</div>
      <div class="mastery-name">${m.championName}</div>
      <div class="mastery-pts">${m.masteryPoints.toLocaleString()} pts</div>
      <div class="mastery-lvl">M${m.masteryLevel}</div>
    </div>`).join('');
}

// ── Champion Recommendations ──────────────────────────────────────────────────

function renderRecs(recs) {
  $('champ-recs').innerHTML = recs.map(r => `
    <div class="rec-card">
      ${r.already_play ? '<span class="already-badge">⭐ In your pool</span>' : ''}
      <div class="rec-card-name">${r.champion}</div>
      <div class="rec-card-type">${r.profile?.type || ''} · ${r.profile?.difficulty || ''} difficulty</div>
      <div class="rec-card-reason">${r.reason}</div>
      <div class="rec-card-matchups">
        ${r.good_vs?.length ? `<span>✅ Good vs: <span class="good-vs">${r.good_vs.join(', ')}</span></span>` : ''}
        ${r.bad_vs?.length  ? `<span>❌ Weak vs: <span class="bad-vs">${r.bad_vs.join(', ')}</span></span>`  : ''}
      </div>
    </div>`).join('');
}

// ── Matchups ──────────────────────────────────────────────────────────────────

function renderMatchups(tips) {
  $('matchup-grid').innerHTML = tips.map(t => {
    const cls = t.verdict === 'Favourable' ? 'verdict-fav' : t.verdict === 'Unfavourable' ? 'verdict-unfav' : 'verdict-even';
    return `
      <div class="matchup-card">
        <div class="matchup-opp">${t.opponent}</div>
        <div class="matchup-wr ${cls}">${t.win_rate}%</div>
        <div class="matchup-g">${t.games} games · ${t.verdict}</div>
      </div>`;
  }).join('');
}

// ── Match History ─────────────────────────────────────────────────────────────

function renderHistory(matches) {
  $('history-list').innerHTML = matches.map(m => {
    const resultCls = m.win ? 'win' : 'loss';
    const itemsHtml = m.items?.map(i => `<span class="item-chip">${i}</span>`).join('') || '';
    const badges = [
      m.first_blood ? '<span class="badge-fb">First Blood</span>' : '',
      m.quadrakill  ? '<span class="badge-quad">Quadrakill</span>' : '',
      m.pentakill   ? '<span class="badge-quad">PENTAKILL</span>'  : '',
    ].filter(Boolean).join('');

    return `
      <div class="match-item match-${resultCls}">
        <div class="match-result ${resultCls}">${m.win ? 'WIN' : 'LOSS'}</div>
        <div>
          <div class="match-champ">${m.champion}</div>
          <div class="match-role">${m.role}</div>
        </div>
        <div class="match-kda">${m.kda}</div>
        <div class="match-stats">
          <span>📊 ${m.cs_per_min} CS/m</span>
          <span>⚔️ ${m.damage_thousands}k dmg</span>
          <span>👁️ ${m.vision_score} vis</span>
          <span>⏱️ ${m.duration_minutes}m</span>
        </div>
        <div class="match-vs">vs ${m.vs_champion}</div>
        <div class="match-items">${itemsHtml}</div>
        ${badges}
      </div>`;
  }).join('');
}

// ── AI: Full Report ───────────────────────────────────────────────────────────

async function getAIReport() {
  if (!globalAnalysis) { alert('Load a player first!'); return; }

  setLoading('ai-btn-text', 'ai-btn-spinner', true);
  $('ai-report-output').classList.add('hidden');

  try {
    const res  = await fetch('/api/ai-report', {
      method:  'POST',
      headers: {'Content-Type': 'application/json'},
      body:    JSON.stringify({ analysis_data: globalAnalysis }),
    });
    const json = await res.json();
    if (!json.ok) throw new Error(json.error);

    $('ai-report-output').innerHTML = renderMarkdown(json.report);
    $('ai-report-output').classList.remove('hidden');
  } catch (err) {
    $('ai-report-output').textContent = `❌ ${err.message}`;
    $('ai-report-output').classList.remove('hidden');
  } finally {
    setLoading('ai-btn-text', 'ai-btn-spinner', false);
  }
}

// ── AI: Matchup Tip ───────────────────────────────────────────────────────────

async function getMatchupTip() {
  const my    = $('inp-mychamp')?.value.trim();
  const enemy = $('inp-enemychamp')?.value.trim();
  if (!my || !enemy) { alert('Enter both champion names.'); return; }

  const out = $('matchup-tip-result');
  out.textContent = '⚙️ Asking Claude…';
  out.classList.remove('hidden');

  try {
    const res  = await fetch('/api/matchup-tip', {
      method:  'POST',
      headers: {'Content-Type': 'application/json'},
      body:    JSON.stringify({ my_champion: my, enemy_champion: enemy }),
    });
    const json = await res.json();
    if (!json.ok) throw new Error(json.error);
    out.innerHTML = renderMarkdown(json.tip);
  } catch (err) {
    out.textContent = `❌ ${err.message}`;
  }
}

// ── AI: Champion Deep Dive ────────────────────────────────────────────────────

async function getChampionDive() {
  const champ = $('inp-dive-champ')?.value.trim();
  if (!champ) { alert('Enter a champion name.'); return; }

  // Find stats from current analysis
  const stats = globalAnalysis?.summoner_stats?.by_champion?.find(
    c => c.champion.toLowerCase() === champ.toLowerCase()
  ) || {};

  const out = $('dive-output');
  out.textContent = '⚙️ Analyzing champion…';
  out.classList.remove('hidden');

  try {
    const res  = await fetch('/api/champion-dive', {
      method:  'POST',
      headers: {'Content-Type': 'application/json'},
      body:    JSON.stringify({ champion: champ, stats }),
    });
    const json = await res.json();
    if (!json.ok) throw new Error(json.error);
    out.innerHTML = renderMarkdown(json.dive);
  } catch (err) {
    out.textContent = `❌ ${err.message}`;
  }
}
