"""Módulo de Infraestrutura do Clube (v7):
- 3 ativos estruturais centrais:
  1. Estádio do MorumBIS (capacidade, bilheteria, shows/naming e manutenção do gramado);
  2. CT da Barra Funda (REFFIS Plus — recuperação física, prevenção de lesões no DM e ganho tático);
  3. CFA Presidente Laudo Natel — Cotia (captação de cauda longa, desenvolvimento e prontidão).
- Projetos de reforma, modernização e megaobras (Reforma Ampla do MorumBIS e Novo Estádio)
  com barreiras rigorosas de capital, ILC, dívida, Conselho de Administração e Conselho Deliberativo/AGE.
"""

from copy import deepcopy
from . import finance, politics


INFRA_PROJECTS = [
    {
        "id": "morumbis_gramado_drenagem",
        "asset": "morumbis",
        "title": "Modernização do Gramado Híbrido & Drenagem",
        "tier": "pontual",
        "cost": 18.0,
        "upfront_pct": 0.45,
        "months": 3,
        "min_level": 1,
        "max_level": 5,
        "requires_ca": False,
        "requires_cd_quorum": None,
        "requires_age": False,
        "min_ilc": 0.35,
        "min_gov": 45,
        "max_net_debt": None,
        "summary": "Substitui o sistema de drenagem a vácuo e instala grama híbrida de alta resistência a shows.",
        "effects_desc": "+18% Conservação, +10 Tecnologia MorumBIS, gramado suporta shows com metade do desgaste.",
        "effects": {"condition": 18, "tech": 10, "level": 0, "capacity": 0, "imob_add": 14.0, "maint_delta": -0.05},
    },
    {
        "id": "ct_reffis_biomecanica",
        "asset": "ct_barra_funda",
        "title": "Retrofit REFFIS Plus & Laboratório de Biomecânica",
        "tier": "media",
        "cost": 28.0,
        "upfront_pct": 0.40,
        "months": 5,
        "min_level": 1,
        "max_level": 4,
        "requires_ca": True,
        "requires_cd_quorum": None,
        "requires_age": False,
        "min_ilc": 0.42,
        "min_gov": 52,
        "max_net_debt": None,
        "summary": "Câmaras hiperbáricas, termografia muscular e análise de carga GPS em tempo real no CT.",
        "effects_desc": "+1 Nível CT Barra Funda, +14 Tecnologia, redução direta na taxa de lesões musculares e tempo no DM.",
        "effects": {"condition": 14, "tech": 14, "level": 1, "capacity": 0, "imob_add": 24.0, "maint_delta": 0.15},
    },
    {
        "id": "ct_campos_hotel",
        "asset": "ct_barra_funda",
        "title": "Expansão de Campos Oficiais & Hotel de Concentração",
        "tier": "estrutural",
        "cost": 55.0,
        "upfront_pct": 0.35,
        "months": 9,
        "min_level": 2,
        "max_level": 4,
        "requires_ca": True,
        "requires_cd_quorum": "simples",
        "requires_age": False,
        "min_ilc": 0.50,
        "min_gov": 58,
        "max_net_debt": 980.0,
        "summary": "Dois novos campos padrão FIFA, núcleo de análise tática integrada e renovação completa do hotel.",
        "effects_desc": "+1 Nível CT Barra Funda, +16 Tecnologia, +20% Conservação, melhora tática e recuperação entre jogos.",
        "effects": {"condition": 20, "tech": 16, "level": 1, "capacity": 0, "imob_add": 48.0, "maint_delta": 0.25},
    },
    {
        "id": "cotia_captacao_lab",
        "asset": "cfa_cotia",
        "title": "Centro de Ciências do Esporte & Alojamento CFA Cotia",
        "tier": "media",
        "cost": 32.0,
        "upfront_pct": 0.40,
        "months": 6,
        "min_level": 1,
        "max_level": 4,
        "requires_ca": True,
        "requires_cd_quorum": None,
        "requires_age": False,
        "min_ilc": 0.42,
        "min_gov": 52,
        "max_net_debt": None,
        "summary": "Amplia alojamentos Sub-15/Sub-20, nutrição individualizada e sala de dados para captação nacional.",
        "effects_desc": "+1 Nível CFA Cotia, +15 Tecnologia, eleva K_cotia (cauda longa de talentos) e acelera prontidão.",
        "effects": {"condition": 15, "tech": 15, "level": 1, "capacity": 0, "imob_add": 28.0, "maint_delta": 0.15},
    },
    {
        "id": "cotia_academia_global",
        "asset": "cfa_cotia",
        "title": "Academia Elite Cotia — Padrão Europeu",
        "tier": "estrutural",
        "cost": 68.0,
        "upfront_pct": 0.30,
        "months": 12,
        "min_level": 3,
        "max_level": 4,
        "requires_ca": True,
        "requires_cd_quorum": "simples",
        "requires_age": False,
        "min_ilc": 0.55,
        "min_gov": 62,
        "max_net_debt": 920.0,
        "summary": "Transforma o CFA Laudo Natel no maior polo formador das Américas com integração tática total ao profissional.",
        "effects_desc": "+1 Nível CFA Cotia (Nível 5), +18 Tecnologia, salto na qualidade da safra e retenção de joias.",
        "effects": {"condition": 18, "tech": 18, "level": 1, "capacity": 0, "imob_add": 60.0, "maint_delta": 0.30},
    },
    {
        "id": "morumbis_hospitalidade",
        "asset": "morumbis",
        "title": "Modernização de Camarotes, LEDs & Hospitalidade MorumBIS",
        "tier": "estrutural",
        "cost": 140.0,
        "upfront_pct": 0.30,
        "months": 12,
        "min_level": 1,
        "max_level": 4,
        "requires_ca": True,
        "requires_cd_quorum": "simples",
        "requires_age": False,
        "min_ilc": 0.52,
        "min_gov": 60,
        "max_net_debt": 950.0,
        "summary": "Retrofit do anel intermediário, novos lounges VIP, telões 4K e infraestrutura acústica para mega-shows.",
        "effects_desc": "+1 Nível MorumBIS, +3.200 lugares VIP, +14% ticket médio e valorização de shows/naming.",
        "effects": {"condition": 18, "tech": 16, "level": 1, "capacity": 3200, "imob_add": 120.0, "maint_delta": 0.35},
    },
    {
        "id": "morumbis_reforma_ampla",
        "asset": "morumbis",
        "title": "Reforma Ampla do MorumBIS (Arena Coberta 78 mil)",
        "tier": "megaobra",
        "cost": 650.0,
        "upfront_pct": 0.22,
        "months": 24,
        "min_level": 1,
        "max_level": 4,
        "requires_ca": True,
        "requires_cd_quorum": "absoluta",
        "requires_age": False,
        "min_ilc": 0.60,
        "min_gov": 68,
        "max_net_debt": 850.0,
        "summary": "Rebaixamento do gramado, aproximação das arquibancadas, cobertura parcial e expansão para 78.000 lugares. Exige financiamento estruturado e aprovação por maioria absoluta no CD.",
        "effects_desc": "MorumBIS Nível 5, +11.200 lugares, +25% bilheteria/shows, +15 Relevância Nacional e +R$ 550 mi no Imobilizado.",
        "effects": {"condition": 30, "tech": 28, "level": 2, "capacity": 11200, "imob_add": 550.0, "maint_delta": 0.90, "relevance": 6.0},
    },
    {
        "id": "morumbis_novo_estadio",
        "asset": "morumbis",
        "title": "Projeto Novo Estádio / Arena Multiuso Tricolor",
        "tier": "megaobra",
        "cost": 1450.0,
        "upfront_pct": 0.20,
        "months": 36,
        "min_level": 1,
        "max_level": 5,
        "requires_ca": True,
        "requires_cd_quorum": "dois_tercos",
        "requires_age": True,
        "min_ilc": 0.75,
        "min_gov": 78,
        "max_net_debt": 650.0,
        "summary": "Construção de arena multiuso padrão mundial (82.000 lugares) com teto retrátil e distrito comercial. Altíssima barreira financeira e estatutária: exige ILC ≥ 0,75, Dívida Líquida ≤ R$ 650 mi, CA + 2/3 do CD + AGE.",
        "effects_desc": "MorumBIS Nível 5 (100% Tech), 82.000 lugares, +40% matchday/eventos, +10 Relevância Nacional e +R$ 1.250 mi no Imobilizado.",
        "effects": {"condition": 40, "tech": 38, "level": 2, "capacity": 15205, "imob_add": 1250.0, "maint_delta": 1.40, "relevance": 10.0},
    },
]


