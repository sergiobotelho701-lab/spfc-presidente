// Contrato oficial de dados — Sistema de Eventos de Gabinete (v6)

export type EventCategory =
  | 'FINANCAS'
  | 'POLITICA'
  | 'FUTEBOL'
  | 'COMERCIAL'
  | 'IMPRENSA';

export interface EventTriggerCondition {
  minMonth?: number;          // 1..12
  maxMonth?: number;
  maxILC?: number;            // ex: dispara se ILC < 0.55
  minDebtMillions?: number;
  minConsecutiveLosses?: number;
  hasUpcomingShow?: boolean;
  minCouncilOppositionPct?: number;
  randomWeight: number;       // peso base para sorteio mensal
  cooldownMonths: number;     // meses antes de poder repetir
}

export interface EventEffects {
  cashDeltaMillions?: number;       // impacto imediato no caixa
  monthlyCostDeltaMillions?: number;// impacto recorrente na folha/custeio
  trustDelta?: number;              // Confiança Geral (C) [-100..+100]
  relevanceDelta?: number;          // Relevância Nacional (R)
  governanceDelta?: number;         // Nota de Governança / Rigor do CA
  councilSupportDelta?: number;     // Apoio médio no Conselho Deliberativo
  blocSupportDelta?: Record<string, number>; // impacto específico por bloco
  squadMoraleDelta?: number;        // Moral do elenco / vestiário
  coachConfidenceDelta?: number;    // Relação com o treinador
  salaryDelayDelta?: number;        // Ajuste no índice de atraso salarial
  pitchConditionDelta?: number;     // Estado do gramado (risco de lesão)
}

export interface DelayedConsequence {
  delayMonths: number;
  probability: number;        // 0..1
  headline: string;
  description: string;
  effects: EventEffects;
}

export interface CabinetEventOption {
  id: string;
  label: string;              // título curto da decisão
  summary: string;            // descrição executiva da ação
  advisorNote: string;        // parecer breve do CFO, Diretor de Futebol ou Chefe de Gabinete
  visibleTradeoffs: string[]; // ex: ["+R$ 8 mi Caixa", "-6 Governança", "-4 Confiança"]
  effects: EventEffects;
  delayedConsequence?: DelayedConsequence;
}

export interface CabinetEvent {
  id: string;
  category: EventCategory;
  title: string;
  senderRole: string;         // ex: "Presidente do Conselho Fiscal", "Empresário / Staff", "Diretor Executivo de Futebol"
  briefing: string;           // texto enxuto (3–4 linhas) contextualizando a crise/oportunidade
  urgencyDays: number;        // prazo para resposta antes de expirar com penalidade padrão
  trigger: EventTriggerCondition;
  options: [CabinetEventOption, CabinetEventOption, ...CabinetEventOption[]]; // mínimo 2, ideal 3 opções
}
