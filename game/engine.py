"""Motor central v7 do Presidente Tricolor:
- Correção definitiva de soft-lock (etapas passivas nunca bloqueiam; sessões votáveis exigem ação explícita + fallback);
- Motor probabilístico Dixon-Coles 9×9 (α=0,030, ρ=-0,10), Paulistão 8R (4 Potes), Pirâmide Nacional (Séries A/B/C/D)
  e Libertadores + Sul-Americana simultâneas;
- Infraestrutura (MorumBIS, CT Barra Funda, CFA Cotia), Arbitragem/CBF, DM transparente, Scout multidisciplinar
  com cauda longa, Mercado dinâmico de Técnicos, Gestão ativa de Elenco, Cotia com diretrizes e Comunicação procedural.
"""

import json
import os
import random
from copy import deepcopy
from datetime import date, timedelta

from . import (
    data, statute, football, finance, politics, events, commercial,
    messages, cabinet_events, infrastructure, refereeing, scout_system,
    coaches, competitions_pyramid, social_feed, torcida, competition_formats,
    psychometrics,
)


SAVE_DIR = os.environ.get("SPFC_SAVE_DIR") or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "saves")
SAVE_FILE = os.path.join(SAVE_DIR, "save_spfc.json")

DEFAULT_HOME_SLOTS = [
    "agenda",
    "next_match",
    "dm_brief",
    "brasileirao",
    "financas",
    "stats",
    "comp_parl",
]


def ensure_v8_compat(state: dict) -> dict:
    """Garante compatibilidade total com saves v5–v8.2 ao migrar para v9.1."""
    state["schema_version"] = 9
    cab = state.setdefault("cabinet", cabinet_events.create_initial_cabinet_state())
    cab.setdefault("pending_queue", [])
    cab.setdefault("pressure_regime", "normal")
    cab.setdefault("regime_days_left", 14)

    state.setdefault("infrastructure", infrastructure.create_initial_infrastructure())
    state.setdefault("communication_flags", {})
    state.setdefault("recent_msg_signatures", [])
    state.setdefault("msg_template_cooldowns", {})
    state.setdefault("press_conference", None)

    ui_prefs = state.setdefault("ui_prefs", {})
    slots = ui_prefs.get("home_slots")
    if not isinstance(slots, list) or len(slots) != 7:
        ui_prefs["home_slots"] = list(DEFAULT_HOME_SLOTS)
    ui_prefs.setdefault("inbox_muted", [])
    ui_prefs.setdefault("matchday_mode", "live")
    ui_prefs.setdefault("auto_goal_replay", True)
    ui_prefs.setdefault("matchday_speed", "4x")
    social_feed.ensure_social_feed(state)
    torcida.ensure_torcida_v82(state)
    commercial.ensure_commercial_v93(state)
    psychometrics.ensure_psychometrics_v9(state)
    # Saneia elencos rivais legados (remove nomes reais cruzados ou duplicados entre clubes)
    fb_c = state.get("football", {}).get("clubs") or {}
    if fb_c:
        seen_rival_names: set[str] = set()
        custom_map = state.get("football", {}).get("custom_rival_squads") or {}
        for cname, cobj in fb_c.items():
            if cname in custom_map and isinstance(custom_map[cname], list):
                cobj["custom_squad"] = custom_map[cname]
            kps = cobj.get("key_players") or []
            if not kps:
                continue
            crng = __import__("random").Random(sum(ord(ch) for ch in cname) * 31 + 2093)
            for kp in kps:
                nk = psychometrics._norm_name_key(kp.get("name", ""))
                if not nk or nk in psychometrics.BLOCKED_REAL_PLAYER_NAMES or nk in seen_rival_names:
                    kp["name"] = psychometrics.generate_coherent_rival_name(crng, seen_rival_names)
                else:
                    seen_rival_names.add(nk)

    # Garante perfis nos executivos contratados e candidatos
    exec_prof_map = {e["name"]: e.get("perfil", "tecnico") for e in ([data.EXEC_PENDING] + data.EXEC_INITIAL + data.EXEC_CANDIDATES)}
    for ex in state["politics"].get("executives", []):
        ex.setdefault("perfil", exec_prof_map.get(ex["name"], "tecnico"))
    for ex in state["politics"].get("exec_candidates", []):
        ex.setdefault("perfil", exec_prof_map.get(ex["name"], "tecnico"))

    # Normaliza pending_reform legado (etapa passiva nunca bloqueia!)
    pr = state["politics"].get("pending_reform")
    if pr:
        if pr.get("stage") == "comissao":
            pr["awaiting_action"] = False
        elif pr.get("stage") == "cd":
            pr["stage"] = "cd_session" if int(pr.get("days_left", 0)) <= 0 else "cd_wait"
            pr["awaiting_action"] = pr["stage"] == "cd_session"
        elif pr.get("stage") == "age":
            pr["stage"] = "age_session" if int(pr.get("days_left", 0)) <= 0 else "age_wait"
            pr["awaiting_action"] = pr["stage"] == "age_session"
        else:
            pr.setdefault("awaiting_action", pr.get("stage") in ("cd_session", "age_session"))
        ref = statute.get_reform(pr.get("id", ""))
        if ref:
            pr.setdefault("title", ref["title"])

    fb = state["football"]
    fb.setdefault("consecutive_losses", 0)
    fb.setdefault("season_matches_played", 0)
    fb.setdefault("last_match_date", None)
    fb.setdefault("last_lineup_ids", [])
    fb.setdefault("pitch_condition", 88)
    fb.setdefault("youth_directive", "autonomia")
    fb.setdefault("medical", football.create_initial_medical())
    refereeing.ensure_refereeing_v82(state)
    fb.setdefault("coach_market", coaches.create_initial_coach_market())
    fb.setdefault("coach_negotiation", None)
    fb.setdefault("pending_coach_arrival", None)
    fb.setdefault("last_signed_players", [])
    fb.setdefault("friendly_termination", None)
    fb.setdefault("match_reports", [])
    fb.setdefault("next_match_id", len(fb.get("match_reports", [])) + 1)
    fb.setdefault("serie_b_pool", deepcopy(data.SERIE_B))
    fb.setdefault("serie_c_pool", deepcopy(data.SERIE_C))
    fb.setdefault("serie_d_pool", deepcopy(data.SERIE_D))

    coach = fb.get("coach", {})
    coach.setdefault("confidence", 72)
    coach.setdefault("promises", [])
    coach.setdefault("promises_labels", [])

    state.setdefault("club_game_model", "pressao_alta")
    scout_system.ensure_scout_v8(state)

    for p in fb.get("squad", []):
        p.setdefault("transfer_listed", False)
        p.setdefault("loan_listed", False)
        p.setdefault("separated", False)
        p.setdefault("unhappy_reason", None)
        # v8.0 — tenure, desempenho e ciclo de contratos
        p.setdefault("signed_date", "2026-01-01")
        p.setdefault("apps_since_signed", 20)
        p.setdefault("rating_sum_season", 0.0)
        p.setdefault("rated_apps_season", 0)
        p.setdefault("pre_contract_club", None)
        p.setdefault("pre_contract_date", None)
    for y in fb.get("cotia_academy", []):
        y.setdefault("contract_end", state["season"] + 2)
        y.setdefault("months_ready_waiting", 0)
        y.setdefault("satisfaction", 78)
        y.setdefault("harassment_clubs", [])
        y.setdefault("refusing_renewal", False)

    # Garante clubes da pirâmide completa no cadastro de rivais
    clubs = fb.setdefault("clubs", {})
    for pool in (data.SERIE_A, data.SERIE_B, data.SERIE_C, data.SERIE_D, data.REGIONAL_ASCENDING_POOL, data.PAULISTAO, data.LIBERTADORES_POOL, data.SULAMERICANA_POOL):
        for name, ovr in pool.items():
            if name != "São Paulo":
                if name not in clubs:
                    clubs[name] = football._build_opponent_club(name, ovr)
                else:
                    clubs[name].setdefault("season_matches_played", 0)
                    clubs[name].setdefault("last_match_date", None)
                    clubs[name].setdefault("rotated_last", False)
                    clubs[name].setdefault("recent_results", [])
                    clubs[name].setdefault("key_players", football._build_opponent_club(name, ovr)["key_players"])

    # Garante Séries B, C, D e Continental Secundária em saves migrados da v6
    comps = fb.get("competitions", {})
    if comps and ("serie_b" not in comps or "continental_secondary" not in comps):
        dates = football._generate_season_dates(state["season"])
        if "serie_b" not in comps:
            pyr = competitions_pyramid.create_national_pyramid(
                state["season"], dates["br"],
                serie_b_clubs=fb.get("serie_b_pool"),
                serie_c_clubs=fb.get("serie_c_pool"),
                serie_d_clubs=fb.get("serie_d_pool"),
            )
            comps["serie_b"] = pyr["serie_b"]
            comps["serie_c"] = pyr["serie_c"]
            comps["serie_d"] = pyr["serie_d"]
        if "continental_secondary" not in comps:
            cur_c = comps.get("continental", {}).get("name", "Sul-Americana")
            sec_name = "Libertadores" if cur_c == "Sul-Americana" else "Sul-Americana"
            comps["continental_secondary"] = competitions_pyramid.create_secondary_continental(
                state["season"], sec_name, dates["cont_group"], dates["cont_ko"],
                serie_a_clubs=fb.get("serie_a_pool"),
            )

    for o in fb.get("incoming_offers", []):
        o.setdefault("days_left", 10)
        o.setdefault("offer_type", "transfer")
    com = state["commercial"]
    com.setdefault("cabinet_trust_mod", 0.0)
    for o in com.get("pending_offers", []):
        o.setdefault("days_left", 14)
    state["finance"].setdefault("cabinet_monthly_cost_delta", 0.0)

    # v8.0 — Core econômico: histórico plurianual, inflação de custos, staff fixo
    fin = state["finance"]
    fin.setdefault("cost_inflation_index", 1.0)
    fin.setdefault("staff_support_monthly", 3.80)
    fin.setdefault("financial_history", {})
    fin.setdefault("sporting_targets_ack", {})
    fin["budget_targets"].setdefault("copa_brasil_min_stage", 2)
    fin["budget_targets"].setdefault("continental_min_stage", 1)
    fin["budget_targets"].setdefault("brasileirao_max_pos", 6)
    coaches.ensure_coach_v8(state)
    return state


