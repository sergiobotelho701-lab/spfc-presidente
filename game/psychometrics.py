"""Fundação Psicométrica v9.0 + Cores de Clubes + Construtor Compacto 11x11 (v9.1).

Fornece:
- Os 6 traços psicométricos (`g`, `O`, `C`, `E`, `A`, `N`) com perfis bipolares/curvilineares
  para atletas (elenco principal, Cotia, adversários) e treinadores;
- Catálogo de cores primárias/secundárias de clubes com detecção de contraste (anti-colisão);
- Cálculo determinístico de pressão da partida (`Pm` em `[0.15, 0.98]`);
- Construtor de escalação compacta (`[camisa, nomeCurto, pos, ovr, g, O, C, E, A, N]`)
  para persistência ultra-leve do `GoalReplaySeed` (~400–550 bytes por gol).
"""

from __future__ import annotations

import hashlib
import random
from typing import Any

from . import data


CLUB_COLORS: dict[str, dict[str, Any]] = {
    "São Paulo": {
        "primary": "#D91E2A", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#FFFFFF", "secondary": "#111111", "text": "#D91E2A"},
    },
    "Palmeiras": {
        "primary": "#15803D", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#FFFFFF", "secondary": "#15803D", "text": "#15803D"},
    },
    "Corinthians": {
        "primary": "#18181B", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F1F5F9", "secondary": "#18181B", "text": "#18181B"},
    },
    "Santos": {
        "primary": "#F8FAFC", "secondary": "#111111", "text": "#111111",
        "alt": {"primary": "#111827", "secondary": "#F8FAFC", "text": "#F8FAFC"},
    },
    "Flamengo": {
        "primary": "#DC2626", "secondary": "#111111", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#DC2626", "text": "#DC2626"},
    },
    "Cruzeiro": {
        "primary": "#1D4ED8", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#FFFFFF", "secondary": "#1D4ED8", "text": "#1D4ED8"},
    },
    "Botafogo": {
        "primary": "#18181B", "secondary": "#E2E8F0", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#18181B", "text": "#18181B"},
    },
    "Atlético-MG": {
        "primary": "#1F2937", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#111111", "text": "#111111"},
    },
    "Bahia": {
        "primary": "#2563EB", "secondary": "#DC2626", "text": "#FFFFFF",
        "alt": {"primary": "#FFFFFF", "secondary": "#2563EB", "text": "#1D4ED8"},
    },
    "Fluminense": {
        "primary": "#7F1D1D", "secondary": "#15803D", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#7F1D1D", "text": "#7F1D1D"},
    },
    "Internacional": {
        "primary": "#DC2626", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#DC2626", "text": "#DC2626"},
    },
    "Grêmio": {
        "primary": "#0284C7", "secondary": "#111111", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#0284C7", "text": "#0369A1"},
    },
    "Vasco": {
        "primary": "#111111", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#111111", "text": "#111111"},
    },
    "Mirassol": {
        "primary": "#FACC15", "secondary": "#15803D", "text": "#14532D",
        "alt": {"primary": "#15803D", "secondary": "#FACC15", "text": "#FACC15"},
    },
    "Red Bull Bragantino": {
        "primary": "#F8FAFC", "secondary": "#DC2626", "text": "#1E293B",
        "alt": {"primary": "#1E293B", "secondary": "#DC2626", "text": "#FFFFFF"},
    },
    "Athletico-PR": {
        "primary": "#B91C1C", "secondary": "#111111", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#B91C1C", "text": "#991B1B"},
    },
    "Fortaleza": {
        "primary": "#1D4ED8", "secondary": "#DC2626", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#1D4ED8", "text": "#1D4ED8"},
    },
    "Vitória": {
        "primary": "#DC2626", "secondary": "#111111", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#DC2626", "text": "#DC2626"},
    },
    "Coritiba": {
        "primary": "#15803D", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#15803D", "text": "#15803D"},
    },
    "Remo": {
        "primary": "#1E3A8A", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#1E3A8A", "text": "#1E3A8A"},
    },
    "Novorizontino": {
        "primary": "#EAB308", "secondary": "#111111", "text": "#111111",
        "alt": {"primary": "#18181B", "secondary": "#EAB308", "text": "#EAB308"},
    },
    "Ponte Preta": {
        "primary": "#F8FAFC", "secondary": "#111111", "text": "#111111",
        "alt": {"primary": "#111111", "secondary": "#FFFFFF", "text": "#FFFFFF"},
    },
    "Guarani": {
        "primary": "#16A34A", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#16A34A", "text": "#15803D"},
    },
    "Botafogo-SP": {
        "primary": "#F8FAFC", "secondary": "#DC2626", "text": "#111111",
        "alt": {"primary": "#18181B", "secondary": "#DC2626", "text": "#FFFFFF"},
    },
    "Ferroviária": {
        "primary": "#7F1D1D", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#7F1D1D", "text": "#7F1D1D"},
    },
    "São Bernardo": {
        "primary": "#FACC15", "secondary": "#18181B", "text": "#18181B",
        "alt": {"primary": "#18181B", "secondary": "#FACC15", "text": "#FACC15"},
    },
    "Portuguesa": {
        "primary": "#B91C1C", "secondary": "#15803D", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#B91C1C", "text": "#B91C1C"},
    },
    "Velo Clube": {
        "primary": "#DC2626", "secondary": "#15803D", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#15803D", "text": "#15803D"},
    },
    "Capivariano": {
        "primary": "#B91C1C", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#B91C1C", "text": "#B91C1C"},
    },
    "Noroeste": {
        "primary": "#DC2626", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#DC2626", "text": "#DC2626"},
    },
    "Sport": {
        "primary": "#DC2626", "secondary": "#111111", "text": "#FFFFFF",
        "alt": {"primary": "#FACC15", "secondary": "#111111", "text": "#111111"},
    },
    "Ceará": {
        "primary": "#18181B", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#18181B", "text": "#18181B"},
    },
    "Juventude": {
        "primary": "#15803D", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#15803D", "text": "#15803D"},
    },
    "Goiás": {
        "primary": "#15803D", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#15803D", "text": "#15803D"},
    },
    "América-MG": {
        "primary": "#15803D", "secondary": "#111111", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#15803D", "text": "#15803D"},
    },
    "Cuiabá": {
        "primary": "#EAB308", "secondary": "#15803D", "text": "#14532D",
        "alt": {"primary": "#15803D", "secondary": "#EAB308", "text": "#FACC15"},
    },
    "River Plate (ARG)": {
        "primary": "#F8FAFC", "secondary": "#DC2626", "text": "#111111",
        "alt": {"primary": "#DC2626", "secondary": "#FFFFFF", "text": "#FFFFFF"},
    },
    "Boca Juniors (ARG)": {
        "primary": "#1E3A8A", "secondary": "#FACC15", "text": "#FACC15",
        "alt": {"primary": "#FACC15", "secondary": "#1E3A8A", "text": "#1E3A8A"},
    },
    "Racing (ARG)": {
        "primary": "#38BDF8", "secondary": "#FFFFFF", "text": "#0C4A6E",
        "alt": {"primary": "#1E3A8A", "secondary": "#38BDF8", "text": "#FFFFFF"},
    },
    "Independiente (ARG)": {
        "primary": "#DC2626", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#DC2626", "text": "#DC2626"},
    },
    "Estudiantes (ARG)": {
        "primary": "#DC2626", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#18181B", "secondary": "#DC2626", "text": "#FFFFFF"},
    },
    "Vélez (ARG)": {
        "primary": "#F8FAFC", "secondary": "#1D4ED8", "text": "#1D4ED8",
        "alt": {"primary": "#1D4ED8", "secondary": "#FFFFFF", "text": "#FFFFFF"},
    },
    "Peñarol (URU)": {
        "primary": "#FACC15", "secondary": "#111111", "text": "#111111",
        "alt": {"primary": "#111111", "secondary": "#FACC15", "text": "#FACC15"},
    },
    "Nacional (URU)": {
        "primary": "#F8FAFC", "secondary": "#1D4ED8", "text": "#1D4ED8",
        "alt": {"primary": "#1D4ED8", "secondary": "#DC2626", "text": "#FFFFFF"},
    },
    "Olimpia (PAR)": {
        "primary": "#F8FAFC", "secondary": "#111111", "text": "#111111",
        "alt": {"primary": "#111111", "secondary": "#FFFFFF", "text": "#FFFFFF"},
    },
    "Cerro Porteño (PAR)": {
        "primary": "#1D4ED8", "secondary": "#DC2626", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#1D4ED8", "text": "#1D4ED8"},
    },
    "Libertad (PAR)": {
        "primary": "#18181B", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#18181B", "text": "#18181B"},
    },
    "LDU (EQU)": {
        "primary": "#F8FAFC", "secondary": "#1E3A8A", "text": "#1E3A8A",
        "alt": {"primary": "#1E3A8A", "secondary": "#FFFFFF", "text": "#FFFFFF"},
    },
    "Independiente del Valle (EQU)": {
        "primary": "#1E1B4B", "secondary": "#EC4899", "text": "#FFFFFF",
        "alt": {"primary": "#F472B6", "secondary": "#1E1B4B", "text": "#1E1B4B"},
    },
    "Barcelona SC (EQU)": {
        "primary": "#FACC15", "secondary": "#111111", "text": "#111111",
        "alt": {"primary": "#111111", "secondary": "#FACC15", "text": "#FACC15"},
    },
    "Colo-Colo (CHI)": {
        "primary": "#F8FAFC", "secondary": "#111111", "text": "#111111",
        "alt": {"primary": "#18181B", "secondary": "#FFFFFF", "text": "#FFFFFF"},
    },
    "Universidad de Chile": {
        "primary": "#1D4ED8", "secondary": "#DC2626", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#1D4ED8", "text": "#1D4ED8"},
    },
    "Atlético Nacional (COL)": {
        "primary": "#15803D", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#18181B", "secondary": "#15803D", "text": "#FFFFFF"},
    },
    "Millonarios (COL)": {
        "primary": "#1D4ED8", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#1D4ED8", "text": "#1D4ED8"},
    },
    "Junior (COL)": {
        "primary": "#DC2626", "secondary": "#1D4ED8", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#DC2626", "text": "#1D4ED8"},
    },
    "San Lorenzo (ARG)": {
        "primary": "#1E3A8A", "secondary": "#DC2626", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#1E3A8A", "text": "#1E3A8A"},
    },
    "Lanús (ARG)": {
        "primary": "#7F1D1D", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#7F1D1D", "text": "#7F1D1D"},
    },
    "Huracán (ARG)": {
        "primary": "#F8FAFC", "secondary": "#DC2626", "text": "#DC2626",
        "alt": {"primary": "#DC2626", "secondary": "#FFFFFF", "text": "#FFFFFF"},
    },
    "Bolívar (BOL)": {
        "primary": "#38BDF8", "secondary": "#FFFFFF", "text": "#0F172A",
        "alt": {"primary": "#1E3A8A", "secondary": "#38BDF8", "text": "#FFFFFF"},
    },
    "Always Ready (BOL)": {
        "primary": "#F8FAFC", "secondary": "#DC2626", "text": "#111111",
        "alt": {"primary": "#DC2626", "secondary": "#FFFFFF", "text": "#FFFFFF"},
    },
    "Universitario (PER)": {
        "primary": "#FEF3C7", "secondary": "#7F1D1D", "text": "#7F1D1D",
        "alt": {"primary": "#7F1D1D", "secondary": "#FEF3C7", "text": "#FEF3C7"},
    },
    "Alianza Lima (PER)": {
        "primary": "#1E3A8A", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#1E3A8A", "text": "#1E3A8A"},
    },
    "Defensor (URU)": {
        "primary": "#6D28D9", "secondary": "#FFFFFF", "text": "#FFFFFF",
        "alt": {"primary": "#F8FAFC", "secondary": "#6D28D9", "text": "#6D28D9"},
    },
}

