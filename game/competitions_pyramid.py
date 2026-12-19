"""Competições v7:
- Paulistão no formato Suíço / 4 Potes com exatamente 8 rodadas na 1ª fase (os 4 grandes no Pote 1
  se enfrentam obrigatoriamente nos 3 clássicos + 5 jogos contra Potes 2, 3 e 4);
- Pirâmide Nacional viva: simulação ativa de Série B (20 clubes, 38R), Série C (20 clubes, 19R) e
  Série D (32 clubes em 4 grupos de 8 × 14R + Mata-Mata Oitavas -> Final), com acessos e
  rebaixamentos reais ano a ano e rotação regional na entrada da Série D;
- Libertadores e Sul-Americana simultâneas: cria e simula a competição continental paralela
  em que o São Paulo NÃO está jogando na temporada para consulta completa na aba Competições.
"""

import random
from copy import deepcopy
from datetime import date, timedelta
from . import data


# ---------------------------------------------------------------- Paulistão: 16 clubes em 4 Potes, 8 rodadas exatas
def build_paulistao_pots_schedule(rng: random.Random | None = None) -> tuple[list[list[tuple[str, str]]], dict]:
    """Gera tabela exata de 8 rodadas para os 16 clubes do Paulistão (4 potes de 4):
       - Rodadas 1..3 (intercaladas): todos os 4 clubes de cada pote jogam entre si
         (garante os 3 clássicos obrigatórios entre São Paulo, Palmeiras, Corinthians e Santos!).
       - Rodadas 4..8: emparelhamentos perfeitos entre potes distintos, sem repetir adversário:
         * Pote 1 × Pote 2 (2 jogos por clube)
         * Pote 1 × Pote 3 (2 jogos por clube)
         * Pote 1 × Pote 4 (1 jogo por clube)
         * Pote 2 × Pote 3 (1 jogo por clube)
         * Pote 2 × Pote 4 (2 jogos por clube)
         * Pote 3 × Pote 4 (2 jogos por clube)
       Total de jogos por clube: 3 (mesmo pote) + 5 (outros potes) = EXATAMENTE 8 jogos sem duplicata!
    """
    r = rng or random
    p1 = list(data.PAULISTAO_POTS["Pote 1 (Grandes)"])
    p2 = list(data.PAULISTAO_POTS["Pote 2"])
    p3 = list(data.PAULISTAO_POTS["Pote 3"])
    p4 = list(data.PAULISTAO_POTS["Pote 4"])
    # Embaralha ordem interna mantendo integridade dos potes
    r.shuffle(p1)
    r.shuffle(p2)
    r.shuffle(p3)
    r.shuffle(p4)

    def intra_rounds(pot: list[str]) -> list[list[tuple[str, str]]]:
        return [
            [(pot[0], pot[1]), (pot[2], pot[3])],
            [(pot[0], pot[2]), (pot[3], pot[1])],
            [(pot[1], pot[2]), (pot[3], pot[0])],
        ]

    # 3 rodadas intra-pote (incluindo os 3 clássicos dos 4 grandes!)
    ip1, ip2, ip3, ip4 = intra_rounds(p1), intra_rounds(p2), intra_rounds(p3), intra_rounds(p4)
    intra_all = [ip1[k] + ip2[k] + ip3[k] + ip4[k] for k in range(3)]

    def cross_match(a: list[str], b: list[str], shift: int, flip: bool = False) -> list[tuple[str, str]]:
        pairs = []
        for i in range(4):
            x, y = a[i], b[(i + shift) % 4]
            pairs.append((y, x) if (flip ^ (i % 2 == 1)) else (x, y))
        return pairs

    # 5 rodadas inter-potes (cada clube joga 5 adversários distintos dos outros potes)
    inter_all = [
        cross_match(p1, p2, 0, False) + cross_match(p3, p4, 0, False),  # P1xP2 (1) & P3xP4 (1)
        cross_match(p1, p2, 1, True)  + cross_match(p3, p4, 1, True),   # P1xP2 (2) & P3xP4 (2)
        cross_match(p1, p3, 0, False) + cross_match(p2, p4, 0, False),  # P1xP3 (1) & P2xP4 (1)
        cross_match(p1, p3, 1, True)  + cross_match(p2, p4, 1, True),   # P1xP3 (2) & P2xP4 (2)
        cross_match(p1, p4, 2, False) + cross_match(p2, p3, 2, True),   # P1xP4 (1) & P2xP3 (1)
    ]

    # Intercala clássicos ao longo das 8 rodadas (R2, R5 e R7 são rodadas de clássicos!)
    ordered = [
        inter_all[0],
        intra_all[0],
        inter_all[2],
        inter_all[1],
        intra_all[1],
        inter_all[3],
        intra_all[2],
        inter_all[4],
    ]
    pots_meta = {
        "Pote 1 (Grandes)": data.PAULISTAO_POTS["Pote 1 (Grandes)"],
        "Pote 2": data.PAULISTAO_POTS["Pote 2"],
        "Pote 3": data.PAULISTAO_POTS["Pote 3"],
        "Pote 4": data.PAULISTAO_POTS["Pote 4"],
    }
    return ordered, pots_meta