def create_initial_infrastructure() -> dict:
    return {
        "assets": {
            "morumbis": {
                "id": "morumbis",
                "name": "Estádio do MorumBIS",
                "subtitle": "Cícero Pompeu de Toledo — Mando, Bilheteria, Shows e Naming Rights",
                "level": 3,
                "max_level": 5,
                "condition": 74.0,
                "tech_level": 62.0,
                "capacity": 66795,
                "monthly_maint": 5.4,
                "imobilizado_key": "morumbis",
            },
            "ct_barra_funda": {
                "id": "ct_barra_funda",
                "name": "CT da Barra Funda",
                "subtitle": "REFFIS Plus — Preparação Física, Departamento Médico e Treino Tático",
                "level": 3,
                "max_level": 5,
                "condition": 78.0,
                "tech_level": 68.0,
                "capacity": None,
                "monthly_maint": 3.1,
                "imobilizado_key": "ct_barra_funda",
            },
            "cfa_cotia": {
                "id": "cfa_cotia",
                "name": "CFA de Cotia",
                "subtitle": "Presidente Laudo Natel — Captação de Talentos e Desenvolvimento Sub-20",
                "level": 3,
                "max_level": 5,
                "condition": 80.0,
                "tech_level": 70.0,
                "capacity": None,
                "monthly_maint": 2.8,
                "imobilizado_key": "cfa_cotia",
            },
        },
        "active_projects": [],    # obras em execução [{project_id, asset, title, months_left, total_months, monthly_payment, financed_debt}]
        "completed_projects": [], # IDs já executados
        "priority_assets": {},    # ativos priorizados pelo Conselho/CA com desconto real
    }


