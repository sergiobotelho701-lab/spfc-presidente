"""Motor de Eventos de Gabinete (Dilemas Estratégicos v6 — São Paulo FC).

Responsável por:
- Avaliar gatilhos de estado (ILC, dívida, derrotas consecutivas, show próximo, oposição no CD, mês, cooldown);
- Disparar 1 a 2 dilemas por mês (ou imediatamente sob gatilho de crise);
- Aplicar efeitos multidimensionais (caixa, custo mensal, Confiança Geral, Relevância, Governança,
  apoio do CD e blocos específicos, moral do elenco, relação com técnico, atraso salarial e gramado);
- Agendar e processar consequências atrasadas (delayedConsequence) com probabilidade configurável;
- Controlar prazo (urgencyDays) e penalidade automática por expiração sem resposta.
"""

from copy import deepcopy
from datetime import date, timedelta
import random

from . import finance, politics
from .cabinet_events_catalog import CABINET_EVENTS_CATALOG


def _parse_date(iso: str) -> date:
    y, m, d = [int(x) for x in iso.split("-")]
    return date(y, m, d)


def _month_index(iso: str) -> int:
    y, m, _ = [int(x) for x in iso.split("-")]
    return y * 12 + (m - 1)


def create_initial_cabinet_state() -> dict:
    return {
        "active": None,
        "pending_queue": [],       # fila para semanas de alta pressão (2 a 3 decisões na mesma janela)
        "history": [],
        "cooldowns": {},           # event_id -> month_index até quando está em cooldown
        "delayed_queue": [],       # consequências futuras agendadas
        "triggered_this_month": 0,
        "month_key": "2027-01",
        "days_since_last": 8,
        "pressure_regime": "normal",   # "calmaria" | "normal" | "alta_pressao"
        "regime_days_left": 14,
    }


def _council_opposition_pct(state: dict) -> float:
    councilors = state.get("politics", {}).get("councilors", [])
    if not councilors:
        return 25.0
    opposed = sum(1 for c in councilors if float(c.get("support", 50.0)) < 45.0)
    return round((opposed / len(councilors)) * 100.0, 1)


def _has_state_crisis_trigger(ev: dict) -> bool:
    tr = ev.get("trigger", {})
    return any(
        tr.get(k) is not None
        for k in ("maxILC", "minConsecutiveLosses", "hasUpcomingShow", "minCouncilOppositionPct")
    )


def evaluate_trigger(state: dict, event: dict) -> bool:
    """Verifica todas as condições do EventTriggerCondition para o estado atual."""
    tr = event.get("trigger", {})
    cab = state.setdefault("cabinet", create_initial_cabinet_state())
    cur_date = state["date"]
    cur_m_idx = _month_index(cur_date)
    month = int(cur_date.split("-")[1])

    cd_until = cab.get("cooldowns", {}).get(event["id"], -1)
    if cur_m_idx < cd_until:
        return False
    # Evita duplicar evento já na fila
    queued_ids = {q["id"] for q in cab.get("pending_queue", [])}
    if event["id"] in queued_ids:
        return False

    if tr.get("minMonth") is not None and month < int(tr["minMonth"]):
        return False
    if tr.get("maxMonth") is not None and month > int(tr["maxMonth"]):
        return False

    if tr.get("maxILC") is not None:
        ilc_val = finance.compute_ilc(state["finance"])["ilc"]
        if ilc_val >= float(tr["maxILC"]):
            return False

    if tr.get("minDebtMillions") is not None:
        if finance.total_debt(state["finance"]) < float(tr["minDebtMillions"]):
            return False

    if tr.get("minConsecutiveLosses") is not None:
        losses = int(state["football"].get("consecutive_losses", 0))
        if losses < int(tr["minConsecutiveLosses"]):
            return False

    if tr.get("hasUpcomingShow"):
        has_show = (
            int(state.get("commercial", {}).get("next_home_alt_stadium", 0)) > 0
            or int(state["football"].get("pitch_condition", 88)) <= 76
        )
        if not has_show:
            return False

    if tr.get("minCouncilOppositionPct") is not None:
        if _council_opposition_pct(state) < float(tr["minCouncilOppositionPct"]):
            return False

    return True