ensure_v7_compat = ensure_v8_compat
ensure_v6_compat = ensure_v8_compat


def new_game(
    president_name: str = data.PRESIDENT_DEFAULT,
    vice_name: str = data.VICE_DEFAULT,
    club_game_model: str = "pressao_alta",
) -> dict:
    pol = politics.create_initial_politics(president_name, vice_name)

    state = {
        "schema_version": 8,
        "club_game_model": club_game_model if club_game_model in scout_system.GAME_MODELS else "pressao_alta",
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
        "infrastructure": infrastructure.create_initial_infrastructure(),
        "football": football.create_initial_football(),
        "politics": pol,
        "cabinet": cabinet_events.create_initial_cabinet_state(),
        "messages": [],
        "last_message_date": None,
        "next_msg_id": 1,
        "communication_flags": {},
        "recent_msg_signatures": [],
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
                    f"construa Confiança Geral para destravar o Rating Comercial, indique os 3 Independentes ao CA (Art. 100), "
                    f"monte sua equipe multidisciplinar de Scout e gerencie a Infraestrutura (MorumBIS, CT e Cotia)."
                ),
            }
        ],
    }
    if state["football"].get("scout", {}).get("club_plan") is not None:
        state["football"]["scout"]["club_plan"]["game_model"] = state["club_game_model"]
    ensure_v8_compat(state)
    scout_system.ensure_scout_v8(state)
    football.refresh_monthly_scout_report(state)
    commercial.evaluate_commercial_rating(state)
    commercial.generate_spot_offer(state, "shirt", "mangas", manual=False)
    coaches.refresh_coach_trusted_players(state)
    football.check_contract_milestones_monthly(state)
    nxt = football.get_next_fixture(state)
    if nxt:
        refereeing.get_or_assign_next_referee(state, nxt)
    return state


def add_news(state: dict, cat: str, text: str) -> None:
    state["news"].insert(0, {"date": state["date"], "cat": cat, "text": text})
    state["news"] = state["news"][:80]
    # Publica eventos relevantes na timeline oficial da Rede Social (@SaoPauloFC)
    if cat in ("Futebol", "Partida", "Resultado", "Título", "Mercado", "Contratos", "Finanças", "Orçamento", "Comercial", "Infraestrutura", "Estatuto", "Institucional", "Cotia", "Arbitragem"):
        low = (text or "").lower()
        if any(w in low for w in ("vitória", "derrota", "empate", "campeão", "eliminado", "classific", "venceu", "perdeu", "x ")):
            kind = "match"
        elif cat in ("Mercado", "Contratos", "Cotia"):
            kind = "transfer"
        elif cat in ("Finanças", "Orçamento", "Comercial", "Infraestrutura"):
            kind = "finance"
        else:
            kind = "club"
        # Evita inundar a rede social com micro-operações repetidas no mesmo dia
        posts = state.get("social_posts", [])
        same_day = sum(1 for p in posts[:5] if p.get("date") == state["date"])
        if same_day < 3 or kind == "match":
            social_feed.create_social_post(state, cat, text, post_kind=kind)


def save_game(state: dict) -> None:
    os.makedirs(SAVE_DIR, exist_ok=True)
    tmp_file = SAVE_FILE + ".tmp"
    with open(tmp_file, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=2)
    os.replace(tmp_file, SAVE_FILE)


def load_game() -> dict | None:
    if not os.path.exists(SAVE_FILE):
        return None
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            st = json.load(f)
        if (
            st.get("schema_version") not in (5, 6, 7, 8, 9)
            or "dre_ytd" not in st.get("finance", {})
            or "clubs" not in st.get("football", {})
            or "relevancia_nacional" not in st.get("commercial", {})
            or not st.get("politics", {}).get("councilors")
        ):
            return None
        return ensure_v8_compat(st)
    except Exception:
        return None


def _parse_date(s: str) -> date:
    y, m, d = [int(x) for x in s.split("-")]
    return date(y, m, d)


def compute_blocking_tasks(state: dict) -> list[dict]:
    """Fila de pendências críticas EXECUTÁVEIS (blockingTasks).

    REGRA ANTI-SOFT-LOCK (v7):
    - Etapas passivas que apenas aguardam passagem de tempo (ex.: Reforma em Etapa 'comissao', 'cd_wait', 'age_wait')
      NUNCA entram em blockingTasks!
    - Apenas itens com ação executável imediata entram nesta fila.
    """
    tasks: list[dict] = []
    if state.get("game_over"):
        return tasks

    cab_ev = state.get("cabinet", {}).get("active")
    if cab_ev and cab_ev.get("options") and not cab_ev.get("deferred"):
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
            "executable": True,
        })

    act_ev = state.get("active_event")
    if act_ev and act_ev.get("choices"):
        tasks.append({
            "id": f"event_{act_ev['id']}",
            "kind": "statutory_event",
            "category": "ESTATUTO",
            "title": act_ev["title"],
            "subtitle": act_ev.get("tag", "Deliberação Obrigatória"),
            "urgency": "Obrigatório",
            "actionLabel": "Abrir Deliberação →",
            "screen": "home",
            "sub": "resumo",
            "target": "dl-active-event",
            "executable": True,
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
            "executable": True,
        })

    # Reforma Estatutária: SOMENTE bloqueia quando em sessão de votação com botão executável (cd_session / age_session)!
    pr = state.get("politics", {}).get("pending_reform")
    if pr and pr.get("awaiting_action") and pr.get("stage") in ("cd_session", "age_session"):
        is_cd = pr["stage"] == "cd_session"
        tasks.append({
            "id": f"reform_{pr['id']}_{pr['stage']}",
            "kind": "statute_vote",
            "category": "ESTATUTO",
            "title": f"Sessão de Votação: {pr.get('title', pr['id'])}",
            "subtitle": (
                "Plenário do Conselho Deliberativo (260) convocado — abra a votação nominal!"
                if is_cd else
                "Assembleia Geral Extraordinária (AGE) convocada — realize a votação final!"
            ),
            "urgency": "Votar Agora",
            "actionLabel": "Abrir Sessão de Votação →",
            "screen": "estatuto",
            "sub": "reformas",
            "target": "dl-statute-vote",
            "executable": True,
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
                "executable": True,
            })

    for o in state.get("football", {}).get("incoming_offers", []):
        dl = int(o.get("days_left", 10))
        if dl <= 4:
            tasks.append({
                "id": f"tr_offer_{o['id']}",
                "kind": "transfer_offer",
                "category": "MERCADO",
                "title": f"Proposta expirando: {o['player_name']} → {o['buyer']}",
                "subtitle": f"R$ {o['amount']:.1f} mi — expira em {dl} dia(s).",
                "urgency": f"Expira {dl}d",
                "actionLabel": "Ir para Mercado →",
                "screen": "mercado",
                "sub": "propostas",
                "target": f"dl-tr-offer-{o['id']}",
                "executable": True,
            })

    return tasks