_FALLBACK_PALETTES = [
    ("#2563EB", "#FFFFFF", "#FFFFFF"),
    ("#0F766E", "#FFFFFF", "#FFFFFF"),
    ("#D97706", "#111111", "#111111"),
    ("#7C3AED", "#FFFFFF", "#FFFFFF"),
    ("#0EA5E9", "#0F172A", "#0F172A"),
    ("#BE123C", "#FFFFFF", "#FFFFFF"),
    ("#475569", "#F8FAFC", "#FFFFFF"),
    ("#65A30D", "#FFFFFF", "#FFFFFF"),
]

SPFC_CURATED_TRAITS: dict[str, dict[str, int]] = {
    "Rafael": {"g": 78, "O": 56, "C": 82, "E": 68, "A": 76, "N": 34},
    "Carlos Coronel": {"g": 70, "O": 58, "C": 72, "E": 64, "A": 66, "N": 44},
    "Arboleda": {"g": 70, "O": 50, "C": 78, "E": 75, "A": 68, "N": 36},
    "Rafael Tolói": {"g": 74, "O": 55, "C": 80, "E": 74, "A": 72, "N": 38},
    "Sabino": {"g": 62, "O": 48, "C": 66, "E": 62, "A": 44, "N": 54},
    "Domingos Duarte": {"g": 54, "O": 46, "C": 64, "E": 60, "A": 38, "N": 66},
    "Wendell": {"g": 72, "O": 66, "C": 74, "E": 68, "A": 70, "N": 44},
    "Marcos Antônio": {"g": 78, "O": 72, "C": 78, "E": 66, "A": 76, "N": 38},
    "Damián Bobadilla": {"g": 74, "O": 66, "C": 76, "E": 72, "A": 70, "N": 42},
    "Pablo Maia": {"g": 76, "O": 60, "C": 82, "E": 74, "A": 72, "N": 34},
    "Cauly": {"g": 78, "O": 76, "C": 68, "E": 62, "A": 74, "N": 46},
    "Pedro Ferreira": {"g": 74, "O": 76, "C": 66, "E": 64, "A": 70, "N": 48},
    "Lucas Moura": {"g": 82, "O": 84, "C": 80, "E": 76, "A": 76, "N": 34},
    "Jonathan Calleri": {"g": 76, "O": 58, "C": 82, "E": 84, "A": 64, "N": 42},
    "Luciano": {"g": 68, "O": 78, "C": 46, "E": 78, "A": 44, "N": 68},
    "Ferreira": {"g": 70, "O": 82, "C": 62, "E": 68, "A": 58, "N": 52},
    "André Silva": {"g": 66, "O": 60, "C": 74, "E": 66, "A": 62, "N": 46},
    "Tetê": {"g": 70, "O": 78, "C": 60, "E": 64, "A": 56, "N": 54},
    "Artur": {"g": 68, "O": 74, "C": 64, "E": 66, "A": 62, "N": 50},
    "Ryan Francisco": {"g": 72, "O": 76, "C": 70, "E": 72, "A": 64, "N": 46},
    "Pedro Lima": {"g": 70, "O": 72, "C": 70, "E": 70, "A": 68, "N": 46},
}

