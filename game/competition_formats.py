"""Configuração Parametrizada dos Formatos Oficiais de Competições (v8.2).

Equivalente Python parametrizado de `competitionFormats`:
- Define regras, número de clubes, rodadas, critérios de desempate, vagas de acesso/rebaixamento
  e premiações para Paulistão, Brasileirão (Séries A, B, C e D), Copa do Brasil e Continentais;
- Inclui o Playoff de Acesso da Série B (3º x 6º e 4º x 5º) e os Quadrangulares de Acesso da Série C,
  além de alimentar o modal/painel `Regras` dentro de cada competição.
"""

from __future__ import annotations


COMPETITION_FORMATS = {
    "paulistao": {
        "id": "paulistao",
        "title": "Paulistão",
        "organizer": "FPF",
        "teams": 16,
        "rounds_first_phase": 8,
        "summary": "16 clubes divididos em 4 potes. Na 1ª fase, cada clube joga 8 partidas (3 intra-pote — garantindo os 3 clássicos no Pote 1 — e 5 contra outros potes). Os 8 melhores avançam às Quartas, Semifinal e Final.",
        "tiebreakers": ["Pontos", "Vitórias", "Saldo de Gols", "Gols Pró"],
        "zones": [
            "1º ao 8º: Quartas de Final (Mata-Mata)",
            "15º e 16º: Rebaixamento à Série A2",
        ],
        "prizes_summary": "Quartas: R$ 2,5 mi • Semi: R$ 3,0 mi • Final: R$ 3,5 mi • Vice: R$ 1,5 mi • Campeão: R$ 5,5 mi (Bicho 25%–36%).",
    },
    "serie_a": {
        "id": "serie_a",
        "title": "Brasileirão Série A",
        "organizer": "CBF",
        "teams": 20,
        "rounds_first_phase": 38,
        "summary": "Pontos corridos em turno e returno (38 rodadas). Todos enfrentam todos duas vezes (mandante e visitante).",
        "tiebreakers": ["Pontos", "Vitórias", "Saldo de Gols", "Gols Pró"],
        "zones": [
            "1º ao 4º: Fase de Grupos da Libertadores",
            "5º e 6º: Pré-Libertadores (classificatória)",
            "7º ao 12º: Fase de Grupos da Sul-Americana",
            "17º ao 20º: Rebaixamento direto à Série B",
        ],
        "prizes_summary": "Cota de performance em dezembro: de R$ 52,0 mi (1º) a R$ 13,5 mi (16º). Rebaixados (17º–20º) não recebem cota performance.",
    },
    "serie_b": {
        "id": "serie_b",
        "title": "Brasileirão Série B",
        "organizer": "CBF",
        "teams": 20,
        "rounds_first_phase": 38,
        "direct_promotion_spots": 2,
        "playoff_positions": [3, 4, 5, 6],  # 3º x 6º e 4º x 5º -> 2 vagas restantes!
        "relegation_spots": 4,
        "summary": "20 clubes em 38 rodadas (turno e returno). Os 2 primeiros sobem diretamente à Série A; 3º, 4º, 5º e 6º disputam o Playoff de Acesso (3º × 6º e 4º × 5º em ida/volta) pelas 2 vagas restantes.",
        "tiebreakers": ["Pontos", "Vitórias", "Saldo de Gols", "Gols Pró"],
        "zones": [
            "1º e 2º: Acesso direto à Série A",
            "3º ao 6º: Playoff de Acesso (2 vagas extras à Série A)",
            "17º ao 20º: Rebaixamento direto à Série C",
        ],
        "prizes_summary": "Cota de TV fixa da Série B + premiação de acesso e título pela CBF.",
    },
    "serie_c": {
        "id": "serie_c",
        "title": "Brasileirão Série C",
        "organizer": "CBF",
        "teams": 20,
        "rounds_first_phase": 19,
        "quadrangular_teams": 8,
        "promotion_spots": 4,
        "relegation_spots": 4,
        "summary": "1ª fase em turno único (20 clubes, 19 rodadas). Os 8 melhores avançam para 2 Quadrangulares de Acesso (6 rodadas ida/volta): os 2 primeiros de cada grupo sobem à Série B e os líderes fazem a Final.",
        "tiebreakers": ["Pontos", "Vitórias", "Saldo de Gols", "Gols Pró"],
        "zones": [
            "1º ao 8º: Quadrangulares de Acesso (2 grupos de 4 • 4 sobem)",
            "17º ao 20º: Rebaixamento direto à Série D",
        ],
        "prizes_summary": "Cotas de participação CBF por fase + bônus de acesso nos Quadrangulares.",
    },
    "serie_d": {
        "id": "serie_d",
        "title": "Brasileirão Série D",
        "organizer": "CBF",
        "teams": 32,
        "groups": 4,
        "rounds_first_phase": 14,
        "promotion_spots": 4,
        "summary": "32 clubes em 4 grupos regionais de 8 (14 rodadas ida/volta). Os 4 melhores de cada grupo avançam ao mata-mata nacional (Oitavas até Final). Os 4 semifinalistas garantem acesso à Série C.",
        "tiebreakers": ["Pontos", "Vitórias", "Saldo de Gols", "Gols Pró"],
        "zones": [
            "Top 4 de cada grupo: Oitavas de Final",
            "Semifinalistas (4 clubes): Acesso à Série C",
        ],
        "prizes_summary": "Ajuda de custo de logística CBF + premiação por avanço no mata-mata.",
    },
    "copa_brasil": {
        "id": "copa_brasil",
        "title": "Copa do Brasil",
        "organizer": "CBF",
        "teams": 32,
        "rounds_first_phase": 0,
        "summary": "Mata-mata eliminatório nacional com entrada direta na 3ª Fase, Oitavas, Quartas, Semifinal e Grande Final. Campeão garante vaga direta na Fase de Grupos da Libertadores.",
        "tiebreakers": ["Placar Agregado", "Disputa de Pênaltis"],
        "zones": [
            "Campeão: Vaga direta na Libertadores + R$ 77,0 mi na Final",
        ],
        "prizes_summary": "3ª Fase: R$ 5,8 mi • Oitavas: R$ 4,8 mi • Quartas: R$ 9,9 mi • Semi: R$ 10,5 mi • Vice: R$ 33,0 mi • Campeão: R$ 77,0 mi.",
    },
    "libertadores": {
        "id": "libertadores",
        "title": "Libertadores",
        "organizer": "CONMEBOL",
        "teams": 16,
        "rounds_first_phase": 6,
        "summary": "Fase de Grupos (6 rodadas ida/volta, 2 melhores de cada grupo avançam) seguida de Oitavas, Quartas, Semifinal e Final Continental com arbitragem CONMEBOL.",
        "tiebreakers": ["Pontos", "Saldo de Gols", "Gols Pró", "Confronto Direto"],
        "zones": [
            "1º e 2º de cada grupo: Oitavas de Final",
            "Campeão: Glória Eterna + R$ 134,4 mi na Final",
        ],
        "prizes_summary": "Cota jogo grupos: R$ 2,8 mi • Vitória: R$ 1,85 mi • Oitavas: R$ 7,0 mi • Quartas: R$ 9,5 mi • Semi: R$ 12,9 mi • Final: R$ 14,0 mi • Vice: R$ 39,2 mi • Campeão: R$ 134,4 mi.",
    },
    "sul_americana": {
        "id": "sul_americana",
        "title": "Sul-Americana",
        "organizer": "CONMEBOL",
        "teams": 16,
        "rounds_first_phase": 6,
        "summary": "Fase de Grupos (6 rodadas ida/volta) seguida de mata-mata continental (Oitavas até Final) com arbitragem CONMEBOL. Campeão garante vaga na Libertadores.",
        "tiebreakers": ["Pontos", "Saldo de Gols", "Gols Pró", "Confronto Direto"],
        "zones": [
            "1º e 2º de cada grupo: Oitavas de Final",
            "Campeão: Vaga direta na Libertadores",
        ],
        "prizes_summary": "Cota jogo grupos: R$ 0,85 mi • Vitória: R$ 0,65 mi • Oitavas: R$ 3,4 mi • Quartas: R$ 3,9 mi • Semi: R$ 4,5 mi • Final: R$ 5,2 mi • Vice: R$ 11,2 mi • Campeão: R$ 33,6 mi.",
    },
}
