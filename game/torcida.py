"""Módulo Torcida, Lideranças e Fator Casa Dinâmico (v8.2).

Integra sistemicamente:
- Termômetro de Confiança da Torcida (0–100) com tendência recente;
- 4 Perfis de Torcida (Fiéis/Arquibancada, Exigentes/Resultadistas, Casuais/Mídia, Sócios-Torcedores);
- Expectativas por competição, avaliação dos últimos 5 jogos e política de ingressos (Popular | Padrão | Alto);
- Impacto direto em: lotação do MorumBIS, Sócio-Torcedor, Fator Casa em campo (positivo ou NEGATIVO em crise),
  comentários na Rede Social (@SaoPauloFC) e pilar Confiança do Rating Comercial;
- Lideranças de Torcida (organizadas/sócios): procuram o presidente com cobranças/reconhecimentos e exigem
  decisão real (Dialogar, Atender demanda, Enfrentar publicamente).
"""

from __future__ import annotations

import random
from typing import Any


TICKET_POLICIES = {
    "popular": {"label": "Popular (Ingresso Acessível)", "price_mult": 0.80, "att_mult": 1.14, "fan_delta": +1},
    "padrao": {"label": "Padrão (Equilíbrio MorumBIS)", "price_mult": 1.00, "att_mult": 1.00, "fan_delta": 0},
    "alto": {"label": "Alto (Foco em Renda Máxima)", "price_mult": 1.24, "att_mult": 0.86, "fan_delta": -1},
}


def create_initial_torcida() -> dict[str, Any]:
    return {
        "trust": 58,                  # 0..100 (espelha e refina state["metrics"]["torcida"])
        "prev_trust": 58,
        "trend": 0,                   # variação recente
        "ticket_policy": "padrao",    # "popular" | "padrao" | "alto"
        "profiles": {
            "fieis": {"label": "Fiéis / Arquibancada", "share": 34, "mood": 64},
            "exigentes": {"label": "Exigentes / Resultadistas", "share": 28, "mood": 52},
            "casuais": {"label": "Casuais / Mídia", "share": 20, "mood": 56},
            "socios": {"label": "Sócios-Torcedores", "share": 18, "mood": 61},
        },
        "last_5_eval": "Início de temporada com expectativa moderada.",
        "active_demand": None,        # {id, leader, group, title, body, trigger_reason, date}
        "demand_cooldown_days": 0,
        "history": [],
    }


def ensure_torcida_v82(state: dict) -> dict:
    tor = state.setdefault("torcida_state", create_initial_torcida())
    base_t = int(state.get("metrics", {}).get("torcida", 58))
    tor.setdefault("trust", base_t)
    tor.setdefault("prev_trust", tor["trust"])
    tor.setdefault("trend", 0)
    tor.setdefault("ticket_policy", "padrao")
    tor.setdefault("profiles", create_initial_torcida()["profiles"])
    tor.setdefault("last_5_eval", "Temporada em andamento.")
    tor.setdefault("active_demand", None)
    tor.setdefault("demand_cooldown_days", 0)
    tor.setdefault("history", [])
    return tor


def compute_home_factor_mod(state: dict) -> tuple[float, str]:
    """Calcula o Fator Casa dinâmico (pode ser POSITIVO ou NEGATIVO conforme clima da torcida e ocupação)."""
    tor = ensure_torcida_v82(state)
    trust = int(state.get("metrics", {}).get("torcida", tor["trust"]))
    com = state.get("commercial", {})
    alt_stad = int(com.get("next_home_alt_stadium", 0)) > 0

    infra = state.get("infrastructure") or {}
    mor = (infra.get("assets") or {}).get("morumbis", {})
    cap = int(mor.get("capacity", 66795))
    avg_att = int(state.get("football", {}).get("attendance_total", 0) / max(1, state.get("football", {}).get("home_matches", 1))) if state.get("football", {}).get("home_matches", 0) else 44200
    occ_pct = min(100.0, (avg_att / max(1, cap)) * 100.0)

    if alt_stad:
        return 0.85, "Mando alternativo (show no MorumBIS)"

    # Clima severo de crise: arquibancada hostil/vaias transformam o Fator Casa em NEGATIVO!
    if trust < 30:
        mod = round(-1.10 - (30 - trust) * 0.05, 2)
        return mod, f"Clima hostil / protestos no MorumBIS (Torcida {trust}/100)"
    if trust < 42:
        mod = round(-0.25 + (trust - 30) * 0.04, 2)
        return mod, f"MorumBIS tenso e impaciente (Torcida {trust}/100)"

    base_h = 1.35 + (trust - 42) * 0.022 + max(0.0, (occ_pct - 55.0) * 0.015)
    pol = TICKET_POLICIES.get(tor.get("ticket_policy", "padrao"), TICKET_POLICIES["padrao"])
    if pol["att_mult"] > 1.05:
        base_h += 0.15
    elif pol["att_mult"] < 0.92:
        base_h -= 0.15
    mod = round(max(-1.8, min(3.1, base_h)), 2)
    lbl = "Caldeirão Tricolor" if mod >= 2.25 else ("Mando Favorável" if mod >= 1.3 else "MorumBIS Neutro")
    return mod, f"{lbl} ({occ_pct:.0f}% ocupação)"