SPFC_CURATED_NUMBERS: dict[str, int] = {
    "Rafael": 23, "Carlos Coronel": 1, "João Pedro": 12,
    "Arboleda": 5, "Rafael Tolói": 2, "Sabino": 35, "Domingos Duarte": 4, "Isac": 34, "Osório": 32,
    "Aurélio Buta": 22, "Lucas Ramon": 13, "Pedro Lima": 28, "Igor Felisberto": 33,
    "Wendell": 18, "Iago Borduchi": 6, "Nicolas": 36,
    "Marcos Antônio": 20, "Damián Bobadilla": 21, "Pablo Maia": 29, "Danielzinho": 15, "Newton": 25,
    "Cauly": 8, "Pedro Ferreira": 19, "Djhordney": 40,
    "Lucas Moura": 7, "Jonathan Calleri": 9, "Luciano": 10, "Ferreira": 11,
    "André Silva": 17, "Tetê": 27, "Artur": 14, "Victor Sá": 16,
    "Ryan Francisco": 39, "Lucca": 37, "Gustavo Santana": 38,
}

POS_NUMBER_PREFS: dict[str, list[int]] = {
    "GOL": [1, 12, 23, 93, 24, 30],
    "ZAG": [3, 4, 5, 13, 14, 26, 32, 34, 35, 44],
    "LD": [2, 22, 13, 24, 28, 33, 42],
    "LE": [6, 16, 18, 26, 36, 46],
    "VOL": [5, 8, 15, 20, 21, 25, 29, 31],
    "MEI": [8, 10, 14, 19, 20, 24, 40],
    "ATA": [7, 9, 11, 17, 27, 30, 37, 38, 39, 49, 77, 99],
}


