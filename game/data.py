"""Dados iniciais do cenário v3: São Paulo FC (2027), conselheiros, facções com cores parlamentares,
treinadores, clubes, propriedades comerciais (camisa/estádio) e áreas orçamentárias.
"""

START_DATE = "2027-01-04"
FIRST_SEASON = 2027
ENCARGOS = 1.35

PRESIDENT_DEFAULT = "Marcelo Portugal Gouvêa"
VICE_DEFAULT = "Eduardo Alfano Vieira"

MESA = {
    "presidente": "Fábio Castello Branco Mariz de Oliveira",
    "vice": "Rafael Moreira Palma",
    "sec1": "Fábio Giaconi de Brito Machado",
    "sec2": "Ellen Mendes da Silva",
}

# ---------------------------------------------------------------- Nomes para geração dos 260 conselheiros
MALE_FIRST_NAMES = [
    "Carlos", "Roberto", "Fernando", "Eduardo", "Paulo", "Marcos", "Ricardo", "Luiz", "André", "Marcelo",
    "José", "Antônio", "Sérgio", "Cláudio", "Rogério", "Maurício", "Fábio", "Alexandre", "Henrique", "Gustavo",
    "Rodrigo", "Rafael", "Guilherme", "Leonardo", "Bruno", "Thiago", "Daniel", "Felipe", "Renato", "Flávio",
    "Mário", "Álvaro", "Nelson", "Jorge", "Celso", "Hélio", "Waldir", "Otávio", "César", "Augusto",
    "Gilberto", "Valter", "Edson", "Wilson", "Arnaldo", "Alberto", "Rubens", "Vinícius", "Caio", "Diego",
    "Luciano", "Márcio", "Pedro", "João", "Lucas", "Matheus", "Gabriel", "Vitor", "Murilo", "Danilo",
    "Heitor", "Breno", "Artur", "Igor", "Raul", "Sandro", "Wagner", "Ivan", "Silvio", "Décio",
]

FEMALE_FIRST_NAMES = [
    "Ana", "Maria", "Fernanda", "Patrícia", "Luciana", "Camila", "Juliana", "Beatriz", "Mariana", "Marina",
    "Renata", "Cláudia", "Adriana", "Cristina", "Daniela", "Regina", "Sílvia", "Helena", "Carolina", "Tatiana",
    "Vanessa", "Mônica", "Sandra", "Márcia", "Denise", "Simone", "Elaine", "Priscila", "Gabriela", "Letícia",
    "Larissa", "Roberta", "Aline", "Raquel", "Carla", "Paula", "Débora", "Viviane", "Cíntia", "Lígia",
    "Teresa", "Isabela", "Bruna", "Natália", "Amanda", "Bárbara", "Flávia", "Lúcia", "Valéria", "Marta", "Solange",
]

COUNCILOR_SURNAMES = [
    "Almeida", "Alves", "Amaral", "Andrade", "Antunes", "Araújo", "Arruda", "Assis", "Azevedo", "Barbosa",
    "Barros", "Bastos", "Batista", "Bertolini", "Borges", "Braga", "Brandão", "Brito", "Bueno", "Camargo",
    "Campos", "Cardoso", "Carvalho", "Castanho", "Castro", "Cavalcanti", "Coelho", "Correia", "Costa", "Coutinho",
    "Cunha", "Dantas", "Dias", "Duarte", "Fagundes", "Faria", "Fernandes", "Ferreira", "Figueira", "Fiorini",
    "Fontes", "Franco", "Freitas", "Galvão", "Gomes", "Gonçalves", "Guedes", "Guimarães", "Haddad", "Ishikawa",
    "Junqueira", "Kruger", "Lacerda", "Leal", "Leite", "Leme", "Lemos", "Lima", "Lins", "Lisboa",
    "Lobo", "Lopes", "Luz", "Machado", "Magalhães", "Marques", "Martins", "Matarazzo", "Mattos", "Medeiros",
    "Mello", "Mendes", "Menezes", "Mesquita", "Miranda", "Monteiro", "Moraes", "Moreira", "Moreno", "Mota",
    "Moura", "Nascimento", "Neves", "Nogueira", "Nunes", "Okamoto", "Oliveira", "Pacheco", "Paiva", "Palma",
    "Penteado", "Pereira", "Pinheiro", "Pinho", "Pinto", "Pires", "Prado", "Prates", "Queiroz", "Ramalho",
    "Ramos", "Rangel", "Reis", "Rezende", "Ribeiro", "Rocha", "Rodrigues", "Saad", "Sallum", "Salomão",
    "Sampaio", "Santana", "Santos", "Sena", "Silva", "Silveira", "Siqueira", "Soares", "Souza", "Tavares",
    "Teixeira", "Teles", "Torres", "Valença", "Vasconcelos", "Ventura", "Viana", "Vieira", "Weiss", "Yamada",
]

