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


# ---------------------------------------------------------------- Nomes Reais Bloqueados (coerência de rivais)
_RAW_BLOCKED_REAL_NAMES = [
    # SPFC atual / recente / ex-SPFC frequentemente gerados por colisão
    "Igor Gomes", "Gabriel Sara", "Rodrigo Nestor", "Lucas Beraldo", "Beraldo", "Pablo Maia",
    "Welington", "Diego Costa", "Arboleda", "Luciano", "Jonathan Calleri", "Lucas Moura",
    "Ferreira", "Rafael", "Carlos Coronel", "Rafael Tolói", "Sabino", "Domingos Duarte",
    "Wendell", "Marcos Antônio", "Damián Bobadilla", "Cauly", "Pedro Ferreira", "André Silva",
    "Tetê", "Artur", "Ryan Francisco", "Pedro Lima", "Alisson", "Rato", "Wellington Rato",
    "Michel Araújo", "Erick", "Ferraresi", "Alan Franco", "Patryck", "Liziero", "Galoppo",
    "Luan", "Gabriel Neves", "Jhegson Méndez", "Talles Costa", "Caio Paulista", "Nathan",
    "Reinaldo", "Eder", "Miranda", "Tiago Volpi", "Jandrei", "Léo Pelé", "Emiliano Rigoni",
    "Benítez", "Rojas", "Antony", "Casemiro", "Éder Militão", "David Neres", "Brenner",
    "Helinho", "Gabriel", "Vitor Bueno", "Hernanes", "Daniel Alves", "James Rodríguez",
    # Estrelas/nomes reais de outros clubes brasileiros para evitar cruzamento absurdo
    "Pedro", "Arrascaeta", "Gabigol", "Gabriel Barbosa", "Bruno Henrique", "Gerson", "De La Cruz",
    "Estêvão", "Raphael Veiga", "Dudu", "Rony", "Weverton", "Gustavo Gómez", "Endrick",
    "Yuri Alberto", "Memphis Depay", "Rodrigo Garro", "Hulk", "Paulinho", "Scarpa",
    "Luiz Henrique", "Igor Jesus", "Thiago Almada", "Neymar", "Philippe Coutinho", "Vegetti",
    "Payet", "Ganso", "John Arias", "Cano", "Germán Cano", "Alan Patrick", "Enner Valencia",
    "Borré", "Suárez", "Matheus Pereira", "Lucas Silva", "Cássio", "Éverton Ribeiro", "Pedro Santos",
    "Lucas Lima", "Gabriel Teixeira", "Matheus Henrique", "Bruno Guimarães", "Lucas Paquetá",
    "Vini Jr", "Vinícius Júnior", "Rodrygo", "Richarlison", "Raphinha", "Bruno Alves",
    "Rafael Santos", "Lucas Silva", "Gabriel Silva", "Felipe Melo", "Thiago Silva",
    "Marcos Leonardo", "Endrick Felipe", "Vitor Roque", "Lucas Evangelista", "Gustavo Scarpa",
]

BLOCKED_REAL_PLAYER_NAMES: set[str] = set()


def _norm_name_key(name: str) -> str:
    import unicodedata
    txt = unicodedata.normalize("NFKD", str(name or "").strip().lower())
    txt = "".join(ch for ch in txt if not unicodedata.combining(ch))
    return " ".join(txt.split())


BLOCKED_REAL_PLAYER_NAMES = {_norm_name_key(n) for n in _RAW_BLOCKED_REAL_NAMES}

# Pool amplo de nomes comuns/procedurais sem colisão com craques conhecidos
RIVAL_FIRST_NAMES = [
    "Adriano", "Alan", "Alexandre", "Anderson", "Andrés", "Augusto", "Breno", "Caio",
    "Cauan", "Cláudio", "Cristian", "Davi", "Douglas", "Eduardo", "Emanuel", "Emerson",
    "Fabrício", "Fernando", "Flávio", "Francisco", "Gilberto", "Giovanni", "Guilherme",
    "Heitor", "Henrique", "Hugo", "Iago", "Isaac", "Janderson", "Jefferson", "Jonas",
    "Júlio", "Kadu", "Kauê", "Kevin", "Kleber", "Lauro", "Leonardo", "Lucas", "Luiz",
    "Maicon", "Marcelo", "Marcos", "Mateus", "Maurício", "Moises", "Murilo", "Natanael",
    "Nélson", "Nicolas", "Otávio", "Paulo", "Ramon", "Raul", "Renato", "Ricardo",
    "Robson", "Rodolfo", "Rogério", "Rômulo", "Samuel", "Sandro", "Sérgio", "Tarcísio",
    "Thales", "Tiago", "Ubiratan", "Valdir", "Vanderlei", "Vinicius", "Wágner", "Walace",
    "Wallace", "Weliton", "Yago", "Zé", "Facundo", "Nahuel", "Tomás", "Lautaro",
    "Valentín", "Martín", "Agustín", "Ramiro", "Ezequiel", "Bautista", "Damián",
]

