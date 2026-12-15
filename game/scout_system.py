"""Departamento de Scout Multidisciplinar, Curva Lenta de Sinergia (3–4 Anos) e 4 Pilares (v8.0):
- Núcleos reais: Coordenador, Olheiros/Mercado, Analistas de Dados e Analistas Táticos;
- 4 Pilares de Inteligência Esportiva (substituindo Perfil Etário e Foco Geográfico):
    1. Modelo de Jogo do Clube (salvo em `state["club_game_model"]` — 6 filosofias amplas, com custo de readaptação ao mudar)
    2. Filosofia de Aquisição (Valorização e Revenda | Pronto para Decidir | Oportunidades de Baixo Custo | Equilíbrio Patrimonial)
    3. Critério de Avaliação (Prioridade em Dados/Métricas | Prioridade em Observação Tática | Híbrido)
    4. Orçamento de Observação (R$ mi/mês — controla profundidade e precisão/margem de erro dos relatórios)
- Evolução Lenta de Sinergia e Aderência (Horizonte de 3 a 4 temporadas):
    * Iniciam baixas (20% a 35%), mesmo com analistas qualificados;
    * Crescem +1,2 a +1,8 pts/mês de trabalho conjunto contínuo, exigindo 36–48 meses estáveis para atingir 85%–100%;
    * Sofrem recuo parcial a cada demissão/troca de membro ou mudança de Modelo de Jogo.
"""

import math
import random
from copy import deepcopy
from . import data


LONG_TAIL_GAMMA = 0.48
MAX_STAFF_SLOTS = 6

ROLE_LABELS = {
    "chefe": "Coordenador de Scout",
    "olheiro": "Olheiro / Analista de Mercado",
    "dados": "Analista de Dados",
    "tatico": "Analista Tático",
}

SPECIALTY_LABELS = {
    "nacional": "Mercado Nacional (Séries A/B/C)",
    "sul_americano": "América do Sul & Sub-23",
    "global": "Mercado Global / Europa",
    "oportunidades": "Oportunidades & Fim de Contrato",
    "jovens": "Prospecção de Potencial & Revenda",
    "data_analytics": "Modelagem Estatística & xG",
    "tatico": "Encaixe Tático & Vídeo",
}

PERSONALITY_LABELS = {
    "analitico": "Analítico",
    "colaborativo": "Colaborativo",
    "ousado": "Ousado",
    "pragmatico": "Pragmático",
    "conservador": "Conservador",
}

# 1º Pilar: 6 Filosofias Amplas de Modelo de Jogo do Clube (salvo no estado global `club_game_model`)
GAME_MODELS = {
    "pressao_alta": "Pressão Alta",
    "posse": "Posse de Bola",
    "equilibrado": "Equilibrado",
    "transicao_rapida": "Transição Rápida",
    "bloco_baixo": "Bloco Baixo / Reativo",
    "jogo_direto": "Jogo Direto / Vertical",
}

# Compatibilidade semântica entre o estilo preferido do técnico e o Modelo de Jogo do Clube
STYLE_COMPATIBILITY = {
    ("pressao_alta", "pressao_alta"): 1.0,
    ("pressao_alta", "transicao_rapida"): 0.65,
    ("posse", "posse"): 1.0,
    ("posse", "equilibrado"): 0.65,
    ("equilibrado", "equilibrado"): 1.0,
    ("contra_ataque", "transicao_rapida"): 1.0,
    ("contra_ataque", "bloco_baixo"): 0.90,
    ("contra_ataque", "jogo_direto"): 0.75,
    ("transicao_rapida", "transicao_rapida"): 1.0,
    ("transicao_rapida", "contra_ataque"): 1.0,
    ("bloco_baixo", "bloco_baixo"): 1.0,
    ("bloco_baixo", "contra_ataque"): 0.90,
    ("jogo_direto", "jogo_direto"): 1.0,
    ("jogo_direto", "transicao_rapida"): 0.75,
}

# 2º Pilar: Filosofia de Aquisição
ACQUISITION_PHILOSOPHIES = {
    "valorizacao_revenda": "Valorização e Revenda",
    "pronto_decidir": "Pronto para Decidir",
    "oportunidades_baixo_custo": "Oportunidades de Baixo Custo",
    "equilibrio_patrimonial": "Equilíbrio Patrimonial",
}

