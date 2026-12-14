"""Motor central v6 do Presidente Tricolor:
- Motor probabilístico Log-Linear (α=0,030) + Matriz Conjunta Dixon-Coles 9×9 (ρ=-0,10),
  ritmo de pré-temporada (Série A), fadiga de sequência (<=3d) e simetria dos 71 adversários;
- Modelo contábil e financeiro calibrado ao SPFC (DRE vs Fluxo de Caixa Livre, Balanço Patrimonial,
  3 Cestas de Dívida calibradas, FIDC, ILC, CNRD/Transfer Ban, PROFUT/CND, Intermediação e IPCA);
- Rating Comercial (Confiança Geral × Relevância Nacional) regendo volume e valor de contratos;
- Sistema de Eventos de Gabinete (dilemas estratégicos com trade-offs e consequências atrasadas)
  e fila de pendências bloqueantes (blockingTasks).
"""

import json
import os
import random
from copy import deepcopy
from datetime import date, timedelta

from . import data, statute, football, finance, politics, events, commercial, messages, cabinet_events


SAVE_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "saves")
SAVE_FILE = os.path.join(SAVE_DIR, "save_spfc.json")


def ensure_v6_compat(state: dict) -> dict:
    """Garante compatibilidade total com saves v5 ao migrar para v6."""
    state["schema_version"] = 6
    state.setdefault("cabinet", cabinet_events.create_initial_cabinet_state())
    fb = state["football"]
    fb.setdefault("consecutive_losses", 0)
    fb.setdefault("season_matches_played", 0)
    fb.setdefault("last_match_date", None)
    fb.setdefault("last_lineup_ids", [])
    fb.setdefault("pitch_condition", 88)
    fb.get("coach", {}).setdefault("confidence", 72)
    for club in fb.get("clubs", {}).values():
        club.setdefault("season_matches_played", 0)
        club.setdefault("last_match_date", None)
        club.setdefault("rotated_last", False)
    for o in fb.get("incoming_offers", []):
        o.setdefault("days_left", 10)
    com = state["commercial"]
    com.setdefault("cabinet_trust_mod", 0.0)
    for o in com.get("pending_offers", []):
        o.setdefault("days_left", 14)
    state["finance"].setdefault("cabinet_monthly_cost_delta", 0.0)
    return state


def new_game(president_name: str = data.PRESIDENT_DEFAULT, vice_name: str = data.VICE_DEFAULT) -> dict:
    pol = politics.create_initial_politics(president_name, vice_name)

    state = {
        "schema_version": 6,
        "president": president_name,
        "vice": vice_name,
        "date": data.START_DATE,
        "season": data.FIRST_SEASON,
        "mandate_start_year": data.FIRST_SEASON,
        "mandate_end_year": data.FIRST_SEASON + 2,
        "mandates_served": 1,
        "day_count": 1,
        "statute": statute.default_statute(),
        "metrics": {
            "torcida": 56,
            "associados": 62,
            "governanca": 58,
        },
        "commercial": commercial.create_initial_commercial(),
        "finance": finance.create_initial_finance(),
        "football": football.create_initial_football(),
        "politics": pol,
        "cabinet": cabinet_events.create_initial_cabinet_state(),
        "messages": [],
        "last_message_date": None,
        "next_msg_id": 1,
        "active_event": None,
        "event_flags": {},
        "game_over": None,
        "news": [
            {
                "date": data.START_DATE,
                "cat": "Institucional",
                "text": (
                    f"Posse no MorumBIS! {president_name} assume a presidência do São Paulo FC (2027–2029). "
                    f"O clube herda R$ 970 mi em passivos (3 cestas), caixa de R$ 32 mi e liquidez apertada (ILC 0,53) — "
                    f"construa Confiança Geral para destravar o Rating Comercial, indique os 3 Independentes ao CA (Art. 100) e preencha os espaços da camisa/estádio."
                ),
            }
        ],
    }
    # Gera relatório inicial do Scout guiado pelo treinador e 1 proposta comercial inicial (Mangas)
    football.refresh_monthly_scout_report(state)
    commercial.evaluate_commercial_rating(state)
    commercial.generate_spot_offer(state, "shirt", "mangas", manual=False)
    return ensure_v6_compat(state)


def add_news(state: dict, cat: str, text: str) -> None:
    state["news"].insert(0, {"date": state["date"], "cat": cat, "text": text})
    state["news"] = state["news"][:80]


def save_game(state: dict) -> None:
    os.makedirs(SAVE_DIR, exist_ok=True)
    with open(SAVE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)


def load_game() -> dict | None:
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            st = json.load(f)
        if (
            st.get("schema_version") not in (5, 6)
            or "dre_ytd" not in st.get("finance", {})
            or "clubs" not in st.get("football", {})
            or "relevancia_nacional" not in st.get("commercial", {})
            or not st.get("politics", {}).get("councilors")
        ):
            return None
        return ensure_v6_compat(st)
    except Exception:
        return None


def _parse_date(s: str) -> date:
    y, m, d = [int(x) for x in s.split("-")]
    return date(y, m, d)


def compute_blocking_tasks(state: dict) -> list[dict]:
    """Fila de pendências críticas (blockingTasks) que transformam o botão Continuar em 'Responder Pendência (N)'."""
    tasks: list[dict] = []
    if state.get("game_over"):
        return tasks

    cab_ev = state.get("cabinet", {}).get("active")
    if cab_ev:
        dl = int(cab_ev.get("days_left", cab_ev.get("urgencyDays", 5)))
        tasks.append({
            "id": f"cabinet_{cab_ev['id']}",
            "kind": "cabinet_event",
            "category": cab_ev["category"],
            "title": cab_ev["title"],
            "subtitle": f"Evento de Gabinete ({cab_ev['senderRole']}) • Prazo: {dl}d",
            "urgency": f"Prazo {dl}d",
            "actionLabel": "Responder Dilema →",
            "screen": "inbox",
            "sub": "mensagens",
            "target": "dl-cabinet-modal",
            "open_cabinet_modal": True,
        })

    act_ev = state.get("active_event")
    if act_ev:
        tasks.append({
            "id": f"event_{act_ev['id']}",
            "kind": "statutory_event",
            "category": "ESTATUTO",
            "title": act_ev["title"],
            "subtitle": act_ev.get("tag", "Deliberação Obrigatória"),
            "urgency": "Obrigatório",
            "actionLabel": "Abrir Votação / Deliberação →",
            "screen": "home",
            "sub": "visao",
            "target": "dl-active-event",
        })

    bw = state["finance"].get("budget_window", {})
    if bw.get("open"):
        tasks.append({
            "id": f"budget_{bw.get('target_year')}",
            "kind": "budget_window",
            "category": "ORÇAMENTO",
            "title": f"Fechamento do Orçamento {bw.get('target_year')} (CA + CD)",
            "subtitle": "Arts. 129–131 — Monte as dotações nominais e submeta ao Conselho.",
            "urgency": "Janela Nov/Dez",
            "actionLabel": "Montar Orçamento →",
            "screen": "financas",
            "sub": "visao",
            "target": "dl-budget-window",
        })

    for o in state.get("commercial", {}).get("pending_offers", []):
        dl = int(o.get("days_left", 14))
        if dl <= 5:
            tasks.append({
                "id": f"com_offer_{o['id']}",
                "kind": "commercial_offer",
                "category": "COMERCIAL",
                "title": f"Oferta prestes a expirar: {o['brand']} ({o['spot_label']})",
                "subtitle": f"R$ {o['annual_value']:.1f} mi/ano por {o['years']} ano(s) — expira em {dl} dia(s).",
                "urgency": f"Expira {dl}d",
                "actionLabel": "Analisar Proposta →",
                "screen": "financas",
                "sub": "dividas",
                "target": f"dl-com-offer-{o['id']}",
            })

    for o in state.get("football", {}).get("incoming_offers", []):
        dl = int(o.get("days_left", 10))
        if dl <= 4:
            tasks.append({
                "id": f"tr_offer_{o['id']}",
                "kind": "transfer_offer",
                "category": "MERCADO",
                "title": f"Proposta expirando: {o['player_name']} → {o['buyer']}",
                "subtitle": f"R$ {o['amount']:.1f} mi (à vista R$ {o['upfront']:.1f} mi) — expira em {dl} dia(s).",
                "urgency": f"Expira {dl}d",
                "actionLabel": "Ir para Mercado →",
                "screen": "mercado",
                "sub": "propostas",
                "target": f"dl-tr-offer-{o['id']}",
            })

    pr = state.get("politics", {}).get("pending_reform")
    if pr and int(pr.get("days_left", 99)) <= 1:
        tasks.append({
            "id": f"reform_{pr['id']}",
            "kind": "statute_vote",
            "category": "ESTATUTO",
            "title": f"Sessão de Votação: {pr.get('title', pr['id'])}",
            "subtitle": f"Etapa atual: {pr.get('stage', 'Plenário')} — deliberação iminente.",
            "urgency": "Sessão",
            "actionLabel": "Abrir Votação →",
            "screen": "estatuto",
            "sub": "reformas",
            "target": "dl-statute-vote",
        })

    return tasks


