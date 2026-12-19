"""Mercado Dinâmico de Treinadores e Negociação Contratual (v7):
- Pool vivo de treinadores (empregados em outros clubes + desempregados) que varia ao longo da temporada;
- Propostas a treinadores empregados exigem multa rescisória ao clube atual, salários maiores e podem
  sofrer recusa imediata em caso de rival direto ou projeto estável/vencedor;
- Tela de negociação com exigências concretas (salário, duração, orçamento/promessas esportivas ou autonomia de base),
  permitindo aceitar, contrapropor ou encerrar.
"""

import random
from copy import deepcopy
from . import data, finance


COACH_POOL_SEED = [
    {
        "id": "c_hernan", "name": "Hernán Castillo", "age": 48, "nationality": "Argentina",
        "tatica": 81, "motivacao": 72, "gestao_elenco": 70, "adaptability": 28, "youth_trust": 60,
        "preferred_formation": "4-3-3", "secondary_formations": ["4-3-3"],
        "preferred_style": "posse", "preferred_mentality": "ofensiva",
        "salary": 1.35, "current_club": None, "release_clause": 0.0, "project_stability": 0,
        "bio": "Convicção fixa (teimoso): nunca abre mão da posse e do 4-3-3 ofensivo. Pede meias técnicos e pontas associativos.",
    },
    {
        "id": "c_jorge", "name": "Jorge Almeida", "age": 50, "nationality": "Portugal",
        "tatica": 83, "motivacao": 76, "gestao_elenco": 80, "adaptability": 86, "youth_trust": 70,
        "preferred_formation": "4-2-3-1", "secondary_formations": ["3-5-2", "4-3-3", "5-3-2"],
        "preferred_style": "pressao_alta", "preferred_mentality": "balanceada",
        "salary": 1.65, "current_club": "Botafogo", "release_clause": 12.0, "project_stability": 74,
        "bio": "Camaleão tático: alterna linha de 4 ou 3 zagueiros e mentalidade conforme o rival. Pede elenco versátil e orçamento competitivo.",
    },
    {
        "id": "c_marcos", "name": "Marcos Valadares", "age": 52, "nationality": "Brasil",
        "tatica": 74, "motivacao": 80, "gestao_elenco": 78, "adaptability": 72, "youth_trust": 65,
        "preferred_formation": "4-4-2", "secondary_formations": ["4-2-3-1", "5-3-2"],
        "preferred_style": "equilibrado", "preferred_mentality": "balanceada",
        "salary": 0.85, "current_club": None, "release_clause": 0.0, "project_stability": 0,
        "bio": "Pragmático e bom gestor de vestiário; adapta postura em clássicos e jogos fora de casa.",
    },
    {
        "id": "c_paulo", "name": "Paulo Sérgio Lima", "age": 58, "nationality": "Brasil",
        "tatica": 71, "motivacao": 82, "gestao_elenco": 72, "adaptability": 32, "youth_trust": 45,
        "preferred_formation": "5-3-2", "secondary_formations": ["4-4-2"],
        "preferred_style": "contra_ataque", "preferred_mentality": "defensiva",
        "salary": 0.65, "current_club": None, "release_clause": 0.0, "project_stability": 0,
        "bio": "Retranqueiro assumido (teimoso): bloco baixo e transição rápida. Prefere veteranos cascudos a garotos.",
    },
    {
        "id": "c_diego", "name": "Diego Echeverría", "age": 42, "nationality": "Uruguai",
        "tatica": 76, "motivacao": 79, "gestao_elenco": 69, "adaptability": 52, "youth_trust": 78,
        "preferred_formation": "3-5-2", "secondary_formations": ["4-2-3-1"],
        "preferred_style": "pressao_alta", "preferred_mentality": "ofensiva",
        "salary": 1.05, "current_club": "Internacional", "release_clause": 7.5, "project_stability": 64,
        "bio": "Intensidade física e alas profundos; promove bastante a base e exige vigor físico no elenco.",
    },
    {
        "id": "c_rogerio", "name": "Rogério Teixeira", "age": 44, "nationality": "Brasil",
        "tatica": 72, "motivacao": 68, "gestao_elenco": 75, "adaptability": 78, "youth_trust": 86,
        "preferred_formation": "4-2-3-1", "secondary_formations": ["4-3-3", "4-4-2"],
        "preferred_style": "posse", "preferred_mentality": "balanceada",
        "salary": 0.55, "current_club": "Mirassol", "release_clause": 3.5, "project_stability": 62,
        "bio": "Aposta econômica de perfil estudioso; grande promotor de atletas de Cotia e tática adaptável.",
    },
    {
        "id": "c_abel_rival", "name": "Henrique Moura (POR)", "age": 47, "nationality": "Portugal",
        "tatica": 86, "motivacao": 84, "gestao_elenco": 83, "adaptability": 84, "youth_trust": 72,
        "preferred_formation": "4-2-3-1", "secondary_formations": ["3-5-2", "4-3-3"],
        "preferred_style": "pressao_alta", "preferred_mentality": "balanceada",
        "salary": 2.20, "current_club": "Palmeiras", "release_clause": 22.0, "project_stability": 92,
        "bio": "Multicampeão em rival direto. Projeto sólido e blindado — dificilmente aceita abrir conversa.",
    },
    {
        "id": "c_flamengo", "name": "Filipe Vasconcelos", "age": 41, "nationality": "Brasil",
        "tatica": 84, "motivacao": 81, "gestao_elenco": 79, "adaptability": 76, "youth_trust": 75,
        "preferred_formation": "4-3-3", "secondary_formations": ["4-2-3-1"],
        "preferred_style": "posse", "preferred_mentality": "ofensiva",
        "salary": 1.90, "current_club": "Flamengo", "release_clause": 18.0, "project_stability": 88,
        "bio": "Futebol ofensivo dominante e alta estabilidade no Rio; multa pesada e exigência de elenco estrelado.",
    },
    {
        "id": "c_bahia", "name": "Eduardo Ceni-Bastos", "age": 53, "nationality": "Brasil",
        "tatica": 79, "motivacao": 77, "gestao_elenco": 74, "adaptability": 64, "youth_trust": 71,
        "preferred_formation": "4-3-3", "secondary_formations": ["4-2-3-1", "3-5-2"],
        "preferred_style": "posse", "preferred_mentality": "balanceada",
        "salary": 1.25, "current_club": "Bahia", "release_clause": 9.5, "project_stability": 76,
        "bio": "Jogo apoiado desde o goleiro; exige paciência diretiva e respeito ao modelo de jogo.",
    },
    {
        "id": "c_fortaleza", "name": "Juan Pablo Quiroga", "age": 51, "nationality": "Argentina",
        "tatica": 80, "motivacao": 83, "gestao_elenco": 82, "adaptability": 80, "youth_trust": 68,
        "preferred_formation": "3-5-2", "secondary_formations": ["4-2-3-1", "4-4-2"],
        "preferred_style": "contra_ataque", "preferred_mentality": "balanceada",
        "salary": 1.15, "current_club": "Fortaleza", "release_clause": 8.0, "project_stability": 73,
        "bio": "Excelente leitura competitiva em copas e pontos corridos; valoriza estabilidade institucional.",
    },
    {
        "id": "c_cruzeiro", "name": "Leonardo Jardim-Silva", "age": 52, "nationality": "Portugal",
        "tatica": 82, "motivacao": 74, "gestao_elenco": 79, "adaptability": 79, "youth_trust": 73,
        "preferred_formation": "4-2-3-1", "secondary_formations": ["4-4-2", "4-3-3"],
        "preferred_style": "equilibrado", "preferred_mentality": "balanceada",
        "salary": 1.55, "current_club": "Cruzeiro", "release_clause": 13.0, "project_stability": 71,
        "bio": "Experiência internacional, organização defensiva sólida e foco em metas claras.",
    },
    {
        "id": "c_corinthians", "name": "Ramón Acosta", "age": 56, "nationality": "Argentina",
        "tatica": 75, "motivacao": 80, "gestao_elenco": 73, "adaptability": 58, "youth_trust": 62,
        "preferred_formation": "4-4-2", "secondary_formations": ["4-3-3"],
        "preferred_style": "contra_ataque", "preferred_mentality": "balanceada",
        "salary": 1.10, "current_club": "Corinthians", "release_clause": 8.5, "project_stability": 65,
        "bio": "Treinador experiente atualmente em rival paulista; saída direta envolve enorme desgaste.",
    },
    {
        "id": "c_livre_jovem", "name": "Thiago Carpini-Mendes", "age": 42, "nationality": "Brasil",
        "tatica": 73, "motivacao": 75, "gestao_elenco": 74, "adaptability": 69, "youth_trust": 77,
        "preferred_formation": "4-2-3-1", "secondary_formations": ["4-4-2", "3-5-2"],
        "preferred_style": "equilibrado", "preferred_mentality": "balanceada",
        "salary": 0.62, "current_club": None, "release_clause": 0.0, "project_stability": 0,
        "bio": "Treinador da nova geração brasileiro, disponível sem multa e aberto a trabalhar com jovens.",
    },
    {
        "id": "c_sulam", "name": "Martín Anselmi-Cruz", "age": 40, "nationality": "Argentina",
        "tatica": 79, "motivacao": 76, "gestao_elenco": 72, "adaptability": 74, "youth_trust": 82,
        "preferred_formation": "3-5-2", "secondary_formations": ["4-3-3", "4-2-3-1"],
        "preferred_style": "pressao_alta", "preferred_mentality": "ofensiva",
        "salary": 1.15, "current_club": "Racing (ARG)", "release_clause": 6.8, "project_stability": 66,
        "bio": "Destaque sul-americano moderno; aposta forte em dados, intensidade e garotos da base.",
    },
]

