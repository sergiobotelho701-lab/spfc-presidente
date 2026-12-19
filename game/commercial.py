"""Gestão comercial dinâmica v5: Rating Comercial (Confiança Geral × Relevância Nacional),
propriedades 2D da Camisa e do Estádio MorumBIS, patrocínios com IPCA/bônus e shows.

Fórmulas exatas do Anexo v5:
- RC = C^0.60 * R^0.40
- λ_prop = λ_max * (C/100)^1.2 * (0.30 + 0.70 * (R/100))
- V_contrato = V_base * (RC/100)^1.15 * ε,  ε ~ Uniform(0.90, 1.10)
"""

import math
import random
from copy import deepcopy
from . import politics


# base_val = V_base (valor teto de mercado com RC = 100)
SHIRT_SPOTS_INITIAL = [
    {"id": "master", "label": "Peito (Máster)", "side": "front", "base_val": 84.0,
     "sponsor": "Superbet", "annual_value": 54.0, "start_year": 2025, "end_year": 2028},
    {"id": "fornecedor", "label": "Material Esportivo", "side": "front", "base_val": 42.0,
     "sponsor": "New Balance", "annual_value": 26.0, "start_year": 2024, "end_year": 2027},
    {"id": "omoplata", "label": "Omoplata", "side": "front", "base_val": 19.5,
     "sponsor": "Ademicon", "annual_value": 12.0, "start_year": 2025, "end_year": 2027},
    {"id": "mangas", "label": "Mangas", "side": "front", "base_val": 24.0,
     "sponsor": None, "annual_value": 0.0, "start_year": None, "end_year": None},
    {"id": "costas_sup", "label": "Costas Superior", "side": "back", "base_val": 23.0,
     "sponsor": "Blue Saúde", "annual_value": 14.0, "start_year": 2025, "end_year": 2028},
    {"id": "barra", "label": "Barra Traseira", "side": "back", "base_val": 15.5,
     "sponsor": None, "annual_value": 0.0, "start_year": None, "end_year": None},
    {"id": "calcao", "label": "Calção & Meião", "side": "back", "base_val": 10.5,
     "sponsor": "Konami", "annual_value": 6.0, "start_year": 2025, "end_year": 2028},
]

STADIUM_SPOTS_INITIAL = [
    {"id": "naming", "label": "Naming Rights", "zone": "Anel Superior / Marca", "base_val": 42.0,
     "sponsor": "Mondelēz (MorumBIS)", "annual_value": 25.0, "start_year": 2024, "end_year": 2028},
    {"id": "camarotes", "label": "Camarotes Corporativos", "zone": "Setor Leste / Oeste", "base_val": 24.0,
     "sponsor": "Consórcio Camarotes VIP", "annual_value": 14.0, "start_year": 2025, "end_year": 2029},
    {"id": "led", "label": "Placas de LED & Mídia", "zone": "Perímetro do Gramado", "base_val": 22.0,
     "sponsor": "BraX Sports", "annual_value": 13.0, "start_year": 2025, "end_year": 2027},
    {"id": "arena_shows", "label": "Operação de Shows", "zone": "Setor Sul / Palco", "base_val": 24.0,
     "sponsor": "Live Nation", "annual_value": 14.0, "start_year": 2024, "end_year": 2028},
    {"id": "hospitalidade", "label": "Tour, Museu & Lounge", "zone": "Setor Norte / Térreo", "base_val": 15.5,
     "sponsor": None, "annual_value": 0.0, "start_year": None, "end_year": None},
    {"id": "estacionamento", "label": "Estacionamento & Esplanada", "zone": "Praça Roberto Gomes Pedrosa", "base_val": 11.0,
     "sponsor": "Estapar", "annual_value": 6.5, "start_year": 2025, "end_year": 2028},
]

