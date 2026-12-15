"""Simulação contábil, econômica e institucional do São Paulo FC (v8.0).

Implementa:
- Separação rigorosa entre Regime de Competência (DRE) e Fluxo de Caixa Livre (FC_t);
- Balanço Patrimonial completo + Histórico Financeiro Plurianual imutável (`financial_history[year]`);
- 3 Cestas de Passivos com inércia realista (~R$ 985 mi iniciais, juros compostos + amortização pesada);
- Custos estruturais completos da Série A: CLT (60%) + Encargos Patronais completos (46% sobre CLT)
  + Direitos de Imagem PJ (40%) + Staff fixo + Manutenção pesada MorumBIS/CT/Cotia/Clube Social
  + Logística de viagens + Indexação anual pelo IPCA;
- Orçamento anual com Negociação de Metas Esportivas com o Treinador e Premiações líquidas de Bicho (25%–40%);
- Destravamento de investimentos legítimos via Suplementação Orçamentária com Superávit de Caixa Livre (Art. 106 §3º).
"""

from copy import deepcopy
from . import data, commercial, politics, competition_prizes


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
    """Taxa de deságio mensal (1,55% a 2,25% a.m.) para antecipação de recebíveis via FIDC."""
    sp = macro["spread_risco_anual"]
    rate = 0.0155 + max(0.0, (sp - 4.0) / 4.0) * 0.007
    return round(min(0.0225, max(0.0155, rate)), 4)


def _build_2026_audited_snapshot() -> dict:
    """Snapshot auditado de 31/12/2026 (pré-mandato) para alimentar o Histórico Plurianual desde o Dia 1."""
    dre_lines = {
        "tv_recorrente": 196.0, "tv_performance": 31.0,
        "matchday_bruto": 98.0, "matchday_custos": 40.0, "matchday_liquido": 58.0,
        "socio_torcedor": 37.5, "patrocinios_comercial": 176.0, "clube_social_rec": 76.5, "lei_incentivo": 16.0,
        "premiacoes": 38.0, "shows_eventos": 24.0,
        "venda_atletas_bruta": 182.0, "venda_atletas_custo_contabil": 24.0, "venda_atletas_lucro": 136.0,
        "folha_clt": 124.0, "folha_encargos": 57.0, "folha_imagem": 82.5, "bichos_premiacoes": 14.5,
        "operacao_futebol": 122.0, "cotia_base": 62.0, "intermediacao_comissoes": 28.0,
        "clube_social_desp": 94.0, "estadio_desp": 64.0, "admin_compliance": 82.0,
        "amortizacao_atletas": 41.0, "depreciacao_imobilizado": 19.8,
        "juros_bancarios": 81.0, "juros_operacionais": 23.5, "juros_fiscais": 24.2, "desagio_fidc": 14.5,
    }
    cf_lines = {
        "entradas_recorrentes": 591.0, "entradas_premiacoes": 38.0, "entradas_vendas_vista": 74.0,
        "entradas_recebiveis": 88.0, "entradas_antecipacoes": 65.0,
        "saidas_folha_encargos": 278.0, "saidas_operacional": 452.0,
        "saidas_parcelas_compras": 64.0, "saidas_servico_divida": 248.0,
    }
    return {
        "year": 2026,
        "immutable": True,
        "closed_at": "2026-12-31",
        "kpis": {
            "cash": 32.0,
            "gross_debt": 985.0,
            "net_debt": 953.0,
            "ilc": 0.45,
            "annual_payroll": 263.5,
            "rc": 61.2,
            "confianca": 48.0,
            "relevancia": 88.0,
            "rec_recorrente": 591.0,
            "rec_nao_recorrente": 198.0,
            "rec_total": 789.0,
            "desp_operacional_caixa": 730.0,
            "ebitda": 59.0,
            "nao_caixa": 60.8,
            "resultado_financeiro": -143.2,
            "resultado_contabil": -145.0,
            "cf_in": 856.0,
            "cf_out": 1042.0,
            "cf_net": -186.0,
        },
        "balance_sheet": {
            "ativo_circulante": 152.0, "caixa": 32.0, "recebiveis_cp": 120.0,
            "ativo_nao_circulante": 932.0, "recebiveis_lp": 0.0, "intangivel_elenco": 142.0,
            "imobilizado_total": 790.0,
            "imobilizado_itens": [
                {"label": "Estádio Cícero Pompeu de Toledo (MorumBIS)", "valor": 580.0},
                {"label": "CT da Barra Funda (REFFIS Plus)", "valor": 115.0},
                {"label": "CFA Presidente Laudo Natel (Cotia)", "valor": 95.0},
            ],
            "ativo_total": 1084.0,
            "passivo_circulante": 554.7, "passivo_nao_circulante": 493.7,
            "bancaria_cp": 313.2, "bancaria_lp": 121.8, "operacional": 320.0, "fiscal": 230.0,
            "parcelas_pagar": 63.4, "passivo_total": 1048.4, "patrimonio_liquido": 35.6,
        },
        "dre_summary": {
            "lines": dre_lines,
            "rec_recorrente": 591.0, "rec_nao_recorrente": 198.0, "rec_total": 789.0,
            "folha_total": 278.0, "desp_operacional_caixa": 730.0, "ebitda": 59.0,
            "nao_caixa": 60.8, "ebit": -1.8, "resultado_financeiro": -143.2,
            "resultado_contabil": -145.0,
            "cf_in": 856.0, "cf_out": 1042.0, "cf_net": -186.0, "cf_lines": cf_lines,
        },
        "audit": {
            "auditoria": "Com ressalvas",
            "cf_parecer": "Com ressalvas",
            "ca_parecer": "Favorável com recomendações",
        },
    }