def advance_next(state: dict) -> dict:
    """Avança dia a dia até o próximo jogo do São Paulo, fechamento mensal, sessão de votação, evento ou máx. 7 dias."""
    ensure_v8_compat(state)
    if state.get("game_over"):
        return {"ok": False, "messages": ["O mandato foi encerrado. Inicie um novo mandato para jogar novamente."]}
    if state.get("active_event"):
        return {"ok": False, "messages": ["Há uma deliberação obrigatória pendente antes de continuar."]}
    cab_act = state.get("cabinet", {}).get("active")
    if cab_act and not cab_act.get("deferred"):
        return {"ok": False, "messages": [f"Responda ao Evento de Gabinete pendente: {cab_act['title']}."]}
    pr_block = state.get("politics", {}).get("pending_reform")
    if pr_block and pr_block.get("awaiting_action") and pr_block.get("stage") in ("cd_session", "age_session"):
        return {"ok": False, "messages": [f"Abra e execute a votação da reforma '{pr_block.get('title', pr_block['id'])}' na aba Estatuto & Reformas."]}

    log_msgs = []
    med_mods = football.compute_medical_modifiers(state)
    days_advanced = 0
    last_sp_report = None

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
            infra_eff = infrastructure.compute_infrastructure_effects(state)
            fb_p["pitch_condition"] = min(96, int(fb_p.get("pitch_condition", 88)) + (3 if infra_eff["pitch_resilience"] >= 1.1 else 2))

        # Recuperação física diária dos atletas saudáveis (integrada ao DM + CT Barra Funda)
        daily_rec = max(1, 2 + (1 if med_mods["total_recovery_bonus"] >= 2 else 0))
        for p in state["football"]["squad"]:
            if p["injured"] == 0 and not p.get("separated"):
                p["fitness"] = min(100, p["fitness"] + daily_rec)

        # 0. Prazos diários: ofertas comerciais, ofertas de venda e fila de Gabinete
        for em in commercial.tick_commercial_offers_daily(state):
            if em.startswith("__OFFER_OK__:"):
                parts = em.split(":", 2)
                txt = parts[2] if len(parts) > 2 else em
                log_msgs.append(txt)
                add_news(state, "Comercial", txt)
                mid = state.get("next_msg_id", 1); state["next_msg_id"] = mid + 1
                state.setdefault("messages", []).insert(0, {
                    "id": mid, "date": state["date"], "read": False, "status": "informativa",
                    "reply_note": None, "sender_type": "executivo", "sender_name": "Diretoria Comercial",
                    "sender_role": "Comercial & Marketing", "tone": "elogio",
                    "subject": "Nova proposta de patrocínio recebida", "body": txt, "choices": [],
                })
                state["messages"] = state["messages"][:40]
                stop = True
            elif em.startswith("__OFFER_FAIL__:"):
                parts = em.split(":", 2)
                lbl = parts[1] if len(parts) > 1 else "Propriedade"
                txt = parts[2] if len(parts) > 2 else em
                log_msgs.append(txt)
                add_news(state, "Comercial", txt)
                mid = state.get("next_msg_id", 1); state["next_msg_id"] = mid + 1
                state.setdefault("messages", []).insert(0, {
                    "id": mid, "date": state["date"], "read": False, "status": "informativa",
                    "reply_note": None, "sender_type": "executivo", "sender_name": "Diretoria Comercial",
                    "sender_role": "Comercial & Marketing", "tone": "alerta",
                    "subject": f"Prospecção sem avanços ({lbl})", "body": txt, "choices": [],
                })
                state["messages"] = state["messages"][:40]
            else:
                log_msgs.append(em)
                add_news(state, "Comercial", em)
        for tm in football.tick_transfer_offers_daily(state):
            log_msgs.append(tm)
            add_news(state, "Mercado", tm)
        for arr_m in coaches.tick_coach_arrival_daily(state, days=1):
            log_msgs.append(arr_m)
            add_news(state, "Treinador", arr_m)
            stop = True
        refereeing.tick_cbf_politics(state, days=1)
        torc_d = torcida.ensure_torcida_v82(state)
        if torc_d.get("demand_cooldown_days", 0) > 0:
            torc_d["demand_cooldown_days"] = max(0, int(torc_d["demand_cooldown_days"]) - 1)
        cab_ticks = cabinet_events.tick_cabinet_daily(state)
        if cab_ticks:
            log_msgs.extend(cab_ticks)
            stop = True
        for cm_ in coaches.tick_coach_promises_and_resignation(state, days=1, after_match=False):
            log_msgs.append(cm_)
            add_news(state, "Treinador", cm_)
            stop = True

        # 1. Processa todos os jogos agendados para hoje (SPFC + Séries A/B/C/D + Paulistão + CDB + Continentais)
        sp_reps = football.process_day_competitions(state)
        for rep in sp_reps:
            last_sp_report = rep
            ht, at = rep["home_team"], rep["away_team"]
            hg, ag = rep["home_goals"], rep["away_goals"]
            placar = f"{ht} {hg} × {ag} {at}"
            pen_ha = rep.get("penalties_ha")
            if pen_ha:
                placar += f" ({pen_ha[0]}-{pen_ha[1]} pên.)"
            ref_info = rep.get("referee") or {}
            msg = f"{rep['comp_name']}: {placar} [{rep['formation']} • {rep['style']}]"
            if ref_info.get("name"):
                msg += f" | Árb.: {ref_info['name']} ({ref_info.get('rating', 7.0)})"
                if ref_info.get("error_against_spfc"):
                    msg += " [POLÊMICA!]"
            if rep["home"]:
                msg += f" | MorumBIS: {rep['attendance']:,} pagantes (+R$ {rep['ticket_rev']:.1f} mi)".replace(",", ".")
            if rep["prize_msg"]:
                msg += f" | {rep['prize_msg']}"
            log_msgs.append(msg)
            add_news(state, "Futebol", msg)
            stop = True

        # 2. Tramitação diária de reforma estatutária (APENAS em etapas passivas!)
        pr = state["politics"].get("pending_reform")
        if pr and not pr.get("awaiting_action"):
            pr["days_left"] = int(pr.get("days_left", 1)) - 1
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

            # Relatório Mensal Visual do DM enviado à Caixa de Entrada!
            dm_rep = football.generate_monthly_dm_report(state, en["month"])
            dm_txt = f"REFFIS Plus publicou o Relatório Mensal do DM ({en['month']}): {dm_rep['actual_injuries']} lesão(ões) • carga {dm_rep['workload_label']}."
            log_msgs.append(dm_txt)
            add_news(state, "DM", dm_txt)

            # Infraestrutura (progresso de obras e conservação mensal)
            for inote in infrastructure.update_infrastructure_monthly(state):
                log_msgs.append(inote)
                add_news(state, "Infraestrutura", inote)

            # Mercado dinâmico de técnicos (demissões e contratações nos demais clubes)
            for cnote in coaches.update_coach_market_monthly(state):
                log_msgs.append(cnote)
                add_news(state, "Mercado", cnote)
            coaches.maybe_trigger_spontaneous_application(state)

            # P1: Alerta de elenco curto (< 22 atletas)
            sq_cnt = len(state["football"].get("squad", []))
            if sq_cnt < 22:
                al_sq = f"Elenco curto ({sq_cnt} atletas): avalie promover jovens de Cotia ou buscar reforços no Mercado."
                log_msgs.append(al_sq)
                add_news(state, "Alerta", al_sq)
                coaches._push_inbox_alert(
                    state,
                    f"Alerta de Elenco Curto ({sq_cnt} atletas disponíveis)",
                    (
                        f"O plantel profissional conta com apenas {sq_cnt} jogadores (abaixo do mínimo recomendado de 22). "
                        f"Em caso de lesões ou suspensões em sequência, o time pode sofrer queda física.\n\n"
                        f"Recomendação: promova destaques da Base de Cotia ou contrate oportunidades no Mercado/Scout."
                    ),
                    "Gerência de Futebol",
                    "Alerta de Elenco",
                )

            # v8.0 — Sinergia/Aderência (evolução lenta 3–4 anos), pilares do técnico e ciclo de contratos
            scout_system.advance_scout_synergy_monthly(state)
            coaches.refresh_coach_trusted_players(state)
            for cn_ in football.check_contract_milestones_monthly(state) or []:
                log_msgs.append(cn_)
                add_news(state, "Contratos", cn_)
            for pn_ in football.process_ai_pre_contracts_monthly(state) or []:
                log_msgs.append(pn_)
                add_news(state, "Contratos", pn_)

            # Scout multidisciplinar atualiza relatório + Oportunidades de Mercado!
            football.refresh_monthly_scout_report(state)
            cap = football.scout_capacity(state)
            opps_n = len(state["football"]["scout"].get("opportunities", []))
            s_msg = f"Departamento de Scout (K_scout {cap}/100) atualizou alvos do treinador e {opps_n} Oportunidades de Mercado."
            log_msgs.append(s_msg)
            add_news(state, "Scout", s_msg)

            # Base de Cotia (cauda longa + ciclo de prontidão/assédio/promoção)
            cotia_notes = football.update_cotia_monthly(state)
            for cn in cotia_notes:
                log_msgs.append(cn)
                add_news(state, "Cotia", cn)

            # Atualiza todos os clubes adversários (Séries A/B/C/D + continentais)
            football.update_opponents_monthly(state)

            # Propostas comerciais mensais via Rating Comercial + reset do limite de prospecção
            commercial.reset_monthly_prospections(state)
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

        if new_d.month % 2 == 0 and new_d.day == 20:
            state["politics"]["last_reuniao_cd"] = state["date"]
            add_news(state, "Conselho", "Reunião ordinária bimestral do Conselho Deliberativo realizada (Art. 62 'c').")

        # 4. Virada de ano/temporada
        if new_d.year != old_d.year:
            ynotes = _process_year_end(state, old_d.year, new_d.year)
            log_msgs.extend(ynotes)
            stop = True

        # 5. Proposta eventual por jogador (sobe bastante se houver atletas listados p/ venda ou empréstimo!)
        has_listed = any(p.get("transfer_listed") or p.get("loan_listed") for p in state["football"]["squad"])
        offer_chance = 0.048 if has_listed else 0.016
        if not state.get("game_over") and random.random() < offer_chance:
            off = football.generate_incoming_offer(state)
            if off:
                if off.get("offer_type") == "loan":
                    om = f"Proposta de empréstimo: {off['buyer']} oferece taxa R$ {off['amount']:.1f} mi ({off.get('salary_cov_pct', 90)}% do salário) por {off['player_name']}."
                else:
                    om = f"Proposta de compra: {off['buyer']} oferece R$ {off['amount']:.1f} mi por {off['player_name']}."
                log_msgs.append(om)
                add_news(state, "Mercado", om)

        # 6. Comunicação procedural (Executivos ativos, CA, Conselheiros, Técnico, Jogadores)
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

        # 7b. Eventos de Gabinete (Cadência Orgânica v7: calmaria × ondas de alta pressão)
        if not state.get("game_over") and not state.get("active_event"):
            cab_new = cabinet_events.maybe_trigger_cabinet_event(state)
            if cab_new:
                log_msgs.append(f"Evento de Gabinete [{cab_new['category']}]: {cab_new['title']}")
                add_news(state, "Gabinete", f"Novo dilema na mesa presidencial [{cab_new['category']}]: {cab_new['title']} ({cab_new['senderRole']}).")
                stop = True

        if stop or state.get("game_over"):
            break

    # Garante árbitro escalado para a próxima partida
    nxt = football.get_next_fixture(state)
    if nxt:
        refereeing.get_or_assign_next_referee(state, nxt)

    if not log_msgs:
        log_msgs.append(f"Avançado até {state['date'][8:]}/{state['date'][5:7]}/{state['date'][:4]} ({days_advanced} dias).")

    save_game(state)
    return {"ok": True, "days_advanced": days_advanced, "messages": log_msgs, "live_match": last_sp_report}