# 3º Pilar: Critério de Avaliação
EVALUATION_CRITERIA = {
    "dados_metricas": "Prioridade em Dados/Métricas",
    "observacao_tatica": "Prioridade em Observação Tática",
    "hibrido": "Híbrido",
}

# 4º Pilar: Faixas de Orçamento Mensal de Observação (R$ mi/mês)
OBSERVATION_BUDGET_TIERS = [
    {"value": 0.15, "label": "Enxuto (R$ 150 mil/mês — cobertura básica, margem de erro alta)"},
    {"value": 0.35, "label": "Padrão Série A (R$ 350 mil/mês — cobertura regular, erro moderado)"},
    {"value": 0.65, "label": "Avançado (R$ 650 mil/mês — viagens + plataforma de dados completa)"},
    {"value": 1.00, "label": "Elite Continental (R$ 1,00 mi/mês — precisão máxima e profundidade total)"},
]

# Matriz simétrica de afinidade entre personalidades (-10 a +12)
AFFINITY_MATRIX = {
    ("analitico", "analitico"): 8,
    ("analitico", "colaborativo"): 10,
    ("analitico", "pragmatico"): 7,
    ("analitico", "ousado"): 2,
    ("analitico", "conservador"): -4,
    ("colaborativo", "colaborativo"): 10,
    ("colaborativo", "pragmatico"): 9,
    ("colaborativo", "ousado"): 6,
    ("colaborativo", "conservador"): 4,
    ("pragmatico", "pragmatico"): 6,
    ("pragmatico", "ousado"): 1,
    ("pragmatico", "conservador"): 7,
    ("ousado", "ousado"): 4,
    ("ousado", "conservador"): -10,
    ("conservador", "conservador"): 6,
}

SCOUT_STAFF_SEED = [
    {"id": "sc_1", "name": "Renato Vasconcelos", "role": "chefe", "specialty": "nacional", "skill": 58, "salary": 0.05, "personality": "conservador", "tenure_months": 1,
     "bio": "Rede tradicional no Brasil; conhece bem as Séries A e B, mas resiste a abordagens ousadas."},
    {"id": "sc_2", "name": "Lucas Prado", "role": "olheiro", "specialty": "oportunidades", "skill": 63, "salary": 0.035, "personality": "pragmatico", "tenure_months": 1,
     "bio": "Monitora jogadores em fim de contrato e empréstimos de bom custo-benefício."},
    {"id": "sc_3", "name": "Beatriz Nogueira", "role": "dados", "specialty": "data_analytics", "skill": 66, "salary": 0.04, "personality": "analitico", "tenure_months": 1,
     "bio": "Especialista em métricas avançadas de xG, progressão e eficiência física."},
]

