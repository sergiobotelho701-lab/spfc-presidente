"""Comunicação Procedural Combinatória & Diretoria Executiva Ativa (v7):
- Substitui mensagens estáticas por um gerador modular combinando:
    Tópico (elenco, comissão, calendário, finanças, base, desempenho, arbitragem, infraestrutura, scout)
    × Tom (elogio, alerta, crítica, cobrança)
    × Contexto vivo (sequência de resultados, promessas feitas, diretrizes de base, decisões anteriores);
- Ramificações condicionais desbloqueadas apenas mediante decisões/promessas prévias do presidente;
- Diretores Executivos contratados iniciam interações periódicas coerentes com seus perfis e cargos;
- Controle de assinaturas recentes para eliminar repetições.
"""

import random
from datetime import date
from . import data, politics, finance


def _days_between(d1: str | None, d2: str) -> int:
    if not d1:
        return 999
    y1, m1, dd1 = [int(x) for x in d1.split("-")]
    y2, m2, dd2 = [int(x) for x in d2.split("-")]
    return abs((date(y2, m2, dd2) - date(y1, m1, dd1)).days)


def _tone_opening(tone: str, sender_name: str, role_short: str) -> str:
    openings = {
        "elogio": [
            f"Presidente, registro um reconhecimento direto da nossa área ({role_short}):",
            f"Presidente, passo para destacar o momento positivo sob sua condução:",
            f"Presidente, vale pontuar o bom reflexo das últimas decisões:",
        ],
        "alerta": [
            f"Presidente, aciono um alerta preventivo da {role_short}:",
            f"Presidente, antes que o cenário se agrave, preciso dividir um diagnóstico técnico:",
            f"Presidente, os indicadores desta semana pedem atenção imediata:",
        ],
        "critica": [
            f"Presidente, preciso ser franco sobre o desgaste recente observado na {role_short}:",
            f"Presidente, há uma insatisfação concreta que não podemos mais ignorar:",
            f"Presidente, com todo respeito institucional, discordo do rumo recente neste ponto:",
        ],
        "cobranca": [
            f"Presidente, venho cobrar um posicionamento objetivo sobre compromisso assumido:",
            f"Presidente, o momento exige resposta firme e imediata da Presidência:",
            f"Presidente, preciso de uma definição clara ainda esta semana:",
        ],
    }
    return random.choice(openings.get(tone, openings["alerta"]))