# ---------------------------------------------------------------- Pirâmide Nacional (Séries B, C e D)
def _make_row(team: str) -> dict:
    return {"team": team, "j": 0, "v": 0, "e": 0, "d": 0, "gp": 0, "gc": 0, "pts": 0}


def _round_robin(teams: list[str], rounds: int) -> list[list[tuple[str, str]]]:
    t = list(teams)
    if len(t) % 2 == 1:
        t.append("BYE")
    n = len(t)
    half = n // 2
    out = []
    for r in range(rounds):
        pairs = []
        for i in range(half):
            a, b = t[i], t[n - 1 - i]
            if a != "BYE" and b != "BYE":
                pairs.append((a, b) if (r + i) % 2 == 0 else (b, a))
        out.append(pairs)
        t = [t[0]] + [t[-1]] + t[1:-1]
    return out


def create_national_pyramid(
    season: int,
    br_dates: list[str],
    serie_b_clubs: dict | None = None,
    serie_c_clubs: dict | None = None,
    serie_d_clubs: dict | None = None,
) -> dict:
    """Cria Séries B (20 clubes, 38R), C (20 clubes, 19R) e D (32 clubes, 4 grupos de 8 × 14R + Mata-Mata)."""
    sb_map = deepcopy(serie_b_clubs) if serie_b_clubs else deepcopy(data.SERIE_B)
    sc_map = deepcopy(serie_c_clubs) if serie_c_clubs else deepcopy(data.SERIE_C)
    sd_map = deepcopy(serie_d_clubs) if serie_d_clubs else deepcopy(data.SERIE_D)

    # Série B: 20 clubes, 38 rodadas (mesmas 38 datas da Série A)
    sb_teams = list(sb_map.keys())[:20]
    sb_turno = _round_robin(sb_teams, 19)
    sb_ret = [[(a, h) for h, a in r] for r in sb_turno]
    sb_sched = [
        {"round": idx + 1, "date": br_dates[idx], "pairs": pairs, "played": False}
        for idx, pairs in enumerate(sb_turno + sb_ret)
    ]

    # Série C: 20 clubes, 19 rodadas (datas pares de br_dates, Abril a Outubro)
    sc_teams = list(sc_map.keys())[:20]
    sc_rr = _round_robin(sc_teams, 19)
    sc_dates = [br_dates[min(len(br_dates) - 1, int(i * 1.65))] for i in range(19)]
    sc_sched = [
        {"round": idx + 1, "date": sc_dates[idx], "pairs": pairs, "played": False}
        for idx, pairs in enumerate(sc_rr)
    ]

    # Série D: 32 clubes em 4 grupos de 8 (14 rodadas ida/volta + Oitavas -> Final)
    sd_teams = list(sd_map.keys())[:32]
    random.shuffle(sd_teams)
    sd_groups = {}
    group_labels = ["Grupo A", "Grupo B", "Grupo C", "Grupo D"]
    group_pairs_by_round = [[] for _ in range(14)]
    for gi, glbl in enumerate(group_labels):
        g_t = sd_teams[gi * 8:(gi + 1) * 8]
        sd_groups[glbl] = {t: _make_row(t) for t in g_t}
        g_t1 = _round_robin(g_t, 7)
        g_t2 = [[(a, h) for h, a in r] for r in g_t1]
        for r_idx, pairs in enumerate(g_t1 + g_t2):
            for h, a in pairs:
                group_pairs_by_round[r_idx].append((glbl, h, a))

    sd_dates = [br_dates[min(len(br_dates) - 1, 1 + i * 2)] for i in range(14)]
    sd_sched = [
        {"round": idx + 1, "date": sd_dates[idx], "matches": group_pairs_by_round[idx], "played": False}
        for idx in range(14)
    ]
    sd_ko_dates = [
        br_dates[min(len(br_dates) - 1, 30)],
        br_dates[min(len(br_dates) - 1, 32)],
        br_dates[min(len(br_dates) - 1, 34)],
        br_dates[min(len(br_dates) - 1, 36)],
    ]

    return {
        "serie_b": {
            "name": "Brasileirão Série B",
            "table": {t: _make_row(t) for t in sb_teams},
            "schedule": sb_sched,
            "round": 0,
            "champion": None,
            "promoted": [],
            "relegated": [],
            "playoff_bracket": None,
        },
        "serie_c": {
            "name": "Brasileirão Série C",
            "table": {t: _make_row(t) for t in sc_teams},
            "schedule": sc_sched,
            "round": 0,
            "champion": None,
            "promoted": [],
            "relegated": [],
            "quadrangulars": None,
        },
        "serie_d": {
            "name": "Brasileirão Série D",
            "groups": sd_groups,
            "schedule": sd_sched,
            "round": 0,
            "ko_stages": ["Oitavas de Final", "Quartas de Final", "Semifinal", "Final"],
            "ko_dates": sd_ko_dates,
            "ko_stage_idx": 0,
            "current_pairs": [],
            "bracket": {"Oitavas de Final": [], "Quartas de Final": [], "Semifinal": [], "Final": []},
            "champion": None,
            "promoted": [],
        },
    }


