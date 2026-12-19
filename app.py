"""Servidor web local (Flask) v9.5 para o simulador Presidente Tricolor — SPFC."""

import logging
import os
import sys

BASE_DIR = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

if sys.stdout is None:
    sys.stdout = open(os.devnull, "w", encoding="utf-8")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w", encoding="utf-8")

from flask import Flask, jsonify, render_template, request
from game import (
    coaches, commercial, competition_formats, competition_prizes, data, engine, events, finance, football,
    infrastructure, politics, psychometrics, refereeing, scout_system, statute, torcida,
)

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "templates"),
    static_folder=os.path.join(BASE_DIR, "static"),
)
app.config["SEND_FILE_MAX_AGE_DEFAULT"] = 0


@app.after_request
def _disable_browser_cache(response):
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response


STATE: dict = engine.load_game() or engine.new_game()


def _normalize_continental_view(comp_obj: dict, is_primary: bool) -> dict:
    raw_groups = comp_obj.get("groups") or {}
    if is_primary:
        if raw_groups:
            g_tables = {gn: football.sort_table(raw_groups[gn]) for gn in sorted(raw_groups.keys())}
        else:
            g_tables = {"Grupo A": football.sort_table(comp_obj.get("group_table", {}))}
        return {
            "name": comp_obj.get("name", "Sul-Americana"),
            "spfc_participating": True,
            "spfc_group_name": comp_obj.get("spfc_group_name", "Grupo A"),
            "spfc_alive": bool(comp_obj.get("spfc_alive", True)),
            "phase": comp_obj.get("phase", "grupos"),
            "group_tables": g_tables,
            "bracket": comp_obj.get("bracket", {}),
            "ko_stages": comp_obj.get("ko_stages", ["Oitavas de Final", "Quartas de Final", "Semifinal", "Final"]),
            "champion": comp_obj.get("champion"),
        }
    g_tables = {
        gname: football.sort_table(raw_groups[gname])
        for gname in sorted(raw_groups.keys())
    }
    return {
        "name": comp_obj.get("name", "Libertadores"),
        "spfc_participating": False,
        "spfc_alive": False,
        "phase": "finalizada" if comp_obj.get("champion") else ("mata_mata" if any(comp_obj.get("bracket", {}).values()) else "grupos"),
        "group_tables": g_tables,
        "bracket": comp_obj.get("bracket", {}),
        "ko_stages": comp_obj.get("ko_stages", ["Oitavas de Final", "Quartas de Final", "Semifinal", "Final"]),
        "champion": comp_obj.get("champion"),
    }


