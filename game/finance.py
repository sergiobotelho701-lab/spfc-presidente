"""Simulação contábil, econômica e institucional do São Paulo FC (v4).

Implementa:
- Separação rigorosa entre Regime de Competência (DRE) e Fluxo de Caixa Livre (FC_t);
- Balanço Patrimonial completo (Ativo Circulante, Intangível do Elenco, Imobilizado,
  3 Cestas de Dívida e Patrimônio Líquido);
- 3 Cestas de Passivos com mecânicas distintas:
    1. Bancária e FIDCs (Curto Prazo): CDI + Spread dinâmico de risco; retenção na fonte se inadimplir;
    2. Operacional/Trabalhista (Curto/Médio Prazo): Direitos de imagem, luvas, agentes, CNRD e Transfer Ban FIFA;
    3. Fiscal/PROFUT (Longo Prazo): Selic, perda de CND após 3 parcelas atrasadas e bloqueio da Lei de Incentivo;
- Antecipação de Recebíveis via FIDC com deságio de 1,5% a 2,2%/mês;
- Folha salarial decomposta em CLT (60%) + Encargos (~38%) + Direitos de Imagem PJ (40%) + Bichos;
- Índice de Liquidez Corrente (ILC) disparando crise real quando ILC < 0,40;
- Orçamento anual votado pelo CA e Conselho Deliberativo (260) em Nov/Dez (Arts. 129–132).
"""

from copy import deepcopy
from . import data, commercial, politics


# ---------------------------------------------------------------- Helpers macro & crédito
def cdi_monthly_rate(macro: dict) -> float:
    return ((1.0 + macro["selic_anual"] / 100.0) ** (1.0 / 12.0)) - 1.0


def ipca_monthly_rate(macro: dict) -> float:
    return ((1.0 + macro["ipca_anual"] / 100.0) ** (1.0 / 12.0)) - 1.0


def spread_monthly_rate(macro: dict) -> float:
    return ((1.0 + macro["spread_risco_anual"] / 100.0) ** (1.0 / 12.0)) - 1.0


def credit_rating(macro: dict) -> dict:
    sp = macro["spread_risco_anual"]
    if sp <= 4.3:
        return {"grade": "BBB+", "label": "Crédito Estável", "tone": "good"}
    if sp <= 5.4:
        return {"grade": "BB", "label": "Risco Moderado", "tone": "blue"}
    if sp <= 6.8:
        return {"grade": "B", "label": "Risco Elevado", "tone": "warn"}
    return {"grade": "CCC", "label": "Estresse Financeiro", "tone": "bad"}


def fidc_discount_monthly_rate(macro: dict) -> float:
    """Taxa de deságio mensal (1,5% a 2,2% a.m.) para antecipação de recebíveis via FIDC."""
    sp = macro["spread_risco_anual"]
    rate = 0.015 + max(0.0, (sp - 4.0) / 4.0) * 0.007
    return round(min(0.022, max(0.015, rate)), 4)


# ---------------------------------------------------------------- Inicialização Financeira v5
def create_initial_finance() -> dict:
    fin = {
        "cash": 32.0,
        "macro": {
            "selic_anual": 13.25,
            "ipca_anual": 4.60,
            "spread_risco_anual": 5.50,  # 4,0% a 8,5% a.a. conforme rating
        },
        # 3 Cestas de Dívida calibradas ao balanço real do SPFC (Total R$ 970 mi; juros ~R$ 9,7 mi/mês = R$ 116 mi/ano)
        "debt": {
            "bancaria": {
                "label": "1. Bancária e FIDCs (Curto Prazo)",
                "saldo": 420.0,
                "curto_prazo_pct": 0.70,  # parcela vencendo em até 12 meses (entra no ILC)
                "amort": 4.5,
                "desc": "FIDC SPFC e linhas de capital de giro. Custo = CDI + Spread dinâmico (~19,4% a.a.). Inadimplência gera retenção na fonte.",
            },
            "operacional": {
                "label": "2. Operacional, Trabalhista & Agentes",
                "saldo": 320.0,
                "amort": 4.0,
                "desc": "Direitos de imagem, clubes, luvas, agentes e acordos trabalhistas. Correção = IPCA + 0,10%/mês (~5,9% a.a.). Atrasos geram CNRD e Transfer Ban.",
            },
            "fiscal": {
                "label": "3. Fiscal e Parcelamentos (PROFUT/PGFN)",
                "saldo": 230.0,
                "amort": 1.8,
                "desc": "Tributos federais e FGTS em 120–240 meses (80% da Selic efetiva ~10,5% a.a.). 3 atrasos cancelam a CND e bloqueiam a Lei de Incentivo.",
            },
        },
        # Contas a Receber (parcelas futuras de vendas e TV — elegíveis para antecipação FIDC)
        "receivables": [
            {"id": 1, "desc": "Parcelas venda de atletas (exterior 2025/26)", "kind": "venda", "monthly": 7.5, "months": 10},
            {"id": 2, "desc": "Recebíveis comerciais / TV contratada", "kind": "tv", "monthly": 4.5, "months": 10},
        ],
        "next_receivable_id": 3,
        # Parcelas futuras a pagar de compras de atletas e comissões de agentes
        "payables": [
            {"id": 1, "desc": "Parcelas de compras de elenco anterior", "kind": "compra", "monthly": 4.2, "months": 12},
            {"id": 2, "desc": "Comissões parceladas de intermediação", "kind": "comissao", "monthly": 1.3, "months": 10},
        ],
        "next_payable_id": 3,
        # Ativo Imobilizado (não vendável livremente sem quórum qualificado do CD — Art. 58 'k')
        "imobilizado": {
            "morumbis": {"label": "Estádio Cícero Pompeu de Toledo (MorumBIS)", "valor": 580.0, "dep_mensal": 1.10},
            "ct_barra_funda": {"label": "CT da Barra Funda (REFFIS Plus)", "valor": 115.0, "dep_mensal": 0.30},
            "cfa_cotia": {"label": "CFA Presidente Laudo Natel (Cotia)", "valor": 95.0, "dep_mensal": 0.25},
        },
        # Receitas-base não-comerciais (TV fixa + audiência; cota performance paga em Dezembro!)
        "base": {
            "tv_fixa": 13.0,          # cota igualitária + audiência mensal (~R$ 156 mi/ano; performance vem em dez!)
            "tv_audiencia": 4.0,      # elástica à fase do clube (~R$ 48 mi/ano)
            "licenciamento": 1.8,
            "social": 6.6,            # mensalidades do clube social
            "lei_incentivo": 1.4,     # Lei de Incentivo ao Esporte p/ Cotia (exige CND válida!)
            "outras": 0.9,
        },
        "socio_torcedor": {"membros": 72000, "ticket": 45.0},
        "social_fee_index": 1.0,      # 1.0 = taxa padrão; subir gera caixa mas irrita sócios/CD!
        # Orçamento vigente e janela anual (Arts. 129–132)
        "budget": deepcopy(data.BUDGET_2027),
        "approved_budget": deepcopy(data.BUDGET_2027),
        "budget_year": data.FIRST_SEASON,
        "budget_targets": {
            "copa_brasil_min_stage": 2,    # Orçamento projeta ao menos Quartas (idx 2)!
            "continental_min_stage": 1,    # Orçamento projeta ao menos Quartas (ko_idx 1)!
            "budget_hole": 0.0,            # Buraco orçamentário por eliminação precoce
        },
        "budget_window": {
            "open": False,
            "status": "fechada",
            "target_year": data.FIRST_SEASON + 1,
            "draft": None,
            "attempts": 0,
            "last_note": "Orçamento de 2027 em vigor. Alterações nominais abrem na janela anual de Nov/Dez (Arts. 129–131).",
        },
        # Execução Orçamentária (YTD)
        "ytd_rev": {k: 0.0 for k in data.BUDGET_RUBRICS_REC},
        "ytd_exp": {k: 0.0 for k in data.BUDGET_RUBRICS_DESP},
        # DRE Acumulada no Exercício (Regime de Competência — separada do Caixa!)
        "dre_ytd": _empty_dre(),
        # Fluxo de Caixa Acumulado no Exercício (Regime de Caixa)
        "cf_ytd": _empty_cf(),
        "monthly_history": [],  # [{month, dre_rev, dre_exp, dre_net, cf_in, cf_out, cf_net, cash, debt, ilc}]
        "last_year_result": {
            "year": 2026, "rev": 885.0, "exp": 1030.0, "net": -145.0, "debt": 970.0,
            "auditoria": "Com ressalvas", "cf_parecer": "Com ressalvas",
            "ca_parecer": "Favorável com recomendações", "voted": False,
        },
        # Indicadores de risco / compliance / crises
        "salary_delay_months": 0,
        "unpaid_salary_balance": 25.0,    # Direitos de imagem/salários atrasados (entra no ILC!)
        "cnrd_cases": 0,                  # Ações na CNRD (trabalhista/clubes)
        "transfer_ban": False,            # Bloqueio FIFA por atrasos operacionais graves
        "fiscal_missed_installments": 0,  # Atrasos PROFUT (3 -> perda da CND!)
        "cnd_valid": True,                # Certidão Negativa de Débito
        "source_garnishment_pct": 0.0,    # Bloqueio na fonte por bancos (0% a 20%)
        "extra_debt_amort_monthly": 0.0,
        "renegotiated_year": 0,
        "ilc_crisis_active": False,
    }
    return fin