def create_secondary_continental(
    season: int,
    comp_name: str,
    group_dates: list[str],
    ko_dates: list[str],
    serie_a_clubs: dict | None = None,
) -> dict:
    """Cria a outra competição continental (Libertadores ou Sul-Americana) completa: 8 grupos A–H (32 clubes)."""
    sa_list = [t for t in (serie_a_clubs or data.SERIE_A).keys() if t != "São Paulo"]
    pool = data.LIBERTADORES_POOL if comp_name == "Libertadores" else data.SULAMERICANA_POOL
    ext = list(pool.keys())
    random.shuffle(ext)
    # 6 brasileiros da Série A + 26 clubes CONMEBOL = 32 clubes distintos nos Grupos A–H
    br_slice = sa_list[:6] if comp_name == "Libertadores" else sa_list[6:12]
    all32 = list(dict.fromkeys(br_slice + ext))
    if len(all32) < 32:
        fallback_pool = list((data.SULAMERICANA_POOL if comp_name == "Libertadores" else data.LIBERTADORES_POOL).keys())
        for c in fallback_pool + sa_list:
            if c not in all32:
                all32.append(c)
            if len(all32) >= 32:
                break
    all32 = all32[:32]
    random.shuffle(all32)

    groups = {}
    group_names = [f"Grupo {ch}" for ch in "ABCDEFGH"]
    round_matches = [[] for _ in range(6)]
    for gi, gn in enumerate(group_names):
        gt = all32[gi * 4:(gi + 1) * 4]
        groups[gn] = {t: _make_row(t) for t in gt}
        t1 = _round_robin(gt, 3)
        t2 = [[(a, h) for h, a in r] for r in t1]
        for r_idx, pairs in enumerate(t1 + t2):
            for h, a in pairs:
                round_matches[r_idx].append((gn, h, a))

    g_sched = [
        {"round": idx + 1, "date": group_dates[idx], "matches": round_matches[idx], "played": False}
        for idx in range(6)
    ]
    return {
        "name": comp_name,
        "spfc_participating": False,
        "groups": groups,
        "group_schedule": g_sched,
        "ko_stages": ["Oitavas de Final", "Quartas de Final", "Semifinal", "Final"],
        "ko_dates": ko_dates,
        "ko_stage_idx": 0,
        "current_pairs": [],
        "other_pool": [t for t in ext if t not in all32],
        "bracket": {"Oitavas de Final": [], "Quartas de Final": [], "Semifinal": [], "Final": []},
        "champion": None,
    }


