"""Eventos estatutários, ritos do calendário e propostas comerciais/shows dinâmicos."""

import random
from . import politics, commercial


def maybe_trigger_event(state: dict) -> dict | None:
    """Verifica rito estatutário obrigatório ou evento dinâmico para a data atual."""
    if state.get("active_event") is not None:
        return state["active_event"]

    year, month, day = [int(x) for x in state["date"].split("-")]
    flags = state["event_flags"]

    # 1. Rito de março: Prestação de Contas anual no CD (Art. 62 'd', até 31/03)
    contas_key = f"contas_{year}"
    if month == 3 and day >= 15 and not flags.get(contas_key):
        flags[contas_key] = True
        ly = state["finance"]["last_year_result"]
        ev = {
            "id": contas_key,
            "kind": "rito_contas",
            "tag": "Rito Estatutário — Art. 62 'd'",
            "title": f"Votação do Balanço e Contas de {ly['year']} no Conselho Deliberativo",
            "body": (
                f"O Conselho Deliberativo foi convocado para deliberar sobre as demonstrações financeiras de {ly['year']}. "
                f"Resultado apurado: receita R$ {ly['rev']:.0f} mi, despesa R$ {ly['exp']:.0f} mi "
                f"(resultado: R$ {ly['net']:+.0f} mi). Parecer do Conselho Fiscal: {ly['cf_parecer']}. "
                f"Auditoria independente: {ly['auditoria']}."
            ),
            "choices": [
                {"id": "defender_transparencia", "label": "Apresentar plano detalhado de metas e pedir aprovação",
                 "hint": "Agrada Renovação e CF; depende da governança."},
                {"id": "articular_base", "label": "Articular politicamente com a Mesa Diretora e lideranças",
                 "hint": "Reforça votos na base, mas custa 4 pts de governança."},
                {"id": "assumir_ressalvas", "label": "Reconhecer falhas e firmar termo de ajuste com o CF",
                 "hint": "Ganha respeito do CF e Oposição (+5 Governança)."},
            ],
        }
        state["active_event"] = ev
        return ev

    # 2. Crise de Impeachment (Arts. 79 e 112) se risco >= 78
    imp_key = f"impeachment_{year}_{month}"
    if state["politics"]["impeachment_risk"] >= 78 and not flags.get(imp_key):
        flags[imp_key] = True
        ev = {
            "id": imp_key,
            "kind": "impeachment",
            "tag": "Crise Institucional — Arts. 79 e 112",
            "title": "Pedido de Destituição Protocolado no Conselho Deliberativo!",
            "body": (
                "50 conselheiros protocolaram pedido fundamentado de destituição da Presidência (Art. 63 'b' e Art. 79). "
                "O Conselho Consultivo foi ouvido e o CD foi convocado extraordinariamente. A cassação exige 2/3 "
                "dos 260 conselheiros (Art. 112) e posterior ratificação em Assembleia Geral."
            ),
            "choices": [
                {"id": "defesa_tecnica", "label": "Fazer defesa presencial no plenário e enfrentar a votação",
                 "hint": "Resultado depende do voto nominal dos 260 conselheiros."},
                {"id": "acordo_cargos", "label": "Negociar pacto emergencial de governabilidade nos bastidores",
                 "hint": "Reduz votos pela cassação, mas custa 8 pts de governança."},
            ],
        }
        state["active_event"] = ev
        return ev

    # 2b. Crise de Liquidez Corrente (ILC < 0,40) — uma vez por trimestre se permanecer crítico
    from . import finance as _fin
    ilc_info = _fin.compute_ilc(state["finance"])
    ilc_key = f"ilc_crisis_{year}_{month // 3}"
    if ilc_info["crisis"] and state["finance"]["cash"] < 12.0 and not flags.get(ilc_key) and month >= 2:
        flags[ilc_key] = True
        ev = {
            "id": ilc_key,
            "kind": "crise_ilc",
            "tag": f"Crise de Liquidez — ILC {ilc_info['ilc']:.2f} (< 0,40)",
            "title": "Alerta Vermelho de Liquidez no MorumBIS (Imprensa e Bancos Pressionam)",
            "body": (
                f"O Índice de Liquidez Corrente caiu para {ilc_info['ilc']:.2f} (Caixa R$ {ilc_info['cash']:.1f} mi + "
                f"Recebíveis 12m R$ {ilc_info['receivables_12m']:.1f} mi contra Passivos Curto Prazo R$ "
                f"{ilc_info['bank_short_term'] + ilc_info['delayed_salaries']:.1f} mi). A imprensa noticia risco "
                f"de novos atrasos nos direitos de imagem e os bancos ameaçam elevar o spread."
            ),
            "choices": [
                {"id": "fidc_emerg", "label": "Antecipar o próximo recebível via FIDC imediatamente",
                 "hint": "Gera liquidez imediata no caixa pagando deságio de FIDC na DRE."},
                {"id": "credito_curto", "label": "Captar linha emergencial bancária de R$ 35 mi (CDI + Spread)",
                 "hint": "Reforça o caixa hoje, mas aumenta a Cesta Bancária e o serviço da dívida."},
                {"id": "segurar_imagem", "label": "Segurar desembolso e adiar direitos de imagem",
                 "hint": "Evita dívida bancária cara, mas derruba moral do elenco e gera risco de CNRD."},
            ],
        }
        state["active_event"] = ev
        return ev

    # 3. Eventos dinâmicos (checados apenas em dias espaçados, chance baixa ~4.5% por dia)
    if random.random() > 0.045:
        return None

    pool = []

    # Estudo de SAF / Separação do Futebol (Art. 170)
    if not state["statute"]["estudo_saf_concluido"] and not flags.get("estudo_saf_proposto") and month >= 2:
        pool.append(("estudo_saf_proposto", {
            "id": "estudo_saf_proposto",
            "kind": "estudo_saf",
            "tag": "Disposição Transitória — Art. 170",
            "title": "Contratar Estudo Independente de Viabilidade de SAF",
            "body": (
                "Conforme previsto no Art. 170 do Estatuto, uma consultoria internacional ofereceu elaborar "
                "o estudo técnico comparando modelos de separação entre futebol e clube social / SAF por R$ 4,0 mi."
            ),
            "choices": [
                {"id": "contratar", "label": "Contratar estudo independente (R$ 4,0 mi — exige aval do CA)",
                 "hint": "Desbloqueia reformas de SAF no Estatuto e +6 Governança."},
                {"id": "adiar", "label": "Adiar o estudo por enquanto para preservar o caixa",
                 "hint": "Agrada a ala Tradição Tricolor."},
            ],
        }))

    # Show dinâmico no MorumBIS (valor e desgaste variam a cada proposta!)
    show_key = f"show_morumbis_{year}_{month // 2}"
    if not flags.get(show_key) and month in (2, 3, 4, 5, 8, 9, 10, 11):
        sh = commercial.generate_dynamic_show_offer(state)
        pool.append((show_key, {
            "id": show_key,
            "kind": "show_morumbis",
            "tag": f"MorumBIS & Shows — {sh['tier']}",
            "title": f"Proposta de Show no MorumBIS: {sh['act']} (R$ {sh['fee']:.1f} mi)",
            "body": (
                f"A produtora apresentou oferta líquida de R$ {sh['fee']:.1f} milhões para realizar '{sh['act']}' "
                f"no MorumBIS. O departamento de futebol alerta para desgaste estimado de -{sh['fitness_hit']}% "
                f"no físico/gramado."
            ),
            "meta": sh,
            "choices": [
                {"id": "aceitar", "label": f"Fechar o show (+R$ {sh['fee']:.1f} mi no caixa)",
                 "hint": f"Receita extra imediata; desgaste de -{sh['fitness_hit']}% no elenco."},
                {"id": "recusar", "label": "Recusar para priorizar o gramado e a sequência esportiva",
                 "hint": "+3 Torcida e mantém elenco descansado."},
            ],
        }))

    # Pedido de informações de conselheiros (Art. 75)
    ped_key = f"pedido_info_{year}_{month // 3}"
    if not flags.get(ped_key):
        pool.append((ped_key, {
            "id": ped_key,
            "kind": "pedido_info",
            "tag": "Fiscalização — Art. 75",
            "title": "Requerimento Formal de Informações da Oposição no Conselho",
            "body": (
                "Conselheiros da Oposição Independente protocolaram pedido de acesso a contratos de intermediação "
                "e extratos de fluxo de caixa (Art. 75 e Art. 138 §3º). Como a Presidência responde?"
            ),
            "choices": [
                {"id": "publicar_tudo", "label": "Responder integralmente e publicar no Portal da Transparência",
                 "hint": "+6 Governança e melhora apoio na Renovação e Oposição."},
                {"id": "sigilo_parcial", "label": "Entregar apenas o mínimo obrigatório sob sigilo",
                 "hint": "-3 Governança; leve desgaste com a Oposição."},
            ],
        }))

    if not pool:
        return None
    key, ev = random.choice(pool)
    flags[key] = True
    state["active_event"] = ev
    return ev