RIVAL_LAST_NAMES = [
    "Aguiar", "Albuquerque", "Azevedo", "Barreto", "Batista", "Bastos", "Bezerra", "Bittencourt",
    "Borges", "Braga", "Brito", "Cabral", "Caldeira", "Camargo", "Campos", "Cardoso",
    "Cavalcanti", "César", "Chaves", "Coelho", "Correia", "Couto", "Cruz", "Dantas",
    "Dias", "Domingues", "Duarte", "Esteves", "Farias", "Feitosa", "Figueiredo", "Fonseca",
    "Franco", "Freitas", "Furtado", "Galvão", "Garcia", "Guedes", "Guimarães", "Lacerda",
    "Leal", "Leite", "Lopes", "Macedo", "Machado", "Magalhães", "Maia", "Marques",
    "Medeiros", "Meireles", "Melo", "Mendes", "Mendonça", "Miranda", "Monteiro", "Mota",
    "Moura", "Neto", "Nogueira", "Nunes", "Pacheco", "Paiva", "Passos", "Peixoto",
    "Pimentel", "Pinheiro", "Pinto", "Pires", "Pontes", "Prado", "Queiroz", "Ramos",
    "Rezende", "Rios", "Rocha", "Sampaio", "Sanches", "Santana", "Siqueira", "Soares",
    "Tavares", "Torres", "Valente", "Vargas", "Vasconcelos", "Viana", "Vieira", "Xavier",
    "Acosta", "Báez", "Cabrera", "Cardozo", "Domínguez", "Giménez", "Herrera", "Mendoza",
    "Navarro", "Paredes", "Quiroga", "Ríos", "Salazar", "Valdez",
]


def _clamp_int(val: float, lo: int = 15, hi: int = 99) -> int:
    return int(max(lo, min(hi, round(val))))


def _stable_seed(text: str) -> int:
    return int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16)


def generate_coherent_rival_name(
    rng: random.Random,
    used_names: set[str],
    extra_blocked: set[str] | None = None,
) -> str:
    """Gera nome procedural plausível sem cruzar nomes reais do SPFC ou duplicar entre clubes."""
    blocked = BLOCKED_REAL_PLAYER_NAMES if not extra_blocked else (BLOCKED_REAL_PLAYER_NAMES | extra_blocked)
    for _ in range(80):
        nm = f"{rng.choice(RIVAL_FIRST_NAMES)} {rng.choice(RIVAL_LAST_NAMES)}"
        nk = _norm_name_key(nm)
        if nk not in blocked and nk not in used_names:
            used_names.add(nk)
            return nm
    # Fallback garantido com inicial do meio
    for _ in range(40):
        nm = f"{rng.choice(RIVAL_FIRST_NAMES)} {rng.choice('ABCDEFGHJLMNPRSTV')}. {rng.choice(RIVAL_LAST_NAMES)}"
        nk = _norm_name_key(nm)
        if nk not in blocked and nk not in used_names:
            used_names.add(nk)
            return nm
    nm = f"Rafael {rng.choice(RIVAL_LAST_NAMES)} Jr."
    used_names.add(_norm_name_key(nm))
    return nm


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
            if _rgb_dist(home_kit["primary"], "#F8FAFC") >= 160.0:
                away_kit = {"primary": "#F8FAFC", "secondary": "#0F172A", "text": "#0F172A"}
            else:
                away_kit = {"primary": "#1E293B", "secondary": "#FACC15", "text": "#FACC15"}
    return home_kit, away_kit


