/* ==========================================================================
   PRESIDENTE TRICOLOR v9.1 — Motor Determinístico de Replay 2D (60Hz • 11×11)
   Física Steering Behaviors, Bola 3D (x, y, z + Magnus + trave + rede elástica)
   e Variação Causal guiada por Personalidade v9.0 (g, O, C, E, A, N) + OVR + Pos.
   ========================================================================== */

(function (global) {
  "use strict";

  const PITCH_W = 105.0;
  const PITCH_H = 68.0;
  const GOAL_Y_MIN = 30.34;
  const GOAL_Y_MAX = 37.66;
  const GOAL_CENTER_Y = 34.0;
  const CROSSBAR_Z = 2.44;
  const GOAL_DEPTH = 2.2;
  const FPS = 60;
  const DT = 1.0 / FPS;
  const GRAVITY = 9.81;

  const ARCHETYPE_LABELS = {
    COUNTER_ATTACK: "Contra-Ataque",
    TIKI_TAKA_THROUGH_BALL: "Tabela / Infiltração",
    WING_CROSS: "Cruzamento pela Ponta",
    LONG_SHOT: "Chute de Longa Distância",
    SET_PIECE_CORNER: "Escanteio / Bola Parada",
    BUILDUP_ERROR_PRESS: "Erro na Saída sob Pressão",
    PENALTY: "Pênalti",
    DISALLOWED_OFFSIDE: "Gol Anulado (Impedimento / VAR)",
    CHANCE_SAVED: "Grande Chance — Defesa do Goleiro",
    CHANCE_POST: "Grande Chance — Bola na Trave",
    CHANCE_WIDE: "Grande Chance — Para Fora",
  };

  function clamp(v, lo, hi) {
    return v < lo ? lo : v > hi ? hi : v;
  }

  function hypot(x, y) {
    return Math.sqrt(x * x + y * y);
  }

  function wrapAngle(a) {
    while (a > Math.PI) a -= Math.PI * 2;
    while (a < -Math.PI) a += Math.PI * 2;
    return a;
  }

  function createReplayRng(seed) {
    let a = (Number(seed) >>> 0) || 123456789;
    return function rand() {
      a |= 0;
      a = (a + 0x6D2B79F5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function unpackTuple(t, fallbackNum) {
    if (!Array.isArray(t)) {
      return { num: fallbackNum, name: "Atleta", pos: "MEI", ovr: 70, g: 60, O: 56, C: 60, E: 60, A: 58, N: 48 };
    }
    return {
      num: Number(t[0] || fallbackNum),
      name: String(t[1] || "Atleta"),
      pos: String(t[2] || "MEI"),
      ovr: Number(t[3] || 70),
      g: Number(t[4] || 60),
      O: Number(t[5] || 56),
      C: Number(t[6] || 60),
      E: Number(t[7] || 60),
      A: Number(t[8] || 58),
      N: Number(t[9] || 48),
    };
  }

  // Coordenadas base [x, y] atacando da esquerda para a direita (0 -> 105m)
  const FORMATION_ATTACK_ANCHORS = {
    "4-3-3": [[8, 34], [26, 56], [24, 42], [24, 26], [26, 12], [44, 34], [58, 46], [58, 22], [78, 55], [82, 34], [78, 13]],
    "4-4-2": [[8, 34], [26, 56], [24, 42], [24, 26], [26, 12], [46, 42], [46, 26], [62, 54], [62, 14], [81, 41], [81, 27]],
    "4-2-3-1": [[8, 34], [26, 56], [24, 42], [24, 26], [26, 12], [45, 42], [45, 26], [67, 54], [68, 34], [67, 14], [84, 34]],
    "3-5-2": [[8, 34], [24, 49], [22, 34], [24, 19], [48, 58], [48, 10], [44, 42], [44, 26], [64, 34], [82, 41], [82, 27]],
    "5-3-2": [[8, 34], [29, 57], [23, 46], [21, 34], [23, 22], [29, 11], [48, 43], [48, 25], [65, 34], [82, 41], [82, 27]],
  };

  function getFormationAnchors(formation, isAttacking) {
    const raw = FORMATION_ATTACK_ANCHORS[formation] || FORMATION_ATTACK_ANCHORS["4-2-3-1"];
    if (isAttacking) return raw.map(([x, y]) => [x, y]);
    // Defensor defende o gol da direita (x=105)
    return raw.map(([x, y]) => [PITCH_W - x, PITCH_H - y]);
  }

  function findBestMarkerIdx(defPlayers, targetX, targetY) {
    let best = 1;
    let bestD = 1e9;
    for (let i = 1; i < defPlayers.length; i++) {
      const p = defPlayers[i];
      if (!["ZAG", "LD", "LE", "VOL"].includes(p.pos)) continue;
      const d = hypot(p.x - targetX, p.y - targetY);
      if (d < bestD) { bestD = d; best = i; }
    }
    return best;
  }

  function determineCausalVariation(seedObj, attList, defList, rng) {
    const arch = String(seedObj.archetype || "TIKI_TAKA_THROUGH_BALL");
    const pm = Number(seedObj.matchPressure ?? 0.5);
    const sIdx = clamp(Number(seedObj.scorerIdx || 9), 1, attList.length - 1);
    let aIdx = clamp(Number(seedObj.assisterIdx || 8), 1, attList.length - 1);
    if (aIdx === sIdx) aIdx = sIdx === 8 ? 7 : 8;

    const scorer = attList[sIdx];
    const assister = attList[aIdx];
    const gk = defList[0];

    // Seleciona um defensor representativo (zagueiro/lateral mais próximo da zona)
    const defBackIdxs = defList.map((d, i) => (i > 0 && ["ZAG", "LD", "LE", "VOL"].includes(d.pos)) ? i : -1).filter(i => i > 0);
    const primaryDefIdx = defBackIdxs.length ? defBackIdxs[0] : 2;
    const defRef = defList[primaryDefIdx];

    // Extra pass altruísta (A >= 68 e g >= 68)
    const canExtraPass = ["COUNTER_ATTACK", "TIKI_TAKA_THROUGH_BALL", "BUILDUP_ERROR_PRESS"].includes(arch);
    const extraPass = canExtraPass && ((assister.A >= 68 && assister.g >= 68) || (scorer.A >= 70 && scorer.g >= 70 && rng() < 0.72));

    // Decisão do finalizador
    let finishStyle = "STANDARD_FINISH";
    if (arch === "PENALTY") {
      finishStyle = (scorer.C >= 70 && (100 - scorer.N) >= 52) ? "CLINICAL_DRIVE" : (scorer.O >= 70 && scorer.C < 52 ? "VOLATILE_POST_IN" : "CURVE_MAGNUS");
    } else if (scorer.O >= 66 && scorer.C <= 52 && (100 - scorer.N) <= 48) {
      finishStyle = "VOLATILE_POST_IN";
    } else if (["COUNTER_ATTACK", "TIKI_TAKA_THROUGH_BALL", "BUILDUP_ERROR_PRESS"].includes(arch) && scorer.O >= 68 && scorer.g >= 64 && scorer.ovr >= 70 && rng() < 0.44) {
      finishStyle = "CHIP_LOB";
    } else if (scorer.O >= 66 && scorer.g >= 62 && scorer.ovr >= 70 && (arch === "LONG_SHOT" || scorer.pos === "MEI" || scorer.pos === "ATA")) {
      finishStyle = "CURVE_MAGNUS";
    } else if (scorer.C >= 68 && (100 - scorer.N) >= 52) {
      finishStyle = "CLINICAL_DRIVE";
    }

    // Comportamento defensivo acoplado à pressão Pm e traços
    let defBehavior = "NORMAL";
    if (arch === "BUILDUP_ERROR_PRESS") {
      defBehavior = "PRESS_ERROR";
    } else if (defRef.N <= 28 && pm < 0.35) {
      defBehavior = "COMPLACENT";
    } else if (defRef.A <= 42 && defRef.g <= 56) {
      defBehavior = "RASH_TACKLE";
    } else {
      // Verifica se algum outro zagueiro/lateral tem perfil polar
      for (const di of defBackIdxs) {
        const dp = defList[di];
        if (dp.N <= 28 && pm < 0.35) { defBehavior = "COMPLACENT"; break; }
        if (dp.A <= 42 && dp.g <= 56) { defBehavior = "RASH_TACKLE"; break; }
      }
    }

    // Goleiro: atraso de reação (ms) e velocidade lateral escalam com Overall e g
    const gkReactionSec = clamp((325 - (gk.ovr - 60) * 4.0 - (gk.g - 50) * 2.0) / 1000.0, 0.095, 0.35);
    const gkDiveSpeed = clamp(5.2 + (gk.ovr - 60) * 0.075, 4.8, 7.6);

    return {
      archetype: arch,
      scorerIdx: sIdx,
      assisterIdx: aIdx,
      primaryDefIdx,
      extraPass,
      finishStyle,
      defBehavior,
      gkReactionSec,
      gkDiveSpeed,
    };
  }

  function makeAgent(info, teamSide, idx, x, y, heading) {
    const isGk = info.pos === "GOL" || idx === 0;
    const baseMax = isGk ? 6.2 : (info.pos === "ATA" || info.pos === "LD" || info.pos === "LE") ? 8.3 : (info.pos === "MEI" || info.pos === "VOL") ? 7.8 : 7.4;
    const ovrBoost = (info.ovr - 68) * 0.045;
    return {
      idx,
      side: teamSide, // "att" | "def"
      num: info.num,
      name: info.name,
      pos: info.pos,
      ovr: info.ovr,
      g: info.g, O: info.O, C: info.C, E: info.E, A: info.A, N: info.N,
      x, y,
      vx: 0, vy: 0,
      heading,
      maxSpeed: clamp(baseMax + ovrBoost, 5.5, 9.2),
      maxAccel: isGk ? 7.5 : 8.6,
      maxDecel: 10.5,
      baseTurn: isGk ? 7.5 : 6.2,
      roleTargetX: x, roleTargetY: y,
      diveDir: 0,
      reactionTimer: 0,
    };
  }

  function steerPlayer(p, targetX, targetY, desiredSpeed, allAgents, dt, accelMult = 1.0) {
    const dx = targetX - p.x;
    const dy = targetY - p.y;
    const dist = hypot(dx, dy);

    let desVx = 0, desVy = 0;
    if (dist > 0.08) {
      const slowRadius = 3.2;
      const spd = Math.min(desiredSpeed, p.maxSpeed) * (dist < slowRadius ? dist / slowRadius : 1.0);
      desVx = (dx / dist) * spd;
      desVy = (dy / dist) * spd;
    }

    // Força de separação suave (evita bolinhas sobrepostas)
    let sepX = 0, sepY = 0;
    const minDist = 2.65;
    for (let i = 0; i < allAgents.length; i++) {
      const o = allAgents[i];
      if (o === p) continue;
      const ox = p.x - o.x;
      const oy = p.y - o.y;
      const d2 = ox * ox + oy * oy;
      if (d2 > 0.0001 && d2 < minDist * minDist) {
        const d = Math.sqrt(d2);
        const push = ((minDist - d) / minDist) * 4.8;
        sepX += (ox / d) * push;
        sepY += (oy / d) * push;
      }
    }

    const goalVx = desVx + sepX;
    const goalVy = desVy + sepY;
    const curSpd = hypot(p.vx, p.vy);
    const goalSpd = hypot(goalVx, goalVy);

    // Aceleração / frenagem suave
    let dvx = goalVx - p.vx;
    let dvy = goalVy - p.vy;
    const dvMag = hypot(dvx, dvy);
    const maxDv = (goalSpd < curSpd ? p.maxDecel : p.maxAccel * accelMult) * dt;
    if (dvMag > maxDv && dvMag > 0.0001) {
      dvx = (dvx / dvMag) * maxDv;
      dvy = (dvy / dvMag) * maxDv;
    }

    let nvx = p.vx + dvx;
    let nvy = p.vy + dvy;
    const nSpd = hypot(nvx, nvy);

    // Inércia de curva proporcional à velocidade
    if (curSpd > 0.9 && nSpd > 0.5) {
      const curAng = Math.atan2(p.vy, p.vx);
      const tgtAng = Math.atan2(nvy, nvx);
      const diff = wrapAngle(tgtAng - curAng);
      const maxTurn = (p.baseTurn / (1.0 + 0.16 * curSpd)) * dt;
      if (Math.abs(diff) > maxTurn) {
        const clampedAng = curAng + Math.sign(diff) * maxTurn;
        nvx = Math.cos(clampedAng) * nSpd;
        nvy = Math.sin(clampedAng) * nSpd;
      }
    }

    const cap = Math.max(0.2, p.maxSpeed);
    if (nSpd > cap) {
      nvx = (nvx / nSpd) * cap;
      nvy = (nvy / nSpd) * cap;
    }

    p.vx = nvx;
    p.vy = nvy;
    p.x = clamp(p.x + p.vx * dt, 0.8, PITCH_W - 0.8);
    p.y = clamp(p.y + p.vy * dt, 0.8, PITCH_H - 0.8);

    if (hypot(p.vx, p.vy) > 0.45) {
      const targetHeading = Math.atan2(p.vy, p.vx);
      const hDiff = wrapAngle(targetHeading - p.heading);
      p.heading = wrapAngle(p.heading + clamp(hDiff, -9.0 * dt, 9.0 * dt));
    }
  }

  // Solver analítico exato para chute/passe com arrasto + efeito Magnus atingir (targetX, targetY, targetZ)
  function launchBallToTarget(ball, targetX, targetY, targetZ, flightSec, magnusSpin = 0, loftPeak = 0) {
    const t = Math.max(0.28, flightSec);
    // Se a bola vai pelo ar (targetZ > 0 ou arco), mantém drag=0.34 compatível com stepBallPhysics
    const drag = (targetZ > 0.08 || loftPeak > 0.1 || ball.z > 0.05) ? 0.34 : 0.72;
    const effFactor = drag > 0.001 ? (1 - Math.exp(-drag * t)) / drag : t;
    const dx = targetX - ball.x;
    const dy = targetY - ball.y;
    let vx = dx / effFactor;
    let vy = dy / effFactor;

    // Compensa deslocamento lateral do efeito Magnus: integral exata aproximada 0.5 * a_mag * t^2
    const spd = hypot(vx, vy) || 1;
    const perpX = -vy / spd;
    const perpY = vx / spd;
    const latOffset = 0.5 * magnusSpin * t * t;
    vx -= (perpX * latOffset) / effFactor;
    vy -= (perpY * latOffset) / effFactor;

    // Se for passe rasteiro (targetZ <= 0.08), mantém bola no gramado (vz = 0)!
    // Parábola exata (vz > 0) apenas para bolas aéreas (cruzamentos, escanteios, cavadinhas e chutes altos).
    const isGround = targetZ <= 0.08 && loftPeak <= 0.1 && ball.z <= 0.05;
    const vz = isGround ? 0.0 : (targetZ - ball.z + 0.5 * GRAVITY * t * t) / t;

    ball.vx = vx;
    ball.vy = vy;
    ball.vz = isGround ? 0.0 : clamp(vz, -4.0, 12.0);
    ball.magnus = magnusSpin;
    ball.carrier = null;
  }

  function stepBallPhysics(ball, netNodes, netVels, dt, goalScored, postHitState, shotMeta) {
    if (ball.carrier) {
      // Condução rítmica à frente do portador
      const c = ball.carrier;
      const spd = hypot(c.vx, c.vy);
      const bob = 0.82 + Math.sin(ball.dribblePhase) * 0.26;
      ball.dribblePhase += dt * (4.0 + spd * 1.15);
      ball.x = clamp(c.x + Math.cos(c.heading) * bob, 0.5, PITCH_W + GOAL_DEPTH - 0.3);
      ball.y = clamp(c.y + Math.sin(c.heading) * bob, 0.5, PITCH_H - 0.5);
      ball.z = 0;
      ball.vx = c.vx;
      ball.vy = c.vy;
      ball.vz = 0;
      ball.magnus = 0;
      return { crossedGoal: false, hitPost: false };
    }

    let hitPost = false;
    let crossedGoal = false;
    const inAir = ball.z > 0.03 || ball.vz > 0.05;

    // Efeito Magnus lateral (perpendicular à velocidade no plano XY)
    const xySpd = hypot(ball.vx, ball.vy);
    if (xySpd > 1.0 && Math.abs(ball.magnus) > 0.05) {
      const nx = -ball.vy / xySpd;
      const ny = ball.vx / xySpd;
      ball.vx += nx * ball.magnus * dt;
      ball.vy += ny * ball.magnus * dt;
    }

    // Arrasto no ar vs atrito no gramado
    const damp = inAir ? Math.exp(-0.34 * dt) : Math.exp(-0.72 * dt);
    ball.vx *= damp;
    ball.vy *= damp;
    ball.magnus *= Math.exp(-0.22 * dt);

    // Gravidade e quique amortecido no eixo Z
    if (inAir) {
      ball.vz -= GRAVITY * dt;
      ball.z += ball.vz * dt;
      if (ball.z <= 0) {
        ball.z = 0;
        if (Math.abs(ball.vz) > 1.1) {
          ball.vz = -ball.vz * 0.54;
          ball.vx *= 0.90;
          ball.vy *= 0.90;
        } else {
          ball.vz = 0;
        }
      }
    }

    ball.x += ball.vx * dt;
    ball.y += ball.vy * dt;

    // Colisão com trave (efeito elástico trave-e-gol)
    if (shotMeta && shotMeta.doPostHit && !postHitState.done && ball.x >= PITCH_W - 0.18 && ball.x <= PITCH_W + 0.45) {
      postHitState.done = true;
      postHitState.pulse = 1.0;
      hitPost = true;
      ball.x = PITCH_W + 0.06;
      ball.y = shotMeta.postSide < 0 ? GOAL_Y_MIN + 0.34 : GOAL_Y_MAX - 0.34;
      ball.z = Math.min(ball.z, CROSSBAR_Z - 0.35);
      const towardCenterY = GOAL_CENTER_Y - ball.y;
      ball.vx = Math.max(5.5, Math.abs(ball.vx) * 0.58);
      ball.vy = towardCenterY * 1.10;
      ball.vz = Math.max(-0.5, Math.min(1.5, ball.vz * 0.45));
      ball.magnus = 0;
    }

    // Verifica travessia da linha do gol
    if (!goalScored && ball.x >= PITCH_W && ball.y >= GOAL_Y_MIN && ball.y <= GOAL_Y_MAX && ball.z <= CROSSBAR_Z + 0.08) {
      crossedGoal = true;
    }

    // Colisão e deformação elástica da rede no fundo do gol
    if (goalScored || crossedGoal) {
      const backWallX = PITCH_W + GOAL_DEPTH - 0.15;
      if (ball.x > backWallX) {
        const impX = ball.x - backWallX;
        const frac = clamp((ball.y - GOAL_Y_MIN) / (GOAL_Y_MAX - GOAL_Y_MIN), 0, 1);
        const nodeIdx = clamp(Math.round(frac * (netNodes.length - 1)), 0, netNodes.length - 1);
        const impulse = Math.min(1.65, 0.45 + Math.abs(ball.vx) * 0.055 + impX * 0.5);
        for (let i = 0; i < netNodes.length; i++) {
          const w = Math.exp(-((i - nodeIdx) * (i - nodeIdx)) / 2.3);
          netVels[i] += impulse * w * 8.5;
        }
        ball.x = backWallX - 0.05;
        ball.vx = -Math.abs(ball.vx) * 0.16;
        ball.vy *= 0.35;
        ball.vz *= 0.3;
        ball.magnus = 0;
      }
      if (ball.y < GOAL_Y_MIN + 0.25) { ball.y = GOAL_Y_MIN + 0.25; ball.vy = Math.abs(ball.vy) * 0.3; }
      if (ball.y > GOAL_Y_MAX - 0.25) { ball.y = GOAL_Y_MAX - 0.25; ball.vy = -Math.abs(ball.vy) * 0.3; }
    }

    // Molas amortecidas da rede elástica
    for (let i = 0; i < netNodes.length; i++) {
      const f = -netNodes[i] * 26.0 - netVels[i] * 5.8;
      netVels[i] += f * dt;
      netNodes[i] = clamp(netNodes[i] + netVels[i] * dt, -0.35, 1.85);
    }

    if (postHitState.pulse > 0) {
      postHitState.pulse = Math.max(0, postHitState.pulse - dt * 2.4);
    }

    ball.y = clamp(ball.y, 0.2, PITCH_H - 0.2);
    ball.x = clamp(ball.x, 0.2, PITCH_W + GOAL_DEPTH + 1.2);
    return { crossedGoal, hitPost };
  }

  function simulateGoalReplay(seedObj) {
    const safeSeed = seedObj || {};
    const rng = createReplayRng(safeSeed.seed || 424242);
    const attIsHome = (safeSeed.scoringTeam || "home") === "home";
    const attRaw = attIsHome ? (safeSeed.homeXI || []) : (safeSeed.awayXI || []);
    const defRaw = attIsHome ? (safeSeed.awayXI || []) : (safeSeed.homeXI || []);
    const attForm = attIsHome ? (safeSeed.homeFormation || "4-2-3-1") : (safeSeed.awayFormation || "4-2-3-1");
    const defForm = attIsHome ? (safeSeed.awayFormation || "4-2-3-1") : (safeSeed.homeFormation || "4-2-3-1");
    const attColors = attIsHome ? (safeSeed.homeColors || { primary: "#D91E2A", secondary: "#FFFFFF", text: "#FFFFFF" }) : (safeSeed.awayColors || { primary: "#15803D", secondary: "#FFFFFF", text: "#FFFFFF" });
    const defColors = attIsHome ? (safeSeed.awayColors || { primary: "#15803D", secondary: "#FFFFFF", text: "#FFFFFF" }) : (safeSeed.homeColors || { primary: "#D91E2A", secondary: "#FFFFFF", text: "#FFFFFF" });

    const attInfos = Array.from({ length: 11 }, (_, i) => unpackTuple(attRaw[i], i + 1));
    const defInfos = Array.from({ length: 11 }, (_, i) => unpackTuple(defRaw[i], i + 1));

    const causal = determineCausalVariation(safeSeed, attInfos, defInfos, rng);
    const arch = causal.archetype;

    const attAnchors = getFormationAnchors(attForm, true);
    const defAnchors = getFormationAnchors(defForm, false);

    // Compacta equipes para a zona relevante do arquétipo com variação orgânica por seed
    const seedJitterX = (rng() - 0.5) * 6.0;
    const seedJitterY = (rng() - 0.5) * 6.0;
    let xShiftAtt = 8 + seedJitterX, xShiftDef = -8 + seedJitterX * 0.6;
    if (arch === "COUNTER_ATTACK") { xShiftAtt = -18 + seedJitterX; xShiftDef = -24 + seedJitterX * 0.7; }
    else if (arch === "TIKI_TAKA_THROUGH_BALL") { xShiftAtt = 14 + seedJitterX; xShiftDef = 4 + seedJitterX * 0.5; }
    else if (arch === "WING_CROSS") { xShiftAtt = 16 + seedJitterX * 0.8; xShiftDef = 5 + seedJitterX * 0.5; }
    else if (arch === "LONG_SHOT") { xShiftAtt = 8 + seedJitterX; xShiftDef = 3 + seedJitterX * 0.5; }
    else if (arch === "SET_PIECE_CORNER") { xShiftAtt = 26; xShiftDef = 10; }
    else if (arch === "BUILDUP_ERROR_PRESS") { xShiftAtt = 20; xShiftDef = 6; }
    else if (arch === "PENALTY") { xShiftAtt = 12; xShiftDef = 6; }

    const attAgents = attInfos.map((info, i) => {
      const [bx, by] = attAnchors[i];
      const ax = i === 0 ? 7.0 : clamp(bx + xShiftAtt + (rng() - 0.5) * 4.5, 16, 98);
      const ay = i === 0 ? GOAL_CENTER_Y : clamp(by + seedJitterY * 0.4 + (rng() - 0.5) * 3.5, 4, PITCH_H - 4);
      return makeAgent(info, "att", i, ax, ay, 0);
    });
    const defAgents = defInfos.map((info, i) => {
      const [bx, by] = defAnchors[i];
      const dx = i === 0 ? PITCH_W - 2.6 : clamp(bx + xShiftDef + (rng() - 0.5) * 4.2, 34, 98.5);
      const dy = i === 0 ? GOAL_CENTER_Y : clamp(by + seedJitterY * 0.35 + (rng() - 0.5) * 3.2, 4, PITCH_H - 4);
      return makeAgent(info, "def", i, dx, dy, Math.PI);
    });

    const allAgents = attAgents.concat(defAgents);
    const scorer = attAgents[causal.scorerIdx];
    const assister = attAgents[causal.assisterIdx];
    const gk = defAgents[0];
    let markerIdx = findBestMarkerIdx(defAgents, 86, GOAL_CENTER_Y);
    if (markerIdx === 0) markerIdx = 2;
    const marker = defAgents[markerIdx];
    const extraRunner = attAgents.find(a => a.idx > 0 && a.idx !== scorer.idx && a.idx !== assister.idx && ["ATA", "MEI"].includes(a.pos)) || attAgents[8];

    // Variações táticas internas por seed (lado, tipo de cruzamento, trave, profundidade)
    const wingSign = rng() < 0.5 ? -1 : 1; // -1 topo (y pequeno), +1 baixo (y grande)
    const goalCornerSign = rng() < 0.5 ? -1 : 1;
    const isCutback = arch === "WING_CROSS" && rng() < 0.45;
    const isNearPost = arch === "SET_PIECE_CORNER" && rng() < 0.48;
    const isWideBuild = arch === "TIKI_TAKA_THROUGH_BALL" && rng() < 0.5;
    const phases = [{ label: "Início da jogada", t: 0 }];
    let totalDuration = 7.4;

    const ball = { x: 60, y: 34, z: 0, vx: 0, vy: 0, vz: 0, magnus: 0, carrier: null, dribblePhase: 0 };
    const netNodes = new Array(9).fill(0);
    const netVels = new Array(9).fill(0);
    const postHitState = { done: false, pulse: 0 };

    // Timeline de marcos de ação (segundos) e alvo exato da bola em voo
    let tPass1 = 1.60;
    let tPassExtra = -1;
    let tShot = 3.45;
    let pass1Done = false;
    let pressIntercepted = false;
    let pressForwarded = false;
    let passExtraDone = false;
    let shotDone = false;
    let goalScored = false;
    let goalTime = 99;
    let shotMeta = null;
    let ballTarget = null; // { x, y }
    let distAtShot = 0;
    let usedTeleportFallback = false;
    let hadFeint = false;
    let hadDuel = false;
    let minDefCarrierDist = 999;
    let feintState = null; // { carrier, presser, stage, timer, dirSign, presserLag }

    if (arch === "COUNTER_ATTACK") {
      totalDuration = 7.9;
      const startOff = (rng() - 0.5) * 8.0;
      assister.x = 46 + startOff; assister.y = GOAL_CENTER_Y + wingSign * (7 + rng() * 11);
      scorer.x = assister.x + 11 + rng() * 5; scorer.y = GOAL_CENTER_Y - wingSign * (4 + rng() * 9);
      marker.x = scorer.x + 9 + rng() * 4; marker.y = scorer.y + wingSign * 2.5;
      ball.carrier = assister;
      tPass1 = 1.25 + rng() * 0.4;
      tPassExtra = causal.extraPass ? tPass1 + 1.45 : -1;
      tShot = causal.extraPass ? tPassExtra + 0.85 : tPass1 + 1.55;
      if (causal.extraPass) {
        extraRunner.x = assister.x + 14; extraRunner.y = GOAL_CENTER_Y + wingSign * (6 + rng() * 5);
      }
    } else if (arch === "TIKI_TAKA_THROUGH_BALL") {
      totalDuration = 7.4;
      const depth = (rng() - 0.5) * 6.0;
      assister.x = 66 + depth; assister.y = GOAL_CENTER_Y + wingSign * (isWideBuild ? 15 + rng() * 5 : 6 + rng() * 6);
      scorer.x = 73 + depth; scorer.y = GOAL_CENTER_Y - wingSign * (3 + rng() * 7);
      marker.x = scorer.x + 7; marker.y = scorer.y + wingSign * 2.0;
      ball.carrier = assister;
      tPass1 = 1.25 + rng() * 0.35;
      tPassExtra = causal.extraPass ? tPass1 + 1.25 : -1;
      tShot = causal.extraPass ? tPassExtra + 0.82 : tPass1 + 1.35;
      if (causal.extraPass) {
        extraRunner.x = 76 + depth; extraRunner.y = GOAL_CENTER_Y + wingSign * 6.5;
      }
    } else if (arch === "WING_CROSS") {
      totalDuration = 7.6;
      assister.x = 76 + (rng() - 0.5) * 6; assister.y = wingSign < 0 ? 7 + rng() * 6 : PITCH_H - (7 + rng() * 6);
      scorer.x = 80 + (rng() - 0.5) * 4; scorer.y = GOAL_CENTER_Y - wingSign * (4 + rng() * 8);
      marker.x = 90; marker.y = GOAL_CENTER_Y - wingSign * 3.5;
      ball.carrier = assister;
      tPass1 = 1.65 + rng() * 0.45;
      tShot = tPass1 + 1.05;
    } else if (arch === "LONG_SHOT") {
      totalDuration = 7.0;
      const distOff = (rng() - 0.5) * 6.0;
      assister.x = 63 + distOff; assister.y = GOAL_CENTER_Y + wingSign * (11 + rng() * 9);
      scorer.x = 70 + distOff; scorer.y = GOAL_CENTER_Y - wingSign * (3 + rng() * 7);
      marker.x = 81; marker.y = scorer.y * 0.5 + GOAL_CENTER_Y * 0.5;
      ball.carrier = assister;
      tPass1 = 1.15 + rng() * 0.35;
      tShot = tPass1 + 1.30;
    } else if (arch === "SET_PIECE_CORNER") {
      totalDuration = 7.5;
      const cy = wingSign < 0 ? 1.8 : PITCH_H - 1.8;
      assister.x = PITCH_W - 1.2; assister.y = cy;
      scorer.x = 89.5 + rng() * 2.5;
      scorer.y = isNearPost ? GOAL_CENTER_Y + wingSign * 3.8 : GOAL_CENTER_Y - wingSign * 4.2;
      marker.x = scorer.x + 2.6; marker.y = scorer.y + (rng() - 0.5) * 1.8;
      for (let i = 1; i < attAgents.length; i++) {
        const a = attAgents[i];
        if (a === assister || a === scorer) continue;
        if (i >= 5) {
          a.x = 86 + rng() * 11;
          a.y = GOAL_CENTER_Y + (rng() - 0.5) * 18;
        }
      }
      for (let i = 1; i < defAgents.length; i++) {
        const d = defAgents[i];
        if (d === marker) continue;
        d.x = 90 + rng() * 10;
        d.y = GOAL_CENTER_Y + (rng() - 0.5) * 17;
      }
      gk.x = PITCH_W - 1.8; gk.y = GOAL_CENTER_Y;
      ball.carrier = assister;
      ball.x = PITCH_W - 1.0; ball.y = cy;
      tPass1 = 1.05 + rng() * 0.3;
      tShot = tPass1 + 1.15;
    } else if (arch === "BUILDUP_ERROR_PRESS") {
      totalDuration = 7.6;
      marker.x = 92.5 + (rng() - 0.5) * 2.5; marker.y = GOAL_CENTER_Y + wingSign * (7 + rng() * 5);
      assister.x = 83.5 + (rng() - 0.5) * 2.5; assister.y = GOAL_CENTER_Y + wingSign * (3.5 + rng() * 3);
      scorer.x = 81.5 + (rng() - 0.5) * 3.0; scorer.y = GOAL_CENTER_Y - wingSign * (5 + rng() * 5);
      ball.carrier = marker;
      tPass1 = 1.15 + rng() * 0.3;
      tPassExtra = causal.extraPass ? tPass1 + 1.35 : -1;
      tShot = causal.extraPass ? tPassExtra + 0.85 : tPass1 + 1.60;
      if (causal.extraPass) {
        extraRunner.x = 82.0; extraRunner.y = GOAL_CENTER_Y + wingSign * 5.0;
      }
    } else if (arch === "PENALTY") {
      totalDuration = 6.7;
      scorer.x = 89.2; scorer.y = GOAL_CENTER_Y;
      gk.x = PITCH_W - 0.7; gk.y = GOAL_CENTER_Y;
      for (let i = 1; i < attAgents.length; i++) {
        const a = attAgents[i];
        if (a === scorer) continue;
        a.x = 84.5 - (i % 3) * 2.2;
        a.y = 19 + (i * 3.1) % 30;
      }
      for (let i = 1; i < defAgents.length; i++) {
        const d = defAgents[i];
        d.x = 85.5 - (i % 3) * 1.8;
        d.y = 16 + (i * 3.5) % 36;
      }
      ball.carrier = null;
      ball.x = 94.0; ball.y = GOAL_CENTER_Y; ball.z = 0;
      tPass1 = -1;
      tShot = 1.95 + rng() * 0.35;
    }

    const totalFrames = Math.round(totalDuration * FPS);
    const frames = new Array(totalFrames);
    const finalShooter = arch === "PENALTY" ? scorer : (causal.extraPass ? extraRunner : scorer);

    const chooseShotParams = () => {
      const targetX = PITCH_W + 0.9;
      let targetY = GOAL_CENTER_Y + goalCornerSign * (2.25 + rng() * 0.75);
      let targetZ = 0.45 + rng() * 1.15;
      let flightSec = 0.48;
      let magnus = 0;
      let doPostHit = false;
      const distGoal = Math.max(4.0, hypot(PITCH_W - ball.x, GOAL_CENTER_Y - ball.y));

      if (causal.finishStyle === "CURVE_MAGNUS") {
        targetY = GOAL_CENTER_Y + goalCornerSign * 2.75;
        targetZ = 1.35 + rng() * 0.5;
        flightSec = clamp(distGoal / 28.0, 0.46, 0.88);
        magnus = -goalCornerSign * (distGoal > 18 ? 6.5 : 5.0);
      } else if (causal.finishStyle === "CHIP_LOB") {
        targetY = GOAL_CENTER_Y + goalCornerSign * 1.15;
        targetZ = 1.05;
        // Duração parabólica exata -> pico ~2.4m (encobre o goleiro e cai abaixo do travessão!)
        flightSec = clamp(0.95 + (distGoal - 12) * 0.015, 0.88, 1.08);
      } else if (causal.finishStyle === "CLINICAL_DRIVE") {
        const oppSign = gk.y >= GOAL_CENTER_Y ? -1 : 1;
        targetY = GOAL_CENTER_Y + oppSign * 2.85;
        targetZ = 0.38 + rng() * 0.25;
        flightSec = clamp(distGoal / 34.0, 0.36, 0.70);
      } else if (causal.finishStyle === "VOLATILE_POST_IN") {
        targetY = goalCornerSign < 0 ? GOAL_Y_MIN + 0.24 : GOAL_Y_MAX - 0.24;
        targetZ = 0.95 + rng() * 0.65;
        flightSec = clamp(distGoal / 30.0, 0.42, 0.78);
        magnus = -goalCornerSign * 2.8;
        doPostHit = true;
      } else {
        flightSec = clamp(distGoal / 30.0, 0.42, 0.82);
        magnus = -goalCornerSign * 1.8;
      }
      return { targetX, targetY, targetZ, flightSec, magnus, loftPeak: 0, doPostHit, postSide: goalCornerSign };
    };

    const executeShot = (tNow) => {
      shotDone = true;
      ballTarget = null;
      distAtShot = hypot(ball.x - finalShooter.x, ball.y - finalShooter.y);
      phases.push({ label: "Finalização", t: tNow });
      ball.carrier = null;
      // Posiciona contato imediato no pé/cabeça apenas dentro do alcance físico de chute (<2.25m)
      if (arch !== "PENALTY" && distAtShot < 2.25) {
        ball.x = finalShooter.x + Math.cos(finalShooter.heading) * 0.65;
        ball.y = finalShooter.y + Math.sin(finalShooter.heading) * 0.65;
        ball.z = (arch === "WING_CROSS" && !isCutback) || arch === "SET_PIECE_CORNER" ? 1.15 : 0.0;
      }
      shotMeta = chooseShotParams();
      launchBallToTarget(
        ball,
        shotMeta.targetX,
        shotMeta.targetY,
        shotMeta.targetZ,
        shotMeta.flightSec,
        shotMeta.magnus,
        shotMeta.loftPeak
      );
      gk.reactionTimer = causal.gkReactionSec;
      gk.diveTargetY = shotMeta.targetY;
    };

    const celebrationSpotX = 95.5;
    const celebrationSpotY = wingSign < 0 ? 11.5 : PITCH_H - 11.5;

    for (let f = 0; f < totalFrames; f++) {
      const t = f * DT;

    // 1. Disparo de marcos táticos (passes, interceptações, cruzamentos)
      if (!pass1Done && tPass1 > 0 && t >= tPass1) {
        pass1Done = true;
        if (arch === "BUILDUP_ERROR_PRESS") {
          phases.push({ label: "Erro na saída / Roubada", t });
          const tx = assister.x + 0.8;
          const ty = assister.y;
          ballTarget = { x: tx, y: ty, receiver: assister, ground: true, launchedAt: t, flightSec: 0.62 };
          launchBallToTarget(ball, tx, ty, 0, 0.62, 0, 0);
        } else if (arch === "WING_CROSS") {
          phases.push({ label: isCutback ? "Passe para trás (cutback)" : "Cruzamento na área", t });
          const tx = isCutback ? 88.5 : 95.0;
          const ty = isCutback ? GOAL_CENTER_Y + wingSign * 1.4 : GOAL_CENTER_Y - wingSign * (1.2 + rng() * 1.8);
          const fSec = isCutback ? 0.90 : 1.05;
          ballTarget = { x: tx, y: ty, receiver: scorer, ground: isCutback, launchedAt: t, flightSec: fSec };
          launchBallToTarget(ball, tx, ty, isCutback ? 0 : 1.15, fSec, wingSign * (isCutback ? 0 : 3.8), 0);
        } else if (arch === "SET_PIECE_CORNER") {
          phases.push({ label: isNearPost ? "Escanteio no 1º pau" : "Escanteio no 2º pau", t });
          const tx = isNearPost ? 96.2 : 94.8;
          const ty = isNearPost ? GOAL_CENTER_Y + wingSign * 2.4 : GOAL_CENTER_Y - wingSign * 2.2;
          ballTarget = { x: tx, y: ty, receiver: scorer, ground: false, launchedAt: t, flightSec: 1.12 };
          launchBallToTarget(ball, tx, ty, 1.35, 1.12, -wingSign * 4.2, 0);
        } else if (arch === "COUNTER_ATTACK") {
          phases.push({ label: "Passe em profundidade", t });
          const tx = clamp(scorer.x + 8.5, 66, 86);
          const ty = clamp(scorer.y + wingSign * 0.8, 12, PITCH_H - 12);
          ballTarget = { x: tx, y: ty, receiver: scorer, ground: true, launchedAt: t, flightSec: 1.05 };
          launchBallToTarget(ball, tx, ty, 0, 1.05, 0, 0);
        } else if (arch === "LONG_SHOT") {
          phases.push({ label: "Passe para a entrada da área", t });
          const tx = clamp(scorer.x + 4.0, 72, 81);
          const ty = clamp(GOAL_CENTER_Y - wingSign * (2 + rng() * 5), 18, PITCH_H - 18);
          ballTarget = { x: tx, y: ty, receiver: scorer, ground: true, launchedAt: t, flightSec: 0.90 };
          launchBallToTarget(ball, tx, ty, 0, 0.90, 0, 0);
        } else {
          phases.push({ label: "Passe decisivo", t });
          const tx = clamp(scorer.x + 5.5, 74, 88);
          const ty = clamp(scorer.y + wingSign * 0.6, 16, PITCH_H - 16);
          ballTarget = { x: tx, y: ty, receiver: scorer, ground: true, launchedAt: t, flightSec: 0.92 };
          launchBallToTarget(ball, tx, ty, 0, 0.92, 0, 0);
        }
      }

      // 1a. Desaceleração realista (peso do passe rasteiro) ao chegar perto do ponto de recepção
      if (ballTarget && ballTarget.ground && !ball.carrier && !shotDone) {
        const dtTarget = hypot(ball.x - ballTarget.x, ball.y - ballTarget.y);
        if (dtTarget < 1.6 && t >= ballTarget.launchedAt + ballTarget.flightSec * 0.72) {
          ball.vx *= 0.82;
          ball.vy *= 0.82;
        }
      }

      // 1b. Recepção / interceptação de passes (com guarda anti-vibração no BUILDUP_ERROR_PRESS!)
      if (pass1Done && !shotDone && !ball.carrier) {
        if (arch === "BUILDUP_ERROR_PRESS" && !pressIntercepted && t >= tPass1 + 0.25 && hypot(ball.x - assister.x, ball.y - assister.y) < 2.3) {
          pressIntercepted = true;
          ball.carrier = assister;
          if (!causal.extraPass && !pressForwarded) {
            pressForwarded = true;
            const tx = clamp(scorer.x + 2.8, 82, 91);
            const ty = clamp(scorer.y, 16, PITCH_H - 16);
            ballTarget = { x: tx, y: ty, receiver: scorer, ground: true, launchedAt: t, flightSec: 0.68 };
            launchBallToTarget(ball, tx, ty, 0, 0.68, 0, 0);
          } else {
            ballTarget = null;
          }
        } else if (
          (arch !== "BUILDUP_ERROR_PRESS" || pressForwarded) &&
          !(arch === "WING_CROSS" && !isCutback) && arch !== "SET_PIECE_CORNER" &&
          !passExtraDone &&
          t >= tPass1 + 0.30 &&
          hypot(ball.x - scorer.x, ball.y - scorer.y) < 2.2
        ) {
          ball.carrier = scorer;
          ball.x = scorer.x + Math.cos(scorer.heading) * 0.82;
          ball.y = scorer.y + Math.sin(scorer.heading) * 0.82;
          ballTarget = null;
        }
      }

      // 1c. Passe extra altruísta (quando A e g são altos)
      if (causal.extraPass && tPassExtra > 0 && !passExtraDone && t >= tPassExtra && (ball.carrier === scorer || ball.carrier === assister || hypot(ball.x - scorer.x, ball.y - scorer.y) < 3.0)) {
        passExtraDone = true;
        phases.push({ label: "Passe extra (altruísmo)", t });
        const tx = clamp(extraRunner.x + 2.0, 84, 94);
        const ty = clamp(extraRunner.y, 18, PITCH_H - 18);
        ballTarget = { x: tx, y: ty, receiver: extraRunner, ground: true, launchedAt: t, flightSec: 0.66 };
        launchBallToTarget(ball, tx, ty, 0, 0.66, 0, 0);
      }
      if (causal.extraPass && passExtraDone && !shotDone && !ball.carrier && t >= tPassExtra + 0.25 && hypot(ball.x - extraRunner.x, ball.y - extraRunner.y) < 2.2) {
        ball.carrier = extraRunner;
        ball.x = extraRunner.x + Math.cos(extraRunner.heading) * 0.82;
        ball.y = extraRunner.y + Math.sin(extraRunner.heading) * 0.82;
        ballTarget = null;
      }

      // 1d. Disparo REALISTA da finalização (SEM chute fantasma!)
      if (!shotDone) {
        const dShooter = hypot(ball.x - finalShooter.x, ball.y - finalShooter.y);
        if (arch === "PENALTY") {
          if (t >= tShot && dShooter <= 2.3) executeShot(t);
        } else if ((arch === "WING_CROSS" && !isCutback) || arch === "SET_PIECE_CORNER") {
          if (pass1Done && t >= tPass1 + 0.55 && dShooter <= 2.25 && ball.x >= 84) {
            executeShot(t);
          }
        } else if (arch === "WING_CROSS" && isCutback) {
          if (pass1Done && t >= tPass1 + 0.35 && (ball.carrier === finalShooter || dShooter <= 2.25)) {
            executeShot(t);
          }
        } else {
          if (t >= tShot && (ball.carrier === finalShooter || dShooter <= 2.25)) {
            executeShot(t);
          }
        }
      }

      // 2. Steering coletivo dos 22 agentes a 60Hz (com marcação ativa, cobertura diagonal, duelos e finta 1v1!)
      const ballFocusX = ball.x;
      const ballFocusY = ball.y;

      // Identifica portador ofensivo ativo, marcador que pressiona (presser) e cobertura diagonal (coverIdx)
      const activeCarrier = (ball.carrier && ball.carrier.side === "att") ? ball.carrier : null;
      let presserIdx = -1;
      let coverIdx = -1;
      if (!goalScored && !shotDone && arch !== "PENALTY") {
        const refX = activeCarrier ? activeCarrier.x : ballFocusX;
        const refY = activeCarrier ? activeCarrier.y : ballFocusY;
        let bestD = 999, secondD = 999;
        for (let di = 1; di < defAgents.length; di++) {
          const dd = hypot(defAgents[di].x - refX, defAgents[di].y - refY);
          if (dd < bestD) {
            secondD = bestD; coverIdx = presserIdx;
            bestD = dd; presserIdx = di;
          } else if (dd < secondD) {
            secondD = dd; coverIdx = di;
          }
        }
        if (activeCarrier && presserIdx > 0) {
          minDefCarrierDist = Math.min(minDefCarrierDist, bestD);
          if (bestD < 3.2) hadDuel = true;
          // Dispara finta 1v1 em 2 estágios (ginga/fake 0.26s + corte/burst 0.42s) em jogadas de bola rolando
          if (!hadFeint && !feintState && bestD < 5.0 && t < tShot - 0.35 && activeCarrier.x > 48 && activeCarrier.x < 94 &&
              (arch === "COUNTER_ATTACK" || arch === "TIKI_TAKA_THROUGH_BALL" || arch === "WING_CROSS" || arch === "LONG_SHOT" || arch === "BUILDUP_ERROR_PRESS")) {
            const cTr = activeCarrier.traits || {};
            const feintBonus = (Number(cTr.O || 55) + Number(cTr.g || 55)) / 120.0;
            const rashBoost = causal.defBehavior === "RASH_TACKLE" ? 1.25 : 1.0;
            if (feintBonus * rashBoost >= 0.72 || rng() < 0.78) {
              feintState = {
                carrier: activeCarrier,
                presser: defAgents[presserIdx],
                stage: 1,
                timer: 0.26,
                dirSign: activeCarrier.y > GOAL_CENTER_Y ? -1 : 1,
                presserLag: 0,
              };
              hadFeint = true;
              phases.push({ label: "Finta / Corte", t });
            }
          }
        }
      }
      if (feintState) {
        feintState.timer -= DT;
        if (feintState.presserLag > 0) feintState.presserLag -= DT;
        if (feintState.stage === 1 && feintState.timer <= 0) {
          feintState.stage = 2;
          feintState.timer = 0.42;
          feintState.presserLag = causal.defBehavior === "RASH_TACKLE" ? 0.38 : 0.28;
        } else if (feintState.stage === 2 && feintState.timer <= 0) {
          feintState = null;
        }
      }

      for (let i = 0; i < attAgents.length; i++) {
        const a = attAgents[i];
        let tx = a.x, ty = a.y, spd = 5.4;
        if (i === 0) {
          tx = clamp(6.0 + (ballFocusX - 40) * 0.14, 5.0, 22.0);
          ty = clamp(GOAL_CENTER_Y + (ballFocusY - GOAL_CENTER_Y) * 0.20, 24, 44);
          spd = 3.6;
        } else if (goalScored) {
          if (a === finalShooter) {
            tx = celebrationSpotX; ty = celebrationSpotY; spd = 6.2;
          } else if (a === assister || a === scorer || a.idx >= 7) {
            tx = celebrationSpotX + Math.cos(a.idx * 1.4) * 3.8;
            ty = celebrationSpotY + Math.sin(a.idx * 1.4) * 3.8;
            spd = 5.8;
          } else {
            tx = a.x + 2.5; ty = a.y; spd = 2.0;
          }
        } else if (arch === "PENALTY") {
          if (a === scorer) {
            tx = shotDone ? 94.5 : 93.1; ty = GOAL_CENTER_Y; spd = shotDone ? 2.8 : 4.2;
          } else {
            tx = a.x + (shotDone ? 2.0 : 0.0); ty = a.y; spd = 1.6;
          }
        } else if (a === assister && !pass1Done) {
          if (arch === "SET_PIECE_CORNER") {
            tx = PITCH_W - 1.5; ty = a.y; spd = 1.2;
          } else if (arch === "WING_CROSS") {
            tx = 96.5; ty = wingSign < 0 ? 7.5 : PITCH_H - 7.5; spd = 7.6;
          } else if (arch === "BUILDUP_ERROR_PRESS") {
            tx = marker.x - 4.0; ty = marker.y - wingSign * 2.0; spd = 6.4;
          } else {
            tx = Math.min(82, a.x + 12); ty = a.y - wingSign * 1.8; spd = 6.2;
          }
        } else if (a === scorer && !shotDone) {
          if (ball.carrier === scorer && !causal.extraPass) {
            const cutY = causal.finishStyle === "CURVE_MAGNUS" ? GOAL_CENTER_Y - wingSign * 1.8 : GOAL_CENTER_Y;
            tx = arch === "LONG_SHOT" ? 81.5 : 91.0;
            ty = cutY;
            spd = 7.4;
          } else if (ballTarget && ballTarget.receiver === scorer && !ball.carrier && !passExtraDone) {
            tx = ballTarget.x; ty = ballTarget.y; spd = 9.0;
          } else if (arch === "SET_PIECE_CORNER") {
            tx = ballTarget ? ballTarget.x : (isNearPost ? 92.8 : 91.2);
            ty = ballTarget ? ballTarget.y : (isNearPost ? GOAL_CENTER_Y + wingSign * 2.8 : GOAL_CENTER_Y - wingSign * 2.8);
            spd = ballTarget ? 9.0 : 4.2;
          } else if (arch === "WING_CROSS") {
            tx = ballTarget ? ballTarget.x : 94.5;
            ty = ballTarget ? ballTarget.y : (GOAL_CENTER_Y - wingSign * 1.0);
            spd = 8.4;
          } else if (!ball.carrier && pass1Done && !passExtraDone && (arch !== "BUILDUP_ERROR_PRESS" || pressForwarded)) {
            tx = ball.x; ty = ball.y; spd = 9.0;
          } else if (arch === "COUNTER_ATTACK") {
            tx = 86.0; ty = GOAL_CENTER_Y - wingSign * 2.5; spd = 8.6;
          } else if (arch === "LONG_SHOT") {
            tx = 80.0; ty = GOAL_CENTER_Y - wingSign * 2.0; spd = 6.6;
          } else {
            tx = 88.0; ty = GOAL_CENTER_Y - wingSign * 2.0; spd = 7.6;
          }
        } else if (causal.extraPass && a === extraRunner && !shotDone) {
          if (ball.carrier === extraRunner) {
            tx = 92.5; ty = GOAL_CENTER_Y; spd = 7.8;
          } else if (ballTarget && ballTarget.receiver === extraRunner) {
            tx = ballTarget.x; ty = ballTarget.y; spd = 9.0;
          } else if (passExtraDone) {
            tx = ball.x; ty = ball.y; spd = 9.0;
          } else {
            tx = Math.min(93.5, scorer.x + 2.5);
            ty = GOAL_CENTER_Y + wingSign * 5.0;
            spd = 8.2;
          }
        } else if (!shotDone && a === finalShooter && !ball.carrier) {
          tx = ball.x; ty = ball.y; spd = 9.0;
        } else {
          const [bx, by] = attAnchors[i];
          const push = (ballFocusX - 55) * 0.48;
          tx = clamp(bx + push, 16, 97);
          ty = clamp(by + (ballFocusY - GOAL_CENTER_Y) * 0.24, 5, PITCH_H - 5);
          spd = 5.4;
        }
        // Aplica deslocamento lateral da finta 1v1 (estágio 1: ginga/fake; estágio 2: corte/explosão)
        if (feintState && a === feintState.carrier && !shotDone && !goalScored) {
          if (feintState.stage === 1) {
            ty = clamp(a.y + feintState.dirSign * 2.1, 4, PITCH_H - 4);
            tx = clamp(a.x + 1.2, 20, 96);
            spd = 6.9;
          } else {
            ty = clamp(a.y - feintState.dirSign * 3.1, 4, PITCH_H - 4);
            tx = clamp(a.x + 4.4, 20, 96);
            spd = 8.8;
          }
        }
        steerPlayer(a, tx, ty, spd, allAgents, DT);
      }

      // Defensores
      for (let i = 0; i < defAgents.length; i++) {
        const d = defAgents[i];
        let tx = d.x, ty = d.y, spd = 5.2, accelMult = 1.0;

        if (i === 0) {
          if (shotDone && !goalScored) {
            if (d.reactionTimer > 0) {
              d.reactionTimer -= DT;
              tx = d.x; ty = d.y; spd = 1.2;
            } else {
              tx = PITCH_W - 1.7;
              ty = clamp(d.diveTargetY || GOAL_CENTER_Y, GOAL_Y_MIN + 0.55, GOAL_Y_MAX - 0.55);
              spd = causal.gkDiveSpeed;
              accelMult = 1.35;
            }
          } else if (goalScored) {
            tx = PITCH_W - 2.2; ty = d.y; spd = 1.0;
          } else {
            const bAngle = Math.atan2(ballFocusY - GOAL_CENTER_Y, Math.max(2.0, PITCH_W - ballFocusX));
            const outDist = arch === "PENALTY" ? 0.7 : (causal.finishStyle === "CHIP_LOB" ? 5.8 : clamp(3.4 + (100 - ballFocusX) * 0.04, 1.5, 4.6));
            tx = PITCH_W - outDist;
            ty = clamp(GOAL_CENTER_Y + Math.sin(bAngle) * 2.55, GOAL_Y_MIN + 0.65, GOAL_Y_MAX - 0.65);
            spd = 5.0;
          }
        } else if (goalScored) {
          tx = d.x; ty = d.y; spd = 0.6;
        } else if (arch === "PENALTY") {
          tx = d.x + (shotDone ? 1.4 : 0); ty = d.y; spd = 1.4;
        } else if ((arch === "WING_CROSS" || arch === "SET_PIECE_CORNER") && (i === markerIdx || i === coverIdx)) {
          // Duelo físico/aéreo na área contra o finalizador e 2º atacante (ombro a ombro sem deslocar a queda da bola)
          const duelTgt = i === markerIdx ? scorer : (extraRunner || assister);
          tx = clamp(duelTgt.x + (i === markerIdx ? 2.15 : 1.95), 76, 101.2);
          ty = clamp(duelTgt.y + (i === markerIdx ? -wingSign * 1.15 : wingSign * 1.15), 8, PITCH_H - 8);
          spd = 7.2;
          accelMult = 1.1;
          if (hypot(d.x - duelTgt.x, d.y - duelTgt.y) < 3.2) hadDuel = true;
        } else if (i === presserIdx && activeCarrier && !shotDone) {
          // Pressão ativa no portador da bola (com reação à finta 1v1!)
          if (feintState && d === feintState.presser && feintState.stage === 1) {
            // Cai no fake/ginga
            tx = clamp(activeCarrier.x + 1.0, 42, 100);
            ty = clamp(activeCarrier.y + feintState.dirSign * 2.4, 5, PITCH_H - 5);
            spd = 6.8;
            accelMult = 1.12;
          } else if (feintState && d === feintState.presser && feintState.presserLag > 0) {
            // Inércia de giro após o corte do atacante
            tx = d.x + Math.cos(d.heading) * 1.1;
            ty = d.y + Math.sin(d.heading) * 1.1;
            spd = 2.0;
            accelMult = 0.65;
          } else if (causal.defBehavior === "COMPLACENT" && t < 1.1) {
            tx = d.x; ty = d.y; spd = 0.9; accelMult = 0.78;
          } else {
            const angG = Math.atan2(GOAL_CENTER_Y - activeCarrier.y, Math.max(2, PITCH_W - activeCarrier.x));
            tx = clamp(activeCarrier.x + Math.cos(angG) * 2.05, 42, 100.5);
            ty = clamp(activeCarrier.y + Math.sin(angG) * 2.05, 4, PITCH_H - 4);
            spd = causal.defBehavior === "RASH_TACKLE" ? 8.1 : (causal.defBehavior === "COMPLACENT" ? 5.8 : 7.3);
            accelMult = causal.defBehavior === "RASH_TACKLE" ? 1.2 : 1.05;
          }
        } else if (i === coverIdx && activeCarrier && !shotDone) {
          // Cobertura diagonal fechando o corredor interno até o gol
          tx = clamp(activeCarrier.x * 0.56 + 98.0 * 0.44, 52, 100.8);
          ty = clamp(activeCarrier.y * 0.58 + GOAL_CENTER_Y * 0.42, 8, PITCH_H - 8);
          spd = 6.4;
          accelMult = 1.05;
        } else if (i === markerIdx) {
          if (causal.defBehavior === "COMPLACENT" && t < 1.1) {
            tx = d.x; ty = d.y; spd = 0.8; accelMult = 0.78;
          } else if (causal.defBehavior === "RASH_TACKLE" && t > 1.25 && t < 2.35) {
            tx = assister.x - 1.5; ty = assister.y; spd = 8.4; accelMult = 1.25;
          } else if (arch === "BUILDUP_ERROR_PRESS" && !pass1Done) {
            tx = 90.0; ty = GOAL_CENTER_Y + wingSign * 7.5; spd = 3.2;
          } else {
            const chaseTarget = causal.extraPass && passExtraDone ? extraRunner : scorer;
            tx = clamp(chaseTarget.x + 2.2, 55, 100);
            ty = clamp(chaseTarget.y + 0.5, 5, PITCH_H - 5);
            spd = causal.defBehavior === "COMPLACENT" ? 5.6 : 7.1;
            accelMult = causal.defBehavior === "COMPLACENT" ? 0.80 : 1.05;
          }
        } else {
          const [bx, by] = defAnchors[i];
          const shiftX = (ballFocusX - 55) * 0.44;
          tx = clamp(bx + shiftX, 34, 101.5);
          ty = clamp(by + (ballFocusY - GOAL_CENTER_Y) * 0.34, 5, PITCH_H - 5);
          spd = 5.4;
        }

        steerPlayer(d, tx, ty, spd, allAgents, DT, accelMult);
      }

      // 2b. Relaxamento de colisão suave (garante zero sobreposição visual entre os 22 jogadores)
      const hardMinDist = 1.85;
      for (let i = 0; i < allAgents.length; i++) {
        for (let j = i + 1; j < allAgents.length; j++) {
          const a = allAgents[i], b = allAgents[j];
          const dx = b.x - a.x;
          const dy = b.y - a.y;
          const d2 = dx * dx + dy * dy;
          if (d2 < hardMinDist * hardMinDist) {
            const d = d2 > 0.0001 ? Math.sqrt(d2) : 0.01;
            const nx = d2 > 0.0001 ? dx / d : 1.0;
            const ny = d2 > 0.0001 ? dy / d : 0.0;
            const overlap = (hardMinDist - d) * 0.5;
            a.x = clamp(a.x - nx * overlap, 0.8, PITCH_W - 0.8);
            a.y = clamp(a.y - ny * overlap, 0.8, PITCH_H - 0.8);
            b.x = clamp(b.x + nx * overlap, 0.8, PITCH_W - 0.8);
            b.y = clamp(b.y + ny * overlap, 0.8, PITCH_H - 0.8);
          }
        }
      }

      // 3. Física 3D da bola e deformação da rede
      const bRes = stepBallPhysics(ball, netNodes, netVels, DT, goalScored, postHitState, shotMeta);
      if (bRes.crossedGoal && !goalScored) {
        goalScored = true;
        goalTime = t;
        phases.push({ label: "Gol!", t });
      }

      // Fallback de emergência apenas se um caso extremo não concluir (telemetria exposta p/ testes!)
      if (!goalScored && f === totalFrames - 25) {
        usedTeleportFallback = true;
        ball.x = PITCH_W + 0.35;
        ball.y = GOAL_CENTER_Y + goalCornerSign * 1.4;
        ball.z = 0.65;
        ball.vx = 5.2; ball.vy = 0; ball.vz = 0;
        goalScored = true;
        goalTime = t;
        phases.push({ label: "Gol!", t });
      }

      // Compacta frame
      const pData = new Array(22);
      for (let i = 0; i < 11; i++) {
        const a = attAgents[i];
        pData[i] = [a.x, a.y, a.heading];
      }
      for (let i = 0; i < 11; i++) {
        const d = defAgents[i];
        pData[11 + i] = [d.x, d.y, d.heading];
      }

      frames[f] = {
        t,
        p: pData,
        bx: ball.x,
        by: ball.y,
        bz: ball.z,
        carrier: ball.carrier ? (ball.carrier.side === "att" ? ball.carrier.idx : 11 + ball.carrier.idx) : (shotDone ? finalShooter.idx : -1),
        postPulse: postHitState.pulse,
        goal: goalScored,
        net: netNodes.slice(),
      };
    }

    const rosterMeta = attAgents.concat(defAgents).map(ag => ({
      side: ag.side,
      num: ag.num,
      name: ag.name,
      pos: ag.pos,
      colors: ag.side === "att" ? attColors : defColors,
    }));

    // Validação geométrica da linha de impedimento (penúltimo defensor) e bloco compacto (6–8 atrás da bola)
    const outcome = String(safeSeed.outcome || (arch === "DISALLOWED_OFFSIDE" ? "DISALLOWED_OFFSIDE" : "GOAL")).toUpperCase();
    const shotFrameIdx = Math.min(frames.length - 1, Math.max(0, Math.floor((goalTime - 0.55) * FPS)));
    const refFrame = frames[shotFrameIdx] || frames[frames.length - 1];
    const defXs = [];
    for (let i = 11; i < 22; i++) {
      defXs.push(refFrame.p[i][0]);
    }
    defXs.sort((a, b) => b - a);
    const penultimateDefX = defXs.length >= 2 ? defXs[1] : (PITCH_W - 16);
    const offsideLineX = Number(Math.max(penultimateDefX, refFrame.bx).toFixed(2));
    const behindBallCount = defXs.filter(x => x >= refFrame.bx - 3.5).length;

    return {
      fps: FPS,
      durationSec: totalDuration,
      frames,
      phases: phases.sort((a, b) => a.t - b.t),
      meta: {
        archetype: arch,
        archetypeLabel: ARCHETYPE_LABELS[arch] || arch,
        outcome,
        offsideLineX,
        compactBlockCount: behindBallCount,
        scoringTeamName: attIsHome ? (safeSeed.homeTeam || "Mandante") : (safeSeed.awayTeam || "Visitante"),
        scorerName: safeSeed.scorerName || scorer.name,
        assisterName: safeSeed.assisterName || "",
        minute: safeSeed.minute || 0,
        stoppage: safeSeed.stoppage || 0,
        scoreAfter: safeSeed.scoreAfter || "",
        homeTeam: safeSeed.homeTeam || "Mandante",
        awayTeam: safeSeed.awayTeam || "Visitante",
        roster: rosterMeta,
        finishStyle: causal.finishStyle,
        extraPass: causal.extraPass,
        defBehavior: causal.defBehavior,
        distAtShot,
        usedTeleportFallback,
        hadFeint,
        hadDuel,
        minDefCarrierDist: minDefCarrierDist < 900 ? Number(minDefCarrierDist.toFixed(2)) : 9.99,
        scoringSide: attIsHome ? "home" : "away",
        compName: safeSeed.compName || safeSeed.competition || "",
      },
      goalTime,
    };
  }

  global.PITCH_CONSTANTS_V91 = { PITCH_W, PITCH_H, GOAL_Y_MIN, GOAL_Y_MAX, GOAL_CENTER_Y, GOAL_DEPTH, ARCHETYPE_LABELS };
  global.simulateGoalReplay = simulateGoalReplay;
})(typeof window !== "undefined" ? window : globalThis);