EMERGING_FIRST = ["Lucas", "Gabriel", "Matías", "Nicolás", "Pedro", "Tiago", "Bruno", "Sebastián", "Rodrigo", "Felipe"]
EMERGING_LAST = ["Bastos", "Ribeiro", "Pacheco", "Domínguez", "Ferreira", "Lopes", "Santana", "Melo", "Alvarez", "Teixeira"]


def create_initial_coach_market() -> list[dict]:
    return deepcopy(COACH_POOL_SEED)


def update_coach_market_monthly(state: dict) -> list[str]:
    """Movimenta o mercado de técnicos todo mês: demissões, novas contratações e nomes emergentes."""
    fb = state["football"]
    pool = fb.setdefault("coach_market", create_initial_coach_market())
    notes = []
    sa_clubs = [c for c in fb.get("clubs", {}).keys() if c in data.SERIE_A or c in data.SERIE_B]

    # 1. Demissões / novas contratações em outros clubes (2 a 3 movimentos por mês)
    for cm in pool:
        if cm.get("current_club"):
            # Estabilidade oscila conforme desempenho do clube na simulação
            club = fb.get("clubs", {}).get(cm["current_club"])
            if club:
                streak = club.get("streak", 0)
                cm["project_stability"] = int(max(25, min(95, cm.get("project_stability", 65) + streak * 3 + random.randint(-4, 4))))
            # Risco de demissão quando estabilidade cai abaixo de 50
            if cm.get("project_stability", 65) < 50 and random.random() < 0.62:
                old_c = cm["current_club"]
                cm["current_club"] = None
                cm["release_clause"] = 0.0
                cm["project_stability"] = 0
                notes.append(f"Mercado de Técnicos: {cm['name']} foi demitido do {old_c} e está livre sem multa.")
        else:
            # Desempregado pode ser contratado por outro clube brasileiro
            if sa_clubs and random.random() < 0.24:
                busy = {x["current_club"] for x in pool if x.get("current_club")}
                avail = [c for c in sa_clubs if c not in busy and c != "São Paulo"]
                if avail:
                    target_c = random.choice(avail)
                    cm["current_club"] = target_c
                    cm["release_clause"] = round(cm["salary"] * random.uniform(4.5, 8.0), 1)
                    cm["project_stability"] = random.randint(58, 76)
                    notes.append(f"Mercado de Técnicos: {target_c} anunciou a contratação de {cm['name']}.")

    # 2. Surge ocasionalmente um novo nome emergente (mantém pool entre 14 e 19 técnicos vivos)
    if len(pool) < 19 and random.random() < 0.45:
        used = {x["name"] for x in pool} | {fb["coach"]["name"]}
        for _ in range(15):
            nat = random.choice(["Brasil", "Brasil", "Argentina", "Portugal", "Uruguai"])
            nm = f"{random.choice(EMERGING_FIRST)} {random.choice(EMERGING_LAST)}"
            if nm not in used:
                style = random.choice(["pressao_alta", "posse", "equilibrado", "contra_ataque"])
                form = random.choice(["4-3-3", "4-2-3-1", "4-4-2", "3-5-2"])
                tac = random.randint(69, 82)
                sal = round(max(0.45, (tac - 62) * 0.075), 2)
                employed = random.random() < 0.45
                club = random.choice(list(data.SERIE_B.keys())) if employed else None
                pool.append({
                    "id": f"c_em_{random.randint(1000, 9999)}",
                    "name": nm,
                    "age": random.randint(36, 54),
                    "nationality": nat,
                    "tatica": tac,
                    "motivacao": random.randint(66, 82),
                    "gestao_elenco": random.randint(66, 81),
                    "adaptability": random.randint(32, 85),
                    "youth_trust": random.randint(52, 86),
                    "preferred_formation": form,
                    "secondary_formations": [f for f in ("4-2-3-1", "4-3-3", "4-4-2") if f != form][:2],
                    "preferred_style": style,
                    "preferred_mentality": random.choice(["ofensiva", "balanceada", "defensiva"]),
                    "salary": sal,
                    "current_club": club,
                    "release_clause": round(sal * 5.0, 1) if club else 0.0,
                    "project_stability": random.randint(52, 72) if club else 0,
                    "bio": f"Novo destaque no mercado ({nat}): aposta em {form} com foco em organização e transição.",
                })
                break

    return notes[:2]