SCOUT_CANDIDATES_CATALOG = [
    {"id": "sc_4", "name": "Matías Domínguez (ARG)", "role": "chefe", "specialty": "sul_americano", "skill": 75, "salary": 0.09, "personality": "colaborativo",
     "bio": "Forte captação na América do Sul; excelente integrador entre dados e observação in loco."},
    {"id": "sc_5", "name": "André Loureiro (POR)", "role": "chefe", "specialty": "global", "skill": 86, "salary": 0.14, "personality": "analitico",
     "bio": "Coordenador orientado a dados e processos; eleva o teto de longo prazo de sinergia técnica."},
    {"id": "sc_6", "name": "Fábio Siqueira", "role": "olheiro", "specialty": "oportunidades", "skill": 71, "salary": 0.045, "personality": "pragmatico",
     "bio": "Analista de oportunidades contratuais e empréstimos de baixo risco patrimonial."},
    {"id": "sc_7", "name": "Esteban Morales (URU)", "role": "olheiro", "specialty": "sul_americano", "skill": 78, "salary": 0.06, "personality": "ousado",
     "bio": "Olho clínico para atletas sub-23 em valorização na América do Sul."},
    {"id": "sc_8", "name": "Diogo Carvalho (POR)", "role": "olheiro", "specialty": "global", "skill": 82, "salary": 0.08, "personality": "analitico",
     "bio": "Mapeia ligas periféricas e brasileiros sem espaço no exterior."},
    {"id": "sc_9", "name": "Gustavo Amaral", "role": "olheiro", "specialty": "jovens", "skill": 74, "salary": 0.05, "personality": "colaborativo",
     "bio": "Observador focado em ativos de revenda nas Séries B/C e torneios continentais."},
    {"id": "sc_10", "name": "Rafael Ishikawa", "role": "dados", "specialty": "data_analytics", "skill": 84, "salary": 0.075, "personality": "analitico",
     "bio": "Cientista de dados esportivos; reduz a incerteza estatística quando há orçamento de observação."},
    {"id": "sc_11", "name": "Mariana Tavares", "role": "tatico", "specialty": "tatico", "skill": 77, "salary": 0.055, "personality": "colaborativo",
     "bio": "Analisa vídeo e aderência tática ao Modelo de Jogo do clube."},
    {"id": "sc_12", "name": "Sérgio Valente", "role": "tatico", "specialty": "tatico", "skill": 69, "salary": 0.04, "personality": "conservador",
     "bio": "Analista tático experiente, focado em solidez defensiva e atletas prontos para decidir."},
    {"id": "sc_13", "name": "Thiago Medeiros", "role": "olheiro", "specialty": "nacional", "skill": 73, "salary": 0.045, "personality": "pragmatico",
     "bio": "Rede capilarizada nos estaduais e Séries A/B/C brasileiras."},
    {"id": "sc_14", "name": "Sofia Lindqvist (SUE)", "role": "dados", "specialty": "data_analytics", "skill": 88, "salary": 0.095, "personality": "ousado",
     "bio": "Modelagem preditiva de cauda longa; atinge pico após múltiplos anos de entrosamento na equipe."},
]


def default_club_plan(game_model: str = "pressao_alta") -> dict:
    return {
        "game_model": game_model if game_model in GAME_MODELS else "pressao_alta",
        "acquisition_philosophy": "equilibrio_patrimonial",
        "evaluation_criteria": "hibrido",
        "observation_budget_monthly": 0.35,  # R$ 350 mil/mês (Padrão Série A)
    }


def create_initial_scout_state(game_model: str = "pressao_alta") -> dict:
    return {
        "chief": deepcopy(data.SCOUT_CHIEFS[0]),
        "staff": deepcopy(SCOUT_STAFF_SEED),
        "candidates": deepcopy(SCOUT_CANDIDATES_CATALOG),
        "club_plan": default_club_plan(game_model),
        # v8.0: Sinergia e Aderência iniciam baixas (20%–35%) e levam 3–4 temporadas estáveis para atingir 85%–100%!
        "synergy_level": 26.5,
        "alignment_level": 28.0,
        "months_stable": 0,
        "coach_requests": [],
        "report": [],
        "opportunities": [],
        "last_month": "",
    }


