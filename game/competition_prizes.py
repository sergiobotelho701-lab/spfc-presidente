"""Configuração parametrizada de Premiações Oficiais e "Bicho" ao Elenco/Comissão (v8.0).

Equivalente Python parametrizado de `competitionPrizes`:
- Centraliza os valores brutos de premiação (FPF, CBF, CONMEBOL e Cota de Performance do Brasileirão)
  em R$ milhões, calibrados aos patamares reais do futebol brasileiro/sul-americano;
- Define o percentual obrigatório de "Bicho / Premiação ao Elenco e Comissão" (25% a 40% da premiação
  bruta, conforme peso da competição e fase);
- Fornece as opções de Metas Esportivas Anuais para negociação entre Presidente e Treinador na
  elaboração do Orçamento Anual (Nov/Dez), calculando receita bruta projetada, despesa de bicho
  embutida, impacto líquido e atrito/conforto com o treinador.
"""

from __future__ import annotations


# ---------------------------------------------------------------- Tabelas Parametrizadas de Premiação & Bicho
PAULISTAO_PRIZES = {
    "classificacao_quartas": {"gross": 2.5, "bicho_pct": 0.25, "label": "Classificação às Quartas do Paulistão"},
    "Quartas de Final": {"gross": 3.0, "bicho_pct": 0.28, "label": "Avanço à Semifinal do Paulistão"},
    "Semifinal": {"gross": 3.5, "bicho_pct": 0.30, "label": "Finalista do Paulistão"},
    "Final_vice": {"gross": 1.5, "bicho_pct": 0.25, "label": "Vice-Campeão Paulista"},
    "Final_campeao": {"gross": 5.5, "bicho_pct": 0.36, "label": "Campeão Paulista"},
}

COPA_BRASIL_PRIZES = {
    # Valores compatíveis com tabela oficial da CBF (R$ milhões)
    "3ª Fase": {"gross": 5.8, "bicho_pct": 0.25, "label": "Copa do Brasil — Classificação às Oitavas"},
    "Oitavas de Final": {"gross": 4.8, "bicho_pct": 0.28, "label": "Copa do Brasil — Classificação às Quartas"},
    "Quartas de Final": {"gross": 9.9, "bicho_pct": 0.32, "label": "Copa do Brasil — Classificação à Semifinal"},
    "Semifinal": {"gross": 10.5, "bicho_pct": 0.35, "label": "Copa do Brasil — Vaga na Grande Final"},
    "Final_vice": {"gross": 33.0, "bicho_pct": 0.32, "label": "Copa do Brasil — Premiação de Vice-Campeão"},
    "Final_campeao": {"gross": 77.0, "bicho_pct": 0.40, "label": "Copa do Brasil — Premiação de Campeão"},
}

LIBERTADORES_PRIZES = {
    # CONMEBOL Libertadores (US$ convertido a ~R$ 5,60)
    "grupo_jogo": {"gross": 2.80, "bicho_pct": 0.25, "label": "Libertadores — Cota Fase de Grupos"},
    "grupo_vitoria": {"gross": 1.85, "bicho_pct": 0.28, "label": "Libertadores — Mérito Esportivo (Vitória)"},
    "classificacao_oitavas": {"gross": 7.00, "bicho_pct": 0.28, "label": "Libertadores — Vaga nas Oitavas"},
    "Oitavas de Final": {"gross": 9.50, "bicho_pct": 0.30, "label": "Libertadores — Classificação às Quartas"},
    "Quartas de Final": {"gross": 12.90, "bicho_pct": 0.34, "label": "Libertadores — Classificação à Semifinal"},
    "Semifinal": {"gross": 14.00, "bicho_pct": 0.35, "label": "Libertadores — Vaga na Final Continental"},
    "Final_vice": {"gross": 39.20, "bicho_pct": 0.34, "label": "Libertadores — Premiação de Vice-Campeão"},
    "Final_campeao": {"gross": 134.40, "bicho_pct": 0.40, "label": "Libertadores — Premiação de Campeão"},
}

