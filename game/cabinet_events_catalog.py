"""Catálogo de Eventos de Gabinete (Dilemas Estratégicos v6 — São Paulo FC).

Segue estritamente o contrato de dados definido em static/types/cabinetEvents.ts:
toda opção possui ganhos e custos explícitos em dimensões distintas (sem estratégia dominante).
"""

CABINET_EVENTS_CATALOG: list[dict] = [
    # =====================================================================
    # FINANCAS (4 dilemas)
    # =====================================================================
    {
        "id": "fin_fidc_desagio_agressivo",
        "category": "FINANCAS",
        "title": "FIDC Emergencial com Deságio Agressivo na Mesa",
        "senderRole": "Diretor Financeiro (CFO)",
        "briefing": (
            "A liquidez de curto prazo (ILC) entrou em zona de pressão antes da folha do mês. "
            "Um fundo estruturador oferece adiantar R$ 18 mi em recebíveis futuros hoje, mas cobra deságio "
            "de 2,15%/mês e exige cláusula de trava em cotas de TV caso o clube atrase qualquer parcela."
        ),
        "urgencyDays": 5,
        "trigger": {
            "maxILC": 0.58,
            "randomWeight": 16,
            "cooldownMonths": 5,
        },
        "options": [
            {
                "id": "aceitar_fidc_caro",
                "label": "Assinar o FIDC imediatamente",
                "summary": "Garante R$ 15,5 mi líquidos na conta hoje e mantém a folha em dia, pagando deságio pesado e reduzindo margem futura.",
                "advisorNote": "CFO: 'Salva o mês e evita CNRD, mas o mercado lê a taxa alta como sinal de aperto e a DRE sente o deságio.'",
                "visibleTradeoffs": ["+R$ 15,5 mi Caixa", "+R$ 0,6 mi/m Custo Fin.", "-6 Confiança", "-4 Governança"],
                "effects": {
                    "cashDeltaMillions": 15.5,
                    "monthlyCostDeltaMillions": 0.6,
                    "trustDelta": -6,
                    "governanceDelta": -4,
                },
                "delayedConsequence": {
                    "delayMonths": 3,
                    "probability": 0.55,
                    "headline": "Relatório de mercado aponta dependência de antecipação via FIDC",
                    "description": "Casas de análise destacam o deságio elevado pago pelo clube, pressionando o spread bancário e a percepção de risco.",
                    "effects": {"trustDelta": -5, "governanceDelta": -3},
                },
            },
            {
                "id": "alongar_imagem_fornecedores",
                "label": "Recusar o FIDC e parcelar direitos de imagem por 30 dias",
                "summary": "Evita o deságio abusivo e preserva governança, mas atrasa parte dos direitos de imagem e gera ruído no CT.",
                "advisorNote": "Chefe de Gabinete: 'Economiza milhões em deságio, porém o vestiário não gosta de renegociação em cima da hora.'",
                "visibleTradeoffs": ["+5 Governança", "+3 Confiança", "-7 Moral Elenco", "+1 Atraso Imagem"],
                "effects": {
                    "governanceDelta": 5,
                    "trustDelta": 3,
                    "squadMoraleDelta": -7,
                    "salaryDelayDelta": 1,
                },
                "delayedConsequence": {
                    "delayMonths": 2,
                    "probability": 0.45,
                    "headline": "Empresários notificam o clube sobre parcelamento de imagem",
                    "description": "Dois agentes cobram cronograma formal de quitação, gerando nota desconfortável na imprensa esportiva.",
                    "effects": {"squadMoraleDelta": -4, "trustDelta": -3},
                },
            },
            {
                "id": "leilao_parcelado_bancos",
                "label": "Exigir leilão competitivo via CA (captação menor e mais barata)",
                "summary": "Capta apenas R$ 9 mi com aval formal do Conselho de Administração, cortando o deságio pela metade com aperto temporário.",
                "advisorNote": "Conselheiro Independente (CA): 'Solução madura, mas a base política no CD vai reclamar da demora na obra do social.'",
                "visibleTradeoffs": ["+R$ 9,0 mi Caixa", "+4 Governança", "+2 Confiança", "-4 Apoio CD"],
                "effects": {
                    "cashDeltaMillions": 9.0,
                    "governanceDelta": 4,
                    "trustDelta": 2,
                    "councilSupportDelta": -4,
                },
            },
        ],
    },
    {
        "id": "fin_garantia_bilheteria_bancos",
        "category": "FINANCAS",
        "title": "Bancos Propõem Alongar Dívida em Troca de Trava na Bilheteria",
        "senderRole": "Comitê Financeiro do CA",
        "briefing": (
            "Com o estoque total acima de R$ 900 mi, dois bancos credores aceitam reduzir os juros mensais "
            "em R$ 1,2 mi/mês se o São Paulo ceder 35% da receita líquida de bilheteria do MorumBIS em conta vinculada "
            "por 18 meses — medida que enfrenta resistência política no Conselho Deliberativo."
        ),
        "urgencyDays": 6,
        "trigger": {
            "minDebtMillions": 880,
            "randomWeight": 12,
            "cooldownMonths": 6,
        },
        "options": [
            {
                "id": "aceitar_trava_bilheteria",
                "label": "Assinar alongamento com conta vinculada",
                "summary": "Alivia o serviço mensal da dívida em R$ 1,2 mi/mês e melhora credibilidade no mercado financeiro, irritando alas tradicionais do CD.",
                "advisorNote": "CFO: 'Excelente para o fluxo de caixa estrutural, mas a oposição chamará de alienação de receita futura.'",
                "visibleTradeoffs": ["-R$ 1,2 mi/m Custo", "+6 Confiança", "-6 Apoio CD", "-8 Tradição"],
                "effects": {
                    "monthlyCostDeltaMillions": -1.2,
                    "trustDelta": 6,
                    "councilSupportDelta": -6,
                    "blocSupportDelta": {"tradicao": -8, "oposicao": -5, "renovacao": 6},
                },
            },
            {
                "id": "amortizar_caixa_proprio",
                "label": "Usar R$ 12 mi do caixa para abater principal sem dar garantia",
                "summary": "Mantém 100% da bilheteria livre e reduz a despesa mensal, mas drena a reserva de caixa no curto prazo.",
                "advisorNote": "CFO: 'Reduz o passivo com soberania, mas deixa nosso ILC bem mais vulnerável até o próximo mês.'",
                "visibleTradeoffs": ["-R$ 12,0 mi Caixa", "-R$ 0,7 mi/m Custo", "+5 Governança", "+4 Apoio CD"],
                "effects": {
                    "cashDeltaMillions": -12.0,
                    "monthlyCostDeltaMillions": -0.7,
                    "governanceDelta": 5,
                    "councilSupportDelta": 4,
                },
            },
            {
                "id": "manter_linha_atual",
                "label": "Recusar a trava e manter a rolagem atual no CDI",
                "summary": "Preserva caixa e evita desgaste político imediato, mantendo o custo de rolagem elevado nos próximos trimestres.",
                "advisorNote": "Chefe de Gabinete: 'Ganha paz no Conselho hoje, mas a conta de juros continuará pesando na DRE.'",
                "visibleTradeoffs": ["+3 Apoio CD", "+R$ 0,5 mi/m Custo", "-4 Confiança"],
                "effects": {
                    "councilSupportDelta": 3,
                    "monthlyCostDeltaMillions": 0.5,
                    "trustDelta": -4,
                },
            },
        ],
    },
    {
        "id": "fin_contingencia_tributaria_profut",
        "category": "FINANCAS",
        "title": "Auditoria Aponta Contingência Fiscal de R$ 14 mi (FGTS / PROFUT)",
        "senderRole": "Presidente do Conselho Fiscal",
        "briefing": (
            "A auditoria independente identificou divergência no recolhimento de encargos sobre direitos de imagem "
            "de temporadas passadas. A Receita sinaliza abertura para adesão rápida com desconto de multa, "
            "enquanto o jurídico avalia tese para discutir o débito na Justiça."
        ),
        "urgencyDays": 5,
        "trigger": {
            "minMonth": 3,
            "maxMonth": 11,
            "randomWeight": 11,
            "cooldownMonths": 8,
        },
        "options": [
            {
                "id": "aderir_regularizacao",
                "label": "Pagar entrada de R$ 8,5 mi e zerar a contingência",
                "summary": "Elimina o risco de bloqueio de CND e conquista aplausos do Conselho Fiscal e patrocinadores, apertando o caixa imediato.",
                "advisorNote": "Presidente do CF: 'É a postura mais responsável para blindar o clube e a Lei de Incentivo em Cotia.'",
                "visibleTradeoffs": ["-R$ 8,5 mi Caixa", "+8 Governança", "+6 Confiança", "+7 Renovação"],
                "effects": {
                    "cashDeltaMillions": -8.5,
                    "governanceDelta": 8,
                    "trustDelta": 6,
                    "blocSupportDelta": {"renovacao": 7, "oposicao": 5},
                },
            },
            {
                "id": "judicializar_tese",
                "label": "Judicializar a cobrança com parecer externo",
                "summary": "Preserva R$ 8,5 mi no caixa hoje (custo inicial de apenas R$ 1,5 mi em honorários), mas cria risco de penhora em 3 meses.",
                "advisorNote": "Diretor Jurídico: 'Ganhamos fôlego de caixa agora, mas se a liminar cair o custo com multa será bem maior.'",
                "visibleTradeoffs": ["-R$ 1,5 mi Caixa", "-4 Governança", "-3 Confiança", "⚠ Risco Judicial 3m"],
                "effects": {
                    "cashDeltaMillions": -1.5,
                    "governanceDelta": -4,
                    "trustDelta": -3,
                },
                "delayedConsequence": {
                    "delayMonths": 3,
                    "probability": 0.60,
                    "headline": "Justiça derruba liminar tributária e bloqueia R$ 11 mi do São Paulo",
                    "description": "A tese tributária foi rejeitada em 1ª instância, gerando bloqueio em conta e repercussão negativa na imprensa.",
                    "effects": {"cashDeltaMillions": -11.0, "trustDelta": -6, "governanceDelta": -5},
                },
            },
            {
                "id": "parcelar_profut_longo",
                "label": "Consolidar no parcelamento longo (sem saída à vista)",
                "summary": "Evita desembolso imediato e mantém a CND regular, adicionando R$ 0,7 mi/mês de parcela fixa ao fluxo de caixa.",
                "advisorNote": "CFO: 'Solução intermediária: protege o caixa hoje, mas engessa mais um pedaço do orçamento mensal.'",
                "visibleTradeoffs": ["+R$ 0,7 mi/m Custo", "+3 Governança", "-2 Confiança"],
                "effects": {
                    "monthlyCostDeltaMillions": 0.7,
                    "governanceDelta": 3,
                    "trustDelta": -2,
                },
            },
        ],
    },
    {
        "id": "fin_mecenas_conselheiros",
        "category": "FINANCAS",
        "title": "Grupo de Conselheiros Oferece Aporte Privado Sem Juros",
        "senderRole": "Liderança da Base & Vitalícios",
        "briefing": (
            "Um pool de conselheiros empresários propõe emprestar R$ 14 mi sem juros para reforçar o caixa "
            "imediatamente. Em troca, pedem preferência de diálogo em indicações das diretorias sociais "
            "e flexibilidade no rito de aprovação de contratos junto ao Conselho."
        ),
        "urgencyDays": 5,
        "trigger": {
            "maxILC": 0.62,
            "randomWeight": 11,
            "cooldownMonths": 7,
        },
        "options": [
            {
                "id": "aceitar_mecenas",
                "label": "Aceitar o aporte privado de R$ 14 mi",
                "summary": "Injeta liquidez imediata sem juros bancários e fortalece a ala tradicional, mas derruba nota de governança e compliance.",
                "advisorNote": "Compliance: 'A prática fere boas normas de independência. O mercado financeiro vai descontar isso na confiança.'",
                "visibleTradeoffs": ["+R$ 14,0 mi Caixa", "+8 Tradição", "-9 Governança", "-6 Confiança"],
                "effects": {
                    "cashDeltaMillions": 14.0,
                    "governanceDelta": -9,
                    "trustDelta": -6,
                    "blocSupportDelta": {"tradicao": 8, "base": 5, "renovacao": -10, "oposicao": -8},
                },
                "delayedConsequence": {
                    "delayMonths": 2,
                    "probability": 0.55,
                    "headline": "Imprensa questiona conflito de interesses em empréstimo de conselheiros",
                    "description": "Colunistas cobram transparência sobre as contrapartidas políticas do aporte privado no MorumBIS.",
                    "effects": {"trustDelta": -5, "governanceDelta": -4, "relevanceDelta": -1},
                },
            },
            {
                "id": "recusar_compliance",
                "label": "Recusar em nome da governança e independência",
                "summary": "Abre mão de dinheiro barato, mas fortalece a credibilidade institucional junto ao CA, patrocinadores e Renovação.",
                "advisorNote": "Conselheiro Independente: 'Decisão difícil no curto prazo, mas eleva nosso padrão perante bancos e marcas.'",
                "visibleTradeoffs": ["+7 Governança", "+5 Confiança", "+7 Renovação", "-7 Tradição"],
                "effects": {
                    "governanceDelta": 7,
                    "trustDelta": 5,
                    "blocSupportDelta": {"renovacao": 7, "tradicao": -7, "base": -3},
                },
            },
            {
                "id": "debenture_transparente",
                "label": "Converter em nota auditada pelo CA (R$ 7 mi com regras públicas)",
                "summary": "Reduz o valor pela metade sob regras formais de auditoria, equilibrando liquidez e compliance com custo político moderado.",
                "advisorNote": "CFO: 'Entrega metade do fôlego sem comprometer a independência estatutária do clube.'",
                "visibleTradeoffs": ["+R$ 7,0 mi Caixa", "+3 Governança", "+2 Confiança", "-3 Base"],
                "effects": {
                    "cashDeltaMillions": 7.0,
                    "governanceDelta": 3,
                    "trustDelta": 2,
                    "blocSupportDelta": {"base": -3, "renovacao": 4},
                },
            },
        ],
    },

    # =====================================================================
    # POLITICA (4 dilemas)
    # =====================================================================
    {
        "id": "pol_reforma_sede_social",
        "category": "POLITICA",
        "title": "Pressão da Ala Tradição por Reforma do Parque Aquático e Sede",
        "senderRole": "Diretoria de Patrimônio e Sede Social",
        "briefing": (
            "Conselheiros vitalícios entregaram abaixo-assinado cobrando R$ 7,5 mi para modernizar piscinas "
            "e ginásios do Clube Social do Morumbi. A torcida nas redes sociais, porém, exige que cada centavo "
            "seja canalizado para o futebol profissional e pagamento da dívida."
        ),
        "urgencyDays": 6,
        "trigger": {
            "minMonth": 2,
            "maxMonth": 10,
            "randomWeight": 13,
            "cooldownMonths": 6,
        },
        "options": [
            {
                "id": "aprovar_obra_social",
                "label": "Liberar R$ 7,5 mi para reforma completa do Clube Social",
                "summary": "Consolida apoio decisivo entre vitalícios e na Assembleia Geral, mas consome caixa e desagrada torcedores e renovadores.",
                "advisorNote": "Chefe de Gabinete: 'Blinda nossa retaguarda política no CD, mas vai gerar ruído na arquibancada.'",
                "visibleTradeoffs": ["-R$ 7,5 mi Caixa", "+10 Tradição", "+5 Apoio CD", "-5 Confiança", "-4 Moral Elenco"],
                "effects": {
                    "cashDeltaMillions": -7.5,
                    "councilSupportDelta": 5,
                    "blocSupportDelta": {"tradicao": 10, "anterior": 6, "renovacao": -6},
                    "trustDelta": -5,
                    "squadMoraleDelta": -4,
                },
            },
            {
                "id": "contingenciar_social",
                "label": "Contingenciar obra e priorizar futebol e caixa",
                "summary": "Preserva o caixa e ganha respeito do mercado e da ala reformista, mas acende forte oposição entre vitalícios.",
                "advisorNote": "CFO: 'Correto sob a ótica financeira, porém prepare-se para obstrução na próxima sessão do Conselho.'",
                "visibleTradeoffs": ["+5 Governança", "+4 Confiança", "-10 Tradição", "-6 Apoio CD"],
                "effects": {
                    "governanceDelta": 5,
                    "trustDelta": 4,
                    "councilSupportDelta": -6,
                    "blocSupportDelta": {"tradicao": -10, "renovacao": 6},
                },
                "delayedConsequence": {
                    "delayMonths": 2,
                    "probability": 0.50,
                    "headline": "Associados organizam protesto na Sede Social contra corte de manutenção",
                    "description": "Vitalícios ampliam críticas nos bastidores e ameaçam endurecer exigências na votação orçamentária.",
                    "effects": {"councilSupportDelta": -4, "blocSupportDelta": {"tradicao": -5}},
                },
            },
            {
                "id": "obra_modular_parceria",
                "label": "Aprovar fase emergencial (R$ 3,0 mi) com contrapartida de patrocinador",
                "summary": "Atende reparos críticos com menos da metade do custo e reduz atrito político sem empolgar nenhum dos lados.",
                "advisorNote": "Diretor Comercial: 'Solução diplomática que mantém o clima administrável no Morumbi.'",
                "visibleTradeoffs": ["-R$ 3,0 mi Caixa", "+3 Tradição", "+2 Governança", "-2 Confiança"],
                "effects": {
                    "cashDeltaMillions": -3.0,
                    "governanceDelta": 2,
                    "trustDelta": -2,
                    "blocSupportDelta": {"tradicao": 3},
                },
            },
        ],
    },
    {
        "id": "pol_cpi_intermediacao",
        "category": "POLITICA",
        "title": "Oposição Protocola Comissão de Investigação sobre Comissões de Agentes",
        "senderRole": "Mesa Diretora do Conselho Deliberativo",
        "briefing": (
            "Com o crescimento da oposição no plenário, conselheiros protocolaram requerimento para abrir "
            "uma comissão de inquérito sobre pagamentos de intermediação e luvas dos últimos 24 meses. "
            "A Mesa Diretora aguarda o posicionamento oficial da Presidência antes da pauta."
        ),
        "urgencyDays": 5,
        "trigger": {
            "minCouncilOppositionPct": 18,
            "randomWeight": 13,
            "cooldownMonths": 7,
        },
        "options": [
            {
                "id": "abrir_sigilo_total",
                "label": "Antecipar-se e publicar todos os contratos no Portal",
                "summary": "Desarma a narrativa da oposição e dispara Governança e Confiança, mas incomoda empresários e agentes do elenco.",
                "advisorNote": "Diretor de Futebol: 'Politicamente é um golpe de mestre, mas alguns empresários vão travar renovações no CT.'",
                "visibleTradeoffs": ["+9 Governança", "+6 Confiança", "+8 Renovação", "-6 Moral Elenco"],
                "effects": {
                    "governanceDelta": 9,
                    "trustDelta": 6,
                    "squadMoraleDelta": -6,
                    "blocSupportDelta": {"renovacao": 8, "oposicao": 7, "anterior": -6},
                },
            },
            {
                "id": "barrar_na_mesa",
                "label": "Articular com a Mesa Diretora para arquivar o requerimento",
                "summary": "Protege bastidores e a relação com empresários, mas gera desgaste severo de imagem e governança.",
                "advisorNote": "Compliance: 'Arquivar por manobra regimental alimenta suspeitas na imprensa e afasta patrocinadores.'",
                "visibleTradeoffs": ["+6 Base", "+3 Moral Elenco", "-9 Governança", "-7 Confiança"],
                "effects": {
                    "governanceDelta": -9,
                    "trustDelta": -7,
                    "squadMoraleDelta": 3,
                    "blocSupportDelta": {"base": 6, "renovacao": -9, "oposicao": -8},
                },
                "delayedConsequence": {
                    "delayMonths": 2,
                    "probability": 0.65,
                    "headline": "Vaza lista de comissões de intermediação após arquivamento no CD",
                    "description": "Reportagem expõe valores pagos a agentes e derruba a credibilidade da diretoria perante o mercado.",
                    "effects": {"trustDelta": -6, "councilSupportDelta": -5, "governanceDelta": -4},
                },
            },
            {
                "id": "auditoria_conselho_fiscal",
                "label": "Submeter revisão reservada ao Conselho Fiscal + CA",
                "summary": "Canaliza a fiscalização para rito técnico sem exposição pública excessiva, custando R$ 1,2 mi em auditoria forense.",
                "advisorNote": "Presidente do CF: 'Equilibra transparência institucional com proteção jurídica dos contratos.'",
                "visibleTradeoffs": ["-R$ 1,2 mi Caixa", "+5 Governança", "+3 Confiança", "-2 Base"],
                "effects": {
                    "cashDeltaMillions": -1.2,
                    "governanceDelta": 5,
                    "trustDelta": 3,
                    "blocSupportDelta": {"base": -2, "renovacao": 4, "oposicao": 3},
                },
            },
        ],
    },
    {
        "id": "pol_fritura_vitalicio_imprensa",
        "category": "POLITICA",
        "title": "Cardeal Vitalício Critica Gestão em Entrevista de Rádio",
        "senderRole": "Chefe de Gabinete da Presidência",
        "briefing": (
            "Um conselheiro vitalício de grande peso na ala da Gestão Anterior deu entrevista dura atacando "
            "o ritmo de contratações e sugerindo que a diretoria perdeu o controle do vestiário e das contas. "
            "Grupos no Conselho observam se você responderá com força ou negociação."
        ),
        "urgencyDays": 4,
        "trigger": {
            "randomWeight": 10,
            "cooldownMonths": 5,
        },
        "options": [
            {
                "id": "dialogo_gabinete",
                "label": "Convidá-lo para reunião reservada e ceder espaço consultivo",
                "summary": "Esfria a crise no Conselho e conquista votos do Centrão, mas soa como fisiologismo para a ala reformista.",
                "advisorNote": "Chefe de Gabinete: 'Resolve o incêndio no plenário em 24 horas, ao custo de 4 pontos de governança.'",
                "visibleTradeoffs": ["+9 Gestão Anterior", "+4 Apoio CD", "-4 Governança", "-3 Renovação"],
                "effects": {
                    "councilSupportDelta": 4,
                    "governanceDelta": -4,
                    "blocSupportDelta": {"anterior": 9, "tradicao": 3, "renovacao": -5},
                },
            },
            {
                "id": "nota_institucional_dura",
                "label": "Publicar nota dura reafirmando dados auditados e autonomia",
                "summary": "Mostra liderança firme para patrocinadores e torcida, mas aprofunda o racha político com o grupo anterior.",
                "advisorNote": "Diretor Comercial: 'O mercado aprecia postura firme e transparente, mas o clima no CD ficará mais tenso.'",
                "visibleTradeoffs": ["+5 Confiança", "+4 Governança", "+2 Relevância", "-9 Gestão Anterior"],
                "effects": {
                    "trustDelta": 5,
                    "governanceDelta": 4,
                    "relevanceDelta": 2,
                    "blocSupportDelta": {"anterior": -9, "tradicao": -4, "renovacao": 5},
                },
            },
            {
                "id": "ignorar_focar_campo",
                "label": "Não responder em público e blindar a comissão técnica",
                "summary": "Protege o ambiente do CT da Barra Funda e fortalece a relação com o treinador, deixando a narrativa política solta.",
                "advisorNote": "Diretor de Futebol: 'Evita trazer a briga política para dentro do vestiário antes dos próximos jogos.'",
                "visibleTradeoffs": ["+5 Relação Técnico", "+3 Moral Elenco", "-4 Apoio CD", "-2 Confiança"],
                "effects": {
                    "coachConfidenceDelta": 5,
                    "squadMoraleDelta": 3,
                    "councilSupportDelta": -4,
                    "trustDelta": -2,
                },
            },
        ],
    },
    {
        "id": "pol_auditoria_trimestral_cf",
        "category": "POLITICA",
        "title": "Conselho Fiscal Cobra Balancete Trimestral Antecipado",
        "senderRole": "Presidente do Conselho Fiscal",
        "briefing": (
            "O Conselho Fiscal solicitou a contratação de revisão limitada trimestral por auditoria Big Four "
            "(R$ 2,2 mi) para dar visibilidade em tempo real à evolução do passivo e da folha salarial. "
            "O Estatuto atual não obriga a medida, mas patrocinadores observam com atenção."
        ),
        "urgencyDays": 5,
        "trigger": {
            "minMonth": 4,
            "maxMonth": 11,
            "randomWeight": 10,
            "cooldownMonths": 8,
        },
        "options": [
            {
                "id": "contratar_big_four",
                "label": "Contratar revisão trimestral Big Four (R$ 2,2 mi)",
                "summary": "Gera forte salto de credibilidade junto a bancos e patrocinadores, reduzindo caixa e expondo eventuais desvios.",
                "advisorNote": "CFO: 'É um selo de confiança que se paga na renovação de patrocínios e no spread bancário.'",
                "visibleTradeoffs": ["-R$ 2,2 mi Caixa", "+8 Governança", "+7 Confiança", "+6 Renovação"],
                "effects": {
                    "cashDeltaMillions": -2.2,
                    "governanceDelta": 8,
                    "trustDelta": 7,
                    "blocSupportDelta": {"renovacao": 6, "oposicao": 4, "anterior": -4},
                },
            },
            {
                "id": "manter_rito_anual",
                "label": "Manter apenas o balanço anual previsto no Estatuto",
                "summary": "Economiza R$ 2,2 mi e mantém conforto político na base, mas irrita o Conselho Fiscal e o mercado.",
                "advisorNote": "Chefe de Gabinete: 'Preserva o caixa hoje, mas reforça a crítica da oposição por falta de transparência.'",
                "visibleTradeoffs": ["+4 Base", "-5 Governança", "-5 Confiança", "-6 Renovação"],
                "effects": {
                    "governanceDelta": -5,
                    "trustDelta": -5,
                    "blocSupportDelta": {"base": 4, "renovacao": -6, "oposicao": -5},
                },
            },
            {
                "id": "balancete_interno_ca",
                "label": "Publicar relatório gerencial interno validado pelo CA",
                "summary": "Custo zero de caixa com ganho moderado de transparência, embora o CF considere a medida insuficiente.",
                "advisorNote": "Conselheiro Independente: 'Solução pragmática para momentos de aperto, sem o mesmo peso de auditoria externa.'",
                "visibleTradeoffs": ["+3 Governança", "+2 Confiança", "-2 Oposição"],
                "effects": {
                    "governanceDelta": 3,
                    "trustDelta": 2,
                    "blocSupportDelta": {"oposicao": -2},
                },
            },
        ],
    },

    # =====================================================================
    # FUTEBOL (4 dilemas)
    # =====================================================================
    {
        "id": "fut_pressao_demissao_tecnico",
        "category": "FUTEBOL",
        "title": "Fritura no CT: Pressão Política Após Sequência de Derrotas",
        "senderRole": "Diretor Executivo de Futebol",
        "briefing": (
            "As derrotas consecutivas acenderam o sinal vermelho na torcida e nos corredores do Morumbi. "
            "Conselheiros influentes já ligam pedindo a troca imediata do comando técnico, enquanto o elenco "
            "aguarda um sinal claro sobre o respaldo da presidência."
        ),
        "urgencyDays": 4,
        "trigger": {
            "minConsecutiveLosses": 2,
            "randomWeight": 18,
            "cooldownMonths": 4,
        },
        "options": [
            {
                "id": "bancar_tecnico",
                "label": "Bancar publicamente o treinador e dar blindagem no CT",
                "summary": "Fortalece a autoridade da comissão e a governança de projeto, mas gera desgaste imediato com conselheiros impacientes.",
                "advisorNote": "Diretor de Futebol: 'Estabilidade reduz ruído interno, mas se os resultados não vierem o peso cai na sua mesa.'",
                "visibleTradeoffs": ["+12 Relação Técnico", "+5 Governança", "+4 Moral Elenco", "-6 Apoio CD"],
                "effects": {
                    "coachConfidenceDelta": 12,
                    "governanceDelta": 5,
                    "squadMoraleDelta": 4,
                    "councilSupportDelta": -6,
                },
                "delayedConsequence": {
                    "delayMonths": 1,
                    "probability": 0.45,
                    "headline": "Estabilidade no CT acalma vestiário e rende elogios da imprensa técnica",
                    "description": "Analistas destacam a maturidade da gestão em manter convicção esportiva em meio à turbulência.",
                    "effects": {"trustDelta": 4, "squadMoraleDelta": 4},
                },
            },
            {
                "id": "cobrar_metas_duras",
                "label": "Convocar reunião dura no CT e impor ultimato por resultados",
                "summary": "Acalma a pressão imediata no Conselho Deliberativo, mas abala a confiança do treinador e tensiona o vestiário.",
                "advisorNote": "Chefe de Gabinete: 'Mostra pulso para o Conselho hoje, mas pode quebrar o elo com a comissão técnica.'",
                "visibleTradeoffs": ["+5 Apoio CD", "-12 Relação Técnico", "-6 Moral Elenco", "-2 Governança"],
                "effects": {
                    "councilSupportDelta": 5,
                    "coachConfidenceDelta": -12,
                    "squadMoraleDelta": -6,
                    "governanceDelta": -2,
                },
            },
            {
                "id": "bicho_extra_recuperacao",
                "label": "Oferecer premiação extra de R$ 2,5 mi por reação imediata",
                "summary": "Reacende o elenco e sustenta o treinador no curto prazo, drenando caixa e irritando a ala de austeridade fiscal.",
                "advisorNote": "CFO: 'Dinheiro fora do orçamento previsto no CD, mas o elenco costuma reagir rápido a incentivos diretos.'",
                "visibleTradeoffs": ["-R$ 2,5 mi Caixa", "+8 Moral Elenco", "+5 Relação Técnico", "-4 Governança"],
                "effects": {
                    "cashDeltaMillions": -2.5,
                    "squadMoraleDelta": 8,
                    "coachConfidenceDelta": 5,
                    "governanceDelta": -4,
                },
            },
        ],
    },
    {
        "id": "fut_revisao_salarial_titular",
        "category": "FUTEBOL",
        "title": "Staff de Titular Pede Revisão Salarial Sob Assédio do Exterior",
        "senderRole": "Empresário / Staff de Atleta",
        "briefing": (
            "O estafe de um dos pilares do time titular procurou a diretoria alegando sondagens do futebol árabe "
            "e europeu. Exigem valorização salarial imediata para renovar o vínculo e encerrar rumores "
            "antes da próxima janela."
        ),
        "urgencyDays": 5,
        "trigger": {
            "minMonth": 2,
            "maxMonth": 11,
            "randomWeight": 12,
            "cooldownMonths": 6,
        },
        "options": [
            {
                "id": "conceder_aumento_cheio",
                "label": "Conceder reajuste integral (+R$ 0,6 mi/mês na folha)",
                "summary": "Mantém o vestiário motivado e o treinador satisfeito, mas infla permanentemente a folha salarial e fere o teto orçamentário.",
                "advisorNote": "CFO: 'Cuidado com efeito cascata: outros titulares podem pedir o mesmo reajuste em seguida.'",
                "visibleTradeoffs": ["+R$ 0,6 mi/m Folha", "+7 Moral Elenco", "+5 Relação Técnico", "-4 Governança"],
                "effects": {
                    "monthlyCostDeltaMillions": 0.6,
                    "squadMoraleDelta": 7,
                    "coachConfidenceDelta": 5,
                    "governanceDelta": -4,
                },
                "delayedConsequence": {
                    "delayMonths": 3,
                    "probability": 0.45,
                    "headline": "Outros líderes do elenco cobram equiparação salarial",
                    "description": "O aumento fora do padrão abriu precedente no vestiário e aumentou a pressão sobre a diretoria de futebol.",
                    "effects": {"squadMoraleDelta": -4, "monthlyCostDeltaMillions": 0.3},
                },
            },
            {
                "id": "recusar_manter_contrato",
                "label": "Recusar o reajuste e exigir cumprimento do contrato vigente",
                "summary": "Protege a folha salarial e reforça autoridade fiscal, mas gera insatisfação no vestiário e atrito com o agente.",
                "advisorNote": "Diretor de Futebol: 'Disciplina salarial é vital, mas podemos perder rendimento técnico do jogador por algumas semanas.'",
                "visibleTradeoffs": ["+6 Governança", "+3 Confiança", "-7 Moral Elenco", "-4 Relação Técnico"],
                "effects": {
                    "governanceDelta": 6,
                    "trustDelta": 3,
                    "squadMoraleDelta": -7,
                    "coachConfidenceDelta": -4,
                },
            },
            {
                "id": "luvas_por_metas",
                "label": "Negociar bônus por metas + luvas à vista de R$ 3,0 mi",
                "summary": "Evita inchar a folha mensal fixa (CLT) pagando luvas controladas hoje, equilibrando vestiário e orçamento.",
                "advisorNote": "CFO: 'Consome R$ 3 mi do caixa agora, mas impede aumento fixo recorrente com encargos de 38%.'",
                "visibleTradeoffs": ["-R$ 3,0 mi Caixa", "+4 Moral Elenco", "+3 Governança"],
                "effects": {
                    "cashDeltaMillions": -3.0,
                    "squadMoraleDelta": 4,
                    "governanceDelta": 3,
                },
            },
        ],
    },
    {
        "id": "fut_gramado_morumbis_show",
        "category": "FUTEBOL",
        "title": "Crise no Gramado do MorumBIS Após Agenda de Mega-Shows",
        "senderRole": "Diretor Executivo de Futebol & Estádio",
        "briefing": (
            "A montagem de palco no MorumBIS danificou severamente a área sul do gramado às vésperas de uma "
            "sequência decisiva. O departamento médico alerta que jogar no tapete irregular eleva o risco de lesões "
            "musculares e articulares nos titulares."
        ),
        "urgencyDays": 4,
        "trigger": {
            "hasUpcomingShow": True,
            "randomWeight": 20,
            "cooldownMonths": 5,
        },
        "options": [
            {
                "id": "troca_emergencial_tapete",
                "label": "Troca emergencial de gramado premium (R$ 4,2 mi)",
                "summary": "Restaura a qualidade do campo no MorumBIS e agrada elenco e comissão técnica, pesando imediatamente no caixa.",
                "advisorNote": "Diretor de Futebol: 'Investimento salgado, mas protege ativos milionários do elenco contra lesões de 3 meses.'",
                "visibleTradeoffs": ["-R$ 4,2 mi Caixa", "+18 Gramado", "+7 Relação Técnico", "+4 Moral Elenco"],
                "effects": {
                    "cashDeltaMillions": -4.2,
                    "pitchConditionDelta": 18,
                    "coachConfidenceDelta": 7,
                    "squadMoraleDelta": 4,
                },
            },
            {
                "id": "manter_morumbis_castigado",
                "label": "Jogar no MorumBIS sem reforma (preservar caixa)",
                "summary": "Economiza R$ 4,2 mi e mantém bilheteria cheia, mas derruba o estado do gramado, irrita o técnico e aumenta risco de lesão.",
                "advisorNote": "DM / REFFIS Plus: 'O gramado pesado vai cobrar seu preço no departamento médico nas próximas rodadas.'",
                "visibleTradeoffs": ["+R$ 0 Caixa (Economia)", "-18 Gramado (Lesões↑)", "-8 Relação Técnico", "-5 Moral Elenco"],
                "effects": {
                    "pitchConditionDelta": -18,
                    "coachConfidenceDelta": -8,
                    "squadMoraleDelta": -5,
                },
                "delayedConsequence": {
                    "delayMonths": 1,
                    "probability": 0.55,
                    "headline": "Gramado irregular do MorumBIS gera críticas na transmissão nacional",
                    "description": "Comentaristas e jogadores adversários criticam o estado do campo, arranhando a imagem da arena.",
                    "effects": {"relevanceDelta": -2, "trustDelta": -3},
                },
            },
            {
                "id": "tratamento_parcial_pacaembu",
                "label": "Recuperação parcial (R$ 1,8 mi) e revezar treino em Cotia",
                "summary": "Solução intermediária que reduz o dano sem estourar o caixa, deixando o gramado apenas razoável.",
                "advisorNote": "Diretor de Estádio: 'Mitiga o pior risco de lesão sem comprometer nossa reserva de curto prazo.'",
                "visibleTradeoffs": ["-R$ 1,8 mi Caixa", "+6 Gramado", "-2 Relação Técnico"],
                "effects": {
                    "cashDeltaMillions": -1.8,
                    "pitchConditionDelta": 6,
                    "coachConfidenceDelta": -2,
                },
            },
        ],
    },
    {
        "id": "fut_pressao_vitrine_cotia",
        "category": "FUTEBOL",
        "title": "Pressão por Vitrine de Joia de Cotia Antes da Janela Europeia",
        "senderRole": "Diretor Financeiro & Conselheiros",
        "briefing": (
            "Olheiros europeus estão em São Paulo nas próximas semanas e o CFO lembra que o orçamento depende "
            "de vendas Made in Cotia. Parte da diretoria sugere pedir ao treinador para escalar um jovem da base "
            "como titular mesmo em detrimento da escolha puramente técnica."
        ),
        "urgencyDays": 5,
        "trigger": {
            "minMonth": 4,
            "maxMonth": 8,
            "randomWeight": 11,
            "cooldownMonths": 7,
        },
        "options": [
            {
                "id": "blindar_autonomia_tecnico",
                "label": "Respeitar 100% a autonomia esportiva do treinador",
                "summary": "Preserva a autoridade da comissão e a governança profissional, mas frustra a expectativa de caixa rápido no CD.",
                "advisorNote": "Diretor de Futebol: 'Interferir na escalação destrói o vestiário. Quem escala é o técnico.'",
                "visibleTradeoffs": ["+8 Relação Técnico", "+5 Governança", "+3 Moral Elenco", "-4 Apoio CD"],
                "effects": {
                    "coachConfidenceDelta": 8,
                    "governanceDelta": 5,
                    "squadMoraleDelta": 3,
                    "councilSupportDelta": -4,
                },
            },
            {
                "id": "sugerir_vitrine_cotia",
                "label": "Pressionar por minutagem imediata para valorizar venda",
                "summary": "Atrai interesse imediato do mercado (bônus de vitrine e relevância), mas fere a autonomia do técnico e a governança.",
                "advisorNote": "CFO: 'Se o garoto brilhar na janela, pode salvar o fechamento do ano — mas o técnico vai ficar furioso.'",
                "visibleTradeoffs": ["+3 Relevância", "+4 Base", "-10 Relação Técnico", "-5 Governança"],
                "effects": {
                    "relevanceDelta": 3,
                    "coachConfidenceDelta": -10,
                    "governanceDelta": -5,
                    "blocSupportDelta": {"base": 4},
                },
                "delayedConsequence": {
                    "delayMonths": 2,
                    "probability": 0.55,
                    "headline": "Vitrine de Cotia rende bônus de parceria internacional (+R$ 6,5 mi)",
                    "description": "Clubes europeus fecham prioridade de observação de atletas de Cotia com pagamento à vista.",
                    "effects": {"cashDeltaMillions": 6.5, "trustDelta": 2},
                },
            },
            {
                "id": "plano_integrado_base",
                "label": "Alinhar programa gradual de transição entre Cotia e Barra Funda",
                "summary": "Investe R$ 1,5 mi em estrutura de integração e fisiologia para acelerar a prontidão sem interferir na escalação.",
                "advisorNote": "Diretor de Base: 'Custa um pouco hoje, mas gera valor sustentável sem quebrar a hierarquia técnica.'",
                "visibleTradeoffs": ["-R$ 1,5 mi Caixa", "+4 Governança", "+4 Relação Técnico", "+2 Relevância"],
                "effects": {
                    "cashDeltaMillions": -1.5,
                    "governanceDelta": 4,
                    "coachConfidenceDelta": 4,
                    "relevanceDelta": 2,
                },
            },
        ],
    },

    # =====================================================================
    # COMERCIAL (3 dilemas)
    # =====================================================================
    {
        "id": "com_bet_polemica_premio",
        "category": "COMERCIAL",
        "title": "Oferta de Patrocínio Pontual de Casa de Apostas Offshore",
        "senderRole": "Diretor Comercial & Marketing",
        "briefing": (
            "Uma plataforma de apostas ainda sem licenciamento definitivo no Brasil oferece R$ 13 mi à vista "
            "por ativação de marca e propriedade digital por 6 meses — quase o dobro do valor de mercado. "
            "O jurídico alerta para risco reputacional e reação negativa de outros patrocinadores."
        ),
        "urgencyDays": 5,
        "trigger": {
            "randomWeight": 12,
            "cooldownMonths": 7,
        },
        "options": [
            {
                "id": "aceitar_cheque_offshore",
                "label": "Fechar o contrato pontual (+R$ 13,0 mi imediatos)",
                "summary": "Resolve aperto imediato no caixa, mas derruba Confiança Geral (RC) e Governança e traz risco de crise regulatória.",
                "advisorNote": "Compliance: 'Cheque tentador, mas marcas multinacionais recuam quando veem parceiros sem licença.'",
                "visibleTradeoffs": ["+R$ 13,0 mi Caixa", "-8 Confiança (RC↓)", "-8 Governança", "⚠ Risco Reputacional 3m"],
                "effects": {
                    "cashDeltaMillions": 13.0,
                    "trustDelta": -8,
                    "governanceDelta": -8,
                },
                "delayedConsequence": {
                    "delayMonths": 3,
                    "probability": 0.65,
                    "headline": "Órgão regulador notifica patrocinador pontual e expõe marca do SPFC",
                    "description": "O episódio gera desgaste na imprensa de negócios e força rescisão antecipada com perda de imagem.",
                    "effects": {"trustDelta": -7, "relevanceDelta": -2, "governanceDelta": -4},
                },
            },
            {
                "id": "exigir_compliance_menor",
                "label": "Exigir regularização prévia (aceitar ativação menor de R$ 5,5 mi)",
                "summary": "Garante receita limpa com empresa local licenciada parceira, somando pontos de Confiança e Governança.",
                "advisorNote": "Diretor Comercial: 'Menos dinheiro hoje, mas protege nosso Rating Comercial para a renovação do Máster.'",
                "visibleTradeoffs": ["+R$ 5,5 mi Caixa", "+4 Confiança (RC↑)", "+4 Governança"],
                "effects": {
                    "cashDeltaMillions": 5.5,
                    "trustDelta": 4,
                    "governanceDelta": 4,
                },
            },
            {
                "id": "recusar_proteger_marca",
                "label": "Recusar publicamente e posicionar marca como selo premium",
                "summary": "Abre mão de qualquer caixa agora, mas eleva Confiança Geral e Relevância de Marca no mercado corporativo.",
                "advisorNote": "Diretor Comercial: 'Grandes bancos e multinacionais adoram esse posicionamento de longo prazo.'",
                "visibleTradeoffs": ["+7 Confiança (RC↑)", "+3 Relevância", "+6 Governança", "R$ 0 Caixa imediato"],
                "effects": {
                    "trustDelta": 7,
                    "relevanceDelta": 3,
                    "governanceDelta": 6,
                },
            },
        ],
    },
    {
        "id": "com_socio_torcedor_reajuste",
        "category": "COMERCIAL",
        "title": "Estratégia do Sócio Torcedor: Reajuste de Preço vs. Massa Popular",
        "senderRole": "Diretoria de Marketing & Sócio Torcedor",
        "briefing": (
            "A base do Sócio Torcedor estagnou e o departamento comercial apresenta dois caminhos opostos "
            "para o próximo semestre: reajustar os planos em 18% para maximizar receita por membro ou lançar "
            "campanha popular congelando valores com forte investimento em mídia."
        ),
        "urgencyDays": 5,
        "trigger": {
            "minMonth": 2,
            "maxMonth": 10,
            "randomWeight": 11,
            "cooldownMonths": 7,
        },
        "options": [
            {
                "id": "reajustar_planos_st",
                "label": "Reajustar planos em 18% (foco em margem e caixa)",
                "summary": "Gera entrada adicional de R$ 7,5 mi no ciclo, mas provoca cancelamentos e irritação na torcida organizada e comum.",
                "advisorNote": "CFO: 'Aumenta o ticket médio rapidamente, mas pode reduzir a ocupação do MorumBIS em jogos menores.'",
                "visibleTradeoffs": ["+R$ 7,5 mi Caixa", "-3 Relevância", "-4 Apoio CD", "-3 Confiança"],
                "effects": {
                    "cashDeltaMillions": 7.5,
                    "relevanceDelta": -3,
                    "councilSupportDelta": -4,
                    "trustDelta": -3,
                },
            },
            {
                "id": "campanha_popular_st",
                "label": "Congelar preços e investir R$ 3,5 mi em campanha popular",
                "summary": "Impulsiona engajamento, Relevância Nacional e apoio nas arquibancadas, consumindo caixa imediato.",
                "advisorNote": "Marketing: 'Constrói uma base maior para rentabilizar nos próximos dois anos e melhora o clima no estádio.'",
                "visibleTradeoffs": ["-R$ 3,5 mi Caixa", "+4 Relevância (RC↑)", "+4 Confiança", "+4 Moral Elenco"],
                "effects": {
                    "cashDeltaMillions": -3.5,
                    "relevanceDelta": 4,
                    "trustDelta": 4,
                    "squadMoraleDelta": 4,
                },
                "delayedConsequence": {
                    "delayMonths": 3,
                    "probability": 0.60,
                    "headline": "Campanha popular bate recorde de adesões no Sócio Torcedor (+R$ 6,0 mi)",
                    "description": "O salto na base ativa supera a projeção inicial e fortalece o fluxo recorrente do clube.",
                    "effects": {"cashDeltaMillions": 6.0, "relevanceDelta": 2},
                },
            },
            {
                "id": "plano_vip_corporativo",
                "label": "Manter tabela atual e criar camarote VIP corporativo (-R$ 1,5 mi)",
                "summary": "Custo moderado que melhora o relacionamento com patrocinadores e traz retorno gradual sem atrito com a arquibancada.",
                "advisorNote": "Diretor Comercial: 'Equilibra caixa e relacionamento B2B sem arriscar desgaste popular.'",
                "visibleTradeoffs": ["-R$ 1,5 mi Caixa", "+5 Confiança (RC↑)", "+2 Governança"],
                "effects": {
                    "cashDeltaMillions": -1.5,
                    "trustDelta": 5,
                    "governanceDelta": 2,
                },
            },
        ],
    },
    {
        "id": "com_turne_internacional_fifa",
        "category": "COMERCIAL",
        "title": "Convite para Amistoso Internacional na Data FIFA (EUA / México)",
        "senderRole": "Diretor Comercial & Internacional",
        "briefing": (
            "Uma promotora internacional oferece cachê líquido de R$ 8,5 mi em dólar para o São Paulo disputar "
            "um amistoso de exibição durante a pausa da Data FIFA. O técnico alerta que a viagem de 10 horas "
            "quebra o microciclo de treinos e eleva o cansaço do elenco."
        ),
        "urgencyDays": 5,
        "trigger": {
            "minMonth": 3,
            "maxMonth": 10,
            "randomWeight": 10,
            "cooldownMonths": 8,
        },
        "options": [
            {
                "id": "aceitar_turne_titulares",
                "label": "Aceitar com força máxima (+R$ 8,5 mi e marca global)",
                "summary": "Injeta divisas imediatas e eleva Relevância de Marca, mas desgasta o elenco e irrita a comissão técnica.",
                "advisorNote": "Diretor de Futebol: 'O financeiro comemora, mas perderemos 6 dias de treino e voltaremos desgastados.'",
                "visibleTradeoffs": ["+R$ 8,5 mi Caixa", "+4 Relevância", "-7 Relação Técnico", "-6 Moral/Físico"],
                "effects": {
                    "cashDeltaMillions": 8.5,
                    "relevanceDelta": 4,
                    "coachConfidenceDelta": -7,
                    "squadMoraleDelta": -6,
                },
            },
            {
                "id": "recusar_priorizar_ct",
                "label": "Recusar a turnê e priorizar intertemporada na Barra Funda",
                "summary": "Abre mão de R$ 8,5 mi fáceis, mas entrega semana cheia ao treinador e aumenta coesão esportiva.",
                "advisorNote": "Treinador: 'Essa semana fechada no CT vale pontos preciosos no Brasileirão e nas copas.'",
                "visibleTradeoffs": ["+8 Relação Técnico", "+6 Moral Elenco", "-2 Relevância", "Abre mão de R$ 8,5 mi"],
                "effects": {
                    "coachConfidenceDelta": 8,
                    "squadMoraleDelta": 6,
                    "relevanceDelta": -2,
                },
            },
            {
                "id": "delegacao_mista_cotia",
                "label": "Negociar delegação mista com reservas e Cotia (+R$ 4,0 mi)",
                "summary": "Reduz o cachê pela metade, mas protege titulares e dá rodagem internacional aos jovens da base.",
                "advisorNote": "Diretor Comercial: 'Compromisso inteligente: entra dinheiro novo e a marca ganha exposição sem estourar o elenco.'",
                "visibleTradeoffs": ["+R$ 4,0 mi Caixa", "+2 Relevância", "+2 Relação Técnico", "-2 Confiança"],
                "effects": {
                    "cashDeltaMillions": 4.0,
                    "relevanceDelta": 2,
                    "coachConfidenceDelta": 2,
                    "trustDelta": -2,
                },
            },
        ],
    },

    # =====================================================================
    # IMPRENSA (3 dilemas)
    # =====================================================================
    {
        "id": "imp_vazamento_audio_bastidores",
        "category": "IMPRENSA",
        "title": "Vazamento de Áudio de Bastidores Sobre Contas e Vestiário",
        "senderRole": "Assessoria de Comunicação & Imprensa",
        "briefing": (
            "Um áudio gravado em reunião interna de conselheiros vazou para portais esportivos, citando "
            "dificuldades de fluxo de caixa e divergências sobre a folha salarial. Repórteres aguardam "
            "posicionamento oficial da Presidência na porta do MorumBIS."
        ),
        "urgencyDays": 3,
        "trigger": {
            "randomWeight": 12,
            "cooldownMonths": 6,
        },
        "options": [
            {
                "id": "coletiva_transparente",
                "label": "Dar coletiva aberta expondo os números reais da DRE e Caixa",
                "summary": "Estanca especulações e conquista credibilidade no mercado e imprensa, incomodando conselheiros citados no áudio.",
                "advisorNote": "Comunicação: 'Transparência desarma boatos em 24h, mas alguns caciques do Conselho não gostam de exposição.'",
                "visibleTradeoffs": ["+6 Confiança", "+6 Governança", "-5 Apoio CD", "-6 Gestão Anterior"],
                "effects": {
                    "trustDelta": 6,
                    "governanceDelta": 6,
                    "councilSupportDelta": -5,
                    "blocSupportDelta": {"anterior": -6, "renovacao": 6},
                },
            },
            {
                "id": "nota_curta_silencio",
                "label": "Emitir nota protocolar curta e evitar entrevistas",
                "summary": "Evita atrito direto no Conselho Deliberativo, mas deixa o noticiário negativo circular e reduz confiança comercial.",
                "advisorNote": "Diretor Comercial: 'Silêncio prolongado faz patrocinadores ligarem perguntando se a situação é pior do que parece.'",
                "visibleTradeoffs": ["+3 Apoio CD", "-6 Confiança", "-3 Relevância", "-3 Moral Elenco"],
                "effects": {
                    "councilSupportDelta": 3,
                    "trustDelta": -6,
                    "relevanceDelta": -3,
                    "squadMoraleDelta": -3,
                },
            },
            {
                "id": "sindicancia_interna",
                "label": "Abrir sindicância interna e reunir o elenco no CT",
                "summary": "Mostra autoridade para o elenco e comissão técnica, mas cria clima de caça às bruxas no Conselho.",
                "advisorNote": "Chefe de Gabinete: 'Segura o vestiário hoje, mas pode provocar retaliação de conselheiros na próxima votação.'",
                "visibleTradeoffs": ["+5 Moral Elenco", "+4 Relação Técnico", "-7 Apoio CD", "-2 Confiança"],
                "effects": {
                    "squadMoraleDelta": 5,
                    "coachConfidenceDelta": 4,
                    "councilSupportDelta": -7,
                    "trustDelta": -2,
                },
                "delayedConsequence": {
                    "delayMonths": 2,
                    "probability": 0.50,
                    "headline": "Sindicância sobre vazamento azeda relação com bancada no CD",
                    "description": "Conselheiros acusam a presidência de perseguição interna e organizam bloco crítico no plenário.",
                    "effects": {"councilSupportDelta": -5, "blocSupportDelta": {"oposicao": -6}},
                },
            },
        ],
    },
    {
        "id": "imp_crise_arbitragem_cbf",
        "category": "IMPRENSA",
        "title": "Revolta Contra a Arbitragem: Ir aos Microfones ou Ofício à CBF?",
        "senderRole": "Diretoria de Futebol & Comunicação",
        "briefing": (
            "Após uma sequência de lances polêmicos do VAR contra o São Paulo, a torcida e ex-jogadores "
            "cobram uma postura explosiva da Presidência contra a comissão de arbitragem da CBF. "
            "O jurídico alerta que declarações fortes podem gerar denúncia e multa no STJD."
        ),
        "urgencyDays": 3,
        "trigger": {
            "minMonth": 2,
            "maxMonth": 11,
            "randomWeight": 11,
            "cooldownMonths": 6,
        },
        "options": [
            {
                "id": "coletiva_explosiva_cbf",
                "label": "Subir o tom nos microfones contra a CBF e o VAR",
                "summary": "Inflama a torcida, fortalece o vestiário e gera grande repercussão midiática, mas fere governança e arrisca punição no STJD.",
                "advisorNote": "Jurídico: 'Ganha a arquibancada na hora, mas quase certamente seremos denunciados no STJD.'",
                "visibleTradeoffs": ["+4 Relevância", "+6 Moral Elenco", "+4 Base", "-5 Governança", "⚠ Risco STJD 1m"],
                "effects": {
                    "relevanceDelta": 4,
                    "squadMoraleDelta": 6,
                    "governanceDelta": -5,
                    "blocSupportDelta": {"base": 4, "tradicao": 4},
                },
                "delayedConsequence": {
                    "delayMonths": 1,
                    "probability": 0.65,
                    "headline": "STJD aplica multa de R$ 1,2 mi e advertência à diretoria do SPFC",
                    "description": "O tribunal esportivo puniu as declarações contra a arbitragem, gerando desgaste com patrocinadores institucionais.",
                    "effects": {"cashDeltaMillions": -1.2, "trustDelta": -3},
                },
            },
            {
                "id": "oficio_tecnico_cbf",
                "label": "Protocolar dossiê técnico formal na CBF sem estardalhaço",
                "summary": "Mantém postura institucional admirada por patrocinadores e governança, mas frustra a cobrança imediata da torcida.",
                "advisorNote": "Comunicação: 'Elegante e seguro juridicamente, porém a arquibancada pode achar a reação tímida.'",
                "visibleTradeoffs": ["+5 Governança", "+4 Confiança", "-3 Relevância", "-3 Moral Elenco"],
                "effects": {
                    "governanceDelta": 5,
                    "trustDelta": 4,
                    "relevanceDelta": -3,
                    "squadMoraleDelta": -3,
                },
            },
            {
                "id": "bloco_clubes_liga",
                "label": "Articular nota conjunta com outros clubes da liga",
                "summary": "Equilibra protagonismo institucional e respaldo ao elenco com esforço político moderado.",
                "advisorNote": "Chefe de Gabinete: 'Dilui o risco de punição individual e projeta liderança institucional do São Paulo.'",
                "visibleTradeoffs": ["+3 Confiança", "+2 Relevância", "+3 Relação Técnico", "-2 Base"],
                "effects": {
                    "trustDelta": 3,
                    "relevanceDelta": 2,
                    "coachConfidenceDelta": 3,
                    "blocSupportDelta": {"base": -2, "renovacao": 3},
                },
            },
        ],
    },
    {
        "id": "imp_materia_investigativa_divida",
        "category": "IMPRENSA",
        "title": "Reportagem Especial Sobre Endividamento e Salários do SPFC",
        "senderRole": "Assessoria de Imprensa & RI",
        "briefing": (
            "Um grande jornal econômico prepara reportagem de capa comparando a dívida e o custo financeiro "
            "do São Paulo aos rivais mais capitalizados. O repórter enviou 12 perguntas técnicas sobre "
            "juros bancários, fluxo de caixa e metas de venda de atletas."
        ),
        "urgencyDays": 4,
        "trigger": {
            "minDebtMillions": 820,
            "randomWeight": 11,
            "cooldownMonths": 6,
        },
        "options": [
            {
                "id": "entrevista_tecnica_cfo",
                "label": "Abrir os números com o CFO e apresentar plano de saneamento",
                "summary": "Impressiona o mercado financeiro e eleva Confiança Geral, mas expõe o aperto de caixa e cobra austeridade no CD.",
                "advisorNote": "CFO: 'O mercado prefere a verdade dura com plano sério do que discurso ufanista sem lastro.'",
                "visibleTradeoffs": ["+7 Confiança (RC↑)", "+6 Governança", "-4 Apoio CD", "-2 Moral Elenco"],
                "effects": {
                    "trustDelta": 7,
                    "governanceDelta": 6,
                    "councilSupportDelta": -4,
                    "squadMoraleDelta": -2,
                },
            },
            {
                "id": "discurso_otimista_marca",
                "label": "Focar no tamanho da marca, títulos e força da torcida",
                "summary": "Empolga a arquibancada e sustenta Relevância, mas economistas classificam a resposta como evasiva.",
                "advisorNote": "Comunicação: 'Agradável para a torcida, porém os bancos e patrocinadores queriam ver números de fluxo de caixa.'",
                "visibleTradeoffs": ["+3 Relevância", "+4 Apoio CD", "-5 Confiança", "-4 Governança"],
                "effects": {
                    "relevanceDelta": 3,
                    "councilSupportDelta": 4,
                    "trustDelta": -5,
                    "governanceDelta": -4,
                },
            },
            {
                "id": "direito_resposta_juridico",
                "label": "Contestar metodologia da matéria via nota jurídica",
                "summary": "Agrada a ala mais combativa da base, mas gera atrito com a imprensa de negócios e arranha a credibilidade.",
                "advisorNote": "Jurídico: 'Evita ceder dados extras, mas brigar com jornal econômico costuma ter efeito bumerangue.'",
                "visibleTradeoffs": ["+5 Base", "-6 Confiança", "-4 Governança", "-2 Relevância"],
                "effects": {
                    "trustDelta": -6,
                    "governanceDelta": -4,
                    "relevanceDelta": -2,
                    "blocSupportDelta": {"base": 5, "renovacao": -5},
                },
            },
        ],
    },
]