def _advance_pending_reform(state: dict) -> list[str]:
    """Transita etapas passivas da Reforma Estatutária; ao chegar o dia da votação, abre sessão acionável!"""
    pr = state["politics"]["pending_reform"]
    ref = statute.get_reform(pr["id"])
    if not ref:
        state["politics"]["pending_reform"] = None
        return []
    notes = []
    if pr["stage"] == "comissao":
        pr["stage"] = "cd_wait"
        pr["days_left"] = 10
        pr["awaiting_action"] = False
        msg = f"Comissão Legislativa emitiu parecer favorável a '{ref['title']}' (Art. 145 §3º). Plenário do CD convocado em 10 dias."
        notes.append(msg)
        add_news(state, "Estatuto", msg)
    elif pr["stage"] in ("cd_wait", "cd"):
        pr["stage"] = "cd_session"
        pr["days_left"] = 0
        pr["awaiting_action"] = True
        msg = f"SESSÃO CONVOCADA NO CD (260): '{ref['title']}' pronta para votação nominal em Estatuto & Reformas!"
        notes.append(msg)
        add_news(state, "Estatuto", msg)
    elif pr["stage"] in ("age_wait", "age"):
        pr["stage"] = "age_session"
        pr["days_left"] = 0
        pr["awaiting_action"] = True
        msg = f"ASSEMBLEIA GERAL (AGE) ABERTA: realize a votação final de '{ref['title']}' em Estatuto & Reformas!"
        notes.append(msg)
        add_news(state, "Estatuto", msg)
    return notes