def advance_next(state: dict) -> dict:
    """Avança dia a dia até o próximo jogo do São Paulo, fechamento mensal, reforma, evento de gabinete ou no máx. 7 dias."""
    ensure_v6_compat(state)
    if state.get("game_over"):
        return {"ok": False, "messages": ["O mandato foi encerrado. Inicie um novo mandato para jogar novamente."]}
    if state.get("active_event"):
        return {"ok": False, "messages": ["Há uma deliberação obrigatória pendente antes de continuar."]}
    cab_act = state.get("cabinet", {}).get("active")
    if cab_act and not cab_act.get("deferred"):
        return {"ok": False, "messages": [f"Responda ao Evento de Gabinete pendente: {cab_act['title']}."]}

    log_msgs = []
    eff = finance.budget_area_effects(state)
    days_advanced = 0

    for _ in range(7):
        old_d = _parse_date(state["date"])
        new_d = old_d + timedelta(days=1)
        state["date"] = new_d.isoformat()
        state["day_count"] = state.get("day_count", 1) + 1
        days_advanced += 1
        stop = False

        # Toda segunda-feira renova ações políticas semanais e recupera gramado do MorumBIS
        if new_d.weekday() == 0:
            state["politics"]["political_actions_left"] = 2
            fb_p = state["football"]
            fb_p["pitch_condition"] = min(92, int(fb_p.get("pitch_condition", 88)) + 2)

        # Recuperação física diária dos atletas saudáveis
        daily_rec = max(1, 2 + (1 if eff["recovery_bonus"] >= 2 else 0))
        for p in state["football"]["squad"]:
            if p["injured"] == 0:
                p["fitness"] = min(100, p["fitness"] + daily_rec)

        # 0. Prazos diários: propostas comerciais, ofertas de venda e fila de consequências de Gabinete
        for em in commercial.tick_commercial_offers_daily(state):
            log_msgs.append(em)
            add_news(state, "Comercial", em)
        for tm in football.tick_transfer_offers_daily(state):
            log_msgs.append(tm)
            add_news(state, "Mercado", tm)
        cab_ticks = cabinet_events.tick_cabinet_daily(state)
        if cab_ticks:
            log_msgs.extend(cab_ticks)
            stop = True

        # 1. Processa todos os jogos agendados para hoje (SPFC + outros jogos da rodada/fase)
        sp_reps = football.process_day_competitions(state)
        for rep in sp_reps:
            ht, at = rep["home_team"], rep["away_team"]
            hg, ag = rep["home_goals"], rep["away_goals"]
            placar = f"{ht} {hg} × {ag} {at}"
            pen_ha = rep.get("penalties_ha")
            if pen_ha:
                placar += f" ({pen_ha[0]}-{pen_ha[1]} pên.)"
            msg = f"{rep['comp_name']}: {placar} [{rep['formation']} • {rep['style']}]"
            if rep["home"]:
                msg += f" | MorumBIS: {rep['attendance']:,} pagantes (+R$ {rep['ticket_rev']:.1f} mi)".replace(",", ".")
            if rep["prize_msg"]:
                msg += f" | {rep['prize_msg']}"
            log_msgs.append(msg)
            add_news(state, "Futebol", msg)
            stop = True

        # 2. Tramitação diária de reforma estatutária (Art. 145)
        pr = state["politics"].get("pending_reform")
        if pr:
            pr["days_left"] -= 1
            if pr["days_left"] <= 0:
                rnotes = _advance_pending_reform(state)
                log_msgs.extend(rnotes)
                stop = True

        # 3. Virada de mês
        if new_d.month != old_d.month:
            mres = finance.process_month_close(state)
            politics.update_factions_monthly(state)
            en = mres["entry"]
            m_msg = (
                f"Fechamento {en['month']}: DRE R$ {en['dre_net']:+.1f} mi | Fluxo de Caixa (FC) R$ {en['cf_net']:+.1f} mi | "
                f"Caixa R$ {en['cash']:.1f} mi | ILC {en['ilc']:.2f} | Dívida R$ {en['debt']:.1f} mi."
            )
            log_msgs.append(m_msg)
            add_news(state, "Finanças", m_msg)
            for al in mres.get("alerts", []):
                log_msgs.append(al)
                add_news(state, "Alerta", al)
            state["politics"]["fiscal"]["last_opinion"] = mres["cf_note"]

            # Scout atualiza lista mensal com base nos pedidos do treinador!
            football.refresh_monthly_scout_report(state)
            cap = football.scout_capacity(state)
            s_msg = f"Departamento de Scout (capacidade {cap}/100) publicou o novo relatório mensal de atletas."
            log_msgs.append(s_msg)
            add_news(state, "Scout", s_msg)

            # Base de Cotia evolui e treinador decide promoções automaticamente
            cotia_notes = football.update_cotia_monthly(state)
            for cn in cotia_notes:
                log_msgs.append(cn)
                add_news(state, "Cotia", cn)

            # Atualiza todos os clubes adversários (físico, adequação, situação fiscal e atrasos)
            football.update_opponents_monthly(state)

            # Propostas comerciais mensais regidas por Poisson(λ_prop/3) via Rating Comercial (Confiança × Relevância)
            new_offers = commercial.generate_monthly_commercial_offers(state)
            for off_c in new_offers:
                cm = (
                    f"Nova proposta comercial (Rating Comercial {off_c.get('rc_at_offer', 0):.1f}): {off_c['brand']} oferece "
                    f"R$ {off_c['annual_value']:.1f} mi/ano ({off_c['years']} anos) por {off_c['spot_label']}."
                )
                log_msgs.append(cm)
                add_news(state, "Comercial", cm)

            # Em 1º de Novembro abre a Janela Orçamentária Anual (Arts. 129–131)!
            if new_d.month == 11:
                finance.open_annual_budget_window(state)
                b_msg = (
                    f"JANELA ORÇAMENTÁRIA ABERTA (Arts. 129–131): monte na aba Finanças & Orçamento as dotações "
                    f"nominais de {state['season'] + 1} e submeta ao CA e ao Conselho Deliberativo!"
                )
                log_msgs.append(b_msg)
                add_news(state, "Orçamento", b_msg)

            stop = True

        # Reunião bimestral do CD no dia 20 dos meses pares
        if new_d.month % 2 == 0 and new_d.day == 20:
            state["politics"]["last_reuniao_cd"] = state["date"]
            add_news(state, "Conselho", "Reunião ordinária bimestral do Conselho Deliberativo realizada (Art. 62 'c').")

        # 4. Virada de ano/temporada
        if new_d.year != old_d.year:
            ynotes = _process_year_end(state, old_d.year, new_d.year)
            log_msgs.extend(ynotes)
            stop = True

        # 5. Proposta eventual por jogador (~2.5% ao dia)
        if not state.get("game_over") and random.random() < 0.025:
            off = football.generate_incoming_offer(state)
            if off:
                om = f"Proposta de compra: {off['buyer']} oferece R$ {off['amount']:.1f} mi por {off['player_name']}."
                log_msgs.append(om)
                add_news(state, "Mercado", om)

        # 6. Mensagens raras de CA / Conselheiro / Técnico / Jogador (não bloqueantes)
        if not state.get("game_over"):
            new_msg = messages.maybe_generate_message(state)
            if new_msg:
                mm_txt = f"Nova mensagem na Caixa de Entrada de {new_msg['sender_name']} ({new_msg['subject']})."
                log_msgs.append(mm_txt)
                add_news(state, "Gabinete", mm_txt)

        # 7. Eventos/ritos estatutários obrigatórios
        if not state.get("game_over"):
            ev = events.maybe_trigger_event(state)
            if ev:
                log_msgs.append(f"Deliberação pendente: {ev['title']}")
                stop = True

        # 7b. Eventos de Gabinete (Dilemas Estratégicos v6 — 1 a 2x por mês ou sob gatilho de crise)
        if not state.get("game_over") and not state.get("active_event"):
            cab_new = cabinet_events.maybe_trigger_cabinet_event(state)
            if cab_new:
                log_msgs.append(f"Evento de Gabinete [{cab_new['category']}]: {cab_new['title']}")
                add_news(state, "Gabinete", f"Novo dilema na mesa presidencial [{cab_new['category']}]: {cab_new['title']} ({cab_new['senderRole']}).")
                stop = True

        if stop or state.get("game_over"):
            break

    if not log_msgs:
        log_msgs.append(f"Avançado até {state['date'][8:]}/{state['date'][5:7]}/{state['date'][:4]} ({days_advanced} dias).")

    save_game(state)
    return {"ok": True, "days_advanced": days_advanced, "messages": log_msgs}