def start_coach_negotiation(state: dict, coach_name: str) -> tuple[bool, str]:
    """Abre negociação contratual com um técnico (empregado ou desempregado), avaliando recusa imediata e exigências."""
    fb = state["football"]
    pool = fb.setdefault("coach_market", create_initial_coach_market())
    cand = next((c for c in pool if c["name"] == coach_name), None)
    if not cand:
        return False, "Treinador não encontrado no mercado atual."

    club = cand.get("current_club")
    stability = int(cand.get("project_stability", 0))
    # Técnicos empregados em rivais diretos ou projetos muito estáveis podem recusar imediatamente!
    if club:
        if club in data.RIVAIS and (stability >= 60 or random.random() < 0.78):
            return False, (
                f"RECUSA IMEDIATA: {cand['name']} (técnico do rival {club}) recusou sequer abrir conversas "
                f"com o São Paulo neste momento."
            )
        if stability >= 80 and random.random() < 0.72:
            return False, (
                f"RECUSA IMEDIATA: {cand['name']} agradeceu o contato, mas declarou estar 100% focado no "
                f"projeto consolidado do {club} (estabilidade {stability}/100)."
            )

    # Monta exigências concretas de negociação (inclui rigor salarial de g alto e dureza de A baixo)
    employed_mult = 1.24 if club else 1.0
    c_tr = cand.get("traits") or {}
    g_mult = 1.12 if int(c_tr.get("g", 65)) >= 76 else (0.96 if int(c_tr.get("g", 65)) <= 48 else 1.0)
    a_mult = 1.06 if int(c_tr.get("A", 52)) <= 38 else (0.96 if int(c_tr.get("A", 52)) >= 78 else 1.0)
    salary_asked = round(cand["salary"] * employed_mult * g_mult * a_mult * random.uniform(0.96, 1.08), 2)
    years_asked = 2 if cand["tatica"] >= 77 else random.choice([1, 2])
    if cand["tatica"] >= 82:
        years_asked = random.choice([2, 3])

    promises = []
    if cand["tatica"] >= 79:
        promises.append({"id": "orcamento_reforcos", "label": "Garantir teto de contratações ≥ R$ 60 mi e trazer ao menos 1 reforço"})
    if cand["youth_trust"] >= 74:
        promises.append({"id": "autonomia_cotia", "label": "Respeitar autonomia técnica nas promoções de Cotia"})
    else:
        promises.append({"id": "meta_g6", "label": "Projeto esportivo voltado ao G6 do Brasileirão com elenco experiente"})
    if state["finance"].get("salary_delay_months", 0) > 0:
        promises.append({"id": "salarios_em_dia", "label": "Regularizar direitos de imagem atrasados em até 60 dias"})

    current_multa = 0.0 if fb["coach"].get("is_interim") else round(fb["coach"]["salary"] * 3.0, 1)
    club_clause = round(float(cand.get("release_clause", 0.0)), 1) if club else 0.0

    neg = {
        "coach_name": cand["name"],
        "candidate": deepcopy(cand),
        "current_club": club,
        "club_release_clause": club_clause,
        "current_coach_multa": current_multa,
        "total_upfront_cost": round(current_multa + club_clause, 1),
        "salary_asked": salary_asked,
        "salary_offer": salary_asked,
        "years_asked": years_asked,
        "years_offer": years_asked,
        "promises": promises,
        "promises_accepted": [p["id"] for p in promises],
        "patience": 2,
        "status": "aberta",
        "coach_reply": (
            f"Estou aberto ao desafio no MorumBIS"
            + (f", mas o São Paulo precisará pagar minha multa de R$ {club_clause:.1f} mi ao {club}." if club else ".")
            + " Analise minhas condições abaixo."
        ),
    }
    fb["coach_negotiation"] = neg
    return True, f"Negociação aberta com {cand['name']}! Avalie salário, prazo e exigências na tela de negociação."


def counter_coach_negotiation(state: dict, salary_offer: float, years_offer: int, accept_promises: bool) -> tuple[bool, str]:
    """Envia contraproposta ao técnico em negociação."""
    fb = state["football"]
    neg = fb.get("coach_negotiation")
    if not neg or neg.get("status") != "aberta":
        return False, "Não há negociação de treinador em andamento."

    sal = round(max(0.35, float(salary_offer)), 2)
    yrs = max(1, min(3, int(years_offer)))
    asked = neg["salary_asked"]
    ratio = sal / max(0.2, asked)
    neg["salary_offer"] = sal
    neg["years_offer"] = yrs

    score = (ratio - 0.85) * 100.0 + (10.0 if accept_promises else -18.0) + (5.0 if yrs >= neg["years_asked"] else -8.0)
    if state["metrics"]["governanca"] >= 65:
        score += 5.0

    if score >= 8.0:
        neg["salary_asked"] = sal
        neg["years_asked"] = yrs
        if not accept_promises:
            neg["promises"] = neg["promises"][:1]
        neg["status"] = "acordo_pronto"
        neg["coach_reply"] = f"Aceito a contraproposta de R$ {sal * 1000:.0f} mil/mês por {yrs} ano(s)! Pode confirmar a assinatura."
        return True, f"{neg['coach_name']} aceitou sua contraproposta! Clique em 'Assinar Contrato' para fechar."

    neg["patience"] = int(neg.get("patience", 1)) - 1
    if neg["patience"] <= 0 or ratio < 0.72:
        name = neg["coach_name"]
        fb["coach_negotiation"] = None
        return False, f"{name} considerou a contraproposta insuficiente e encerrou as negociações."

    new_ask = round(max(sal, asked * 0.94), 2)
    neg["salary_asked"] = new_ask
    neg["coach_reply"] = (
        f"Não chego a esse valor, mas posso baixar minha pedida para R$ {new_ask * 1000:.0f} mil/mês "
        f"({neg['years_asked']} ano(s))" + (" mantendo minhas exigências esportivas." if not accept_promises else ".")
    )
    return True, f"{neg['coach_name']} recusou a contraproposta, mas flexibilizou para R$ {new_ask * 1000:.0f}k/mês."