# ---------------------------------------------------------------- Facções do Conselho Deliberativo (com cores do parlamento)
FACTIONS = [
    {"id": "base", "name": "Base do Governo", "short": "BASE", "spectrum": "situação", "color": "#e53935",
     "leader": "Henrique Bastos Arruda",
     "desc": "Coalizão que montou a chapa única eleita em dez/2026. Apoia a presidência, mas cobra espaço.",
     "seats_e": 40, "seats_v": 55, "support": 76, "bias": 16,
     "prefs": {"financas": 1.0, "esporte": 1.0, "governanca": 0.5, "tradicao": 0.5, "cargos": 1.5}},
    {"id": "tradicao", "name": "Tradição Tricolor", "short": "TRAD", "spectrum": "conservador", "color": "#f59e0b",
     "leader": "Olavo Siqueira Prado",
     "desc": "Ala histórica, forte entre os vitalícios. Defende o Clube Social e desconfia de SAF.",
     "seats_e": 15, "seats_v": 45, "support": 60, "bias": 5,
     "prefs": {"tradicao": 2.0, "esporte": 1.2, "financas": 0.6, "governanca": -0.4, "cargos": 1.0}},
    {"id": "renovacao", "name": "Renovação São-Paulina", "short": "RENO", "spectrum": "reformista", "color": "#22c55e",
     "leader": "Camila Duarte Fiorini",
     "desc": "Reformistas: governança, compliance, rigor orçamentário e profissionalização.",
     "seats_e": 25, "seats_v": 18, "support": 58, "bias": 2,
     "prefs": {"governanca": 2.0, "financas": 1.5, "esporte": 0.5, "tradicao": -1.0, "cargos": 0.3}},
    {"id": "anterior", "name": "Grupo da Gestão Anterior", "short": "G-ANT", "spectrum": "centrão", "color": "#3b82f6",
     "leader": "Sérgio Valença Mota",
     "desc": "Remanescentes das gestões 2021–2026. Pragmáticos, sensíveis a cargos nas Diretorias Sociais.",
     "seats_e": 12, "seats_v": 25, "support": 44, "bias": -5,
     "prefs": {"cargos": 2.0, "esporte": 1.0, "tradicao": 0.8, "governanca": -1.0, "financas": 0.3}},
    {"id": "oposicao", "name": "Oposição Independente", "short": "OPOS", "spectrum": "oposição", "color": "#06b6d4",
     "leader": "Marina Leite Coutinho",
     "desc": "Oposição crítica à condução financeira. Fiscaliza balancetes e exige transparência.",
     "seats_e": 8, "seats_v": 17, "support": 28, "bias": -20,
     "prefs": {"governanca": 1.2, "esporte": 1.2, "financas": 1.0, "tradicao": 0.0, "cargos": 0.2}},
]

SOCIAL_POSTS = [
    "Diretoria de Patrimônio e Sede Social",
    "Diretoria de Esportes Amadores e Olímpicos",
    "Diretoria Cultural e Memorial",
    "Diretoria de Relacionamento com Associados",
    "Diretoria de Eventos Sociais",
    "Diretoria de Futebol Social",
]

# ---------------------------------------------------------------- Conselho de Administração (Art. 99)
CA_FROM_CD = [
    {"name": "Rogério Langake Caboclo", "origem": "Conselho Deliberativo", "faction": "tradicao", "alinhamento": 62, "rigor": 55},
    {"name": "Daurio Speranzini Junior", "origem": "Conselho Deliberativo", "faction": "base", "alinhamento": 70, "rigor": 60},
    {"name": "Flávio Angerami Marques Junior", "origem": "Conselho Deliberativo", "faction": "renovacao", "alinhamento": 52, "rigor": 80},
]
CA_FROM_CONSULTIVO = {"name": "José Augusto Lacerda", "origem": "Conselho Consultivo", "faction": "tradicao", "alinhamento": 58, "rigor": 55}

INDEPENDENT_CANDIDATES = [
    {"name": "Helena Moraes Kruger", "perfil": "Ex-CFO de varejista listada", "rigor": 82, "alinhamento": 55, "remuneracao": 0.025, "bonus": "financas"},
    {"name": "Ricardo Albuquerque Sena", "perfil": "Conselheiro de bancos e seguradoras", "rigor": 75, "alinhamento": 58, "remuneracao": 0.025, "bonus": "financas"},
    {"name": "Fernanda Yamada", "perfil": "Especialista em compliance e auditoria", "rigor": 85, "alinhamento": 50, "remuneracao": 0.022, "bonus": "governanca"},
    {"name": "Marcos Vilela Torres", "perfil": "Executivo de mídia e marketing esportivo", "rigor": 60, "alinhamento": 65, "remuneracao": 0.022, "bonus": "comercial"},
    {"name": "Luiz Fernando Abreu", "perfil": "Ex-diretor de estádio europeu (arenas e eventos)", "rigor": 65, "alinhamento": 60, "remuneracao": 0.02, "bonus": "estadio"},
    {"name": "Sílvia Campos Bertolini", "perfil": "Advogada societária (SAF e reestruturações)", "rigor": 78, "alinhamento": 52, "remuneracao": 0.024, "bonus": "governanca"},
]

