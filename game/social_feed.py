"""Rede Social Oficial do São Paulo FC — Timeline & Comentários Contextuais de Torcedores (v8.1).

Substitui o "Feed do Clube" por um perfil oficial (@SaoPauloFC) onde eventos reais do clube
(resultados de jogos, contratações, vendas, balanços financeiros, reformas, shows e crises)
geram postagens oficiais acompanhadas de 3 a 5 comentários de torcedores reagindo ao humor
real da torcida, sequência esportiva, trabalho do técnico e gestão presidencial.
"""

from __future__ import annotations

import random
from typing import Any


FAN_PROFILES = [
    {"handle": "@TricolorMorumbi", "name": "Thiago SPFC", "bias": "exigente"},
    {"handle": "@Soberano_1930", "name": "Carla Mendes", "bias": "otimista"},
    {"handle": "@ArquibancadaSul", "name": "Bruno K.", "bias": "apaixonado"},
    {"handle": "@DadosTricolor", "name": "Matheus Analytics", "bias": "analitico"},
    {"handle": "@VozDoMorumbis", "name": "Renata Oliveira", "bias": "critico"},
    {"handle": "@CotiaSempre", "name": "Lucas Base", "bias": "base"},
    {"handle": "@FinanceiroSPFC", "name": "Eduardo F.", "bias": "fiscal"},
    {"handle": "@RaizTricolor92", "name": "Marcelo 92/93", "bias": "tradicional"},
    {"handle": "@IndependenteLeste", "name": "Rafael Souza", "bias": "apaixonado"},
    {"handle": "@PaulaTricolor", "name": "Paula S.", "bias": "equilibrada"},
    {"handle": "@CornetaDoMorumbi", "name": "Diego Corneta", "bias": "critico"},
    {"handle": "@SPFCNewsOfc", "name": "João Pedro", "bias": "analitico"},
]


def _mood_bucket(state: dict) -> str:
    torcida = int(state.get("metrics", {}).get("torcida", 55))
    fb = state.get("football", {})
    losses = int(fb.get("consecutive_losses", 0))
    streak = int(fb.get("streak", 0))
    fin = state.get("finance", {})
    if fin.get("salary_delay_months", 0) >= 2 or fin.get("transfer_ban") or losses >= 3 or torcida < 38:
        return "furiosa"
    if losses >= 2 or torcida < 50:
        return "desconfiada"
    if streak >= 3 or torcida >= 72:
        return "empolgada"
    return "equilibrada"