def finalize_coach_negotiation(state: dict) -> tuple[bool, str]:
    """Assina o contrato negociado, paga multas e agenda chegada do técnico em 2 a 7 dias (com interino no intervalo)."""
    fb = state["football"]
    fin = state["finance"]
    neg = fb.get("coach_negotiation")
    if not neg:
        return False, "Nenhuma negociação ativa para assinar."

    total_cost = round(float(neg["current_coach_multa"]) + float(neg["club_release_clause"]), 2)
    if fin["cash"] < total_cost:
        return False, (
            f"Caixa insuficiente para pagar R$ {total_cost:.1f} mi "
            f"(multa atual R$ {neg['current_coach_multa']:.1f} mi + rescisão clube anterior R$ {neg['club_release_clause']:.1f} mi)."
        )

    if total_cost > 0:
        fin["cash"] = round(fin["cash"] - total_cost, 2)
        fin["dre_ytd"]["operacao_futebol"] = round(fin["dre_ytd"]["operacao_futebol"] + total_cost, 2)
        fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + total_cost, 2)
        fin["ytd_exp"]["Operação do futebol"] = round(fin["ytd_exp"].get("Operação do futebol", 0.0) + total_cost, 2)

    old_coach = deepcopy(fb["coach"])
    cand = deepcopy(neg["candidate"])
    cand["salary"] = round(float(neg["salary_asked"]), 2)
    cand["contract_end"] = state["season"] + int(neg["years_asked"])
    cand["confidence"] = 78
    cand["satisfaction"] = 78
    cand["is_interim"] = False
    cand["rounds_below_20"] = 0
    cand["warned_below_35"] = False
    cand["pending_replacements"] = []
    cand["friction_log"] = []
    cand["promises"] = [p["id"] for p in neg.get("promises", [])]
    cand["promises_labels"] = [p["label"] for p in neg.get("promises", [])]
    cand.pop("current_club", None)
    cand.pop("release_clause", None)
    cand.pop("project_stability", None)

    pool = fb.setdefault("coach_market", create_initial_coach_market())
    pool = [c for c in pool if c["name"] != cand["name"]]
    if not old_coach.get("is_interim"):
        old_coach["current_club"] = None
        old_coach["release_clause"] = 0.0
        old_coach["project_stability"] = 0
        old_coach.setdefault("id", f"c_old_{random.randint(100, 999)}")
        if not any(c["name"] == old_coach["name"] for c in pool):
            pool.append(old_coach)
        _install_interim_coach(state)
    fb["coach_market"] = pool

    days_wait = random.randint(2, 7)
    fb["pending_coach_arrival"] = {
        "coach": cand,
        "days_left": days_wait,
        "total_days": days_wait,
        "total_cost": total_cost,
        "old_coach_name": old_coach["name"],
    }
    fb["coach_negotiation"] = None

    prof = "Adaptável" if cand["adaptability"] >= 65 else ("Moderado" if cand["adaptability"] >= 42 else "Teimoso")
    msg = (
        f"CONTRATO ASSINADO: {cand['name']} ({cand['preferred_formation']}, {prof}) chegará ao CT em {days_wait} dias "
        f"(até {cand['contract_end']}, R$ {cand['salary'] * 1000:.0f}k/mês, multas R$ {total_cost:.1f} mi). "
        f"Milton Cruz (Interino) comanda os treinos até a apresentação."
    )
    return True, msg


def cancel_coach_negotiation(state: dict) -> tuple[bool, str]:
    fb = state["football"]
    neg = fb.get("coach_negotiation")
    fb["coach_negotiation"] = None
    if not neg:
        return True, "Nenhuma negociação ativa."
    return True, f"Negociação com {neg['coach_name']} encerrada."


# ---------------------------------------------------------------- v8.0: Atrito, Homens de Confiança e Pedido de Demissão
def coach_satisfaction_status(sat: int) -> dict:
    s = int(sat)
    if s >= 65:
        return {"state": "ALINHADO", "label": "Alinhado com a Diretoria", "tone": "good"}
    if s >= 35:
        return {"state": "DESCONFORTO", "label": "Desconforto / Atenção", "tone": "blue"}
    if s >= 20:
        return {"state": "TENSAO", "label": "Tensão Visível (< 35)", "tone": "warn"}
    if s >= 10:
        return {"state": "RISCO_DEMISSAO", "label": "Risco de Pedido de Demissão (< 20)", "tone": "bad"}
    return {"state": "RUPTURA", "label": "PONTO DE RUPTURA (< 10 • Risco de Explosão na Imprensa)", "tone": "bad"}


def ensure_coach_v8(state: dict) -> dict:
    coach = state["football"]["coach"]
    base_sat = int(coach.get("satisfaction", coach.get("confidence", 72)))
    coach["satisfaction"] = max(0, min(100, base_sat))
    coach["confidence"] = coach["satisfaction"]
    coach.setdefault("is_interim", False)
    coach.setdefault("trusted_player_ids", [])
    coach.setdefault("pending_replacements", [])
    coach.setdefault("rounds_below_20", 0)
    coach.setdefault("warned_below_35", False)
    coach.setdefault("friction_log", [])
    if not coach["trusted_player_ids"]:
        refresh_coach_trusted_players(state)
    return coach