SPONSOR_BRANDS = {
    "master": ["Banco Solaris", "VeloPay", "BetNorte", "Aura Energia", "C6 Fintech", "Krona Motors", "Brava Telecom"],
    "fornecedor": ["New Balance", "Adidas", "Puma", "Nike", "Umbro", "Castore"],
    "omoplata": ["Ademicon", "Porto Seguros", "Nubank Pro", "Inter Empresas", "Cielo", "Localiza"],
    "mangas": ["Mercado Livre", "Magalu Tech", "BYD Brasil", "Kavak", "Zé Delivery", "iFood", "PagBank", "ClearSale"],
    "costas_sup": ["Blue Saúde", "Prevent Senior", "Hapvida", "Amil", "SulAmérica", "Dasa"],
    "barra": ["ABC da Construção", "Tigre", "Gerdau", "Suvinil", "Amanco", "Intelbras", "Positivo"],
    "calcao": ["Konami", "EA Sports", "Rappi", "99 Táxi", "Shell Box", "Petrobras Premmia"],
    "naming": ["Mondelēz (MorumBIS)", "BYD Morumbi", "Itaú Morumbi", "Nubank Morumbi", "Mercado Morumbi", "Emirates Morumbi"],
    "camarotes": ["XP Private Lounge", "BTG Camarotes", "Heineken Club", "Consórcio Morumbi VIP", "Visa Infinite Arena"],
    "led": ["BraX Sports", "LiveMode Media", "Eletromidia Arena", "JCDecaux Esportes"],
    "arena_shows": ["Live Nation", "Time For Fun", "30e Entertainment", "AEG Presents"],
    "hospitalidade": ["SPFC Experience Co.", "Ambev Lounge", "Hard Rock Morumbi", "Outback Arena Club", "Heineken Experience"],
    "estacionamento": ["Estapar", "Indigo Park", "MultiPark Arena", "Zul+ Mobility"],
}

SHOW_TIERS = [
    {"tier": "Turnê Nacional (1 noite)", "acts": ["Festival Sertanejo SP", "Turnê MPB & Rock Brasil", "Encontro do Samba Paulista"],
     "base": 4.2, "spread": 0.10, "fitness_hit": 2},
    {"tier": "Atração Latina (1–2 noites)", "acts": ["Turnê Reggaeton Latam", "Mega Show Pop Latino", "Festival Sul-Americano"],
     "base": 7.2, "spread": 0.10, "fitness_hit": 4},
    {"tier": "Megaturnê Internacional (2 noites)", "acts": ["Banda Britânica Stadium Tour", "Ícone Pop Mundial — 2 Datas", "Lenda do Rock Clássico"],
     "base": 11.4, "spread": 0.10, "fitness_hit": 5},
    {"tier": "Residência Mundial (3 noites)", "acts": ["Mega Turnê Global — 3 Noites Esgotadas", "Festival Internacional MorumBIS"],
     "base": 15.0, "spread": 0.10, "fitness_hit": 7},
]


# ---------------------------------------------------------------- Fórmulas Exatas do Anexo v5 (Rating Comercial)
def _clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


def _sample_poisson(lam: float) -> int:
    if lam <= 0.0:
        return 0
    L = math.exp(-lam)
    k = 0
    p = 1.0
    while p > L:
        k += 1
        p *= random.random()
    return k - 1


def compute_commercial_rating(confianca: float, relevancia: float) -> float:
    """Função multiplicativa Cobb-Douglas exata do Anexo v5:
       RC = C^0.60 * R^0.40  (C, R em [1, 100])
    """
    C = _clamp(float(confianca), 1.0, 100.0)
    R = _clamp(float(relevancia), 1.0, 100.0)
    return round((C ** 0.60) * (R ** 0.40), 2)


def compute_proposal_lambda(confianca: float, relevancia: float, lam_max: float = 6.0) -> float:
    """Volume esperado de propostas por ciclo (λ_prop):
       λ_prop = λ_max * (C/100)^1.2 * (0.30 + 0.70 * (R/100))
    """
    C = _clamp(float(confianca), 1.0, 100.0)
    R = _clamp(float(relevancia), 1.0, 100.0)
    lam = float(lam_max) * ((C / 100.0) ** 1.2) * (0.30 + 0.70 * (R / 100.0))
    return round(lam, 3)


def compute_contract_value(v_base: float, rc: float, eps: float | None = None) -> float:
    """Valor ofertado do contrato:
       V_contrato = V_base * (RC/100)^1.15 * ε,  ε ~ Uniform(0.90, 1.10)
    """
    rc_c = _clamp(float(rc), 1.0, 100.0)
    e = float(eps) if eps is not None else random.uniform(0.90, 1.10)
    val = float(v_base) * ((rc_c / 100.0) ** 1.15) * e
    return round(max(1.5, val), 1)


