"""Simulador Minuto a Minuto v9.1 — Processo de Poisson Não-Homogêneo ("Visão de Camarote").

Características:
- Preserva a calibração analítica de Dixon-Coles (α=0,030, ρ=-0,10) via curva temporal
  empírica normalizada w(t) + acoplamento dinâmico de estado de placar;
- Crescimento realista de intensidade nos finais de cada tempo (40'–45'+ e 75'–90'+);
- Ajustes ao vivo: exposição pós-65', expulsões, ajuste tático no intervalo (46') por g + O,
  e oscilação emocional (tilt ~10 min) sob alta pressão Pm >= 0,70 ou protesto da torcida;
- Geração de `GoalReplaySeed` compacto (~400–550 bytes) para cada gol com os 7 arquétipos;
- Momentum[1..90], pulso do estádio, notas ao vivo e resumo executivo de intervalo (45').
"""

from __future__ import annotations

import random
from typing import Any

from . import data, psychometrics, torcida


GOAL_ARCHETYPES = (
    "COUNTER_ATTACK",
    "TIKI_TAKA_THROUGH_BALL",
    "WING_CROSS",
    "LONG_SHOT",
    "SET_PIECE_CORNER",
    "BUILDUP_ERROR_PRESS",
    "PENALTY",
)

ARCHETYPE_LABELS_PT = {
    "COUNTER_ATTACK": "Contra-Ataque",
    "TIKI_TAKA_THROUGH_BALL": "Tabela / Infiltração",
    "WING_CROSS": "Jogada pela Ponta & Cruzamento",
    "LONG_SHOT": "Chute de Longa Distância",
    "SET_PIECE_CORNER": "Escanteio / Bola Parada",
    "BUILDUP_ERROR_PRESS": "Erro na Saída sob Pressão",
    "PENALTY": "Pênalti",
}


def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def temporal_weights(stoppage_1h: int, stoppage_2h: int) -> list[tuple[int, int, float]]:
    """Retorna lista (minuto, acrescimo, peso_normalizado) cobrindo 1..45+ e 46..90+."""
    raw: list[tuple[int, int, float]] = []
    for t in range(1, 46):
        if t <= 15:
            w = 0.78 + (t - 1) * 0.010
        elif t <= 39:
            w = 0.94 + (t - 15) * 0.008
        else:
            w = 1.24 + (t - 39) * 0.042
        raw.append((t, 0, w))
    for s in range(1, stoppage_1h + 1):
        raw.append((45, s, 1.48))

    for t in range(46, 91):
        if t <= 60:
            w = 0.96 + (t - 46) * 0.009
        elif t <= 74:
            w = 1.09 + (t - 60) * 0.012
        else:
            w = 1.30 + (t - 74) * 0.020
        raw.append((t, 0, w))
    for s in range(1, stoppage_2h + 1):
        raw.append((90, s, 1.62))

    total = sum(x[2] for x in raw)
    return [(m, s, w / total) for m, s, w in raw]


def _pick_archetype(
    rng: random.Random,
    style: str,
    def_xi: list[list[Any]],
    match_pressure: float,
    force_penalty: bool = False,
    prev_archetype: str | None = None,
) -> str:
    if force_penalty:
        return "PENALTY"

    weights: dict[str, float] = {
        "COUNTER_ATTACK": 21.0,
        "TIKI_TAKA_THROUGH_BALL": 22.0,
        "WING_CROSS": 23.0,
        "LONG_SHOT": 15.0,
        "SET_PIECE_CORNER": 14.0,
        "BUILDUP_ERROR_PRESS": 2.5,
        "PENALTY": 7.5,
    }
    if style == "posse":
        weights["TIKI_TAKA_THROUGH_BALL"] += 15.0
        weights["WING_CROSS"] += 5.0
        weights["LONG_SHOT"] += 4.0
    elif style == "pressao_alta":
        weights["COUNTER_ATTACK"] += 8.0
        weights["TIKI_TAKA_THROUGH_BALL"] += 6.0
        weights["WING_CROSS"] += 4.0
        weights["BUILDUP_ERROR_PRESS"] += 2.0
    elif style in ("transicao_rapida", "contra_ataque"):
        weights["COUNTER_ATTACK"] += 20.0
        weights["WING_CROSS"] += 5.0
        weights["TIKI_TAKA_THROUGH_BALL"] -= 4.0
    elif style in ("jogo_direto", "bloco_baixo"):
        weights["WING_CROSS"] += 11.0
        weights["SET_PIECE_CORNER"] += 12.0
        weights["LONG_SHOT"] += 5.0

    # Psicologia v9.0: erro na saída sobe apenas sob alta pressão + marcação alta + defensor tenso (N >= 65)
    def_backs = [p for p in def_xi if p[2] in ("ZAG", "VOL", "LD", "LE")]
    max_def_n = max((p[9] for p in def_backs), default=45)
    if style == "pressao_alta" and match_pressure >= 0.70 and max_def_n >= 65:
        weights["BUILDUP_ERROR_PRESS"] += 4.5
    elif match_pressure >= 0.70 and max_def_n >= 72:
        weights["BUILDUP_ERROR_PRESS"] += 2.5

    # Garante teto estrutural de ~5%-8% para BUILDUP_ERROR_PRESS
    other_sum = sum(v for k, v in weights.items() if k != "BUILDUP_ERROR_PRESS")
    weights["BUILDUP_ERROR_PRESS"] = min(weights["BUILDUP_ERROR_PRESS"], other_sum * 0.075)

    if prev_archetype and prev_archetype in weights:
        weights[prev_archetype] = max(0.8, weights[prev_archetype] * 0.25)

    keys = list(weights.keys())
    vals = [max(0.8, weights[k]) for k in keys]
    return rng.choices(keys, weights=vals, k=1)[0]


