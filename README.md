# Presidente Tricolor — Simulador da Presidência do São Paulo FC

Primeira versão (v1) de um simulador político, econômico e esportivo da presidência do **São Paulo Futebol Clube**, baseado nos ritos do **Estatuto Social vigente** (2016/2024) e no cenário real aproximado da virada de 2026 para 2027.

## Como executar localmente

```bash
cd spfc_presidente
pip install -r requirements.txt
python3 app.py
```

Depois abra `http://localhost:5000` no navegador.

## O que está implementado na v1

- **Poderes do Estatuto (Art. 3º)**:
  - **Assembleia Geral (AGE)**: ratificação de reformas estatutárias (Art. 145 §6º), destituição (Art. 112 §1º) e eleições diretas (caso aprovadas em reforma).
  - **Conselho Deliberativo (260 cadeiras: 100 eleitos + 160 vitalícios)**: Mesa Diretora (Presidente, Vice, 1º e 2º Secretários), 5 grupos políticos com agendas próprias, quóruns reais (maioria simples, absoluta, 2/3 e 75%), votações de contas (março, Art. 62 'd'), orçamento (dezembro, Art. 131), contratos > 5.000 contribuições (Art. 58 't') e destituição (Art. 112).
  - **Conselho de Administração (Art. 99)**: Presidente, Vice, 3 membros do CD, 1 do Consultivo e 3 independentes indicados pelo Presidente (Art. 100), com voto de desempate presidencial — alterável via reforma para o modelo independente.
  - **Conselho Consultivo (Art. 80)** e **Conselho Fiscal (Art. 83)**: acompanhamento mensal de balancetes, alertas fiscais e pareceres anuais.
  - **Diretoria Executiva Contratada (Arts. 107 e 123)** (3 a 9 profissionais submetidos ao CA) e **Diretorias Sociais não remuneradas (Art. 119)** como moeda de articulação política.
- **Reformas Estatutárias (Art. 145)**: tramitação completa (Comissão Legislativa → Conselho Deliberativo → Assembleia Geral) para 8 reformas reais/plausíveis, incluindo Compliance & Transparência, CA Independente, Eleição Direta, Reequilíbrio de Vitalícios, Mandato Único de 4 anos, Tolerância Orçamentária, Separação Futebol/Social (SAF 100% SPFC) e Abertura Minoritária de SAF (49%).
- **Finanças Simplificadas**: caixa, dívida por credor (bancos, tributos, trabalhistas/imagem, clubes, fornecedores), Sócio Torcedor, execução orçamentária com alerta do limite de 5% (Art. 137 §2º) e operações de reestruturação.
- **Futebol & Campo**: elenco aproximado do SPFC, escolha de formação, estilo tático, mentalidade, escalação dos 11 titulares, simulação de partidas minuto a minuto (Paulistão, Brasileirão Série A, Copa do Brasil e Sul-Americana/Libertadores), mercado de transferências, negociação salarial e promoção da base de Cotia.
