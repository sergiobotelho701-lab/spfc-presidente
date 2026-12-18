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
    {"id": "ref_13", "name": "Edina Alves Batista", "uf": "SP", "cadre": "FIFA", "profile": "Rigorosa", "rigor": 77, "error_rate": 0.11, "card_tendency": 1.16, "federation": "CBF", "country": "Brasil"},
    {"id": "ref_14", "name": "Wilton C. D. Oliveira", "uf": "BA", "cadre": "CBF", "profile": "Polêmico", "rigor": 59, "error_rate": 0.22, "card_tendency": 1.30, "federation": "CBF", "country": "Brasil"},
]

CONMEBOL_REFEREES = [
    {"id": "conm_1", "name": "Darío Herrera", "uf": "ARG", "cadre": "CONMEBOL", "profile": "Rigoroso", "rigor": 76, "error_rate": 0.10, "card_tendency": 1.25, "federation": "CONMEBOL", "country": "Argentina"},
    {"id": "conm_2", "name": "Facundo Tello", "uf": "ARG", "cadre": "CONMEBOL", "profile": "Disciplinador", "rigor": 79, "error_rate": 0.09, "card_tendency": 1.32, "federation": "CONMEBOL", "country": "Argentina"},
    {"id": "conm_3", "name": "Andrés Matonte", "uf": "URU", "cadre": "CONMEBOL", "profile": "Caseiro", "rigor": 68, "error_rate": 0.13, "card_tendency": 1.18, "federation": "CONMEBOL", "country": "Uruguai"},
    {"id": "conm_4", "name": "Esteban Ostojich", "uf": "URU", "cadre": "CONMEBOL", "profile": "Equilibrado", "rigor": 73, "error_rate": 0.10, "card_tendency": 1.08, "federation": "CONMEBOL", "country": "Uruguai"},
    {"id": "conm_5", "name": "Piero Maza", "uf": "CHI", "cadre": "CONMEBOL", "profile": "Polêmico", "rigor": 64, "error_rate": 0.17, "card_tendency": 1.28, "federation": "CONMEBOL", "country": "Chile"},
    {"id": "conm_6", "name": "Wilmar Roldán", "uf": "COL", "cadre": "CONMEBOL", "profile": "Rigoroso", "rigor": 80, "error_rate": 0.08, "card_tendency": 1.22, "federation": "CONMEBOL", "country": "Colômbia"},
    {"id": "conm_7", "name": "Jhon Ospina", "uf": "COL", "cadre": "CONMEBOL", "profile": "Deixa Jogar", "rigor": 66, "error_rate": 0.14, "card_tendency": 0.96, "federation": "CONMEBOL", "country": "Colômbia"},
    {"id": "conm_8", "name": "Derlis López", "uf": "PAR", "cadre": "CONMEBOL", "profile": "Caseiro", "rigor": 65, "error_rate": 0.15, "card_tendency": 1.15, "federation": "CONMEBOL", "country": "Paraguai"},
    {"id": "conm_9", "name": "Guillermo Guerrero", "uf": "ECU", "cadre": "CONMEBOL", "profile": "Equilibrado", "rigor": 71, "error_rate": 0.12, "card_tendency": 1.10, "federation": "CONMEBOL", "country": "Equador"},
]

CBF_ELECTION_SLATES = [
    {
        "id": "situacao",
        "name": "Chapa Continuidade & Federações",
        "platform": "Mantém calendário tradicional, amplia cotas estaduais e flexibiliza Fair Play Financeiro.",
        "prize_mod": 1.02,
        "ffp_rigor": "flexivel",
        "alignment_delta": 18,
        "gov_delta": -2,
    },
    {
        "id": "liga_moderna",
        "name": "Chapa Liga Forte & Fair Play",
        "platform": "Reduz datas apertadas, eleva premiações nacionais (+6%) e impõe controle rígido de dívidas/atrasos.",
        "prize_mod": 1.06,
        "ffp_rigor": "rigoroso",
        "alignment_delta": 10,
        "gov_delta": 4,
    },
    {
        "id": "oposicao_clubes",
        "name": "Chapa Independência dos Clubes",
        "platform": "Confronto aberto com a atual gestão da entidade; promete autonomia comercial e revisão de arbitragem.",
        "prize_mod": 1.00,
        "ffp_rigor": "moderado",
        "alignment_delta": -14,
        "gov_delta": 2,
    },
]