def update_torcida_after_match(state: dict, res: str, is_derby: bool, is_home: bool) -> None:
    """Atualiza termômetro da Torcida, os 4 perfis e avalia últimos 5 jogos."""
    tor = ensure_torcida_v82(state)
    fb = state["football"]
    cur_t = int(state["metrics"]["torcida"])
    tor["prev_trust"] = cur_t

    d = 0
    if res == "W":
        d = 3 if is_derby else 2
    elif res == "D":
        d = 0 if not is_home else -1
    else:
        d = -5 if is_derby else -3

    new_t = max(5, min(100, cur_t + d))
    state["metrics"]["torcida"] = new_t
    tor["trust"] = new_t
    tor["trend"] = new_t - tor["prev_trust"]

    # Atualiza humor dos 4 perfis com sensibilidades distintas
    profs = tor["profiles"]
    profs["fieis"]["mood"] = max(15, min(98, int(profs["fieis"]["mood"] + (2 if res == "W" else (-2 if res == "L" else 0)))))
    profs["exigentes"]["mood"] = max(5, min(98, int(profs["exigentes"]["mood"] + (4 if res == "W" else (-6 if res == "L" else -2)))))
    profs["casuais"]["mood"] = max(10, min(98, int(profs["casuais"]["mood"] + (3 if (res == "W" and is_derby) else (1 if res == "W" else -3)))))
    profs["socios"]["mood"] = max(10, min(98, int(round(new_t * 0.85 + state["metrics"].get("associados", 60) * 0.15))))

    # Avaliação dos últimos 5 jogos
    hist = fb.get("history", [])[:5]
    if hist:
        w = sum(1 for h in hist if h.get("res") == "W")
        dr = sum(1 for h in hist if h.get("res") == "D")
        lo = sum(1 for h in hist if h.get("res") == "L")
        if w >= 4:
            tor["last_5_eval"] = f"Excelente momento ({w}V-{dr}E-{lo}D): arquibancada embalada e alta procura por ingressos."
        elif w >= 2 and lo <= 1:
            tor["last_5_eval"] = f"Campanha sólida nos últimos 5 jogos ({w}V-{dr}E-{lo}D): torcida apoia o trabalho."
        elif lo >= 3:
            tor["last_5_eval"] = f"Sinal vermelho ({w}V-{dr}E-{lo}D): cobrança forte das organizadas e vaias no MorumBIS."
        else:
            tor["last_5_eval"] = f"Oscilação recente ({w}V-{dr}E-{lo}D): torcida exige mais regularidade."

    # Impacto sistêmico leve em Sócio-Torcedor e Confiança do RC
    st_obj = state["finance"]["socio_torcedor"]
    if new_t >= 72 and res == "W":
        st_obj["membros"] = min(135000, st_obj["membros"] + random.randint(180, 450))
    elif new_t < 38 and res == "L":
        st_obj["membros"] = max(32000, st_obj["membros"] - random.randint(250, 650))


def maybe_trigger_fan_leader_demand(state: dict, trigger_reason: str = "") -> dict | None:
    """Dispara procura de Liderança de Torcida em crises, derrotas em clássicos ou ingresso caro."""
    tor = ensure_torcida_v82(state)
    if tor.get("active_demand"):
        return None
    if int(tor.get("demand_cooldown_days", 0)) > 0:
        return None

    trust = int(state["metrics"]["torcida"])
    losses = int(state["football"].get("consecutive_losses", 0))
    expensive = tor.get("ticket_policy") == "alto"
    should = (
        trigger_reason != ""
        or (trust < 42 and random.random() < 0.25)
        or (losses >= 2 and random.random() < 0.30)
        or (expensive and random.random() < 0.14)
        or (trust >= 78 and random.random() < 0.10)
    )
    if not should:
        return None

    if trust >= 75 and losses == 0:
        dem = {
            "id": f"fan_{state['date']}_{random.randint(10,99)}",
            "leader": "Representante da Arquibancada Sul",
            "group": "Movimento Popular Tricolor",
            "tone": "elogio",
            "title": "Reconhecimento da Arquibancada & Pedido de Setor Popular",
            "body": (
                "Presidente, a torcida reconhece o momento competitivo no MorumBIS! "
                "Lideranças pedem a manutenção de ingressos acessíveis nos jogos de menor apelo para lotar o estádio."
            ),
            "date": state["date"],
        }
    elif expensive:
        dem = {
            "id": f"fan_{state['date']}_{random.randint(10,99)}",
            "leader": "Frente de Sócios & Organizadas",
            "group": "Coalizão Arquibancada",
            "tone": "cobranca",
            "title": "Protesto contra Preço Alto dos Ingressos no MorumBIS",
            "body": (
                "Os valores atuais afastaram o torcedor comum da arquibancada e já derrubam a ocupação. "
                "Exigimos revisão da política de ingressos antes do próximo jogo em casa!"
            ),
            "date": state["date"],
        }
    else:
        reason_txt = trigger_reason or f"sequência recente ({losses} derrotas seguidas • confiança {trust}/100)"
        dem = {
            "id": f"fan_{state['date']}_{random.randint(10,99)}",
            "leader": "Liderança das Organizadas & Sócios",
            "group": "Conselho da Torcida",
            "tone": "critica",
            "title": "Reunião de Cobrança da Torcida no Portão Principal",
            "body": (
                f"Presidente, o clima esquentou após {reason_txt}. "
                "As lideranças pedem postura firme no futebol, entrega em campo e respeito ao torcedor que paga ingresso."
            ),
            "date": state["date"],
        }

    tor["active_demand"] = dem
    tor["demand_cooldown_days"] = 32
    return dem


