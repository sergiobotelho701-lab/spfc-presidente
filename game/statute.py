"""Estatuto Social do São Paulo Futebol Clube e catálogo de reformas estatutárias.

Baseado no Estatuto Social vigente (saopaulofc.net). Cada reforma segue o rito
do Art. 145 (iniciativa -> parecer da Comissão Legislativa -> votação no
Conselho Deliberativo -> ratificação em Assembleia Geral Extraordinária de
Associados), alterando os parâmetros reais de governança do jogo.
"""

from copy import deepcopy


DEFAULT_STATUTE = {
    "mandato_anos": 3,                  # Art. 108
    "reeleicao_permitida": True,        # Art. 108 (uma recondução)
    "eleicao_direta_presidente": False, # Art. 108 (CD elege) vs Art. 180 (estudo direta)
    "cd_eleitos": 100,                  # Art. 53
    "cd_vitalicios": 160,               # Art. 55
    "ca_presidente_membro": True,       # Art. 99 (Presidente e Vice integram o CA)
    "ca_independentes": 3,              # Art. 99 (3 indicados pelo Presidente)
    "ca_independentes_headhunter": False, # Proposta 2026: 4 independentes via headhunter
    "ca_define_metas": False,           # Proposta 2026: CA define metas 3-5 anos
    "compliance_obrigatorio": False,    # Proposta 2026: Diretoria de Compliance estatutária
    "transparencia_trimestral": False,  # Proposta 2026: balancetes trimestrais obrigatórios
    "cf_exige_crc": False,              # Proposta 2026: contador CRC obrigatório no CF
    "tolerancia_orcamento_pct": 5.0,    # Art. 137 §2º (excesso máximo de 5%)
    "quorum_destituicao_pct": 66.7,     # Art. 112 (2/3 do CD)
    "quorum_reforma_cd_pct": 50.0,      # Art. 145 §6º (maioria absoluta do CD)
    "quorum_saf_cd_pct": 75.0,          # Art. 58 §2º (75% do CD)
    "estudo_saf_concluido": False,      # Art. 170 / Disposição Transitória
    "separacao_futebol_social": False,  # Separação societária do futebol
    "modelo_saf": "associacao",         # "associacao" | "saf_majoritaria" | "saf_minoritaria"
    "limite_diretores_exec": 9,         # Art. 107 §2º (3 a 9 diretores executivos)
    "socio_torcedor_vota": False,       # Extensão de voto ao Sócio Torcedor
    "reformas_aprovadas": [],           # IDs das reformas já aprovadas
}