def _make_ref_entry(r: dict) -> dict:
    return {
        "federation": r.get("federation", "CBF"),
        "country": r.get("country", "Brasil"),
        **deepcopy(r),
        "games_spfc": 0,
        "avg_rating": 7.2,
        "ratings_sum": 0.0,
        "errors_against_spfc": 0,
        "errors_for_spfc": 0,
        "status": "ativo",          # "ativo" | "geladeira"
        "geladeira_rounds": 0,      # rodadas suspenso pela Comissão de Arbitragem
        "spfc_veto_games": 0,       # jogos do SPFC sem ser escalado após pedido aceito
    }


def create_initial_refereeing() -> dict:
    refs = [_make_ref_entry(r) for r in REFEREES_CATALOG]
    refs.extend(_make_ref_entry(r) for r in CONMEBOL_REFEREES)
    return {
        "referees": refs,
        "next_assignment": None,        # {fixture_key, referee_id, name, ...}
        "history": [],                  # últimas 30 avaliações pós-jogo
        "complaints_total": 0,
        "complaints_upheld": 0,
        "unjustified_complaints": 0,
        "cbf_warning_level": 0,         # 0=Normal, 1=Alerta, 2=Advertência Formal CBF/STJD
        "cbf_politics": {
            "alignment": 50,            # 0..100 relação institucional com a CBF
            "error_reduction_rounds": 0,# rodadas com menor chance de erro contra o SPFC após pressão acolhida
            "pressure_cooldown_days": 0,# carência entre ações institucionais de pressão na CBF
            "allies_in_cbf": 0,         # aliados nomeados em comissões
            "ally_cooldown_days": 0,    # carência entre indicações
            "election_active": False,
            "last_election_year": 0,
            "voted_slate": None,        # {id, name, ffp_rigor, prize_mod}
            "mandate_slate": "situacao",
            "slates": deepcopy(CBF_ELECTION_SLATES),
        },
    }


def ensure_refereeing_v82(state: dict) -> dict:
    """Garante compatibilidade de saves antigos com árbitros CONMEBOL e painel político da CBF."""
    ref_state = state.setdefault("football", {}).setdefault("refereeing", create_initial_refereeing())
    existing_ids = {r["id"] for r in ref_state.get("referees", [])}
    for r in ref_state.get("referees", []):
        r.setdefault("federation", "CONMEBOL" if str(r.get("id", "")).startswith("conm_") else "CBF")
        r.setdefault("country", "Brasil" if r["federation"] == "CBF" else "América do Sul")
        if r.get("name") == "Edina Alves Batista" and r.get("profile") == "Rigoroso":
            r["profile"] = "Rigorosa"
    for cr in CONMEBOL_REFEREES:
        if cr["id"] not in existing_ids:
            ref_state["referees"].append(_make_ref_entry(cr))
    pol = ref_state.setdefault("cbf_politics", {})
    pol.setdefault("alignment", 50)
    pol.setdefault("error_reduction_rounds", 0)
    pol.setdefault("pressure_cooldown_days", 0)
    pol.setdefault("allies_in_cbf", 0)
    pol.setdefault("ally_cooldown_days", 0)
    pol.setdefault("election_active", False)
    pol.setdefault("last_election_year", 0)
    pol.setdefault("voted_slate", None)
    pol.setdefault("mandate_slate", "situacao")
    pol.setdefault("slates", deepcopy(CBF_ELECTION_SLATES))
    return ref_state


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

    # Escolhe árbitro elegível (CONMEBOL para torneios continentais; CBF para nacionais/estaduais)
    comp_s = str(fixture.get("comp", ""))
    is_conmebol = comp_s.startswith("continental") or comp_s in ("libertadores", "sul_americana")
    is_paulista = comp_s in ("paulistao", "paulistao_ko")
    target_fed = "CONMEBOL" if is_conmebol else "CBF"
    eligible = [
        r for r in ref_state["referees"]
        if r.get("federation", "CBF") == target_fed
        and r["status"] == "ativo"
        and r.get("spfc_veto_games", 0) <= 0
    ]
    if not eligible:
        eligible = [r for r in ref_state["referees"] if r.get("federation", "CBF") == target_fed] or list(ref_state["referees"])

    if is_conmebol:
        pool = eligible
    elif is_paulista:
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
        "federation": chosen.get("federation", "CBF"),
        "country": chosen.get("country", "Brasil"),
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
    """Decrementa rodadas de geladeira, vetos de escala e proteção pós-pressão CBF após cada rodada do SPFC."""
    ref_state = ensure_refereeing_v82(state)
    for r in ref_state["referees"]:
        if r.get("geladeira_rounds", 0) > 0:
            r["geladeira_rounds"] -= 1
            if r["geladeira_rounds"] <= 0:
                r["status"] = "ativo"
        if r.get("spfc_veto_games", 0) > 0:
            r["spfc_veto_games"] -= 1
    pol = ref_state.get("cbf_politics", {})
    if pol.get("error_reduction_rounds", 0) > 0:
        pol["error_reduction_rounds"] -= 1


