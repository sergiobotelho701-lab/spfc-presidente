"""Mensagens raras e contextuais de Conselheiros, Membros do CA, Treinador e Jogadores."""

import random
from datetime import date
from . import politics, finance


def _days_between(d1: str | None, d2: str) -> int:
    if not d1:
        return 999
    y1, m1, dd1 = [int(x) for x in d1.split("-")]
    y2, m2, dd2 = [int(x) for x in d2.split("-")]
    return abs((date(y2, m2, dd2) - date(y1, m1, dd1)).days)


def maybe_generate_message(state: dict) -> dict | None:
    """Gera no máximo 1 mensagem contextual a cada ~20-30 dias (rara, não intrusiva)."""
    msgs = state.setdefault("messages", [])
    last_date = state.get("last_message_date")
    if _days_between(last_date, state["date"]) < 32:
        return None
    # Mantém a taxa rara (~10% por dia após o cooldown -> ~7 a 9 mensagens por temporada)
    if random.random() > 0.10:
        return None

    pol = state["politics"]
    fb = state["football"]
    fin = state["finance"]
    eff = finance.budget_area_effects(state)
    cands = []

    # 1. Mensagem de membro do Conselho de Administração (real, incluindo independentes)
    ca_others = [m for m in pol["ca_members"] if m.get("origem") != "Diretoria Eleita"]
    if ca_others:
        m_ca = random.choice(ca_others)
        if finance.total_debt(fin) > 950 or fin["salary_delay_months"] > 0:
            cands.append({
                "sender_type": "ca",
                "sender_name": m_ca["name"],
                "sender_role": f"Conselho de Administração ({m_ca['origem']})",
                "ca_name": m_ca["name"],
                "subject": "Preocupação com o perfil de endividamento e fluxo de caixa",
                "body": (
                    f"Presidente, na preparação para a próxima reunião mensal do CA (Art. 104), "
                    f"noto que nossa dívida segue em R$ {finance.total_debt(fin):.0f} mi com juros mensais de "
                    f"R$ {finance.monthly_debt_interest(fin):.1f} mi. Precisamos priorizar alongamento bancário e disciplina na próxima peça orçamentária."
                ),
                "choices": [
                    {"id": "ca_compromisso", "label": "Confirmar meta firme de desalavancagem na próxima reunião do CA",
                     "hint": "+Alinhamento do conselheiro no CA e +2 Governança."},
                    {"id": "ca_equilibrio", "label": "Responder que o clube equilibrará contas sem sacrificar o futebol",
                     "hint": "Mantém autonomia com pequeno ajuste de alinhamento."},
                ],
            })
        else:
            cands.append({
                "sender_type": "ca",
                "sender_name": m_ca["name"],
                "sender_role": f"Conselho de Administração ({m_ca['origem']})",
                "ca_name": m_ca["name"],
                "subject": "Pauta estratégica para o Conselho de Administração",
                "body": (
                    "Presidente, os indicadores de governança estão evoluindo. Gostaria de sugerir que "
                    "levemos à próxima reunião ordinária do CA um plano comercial para preencher os espaços livres "
                    "da camisa e do MorumBIS com contratos plurianuais."
                ),
                "choices": [
                    {"id": "ca_compromisso", "label": "Acolher a sugestão e incluí-la na ordem do dia",
                     "hint": "+Alinhamento no CA e +2 Governança."},
                    {"id": "ca_equilibrio", "label": "Agradecer e delegar a avaliação à Diretoria Executiva",
                     "hint": "Resposta institucional neutra."},
                ],
            })

    # 2. Mensagem de um dos 260 Conselheiros individuais do Conselho Deliberativo
    cs = [c for c in pol["councilors"] if c["role"] not in ("Presidente Eleito", "Vice-Presidente Eleito")]
    if cs:
        social_cut = fin["budget"].get("Clube social (custeio)", 90.0) < 84.0
        pool_c = [c for c in cs if c["faction"] == "tradicao"] if social_cut else cs
        cons = random.choice(pool_c or cs)
        fac_name = next((f["name"] for f in pol["factions"] if f["id"] == cons["faction"]), cons["faction"])
        if social_cut:
            subj = "Reclamação de associados sobre manutenção da Sede Social"
            body = (
                f"Presidente, falo como {cons['role']} (matrícula #{cons['id']}, {fac_name}). "
                f"Os associados do clube social estão sentindo o aperto na verba da sede (R$ {fin['budget']['Clube social (custeio)']:.0f} mi/ano). "
                "Peço atenção no próximo orçamento para não perdermos apoio na Assembleia Geral."
            )
        elif fb["streak"] <= -2:
            subj = "Cobrança nos bastidores do Conselho após sequência ruim"
            body = (
                f"Presidente, aqui é {cons['name']} (#{cons['id']}, {fac_name}). "
                "O clima nos corredores do Morumbi pesou depois dos últimos tropeços em campo. "
                "Vários conselheiros querem ouvir sua avaliação sobre o trabalho da comissão técnica."
            )
        else:
            subj = "Articulação de pautas institucionais no plenário"
            body = (
                f"Presidente, sou {cons['name']} (matrícula #{cons['id']}, {fac_name}). "
                "Acompanhei as últimas movimentações da Diretoria e coloco nosso mandato à disposição "
                "para dialogar sobre os próximos projetos no Conselho Deliberativo."
            )
        cands.append({
            "sender_type": "conselheiro",
            "sender_name": cons["name"],
            "sender_role": f"{cons['role']} • Mat. #{cons['id']} ({fac_name})",
            "councilor_id": cons["id"],
            "faction_id": cons["faction"],
            "subject": subj,
            "body": body,
            "choices": [
                {"id": "cd_dialogo", "label": "Convidar para café no gabinete e ouvir as demandas",
                 "hint": "+Apoio individual do conselheiro e leve ganho no grupo."},
                {"id": "cd_firme", "label": "Responder por ofício reforçando a autonomia da Diretoria",
                 "hint": "+1 Governança; resposta seca pode esfriar o conselheiro."},
            ],
        })

    # 3. Mensagem do Treinador (conectada aos pedidos de Scout / DM / Cotia)
    coach = fb["coach"]
    reqs = fb.get("scout", {}).get("coach_requests", [])
    req_txt = reqs[0]["desc"] if reqs else "equilíbrio físico e técnico no elenco"
    if eff["injury_mult"] > 1.15:
        c_subj = "Preocupação da comissão técnica com o Departamento Médico"
        c_body = (
            f"Presidente, o orçamento enxuto de CT/DM está dificultando a recuperação entre jogos de quarta e domingo. "
            f"Estamos perdendo intensidade na nossa proposta de jogo."
        )
    else:
        c_subj = "Relatório da comissão técnica sobre elenco e Scout"
        c_body = (
            f"Presidente, passei ao Departamento de Scout nossa prioridade atual: {req_txt}. "
            f"Também estamos acompanhando os garotos de Cotia no dia a dia — subirei quem estiver pronto."
        )
    cands.append({
        "sender_type": "tecnico",
        "sender_name": coach["name"],
        "sender_role": f"Treinador Principal ({coach['preferred_formation']})",
        "subject": c_subj,
        "body": c_body,
        "choices": [
            {"id": "tec_apoiar", "label": "Dar respaldo público ao planejamento da comissão técnica",
             "hint": "+Moral do elenco e confiança da comissão."},
            {"id": "tec_cobrar", "label": "Cobrar aproveitamento máximo das peças atuais e resultados",
             "hint": "Pressiona a comissão; pode baixar um pouco a moral se o time estiver mal."},
        ],
    })

    # 4. Mensagem de Jogador do elenco (capitão/veterano ou jovem)
    veterans = sorted([p for p in fb["squad"] if p["age"] >= 30], key=lambda x: x["ovr"], reverse=True)
    leader = veterans[0] if veterans else fb["squad"][0]
    if fin["salary_delay_months"] > 0 or eff["payroll_shortfall_pct"] > 0:
        p_subj = "Conversa reservada sobre direitos de imagem do elenco"
        p_body = (
            f"Presidente, falo em nome do vestiário. O atraso nos direitos de imagem está gerando "
            "muita inquietação entre os atletas. Precisamos de uma previsão transparente de regularização."
        )
        p_choices = [
            {"id": "jog_transp", "label": "Reunir o elenco e apresentar cronograma realista de quitação",
             "hint": "Contém parte da queda de moral (+4 Moral do elenco)."},
            {"id": "jog_rigido", "label": "Reforçar que o momento exige sacrifício de todos pelo clube",
             "hint": "Sem custo financeiro, mas desgaste leve no vestiário (-3 Moral)."},
        ]
    else:
        p_subj = "Ambiente do vestiário e foco nas competições"
        p_body = (
            f"Presidente, passando para dizer que o grupo está fechado com o projeto do {coach['name']}. "
            "Manter os compromissos em dia tem feito diferença na nossa concentração antes dos jogos."
        )
        p_choices = [
            {"id": "jog_transp", "label": "Elogiar a liderança do grupo e reforçar o apoio da diretoria",
             "hint": "+3 Moral para o elenco."},
            {"id": "jog_rigido", "label": "Agradecer e lembrar que a cobrança por títulos continua alta",
             "hint": "Mantém foco (+1 Moral)."},
        ]
    cands.append({
        "sender_type": "jogador",
        "sender_name": leader["name"],
        "sender_role": f"Atleta ({leader['pos']}, {leader['age']} anos — Liderança do Elenco)",
        "player_id": leader["id"],
        "subject": p_subj,
        "body": p_body,
        "choices": p_choices,
    })

    # Prioriza mensagens contextuais de alerta se houver crise, senão sorteia entre os 4 tipos
    chosen = random.choice(cands)
    mid = state.get("next_msg_id", 1)
    state["next_msg_id"] = mid + 1
    msg = {
        "id": mid,
        "date": state["date"],
        "read": False,
        "status": "pendente",
        "reply_note": None,
        **chosen,
    }
    msgs.insert(0, msg)
    state["messages"] = msgs[:30]
    state["last_message_date"] = state["date"]
    return msg