def _build_coach_message(state: dict, recent_sigs: list[str]) -> dict | None:
    fb = state["football"]
    coach = fb["coach"]
    fin = state["finance"]
    eff = finance.budget_area_effects(state)
    flags = state.setdefault("communication_flags", {})
    streak = int(fb.get("streak", 0))
    losses = int(fb.get("consecutive_losses", 0))
    ready_waiting = [y for y in fb.get("cotia_academy", []) if y.get("readiness", 0) >= 84]
    separated = [p for p in fb["squad"] if p.get("separated")]
    ref_hist = (fb.get("refereeing") or {}).get("history", [])
    recent_ref_err = next((r for r in ref_hist[:2] if r.get("error_against_spfc") and not r.get("complained")), None)

    candidates = []

    # Ramificação condicional 1: Promessa de reforços na contratação do técnico!
    if "orcamento_reforcos" in coach.get("promises", []) and fin["ytd_exp"].get("Contratações", 0.0) < 15.0:
        sig = "tecnico:promessa_reforcos:cobranca"
        if sig not in recent_sigs:
            candidates.append((sig, "cobranca", "elenco", {
                "subject": "Cobrança sobre promessa de reforços feita na negociação",
                "body": (
                    f"{_tone_opening('cobranca', coach['name'], 'Comissão Técnica')} "
                    f"Quando assinei o contrato, combinamos reforços pontuais conforme o relatório do Scout. "
                    f"Até agora gastamos apenas R$ {fin['ytd_exp'].get('Contratações', 0.0):.1f} mi e o elenco sente falta de peças-chave."
                ),
                "choices": [
                    {"id": "tec_prometer_mercado", "label": "Confirmar que o Scout já mapeou alvos e priorizar reforço",
                     "hint": "+6 Relação com Técnico; ativa cobrança futura se não contratar."},
                    {"id": "tec_ajustar_expectativa", "label": "Explicar que a prioridade agora é saúde financeira e Cotia",
                     "hint": "+2 Governança; -4 Relação com Técnico."},
                ],
                "deep_link": {"screen": "mercado", "sub": "scout", "label": "Abrir Mercado & Scout →"},
            }))

    # Ramificação condicional 2: Diretriz de base emitida pelo presidente!
    y_dir = fb.get("youth_directive", "autonomia")
    if y_dir == "usar_mais" and ready_waiting:
        sig = "tecnico:base_diretriz:alerta"
        if sig not in recent_sigs:
            y0 = ready_waiting[0]
            candidates.append((sig, "alerta", "base", {
                "subject": f"Retorno sobre diretriz da Base — {y0['name']} ({y0['pos']})",
                "body": (
                    f"{_tone_opening('alerta', coach['name'], 'Comissão Técnica')} "
                    f"Segui sua orientação de dar espaço à Base de Cotia. {y0['name']} já atingiu {y0['readiness']}% de prontidão "
                    f"e deve ganhar minutos nos próximos jogos — mas peço respaldo caso haja oscilação natural de um jovem."
                ),
                "choices": [
                    {"id": "tec_apoiar", "label": "Garantir respaldo total para maturação dos garotos",
                     "hint": "+5 Relação Técnico, +3 Moral dos jovens de Cotia."},
                    {"id": "tec_cobrar", "label": "Pedir equilíbrio: minutos sim, mas sem perder resultados",
                     "hint": "Mantém cobrança equilibrada (+1 Governança)."},
                ],
                "deep_link": {"screen": "cotia", "sub": "academia", "label": "Ver Base de Cotia →"},
            }))

    # Ramificação condicional 3: Erro grave de arbitragem recente sem ofício na CBF!
    if recent_ref_err:
        sig = f"tecnico:arbitragem:{recent_ref_err['id']}"
        if sig not in recent_sigs:
            candidates.append((sig, "critica", "arbitragem", {
                "subject": f"Desabafo da comissão sobre arbitragem de {recent_ref_err['name']}",
                "body": (
                    f"{_tone_opening('critica', coach['name'], 'Comissão Técnica')} "
                    f"A atuação de {recent_ref_err['name']} (nota {recent_ref_err['rating']}) contra o {recent_ref_err['opp']} "
                    f"prejudicou diretamente nosso trabalho em campo ({recent_ref_err.get('capital_error', 'erro capital')}). "
                    "O vestiário espera um posicionamento duro da diretoria junto à CBF."
                ),
                "choices": [
                    {"id": "tec_apoiar", "label": "Prometer ação institucional firme na Comissão de Arbitragem da CBF",
                     "hint": "+4 Moral do elenco e +4 Relação com Técnico."},
                    {"id": "tec_cobrar", "label": "Orientar a comissão a manter foco interno sem transferir culpa",
                     "hint": "+2 Governança; -3 Relação com Técnico."},
                ],
                "deep_link": {"screen": "tecnico", "sub": "arbitragem", "label": "Abrir Arbitragem / CBF →"},
            }))

    # Tópicos combinatórios por contexto (Desempenho, Calendário, Elenco/Afastados, DM)
    if losses >= 2:
        sig = f"tecnico:desempenho:alerta:{losses}"
        if sig not in recent_sigs:
            candidates.append((sig, "alerta", "desempenho", {
                "subject": f"Diagnóstico tático após {losses} derrotas consecutivas",
                "body": (
                    f"{_tone_opening('alerta', coach['name'], 'Comissão Técnica')} "
                    f"Reconheço que a sequência negativa ({losses} tropeços) aumentou a pressão externa. "
                    f"Estou ajustando a intensidade do {coach['preferred_formation']} e conto com blindagem da diretoria no vestiário."
                ),
                "choices": [
                    {"id": "tec_apoiar", "label": "Dar respaldo público ao trabalho da comissão técnica",
                     "hint": "+5 Relação Técnico e +4 Moral do elenco."},
                    {"id": "tec_cobrar", "label": "Cobrar reação imediata nas próximas 3 rodadas",
                     "hint": "Pressiona a comissão (-4 Relação Técnico; +2 Governança)."},
                ],
                "deep_link": {"screen": "tecnico", "sub": "plano", "label": "Ver Tática & Modelo →"},
            }))
    elif streak >= 3:
        sig = f"tecnico:desempenho:elogio:{streak}"
        if sig not in recent_sigs:
            candidates.append((sig, "elogio", "desempenho", {
                "subject": f"Evolução tática na série de {streak} vitórias seguidas",
                "body": (
                    f"{_tone_opening('elogio', coach['name'], 'Comissão Técnica')} "
                    f"O grupo assimilou bem o modelo ({coach['preferred_formation']}) e a resposta física nos treinos "
                    "no CT da Barra Funda elevou nossa competitividade. Manter o calendário organizado será decisivo."
                ),
                "choices": [
                    {"id": "tec_apoiar", "label": "Parabenizar a comissão e reforçar apoio ao planejamento",
                     "hint": "+4 Moral do elenco e +3 Relação Técnico."},
                    {"id": "tec_cobrar", "label": "Elogiar, mas lembrar que ainda não ganhamos nada",
                     "hint": "Mantém pés no chão (+2 Moral)."},
                ],
                "deep_link": {"screen": "tecnico", "sub": "plano", "label": "Ver Tática →"},
            }))

    if separated:
        sp = separated[0]
        sig = f"tecnico:elenco:alerta:sep_{sp['id']}"
        if sig not in recent_sigs:
            candidates.append((sig, "alerta", "elenco", {
                "subject": f"Situação de {sp['name']} treinando em separado",
                "body": (
                    f"{_tone_opening('alerta', coach['name'], 'Comissão Técnica')} "
                    f"O afastamento de {sp['name']} evitou ruído nos treinos táticos, mas manter um contrato ativo fora "
                    "dos planos pesa na folha. Sugiro acelerar uma venda, empréstimo ou rescisão amigável."
                ),
                "choices": [
                    {"id": "tec_apoiar", "label": "Alinhar com o Jurídico a busca por saída imediata",
                     "hint": "+3 Relação Técnico e foco no grupo principal."},
                    {"id": "tec_cobrar", "label": "Reavaliar uma possível reintegração se o atleta se retratar",
                     "hint": "Mantém portas abertas sem desgaste."},
                ],
                "deep_link": {"screen": "elenco", "sub": "plantel", "label": "Gerir Elenco →"},
            }))

    if eff["injury_mult"] > 1.12 or sum(1 for p in fb["squad"] if p["injured"] > 0) >= 3:
        sig = "tecnico:calendario:critica:dm"
        if sig not in recent_sigs:
            candidates.append((sig, "critica", "calendario", {
                "subject": "Sobrecarga de calendário e impacto no Departamento Médico",
                "body": (
                    f"{_tone_opening('critica', coach['name'], 'Comissão Técnica')} "
                    "A sequência de jogos a cada 3 dias somada às limitações atuais do CT/DM está elevando a fadiga muscular. "
                    "Precisarei rodar o elenco em jogos menores e peço prioridade para modernizar o REFFIS Plus."
                ),
                "choices": [
                    {"id": "tec_apoiar", "label": "Autorizar rotação estratégica e estudar upgrade no CT",
                     "hint": "+4 Relação Técnico e +2 Moral."},
                    {"id": "tec_cobrar", "label": "Pedir força máxima sempre que possível nos jogos em casa",
                     "hint": "-3 Relação Técnico; +2 Torcida."},
                ],
                "deep_link": {"screen": "elenco", "sub": "dm", "label": "Ver Físico & DM →"},
            }))

    # Tópico dinâmico geral sobre Scout/Planejamento (evita repetição de frase única!)
    reqs = fb.get("scout", {}).get("coach_requests", [])
    req_txt = reqs[0]["desc"] if reqs else "equilíbrio físico e técnico"
    sig = f"tecnico:scout:alerta:{req_txt[:18]}"
    if sig not in recent_sigs:
        candidates.append((sig, "alerta", "scout", {
            "subject": f"Alinhamento mensal com o Scout ({reqs[0]['pos'] if reqs else 'Elenco'})",
            "body": (
                f"{_tone_opening('alerta', coach['name'], 'Comissão Técnica')} "
                f"Alinhei com a equipe multidisciplinar de Scout nossa lacuna prioritária: {req_txt}. "
                "Também sinalizei abertura para avaliar Oportunidades de Mercado se surgirem nomes acima da média."
            ),
            "choices": [
                {"id": "tec_apoiar", "label": "Validar os relatórios e respaldar o trabalho integrado",
                 "hint": "+3 Relação Técnico e +2 Moral."},
                {"id": "tec_cobrar", "label": "Lembrar que contratações precisam respeitar o teto orçamentário",
                 "hint": "+2 Governança; alinhamento realista."},
            ],
            "deep_link": {"screen": "mercado", "sub": "scout", "label": "Abrir Relatório do Scout →"},
        }))

    if not candidates:
        return None
    sig, tone, topic, payload = random.choice(candidates)
    return {
        "signature": sig,
        "topic": topic,
        "tone": tone,
        "sender_type": "tecnico",
        "sender_name": coach["name"],
        "sender_role": f"Treinador Principal ({coach['preferred_formation']})",
        **payload,
    }