def evaluate_match_refereeing(
    state: dict,
    fixture: dict,
    sp_goals: int,
    opp_goals: int,
    is_derby: bool,
) -> dict:
    """Simula atuação do árbitro, nota (0–10) e eventual erro capital que pode impactar placar/narrativa."""
    ref_state = ensure_refereeing_v82(state)
    assign = get_or_assign_next_referee(state, fixture)
    ref_obj = next((r for r in ref_state["referees"] if r["id"] == assign["referee_id"]), ref_state["referees"][0])
    pol = ref_state.get("cbf_politics", {})

    # Probabilidade de erro capital (maior em clássicos/mata-mata e para árbitros polêmicos)
    err_prob = ref_obj["error_rate"] * (1.28 if is_derby else 1.0) * (1.15 if fixture.get("knockout") else 1.0)
    if pol.get("error_reduction_rounds", 0) > 0 and ref_obj.get("federation", "CBF") == "CBF":
        err_prob *= 0.68
    # Alinhamento/advertência na CBF influencia lances interpretativos em torneios CBF
    align_mod = 0.0
    if ref_obj.get("federation", "CBF") == "CBF":
        align_mod = (50 - float(pol.get("alignment", 50))) * 0.0015 + float(ref_state.get("cbf_warning_level", 0)) * 0.04
        if pol.get("error_reduction_rounds", 0) > 0:
            align_mod -= 0.08
    against_bias = min(0.82, max(0.32, 0.56 + align_mod + (0.08 if ref_obj["profile"] == "Caseiro" and not fixture["home"] else (-0.08 if ref_obj["profile"] == "Caseiro" and fixture["home"] else 0.0))))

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
        "federation": ref_obj.get("federation", "CBF"),
        "country": ref_obj.get("country", "Brasil"),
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
    ref_state = ensure_refereeing_v82(state)
    pol = ref_state.setdefault("cbf_politics", {})
    rec = next((h for h in ref_state.get("history", []) if h["id"] == match_ref_id), None)
    if not rec:
        return False, "Relatório de arbitragem não encontrado."
    if rec.get("complained"):
        return False, f"O clube já protocolou ofício na CBF referente a {rec['name']} nesta partida."

    if request_veto:
        pol_acts = int(state["politics"].get("political_actions_left", 0))
        if pol_acts < 1:
            return False, "Sem ações políticas disponíveis nesta semana (renova toda segunda-feira) para pedir veto/geladeira."
        state["politics"]["political_actions_left"] = max(0, pol_acts - 1)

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
            pol["error_reduction_rounds"] = max(int(pol.get("error_reduction_rounds", 0)), 4)
            outcome = f"ACOLHIDA — {rec['name']} colocado na 'geladeira' por {rounds_ban} rodadas" + (" e afastado das próximas 8 escalas do SPFC." if request_veto else ".")
            rec["cbf_outcome"] = outcome
            state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 3)
            msg = f"Comissão de Arbitragem reconheceu o erro de {rec['name']} (nota {rec['rating']}): {outcome} Pressão reduziu o risco de erros nas próximas 4 rodadas."
        else:
            outcome = f"CBF registrou o ofício e deu advertência interna a {rec['name']}, sem afastamento formal."
            rec["cbf_outcome"] = outcome
            msg = f"Ofício protocolado na CBF sobre {rec['name']}: {outcome}"
    else:
        # Reclamação sem erro grave real -> risco de desgaste institucional / advertência CBF!
        ref_state["unjustified_complaints"] = int(ref_state.get("unjustified_complaints", 0)) + 1
        unjust = ref_state["unjustified_complaints"]
        pol["alignment"] = max(5, int(pol.get("alignment", 50)) - 6)
        if unjust >= 2:
            ref_state["cbf_warning_level"] = min(2, ref_state.get("cbf_warning_level", 0) + 1)
            state["metrics"]["governanca"] = max(5, state["metrics"]["governanca"] - 3)
            state["commercial"]["cabinet_trust_mod"] = round(max(-25.0, float(state["commercial"].get("cabinet_trust_mod", 0.0)) - 2.0), 1)
            state["finance"]["cash"] = round(state["finance"]["cash"] - 0.15, 2)
            state["finance"]["dre_ytd"]["operacao_futebol"] = round(state["finance"]["dre_ytd"].get("operacao_futebol", 0.0) + 0.15, 2)
            state["finance"]["cf_ytd"]["saidas_operacional"] = round(state["finance"]["cf_ytd"].get("saidas_operacional", 0.0) + 0.15, 2)
            state["finance"]["ytd_exp"]["Operação do futebol"] = round(state["finance"]["ytd_exp"].get("Operação do futebol", 0.0) + 0.15, 2)
            outcome = "INDEFERIDA COM ADVERTÊNCIA E MULTA DA CBF/STJD (R$ 0,15 mi, -3 Governança, -6 Relação CBF)."
            rec["cbf_outcome"] = outcome
            msg = f"CBF rejeitou reclamação contra {rec['name']} (nota {rec['rating']}, sem erro capital), aplicou multa de R$ 0,15 mi e emitiu ADVERTÊNCIA FORMAL!"
        else:
            outcome = "INDEFERIDA — Comissão considerou a arbitragem regular (-6 Relação CBF); nova reclamação sem erro pode gerar multa e advertência."
            rec["cbf_outcome"] = outcome
            msg = f"CBF considerou regular a atuação de {rec['name']} (nota {rec['rating']}). Relação institucional caiu (-6)."

    for mr in state["football"].get("match_reports", []):
        if mr.get("referee") and mr["referee"].get("id") == match_ref_id:
            mr["referee"]["cbf_outcome"] = rec["cbf_outcome"]
    if state["football"].get("last_match") and (state["football"]["last_match"].get("referee") or {}).get("id") == match_ref_id:
        state["football"]["last_match"]["referee"]["complained"] = True
        state["football"]["last_match"]["referee"]["cbf_outcome"] = rec["cbf_outcome"]

    return True, msg


