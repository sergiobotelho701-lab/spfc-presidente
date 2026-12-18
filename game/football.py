"""Simulação de futebol v7:
- Motor probabilístico Log-Linear (α=0,030) + Matriz Conjunta Dixon-Coles 9×9 (ρ=-0,10),
  pré-temporada Série A (J1–J6), fadiga de sequência (≤3d) e simetria completa dos clubes;
- Paulistão em 8 rodadas (4 potes com clássicos obrigatórios), Pirâmide Nacional (Séries A/B/C/D)
  e Libertadores + Sul-Americana simultâneas;
- Scout multidisciplinar com cauda longa sem teto rígido, DM transparente com relatório mensal,
  Cotia com pressão de saída e diretrizes ao técnico, Arbitragem com CBF/geladeira e Relatório
  Completo de Partida.
"""

import math
import random
from copy import deepcopy
from datetime import date, timedelta
from . import (
    data, finance, infrastructure, refereeing, scout_system,
    coaches, competitions_pyramid, competition_prizes, torcida,
)


TACTICS_STYLE = {
    "pressao_alta": {"label": "Pressão Alta", "atk": 2.8, "def": 1.2, "stamina": 1.26, "tempo": 1.12},
    "posse": {"label": "Posse de Bola", "atk": 2.2, "def": 1.6, "stamina": 1.06, "tempo": 0.96},
    "equilibrado": {"label": "Equilibrado", "atk": 1.5, "def": 1.6, "stamina": 1.00, "tempo": 1.00},
    "transicao_rapida": {"label": "Transição Rápida", "atk": 2.1, "def": 2.1, "stamina": 1.12, "tempo": 1.08},
    "bloco_baixo": {"label": "Bloco Baixo / Reativo", "atk": 0.9, "def": 3.2, "stamina": 0.92, "tempo": 0.88},
    "jogo_direto": {"label": "Jogo Direto / Vertical", "atk": 2.3, "def": 1.4, "stamina": 1.10, "tempo": 1.10},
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
    ("pressao_alta", "transicao_rapida"): -1.8,
    ("pressao_alta", "jogo_direto"): -1.2,
    ("posse", "contra_ataque"): +1.8,
    ("posse", "bloco_baixo"): +1.6,
    ("posse", "pressao_alta"): -2.2,
    ("contra_ataque", "pressao_alta"): +2.4,
    ("contra_ataque", "posse"): -1.6,
    ("transicao_rapida", "pressao_alta"): +2.2,
    ("transicao_rapida", "bloco_baixo"): -1.4,
    ("bloco_baixo", "transicao_rapida"): +1.8,
    ("bloco_baixo", "posse"): -1.5,
    ("jogo_direto", "pressao_alta"): +1.5,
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
    "transicao_rapida": {
        "ZAG": "Zagueiro rápido de antecipação e cobertura",
        "LD": "Lateral profundo de arrancada em velocidade",
        "LE": "Lateral profundo de arrancada em velocidade",
        "VOL": "Volante recuperador com lançamento rápido",
        "MEI": "Meia vertical de condução acelerada",
        "ATA": "Atacante explosivo para atacar costas da defesa",
        "GOL": "Goleiro de reposição rápida em contra-ataque",
    },
    "bloco_baixo": {
        "ZAG": "Zagueiro imponente no jogo aéreo e área",
        "LD": "Lateral sólido no duelo 1v1 defensivo",
        "LE": "Lateral sólido no duelo 1v1 defensivo",
        "VOL": "Volante marcador de proteção à área",
        "MEI": "Meia disciplinado de ligação longa",
        "ATA": "Atacante brigador de retenção e contra-golpe",
        "GOL": "Goleiro seguro sob bombardeio e cruzamentos",
    },
    "jogo_direto": {
        "ZAG": "Zagueiro físico com bola longa precisa",
        "LD": "Lateral cruzador de amplitude constante",
        "LE": "Lateral cruzador de amplitude constante",
        "VOL": "Volante físico de segunda bola",
        "MEI": "Meia de infiltração e chute de fora",
        "ATA": "Centroavante de referência aérea e pivô",
        "GOL": "Goleiro com tiro de meta longo preciso",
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
    for pool in (
        data.SERIE_A, data.SERIE_B, data.SERIE_C, data.SERIE_D,
        data.REGIONAL_ASCENDING_POOL, data.PAULISTAO,
        data.LIBERTADORES_POOL, data.SULAMERICANA_POOL,
    ):
        if name in pool:
            return pool[name]
    return 65


def _build_opponent_club(name: str, base_ovr: int, seed_offset: int = 0) -> dict:
    rng = random.Random(sum(ord(ch) for ch in name) * 31 + seed_offset + 2027)
    style = data.TEAM_STYLES.get(name)
    if not style:
        style = "posse" if base_ovr >= 75 else ("contra_ataque" if base_ovr <= 66 else rng.choice(["equilibrado", "contra_ataque", "pressao_alta"]))
    fin_h = CLUB_FINANCIAL_BASE.get(name, int(_clamp(44 + (base_ovr - 58) * 1.4 + rng.randint(-10, 10), 32, 86)))
    coach_tac = int(_clamp(base_ovr + rng.randint(-6, 7), 48, 86))
    delay_m = 1 if (fin_h <= 46 and rng.random() < 0.40) else 0
    key_positions = ["ATA", "MEI", "ZAG", "VOL", "GOL"]
    key_players = []
    for kpos in key_positions[:4]:
        pname = f"{rng.choice(data.FIRST_NAMES)} {rng.choice(data.LAST_NAMES)}"
        povr = int(_clamp(base_ovr + rng.randint(-2, 5), 52, 88))
        key_players.append({"name": pname, "pos": kpos, "ovr": povr, "age": rng.randint(20, 33)})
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
        "recent_results": [],
        "key_players": key_players,
    }


def create_opponent_clubs() -> dict:
    """Cria a estrutura simétrica para todos os clubes da Pirâmide Nacional (A/B/C/D), Paulistão e Continentais."""
    clubs = {}
    for pool in (
        data.SERIE_A, data.SERIE_B, data.SERIE_C, data.SERIE_D,
        data.REGIONAL_ASCENDING_POOL, data.PAULISTAO,
        data.LIBERTADORES_POOL, data.SULAMERICANA_POOL,
    ):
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
            ovr_eff = max(50.0, ovr_eff - 2.3)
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


def _update_opponent_after_match(
    state: dict,
    name: str,
    goals_for: int,
    goals_against: int,
    rotated: bool = False,
    opp_name: str = "",
) -> None:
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
    rec = club.setdefault("recent_results", [])
    rec.insert(0, {
        "date": state.get("date"),
        "opp": opp_name,
        "score": f"{goals_for}-{goals_against}",
        "res": "V" if won else ("D" if lost else "E"),
    })
    club["recent_results"] = rec[:6]


def update_opponents_monthly(state: dict) -> None:
    """Atualiza mensalmente o físico, adequação posicional e situação fiscal/atrasos de todos os rivais."""
    clubs = state["football"].setdefault("clubs", create_opponent_clubs())
    for club in clubs.values():
        club["fitness"] = round(_clamp(club["fitness"] + random.uniform(5.0, 10.0), 68.0, 96.0), 1)
        club["positional_fit"] = round(_clamp(club["positional_fit"] + random.uniform(-4.5, 4.5), 68.0, 96.0), 1)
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
    _update_opponent_after_match(state, home_name, ga, gb, rotated=eh["rotated"], opp_name=away_name)
    _update_opponent_after_match(state, away_name, gb, ga, rotated=ea["rotated"], opp_name=home_name)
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
    """Gera datas reais sem colisões (Jan–Dez, quartas e domingos):
       - Paulistão: exatamente 8 rodadas (Formato Suíço / 4 Potes) + Quartas, Semi e Final em Março.
    """
    d_start = _nth_weekday_on_or_after(season, 1, 14, 6)  # primeiro domingo >= 14/01
    pau_dates = []
    cur = d_start
    while len(pau_dates) < 8:
        pau_dates.append(cur.isoformat())
        cur = cur + timedelta(days=3 if cur.weekday() == 6 else 4)  # Dom -> Qua -> Dom
    # Quartas, Semi e Final nos próximos 3 domingos após as 8 rodadas
    ko_sun = cur if cur.weekday() == 6 else (cur + timedelta(days=(6 - cur.weekday())))
    if ko_sun <= date.fromisoformat(pau_dates[-1]):
        ko_sun += timedelta(days=7)
    pau_ko_dates = [
        ko_sun.isoformat(),
        (ko_sun + timedelta(days=7)).isoformat(),
        (ko_sun + timedelta(days=14)).isoformat(),
    ]

    # 2. Datas fixas de Copa do Brasil (5 datas, quartas livres)
    cdb_dates = [
        _nth_weekday_on_or_after(season, 3, 25, 2).isoformat(),   # 3ª Fase (fim de março)
        _nth_weekday_on_or_after(season, 5, 17, 2).isoformat(),   # Oitavas (maio)
        _nth_weekday_on_or_after(season, 7, 19, 2).isoformat(),   # Quartas (julho)
        _nth_weekday_on_or_after(season, 10, 11, 2).isoformat(),  # Semifinal (outubro)
        _nth_weekday_on_or_after(season, 11, 8, 2).isoformat(),   # Final (novembro)
    ]

    # 3. Datas das Continentais (6 rodadas de grupos + Oitavas, Quartas, Semi, Final = 10 datas)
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
    br_start = _nth_weekday_on_or_after(season, 4, 1, 6)
    sundays, wednesdays = [], []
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

    need_wed = max(0, 38 - len(sundays))
    step = max(1, len(wednesdays) // max(1, need_wed))
    picked_wed = [wednesdays[i] for i in range(0, len(wednesdays), step)][:need_wed]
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


# ---------------------------------------------------------------- Criação da temporada e competições (v7)
def create_season_competitions(
    season: int,
    continental: str = "Sul-Americana",
    serie_a_clubs: dict | None = None,
    serie_b_clubs: dict | None = None,
    serie_c_clubs: dict | None = None,
    serie_d_clubs: dict | None = None,
) -> dict:
    dates = _generate_season_dates(season)

    # 1. Paulistão (16 clubes em 4 Potes, EXATAMENTE 8 rodadas + Quartas/Semi/Final)
    pau_teams = ["São Paulo"] + list(data.PAULISTAO.keys())[:15]
    pau_table = {t: _make_table_row(t) for t in pau_teams}
    pau_rounds, pau_pots = competitions_pyramid.build_paulistao_pots_schedule()
    pau_schedule = []
    for idx, pairs in enumerate(pau_rounds):
        sp_pair = next(((h, a) for h, a in pairs if "São Paulo" in (h, a)), None)
        opp = sp_pair[1] if sp_pair[0] == "São Paulo" else sp_pair[0]
        home = sp_pair[0] == "São Paulo"
        pau_schedule.append({
            "round": idx + 1, "date": dates["pau_group"][idx], "pairs": pairs,
            "opp": opp, "opp_str": _team_strength(opp), "home": home,
            "is_classic": opp in data.RIVAIS, "played": False, "score": None, "match_id": None,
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
            "opp": opp, "opp_str": _team_strength(opp), "home": home, "played": False, "score": None, "match_id": None,
        })

    # 2b. Pirâmide Nacional: Séries B, C e D simuladas ativamente
    pyramid = competitions_pyramid.create_national_pyramid(
        season, dates["br"],
        serie_b_clubs=serie_b_clubs, serie_c_clubs=serie_c_clubs, serie_d_clubs=serie_d_clubs,
    )

    # 3. Copa do Brasil (3ª Fase -> Oitavas -> Quartas -> Semi -> Final)
    cdb_pool = [t for t in data.COPA_BR_POOL.keys() if t != "São Paulo"]
    random.shuffle(cdb_pool)
    cdb_32 = ["São Paulo"] + cdb_pool[:31]
    cdb_r1_pairs = [(cdb_32[i], cdb_32[i + 1]) for i in range(0, 32, 2)]
    cdb_stages = ["3ª Fase", "Oitavas de Final", "Quartas de Final", "Semifinal", "Final"]

    # 4. Continental do São Paulo (Libertadores OU Sul-Americana) + Continental Paralela (ambas simultâneas!)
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
            "opp": opp, "opp_str": _team_strength(opp), "home": home, "played": False, "score": None, "match_id": None,
        })

    other_cont_name = "Libertadores" if continental == "Sul-Americana" else "Sul-Americana"
    cont_secondary = competitions_pyramid.create_secondary_continental(
        season, other_cont_name, dates["cont_group"], dates["cont_ko"], serie_a_clubs=sa_map,
    )

    return {
        "season": season,
        "paulistao": {
            "name": "Paulistão",
            "format_label": "Formato Suíço / 4 Potes (8 Rodadas + Mata-Mata)",
            "total_rounds": 8,
            "pots": pau_pots,
            "table": pau_table,
            "schedule": pau_schedule,
            "ko_dates": dates["pau_ko"],
            "bracket": {"Quartas de Final": [], "Semifinal": [], "Final": []},
            "ko_stage_idx": 0,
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
        "serie_b": pyramid["serie_b"],
        "serie_c": pyramid["serie_c"],
        "serie_d": pyramid["serie_d"],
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
            "spfc_participating": True,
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
        "continental_secondary": cont_secondary,
    }


# ---------------------------------------------------------------- Inicialização do futebol, Cotia, DM e Scout
def _generate_cotia_academy(start_id: int, count: int = 10, k_cotia: float = 78.0, season: int = data.FIRST_SEASON, rng: random.Random | None = None) -> tuple[list[dict], int]:
    r = rng or random.Random(2027 + start_id)
    positions = ["GOL", "ZAG", "ZAG", "LD", "LE", "VOL", "MEI", "MEI", "ATA", "ATA"]
    traits = ["Veloz", "Técnico", "Liderança", "Finalizador", "Versátil", "Intenso", "Bola Parada", "Construtor"]
    academy = []
    used = set()
    for i in range(count):
        pos = positions[i % len(positions)]
        for _ in range(20):
            name = f"{r.choice(data.FIRST_NAMES)} {r.choice(data.LAST_NAMES)}"
            if name not in used:
                used.add(name)
                break
        age = r.randint(16, 19)
        ovr = r.randint(56, 63)
        # Cauda longa sem teto rígido aplicada à captação de Cotia!
        pot = max(ovr + 8, scout_system.sample_long_tail_rating(k_cotia, rng=r, floor=70))
        academy.append({
            "id": start_id + i,
            "name": name,
            "pos": pos,
            "age": age,
            "ovr": ovr,
            "pot": pot,
            "readiness": r.randint(35, 83),
            "trait": r.choice(traits),
            "contract_end": season + r.randint(1, 3),
            "months_ready_waiting": 0,
            "satisfaction": r.randint(72, 88),
            "harassment_clubs": [],
            "refusing_renewal": False,
        })
    return academy, start_id + count + 5


def create_initial_medical() -> dict:
    return {
        "chief": deepcopy(data.MEDICAL_CHIEFS[0]),
        "monthly_injuries": [],
        "monthly_reports": [],
        "matches_this_month": 0,
    }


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
            "transfer_listed": False, "loan_listed": False, "separated": False, "unhappy_reason": None,
            # Campos v8.0: anti-flipping, rendimento e ciclo de contrato / pré-contrato
            "signed_date": "2026-01-01",
            "apps_since_signed": 22,
            "rating_sum_season": 0.0,
            "rated_apps_season": 0,
            "pre_contract_club": None,
            "pre_contract_date": None,
        })

    academy, next_id = _generate_cotia_academy(len(squad) + 1, count=10, k_cotia=79.0, season=data.FIRST_SEASON)
    coach = deepcopy(data.COACH_INITIAL)
    coach.setdefault("confidence", 72)
    coach.setdefault("satisfaction", 72)
    coach.setdefault("is_interim", False)
    coach.setdefault("trusted_player_ids", [])
    coach.setdefault("pending_replacements", [])
    coach.setdefault("rounds_below_20", 0)
    coach.setdefault("warned_below_35", False)
    coach.setdefault("friction_log", [])
    coach.setdefault("promises", [])
    coach.setdefault("promises_labels", [])
    fb = {
        "next_player_id": next_id,
        "squad": squad,
        "coach": coach,
        "coach_market": coaches.create_initial_coach_market(),
        "coach_negotiation": None,
        "friendly_termination": None,
        "free_agents_departed": [],
        "contract_alerts_sent": {},
        "cotia_academy": academy,
        "cotia_promoted_log": [],
        "youth_directive": "autonomia",
        "scout": scout_system.create_initial_scout_state("pressao_alta"),
        "medical": create_initial_medical(),
        "refereeing": refereeing.create_initial_refereeing(),
        "incoming_offers": [],
        "competitions": create_season_competitions(data.FIRST_SEASON, continental="Sul-Americana"),
        "clubs": create_opponent_clubs(),
        "season_archive": [],
        "serie_a_pool": deepcopy(data.SERIE_A),
        "serie_b_pool": deepcopy(data.SERIE_B),
        "serie_c_pool": deepcopy(data.SERIE_C),
        "serie_d_pool": deepcopy(data.SERIE_D),
        "last_match": None,
        "match_reports": [],
        "next_match_id": 1,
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


# ---------------------------------------------------------------- Departamento Médico Transparente (v7)
def compute_medical_modifiers(state: dict) -> dict:
    """Expõe modificadores transparentes da gestão do DM: CT Barra Funda + Orçamento CT/DM + Chefe do DM."""
    fb = state["football"]
    med = fb.setdefault("medical", create_initial_medical())
    chief = med.get("chief") or data.MEDICAL_CHIEFS[0]
    eff = finance.budget_area_effects(state)
    infra_eff = infrastructure.compute_infrastructure_effects(state)

    chief_inj_mult = round(max(0.76, min(1.16, 1.0 - (chief["skill"] - 68) * 0.011)), 3)
    chief_rec_mult = round(max(0.75, min(1.15, 1.0 - (chief["skill"] - 68) * 0.010)), 3)

    total_inj_mult = round(max(0.45, min(2.20, eff["injury_mult"] * infra_eff["ct_injury_mult"] * chief_inj_mult)), 3)
    muscle_change_pct = round((total_inj_mult - 1.0) * 100.0, 1)
    recovery_days_mult = round(max(0.65, min(1.35, chief_rec_mult * (1.0 - infra_eff["ct_recovery_bonus"] * 0.04))), 3)
    recovery_change_pct = round((recovery_days_mult - 1.0) * 100.0, 1)
    total_rec_bonus = int(eff["recovery_bonus"] + infra_eff["ct_recovery_bonus"] + (1 if chief["skill"] >= 80 else 0))

    ct_asset = (state.get("infrastructure") or {}).get("assets", {}).get("ct_barra_funda", {"level": 3, "tech_level": 68, "condition": 78})
    return {
        "chief_name": chief["name"],
        "chief_skill": chief["skill"],
        "chief_specialty": chief.get("specialty", ""),
        "ct_level": ct_asset.get("level", 3),
        "ct_tech": round(float(ct_asset.get("tech_level", 68)), 0),
        "ct_condition": round(float(ct_asset.get("condition", 78)), 0),
        "budget_injury_mult": eff["injury_mult"],
        "ct_injury_mult": infra_eff["ct_injury_mult"],
        "chief_injury_mult": chief_inj_mult,
        "effective_injury_mult": total_inj_mult,
        "muscle_injury_change_pct": muscle_change_pct,
        "recovery_time_change_pct": recovery_change_pct,
        "recovery_days_mult": recovery_days_mult,
        "total_recovery_bonus": total_rec_bonus,
    }


def hire_medical_chief(state: dict, chief_name: str) -> tuple[bool, str]:
    cand = next((c for c in data.MEDICAL_CHIEFS if c["name"] == chief_name), None)
    if not cand:
        return False, "Chefe do Departamento Médico não encontrado."
    med = state["football"].setdefault("medical", create_initial_medical())
    if med["chief"]["name"] == chief_name:
        return False, f"{chief_name} já chefia o REFFIS Plus / DM."
    med["chief"] = deepcopy(cand)
    mods = compute_medical_modifiers(state)
    return True, (
        f"{chief_name} contratado para chefiar o Departamento Médico! "
        f"Modificador atual de lesões musculares: {mods['muscle_injury_change_pct']:+.1f}% | "
        f"Tempo médio de recuperação: {mods['recovery_time_change_pct']:+.1f}%."
    )


def generate_monthly_dm_report(state: dict, month_label: str) -> dict:
    """Consolida o relatório mensal visual do DM (4 KPIs + carga por setor + recuperação) e envia à Inbox."""
    fb = state["football"]
    med = fb.setdefault("medical", create_initial_medical())
    mods = compute_medical_modifiers(state)
    inj_list = list(med.get("monthly_injuries", []))
    matches_m = int(med.get("matches_this_month", 0))
    expected_inj = round(max(0.4, matches_m * 0.28 * mods["effective_injury_mult"]), 1)
    league_avg_inj = round(max(1.2, matches_m * 0.34), 1)
    days_lost = sum(max(4, int(x.get("games", 1)) * 5) for x in inj_list) + sum(
        max(3, int(p.get("injured", 0)) * 4) for p in fb["squad"] if p.get("injured", 0) > 0
    )
    avg_fit = round(sum(p["fitness"] for p in fb["squad"]) / max(1, len(fb["squad"])), 1)
    workload_label = "Muito Alta" if matches_m >= 8 else ("Alta" if matches_m >= 6 else ("Moderada" if matches_m >= 3 else "Leve"))

    # Carga física / risco muscular por setor do elenco (para mini gráfico de barras do card visual)
    sector_defs = [
        ("Goleiros", {"GOL"}),
        ("Defesa", {"ZAG", "LAT"}),
        ("Meio-Campo", {"VOL", "MEI"}),
        ("Ataque", {"ATA"}),
    ]
    sector_load = []
    for sec_name, pos_set in sector_defs:
        grp = [p for p in fb["squad"] if p.get("pos") in pos_set and not p.get("separated")]
        if grp:
            mean_fit = sum(int(p.get("fitness", 85)) for p in grp) / len(grp)
            inj_cnt = sum(1 for p in grp if int(p.get("injured", 0)) > 0)
            load_pct = min(98, max(18, int(round((100 - mean_fit) * 1.65 + matches_m * 4.5 + inj_cnt * 12))))
        else:
            mean_fit, inj_cnt, load_pct = 90.0, 0, 25
        sector_load.append({
            "sector": sec_name,
            "load_pct": load_pct,
            "avg_fitness": round(mean_fit, 1),
            "injured_count": inj_cnt,
        })

    active_injured = []
    for p in fb["squad"]:
        rem = int(p.get("injured", 0))
        if rem > 0:
            init_g = max(rem, int(p.get("injury_initial_games", rem + 2)))
            p["injury_initial_games"] = init_g
            rec_pct = min(95, max(8, int(round(((init_g - rem) / max(1, init_g)) * 100))))
            active_injured.append({
                "id": p["id"],
                "name": p["name"],
                "pos": p["pos"],
                "games_left": rem,
                "initial_games": init_g,
                "recovery_pct": rec_pct,
                "days_est": rem * 5,
            })

    report = {
        "month": month_label,
        "date": state["date"],
        "matches_played": matches_m,
        "workload_label": workload_label,
        "avg_squad_fitness": avg_fit,
        "injuries": inj_list,
        "actual_injuries": len(inj_list),
        "expected_injuries": expected_inj,
        "league_avg_injuries": league_avg_inj,
        "days_lost": days_lost,
        "sector_load": sector_load,
        "active_injured": active_injured,
        "modifiers": mods,
    }
    med.setdefault("monthly_reports", []).insert(0, report)
    med["monthly_reports"] = med["monthly_reports"][:12]
    med["monthly_injuries"] = []
    med["matches_this_month"] = 0

    # Respeita filtro de silenciamento de categoria da Inbox (mas mantém histórico no módulo DM)
    muted = set((state.get("ui_prefs") or {}).get("inbox_muted", []))
    if "dm" not in muted:
        mid = state.get("next_msg_id", 1)
        state["next_msg_id"] = mid + 1
        body_txt = (
            f"Relatório mensal do REFFIS Plus ({month_label}): {len(inj_list)} lesão(ões) registrada(s) "
            f"(média liga: {league_avg_inj:.1f}) • {days_lost} dias perdidos em {matches_m} partida(s). "
            f"Impacto da estrutura atual (CT Nv.{mods['ct_level']} + {mods['chief_name']}): "
            f"{mods['muscle_injury_change_pct']:+.1f}% na taxa de lesões musculares e "
            f"{mods['recovery_time_change_pct']:+.1f}% no tempo médio de recuperação."
        )
        msg = {
            "id": mid,
            "date": state["date"],
            "read": False,
            "status": "informativa",
            "reply_note": None,
            "sender_type": "dm",
            "category": "dm",
            "sender_name": mods["chief_name"],
            "sender_role": f"Chefe do Departamento Médico • REFFIS Plus (Nv. {mods['chief_skill']})",
            "subject": f"Relatório Mensal do Departamento Médico — {month_label}",
            "body": body_txt,
            "dm_report": report,
            "choices": [],
        }
        state.setdefault("messages", []).insert(0, msg)
        state["messages"] = state["messages"][:40]
    return report


# ---------------------------------------------------------------- Scout v8.0 (Fim do Exploit de Livres + 4 Pilares + Precisão)
def derive_coach_requests(state: dict) -> list[dict]:
    """O treinador analisa o elenco (e eventuais reposições cobradas) e define as posições prioritárias."""
    fb = state["football"]
    coach = coaches.ensure_coach_v8(state)
    style = coach.get("preferred_style", "equilibrado")
    slots = data.FORMATIONS.get(coach["preferred_formation"], data.FORMATIONS["4-3-3"])
    needed_by_pos = {}
    for s in slots:
        needed_by_pos[s] = needed_by_pos.get(s, 0) + 1

    pending_pos = {r["pos"] for r in coach.get("pending_replacements", [])}

    scores = []
    for pos in ("GOL", "ZAG", "LD", "LE", "VOL", "MEI", "ATA"):
        ps = sorted([p for p in fb["squad"] if p["pos"] == pos and not p.get("separated")], key=lambda x: x["ovr"], reverse=True)
        req_n = needed_by_pos.get(pos, 1)
        top_ovr = sum(p["ovr"] for p in ps[:req_n]) / max(1, min(len(ps), req_n)) if ps else 55
        avg_age = sum(p["age"] for p in ps[:req_n]) / max(1, min(len(ps), req_n)) if ps else 30
        depth_pen = max(0, (req_n * 2) - len(ps)) * 4.5
        age_pen = max(0, avg_age - 30) * 1.4
        rep_urg = 12.0 if pos in pending_pos else 0.0
        urgency = (76 - top_ovr) + depth_pen + age_pen + rep_urg
        scores.append((urgency, pos, top_ovr, avg_age))

    scores.sort(reverse=True)
    requests = []
    g_model = state.get("club_game_model", style)
    trait_map = STYLE_TRAITS.get(g_model, STYLE_TRAITS.get(style, STYLE_TRAITS["equilibrado"]))
    for idx, (urg, pos, top_ovr, avg_age) in enumerate(scores[:3]):
        prio = "Reposição Exigida" if pos in pending_pos else ("Alta" if idx == 0 else ("Média" if idx == 1 else "Complementar"))
        age_pref = "Renovação de setor" if avg_age >= 30 else "Titularidade / Rotação"
        requests.append({
            "pos": pos,
            "priority": prio,
            "characteristic": trait_map.get(pos, "Perfil adequado ao Modelo de Jogo"),
            "age_profile": age_pref,
            "desc": f"{pos} — {trait_map.get(pos, 'Reforço')} ({age_pref})",
        })
    return requests


def scout_capacity(state: dict) -> int:
    return scout_system.compute_scout_metrics(state)["k_scout"]


def refresh_monthly_scout_report(state: dict) -> list[dict]:
    """Gera relatórios mensais calibrados para v8.0:
       - Fim dos fenômenos livres de 20 anos (OVR 85–90 livres jovens = INEXISTENTES!):
         * Agentes livres são majoritariamente atletas de 24–35 anos (OVR 63–75) ou jovens dispensados de nível
           intermediário (19–23a, OVR ≤ 71, POT ≤ 77).
         * Oportunidades livres com OVR ≥ 80 são raríssimas (< 2%), restritas a veteranos/maduros (28–35a),
           disputadas por múltiplos clubes rivais/estrangeiros e exigem luvas pesadas + salário inflacionado!
       - Profundidade e margem de erro (±OVR) controladas pelo Orçamento de Observação e pelos 4 pilares.
    """
    fb = state["football"]
    sc = scout_system.ensure_scout_v8(state)
    reqs = derive_coach_requests(state)
    sc["coach_requests"] = reqs
    met = scout_system.compute_scout_metrics(state)
    k_scout = met["k_scout"]
    plan = sc["club_plan"]
    acq_phil = plan.get("acquisition_philosophy", "equilibrio_patrimonial")
    obs_b = float(plan.get("observation_budget_monthly", 0.35))
    tail_entry = float(met.get("tail_entry", 0.06))
    est_err = int(met.get("estimation_error_pts", 4))
    has_opp_scout = any(m["specialty"] == "oportunidades" for m in sc["staff"])
    infl = float(state["finance"].get("cost_inflation_index", 1.0))

    # Orçamento de Observação controla profundidade do relatório (6 a 12 alvos + 2 a 5 oportunidades)
    n_targets = max(6, min(12, int(round(5.5 + obs_b * 5.0 + (k_scout - 50) / 25.0))))
    n_opps = max(2, min(5, int(round(2.0 + obs_b * 2.2 + (1 if has_opp_scout else 0)))))
    used_names = {p["name"] for p in fb["squad"]}
    non_free_clubs = [c for c in data.MARKET_CLUBS if c != "Livre no mercado"]
    rng = random.Random()

    def build_free_agent_target(pos: str, char_txt: str, prio: str, kind: str) -> dict:
        for _ in range(25):
            name = f"{rng.choice(data.FIRST_NAMES)} {rng.choice(data.LAST_NAMES)}"
            if name not in used_names:
                used_names.add(name)
                break

        # 18% jovens dispensados de nível intermediário (19–23a, OVR 60–71, POT ≤ 77); 82% atletas de 24–35a
        if rng.random() < 0.18:
            age = rng.randint(19, 23)
            ovr = rng.randint(60, min(71, 65 + max(0, (k_scout - 55) // 6)))
            pot = min(77, ovr + rng.randint(3, 7))
            opp_reason = "Jovem dispensado sem custos (nível intermediário)"
        else:
            age = rng.randint(24, 35)
            # Livre OVR 80+ é raríssimo (< 2,0%, só com K_scout >= 74 e sinergia madura, idade 29–35)!
            rare_star_chance = 0.018 if (k_scout >= 74 and met["synergy_score"] >= 62) else 0.003
            if age >= 28 and rng.random() < rare_star_chance:
                ovr = rng.randint(80, 83)
                pot = ovr
                opp_reason = "Estrela livre em fim de ciclo europeu — ALTA DISPUTA & LUVAS PESADAS!"
            else:
                mean_ovr = min(74.5, 65.5 + (k_scout - 50) * 0.16)
                ovr = int(max(62, min(78, round(rng.gauss(mean_ovr, 2.6)))))
                if ovr >= 77 and age < 27:
                    age = rng.randint(28, 34)
                pot = min(80, ovr + (1 if age <= 26 else 0))
                opp_reason = "Passe livre (sem taxa ao clube, exige luvas ao atleta)"

        competing = []
        luvas_mult = 2.8
        sal_mult = 1.06
        if ovr >= 78:
            suitors_pool = ["Flamengo", "Palmeiras", "Botafogo", "Cruzeiro", "Al-Hilal (ARA)", "Monterrey (MEX)", "Besiktas (TUR)"]
            competing = rng.sample(suitors_pool, k=rng.randint(2, 4))
            luvas_mult = rng.uniform(5.5, 8.0)   # 5,5 a 8 salários de luvas!
            sal_mult = rng.uniform(1.28, 1.45)   # leilão salarial pesado!
        elif ovr >= 74:
            suitors_pool = ["Bahia", "Atlético-MG", "Internacional", "Grêmio", "Vasco", "Corinthians"]
            if rng.random() < 0.65:
                competing = rng.sample(suitors_pool, k=rng.randint(1, 2))
            luvas_mult = rng.uniform(3.8, 5.2)
            sal_mult = rng.uniform(1.14, 1.25)

        base_val = max(1.8, round(((max(61, ovr) - 59) ** 1.56) * (0.72 if age >= 31 else 0.92 if age >= 28 else 1.05) / 3.4, 1))
        raw_sal = (ovr - 58) * 41 * sal_mult * infl + rng.randint(-30, 55)
        salary = int(max(95, min(2400, round(raw_sal))))
        luvas_est = round(max(1.2, (salary * luvas_mult) / 1000.0), 2)

        ovr_lo = max(55, ovr - rng.randint(0, est_err))
        ovr_hi = min(99, ovr + rng.randint(0, est_err))
        fit_score = min(94, max(46, int(round(58 + (ovr - 68) * 1.4 + (met["alignment_score"] - 50) * 0.16 + rng.randint(-6, 6)))))

        pid = fb["next_player_id"]
        fb["next_player_id"] += 1
        return {
            "id": pid, "name": name, "pos": pos, "age": age, "ovr": ovr, "pot": pot,
            "ovr_range": f"{ovr_lo}–{ovr_hi}" if est_err > 1 else f"{ovr}",
            "club": "Livre no mercado", "fee": 0.0, "luvas_est": luvas_est,
            "salary": salary, "value": base_val,
            "competing_clubs": competing,
            "characteristic": char_txt, "fit_score": fit_score, "priority": prio,
            "kind": kind,
            "opportunity_reason": opp_reason + (f" • Disputado por {', '.join(competing[:2])}" if competing else ""),
            "generational_gem": False,
        }

    def build_contracted_target(pos: str, age: int, char_txt: str, prio: str, kind: str) -> dict:
        for _ in range(25):
            name = f"{rng.choice(data.FIRST_NAMES)} {rng.choice(data.LAST_NAMES)}"
            if name not in used_names:
                used_names.add(name)
                break

        pot_sample = scout_system.sample_long_tail_rating(k_scout, rng=rng, tail_entry=tail_entry, floor=66)
        if age <= 22:
            gap = rng.randint(5, 13)
            ovr = max(61, min(pot_sample, pot_sample - gap))
        elif age <= 26:
            gap = rng.randint(2, 6)
            ovr = max(63, min(pot_sample, pot_sample - gap))
        else:
            ovr = max(64, min(pot_sample, pot_sample - rng.randint(0, 2)))
        pot = max(ovr, pot_sample)

        club = rng.choice(non_free_clubs)
        age_mult = 1.38 if (age <= 23 and pot >= 80) else (1.22 if age <= 24 else (0.76 if age >= 30 else 1.0))
        base_val = max(2.5, round(((max(62, ovr) - 59) ** 1.64) * age_mult / 3.25, 1))

        if kind == "oportunidade":
            opp_tag = rng.choice(["Último ano de contrato", "Desvalorizado no clube", "Lista de negociáveis"])
            fee = round(base_val * rng.uniform(0.58, 0.80), 1)
            opp_reason = f"{opp_tag} (~{int(round((1 - fee / max(0.1, base_val)) * 100))}% abaixo do valor)"
            fit_score = min(88, max(48, int(round(58 + (ovr - 68) * 1.35 + rng.randint(-6, 6)))))
        else:
            bargain = rng.uniform(0.84, 1.08) if met["synergy_score"] >= 72 else rng.uniform(0.96, 1.26)
            fee = round(base_val * bargain, 1)
            opp_reason = None
            fit_score = min(99, max(56, int(round(66 + (ovr - 68) * 1.6 + (met["alignment_score"] - 55) * 0.24 + rng.randint(-5, 6)))))

        raw_sal = ((ovr - 58) * 40 + max(0, pot - 80) * 14) * infl + rng.randint(-35, 65)
        salary = int(max(95, min(2200, round(raw_sal))))
        luvas_est = round(max(0.8, fee * 0.10), 2)

        ovr_lo = max(55, ovr - rng.randint(0, est_err))
        ovr_hi = min(99, ovr + rng.randint(0, est_err))
        is_gem = pot >= 90

        pid = fb["next_player_id"]
        fb["next_player_id"] += 1
        return {
            "id": pid, "name": name, "pos": pos, "age": age, "ovr": ovr, "pot": pot,
            "ovr_range": f"{ovr_lo}–{ovr_hi}" if est_err > 1 else f"{ovr}",
            "club": club, "fee": fee, "luvas_est": luvas_est,
            "salary": salary, "value": base_val,
            "competing_clubs": ["Clube europeu"] if (pot >= 86 and rng.random() < 0.5) else [],
            "characteristic": char_txt, "fit_score": fit_score, "priority": prio,
            "kind": kind, "opportunity_reason": opp_reason, "generational_gem": is_gem,
        }

    report = []
    for i in range(n_targets):
        req = reqs[i % len(reqs)]
        if acq_phil == "valorizacao_revenda":
            age = rng.randint(18, 23)
            is_free = rng.random() < 0.05
        elif acq_phil == "pronto_decidir":
            age = rng.randint(25, 32)
            is_free = rng.random() < 0.14
        elif acq_phil == "oportunidades_baixo_custo":
            age = rng.randint(23, 33)
            is_free = rng.random() < 0.32
        else:
            age = rng.randint(20, 29)
            is_free = rng.random() < 0.12

        if is_free:
            report.append(build_free_agent_target(req["pos"], req["characteristic"], req["priority"], "pedido_tecnico"))
        else:
            report.append(build_contracted_target(req["pos"], age, req["characteristic"], req["priority"], "pedido_tecnico"))

    opportunities = []
    all_positions = ["GOL", "ZAG", "LD", "LE", "VOL", "MEI", "ATA"]
    for _ in range(n_opps):
        pos = rng.choice(all_positions)
        free_prob = 0.56 if (has_opp_scout or acq_phil == "oportunidades_baixo_custo") else 0.40
        if rng.random() < free_prob:
            opportunities.append(build_free_agent_target(pos, "Oportunidade Contratual", "Oportunidade", "oportunidade"))
        else:
            opportunities.append(build_contracted_target(pos, rng.randint(22, 33), "Oportunidade de Mercado", "Oportunidade", "oportunidade"))

    report.sort(key=lambda x: x["fit_score"], reverse=True)
    opportunities.sort(key=lambda x: (x["fee"] == 0, x["ovr"]), reverse=True)
    sc["report"] = report
    sc["opportunities"] = opportunities
    sc["last_month"] = state["date"][:7]
    return report


# ---------------------------------------------------------------- Base de Cotia (Prontidão, Assédio e Diretrizes v7/v8)
def set_youth_directive(state: dict, mode: str) -> tuple[bool, str]:
    """Diretriz presidencial ao treinador sobre a utilização/exposição dos jovens de Cotia."""
    if mode not in ("autonomia", "usar_mais", "reduzir_exposicao"):
        return False, "Diretriz de base inválida."
    fb = state["football"]
    coach = coaches.ensure_coach_v8(state)
    fb["youth_directive"] = mode
    yt = int(coach.get("youth_trust", 70))
    adapt = int(coach.get("adaptability", 60))

    if mode == "usar_mais":
        if yt >= 66 or adapt >= 65:
            coaches.adjust_coach_satisfaction(state, +2, "Alinhamento na diretriz de utilização de Cotia", send_inbox_on_alert=False)
            msg = (
                f"Diretriz 'Utilizar mais a base' acatada por {coach['name']} (Confiança Base {yt}): "
                "o treinador acelerará promoções de Cotia e dará mais minutos aos jovens para proteger ativos."
            )
        else:
            coaches.adjust_coach_satisfaction(state, -7, "Interferência presidencial forçando uso da base contra perfil do técnico")
            msg = (
                f"Atrito interno: {coach['name']} (perfil mais conservador com jovens, Base {yt}) "
                f"aceitou a cobrança a contragosto (-7 Satisfação → {coach['satisfaction']}/100), mas aumentará a atenção a Cotia."
            )
    elif mode == "reduzir_exposicao":
        if yt >= 78:
            coaches.adjust_coach_satisfaction(state, -5, "Restrição presidencial ao uso de jovens de Cotia")
            msg = (
                f"Diretriz 'Reduzir exposição da base' aplicada: {coach['name']} prefere lançar garotos, "
                f"mas segurará promessas verdes (-5 Satisfação → {coach['satisfaction']}/100)."
            )
        else:
            coaches.adjust_coach_satisfaction(state, +3, "Respaldo presidencial preservando jovens em jogos pesados", send_inbox_on_alert=False)
            msg = (
                f"Diretriz 'Reduzir exposição da base' elogiada por {coach['name']}: "
                "garotos verdes serão preservados de jogos de pressão extrema."
            )
    else:
        msg = f"Diretriz redefinida para 'Autonomia da Comissão': {coach['name']} decide livremente o ritmo de Cotia."

    state.setdefault("communication_flags", {})["youth_directive"] = mode
    return True, msg


def renew_cotia_contract(state: dict, youth_id: int) -> tuple[bool, str]:
    fb = state["football"]
    y = next((x for x in fb.get("cotia_academy", []) if x["id"] == youth_id), None)
    if not y:
        return False, "Atleta da base não encontrado."
    if y.get("refusing_renewal"):
        return False, (
            f"O staff de {y['name']} RECUSOU renovar! Ele está pronto ({y['readiness']}%) há "
            f"{y.get('months_ready_waiting', 1)} mês(es), recebe assédio de {', '.join(y.get('harassment_clubs', [])[:2]) or 'clubes externos'} "
            "e exige perspectiva real no profissional (cobre o treinador para utilizar mais a base!)."
        )
    y["contract_end"] = max(y.get("contract_end", state["season"] + 1), state["season"] + 4)
    y["satisfaction"] = min(96, int(y.get("satisfaction", 75)) + 8)
    y["harassment_clubs"] = []
    return True, f"Contrato de {y['name']} renovado até {y['contract_end']} (+8 satisfação na base)!"


def update_cotia_monthly(state: dict) -> list[str]:
    fb = state["football"]
    eff = finance.budget_area_effects(state)
    infra_eff = infrastructure.compute_infrastructure_effects(state)
    coach = fb["coach"]
    base_exec = next((e for e in state["politics"]["executives"] if e["role"] == "base"), None)
    exec_b = ((base_exec["skill"] - 65) * 0.15) if base_exec else -1.0
    youth_trust = coach.get("youth_trust", 65)
    directive = fb.get("youth_directive", "autonomia")
    k_cotia = max(68.0, min(95.0, 76.0 + eff["cotia_ovr_bonus"] * 1.4 + infra_eff["cotia_k_bonus"]))
    notes = []

    dir_shift = -7 if directive == "usar_mais" else (+7 if directive == "reduzir_exposicao" else 0)
    threshold = max(80, min(99, 96 - int((youth_trust - 50) * 0.22) + dir_shift))
    max_prom = 2 if directive == "usar_mais" else 1

    promoted = []
    lost_free = []
    for y in fb["cotia_academy"]:
        y.setdefault("contract_end", state["season"] + 2)
        y.setdefault("months_ready_waiting", 0)
        y.setdefault("satisfaction", 78)
        y.setdefault("harassment_clubs", [])
        y.setdefault("refusing_renewal", False)

        step = max(1, int(round(3.5 + eff["cotia_ovr_bonus"] * 0.65 + infra_eff["cotia_readiness_bonus"] + exec_b * 0.5 + random.randint(0, 3))))
        y["readiness"] = min(100, y["readiness"] + step)
        if random.random() < (0.18 + max(0, eff["cotia_ovr_bonus"]) * 0.03):
            y["ovr"] = min(y["pot"] - 4, y["ovr"] + 1)

        if y["readiness"] >= threshold and len(promoted) < max_prom and len(fb["squad"]) < 42:
            promoted.append(y)
            continue

        if y["readiness"] >= 84:
            y["months_ready_waiting"] = int(y["months_ready_waiting"]) + 1
            sat_drop = 12 if directive == "reduzir_exposicao" else 8
            y["satisfaction"] = max(15, int(y["satisfaction"]) - sat_drop)
            if y["months_ready_waiting"] >= 2 and not y["harassment_clubs"]:
                suitors = random.sample(data.FOREIGN_BUYERS, k=2)
                y["harassment_clubs"] = suitors
                notes.append(
                    f"ASSÉDIO EM COTIA: {y['name']} ({y['pos']}, prontidão {y['readiness']}%) está insatisfeito sem subir e "
                    f"recebe sondagens de {suitors[0]} e {suitors[1]}!"
                )
            if y["months_ready_waiting"] >= 3 or y["satisfaction"] <= 42:
                y["refusing_renewal"] = True
            if y["refusing_renewal"] and y["contract_end"] <= state["season"] and random.random() < 0.38:
                lost_free.append(y)
        else:
            y["satisfaction"] = min(92, int(y["satisfaction"]) + 1)

    for y in lost_free:
        fb["cotia_academy"] = [x for x in fb["cotia_academy"] if x["id"] != y["id"]]
        dest = (y.get("harassment_clubs") or ["clube europeu"])[0]
        notes.append(
            f"PERDA PATRIMONIAL EM COTIA: {y['name']} ({y['pos']}, POT {y['pot']}) recusou renovar por falta de espaço "
            f"no profissional e assinou pré-contrato DE GRAÇA com {dest}!"
        )
        state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 3)
        new_y, nid = _generate_cotia_academy(fb["next_player_id"], count=1, k_cotia=k_cotia, season=state["season"], rng=random.Random())
        fb["next_player_id"] = nid
        new_y[0]["readiness"] = random.randint(20, 45)
        fb["cotia_academy"].append(new_y[0])

    for y in promoted:
        fb["cotia_academy"] = [x for x in fb["cotia_academy"] if x["id"] != y["id"]]
        new_p = {
            "id": y["id"], "name": y["name"], "pos": y["pos"], "age": y["age"],
            "ovr": max(59, min(76, y["ovr"] + max(0, eff["cotia_ovr_bonus"] // 2))),
            "pot": max(74, min(99, y["pot"] + max(0, eff["cotia_ovr_bonus"] // 2))),
            "salary": 45, "contract_end": state["season"] + 3,
            "value": round(max(3.5, (y["pot"] - 65) * 0.55), 1),
            "acquisition_cost": 0.0, "book_value": 0.0, "monthly_amort": 0.0,
            "fitness": 95, "morale": 86, "injured": 0, "goals": 0, "assists": 0, "apps": 0, "cotia": True,
            "transfer_listed": False, "loan_listed": False, "separated": False, "unhappy_reason": None,
            "signed_date": state["date"], "apps_since_signed": 0,
            "rating_sum_season": 0.0, "rated_apps_season": 0,
            "pre_contract_club": None, "pre_contract_date": None,
        }
        fb["squad"].append(new_p)
        fb["cotia_promoted_log"].insert(0, {
            "date": state["date"], "name": new_p["name"], "pos": new_p["pos"],
            "age": new_p["age"], "ovr": new_p["ovr"], "pot": new_p["pot"], "coach": coach["name"],
        })
        fb["cotia_promoted_log"] = fb["cotia_promoted_log"][:20]
        notes.append(
            f"Base de Cotia: {coach['name']} promoveu {new_p['name']} ({new_p['pos']}, {new_p['age']}a, "
            f"OVR {new_p['ovr']}/POT {new_p['pot']}) ao profissional!"
        )
        new_y, nid = _generate_cotia_academy(fb["next_player_id"], count=1, k_cotia=k_cotia, season=state["season"], rng=random.Random())
        fb["next_player_id"] = nid
        new_y[0]["readiness"] = random.randint(20, 46)
        fb["cotia_academy"].append(new_y[0])

    if fb.get("season_matches_played", 0) >= 6:
        for p in fb["squad"]:
            if p.get("cotia") and p["age"] <= 21 and p.get("apps", 0) == 0 and not p.get("separated"):
                p["morale"] = max(25, p["morale"] - 4)
                p["unhappy_reason"] = "Sem minutos após subir de Cotia"

    return notes


# ---------------------------------------------------------------- Ciclo Completo de Contratos & Pré-Contratos da IA (v8.0)
def player_contract_months_left(state: dict, p: dict) -> int:
    """Meses restantes até 31/12/`contract_end` (ex.: Jan/2027 c/ fim 2027 = 12m; Jul/2027 = 6m; Dez/2027 = 1m)."""
    parts = state["date"].split("-")
    cur_year, cur_month = int(parts[0]), int(parts[1])
    end_year = int(p.get("contract_end", cur_year))
    return max(0, (end_year - cur_year) * 12 + (13 - cur_month))


def _expected_market_salary_k(state: dict, p: dict) -> int:
    """Salário mensal de mercado estimado (em R$ mil) para um atleta conforme OVR, idade e inflação acumulada."""
    infl = float(state["finance"].get("cost_inflation_index", 1.0))
    base_k = max(65.0, (float(p["ovr"]) - 57.5) * 44.0)
    if p["ovr"] >= 75:
        base_k *= 1.32
    if p["age"] >= 34 and p["ovr"] <= 73:
        base_k *= 0.80
    elif p["age"] <= 23 and p["pot"] >= 80:
        base_k *= 1.12
    return int(round((base_k * infl) / 5.0) * 5)


def preview_player_renewal(state: dict, player_id: int) -> dict | None:
    """Calcula as condições realistas de renovação contratual (bloqueando corte salarial irreal!)."""
    fb = state["football"]
    p = next((x for x in fb["squad"] if x["id"] == player_id), None)
    if not p:
        return None
    months_left = player_contract_months_left(state, p)
    mkt_sal = _expected_market_salary_k(state, p)
    cur_sal = int(p["salary"])

    # Regra v8.0 (Item 3.2): Reduções salariais SÓ podem ocorrer na renovação de veteranos 33+ anos sem mercado forte!
    can_reduce_veteran = (
        p["age"] >= 33
        and p["ovr"] <= 73
        and not p.get("pre_contract_club")
        and cur_sal > mkt_sal
    )
    if can_reduce_veteran:
        min_accept_sal = max(140, int(round(max(mkt_sal * 0.92, cur_sal * 0.78) / 5.0) * 5))
        asked_sal = max(min_accept_sal, int(round(cur_sal * 0.85 / 5.0) * 5))
        years_default = 1
        note = "Veterano 33+ sem assédio externo forte: aceita redução moderada (-12% a -22%) por +1 ano de vínculo."
    else:
        # Atletas < 33 anos ou titulares valorizados NUNCA aceitam redução salarial!
        floor_raise = 1.04 if cur_sal >= mkt_sal else 1.08
        min_accept_sal = int(round(max(cur_sal * floor_raise, mkt_sal * 0.95) / 5.0) * 5)
        asked_sal = int(round(max(min_accept_sal * 1.05, mkt_sal * 1.03) / 5.0) * 5)
        years_default = 3 if p["age"] <= 28 else (2 if p["age"] <= 32 else 1)
        note = "Contrato profissional vigente: atleta exige valorização compatível com seu OVR/mercado + luvas."

    luvas_mi = round(max(0.4, (asked_sal * (2.5 if p["ovr"] >= 73 else 1.5)) / 1000.0), 2)
    comm_mi = round(((asked_sal * 12.0 * years_default) / 1000.0) * 0.06, 2)

    return {
        "player_id": p["id"],
        "player_name": p["name"],
        "age": p["age"],
        "ovr": p["ovr"],
        "current_salary": cur_sal,
        "asked_salary": asked_sal,
        "min_accept_salary": min_accept_sal,
        "market_salary": mkt_sal,
        "months_left": months_left,
        "can_reduce_veteran": can_reduce_veteran,
        "years_default": years_default,
        "luvas_mi": luvas_mi,
        "comm_mi": comm_mi,
        "locked_pre_contract": p.get("pre_contract_club"),
        "note": note,
    }


def negotiate_player_renewal(
    state: dict,
    player_id: int,
    offered_salary: int | None = None,
    years_add: int = 2,
) -> tuple[bool, str]:
    """Negocia renovação contratual de atleta (com luvas, comissão de agente e bloqueio a pré-contrato já assinado)."""
    fb = state["football"]
    fin = state["finance"]
    p = next((x for x in fb["squad"] if x["id"] == player_id), None)
    if not p:
        return False, "Atleta não encontrado no elenco."
    if p.get("pre_contract_club"):
        return False, (
            f"Renovação impossível: {p['name']} já assinou PRÉ-CONTRATO com {p['pre_contract_club']} "
            "(Saída gratuita acordada ao término do vínculo)."
        )
    if fin.get("salary_delay_months", 0) >= 2:
        return False, f"O staff de {p['name']} recusou negociar renovação enquanto houver {fin['salary_delay_months']} meses de atraso salarial!"

    prev = preview_player_renewal(state, player_id)
    if not prev:
        return False, "Não foi possível calcular parâmetros de renovação."

    yrs = max(1, min(4, int(years_add or prev["years_default"])))
    if p["age"] >= 34:
        yrs = min(2, yrs)
    sal_off = int(offered_salary) if offered_salary is not None else int(prev["asked_salary"])

    # Tentativa de corte salarial em jogador < 33 anos ou com mercado -> recusa imediata e queda de moral!
    if sal_off < p["salary"] and not prev["can_reduce_veteran"]:
        p["morale"] = max(15, p["morale"] - 10)
        p["unhappy_reason"] = "Irritado com proposta de redução salarial"
        return False, (
            f"RECUSA IMEDIATA: {p['name']} ({p['age']}a, OVR {p['ovr']}) rejeitou reduzir o salário atual "
            f"(R$ {p['salary']}k → R$ {sal_off}k) e perdeu -10 de moral!"
        )

    if sal_off < prev["min_accept_salary"]:
        p["morale"] = max(18, p["morale"] - 5)
        return False, (
            f"Proposta recusada pelo empresário de {p['name']}: oferta de R$ {sal_off}k/mês ficou abaixo do piso exigido "
            f"(pedida: R$ {prev['asked_salary']}k/mês)."
        )

    luvas = round(max(0.3, (sal_off * (2.2 if p["ovr"] >= 73 else 1.3)) / 1000.0), 2)
    comm = round(((sal_off * 12.0 * yrs) / 1000.0) * 0.06, 2)
    upfront = round(luvas * 0.40 + comm * 0.30, 2)
    if fin["cash"] < upfront:
        return False, f"Caixa insuficiente para pagar entrada de luvas/intermediação da renovação (R$ {upfront:.2f} mi)."

    fin["cash"] = round(fin["cash"] - upfront, 2)
    fin["cf_ytd"]["saidas_parcelas_compras"] = round(fin["cf_ytd"]["saidas_parcelas_compras"] + upfront, 2)
    fin["dre_ytd"]["intermediacao_comissoes"] = round(fin["dre_ytd"]["intermediacao_comissoes"] + comm, 2)

    rem_pay = round((luvas + comm) - upfront, 2)
    if rem_pay >= 0.08:
        pid = fin.get("next_payable_id", 1)
        fin["next_payable_id"] = pid + 1
        fin["payables"].append({
            "id": pid,
            "desc": f"Luvas/Comissão renovação — {p['name']}",
            "kind": "comissao",
            "monthly": round(rem_pay / 10.0, 2),
            "months": 10,
        })

    # Luvas de renovação capitalizadas no intangível e amortizadas pelo novo prazo
    new_end = max(int(p["contract_end"]), state["season"]) + yrs
    rem_months_new = max(12, (new_end - state["season"] + 1) * 12)
    p["book_value"] = round(float(p.get("book_value", 0.0)) + luvas, 2)
    p["monthly_amort"] = round(p["book_value"] / rem_months_new, 3)

    old_sal = p["salary"]
    p["salary"] = sal_off
    p["contract_end"] = new_end
    p["morale"] = min(96, p["morale"] + 7)
    if p.get("unhappy_reason") and "contrato" in p["unhappy_reason"].lower():
        p["unhappy_reason"] = None

    # Se era homem de confiança em último ano, o técnico valoriza a retenção!
    coach = coaches.ensure_coach_v8(state)
    if p["id"] in coach.get("trusted_player_ids", []):
        coaches.adjust_coach_satisfaction(state, +3, f"Renovação de pilar do elenco ({p['name']})", send_inbox_on_alert=False)

    return True, (
        f"Contrato de {p['name']} renovado até dez/{new_end}! Salário: R$ {old_sal}k → R$ {sal_off}k/mês "
        f"(luvas R$ {luvas:.2f} mi + comissão agente R$ {comm:.2f} mi; pago à vista R$ {upfront:.2f} mi)."
    )


def get_expiring_contracts_list(state: dict, max_months: int = 12) -> list[dict]:
    """Retorna lista consolidada de atletas com vínculo vencendo em até `max_months` meses."""
    fb = state["football"]
    trusted = set(fb["coach"].get("trusted_player_ids", []))
    out = []
    for p in fb["squad"]:
        ml = player_contract_months_left(state, p)
        if ml <= max_months:
            prev = preview_player_renewal(state, p["id"])
            out.append({
                "id": p["id"],
                "name": p["name"],
                "pos": p["pos"],
                "age": p["age"],
                "ovr": p["ovr"],
                "pot": p["pot"],
                "salary": p["salary"],
                "value": p["value"],
                "contract_end": p["contract_end"],
                "months_left": ml,
                "pre_contract_club": p.get("pre_contract_club"),
                "is_trusted": p["id"] in trusted,
                "asked_salary": prev["asked_salary"] if prev else p["salary"],
                "can_reduce_veteran": prev["can_reduce_veteran"] if prev else False,
            })
    out.sort(key=lambda x: (x["months_left"], -x["ovr"]))
    return out


def check_contract_milestones_monthly(state: dict) -> list[str]:
    """Dispara alertas consolidados aos 12 meses (Jan) e aos 6 meses (Jul) dos contratos a vencer."""
    fb = state["football"]
    sent = fb.setdefault("contract_alerts_sent", {})
    parts = state["date"].split("-")
    cur_year, cur_month = int(parts[0]), int(parts[1])
    notes = []

    exp_12 = [p for p in get_expiring_contracts_list(state, max_months=12) if not p["pre_contract_club"]]
    if not exp_12:
        return notes

    key_12 = f"{cur_year}_12m"
    key_6 = f"{cur_year}_6m"

    def send_contract_msg(title: str, body: str) -> None:
        mid = int(state.get("next_msg_id", 1))
        state["next_msg_id"] = mid + 1
        state.setdefault("messages", []).insert(0, {
            "id": mid,
            "date": state["date"],
            "read": False,
            "status": "informativa",
            "reply_note": None,
            "sender_type": "diretoria",
            "sender_name": "Departamento Jurídico & Futebol",
            "sender_role": "Controle de Vínculos Federativos (BID/CBF)",
            "subject": title,
            "body": body,
            "deep_link": {"label": "Gerir Renovações de Contrato →", "screen": "elenco", "sub": "contratos"},
            "choices": [],
        })
        state["messages"] = state["messages"][:40]

    if cur_month in (1, 2) and not sent.get(key_12):
        sent[key_12] = True
        names = ", ".join(f"{x['name']} ({x['pos']}, OVR {x['ovr']})" for x in exp_12[:6])
        more = f" e mais {len(exp_12) - 6}" if len(exp_12) > 6 else ""
        subj = f"Alerta de Contratos (12 Meses): {len(exp_12)} atleta(s) entram no último ano de vínculo"
        body = (
            f"Presidente, {len(exp_12)} jogador(es) têm contrato encerrando em 31/12/{cur_year}: {names}{more}. "
            f"A partir de julho (≤ 6 meses), clubes rivais e do exterior poderão assinar pré-contrato gratuito! "
            f"Acesse 'Elenco → Contratos & Renovações' para definir quem renovar, vender ou liberar."
        )
        send_contract_msg(subj, body)
        notes.append(subj)

    exp_6 = [x for x in exp_12 if x["months_left"] <= 6]
    if cur_month >= 7 and exp_6 and not sent.get(key_6):
        sent[key_6] = True
        names = ", ".join(f"{x['name']} ({x['pos']}, OVR {x['ovr']})" for x in exp_6[:6])
        more = f" e mais {len(exp_6) - 6}" if len(exp_6) > 6 else ""
        subj = f"URGENTE — Janela de Pré-Contrato Aberta (≤ 6 Meses): {len(exp_6)} atleta(s) expostos!"
        body = (
            f"ATENÇÃO PATRIMONIAL: {len(exp_6)} atleta(s) entraram nos últimos 6 meses de contrato ({names}{more}) "
            f"e já podem assinar PRÉ-CONTRATO gratuito com outros clubes a qualquer momento! "
            f"Abra 'Elenco → Contratos & Renovações' imediatamente para evitar perdas sem compensação."
        )
        send_contract_msg(subj, body)
        notes.append(subj)

    return notes


def process_ai_pre_contracts_monthly(state: dict) -> list[str]:
    """Entre Julho e Dezembro (≤ 6 meses), clubes da IA oferecem pré-contratos reais a jogadores não renovados."""
    fb = state["football"]
    parts = state["date"].split("-")
    cur_month = int(parts[1])
    if cur_month < 7:
        return []

    notes = []
    delay_m = int(state["finance"].get("salary_delay_months", 0))
    trusted_ids = set(fb["coach"].get("trusted_player_ids", []))
    suitors_sa = [c for c in data.SERIE_A.keys() if c != "São Paulo"]

    for p in fb["squad"]:
        ml = player_contract_months_left(state, p)
        if ml > 6 or p.get("pre_contract_club"):
            continue
        # Jogadores de maior OVR, insatisfeitos ou com salários atrasados atraem pré-contratos rapidamente!
        base_prob = 0.08 + max(0.0, (p["ovr"] - 66) * 0.025) + (0.12 if p["morale"] < 58 else 0.0) + delay_m * 0.10
        if p["age"] >= 35 and p["ovr"] <= 71:
            base_prob *= 0.45
        if random.random() < min(0.55, base_prob):
            pool = data.FOREIGN_BUYERS if p["ovr"] >= 73 else (suitors_sa + ["Santos", "Athletico-PR", "Fortaleza"])
            dest = random.choice(pool)
            p["pre_contract_club"] = dest
            p["pre_contract_date"] = state["date"]
            p["transfer_listed"] = False
            p["loan_listed"] = False
            p["unhappy_reason"] = f"Saída gratuita acordada c/ {dest}"

            msg_txt = (
                f"PRÉ-CONTRATO ASSINADO: sem renovação nos últimos {ml} meses, {p['name']} ({p['pos']}, OVR {p['ovr']}) "
                f"assinou pré-contrato com {dest} e deixará o São Paulo DE GRAÇA em 31/12!"
            )
            notes.append(msg_txt)

            mid = int(state.get("next_msg_id", 1))
            state["next_msg_id"] = mid + 1
            state.setdefault("messages", []).insert(0, {
                "id": mid,
                "date": state["date"],
                "read": False,
                "status": "informativa",
                "reply_note": None,
                "sender_type": "mercado",
                "sender_name": "Alerta de Mercado / BID",
                "sender_role": "Monitoramento de Pré-Contratos",
                "subject": f"Saída Gratuita Acordada: {p['name']} assinou pré-contrato com {dest}",
                "body": (
                    f"{msg_txt} Valor de mercado perdido: R$ {p['value']:.1f} mi. "
                    "O atleta cumprirá o restante do vínculo até dezembro, mas não pode mais renovar."
                ),
                "deep_link": {"label": "Ver Contratos do Elenco →", "screen": "elenco", "sub": "contratos"},
                "choices": [],
            })
            state["messages"] = state["messages"][:40]

            if p["id"] in trusted_ids:
                c_notes = coaches.adjust_coach_satisfaction(
                    state, -9, f"Perda gratuita de titular de confiança ({p['name']}) por falta de renovação",
                )
                notes.extend(c_notes)

    return notes


def process_expired_contracts_year_end(state: dict, ended_year: int) -> list[str]:
    """Remove automaticamente em 31/12 todos os atletas cujo vínculo expirou sem renovação, com baixa contábil e Inbox."""
    fb = state["football"]
    fin = state["finance"]
    expired = [p for p in fb["squad"] if int(p.get("contract_end", ended_year + 1)) <= ended_year]
    if not expired:
        return []

    kept = [p for p in fb["squad"] if int(p.get("contract_end", ended_year + 1)) > ended_year]
    exp_ids = {p["id"] for p in expired}
    fb["squad"] = kept
    fb["incoming_offers"] = [o for o in fb.get("incoming_offers", []) if o["player_id"] not in exp_ids]

    total_bv = 0.0
    total_saved_sal_k = 0
    lines_txt = []
    departed_log = fb.setdefault("free_agents_departed", [])

    for p in expired:
        bv = round(float(p.get("book_value", 0.0)), 2)
        if bv > 0:
            total_bv += bv
            fin["dre_ytd"]["amortizacao_atletas"] = round(fin["dre_ytd"]["amortizacao_atletas"] + bv, 2)
        total_saved_sal_k += int(p["salary"])
        dest = p.get("pre_contract_club") or "Livre no mercado (Agente Livre)"
        # Se foi para clube rival simulado e tinha OVR alto, reforça levemente o rival!
        if p.get("pre_contract_club") and p["pre_contract_club"] in fb.get("clubs", {}):
            rc = fb["clubs"][p["pre_contract_club"]]
            if p["ovr"] > rc["overall"]:
                rc["overall"] = round(min(85.0, rc["overall"] + 0.4), 1)
        departed_log.insert(0, {
            "year": ended_year,
            "name": p["name"],
            "pos": p["pos"],
            "age": p["age"],
            "ovr": p["ovr"],
            "destination": dest,
            "lost_value": p["value"],
        })
        lines_txt.append(f"{p['name']} ({p['pos']}, {p['age']}a, OVR {p['ovr']} → {dest})")

    fb["free_agents_departed"] = departed_log[:30]
    coaches.refresh_coach_trusted_players(state)

    # Garante elenco mínimo de 19 atletas subindo jovens de Cotia caso muitas saídas ocorram de uma vez
    while len(fb["squad"]) < 19 and fb.get("cotia_academy"):
        best_y = max(fb["cotia_academy"], key=lambda x: x["readiness"])
        fb["cotia_academy"] = [x for x in fb["cotia_academy"] if x["id"] != best_y["id"]]
        fb["squad"].append({
            "id": best_y["id"], "name": best_y["name"], "pos": best_y["pos"], "age": best_y["age"],
            "ovr": max(59, best_y["ovr"]), "pot": best_y["pot"], "salary": 40,
            "contract_end": ended_year + 4, "value": 3.5,
            "acquisition_cost": 0.0, "book_value": 0.0, "monthly_amort": 0.0,
            "fitness": 95, "morale": 82, "injured": 0, "goals": 0, "assists": 0, "apps": 0, "cotia": True,
            "transfer_listed": False, "loan_listed": False, "separated": False, "unhappy_reason": None,
            "signed_date": state["date"], "apps_since_signed": 0,
            "rating_sum_season": 0.0, "rated_apps_season": 0,
            "pre_contract_club": None, "pre_contract_date": None,
        })

    summary = (
        f"ENCERRAMENTO DE VÍNCULOS ({ended_year}): {len(expired)} atleta(s) deixaram o clube ao fim do contrato — "
        f"{'; '.join(lines_txt[:5])}" + (f" (+{len(lines_txt) - 5})" if len(lines_txt) > 5 else "")
        + f" | Alívio salarial bruto: R$ {total_saved_sal_k}k/mês"
        + (f" | Baixa residual intangível: R$ {total_bv:.1f} mi." if total_bv > 0 else ".")
    )

    mid = int(state.get("next_msg_id", 1))
    state["next_msg_id"] = mid + 1
    state.setdefault("messages", []).insert(0, {
        "id": mid,
        "date": state["date"],
        "read": False,
        "status": "informativa",
        "reply_note": None,
        "sender_type": "diretoria",
        "sender_name": "Departamento Jurídico & Futebol",
        "sender_role": "Boletim de Encerramento Contratual (31/12)",
        "subject": f"Fim de Contrato: {len(expired)} jogador(es) deixaram o elenco em 31/12/{ended_year}",
        "body": summary,
        "deep_link": {"label": "Ver Elenco Atualizado →", "screen": "elenco", "sub": "profissional"},
        "choices": [],
    })
    state["messages"] = state["messages"][:40]
    return [summary]


# ---------------------------------------------------------------- Gestão Ativa de Elenco (Saídas, Rescisões e Disciplina v7/v8)
def _player_remaining_contract_cost(state: dict, p: dict) -> float:
    """Calcula custo restante do contrato em R$ milhões (salários + encargos até o fim do vínculo)."""
    rem_months = max(2, player_contract_months_left(state, p))
    monthly_m = (p["salary"] / 1000.0) * 1.276
    return round(min(48.0, max(0.8, monthly_m * rem_months)), 2)


def toggle_player_flag(state: dict, player_id: int, flag: str) -> tuple[bool, str]:
    """Alterna Lista de Transferências, Lista de Empréstimo ou Afastamento Disciplinar."""
    fb = state["football"]
    p = next((x for x in fb["squad"] if x["id"] == player_id), None)
    if not p:
        return False, "Atleta não encontrado no elenco."

    coach = coaches.ensure_coach_v8(state)
    is_trusted = p["id"] in set(coach.get("trusted_player_ids", []))

    if flag == "transfer_listed":
        if p.get("pre_contract_club"):
            return False, f"{p['name']} já assinou pré-contrato com {p['pre_contract_club']} e sairá gratuitamente em dezembro."
        p["transfer_listed"] = not bool(p.get("transfer_listed"))
        if p["transfer_listed"]:
            p["loan_listed"] = False
            p["morale"] = max(20, p["morale"] - 6)
            p["unhappy_reason"] = "Colocado na lista de transferências"
            extra = ""
            if is_trusted:
                coaches.adjust_coach_satisfaction(state, -6, f"Homem de confiança ({p['name']}) colocado à venda")
                extra = f" Atenção: {coach['name']} reprovou colocar seu titular de confiança à venda (-6 Satisfação)!"
            return True, f"{p['name']} adicionado à Lista de Transferências (-6 moral do atleta).{extra}"
        p["unhappy_reason"] = None
        return True, f"{p['name']} removido da Lista de Transferências."

    if flag == "loan_listed":
        if p.get("pre_contract_club"):
            return False, f"{p['name']} já possui saída gratuita acordada com {p['pre_contract_club']}."
        p["loan_listed"] = not bool(p.get("loan_listed"))
        if p["loan_listed"]:
            p["transfer_listed"] = False
            p["morale"] = max(25, p["morale"] - 3)
            return True, f"{p['name']} disponibilizado para Empréstimo (clubes interessados dividirão o salário)."
        return True, f"{p['name']} removido da Lista de Empréstimo."

    if flag == "separated":
        p["separated"] = not bool(p.get("separated"))
        if p["separated"]:
            was_trouble = p["morale"] < 50 or bool(p.get("unhappy_reason"))
            p["morale"] = max(12, p["morale"] - 14)
            p["value"] = max(0.5, round(p["value"] * 0.88, 1))
            c_txt = ""
            if is_trusted and not was_trouble:
                c_notes = coaches.register_trusted_player_departure(state, p, "afastamento")
                if c_notes:
                    c_txt = " " + c_notes[-1]
            if was_trouble:
                for other in fb["squad"]:
                    if other["id"] != p["id"] and not other.get("separated"):
                        other["morale"] = min(98, other["morale"] + 3)
                return True, (
                    f"Afastamento disciplinar: {p['name']} passou a treinar em separado. "
                    "O vestiário principal aliviou o atrito (+3 moral dos demais; valor de mercado -12%)."
                )
            if p["ovr"] >= 73:
                state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 3)
                for other in fb["squad"]:
                    if other["id"] != p["id"]:
                        other["morale"] = max(18, other["morale"] - 2)
                return True, (
                    f"{p['name']} (titular/referência) foi afastado para treinar em separado! "
                    f"A imprensa repercute mal o episódio (-3 Torcida, -2 Moral elenco, -12% valor).{c_txt}"
                )
            return True, f"{p['name']} afastado para treinar em separado.{c_txt}"
        p["morale"] = min(85, p["morale"] + 8)
        coaches.refresh_coach_trusted_players(state)
        return True, f"{p['name']} reintegrado ao elenco principal!"

    return False, "Flag disciplinar/mercado inválida."


def terminate_player_unilateral(state: dict, player_id: int) -> tuple[bool, str]:
    """Rescisão unilateral imediata mediante pagamento integral da multa/salários restantes."""
    fb = state["football"]
    fin = state["finance"]
    if len(fb["squad"]) <= 18:
        return False, "Elenco no limite mínimo de 18 atletas — não é possível rescindir sem reposição."
    p = next((x for x in fb["squad"] if x["id"] == player_id), None)
    if not p:
        return False, "Atleta não encontrado."

    multa = _player_remaining_contract_cost(state, p)
    if fin["cash"] < multa:
        return False, f"Caixa insuficiente para rescisão unilateral à vista (multa integral: R$ {multa:.1f} mi; tente Rescisão Amigável)."

    c_notes = coaches.register_trusted_player_departure(state, p, "rescisao")
    bv = round(float(p.get("book_value", 0.0)), 2)
    fin["cash"] = round(fin["cash"] - multa, 2)
    fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + multa, 2)
    fin["dre_ytd"]["operacao_futebol"] = round(fin["dre_ytd"]["operacao_futebol"] + multa, 2)
    if bv > 0:
        fin["dre_ytd"]["venda_atletas_custo_contabil"] = round(fin["dre_ytd"]["venda_atletas_custo_contabil"] + bv, 2)
        fin["dre_ytd"]["venda_atletas_lucro"] = round(fin["dre_ytd"]["venda_atletas_lucro"] - bv, 2)
    fin["ytd_exp"]["Operação do futebol"] = round(fin["ytd_exp"].get("Operação do futebol", 0.0) + multa, 2)

    fb["squad"] = [x for x in fb["squad"] if x["id"] != player_id]
    fb["incoming_offers"] = [o for o in fb.get("incoming_offers", []) if o["player_id"] != player_id]
    extra = f" | {c_notes[-1]}" if c_notes else ""
    return True, (
        f"Rescisão unilateral concluída com {p['name']}: paga multa integral de R$ {multa:.1f} mi "
        f"(economia mensal de R$ {p['salary']}k na folha" + (f" • baixa intangível R$ {bv:.1f} mi" if bv > 0 else "") + f").{extra}"
    )


def start_friendly_termination(state: dict, player_id: int) -> tuple[bool, str]:
    """Abre proposta de rescisão amigável (distrato com desconto + parcelamento)."""
    fb = state["football"]
    if len(fb["squad"]) <= 18:
        return False, "Elenco no limite mínimo de 18 atletas."
    p = next((x for x in fb["squad"] if x["id"] == player_id), None)
    if not p:
        return False, "Atleta não encontrado."

    full_cost = _player_remaining_contract_cost(state, p)
    jur = next((e for e in state["politics"]["executives"] if e["role"] == "juridico"), None)
    fut = next((e for e in state["politics"]["executives"] if e["role"] == "futebol"), None)
    neg_skill = ((jur["skill"] if jur else 58) + (fut["skill"] if fut else 58)) / 2.0

    willingness = 0.55
    if p.get("separated"):
        willingness += 0.25
    if p["morale"] < 55:
        willingness += 0.12
    if p["age"] >= 32:
        willingness += 0.08
    discount_pct = round(min(0.52, max(0.20, 0.24 + (neg_skill - 60) * 0.005 + (0.14 if p.get("separated") else 0.0))), 2)
    agreed_total = round(full_cost * (1.0 - discount_pct), 2)
    upfront = round(agreed_total * 0.30, 2)
    months = 10
    monthly = round((agreed_total - upfront) / months, 2)

    fb["friendly_termination"] = {
        "player_id": p["id"],
        "player_name": p["name"],
        "pos": p["pos"],
        "age": p["age"],
        "salary": p["salary"],
        "full_cost": full_cost,
        "discount_pct": int(round(discount_pct * 100)),
        "agreed_total": agreed_total,
        "upfront": upfront,
        "months": months,
        "monthly": monthly,
        "accept_prob": int(round(min(94, max(45, willingness * 100)))),
    }
    return True, f"Minuta de distrato amigável aberta para {p['name']}: R$ {agreed_total:.1f} mi ({int(discount_pct * 100)}% de desconto, entrada R$ {upfront:.1f} mi + {months}x R$ {monthly:.2f} mi)."


def confirm_friendly_termination(state: dict, confirm: bool) -> tuple[bool, str]:
    fb = state["football"]
    fin = state["finance"]
    ft = fb.get("friendly_termination")
    fb["friendly_termination"] = None
    if not ft or not confirm:
        return True, "Negociação de distrato encerrada."

    p = next((x for x in fb["squad"] if x["id"] == ft["player_id"]), None)
    if not p:
        return False, "Atleta não encontrado."
    if fin["cash"] < ft["upfront"]:
        return False, f"Caixa insuficiente para entrada do distrato (R$ {ft['upfront']:.1f} mi)."

    if random.uniform(0, 100) > ft["accept_prob"]:
        p["morale"] = max(15, p["morale"] - 5)
        return False, f"Staff de {p['name']} recusou os termos do distrato amigável e exigiu pagamento integral."

    c_notes = coaches.register_trusted_player_departure(state, p, "rescisao")
    bv = round(float(p.get("book_value", 0.0)), 2)
    fin["cash"] = round(fin["cash"] - ft["upfront"], 2)
    fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + ft["upfront"], 2)
    fin["dre_ytd"]["operacao_futebol"] = round(fin["dre_ytd"]["operacao_futebol"] + ft["agreed_total"], 2)
    if bv > 0:
        fin["dre_ytd"]["venda_atletas_custo_contabil"] = round(fin["dre_ytd"]["venda_atletas_custo_contabil"] + bv, 2)
        fin["dre_ytd"]["venda_atletas_lucro"] = round(fin["dre_ytd"]["venda_atletas_lucro"] - bv, 2)
    pid = fin.get("next_payable_id", 1)
    fin["next_payable_id"] = pid + 1
    fin["payables"].append({
        "id": pid,
        "desc": f"Distrato amigável — {p['name']}",
        "kind": "comissao",
        "monthly": ft["monthly"],
        "months": ft["months"],
    })
    fb["squad"] = [x for x in fb["squad"] if x["id"] != p["id"]]
    fb["incoming_offers"] = [o for o in fb.get("incoming_offers", []) if o["player_id"] != p["id"]]
    extra = f" | {c_notes[-1]}" if c_notes else ""
    return True, (
        f"Rescisão amigável assinada com {p['name']}! Desconto de {ft['discount_pct']}%: "
        f"R$ {ft['upfront']:.1f} mi à vista + {ft['months']}x R$ {ft['monthly']:.2f} mi (economia de R$ {p['salary']}k/mês na folha).{extra}"
    )


# ---------------------------------------------------------------- Ficha Detalhada de Qualquer Clube (Hiperconectividade FM)
def get_club_profile(state: dict, club_name: str) -> dict:
    """Monta dossiê completo de qualquer clube (SPFC ou adversário de Séries A/B/C/D/Paulistão/Continental)."""
    fb = state["football"]
    comps = fb["competitions"]

    def find_table_standing(tbl_dict: dict) -> dict | None:
        if not tbl_dict or club_name not in tbl_dict:
            return None
        ordered = sort_table(tbl_dict)
        for idx, row in enumerate(ordered, start=1):
            if row["team"] == club_name:
                return {"pos": idx, "total": len(ordered), **row}
        return None

    standings = []
    division = "Internacional / Regional"
    for comp_key, label in (("brasileirao", "Brasileirão Série A"), ("serie_b", "Brasileirão Série B"), ("serie_c", "Brasileirão Série C")):
        st = find_table_standing((comps.get(comp_key) or {}).get("table", {}))
        if st:
            division = label
            standings.append({"comp": comp_key, "label": label, **st})
    sd = comps.get("serie_d") or {}
    for gname, gtbl in sd.get("groups", {}).items():
        st = find_table_standing(gtbl)
        if st:
            division = f"Brasileirão Série D ({gname})"
            standings.append({"comp": "serie_d", "label": f"Série D — {gname}", **st})
    pau_st = find_table_standing((comps.get("paulistao") or {}).get("table", {}))
    if pau_st:
        standings.append({"comp": "paulistao", "label": "Paulistão", **pau_st})

    if club_name == "São Paulo":
        top_sq = sorted(fb["squad"], key=lambda x: x["ovr"], reverse=True)
        avg_ovr = round(sum(p["ovr"] for p in top_sq[:11]) / max(1, min(11, len(top_sq))), 1)
        ilc = finance.compute_ilc(state["finance"])
        return {
            "name": "São Paulo",
            "is_spfc": True,
            "division": division,
            "overall": avg_ovr,
            "coach_name": fb["coach"]["name"],
            "coach_tatica": fb["coach"]["tatica"],
            "style_label": TACTICS_STYLE.get(fb["coach"]["preferred_style"], TACTICS_STYLE["equilibrado"])["label"],
            "financial_health": int(min(98, max(20, round(ilc["ilc"] * 90)))),
            "salary_delay_months": state["finance"]["salary_delay_months"],
            "fitness": round(sum(p["fitness"] for p in top_sq[:11]) / max(1, min(11, len(top_sq))), 1),
            "morale": round(sum(p["morale"] for p in top_sq[:11]) / max(1, min(11, len(top_sq))), 1),
            "standings": standings,
            "recent_results": [
                {"date": h["date"], "opp": h["opp"], "score": h["score"], "res": h["res"], "match_id": h.get("match_id")}
                for h in fb.get("history", [])[:6]
            ],
            "key_players": [
                {"name": p["name"], "pos": p["pos"], "ovr": p["ovr"], "age": p["age"]}
                for p in top_sq[:5]
            ],
        }

    club = get_opponent_club(state, club_name)
    return {
        "name": club["name"],
        "is_spfc": False,
        "division": division,
        "overall": round(float(club["overall"]), 1),
        "coach_name": club["coach_name"],
        "coach_tatica": club["coach_tatica"],
        "style_label": TACTICS_STYLE.get(club["style"], TACTICS_STYLE["equilibrado"])["label"],
        "financial_health": club["financial_health"],
        "salary_delay_months": club["salary_delay_months"],
        "fitness": round(float(club["fitness"]), 1),
        "morale": round(float(club["morale"]), 1),
        "standings": standings,
        "recent_results": club.get("recent_results", [])[:6],
        "key_players": club.get("key_players", []),
    }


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
    youth_directive: str = "autonomia",
    is_minor_match: bool = False,
) -> tuple[list[dict], list[dict]]:
    slots = data.FORMATIONS.get(formation, data.FORMATIONS["4-3-3"])
    available = [p for p in squad if p["injured"] == 0 and not p.get("separated")]
    non_sep = [p for p in squad if not p.get("separated")] or squad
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
        youth_adj = 0.0
        if p.get("cotia") and p["age"] <= 21:
            if youth_directive == "usar_mais":
                youth_adj = 4.2 if is_minor_match else 2.2
            elif youth_directive == "reduzir_exposicao":
                youth_adj = -3.8 if not is_minor_match else -1.5
        val = (p["ovr"] + pos_pen) * (1.0 - rot_weight + rot_weight * fit) + (p["morale"] - 60) * 0.06 - rest_pen + youth_adj
        return val, suit

    for idx, slot in enumerate(slots):
        cands = [p for p in available if p["id"] not in used] or [p for p in non_sep if p["id"] not in used]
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
    y_dir = fb.get("youth_directive", "autonomia")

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
        base_lineup, _ = coach_pick_lineup(fb["squad"], formation, coach, rotate_ids=last_ids, rotation_bias=rotation_bias, youth_directive=y_dir, is_minor_match=is_minor)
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
            _, cur_slots = coach_pick_lineup(fb["squad"], formation, coach, rotate_ids=last_ids, rotation_bias=rotation_bias, youth_directive=y_dir, is_minor_match=is_minor)
            cur_suit = sum(s["suitability"] for s in cur_slots) / max(1, len(cur_slots))
            for alt_f in coach.get("secondary_formations", []):
                _, alt_slots = coach_pick_lineup(fb["squad"], alt_f, coach, rotate_ids=last_ids, rotation_bias=rotation_bias, youth_directive=y_dir, is_minor_match=is_minor)
                alt_suit = sum(s["suitability"] for s in alt_slots) / max(1, len(alt_slots))
                if alt_suit > cur_suit + 4.5:
                    formation = alt_f
                    note += f" Mudou para {alt_f} pela melhor adequação das peças disponíveis."
                    adapted = True
                    break
    else:
        opp_style = "equilibrado"

    lineup, slot_details = coach_pick_lineup(fb["squad"], formation, coach, rotate_ids=last_ids, rotation_bias=rotation_bias, youth_directive=y_dir, is_minor_match=is_minor)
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
    """Modelo Probabilístico Log-Linear v7 (α=0,030 + Dixon-Coles 9x9 + CT Barra Funda + Pré-temporada + Fadiga)."""
    fb = state["football"]
    coach = fb["coach"]
    eff = finance.budget_area_effects(state)
    infra_eff = infrastructure.compute_infrastructure_effects(state)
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

    style_info = TACTICS_STYLE[plan["style"]]
    matchup = STYLE_MATCHUP.get((plan["style"], plan["opp_style"]), 0.0)
    routine_bonus = 2.0 if (plan["adapted"] or coach["adaptability"] < 42) else 0.0
    coach_sat = int(coach.get("satisfaction", coach.get("confidence", 72)))
    coach_conf_shift = (coach_sat - 70) * 0.10
    if coach_sat < 35:
        coach_conf_shift += (coach_sat - 65) * 0.12  # tensão visível com a diretoria corrói a sintonia tática
    interim_pen = -3.5 if coach.get("is_interim") else 0.0
    exec_fut = next((e for e in state["politics"]["executives"] if e["role"] == "futebol"), None)
    exec_skill = exec_fut["skill"] if exec_fut else 52
    t_sp = _clamp(
        0.68 * coach["tatica"] + 0.18 * coach["motivacao"] + 0.14 * exec_skill
        + matchup * 3.0 + routine_bonus + coach_conf_shift + interim_pen + infra_eff["ct_tactical_bonus"],
        0.0, 100.0,
    )

    p_sp = _clamp(avg_suit, 0.0, 100.0)

    streak_idx = _clamp(50.0 + fb["streak"] * 8.0, 0.0, 100.0)
    dm_idx = _clamp(50.0 + eff["oper_field_mod"] * 8.0, 0.0, 100.0)
    ilc_stress = -4.0 if finance.compute_ilc(state["finance"])["crisis"] else 0.0
    f_sp = _clamp(0.50 * avg_fit + 0.35 * avg_mor + 0.10 * streak_idx + 0.05 * dm_idx + ilc_stress, 0.0, 100.0)

    d_sp = salary_delay_index(state["finance"]["salary_delay_months"], eff["payroll_shortfall_pct"])
    sp_m = compute_effective_strength(base_ovr, t_sp, p_sp, f_sp, d_sp)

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
    torc_home_mod, torc_home_desc = torcida.compute_home_factor_mod(state)
    if home:
        base_h = 1.2 if alt_stadium else 3.0
        home_adv_sp = round(_clamp(base_h + torc_home_mod, -2.5, 4.8), 2)
    else:
        home_adv_sp = -3.0

    loc_txt = (
        "Arena Alternativa (Show no MorumBIS)"
        if alt_stadium
        else (f"MorumBIS • {torc_home_desc}" if home else f"Visitante em {fixture['opp']}")
    )
    factors = [
        {"label": "Qualidade Técnica", "value": round(sp_m["O"], 2), "detail": "Nível técnico do 11 titular"},
        {"label": "Treinador e Encaixe Tático", "value": sp_m["mod_t"], "detail": f"{plan['style_label']} vs {plan['opp_style_label']}" + (" • Interino no comando" if coach.get("is_interim") else "")},
        {"label": "Entendimento Tático", "value": sp_m["mod_p"], "detail": "Adaptação dos atletas às funções em campo"},
        {"label": "Físico", "value": sp_m["mod_f"], "detail": f"Condição física {avg_fit:.0f}% • Moral {avg_mor:.0f}%"},
        {"label": "Questões Financeiras", "value": round(-sp_m["pi_fin"], 2), "detail": "Impacto de atrasos salariais e bloqueios no vestiário"},
    ]
    if pre_pen < 0.0:
        factors.append({
            "label": "Ritmo de Pré-Temporada",
            "value": pre_pen,
            "detail": f"Jogo {int(fb.get('season_matches_played', 0)) + 1}/6 — ritmo físico ainda em evolução",
        })
    if plan["days_since_match"] <= 3 and fb.get("last_lineup_ids"):
        factors.append({
            "label": "Desgaste de Sequência",
            "value": seq_pen,
            "detail": f"Intervalo de {plan['days_since_match']}d • {plan['repeated_starters']}/11 titulares repetidos",
        })
    factors.append({"label": "Fator Casa", "value": home_adv_sp, "detail": loc_txt})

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
            lambda_sp, lambda_opp, delta_s = compute_match_lambdas(sp_m["s_eff"], opp_m["s_eff"], home_adv=home_adv_sp)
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

    # Intervalos com margem de erro para o modal "Probabilidades do Próximo Jogo"
    k_scout = scout_system.effective_k_scout(state) if hasattr(scout_system, "effective_k_scout") else 70.0
    err_half = int(max(1, min(3, round(4.0 - (k_scout - 55.0) * 0.055))))
    sp_center = int(round(sp_m["s_eff"]))
    sp_range = [max(40, sp_center - err_half), min(99, sp_center + err_half)]
    opp_center = int(round(opp_m["s_eff"])) if opp_m else 70
    opp_range = [max(40, opp_center - err_half), min(99, opp_center + err_half)]

    def _band(val: float, good: float, ok: float) -> str:
        return "Favorável" if val >= good else ("Neutro" if val >= ok else "Desfavorável")

    pre_game_intervals = {
        "spfc_range": sp_range,
        "opp_range": opp_range,
        "margin_error": err_half,
        "analysis_quality": "Alta" if err_half == 1 else ("Moderada" if err_half == 2 else "Básica"),
        "win_band": [max(3, probs["win"] - err_half * 2), min(95, probs["win"] + err_half * 2)] if probs else [30, 40],
        "draw_band": [max(5, probs["draw"] - err_half), min(60, probs["draw"] + err_half)] if probs else [25, 32],
        "loss_band": [max(3, probs["loss"] - err_half * 2), min(95, probs["loss"] + err_half * 2)] if probs else [28, 38],
        "items": [
            {"label": "Qualidade Técnica", "range": f"{max(40, int(round(sp_m['O'])) - err_half)}–{min(99, int(round(sp_m['O'])) + err_half)}", "status": _band(sp_m["O"], 74, 68)},
            {"label": "Treinador e Encaixe Tático", "range": f"{max(30, int(round(t_sp)) - err_half - 1)}–{min(99, int(round(t_sp)) + err_half + 1)}", "status": _band(sp_m["mod_t"], 0.6, -0.5)},
            {"label": "Entendimento Tático", "range": f"{max(30, int(round(p_sp)) - err_half - 1)}–{min(99, int(round(p_sp)) + err_half + 1)}", "status": _band(sp_m["mod_p"], 0.4, -0.4)},
            {"label": "Físico", "range": f"{max(30, int(round(f_sp)) - err_half - 1)}–{min(99, int(round(f_sp)) + err_half + 1)}", "status": _band(sp_m["mod_f"], 0.4, -0.4)},
            {"label": "Questões Financeiras", "range": "Regular" if sp_m["pi_fin"] <= 0.1 else f"Impacto -{sp_m['pi_fin']:.1f}", "status": "Favorável" if sp_m["pi_fin"] <= 0.1 else "Desfavorável"},
            {"label": "Fator Casa", "range": f"{home_adv_sp:+.1f} ({'Positivo' if home_adv_sp > 0 else 'Negativo'})", "status": "Favorável" if home_adv_sp > 0.5 else ("Neutro" if home_adv_sp >= -0.5 else "Desfavorável")},
        ],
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
        "factors": factors, "pre_game_intervals": pre_game_intervals,
        "lambda_sp": lambda_sp, "lambda_opp": lambda_opp, "probs": probs,
        "stamina_cost": style_info["stamina"],
    }


# ---------------------------------------------------------------- Consulta unificada de calendário e próximos jogos
def get_all_season_fixtures(state: dict) -> list[dict]:
    """Retorna todos os jogos agendados/disputados do São Paulo na temporada atual, ordenados por data."""
    comps = state["football"]["competitions"]
    items = []

    # Paulistão Fase 1 (8 rodadas — 4 potes)
    p = comps["paulistao"]
    pau_tot = int(p.get("total_rounds", len(p["schedule"])))
    for fx in p["schedule"]:
        items.append({
            "date": fx["date"], "comp": "paulistao", "tag": "PAU",
            "comp_name": f"Paulistão — R{fx['round']}/{pau_tot}", "opp": fx["opp"],
            "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            "played": fx["played"], "score": fx.get("score"), "round": fx["round"],
            "match_id": fx.get("match_id"),
        })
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
                "ko_stage": st_name, "ko_idx": idx, "match_id": sp_m.get("match_id"),
            })

    # Brasileirão 38 rodadas
    br = comps["brasileirao"]
    for fx in br["schedule"]:
        items.append({
            "date": fx["date"], "comp": "brasileirao", "tag": "BRA",
            "comp_name": f"Brasileirão — R{fx['round']}/38", "opp": fx["opp"],
            "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            "played": fx["played"], "score": fx.get("score"), "round": fx["round"],
            "match_id": fx.get("match_id"),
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
                "knockout": True, "played": True, "score": sp_m.get("score"),
                "stage_idx": idx, "match_id": sp_m.get("match_id"),
            })
        elif idx == cdb["stage_idx"] and cdb["spfc_alive"]:
            sp_pair = next(((h, a) for h, a in cdb["current_pairs"] if "São Paulo" in (h, a)), None)
            if sp_pair:
                opp = sp_pair[1] if sp_pair[0] == "São Paulo" else sp_pair[0]
                items.append({
                    "date": cdb["dates"][idx], "comp": "copa_brasil", "tag": "CDB",
                    "comp_name": f"Copa do Brasil — {st_name}", "opp": opp,
                    "opp_str": _team_strength(opp), "home": sp_pair[0] == "São Paulo",
                    "knockout": True, "played": False, "score": None, "stage_idx": idx, "match_id": None,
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
            "match_id": fx.get("match_id"),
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
                "knockout": True, "played": True, "score": sp_m.get("score"),
                "stage_idx": idx, "match_id": sp_m.get("match_id"),
            })
        elif idx == cont["ko_stage_idx"] and cont["spfc_alive"] and cont["current_pairs"]:
            sp_pair = next(((h, a) for h, a in cont["current_pairs"] if "São Paulo" in (h, a)), None)
            if sp_pair:
                opp = sp_pair[1] if sp_pair[0] == "São Paulo" else sp_pair[0]
                items.append({
                    "date": cont["ko_dates"][idx], "comp": "continental_ko", "tag": ctag,
                    "comp_name": f"{cont['name']} — {st_name}", "opp": opp,
                    "opp_str": _team_strength(opp), "home": sp_pair[0] == "São Paulo",
                    "knockout": True, "played": False, "score": None, "stage_idx": idx, "match_id": None,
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
            "date": fx["date"], "kind": "match", "tag": fx["tag"], "comp": fx["comp"],
            "title": short_title,
            "full_title": f"{home_team} × {away_team}",
            "home_team": home_team,
            "away_team": away_team,
            "subtitle": fx["comp_name"], "played": fx["played"],
            "score": fx["score"], "home": fx["home"], "match_id": fx.get("match_id"),
        })
    cal.append({"date": f"{year}-03-15", "kind": "rito", "tag": "CD", "title": "Votação das Contas (Art. 62 'd')", "subtitle": "Conselho Deliberativo"})
    for m in (2, 4, 6, 8, 10, 12):
        cal.append({"date": f"{year}-{m:02d}-20", "kind": "cd", "tag": "CD", "title": "Reunião Bimestral do CD", "subtitle": "Art. 62 'c'"})
    cal.append({"date": f"{year}-11-01", "kind": "orcamento", "tag": "ORÇ", "title": "Abertura Janela Orçamentária", "subtitle": "Arts. 129–131"})
    cal.append({"date": f"{year}-12-15", "kind": "orcamento", "tag": "ORÇ", "title": "Prazo Final Orçamento no CD", "subtitle": "Art. 131"})
    cal.sort(key=lambda x: x["date"])
    return cal


# ---------------------------------------------------------------- Simulação de partida do dia + jogos paralelos
def _award_prize(state: dict, amount: float, label: str, is_tv_perf: bool = False, bicho_pct: float = 0.25) -> str:
    """Premiação BRUTA na receita; bicho obrigatório (25%–40%) como despesa direta do futebol (v8.0)."""
    fin = state["finance"]
    pz = competition_prizes.compute_prize_with_bicho(amount, bicho_pct)
    gross, bicho, net = pz["gross"], pz["bicho"], pz["net"]
    fin["cash"] = round(fin["cash"] + net, 2)
    fin["cf_ytd"]["entradas_premiacoes"] = round(fin["cf_ytd"]["entradas_premiacoes"] + gross, 2)
    fin["cf_ytd"]["saidas_folha_encargos"] = round(fin["cf_ytd"]["saidas_folha_encargos"] + bicho, 2)
    fin["dre_ytd"]["bichos_premiacoes"] = round(fin["dre_ytd"]["bichos_premiacoes"] + bicho, 2)
    fin["ytd_exp"]["Folha do futebol"] = round(fin["ytd_exp"].get("Folha do futebol", 0.0) + bicho, 2)
    if is_tv_perf:
        fin["dre_ytd"]["tv_performance"] = round(fin["dre_ytd"]["tv_performance"] + gross, 2)
        fin["ytd_rev"]["Direitos de TV"] = round(fin["ytd_rev"].get("Direitos de TV", 0.0) + gross, 2)
        head = "Cota de Performance TV (Dez)"
    else:
        fin["dre_ytd"]["premiacoes"] = round(fin["dre_ytd"]["premiacoes"] + gross, 2)
        fin["ytd_rev"]["Premiações"] = round(fin["ytd_rev"].get("Premiações", 0.0) + gross, 2)
        head = "Premiação"
    return (
        f"{head} ({label}): Bruta R$ {gross:.1f} mi (Bicho {pz['bicho_pct']:.0f}%: -R$ {bicho:.1f} mi "
        f"→ Líq. +R$ {net:.1f} mi)."
    )


def _award_table_prize(state: dict, table: dict, key: str) -> str:
    row = table[key]
    return _award_prize(state, row["gross"], row["label"], bicho_pct=row["bicho_pct"])


def _handle_title_financials(state: dict, title_name: str) -> str:
    """Bônus de patrocínio por título (o bicho de campeão já está embutido na tabela de premiação)."""
    from . import commercial as _com
    bonus = _com.trigger_title_bonus(state, title_name)
    fin = state["finance"]
    fin["socio_torcedor"]["membros"] = min(160000, fin["socio_torcedor"]["membros"] + 5500)
    return f" Bônus de patrocínio por título: +R$ {bonus:.1f} mi."


def _check_target_miss(state: dict, comp_label: str, hole_mi: float, churn: int, achieved: bool) -> None:
    if not achieved:
        _handle_early_elimination(state, comp_label, hole_mi, churn)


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
    """Executa simulação v7 (Dixon-Coles 9x9, α=0,030), arbitragem com nota/erros, DM transparente,
       estatísticas completas FM (posse, chutes, no alvo, xG, desarmes, escanteios, cartões, notas individuais)
       e salva relatório completo clicável por match_id.
    """
    fb = state["football"]
    eff = finance.budget_area_effects(state)
    med_mods = compute_medical_modifiers(state)
    infra_eff = infrastructure.compute_infrastructure_effects(state)
    model = compute_match_model(state, fixture)
    lineup, plan = model["lineup"], model["plan"]

    opp_name = fixture["opp"]
    home = fixture["home"]
    is_derby = opp_name in data.RIVAIS

    sp_goals, opp_goals = sample_dixon_coles_score(model["lambda_sp"], model["lambda_opp"])

    # Arbitragem da partida (nota 0–10 + eventual erro capital que pode impactar placar/cartão)
    ref_eval = refereeing.evaluate_match_refereeing(state, fixture, sp_goals, opp_goals, is_derby)
    sp_goals = max(0, sp_goals + int(ref_eval.get("goal_delta_sp", 0)))
    opp_goals = max(0, opp_goals + int(ref_eval.get("goal_delta_opp", 0)))

    posse_sp = int(max(32, min(69, 50 + (model["mid"] - fixture["opp_str"]) * 0.85
                               + (5 if plan["style"] == "posse" else -4 if plan["style"] == "contra_ataque" else 0)
                               + random.randint(-4, 4))))
    posse_opp = 100 - posse_sp

    sp_shots = max(sp_goals + 2, int(model["lambda_sp"] * 7.2 + random.randint(0, 5)))
    opp_shots = max(opp_goals + 2, int(model["lambda_opp"] * 7.2 + random.randint(0, 5)))
    sp_sot = max(sp_goals, min(sp_shots, int(round(sp_shots * random.uniform(0.32, 0.52)))))
    opp_sot = max(opp_goals, min(opp_shots, int(round(opp_shots * random.uniform(0.30, 0.50)))))
    sp_xg = round(max(0.15, model["lambda_sp"] * random.uniform(0.76, 1.26) + sp_goals * 0.14), 2)
    opp_xg = round(max(0.12, model["lambda_opp"] * random.uniform(0.76, 1.26) + opp_goals * 0.14), 2)
    sp_tackles = random.randint(12, 24)
    opp_tackles = random.randint(12, 24)
    sp_corners = max(1, int(round(sp_shots * 0.36 + random.randint(-1, 2))))
    opp_corners = max(1, int(round(opp_shots * 0.36 + random.randint(-1, 2))))

    card_mult = float(next((r.get("card_tendency", 1.0) for r in fb.get("refereeing", {}).get("referees", []) if r["id"] == ref_eval["referee_id"]), 1.0))
    sp_yellow = max(0, int(round(random.randint(1, 3) * card_mult)))
    opp_yellow = max(0, int(round(random.randint(1, 4) * card_mult)))
    sp_red = int(ref_eval.get("extra_red_sp", 0)) + (1 if random.random() < (0.05 * card_mult) else 0)
    opp_red = 1 if random.random() < (0.06 * card_mult) else 0

    fb["yellow_cards"] = fb.get("yellow_cards", 0) + sp_yellow
    fb["red_cards"] = fb.get("red_cards", 0) + sp_red

    events = []
    attackers = [p for p in lineup if p["pos"] in ("ATA", "MEI")] or lineup
    midfielders = [p for p in lineup if p["pos"] in ("MEI", "VOL", "LD", "LE")] or lineup

    def pick_scorer():
        weights = [max(1, (p["ovr"] - 55) * (3.2 if p["pos"] == "ATA" else 1.6 if p["pos"] == "MEI" else 0.45)) for p in lineup]
        return random.choices(lineup, weights=weights, k=1)[0]

    def pick_assister(sid):
        pool = [p for p in midfielders + attackers if p["id"] != sid] or lineup
        return random.choice(pool)

    player_match_goals = {}
    player_match_assists = {}
    player_match_cards = {}

    for _ in range(sp_goals):
        sc = pick_scorer()
        asst = pick_assister(sc["id"])
        sc["goals"] += 1; asst["assists"] += 1
        player_match_goals[sc["id"]] = player_match_goals.get(sc["id"], 0) + 1
        player_match_assists[asst["id"]] = player_match_assists.get(asst["id"], 0) + 1
        events.append({"min": random.randint(3, 89), "team": "SPFC", "type": "gol",
                       "text": f"GOL DO SÃO PAULO! {sc['name']} finaliza com passe de {asst['name']}."})
    for _ in range(opp_goals):
        events.append({"min": random.randint(3, 89), "team": "OPP", "type": "gol", "text": f"Gol do {opp_name}."})
    for _ in range(random.randint(2, 3)):
        p = random.choice(lineup)
        events.append({"min": random.randint(5, 88), "team": "SPFC", "type": "chance",
                       "text": f"Boa chegada tricolor: {p['name']} leva perigo à área adversária."})

    # Cartões na linha do tempo
    for _ in range(min(sp_yellow, len(lineup))):
        cp = random.choice(lineup)
        player_match_cards[cp["id"]] = "A"
        events.append({"min": random.randint(12, 87), "team": "SPFC", "type": "cartao",
                       "text": f"Cartão amarelo para {cp['name']} (São Paulo)."})
    if sp_red > 0 and lineup:
        rp = random.choice(lineup)
        player_match_cards[rp["id"]] = "V"
        events.append({"min": random.randint(38, 86), "team": "SPFC", "type": "expulsao",
                       "text": f"EXPULSÃO! {rp['name']} recebe cartão vermelho."})
    if ref_eval.get("timeline_event"):
        events.append(ref_eval["timeline_event"])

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

    # Físico, estado do gramado, DM transparente e registro detalhado de lesões
    med = fb.setdefault("medical", create_initial_medical())
    med["matches_this_month"] = int(med.get("matches_this_month", 0)) + 1
    pitch_cond = int(fb.get("pitch_condition", 88))
    pitch_inj_mult = 1.0 + (max(0, 72 - pitch_cond) * 0.016 / infra_eff["pitch_resilience"] if home else 0.0)
    injuries = []
    for p in fb["squad"]:
        if p["injured"] > 0:
            p["injured"] -= 1
    lineup_ids = {x["id"] for x in lineup}
    for p in lineup:
        p["apps"] += 1
        drop = int(round(random.randint(6, 11) * model["stamina_cost"]))
        p["fitness"] = max(38, p["fitness"] - drop)
        inj_prob = (0.021 if p["fitness"] < 62 else 0.0075) * med_mods["effective_injury_mult"] * pitch_inj_mult
        if random.random() < inj_prob:
            inj_type = random.choices(["Muscular (Posterior)", "Muscular (Adutor)", "Entorse Tornozelo", "Trauma/Contusão"], weights=[40, 28, 18, 14], k=1)[0]
            base_games = random.randint(2, 6) if "Muscular" in inj_type else random.randint(1, 5)
            adj_games = max(1, int(round(base_games * med_mods["recovery_days_mult"])))
            severity = "Leve" if adj_games <= 2 else ("Moderada" if adj_games <= 4 else "Grave")
            p["injured"] = adj_games
            injuries.append(f"{p['name']} — {inj_type} ({adj_games}J)")
            med.setdefault("monthly_injuries", []).append({
                "date": state["date"], "player_name": p["name"], "pos": p["pos"],
                "injury_type": inj_type, "severity": severity, "games_out": adj_games,
                "return_est": f"~{adj_games * 4} dias ({adj_games} jogos)",
            })
            events.append({"min": random.randint(20, 84), "team": "SPFC", "type": "lesao",
                           "text": f"DM: {p['name']} deixa o campo sentindo {inj_type} ({severity}, {adj_games}J)."})
    for p in fb["squad"]:
        if p["id"] not in lineup_ids and p["injured"] == 0 and not p.get("separated"):
            p["fitness"] = min(100, p["fitness"] + max(8, 15 + med_mods["total_recovery_bonus"]))

    events.sort(key=lambda e: e["min"])

    won = sp_goals > opp_goals or (penalties is not None and penalties[0] > penalties[1])
    lost = sp_goals < opp_goals or (penalties is not None and penalties[0] < penalties[1])
    draw = not won and not lost

    # Notas individuais resumidas dos 11 titulares do SPFC (5.0 a 9.5) + MVP
    player_ratings = []
    for p in lineup:
        g_p = player_match_goals.get(p["id"], 0)
        a_p = player_match_assists.get(p["id"], 0)
        card_p = player_match_cards.get(p["id"])
        base_r = 6.7 if won else (6.3 if draw else 5.8)
        base_r += (p["ovr"] - 70) * 0.03 + g_p * 1.15 + a_p * 0.65
        if p["pos"] in ("GOL", "ZAG", "LD", "LE") and opp_goals == 0:
            base_r += 0.55
        elif p["pos"] in ("GOL", "ZAG") and opp_goals >= 2:
            base_r -= 0.45
        if card_p == "A":
            base_r -= 0.25
        elif card_p == "V":
            base_r -= 1.25
        rating = round(_clamp(base_r + random.uniform(-0.45, 0.45), 4.8, 9.6), 1)
        player_ratings.append({
            "id": p["id"], "name": p["name"], "pos": p["pos"], "rating": rating,
            "goals": g_p, "assists": a_p, "card": card_p, "mvp": False,
        })
    if player_ratings:
        best_pr = max(player_ratings, key=lambda x: x["rating"])
        best_pr["mvp"] = True

    for p in fb["squad"]:
        if not p.get("separated"):
            p["morale"] = max(15, min(98, p["morale"] + (4 if won else (-4 if lost else 0))))
    fb["streak"] = max(1, fb["streak"] + 1) if won else (min(-1, fb["streak"] - 1) if lost else 0)
    fb["consecutive_losses"] = int(fb.get("consecutive_losses", 0)) + 1 if lost else 0
    fb["season_matches_played"] = int(fb.get("season_matches_played", 0)) + 1
    fb["last_match_date"] = state["date"]
    fb["last_lineup_ids"] = [p["id"] for p in lineup]
    _update_opponent_after_match(
        state, opp_name, opp_goals, sp_goals,
        rotated=bool((model.get("opp_metrics") or {}).get("rotated")),
        opp_name="São Paulo",
    )

    attendance, ticket_rev, gross_rev, match_cost, alt_used = 0, 0.0, 0.0, 0.0, False
    if home:
        fin = state["finance"]
        torc_obj = torcida.ensure_torcida_v82(state)
        t_pol = torcida.TICKET_POLICIES.get(torc_obj.get("ticket_policy", "padrao"), torcida.TICKET_POLICIES["padrao"])
        torcida_val = state["metrics"]["torcida"]
        max_cap = infra_eff["morumbis_capacity"]
        alt_used = state.get("commercial", {}).get("next_home_alt_stadium", 0) > 0
        if alt_used:
            state["commercial"]["next_home_alt_stadium"] -= 1
        base_att = 26000 + int(torcida_val * 360) + (12500 if is_derby else 0) + (9500 if fixture.get("knockout") else 0)
        if max_cap > 67000:
            base_att = int(base_att * (max_cap / 66795.0))
        if alt_used:
            base_att = int(base_att * 0.54)
        base_att = int(base_att * t_pol["att_mult"])
        attendance = max(12000, min(max_cap, int(base_att * (0.9 + 0.1 * eff["event_rev_mult"])) + random.randint(-3500, 3500)))
        fb.setdefault("home_attendances", []).append(attendance)
        avg_ticket = 88.0 * infra_eff["ticket_price_mult"] * t_pol["price_mult"]
        gross_rev = round((attendance * avg_ticket) / 1_000_000.0, 2)
        margin = random.uniform(0.56, 0.64) - (0.08 if alt_used else 0.0)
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

    # v8.0 — logística de viagem/fretamento (custo estrutural por jogo)
    comp_key_now = str(fixture.get("comp", ""))
    if home:
        travel_cost = 0.22
    elif comp_key_now.startswith("continental"):
        travel_cost = 1.35
    elif comp_key_now.startswith("paulistao"):
        travel_cost = 0.38
    else:
        travel_cost = 0.72
    fin_t = state["finance"]
    fin_t["cash"] = round(fin_t["cash"] - travel_cost, 2)
    fin_t["dre_ytd"]["operacao_futebol"] = round(fin_t["dre_ytd"]["operacao_futebol"] + travel_cost, 2)
    fin_t["cf_ytd"]["saidas_operacional"] = round(fin_t["cf_ytd"]["saidas_operacional"] + travel_cost, 2)
    fin_t["ytd_exp"]["Operação do futebol"] = round(fin_t["ytd_exp"].get("Operação do futebol", 0.0) + travel_cost, 2)

    # v8.0 — tenure / desempenho (trava anti-flipping + valorização por performance)
    rating_by_id = {r["id"]: r["rating"] for r in player_ratings}
    for p in lineup:
        p["apps_since_signed"] = int(p.get("apps_since_signed", 0)) + 1
        p["rating_sum_season"] = round(float(p.get("rating_sum_season", 0.0)) + rating_by_id.get(p["id"], 6.0), 2)
        p["rated_apps_season"] = int(p.get("rated_apps_season", 0)) + 1

    # v8.0 — feedback leve de satisfação do treinador
    streak_now = fb["streak"]
    if (won and streak_now >= 3 and streak_now % 3 == 0) or (won and is_derby):
        coaches.adjust_coach_satisfaction(state, 1, "Boa sequência / vitória em clássico", send_inbox_on_alert=False)
    elif lost and fb.get("consecutive_losses", 0) >= 3 and fb["consecutive_losses"] % 3 == 0:
        coaches.adjust_coach_satisfaction(state, -1, "Sequência de derrotas e cobrança da torcida", send_inbox_on_alert=False)

    # v8.2 — Torcida (últimos 5 jogos, perfis e cobranças de liderança)
    torcida.update_torcida_after_match(state, "V" if won else ("E" if draw else "D"), is_derby, home)
    if lost and is_derby:
        torcida.maybe_trigger_fan_leader_demand(state, "derby_loss")
    elif lost and fb.get("consecutive_losses", 0) >= 3:
        torcida.maybe_trigger_fan_leader_demand(state, "streak_loss")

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

    stats = {
        "posse_home": posse_sp if home else posse_opp,
        "posse_away": posse_opp if home else posse_sp,
        "shots_home": sp_shots if home else opp_shots,
        "shots_away": opp_shots if home else sp_shots,
        "sot_home": sp_sot if home else opp_sot,
        "sot_away": opp_sot if home else sp_sot,
        "xg_home": sp_xg if home else opp_xg,
        "xg_away": opp_xg if home else sp_xg,
        "tackles_home": sp_tackles if home else opp_tackles,
        "tackles_away": opp_tackles if home else sp_tackles,
        "corners_home": sp_corners if home else opp_corners,
        "corners_away": opp_corners if home else sp_corners,
        "yellow_home": sp_yellow if home else opp_yellow,
        "yellow_away": opp_yellow if home else sp_yellow,
        "red_home": sp_red if home else opp_red,
        "red_away": opp_red if home else sp_red,
    }

    mid = int(fb.get("next_match_id", 1))
    fb["next_match_id"] = mid + 1
    ref_clean = {k: v for k, v in ref_eval.items() if k not in ("timeline_event", "goal_delta_sp", "goal_delta_opp", "extra_red_sp")}

    report = {
        "match_id": mid,
        "date": state["date"], "comp": fixture["comp"], "comp_name": fixture["comp_name"],
        "opp": opp_name, "home": home, "home_team": home_team, "away_team": away_team,
        "home_goals": home_goals, "away_goals": away_goals,
        "sp_goals": sp_goals, "opp_goals": opp_goals, "penalties": penalties, "penalties_ha": pen_ha,
        "won": won, "lost": lost, "draw": draw, "posse": posse_sp, "sp_shots": sp_shots, "opp_shots": opp_shots,
        "stats": stats, "player_ratings": player_ratings, "referee": ref_clean,
        "attendance": attendance, "ticket_rev": ticket_rev, "events": events, "injuries": injuries,
        "prize_msg": None, "formation": plan["formation"], "style": plan["style_label"],
        "mentality": plan["mentality_label"], "coach_note": plan["note"],
        "probs": model["probs"], "factors": model["factors"],
        "spfc_metrics": model["spfc_metrics"], "opp_metrics": model["opp_metrics"],
    }
    fb["last_match"] = report
    fb.setdefault("match_reports", []).insert(0, report)
    fb["match_reports"] = fb["match_reports"][:60]
    fb["history"].insert(0, {
        "match_id": mid,
        "date": state["date"], "comp": fixture["comp_name"], "comp_key": fixture["comp"], "opp": opp_name, "home": home,
        "home_team": home_team, "away_team": away_team, "home_goals": home_goals, "away_goals": away_goals,
        "score": f"{home_goals} - {away_goals}" + (f" ({pen_ha[0]}-{pen_ha[1]} p)" if pen_ha else ""),
        "res": "V" if won else ("D" if lost else "E"),
        "ref_rating": ref_clean["rating"],
        "ref_error": bool(ref_clean.get("error_against_spfc")),
    })
    fb["history"] = fb["history"][:60]
    try:
        for msg in coaches.tick_coach_promises_and_resignation(state, days=0, after_match=True) or []:
            state["news"].insert(0, {"date": state["date"], "cat": "Treinador", "text": msg})
    except Exception:  # pragma: no cover - defensivo
        pass
    return report


def process_day_competitions(state: dict) -> list[dict]:
    """Processa todos os jogos (SPFC + Séries A/B/C/D + Paulistão + Copa do Brasil + Libertadores & Sul-Americana)."""
    cur_date = state["date"]
    comps = state["football"]["competitions"]
    spfc_reports = []

    # 1. Paulistão — Fase de Classificação (8 rodadas / 4 Potes)
    p = comps["paulistao"]
    pau_tot = int(p.get("total_rounds", len(p["schedule"])))
    for fx in p["schedule"]:
        if not fx["played"] and fx["date"] == cur_date:
            rep = simulate_spfc_match_core(state, {
                "comp": "paulistao", "comp_name": f"Paulistão — Rodada {fx['round']}/{pau_tot}",
                "opp": fx["opp"], "opp_str": fx["opp_str"], "home": fx["home"], "knockout": False,
            })
            fx["played"] = True
            fx["score"] = f"{rep['home_goals']} - {rep['away_goals']}"
            fx["match_id"] = rep["match_id"]
            for h, a in fx["pairs"]:
                if "São Paulo" in (h, a):
                    gh, ga = (rep["sp_goals"], rep["opp_goals"]) if h == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                else:
                    gh, ga, _ = _sim_neutral_score(state, h, a, False, is_minor_match=True)
                _apply_table_result(p["table"], h, a, gh, ga)
            spfc_reports.append(rep)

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
                    rep["prize_msg"] = _award_table_prize(state, competition_prizes.PAULISTAO_PRIZES, "classificacao_quartas")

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
                m["match_id"] = rep["match_id"]
                if m["winner"] == "São Paulo":
                    pkey = "Final_campeao" if st_name == "Final" else st_name
                    rep["prize_msg"] = _award_table_prize(state, competition_prizes.PAULISTAO_PRIZES, pkey)
                    if st_name == "Final":
                        p["result"] = "Campeão Paulista!"
                        tname = f"Paulistão {comps['season']}"
                        state["football"]["titles"].append(tname)
                        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 14)
                        rep["prize_msg"] += _handle_title_financials(state, tname)
                else:
                    p["spfc_alive"] = False
                    p["result"] = f"Eliminado na {st_name}"
                    if st_name == "Final":
                        rep["prize_msg"] = _award_table_prize(state, competition_prizes.PAULISTAO_PRIZES, "Final_vice")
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
            fx["match_id"] = rep["match_id"]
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
                bp = competition_prizes.brasileirao_performance_prize(pos)
                rep["prize_msg"] = _award_prize(state, bp["gross"], bp["label"], is_tv_perf=True, bicho_pct=bp["bicho_pct"])
                max_pos_target = int(state["finance"].get("budget_targets", {}).get("brasileirao_max_pos", 6))
                if pos > max_pos_target + 2:
                    _handle_early_elimination(state, f"Brasileirão — {pos}º lugar (meta: até {max_pos_target}º)", 12.0, 2600)
                if pos == 1:
                    tname = f"Brasileirão {comps['season']}"
                    state["football"]["titles"].append(tname)
                    state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 22)
                    rep["prize_msg"] += _handle_title_financials(state, tname)
                elif pos >= 17:
                    state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 28)
            spfc_reports.append(rep)

    # 4. Copa do Brasil
    cdb = comps["copa_brasil"]
    if cdb["stage_idx"] < len(cdb["stages"]) and cur_date == cdb["dates"][cdb["stage_idx"]]:
        st_name = cdb["stages"][cdb["stage_idx"]]
        cdb_prize_keys = {"3ª Fase": "3ª Fase", "Oitavas de Final": "Oitavas de Final", "Quartas de Final": "Quartas de Final", "Semifinal": "Semifinal", "Final": "Final_campeao"}
        results, winners = [], []
        for h, a in cdb["current_pairs"]:
            mid_val = None
            if "São Paulo" in (h, a):
                opp = a if h == "São Paulo" else h
                rep = simulate_spfc_match_core(state, {
                    "comp": "copa_brasil", "comp_name": f"Copa do Brasil — {st_name}",
                    "opp": opp, "opp_str": _team_strength(opp), "home": h == "São Paulo", "knockout": True,
                })
                mid_val = rep["match_id"]
                gh, ga = (rep["sp_goals"], rep["opp_goals"]) if h == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                pen = rep["penalties"] if h == "São Paulo" else ((rep["penalties"][1], rep["penalties"][0]) if rep["penalties"] else None)
                win_t = _match_winner(h, a, gh, ga, pen)
                if win_t == "São Paulo":
                    pk = cdb_prize_keys.get(st_name)
                    if pk not in competition_prizes.COPA_BRASIL_PRIZES:
                        pk = "3ª Fase"
                    rep["prize_msg"] = _award_table_prize(state, competition_prizes.COPA_BRASIL_PRIZES, pk)
                    if st_name == "Final":
                        cdb["result"] = "Campeão da Copa do Brasil!"
                        tname = f"Copa do Brasil {comps['season']}"
                        state["football"]["titles"].append(tname)
                        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 20)
                        rep["prize_msg"] += _handle_title_financials(state, tname)
                else:
                    cdb["spfc_alive"] = False
                    cdb["result"] = f"Eliminado na {st_name}"
                    if st_name == "Final":
                        rep["prize_msg"] = _award_table_prize(state, competition_prizes.COPA_BRASIL_PRIZES, "Final_vice")
                    min_stage = int(state["finance"].get("budget_targets", {}).get("copa_brasil_min_stage", 2))
                    if cdb["stage_idx"] < min_stage:
                        _handle_early_elimination(state, f"Copa do Brasil — {st_name} (meta: fase {min_stage})", 18.0, 4200)
                spfc_reports.append(rep)
            else:
                gh, ga, pen = _sim_neutral_score(state, h, a, True)
                win_t = _match_winner(h, a, gh, ga, pen)
            score_s = f"{gh} - {ga}" + (f" ({pen[0]}-{pen[1]} p)" if pen else "")
            results.append({"home": h, "away": a, "score": score_s, "winner": win_t, "played": True, "match_id": mid_val})
            winners.append(win_t)

        cdb["bracket"][st_name] = results
        cdb["stage_idx"] += 1
        if cdb["stage_idx"] < len(cdb["stages"]):
            cdb["current_pairs"] = [(winners[i], winners[i + 1]) for i in range(0, len(winners) - 1, 2)]
        else:
            cdb["current_pairs"] = []
            cdb["champion"] = winners[0] if winners else None

    # 5. Continental do São Paulo — Grupos + Mata-Mata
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
            fx["match_id"] = rep["match_id"]
            c_tbl = competition_prizes.LIBERTADORES_PRIZES if is_lib else competition_prizes.SULAMERICANA_PRIZES
            rep["prize_msg"] = _award_table_prize(state, c_tbl, "grupo_jogo")
            if rep["won"]:
                rep["prize_msg"] += " " + _award_table_prize(state, c_tbl, "grupo_vitoria")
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
                if "São Paulo" in qual_g:
                    rep["prize_msg"] = (rep.get("prize_msg") or "") + " " + _award_table_prize(
                        state, competition_prizes.LIBERTADORES_PRIZES if is_lib else competition_prizes.SULAMERICANA_PRIZES,
                        "classificacao_oitavas")
                others = list(cont["other_pool"])
                random.shuffle(others)
                all16 = qual_g + others[:14]
                while len(all16) < 16:
                    extra = random.choice(list(data.SERIE_A.keys()))
                    if extra not in all16:
                        all16.append(extra)
                random.shuffle(all16)
                cont["current_pairs"] = [(all16[i], all16[i + 1]) for i in range(0, 16, 2)]

    if cont["ko_stage_idx"] < 4 and cur_date == cont["ko_dates"][cont["ko_stage_idx"]] and cont["current_pairs"]:
        st_name = cont["ko_stages"][cont["ko_stage_idx"]]
        c_tbl_ko = competition_prizes.LIBERTADORES_PRIZES if is_lib else competition_prizes.SULAMERICANA_PRIZES
        results, winners = [], []
        for h, a in cont["current_pairs"]:
            mid_val = None
            if "São Paulo" in (h, a):
                opp = a if h == "São Paulo" else h
                rep = simulate_spfc_match_core(state, {
                    "comp": "continental_ko", "comp_name": f"{cont['name']} — {st_name}",
                    "opp": opp, "opp_str": _team_strength(opp), "home": h == "São Paulo", "knockout": True,
                })
                mid_val = rep["match_id"]
                gh, ga = (rep["sp_goals"], rep["opp_goals"]) if h == "São Paulo" else (rep["opp_goals"], rep["sp_goals"])
                pen = rep["penalties"] if h == "São Paulo" else ((rep["penalties"][1], rep["penalties"][0]) if rep["penalties"] else None)
                win_t = _match_winner(h, a, gh, ga, pen)
                if win_t == "São Paulo":
                    rep["prize_msg"] = _award_table_prize(
                        state, c_tbl_ko, "Final_campeao" if st_name == "Final" else st_name)
                    if st_name == "Final":
                        cont["result"] = f"Campeão da {cont['name']}!"
                        tname = f"{cont['name']} {comps['season']}"
                        state["football"]["titles"].append(tname)
                        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + (25 if is_lib else 16))
                        rep["prize_msg"] += _handle_title_financials(state, tname)
                else:
                    cont["spfc_alive"] = False
                    cont["result"] = f"Eliminado na {st_name}"
                    if st_name == "Final":
                        rep["prize_msg"] = _award_table_prize(state, c_tbl_ko, "Final_vice")
                    if cont["ko_stage_idx"] == 0:
                        _handle_early_elimination(state, f"{cont['name']} — Oitavas", 20.0 if is_lib else 14.0, 3800)
                spfc_reports.append(rep)
            else:
                gh, ga, pen = _sim_neutral_score(state, h, a, True)
                win_t = _match_winner(h, a, gh, ga, pen)
            score_s = f"{gh} - {ga}" + (f" ({pen[0]}-{pen[1]} p)" if pen else "")
            results.append({"home": h, "away": a, "score": score_s, "winner": win_t, "played": True, "match_id": mid_val})
            winners.append(win_t)

        cont["bracket"][st_name] = results
        cont["ko_stage_idx"] += 1
        if cont["ko_stage_idx"] < 4:
            cont["current_pairs"] = [(winners[i], winners[i + 1]) for i in range(0, len(winners) - 1, 2)]
        else:
            cont["current_pairs"] = []
            cont["champion"] = winners[0] if winners else None

    # 6. Pirâmide Nacional (Séries B, C e D) + Continental Paralela (Libertadores/Sul-Americana simultâneas!)
    competitions_pyramid.process_day_pyramid_and_secondary(
        state, _sim_neutral_score, _apply_table_result, sort_table, _match_winner,
    )

    return spfc_reports