def _advance_pending_reform(state: dict) -> list[str]:
    pr = state["politics"]["pending_reform"]
    ref = statute.get_reform(pr["id"])
    if not ref:
        state["politics"]["pending_reform"] = None
        return []
    notes = []
    if pr["stage"] == "comissao":
        pr["stage"] = "cd"
        pr["days_left"] = 14
        msg = f"Comissão Legislativa emitiu parecer favorável a '{ref['title']}' (Art. 145 §3º). CD convocado em 14 dias."
        notes.append(msg)
        add_news(state, "Estatuto", msg)
    elif pr["stage"] == "cd":
        merit = (state["metrics"]["governanca"] - 55) * 0.25
        res = politics.simulate_cd_vote(
            state, f"Reforma Estatutária: {ref['title']} ({ref['artigo']})",
            quorum_type=ref["quorum_cd"], faction_weights=ref["faction_weights"], merit_bonus=merit,
        )
        if res["approved"]:
            if ref["needs_age"]:
                pr["stage"] = "age"
                pr["days_left"] = 21
                pr["cd_result"] = res
                msg = f"Reforma '{ref['title']}' APROVADA no CD ({res['yes']} x {res['no']})! AGE convocada em 21 dias."
                notes.append(msg)
                add_news(state, "Estatuto", msg)
            else:
                eff = statute.apply_reform(state, ref["id"])
                state["politics"]["pending_reform"] = None
                notes.extend(eff)
        else:
            state["politics"]["pending_reform"] = None
            msg = f"Reforma '{ref['title']}' REPROVADA no CD ({res['yes']} votos; necessários {res['needed']})."
            notes.append(msg)
            add_news(state, "Estatuto", msg)
    elif pr["stage"] == "age":
        age = politics.simulate_age_vote(state, f"AGE — Reforma Estatutária: {ref['title']}", base_support=ref["age_base_support"])
        state["politics"]["pending_reform"] = None
        if age["approved"]:
            eff = statute.apply_reform(state, ref["id"])
            msg = f"Assembleia Geral APROVOU '{ref['title']}' ({age['yes']} x {age['no']})! Registrado em cartório."
            notes.append(msg); notes.extend(eff); add_news(state, "Estatuto", msg)
        else:
            msg = f"Assembleia Geral REJEITOU '{ref['title']}' ({age['yes']} x {age['no']})."
            notes.append(msg); add_news(state, "Estatuto", msg)
    return notes