CONSULTIVO_MEMBERS = [
    "José Augusto Lacerda", "Álvaro Penteado Neto", "Celso Junqueira Franco", "Mário Lúcio Andrade",
    "Augusto Rezende Prates", "Nelson Figueira Lobo", "Heitor Camargo Leme", "Renato Pires Galvão",
    "Otávio Mesquita Rangel", "Jorge Haddad Salomão", "Arnaldo Teixeira Cunha", "Luís Gonzaga Menezes",
]

# ---------------------------------------------------------------- Diretoria Executiva (Art. 107 / 123)
EXEC_ROLES = {
    "futebol": "Diretor Executivo de Futebol",
    "financas": "Diretor Executivo Financeiro (CFO)",
    "comercial": "Diretor Executivo Comercial e Marketing",
    "juridico": "Diretor Executivo Jurídico",
    "estadio": "Diretor Executivo do MorumBIS e Eventos",
    "base": "Diretor Executivo das Categorias de Base (Cotia)",
    "compliance": "Diretor Executivo de Compliance",
}

EXEC_INITIAL = [
    {"role": "financas", "name": "Ricardo Lemos Fagundes", "skill": 60, "salary": 0.11, "perfil": "conservador"},
    {"role": "juridico", "name": "Ana Beatriz Fontes", "skill": 64, "salary": 0.09, "perfil": "tecnico"},
    {"role": "estadio", "name": "Cláudio Prates Moura", "skill": 66, "salary": 0.08, "perfil": "arrojado"},
]
EXEC_PENDING = {"role": "futebol", "name": "Cícero Souza", "skill": 78, "salary": 0.17, "perfil": "tecnico"}

EXEC_CANDIDATES = [
    {"role": "futebol", "name": "Alexandre Pinheiro Costa", "skill": 70, "salary": 0.13, "perfil": "arrojado"},
    {"role": "futebol", "name": "Mauro Siqueira Lopes", "skill": 62, "salary": 0.09, "perfil": "politico"},
    {"role": "financas", "name": "Juliana Reis Matarazzo", "skill": 82, "salary": 0.16, "perfil": "conservador"},
    {"role": "financas", "name": "Paulo Henrique Ishikawa", "skill": 72, "salary": 0.12, "perfil": "tecnico"},
    {"role": "comercial", "name": "Renata Sallum Prado", "skill": 80, "salary": 0.14, "perfil": "arrojado"},
    {"role": "comercial", "name": "Diego Martins Arruda", "skill": 68, "salary": 0.10, "perfil": "politico"},
    {"role": "juridico", "name": "Fábio Castanho Leal", "skill": 76, "salary": 0.11, "perfil": "tecnico"},
    {"role": "estadio", "name": "Carolina Weiss Amaral", "skill": 79, "salary": 0.12, "perfil": "arrojado"},
    {"role": "base", "name": "Edson Ramalho Pires", "skill": 77, "salary": 0.10, "perfil": "tecnico"},
    {"role": "base", "name": "Wagner Lisboa Freitas", "skill": 66, "salary": 0.07, "perfil": "conservador"},
    {"role": "compliance", "name": "Tatiana Brugnolo Assis", "skill": 80, "salary": 0.11, "perfil": "conservador"},
    {"role": "compliance", "name": "Vinícius Coelho Dantas", "skill": 68, "salary": 0.08, "perfil": "tecnico"},
]

# ---------------------------------------------------------------- Chefes do Departamento Médico (REFFIS Plus)
MEDICAL_CHIEFS = [
    {"name": "Dr. Felipe Rezende", "skill": 64, "salary": 0.06, "specialty": "Fisiologia Clínica Tradicional",
     "bio": "Protocolo conservador e estável; reduz levemente recaídas, mas recuperação padrão."},
    {"name": "Dr. Marcelo Guedes", "skill": 76, "salary": 0.10, "specialty": "Prevenção Muscular & Controle de Carga",
     "bio": "Forte integração com GPS e termografia; corta significativamente lesões musculares em sequências curtas."},
    {"name": "Dra. Camila Okamoto", "skill": 86, "salary": 0.15, "specialty": "Medicina Esportiva de Alta Performance (REFFIS Elite)",
     "bio": "Referência internacional em biomecânica e recuperação acelerada; máxima redução de risco e tempo no DM."},
    {"name": "Dr. Rodrigo Peixoto", "skill": 71, "salary": 0.08, "specialty": "Reabilitação Acelerada Pós-Trauma",
     "bio": "Especialista em encurtar o tempo de retorno de entorses e cirurgias ligamentares."},
]