def _clamp_int(val: float, lo: int = 18, hi: int = 94) -> int:
    return int(max(lo, min(hi, round(val))))


def _stable_seed(text: str) -> int:
    return int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16)


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return (128, 128, 128)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def _rgb_dist(c1: str, c2: str) -> float:
    r1, g1, b1 = _hex_to_rgb(c1)
    r2, g2, b2 = _hex_to_rgb(c2)
    return ((r1 - r2) ** 2 + (g1 - g2) ** 2 + (b1 - b2) ** 2) ** 0.5


def get_club_kit(club_name: str) -> dict[str, Any]:
    if club_name in CLUB_COLORS:
        return CLUB_COLORS[club_name]
    idx = _stable_seed(club_name) % len(_FALLBACK_PALETTES)
    p, s, t = _FALLBACK_PALETTES[idx]
    return {
        "primary": p, "secondary": s, "text": t,
        "alt": {"primary": "#F8FAFC", "secondary": p, "text": "#111827"},
    }


def resolve_match_kit_colors(home_team: str, away_team: str) -> tuple[dict[str, str], dict[str, str]]:
    """Retorna kits (mandante, visitante) com contraste garantido entre as cores primárias."""
    hk_full = get_club_kit(home_team)
    ak_full = get_club_kit(away_team)
    home_kit = {"primary": hk_full["primary"], "secondary": hk_full["secondary"], "text": hk_full["text"]}
    away_kit = {"primary": ak_full["primary"], "secondary": ak_full["secondary"], "text": ak_full["text"]}
    if _rgb_dist(home_kit["primary"], away_kit["primary"]) < 125.0:
        alt = ak_full.get("alt")
        if alt and _rgb_dist(home_kit["primary"], alt["primary"]) >= 125.0:
            away_kit = {"primary": alt["primary"], "secondary": alt["secondary"], "text": alt["text"]}
        else:
            # Fallback de alto contraste
            if _rgb_dist(home_kit["primary"], "#F8FAFC") >= 160.0:
                away_kit = {"primary": "#F8FAFC", "secondary": "#0F172A", "text": "#0F172A"}
            else:
                away_kit = {"primary": "#1E293B", "secondary": "#FACC15", "text": "#FACC15"}
    return home_kit, away_kit