def _activate_event(state: dict, ev: dict) -> dict:
    cab = state.setdefault("cabinet", create_initial_cabinet_state())
    active = deepcopy(ev)
    active["created_date"] = state["date"]
    active["days_left"] = int(ev.get("urgencyDays", 5))
    active["deferred"] = False
    cab["active"] = active
    cab["triggered_this_month"] = int(cab.get("triggered_this_month", 0)) + 1
    cab["days_since_last"] = 0
    return active


def _update_pressure_regime(state: dict) -> str:
    """Alterna organicamente entre períodos de calmaria (sem crises) e janelas de alta pressão (2–3 decisões)."""
    cab = state.setdefault("cabinet", create_initial_cabinet_state())
    cab.setdefault("pressure_regime", "normal")
    cab.setdefault("regime_days_left", 14)

    ilc_val = finance.compute_ilc(state["finance"])["ilc"]
    losses = int(state["football"].get("consecutive_losses", 0))
    opp_pct = _council_opposition_pct(state)
    month = int(state["date"].split("-")[1])

    # Gatilhos reais de crise empurram imediatamente para janela de alta pressão!
    acute_stress = (ilc_val < 0.42) or (losses >= 2) or (opp_pct >= 46.0) or (month == 11 and state["finance"]["budget_window"].get("open"))
    if acute_stress and cab["pressure_regime"] != "alta_pressao":
        cab["pressure_regime"] = "alta_pressao"
        cab["regime_days_left"] = random.randint(8, 14)
        return "alta_pressao"

    cab["regime_days_left"] = int(cab.get("regime_days_left", 10)) - 1
    if cab["regime_days_left"] <= 0:
        cur = cab["pressure_regime"]
        if cur == "alta_pressao":
            # Após tempestade, vem período orgânico de calmaria!
            cab["pressure_regime"] = "calmaria"
            cab["regime_days_left"] = random.randint(18, 28)
        elif cur == "calmaria":
            cab["pressure_regime"] = random.choices(["normal", "alta_pressao"], weights=[68, 32], k=1)[0]
            cab["regime_days_left"] = random.randint(10, 18) if cab["pressure_regime"] == "normal" else random.randint(7, 12)
        else:
            cab["pressure_regime"] = random.choices(["calmaria", "alta_pressao", "normal"], weights=[45, 35, 20], k=1)[0]
            cab["regime_days_left"] = random.randint(16, 26) if cab["pressure_regime"] == "calmaria" else random.randint(8, 13)
    return cab["pressure_regime"]