# ---------------------------------------------------------------- Chefes de Scout (legado + semente multidisciplinar)
SCOUT_CHIEFS = [
    {"name": "Renato Vasconcelos", "skill": 56, "salary": 0.05, "specialty": "Mercado Nacional (Séries A e B)", "bio": "Rede tradicional no Brasil; relatórios simples, margem de erro maior em talentos sul-americanos."},
    {"name": "Matías Domínguez (ARG)", "skill": 72, "salary": 0.09, "specialty": "América do Sul e Sub-23", "bio": "Forte captação na Argentina, Uruguai e Colômbia; boa taxa de acerto em jogadores de revenda."},
    {"name": "André Loureiro (POR)", "skill": 84, "salary": 0.14, "specialty": "Data Analytics & Mercado Global", "bio": "Scout orientado a dados com alta precisão; aumenta muito a chance de achar reforços acima da média e livres."},
    {"name": "Fábio Siqueira", "skill": 64, "salary": 0.07, "specialty": "Oportunidades e Jogadores Livres", "bio": "Especialista em atletas em fim de contrato com bom custo-benefício salarial."},
]

# ---------------------------------------------------------------- Elenco Profissional
PLAYERS = [
    ("Rafa Silva", "GOL", 37, 74, 74, 650, 2027, 2.0),
    ("Carlos Coroni", "GOL", 29, 72, 74, 320, 2028, 10.0),
    ("João Pedrini", "GOL", 20, 60, 75, 35, 2029, 2.0),
    ("Arboledo", "ZAG", 35, 75, 75, 750, 2027, 4.0),
    ("Rafa Toloni", "ZAG", 36, 73, 73, 650, 2027, 2.0),
    ("Sabini", "ZAG", 30, 72, 72, 380, 2028, 9.0),
    ("Domingos Duarti", "ZAG", 31, 71, 71, 420, 2028, 6.0),
    ("Isaque", "ZAG", 20, 62, 77, 35, 2029, 5.0),
    ("Osóri", "ZAG", 20, 60, 74, 30, 2028, 3.0),
    ("Aurélio Butti", "LD", 29, 70, 70, 380, 2028, 6.0),
    ("Lucca Ramoni", "LD", 27, 68, 69, 260, 2028, 5.0),
    ("Pedro Limas", "LD", 20, 67, 81, 180, 2030, 28.0),
    ("Ígor Felis", "LD", 20, 61, 73, 30, 2028, 2.0),
    ("Wendelinho", "LE", 33, 73, 73, 520, 2027, 3.0),
    ("Iago Bordini", "LE", 30, 68, 68, 250, 2027, 3.0),
    ("Nícolas", "LE", 19, 60, 75, 25, 2029, 2.5),
    ("Marco Antunes", "VOL", 26, 75, 77, 480, 2029, 25.0),
    ("Damián Bobadilha", "VOL", 25, 74, 78, 380, 2029, 32.0),
    ("Pedro Maia", "VOL", 25, 73, 77, 320, 2028, 35.0),
    ("Danizinho", "VOL", 28, 68, 68, 200, 2027, 4.0),
    ("Newtinho", "VOL", 31, 68, 68, 260, 2027, 3.0),
    ("Caulí", "MEI", 31, 70, 70, 330, 2027, 4.0),
    ("Pedro Ferraz", "MEI", 19, 64, 82, 45, 2030, 12.0),
    ("Djordney", "MEI", 19, 60, 76, 25, 2029, 3.0),
    ("Luan Moura", "ATA", 34, 77, 77, 1700, 2027, 5.0),
    ("Jhon Calero", "ATA", 33, 75, 75, 1400, 2027, 6.0),
    ("Lúcio Neves", "ATA", 33, 71, 71, 750, 2027, 2.0),
    ("Ferreirinha", "ATA", 29, 71, 72, 480, 2028, 8.0),
    ("André Silveira", "ATA", 29, 69, 70, 380, 2028, 5.0),
    ("Tetêo", "ATA", 26, 70, 72, 420, 2028, 10.0),
    ("Arturzinho", "ATA", 30, 70, 70, 420, 2028, 6.0),
    ("Vítor Salles", "ATA", 31, 68, 68, 300, 2027, 3.0),
    ("Ryan Franco", "ATA", 20, 66, 83, 60, 2030, 30.0),
    ("Luccas", "ATA", 19, 61, 76, 30, 2029, 4.0),
    ("Gustavo Santi", "ATA", 20, 62, 74, 30, 2028, 3.0),
]

# ---------------------------------------------------------------- Treinadores (tática + perfil de scout)
COACH_INITIAL = {
    "name": "Rafael Guanaes",
    "age": 45,
    "nationality": "Brasil",
    "tatica": 77,
    "motivacao": 73,
    "gestao_elenco": 74,
    "adaptability": 68,
    "youth_trust": 74,  # propensão a promover jovens de Cotia automaticamente
    "preferred_formation": "4-3-3",
    "secondary_formations": ["4-2-3-1", "4-4-2"],
    "preferred_style": "pressao_alta",
    "preferred_mentality": "balanceada",
    "salary": 0.9,
    "contract_end": 2028,
    "bio": "Treinador moderno, intensidade na marcação alta, boa leitura para adaptar o esquema e confiança em Cotia.",
}