def generate_player_traits(name: str, pos: str, age: int = 25, ovr: int = 70) -> dict[str, int]:
    """Gera o vetor psicométrico v9.0 {g, O, C, E, A, N} determinístico por (nome, posição)."""
    if name in SPFC_CURATED_TRAITS:
        return dict(SPFC_CURATED_TRAITS[name])
    rng = random.Random(_stable_seed(f"{name}|{pos}"))
    # Distribuição realista com caudas para ativar os ramos causais na simulação 60Hz
    g_base = 52 + (ovr - 66) * 1.15 + rng.gauss(0, 11)
    o_base = (62 if pos in ("ATA", "MEI") else 52 if pos in ("LD", "LE", "VOL") else 46) + rng.gauss(0, 15)
    c_base = 58 + (min(34, age) - 22) * 0.8 + rng.gauss(0, 14)
    e_base = 58 + rng.gauss(0, 15)
    a_base = (60 if pos in ("VOL", "MEI", "GOL") else 54) + rng.gauss(0, 16)
    n_base = 48 + rng.gauss(0, 18)

    # Pequena fração de arquétipos polares reais (complacente, volátil, combativo)
    roll = rng.random()
    if roll < 0.14 and pos in ("ZAG", "LD", "LE", "VOL"):
        n_base = rng.uniform(18, 27)  # Polo frio/complacente
    elif roll < 0.28 and pos in ("ATA", "MEI"):
        o_base = rng.uniform(70, 88)
        c_base = rng.uniform(32, 48)
        n_base = rng.uniform(62, 82)  # Talento volátil
    elif roll < 0.42 and pos in ("ZAG", "LD", "LE", "VOL"):
        a_base = rng.uniform(26, 40)
        g_base = min(g_base, rng.uniform(36, 54))  # Bote precipitado
    elif roll < 0.56:
        n_base = rng.uniform(66, 84)  # Sensível a alta pressão

    return {
        "g": _clamp_int(g_base),
        "O": _clamp_int(o_base),
        "C": _clamp_int(c_base),
        "E": _clamp_int(e_base),
        "A": _clamp_int(a_base),
        "N": _clamp_int(n_base),
    }