def ensure_scout_v8(state: dict) -> dict:
    global_model = state.setdefault("club_game_model", "pressao_alta")
    if global_model not in GAME_MODELS:
        global_model = "pressao_alta"
        state["club_game_model"] = global_model

    sc = state["football"].setdefault("scout", create_initial_scout_state(global_model))
    if not sc.get("staff"):
        sc["staff"] = deepcopy(SCOUT_STAFF_SEED)
        old_chief = sc.get("chief")
        if old_chief and old_chief.get("name") != sc["staff"][0]["name"]:
            sc["staff"][0]["name"] = old_chief["name"]
            sc["staff"][0]["skill"] = old_chief["skill"]
            sc["staff"][0]["salary"] = old_chief["salary"]
    for m in sc["staff"]:
        m.setdefault("tenure_months", 1)

    if not sc.get("candidates"):
        hired_names = {m["name"] for m in sc["staff"]}
        sc["candidates"] = [deepcopy(c) for c in SCOUT_CANDIDATES_CATALOG if c["name"] not in hired_names]

    # Migração automática do club_plan v7 (age_profile / market_focus) -> 4 pilares v8.0
    plan = sc.get("club_plan") or {}
    if "acquisition_philosophy" not in plan or "evaluation_criteria" not in plan:
        old_style = plan.get("play_style_focus", global_model)
        mapped_model = "transicao_rapida" if old_style == "contra_ataque" else (old_style if old_style in GAME_MODELS else global_model)
        old_age = plan.get("age_profile", "equilibrado")
        old_mkt = plan.get("market_focus", "sul_americano")
        if old_age == "sub23_revenda":
            acq = "valorizacao_revenda"
        elif old_age == "prontos_experiencia":
            acq = "pronto_decidir"
        elif old_mkt == "oportunidades":
            acq = "oportunidades_baixo_custo"
        else:
            acq = "equilibrio_patrimonial"
        sc["club_plan"] = {
            "game_model": mapped_model,
            "acquisition_philosophy": acq,
            "evaluation_criteria": "hibrido",
            "observation_budget_monthly": float(plan.get("observation_budget_monthly", 0.35)),
        }
        state["club_game_model"] = mapped_model
    else:
        plan["game_model"] = plan.get("game_model") if plan.get("game_model") in GAME_MODELS else global_model
        state["club_game_model"] = plan["game_model"]
        plan.setdefault("observation_budget_monthly", 0.35)

    sc.setdefault("synergy_level", 26.5)
    sc.setdefault("alignment_level", 28.0)
    sc.setdefault("months_stable", 0)
    sc.setdefault("opportunities", [])
    return sc


# Alias de retrocompatibilidade para chamadas existentes
ensure_scout_v7 = ensure_scout_v8


def _pair_affinity(p1: str, p2: str) -> int:
    return AFFINITY_MATRIX.get((p1, p2), AFFINITY_MATRIX.get((p2, p1), 2))


def _compute_structural_ceilings(state: dict, sc: dict) -> dict:
    """Calcula os tetos estruturais e taxas mensais de crescimento (+1,2 a +1,8/mês) de Sinergia e Aderência."""
    staff = sc["staff"]
    plan = sc["club_plan"]
    coach = state["football"]["coach"]

    if not staff:
        return {
            "synergy_ceiling": 32.0,
            "alignment_ceiling": 32.0,
            "synergy_monthly_gain": 0.4,
            "alignment_monthly_gain": 0.4,
            "avg_affinity": 0.0,
            "core_nuclei": 0,
            "coverage_bonus": -6,
        }

    pair_scores = []
    for i in range(len(staff)):
        for j in range(i + 1, len(staff)):
            pair_scores.append(_pair_affinity(staff[i]["personality"], staff[j]["personality"]))
    avg_aff = (sum(pair_scores) / len(pair_scores)) if pair_scores else 3.0
    roles_present = {m["role"] for m in staff}
    core_nuclei = sum(1 for r in ("olheiro", "dados", "tatico") if r in roles_present)
    coverage_bonus = {0: -6, 1: -1, 2: 4, 3: 10}.get(core_nuclei, 0)

    # Teto de sinergia (72 a 100 dependendo de afinidade de personalidades e presença dos 3 núcleos)
    syn_ceiling = max(52.0, min(100.0, 74.0 + avg_aff * 1.6 + coverage_bonus * 1.2 + (3.0 if len(staff) >= 5 else 0.0)))
    # Passo mensal: ~1,20 a 1,80 pts/mês -> leva ~36 a 48 meses estáveis para ir de 26% até 88%–96%!
    syn_gain = max(0.85, min(1.85, 1.22 + max(-0.25, avg_aff * 0.038) + core_nuclei * 0.09))

    # Teto e ganho de Aderência ao Planejamento (4 pilares × staff × treinador)
    align_ceil = 68.0
    acq = plan.get("acquisition_philosophy", "equilibrio_patrimonial")
    crit = plan.get("evaluation_criteria", "hibrido")
    g_model = plan.get("game_model", "pressao_alta")
    obs_b = float(plan.get("observation_budget_monthly", 0.35))

    if acq == "valorizacao_revenda" and any(m["specialty"] in ("jovens", "sul_americano") for m in staff):
        align_ceil += 10.0
    elif acq == "pronto_decidir" and any(m["specialty"] in ("nacional", "global") for m in staff):
        align_ceil += 10.0
    elif acq == "oportunidades_baixo_custo" and any(m["specialty"] == "oportunidades" for m in staff):
        align_ceil += 11.0
    elif acq == "equilibrio_patrimonial" and len(staff) >= 3:
        align_ceil += 8.0

    if crit == "dados_metricas" and "dados" in roles_present:
        align_ceil += 10.0
    elif crit == "observacao_tatica" and "tatico" in roles_present:
        align_ceil += 10.0
    elif crit == "hibrido" and ("dados" in roles_present and "tatico" in roles_present):
        align_ceil += 12.0
    elif crit == "hibrido" and ("dados" in roles_present or "tatico" in roles_present):
        align_ceil += 6.0

    c_style = coach.get("preferred_style", "equilibrado")
    compat = STYLE_COMPATIBILITY.get((c_style, g_model), STYLE_COMPATIBILITY.get((g_model, c_style), 0.25))
    align_ceil += (compat - 0.5) * 18.0
    align_ceil += min(6.0, obs_b * 6.0)
    align_ceil = max(48.0, min(100.0, align_ceil))

    align_gain = max(0.85, min(1.82, 1.18 + compat * 0.36 + min(0.26, obs_b * 0.25)))

    return {
        "synergy_ceiling": round(syn_ceiling, 1),
        "alignment_ceiling": round(align_ceil, 1),
        "synergy_monthly_gain": round(syn_gain, 2),
        "alignment_monthly_gain": round(align_gain, 2),
        "avg_affinity": round(avg_aff, 1),
        "core_nuclei": core_nuclei,
        "coverage_bonus": coverage_bonus,
        "coach_model_compat": round(compat, 2),
    }


