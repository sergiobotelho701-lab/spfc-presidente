"""Simulação de futebol v5:
- Motor probabilístico Log-Linear de Poisson calibrado com dominância técnica (O_i) e
  modificadores secundários limitados a [-10, +10] (Δ_mod) e penalidade salarial (Π_fin = 6*D_i);
- Simulação 100% simétrica de todos os clubes adversários (Overall, treinador/estilo, adequação
  posicional, físico/dinâmica e situação fiscal com eventuais atrasos salariais);
- Calendário real completo (Jan–Dez, quartas e domingos), tabelas, arquivo histórico, Cotia e Scout.
"""

import math
import random
from copy import deepcopy
from datetime import date, timedelta
from . import data, finance


TACTICS_STYLE = {
    "pressao_alta": {"label": "Pressão Alta", "atk": 2.8, "def": 1.2, "stamina": 1.26, "tempo": 1.12},
    "posse": {"label": "Posse de Bola", "atk": 2.2, "def": 1.6, "stamina": 1.06, "tempo": 0.96},
    "equilibrado": {"label": "Equilibrado", "atk": 1.5, "def": 1.6, "stamina": 1.00, "tempo": 1.00},
    "contra_ataque": {"label": "Contra-Ataque", "atk": 1.3, "def": 2.9, "stamina": 0.94, "tempo": 0.92},
}

MENTALITIES = {
    "ofensiva": {"label": "Ofensiva", "atk": 3.4, "def": -2.4, "tempo": 1.16},
    "balanceada": {"label": "Balanceada", "atk": 0.0, "def": 0.0, "tempo": 1.00},
    "defensiva": {"label": "Defensiva", "atk": -2.4, "def": 3.4, "tempo": 0.86},
}

STYLE_MATCHUP = {
    ("pressao_alta", "posse"): +2.4,
    ("pressao_alta", "contra_ataque"): -2.0,
    ("posse", "contra_ataque"): +1.8,
    ("posse", "pressao_alta"): -2.2,
    ("contra_ataque", "pressao_alta"): +2.4,
    ("contra_ataque", "posse"): -1.6,
    ("equilibrado", "pressao_alta"): +0.5,
    ("equilibrado", "posse"): +0.4,
    ("equilibrado", "contra_ataque"): +0.4,
}

STYLE_TRAITS = {
    "pressao_alta": {
        "ZAG": "Zagueiro veloz para linha alta",
        "LD": "Lateral intenso de vai-e-vem",
        "LE": "Lateral intenso de vai-e-vem",
        "VOL": "Volante combativo de pressão pós-perda",
        "MEI": "Meia dinâmico de chegada na área",
        "ATA": "Atacante móvel que pressiona saída de bola",
        "GOL": "Goleiro ágil com boa saída com os pés",
    },
    "posse": {
        "ZAG": "Zagueiro construtor com passe qualificado",
        "LD": "Lateral associativo para construção por dentro",
        "LE": "Lateral associativo para construção por dentro",
        "VOL": "Volante organizador de primeiro passe",
        "MEI": "Meia criativo de último passe",
        "ATA": "Atacante técnico associativo",
        "GOL": "Goleiro com reposição curta precisa",
    },
    "contra_ataque": {
        "ZAG": "Zagueiro imponente no jogo aéreo",
        "LD": "Lateral sólido na marcação",
        "LE": "Lateral sólido na marcação",
        "VOL": "Volante marcador de proteção à área",
        "MEI": "Meia de transição rápida vertical",
        "ATA": "Atacante veloz para explorar espaços",
        "GOL": "Goleiro seguro em chutes de média distância",
    },
    "equilibrado": {
        "ZAG": "Zagueiro regular e confiável",
        "LD": "Lateral equilibrado (defesa/apoio)",
        "LE": "Lateral equilibrado (defesa/apoio)",
        "VOL": "Volante box-to-box equilibrado",
        "MEI": "Meia versátil de controle de ritmo",
        "ATA": "Atacante finalizador completo",
        "GOL": "Goleiro regular e experiente",
    },
}

CLUB_FINANCIAL_BASE = {
    "Flamengo": 92, "Palmeiras": 92, "Bahia": 86, "Red Bull Bragantino": 86, "Botafogo": 78,
    "Cruzeiro": 77, "Fortaleza": 80, "Athletico-PR": 80, "Mirassol": 78, "Internacional": 66,
    "Grêmio": 67, "Fluminense": 64, "Atlético-MG": 60, "Santos": 58, "Corinthians": 42,
    "Vasco": 46, "Vitória": 62, "Coritiba": 65, "Remo": 58,
    "River Plate (ARG)": 86, "Boca Juniors (ARG)": 82, "Racing (ARG)": 74, "Independiente del Valle (EQU)": 82,
    "Independiente (ARG)": 48, "San Lorenzo (ARG)": 44, "Peñarol (URU)": 72, "Nacional (URU)": 72,
}

OPP_COACH_FIRST = [
    "Rogério", "Abel", "Filipe", "Renato", "Dorival", "Vojvoda", "Artur", "Leonardo",
    "Eduardo", "Fernando", "Gustavo", "Martín", "Gabriel", "Luis", "Mano", "Cuca",
    "Tiago", "Odair", "Cláudio", "Maurício", "Léo", "Jair", "Fábio", "Marcelo",
]
OPP_COACH_LAST = [
    "Ferreira", "Ceni", "Luís", "Paiva", "Jardim", "Seabra", "Barbieri", "Carpini",
    "Diniz", "Menezes", "Hellmann", "Milito", "Quinteros", "Anselmi", "Zubeldía",
    "Ventura", "Carille", "Tencati", "Condé", "Umberto", "Pezzolano", "Ramon",
]


# ---------------------------------------------------------------- Motor Probabilístico Exato (Anexo v5)
def _clamp(val: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, val))


def _poisson_pmf(k: int, lam: float) -> float:
    return math.exp(-lam) * (lam ** k) / math.factorial(k)


def _sample_poisson(lam: float) -> int:
    L = math.exp(-max(0.05, lam))
    k = 0
    p = 1.0
    while p > L:
        k += 1
        p *= random.random()
    return k - 1


def salary_delay_index(delay_months: int, shortfall_pct: float = 0.0) -> float:
    """Índice D_i em [0, 1]: 0=em dia; 0,33=1 mês; 0,66=2 meses; 1,0=3+ meses."""
    mapping = {0: 0.0, 1: 0.33, 2: 0.66}
    d = mapping.get(int(max(0, delay_months)), 1.0)
    if shortfall_pct > 0.0:
        d = max(d, round(min(1.0, shortfall_pct / 35.0), 2))
    return round(_clamp(d, 0.0, 1.0), 2)


def compute_effective_strength(
    overall: float,
    tactical: float,
    positional: float,
    physical_dyn: float,
    delay_index: float,
) -> dict:
    """Fórmula exata do Anexo v5:
       S_eff,i = O_i + Δ_mod,i - Π_fin,i
       Δ_mod,i = 4.0*((T_i-50)/50) + 3.0*((P_i-50)/50) + 3.0*((F_i-50)/50)  em [-10, +10]
       Π_fin,i = 6.0 * D_i
    """
    O = _clamp(float(overall), 0.0, 100.0)
    T = _clamp(float(tactical), 0.0, 100.0)
    P = _clamp(float(positional), 0.0, 100.0)
    F = _clamp(float(physical_dyn), 0.0, 100.0)
    D = _clamp(float(delay_index), 0.0, 1.0)

    mod_t = 4.0 * ((T - 50.0) / 50.0)
    mod_p = 3.0 * ((P - 50.0) / 50.0)
    mod_f = 3.0 * ((F - 50.0) / 50.0)
    delta_mod = _clamp(mod_t + mod_p + mod_f, -10.0, 10.0)
    pi_fin = 6.0 * D
    s_eff = O + delta_mod - pi_fin

    return {
        "O": round(O, 2),
        "T": round(T, 1),
        "P": round(P, 1),
        "F": round(F, 1),
        "D": round(D, 2),
        "mod_t": round(mod_t, 2),
        "mod_p": round(mod_p, 2),
        "mod_f": round(mod_f, 2),
        "delta_mod": round(delta_mod, 2),
        "pi_fin": round(pi_fin, 2),
        "s_eff": round(s_eff, 2),
    }


ALPHA_SENSITIVITY = 0.030
DIXON_COLES_RHO = -0.10
PRESEASON_PENALTIES = (-5.0, -4.16, -3.32, -2.48, -1.64, -0.80)


def compute_match_lambdas(s_eff_home: float, s_eff_away: float, home_adv: float = 3.0) -> tuple[float, float, float]:
    """Modelo Log-Linear v6 (sensibilidade α = 0,030):
       ΔS = (S_eff,A + H) - S_eff,B
       λ_A = 1.25 * exp(0.030 * ΔS),  λ_B = 1.25 * exp(-0.030 * ΔS)
    """
    delta_s = (float(s_eff_home) + float(home_adv)) - float(s_eff_away)
    lam_home = _clamp(1.25 * math.exp(ALPHA_SENSITIVITY * delta_s), 0.05, 8.0)
    lam_away = _clamp(1.25 * math.exp(-ALPHA_SENSITIVITY * delta_s), 0.05, 8.0)
    return lam_home, lam_away, round(delta_s, 2)


def compute_dixon_coles_matrix(
    lam_a: float,
    lam_b: float,
    rho: float = DIXON_COLES_RHO,
    max_goals: int = 8,
) -> tuple[list[list[float]], float]:
    """Matriz conjunta 9x9 (x, y in {0..8}) com correlação Dixon & Coles (1997):
       ρ_eff = max(ρ, -0.80 / max(λ_A, λ_B, 1.0))
       τ(0,0) = 1 - λ_A λ_B ρ_eff; τ(0,1) = 1 + λ_A ρ_eff;
       τ(1,0) = 1 + λ_B ρ_eff;     τ(1,1) = 1 - ρ_eff; τ(x,y) = 1 demais.
    """
    rho_eff = max(float(rho), -0.80 / max(float(lam_a), float(lam_b), 1.0))
    pa_list = [_poisson_pmf(x, lam_a) for x in range(max_goals + 1)]
    pb_list = [_poisson_pmf(y, lam_b) for y in range(max_goals + 1)]

    mat: list[list[float]] = []
    total = 0.0
    for x in range(max_goals + 1):
        row: list[float] = []
        for y in range(max_goals + 1):
            if x == 0 and y == 0:
                tau = 1.0 - lam_a * lam_b * rho_eff
            elif x == 0 and y == 1:
                tau = 1.0 + lam_a * rho_eff
            elif x == 1 and y == 0:
                tau = 1.0 + lam_b * rho_eff
            elif x == 1 and y == 1:
                tau = 1.0 - rho_eff
            else:
                tau = 1.0
            p = max(0.0, tau * pa_list[x] * pb_list[y])
            row.append(p)
            total += p
        mat.append(row)

    norm = max(1e-12, total)
    for x in range(max_goals + 1):
        for y in range(max_goals + 1):
            mat[x][y] /= norm
    return mat, round(rho_eff, 4)


def sample_dixon_coles_score(lam_a: float, lam_b: float, rho: float = DIXON_COLES_RHO) -> tuple[int, int]:
    """Sorteia o placar (x, y) diretamente da matriz conjunta 9x9 normalizada de Dixon-Coles."""
    mat, _ = compute_dixon_coles_matrix(lam_a, lam_b, rho=rho, max_goals=8)
    r = random.random()
    acc = 0.0
    for x, row in enumerate(mat):
        for y, prob in enumerate(row):
            acc += prob
            if r <= acc:
                return x, y
    return 0, 0


def compute_poisson_probs(lam_a: float, lam_b: float, rho: float = DIXON_COLES_RHO) -> dict:
    mat, rho_eff = compute_dixon_coles_matrix(lam_a, lam_b, rho=rho, max_goals=8)
    p_win = p_draw = p_loss = 0.0
    for ga, row in enumerate(mat):
        for gb, pj in enumerate(row):
            if ga > gb:
                p_win += pj
            elif ga == gb:
                p_draw += pj
            else:
                p_loss += pj
    return {
        "win": round(p_win * 100.0, 1),
        "draw": round(p_draw * 100.0, 1),
        "loss": round(p_loss * 100.0, 1),
        "xg_a": round(lam_a, 2),
        "xg_b": round(lam_b, 2),
        "p_00": round(mat[0][0] * 100.0, 1),
        "p_11": round(mat[1][1] * 100.0, 1),
        "rho_eff": rho_eff,
    }


def _days_since_last_match(last_date: str | None, cur_date: str | None) -> int:
    if not last_date or not cur_date:
        return 999
    try:
        y1, m1, d1 = [int(x) for x in last_date.split("-")]
        y2, m2, d2 = [int(x) for x in cur_date.split("-")]
        return max(0, (date(y2, m2, d2) - date(y1, m1, d1)).days)
    except Exception:
        return 999


def is_serie_a_club(state: dict, name: str) -> bool:
    if name == "São Paulo":
        return True
    br_table = state.get("football", {}).get("competitions", {}).get("brasileirao", {}).get("table", {})
    if br_table:
        return name in br_table
    return name in data.SERIE_A