def _pick_scorer_and_assister_idx(
    rng: random.Random,
    xi: list[list[Any]],
    archetype: str,
) -> tuple[int, int]:
    """Escolhe índices (0..10) do autor do gol e do garçom conforme arquétipo, posição e OVR."""
    outfield = list(range(1, min(11, len(xi))))
    if not outfield:
        return 0, 0

    if archetype == "PENALTY":
        scorer_idx = max(
            outfield,
            key=lambda i: xi[i][3] + (6 if xi[i][2] == "ATA" else 3 if xi[i][2] == "MEI" else 0),
        )
        other = [i for i in outfield if i != scorer_idx]
        return scorer_idx, (rng.choice(other) if other else scorer_idx)

    s_weights = []
    for i in outfield:
        _, _, pos, ovr, g_t, o_t, c_t, _, _, _ = xi[i]
        base = max(1.0, (ovr - 52) * 1.1)
        if archetype == "SET_PIECE_CORNER":
            pm = 2.8 if pos == "ZAG" else (2.4 if pos == "ATA" else 0.7)
        elif archetype == "LONG_SHOT":
            pm = 2.6 if pos == "MEI" else (1.9 if pos in ("ATA", "VOL") else 0.5)
        elif archetype == "WING_CROSS":
            pm = 3.2 if pos == "ATA" else (1.5 if pos == "MEI" else 0.4)
        else:
            pm = 3.3 if pos == "ATA" else (1.7 if pos == "MEI" else (0.75 if pos == "VOL" else 0.35))
        psy = 1.0 + (c_t - 55) * 0.004 + (g_t - 55) * 0.004 + (o_t - 55) * 0.002
        s_weights.append(max(0.2, base * pm * psy))

    scorer_idx = rng.choices(outfield, weights=s_weights, k=1)[0]
    cand_a = [i for i in outfield if i != scorer_idx]
    if not cand_a:
        return scorer_idx, scorer_idx

    a_weights = []
    for i in cand_a:
        _, _, pos, ovr, g_t, _, _, _, a_t, _ = xi[i]
        if archetype == "WING_CROSS":
            pm = 3.0 if pos in ("LD", "LE") else (2.0 if pos in ("ATA", "MEI") else 0.6)
        elif archetype == "SET_PIECE_CORNER":
            pm = 3.0 if pos in ("MEI", "LE", "LD") else 0.9
        else:
            pm = 2.5 if pos in ("MEI", "ATA") else (1.5 if pos in ("VOL", "LD", "LE") else 0.4)
        psy = 1.0 + (a_t - 55) * 0.006 + (g_t - 55) * 0.005
        a_weights.append(max(0.2, pm * psy * max(0.8, (ovr - 50) / 20.0)))

    assister_idx = rng.choices(cand_a, weights=a_weights, k=1)[0]
    return scorer_idx, assister_idx


def _compute_crowd_pulse(base_torcida: int, is_spfc_home: bool, score_diff_home: int, home_factor_mod: float) -> str:
    if is_spfc_home:
        eff = base_torcida + score_diff_home * 16 + home_factor_mod * 7
        if eff >= 76:
            return "Euforia"
        if eff >= 58:
            return "Apoio"
        if eff >= 44:
            return "Tensão"
        if eff >= 30:
            return "Impaciência"
        return "Protesto"
    # Jogo fora: torcida rival reage contra ou a favor do SPFC
    eff = 55 - score_diff_home * 14
    if eff >= 75:
        return "Pressão Rival"
    if eff >= 55:
        return "Apoio Local"
    if eff >= 40:
        return "Tensão"
    return "Silêncio Local"


def _fmt_clock(minute: int, stoppage: int) -> str:
    return f"{minute}'+{stoppage}" if stoppage > 0 else f"{minute}'"