def advance_scout_synergy_monthly(state: dict) -> dict:
    """Evolui lentamente Sinergia e Aderência (+1,2 a +1,8 pts/mês) ao longo de 3–4 temporadas estáveis."""
    sc = ensure_scout_v8(state)
    caps = _compute_structural_ceilings(state, sc)

    for m in sc["staff"]:
        m["tenure_months"] = int(m.get("tenure_months", 0)) + 1
    sc["months_stable"] = int(sc.get("months_stable", 0)) + 1

    cur_syn = float(sc.get("synergy_level", 26.5))
    cur_aln = float(sc.get("alignment_level", 28.0))

    if cur_syn < caps["synergy_ceiling"]:
        # Crescimento contínuo com leve desaceleração perto de 90%+
        damp_s = 1.0 if cur_syn < 82.0 else 0.68
        cur_syn = min(caps["synergy_ceiling"], cur_syn + caps["synergy_monthly_gain"] * damp_s)
    else:
        cur_syn = max(caps["synergy_ceiling"], cur_syn - 0.8)

    if cur_aln < caps["alignment_ceiling"]:
        damp_a = 1.0 if cur_aln < 82.0 else 0.68
        cur_aln = min(caps["alignment_ceiling"], cur_aln + caps["alignment_monthly_gain"] * damp_a)
    else:
        cur_aln = max(caps["alignment_ceiling"], cur_aln - 0.8)

    sc["synergy_level"] = round(max(18.0, min(100.0, cur_syn)), 1)
    sc["alignment_level"] = round(max(18.0, min(100.0, cur_aln)), 1)
    return caps