def _build_view_payload(state: dict) -> dict:
    engine.ensure_v8_compat(state)
    fin = state["finance"]
    bsum = finance.budget_summary(state)
    beff = finance.budget_area_effects(state)
    ilc = finance.compute_ilc(fin)
    bal = finance.compute_balance_sheet(state)
    dre_sum = finance.compute_dre_summary(state)
    pb = finance.payroll_breakdown_monthly(state)
    rating = finance.credit_rating(fin["macro"])
    dserv = finance.debt_service_summary(fin)
    com_rating = commercial.evaluate_commercial_rating(state)
    fidc_prev = [
        p for p in (finance.preview_fidc_anticipation(state, r["id"]) for r in fin.get("receivables", []))
        if p is not None
    ]

    fb = state["football"]
    comps = fb["competitions"]
    nxt = football.get_next_fixture(state)
    upcoming = football.get_upcoming_fixtures(state, limit=6)
    model = football.compute_match_model(state, nxt)
    next_ref = refereeing.get_or_assign_next_referee(state, nxt) if nxt else None

    br_table = football.sorted_brasileirao_table(state)
    pau_table = football.sort_table(comps["paulistao"]["table"])
    cont_group = football.sort_table(comps["continental"]["group_table"])
    sb_table = football.sort_table(comps["serie_b"]["table"]) if "serie_b" in comps else []
    sc_table = football.sort_table(comps["serie_c"]["table"]) if "serie_c" in comps else []
    sd_groups = {
        gname: football.sort_table(gtbl)
        for gname, gtbl in (comps.get("serie_d", {}).get("groups") or {}).items()
    }

    # Ambas as competições continentais sempre disponíveis (Libertadores + Sul-Americana)
    c_prim = comps["continental"]
    c_sec = comps.get("continental_secondary")
    if c_prim.get("name") == "Libertadores":
        lib_view = _normalize_continental_view(c_prim, is_primary=True)
        sula_view = _normalize_continental_view(c_sec, is_primary=False) if c_sec else None
    else:
        sula_view = _normalize_continental_view(c_prim, is_primary=True)
        lib_view = _normalize_continental_view(c_sec, is_primary=False) if c_sec else None

    cal_events = football.get_calendar_events_for_season(state)
    com_totals = commercial.commercial_annual_totals(state)
    scout_met = scout_system.compute_scout_metrics(state)
    med_mods = football.compute_medical_modifiers(state)
    infra_eff = infrastructure.compute_infrastructure_effects(state)
    infra_projects_status = [
        {**p, **infrastructure.evaluate_project_eligibility(state, p)}
        for p in infrastructure.INFRA_PROJECTS
    ]

    att_list = fb.get("home_attendances", [])
    avg_att = int(sum(att_list) / len(att_list)) if att_list else 44200
    unread_msgs = sum(1 for m in state.get("messages", []) if m.get("status") == "pendente")
    blocking_tasks = engine.compute_blocking_tasks(state)
    inbox_count = unread_msgs
    if state.get("cabinet", {}).get("active"):
        inbox_count += 1
    if state.get("active_event"):
        inbox_count += 1
    if fin["budget_window"].get("open"):
        inbox_count += 1
    if politics.ca_current_independents(state) < politics.ca_required_independents(state):
        inbox_count += 1
    if not any(e["role"] == "futebol" for e in state["politics"]["executives"]):
        inbox_count += 1
    if fb["incoming_offers"]:
        inbox_count += len(fb["incoming_offers"])
    if state["commercial"]["pending_offers"]:
        inbox_count += len(state["commercial"]["pending_offers"])
    if ilc["crisis"] or fin.get("transfer_ban") or not fin.get("cnd_valid", True):
        inbox_count += 1

    tot_debt = finance.total_debt(fin)
    net_debt = round(tot_debt - float(fin.get("cash", 0.0)), 1)

    # v8.0 — Exercício corrente "ao vivo" (mesma estrutura de KPI dos snapshots imutáveis)
    live_kpis = {
        "cash": round(float(fin["cash"]), 2),
        "gross_debt": tot_debt,
        "net_debt": net_debt,
        "ilc": ilc["ilc"],
        "annual_payroll": round(pb["total"] * 12.0, 1),
        "rc": com_rating["rc"],
        "confianca": com_rating["confianca"],
        "relevancia": com_rating["relevancia"],
        "rec_recorrente": dre_sum["rec_recorrente"],
        "rec_nao_recorrente": dre_sum["rec_nao_recorrente"],
        "rec_total": dre_sum["rec_total"],
        "desp_operacional_caixa": dre_sum["desp_operacional_caixa"],
        "ebitda": dre_sum["ebitda"],
        "nao_caixa": dre_sum["nao_caixa"],
        "resultado_financeiro": dre_sum["resultado_financeiro"],
        "resultado_contabil": dre_sum["resultado_contabil"],
        "cf_in": dre_sum["cf_in"],
        "cf_out": dre_sum["cf_out"],
        "cf_net": dre_sum["cf_net"],
    }
    coach_obj = fb["coach"]
    coach_status = {
        **coaches.coach_satisfaction_status(coach_obj.get("satisfaction", 72)),
        "satisfaction": coach_obj.get("satisfaction", 72),
        "trusted_player_ids": coach_obj.get("trusted_player_ids", []),
        "pending_replacements": coach_obj.get("pending_replacements", []),
        "friction_log": coach_obj.get("friction_log", [])[:12],
        "is_interim": bool(coach_obj.get("is_interim", False)),
    }
    renewal_previews = {}
    for pl_ in fb["squad"]:
        pv_ = football.preview_player_renewal(state, pl_["id"])
        if pv_:
            renewal_previews[str(pl_["id"])] = pv_
    sporting_targets_preview = competition_prizes.evaluate_sporting_targets(
        state, chosen=(fin.get("budget_window", {}).get("sporting_targets") or {}).get("chosen"),
    )

    # Perfis comportamentais v9.0 (sem jargão psicométrico, com Fog of War)
    k_sc = float(scout_met.get("k_scout", 70))
    psy_map = {
        "players": {}, "cotia": {}, "coach": None, "coach_market": {},
        "executives": {}, "exec_candidates": {}, "ca_members": {},
        "scout_staff": {}, "scout_candidates": {}, "scout_targets": {},
        "factions": {}, "councilors": {},
    }
    for p_ in fb.get("squad", []):
        if p_.get("traits"):
            psy_map["players"][str(p_["id"])] = psychometrics.build_personality_card_data(
                p_["traits"], "football", int(p_.get("obs_months", 12)), k_sc, True, f"pl:{p_['id']}"
            )
    for y_ in fb.get("cotia_academy", []):
        if y_.get("traits"):
            psy_map["cotia"][str(y_["id"])] = psychometrics.build_personality_card_data(
                y_["traits"], "football", int(y_.get("obs_months", 14)), k_sc, True, f"yt:{y_['id']}"
            )
    if isinstance(coach_obj, dict) and coach_obj.get("traits"):
        psy_map["coach"] = psychometrics.build_personality_card_data(
            coach_obj["traits"], "football", int(coach_obj.get("obs_months", 8)), k_sc, True, f"co:{coach_obj.get('name','')}"
        )
    for cm_ in fb.get("coach_market", []):
        if cm_.get("traits"):
            psy_map["coach_market"][cm_.get("name", "")] = psychometrics.build_personality_card_data(
                cm_["traits"], "football", int(cm_.get("obs_months", 1)), k_sc, False, f"cm:{cm_.get('name','')}"
            )
    sc_obj = fb.get("scout") or {}
    for t_ in (sc_obj.get("report") or []) + (sc_obj.get("opportunities") or []):
        if t_.get("traits"):
            psy_map["scout_targets"][str(t_.get("id", t_.get("name", "")))] = psychometrics.build_personality_card_data(
                t_["traits"], "football", int(t_.get("obs_months", 1)), k_sc, False, f"st:{t_.get('name','')}"
            )
    for m_ in (sc_obj.get("staff") or []):
        if m_.get("traits"):
            psy_map["scout_staff"][str(m_.get("id", m_.get("name", "")))] = psychometrics.build_personality_card_data(
                m_["traits"], "management", int(m_.get("obs_months", 10)), k_sc, True, f"ss:{m_.get('name','')}"
            )
    for m_ in (sc_obj.get("candidates") or []):
        if m_.get("traits"):
            psy_map["scout_candidates"][str(m_.get("id", m_.get("name", "")))] = psychometrics.build_personality_card_data(
                m_["traits"], "management", int(m_.get("obs_months", 1)), k_sc, False, f"sc:{m_.get('name','')}"
            )
    pol_obj = state.get("politics") or {}
    for ex_ in pol_obj.get("executives", []):
        if ex_.get("traits"):
            psy_map["executives"][ex_.get("name", "")] = psychometrics.build_personality_card_data(
                ex_["traits"], "management", int(ex_.get("obs_months", 10)), k_sc, True, f"ex:{ex_.get('name','')}"
            )
    for ex_ in pol_obj.get("exec_candidates", []):
        if ex_.get("traits"):
            psy_map["exec_candidates"][ex_.get("name", "")] = psychometrics.build_personality_card_data(
                ex_["traits"], "management", int(ex_.get("obs_months", 1)), k_sc, False, f"ec:{ex_.get('name','')}"
            )
    for m_ in pol_obj.get("ca_members", []):
        if m_.get("traits"):
            psy_map["ca_members"][m_.get("name", "")] = psychometrics.build_personality_card_data(
                m_["traits"], "management", int(m_.get("obs_months", 14)), k_sc, True, f"ca:{m_.get('name','')}"
            )
    for fac_ in pol_obj.get("factions", []):
        if fac_.get("traits"):
            psy_map["factions"][fac_.get("id", "")] = psychometrics.build_personality_card_data(
                fac_["traits"], "management", int(fac_.get("obs_months", 14)), k_sc, True, f"fa:{fac_.get('id','')}"
            )
    for col_ in pol_obj.get("councilors", []):
        if col_.get("traits"):
            psy_map["councilors"][str(col_.get("id", ""))] = psychometrics.build_personality_card_data(
                col_["traits"], "management", int(col_.get("obs_months", 4)), k_sc, True, f"cl:{col_.get('id','')}"
            )

    return {
        "state": state,
        "computed": {
            "total_debt": tot_debt,
            "net_debt": net_debt,
            "monthly_interest": finance.monthly_debt_interest(fin),
            "bank_interest_monthly": finance.monthly_bank_interest(fin),
            "debt_service": dserv,
            "monthly_payroll": pb["total"],
            "payroll_breakdown": pb,
            "ilc": ilc,
            "balance_sheet": bal,
            "dre_summary": dre_sum,
            "credit_rating": rating,
            "commercial_rating": com_rating,
            "fidc_previews": fidc_prev,
            "cd_approval": politics.cd_approval_pct(state),
            "cd_total_seats": statute.cd_total_seats(state["statute"]),
            "ca_req_indep": politics.ca_required_independents(state),
            "ca_cur_indep": politics.ca_current_independents(state),
            "budget_summary": bsum,
            "budget_effects": beff,
            "commercial_totals": com_totals,
            "scout_capacity": scout_met["k_scout"],
            "scout_metrics": scout_met,
            "medical_modifiers": med_mods,
            "infra_effects": infra_eff,
            "infra_projects_status": infra_projects_status,
            "next_fixture": nxt,
            "next_referee": next_ref,
            "upcoming_fixtures": upcoming,
            "calendar_events": cal_events,
            "match_model": {k: v for k, v in model.items() if k != "lineup"},
            "brasileirao_table": br_table,
            "serie_b_table": sb_table,
            "serie_c_table": sc_table,
            "serie_d_groups": sd_groups,
            "paulistao_table": pau_table,
            "continental_group_table": cont_group,
            "libertadores_view": lib_view,
            "sul_americana_view": sula_view,
            "brasileirao_pos": football.get_brasileirao_position(state),
            "team_stats": {
                "goals_for": sum(
                    (h.get("home_goals", 0) if h.get("home", True) else h.get("away_goals", 0))
                    for h in fb.get("history", [])
                    if str(h.get("date", ""))[:4] == str(state["season"])
                ),
                "goals_against": sum(
                    (h.get("away_goals", 0) if h.get("home", True) else h.get("home_goals", 0))
                    for h in fb.get("history", [])
                    if str(h.get("date", ""))[:4] == str(state["season"])
                ),
                "matches_played": sum(
                    1 for h in fb.get("history", [])
                    if str(h.get("date", ""))[:4] == str(state["season"])
                ),
                "yellow_cards": fb.get("yellow_cards", 0),
                "red_cards": fb.get("red_cards", 0),
                "avg_attendance": avg_att,
                "injured_count": sum(1 for p in fb["squad"] if p["injured"] > 0),
                "pitch_condition": fb.get("pitch_condition", 88),
            },
            "inbox_count": inbox_count,
            "unread_messages": unread_msgs,
            "unread_visible_messages": sum(
                1 for m in state.get("messages", [])
                if not m.get("read") and m.get("sender_type") not in set((state.get("ui_prefs") or {}).get("inbox_muted", []))
            ),
            "blocking_tasks": blocking_tasks,
            "financial_live_kpis": live_kpis,
            "coach_status": coach_status,
            "renewal_previews": renewal_previews,
            "expiring_contracts": football.get_expiring_contracts_list(state, max_months=12),
            "sporting_targets_preview": sporting_targets_preview,
            "torcida_view": torcida.build_torcida_view_data(state),
            "cbf_politics": refereeing.ensure_refereeing_v82(state).get("cbf_politics", {}),
            "personality_profiles": psy_map,
            "season_goal_replays": fb.get("season_goal_replays", []),
            "top_scorers": [
                {
                    "id": p["id"],
                    "name": p["name"],
                    "pos": p["pos"],
                    "shirt_number": p.get("shirt_number", 0),
                    "goals": int(p.get("goals", 0)),
                    "assists": int(p.get("assists", 0)),
                    "apps": int(p.get("apps", 0)),
                    "ovr": int(p.get("ovr", 70)),
                    "replays": [
                        {
                            "id": g["id"],
                            "minute": g["minute"],
                            "stoppage": g.get("stoppage", 0),
                            "archetype": g["archetype"],
                            "scoreAfter": g["scoreAfter"],
                            "opp": g["awayTeam"] if g["homeTeam"] == "São Paulo" else g["homeTeam"],
                            "comp_name": g.get("comp_name", ""),
                            "date": g.get("date", ""),
                        }
                        for g in fb.get("season_goal_replays", [])
                        if int(g.get("scorerId", -999)) == int(p["id"])
                    ][::-1],
                }
                for p in sorted(
                    fb.get("squad", []),
                    key=lambda x: (-int(x.get("goals", 0)), -int(x.get("assists", 0)), -int(x.get("ovr", 0))),
                )[:15]
            ],
        },
        "catalog": {
            "reforms": statute.REFORMS,
            "styles": football.TACTICS_STYLE,
            "exec_roles": data.EXEC_ROLES,
            "coach_market": fb.get("coach_market", data.COACH_MARKET),
            "medical_chiefs": data.MEDICAL_CHIEFS,
            "budget_specs": data.BUDGET_AREA_SPECS,
            "scout_role_labels": scout_system.ROLE_LABELS,
            "scout_specialty_labels": scout_system.SPECIALTY_LABELS,
            "scout_personality_labels": scout_system.PERSONALITY_LABELS,
            "paulistao_pots": data.PAULISTAO_POTS,
            "game_models": scout_system.GAME_MODELS,
            "acquisition_philosophies": scout_system.ACQUISITION_PHILOSOPHIES,
            "evaluation_criteria": scout_system.EVALUATION_CRITERIA,
            "observation_budget_tiers": scout_system.OBSERVATION_BUDGET_TIERS,
            "sporting_target_options": competition_prizes.SPORTING_TARGET_OPTIONS,
            "competition_formats": competition_formats.COMPETITION_FORMATS,
            "ticket_policies": torcida.TICKET_POLICIES,
            "default_home_slots": engine.DEFAULT_HOME_SLOTS,
            "all_club_names": sorted(["São Paulo"] + list(fb.get("clubs", {}).keys())),
            "all_comp_names": [
                "Brasileirão Série A", "Brasileirão Série B", "Brasileirão Série C", "Brasileirão Série D",
                "Paulistão", "Copa do Brasil", "Libertadores", "Sul-Americana",
            ],
        },
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def api_health():
    return jsonify({
        "ok": True,
        "version": "9.8",
        "desktop": os.environ.get("SPFC_DESKTOP") == "1",
    })


def _wiki_fetch_json(url: str) -> dict:
    import json as _json
    import urllib.request
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "MandatoFC/9.8 (https://github.com/sergiobotelho701-lab/spfc-presidente)",
            "Accept": "application/json",
        },
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        return _json.loads(resp.read().decode("utf-8"))