def _build_executive_message(state: dict, recent_sigs: list[str]) -> dict | None:
    """Diretoria Executiva Ativa: diretores contratados iniciam interações coerentes com cargo e perfil."""
    pol = state["politics"]
    execs = pol.get("executives", [])
    if not execs:
        return None
    fin = state["finance"]
    fb = state["football"]
    ilc = finance.compute_ilc(fin)
    infra = state.get("infrastructure") or {}
    cands = []

    for ex in execs:
        role = ex["role"]
        perfil = ex.get("perfil", "tecnico")
        rlabel = data.EXEC_ROLES.get(role, role)

        if role == "financas":
            tone = "cobranca" if ilc["crisis"] else ("alerta" if ilc["ilc"] < 0.65 else "elogio")
            sig = f"exec:financas:{tone}:{int(ilc['ilc']*10)}"
            if sig not in recent_sigs:
                if ilc["crisis"] or ilc["ilc"] < 0.60:
                    body = (
                        f"{_tone_opening(tone, ex['name'], 'CFO')} "
                        f"Nosso ILC está em {ilc['ilc']:.2f} com caixa de R$ {fin['cash']:.1f} mi e juros de R$ {finance.monthly_debt_interest(fin):.1f} mi/mês. "
                        f"Como perfil {perfil}, recomendo {'segurar novas compras e renegociar bancos no CA' if perfil == 'conservador' else 'antecipar um recebível via FIDC e atacar a Cesta Bancária'}."
                    )
                else:
                    body = (
                        f"{_tone_opening('elogio', ex['name'], 'CFO')} "
                        f"A disciplina de caixa (ILC {ilc['ilc']:.2f}) abriu margem para acelerar a amortização extraordinária "
                        "da Cesta Bancária e reduzir o Spread de Risco ainda neste semestre."
                    )
                cands.append((sig, tone, "financas", ex, {
                    "subject": f"Parecer do CFO: {'Blindagem de Liquidez (ILC)' if ilc['ilc'] < 0.65 else 'Oportunidade de Desalavancagem'}",
                    "body": body,
                    "choices": [
                        {"id": "exec_acolher", "label": "Acolher recomendação técnica do CFO (+Governança / +Confiança)",
                         "hint": "+3 Governança, +2 Confiança Geral e alinhamento com a Diretoria Executiva."},
                        {"id": "exec_autonomia", "label": "Agradecer o relatório, mas manter decisão sob alçada presidencial",
                         "hint": "Preserva flexibilidade imediata sem alterar metas."},
                    ],
                    "deep_link": {"screen": "financas", "sub": "dividas", "label": "Abrir Finanças & Dívidas →"},
                }))

        elif role == "futebol":
            tone = "alerta" if fb.get("consecutive_losses", 0) >= 2 else "elogio"
            sig = f"exec:futebol:{tone}:{fb['coach']['name'][:10]}"
            if sig not in recent_sigs:
                body = (
                    f"{_tone_opening(tone, ex['name'], 'Dir. Futebol')} "
                    + (
                        f"Monitoro o desgaste do trabalho de {fb['coach']['name']} após os últimos resultados e já mapeei "
                        "opções vivas no Mercado de Treinadores caso precisemos agir."
                        if tone == "alerta" else
                        f"A integração entre {fb['coach']['name']} e o departamento de Scout está fluindo bem. "
                        "Recomendo reforçar nossa equipe de analistas (Dados/Tático) para ampliar o K_scout na janela."
                    )
                )
                cands.append((sig, tone, "elenco", ex, {
                    "subject": "Relatório Executivo de Futebol — Comissão & Mercado",
                    "body": body,
                    "choices": [
                        {"id": "exec_acolher", "label": "Autorizar o Diretor a aprofundar mapeamento estratégico",
                         "hint": "+2 Governança, +2 Moral elenco e +1 Confiança."},
                        {"id": "exec_autonomia", "label": "Pedir foco total no grupo atual antes de movimentar mercado",
                         "hint": "+3 Relação com Técnico atual."},
                    ],
                    "deep_link": {"screen": "mercado", "sub": "chefe", "label": "Gerir Equipe de Scout →"},
                }))

        elif role == "base":
            waiting = [y for y in fb.get("cotia_academy", []) if y.get("readiness", 0) >= 84]
            tone = "cobranca" if waiting else "elogio"
            sig = f"exec:base:{tone}:{len(waiting)}"
            if sig not in recent_sigs:
                if waiting:
                    names = ", ".join(y["name"] for y in waiting[:2])
                    body = (
                        f"{_tone_opening('cobranca', ex['name'], 'Dir. Cotia')} "
                        f"Temos {len(waiting)} joia(s) pronta(s) em Cotia ({names}) aguardando espaço! "
                        "Se o treinador não der minutos, corremos risco real de assédio externo e saída de graça. "
                        "Recomendo emitir a diretriz 'Utilizar mais a base' ao técnico."
                    )
                else:
                    body = (
                        f"{_tone_opening('elogio', ex['name'], 'Dir. Cotia')} "
                        "A safra Sub-20 está evoluindo dentro do cronograma no CFA Laudo Natel. "
                        "Investir na infraestrutura de Cotia ampliará nossa chance de captar talentos raros."
                    )
                cands.append((sig, tone, "base", ex, {
                    "subject": "Alerta Patrimonial de Cotia" if waiting else "Relatório de Formação — CFA Cotia",
                    "body": body,
                    "choices": [
                        {"id": "exec_acolher", "label": "Validar plano de proteção patrimonial das joias de Cotia",
                         "hint": "+2 Governança e +4 satisfação na base."},
                        {"id": "exec_autonomia", "label": "Deixar a transição estritamente no tempo do treinador",
                         "hint": "+2 Relação com Técnico; atenção ao risco de assédio."},
                    ],
                    "deep_link": {"screen": "cotia", "sub": "academia", "label": "Abrir Base de Cotia →"},
                }))

        elif role == "estadio":
            mor = (infra.get("assets") or {}).get("morumbis", {})
            cond = float(mor.get("condition", 74))
            tone = "alerta" if cond < 72 else "elogio"
            sig = f"exec:estadio:{tone}:{int(cond//10)}"
            if sig not in recent_sigs:
                body = (
                    f"{_tone_opening(tone, ex['name'], 'Dir. MorumBIS')} "
                    f"A conservação atual do Estádio do MorumBIS está em {cond:.0f}% (Nível {mor.get('level', 3)}/5). "
                    + (
                        "Recomendo manutenção preventiva ou modernização do gramado híbrido para não comprometer bilheteria e shows."
                        if cond < 72 else
                        "A operação de matchday e shows está equilibrada; quando o ILC permitir, podemos avaliar modernização de camarotes."
                    )
                )
                cands.append((sig, tone, "infraestrutura", ex, {
                    "subject": "Diagnóstico Estrutural do Estádio do MorumBIS",
                    "body": body,
                    "choices": [
                        {"id": "exec_acolher", "label": "Incluir o MorumBIS na pauta prioritária de Infraestrutura",
                         "hint": "+2 Governança e +2 conservação do gramado."},
                        {"id": "exec_autonomia", "label": "Segurar investimentos de arena até reduzir a dívida",
                         "hint": "+1 Confiança com credores."},
                    ],
                    "deep_link": {"screen": "infraestrutura", "sub": "ativos", "label": "Abrir Infraestrutura →"},
                }))

        elif role == "juridico":
            ref_errs = [r for r in (fb.get("refereeing") or {}).get("history", [])[:3] if r.get("error_against_spfc")]
            tone = "alerta" if (fin.get("cnrd_cases", 0) > 0 or ref_errs) else "elogio"
            sig = f"exec:juridico:{tone}:{len(ref_errs)}_{fin.get('cnrd_cases', 0)}"
            if sig not in recent_sigs:
                body = (
                    f"{_tone_opening(tone, ex['name'], 'Dir. Jurídico')} "
                    + (
                        f"Temos {fin.get('cnrd_cases', 0)} processo(s) na CNRD"
                        + (f" e registro recente de erro capital de arbitragem ({ref_errs[0]['name']})." if ref_errs else ".")
                        + " Recomendo postura técnica firme na CBF e priorização de acordos para evitar Transfer Ban."
                        if tone == "alerta" else
                        "Passivos jurídicos monitorados sem novas condenações na CNRD. Seguimos revisando cláusulas de distratos e contratos."
                    )
                )
                cands.append((sig, tone, "arbitragem" if ref_errs else "financas", ex, {
                    "subject": "Boletim Jurídico — CBF, CNRD e Contratos",
                    "body": body,
                    "choices": [
                        {"id": "exec_acolher", "label": "Autorizar atuação formal da pasta Jurídica",
                         "hint": "+3 Governança e respaldo institucional."},
                        {"id": "exec_autonomia", "label": "Manter abordagem discreta nos bastidores",
                         "hint": "+1 Governança; postura cautelosa."},
                    ],
                    "deep_link": {"screen": "tecnico" if ref_errs else "financas", "sub": "arbitragem" if ref_errs else "dividas", "label": "Abrir Painel →"},
                }))

        elif role in ("comercial", "compliance"):
            tone = "elogio" if state["metrics"]["governanca"] >= 62 else "alerta"
            sig = f"exec:{role}:{tone}"
            if sig not in recent_sigs:
                body = (
                    f"{_tone_opening(tone, ex['name'], rlabel)} "
                    + (
                        "Nossa credibilidade institucional tem impacto direto de 60% no Rating Comercial. "
                        "Sugiro prospectar os espaços livres da camisa/MorumBIS e manter relatórios de governança em dia."
                        if role == "comercial" else
                        "A transparência trimestral e o controle de desvio orçamentário são decisivos para manter o Conselho Fiscal alinhado e baixar o Spread bancário."
                    )
                )
                cands.append((sig, tone, "financas", ex, {
                    "subject": f"Recomendações da {rlabel}",
                    "body": body,
                    "choices": [
                        {"id": "exec_acolher", "label": "Aprovar diretriz proposta pela pasta",
                         "hint": "+3 Governança e +2 Confiança Geral."},
                        {"id": "exec_autonomia", "label": "Registrar recomendações para o próximo trimestre",
                         "hint": "Resposta neutra."},
                    ],
                    "deep_link": {"screen": "financas" if role == "comercial" else "poderes", "sub": "dividas" if role == "comercial" else "executiva", "label": "Ver Área →"},
                }))

    if not cands:
        return None
    sig, tone, topic, ex, payload = random.choice(cands)
    return {
        "signature": sig,
        "topic": topic,
        "tone": tone,
        "sender_type": "executivo",
        "sender_name": ex["name"],
        "sender_role": f"{data.EXEC_ROLES.get(ex['role'], ex['role'])} • Perfil {ex.get('perfil', 'técnico').capitalize()} (Nv. {ex['skill']})",
        "exec_role": ex["role"],
        **payload,
    }