def create_initial_commercial() -> dict:
    return {
        "shirt_spots": deepcopy(SHIRT_SPOTS_INITIAL),
        "stadium_spots": deepcopy(STADIUM_SPOTS_INITIAL),
        "pending_offers": [],
        "shows_history": [],
        "next_home_alt_stadium": 0,   # nº de próximos jogos em casa deslocados por shows
        "relevancia_nacional": 88.0,   # Pilar R (SPFC: 3ª/4ª maior torcida e alcance nacional)
        "confianca_geral": 48.0,       # Pilar C efetivo (inércia reputacional; RC inicial ≈ 61,2)
        "target_confianca": 48.0,      # C_alvo estrutural para convergência lenta plurianual
        "consecutive_sound_months": 0, # meses seguidos de solvência + governança alta
        "cabinet_trust_mod": 0.0,      # ajuste acumulado via decisões de Eventos de Gabinete
        "last_trust_delta": 0.0,
        "last_cycle_proposals": 0,
        "last_prospect_date": None,
        "next_offer_id": 1,
    }


def apply_trust_shock(state: dict, raw_delta: float) -> float:
    """Aplica choque reputacional imediato (assimétrico: ganhar confiança tem retorno decrescente; perder é rápido)."""
    com = state["commercial"]
    cur_c = float(com.get("confianca_geral", 48.0))
    d = float(raw_delta)
    if d > 0:
        # Retornos marginais decrescentes mesmo em boas decisões pontuais
        damp = max(0.22, 0.55 * (1.0 - cur_c / 115.0))
        eff = round(d * damp, 2)
    else:
        eff = round(d * 0.5, 2)  # v8: choque direto amortecido; o restante pesa via C_alvo (cabinet_trust_mod)
    com["confianca_geral"] = round(_clamp(cur_c + eff, 5.0, 98.0), 2)
    com["cabinet_trust_mod"] = round(_clamp(float(com.get("cabinet_trust_mod", 0.0)) + d * 0.35, -18.0, 14.0), 2)
    return eff


def _compute_fundamental_target_trust(state: dict) -> tuple[float, dict]:
    """Calcula a Confiança-Alvo (C_alvo) de longo prazo considerando liquidez, alavancagem real, governança e campo."""
    from . import finance as _fin

    com = state["commercial"]
    fin = state["finance"]
    met = state["metrics"]
    pol = state["politics"]
    st = state["statute"]

    ilc = _fin.compute_ilc(fin)
    bsum = _fin.budget_summary(state)
    net_debt = max(0.0, _fin.total_debt(fin) - float(fin.get("cash", 0.0)))

    # 1. Governança & Transparência (30%)
    gov_score = float(met["governanca"])
    if st.get("ca_independentes_headhunter"):
        gov_score += 5.0
    if st.get("modelo_saf") in ("saf_100", "saf_49"):
        gov_score += 7.0
    gov_score = _clamp(gov_score, 5.0, 100.0)

    # 2. Saúde Financeira, Pagamento em Dia & Alavancagem Estrutural (42%)
    liq_part = min(94.0, ilc["ilc"] * 92.0)
    # Dívida líquida próxima de R$ 950 mi trava o teto financeiro até desalavancar de verdade!
    debt_part = _clamp(96.0 - (max(0.0, net_debt - 180.0) / 11.2), 18.0, 96.0)
    fin_score = 0.52 * liq_part + 0.48 * debt_part
    fin_score -= min(55.0, fin["salary_delay_months"] * 22.0)
    if fin.get("transfer_ban"):
        fin_score -= 26.0
    if not fin.get("cnd_valid", True):
        fin_score -= 20.0
    if bsum.get("estourado"):
        fin_score -= 10.0
    fin_score += (5.5 - fin["macro"]["spread_risco_anual"]) * 4.5
    fin_score = _clamp(fin_score, 5.0, 100.0)

    # 3. Torcida & Competitividade Esportiva (15%)
    sport_score = float(met["torcida"]) * 0.88 + min(18.0, len(state["football"].get("titles", [])) * 4.5)
    if state["football"]["competitions"]["continental"]["name"] == "Libertadores":
        sport_score += 7.0
    sport_score = _clamp(sport_score, 5.0, 100.0)

    # 4. Estabilidade Institucional & Diretoria Comercial (13%)
    exec_com = next((e for e in pol["executives"] if e["role"] == "comercial"), None)
    exec_adj = ((exec_com["skill"] - 65) * 0.35) if exec_com else -5.0
    pol_score = _clamp(96.0 - pol["impeachment_risk"] * 1.1 + exec_adj, 5.0, 100.0)

    streak_bonus = min(9.0, float(com.get("consecutive_sound_months", 0)) * 0.22)
    cab_mod = _clamp(float(com.get("cabinet_trust_mod", 0.0)), -18.0, 14.0)
    target_c = _clamp(
        0.30 * gov_score + 0.42 * fin_score + 0.15 * sport_score + 0.13 * pol_score + streak_bonus + cab_mod * 0.5,
        5.0, 98.0,
    )
    return round(target_c, 1), {
        "governanca": round(gov_score, 1),
        "financeiro": round(fin_score, 1),
        "esportivo": round(sport_score, 1),
        "institucional": round(pol_score, 1),
    }


