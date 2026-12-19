/* ==========================================================================
   PRESIDENTE TRICOLOR v9.1 — Renderizador HTML5 Canvas 2D (60 FPS Limpo)
   Regra Absoluta: ZERO balões, caixas de texto ou tags psicológicas no campo.
   Toggle discreto "Nomes" exibe SOMENTE o nome curto sob o portador da bola.
   ========================================================================== */

(function (global) {
  "use strict";

  const REPLAY_PLAYER = {
    sim: null,
    seed: null,
    rafId: null,
    playing: false,
    speed: 1.0,
    camMode: "zoom",     // "zoom" | "full"
    showCarrierName: false,
    curTime: 0,
    lastTs: 0,
    camX: 82,
    camY: 34,
    camW: 56,
    onClose: null,
  };

  function escHtml(s) {
    return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function findReplaySeedById(replayId, matchId) {
    const d = (typeof DATA !== "undefined" && DATA) ? DATA : global.DATA;
    if (!d) return null;
    const fb = d.state?.football || {};
    if (matchId) {
      const rep = (fb.match_reports || []).find(m => Number(m.match_id) === Number(matchId));
      if (rep) {
        const hit = (rep.goals_replays || []).find(g => g.id === replayId);
        if (hit) return hit;
      }
    }
    if (fb.last_match) {
      const hit = (fb.last_match.goals_replays || []).find(g => g.id === replayId);
      if (hit) return hit;
    }
    for (const r of (fb.match_reports || [])) {
      const hit = (r.goals_replays || []).find(g => g.id === replayId);
      if (hit) return hit;
    }
    const sea = (d.computed?.season_goal_replays || fb.season_goal_replays || []);
    return sea.find(g => g.id === replayId) || null;
  }

  function drawPitch(ctx, wx, wy, scale) {
    const P = global.PITCH_CONSTANTS_V91;
    const W = P.PITCH_W;
    const H = P.PITCH_H;
    const GMIN = P.GOAL_Y_MIN;
    const GMAX = P.GOAL_Y_MAX;

    // Área externa do gramado
    ctx.fillStyle = "#0a2114";
    ctx.fillRect(wx(-6), wy(-6), (W + 14) * scale, (H + 12) * scale);

    // Faixas alternadas de corte do gramado (limpas e suaves)
    const stripes = 14;
    const sw = W / stripes;
    for (let i = 0; i < stripes; i++) {
      ctx.fillStyle = i % 2 === 0 ? "#124227" : "#154c2e";
      ctx.fillRect(wx(i * sw), wy(0), sw * scale + 0.6, H * scale);
    }

    // Marcações regulamentares brancas sutis
    ctx.strokeStyle = "rgba(241, 245, 249, 0.72)";
    ctx.lineWidth = Math.max(1.1, 0.14 * scale);

    // Linhas externas
    ctx.strokeRect(wx(0), wy(0), W * scale, H * scale);
    // Linha de meio-campo
    ctx.beginPath();
    ctx.moveTo(wx(W / 2), wy(0));
    ctx.lineTo(wx(W / 2), wy(H));
    ctx.stroke();

    // Círculo central
    ctx.beginPath();
    ctx.arc(wx(W / 2), wy(H / 2), 9.15 * scale, 0, Math.PI * 2);
    ctx.stroke();
    ctx.fillStyle = "rgba(241, 245, 249, 0.85)";
    ctx.beginPath();
    ctx.arc(wx(W / 2), wy(H / 2), Math.max(2, 0.25 * scale), 0, Math.PI * 2);
    ctx.fill();

    // Grandes áreas (16.5m x 40.32m)
    const paTop = H / 2 - 20.16;
    const saTop = H / 2 - 9.16;
    // Esquerda
    ctx.strokeRect(wx(0), wy(paTop), 16.5 * scale, 40.32 * scale);
    ctx.strokeRect(wx(0), wy(saTop), 5.5 * scale, 18.32 * scale);
    ctx.beginPath();
    ctx.arc(wx(11), wy(H / 2), 9.15 * scale, -0.65, 0.65);
    ctx.stroke();
    // Direita (gol do lance)
    ctx.strokeRect(wx(W - 16.5), wy(paTop), 16.5 * scale, 40.32 * scale);
    ctx.strokeRect(wx(W - 5.5), wy(saTop), 5.5 * scale, 18.32 * scale);
    ctx.beginPath();
    ctx.arc(wx(W - 11), wy(H / 2), 9.15 * scale, Math.PI - 0.65, Math.PI + 0.65);
    ctx.stroke();

    // Marcas do pênalti
    ctx.beginPath();
    ctx.arc(wx(11), wy(H / 2), Math.max(2, 0.22 * scale), 0, Math.PI * 2);
    ctx.arc(wx(W - 11), wy(H / 2), Math.max(2, 0.22 * scale), 0, Math.PI * 2);
    ctx.fill();

    // Arcos de escanteio
    const cr = 1.0 * scale;
    ctx.beginPath(); ctx.arc(wx(0), wy(0), cr, 0, Math.PI / 2); ctx.stroke();
    ctx.beginPath(); ctx.arc(wx(0), wy(H), cr, -Math.PI / 2, 0); ctx.stroke();
    ctx.beginPath(); ctx.arc(wx(W), wy(0), cr, Math.PI / 2, Math.PI); ctx.stroke();
    ctx.beginPath(); ctx.arc(wx(W), wy(H), cr, Math.PI, Math.PI * 1.5); ctx.stroke();

    // Trave esquerda estática discreta
    ctx.strokeStyle = "rgba(226, 232, 240, 0.55)";
    ctx.lineWidth = Math.max(1.2, 0.14 * scale);
    ctx.strokeRect(wx(-1.8), wy(GMIN), 1.8 * scale, (GMAX - GMIN) * scale);
  }

  function drawGoalAndElasticNet(ctx, wx, wy, scale, netNodes, postPulse) {
    const P = global.PITCH_CONSTANTS_V91;
    const W = P.PITCH_W;
    const GMIN = P.GOAL_Y_MIN;
    const GMAX = P.GOAL_Y_MAX;
    const D = P.GOAL_DEPTH;

    const nodes = (Array.isArray(netNodes) && netNodes.length >= 2) ? netNodes : new Array(9).fill(0);
    const n = nodes.length;

    // Fundo sombreado da baliza
    ctx.fillStyle = "rgba(2, 6, 23, 0.42)";
    ctx.beginPath();
    ctx.moveTo(wx(W), wy(GMIN));
    for (let i = 0; i < n; i++) {
      const y = GMIN + ((GMAX - GMIN) * i) / (n - 1);
      ctx.lineTo(wx(W + D + nodes[i] * 0.72), wy(y));
    }
    ctx.lineTo(wx(W), wy(GMAX));
    ctx.closePath();
    ctx.fill();

    // Malha elástica horizontal e vertical
    ctx.strokeStyle = "rgba(226, 232, 240, 0.42)";
    ctx.lineWidth = Math.max(0.7, 0.05 * scale);
    for (let row = 0; row < 4; row++) {
      const frac = row / 3;
      ctx.beginPath();
      for (let i = 0; i < n; i++) {
        const y = GMIN + ((GMAX - GMIN) * i) / (n - 1);
        const x = W + frac * (D + nodes[i] * 0.72);
        if (i === 0) ctx.moveTo(wx(x), wy(y));
        else ctx.lineTo(wx(x), wy(y));
      }
      ctx.stroke();
    }
    for (let i = 0; i < n; i++) {
      const y = GMIN + ((GMAX - GMIN) * i) / (n - 1);
      ctx.beginPath();
      ctx.moveTo(wx(W), wy(y));
      ctx.lineTo(wx(W + D + nodes[i] * 0.72), wy(y));
      ctx.stroke();
    }

    // Estrutura rígida das traves (profundidade 3D sutil)
    ctx.strokeStyle = "#F8FAFC";
    ctx.lineWidth = Math.max(2.0, 0.22 * scale);
    ctx.beginPath();
    ctx.moveTo(wx(W), wy(GMIN));
    ctx.lineTo(wx(W + D + (nodes[0] || 0) * 0.2), wy(GMIN));
    ctx.moveTo(wx(W), wy(GMAX));
    ctx.lineTo(wx(W + D + (nodes[n - 1] || 0) * 0.2), wy(GMAX));
    ctx.stroke();

    // Postes frontais
    const postR = Math.max(2.6, 0.24 * scale);
    ctx.fillStyle = "#FFFFFF";
    ctx.beginPath();
    ctx.arc(wx(W), wy(GMIN), postR, 0, Math.PI * 2);
    ctx.arc(wx(W), wy(GMAX), postR, 0, Math.PI * 2);
    ctx.fill();

    // Onda discreta no ferro quando a bola toca a trave (sem texto flutuante!)
    if (postPulse > 0.02) {
      const rRing = (0.45 + (1 - postPulse) * 2.2) * scale;
      ctx.strokeStyle = `rgba(253, 224, 71, ${postPulse * 0.85})`;
      ctx.lineWidth = Math.max(1.5, 0.14 * scale);
      ctx.beginPath();
      ctx.arc(wx(W), wy(GMIN), rRing, 0, Math.PI * 2);
      ctx.arc(wx(W), wy(GMAX), rRing, 0, Math.PI * 2);
      ctx.stroke();
    }
  }

  function renderReplayFrame() {
    const canvas = document.getElementById("goal-replay-canvas");
    const sim = REPLAY_PLAYER.sim;
    if (!canvas || !sim || !sim.frames.length) return;

    const wrap = canvas.parentElement;
    const dpr = Math.min(2, window.devicePixelRatio || 1);
    const cssW = Math.max(320, wrap.clientWidth || 800);
    const cssH = Math.max(200, wrap.clientHeight || 500);
    if (canvas.width !== Math.round(cssW * dpr) || canvas.height !== Math.round(cssH * dpr)) {
      canvas.width = Math.round(cssW * dpr);
      canvas.height = Math.round(cssH * dpr);
    }

    const ctx = canvas.getContext("2d");
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const frameIdx = clamp(Math.floor(REPLAY_PLAYER.curTime * sim.fps), 0, sim.frames.length - 1);
    const fr = sim.frames[frameIdx];
    const P = global.PITCH_CONSTANTS_V91;

    // Câmera suave (Zoom Dinâmico vs Campo Inteiro)
    const aspect = cssW / cssH;
    let targetCamX = P.PITCH_W / 2;
    let targetCamY = P.PITCH_H / 2;
    let targetCamW = P.PITCH_W + 7.5;

    if (REPLAY_PLAYER.camMode === "zoom") {
      targetCamW = 68;
      targetCamX = clamp(fr.bx + 7.5, targetCamW * 0.5 - 2.0, P.PITCH_W + 4.5 - targetCamW * 0.5);
      const viewH = targetCamW / aspect;
      const minCy = viewH * 0.5 - 3.5;
      const maxCy = P.PITCH_H + 3.5 - viewH * 0.5;
      targetCamY = minCy > maxCy ? P.PITCH_H / 2 : clamp(fr.by * 0.68 + P.GOAL_CENTER_Y * 0.32, minCy, maxCy);
    }

    REPLAY_PLAYER.camX += (targetCamX - REPLAY_PLAYER.camX) * 0.14;
    REPLAY_PLAYER.camY += (targetCamY - REPLAY_PLAYER.camY) * 0.14;
    REPLAY_PLAYER.camW += (targetCamW - REPLAY_PLAYER.camW) * 0.14;

    const scale = cssW / REPLAY_PLAYER.camW;
    const viewH = cssH / scale;
    const leftX = REPLAY_PLAYER.camX - REPLAY_PLAYER.camW / 2;
    const topY = REPLAY_PLAYER.camY - viewH / 2;

    const wx = x => (x - leftX) * scale;
    const wy = y => (y - topY) * scale;

    ctx.clearRect(0, 0, cssW, cssH);
    ctx.fillStyle = "#081910";
    ctx.fillRect(0, 0, cssW, cssH);

    drawPitch(ctx, wx, wy, scale);
    drawGoalAndElasticNet(ctx, wx, wy, scale, fr.net, fr.postPulse);

    // Jogadores 11x11 (SOMENTE bolinha limpa + borda secundária + orientação corporal + número)
    const roster = sim.meta.roster || [];
    const pRadius = clamp(0.92 * scale, 7.5, 16.5);
    const carrierIdx = fr.carrier;

    for (let i = 0; i < 22; i++) {
      const info = roster[i];
      if (!info) continue;
      const [px, py, heading] = fr.p[i];
      const sx = wx(px);
      const sy = wy(py);

      // Sombra de contato sutil
      ctx.fillStyle = "rgba(0, 0, 0, 0.32)";
      ctx.beginPath();
      ctx.ellipse(sx + 1.2, sy + pRadius * 0.25, pRadius * 0.95, pRadius * 0.72, 0, 0, Math.PI * 2);
      ctx.fill();

      // Indicador discreto de orientação corporal (pequeno arco/seta frontal)
      const dirX = Math.cos(heading);
      const dirY = Math.sin(heading);
      const tipDist = pRadius + Math.max(2.6, 0.22 * scale);
      ctx.fillStyle = info.colors.secondary || "#FFFFFF";
      ctx.beginPath();
      ctx.moveTo(sx + dirX * tipDist, sy + dirY * tipDist);
      ctx.lineTo(sx + Math.cos(heading + 0.55) * (pRadius - 0.5), sy + Math.sin(heading + 0.55) * (pRadius - 0.5));
      ctx.lineTo(sx + Math.cos(heading - 0.55) * (pRadius - 0.5), sy + Math.sin(heading - 0.55) * (pRadius - 0.5));
      ctx.closePath();
      ctx.fill();

      // Corpo da bolinha
      ctx.fillStyle = info.colors.primary || "#D91E2A";
      ctx.beginPath();
      ctx.arc(sx, sy, pRadius, 0, Math.PI * 2);
      ctx.fill();

      ctx.strokeStyle = info.colors.secondary || "#FFFFFF";
      ctx.lineWidth = Math.max(1.5, pRadius * 0.17);
      ctx.stroke();

      // Número da camisa centralizado
      ctx.fillStyle = info.colors.text || "#FFFFFF";
      ctx.font = `700 ${Math.round(clamp(pRadius * 0.95, 8.5, 13.5))}px Inter, system-ui, sans-serif`;
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(String(info.num), sx, sy + 0.5);
    }

    // Bola 3D projetada no 2D (sombra deslocada + escala por altura z)
    const bz = Math.max(0, fr.bz || 0);
    const bShadowX = wx(fr.bx + bz * 0.36);
    const bShadowY = wy(fr.by + bz * 0.42);
    const bBaseR = clamp(0.42 * scale, 3.8, 7.2);
    ctx.fillStyle = `rgba(0, 0, 0, ${clamp(0.45 - bz * 0.06, 0.15, 0.45)})`;
    ctx.beginPath();
    ctx.ellipse(bShadowX, bShadowY, bBaseR * (1.05 + bz * 0.08), bBaseR * 0.72, 0, 0, Math.PI * 2);
    ctx.fill();

    const bx = wx(fr.bx);
    const by = wy(fr.by - bz * 0.28);
    const br = bBaseR * (1.0 + bz * 0.14);
    ctx.fillStyle = "#FFFFFF";
    ctx.beginPath();
    ctx.arc(bx, by, br, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = "#0F172A";
    ctx.lineWidth = Math.max(0.9, br * 0.24);
    ctx.stroke();
    ctx.fillStyle = "#0F172A";
    ctx.beginPath();
    ctx.arc(bx - br * 0.22, by - br * 0.18, br * 0.28, 0, Math.PI * 2);
    ctx.fill();

    // Opcional (via toggle discreto no rodapé): SOMENTE o nome curto sob o portador da bola
    if (REPLAY_PLAYER.showCarrierName && carrierIdx >= 0 && carrierIdx < 22 && roster[carrierIdx]) {
      const cInfo = roster[carrierIdx];
      const [cx, cy] = fr.p[carrierIdx];
      const label = cInfo.name;
      ctx.font = "600 11px Inter, system-ui, sans-serif";
      const tw = ctx.measureText(label).width;
      const lx = wx(cx);
      const ly = wy(cy) + pRadius + 11;
      ctx.fillStyle = "rgba(15, 23, 42, 0.78)";
      ctx.fillRect(lx - tw / 2 - 5, ly - 7, tw + 10, 14);
      ctx.fillStyle = "#F8FAFC";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      ctx.fillText(label, lx, ly + 0.5);
    }

    // Linha tracejada de impedimento (VAR) exclusivamente em lances DISALLOWED_OFFSIDE após desfecho
    if (String(sim.meta?.outcome || "").toUpperCase() === "DISALLOWED_OFFSIDE" && REPLAY_PLAYER.curTime >= Number(sim.goalTime || 99) - 0.15) {
      const offX = Number(sim.meta?.offsideLineX || 90);
      ctx.save();
      ctx.setLineDash([7, 5]);
      ctx.strokeStyle = "#38bdf8";
      ctx.lineWidth = Math.max(2, 0.20 * scale);
      ctx.beginPath();
      ctx.moveTo(wx(offX), wy(0));
      ctx.lineTo(wx(offX), wy(global.PITCH_CONSTANTS_V91.PITCH_H));
      ctx.stroke();
      ctx.restore();
    }

    // Atualiza scrubber e cronômetro no chrome externo do modal
    const scrub = document.getElementById("replay-scrubber");
    if (scrub) scrub.value = String(Math.round((REPLAY_PLAYER.curTime / sim.durationSec) * 1000));
    const timeLbl = document.getElementById("replay-time-lbl");
    if (timeLbl) timeLbl.textContent = `${REPLAY_PLAYER.curTime.toFixed(1)}s / ${sim.durationSec.toFixed(1)}s`;
    updateReplayHeaderForTime(REPLAY_PLAYER.curTime);
  }

  function _computeScoreBefore(scoreAfterStr, scoringSide) {
    const m = String(scoreAfterStr || "").match(/(\d+)\s*[-x×]\s*(\d+)/i);
    if (!m) return "0 - 0";
    let h = parseInt(m[1], 10);
    let a = parseInt(m[2], 10);
    if (scoringSide === "away") a = Math.max(0, a - 1);
    else h = Math.max(0, h - 1);
    return `${h} - ${a}`;
  }

  function updateReplayHeaderForTime(tSec) {
    const sim = REPLAY_PLAYER.sim;
    if (!sim) return;
    const m = sim.meta || {};
    const subEl = document.getElementById("replay-hdr-sub");
    const ttlEl = document.getElementById("replay-hdr-title");
    const minStr = m.stoppage > 0 ? `${m.minute}'+${m.stoppage}` : `${m.minute}'`;
    const revealed = Number(tSec) >= Number(sim.goalTime || sim.durationSec) - 0.02;

    if (subEl && ttlEl) {
      const dispTeam = (t) => (typeof getClubDisplayName === "function" ? getClubDisplayName(t) : t);
      const outcome = String(m.outcome || "GOAL").toUpperCase();
      if (!revealed) {
        const sb = _computeScoreBefore(m.scoreAfter, m.scoringSide);
        const compTag = m.compName ? ` • ${m.compName}` : "";
        subEl.innerHTML = `${escHtml(dispTeam(m.homeTeam))} <b>${escHtml(sb)}</b> ${escHtml(dispTeam(m.awayTeam))} • ${escHtml(minStr)} • Lance em Andamento${escHtml(compTag)}`;
        ttlEl.className = "";
        ttlEl.innerHTML = `▶ Lance em Andamento${m.compName ? ` <span class="muted" style="font-size:13px;font-weight:500">— ${escHtml(m.compName)}</span>` : ""}`;
      } else if (outcome === "DISALLOWED_OFFSIDE") {
        const sb = _computeScoreBefore(m.scoreAfter, m.scoringSide);
        subEl.innerHTML = `${escHtml(dispTeam(m.homeTeam))} <b>${escHtml(sb)}</b> ${escHtml(dispTeam(m.awayTeam))} • ${escHtml(minStr)} • Revisão do VAR`;
        ttlEl.className = "replay-var-flash";
        ttlEl.innerHTML = `🚩 VAR: IMPEDIMENTO — GOL ANULADO <span class="muted" style="font-size:13px;font-weight:500">(${escHtml(m.scorerName)})</span>`;
      } else if (outcome === "SAVED") {
        const sb = _computeScoreBefore(m.scoreAfter, m.scoringSide);
        subEl.innerHTML = `${escHtml(dispTeam(m.homeTeam))} <b>${escHtml(sb)}</b> ${escHtml(dispTeam(m.awayTeam))} • ${escHtml(minStr)} • Grande Chance`;
        ttlEl.className = "";
        ttlEl.innerHTML = `🧤 Defesa do Goleiro! <span class="muted" style="font-size:13px;font-weight:500">(${escHtml(m.scorerName)})</span>`;
      } else if (outcome === "POST") {
        const sb = _computeScoreBefore(m.scoreAfter, m.scoringSide);
        subEl.innerHTML = `${escHtml(dispTeam(m.homeTeam))} <b>${escHtml(sb)}</b> ${escHtml(dispTeam(m.awayTeam))} • ${escHtml(minStr)} • Grande Chance`;
        ttlEl.className = "";
        ttlEl.innerHTML = `🎯 Bola na Trave! <span class="muted" style="font-size:13px;font-weight:500">(${escHtml(m.scorerName)})</span>`;
      } else if (outcome === "WIDE") {
        const sb = _computeScoreBefore(m.scoreAfter, m.scoringSide);
        subEl.innerHTML = `${escHtml(dispTeam(m.homeTeam))} <b>${escHtml(sb)}</b> ${escHtml(dispTeam(m.awayTeam))} • ${escHtml(minStr)} • Grande Chance`;
        ttlEl.className = "";
        ttlEl.innerHTML = `↗ Finalização para Fora! <span class="muted" style="font-size:13px;font-weight:500">(${escHtml(m.scorerName)})</span>`;
      } else {
        subEl.innerHTML = `${escHtml(dispTeam(m.homeTeam))} <b>${escHtml(m.scoreAfter)}</b> ${escHtml(dispTeam(m.awayTeam))} • ${escHtml(minStr)} • ${escHtml(m.archetypeLabel)}`;
        ttlEl.className = "replay-goal-flash";
        ttlEl.innerHTML = `⚽ GOL! ${escHtml(m.scorerName)} <span class="muted" style="font-size:13px;font-weight:500">${m.assisterName ? `— Assist.: ${escHtml(m.assisterName)}` : ""} (${escHtml(dispTeam(m.scoringTeamName))})</span>`;
      }
    }

    // Esconde marcadores do gol na barra de progresso até o exato instante t >= goalTime
    document.querySelectorAll("[data-replay-phase-t]").forEach(el => {
      const pt = Number(el.dataset.replayPhaseT || 0);
      const isGoalMarker = pt >= Number(sim.goalTime || 999) - 0.05;
      el.classList.toggle("is-hidden", !revealed && isGoalMarker);
    });
  }

  function tickReplay(ts) {
    if (!REPLAY_PLAYER.playing || !REPLAY_PLAYER.sim) return;
    if (!REPLAY_PLAYER.lastTs) REPLAY_PLAYER.lastTs = ts;
    const rawDt = Math.min(0.05, (ts - REPLAY_PLAYER.lastTs) / 1000);
    REPLAY_PLAYER.lastTs = ts;

    REPLAY_PLAYER.curTime += rawDt * REPLAY_PLAYER.speed;
    if (REPLAY_PLAYER.curTime >= REPLAY_PLAYER.sim.durationSec) {
      REPLAY_PLAYER.curTime = REPLAY_PLAYER.sim.durationSec;
      REPLAY_PLAYER.playing = false;
      updatePlayBtnLabel();
      renderReplayFrame();
      return;
    }
    renderReplayFrame();
    REPLAY_PLAYER.rafId = requestAnimationFrame(tickReplay);
  }

  function updatePlayBtnLabel() {
    const b = document.getElementById("replay-btn-play");
    if (b) b.textContent = REPLAY_PLAYER.playing ? "⏸ Pausar" : "▶ Play";
  }

  function stopLoop() {
    if (REPLAY_PLAYER.rafId) {
      cancelAnimationFrame(REPLAY_PLAYER.rafId);
      REPLAY_PLAYER.rafId = null;
    }
    REPLAY_PLAYER.playing = false;
    REPLAY_PLAYER.lastTs = 0;
  }

  function toggleReplayPlay() {
    if (!REPLAY_PLAYER.sim) return;
    if (REPLAY_PLAYER.playing) {
      stopLoop();
    } else {
      if (REPLAY_PLAYER.curTime >= REPLAY_PLAYER.sim.durationSec - 0.05) {
        REPLAY_PLAYER.curTime = 0;
      }
      REPLAY_PLAYER.playing = true;
      REPLAY_PLAYER.lastTs = 0;
      REPLAY_PLAYER.rafId = requestAnimationFrame(tickReplay);
    }
    updatePlayBtnLabel();
  }

  function restartReplay() {
    if (!REPLAY_PLAYER.sim) return;
    stopLoop();
    REPLAY_PLAYER.curTime = 0;
    REPLAY_PLAYER.playing = true;
    REPLAY_PLAYER.lastTs = 0;
    updatePlayBtnLabel();
    renderReplayFrame();
    REPLAY_PLAYER.rafId = requestAnimationFrame(tickReplay);
  }

  function setReplaySpeed(spd) {
    REPLAY_PLAYER.speed = Number(spd) || 1.0;
    document.querySelectorAll("[data-replay-spd]").forEach(el => {
      el.classList.toggle("active", Number(el.dataset.replaySpd) === REPLAY_PLAYER.speed);
    });
  }

  function setReplayCamera(mode) {
    REPLAY_PLAYER.camMode = mode === "full" ? "full" : "zoom";
    document.querySelectorAll("[data-replay-cam]").forEach(el => {
      el.classList.toggle("active", el.dataset.replayCam === REPLAY_PLAYER.camMode);
    });
    renderReplayFrame();
  }

  function toggleReplayNames() {
    REPLAY_PLAYER.showCarrierName = !REPLAY_PLAYER.showCarrierName;
    const btn = document.getElementById("replay-btn-names");
    if (btn) btn.classList.toggle("active", REPLAY_PLAYER.showCarrierName);
    renderReplayFrame();
  }

  function scrubReplay(val) {
    if (!REPLAY_PLAYER.sim) return;
    REPLAY_PLAYER.curTime = (clamp(Number(val), 0, 1000) / 1000) * REPLAY_PLAYER.sim.durationSec;
    renderReplayFrame();
  }

  function jumpToReplayTime(tSec) {
    if (!REPLAY_PLAYER.sim) return;
    REPLAY_PLAYER.curTime = clamp(Number(tSec), 0, REPLAY_PLAYER.sim.durationSec);
    renderReplayFrame();
  }

  function openGoalReplayModal(seedObj, onCloseCallback = null) {
    const modal = document.getElementById("modal-goal-replay");
    const body = document.getElementById("goal-replay-modal-body");
    if (!modal || !body || typeof global.simulateGoalReplay !== "function") return;

    stopLoop();
    REPLAY_PLAYER.seed = seedObj;
    REPLAY_PLAYER.sim = global.simulateGoalReplay(seedObj);
    REPLAY_PLAYER.curTime = 0;
    REPLAY_PLAYER.onClose = typeof onCloseCallback === "function" ? onCloseCallback : null;
    REPLAY_PLAYER.camX = 82;
    REPLAY_PLAYER.camY = 34;
    REPLAY_PLAYER.camW = REPLAY_PLAYER.camMode === "full" ? 112.5 : 66;

    const m = REPLAY_PLAYER.sim.meta;
    const minStr = m.stoppage > 0 ? `${m.minute}'+${m.stoppage}` : `${m.minute}'`;
    const scoreBefore = _computeScoreBefore(m.scoreAfter, m.scoringSide);
    const goalT = Number(REPLAY_PLAYER.sim.goalTime || REPLAY_PLAYER.sim.durationSec);
    const phasesHtml = (REPLAY_PLAYER.sim.phases || []).map(ph => {
      const pct = clamp((ph.t / REPLAY_PLAYER.sim.durationSec) * 100, 0, 99);
      const hiddenCls = ph.t >= goalT - 0.05 ? " is-hidden" : "";
      return `<button type="button" class="replay-phase-dot${hiddenCls}" data-replay-phase-t="${ph.t.toFixed(2)}" style="left:${pct}%" title="${escHtml(ph.label)} (${ph.t.toFixed(1)}s)" onclick="jumpToReplayTime(${ph.t.toFixed(2)})"></button>`;
    }).join("");

    const phaseLegend = (REPLAY_PLAYER.sim.phases || []).slice(0, 5).map(ph => {
      const hiddenCls = ph.t >= goalT - 0.05 ? " is-hidden" : "";
      return `<button type="button" class="replay-phase-chip${hiddenCls}" data-replay-phase-t="${ph.t.toFixed(2)}" onclick="jumpToReplayTime(${ph.t.toFixed(2)})">${escHtml(ph.label)}</button>`;
    }).join("");

    body.innerHTML = `
      <div class="modal-hdr" style="padding-bottom:8px;margin-bottom:8px">
        <div>
          <div id="replay-hdr-sub" class="muted" style="font-size:11.5px">${escHtml(typeof getClubDisplayName === "function" ? getClubDisplayName(m.homeTeam) : m.homeTeam)} <b>${escHtml(scoreBefore)}</b> ${escHtml(typeof getClubDisplayName === "function" ? getClubDisplayName(m.awayTeam) : m.awayTeam)} • ${escHtml(minStr)} • Lance em Andamento${m.compName ? ` • ${escHtml(m.compName)}` : ""}</div>
          <h3 id="replay-hdr-title" style="margin:2px 0 0;font-size:18px;display:inline-block">▶ Lance em Andamento${m.compName ? ` <span class="muted" style="font-size:13px;font-weight:500">— ${escHtml(m.compName)}</span>` : ""}</h3>
        </div>
        <button class="icon-close" onclick="closeGoalReplayModal()">✕</button>
      </div>
      <div class="replay-canvas-wrap">
        <canvas id="goal-replay-canvas"></canvas>
      </div>
      <div class="replay-scrubber-wrap">
        <div class="replay-phase-track">${phasesHtml}</div>
        <input id="replay-scrubber" type="range" min="0" max="1000" value="0" oninput="scrubReplay(this.value)" />
        <div class="between" style="font-size:11px;margin-top:3px">
          <div class="flex-row" style="gap:5px;flex-wrap:wrap">${phaseLegend}</div>
          <span class="num muted" id="replay-time-lbl">0.0s / ${REPLAY_PLAYER.sim.durationSec.toFixed(1)}s</span>
        </div>
      </div>
      <div class="replay-controls">
        <div class="flex-row" style="gap:6px;flex-wrap:wrap">
          <button class="fm-btn primary sm" id="replay-btn-play" onclick="toggleReplayPlay()">⏸ Pausar</button>
          <button class="fm-btn sm" onclick="restartReplay()">↺ Repetir</button>
          <span class="replay-seg">
            <button class="fm-btn sm ${REPLAY_PLAYER.speed === 0.5 ? "active" : ""}" data-replay-spd="0.5" onclick="setReplaySpeed(0.5)">0.5x</button>
            <button class="fm-btn sm ${REPLAY_PLAYER.speed === 1 ? "active" : ""}" data-replay-spd="1" onclick="setReplaySpeed(1)">1x</button>
          </span>
          <span class="replay-seg">
            <button class="fm-btn sm ${REPLAY_PLAYER.camMode === "zoom" ? "active" : ""}" data-replay-cam="zoom" onclick="setReplayCamera('zoom')">Zoom Dinâmico</button>
            <button class="fm-btn sm ${REPLAY_PLAYER.camMode === "full" ? "active" : ""}" data-replay-cam="full" onclick="setReplayCamera('full')">Campo Inteiro</button>
          </span>
          <button class="fm-btn sm ${REPLAY_PLAYER.showCarrierName ? "active" : ""}" id="replay-btn-names" onclick="toggleReplayNames()">Nomes</button>
        </div>
        <button class="fm-btn sm" onclick="closeGoalReplayModal()">Pular / Continuar →</button>
      </div>
    `;

    modal.classList.add("show");
    REPLAY_PLAYER.playing = true;
    REPLAY_PLAYER.lastTs = 0;
    requestAnimationFrame(() => {
      renderReplayFrame();
      REPLAY_PLAYER.rafId = requestAnimationFrame(tickReplay);
    });
  }

  function closeGoalReplayModal() {
    stopLoop();
    const modal = document.getElementById("modal-goal-replay");
    if (modal) modal.classList.remove("show");
    const cb = REPLAY_PLAYER.onClose;
    REPLAY_PLAYER.onClose = null;
    if (cb) cb();
  }

  function openGoalReplayById(replayId, matchId = 0) {
    const seed = findReplaySeedById(replayId, matchId);
    if (!seed) {
      if (typeof global.showToast === "function") {
        global.showToast(["Replay deste gol não encontrado no registro da temporada."], true);
      }
      return;
    }
    const resumeCb = typeof global.pauseCamaroteForReplay === "function" ? global.pauseCamaroteForReplay() : null;
    openGoalReplayModal(seed, resumeCb);
  }

  global.openGoalReplayModal = openGoalReplayModal;
  global.closeGoalReplayModal = closeGoalReplayModal;
  global.openGoalReplayById = openGoalReplayById;
  global.toggleReplayPlay = toggleReplayPlay;
  global.restartReplay = restartReplay;
  global.setReplaySpeed = setReplaySpeed;
  global.setReplayCamera = setReplayCamera;
  global.toggleReplayNames = toggleReplayNames;
  global.scrubReplay = scrubReplay;
  global.jumpToReplayTime = jumpToReplayTime;
  global.findReplaySeedById = findReplaySeedById;

  // ==========================================================================
  // DISPUTA DE PÊNALTIS VISUAL 2D (MESMO <canvas>) — ALPHA 10.0
  // ==========================================================================
  const PEN_STATE = {
    rep: null,
    kicks: [],
    idx: 0,
    phaseT: 0,
    speed: 1.0,
    rafId: null,
    lastTs: 0,
    onClose: null,
    done: false,
  };

  function _drawPenaltyCanvas(k, pT) {
    const cv = document.getElementById("penalty-shootout-canvas");
    if (!cv) return;
    const ctx = cv.getContext("2d");
    const W = cv.width, H = cv.height;
    ctx.clearRect(0, 0, W, H);

    // Gramado da grande área
    ctx.fillStyle = "#0e3b22";
    ctx.fillRect(0, 0, W, H);
    for (let i = 0; i < 8; i++) {
      ctx.fillStyle = i % 2 === 0 ? "#124227" : "#154c2e";
      ctx.fillRect((W / 8) * i, 0, W / 8, H);
    }

    // Linha do gol + trave + rede
    const goalY = 58;
    const goalW = 290, goalX = (W - goalW) / 2;
    ctx.strokeStyle = "rgba(255,255,255,0.85)";
    ctx.lineWidth = 3;
    ctx.strokeRect(goalX, 18, goalW, goalY - 18);
    ctx.strokeStyle = "rgba(255,255,255,0.22)";
    ctx.lineWidth = 1;
    for (let x = goalX + 18; x < goalX + goalW; x += 18) {
      ctx.beginPath(); ctx.moveTo(x, 18); ctx.lineTo(x, goalY); ctx.stroke();
    }
    for (let y = 30; y < goalY; y += 14) {
      ctx.beginPath(); ctx.moveTo(goalX, y); ctx.lineTo(goalX + goalW, y); ctx.stroke();
    }

    // Área penal e marca da cal
    ctx.strokeStyle = "rgba(255,255,255,0.72)";
    ctx.lineWidth = 2;
    ctx.strokeRect(W / 2 - 260, goalY, 520, 260);
    ctx.beginPath();
    ctx.arc(W / 2, 230, 5, 0, Math.PI * 2);
    ctx.fillStyle = "#fff";
    ctx.fill();

    const hashSeed = k ? (String(k.kicker || "X").charCodeAt(0) + (k.round || 1) * 17) : 7;
    const shotSide = (hashSeed % 2 === 0) ? -1 : 1;
    const scored = k ? Boolean(k.scored) : false;
    const diveSide = scored ? -shotSide : shotSide;

    // Animação: 0..0.45 corrida, 0.45..0.82 chute+mergulho, 0.82..1.0 resultado
    const runP = clamp(pT / 0.45, 0, 1);
    const shotP = clamp((pT - 0.45) / 0.37, 0, 1);

    // Goleiro
    const gkX = W / 2 + diveSide * shotP * 112;
    const gkY = goalY + 14;
    ctx.fillStyle = "#f59e0b";
    ctx.beginPath(); ctx.arc(gkX, gkY, 13, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#111"; ctx.lineWidth = 2; ctx.stroke();

    // Batedor
    const takerX = W / 2 + 12 * (1 - runP);
    const takerY = 290 - runP * 54;
    ctx.fillStyle = k && k.team === "SPFC" ? (getComputedStyle(document.documentElement).getPropertyValue("--red").trim() || "#d91e2a") : "#3b82f6";
    ctx.beginPath(); ctx.arc(takerX, takerY, 13, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#fff"; ctx.lineWidth = 2; ctx.stroke();

    // Bola
    const targetX = W / 2 + shotSide * (scored ? 118 : 96);
    const targetY = scored ? (goalY - 18) : (goalY + 18);
    const bx = W / 2 + (targetX - W / 2) * shotP;
    const by = 230 + (targetY - 230) * shotP;
    ctx.fillStyle = "#fff";
    ctx.beginPath(); ctx.arc(bx, by, 7, 0, Math.PI * 2); ctx.fill();
    ctx.strokeStyle = "#000"; ctx.lineWidth = 1.5; ctx.stroke();

    if (pT >= 0.80 && k) {
      ctx.fillStyle = scored ? "rgba(56,193,114,0.92)" : "rgba(239,83,80,0.92)";
      ctx.fillRect(W / 2 - 110, H - 56, 220, 36);
      ctx.fillStyle = "#fff";
      ctx.font = "bold 16px sans-serif";
      ctx.textAlign = "center";
      ctx.fillText(scored ? "⚽ GOL!" : "🧤 DEFENDEU / PERDEU!", W / 2, H - 32);
    }
  }

  function _renderPenaltyScoreboard() {
    const el = document.getElementById("penalty-dots-board");
    if (!el || !PEN_STATE.rep) return;
    const dispTeam = (t) => (typeof getClubDisplayName === "function" ? getClubDisplayName(t) : t);
    const shown = PEN_STATE.kicks.slice(0, PEN_STATE.done ? PEN_STATE.kicks.length : PEN_STATE.idx + (PEN_STATE.phaseT >= 0.80 ? 1 : 0));
    const spKicks = shown.filter(x => x.team === "SPFC");
    const opKicks = shown.filter(x => x.team === "OPP");
    const dots = (arr) => arr.map(x => `<span style="display:inline-block;width:14px;height:14px;border-radius:50%;margin:0 3px;background:${x.scored ? "#38c172" : "#ef5350"};border:1px solid rgba(255,255,255,0.45)"></span>`).join("");
    const spLabel = dispTeam(PEN_STATE.rep.home ? PEN_STATE.rep.home_team : PEN_STATE.rep.away_team);
    const opLabel = dispTeam(PEN_STATE.rep.home ? PEN_STATE.rep.away_team : PEN_STATE.rep.home_team);
    const spGoals = spKicks.filter(x => x.scored).length;
    const opGoals = opKicks.filter(x => x.scored).length;
    const curK = PEN_STATE.kicks[PEN_STATE.idx];
    el.innerHTML = `
      <div class="between" style="gap:12px;flex-wrap:wrap;padding:8px 10px;background:var(--bg-panel-deep);border-radius:6px;border:1px solid var(--border)">
        <div><b>${escHtml(spLabel)}</b> <b class="num" style="font-size:18px;margin:0 6px">${spGoals}</b> ${dots(spKicks)}</div>
        <span class="muted" style="font-size:12px">${PEN_STATE.done ? "DISPUTA ENCERRADA" : (curK ? `Batedor: <b>${escHtml(curK.kicker)}</b>` : "")}</span>
        <div>${dots(opKicks)} <b class="num" style="font-size:18px;margin:0 6px">${opGoals}</b> <b>${escHtml(opLabel)}</b></div>
      </div>`;
  }

  function _tickPenalty(ts) {
    if (PEN_STATE.done) return;
    if (!PEN_STATE.lastTs) PEN_STATE.lastTs = ts;
    const dt = Math.min(0.05, (ts - PEN_STATE.lastTs) / 1000);
    PEN_STATE.lastTs = ts;
    PEN_STATE.phaseT += dt * 0.55 * PEN_STATE.speed;
    const k = PEN_STATE.kicks[PEN_STATE.idx];
    _drawPenaltyCanvas(k, PEN_STATE.phaseT);
    _renderPenaltyScoreboard();
    if (PEN_STATE.phaseT >= 1.15) {
      PEN_STATE.phaseT = 0;
      PEN_STATE.idx++;
      if (PEN_STATE.idx >= PEN_STATE.kicks.length) {
        PEN_STATE.done = true;
        _renderPenaltyScoreboard();
        return;
      }
    }
    PEN_STATE.rafId = requestAnimationFrame(_tickPenalty);
  }

  function openPenaltyShootoutModal(rep, onCloseCallback = null) {
    const modal = document.getElementById("modal-goal-replay");
    const body = document.getElementById("goal-replay-modal-body");
    if (!modal || !body || !rep || !Array.isArray(rep.penalty_kicks) || !rep.penalty_kicks.length) return;
    stopLoop();
    if (PEN_STATE.rafId) cancelAnimationFrame(PEN_STATE.rafId);
    PEN_STATE.rep = rep;
    PEN_STATE.kicks = rep.penalty_kicks;
    PEN_STATE.idx = 0;
    PEN_STATE.phaseT = 0;
    PEN_STATE.speed = 1.0;
    PEN_STATE.lastTs = 0;
    PEN_STATE.done = false;
    PEN_STATE.onClose = onCloseCallback;

    body.innerHTML = `
      <div class="modal-hdr" style="padding-bottom:8px;margin-bottom:8px">
        <div>
          <h3 style="margin:0;font-size:18px">🎯 Disputa de Pênaltis</h3>
          <div class="muted" style="font-size:11.5px">Cobranças alternadas • ${escHtml(rep.comp_name || "Mata-Mata")}</div>
        </div>
        <button class="icon-close" onclick="closePenaltyShootout()">✕</button>
      </div>
      <div id="penalty-dots-board" style="margin-bottom:8px"></div>
      <div class="replay-canvas-wrap" style="display:flex;justify-content:center;background:#0a1d13;border-radius:8px;padding:8px">
        <canvas id="penalty-shootout-canvas" width="760" height="360" style="max-width:100%;height:auto;border-radius:6px"></canvas>
      </div>
      <div class="between mt10" style="gap:8px;flex-wrap:wrap">
        <div class="flex-row" style="gap:6px">
          <button class="fm-btn sm" onclick="PEN_STATE_SPEED(1)">1x</button>
          <button class="fm-btn sm" onclick="PEN_STATE_SPEED(2.2)">⚡ 2x</button>
        </div>
        <div class="flex-row" style="gap:6px">
          <button class="fm-btn sm" onclick="skipPenaltyShootout()">Pular p/ Resultado</button>
          <button class="fm-btn sm primary" onclick="closePenaltyShootout()">Fechar</button>
        </div>
      </div>`;
    modal.classList.add("show");
    _renderPenaltyScoreboard();
    _drawPenaltyCanvas(PEN_STATE.kicks[0], 0);
    PEN_STATE.rafId = requestAnimationFrame(_tickPenalty);
  }

  function skipPenaltyShootout() {
    if (PEN_STATE.rafId) { cancelAnimationFrame(PEN_STATE.rafId); PEN_STATE.rafId = null; }
    PEN_STATE.done = true;
    PEN_STATE.idx = Math.max(0, PEN_STATE.kicks.length - 1);
    PEN_STATE.phaseT = 1.0;
    _renderPenaltyScoreboard();
    _drawPenaltyCanvas(PEN_STATE.kicks[PEN_STATE.idx], 1.0);
  }

  function closePenaltyShootout() {
    if (PEN_STATE.rafId) { cancelAnimationFrame(PEN_STATE.rafId); PEN_STATE.rafId = null; }
    const modal = document.getElementById("modal-goal-replay");
    if (modal) modal.classList.remove("show");
    const cb = PEN_STATE.onClose;
    PEN_STATE.onClose = null;
    if (typeof cb === "function") cb();
  }

  global.openPenaltyShootoutModal = openPenaltyShootoutModal;
  global.closePenaltyShootout = closePenaltyShootout;
  global.skipPenaltyShootout = skipPenaltyShootout;
  global.PEN_STATE_SPEED = (s) => { PEN_STATE.speed = Number(s) || 1.0; };
})(typeof window !== "undefined" ? window : globalThis);