def _process_year_end(state: dict, old_year: int, new_year: int) -> list[str]:
    notes = []
    fin = state["finance"]
    fb = state["football"]
    st = state["statute"]

    dre_sum = finance.compute_dre_summary(state)
    rec = round(dre_sum["rec_total"], 1)
    net = round(dre_sum["resultado_contabil"], 1)
    exp = round(rec - net, 1)
    cf_net = round(dre_sum["cf_net"], 1)
    debt_end = finance.total_debt(fin)

    # 1. Arquiva a temporada completa (todas as 4 competições + tabelas + chaves + finanças)
    snap = football.archive_current_season(state, net, debt_end)

    # 1b. Ajuste dinâmico de rating de crédito (Spread de Risco) conforme resultado da DRE anual
    sp = fin["macro"]["spread_risco_anual"]
    if net < -15.0:
        fin["macro"]["spread_risco_anual"] = round(min(8.5, sp + 0.35), 2)
    elif net > 10.0:
        fin["macro"]["spread_risco_anual"] = round(max(4.0, sp - 0.30), 2)

    # 2. Encerra contratos vencidos e aplica reajuste anual pelo IPCA nos patrocínios vigentes
    exp_notes = commercial.expire_contracts_year_end(state, old_year)
    for en in exp_notes:
        notes.append(en)
        add_news(state, "Comercial", en)
    ipca_note = commercial.apply_annual_ipca_adjustment(state)
    if ipca_note:
        notes.append(ipca_note)
        add_news(state, "Comercial", ipca_note)

    # 3. Prepara prestação de contas para março (Regime de Competência — DRE)
    aud = (
        "Sem ressalvas"
        if state["metrics"]["governanca"] >= 60 and fin["salary_delay_months"] == 0 and fin.get("cnd_valid", True)
        else "Com ressalvas"
    )
    cf_p = "Favorável" if net >= -20 and state["politics"]["cf_alert_level"] < 40 and fin.get("cnd_valid", True) else "Com ressalvas"
    fin["last_year_result"] = {
        "year": old_year, "rev": rec, "exp": exp, "net": net, "cf_net": cf_net, "debt": debt_end,
        "auditoria": aud, "cf_parecer": cf_p,
        "ca_parecer": "Favorável" if net >= -40 else "Com recomendações", "voted": False,
    }

    # 4. Aplica orçamento aprovado no CD ou prorroga o anterior corrigido pelo IPCA (Art. 135)
    if fin.get("next_budget"):
        fin["budget"] = fin.pop("next_budget")
        notes.append(f"Orçamento {new_year} aprovado pelo Conselho Deliberativo entrou em vigor!")
    else:
        ipca_mult = 1.0 + fin["macro"]["ipca_anual"] / 100.0
        fin["budget"] = {k: round(float(v) * ipca_mult, 1) for k, v in fin["budget"].items()}
        notes.append(
            f"Sem orçamento aprovado até dez/{old_year}: orçamento anterior prorrogado provisoriamente com "
            f"correção do IPCA (+{fin['macro']['ipca_anual']:.1f}%, Art. 135)."
        )
        state["politics"]["impeachment_risk"] = min(100, state["politics"]["impeachment_risk"] + 12)
    fin["approved_budget"] = deepcopy(fin["budget"])
    fin["budget_year"] = new_year
    fin["budget_window"] = {
        "open": False, "status": "fechada", "target_year": new_year + 1, "draft": None, "attempts": 0,
        "last_note": f"Orçamento de {new_year} em vigor. A próxima janela orçamentária abre em 01/11/{new_year}.",
    }
    fin["ytd_rev"] = {k: 0.0 for k in data.BUDGET_RUBRICS_REC}
    fin["ytd_exp"] = {k: 0.0 for k in data.BUDGET_RUBRICS_DESP}
    fin["dre_ytd"] = finance._empty_dre()
    fin["cf_ytd"] = finance._empty_cf()
    fin["budget_targets"]["budget_hole"] = 0.0

    # 5. Atualiza clubes da Série A (acesso/rebaixamento dos outros 4 clubes) e classifica continental
    pos = snap["brasileirao"]["spfc_pos"]
    titles_year = sum(1 for t in fb["titles"] if str(old_year) in t)
    continental = "Libertadores" if (pos <= 6 or any("Copa do Brasil" in t or "Sul-Americana" in t or "Libertadores" in t for t in fb["titles"] if str(old_year) in t)) else "Sul-Americana"
    rel_note = commercial.update_relevancia_year_end(state, pos, continental, titles_year)
    notes.append(rel_note)
    add_news(state, "Comercial", rel_note)

    sa_pool = deepcopy(fb.get("serie_a_pool", data.SERIE_A))
    releg = [t for t in snap["brasileirao"]["relegated"] if t != "São Paulo"]
    for t in releg:
        sa_pool.pop(t, None)
    b_cands = [t for t in data.SERIE_B.keys() if t not in sa_pool]
    random.shuffle(b_cands)
    for t in b_cands[:len(releg)]:
        sa_pool[t] = data.SERIE_B[t]
    fb["serie_a_pool"] = sa_pool

    state["season"] = new_year
    fb["competitions"] = football.create_season_competitions(new_year, continental=continental, serie_a_clubs=sa_pool)
    football.reset_season_match_counters(state)
    fb["position_history"] = []
    fb["yellow_cards"] = 0
    fb["red_cards"] = 0
    fb["home_attendances"] = []

    for c in state["politics"]["councilors"]:
        c["age"] += 1
    for y in fb["cotia_academy"]:
        y["age"] = min(20, y["age"] + 1)
    for p in fb["squad"]:
        p["age"] += 1
        p["goals"] = 0; p["assists"] = 0; p["apps"] = 0; p["fitness"] = 95
        if p["age"] <= 23 and p["ovr"] < p["pot"]:
            p["ovr"] = min(p["pot"], p["ovr"] + random.randint(1, 3))
            p["value"] = round(p["value"] * 1.15, 1)
        elif p["age"] >= 33:
            p["ovr"] = max(58, p["ovr"] - random.randint(1, 2))
            p["value"] = max(1.0, round(p["value"] * 0.72, 1))

    football.refresh_monthly_scout_report(state)

    summary_msg = (
        f"Temporada {old_year} arquivada! Brasileirão: {pos}º (Campeão: {snap['brasileirao']['champion']}) | "
        f"DRE Contábil: R$ {net:+.1f} mi | Fluxo de Caixa: R$ {cf_net:+.1f} mi. Início de {new_year} ({continental})!"
    )
    notes.append(summary_msg)
    add_news(state, "Temporada", summary_msg)

    # 6. Eleição presidencial ao fim do mandato
    if old_year >= state["mandate_end_year"]:
        can_reelect = st["reeleicao_permitida"] and state["mandates_served"] < 2
        if not can_reelect:
            state["game_over"] = {
                "reason": "mandate_end",
                "title": f"Fim do Mandato Presidencial ({state['mandate_start_year']}–{old_year})",
                "detail": (
                    f"Mandato concluído conforme o Estatuto Social! Títulos: {', '.join(fb['titles']) or 'nenhum'}. "
                    f"Dívida final: R$ {debt_end:.1f} mi. Governança: {state['metrics']['governanca']}/100."
                ),
            }
        else:
            el = (
                politics.simulate_age_vote(state, f"Eleição Presidencial Direta ({new_year}–{new_year + st['mandato_anos'] - 1})", base_support=state["metrics"]["associados"])
                if st["eleicao_direta_presidente"]
                else politics.simulate_cd_vote(state, f"Eleição Presidencial no CD ({new_year}–{new_year + st['mandato_anos'] - 1}, Art. 108)", quorum_type="simples")
            )
            if el["approved"]:
                state["mandates_served"] += 1
                state["mandate_start_year"] = new_year
                state["mandate_end_year"] = new_year + st["mandato_anos"] - 1
                msg = f"REELEITO ({el['orgao']}: {el['yes']} x {el['no']})! Novo mandato até {state['mandate_end_year']}."
                notes.append(msg); add_news(state, "Eleição", msg)
            else:
                state["game_over"] = {
                    "reason": "election_lost",
                    "title": "Derrota na Eleição Presidencial",
                    "detail": f"Chapa derrotada ({el['orgao']}: {el['yes']} x {el['no']}). Dívida final: R$ {debt_end:.1f} mi.",
                }
    return notes


# ---------------------------------------------------------------- Ações da Presidência
def action_indicate_independent_ca(state: dict, cand_name: str) -> tuple[bool, str]:
    pol = state["politics"]
    req, cur = politics.ca_required_independents(state), politics.ca_current_independents(state)
    if cur >= req:
        return False, f"Todas as {req} vagas independentes do CA já estão preenchidas."
    cand = next((c for c in pol["independent_pool"] if c["name"] == cand_name), None)
    if not cand:
        return False, "Candidato não encontrado."
    res = politics.simulate_ca_vote(state, f"Conselheiro Independente no CA: {cand_name} (Art. 99 §11º)", tech_merit=12.0)
    if res["approved"]:
        pol["independent_pool"] = [c for c in pol["independent_pool"] if c["name"] != cand_name]
        pol["ca_members"].append({**cand, "origem": "Independente", "cargo": "Conselheiro Independente", "independente": True})
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 4)
        msg = f"{cand_name} aprovado para o CA ({res['yes']} x {res['no']})! +4 Governança."
        add_news(state, "Governança", msg); save_game(state)
        return True, msg
    return False, f"Indicação de {cand_name} rejeitada pelo CA ({res['yes']} x {res['no']})."


