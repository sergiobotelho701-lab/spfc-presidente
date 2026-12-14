"""Sistema de Arbitragem (v7):
- Escala pré-jogo com quadro de 14 árbitros CBF/FIFA (perfil, rigor, propensão a erro e histórico);
- Avaliação pós-jogo com nota (0–10) e eventuais erros capitais que afetam placar, cartões e narrativa;
- Ação política presidencial junto à Comissão de Arbitragem da CBF (ofício / pedido de veto),
  com punição real de 'geladeira' quando confirmado erro grave ou advertência da CBF por reclamações infundadas.
"""

import random
from copy import deepcopy


REFEREES_CATALOG = [
    {"id": "ref_1", "name": "Raphael Claus", "uf": "SP", "cadre": "FIFA", "profile": "Rigoroso", "rigor": 78, "error_rate": 0.08, "card_tendency": 1.15},
    {"id": "ref_2", "name": "Wilton Pereira Sampaio", "uf": "GO", "cadre": "FIFA", "profile": "Técnico", "rigor": 74, "error_rate": 0.09, "card_tendency": 1.05},
    {"id": "ref_3", "name": "Anderson Daronco", "uf": "RS", "cadre": "FIFA", "profile": "Permissivo", "rigor": 58, "error_rate": 0.14, "card_tendency": 0.85},
    {"id": "ref_4", "name": "Flávio Rodrigues de Souza", "uf": "SP", "cadre": "FIFA", "profile": "Rigoroso", "rigor": 75, "error_rate": 0.13, "card_tendency": 1.22},
    {"id": "ref_5", "name": "Bráulio da Silva Machado", "uf": "SC", "cadre": "FIFA", "profile": "Caseiro", "rigor": 66, "error_rate": 0.16, "card_tendency": 1.10},
    {"id": "ref_6", "name": "Ramon Abatti Abel", "uf": "SC", "cadre": "FIFA", "profile": "Técnico", "rigor": 72, "error_rate": 0.10, "card_tendency": 1.00},
    {"id": "ref_7", "name": "Rodrigo José Pereira", "uf": "PE", "cadre": "FIFA", "profile": "Polêmico", "rigor": 64, "error_rate": 0.21, "card_tendency": 1.28},
    {"id": "ref_8", "name": "Paulo Cesar Zanovelli", "uf": "MG", "cadre": "FIFA", "profile": "Rigoroso", "rigor": 71, "error_rate": 0.15, "card_tendency": 1.18},
    {"id": "ref_9", "name": "Matheus Delgado Candançan", "uf": "SP", "cadre": "FIFA", "profile": "Técnico", "rigor": 70, "error_rate": 0.11, "card_tendency": 0.96},
    {"id": "ref_10", "name": "Bruno Arleu de Araújo", "uf": "RJ", "cadre": "FIFA", "profile": "Polêmico", "rigor": 62, "error_rate": 0.20, "card_tendency": 1.24},
    {"id": "ref_11", "name": "Savio Pereira Sampaio", "uf": "DF", "cadre": "CBF", "profile": "Caseiro", "rigor": 63, "error_rate": 0.17, "card_tendency": 1.12},
    {"id": "ref_12", "name": "Rafael Rodrigo Klein", "uf": "RS", "cadre": "FIFA", "profile": "Permissivo", "rigor": 61, "error_rate": 0.12, "card_tendency": 0.90},
    {"id": "ref_13", "name": "Edina Alves Batista", "uf": "SP", "cadre": "FIFA", "profile": "Rigoroso", "rigor": 77, "error_rate": 0.11, "card_tendency": 1.16},
    {"id": "ref_14", "name": "Wilton C. D. Oliveira", "uf": "BA", "cadre": "CBF", "profile": "Polêmico", "rigor": 59, "error_rate": 0.22, "card_tendency": 1.30},
]


def create_initial_refereeing() -> dict:
    refs = []
    for r in REFEREES_CATALOG:
        refs.append({
            **deepcopy(r),
            "games_spfc": 0,
            "avg_rating": 7.2,
            "ratings_sum": 0.0,
            "errors_against_spfc": 0,
            "errors_for_spfc": 0,
            "status": "ativo",          # "ativo" | "geladeira"
            "geladeira_rounds": 0,      # rodadas suspenso pela Comissão de Arbitragem
            "spfc_veto_games": 0,       # jogos do SPFC sem ser escalado após pedido aceito
        })
    return {
        "referees": refs,
        "next_assignment": None,        # {fixture_key, referee_id, name, ...}
        "history": [],                  # últimas 30 avaliações pós-jogo
        "complaints_total": 0,
        "complaints_upheld": 0,
        "unjustified_complaints": 0,
        "cbf_warning_level": 0,         # 0=Normal, 1=Alerta, 2=Advertência Formal CBF/STJD
    }