def _monthly_upward_trust_cap(cur_c: float) -> float:
    """Teto mensal de ganho de Confiança com retornos marginais decrescentes (3–5 anos p/ RC 60 -> 85)."""
    if cur_c < 58.0:
        return 0.72
    if cur_c < 70.0:
        return 0.52
    if cur_c < 80.0:
        return 0.36
    return 0.22


def advance_commercial_trust_monthly(state: dict) -> float:
    """Evolui mensalmente a Confiança Geral (C) em direção ao C_alvo com inércia reputacional realista."""
    from . import finance as _fin

    com = state["commercial"]
    fin = state["finance"]
    ilc = _fin.compute_ilc(fin)

    sound = (
        fin.get("salary_delay_months", 0) == 0
        and not fin.get("transfer_ban")
        and fin.get("cnd_valid", True)
        and not ilc["crisis"]
        and state["metrics"]["governanca"] >= 60
    )
    if sound:
        com["consecutive_sound_months"] = int(com.get("consecutive_sound_months", 0)) + 1
    else:
        com["consecutive_sound_months"] = max(0, int(com.get("consecutive_sound_months", 0)) - 4)

    # Decaimento suave de choques antigos de gabinete
    com["cabinet_trust_mod"] = round(float(com.get("cabinet_trust_mod", 0.0)) * 0.94, 2)

    target_c, _ = _compute_fundamental_target_trust(state)
    com["target_confianca"] = target_c
    cur_c = float(com.get("confianca_geral", 48.0))

    if target_c >= cur_c:
        cap = _monthly_upward_trust_cap(cur_c)
        if target_c - cur_c > 10.0:
            cap = max(cap, 1.3)  # recuperação de C deprimido abaixo do fundamento é mais rápida
        raw_step = (target_c - cur_c) * 0.13
        delta = min(cap, raw_step)
        if not sound:
            delta = min(delta, 0.10)
    else:
        # Perda de credibilidade no mercado é rápida em crises/atrasos
        delta = max(-4.2, (target_c - cur_c) * 0.32)

    new_c = round(_clamp(cur_c + delta, 5.0, 98.0), 2)
    com["confianca_geral"] = new_c
    com["last_trust_delta"] = round(new_c - cur_c, 2)
    return com["last_trust_delta"]


def evaluate_commercial_rating(state: dict) -> dict:
    """Calcula os pilares C efetivo (com inércia), C_alvo, R (Relevância Nacional), RC, λ_prop e diagnósticos."""
    com = state["commercial"]
    target_c, comps = _compute_fundamental_target_trust(state)
    com["target_confianca"] = target_c

    C = round(_clamp(float(com.get("confianca_geral", 48.0)), 1.0, 100.0), 1)
    R = round(_clamp(float(com.get("relevancia_nacional", 88.0)), 1.0, 100.0), 1)

    RC = compute_commercial_rating(C, R)
    target_rc = compute_commercial_rating(target_c, R)
    lam_cycle = compute_proposal_lambda(C, R, lam_max=5.5)
    val_mult_pct = round(((RC / 100.0) ** 1.15) * 100.0, 1)

    if RC >= 80:
        tier_label, tone = "Premium (Alta Monetização)", "good"
    elif RC >= 62:
        tier_label, tone = "Competitivo (Em Consolidação)", "blue"
    elif RC >= 46:
        tier_label, tone = "Desvalorizado (Desconfiança)", "warn"
    else:
        tier_label, tone = "Crise de Credibilidade", "bad"

    bench_pro = compute_commercial_rating(85.0, 82.0)
    bench_crisis = compute_commercial_rating(25.0, R)

    return {
        "confianca": C,
        "target_confianca": target_c,
        "target_rc": target_rc,
        "monthly_trust_cap": _monthly_upward_trust_cap(C),
        "last_trust_delta": float(com.get("last_trust_delta", 0.0)),
        "consecutive_sound_months": int(com.get("consecutive_sound_months", 0)),
        "relevancia": R,
        "rc": RC,
        "tier_label": tier_label,
        "tone": tone,
        "lambda_cycle": lam_cycle,
        "lambda_monthly": round(lam_cycle / 3.0, 2),
        "value_capture_pct": val_mult_pct,
        "components": comps,
        "benchmarks": {
            "gestao_elite_rc": bench_pro,
            "crise_marca_rc": bench_crisis,
        },
    }