def refresh_coach_trusted_players(state: dict) -> list[int]:
    """Define os 6–7 Jogadores de Confiança / Inegociáveis do treinador (titularidade, OVR e rendimento)."""
    fb = state["football"]
    coach = fb["coach"]
    slots = data.FORMATIONS.get(coach.get("preferred_formation", "4-3-3"), data.FORMATIONS["4-3-3"])
    needed_pos = set(slots)
    avail = [p for p in fb["squad"] if not p.get("separated")]
    if not avail:
        coach["trusted_player_ids"] = []
        return []

    def pillar_score(p: dict) -> float:
        avg_r = (float(p.get("rating_sum_season", 0.0)) / max(1, int(p.get("rated_apps_season", 0)))) if p.get("rated_apps_season") else 6.8
        pos_bonus = 2.5 if p["pos"] in needed_pos else 0.0
        vet_bonus = 1.5 if (coach.get("youth_trust", 70) < 55 and p["age"] >= 27) else (1.5 if (coach.get("youth_trust", 70) >= 76 and p.get("cotia")) else 0.0)
        return p["ovr"] * 1.15 + (avg_r - 6.5) * 4.5 + min(4.0, p.get("apps", 0) * 0.15) + pos_bonus + vet_bonus

    ranked = sorted(avail, key=pillar_score, reverse=True)
    # Pega os principais pilares (OVR >= 71 ou top 6 do elenco)
    trusted = [p["id"] for p in ranked if p["ovr"] >= 71][:7]
    if len(trusted) < 5:
        trusted = [p["id"] for p in ranked[:6]]
    coach["trusted_player_ids"] = trusted
    return trusted


def _push_inbox_alert(state: dict, subject: str, body: str, sender_name: str, sender_role: str) -> None:
    mid = int(state.get("next_msg_id", 1))
    state["next_msg_id"] = mid + 1
    state.setdefault("messages", []).insert(0, {
        "id": mid,
        "date": state["date"],
        "read": False,
        "status": "informativa",
        "reply_note": None,
        "sender_type": "tecnico",
        "sender_name": sender_name,
        "sender_role": sender_role,
        "subject": subject,
        "body": body,
        "deep_link": {"label": "Ver Relação com Técnico →", "screen": "tecnico", "sub": "tatica"},
        "choices": [],
    })
    state["messages"] = state["messages"][:40]


def adjust_coach_satisfaction(state: dict, delta: int, reason: str, send_inbox_on_alert: bool = True) -> list[str]:
    """Altera `coachSatisfaction` (0–100), registra histórico de atrito e dispara alertas privados quando < 35."""
    coach = ensure_coach_v8(state)
    if coach.get("is_interim"):
        return []
    old_sat = int(coach["satisfaction"])
    new_sat = max(0, min(100, old_sat + int(delta)))
    coach["satisfaction"] = new_sat
    coach["confidence"] = new_sat

    if delta != 0:
        log = coach.setdefault("friction_log", [])
        log.insert(0, {"date": state["date"], "delta": int(delta), "sat": new_sat, "reason": reason})
        coach["friction_log"] = log[:10]

    notes = []
    if new_sat >= 38:
        coach["warned_below_35"] = False
    if new_sat >= 20:
        coach["rounds_below_20"] = 0

    if send_inbox_on_alert and new_sat < 35 and (old_sat >= 35 or (new_sat < 20 and old_sat >= 20)):
        coach["warned_below_35"] = True
        tone_hdr = "ULTIMATO DE BASTIDOR" if new_sat < 20 else "ALERTA PRIVADO DURO"
        subj = f"[{tone_hdr}] Insatisfação grave de {coach['name']} ({new_sat}/100)"
        body = (
            f"Presidente, solicitei esta conversa reservada porque nosso ambiente de trabalho chegou ao limite "
            f"(Satisfação atual: {new_sat}/100 — último episódio: {reason}). "
            + (
                "Se continuarmos desmontando o time ou descumprindo o combinado, entregarei meu cargo a qualquer rodada."
                if new_sat < 20 else
                "Preciso de respaldo real, reposição das peças vendidas e coerência no planejamento esportivo."
            )
        )
        _push_inbox_alert(state, subj, body, coach["name"], "Treinador Principal • CT da Barra Funda")
        notes.append(f"{tone_hdr}: {coach['name']} enviou cobrança dura na Caixa de Entrada (Satisfação {new_sat}/100)!")
    return notes


def register_trusted_player_departure(state: dict, player: dict, departure_kind: str) -> list[str]:
    """Penaliza `coachSatisfaction` ao negociar/afastar/rescindir peça de confiança sem reposição prévia."""
    coach = ensure_coach_v8(state)
    if coach.get("is_interim"):
        return []
    trusted_ids = set(coach.get("trusted_player_ids", []))
    if player["id"] not in trusted_ids:
        return []

    coach["trusted_player_ids"] = [pid for pid in coach["trusted_player_ids"] if pid != player["id"]]
    hit = -16 if player["ovr"] >= 74 else -13
    if departure_kind == "emprestimo":
        hit = -10
    elif departure_kind == "afastamento":
        hit = -14

    notes = adjust_coach_satisfaction(
        state, hit, f"Saída/afastamento de peça de confiança ({player['name']}, {player['pos']} OVR {player['ovr']}) sem aval",
    )
    # Registra exigência concreta de reposição na mesma posição em até 45 dias!
    coach.setdefault("pending_replacements", []).append({
        "pos": player["pos"],
        "min_ovr": max(70, int(player["ovr"]) - 2),
        "lost_name": player["name"],
        "days_left": 45,
    })
    _push_inbox_alert(
        state,
        f"Cobrança de Reposição Imediata — vaga de {player['name']} ({player['pos']})",
        (
            f"Perder {player['name']} ({player['pos']}, OVR {player['ovr']}) desmonta a espinha dorsal do time ({hit} Satisfação → {coach['satisfaction']}/100). "
            f"Exijo a contratação de um {player['pos']} de nível equivalente (OVR ≥ {max(70, int(player['ovr']) - 2)}) em até 45 dias."
        ),
        coach["name"],
        "Treinador Principal • CT da Barra Funda",
    )
    notes.append(
        f"ATRITO NO CT: {player['name']} era Homem de Confiança de {coach['name']} ({hit} Satisfação → {coach['satisfaction']}/100; "
        f"reposição de {player['pos']} OVR ≥ {max(70, int(player['ovr']) - 2)} cobrada em 45 dias)!"
    )
    refresh_coach_trusted_players(state)
    return notes