def generate_player_traits(name: str, pos: str, age: int = 25, ovr: int = 70) -> dict[str, int]:
    """Gera o vetor latente v9.0 {g, O, C, E, A, N} em [15, 99] (Série A: μ_C ≈ 56, μ_N ≈ 45)."""
    if name in SPFC_CURATED_TRAITS:
        return dict(SPFC_CURATED_TRAITS[name])
    rng = random.Random(_stable_seed(f"{name}|{pos}"))
    g_base = 50 + (ovr - 66) * 1.15 + rng.gauss(0, 12)
    o_base = (60 if pos in ("ATA", "MEI") else 52 if pos in ("LD", "LE", "VOL") else 46) + rng.gauss(0, 15)
    c_base = 56 + (min(34, age) - 24) * 0.65 + rng.gauss(0, 16)
    e_base = 55 + rng.gauss(0, 16)
    a_base = (58 if pos in ("VOL", "MEI", "GOL") else 52) + rng.gauss(0, 16)
    n_base = 45 + rng.gauss(0, 18)

    # Caudas naturais para disparar polos reais (complacente, volátil, combativo, sensível)
    roll = rng.random()
    if roll < 0.14 and pos in ("ZAG", "LD", "LE", "VOL"):
        n_base = rng.uniform(15, 22)  # 100 - N >= 78..85 (frio / complacente)
    elif roll < 0.27 and pos in ("ATA", "MEI"):
        o_base = rng.uniform(72, 92)
        c_base = rng.uniform(22, 39)
        n_base = rng.uniform(62, 84)  # talento volátil
    elif roll < 0.40 and pos in ("ZAG", "LD", "LE", "VOL"):
        a_base = rng.uniform(18, 38)
        e_base = rng.uniform(64, 86)
        g_base = min(g_base, rng.uniform(34, 54))  # combativo / bote precipitado
    elif roll < 0.50:
        c_base = rng.uniform(85, 96)  # rigor extremo / demora a desaprender esquema
    elif roll < 0.58:
        n_base = rng.uniform(68, 86)  # hipervigilante / tenso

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
        "g": _clamp_int(coach.get("tatica", 70) + rng.gauss(0, 5)),
        "O": _clamp_int(coach.get("adaptability", 60) + rng.gauss(0, 6)),
        "C": _clamp_int(coach.get("gestao_elenco", 62) + rng.gauss(0, 9)),
        "E": _clamp_int(coach.get("motivacao", 66) + rng.gauss(0, 10)),
        "A": _clamp_int(52 + rng.gauss(0, 16)),
        "N": _clamp_int(44 + rng.gauss(0, 15)),
    }


def generate_staff_traits(name: str, role_kind: str = "exec", skill: float = 65) -> dict[str, int]:
    """Gera traços latentes v9.0 [15, 99] para Diretoria, Scout, CA, Facções e Conselheiros."""
    rng = random.Random(_stable_seed(f"staff|{role_kind}|{name}"))
    rk = str(role_kind or "exec").lower()
    sk_shift = (float(skill) - 65.0) * 0.45
    if rk in ("cfo", "financas", "financeiro", "dados", "data", "compliance"):
        g = 62 + sk_shift + rng.gauss(0, 10)
        o = 50 + rng.gauss(0, 14)
        c = 60 + sk_shift * 0.5 + rng.gauss(0, 15)
        e = 46 + rng.gauss(0, 14)
        a = 48 + rng.gauss(0, 15)
        n = 44 + rng.gauss(0, 16)
    elif rk in ("politico", "conselheiro", "ca", "faccao", "faction", "juridico", "ceo"):
        g = 56 + sk_shift * 0.5 + rng.gauss(0, 12)
        o = 48 + rng.gauss(0, 15)
        c = 54 + rng.gauss(0, 15)
        e = 58 + rng.gauss(0, 15)
        a = 50 + rng.gauss(0, 20)  # maior dispersão em A conforme spec
        n = 48 + rng.gauss(0, 16)
    elif rk in ("scout", "olheiro", "tatico"):
        g = 59 + sk_shift + rng.gauss(0, 11)
        o = 60 + rng.gauss(0, 14)
        c = 58 + rng.gauss(0, 13)
        e = 50 + rng.gauss(0, 14)
        a = 54 + rng.gauss(0, 14)
        n = 45 + rng.gauss(0, 15)
    else:
        g = 55 + sk_shift + rng.gauss(0, 12)
        o = 54 + rng.gauss(0, 15)
        c = 56 + rng.gauss(0, 14)
        e = 54 + rng.gauss(0, 15)
        a = 52 + rng.gauss(0, 16)
        n = 46 + rng.gauss(0, 16)
    return {
        "g": _clamp_int(g),
        "O": _clamp_int(o),
        "C": _clamp_int(c),
        "E": _clamp_int(e),
        "A": _clamp_int(a),
        "N": _clamp_int(n),
    }