def _generate_halftime_brief(
    state: dict,
    fixture: dict,
    sp_goals: int,
    opp_goals: int,
    avg_mom_sp: float,
    lineup: list[dict],
    sp_ratings_live: dict[int, float],
    match_pressure: float,
    ref_err_1h: bool,
    crowd_pulse_1h: str,
) -> dict[str, str]:
    exec_fut = next((e for e in state["politics"].get("executives", []) if e["role"] == "futebol"), None)
    sender = f"{exec_fut['name']} • Dir. de Futebol" if exec_fut else "Chefe de Gabinete • Camarote"

    # Linha 1: leitura do placar / domínio territorial
    if sp_goals > opp_goals:
        line1 = f"Intervalo favorável ({sp_goals}×{opp_goals}), mas precisamos gerir o espaço nas costas após os 65'."
    elif sp_goals < opp_goals:
        line1 = f"Desvantagem no placar ({sp_goals}×{opp_goals}); comissão avalia ajuste tático para acelerar a reação."
    elif avg_mom_sp >= 8:
        line1 = f"Empate ({sp_goals}×{opp_goals}) com domínio territorial nosso — falta calma na definição."
    elif avg_mom_sp <= -8:
        line1 = f"Empate sofrido ({sp_goals}×{opp_goals}); adversário empurrou nossa linha para trás nos últimos 15'."
    else:
        line1 = f"Primeiro tempo equilibrado ({sp_goals}×{opp_goals}) e truncado no meio-campo."

    # Linha 2: diagnóstico de elenco / pressão / arbitragem
    low_p = min(lineup, key=lambda p: sp_ratings_live.get(p["id"], 6.5)) if lineup else None
    high_n_p = next(
        (p for p in lineup if (p.get("traits") or {}).get("N", 45) >= 64 and sp_ratings_live.get(p["id"], 6.5) < 6.4),
        None,
    )
    tired_p = min(lineup, key=lambda p: p.get("fitness", 80)) if lineup else None
    if ref_err_1h:
        line2 = "Arbitragem já gerou lance capital contestado; departamento jurídico está coletando imagens no camarote."
    elif high_n_p and (match_pressure >= 0.65 or crowd_pulse_1h in ("Impaciência", "Protesto")):
        short_n = psychometrics.short_player_name(high_n_p["name"])
        line2 = f"Atenção: {short_n} sente o peso da arquibancada/pressão ({sp_ratings_live.get(high_n_p['id'], 6.0):.1f})."
    elif tired_p and tired_p.get("fitness", 85) < 68:
        short_t = psychometrics.short_player_name(tired_p["name"])
        line2 = f"DM sinaliza desgaste em {short_t} ({tired_p['fitness']}% físico); risco muscular sobe no fim."
    elif low_p and sp_ratings_live.get(low_p["id"], 6.5) < 5.9:
        short_l = psychometrics.short_player_name(low_p["name"])
        line2 = f"Rendimento abaixo do esperado de {short_l} ({sp_ratings_live.get(low_p['id'], 5.8):.1f}); monitorar troca."
    else:
        line2 = f"Pulso do estádio: {crowd_pulse_1h} • Intensidade física dentro do planejado pela fisiologia."

    return {"sender": sender, "line1": line1, "line2": line2}