def _empty_dre() -> dict:
    return {
        # Receitas Recorrentes
        "tv_recorrente": 0.0,
        "tv_performance": 0.0,
        "matchday_bruto": 0.0,
        "matchday_custos": 0.0,
        "matchday_liquido": 0.0,
        "socio_torcedor": 0.0,
        "patrocinios_comercial": 0.0,
        "clube_social_rec": 0.0,
        "lei_incentivo": 0.0,
        # Receitas Não-Recorrentes
        "premiacoes": 0.0,
        "shows_eventos": 0.0,
        "venda_atletas_bruta": 0.0,
        "venda_atletas_custo_contabil": 0.0,
        "venda_atletas_lucro": 0.0,
        # Despesas (Competência)
        "folha_clt": 0.0,
        "folha_encargos": 0.0,
        "folha_imagem": 0.0,
        "bichos_premiacoes": 0.0,
        "operacao_futebol": 0.0,
        "cotia_base": 0.0,
        "intermediacao_comissoes": 0.0,
        "clube_social_desp": 0.0,
        "estadio_desp": 0.0,
        "admin_compliance": 0.0,
        "amortizacao_atletas": 0.0,       # NÃO-CAIXA
        "depreciacao_imobilizado": 0.0,   # NÃO-CAIXA
        # Resultado Financeiro
        "juros_bancarios": 0.0,
        "juros_operacionais": 0.0,
        "juros_fiscais": 0.0,
        "desagio_fidc": 0.0,
    }


def _empty_cf() -> dict:
    return {
        "entradas_recorrentes": 0.0,
        "entradas_premiacoes": 0.0,
        "entradas_vendas_vista": 0.0,
        "entradas_recebiveis": 0.0,
        "entradas_antecipacoes": 0.0,
        "saidas_folha_encargos": 0.0,
        "saidas_operacional": 0.0,
        "saidas_parcelas_compras": 0.0,
        "saidas_servico_divida": 0.0,
    }


# ---------------------------------------------------------------- Cálculos de Passivo, Folha, ILC e Balanço
def total_debt(fin: dict) -> float:
    return round(sum(d["saldo"] for d in fin["debt"].values()), 2)


def basket_monthly_rate(fin: dict, key: str) -> float:
    """Fonte única de verdade para a taxa mensal efetiva de cada cesta de dívida."""
    macro = fin["macro"]
    if key == "bancaria":
        # Fórmula exata: (1 + CDI_mensal + Spread_risco_mensal) - 1
        return (1.0 + cdi_monthly_rate(macro) + spread_monthly_rate(macro)) - 1.0
    if key == "operacional":
        # Parcelamentos com clubes/agentes/imagem corrigidos por IPCA + 0,10% a.m.
        return ipca_monthly_rate(macro) + 0.0010
    # Fiscal (PROFUT / PGFN / PERSE): 80% da Selic efetiva (ou 68% sob TEF/SAF)
    factor = fin["debt"]["fiscal"].get("selic_factor", 0.80)
    return cdi_monthly_rate(macro) * factor


def monthly_bank_interest(fin: dict) -> float:
    """Fórmula exata: J_t = D_bancaria * ((1 + CDI_mensal + Spread_risco_mensal) - 1)."""
    return round(fin["debt"]["bancaria"]["saldo"] * basket_monthly_rate(fin, "bancaria"), 2)


def monthly_debt_interest(fin: dict) -> float:
    j_b = monthly_bank_interest(fin)
    j_o = round(fin["debt"]["operacional"]["saldo"] * basket_monthly_rate(fin, "operacional"), 2)
    j_f = round(fin["debt"]["fiscal"]["saldo"] * basket_monthly_rate(fin, "fiscal"), 2)
    return round(j_b + j_o + j_f, 2)


def debt_service_summary(fin: dict) -> dict:
    """Decompõe com coerência contábil total juros (DRE), amortização (Balanço/Caixa) e serviço anual projetado."""
    baskets = {}
    tot_j_m = tot_am_m = tot_sal = 0.0
    for key in ("bancaria", "operacional", "fiscal"):
        d = fin["debt"][key]
        rm = basket_monthly_rate(fin, key)
        ra = ((1.0 + rm) ** 12.0) - 1.0
        jm = round(d["saldo"] * rm, 2)
        am = round(min(d["saldo"], d["amort"]), 2)
        baskets[key] = {
            "label": d["label"],
            "saldo": round(d["saldo"], 2),
            "taxa_mensal_pct": round(rm * 100.0, 2),
            "taxa_anual_pct": round(ra * 100.0, 2),
            "juros_mensal": jm,
            "juros_anual": round(jm * 12.0, 1),
            "amort_mensal": am,
            "amort_anual": round(am * 12.0, 1),
            "servico_mensal": round(jm + am, 2),
            "servico_anual": round((jm + am) * 12.0, 1),
        }
        tot_j_m += jm
        tot_am_m += am
        tot_sal += d["saldo"]

    extra_m = round(float(fin.get("extra_debt_amort_monthly", 0.0)), 2)
    tot_j_m = round(tot_j_m, 2)
    tot_am_m = round(tot_am_m + extra_m, 2)
    return {
        "baskets": baskets,
        "total_saldo": round(tot_sal, 2),
        "juros_mensal": tot_j_m,
        "juros_anual": round(tot_j_m * 12.0, 1),
        "amort_mensal": tot_am_m,
        "amort_anual": round(tot_am_m * 12.0, 1),
        "servico_mensal": round(tot_j_m + tot_am_m, 2),
        "servico_anual": round((tot_j_m + tot_am_m) * 12.0, 1),
        "weighted_annual_rate_pct": round(((tot_j_m * 12.0) / max(1.0, tot_sal)) * 100.0, 2),
    }


def payroll_breakdown_monthly(state: dict) -> dict:
    """Decompõe a folha em CLT (60%) + Encargos (~38% sobre CLT) + Direitos de Imagem PJ (40%) + Comissão/Apoio."""
    base_players_m = sum(p["salary"] for p in state["football"]["squad"]) / 1000.0
    coach_m = state["football"]["coach"]["salary"]
    staff_m = 2.2  # comissão auxiliar, elenco de apoio e profissionais de futebol
    total_base = base_players_m + coach_m + staff_m

    clt = round(total_base * 0.60, 2)
    encargos = round(clt * 0.38, 2)        # FGTS, INSS patronal, 13º, férias (~38% sobre CLT)
    imagem = round(total_base * 0.40, 2)   # PJ 40% (sem encargos, dentro do teto legal da Lei Pelé)
    total = round(clt + encargos + imagem, 2)
    return {"clt": clt, "encargos": encargos, "imagem": imagem, "total": total}