def observe_agent_profile(
    traits: dict[str, int],
    obs_months: int = 0,
    scout_k: float = 65.0,
    is_internal: bool = False,
    seed_key: str = "agent",
) -> tuple[dict[str, int], str]:
    """Aplica Fog of War (θ̂ = θ + ε) que encolhe com tempo no clube e capacidade do Scout."""
    if is_internal and obs_months >= 6:
        return {k: int(traits.get(k, 50)) for k in ("g", "O", "C", "E", "A", "N")}, "Perfil Consolidado"
    if obs_months >= 12 or (is_internal and obs_months >= 5):
        sigma = 2.0
        tag = "Perfil Consolidado"
    elif obs_months >= 3 or (is_internal and obs_months >= 1) or scout_k >= 76:
        sigma = 5.5
        tag = "Relatório Parcial"
    else:
        sigma = 10.5
        tag = "Impressão Inicial"

    rng = random.Random(_stable_seed(f"obs|{seed_key}|{tag}"))
    out = {}
    for k in ("g", "O", "C", "E", "A", "N"):
        base = float(traits.get(k, 50))
        out[k] = _clamp_int(base + rng.gauss(0, sigma))
    return out, tag


def _classify_archetype(tr: dict[str, int], context: str) -> tuple[str, str, str]:
    """Retorna (arquétipo, frase executiva, tom visual) entre os 15 arquétipos (9 futebol + 6 gestão)."""
    g = tr["g"]
    o = tr["O"]
    c = tr["C"]
    e = tr["E"]
    a = tr["A"]
    ctrl = 100 - tr["N"]  # Controle Emocional / Frieza sob Pressão

    if context == "management":
        if ctrl <= 38 and e >= 64:
            return ("Perfil Inflamável", "Reage rápido a ruídos e eleva a temperatura nas reuniões e bastidores.", "warn")
        if c >= 72 and g >= 64 and a <= 55:
            return ("Técnico de Planilha", "Prioriza processos, dados e controle rígido; pode travar decisões rápidas.", "info")
        if e >= 68 and a <= 44:
            return ("Cacique Intransigente", "Forte influência interna, mas resiste a concessões e tensiona coalizões.", "warn")
        if e >= 65 and a >= 58:
            return ("Articulador de Bastidor", "Constrói pontes com facilidade e costuma destravar votações difíceis.", "good")
        if o >= 68 and g >= 62:
            return ("Visionário de Mercado", "Propõe caminhos criativos e enxerga tendências antes da concorrência.", "good")
        return ("Escudo Institucional", "Mantém postura sóbria e protege a estabilidade administrativa do clube.", "info")

    # Futebol (9 arquétipos)
    if e >= 70 and a >= 60 and c >= 64 and ctrl >= 62:
        return ("Capitão de Vestiário", "Lidera pelo exemplo, une o grupo e sustenta o ritmo em momentos decisivos.", "good")
    if ctrl <= 38 and a <= 44 and e >= 62:
        return ("Bomba-Relógio", "Oscila emocionalmente em jogos tensos e gera atrito quando contrariado.", "warn")
    if g >= 72 and o >= 65:
        return ("Cérebro Tático", "Enxerga espaços antes da marcação e eleva a inteligência coletiva do time.", "good")
    if ctrl >= 68 and ctrl <= 84 and g >= 64 and e >= 60:
        return ("Jogador de Jogo Grande", "Mantém frieza e protagonismo em clássicos, mata-matas e decisões.", "good")
    if o >= 68 and c <= 48 and ctrl <= 52:
        return ("Talento Volátil", "Capaz de lances improváveis e decisivos, mas oscila muito entre jogos.", "warn")
    if a <= 42 and e >= 58:
        return ("Cascudo de Vestiário", "Perfil duro e competitivo; dá casca ao time, mas cobra espaço e firmeza.", "info")
    if e <= 40 and ctrl <= 44:
        return ("Reservado Sensível", "Discreto no dia a dia, precisa de respaldo em sequências de vaias e pressão.", "warn")
    if c >= 68 and c <= 84 and a >= 58:
        return ("Operário Exemplar", "Alta regularidade, cumpre funções táticas à risca e respeita o DM.", "good")
    return ("Profissional Equilibrado", "Sem extremos comportamentais; entrega resposta previsível ao comando técnico.", "info")