def reply_message(state: dict, msg_id: int, choice_id: str) -> tuple[bool, str]:
    msgs = state.get("messages", [])
    msg = next((m for m in msgs if m["id"] == msg_id), None)
    if not msg:
        return False, "Mensagem não encontrada."
    if msg["status"] != "pendente":
        return False, "Esta mensagem já foi respondida."

    note = "Resposta enviada."
    if msg["sender_type"] == "ca":
        m_ca = next((m for m in state["politics"]["ca_members"] if m["name"] == msg.get("ca_name")), None)
        if choice_id == "ca_compromisso":
            if m_ca:
                m_ca["alinhamento"] = min(98, m_ca["alinhamento"] + 6)
            state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 2)
            note = f"{msg['sender_name']} elogiou o alinhamento estratégico (+6 alinhamento no CA, +2 Governança)."
        else:
            if m_ca:
                m_ca["alinhamento"] = max(20, m_ca["alinhamento"] - 2)
            note = f"{msg['sender_name']} registrou sua posição institucional."

    elif msg["sender_type"] == "conselheiro":
        cons = next((c for c in state["politics"]["councilors"] if c["id"] == msg.get("councilor_id")), None)
        if choice_id == "cd_dialogo":
            if cons:
                cons["support"] = min(98.0, round(cons["support"] + 12.0, 1))
            if msg.get("faction_id"):
                politics.shift_faction_support(state, msg["faction_id"], 2.0)
            note = f"Reunião produtiva com {msg['sender_name']} (+12 apoio individual e +2 no grupo)."
        else:
            if cons:
                cons["support"] = max(5.0, round(cons["support"] - 6.0, 1))
            politics.sync_faction_counts(state["politics"])
            state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 1)
            note = f"Ofício enviado a {msg['sender_name']} (+1 Governança, leve desgaste com o conselheiro)."

    elif msg["sender_type"] == "tecnico":
        delta = 4 if choice_id == "tec_apoiar" else -2
        for p in state["football"]["squad"]:
            p["morale"] = max(15, min(98, p["morale"] + delta))
        note = f"Comunicação alinhada com {msg['sender_name']} ({delta:+d} moral do elenco)."

    elif msg["sender_type"] == "jogador":
        delta = 4 if choice_id == "jog_transp" else -2
        for p in state["football"]["squad"]:
            p["morale"] = max(15, min(98, p["morale"] + delta))
        note = f"Vestiário recebeu sua resposta via {msg['sender_name']} ({delta:+d} moral)."

    msg["read"] = True
    msg["status"] = "respondida"
    msg["reply_note"] = note
    return True, note