# ---------------------------------------------------------------- Inicialização Financeira v8.0
def create_initial_finance() -> dict:
    snap_2026 = _build_2026_audited_snapshot()
    fin = {
        "cash": 32.0,
        "cost_inflation_index": 1.0,     # corrige custos estruturais anualmente pelo IPCA
        "staff_support_monthly": 3.80,   # comissão auxiliar, apoio técnico, performance e staff fixo (R$ mi/mês)
        "macro": {
            "selic_anual": 13.25,
            "ipca_anual": 4.60,
            "spread_risco_anual": 5.80,  # 4,0% a 8,5% a.a. conforme rating
        },
        # 3 Cestas de Dívida calibradas ao passivo real do SPFC (Total R$ 985 mi; juros ~R$ 11,05 mi/mês = R$ 132,6 mi/ano)
        "debt": {
            "bancaria": {
                "label": "1. Bancária e FIDCs (Curto Prazo)",
                "saldo": 435.0,
                "curto_prazo_pct": 0.72,
                "amort": 2.6,
                "desc": "FIDC SPFC e capital de giro. Custo = CDI + Spread + encargos bancários (~21,1% a.a.). Inadimplência gera retenção na fonte.",
            },
            "operacional": {
                "label": "2. Operacional, Trabalhista & Agentes",
                "saldo": 320.0,
                "amort": 1.8,
                "desc": "Direitos de imagem, clubes, luvas, agentes e acordos trabalhistas. Correção = IPCA + 0,24%/mês (~7,7% a.a.). Atrasos geram CNRD e Transfer Ban.",
            },
            "fiscal": {
                "label": "3. Fiscal e Parcelamentos (PROFUT/PGFN)",
                "saldo": 230.0,
                "amort": 1.0,
                "selic_factor": 0.85,
                "desc": "Tributos federais e FGTS em 120–240 meses (85% da Selic efetiva ~11,2% a.a.). 3 atrasos cancelam a CND e bloqueiam a Lei de Incentivo.",
            },
        },
        # Contas a Receber (parcelas futuras de vendas e TV — elegíveis para antecipação FIDC)
        "receivables": [
            {"id": 1, "desc": "Parcelas venda de atletas (exterior 2025/26)", "kind": "venda", "monthly": 7.2, "months": 10},
            {"id": 2, "desc": "Recebíveis comerciais / TV contratada", "kind": "tv", "monthly": 4.2, "months": 10},
        ],
        "next_receivable_id": 3,
        # Parcelas futuras a pagar de compras de atletas e comissões de agentes
        "payables": [
            {"id": 1, "desc": "Parcelas de compras de elenco anterior", "kind": "compra", "monthly": 4.6, "months": 12},
            {"id": 2, "desc": "Comissões parceladas de intermediação", "kind": "comissao", "monthly": 1.5, "months": 10},
        ],
        "next_payable_id": 3,
        # Ativo Imobilizado (não vendável livremente sem quórum qualificado do CD — Art. 58 'k')
        "imobilizado": {
            "morumbis": {"label": "Estádio Cícero Pompeu de Toledo (MorumBIS)", "valor": 580.0, "dep_mensal": 1.15},
            "ct_barra_funda": {"label": "CT da Barra Funda (REFFIS Plus)", "valor": 115.0, "dep_mensal": 0.32},
            "cfa_cotia": {"label": "CFA Presidente Laudo Natel (Cotia)", "valor": 95.0, "dep_mensal": 0.28},
        },
        # Receitas-base não-comerciais (TV fixa + audiência; cota performance paga em Dezembro!)
        "base": {
            "tv_fixa": 16.3,
            "tv_audiencia": 4.0,
            "licenciamento": 3.0,
            "social": 6.5,            # R$ 78 mi/ano vs custeio social R$ 96 mi/ano -> dreno estrutural!
            "lei_incentivo": 1.4,     # Lei de Incentivo ao Esporte p/ Cotia (exige CND válida!)
            "outras": 0.9,
        },
        "socio_torcedor": {"membros": 72000, "ticket": 45.0},
        "social_fee_index": 1.0,
        # Orçamento vigente e janela anual (Arts. 129–132)
        "budget": deepcopy(data.BUDGET_2027),
        "approved_budget": deepcopy(data.BUDGET_2027),
        "budget_year": data.FIRST_SEASON,
        "budget_targets": {
            "paulistao_target": "semi",
            "brasileirao_target": "g6",
            "brasileirao_max_pos": 6,
            "copa_brasil_target": "quartas",
            "copa_brasil_min_stage": 2,
            "continental_target": "quartas",
            "continental_min_stage": 1,
            "expected_bicho_mi": 15.2,
            "budget_hole": 0.0,
        },
        "budget_window": {
            "open": False,
            "status": "fechada",
            "target_year": data.FIRST_SEASON + 1,
            "draft": None,
            "sporting_targets": None,
            "attempts": 0,
            "last_note": "Orçamento de 2027 em vigor. Alterações nominais e negociação de metas abrem em Nov/Dez (Arts. 129–131).",
        },
        # Execução Orçamentária (YTD)
        "ytd_rev": {k: 0.0 for k in data.BUDGET_RUBRICS_REC},
        "ytd_exp": {k: 0.0 for k in data.BUDGET_RUBRICS_DESP},
        "dre_ytd": _empty_dre(),
        "cf_ytd": _empty_cf(),
        "monthly_history": [],
        # Histórico Financeiro Plurianual Imutável (v8.0)
        "financial_history": {
            "2026": snap_2026,
        },
        "last_year_result": {
            "year": 2026, "rev": 789.0, "exp": 934.0, "net": -145.0, "debt": 985.0,
            "auditoria": "Com ressalvas", "cf_parecer": "Com ressalvas",
            "ca_parecer": "Favorável com recomendações", "voted": False,
        },
        # Indicadores de risco / compliance / crises
        "salary_delay_months": 0,
        "unpaid_salary_balance": 25.0,
        "cnrd_cases": 0,
        "transfer_ban": False,
        "fiscal_missed_installments": 0,
        "cnd_valid": True,
        "source_garnishment_pct": 0.0,
        "extra_debt_amort_monthly": 0.0,
        "renegotiated_year": 0,
        "ilc_crisis_active": False,
    }
    return fin