def _committed_payroll_monthly(state: dict) -> float:
    return payroll_breakdown_monthly(state)["total"]


def compute_ilc(fin: dict) -> dict:
    """Índice de Liquidez Corrente:
       ILC = (Caixa + Recebíveis em até 12 meses) / (Dívida Bancária Curto Prazo + Salários/Direitos Atrasados).
    """
    rec_12m = sum(r["monthly"] * min(12, r["months"]) for r in fin.get("receivables", []))
    numerador = fin["cash"] + rec_12m
    banc_cp = fin["debt"]["bancaria"]["saldo"] * fin["debt"]["bancaria"].get("curto_prazo_pct", 0.72)
    atrasados = fin.get("unpaid_salary_balance", 0.0)
    denominador = max(1.0, banc_cp + atrasados)
    ilc = round(numerador / denominador, 2)

    if ilc < 0.40:
        status, tone = "CRISE DE LIQUIDEZ (< 0,40)", "bad"
    elif ilc < 0.75:
        status, tone = "LIQUIDEZ APERTADA", "warn"
    else:
        status, tone = "LIQUIDEZ SAUDÁVEL", "good"

    return {
        "ilc": ilc,
        "status": status,
        "tone": tone,
        "cash": round(fin["cash"], 2),
        "receivables_12m": round(rec_12m, 2),
        "bank_short_term": round(banc_cp, 2),
        "delayed_salaries": round(atrasados, 2),
        "crisis": ilc < 0.40,
    }


def compute_balance_sheet(state: dict) -> dict:
    """Monta o Balanço Patrimonial completo (Ativo Circulante, Intangível, Imobilizado × Passivo × PL)."""
    fin = state["finance"]
    squad = state["football"]["squad"]

    rec_cp = round(sum(r["monthly"] * min(12, r["months"]) for r in fin["receivables"]), 2)
    rec_lp = round(sum(r["monthly"] * max(0, r["months"] - 12) for r in fin["receivables"]), 2)
    ativo_circ = round(fin["cash"] + rec_cp, 2)

    intangivel = round(sum(p.get("book_value", 0.0) for p in squad), 2)
    imob_total = round(sum(x["valor"] for x in fin["imobilizado"].values()), 2)
    ativo_nc = round(rec_lp + intangivel + imob_total, 2)
    ativo_total = round(ativo_circ + ativo_nc, 2)

    d_b = fin["debt"]["bancaria"]["saldo"]
    d_b_cp = round(d_b * fin["debt"]["bancaria"].get("curto_prazo_pct", 0.72), 2)
    d_b_lp = round(d_b - d_b_cp, 2)
    d_op = fin["debt"]["operacional"]["saldo"]
    d_fis = fin["debt"]["fiscal"]["saldo"]
    pay_total = round(sum(p["monthly"] * p["months"] for p in fin.get("payables", [])), 2)

    passivo_circ = round(d_b_cp + d_op * 0.65 + pay_total * 0.5, 2)
    passivo_nc = round(d_b_lp + d_op * 0.35 + d_fis + pay_total * 0.5, 2)
    passivo_total = round(passivo_circ + passivo_nc, 2)
    patrimonio_liquido = round(ativo_total - passivo_total, 2)

    return {
        "ativo_circulante": ativo_circ,
        "caixa": round(fin["cash"], 2),
        "recebiveis_cp": rec_cp,
        "ativo_nao_circulante": ativo_nc,
        "recebiveis_lp": rec_lp,
        "intangivel_elenco": intangivel,
        "imobilizado_total": imob_total,
        "imobilizado_itens": list(fin["imobilizado"].values()),
        "ativo_total": ativo_total,
        "passivo_circulante": passivo_circ,
        "passivo_nao_circulante": passivo_nc,
        "bancaria_cp": d_b_cp,
        "bancaria_lp": d_b_lp,
        "operacional": d_op,
        "fiscal": d_fis,
        "parcelas_pagar": pay_total,
        "passivo_total": passivo_total,
        "patrimonio_liquido": patrimonio_liquido,
    }


def compute_dre_summary(state: dict) -> dict:
    """Sumariza a DRE acumulada no exercício separando Recorrentes, Não-Recorrentes, EBITDA e Resultado Contábil."""
    d = state["finance"]["dre_ytd"]
    rec_rec = round(
        d["tv_recorrente"] + d["tv_performance"] + d["matchday_liquido"]
        + d["socio_torcedor"] + d["patrocinios_comercial"] + d["clube_social_rec"] + d["lei_incentivo"], 2
    )
    rec_nrec = round(d["premiacoes"] + d["shows_eventos"] + d["venda_atletas_lucro"], 2)
    rec_total = round(rec_rec + rec_nrec, 2)

    folha_tot = round(d["folha_clt"] + d["folha_encargos"] + d["folha_imagem"] + d["bichos_premiacoes"], 2)
    desp_caixa_oper = round(
        folha_tot + d["operacao_futebol"] + d["cotia_base"] + d["intermediacao_comissoes"]
        + d["clube_social_desp"] + d["estadio_desp"] + d["admin_compliance"], 2
    )
    ebitda = round(rec_total - desp_caixa_oper, 2)
    nao_caixa = round(d["amortizacao_atletas"] + d["depreciacao_imobilizado"], 2)
    ebit = round(ebitda - nao_caixa, 2)
    res_fin = round(-(d["juros_bancarios"] + d["juros_operacionais"] + d["juros_fiscais"] + d["desagio_fidc"]), 2)
    resultado_contabil = round(ebit + res_fin, 2)

    cf = state["finance"]["cf_ytd"]
    cf_in = round(
        cf["entradas_recorrentes"] + cf["entradas_premiacoes"] + cf["entradas_vendas_vista"]
        + cf["entradas_recebiveis"] + cf["entradas_antecipacoes"], 2
    )
    cf_out = round(
        cf["saidas_folha_encargos"] + cf["saidas_operacional"]
        + cf["saidas_parcelas_compras"] + cf["saidas_servico_divida"], 2
    )
    cf_net = round(cf_in - cf_out, 2)

    return {
        "lines": d,
        "rec_recorrente": rec_rec,
        "rec_nao_recorrente": rec_nrec,
        "rec_total": rec_total,
        "folha_total": folha_tot,
        "desp_operacional_caixa": desp_caixa_oper,
        "ebitda": ebitda,
        "nao_caixa": nao_caixa,
        "ebit": ebit,
        "resultado_financeiro": res_fin,
        "resultado_contabil": resultado_contabil,
        "cf_in": cf_in,
        "cf_out": cf_out,
        "cf_net": cf_net,
        "cf_lines": cf,
    }