def _fixture_key(fixture: dict | None) -> str:
    if not fixture:
        return ""
    return f"{fixture.get('date')}_{fixture.get('comp')}_{fixture.get('opp')}"


def get_or_assign_next_referee(state: dict, fixture: dict | None) -> dict | None:
    """Retorna ou sorteia de forma persistente o árbitro escalado para a próxima partida do SPFC."""
    if not fixture:
        return None
    ref_state = state["football"].setdefault("refereeing", create_initial_refereeing())
    fkey = _fixture_key(fixture)
    cur = ref_state.get("next_assignment")
    if cur and cur.get("fixture_key") == fkey:
        # Atualiza dados vivos do árbitro
        ref_obj = next((r for r in ref_state["referees"] if r["id"] == cur["referee_id"]), None)
        if ref_obj and ref_obj["status"] == "ativo" and ref_obj["spfc_veto_games"] <= 0:
            return {
                **cur,
                "games_spfc": ref_obj["games_spfc"],
                "avg_rating": ref_obj["avg_rating"],
                "errors_against_spfc": ref_obj["errors_against_spfc"],
                "status": ref_obj["status"],
            }

    # Escolhe árbitro elegível (não na geladeira, sem veto ativo para o SPFC)
    is_paulista = fixture.get("comp") in ("paulistao", "paulistao_ko")
    eligible = [
        r for r in ref_state["referees"]
        if r["status"] == "ativo" and r.get("spfc_veto_games", 0) <= 0
    ]
    if not eligible:
        eligible = list(ref_state["referees"])

    if is_paulista:
        sp_refs = [r for r in eligible if r["uf"] == "SP"]
        pool = sp_refs if sp_refs and random.random() < 0.72 else eligible
    else:
        non_sp = [r for r in eligible if r["uf"] != "SP"]
        pool = non_sp if non_sp else eligible

    # Evita repetir o último árbitro quando possível
    last_ref_id = ref_state["history"][0]["referee_id"] if ref_state.get("history") else None
    filtered = [r for r in pool if r["id"] != last_ref_id] or pool
    chosen = random.choice(filtered)

    assign = {
        "fixture_key": fkey,
        "referee_id": chosen["id"],
        "name": chosen["name"],
        "uf": chosen["uf"],
        "cadre": chosen["cadre"],
        "profile": chosen["profile"],
        "rigor": chosen["rigor"],
        "card_tendency": chosen["card_tendency"],
        "games_spfc": chosen["games_spfc"],
        "avg_rating": chosen["avg_rating"],
        "errors_against_spfc": chosen["errors_against_spfc"],
        "status": chosen["status"],
    }
    ref_state["next_assignment"] = assign
    return assign


def tick_refereeing_after_round(state: dict) -> None:
    """Decrementa rodadas de geladeira e vetos de escala após cada rodada do SPFC."""
    ref_state = state["football"].setdefault("refereeing", create_initial_refereeing())
    for r in ref_state["referees"]:
        if r.get("geladeira_rounds", 0) > 0:
            r["geladeira_rounds"] -= 1
            if r["geladeira_rounds"] <= 0:
                r["status"] = "ativo"
        if r.get("spfc_veto_games", 0) > 0:
            r["spfc_veto_games"] -= 1