def _wiki_search_and_image(query: str, lang: str = "pt") -> dict | None:
    import urllib.parse
    q_enc = urllib.parse.quote(query)
    search_url = (
        f"https://{lang}.wikipedia.org/w/api.php"
        f"?action=query&list=search&srsearch={q_enc}&srlimit=3&format=json"
    )
    try:
        sdata = _wiki_fetch_json(search_url)
    except Exception:
        return None
    hits = (sdata.get("query") or {}).get("search") or []
    for hit in hits:
        title = hit.get("title") or ""
        if not title:
            continue
        t_enc = urllib.parse.quote(title)
        info_url = (
            f"https://{lang}.wikipedia.org/w/api.php"
            f"?action=query&titles={t_enc}&prop=pageimages|info"
            f"&piprop=thumbnail|original&pithumbsize=640&inprop=url&redirects=1&format=json"
        )
        try:
            idata = _wiki_fetch_json(info_url)
        except Exception:
            continue
        pages = ((idata.get("query") or {}).get("pages") or {}).values()
        for pg in pages:
            img = (pg.get("thumbnail") or {}).get("source") or (pg.get("original") or {}).get("source")
            if img:
                return {
                    "ok": True,
                    "title": pg.get("title") or title,
                    "image_url": img,
                    "page_url": pg.get("fullurl") or "",
                    "lang": lang,
                }
    return None