def respond_fan_leader_demand(state: dict, mode: str) -> tuple[bool, str]:
    """Responde às lideranças de torcida: 'dialogar', 'atender' ou 'enfrentar'."""
    from . import commercial as _com

    tor = ensure_torcida_v82(state)
    dem = tor.get("active_demand")
    if not dem:
        return False, "Nenhuma demanda ativa de lideranças da torcida."

    if mode == "dialogar":
        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 4)
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 1)
        note = f"Diálogo aberto com {dem['leader']}: clima no estádio aliviado (+4 Torcida, +1 Governança)."
    elif mode == "atender":
        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 7)
        state["metrics"]["governanca"] = max(5, state["metrics"]["governanca"] - 2)
        if tor.get("ticket_policy") == "alto":
            tor["ticket_policy"] = "padrao"
        note = f"Demanda atendida junto a {dem['leader']} (+7 Torcida, -2 Governança por concessão direta)."
    else:
        # Enfrentar publicamente: preserva Governança/autoridade, mas tensiona arquibancada
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 3)
        state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 4)
        _com.apply_trust_shock(state, +0.6)
        note = f"Posicionamento firme da Presidência frente a {dem['leader']} (+3 Governança, -4 Torcida)."

    tor["trust"] = state["metrics"]["torcida"]
    tor.setdefault("history", []).insert(0, {
        "date": state["date"],
        "title": dem["title"],
        "mode": mode,
        "result": note,
    })
    tor["history"] = tor["history"][:12]
    tor["active_demand"] = None
    return True, note


def set_ticket_policy(state: dict, policy: str) -> tuple[bool, str]:
    if policy not in TICKET_POLICIES:
        return False, "Política de ingressos inválida."
    tor = ensure_torcida_v82(state)
    old = tor.get("ticket_policy", "padrao")
    if old == policy:
        return True, f"Política mantida: {TICKET_POLICIES[policy]['label']}."
    tor["ticket_policy"] = policy
    delta = TICKET_POLICIES[policy]["fan_delta"] - TICKET_POLICIES.get(old, {}).get("fan_delta", 0)
    if delta:
        state["metrics"]["torcida"] = max(5, min(100, state["metrics"]["torcida"] + delta * 3))
        tor["trust"] = state["metrics"]["torcida"]
    return True, f"Política de ingressos alterada para: {TICKET_POLICIES[policy]['label']}."


def build_torcida_view_data(state: dict) -> dict:
    tor = ensure_torcida_v82(state)
    hf_val, hf_lbl = compute_home_factor_mod(state)
    fb = state["football"]
    targets = state["finance"].get("budget_targets") or {}
    return {
        "trust": int(state["metrics"]["torcida"]),
        "trend": int(tor.get("trend", 0)),
        "ticket_policy": tor.get("ticket_policy", "padrao"),
        "ticket_policies": TICKET_POLICIES,
        "profiles": list(tor.get("profiles", {}).values()),
        "last_5_eval": tor.get("last_5_eval", ""),
        "home_factor_mod": hf_val,
        "home_factor_label": hf_lbl,
        "active_demand": tor.get("active_demand"),
        "history": tor.get("history", [])[:6],
        "expectations": {
            "paulistao": targets.get("paulistao_label", "Semifinal"),
            "brasileirao": targets.get("brasileirao_label", "G6 (Libertadores)"),
            "copa_brasil": targets.get("copa_brasil_label", "Quartas de Final"),
            "continental": targets.get("continental_label", "Oitavas de Final"),
        },
        "socio_membros": state["finance"]["socio_torcedor"]["membros"],
        "avg_attendance": int(fb.get("attendance_total", 0) / max(1, fb.get("home_matches", 1))) if fb.get("home_matches", 0) else 44200,
    }
