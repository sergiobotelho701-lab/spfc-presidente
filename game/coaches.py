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
            # Risco de demissão quando estabilidade cai abaixo de 46
            if cm.get("project_stability", 65) < 46 and random.random() < 0.45:
                old_c = cm["current_club"]
                cm["current_club"] = None
                cm["release_clause"] = 0.0
                cm["project_stability"] = 0
                notes.append(f"Mercado de Técnicos: {cm['name']} foi demitido do {old_c} e está livre sem multa.")
        else:
            # Desempregado pode ser contratado por outro clube brasileiro
            if sa_clubs and random.random() < 0.14:
                busy = {x["current_club"] for x in pool if x.get("current_club")}
                avail = [c for c in sa_clubs if c not in busy and c != "São Paulo"]
                if avail:
                    target_c = random.choice(avail)
                    cm["current_club"] = target_c
                    cm["release_clause"] = round(cm["salary"] * random.uniform(4.5, 8.0), 1)
                    cm["project_stability"] = random.randint(58, 76)
                    notes.append(f"Mercado de Técnicos: {target_c} anunciou a contratação de {cm['name']}.")

    # 2. Surge ocasionalmente um novo nome emergente (mantém pool entre 13 e 17 técnicos vivos)
    if len(pool) < 16 and random.random() < 0.25:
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

    # Monta exigências concretas de negociação
    employed_mult = 1.24 if club else 1.0
    salary_asked = round(cand["salary"] * employed_mult * random.uniform(0.96, 1.08), 2)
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

    current_multa = round(fb["coach"]["salary"] * 3.0, 1)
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

    # Avaliação do treinador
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

    # Técnico cede um pouco e faz última pedida
    new_ask = round(max(sal, asked * 0.94), 2)
    neg["salary_asked"] = new_ask
    neg["coach_reply"] = (
        f"Não chego a esse valor, mas posso baixar minha pedida para R$ {new_ask * 1000:.0f} mil/mês "
        f"({neg['years_asked']} ano(s))" + (" mantendo minhas exigências esportivas." if not accept_promises else ".")
    )
    return True, f"{neg['coach_name']} recusou a contraproposta, mas flexibilizou para R$ {new_ask * 1000:.0f}k/mês."


def finalize_coach_negotiation(state: dict) -> tuple[bool, str]:
    """Assina o contrato negociado, paga multas (técnico atual + clube anterior) e assume o comando."""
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

    fin["cash"] = round(fin["cash"] - total_cost, 2)
    fin["dre_ytd"]["operacao_futebol"] = round(fin["dre_ytd"]["operacao_futebol"] + total_cost, 2)
    fin["cf_ytd"]["saidas_operacional"] = round(fin["cf_ytd"]["saidas_operacional"] + total_cost, 2)
    fin["ytd_exp"]["Operação do futebol"] = round(fin["ytd_exp"].get("Operação do futebol", 0.0) + total_cost, 2)

    old_coach = deepcopy(fb["coach"])
    cand = deepcopy(neg["candidate"])
    cand["salary"] = round(float(neg["salary_asked"]), 2)
    cand["contract_end"] = state["season"] + int(neg["years_asked"])
    cand["confidence"] = 78
    cand["promises"] = [p["id"] for p in neg.get("promises", [])]
    cand["promises_labels"] = [p["label"] for p in neg.get("promises", [])]
    cand.pop("current_club", None)
    cand.pop("release_clause", None)
    cand.pop("project_stability", None)

    # Devolve ex-treinador do SPFC para o pool livre de mercado!
    pool = fb.setdefault("coach_market", create_initial_coach_market())
    pool = [c for c in pool if c["name"] != cand["name"]]
    old_coach["current_club"] = None
    old_coach["release_clause"] = 0.0
    old_coach["project_stability"] = 0
    old_coach.setdefault("id", f"c_old_{random.randint(100, 999)}")
    if not any(c["name"] == old_coach["name"] for c in pool):
        pool.append(old_coach)
    fb["coach_market"] = pool

    fb["coach"] = cand
    fb["coach_negotiation"] = None
    # Registra promessas nas flags de comunicação procedural
    c_flags = state.setdefault("communication_flags", {})
    for pid in cand["promises"]:
        c_flags[f"coach_promise_{pid}"] = state["date"]

    prof = "Adaptável" if cand["adaptability"] >= 65 else ("Moderado" if cand["adaptability"] >= 42 else "Teimoso")
    msg = (
        f"NOVO TREINADOR: {cand['name']} ({cand['preferred_formation']}, {prof}) assinou até {cand['contract_end']} "
        f"por R$ {cand['salary'] * 1000:.0f}k/mês (custo total multas: R$ {total_cost:.1f} mi). "
        f"{old_coach['name']} dispensado."
    )
    return True, msg


def cancel_coach_negotiation(state: dict) -> tuple[bool, str]:
    fb = state["football"]
    neg = fb.get("coach_negotiation")
    fb["coach_negotiation"] = None
    if not neg:
        return True, "Nenhuma negociação ativa."
    return True, f"Negociação com {neg['coach_name']} encerrada."