def simulate_match_minute_by_minute(
    state: dict,
    fixture: dict,
    model: dict,
    ref_eval: dict,
    match_id: int = 1,
    rng_seed: int | None = None,
    apply_calibration: bool = True,
) -> dict[str, Any]:
    """Simula uma partida completa minuto a minuto (90' + acréscimos) coerente com Dixon-Coles."""
    rng = random.Random(rng_seed) if rng_seed is not None else random.Random()
    fb = state["football"]
    coach = fb.get("coach", {})
    lineup = model["lineup"]
    plan = model["plan"]
    opp_name = fixture["opp"]
    home = bool(fixture.get("home", True))
    is_derby = opp_name in data.RIVAIS
    home_team = "São Paulo" if home else opp_name
    away_team = opp_name if home else "São Paulo"

    opp_club = fb.get("clubs", {}).get(opp_name) or {
        "name": opp_name,
        "overall": fixture.get("opp_str", 68),
        "style": (model.get("opp_metrics") or {}).get("style", "equilibrado"),
        "coach_tatica": fixture.get("opp_str", 68),
        "coach_adaptability": 58,
        "key_players": [],
    }
    opp_style = str(opp_club.get("style", (model.get("opp_metrics") or {}).get("style", "equilibrado")))
    sp_style = str(plan.get("style", "equilibrado"))
    sp_formation = str(plan.get("formation", "4-2-3-1"))

    sp_xi = psychometrics.build_compact_xi(lineup, plan.get("slots"))
    opp_xi, opp_players, opp_formation = psychometrics.build_opponent_compact_xi(opp_name, opp_club)

    home_colors, away_colors = psychometrics.resolve_match_kit_colors(home_team, away_team)
    home_xi = sp_xi if home else opp_xi
    away_xi = opp_xi if home else sp_xi
    home_form = sp_formation if home else opp_formation
    away_form = opp_formation if home else sp_formation
    home_style = sp_style if home else opp_style
    away_style = opp_style if home else sp_style

    match_pressure = psychometrics.compute_match_pressure(state, fixture)
    base_torcida = int(state.get("metrics", {}).get("torcida", 58))
    home_factor_mod, _ = torcida.compute_home_factor_mod(state)

    lam_sp_base = float(model.get("lambda_sp", 1.25))
    lam_opp_base = float(model.get("lambda_opp", 1.25))

    # Se o árbitro já decidiu um lance capital, agenda em minuto determinístico
    ref_tl = ref_eval.get("timeline_event")
    ref_event_min = int(ref_tl["min"]) if ref_tl else -1
    ref_goal_opp = int(ref_eval.get("goal_delta_opp", 0)) > 0
    ref_red_sp = int(ref_eval.get("extra_red_sp", 0)) > 0
    ref_err_1h = bool(ref_tl and ref_eval.get("error_against_spfc") and ref_event_min <= 45)
    ref_card_mult = float(next(
        (r.get("card_tendency", 1.0) for r in fb.get("refereeing", {}).get("referees", []) if r["id"] == ref_eval.get("referee_id")),
        1.0,
    ))

    # Fator de normalização para alinhar médias Monte Carlo ao λ de Dixon-Coles
    # considerando acoplamento de placar, expulsões, ajuste de intervalo e tilt
    rate_norm = 0.90 if apply_calibration else 1.0

    # Se houver pênalti polêmico do árbitro, reserva ~1 gol esperado do adversário para não inflar média
    if ref_goal_opp:
        lam_opp_base = max(0.25, lam_opp_base * 0.72)

    stoppage_1h = rng.randint(1, 3)
    stoppage_2h = rng.randint(3, 6)
    schedule = temporal_weights(stoppage_1h, stoppage_2h)

    sp_goals = 0
    opp_goals = 0
    sp_shots = opp_shots = 0
    sp_sot = opp_sot = 0
    sp_xg = opp_xg = 0.0
    sp_corners = opp_corners = 0
    sp_tackles = opp_tackles = 0
    sp_yellow = opp_yellow = 0
    sp_red = opp_red = 0
    sp_fouls = opp_fouls = 0

    sp_tilt_left = 0
    opp_tilt_left = 0
    sp_ht_mult = 1.0
    opp_ht_mult = 1.0

    sp_has_high_n = any((p.get("traits") or {}).get("N", 45) >= 65 for p in lineup)
    opp_has_high_n = any(t[9] >= 65 for t in opp_xi)

    momentum: list[int] = [0] * 90
    events: list[dict[str, Any]] = []
    goals_replays: list[dict[str, Any]] = []
    player_goals: dict[int, int] = {}
    player_assists: dict[int, int] = {}
    player_cards: dict[int, str] = {}
    player_live_r: dict[int, float] = {p["id"]: 6.5 for p in lineup}
    live_ratings_snapshots: dict[str, list[dict[str, Any]]] = {}
    crowd_pulse_by_phase: dict[str, str] = {}
    halftime_brief: dict[str, str] | None = None
    ref_tl_emitted = False
    last_archetype: str | None = None

    # Base de posse territorial vinda do meio-campo e estilo
    mid_sp = float(model.get("mid", 70.0))
    opp_mid_est = float(fixture.get("opp_str", 68.0))
    base_poss_sp = _clamp(
        50.0 + (mid_sp - opp_mid_est) * 0.8 + (5.0 if sp_style == "posse" else -4.0 if sp_style in ("contra_ataque", "bloco_baixo") else 0.0),
        32.0, 69.0,
    )
    poss_sum_sp = 0.0
    ticks_counted = 0

    coach_tr = coach.get("traits") or psychometrics.generate_coach_traits(coach)
    coach_g = int(coach_tr.get("g", coach.get("tatica", 70)))
    coach_o = int(coach_tr.get("O", coach.get("adaptability", 60)))

    def _emit_goal(scoring_is_sp: bool, m: int, st: int, force_pen: bool = False, extra_note: str = "") -> dict[str, Any]:
        nonlocal sp_goals, opp_goals, sp_shots, opp_shots, sp_sot, opp_sot, sp_xg, opp_xg
        nonlocal sp_tilt_left, opp_tilt_left, last_archetype

        att_xi = sp_xi if scoring_is_sp else opp_xi
        def_xi = opp_xi if scoring_is_sp else sp_xi
        att_style = sp_style if scoring_is_sp else opp_style
        arch = _pick_archetype(rng, att_style, def_xi, match_pressure, force_penalty=force_pen, prev_archetype=last_archetype)
        last_archetype = arch
        s_idx, a_idx = _pick_scorer_and_assister_idx(rng, att_xi, arch)

        if scoring_is_sp:
            sp_goals += 1
            sp_shots += 1
            sp_sot += 1
            xg_add = 0.76 if arch == "PENALTY" else (0.09 if arch == "LONG_SHOT" else rng.uniform(0.24, 0.44))
            sp_xg += xg_add
            sc_p = lineup[s_idx] if s_idx < len(lineup) else lineup[0]
            as_p = lineup[a_idx] if a_idx < len(lineup) else lineup[0]
            player_goals[sc_p["id"]] = player_goals.get(sc_p["id"], 0) + 1
            if arch != "PENALTY" and as_p["id"] != sc_p["id"]:
                player_assists[as_p["id"]] = player_assists.get(as_p["id"], 0) + 1
                player_live_r[as_p["id"]] = _clamp(player_live_r[as_p["id"]] + 0.55, 4.8, 9.6)
            player_live_r[sc_p["id"]] = _clamp(player_live_r[sc_p["id"]] + 1.05, 4.8, 9.6)
            scorer_name = sc_p["name"]
            assister_name = as_p["name"] if arch != "PENALTY" and a_idx != s_idx else ""
            scorer_id = sc_p["id"]
            scoring_team_key = "home" if home else "away"
        else:
            opp_goals += 1
            opp_shots += 1
            opp_sot += 1
            xg_add = 0.76 if arch == "PENALTY" else (0.09 if arch == "LONG_SHOT" else rng.uniform(0.24, 0.44))
            opp_xg += xg_add
            scorer_name = opp_players[s_idx]["name"] if s_idx < len(opp_players) else f"Atacante ({opp_name})"
            assister_name = opp_players[a_idx]["name"] if (arch != "PENALTY" and a_idx != s_idx and a_idx < len(opp_players)) else ""
            scorer_id = -(s_idx + 1)
            scoring_team_key = "away" if home else "home"
            # Impacto leve em defensores/goleiro do SPFC
            for p_d in lineup:
                if p_d["pos"] in ("GOL", "ZAG"):
                    player_live_r[p_d["id"]] = _clamp(player_live_r[p_d["id"]] - 0.25, 4.8, 9.6)

        hg_now = sp_goals if home else opp_goals
        ag_now = opp_goals if home else sp_goals
        score_after = f"{hg_now}-{ag_now}"
        rid = f"g_{match_id}_{len(goals_replays) + 1}"

        # Checa tilt emocional no time que sofreu o gol (~10 min)
        pulse_now = _compute_crowd_pulse(base_torcida, home, hg_now - ag_now, home_factor_mod)
        if not scoring_is_sp and sp_has_high_n and (match_pressure >= 0.70 or (home and pulse_now == "Protesto")):
            sp_tilt_left = 10
            for p_t in lineup:
                if (p_t.get("traits") or {}).get("N", 45) >= 65:
                    player_live_r[p_t["id"]] = _clamp(player_live_r[p_t["id"]] - 0.28, 4.8, 9.6)
        elif scoring_is_sp and opp_has_high_n and match_pressure >= 0.70:
            opp_tilt_left = 10

        seed_obj = {
            "id": rid,
            "seed": rng.randint(100000, 999999999),
            "match_id": match_id,
            "date": state.get("date", ""),
            "comp_name": fixture.get("comp_name", ""),
            "minute": m,
            "stoppage": st,
            "archetype": arch,
            "scoringTeam": scoring_team_key,
            "homeTeam": home_team,
            "awayTeam": away_team,
            "scoreAfter": score_after,
            "matchPressure": match_pressure,
            "homeFormation": home_form,
            "awayFormation": away_form,
            "homeStyle": home_style,
            "awayStyle": away_style,
            "homeColors": home_colors,
            "awayColors": away_colors,
            "scorerIdx": s_idx,
            "assisterIdx": a_idx,
            "scorerId": scorer_id,
            "scorerName": scorer_name,
            "assisterName": assister_name,
            "homeXI": home_xi,
            "awayXI": away_xi,
        }
        goals_replays.append(seed_obj)

        arch_lbl = ARCHETYPE_LABELS_PT.get(arch, arch)
        if scoring_is_sp:
            as_txt = f" (passe de {psychometrics.short_player_name(assister_name)})" if assister_name else ""
            txt = f"GOL DO SÃO PAULO! {scorer_name}{as_txt} — {arch_lbl}."
        else:
            txt = f"Gol do {opp_name}! {scorer_name} — {arch_lbl}."
        if extra_note:
            txt += f" {extra_note}"

        events.append({
            "min": m,
            "stoppage": st,
            "team": "SPFC" if scoring_is_sp else "OPP",
            "type": "gol",
            "text": txt,
            "replay_id": rid,
            "archetype": arch,
            "score_after": score_after,
        })
        return seed_obj

    def _snapshot_ratings(label: str) -> None:
        live_ratings_snapshots[label] = [
            {
                "id": p["id"],
                "name": psychometrics.short_player_name(p["name"]),
                "pos": p["pos"],
                "rating": round(player_live_r[p["id"]], 1),
                "goals": player_goals.get(p["id"], 0),
                "assists": player_assists.get(p["id"], 0),
                "card": player_cards.get(p["id"]),
            }
            for p in lineup
        ]

    # Simulação principal minuto a minuto
    for m, st, w_t in schedule:
        ticks_counted += 1

        # Ajuste tático no intervalo (46')
        if m == 46 and st == 0:
            avg_1h_sp = sum(momentum[:45]) / 45.0
            if not home:
                avg_1h_sp = -avg_1h_sp
            if sp_goals < opp_goals or avg_1h_sp < -12:
                adj_prob = _clamp(0.24 + (coach_g - 60) * 0.008 + (coach_o - 55) * 0.006, 0.16, 0.84)
                if rng.random() < adj_prob:
                    sp_ht_mult = 1.13
                    opp_ht_mult = 0.92
                    events.append({
                        "min": 46, "stoppage": 0, "team": "SPFC", "type": "ajuste_tatico",
                        "text": f"Ajuste tático de {coach.get('name', 'treinador')} no intervalo melhora a ocupação de espaços do São Paulo.",
                    })
            if opp_goals < sp_goals or avg_1h_sp > 12:
                opp_g = int(opp_club.get("coach_tatica", 68))
                opp_o = int(opp_club.get("coach_adaptability", 58))
                adj_opp_prob = _clamp(0.22 + (opp_g - 60) * 0.007 + (opp_o - 55) * 0.005, 0.15, 0.78)
                if rng.random() < adj_opp_prob:
                    opp_ht_mult = max(opp_ht_mult, 1.11)
                    sp_ht_mult = min(sp_ht_mult, 0.95)
                    events.append({
                        "min": 46, "stoppage": 0, "team": "OPP", "type": "ajuste_tatico",
                        "text": f"{opp_name} ajusta a marcação no vestiário para tentar equilibrar o segundo tempo.",
                    })

        # Decai tilt emocional
        sp_tilt_att = 1.0
        opp_tilt_att = 1.0
        if sp_tilt_left > 0:
            sp_tilt_left -= 1
            sp_tilt_att = 0.92
            opp_tilt_att *= 1.14
        if opp_tilt_left > 0:
            opp_tilt_left -= 1
            opp_tilt_att *= 0.92
            sp_tilt_att *= 1.14

        # Acoplamento dinâmico Dixon-Coles (placares baixos + exposição > 65')
        diff_sp = sp_goals - opp_goals
        state_sp = state_opp = 1.0
        if sp_goals == 0 and opp_goals == 0 and m < 65:
            state_sp = state_opp = 0.94
        elif diff_sp == -1:
            state_sp = 1.24 if m > 65 else 1.10
            state_opp = 1.16 if m > 65 else 1.03
        elif diff_sp == 1:
            state_sp = 1.16 if m > 65 else 1.03
            state_opp = 1.24 if m > 65 else 1.10
        elif diff_sp <= -2 and m > 65:
            state_sp = 1.22
            state_opp = 1.14
        elif diff_sp >= 2 and m > 65:
            state_sp = 1.14
            state_opp = 1.22

        # Efeito imediato de cartões vermelhos
        red_sp_att = 0.72 ** sp_red
        red_sp_def = 1.32 ** sp_red
        red_opp_att = 0.72 ** opp_red
        red_opp_def = 1.32 ** opp_red

        p_sp = _clamp(lam_sp_base * w_t * rate_norm * state_sp * sp_ht_mult * sp_tilt_att * red_sp_att * red_opp_def, 0.0, 0.22)
        p_opp = _clamp(lam_opp_base * w_t * rate_norm * state_opp * opp_ht_mult * opp_tilt_att * red_opp_att * red_sp_def, 0.0, 0.22)

        # Evento capital de arbitragem exatamente no seu minuto
        if not ref_tl_emitted and ref_tl and m == ref_event_min and st == 0:
            ref_tl_emitted = True
            if ref_goal_opp:
                _emit_goal(False, m, st, force_pen=True, extra_note=f"({ref_eval.get('name', 'Árbitro')}: pênalti contestado)")
            if ref_red_sp:
                sp_red += 1
                rp = rng.choice(lineup)
                player_cards[rp["id"]] = "V"
                player_live_r[rp["id"]] = _clamp(player_live_r[rp["id"]] - 1.25, 4.8, 9.6)
            events.append({**ref_tl, "stoppage": st})
            # Pulso negativo no momentum SPFC
            if m <= 90:
                delta_ref = -48 if ref_eval.get("error_against_spfc") else 36
                momentum[m - 1] = int(_clamp(momentum[m - 1] + (delta_ref if home else -delta_ref), -100, 100))

        # Gols no minuto (Processo de Poisson Bernoulli fino)
        goal_this_min_sp = rng.random() < p_sp
        goal_this_min_opp = rng.random() < p_opp
        if goal_this_min_sp:
            _emit_goal(True, m, st)
        if goal_this_min_opp and not (goal_this_min_sp and rng.random() < 0.75):
            _emit_goal(False, m, st)

        # Posse instantânea e Momentum (referência: positivo = mandante, negativo = visitante)
        ratio_sp = p_sp / max(1e-6, p_sp + p_opp)
        poss_sp_t = _clamp(base_poss_sp + (ratio_sp - 0.5) * 18.0 + rng.uniform(-7.0, 7.0), 22.0, 78.0)
        poss_sum_sp += poss_sp_t
        if st == 0 and 1 <= m <= 90:
            edge_sp = (poss_sp_t - 50.0) * 1.9 + (16.0 if goal_this_min_sp else 0.0) - (16.0 if goal_this_min_opp else 0.0)
            edge_sp += rng.uniform(-22.0, 22.0)
            if sp_tilt_left > 0:
                edge_sp -= 14.0
            if opp_tilt_left > 0:
                edge_sp += 14.0
            # Suavização leve com minuto anterior para ondas orgânicas
            prev_m = momentum[m - 2] if m >= 2 else 0
            cur_home_edge = edge_sp if home else -edge_sp
            momentum[m - 1] = int(_clamp(prev_m * 0.36 + cur_home_edge * 0.64, -100, 100))

        # Micro-eventos (finalizações, defesas, escanteios, faltas, cartões)
        if not goal_this_min_sp and rng.random() < _clamp(p_sp * 6.8 + 0.055, 0.04, 0.28):
            sp_shots += 1
            on_t = rng.random() < 0.38
            sp_xg += rng.uniform(0.03, 0.14) if on_t else rng.uniform(0.01, 0.06)
            if on_t:
                sp_sot += 1
                if rng.random() < 0.42:
                    p_ch = rng.choice([p for p in lineup if p["pos"] in ("ATA", "MEI", "VOL")] or lineup)
                    player_live_r[p_ch["id"]] = _clamp(player_live_r[p_ch["id"]] + 0.08, 4.8, 9.6)
                    events.append({
                        "min": m, "stoppage": st, "team": "SPFC", "type": "chance",
                        "text": f"Grande chance tricolor: {p_ch['name']} finaliza e obriga boa defesa do goleiro!",
                    })
            elif rng.random() < 0.36:
                sp_corners += 1

        if not goal_this_min_opp and rng.random() < _clamp(p_opp * 6.8 + 0.055, 0.04, 0.28):
            opp_shots += 1
            on_t = rng.random() < 0.36
            opp_xg += rng.uniform(0.03, 0.14) if on_t else rng.uniform(0.01, 0.06)
            if on_t:
                opp_sot += 1
                gk_p = next((p for p in lineup if p["pos"] == "GOL"), lineup[0])
                if rng.random() < 0.40:
                    player_live_r[gk_p["id"]] = _clamp(player_live_r[gk_p["id"]] + 0.14, 4.8, 9.6)
                    events.append({
                        "min": m, "stoppage": st, "team": "OPP", "type": "defesa",
                        "text": f"Defesa segura de {gk_p['name']} evitando o gol do {opp_name}.",
                    })
            elif rng.random() < 0.36:
                opp_corners += 1

        if rng.random() < 0.20:
            sp_tackles += 1
        if rng.random() < 0.20:
            opp_tackles += 1

        # Cartões amarelos / vermelhos naturais
        if rng.random() < 0.021 * ref_card_mult and sp_yellow < 5:
            sp_yellow += 1
            sp_fouls += 1
            cp = rng.choice(lineup)
            if player_cards.get(cp["id"]) != "V":
                player_cards[cp["id"]] = "A"
            player_live_r[cp["id"]] = _clamp(player_live_r[cp["id"]] - 0.18, 4.8, 9.6)
            events.append({
                "min": m, "stoppage": st, "team": "SPFC", "type": "cartao",
                "text": f"Cartão amarelo para {cp['name']} (São Paulo).",
            })
        elif rng.random() < 0.024 * ref_card_mult and opp_yellow < 6:
            opp_yellow += 1
            opp_fouls += 1
            if rng.random() < 0.45:
                events.append({
                    "min": m, "stoppage": st, "team": "OPP", "type": "cartao",
                    "text": f"Cartão amarelo para jogador do {opp_name}.",
                })

        if sp_red == 0 and m >= 25 and rng.random() < 0.0007 * ref_card_mult:
            sp_red += 1
            rp = rng.choice(lineup)
            player_cards[rp["id"]] = "V"
            player_live_r[rp["id"]] = _clamp(player_live_r[rp["id"]] - 1.2, 4.8, 9.6)
            events.append({
                "min": m, "stoppage": st, "team": "SPFC", "type": "expulsao",
                "text": f"EXPULSÃO! {rp['name']} (São Paulo) leva cartão vermelho!",
            })
        elif opp_red == 0 and m >= 25 and rng.random() < 0.00085 * ref_card_mult:
            opp_red += 1
            events.append({
                "min": m, "stoppage": st, "team": "OPP", "type": "expulsao",
                "text": f"EXPULSÃO! Atleta do {opp_name} recebe cartão vermelho.",
            })

        # Snapshots de notas ao vivo e pulso do estádio
        if st == 0 and m in (15, 30, 60, 75, 90):
            _snapshot_ratings(str(m))
            hg_now = sp_goals if home else opp_goals
            ag_now = opp_goals if home else sp_goals
            crowd_pulse_by_phase[str(m)] = _compute_crowd_pulse(base_torcida, home, hg_now - ag_now, home_factor_mod)
        if m == 45 and st == stoppage_1h:
            _snapshot_ratings("45")
            hg_now = sp_goals if home else opp_goals
            ag_now = opp_goals if home else sp_goals
            crowd_pulse_by_phase["45"] = _compute_crowd_pulse(base_torcida, home, hg_now - ag_now, home_factor_mod)
            avg_1h = sum(momentum[:45]) / 45.0
            if not home:
                avg_1h = -avg_1h
            halftime_brief = _generate_halftime_brief(
                state, fixture, sp_goals, opp_goals, avg_1h, lineup,
                player_live_r, match_pressure, ref_err_1h, crowd_pulse_by_phase["45"],
            )

    # Garante emissão de lance capital caso o minuto sorteado não tenha casado
    if not ref_tl_emitted and ref_tl:
        if ref_goal_opp:
            _emit_goal(False, 78, 0, force_pen=True, extra_note=f"({ref_eval.get('name', 'Árbitro')}: pênalti contestado)")
        events.append({**ref_tl, "stoppage": 0})

    # Disputa de pênaltis em mata-mata empatado
    penalties = None
    penalty_kicks: list[dict[str, Any]] = []
    if fixture.get("knockout") and sp_goals == opp_goals:
        sp_pen = opp_pen = 0
        sp_kickers = [p["name"] for p in sorted(lineup, key=lambda x: x["ovr"], reverse=True)[:7]]
        opp_kickers = [op["name"] for op in opp_players[:7]] or [f"Cobrador {i}" for i in range(1, 8)]
        for r_idx in range(1, 6):
            sp_ok = rng.random() < 0.78
            if sp_ok:
                sp_pen += 1
            h_sc, a_sc = (sp_pen, opp_pen) if home else (opp_pen, sp_pen)
            penalty_kicks.append({
                "round": r_idx, "team": "SPFC", "kicker": sp_kickers[(r_idx - 1) % len(sp_kickers)],
                "scored": sp_ok, "score_ha": f"{h_sc}-{a_sc}",
            })
            opp_ok = rng.random() < 0.75
            if opp_ok:
                opp_pen += 1
            h_sc, a_sc = (sp_pen, opp_pen) if home else (opp_pen, sp_pen)
            penalty_kicks.append({
                "round": r_idx, "team": "OPP", "kicker": opp_kickers[(r_idx - 1) % len(opp_kickers)],
                "scored": opp_ok, "score_ha": f"{h_sc}-{a_sc}",
            })
        sudden_r = 6
        while sp_pen == opp_pen and sudden_r <= 11:
            sp_ok = rng.random() < 0.78
            opp_ok = rng.random() < 0.75
            if sp_ok:
                sp_pen += 1
            if opp_ok:
                opp_pen += 1
            h_sc, a_sc = (sp_pen, opp_pen) if home else (opp_pen, sp_pen)
            penalty_kicks.append({"round": sudden_r, "team": "SPFC", "kicker": sp_kickers[(sudden_r - 1) % len(sp_kickers)], "scored": sp_ok, "score_ha": f"{h_sc}-{a_sc}"})
            penalty_kicks.append({"round": sudden_r, "team": "OPP", "kicker": opp_kickers[(sudden_r - 1) % len(opp_kickers)], "scored": opp_ok, "score_ha": f"{h_sc}-{a_sc}"})
            sudden_r += 1
        if sp_pen == opp_pen:
            sp_pen += 1
        penalties = (sp_pen, opp_pen)
        hp_t = home_team
        ap_t = away_team
        hp_g, ap_g = (sp_pen, opp_pen) if home else (opp_pen, sp_pen)
        events.append({
            "min": 90, "stoppage": stoppage_2h, "team": "SPFC" if sp_pen > opp_pen else "OPP",
            "type": "penaltis", "text": f"Disputa de pênaltis: {hp_t} {hp_g} × {ap_g} {ap_t}.",
        })

    # Resultado e notas finais
    won = sp_goals > opp_goals or (penalties is not None and penalties[0] > penalties[1])
    lost = sp_goals < opp_goals or (penalties is not None and penalties[0] < penalties[1])
    draw = not won and not lost

    for p in lineup:
        bonus_res = 0.35 if won else (-0.30 if lost else 0.05)
        if p["pos"] in ("GOL", "ZAG", "LD", "LE") and opp_goals == 0:
            bonus_res += 0.45
        elif p["pos"] in ("GOL", "ZAG") and opp_goals >= 2:
            bonus_res -= 0.35
        player_live_r[p["id"]] = round(_clamp(player_live_r[p["id"]] + bonus_res + rng.uniform(-0.25, 0.25), 4.8, 9.6), 1)
    _snapshot_ratings("90")

    player_ratings = [
        {
            "id": p["id"], "name": p["name"], "pos": p["pos"],
            "rating": player_live_r[p["id"]],
            "goals": player_goals.get(p["id"], 0),
            "assists": player_assists.get(p["id"], 0),
            "card": player_cards.get(p["id"]),
            "mvp": False,
        }
        for p in lineup
    ]
    if player_ratings:
        max(player_ratings, key=lambda x: x["rating"])["mvp"] = True

    events.sort(key=lambda e: (int(e.get("min", 0)), int(e.get("stoppage", 0))))
    posse_sp = int(round(_clamp(poss_sum_sp / max(1, ticks_counted), 30.0, 70.0)))
    posse_opp = 100 - posse_sp

    hg_fin = sp_goals if home else opp_goals
    ag_fin = opp_goals if home else sp_goals
    crowd_final = _compute_crowd_pulse(base_torcida, home, hg_fin - ag_fin, home_factor_mod)

    stats = {
        "posse_home": posse_sp if home else posse_opp,
        "posse_away": posse_opp if home else posse_sp,
        "shots_home": sp_shots if home else opp_shots,
        "shots_away": opp_shots if home else sp_shots,
        "sot_home": sp_sot if home else opp_sot,
        "sot_away": opp_sot if home else sp_sot,
        "xg_home": round(sp_xg if home else opp_xg, 2),
        "xg_away": round(opp_xg if home else sp_xg, 2),
        "tackles_home": sp_tackles if home else opp_tackles,
        "tackles_away": opp_tackles if home else sp_tackles,
        "corners_home": sp_corners if home else opp_corners,
        "corners_away": opp_corners if home else sp_corners,
        "yellow_home": sp_yellow if home else opp_yellow,
        "yellow_away": opp_yellow if home else sp_yellow,
        "red_home": sp_red if home else opp_red,
        "red_away": opp_red if home else sp_red,
    }

    return {
        "sp_goals": sp_goals,
        "opp_goals": opp_goals,
        "home_goals": hg_fin,
        "away_goals": ag_fin,
        "won": won,
        "lost": lost,
        "draw": draw,
        "penalties": penalties,
        "penalty_kicks": penalty_kicks,
        "posse_sp": posse_sp,
        "sp_shots": sp_shots,
        "opp_shots": opp_shots,
        "sp_yellow": sp_yellow,
        "sp_red": sp_red,
        "stats": stats,
        "events": events,
        "momentum": momentum,
        "goals_replays": goals_replays,
        "player_goals": player_goals,
        "player_assists": player_assists,
        "player_ratings": player_ratings,
        "live_ratings_snapshots": live_ratings_snapshots,
        "crowd_pulse_by_phase": crowd_pulse_by_phase,
        "crowd_pulse_final": crowd_final,
        "halftime_brief": halftime_brief,
        "match_pressure": match_pressure,
        "stoppage_1h": stoppage_1h,
        "stoppage_2h": stoppage_2h,
        "home_colors": home_colors,
        "away_colors": away_colors,
        "home_formation": home_form,
        "away_formation": away_form,
    }