def action_hire_executive(state: dict, cand_name: str) -> tuple[bool, str]:
    pol = state["politics"]
    cand = next((c for c in pol["exec_candidates"] if c["name"] == cand_name), None)
    if not cand:
        return False, "Executivo não encontrado."
    if len(pol["executives"]) >= state["statute"]["limite_diretores_exec"]:
        return False, f"Limite estatutário de {state['statute']['limite_diretores_exec']} Diretores Executivos atingido."
    tech_merit = (cand["skill"] - 65) * 0.7 - (cand["salary"] - 0.12) * 35
    res = politics.simulate_ca_vote(state, f"Contratação {data.EXEC_ROLES[cand['role']]}: {cand_name} (Art. 106 'r')", tech_merit=tech_merit)
    if res["approved"]:
        pol["executives"] = [e for e in pol["executives"] if e["role"] != cand["role"]]
        pol["executives"].append(cand)
        pol["exec_candidates"] = [c for c in pol["exec_candidates"] if c["name"] != cand_name]
        if cand["role"] == "compliance":
            state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 6)
        msg = f"{cand_name} contratado como {data.EXEC_ROLES[cand['role']]} (CA: {res['yes']} x {res['no']})."
        add_news(state, "Diretoria", msg); save_game(state)
        return True, msg
    return False, f"CA rejeitou a contratação de {cand_name} ({res['yes']} x {res['no']})."


def action_fire_executive(state: dict, role: str) -> tuple[bool, str]:
    pol = state["politics"]
    if len(pol["executives"]) <= 3:
        return False, "O Estatuto exige no mínimo 3 Diretores Executivos contratados (Art. 107 §2º)."
    ex = next((e for e in pol["executives"] if e["role"] == role), None)
    if not ex:
        return False, "Diretor não encontrado."
    pol["executives"] = [e for e in pol["executives"] if e["role"] != role]
    pol["exec_candidates"].append(ex)
    msg = f"{ex['name']} dispensado da {data.EXEC_ROLES[role]} (Art. 117 'd')."
    add_news(state, "Diretoria", msg); save_game(state)
    return True, msg


def action_assign_social_director(state: dict, post: str, faction_id: str) -> tuple[bool, str]:
    pol = state["politics"]
    sd = next((s for s in pol["social_directors"] if s["post"] == post), None)
    if not sd:
        return False, "Diretoria Social não encontrada."
    if sd.get("councilor_id"):
        old_c = next((c for c in pol["councilors"] if c["id"] == sd["councilor_id"]), None)
        if old_c:
            old_c["role"] = "Conselheiro Vitalício" if old_c["type"] == "vitalicio" else "Conselheiro Eleito"
    old_f = sd["faction"]
    if faction_id == "":
        sd["councilor_id"] = None; sd["name"] = None; sd["faction"] = None
        if old_f:
            politics.shift_faction_support(state, old_f, -4.0)
        save_game(state)
        return True, f"Cargo '{post}' deixado vago (Art. 121)."
    used_ids = {s["councilor_id"] for s in pol["social_directors"] if s.get("councilor_id")}
    cands = [c for c in pol["councilors"] if c["faction"] == faction_id and c["id"] not in used_ids and c["role"].startswith("Conselheiro")]
    if not cands:
        return False, "Não há conselheiros disponíveis desse grupo para ocupar Diretoria Social."
    chosen = cands[0]
    chosen["role"] = post
    sd["councilor_id"] = chosen["id"]; sd["name"] = chosen["name"]; sd["faction"] = faction_id
    if old_f and old_f != faction_id:
        politics.shift_faction_support(state, old_f, -5.0)
    politics.shift_faction_support(state, faction_id, +5.5)
    fac_name = next((f["name"] for f in pol["factions"] if f["id"] == faction_id), faction_id)
    msg = f"{chosen['name']} (#{chosen['id']}, {fac_name}) nomeado para {post} (Art. 119)."
    add_news(state, "Política", msg); save_game(state)
    return True, msg


def action_political_articulate(state: dict, faction_id: str, mode: str) -> tuple[bool, str]:
    pol = state["politics"]
    if pol["political_actions_left"] <= 0:
        return False, "Você já usou suas 2 ações políticas desta semana."
    fac = next((f for f in pol["factions"] if f["id"] == faction_id), None)
    if not fac:
        return False, "Grupo político não encontrado."
    pol["political_actions_left"] -= 1
    if mode == "reuniao":
        gain = random.randint(4, 7)
        politics.shift_faction_support(state, faction_id, gain)
        msg = f"Reunião com {fac['name']} ({fac['leader']}): apoio médio +{gain} pts nos conselheiros do grupo."
    elif mode == "transparencia":
        gain = random.randint(5, 8) if fac["id"] in ("renovacao", "oposicao") else random.randint(2, 4)
        politics.shift_faction_support(state, faction_id, gain)
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 2)
        msg = f"Prestação de contas ao grupo {fac['name']}: apoio +{gain} pts, +2 Governança."
    else:
        return False, "Modo inválido."
    add_news(state, "Política", msg); save_game(state)
    return True, msg


def action_propose_reform(state: dict, reform_id: str) -> tuple[bool, str]:
    pol = state["politics"]
    st = state["statute"]
    if pol.get("pending_reform"):
        return False, "Já existe uma reforma estatutária em tramitação."
    ref = statute.get_reform(reform_id)
    if not ref or reform_id in st["reformas_aprovadas"]:
        return False, "Reforma indisponível ou já em vigor."
    for req in ref.get("requires", []):
        if req == "estudo_saf" and not st["estudo_saf_concluido"]:
            return False, "Pré-requisito: concluir o Estudo de Viabilidade de SAF (Art. 170)."
        if req != "estudo_saf" and req not in st["reformas_aprovadas"]:
            return False, f"Pré-requisito não cumprido: aprove antes '{req}'."
    pol["pending_reform"] = {"id": reform_id, "stage": "comissao", "days_left": 14, "cd_result": None}
    msg = f"Reforma Estatutária '{ref['title']}' protocolada (Art. 145 'c'). Enviada à Comissão Legislativa."
    add_news(state, "Estatuto", msg); save_game(state)
    return True, msg


def action_submit_annual_budget(state: dict, areas: dict, sales_target: float) -> tuple[bool, list[str]]:
    ok, notes = finance.submit_annual_budget_draft(state, areas, sales_target)
    for n in notes:
        add_news(state, "Orçamento", n)
    save_game(state)
    return ok, notes


def action_set_extra_amort(state: dict, monthly_val: float) -> tuple[bool, str]:
    val = round(max(0.0, min(30.0, float(monthly_val))), 1)
    state["finance"]["extra_debt_amort_monthly"] = val
    msg = f"Amortização extraordinária definida em R$ {val:.1f} mi/mês."
    add_news(state, "Finanças", msg); save_game(state)
    return True, msg


def action_prospect_commercial(state: dict, category: str, spot_id: str) -> tuple[bool, str]:
    off, err = commercial.generate_spot_offer(state, category, spot_id, manual=True)
    if not off:
        return False, err or "Este espaço já está ocupado ou já possui uma proposta aguardando resposta."
    msg = (
        f"Prospecção concluída (RC {off.get('rc_at_offer', 0):.1f}): {off['brand']} enviou oferta de "
        f"R$ {off['annual_value']:.1f} mi/ano ({off['years']} anos — total R$ {off['total_value']:.1f} mi) por {off['spot_label']}!"
    )
    add_news(state, "Comercial", msg); save_game(state)
    return True, msg


def action_respond_commercial(state: dict, offer_id: int, accept: bool) -> tuple[bool, str]:
    ok, msg = commercial.respond_spot_offer(state, offer_id, accept)
    add_news(state, "Comercial", msg); save_game(state)
    return ok, msg