def maybe_trigger_cabinet_event(state: dict) -> dict | None:
    """Ritmo orgânico v7:
       - Períodos de calmaria: quase zero interrupções (apenas crise extrema real);
       - Janelas de alta pressão: pode enfileirar 2 a 3 decisões na mesma semana crítica!
    """
    cab = state.setdefault("cabinet", create_initial_cabinet_state())
    cab.setdefault("pending_queue", [])
    if state.get("active_event") is not None or state.get("game_over"):
        return None

    # Se já há evento na fila de alta pressão e nenhum ativo no momento, promove o próximo!
    if cab.get("active") is None and cab["pending_queue"]:
        nxt = cab["pending_queue"].pop(0)
        return _activate_event(state, nxt)

    if cab.get("active") is not None:
        return None

    mkey = state["date"][:7]
    if cab.get("month_key") != mkey:
        cab["month_key"] = mkey
        cab["triggered_this_month"] = 0

    cab["days_since_last"] = int(cab.get("days_since_last", 0)) + 1
    regime = _update_pressure_regime(state)

    eligible = [ev for ev in CABINET_EVENTS_CATALOG if evaluate_trigger(state, ev)]
    if not eligible:
        return None
    crisis_cands = [ev for ev in eligible if _has_state_crisis_trigger(ev)]

    # 1. Período de CALMARIA: respira sem crises triviais
    if regime == "calmaria":
        if cab["days_since_last"] < 24 or int(cab.get("triggered_this_month", 0)) >= 1:
            return None
        if random.random() > 0.02:
            return None
        weights = [max(1, int(ev["trigger"].get("randomWeight", 10))) for ev in eligible]
        return _activate_event(state, random.choices(eligible, weights=weights, k=1)[0])

    # 2. Janela de ALTA PRESSÃO: 2 decisões em semanas críticas, sem spam mensal
    if regime == "alta_pressao":
        if int(cab.get("triggered_this_month", 0)) >= 2 or cab["days_since_last"] < 11:
            return None
        prob = 0.22 if crisis_cands else 0.14
        if random.random() > prob:
            return None
        pool = crisis_cands if (crisis_cands and random.random() < 0.65) else eligible
        weights = [max(1, int(ev["trigger"].get("randomWeight", 10))) for ev in pool]
        first_ev = random.choices(pool, weights=weights, k=1)[0]
        others = [ev for ev in eligible if ev["id"] != first_ev["id"]]
        if others and len(cab["pending_queue"]) < 1 and random.random() < 0.35:
            w2 = [max(1, int(ev["trigger"].get("randomWeight", 10))) for ev in others]
            cab["pending_queue"].append(deepcopy(random.choices(others, weights=w2, k=1)[0]))
        return _activate_event(state, first_ev)

    # 3. Regime NORMAL: cadência moderada (~18–22 dias entre eventos)
    if cab["days_since_last"] < 18 or int(cab.get("triggered_this_month", 0)) >= 1:
        return None
    day_of_month = int(state["date"].split("-")[2])
    prob = 0.09 if day_of_month < 20 else 0.15
    if random.random() > prob:
        return None
    weights = [max(1, int(ev["trigger"].get("randomWeight", 10))) for ev in eligible]
    return _activate_event(state, random.choices(eligible, weights=weights, k=1)[0])