def compute_infrastructure_effects(state: dict) -> dict:
    """Calcula os impactos reais da Infraestrutura em Bilheteria, DM/Lesões, Tática e Cotia."""
    infra = state.get("infrastructure") or create_initial_infrastructure()
    a_mor = infra["assets"]["morumbis"]
    a_ct = infra["assets"]["ct_barra_funda"]
    a_cot = infra["assets"]["cfa_cotia"]

    mor_score = (a_mor["level"] * 12.0) + (a_mor["condition"] * 0.25) + (a_mor["tech_level"] * 0.20)
    ct_score = (a_ct["level"] * 12.0) + (a_ct["condition"] * 0.25) + (a_ct["tech_level"] * 0.25)
    cot_score = (a_cot["level"] * 12.0) + (a_cot["condition"] * 0.20) + (a_cot["tech_level"] * 0.25)

    # MorumBIS: capacidade, bônus de bilheteria/shows e fator casa
    ticket_price_mult = round(max(0.85, min(1.45, 0.85 + (mor_score - 55.0) * 0.0085)), 3)
    show_value_mult = round(max(0.82, min(1.42, 0.84 + (a_mor["tech_level"] - 50.0) * 0.0075 + (a_mor["level"] - 2) * 0.05)), 3)
    pitch_resilience = round(max(0.65, min(1.35, 0.78 + (a_mor["condition"] / 250.0) + (0.15 if "morumbis_gramado_drenagem" in infra.get("completed_projects", []) else 0.0))), 2)

    # CT Barra Funda: redução de lesões musculares, recuperação física e bônus tático
    ct_injury_mult = round(max(0.66, min(1.28, 1.18 - (ct_score - 50.0) * 0.0085)), 3)
    ct_recovery_bonus = int(round(max(-2, min(4, (ct_score - 65.0) / 8.0))))
    ct_tactical_bonus = round(max(-2.0, min(4.0, (ct_score - 68.0) * 0.11)), 2)

    # CFA Cotia: capacidade de captação K_cotia (para curva de cauda longa!) + velocidade de prontidão
    cotia_k_bonus = round(max(-4.0, min(10.0, (cot_score - 65.0) * 0.28)), 1)
    cotia_readiness_bonus = round(max(-1.0, min(3.5, (cot_score - 65.0) * 0.09)), 2)

    total_maint = round(sum(float(a.get("monthly_maint", 0.0)) for a in infra["assets"].values()), 2)
    extra_maint_delta = round(max(-1.5, total_maint - 11.3), 2)

    return {
        "morumbis_capacity": int(a_mor["capacity"] or 66795),
        "ticket_price_mult": ticket_price_mult,
        "show_value_mult": show_value_mult,
        "pitch_resilience": pitch_resilience,
        "ct_injury_mult": ct_injury_mult,
        "ct_injury_pct_change": round((ct_injury_mult - 1.0) * 100.0, 1),
        "ct_recovery_bonus": ct_recovery_bonus,
        "ct_tactical_bonus": ct_tactical_bonus,
        "cotia_k_bonus": cotia_k_bonus,
        "cotia_readiness_bonus": cotia_readiness_bonus,
        "total_monthly_maint": total_maint,
        "extra_maint_delta": extra_maint_delta,
    }