def fulfill_replacement_on_signing(state: dict, new_player: dict) -> str | None:
    """Verifica se um reforço contratado atende uma cobrança de reposição pendente do treinador."""
    coach = ensure_coach_v8(state)
    reqs = coach.get("pending_replacements", [])
    if not reqs:
        return None
    matched_idx = next(
        (i for i, r in enumerate(reqs) if r["pos"] == new_player["pos"] and new_player["ovr"] >= r["min_ovr"]),
        None,
    )
    if matched_idx is None:
        return None
    done = reqs.pop(matched_idx)
    adjust_coach_satisfaction(
        state, +6, f"Reposição cumprida ({new_player['name']} p/ vaga de {done['lost_name']})", send_inbox_on_alert=False,
    )
    refresh_coach_trusted_players(state)
    return (
        f"{coach['name']} aprovou {new_player['name']} como reposição à altura de {done['lost_name']} "
        f"(+6 Satisfação → {coach['satisfaction']}/100)!"
    )


def _execute_coach_resignation(state: dict, with_press_blast: bool) -> list[str]:
    """Executa pedido de demissão do treinador SEM multa rescisória (com ou sem explosão na imprensa) e assume interino."""
    from . import commercial as _com, politics as _pol

    fb = state["football"]
    old_coach = deepcopy(fb["coach"])
    c_name = old_coach["name"]
    notes = []

    if with_press_blast:
        trust_hit = _com.apply_trust_shock(state, -9.5)
        state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 6)
        state["politics"]["impeachment_risk"] = min(100, state["politics"]["impeachment_risk"] + 7)
        for fac in state["politics"]["factions"]:
            _pol.shift_faction_support(state, fac["id"], -4.5 if fac["id"] != "oposicao" else -7.0)

        headline = (
            f"BOMBA NO MORUMBIS! {c_name} dispara contra a gestão em coletiva ('desmonte de elenco e promessas quebradas') "
            f"e PEDE DEMISSÃO sem multa! (Confiança {trust_hit:+.1f} • Apoio CD em queda • Milton Cruz assume interinamente)."
        )
        _push_inbox_alert(
            state,
            f"CRISE INSTITUCIONAL: {c_name} ataca a diretoria na imprensa e entrega o cargo!",
            (
                f"Em entrevista explosiva após deixar o CT, {c_name} acusou a Presidência de interferência, falta de palavra "
                f"nas reposições e metas incompatíveis com o investimento. O episódio derrubou a Confiança Geral ({trust_hit:+.1f}), "
                f"agitou conselheiros da oposição e deixou a equipe sob comando interino sem custo de multa rescisória. "
                f"Contrate um novo treinador em 'Técnico & Tática → Mercado'."
            ),
            "Assessoria de Imprensa & Chefe de Gabinete",
            "Gabinete da Presidência • MorumBIS",
        )
        notes.append(headline)
    else:
        state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 3)
        headline = (
            f"PEDIDO DE DEMISSÃO: desgastado com a diretoria (Satisfação {old_coach.get('satisfaction', 12)}/100), "
            f"{c_name} entregou o cargo sem cobrar multa rescisória. Auxiliar permanente assume interinamente!"
        )
        _push_inbox_alert(
            state,
            f"Carta de Demissão: {c_name} entrega o cargo sem multa rescisória",
            (
                f"Alegando desgaste acumulado na condução do departamento de futebol, {c_name} formalizou seu pedido de demissão "
                f"sem ônus rescisório ao São Paulo FC. O auxiliar fixo Milton Cruz assume interinamente até a contratação de um novo técnico."
            ),
            c_name,
            "Ex-Treinador • Desligamento Voluntário",
        )
        notes.append(headline)

    # Devolve o técnico demissionário ao pool livre
    pool = fb.setdefault("coach_market", create_initial_coach_market())
    old_coach["current_club"] = None
    old_coach["release_clause"] = 0.0
    old_coach["project_stability"] = 0
    old_coach.setdefault("id", f"c_res_{random.randint(100, 999)}")
    if not any(c["name"] == c_name for c in pool):
        pool.append(old_coach)

    # Assume auxiliar permanente interino (sem multa para substituir!)
    fb["coach"] = {
        "name": "Milton Cruz (Interino)",
        "age": 62,
        "nationality": "Brasil",
        "tatica": 68,
        "motivacao": 71,
        "gestao_elenco": 70,
        "adaptability": 60,
        "youth_trust": 70,
        "preferred_formation": "4-2-3-1",
        "secondary_formations": ["4-4-2", "4-3-3"],
        "preferred_style": "equilibrado",
        "preferred_mentality": "balanceada",
        "salary": 0.25,
        "contract_end": state["season"],
        "confidence": 70,
        "satisfaction": 70,
        "is_interim": True,
        "trusted_player_ids": [],
        "pending_replacements": [],
        "rounds_below_20": 0,
        "warned_below_35": False,
        "friction_log": [],
        "promises": [],
        "promises_labels": [],
        "bio": "Comissão técnica permanente do clube comandando interinamente até a chegada do novo treinador efetivo (substituição sem multa).",
    }
    return notes


def tick_coach_promises_and_resignation(state: dict, days: int = 1, after_match: bool = False) -> list[str]:
    """Atualiza prazos de reposição prometida e avalia a máquina de estados de pedido de demissão (<20 e <10)."""
    coach = ensure_coach_v8(state)
    if coach.get("is_interim"):
        return []
    notes = []

    # 1. Contagem regressiva de reposições cobradas
    still_pending = []
    for req in coach.get("pending_replacements", []):
        req["days_left"] = int(req.get("days_left", 45)) - int(days)
        if req["days_left"] <= 0:
            n_exp = adjust_coach_satisfaction(
                state, -10, f"Prazo esgotado sem repor a saída de {req['lost_name']} ({req['pos']})",
            )
            notes.extend(n_exp)
            notes.append(
                f"PROMESSA DESCUMPRIDA: esgotou o prazo de 45 dias sem repor {req['lost_name']} ({req['pos']}) → -10 Satisfação de {coach['name']}!"
            )
        else:
            still_pending.append(req)
    coach["pending_replacements"] = still_pending

    # 2. Avaliação por rodada de < 20 (chance crescente) e < 10 (ponto de ruptura + explosão na imprensa!)
    if after_match:
        sat = int(coach["satisfaction"])
        if sat < 10:
            coach["rounds_below_20"] = int(coach.get("rounds_below_20", 0)) + 1
            rupture_prob = min(0.85, 0.36 + (10 - sat) * 0.05 + coach["rounds_below_20"] * 0.04)
            if random.random() < rupture_prob:
                # Personalidade teimosa/intensa (baixa adaptabilidade ou alta motivação) tem maior chance de explodir na coletiva!
                press_prob = 0.78 if coach.get("adaptability", 60) < 50 else 0.48
                notes.extend(_execute_coach_resignation(state, with_press_blast=(random.random() < press_prob)))
        elif sat < 20:
            coach["rounds_below_20"] = int(coach.get("rounds_below_20", 0)) + 1
            resign_prob = min(0.45, 0.04 + coach["rounds_below_20"] * 0.03)
            if random.random() < resign_prob:
                notes.extend(_execute_coach_resignation(state, with_press_blast=False))

    return notes