def _process_year_end(state: dict, old_year: int, new_year: int) -> list[str]:
    notes = []
    fin = state["finance"]
    fb = state["football"]
    st = state["statute"]

    # v8.0 — 1) Contratos vencidos em 31/12 saem do elenco (baixa contábil) ANTES do snapshot
    for cn_ in football.process_expired_contracts_year_end(state, old_year) or []:
        notes.append(cn_)

    dre_sum = finance.compute_dre_summary(state)
    rec = round(dre_sum["rec_total"], 1)
    net = round(dre_sum["resultado_contabil"], 1)
    exp = round(rec - net, 1)
    cf_net = round(dre_sum["cf_net"], 1)
    debt_end = finance.total_debt(fin)

    # v8.0 — 2) Snapshot imutável do exercício (Balanço, DRE, Fluxo de Caixa, ILC, Dívida, Folha, RC)
    _aud = (
        "Sem ressalvas"
        if state["metrics"]["governanca"] >= 60 and fin["salary_delay_months"] == 0 and fin.get("cnd_valid", True)
        else "Com ressalvas"
    )
    finance.record_annual_financial_snapshot(state, old_year, {
        "auditoria": _aud,
        "cf_parecer": "Favorável" if net >= -20 and fin.get("cnd_valid", True) else "Com ressalvas",
        "ca_parecer": "Favorável" if net >= -40 else "Com recomendações",
    })

    # 1. Arquiva a temporada completa (todas as competições, Séries A/B/C/D, ambas Continentais + finanças)
    snap = football.archive_current_season(state, net, debt_end)
    fb["season_goal_replays"] = []
    if fb.get("match_reports"):
        fb["match_reports"] = fb["match_reports"][:25]

    sp = fin["macro"]["spread_risco_anual"]
    if net < -15.0:
        fin["macro"]["spread_risco_anual"] = round(min(8.5, sp + 0.35), 2)
    elif net > 10.0:
        fin["macro"]["spread_risco_anual"] = round(max(4.0, sp - 0.30), 2)

    # 2. Encerra contratos vencidos e aplica reajuste IPCA
    exp_notes = commercial.expire_contracts_year_end(state, old_year)
    for en in exp_notes:
        notes.append(en)
        add_news(state, "Comercial", en)
    ipca_note = commercial.apply_annual_ipca_adjustment(state)
    if ipca_note:
        notes.append(ipca_note)
        add_news(state, "Comercial", ipca_note)

    # 3. Prestação de contas para março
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

    # 4. Aplica orçamento aprovado ou prorroga pelo IPCA (Art. 135)
    if fin.get("next_budget"):
        fin["budget"] = fin.pop("next_budget")
        nt = fin.pop("next_budget_targets", None)
        if nt:
            bt = fin["budget_targets"]
            ch, det = nt["chosen"], nt["details"]
            bt["paulistao_target"] = ch["paulistao"]
            bt["brasileirao_target"] = ch["brasileirao"]
            bt["brasileirao_max_pos"] = int(det["brasileirao"].get("max_pos", 6))
            bt["copa_brasil_target"] = ch["copa_brasil"]
            bt["copa_brasil_min_stage"] = int(det["copa_brasil"].get("min_stage_idx", 2))
            bt["continental_target"] = ch["continental"]
            bt["continental_min_stage"] = max(0, int(det["continental"].get("min_ko_idx", 1)) + 1)
            bt["expected_bicho_mi"] = nt["expected_bicho_mi"]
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
    # v8.0 — inflação anual de custos (IPCA/dissídio) e reset de métricas sazonais de rendimento
    notes.append(finance.apply_annual_cost_inflation(state))
    for pl_ in fb["squad"]:
        pl_["rating_sum_season"] = 0.0
        pl_["rated_apps_season"] = 0

    # 5. Pirâmide Nacional Real: acessos e rebaixamentos A <-> B <-> C <-> D + rotação regional!
    pos = snap["brasileirao"]["spfc_pos"]
    titles_year = sum(1 for t in fb["titles"] if str(old_year) in t)
    continental = "Libertadores" if (pos <= 6 or any("Copa do Brasil" in t or "Sul-Americana" in t or "Libertadores" in t for t in fb["titles"] if str(old_year) in t)) else "Sul-Americana"
    rel_note = commercial.update_relevancia_year_end(state, pos, continental, titles_year)
    notes.append(rel_note)
    add_news(state, "Comercial", rel_note)

    pyr_res = competitions_pyramid.resolve_year_end_pyramid_transitions(state, football.sort_table)
    if pyr_res.get("serie_b_promoted"):
        p_txt = f"Pirâmide Nacional {old_year}: Subiram à Série A: {', '.join(pyr_res['serie_b_promoted'][:4])} | À Série B: {', '.join(pyr_res['serie_c_promoted'][:4])}."
        notes.append(p_txt)
        add_news(state, "Competições", p_txt)

    state["season"] = new_year
    fb["competitions"] = football.create_season_competitions(
        new_year,
        continental=continental,
        serie_a_clubs=fb["serie_a_pool"],
        serie_b_clubs=fb["serie_b_pool"],
        serie_c_clubs=fb["serie_c_pool"],
        serie_d_clubs=fb["serie_d_pool"],
    )
    football.reset_season_match_counters(state)
    fb["position_history"] = []
    fb["yellow_cards"] = 0
    fb["red_cards"] = 0
    fb["home_attendances"] = []

    for c in state["politics"]["councilors"]:
        c["age"] += 1
    for y in fb["cotia_academy"]:
        y["age"] = min(20, y["age"] + 1)
    # Retorno de atletas emprestados ao fim da temporada
    returned_loans = []
    still_loaned = []
    for lp in fb.get("loaned_out", []):
        if int(lp.get("return_season", new_year)) <= new_year:
            lp.pop("loaned_to", None)
            lp.pop("return_season", None)
            lp["morale"] = 74
            fb["squad"].append(lp)
            returned_loans.append(lp["name"])
        else:
            still_loaned.append(lp)
    fb["loaned_out"] = still_loaned
    if returned_loans:
        notes.append(f"Retorno de empréstimo: {', '.join(returned_loans)} reintegrado(s) ao elenco.")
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
    pol["pending_reform"] = {
        "id": reform_id,
        "title": ref["title"],
        "stage": "comissao",
        "days_left": 14,
        "awaiting_action": False,
        "cd_result": None,
    }
    msg = (
        f"Reforma Estatutária '{ref['title']}' protocolada (Art. 145 'c'). "
        "Enviada à Comissão Legislativa (etapa passiva de 14 dias — avance o calendário normalmente)."
    )
    add_news(state, "Estatuto", msg); save_game(state)
    return True, msg


def action_execute_reform_vote(state: dict) -> tuple[bool, list[str], dict | None]:
    """Executa a sessão de votação acionável (Plenário do CD 260 ou AGE) da Reforma Estatutária."""
    pol = state["politics"]
    pr = pol.get("pending_reform")
    if not pr:
        return False, ["Não há reforma estatutária em tramitação."], None
    ref = statute.get_reform(pr["id"])
    if not ref:
        pol["pending_reform"] = None
        save_game(state)
        return False, ["Reforma não encontrada — pendência limpa automaticamente."], None

    stage = pr.get("stage")
    if stage in ("cd_session", "cd"):
        merit = (state["metrics"]["governanca"] - 55) * 0.25
        res = politics.simulate_cd_vote(
            state,
            f"Reforma Estatutária: {ref['title']} ({ref['artigo']})",
            quorum_type=ref["quorum_cd"],
            faction_weights=ref["faction_weights"],
            merit_bonus=merit,
        )
        pr["cd_result"] = res
        notes = [
            f"Plenário do CD (260): '{ref['title']}' — {res['yes']} Sim × {res['no']} Não "
            f"({res['abstain']} Abstenções • Quórum exigido: {res['needed']})."
        ]
        if res["approved"]:
            if ref.get("needs_age", True):
                pr["stage"] = "age_wait"
                pr["days_left"] = 10
                pr["awaiting_action"] = False
                m2 = f"APROVADA no Conselho Deliberativo! Assembleia Geral Extraordinária (AGE) convocada em 10 dias."
                notes.append(m2)
                add_news(state, "Estatuto", f"{notes[0]} {m2}")
            else:
                eff_notes = statute.apply_reform(state, ref["id"])
                pol["pending_reform"] = None
                notes.append(f"REFORMA PROMULGADA! '{ref['title']}' já está em vigor no Estatuto Social.")
                notes.extend(eff_notes)
                add_news(state, "Estatuto", " ".join(notes))
        else:
            pol["pending_reform"] = None
            m2 = f"REJEITADA no Conselho Deliberativo ({res['yes']} de {res['needed']} votos necessários). Reforma arquivada."
            notes.append(m2)
            add_news(state, "Estatuto", f"{notes[0]} {m2}")
        save_game(state)
        return True, notes, res

    if stage in ("age_session", "age"):
        res = politics.simulate_age_vote(
            state,
            f"AGE — Ratificação: {ref['title']} ({ref['artigo']})",
            base_support=float(ref.get("age_base_support", 55)),
        )
        notes = [f"Assembleia Geral (AGE): '{ref['title']}' — {res['yes']} Sim × {res['no']} Não."]
        if res["approved"]:
            eff_notes = statute.apply_reform(state, ref["id"])
            pol["pending_reform"] = None
            notes.append(f"REFORMA RATIFICADA E PROMULGADA! '{ref['title']}' agora vigora no Estatuto.")
            notes.extend(eff_notes)
            add_news(state, "Estatuto", " ".join(notes))
        else:
            pol["pending_reform"] = None
            m2 = "Rejeitada na Assembleia Geral de Associados — reforma arquivada."
            notes.append(m2)
            add_news(state, "Estatuto", f"{notes[0]} {m2}")
        save_game(state)
        return True, notes, res

    # Etapa ainda passiva — libera awaiting_action para impedir qualquer soft-lock
    pr["awaiting_action"] = False
    save_game(state)
    return False, [f"A reforma '{ref['title']}' ainda está na etapa passiva ({stage}, {pr.get('days_left', 0)} dia(s)). Avance o calendário normalmente."], None