@app.route("/api/wiki_lookup", methods=["GET"])
def api_wiki_lookup():
    q = (request.args.get("q") or "").strip()
    if not q:
        return jsonify({"ok": False, "error": "Consulta vazia."}), 400
    res = _wiki_search_and_image(q, "pt") or _wiki_search_and_image(q, "en")
    if not res:
        return jsonify({"ok": False, "error": f"Nenhuma imagem encontrada na Wikipédia para '{q}'."}), 404
    return jsonify(res)


@app.route("/api/state", methods=["GET"])
def api_state():
    return jsonify(_build_view_payload(STATE))


@app.route("/api/export_save", methods=["GET"])
def api_export_save():
    return jsonify({"ok": True, "state": STATE})


@app.route("/api/import_save", methods=["POST"])
def api_import_save():
    global STATE
    body = request.get_json(silent=True) or {}
    raw = body.get("state") if isinstance(body.get("state"), dict) else body
    if (
        not isinstance(raw, dict)
        or "finance" not in raw
        or "football" not in raw
        or "politics" not in raw
    ):
        return jsonify({"ok": False, "messages": ["Arquivo de save inválido ou corrompido."]}), 400
    STATE = engine.ensure_v8_compat(raw)
    engine.save_game(STATE)
    return jsonify({
        "ok": True,
        "messages": [f"Save carregado com sucesso ({STATE.get('president', 'Presidente')} • {STATE.get('date', '')})!"],
        "data": _build_view_payload(STATE),
    })