def evaluate_match_refereeing(
    state: dict,
    fixture: dict,
    sp_goals: int,
    opp_goals: int,
    is_derby: bool,
) -> dict:
    """Simula atuação do árbitro, nota (0–10) e eventual erro capital que pode impactar placar/narrativa."""
    ref_state = state["football"].setdefault("refereeing", create_initial_refereeing())
    assign = get_or_assign_next_referee(state, fixture)
    ref_obj = next((r for r in ref_state["referees"] if r["id"] == assign["referee_id"]), ref_state["referees"][0])

    # Probabilidade de erro capital (maior em clássicos/mata-mata e para árbitros polêmicos)
    err_prob = ref_obj["error_rate"] * (1.28 if is_derby else 1.0) * (1.15 if fixture.get("knockout") else 1.0)
    # Se o clube tem advertência alta na CBF, menos boa vontade em lances interpretativos
    against_bias = 0.56 + (0.08 if ref_obj["profile"] == "Caseiro" and not fixture["home"] else (-0.08 if ref_obj["profile"] == "Caseiro" and fixture["home"] else 0.0))

    capital_error = None
    error_against_spfc = False
    error_for_spfc = False
    goal_delta_sp = 0
    goal_delta_opp = 0
    extra_red_sp = 0
    timeline_event = None

    if random.random() < err_prob:
        minute = random.randint(24, 87)
        if random.random() < against_bias:
            error_against_spfc = True
            ref_obj["errors_against_spfc"] += 1
            err_kind = random.choice(["penalti_ignorado", "expulsao_indevida", "gol_anulado", "penalti_contra"])
            if err_kind == "penalti_ignorado":
                capital_error = "Pênalti claro a favor do São Paulo ignorado pelo árbitro e pelo VAR."
                timeline_event = {"min": minute, "team": "REF", "type": "erro_arbitragem", "text": f"POLÊMICA ({ref_obj['name']}): {capital_error}"}
            elif err_kind == "expulsao_indevida":
                capital_error = "Expulsão rigorosa/indevida de jogador do São Paulo após revisão controversa."
                extra_red_sp = 1
                timeline_event = {"min": minute, "team": "REF", "type": "erro_arbitragem", "text": f"CARTÃO VERMELHO POLÊMICO ({ref_obj['name']}): {capital_error}"}
            elif err_kind == "gol_anulado":
                if sp_goals > 0:
                    goal_delta_sp = -1
                    capital_error = "Gol legítimo do São Paulo mal anulado por impedimento milimétrico contestado."
                else:
                    capital_error = "Gol tricolor anulado de forma muito contestada após longa checagem do VAR."
                timeline_event = {"min": minute, "team": "REF", "type": "erro_arbitragem", "text": f"GOL ANULADO ({ref_obj['name']}): {capital_error}"}
            else:
                goal_delta_opp = 1
                capital_error = f"Pênalti muito duvidoso marcado a favor do {fixture['opp']} (convertido)."
                timeline_event = {"min": minute, "team": "REF", "type": "erro_arbitragem", "text": f"PÊNALTI CONTESTADO ({ref_obj['name']}): {capital_error}"}
        else:
            error_for_spfc = True
            ref_obj["errors_for_spfc"] += 1
            capital_error = f"Lance interpretativo de pênalti/falta favoreceu o São Paulo — reclamação do {fixture['opp']}."
            timeline_event = {"min": minute, "team": "REF", "type": "arbitragem", "text": f"ARBITRAGEM ({ref_obj['name']}): {capital_error}"}

    # Nota de arbitragem (0 a 10)
    if error_against_spfc:
        rating = round(random.uniform(2.6, 4.9), 1)
    elif error_for_spfc:
        rating = round(random.uniform(4.2, 5.8), 1)
    else:
        base = 7.4 + (ref_obj["rigor"] - 68) * 0.015 + random.uniform(-1.3, 1.5)
        rating = round(max(5.4, min(9.4, base)), 1)

    ref_obj["games_spfc"] += 1
    ref_obj["ratings_sum"] = round(ref_obj.get("ratings_sum", 0.0) + rating, 2)
    ref_obj["avg_rating"] = round(ref_obj["ratings_sum"] / max(1, ref_obj["games_spfc"]), 1)

    # Limpa escala para próxima partida ser sorteada
    ref_state["next_assignment"] = None
    tick_refereeing_after_round(state)

    rec_id = f"refm_{state['date']}_{len(ref_state['history']) + 1}"
    summary = {
        "id": rec_id,
        "date": state["date"],
        "comp_name": fixture["comp_name"],
        "opp": fixture["opp"],
        "referee_id": ref_obj["id"],
        "name": ref_obj["name"],
        "uf": ref_obj["uf"],
        "cadre": ref_obj["cadre"],
        "profile": ref_obj["profile"],
        "rating": rating,
        "capital_error": capital_error,
        "error_against_spfc": error_against_spfc,
        "error_for_spfc": error_for_spfc,
        "complained": False,
        "cbf_outcome": None,
        "goal_delta_sp": goal_delta_sp,
        "goal_delta_opp": goal_delta_opp,
        "extra_red_sp": extra_red_sp,
        "timeline_event": timeline_event,
    }
    ref_state["history"].insert(0, {k: v for k, v in summary.items() if k not in ("timeline_event", "goal_delta_sp", "goal_delta_opp", "extra_red_sp")})
    ref_state["history"] = ref_state["history"][:30]
    return summary