COACH_MARKET = [
    {
        "name": "Hernán Castillo", "age": 48, "nationality": "Argentina",
        "tatica": 81, "motivacao": 72, "gestao_elenco": 70, "adaptability": 28, "youth_trust": 60,
        "preferred_formation": "4-3-3", "secondary_formations": ["4-3-3"],
        "preferred_style": "posse", "preferred_mentality": "ofensiva",
        "salary": 1.35,
        "bio": "Convicção fixa (teimoso): nunca abre mão da posse e do 4-3-3 ofensivo. Pede meias técnicos e pontas associativos.",
    },
    {
        "name": "Jorge Almeida", "age": 50, "nationality": "Portugal",
        "tatica": 83, "motivacao": 76, "gestao_elenco": 80, "adaptability": 86, "youth_trust": 70,
        "preferred_formation": "4-2-3-1", "secondary_formations": ["3-5-2", "4-3-3", "5-3-2"],
        "preferred_style": "pressao_alta", "preferred_mentality": "balanceada",
        "salary": 1.65,
        "bio": "Camaleão tático: alterna linha de 4 ou 3 zagueiros e mentalidade conforme o rival. Pede jogadores versáteis.",
    },
    {
        "name": "Marcos Valadares", "age": 52, "nationality": "Brasil",
        "tatica": 74, "motivacao": 80, "gestao_elenco": 78, "adaptability": 72, "youth_trust": 65,
        "preferred_formation": "4-4-2", "secondary_formations": ["4-2-3-1", "5-3-2"],
        "preferred_style": "equilibrado", "preferred_mentality": "balanceada",
        "salary": 0.85,
        "bio": "Pragmático e bom gestor de vestiário; adapta postura em clássicos e jogos fora de casa.",
    },
    {
        "name": "Paulo Sérgio Lima", "age": 58, "nationality": "Brasil",
        "tatica": 71, "motivacao": 82, "gestao_elenco": 72, "adaptability": 32, "youth_trust": 45,
        "preferred_formation": "5-3-2", "secondary_formations": ["4-4-2"],
        "preferred_style": "contra_ataque", "preferred_mentality": "defensiva",
        "salary": 0.65,
        "bio": "Retranqueiro assumido (teimoso): bloco baixo e transição rápida. Prefere veteranos cascudos a garotos.",
    },
    {
        "name": "Diego Echeverría", "age": 42, "nationality": "Uruguai",
        "tatica": 76, "motivacao": 79, "gestao_elenco": 69, "adaptability": 52, "youth_trust": 78,
        "preferred_formation": "3-5-2", "secondary_formations": ["4-2-3-1"],
        "preferred_style": "pressao_alta", "preferred_mentality": "ofensiva",
        "salary": 1.05,
        "bio": "Intensidade física e alas profundos; promove bastante a base e exige vigor físico no elenco.",
    },
    {
        "name": "Rogério Teixeira", "age": 44, "nationality": "Brasil",
        "tatica": 72, "motivacao": 68, "gestao_elenco": 75, "adaptability": 78, "youth_trust": 86,
        "preferred_formation": "4-2-3-1", "secondary_formations": ["4-3-3", "4-4-2"],
        "preferred_style": "posse", "preferred_mentality": "balanceada",
        "salary": 0.55,
        "bio": "Aposta econômica de perfil estudioso; grande promotor de atletas de Cotia e tática adaptável.",
    },
]