def process_day_pyramid_and_secondary(state: dict, sim_fn, apply_table_fn, sort_table_fn, winner_fn) -> None:
    """Processa no dia atual todas as rodadas da Série B, Série C, Série D e Continental secundária."""
    cur_date = state["date"]
    comps = state["football"]["competitions"]

    # 1. Série B
    sb = comps.get("serie_b")
    if sb:
        for fx in sb["schedule"]:
            if not fx["played"] and fx["date"] == cur_date:
                fx["played"] = True
                sb["round"] += 1
                for h, a in fx["pairs"]:
                    gh, ga, _ = sim_fn(state, h, a, False, is_minor_match=False)
                    apply_table_fn(sb["table"], h, a, gh, ga)
                if sb["round"] >= len(sb["schedule"]):
                    ranked = sort_table_fn(sb["table"])
                    sb["champion"] = ranked[0]["team"]
                    direct_prom = [r["team"] for r in ranked[:2]]
                    # Playoff de Acesso da Série B (3º x 6º e 4º x 5º -> 2 vagas restantes)
                    semis = []
                    playoff_winners = []
                    if len(ranked) >= 6:
                        pairs_po = [(ranked[2]["team"], ranked[5]["team"], "3º", "6º"), (ranked[3]["team"], ranked[4]["team"], "4º", "5º")]
                        for h_po, a_po, s_h, s_a in pairs_po:
                            gh_po, ga_po, pen_po = sim_fn(state, h_po, a_po, True, is_minor_match=False)
                            w_po = winner_fn(h_po, a_po, gh_po, ga_po, pen_po)
                            sc_po = f"{gh_po} - {ga_po}" + (f" ({pen_po[0]}-{pen_po[1]} p)" if pen_po else "")
                            semis.append({"home": h_po, "away": a_po, "seed_home": s_h, "seed_away": s_a, "score": sc_po, "winner": w_po})
                            playoff_winners.append(w_po)
                    else:
                        playoff_winners = [r["team"] for r in ranked[2:4]]
                    sb["playoff_bracket"] = {"direct": direct_prom, "semis": semis, "promoted_playoff": playoff_winners}
                    sb["promoted"] = direct_prom + playoff_winners
                    sb["relegated"] = [r["team"] for r in ranked[-4:]]

    # 2. Série C
    sc = comps.get("serie_c")
    if sc:
        for fx in sc["schedule"]:
            if not fx["played"] and fx["date"] == cur_date:
                fx["played"] = True
                sc["round"] += 1
                for h, a in fx["pairs"]:
                    gh, ga, _ = sim_fn(state, h, a, False, is_minor_match=False)
                    apply_table_fn(sc["table"], h, a, gh, ga)
                if sc["round"] >= len(sc["schedule"]):
                    ranked = sort_table_fn(sc["table"])
                    sc["relegated"] = [r["team"] for r in ranked[-4:]]
                    # Quadrangulares Finais da Série C (1º,4º,5º,8º e 2º,3º,6º,7º — 6 rodadas)
                    if len(ranked) >= 8:
                        g_b_teams = [ranked[0]["team"], ranked[3]["team"], ranked[4]["team"], ranked[7]["team"]]
                        g_c_teams = [ranked[1]["team"], ranked[2]["team"], ranked[5]["team"], ranked[6]["team"]]
                        quads = {}
                        quad_winners = []
                        sc_prom = []
                        for qlbl, qteams in [("Grupo B (Acesso)", g_b_teams), ("Grupo C (Acesso)", g_c_teams)]:
                            qtbl = {t: _make_row(t) for t in qteams}
                            rr1 = _round_robin(qteams, 3)
                            rr2 = [[(a, h) for h, a in r] for r in rr1]
                            for rnd_pairs in rr1 + rr2:
                                for h_q, a_q in rnd_pairs:
                                    gh_q, ga_q, _ = sim_fn(state, h_q, a_q, False, is_minor_match=False)
                                    apply_table_fn(qtbl, h_q, a_q, gh_q, ga_q)
                            qranked = sort_table_fn(qtbl)
                            quads[qlbl] = qranked
                            sc_prom.extend([r["team"] for r in qranked[:2]])
                            quad_winners.append(qranked[0]["team"])
                        # Final da Série C entre os líderes dos quadrangulares
                        fh, fa = quad_winners[0], quad_winners[1]
                        fgh, fga, fpen = sim_fn(state, fh, fa, True, is_minor_match=False)
                        champ_c = winner_fn(fh, fa, fgh, fga, fpen)
                        sc["champion"] = champ_c
                        sc["promoted"] = sc_prom
                        sc["quadrangulars"] = {
                            "groups": quads,
                            "final": {"home": fh, "away": fa, "score": f"{fgh} - {fga}" + (f" ({fpen[0]}-{fpen[1]} p)" if fpen else ""), "winner": champ_c},
                        }
                    else:
                        sc["champion"] = ranked[0]["team"]
                        sc["promoted"] = [r["team"] for r in ranked[:4]]

    # 3. Série D — Grupos + Mata-Mata (Semifinalistas sobem à Série C!)
    sd = comps.get("serie_d")
    if sd:
        for fx in sd["schedule"]:
            if not fx["played"] and fx["date"] == cur_date:
                fx["played"] = True
                sd["round"] += 1
                for glbl, h, a in fx["matches"]:
                    gh, ga, _ = sim_fn(state, h, a, False, is_minor_match=True)
                    apply_table_fn(sd["groups"][glbl], h, a, gh, ga)
                if all(x["played"] for x in sd["schedule"]):
                    # Top 4 de cada grupo (16 times) vão às Oitavas
                    gnames = list(sd["groups"].keys())
                    top_by_g = {g: [r["team"] for r in sort_table_fn(sd["groups"][g])[:4]] for g in gnames}
                    pairs = []
                    for i in range(0, 4, 2):
                        g1, g2 = top_by_g[gnames[i]], top_by_g[gnames[i + 1]]
                        pairs.extend([(g1[0], g2[3]), (g2[0], g1[3]), (g1[1], g2[2]), (g2[1], g1[2])])
                    sd["current_pairs"] = pairs

        if sd["ko_stage_idx"] < 4 and cur_date == sd["ko_dates"][sd["ko_stage_idx"]] and sd["current_pairs"]:
            st_name = sd["ko_stages"][sd["ko_stage_idx"]]
            results, winners = [], []
            for h, a in sd["current_pairs"]:
                gh, ga, pen = sim_fn(state, h, a, True, is_minor_match=False)
                win_t = winner_fn(h, a, gh, ga, pen)
                score_s = f"{gh} - {ga}" + (f" ({pen[0]}-{pen[1]} p)" if pen else "")
                results.append({"home": h, "away": a, "score": score_s, "winner": win_t, "played": True})
                winners.append(win_t)
            sd["bracket"][st_name] = results
            if st_name == "Quartas de Final":
                # Os 4 vencedores das Quartas (semifinalistas) conquistam o acesso à Série C!
                sd["promoted"] = list(winners[:4])
            sd["ko_stage_idx"] += 1
            if sd["ko_stage_idx"] < 4:
                sd["current_pairs"] = [(winners[i], winners[i + 1]) for i in range(0, len(winners) - 1, 2)]
            else:
                sd["current_pairs"] = []
                sd["champion"] = winners[0] if winners else None

    # 4. Continental secundária (Libertadores ou Sul-Americana paralela)
    sec = comps.get("continental_secondary")
    if sec:
        for fx in sec["group_schedule"]:
            if not fx["played"] and fx["date"] == cur_date:
                fx["played"] = True
                for gn, h, a in fx["matches"]:
                    gh, ga, _ = sim_fn(state, h, a, False, is_minor_match=False)
                    apply_table_fn(sec["groups"][gn], h, a, gh, ga)
                if all(x["played"] for x in sec["group_schedule"]):
                    quals = []
                    for gn, tbl in sec["groups"].items():
                        quals.extend([r["team"] for r in sort_table_fn(tbl)[:2]])
                    others = list(sec.get("other_pool", []))
                    random.shuffle(others)
                    all16 = list(dict.fromkeys(quals + others))[:16]
                    while len(all16) < 16:
                        cand = random.choice(list(data.LIBERTADORES_POOL.keys()) + list(data.SULAMERICANA_POOL.keys()))
                        if cand not in all16:
                            all16.append(cand)
                    random.shuffle(all16)
                    sec["current_pairs"] = [(all16[i], all16[i + 1]) for i in range(0, 16, 2)]

        if sec["ko_stage_idx"] < 4 and cur_date == sec["ko_dates"][sec["ko_stage_idx"]] and sec["current_pairs"]:
            st_name = sec["ko_stages"][sec["ko_stage_idx"]]
            results, winners = [], []
            for h, a in sec["current_pairs"]:
                gh, ga, pen = sim_fn(state, h, a, True, is_minor_match=False)
                win_t = winner_fn(h, a, gh, ga, pen)
                score_s = f"{gh} - {ga}" + (f" ({pen[0]}-{pen[1]} p)" if pen else "")
                results.append({"home": h, "away": a, "score": score_s, "winner": win_t, "played": True})
                winners.append(win_t)
            sec["bracket"][st_name] = results
            sec["ko_stage_idx"] += 1
            if sec["ko_stage_idx"] < 4:
                sec["current_pairs"] = [(winners[i], winners[i + 1]) for i in range(0, len(winners) - 1, 2)]
            else:
                sec["current_pairs"] = []
                sec["champion"] = winners[0] if winners else None