def compute_scout_metrics(state: dict) -> dict:
    """Calcula K_scout efetivo, margem de erro de observação e probabilidades de cauda longa."""
    sc = ensure_scout_v8(state)
    staff = sc["staff"]
    plan = sc["club_plan"]

    if not staff:
        return {
            "k_scout": 28, "base_skill": 28, "synergy_score": 20, "alignment_score": 20,
            "synergy_ceiling": 32, "alignment_ceiling": 32,
            "synergy_monthly_gain": 0.4, "alignment_monthly_gain": 0.4,
            "observation_budget_monthly": 0.15, "estimation_error_pts": 8,
            "coverage_bonus": -6, "core_nuclei": 0, "staff_count": 0, "max_slots": MAX_STAFF_SLOTS,
            "staff_payroll_m": 0.0, "roles_count": {}, "tail_entry": 0.04,
            "tail_prob_98_pct": round(long_tail_exceedance_prob(28, 98, tail_entry=0.04) * 100.0, 5),
        }

    weights = {"chefe": 1.55, "dados": 1.15, "tatico": 1.15, "olheiro": 1.0}
    w_sum = sum(weights.get(m["role"], 1.0) for m in staff)
    avg_skill = sum(m["skill"] * weights.get(m["role"], 1.0) for m in staff) / max(1.0, w_sum)

    caps = _compute_structural_ceilings(state, sc)
    synergy_score = int(round(max(18.0, min(100.0, float(sc.get("synergy_level", 26.5))))))
    alignment_score = int(round(max(18.0, min(100.0, float(sc.get("alignment_level", 28.0))))))

    obs_b = float(plan.get("observation_budget_monthly", 0.35))
    obs_score = min(100.0, 38.0 + obs_b * 62.0)

    exec_fut = next((e for e in state["politics"]["executives"] if e["role"] == "futebol"), None)
    exec_skill = exec_fut["skill"] if exec_fut else 52
    oper_ratio = state["finance"]["budget"].get("Operação do futebol", 114.0) / max(1.0, 114.0 * float(state["finance"].get("cost_inflation_index", 1.0)))

    # Sinergia e Aderência pesam 42% de K_scout -> leva 3 a 4 anos estáveis para destravar o pico!
    k_val = (
        avg_skill * 0.43
        + synergy_score * 0.24
        + alignment_score * 0.18
        + obs_score * 0.08
        + exec_skill * 0.04
        + (min(1.25, oper_ratio) * 75.0) * 0.03
    )
    if len(staff) >= 5:
        k_val += 2.5
    elif len(staff) <= 2:
        k_val -= 4.0

    k_scout = int(max(28, min(96, round(k_val))))

    # Margem de erro na estimativa de OVR/POT controlada pelo Orçamento de Observação + Critério/Dados + Sinergia
    has_data = any(m["role"] == "dados" for m in staff)
    has_tactical = any(m["role"] == "tatico" for m in staff)
    crit = plan.get("evaluation_criteria", "hibrido")
    crit_bonus = 1.4 if (
        (crit == "dados_metricas" and has_data)
        or (crit == "observacao_tatica" and has_tactical)
        or (crit == "hibrido" and has_data and has_tactical)
    ) else 0.0
    raw_err = 7.8 - (obs_b * 3.8) - (synergy_score / 42.0) - crit_bonus
    est_err = int(max(1, min(8, round(raw_err))))

    # Taxa de entrada na cauda longa escala com a maturação de 3–4 anos da equipe (0.04 no início -> 0.24 no auge!)
    maturity = ((synergy_score / 100.0) * 0.55 + (alignment_score / 100.0) * 0.45)
    tail_entry = round(max(0.035, min(0.24, 0.025 + 0.23 * (maturity ** 1.35))), 4)

    roles_count = {}
    for m in staff:
        roles_count[m["role"]] = roles_count.get(m["role"], 0) + 1

    chief_m = next((m for m in staff if m["role"] == "chefe"), staff[0])
    sc["chief"] = {
        "name": chief_m["name"],
        "skill": chief_m["skill"],
        "salary": chief_m["salary"],
        "specialty": SPECIALTY_LABELS.get(chief_m["specialty"], chief_m["specialty"]),
        "bio": chief_m.get("bio", ""),
    }

    return {
        "k_scout": k_scout,
        "base_skill": round(avg_skill, 1),
        "synergy_score": synergy_score,
        "alignment_score": alignment_score,
        "synergy_ceiling": caps["synergy_ceiling"],
        "alignment_ceiling": caps["alignment_ceiling"],
        "synergy_monthly_gain": caps["synergy_monthly_gain"],
        "alignment_monthly_gain": caps["alignment_monthly_gain"],
        "months_stable": int(sc.get("months_stable", 0)),
        "observation_budget_monthly": round(obs_b, 2),
        "estimation_error_pts": est_err,
        "tail_entry": tail_entry,
        "coverage_bonus": caps["coverage_bonus"],
        "core_nuclei": caps["core_nuclei"],
        "staff_count": len(staff),
        "max_slots": MAX_STAFF_SLOTS,
        "staff_payroll_m": round(sum(float(m["salary"]) for m in staff), 3),
        "total_monthly_cost_m": round(sum(float(m["salary"]) for m in staff) + obs_b, 3),
        "roles_count": roles_count,
        "tail_prob_98_pct": round(long_tail_exceedance_prob(k_scout, 98, tail_entry=tail_entry) * 100.0, 5),
    }