def preseason_rhythm_penalty(is_serie_a: bool, season_matches_played: int, date_str: str | None) -> float:
    """Penalidade decrescente de pré-temporada (Jan/Fev) nos 6 primeiros jogos oficiais de clubes da Série A:
       Jogo 1: -5,0 até Jogo 6: -0,8. Equipes do interior (não Série A) treinam desde novembro -> 0,0.
    """
    if not is_serie_a or season_matches_played < 0 or season_matches_played >= len(PRESEASON_PENALTIES):
        return 0.0
    if date_str:
        try:
            month = int(date_str.split("-")[1])
            if month not in (1, 2):
                return 0.0
        except Exception:
            pass
    return PRESEASON_PENALTIES[season_matches_played]


def sequence_fatigue_penalty(days_since: int, repeated_starters: int) -> float:
    """Penalidade de desgaste por sequência curta (<= 3 dias) quando o técnico repete titulares sem rotação:
       - 7 a 11 repetidos: -3,0 até -5,0 em S_eff;
       - 6 repetidos (rotação parcial): -1,5;
       - <= 5 repetidos (rotação efetiva): 0,0.
    """
    if days_since > 3:
        return 0.0
    if repeated_starters >= 7:
        return round(-(3.0 + (min(11, repeated_starters) - 7) * 0.5), 2)
    if repeated_starters == 6:
        return -1.5
    return 0.0


# ---------------------------------------------------------------- Simulação Simétrica dos Clubes Adversários
def _team_strength(name: str) -> int:
    for pool in (data.SERIE_A, data.SERIE_B, data.PAULISTAO, data.LIBERTADORES_POOL, data.SULAMERICANA_POOL):
        if name in pool:
            return pool[name]
    return 70


def _build_opponent_club(name: str, base_ovr: int, seed_offset: int = 0) -> dict:
    rng = random.Random(sum(ord(ch) for ch in name) * 31 + seed_offset + 2027)
    style = data.TEAM_STYLES.get(name)
    if not style:
        style = "posse" if base_ovr >= 75 else ("contra_ataque" if base_ovr <= 66 else rng.choice(["equilibrado", "contra_ataque", "pressao_alta"]))
    fin_h = CLUB_FINANCIAL_BASE.get(name, int(_clamp(44 + (base_ovr - 58) * 1.4 + rng.randint(-10, 10), 35, 86)))
    coach_tac = int(_clamp(base_ovr + rng.randint(-6, 7), 48, 86))
    delay_m = 1 if (fin_h <= 46 and rng.random() < 0.40) else 0
    return {
        "name": name,
        "overall": float(base_ovr),
        "coach_name": f"{rng.choice(OPP_COACH_FIRST)} {rng.choice(OPP_COACH_LAST)}",
        "coach_tatica": coach_tac,
        "coach_adaptability": rng.randint(35, 82),
        "style": style,
        "positional_fit": round(rng.uniform(76.0, 94.0), 1),
        "fitness": round(rng.uniform(82.0, 94.0), 1),
        "morale": round(rng.uniform(56.0, 76.0), 1),
        "streak": 0,
        "financial_health": fin_h,
        "salary_delay_months": delay_m,
        "season_matches_played": 0,
        "last_match_date": None,
        "rotated_last": False,
    }


def create_opponent_clubs() -> dict:
    """Cria a estrutura simétrica para todos os clubes adversários das 4 competições."""
    clubs = {}
    for pool in (data.SERIE_A, data.SERIE_B, data.PAULISTAO, data.LIBERTADORES_POOL, data.SULAMERICANA_POOL):
        for name, ovr in pool.items():
            if name != "São Paulo" and name not in clubs:
                clubs[name] = _build_opponent_club(name, ovr)
    return clubs


def get_opponent_club(state: dict, name: str) -> dict:
    clubs = state["football"].setdefault("clubs", {})
    if name not in clubs:
        clubs[name] = _build_opponent_club(name, _team_strength(name))
    return clubs[name]


def evaluate_opponent_strength(
    state: dict,
    name: str,
    vs_style: str | None = None,
    match_date: str | None = None,
    is_minor_match: bool = False,
) -> dict:
    """Calcula S_eff do adversário com a EXATA MESMA fórmula aplicada ao São Paulo,
       incluindo ritmo de pré-temporada (Série A) e rotação/fadiga em sequência <= 3 dias.
    """
    club = get_opponent_club(state, name)
    cur_date = match_date or state.get("date")
    days_since = _days_since_last_match(club.get("last_match_date"), cur_date)
    is_sa = is_serie_a_club(state, name)
    pre_pen = preseason_rhythm_penalty(is_sa, int(club.get("season_matches_played", 0)), cur_date)

    # Decisão de rotação da IA do adversário quando intervalo <= 3 dias
    rotated = False
    ovr_eff = float(club["overall"])
    seq_pen = 0.0
    if days_since <= 3:
        if (is_minor_match or club["fitness"] < 76.0) and club.get("coach_adaptability", 55) >= 44:
            rotated = True
            ovr_eff = max(50.0, ovr_eff - 2.3)  # banco tem menor OVR mas evita desgaste severo
            seq_pen = 0.0
        else:
            seq_pen = -4.2 if club["fitness"] < 78.0 else -3.4

    matchup = STYLE_MATCHUP.get((club["style"], vs_style), 0.0) if vs_style else 0.0
    t_idx = _clamp(club["coach_tatica"] + matchup * 3.0, 0.0, 100.0)
    p_idx = _clamp(club["positional_fit"], 0.0, 100.0)
    streak_idx = _clamp(50.0 + club["streak"] * 8.0, 0.0, 100.0)
    f_idx = _clamp(0.50 * club["fitness"] + 0.38 * club["morale"] + 0.12 * streak_idx, 0.0, 100.0)
    d_idx = salary_delay_index(club["salary_delay_months"])
    res = compute_effective_strength(ovr_eff, t_idx, p_idx, f_idx, d_idx)
    s_eff_adj = round(res["s_eff"] + pre_pen + seq_pen, 2)
    return {
        **res,
        "s_eff": s_eff_adj,
        "preseason_pen": pre_pen,
        "seq_fatigue_pen": seq_pen,
        "rotated": rotated,
        "days_since_match": days_since,
        "name": club["name"],
        "coach_name": club["coach_name"],
        "style": club["style"],
        "style_label": TACTICS_STYLE.get(club["style"], TACTICS_STYLE["equilibrado"])["label"],
        "financial_health": club["financial_health"],
        "salary_delay_months": club["salary_delay_months"],
        "fitness": round(club["fitness"], 1),
        "morale": round(club["morale"], 1),
        "streak": club["streak"],
    }


def _update_opponent_after_match(state: dict, name: str, goals_for: int, goals_against: int, rotated: bool = False) -> None:
    if name == "São Paulo":
        return
    club = get_opponent_club(state, name)
    won = goals_for > goals_against
    lost = goals_for < goals_against
    club["morale"] = round(_clamp(club["morale"] + (4.0 if won else (-4.0 if lost else 0.0)), 22.0, 95.0), 1)
    club["streak"] = max(1, club["streak"] + 1) if won else (min(-1, club["streak"] - 1) if lost else 0)
    stamina_cost = TACTICS_STYLE.get(club["style"], TACTICS_STYLE["equilibrado"])["stamina"]
    if rotated:
        club["fitness"] = round(_clamp(club["fitness"] + 3.0, 62.0, 98.0), 1)
    else:
        club["fitness"] = round(_clamp(club["fitness"] - random.uniform(4.5, 8.0) * stamina_cost + 4.0, 56.0, 98.0), 1)
    club["season_matches_played"] = int(club.get("season_matches_played", 0)) + 1
    club["last_match_date"] = state.get("date")
    club["rotated_last"] = rotated


def update_opponents_monthly(state: dict) -> None:
    """Atualiza mensalmente o físico, adequação posicional e situação fiscal/atrasos de todos os rivais."""
    clubs = state["football"].setdefault("clubs", create_opponent_clubs())
    for club in clubs.values():
        club["fitness"] = round(_clamp(club["fitness"] + random.uniform(5.0, 10.0), 68.0, 96.0), 1)
        club["positional_fit"] = round(_clamp(club["positional_fit"] + random.uniform(-4.5, 4.5), 68.0, 96.0), 1)
        # Dinâmica fiscal realista: clubes saudáveis pagam em dia; clubes pressionados podem atrasar salários
        fh = club["financial_health"]
        if fh < 55:
            if random.random() < (58 - fh) / 85.0:
                club["salary_delay_months"] = min(3, club["salary_delay_months"] + 1)
                club["morale"] = round(max(22.0, club["morale"] - 5.0), 1)
            elif club["salary_delay_months"] > 0 and random.random() < 0.35:
                club["salary_delay_months"] -= 1
        elif club["salary_delay_months"] > 0:
            if random.random() < 0.60:
                club["salary_delay_months"] -= 1
        elif fh < 66 and random.random() < 0.06:
            club["salary_delay_months"] = 1


def _sim_neutral_score(
    state: dict,
    home_name: str,
    away_name: str,
    knockout: bool = False,
    is_minor_match: bool = False,
) -> tuple[int, int, tuple[int, int] | None]:
    """Simula jogos entre clubes adversários usando a matriz conjunta Dixon-Coles 9x9 e α=0,030."""
    ch = get_opponent_club(state, home_name)
    ca = get_opponent_club(state, away_name)
    eh = evaluate_opponent_strength(state, home_name, vs_style=ca["style"], match_date=state.get("date"), is_minor_match=is_minor_match)
    ea = evaluate_opponent_strength(state, away_name, vs_style=ch["style"], match_date=state.get("date"), is_minor_match=is_minor_match)
    la, lb, _ = compute_match_lambdas(eh["s_eff"], ea["s_eff"], home_adv=3.0)
    ga, gb = sample_dixon_coles_score(la, lb)
    _update_opponent_after_match(state, home_name, ga, gb, rotated=eh["rotated"])
    _update_opponent_after_match(state, away_name, gb, ga, rotated=ea["rotated"])
    pen = None
    if knockout and ga == gb:
        pa, pb = random.randint(3, 5), random.randint(3, 5)
        if pa == pb:
            if random.random() < (0.5 + (eh["s_eff"] - ea["s_eff"]) * 0.008):
                pa += 1
            else:
                pb += 1
        pen = (pa, pb)
    return ga, gb, pen


def _match_winner(home: str, away: str, gh: int, ga: int, pen: tuple[int, int] | None) -> str:
    if gh > ga:
        return home
    if ga > gh:
        return away
    if pen and pen[0] > pen[1]:
        return home
    return away


def _make_table_row(team: str) -> dict:
    return {"team": team, "j": 0, "v": 0, "e": 0, "d": 0, "gp": 0, "gc": 0, "pts": 0}


def _apply_table_result(table: dict, home: str, away: str, gh: int, ga: int) -> None:
    rh, ra = table[home], table[away]
    rh["j"] += 1; ra["j"] += 1
    rh["gp"] += gh; rh["gc"] += ga
    ra["gp"] += ga; ra["gc"] += gh
    if gh > ga:
        rh["v"] += 1; rh["pts"] += 3; ra["d"] += 1
    elif ga > gh:
        ra["v"] += 1; ra["pts"] += 3; rh["d"] += 1
    else:
        rh["e"] += 1; rh["pts"] += 1; ra["e"] += 1; ra["pts"] += 1


def sort_table(table_dict: dict) -> list[dict]:
    return sorted(table_dict.values(), key=lambda r: (r["pts"], r["v"], r["gp"] - r["gc"], r["gp"]), reverse=True)


# ---------------------------------------------------------------- Geração de datas do calendário anual
def _nth_weekday_on_or_after(year: int, month: int, day: int, weekday: int) -> date:
    d = date(year, month, day)
    delta = (weekday - d.weekday()) % 7
    return d + timedelta(days=delta)