def archive_current_season(state: dict, net_result: float, end_debt: float) -> dict:
    """Guarda tabelas, chaves, campeões (incluindo Séries B/C/D e ambas as Continentais) no arquivo histórico."""
    comps = state["football"]["competitions"]
    p, br, cdb, cont = comps["paulistao"], comps["brasileirao"], comps["copa_brasil"], comps["continental"]
    sb, sc, sd = comps.get("serie_b"), comps.get("serie_c"), comps.get("serie_d")
    sec = comps.get("continental_secondary")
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
        "serie_b": {
            "champion": sb.get("champion") if sb else None,
            "promoted": list(sb.get("promoted", [])) if sb else [],
            "relegated": list(sb.get("relegated", [])) if sb else [],
            "table": sort_table(sb["table"]) if sb and sb.get("table") else [],
            "playoff_bracket": deepcopy(sb.get("playoff_bracket")) if sb else None,
        },
        "serie_c": {
            "champion": sc.get("champion") if sc else None,
            "promoted": list(sc.get("promoted", [])) if sc else [],
            "relegated": list(sc.get("relegated", [])) if sc else [],
            "table": sort_table(sc["table"]) if sc and sc.get("table") else [],
            "quadrangulars": deepcopy(sc.get("quadrangulars")) if sc else None,
        },
        "serie_d": {
            "champion": sd.get("champion") if sd else None,
            "promoted": list(sd.get("promoted", [])) if sd else [],
            "bracket": deepcopy(sd["bracket"]) if sd else {},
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
        "continental_secondary": {
            "name": sec["name"] if sec else ("Libertadores" if cont["name"] == "Sul-Americana" else "Sul-Americana"),
            "champion": sec.get("champion") if sec else None,
            "bracket": deepcopy(sec["bracket"]) if sec else {},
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
    """v8.0 — IA compradora realista: trava anti-flipping, desempenho exigido para valorização,
    pouca demanda por astros caros não listados, desconto em contratos curtos e compras parceladas."""
    fb = state["football"]
    squad = fb["squad"]
    if len(squad) <= 18 or len(fb["incoming_offers"]) >= 4:
        return None
    existing = {o["player_id"] for o in fb["incoming_offers"]}
    cur = state.get("date")

    def tenure_days(p):
        return _days_since_last_match(p.get("signed_date", "2026-01-01"), cur)

    def locked_flip(p):
        if p.get("cotia"):
            return False
        return tenure_days(p) < 180 or int(p.get("apps_since_signed", 0)) < 15

    cands = [
        p for p in squad
        if p["id"] not in existing and not p.get("pre_contract_club") and not p.get("separated")
        and (p["value"] >= 3.0 or p.get("transfer_listed") or p.get("loan_listed"))
    ]
    if not cands:
        return None

    def offer_weight(p):
        w = max(1.5, p["value"]) + (8.0 if p.get("cotia") else 0.0)
        listed = p.get("transfer_listed") or p.get("loan_listed")
        if p.get("transfer_listed"):
            w *= 4.5
        elif p.get("loan_listed"):
            w *= 4.0
        elif p["ovr"] >= 74 and (p.get("salary", 0) >= 550 or p["age"] >= 30):
            w *= 0.25
        if locked_flip(p):
            w *= 0.05 if listed else 0.0
        return w

    weights = [offer_weight(c) for c in cands]
    if sum(weights) <= 0:
        return None
    p = random.choices(cands, weights=weights, k=1)[0]
    buyer = random.choice(data.FOREIGN_BUYERS)
    months_left = player_contract_months_left(state, p)

    rated = int(p.get("rated_apps_season", 0))
    avg_rating = (float(p.get("rating_sum_season", 0.0)) / rated) if rated else 0.0
    can_appreciate = (rated >= 8 and avg_rating >= 6.80) or (p.get("cotia") and p.get("pot", 0) >= 81)

    if p.get("loan_listed"):
        loan_fee = round(max(0.5, p["value"] * random.uniform(0.08, 0.16)), 1)
        salary_cov_pct = random.choice([60, 70, 80, 90, 100])
        offer = {
            "id": random.randint(10000, 99999), "offer_type": "loan",
            "player_id": p["id"], "player_name": p["name"], "pos": p["pos"], "age": p["age"], "ovr": p["ovr"],
            "buyer": buyer, "amount": loan_fee, "upfront": loan_fee, "monthly": 0.0, "months": 12,
            "salary_cov_pct": salary_cov_pct,
            "created_date": cur, "days_left": 10,
        }
    else:
        if locked_flip(p):
            mult = random.uniform(0.60, 0.75)  # só resgate de baixo valor para listados
        elif months_left <= 6:
            mult = random.uniform(0.25, 0.45)  # contrato curto: comprador espera sair de graça
        elif p.get("transfer_listed"):
            mult = random.uniform(0.78, 1.08)
        else:
            mult = random.uniform(0.88, 1.32)
        if mult > 1.05 and not can_appreciate:
            mult = random.uniform(0.82, 1.02)
        amount = round(max(1.0, p["value"] * mult), 1)
        n_inst = random.choice([12, 12, 18])
        up_pct = random.choice([0.35, 0.45, 0.60])
        upfront = round(amount * up_pct, 1)
        installments = round((amount - upfront) / n_inst, 2)
        offer = {
            "id": random.randint(10000, 99999), "offer_type": "transfer",
            "player_id": p["id"], "player_name": p["name"], "pos": p["pos"], "age": p["age"], "ovr": p["ovr"],
            "buyer": buyer, "amount": amount, "upfront": upfront, "monthly": installments, "months": n_inst,
            "created_date": cur, "days_left": 10,
        }
    fb["incoming_offers"].append(offer)
    return offer


def tick_transfer_offers_daily(state: dict) -> list[str]:
    """Decrementa o prazo diário das propostas de compra/empréstimo de atletas e remove as expiradas."""
    kept, expired_msgs = [], []
    for o in state["football"].get("incoming_offers", []):
        dl = int(o.get("days_left", 10)) - 1
        if dl <= 0:
            kind_lbl = "empréstimo" if o.get("offer_type") == "loan" else "compra"
            expired_msgs.append(f"Proposta expirada: {o['buyer']} retirou a oferta de {kind_lbl} (R$ {o['amount']:.1f} mi) por {o['player_name']}.")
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