def _build_signals(tr: dict[str, int], context: str) -> list[dict[str, str]]:
    """Gera 2 a 3 sinais práticos observados sem jargão psicométrico."""
    g, o, c, e, a = tr["g"], tr["O"], tr["C"], tr["E"], tr["A"]
    ctrl = 100 - tr["N"]
    sigs: list[dict[str, str]] = []

    if context == "management":
        if g >= 72:
            sigs.append({"kind": "good", "text": "Antecipa cenários e cobra coerência nas decisões da presidência."})
        elif g <= 42:
            sigs.append({"kind": "warn", "text": "Tende a reagir de forma imediata sem leitura de longo prazo."})
        if c >= 84:
            sigs.append({"kind": "warn", "text": "Rigor excessivo pode burocratizar janelas rápidas de decisão."})
        elif 65 <= c <= 82:
            sigs.append({"kind": "good", "text": "Mantém disciplina de processos e controle confiável da área."})
        elif c <= 38:
            sigs.append({"kind": "warn", "text": "Baixa rotina de acompanhamento; exige supervisão mais próxima."})
        if ctrl <= 38:
            sigs.append({"kind": "warn", "text": "Alerta riscos de liquidez e vazamentos cedo, mas tensiona sob crise."})
        elif ctrl >= 85:
            sigs.append({"kind": "warn", "text": "Postura muito fria pode subestimar sinais iniciais de crise."})
        elif 65 <= ctrl <= 82:
            sigs.append({"kind": "good", "text": "Toma decisões firmes e serenas mesmo sob pressão política."})
        if e >= 68 and a <= 42:
            sigs.append({"kind": "warn", "text": "Forte articulação própria; tende a endurecer negociações internas."})
        elif a >= 78:
            sigs.append({"kind": "warn", "text": "Muito conciliador; pode ceder fácil demais em barganhas difíceis."})
        elif e >= 66 and a >= 56:
            sigs.append({"kind": "good", "text": "Facilita consensos e apoia a articulação entre setores."})
        if o >= 82:
            sigs.append({"kind": "warn", "text": "Testa modelos ousados mesmo quando o básico já resolveria."})
        if not sigs:
            sigs.append({"kind": "good", "text": "Atuação equilibrada, com previsibilidade na rotina de gestão."})
        return sigs[:3]

    # Futebol
    if g >= 74:
        sigs.append({"kind": "good", "text": "Boa leitura de passes e cobrança natural por salário compatível."})
    if c >= 85:
        sigs.append({"kind": "warn", "text": "Muito metódico; demora mais a assimilar trocas bruscas de esquema."})
    elif 65 <= c <= 82:
        sigs.append({"kind": "good", "text": "Alta regularidade de rendimento e boa resposta física ao DM."})
    elif c <= 38:
        sigs.append({"kind": "warn", "text": "Improvisa bem no caos, mas oscila e eleva risco de lesão evitável."})
    if ctrl <= 38:
        sigs.append({"kind": "warn", "text": "Sente a pressão em clássicos e jogos sob protesto da arquibancada."})
    elif ctrl >= 85:
        sigs.append({"kind": "warn", "text": "Pode entrar relaxado em jogos mais tranquilos e cochilar na marcação."})
    elif 65 <= ctrl <= 82:
        sigs.append({"kind": "good", "text": "Estável em decisões sem perder o senso de urgência em campo."})
    if e >= 68 and a <= 40:
        sigs.append({"kind": "warn", "text": "Disputa protagonismo; excesso de perfis iguais gera racha no elenco."})
    elif a <= 38:
        sigs.append({"kind": "good", "text": "Duro na dividida e firme nas negociações contratuais."})
    elif a >= 78:
        sigs.append({"kind": "good", "text": "Prioriza o passe coletivo quando vê companheiro livre."})
    if o >= 80:
        sigs.append({"kind": "warn", "text": "Busca lances ousados e cortes inesperados, assumindo mais risco."})
    if not sigs:
        sigs.append({"kind": "good", "text": "Perfil estável, adapta-se bem à rotina do CT sem gerar ruídos."})
    return sigs[:3]


def _g_tier_label(g: int) -> str:
    if g >= 80:
        return "Referência"
    if g >= 68:
        return "Forte"
    if g >= 52:
        return "Boa"
    return "Básica"


def _bipolar_zone(val: int, lo_lbl: str, mid_lbl: str, hi_lbl: str, has_opt_band: bool = False) -> str:
    if val <= 35:
        return lo_lbl
    if val >= 85:
        return hi_lbl
    if has_opt_band and 65 <= val <= 82:
        return f"{mid_lbl} (faixa ideal)"
    return mid_lbl