@app.route("/api/club/<path:club_name>", methods=["GET"])
def api_club_profile(club_name: str):
    prof = football.get_club_profile(STATE, club_name)
    return jsonify({"ok": True, "club": prof})


@app.route("/api/match/<int:match_id>", methods=["GET"])
def api_match_report(match_id: int):
    fb = STATE["football"]
    rep = next((m for m in fb.get("match_reports", []) if int(m.get("match_id", -1)) == match_id), None)
    if not rep and fb.get("last_match") and int(fb["last_match"].get("match_id", -1)) == match_id:
        rep = fb["last_match"]
    if not rep:
        return jsonify({"ok": False, "error": "Relatório de partida não encontrado."}), 404
    return jsonify({"ok": True, "report": rep})


@app.route("/api/new_game", methods=["POST"])
def api_new_game():
    global STATE
    body = request.get_json(silent=True) or {}
    pres = (body.get("president") or data.PRESIDENT_DEFAULT).strip() or data.PRESIDENT_DEFAULT
    vice = (body.get("vice") or data.VICE_DEFAULT).strip() or data.VICE_DEFAULT
    STATE = engine.new_game(pres, vice, body.get("club_game_model") or "pressao_alta")
    engine.save_game(STATE)
    return jsonify({"ok": True, "messages": [f"Novo mandato iniciado com {pres}!"], "data": _build_view_payload(STATE)})