def action_withdraw_reform(state: dict) -> tuple[bool, str]:
    pol = state["politics"]
    pr = pol.get("pending_reform")
    if not pr:
        return False, "Não há reforma estatutária em tramitação para retirar."
    title = pr.get("title", pr["id"])
    pol["pending_reform"] = None
    msg = f"Tramitação da reforma '{title}' retirada de pauta pela Presidência."
    add_news(state, "Estatuto", msg); save_game(state)
    return True, msg


def action_release_stale_blocking(state: dict) -> tuple[bool, str]:
    """Trava de segurança anti-soft-lock: libera qualquer pendência sem ação válida disponível."""
    released = []
    pr = state.get("politics", {}).get("pending_reform")
    if pr and pr.get("stage") not in ("cd_session", "age_session") and pr.get("awaiting_action"):
        pr["awaiting_action"] = False
        released.append(f"etapa passiva da reforma '{pr.get('title', pr['id'])}'")
    cab = state.get("cabinet", {}).get("active")
    if cab and not cab.get("options"):
        state["cabinet"]["active"] = None
        released.append("evento de gabinete sem opções")
    ev = state.get("active_event")
    if ev and not ev.get("choices"):
        state["active_event"] = None
        released.append("deliberação sem escolhas")
    save_game(state)
    if released:
        return True, f"Trava anti-soft-lock acionada: pendência liberada ({', '.join(released)})."
    return True, "Nenhuma pendência travada detectada; calendário liberado."


def action_submit_annual_budget(
    state: dict, areas: dict, sales_target: float, sporting_targets: dict | None = None,
) -> tuple[bool, list[str]]:
    ok, notes = finance.submit_annual_budget_draft(state, areas, sales_target, sporting_targets)
    for n in notes:
        add_news(state, "Orçamento", n)
    save_game(state)
    return ok, notes


def action_supplement_budget_cash(state: dict, rubric_key: str, add_amount: float) -> tuple[bool, str]:
    """Suplementação orçamentária lastreada em caixa livre legítimo (Art. 106 §3º)."""
    ok, msg = finance.supplement_budget_from_free_cash(state, rubric_key, add_amount)
    add_news(state, "Orçamento", msg)
    save_game(state)
    return ok, msg


def action_negotiate_renewal(state: dict, player_id: int, offered_salary: int | None, years_add: int) -> tuple[bool, str]:
    ok, msg = football.negotiate_player_renewal(state, player_id, offered_salary, years_add)
    add_news(state, "Contratos", msg)
    save_game(state)
    return ok, msg


def action_set_extra_amort(state: dict, monthly_val: float) -> tuple[bool, str]:
    val = round(max(0.0, min(30.0, float(monthly_val))), 1)
    state["finance"]["extra_debt_amort_monthly"] = val
    msg = f"Amortização extraordinária definida em R$ {val:.1f} mi/mês."
    add_news(state, "Finanças", msg); save_game(state)
    return True, msg


def action_prospect_commercial(state: dict, category: str, spot_id: str) -> tuple[bool, str]:
    item, err = commercial.start_spot_prospection(state, category, spot_id)
    if not item:
        return False, err or "Não foi possível iniciar a prospecção para este espaço agora."
    com = commercial.ensure_commercial_v93(state)
    used = com.get("monthly_prospections_used", 0)
    cap = com.get("monthly_prospections_cap", 3)
    msg = (
        f"Prospecção iniciada para {item['spot_label']}! Retorno previsto em {item['days_left']} dia(s) na Caixa de Entrada "
        f"(prospecções no mês: {used}/{cap})."
    )
    add_news(state, "Comercial", msg); save_game(state)
    return True, msg


def action_import_rival_squads(state: dict, squads_payload: dict) -> tuple[bool, str]:
    """Importa elencos customizados de clubes rivais (JSON {clube: [{name,pos,ovr,age?}]})."""
    if not isinstance(squads_payload, dict) or not squads_payload:
        return False, "JSON inválido: esperado objeto { 'Nome do Clube': [ { name, pos, ovr, age } ] }."
    fb = state.setdefault("football", {})
    custom_map = fb.setdefault("custom_rival_squads", {})
    clubs = fb.setdefault("clubs", {})
    imported_clubs = 0
    imported_players = 0
    valid_pos = {"GOL", "ZAG", "LD", "LE", "VOL", "MEI", "ATA"}
    for club_name, plist in squads_payload.items():
        if not isinstance(plist, list) or not plist or club_name == "São Paulo":
            continue
        cleaned = []
        for row in plist[:28]:
            if not isinstance(row, dict) or not row.get("name"):
                continue
            pos = str(row.get("pos", "MEI")).upper()
            if pos not in valid_pos:
                pos = "MEI"
            ovr = max(45, min(92, int(row.get("ovr", 70))))
            age = max(16, min(42, int(row.get("age", 25))))
            cleaned.append({"name": str(row["name"]).strip()[:40], "pos": pos, "ovr": ovr, "age": age})
        if cleaned:
            custom_map[club_name] = cleaned
            cobj = clubs.get(club_name)
            if cobj:
                cobj["custom_squad"] = cleaned
                cobj["key_players"] = cleaned[:6]
            imported_clubs += 1
            imported_players += len(cleaned)
    if imported_clubs == 0:
        return False, "Nenhum clube válido encontrado no JSON."
    msg = f"Elencos rivais importados: {imported_clubs} clube(s) e {imported_players} atleta(s) atualizados."
    add_news(state, "Dados", msg); save_game(state)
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