def _empty_dre() -> dict:
    return {
        "tv_recorrente": 0.0,
        "tv_performance": 0.0,
        "matchday_bruto": 0.0,
        "matchday_custos": 0.0,
        "matchday_liquido": 0.0,
        "socio_torcedor": 0.0,
        "patrocinios_comercial": 0.0,
        "clube_social_rec": 0.0,
        "lei_incentivo": 0.0,
        "premiacoes": 0.0,
        "shows_eventos": 0.0,
        "venda_atletas_bruta": 0.0,
        "venda_atletas_custo_contabil": 0.0,
        "venda_atletas_lucro": 0.0,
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
        "amortizacao_atletas": 0.0,
        "depreciacao_imobilizado": 0.0,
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
    """Fonte única de verdade para a taxa mensal efetiva de cada cesta de dívida (com encargos reais de mercado)."""
    macro = fin["macro"]
    if key == "bancaria":
        # CDI + Spread dinâmico + 0,12%/mês de encargos bancários/IOF/estruturação FIDC
        return (1.0 + cdi_monthly_rate(macro) + spread_monthly_rate(macro) + 0.0012) - 1.0
    if key == "operacional":
        # Parcelamentos trabalhistas/clubes/agentes/imagem corrigidos por IPCA + 0,24% a.m.
        return ipca_monthly_rate(macro) + 0.0024
    # Fiscal (PROFUT / PGFN / PERSE): 85% da Selic efetiva (ou 68% sob TEF/SAF)
    factor = fin["debt"]["fiscal"].get("selic_factor", 0.85)
    return cdi_monthly_rate(macro) * factor


def monthly_bank_interest(fin: dict) -> float:
    """J_t bancário mensal efetivo."""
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
    """Decompõe a folha realista da Série A:
       CLT (60%) + Encargos Patronais completos (~46% sobre CLT: INSS, FGTS, 13º, Férias+1/3)
       + Direitos de Imagem PJ (40%) + Comissão Técnica + Staff de apoio + Parcela retida de emprestados.
    """
    fb = state["football"]
    fin = state["finance"]
    base_players_m = sum(p["salary"] for p in fb["squad"]) / 1000.0
    # Parcela salarial não coberta de atletas emprestados a outros clubes
    retained_loans_m = sum(
        (lp["salary"] * max(0.0, 1.0 - float(lp.get("salary_cov_pct", 90)) / 100.0))
        for lp in fb.get("loaned_out", [])
    ) / 1000.0
    coach_m = float(fb["coach"]["salary"])
    staff_m = float(fin.get("staff_support_monthly", 3.80))
    total_base = base_players_m + retained_loans_m + coach_m + staff_m

    clt = round(total_base * 0.60, 2)
    encargos = round(clt * 0.46, 2)
    imagem = round(total_base * 0.40, 2)
    total = round(clt + encargos + imagem, 2)
    return {
        "clt": clt,
        "encargos": encargos,
        "imagem": imagem,
        "staff_support": round(staff_m, 2),
        "retained_loans": round(retained_loans_m, 2),
        "total": total,
    }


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


# ---------------------------------------------------------------- Efeitos das áreas orçamentárias (indexados pelo IPCA)
def budget_area_effects(state: dict, budget_override: dict | None = None) -> dict:
    fin = state["finance"]
    bud = budget_override if budget_override is not None else fin["budget"]
    infl = float(fin.get("cost_inflation_index", 1.0))

    committed_yr = round(_committed_payroll_monthly(state) * 12.0, 1)
    folha_alloc = float(bud.get("Folha do futebol", 275.0))
    folha_ratio = round(folha_alloc / max(1.0, committed_yr), 3)
    payroll_shortfall_pct = round(max(0.0, (1.0 - folha_ratio) * 100.0), 1)
    payroll_bonus_pct = round(max(0.0, min(15.0, (folha_ratio - 1.0) * 100.0)), 1)

    ref_oper = round(114.0 * infl, 1)
    ref_base = round(64.0 * infl, 1)
    ref_social = round(96.0 * infl, 1)
    ref_estadio = round(66.0 * infl, 1)
    ref_admin = round(84.0 * infl, 1)

    oper_ratio = round(float(bud.get("Operação do futebol", ref_oper)) / max(1.0, ref_oper), 3)
    base_ratio = round(float(bud.get("Categorias de base", ref_base)) / max(1.0, ref_base), 3)
    social_ratio = round(float(bud.get("Clube social (custeio)", ref_social)) / max(1.0, ref_social), 3)
    estadio_ratio = round(float(bud.get("Estádio", ref_estadio)) / max(1.0, ref_estadio), 3)
    admin_ratio = round(float(bud.get("Administrativo", ref_admin)) / max(1.0, ref_admin), 3)
    transfer_cap = float(bud.get("Contratações", 55.0))
    transfer_spent = float(fin["ytd_exp"].get("Contratações", 0.0))

    ilc_info = compute_ilc(fin)

    salary_field_mod = 0.0
    if payroll_shortfall_pct > 0:
        salary_field_mod -= min(14.0, payroll_shortfall_pct * 0.34)
    if fin["salary_delay_months"] > 0 and budget_override is None:
        salary_field_mod -= min(9.0, fin["salary_delay_months"] * 2.8)
    if ilc_info["crisis"] and budget_override is None:
        salary_field_mod -= 2.2
    if payroll_shortfall_pct == 0 and (fin["salary_delay_months"] == 0 or budget_override is not None) and payroll_bonus_pct >= 5:
        salary_field_mod += min(2.0, payroll_bonus_pct * 0.14)

    oper_field_mod = round(max(-5.5, min(3.5, (oper_ratio - 1.0) * 8.0)), 2)
    injury_mult = round(max(0.55, min(2.2, 1.0 / max(0.45, oper_ratio))), 2)
    recovery_bonus = int(round((oper_ratio - 1.0) * 10))
    pitch_home_mod = round(max(-3.0, min(2.5, (estadio_ratio - 1.0) * 5.0)), 2)
    event_rev_mult = round(max(0.55, min(1.40, 0.45 + 0.55 * estadio_ratio)), 2)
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
            "key": "Folha do futebol", "short": "Folha do Futebol (+ Bichos)",
            "allocated": folha_alloc, "approved": float(fin["approved_budget"].get("Folha do futebol", 275.0)),
            "reference": committed_yr, "min": 100.0, "max": 520.0,
            "status": status_label(folha_ratio, payroll_shortfall_pct)[0],
            "tone": status_label(folha_ratio, payroll_shortfall_pct)[1],
            "effect_text": (
                f"Bloqueio de {payroll_shortfall_pct:.1f}% sobre folha comprometida (R$ {committed_yr:.1f} mi/ano): "
                f"atraso de direitos de imagem e debuff de {salary_field_mod:+.1f} pts!"
                if payroll_shortfall_pct > 0 else
                f"Folha comprometida: R$ {committed_yr:.1f} mi/ano (60% CLT+46% enc. / 40% Imagem PJ)."
            ),
        },
        {
            "key": "Operação do futebol", "short": "CT Barra Funda, DM & Logística",
            "allocated": float(bud.get("Operação do futebol", ref_oper)),
            "approved": float(fin["approved_budget"].get("Operação do futebol", ref_oper)),
            "reference": ref_oper, "min": 48.0, "max": 220.0,
            "status": status_label(oper_ratio)[0], "tone": status_label(oper_ratio)[1],
            "effect_text": f"Ref. IPCA R$ {ref_oper:.0f} mi • Prep. {oper_field_mod:+.1f} pts • Lesão {injury_mult:.2f}x • Recup. {recovery_bonus:+d}.",
        },
        {
            "key": "Contratações", "short": "Teto de Contratações",
            "allocated": transfer_cap, "approved": float(fin["approved_budget"].get("Contratações", 55.0)),
            "reference": 55.0, "min": 0.0, "max": 350.0,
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
            "allocated": float(bud.get("Categorias de base", ref_base)),
            "approved": float(fin["approved_budget"].get("Categorias de base", ref_base)),
            "reference": ref_base, "min": 28.0, "max": 150.0,
            "status": "SEM CND" if not fin.get("cnd_valid", True) else status_label(base_ratio)[0],
            "tone": "bad" if not fin.get("cnd_valid", True) else status_label(base_ratio)[1],
            "effect_text": f"Ref. IPCA R$ {ref_base:.0f} mi • Impacto Cotia: {cotia_ovr_bonus:+d} OVR/POT" + (" (CND bloqueada!)" if not fin.get("cnd_valid", True) else "."),
        },
        {
            "key": "Clube social (custeio)", "short": "Clube Social",
            "allocated": float(bud.get("Clube social (custeio)", ref_social)),
            "approved": float(fin["approved_budget"].get("Clube social (custeio)", ref_social)),
            "reference": ref_social, "min": 48.0, "max": 180.0,
            "status": status_label(social_ratio)[0], "tone": status_label(social_ratio)[1],
            "effect_text": f"Ref. IPCA R$ {ref_social:.0f} mi • Associados: {social_monthly_delta:+.1f}/mês • Dreno político no CD.",
        },
        {
            "key": "Estádio", "short": "MorumBIS & Gramado",
            "allocated": float(bud.get("Estádio", ref_estadio)),
            "approved": float(fin["approved_budget"].get("Estádio", ref_estadio)),
            "reference": ref_estadio, "min": 36.0, "max": 150.0,
            "status": status_label(estadio_ratio)[0], "tone": status_label(estadio_ratio)[1],
            "effect_text": f"Ref. IPCA R$ {ref_estadio:.0f} mi • Mando: {pitch_home_mod:+.1f} pts • Shows {event_rev_mult:.2f}x.",
        },
        {
            "key": "Administrativo", "short": "Admin, Mkt & Compliance",
            "allocated": float(bud.get("Administrativo", ref_admin)),
            "approved": float(fin["approved_budget"].get("Administrativo", ref_admin)),
            "reference": ref_admin, "min": 42.0, "max": 160.0,
            "status": status_label(admin_ratio)[0], "tone": status_label(admin_ratio)[1],
            "effect_text": f"Ref. IPCA R$ {ref_admin:.0f} mi • Comercial: {commercial_mult:.2f}x • Gov: {gov_monthly_delta:+.1f}/mês.",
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


# ---------------------------------------------------------------- Suplementação Orçamentária com Caixa Livre Legítimo (v8.0)
def supplement_budget_from_free_cash(state: dict, rubric_key: str, add_amount: float) -> tuple[bool, str]:
    """Destrava investimentos em Contratações, Folha ou Infra/Operação quando o clube possui caixa livre real (Art. 106 §3º)."""
    fin = state["finance"]
    valid_keys = {s["key"] for s in data.BUDGET_AREA_SPECS}
    if rubric_key not in valid_keys:
        return False, "Rubrica orçamentária inválida para suplementação."
    amt = round(max(5.0, min(180.0, float(add_amount))), 1)

    if fin.get("transfer_ban") and rubric_key == "Contratações":
        return False, "Transfer Ban FIFA ativo: quite a Cesta Operacional antes de suplementar Contratações."
    if fin.get("salary_delay_months", 0) > 0:
        return False, "Regularize os salários/direitos de imagem atrasados antes de solicitar crédito suplementar ao CA."
    if not fin.get("cnd_valid", True):
        return False, "Regularize a CND fiscal antes de solicitar crédito suplementar."

    ilc_info = compute_ilc(fin)
    min_reserve = 25.0
    if fin["cash"] < amt + min_reserve:
        return False, (
            f"Caixa livre insuficiente para comprovar superávit financeiro (precisa R$ {amt + min_reserve:.1f} mi "
            f"incluindo reserva mínima de R$ {min_reserve:.0f} mi; caixa atual: R$ {fin['cash']:.1f} mi)."
        )
    if ilc_info["ilc"] < 0.45 and fin["cash"] < amt + 45.0:
        return False, f"Liquidez Corrente em crise (ILC {ilc_info['ilc']:.2f} < 0,45) para expandir teto de gastos fora da janela anual."

    merit = 14.0 + min(14.0, max(0.0, (ilc_info["ilc"] - 0.45) * 18.0)) + (8.0 if fin["cash"] >= amt + 50.0 else 0.0)
    ca_res = politics.simulate_ca_vote(
        state,
        f"Crédito Suplementar com Superávit de Caixa: +R$ {amt:.1f} mi em '{rubric_key}' (Art. 106 §3º)",
        tech_merit=merit,
    )
    if not ca_res["approved"]:
        return False, f"CA recusou a suplementação de '{rubric_key}' ({ca_res['yes']} x {ca_res['no']})."

    spec = next((s for s in data.BUDGET_AREA_SPECS if s["key"] == rubric_key), None)
    cap_max = max(550.0, float(spec["max"]) * 1.45) if spec else 550.0
    new_val = round(min(cap_max, float(fin["budget"].get(rubric_key, 0.0)) + amt), 1)
    fin["budget"][rubric_key] = new_val
    fin["approved_budget"][rubric_key] = new_val
    return True, (
        f"Crédito suplementar aprovado pelo CA ({ca_res['yes']} x {ca_res['no']}, Art. 106 §3º): "
        f"dotação de '{rubric_key}' elevada para R$ {new_val:.1f} mi usando caixa livre legítimo!"
    )


# ---------------------------------------------------------------- Histórico Financeiro Plurianual (v8.0)
def record_annual_financial_snapshot(state: dict, year: int, audit_info: dict | None = None) -> dict:
    """Persiste em 31/12 um snapshot contábil completo e IMUTÁVEL em `financial_history[str(year)]`."""
    fin = state["finance"]
    bal = deepcopy(compute_balance_sheet(state))
    dre_s = deepcopy(compute_dre_summary(state))
    ilc_info = compute_ilc(fin)
    g_debt = total_debt(fin)
    cash_now = round(float(fin["cash"]), 2)
    n_debt = round(g_debt - cash_now, 2)
    ann_payroll = round(_committed_payroll_monthly(state) * 12.0, 1)
    rc_info = commercial.evaluate_commercial_rating(state)

    snap = {
        "year": int(year),
        "immutable": True,
        "closed_at": f"{int(year)}-12-31",
        "kpis": {
            "cash": cash_now,
            "gross_debt": g_debt,
            "net_debt": n_debt,
            "ilc": ilc_info["ilc"],
            "annual_payroll": ann_payroll,
            "rc": rc_info["rc"],
            "confianca": rc_info["confianca"],
            "relevancia": rc_info["relevancia"],
            "rec_recorrente": dre_s["rec_recorrente"],
            "rec_nao_recorrente": dre_s["rec_nao_recorrente"],
            "rec_total": dre_s["rec_total"],
            "desp_operacional_caixa": dre_s["desp_operacional_caixa"],
            "ebitda": dre_s["ebitda"],
            "nao_caixa": dre_s["nao_caixa"],
            "resultado_financeiro": dre_s["resultado_financeiro"],
            "resultado_contabil": dre_s["resultado_contabil"],
            "cf_in": dre_s["cf_in"],
            "cf_out": dre_s["cf_out"],
            "cf_net": dre_s["cf_net"],
        },
        "balance_sheet": bal,
        "dre_summary": dre_s,
        "audit": deepcopy(audit_info or {
            "auditoria": "Sem ressalvas" if state["metrics"]["governanca"] >= 60 and fin["salary_delay_months"] == 0 and fin.get("cnd_valid", True) else "Com ressalvas",
            "cf_parecer": "Favorável" if dre_s["resultado_contabil"] >= -20 else "Com ressalvas",
            "ca_parecer": "Favorável" if dre_s["resultado_contabil"] >= -40 else "Com recomendações",
        }),
    }
    hist = fin.setdefault("financial_history", {})
    hist[str(year)] = snap
    return snap


def apply_annual_cost_inflation(state: dict) -> str:
    """Corrige anualmente pelo IPCA/dissídio a manutenção do patrimônio, staff fixo e parcela CLT dos contratos."""
    fin = state["finance"]
    ipca = float(fin["macro"]["ipca_anual"]) / 100.0
    fin["cost_inflation_index"] = round(float(fin.get("cost_inflation_index", 1.0)) * (1.0 + ipca), 4)
    fin["staff_support_monthly"] = round(float(fin.get("staff_support_monthly", 3.80)) * (1.0 + ipca), 2)

    # Manutenção predial pesada do MorumBIS, CT da Barra Funda e CFA de Cotia sobe com a inflação de serviços
    infra = state.get("infrastructure") or {}
    for asset in (infra.get("assets") or {}).values():
        asset["monthly_maint"] = round(float(asset.get("monthly_maint", 3.0)) * (1.0 + ipca), 2)

    # Dissídio anual obrigatório sobre a parcela CLT (60% do contrato) do elenco ativo e comissão técnica
    clt_adj = 1.0 + (ipca * 0.65)
    for p in state["football"]["squad"]:
        p["salary"] = int(max(25, round(p["salary"] * clt_adj)))
    coach = state["football"]["coach"]
    coach["salary"] = round(float(coach["salary"]) * clt_adj, 2)

    return (
        f"Correção inflacionária anual (IPCA +{ipca * 100:.1f}%): manutenção patrimonial (MorumBIS/CT/Cotia), "
        f"custeio operacional e dissídio CLT da folha atualizados (índice acumulado {fin['cost_inflation_index']:.3f})."
    )


# ---------------------------------------------------------------- Antecipação de Recebíveis (FIDC)
def preview_fidc_anticipation(state: dict, receivable_id: int) -> dict | None:
    fin = state["finance"]
    rec = next((r for r in fin["receivables"] if r["id"] == receivable_id), None)
    if not rec:
        return None
    rate_m = fidc_discount_monthly_rate(fin["macro"])
    nominal = round(rec["monthly"] * rec["months"], 2)
    pv = sum(rec["monthly"] / ((1.0 + rate_m) ** k) for k in range(1, rec["months"] + 1))
    net_cash = round(pv, 2)
    discount = round(nominal - net_cash, 2)
    return {
        "id": rec["id"], "desc": rec["desc"], "months": rec["months"],
        "nominal": nominal, "rate_monthly_pct": round(rate_m * 100.0, 2),
        "discount": discount, "net_cash": net_cash,
    }


def anticipate_receivable_fidc(state: dict, receivable_id: int) -> tuple[bool, str]:
    """Antecipa recebíveis futuros junto a FIDC/Banco pagando deságio de 1,55% a 2,25%/mês."""
    prev = preview_fidc_anticipation(state, receivable_id)
    if not prev:
        return False, "Recebível não encontrado."
    fin = state["finance"]
    fin["receivables"] = [r for r in fin["receivables"] if r["id"] != receivable_id]
    fin["cash"] = round(fin["cash"] + prev["net_cash"], 2)
    fin["dre_ytd"]["desagio_fidc"] = round(fin["dre_ytd"]["desagio_fidc"] + prev["discount"], 2)
    fin["cf_ytd"]["entradas_antecipacoes"] = round(fin["cf_ytd"]["entradas_antecipacoes"] + prev["net_cash"], 2)
    fin["ytd_exp"]["Financeiro (juros)"] = round(fin["ytd_exp"]["Financeiro (juros)"] + prev["discount"], 2)
    fin["macro"]["spread_risco_anual"] = round(min(8.5, fin["macro"]["spread_risco_anual"] + 0.18), 2)
    return True, (
        f"Antecipação via FIDC concluída ({prev['desc']}): +R$ {prev['net_cash']:.1f} mi no caixa "
        f"(nominal R$ {prev['nominal']:.1f} mi • deságio {prev['rate_monthly_pct']:.2f}%/mês = R$ {prev['discount']:.1f} mi na DRE)."
    )


# ---------------------------------------------------------------- Janela Orçamentária Anual + Metas com Treinador (v8.0)
def build_next_year_budget_proposal(
    state: dict,
    custom_areas: dict | None = None,
    sales_target: float = 190.0,
    sporting_targets: dict | None = None,
) -> dict:
    fin = state["finance"]
    ipca = float(fin["macro"]["ipca_anual"]) / 100.0
    next_infl = float(fin.get("cost_inflation_index", 1.0)) * (1.0 + ipca)

    targets_eval = competition_prizes.evaluate_sporting_targets(state, chosen=sporting_targets)
    com_tot = commercial.commercial_annual_totals(state)
    # Folha projetada já inclui dissídio CLT previsto + Bicho obrigatório das metas escolhidas!
    cur_payroll_yr = round(_committed_payroll_monthly(state) * 12.0 * (1.0 + ipca * 0.65) + targets_eval["expected_bicho_mi"], 1)
    est_interest = round(monthly_debt_interest(fin) * 12.0, 1)
    st_yr = round((fin["socio_torcedor"]["membros"] * fin["socio_torcedor"]["ticket"] * 12.0) / 1_000_000.0 + 66.0, 1)

    prop = {
        "Direitos de TV": round((fin["base"]["tv_fixa"] + fin["base"]["tv_audiencia"]) * 12.0 + targets_eval["tv_perf_gross_mi"], 1),
        "Patrocínios e licenciamento": round((com_tot["shirt"] + fin["base"]["licenciamento"] * 12.0) * (1.0 + ipca * 0.7), 1),
        "Bilheteria e sócio-torcedor": st_yr,
        "Clube social": round(fin["base"]["social"] * fin.get("social_fee_index", 1.0) * 12.0 * (1.0 + ipca * 0.5), 1),
        "Estádio e eventos": round((com_tot["stadium"] + fin["base"]["outras"] * 12.0) * (1.0 + ipca * 0.6), 1),
        "Premiações": round(targets_eval["gross_cups_mi"], 1),
        "Venda de atletas": round(max(40.0, min(350.0, float(sales_target))), 1),
        "Folha do futebol": cur_payroll_yr,
        "Operação do futebol": round(max(float(fin["budget"].get("Operação do futebol", 114.0)) * (1.0 + ipca), 114.0 * next_infl), 1),
        "Contratações": float(fin["budget"].get("Contratações", 55.0)),
        "Categorias de base": round(max(float(fin["budget"].get("Categorias de base", 64.0)) * (1.0 + ipca), 64.0 * next_infl), 1),
        "Clube social (custeio)": round(max(float(fin["budget"].get("Clube social (custeio)", 96.0)) * (1.0 + ipca), 96.0 * next_infl), 1),
        "Estádio": round(max(float(fin["budget"].get("Estádio", 66.0)) * (1.0 + ipca), 66.0 * next_infl), 1),
        "Administrativo": round(max(float(fin["budget"].get("Administrativo", 84.0)) * (1.0 + ipca), 84.0 * next_infl), 1),
        "Financeiro (juros)": est_interest,
    }
    if custom_areas:
        spec_map = {s["key"]: s for s in data.BUDGET_AREA_SPECS}
        for k, v in custom_areas.items():
            if k in spec_map:
                sp = spec_map[k]
                prop[k] = round(max(sp["min"], min(sp["max"] * 1.35, float(v))), 1)
    return prop


def open_annual_budget_window(state: dict) -> None:
    fin = state["finance"]
    target_year = state["season"] + 1
    bw = fin["budget_window"]
    if bw.get("target_year") == target_year and bw.get("status") in ("aberta", "aprovada", "rejeitada_reformular"):
        return
    targets_eval = competition_prizes.evaluate_sporting_targets(state)
    draft = build_next_year_budget_proposal(state, sporting_targets=targets_eval["chosen"])
    coach_name = state["football"]["coach"]["name"]
    fin["budget_window"] = {
        "open": True,
        "status": "aberta",
        "target_year": target_year,
        "draft": draft,
        "sporting_targets": targets_eval,
        "attempts": 0,
        "last_note": (
            f"Janela orçamentária de {target_year} aberta (Arts. 129–131)! Negocie as Metas Esportivas com "
            f"{coach_name} (já com Bicho de 25%–40% embutido), ajuste as dotações nominais e submeta ao CA e CD (260)."
        ),
    }


def submit_annual_budget_draft(
    state: dict,
    custom_areas: dict,
    sales_target: float,
    sporting_targets: dict | None = None,
) -> tuple[bool, list[str]]:
    fin = state["finance"]
    bw = fin["budget_window"]
    if not bw.get("open"):
        return False, ["A janela orçamentária anual está fechada (alterações apenas em Nov/Dez, Arts. 129–131)."]

    target_year = bw["target_year"]
    targets_eval = competition_prizes.evaluate_sporting_targets(state, chosen=sporting_targets)
    prop = build_next_year_budget_proposal(
        state,
        custom_areas=custom_areas,
        sales_target=sales_target,
        sporting_targets=targets_eval["chosen"],
    )
    bw["draft"] = prop
    bw["sporting_targets"] = targets_eval
    bw["attempts"] = bw.get("attempts", 0) + 1

    rec_tot = round(sum(prop[k] for k in data.BUDGET_RUBRICS_REC), 1)
    exp_tot = round(sum(prop[k] for k in data.BUDGET_RUBRICS_DESP), 1)
    projected_net = round(rec_tot - exp_tot, 1)

    ca_merit = (12.0 if projected_net >= 10 else (4.0 if projected_net >= -25 else -16.0)) + targets_eval["ca_credibility_adj"]
    if prop["Venda de atletas"] > 240:
        ca_merit -= 10.0
    if prop["Administrativo"] < 72:
        ca_merit -= 6.0

    fw = {"base": 12, "tradicao": 4, "renovacao": 6, "anterior": 4, "oposicao": -4}
    if projected_net >= 15 and targets_eval["ambition_gap"] <= 1:
        fw["renovacao"] += 16; fw["oposicao"] += 10
    elif projected_net < -35 or targets_eval["ambition_gap"] >= 3:
        fw["renovacao"] -= 22; fw["oposicao"] -= 18
    if prop["Clube social (custeio)"] < 88:
        fw["tradicao"] -= 24; fw["anterior"] -= 12
    elif prop["Clube social (custeio)"] >= 100:
        fw["tradicao"] += 12
    if prop["Contratações"] >= 100:
        fw["base"] += 8; fw["renovacao"] -= 10

    ca_res = politics.simulate_ca_vote(
        state, f"Parecer Orçamentário {target_year} — Resultado prev. R$ {projected_net:+.1f} mi (Art. 130)",
        tech_merit=ca_merit,
    )
    notes = [
        f"Metas Esportivas {target_year} ({targets_eval['posture_label']}): Premiação bruta R$ {targets_eval['gross_cups_mi'] + targets_eval['tv_perf_gross_mi']:.1f} mi "
        f"• Bicho elenco/comissão embutido: -R$ {targets_eval['expected_bicho_mi']:.1f} mi.",
        f"Conselho de Administração (Art. 130): parecer {'FAVORÁVEL' if ca_res['approved'] else 'CONTRÁRIO'} "
        f"({ca_res['yes']} x {ca_res['no']}).",
    ]
    cd_res = politics.simulate_cd_vote(
        state,
        f"Proposta Orçamentária {target_year} — Despesa R$ {exp_tot:.0f} mi / Resultado R$ {projected_net:+.0f} mi (Art. 131)",
        quorum_type="simples", faction_weights=fw, merit_bonus=(10.0 if ca_res["approved"] else -14.0),
    )

    if cd_res["approved"]:
        fin["next_budget"] = prop
        fin["next_budget_targets"] = targets_eval
        bw["open"] = False
        bw["status"] = "aprovada"
        bw["last_note"] = f"Orçamento {target_year} APROVADO no CD ({cd_res['yes']} x {cd_res['no']})! Vigorará a partir de 01/01/{target_year}."
        notes.append(bw["last_note"])

        # Impacto direto na satisfação do treinador conforme metas pactuadas vs forçadas!
        coach = state["football"]["coach"]
        c_delta = int(targets_eval["coach_satisfaction_delta"])
        cur_sat = int(coach.get("satisfaction", coach.get("confidence", 72)))
        new_sat = max(0, min(100, cur_sat + c_delta))
        coach["satisfaction"] = new_sat
        coach["confidence"] = new_sat
        if c_delta < 0:
            notes.append(
                f"ATRITO COM O TREINADOR: {coach['name']} considerou as metas orçamentárias forçadas demais "
                f"para o elenco atual ({c_delta:+d} Satisfação → {new_sat}/100)."
            )
        elif c_delta > 0:
            notes.append(f"{coach['name']} aprovou o realismo das metas esportivas pactuadas ({c_delta:+d} Satisfação → {new_sat}/100).")
        return True, notes

    bw["status"] = "rejeitada_reformular"
    bw["last_note"] = (
        f"Orçamento {target_year} REJEITADO no CD ({cd_res['yes']} x {cd_res['no']}). "
        "Pelo Art. 132, ajuste metas/dotações e submeta novamente!"
    )
    notes.append(bw["last_note"])
    state["politics"]["impeachment_risk"] = min(100, state["politics"]["impeachment_risk"] + 8)
    return False, notes


# ---------------------------------------------------------------- Fechamento Mensal (DRE + FC_t + ILC + 3 Cestas + RC Inércia)
def process_month_close(state: dict) -> dict:
    """Processa o fechamento mensal em Regime de Competência (DRE) E Regime de Caixa (FC_t)."""
    fin = state["finance"]
    pol = state["politics"]
    met = state["metrics"]
    dre = fin["dre_ytd"]
    cf = fin["cf_ytd"]
    eff = budget_area_effects(state)
    infl = float(fin.get("cost_inflation_index", 1.0))

    exec_by_role = {e["role"]: e for e in pol["executives"]}
    cfo_exec = 1.0 - ((exec_by_role["financas"]["skill"] - 65) * 0.0025 if "financas" in exec_by_role else -0.03)

    # 1. RECEITAS RECORRENTES (Competência)
    st_info = fin["socio_torcedor"]
    delta_st = int((met["torcida"] - 55) * 32 * eff["commercial_mult"])
    st_info["membros"] = max(35000, min(155000, st_info["membros"] + delta_st))
    r_st = round((st_info["membros"] * st_info["ticket"]) / 1_000_000.0, 2)

    com_m = commercial.commercial_monthly_revenues(state)
    base = fin["base"]
    aud_mult = 0.85 + (met["torcida"] / 100.0) * 0.30
    r_tv = round(base["tv_fixa"] + base["tv_audiencia"] * aud_mult, 2)
    r_pat = round(com_m["shirt"] + base["licenciamento"] * eff["commercial_mult"], 2)
    r_soc = round(base["social"] * fin.get("social_fee_index", 1.0) * (0.88 + 0.12 * min(1.15, fin["budget"]["Clube social (custeio)"] / max(1.0, 96.0 * infl))), 2)
    r_est = round(com_m["stadium"] + base["outras"] * eff["event_rev_mult"], 2)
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

    # 2. DESPESAS OPERACIONAIS ESTRUTURAIS (Competência vs. Caixa — pisos incomprimíveis + manutenção pesada!)
    pb = payroll_breakdown_monthly(state)
    committed_folha = pb["total"]
    alloc_folha_m = round(fin["budget"]["Folha do futebol"] / 12.0, 2)
    paid_folha = min(committed_folha, alloc_folha_m)
    unpaid_folha = round(max(0.0, committed_folha - paid_folha), 2)
    # Bicho de vitórias no mês
    streak = state["football"].get("streak", 0)
    bicho = round(min(2.2, max(0.0, streak * 0.42)), 2) if unpaid_folha == 0 else 0.0

    scout_obj = state["football"].get("scout", {})
    scout_staff = scout_obj.get("staff")
    scout_sal = round(sum(float(m.get("salary", 0.0)) for m in scout_staff), 2) if scout_staff else float(scout_obj.get("chief", {}).get("salary", 0.05))
    obs_budget_m = float((scout_obj.get("club_plan") or {}).get("observation_budget_monthly", 0.35))
    dm_sal = float((state["football"].get("medical") or {}).get("chief", {}).get("salary", 0.06))

    infra_assets = (state.get("infrastructure") or {}).get("assets", {})
    mor_maint = float((infra_assets.get("morumbis") or {}).get("monthly_maint", 5.4 * infl))
    ct_maint = float((infra_assets.get("ct_barra_funda") or {}).get("monthly_maint", 3.1 * infl))
    cot_maint = float((infra_assets.get("cfa_cotia") or {}).get("monthly_maint", 2.8 * infl))

    # Pisos estruturais incomprimíveis (energia, impostos prediais, segurança, fisiologia, sede social)
    c_oper = round(max(6.8 * infl, fin["budget"]["Operação do futebol"] / 12.0) + scout_sal + obs_budget_m + dm_sal + max(0.0, ct_maint - 3.1), 2)
    c_base = round(max(4.4 * infl, fin["budget"]["Categorias de base"] / 12.0) + max(0.0, cot_maint - 2.8), 2)
    c_social = round(max(7.2 * infl, fin["budget"]["Clube social (custeio)"] / 12.0), 2)
    c_estadio = round(max(mor_maint * 0.85, fin["budget"]["Estádio"] / 12.0 + max(0.0, mor_maint - 5.4)), 2)

    exec_sal = sum(e["salary"] for e in pol["executives"])
    indep_sal = sum(m.get("remuneracao", 0.0) for m in pol["ca_members"] if m.get("independente"))
    cab_mc = float(fin.get("cabinet_monthly_cost_delta", 0.0))
    c_admin = round(max(5.2 * infl, (fin["budget"]["Administrativo"] / 12.0 + exec_sal + indep_sal) * cfo_exec + cab_mc), 2)

    # Parcelas a pagar de compras de atletas, luvas e comissões (SAÍDA DE CAIXA)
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

    # 3. SERVIÇO DAS 3 CESTAS DE DÍVIDA
    j_banc = monthly_bank_interest(fin)
    j_oper = round(fin["debt"]["operacional"]["saldo"] * basket_monthly_rate(fin, "operacional"), 2)
    j_fisc = round(fin["debt"]["fiscal"]["saldo"] * basket_monthly_rate(fin, "fiscal"), 2)
    juros_total = round(j_banc + j_oper + j_fisc, 2)

    am_b = min(fin["debt"]["bancaria"]["saldo"], fin["debt"]["bancaria"]["amort"])
    am_o = min(fin["debt"]["operacional"]["saldo"], fin["debt"]["operacional"]["amort"])
    am_f = min(fin["debt"]["fiscal"]["saldo"], fin["debt"]["fiscal"]["amort"])

    # Amortização extraordinária só pode usar caixa livre real acima de R$ 15 mi de colchão, com 3% de prêmio de pré-pagamento FIDC/banco!
    saidas_folha = round(paid_folha + bicho, 2)
    saidas_oper = round(c_oper + c_base + c_social + c_estadio + c_admin, 2)
    base_amort = round(am_b + am_o + am_f, 2)
    proj_cash_before_extra = fin["cash"] + cf_in_m - (saidas_folha + saidas_oper + pay_cash + juros_total + base_amort)
    avail_for_extra = max(0.0, round((proj_cash_before_extra - 15.0) / 1.03, 2))
    extra_rem = min(avail_for_extra, float(fin.get("extra_debt_amort_monthly", 0.0)))
    am_extra = 0.0
    prepay_fee = 0.0

    for k, am in (("bancaria", am_b), ("operacional", am_o), ("fiscal", am_f)):
        fin["debt"][k]["saldo"] = round(max(0.0, fin["debt"][k]["saldo"] - am), 2)

    for k in ("bancaria", "operacional", "fiscal"):
        if extra_rem > 0.05 and fin["debt"][k]["saldo"] > 0:
            ex = round(min(fin["debt"][k]["saldo"], extra_rem), 2)
            fin["debt"][k]["saldo"] = round(fin["debt"][k]["saldo"] - ex, 2)
            am_extra += ex
            extra_rem -= ex
    if am_extra > 0:
        prepay_fee = round(am_extra * 0.03, 2)
        dre["desagio_fidc"] = round(dre["desagio_fidc"] + prepay_fee, 2)

    amort_divida = round(base_amort + am_extra, 2)
    servico_divida = round(juros_total + amort_divida + prepay_fee, 2)

    # Registra na DRE (Regime de Competência)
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
        + amort_atletas + dep_imob + juros_total + prepay_fee, 2
    )

    # Registra na Execução Orçamentária YTD
    fin["ytd_exp"]["Folha do futebol"] = round(fin["ytd_exp"]["Folha do futebol"] + paid_folha + bicho, 2)
    fin["ytd_exp"]["Operação do futebol"] = round(fin["ytd_exp"]["Operação do futebol"] + c_oper, 2)
    fin["ytd_exp"]["Categorias de base"] = round(fin["ytd_exp"]["Categorias de base"] + c_base, 2)
    fin["ytd_exp"]["Clube social (custeio)"] = round(fin["ytd_exp"]["Clube social (custeio)"] + c_social, 2)
    fin["ytd_exp"]["Estádio"] = round(fin["ytd_exp"]["Estádio"] + c_estadio, 2)
    fin["ytd_exp"]["Administrativo"] = round(fin["ytd_exp"]["Administrativo"] + c_admin, 2)
    fin["ytd_exp"]["Financeiro (juros)"] = round(fin["ytd_exp"]["Financeiro (juros)"] + juros_total + prepay_fee, 2)

    # Registra no Fluxo de Caixa (FC_t)
    cf["saidas_folha_encargos"] = round(cf["saidas_folha_encargos"] + saidas_folha, 2)
    cf["saidas_operacional"] = round(cf["saidas_operacional"] + saidas_oper, 2)
    cf["saidas_parcelas_compras"] = round(cf["saidas_parcelas_compras"] + pay_cash, 2)
    cf["saidas_servico_divida"] = round(cf["saidas_servico_divida"] + servico_divida, 2)

    cf_out_m = round(saidas_folha + saidas_oper + pay_cash + servico_divida, 2)
    fc_t = round(cf_in_m - cf_out_m, 2)
    fin["cash"] = round(fin["cash"] + fc_t, 2)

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
        fin["debt"]["bancaria"]["saldo"] = round(fin["debt"]["bancaria"]["saldo"] + shortfall * 0.58, 2)
        fin["debt"]["operacional"]["saldo"] = round(fin["debt"]["operacional"]["saldo"] + shortfall * 0.32, 2)
        fin["unpaid_salary_balance"] = round(fin["unpaid_salary_balance"] + shortfall * 0.32, 2)
        fin["debt"]["fiscal"]["saldo"] = round(fin["debt"]["fiscal"]["saldo"] + shortfall * 0.10, 2)

        fin["salary_delay_months"] = min(6, fin["salary_delay_months"] + 1)
        fin["macro"]["spread_risco_anual"] = round(min(8.5, fin["macro"]["spread_risco_anual"] + 0.45), 2)
        fin["source_garnishment_pct"] = round(min(0.18, fin.get("source_garnishment_pct", 0.0) + 0.05), 2)
        met["governanca"] = max(5, met["governanca"] - 4)
        for p in state["football"]["squad"]:
            p["morale"] = max(15, p["morale"] - 7)
        # Atraso salarial também desgasta a satisfação do treinador!
        coach = state["football"]["coach"]
        csat = max(0, int(coach.get("satisfaction", coach.get("confidence", 72))) - 5)
        coach["satisfaction"] = csat
        coach["confidence"] = csat

        if shortfall >= 10.0:
            fin["fiscal_missed_installments"] += 1
            if fin["fiscal_missed_installments"] >= 3 and fin.get("cnd_valid", True):
                fin["cnd_valid"] = False
                fin["debt"]["fiscal"]["saldo"] = round(fin["debt"]["fiscal"]["saldo"] * 1.08, 2)
                alerts.append(
                    "COLAPSO FISCAL (PROFUT): 3 parcelas em atraso! Clube PERDEU a CND, sofreu multa fiscal "
                    "e teve bloqueada a Lei de Incentivo ao Esporte de Cotia!"
                )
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
        if unpaid_folha == 0 and fin["salary_delay_months"] > 0 and fin["cash"] >= 15.0:
            fin["salary_delay_months"] = max(0, fin["salary_delay_months"] - 1)
            fin["unpaid_salary_balance"] = round(max(0.0, fin["unpaid_salary_balance"] - 8.0), 2)
        if fin["cash"] >= 22.0 and fin["salary_delay_months"] == 0:
            fin["source_garnishment_pct"] = round(max(0.0, fin.get("source_garnishment_pct", 0.0) - 0.05), 2)
            if met["governanca"] >= 65 and total_debt(fin) < 920.0:
                fin["macro"]["spread_risco_anual"] = round(max(4.0, fin["macro"]["spread_risco_anual"] - 0.08), 2)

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

    # 6. EVOLUÇÃO LENTA DO RATING COMERCIAL (Inércia Reputacional Plurianual v8.0)
    commercial.advance_commercial_trust_monthly(state)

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