def generate_coach_traits(coach: dict) -> dict[str, int]:
    name = str(coach.get("name", "Treinador"))
    rng = random.Random(_stable_seed(f"coach|{name}"))
    return {
        "g": _clamp_int(coach.get("tatica", 70)),
        "O": _clamp_int(coach.get("adaptability", 60)),
        "C": _clamp_int(coach.get("gestao_elenco", 68)),
        "E": _clamp_int(coach.get("motivacao", 70)),
        "A": _clamp_int(55 + rng.gauss(0, 14)),
        "N": _clamp_int(46 + rng.gauss(0, 14)),
    }


def assign_shirt_number(player: dict, used_numbers: set[int]) -> int:
    name = str(player.get("name", ""))
    cur = player.get("shirt_number")
    if isinstance(cur, int) and 1 <= cur <= 99 and cur not in used_numbers:
        used_numbers.add(cur)
        return cur
    if name in SPFC_CURATED_NUMBERS and SPFC_CURATED_NUMBERS[name] not in used_numbers:
        num = SPFC_CURATED_NUMBERS[name]
        used_numbers.add(num)
        return num
    prefs = POS_NUMBER_PREFS.get(player.get("pos", "MEI"), [15, 24, 30])
    for cand in prefs:
        if cand not in used_numbers:
            used_numbers.add(cand)
            return cand
    for cand in range(1, 100):
        if cand not in used_numbers:
            used_numbers.add(cand)
            return cand
    return 99


def short_player_name(name: str) -> str:
    clean = str(name or "").strip()
    if not clean:
        return "Atleta"
    overrides = {
        "Lucas Moura": "Lucas",
        "Jonathan Calleri": "Calleri",
        "Rafael Tolói": "Tolói",
        "Domingos Duarte": "D. Duarte",
        "Aurélio Buta": "A. Buta",
        "Lucas Ramon": "L. Ramon",
        "Iago Borduchi": "Iago",
        "Marcos Antônio": "M. Antônio",
        "Damián Bobadilla": "Bobadilla",
        "Pablo Maia": "P. Maia",
        "Pedro Ferreira": "P. Ferreira",
        "Pedro Lima": "P. Lima",
        "Igor Felisberto": "Felisberto",
        "Ryan Francisco": "R. Francisco",
        "Gustavo Santana": "G. Santana",
        "Carlos Coronel": "Coronel",
        "André Silva": "A. Silva",
        "Victor Sá": "Victor Sá",
        "João Pedro": "J. Pedro",
    }
    if clean in overrides:
        return overrides[clean]
    parts = clean.split()
    if len(parts) == 1:
        return clean[:12]
    if len(parts[1]) <= 10:
        return f"{parts[0][0]}. {parts[1]}" if len(parts[0]) > 6 else clean[:12]
    return parts[-1][:12]