@app.route("/api/advance", methods=["POST"])
def api_advance():
    res = engine.advance_next(STATE)
    return jsonify({**res, "data": _build_view_payload(STATE)})


@app.route("/api/event", methods=["POST"])
def api_event():
    body = request.get_json(silent=True) or {}
    prev_vote_id = STATE.get("politics", {}).get("last_cd_vote_id")
    notes = events.resolve_event(STATE, body.get("choice_id", ""))
    engine.save_game(STATE)
    new_vote_id = STATE.get("politics", {}).get("last_cd_vote_id")
    vote_res = STATE["politics"].get("last_cd_vote") if (new_vote_id and new_vote_id != prev_vote_id) else None
    return jsonify({"ok": True, "messages": notes, "vote_result": vote_res, "data": _build_view_payload(STATE)})


@app.route("/api/action", methods=["POST"])
def api_action():
    body = request.get_json(silent=True) or {}
    kind = body.get("kind")
    ok, msgs, vote_res = False, ["Ação desconhecida."], None

    if kind == "indicate_ca":
        ok, m = engine.action_indicate_independent_ca(STATE, body.get("name", "")); msgs = [m]
    elif kind == "hire_exec":
        ok, m = engine.action_hire_executive(STATE, body.get("name", "")); msgs = [m]
    elif kind == "fire_exec":
        ok, m = engine.action_fire_executive(STATE, body.get("role", "")); msgs = [m]
    elif kind == "assign_social":
        ok, m = engine.action_assign_social_director(STATE, body.get("post", ""), body.get("faction", "")); msgs = [m]
    elif kind == "articulate":
        ok, m = engine.action_political_articulate(STATE, body.get("faction", ""), body.get("mode", "reuniao")); msgs = [m]
    elif kind == "propose_reform":
        ok, m = engine.action_propose_reform(STATE, body.get("reform_id", "")); msgs = [m]
    elif kind == "execute_reform_vote":
        ok, msgs, vote_res = engine.action_execute_reform_vote(STATE)
    elif kind == "withdraw_reform":
        ok, m = engine.action_withdraw_reform(STATE); msgs = [m]
    elif kind == "release_stale_blocking":
        ok, m = engine.action_release_stale_blocking(STATE); msgs = [m]
    elif kind == "submit_annual_budget":
        prev_vid = STATE.get("politics", {}).get("last_cd_vote_id")
        ok, msgs = engine.action_submit_annual_budget(
            STATE, body.get("areas", {}), float(body.get("sales_target", 180.0)), body.get("sporting_targets"),
        )
        if STATE.get("politics", {}).get("last_cd_vote_id") != prev_vid:
            vote_res = STATE["politics"].get("last_cd_vote")
    elif kind == "supplement_budget_cash":
        ok, m = engine.action_supplement_budget_cash(STATE, body.get("rubric_key", ""), float(body.get("add_amount", 0))); msgs = [m]
    elif kind == "negotiate_renewal":
        osal = body.get("offered_salary")
        ok, m = engine.action_negotiate_renewal(
            STATE, int(body.get("player_id", 0)), int(osal) if osal not in (None, "") else None, int(body.get("years_add", 2)),
        ); msgs = [m]
    elif kind == "set_extra_amort":
        ok, m = engine.action_set_extra_amort(STATE, float(body.get("value", 0))); msgs = [m]
    elif kind == "anticipate_fidc":
        ok, m = engine.action_anticipate_fidc(STATE, int(body.get("receivable_id", 0))); msgs = [m]
    elif kind == "adjust_social_fee":
        ok, m = engine.action_adjust_social_fee(STATE, float(body.get("delta", 0))); msgs = [m]
    elif kind == "prospect_commercial":
        ok, m = engine.action_prospect_commercial(STATE, body.get("category", "shirt"), body.get("spot_id", "")); msgs = [m]
    elif kind == "respond_commercial":
        ok, m = engine.action_respond_commercial(STATE, int(body.get("offer_id", 0)), bool(body.get("accept", False))); msgs = [m]
    elif kind == "reply_message":
        ok, m = engine.action_reply_message(STATE, int(body.get("msg_id", 0)), body.get("choice_id", "")); msgs = [m]
    elif kind == "mark_message_read":
        ok, m = engine.action_mark_message_read(STATE, int(body.get("msg_id", 0))); msgs = [m] if m else []
    elif kind == "mark_all_messages_read":
        ok, m = engine.action_mark_all_messages_read(STATE); msgs = [m] if m else []
    elif kind == "update_inbox_prefs":
        ok, m = engine.action_update_inbox_prefs(STATE, body.get("muted_categories", [])); msgs = [m]
    elif kind == "update_home_slots":
        ok, m = engine.action_update_home_slots(STATE, body.get("slots", [])); msgs = [m]
    elif kind == "restore_default_home_slots":
        ok, m = engine.action_restore_default_home_slots(STATE); msgs = [m]
    elif kind == "resolve_cabinet_event":
        ok, msgs = engine.action_resolve_cabinet_event(STATE, body.get("option_id", ""))
    elif kind == "defer_cabinet_event":
        ok, m = engine.action_defer_cabinet_event(STATE); msgs = [m]
    elif kind == "hire_scout_member":
        ok, m = engine.action_hire_scout_member(STATE, body.get("member_id", "")); msgs = [m]
    elif kind == "fire_scout_member":
        ok, m = engine.action_fire_scout_member(STATE, body.get("member_id", "")); msgs = [m]
    elif kind == "update_club_plan":
        ok, m = engine.action_update_club_plan(
            STATE,
            body.get("game_model", "pressao_alta"),
            body.get("acquisition_philosophy", "equilibrio_patrimonial"),
            body.get("evaluation_criteria", "hibrido"),
            float(body.get("observation_budget_monthly", 0.35)),
        ); msgs = [m]
    elif kind == "buy_player":
        ok, m = engine.action_buy_player(STATE, int(body.get("market_id", 0))); msgs = [m]
    elif kind == "respond_offer":
        ok, m = engine.action_respond_offer(STATE, int(body.get("offer_id", 0)), bool(body.get("accept", False))); msgs = [m]
    elif kind == "toggle_player_flag":
        ok, m = engine.action_toggle_player_flag(STATE, int(body.get("player_id", 0)), body.get("flag", "")); msgs = [m]
    elif kind == "terminate_unilateral":
        ok, m = engine.action_terminate_unilateral(STATE, int(body.get("player_id", 0))); msgs = [m]
    elif kind == "start_friendly_termination":
        ok, m = engine.action_start_friendly_termination(STATE, int(body.get("player_id", 0))); msgs = [m]
    elif kind == "confirm_friendly_termination":
        ok, m = engine.action_confirm_friendly_termination(STATE, bool(body.get("confirm", False))); msgs = [m]
    elif kind == "hire_medical_chief":
        ok, m = engine.action_hire_medical_chief(STATE, body.get("name", "")); msgs = [m]
    elif kind == "start_coach_negotiation":
        ok, m = engine.action_start_coach_negotiation(STATE, body.get("name", "")); msgs = [m]
    elif kind == "counter_coach_negotiation":
        ok, m = engine.action_counter_coach_negotiation(
            STATE,
            float(body.get("salary_offer", 1.0)),
            int(body.get("years_offer", 2)),
            bool(body.get("accept_promises", True)),
        ); msgs = [m]
    elif kind == "finalize_coach_negotiation":
        ok, m = engine.action_finalize_coach_negotiation(STATE); msgs = [m]
    elif kind == "cancel_coach_negotiation":
        ok, m = engine.action_cancel_coach_negotiation(STATE); msgs = [m]
    elif kind == "complain_referee":
        ok, m = engine.action_complain_referee(STATE, body.get("match_ref_id", ""), bool(body.get("request_veto", False))); msgs = [m]
    elif kind == "start_infra_project":
        ok, msgs, vote_res = engine.action_start_infra_project(STATE, body.get("project_id", ""), bool(body.get("use_free_cash", False)))
    elif kind == "maintain_infra":
        ok, m = engine.action_maintain_infra(STATE, body.get("asset_id", "")); msgs = [m]
    elif kind == "set_youth_directive":
        ok, m = engine.action_set_youth_directive(STATE, body.get("mode", "autonomia")); msgs = [m]
    elif kind == "renew_cotia_contract":
        ok, m = engine.action_renew_cotia_contract(STATE, int(body.get("youth_id", 0))); msgs = [m]
    elif kind == "finance_op":
        ok, m = engine.action_finance_operation(STATE, body.get("op", "")); msgs = [m]
    elif kind == "dismiss_coach":
        ok, m = engine.action_dismiss_coach(STATE); msgs = [m]
    elif kind == "respond_fan_demand":
        ok, m = engine.action_respond_fan_demand(STATE, body.get("mode", "dialogar")); msgs = [m]
    elif kind == "set_ticket_policy":
        ok, m = engine.action_set_ticket_policy(STATE, body.get("policy", "padrao")); msgs = [m]
    elif kind == "cbf_pressure":
        ok, m = engine.action_cbf_pressure(STATE, body.get("match_ref_id"), bool(body.get("request_veto", True))); msgs = [m]
    elif kind == "cbf_vote_election":
        ok, m = engine.action_cbf_vote_election(STATE, body.get("slate_id", "situacao")); msgs = [m]
    elif kind == "cbf_ally_position":
        ok, m = engine.action_cbf_ally_position(STATE); msgs = [m]
    elif kind == "answer_press_conference":
        ok, m = engine.action_answer_press_conference(STATE, body.get("answers"), bool(body.get("delegated", False))); msgs = [m]
    elif kind == "start_signing_press_conference":
        ok, m = engine.action_start_signing_press_conference(STATE, int(body.get("player_id", 0))); msgs = [m]
    elif kind == "update_matchday_prefs":
        ok, m = engine.action_update_matchday_prefs(
            STATE,
            body.get("matchday_mode"),
            body.get("auto_goal_replay"),
            body.get("matchday_speed"),
        ); msgs = [m] if m else []
    elif kind == "import_rival_squads":
        ok, m = engine.action_import_rival_squads(STATE, body.get("squads", {})); msgs = [m]

    return jsonify({"ok": ok, "messages": msgs, "vote_result": vote_res, "data": _build_view_payload(STATE)})


if __name__ == "__main__":
    port = int(os.environ.get("SPFC_PORT", "5000"))
    is_desktop = os.environ.get("SPFC_DESKTOP") == "1"
    host = "127.0.0.1" if is_desktop else os.environ.get("SPFC_HOST", "0.0.0.0")
    if is_desktop:
        import flask.cli
        flask.cli.show_server_banner = lambda *a, **kw: None
        logging.getLogger("werkzeug").setLevel(logging.ERROR)
    else:
        print(f"=== PRESIDENTE TRICOLOR v9.5 — http://127.0.0.1:{port} ===", flush=True)
    app.run(host=host, port=port, debug=False, use_reloader=False, threaded=True)