def tick_cbf_politics(state: dict, days: int = 1) -> None:
    """Atualiza carências políticas na CBF e abre o ciclo eleitoral da entidade em novembro de anos pares."""
    ref_state = ensure_refereeing_v82(state)
    pol = ref_state["cbf_politics"]
    if pol.get("ally_cooldown_days", 0) > 0:
        pol["ally_cooldown_days"] = max(0, int(pol["ally_cooldown_days"]) - int(days))
    if pol.get("pressure_cooldown_days", 0) > 0:
        pol["pressure_cooldown_days"] = max(0, int(pol["pressure_cooldown_days"]) - int(days))

    year = int(state["date"][:4])
    month = int(state["date"][5:7])
    if year % 2 == 0 and month in (11, 12) and pol.get("last_election_year", 0) != year:
        if not pol.get("election_active"):
            pol["election_active"] = True
            pol["voted_slate"] = None


def file_cbf_pressure(state: dict, match_ref_id: str | None = None, request_veto: bool = True) -> tuple[bool, str]:
    """Ação institucional de bastidor na Comissão de Arbitragem da CBF: ativa blindagem de 4 rodadas sem depender de um único jogo."""
    ref_state = ensure_refereeing_v82(state)
    pol = ref_state["cbf_politics"]
    if pol.get("pressure_cooldown_days", 0) > 0:
        return False, f"Aguarde {pol['pressure_cooldown_days']} dia(s) para nova reunião institucional de arbitragem na CBF."
    pol_acts = int(state["politics"].get("political_actions_left", 0))
    if pol_acts < 1:
        return False, "Sem ações políticas disponíveis nesta semana (renova toda segunda-feira) para exercer pressão institucional na CBF."

    state["politics"]["political_actions_left"] = max(0, pol_acts - 1)
    pol["pressure_cooldown_days"] = 30
    pol["error_reduction_rounds"] = max(int(pol.get("error_reduction_rounds", 0)), 4)
    has_recent_err = any(h.get("error_against_spfc") for h in ref_state.get("history", [])[:5])
    if has_recent_err:
        state["metrics"]["torcida"] = min(100, int(state["metrics"]["torcida"]) + 2)
        msg = (
            "(-1 Ação Política) Reunião formal com a Comissão de Arbitragem concluída com dossiê de erros recentes! "
            "Risco de erros contra o SPFC reduzido por 4 rodadas CBF e +2 Torcida."
        )
    else:
        pol["alignment"] = max(5, int(pol.get("alignment", 50)) - 3)
        msg = (
            "(-1 Ação Política) Pressão preventiva protocolada na CBF: risco de erros reduzido por 4 rodadas CBF, "
            "mas sem erro recente houve leve desgaste institucional (-3 Relação CBF)."
        )
    return True, msg