def _build_fan_comments(state: dict, category: str, text: str, post_kind: str) -> list[dict[str, Any]]:
    mood = _mood_bucket(state)
    fb = state.get("football", {})
    fin = state.get("finance", {})
    coach_name = fb.get("coach", {}).get("name", "o técnico")
    pres_name = state.get("president", "a diretoria")
    last_m = fb.get("last_match")
    low_txt = (text or "").lower()

    pool: list[tuple[str, str]] = []  # (sentiment, comment_text)

    if post_kind == "match" or category in ("Futebol", "Partida", "Resultado", "Título"):
        import re as _re
        outcome: str | None = None
        if any(w in low_txt for w in ("campeão", "título", "taça")):
            outcome = "title"
        else:
            m_sc = _re.search(r"([A-Za-zÀ-ÿ0-9\s\.\-]+?)\s+(\d+)\s*[×xX\-]\s*(\d+)\s+([A-Za-zÀ-ÿ0-9\s\.\-]+)", text or "")
            if m_sc:
                left_t = m_sc.group(1).strip().lower()
                g_l, g_r = int(m_sc.group(2)), int(m_sc.group(3))
                right_t = m_sc.group(4).strip().lower()
                if "são paulo" in left_t or "sao paulo" in left_t:
                    outcome = "win" if g_l > g_r else ("loss" if g_l < g_r else "draw")
                elif "são paulo" in right_t or "sao paulo" in right_t:
                    outcome = "win" if g_r > g_l else ("loss" if g_r < g_l else "draw")
            if outcome is None:
                if any(w in low_txt for w in ("vitória", "venceu", "bateu", "triunfo", "goleou")):
                    outcome = "win"
                elif any(w in low_txt for w in ("derrota", "perdeu", "eliminado", "caiu", "tropeço")):
                    outcome = "loss"
                else:
                    outcome = "draw"

        if outcome == "title":
            pool.extend([
                ("pos", f"É CAMPEÃO!! O MorumBIS vai abaixo hoje! Trabalho gigante do {coach_name}!"),
                ("pos", "Nunca duvidei dessa camisa! Três cores, uma só paixão!"),
                ("pos", f"Parabéns ao elenco e à gestão {pres_name}, título importantíssimo também pro caixa!"),
                ("neu", "Comemora hoje e já planeja a sequência porque o calendário não perdoa!"),
                ("pos", "Esse elenco merecia demais levantar essa taça!"),
            ])
        elif outcome == "win":
            pool.extend([
                ("pos", f"Boa vitória! O time de {coach_name} tá começando a encaixar de verdade."),
                ("pos", "Três pontos gigantes, a torcida empurrou do início ao fim!"),
                ("neu", "Gostei da postura, mas ainda precisamos cuidar do segundo tempo."),
                ("pos", "Quando a bola gira com intensidade ninguém segura o Tricolor no MorumBIS!"),
                ("neg" if mood == "furiosa" else "neu", "Venceu, mas não dá pra esquecer os problemas fora de campo."),
            ])
        elif outcome == "loss":
            pool.extend([
                ("neg", f"Inadmissível jogar desse jeito! {coach_name} precisa dar uma resposta imediata!"),
                ("neg", f"Acorda, {pres_name}! A torcida não aguenta mais ver o time apático assim."),
                ("neg", "Bota os garotos de Cotia pra correr, pelo menos têm vontade!"),
                ("neu", "Dia duro. Analisar os números sem terra arrasada, mas tem que cobrar no vestiário."),
                ("neg", "Mais um tropeço que pode custar caro na tabela e nas premiações do ano."),
            ])
        else:
            pool.extend([
                ("neu", "Empate com sabor amargo, dava pra ter matado o jogo antes."),
                ("neu", f"Ponto em jogo duro conta, mas {coach_name} precisa ajustar a finalização."),
                ("pos" if mood == "empolgada" else "neg", "O time competiu, agora é buscar a vitória na próxima rodada."),
                ("neu", "Arbitragem também picotou o jogo inteiro, difícil manter ritmo assim."),
            ])

    elif post_kind == "transfer" or category in ("Mercado", "Contratos", "Elenco", "Cotia"):
        if any(w in low_txt for w in ("contratado", "reforço", "anunciado", "promovido")):
            pool.extend([
                ("pos", "Reforço com perfil que o time precisava! Bem-vindo ao Tricolor!"),
                ("neu", "Só espero que tenha passado pelo filtro de dados do Scout e caiba no orçamento."),
                ("pos", f"Boa movimentação da gestão! Agora é dar ritmo com o {coach_name}."),
                ("neg" if mood in ("furiosa", "desconfiada") else "neu", "No papel parece bom, vamos ver em campo vestindo essa camisa."),
                ("pos", "Cotia + reforço pontual é o caminho certo!"),
            ])
        elif any(w in low_txt for w in ("vendido", "venda", "transferido", "saiu", "encerrou", "pré-contrato")):
            pool.extend([
                ("neg", "Vender titular no meio do ano sem reposição pronta é pedir pra sofrer!"),
                ("neu", "Se o dinheiro entrar direito e abater dívida bancária cara, faz sentido."),
                ("neg" if "gratuit" in low_txt or "pré-contrato" in low_txt else "neu", "Perder ativo de graça por demora na renovação não pode acontecer no SPFC!"),
                ("pos" if fin.get("cash", 0) < 35 else "neu", "Pelo menos entra caixa pra manter salários em dia."),
                ("neu", f"Quero ver o que o {coach_name} achou dessa saída..."),
            ])
        else:
            pool.extend([
                ("pos", "Renovação fundamental pra proteger patrimônio do clube!"),
                ("neu", "Ótimo não deixar chegar nos últimos 6 meses de contrato."),
                ("pos", "Elenco bem gerido dá tranquilidade pro ano inteiro."),
                ("neu", "Falta ainda olhar pros contratos que vencem em dezembro."),
            ])

    elif post_kind == "finance" or category in ("Finanças", "Orçamento", "Comercial", "Infraestrutura"):
        pool.extend([
            ("pos" if fin.get("salary_delay_months", 0) == 0 else "neg",
             "Responsabilidade fiscal primeiro! Sem pagar dívida cara o clube nunca respira."
             if fin.get("salary_delay_months", 0) == 0 else
             "Com salário atrasado não adianta discurso bonito, resolve o caixa já!"),
            ("neu", "Dívida bilionária não some em 1 ano, tem que manter disciplina e transparência."),
            ("pos" if "patroc" in low_txt or "show" in low_txt or "aprovado" in low_txt else "neu",
             "Boa notícia comercial! Marca forte precisa render o que vale no mercado."),
            ("neu", "Acompanhando os balanços ano a ano — finalmente dá pra auditar os números."),
            ("neg" if mood == "furiosa" else "pos", "Desde que não destruam a competitividade do time em campo, apoio!"),
        ])

    else:
        # Institucional, Conselho, Reforma, Arbitragem, Gabinete
        pool.extend([
            ("neu", f"Bastidores agitados no Morumbi. Olho vivo no Conselho Deliberativo, {pres_name}."),
            ("pos" if mood == "empolgada" else "neg",
             "Gestão transparente e firme, é isso que o torcedor quer ver!"
             if mood == "empolgada" else
             "Chega de política interna travando o São Paulo! Queremos profissionalismo."),
            ("neu", "Espero que essa decisão fortaleça o clube a médio prazo e não vire crise."),
            ("pos" if "aprovad" in low_txt or "geladeira" in low_txt else "neu",
             "Boa postura institucional da presidência nessa pauta."),
            ("neg" if mood in ("furiosa", "desconfiada") else "neu",
             "A torcida tá de olho em cada movimentação fora de campo."),
        ])

    # Comentário contextual extra de momento (último jogo ou atraso salarial ou técnico)
    if fin.get("salary_delay_months", 0) > 0:
        pool.append(("neg", f"Já são {fin['salary_delay_months']} mês(es) de atraso na imagem/salários... isso explode o vestiário!"))
    elif last_m and last_m.get("res") == "W":
        pool.append(("pos", f"Depois do {last_m.get('score')} contra o {last_m.get('opp')}, o clima no MorumBIS tá outro!"))
    elif last_m and last_m.get("res") == "L":
        pool.append(("neg", f"Ainda engasgado com o {last_m.get('score')} pro {last_m.get('opp')}. Precisamos reagir já!"))

    # Escolhe 3 a 5 comentários distintos com perfis únicos
    n_comments = random.randint(3, min(5, len(pool)))
    chosen_texts = random.sample(pool, n_comments)
    chosen_fans = random.sample(FAN_PROFILES, n_comments)

    comments = []
    for fan, (sent, c_txt) in zip(chosen_fans, chosen_texts):
        likes = random.randint(18, 640) if sent == ("pos" if mood == "empolgada" else "neg") else random.randint(4, 190)
        comments.append({
            "name": fan["name"],
            "handle": fan["handle"],
            "sentiment": sent,
            "text": c_txt,
            "likes": likes,
        })
    return comments