def update_relevancia_year_end(state: dict, br_pos: int, continental: str, titles_year: int) -> str:
    """Atualiza lentamente a Relevância Nacional (R) no longo prazo (títulos, Libertadores, rebaixamento)."""
    com = state["commercial"]
    old_r = float(com.get("relevancia_nacional", 88.0))
    delta = 0.0
    if titles_year > 0:
        delta += min(3.0, titles_year * 1.4)
    if continental == "Libertadores":
        delta += 0.8
    else:
        delta -= 0.5
    if br_pos <= 4:
        delta += 0.6
    elif br_pos >= 17:
        delta -= 3.5
    new_r = round(_clamp(old_r + delta, 72.0, 96.0), 1)
    com["relevancia_nacional"] = new_r
    return f"Relevância Nacional da marca (R): {old_r:.1f} → {new_r:.1f}."


def apply_annual_ipca_adjustment(state: dict) -> str:
    """Reajusta anualmente pelo IPCA todos os contratos plurianuais ativos na camisa e estádio."""
    ipca = state["finance"]["macro"]["ipca_anual"] / 100.0
    count = 0
    for spots in (state["commercial"]["shirt_spots"], state["commercial"]["stadium_spots"]):
        for sp in spots:
            if sp["sponsor"] and sp["annual_value"] > 0:
                sp["annual_value"] = round(sp["annual_value"] * (1.0 + ipca), 2)
                count += 1
    return f"Reajuste contratual IPCA (+{ipca * 100:.1f}%): {count} contratos comerciais da camisa e MorumBIS atualizados."


def trigger_title_bonus(state: dict, title_name: str) -> float:
    """Dispara gatilho de bônus dos patrocinadores ativos por conquista de título."""
    tot_shirt = commercial_annual_totals(state)["shirt"]
    if tot_shirt <= 0:
        return 0.0
    mult = 0.14 if ("Libertadores" in title_name or "Brasileirão" in title_name) else (0.09 if "Copa do Brasil" in title_name else 0.05)
    bonus = round(tot_shirt * mult, 1)
    state["finance"]["cash"] = round(state["finance"]["cash"] + bonus, 2)
    state["finance"]["dre_ytd"]["patrocinios_comercial"] = round(
        state["finance"]["dre_ytd"]["patrocinios_comercial"] + bonus, 2
    )
    state["finance"]["cf_ytd"]["entradas_premiacoes"] = round(
        state["finance"]["cf_ytd"]["entradas_premiacoes"] + bonus, 2
    )
    state["finance"]["ytd_rev"]["Patrocínios e licenciamento"] = round(
        state["finance"]["ytd_rev"]["Patrocínios e licenciamento"] + bonus, 2
    )
    return bonus


def commercial_annual_totals(state: dict) -> dict:
    com = state["commercial"]
    shirt = round(sum(s["annual_value"] for s in com["shirt_spots"] if s["sponsor"]), 2)
    stadium = round(sum(s["annual_value"] for s in com["stadium_spots"] if s["sponsor"]), 2)
    return {"shirt": shirt, "stadium": stadium, "total": round(shirt + stadium, 2)}


def commercial_monthly_revenues(state: dict) -> dict:
    tot = commercial_annual_totals(state)
    return {
        "shirt": round(tot["shirt"] / 12.0, 2),
        "stadium": round(tot["stadium"] / 12.0, 2),
    }