def vote_cbf_election(state: dict, slate_id: str) -> tuple[bool, str]:
    """Vota em uma chapa na eleição da Presidência da CBF, definindo alinhamento e regras do mandato."""
    ref_state = ensure_refereeing_v82(state)
    pol = ref_state["cbf_politics"]
    if not pol.get("election_active"):
        return False, "Não há eleição da CBF aberta no momento (ocorre em Nov/Dez de anos pares)."
    slate = next((s for s in pol.get("slates", CBF_ELECTION_SLATES) if s["id"] == slate_id), None)
    if not slate:
        return False, "Chapa eleitoral da CBF inválida."

    year = int(state["date"][:4])
    pol["election_active"] = False
    pol["last_election_year"] = year
    pol["mandate_slate"] = slate["id"]
    pol["voted_slate"] = {
        "id": slate["id"],
        "name": slate["name"],
        "ffp_rigor": slate["ffp_rigor"],
        "prize_mod": slate["prize_mod"],
    }
    pol["alignment"] = max(5, min(100, int(pol.get("alignment", 50)) + int(slate["alignment_delta"])))
    state["metrics"]["governanca"] = max(5, min(100, int(state["metrics"]["governanca"]) + int(slate["gov_delta"])))

    return True, (
        f"Voto registrado na {slate['name']}! Relação CBF: {pol['alignment']}/100 | "
        f"Fair Play Financeiro: {slate['ffp_rigor'].upper()} | Modificador de premiação: {int((slate['prize_mod'] - 1) * 100):+d}%."
    )


def request_cbf_ally_position(state: dict) -> tuple[bool, str]:
    """Indica aliado político do clube para comissão da CBF: ganha trânsito e apoio no Conselho, com custo de Governança."""
    ref_state = ensure_refereeing_v82(state)
    pol = ref_state["cbf_politics"]
    if pol.get("ally_cooldown_days", 0) > 0:
        return False, f"Aguarde {pol['ally_cooldown_days']} dias para nova indicação institucional na CBF."
    if state["finance"]["cash"] < 0.25:
        return False, "Caixa insuficiente (R$ 0,25 mi) para custear agenda institucional e articulação na CBF."

    state["finance"]["cash"] = round(state["finance"]["cash"] - 0.25, 2)
    state["finance"]["dre_ytd"]["operacao_futebol"] = round(state["finance"]["dre_ytd"].get("operacao_futebol", 0.0) + 0.25, 2)
    state["finance"]["cf_ytd"]["saidas_operacional"] = round(state["finance"]["cf_ytd"].get("saidas_operacional", 0.0) + 0.25, 2)
    state["finance"]["ytd_exp"]["Operação do futebol"] = round(state["finance"]["ytd_exp"].get("Operação do futebol", 0.0) + 0.25, 2)
    pol["allies_in_cbf"] = int(pol.get("allies_in_cbf", 0)) + 1
    pol["ally_cooldown_days"] = 90
    pol["alignment"] = min(100, int(pol.get("alignment", 50)) + 12)
    state["metrics"]["governanca"] = max(5, int(state["metrics"]["governanca"]) - 4)
    state["politics"]["support_mod"] = min(20, int(state["politics"].get("support_mod", 0)) + 4)

    return True, (
        f"Aliado nomeado para comissão da CBF! Relação CBF +12 ({pol['alignment']}/100) e apoio no Conselho +4, "
        f"com desgaste de -4 em Governança e custo de R$ 0,25 mi."
    )