def create_social_post(
    state: dict,
    category: str,
    text: str,
    post_kind: str = "club",
    headline: str | None = None,
) -> dict:
    """Cria uma postagem oficial no perfil @SaoPauloFC com 3–5 comentários contextuais da torcida."""
    posts = state.setdefault("social_posts", [])
    pid = int(state.get("next_social_id", 1))
    state["next_social_id"] = pid + 1

    torcida = int(state.get("metrics", {}).get("torcida", 56))
    mood = _mood_bucket(state)
    base_likes = max(650, int(torcida * random.uniform(45, 115)))
    if post_kind == "match":
        base_likes = int(base_likes * 1.45)

    comments = _build_fan_comments(state, category, text, post_kind)
    post = {
        "id": pid,
        "date": state["date"],
        "category": category,
        "kind": post_kind,
        "author": "São Paulo FC",
        "handle": "@SaoPauloFC",
        "verified": True,
        "headline": headline or category,
        "body": text,
        "mood_snapshot": mood,
        "likes": base_likes,
        "reposts": max(80, int(base_likes * random.uniform(0.11, 0.24))),
        "comments": comments,
    }
    posts.insert(0, post)
    state["social_posts"] = posts[:40]
    return post


def ensure_social_feed(state: dict) -> list[dict]:
    """Garante que saves antigos ou jogos recém-criados já tenham posts iniciais no perfil oficial."""
    posts = state.setdefault("social_posts", [])
    if not posts:
        for n in reversed(state.get("news", [])[:4]):
            create_social_post(state, n.get("cat", "Institucional"), n.get("text", ""), post_kind="club")
    return state["social_posts"]