def evaluate_project_eligibility(state: dict, proj: dict) -> dict:
    """Verifica barreiras financeiras, estatutárias e destravamento por caixa livre legítimo (v8.0)."""
    infra = state.setdefault("infrastructure", create_initial_infrastructure())
    fin = state["finance"]
    ilc = finance.compute_ilc(fin)["ilc"]
    net_debt = round(finance.total_debt(fin) - fin["cash"], 1)
    gov = state["metrics"]["governanca"]
    asset = infra["assets"][proj["asset"]]
    completed = infra.get("completed_projects", [])
    active_ids = {p["project_id"] for p in infra.get("active_projects", [])}
    active_assets = {p["asset"] for p in infra.get("active_projects", [])}

    prio = (infra.get("priority_assets") or {}).get(proj["asset"])
    disc_pct = int(prio.get("cost_discount_pct", 0)) if prio else 0
    eff_cost = round(proj["cost"] * (1.0 - disc_pct / 100.0), 1)
    upfront = round(eff_cost * proj["upfront_pct"], 1)
    financed = round(eff_cost - upfront, 1)

    can_self_fund = (
        fin.get("salary_delay_months", 0) == 0
        and fin.get("cnd_valid", True)
        and (fin["cash"] >= eff_cost + 25.0 or (net_debt <= 150.0 and fin["cash"] >= upfront + 40.0))
    )
    strong_cash_buffer = (
        fin.get("salary_delay_months", 0) == 0
        and fin.get("cnd_valid", True)
        and fin["cash"] >= upfront + 35.0
        and ilc >= max(0.75, proj["min_ilc"])
    )

    reasons = []
    if proj["id"] in completed:
        reasons.append("Obra já concluída neste mandato.")
    if proj["id"] in active_ids:
        reasons.append("Obra atualmente em andamento.")
    elif proj["asset"] in active_assets:
        reasons.append(f"Já existe outra obra em execução em {asset['name']}.")
    if asset["level"] < proj["min_level"]:
        reasons.append(f"Requer nível mínimo {proj['min_level']} em {asset['name']}.")
    if fin["cash"] < upfront:
        reasons.append(f"Caixa insuficiente para entrada imediata (precisa R$ {upfront:.1f} mi; caixa atual R$ {fin['cash']:.1f} mi).")
    if ilc < proj["min_ilc"] and not can_self_fund:
        reasons.append(f"ILC mínimo exigido: {proj['min_ilc']:.2f} (atual {ilc:.2f}).")

    eff_min_gov = max(38, proj["min_gov"] - (20 if can_self_fund else (10 if strong_cash_buffer else 0)))
    if gov < eff_min_gov:
        reasons.append(f"Governança mínima exigida: {eff_min_gov}/100 (atual {gov}/100).")

    if proj["max_net_debt"] is not None and not can_self_fund:
        limit = proj["max_net_debt"] + (150.0 if state["statute"].get("modelo_saf") == "saf_49" else 0.0)
        if net_debt > limit:
            reasons.append(f"Dívida Líquida acima do teto bancário (máx. R$ {limit:.0f} mi; atual R$ {net_debt:.0f} mi).")

    return {
        "eligible": len(reasons) == 0,
        "reasons": reasons,
        "upfront": upfront,
        "financed": financed,
        "can_self_fund": can_self_fund,
        "monthly_installment": round(financed / max(1, proj["months"]), 2),
        "completed": proj["id"] in completed,
        "in_progress": proj["id"] in active_ids,
    }