def build_personality_card_data(
    traits: dict[str, int],
    context: str = "football",
    obs_months: int = 12,
    scout_k: float = 70.0,
    is_internal: bool = True,
    seed_key: str = "agent",
) -> dict[str, Any]:
    """Constrói payload didático 100% em linguagem de futebol/gestão para o card 'Perfil e Comportamento'."""
    obs, confidence = observe_agent_profile(
        traits, obs_months=obs_months, scout_k=scout_k, is_internal=is_internal, seed_key=seed_key,
    )
    arch, summary, tone = _classify_archetype(obs, context)
    signals = _build_signals(obs, context)
    ctrl = 100 - obs["N"]

    if context == "management":
        axes = [
            {
                "key": "g", "label": "Visão Estratégica", "value": obs["g"], "growing": True,
                "zone_label": _g_tier_label(obs["g"]),
                "left_label": "Básica", "mid_label": "Forte", "right_label": "Referência",
                "opt_min": None, "opt_max": None,
                "note": "Escala crescente; perfis mais altos exigem coerência e remuneração compatível.",
            },
            {
                "key": "C", "label": "Rigor e Disciplina", "value": obs["C"], "growing": False,
                "zone_label": _bipolar_zone(obs["C"], "Flexível / Irregular", "Disciplinado", "Rígido / Obsessivo", True),
                "left_label": "Espontâneo", "mid_label": "Disciplinado", "right_label": "Rígido",
                "opt_min": 65, "opt_max": 82,
            },
            {
                "key": "ctrl", "label": "Frieza sob Pressão", "value": ctrl, "growing": False,
                "zone_label": _bipolar_zone(ctrl, "Tenso / Hipervigilante", "Estável", "Frio / Complacente", True),
                "left_label": "Hipervigilante", "mid_label": "Estável", "right_label": "Complacente",
                "opt_min": 65, "opt_max": 82,
            },
            {
                "key": "O", "label": "Perfil Inovador", "value": obs["O"], "growing": False,
                "zone_label": _bipolar_zone(obs["O"], "Tradicional / Pragmático", "Versátil", "Experimental / Inquieto"),
                "left_label": "Tradicional", "mid_label": "Versátil", "right_label": "Experimental",
                "opt_min": None, "opt_max": None,
            },
            {
                "key": "E", "label": "Força de Articulação", "value": obs["E"], "growing": False,
                "zone_label": _bipolar_zone(obs["E"], "Reservado / Discreto", "Comunicativo", "Dominante / Vocal"),
                "left_label": "Reservado", "mid_label": "Comunicativo", "right_label": "Dominante",
                "opt_min": None, "opt_max": None,
            },
            {
                "key": "A", "label": "Perfil Conciliador", "value": obs["A"], "growing": False,
                "zone_label": _bipolar_zone(obs["A"], "Combativo / Duro", "Cooperativo", "Conciliador / Flexível"),
                "left_label": "Combativo", "mid_label": "Cooperativo", "right_label": "Conciliador",
                "opt_min": None, "opt_max": None,
            },
        ]
    else:
        axes = [
            {
                "key": "g", "label": "Leitura de Jogo", "value": obs["g"], "growing": True,
                "zone_label": _g_tier_label(obs["g"]),
                "left_label": "Básica", "mid_label": "Forte", "right_label": "Referência",
                "opt_min": None, "opt_max": None,
                "note": "Escala crescente; atletas de leitura alta pedem salário maior e cobram coerência.",
            },
            {
                "key": "C", "label": "Profissionalismo", "value": obs["C"], "growing": False,
                "zone_label": _bipolar_zone(obs["C"], "Espontâneo / Irregular", "Disciplinado", "Rígido / Obsessivo", True),
                "left_label": "Espontâneo", "mid_label": "Disciplinado", "right_label": "Rígido",
                "opt_min": 65, "opt_max": 82,
            },
            {
                "key": "ctrl", "label": "Controle Emocional", "value": ctrl, "growing": False,
                "zone_label": _bipolar_zone(ctrl, "Tenso / Hipervigilante", "Estável", "Frio / Complacente", True),
                "left_label": "Hipervigilante", "mid_label": "Estável", "right_label": "Complacente",
                "opt_min": 65, "opt_max": 82,
            },
            {
                "key": "O", "label": "Adaptabilidade", "value": obs["O"], "growing": False,
                "zone_label": _bipolar_zone(obs["O"], "Tradicional / Pragmático", "Versátil", "Experimental / Inquieto"),
                "left_label": "Pragmático", "mid_label": "Versátil", "right_label": "Experimental",
                "opt_min": None, "opt_max": None,
            },
            {
                "key": "E", "label": "Presença de Vestiário", "value": obs["E"], "growing": False,
                "zone_label": _bipolar_zone(obs["E"], "Reservado / Discreto", "Comunicativo", "Dominante / Vocal"),
                "left_label": "Reservado", "mid_label": "Comunicativo", "right_label": "Dominante",
                "opt_min": None, "opt_max": None,
            },
            {
                "key": "A", "label": "Espírito Coletivo", "value": obs["A"], "growing": False,
                "zone_label": _bipolar_zone(obs["A"], "Combativo / Duro", "Cooperativo", "Conciliador / Flexível"),
                "left_label": "Combativo", "mid_label": "Cooperativo", "right_label": "Conciliador",
                "opt_min": None, "opt_max": None,
            },
        ]

    return {
        "archetype": arch,
        "summary": summary,
        "tone": tone,
        "confidence": confidence,
        "context": context,
        "signals": signals,
        "axes": axes,
    }