SULAMERICANA_PRIZES = {
    # CONMEBOL Sul-Americana (US$ convertido a ~R$ 5,60)
    "grupo_jogo": {"gross": 0.85, "bicho_pct": 0.25, "label": "Sul-Americana — Cota Fase de Grupos"},
    "grupo_vitoria": {"gross": 0.65, "bicho_pct": 0.26, "label": "Sul-Americana — Mérito Esportivo (Vitória)"},
    "classificacao_oitavas": {"gross": 3.40, "bicho_pct": 0.27, "label": "Sul-Americana — Vaga nas Oitavas"},
    "Oitavas de Final": {"gross": 3.90, "bicho_pct": 0.28, "label": "Sul-Americana — Classificação às Quartas"},
    "Quartas de Final": {"gross": 4.50, "bicho_pct": 0.30, "label": "Sul-Americana — Classificação à Semifinal"},
    "Semifinal": {"gross": 5.20, "bicho_pct": 0.33, "label": "Sul-Americana — Vaga na Final"},
    "Final_vice": {"gross": 11.20, "bicho_pct": 0.32, "label": "Sul-Americana — Premiação de Vice-Campeão"},
    "Final_campeao": {"gross": 33.60, "bicho_pct": 0.38, "label": "Sul-Americana — Premiação de Campeão"},
}


def brasileirao_performance_prize(position: int) -> dict:
    """Retorna cota bruta de performance do Brasileirão Série A (paga em Dezembro) e % de bicho."""
    pos = max(1, min(20, int(position)))
    if pos >= 17:
        return {"gross": 0.0, "bicho_pct": 0.25, "label": f"{pos}º lugar no Brasileirão (Rebaixado — sem cota performance)"}
    gross = round(max(13.5, 52.0 - (pos - 1) * 2.45), 1)
    if pos == 1:
        b_pct = 0.38
    elif pos <= 4:
        b_pct = 0.33
    elif pos <= 6:
        b_pct = 0.30
    elif pos <= 10:
        b_pct = 0.27
    else:
        b_pct = 0.25
    return {"gross": gross, "bicho_pct": b_pct, "label": f"{pos}º lugar no Brasileirão Série A"}


def compute_prize_with_bicho(gross_mi: float, bicho_pct: float) -> dict:
    """Calcula premiação bruta, despesa obrigatória de bicho (25% a 40%) e entrada líquida no caixa."""
    pct = max(0.25, min(0.40, float(bicho_pct))) if gross_mi > 0 else 0.0
    gross = round(max(0.0, float(gross_mi)), 2)
    bicho = round(gross * pct, 2)
    net = round(gross - bicho, 2)
    return {
        "gross": gross,
        "bicho_pct": round(pct * 100.0, 1),
        "bicho": bicho,
        "net": net,
    }


# ---------------------------------------------------------------- Metas Esportivas Anuais (Orçamento × Treinador)
SPORTING_TARGET_OPTIONS = {
    "paulistao": [
        {"id": "quartas", "tier": 0, "label": "Quartas de Final", "gross": 2.5, "bicho_pct": 0.25},
        {"id": "semi", "tier": 1, "label": "Semifinal", "gross": 5.5, "bicho_pct": 0.27},
        {"id": "final", "tier": 2, "label": "Finalista", "gross": 10.5, "bicho_pct": 0.28},
        {"id": "campeao", "tier": 3, "label": "Campeão Paulista", "gross": 14.5, "bicho_pct": 0.32},
    ],
    "brasileirao": [
        {"id": "g12", "tier": 0, "label": "Meio de Tabela / Sula (10º–12º)", "max_pos": 12, "tv_perf_gross": 27.5, "bicho_pct": 0.26},
        {"id": "g8", "tier": 1, "label": "Briga por Pré-Lib (7º–8º)", "max_pos": 8, "tv_perf_gross": 35.0, "bicho_pct": 0.28},
        {"id": "g6", "tier": 2, "label": "Vaga Libertadores (G6)", "max_pos": 6, "tv_perf_gross": 39.8, "bicho_pct": 0.30},
        {"id": "g4", "tier": 3, "label": "G4 Direto Libertadores", "max_pos": 4, "tv_perf_gross": 44.7, "bicho_pct": 0.33},
        {"id": "titulo", "tier": 4, "label": "Disputa de Título (1º–2º)", "max_pos": 2, "tv_perf_gross": 50.5, "bicho_pct": 0.37},
    ],
    "copa_brasil": [
        {"id": "oitavas", "tier": 0, "label": "Oitavas de Final", "min_stage_idx": 1, "gross": 5.8, "bicho_pct": 0.25},
        {"id": "quartas", "tier": 1, "label": "Quartas de Final", "min_stage_idx": 2, "gross": 10.6, "bicho_pct": 0.27},
        {"id": "semi", "tier": 2, "label": "Semifinal", "min_stage_idx": 3, "gross": 20.5, "bicho_pct": 0.30},
        {"id": "final", "tier": 3, "label": "Finalista (Vice+)", "min_stage_idx": 4, "gross": 64.0, "bicho_pct": 0.33},
        {"id": "campeao", "tier": 4, "label": "Campeão da Copa do Brasil", "min_stage_idx": 5, "gross": 108.0, "bicho_pct": 0.38},
    ],
    "Libertadores": [
        {"id": "grupos", "tier": 0, "label": "Fase de Grupos", "min_ko_idx": -1, "gross": 20.5, "bicho_pct": 0.26},
        {"id": "oitavas", "tier": 1, "label": "Oitavas de Final", "min_ko_idx": 0, "gross": 29.4, "bicho_pct": 0.28},
        {"id": "quartas", "tier": 2, "label": "Quartas de Final", "min_ko_idx": 1, "gross": 38.9, "bicho_pct": 0.30},
        {"id": "semi", "tier": 3, "label": "Semifinal", "min_ko_idx": 2, "gross": 51.8, "bicho_pct": 0.32},
        {"id": "campeao", "tier": 4, "label": "Campeão da Libertadores", "min_ko_idx": 4, "gross": 200.2, "bicho_pct": 0.39},
    ],
    "Sul-Americana": [
        {"id": "grupos", "tier": 0, "label": "Fase de Grupos", "min_ko_idx": -1, "gross": 6.4, "bicho_pct": 0.25},
        {"id": "oitavas", "tier": 1, "label": "Oitavas de Final", "min_ko_idx": 0, "gross": 10.5, "bicho_pct": 0.27},
        {"id": "quartas", "tier": 2, "label": "Quartas de Final", "min_ko_idx": 1, "gross": 14.4, "bicho_pct": 0.28},
        {"id": "semi", "tier": 3, "label": "Semifinal", "min_ko_idx": 2, "gross": 18.9, "bicho_pct": 0.30},
        {"id": "campeao", "tier": 4, "label": "Campeão da Sul-Americana", "min_ko_idx": 4, "gross": 57.7, "bicho_pct": 0.36},
    ],
}