def long_tail_exceedance_prob(k_cap: float, threshold_p: int, gamma: float = LONG_TAIL_GAMMA, tail_entry: float = 0.24) -> float:
    k_int = int(round(k_cap))
    if threshold_p <= k_int:
        return 0.5
    if threshold_p > 99:
        return 0.0
    weights = {p: math.exp(-gamma * (p - k_int)) for p in range(k_int + 1, 100)}
    total_w = sum(weights.values())
    if total_w <= 0:
        return 0.0
    tail_mass = sum(w for p, w in weights.items() if p >= threshold_p) / total_w
    return tail_entry * tail_mass


def sample_long_tail_rating(k_cap: float, rng: random.Random | None = None, gamma: float = LONG_TAIL_GAMMA, tail_entry: float = 0.24, floor: int = 62) -> int:
    r = rng or random
    k_int = int(max(floor + 2, min(95, round(k_cap))))
    if r.random() < tail_entry and k_int < 99:
        vals = list(range(k_int + 1, 100))
        ws = [math.exp(-gamma * (p - k_int)) for p in vals]
        return r.choices(vals, weights=ws, k=1)[0]
    mean = max(floor + 1.5, k_int - 4.8)
    val = int(round(r.gauss(mean, 3.2)))
    return max(floor, min(k_int, val))


def hire_scout_member(state: dict, member_id: str) -> tuple[bool, str]:
    sc = ensure_scout_v8(state)
    cand = next((c for c in sc["candidates"] if c["id"] == member_id), None)
    if not cand:
        return False, "Profissional de Scout não encontrado no mercado."

    syn_drop = 3.5
    aln_drop = 2.5
    if cand["role"] == "chefe":
        old_chief = next((m for m in sc["staff"] if m["role"] == "chefe"), None)
        if old_chief:
            sc["staff"] = [m for m in sc["staff"] if m["id"] != old_chief["id"]]
            old_chief["tenure_months"] = 0
            sc["candidates"].append(old_chief)
            # Trocar o Coordenador reformula processos e recua bastante a sinergia acumulada!
            syn_drop = 10.5
            aln_drop = 7.5
            sc["months_stable"] = 0
    elif len(sc["staff"]) >= MAX_STAFF_SLOTS:
        return False, f"Limite de {MAX_STAFF_SLOTS} profissionais no Departamento de Scout atingido. Dispense alguém antes."

    sc["candidates"] = [c for c in sc["candidates"] if c["id"] != member_id]
    new_m = deepcopy(cand)
    new_m["tenure_months"] = 0
    sc["staff"].append(new_m)
    sc["synergy_level"] = round(max(20.0, float(sc.get("synergy_level", 26.5)) - syn_drop), 1)
    sc["alignment_level"] = round(max(20.0, float(sc.get("alignment_level", 28.0)) - aln_drop), 1)

    met = compute_scout_metrics(state)
    return True, (
        f"{cand['name']} integrado como {ROLE_LABELS.get(cand['role'], cand['role'])}! "
        f"Adaptação inicial reduziu Sinergia para {met['synergy_score']}% e Aderência para {met['alignment_score']}% "
        f"(evolução estimada: +{met['synergy_monthly_gain']:.1f}/mês até o teto {met['synergy_ceiling']:.0f}% • K_scout {met['k_scout']})."
    )


