"""Servidor web local (Flask) v5 para o simulador Presidente Tricolor — SPFC."""

from flask import Flask, jsonify, render_template, request
from game import commercial, data, engine, events, finance, football, politics, statute

app = Flask(__name__)

STATE: dict = engine.load_game() or engine.new_game()


def _build_view_payload(state: dict) -> dict:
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

    nxt = football.get_next_fixture(state)
    upcoming = football.get_upcoming_fixtures(state, limit=6)
    model = football.compute_match_model(state, nxt)
    br_table = football.sorted_brasileirao_table(state)
    pau_table = football.sort_table(state["football"]["competitions"]["paulistao"]["table"])
    cont_group = football.sort_table(state["football"]["competitions"]["continental"]["group_table"])
    cal_events = football.get_calendar_events_for_season(state)
    com_totals = commercial.commercial_annual_totals(state)
    scout_cap = football.scout_capacity(state)

    fb = state["football"]
    att_list = fb.get("home_attendances", [])
    avg_att = int(sum(att_list) / len(att_list)) if att_list else 44200
    sp_br = fb["competitions"]["brasileirao"]["table"]["São Paulo"]
    sp_pau = fb["competitions"]["paulistao"]["table"]["São Paulo"]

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
            "scout_capacity": scout_cap,
            "next_fixture": nxt,
            "upcoming_fixtures": upcoming,
            "calendar_events": cal_events,
            "match_model": {k: v for k, v in model.items() if k != "lineup"},
            "brasileirao_table": br_table,
            "paulistao_table": pau_table,
            "continental_group_table": cont_group,
            "brasileirao_pos": football.get_brasileirao_position(state),
            "team_stats": {
                "goals_for": sp_br["gp"] + sp_pau["gp"],
                "goals_against": sp_br["gc"] + sp_pau["gc"],
                "matches_played": sp_br["j"] + sp_pau["j"],
                "yellow_cards": fb.get("yellow_cards", 0),
                "red_cards": fb.get("red_cards", 0),
                "avg_attendance": avg_att,
                "injured_count": sum(1 for p in fb["squad"] if p["injured"] > 0),
                "pitch_condition": fb.get("pitch_condition", 88),
            },
            "inbox_count": inbox_count,
            "unread_messages": unread_msgs,
            "blocking_tasks": blocking_tasks,
        },
        "catalog": {
            "reforms": statute.REFORMS,
            "styles": football.TACTICS_STYLE,
            "mentalities": football.MENTALITIES,
            "exec_roles": data.EXEC_ROLES,
            "coach_market": data.COACH_MARKET,
            "scout_chiefs": data.SCOUT_CHIEFS,
            "budget_specs": data.BUDGET_AREA_SPECS,
        },
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/state", methods=["GET"])
def api_state():
    return jsonify(_build_view_payload(STATE))


@app.route("/api/new_game", methods=["POST"])
def api_new_game():
    global STATE
    body = request.get_json(silent=True) or {}
    pres = (body.get("president") or data.PRESIDENT_DEFAULT).strip() or data.PRESIDENT_DEFAULT
    vice = (body.get("vice") or data.VICE_DEFAULT).strip() or data.VICE_DEFAULT
    STATE = engine.new_game(pres, vice)
    engine.save_game(STATE)
    return jsonify({"ok": True, "messages": [f"Novo mandato iniciado com {pres}!"], "data": _build_view_payload(STATE)})


@app.route("/api/advance", methods=["POST"])
def api_advance():
    res = engine.advance_next(STATE)
    return jsonify({**res, "data": _build_view_payload(STATE)})


@app.route("/api/event", methods=["POST"])
def api_event():
    body = request.get_json(silent=True) or {}
    notes = events.resolve_event(STATE, body.get("choice_id", ""))
    engine.save_game(STATE)
    return jsonify({"ok": True, "messages": notes, "data": _build_view_payload(STATE)})


@app.route("/api/action", methods=["POST"])
def api_action():
    body = request.get_json(silent=True) or {}
    kind = body.get("kind")
    ok, msgs = False, ["Ação desconhecida."]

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
    elif kind == "submit_annual_budget":
        ok, msgs = engine.action_submit_annual_budget(STATE, body.get("areas", {}), float(body.get("sales_target", 180.0)))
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
    elif kind == "resolve_cabinet_event":
        ok, msgs = engine.action_resolve_cabinet_event(STATE, body.get("option_id", ""))
    elif kind == "defer_cabinet_event":
        ok, m = engine.action_defer_cabinet_event(STATE); msgs = [m]
    elif kind == "hire_scout_chief":
        ok, m = engine.action_hire_scout_chief(STATE, body.get("name", "")); msgs = [m]
    elif kind == "buy_player":
        ok, m = engine.action_buy_player(STATE, int(body.get("market_id", 0))); msgs = [m]
    elif kind == "respond_offer":
        ok, m = engine.action_respond_offer(STATE, int(body.get("offer_id", 0)), bool(body.get("accept", False))); msgs = [m]
    elif kind == "renegotiate_salary":
        ok, m = engine.action_renegotiate_salary(STATE, int(body.get("player_id", 0))); msgs = [m]
    elif kind == "hire_coach":
        ok, m = engine.action_hire_coach(STATE, body.get("name", "")); msgs = [m]
    elif kind == "finance_op":
        ok, m = engine.action_finance_operation(STATE, body.get("op", "")); msgs = [m]

    return jsonify({"ok": ok, "messages": msgs, "data": _build_view_payload(STATE)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