def resolve_event(state: dict, choice_id: str) -> list[str]:
    ev = state.get("active_event")
    if not ev:
        return ["Nenhum evento pendente."]

    kind = ev["kind"]
    notes = []
    pol = state["politics"]
    met = state["metrics"]
    fin = state["finance"]

    if kind == "rito_contas":
        merit = 6 if fin["last_year_result"]["net"] >= 0 else -6
        if choice_id == "defender_transparencia":
            merit += (met["governanca"] - 55) * 0.35
            fw = {"renovacao": 15, "oposicao": 8}
        elif choice_id == "articular_base":
            merit += 10
            met["governanca"] = max(5, met["governanca"] - 4)
            fw = {"base": 18, "anterior": 12, "renovacao": -10}
        else:
            merit += 4
            met["governanca"] = min(100, met["governanca"] + 5)
            pol["cf_alert_level"] = max(0, pol["cf_alert_level"] - 10)
            fw = {"renovacao": 12, "oposicao": 12}

        res = politics.simulate_cd_vote(
            state,
            f"Aprovação das Contas de {fin['last_year_result']['year']} (Art. 62 'd')",
            quorum_type="simples", faction_weights=fw, merit_bonus=merit,
        )
        fin["last_year_result"]["voted"] = True
        if res["approved"]:
            notes.append(f"Contas APROVADAS no Conselho Deliberativo ({res['yes']} x {res['no']})!")
            met["governanca"] = min(100, met["governanca"] + 4)
        else:
            notes.append(f"Contas REPROVADAS no Conselho Deliberativo ({res['yes']} x {res['no']})! Forte desgaste.")
            met["governanca"] = max(5, met["governanca"] - 8)
            pol["impeachment_risk"] = min(100, pol["impeachment_risk"] + 18)
            for f in pol["factions"]:
                politics.shift_faction_support(state, f["id"], -6.0)

    elif kind == "impeachment":
        extra = 0.0
        if choice_id == "acordo_cargos":
            extra = -14.0
            met["governanca"] = max(5, met["governanca"] - 8)
            notes.append("Acordo emergencial articulado nos bastidores.")

        res = politics.simulate_cd_vote(
            state, "Pedido de Destituição do Presidente Eleito (Art. 112)",
            quorum_type="dois_tercos", merit_bonus=extra, procedure="secreto", invert_support=True,
        )
        if res["approved"]:
            age = politics.simulate_age_vote(
                state, "Ratificação de Destituição do Presidente (Art. 112 §1º)",
                base_support=max(25.0, 95.0 - met["associados"]),
            )
            if age["approved"]:
                state["game_over"] = {
                    "reason": "impeachment",
                    "title": "Mandato Cassado pelo Conselho e Assembleia Geral",
                    "detail": (
                        f"O CD aprovou a destituição por {res['yes']} x {res['no']} e a AGE ratificou "
                        f"por {age['yes']} x {age['no']} (Art. 112)."
                    ),
                }
                notes.append("DESTITUIÇÃO RATIFICADA na Assembleia Geral. Fim de mandato.")
            else:
                pol["impeachment_risk"] = 35
                notes.append(
                    f"CD votou pela cassação ({res['yes']} x {res['no']}), mas a Assembleia Geral REJEITOU "
                    f"({age['yes']} x {age['no']})! Você reassume (Art. 112 §1º)."
                )
        else:
            pol["impeachment_risk"] = max(15, pol["impeachment_risk"] - 35)
            notes.append(f"Pedido de destituição ARQUIVADO ({res['yes']} votos; necessários {res['needed']}).")

    elif kind == "estudo_saf":
        if choice_id == "contratar":
            if fin["cash"] < 4.0:
                notes.append("Caixa insuficiente (precisa de R$ 4,0 mi). O estudo foi adiado.")
            else:
                ca_res = politics.simulate_ca_vote(state, "Estudo Independente de Viabilidade de SAF (Art. 170)", tech_merit=12.0)
                if ca_res["approved"]:
                    fin["cash"] = round(fin["cash"] - 4.0, 2)
                    state["statute"]["estudo_saf_concluido"] = True
                    met["governanca"] = min(100, met["governanca"] + 6)
                    notes.append(
                        f"Estudo aprovado pelo CA ({ca_res['yes']} x {ca_res['no']}) e concluído! "
                        "Reformas societárias/SAF agora desbloqueadas no Estatuto."
                    )
                else:
                    notes.append(f"CA rejeitou a contratação do estudo ({ca_res['yes']} x {ca_res['no']}).")
        else:
            politics.shift_faction_support(state, "tradicao", 4.0)
            notes.append("Estudo adiado. A ala tradicional elogiou a cautela.")

    elif kind == "pedido_info":
        if choice_id == "publicar_tudo":
            met["governanca"] = min(100, met["governanca"] + 6)
            politics.shift_faction_support(state, "renovacao", 4.0)
            politics.shift_faction_support(state, "oposicao", 5.0)
            notes.append("Documentos publicados no Portal da Transparência (+6 Governança).")
        else:
            met["governanca"] = max(5, met["governanca"] - 3)
            politics.shift_faction_support(state, "oposicao", -4.0)
            notes.append("Resposta restrita enviada sob confidencialidade.")

    elif kind == "show_morumbis":
        sh = ev.get("meta") or {"act": "Show no MorumBIS", "fee": 8.0, "fitness_hit": 4, "tier": "Show"}
        if choice_id == "aceitar":
            fee = float(sh["fee"])
            fin["cash"] = round(fin["cash"] + fee, 2)
            fin["dre_ytd"]["shows_eventos"] = round(fin["dre_ytd"]["shows_eventos"] + fee, 2)
            fin["cf_ytd"]["entradas_premiacoes"] = round(fin["cf_ytd"]["entradas_premiacoes"] + fee, 2)
            fin["ytd_rev"]["Estádio e eventos"] = round(fin["ytd_rev"].get("Estádio e eventos", 0.0) + fee, 2)
            state["commercial"]["shows_history"].insert(0, {"date": state["date"], "act": sh["act"], "fee": fee})
            state["commercial"]["next_home_alt_stadium"] = state["commercial"].get("next_home_alt_stadium", 0) + 1
            for p in state["football"]["squad"]:
                p["fitness"] = max(40, p["fitness"] - int(sh["fitness_hit"]))
            notes.append(
                f"Show '{sh['act']}' confirmado no MorumBIS (+R$ {fee:.1f} mi)! "
                "Atenção: o próximo jogo como mandante terá mando alternativo/capacidade reduzida (menor bilheteria e fator casa)."
            )
        else:
            met["torcida"] = min(100, met["torcida"] + 3)
            notes.append("Show recusado para preservar o gramado e o mando do MorumBIS (+3 Torcida).")

    elif kind == "crise_ilc":
        from . import finance as _fin
        if choice_id == "fidc_emerg":
            if fin["receivables"]:
                ok, msg = _fin.anticipate_receivable_fidc(state, fin["receivables"][0]["id"])
                notes.append(msg)
            else:
                notes.append("Não há recebíveis elegíveis para antecipação no momento — o aperto de caixa continua.")
        elif choice_id == "credito_curto":
            fin["cash"] = round(fin["cash"] + 35.0, 2)
            fin["debt"]["bancaria"]["saldo"] = round(fin["debt"]["bancaria"]["saldo"] + 36.5, 2)
            fin["cf_ytd"]["entradas_antecipacoes"] = round(fin["cf_ytd"]["entradas_antecipacoes"] + 35.0, 2)
            fin["macro"]["spread_risco_anual"] = round(min(8.5, fin["macro"]["spread_risco_anual"] + 0.35), 2)
            notes.append("Crédito bancário emergencial captado: +R$ 35,0 mi no caixa (Cesta Bancária +R$ 36,5 mi).")
        else:
            fin["salary_delay_months"] = min(6, fin["salary_delay_months"] + 1)
            fin["unpaid_salary_balance"] = round(fin["unpaid_salary_balance"] + 12.0, 2)
            fin["cnrd_cases"] += 1
            for p in state["football"]["squad"]:
                p["morale"] = max(15, p["morale"] - 8)
            notes.append("Direitos de imagem adiados: moral do elenco despencou e 1 nova ação foi aberta na CNRD.")

    state["active_event"] = None
    return notes