# ---------------------------------------------------------------- Efeitos das áreas orçamentárias
def budget_area_effects(state: dict, budget_override: dict | None = None) -> dict:
    fin = state["finance"]
    bud = budget_override if budget_override is not None else fin["budget"]

    committed_yr = round(_committed_payroll_monthly(state) * 12.0, 1)
    folha_alloc = float(bud.get("Folha do futebol", 240.0))
    folha_ratio = round(folha_alloc / max(1.0, committed_yr), 3)
    payroll_shortfall_pct = round(max(0.0, (1.0 - folha_ratio) * 100.0), 1)
    payroll_bonus_pct = round(max(0.0, min(15.0, (folha_ratio - 1.0) * 100.0)), 1)

    oper_ratio = round(float(bud.get("Operação do futebol", 96.0)) / 96.0, 3)
    base_ratio = round(float(bud.get("Categorias de base", 60.0)) / 60.0, 3)
    social_ratio = round(float(bud.get("Clube social (custeio)", 90.0)) / 90.0, 3)
    estadio_ratio = round(float(bud.get("Estádio", 54.0)) / 54.0, 3)
    admin_ratio = round(float(bud.get("Administrativo", 78.0)) / 78.0, 3)
    transfer_cap = float(bud.get("Contratações", 60.0))
    transfer_spent = float(fin["ytd_exp"].get("Contratações", 0.0))

    ilc_info = compute_ilc(fin)

    salary_field_mod = 0.0
    if payroll_shortfall_pct > 0:
        salary_field_mod -= min(14.0, payroll_shortfall_pct * 0.34)
    if fin["salary_delay_months"] > 0 and budget_override is None:
        salary_field_mod -= min(9.0, fin["salary_delay_months"] * 2.8)
    if ilc_info["crisis"] and budget_override is None:
        salary_field_mod -= 2.2  # crise de liquidez (ILC < 0,40) gera insegurança no elenco
    if payroll_shortfall_pct == 0 and (fin["salary_delay_months"] == 0 or budget_override is not None) and payroll_bonus_pct >= 5:
        salary_field_mod += min(2.0, payroll_bonus_pct * 0.14)

    oper_field_mod = round(max(-5.5, min(3.5, (oper_ratio - 1.0) * 8.0)), 2)
    injury_mult = round(max(0.55, min(2.2, 1.0 / max(0.45, oper_ratio))), 2)
    recovery_bonus = int(round((oper_ratio - 1.0) * 10))
    pitch_home_mod = round(max(-3.0, min(2.5, (estadio_ratio - 1.0) * 5.0)), 2)
    event_rev_mult = round(max(0.55, min(1.40, 0.45 + 0.55 * estadio_ratio)), 2)
    # Sem CND, Cotia perde verba da Lei de Incentivo ao Esporte (-2 no bônus de base!)
    cnd_pen = 0 if fin.get("cnd_valid", True) else -2
    cotia_ovr_bonus = int(round(max(-5, min(6, (base_ratio - 1.0) * 9)))) + cnd_pen
    commercial_mult = round(max(0.75, min(1.28, 0.65 + 0.35 * admin_ratio)), 2)
    gov_monthly_delta = round(max(-3.0, min(2.0, (admin_ratio - 1.0) * 4.0)), 1)
    social_monthly_delta = round(max(-4.0, min(3.0, (social_ratio - 1.0) * 6.0)), 1)

    def status_label(ratio, shortfall=0.0):
        if shortfall >= 15:
            return ("BLOQUEIO CRÍTICO", "bad")
        if shortfall > 0:
            return ("ATRASO SALARIAL", "bad")
        if ratio < 0.78:
            return ("SUBFINANCIADO", "bad")
        if ratio < 0.94:
            return ("CONTINGENCIADO", "warn")
        if ratio <= 1.10:
            return ("REGULAR", "good")
        return ("REFORÇADO", "blue")

    areas = [
        {
            "key": "Folha do futebol", "short": "Folha do Futebol",
            "allocated": folha_alloc, "approved": float(fin["approved_budget"].get("Folha do futebol", 240.0)),
            "reference": committed_yr, "min": 80.0, "max": 420.0,
            "status": status_label(folha_ratio, payroll_shortfall_pct)[0],
            "tone": status_label(folha_ratio, payroll_shortfall_pct)[1],
            "effect_text": (
                f"Bloqueio de {payroll_shortfall_pct:.1f}% sobre folha comprometida (R$ {committed_yr:.1f} mi/ano): "
                f"atraso de direitos de imagem e debuff de {salary_field_mod:+.1f} pts!"
                if payroll_shortfall_pct > 0 else
                f"Folha comprometida: R$ {committed_yr:.1f} mi/ano (60% CLT+encargos / 40% Imagem PJ)."
            ),
        },
        {
            "key": "Operação do futebol", "short": "CT, REFFIS & Scout",
            "allocated": float(bud.get("Operação do futebol", 96.0)),
            "approved": float(fin["approved_budget"].get("Operação do futebol", 96.0)),
            "reference": 96.0, "min": 36.0, "max": 180.0,
            "status": status_label(oper_ratio)[0], "tone": status_label(oper_ratio)[1],
            "effect_text": f"Preparação {oper_field_mod:+.1f} pts • Risco lesão {injury_mult:.2f}x • Recup. {recovery_bonus:+d} • Afeta Scout.",
        },
        {
            "key": "Contratações", "short": "Teto de Contratações",
            "allocated": transfer_cap, "approved": float(fin["approved_budget"].get("Contratações", 60.0)),
            "reference": 60.0, "min": 0.0, "max": 250.0,
            "status": "TRANSFER BAN" if fin.get("transfer_ban") else ("DISPONÍVEL" if transfer_cap > transfer_spent else "ESGOTADO"),
            "tone": "bad" if fin.get("transfer_ban") else ("good" if transfer_cap - transfer_spent >= 15 else ("warn" if transfer_cap > transfer_spent else "bad")),
            "effect_text": (
                "BLOQUEADO POR TRANSFER BAN FIFA! Regularize a dívida operacional/CNRD."
                if fin.get("transfer_ban") else
                f"Disponível no ano: R$ {max(0.0, transfer_cap - transfer_spent):.1f} mi (gasto YTD: R$ {transfer_spent:.1f} mi)."
            ),
        },
        {
            "key": "Categorias de base", "short": "CFA Cotia (Base)",
            "allocated": float(bud.get("Categorias de base", 60.0)),
            "approved": float(fin["approved_budget"].get("Categorias de base", 60.0)),
            "reference": 60.0, "min": 20.0, "max": 130.0,
            "status": "SEM CND" if not fin.get("cnd_valid", True) else status_label(base_ratio)[0],
            "tone": "bad" if not fin.get("cnd_valid", True) else status_label(base_ratio)[1],
            "effect_text": f"Impacto na safra de Cotia: {cotia_ovr_bonus:+d} OVR/POT" + (" (CND bloqueada: sem Lei de Incentivo!)" if not fin.get("cnd_valid", True) else "."),
        },
        {
            "key": "Clube social (custeio)", "short": "Clube Social",
            "allocated": float(bud.get("Clube social (custeio)", 90.0)),
            "approved": float(fin["approved_budget"].get("Clube social (custeio)", 90.0)),
            "reference": 90.0, "min": 36.0, "max": 160.0,
            "status": status_label(social_ratio)[0], "tone": status_label(social_ratio)[1],
            "effect_text": f"Satisfação Associados: {social_monthly_delta:+.1f}/mês • Dreno estrutural que sustenta apoio no CD.",
        },
        {
            "key": "Estádio", "short": "MorumBIS & Gramado",
            "allocated": float(bud.get("Estádio", 54.0)),
            "approved": float(fin["approved_budget"].get("Estádio", 54.0)),
            "reference": 54.0, "min": 24.0, "max": 120.0,
            "status": status_label(estadio_ratio)[0], "tone": status_label(estadio_ratio)[1],
            "effect_text": f"Fator MorumBIS: {pitch_home_mod:+.1f} pts em casa • Valorização de shows {event_rev_mult:.2f}x.",
        },
        {
            "key": "Administrativo", "short": "Admin, Mkt & Compliance",
            "allocated": float(bud.get("Administrativo", 78.0)),
            "approved": float(fin["approved_budget"].get("Administrativo", 78.0)),
            "reference": 78.0, "min": 36.0, "max": 140.0,
            "status": status_label(admin_ratio)[0], "tone": status_label(admin_ratio)[1],
            "effect_text": f"Valorização comercial: {commercial_mult:.2f}x • Governança: {gov_monthly_delta:+.1f}/mês.",
        },
    ]

    return {
        "committed_payroll_yr": committed_yr,
        "folha_ratio": folha_ratio,
        "payroll_shortfall_pct": payroll_shortfall_pct,
        "salary_field_mod": round(salary_field_mod, 2),
        "oper_field_mod": oper_field_mod,
        "injury_mult": injury_mult,
        "recovery_bonus": recovery_bonus,
        "pitch_home_mod": pitch_home_mod,
        "event_rev_mult": event_rev_mult,
        "cotia_ovr_bonus": cotia_ovr_bonus,
        "commercial_mult": commercial_mult,
        "gov_monthly_delta": gov_monthly_delta,
        "social_monthly_delta": social_monthly_delta,
        "areas": areas,
    }