def start_infrastructure_project(state: dict, project_id: str, use_free_cash: bool = False) -> tuple[bool, list[str]]:
    """Propõe e submete um projeto de obra aos ritos exigidos (CA, CD e/ou AGE), permitindo autofinanciamento com caixa livre."""
    proj = next((p for p in INFRA_PROJECTS if p["id"] == project_id), None)
    if not proj:
        return False, ["Projeto de infraestrutura não encontrado."]

    elig = evaluate_project_eligibility(state, proj)
    if not elig["eligible"]:
        return False, ["Projeto bloqueado pelas barreiras financeiras/institucionais: " + " | ".join(elig["reasons"])]

    fin = state["finance"]
    self_funded = bool((use_free_cash or proj["tier"] in ("pontual", "media")) and fin["cash"] >= proj["cost"] + 25.0)
    cash_merit_bonus = 14.0 if elig.get("can_self_fund") else (7.0 if fin["cash"] >= elig["upfront"] + 35.0 else 0.0)

    notes = []
    if proj["requires_ca"]:
        ilc = finance.compute_ilc(state["finance"])["ilc"]
        merit = 4.0 + min(22.0, (ilc - proj["min_ilc"]) * 22.0) + (state["metrics"]["governanca"] - proj["min_gov"]) * 0.4 + cash_merit_bonus
        if proj["tier"] == "megaobra" and not elig.get("can_self_fund"):
            merit -= 6.0
        ca_res = politics.simulate_ca_vote(state, f"Projeto de Infraestrutura: {proj['title']} (R$ {proj['cost']:.0f} mi)", tech_merit=merit)
        if not ca_res["approved"]:
            return False, [f"Conselho de Administração REJEITOU '{proj['title']}' ({ca_res['yes']} x {ca_res['no']}). Fortaleça caixa/governança antes de reapresentar."]
        notes.append(f"CA aprovou '{proj['title']}' ({ca_res['yes']} x {ca_res['no']}).")

    if proj["requires_cd_quorum"]:
        fw = {"base": 12, "renovacao": 10, "tradicao": -18 if proj["id"] == "morumbis_novo_estadio" else 4, "oposicao": -10}
        if elig.get("can_self_fund"):
            fw["renovacao"] += 12
            fw["oposicao"] += 6
        merit = (state["metrics"]["governanca"] - 60) * 0.35 + (state["metrics"]["torcida"] - 55) * 0.15 + (cash_merit_bonus * 0.7)
        cd_res = politics.simulate_cd_vote(
            state,
            f"Aprovação de Obra: {proj['title']} (R$ {proj['cost']:.0f} mi)",
            quorum_type=proj["requires_cd_quorum"],
            faction_weights=fw,
            merit_bonus=merit,
        )
        if not cd_res["approved"]:
            return False, [f"Conselho Deliberativo REJEITOU '{proj['title']}' ({cd_res['yes']} Sim × {cd_res['no']} Não • necessários {cd_res['needed']}). Veja o placar nominal no Hemiciclo!"]
        notes.append(f"Conselho Deliberativo APROVOU '{proj['title']}' ({cd_res['yes']} Sim × {cd_res['no']} Não • {cd_res['abstain']} Abst.).")

    if proj["requires_age"]:
        age_res = politics.simulate_age_vote(state, f"AGE — {proj['title']}", base_support=56.0 + (8.0 if elig.get("can_self_fund") else 0.0))
        if not age_res["approved"]:
            return False, [f"Assembleia Geral REJEITOU '{proj['title']}' ({age_res['yes']} x {age_res['no']})."]
        notes.append(f"Assembleia Geral ratificou '{proj['title']}' ({age_res['yes']} x {age_res['no']}).")

    upfront = round(proj["cost"], 1) if self_funded else elig["upfront"]
    financed = 0.0 if self_funded else elig["financed"]
    fin["cash"] = round(fin["cash"] - upfront, 2)
    fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + upfront, 2)

    if financed <= 0.05:
        monthly_pay = 0.0
    elif proj["tier"] == "megaobra":
        fin_bank = round(financed * 0.60, 2)
        fin_pay = round(financed - fin_bank, 2)
        fin["debt"]["bancaria"]["saldo"] = round(fin["debt"]["bancaria"]["saldo"] + fin_bank, 2)
        fin["debt"]["bancaria"]["curto_prazo_pct"] = max(0.42, round(fin["debt"]["bancaria"].get("curto_prazo_pct", 0.70) - 0.08, 2))
        monthly_pay = round(fin_pay / max(1, proj["months"]), 2)
    else:
        monthly_pay = round(financed / max(1, proj["months"]), 2)

    if monthly_pay > 0.05:
        pid = fin.get("next_payable_id", 1)
        fin["next_payable_id"] = pid + 1
        fin["payables"].append({
            "id": pid,
            "desc": f"Obra: {proj['title']}",
            "kind": "compra",
            "monthly": monthly_pay,
            "months": proj["months"],
        })

    infra = state.setdefault("infrastructure", create_initial_infrastructure())
    infra["active_projects"].append({
        "project_id": proj["id"],
        "asset": proj["asset"],
        "title": proj["title"],
        "tier": proj["tier"],
        "months_left": proj["months"],
        "total_months": proj["months"],
        "cost": proj["cost"],
        "monthly_payment": monthly_pay,
    })

    state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + (6 if proj["tier"] == "megaobra" else 2))
    notes.append(
        f"Obra iniciada: '{proj['title']}' — entrada R$ {upfront:.1f} mi paga; entrega estimada em {proj['months']} meses."
    )
    return True, notes