def apply_event_effects(state: dict, effects: dict) -> list[str]:
    """Aplica todos os campos do contrato EventEffects ao estado real do clube."""
    fin = state["finance"]
    com = state["commercial"]
    met = state["metrics"]
    fb = state["football"]
    notes: list[str] = []

    cash_d = float(effects.get("cashDeltaMillions", 0.0) or 0.0)
    if cash_d != 0.0:
        fin["cash"] = round(fin["cash"] + cash_d, 2)
        if cash_d > 0:
            fin["cf_ytd"]["entradas_recorrentes"] = round(fin["cf_ytd"].get("entradas_recorrentes", 0.0) + cash_d, 2)
            fin["dre_ytd"]["patrocinios_comercial"] = round(fin["dre_ytd"].get("patrocinios_comercial", 0.0) + cash_d, 2)
        else:
            fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"].get("saidas_operacional", 0.0) + abs(cash_d), 2)
            fin["dre_ytd"]["admin_compliance"] = round(fin["dre_ytd"].get("admin_compliance", 0.0) + abs(cash_d), 2)
        notes.append(f"Caixa {cash_d:+.1f} mi")

    mc_d = float(effects.get("monthlyCostDeltaMillions", 0.0) or 0.0)
    if mc_d != 0.0:
        fin["cabinet_monthly_cost_delta"] = round(
            max(-4.0, min(6.0, float(fin.get("cabinet_monthly_cost_delta", 0.0)) + mc_d)), 2
        )
        notes.append(f"Custo mensal {mc_d:+.1f} mi/mês")

    trust_d = float(effects.get("trustDelta", 0.0) or 0.0)
    if trust_d != 0.0:
        from . import commercial as _com
        # Ajuste P0: teto anual de ganho positivo de confiança via Eventos de Gabinete (+5,5 pts/ano)
        yr_key = str(state.get("season", 2027))
        cab = state.setdefault("cabinet", {})
        ytd_map = cab.setdefault("trust_gain_ytd", {})
        if trust_d > 0:
            used = float(ytd_map.get(yr_key, 0.0))
            rem = max(0.0, 5.5 - used)
            capped_d = min(trust_d * 0.45, rem)
            if capped_d > 0.05:
                eff_t = _com.apply_trust_shock(state, capped_d)
                ytd_map[yr_key] = round(used + abs(eff_t), 2)
                notes.append(f"Confiança Geral {eff_t:+.1f}")
        else:
            eff_t = _com.apply_trust_shock(state, trust_d)
            notes.append(f"Confiança Geral {eff_t:+.1f}")

    rel_d = float(effects.get("relevanceDelta", 0.0) or 0.0)
    if rel_d != 0.0:
        com["relevancia_nacional"] = round(
            max(45.0, min(100.0, float(com.get("relevancia_nacional", 88.0)) + rel_d)), 1
        )
        # Repercute levemente na torcida
        met["torcida"] = max(5, min(100, round(met["torcida"] + rel_d * 1.1)))
        notes.append(f"Relevância Nacional {rel_d:+.0f}")

    gov_d = float(effects.get("governanceDelta", 0.0) or 0.0)
    if gov_d != 0.0:
        met["governanca"] = max(5, min(100, round(met["governanca"] + gov_d)))
        notes.append(f"Governança {gov_d:+.0f}")

    cd_d = float(effects.get("councilSupportDelta", 0.0) or 0.0)
    if cd_d != 0.0:
        for f in state["politics"]["factions"]:
            politics.shift_faction_support(state, f["id"], cd_d)
        notes.append(f"Apoio CD {cd_d:+.0f}%")

    bloc_d = effects.get("blocSupportDelta") or {}
    if bloc_d:
        for fid, delta in bloc_d.items():
            politics.shift_faction_support(state, fid, float(delta))
        notes.append("Blocos CD ajustados")

    mor_d = float(effects.get("squadMoraleDelta", 0.0) or 0.0)
    if mor_d != 0.0:
        for p in fb["squad"]:
            p["morale"] = max(15, min(98, round(p["morale"] + mor_d)))
        notes.append(f"Moral Elenco {mor_d:+.0f}")

    coach_d = float(effects.get("coachConfidenceDelta", 0.0) or 0.0)
    if coach_d != 0.0:
        coach = fb["coach"]
        cur_sat = float(coach.get("satisfaction", coach.get("confidence", 72)))
        new_sat = max(0, min(100, round(cur_sat + coach_d)))
        coach["satisfaction"] = new_sat
        coach["confidence"] = new_sat
        notes.append(f"Satisfação Técnico {coach_d:+.0f}")

    sal_d = int(effects.get("salaryDelayDelta", 0) or 0)
    if sal_d != 0:
        fin["salary_delay_months"] = max(0, min(4, int(fin.get("salary_delay_months", 0)) + sal_d))
        if sal_d > 0:
            fin["unpaid_salary_balance"] = round(fin.get("unpaid_salary_balance", 0.0) + 6.5 * sal_d, 1)
        notes.append(f"Atraso Salarial {sal_d:+d}m")

    pitch_d = float(effects.get("pitchConditionDelta", 0.0) or 0.0)
    if pitch_d != 0.0:
        fb["pitch_condition"] = max(25, min(100, round(float(fb.get("pitch_condition", 88)) + pitch_d)))
        notes.append(f"Gramado MorumBIS {pitch_d:+.0f}%")

    return notes