def compute_player_match_ovr_delta(
    traits: dict[str, int] | None,
    match_pressure: float,
    rng: random.Random | None = None,
) -> dict[str, float]:
    """Fórmula v9.0 curvilinear/bipolar de impacto do perfil sobre o OVR efetivo em campo."""
    if not traits:
        return {"press": 0.0, "complacency": 0.0, "vol": 0.0, "sigma": 1.6, "total": 0.0}
    zg = (float(traits.get("g", 55)) - 50.0) / 10.0
    zc = (float(traits.get("C", 56)) - 50.0) / 10.0
    ze = (float(traits.get("E", 55)) - 50.0) / 10.0
    zn = (float(traits.get("N", 45)) - 50.0) / 10.0
    ctrl = 100.0 - float(traits.get("N", 45))

    pm = max(0.0, min(1.0, float(match_pressure)))
    delta_press = max(-3.5, min(2.5, pm * (-1.1 * zn + 0.5 * ze + 0.4 * zg)))
    comp_pen = 0.0
    if pm < 0.35 and ctrl >= 85.0:
        comp_pen = 1.2 + min(0.8, (ctrl - 85.0) * 0.057)
    sigma = max(0.6, min(4.2, 2.0 - 0.45 * zc + 0.40 * zn))
    eps = rng.gauss(0.0, sigma) if rng is not None else 0.0
    # Efeito líquido esperado (sem ruído diário) ou com ruído quando rng é passado
    total = delta_press - comp_pen + eps
    return {
        "press": round(delta_press, 3),
        "complacency": round(comp_pen, 3),
        "vol": round(eps, 3),
        "sigma": round(sigma, 3),
        "total": round(total, 3),
    }