# ---------------------------------------------------------------- Clubes, Pirâmide Nacional (Séries A/B/C/D) e Potes
SERIE_A = {
    "Flamengo": 82, "Palmeiras": 81, "Cruzeiro": 77, "Botafogo": 76, "Atlético-MG": 74,
    "Bahia": 74, "Fluminense": 74, "Corinthians": 73, "Internacional": 73, "Grêmio": 72,
    "Vasco": 72, "Mirassol": 72, "Red Bull Bragantino": 71, "Santos": 71, "Athletico-PR": 70,
    "Fortaleza": 69, "Vitória": 67, "Coritiba": 67, "Remo": 66,
}
TEAM_STYLES = {
    "Flamengo": "posse", "Palmeiras": "pressao_alta", "Cruzeiro": "equilibrado", "Botafogo": "pressao_alta",
    "Atlético-MG": "posse", "Bahia": "posse", "Fluminense": "posse", "Corinthians": "contra_ataque",
    "Internacional": "equilibrado", "Grêmio": "contra_ataque", "Vasco": "contra_ataque",
    "Mirassol": "pressao_alta", "Red Bull Bragantino": "pressao_alta", "Santos": "posse",
    "Athletico-PR": "contra_ataque", "Fortaleza": "contra_ataque", "Vitória": "contra_ataque",
    "Coritiba": "contra_ataque", "Remo": "contra_ataque",
}
SERIE_B = {
    "Sport": 68, "Ceará": 68, "Juventude": 66, "Goiás": 66, "América-MG": 66, "Cuiabá": 65,
    "Novorizontino": 66, "Chapecoense": 64, "Avaí": 64, "Criciúma": 65, "Ponte Preta": 63,
    "CRB": 63, "Vila Nova": 62, "Operário-PR": 62, "Atlético-GO": 64, "Paysandu": 62,
    "Athletic-MG": 61, "Botafogo-SP": 61, "Ferroviária": 61, "Amazonas": 61,
}
SERIE_C = {
    "Guarani": 60, "Náutico": 60, "Londrina": 60, "São Bernardo": 60, "Figueirense": 59,
    "Ypiranga-RS": 59, "ABC": 59, "CSA": 59, "Botafogo-PB": 59, "Tombense": 58,
    "Brusque": 59, "Ituano": 58, "Volta Redonda": 59, "Confiança": 58, "Caxias": 58,
    "Floresta": 57, "Maringá": 58, "Retrô": 58, "Anápolis": 57, "Itabaiana": 57,
}
SERIE_D = {
    "Santa Cruz": 57, "Portuguesa": 59, "Paraná Clube": 56, "América-RN": 57, "Treze": 56,
    "Brasiliense": 56, "Joinville": 56, "Inter de Limeira": 57, "Santo André": 56, "Água Santa": 57,
    "Ferroviário": 56, "ASA": 55, "River-PI": 55, "Manaus": 56, "Sampaio Corrêa": 57,
    "Aparecidense": 56, "São José-RS": 56, "Pouso Alegre": 55, "Nova Iguaçu": 57, "Portuguesa-RJ": 56,
    "Sergipe": 55, "Juazeirense": 55, "Altos": 55, "Maranhão": 55, "Sousa": 55,
    "Cianorte": 55, "Cascavel": 55, "Hercílio Luz": 55, "Avenida": 54, "Mixto": 54,
    "Gama": 55, "Ceilândia": 55,
}
REGIONAL_ASCENDING_POOL = {
    "Velo Clube": 57, "Capivariano": 56, "Noroeste": 56, "XV de Piracicaba": 55, "Oeste": 55,
    "Bangu": 54, "Madureira": 54, "Boavista-RJ": 55, "Caldense": 54, "Villa Nova-MG": 54,
    "Uberlândia": 55, "Democrata-GV": 54, "Brasil de Pelotas": 55, "Novo Hamburgo": 54,
    "Marcílio Dias": 54, "Barra-SC": 55, "Azuriz": 55, "Operário-MT": 54, "Iguatu": 54,
    "Moto Club": 54, "Tuna Luso": 54, "Águia de Marabá": 54, "Lagarto": 54, "Jacuipense": 55,
    "Atlético-BA": 54, "Central-PE": 54, "Potiguar": 53, "Rio Branco-ES": 54,
}
PAULISTAO = {
    "Palmeiras": 81, "Corinthians": 73, "Santos": 71, "Red Bull Bragantino": 71, "Mirassol": 72,
    "Novorizontino": 66, "Ponte Preta": 63, "Guarani": 60, "Botafogo-SP": 61, "Portuguesa": 59,
    "São Bernardo": 60, "Velo Clube": 57, "Capivariano": 56, "Noroeste": 56, "Ferroviária": 61,
}
# 4 Potes oficiais do Paulistão (Formato Suíço / Potes — 8 rodadas; Pote 1 joga os 3 clássicos obrigatoriamente!)
PAULISTAO_POTS = {
    "Pote 1 (Grandes)": ["São Paulo", "Palmeiras", "Corinthians", "Santos"],
    "Pote 2": ["Red Bull Bragantino", "Mirassol", "Novorizontino", "Ponte Preta"],
    "Pote 3": ["Ferroviária", "Botafogo-SP", "Guarani", "São Bernardo"],
    "Pote 4": ["Portuguesa", "Velo Clube", "Capivariano", "Noroeste"],
}
COPA_BR_POOL = dict(list(SERIE_A.items()) + list(SERIE_B.items()))
SULAMERICANA_POOL = {
    "Racing (ARG)": 75, "Independiente (ARG)": 72, "Lanús (ARG)": 72, "San Lorenzo (ARG)": 70,
    "Universidad de Chile": 70, "Colo-Colo (CHI)": 71, "Olimpia (PAR)": 70, "Cerro Porteño (PAR)": 71,
    "LDU (EQU)": 72, "Barcelona SC (EQU)": 70, "Universitario (PER)": 68, "Alianza Lima (PER)": 67,
    "Atlético Nacional (COL)": 71, "Millonarios (COL)": 68, "Peñarol (URU)": 70, "Nacional (URU)": 71,
    "Bolívar (BOL)": 66, "Always Ready (BOL)": 62, "Defensor (URU)": 65, "Huracán (ARG)": 68,
    "Defensa y Justicia (ARG)": 70, "Argentinos Juniors (ARG)": 71, "Belgrano (ARG)": 68,
    "Guaraní (PAR)": 66, "América de Cali (COL)": 69, "Independiente Medellín (COL)": 68,
    "Sporting Cristal (PER)": 67, "Universidad Católica (CHI)": 68, "Danubio (URU)": 65,
    "Emelec (EQU)": 67, "The Strongest (BOL)": 66, "Caracas (VEN)": 61,
}
LIBERTADORES_POOL = {
    "River Plate (ARG)": 80, "Boca Juniors (ARG)": 78, "Estudiantes (ARG)": 75, "Vélez (ARG)": 74,
    "Racing (ARG)": 75, "Peñarol (URU)": 72, "Nacional (URU)": 72, "Olimpia (PAR)": 71,
    "Libertad (PAR)": 71, "LDU (EQU)": 73, "Independiente del Valle (EQU)": 75, "Colo-Colo (CHI)": 71,
    "Atlético Nacional (COL)": 72, "Junior (COL)": 70, "Bolívar (BOL)": 67, "Universitario (PER)": 68,
    "Talleres (ARG)": 73, "Rosario Central (ARG)": 72, "Cerro Porteño (PAR)": 71, "Barcelona SC (EQU)": 70,
    "El Nacional (EQU)": 67, "Millonarios (COL)": 69, "Santa Fe (COL)": 69, "Universidad de Chile": 70,
    "Palestino (CHI)": 67, "Alianza Lima (PER)": 67, "Sporting Cristal (PER)": 68, "The Strongest (BOL)": 66,
    "Liverpool (URU)": 66, "Deportivo Táchira (VEN)": 62, "Carabobo (VEN)": 60, "Melgar (PER)": 66,
}
RIVAIS = {"Palmeiras", "Corinthians", "Santos"}