def _generate_season_dates(season: int) -> dict:
    """Gera datas reais sem colisões para todas as 4 competições (Jan–Dez, quartas e domingos)."""
    # 1. Paulistão: 12 rodadas (Jan 17 a Fev 28) + Quartas, Semi e Final em Março
    d_start = _nth_weekday_on_or_after(season, 1, 14, 6)  # primeiro domingo >= 14/01
    pau_dates = []
    cur = d_start
    while len(pau_dates) < 12:
        pau_dates.append(cur.isoformat())
        cur = cur + timedelta(days=3 if cur.weekday() == 6 else 4)  # Dom -> Qua -> Dom
    # Quartas, Semi e Final nos próximos 3 domingos (Março)
    ko_sun = cur if cur.weekday() == 6 else (cur + timedelta(days=(6 - cur.weekday())))
    pau_ko_dates = [
        ko_sun.isoformat(),
        (ko_sun + timedelta(days=7)).isoformat(),
        (ko_sun + timedelta(days=14)).isoformat(),
    ]

    # 2. Datas fixas de Copa do Brasil (5 datas, quartas/domingos livres)
    cdb_dates = [
        _nth_weekday_on_or_after(season, 3, 25, 2).isoformat(),   # 3ª Fase (fim de março)
        _nth_weekday_on_or_after(season, 5, 17, 2).isoformat(),   # Oitavas (maio)
        _nth_weekday_on_or_after(season, 7, 19, 2).isoformat(),   # Quartas (julho)
        _nth_weekday_on_or_after(season, 10, 11, 2).isoformat(),  # Semifinal (outubro)
        _nth_weekday_on_or_after(season, 11, 8, 2).isoformat(),   # Final (novembro)
    ]

    # 3. Datas da Continental (6 rodadas de grupos + Oitavas, Quartas, Semi, Final = 10 datas)
    cont_group_dates = [
        _nth_weekday_on_or_after(season, 4, 5, 2).isoformat(),
        _nth_weekday_on_or_after(season, 4, 19, 2).isoformat(),
        _nth_weekday_on_or_after(season, 5, 3, 2).isoformat(),
        _nth_weekday_on_or_after(season, 5, 24, 2).isoformat(),
        _nth_weekday_on_or_after(season, 6, 7, 2).isoformat(),
        _nth_weekday_on_or_after(season, 6, 21, 2).isoformat(),
    ]
    cont_ko_dates = [
        _nth_weekday_on_or_after(season, 8, 9, 2).isoformat(),    # Oitavas
        _nth_weekday_on_or_after(season, 9, 13, 2).isoformat(),   # Quartas
        _nth_weekday_on_or_after(season, 10, 25, 2).isoformat(),  # Semifinal
        _nth_weekday_on_or_after(season, 11, 22, 2).isoformat(),  # Final
    ]

    reserved = set(pau_dates + pau_ko_dates + cdb_dates + cont_group_dates + cont_ko_dates)

    # 4. Brasileirão: exatamente 38 datas entre início de Abril e início de Dezembro sem colidir com reserved
    br_start = _nth_weekday_on_or_after(season, 4, 1, 6)  # primeiro domingo de abril
    sundays = []
    wednesdays = []
    d = br_start
    end_limit = date(season, 12, 8)
    while d <= end_limit:
        iso = d.isoformat()
        if iso not in reserved:
            if d.weekday() == 6:
                sundays.append(iso)
            elif d.weekday() == 2:
                wednesdays.append(iso)
        d += timedelta(days=1)

    # Usa todos os domingos (~35) + quartas espaçadas para completar exatamente 38 rodadas
    need_wed = max(0, 38 - len(sundays))
    step = max(1, len(wednesdays) // max(1, need_wed))
    picked_wed = [wednesdays[i] for i in range(0, len(wednesdays), step)][:need_wed]
    # Se ainda faltar, completa com as quartas restantes
    for w in wednesdays:
        if len(sundays) + len(picked_wed) >= 38:
            break
        if w not in picked_wed:
            picked_wed.append(w)

    br_dates = sorted(sundays + picked_wed)[:38]
    return {
        "pau_group": pau_dates,
        "pau_ko": pau_ko_dates,
        "cdb": cdb_dates,
        "cont_group": cont_group_dates,
        "cont_ko": cont_ko_dates,
        "br": br_dates,
    }


def _round_robin_pairs(teams: list[str], rounds: int) -> list[list[tuple[str, str]]]:
    """Gera rodadas completas de todos contra todos (método do círculo)."""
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
                if (r + i) % 2 == 0:
                    pairs.append((a, b))
                else:
                    pairs.append((b, a))
        out.append(pairs)
        t = [t[0]] + [t[-1]] + t[1:-1]
    return out


# ---------------------------------------------------------------- Criação da temporada e competições
def create_season_competitions(
    season: int,
    continental: str = "Sul-Americana",
    serie_a_clubs: dict | None = None,
) -> dict:
    dates = _generate_season_dates(season)

    # 1. Paulistão (16 clubes, 12 rodadas + Quartas/Semi/Final)
    pau_teams = ["São Paulo"] + list(data.PAULISTAO.keys())[:15]
    pau_table = {t: _make_table_row(t) for t in pau_teams}
    pau_rr = _round_robin_pairs(pau_teams, 12)
    pau_schedule = []
    for idx, pairs in enumerate(pau_rr):
        sp_pair = next(((h, a) for h, a in pairs if "São Paulo" in (h, a)), None)
        opp = sp_pair[1] if sp_pair[0] == "São Paulo" else sp_pair[0]
        home = sp_pair[0] == "São Paulo"
        pau_schedule.append({
            "round": idx + 1, "date": dates["pau_group"][idx], "pairs": pairs,
            "opp": opp, "opp_str": _team_strength(opp), "home": home, "played": False, "score": None,
        })

    # 2. Brasileirão Série A (20 clubes, 38 rodadas completas)
    sa_map = deepcopy(serie_a_clubs) if serie_a_clubs else deepcopy(data.SERIE_A)
    br_teams = ["São Paulo"] + [t for t in sa_map.keys() if t != "São Paulo"][:19]
    br_table = {t: _make_table_row(t) for t in br_teams}
    turno = _round_robin_pairs(br_teams, 19)
    returno = [[(a, h) for (h, a) in r] for r in turno]
    all_br_pairs = turno + returno
    br_schedule = []
    for idx, pairs in enumerate(all_br_pairs):
        sp_pair = next(((h, a) for h, a in pairs if "São Paulo" in (h, a)), None)
        opp = sp_pair[1] if sp_pair[0] == "São Paulo" else sp_pair[0]
        home = sp_pair[0] == "São Paulo"
        br_schedule.append({
            "round": idx + 1, "date": dates["br"][idx], "pairs": pairs,
            "opp": opp, "opp_str": _team_strength(opp), "home": home, "played": False, "score": None,
        })

    # 3. Copa do Brasil (3ª Fase -> Oitavas -> Quartas -> Semi -> Final)
    cdb_pool = [t for t in data.COPA_BR_POOL.keys() if t != "São Paulo"]
    random.shuffle(cdb_pool)
    cdb_32 = ["São Paulo"] + cdb_pool[:31]
    cdb_r1_pairs = [(cdb_32[i], cdb_32[i + 1]) for i in range(0, 32, 2)]
    cdb_stages = ["3ª Fase", "Oitavas de Final", "Quartas de Final", "Semifinal", "Final"]

    # 4. Continental (Grupo de 4 times com 6 rodadas ida/volta + Oitavas -> Final)
    cont_pool = data.LIBERTADORES_POOL if continental == "Libertadores" else data.SULAMERICANA_POOL
    cont_all = list(cont_pool.keys())
    random.shuffle(cont_all)
    group_teams = ["São Paulo"] + cont_all[:3]
    group_table = {t: _make_table_row(t) for t in group_teams}
    g_turno = _round_robin_pairs(group_teams, 3)
    g_ret = [[(a, h) for (h, a) in r] for r in g_turno]
    g_all = g_turno + g_ret
    cont_group_sched = []
    for idx, pairs in enumerate(g_all):
        sp_pair = next(((h, a) for h, a in pairs if "São Paulo" in (h, a)), None)
        opp = sp_pair[1] if sp_pair[0] == "São Paulo" else sp_pair[0]
        home = sp_pair[0] == "São Paulo"
        cont_group_sched.append({
            "round": idx + 1, "date": dates["cont_group"][idx], "pairs": pairs,
            "opp": opp, "opp_str": _team_strength(opp), "home": home, "played": False, "score": None,
        })

    return {
        "season": season,
        "paulistao": {
            "name": "Paulistão",
            "table": pau_table,
            "schedule": pau_schedule,
            "ko_dates": dates["pau_ko"],  # [Quartas, Semi, Final]
            "bracket": {"Quartas de Final": [], "Semifinal": [], "Final": []},
            "ko_stage_idx": 0,            # 0=Quartas, 1=Semi, 2=Final, 3=Concluído
            "spfc_alive": True,
            "champion": None,
            "result": None,
        },
        "brasileirao": {
            "name": "Brasileirão Série A",
            "table": br_table,
            "round": 0,
            "schedule": br_schedule,
            "champion": None,
            "result": None,
            "relegated": [],
        },
        "copa_brasil": {
            "name": "Copa do Brasil",
            "stages": cdb_stages,
            "dates": dates["cdb"],
            "stage_idx": 0,
            "current_pairs": cdb_r1_pairs,
            "bracket": {st: [] for st in cdb_stages},
            "spfc_alive": True,
            "champion": None,
            "result": None,
        },
        "continental": {
            "name": continental,
            "group_table": group_table,
            "group_schedule": cont_group_sched,
            "ko_stages": ["Oitavas de Final", "Quartas de Final", "Semifinal", "Final"],
            "ko_dates": dates["cont_ko"],
            "ko_stage_idx": 0,
            "current_pairs": [],
            "bracket": {"Oitavas de Final": [], "Quartas de Final": [], "Semifinal": [], "Final": []},
            "other_pool": cont_all[3:],
            "spfc_alive": True,
            "champion": None,
            "result": None,
        },
    }


# ---------------------------------------------------------------- Inicialização do futebol, Cotia e Scout
def _generate_cotia_academy(start_id: int, count: int = 10) -> tuple[list[dict], int]:
    rng = random.Random(2027)
    positions = ["GOL", "ZAG", "ZAG", "LD", "LE", "VOL", "MEI", "MEI", "ATA", "ATA"]
    traits = ["Veloz", "Técnico", "Liderança", "Finalizador", "Versátil", "Intenso", "Bola Parada", "Construtor"]
    academy = []
    used = set()
    for i in range(count):
        pos = positions[i % len(positions)]
        for _ in range(20):
            name = f"{rng.choice(data.FIRST_NAMES)} {rng.choice(data.LAST_NAMES)}"
            if name not in used:
                used.add(name)
                break
        age = rng.randint(16, 19)
        ovr = rng.randint(56, 63)
        pot = rng.randint(73, 86)
        academy.append({
            "id": start_id + i,
            "name": name,
            "pos": pos,
            "age": age,
            "ovr": ovr,
            "pot": pot,
            "readiness": rng.randint(35, 82),  # 0-100; treinador promove quando >= 86
            "trait": rng.choice(traits),
        })
    return academy, start_id + count + 5


def create_initial_football() -> dict:
    cotia_names = {"Pablo Maia", "Ryan Francisco", "Pedro Ferreira", "Lucas Moura", "Pedro Lima", "João Pedro",
                   "Isac", "Osório", "Igor Felisberto", "Nicolas", "Djhordney", "Lucca", "Gustavo Santana"}
    squad = []
    for idx, p in enumerate(data.PLAYERS, start=1):
        name, pos, age, ovr, pot, sal, c_end, val = p
        is_cotia = age <= 20 or name in cotia_names
        if is_cotia:
            acq, bv, mam = 0.0, 0.0, 0.0
        else:
            rem_years = max(1, c_end - data.FIRST_SEASON + 1)
            acq = round(max(2.0, val * 0.85), 1)
            bv = round(acq * (rem_years / max(3.0, rem_years + 1.0)), 2)
            mam = round(bv / (rem_years * 12.0), 3)
        squad.append({
            "id": idx, "name": name, "pos": pos, "age": age, "ovr": ovr, "pot": pot,
            "salary": sal, "contract_end": c_end, "value": val,
            "acquisition_cost": acq, "book_value": bv, "monthly_amort": mam,
            "fitness": 95, "morale": 68, "injured": 0, "goals": 0, "assists": 0, "apps": 0,
            "cotia": is_cotia,
        })

    academy, next_id = _generate_cotia_academy(len(squad) + 1, count=10)
    coach = deepcopy(data.COACH_INITIAL)
    coach.setdefault("confidence", 72)
    fb = {
        "next_player_id": next_id,
        "squad": squad,
        "coach": coach,
        "cotia_academy": academy,
        "cotia_promoted_log": [],
        "scout": {
            "chief": deepcopy(data.SCOUT_CHIEFS[0]),
            "coach_requests": [],
            "report": [],
            "last_month": "",
        },
        "incoming_offers": [],
        "competitions": create_season_competitions(data.FIRST_SEASON, continental="Sul-Americana"),
        "clubs": create_opponent_clubs(),
        "season_archive": [],
        "serie_a_pool": deepcopy(data.SERIE_A),
        "last_match": None,
        "history": [],
        "position_history": [],
        "titles": [],
        "streak": 0,
        "consecutive_losses": 0,
        "season_matches_played": 0,
        "last_match_date": None,
        "last_lineup_ids": [],
        "pitch_condition": 88,
        "yellow_cards": 0,
        "red_cards": 0,
        "home_attendances": [],
    }
    return fb


# ---------------------------------------------------------------- Scout guiado pelo Treinador + Cotia automática
def derive_coach_requests(state: dict) -> list[dict]:
    """O treinador analisa o elenco e define as posições/características que o Scout deve procurar."""
    fb = state["football"]
    coach = fb["coach"]
    style = coach["preferred_style"]
    slots = data.FORMATIONS.get(coach["preferred_formation"], data.FORMATIONS["4-3-3"])
    needed_by_pos = {}
    for s in slots:
        needed_by_pos[s] = needed_by_pos.get(s, 0) + 1

    # Avalia lacuna de cada posição: poucos atletas, média de idade alta ou OVR abaixo de 72
    scores = []
    for pos in ("GOL", "ZAG", "LD", "LE", "VOL", "MEI", "ATA"):
        ps = sorted([p for p in fb["squad"] if p["pos"] == pos], key=lambda x: x["ovr"], reverse=True)
        req_n = needed_by_pos.get(pos, 1)
        top_ovr = sum(p["ovr"] for p in ps[:req_n]) / max(1, min(len(ps), req_n)) if ps else 55
        avg_age = sum(p["age"] for p in ps[:req_n]) / max(1, min(len(ps), req_n)) if ps else 30
        depth_pen = max(0, (req_n * 2) - len(ps)) * 4.5
        age_pen = max(0, avg_age - 30) * 1.4
        urgency = (76 - top_ovr) + depth_pen + age_pen
        scores.append((urgency, pos, top_ovr, avg_age))

    scores.sort(reverse=True)
    requests = []
    trait_map = STYLE_TRAITS.get(style, STYLE_TRAITS["equilibrado"])
    for idx, (urg, pos, top_ovr, avg_age) in enumerate(scores[:3]):
        prio = "Alta" if idx == 0 else ("Média" if idx == 1 else "Complementar")
        age_pref = "Sub-26 (rejuvenescimento)" if avg_age >= 30 else "22 a 29 anos (pronto para jogar)"
        requests.append({
            "pos": pos,
            "priority": prio,
            "characteristic": trait_map.get(pos, "Perfil adequado ao esquema"),
            "age_profile": age_pref,
            "desc": f"{pos} — {trait_map.get(pos, 'Reforço')} ({age_pref})",
        })
    return requests


def scout_capacity(state: dict) -> int:
    """Capacidade do Departamento de Scout (0–100): afeta qualidade e precisão do relatório mensal."""
    fb = state["football"]
    chief = fb["scout"]["chief"]
    exec_fut = next((e for e in state["politics"]["executives"] if e["role"] == "futebol"), None)
    oper_ratio = state["finance"]["budget"].get("Operação do futebol", 96.0) / 96.0

    cap = chief["skill"] * 0.60
    cap += (exec_fut["skill"] if exec_fut else 52) * 0.22
    cap += (oper_ratio * 70.0) * 0.18
    return int(max(25, min(98, round(cap))))


def refresh_monthly_scout_report(state: dict) -> list[dict]:
    """Atualiza mensalmente a lista de atletas observados pelo Scout com base nos pedidos do treinador."""
    fb = state["football"]
    reqs = derive_coach_requests(state)
    fb["scout"]["coach_requests"] = reqs
    cap = scout_capacity(state)

    # Probabilidades reais guiadas pela capacidade do Scout
    n_targets = 8 + (cap // 22)  # 9 a 12 atletas por mês
    used_names = {p["name"] for p in fb["squad"]}
    report = []
    rng = random.Random()

    for i in range(n_targets):
        req = reqs[i % len(reqs)]
        pos = req["pos"]
        for _ in range(25):
            name = f"{rng.choice(data.FIRST_NAMES)} {rng.choice(data.LAST_NAMES)}"
            if name not in used_names:
                used_names.add(name)
                break

        age = rng.randint(19, 25) if "Sub-26" in req["age_profile"] else rng.randint(22, 30)

        # Capacidade do scout altera a distribuição de qualidade (OVR e POT)!
        # cap=50 -> média ~69.5; cap=85 -> média ~74.5 + chance real de achar joias 78-81
        mean_ovr = 64.5 + (cap / 100.0) * 11.5
        ovr = int(max(62, min(82, round(rng.gauss(mean_ovr, 3.2)))))
        pot_bonus = rng.randint(5, 13) if age <= 23 else rng.randint(0, 4)
        if cap >= 75 and rng.random() < 0.25:
            pot_bonus += 3
        pot = max(ovr, min(88, ovr + pot_bonus))

        # Chance de achar jogador livre no mercado sobe com scout melhor
        free_prob = 0.10 + (cap / 100.0) * 0.16
        club = "Livre no mercado" if rng.random() < free_prob else rng.choice([c for c in data.MARKET_CLUBS if c != "Livre no mercado"])
        base_val = max(2.5, round(((ovr - 60) ** 1.62) * (1.28 if age <= 24 else 0.78 if age >= 29 else 1.0) / 3.4, 1))
        # Scout forte negocia/mapeia melhores oportunidades (desconto de valor)
        bargain = rng.uniform(0.75, 1.05) if cap >= 75 else rng.uniform(0.95, 1.25)
        fee = 0.0 if club == "Livre no mercado" else round(base_val * bargain, 1)
        salary = int(max(90, min(1450, (ovr - 59) * 38 + rng.randint(-45, 75))))

        # Margem de erro da avaliação exibida pelo scout (quanto melhor o scout, mais exato)
        err = max(1, int(round((100 - cap) / 14.0)))
        ovr_lo = max(55, ovr - rng.randint(0, err))
        ovr_hi = min(88, ovr + rng.randint(0, err))
        fit_score = min(99, max(58, int(round(68 + (ovr - 68) * 1.8 + (cap - 60) * 0.25 + rng.randint(-5, 6)))))

        pid = fb["next_player_id"]
        fb["next_player_id"] += 1
        report.append({
            "id": pid,
            "name": name,
            "pos": pos,
            "age": age,
            "ovr": ovr,
            "pot": pot,
            "ovr_range": f"{ovr_lo}–{ovr_hi}" if err > 1 else f"{ovr}",
            "club": club,
            "fee": fee,
            "salary": salary,
            "value": base_val,
            "characteristic": req["characteristic"],
            "fit_score": fit_score,
            "priority": req["priority"],
        })

    report.sort(key=lambda x: x["fit_score"], reverse=True)
    fb["scout"]["report"] = report
    fb["scout"]["last_month"] = state["date"][:7]
    return report


def update_cotia_monthly(state: dict) -> list[str]:
    """Atualiza evolução da Base de Cotia; o TREINADOR decide autonomamente quem sobe ao profissional."""
    fb = state["football"]
    eff = finance.budget_area_effects(state)
    coach = fb["coach"]
    base_exec = next((e for e in state["politics"]["executives"] if e["role"] == "base"), None)
    exec_b = ((base_exec["skill"] - 65) * 0.15) if base_exec else -1.0
    youth_trust = coach.get("youth_trust", 65)
    notes = []

    promoted = []
    for y in fb["cotia_academy"]:
        # Prontidão evolui conforme verba de Cotia e Diretor de Base (~2-3 promoções/ano)
        step = max(1, int(round(3.5 + eff["cotia_ovr_bonus"] * 0.7 + exec_b * 0.5 + random.randint(0, 3))))
        y["readiness"] = min(100, y["readiness"] + step)
        if random.random() < (0.18 + max(0, eff["cotia_ovr_bonus"]) * 0.03):
            y["ovr"] = min(y["pot"] - 4, y["ovr"] + 1)

        # Decisão automática da comissão técnica (presidente não interfere!)
        threshold = 97 - int((youth_trust - 50) * 0.22)
        if y["readiness"] >= threshold and len(promoted) < 1 and len(fb["squad"]) < 40:
            promoted.append(y)

    for y in promoted:
        fb["cotia_academy"] = [x for x in fb["cotia_academy"] if x["id"] != y["id"]]
        new_p = {
            "id": y["id"], "name": y["name"], "pos": y["pos"], "age": y["age"],
            "ovr": max(59, min(72, y["ovr"] + max(0, eff["cotia_ovr_bonus"] // 2))),
            "pot": max(74, min(91, y["pot"] + max(0, eff["cotia_ovr_bonus"] // 2))),
            "salary": 30, "contract_end": state["season"] + 4,
            "value": round(max(3.0, (y["pot"] - 65) * 0.5), 1),
            "acquisition_cost": 0.0, "book_value": 0.0, "monthly_amort": 0.0,
            "fitness": 95, "morale": 84, "injured": 0, "goals": 0, "assists": 0, "apps": 0, "cotia": True,
        }
        fb["squad"].append(new_p)
        fb["cotia_promoted_log"].insert(0, {
            "date": state["date"], "name": new_p["name"], "pos": new_p["pos"],
            "age": new_p["age"], "ovr": new_p["ovr"], "pot": new_p["pot"], "coach": coach["name"],
        })
        fb["cotia_promoted_log"] = fb["cotia_promoted_log"][:20]
        notes.append(
            f"Base de Cotia: o técnico {coach['name']} promoveu {new_p['name']} ({new_p['pos']}, {new_p['age']}a, "
            f"OVR {new_p['ovr']}/POT {new_p['pot']}) ao elenco profissional!"
        )
        # Repõe vaga na academia Sub-20 com nova promessa captada
        new_y, nid = _generate_cotia_academy(fb["next_player_id"], count=1)
        fb["next_player_id"] = nid
        new_y[0]["pot"] = max(70, min(91, new_y[0]["pot"] + eff["cotia_ovr_bonus"]))
        new_y[0]["readiness"] = random.randint(20, 48)
        fb["cotia_academy"].append(new_y[0])

    return notes


# ---------------------------------------------------------------- Escalação & Plano Tático do Treinador
def _compatible_pos(p_pos: str, slot: str) -> bool:
    compat = {
        "LD": {"ZAG", "LE"}, "LE": {"ZAG", "LD"}, "ZAG": {"VOL", "LD", "LE"},
        "VOL": {"MEI", "ZAG"}, "MEI": {"VOL", "ATA"}, "ATA": {"MEI"},
    }
    return slot in compat.get(p_pos, set())


def coach_pick_lineup(
    squad: list[dict],
    formation: str,
    coach: dict,
    rotate_ids: set[int] | None = None,
    rotation_bias: float = 0.0,
) -> tuple[list[dict], list[dict]]:
    slots = data.FORMATIONS.get(formation, data.FORMATIONS["4-3-3"])
    available = [p for p in squad if p["injured"] == 0]
    picked, slot_details, used = [], [], set()
    rot_weight = 0.25 + (coach.get("gestao_elenco", 70) / 100.0) * 0.25
    rot_set = rotate_ids or set()

    def score(p, slot):
        fit = p["fitness"] / 100.0
        if p["pos"] == slot:
            suit, pos_pen = 1.00, 0
        elif _compatible_pos(p["pos"], slot):
            suit, pos_pen = 0.88, -5
        else:
            suit, pos_pen = 0.68, -20
        rest_pen = 0.0
        if rotation_bias > 0.0 and p["id"] in rot_set:
            rest_pen = rotation_bias * (0.30 if slot == "GOL" else 1.0)
        val = (p["ovr"] + pos_pen) * (1.0 - rot_weight + rot_weight * fit) + (p["morale"] - 60) * 0.06 - rest_pen
        return val, suit

    for idx, slot in enumerate(slots):
        cands = [p for p in available if p["id"] not in used] or [p for p in squad if p["id"] not in used]
        if not cands:
            break
        best = max(cands, key=lambda p: score(p, slot)[0])
        _, suit = score(best, slot)
        picked.append(best)
        coords = data.FORMATION_COORDS[formation][idx]
        slot_details.append({
            "slot": slot, "player_id": best["id"], "name": best["name"], "pos": best["pos"],
            "ovr": best["ovr"], "fitness": best["fitness"], "morale": best["morale"],
            "suitability": int(round(suit * 100)), "x": coords[0], "y": coords[1],
        })
        used.add(best["id"])
    return picked, slot_details


def _opponent_style(opp_name: str, opp_str: int, home: bool) -> str:
    if opp_name in data.TEAM_STYLES:
        return data.TEAM_STYLES[opp_name]
    if opp_str >= 76:
        return "posse"
    if opp_str <= 66 and home:
        return "contra_ataque"
    return "equilibrado"


def decide_coach_match_plan(state: dict, fixture: dict | None) -> dict:
    fb = state["football"]
    coach = fb["coach"]
    adapt = coach.get("adaptability", 60)
    gestao = coach.get("gestao_elenco", 70)
    formation = coach["preferred_formation"]
    style = coach["preferred_style"]
    mentality = coach["preferred_mentality"]
    note = "Mantém a filosofia-base da comissão técnica."
    adapted = False

    match_date = (fixture.get("date") if fixture else None) or state.get("date")
    days_since = _days_since_last_match(fb.get("last_match_date"), match_date)
    last_ids = set(fb.get("last_lineup_ids", []))
    is_minor = bool(
        fixture
        and fixture.get("comp") == "paulistao"
        and not fixture.get("knockout")
        and fixture.get("opp") not in data.RIVAIS
    )

    rotation_bias = 0.0
    if days_since <= 3 and last_ids:
        if is_minor:
            rotation_bias = (8.0 + max(0, gestao - 60) * 0.14) if adapt >= 42 else 2.2
        elif fixture and not fixture.get("knockout"):
            rotation_bias = (4.8 + max(0, gestao - 65) * 0.08) if adapt >= 55 else 1.5
        else:
            rotation_bias = 2.0 if adapt >= 65 else 0.0

    if fixture:
        opp_club = get_opponent_club(state, fixture["opp"])
        opp_str = opp_club["overall"]
        home = fixture["home"]
        opp_style = opp_club["style"]
        base_lineup, _ = coach_pick_lineup(fb["squad"], formation, coach, rotate_ids=last_ids, rotation_bias=rotation_bias)
        avg_ovr = sum(p["ovr"] for p in base_lineup) / max(1, len(base_lineup))
        avg_fit = sum(p["fitness"] for p in base_lineup) / max(1, len(base_lineup))
        diff = avg_ovr - opp_str + (3.0 if home else -3.0)

        if adapt >= 62:
            if diff <= -4.5:
                mentality = "defensiva"
                style = "contra_ataque" if opp_style in ("posse", "pressao_alta") else "equilibrado"
                if "5-3-2" in coach.get("secondary_formations", []):
                    formation = "5-3-2"
                elif "4-2-3-1" in coach.get("secondary_formations", []):
                    formation = "4-2-3-1"
                note = f"Perfil adaptável ({adapt}): fechou linhas ({formation}, {TACTICS_STYLE[style]['label']}) contra adversário forte."
                adapted = True
            elif diff >= 5.0 and home:
                mentality = "ofensiva"
                style = "pressao_alta" if avg_fit >= 74 else "posse"
                note = f"Perfil adaptável ({adapt}): subiu linhas ({formation}, {TACTICS_STYLE[style]['label']}) para pressionar no MorumBIS."
                adapted = True
            elif avg_fit < 68 and style == "pressao_alta":
                style = "posse"
                mentality = "balanceada"
                note = f"Perfil adaptável ({adapt}): reduziu intensidade física devido ao cansaço ({avg_fit:.0f}%)."
                adapted = True
            elif opp_style == "posse" and style == "contra_ataque" and home:
                style = "pressao_alta"
                note = f"Perfil adaptável ({adapt}): ajustou marcação para pressionar a saída de bola do {fixture['opp']}."
                adapted = True
        elif adapt >= 42:
            if diff <= -6.0:
                mentality = "defensiva"
                note = f"Perfil moderado ({adapt}): manteve {formation}, mas recuou a mentalidade para defensiva."
                adapted = True
            elif diff >= 7.0 and home:
                mentality = "ofensiva"
                note = f"Perfil moderado ({adapt}): manteve {formation}, adiantando a mentalidade em casa."
                adapted = True
        else:
            note = (
                f"Perfil teimoso ({adapt}): mantém o {formation} ({TACTICS_STYLE[style]['label']} / "
                f"{MENTALITIES[mentality]['label']}) sem abrir mão da convicção."
            )

        if adapt >= 62:
            _, cur_slots = coach_pick_lineup(fb["squad"], formation, coach, rotate_ids=last_ids, rotation_bias=rotation_bias)
            cur_suit = sum(s["suitability"] for s in cur_slots) / max(1, len(cur_slots))
            for alt_f in coach.get("secondary_formations", []):
                _, alt_slots = coach_pick_lineup(fb["squad"], alt_f, coach, rotate_ids=last_ids, rotation_bias=rotation_bias)
                alt_suit = sum(s["suitability"] for s in alt_slots) / max(1, len(alt_slots))
                if alt_suit > cur_suit + 4.5:
                    formation = alt_f
                    note += f" Mudou para {alt_f} pela melhor adequação das peças disponíveis."
                    adapted = True
                    break
    else:
        opp_style = "equilibrado"

    lineup, slot_details = coach_pick_lineup(fb["squad"], formation, coach, rotate_ids=last_ids, rotation_bias=rotation_bias)
    cur_ids = {p["id"] for p in lineup}
    repeated = len(cur_ids & last_ids) if last_ids else 0
    rotated_cnt = max(0, len(lineup) - repeated) if last_ids else 0
    if days_since <= 3 and last_ids:
        if rotated_cnt >= 4:
            note += f" Rodou {rotated_cnt} titulares pelo intervalo curto ({days_since}d) para evitar desgaste."
        else:
            note += f" Repetiu {repeated}/11 titulares com apenas {days_since}d de descanso (risco de fadiga)."

    return {
        "formation": formation, "style": style, "style_label": TACTICS_STYLE[style]["label"],
        "mentality": mentality, "mentality_label": MENTALITIES[mentality]["label"],
        "opp_style": opp_style, "opp_style_label": TACTICS_STYLE.get(opp_style, TACTICS_STYLE["equilibrado"])["label"],
        "adapted": adapted, "adaptability": adapt,
        "profile_tag": "Adaptável" if adapt >= 65 else ("Moderado" if adapt >= 42 else "Teimoso (Fixo)"),
        "days_since_match": days_since, "repeated_starters": repeated, "rotated_count": rotated_cnt,
        "is_minor_match": is_minor,
        "note": note, "lineup": lineup, "slots": slot_details,
    }


def compute_match_model(state: dict, fixture: dict | None = None) -> dict:
    """Modelo Probabilístico Log-Linear v6 (α=0,030 + Matriz Dixon-Coles 9x9 + Pré-temporada + Fadiga)."""
    fb = state["football"]
    coach = fb["coach"]
    eff = finance.budget_area_effects(state)
    plan = decide_coach_match_plan(state, fixture)
    lineup, slots = plan["lineup"], plan["slots"]

    def_v, mid_v, atk_v, ovr_vals, suit_vals, fit_vals, mor_vals = [], [], [], [], [], [], []
    for p, sl in zip(lineup, slots):
        ovr_vals.append(p["ovr"])
        suit_vals.append(sl["suitability"])
        fit_vals.append(p["fitness"])
        mor_vals.append(p["morale"])
        if sl["slot"] in ("GOL", "ZAG", "LD", "LE"):
            def_v.append(p["ovr"])
        elif sl["slot"] in ("VOL", "MEI"):
            mid_v.append(p["ovr"])
        else:
            atk_v.append(p["ovr"])

    base_ovr = sum(ovr_vals) / max(1, len(ovr_vals))
    avg_def = sum(def_v) / max(1, len(def_v))
    avg_mid = sum(mid_v) / max(1, len(mid_v))
    avg_atk = sum(atk_v) / max(1, len(atk_v))
    avg_suit = sum(suit_vals) / max(1, len(suit_vals))
    avg_fit = sum(fit_vals) / max(1, len(fit_vals))
    avg_mor = sum(mor_vals) / max(1, len(mor_vals))

    # T_sp in [0, 100]: qualidade do técnico + encaixe tático + diretor de futebol + confiança do técnico
    style_info = TACTICS_STYLE[plan["style"]]
    matchup = STYLE_MATCHUP.get((plan["style"], plan["opp_style"]), 0.0)
    routine_bonus = 2.0 if (plan["adapted"] or coach["adaptability"] < 42) else 0.0
    coach_conf_shift = (coach.get("confidence", 72) - 70) * 0.10
    exec_fut = next((e for e in state["politics"]["executives"] if e["role"] == "futebol"), None)
    exec_skill = exec_fut["skill"] if exec_fut else 52
    t_sp = _clamp(
        0.68 * coach["tatica"] + 0.18 * coach["motivacao"] + 0.14 * exec_skill
        + matchup * 3.0 + routine_bonus + coach_conf_shift,
        0.0, 100.0,
    )

    # P_sp in [0, 100]: adequação posicional do 11 escalado
    p_sp = _clamp(avg_suit, 0.0, 100.0)

    # F_sp in [0, 100]: preparo físico + moral + sequência + CT/DM (-4 se crise de liquidez)
    streak_idx = _clamp(50.0 + fb["streak"] * 8.0, 0.0, 100.0)
    dm_idx = _clamp(50.0 + eff["oper_field_mod"] * 8.0, 0.0, 100.0)
    ilc_stress = -4.0 if finance.compute_ilc(state["finance"])["crisis"] else 0.0
    f_sp = _clamp(0.50 * avg_fit + 0.35 * avg_mor + 0.10 * streak_idx + 0.05 * dm_idx + ilc_stress, 0.0, 100.0)

    # D_sp in [0, 1]: índice de atraso salarial (Π_fin = 6.0 * D_sp)
    d_sp = salary_delay_index(state["finance"]["salary_delay_months"], eff["payroll_shortfall_pct"])
    sp_m = compute_effective_strength(base_ovr, t_sp, p_sp, f_sp, d_sp)

    # v6: Ritmo de Pré-Temporada (Jan/Fev, jogos 1..6) + Fadiga de Sequência (<= 3 dias sem rotação)
    match_date = (fixture.get("date") if fixture else None) or state.get("date")
    pre_pen = preseason_rhythm_penalty(True, int(fb.get("season_matches_played", 0)), match_date)
    seq_pen = sequence_fatigue_penalty(plan["days_since_match"], plan["repeated_starters"])
    sp_m["preseason_pen"] = pre_pen
    sp_m["seq_fatigue_pen"] = seq_pen
    sp_m["repeated_starters"] = plan["repeated_starters"]
    sp_m["days_since_match"] = plan["days_since_match"]
    sp_m["s_eff"] = round(sp_m["s_eff"] + pre_pen + seq_pen, 2)

    home = fixture["home"] if fixture else True
    alt_stadium = home and state.get("commercial", {}).get("next_home_alt_stadium", 0) > 0
    home_adv_sp = (1.2 if alt_stadium else 3.0) if home else -3.0

    loc_txt = (
        "Arena Alternativa (Show no MorumBIS)"
        if alt_stadium
        else (f"MorumBIS (Mandante H=+3,0)" if home else f"Visitante em {fixture['opp']} (Mandante H=+3,0)")
    )
    factors = [
        {"label": "Overall Técnico Base (O)", "value": round(sp_m["O"], 2), "detail": "Média técnica do 11 titular (fator dominante)"},
        {"label": "Treinador & Encaixe Tático (T)", "value": sp_m["mod_t"], "detail": f"Índice T={sp_m['T']:.0f}/100 • {plan['style_label']} vs {plan['opp_style_label']} (máx. ±4,0)"},
        {"label": "Adequação Posicional (P)", "value": sp_m["mod_p"], "detail": f"Índice P={sp_m['P']:.0f}/100 (máx. ±3,0)"},
        {"label": "Físico & Dinâmica (F)", "value": sp_m["mod_f"], "detail": f"Índice F={sp_m['F']:.0f}/100 • Fís {avg_fit:.0f}% • Moral {avg_mor:.0f}% (máx. ±3,0)"},
        {"label": "Penalidade Salarial (Π_fin)", "value": round(-sp_m["pi_fin"], 2), "detail": f"Índice D={sp_m['D']:.2f} • Atraso {state['finance']['salary_delay_months']}m • Bloq. {eff['payroll_shortfall_pct']:.0f}%"},
    ]
    if pre_pen < 0.0:
        factors.append({
            "label": "Ritmo de Pré-Temporada (Jan/Fev)",
            "value": pre_pen,
            "detail": f"Jogo {int(fb.get('season_matches_played', 0)) + 1}/6 da Série A — preparação física ainda abaixo de clubes do interior",
        })
    if plan["days_since_match"] <= 3 and fb.get("last_lineup_ids"):
        factors.append({
            "label": "Fadiga de Sequência (≤ 3 dias)",
            "value": seq_pen,
            "detail": f"Intervalo de {plan['days_since_match']}d • {plan['repeated_starters']}/11 repetidos ({plan['rotated_count']} rodados)",
        })
    factors.append({"label": "Fator Casa (H)", "value": home_adv_sp, "detail": loc_txt})

    probs = None
    opp_m = None
    delta_s = 0.0
    lambda_sp, lambda_opp = 1.25, 1.25
    if fixture:
        opp_m = evaluate_opponent_strength(
            state,
            fixture["opp"],
            vs_style=plan["style"],
            match_date=match_date,
            is_minor_match=plan["is_minor_match"],
        )
        if home:
            lambda_sp, lambda_opp, delta_s = compute_match_lambdas(sp_m["s_eff"], opp_m["s_eff"], home_adv=(1.2 if alt_stadium else 3.0))
        else:
            lambda_opp, lambda_sp, d_opp = compute_match_lambdas(opp_m["s_eff"], sp_m["s_eff"], home_adv=3.0)
            delta_s = round(-d_opp, 2)
        pr = compute_poisson_probs(lambda_sp, lambda_opp)
        probs = {
            "win": pr["win"],
            "draw": pr["draw"],
            "loss": pr["loss"],
            "xg_sp": pr["xg_a"],
            "xg_opp": pr["xg_b"],
            "p_00": pr["p_00"],
            "p_11": pr["p_11"],
            "rho_eff": pr["rho_eff"],
        }

    net_shift = sp_m["delta_mod"] - sp_m["pi_fin"] + pre_pen + seq_pen
    eff_atk = round(avg_atk + net_shift, 1)
    eff_mid = round(avg_mid + net_shift, 1)
    eff_def = round(avg_def + net_shift, 1)

    return {
        "plan": {k: v for k, v in plan.items() if k != "lineup"},
        "lineup": lineup, "def": eff_def, "mid": eff_mid, "atk": eff_atk, "overall": round(sp_m["s_eff"], 1),
        "base_overall": round(sp_m["O"], 1),
        "spfc_metrics": sp_m,
        "opp_metrics": opp_m,
        "delta_s": delta_s,
        "home_adv": home_adv_sp,
        "avg_suitability": round(avg_suit, 1), "avg_fitness": round(avg_fit, 1), "avg_morale": round(avg_mor, 1),
        "factors": factors, "lambda_sp": lambda_sp, "lambda_opp": lambda_opp, "probs": probs,
        "stamina_cost": style_info["stamina"],
    }


# ---------------------------------------------------------------- Consulta unificada de calendário e próximos jogos
def get_all_season_fixtures(state: dict) -> list[dict]:
    """Retorna todos os jogos agendados/disputados do São Paulo na temporada atual, ordenados por data."""
    comps = state["football"]["competitions"]
    items = []

    # Paulistão Fase 1
    p = comps["paulistao"]
    for fx in p["schedule"]:
        items.append({
            "date": fx["date"], "comp": "paulistao", "tag": "PAU",
            "comp_name": f"Paulistão — R{fx['round']}/12", "opp": fx["opp"],
            "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            "played": fx["played"], "score": fx.get("score"), "round": fx["round"],
        })
    # Paulistão Mata-mata (se o SPFC estiver nas chaves geradas ou previsto se ainda vivo)
    pau_ko_names = ["Quartas de Final", "Semifinal", "Final"]
    for idx, st_name in enumerate(pau_ko_names):
        matches = p["bracket"].get(st_name, [])
        sp_m = next((m for m in matches if "São Paulo" in (m["home"], m["away"])), None)
        if sp_m:
            opp = sp_m["away"] if sp_m["home"] == "São Paulo" else sp_m["home"]
            items.append({
                "date": p["ko_dates"][idx], "comp": "paulistao_ko", "tag": "PAU",
                "comp_name": f"Paulistão — {st_name}", "opp": opp,
                "opp_str": _team_strength(opp), "home": sp_m["home"] == "São Paulo",
                "knockout": True, "played": sp_m["played"], "score": sp_m.get("score"),
                "ko_stage": st_name, "ko_idx": idx,
            })

    # Brasileirão 38 rodadas
    br = comps["brasileirao"]
    for fx in br["schedule"]:
        items.append({
            "date": fx["date"], "comp": "brasileirao", "tag": "BRA",
            "comp_name": f"Brasileirão — R{fx['round']}/38", "opp": fx["opp"],
            "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            "played": fx["played"], "score": fx.get("score"), "round": fx["round"],
        })

    # Copa do Brasil
    cdb = comps["copa_brasil"]
    for idx, st_name in enumerate(cdb["stages"]):
        played_list = cdb["bracket"].get(st_name, [])
        sp_m = next((m for m in played_list if "São Paulo" in (m["home"], m["away"])), None)
        if sp_m:
            opp = sp_m["away"] if sp_m["home"] == "São Paulo" else sp_m["home"]
            items.append({
                "date": cdb["dates"][idx], "comp": "copa_brasil", "tag": "CDB",
                "comp_name": f"Copa do Brasil — {st_name}", "opp": opp,
                "opp_str": _team_strength(opp), "home": sp_m["home"] == "São Paulo",
                "knockout": True, "played": True, "score": sp_m.get("score"), "stage_idx": idx,
            })
        elif idx == cdb["stage_idx"] and cdb["spfc_alive"]:
            sp_pair = next(((h, a) for h, a in cdb["current_pairs"] if "São Paulo" in (h, a)), None)
            if sp_pair:
                opp = sp_pair[1] if sp_pair[0] == "São Paulo" else sp_pair[0]
                items.append({
                    "date": cdb["dates"][idx], "comp": "copa_brasil", "tag": "CDB",
                    "comp_name": f"Copa do Brasil — {st_name}", "opp": opp,
                    "opp_str": _team_strength(opp), "home": sp_pair[0] == "São Paulo",
                    "knockout": True, "played": False, "score": None, "stage_idx": idx,
                })

    # Continental (Grupos + Mata-Mata)
    cont = comps["continental"]
    ctag = "LIB" if cont["name"] == "Libertadores" else "SUL"
    for fx in cont["group_schedule"]:
        items.append({
            "date": fx["date"], "comp": "continental_group", "tag": ctag,
            "comp_name": f"{cont['name']} — Grupo R{fx['round']}/6", "opp": fx["opp"],
            "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            "played": fx["played"], "score": fx.get("score"), "round": fx["round"],
        })
    for idx, st_name in enumerate(cont["ko_stages"]):
        played_list = cont["bracket"].get(st_name, [])
        sp_m = next((m for m in played_list if "São Paulo" in (m["home"], m["away"])), None)
        if sp_m:
            opp = sp_m["away"] if sp_m["home"] == "São Paulo" else sp_m["home"]
            items.append({
                "date": cont["ko_dates"][idx], "comp": "continental_ko", "tag": ctag,
                "comp_name": f"{cont['name']} — {st_name}", "opp": opp,
                "opp_str": _team_strength(opp), "home": sp_m["home"] == "São Paulo",
                "knockout": True, "played": True, "score": sp_m.get("score"), "stage_idx": idx,
            })
        elif idx == cont["ko_stage_idx"] and cont["spfc_alive"] and cont["current_pairs"]:
            sp_pair = next(((h, a) for h, a in cont["current_pairs"] if "São Paulo" in (h, a)), None)
            if sp_pair:
                opp = sp_pair[1] if sp_pair[0] == "São Paulo" else sp_pair[0]
                items.append({
                    "date": cont["ko_dates"][idx], "comp": "continental_ko", "tag": ctag,
                    "comp_name": f"{cont['name']} — {st_name}", "opp": opp,
                    "opp_str": _team_strength(opp), "home": sp_pair[0] == "São Paulo",
                    "knockout": True, "played": False, "score": None, "stage_idx": idx,
                })

    items.sort(key=lambda x: x["date"])
    return items


def get_next_fixture(state: dict) -> dict | None:
    cur = state["date"]
    for fx in get_all_season_fixtures(state):
        if not fx["played"] and fx["date"] >= cur:
            return fx
    return None


def get_upcoming_fixtures(state: dict, limit: int = 6) -> list[dict]:
    cur = state["date"]
    return [fx for fx in get_all_season_fixtures(state) if not fx["played"] and fx["date"] >= cur][:limit]


def get_calendar_events_for_season(state: dict) -> list[dict]:
    """Retorna todos os itens de calendário (jogos + ritos estatutários + reformas) com Mandante à esquerda."""
    year = state["season"]
    cal = []
    for fx in get_all_season_fixtures(state):
        home_team = "São Paulo" if fx["home"] else fx["opp"]
        away_team = fx["opp"] if fx["home"] else "São Paulo"
        short_title = f"SPFC × {fx['opp']}" if fx["home"] else f"{fx['opp']} × SPFC"
        cal.append({
            "date": fx["date"], "kind": "match", "tag": fx["tag"],
            "title": short_title,
            "full_title": f"{home_team} × {away_team}",
            "home_team": home_team,
            "away_team": away_team,
            "subtitle": fx["comp_name"], "played": fx["played"],
            "score": fx["score"], "home": fx["home"],
        })
    # Ritos estatutários fixos do ano
    cal.append({"date": f"{year}-03-15", "kind": "rito", "tag": "CD", "title": "Votação das Contas (Art. 62 'd')", "subtitle": "Conselho Deliberativo"})
    for m in (2, 4, 6, 8, 10, 12):
        cal.append({"date": f"{year}-{m:02d}-20", "kind": "cd", "tag": "CD", "title": "Reunião Bimestral do CD", "subtitle": "Art. 62 'c'"})
    cal.append({"date": f"{year}-11-01", "kind": "orcamento", "tag": "ORÇ", "title": "Abertura Janela Orçamentária", "subtitle": "Arts. 129–131"})
    cal.append({"date": f"{year}-12-15", "kind": "orcamento", "tag": "ORÇ", "title": "Prazo Final Orçamento no CD", "subtitle": "Art. 131"})
    cal.sort(key=lambda x: x["date"])
    return cal


# ---------------------------------------------------------------- Simulação de partida do dia + jogos paralelos
def _award_prize(state: dict, amount: float, label: str, is_tv_perf: bool = False) -> str:
    fin = state["finance"]
    fin["cash"] = round(fin["cash"] + amount, 2)
    fin["cf_ytd"]["entradas_premiacoes"] = round(fin["cf_ytd"]["entradas_premiacoes"] + amount, 2)
    if is_tv_perf:
        fin["dre_ytd"]["tv_performance"] = round(fin["dre_ytd"]["tv_performance"] + amount, 2)
        fin["ytd_rev"]["Direitos de TV"] = round(fin["ytd_rev"].get("Direitos de TV", 0.0) + amount, 2)
        return f"Cota de Performance TV (Dez): R$ {amount:.1f} mi ({label})."
    fin["dre_ytd"]["premiacoes"] = round(fin["dre_ytd"]["premiacoes"] + amount, 2)
    fin["ytd_rev"]["Premiações"] = round(fin["ytd_rev"].get("Premiações", 0.0) + amount, 2)
    return f"Premiação: R$ {amount:.1f} mi ({label})."


def _handle_title_financials(state: dict, title_name: str) -> str:
    from . import commercial as _com
    bonus = _com.trigger_title_bonus(state, title_name)
    # Bicho coletivo de título (despesa na DRE e saída de caixa)
    bicho = 8.0 if ("Libertadores" in title_name or "Brasileirão" in title_name) else (4.5 if "Copa do Brasil" in title_name else 2.0)
    fin = state["finance"]
    fin["cash"] = round(fin["cash"] - bicho, 2)
    fin["dre_ytd"]["bichos_premiacoes"] = round(fin["dre_ytd"]["bichos_premiacoes"] + bicho, 2)
    fin["cf_ytd"]["saidas_folha_encargos"] = round(fin["cf_ytd"]["saidas_folha_encargos"] + bicho, 2)
    # Título impulsiona Sócio Torcedor!
    fin["socio_torcedor"]["membros"] = min(160000, fin["socio_torcedor"]["membros"] + 5500)
    return f" Bônus de patrocínio por título: +R$ {bonus:.1f} mi | Bicho elenco: -R$ {bicho:.1f} mi."


def _handle_early_elimination(state: dict, comp_label: str, hole_mi: float, churn: int) -> None:
    """Armadilha orçamentária realista: eliminação precoce abre rombo no orçamento e gera churn imediato no ST."""
    fin = state["finance"]
    fin["budget_targets"]["budget_hole"] = round(fin["budget_targets"].get("budget_hole", 0.0) + hole_mi, 1)
    st = fin["socio_torcedor"]
    st["membros"] = max(35000, st["membros"] - churn)
    state["news"].insert(0, {
        "date": state["date"], "cat": "Alerta",
        "text": (
            f"IMPACTO ORÇAMENTÁRIO ({comp_label}): eliminação precoce abriu um buraco estimado de R$ {hole_mi:.0f} mi "
            f"nas metas de premiação e causou cancelamento imediato de {churn:,} sócios-torcedores!"
        ).replace(",", "."),
    })


def simulate_spfc_match_core(state: dict, fixture: dict) -> dict:
    """Executa a simulação probabilística v6 (Dixon-Coles 9x9, α=0,030) e atualiza físico, moral, bilheteria e stats."""
    fb = state["football"]
    eff = finance.budget_area_effects(state)
    model = compute_match_model(state, fixture)
    lineup, plan = model["lineup"], model["plan"]

    opp_name = fixture["opp"]
    home = fixture["home"]
    is_derby = opp_name in data.RIVAIS

    sp_goals, opp_goals = sample_dixon_coles_score(model["lambda_sp"], model["lambda_opp"])

    posse = int(max(32, min(69, 50 + (model["mid"] - fixture["opp_str"]) * 0.85
                            + (5 if plan["style"] == "posse" else -4 if plan["style"] == "contra_ataque" else 0)
                            + random.randint(-4, 4))))
    sp_shots = max(sp_goals + 2, int(model["lambda_sp"] * 7.2 + random.randint(0, 5)))
    opp_shots = max(opp_goals + 2, int(model["lambda_opp"] * 7.2 + random.randint(0, 5)))

    fb["yellow_cards"] = fb.get("yellow_cards", 0) + random.randint(1, 4)
    fb["red_cards"] = fb.get("red_cards", 0) + (1 if random.random() < 0.07 else 0)

    events = []
    attackers = [p for p in lineup if p["pos"] in ("ATA", "MEI")] or lineup
    midfielders = [p for p in lineup if p["pos"] in ("MEI", "VOL", "LD", "LE")] or lineup

    def pick_scorer():
        weights = [max(1, (p["ovr"] - 55) * (3.2 if p["pos"] == "ATA" else 1.6 if p["pos"] == "MEI" else 0.45)) for p in lineup]
        return random.choices(lineup, weights=weights, k=1)[0]

    def pick_assister(sid):
        pool = [p for p in midfielders + attackers if p["id"] != sid] or lineup
        return random.choice(pool)

    for _ in range(sp_goals):
        sc = pick_scorer()
        asst = pick_assister(sc["id"])
        sc["goals"] += 1; asst["assists"] += 1
        events.append({"min": random.randint(3, 89), "team": "SPFC", "type": "gol",
                       "text": f"GOL DO SÃO PAULO! {sc['name']} finaliza com passe de {asst['name']}."})
    for _ in range(opp_goals):
        events.append({"min": random.randint(3, 89), "team": "OPP", "type": "gol", "text": f"Gol do {opp_name}."})
    for _ in range(random.randint(2, 3)):
        p = random.choice(lineup)
        events.append({"min": random.randint(5, 88), "team": "SPFC", "type": "chance",
                       "text": f"Boa chegada tricolor: {p['name']} leva perigo à área adversária."})

    penalties = None
    if fixture.get("knockout") and sp_goals == opp_goals:
        sp_pen, opp_pen = random.randint(3, 5), random.randint(3, 5)
        if sp_pen == opp_pen:
            if random.random() < 0.52:
                sp_pen += 1
            else:
                opp_pen += 1
        penalties = (sp_pen, opp_pen)
        hp_t = "São Paulo" if home else opp_name
        ap_t = opp_name if home else "São Paulo"
        hp_g, ap_g = (sp_pen, opp_pen) if home else (opp_pen, sp_pen)
        events.append({"min": 90, "team": "SPFC" if sp_pen > opp_pen else "OPP", "type": "penaltis",
                       "text": f"Pênaltis: {hp_t} {hp_g} × {ap_g} {ap_t}."})
    events.sort(key=lambda e: e["min"])

    # Físico, estado do gramado e lesões
    pitch_cond = int(fb.get("pitch_condition", 88))
    pitch_inj_mult = 1.0 + (max(0, 72 - pitch_cond) * 0.018 if home else 0.0)
    injuries = []
    for p in fb["squad"]:
        if p["injured"] > 0:
            p["injured"] -= 1
    lineup_ids = {x["id"] for x in lineup}
    for p in lineup:
        p["apps"] += 1
        drop = int(round(random.randint(6, 11) * model["stamina_cost"]))
        p["fitness"] = max(38, p["fitness"] - drop)
        inj_prob = (0.022 if p["fitness"] < 62 else 0.008) * eff["injury_mult"] * pitch_inj_mult
        if random.random() < inj_prob:
            p["injured"] = random.randint(2, 5)
            injuries.append(f"{p['name']} ({p['injured']} jogos)")
    for p in fb["squad"]:
        if p["id"] not in lineup_ids and p["injured"] == 0:
            p["fitness"] = min(100, p["fitness"] + max(8, 15 + eff["recovery_bonus"]))

    won = sp_goals > opp_goals or (penalties is not None and penalties[0] > penalties[1])
    lost = sp_goals < opp_goals or (penalties is not None and penalties[0] < penalties[1])
    draw = not won and not lost

    for p in fb["squad"]:
        p["morale"] = max(15, min(98, p["morale"] + (4 if won else (-4 if lost else 0))))
    fb["streak"] = max(1, fb["streak"] + 1) if won else (min(-1, fb["streak"] - 1) if lost else 0)
    fb["consecutive_losses"] = int(fb.get("consecutive_losses", 0)) + 1 if lost else 0
    fb["season_matches_played"] = int(fb.get("season_matches_played", 0)) + 1
    fb["last_match_date"] = state["date"]
    fb["last_lineup_ids"] = [p["id"] for p in lineup]
    _update_opponent_after_match(
        state, opp_name, opp_goals, sp_goals,
        rotated=bool((model.get("opp_metrics") or {}).get("rotated")),
    )

    attendance, ticket_rev, gross_rev, match_cost, alt_used = 0, 0.0, 0.0, 0.0, False
    if home:
        fin = state["finance"]
        torcida = state["metrics"]["torcida"]
        alt_used = state.get("commercial", {}).get("next_home_alt_stadium", 0) > 0
        if alt_used:
            state["commercial"]["next_home_alt_stadium"] -= 1
        base_att = 26000 + int(torcida * 340) + (12000 if is_derby else 0) + (9000 if fixture.get("knockout") else 0)
        if alt_used:
            base_att = int(base_att * 0.54)  # Pacaembu / capacidade reduzida por show
        attendance = max(14000, min(65000, int(base_att * (0.9 + 0.1 * eff["event_rev_mult"])) + random.randint(-3500, 3500)))
        fb.setdefault("home_attendances", []).append(attendance)
        # Renda Bruta (ingresso médio ~R$ 88) menos custos pesados (margem líquida real 56%–64%)
        gross_rev = round((attendance * 88.0) / 1_000_000.0, 2)
        margin = random.uniform(0.56, 0.64) - (0.08 if alt_used else 0.0)  # aluguel de arena alternativa reduz margem!
        ticket_rev = round(gross_rev * margin, 2)
        match_cost = round(gross_rev - ticket_rev, 2)
        fin["cash"] = round(fin["cash"] + ticket_rev, 2)
        fin["dre_ytd"]["matchday_bruto"] = round(fin["dre_ytd"]["matchday_bruto"] + gross_rev, 2)
        fin["dre_ytd"]["matchday_custos"] = round(fin["dre_ytd"]["matchday_custos"] + match_cost, 2)
        fin["dre_ytd"]["matchday_liquido"] = round(fin["dre_ytd"]["matchday_liquido"] + ticket_rev, 2)
        fin["cf_ytd"]["entradas_recorrentes"] = round(fin["cf_ytd"]["entradas_recorrentes"] + ticket_rev, 2)
        fin["ytd_rev"]["Bilheteria e sócio-torcedor"] = round(
            fin["ytd_rev"].get("Bilheteria e sócio-torcedor", 0.0) + ticket_rev, 2
        )

    fan_delta = (4 if won else -5 if lost else -1) * (1.5 if is_derby else 1.0)
    if fixture.get("knockout") and lost:
        fan_delta -= 6
    state["metrics"]["torcida"] = max(5, min(100, round(state["metrics"]["torcida"] + fan_delta)))
    state["metrics"]["associados"] = max(5, min(100, round(state["metrics"]["associados"] + fan_delta * 0.35)))

    home_team = "São Paulo" if home else opp_name
    away_team = opp_name if home else "São Paulo"
    home_goals = sp_goals if home else opp_goals
    away_goals = opp_goals if home else sp_goals
    pen_ha = penalties if home else ((penalties[1], penalties[0]) if penalties else None)

    report = {
        "date": state["date"], "comp": fixture["comp"], "comp_name": fixture["comp_name"],
        "opp": opp_name, "home": home, "home_team": home_team, "away_team": away_team,
        "home_goals": home_goals, "away_goals": away_goals,
        "sp_goals": sp_goals, "opp_goals": opp_goals, "penalties": penalties, "penalties_ha": pen_ha,
        "won": won, "lost": lost, "draw": draw, "posse": posse, "sp_shots": sp_shots, "opp_shots": opp_shots,
        "attendance": attendance, "ticket_rev": ticket_rev, "events": events, "injuries": injuries,
        "prize_msg": None, "formation": plan["formation"], "style": plan["style_label"],
        "mentality": plan["mentality_label"], "coach_note": plan["note"],
        "probs": model["probs"], "factors": model["factors"],
        "spfc_metrics": model["spfc_metrics"], "opp_metrics": model["opp_metrics"],
    }
    fb["last_match"] = report
    fb["history"].insert(0, {
        "date": state["date"], "comp": fixture["comp_name"], "opp": opp_name, "home": home,
        "home_team": home_team, "away_team": away_team, "home_goals": home_goals, "away_goals": away_goals,
        "score": f"{home_goals} - {away_goals}" + (f" ({pen_ha[0]}-{pen_ha[1]} p)" if pen_ha else ""),
        "res": "V" if won else ("D" if lost else "E"),
    })
    fb["history"] = fb["history"][:60]
    return report


def process_day_competitions(state: dict) -> list[dict]:
    """Processa todos os jogos (do São Paulo e dos demais clubes) agendados para `state['date']`."""
    cur_date = state["date"]
    comps = state["football"]["competitions"]
    spfc_reports = []

    # 1. Paulistão — Fase de Classificação
    p = comps["paulistao"]
    for fx in p["schedule"]:
        if not fx["played"] and fx["date"] == cur_date:
            rep = simulate_spfc_match_core(state, {
                "comp": "paulistao", "comp_name": f"Paulistão — Rodada {fx['round']}/12",
                "opp": fx["opp"], "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            })
            fx["played"] = True
            fx["score"] = f"{rep['home_goals']} - {rep['away_goals']}"
            for h, a in fx["pairs"]:
                if "São Paulo" in (h, a):
                    gh, ga = (rep["sp_goals"], rep["opp_goals"]) if h == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                else:
                    gh, ga, _ = _sim_neutral_score(state, h, a, False, is_minor_match=True)
                _apply_table_result(p["table"], h, a, gh, ga)
            spfc_reports.append(rep)

            # Fim das 12 rodadas -> gera Quartas de Final (1ºx8º, 2ºx7º, 3ºx6º, 4ºx5º)
            if all(x["played"] for x in p["schedule"]):
                ranked = [r["team"] for r in sort_table(p["table"])]
                top8 = ranked[:8]
                p["bracket"]["Quartas de Final"] = [
                    {"home": top8[0], "away": top8[7], "played": False, "score": None, "winner": None},
                    {"home": top8[1], "away": top8[6], "played": False, "score": None, "winner": None},
                    {"home": top8[2], "away": top8[5], "played": False, "score": None, "winner": None},
                    {"home": top8[3], "away": top8[4], "played": False, "score": None, "winner": None},
                ]
                if "São Paulo" not in top8:
                    p["spfc_alive"] = False
                    p["result"] = f"Eliminado na 1ª Fase ({ranked.index('São Paulo') + 1}º lugar)"
                    state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 8)
                else:
                    rep["prize_msg"] = _award_prize(state, 2.5, "Classificação às Quartas do Paulistão")

    # 2. Paulistão — Mata-Mata (Quartas -> Semi -> Final)
    pau_ko_names = ["Quartas de Final", "Semifinal", "Final"]
    if p["ko_stage_idx"] < 3 and cur_date == p["ko_dates"][p["ko_stage_idx"]]:
        st_name = pau_ko_names[p["ko_stage_idx"]]
        matches = p["bracket"].get(st_name, [])
        winners = []
        for m in matches:
            if "São Paulo" in (m["home"], m["away"]):
                opp = m["away"] if m["home"] == "São Paulo" else m["home"]
                rep = simulate_spfc_match_core(state, {
                    "comp": "paulistao_ko", "comp_name": f"Paulistão — {st_name}",
                    "opp": opp, "opp_str": _team_strength(opp), "home": m["home"] == "São Paulo", "knockout": True,
                })
                gh, ga = (rep["sp_goals"], rep["opp_goals"]) if m["home"] == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                pen = rep["penalties"] if m["home"] == "São Paulo" else ((rep["penalties"][1], rep["penalties"][0]) if rep["penalties"] else None)
                m["winner"] = _match_winner(m["home"], m["away"], gh, ga, pen)
                m["score"] = f"{gh} - {ga}" + (f" ({pen[0]}-{pen[1]} p)" if pen else "")
                m["played"] = True
                if m["winner"] == "São Paulo":
                    prizes = [3.0, 4.0, 7.0]
                    rep["prize_msg"] = _award_prize(state, prizes[p["ko_stage_idx"]], f"Paulistão ({st_name})")
                    if st_name == "Final":
                        p["result"] = "Campeão Paulista!"
                        tname = f"Paulistão {comps['season']}"
                        state["football"]["titles"].append(tname)
                        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 14)
                        rep["prize_msg"] += _handle_title_financials(state, tname)
                else:
                    p["spfc_alive"] = False
                    p["result"] = f"Eliminado na {st_name}"
                spfc_reports.append(rep)
            else:
                gh, ga, pen = _sim_neutral_score(state, m["home"], m["away"], True)
                m["winner"] = _match_winner(m["home"], m["away"], gh, ga, pen)
                m["score"] = f"{gh} - {ga}" + (f" ({pen[0]}-{pen[1]} p)" if pen else "")
                m["played"] = True
            winners.append(m["winner"])

        p["ko_stage_idx"] += 1
        if p["ko_stage_idx"] == 1 and len(winners) == 4:
            p["bracket"]["Semifinal"] = [
                {"home": winners[0], "away": winners[3], "played": False, "score": None, "winner": None},
                {"home": winners[1], "away": winners[2], "played": False, "score": None, "winner": None},
            ]
        elif p["ko_stage_idx"] == 2 and len(winners) == 2:
            p["bracket"]["Final"] = [{"home": winners[0], "away": winners[1], "played": False, "score": None, "winner": None}]
        elif p["ko_stage_idx"] == 3 and winners:
            p["champion"] = winners[0]

    # 3. Brasileirão Série A (38 rodadas)
    br = comps["brasileirao"]
    for fx in br["schedule"]:
        if not fx["played"] and fx["date"] == cur_date:
            rep = simulate_spfc_match_core(state, {
                "comp": "brasileirao", "comp_name": f"Brasileirão — Rodada {fx['round']}/38",
                "opp": fx["opp"], "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            })
            fx["played"] = True
            fx["score"] = f"{rep['home_goals']} - {rep['away_goals']}"
            br["round"] += 1
            for h, a in fx["pairs"]:
                if "São Paulo" in (h, a):
                    gh, ga = (rep["sp_goals"], rep["opp_goals"]) if h == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                else:
                    gh, ga, _ = _sim_neutral_score(state, h, a, False)
                _apply_table_result(br["table"], h, a, gh, ga)
            pos = get_brasileirao_position(state)
            state["football"].setdefault("position_history", []).append(pos)
            if br["round"] >= 38:
                ranked = sort_table(br["table"])
                br["champion"] = ranked[0]["team"]
                br["relegated"] = [r["team"] for r in ranked[-4:]]
                sp_row = br["table"]["São Paulo"]
                br["result"] = f"{pos}º lugar ({sp_row['pts']} pts)"
                # Cota de Performance de TV paga em Dezembro conforme posição na tabela!
                prize_val = max(12.0, round(54.0 - (pos - 1) * 2.2, 1))
                rep["prize_msg"] = _award_prize(state, prize_val, f"{pos}º lugar no Brasileirão", is_tv_perf=True)
                if pos == 1:
                    tname = f"Brasileirão {comps['season']}"
                    state["football"]["titles"].append(tname)
                    state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 22)
                    rep["prize_msg"] += _handle_title_financials(state, tname)
                elif pos >= 17:
                    state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 28)
            spfc_reports.append(rep)

    # 4. Copa do Brasil (todas as fases simuladas até a Final, mesmo se o SPFC cair!)
    cdb = comps["copa_brasil"]
    if cdb["stage_idx"] < len(cdb["stages"]) and cur_date == cdb["dates"][cdb["stage_idx"]]:
        st_name = cdb["stages"][cdb["stage_idx"]]
        prizes = [3.5, 4.5, 9.5, 31.5, 73.5]
        results = []
        winners = []
        for h, a in cdb["current_pairs"]:
            if "São Paulo" in (h, a):
                opp = a if h == "São Paulo" else h
                rep = simulate_spfc_match_core(state, {
                    "comp": "copa_brasil", "comp_name": f"Copa do Brasil — {st_name}",
                    "opp": opp, "opp_str": _team_strength(opp), "home": h == "São Paulo", "knockout": True,
                })
                gh, ga = (rep["sp_goals"], rep["opp_goals"]) if h == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                pen = rep["penalties"] if h == "São Paulo" else ((rep["penalties"][1], rep["penalties"][0]) if rep["penalties"] else None)
                win_t = _match_winner(h, a, gh, ga, pen)
                if win_t == "São Paulo":
                    rep["prize_msg"] = _award_prize(state, prizes[cdb["stage_idx"]], f"Copa do Brasil ({st_name})")
                    if st_name == "Final":
                        cdb["result"] = "Campeão da Copa do Brasil!"
                        tname = f"Copa do Brasil {comps['season']}"
                        state["football"]["titles"].append(tname)
                        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 20)
                        rep["prize_msg"] += _handle_title_financials(state, tname)
                else:
                    cdb["spfc_alive"] = False
                    cdb["result"] = f"Eliminado na {st_name}"
                    if cdb["stage_idx"] < 2:
                        _handle_early_elimination(state, f"Copa do Brasil — {st_name}", 18.0, 4200)
                spfc_reports.append(rep)
            else:
                gh, ga, pen = _sim_neutral_score(state, h, a, True)
                win_t = _match_winner(h, a, gh, ga, pen)
            score_s = f"{gh} - {ga}" + (f" ({pen[0]}-{pen[1]} p)" if pen else "")
            results.append({"home": h, "away": a, "score": score_s, "winner": win_t, "played": True})
            winners.append(win_t)

        cdb["bracket"][st_name] = results
        cdb["stage_idx"] += 1
        if cdb["stage_idx"] < len(cdb["stages"]):
            cdb["current_pairs"] = [(winners[i], winners[i + 1]) for i in range(0, len(winners) - 1, 2)]
        else:
            cdb["current_pairs"] = []
            cdb["champion"] = winners[0] if winners else None

    # 5. Continental — Fase de Grupos (6 rodadas completas)
    cont = comps["continental"]
    is_lib = cont["name"] == "Libertadores"
    for fx in cont["group_schedule"]:
        if not fx["played"] and fx["date"] == cur_date:
            rep = simulate_spfc_match_core(state, {
                "comp": "continental_group", "comp_name": f"{cont['name']} — Grupo R{fx['round']}/6",
                "opp": fx["opp"], "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            })
            fx["played"] = True
            fx["score"] = f"{rep['home_goals']} - {rep['away_goals']}"
            if rep["won"]:
                rep["prize_msg"] = _award_prize(state, 1.8 if is_lib else 0.7, f"Vitória na {cont['name']}")
            for h, a in fx["pairs"]:
                if "São Paulo" in (h, a):
                    gh, ga = (rep["sp_goals"], rep["opp_goals"]) if h == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                else:
                    gh, ga, _ = _sim_neutral_score(state, h, a, False)
                _apply_table_result(cont["group_table"], h, a, gh, ga)
            spfc_reports.append(rep)

            if all(x["played"] for x in cont["group_schedule"]):
                granked = [r["team"] for r in sort_table(cont["group_table"])]
                qual_g = granked[:2]
                if "São Paulo" not in qual_g:
                    cont["spfc_alive"] = False
                    cont["result"] = f"Eliminado na Fase de Grupos ({granked.index('São Paulo') + 1}º)"
                    _handle_early_elimination(state, f"{cont['name']} — Fase de Grupos", 24.0 if is_lib else 15.0, 5200)
                others = list(cont["other_pool"])
                random.shuffle(others)
                all16 = qual_g + others[:14]
                while len(all16) < 16:
                    extra = random.choice(list(data.SERIE_A.keys()))
                    if extra not in all16:
                        all16.append(extra)
                random.shuffle(all16)
                cont["current_pairs"] = [(all16[i], all16[i + 1]) for i in range(0, 16, 2)]

    # 6. Continental — Mata-Mata (Oitavas -> Final)
    if cont["ko_stage_idx"] < 4 and cur_date == cont["ko_dates"][cont["ko_stage_idx"]] and cont["current_pairs"]:
        st_name = cont["ko_stages"][cont["ko_stage_idx"]]
        ko_prizes = [6.5, 9.0, 12.0, 95.0] if is_lib else [3.0, 4.0, 5.5, 32.0]
        results, winners = [], []
        for h, a in cont["current_pairs"]:
            if "São Paulo" in (h, a):
                opp = a if h == "São Paulo" else h
                rep = simulate_spfc_match_core(state, {
                    "comp": "continental_ko", "comp_name": f"{cont['name']} — {st_name}",
                    "opp": opp, "opp_str": _team_strength(opp), "home": h == "São Paulo", "knockout": True,
                })
                gh, ga = (rep["sp_goals"], rep["opp_goals"]) if h == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                pen = rep["penalties"] if h == "São Paulo" else ((rep["penalties"][1], rep["penalties"][0]) if rep["penalties"] else None)
                win_t = _match_winner(h, a, gh, ga, pen)
                if win_t == "São Paulo":
                    rep["prize_msg"] = _award_prize(state, ko_prizes[cont["ko_stage_idx"]], f"{cont['name']} ({st_name})")
                    if st_name == "Final":
                        cont["result"] = f"Campeão da {cont['name']}!"
                        tname = f"{cont['name']} {comps['season']}"
                        state["football"]["titles"].append(tname)
                        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + (25 if is_lib else 16))
                        rep["prize_msg"] += _handle_title_financials(state, tname)
                else:
                    cont["spfc_alive"] = False
                    cont["result"] = f"Eliminado na {st_name}"
                    if cont["ko_stage_idx"] == 0:
                        _handle_early_elimination(state, f"{cont['name']} — Oitavas", 20.0 if is_lib else 14.0, 3800)
                spfc_reports.append(rep)
            else:
                gh, ga, pen = _sim_neutral_score(state, h, a, True)
                win_t = _match_winner(h, a, gh, ga, pen)
            score_s = f"{gh} - {ga}" + (f" ({pen[0]}-{pen[1]} p)" if pen else "")
            results.append({"home": h, "away": a, "score": score_s, "winner": win_t, "played": True})
            winners.append(win_t)

        cont["bracket"][st_name] = results
        cont["ko_stage_idx"] += 1
        if cont["ko_stage_idx"] < 4:
            cont["current_pairs"] = [(winners[i], winners[i + 1]) for i in range(0, len(winners) - 1, 2)]
        else:
            cont["current_pairs"] = []
            cont["champion"] = winners[0] if winners else None

    return spfc_reports


def archive_current_season(state: dict, net_result: float, end_debt: float) -> dict:
    """Guarda tabelas, chaves, campeões e desempenho da temporada encerrada para consulta nos anos seguintes."""
    comps = state["football"]["competitions"]
    p, br, cdb, cont = comps["paulistao"], comps["brasileirao"], comps["copa_brasil"], comps["continental"]
    sp_br = br["table"]["São Paulo"]
    pos = get_brasileirao_position(state)

    snap = {
        "year": comps["season"],
        "continental_name": cont["name"],
        "paulistao": {
            "champion": p["champion"],
            "spfc_result": p["result"] or "Encerrado",
            "table": sort_table(p["table"]),
            "bracket": deepcopy(p["bracket"]),
        },
        "brasileirao": {
            "champion": br["champion"],
            "spfc_pos": pos,
            "spfc_pts": sp_br["pts"],
            "spfc_result": br["result"] or f"{pos}º lugar ({sp_br['pts']} pts)",
            "table": sort_table(br["table"]),
            "relegated": list(br.get("relegated", [])),
        },
        "copa_brasil": {
            "champion": cdb["champion"],
            "spfc_result": cdb["result"] or "Encerrado",
            "bracket": deepcopy(cdb["bracket"]),
        },
        "continental": {
            "name": cont["name"],
            "champion": cont["champion"],
            "spfc_result": cont["result"] or "Encerrado",
            "group_table": sort_table(cont["group_table"]),
            "bracket": deepcopy(cont["bracket"]),
        },
        "finance_net": net_result,
        "debt_end": end_debt,
    }
    state["football"].setdefault("season_archive", []).insert(0, snap)
    return snap


def sorted_brasileirao_table(state: dict) -> list[dict]:
    return sort_table(state["football"]["competitions"]["brasileirao"]["table"])


def get_brasileirao_position(state: dict) -> int:
    for idx, row in enumerate(sorted_brasileirao_table(state), start=1):
        if row["team"] == "São Paulo":
            return idx
    return 10


def monthly_payroll_millions(state: dict) -> float:
    return finance.payroll_breakdown_monthly(state)["total"]


def generate_incoming_offer(state: dict) -> dict | None:
    squad = state["football"]["squad"]
    if len(squad) <= 18 or len(state["football"]["incoming_offers"]) >= 3:
        return None
    existing = {o["player_id"] for o in state["football"]["incoming_offers"]}
    cands = [p for p in squad if p["id"] not in existing and p["value"] >= 4.0]
    if not cands:
        return None
    p = random.choices(cands, weights=[p["value"] + (8 if p["cotia"] else 0) for p in cands], k=1)[0]
    buyer = random.choice(data.FOREIGN_BUYERS)
    amount = round(p["value"] * random.uniform(0.88, 1.32), 1)
    upfront = round(amount * 0.45, 1)
    installments = round((amount - upfront) / 12.0, 2)
    offer = {
        "id": random.randint(10000, 99999), "player_id": p["id"], "player_name": p["name"],
        "pos": p["pos"], "age": p["age"], "ovr": p["ovr"], "buyer": buyer,
        "amount": amount, "upfront": upfront, "monthly": installments, "months": 12,
        "created_date": state.get("date"), "days_left": 10,
    }
    state["football"]["incoming_offers"].append(offer)
    return offer


def tick_transfer_offers_daily(state: dict) -> list[str]:
    """Decrementa o prazo diário das propostas de compra de atletas e remove as expiradas."""
    kept, expired_msgs = [], []
    for o in state["football"].get("incoming_offers", []):
        dl = int(o.get("days_left", 10)) - 1
        if dl <= 0:
            expired_msgs.append(f"Proposta expirada: {o['buyer']} retirou a oferta de R$ {o['amount']:.1f} mi por {o['player_name']}.")
        else:
            o["days_left"] = dl
            kept.append(o)
    state["football"]["incoming_offers"] = kept
    return expired_msgs


def reset_season_match_counters(state: dict) -> None:
    """Reinicia contadores de pré-temporada e intervalo entre jogos na virada de temporada."""
    fb = state["football"]
    fb["season_matches_played"] = 0
    fb["last_match_date"] = None
    fb["last_lineup_ids"] = []
    fb["consecutive_losses"] = 0
    fb["pitch_condition"] = 90
    for club in fb.get("clubs", {}).values():
        club["season_matches_played"] = 0
        club["last_match_date"] = None
        club["rotated_last"] = False