def _build_player_message(state: dict, recent_sigs: list[str]) -> dict | None:
    fb = state["football"]
    fin = state["finance"]
    eff = finance.budget_area_effects(state)
    squad = fb["squad"]
    if not squad:
        return None

    cands = []
    # 1. Atraso salarial / imagem
    if fin["salary_delay_months"] > 0 or eff["payroll_shortfall_pct"] > 0:
        veterans = sorted([p for p in squad if p["age"] >= 30 and not p.get("separated")], key=lambda x: x["ovr"], reverse=True)
        leader = veterans[0] if veterans else squad[0]
        sig = f"jogador:financas:cobranca:{fin['salary_delay_months']}"
        if sig not in recent_sigs:
            cands.append((sig, "cobranca", "financas", leader, {
                "subject": "Cobrança do vestiário sobre direitos de imagem em aberto",
                "body": (
                    f"{_tone_opening('cobranca', leader['name'], 'Liderança do Elenco')} "
                    f"Falo pelos atletas: o atraso ({fin['salary_delay_months']} mês/meses) está afetando o foco nos treinos. "
                    "O grupo precisa de um cronograma concreto de regularização."
                ),
                "choices": [
                    {"id": "jog_transp", "label": "Reunir o elenco e apresentar cronograma transparente",
                     "hint": "+4 Moral do elenco e contenção de crise."},
                    {"id": "jog_rigido", "label": "Cobrar comprometimento profissional acima das dificuldades",
                     "hint": "-3 Moral do elenco; +1 Governança."},
                ],
                "deep_link": {"screen": "financas", "sub": "dividas", "label": "Gerir Cesta Operacional →"},
            }))

    # 2. Jovem de Cotia no profissional sem minutos
    unhappy_youth = [p for p in squad if p.get("cotia") and p["age"] <= 21 and p.get("apps", 0) == 0 and not p.get("separated") and fb.get("season_matches_played", 0) >= 5]
    if unhappy_youth:
        yp = unhappy_youth[0]
        sig = f"jogador:base:critica:{yp['id']}"
        if sig not in recent_sigs:
            yp_role = f"Atleta Cotia ({yp['pos']})"
            cands.append((sig, "critica", "base", yp, {
                "subject": f"Insatisfação por falta de minutos após promoção ({yp['name']})",
                "body": (
                    f"{_tone_opening('critica', yp['name'], yp_role)} "
                    f"Subi de Cotia com muita expectativa, mas ainda não entrei em campo nesta temporada. "
                    "Meu empresário recebeu sondagens para empréstimo caso eu não tenha oportunidades."
                ),
                "choices": [
                    {"id": "jog_transp", "label": "Conversar com o técnico para dar minutos ou buscar empréstimo útil",
                     "hint": "+6 Moral do atleta e +2 Moral dos jovens."},
                    {"id": "jog_rigido", "label": "Responder que espaço se conquista no dia a dia de treinos",
                     "hint": "-4 Moral do atleta; +2 Relação Técnico."},
                ],
                "deep_link": {"screen": "elenco", "sub": "plantel", "label": "Abrir Ficha no Elenco →"},
            }))

    # 3. Clima positivo / liderança em boa fase
    veterans = sorted([p for p in squad if p["age"] >= 29 and not p.get("separated")], key=lambda x: x["ovr"], reverse=True)
    leader = veterans[0] if veterans else squad[0]
    tone = "elogio" if fb.get("streak", 0) >= 2 else "alerta"
    sig = f"jogador:elenco:{tone}:{fb.get('streak', 0)}"
    if sig not in recent_sigs:
        body = (
            f"{_tone_opening('elogio', leader['name'], 'Liderança do Elenco')} "
            f"O ambiente no CT está excelente com o trabalho do {fb['coach']['name']} e os compromissos em dia. "
            "O grupo está fechado para buscar títulos nesta temporada."
            if tone == "elogio" else
            f"{_tone_opening('alerta', leader['name'], 'Liderança do Elenco')} "
            "A maratona de jogos exige atenção ao elenco. O grupo segue comprometido com a comissão técnica, "
            "mas algumas peças sentem o desgaste das viagens."
        )
        cands.append((sig, tone, "elenco", leader, {
            "subject": "Clima do vestiário e foco competitivo" if tone == "elogio" else "Feedback do elenco sobre rotina e carga física",
            "body": body,
            "choices": [
                {"id": "jog_transp", "label": "Elogiar o comprometimento e reforçar apoio da diretoria",
                 "hint": "+3 Moral para o elenco."},
                {"id": "jog_rigido", "label": "Agradecer e manter a régua de exigência elevada",
                 "hint": "+1 Moral e foco disciplinar."},
            ],
            "deep_link": {"screen": "elenco", "sub": "plantel", "label": "Ver Elenco →"},
        }))

    if not cands:
        return None
    sig, tone, topic, pl, payload = random.choice(cands)
    return {
        "signature": sig,
        "topic": topic,
        "tone": tone,
        "sender_type": "jogador",
        "sender_name": pl["name"],
        "sender_role": f"Atleta ({pl['pos']}, {pl['age']} anos — {'Made in Cotia' if pl.get('cotia') else 'Liderança do Elenco'})",
        "player_id": pl["id"],
        **payload,
    }