def perform_preventive_maintenance(state: dict, asset_id: str) -> tuple[bool, str]:
    """Manutenção preventiva avulsa para recuperar conservação de um ativo."""
    infra = state.setdefault("infrastructure", create_initial_infrastructure())
    asset = infra["assets"].get(asset_id)
    if not asset:
        return False, "Ativo de infraestrutura não encontrado."
    if asset["condition"] >= 94.0:
        return False, f"{asset['name']} já está em excelente estado de conservação ({asset['condition']:.0f}%)."
    cost = 4.5 if asset_id == "morumbis" else 2.5
    fin = state["finance"]
    if fin["cash"] < cost:
        return False, f"Caixa insuficiente para manutenção preventiva (custo R$ {cost:.1f} mi)."
    fin["cash"] = round(fin["cash"] - cost, 2)
    fin["dre_ytd"]["estadio_desp" if asset_id == "morumbis" else "operacao_futebol"] = round(
        fin["dre_ytd"]["estadio_desp" if asset_id == "morumbis" else "operacao_futebol"] + cost, 2
    )
    fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + cost, 2)
    asset["condition"] = round(min(100.0, asset["condition"] + 16.0), 1)
    if asset_id == "morumbis":
        state["football"]["pitch_condition"] = min(98, int(state["football"].get("pitch_condition", 88)) + 10)
    return True, f"Manutenção preventiva realizada em {asset['name']} (-R$ {cost:.1f} mi): conservação subiu para {asset['condition']:.0f}%."