FOREIGN_BUYERS = [
    "Benfica (POR)", "Porto (POR)", "Sporting (POR)", "Brighton (ING)", "Lyon (FRA)",
    "Zenit (RUS)", "Al-Hilal (ARA)", "Al-Ahli (ARA)", "Atlanta United (EUA)",
    "Real Betis (ESP)", "Bologna (ITA)", "Monaco (FRA)", "Shakhtar (UCR)",
    "Fenerbahçe (TUR)", "Ajax (HOL)", "Palmeiras", "Flamengo", "Botafogo",
]

FIRST_NAMES = [
    "Gabriel", "Lucas", "Matheus", "Pedro", "João", "Rafael", "Gustavo", "Felipe", "Bruno",
    "Vitor", "Diego", "Leandro", "Thiago", "Caio", "Enzo", "Kauã", "Igor", "Murilo", "Renan",
    "Wesley", "Marcelo", "Juan", "Facundo", "Nicolás", "Santiago", "Matías", "Erick", "Yuri",
]
LAST_NAMES = [
    "Silva", "Santos", "Oliveira", "Souza", "Pereira", "Costa", "Rodrigues", "Almeida",
    "Nascimento", "Lima", "Araújo", "Fernandes", "Carvalho", "Gomes", "Martins", "Rocha",
    "Ribeiro", "Barbosa", "Gutiérrez", "Fernández", "Benítez", "Acosta", "Moraes", "Teixeira",
]
MARKET_CLUBS = [
    "Bahia", "Fortaleza", "Athletico-PR", "Internacional", "Vasco", "Grêmio", "Cruzeiro",
    "Ceará", "Sport", "Juventude", "Mirassol", "Novorizontino", "Talleres (ARG)",
    "Defensa y Justicia (ARG)", "Libertad (PAR)", "Independiente del Valle (EQU)",
    "Peñarol (URU)", "Braga (POR)", "Famalicão (POR)", "Livre no mercado",
]

# ---------------------------------------------------------------- Finanças & Orçamento
FINANCE_INITIAL = {
    "cash": 14.0,
    "debt": {
        "bancos": {"label": "Bancos e instituições financeiras", "saldo": 360.0, "taxa": 0.0135, "amort": 4.0},
        "fiscal": {"label": "Tributos e parcelamentos (Profut/transação)", "saldo": 255.0, "taxa": 0.009, "amort": 2.5},
        "trabalhista": {"label": "Trabalhistas e direitos de imagem", "saldo": 145.0, "taxa": 0.010, "amort": 2.5},
        "clubes": {"label": "Clubes e intermediários (transferências)", "saldo": 190.0, "taxa": 0.004, "amort": 6.0},
        "outros": {"label": "Fornecedores e outros", "saldo": 100.0, "taxa": 0.008, "amort": 1.5},
    },
    # Base para receitas não-comerciais (TV, social, licenciamento/outras); patrocínios/naming/arena vêm dos contratos!
    "base": {"tv": 21.25, "licenciamento": 2.4, "social": 6.6, "outras": 1.2},
    "socio_torcedor": {"membros": 72000, "ticket": 45.0},
    "costs": {"comissao": 1.1, "futebol_oper": 7.0, "social": 7.5, "estadio": 4.3, "admin": 6.0},
    "receivables": [{"desc": "Parcelas de vendas de atletas (2025-26)", "monthly": 7.5, "months": 10}],
}