def ensure_psychometrics_v9(state: dict) -> None:
    """Migra/garante traços psicométricos v9.0, numeração única e replay log em qualquer save."""
    fb = state.setdefault("football", {})
    fb.setdefault("season_goal_replays", [])
    used_nums: set[int] = set()
    # Primeiro respeita números curados ou já existentes
    for p in fb.get("squad", []):
        if not isinstance(p.get("traits"), dict) or not all(k in p["traits"] for k in ("g", "O", "C", "E", "A", "N")):
            p["traits"] = generate_player_traits(p.get("name", ""), p.get("pos", "MEI"), int(p.get("age", 25)), int(p.get("ovr", 70)))
        if p.get("name") in SPFC_CURATED_NUMBERS and not p.get("shirt_number"):
            num = SPFC_CURATED_NUMBERS[p["name"]]
            if num not in used_nums:
                p["shirt_number"] = num
                used_nums.add(num)
        elif isinstance(p.get("shirt_number"), int) and p["shirt_number"] not in used_nums:
            used_nums.add(p["shirt_number"])
    for p in fb.get("squad", []):
        if not p.get("shirt_number") or p["shirt_number"] in (set() if isinstance(p.get("shirt_number"), int) else {None}):
            p["shirt_number"] = assign_shirt_number(p, used_nums)
        # Re-garante unicidade estrita
    seen_final: set[int] = set()
    for p in fb.get("squad", []):
        sn = p.get("shirt_number")
        if not isinstance(sn, int) or sn in seen_final:
            p["shirt_number"] = assign_shirt_number({**p, "shirt_number": None}, seen_final)
        else:
            seen_final.add(sn)

    for y in fb.get("cotia_academy", []):
        if not isinstance(y.get("traits"), dict):
            y["traits"] = generate_player_traits(y.get("name", ""), y.get("pos", "MEI"), int(y.get("age", 18)), int(y.get("ovr", 60)))

    coach = fb.get("coach")
    if isinstance(coach, dict) and not isinstance(coach.get("traits"), dict):
        coach["traits"] = generate_coach_traits(coach)
    for cm in fb.get("coach_market", []):
        if isinstance(cm, dict) and not isinstance(cm.get("traits"), dict):
            cm["traits"] = generate_coach_traits(cm)


def compute_match_pressure(state: dict, fixture: dict) -> float:
    """Calcula a pressão emocional da partida Pm em [0.15, 0.98]."""
    fb = state.get("football", {})
    comp = str(fixture.get("comp", "brasileirao"))
    comp_name = str(fixture.get("comp_name", ""))
    opp = str(fixture.get("opp", ""))
    home = bool(fixture.get("home", True))
    knockout = bool(fixture.get("knockout", False))

    if comp.startswith("paulistao"):
        pm = 0.28
    elif comp.startswith("copa_brasil"):
        pm = 0.62
    elif comp.startswith("continental"):
        pm = 0.74 if "Libert" in comp_name else 0.64
    else:
        pm = 0.48

    if opp in data.RIVAIS:
        pm += 0.22
    if knockout:
        pm += 0.18
    if "Final" in comp_name:
        pm += 0.14
    elif "Semifinal" in comp_name:
        pm += 0.08
    if int(fb.get("consecutive_losses", 0)) >= 2:
        pm += 0.10
    if int(state.get("metrics", {}).get("torcida", 58)) < 40:
        pm += 0.12
    if comp == "paulistao" and not knockout and opp not in data.RIVAIS and home:
        pm -= 0.12

    return round(max(0.15, min(0.98, pm)), 2)