def fire_scout_member(state: dict, member_id: str) -> tuple[bool, str]:
    sc = ensure_scout_v8(state)
    if len(sc["staff"]) <= 1:
        return False, "O Departamento de Scout precisa manter ao menos 1 profissional ativo."
    mem = next((m for m in sc["staff"] if m["id"] == member_id), None)
    if not mem:
        return False, "Profissional não encontrado na equipe."
    if mem["role"] == "chefe" and sum(1 for m in sc["staff"] if m["role"] == "chefe") <= 1:
        return False, "Para trocar o Coordenador de Scout, contrate diretamente o substituto na lista abaixo."

    sc["staff"] = [m for m in sc["staff"] if m["id"] != member_id]
    tenure = int(mem.get("tenure_months", 1))
    mem["tenure_months"] = 0
    sc["candidates"].append(mem)

    # Demissão quebra rotinas internas (impacto maior se o analista já estava entrosado há muito tempo)
    syn_hit = min(11.0, 6.0 + tenure * 0.18)
    aln_hit = min(8.0, 4.0 + tenure * 0.12)
    sc["synergy_level"] = round(max(20.0, float(sc.get("synergy_level", 26.5)) - syn_hit), 1)
    sc["alignment_level"] = round(max(20.0, float(sc.get("alignment_level", 28.0)) - aln_hit), 1)
    sc["months_stable"] = max(0, int(sc.get("months_stable", 0)) - 6)

    met = compute_scout_metrics(state)
    return True, (
        f"{mem['name']} dispensado do Scout (-{syn_hit:.1f} pts de Sinergia pela quebra de entrosamento). "
        f"Sinergia atual: {met['synergy_score']}% • K_scout: {met['k_scout']}/100."
    )


def update_club_plan(
    state: dict,
    game_model: str,
    acquisition_philosophy: str,
    evaluation_criteria: str,
    observation_budget_monthly: float = 0.35,
) -> tuple[bool, str]:
    """Atualiza os 4 pilares do Planejamento do Scout (aplicando custo real de readaptação ao mudar filosofia/modelo)."""
    sc = ensure_scout_v8(state)
    if (
        game_model not in GAME_MODELS
        or acquisition_philosophy not in ACQUISITION_PHILOSOPHIES
        or evaluation_criteria not in EVALUATION_CRITERIA
    ):
        return False, "Parâmetros inválidos nos 4 pilares do Planejamento Esportivo."

    obs_b = round(max(0.10, min(1.20, float(observation_budget_monthly))), 2)
    old_plan = sc["club_plan"]

    syn_pen = 0.0
    aln_pen = 0.0
    notes = []
    if old_plan.get("game_model") != game_model:
        # Mudar o Modelo de Jogo do Clube exige reescrever os filtros táticos e banco de observação!
        syn_pen += 7.5
        aln_pen += 11.5
        sc["months_stable"] = max(0, int(sc.get("months_stable", 0)) - 8)
        notes.append(f"mudança de Modelo de Jogo para '{GAME_MODELS[game_model]}' (-11,5% Aderência / -7,5% Sinergia por readaptação)")
    if old_plan.get("acquisition_philosophy") != acquisition_philosophy:
        aln_pen += 4.5
        notes.append(f"nova Filosofia '{ACQUISITION_PHILOSOPHIES[acquisition_philosophy]}' (-4,5% Aderência)")
    if old_plan.get("evaluation_criteria") != evaluation_criteria:
        syn_pen += 2.5
        aln_pen += 3.5
        notes.append(f"novo Critério '{EVALUATION_CRITERIA[evaluation_criteria]}' (-3,5% Aderência)")

    state["club_game_model"] = game_model
    sc["club_plan"] = {
        "game_model": game_model,
        "acquisition_philosophy": acquisition_philosophy,
        "evaluation_criteria": evaluation_criteria,
        "observation_budget_monthly": obs_b,
    }
    if syn_pen > 0 or aln_pen > 0:
        sc["synergy_level"] = round(max(20.0, float(sc.get("synergy_level", 26.5)) - syn_pen), 1)
        sc["alignment_level"] = round(max(20.0, float(sc.get("alignment_level", 28.0)) - aln_pen), 1)

    met = compute_scout_metrics(state)
    pen_txt = f" Readaptação: {', '.join(notes)}." if notes else ""
    return True, (
        f"Planejamento de Inteligência Esportiva salvo!{pen_txt} "
        f"Sinergia: {met['synergy_score']}% (teto {met['synergy_ceiling']:.0f}%) • "
        f"Aderência: {met['alignment_score']}% (teto {met['alignment_ceiling']:.0f}%) • "
        f"Margem de erro: ±{met['estimation_error_pts']} OVR • K_scout: {met['k_scout']}/100."
    )