def budget_summary(state: dict) -> dict:
    fin = state["finance"]
    month = int(state["date"].split("-")[1])
    frac = max(1, month) / 12.0

    rec_total_plan = sum(fin["budget"].get(k, 0) for k in data.BUDGET_RUBRICS_REC)
    exp_total_plan = sum(fin["budget"].get(k, 0) for k in data.BUDGET_RUBRICS_DESP)
    exp_total_approved = sum(fin["approved_budget"].get(k, 0) for k in data.BUDGET_RUBRICS_DESP)
    rec_total_real = round(sum(fin["ytd_rev"].values()), 2)
    exp_total_real = round(sum(fin["ytd_exp"].values()), 2)

    expected_exp_ytd = max(1.0, exp_total_approved * frac)
    if exp_total_real == 0.0:
        desvio_pct = round(((exp_total_plan - exp_total_approved) / max(1.0, exp_total_approved)) * 100.0, 1)
    else:
        desvio_pct = round(((exp_total_real - expected_exp_ytd) / expected_exp_ytd) * 100.0, 1)
    tol = state["statute"]["tolerancia_orcamento_pct"]
    estourado = desvio_pct > tol and (month >= 3 or exp_total_real == 0.0)

    return {
        "year": fin["budget_year"],
        "rec_plan": round(rec_total_plan, 1),
        "exp_plan": round(exp_total_plan, 1),
        "exp_approved": round(exp_total_approved, 1),
        "rec_real": rec_total_real,
        "exp_real": exp_total_real,
        "net_real": round(rec_total_real - exp_total_real, 2),
        "desvio_pct": desvio_pct,
        "tolerancia_pct": tol,
        "estourado": estourado,
        "budget_hole": round(fin.get("budget_targets", {}).get("budget_hole", 0.0), 1),
        "rows_rev": [
            {"rubrica": k, "plan": fin["budget"].get(k, 0), "real": round(fin["ytd_rev"].get(k, 0.0), 2)}
            for k in data.BUDGET_RUBRICS_REC
        ],
        "rows_exp": [
            {
                "rubrica": k,
                "approved": fin["approved_budget"].get(k, 0),
                "plan": fin["budget"].get(k, 0),
                "real": round(fin["ytd_exp"].get(k, 0.0), 2),
            }
            for k in data.BUDGET_RUBRICS_DESP
        ],
    }


# ---------------------------------------------------------------- Antecipação de Recebíveis (FIDC)
def preview_fidc_anticipation(state: dict, receivable_id: int) -> dict | None:
    fin = state["finance"]
    rec = next((r for r in fin["receivables"] if r["id"] == receivable_id), None)
    if not rec:
        return None
    rate_m = fidc_discount_monthly_rate(fin["macro"])
    nominal = round(rec["monthly"] * rec["months"], 2)
    # Valor presente das parcelas futuras ao deságio mensal do FIDC
    pv = sum(rec["monthly"] / ((1.0 + rate_m) ** k) for k in range(1, rec["months"] + 1))
    net_cash = round(pv, 2)
    discount = round(nominal - net_cash, 2)
    return {
        "id": rec["id"], "desc": rec["desc"], "months": rec["months"],
        "nominal": nominal, "rate_monthly_pct": round(rate_m * 100.0, 2),
        "discount": discount, "net_cash": net_cash,
    }


def anticipate_receivable_fidc(state: dict, receivable_id: int) -> tuple[bool, str]:
    """Antecipa recebíveis futuros junto a FIDC/Banco pagando deságio de 1,5% a 2,2%/mês."""
    prev = preview_fidc_anticipation(state, receivable_id)
    if not prev:
        return False, "Recebível não encontrado."
    fin = state["finance"]
    fin["receivables"] = [r for r in fin["receivables"] if r["id"] != receivable_id]
    fin["cash"] = round(fin["cash"] + prev["net_cash"], 2)
    fin["dre_ytd"]["desagio_fidc"] = round(fin["dre_ytd"]["desagio_fidc"] + prev["discount"], 2)
    fin["cf_ytd"]["entradas_antecipacoes"] = round(fin["cf_ytd"]["entradas_antecipacoes"] + prev["net_cash"], 2)
    fin["ytd_exp"]["Financeiro (juros)"] = round(fin["ytd_exp"]["Financeiro (juros)"] + prev["discount"], 2)
    # Antecipar recebível resolve caixa hoje, mas desgasta levemente rating se virar rotina
    fin["macro"]["spread_risco_anual"] = round(min(8.5, fin["macro"]["spread_risco_anual"] + 0.15), 2)
    return True, (
        f"Antecipação via FIDC concluída ({prev['desc']}): +R$ {prev['net_cash']:.1f} mi no caixa "
        f"(nominal R$ {prev['nominal']:.1f} mi • deságio {prev['rate_monthly_pct']:.2f}%/mês = R$ {prev['discount']:.1f} mi na DRE)."
    )


# ---------------------------------------------------------------- Janela Orçamentária Anual (Arts. 129–132)
def build_next_year_budget_proposal(state: dict, custom_areas: dict | None = None, sales_target: float = 180.0) -> dict:
    fin = state["finance"]
    com_tot = commercial.commercial_annual_totals(state)
    cur_payroll_yr = round(_committed_payroll_monthly(state) * 12.0, 1)
    est_interest = round(monthly_debt_interest(fin) * 12.0, 1)
    st_yr = round((fin["socio_torcedor"]["membros"] * fin["socio_torcedor"]["ticket"] * 12.0) / 1_000_000.0 + 68.0, 1)

    prop = {
        "Direitos de TV": round((fin["base"]["tv_fixa"] + fin["base"]["tv_audiencia"]) * 12.0 + 38.0, 1),
        "Patrocínios e licenciamento": round(com_tot["shirt"] + fin["base"]["licenciamento"] * 12.0, 1),
        "Bilheteria e sócio-torcedor": st_yr,
        "Clube social": round(fin["base"]["social"] * fin.get("social_fee_index", 1.0) * 12.0, 1),
        "Estádio e eventos": round(com_tot["stadium"] + fin["base"]["outras"] * 12.0, 1),
        "Premiações": 35.0,  # projeta chegar às quartas de Copa do Brasil e Continental!
        "Venda de atletas": round(max(40.0, min(350.0, float(sales_target))), 1),
        "Folha do futebol": cur_payroll_yr,
        "Operação do futebol": float(fin["budget"].get("Operação do futebol", 96.0)),
        "Contratações": float(fin["budget"].get("Contratações", 60.0)),
        "Categorias de base": float(fin["budget"].get("Categorias de base", 60.0)),
        "Clube social (custeio)": float(fin["budget"].get("Clube social (custeio)", 90.0)),
        "Estádio": float(fin["budget"].get("Estádio", 54.0)),
        "Administrativo": float(fin["budget"].get("Administrativo", 78.0)),
        "Financeiro (juros)": est_interest,
    }
    if custom_areas:
        spec_map = {s["key"]: s for s in data.BUDGET_AREA_SPECS}
        for k, v in custom_areas.items():
            if k in spec_map:
                sp = spec_map[k]
                prop[k] = round(max(sp["min"], min(sp["max"], float(v))), 1)
    return prop


def open_annual_budget_window(state: dict) -> None:
    fin = state["finance"]
    target_year = state["season"] + 1
    bw = fin["budget_window"]
    if bw.get("target_year") == target_year and bw.get("status") in ("aberta", "aprovada", "rejeitada_reformular"):
        return
    draft = build_next_year_budget_proposal(state)
    fin["budget_window"] = {
        "open": True, "status": "aberta", "target_year": target_year, "draft": draft, "attempts": 0,
        "last_note": (
            f"Janela orçamentária de {target_year} aberta (Arts. 129–131)! Ajuste as dotações nominais e "
            f"submeta para parecer do CA e votação nominal do Conselho Deliberativo (260)."
        ),
    }