def file_cbf_complaint(state: dict, match_ref_id: str, request_veto: bool = False) -> tuple[bool, str]:
    """Protocola reclamação formal junto à Comissão de Arbitragem da CBF sobre a atuação de um árbitro."""
    ref_state = state["football"].setdefault("refereeing", create_initial_refereeing())
    rec = next((h for h in ref_state.get("history", []) if h["id"] == match_ref_id), None)
    if not rec:
        return False, "Relatório de arbitragem não encontrado."
    if rec.get("complained"):
        return False, f"O clube já protocolou ofício na CBF referente a {rec['name']} nesta partida."

    ref_obj = next((r for r in ref_state["referees"] if r["id"] == rec["referee_id"]), None)
    jur_exec = next((e for e in state["politics"]["executives"] if e["role"] == "juridico"), None)
    jur_bonus = ((jur_exec["skill"] - 65) * 0.008) if jur_exec else -0.05

    rec["complained"] = True
    ref_state["complaints_total"] = int(ref_state.get("complaints_total", 0)) + 1

    # Também marca no match_report correspondente (se existir)
    for mr in state["football"].get("match_reports", []):
        if mr.get("referee") and mr["referee"].get("id") == match_ref_id:
            mr["referee"]["complained"] = True

    if rec.get("error_against_spfc") or rec.get("rating", 7.0) <= 5.0:
        # Erro real confirmado pela análise técnica da Comissão!
        uphold_prob = min(0.94, max(0.68, 0.80 + jur_bonus))
        if random.random() < uphold_prob:
            ref_state["complaints_upheld"] = int(ref_state.get("complaints_upheld", 0)) + 1
            rounds_ban = random.randint(3, 6)
            if ref_obj:
                ref_obj["status"] = "geladeira"
                ref_obj["geladeira_rounds"] = rounds_ban
                if request_veto:
                    ref_obj["spfc_veto_games"] = max(ref_obj.get("spfc_veto_games", 0), 8)
            outcome = f"ACOLHIDA — {rec['name']} colocado na 'geladeira' por {rounds_ban} rodadas" + (" e afastado das próximas 8 escalas do SPFC." if request_veto else ".")
            rec["cbf_outcome"] = outcome
            state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 3)
            msg = f"Comissão de Arbitragem da CBF reconheceu o erro de {rec['name']} (nota {rec['rating']}): {outcome}"
        else:
            outcome = f"CBF registrou o ofício e deu advertência interna a {rec['name']}, sem afastamento formal."
            rec["cbf_outcome"] = outcome
            msg = f"Ofício protocolado na CBF sobre {rec['name']}: {outcome}"
    else:
        # Reclamação sem erro grave real -> risco de desgaste institucional / advertência CBF!
        ref_state["unjustified_complaints"] = int(ref_state.get("unjustified_complaints", 0)) + 1
        unjust = ref_state["unjustified_complaints"]
        if unjust >= 2:
            ref_state["cbf_warning_level"] = min(2, ref_state.get("cbf_warning_level", 0) + 1)
            state["metrics"]["governanca"] = max(5, state["metrics"]["governanca"] - 3)
            state["commercial"]["cabinet_trust_mod"] = round(max(-25.0, float(state["commercial"].get("cabinet_trust_mod", 0.0)) - 2.0), 1)
            outcome = "INDEFERIDA COM ADVERTÊNCIA DA CBF/STJD (-3 Governança, -2 Confiança)."
            rec["cbf_outcome"] = outcome
            msg = f"CBF rejeitou reclamação contra {rec['name']} (nota {rec['rating']}, sem erro capital) e emitiu ADVERTÊNCIA FORMAL ao clube por reclamações recorrentes!"
        else:
            outcome = "INDEFERIDA — Comissão considerou a arbitragem regular; nova reclamação sem erro pode gerar advertência."
            rec["cbf_outcome"] = outcome
            msg = f"CBF considerou regular a atuação de {rec['name']} (nota {rec['rating']}). Evite ofícios sem erro grave para não sofrer advertência."

    for mr in state["football"].get("match_reports", []):
        if mr.get("referee") and mr["referee"].get("id") == match_ref_id:
            mr["referee"]["cbf_outcome"] = rec["cbf_outcome"]
    if state["football"].get("last_match") and (state["football"]["last_match"].get("referee") or {}).get("id") == match_ref_id:
        state["football"]["last_match"]["referee"]["complained"] = True
        state["football"]["last_match"]["referee"]["cbf_outcome"] = rec["cbf_outcome"]

    return True, msg