def estimate_projected_continental(state: dict) -> str:
    """Estima qual competição continental o SPFC disputará no próximo exercício para calibrar metas."""
    fb = state["football"]
    season_str = str(state["season"])
    if any(("Copa do Brasil" in t or "Libertadores" in t or "Sul-Americana" in t) and season_str in t for t in fb.get("titles", [])):
        return "Libertadores"
    # Posição atual no Brasileirão
    br_tbl = fb.get("competitions", {}).get("brasileirao", {}).get("table", {})
    if br_tbl and "São Paulo" in br_tbl:
        ordered = sorted(br_tbl.values(), key=lambda r: (r["pts"], r["v"], r["gp"] - r["gc"], r["gp"]), reverse=True)
        pos = next((i + 1 for i, r in enumerate(ordered) if r["team"] == "São Paulo"), 8)
        if pos <= 6:
            return "Libertadores"
    return "Sul-Americana"


def coach_realistic_targets(state: dict, continental_name: str | None = None) -> dict:
    """Calcula as metas realistas propostas pelo treinador com base na força técnica real do elenco."""
    fb = state["football"]
    cont_name = continental_name or estimate_projected_continental(state)
    active_sq = sorted([p for p in fb["squad"] if not p.get("separated")], key=lambda x: x["ovr"], reverse=True)
    top11_ovr = sum(p["ovr"] for p in active_sq[:11]) / max(1, min(11, len(active_sq)))
    tac = fb["coach"].get("tatica", 75)
    power = top11_ovr * 0.78 + tac * 0.22

    if power >= 77.5:
        pau, bra, cdb = "final", "g4", "semi"
        cont = "quartas" if cont_name == "Libertadores" else "semi"
    elif power >= 73.5:
        pau, bra, cdb = "semi", "g6", "quartas"
        cont = "oitavas" if cont_name == "Libertadores" else "quartas"
    elif power >= 70.5:
        pau, bra, cdb = "semi", "g8", "quartas"
        cont = "grupos" if cont_name == "Libertadores" else "oitavas"
    else:
        pau, bra, cdb = "quartas", "g12", "oitavas"
        cont = "grupos"

    return {
        "continental_name": cont_name,
        "squad_top11_ovr": round(top11_ovr, 1),
        "paulistao": pau,
        "brasileirao": bra,
        "copa_brasil": cdb,
        "continental": cont,
    }