def submit_annual_budget_draft(state: dict, custom_areas: dict, sales_target: float) -> tuple[bool, list[str]]:
    fin = state["finance"]
    bw = fin["budget_window"]
    if not bw.get("open"):
        return False, ["A janela orçamentária anual está fechada (alterações apenas em Nov/Dez, Arts. 129–131)."]

    target_year = bw["target_year"]
    prop = build_next_year_budget_proposal(state, custom_areas=custom_areas, sales_target=sales_target)
    bw["draft"] = prop
    bw["attempts"] = bw.get("attempts", 0) + 1

    rec_tot = round(sum(prop[k] for k in data.BUDGET_RUBRICS_REC), 1)
    exp_tot = round(sum(prop[k] for k in data.BUDGET_RUBRICS_DESP), 1)
    projected_net = round(rec_tot - exp_tot, 1)

    ca_merit = 12.0 if projected_net >= 10 else (4.0 if projected_net >= -25 else -16.0)
    if prop["Venda de atletas"] > 260:
        ca_merit -= 10.0
    if prop["Administrativo"] < 65:
        ca_merit -= 6.0

    fw = {"base": 12, "tradicao": 4, "renovacao": 6, "anterior": 4, "oposicao": -4}
    if projected_net >= 15:
        fw["renovacao"] += 16; fw["oposicao"] += 10
    elif projected_net < -35:
        fw["renovacao"] -= 22; fw["oposicao"] -= 18
    if prop["Clube social (custeio)"] < 80:
        fw["tradicao"] -= 24; fw["anterior"] -= 12
    elif prop["Clube social (custeio)"] >= 95:
        fw["tradicao"] += 12
    if prop["Contratações"] >= 100:
        fw["base"] += 8; fw["renovacao"] -= 10

    ca_res = politics.simulate_ca_vote(
        state, f"Parecer Orçamentário {target_year} — Resultado prev. R$ {projected_net:+.1f} mi (Art. 130)",
        tech_merit=ca_merit,
    )
    notes = [
        f"Conselho de Administração (Art. 130): parecer {'FAVORÁVEL' if ca_res['approved'] else 'CONTRÁRIO'} "
        f"({ca_res['yes']} x {ca_res['no']})."
    ]
    cd_res = politics.simulate_cd_vote(
        state,
        f"Proposta Orçamentária {target_year} — Despesa R$ {exp_tot:.0f} mi / Resultado R$ {projected_net:+.0f} mi (Art. 131)",
        quorum_type="simples", faction_weights=fw, merit_bonus=(10.0 if ca_res["approved"] else -14.0),
    )

    if cd_res["approved"]:
        fin["next_budget"] = prop
        bw["open"] = False
        bw["status"] = "aprovada"
        bw["last_note"] = f"Orçamento {target_year} APROVADO no CD ({cd_res['yes']} x {cd_res['no']})! Vigorará a partir de 01/01/{target_year}."
        notes.append(bw["last_note"])
        return True, notes

    bw["status"] = "rejeitada_reformular"
    bw["last_note"] = (
        f"Orçamento {target_year} REJEITADO no CD ({cd_res['yes']} x {cd_res['no']}). "
        "Pelo Art. 132, reformule as barrinhas e submeta novamente!"
    )
    notes.append(bw["last_note"])
    state["politics"]["impeachment_risk"] = min(100, state["politics"]["impeachment_risk"] + 8)
    return False, notes