def _install_interim_coach(state: dict) -> dict:
    """Instala Milton Cruz (Interino) no comando técnico temporariamente (sem multa)."""
    fb = state["football"]
    interim = {
        "name": "Milton Cruz (Interino)",
        "age": 62,
        "nationality": "Brasil",
        "tatica": 68,
        "motivacao": 71,
        "gestao_elenco": 70,
        "adaptability": 60,
        "youth_trust": 70,
        "preferred_formation": "4-2-3-1",
        "secondary_formations": ["4-4-2", "4-3-3"],
        "preferred_style": "equilibrado",
        "preferred_mentality": "balanceada",
        "salary": 0.25,
        "contract_end": state["season"],
        "confidence": 70,
        "satisfaction": 70,
        "is_interim": True,
        "interim_days": 0,
        "interim_alerted_30d": False,
        "trusted_player_ids": [],
        "pending_replacements": [],
        "rounds_below_20": 0,
        "warned_below_35": False,
        "friction_log": [],
        "promises": [],
        "promises_labels": [],
        "bio": "Comissão técnica permanente do clube comandando interinamente até a chegada do novo treinador efetivo (substituição sem multa).",
    }
    fb["coach"] = interim
    return interim


def dismiss_current_coach(state: dict) -> tuple[bool, str]:
    """Demite o treinador atual imediatamente (sem precisar contratar substituto na hora) e ativa o interino."""
    fb = state["football"]
    fin = state["finance"]
    old_coach = deepcopy(fb["coach"])
    if old_coach.get("is_interim"):
        return False, "O comando já está com o Técnico Interino (sem vínculo efetivo para demitir)."

    multa = round(float(old_coach.get("salary", 0.9)) * 6.0, 2)
    if fin["cash"] < multa:
        return False, f"Caixa insuficiente para pagar a multa rescisória de {old_coach['name']} (R$ {multa:.1f} mi)."

    fin["cash"] = round(fin["cash"] - multa, 2)
    fin["dre_ytd"]["operacao_futebol"] = round(fin["dre_ytd"]["operacao_futebol"] + multa, 2)
    fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + multa, 2)
    fin["ytd_exp"]["Operação do futebol"] = round(fin["ytd_exp"].get("Operação do futebol", 0.0) + multa, 2)

    pool = fb.setdefault("coach_market", create_initial_coach_market())
    old_coach["current_club"] = None
    old_coach["release_clause"] = 0.0
    old_coach["project_stability"] = 0
    old_coach.setdefault("id", f"c_dis_{random.randint(100, 999)}")
    if not any(c["name"] == old_coach["name"] for c in pool):
        pool.append(old_coach)
    fb["coach_market"] = pool

    _install_interim_coach(state)
    if old_coach.get("confidence", 65) >= 72:
        state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 2)

    _push_inbox_alert(
        state,
        f"Demissão Executada: {old_coach['name']} deixa o comando",
        (
            f"O clube encerrou o vínculo de {old_coach['name']} mediante pagamento de multa rescisória de R$ {multa:.1f} mi.\n\n"
            f"Milton Cruz assume interinamente até a contratação e apresentação de um novo técnico no mercado."
        ),
        "Diretoria de Futebol",
        "Comunicação Oficial",
    )
    return True, f"{old_coach['name']} demitido (multa R$ {multa:.1f} mi). Milton Cruz (Interino) assumiu o comando."


def tick_coach_arrival_daily(state: dict, days: int = 1) -> list[str]:
    """Atualiza contagem regressiva de chegada de novo técnico (2–7 dias) e alerta de interino > 30 dias."""
    fb = state["football"]
    notes = []
    pending = fb.get("pending_coach_arrival")
    if pending:
        pending["days_left"] = int(pending.get("days_left", 1)) - int(days)
        if pending["days_left"] <= 0:
            cand = deepcopy(pending["coach"])
            fb["coach"] = cand
            fb["pending_coach_arrival"] = None
            refresh_coach_trusted_players(state)
            c_flags = state.setdefault("communication_flags", {})
            for pid in cand.get("promises", []):
                c_flags[f"coach_promise_{pid}"] = state["date"]
            _push_inbox_alert(
                state,
                f"Apresentação no CT: {cand['name']} assume o São Paulo",
                (
                    f"Após concluir a transição, {cand['name']} se apresentou hoje no CT da Barra Funda e já comanda o elenco "
                    f"(esquema base {cand['preferred_formation']}).\n\n"
                    f"A coletiva de apresentação está pronta para ser conduzida."
                ),
                cand["name"],
                "Novo Treinador",
            )
            state["press_conference"] = create_press_conference(
                state,
                "coach_presentation",
                {"name": cand["name"], "formation": cand["preferred_formation"], "style": cand.get("preferred_style", "equilibrado")},
            )
            notes.append(f"APRESENTAÇÃO: {cand['name']} chegou ao CT da Barra Funda e assumiu o comando!")
        return notes

    coach = fb.get("coach", {})
    if coach.get("is_interim"):
        coach["interim_days"] = int(coach.get("interim_days", 0)) + int(days)
        if coach["interim_days"] > 30 and not coach.get("interim_alerted_30d"):
            coach["interim_alerted_30d"] = True
            state["metrics"]["torcida"] = max(5, state["metrics"]["torcida"] - 2)
            _push_inbox_alert(
                state,
                "Pressão Externa: Mais de 30 dias com Técnico Interino",
                (
                    f"O São Paulo completou {coach['interim_days']} dias sob comando interino de Milton Cruz. "
                    f"Conselheiros, imprensa e torcida cobram a definição de um treinador efetivo no Mercado de Técnicos "
                    f"para evitar perda de padrão tático na sequência da temporada."
                ),
                "Assessoria de Imprensa & Futebol",
                "Alerta de Gestão",
            )
            notes.append("ALERTA: Mais de 30 dias sob comando interino geram pressão por definição de técnico efetivo.")
    return notes