def evaluate_sporting_targets(
    state: dict,
    chosen: dict | None = None,
    continental_name: str | None = None,
) -> dict:
    """Avalia o pacote de metas esportivas escolhidas pelo Presidente frente à expectativa realista do Treinador.

    Retorna:
      - `gross_prizes_mi`: receita bruta de premiações de copas/estadual p/ rubrica 'Premiações'
      - `tv_perf_gross_mi`: cota de performance do Brasileirão p/ rubrica 'Direitos de TV'
      - `expected_bicho_mi`: despesa total esperada de Bicho (25%–40%) p/ embutir na 'Folha do futebol'
      - `net_prizes_mi`: impacto líquido de premiações após desconto do bicho
      - `ambition_gap`: soma de degraus acima (+) ou abaixo (-) do proposto pelo treinador
      - `coach_satisfaction_delta`: impacto na satisfação do técnico ao aprovar o orçamento
      - `ca_credibility_adj`: ajuste de mérito técnico no CA (metas delirantes perdem votos no CA/CD!)
    """
    coach_prop = coach_realistic_targets(state, continental_name=continental_name)
    cont_key = coach_prop["continental_name"]
    sel = chosen or {}

    comp_specs = [
        ("paulistao", "Paulistão", SPORTING_TARGET_OPTIONS["paulistao"]),
        ("brasileirao", "Brasileirão Série A", SPORTING_TARGET_OPTIONS["brasileirao"]),
        ("copa_brasil", "Copa do Brasil", SPORTING_TARGET_OPTIONS["copa_brasil"]),
        ("continental", cont_key, SPORTING_TARGET_OPTIONS[cont_key]),
    ]

    details = {}
    gross_cups = 0.0
    tv_perf = 0.0
    total_bicho = 0.0
    ambition_gap = 0

    for key, title, opts in comp_specs:
        c_id = coach_prop[key]
        coach_opt = next((o for o in opts if o["id"] == c_id), opts[1])
        picked_id = sel.get(key, c_id)
        picked_opt = next((o for o in opts if o["id"] == picked_id), coach_opt)

        gap = int(picked_opt["tier"]) - int(coach_opt["tier"])
        ambition_gap += gap

        if key == "brasileirao":
            g_val = float(picked_opt["tv_perf_gross"])
            tv_perf += g_val
        else:
            g_val = float(picked_opt["gross"])
            gross_cups += g_val

        b_val = round(g_val * float(picked_opt["bicho_pct"]), 2)
        total_bicho += b_val

        details[key] = {
            "comp_label": title,
            "picked_id": picked_opt["id"],
            "picked_label": picked_opt["label"],
            "coach_id": coach_opt["id"],
            "coach_label": coach_opt["label"],
            "tier_gap": gap,
            "gross": round(g_val, 1),
            "bicho_pct": round(float(picked_opt["bicho_pct"]) * 100.0, 0),
            "bicho_cost": round(b_val, 1),
            "net": round(g_val - b_val, 1),
            "min_stage_idx": picked_opt.get("min_stage_idx", 2),
            "min_ko_idx": picked_opt.get("min_ko_idx", 1),
            "max_pos": picked_opt.get("max_pos", 6),
        }

    # Impacto político e no treinador conforme ambição forçada
    if ambition_gap <= -2:
        coach_delta = 3
        ca_adj = 3.0
        posture = "Conservador (prudência fiscal; menor receita projetada)"
    elif ambition_gap == -1:
        coach_delta = 2
        ca_adj = 2.0
        posture = "Prudente (levemente abaixo da projeção da comissão)"
    elif ambition_gap == 0:
        coach_delta = 2
        ca_adj = 4.0
        posture = "Alinhado com a Comissão Técnica (realista)"
    elif ambition_gap == 1:
        coach_delta = -4
        ca_adj = -1.5
        posture = "Ambicioso (+1 degrau acima do técnico — leve pressão)"
    elif ambition_gap == 2:
        coach_delta = -8
        ca_adj = -6.0
        posture = "Forçado (+2 degraus — atrito com técnico e alerta de risco no CA)"
    else:
        coach_delta = max(-16, -8 - (ambition_gap - 2) * 4)
        ca_adj = max(-18.0, -6.0 - (ambition_gap - 2) * 5.0)
        posture = f"Superestimado (+{ambition_gap} degraus — forte atrito técnico e alto risco de rombo!)"

    return {
        "continental_name": cont_key,
        "squad_top11_ovr": coach_prop["squad_top11_ovr"],
        "coach_proposed": {k: coach_prop[k] for k in ("paulistao", "brasileirao", "copa_brasil", "continental")},
        "chosen": {k: details[k]["picked_id"] for k in ("paulistao", "brasileirao", "copa_brasil", "continental")},
        "details": details,
        "gross_cups_mi": round(gross_cups, 1),
        "tv_perf_gross_mi": round(tv_perf, 1),
        "expected_bicho_mi": round(total_bicho, 1),
        "net_total_mi": round(gross_cups + tv_perf - total_bicho, 1),
        "ambition_gap": ambition_gap,
        "coach_satisfaction_delta": coach_delta,
        "ca_credibility_adj": round(ca_adj, 1),
        "posture_label": posture,
    }