REFORMS = [
    {
        "id": "compliance_transparencia",
        "title": "Compliance Estatutário e Transparência Trimestral",
        "artigo": "Arts. 98, 138 e 145",
        "summary": (
            "Cria Diretoria de Compliance obrigatória reportando ao CA, exige balancetes "
            "trimestrais separados (Futebol, Social, Estádio) e exige contador CRC no Conselho Fiscal."
        ),
        "effects_desc": (
            "+12 Governança, melhora confiança do Conselho Fiscal e bancos (reduz juros em 0,10%/mês), "
            "mas aumenta rigor de fiscalização sobre desvios orçamentários."
        ),
        "quorum_cd": "absoluta",  # >50% dos 260
        "needs_age": True,
        "requires": [],
        "faction_weights": {"base": 5, "tradicao": -8, "renovacao": 35, "anterior": -15, "oposicao": 22},
        "age_base_support": 66,
    },
    {
        "id": "ca_independente",
        "title": "Conselho de Administração Independente (Modelo 2026)",
        "artigo": "Arts. 99 a 106",
        "summary": (
            "Presidente e Vice deixam o CA; entram 4 conselheiros independentes escolhidos "
            "via headhunter e eleitos pelo CD, e o CA passa a fixar metas plurianuais."
        ),
        "effects_desc": (
            "+18 Governança, destrava melhores patrocínios (+6%) e renegociação bancária, "
            "mas o Presidente perde voto de minerva no CA (decisões exigem mais convencimento técnico)."
        ),
        "quorum_cd": "absoluta",
        "needs_age": True,
        "requires": [],
        "faction_weights": {"base": -5, "tradicao": -18, "renovacao": 40, "anterior": -25, "oposicao": 18},
        "age_base_support": 60,
    },
    {
        "id": "eleicao_direta",
        "title": "Eleição Direta do Presidente pela Assembleia Geral",
        "artigo": "Arts. 43, 108 e 180",
        "summary": (
            "Transfere do Conselho Deliberativo para a Assembleia Geral dos Associados "
            "a eleição direta do Presidente e do Vice-Presidente."
        ),
        "effects_desc": (
            "Aumenta muito a aprovação dos associados (+15) e da torcida (+10), mas encontra "
            "forte resistência dos vitalícios e da velha guarda do Conselho."
        ),
        "quorum_cd": "absoluta",
        "needs_age": True,
        "requires": [],
        "faction_weights": {"base": -12, "tradicao": -32, "renovacao": 28, "anterior": -25, "oposicao": 25},
        "age_base_support": 78,
    },
    {
        "id": "reducao_vitalicios",
        "title": "Reequilíbrio do Conselho Deliberativo (150 Eleitos / 110 Vitalícios)",
        "artigo": "Arts. 52 a 55",
        "summary": (
            "Reduz progressivamente o peso dos conselheiros vitalícios de 160 para 110 "
            "e amplia as cadeiras eleitas pelos associados de 100 para 150."
        ),
        "effects_desc": (
            "Reduz o poder de bloqueio da ala tradicional/vitalícia nas votações futuras "
            "e fortalece grupos renovadores e a base eleita."
        ),
        "quorum_cd": "absoluta",
        "needs_age": True,
        "requires": [],
        "faction_weights": {"base": -8, "tradicao": -40, "renovacao": 36, "anterior": -20, "oposicao": 20},
        "age_base_support": 74,
    },
    {
        "id": "mandato_4_anos_sem_reeleicao",
        "title": "Mandato Único de 4 Anos (Fim da Reeleição)",
        "artigo": "Art. 108",
        "summary": (
            "Estende o mandato presidencial de 3 para 4 anos, vedando a reeleição imediata "
            "para reduzir o uso político da máquina em ano eleitoral."
        ),
        "effects_desc": (
            "Estende o mandato atual para 4 anos (2027-2030), sem direito a reeleição imediata; "
            "+8 Governança e menos pressão eleitoral no 3º ano."
        ),
        "quorum_cd": "absoluta",
        "needs_age": True,
        "requires": [],
        "faction_weights": {"base": 12, "tradicao": 8, "renovacao": 16, "anterior": -10, "oposicao": -12},
        "age_base_support": 56,
    },
    {
        "id": "flexibilizar_orcamento",
        "title": "Flexibilização Orçamentária (Tolerância de 10%)",
        "artigo": "Art. 137 §2º",
        "summary": (
            "Eleva de 5% para 10% o limite de desvio orçamentário sem abertura automática "
            "de processo de responsabilidade contra a Diretoria."
        ),
        "effects_desc": (
            "Dá mais fôlego para contratações e ajustes emergenciais no futebol, "
            "mas reduz Governança (-10) e gera desconfiança do Conselho Fiscal e credores."
        ),
        "quorum_cd": "absoluta",
        "needs_age": True,
        "requires": [],
        "faction_weights": {"base": 20, "tradicao": 5, "renovacao": -30, "anterior": 15, "oposicao": -25},
        "age_base_support": 44,
    },
    {
        "id": "separacao_futebol_social",
        "title": "Separação Societária entre Futebol e Clube Social (SAF 100% SPFC)",
        "artigo": "Arts. 43 'c', 58 's' e 170",
        "summary": (
            "Separa juridicamente o futebol profissional e a base (Cotia) do clube social, "
            "criando uma SAF controlada integralmente pela associação, com regime tributário unificado (TEF)."
        ),
        "effects_desc": (
            "Exige quórum qualificado de 75% no CD (Art. 58 §2º) e aprovação na AGE. "
            "Reduz carga tributária do futebol, melhora governança (+15) e abre caminho para investidor minoritário."
        ),
        "quorum_cd": "qualificado_75",
        "needs_age": True,
        "requires": ["estudo_saf"],
        "faction_weights": {"base": 15, "tradicao": -22, "renovacao": 35, "anterior": -10, "oposicao": 5},
        "age_base_support": 62,
    },
    {
        "id": "saf_investidor_minoritario",
        "title": "Abertura de Capital da SAF (Até 49% para Investidor Estratégico)",
        "artigo": "Arts. 43 'c', 58 's' e 143",
        "summary": (
            "Autoriza a venda de até 49% da SAF do futebol para investidor estratégico, "
            "mantendo o controle (51%) e o patrimônio do MorumBIS com a associação."
        ),
        "effects_desc": (
            "Exige 75% no CD + AGE. Injeta R$ 450 mi imediatos no caixa/abatimento de dívidas "
            "e profissionaliza receitas, mas exige metas de EBITDA e divide decisões do futebol."
        ),
        "quorum_cd": "qualificado_75",
        "needs_age": True,
        "requires": ["separacao_futebol_social"],
        "faction_weights": {"base": 10, "tradicao": -35, "renovacao": 28, "anterior": -15, "oposicao": -10},
        "age_base_support": 54,
    },
]