# ---------------------------------------------------------------- Fechamento Mensal (DRE + FC_t + ILC + 3 Cestas)
def process_month_close(state: dict) -> dict:
    """Processa o fechamento mensal em Regime de Competência (DRE) E Regime de Caixa (FC_t)."""
    fin = state["finance"]
    pol = state["politics"]
    met = state["metrics"]
    dre = fin["dre_ytd"]
    cf = fin["cf_ytd"]
    eff = budget_area_effects(state)

    exec_by_role = {e["role"]: e for e in pol["executives"]}
    cfo_exec = 1.0 - ((exec_by_role["financas"]["skill"] - 65) * 0.003 if "financas" in exec_by_role else -0.03)

    # 1. RECEITAS RECORRENTES (Competência)
    st_info = fin["socio_torcedor"]
    delta_st = int((met["torcida"] - 54) * 35 * eff["commercial_mult"])
    st_info["membros"] = max(35000, min(160000, st_info["membros"] + delta_st))
    r_st = round((st_info["membros"] * st_info["ticket"]) / 1_000_000.0, 2)

    com_m = commercial.commercial_monthly_revenues(state)
    base = fin["base"]
    aud_mult = 0.85 + (met["torcida"] / 100.0) * 0.30
    r_tv = round(base["tv_fixa"] + base["tv_audiencia"] * aud_mult, 2)
    r_pat = round(com_m["shirt"] + base["licenciamento"] * eff["commercial_mult"], 2)
    r_soc = round(base["social"] * fin.get("social_fee_index", 1.0) * (0.88 + 0.12 * (fin["budget"]["Clube social (custeio)"] / 90.0)), 2)
    r_est = round(com_m["stadium"] + base["outras"] * eff["event_rev_mult"], 2)
    # Lei de Incentivo ao Esporte para Cotia só entra com CND válida!
    r_incentivo = round(base["lei_incentivo"], 2) if fin.get("cnd_valid", True) else 0.0

    # Retenção na fonte por bancos (se o clube estiver em inadimplência bancária)
    garnish_pct = fin.get("source_garnishment_pct", 0.0)
    garnished = round((r_tv + r_pat) * garnish_pct, 2)
    if garnished > 0:
        abate = min(fin["debt"]["bancaria"]["saldo"], garnished)
        fin["debt"]["bancaria"]["saldo"] = round(fin["debt"]["bancaria"]["saldo"] - abate, 2)

    # Recebimento de Contas a Receber (apenas CAIXA; já entrou na DRE no ato da venda!)
    r_receiv_cash = 0.0
    kept_rec = []
    for rec in fin["receivables"]:
        r_receiv_cash += rec["monthly"]
        rec["months"] -= 1
        if rec["months"] > 0:
            kept_rec.append(rec)
    fin["receivables"] = kept_rec
    r_receiv_cash = round(r_receiv_cash, 2)

    dre_rev_m = round(r_tv + r_pat + r_st + r_soc + r_est + r_incentivo, 2)
    cf_in_m = round(dre_rev_m - garnished + r_receiv_cash, 2)

    dre["tv_recorrente"] = round(dre["tv_recorrente"] + r_tv, 2)
    dre["socio_torcedor"] = round(dre["socio_torcedor"] + r_st, 2)
    dre["patrocinios_comercial"] = round(dre["patrocinios_comercial"] + r_pat + r_est, 2)
    dre["clube_social_rec"] = round(dre["clube_social_rec"] + r_soc, 2)
    dre["lei_incentivo"] = round(dre["lei_incentivo"] + r_incentivo, 2)

    cf["entradas_recorrentes"] = round(cf["entradas_recorrentes"] + max(0.0, dre_rev_m - garnished), 2)
    cf["entradas_recebiveis"] = round(cf["entradas_recebiveis"] + r_receiv_cash, 2)

    fin["ytd_rev"]["Direitos de TV"] = round(fin["ytd_rev"]["Direitos de TV"] + r_tv, 2)
    fin["ytd_rev"]["Patrocínios e licenciamento"] = round(fin["ytd_rev"]["Patrocínios e licenciamento"] + r_pat, 2)
    fin["ytd_rev"]["Bilheteria e sócio-torcedor"] = round(fin["ytd_rev"]["Bilheteria e sócio-torcedor"] + r_st, 2)
    fin["ytd_rev"]["Clube social"] = round(fin["ytd_rev"]["Clube social"] + r_soc, 2)
    fin["ytd_rev"]["Estádio e eventos"] = round(fin["ytd_rev"]["Estádio e eventos"] + r_est + r_incentivo, 2)

    # 2. DESPESAS OPERACIONAIS (Competência vs. Caixa)
    pb = payroll_breakdown_monthly(state)
    committed_folha = pb["total"]
    alloc_folha_m = round(fin["budget"]["Folha do futebol"] / 12.0, 2)
    paid_folha = min(committed_folha, alloc_folha_m)
    unpaid_folha = round(max(0.0, committed_folha - paid_folha), 2)
    # Bichos por sequência de vitórias
    streak = state["football"].get("streak", 0)
    bicho = round(min(1.8, max(0.0, streak * 0.35)), 2) if unpaid_folha == 0 else 0.0

    scout_staff = state["football"].get("scout", {}).get("staff")
    if scout_staff:
        scout_sal = round(sum(float(m.get("salary", 0.0)) for m in scout_staff), 2)
    else:
        scout_sal = state["football"]["scout"]["chief"]["salary"]
    dm_sal = float((state["football"].get("medical") or {}).get("chief", {}).get("salary", 0.06))
    c_oper = round(fin["budget"]["Operação do futebol"] / 12.0 + scout_sal + dm_sal, 2)
    c_base = round(fin["budget"]["Categorias de base"] / 12.0, 2)
    c_social = round(fin["budget"]["Clube social (custeio)"] / 12.0, 2)
    infra_assets = (state.get("infrastructure") or {}).get("assets", {})
    infra_maint_delta = round(max(-1.0, sum(float(a.get("monthly_maint", 0.0)) for a in infra_assets.values()) - 8.7), 2) if infra_assets else 0.0
    c_estadio = round(max(1.5, fin["budget"]["Estádio"] / 12.0 + infra_maint_delta), 2)
    exec_sal = sum(e["salary"] for e in pol["executives"])
    indep_sal = sum(m.get("remuneracao", 0.0) for m in pol["ca_members"] if m.get("independente"))
    cab_mc = float(fin.get("cabinet_monthly_cost_delta", 0.0))
    c_admin = round(max(1.5, (fin["budget"]["Administrativo"] / 12.0 + exec_sal + indep_sal) * cfo_exec + cab_mc), 2)

    # Parcelas a pagar de compras de atletas e comissões (SAÍDA DE CAIXA, não nova despesa de compra na DRE!)
    pay_cash = 0.0
    kept_pay = []
    for pay in fin.get("payables", []):
        pay_cash += pay["monthly"]
        pay["months"] -= 1
        if pay["months"] > 0:
            kept_pay.append(pay)
    fin["payables"] = kept_pay
    pay_cash = round(pay_cash, 2)

    # Despesas NÃO-CAIXA (DRE apenas!): Amortização Linear do Intangível + Depreciação do Imobilizado
    amort_atletas = 0.0
    for p in state["football"]["squad"]:
        bv = p.get("book_value", 0.0)
        am = min(bv, p.get("monthly_amort", 0.0))
        if am > 0:
            p["book_value"] = round(bv - am, 2)
            amort_atletas += am
    amort_atletas = round(amort_atletas, 2)

    dep_imob = 0.0
    for im in fin["imobilizado"].values():
        dp = min(im["valor"], im["dep_mensal"])
        im["valor"] = round(im["valor"] - dp, 2)
        dep_imob += dp
    dep_imob = round(dep_imob, 2)

    # 3. SERVIÇO DAS 3 CESTAS DE DÍVIDA (fonte única: basket_monthly_rate)
    j_banc = monthly_bank_interest(fin)
    j_oper = round(fin["debt"]["operacional"]["saldo"] * basket_monthly_rate(fin, "operacional"), 2)
    j_fisc = round(fin["debt"]["fiscal"]["saldo"] * basket_monthly_rate(fin, "fiscal"), 2)
    juros_total = round(j_banc + j_oper + j_fisc, 2)

    am_b = min(fin["debt"]["bancaria"]["saldo"], fin["debt"]["bancaria"]["amort"])
    am_o = min(fin["debt"]["operacional"]["saldo"], fin["debt"]["operacional"]["amort"])
    am_f = min(fin["debt"]["fiscal"]["saldo"], fin["debt"]["fiscal"]["amort"])
    extra_rem = float(fin.get("extra_debt_amort_monthly", 0.0))
    am_extra = 0.0
    for k in ("bancaria", "operacional", "fiscal"):
        if extra_rem > 0 and fin["debt"][k]["saldo"] > 0:
            ex = min(fin["debt"][k]["saldo"], extra_rem)
            fin["debt"][k]["saldo"] = round(fin["debt"][k]["saldo"] - ex, 2)
            am_extra += ex
            extra_rem -= ex

    for k, am in (("bancaria", am_b), ("operacional", am_o), ("fiscal", am_f)):
        fin["debt"][k]["saldo"] = round(max(0.0, fin["debt"][k]["saldo"] - am), 2)
    amort_divida = round(am_b + am_o + am_f + am_extra, 2)
    servico_divida = round(juros_total + amort_divida, 2)

    # Registra na DRE (Regime de Competência — folha inteira incorrida + não-caixa + juros!)
    dre["folha_clt"] = round(dre["folha_clt"] + pb["clt"], 2)
    dre["folha_encargos"] = round(dre["folha_encargos"] + pb["encargos"], 2)
    dre["folha_imagem"] = round(dre["folha_imagem"] + pb["imagem"], 2)
    dre["bichos_premiacoes"] = round(dre["bichos_premiacoes"] + bicho, 2)
    dre["operacao_futebol"] = round(dre["operacao_futebol"] + c_oper, 2)
    dre["cotia_base"] = round(dre["cotia_base"] + c_base, 2)
    dre["clube_social_desp"] = round(dre["clube_social_desp"] + c_social, 2)
    dre["estadio_desp"] = round(dre["estadio_desp"] + c_estadio, 2)
    dre["admin_compliance"] = round(dre["admin_compliance"] + c_admin, 2)
    dre["amortizacao_atletas"] = round(dre["amortizacao_atletas"] + amort_atletas, 2)
    dre["depreciacao_imobilizado"] = round(dre["depreciacao_imobilizado"] + dep_imob, 2)
    dre["juros_bancarios"] = round(dre["juros_bancarios"] + j_banc, 2)
    dre["juros_operacionais"] = round(dre["juros_operacionais"] + j_oper, 2)
    dre["juros_fiscais"] = round(dre["juros_fiscais"] + j_fisc, 2)

    dre_exp_m = round(
        committed_folha + bicho + c_oper + c_base + c_social + c_estadio + c_admin
        + amort_atletas + dep_imob + juros_total, 2
    )

    # Registra na Execução Orçamentária YTD
    fin["ytd_exp"]["Folha do futebol"] = round(fin["ytd_exp"]["Folha do futebol"] + paid_folha + bicho, 2)
    fin["ytd_exp"]["Operação do futebol"] = round(fin["ytd_exp"]["Operação do futebol"] + c_oper, 2)
    fin["ytd_exp"]["Categorias de base"] = round(fin["ytd_exp"]["Categorias de base"] + c_base, 2)
    fin["ytd_exp"]["Clube social (custeio)"] = round(fin["ytd_exp"]["Clube social (custeio)"] + c_social, 2)
    fin["ytd_exp"]["Estádio"] = round(fin["ytd_exp"]["Estádio"] + c_estadio, 2)
    fin["ytd_exp"]["Administrativo"] = round(fin["ytd_exp"]["Administrativo"] + c_admin, 2)
    fin["ytd_exp"]["Financeiro (juros)"] = round(fin["ytd_exp"]["Financeiro (juros)"] + juros_total, 2)

    # Registra no Fluxo de Caixa (FC_t — fórmula exata!)
    saidas_folha = round(paid_folha + bicho, 2)
    saidas_oper = round(c_oper + c_base + c_social + c_estadio + c_admin, 2)
    cf["saidas_folha_encargos"] = round(cf["saidas_folha_encargos"] + saidas_folha, 2)
    cf["saidas_operacional"] = round(cf["saidas_operacional"] + saidas_oper, 2)
    cf["saidas_parcelas_compras"] = round(cf["saidas_parcelas_compras"] + pay_cash, 2)
    cf["saidas_servico_divida"] = round(cf["saidas_servico_divida"] + servico_divida, 2)

    cf_out_m = round(saidas_folha + saidas_oper + pay_cash + servico_divida, 2)
    fc_t = round(cf_in_m - cf_out_m, 2)
    fin["cash"] = round(fin["cash"] + fc_t, 2)

    # Efeitos mensais de governança e clube social
    met["governanca"] = max(5, min(100, round(met["governanca"] + eff["gov_monthly_delta"])))
    met["associados"] = max(5, min(100, round(met["associados"] + eff["social_monthly_delta"])))

    # 4. TRATAMENTO DE INSUFICIÊNCIA DE CAIXA E AS 3 CESTAS DE RISCO
    alerts = []
    if unpaid_folha > 0.2:
        fin["debt"]["operacional"]["saldo"] = round(fin["debt"]["operacional"]["saldo"] + unpaid_folha, 2)
        fin["unpaid_salary_balance"] = round(fin["unpaid_salary_balance"] + unpaid_folha, 2)
        fin["salary_delay_months"] = min(6, fin["salary_delay_months"] + 1)
        fin["cnrd_cases"] += 1
        alerts.append(f"ATRASO DE DIREITOS DE IMAGEM (dotação insuficiente): +R$ {unpaid_folha:.1f} mi na Cesta Operacional.")

    if fin["cash"] < 0:
        shortfall = abs(fin["cash"])
        fin["cash"] = 0.0
        # Falta de caixa estoura nas 3 cestas: 55% rotativo bancário caro, 35% atraso de imagem/operacional, 10% parcela fiscal atrasada!
        fin["debt"]["bancaria"]["saldo"] = round(fin["debt"]["bancaria"]["saldo"] + shortfall * 0.55, 2)
        fin["debt"]["operacional"]["saldo"] = round(fin["debt"]["operacional"]["saldo"] + shortfall * 0.35, 2)
        fin["unpaid_salary_balance"] = round(fin["unpaid_salary_balance"] + shortfall * 0.35, 2)
        fin["debt"]["fiscal"]["saldo"] = round(fin["debt"]["fiscal"]["saldo"] + shortfall * 0.10, 2)

        fin["salary_delay_months"] = min(6, fin["salary_delay_months"] + 1)
        fin["macro"]["spread_risco_anual"] = round(min(8.5, fin["macro"]["spread_risco_anual"] + 0.45), 2)
        fin["source_garnishment_pct"] = round(min(0.18, fin.get("source_garnishment_pct", 0.0) + 0.05), 2)
        met["governanca"] = max(5, met["governanca"] - 4)
        for p in state["football"]["squad"]:
            p["morale"] = max(15, p["morale"] - 7)

        # Risco fiscal PROFUT: se o rombo mensal foi relevante (>R$ 10 mi), atrasa parcela fiscal
        if shortfall >= 10.0:
            fin["fiscal_missed_installments"] += 1
            if fin["fiscal_missed_installments"] >= 3 and fin.get("cnd_valid", True):
                fin["cnd_valid"] = False
                # Multa de rescisão do parcelamento fiscal (+8% no saldo)
                fin["debt"]["fiscal"]["saldo"] = round(fin["debt"]["fiscal"]["saldo"] * 1.08, 2)
                alerts.append(
                    "COLAPSO FISCAL (PROFUT): 3 parcelas em atraso! Clube PERDEU a CND, sofreu multa fiscal "
                    "e teve bloqueada a Lei de Incentivo ao Esporte de Cotia!"
                )
        # Risco CNRD / Transfer Ban FIFA
        if fin["salary_delay_months"] >= 2:
            fin["cnrd_cases"] += 1
        if (fin["salary_delay_months"] >= 3 or fin["cnrd_cases"] >= 3) and not fin.get("transfer_ban"):
            fin["transfer_ban"] = True
            alerts.append("TRANSFER BAN NA FIFA / CNRD: novas contratações bloqueadas até quitação do passivo operacional!")

        alerts.append(
            f"ASFIXIA DE LIQUIDEZ: déficit de caixa de R$ {shortfall:.1f} mi rolado em bancos (spread {fin['macro']['spread_risco_anual']:.2f}%) "
            f"e direitos de imagem ({fin['salary_delay_months']}m atraso)."
        )
    else:
        # Caixa positivo permite reduzir atraso e melhorar rating gradualmente!
        if unpaid_folha == 0 and fin["salary_delay_months"] > 0 and fin["cash"] >= 12.0:
            fin["salary_delay_months"] = max(0, fin["salary_delay_months"] - 1)
            fin["unpaid_salary_balance"] = round(max(0.0, fin["unpaid_salary_balance"] - 8.0), 2)
        if fin["cash"] >= 18.0 and fin["salary_delay_months"] == 0:
            fin["source_garnishment_pct"] = round(max(0.0, fin.get("source_garnishment_pct", 0.0) - 0.05), 2)
            # Melhora de rating de crédito (reduz spread até 4,0% a.a.)
            if met["governanca"] >= 62:
                fin["macro"]["spread_risco_anual"] = round(max(4.0, fin["macro"]["spread_risco_anual"] - 0.15), 2)

    # 5. AVALIAÇÃO DO ÍNDICE DE LIQUIDEZ CORRENTE (ILC < 0,40 -> CRISE!)
    ilc_info = compute_ilc(fin)
    fin["ilc_crisis_active"] = ilc_info["crisis"]
    if ilc_info["crisis"]:
        fin["macro"]["spread_risco_anual"] = round(min(8.5, fin["macro"]["spread_risco_anual"] + 0.20), 2)
        met["torcida"] = max(5, met["torcida"] - 2)
        alerts.append(
            f"CRISE DE LIQUIDEZ (ILC = {ilc_info['ilc']:.2f} < 0,40): imprensa noticia aperto de caixa; "
            "rendimento em campo e rating bancário sofrem penalidade!"
        )

    month_label = state["date"][:7]
    entry = {
        "month": month_label,
        "dre_rev": dre_rev_m,
        "dre_exp": dre_exp_m,
        "dre_net": round(dre_rev_m - dre_exp_m, 2),
        "cf_in": cf_in_m,
        "cf_out": cf_out_m,
        "cf_net": fc_t,
        "cash": fin["cash"],
        "debt": total_debt(fin),
        "ilc": ilc_info["ilc"],
    }
    fin["monthly_history"].append(entry)
    fin["monthly_history"] = fin["monthly_history"][-18:]

    bsum = budget_summary(state)
    cf_note = f"Balancete mensal regular (ILC {ilc_info['ilc']:.2f})."
    if not fin["cnd_valid"]:
        cf_note = "CRÍTICO (Conselho Fiscal): Clube sem CND e excluído de parcelamento fiscal!"
        pol["cf_alert_level"] = min(100, pol["cf_alert_level"] + 20)
    elif fin["transfer_ban"] or fin["salary_delay_months"] >= 2:
        cf_note = f"ALERTA (Conselho Fiscal): {fin['salary_delay_months']}m de atraso salarial / {fin['cnrd_cases']} ações CNRD."
        pol["cf_alert_level"] = min(100, pol["cf_alert_level"] + 15)
    elif ilc_info["crisis"] or bsum["estourado"]:
        cf_note = f"ALERTA (Conselho Fiscal): ILC crítico ({ilc_info['ilc']:.2f}) ou desvio orçamentário +{bsum['desvio_pct']:.1f}%."
        pol["cf_alert_level"] = min(100, pol["cf_alert_level"] + 10)
    else:
        pol["cf_alert_level"] = max(0, pol["cf_alert_level"] - 5)

    return {"entry": entry, "alerts": alerts, "cf_note": cf_note, "ilc": ilc_info}
