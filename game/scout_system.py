"""Departamento de Scout Multidisciplinar, Sinergia, Oportunidades e Cauda Longa (v7):
- Substitui o modelo monolítico por núcleos reais:
    * Analistas de Mercado / Olheiros (nacional, sul-americano, global, oportunidades, jovens)
    * Analistas de Dados (Data Analytics)
    * Analistas Táticos
- Cada membro possui atributos, especialidade, personalidade e afinidade com os colegas;
- Planejamento Esportivo / Modelo de Clube definido pelo Presidente (estilo, perfil etário, foco);
- Capacidade Efetiva K_scout = qualidade individual + sinergia interna + aderência ao planejamento;
- Curva de Cauda Longa SEM TETO RÍGIDO:
      p(P | P > K) ∝ exp(-γ * (P - K))
  calibrada com γ = 0,48 para que K=82 achar talento 98–99 seja raríssimo (< 0,05%), mas > 0!
- Aplicada tanto ao Scout quanto à captação de Cotia!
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
    "jovens": "Jovens Promessas (Sub-21)",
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
    {"id": "sc_1", "name": "Renato Vasconcelos", "role": "chefe", "specialty": "nacional", "skill": 58, "salary": 0.05, "personality": "conservador",
     "bio": "Rede tradicional no Brasil; conhece bem as Séries A e B, mas resiste a abordagens ousadas."},
    {"id": "sc_2", "name": "Lucas Prado", "role": "olheiro", "specialty": "oportunidades", "skill": 63, "salary": 0.035, "personality": "pragmatico",
     "bio": "Monitora jogadores em fim de contrato e empréstimos de bom custo-benefício."},
    {"id": "sc_3", "name": "Beatriz Nogueira", "role": "dados", "specialty": "data_analytics", "skill": 66, "salary": 0.04, "personality": "analitico",
     "bio": "Especialista em métricas avançadas de xG, progressão e eficiência física."},
]

SCOUT_CANDIDATES_CATALOG = [
    {"id": "sc_4", "name": "Matías Domínguez (ARG)", "role": "chefe", "specialty": "sul_americano", "skill": 75, "salary": 0.09, "personality": "colaborativo",
     "bio": "Forte captação na Argentina, Uruguai e Colômbia; excelente integrador entre dados e observação in loco."},
    {"id": "sc_5", "name": "André Loureiro (POR)", "role": "chefe", "specialty": "global", "skill": 86, "salary": 0.14, "personality": "analitico",
     "bio": "Coordenador europeu orientado a dados e mercado global; eleva fortemente a precisão e sinergia técnica."},
    {"id": "sc_6", "name": "Fábio Siqueira", "role": "olheiro", "specialty": "oportunidades", "skill": 71, "salary": 0.045, "personality": "pragmatico",
     "bio": "Caçador de barganhas e atletas livres em fim de vínculo na América do Sul e Europa."},
    {"id": "sc_7", "name": "Esteban Morales (URU)", "role": "olheiro", "specialty": "sul_americano", "skill": 78, "salary": 0.06, "personality": "ousado",
     "bio": "Olho clínico para joias sul-americanas sub-23; assume riscos calculados atrás de talentos raros."},
    {"id": "sc_8", "name": "Diogo Carvalho (POR)", "role": "olheiro", "specialty": "global", "skill": 82, "salary": 0.08, "personality": "analitico",
     "bio": "Mapeia ligas secundárias europeias (Portugal, Bélgica, Holanda) e brasileiros sem espaço fora."},
    {"id": "sc_9", "name": "Gustavo Amaral", "role": "olheiro", "specialty": "jovens", "skill": 74, "salary": 0.05, "personality": "colaborativo",
     "bio": "Observador focado em Sub-21 nas Séries B/C/D e torneios de base continentais."},
    {"id": "sc_10", "name": "Rafael Ishikawa", "role": "dados", "specialty": "data_analytics", "skill": 84, "salary": 0.075, "personality": "analitico",
     "bio": "Cientista de dados esportivos; reduz drasticamente a margem de erro dos relatórios de mercado."},
    {"id": "sc_11", "name": "Mariana Tavares", "role": "tatico", "specialty": "tatico", "skill": 77, "salary": 0.055, "personality": "colaborativo",
     "bio": "Analisa vídeo e aderência ao modelo de jogo do treinador e ao planejamento esportivo do clube."},
    {"id": "sc_12", "name": "Sérgio Valente", "role": "tatico", "specialty": "tatico", "skill": 69, "salary": 0.04, "personality": "conservador",
     "bio": "Analista tático experiente, focado em solidez defensiva e atletas prontos."},
    {"id": "sc_13", "name": "Thiago Medeiros", "role": "olheiro", "specialty": "nacional", "skill": 73, "salary": 0.045, "personality": "pragmatico",
     "bio": "Rede capilarizada nos campeonatos estaduais e Séries B/C brasileiras."},
    {"id": "sc_14", "name": "Sofia Lindqvist (SUE)", "role": "dados", "specialty": "data_analytics", "skill": 88, "salary": 0.095, "personality": "ousado",
     "bio": "Modelagem preditiva de potencial de cauda longa; excelente sinergia com perfis analíticos e colaborativos."},
]


def default_club_plan() -> dict:
    return {
        "play_style_focus": "pressao_alta",   # pressao_alta | posse | equilibrado | contra_ataque
        "age_profile": "equilibrado",         # sub23_revenda | equilibrado | prontos_experiencia
        "market_focus": "sul_americano",      # nacional | sul_americano | oportunidades | global
    }


def create_initial_scout_state() -> dict:
    return {
        "chief": deepcopy(data.SCOUT_CHIEFS[0]),  # mantido em sincronia p/ compatibilidade
        "staff": deepcopy(SCOUT_STAFF_SEED),
        "candidates": deepcopy(SCOUT_CANDIDATES_CATALOG),
        "club_plan": default_club_plan(),
        "coach_requests": [],
        "report": [],
        "opportunities": [],
        "last_month": "",
    }


def ensure_scout_v7(state: dict) -> dict:
    sc = state["football"].setdefault("scout", create_initial_scout_state())
    if not sc.get("staff"):
        sc["staff"] = deepcopy(SCOUT_STAFF_SEED)
        # Sincroniza chefe legado se o jogador já tinha trocado na v6
        old_chief = sc.get("chief")
        if old_chief and old_chief.get("name") != sc["staff"][0]["name"]:
            sc["staff"][0]["name"] = old_chief["name"]
            sc["staff"][0]["skill"] = old_chief["skill"]
            sc["staff"][0]["salary"] = old_chief["salary"]
    if not sc.get("candidates"):
        hired_names = {m["name"] for m in sc["staff"]}
        sc["candidates"] = [deepcopy(c) for c in SCOUT_CANDIDATES_CATALOG if c["name"] not in hired_names]
    sc.setdefault("club_plan", default_club_plan())
    sc.setdefault("opportunities", [])
    return sc


def _pair_affinity(p1: str, p2: str) -> int:
    return AFFINITY_MATRIX.get((p1, p2), AFFINITY_MATRIX.get((p2, p1), 2))


def compute_scout_metrics(state: dict) -> dict:
    """Calcula K_scout efetivo combinando qualidade individual + sinergia interna + aderência ao planejamento."""
    sc = ensure_scout_v7(state)
    staff = sc["staff"]
    plan = sc["club_plan"]
    coach = state["football"]["coach"]

    if not staff:
        return {
            "k_scout": 30, "base_skill": 30, "synergy_score": 40, "alignment_score": 40,
            "coverage_bonus": 0, "staff_payroll_m": 0.0, "roles_count": {},
            "tail_prob_98_pct": round(long_tail_exceedance_prob(30, 98) * 100.0, 5),
        }

    # 1. Qualidade individual ponderada
    weights = {"chefe": 1.6, "dados": 1.15, "tatico": 1.10, "olheiro": 1.0}
    w_sum = sum(weights.get(m["role"], 1.0) for m in staff)
    avg_skill = sum(m["skill"] * weights.get(m["role"], 1.0) for m in staff) / max(1.0, w_sum)

    # 2. Sinergia interna (afinidade par-a-par de personalidades + cobertura multidisciplinar)
    pair_scores = []
    for i in range(len(staff)):
        for j in range(i + 1, len(staff)):
            pair_scores.append(_pair_affinity(staff[i]["personality"], staff[j]["personality"]))
    avg_aff = (sum(pair_scores) / len(pair_scores)) if pair_scores else 4.0
    roles_present = {m["role"] for m in staff}
    # Ter os 3 núcleos (olheiro + dados + tático) dá bônus real de sinergia!
    core_nuclei = sum(1 for r in ("olheiro", "dados", "tatico") if r in roles_present)
    coverage_bonus = {0: -6, 1: -2, 2: 3, 3: 8}.get(core_nuclei, 0)
    synergy_score = int(max(20, min(100, round(62 + avg_aff * 3.0 + coverage_bonus * 1.4))))

    # 3. Aderência ao Planejamento Esportivo do clube (foco de mercado + idade + estilo do técnico)
    align = 58.0
    mfocus = plan.get("market_focus", "sul_americano")
    if any(m["specialty"] == mfocus for m in staff):
        align += 16.0
    if plan.get("age_profile") == "sub23_revenda" and any(m["specialty"] in ("jovens", "sul_americano") for m in staff):
        align += 10.0
    elif plan.get("age_profile") == "prontos_experiencia" and any(m["specialty"] in ("nacional", "oportunidades", "global") for m in staff):
        align += 8.0
    else:
        align += 6.0
    if coach.get("preferred_style") == plan.get("play_style_focus"):
        align += 12.0  # Técnico e Planejamento do clube falando a mesma língua!
    else:
        align -= 6.0
    if "tatico" in roles_present:
        align += 6.0
    alignment_score = int(max(25, min(100, round(align))))

    # 4. Impacto do Diretor Executivo de Futebol e orçamento de CT/DM & Scout
    exec_fut = next((e for e in state["politics"]["executives"] if e["role"] == "futebol"), None)
    exec_skill = exec_fut["skill"] if exec_fut else 52
    oper_ratio = state["finance"]["budget"].get("Operação do futebol", 96.0) / 96.0

    # K_scout final (sem teto rígido na amostragem, K_scout fica em [28, 96])
    k_val = (
        avg_skill * 0.56
        + synergy_score * 0.16
        + alignment_score * 0.12
        + exec_skill * 0.08
        + (min(1.35, oper_ratio) * 75.0) * 0.08
    )
    # Bônus de amplitude quando equipe tem 4–6 especialistas
    if len(staff) >= 5:
        k_val += 3.0
    elif len(staff) <= 2:
        k_val -= 4.0

    k_scout = int(max(28, min(96, round(k_val))))
    roles_count = {}
    for m in staff:
        roles_count[m["role"]] = roles_count.get(m["role"], 0) + 1

    # Mantém sc["chief"] sincronizado para compatibilidade com widgets legados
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
        "coverage_bonus": coverage_bonus,
        "core_nuclei": core_nuclei,
        "staff_count": len(staff),
        "max_slots": MAX_STAFF_SLOTS,
        "staff_payroll_m": round(sum(float(m["salary"]) for m in staff), 3),
        "roles_count": roles_count,
        "tail_prob_98_pct": round(long_tail_exceedance_prob(k_scout, 98) * 100.0, 5),
    }


def long_tail_exceedance_prob(k_cap: float, threshold_p: int, gamma: float = LONG_TAIL_GAMMA, tail_entry: float = 0.24) -> float:
    """Probabilidade analítica de descobrir um talento com potencial P >= threshold_p via cauda exponencial:
       p(P | P > K) ∝ exp(-γ * (P - K)), para P em {K+1 .. 99}.
    """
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
    """Amostra qualidade/potencial SEM TETO RÍGIDO:
       - Corpo principal (1 - tail_entry): distribuição gaussiana abaixo/perto de K_cap;
       - Cauda Longa (tail_entry): p(P | P > K) ∝ exp(-γ * (P - K)) até 99 — talentos geracionais
         são extremamente raros (< 0,05% para 98–99 com K=82), mas nunca matematicamente impossíveis (> 0)!
    """
    r = rng or random
    k_int = int(max(floor + 2, min(95, round(k_cap))))
    if r.random() < tail_entry and k_int < 99:
        vals = list(range(k_int + 1, 100))
        ws = [math.exp(-gamma * (p - k_int)) for p in vals]
        return r.choices(vals, weights=ws, k=1)[0]
    mean = max(floor + 2.0, k_int - 4.5)
    val = int(round(r.gauss(mean, 3.4)))
    return max(floor, min(k_int, val))


def hire_scout_member(state: dict, member_id: str) -> tuple[bool, str]:
    sc = ensure_scout_v7(state)
    cand = next((c for c in sc["candidates"] if c["id"] == member_id), None)
    if not cand:
        return False, "Profissional de Scout não encontrado no mercado."
    if cand["role"] == "chefe":
        # Substitui o coordenador atual, devolvendo o anterior ao mercado
        old_chief = next((m for m in sc["staff"] if m["role"] == "chefe"), None)
        if old_chief:
            sc["staff"] = [m for m in sc["staff"] if m["id"] != old_chief["id"]]
            sc["candidates"].append(old_chief)
    elif len(sc["staff"]) >= MAX_STAFF_SLOTS:
        return False, f"Limite de {MAX_STAFF_SLOTS} profissionais no Departamento de Scout atingido. Dispense alguém antes."

    sc["candidates"] = [c for c in sc["candidates"] if c["id"] != member_id]
    sc["staff"].append(cand)
    met = compute_scout_metrics(state)
    return True, (
        f"{cand['name']} contratado como {ROLE_LABELS.get(cand['role'], cand['role'])}! "
        f"K_scout atual: {met['k_scout']}/100 (Sinergia {met['synergy_score']} • Alinhamento {met['alignment_score']})."
    )


def fire_scout_member(state: dict, member_id: str) -> tuple[bool, str]:
    sc = ensure_scout_v7(state)
    if len(sc["staff"]) <= 1:
        return False, "O Departamento de Scout precisa manter ao menos 1 profissional ativo."
    mem = next((m for m in sc["staff"] if m["id"] == member_id), None)
    if not mem:
        return False, "Profissional não encontrado na equipe."
    if mem["role"] == "chefe" and sum(1 for m in sc["staff"] if m["role"] == "chefe") <= 1:
        return False, "Para trocar o Coordenador de Scout, contrate diretamente o substituto na lista abaixo."
    sc["staff"] = [m for m in sc["staff"] if m["id"] != member_id]
    sc["candidates"].append(mem)
    met = compute_scout_metrics(state)
    return True, f"{mem['name']} dispensado do Departamento de Scout. K_scout atual: {met['k_scout']}/100."


def update_club_plan(state: dict, play_style_focus: str, age_profile: str, market_focus: str) -> tuple[bool, str]:
    sc = ensure_scout_v7(state)
    valid_styles = {"pressao_alta", "posse", "equilibrado", "contra_ataque"}
    valid_ages = {"sub23_revenda", "equilibrado", "prontos_experiencia"}
    valid_mkts = {"nacional", "sul_americano", "oportunidades", "global"}
    if play_style_focus not in valid_styles or age_profile not in valid_ages or market_focus not in valid_mkts:
        return False, "Parâmetros de Planejamento Esportivo inválidos."
    sc["club_plan"] = {
        "play_style_focus": play_style_focus,
        "age_profile": age_profile,
        "market_focus": market_focus,
    }
    met = compute_scout_metrics(state)
    return True, (
        f"Planejamento Esportivo do Clube atualizado! Alinhamento do Scout: {met['alignment_score']}/100 • "
        f"K_scout efetivo: {met['k_scout']}/100."
    )