def resolve_cabinet_event(state: dict, option_id: str) -> tuple[bool, list[str]]:
    """Resolve o Evento de Gabinete ativo aplicando efeitos imediatos e agendando consequências futuras."""
    cab = state.setdefault("cabinet", create_initial_cabinet_state())
    ev = cab.get("active")
    if not ev:
        return False, ["Nenhum Evento de Gabinete pendente."]

    opt = next((o for o in ev.get("options", []) if o["id"] == option_id), None)
    if not opt:
        return False, ["Opção inválida para o Evento de Gabinete."]

    effect_notes = apply_event_effects(state, opt.get("effects", {}))

    # Agenda consequência atrasada, se houver
    dc = opt.get("delayedConsequence")
    if dc:
        trigger_dt = (_parse_date(state["date"]) + timedelta(days=int(dc.get("delayMonths", 2)) * 30)).isoformat()
        cab.setdefault("delayed_queue", []).append({
            "source_event_id": ev["id"],
            "source_title": ev["title"],
            "trigger_date": trigger_dt,
            "probability": float(dc.get("probability", 0.5)),
            "headline": dc["headline"],
            "description": dc["description"],
            "effects": deepcopy(dc.get("effects", {})),
        })

    # Registra cooldown e histórico
    cd_months = int(ev.get("trigger", {}).get("cooldownMonths", 6))
    cab.setdefault("cooldowns", {})[ev["id"]] = _month_index(state["date"]) + cd_months
    cab.setdefault("history", []).insert(0, {
        "date": state["date"],
        "id": ev["id"],
        "category": ev["category"],
        "title": ev["title"],
        "chosen_id": opt["id"],
        "chosen_label": opt["label"],
        "effects_summary": ", ".join(effect_notes),
    })
    cab["history"] = cab["history"][:30]
    cab["active"] = None

    msg = f"Gabinete [{ev['category']}]: '{opt['label']}' — {', '.join(effect_notes) or 'decisão registrada'}."
    state["news"].insert(0, {"date": state["date"], "cat": "Gabinete", "text": msg})
    state["news"] = state["news"][:80]
    return True, [msg]


def tick_cabinet_daily(state: dict) -> list[str]:
    """Processa diariamente consequências atrasadas (delayedConsequence) e prazos de expiração."""
    cab = state.setdefault("cabinet", create_initial_cabinet_state())
    cur_date = state["date"]
    logs: list[str] = []

    # 1. Processa fila de consequências atrasadas
    remaining = []
    for item in cab.get("delayed_queue", []):
        if item["trigger_date"] <= cur_date:
            if random.random() <= float(item.get("probability", 0.5)):
                eff_notes = apply_event_effects(state, item.get("effects", {}))
                txt = (
                    f"REPERCUSSÃO DE GABINETE — {item['headline']}: {item['description']} "
                    f"({', '.join(eff_notes)})."
                )
                logs.append(txt)
                state["news"].insert(0, {"date": cur_date, "cat": "Gabinete", "text": txt})
                state["news"] = state["news"][:80]
        else:
            remaining.append(item)
    cab["delayed_queue"] = remaining

    # 2. Se um evento de gabinete estiver aberto com prazo correndo, decrementa urgencyDays
    ev = cab.get("active")
    if ev and ev.get("deferred"):
        ev["days_left"] = int(ev.get("days_left", 1)) - 1
        if ev["days_left"] <= 0:
            # Expirou sem resposta -> penalidade padrão por omissão presidencial
            pen_notes = apply_event_effects(state, {
                "trustDelta": -5,
                "governanceDelta": -4,
                "councilSupportDelta": -4,
            })
            cd_months = int(ev.get("trigger", {}).get("cooldownMonths", 6))
            cab.setdefault("cooldowns", {})[ev["id"]] = _month_index(cur_date) + cd_months
            cab["active"] = None
            exp_txt = (
                f"PRAZO EXPIRADO NO GABINETE: '{ev['title']}' venceu sem decisão presidencial "
                f"(omissão: {', '.join(pen_notes)})."
            )
            logs.append(exp_txt)
            state["news"].insert(0, {"date": cur_date, "cat": "Alerta", "text": exp_txt})
            state["news"] = state["news"][:80]

    return logs