def ensure_commercial_v93(state: dict) -> dict:
    com = state.setdefault("commercial", {})
    com.setdefault("spot_cooldowns", {})
    com.setdefault("pending_prospections", [])
    com.setdefault("monthly_prospections_used", 0)
    com.setdefault("monthly_prospections_cap", 3)
    com.setdefault("next_prospection_id", 1)
    return com


def reset_monthly_prospections(state: dict) -> None:
    com = ensure_commercial_v93(state)
    com["monthly_prospections_used"] = 0


def start_spot_prospection(state: dict, category: str, spot_id: str | None = None) -> tuple[dict | None, str | None]:
    """Inicia prospecção comercial assíncrona (3–6 dias, cooldown 20d por espaço, limite 3/mês)."""
    com = ensure_commercial_v93(state)
    spots = com["shirt_spots"] if category == "shirt" else com["stadium_spots"]
    free_spots = [s for s in spots if not s["sponsor"]]
    target = next((s for s in free_spots if s["id"] == spot_id), None) if spot_id else (random.choice(free_spots) if free_spots else None)
    if not target:
        return None, "Este espaço já está ocupado."

    skey = f"{category}:{target['id']}"
    if any(o["category"] == category and o["spot_id"] == target["id"] for o in com.get("pending_offers", [])):
        return None, "Já existe uma proposta aguardando resposta para este espaço."
    if any(p["key"] == skey for p in com["pending_prospections"]):
        return None, f"Já existe uma prospecção em andamento para {target['label']}."

    from datetime import date as _date
    cur_d = _date.fromisoformat(state["date"])
    cd_until = com["spot_cooldowns"].get(skey)
    if cd_until:
        try:
            rem = (_date.fromisoformat(cd_until) - cur_d).days
        except ValueError:
            rem = 0
        if rem > 0:
            return None, f"Espaço em espera comercial por mais {rem} dia(s) após a última abordagem."

    used = int(com.get("monthly_prospections_used", 0))
    cap = int(com.get("monthly_prospections_cap", 3))
    if used >= cap:
        return None, f"Limite mensal de prospecções atingido ({used}/{cap}). Aguarde a virada do mês."

    pid = int(com.get("next_prospection_id", 1))
    com["next_prospection_id"] = pid + 1
    days_wait = random.randint(3, 6)
    item = {
        "id": pid,
        "key": skey,
        "category": category,
        "spot_id": target["id"],
        "spot_label": target["label"],
        "started_date": state["date"],
        "days_left": days_wait,
    }
    com["pending_prospections"].append(item)
    com["monthly_prospections_used"] = used + 1
    return item, None


def generate_spot_offer(state: dict, category: str, spot_id: str | None = None, manual: bool = False) -> tuple[dict | None, str | None]:
    """Gera uma proposta comercial precificada pela fórmula exata V_contrato = V_base*(RC/100)^1.15*ε."""
    com = ensure_commercial_v93(state)
    spots = com["shirt_spots"] if category == "shirt" else com["stadium_spots"]
    free_spots = [s for s in spots if not s["sponsor"]]
    if spot_id:
        target = next((s for s in free_spots if s["id"] == spot_id), None)
    else:
        target = random.choice(free_spots) if free_spots else None
    if not target:
        return None, "Este espaço já está ocupado."

    if any(o["category"] == category and o["spot_id"] == target["id"] for o in com["pending_offers"]):
        return None, "Já existe uma proposta aguardando resposta para este espaço."

    rating = evaluate_commercial_rating(state)
    if manual and rating["confianca"] < 35.0:
        accept_prob = 0.25 + (rating["confianca"] / 100.0) * 1.4
        if random.random() > accept_prob:
            return None, (
                f"O mercado recusou apresentar oferta por {target['label']}: Confiança Geral muito baixa "
                f"(C={rating['confianca']:.0f}/100 • RC={rating['rc']:.1f}). Regularize caixa e salários!"
            )

    brands = SPONSOR_BRANDS.get(target["id"], ["Parceiro Corporativo"])
    brand = random.choice(brands)
    years = random.choice([1, 2, 2, 3, 3, 4])
    annual_val = compute_contract_value(target["base_val"], rating["rc"])
    total_val = round(annual_val * years, 1)
    end_year = state["season"] + years - 1
    needs_cd = total_val >= 15.0 or end_year > state["mandate_end_year"]

    oid = com["next_offer_id"]
    com["next_offer_id"] += 1
    offer = {
        "id": oid,
        "date": state["date"],
        "category": category,
        "spot_id": target["id"],
        "spot_label": target["label"],
        "brand": brand,
        "annual_value": annual_val,
        "years": years,
        "total_value": total_val,
        "end_year": end_year,
        "needs_cd": needs_cd,
        "rc_at_offer": rating["rc"],
        "days_left": 14,
    }
    com["pending_offers"].append(offer)
    return offer, None