def maybe_trigger_spontaneous_application(state: dict) -> bool:
    """Rara candidatura espontânea de técnico livre via Inbox (no máximo 1 vez por ano)."""
    fb = state["football"]
    season = int(state.get("season", 2026))
    if fb.get("last_spontaneous_coach_year") == season:
        return False
    coach = fb.get("coach", {})
    if not coach.get("is_interim") and int(coach.get("satisfaction", 72)) >= 48:
        return False
    if random.random() > 0.22:
        return False

    pool = fb.setdefault("coach_market", create_initial_coach_market())
    free_coaches = [c for c in pool if not c.get("current_club")]
    if not free_coaches:
        return False
    cand = random.choice(free_coaches)
    fb["last_spontaneous_coach_year"] = season
    _push_inbox_alert(
        state,
        f"Candidatura Espontânea: Estafe de {cand['name']} procura o clube",
        (
            f"Representantes do técnico {cand['name']} ({cand['nationality']}, {cand['preferred_formation']}) entraram em contato "
            f"com a presidência manifestando interesse imediato em assumir o projeto esportivo do São Paulo.\n\n"
            f"• Tática: {cand['tatica']} | Motivação: {cand['motivacao']} | Pretensão base: R$ {cand['salary'] * 1000:.0f}k/mês\n"
            f"• Perfil: {cand['bio']}\n\n"
            f"Você pode abrir negociação diretamente na aba Futebol → Mercado de Técnicos."
        ),
        f"Estafe de {cand['name']}",
        "Candidatura Espontânea",
    )
    return True


PRESS_POSTURES = {
    "ambicioso": {"label": "Ambicioso", "torcida": 3, "morale": 2, "gov": -1, "desc": "Cobra títulos, eleva expectativa e empolga arquibancada."},
    "pragmatico": {"label": "Pragmático", "torcida": 1, "morale": 1, "gov": 2, "desc": "Pés no chão, foco em trabalho e equilíbrio financeiro."},
    "corporativo": {"label": "Corporativo", "torcida": 0, "morale": 1, "gov": 3, "desc": "Discurso institucional alinhado ao Conselho e patrocinadores."},
    "provocativo": {"label": "Provocativo", "torcida": 4, "morale": 3, "gov": -3, "desc": "Blindagem agressiva e recado aos rivais; polariza imprensa."},
}


def create_press_conference(state: dict, kind: str, subject_data: dict) -> dict:
    """Gera coletiva de imprensa ágil (2 a 3 perguntas) para apresentação de técnico ou reforço."""
    name = subject_data.get("name", "Reforço")
    if kind == "coach_presentation":
        title = f"Coletiva de Apresentação — {name}"
        subtitle = f"Novo treinador assume o comando técnico ({subject_data.get('formation', '4-2-3-1')})."
        questions = [
            {
                "id": "q1",
                "reporter": "Repórter (Setorista do MorumBIS)",
                "text": f"Presidente, o que motivou a escolha por {name} e qual é o objetivo esportivo imediato desta comissão?",
            },
            {
                "id": "q2",
                "reporter": "Comentarista de TV",
                "text": "A torcida espera futebol ofensivo, mas o orçamento exige responsabilidade. Como equilibrar resultado e sustentabilidade?",
            },
            {
                "id": "q3",
                "reporter": "Portal Esportivo",
                "text": "Cotia terá espaço com o novo treinador ou a prioridade será o elenco principal já formado?",
            },
        ]
    else:
        pos = subject_data.get("pos", "atleta")
        ovr = subject_data.get("ovr", 75)
        title = f"Apresentação Oficial — {name} ({pos})"
        subtitle = f"Coletiva de imprensa do reforço tricolor (Nível {ovr})."
        questions = [
            {
                "id": "q1",
                "reporter": "Setorista Tricolor",
                "text": f"Presidente, {name} chega sob grande expectativa para o setor ({pos}). O que ele acrescenta ao time titular?",
            },
            {
                "id": "q2",
                "reporter": "Rádio Esportiva",
                "text": "O investimento feito nesta contratação pressiona por títulos já nesta temporada?",
            },
        ]
    return {
        "id": f"press_{state['date']}_{random.randint(100, 999)}",
        "kind": kind,
        "title": title,
        "subtitle": subtitle,
        "subject": subject_data,
        "questions": questions,
        "postures": PRESS_POSTURES,
    }


def answer_press_conference(state: dict, answers: list[str] | None = None, delegated: bool = False) -> tuple[bool, str]:
    """Resolve coletiva de imprensa com base nas posturas escolhidas (ou delegada à assessoria)."""
    pc = state.get("press_conference")
    if not pc:
        return False, "Nenhuma coletiva de imprensa pendente."

    if delegated:
        state["press_conference"] = None
        state["metrics"]["governanca"] = min(100, int(state["metrics"]["governanca"]) + 1)
        return True, f"Coletiva '{pc['title']}' delegada à Comunicação (+1 Governança, repercussão neutra)."

    chosen = answers or ["pragmatico"] * len(pc.get("questions", []))
    t_delta, m_delta, g_delta = 0, 0, 0
    labels = []
    for p_key in chosen[:len(pc.get("questions", []))]:
        p = PRESS_POSTURES.get(p_key, PRESS_POSTURES["pragmatico"])
        t_delta += p["torcida"]
        m_delta += p["morale"]
        g_delta += p["gov"]
        labels.append(p["label"])

    # Normaliza impacto para manter equilíbrio (entre -4 e +6)
    t_delta = max(-4, min(6, int(round(t_delta * 0.65))))
    m_delta = max(-3, min(5, int(round(m_delta * 0.6))))
    g_delta = max(-5, min(5, int(round(g_delta * 0.7))))

    state["metrics"]["torcida"] = max(5, min(100, int(state["metrics"]["torcida"]) + t_delta))
    state["metrics"]["governanca"] = max(5, min(100, int(state["metrics"]["governanca"]) + g_delta))
    for p in state["football"]["squad"]:
        if not p.get("separated"):
            p["morale"] = max(15, min(98, int(p["morale"]) + m_delta))

    state["press_conference"] = None
    return True, (
        f"Coletiva encerrada ({', '.join(labels)}): "
        f"Torcida {t_delta:+d}, Moral do Elenco {m_delta:+d}, Governança/Imprensa {g_delta:+d}."
    )


def skip_press_conference(state: dict) -> tuple[bool, str]:
    return answer_press_conference(state, delegated=True)