def _pack_player_tuple(p: dict, slot_pos: str | None = None) -> list[Any]:
    tr = p.get("traits") or generate_player_traits(p.get("name", ""), p.get("pos", "MEI"), int(p.get("age", 25)), int(p.get("ovr", 70)))
    return [
        int(p.get("shirt_number", 99)),
        short_player_name(p.get("name", "Atleta")),
        str(slot_pos or p.get("pos", "MEI")),
        int(p.get("ovr", 70)),
        int(tr.get("g", 60)),
        int(tr.get("O", 55)),
        int(tr.get("C", 60)),
        int(tr.get("E", 60)),
        int(tr.get("A", 58)),
        int(tr.get("N", 48)),
    ]


def build_compact_xi(lineup: list[dict], slots: list[dict] | None = None) -> list[list[Any]]:
    out = []
    for i, p in enumerate(lineup[:11]):
        sl_pos = slots[i].get("slot") if (slots and i < len(slots)) else p.get("pos")
        out.append(_pack_player_tuple(p, sl_pos))
    return out


def _pick_opp_formation(style: str) -> str:
    if style == "posse":
        return "4-3-3"
    if style in ("contra_ataque", "bloco_baixo"):
        return "4-4-2"
    if style == "jogo_direto":
        return "3-5-2"
    return "4-2-3-1"


def build_opponent_compact_xi(opp_name: str, opp_club: dict, formation: str | None = None) -> tuple[list[list[Any]], list[dict], str]:
    """Constrói 11 titulares determinísticos do adversário com traços v9.0 e numeração 1..11."""
    style = str(opp_club.get("style", "equilibrado"))
    form = formation or _pick_opp_formation(style)
    slots = data.FORMATIONS.get(form, data.FORMATIONS["4-2-3-1"])
    base_ovr = int(round(float(opp_club.get("overall", 68))))
    rng = random.Random(_stable_seed(f"xi|{opp_name}|{form}"))

    key_pool = list(opp_club.get("key_players", []))
    used_names: set[str] = set()
    used_nums: set[int] = set()
    players: list[dict] = []

    for idx, sl in enumerate(slots):
        chosen_kp = next((kp for kp in key_pool if kp.get("pos") == sl and kp["name"] not in used_names), None)
        if chosen_kp:
            nm = chosen_kp["name"]
            ovr = int(chosen_kp.get("ovr", base_ovr))
            age = int(chosen_kp.get("age", rng.randint(21, 32)))
            used_names.add(nm)
        else:
            nm = f"{rng.choice(data.FIRST_NAMES)} {rng.choice(data.LAST_NAMES)}"
            while nm in used_names:
                nm = f"{rng.choice(data.FIRST_NAMES)} {rng.choice(data.LAST_NAMES)}"
            used_names.add(nm)
            ovr = int(max(50, min(88, base_ovr + rng.randint(-4, 4))))
            age = rng.randint(19, 34)
        num = idx + 1
        # Ajusta numeração clássica brasileira
        if sl == "GOL":
            num = 1
        elif idx == 1 and sl in ("LD", "ZAG"):
            num = 2
        elif sl == "ATA" and 9 not in used_nums:
            num = 9
        elif sl == "MEI" and 10 not in used_nums:
            num = 10
        while num in used_nums:
            num = (num % 23) + 1
        used_nums.add(num)
        tr = generate_player_traits(nm, sl, age, ovr)
        players.append({
            "id": -(idx + 1),
            "name": nm,
            "pos": sl,
            "ovr": ovr,
            "age": age,
            "shirt_number": num,
            "traits": tr,
        })

    compact = [_pack_player_tuple(p, p["pos"]) for p in players]
    return compact, players, form