def get_reform(reform_id: str) -> dict | None:
    for r in REFORMS:
        if r["id"] == reform_id:
            return r
    return None


def default_statute() -> dict:
    return deepcopy(DEFAULT_STATUTE)


def cd_total_seats(statute: dict) -> int:
    return statute["cd_eleitos"] + statute["cd_vitalicios"]


def required_votes_cd(statute: dict, quorum_type: str, present: int | None = None) -> int:
    """Calcula votos necessários no Conselho Deliberativo conforme o Estatuto."""
    total = cd_total_seats(statute)
    if quorum_type == "simples":
        base = present if present is not None else total
        return base // 2 + 1
    if quorum_type == "absoluta":
        return int(total * (statute["quorum_reforma_cd_pct"] / 100.0)) + 1
    if quorum_type == "dois_tercos":
        return int((total * (statute["quorum_destituicao_pct"] / 100.0)) + 0.999)
    if quorum_type == "qualificado_75":
        return int((total * (statute["quorum_saf_cd_pct"] / 100.0)) + 0.999)
    return total // 2 + 1


def apply_reform(state: dict, reform_id: str) -> list[str]:
    """Aplica efeitos permanentes de uma reforma estatutária aprovada."""
    st = state["statute"]
    if reform_id in st["reformas_aprovadas"]:
        return []
    st["reformas_aprovadas"].append(reform_id)
    notes = []

    if reform_id == "compliance_transparencia":
        st["compliance_obrigatorio"] = True
        st["transparencia_trimestral"] = True
        st["cf_exige_crc"] = True
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 12)
        state["finance"]["macro"]["spread_risco_anual"] = max(4.0, round(state["finance"]["macro"]["spread_risco_anual"] - 0.60, 2))
        notes.append("Compliance e transparência incorporados ao Estatuto. Rating melhorado (-0,60% a.a. no spread bancário).")

    elif reform_id == "ca_independente":
        st["ca_presidente_membro"] = False
        st["ca_independentes"] = 4
        st["ca_independentes_headhunter"] = True
        st["ca_define_metas"] = True
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 18)
        state["finance"]["base"]["licenciamento"] = round(state["finance"]["base"]["licenciamento"] * 1.12, 2)
        state["finance"]["macro"]["spread_risco_anual"] = max(4.0, round(state["finance"]["macro"]["spread_risco_anual"] - 0.50, 2))
        state["politics"]["ca_members"] = [
            m for m in state["politics"]["ca_members"]
            if m.get("origem") not in ("Diretoria Eleita",)
        ]
        notes.append("CA reformado: Presidente e Vice saem do colegiado; 4ª vaga independente aberta e spread bancário reduzido.")

    elif reform_id == "eleicao_direta":
        st["eleicao_direta_presidente"] = True
        state["metrics"]["associados"] = min(100, state["metrics"]["associados"] + 15)
        state["metrics"]["torcida"] = min(100, state["metrics"]["torcida"] + 10)
        notes.append("Próxima eleição presidencial será direta pela Assembleia Geral de Associados.")

    elif reform_id == "reducao_vitalicios":
        st["cd_eleitos"] = 150
        st["cd_vitalicios"] = 110
        cs = state["politics"].get("councilors", [])
        to_convert = 50
        for c in cs:
            if to_convert <= 0:
                break
            if c["type"] == "vitalicio" and c["role"] == "Conselheiro Vitalício":
                c["type"] = "eleito"
                c["role"] = "Conselheiro Eleito"
                if c["faction"] in ("tradicao", "anterior") and to_convert % 2 == 0:
                    c["faction"] = "renovacao"
                to_convert -= 1
        from . import politics as _pol
        _pol.sync_faction_counts(state["politics"])
        notes.append("Conselho Deliberativo reequilibrado: 150 eleitos e 110 vitalícios (50 cadeiras renovadas).")

    elif reform_id == "mandato_4_anos_sem_reeleicao":
        st["mandato_anos"] = 4
        st["reeleicao_permitida"] = False
        state["mandate_end_year"] = state["mandate_start_year"] + 3
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 8)
        notes.append(f"Mandato estendido para 4 anos (até dez/{state['mandate_end_year']}), sem reeleição imediata.")

    elif reform_id == "flexibilizar_orcamento":
        st["tolerancia_orcamento_pct"] = 10.0
        state["metrics"]["governanca"] = max(0, state["metrics"]["governanca"] - 10)
        state["finance"]["macro"]["spread_risco_anual"] = min(8.5, round(state["finance"]["macro"]["spread_risco_anual"] + 0.35, 2))
        notes.append("Tolerância orçamentária ampliada para 10% (Art. 137 §2º); bancos elevaram spread de risco.")

    elif reform_id == "separacao_futebol_social":
        st["separacao_futebol_social"] = True
        st["modelo_saf"] = "saf_100"
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 15)
        state["finance"]["debt"]["fiscal"]["selic_factor"] = 0.68
        state["finance"]["macro"]["spread_risco_anual"] = max(4.0, round(state["finance"]["macro"]["spread_risco_anual"] - 0.45, 2))
        notes.append("Futebol separado em SAF 100% controlada pelo SPFC (TEF)! Alívio tributário (68% Selic no fiscal) e melhora de crédito.")

    elif reform_id == "saf_investidor_minoritario":
        st["modelo_saf"] = "saf_49"
        state["finance"]["cash"] = round(state["finance"]["cash"] + 150.0, 2)
        state["finance"]["cf_ytd"]["entradas_antecipacoes"] = round(state["finance"]["cf_ytd"]["entradas_antecipacoes"] + 150.0, 2)
        abate = 300.0
        for k in ("bancaria", "operacional", "fiscal"):
            if abate <= 0:
                break
            d = state["finance"]["debt"][k]
            pago = min(d["saldo"], abate)
            d["saldo"] = round(d["saldo"] - pago, 2)
            abate -= pago
        state["finance"]["unpaid_salary_balance"] = 0.0
        state["finance"]["salary_delay_months"] = 0
        state["finance"]["transfer_ban"] = False
        state["finance"]["macro"]["spread_risco_anual"] = 4.0
        state["finance"]["base"]["licenciamento"] = round(state["finance"]["base"]["licenciamento"] * 1.25, 2)
        state["metrics"]["governanca"] = min(100, state["metrics"]["governanca"] + 10)
        notes.append("Investidor adquiriu 49% da SAF do futebol: R$ 450 mi (R$ 150 mi no caixa e R$ 300 mi abatendo dívidas).")

    return notes