def check_locker_room_clash(lineup: list[dict]) -> dict[str, Any]:
    """Detecta racha de vestiário se > 3 titulares tiverem E > 65 e A < 40 simultaneamente."""
    clashing = []
    for p in (lineup or [])[:11]:
        tr = p.get("traits") or {}
        if int(tr.get("E", 50)) > 65 and int(tr.get("A", 50)) < 40:
            clashing.append(p.get("name", "Atleta"))
    has_clash = len(clashing) > 3
    return {
        "clash": has_clash,
        "count": len(clashing),
        "names": clashing,
        "morale_penalty": -3.0 if has_clash else 0.0,
        "tactical_penalty": -1.2 if has_clash else 0.0,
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


def _has_full_traits(obj: Any) -> bool:
    if not isinstance(obj, dict):
        return False
    tr = obj.get("traits")
    return isinstance(tr, dict) and all(k in tr for k in ("g", "O", "C", "E", "A", "N"))


def ensure_psychometrics_v9(state: dict) -> None:
    """Migra/garante traços psicométricos v9.0 em TODOS os personagens + numeração única."""
    fb = state.setdefault("football", {})
    fb.setdefault("season_goal_replays", [])
    fb.setdefault("custom_rival_squads", {})
    used_nums: set[int] = set()

    for p in fb.get("squad", []):
        if not _has_full_traits(p):
            p["traits"] = generate_player_traits(p.get("name", ""), p.get("pos", "MEI"), int(p.get("age", 25)), int(p.get("ovr", 70)))
        p.setdefault("obs_months", 12 if int(p.get("months_at_club", 12)) >= 6 else int(p.get("months_at_club", 6)))
        if p.get("name") in SPFC_CURATED_NUMBERS and not p.get("shirt_number"):
            num = SPFC_CURATED_NUMBERS[p["name"]]
            if num not in used_nums:
                p["shirt_number"] = num
                used_nums.add(num)
        elif isinstance(p.get("shirt_number"), int) and p["shirt_number"] not in used_nums:
            used_nums.add(p["shirt_number"])
    for p in fb.get("squad", []):
        if not isinstance(p.get("shirt_number"), int):
            p["shirt_number"] = assign_shirt_number(p, used_nums)
    seen_final: set[int] = set()
    for p in fb.get("squad", []):
        sn = p.get("shirt_number")
        if not isinstance(sn, int) or sn in seen_final:
            p["shirt_number"] = assign_shirt_number({**p, "shirt_number": None}, seen_final)
        else:
            seen_final.add(sn)

    for y in fb.get("cotia_academy", []):
        if not _has_full_traits(y):
            y["traits"] = generate_player_traits(y.get("name", ""), y.get("pos", "MEI"), int(y.get("age", 18)), int(y.get("ovr", 60)))
        y.setdefault("obs_months", 14)

    coach = fb.get("coach")
    if isinstance(coach, dict):
        if not _has_full_traits(coach):
            coach["traits"] = generate_coach_traits(coach)
        coach.setdefault("obs_months", 8)
    for cm in fb.get("coach_market", []):
        if isinstance(cm, dict):
            if not _has_full_traits(cm):
                cm["traits"] = generate_coach_traits(cm)
            cm.setdefault("obs_months", 1 if cm.get("club") else 2)

    # Scout: alvos, oportunidades, equipe e candidatos
    sc = fb.get("scout") or {}
    for target_list_key in ("report", "opportunities"):
        for t in sc.get(target_list_key, []) or []:
            if isinstance(t, dict):
                if not _has_full_traits(t):
                    t["traits"] = generate_player_traits(t.get("name", ""), t.get("pos", "MEI"), int(t.get("age", 24)), int(t.get("ovr", 70)))
                t.setdefault("obs_months", 2 if target_list_key == "report" else 0)
    for st_list_key in ("staff", "candidates"):
        for m in sc.get(st_list_key, []) or []:
            if isinstance(m, dict):
                rk = "dados" if "dado" in str(m.get("role", "")).lower() else "scout"
                if not _has_full_traits(m):
                    m["traits"] = generate_staff_traits(m.get("name", ""), rk, float(m.get("skill", 68)))
                m.setdefault("obs_months", 10 if st_list_key == "staff" else 1)

    # Política: executivos, candidatos, CA, facções e todos os 260 conselheiros
    pol = state.get("politics") or {}
    for ex_list_key in ("executives", "exec_candidates"):
        for ex in pol.get(ex_list_key, []) or []:
            if isinstance(ex, dict):
                role_s = str(ex.get("role", "exec")).lower()
                rk = "cfo" if role_s in ("financas", "financeiro", "cfo", "compliance") else role_s
                if not _has_full_traits(ex):
                    ex["traits"] = generate_staff_traits(ex.get("name", ""), rk, float(ex.get("skill", 66)))
                ex.setdefault("obs_months", 10 if ex_list_key == "executives" else 1)
    for m in pol.get("ca_members", []) or []:
        if isinstance(m, dict):
            if not _has_full_traits(m):
                m["traits"] = generate_staff_traits(m.get("name", ""), "ca", float(m.get("rigor", 62)))
            m.setdefault("obs_months", 14)
    for fac in pol.get("factions", []) or []:
        if isinstance(fac, dict):
            if not _has_full_traits(fac):
                fac["traits"] = generate_staff_traits(fac.get("leader", fac.get("name", "")), "faccao", 62)
            fac.setdefault("obs_months", 14)
    for col in pol.get("councilors", []) or []:
        if isinstance(col, dict):
            if not _has_full_traits(col):
                col["traits"] = generate_staff_traits(col.get("name", f"Cons {col.get('id', 0)}"), "conselheiro", 58)
            col.setdefault("obs_months", 6 if col.get("role", "") != "Conselheiro" else 3)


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
    """Constrói 11 titulares determinísticos do adversário (respeitando elencos importados e sem nomes cruzados)."""
    style = str(opp_club.get("style", "equilibrado"))
    form = formation or _pick_opp_formation(style)
    slots = data.FORMATIONS.get(form, data.FORMATIONS["4-2-3-1"])
    base_ovr = int(round(float(opp_club.get("overall", 68))))
    rng = random.Random(_stable_seed(f"xi|{opp_name}|{form}"))

    custom_list = list(opp_club.get("custom_squad") or [])
    key_pool = custom_list if custom_list else list(opp_club.get("key_players", []))
    used_names: set[str] = set()
    used_nums: set[int] = set()
    players: list[dict] = []

    for idx, sl in enumerate(slots):
        chosen_kp = next(
            (kp for kp in key_pool if kp.get("pos") == sl and _norm_name_key(kp.get("name", "")) not in used_names),
            None,
        )
        if chosen_kp:
            nm = str(chosen_kp["name"])
            ovr = int(chosen_kp.get("ovr", base_ovr))
            age = int(chosen_kp.get("age", rng.randint(21, 32)))
            used_names.add(_norm_name_key(nm))
        else:
            nm = generate_coherent_rival_name(rng, used_names)
            ovr = int(max(50, min(88, base_ovr + rng.randint(-4, 4))))
            age = rng.randint(19, 34)
        num = idx + 1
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
        tr = (chosen_kp.get("traits") if (chosen_kp and isinstance(chosen_kp.get("traits"), dict))
              else generate_player_traits(nm, sl, age, ovr))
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