def _build_governance_message(state: dict, recent_sigs: list[str]) -> dict | None:
    pol = state["politics"]
    fin = state["finance"]
    fb = state["football"]
    cands = []

    # 1. Membro do CA
    ca_others = [m for m in pol["ca_members"] if m.get("origem") != "Diretoria Eleita"]
    if ca_others:
        m_ca = random.choice(ca_others)
        high_debt = finance.total_debt(fin) > 950 or fin["salary_delay_months"] > 0
        tone = "cobranca" if high_debt else "elogio"
        sig = f"ca:financas:{tone}:{m_ca['name'][:8]}"
        if sig not in recent_sigs:
            cands.append({
                "signature": sig, "topic": "financas", "tone": tone,
                "sender_type": "ca", "sender_name": m_ca["name"],
                "sender_role": f"Conselho de Administração ({m_ca['origem']})",
                "ca_name": m_ca["name"],
                "subject": "Exigência de disciplina de dívida no CA" if high_debt else "Pauta estratégica para próxima reunião do CA",
                "body": (
                    f"{_tone_opening(tone, m_ca['name'], 'Conselho de Administração')} "
                    + (
                        f"Nossa dívida está em R$ {finance.total_debt(fin):.0f} mi com juros de R$ {finance.monthly_debt_interest(fin):.1f} mi/mês. "
                        "Precisamos levar um plano crível de desalavancagem à próxima reunião ordinária (Art. 104)."
                        if high_debt else
                        "Os indicadores de governança avançaram. Sugiro pautarmos no CA a expansão comercial da camisa/MorumBIS e metas plurianuais."
                    )
                ),
                "choices": [
                    {"id": "ca_compromisso", "label": "Confirmar pauta estratégica e compromisso com metas no CA",
                     "hint": "+6 Alinhamento do conselheiro no CA e +2 Governança."},
                    {"id": "ca_equilibrio", "label": "Registrar ponderação mantendo margem executiva da Presidência",
                     "hint": "Resposta institucional neutra."},
                ],
                "deep_link": {"screen": "poderes", "sub": "ca", "label": "Abrir CA →"},
            })

    # 2. Conselheiro individual do CD (260)
    cs = [c for c in pol["councilors"] if c["role"] not in ("Presidente Eleito", "Vice-Presidente Eleito")]
    if cs:
        social_cut = fin["budget"].get("Clube social (custeio)", 90.0) < 84.0
        pool_c = [c for c in cs if c["faction"] == "tradicao"] if social_cut else cs
        cons = random.choice(pool_c or cs)
        fac_name = next((f["name"] for f in pol["factions"] if f["id"] == cons["faction"]), cons["faction"])
        tone = "critica" if (social_cut or fb.get("consecutive_losses", 0) >= 2) else "alerta"
        sig = f"cd:{'social' if social_cut else 'politica'}:{tone}:{cons['faction']}"
        if sig not in recent_sigs:
            if social_cut:
                subj = "Pressão de associados sobre manutenção da Sede Social"
                body = (
                    f"{_tone_opening('critica', cons['name'], fac_name)} "
                    f"Os sócios da sede social estão reclamando do aperto no custeio (R$ {fin['budget']['Clube social (custeio)']:.0f} mi/ano). "
                    "Isso pode custar votos decisivos no plenário do CD."
                )
            elif fb.get("consecutive_losses", 0) >= 2:
                subj = "Bastidores agitados no Conselho Deliberativo após derrotas"
                body = (
                    f"{_tone_opening('critica', cons['name'], fac_name)} "
                    "Os corredores do Morumbi estão fervendo após a sequência de derrotas. "
                    "Conselheiros querem respostas sobre o trabalho da comissão técnica e os reforços."
                )
            else:
                subj = "Diálogo de bancada sobre projetos no Conselho Deliberativo"
                body = (
                    f"{_tone_opening('alerta', cons['name'], fac_name)} "
                    "Acompanho as pautas da Diretoria e coloco nosso mandato à disposição para construir "
                    "maioria nas próximas votações de orçamento, infraestrutura ou reformas estatutárias."
                )
            cands.append({
                "signature": sig, "topic": "politica", "tone": tone,
                "sender_type": "conselheiro", "sender_name": cons["name"],
                "sender_role": f"{cons['role']} • Mat. #{cons['id']} ({fac_name})",
                "councilor_id": cons["id"], "faction_id": cons["faction"],
                "subject": subj, "body": body,
                "choices": [
                    {"id": "cd_dialogo", "label": "Receber o conselheiro no gabinete para diálogo político",
                     "hint": "+12 Apoio individual e +2 no grupo político."},
                    {"id": "cd_firme", "label": "Responder por ofício preservando autonomia da Diretoria",
                     "hint": "+1 Governança; leve esfriamento com o conselheiro."},
                ],
                "deep_link": {"screen": "conselho", "sub": "parlamento", "councilor_id": cons["id"], "label": "Ver no Hemiciclo →"},
            })

    return random.choice(cands) if cands else None