BUDGET_RUBRICS_REC = [
    "Direitos de TV", "Patrocínios e licenciamento", "Bilheteria e sócio-torcedor",
    "Clube social", "Estádio e eventos", "Premiações", "Venda de atletas",
]
BUDGET_RUBRICS_DESP = [
    "Folha do futebol", "Operação do futebol", "Contratações", "Categorias de base",
    "Clube social (custeio)", "Estádio", "Administrativo", "Financeiro (juros)",
]

BUDGET_2027 = {
    "Direitos de TV": 242.0, "Patrocínios e licenciamento": 148.0, "Bilheteria e sócio-torcedor": 112.0,
    "Clube social": 78.0, "Estádio e eventos": 86.0, "Premiações": 31.0, "Venda de atletas": 195.0,
    "Folha do futebol": 275.0, "Operação do futebol": 135.0, "Contratações": 55.0, "Categorias de base": 64.0,
    "Clube social (custeio)": 96.0, "Estádio": 66.0, "Administrativo": 88.0, "Financeiro (juros)": 133.0,
}

BUDGET_AREA_SPECS = [
    {
        "key": "Folha do futebol", "short": "Folha do Futebol (+ Bichos)", "min": 100.0, "max": 520.0, "ref": 275.0,
        "impact": "CLT (60%), encargos patronais completos (46% sobre CLT), Direitos de Imagem PJ (40%), staff técnico e Bichos de premiação. Dotação abaixo da folha comprometida gera atraso salarial e queda em campo.",
    },
    {
        "key": "Operação do futebol", "short": "CT Barra Funda, DM & Logística", "min": 48.0, "max": 220.0, "ref": 114.0,
        "impact": "Manutenção do CT/REFFIS Plus, voos fretados, concentração, departamento médico e operação diária do futebol profissional.",
    },
    {
        "key": "Contratações", "short": "Teto de Contratações", "min": 0.0, "max": 350.0, "ref": 55.0,
        "impact": "Verba anual autorizada para aquisição de atletas e luvas (Art. 106 §2º). Pode receber suplementação do CA se houver caixa livre legítimo.",
    },
    {
        "key": "Categorias de base", "short": "CFA Cotia (Base)", "min": 28.0, "max": 150.0, "ref": 64.0,
        "impact": "Manutenção pesada do CFA Laudo Natel, alojamentos, nutrição e captação. Eleva o potencial da safra e prontidão para o profissional.",
    },
    {
        "key": "Clube social (custeio)", "short": "Clube Social", "min": 48.0, "max": 180.0, "ref": 96.0,
        "impact": "Piscinas, ginásios, sede social e esportes olímpicos (estruturalmente deficitário). Cortes desgastam associados e a ala Tradição no CD.",
    },
    {
        "key": "Estádio", "short": "MorumBIS & Gramado", "min": 36.0, "max": 150.0, "ref": 66.0,
        "impact": "Manutenção patrimonial pesada do MorumBIS, gramado e operação predial. Impacta o fator casa e a receita de eventos/shows.",
    },
    {
        "key": "Administrativo", "short": "Admin, Mkt & Compliance", "min": 42.0, "max": 160.0, "ref": 84.0,
        "impact": "Comercial, jurídico, auditoria e compliance (indexados anualmente pelo IPCA). Sustenta Governança e execução comercial.",
    },
]

FORMATIONS = {
    "4-3-3": ["GOL", "LD", "ZAG", "ZAG", "LE", "VOL", "MEI", "MEI", "ATA", "ATA", "ATA"],
    "4-4-2": ["GOL", "LD", "ZAG", "ZAG", "LE", "VOL", "VOL", "MEI", "MEI", "ATA", "ATA"],
    "4-2-3-1": ["GOL", "LD", "ZAG", "ZAG", "LE", "VOL", "VOL", "MEI", "MEI", "MEI", "ATA"],
    "3-5-2": ["GOL", "ZAG", "ZAG", "ZAG", "LD", "LE", "VOL", "VOL", "MEI", "ATA", "ATA"],
    "5-3-2": ["GOL", "LD", "ZAG", "ZAG", "ZAG", "LE", "VOL", "VOL", "MEI", "ATA", "ATA"],
}

FORMATION_COORDS = {
    "4-3-3": [(8, 50), (26, 84), (24, 62), (24, 38), (26, 16), (44, 50), (58, 70), (58, 30), (80, 82), (84, 50), (80, 18)],
    "4-4-2": [(8, 50), (26, 84), (24, 62), (24, 38), (26, 16), (46, 62), (46, 38), (62, 82), (62, 18), (82, 62), (82, 38)],
    "4-2-3-1": [(8, 50), (26, 84), (24, 62), (24, 38), (26, 16), (44, 62), (44, 38), (66, 80), (66, 50), (66, 20), (85, 50)],
    "3-5-2": [(8, 50), (24, 72), (22, 50), (24, 28), (48, 86), (48, 14), (44, 62), (44, 38), (64, 50), (82, 62), (82, 38)],
    "5-3-2": [(8, 50), (30, 86), (23, 68), (21, 50), (23, 32), (30, 14), (48, 64), (48, 36), (64, 50), (82, 62), (82, 38)],
}