def tick_commercial_offers_daily(state: dict) -> list[str]:
    """Decrementa prazos de propostas e resolve prospecções comerciais assíncronas (probabilísticas)."""
    from datetime import date as _date, timedelta as _td
    com = ensure_commercial_v93(state)
    kept, expired_msgs = [], []
    for o in com.get("pending_offers", []):
        dl = int(o.get("days_left", 14)) - 1
        if dl <= 0:
            expired_msgs.append(
                f"Proposta comercial expirada: {o['brand']} retirou a oferta de R$ {o['annual_value']:.1f} mi/ano por {o['spot_label']}."
            )
        else:
            o["days_left"] = dl
            kept.append(o)
    com["pending_offers"] = kept

    # Limpa cooldowns vencidos
    cur_d = _date.fromisoformat(state["date"])
    com["spot_cooldowns"] = {
        k: v for k, v in (com.get("spot_cooldowns") or {}).items()
        if v > state["date"]
    }

    # Resolve prospecções assíncronas
    rating = evaluate_commercial_rating(state)
    month = cur_d.month
    season_bonus = 0.08 if month in (1, 2, 7, 12) else (-0.05 if month in (5, 10, 11) else 0.0)
    rc_norm = float(rating["rc"]) / 100.0
    conf_norm = float(rating["confianca"]) / 100.0
    success_prob = max(0.18, min(0.86, 0.22 + 0.42 * rc_norm + 0.24 * conf_norm + season_bonus))

    pending_p = []
    for p in com.get("pending_prospections", []):
        dl = int(p.get("days_left", 1)) - 1
        if dl > 0:
            p["days_left"] = dl
            pending_p.append(p)
            continue
        # Aplica cooldown de 20 dias após resposta (sucesso ou recusa)
        com["spot_cooldowns"][p["key"]] = (cur_d + _td(days=20)).isoformat()
        if random.random() < success_prob:
            off, err = generate_spot_offer(state, p["category"], p["spot_id"], manual=False)
            if off:
                expired_msgs.append(
                    f"__OFFER_OK__:{off['id']}:Prospecção bem-sucedida ({p['spot_label']}): {off['brand']} enviou oferta de "
                    f"R$ {off['annual_value']:.1f} mi/ano por {off['years']} ano(s) (RC {rating['rc']:.1f})."
                )
            else:
                expired_msgs.append(
                    f"__OFFER_FAIL__:{p['spot_label']}:A prospecção por {p['spot_label']} foi encerrada sem proposta ({err or 'sem interesse no momento'})."
                )
        else:
            expired_msgs.append(
                f"__OFFER_FAIL__:{p['spot_label']}:Nenhuma marca aceitou avançar nas condições atuais para {p['spot_label']} "
                f"(RC {rating['rc']:.1f} • Confiança {rating['confianca']:.0f}). Espaço em espera por 20 dias."
            )
    com["pending_prospections"] = pending_p
    return expired_msgs


def generate_monthly_commercial_offers(state: dict) -> list[dict]:
    """Sorteia volume de novas propostas comerciais pelo modelo Poisson(λ_prop / 3)."""
    rating = evaluate_commercial_rating(state)
    lam_m = rating["lambda_monthly"]
    n_prop = _sample_poisson(lam_m)
    state["commercial"]["last_cycle_proposals"] = n_prop
    created = []
    for _ in range(min(3, n_prop)):
        free_pairs = [
            ("shirt", sp["id"]) for sp in state["commercial"]["shirt_spots"]
            if not sp["sponsor"] and not any(o["category"] == "shirt" and o["spot_id"] == sp["id"] for o in state["commercial"]["pending_offers"])
        ] + [
            ("stadium", sp["id"]) for sp in state["commercial"]["stadium_spots"]
            if not sp["sponsor"] and not any(o["category"] == "stadium" and o["spot_id"] == sp["id"] for o in state["commercial"]["pending_offers"])
        ]
        if not free_pairs:
            break
        cat, sid = random.choice(free_pairs)
        off, _ = generate_spot_offer(state, cat, sid, manual=False)
        if off:
            created.append(off)
    return created