def maybe_generate_message(state: dict) -> dict | None:
    """Gera comunicações contextuais não repetitivas (incluindo Diretoria Executiva ativa) em cadência orgânica."""
    msgs = state.setdefault("messages", [])
    last_date = state.get("last_message_date")
    # Cooldown orgânico: mais frequente em momentos de pressão, mais calmo em estabilidade
    pressure = (state.get("cabinet") or {}).get("pressure_regime", "normal")
    min_gap = 12 if pressure == "alta_pressao" else (24 if pressure == "calmaria" else 17)
    if _days_between(last_date, state["date"]) < min_gap:
        return None
    prob = 0.22 if pressure == "alta_pressao" else (0.08 if pressure == "calmaria" else 0.13)
    if random.random() > prob:
        return None

    recent_sigs = state.setdefault("recent_msg_signatures", [])
    builders = [_build_executive_message, _build_coach_message, _build_player_message, _build_governance_message]
    random.shuffle(builders)

    chosen = None
    for fn in builders:
        cand = fn(state, recent_sigs)
        if cand:
            chosen = cand
            break
    if not chosen:
        return None

    sig = chosen.pop("signature", None)
    if sig:
        recent_sigs.insert(0, sig)
        state["recent_msg_signatures"] = recent_sigs[:14]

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
    state["messages"] = msgs[:35]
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
    flags = state.setdefault("communication_flags", {})
    flags[f"reply_{msg.get('sender_type')}_{choice_id}"] = state["date"]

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

    elif msg["sender_type"] == "executivo":
        role = msg.get("exec_role", "")
        if choice_id == "exec_acolher":
            state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 3)
            state["commercial"]["cabinet_trust_mod"] = round(min(25.0, float(state["commercial"].get("cabinet_trust_mod", 0.0)) + 1.5), 1)
            if role == "base":
                for y in state["football"].get("cotia_academy", []):
                    y["satisfaction"] = min(96, int(y.get("satisfaction", 75)) + 4)
            elif role == "estadio":
                state["football"]["pitch_condition"] = min(98, int(state["football"].get("pitch_condition", 88)) + 3)
            note = f"Diretriz de {msg['sender_name']} acolhida (+3 Governança, +1,5 Confiança Geral)."
        else:
            if role == "futebol":
                state["football"]["coach"]["confidence"] = min(100, int(state["football"]["coach"].get("confidence", 72)) + 3)
            state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 1)
            note = f"Posição presidencial comunicada a {msg['sender_name']} (+1 Governança)."

    elif msg["sender_type"] == "tecnico":
        coach = state["football"]["coach"]
        if choice_id in ("tec_apoiar", "tec_prometer_mercado"):
            coach["confidence"] = min(100, int(coach.get("confidence", 72)) + 5)
            for p in state["football"]["squad"]:
                if not p.get("separated"):
                    p["morale"] = min(98, p["morale"] + 3)
            note = f"Respaldo confirmado a {msg['sender_name']} (+5 Relação Técnico, +3 Moral do elenco)."
        else:
            coach["confidence"] = max(15, int(coach.get("confidence", 72)) - 4)
            state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 1)
            note = f"Cobrança registrada junto a {msg['sender_name']} (-4 Relação Técnico, +1 Governança)."

    elif msg["sender_type"] == "jogador":
        delta = 4 if choice_id == "jog_transp" else -2
        for p in state["football"]["squad"]:
            if not p.get("separated"):
                p["morale"] = max(15, min(98, p["morale"] + delta))
        note = f"Vestiário recebeu sua resposta via {msg['sender_name']} ({delta:+d} moral)."

    msg["read"] = True
    msg["status"] = "respondida"
    msg["reply_note"] = note
    return True, note