def action_reply_message(state: dict, msg_id: int, choice_id: str) -> tuple[bool, str]:
    ok, msg = messages.reply_message(state, msg_id, choice_id)
    if ok:
        add_news(state, "Gabinete", msg)
        save_game(state)
    return ok, msg


def action_hire_scout_chief(state: dict, chief_name: str) -> tuple[bool, str]:
    cand = next((c for c in data.SCOUT_CHIEFS if c["name"] == chief_name), None)
    if not cand:
        return False, "Chefe de Scout não encontrado."
    if state["football"]["scout"]["chief"]["name"] == chief_name:
        return False, f"{chief_name} já comanda o Departamento de Scout."
    state["football"]["scout"]["chief"] = deepcopy(cand)
    football.refresh_monthly_scout_report(state)
    cap = football.scout_capacity(state)
    msg = f"{chief_name} contratado como Chefe de Scout! Capacidade atual: {cap}/100 (relatório atualizado)."
    add_news(state, "Scout", msg); save_game(state)
    return True, msg


def action_buy_player(state: dict, player_id: int) -> tuple[bool, str]:
    """Contrata atleta listado exclusivamente no relatório mensal do Departamento de Scout."""
    fb = state["football"]
    fin = state["finance"]
    if fin.get("transfer_ban"):
        return False, (
            "TRANSFER BAN FIFA / CNRD ATIVO! Novas contratações estão bloqueadas até a regularização "
            "da Cesta Operacional/Trabalhista na aba Finanças."
        )

    report = fb["scout"]["report"]
    target = next((m for m in report if m["id"] == player_id), None)
    if not target:
        return False, "Este atleta não está no relatório atual do Departamento de Scout."

    fee = round(float(target["fee"]), 2)
    luvas = round(max(1.5, (target["salary"] * 3.0) / 1000.0), 2) if fee == 0.0 else round(fee * 0.08, 2)
    # Intermediação e comissões (5% a 10% do valor da operação — parcelada ao longo do contrato)
    comm = (
        round(fee * random.uniform(0.06, 0.09), 2)
        if fee > 0.0
        else round(((target["salary"] * 36.0) / 1000.0) * 0.07, 2)
    )
    upfront_fee = round(fee * 0.40, 2)
    upfront_luvas = round(luvas * 0.50, 2)
    upfront_comm = round(comm * 0.30, 2)
    total_upfront = round(upfront_fee + upfront_luvas + upfront_comm, 2)

    if fin["cash"] < total_upfront:
        return False, (
            f"Caixa insuficiente para desembolso imediato de R$ {total_upfront:.1f} mi "
            f"(entrada R$ {upfront_fee:.1f} mi + luvas R$ {upfront_luvas:.1f} mi + comissão R$ {upfront_comm:.1f} mi)."
        )

    spent = fin["ytd_exp"].get("Contratações", 0.0)
    plan = fin["budget"].get("Contratações", 60.0)
    if spent + fee + luvas > plan * (1.0 + state["statute"]["tolerancia_orcamento_pct"] / 100.0):
        res = politics.simulate_ca_vote(
            state, f"Remanejamento Orçamentário para contratar {target['name']} (R$ {fee + luvas:.1f} mi, Art. 106 §3º)",
            tech_merit=-8.0,
        )
        if not res["approved"]:
            return False, (
                f"Compra excede o teto de Contratações (R$ {plan:.0f} mi) e o CA NEGOU o remanejamento "
                f"({res['yes']} x {res['no']}, Art. 106 §3º)."
            )

    fin["cash"] = round(fin["cash"] - total_upfront, 2)
    fin["cf_ytd"]["saidas_parcelas_compras"] = round(fin["cf_ytd"]["saidas_parcelas_compras"] + total_upfront, 2)
    fin["dre_ytd"]["intermediacao_comissoes"] = round(fin["dre_ytd"]["intermediacao_comissoes"] + comm, 2)
    fin["ytd_exp"]["Contratações"] = round(spent + fee + luvas, 2)

    # Parcelas futuras entram EXCLUSIVAMENTE em payables (evita dupla contagem no Balanço!)
    rem_buy = round((fee - upfront_fee) + (luvas - upfront_luvas), 2)
    if rem_buy > 0.05:
        pid = fin.get("next_payable_id", 1)
        fin["next_payable_id"] = pid + 1
        fin["payables"].append({
            "id": pid,
            "desc": f"Parcelas compra/luvas — {target['name']}",
            "kind": "compra",
            "monthly": round(rem_buy / 18.0, 2),
            "months": 18,
        })
    rem_comm = round(comm - upfront_comm, 2)
    if rem_comm > 0.05:
        pid = fin.get("next_payable_id", 1)
        fin["next_payable_id"] = pid + 1
        fin["payables"].append({
            "id": pid,
            "desc": f"Intermediação/Agente — {target['name']}",
            "kind": "comissao",
            "monthly": round(rem_comm / 12.0, 2),
            "months": 12,
        })

    # Ativo Intangível: custo de aquisição (compra + luvas) amortizado linearmente em 36 meses (3 anos)
    acq_cost = round(fee + luvas, 2)
    fb["scout"]["report"] = [m for m in report if m["id"] != player_id]
    new_p = {
        "id": target["id"], "name": target["name"], "pos": target["pos"], "age": target["age"],
        "ovr": target["ovr"], "pot": target["pot"], "salary": target["salary"],
        "contract_end": state["season"] + 3, "value": target["value"],
        "acquisition_cost": acq_cost,
        "book_value": acq_cost,
        "monthly_amort": round(acq_cost / 36.0, 3),
        "fitness": 92, "morale": 82, "injured": 0, "goals": 0, "assists": 0, "apps": 0, "cotia": False,
    }
    fb["squad"].append(new_p)
    state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + (4 if target["ovr"] >= 75 else 2))
    st_extra = ""
    if target["ovr"] >= 75:
        fin["socio_torcedor"]["membros"] = min(160000, fin["socio_torcedor"]["membros"] + 2500)
        st_extra = " Contratação de impacto impulsionou +2.500 Sócios Torcedores!"
    msg = (
        f"Reforço contratado: {new_p['name']} ({new_p['pos']}, OVR {new_p['ovr']}) — "
        f"Intangível R$ {acq_cost:.1f} mi (amort. R$ {new_p['monthly_amort']:.2f} mi/mês) • "
        f"Comissão agente R$ {comm:.1f} mi • Saída à vista R$ {total_upfront:.1f} mi.{st_extra}"
    )
    add_news(state, "Mercado", msg); save_game(state)
    return True, msg