def resolve_year_end_pyramid_transitions(state: dict, sort_table_fn) -> dict:
    """Executa acessos e rebaixamentos reais entre Séries A, B, C, D e rotação regional na base da pirâmide."""
    fb = state["football"]
    comps = fb["competitions"]
    clubs_db = fb.get("clubs", {})

    def club_ovr(name: str, fallback: int = 58) -> int:
        if name in clubs_db:
            return int(round(clubs_db[name]["overall"]))
        for pool in (data.SERIE_A, data.SERIE_B, data.SERIE_C, data.SERIE_D, data.REGIONAL_ASCENDING_POOL):
            if name in pool:
                return pool[name]
        return fallback

    sa_pool = deepcopy(fb.get("serie_a_pool", data.SERIE_A))
    sb_pool = deepcopy(fb.get("serie_b_pool", data.SERIE_B))
    sc_pool = deepcopy(fb.get("serie_c_pool", data.SERIE_C))
    sd_pool = deepcopy(fb.get("serie_d_pool", data.SERIE_D))

    # Rebaixados/Promovidos reais da temporada
    br_releg = [t for t in comps["brasileirao"].get("relegated", []) if t != "São Paulo"]
    sb = comps.get("serie_b", {})
    sb_prom = list(sb.get("promoted") or [r["team"] for r in sort_table_fn(sb.get("table", {}))[:4]]) if sb.get("table") else []
    sb_releg = list(sb.get("relegated") or [r["team"] for r in sort_table_fn(sb.get("table", {}))[-4:]]) if sb.get("table") else []

    sc = comps.get("serie_c", {})
    sc_prom = list(sc.get("promoted") or [r["team"] for r in sort_table_fn(sc.get("table", {}))[:4]]) if sc.get("table") else []
    sc_releg = list(sc.get("relegated") or [r["team"] for r in sort_table_fn(sc.get("table", {}))[-4:]]) if sc.get("table") else []

    sd = comps.get("serie_d", {})
    sd_prom = list(sd.get("promoted", []))

    # A <-> B
    for t in br_releg:
        sa_pool.pop(t, None)
        sb_pool[t] = club_ovr(t, 66)
    for t in sb_prom[:len(br_releg) if br_releg else 4]:
        sb_pool.pop(t, None)
        if t != "São Paulo":
            sa_pool[t] = min(74, club_ovr(t, 67) + 1)

    # B <-> C
    for t in sb_releg:
        sb_pool.pop(t, None)
        sc_pool[t] = club_ovr(t, 60)
    for t in sc_prom:
        sc_pool.pop(t, None)
        sb_pool[t] = club_ovr(t, 61) + 1

    # C <-> D
    for t in sc_releg:
        sc_pool.pop(t, None)
        sd_pool[t] = club_ovr(t, 57)
    for t in sd_prom:
        sd_pool.pop(t, None)
        sc_pool[t] = club_ovr(t, 58) + 1

    # Rotação regional controlada na base da pirâmide (Série D: 8 clubes regionais rotacionam todo ano)
    sd_keys = list(sd_pool.keys())
    random.shuffle(sd_keys)
    # Remove excedentes + 6 clubes para dar lugar a clubes regionais ascendentes
    drop_n = max(6, len(sd_keys) - 26)
    for t in sd_keys[:drop_n]:
        sd_pool.pop(t, None)
    used_all = set(sa_pool) | set(sb_pool) | set(sc_pool) | set(sd_pool) | {"São Paulo"}
    reg_cands = [t for t in data.REGIONAL_ASCENDING_POOL.keys() if t not in used_all]
    random.shuffle(reg_cands)
    for t in reg_cands:
        if len(sd_pool) >= 32:
            break
        sd_pool[t] = data.REGIONAL_ASCENDING_POOL[t]
    # Garante exatamente 19 rivais na A, 20 na B, 20 na C, 32 na D
    while len(sa_pool) > 19:
        sa_pool.pop(next(iter(sa_pool)))
    while len(sb_pool) > 20:
        sb_pool.pop(next(iter(sb_pool)))
    while len(sc_pool) > 20:
        sc_pool.pop(next(iter(sc_pool)))
    while len(sd_pool) > 32:
        sd_pool.pop(next(iter(sd_pool)))

    fb["serie_a_pool"] = sa_pool
    fb["serie_b_pool"] = sb_pool
    fb["serie_c_pool"] = sc_pool
    fb["serie_d_pool"] = sd_pool

    return {
        "serie_b_promoted": sb_prom,
        "serie_b_relegated": sb_releg,
        "serie_c_promoted": sc_prom,
        "serie_c_relegated": sc_releg,
        "serie_d_promoted": sd_prom,
    }