def action_buy_player(state: dict, player_id: int) -> tuple[bool, str]:
    """Contrata atleta listado no relatório mensal do Scout (Pedidos do Treinador OU Oportunidades de Mercado)."""
    fb = state["football"]
    fin = state["finance"]
    if fin.get("transfer_ban"):
        return False, (
            "TRANSFER BAN FIFA / CNRD ATIVO! Novas contratações estão bloqueadas até a regularização "
            "da Cesta Operacional/Trabalhista na aba Finanças."
        )

    report = fb["scout"].get("report", [])
    opps = fb["scout"].get("opportunities", [])
    target = next((m for m in report if m["id"] == player_id), None) or next((m for m in opps if m["id"] == player_id), None)
    if not target:
        return False, "Este atleta não está no relatório atual do Departamento de Scout."

    fee = round(float(target["fee"]), 2)
    if target.get("luvas_est") is not None:
        luvas = round(float(target["luvas_est"]), 2)
    else:
        luvas = round(max(1.5, (target["salary"] * 3.0) / 1000.0), 2) if fee == 0.0 else round(fee * 0.08, 2)
    # Intermediação (7%–9% sobre a taxa + 3 anos de salários) — v8.0
    comm = round((fee * random.uniform(0.07, 0.09)) + ((target["salary"] * 36.0) / 1000.0) * 0.05, 2)

    # v8.0 — atletas disputados por outros clubes podem recusar o SPFC se a confiança/pagamentos estiverem ruins
    competing = target.get("competing_clubs") or []
    if competing and (fin["salary_delay_months"] > 0 or state["commercial"].get("confianca_geral", 60) < 44):
        if random.random() < random.uniform(0.35, 0.55):
            rival = random.choice(competing)
            fb["scout"]["report"] = [m for m in report if m["id"] != player_id]
            fb["scout"]["opportunities"] = [m for m in opps if m["id"] != player_id]
            msg = (
                f"{target['name']} recusou o São Paulo e assinou com {rival}: desconfiança do mercado com a saúde "
                f"financeira do clube (salários atrasados / baixa Confiança Geral)."
            )
            add_news(state, "Mercado", msg); save_game(state)
            return False, msg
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
        # v8.0 — caixa livre legítimo destrava a contratação (mérito técnico positivo)
        has_legit_free_cash = (
            fin["cash"] - total_upfront >= 30.0
            and fin["salary_delay_months"] == 0
            and fin.get("cnd_valid", True)
            and finance.compute_ilc(fin)["ilc"] >= 0.70
        )
        res = politics.simulate_ca_vote(
            state, f"Remanejamento Orçamentário para contratar {target['name']} (R$ {fee + luvas:.1f} mi, Art. 106 §3º)",
            tech_merit=(15.0 if has_legit_free_cash else -8.0),
        )
        if not res["approved"]:
            return False, (
                f"Compra excede o teto de Contratações (R$ {plan:.0f} mi) e o CA NEGOU o remanejamento "
                f"({res['yes']} x {res['no']}, Art. 106 §3º)."
            )
        if has_legit_free_cash:
            extra = round(spent + fee + luvas - plan, 1)
            fin["budget"]["Contratações"] = round(plan + max(0.0, extra), 1)
            if isinstance(fin.get("approved_budget"), dict):
                fin["approved_budget"]["Contratações"] = fin["budget"]["Contratações"]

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
    fb["scout"]["opportunities"] = [m for m in opps if m["id"] != player_id]
    new_p = {
        "id": target["id"], "name": target["name"], "pos": target["pos"], "age": target["age"],
        "ovr": target["ovr"], "pot": target["pot"], "salary": target["salary"],
        "contract_end": state["season"] + 3, "value": target["value"],
        "acquisition_cost": acq_cost,
        "book_value": acq_cost,
        "monthly_amort": round(acq_cost / 36.0, 3),
        "fitness": 92, "morale": 82, "injured": 0, "goals": 0, "assists": 0, "apps": 0, "cotia": False,
        "transfer_listed": False, "loan_listed": False, "separated": False, "unhappy_reason": None,
        "signed_date": state["date"], "apps_since_signed": 0,
        "rating_sum_season": 0.0, "rated_apps_season": 0,
        "pre_contract_club": None, "pre_contract_date": None,
    }
    fb["squad"].append(new_p)
    psychometrics.ensure_psychometrics_v9(state)
    fb.setdefault("last_signed_players", []).insert(0, {
        "id": new_p["id"], "name": new_p["name"], "pos": new_p["pos"],
        "ovr": new_p["ovr"], "date": state["date"], "press_done": False,
    })
    fb["last_signed_players"] = fb["last_signed_players"][:5]
    repl_msg = coaches.fulfill_replacement_on_signing(state, new_p)
    if repl_msg:
        add_news(state, "Treinador", repl_msg)
    state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + (4 if target["ovr"] >= 75 else 2))
    st_extra = ""
    if target["ovr"] >= 75:
        fin["socio_torcedor"]["membros"] = min(160000, fin["socio_torcedor"]["membros"] + 2500)
        st_extra = " Contratação de impacto impulsionou +2.500 Sócios Torcedores!"
    tag = " [Oportunidade de Mercado]" if target.get("kind") == "oportunidade" else ""
    msg = (
        f"Reforço contratado{tag}: {new_p['name']} ({new_p['pos']}, OVR {new_p['ovr']}/POT {new_p['pot']}) — "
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
    if off.get("offer_type") == "loan":
        if not pl:
            return False, "Atleta não encontrado no elenco."
        fee = round(float(off.get("upfront", off.get("amount", 0.5))), 2)
        fin["cash"] = round(fin["cash"] + fee, 2)
        fin["cf_ytd"]["entradas_vendas_vista"] = round(fin["cf_ytd"]["entradas_vendas_vista"] + fee, 2)
        fin["dre_ytd"]["venda_atletas_bruta"] = round(fin["dre_ytd"]["venda_atletas_bruta"] + fee, 2)
        fin["dre_ytd"]["venda_atletas_lucro"] = round(fin["dre_ytd"]["venda_atletas_lucro"] + fee, 2)
        fin["ytd_rev"]["Venda de atletas"] = round(fin["ytd_rev"].get("Venda de atletas", 0.0) + fee, 2)
        pl_copy = deepcopy(pl)
        pl_copy["loan_listed"] = False
        pl_copy["transfer_listed"] = False
        pl_copy["separated"] = False
        pl_copy["loaned_to"] = off["buyer"]
        pl_copy["return_season"] = state["season"] + 1
        pl_copy["salary_cov_pct"] = int(off.get("salary_cov_pct", 90))
        for tn_ in coaches.register_trusted_player_departure(state, pl, "emprestimo") or []:
            add_news(state, "Treinador", tn_)
        fb.setdefault("loaned_out", []).append(pl_copy)
        fb["squad"] = [p for p in fb["squad"] if p["id"] != off["player_id"]]
        msg = (
            f"Empréstimo fechado: {off['player_name']} cedido ao {off['buyer']} até o fim da temporada "
            f"(taxa à vista R$ {fee:.1f} mi • {off.get('salary_cov_pct', 90)}% do salário aliviado da folha)."
        )
        add_news(state, "Mercado", msg); save_game(state)
        return True, msg

    book_val = round(float(pl.get("book_value", 0.0)), 2) if pl else 0.0
    is_cotia = bool(pl.get("cotia", False)) if pl else False
    if pl:
        for tn_ in coaches.register_trusted_player_departure(state, pl, "venda") or []:
            add_news(state, "Treinador", tn_)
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


# ---------------------------------------------------------------- Ações v7: Arbitragem, Elenco, DM, Técnicos, Scout, Infraestrutura e Cotia
def action_complain_referee(state: dict, match_ref_id: str, request_veto: bool = False) -> tuple[bool, str]:
    ok, msg = refereeing.file_cbf_complaint(state, match_ref_id, request_veto=request_veto)
    if ok:
        add_news(state, "Arbitragem", msg)
        save_game(state)
    return ok, msg


def action_toggle_player_flag(state: dict, player_id: int, flag: str) -> tuple[bool, str]:
    ok, msg = football.toggle_player_flag(state, player_id, flag)
    if ok:
        add_news(state, "Elenco", msg)
        save_game(state)
    return ok, msg


def action_terminate_unilateral(state: dict, player_id: int) -> tuple[bool, str]:
    ok, msg = football.terminate_player_unilateral(state, player_id)
    if ok:
        add_news(state, "Elenco", msg)
        save_game(state)
    return ok, msg


def action_start_friendly_termination(state: dict, player_id: int) -> tuple[bool, str]:
    ok, msg = football.start_friendly_termination(state, player_id)
    if ok:
        save_game(state)
    return ok, msg


def action_confirm_friendly_termination(state: dict, confirm: bool) -> tuple[bool, str]:
    ok, msg = football.confirm_friendly_termination(state, confirm)
    if ok and confirm:
        add_news(state, "Elenco", msg)
    save_game(state)
    return ok, msg


def action_hire_medical_chief(state: dict, chief_name: str) -> tuple[bool, str]:
    ok, msg = football.hire_medical_chief(state, chief_name)
    if ok:
        add_news(state, "DM", msg)
        save_game(state)
    return ok, msg


def action_start_coach_negotiation(state: dict, coach_name: str) -> tuple[bool, str]:
    ok, msg = coaches.start_coach_negotiation(state, coach_name)
    if ok:
        save_game(state)
    else:
        add_news(state, "Mercado", msg)
        save_game(state)
    return ok, msg


def action_counter_coach_negotiation(state: dict, salary_offer: float, years_offer: int, accept_promises: bool) -> tuple[bool, str]:
    ok, msg = coaches.counter_coach_negotiation(state, salary_offer, years_offer, accept_promises)
    save_game(state)
    return ok, msg


def action_finalize_coach_negotiation(state: dict) -> tuple[bool, str]:
    ok, msg = coaches.finalize_coach_negotiation(state)
    if ok:
        football.refresh_monthly_scout_report(state)
        add_news(state, "Futebol", msg)
        save_game(state)
    return ok, msg


def action_cancel_coach_negotiation(state: dict) -> tuple[bool, str]:
    ok, msg = coaches.cancel_coach_negotiation(state)
    save_game(state)
    return ok, msg


def action_hire_scout_member(state: dict, member_id: str) -> tuple[bool, str]:
    ok, msg = scout_system.hire_scout_member(state, member_id)
    if ok:
        football.refresh_monthly_scout_report(state)
        add_news(state, "Scout", msg)
        save_game(state)
    return ok, msg


def action_fire_scout_member(state: dict, member_id: str) -> tuple[bool, str]:
    ok, msg = scout_system.fire_scout_member(state, member_id)
    if ok:
        football.refresh_monthly_scout_report(state)
        add_news(state, "Scout", msg)
        save_game(state)
    return ok, msg


def action_update_club_plan(
    state: dict, game_model: str, acquisition_philosophy: str, evaluation_criteria: str,
    observation_budget_monthly: float = 0.35,
) -> tuple[bool, str]:
    ok, msg = scout_system.update_club_plan(
        state, game_model, acquisition_philosophy, evaluation_criteria, observation_budget_monthly,
    )
    if ok:
        football.refresh_monthly_scout_report(state)
        add_news(state, "Scout", msg)
        save_game(state)
    return ok, msg


def action_start_infra_project(
    state: dict, project_id: str, use_free_cash: bool = False,
) -> tuple[bool, list[str], dict | None]:
    prev_vote_id = state.get("politics", {}).get("last_cd_vote_id")
    ok, msgs = infrastructure.start_infrastructure_project(state, project_id, use_free_cash)
    for m in msgs:
        add_news(state, "Infraestrutura", m)
    save_game(state)
    new_vote_id = state.get("politics", {}).get("last_cd_vote_id")
    vote_res = state["politics"].get("last_cd_vote") if (new_vote_id and new_vote_id != prev_vote_id) else None
    return ok, msgs, vote_res


def action_maintain_infra(state: dict, asset_id: str) -> tuple[bool, str]:
    ok, msg = infrastructure.perform_preventive_maintenance(state, asset_id)
    if ok:
        add_news(state, "Infraestrutura", msg)
        save_game(state)
    return ok, msg


def action_set_youth_directive(state: dict, mode: str) -> tuple[bool, str]:
    ok, msg = football.set_youth_directive(state, mode)
    if ok:
        add_news(state, "Cotia", msg)
        save_game(state)
    return ok, msg


def action_renew_cotia_contract(state: dict, youth_id: int) -> tuple[bool, str]:
    ok, msg = football.renew_cotia_contract(state, youth_id)
    if ok:
        add_news(state, "Cotia", msg)
        save_game(state)
    return ok, msg


# ---------------- Ações v8.1: Inbox, Preferências e 7 Slots da Home ----------------
VALID_HOME_WIDGETS = {
    "agenda", "next_match", "dm_brief", "brasileirao", "financas",
    "stats", "comp_parl", "dm_full", "social", "elenco_contratos",
    "conselho", "torcida",
}


def action_mark_message_read(state: dict, msg_id: int) -> tuple[bool, str]:
    ok = messages.mark_message_read(state, msg_id)
    if ok:
        save_game(state)
    return ok, ""


def action_mark_all_messages_read(state: dict) -> tuple[bool, str]:
    cnt = messages.mark_all_messages_read(state)
    save_game(state)
    return True, f"{cnt} mensagem(ns) marcada(s) como lida(s)." if cnt else ""


def action_update_inbox_prefs(state: dict, muted_categories: list[str]) -> tuple[bool, str]:
    allowed = {"dm", "executivo", "tecnico", "jogador", "conselheiro", "ca", "politica"}
    clean = [str(c) for c in (muted_categories or []) if str(c) in allowed]
    prefs = state.setdefault("ui_prefs", {})
    prefs["inbox_muted"] = sorted(set(clean))
    save_game(state)
    return True, "Preferências de notificação da Caixa de Entrada salvas."


def action_update_home_slots(state: dict, slots: list[str]) -> tuple[bool, str]:
    if not isinstance(slots, list) or len(slots) != 7:
        return False, "Configuração de slots inválida (esperados 7 slots)."
    clean = [s if s in VALID_HOME_WIDGETS else DEFAULT_HOME_SLOTS[i] for i, s in enumerate(slots)]
    prefs = state.setdefault("ui_prefs", {})
    prefs["home_slots"] = clean
    save_game(state)
    return True, "Layout dos widgets da tela inicial atualizado."


def action_restore_default_home_slots(state: dict) -> tuple[bool, str]:
    prefs = state.setdefault("ui_prefs", {})
    prefs["home_slots"] = list(DEFAULT_HOME_SLOTS)
    save_game(state)
    return True, "Widgets da tela inicial restaurados para o padrão."


# ---------------- Ações v8.2: Torcida, CBF Política, Demissão de Técnico e Coletivas ----------------
def action_dismiss_coach(state: dict) -> tuple[bool, str]:
    ok, msg = coaches.dismiss_current_coach(state)
    if ok:
        add_news(state, "Treinador", msg)
        save_game(state)
    return ok, msg


def action_respond_fan_demand(state: dict, mode: str) -> tuple[bool, str]:
    ok, msg = torcida.respond_fan_leader_demand(state, mode)
    if ok:
        add_news(state, "Torcida", msg)
        save_game(state)
    return ok, msg


def action_set_ticket_policy(state: dict, policy: str) -> tuple[bool, str]:
    ok, msg = torcida.set_ticket_policy(state, policy)
    if ok:
        add_news(state, "Torcida", msg)
        save_game(state)
    return ok, msg


def action_cbf_pressure(state: dict, match_ref_id: str | None = None, request_veto: bool = True) -> tuple[bool, str]:
    ok, msg = refereeing.file_cbf_pressure(state, match_ref_id=match_ref_id, request_veto=request_veto)
    if ok:
        add_news(state, "Arbitragem/CBF", msg)
        save_game(state)
    return ok, msg


def action_cbf_vote_election(state: dict, slate_id: str) -> tuple[bool, str]:
    ok, msg = refereeing.vote_cbf_election(state, slate_id)
    if ok:
        add_news(state, "Política CBF", msg)
        save_game(state)
    return ok, msg


def action_cbf_ally_position(state: dict) -> tuple[bool, str]:
    ok, msg = refereeing.request_cbf_ally_position(state)
    if ok:
        add_news(state, "Política CBF", msg)
        save_game(state)
    return ok, msg


def action_answer_press_conference(state: dict, answers: list[str] | None = None, delegated: bool = False) -> tuple[bool, str]:
    ok, msg = coaches.answer_press_conference(state, answers=answers, delegated=delegated)
    if ok:
        add_news(state, "Imprensa", msg)
        save_game(state)
    return ok, msg


def action_start_signing_press_conference(state: dict, player_id: int) -> tuple[bool, str]:
    fb = state["football"]
    rec = next((x for x in fb.get("last_signed_players", []) if int(x.get("id", 0)) == int(player_id)), None)
    if not rec:
        return False, "Reforço recente não encontrado para coletiva."
    if rec.get("press_done"):
        return False, f"A coletiva de apresentação de {rec['name']} já foi realizada."
    rec["press_done"] = True
    state["press_conference"] = coaches.create_press_conference(state, "player_signing", rec)
    save_game(state)
    return True, f"Coletiva de apresentação de {rec['name']} iniciada."


# ---------------- Ações v9.1: Preferências da Visão de Camarote ----------------
def action_update_matchday_prefs(
    state: dict,
    matchday_mode: str | None = None,
    auto_goal_replay: bool | None = None,
    matchday_speed: str | None = None,
    replay_mode: str | None = None,
) -> tuple[bool, str]:
    prefs = state.setdefault("ui_prefs", {})
    if matchday_mode in ("live", "fast"):
        prefs["matchday_mode"] = matchday_mode
    if replay_mode in ("all", "big", "off"):
        prefs["replay_mode"] = replay_mode
        prefs["auto_goal_replay"] = replay_mode != "off"
    elif auto_goal_replay is not None:
        prefs["auto_goal_replay"] = bool(auto_goal_replay)
        prefs["replay_mode"] = "all" if auto_goal_replay else "off"
    if matchday_speed in ("1x", "4x", "16x", "key", "fast"):
        prefs["matchday_speed"] = matchday_speed
        if matchday_speed == "fast":
            prefs["matchday_mode"] = "fast"
        else:
            prefs["matchday_mode"] = "live"
    save_game(state)
    return True, ""