def action_respond_offer(state: dict, offer_id: int, accept: bool) -> tuple[bool, str]:
    fb = state["football"]
    fin = state["finance"]
    off = next((o for o in fb["incoming_offers"] if o["id"] == offer_id), None)
    if not off:
        return False, "Proposta não encontrada."
    fb["incoming_offers"] = [o for o in fb["incoming_offers"] if o["id"] != offer_id]
    if not accept:
        save_game(state)
        return True, f"Proposta do {off['buyer']} por {off['player_name']} recusada."

    pl = next((p for p in fb["squad"] if p["id"] == off["player_id"]), None)
    book_val = round(float(pl.get("book_value", 0.0)), 2) if pl else 0.0
    is_cotia = bool(pl.get("cotia", False)) if pl else False
    fb["squad"] = [p for p in fb["squad"] if p["id"] != off["player_id"]]

    amount = round(float(off["amount"]), 2)
    solidarity = round(amount * 0.05, 2)   # Mecanismo de solidariedade FIFA (5%)
    agent_comm = round(amount * 0.07, 2)   # Intermediação na venda (7%)
    acc_profit = round(amount - book_val - solidarity - agent_comm, 2)

    # Metade da solidariedade + comissão sai na entrada, metade em 6 parcelas
    upfront_ded = round((solidarity + agent_comm) * 0.5, 2)
    net_upfront = round(max(0.0, off["upfront"] - upfront_ded), 2)
    fin["cash"] = round(fin["cash"] + net_upfront, 2)
    fin["cf_ytd"]["entradas_vendas_vista"] = round(fin["cf_ytd"]["entradas_vendas_vista"] + net_upfront, 2)

    rid = fin.get("next_receivable_id", 1)
    fin["next_receivable_id"] = rid + 1
    fin["receivables"].append({
        "id": rid,
        "desc": f"Venda de {off['player_name']} ({off['buyer']})",
        "kind": "venda",
        "monthly": off["monthly"],
        "months": off["months"],
    })
    rem_ded = round((solidarity + agent_comm) - upfront_ded, 2)
    if rem_ded > 0.05:
        pid = fin.get("next_payable_id", 1)
        fin["next_payable_id"] = pid + 1
        fin["payables"].append({
            "id": pid,
            "desc": f"Solidariedade/Comissão venda — {off['player_name']}",
            "kind": "comissao",
            "monthly": round(rem_ded / 6.0, 2),
            "months": 6,
        })

    # DRE (Competência): lucro contábil = venda - baixa do intangível - solidariedade - comissão!
    fin["dre_ytd"]["venda_atletas_bruta"] = round(fin["dre_ytd"]["venda_atletas_bruta"] + amount, 2)
    fin["dre_ytd"]["venda_atletas_custo_contabil"] = round(fin["dre_ytd"]["venda_atletas_custo_contabil"] + book_val, 2)
    fin["dre_ytd"]["venda_atletas_lucro"] = round(fin["dre_ytd"]["venda_atletas_lucro"] + acc_profit, 2)
    fin["dre_ytd"]["intermediacao_comissoes"] = round(fin["dre_ytd"]["intermediacao_comissoes"] + agent_comm, 2)
    fin["ytd_rev"]["Venda de atletas"] = round(fin["ytd_rev"].get("Venda de atletas", 0.0) + amount, 2)

    cotia_tag = " [Made in Cotia: custo contábil R$ 0 — lucro quase integral na DRE!]" if is_cotia else f" [Baixa intangível: R$ {book_val:.1f} mi]"
    msg = (
        f"{off['player_name']} vendido ao {off['buyer']} por R$ {amount:.1f} mi "
        f"(líquido à vista R$ {net_upfront:.1f} mi + {off['months']}x R$ {off['monthly']:.1f} mi em Recebíveis • "
        f"Lucro contábil DRE: R$ {acc_profit:+.1f} mi).{cotia_tag}"
    )
    add_news(state, "Mercado", msg); save_game(state)
    return True, msg


def action_renegotiate_salary(state: dict, player_id: int) -> tuple[bool, str]:
    p = next((x for x in state["football"]["squad"] if x["id"] == player_id), None)
    if not p:
        return False, "Atleta não encontrado."
    if p["salary"] < 250:
        return False, f"{p['name']} já tem salário reduzido."
    if random.random() < 0.68:
        old = p["salary"]
        p["salary"] = int(round(p["salary"] * 0.82))
        p["contract_end"] = max(p["contract_end"], state["season"] + 1)
        p["morale"] = max(35, p["morale"] - 5)
        # Toda renovação/readequação tem comissão de intermediação (5% do valor anual)
        fin = state["finance"]
        comm = round(((p["salary"] * 12.0) / 1000.0) * 0.05, 2)
        if comm >= 0.05:
            fin["dre_ytd"]["intermediacao_comissoes"] = round(fin["dre_ytd"]["intermediacao_comissoes"] + comm, 2)
            pid = fin.get("next_payable_id", 1)
            fin["next_payable_id"] = pid + 1
            fin["payables"].append({
                "id": pid,
                "desc": f"Comissão readequação — {p['name']}",
                "kind": "comissao",
                "monthly": round(comm / 6.0, 2),
                "months": 6,
            })
        msg = (
            f"Readequação salarial fechada com {p['name']}: de R$ {old} mil para R$ {p['salary']} mil/mês "
            f"(comissão de intermediação R$ {comm:.2f} mi parcelada em 6x)."
        )
        add_news(state, "Futebol", msg); save_game(state)
        return True, msg
    p["morale"] = max(25, p["morale"] - 8)
    save_game(state)
    return False, f"Staff de {p['name']} recusou a redução salarial neste momento."


def action_hire_coach(state: dict, coach_name: str) -> tuple[bool, str]:
    cand = next((c for c in data.COACH_MARKET if c["name"] == coach_name), None)
    if not cand:
        return False, "Técnico não encontrado."
    fin = state["finance"]
    multa = round(state["football"]["coach"]["salary"] * 3.0, 1)
    if fin["cash"] < multa:
        return False, f"Caixa insuficiente para multa rescisória de R$ {multa:.1f} mi."
    fin["cash"] = round(fin["cash"] - multa, 2)
    fin["dre_ytd"]["operacao_futebol"] = round(fin["dre_ytd"]["operacao_futebol"] + multa, 2)
    fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + multa, 2)
    fin["ytd_exp"]["Operação do futebol"] = round(fin["ytd_exp"].get("Operação do futebol", 0.0) + multa, 2)
    old_name = state["football"]["coach"]["name"]
    state["football"]["coach"] = {**deepcopy(cand), "contract_end": state["season"] + 2}
    # Novo técnico atualiza imediatamente os pedidos de características para o Scout!
    football.refresh_monthly_scout_report(state)
    prof = "Adaptável" if cand["adaptability"] >= 65 else ("Moderado" if cand["adaptability"] >= 42 else "Teimoso")
    msg = f"{old_name} demitido (multa R$ {multa:.1f} mi). {coach_name} ({cand['preferred_formation']}, {prof}) assume e envia novos pedidos ao Scout!"
    add_news(state, "Futebol", msg); save_game(state)
    return True, msg


def action_anticipate_fidc(state: dict, receivable_id: int) -> tuple[bool, str]:
    ok, msg = finance.anticipate_receivable_fidc(state, receivable_id)
    if ok:
        add_news(state, "Finanças", msg)
        save_game(state)
    return ok, msg


def action_adjust_social_fee(state: dict, delta: float) -> tuple[bool, str]:
    """Aumenta ou reduz a taxa de manutenção do Clube Social (impacto direto nos Associados e no CD!)."""
    fin = state["finance"]
    cur = fin.get("social_fee_index", 1.0)
    step = 0.10 if delta > 0 else -0.10
    nxt = round(max(0.80, min(1.30, cur + step)), 2)
    if nxt == cur:
        return False, "A taxa de manutenção do Clube Social já está no limite estatutário."
    fin["social_fee_index"] = nxt
    if step > 0:
        state["metrics"]["associados"] = max(5, state["metrics"]["associados"] - 7)
        politics.shift_faction_support(state, "tradicao", -5.0)
        politics.shift_faction_support(state, "anterior", -3.0)
        msg = (
            f"Taxa de manutenção do Clube Social reajustada para {int(nxt * 100)}% do padrão (+receita mensal): "
            "forte reação negativa dos sócios (-7 Associados) e oposição da ala Tradição Tricolor no CD!"
        )
    else:
        state["metrics"]["associados"] = min(100, state["metrics"]["associados"] + 5)
        politics.shift_faction_support(state, "tradicao", +3.5)
        msg = (
            f"Taxa de manutenção do Clube Social reduzida para {int(nxt * 100)}% do padrão: "
            "+5 Associados e ganho político com conselheiros da sede social (menor receita social)."
        )
    add_news(state, "Clube Social", msg); save_game(state)
    return True, msg


