/* ==========================================================================
   PRESIDENTE TRICOLOR v9.1 — Dia de Jogo ("Visão de Camarote")
   Controles 1x/4x/16x/Lances-Chave/Resultado Rápido, Momentum 0'–90' clicável,
   Pulso do Estádio, Notas ao Vivo, Resumo Executivo de Intervalo (45')
   e pausa automática para Replay 2D de cada gol.
   ========================================================================== */

(function (global) {
  "use strict";

  const CAMAROTE = {
    match: null,
    curMin: 0,
    maxMin: 90,
    playing: false,
    speed: "4x",          // "1x" | "4x" | "16x" | "key" | "fast"
    autoReplay: true,
    timer: null,
    shownReplays: new Set(),
    halftimeShown: false,
    onComplete: null,
    penaltyStep: 0,
  };

  function escHtml(s) {
    return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function clearCamaroteTimer() {
    if (CAMAROTE.timer) {
      clearTimeout(CAMAROTE.timer);
      CAMAROTE.timer = null;
    }
  }

  function getSpeedMs(spd, isKeyEvent) {
    if (spd === "1x") return 420;
    if (spd === "4x") return 130;
    if (spd === "16x") return 38;
    if (spd === "key") return isKeyEvent ? 900 : 18;
    return 0;
  }

  function getAppData() {
    return (typeof DATA !== "undefined" && DATA) ? DATA : global.DATA;
  }

  function currentPulseAtMinute(m, curHome, curAway) {
    const rep = CAMAROTE.match;
    if (!rep) return "Apoio";
    const phases = rep.crowd_pulse_by_phase || {};
    if (m >= 90 && phases["90"]) return phases["90"];
    const baseT = Number(getAppData()?.state?.metrics?.torcida ?? 58);
    const diff = rep.home ? (curHome - curAway) : (curAway - curHome);
    const eff = baseT + diff * 16;
    if (rep.home) {
      if (eff >= 76) return "Euforia";
      if (eff >= 58) return "Apoio";
      if (eff >= 44) return "Tensão";
      if (eff >= 30) return "Impaciência";
      return "Protesto";
    }
    return diff > 0 ? "Silêncio Local" : (diff < 0 ? "Pressão Rival" : "Tensão");
  }

  function pulseTone(lbl) {
    if (lbl === "Euforia" || lbl === "Silêncio Local") return "good";
    if (lbl === "Apoio") return "blue";
    if (lbl === "Tensão" || lbl === "Apoio Local") return "warn";
    return "bad";
  }

  function getLiveRatingsAtMinute(m) {
    const rep = CAMAROTE.match;
    if (!rep) return [];
    const snaps = rep.live_ratings_snapshots || {};
    const keys = [15, 30, 45, 60, 75, 90].filter(k => snaps[String(k)]);
    if (!keys.length) return rep.player_ratings || [];
    let chosenKey = keys[0];
    for (const k of keys) {
      if (m >= k) chosenKey = k;
    }
    if (m < 15) {
      return snaps[String(chosenKey)].map(r => ({ ...r, rating: 6.5 }));
    }
    return snaps[String(chosenKey)];
  }

  function renderMomentumSvgHtml(rep, visibleUpToMin, interactivePrefix = "cam") {
    const mom = Array.isArray(rep.momentum) && rep.momentum.length ? rep.momentum : new Array(90).fill(0);
    const hc = rep.home_colors?.primary || "#D91E2A";
    const ac = rep.away_colors?.primary || "#3B82F6";
    const bars = mom.map((val, idx) => {
      const min = idx + 1;
      const shown = min <= visibleUpToMin;
      const absV = shown ? Math.max(4, Math.min(100, Math.abs(val))) : 0;
      const hPct = Math.round((absV / 100) * 44);
      const isHome = val >= 0;
      const col = isHome ? hc : (ac === "#F8FAFC" || ac === "#FFFFFF" ? "#94A3B8" : ac);
      return `<div class="mom-col" title="${min}' (${isHome ? escHtml(rep.home_team) : escHtml(rep.away_team)})">
        <div class="mom-bar ${isHome ? "top" : "bot"}" style="height:${hPct}%;background:${shown ? col : "transparent"}"></div>
      </div>`;
    }).join("");

    // Ícones clicáveis de Gols, Expulsões e Polêmicas de Arbitragem
    const icons = (rep.events || []).filter(e =>
      e.min <= visibleUpToMin && (e.type === "gol" || e.type === "expulsao" || e.type === "erro_arbitragem")
    ).map(e => {
      const pct = Math.max(1.5, Math.min(98.5, ((e.min - 0.5) / 90) * 100));
      if (e.type === "gol" && e.replay_id) {
        const isHomeGoal = (e.team === "SPFC" && rep.home) || (e.team === "OPP" && !rep.home);
        return `<button type="button" class="mom-icon ${isHomeGoal ? "top" : "bot"} goal" style="left:${pct}%" title="${e.min}' — ${escHtml(e.text)} (Clique p/ Replay 2D)" onclick="openGoalReplayById('${e.replay_id}', ${rep.match_id || 0})">⚽</button>`;
      }
      if (e.type === "expulsao") {
        return `<span class="mom-icon bot red" style="left:${pct}%" title="${e.min}' — ${escHtml(e.text)}">🟥</span>`;
      }
      return `<span class="mom-icon top ref" style="left:${pct}%" title="${e.min}' — ${escHtml(e.text)}">⚖</span>`;
    }).join("");

    return `<div class="mom-chart-wrap" id="${interactivePrefix}-mom-wrap">
      <div class="mom-midline"></div>
      <div class="mom-bars">${bars}</div>
      <div class="mom-icons">${icons}</div>
      <div class="mom-axis"><span>0'</span><span>15'</span><span>30'</span><span>45' (HT)</span><span>60'</span><span>75'</span><span>90'+</span></div>
    </div>`;
  }

  function renderCamaroteBody() {
    const body = document.getElementById("matchday-modal-body");
    const rep = CAMAROTE.match;
    if (!body || !rep) return;

    const m = CAMAROTE.curMin;
    const isFT = m >= CAMAROTE.maxMin;
    const seenEvents = (rep.events || []).filter(e => e.min <= m);
    const goalsSoFar = seenEvents.filter(e => e.type === "gol");
    let curHome = 0, curAway = 0;
    for (const g of goalsSoFar) {
      const hScored = (g.team === "SPFC" && rep.home) || (g.team === "OPP" && !rep.home);
      if (hScored) curHome++; else curAway++;
    }
    const pulse = currentPulseAtMinute(m, curHome, curAway);
    const pTone = pulseTone(pulse);
    const ratings = getLiveRatingsAtMinute(m);
    const ref = rep.referee;
    const refErrShown = seenEvents.some(e => e.type === "erro_arbitragem");
    const clockTxt = isFT ? "FIM" : (m === 45 ? "45' HT" : `${m}'`);
    const htBrief = (m >= 45 && rep.halftime_brief) ? rep.halftime_brief : null;

    const homeCrest = typeof global.renderClubCrest === "function" ? global.renderClubCrest(rep.home_team, "md", false) : "";
    const awayCrest = typeof global.renderClubCrest === "function" ? global.renderClubCrest(rep.away_team, "md", false) : "";

    const feedHtml = seenEvents.slice().reverse().slice(0, 18).map(e => {
      const stTxt = e.stoppage > 0 ? `${e.min}'+${e.stoppage}` : `${e.min}'`;
      const replayBtn = (e.type === "gol" && e.replay_id)
        ? `<button class="fm-btn sm primary replay-inline-btn" onclick="openGoalReplayById('${e.replay_id}', ${rep.match_id || 0})">▶ Replay 2D</button>`
        : "";
      return `<div class="cam-feed-row ${e.type}">
        <b class="num cam-min">${stTxt}</b>
        <span class="cam-txt">${escHtml(e.text)}</span>
        ${replayBtn}
      </div>`;
    }).join("");

    const dispTeam = (t) => (typeof global.getClubDisplayName === "function" ? global.getClubDisplayName(t) : t);
    const replayMode = getAppData()?.state?.ui_prefs?.replay_mode || (CAMAROTE.autoReplay ? "all" : "off");
    const penHtml = (isFT && Array.isArray(rep.penalty_kicks) && rep.penalty_kicks.length)
      ? `<div class="fm-panel" style="margin-top:8px"><div class="fm-panel-hdr"><span class="fm-panel-title">Disputa de Pênaltis</span><div class="flex-row" style="gap:6px"><button class="fm-btn sm primary" onclick="openPenaltyShootoutModal(window.__LAST_CAM_MATCH__)">🎯 Ver Disputa 2D</button><span class="tag-pill warn">${rep.penalties_ha ? `${rep.penalties_ha[0]} × ${rep.penalties_ha[1]}` : ""}</span></div></div>
          <div class="fm-panel-body" style="display:flex;flex-wrap:wrap;gap:6px;font-size:11.5px">
            ${rep.penalty_kicks.map(pk => `<span class="tag-pill ${pk.scored ? "good" : "bad"}">${pk.round}ª ${pk.team === "SPFC" ? "Clube" : "Rival"}: ${escHtml(pk.kicker.split(" ").pop())} ${pk.scored ? "✓" : "✕"}</span>`).join("")}
          </div></div>`
      : "";
    global.__LAST_CAM_MATCH__ = rep;

    body.innerHTML = `
      <div class="cam-header">
        <div class="between" style="flex-wrap:wrap;gap:10px">
          <div class="muted" style="font-size:11.5px">${escHtml(rep.comp_name)} • Pressão do Jogo: <b>${Math.round((rep.match_pressure || 0.5) * 100)}%</b></div>
          <div class="flex-row" style="gap:8px;flex-wrap:wrap;align-items:center">
            <span class="tag-pill ${pTone}">Pulso do Estádio: ${escHtml(pulse)}</span>
            <label class="cam-auto-lbl" title="Preferência de Replay 2D">Replay:
              <select style="background:#1c171c;color:#fff;border:1px solid var(--border);border-radius:4px;padding:2px 6px;font-size:11px" onchange="setCamaroteReplayMode(this.value)">
                <option value="all" ${replayMode === "all" ? "selected" : ""}>Automático</option>
                <option value="big" ${replayMode === "big" ? "selected" : ""}>Jogos Grandes</option>
                <option value="off" ${replayMode === "off" ? "selected" : ""}>Pular Direto</option>
              </select>
            </label>
            <button type="button" class="icon-close" title="Fechar Visão de Camarote" onclick="finishCamarote(false)">✕</button>
          </div>
        </div>
        <div class="cam-scoreboard">
          <div class="cam-team right"><span>${escHtml(dispTeam(rep.home_team))}</span>${homeCrest}</div>
          <div class="cam-score-center">
            <div class="cam-score num">${curHome} × ${curAway}</div>
            <div class="cam-clock ${isFT ? "ft" : ""}">${clockTxt}</div>
          </div>
          <div class="cam-team left">${awayCrest}<span>${escHtml(dispTeam(rep.away_team))}</span></div>
        </div>
        <div class="cam-controls between" style="flex-wrap:wrap;gap:8px">
          <div class="flex-row" style="gap:5px;flex-wrap:wrap">
            ${!isFT ? `<button class="fm-btn sm primary" onclick="toggleCamarotePlay()">${CAMAROTE.playing ? "⏸ Pausar" : "▶ Retomar"}</button>` : ""}
            ${[["1x", "1x"], ["4x", "4x"], ["16x", "16x"], ["key", "Lances-Chave"], ["fast", "Resultado Rápido"]].map(([id, lbl]) =>
              `<button class="fm-btn sm ${CAMAROTE.speed === id ? "active" : ""}" onclick="setCamaroteSpeed('${id}')">${lbl}</button>`
            ).join("")}
          </div>
          <div class="flex-row" style="gap:6px">
            ${isFT ? `<button class="fm-btn sm" onclick="finishCamarote(true)">Abrir Relatório Completo</button><button class="fm-btn primary sm" onclick="finishCamarote(false)">Voltar ao Gabinete →</button>`
                   : `<button class="fm-btn sm" onclick="setCamaroteSpeed('fast')">Pular p/ Fim</button>`}
          </div>
        </div>
      </div>

      ${htBrief ? `<div class="cam-ht-card">
        <div class="cam-ht-sender">📋 Resumo de Intervalo (45') — ${escHtml(htBrief.sender)}</div>
        <div>${escHtml(htBrief.line1)}</div>
        <div class="muted" style="margin-top:2px">${escHtml(htBrief.line2)}</div>
      </div>` : ""}

      <div class="fm-panel" style="margin-top:8px">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Momentum Territorial (0'–90')</span>
          <span class="muted" style="font-size:11px">Acima: ${escHtml(rep.home_team)} • Abaixo: ${escHtml(rep.away_team)} • Clique no ⚽ p/ Replay 2D</span>
        </div>
        <div class="fm-panel-body" style="padding:8px 12px">
          ${renderMomentumSvgHtml(rep, m, "cam")}
        </div>
      </div>

      <div class="cam-main-grid">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Lances ao Vivo (${seenEvents.length})</span><span class="muted" style="font-size:11px">${rep.formation} • ${escHtml(rep.style)}</span></div>
          <div class="fm-panel-body tight thin-scroll cam-feed-scroll">
            ${feedHtml || `<div style="padding:12px" class="muted">Apito inicial no estádio! Aguardando os primeiros lances...</div>`}
          </div>
        </div>

        <div style="display:flex;flex-direction:column;gap:8px">
          <div class="fm-panel">
            <div class="fm-panel-hdr"><span class="fm-panel-title">Notas ao Vivo — Titulares</span><span class="muted" style="font-size:11px">&lt;5.8 alerta • &gt;7.8 destaque</span></div>
            <div class="fm-panel-body tight thin-scroll" style="max-height:330px;overflow-y:auto">
              <table class="fm-table cam-ratings-table">
                <tbody>
                  ${ratings.map(r => {
                    const cls = r.rating < 5.8 ? "low" : (r.rating > 7.8 ? "elite" : (r.rating >= 7.0 ? "good" : "avg"));
                    const ev = [];
                    if (r.goals) ev.push(`⚽${r.goals > 1 ? "×" + r.goals : ""}`);
                    if (r.assists) ev.push(`🅰`);
                    if (r.card === "A") ev.push("🟨");
                    if (r.card === "V") ev.push("🟥");
                    return `<tr>
                      <td style="width:40px"><span class="tag-pill">${escHtml(r.pos)}</span></td>
                      <td><b>${escHtml(r.name)}</b> <span class="muted" style="font-size:10.5px">${ev.join(" ")}</span></td>
                      <td class="num" style="width:48px"><span class="mr-rating-pill ${cls}">${Number(r.rating).toFixed(1)}</span></td>
                    </tr>`;
                  }).join("")}
                </tbody>
              </table>
            </div>
          </div>
          ${ref ? `<div class="fm-panel">
            <div class="fm-panel-body" style="padding:8px 10px;font-size:11.5px">
              <div class="between"><b>Árbitro: ${escHtml(ref.name)}</b><span class="tag-pill ${refErrShown ? "bad" : "blue"}">${isFT ? `Nota ${Number(ref.rating).toFixed(1)}` : (refErrShown ? "Polêmica!" : "Em campo")}</span></div>
              <div class="muted" style="margin-top:2px">${escHtml(ref.federation || "CBF")} • ${escHtml(ref.country || "Brasil")} • Perfil ${escHtml(ref.profile)}</div>
            </div>
          </div>` : ""}
        </div>
      </div>
      ${penHtml}
    `;
  }

  function stepCamarote() {
    clearCamaroteTimer();
    const rep = CAMAROTE.match;
    if (!rep || !CAMAROTE.playing) return;

    if (CAMAROTE.curMin > 0 && CAMAROTE.autoReplay && CAMAROTE.speed !== "fast") {
      const pendingGoal = (rep.events || []).find(
        e => e.min === CAMAROTE.curMin && e.type === "gol" && e.replay_id && !CAMAROTE.shownReplays.has(e.replay_id)
      );
      if (pendingGoal) {
        CAMAROTE.shownReplays.add(pendingGoal.replay_id);
        const seedObj = (rep.goals_replays || []).find(g => g.id === pendingGoal.replay_id);
        if (seedObj && typeof global.openGoalReplayModal === "function") {
          CAMAROTE.playing = false;
          global.openGoalReplayModal(seedObj, () => {
            CAMAROTE.playing = true;
            renderCamaroteBody();
            CAMAROTE.timer = setTimeout(stepCamarote, 280);
          });
          return;
        }
      }
    }

    if (CAMAROTE.curMin >= CAMAROTE.maxMin) {
      CAMAROTE.playing = false;
      renderCamaroteBody();
      const rm = getAppData()?.state?.ui_prefs?.replay_mode || "all";
      if (rm !== "off" && Array.isArray(rep.penalty_kicks) && rep.penalty_kicks.length && !CAMAROTE.shownReplays.has("__pen__") && typeof global.openPenaltyShootoutModal === "function") {
        CAMAROTE.shownReplays.add("__pen__");
        global.openPenaltyShootoutModal(rep, () => renderCamaroteBody());
      }
      return;
    }

    CAMAROTE.curMin += 1;
    const m = CAMAROTE.curMin;
    const minEvents = (rep.events || []).filter(e => e.min === m);
    const hasGoal = minEvents.find(e => e.type === "gol" && e.replay_id && !CAMAROTE.shownReplays.has(e.replay_id));
    const isKey = minEvents.some(e => e.type === "gol" || e.type === "expulsao" || e.type === "erro_arbitragem" || e.type === "ajuste_tatico");

    renderCamaroteBody();

    // Auto-pausa para Replay 2D de cada gol
    if (hasGoal && CAMAROTE.autoReplay && CAMAROTE.speed !== "fast") {
      CAMAROTE.shownReplays.add(hasGoal.replay_id);
      const seedObj = (rep.goals_replays || []).find(g => g.id === hasGoal.replay_id);
      if (seedObj && typeof global.openGoalReplayModal === "function") {
        CAMAROTE.playing = false;
        global.openGoalReplayModal(seedObj, () => {
          CAMAROTE.playing = true;
          renderCamaroteBody();
          CAMAROTE.timer = setTimeout(stepCamarote, 280);
        });
        return;
      }
    }

    // Pausa executiva breve no intervalo (45') em velocidades normais
    if (m === 45 && !CAMAROTE.halftimeShown && (CAMAROTE.speed === "1x" || CAMAROTE.speed === "4x")) {
      CAMAROTE.halftimeShown = true;
      CAMAROTE.timer = setTimeout(stepCamarote, 1300);
      return;
    }

    const delay = getSpeedMs(CAMAROTE.speed, isKey);
    CAMAROTE.timer = setTimeout(stepCamarote, delay);
  }

  function pauseCamaroteForReplay() {
    const modal = document.getElementById("modal-matchday");
    if (!modal || !modal.classList.contains("show") || !CAMAROTE.playing) return null;
    clearCamaroteTimer();
    CAMAROTE.playing = false;
    renderCamaroteBody();
    return () => {
      if (!modal.classList.contains("show") || CAMAROTE.curMin >= CAMAROTE.maxMin) return;
      CAMAROTE.playing = true;
      renderCamaroteBody();
      CAMAROTE.timer = setTimeout(stepCamarote, 220);
    };
  }

  function openMatchdayLive(liveMatch, onCompleteCallback = null) {
    if (!liveMatch) return;
    clearCamaroteTimer();
    CAMAROTE.match = liveMatch;
    CAMAROTE.curMin = 0;
    CAMAROTE.maxMin = 90;
    CAMAROTE.shownReplays = new Set();
    CAMAROTE.halftimeShown = false;
    CAMAROTE.onComplete = typeof onCompleteCallback === "function" ? onCompleteCallback : null;

    const prefs = getAppData()?.state?.ui_prefs || {};
    CAMAROTE.speed = prefs.matchday_speed || "4x";
    if (CAMAROTE.speed === "fast") CAMAROTE.speed = "4x"; // ao abrir explicitamente usa 4x
    CAMAROTE.autoReplay = prefs.auto_goal_replay !== false;
    CAMAROTE.playing = true;

    const modal = document.getElementById("modal-matchday");
    if (!modal) return;
    modal.classList.add("show");
    renderCamaroteBody();
    CAMAROTE.timer = setTimeout(stepCamarote, 260);
  }

  function toggleCamarotePlay() {
    CAMAROTE.playing = !CAMAROTE.playing;
    renderCamaroteBody();
    if (CAMAROTE.playing) CAMAROTE.timer = setTimeout(stepCamarote, 100);
    else clearCamaroteTimer();
  }

  function setCamaroteSpeed(spd) {
    CAMAROTE.speed = spd;
    if (spd === "fast") {
      clearCamaroteTimer();
      CAMAROTE.curMin = CAMAROTE.maxMin;
      CAMAROTE.playing = false;
      renderCamaroteBody();
      return;
    }
    if (!CAMAROTE.playing && CAMAROTE.curMin < CAMAROTE.maxMin) {
      CAMAROTE.playing = true;
    }
    renderCamaroteBody();
    if (CAMAROTE.playing) {
      clearCamaroteTimer();
      CAMAROTE.timer = setTimeout(stepCamarote, 40);
    }
  }

  function toggleCamaroteAutoReplay(checked) {
    CAMAROTE.autoReplay = Boolean(checked);
    if (getAppData()?.state?.ui_prefs) {
      getAppData().state.ui_prefs.auto_goal_replay = CAMAROTE.autoReplay;
    }
    if (typeof global.api === "function") {
      global.api("/api/action", { kind: "update_matchday_prefs", auto_goal_replay: CAMAROTE.autoReplay }).catch(() => {});
    }
  }

  function finishCamarote(openReportAfter = false) {
    clearCamaroteTimer();
    const rep = CAMAROTE.match;
    const cb = CAMAROTE.onComplete;
    CAMAROTE.onComplete = null;
    const modal = document.getElementById("modal-matchday");
    if (modal) modal.classList.remove("show");
    if (cb) cb();
    if (openReportAfter && rep && rep.match_id && typeof global.openMatchReportModal === "function") {
      global.openMatchReportModal(rep.match_id);
    }
  }

  global.openMatchdayLive = openMatchdayLive;
  global.pauseCamaroteForReplay = pauseCamaroteForReplay;
  global.toggleCamarotePlay = toggleCamarotePlay;
  global.setCamaroteSpeed = setCamaroteSpeed;
  global.toggleCamaroteAutoReplay = toggleCamaroteAutoReplay;
  global.finishCamarote = finishCamarote;
  global.renderMomentumSvgHtml = renderMomentumSvgHtml;
  global.setCamaroteReplayMode = function (mode) {
    const m = ["all", "big", "off"].includes(mode) ? mode : "all";
    CAMAROTE.autoReplay = m !== "off";
    const d = getAppData();
    if (d?.state) {
      d.state.ui_prefs = d.state.ui_prefs || {};
      d.state.ui_prefs.replay_mode = m;
      d.state.ui_prefs.auto_goal_replay = m !== "off";
    }
    if (typeof global.api === "function") {
      global.api("/api/action", { kind: "update_matchday_prefs", replay_mode: m, auto_goal_replay: m !== "off" }).catch(() => {});
    }
  };
})(typeof window !== "undefined" ? window : globalThis);