def generate_dynamic_show_offer(state: dict) -> dict:
    """Gera proposta de show no MorumBIS precificada pelo Rating Comercial (RC)."""
    rating = evaluate_commercial_rating(state)
    tier = random.choices(SHOW_TIERS, weights=[30, 35, 25, 10], k=1)[0]
    act = random.choice(tier["acts"])
    fee = compute_contract_value(tier["base"], rating["rc"])
    return {
        "act": act,
        "tier": tier["tier"],
        "fee": fee,
        "fitness_hit": tier["fitness_hit"],
    }


def respond_spot_offer(state: dict, offer_id: int, accept: bool) -> tuple[bool, str]:
    """Aceita ou recusa proposta de patrocínio/propriedade, respeitando Art. 58 't'/'u' e Art. 106 'j'/'k'."""
    com = state["commercial"]
    off = next((o for o in com["pending_offers"] if o["id"] == offer_id), None)
    if not off:
        return False, "Proposta comercial não encontrada."
    com["pending_offers"] = [o for o in com["pending_offers"] if o["id"] != offer_id]

    if not accept:
        return True, f"Proposta da {off['brand']} para {off['spot_label']} (R$ {off['annual_value']:.1f} mi/ano) recusada."

    if off["needs_cd"]:
        ca_res = politics.simulate_ca_vote(
            state,
            f"Contrato Comercial: {off['brand']} — {off['spot_label']} (R$ {off['total_value']:.1f} mi, Art. 106 'j'/'k')",
            tech_merit=12.0,
        )
        if not ca_res["approved"]:
            return False, f"Conselho de Administração barrou o contrato com {off['brand']} ({ca_res['yes']} x {ca_res['no']})."

        cd_res = politics.simulate_cd_vote(
            state,
            f"Contrato Comercial: {off['brand']} — {off['spot_label']} ({off['years']} anos, Art. 58 't'/'u')",
            quorum_type="simples",
            merit_bonus=14.0,
        )
        if not cd_res["approved"]:
            return False, (
                f"Aprovado no CA ({ca_res['yes']}x{ca_res['no']}), mas REJEITADO no Conselho Deliberativo "
                f"({cd_res['yes']} x {cd_res['no']})."
            )
        rito_txt = f" (Aprovado no CA {ca_res['yes']}x{ca_res['no']} e no CD {cd_res['yes']}x{cd_res['no']})"
    else:
        rito_txt = " (assinado pela Diretoria Eleita)"

    spots = com["shirt_spots"] if off["category"] == "shirt" else com["stadium_spots"]
    sp = next((s for s in spots if s["id"] == off["spot_id"]), None)
    if not sp:
        return False, "Propriedade comercial não encontrada."

    sp["sponsor"] = off["brand"]
    sp["annual_value"] = off["annual_value"]
    sp["start_year"] = state["season"]
    sp["end_year"] = off["end_year"]
    return True, (
        f"Contrato fechado: {off['brand']} em {off['spot_label']} por R$ {off['annual_value']:.1f} mi/ano "
        f"até dez/{off['end_year']}{rito_txt}!"
    )


def expire_contracts_year_end(state: dict, ended_year: int) -> list[str]:
    """Encerra contratos vencidos no fim do exercício, liberando os espaços na camisa e no estádio."""
    com = state["commercial"]
    notes = []
    for cat_label, spots in (("Camisa", com["shirt_spots"]), ("MorumBIS", com["stadium_spots"])):
        for sp in spots:
            if sp["sponsor"] and sp["end_year"] is not None and sp["end_year"] <= ended_year:
                notes.append(f"Contrato encerrado ({cat_label} — {sp['label']}): {sp['sponsor']} deixou o espaço livre.")
                sp["sponsor"] = None
                sp["annual_value"] = 0.0
                sp["start_year"] = None
                sp["end_year"] = None
    com["shows_history"] = []
    return notes