def action_finance_operation(state: dict, op: str) -> tuple[bool, str]:
    fin = state["finance"]
    if op == "renegociar_bancos":
        if fin.get("renegotiated_year") == state["season"]:
            return False, "Você já renegociou a Cesta Bancária nesta temporada."
        merit = (state["metrics"]["governanca"] - 55) * 0.6
        res = politics.simulate_ca_vote(state, "Reestruturação da Cesta Bancária / FIDC (Alongamento)", tech_merit=10.0 + merit)
        if res["approved"]:
            fin["renegotiated_year"] = state["season"]
            fin["macro"]["spread_risco_anual"] = max(4.0, round(fin["macro"]["spread_risco_anual"] - 0.75, 2))
            fin["debt"]["bancaria"]["amort"] = max(3.0, round(fin["debt"]["bancaria"]["amort"] * 0.80, 2))
            fin["debt"]["bancaria"]["curto_prazo_pct"] = max(0.50, round(fin["debt"]["bancaria"]["curto_prazo_pct"] - 0.08, 2))
            fin["source_garnishment_pct"] = 0.0
            msg = (
                f"Reestruturação aprovada pelo CA ({res['yes']} x {res['no']})! "
                f"Spread reduzido para {fin['macro']['spread_risco_anual']:.2f}% a.a., perfil alongado e retenções na fonte suspensas."
            )
            add_news(state, "Finanças", msg); save_game(state)
            return True, msg
        return False, f"CA rejeitou a reestruturação bancária ({res['yes']} x {res['no']})."

    if op == "emprestimo_emergencial":
        res = politics.simulate_ca_vote(state, "Linha de Crédito de Capital de Giro (R$ 40 mi)", tech_merit=-5.0)
        if not res["approved"]:
            return False, f"Conselho de Administração barrou o empréstimo ({res['yes']} x {res['no']})."
        fin["cash"] = round(fin["cash"] + 40.0, 2)
        fin["cf_ytd"]["entradas_antecipacoes"] = round(fin["cf_ytd"]["entradas_antecipacoes"] + 40.0, 2)
        fin["debt"]["bancaria"]["saldo"] = round(fin["debt"]["bancaria"]["saldo"] + 42.0, 2)
        fin["macro"]["spread_risco_anual"] = min(8.5, round(fin["macro"]["spread_risco_anual"] + 0.30, 2))
        state["metrics"]["governanca"] = max(5, state["metrics"]["governanca"] - 3)
        msg = (
            f"Capital de giro captado: +R$ 40,0 mi no caixa (Cesta Bancária +R$ 42,0 mi; "
            f"spread subiu para {fin['macro']['spread_risco_anual']:.2f}% a.a.)."
        )
        add_news(state, "Finanças", msg); save_game(state)
        return True, msg

    if op == "settle_operacional":
        amt = 20.0
        if fin["cash"] < amt:
            return False, f"Caixa insuficiente para quitação operacional/CNRD (necessário R$ {amt:.1f} mi)."
        fin["cash"] = round(fin["cash"] - amt, 2)
        fin["cf_ytd"]["saidas_servico_divida"] = round(fin["cf_ytd"]["saidas_servico_divida"] + amt, 2)
        fin["debt"]["operacional"]["saldo"] = round(max(0.0, fin["debt"]["operacional"]["saldo"] - amt), 2)
        fin["unpaid_salary_balance"] = round(max(0.0, fin["unpaid_salary_balance"] - amt), 2)
        fin["salary_delay_months"] = max(0, fin["salary_delay_months"] - 2)
        fin["cnrd_cases"] = max(0, fin["cnrd_cases"] - 2)
        lifted = ""
        if fin.get("transfer_ban") and fin["cnrd_cases"] == 0 and fin["salary_delay_months"] == 0:
            fin["transfer_ban"] = False
            lifted = " TRANSFER BAN DA FIFA LEVANTADO!"
        for p in state["football"]["squad"]:
            p["morale"] = min(98, p["morale"] + 6)
        msg = (
            f"Quitação parcial da Cesta Operacional (-R$ {amt:.1f} mi): direitos de imagem amortizados, "
            f"ações CNRD reduzidas para {fin['cnrd_cases']} e +6 Moral do elenco.{lifted}"
        )
        add_news(state, "Finanças", msg); save_game(state)
        return True, msg

    if op == "regularize_fiscal":
        amt = 15.0
        if fin["cash"] < amt:
            return False, f"Caixa insuficiente para regularização fiscal PROFUT/CND (necessário R$ {amt:.1f} mi)."
        fin["cash"] = round(fin["cash"] - amt, 2)
        fin["cf_ytd"]["saidas_servico_divida"] = round(fin["cf_ytd"]["saidas_servico_divida"] + amt, 2)
        fin["debt"]["fiscal"]["saldo"] = round(max(0.0, fin["debt"]["fiscal"]["saldo"] - amt), 2)
        fin["fiscal_missed_installments"] = 0
        was_invalid = not fin.get("cnd_valid", True)
        fin["cnd_valid"] = True
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 4)
        cnd_txt = " Certidão Negativa de Débito (CND) RESTABELECIDA e Lei de Incentivo para Cotia liberada!" if was_invalid else " Parcelas PROFUT em dia e CND preservada."
        msg = f"Regularização da Cesta Fiscal (-R$ {amt:.1f} mi): +4 Governança.{cnd_txt}"
        add_news(state, "Finanças", msg); save_game(state)
        return True, msg

    if op == "campanha_st":
        if fin["cash"] < 2.0:
            return False, "Caixa insuficiente (custo R$ 2,0 mi)."
        fin["cash"] = round(fin["cash"] - 2.0, 2)
        fin["dre_ytd"]["admin_compliance"] = round(fin["dre_ytd"]["admin_compliance"] + 2.0, 2)
        fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + 2.0, 2)
        fin["ytd_exp"]["Administrativo"] = round(fin["ytd_exp"].get("Administrativo", 0.0) + 2.0, 2)
        gain = random.randint(3500, 7000)
        fin["socio_torcedor"]["membros"] = min(160000, fin["socio_torcedor"]["membros"] + gain)
        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 3)
        msg = f"Campanha do Sócio Torcedor lançada: +{gain:,} novos sócios!".replace(",", ".")
        add_news(state, "Marketing", msg); save_game(state)
        return True, msg

    return False, "Operação desconhecida."


def action_resolve_cabinet_event(state: dict, option_id: str) -> tuple[bool, list[str]]:
    ok, msgs = cabinet_events.resolve_cabinet_event(state, option_id)
    if ok:
        save_game(state)
    return ok, msgs


def action_defer_cabinet_event(state: dict) -> tuple[bool, str]:
    ev = state.get("cabinet", {}).get("active")
    if not ev:
        return False, "Nenhum Evento de Gabinete pendente."
    ev["deferred"] = True
    save_game(state)
    return True, f"Dilema '{ev['title']}' movido para a fila de pendências (prazo restante: {ev.get('days_left', 1)} dia(s))."