def update_infrastructure_monthly(state: dict) -> list[str]:
    """Atualiza desgaste natural, progresso de obras em andamento e entrega de reformas."""
    infra = state.setdefault("infrastructure", create_initial_infrastructure())
    fin = state["finance"]
    est_ratio = fin["budget"].get("Estádio", 54.0) / 54.0
    oper_ratio = fin["budget"].get("Operação do futebol", 96.0) / 96.0
    base_ratio = fin["budget"].get("Categorias de base", 60.0) / 60.0

    # Conservação mensal baseada na verba alocada
    deltas = {
        "morumbis": (est_ratio - 0.96) * 2.2 - 0.35,
        "ct_barra_funda": (oper_ratio - 0.96) * 2.0 - 0.25,
        "cfa_cotia": (base_ratio - 0.96) * 2.0 - 0.25,
    }
    for aid, d in deltas.items():
        asset = infra["assets"][aid]
        asset["condition"] = round(max(35.0, min(100.0, asset["condition"] + d)), 1)

    notes = []
    still_active = []
    for ap in infra.get("active_projects", []):
        ap["months_left"] = int(ap["months_left"]) - 1
        if ap["months_left"] <= 0:
            proj = next((p for p in INFRA_PROJECTS if p["id"] == ap["project_id"]), None)
            if proj:
                eff = proj["effects"]
                asset = infra["assets"][proj["asset"]]
                asset["level"] = min(asset["max_level"], asset["level"] + int(eff.get("level", 0)))
                asset["condition"] = round(min(100.0, asset["condition"] + float(eff.get("condition", 0))), 1)
                asset["tech_level"] = round(min(100.0, asset["tech_level"] + float(eff.get("tech", 0))), 1)
                if asset.get("capacity") is not None and eff.get("capacity"):
                    asset["capacity"] = min(82000, int(asset["capacity"]) + int(eff["capacity"]))
                asset["monthly_maint"] = round(max(1.2, asset["monthly_maint"] + float(eff.get("maint_delta", 0))), 2)
                # Valoriza Imobilizado no Balanço Patrimonial!
                im_key = asset.get("imobilizado_key")
                if im_key and im_key in fin.get("imobilizado", {}) and eff.get("imob_add"):
                    fin["imobilizado"][im_key]["valor"] = round(fin["imobilizado"][im_key]["valor"] + float(eff["imob_add"]), 1)
                if eff.get("relevance"):
                    state["commercial"]["relevancia_nacional"] = round(
                        min(100.0, float(state["commercial"].get("relevancia_nacional", 88.0)) + float(eff["relevance"])), 1
                    )
                if proj["id"] not in infra["completed_projects"]:
                    infra["completed_projects"].append(proj["id"])
                notes.append(f"OBRA CONCLUÍDA — {proj['title']} entregue em {asset['name']} (Nível {asset['level']}/5, Tech {asset['tech_level']:.0f})!")
        else:
            still_active.append(ap)
    infra["active_projects"] = still_active
    return notes
