/* ==========================================================================
   MANDATO FC v9.6 — Frontend SPA de Gestão Presidencial
   ========================================================================== */

let DATA = null;
let SCREEN = "home";
let SUBTAB = {};
let NAV_HIST = ["home"];
let NAV_IDX = 0;

// Estados de UI locais
const CD_FILTER = { q: "", type: "", gender: "", faction: "", vote: "" };
let PARL_MODE = "faction";        // "faction" | "vote" | "type"
let SELECTED_COUNCILOR_ID = null; // conselheiro inspecionado no parlamento
let CAL_MONTH = null;             // 1..12 no calendário mensal
let COMP_YEAR = "current";        // "current" ou ano numérico do season_archive
let FIN_YEAR = "current";         // "current" ou ano encerrado do financial_history (v8.0)
let SELECTED_SPOT = null;         // {category, id} selecionado no SVG 2D Camisa/MorumBIS
let BUDGET_DRAFT_LOCAL = null;    // valores atuais nos sliders da janela de Nov–Dez
let BUDGET_SALES_LOCAL = 180.0;
let BUDGET_TARGETS_LOCAL = null;  // metas esportivas escolhidas na janela orçamentária (v8.0)
let FIN_COMP_MODE = "receitas";   // "receitas" | "despesas" no donut interativo
let FIN_BUD_MODE = "areas";       // "areas" | "execucao" no bloco de orçamento
let HIGHLIGHT_TARGET = null;      // data-dl alvo para destaque pós-deep-link
let LAST_CABINET_SHOWN_ID = null; // controla abertura automática única do modal de Gabinete
let CABINET_SELECTED_OPT_ID = null; // opção selecionada no Dossiê Presidencial (v7)
let ACTIVE_PLAYER_MODAL_ID = null;  // ID do atleta aberto no modal de Gestão Ativa
let INBOX_SELECTED_ID = null;       // item selecionado no Mestre-Detalhe da Inbox (v8.1)
let INBOX_SHOW_PREFS = false;       // painel de silenciamento de categorias da Inbox (v8.1)
let INBOX_VISITED_FOR_UNREAD = false; // fluxo Continuar Inbox-First (v8.1)
let VOTE_ANIM_TIMER = null;         // timer da apuração animada de 5s no Conselho (v8.1)
let TOAST_HIDE_TIMER = null;        // timer de auto-fechamento do toast flutuante

const MONTHS_PT = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"];
const MONTHS_FULL = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"];

const CAB_CAT_LABELS = {
  FINANCAS: "FINANÇAS",
  POLITICA: "POLÍTICA",
  FUTEBOL: "FUTEBOL",
  COMERCIAL: "COMERCIAL",
  IMPRENSA: "IMPRENSA",
};

const SCREEN_META = {
  home: { title: "Início", tabs: [["resumo", "Visão Geral"], ["noticias", "Bastidores & Diário"]] },
  inbox: { title: "Caixa de Entrada", tabs: [["mensagens", "Mensagens & Pendências"], ["feed", "Rede Social"]] },
  calendario: { title: "Calendário", tabs: [["mensal", "Calendário Mês a Mês"], ["lista", "Todos os Jogos do Ano"]] },
  conselho: { title: "Conselho Deliberativo", tabs: [["parlamento", "Parlamento (260)"], ["lista", "Busca Nominal & Mesa"], ["votacoes", "Atas de Votações"]] },
  poderes: { title: "Poderes & Diretoria", tabs: [["ca", "Conselho de Administração"], ["executiva", "Diretoria Executiva"], ["sociais", "Diretorias Sociais"], ["orgaos", "Consultivo & Fiscal"]] },
  estatuto: { title: "Estatuto & Reformas", tabs: [["reformas", "Propor Reformas (Art. 145)"], ["vigente", "Estatuto Vigente"]] },
  financas: {
    title: "Finanças & Orçamento",
    hideSubbar: true,
    tabs: [
      ["visao", "Visão Geral & Fluxo"],
      ["dividas", "Dívidas"],
      ["glossario", "Glossário & Regras"],
    ],
  },
  comercial: {
    title: "Marketing & Comercial",
    tabs: [
      ["painel", "Rating Comercial & Patrocínios"],
      ["camisa_estadio", "Camisa, Estádio & Shows"],
    ],
  },
  infraestrutura: {
    title: "Infraestrutura do Clube",
    tabs: [["ativos", "Estádio, CT & Base"], ["obras", "Projetos & Megaobras"]],
  },
  elenco: { title: "Elenco Profissional", tabs: [["plantel", "Plantel & Gestão Ativa"], ["artilharia", "Artilharia & Gols"], ["contratos", "Contratos & Renovações"], ["dm", "Departamento Médico (DM)"]] },
  tecnico: {
    title: "Técnico & Tática",
    tabs: [
      ["plano", "Tática & Probabilidades"],
      ["ultimo", "Último Jogo"],
      ["arbitragem", "Arbitragem & CBF"],
      ["mercado_tec", "Mercado de Treinadores"],
    ],
  },
  competicoes: {
    title: "Competições",
    tabs: [
      ["brasileirao", "Liga Nacional"],
      ["paulistao", "Campeonato Estadual"],
      ["copa_brasil", "Copa Nacional"],
      ["continental", "Continental"],
      ["arquivo", "Arquivo Histórico"],
    ],
  },
  mercado: {
    title: "Mercado & Scout",
    tabs: [
      ["scout", "Alvos & Oportunidades"],
      ["equipe", "Equipe de Scout & Planejamento"],
      ["propostas", "Propostas Recebidas"],
    ],
  },
  torcida: {
    title: "Torcida",
    tabs: [
      ["painel", "Termômetro & Perfis"],
      ["liderancas", "Lideranças & Ingressos"],
    ],
  },
  cotia: { title: "Base & Formação", tabs: [["academia", "Safra Sub-20, Assédio & Diretrizes"]] },
};

// ---------------- Glossário de Tooltips (exclusivamente em hover) ----------------
const FIN_TOOLTIPS = {
  rating: {
    title: "Rating de Crédito",
    body: "Classificação de risco financeiro do clube perante bancos e FIDCs (BBB+, BB, B ou CCC), definida pelo Spread de Risco.",
    impact: "Quanto melhor o rating, menores os juros bancários, menor o deságio no FIDC e maior a Confiança Geral do mercado.",
  },
  macro: {
    title: "Cenário Macro (Selic / CDI)",
    body: "A taxa básica Selic baliza o CDI mensal que remunera a Cesta Bancária/FIDC e corrige os parcelamentos fiscais (PROFUT/PGFN).",
    impact: "Juros altos encarecem a rolagem da dívida de curto prazo e exigem disciplina de caixa.",
  },
  spread: {
    title: "Spread de Risco Dinâmico",
    body: "Sobretaxa anual (4,0% a 8,5% a.a.) cobrada acima do CDI sobre a dívida bancária e FIDCs conforme a credibilidade do clube.",
    impact: "Atrasos salariais, ILC < 0,40 e balanços deficitários sobem o spread; renegociação no CA, superávit e boa governança reduzem o custo.",
  },
  ipca: {
    title: "IPCA (Inflação Oficial)",
    body: "Índice anual de inflação que corrige contratos plurianuais de patrocínio na virada do ano e indexa a Cesta Operacional.",
    impact: "Protege o valor real dos patrocínios da camisa/MorumBIS e reajusta o orçamento provisório caso o CD não vote a tempo (Art. 135).",
  },
  ilc: {
    title: "Índice de Liquidez Corrente (ILC)",
    body: "Mede a capacidade imediata de honrar compromissos: (Caixa + Recebíveis em até 12m) ÷ (Dívida Bancária Curto Prazo + Atrasos Salariais).",
    impact: "Abaixo de 0,40 dispara Crise de Liquidez (imprensa, spread maior e desgaste no elenco). Acima de 0,75 indica Caixa Saudável.",
  },
  crise_vs_saudavel: {
    title: "Crise (< 0,40) × Caixa Saudável (≥ 0,75)",
    body: "Em CRISE (ILC < 0,40), o clube sofre asfixia diária: pressão na imprensa, alta do spread bancário, risco de atrasar imagem e queda na Confiança Geral. Entre 0,40 e 0,74 é Liquidez Apertada. Acima de 0,75 é Caixa Saudável.",
    impact: "Manter ILC saudável protege o rendimento em campo, evita CNRD/Transfer Ban e eleva o Rating Comercial.",
  },
  ativo_cp: {
    title: "Ativo de Curto Prazo (Circulante)",
    body: "Soma do dinheiro disponível em Caixa + Contas a Receber com vencimento nos próximos 12 meses (parcelas de vendas de atletas e TV).",
    impact: "É o numerador do ILC e pode ser transformado em dinheiro imediato via antecipação no FIDC (pagando deságio).",
  },
  passivo_imediato: {
    title: "Passivo Imediato (Curto Prazo)",
    body: "Parcela da Dívida Bancária/FIDC com vencimento em até 12 meses somada aos direitos de imagem e salários em atraso.",
    impact: "É o denominador do ILC. Alongar prazos no CA ou quitar direitos de imagem alivia imediatamente a pressão de caixa.",
  },
  passivo_lp: {
    title: "Passivo de Longo Prazo (Não Circulante)",
    body: "Obrigações com vencimento superior a 12 meses: parcela alongada de bancos/FIDC, acordos trabalhistas de médio prazo e parcelamentos fiscais (PROFUT/PGFN em 120–240 meses).",
    impact: "Não sufoca o ILC de hoje, mas consome amortização mensal e exige manter a CND válida.",
  },
  dre: {
    title: "DRE — Regime de Competência",
    body: "Demonstração do Resultado do Exercício: registra receitas e despesas quando o fato ocorre (incluindo amortização e depreciação não-caixa), independente do dinheiro entrar ou sair no dia.",
    impact: "O SPFC pode fechar a DRE com superávit (ex.: venda parcelada de Cotia) e ainda assim ter caixa apertado no mês.",
  },
  fc: {
    title: "Fluxo de Caixa Livre (FC_t)",
    body: "Mede exatamente o dinheiro que entrou menos o dinheiro que saiu da conta corrente no período (incluindo parcelas de compras e amortização da dívida).",
    impact: "Se o caixa zerar, o déficit estoura nas 3 cestas (bancos caros, atraso salarial/CNRD e risco PROFUT).",
  },
  ebitda: {
    title: "EBITDA Operacional",
    body: "Resultado operacional antes de juros, amortização de atletas e depreciação do patrimônio imobilizado.",
    impact: "Mostra se a operação esportiva + comercial do clube se sustenta antes do peso dos juros da dívida.",
  },
  servico_divida: {
    title: "Serviço da Dívida (Juros + Amortização)",
    body: "Total desembolsado no caixa com a dívida: Juros (entram como despesa na DRE) + Amortização do Principal (reduz o saldo no Balanço, sem afetar a DRE).",
    impact: "Equilibrar o serviço anual da dívida sem sacrificar a competitividade é o maior desafio da presidência.",
  },
  divida_liquida: {
    title: "Dívida Líquida (Bruta − Caixa)",
    body: "Estoque total das 3 Cestas de Dívida descontando o dinheiro livre atualmente disponível em conta corrente.",
    impact: "É a principal métrica acompanhada pelo Conselho Fiscal e bancos para medir se o clube está realmente se desalavancando.",
  },
  fidc: {
    title: "Antecipação de Recebíveis (FIDC)",
    body: "Operação que traz parcelas futuras de vendas/TV para o caixa hoje, mediante deságio de 1,5% a 2,2% ao mês conforme o rating.",
    impact: "Resolve asfixia de caixa emergencial, mas gera despesa financeira na DRE e eleva levemente o spread se virar rotina.",
  },
  desagio: {
    title: "Deságio Financeiro (FIDC)",
    body: "Desconto cobrado pelo fundo de direitos creditórios para antecipar parcelas futuras (ex.: 1,75%/mês × prazo médio).",
    impact: "Reduz o valor líquido que cai na conta corrente e entra imediatamente como despesa financeira na DRE.",
  },
  cnd: {
    title: "Certidão Negativa de Débito (CND / PROFUT)",
    body: "Atesta regularidade tributária federal. Atrasar 3 parcelas fiscais cancela a CND e aplica multa de 8% sobre o passivo fiscal.",
    impact: "Sem CND, o clube perde R$ 1,4 mi/mês da Lei de Incentivo ao Esporte e sofre -2 OVR/POT na geração da Base de Cotia.",
  },
  profut: {
    title: "PROFUT / Parcelamento Fiscal",
    body: "Parcelamento tributário federal de longo prazo (120–240 meses) corrigido pela Selic, com juros mais baixos que bancos.",
    impact: "Atrasar 3 parcelas exclui o clube do programa, cancela a CND e bloqueia verbas incentivadas para a Base de Cotia.",
  },
  transfer_ban: {
    title: "CNRD & Transfer Ban FIFA",
    body: "Acúmulo de atrasos em direitos de imagem, luvas ou comissões gera ações na CNRD e bloqueio de registro de atletas na FIFA.",
    impact: "Impede novas contratações no Mercado & Scout e derruba a Confiança Geral até quitação da Cesta Operacional.",
  },
  cnrd: {
    title: "CNRD (Câmara Nacional de Resolução de Disputas)",
    body: "Tribunal da CBF que julga dívidas de clubes com atletas, técnicos, clubes e intermediários.",
    impact: "Acumular ações na CNRD gera condenações, perda de moral no elenco e Transfer Ban que trava o mercado.",
  },
  intangivel: {
    title: "Ativo Intangível (Direitos do Elenco)",
    body: "Custo de aquisição de jogadores (compra + luvas) amortizado linearmente ao longo do contrato (despesa não-caixa na DRE).",
    impact: "Atletas formados em Cotia têm custo R$ 0: sua venda gera lucro contábil próximo a 100% na DRE!",
  },
  baixa_intangivel: {
    title: "Baixa do Ativo Intangível",
    body: "Ao vender um jogador comprado, o saldo contábil ainda não amortizado (valor de livro) é baixado contra a receita da venda na DRE.",
    impact: "Quanto menor a baixa intangível (R$ 0 para Made in Cotia), maior o lucro contábil apurado na DRE.",
  },
  amortizacao: {
    title: "Amortização (Elenco ou Dívida)",
    body: "No elenco, dilui o custo de compra mês a mês na DRE (sem saída de caixa). Na dívida, paga o principal reduzindo o passivo no Balanço (sai do caixa).",
    impact: "Explica por que o resultado contábil (DRE) diverge do Fluxo de Caixa Livre mensal.",
  },
  retencao_fonte: {
    title: "Retenção na Fonte (Trava Bancária)",
    body: "Quando o clube fica sem caixa para honrar bancos/FIDCs, credores retêm automaticamente um percentual das receitas de TV e patrocínios.",
    impact: "Asfixia o caixa mensal até que a presidência aprove renegociação bancária no Conselho de Administração.",
  },
  confianca: {
    title: "Confiança Geral (Pilar C)",
    body: "Credibilidade da gestão atual (1–100) perante mercado financeiro, patrocinadores e torcida. Combina Governança, Saúde Financeira/ILC/Pagamentos em Dia, Esportivo e Estabilidade.",
    impact: "Tem peso de 60% no Rating Comercial (RC) e forte elasticidade (C^1,2) na quantidade de propostas que chegam ao clube.",
  },
  relevancia: {
    title: "Relevância Nacional (Pilar R)",
    body: "Expressividade estrutural da marca São Paulo FC (alcance de torcida, mídia e peso histórico). Varia lentamente no longo prazo conforme títulos e Libertadores.",
    impact: "Tem peso de 40% no Rating Comercial (RC): sem Confiança (C), o clube não consegue monetizar sua enorme relevância.",
  },
  rc: {
    title: "Rating Comercial (RC = C^0,60 × R^0,40)",
    body: "Índice multiplicativo Cobb-Douglas que cruza Confiança Geral (C) e Relevância Nacional (R).",
    impact: "Define tanto o valor ofertado nos contratos (V_base × (RC/100)^1,15) quanto o volume esperado de propostas no ciclo.",
  },
  cd: {
    title: "Conselho Deliberativo (CD — 260 assentos)",
    body: "Parlamento do São Paulo FC responsável por aprovar o Orçamento Anual, contas do exercício, reformas estatutárias e processos de destituição.",
    impact: "Apoio abaixo de 45% gera risco de travamento de pautas e abertura de processo de impeachment.",
  },
  age: {
    title: "Assembleia Geral Extraordinária (AGE)",
    body: "Votação direta dos sócios aptos para ratificar reformas do Estatuto Social já aprovadas no Conselho Deliberativo.",
    impact: "Etapa obrigatória para que mudanças estatutárias entrem efetivamente em vigor.",
  },
  k_scout: {
    title: "Capacidade de Scout (K)",
    body: "Índice efetivo do departamento de análise (0–100) combinando qualidade da equipe, sinergia interna e aderência ao Modelo de Jogo do clube.",
    impact: "Reduz a margem de erro nos relatórios de jogadores e amplia o alcance na descoberta de talentos raros.",
  },
  ovr: {
    title: "Overall (OVR)",
    body: "Avaliação técnica atual estimada do atleta (0–99).",
    impact: "No mercado, o valor exibido pode ter margem de erro conforme a Capacidade de Scout (K).",
  },
  pot: {
    title: "Potencial (POT)",
    body: "Teto estimado de evolução técnica do atleta ao longo da carreira.",
    impact: "Jovens de Cotia com alto potencial e prontidão elevada exigem minutos para evitar assédio externo.",
  },
  dm: {
    title: "Departamento Médico (DM — REFFIS Plus)",
    body: "Estrutura responsável pela prevenção de lesões musculares e recuperação física dos atletas.",
    impact: "O nível do CT e o Chefe do DM reduzem a taxa de lesões e o tempo fora de campo.",
  },
};

function tip(label, key, showIcon = false) {
  return `<span class="fm-tip" data-tip-key="${key}" tabindex="0">${label}${showIcon ? `<span class="fm-tip-q">?</span>` : ""}</span>`;
}

// Anotador seguro de Glossário Inline para Feed de Notícias, Toasts e Briefings
const INLINE_GLOSSARY_RULES = [
  ["Baixa Intangível", "baixa_intangivel"],
  ["Ativo Intangível", "intangivel"],
  ["Rating Comercial", "rc"],
  ["Retenção na Fonte", "retencao_fonte"],
  ["Liquidez Corrente", "ilc"],
  ["Fluxo de Caixa", "fc"],
  ["Serviço da Dívida", "servico_divida"],
  ["Dívida Líquida", "divida_liquida"],
  ["Transfer Ban", "transfer_ban"],
  ["Amortização", "amortizacao"],
  ["Intangível", "intangivel"],
  ["Deságio", "desagio"],
  ["EBITDA", "ebitda"],
  ["PROFUT", "profut"],
  ["Spread", "spread"],
  ["Selic", "macro"],
  ["FIDC", "fidc"],
  ["CNRD", "cnrd"],
  ["IPCA", "ipca"],
  ["ILC", "ilc"],
  ["DRE", "dre"],
  ["CND", "cnd"],
  ["CDI", "macro"],
];
const INLINE_GLOSSARY_RE = new RegExp(
  `(?<![A-Za-zÀ-ÿ0-9_])(${INLINE_GLOSSARY_RULES.map(r => r[0].replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("|")})(?![A-Za-zÀ-ÿ0-9_])`,
  "gi"
);
const INLINE_GLOSSARY_MAP = Object.fromEntries(INLINE_GLOSSARY_RULES.map(([t, k]) => [t.toLowerCase(), k]));

function annotateFinancialTerms(rawText) {
  const safe = esc(rawText);
  return safe.replace(INLINE_GLOSSARY_RE, match => {
    const key = INLINE_GLOSSARY_MAP[match.toLowerCase()];
    if (!key || !FIN_TOOLTIPS[key]) return match;
    return `<span class="fm-tip inline-gloss" data-tip-key="${key}">${match}</span>`;
  });
}

function initHoverTooltips() {
  if (document.getElementById("fm-tooltip-float")) return;
  const box = document.createElement("div");
  box.id = "fm-tooltip-float";
  box.className = "fm-tooltip-float";
  document.body.appendChild(box);

  let activeEl = null;
  const positionBox = (clientX, clientY) => {
    const pad = 14;
    const rect = box.getBoundingClientRect();
    let x = clientX + pad;
    let y = clientY + pad;
    if (x + rect.width > window.innerWidth - 10) x = Math.max(10, clientX - rect.width - pad);
    if (y + rect.height > window.innerHeight - 10) y = Math.max(10, clientY - rect.height - pad);
    box.style.left = `${x}px`;
    box.style.top = `${y}px`;
  };

  document.addEventListener("mouseover", e => {
    const el = e.target.closest("[data-tip-key], [data-tip-html]");
    if (!el) return;
    activeEl = el;
    const key = el.getAttribute("data-tip-key");
    if (key && FIN_TOOLTIPS[key]) {
      const t = FIN_TOOLTIPS[key];
      box.innerHTML = `<div class="tt-title">${esc(t.title)}</div><div>${esc(t.body)}</div>${t.impact ? `<div class="tt-impact"><b>Impacto:</b> ${esc(t.impact)}</div>` : ""}`;
    } else {
      const raw = el.getAttribute("data-tip-html");
      if (!raw) return;
      box.innerHTML = raw;
    }
    box.classList.add("show");
    positionBox(e.clientX, e.clientY);
  });

  document.addEventListener("mousemove", e => {
    if (activeEl && box.classList.contains("show")) positionBox(e.clientX, e.clientY);
  });

  document.addEventListener("mouseout", e => {
    if (!activeEl) return;
    const rel = e.relatedTarget;
    if (!rel || !activeEl.contains(rel)) {
      activeEl = null;
      box.classList.remove("show");
    }
  });
}

// ---------------- Utilitários & Hiperconectividade FM (v7) ----------------
function pitchLabel(name) {
  const parts = String(name || "").trim().split(/\s+/);
  if (parts.length <= 1) return parts[0] || "";
  if (parts[0] === "Jonathan" || parts[0] === "Damián" || parts[0] === "Aurélio") return parts[parts.length - 1];
  if (name.length <= 12) return name;
  return `${parts[0][0]}. ${parts[parts.length - 1]}`;
}
function fmtDateBR(iso) {
  if (!iso) return "";
  const [y, m, d] = iso.split("-");
  return `${d}/${m}/${y}`;
}
function fmtDateFM(iso) {
  if (!iso) return "";
  const [y, m, d] = iso.split("-");
  return `${d} ${MONTHS_PT[Number(m) - 1]} ${y}`;
}
function fmtM(v) { return `R$ ${Number(v).toFixed(1).replace(".", ",")} mi`; }
function fmtSalary(k) {
  const n = Number(k) || 0;
  if (n >= 1000) return `R$ ${(n / 1000).toFixed(2).replace(".", ",")} mi`;
  return `R$ ${Math.round(n)}k`;
}
function fmtSignedM(v) {
  const n = Number(v || 0);
  return `${n >= 0 ? "+" : "-"}R$ ${Math.abs(n).toFixed(1).replace(".", ",")} mi`;
}
function abbr(name) {
  return name.replace(/\(.*?\)/g, "").trim().split(/\s+/).map(w => w[0]).join("").slice(0, 3).toUpperCase();
}
function esc(s) {
  return String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
function escAttr(s) {
  return String(s ?? "").replace(/\\/g, "\\\\").replace(/'/g, "\\'");
}

// Links clicáveis FM para qualquer clube, competição e partida (integrados à Central de Mídia v8.1)
function clubLink(name, extraCls = "") {
  if (!name) return "";
  const disp = typeof getClubDisplayName === "function" ? getClubDisplayName(name) : name;
  return `<span class="fm-link ${extraCls}" onclick="event.stopPropagation();openClubModal('${escAttr(name)}')" title="Abrir ficha detalhada de ${esc(disp)}">${esc(disp)}</span>`;
}
let BR_DIV = "serie_a";
let CONT_TOURNAMENT = "auto";
let CONT_GROUP_FILTER = "all";
let SD_GROUP_FILTER = "all";
const MARKED_READ_IDS = new Set();

function setContGroupFilter(v) { CONT_GROUP_FILTER = v || "all"; renderAll(); }
function setSdGroupFilter(v) { SD_GROUP_FILTER = v || "all"; renderAll(); }

function _syncInboxBadgeDOM() {
  const badge = document.getElementById("sb-inbox-badge");
  if (!badge || !DATA) return;
  const muted = new Set((DATA.state?.ui_prefs?.inbox_muted) || []);
  const cnt = (DATA.state?.messages || []).filter(m => !m.read && !muted.has(m.sender_type)).length;
  DATA.computed.unread_visible_messages = cnt;
  if (cnt > 0) {
    badge.textContent = String(cnt);
    badge.style.display = "inline-flex";
  } else {
    badge.textContent = "0";
    badge.style.display = "none";
  }
}

function _markMsgReadImmediate(idNum) {
  if (!DATA || !idNum) return;
  const msg = (DATA.state?.messages || []).find(m => Number(m.id) === Number(idNum));
  if (!msg || msg.read) return;
  msg.read = true;
  _syncInboxBadgeDOM();
  if (MARKED_READ_IDS.has(Number(idNum))) return;
  MARKED_READ_IDS.add(Number(idNum));
  api("/api/action", { kind: "mark_message_read", msg_id: Number(idNum) }).then(res => {
    if (res && res.data) {
      DATA = res.data;
      _syncInboxBadgeDOM();
    }
  }).catch(() => {});
}
let LAST_PRESS_SHOWN_ID = null;
let PRESS_ANSWERS = [];

function compSubFromName(compKeyOrName) {
  const s = String(compKeyOrName || "").toLowerCase();
  if (s.includes("paulist")) return "paulistao";
  if (s.includes("copa") || s === "cdb") return "copa_brasil";
  if (s.includes("libert")) { CONT_TOURNAMENT = "libertadores"; return "continental"; }
  if (s.includes("sul-amer") || s.includes("sul_amer") || s.includes("sulam")) { CONT_TOURNAMENT = "sul_americana"; return "continental"; }
  if (s.includes("série b") || s.includes("serie_b")) { BR_DIV = "serie_b"; return "brasileirao"; }
  if (s.includes("série c") || s.includes("serie_c")) { BR_DIV = "serie_c"; return "brasileirao"; }
  if (s.includes("série d") || s.includes("serie_d")) { BR_DIV = "serie_d"; return "brasileirao"; }
  if (s.includes("continent")) { CONT_TOURNAMENT = "auto"; return "continental"; }
  BR_DIV = "serie_a";
  return "brasileirao";
}
function compLink(compKeyOrName, label = null) {
  const sub = compSubFromName(compKeyOrName);
  const txt = label || compKeyOrName;
  const logoHtml = typeof renderCompLogo === "function" ? renderCompLogo(txt, 16) : "";
  return `<span class="fm-comp-link" onclick="event.stopPropagation();goScreen('competicoes','${sub}')" title="Abrir tabela/chaveamento de ${esc(txt)}">${logoHtml}${esc(txt)}</span>`;
}
function matchLink(matchId, scoreText) {
  if (!matchId) return `<b class="num">${esc(scoreText)}</b>`;
  return `<span class="fm-score-link num" onclick="event.stopPropagation();openMatchReportModal(${Number(matchId)})" title="Abrir relatório completo da partida">${esc(scoreText)}</span>`;
}

function showToast(msgs, isErr = false) {
  const area = document.getElementById("toast-area");
  if (!area || !msgs || !msgs.length) return;
  if (TOAST_HIDE_TIMER) { clearTimeout(TOAST_HIDE_TIMER); TOAST_HIDE_TIMER = null; }
  area.innerHTML = `<div class="fm-toast ${isErr ? "err" : ""}">
    <div>${msgs.map(m => `<div>• ${annotateFinancialTerms(m)}</div>`).join("")}</div>
    <button onclick="document.getElementById('toast-area').innerHTML=''">✕</button>
  </div>`;
  TOAST_HIDE_TIMER = setTimeout(() => {
    if (area) area.innerHTML = "";
    TOAST_HIDE_TIMER = null;
  }, isErr ? 6000 : 3800);
}

async function api(url, payload = null) {
  const opts = payload !== null
    ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(payload) }
    : {};
  const r = await fetch(url, opts);
  return await r.json();
}

// ---------------- Navegação & Deep-Linking ----------------
function goScreen(scr, sub = null, pushHist = true) {
  if (!SCREEN_META[scr]) return;
  SCREEN = scr;
  if (sub) SUBTAB[scr] = sub;
  if (!SUBTAB[scr]) SUBTAB[scr] = SCREEN_META[scr].tabs[0][0];
  if (pushHist && NAV_HIST[NAV_IDX] !== scr) {
    NAV_HIST = NAV_HIST.slice(0, NAV_IDX + 1);
    NAV_HIST.push(scr);
    NAV_IDX = NAV_HIST.length - 1;
  }
  renderAll();
}

function deepLink(scr, sub = null, targetId = null, opts = {}) {
  if (opts && opts.openCabinetModal) {
    openCabinetModal();
    return;
  }
  if (opts && opts.councilorId) {
    SELECTED_COUNCILOR_ID = Number(opts.councilorId);
  }
  HIGHLIGHT_TARGET = targetId;
  goScreen(scr, sub);
  if (targetId) {
    requestAnimationFrame(() => {
      const el = document.querySelector(`[data-dl="${targetId}"]`);
      if (el) {
        el.scrollIntoView({ behavior: "smooth", block: "center" });
        el.classList.remove("dl-highlight");
        void el.offsetWidth;
        el.classList.add("dl-highlight");
        setTimeout(() => el.classList.remove("dl-highlight"), 2500);
      }
      HIGHLIGHT_TARGET = null;
    });
  }
}

function openCalendarScreen() {
  if (DATA) CAL_MONTH = Number(DATA.state.date.split("-")[1]);
  goScreen("calendario", "mensal");
}
function navBack() { if (NAV_IDX > 0) { NAV_IDX--; goScreen(NAV_HIST[NAV_IDX], null, false); } }
function navForward() { if (NAV_IDX < NAV_HIST.length - 1) { NAV_IDX++; goScreen(NAV_HIST[NAV_IDX], null, false); } }
function setSubTab(tabId) { SUBTAB[SCREEN] = tabId; renderAll(); }

document.querySelectorAll("#sb-nav .sb-item").forEach(btn => {
  btn.addEventListener("click", () => goScreen(btn.dataset.screen));
});

// ==========================================================================
// MODAL DOSSIÊ PRESIDENCIAL — EVENTOS DE GABINETE (v7 — REQUISITO 12)
// ==========================================================================
function tradeOffChipInfo(txt) {
  const s = String(txt || "").trim();
  const low = s.toLowerCase();
  if (s.includes("⚠") || low.includes("risco") || low.includes("abre mão") || low.includes("r$ 0") || low.includes("possível")) {
    return { cls: "warn", icon: "•" };
  }
  const isCostWord = low.includes("custo") || low.includes("folha") || low.includes("dívida") || low.includes("divida") || low.includes("deságio") || low.includes("atraso") || low.includes("mi/m");
  if (s.startsWith("+") && isCostWord) return { cls: "neg", icon: "▼" };
  if (s.startsWith("-") && isCostWord) return { cls: "pos", icon: "▲" };
  if (s.startsWith("+")) return { cls: "pos", icon: "▲" };
  if (s.startsWith("-")) return { cls: "neg", icon: "▼" };
  return { cls: "", icon: "•" };
}

function selectCabinetOption(optionId) {
  CABINET_SELECTED_OPT_ID = optionId;
  renderCabinetModalContent();
}

function renderCabinetModalContent() {
  const ev = DATA?.state?.cabinet?.active;
  const body = document.getElementById("cabinet-modal-body");
  if (!ev || !body) return;
  const dl = ev.days_left ?? ev.urgencyDays ?? 5;
  const catLabel = CAB_CAT_LABELS[ev.category] || ev.category;
  const colCls = ev.options.length === 2 ? "cols-2" : "cols-3";
  const selectedOpt = ev.options.find(o => o.id === CABINET_SELECTED_OPT_ID) || null;

  body.innerHTML = `
    <div class="cab-topbar">
      <div class="cab-topbar-left">
        <span class="cab-cat-pill ${esc(ev.category)}">${esc(catLabel)}</span>
        <span class="cab-sep-dot">•</span>
        <span class="cab-sender" title="${esc(ev.senderRole)}"><b style="color:#efe8ee">${esc(ev.senderRole)}</b></span>
      </div>
      <div class="cab-topbar-right">
        <span class="cab-deadline">Prazo: ${dl} ${dl === 1 ? "dia" : "dias"}</span>
        <button class="icon-close" title="Minimizar para consultar o clube" onclick="closeCabinetModal()">✕</button>
      </div>
    </div>

    <div class="cab-scroll-body dark-scroll">
      <div class="cab-exec-header ${esc(ev.category)}">
        <h3 class="cab-exec-title">${esc(ev.title)}</h3>
        <p class="cab-exec-briefing">${annotateFinancialTerms(ev.briefing)}</p>
      </div>

      <div class="cab-options-grid ${colCls}">
        ${ev.options.map(opt => {
          const isSel = opt.id === CABINET_SELECTED_OPT_ID;
          const dc = opt.delayedConsequence;
          const futureTip = dc
            ? esc(`<div class="tt-title">Possível Repercussão Futura</div><div>Esta escolha pode gerar desdobramento em ~${dc.delayMonths} mês(es) (${Math.round((dc.probability || 0.5) * 100)}% de chance): <b>${esc(dc.headline)}</b>.</div>`)
            : "";
          return `
            <div class="cab-option-card ${isSel ? "selected" : ""}" role="button" tabindex="0" onclick="selectCabinetOption('${escAttr(opt.id)}')">
              <div>
                <div class="cab-blk-head">
                  <div class="cab-opt-title-row">
                    <span class="cab-opt-title">${esc(opt.label)}</span>
                    <span class="cab-radio"></span>
                  </div>
                  <div class="cab-opt-summary">${esc(opt.summary)}</div>
                </div>
                <div class="cab-blk-advisor">
                  <span class="cab-advisor-tag">Parecer da Assessoria</span>
                  ${esc(opt.advisorNote)}
                </div>
              </div>

              <div class="cab-blk-tradeoffs">
                <div class="cab-to-grid">
                  ${(opt.visibleTradeoffs || []).map(tr => {
                    const info = tradeOffChipInfo(tr);
                    return `<span class="cab-chip ${info.cls}"><span>${info.icon}</span><span>${esc(tr)}</span></span>`;
                  }).join("")}
                </div>
              </div>

              <div class="cab-blk-foot">
                ${dc ? `<span class="cab-future-pill" data-tip-html="${futureTip}">⏱ Efeito futuro</span>` : `<span></span>`}
                <span class="cab-select-lbl">${isSel ? "✓ Selecionada" : "Selecionar"}</span>
              </div>
            </div>
          `;
        }).join("")}
      </div>
    </div>

    <div class="cab-footer-bar">
      <div class="flex-row">
        <button class="fm-btn sm" onclick="closeCabinetModal()">Inspecionar Clube</button>
        ${dl > 1 && !ev.deferred ? `<button class="fm-btn sm" onclick="deferCabinetEvent()">Adiar (${dl}d)</button>` : ""}
        <span class="cab-footer-hint">${selectedOpt ? `Selecionada: <b style="color:#fff">${esc(selectedOpt.label)}</b>` : "Clique em um dos cartões acima para selecionar sua decisão."}</span>
      </div>
      <button class="fm-btn primary" ${selectedOpt ? "" : "disabled"} onclick="confirmSelectedCabinetOption()">
        ${selectedOpt ? "Confirmar Decisão →" : "Selecione uma Opção"}
      </button>
    </div>
  `;
}

function openCabinetModal() {
  const ev = DATA?.state?.cabinet?.active;
  const modal = document.getElementById("modal-cabinet");
  if (!ev || !modal) return;
  if (!ev.options.some(o => o.id === CABINET_SELECTED_OPT_ID)) {
    CABINET_SELECTED_OPT_ID = null;
  }
  renderCabinetModalContent();
  modal.classList.add("show");
  LAST_CABINET_SHOWN_ID = `${ev.id}_${ev.created_date || ""}`;
}

function closeCabinetModal() {
  const modal = document.getElementById("modal-cabinet");
  if (modal) modal.classList.remove("show");
}

async function confirmSelectedCabinetOption() {
  if (!CABINET_SELECTED_OPT_ID) return;
  const optId = CABINET_SELECTED_OPT_ID;
  CABINET_SELECTED_OPT_ID = null;
  closeCabinetModal();
  await sendAction("resolve_cabinet_event", { option_id: optId });
}

async function deferCabinetEvent() {
  closeCabinetModal();
  await sendAction("defer_cabinet_event", {});
}

// ==========================================================================
// MODAIS INTERATIVOS v7: CLUBE, PARTIDA, ATLETA, VOTAÇÃO CD (260) E TÉCNICO
// ==========================================================================
function closeModal(id) {
  const el = document.getElementById(id);
  if (el) el.classList.remove("show");
  if (id === "modal-player") ACTIVE_PLAYER_MODAL_ID = null;
  if (id === "modal-vote") stopVoteAnimation();
}

function buildLocalClubProfile(clubName) {
  if (!DATA || !DATA.state) return null;
  const s = DATA.state, c = DATA.computed, fb = s.football;
  const standings = [];
  let division = "Internacional / Regional";
  const checkTable = (arr, compKey, label) => {
    if (!arr || !arr.length) return;
    const idx = arr.findIndex(r => r.team === clubName);
    if (idx >= 0) {
      if (compKey !== "paulistao") division = label;
      standings.push({ comp: compKey, label, pos: idx + 1, total: arr.length, ...arr[idx] });
    }
  };
  checkTable(c.brasileirao_table, "brasileirao", "Brasileirão Série A");
  checkTable(c.serie_b_table, "serie_b", "Brasileirão Série B");
  checkTable(c.serie_c_table, "serie_c", "Brasileirão Série C");
  Object.entries(c.serie_d_groups || {}).forEach(([gname, gtbl]) => checkTable(gtbl, "serie_d", `Série D — ${gname}`));
  checkTable(c.paulistao_table, "paulistao", "Paulistão");

  if (clubName === "São Paulo") {
    const topSq = fb.squad.slice().sort((a, b) => b.ovr - a.ovr);
    const top11 = topSq.slice(0, 11);
    const avg = (arr, k) => arr.reduce((a, b) => a + Number(b[k] || 0), 0) / Math.max(1, arr.length);
    return {
      name: "São Paulo",
      is_spfc: true,
      division,
      overall: Number(avg(top11, "ovr").toFixed(1)),
      coach_name: fb.coach.name,
      coach_tatica: fb.coach.tatica,
      style_label: DATA.catalog.styles[fb.coach.preferred_style]?.label || fb.coach.preferred_style,
      financial_health: Math.min(98, Math.max(20, Math.round((c.ilc?.ilc || 0.5) * 90))),
      salary_delay_months: s.finance.salary_delay_months || 0,
      fitness: Number(avg(top11, "fitness").toFixed(1)),
      morale: Number(avg(top11, "morale").toFixed(1)),
      standings,
      recent_results: (fb.history || []).slice(0, 6).map(h => ({ date: h.date, opp: h.opp, score: h.score, res: h.res, match_id: h.match_id })),
      key_players: topSq.slice(0, 5).map(p => ({ name: p.name, pos: p.pos, ovr: p.ovr, age: p.age })),
    };
  }
  const club = (fb.clubs || {})[clubName];
  if (!club) return null;
  return {
    name: club.name || clubName,
    is_spfc: false,
    division,
    overall: Number(Number(club.overall || 66).toFixed(1)),
    coach_name: club.coach_name || "Comissão Técnica",
    coach_tatica: club.coach_tatica || 65,
    style_label: DATA.catalog.styles[club.style]?.label || club.style || "Equilibrado",
    financial_health: club.financial_health ?? 65,
    salary_delay_months: club.salary_delay_months || 0,
    fitness: Number(Number(club.fitness || 84).toFixed(1)),
    morale: Number(Number(club.morale || 66).toFixed(1)),
    standings,
    recent_results: (club.recent_results || []).slice(0, 6),
    key_players: club.key_players || [],
  };
}

async function openClubModal(clubName) {
  const modal = document.getElementById("modal-club");
  const body = document.getElementById("club-modal-body");
  if (!modal || !body) return;
  let cl = buildLocalClubProfile(clubName);
  if (!cl) {
    body.innerHTML = `<div class="modal-hdr"><h3>Carregando ficha de ${esc(clubName)}...</h3><button class="icon-close" onclick="closeModal('modal-club')">✕</button></div>`;
    modal.classList.add("show");
    try {
      const res = await api(`/api/club/${encodeURIComponent(clubName)}`);
      if (res.ok && res.club) cl = res.club;
    } catch (e) {}
  }
  if (!cl) {
    body.innerHTML = `<div class="modal-hdr"><h3>Clube não encontrado</h3><button class="icon-close" onclick="closeModal('modal-club')">✕</button></div>`;
    modal.classList.add("show");
    return;
  }
  const finTone = cl.salary_delay_months > 0 ? "bad" : cl.financial_health >= 68 ? "good" : "warn";
  body.innerHTML = `
    <div class="modal-hdr">
      <div class="flex-row">
        <div class="opp-crest" style="width:42px;height:42px;font-size:13px">${abbr(cl.name)}</div>
        <div>
          <h3 style="margin:0">${esc(cl.name)} ${cl.is_spfc ? `<span class="tag-pill good">Seu Clube</span>` : ""}</h3>
          <div class="muted">${esc(cl.division)} • Téc.: <b>${esc(cl.coach_name)}</b> (${esc(cl.style_label)})</div>
        </div>
      </div>
      <button class="icon-close" onclick="closeModal('modal-club')">✕</button>
    </div>
    <div class="dm-kpi-row" style="margin-bottom:12px">
      <div class="dm-kpi-box"><span>Overall Elenco</span><b>${Number(cl.overall).toFixed(1)}</b></div>
      <div class="dm-kpi-box"><span>Treinador (Tát.)</span><b>${cl.coach_tatica}</b></div>
      <div class="dm-kpi-box"><span>Físico / Moral</span><b>${Math.round(cl.fitness)}% / ${Math.round(cl.morale)}%</b></div>
      <div class="dm-kpi-box"><span>Saúde Fiscal</span><b style="color:${finTone === "good" ? "var(--green)" : finTone === "bad" ? "#ff8a90" : "var(--amber)"}">${cl.financial_health}/100${cl.salary_delay_months > 0 ? ` (${cl.salary_delay_months}m atr.)` : ""}</b></div>
    </div>
    <div class="fm-grid-2">
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Campanhas Atuais</span></div>
        <div class="fm-panel-body tight">
          ${cl.standings.length ? `<table class="fm-table">
            <thead><tr><th>Competição</th><th>Pos</th><th>J</th><th>V-E-D</th><th>SG</th><th>Pts</th></tr></thead>
            <tbody>${cl.standings.map(st => `
              <tr>
                <td><span class="fm-comp-link" onclick="closeModal('modal-club');goScreen('competicoes','${compSubFromName(st.comp)}')">${esc(st.label)}</span></td>
                <td class="num"><b>${st.pos}º</b>/${st.total}</td>
                <td class="num">${st.j}</td>
                <td class="num">${st.v}-${st.e}-${st.d}</td>
                <td class="num">${st.gp - st.gc}</td>
                <td class="num"><b>${st.pts}</b></td>
              </tr>
            `).join("")}</tbody>
          </table>` : `<div style="padding:10px" class="muted">Sem tabela de pontos corridos ativa nesta temporada.</div>`}
        </div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Destaques do Elenco &amp; Últimos Jogos</span></div>
        <div class="fm-panel-body">
          <div class="muted" style="margin-bottom:5px">Principais Jogadores</div>
          ${(cl.key_players || []).map(p => `<div class="factor-row"><span><span class="tag-pill">${p.pos}</span> <b>${esc(p.name)}</b> (${p.age}a)</span><b class="num">OVR ${p.ovr}</b></div>`).join("")}
          <div class="muted mt10" style="margin-bottom:5px">Últimos Resultados</div>
          ${(cl.recent_results || []).length ? cl.recent_results.map(r => `
            <div class="factor-row">
              <span><i class="fx-dot ${r.res}"></i> ${r.date ? fmtDateBR(r.date) : ""} vs ${clubLink(r.opp)}</span>
              <span>${r.match_id ? matchLink(r.match_id, r.score) : `<b class="num">${esc(r.score)}</b>`}</span>
            </div>
          `).join("") : `<div class="muted">Nenhuma partida registrada ainda.</div>`}
        </div>
      </div>
    </div>
  `;
  modal.classList.add("show");
}

function renderMatchReportHtml(rep, inModal = true) {
  const ht = rep.home_team || (rep.home ? "São Paulo" : rep.opp);
  const at = rep.away_team || (rep.home ? rep.opp : "São Paulo");
  const hg = rep.home_goals != null ? rep.home_goals : (rep.home ? rep.sp_goals : rep.opp_goals);
  const ag = rep.away_goals != null ? rep.away_goals : (rep.home ? rep.opp_goals : rep.sp_goals);
  const pha = rep.penalties_ha || rep.penalties;
  const st = rep.stats || null;
  const ref = rep.referee || null;
  const ratings = rep.player_ratings || [];

  const statRow = (label, lv, rv, isPct = false, isFloat = false) => {
    const ln = Number(lv || 0), rn = Number(rv || 0), tot = Math.max(0.01, ln + rn);
    const lp = Math.round((ln / tot) * 100), rp = 100 - lp;
    const fmt = v => isFloat ? Number(v).toFixed(2).replace(".", ",") : `${v}${isPct ? "%" : ""}`;
    return `<div class="mr-stat-row">
      <b class="num" style="text-align:right">${fmt(ln)}</b>
      <div class="mr-bar-track left"><div class="mr-bar-fill home" style="width:${lp}%"></div></div>
      <span class="muted" style="text-align:center">${label}</span>
      <div class="mr-bar-track"><div class="mr-bar-fill away" style="width:${rp}%"></div></div>
      <b class="num">${fmt(rn)}</b>
    </div>`;
  };

  const rPill = r => r >= 7.8 ? "elite" : r >= 7.0 ? "good" : r >= 6.2 ? "avg" : "low";
  const refTone = !ref ? "" : ref.rating <= 5.0 ? "bad" : ref.rating < 6.5 ? "warn" : "good";

  return `
    ${inModal ? `<div class="modal-hdr">
      <div>
        <div class="muted">${compLink(rep.comp_name)} • ${fmtDateBR(rep.date)} ${rep.home && rep.attendance ? `• MorumBIS (${rep.attendance.toLocaleString("pt-BR")} pag.)` : ""}${rep.crowd_pulse_final ? ` • Pulso: ${esc(rep.crowd_pulse_final)}` : ""}</div>
        <h3 style="margin:3px 0 0;font-size:21px">${clubLink(ht, rep.home ? "spfc-inline" : "")} <span style="padding:0 8px">${hg} × ${ag}</span> ${clubLink(at, !rep.home ? "spfc-inline" : "")} ${pha ? `<span class="tag-pill warn">(${pha[0]}-${pha[1]} pên.)</span>` : ""}</h3>
      </div>
      <div class="flex-row" style="gap:6px">
        ${Array.isArray(rep.momentum) && typeof openMatchdayLive === "function" ? `<button class="fm-btn sm primary" onclick="closeModal('modal-match');openMatchdayLive(DATA.state.football.match_reports.find(m=>Number(m.match_id)===${Number(rep.match_id || 0)})||DATA.state.football.last_match)">Rever Visão de Camarote</button>` : ""}
        <button class="icon-close" onclick="closeModal('modal-match')">✕</button>
      </div>
    </div>` : `
      <div class="between" style="flex-wrap:wrap;gap:8px;margin-bottom:6px">
        <div style="font-size:22px;font-weight:800">${clubLink(ht, rep.home ? "spfc-inline" : "")} ${hg} × ${ag} ${clubLink(at, !rep.home ? "spfc-inline" : "")} ${pha ? `(${pha[0]}-${pha[1]} pên.)` : ""}</div>
        ${Array.isArray(rep.momentum) && typeof openMatchdayLive === "function" ? `<button class="fm-btn sm primary" onclick="openMatchdayLive(DATA.state.football.last_match)">Rever Visão de Camarote</button>` : ""}
      </div>
      <div class="muted" style="margin-bottom:8px">${compLink(rep.comp_name)} • ${fmtDateBR(rep.date)} • Esquema: <b>${rep.formation} • ${esc(rep.style)} • ${esc(rep.mentality)}</b>${rep.crowd_pulse_final ? ` • Pulso: <b>${esc(rep.crowd_pulse_final)}</b>` : ""}</div>
    `}

    ${Array.isArray(rep.momentum) && typeof renderMomentumSvgHtml === "function" ? `<div class="fm-panel" style="margin-bottom:10px">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Momentum Territorial (0'–90')</span><span class="muted" style="font-size:11px">Clique no ⚽ p/ Replay 2D</span></div>
      <div class="fm-panel-body" style="padding:8px 12px">${renderMomentumSvgHtml(rep, 90, `mr_${rep.match_id || 0}`)}</div>
    </div>` : ""}

    ${ref ? `<div class="budget-row" style="margin-bottom:10px;border-left:3px solid ${ref.error_against_spfc ? "#ef4444" : "#3b82f6"}">
      <div class="between" style="flex-wrap:wrap;gap:8px">
        <div>
          <b>Arbitragem:</b> ${esc(ref.name)} (${esc(ref.federation || ref.cadre)}/${esc(ref.uf)} • ${esc(ref.profile)})
          <span class="tag-pill ${refTone}" style="margin-left:6px">Nota ${Number(ref.rating).toFixed(1)}/10</span>
          ${ref.capital_error ? `<div style="color:${ref.error_against_spfc ? "#fca5a5" : "#fcd34d"};margin-top:4px;font-size:12px"><b>Lance Capital:</b> ${esc(ref.capital_error)}</div>` : ""}
          ${ref.cbf_outcome ? `<div class="muted" style="margin-top:3px"><b>Comissão CBF:</b> ${esc(ref.cbf_outcome)}</div>` : ""}
        </div>
        ${!ref.complained ? `<div class="flex-row">
          <button class="fm-btn sm ${ref.error_against_spfc ? "primary" : ""}" onclick="complainRefereeFromModal('${escAttr(ref.id)}',false,${rep.match_id || 0})">Ofício à CBF</button>
          <button class="fm-btn sm" onclick="complainRefereeFromModal('${escAttr(ref.id)}',true,${rep.match_id || 0})">Pedir Veto/Geladeira</button>
        </div>` : `<span class="tag-pill blue">Ofício Protocolado</span>`}
      </div>
    </div>` : ""}

    <div class="fm-grid-2">
      <div style="display:flex;flex-direction:column;gap:10px">
        ${st ? `<div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Estatísticas da Partida</span><span class="muted">${esc(ht)} × ${esc(at)}</span></div>
          <div class="fm-panel-body">
            ${statRow("Posse de Bola", st.posse_home ?? st.home?.possession, st.posse_away ?? st.away?.possession, true)}
            ${statRow("xG (Gols Esp.)", st.xg_home ?? st.home?.xg, st.xg_away ?? st.away?.xg, false, true)}
            ${statRow("Finalizações", st.shots_home ?? st.home?.shots, st.shots_away ?? st.away?.shots)}
            ${statRow("No Alvo", st.sot_home ?? st.home?.shots_on_target, st.sot_away ?? st.away?.shots_on_target)}
            ${statRow("Escanteios", st.corners_home ?? st.home?.corners, st.corners_away ?? st.away?.corners)}
            ${statRow("Desarmes", st.tackles_home ?? st.home?.tackles, st.tackles_away ?? st.away?.tackles)}
            ${statRow("Cartões Amar.", st.yellow_home ?? st.home?.yellows, st.yellow_away ?? st.away?.yellows)}
            ${statRow("Cartões Verm.", st.red_home ?? st.home?.reds, st.red_away ?? st.away?.reds)}
          </div>
        </div>` : ""}

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Linha do Tempo de Eventos</span></div>
          <div class="fm-panel-body tight thin-scroll" style="max-height:320px;overflow-y:auto">
            ${(rep.events || []).length ? rep.events.map(e => `
              <div class="mr-timeline-item ${e.type === "erro_arbitragem" ? "ref-err" : ""}" style="display:flex;align-items:center;gap:8px">
                <b class="num" style="min-width:34px;color:#fcd34d">${e.stoppage > 0 ? `${e.min}'+${e.stoppage}` : `${e.min}'`}</b>
                <span style="flex:1">${esc(e.text)}</span>
                ${e.type === "gol" && e.replay_id ? `<button class="fm-btn sm primary replay-inline-btn" onclick="openGoalReplayById('${escAttr(e.replay_id)}', ${rep.match_id || 0})">▶ Replay 2D</button>` : ""}
              </div>
            `).join("") : `<div style="padding:10px" class="muted">Jogo truncado sem grandes lances capitais.</div>`}
          </div>
        </div>
      </div>

      <div style="display:flex;flex-direction:column;gap:10px">
        ${ratings.length ? `<div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Notas Individuais — São Paulo (${rep.formation})</span></div>
          <div class="fm-panel-body tight">
            <table class="fm-table">
              <thead><tr><th>Pos</th><th>Jogador</th><th>Eventos</th><th>Nota</th></tr></thead>
              <tbody>
                ${ratings.map(r => {
                  const evs = [];
                  if (r.goals) evs.push(`⚽×${r.goals}`);
                  if (r.assists) evs.push(`🅰×${r.assists}`);
                  if (r.card === "A") evs.push("🟨");
                  if (r.card === "V") evs.push("🟥");
                  return `<tr>
                    <td><span class="tag-pill">${r.pos}</span></td>
                    <td><b>${esc(r.name)}</b> ${r.mvp ? `<span class="tag-pill good" style="margin-left:4px">★ MVP</span>` : ""}</td>
                    <td class="muted" style="font-size:11px">${evs.join(" ") || "—"}</td>
                    <td class="num"><span class="mr-rating-pill ${rPill(r.rating)}">${Number(r.rating).toFixed(1)}</span></td>
                  </tr>`;
                }).join("")}
              </tbody>
            </table>
          </div>
        </div>` : ""}

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Fatores Probabilísticos (Dixon-Coles)</span></div>
          <div class="fm-panel-body">
            ${rep.coach_note ? `<div class="muted" style="margin-bottom:8px">${esc(rep.coach_note)}</div>` : ""}
            ${(rep.factors || []).map(f => `<div class="factor-row"><div><b>${esc(f.label)}</b><div class="muted">${esc(f.detail)}</div></div><span class="num ${f.value > 0 ? "f-pos" : f.value < 0 ? "f-neg" : "f-neu"}">${f.value >= 0 ? "+" : ""}${f.value.toFixed(2)}</span></div>`).join("")}
          </div>
        </div>
      </div>
    </div>
  `;
}

async function openMatchReportModal(matchId) {
  const modal = document.getElementById("modal-match");
  const body = document.getElementById("match-modal-body");
  if (!modal || !body) return;
  let rep = (DATA?.state?.football?.match_reports || []).find(m => Number(m.match_id) === Number(matchId));
  if (!rep && DATA?.state?.football?.last_match && Number(DATA.state.football.last_match.match_id) === Number(matchId)) {
    rep = DATA.state.football.last_match;
  }
  if (!rep) {
    try {
      const res = await api(`/api/match/${Number(matchId)}`);
      if (res.ok) rep = res.report;
    } catch (e) {}
  }
  if (!rep) {
    showToast(["Relatório completo não disponível para esta partida."], true);
    return;
  }
  body.innerHTML = renderMatchReportHtml(rep, true);
  modal.classList.add("show");
}

async function complainRefereeFromModal(matchRefId, requestVeto, matchId) {
  await sendAction("complain_referee", { match_ref_id: matchRefId, request_veto: requestVeto });
  if (matchId && document.getElementById("modal-match")?.classList.contains("show")) {
    openMatchReportModal(matchId);
  }
}

function stopVoteAnimation() {
  if (VOTE_ANIM_TIMER) {
    clearInterval(VOTE_ANIM_TIMER);
    VOTE_ANIM_TIMER = null;
  }
}

function skipVoteAnimation() {
  if (typeof window.__SPFC_FINISH_VOTE__ === "function") {
    window.__SPFC_FINISH_VOTE__();
  }
}

function openVoteModal(voteRes, animate = true) {
  if (!voteRes) return;
  stopVoteAnimation();
  const modal = document.getElementById("modal-vote");
  const body = document.getElementById("vote-modal-body");
  if (!modal || !body) return;

  const isCd = voteRes.orgao === "Conselho Deliberativo" && voteRes.seat_votes;
  const totalSeats = voteRes.total_seats || (DATA?.computed?.cd_total_seats || 260);
  const yes = Number(voteRes.yes || 0);
  const no = Number(voteRes.no || 0);
  const abs = Number(voteRes.abstain ?? voteRes.absent ?? 0);
  const needed = Number(voteRes.needed || Math.floor(totalSeats / 2) + 1);
  const sumAll = Math.max(1, yes + no + abs);
  const qPct = Math.min(99, Math.round((needed / sumAll) * 100));
  const shouldAnimate = Boolean(animate && isCd);

  const councilors = DATA?.state?.politics?.councilors || [];
  const factions = DATA?.state?.politics?.factions || [];

  body.innerHTML = `
    <div class="modal-hdr">
      <div>
        <div class="flex-row" style="gap:8px;flex-wrap:wrap">
          <span id="vote-stamp-el" class="vote-stamp ${shouldAnimate ? "counting" : (voteRes.approved ? "approved" : "rejected")}">${shouldAnimate ? "APURANDO VOTOS NO PLENÁRIO..." : (voteRes.approved ? "APROVADO EM PLENÁRIO" : "REJEITADO EM PLENÁRIO")}</span>
          <span class="muted">${esc(voteRes.orgao)} • ${fmtDateBR(voteRes.date)}</span>
        </div>
        <h3 style="margin:5px 0 0">${esc(voteRes.title)}</h3>
      </div>
      <div class="flex-row" style="gap:8px">
        ${shouldAnimate ? `<button id="btn-skip-vote" class="fm-btn sm" onclick="skipVoteAnimation()">Pular Apuração ⏭</button>` : ""}
        <button class="icon-close" onclick="stopVoteAnimation();closeModal('modal-vote')">✕</button>
      </div>
    </div>

    <div class="vote-tally-grid">
      <div class="vote-kpi yes"><div class="muted">Favorável (Sim)</div><div class="vk-num" id="vt-yes">${shouldAnimate ? 0 : yes}</div></div>
      <div class="vote-kpi no"><div class="muted">Contrário (Não)</div><div class="vk-num" id="vt-no">${shouldAnimate ? 0 : no}</div></div>
      <div class="vote-kpi abs"><div class="muted">Abstenção / Aus.</div><div class="vk-num" id="vt-abs">${shouldAnimate ? 0 : abs}</div></div>
      <div class="vote-kpi"><div class="muted">Quórum Exigido</div><div class="vk-num" style="color:#fbbf24">${needed}</div></div>
    </div>

    <div class="vote-bar-stack">
      <div id="vb-yes" style="width:${shouldAnimate ? 0 : (yes / sumAll) * 100}%;background:#22c55e"></div>
      <div id="vb-no" style="width:${shouldAnimate ? 0 : (no / sumAll) * 100}%;background:#ef4444"></div>
      <div id="vb-abs" style="width:${shouldAnimate ? 0 : (abs / sumAll) * 100}%;background:#64748b"></div>
      <div class="vote-quorum-line" style="left:${qPct}%" title="Quórum exigido: ${needed}"></div>
    </div>
    <div class="between muted" style="font-size:11px;margin-bottom:10px">
      <span>
        <span class="party-dot" style="background:#22c55e"></span>Favorável (<b id="vl-yes">${shouldAnimate ? 0 : yes}</b>) &nbsp;
        <span class="party-dot" style="background:#ef4444"></span>Contrário (<b id="vl-no">${shouldAnimate ? 0 : no}</b>) &nbsp;
        <span class="party-dot" style="background:#94a3b8"></span>Abstenção/Aus. (<b id="vl-abs">${shouldAnimate ? 0 : abs}</b>)
      </span>
      <span id="vt-progress">${shouldAnimate ? `Apurados: 0 / ${totalSeats} • ` : ""}${esc(voteRes.quorum_label || `Quórum: ${needed}`)}</span>
    </div>

    ${isCd ? `<div class="parl-svg-wrap" style="background:#131013;border:1px solid var(--border);border-radius:5px;padding:8px">
      ${buildParliamentSVG(councilors, factions, { forceMode: "vote", seatVotes: voteRes.seat_votes, initialUnlit: shouldAnimate })}
    </div>` : ""}

    ${(voteRes.by_faction || []).length ? `<div class="fm-panel mt10">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Votação por Bloco Político</span></div>
      <div class="fm-panel-body tight"><table class="fm-table">
        <thead><tr><th>Grupo</th><th>Cadeiras</th><th class="num">Favorável</th><th class="num">Contrário</th><th class="num">Abstenção</th></tr></thead>
        <tbody>${voteRes.by_faction.map(f => `
          <tr>
            <td><b>${esc(f.faction)}</b></td>
            <td class="num">${f.seats}</td>
            <td class="num pos-val"><b>${f.yes}</b></td>
            <td class="num neg-val"><b>${f.no}</b></td>
            <td class="num muted">${f.abstain ?? (f.seats - f.present)}</td>
          </tr>
        `).join("")}</tbody>
      </table></div>
    </div>` : ""}
  `;
  modal.classList.add("show");

  if (!shouldAnimate) {
    window.__SPFC_FINISH_VOTE__ = null;
    return;
  }

  // Apuração animada em lotes (~5 segundos para os 260 assentos)
  const seatDots = Array.from(body.querySelectorAll(".parl-dot[data-cid]"));
  // Embaralha levemente por lotes para parecer apuração nominal real em plenário
  const order = seatDots.slice().sort(() => Math.random() - 0.5);
  let idx = 0, curYes = 0, curNo = 0, curAbs = 0;
  let stampedApproved = false;

  const colorForVote = (v) => v === "Sim" ? "#22c55e" : (v === "Não" ? "#ef4444" : (v === "Impedido" ? "#f59e0b" : "#94a3b8"));

  const updateReadout = (done) => {
    const yVal = done ? yes : curYes;
    const nVal = done ? no : curNo;
    const aVal = done ? abs : curAbs;
    const elY = document.getElementById("vt-yes");
    const elN = document.getElementById("vt-no");
    const elA = document.getElementById("vt-abs");
    const lY = document.getElementById("vl-yes");
    const lN = document.getElementById("vl-no");
    const lA = document.getElementById("vl-abs");
    const bY = document.getElementById("vb-yes");
    const bN = document.getElementById("vb-no");
    const bA = document.getElementById("vb-abs");
    const prog = document.getElementById("vt-progress");
    const stamp = document.getElementById("vote-stamp-el");
    if (elY) elY.textContent = yVal;
    if (elN) elN.textContent = nVal;
    if (elA) elA.textContent = aVal;
    if (lY) lY.textContent = yVal;
    if (lN) lN.textContent = nVal;
    if (lA) lA.textContent = aVal;
    if (bY) bY.style.width = `${(yVal / sumAll) * 100}%`;
    if (bN) bN.style.width = `${(nVal / sumAll) * 100}%`;
    if (bA) bA.style.width = `${(aVal / sumAll) * 100}%`;
    if (prog) prog.textContent = done ? (voteRes.quorum_label || `Quórum: ${needed}`) : `Apurados: ${idx} / ${order.length} • ${voteRes.quorum_label || `Quórum: ${needed}`}`;

    if (stamp && !stampedApproved && yVal >= needed && voteRes.approved) {
      stampedApproved = true;
      stamp.className = "vote-stamp approved";
      stamp.textContent = "APROVADO (QUÓRUM ATINGIDO!)";
    }
    if (done && stamp) {
      stamp.className = `vote-stamp ${voteRes.approved ? "approved" : "rejected"}`;
      stamp.textContent = voteRes.approved ? "APROVADO EM PLENÁRIO" : "REJEITADO EM PLENÁRIO";
      const skipBtn = document.getElementById("btn-skip-vote");
      if (skipBtn) skipBtn.style.display = "none";
    }
  };

  const finishAll = () => {
    stopVoteAnimation();
    for (; idx < order.length; idx++) {
      const dot = order[idx];
      const v = voteRes.seat_votes[String(dot.dataset.cid)];
      dot.setAttribute("fill", colorForVote(v));
    }
    updateReadout(true);
    window.__SPFC_FINISH_VOTE__ = null;
  };
  window.__SPFC_FINISH_VOTE__ = finishAll;

  // ~87 ticks × 56ms ≈ 4,87 segundos (3 cadeiras por lote)
  const batchSize = Math.max(1, Math.ceil(order.length / 86));
  VOTE_ANIM_TIMER = setInterval(() => {
    if (!modal.classList.contains("show")) { stopVoteAnimation(); return; }
    for (let k = 0; k < batchSize && idx < order.length; k++, idx++) {
      const dot = order[idx];
      const v = voteRes.seat_votes[String(dot.dataset.cid)];
      dot.setAttribute("fill", colorForVote(v));
      if (v === "Sim") curYes++;
      else if (v === "Não") curNo++;
      else curAbs++;
    }
    if (idx >= order.length) {
      finishAll();
    } else {
      updateReadout(false);
    }
  }, 56);
}

function openVoteModalByIndex(idx) {
  const v = DATA?.state?.politics?.vote_log?.[idx];
  if (v) openVoteModal(v, true);
}

function renderRenewalPanel(p) {
  const pv = (DATA.computed.renewal_previews || {})[String(p.id)];
  const tenure = p.signed_date
    ? `No clube desde ${esc(p.signed_date)} • ${p.apps_since_signed || 0} jogos${p.apps_since_signed < 15 ? " (trava anti-flipping de venda ativa se &lt; 15 jogos / 180 dias)" : ""}`
    : "";
  if (!pv) return "";
  if (pv.locked_pre_contract) {
    return `<div class="fm-panel" style="margin-bottom:10px"><div class="fm-panel-hdr"><span class="fm-panel-title">Renovação Contratual</span><span class="tag-pill bad">Bloqueada</span></div>
      <div class="fm-panel-body"><div style="font-size:12px">${esc(p.name)} assinou pré-contrato com <b>${esc(pv.locked_pre_contract)}</b> e deixa o clube gratuitamente em 31/12.</div><div class="muted mt10" style="font-size:11.5px">${tenure}</div></div></div>`;
  }
  const yrs = Number(pv.years_default || 2);
  return `<div class="fm-panel" style="margin-bottom:10px">
    <div class="fm-panel-hdr"><span class="fm-panel-title">Negociação de Renovação (${pv.months_left} meses restantes)</span><span class="muted">Mercado: ${fmtSalary(pv.market_salary)}/mês</span></div>
    <div class="fm-panel-body">
      <div class="muted" style="font-size:11.5px;margin-bottom:8px">${esc(pv.note)}${tenure ? `<br>${tenure}` : ""}</div>
      <div class="flex-row" style="flex-wrap:wrap;gap:10px;align-items:flex-end">
        <label style="font-size:11.5px">Salário proposto (R$ mil/mês)<br>
          <input id="renew-sal" type="number" step="5" min="${pv.can_reduce_veteran ? 100 : pv.min_accept_salary}" value="${pv.asked_salary}" style="width:130px" class="fm-input"></label>
        <label style="font-size:11.5px">Anos adicionais<br>
          <select id="renew-yrs" class="fm-input">${[1, 2, 3, 4].map(y => `<option value="${y}" ${y === yrs ? "selected" : ""}>${y} ano${y > 1 ? "s" : ""}</option>`).join("")}</select></label>
        <button class="fm-btn primary sm" onclick="submitRenewal(${p.id})">Propor Renovação</button>
      </div>
      <div class="muted mt10" style="font-size:11.5px">
        Salário atual ${fmtSalary(pv.current_salary)} • Mínimo aceito ${fmtSalary(pv.min_accept_salary)}${pv.can_reduce_veteran ? " (veterano 33+: aceita redução moderada)" : " (jogadores &lt; 33 não aceitam redução)"} •
        Luvas estimadas <b>${fmtM(pv.luvas_mi)}</b> + comissão do agente <b>${fmtM(pv.comm_mi)}</b>.
      </div>
    </div>
  </div>`;
}

function submitRenewal(playerId) {
  const sal = Number(document.getElementById("renew-sal")?.value || 0);
  const yrs = Number(document.getElementById("renew-yrs")?.value || 2);
  sendAction("negotiate_renewal", { player_id: playerId, offered_salary: sal, years_add: yrs });
}

function openPlayerModal(playerId) {
  const modal = document.getElementById("modal-player");
  const body = document.getElementById("player-modal-body");
  if (!modal || !body || !DATA) return;
  const p = DATA.state.football.squad.find(x => x.id === Number(playerId));
  if (!p) { closeModal("modal-player"); return; }
  ACTIVE_PLAYER_MODAL_ID = p.id;
  const ft = DATA.state.football.friendly_termination;
  const hasFt = ft && ft.player_id === p.id;

  const remYears = Math.max(1, Number(p.contract_end) - DATA.state.season + 1);
  const curMonth = Number(DATA.state.date.split("-")[1]);
  const remMonths = Math.max(3, (remYears - 1) * 12 + (13 - curMonth));
  const estMulta = Math.min(45.0, Math.max(0.8, (p.salary / 1000.0) * 1.22 * remMonths));

  body.innerHTML = `
    <div class="modal-hdr">
      <div class="flex-row" style="gap:10px">
        ${renderPlayerAvatar(p, 46)}
        <div>
          <div class="flex-row">
            <span class="tag-pill">${p.pos}</span>
            <h3 style="margin:0">${esc(p.name)}</h3>
            ${p.cotia ? `<span class="tag-pill blue">Made in Cotia</span>` : ""}
            ${p.separated ? `<span class="tag-pill bad">Afastado</span>` : ""}
            ${p.transfer_listed ? `<span class="tag-pill warn">Lista Transf.</span>` : ""}
            ${p.loan_listed ? `<span class="tag-pill blue">Empréstimo</span>` : ""}
          </div>
          <div class="muted">${p.age} anos • Contrato até ${p.contract_end} • Salário ${fmtSalary(p.salary)}/mês • Valor est. ${fmtM(p.value)}</div>
        </div>
      </div>
      <button class="icon-close" onclick="closeModal('modal-player')">✕</button>
    </div>

    <div class="dm-kpi-row">
      <div class="dm-kpi-box"><span>OVR / POT</span><b>${p.ovr} / ${p.pot}</b></div>
      <div class="dm-kpi-box"><span>Físico</span><b style="color:${p.fitness < 65 ? "#ff8a90" : "var(--green)"}">${p.fitness}%</b></div>
      <div class="dm-kpi-box"><span>Moral</span><b>${p.morale}%</b></div>
      <div class="dm-kpi-box"><span>Intangível</span><b>${p.cotia ? "R$ 0 (Cotia)" : fmtM(p.book_value || 0)}</b></div>
    </div>
    ${p.unhappy_reason ? `<div class="alert-strip warn" style="margin-bottom:10px"><div><b>Atenção no Vestiário:</b> ${esc(p.unhappy_reason)}</div></div>` : ""}
    ${typeof renderPersonalityCard === "function" ? renderPersonalityCard(getPersonalityProfile("players", p.id), "pl_" + p.id, { compact: true }) : ""}

    <div class="fm-panel" style="margin-bottom:10px">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Controles Gerenciais &amp; Disciplina</span></div>
      <div class="fm-panel-body">
        <div class="flex-row" style="flex-wrap:wrap;gap:8px">
          <button class="fm-btn sm ${p.transfer_listed ? "primary" : ""}" onclick="sendAction('toggle_player_flag',{player_id:${p.id},flag:'transfer_listed'})">${p.transfer_listed ? "✓ Na Lista de Transferências" : "Listar p/ Transferência"}</button>
          <button class="fm-btn sm ${p.loan_listed ? "primary" : ""}" onclick="sendAction('toggle_player_flag',{player_id:${p.id},flag:'loan_listed'})">${p.loan_listed ? "✓ Disponível p/ Empréstimo" : "Disponibilizar p/ Empréstimo"}</button>
          <button class="fm-btn sm ${p.separated ? "good" : ""}" onclick="sendAction('toggle_player_flag',{player_id:${p.id},flag:'separated'})">${p.separated ? "Reintegrar ao Elenco" : "Afastamento Disciplinar"}</button>
        </div>
        <div class="muted mt10" style="font-size:11.5px">Listar aumenta a frequência de ofertas (pode baixar a moral). Afastar atletas problemáticos alivia o vestiário principal, mas derruba valor de mercado (-12%). Reduções salariais só são aceitas na renovação de veteranos 33+ sem mercado forte.</div>
      </div>
    </div>

    ${renderRenewalPanel(p)}

    <div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Encerramento Contratual (Rescisão Unilateral ou Distrato Amigável)</span></div>
      <div class="fm-panel-body">
        ${hasFt ? `
          <div class="blocking-card">
            <b>Proposta de Rescisão Amigável (${ft.discount_pct}% de desconto sobre R$ ${ft.full_cost.toFixed(1)} mi):</b>
            <div class="mt10" style="font-size:12px">
              Total acordado: <b>${fmtM(ft.agreed_total)}</b> — Entrada <b>${fmtM(ft.upfront)}</b> + ${ft.months}x de <b>${fmtM(ft.monthly)}</b> • Chance de aceite do staff: <b>${ft.accept_prob}%</b>.
            </div>
            <div class="flex-row mt10">
              <button class="fm-btn primary sm" onclick="sendAction('confirm_friendly_termination',{confirm:true})">Enviar Proposta de Distrato</button>
              <button class="fm-btn sm" onclick="sendAction('confirm_friendly_termination',{confirm:false})">Cancelar</button>
            </div>
          </div>
        ` : `
          <div class="between" style="flex-wrap:wrap;gap:10px">
            <div style="font-size:12px">
              <div><b>Rescisão Unilateral:</b> paga multa integral estimada em <b class="neg-val">${fmtM(estMulta)}</b> à vista.</div>
              <div class="muted"><b>Rescisão Amigável:</b> negocia desconto (20–52%) + parcelamento em 10x para aliviar a folha.</div>
            </div>
            <div class="flex-row">
              <button class="fm-btn sm primary" onclick="sendAction('start_friendly_termination',{player_id:${p.id}})">Abrir Rescisão Amigável</button>
              <button class="fm-btn sm" style="border-color:#ef4444;color:#fca5a5" onclick="sendAction('terminate_unilateral',{player_id:${p.id}})">Rescisão Unilateral (${fmtM(estMulta)})</button>
            </div>
          </div>
        `}
      </div>
    </div>
  `;
  modal.classList.add("show");
}

function openCoachNegModal() {
  const neg = DATA?.state?.football?.coach_negotiation;
  const modal = document.getElementById("modal-coach-neg");
  const body = document.getElementById("coach-neg-modal-body");
  if (!neg || !modal || !body) { closeModal("modal-coach-neg"); return; }

  const cand = neg.candidate || {};
  body.innerHTML = `
    <div class="modal-hdr">
      <div>
        <span class="tag-pill ${neg.status === "acordo_pronto" ? "good" : "warn"}">${neg.status === "acordo_pronto" ? "ACORDO PRONTO PARA ASSINATURA" : "MESA DE NEGOCIAÇÃO"}</span>
        <h3 style="margin:4px 0 0">${esc(neg.coach_name)} ${neg.current_club ? `<span class="muted">(atual: ${esc(neg.current_club)})</span>` : `<span class="tag-pill good">Livre</span>`}</h3>
      </div>
      <button class="icon-close" onclick="sendAction('cancel_coach_negotiation',{})">✕</button>
    </div>

    ${typeof renderPersonalityCard === "function" ? renderPersonalityCard(getPersonalityProfile("coach_market", neg.coach_name), "coach_neg", { compact: true }) : ""}
    <div class="cab-exec-header FUTEBOL" style="margin-bottom:12px">
      <div class="muted" style="font-size:10.5px;text-transform:uppercase;font-weight:700">Resposta do Treinador / Staff</div>
      <p class="cab-exec-briefing">"${esc(neg.coach_reply)}"</p>
    </div>

    <div class="dm-kpi-row">
      <div class="dm-kpi-box"><span>Multa Téc. Atual</span><b>${fmtM(neg.current_coach_multa)}</b></div>
      <div class="dm-kpi-box"><span>Rescisão Clube</span><b>${fmtM(neg.club_release_clause)}</b></div>
      <div class="dm-kpi-box"><span>Total à Vista</span><b class="neg-val">${fmtM(neg.total_upfront_cost)}</b></div>
      <div class="dm-kpi-box"><span>Salário Pedido</span><b>${fmtSalary(neg.salary_asked * 1000)}</b></div>
    </div>

    <div class="fm-panel" style="margin-bottom:10px">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Exigências e Promessas do Projeto</span><span class="muted">Paciência: ${neg.patience} rodada(s)</span></div>
      <div class="fm-panel-body">
        ${(neg.promises || []).map(p => `<div class="factor-row"><span>• ${esc(p.label)}</span><span class="tag-pill blue">Exigência</span></div>`).join("")}
      </div>
    </div>

    ${neg.status === "aberta" ? `<div class="fm-panel" style="margin-bottom:10px">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Enviar Contraproposta</span></div>
      <div class="fm-panel-body">
        <div class="fm-grid-2">
          <div class="field"><label>Salário Oferecido (R$ mi/mês)</label><input type="number" id="cneg-sal" step="0.05" min="0.4" max="3.0" value="${Number(neg.salary_offer).toFixed(2)}" /></div>
          <div class="field"><label>Duração do Contrato (anos)</label><select id="cneg-yrs"><option value="1" ${neg.years_offer === 1 ? "selected" : ""}>1 ano</option><option value="2" ${neg.years_offer === 2 ? "selected" : ""}>2 anos</option><option value="3" ${neg.years_offer === 3 ? "selected" : ""}>3 anos</option></select></div>
        </div>
        <label style="display:flex;align-items:center;gap:6px;font-size:12px;margin-top:6px;cursor:pointer">
          <input type="checkbox" id="cneg-prom" checked /> Aceitar as exigências esportivas/orçamentárias acima
        </label>
        <div class="mt10"><button class="fm-btn sm" onclick="submitCoachCounter()">Enviar Contraproposta</button></div>
      </div>
    </div>` : ""}

    <div class="modal-actions">
      <button class="fm-btn" onclick="sendAction('cancel_coach_negotiation',{})">Encerrar Conversas</button>
      <button class="fm-btn primary" onclick="sendAction('finalize_coach_negotiation',{})">Assinar Contrato (${fmtSalary(neg.salary_asked * 1000)}/mês • ${neg.years_asked}a)</button>
    </div>
  `;
  modal.classList.add("show");
}

function submitCoachCounter() {
  const sal = parseFloat(document.getElementById("cneg-sal")?.value || "1.0");
  const yrs = parseInt(document.getElementById("cneg-yrs")?.value || "2", 10);
  const prom = Boolean(document.getElementById("cneg-prom")?.checked);
  sendAction("counter_coach_negotiation", { salary_offer: sal, years_offer: yrs, accept_promises: prom });
}

// ---------------- Ações da API & Botão Continuar Inbox-First (v8.1) ----------------
async function loadState() {
  await initMediaAndSavesDB();
  DATA = await api("/api/state");
  CAL_MONTH = Number(DATA.state.date.split("-")[1]);
  LAST_AUTOSAVE_YM = DATA.state.date.slice(0, 7);
  syncLocalBudgetDraft(true);
  renderAll();
  // Exibe o Hub Pré-Mandato antes de entrar no painel (apenas na abertura inicial da sessão)
  if (!window.__SPFC_HUB_OPENED__) {
    window.__SPFC_HUB_OPENED__ = true;
    openPreMandateHub("new");
  }
}

async function handleContinueClick() {
  if (!DATA || DATA.state.game_over) return;
  const tasks = DATA.computed.blocking_tasks || [];
  if (tasks.length > 0) {
    const first = tasks[0];
    // Trava anti-soft-lock: se a pendência não for executável ou for reforma em etapa passiva, libera e avança!
    const pr = DATA.state.politics?.pending_reform;
    const isStaleReform = first.kind === "statute_vote" && (!pr || !["cd_session", "age_session"].includes(pr.stage));
    if (first.executable === false || isStaleReform) {
      await sendAction("release_stale_blocking", {});
      advanceWeek();
      return;
    }
    if (first.open_cabinet_modal) {
      openCabinetModal();
    } else {
      deepLink(first.screen, first.sub, first.target);
    }
    return;
  }

  // Fluxo Inbox-First (v8.1): se houver mensagens não lidas e o jogador estiver fora da Inbox, leva à Caixa de Entrada primeiro!
  const unreadVis = Number(DATA.computed.unread_visible_messages ?? DATA.computed.unread_messages ?? 0);
  if (unreadVis > 0 && SCREEN !== "inbox" && !INBOX_VISITED_FOR_UNREAD) {
    INBOX_VISITED_FOR_UNREAD = true;
    INBOX_SELECTED_ID = null;
    goScreen("inbox", "mensagens");
    return;
  }

  INBOX_VISITED_FOR_UNREAD = false;
  advanceWeek();
}

async function advanceWeek() {
  const btn = document.getElementById("btn-continue");
  btn.disabled = true;
  try {
    const res = await api("/api/advance", {});
    if (res.data) {
      const prevOpen = DATA?.state?.finance?.budget_window?.open;
      DATA = res.data;
      if (!prevOpen && DATA.state.finance.budget_window.open) syncLocalBudgetDraft(true);
      await maybeMonthlyAutosave();
    }
    INBOX_VISITED_FOR_UNREAD = false;
    const mdMode = DATA?.state?.ui_prefs?.matchday_mode || "live";
    if (res.live_match && mdMode !== "fast" && typeof openMatchdayLive === "function") {
      openMatchdayLive(res.live_match, () => {
        if (!res.ok || SCREEN !== "home") {
          showToast(res.messages, !res.ok);
        }
        renderAll();
      });
      return;
    }
    // Na Home zero-scroll não empilha banner de resultados/mensagens; apenas erros ou fora da Home exibem toast flutuante
    if (!res.ok || SCREEN !== "home") {
      showToast(res.messages, !res.ok);
    }
    renderAll();
  } catch (err) {
    showToast(["Erro de comunicação com o servidor local."], true);
  } finally {
    btn.disabled = false;
  }
}

async function resolveEvent(choiceId) {
  const res = await api("/api/event", { choice_id: choiceId });
  if (res.data) DATA = res.data;
  showToast(res.messages, !res.ok);
  renderAll();
  if (res.vote_result) openVoteModal(res.vote_result);
}

async function sendAction(kind, extra = {}) {
  const res = await api("/api/action", { kind, ...extra });
  if (res.data) DATA = res.data;
  if (res.messages && res.messages.length) showToast(res.messages, !res.ok);
  renderAll();
  if (res.vote_result) openVoteModal(res.vote_result);
  if (kind === "start_coach_negotiation" || kind === "counter_coach_negotiation") {
    if (DATA?.state?.football?.coach_negotiation) openCoachNegModal();
    else closeModal("modal-coach-neg");
  }
  if (kind === "finalize_coach_negotiation" || kind === "cancel_coach_negotiation") {
    closeModal("modal-coach-neg");
  }
  if (ACTIVE_PLAYER_MODAL_ID !== null && document.getElementById("modal-player")?.classList.contains("show")) {
    openPlayerModal(ACTIVE_PLAYER_MODAL_ID);
  }
}

function openNewGame() { openPreMandateHub("new"); }
function resetUiStateAndModals() {
  if (typeof stopVoteAnimation === "function") stopVoteAnimation();
  if (typeof closeGoalReplayModal === "function") closeGoalReplayModal();
  if (typeof finishCamarote === "function" && document.getElementById("modal-matchday")?.classList.contains("show")) {
    finishCamarote(false);
  }
  document.querySelectorAll(".modal-backdrop.show").forEach(el => el.classList.remove("show"));
  LAST_PRESS_SHOWN_ID = null;
  ACTIVE_PLAYER_MODAL_ID = null;
  INBOX_VISITED_FOR_UNREAD = false;
  INBOX_SELECTED_ID = null;
  LAST_CABINET_SHOWN_ID = null;
  CABINET_SELECTED_OPT_ID = null;
}

function syncLocalBudgetDraft(force = false) {
  if (!DATA) return;
  const bw = DATA.state.finance.budget_window;
  if (bw && bw.open && bw.draft && (force || !BUDGET_DRAFT_LOCAL)) {
    BUDGET_DRAFT_LOCAL = {};
    DATA.catalog.budget_specs.forEach(sp => { BUDGET_DRAFT_LOCAL[sp.key] = Number(bw.draft[sp.key] ?? sp.ref); });
    BUDGET_SALES_LOCAL = Number(bw.draft["Venda de atletas"] ?? 180);
    const prevT = DATA.computed?.sporting_targets_preview?.chosen || DATA.computed?.sporting_targets_preview?.coach_proposed;
    BUDGET_TARGETS_LOCAL = prevT ? { ...prevT } : { paulistao: "semi", brasileirao: "g6", copa_brasil: "quartas", continental: "oitavas" };
  } else if (!bw || !bw.open) {
    BUDGET_DRAFT_LOCAL = null;
    BUDGET_TARGETS_LOCAL = null;
  }
}

// ---------------- Renderização Principal ----------------
function renderAll() {
  if (!DATA) return;
  const s = DATA.state, c = DATA.computed;
  syncLocalBudgetDraft(false);

  document.querySelectorAll("#sb-nav .sb-item").forEach(b => b.classList.toggle("active", b.dataset.screen === SCREEN));
  const badge = document.getElementById("sb-inbox-badge");
  const inboxUnread = Number(c.unread_visible_messages ?? c.unread_messages ?? 0);
  if (inboxUnread > 0) { badge.style.display = "inline-block"; badge.textContent = inboxUnread; }
  else { badge.style.display = "none"; }

  const sbGov = document.getElementById("sb-gov");
  if (sbGov) sbGov.textContent = `${s.metrics.governanca}/100`;
  const sbTor = document.getElementById("sb-torcida");
  if (sbTor) sbTor.textContent = `${s.metrics.torcida ?? (c.torcida_view && c.torcida_view.score) ?? 56}/100`;
  const sbMor = document.getElementById("sb-moral");
  if (sbMor) {
    const sq = s.football?.squad || [];
    const avgMor = sq.length ? Math.round(sq.reduce((a, p) => a + Number(p.morale || 70), 0) / sq.length) : 70;
    sbMor.textContent = `${avgMor}%`;
  }

  // Atualiza escudo customizado + avatar do Presidente na topbar e nome na sidebar
  const sbClubName = document.querySelector(".sb-club-name");
  if (sbClubName) sbClubName.textContent = getClubDisplayName("São Paulo");
  const crestEl = document.getElementById("tb-club-crest");
  if (crestEl) crestEl.innerHTML = renderClubCrest("São Paulo", "md", false);
  const presEl = document.getElementById("tb-pres-avatar");
  if (presEl) presEl.innerHTML = renderPresidentAvatar(30, s.president);

  initHoverTooltips();
  const meta = SCREEN_META[SCREEN];
  document.getElementById("tb-title").textContent = meta.title;
  document.getElementById("tb-sub").textContent = `${s.president} — ${getClubDisplayName("São Paulo")} • Mandato ${s.mandate_start_year}–${s.mandate_end_year}`;
  document.getElementById("tb-date").textContent = fmtDateFM(s.date);
  document.getElementById("tb-week").textContent = `Temp. ${s.season} • Ver Calendário`;
  document.getElementById("btn-back").disabled = NAV_IDX <= 0;
  document.getElementById("btn-fwd").disabled = NAV_IDX >= NAV_HIST.length - 1;

  // Botão Continuar Inteligente (Pendência Bloqueante -> Inbox-First -> Avançar)
  const btnCont = document.getElementById("btn-continue");
  const blockingTasks = c.blocking_tasks || [];
  if (s.game_over) {
    btnCont.disabled = true;
    btnCont.classList.remove("blocking");
    btnCont.removeAttribute("data-tip-html");
    btnCont.innerHTML = `Mandato Encerrado`;
  } else if (blockingTasks.length > 0) {
    btnCont.disabled = false;
    btnCont.classList.add("blocking");
    btnCont.innerHTML = `Responder Pendência (${blockingTasks.length}) <span>!</span>`;
    const tipList = blockingTasks.map(t => `<div class="parl-tt-row"><span><b>${esc(t.category)}</b>: ${esc(t.title)}</span><span style="color:#fcd34d">${esc(t.urgency)}</span></div>`).join("");
    btnCont.setAttribute("data-tip-html", `<div class="tt-title">Pendências Bloqueantes (${blockingTasks.length})</div>${tipList}<div class="tt-impact">Clique para ir diretamente ao primeiro item pendente.</div>`);
  } else if (inboxUnread > 0 && SCREEN !== "inbox" && !INBOX_VISITED_FOR_UNREAD) {
    btnCont.disabled = false;
    btnCont.classList.remove("blocking");
    btnCont.innerHTML = `Continuar <span title="${inboxUnread} mensagem(ns) não lida(s) na Inbox">✉ ${inboxUnread}</span>`;
    btnCont.setAttribute("data-tip-html", `<div class="tt-title">Caixa de Entrada (${inboxUnread} não lida(s))</div><div class="tt-impact">Primeiro clique abre a Caixa de Entrada; clique novamente para avançar o tempo.</div>`);
  } else {
    btnCont.disabled = false;
    btnCont.classList.remove("blocking");
    btnCont.removeAttribute("data-tip-html");
    btnCont.innerHTML = `Continuar <span>▶</span>`;
  }

  const cashTone = s.finance.cash < 15 ? "bad" : s.finance.cash < 40 ? "warn" : "good";
  const ilcTone = c.ilc.tone === "bad" ? "bad" : c.ilc.tone === "warn" ? "warn" : "good";
  const cdTone = c.cd_approval < 45 ? "bad" : c.cd_approval < 58 ? "warn" : "good";
  document.getElementById("tb-pills").innerHTML = `
    <div class="tb-pill ${cashTone}">Caixa <b>${fmtM(s.finance.cash)}</b></div>
    <div class="tb-pill ${ilcTone}" data-tip-key="ilc">ILC <b>${c.ilc.ilc.toFixed(2).replace(".", ",")}</b></div>
    <div class="tb-pill ${c.total_debt > 950 ? "bad" : "warn"}" data-tip-key="servico_divida">Dívida <b>${fmtM(c.total_debt)}</b></div>
    <div class="tb-pill ${cdTone}" data-tip-key="cd">CD <b>${c.cd_approval}%</b></div>
  `;

  const validTabs = meta.tabs.map(t => t[0]);
  const curSub = validTabs.includes(SUBTAB[SCREEN]) ? SUBTAB[SCREEN] : meta.tabs[0][0];
  SUBTAB[SCREEN] = curSub;

  // Ativa travamento zero-scroll (1920x1080) na Visão Geral da Home!
  const isHomeOverview = SCREEN === "home" && curSub === "resumo";
  document.body.classList.toggle("home-zero-scroll", isHomeOverview);

  const subbarEl = document.getElementById("fm-subbar");
  if (meta.hideSubbar) {
    subbarEl.style.display = "none";
    subbarEl.innerHTML = "";
  } else {
    subbarEl.style.display = "";
    subbarEl.innerHTML = meta.tabs
      .map(([id, lbl]) => `<button class="sub-tab ${curSub === id ? "active" : ""}" onclick="setSubTab('${id}')">${lbl}</button>`)
      .join("");
  }

  // Banners urgentes: na Home zero-scroll mantemos a tela 100% limpa (exceto Game Over / Evento obrigatório)
  const bSlot = document.getElementById("banner-slot");
  const cabActive = s.cabinet && s.cabinet.active;
  const prActive = s.politics?.pending_reform;
  if (cabActive) {
    const cabKey = `${cabActive.id}_${cabActive.created_date || ""}`;
    if (!cabActive.deferred && LAST_CABINET_SHOWN_ID !== cabKey) {
      openCabinetModal();
    }
  }
  if (s.press_conference && LAST_PRESS_SHOWN_ID !== s.press_conference.id) {
    openPressConferenceModal();
  }
  if (s.game_over) {
    bSlot.innerHTML = `<div class="fm-urgent-banner">
      <div class="tag">Encerramento de Mandato</div>
      <h3>${esc(s.game_over.title)}</h3>
      <p>${annotateFinancialTerms(s.game_over.detail)}</p>
      <button class="fm-btn primary" onclick="openPreMandateHub('new')">Iniciar Novo Mandato</button>
    </div>`;
  } else if (s.active_event) {
    const ev = s.active_event;
    bSlot.innerHTML = `<div class="fm-urgent-banner" data-dl="dl-active-event">
      <div class="tag">${esc(ev.tag)} • Deliberação Obrigatória</div>
      <h3>${esc(ev.title)}</h3>
      <p>${annotateFinancialTerms(ev.body)}</p>
      <div class="choice-grid">
        ${ev.choices.map(ch => `
          <button class="choice-item" onclick="resolveEvent('${ch.id}')">
            <b>${esc(ch.label)}</b><small>${annotateFinancialTerms(ch.hint)}</small>
          </button>
        `).join("")}
      </div>
    </div>`;
  } else if (!isHomeOverview && cabActive) {
    const dl = cabActive.days_left ?? cabActive.urgencyDays ?? 5;
    const cLbl = CAB_CAT_LABELS[cabActive.category] || cabActive.category;
    bSlot.innerHTML = `<div class="fm-urgent-banner" style="padding:10px 14px;border-left-color:#f59e0b" data-dl="dl-cabinet-modal">
      <div class="between">
        <div>
          <div class="tag" style="color:#fcd34d">Evento de Gabinete [${esc(cLbl)}] • Prazo: ${dl} dia(s)</div>
          <b>${esc(cabActive.title)}</b> <span class="muted">(${esc(cabActive.senderRole)})</span>
        </div>
        <button class="fm-btn primary" onclick="openCabinetModal()">Abrir Dossiê →</button>
      </div>
    </div>`;
  } else if (!isHomeOverview && prActive && prActive.awaiting_action && (prActive.stage === "cd_session" || prActive.stage === "age_session") && SCREEN !== "estatuto") {
    bSlot.innerHTML = `<div class="fm-urgent-banner" style="padding:10px 14px;border-left-color:#3b82f6">
      <div class="between">
        <div>
          <div class="tag" style="color:#93c5fd">Sessão de Votação Convocada — Art. 145</div>
          <b>${esc(prActive.title || prActive.id)}</b> — pronta para votação no ${prActive.stage === "cd_session" ? "Plenário do CD (260)" : "Plenário da AGE"}!
        </div>
        <button class="fm-btn primary" onclick="deepLink('estatuto','reformas','dl-statute-vote')">Abrir Sessão de Votação →</button>
      </div>
    </div>`;
  } else if (!isHomeOverview && s.finance.budget_window.open && SCREEN !== "financas") {
    bSlot.innerHTML = `<div class="fm-urgent-banner" style="padding:10px 14px">
      <div class="between">
        <div>
          <div class="tag">Janela Orçamentária Aberta — Arts. 129–131</div>
          <b>Monte e submeta o orçamento de ${s.finance.budget_window.target_year} ao CA e ao Conselho Deliberativo!</b>
        </div>
        <button class="fm-btn primary" onclick="deepLink('financas','visao','dl-budget-window')">Montar Orçamento ${s.finance.budget_window.target_year} →</button>
      </div>
    </div>`;
  } else {
    bSlot.innerHTML = "";
  }

  const root = document.getElementById("screen-root");
  if (SCREEN === "home") root.innerHTML = viewHome(curSub);
  else if (SCREEN === "inbox") root.innerHTML = viewInbox(curSub);
  else if (SCREEN === "calendario") root.innerHTML = viewCalendario(curSub);
  else if (SCREEN === "conselho") root.innerHTML = viewConselho(curSub);
  else if (SCREEN === "poderes") root.innerHTML = viewPoderes(curSub);
  else if (SCREEN === "estatuto") root.innerHTML = viewEstatuto(curSub);
  else if (SCREEN === "financas") root.innerHTML = viewFinancas(curSub);
  else if (SCREEN === "comercial") root.innerHTML = viewComercial(curSub);
  else if (SCREEN === "infraestrutura") root.innerHTML = viewInfraestrutura(curSub);
  else if (SCREEN === "elenco") root.innerHTML = viewElenco(curSub);
  else if (SCREEN === "tecnico") root.innerHTML = viewTecnico(curSub);
  else if (SCREEN === "competicoes") root.innerHTML = viewCompeticoes(curSub);
  else if (SCREEN === "mercado") root.innerHTML = viewMercado(curSub);
  else if (SCREEN === "torcida") root.innerHTML = viewTorcida(curSub);
  else if (SCREEN === "cotia") root.innerHTML = viewCotia();
}

// ==========================================================================
// 1. TELA INÍCIO
// ==========================================================================
function buildSparkline(posHist) {
  if (!posHist || posHist.length < 2) {
    return `<svg viewBox="0 0 240 34" style="width:100%;height:34px;display:block">
      <line x1="0" y1="17" x2="240" y2="17" stroke="#352d34" stroke-dasharray="3,3"/>
      <text x="120" y="21" text-anchor="middle" fill="#706870" font-size="10">Evolução no Brasileirão após 2+ rodadas</text>
    </svg>`;
  }
  const w = 240, h = 34, pad = 4;
  const pts = posHist.map((pos, i) => {
    const x = pad + (i / Math.max(1, posHist.length - 1)) * (w - pad * 2);
    const y = pad + ((pos - 1) / 19) * (h - pad * 2);
    return `${x.toFixed(1)},${y.toFixed(1)}`;
  }).join(" ");
  return `<svg viewBox="0 0 240 34" style="width:100%;height:34px;display:block">
    <line x1="0" y1="9" x2="240" y2="9" stroke="rgba(56,193,114,0.25)"/>
    <line x1="0" y1="27" x2="240" y2="27" stroke="rgba(217,30,42,0.3)"/>
    <polyline fill="none" stroke="#38c172" stroke-width="2" points="${pts}"/>
  </svg>`;
}

const HOME_WIDGET_CATALOG = [
  ["agenda", "Agenda"],
  ["next_match", "Próximo Jogo"],
  ["dm_brief", "Boletim & Gabinete"],
  ["brasileirao", "Brasileirão Série A"],
  ["financas", "Finanças & Orçamento"],
  ["stats", "Estatísticas"],
  ["comp_parl", "Competições & CD"],
  ["dm_full", "DM (REFFIS)"],
  ["social", "Redes Sociais"],
  ["elenco_contratos", "Elenco & Contratos"],
  ["conselho", "Conselho (260)"],
  ["torcida", "Torcida"],
];

function getActiveHomeSlots() {
  const saved = DATA?.state?.ui_prefs?.home_slots;
  const def = DATA?.catalog?.default_home_slots || ["agenda", "next_match", "dm_brief", "brasileirao", "financas", "stats", "comp_parl"];
  return (Array.isArray(saved) && saved.length === 7) ? saved.slice() : def.slice();
}

async function onHomeSlotChange(slotIndex, newWidgetId) {
  const prevSlots = getActiveHomeSlots();
  const slots = prevSlots.slice();
  slots[slotIndex] = newWidgetId;
  if (DATA?.state?.ui_prefs) DATA.state.ui_prefs.home_slots = slots;
  try {
    const res = await api("/api/action", { kind: "update_home_slots", slots });
    if (res && res.ok && res.data) DATA = res.data;
    else {
      if (DATA?.state?.ui_prefs) DATA.state.ui_prefs.home_slots = prevSlots;
      if (res && res.messages?.length) showToast(res.messages, true);
    }
  } catch (e) {
    if (DATA?.state?.ui_prefs) DATA.state.ui_prefs.home_slots = prevSlots;
    showToast(["Não foi possível salvar a troca de painel."], true);
  }
  renderAll();
}

function renderSlotSelect(slotIdx, currentId) {
  return `<select class="slot-select" title="Trocar widget deste slot" onchange="onHomeSlotChange(${slotIdx}, this.value)">
    ${HOME_WIDGET_CATALOG.map(([id, lbl]) => `<option value="${id}" ${currentId === id ? "selected" : ""}>${esc(lbl)}</option>`).join("")}
  </select>`;
}

function renderHomeWidget(widgetId, slotIdx) {
  const s = DATA.state, c = DATA.computed, fb = s.football;
  const nxt = c.next_fixture;
  const nextRef = c.next_referee;
  const mm = c.match_model, plan = mm.plan, probs = mm.probs;
  const eff = c.budget_effects, ts = c.team_stats;
  const injured = fb.squad.filter(p => p.injured > 0);
  const comps = fb.competitions;
  const spPau = comps.paulistao.table["São Paulo"];
  const recent = fb.history.slice(0, 3).reverse();
  const upc = c.upcoming_fixtures.slice(0, 4);
  const sel = renderSlotSelect(slotIdx, widgetId);

  if (widgetId === "next_match") {
    const homeClub = nxt ? (nxt.home ? "São Paulo" : nxt.opp) : "São Paulo";
    const bgUrl = getStadiumBgUrl(homeClub, nxt?.comp_name || "");
    const spfcSideHtml = nxt ? `
      <div class="mh-side spfc-highlight">
        ${renderClubCrest("São Paulo", "lg", true)}
        <b>${clubLink("São Paulo")} <span class="spfc-mini-tag" title="Seu Clube"></span></b>
        <span>${nxt.home ? "Mandante" : "Visitante"} • ${esc(fb.coach.name)} (${plan.formation})</span>
      </div>` : "";
    const oppSideHtml = nxt ? `
      <div class="mh-side">
        ${renderClubCrest(nxt.opp, "lg", true)}
        <b>${clubLink(nxt.opp)}</b>
        <span>${nxt.home ? "Visitante" : "Mandante"} • F ${nxt.opp_str} • ${plan.opp_style_label}</span>
      </div>` : "";
    const leftSideHtml = nxt ? (nxt.home ? spfcSideHtml : oppSideHtml) : "";
    const rightSideHtml = nxt ? (nxt.home ? oppSideHtml : spfcSideHtml) : "";
    const iv = mm.pre_game_intervals || null;
    const leftProb = probs ? (nxt.home ? probs.win : probs.loss) : 0;
    const rightProb = probs ? (nxt.home ? probs.loss : probs.win) : 0;
    const leftBand = iv ? (nxt.home ? iv.win_band : iv.loss_band) : null;
    const rightBand = iv ? (nxt.home ? iv.loss_band : iv.win_band) : null;
    const drawBand = iv ? iv.draw_band : null;
    const fmtBand = b => b ? `${Number(b[0]).toFixed(0)}–${Number(b[1]).toFixed(0)}%` : "—";
    const leftTeamLbl = nxt ? getClubDisplayName(nxt.home ? "São Paulo" : nxt.opp) : "";
    const rightTeamLbl = nxt ? getClubDisplayName(nxt.home ? nxt.opp : "São Paulo") : "";

    return `<div class="match-hero" style="background-image:url('${bgUrl}')">
      <div class="mh-top">
        <div class="between" style="gap:6px;margin-bottom:2px">
          <div class="mh-comp" style="text-align:left">${nxt ? `${compLink(nxt.comp_name)} • ${fmtDateBR(nxt.date)}` : "Sem Jogo Agendado"}</div>
          ${sel}
        </div>
        ${nxt ? `
          <div class="mh-teams">
            ${leftSideHtml}
            <div class="mh-vs">
              <div class="vs-tag">VS</div>
              <div class="vs-loc">${nxt.home ? (s.commercial.next_home_alt_stadium > 0 ? `<span style="color:var(--amber)">Arena Alt. (Show)</span>` : "MorumBIS") : `Mando: ${esc(getClubDisplayName(nxt.opp))}`}</div>
              <div class="muted">${plan.style_label} • ${plan.mentality_label}</div>
              ${nextRef ? `<div class="muted" style="font-size:10.5px;margin-top:2px;cursor:pointer" onclick="goScreen('tecnico','arbitragem')">Árb.: <b style="color:#ddd">${esc(nextRef.name)}</b> (${esc(nextRef.profile)})</div>` : ""}
            </div>
            ${rightSideHtml}
          </div>
        ` : `<div style="padding:28px 0;color:#ccc">Calendário esportivo concluído nesta temporada.</div>`}
      </div>
      ${probs ? `
        <div class="prob-bar-wrap" style="cursor:pointer" title="Clique para ver o detalhamento de probabilidades com margem de erro" onclick="openProbsModal()">
          <div class="prob-labels num">
            <span style="color:${nxt.home ? "var(--green)" : "#ff8a90"}"><b>${esc(leftTeamLbl)} ${fmtBand(leftBand)}</b></span>
            <span style="color:var(--amber)">Empate ${fmtBand(drawBand)}</span>
            <span style="color:${nxt.home ? "#ff8a90" : "var(--green)"}"><b>${esc(rightTeamLbl)} ${fmtBand(rightBand)}</b></span>
          </div>
          <div class="prob-track">
            <div class="${nxt.home ? "prob-w" : "prob-l"}" style="width:${leftProb}%"></div>
            <div class="prob-d" style="width:${probs.draw}%"></div>
            <div class="${nxt.home ? "prob-l" : "prob-w"}" style="width:${rightProb}%"></div>
          </div>
        </div>
      ` : ""}
    </div>`;
  }

  if (widgetId === "agenda") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Agenda</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="openCalendarScreen()">Calendário</button></div>
      </div>
      <div class="fm-panel-body tight home-scroll-only thin-scroll">
        ${recent.map(h => {
          const ht = h.home_team || (h.home ? "São Paulo" : h.opp);
          const at = h.away_team || (h.home ? h.opp : "São Paulo");
          const lbl = h.home
            ? `<b class="spfc-inline">${clubLink("São Paulo")}</b> × ${clubLink(at)}`
            : `${clubLink(ht)} × <b class="spfc-inline">${clubLink("São Paulo")}</b>`;
          const cKey = String(h.comp_key || h.comp || "").toLowerCase();
          const cTag = cKey.includes("paulist") ? "PAU" : cKey.includes("brasil") ? "BRA" : cKey.includes("copa") ? "CDB" : (cKey.includes("lib") || cKey.includes("sul") || cKey.includes("cont")) ? "CON" : (h.home ? "M" : "V");
          return `<div class="fx-row">
            <span class="muted">${h.date.slice(8)}/${h.date.slice(5, 7)}</span>
            <span class="tag-pill" style="cursor:pointer;font-size:9.5px;padding:1px 4px" onclick="goScreen('competicoes','${compSubFromName(h.comp || cTag)}')">${cTag}</span>
            <span>${lbl}</span>
            <span><i class="fx-dot ${h.res}"></i> ${matchLink(h.match_id, h.score)}</span>
          </div>`;
        }).join("")}
        ${upc.map(u => {
          const lbl = u.home
            ? `<b class="spfc-inline">${clubLink("São Paulo")}</b> × ${clubLink(u.opp)}`
            : `${clubLink(u.opp)} × <b class="spfc-inline">${clubLink("São Paulo")}</b>`;
          return `<div class="fx-row">
            <span class="muted">${u.date.slice(8)}/${u.date.slice(5, 7)}</span>
            <span class="tag-pill" style="cursor:pointer" onclick="goScreen('competicoes','${compSubFromName(u.comp_name || u.tag)}')">${u.tag}</span>
            <span>${lbl}</span>
            <span class="muted">F ${u.opp_str}</span>
          </div>`;
        }).join("")}
      </div>
    </div>`;
  }

  if (widgetId === "dm_brief") {
    const unreadVis = Number(c.unread_visible_messages ?? c.unread_messages ?? 0);
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Boletim &amp; Gabinete</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('inbox')">Inbox (${unreadVis})</button></div>
      </div>
      <div class="fm-panel-body">
        <div class="stat-row" style="cursor:pointer" onclick="goScreen('elenco','dm')">
          <div class="stat-ico ${injured.length ? "r" : "g"}">${injured.length}</div>
          <div><b>Departamento Médico (REFFIS)</b><div class="muted">${injured.length ? injured.slice(0, 3).map(p => `${p.name} (${p.injured}J)`).join(", ") : "Nenhum atleta lesionado."}</div></div>
        </div>
        <div class="stat-row" style="cursor:pointer" onclick="goScreen('financas','visao')">
          <div class="stat-ico ${c.ilc.tone === "bad" || s.finance.transfer_ban || !s.finance.cnd_valid ? "r" : c.ilc.tone === "warn" ? "a" : "g"}">${c.ilc.ilc.toFixed(2).replace(".", ",")}</div>
          <div><b>Liquidez (ILC) &amp; Riscos</b><div class="muted">${s.finance.transfer_ban ? "TRANSFER BAN FIFA ATIVO!" : !s.finance.cnd_valid ? "SEM CND — Cotia sem Lei de Incentivo!" : `Rating ${c.credit_rating.grade} • Juros ${fmtM(c.monthly_interest)}/mês`}</div></div>
        </div>
        <div class="stat-row" style="cursor:pointer" onclick="goScreen('${unreadVis > 0 ? "inbox" : "mercado"}','${unreadVis > 0 ? "mensagens" : "scout"}')">
          <div class="stat-ico ${unreadVis > 0 ? "a" : "b"}">${unreadVis > 0 ? unreadVis : c.scout_capacity}</div>
          <div><b>${unreadVis > 0 ? `Caixa de Entrada (${unreadVis})` : `Scout (K ${c.scout_capacity})`}</b><div class="muted">${unreadVis > 0 ? `${unreadVis} não lida(s) • Clique para abrir a Inbox.` : `${fb.scout.report.length} alvos + ${(fb.scout.opportunities || []).length} oportunidades.`}</div></div>
        </div>
      </div>
    </div>`;
  }

  if (widgetId === "brasileirao") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">${compLink("brasileirao", "Brasileirão Série A")}</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('competicoes','brasileirao')">Tabela</button></div>
      </div>
      <div style="padding:4px 8px;border-bottom:1px solid var(--border-subtle);flex-shrink:0">${buildSparkline(fb.position_history)}</div>
      <div class="fm-panel-body tight home-scroll-only thin-scroll">
        <table class="fm-table">
          <thead><tr><th>#</th><th>Clube</th><th>J</th><th>V</th><th>SG</th><th>Pts</th></tr></thead>
          <tbody>
            ${c.brasileirao_table.map((r, i) => {
              const pos = i + 1;
              const cls = r.team === "São Paulo" ? "row-spfc" : pos <= 4 ? "zone-lib" : pos <= 6 ? "zone-pre" : pos >= 17 ? "zone-z4" : "";
              return `<tr class="${cls}"><td>${pos}º</td><td>${clubLink(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`;
            }).join("")}
          </tbody>
        </table>
      </div>
    </div>`;
  }

  if (widgetId === "financas") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Finanças &amp; Orçamento</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('financas','visao')">Painel</button></div>
      </div>
      <div class="fm-panel-body">
        <div class="between" style="background:var(--bg-panel-deep);padding:7px 9px;border-radius:4px;margin-bottom:6px">
          <div><div class="muted" style="font-size:10.5px">DRE YTD</div><b class="num" style="color:${c.dre_summary.resultado_contabil >= 0 ? "var(--green)" : "#ff8a90"}">${fmtSignedM(c.dre_summary.resultado_contabil)}</b></div>
          <div style="text-align:center"><div class="muted" style="font-size:10.5px">Dívida Líq.</div><b class="num">${fmtM(c.net_debt)}</b></div>
          <div style="text-align:right"><div class="muted" style="font-size:10.5px">Folha/mês</div><b class="num">${fmtM(c.monthly_payroll)}</b></div>
        </div>
        ${eff.areas.slice(0, 5).map(a => `
          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;padding:4px 0;border-bottom:1px solid var(--border-subtle);font-size:11.5px;white-space:nowrap">
            <span style="overflow:hidden;text-overflow:ellipsis">${esc(a.short)}</span>
            <span style="flex-shrink:0"><b class="num">${fmtM(a.allocated)}</b> <span class="tag-pill ${a.tone}">${a.status}</span></span>
          </div>
        `).join("")}
        <div class="muted" style="margin-top:6px;font-size:11px">Camisa <b>${fmtM(c.commercial_totals.shirt)}</b> • MorumBIS <b>${fmtM(c.commercial_totals.stadium)}</b> • RC <b>${c.commercial_rating ? c.commercial_rating.rc.toFixed(1) : "—"}</b></div>
      </div>
    </div>`;
  }

  if (widgetId === "stats") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Estatísticas</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('tecnico','plano')">Tática</button></div>
      </div>
      <div class="fm-panel-body">
        <div class="stat-row" style="cursor:pointer" onclick="goScreen('elenco','artilharia')" title="Ver Artilharia e Replays 2D dos gols"><div class="stat-ico g">${ts.goals_for}</div><div><b>Gols Marcados</b><div class="muted">${ts.matches_played} jogos • Ver Artilharia &amp; Replays</div></div></div>
        <div class="stat-row"><div class="stat-ico r">${ts.goals_against}</div><div><b>Gols Sofridos</b><div class="muted">Força DEF ${mm.def} / ATA ${mm.atk}</div></div></div>
        <div class="stat-row"><div class="stat-ico a">${ts.yellow_cards}</div><div><b>Cartões Amarelos</b><div class="muted">Vermelhos: ${ts.red_cards}</div></div></div>
        <div class="stat-row"><div class="stat-ico b">${Math.round(ts.avg_attendance / 1000)}k</div><div><b>Público Médio MorumBIS</b><div class="muted">${ts.avg_attendance.toLocaleString("pt-BR")} pagantes</div></div></div>
        <div class="stat-row"><div class="stat-ico">${mm.overall}</div><div><b>Rating Efetivo do 11</b><div class="muted">Adequação ${mm.avg_suitability}% • Físico ${mm.avg_fitness}%</div></div></div>
      </div>
    </div>`;
  }

  if (widgetId === "comp_parl") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Competições &amp; CD</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('conselho','parlamento')">CD</button></div>
      </div>
      <div class="fm-panel-body">
        <div class="stat-row"><div class="stat-ico r">PAU</div><div><b>${compLink("paulistao", "Paulistão")}</b><div class="muted">${esc(comps.paulistao.result || `${spPau.pts} pts (${spPau.j}/8J)`)}</div></div></div>
        <div class="stat-row"><div class="stat-ico g">BRA</div><div><b>${compLink("brasileirao", "Brasileirão Série A")}</b><div class="muted">${c.brasileirao_pos}º lugar • Rodada ${comps.brasileirao.round}/38</div></div></div>
        <div class="stat-row"><div class="stat-ico a">CDB</div><div><b>${compLink("copa_brasil", "Copa do Brasil")}</b><div class="muted">${esc(comps.copa_brasil.result || (comps.copa_brasil.stage_idx < 5 ? comps.copa_brasil.stages[comps.copa_brasil.stage_idx] : "Concluída"))}</div></div></div>
        <div class="stat-row"><div class="stat-ico b">CON</div><div><b>${compLink(comps.continental.name)}</b><div class="muted">${esc(comps.continental.result || (comps.continental.ko_stage_idx < 4 && comps.continental.current_pairs.length ? comps.continental.ko_stages[comps.continental.ko_stage_idx] : "Fase de Grupos"))}</div></div></div>
        <div class="stat-row"><div class="stat-ico">${s.politics.impeachment_risk}%</div><div><b>Risco de Destituição</b><div class="muted">Apoio CD: ${c.cd_approval}% • Sócios: ${s.metrics.associados}/100</div></div></div>
      </div>
    </div>`;
  }

  if (widgetId === "dm_full") {
    const mods = c.medical_modifiers || {};
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Departamento Médico</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('elenco','dm')">Abrir DM</button></div>
      </div>
      <div class="fm-panel-body home-scroll-only thin-scroll">
        <div class="between" style="background:var(--bg-panel-deep);padding:6px 8px;border-radius:4px;margin-bottom:6px;font-size:11.5px">
          <span>Lesões: <b style="color:${injured.length ? "#ff8a90" : "var(--green)"}">${injured.length}</b></span>
          <span>Mod. Musc.: <b class="num">${Number(mods.muscle_injury_change_pct || 0) > 0 ? "+" : ""}${Number(mods.muscle_injury_change_pct || 0).toFixed(1)}%</b></span>
          <span>CT Nv.${mods.ct_level || 3}</span>
        </div>
        ${injured.length ? injured.map(p => `<div class="stat-row" style="cursor:pointer" onclick="openPlayerModal(${p.id})"><span class="tag-pill bad">${p.injured}J</span><div><b>${esc(p.name)}</b> <span class="muted">${p.pos} • Físico ${p.fitness}%</span></div></div>`).join("") : `<div class="muted" style="padding:8px 0">Nenhum atleta em tratamento no REFFIS Plus.</div>`}
      </div>
    </div>`;
  }

  if (widgetId === "social") {
    const posts = (s.social_posts || []).slice(0, 4);
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Redes Sociais (@SaoPauloFC)</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('inbox','feed')">Abrir</button></div>
      </div>
      <div class="fm-panel-body home-scroll-only thin-scroll">
        ${posts.length ? posts.map(p => `<div style="padding:6px 0;border-bottom:1px solid var(--border-subtle);font-size:11.5px">
          <div class="between"><span class="tag-pill">${esc(p.category)}</span><span class="muted">${fmtDateBR(p.date)}</span></div>
          <div style="margin:3px 0;color:#e5dde4">${esc(String(p.body || "").slice(0, 115))}${String(p.body || "").length > 115 ? "…" : ""}</div>
          ${(p.comments || [])[0] ? `<div class="muted" style="font-size:10.5px">💬 <b>${esc(p.comments[0].handle)}</b>: ${esc(p.comments[0].text.slice(0, 82))}</div>` : ""}
        </div>`).join("") : `<div class="muted">Sem publicações ainda.</div>`}
      </div>
    </div>`;
  }

  if (widgetId === "elenco_contratos") {
    const exp = (c.expiring_contracts || []).slice(0, 8);
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Elenco &amp; Contratos (≤ 12m)</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('elenco','contratos')">Ver todos</button></div>
      </div>
      <div class="fm-panel-body home-scroll-only thin-scroll">
        ${exp.length ? exp.map(x => `<div class="between" style="padding:5px 0;border-bottom:1px solid var(--border-subtle);font-size:11.5px;cursor:pointer" onclick="openPlayerModal(${x.id})">
          <div><b>${esc(x.name)}</b> <span class="muted">${x.pos} • OVR ${x.ovr}</span></div>
          <span class="tag-pill ${x.pre_contract_club ? "bad" : x.months_left <= 6 ? "warn" : "blue"}">${x.pre_contract_club ? "Pré-contrato" : `${x.months_left}m`}</span>
        </div>`).join("") : `<div class="muted">Nenhum contrato vencendo nos próximos 12 meses.</div>`}
      </div>
    </div>`;
  }

  if (widgetId === "conselho") {
    const facs = s.politics.factions || [];
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Conselho Deliberativo (260)</span>
        <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('conselho','parlamento')">Plenário</button></div>
      </div>
      <div class="fm-panel-body home-scroll-only thin-scroll">
        <div class="between" style="background:var(--bg-panel-deep);padding:6px 8px;border-radius:4px;margin-bottom:6px;font-size:11.5px">
          <span>Apoio CD: <b class="num">${c.cd_approval}%</b></span>
          <span>Impeachment: <b class="num ${s.politics.impeachment_risk >= 40 ? "neg-val" : ""}">${s.politics.impeachment_risk}%</b></span>
        </div>
        ${facs.map(f => `<div class="between" style="padding:4px 0;border-bottom:1px solid var(--border-subtle);font-size:11.5px">
          <span><span class="party-dot" style="background:${f.color}"></span>${esc(f.name)} (${f.seats})</span>
          <b class="num">${Number(f.support).toFixed(0)}%</b>
        </div>`).join("")}
      </div>
    </div>`;
  }

  // Widget Torcida (v8.2)
  const tv = c.torcida_view || { trust: s.metrics.torcida, trend: 0, home_factor_label: "Clima neutro", active_demand: null, last_5_eval: "" };
  return `<div class="fm-panel">
    <div class="fm-panel-hdr">
      <span class="fm-panel-title">Torcida &amp; Arquibancada</span>
      <div class="slot-hdr-right">${sel}<button class="fm-btn sm" onclick="goScreen('torcida','painel')">Abrir</button></div>
    </div>
    <div class="fm-panel-body">
      <div class="stat-row" style="cursor:pointer" onclick="goScreen('torcida','painel')"><div class="stat-ico ${tv.trust >= 65 ? "g" : tv.trust >= 45 ? "a" : "r"}">${tv.trust}</div><div><b>Termômetro da Torcida (${tv.trend >= 0 ? "+" : ""}${tv.trend})</b><div class="muted">ST: ${s.finance.socio_torcedor.membros.toLocaleString("pt-BR")} ativos • ${esc(tv.home_factor_label)}</div></div></div>
      <div class="stat-row" style="cursor:pointer" onclick="goScreen('torcida','liderancas')"><div class="stat-ico ${tv.active_demand ? "r" : "b"}">${tv.active_demand ? "!" : `${Math.round(ts.avg_attendance / 1000)}k`}</div><div><b>${tv.active_demand ? "Cobrança de Liderança Pendente" : "Público Médio MorumBIS"}</b><div class="muted">${tv.active_demand ? esc(tv.active_demand.title) : esc(tv.last_5_eval || "Temporada em andamento.")}</div></div></div>
    </div>
  </div>`;
}

function viewHome(sub) {
  const s = DATA.state;
  if (sub === "noticias") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Diário Oficial &amp; Bastidores do MorumBIS</span></div>
      <div class="fm-panel-body">
        ${s.news.map(n => `<div class="stat-row"><span class="tag-pill">${esc(n.cat)}</span><div style="flex:1">${annotateFinancialTerms(n.text)}<div class="muted">${fmtDateBR(n.date)}</div></div></div>`).join("")}
      </div>
    </div>`;
  }

  const slots = getActiveHomeSlots();
  return `<div class="home-vp-wrap">
    <div class="home-slot-toolbar">
      <span>Personalize qualquer um dos 7 painéis pelo seletor no cabeçalho</span>
      <button class="fm-btn sm" style="padding:2px 8px;font-size:10.5px" onclick="sendAction('restore_default_home_slots',{})">Restaurar Padrão</button>
    </div>
    <div class="home-vp-grid">
      <div class="fm-hero-grid">
        ${renderHomeWidget(slots[0], 0)}
        ${renderHomeWidget(slots[1], 1)}
        ${renderHomeWidget(slots[2], 2)}
      </div>
      <div class="fm-home-grid">
        ${renderHomeWidget(slots[3], 3)}
        ${renderHomeWidget(slots[4], 4)}
        ${renderHomeWidget(slots[5], 5)}
        ${renderHomeWidget(slots[6], 6)}
      </div>
    </div>
  </div>`;
}

// ==========================================================================
// 2. CALENDÁRIO MÊS A MÊS (CLICÁVEL NO TOPO AO LADO DO CONTINUAR)
// ==========================================================================
function setCalMonth(m) {
  CAL_MONTH = Math.max(1, Math.min(12, m));
  renderAll();
}

function viewCalendario(sub) {
  const s = DATA.state, c = DATA.computed;
  const year = s.season;
  const events = c.calendar_events || [];

  if (sub === "lista") {
    const matches = events.filter(e => e.kind === "match");
    return `<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Todos os Jogos Agendados da Temporada ${year} (${matches.length}) — Mandante × Visitante</span></div>
      <div class="fm-panel-body tight scroll-box">
        <table class="fm-table">
          <thead><tr><th>Data</th><th>Comp.</th><th>Fase / Rodada</th><th>Mandante × Visitante</th><th>Status / Placar</th></tr></thead>
          <tbody>
            ${matches.map(m => {
              const ht = m.home_team || (m.home ? "São Paulo" : m.title);
              const at = m.away_team || (m.home ? m.title : "São Paulo");
              const matchupHtml = m.home
                ? `<b class="spfc-inline">${clubLink(ht)}</b> × ${clubLink(at)}`
                : `${clubLink(ht)} × <b class="spfc-inline">${clubLink(at)}</b>`;
              return `<tr class="${m.date === s.date ? "row-spfc" : ""}">
                <td class="num">${fmtDateBR(m.date)}</td>
                <td><span class="tag-pill" style="cursor:pointer" onclick="goScreen('competicoes','${compSubFromName(m.subtitle || m.tag)}')">${m.tag}</span></td>
                <td class="muted">${esc(m.subtitle)}</td>
                <td>${matchupHtml}</td>
                <td>${m.played ? matchLink(m.match_id, m.score) : `<span class="muted">Agendado</span>`}</td>
              </tr>`;
            }).join("")}
          </tbody>
        </table>
      </div>
    </div>`;
  }

  const m = CAL_MONTH || Number(s.date.split("-")[1]);
  const firstDow = new Date(year, m - 1, 1).getDay(); // 0=Dom..6=Sáb
  const daysInMonth = new Date(year, m, 0).getDate();
  const byDate = {};
  events.forEach(ev => {
    if (!byDate[ev.date]) byDate[ev.date] = [];
    byDate[ev.date].push(ev);
  });

  const cells = [];
  for (let i = 0; i < firstDow; i++) cells.push(`<div class="cal-cell empty"></div>`);
  for (let d = 1; d <= daysInMonth; d++) {
    const iso = `${year}-${String(m).padStart(2, "0")}-${String(d).padStart(2, "0")}`;
    const isToday = iso === s.date;
    const evs = byDate[iso] || [];
    cells.push(`<div class="cal-cell ${isToday ? "today" : ""}">
      <div class="cal-day-num"><span>${d}</span>${isToday ? `<span class="tag-pill bad" style="padding:0 4px;font-size:9px">HOJE</span>` : ""}</div>
      ${evs.map(e => {
        const tipTitle = e.full_title ? `${e.subtitle}: ${e.full_title}` : e.subtitle;
        const clickAct = e.played && e.match_id
          ? `onclick="openMatchReportModal(${e.match_id})"`
          : (e.kind === "match" && (e.home_team || e.away_team)
              ? `onclick="openClubModal('${escAttr(e.home ? e.away_team : e.home_team)}')"`
              : "");
        return `<div class="cal-chip ${e.tag}" style="${clickAct ? "cursor:pointer" : ""}" ${clickAct} title="${esc(tipTitle)}">
          <b>${e.tag}</b> ${esc(e.title)}${e.played && e.score ? ` <b>(${esc(e.score)})</b>` : ""}
        </div>`;
      }).join("")}
    </div>`);
  }

  return `<div class="fm-panel">
    <div class="fm-panel-hdr">
      <div class="flex-row">
        <button class="fm-btn sm" ${m <= 1 ? "disabled" : ""} onclick="setCalMonth(${m - 1})">◀ Anterior</button>
        <span class="fm-panel-title" style="font-size:15px">${MONTHS_FULL[m - 1]} ${year}</span>
        <button class="fm-btn sm" ${m >= 12 ? "disabled" : ""} onclick="setCalMonth(${m + 1})">Próximo ▶</button>
      </div>
      <div class="cal-months-strip">
        ${MONTHS_PT.map((mn, idx) => `<button class="fm-btn sm ${m === idx + 1 ? "primary" : ""}" onclick="setCalMonth(${idx + 1})">${mn}</button>`).join("")}
      </div>
    </div>
    <div class="fm-panel-body">
      <div class="flex-row" style="margin-bottom:8px;font-size:11px">
        <span class="cal-chip PAU">PAU Paulistão</span>
        <span class="cal-chip BRA">BRA Brasileirão (38R)</span>
        <span class="cal-chip CDB">CDB Copa do Brasil</span>
        <span class="cal-chip SUL">SUL/LIB Continental</span>
        <span class="cal-chip CD">CD Reunião / Contas</span>
        <span class="cal-chip ORÇ">ORÇ Janela Orçamentária</span>
        <span class="muted" style="margin-left:auto">Clique em jogos realizados para abrir o Relatório Completo</span>
      </div>
      <div class="cal-grid">
        ${["DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB"].map(w => `<div class="cal-dow">${w}</div>`).join("")}
        ${cells.join("")}
      </div>
    </div>
  </div>`;
}

// ==========================================================================
// 3. CAIXA DE ENTRADA (DEEP-LINKING, DM VISUAL CARD & EXECUTIVOS ATIVOS v7)
// ==========================================================================
function messageDeepLinkBtn(m) {
  if (m.deep_link && m.deep_link.screen) {
    return `<button class="fm-btn sm" onclick="deepLink('${escAttr(m.deep_link.screen)}','${escAttr(m.deep_link.sub || "")}','${escAttr(m.deep_link.target || "")}')">${esc(m.deep_link.label || "Abrir →")}</button>`;
  }
  if (m.sender_type === "dm") {
    return `<button class="fm-btn sm" onclick="deepLink('elenco','dm')">Abrir DM →</button>`;
  }
  if (m.sender_type === "executivo") {
    return `<button class="fm-btn sm" onclick="deepLink('poderes','executiva')">Abrir Executiva →</button>`;
  }
  if (m.sender_type === "ca") {
    return `<button class="fm-btn sm" onclick="deepLink('poderes','ca','dl-ca-indep')">Abrir CA →</button>`;
  }
  if (m.sender_type === "conselheiro") {
    const cid = m.councilor_id || "";
    return `<button class="fm-btn sm" onclick="deepLink('conselho','parlamento','dl-hemiciclo',{councilorId:${cid || 0}})">Ver no Hemiciclo →</button>`;
  }
  if (m.sender_type === "tecnico") {
    return `<button class="fm-btn sm" onclick="deepLink('mercado','scout')">Ir para Mercado &amp; Scout →</button>`;
  }
  if (m.sender_type === "jogador") {
    const isPay = String(m.subject || "").toLowerCase().includes("imagem");
    return isPay
      ? `<button class="fm-btn sm" onclick="deepLink('financas','dividas','dl-debt-baskets')">Gerir Folha / Dívidas →</button>`
      : `<button class="fm-btn sm" onclick="deepLink('elenco','plantel')">Ver Elenco →</button>`;
  }
  return "";
}

function renderDmInboxCard(m) {
  const rep = m.dm_report || {};
  const mods = rep.modifiers || {};
  const inj = rep.injuries || [];
  const activeInj = rep.active_injured || [];
  const sectors = rep.sector_load || [
    { sector: "Goleiros", load_pct: 28, avg_fitness: 91, injured_count: 0 },
    { sector: "Defesa", load_pct: 52, avg_fitness: 82, injured_count: 0 },
    { sector: "Meio-Campo", load_pct: 61, avg_fitness: 78, injured_count: 0 },
    { sector: "Ataque", load_pct: 56, avg_fitness: 80, injured_count: 0 },
  ];
  const leagueAvg = rep.league_avg_injuries ?? rep.expected_injuries ?? 1.8;
  const daysLost = rep.days_lost ?? (inj.reduce((a, x) => a + (Number(x.games || 1) * 5), 0));
  const impactPct = Number(mods.muscle_injury_change_pct || 0);

  return `
    <div class="dm-v8-card">
      <div class="between" style="flex-wrap:wrap;gap:6px;margin-bottom:8px">
        <div class="flex-row" style="gap:6px">
          <span class="tag-pill good">REFFIS Plus • Relatório Mensal do DM</span>
          <b>${esc(m.sender_name)}</b>
          <span class="muted">• ${esc(m.sender_role)}</span>
        </div>
        <span class="muted">${fmtDateBR(m.date)}</span>
      </div>

      <div class="dm-kpi-row">
        <div class="dm-kpi-box">
          <span>Lesões no Mês</span>
          <b style="color:${(rep.actual_injuries || 0) > leagueAvg ? "#ff8a90" : "var(--green)"}">${rep.actual_injuries ?? 0}</b>
        </div>
        <div class="dm-kpi-box">
          <span>Dias Perdidos</span>
          <b>${daysLost}d</b>
        </div>
        <div class="dm-kpi-box">
          <span>Média da Liga</span>
          <b>${Number(leagueAvg).toFixed(1).replace(".", ",")} <span class="muted" style="font-size:10px">/mês</span></b>
        </div>
        <div class="dm-kpi-box">
          <span>Impacto Estrutura/DM</span>
          <b style="color:${impactPct <= 0 ? "var(--green)" : "#ff8a90"}">${impactPct > 0 ? "+" : ""}${impactPct.toFixed(1).replace(".", ",")}% <span class="muted" style="font-size:10px">(rec. ${Number(mods.recovery_time_change_pct || 0) > 0 ? "+" : ""}${Number(mods.recovery_time_change_pct || 0).toFixed(0)}%)</span></b>
        </div>
      </div>

      <div style="font-size:11px;font-weight:700;text-transform:uppercase;color:var(--text-dim);margin-top:8px">Carga Física &amp; Risco Muscular por Setor (${rep.matches_played ?? 0} jogos • Carga ${esc(rep.workload_label || "Normal")})</div>
      <div class="dm-sector-grid">
        ${sectors.map(sc => {
          const col = sc.load_pct >= 72 ? "#ef4444" : sc.load_pct >= 52 ? "#f59e0b" : "#22c55e";
          return `<div class="dm-sector-col">
            <div class="between" style="font-size:11px"><b>${esc(sc.sector)}</b><span class="num" style="color:${col}"><b>${sc.load_pct}%</b></span></div>
            <div class="dm-sector-bar-track"><div style="width:${sc.load_pct}%;height:100%;background:${col}"></div></div>
            <div class="muted" style="font-size:10px">Físico ${sc.avg_fitness}% • ${sc.injured_count || 0} les.</div>
          </div>`;
        }).join("")}
      </div>

      <div style="font-size:11px;font-weight:700;text-transform:uppercase;color:var(--text-dim);margin:8px 0 4px">Atletas no DM &amp; Progresso de Recuperação</div>
      ${activeInj.length ? activeInj.map(a => {
        const pct = a.recovery_pct ?? Math.max(12, 100 - (a.games_left * 18));
        return `<div class="dm-rec-row">
          <div><b>${esc(a.name)}</b></div>
          <div><span class="tag-pill">${esc(a.pos || "—")}</span></div>
          <div class="dm-rec-bar" title="Progresso de recuperação: ${pct}%"><i style="width:${pct}%"></i></div>
          <div class="num muted" style="text-align:right"><b>${a.games_left}J</b> (~${a.days_est || a.games_left * 5}d)</div>
        </div>`;
      }).join("") : (inj.length ? inj.map(x => `
        <div class="dm-rec-row">
          <div><b>${esc(x.name)}</b> <span class="muted">(${esc(x.kind)})</span></div>
          <div><span class="tag-pill ${x.severity === "Grave" ? "bad" : x.severity === "Moderada" ? "warn" : "blue"}">${esc(x.severity)}</span></div>
          <div class="dm-rec-bar"><i style="width:100%"></i></div>
          <div class="num pos-val" style="text-align:right">Recuperado</div>
        </div>`).join("") : `<div style="font-size:12px;color:#86efac;padding:4px 0">✓ Departamento Médico zerado neste fechamento!</div>`)}

      <div class="muted mt10" style="font-size:11px">
        Base: <b>CT Barra Funda Nv.${mods.ct_level || 3}</b> (Tech ${mods.ct_tech || 68}) + <b>${esc(mods.chief_name || "REFFIS")}</b> (Nv.${mods.chief_skill || 68}).
      </div>
    </div>
  `;
}

function selectInboxItem(itemKey) {
  INBOX_SELECTED_ID = itemKey;
  if (String(itemKey).startsWith("msg_")) {
    const idNum = Number(String(itemKey).slice(4));
    _markMsgReadImmediate(idNum);
  }
  renderAll();
}

function toggleInboxPrefs() {
  INBOX_SHOW_PREFS = !INBOX_SHOW_PREFS;
  renderAll();
}

function saveInboxPrefsFromUI() {
  const checked = Array.from(document.querySelectorAll(".inbox-mute-chk:checked")).map(el => el.value);
  sendAction("update_inbox_prefs", { muted_categories: checked });
}

function viewSocialNetwork() {
  const s = DATA.state;
  const posts = s.social_posts || [];
  const torcida = Number(s.metrics?.torcida || 56);
  const moodLbl = torcida >= 72 ? ["good", "Torcida Empolgada"] : torcida >= 50 ? ["blue", "Clima Equilibrado"] : torcida >= 38 ? ["warn", "Torcida Desconfiada"] : ["bad", "Pressão Extrema"];
  const clubDisp = getClubDisplayName("São Paulo");

  return `<div class="social-shell">
    <div class="social-profile-hdr">
      <div class="flex-row" style="gap:12px">
        ${renderClubCrest("São Paulo", "lg", false)}
        <div>
          <div class="flex-row" style="gap:6px">
            <b style="font-size:17px;color:#fff">${esc(clubDisp)}</b>
            <span class="tag-pill blue">✓ Oficial</span>
            <span class="tag-pill ${moodLbl[0]}">${moodLbl[1]} (${torcida}/100)</span>
          </div>
          <div class="muted" style="font-size:12px">@SaoPauloFC • 22,4 mi seguidores • Gestão ${esc(s.president)} • Técnico: ${esc(s.football.coach.name)}</div>
        </div>
      </div>
      <div class="flex-row" style="gap:8px">
        ${renderPresidentAvatar(34, s.president)}
        <button class="fm-btn sm" onclick="goScreen('home','noticias')">Diário Oficial →</button>
      </div>
    </div>

    ${posts.length ? posts.map(p => `
      <div class="social-post">
        <div class="between" style="gap:8px">
          <div class="flex-row" style="gap:8px">
            ${renderClubCrest("São Paulo", "sm", false)}
            <div>
              <b style="font-size:13px">${esc(clubDisp)}</b> <span class="muted" style="font-size:11.5px">${esc(p.handle || "@SaoPauloFC")} • ${fmtDateBR(p.date)}</span>
            </div>
          </div>
          <span class="tag-pill ${p.kind === "match" ? "good" : p.kind === "finance" ? "blue" : p.kind === "transfer" ? "warn" : ""}">${esc(p.category)}</span>
        </div>
        <div class="social-post-body">${annotateFinancialTerms(p.body)}</div>
        <div class="social-metrics num">
          <span>♥ ${Number(p.likes || 0).toLocaleString("pt-BR")} curtidas</span>
          <span>↻ ${Number(p.reposts || 0).toLocaleString("pt-BR")} reposts</span>
          <span>💬 ${(p.comments || []).length} comentários em destaque</span>
        </div>
        <div class="social-comments">
          ${(p.comments || []).map(cm => `
            <div class="social-fan-row ${esc(cm.sentiment || "neu")}">
              <div class="between" style="margin-bottom:2px">
                <div><b>${esc(cm.name)}</b> <span class="muted" style="font-size:11px">${esc(cm.handle)}</span></div>
                <span class="muted num" style="font-size:10.5px">♥ ${cm.likes}</span>
              </div>
              <div style="color:#dfd7de">${esc(cm.text)}</div>
            </div>
          `).join("")}
        </div>
      </div>
    `).join("") : `<div class="fm-panel"><div class="fm-panel-body muted">Nenhuma publicação oficial ainda. Avance o calendário para acompanhar jogos, contratações e reações da torcida.</div></div>`}
  </div>`;
}

function viewInbox(sub) {
  const s = DATA.state, c = DATA.computed;
  if (sub === "feed") {
    return viewSocialNetwork();
  }

  const mutedList = (s.ui_prefs && s.ui_prefs.inbox_muted) || [];
  const mutedSet = new Set(mutedList);
  const blocking = c.blocking_tasks || [];
  const typeLbl = {
    ca: "Conselho de Adm.",
    conselheiro: "Conselho Delib.",
    tecnico: "Comissão Técnica",
    jogador: "Elenco",
    executivo: "Dir. Executiva",
    dm: "Dept. Médico",
  };
  const toneBadge = { elogio: ["good", "Elogio"], alerta: ["warn", "Alerta"], critica: ["bad", "Crítica"], cobranca: ["bad", "Cobrança"] };

  // Constrói lista unificada (Pendências Bloqueantes + Mensagens visíveis respeitando silenciamentos)
  const items = [];
  blocking.forEach((t, idx) => {
    items.push({
      key: `blk_${idx}`,
      kind: "blocking",
      catClass: "cat-bloqueio",
      unread: true,
      needsAction: true,
      sender: t.category,
      senderRole: "Ação Obrigatória do Gabinete",
      subject: t.title,
      preview: t.subtitle,
      date: s.date,
      urgency: t.urgency,
      raw: t,
    });
  });

  (s.messages || []).forEach(m => {
    if (mutedSet.has(m.sender_type) && m.status !== "pendente") return;
    const needsAct = m.status === "pendente" && (m.choices || []).length > 0;
    items.push({
      key: `msg_${m.id}`,
      kind: "message",
      catClass: `cat-${m.sender_type || "executivo"}`,
      unread: !m.read,
      needsAction: needsAct,
      sender: m.sender_name,
      senderRole: `${typeLbl[m.sender_type] || m.sender_type} • ${m.sender_role || ""}`,
      subject: m.subject,
      preview: m.body || "",
      date: m.date,
      raw: m,
    });
  });

  let activeItem = items.find(x => x.key === INBOX_SELECTED_ID) || items.find(x => x.unread) || items[0] || null;
  if (activeItem) {
    INBOX_SELECTED_ID = activeItem.key;
    if (activeItem.kind === "message" && activeItem.unread) {
      _markMsgReadImmediate(activeItem.raw.id);
      activeItem.unread = false;
    }
  }

  const muteCategories = [
    ["dm", "Relatórios mensais do DM"],
    ["executivo", "Relatórios da Diretoria Executiva"],
    ["jogador", "Recados do Elenco"],
    ["conselheiro", "Mensagens de Conselheiros (CD)"],
    ["ca", "Mensagens do CA"],
    ["tecnico", "Relatórios rotineiros do Técnico"],
  ];

  let detailHtml = `<div class="muted" style="padding:24px;text-align:center">Selecione uma mensagem à esquerda para leitura completa.</div>`;
  if (activeItem && activeItem.kind === "blocking") {
    const t = activeItem.raw;
    detailHtml = `
      <div class="between" style="flex-wrap:wrap;gap:8px;padding-bottom:10px;border-bottom:1px solid var(--border)">
        <div>
          <div class="flex-row" style="gap:6px"><span class="tag-pill bad">PENDÊNCIA BLOQUEANTE</span><span class="tag-pill warn">${esc(t.category)}</span><span class="tag-pill">${esc(t.urgency)}</span></div>
          <h3 style="margin:6px 0 0;font-size:17px">${esc(t.title)}</h3>
        </div>
      </div>
      <p style="font-size:13.5px;color:#e4dce3;line-height:1.55;margin-top:12px">${annotateFinancialTerms(t.subtitle)}</p>
      <div class="inbox-action-box">
        <div class="inbox-action-title">Ação Necessária para Avançar o Calendário</div>
        <button class="fm-btn primary" onclick="${t.open_cabinet_modal ? "openCabinetModal()" : `deepLink('${t.screen}','${t.sub}','${t.target}')`}">${esc(t.actionLabel || "Executar Ação →")}</button>
      </div>`;
  } else if (activeItem && activeItem.kind === "message") {
    const m = activeItem.raw;
    const tb = m.tone && toneBadge[m.tone] ? `<span class="tag-pill ${toneBadge[m.tone][0]}">${toneBadge[m.tone][1]}</span>` : "";
    const isDm = m.sender_type === "dm" && m.dm_report;
    const hasChoices = m.status === "pendente" && (m.choices || []).length > 0;
    detailHtml = `
      <div class="between" style="flex-wrap:wrap;gap:8px;padding-bottom:10px;border-bottom:1px solid var(--border)">
        <div>
          <div class="flex-row" style="gap:6px;flex-wrap:wrap">
            <span class="tag-pill">${esc(typeLbl[m.sender_type] || m.sender_type)}</span>
            ${tb}
            ${m.status === "respondida" ? `<span class="tag-pill good">Respondida</span>` : (hasChoices ? `<span class="tag-pill warn">Aguarda Decisão</span>` : `<span class="tag-pill blue">Informativa</span>`)}
          </div>
          <h3 style="margin:6px 0 2px;font-size:17px">${esc(m.subject)}</h3>
          <div class="muted" style="font-size:12px">De: <b style="color:#eee">${esc(m.sender_name)}</b> • ${esc(m.sender_role)} • ${fmtDateBR(m.date)}</div>
        </div>
        <div class="flex-row" style="gap:6px">${messageDeepLinkBtn(m)}</div>
      </div>

      <div style="margin-top:14px">
        ${isDm ? renderDmInboxCard(m) : `<p style="font-size:13.5px;color:#e5dde4;line-height:1.6;white-space:pre-line">${annotateFinancialTerms(m.body)}</p>`}
      </div>

      ${hasChoices ? `
        <div class="inbox-action-box">
          <div class="inbox-action-title">Ação Necessária — Despacho Presidencial</div>
          <div class="choice-grid">
            ${m.choices.map(ch => `
              <button class="choice-item" onclick="sendAction('reply_message',{msg_id:${m.id},choice_id:'${ch.id}'})">
                <b>${esc(ch.label)}</b><small>${annotateFinancialTerms(ch.hint)}</small>
              </button>
            `).join("")}
          </div>
        </div>
      ` : m.reply_note ? `
        <div style="margin-top:14px;padding:10px 12px;background:#141114;border:1px solid var(--border-subtle);border-radius:5px;display:flex;align-items:center;gap:10px">
          ${renderPresidentAvatar(30, s.president)}
          <div style="font-size:12px"><b>Despacho de ${esc(s.president)}:</b> <span class="muted">${annotateFinancialTerms(m.reply_note)}</span></div>
        </div>
      ` : ""}
    `;
  }

  const unreadVis = items.filter(x => x.unread).length;

  return `<div class="inbox-md-shell">
    <div class="fm-panel inbox-list-col">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Caixa de Entrada (${items.length})${unreadVis ? ` • <span style="color:#60a5fa">${unreadVis} nova(s)</span>` : ""}</span>
        <div class="flex-row" style="gap:5px">
          ${unreadVis ? `<button class="fm-btn sm primary" onclick="sendAction('mark_all_messages_read',{})" title="Marcar todas as mensagens como lidas">✓ Marcar todas como lidas</button>` : ""}
          <button class="fm-btn sm ${INBOX_SHOW_PREFS ? "primary" : ""}" onclick="toggleInboxPrefs()" title="Preferências de Notificação (Silenciar Categorias)">⚙</button>
        </div>
      </div>

      ${INBOX_SHOW_PREFS ? `<div class="inbox-prefs-panel">
        <div class="between"><b>Silenciar categorias automáticas na Inbox:</b><button class="fm-btn sm primary" onclick="saveInboxPrefsFromUI()">Salvar</button></div>
        <div class="inbox-pref-grid">
          ${muteCategories.map(([k, lbl]) => `<label><input type="checkbox" class="inbox-mute-chk" value="${k}" ${mutedSet.has(k) ? "checked" : ""}> ${esc(lbl)}</label>`).join("")}
        </div>
      </div>` : ""}

      <div class="inbox-list-body thin-scroll">
        ${items.length ? items.map(it => `
          <div class="inbox-row ${it.catClass} ${it.unread ? "unread" : ""} ${activeItem && activeItem.key === it.key ? "active" : ""}" onclick="selectInboxItem('${escAttr(it.key)}')">
            <div class="inbox-row-top">
              <div class="flex-row" style="gap:4px;overflow:hidden">
                ${it.unread ? `<span class="inbox-unread-dot" title="Não lida"></span>` : ""}
                <b style="color:#e6dee5;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(it.sender)}</b>
              </div>
              <div class="flex-row" style="gap:5px;flex-shrink:0">
                ${it.needsAction ? `<span class="tag-pill ${it.kind === "blocking" ? "bad" : "warn"}" style="font-size:9.5px;padding:1px 5px">AÇÃO</span>` : ""}
                <span class="muted">${fmtDateBR(it.date)}</span>
              </div>
            </div>
            <div class="inbox-row-subj">${esc(it.subject)}</div>
            <div class="inbox-row-prev">${esc(String(it.preview || "").replace(/<[^>]+>/g, "").slice(0, 88))}</div>
          </div>
        `).join("") : `<div class="muted" style="padding:18px;text-align:center">Nenhuma mensagem visível. Verifique suas preferências no ícone ⚙ ou avance o calendário.</div>`}
      </div>
    </div>

    <div class="fm-panel inbox-read-col">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Leitura &amp; Despacho Presidencial</span>
      </div>
      <div class="inbox-read-body thin-scroll">${detailHtml}</div>
    </div>
  </div>`;
}

// ==========================================================================
// 4. CONSELHO DELIBERATIVO — PARLAMENTO DE 260 BOLINHAS (HEMICICLO)
// ==========================================================================
function setParlMode(m) { PARL_MODE = m; renderAll(); }
function selectCouncilor(id) { SELECTED_COUNCILOR_ID = id; renderAll(); }
function setCdFilter(k, v) { CD_FILTER[k] = v; renderAll(); }

function buildParliamentSVG(councilors, factions, opts = {}) {
  // 8 arcos concêntricos somando EXATAMENTE 260 assentos (como o hemiciclo do Poder360)
  const rowCounts = [19, 23, 27, 31, 35, 38, 42, 45]; // soma = 260
  const cx = 310, cy = 285;
  const rStart = 96, rStep = 24;

  const coords = [];
  rowCounts.forEach((n, rIdx) => {
    const r = rStart + rIdx * rStep;
    for (let i = 0; i < n; i++) {
      const t = n === 1 ? 0.5 : i / (n - 1);
      const ang = Math.PI * (1.0 - t); // PI (esquerda) -> 0 (direita)
      coords.push({ x: cx + r * Math.cos(ang), y: cy - r * Math.sin(ang), ang, r });
    }
  });
  coords.sort((a, b) => (b.ang - a.ang) || (a.r - b.r));

  const mode = opts.forceMode || PARL_MODE;
  const seatVotes = opts.seatVotes || null;
  const facOrder = Object.fromEntries(factions.map((f, i) => [f.id, i]));
  const facColor = Object.fromEntries(factions.map(f => [f.id, f.color || "#999"]));
  const facName = Object.fromEntries(factions.map(f => [f.id, f.name || f.id]));
  const ordered = councilors.slice().sort((a, b) => (facOrder[a.faction] - facOrder[b.faction]) || (a.type === "vitalicio" ? -1 : 1) || (a.id - b.id));

  const dots = ordered.map((m, idx) => {
    const pt = coords[idx] || { x: cx, y: cy };
    const fCol = facColor[m.faction] || "#888";
    const fLbl = facName[m.faction] || m.faction;
    const voteVal = seatVotes ? seatVotes[String(m.id)] : m.last_vote;
    let fill = fCol;
    if (mode === "vote") {
      if (opts.initialUnlit) {
        fill = "#2a232b";
      } else if (voteVal === "Sim") fill = "#22c55e";
      else if (voteVal === "Não") fill = "#ef4444";
      else if (voteVal === "Abstenção" || voteVal === "Ausente") fill = "#94a3b8";
      else if (voteVal === "Impedido") fill = "#f59e0b";
      else fill = "#3f3740";
    } else if (mode === "type") {
      fill = m.type === "vitalicio" ? "#f59e0b" : "#3b82f6";
    }
    const sel = !opts.forceMode && m.id === SELECTED_COUNCILOR_ID ? "sel" : "";
    const supColor = m.support >= 60 ? "#86efac" : m.support >= 45 ? "#fcd34d" : "#fca5a5";
    const mandLbl = m.type === "vitalicio" ? "Vitalício" : "Eleito";
    const voteColor = voteVal === "Sim" ? "#22c55e" : voteVal === "Não" ? "#ef4444" : "#94a3b8";
    const tipHtml = esc(
      `<div class="parl-tt-hdr"><span class="tt-title" style="margin:0">${esc(m.name)}</span><span style="font-size:10px;color:#aaa">#${m.id}</span></div>` +
      `<div class="parl-tt-row"><span>Bloco Político</span><b><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${fCol};margin-right:4px"></span>${esc(fLbl)}</b></div>` +
      `<div class="parl-tt-row"><span>Mandato</span><b>${mandLbl}</b></div>` +
      `<div class="parl-tt-row"><span>Apoio à Gestão</span><b style="color:${supColor}">${Number(m.support).toFixed(1).replace(".", ",")}%</b></div>` +
      (voteVal ? `<div class="parl-tt-row"><span>Voto Nominal</span><b style="color:${voteColor}">${esc(voteVal === "Sim" ? "Favorável (Sim)" : voteVal === "Não" ? "Contrário (Não)" : "Abstenção")}</b></div>` : "") +
      (!opts.forceMode ? `<div class="tt-impact" style="margin-top:4px;padding-top:4px">Clique para abrir a ficha detalhada e articulação.</div>` : "")
    );
    const clickAttr = opts.forceMode ? "" : `onclick="selectCouncilor(${m.id})"`;
    return `<circle class="parl-dot ${sel}" data-cid="${m.id}" cx="${pt.x.toFixed(1)}" cy="${pt.y.toFixed(1)}" r="7.4" fill="${fill}" data-tip-html="${tipHtml}" ${clickAttr}></circle>`;
  }).join("");

  const vitN = councilors.filter(x => x.type === "vitalicio").length;
  const eleN = councilors.length - vitN;

  return `<svg class="parl-svg" ${opts.forceMode ? "" : 'data-dl="dl-hemiciclo"'} viewBox="0 0 620 315" xmlns="http://www.w3.org/2000/svg">
    ${dots}
    <!-- Escudo central estilizado -->
    <g transform="translate(287, 198)">
      <rect width="46" height="46" rx="5" fill="#0f0d0f" stroke="#f5f5f5" stroke-width="2"/>
      <rect x="2" y="2" width="42" height="14" fill="#111"/>
      <text x="23" y="12.5" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="800" font-family="Barlow Condensed, sans-serif">${typeof getClubAbbr === "function" ? getClubAbbr("São Paulo") : "MFC"}</text>
      <rect x="2" y="16" width="16" height="28" fill="var(--club-stripe-1)"/>
      <rect x="18" y="16" width="10" height="28" fill="var(--club-stripe-2)"/>
      <rect x="28" y="16" width="16" height="28" fill="var(--club-stripe-3)"/>
    </g>
    <text x="310" y="264" text-anchor="middle" fill="#9e969d" font-size="11.5" font-weight="600">total</text>
    <text x="310" y="284" text-anchor="middle" fill="#ffffff" font-size="17" font-weight="800" font-family="Barlow Condensed, sans-serif">${councilors.length} CONSELHEIROS</text>
    <text x="310" y="301" text-anchor="middle" fill="#b4acb3" font-size="11">${vitN} Vitalícios • ${eleN} Eleitos</text>
  </svg>`;
}

function viewConselho(sub) {
  const s = DATA.state, c = DATA.computed, pol = s.politics;
  const all = pol.councilors || [];
  const facMap = Object.fromEntries(pol.factions.map(f => [f.id, f]));

  if (sub === "votacoes") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Atas e Histórico de Votações (CA, Conselho Deliberativo e AGE)</span></div>
      <div class="fm-panel-body tight">
        ${pol.vote_log.length ? `
          <table class="fm-table">
            <thead><tr><th>Data</th><th>Órgão</th><th>Matéria</th><th>Quórum</th><th>Placar</th><th>Resultado</th><th></th></tr></thead>
            <tbody>
              ${pol.vote_log.map((v, idx) => `
                <tr>
                  <td>${fmtDateBR(v.date)}</td>
                  <td><span class="tag-pill">${esc(v.orgao)}</span></td>
                  <td><b>${esc(v.title)}</b></td>
                  <td class="muted">${esc(v.quorum_label || (v.casting_vote ? "Voto de minerva" : "Maioria"))}</td>
                  <td class="num"><b class="pos-val">${v.yes}</b> × <b class="neg-val">${v.no}</b>${(v.abstain ?? v.absent) != null ? ` <span class="muted">(${v.abstain ?? v.absent} abst.)</span>` : ""}</td>
                  <td><span class="tag-pill ${v.approved ? "good" : "bad"}">${v.approved ? "APROVADO" : "REJEITADO"}</span></td>
                  <td>${v.orgao === "Conselho Deliberativo" && v.seat_votes ? `<button class="fm-btn sm" onclick="openVoteModalByIndex(${idx})">Ver Hemiciclo</button>` : ""}</td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        ` : `<div style="padding:16px" class="muted">Nenhuma votação realizada ainda.</div>`}
      </div>
    </div>`;
  }

  if (sub === "lista") {
    const mesa = pol.mesa;
    const filtered = all.filter(x => {
      if (CD_FILTER.type && x.type !== CD_FILTER.type) return false;
      if (CD_FILTER.gender && x.gender !== CD_FILTER.gender) return false;
      if (CD_FILTER.faction && x.faction !== CD_FILTER.faction) return false;
      if (CD_FILTER.q) {
        const q = CD_FILTER.q.toLowerCase();
        if (!x.name.toLowerCase().includes(q) && !String(x.id).includes(q)) return false;
      }
      return true;
    });
    return `
      <div class="fm-panel" style="margin-bottom:10px">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Mesa Diretora do Conselho Deliberativo (Art. 58 'a')</span></div>
        <div class="fm-panel-body fm-grid-4">
          <div><div class="muted">Presidente do CD</div><b>${esc(mesa.presidente)}</b></div>
          <div><div class="muted">Vice-Presidente</div><b>${esc(mesa.vice)}</b></div>
          <div><div class="muted">1º Secretário</div><b>${esc(mesa.sec1)}</b></div>
          <div><div class="muted">2ª Secretária</div><b>${esc(mesa.sec2)}</b></div>
        </div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Busca Nominal (${filtered.length} de ${all.length})</span></div>
        <div class="filter-bar">
          <input type="text" placeholder="Buscar nome ou matrícula..." value="${esc(CD_FILTER.q)}" oninput="setCdFilter('q',this.value)" style="min-width:210px" />
          <select onchange="setCdFilter('type',this.value)">
            <option value="">Todos os mandatos</option>
            <option value="vitalicio" ${CD_FILTER.type === "vitalicio" ? "selected" : ""}>Vitalícios</option>
            <option value="eleito" ${CD_FILTER.type === "eleito" ? "selected" : ""}>Eleitos</option>
          </select>
          <select onchange="setCdFilter('gender',this.value)">
            <option value="">Gênero</option>
            <option value="M" ${CD_FILTER.gender === "M" ? "selected" : ""}>Masculino</option>
            <option value="F" ${CD_FILTER.gender === "F" ? "selected" : ""}>Feminino</option>
          </select>
          <select onchange="setCdFilter('faction',this.value)">
            <option value="">Todos os grupos</option>
            ${pol.factions.map(f => `<option value="${f.id}" ${CD_FILTER.faction === f.id ? "selected" : ""}>${esc(f.name)}</option>`).join("")}
          </select>
        </div>
        <div class="fm-panel-body tight scroll-box">
          <table class="fm-table">
            <thead><tr><th>Mat.</th><th>Nome</th><th>Gên.</th><th>Idade</th><th>Mandato</th><th>Grupo</th><th>Cargo</th><th>Apoio</th><th>Últ. Voto</th></tr></thead>
            <tbody>
              ${filtered.map(m => `
                <tr>
                  <td class="muted num">#${m.id}</td>
                  <td><b>${esc(m.name)}</b></td>
                  <td>${m.gender}</td>
                  <td class="num">${m.age}</td>
                  <td><span class="tag-pill ${m.type === "vitalicio" ? "warn" : "blue"}">${m.type === "vitalicio" ? "Vitalício" : "Eleito"}</span></td>
                  <td><span class="party-dot" style="background:${facMap[m.faction]?.color || "#888"}"></span>${esc(facMap[m.faction]?.name || m.faction)}</td>
                  <td class="muted">${esc(m.role)}${typeof renderPersonalityBadge === "function" ? ` <div style="margin-top:2px">${renderPersonalityBadge(getPersonalityProfile("councilors", m.id))}</div>` : ""}</td>
                  <td class="num"><b>${m.support}%</b></td>
                  <td>${m.last_vote ? `<span class="tag-pill ${m.last_vote === "Sim" ? "good" : m.last_vote === "Não" ? "bad" : ""}">${m.last_vote}</span>` : "—"}</td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>`;
  }

  // Sub-aba principal: PARLAMENTO DE 260 BOLINHAS
  const selC = all.find(x => x.id === SELECTED_COUNCILOR_ID) || all[0];
  const selFac = selC ? facMap[selC.faction] : null;
  const lastCdVote = pol.last_cd_vote || pol.vote_log.find(v => v.orgao === "Conselho Deliberativo");
  const voteBarHtml = (PARL_MODE === "vote" && lastCdVote) ? (() => {
    const yes = Number(lastCdVote.yes || 0), no = Number(lastCdVote.no || 0), abs = Number(lastCdVote.abstain ?? lastCdVote.absent ?? 0);
    const needed = Number(lastCdVote.needed || 131), tot = Math.max(1, yes + no + abs);
    return `<div style="width:100%;max-width:580px;margin:8px auto 2px;padding:8px 10px;background:#131013;border:1px solid var(--border);border-radius:5px">
      <div class="between" style="font-size:11.5px;margin-bottom:5px">
        <span><b>${esc(lastCdVote.title)}</b></span>
        <span class="tag-pill ${lastCdVote.approved ? "good" : "bad"}">${lastCdVote.approved ? "APROVADO" : "REJEITADO"}</span>
      </div>
      <div class="vote-bar-stack" style="margin:4px 0">
        <div style="width:${(yes / tot) * 100}%;background:#22c55e"></div>
        <div style="width:${(no / tot) * 100}%;background:#ef4444"></div>
        <div style="width:${(abs / tot) * 100}%;background:#94a3b8"></div>
        <div class="vote-quorum-line" style="left:${Math.min(99, Math.round((needed / tot) * 100))}%" title="Quórum exigido: ${needed}"></div>
      </div>
      <div class="between muted" style="font-size:11px">
        <span><span class="party-dot" style="background:#22c55e"></span>Favorável: <b style="color:#86efac">${yes}</b> &nbsp; <span class="party-dot" style="background:#ef4444"></span>Contrário: <b style="color:#fca5a5">${no}</b> &nbsp; <span class="party-dot" style="background:#94a3b8"></span>Abstenção: <b style="color:#cbd5e1">${abs}</b></span>
        <span>Quórum: <b style="color:#fbbf24">${needed}</b></span>
      </div>
    </div>`;
  })() : "";

  return `
    <div class="parl-layout">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Hemiciclo do Conselho Deliberativo — 260 Cadeiras</span>
          <div class="flex-row">
            <button class="fm-btn sm ${PARL_MODE === "faction" ? "primary" : ""}" onclick="setParlMode('faction')">Por Grupo</button>
            <button class="fm-btn sm ${PARL_MODE === "vote" ? "primary" : ""}" onclick="setParlMode('vote')">Última Votação</button>
            <button class="fm-btn sm ${PARL_MODE === "type" ? "primary" : ""}" onclick="setParlMode('type')">Vitalícios × Eleitos</button>
          </div>
        </div>
        <div class="parl-svg-wrap">
          ${buildParliamentSVG(all, pol.factions, PARL_MODE === "vote" && lastCdVote?.seat_votes ? { seatVotes: lastCdVote.seat_votes } : {})}
          ${voteBarHtml}
          ${PARL_MODE === "vote" && !lastCdVote ? `<div class="muted" style="margin-top:4px">Nenhuma votação nominal realizada ainda no Conselho Deliberativo.</div>` : ""}
          ${PARL_MODE === "type" ? `<div class="muted" style="margin-top:4px"><span class="party-dot" style="background:#f59e0b"></span>Vitalícios (${s.statute.cd_vitalicios}) &nbsp; <span class="party-dot" style="background:#3b82f6"></span>Eleitos (${s.statute.cd_eleitos})</div>` : ""}
        </div>

        <!-- TABELA DE PARTIDOS / GRUPOS NO ESTILO PODER360 -->
        <div class="fm-panel-body tight" style="border-top:1px solid var(--border)">
          <table class="fm-table">
            <thead>
              <tr><th>Grupo Político</th><th>Perfil</th><th>Eleitos / Vit.</th><th>Cadeiras</th><th>% do Total</th><th>Apoio</th><th>Articulação (${pol.political_actions_left}/2)</th></tr>
            </thead>
            <tbody>
              ${pol.factions.map(f => {
                const seats = f.seats_e + f.seats_v;
                const pct = ((seats / Math.max(1, all.length)) * 100).toFixed(1);
                return `<tr>
                  <td><span class="party-dot" style="background:${f.color}"></span><b>${esc(f.name)}</b>${typeof renderPersonalityBadge === "function" ? `<div style="margin-top:2px">${renderPersonalityBadge(getPersonalityProfile("factions", f.id))}</div>` : ""}</td>
                  <td class="muted">${esc(f.spectrum || "")}</td>
                  <td class="num muted">${f.seats_e} / ${f.seats_v}</td>
                  <td class="num"><b>${seats}</b></td>
                  <td style="min-width:130px" class="num">${pct}% <span class="parl-legend-bar" style="width:${Math.round(pct * 1.9)}px;margin-left:6px;background:${f.color}"></span></td>
                  <td class="num"><b>${f.support}%</b></td>
                  <td>
                    <div class="flex-row">
                      <button class="fm-btn sm" ${pol.political_actions_left <= 0 ? "disabled" : ""} onclick="sendAction('articulate',{faction:'${f.id}',mode:'reuniao'})">Reunião</button>
                      <button class="fm-btn sm" ${pol.political_actions_left <= 0 ? "disabled" : ""} onclick="sendAction('articulate',{faction:'${f.id}',mode:'transparencia'})">Contas</button>
                    </div>
                  </td>
                </tr>`;
              }).join("")}
            </tbody>
          </table>
        </div>
      </div>

      <!-- INSPEÇÃO DO CONSELHEIRO CLICADO NO PARLAMENTO -->
      <div style="display:flex;flex-direction:column;gap:12px">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Ficha do Conselheiro (Clique numa bolinha)</span></div>
          <div class="fm-panel-body">
            ${selC ? `
              <div class="between">
                <div>
                  <div style="font-size:16px;font-weight:800">${esc(selC.name)}</div>
                  <div class="muted">Matrícula Associativa #${selC.id}</div>
                </div>
                <span class="tag-pill ${selC.type === "vitalicio" ? "warn" : "blue"}">${selC.type === "vitalicio" ? "Vitalício" : "Eleito"}</span>
              </div>
              <div class="mt10">
                <div class="factor-row"><span>Grupo Político</span><span><span class="party-dot" style="background:${selFac?.color || "#888"}"></span><b>${esc(selFac?.name || selC.faction)}</b></span></div>
                <div class="factor-row"><span>Cargo Atual</span><b>${esc(selC.role)}</b></div>
                <div class="factor-row"><span>Gênero / Idade</span><b>${selC.gender === "F" ? "Feminino" : "Masculino"} • ${selC.age} anos</b></div>
                <div class="factor-row"><span>Apoio à Presidência</span><b class="num">${selC.support}%</b></div>
                <div class="factor-row"><span>Último Voto Nominal</span><b>${selC.last_vote || "Nenhuma votação"}</b></div>
              </div>
              ${typeof renderPersonalityCard === "function" ? renderPersonalityCard(getPersonalityProfile("councilors", selC.id), "col_" + selC.id, { compact: true }) : ""}
            ` : ""}
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Termômetro do Plenário</span></div>
          <div class="fm-panel-body">
            <div class="factor-row"><span>Apoio Médio Geral</span><b class="num">${c.cd_approval}%</b></div>
            <div class="factor-row"><span>Maioria Absoluta (Reformas)</span><b class="num">131 votos</b></div>
            <div class="factor-row"><span>Quórum 2/3 (Destituição / Novo Estádio)</span><b class="num">174 votos</b></div>
            <div class="factor-row"><span>Quórum 75% (Separação / SAF)</span><b class="num">195 votos</b></div>
            <div class="factor-row"><span>Risco de Destituição</span><b class="num" style="color:${pol.impeachment_risk >= 50 ? "#ff7b82" : "var(--green)"}">${pol.impeachment_risk}%</b></div>
          </div>
        </div>
      </div>
    </div>
  `;
}

// ==========================================================================
// 5. PODERES & DIRETORIA (INTEGRADA COM EXECUTIVOS ATIVOS, CA E CONSELHEIROS)
// ==========================================================================
function renderMessageCards(msgs) {
  if (!Array.isArray(msgs) || !msgs.length) {
    return `<div class="muted" style="padding:8px 0">Nenhuma comunicação recente registrada neste órgão.</div>`;
  }
  return `<div style="display:flex;flex-direction:column;gap:8px">${msgs.map(m => {
    const tone = m.status === "pendente" && !m.read ? "warn" : "blue";
    const snippet = String(m.body || "").replace(/<[^>]+>/g, "").trim();
    return `<div class="budget-row" style="margin:0">
      <div class="between" style="gap:8px;flex-wrap:wrap">
        <div>
          <span class="tag-pill ${tone}">${esc(m.category || "Gabinete")}</span>
          <b style="margin-left:6px">${esc(m.subject || m.title || "Despacho")}</b>
        </div>
        <span class="muted" style="font-size:11px">${fmtDateBR(m.date)}</span>
      </div>
      <div class="muted" style="font-size:11.5px;margin-top:4px">${esc(m.sender_name || m.sender || "Órgão Interno")}${m.sender_role ? ` • ${esc(m.sender_role)}` : ""}</div>
      <div style="font-size:12px;margin-top:5px;color:#d6cfd5">${esc(snippet.slice(0, 220))}${snippet.length > 220 ? "…" : ""}</div>
      <div class="mt10" style="text-align:right">
        <button class="fm-btn sm" onclick="INBOX_SELECTED_ID=${Number(m.id) || 0};goScreen('inbox','mensagens')">Abrir na Caixa de Entrada →</button>
      </div>
    </div>`;
  }).join("")}</div>`;
}

function viewPoderes(sub) {
  const s = DATA.state, c = DATA.computed, pol = s.politics;
  const roles = DATA.catalog.exec_roles;
  const govMsgs = (s.messages || []).filter(m => m.sender_type === "ca" || m.sender_type === "conselheiro").slice(0, 4);
  const execMsgs = (s.messages || []).filter(m => m.sender_type === "executivo").slice(0, 5);
  const profLbl = { austero: "Austero", tecnocrata: "Tecnocrata", agressivo: "Agressivo", formador: "Formador", conciliador: "Conciliador", rigoroso: "Rigoroso", comercial: "Comercial", tecnico: "Técnico" };

  if (sub === "executiva") {
    return `<div style="display:flex;flex-direction:column;gap:12px">
      <div class="fm-grid-2">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Diretoria Executiva Contratada (${pol.executives.length}/${s.statute.limite_diretores_exec})</span></div>
          <div class="fm-panel-body tight">
            <table class="fm-table">
              <thead><tr><th>Pasta</th><th>Profissional</th><th>Perfil</th><th>Nível</th><th>Salário</th><th></th></tr></thead>
              <tbody>
                ${pol.executives.map(e => `
                  <tr><td>${esc(roles[e.role] || e.role)}</td><td><b>${esc(e.name)}</b>${typeof renderPersonalityBadge === "function" ? `<div style="margin-top:2px">${renderPersonalityBadge(getPersonalityProfile("executives", e.name))}</div>` : ""}</td><td><span class="tag-pill blue">${esc(profLbl[e.perfil] || e.perfil || "Técnico")}</span></td><td class="num"><b>${e.skill}</b></td><td class="num">R$ ${(e.salary * 1000).toFixed(0)}k</td>
                  <td><button class="fm-btn sm" onclick="sendAction('fire_exec',{role:'${e.role}'})">Dispensar</button></td></tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
        <div class="fm-panel" data-dl="dl-exec-futebol">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Candidatos no Mercado (Aval do CA — Art. 106 'r')</span></div>
          <div class="fm-panel-body tight scroll-box">
            <table class="fm-table">
              <thead><tr><th>Profissional / Pasta</th><th>Perfil</th><th>Nível</th><th>Salário</th><th></th></tr></thead>
              <tbody>
                ${pol.exec_candidates.map(ec => `
                  <tr><td><b>${esc(ec.name)}</b><div class="muted">${esc(roles[ec.role] || ec.role)}</div>${typeof renderPersonalityBadge === "function" ? `<div style="margin-top:2px">${renderPersonalityBadge(getPersonalityProfile("exec_candidates", ec.name))}</div>` : ""}</td><td><span class="tag-pill">${esc(profLbl[ec.perfil] || ec.perfil || "Técnico")}</span></td><td class="num"><b>${ec.skill}</b></td><td class="num">R$ ${(ec.salary * 1000).toFixed(0)}k</td>
                  <td><button class="fm-btn sm primary" onclick="sendAction('hire_exec',{name:'${escAttr(ec.name)}'})">Submeter ao CA</button></td></tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      ${pol.executives.length && typeof renderPersonalityCard === "function" ? `<div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Perfil e Comportamento — Executivos Contratados</span></div>
        <div class="fm-panel-body fm-grid-2" style="gap:10px">
          ${pol.executives.map(e => `<div><div style="font-size:12px;font-weight:700;margin-bottom:2px">${esc(e.name)} <span class="muted">(${esc(roles[e.role] || e.role)})</span></div>${renderPersonalityCard(getPersonalityProfile("executives", e.name), "ex_" + e.role, { compact: true })}</div>`).join("")}
        </div>
      </div>` : ""}
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Despachos &amp; Interações Ativas da Diretoria Executiva (${execMsgs.length})</span>
          <span class="muted">Seus executivos contratados enviam relatórios, pedidos de verba e divergências coerentes com seus perfis</span>
        </div>
        <div class="fm-panel-body">${execMsgs.length ? renderMessageCards(execMsgs) : `<div class="muted">Nenhum despacho recente da Diretoria Executiva. Conforme a temporada avança, seus diretores contratados iniciarão conversas sobre caixa, mercado, Cotia, MorumBIS e arbitragem.</div>`}</div>
      </div>
    </div>`;
  }

  if (sub === "sociais") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Diretorias Sociais — Não Remuneradas (Arts. 119–122)</span></div>
      <div class="fm-panel-body tight">
        <table class="fm-table">
          <thead><tr><th>Diretoria Social</th><th>Conselheiro Nomeado</th><th>Grupo Político</th></tr></thead>
          <tbody>
            ${pol.social_directors.map(sd => `
              <tr><td><b>${esc(sd.post)}</b></td><td>${sd.name ? `<b>${esc(sd.name)}</b> <span class="muted">(#${sd.councilor_id})</span>` : `<span class="muted">Vago</span>`}</td>
              <td><select onchange="sendAction('assign_social',{post:'${escAttr(sd.post)}',faction:this.value})">
                <option value="">-- Vago --</option>
                ${pol.factions.map(f => `<option value="${f.id}" ${sd.faction === f.id ? "selected" : ""}>${esc(f.name)}</option>`).join("")}
              </select></td></tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    </div>`;
  }

  if (sub === "orgaos") {
    return `<div class="fm-grid-2">
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Conselho Consultivo (Arts. 80–82)</span></div>
        <div class="fm-panel-body">
          <div class="stat-row"><div class="stat-ico">${pol.consultivo.membros_natos}</div><div><b>Membros Natos</b><div class="muted">Ex-presidentes da Diretoria e do CD</div></div></div>
          <div class="stat-row"><div class="stat-ico b">${pol.consultivo.humor}</div><div><b>Avaliação</b><div class="muted">Pres.: ${esc(pol.consultivo.presidente)}</div></div></div>
          <p class="muted mt10">"${esc(pol.consultivo.last_opinion)}"</p>
        </div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Conselho Fiscal (Arts. 83–95)</span></div>
        <div class="fm-panel-body">
          <div class="stat-row"><div class="stat-ico ${pol.cf_alert_level >= 50 ? "r" : "g"}">${pol.cf_alert_level}</div><div><b>Nível de Alerta Fiscal</b><div class="muted">${pol.fiscal.titulares} titulares / ${pol.fiscal.suplentes} suplentes • CRC: ${s.statute.cf_exige_crc ? "Sim" : "Não"}</div></div></div>
          <p class="muted mt10">${annotateFinancialTerms(pol.fiscal.last_opinion)}</p>
        </div>
      </div>
    </div>`;
  }

  // CA exclusivo (sem Hemiciclo!) — Membros, Alinhamento vs. Rigor, Pautas em Análise e Histórico
  const caHistory = (pol.vote_log || []).filter(v => {
    const og = String(v.orgao || "").toLowerCase();
    return og.includes("administra") || og === "ca";
  }).slice(0, 8);
  const caAgendas = [];
  if (c.ca_cur_indep < c.ca_req_indep) {
    caAgendas.push({ tag: "URGENTE", tone: "warn", title: `Vacância no CA (${c.ca_cur_indep}/${c.ca_req_indep} independentes)`, desc: "Art. 100 exige indicação de conselheiros independentes." });
  }
  if (s.finance?.budget_window?.open) {
    caAgendas.push({ tag: "ORÇAMENTO", tone: "blue", title: `Orçamento Anual ${s.season + 1} em análise`, desc: "Parecer prévio do CA obrigatório antes de ir ao CD." });
  }
  if (!pol.executives.some(e => e.role === "futebol")) {
    caAgendas.push({ tag: "EXECUTIVA", tone: "warn", title: "Diretoria de Futebol vaga", desc: "Submeta candidato na sub-aba Diretoria Executiva (Art. 106 'r')." });
  }
  (s.commercial?.pending_offers || []).filter(o => o.needs_cd).forEach(o => {
    caAgendas.push({ tag: "COMERCIAL", tone: "info", title: `Contrato ${o.brand} — ${o.spot_label}`, desc: `Total ${fmtM(o.total_value)} (${o.years}a) exige aval prévio do CA.` });
  });
  return `<div class="fm-grid-2">
    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Conselho de Administração (${pol.ca_members.length} membros — Arts. 99–106)</span>
          <span class="tag-pill ${c.ca_cur_indep < c.ca_req_indep ? "warn" : "good"}">Indep.: ${c.ca_cur_indep}/${c.ca_req_indep}</span>
        </div>
        <div class="fm-panel-body tight">
          <div style="padding:8px 12px" class="muted">Colegiado executivo (distinto do Hemiciclo de 260 cadeiras). Delibera orçamento, executivos, empréstimos, obras e contratos relevantes.</div>
          <table class="fm-table">
            <thead><tr><th>Conselheiro &amp; Perfil</th><th>Origem</th><th>Alinhamento</th><th>Rigor</th></tr></thead>
            <tbody>
              ${pol.ca_members.map(m => `<tr>
                <td><b>${esc(m.name)}</b>${typeof renderPersonalityBadge === "function" ? `<div style="margin-top:2px">${renderPersonalityBadge(getPersonalityProfile("ca_members", m.name))}</div>` : ""}</td>
                <td><span class="tag-pill">${esc(m.origem)}</span></td>
                <td style="min-width:95px"><div class="between" style="font-size:10.5px"><span class="muted">Alinh.</span><b class="num">${m.alinhamento}</b></div><div class="fm-bar" style="height:5px;margin-top:2px"><i class="${m.alinhamento >= 65 ? "good" : m.alinhamento >= 45 ? "blue" : "warn"}" style="width:${m.alinhamento}%"></i></div></td>
                <td style="min-width:95px"><div class="between" style="font-size:10.5px"><span class="muted">Rigor</span><b class="num">${m.rigor}</b></div><div class="fm-bar" style="height:5px;margin-top:2px"><i class="${m.rigor >= 75 ? "warn" : "blue"}" style="width:${m.rigor}%"></i></div></td>
              </tr>`).join("")}
            </tbody>
          </table>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Histórico de Deliberações do CA (${caHistory.length})</span></div>
        <div class="fm-panel-body tight">
          ${caHistory.length ? `<table class="fm-table">
            <thead><tr><th>Data</th><th>Pauta</th><th>Placar</th><th>Status</th></tr></thead>
            <tbody>
              ${caHistory.map(v => `<tr>
                <td class="num muted">${fmtDateBR(v.date)}</td>
                <td>${esc(v.title)}</td>
                <td class="num"><b>${v.yes} × ${v.no}</b></td>
                <td><span class="tag-pill ${v.approved ? "good" : "bad"}">${v.approved ? "Aprovado" : "Rejeitado"}</span></td>
              </tr>`).join("")}
            </tbody>
          </table>` : `<div style="padding:12px" class="muted">Nenhuma deliberação formal registrada pelo Conselho de Administração até o momento.</div>`}
        </div>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Pautas em Análise pelo CA (${caAgendas.length})</span></div>
        <div class="fm-panel-body">
          ${caAgendas.length ? caAgendas.map(a => `<div class="budget-row" style="margin-bottom:6px">
            <div class="flex-row" style="gap:6px"><span class="tag-pill ${a.tone}">${esc(a.tag)}</span><b>${esc(a.title)}</b></div>
            <div class="budget-effect">${esc(a.desc)}</div>
          </div>`).join("") : `<div class="muted">Nenhuma pauta pendente no CA agora.</div>`}
        </div>
      </div>

      <div class="fm-panel" data-dl="dl-ca-indep">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Indicar Conselheiros Independentes (Art. 100)</span></div>
        <div class="fm-panel-body">
          ${c.ca_cur_indep < c.ca_req_indep ? pol.independent_pool.map(ic => `
            <div class="budget-row">
              <div class="between">
                <div><b>${esc(ic.name)}</b> <span class="tag-pill">Rigor ${ic.rigor}</span></div>
                <button class="fm-btn sm primary" onclick="sendAction('indicate_ca',{name:'${escAttr(ic.name)}'})">Indicar ao CA</button>
              </div>
              <div class="budget-effect">${esc(ic.perfil)} • R$ ${(ic.remuneracao * 1000).toFixed(0)}k/mês</div>
            </div>
          `).join("") : `<div class="muted">Todas as ${c.ca_req_indep} vagas independentes do CA estão preenchidas.</div>`}
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Comunicações Recentes do CA &amp; Conselheiros</span></div>
        <div class="fm-panel-body">${renderMessageCards(govMsgs)}</div>
      </div>
    </div>
  </div>`;
}

// ==========================================================================
// 6. ESTATUTO & REFORMAS (CORREÇÃO DEFINITIVA ANTI-SOFT-LOCK + VOTO HEMICICLO)
// ==========================================================================
function viewEstatuto(sub) {
  const s = DATA.state, st = s.statute, pr = s.politics.pending_reform;
  const lastCdVote = s.politics.last_cd_vote;

  if (sub === "vigente") {
    return `<div class="fm-grid-3">
      <div class="fm-panel"><div class="fm-panel-hdr"><span class="fm-panel-title">Modelo &amp; Eleições</span></div><div class="fm-panel-body">
        <div class="factor-row"><span>Regime</span><b>${st.modelo_saf === "associacao" ? "Associação Civil" : st.modelo_saf === "saf_100" ? "SAF 100% SPFC" : "SAF 51/49"}</b></div>
        <div class="factor-row"><span>Mandato</span><b>${st.mandato_anos} anos</b></div>
        <div class="factor-row"><span>Reeleição</span><b>${st.reeleicao_permitida ? "1 recondução" : "Vedada"}</b></div>
        <div class="factor-row"><span>Eleição Pres.</span><b>${st.eleicao_direta_presidente ? "Direta (AGE)" : "Indireta (CD)"}</b></div>
      </div></div>
      <div class="fm-panel"><div class="fm-panel-hdr"><span class="fm-panel-title">Conselhos</span></div><div class="fm-panel-body">
        <div class="factor-row"><span>CD</span><b>${st.cd_eleitos} Eleitos / ${st.cd_vitalicios} Vitalícios</b></div>
        <div class="factor-row"><span>CA Independentes</span><b>${st.ca_independentes}</b></div>
        <div class="factor-row"><span>Compliance</span><b>${st.compliance_obrigatorio ? "Obrigatório" : "Facultativo"}</b></div>
        <div class="factor-row"><span>CRC no CF</span><b>${st.cf_exige_crc ? "Obrigatório" : "Não exigido"}</b></div>
      </div></div>
      <div class="fm-panel"><div class="fm-panel-hdr"><span class="fm-panel-title">Quóruns &amp; Orçamento</span></div><div class="fm-panel-body">
        <div class="factor-row"><span>Reforma (CD)</span><b>Maioria Abs. + AGE</b></div>
        <div class="factor-row"><span>SAF (CD)</span><b>75% + AGE (Art. 58 §2º)</b></div>
        <div class="factor-row"><span>Destituição</span><b>2/3 CD + AGE (Art. 112)</b></div>
        <div class="factor-row"><span>Tolerância Orç.</span><b>${st.tolerancia_orcamento_pct}% (Art. 137 §2º)</b></div>
      </div></div>
    </div>`;
  }

  let prHtml = "";
  if (pr) {
    const refObj = DATA.catalog.reforms.find(r => r.id === pr.id) || {};
    const stageLabels = {
      comissao: "Comissão Legislativa (Etapa Passiva)",
      cd_wait: "Edital de Convocação do CD (Etapa Passiva)",
      cd_session: "Sessão Plenária do CD (260) — VOTAÇÃO ABERTA",
      age_wait: "Edital da Assembleia Geral (Etapa Passiva)",
      age_session: "Assembleia Geral Extraordinária (AGE) — VOTAÇÃO ABERTA",
    };
    const isActionable = Boolean(pr.awaiting_action && (pr.stage === "cd_session" || pr.stage === "age_session"));
    prHtml = `<div class="fm-urgent-banner" style="border-left-color:${isActionable ? "#22c55e" : "#3b82f6"}" data-dl="dl-statute-vote">
      <div class="between" style="flex-wrap:wrap;gap:10px">
        <div>
          <div class="tag" style="color:${isActionable ? "#86efac" : "#93c5fd"}">Reforma em Trâmite — Art. 145 • ${esc(stageLabels[pr.stage] || pr.stage)}</div>
          <h3 style="margin:4px 0">${esc(refObj.title || pr.title || pr.id)}</h3>
          <p style="margin:0">${isActionable
            ? (pr.stage === "cd_session"
                ? "Os 260 conselheiros estão reunidos no plenário. Clique abaixo para realizar a votação nominal com visualização completa no Hemiciclo!"
                : "A Assembleia Geral Extraordinária (AGE) está aberta para ratificação final dos associados.")
            : `Aguardando prazo regimental: <b>${pr.days_left} dia(s) restante(s)</b>. Esta etapa é passiva e <b>não bloqueia</b> o botão Continuar — avance o calendário normalmente.`}</p>
        </div>
        <div class="flex-row">
          ${isActionable ? `<button class="fm-btn primary" onclick="sendAction('execute_reform_vote',{})">${pr.stage === "cd_session" ? "Abrir Sessão e Votar no CD (260) →" : "Realizar Votação na AGE →"}</button>` : ""}
          <button class="fm-btn sm" onclick="sendAction('withdraw_reform',{})">Retirar Proposta</button>
        </div>
      </div>
    </div>`;
  }

  return `
    ${prHtml}
    ${lastCdVote ? `<div class="between" style="margin-bottom:10px;padding:8px 12px;background:var(--bg-panel);border:1px solid var(--border);border-radius:4px">
      <div style="font-size:12px"><b>Última Votação no CD (260):</b> ${esc(lastCdVote.title)} — <span class="pos-val"><b>${lastCdVote.yes} Sim</b></span> × <span class="neg-val"><b>${lastCdVote.no} Não</b></span> <span class="muted">(${lastCdVote.abstain ?? lastCdVote.absent ?? 0} Abst.)</span></div>
      <button class="fm-btn sm" onclick="openVoteModal(DATA.state.politics.last_cd_vote)">Visualizar Hemiciclo (260) →</button>
    </div>` : ""}
    <div class="fm-grid-2">
      ${DATA.catalog.reforms.map(r => {
        const done = st.reformas_aprovadas.includes(r.id);
        const missing = (r.requires || []).filter(req => req === "estudo_saf" ? !st.estudo_saf_concluido : !st.reformas_aprovadas.includes(req));
        return `<div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">${esc(r.artigo)}</span>
            ${done ? `<span class="tag-pill good">EM VIGOR</span>` : `<span class="tag-pill ${r.quorum_cd === "qualificado_75" ? "warn" : "blue"}">${r.quorum_cd === "qualificado_75" ? `<span data-tip-key="cd">75% CD</span> + <span data-tip-key="age">AGE</span>` : `<span data-tip-key="cd">Maioria Abs.</span> + <span data-tip-key="age">AGE</span>`}</span>`}
          </div>
          <div class="fm-panel-body">
            <h3 style="font-size:14.5px;margin-bottom:6px">${esc(r.title)}</h3>
            <p style="font-size:12.5px;color:#d6cfd5">${esc(r.summary)}</p>
            <p class="muted mt10"><b>Impacto:</b> ${esc(r.effects_desc)}</p>
            <div class="mt10">
              ${done ? "" : missing.length ? `<span class="tag-pill warn">Requer: ${missing.map(req => {
                if (req === "estudo_saf") return "Estudo Técnico SAF";
                const refObj = (DATA.catalog.reforms || []).find(x => x.id === req);
                return refObj ? refObj.title : req.replace(/_/g, " ");
              }).map(esc).join(", ")}</span>`
                : `<button class="fm-btn primary sm" ${pr ? "disabled" : ""} onclick="sendAction('propose_reform',{reform_id:'${r.id}'})">Protocolar Reforma</button>`}
            </div>
          </div>
        </div>`;
      }).join("")}
    </div>`;
}

// ==========================================================================
// 7. FINANÇAS — ORÇAMENTO ANUAL (NOV/DEZ -> CD) + MAPAS 2D CAMISA & ESTÁDIO
// ==========================================================================
function onDraftSlider(key, val) {
  if (!BUDGET_DRAFT_LOCAL) return;
  if (key === "__sales__") BUDGET_SALES_LOCAL = parseFloat(val) || 180;
  else BUDGET_DRAFT_LOCAL[key] = parseFloat(val) || 0;
  renderAll();
}
function onDraftTarget(compKey, val) {
  if (!BUDGET_TARGETS_LOCAL) BUDGET_TARGETS_LOCAL = {};
  BUDGET_TARGETS_LOCAL[compKey] = val;
  renderAll();
}
function evalLocalSportingTargets() {
  const base = DATA?.computed?.sporting_targets_preview || {};
  const optsMap = DATA?.catalog?.sporting_target_options || {};
  const contName = base.continental_name || "Sul-Americana";
  const coachProp = base.coach_proposed || { paulistao: "semi", brasileirao: "g6", copa_brasil: "quartas", continental: "oitavas" };
  const chosen = BUDGET_TARGETS_LOCAL || base.chosen || coachProp;
  const specs = [
    ["paulistao", optsMap.paulistao || []],
    ["brasileirao", optsMap.brasileirao || []],
    ["copa_brasil", optsMap.copa_brasil || []],
    ["continental", optsMap[contName] || []],
  ];
  const details = {};
  let grossCups = 0, tvPerf = 0, totalBicho = 0, gapSum = 0;
  for (const [k, opts] of specs) {
    if (!opts.length) continue;
    const cOpt = opts.find(o => o.id === coachProp[k]) || opts[1] || opts[0];
    const pOpt = opts.find(o => o.id === chosen[k]) || cOpt;
    const gap = Number(pOpt.tier || 0) - Number(cOpt.tier || 0);
    gapSum += gap;
    const gVal = k === "brasileirao" ? Number(pOpt.tv_perf_gross || 0) : Number(pOpt.gross || 0);
    if (k === "brasileirao") tvPerf += gVal;
    else grossCups += gVal;
    const bPct = Number(pOpt.bicho_pct || 0.25);
    const bVal = Math.round(gVal * bPct * 100) / 100;
    totalBicho += bVal;
    details[k] = {
      picked_id: pOpt.id,
      picked_label: pOpt.label,
      coach_id: cOpt.id,
      coach_label: cOpt.label,
      tier_gap: gap,
      gross: Math.round(gVal * 10) / 10,
      bicho_pct: Math.round(bPct * 100),
      bicho_cost: Math.round(bVal * 10) / 10,
      net: Math.round((gVal - bVal) * 10) / 10,
    };
  }
  let coachDelta = 2, caAdj = 4.0, posture = "Alinhado com a Comissão Técnica (realista)";
  if (gapSum <= -2) { coachDelta = 3; caAdj = 3.0; posture = "Conservador (prudência fiscal; menor receita projetada)"; }
  else if (gapSum === -1) { coachDelta = 2; caAdj = 2.0; posture = "Prudente (levemente abaixo da projeção da comissão)"; }
  else if (gapSum === 1) { coachDelta = -4; caAdj = -1.5; posture = "Ambicioso (+1 degrau acima do técnico — leve pressão)"; }
  else if (gapSum === 2) { coachDelta = -8; caAdj = -6.0; posture = "Forçado (+2 degraus — atrito com técnico e alerta no CA)"; }
  else if (gapSum >= 3) { coachDelta = Math.max(-16, -8 - (gapSum - 2) * 4); caAdj = Math.max(-18.0, -6.0 - (gapSum - 2) * 5.0); posture = `Superestimado (+${gapSum} degraus — forte atrito técnico e risco de rombo!)`; }
  return {
    continental_name: contName,
    details,
    gross_cups_mi: Math.round(grossCups * 10) / 10,
    tv_perf_gross_mi: Math.round(tvPerf * 10) / 10,
    expected_bicho_mi: Math.round(totalBicho * 10) / 10,
    net_total_mi: Math.round((grossCups + tvPerf - totalBicho) * 10) / 10,
    ambition_gap: gapSum,
    coach_satisfaction_delta: coachDelta,
    ca_credibility_adj: caAdj,
    posture_label: posture,
  };
}
function submitAnnualBudget() {
  if (!BUDGET_DRAFT_LOCAL) return;
  sendAction("submit_annual_budget", {
    areas: BUDGET_DRAFT_LOCAL,
    sales_target: BUDGET_SALES_LOCAL,
    sporting_targets: BUDGET_TARGETS_LOCAL || (DATA?.computed?.sporting_targets_preview?.chosen) || undefined,
  });
}
function setFinYear(yr) {
  FIN_YEAR = String(yr || "current");
  renderAll();
}
function submitBudgetSupplement() {
  const rubric = document.getElementById("suppl-rubric")?.value || "Contratações";
  const amt = parseFloat(document.getElementById("suppl-amount")?.value || "10") || 10;
  sendAction("supplement_budget_cash", { rubric_key: rubric, add_amount: amt });
}
function selectSpot(category, id) {
  SELECTED_SPOT = { category, id };
  renderAll();
}

function buildShirtSVG(spots) {
  const byId = Object.fromEntries(spots.map(s => [s.id, s]));
  const fillOf = (id) => byId[id]?.sponsor ? "#1e7c48" : "#8a5a10";
  const strokeOf = (id) => (SELECTED_SPOT && SELECTED_SPOT.category === "shirt" && SELECTED_SPOT.id === id) ? "#ffffff" : (byId[id]?.sponsor ? "#4ade80" : "#fbbf24");
  const txtOf = (id) => byId[id]?.sponsor ? `${byId[id].sponsor.slice(0, 11)} (${byId[id].end_year})` : "LIVRE";

  return `<svg viewBox="0 0 460 255" style="width:100%;max-width:460px;height:auto">
    <!-- FRENTE DA CAMISA TRICOLOR -->
    <text x="115" y="16" text-anchor="middle" fill="#9e969d" font-size="11" font-weight="700">FRENTE</text>
    <g transform="translate(20, 24)">
      <!-- Silhueta camisa frente -->
      <path d="M55,10 L135,10 L180,45 L162,82 L145,70 L145,205 L45,205 L45,70 L28,82 L10,45 Z" fill="#f3f1f3" stroke="#554d54" stroke-width="2"/>
      <!-- Listras horizontais icônicas do São Paulo -->
      <rect x="46" y="78" width="98" height="18" fill="#d91e2a"/>
      <rect x="46" y="102" width="98" height="18" fill="#111111"/>
      <!-- Gola -->
      <path d="M74,10 Q95,28 116,10" fill="none" stroke="#d91e2a" stroke-width="4"/>

      <!-- Omoplata -->
      <g class="svg-spot" onclick="selectSpot('shirt','omoplata')">
        <rect x="53" y="20" width="32" height="16" rx="3" fill="${fillOf('omoplata')}" stroke="${strokeOf('omoplata')}" stroke-width="1.5"/>
        <text x="69" y="31" text-anchor="middle" fill="#fff" font-size="7.5" class="svg-spot-label">OMOP.</text>
      </g>
      <!-- Material Esportivo -->
      <g class="svg-spot" onclick="selectSpot('shirt','fornecedor')">
        <rect x="108" y="20" width="32" height="16" rx="3" fill="${fillOf('fornecedor')}" stroke="${strokeOf('fornecedor')}" stroke-width="1.5"/>
        <text x="124" y="31" text-anchor="middle" fill="#fff" font-size="7.5" class="svg-spot-label">MAT.</text>
      </g>
      <!-- Mangas -->
      <g class="svg-spot" onclick="selectSpot('shirt','mangas')">
        <rect x="11" y="42" width="34" height="24" rx="3" fill="${fillOf('mangas')}" stroke="${strokeOf('mangas')}" stroke-width="1.5" stroke-dasharray="${byId.mangas?.sponsor ? "" : "3,2"}"/>
        <text x="28" y="56.5" text-anchor="middle" fill="#fff" font-size="6.8" class="svg-spot-label">MANGA</text>
      </g>
      <!-- Peito Máster -->
      <g class="svg-spot" onclick="selectSpot('shirt','master')">
        <rect x="52" y="128" width="86" height="34" rx="4" fill="${fillOf('master')}" stroke="${strokeOf('master')}" stroke-width="1.8"/>
        <text x="95" y="143" text-anchor="middle" fill="#fff" font-size="9" class="svg-spot-label">MÁSTER</text>
        <text x="95" y="155" text-anchor="middle" fill="#e2f7e8" font-size="7.5" class="svg-spot-label">${esc(txtOf('master'))}</text>
      </g>
    </g>

    <!-- COSTAS + CALÇÃO -->
    <text x="345" y="16" text-anchor="middle" fill="#9e969d" font-size="11" font-weight="700">COSTAS &amp; CALÇÃO</text>
    <g transform="translate(250, 24)">
      <path d="M55,10 L135,10 L180,45 L162,82 L145,70 L145,160 L45,160 L45,70 L28,82 L10,45 Z" fill="#f3f1f3" stroke="#554d54" stroke-width="2"/>
      <!-- Costas Superior -->
      <g class="svg-spot" onclick="selectSpot('shirt','costas_sup')">
        <rect x="54" y="26" width="82" height="26" rx="4" fill="${fillOf('costas_sup')}" stroke="${strokeOf('costas_sup')}" stroke-width="1.5"/>
        <text x="95" y="38" text-anchor="middle" fill="#fff" font-size="8" class="svg-spot-label">COSTAS SUP.</text>
        <text x="95" y="48" text-anchor="middle" fill="#e2f7e8" font-size="7" class="svg-spot-label">${esc(txtOf('costas_sup'))}</text>
      </g>
      <text x="95" y="102" text-anchor="middle" fill="#181518" font-size="38" font-weight="800" font-family="Barlow Condensed, sans-serif">10</text>
      <!-- Barra Traseira -->
      <g class="svg-spot" onclick="selectSpot('shirt','barra')">
        <rect x="54" y="126" width="82" height="24" rx="4" fill="${fillOf('barra')}" stroke="${strokeOf('barra')}" stroke-width="1.5" stroke-dasharray="${byId.barra?.sponsor ? "" : "3,2"}"/>
        <text x="95" y="137" text-anchor="middle" fill="#fff" font-size="8" class="svg-spot-label">BARRA TRAS.</text>
        <text x="95" y="147" text-anchor="middle" fill="#fff" font-size="7" class="svg-spot-label">${esc(txtOf('barra'))}</text>
      </g>
      <!-- Calção -->
      <path d="M52,168 L138,168 L146,214 L104,214 L95,194 L86,214 L44,214 Z" fill="#e6e2e6" stroke="#554d54" stroke-width="1.8"/>
      <g class="svg-spot" onclick="selectSpot('shirt','calcao')">
        <rect x="50" y="175" width="90" height="24" rx="3" fill="${fillOf('calcao')}" stroke="${strokeOf('calcao')}" stroke-width="1.5"/>
        <text x="95" y="185.5" text-anchor="middle" fill="#fff" font-size="7" class="svg-spot-label">CALÇÃO</text>
        <text x="95" y="195" text-anchor="middle" fill="#e2f7e8" font-size="6.8" class="svg-spot-label">${esc(txtOf('calcao'))}</text>
      </g>
    </g>
  </svg>`;
}

function buildStadiumSVG(spots) {
  const byId = Object.fromEntries(spots.map(s => [s.id, s]));
  const fillOf = (id) => byId[id]?.sponsor ? "#1e7c48" : "#8a5a10";
  const strokeOf = (id) => (SELECTED_SPOT && SELECTED_SPOT.category === "stadium" && SELECTED_SPOT.id === id) ? "#ffffff" : (byId[id]?.sponsor ? "#4ade80" : "#fbbf24");
  const shortBrand = (sp, maxLen) => {
    if (!sp || !sp.sponsor) return "LIVRE";
    const s = sp.sponsor.split("(")[0].trim();
    return s.length <= maxLen ? s : s.slice(0, maxLen - 1) + "…";
  };

  return `<svg viewBox="0 0 460 255" style="width:100%;max-width:460px;height:auto">
    <text x="230" y="15" text-anchor="middle" fill="#9e969d" font-size="11" font-weight="700">ESTÁDIO DO MORUMBIS — PLANTA AÉREA 2D</text>
    <g class="svg-spot" onclick="selectSpot('stadium','estacionamento')">
      <ellipse cx="230" cy="134" rx="206" ry="104" fill="#231f24" stroke="${strokeOf('estacionamento')}" stroke-width="2"/>
    </g>
    <g class="svg-spot" onclick="selectSpot('stadium','naming')">
      <ellipse cx="230" cy="134" rx="178" ry="86" fill="#322b33" stroke="${strokeOf('naming')}" stroke-width="2.5"/>
    </g>
    <ellipse cx="230" cy="134" rx="146" ry="67" fill="#201a20" stroke="#5b505c" stroke-width="1.5"/>
    <rect x="134" y="92" width="192" height="84" rx="4" fill="#1e5c32" stroke="#94e2ad" stroke-width="1.5"/>
    <line x1="230" y1="92" x2="230" y2="176" stroke="rgba(255,255,255,0.45)" stroke-width="1.2"/>
    <circle cx="230" cy="134" r="16" fill="none" stroke="rgba(255,255,255,0.45)" stroke-width="1.2"/>

    <g class="svg-spot" onclick="selectSpot('stadium','naming')">
      <rect x="148" y="42" width="164" height="22" rx="4" fill="${fillOf('naming')}" stroke="${strokeOf('naming')}" stroke-width="1.5"/>
      <text x="230" y="56" text-anchor="middle" fill="#fff" font-size="8.2" class="svg-spot-label">NAMING: ${esc(shortBrand(byId.naming, 13))}${byId.naming?.end_year ? ` (${byId.naming.end_year})` : ""}</text>
    </g>
    <g class="svg-spot" onclick="selectSpot('stadium','hospitalidade')">
      <rect x="42" y="114" width="80" height="40" rx="4" fill="${fillOf('hospitalidade')}" stroke="${strokeOf('hospitalidade')}" stroke-width="1.5" stroke-dasharray="${byId.hospitalidade?.sponsor ? "" : "3,2"}"/>
      <text x="82" y="131" text-anchor="middle" fill="#fff" font-size="7.6" class="svg-spot-label">TOUR &amp; LOUNGE</text>
      <text x="82" y="144" text-anchor="middle" fill="#fff" font-size="7.2" class="svg-spot-label">${byId.hospitalidade?.sponsor ? byId.hospitalidade.end_year : "LIVRE"}</text>
    </g>
    <g class="svg-spot" onclick="selectSpot('stadium','arena_shows')">
      <rect x="338" y="114" width="80" height="40" rx="4" fill="${fillOf('arena_shows')}" stroke="${strokeOf('arena_shows')}" stroke-width="1.5"/>
      <text x="378" y="131" text-anchor="middle" fill="#fff" font-size="7.6" class="svg-spot-label">PALCO SHOWS</text>
      <text x="378" y="144" text-anchor="middle" fill="#e2f7e8" font-size="7.2" class="svg-spot-label">${esc(shortBrand(byId.arena_shows, 12))}</text>
    </g>
    <g class="svg-spot" onclick="selectSpot('stadium','led')">
      <rect x="166" y="84" width="128" height="17" rx="3" fill="${fillOf('led')}" stroke="${strokeOf('led')}" stroke-width="1.5"/>
      <text x="230" y="95.5" text-anchor="middle" fill="#fff" font-size="7.6" class="svg-spot-label">PLACAS LED (${byId.led?.sponsor ? byId.led.end_year : "LIVRE"})</text>
    </g>
    <g class="svg-spot" onclick="selectSpot('stadium','camarotes')">
      <rect x="156" y="177" width="148" height="20" rx="4" fill="${fillOf('camarotes')}" stroke="${strokeOf('camarotes')}" stroke-width="1.5"/>
      <text x="230" y="190" text-anchor="middle" fill="#fff" font-size="7.8" class="svg-spot-label">CAMAROTES VIP (${byId.camarotes?.sponsor ? byId.camarotes.end_year : "LIVRE"})</text>
    </g>
    <g class="svg-spot" onclick="selectSpot('stadium','estacionamento')">
      <rect x="162" y="218" width="136" height="19" rx="4" fill="${fillOf('estacionamento')}" stroke="${strokeOf('estacionamento')}" stroke-width="1.5"/>
      <text x="230" y="230.5" text-anchor="middle" fill="#fff" font-size="7.6" class="svg-spot-label">ESTACIONAMENTO (${byId.estacionamento?.sponsor ? byId.estacionamento.end_year : "LIVRE"})</text>
    </g>
  </svg>`;
}

function setFinCompMode(m) { FIN_COMP_MODE = m; renderAll(); }
function setFinBudMode(m) { FIN_BUD_MODE = m; renderAll(); }

function buildDonutSVG(items, centerTop, centerSub) {
  const valid = items.filter(x => Number(x.value) > 0);
  const total = valid.reduce((a, b) => a + Number(b.value), 0) || 1;
  const r = 60, cx = 82, cy = 82, circ = 2 * Math.PI * r;
  let offset = 0;

  const segs = valid.map(it => {
    const frac = Number(it.value) / total;
    const len = frac * circ;
    const pct = (frac * 100).toFixed(1).replace(".", ",");
    const tipHtml = esc(`<div class='tt-title'>${esc(it.label)}</div><div><b>${fmtM(it.value)}</b> (${pct}% do total)</div>${it.note ? `<div class='tt-impact'>${esc(it.note)}</div>` : ""}`);
    const seg = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${it.color}" stroke-width="22"
      stroke-dasharray="${len.toFixed(2)} ${(circ - len).toFixed(2)}"
      stroke-dashoffset="${(-offset).toFixed(2)}"
      transform="rotate(-90 ${cx} ${cy})"
      class="svg-chart-pt" data-tip-html="${tipHtml}" />`;
    offset += len;
    return seg;
  }).join("");

  const legend = valid.map(it => {
    const pct = ((Number(it.value) / total) * 100).toFixed(1).replace(".", ",");
    const tipHtml = esc(`<div class='tt-title'>${esc(it.label)}</div><div><b>${fmtM(it.value)}</b> (${pct}%)</div>${it.note ? `<div class='tt-impact'>${esc(it.note)}</div>` : ""}`);
    return `<div class="donut-leg-row" data-tip-html="${tipHtml}">
      <span style="display:flex;align-items:center;gap:6px;min-width:0"><i class="leg-dot" style="background:${it.color}"></i><span style="overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(it.label)}</span></span>
      <span class="num" style="white-space:nowrap"><b>${fmtM(it.value)}</b> <span class="muted">(${pct}%)</span></span>
    </div>`;
  }).join("");

  return `<div class="donut-layout">
    <svg viewBox="0 0 164 164" style="width:164px;height:164px;display:block;margin:0 auto">
      <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="#221c22" stroke-width="22"/>
      ${segs}
      <text x="${cx}" y="${cy - 4}" text-anchor="middle" fill="#fff" font-size="13" font-weight="800">${esc(centerTop)}</text>
      <text x="${cx}" y="${cy + 12}" text-anchor="middle" fill="#9e969d" font-size="9.5" font-weight="600">${esc(centerSub)}</text>
    </svg>
    <div class="donut-legend">${legend || `<div class="muted">Sem movimentação acumulada ainda.</div>`}</div>
  </div>`;
}

function buildEvolutionChartSVG(history, fin, dserv) {
  const isProj = !history || history.length === 0;
  let pts = [];
  if (!isProj) {
    pts = history.slice(-10).map(h => ({
      label: h.month.slice(5) + "/" + h.month.slice(2, 4),
      dre: Number(h.dre_net || 0),
      cf: Number(h.cf_net || 0),
      cash: Number(h.cash || 0),
      ilc: Number(h.ilc || 0),
    }));
  } else {
    // Projeção ilustrativa de 6 meses antes do 1º fechamento mensal
    let simCash = Number(fin.cash || 32);
    const estDre = -14.5;
    const estCf = -16.0;
    for (let i = 1; i <= 6; i++) {
      simCash = Math.max(0, simCash + estCf + 12.0);
      pts.push({
        label: `M+${i}`,
        dre: estDre,
        cf: estCf,
        cash: Number(simCash.toFixed(1)),
        ilc: Number((Math.max(0.18, (simCash + Math.max(0, 120 - i * 12)) / 319)).toFixed(2)),
      });
    }
  }

  const W = 440, H = 176, padL = 38, padR = 14, padT = 16, padB = 26;
  const plotW = W - padL - padR, plotH = H - padT - padB;
  const allVals = pts.flatMap(p => [p.dre, p.cf, p.cash, 0]);
  const minV = Math.min(-30, Math.floor(Math.min(...allVals) / 10) * 10);
  const maxV = Math.max(50, Math.ceil(Math.max(...allVals) / 10) * 10);
  const yOf = v => padT + ((maxV - v) / Math.max(1, maxV - minV)) * plotH;
  const zeroY = yOf(0);
  const stepX = plotW / Math.max(1, pts.length);
  const barW = Math.min(14, Math.max(6, stepX * 0.24));

  const gridVals = [maxV, Math.round((maxV + minV) / 2), 0, minV].filter((v, i, a) => a.indexOf(v) === i);
  const gridSvg = gridVals.map(v => {
    const y = yOf(v);
    return `<line x1="${padL}" y1="${y.toFixed(1)}" x2="${W - padR}" y2="${y.toFixed(1)}" stroke="${v === 0 ? "rgba(255,255,255,0.28)" : "rgba(255,255,255,0.07)"}" stroke-dasharray="${v === 0 ? "" : "3,3"}"/>
      <text x="${padL - 5}" y="${(y + 3).toFixed(1)}" text-anchor="end" fill="#8f868e" font-size="9">${v}</text>`;
  }).join("");

  const barsSvg = pts.map((p, i) => {
    const cx = padL + stepX * (i + 0.5);
    const tipHtml = esc(`<div class='tt-title'>${isProj ? "Projeção " : "Mês "}${esc(p.label)}</div><div>DRE: <b>${fmtSignedM(p.dre)}</b> • Caixa (FC): <b>${fmtSignedM(p.cf)}</b></div><div class='tt-impact'>Saldo Caixa: <b>${fmtM(p.cash)}</b> • ILC: <b>${p.ilc.toFixed(2).replace(".", ",")}</b></div>`);
    const yDre = yOf(p.dre), hDre = Math.abs(zeroY - yDre);
    const yCf = yOf(p.cf), hCf = Math.abs(zeroY - yCf);
    return `<g data-tip-html="${tipHtml}" class="svg-chart-pt">
      <rect x="${(cx - barW - 1).toFixed(1)}" y="${Math.min(zeroY, yDre).toFixed(1)}" width="${barW.toFixed(1)}" height="${Math.max(2, hDre).toFixed(1)}" rx="2" fill="#4ea1f3" opacity="0.88"/>
      <rect x="${(cx + 1).toFixed(1)}" y="${Math.min(zeroY, yCf).toFixed(1)}" width="${barW.toFixed(1)}" height="${Math.max(2, hCf).toFixed(1)}" rx="2" fill="${p.cf >= 0 ? "#38c172" : "#d91e2a"}" opacity="0.88"/>
      <text x="${cx.toFixed(1)}" y="${H - 7}" text-anchor="middle" fill="#9e969d" font-size="9">${esc(p.label)}</text>
    </g>`;
  }).join("");

  const lineCoords = pts.map((p, i) => `${(padL + stepX * (i + 0.5)).toFixed(1)},${yOf(p.cash).toFixed(1)}`).join(" ");
  const dotsSvg = pts.map((p, i) => {
    const cx = padL + stepX * (i + 0.5), cy = yOf(p.cash);
    const tipHtml = esc(`<div class='tt-title'>Caixa em ${esc(p.label)}</div><div>Saldo em conta: <b>${fmtM(p.cash)}</b></div><div class='tt-impact'>ILC: <b>${p.ilc.toFixed(2).replace(".", ",")}</b> • DRE ${fmtSignedM(p.dre)} • FC ${fmtSignedM(p.cf)}</div>`);
    return `<circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="4" fill="#f5a623" stroke="#141114" stroke-width="1.5" class="svg-chart-pt" data-tip-html="${tipHtml}"/>`;
  }).join("");

  return `<div class="chart-wrap">
    <svg viewBox="0 0 ${W} ${H}" style="width:100%;height:auto;display:block">
      ${gridSvg}
      ${barsSvg}
      <polyline fill="none" stroke="#f5a623" stroke-width="2" points="${lineCoords}" opacity="0.92"/>
      ${dotsSvg}
    </svg>
    <div class="between" style="font-size:10.5px;color:var(--text-dim);flex-wrap:wrap;gap:6px">
      <div class="flex-row" style="gap:10px">
        <span><i class="leg-dot" style="background:#4ea1f3"></i> DRE Mensal</span>
        <span><i class="leg-dot" style="background:#38c172"></i>/<i class="leg-dot" style="background:#d91e2a"></i> Fluxo Caixa (FC)</span>
        <span><i class="leg-dot" style="background:#f5a623"></i> Saldo Caixa (linha)</span>
      </div>
      <span>${isProj ? "Projeção inicial (atualiza com dados reais a cada mês)" : `Histórico real (${pts.length} meses) • passe o mouse nos pontos`}</span>
    </div>
  </div>`;
}

function viewFinancas(sub) {
  const s = DATA.state, c = DATA.computed, fin = s.finance, b = c.budget_summary, eff = c.budget_effects, bw = fin.budget_window;
  const ilc = c.ilc, bal = c.balance_sheet, dre = c.dre_summary, pb = c.payroll_breakdown, rat = c.credit_rating;
  const dserv = c.debt_service, rc = c.commercial_rating;
  const activeTab = ["visao", "dividas", "glossario"].includes(sub) ? sub : "visao";

  // Cabeçalho estreito persistente (sempre visível acima das abas em todas as 3 subtelas!)
  const cashTone = fin.cash < 15 ? "bad" : fin.cash < 40 ? "warn" : "good";
  const cashLbl = fin.cash < 15 ? "Crítico" : fin.cash < 40 ? "Atenção" : "Confortável";
  const netDebtVal = c.net_debt != null ? c.net_debt : Math.round((dserv.total_saldo - fin.cash) * 10) / 10;
  const debtTone = netDebtVal > 920 ? "bad" : netDebtVal > 750 ? "warn" : "good";
  const kpiStrip = `<div class="fin-kpi-strip">
    <div class="fin-kpi-cell">
      <div>
        <div class="fin-kpi-lbl"><span class="fin-kpi-dot ${cashTone}"></span>${tip("Caixa Atual", "ativo_cp")}</div>
        <div class="fin-kpi-val num">${fmtM(fin.cash)}</div>
      </div>
      <span class="tag-pill ${cashTone}">${cashLbl}</span>
    </div>
    <div class="fin-kpi-cell">
      <div>
        <div class="fin-kpi-lbl"><span class="fin-kpi-dot ${ilc.tone}"></span>${tip("ILC (Liquidez Corrente)", "ilc")}</div>
        <div class="fin-kpi-val num">${ilc.ilc.toFixed(2).replace(".", ",")}</div>
      </div>
      <span class="tag-pill ${ilc.tone}" data-tip-key="crise_vs_saudavel">${ilc.crisis ? "Crise" : ilc.ilc >= 0.75 ? "Saudável" : "Apertada"}</span>
    </div>
    <div class="fin-kpi-cell">
      <div>
        <div class="fin-kpi-lbl"><span class="fin-kpi-dot ${debtTone}"></span>${tip("Dívida Líquida", "divida_liquida")}</div>
        <div class="fin-kpi-val num">${fmtM(netDebtVal)}</div>
      </div>
      <span class="tag-pill ${debtTone}" data-tip-key="servico_divida">${dserv.weighted_annual_rate_pct.toFixed(1).replace(".", ",")}% a.a.</span>
    </div>
    <div class="fin-kpi-cell">
      <div>
        <div class="fin-kpi-lbl"><span class="fin-kpi-dot ${rc.tone}"></span>${tip("Rating Comercial", "rc")}</div>
        <div class="fin-kpi-val num">RC ${rc.rc.toFixed(1).replace(".", ",")}</div>
      </div>
      <span class="tag-pill ${rc.tone}" data-tip-key="confianca">C ${rc.confianca.toFixed(0)} • R ${rc.relevancia.toFixed(0)}</span>
    </div>
  </div>`;

  // Barra de abas horizontal compacta (padrão Poderes & Diretoria) + resumo macro/rating
  const tabsBar = `<div class="fin-subtabs">
    <button class="fin-subtab ${activeTab === "visao" ? "active" : ""}" onclick="setSubTab('visao')">Visão Geral &amp; Fluxo</button>
    <button class="fin-subtab ${activeTab === "dividas" ? "active" : ""}" onclick="setSubTab('dividas')">Dívidas</button>
    <button class="fin-subtab ${activeTab === "glossario" ? "active" : ""}" onclick="setSubTab('glossario')">Glossário &amp; Regras</button>
    <div style="margin-left:auto;display:flex;align-items:center;gap:8px;font-size:11px;white-space:nowrap">
      <span class="tag-pill ${rat.tone}" data-tip-key="rating">Rating ${rat.grade}</span>
      <span class="muted">${tip(`Selic ${fin.macro.selic_anual.toFixed(2).replace(".", ",")}%`, "macro")} • ${tip(`Spread ${fin.macro.spread_risco_anual.toFixed(2).replace(".", ",")}%`, "spread")} • ${tip(`IPCA ${fin.macro.ipca_anual.toFixed(1).replace(".", ",")}%`, "ipca")}</span>
    </div>
  </div>`;

  const finHeader = `${kpiStrip}${tabsBar}`;

  // ========================================================================
  // ABA 3: GLOSSÁRIO & REGRAS FINANCEIRAS
  // ========================================================================
  if (activeTab === "glossario") {
    return `${finHeader}
      <div class="glossary-grid">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">1. Regime de Competência (DRE) × Fluxo de Caixa (FC)</span></div>
          <div class="fm-panel-body">
            <div class="gloss-item"><b>DRE (Demonstração do Resultado):</b> registra receitas e despesas no momento em que o fato econômico ocorre (ex.: venda parcelada de um jovem de Cotia entra integralmente como lucro contábil na DRE no ato da venda). Também inclui despesas <i>não-caixa</i> (amortização de atletas comprados e depreciação do MorumBIS/CTs).</div>
            <div class="gloss-item"><b>Fluxo de Caixa Livre (FC<sub>t</sub>):</b> mede apenas o dinheiro vivo que entra e sai da conta bancária no mês — incluindo entrada à vista de vendas, recebíveis, antecipações FIDC, folha paga, parcelas de compras e <b>Serviço da Dívida</b> (juros + amortização do principal).</div>
            <div class="gloss-formula">FC_t = (Recorrente + Prêmios + Vendas Vista + Recebíveis + FIDC) − (Folha + Operacional + Compras + Serviço Dívida)</div>
            <div class="gloss-item"><b>Por que o SPFC pode dar lucro na DRE e ficar sem caixa?</b> Porque amortizar o principal da dívida e pagar parcelas de compras antigas consome dinheiro vivo no caixa, enquanto vendas parceladas demoram 10–12 meses para cair na conta.</div>
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">2. Liquidez Corrente (ILC): Crise × Caixa Saudável</span></div>
          <div class="fm-panel-body">
            <div class="gloss-item"><b>Fórmula do ILC:</b> compara sua munição financeira de curto prazo contra suas dívidas imediatas.</div>
            <div class="gloss-formula">ILC = (Caixa + Recebíveis ≤ 12m) ÷ (Dívida Bancária Curto Prazo + Salários/Imagem Atrasados)</div>
            <div class="gloss-item"><span class="tag-pill bad">CRISE (&lt; 0,40)</span> Dispara alertas na imprensa, sobe o Spread bancário, pressiona a moral do elenco e derruba a <b>Confiança Geral (C)</b>.</div>
            <div class="gloss-item"><span class="tag-pill warn">APERTADA (0,40 – 0,74)</span> Faixa de atenção: qualquer tropeço ou eliminação precoce pode levar o clube à asfixia de caixa.</div>
            <div class="gloss-item"><span class="tag-pill good">CAIXA SAUDÁVEL (≥ 0,75)</span> Folga operacional para pagar em dia, reduzir Spread de crédito e maximizar o Rating Comercial.</div>
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">3. Balanço: Ativo Curto Prazo, Intangível e Passivos</span></div>
          <div class="fm-panel-body">
            <div class="gloss-item"><b>Ativo de Curto Prazo (Circulante):</b> Caixa disponível + Contas a Receber que vencem em até 12 meses.</div>
            <div class="gloss-item"><b>Ativo Intangível (Elenco):</b> valor pago na compra de atletas + luvas, amortizado mês a mês. <b>Made in Cotia = R$ 0 de custo contábil</b>, gerando ~88% de lucro na DRE ao vender (descontando 5% solidariedade e 7% intermediação).</div>
            <div class="gloss-item"><b>Passivo Imediato (Curto Prazo):</b> parcela da Cesta Bancária/FIDC vencendo em 12 meses + salários/imagem atrasados.</div>
            <div class="gloss-item"><b>Passivo de Longo Prazo (Não Circulante):</b> dívida bancária alongada, parcelamentos trabalhistas de médio prazo e dívida fiscal (PROFUT/PGFN em 120–240 meses).</div>
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">4. Rating, Cenário Macro, Spread e IPCA</span></div>
          <div class="fm-panel-body">
            <div class="gloss-item"><b>Cenário Macro (Selic):</b> define o CDI mensal (base dos juros da Cesta 1 Bancária) e corrige 80% da Selic na Cesta 3 Fiscal (ou 68% com TEF/SAF).</div>
            <div class="gloss-item"><b>Spread de Risco &amp; Rating (BBB+ a CCC):</b> sobretaxa dinâmica (4,0%–8,5% a.a.) somada ao CDI na Cesta Bancária. Atrasar salários ou fechar no vermelho piora o Rating e encarece os juros mensais e o deságio do FIDC (1,5%–2,2%/mês).</div>
            <div class="gloss-item"><b>IPCA:</b> corrige anualmente os contratos plurianuais da Camisa e do MorumBIS e indexa a Cesta 2 Operacional (+0,10%/mês).</div>
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">5. As 3 Cestas de Dívida, CNRD, Transfer Ban e CND</span></div>
          <div class="fm-panel-body">
            <div class="gloss-item"><b>Cesta 1 — Bancária &amp; FIDCs:</b> juros mais altos (CDI + Spread ≈ 19% a.a.). Estourar o caixa ativa <b>Retenção na Fonte</b> (bancos bloqueiam parte de TV/patrocínios). Renegocie no CA para alongar prazo e cortar spread.</div>
            <div class="gloss-item"><b>Cesta 2 — Operacional &amp; Trabalhista:</b> direitos de imagem, luvas, clubes e agentes. Acumular 3 meses de atraso ou 3 ações na CNRD gera <b>Transfer Ban FIFA</b> (bloqueia contratações no Mercado).</div>
            <div class="gloss-item"><b>Cesta 3 — Fiscal (PROFUT/PGFN):</b> juros mais baixos e prazo longo, mas atrasar 3 parcelas cancela a <b>CND</b>, aplica multa de 8%, corta R$ 1,4 mi/mês da Lei de Incentivo e pune Cotia (-2 OVR/POT).</div>
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">6. Rating Comercial (Confiança × Relevância) &amp; Estatuto</span></div>
          <div class="fm-panel-body">
            <div class="gloss-item"><b>Rating Comercial (RC):</b> cruza <b>Confiança Geral (C, peso 60%)</b> com <b>Relevância Nacional (R, peso 40%)</b>. Marca gigante sem credibilidade perde metade do valor de mercado!</div>
            <div class="gloss-formula">RC = C^0,60 × R^0,40  |  V_contrato = V_base × (RC/100)^1,15 × ε  |  λ_prop = 6 × (C/100)^1,2 × (0,30 + 0,70·R/100)</div>
            <div class="gloss-item"><b>Orçamento Anual (Arts. 129–132):</b> dotações travadas de Jan–Out; em Nov/Dez abre a janela para submeter a proposta ao CA e ao Conselho Deliberativo (260).</div>
            <div class="gloss-item"><b>Clube Social &amp; Armadilha das Quartas:</b> subir mensalidade dos sócios gera caixa mas derruba apoio no CD. Cair antes das Quartas da Copa do Brasil/Continental abre rombo orçamentário imediato.</div>
          </div>
        </div>
      </div>`;
  }

  // Faixas de alerta compartilhadas (compactas)
  const garnishPct = Math.round((fin.source_garnishment_pct || 0) * 100);
  const alertsHtml = `
    ${ilc.crisis ? `<div class="alert-strip"><div><b>CRISE DE LIQUIDEZ (${tip(`ILC ${ilc.ilc.toFixed(2).replace(".", ",")}`, "crise_vs_saudavel")} &lt; 0,40):</b> descompasso severo pressiona imprensa, eleva spread bancário, reduz a Confiança Geral e afeta o vestiário!</div><button class="fm-btn sm primary" onclick="deepLink('financas','dividas','dl-debt-baskets')">Gerir Dívida/FIDC</button></div>` : ""}
    ${fin.transfer_ban ? `<div class="alert-strip"><div><b>${tip("TRANSFER BAN NA FIFA / CNRD", "transfer_ban")}:</b> contratações bloqueadas (${fin.cnrd_cases} CNRD • ${fin.salary_delay_months}m atraso).</div><button class="fm-btn sm primary" onclick="sendAction('finance_op',{op:'settle_operacional'})">Quitar R$ 20 mi</button></div>` : ""}
    ${!fin.cnd_valid ? `<div class="alert-strip"><div><b>${tip("PERDA DA CND (PROFUT)", "cnd")}:</b> Lei de Incentivo bloqueada e penalidade de -2 OVR/POT em Cotia!</div><button class="fm-btn sm primary" onclick="sendAction('finance_op',{op:'regularize_fiscal'})">Regularizar (-R$ 15 mi)</button></div>` : ""}
    ${garnishPct > 0 ? `<div class="alert-strip warn"><div><b>RETENÇÃO NA FONTE (${garnishPct}%):</b> bancos bloqueiam receitas de TV/patrocínio até renegociação no CA.</div><button class="fm-btn sm" onclick="sendAction('finance_op',{op:'renegociar_bancos'})">Renegociar Bancos</button></div>` : ""}
    ${b.budget_hole > 0 ? `<div class="alert-strip warn"><div><b>ARMADILHA ORÇAMENTÁRIA (${b.year}):</b> eliminação precoce antes das Quartas abriu rombo estimado de <b>${fmtM(b.budget_hole)}</b> nas metas de premiação!</div></div>` : ""}
  `;

  // ========================================================================
  // ABA 2: DÍVIDAS, FIDC & COMERCIAL (3 CESTAS + RATING COMERCIAL + 2D)
  // ========================================================================
  if (activeTab === "dividas") {
    const db = fin.debt.bancaria, dop = fin.debt.operacional, dfis = fin.debt.fiscal;
    const bs1 = dserv.baskets.bancaria, bs2 = dserv.baskets.operacional, bs3 = dserv.baskets.fiscal;
    const socPct = Math.round((fin.social_fee_index || 1.0) * 100);
    const com = s.commercial;
    const allSpots = [
      ...com.shirt_spots.map(x => ({ ...x, category: "shirt", cat_label: "Camisa" })),
      ...com.stadium_spots.map(x => ({ ...x, category: "stadium", cat_label: "MorumBIS" })),
    ];
    const selSp = SELECTED_SPOT ? allSpots.find(x => x.category === SELECTED_SPOT.category && x.id === SELECTED_SPOT.id) : allSpots.find(x => !x.sponsor) || allSpots[0];

    const debtDonut = buildDonutSVG([
      { label: "1. Bancária & FIDCs", value: bs1.saldo, color: "#d91e2a", note: `Taxa ${bs1.taxa_anual_pct}% a.a. • Juros ${fmtM(bs1.juros_anual)}/ano` },
      { label: "2. Operacional & Trabalhista", value: bs2.saldo, color: "#f5a623", note: `Taxa ${bs2.taxa_anual_pct}% a.a. • Juros ${fmtM(bs2.juros_anual)}/ano` },
      { label: "3. Fiscal & PROFUT/PGFN", value: bs3.saldo, color: "#4ea1f3", note: `Taxa ${bs3.taxa_anual_pct}% a.a. • Juros ${fmtM(bs3.juros_anual)}/ano` },
    ], fmtM(dserv.total_saldo), "Dívida Bruta");

    return `${finHeader}${alertsHtml}
      <!-- Perfil Visual + Coerência do Serviço da Dívida -->
      <div class="fm-grid-2" style="margin-bottom:12px" data-dl="dl-debt-baskets">
        <div class="fm-panel">
          <div class="fm-panel-hdr">
            <span class="fm-panel-title">Perfil do Endividamento (3 Cestas)</span>
            <span class="muted">Passe o mouse nas fatias</span>
          </div>
          <div class="fm-panel-body">${debtDonut}</div>
        </div>
        <div class="fm-panel">
          <div class="fm-panel-hdr">
            <span class="fm-panel-title">${tip("Serviço Real da Dívida — Mensal × Anual", "servico_divida", true)}</span>
            <span class="tag-pill">${fmtM(dserv.servico_anual)}/ano</span>
          </div>
          <div class="fm-panel-body tight">
            <table class="fm-table">
              <thead><tr><th>Cesta</th><th>Taxa/mês</th><th>Efet./ano</th><th>Juros/mês</th><th>Juros/ano</th><th>Amort./mês</th></tr></thead>
              <tbody>
                <tr><td><b>1. Bancária/FIDC</b></td><td class="num">${bs1.taxa_mensal_pct.toFixed(2).replace(".", ",")}%</td><td class="num neg-val">${bs1.taxa_anual_pct.toFixed(1).replace(".", ",")}%</td><td class="num neg-val">${fmtM(bs1.juros_mensal)}</td><td class="num">${fmtM(bs1.juros_anual)}</td><td class="num">${fmtM(bs1.amort_mensal)}</td></tr>
                <tr><td><b>2. Operacional</b></td><td class="num">${bs2.taxa_mensal_pct.toFixed(2).replace(".", ",")}%</td><td class="num">${bs2.taxa_anual_pct.toFixed(1).replace(".", ",")}%</td><td class="num">${fmtM(bs2.juros_mensal)}</td><td class="num">${fmtM(bs2.juros_anual)}</td><td class="num">${fmtM(bs2.amort_mensal)}</td></tr>
                <tr><td><b>3. Fiscal/PROFUT</b></td><td class="num">${bs3.taxa_mensal_pct.toFixed(2).replace(".", ",")}%</td><td class="num">${bs3.taxa_anual_pct.toFixed(1).replace(".", ",")}%</td><td class="num">${fmtM(bs3.juros_mensal)}</td><td class="num">${fmtM(bs3.juros_anual)}</td><td class="num">${fmtM(bs3.amort_mensal)}</td></tr>
                <tr class="row-spfc"><td>Total (Juros DRE + Amort. Caixa)</td><td class="num">—</td><td class="num">${dserv.weighted_annual_rate_pct.toFixed(1).replace(".", ",")}%</td><td class="num">${fmtM(dserv.juros_mensal)}</td><td class="num">${fmtM(dserv.juros_anual)}</td><td class="num">${fmtM(dserv.amort_mensal)}</td></tr>
              </tbody>
            </table>
            <div style="padding:8px 10px" class="muted">Juros (<b>${fmtM(dserv.juros_anual)}/ano</b>) entram na DRE; Amortização (<b>${fmtM(dserv.amort_anual)}/ano</b>) reduz o saldo no Balanço e sai do Fluxo de Caixa.</div>
          </div>
        </div>
      </div>

      <!-- Cards Operacionais das 3 Cestas -->
      <div class="basket-grid">
        <div class="basket-card">
          <div>
            <div class="between"><b style="font-size:13px">1. Bancária &amp; FIDCs</b><span class="tag-pill bad" data-tip-key="passivo_imediato">Curto Prazo</span></div>
            <div class="kpi-big num" style="margin:6px 0 4px">${fmtM(db.saldo)}</div>
            <div class="muted" style="font-size:11.5px">${esc(db.desc)}</div>
            <div class="basket-meta mt10">
              <div><span class="muted">${tip("Juros J_t (CDI+Spread)", "spread")}</span><br><b class="num neg-val">${fmtM(bs1.juros_mensal)}/mês</b></div>
              <div><span class="muted">Vence ≤ 12m</span><br><b class="num">${Math.round((db.curto_prazo_pct || 0.70) * 100)}%</b> • Amort. ${fmtM(db.amort)}</div>
              <div><span class="muted">Retenção Fonte</span><br><b class="num ${garnishPct > 0 ? "neg-val" : "pos-val"}">${garnishPct}%</b></div>
              <div><span class="muted">${tip("Spread Risco", "spread")}</span><br><b class="num">${fin.macro.spread_risco_anual.toFixed(2).replace(".", ",")}% a.a.</b></div>
            </div>
          </div>
          <div class="flex-row">
            <button class="fm-btn primary sm" onclick="sendAction('finance_op',{op:'renegociar_bancos'})">Renegociar (CA)</button>
            <button class="fm-btn sm" onclick="sendAction('finance_op',{op:'emprestimo_emergencial'})">Giro +R$ 40 mi (CA)</button>
          </div>
        </div>

        <div class="basket-card oper">
          <div>
            <div class="between"><b style="font-size:13px">2. Operacional &amp; Trabalhista</b><span class="tag-pill ${fin.transfer_ban ? "bad" : fin.cnrd_cases > 0 ? "warn" : "good"}" data-tip-key="transfer_ban">${fin.transfer_ban ? "TRANSFER BAN" : `${fin.cnrd_cases} CNRD`}</span></div>
            <div class="kpi-big num" style="margin:6px 0 4px">${fmtM(dop.saldo)}</div>
            <div class="muted" style="font-size:11.5px">${esc(dop.desc)}</div>
            <div class="basket-meta mt10">
              <div><span class="muted">${tip("Correção (IPCA+0,1%)", "ipca")}</span><br><b class="num">${fmtM(bs2.juros_mensal)}/mês</b></div>
              <div><span class="muted">Amortização</span><br><b class="num">${fmtM(dop.amort)}/mês</b></div>
              <div><span class="muted">Imagem Atrasada</span><br><b class="num ${fin.salary_delay_months > 0 ? "neg-val" : "pos-val"}">${fin.salary_delay_months} mês(es)</b></div>
              <div><span class="muted">${tip("Status FIFA", "transfer_ban")}</span><br><b class="${fin.transfer_ban ? "neg-val" : "pos-val"}">${fin.transfer_ban ? "BLOQUEADO" : "Regular"}</b></div>
            </div>
          </div>
          <div class="flex-row">
            <button class="fm-btn primary sm" onclick="sendAction('finance_op',{op:'settle_operacional'})">Quitar R$ 20 mi (CNRD/Imagem)</button>
          </div>
        </div>

        <div class="basket-card fisc">
          <div>
            <div class="between"><b style="font-size:13px">3. Fiscal &amp; PROFUT/PGFN</b><span class="tag-pill ${fin.cnd_valid ? "good" : "bad"}" data-tip-key="cnd">${fin.cnd_valid ? "CND VÁLIDA" : "SEM CND"}</span></div>
            <div class="kpi-big num" style="margin:6px 0 4px">${fmtM(dfis.saldo)}</div>
            <div class="muted" style="font-size:11.5px">${esc(dfis.desc)}</div>
            <div class="basket-meta mt10">
              <div><span class="muted">${tip("Juros (80% Selic)", "macro")}</span><br><b class="num">${fmtM(bs3.juros_mensal)}/mês</b></div>
              <div><span class="muted">${tip("Longo Prazo", "passivo_lp")}</span><br><b class="num">${fmtM(dfis.amort)}/mês</b></div>
              <div><span class="muted">Atrasos PROFUT</span><br><b class="num ${fin.fiscal_missed_installments > 0 ? "neg-val" : "pos-val"}">${fin.fiscal_missed_installments} / 3</b></div>
              <div><span class="muted">${tip("Lei de Incentivo", "cnd")}</span><br><b class="${fin.cnd_valid ? "pos-val" : "neg-val"}">${fin.cnd_valid ? "+R$ 1,4 mi/mês" : "BLOQUEADA"}</b></div>
            </div>
          </div>
          <div class="flex-row">
            <button class="fm-btn primary sm" onclick="sendAction('finance_op',{op:'regularize_fiscal'})">Regularizar PROFUT (-R$ 15 mi)</button>
          </div>
        </div>
      </div>

      <!-- FIDC & Alavancas de Caixa -->
      <div class="fm-grid-2" style="margin-bottom:14px">
        <div class="fm-panel">
          <div class="fm-panel-hdr">
            <span class="fm-panel-title">${tip("Contas a Receber — Antecipação via FIDC", "fidc", true)}</span>
            <span class="muted">Deságio: 1,5% a 2,2%/mês</span>
          </div>
          <div class="fm-panel-body tight">
            ${c.fidc_previews.length ? `<table class="fm-table">
              <thead><tr><th>Recebível</th><th>Prazo</th><th>Nominal</th><th>Deságio FIDC</th><th>Líquido</th><th></th></tr></thead>
              <tbody>
                ${c.fidc_previews.map(r => `
                  <tr>
                    <td><b>${esc(r.desc)}</b></td>
                    <td class="num">${r.months}m</td>
                    <td class="num">${fmtM(r.nominal)}</td>
                    <td class="num neg-val">-${fmtM(r.discount)} <span class="muted">(${r.rate_monthly_pct.toFixed(2).replace(".", ",")}%/m)</span></td>
                    <td class="num pos-val"><b>${fmtM(r.net_cash)}</b></td>
                    <td><button class="fm-btn sm primary" onclick="sendAction('anticipate_fidc',{receivable_id:${r.id}})">Antecipar</button></td>
                  </tr>
                `).join("")}
              </tbody>
            </table>` : `<div style="padding:12px" class="muted">Nenhum recebível futuro disponível para antecipação.</div>`}
            ${fin.payables && fin.payables.length ? `<div class="acct-sec">Parcelas Futuras a Pagar (Compras &amp; Agentes)</div>
              <table class="fm-table">
                <thead><tr><th>Compromisso</th><th>Tipo</th><th>Parcela/mês</th><th>Meses</th><th>Saldo</th></tr></thead>
                <tbody>
                  ${fin.payables.map(p => `<tr><td>${esc(p.desc)}</td><td><span class="tag-pill">${p.kind === "comissao" ? "Agente" : "Compra"}</span></td><td class="num">${fmtM(p.monthly)}</td><td class="num">${p.months}m</td><td class="num"><b>${fmtM(p.monthly * p.months)}</b></td></tr>`).join("")}
                </tbody>
              </table>` : ""}
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Alavancas de Caixa &amp; Política do Clube Social</span></div>
          <div class="fm-panel-body">
            <div class="budget-row">
              <div class="between"><b>Amortização Extraordinária de Dívida</b><b class="num">${fmtM(fin.extra_debt_amort_monthly)}/mês</b></div>
              <div class="budget-controls">
                <input type="range" id="amort-rng" min="0" max="25" step="0.5" value="${fin.extra_debt_amort_monthly}" oninput="document.getElementById('amort-num').value=this.value" />
                <input type="number" id="amort-num" min="0" max="25" step="0.5" value="${fin.extra_debt_amort_monthly}" oninput="document.getElementById('amort-rng').value=this.value" />
                <button class="fm-btn primary sm" onclick="sendAction('set_extra_amort',{value:parseFloat(document.getElementById('amort-num').value)||0})">Aplicar</button>
              </div>
              <div class="muted" style="margin-top:4px">Abate a Cesta Bancária primeiro, reduzindo os juros compostos mensais.</div>
            </div>

            <div class="budget-row">
              <div class="between">
                <div><b>Taxa de Manutenção — Clube Social</b> <span class="tag-pill ${socPct > 100 ? "warn" : socPct < 100 ? "good" : ""}">${socPct}%</span></div>
                <span class="muted">Receita: ~${fmtM(fin.base.social * (fin.social_fee_index || 1.0))}/mês</span>
              </div>
              <div class="budget-effect">Subir a taxa melhora o caixa mas derruba Associados (-7) e gera oposição da ala Tradição no Conselho Deliberativo.</div>
              <div class="flex-row mt10">
                <button class="fm-btn sm" onclick="sendAction('adjust_social_fee',{delta:-0.1})">Reduzir (-10%)</button>
                <button class="fm-btn sm primary" onclick="sendAction('adjust_social_fee',{delta:0.1})">Aumentar (+10% • Risco CD)</button>
                <button class="fm-btn sm good" onclick="sendAction('finance_op',{op:'campanha_st'})">Campanha ST (-R$ 2 mi)</button>
              </div>
            </div>
          </div>
        </div>
      </div>`;
  }

  // ========================================================================
  // ABA 1 (PADRÃO): VISÃO GERAL & FLUXO
  // ========================================================================
  return viewFinancasVisao(finHeader, alertsHtml);
}

// ==========================================================================
// TELA DEDICADA: MARKETING & COMERCIAL (SEPARADA DE DÍVIDAS — ALPHA 10.0)
// ==========================================================================
function viewComercial(sub) {
  const s = DATA.state, c = DATA.computed;
  const rc = c.commercial_rating;
  const com = s.commercial;
  const stadiumLbl = typeof getStadiumDisplayName === "function" ? getStadiumDisplayName("São Paulo") : "Estádio";
  const allSpots = [
    ...com.shirt_spots.map(x => ({ ...x, category: "shirt", cat_label: "Camisa" })),
    ...com.stadium_spots.map(x => ({ ...x, category: "stadium", cat_label: stadiumLbl })),
  ];
  const selSp = SELECTED_SPOT ? allSpots.find(x => x.category === SELECTED_SPOT.category && x.id === SELECTED_SPOT.id) : allSpots.find(x => !x.sponsor) || allSpots[0];

  return `
      <!-- RATING COMERCIAL (CONFIANÇA × RELEVÂNCIA) -->
      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">${tip("Rating Comercial — Confiança Geral × Relevância Nacional", "rc", true)}</span>
          <span class="tag-pill ${rc.tone}">${esc(rc.tier_label)}</span>
        </div>
        <div class="fm-panel-body">
          <div class="rc-grid">
            <div>
              <div class="between" style="margin-bottom:5px"><b>${tip("Confiança Geral (Pilar C • peso 60%)", "confianca", true)}</b><b class="num" style="font-size:15px">${rc.confianca.toFixed(1).replace(".", ",")}/100</b></div>
              <div class="fm-bar" style="height:8px;margin-bottom:6px"><i class="${rc.confianca >= 72 ? "good" : rc.confianca >= 48 ? "blue" : ""}" style="width:${rc.confianca}%"></i></div>
              <div class="muted" style="font-size:11px;margin-bottom:8px">
                Alvo estrutural: <b>C ${Number(rc.target_confianca ?? rc.confianca).toFixed(1).replace(".", ",")}</b> (RC alvo ${Number(rc.target_rc ?? rc.rc).toFixed(1).replace(".", ",")}) •
                Teto de avanço: <b>+${Number(rc.monthly_trust_cap ?? 0.5).toFixed(2).replace(".", ",")}/mês</b> •
                Meses equilibrados: <b>${rc.consecutive_sound_months || 0}</b>
              </div>
              <div class="basket-meta">
                <div><span class="muted">Governança (30%)</span><br><b class="num">${rc.components.governanca}</b></div>
                <div><span class="muted">Financeiro/Dív. (42%)</span><br><b class="num">${rc.components.financeiro}</b></div>
                <div><span class="muted">Esportivo (15%)</span><br><b class="num">${rc.components.esportivo}</b></div>
                <div><span class="muted">Estabilidade (13%)</span><br><b class="num">${rc.components.institucional}</b></div>
              </div>
            </div>

            <div class="rc-score-ring">
              <div class="muted" style="font-size:10.5px;text-transform:uppercase;letter-spacing:0.06em">Rating Comercial (RC)</div>
              <div class="rc-big num" style="margin:4px 0">${rc.rc.toFixed(1).replace(".", ",")}</div>
              <div class="muted" style="font-size:11px">RC = C<sup>0,60</sup> × R<sup>0,40</sup></div>
              <div class="flex-row mt10" style="justify-content:center;gap:6px">
                <span class="tag-pill blue">Captura: ${rc.value_capture_pct.toFixed(0)}% do teto</span>
                <span class="tag-pill">λ: ${rc.lambda_cycle.toFixed(1).replace(".", ",")} prop./ciclo</span>
              </div>
            </div>

            <div>
              <div class="between" style="margin-bottom:5px"><b>${tip("Relevância Nacional (Pilar R • peso 40%)", "relevancia", true)}</b><b class="num" style="font-size:15px">${rc.relevancia.toFixed(1).replace(".", ",")}/100</b></div>
              <div class="fm-bar" style="height:8px;margin-bottom:8px"><i class="good" style="width:${rc.relevancia}%"></i></div>
              <div class="muted" style="font-size:11px;margin-bottom:6px">Comparativo de Monetização no Mercado Brasileiro:</div>
              <div class="bench-row">
                <div class="between"><span>Gestão Elite (R=82, C=85)</span><b class="num pos-val">RC ${rc.benchmarks.gestao_elite_rc.toFixed(1).replace(".", ",")}</b></div>
                <div class="fm-bar"><i class="good" style="width:${rc.benchmarks.gestao_elite_rc}%"></i></div>
              </div>
              <div class="bench-row">
                <div class="between"><span><b>São Paulo Atual</b> (R=${rc.relevancia.toFixed(0)}, C=${rc.confianca.toFixed(0)})</span><b class="num">RC ${rc.rc.toFixed(1).replace(".", ",")}</b></div>
                <div class="fm-bar"><i class="blue" style="width:${rc.rc}%"></i></div>
              </div>
              <div class="bench-row">
                <div class="between"><span>Marca em Crise (R=${rc.relevancia.toFixed(0)}, C=25)</span><b class="num neg-val">RC ${rc.benchmarks.crise_marca_rc.toFixed(1).replace(".", ",")}</b></div>
                <div class="fm-bar"><i style="width:${rc.benchmarks.crise_marca_rc}%"></i></div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- CAMISA & MORUMBIS 2D + PROPOSTAS -->
      ${com.next_home_alt_stadium > 0 ? `<div class="alert-strip warn"><div><b>CONFLITO SHOW × MANDO DE CAMPO:</b> ${com.next_home_alt_stadium} próximo(s) jogo(s) como mandante terão mando alternativo/capacidade reduzida (menor bilheteria e fator casa H = +1,2).</div></div>` : ""}
      <div class="com-visual-grid">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Camisa Tricolor 2D — Propriedades (${fmtM(c.commercial_totals.shirt)}/ano)</span><span class="tag-pill" data-tip-key="ipca">IPCA +${fin.macro.ipca_anual.toFixed(1).replace(".", ",")}%/ano</span></div>
          <div class="fm-panel-body">
            <div class="svg-2d-wrap">${buildShirtSVG(com.shirt_spots)}<div class="muted mt10">Verde = Vendido • Âmbar = Espaço Livre (valor varia conforme Rating Comercial RC)</div></div>
          </div>
        </div>
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Estádio MorumBIS 2D — Planta Aérea (${fmtM(c.commercial_totals.stadium)}/ano)</span></div>
          <div class="fm-panel-body">
            <div class="svg-2d-wrap">${buildStadiumSVG(com.stadium_spots)}<div class="muted mt10">Clique em qualquer setor para inspecionar prazo, teto de mercado e prospectar</div></div>
          </div>
        </div>
      </div>

      <div class="fm-grid-2 mt12">
        <div class="fm-panel">
          ${(() => {
            const pUsed = Number(com.monthly_prospections_used || 0);
            const pCap = Number(com.monthly_prospections_cap || 3);
            const pendPros = com.pending_prospections || [];
            const cdMap = com.spot_cooldowns || {};
            const _daysLeft = (iso) => {
              if (!iso) return 0;
              const d = Math.round((new Date(iso + "T00:00:00") - new Date(s.date + "T00:00:00")) / 86400000);
              return d > 0 ? d : 0;
            };
            const _spotBtn = (sp, stopProp, fullLbl) => {
              if (sp.sponsor) return "";
              const sk = `${sp.category}:${sp.id}`;
              const pp = pendPros.find(x => x.key === sk);
              if (pp) return `<button class="fm-btn sm" disabled>Em prospecção (${pp.days_left}d)</button>`;
              const cd = _daysLeft(cdMap[sk]);
              if (cd > 0) return `<button class="fm-btn sm" disabled title="Espera comercial após última abordagem">Aguarde ${cd}d</button>`;
              if (pUsed >= pCap) return `<button class="fm-btn sm" disabled title="Limite mensal atingido">Limite ${pUsed}/${pCap}</button>`;
              return `<button class="fm-btn sm primary" onclick="${stopProp ? "event.stopPropagation();" : ""}sendAction('prospect_commercial',{category:'${sp.category}',spot_id:'${sp.id}'})">${fullLbl ? "Prospectar Oferta" : "Prospectar"}</button>`;
            };
            return `
          <div class="fm-panel-hdr">
            <span class="fm-panel-title">Detalhes &amp; Prospecção de Propriedades</span>
            <span class="tag-pill ${pUsed >= pCap ? "warn" : "blue"}">Prospecções no mês: ${pUsed}/${pCap}</span>
          </div>
          <div class="fm-panel-body tight">
            ${selSp ? `<div style="padding:10px 12px;background:var(--bg-panel-deep);border-bottom:1px solid var(--border)">
              <div class="between">
                <div><span class="tag-pill">${selSp.cat_label}</span> <b style="margin-left:6px">${esc(selSp.label)}</b></div>
                ${selSp.sponsor ? `<span class="tag-pill good">VENDIDO até ${selSp.end_year}</span>` : `<span class="tag-pill warn">LIVRE</span>`}
              </div>
              <div class="between mt10">
                <span class="muted">${selSp.sponsor ? `Parceiro: <b>${esc(selSp.sponsor)}</b> • ${fmtM(selSp.annual_value)}/ano` : `Teto (RC 100): ${fmtM(selSp.base_val)} • Est. no RC atual (${rc.rc.toFixed(1)}): ~<b>${fmtM(selSp.base_val * Math.pow(rc.rc / 100, 1.15))}/ano</b> • Retorno em 3–6d`}</span>
                ${_spotBtn(selSp, false, true)}
              </div>
            </div>` : ""}
            <table class="fm-table">
              <thead><tr><th>Área</th><th>Propriedade</th><th>Parceiro</th><th>Valor/Ano</th><th>Prazo</th><th></th></tr></thead>
              <tbody>
                ${allSpots.map(sp => `
                  <tr onclick="selectSpot('${sp.category}','${sp.id}')" style="cursor:pointer" class="${selSp && selSp.id === sp.id && selSp.category === sp.category ? "row-spfc" : ""}">
                    <td class="muted">${sp.cat_label}</td>
                    <td><b>${esc(sp.label)}</b></td>
                    <td>${sp.sponsor ? esc(sp.sponsor) : `<span class="tag-pill warn">Livre</span>`}</td>
                    <td class="num"><b>${sp.sponsor ? fmtM(sp.annual_value) : "—"}</b></td>
                    <td class="num">${sp.end_year ? `até ${sp.end_year}` : "—"}</td>
                    <td>${_spotBtn(sp, true, false)}</td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>`;
          })()}
        </div>

        <div style="display:flex;flex-direction:column;gap:12px">
          <div class="fm-panel" data-dl="dl-commercial-offers">
            <div class="fm-panel-hdr"><span class="fm-panel-title">Propostas Comerciais Recebidas (${com.pending_offers.length})</span><span class="muted">λ = ${rc.lambda_cycle.toFixed(1).replace(".", ",")}/ciclo</span></div>
            <div class="fm-panel-body">
              ${com.pending_offers.length ? com.pending_offers.map(o => {
                const dl = o.days_left ?? 14;
                return `
                <div class="budget-row" data-dl="dl-com-offer-${o.id}">
                  <div class="between">
                    <div><b>${esc(o.brand)}</b> → ${esc(o.spot_label)} <span class="tag-pill ${dl <= 5 ? "bad" : "warn"}" style="margin-left:5px">Expira em ${dl}d</span></div>
                    <b class="num" style="color:var(--green)">${fmtM(o.annual_value)}/ano</b>
                  </div>
                  <div class="budget-effect">Prazo: ${o.years} ano(s) (até dez/${o.end_year}) • Total: <b>${fmtM(o.total_value)}</b> ${o.needs_cd ? "• Exige CA e CD (Art. 58 't'/'u')" : "• Alçada direta da Presidência"}</div>
                  <div class="flex-row mt10">
                    <button class="fm-btn good sm" onclick="sendAction('respond_commercial',{offer_id:${o.id},accept:true})">${o.needs_cd ? "Submeter ao CA & CD" : "Assinar Contrato"}</button>
                    <button class="fm-btn sm" onclick="sendAction('respond_commercial',{offer_id:${o.id},accept:false})">Recusar</button>
                  </div>
                </div>`;
              }).join("") : `<div class="muted">Nenhuma proposta pendente. Aumente a Confiança Geral (C) para atrair mais marcas ou clique em um espaço livre para prospectar.</div>`}
            </div>
          </div>

          <div class="fm-panel">
            <div class="fm-panel-hdr"><span class="fm-panel-title">Shows Realizados — ${esc(stadiumLbl)} (${s.season})</span></div>
            <div class="fm-panel-body">
              ${com.shows_history.length ? com.shows_history.map(sh => `
                <div class="factor-row"><span>${fmtDateBR(sh.date)} • <b>${esc(sh.act)}</b></span><b class="num f-pos">+${fmtM(sh.fee)}</b></div>
              `).join("") : `<div class="muted">Nenhum show extra realizado nesta temporada ainda.</div>`}
            </div>
          </div>
        </div>
      </div>`;
}

// ========================================================================
// ABA 1 (PADRÃO): VISÃO GERAL & FLUXO (EXERCÍCIOS + YoY + GRÁFICOS + DRE/BALANÇO + ORÇAMENTO CD)
// ========================================================================
function viewFinancasVisao(finHeader, alertsHtml) {
  const s = DATA.state, c = DATA.computed, fin = s.finance, b = c.budget_summary, eff = c.budget_effects, bw = fin.budget_window;
  const ilc = c.ilc, bal = c.balance_sheet, dre = c.dre_summary, pb = c.payroll_breakdown, rat = c.credit_rating;
  const dserv = c.debt_service, rc = c.commercial_rating;
  const finHistMap = fin.financial_history || {};
  const histYears = Object.keys(finHistMap).map(Number).filter(n => !Number.isNaN(n)).sort((a, b) => a - b);
  const validFinYear = (FIN_YEAR !== "current" && finHistMap[String(FIN_YEAR)]) ? String(FIN_YEAR) : "current";

  // Barra discreta de seleção de exercício fiscal (preserva layout v6)
  const yearSelectorBar = `<div class="fm-panel" style="margin-bottom:12px">
    <div class="fm-panel-body" style="padding:8px 12px">
      <div class="between" style="flex-wrap:wrap;gap:8px">
        <div class="flex-row" style="flex-wrap:wrap;gap:6px">
          <span class="muted" style="font-size:11.5px;font-weight:700;text-transform:uppercase">Exercício Fiscal:</span>
          <button class="fm-btn sm ${validFinYear === "current" ? "primary" : ""}" onclick="setFinYear('current')">${s.season} (Atual)</button>
          ${histYears.slice().reverse().map(y => `<button class="fm-btn sm ${validFinYear === String(y) ? "primary" : ""}" onclick="setFinYear('${y}')">${y} (Encerrado)</button>`).join("")}
        </div>
        <span class="muted" style="font-size:11px">Snapshots imutáveis salvos em 31/12 • Auditoria Plurianual &amp; YoY</span>
      </div>
    </div>
  </div>`;

  // Tabela Comparativo Plurianual (YoY) — combina snapshots imutáveis + exercício corrente ao vivo
  const liveKpi = c.financial_live_kpis || {
    cash: fin.cash, gross_debt: c.total_debt, net_debt: netDebtVal, ilc: ilc.ilc,
    annual_payroll: pb.total * 12, rc: rc.rc, rec_total: dre.rec_total,
    resultado_contabil: dre.resultado_contabil, cf_net: dre.cf_net,
  };
  const yoyRows = [
    ...histYears.map(y => ({ year: String(y), label: `${y}`, closed: true, k: finHistMap[String(y)].kpis })),
    { year: String(s.season), label: `${s.season} (YTD)`, closed: false, k: liveKpi },
  ];
  const yoyPanelHtml = yoyRows.length >= 2 ? `<div class="fm-panel" style="margin-bottom:12px">
    <div class="fm-panel-hdr">
      <span class="fm-panel-title">Comparativo Plurianual (YoY) — Evolução ao Longo do Mandato</span>
      <span class="muted">Variação contra o exercício imediatamente anterior</span>
    </div>
    <div class="fm-panel-body tight scroll-box">
      <table class="fm-table">
        <thead><tr><th>Exercício</th><th>Receita Total</th><th>Resultado DRE</th><th>Fluxo Caixa</th><th>Caixa 31/12</th><th>Dívida Líquida</th><th>Δ Dív. Líq. YoY</th><th data-tip-key="ilc">ILC</th><th>Folha Anual</th><th data-tip-key="rc">RC</th></tr></thead>
        <tbody>
          ${yoyRows.map((row, idx) => {
            const k = row.k || {};
            const prev = idx > 0 ? (yoyRows[idx - 1].k || null) : null;
            const dDebt = prev ? (Number(k.net_debt || 0) - Number(prev.net_debt || 0)) : null;
            const dRec = prev ? (Number(k.rec_total || 0) - Number(prev.rec_total || 0)) : null;
            return `<tr class="${!row.closed ? "row-spfc" : (validFinYear === row.year ? "row-spfc" : "")}" style="cursor:pointer" onclick="setFinYear('${row.closed ? row.year : "current"}')">
              <td><b>${esc(row.label)}</b> ${row.closed ? `<span class="tag-pill">Auditado</span>` : `<span class="tag-pill blue">Em curso</span>`}</td>
              <td class="num">${fmtM(k.rec_total || 0)}${dRec != null && row.closed ? ` <span class="${dRec >= 0 ? "pos-val" : "neg-val"}" style="font-size:10px">(${fmtSignedM(dRec)})</span>` : ""}</td>
              <td class="num ${(k.resultado_contabil || 0) >= 0 ? "pos-val" : "neg-val"}"><b>${fmtSignedM(k.resultado_contabil || 0)}</b></td>
              <td class="num ${(k.cf_net || 0) >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(k.cf_net || 0)}</td>
              <td class="num">${fmtM(k.cash || 0)}</td>
              <td class="num"><b>${fmtM(k.net_debt || 0)}</b></td>
              <td class="num ${dDebt == null ? "muted" : dDebt <= 0 ? "pos-val" : "neg-val"}">${dDebt == null ? "—" : fmtSignedM(dDebt)}</td>
              <td class="num"><span class="tag-pill ${(k.ilc || 0) < 0.4 ? "bad" : (k.ilc || 0) < 0.75 ? "warn" : "good"}">${Number(k.ilc || 0).toFixed(2).replace(".", ",")}</span></td>
              <td class="num">${fmtM(k.annual_payroll || 0)}</td>
              <td class="num"><b>${Number(k.rc || 0).toFixed(1).replace(".", ",")}</b></td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>
    </div>
  </div>` : "";

  // Se selecionou um exercício encerrado (snapshot imutável), exibe a auditoria completa daquele ano
  if (validFinYear !== "current") {
    const snap = finHistMap[validFinYear];
    const sk = snap.kpis || {};
    const sDre = snap.dre_summary || {};
    const sL = sDre.lines || {};
    const sCF = sDre.cf_lines || {};
    const sBal = snap.balance_sheet || {};
    const sAud = snap.audit || {};
    return `${finHeader}${yearSelectorBar}${yoyPanelHtml}
      <div class="alert-strip" style="border-left-color:var(--blue);background:rgba(78,161,243,0.08)">
        <div>
          <b>EXERCÍCIO ENCERRADO — AUDITORIA DE ${snap.year} (Fechamento ${esc(snap.closed_at || `${snap.year}-12-31`)}):</b>
          Snapshot contábil imutável • Auditoria: <b>${esc(sAud.auditoria || "—")}</b> • CF: <b>${esc(sAud.cf_parecer || "—")}</b> • CA: <b>${esc(sAud.ca_parecer || "—")}</b>.
        </div>
        <button class="fm-btn sm primary" onclick="setFinYear('current')">Voltar a ${s.season} (Atual)</button>
      </div>

      <div class="fm-grid-4" style="margin-bottom:12px">
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Caixa em 31/12/${snap.year}</div><div class="kpi-big num">${fmtM(sk.cash || 0)}</div><div class="muted">ILC: <b>${Number(sk.ilc || 0).toFixed(2).replace(".", ",")}</b></div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Dívida Líquida (${snap.year})</div><div class="kpi-big num">${fmtM(sk.net_debt || 0)}</div><div class="muted">Dívida Bruta: ${fmtM(sk.gross_debt || 0)}</div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Folha Anual (${snap.year})</div><div class="kpi-big num">${fmtM(sk.annual_payroll || 0)}</div><div class="muted">Rating Comercial: <b>RC ${Number(sk.rc || 0).toFixed(1).replace(".", ",")}</b></div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Resultado DRE / FC (${snap.year})</div><div class="kpi-big num ${(sk.resultado_contabil || 0) >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(sk.resultado_contabil || 0)}</div><div class="muted">Fluxo de Caixa: <b>${fmtSignedM(sk.cf_net || 0)}</b></div></div></div>
      </div>

      <div class="fm-grid-2">
        <div class="fm-panel">
          <div class="fm-panel-hdr">
            <span class="fm-panel-title">DRE Auditada — Exercício ${snap.year} (Competência)</span>
            <span class="tag-pill ${(sDre.resultado_contabil || 0) >= 0 ? "good" : "bad"}">${fmtSignedM(sDre.resultado_contabil || 0)}</span>
          </div>
          <div class="fm-panel-body tight">
            <div class="acct-sec">Receitas Recorrentes &amp; Não-Recorrentes</div>
            <div class="acct-row"><span>Direitos de TV (Fixa + Audiência + Performance)</span><span class="num">${fmtM((sL.tv_recorrente || 0) + (sL.tv_performance || 0))}</span></div>
            <div class="acct-row"><span>Matchday Líquido + Sócio Torcedor</span><span class="num">${fmtM((sL.matchday_liquido || 0) + (sL.socio_torcedor || 0))}</span></div>
            <div class="acct-row"><span>Patrocínios, Estádio, Social &amp; Incentivo</span><span class="num">${fmtM((sL.patrocinios_comercial || 0) + (sL.clube_social_rec || 0) + (sL.lei_incentivo || 0))}</span></div>
            <div class="acct-row"><span>Premiações + Shows + Lucro Venda Atletas</span><span class="num ${(sDre.rec_nao_recorrente || 0) >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(sDre.rec_nao_recorrente || 0)}</span></div>
            <div class="acct-row total"><span>Receita Total (${snap.year})</span><span class="num">${fmtM(sDre.rec_total || 0)}</span></div>

            <div class="acct-sec">Despesas Operacionais, Não-Caixa &amp; Juros</div>
            <div class="acct-row"><span>Folha (CLT + Enc. + Imagem + Bichos)</span><span class="num neg-val">-${fmtM(sDre.folha_total || 0)}</span></div>
            <div class="acct-row"><span>Operação Futebol, Cotia &amp; Intermediação</span><span class="num neg-val">-${fmtM((sL.operacao_futebol || 0) + (sL.cotia_base || 0) + (sL.intermediacao_comissoes || 0))}</span></div>
            <div class="acct-row"><span>Clube Social, Estádio &amp; Admin</span><span class="num neg-val">-${fmtM((sL.clube_social_desp || 0) + (sL.estadio_desp || 0) + (sL.admin_compliance || 0))}</span></div>
            <div class="acct-row total"><span>EBITDA Operacional</span><span class="num ${(sDre.ebitda || 0) >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(sDre.ebitda || 0)}</span></div>
            <div class="acct-row sub"><span>Amortização Elenco + Depreciação (Não-Caixa)</span><span class="num neg-val">-${fmtM(sDre.nao_caixa || 0)}</span></div>
            <div class="acct-row"><span>Resultado Financeiro (Juros + Deságio FIDC)</span><span class="num neg-val">${fmtSignedM(sDre.resultado_financeiro || 0)}</span></div>
            <div class="acct-row grand"><span>RESULTADO CONTÁBIL (${snap.year})</span><span class="num ${(sDre.resultado_contabil || 0) >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(sDre.resultado_contabil || 0)}</span></div>

            <div class="acct-sec">Fluxo de Caixa Livre (${snap.year})</div>
            <div class="acct-row"><span>Entradas em Caixa</span><span class="num pos-val">+${fmtM(sDre.cf_in || 0)}</span></div>
            <div class="acct-row"><span>Saídas (Folha + Oper. + Compras ${fmtM(sCF.saidas_parcelas_compras || 0)} + Dívida ${fmtM(sCF.saidas_servico_divida || 0)})</span><span class="num neg-val">-${fmtM(sDre.cf_out || 0)}</span></div>
            <div class="acct-row grand"><span>FLUXO DE CAIXA LIVRE (${snap.year})</span><span class="num ${(sDre.cf_net || 0) >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(sDre.cf_net || 0)}</span></div>
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr">
            <span class="fm-panel-title">Balanço Patrimonial — 31/12/${snap.year}</span>
            <span class="tag-pill ${(sBal.patrimonio_liquido || 0) >= 0 ? "good" : "bad"}">PL ${fmtSignedM(sBal.patrimonio_liquido || 0)}</span>
          </div>
          <div class="fm-panel-body tight">
            <div class="acct-sec">Ativo Circulante</div>
            <div class="acct-row"><span>Caixa e Equivalentes</span><span class="num">${fmtM(sBal.caixa || 0)}</span></div>
            <div class="acct-row"><span>Contas a Receber (≤ 12 meses)</span><span class="num">${fmtM(sBal.recebiveis_cp || 0)}</span></div>
            <div class="acct-row total"><span>Total Ativo Circulante</span><span class="num">${fmtM(sBal.ativo_circulante || 0)}</span></div>

            <div class="acct-sec">Ativo Não Circulante</div>
            <div class="acct-row"><span>Ativo Intangível — Elenco</span><span class="num">${fmtM(sBal.intangivel_elenco || 0)}</span></div>
            ${(sBal.imobilizado_itens || []).map(im => `<div class="acct-row sub"><span>${esc(im.label)}</span><span class="num">${fmtM(im.valor)}</span></div>`).join("")}
            <div class="acct-row total"><span>TOTAL DO ATIVO</span><span class="num">${fmtM(sBal.ativo_total || 0)}</span></div>

            <div class="acct-sec">Passivo Circulante &amp; Não Circulante</div>
            <div class="acct-row"><span>Cesta 1 — Bancária &amp; FIDCs (CP ${fmtM(sBal.bancaria_cp || 0)} / LP ${fmtM(sBal.bancaria_lp || 0)})</span><span class="num neg-val">${fmtM((sBal.bancaria_cp || 0) + (sBal.bancaria_lp || 0))}</span></div>
            <div class="acct-row"><span>Cesta 2 — Operacional, Trabalhista &amp; Agentes</span><span class="num">${fmtM(sBal.operacional || 0)}</span></div>
            <div class="acct-row"><span>Cesta 3 — Fiscal &amp; PROFUT (Longo Prazo)</span><span class="num">${fmtM(sBal.fiscal || 0)}</span></div>
            <div class="acct-row"><span>Parcelas Futuras de Compras &amp; Intermediação</span><span class="num">${fmtM(sBal.parcelas_pagar || 0)}</span></div>
            <div class="acct-row total"><span>TOTAL DO PASSIVO (CP ${fmtM(sBal.passivo_circulante || 0)} / LP ${fmtM(sBal.passivo_nao_circulante || 0)})</span><span class="num neg-val">${fmtM(sBal.passivo_total || 0)}</span></div>
            <div class="acct-row grand"><span>PATRIMÔNIO LÍQUIDO (31/12/${snap.year})</span><span class="num ${(sBal.patrimonio_liquido || 0) >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(sBal.patrimonio_liquido || 0)}</span></div>
          </div>
        </div>
      </div>`;
  }

  const L = dre.lines, CF = dre.cf_lines;
  const ilcPct = Math.min(100, Math.max(2, Math.round((ilc.ilc / 1.2) * 100)));
  const ilcColor = ilc.tone === "bad" ? "var(--red)" : ilc.tone === "warn" ? "var(--amber)" : "var(--green)";
  const stM = fin.socio_torcedor;
  const stRevM = ((stM.membros * stM.ticket) / 1_000_000).toFixed(1).replace(".", ",");
  const hist = (fin.monthly_history || []).slice().reverse();

  // Donut dinâmico: usa YTD real assim que há receita/despesa acumulada; em Jan usa orçamento aprovado (claro no subtítulo!)
  const hasYtd = dre.rec_total > 1.0 || dre.desp_operacional_caixa > 1.0;
  let compItems = [], compCenterTop = "", compCenterSub = "";
  if (FIN_COMP_MODE === "receitas") {
    if (hasYtd) {
      compItems = [
        { label: "Direitos de TV", value: L.tv_recorrente + L.tv_performance, color: "#4ea1f3" },
        { label: "Patrocínios & Estádio", value: L.patrocinios_comercial + L.shows_eventos, color: "#38c172" },
        { label: "Matchday & Sócio Torcedor", value: L.matchday_liquido + L.socio_torcedor, color: "#f5a623" },
        { label: "Clube Social & Incentivo", value: L.clube_social_rec + L.lei_incentivo, color: "#14b8a6" },
        { label: "Venda de Atletas (Lucro) & Prêmios", value: Math.max(0, L.venda_atletas_lucro) + L.premiacoes, color: "#d91e2a" },
      ];
      compCenterTop = fmtM(dre.rec_total);
      compCenterSub = "Receita YTD";
    } else {
      compItems = [
        { label: "Direitos de TV (Orç.)", value: fin.budget["Direitos de TV"], color: "#4ea1f3" },
        { label: "Venda de Atletas (Meta)", value: fin.budget["Venda de atletas"], color: "#d91e2a" },
        { label: "Patrocínios & Estádio", value: fin.budget["Patrocínios e licenciamento"] + fin.budget["Estádio e eventos"], color: "#38c172" },
        { label: "Bilheteria & ST", value: fin.budget["Bilheteria e sócio-torcedor"], color: "#f5a623" },
        { label: "Clube Social & Prêmios", value: fin.budget["Clube social"] + fin.budget["Premiações"], color: "#14b8a6" },
      ];
      compCenterTop = fmtM(b.rec_plan);
      compCenterSub = `Orç. ${b.year}`;
    }
  } else {
    if (hasYtd) {
      const jurosYtd = L.juros_bancarios + L.juros_operacionais + L.juros_fiscais + L.desagio_fidc;
      compItems = [
        { label: "Folha (CLT+Enc.+Imagem+Bicho)", value: dre.folha_total, color: "#d91e2a" },
        { label: "Operação Futebol & Cotia", value: L.operacao_futebol + L.cotia_base + L.intermediacao_comissoes, color: "#4ea1f3" },
        { label: "Clube Social, Estádio & Admin", value: L.clube_social_desp + L.estadio_desp + L.admin_compliance, color: "#f5a623" },
        { label: "Juros & Deságio FIDC", value: jurosYtd, color: "#e85d75" },
        { label: "Amortização & Depreciação", value: dre.nao_caixa, color: "#94a3b8" },
      ];
      compCenterTop = fmtM(dre.desp_operacional_caixa + dre.nao_caixa + jurosYtd);
      compCenterSub = "Despesa YTD";
    } else {
      compItems = [
        { label: "Folha do Futebol", value: fin.budget["Folha do futebol"], color: "#d91e2a" },
        { label: "CT/DM, Cotia & Compras", value: fin.budget["Operação do futebol"] + fin.budget["Categorias de base"] + fin.budget["Contratações"], color: "#4ea1f3" },
        { label: "Clube Social & Estádio", value: fin.budget["Clube social (custeio)"] + fin.budget["Estádio"], color: "#f5a623" },
        { label: "Financeiro (Juros)", value: fin.budget["Financeiro (juros)"], color: "#e85d75" },
        { label: "Administrativo & Mkt", value: fin.budget["Administrativo"], color: "#94a3b8" },
      ];
      compCenterTop = fmtM(b.exp_approved);
      compCenterSub = `Orç. ${b.year}`;
    }
  }

  // Bloco Orçamento Anual (CD): janela aberta Nov–Dez (com Metas Esportivas + Bicho) ou leitura + Suplementação Caixa Livre
  let budgetSectionHtml = "";
  if (bw.open && BUDGET_DRAFT_LOCAL) {
    const stEval = evalLocalSportingTargets();
    const stOpts = DATA.catalog.sporting_target_options || {};
    const contName = stEval.continental_name || "Sul-Americana";
    const baseRecNoPrizes = ["Patrocínios e licenciamento", "Bilheteria e sócio-torcedor", "Clube social", "Estádio e eventos"]
      .reduce((acc, k) => acc + Number(bw.draft[k] || 0), 0);
    const baseTvFixa = Math.max(155, Number(bw.draft["Direitos de TV"] || 195) - 38.0);
    const projRec = baseRecNoPrizes + baseTvFixa + stEval.tv_perf_gross_mi + stEval.gross_cups_mi + Number(BUDGET_SALES_LOCAL || 0);
    const projExp = DATA.catalog.budget_specs.reduce((acc, sp) => acc + Number(BUDGET_DRAFT_LOCAL[sp.key] || 0), 0)
      + Number(bw.draft["Financeiro (juros)"] || 125)
      + stEval.expected_bicho_mi;
    const projNet = projRec - projExp;
    const targetSpecs = [
      { key: "paulistao", label: "Paulistão", opts: stOpts.paulistao || [] },
      { key: "brasileirao", label: "Brasileirão Série A", opts: stOpts.brasileirao || [] },
      { key: "copa_brasil", label: "Copa do Brasil", opts: stOpts.copa_brasil || [] },
      { key: "continental", label: contName, opts: stOpts[contName] || [] },
    ];
    const gapTone = stEval.ambition_gap >= 2 ? "bad" : stEval.ambition_gap === 1 ? "warn" : "good";

    budgetSectionHtml = `
      <div class="fm-urgent-banner mt12" style="border-left-color:var(--green)" data-dl="dl-budget-window">
        <div class="tag" style="color:#86efac">Janela Orçamentária Anual Aberta — Arts. 129 a 132</div>
        <h3>Elaborar Proposta Orçamentária de ${bw.target_year} para o CA e Conselho Deliberativo</h3>
        <p>${esc(bw.last_note)}</p>
        <div class="between" style="background:rgba(0,0,0,0.35);padding:10px 12px;border-radius:4px;flex-wrap:wrap;gap:8px">
          <div class="flex-row" style="flex-wrap:wrap;gap:12px">
            <span>Receita Projetada: <b class="num">${fmtM(projRec)}</b></span>
            <span>Despesa + Bicho (${fmtM(stEval.expected_bicho_mi)}): <b class="num">${fmtM(projExp)}</b></span>
            <span>Resultado Previsto: <b class="num" style="color:${projNet >= 0 ? "var(--green)" : "#ff7b82"}">${fmtSignedM(projNet)}</b></span>
          </div>
          <button class="fm-btn primary" onclick="submitAnnualBudget()">Submeter Proposta ${bw.target_year} ao CA e CD (260)</button>
        </div>
      </div>

      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Negociação de Metas Esportivas (${bw.target_year}) com ${esc(s.football.coach.name)} &amp; Bicho (25%–40%)</span>
          <span class="tag-pill ${gapTone}">${esc(stEval.posture_label)}</span>
        </div>
        <div class="fm-panel-body">
          <div class="fm-grid-2" style="gap:10px;margin-bottom:10px">
            ${targetSpecs.map(ts => {
              const det = stEval.details[ts.key] || {};
              return `<div class="budget-row" style="margin:0">
                <div class="between" style="margin-bottom:5px">
                  <b>${esc(ts.label)}</b>
                  <span class="tag-pill blue" title="Expectativa realista proposta pela comissão técnica">Técnico: ${esc(det.coach_label || "—")}</span>
                </div>
                <select class="fm-input" style="width:100%" onchange="onDraftTarget('${ts.key}', this.value)">
                  ${ts.opts.map(o => `<option value="${o.id}" ${det.picked_id === o.id ? "selected" : ""}>${esc(o.label)} (Bruto ${fmtM(o.gross ?? o.tv_perf_gross)} • Bicho ${Math.round((o.bicho_pct || 0.25) * 100)}%)</option>`).join("")}
                </select>
                <div class="muted mt10" style="font-size:11px">Bruto <b>${fmtM(det.gross || 0)}</b> − Bicho (${det.bicho_pct || 25}%: <b class="neg-val">-${fmtM(det.bicho_cost || 0)}</b>) = Líquido <b class="pos-val">${fmtM(det.net || 0)}</b></div>
              </div>`;
            }).join("")}
          </div>
          <div class="between" style="padding:8px 10px;background:var(--bg-panel-deep);border-radius:4px;font-size:12px;flex-wrap:wrap;gap:8px">
            <span>Premiação Bruta Total: <b class="num">${fmtM(stEval.gross_cups_mi + stEval.tv_perf_gross_mi)}</b> • Bicho Elenco/Comissão: <b class="num neg-val">-${fmtM(stEval.expected_bicho_mi)}</b> • Impacto Líquido Caixa: <b class="num pos-val">+${fmtM(stEval.net_total_mi)}</b></span>
            <span>Atrito Técnico: <b class="num ${stEval.coach_satisfaction_delta >= 0 ? "pos-val" : "neg-val"}">${stEval.coach_satisfaction_delta >= 0 ? "+" : ""}${stEval.coach_satisfaction_delta} Satisfação</b> • Mérito CA: <b class="num ${stEval.ca_credibility_adj >= 0 ? "pos-val" : "neg-val"}">${stEval.ca_credibility_adj >= 0 ? "+" : ""}${stEval.ca_credibility_adj}</b></span>
          </div>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Definir Dotações Nominais para ${bw.target_year} (R$ milhões / ano)</span></div>
        <div class="fm-panel-body">
          ${DATA.catalog.budget_specs.map(sp => {
            const val = Number(BUDGET_DRAFT_LOCAL[sp.key] ?? sp.ref);
            const warnFolha = sp.key === "Folha do futebol" && val < eff.committed_payroll_yr;
            return `<div class="budget-row">
              <div class="budget-row-top">
                <div><b>${esc(sp.short)}</b> <span class="muted">(Vigente ${b.year}: ${fmtM(fin.budget[sp.key])})</span></div>
                <div>${warnFolha ? `<span class="tag-pill bad">Abaixo da folha comprometida (${fmtM(eff.committed_payroll_yr)})!</span>` : ""} <b class="num" style="margin-left:6px">${fmtM(val)}/ano</b></div>
              </div>
              <div class="budget-controls" style="grid-template-columns:1fr 96px">
                <input type="range" min="${sp.min}" max="${sp.max}" step="1" value="${val}" oninput="onDraftSlider('${sp.key}', this.value)" />
                <input type="number" min="${sp.min}" max="${sp.max}" step="1" value="${val}" onchange="onDraftSlider('${sp.key}', this.value)" />
              </div>
              <div class="budget-effect">${esc(sp.impact)}</div>
            </div>`;
          }).join("")}
          <div class="budget-row">
            <div class="budget-row-top"><div><b>Meta Orçamentária de Venda de Atletas (${bw.target_year})</b></div><b class="num">${fmtM(BUDGET_SALES_LOCAL)}/ano</b></div>
            <div class="budget-controls" style="grid-template-columns:1fr 96px">
              <input type="range" min="40" max="320" step="5" value="${BUDGET_SALES_LOCAL}" oninput="onDraftSlider('__sales__', this.value)" />
              <input type="number" min="40" max="320" step="5" value="${BUDGET_SALES_LOCAL}" onchange="onDraftSlider('__sales__', this.value)" />
            </div>
            <div class="budget-effect">Metas acima de R$ 260 mi/ano elevam a desconfiança técnica no CA e no Conselho Fiscal.</div>
          </div>
        </div>
      </div>`;
  } else {
    const canSupplement = fin.cash >= 40 && fin.salary_delay_months === 0;
    const maxSuppl = Math.max(5, Math.floor(fin.cash - 25));
    const supplementBarHtml = canSupplement ? `<div style="padding:10px 12px;border-top:1px solid var(--border);background:rgba(56,193,114,0.06)">
      <div class="between" style="flex-wrap:wrap;gap:8px">
        <div>
          <b style="color:var(--green)">Suplementação Orçamentária com Caixa Livre (Art. 131)</b>
          <div class="muted" style="font-size:11px">Caixa disponível (${fmtM(fin.cash)}) sem atrasos salariais permite destravar investimento direto em rubrica aprovada (mantendo reserva mínima de R$ 25 mi).</div>
        </div>
        <div class="flex-row" style="gap:6px;flex-wrap:wrap">
          <select id="suppl-rubric" class="fm-input" style="font-size:12px">
            <option value="Contratações">Contratações</option>
            <option value="Folha do futebol">Folha do futebol</option>
            <option value="Operação do futebol">Operação do futebol (CT/DM/Scout)</option>
            <option value="Categorias de base">Categorias de base (Cotia)</option>
            <option value="Estádio">Estádio (MorumBIS)</option>
          </select>
          <input id="suppl-amount" type="number" min="5" max="${maxSuppl}" step="5" value="${Math.min(20, maxSuppl)}" class="fm-input" style="width:82px;font-size:12px" />
          <button class="fm-btn sm good" onclick="submitBudgetSupplement()">Suplementar (R$ mi)</button>
        </div>
      </div>
    </div>` : "";

    budgetSectionHtml = `<div class="fm-panel mt12" data-dl="dl-budget-window">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Orçamento Anual ${b.year} — Aprovado pelo CD (🔒 Alterável em Nov/Dez)</span>
        <div class="chart-pill-toggle">
          <button class="${FIN_BUD_MODE === "areas" ? "active" : ""}" onclick="setFinBudMode('areas')">Dotações por Área</button>
          <button class="${FIN_BUD_MODE === "execucao" ? "active" : ""}" onclick="setFinBudMode('execucao')">Orçado × Realizado</button>
        </div>
      </div>
      ${FIN_BUD_MODE === "execucao" ? `<div class="fm-panel-body fm-grid-2">
        <table class="fm-table">
          <thead><tr><th>Receitas (${b.year})</th><th>Orçado</th><th>Realizado</th></tr></thead>
          <tbody>${b.rows_rev.map(r => `<tr><td>${esc(r.rubrica)}</td><td class="num">${fmtM(r.plan)}</td><td class="num"><b>${fmtM(r.real)}</b></td></tr>`).join("")}
          <tr class="row-spfc"><td>Total Receitas</td><td class="num">${fmtM(b.rec_plan)}</td><td class="num">${fmtM(b.rec_real)}</td></tr></tbody>
        </table>
        <table class="fm-table">
          <thead><tr><th>Despesas (${b.year})</th><th>Aprovado CD</th><th>Realizado</th></tr></thead>
          <tbody>${b.rows_exp.map(r => `<tr><td>${esc(r.rubrica)}</td><td class="num">${fmtM(r.approved)}</td><td class="num"><b>${fmtM(r.real)}</b></td></tr>`).join("")}
          <tr class="row-spfc"><td>Total Despesas</td><td class="num">${fmtM(b.exp_approved)}</td><td class="num">${fmtM(b.exp_real)}</td></tr></tbody>
        </table>
      </div>` : `<div class="fm-panel-body">
        <div class="muted" style="margin-bottom:8px">${esc(bw.last_note)}</div>
        <div class="fm-grid-2">
          ${eff.areas.map(a => {
            const pct = Math.min(100, Math.round(((a.allocated - a.min) / Math.max(1, a.max - a.min)) * 100));
            return `<div class="budget-row" style="margin-bottom:0">
              <div class="budget-row-top">
                <div><b>${esc(a.short)}</b></div>
                <div><span class="tag-pill ${a.tone}">${a.status}</span> <b class="num" style="margin-left:6px">${fmtM(a.allocated)}/ano</b></div>
              </div>
              <div class="fm-bar" style="height:6px;margin-top:6px"><i class="${a.tone === "good" ? "good" : a.tone === "warn" ? "warn" : a.tone === "blue" ? "blue" : ""}" style="width:${pct}%"></i></div>
              <div class="budget-effect" style="font-size:11px">${esc(a.effect_text)}</div>
            </div>`;
          }).join("")}
        </div>
      </div>`}
      ${supplementBarHtml}
    </div>`;
  }

  return `${finHeader}${yearSelectorBar}${alertsHtml}${yoyPanelHtml}
    <!-- GRÁFICOS INTERATIVOS -->
    <div class="fm-grid-2" style="margin-bottom:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Evolução Mensal — ${tip("DRE", "dre")} × ${tip("Fluxo de Caixa", "fc")} × Caixa</span>
          <span class="muted">Hover nos pontos</span>
        </div>
        <div class="fm-panel-body">${buildEvolutionChartSVG(fin.monthly_history, fin, dserv)}</div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Composição Financeira (${hasYtd ? "Realizado YTD" : `Orçamento ${b.year}`})</span>
          <div class="chart-pill-toggle">
            <button class="${FIN_COMP_MODE === "receitas" ? "active" : ""}" onclick="setFinCompMode('receitas')">Receitas</button>
            <button class="${FIN_COMP_MODE === "despesas" ? "active" : ""}" onclick="setFinCompMode('despesas')">Despesas</button>
          </div>
        </div>
        <div class="fm-panel-body">${buildDonutSVG(compItems, compCenterTop, compCenterSub)}</div>
      </div>
    </div>

    <!-- TERMÔMETRO ILC + FOLHA DECOMPOSTA -->
    <div class="fm-grid-2" style="margin-bottom:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">${tip("Termômetro de Liquidez Corrente (ILC)", "ilc", true)}</span>
          <span class="tag-pill ${ilc.tone}" data-tip-key="crise_vs_saudavel">${ilc.ilc.toFixed(2).replace(".", ",")} — ${esc(ilc.status)}</span>
        </div>
        <div class="fm-panel-body">
          <div class="ilc-gauge-wrap" style="margin-top:18px">
            <div class="ilc-gauge-fill" style="width:${ilcPct}%;background:${ilcColor}"></div>
            <div class="ilc-marker" style="left:33.3%" data-tip-key="crise_vs_saudavel"><span>0,40 Crise</span></div>
            <div class="ilc-marker" style="left:62.5%" data-tip-key="crise_vs_saudavel"><span>0,75 Saudável</span></div>
          </div>
          <div class="basket-meta mt10">
            <div><span class="muted">${tip("Ativo de Curto Prazo", "ativo_cp")}</span><br><b class="num">${fmtM(ilc.cash + ilc.receivables_12m)}</b> <span class="muted">(Cx ${fmtM(ilc.cash)} + Rec ${fmtM(ilc.receivables_12m)})</span></div>
            <div><span class="muted">${tip("Passivo Imediato", "passivo_imediato")}</span><br><b class="num">${fmtM(ilc.bank_short_term + ilc.delayed_salaries)}</b> <span class="muted">(Bco CP ${fmtM(ilc.bank_short_term)} + Atr ${fmtM(ilc.delayed_salaries)})</span></div>
          </div>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Decomposição da Folha Mensal &amp; Sócio Torcedor</span>
          <span class="tag-pill">${fmtM(pb.total)}/mês</span>
        </div>
        <div class="fm-panel-body">
          <div class="basket-meta">
            <div><span class="muted">CLT (60% contrato)</span><br><b class="num">${fmtM(pb.clt)}/mês</b></div>
            <div><span class="muted">Encargos CLT (~38%)</span><br><b class="num">${fmtM(pb.encargos)}/mês</b></div>
            <div><span class="muted">Direitos Imagem (40% PJ)</span><br><b class="num">${fmtM(pb.imagem)}/mês</b></div>
            <div><span class="muted">Sócio Torcedor (${stM.membros.toLocaleString("pt-BR")})</span><br><b class="num pos-val">+R$ ${stRevM} mi/mês</b></div>
          </div>
          <div class="muted mt10">Folha anual comprometida: <b>${fmtM(pb.total * 12)}/ano</b> • Atraso atual: <b>${fin.salary_delay_months} mês(es)</b> (em aberto: ${fmtM(fin.unpaid_salary_balance)}).</div>
        </div>
      </div>
    </div>

    <!-- DRE (COMPETÊNCIA) × BALANÇO PATRIMONIAL -->
    <div class="fm-grid-2">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">${tip(`DRE — Competência (${s.season} YTD)`, "dre", true)}</span>
          <span class="tag-pill ${dre.resultado_contabil >= 0 ? "good" : "bad"}">${fmtSignedM(dre.resultado_contabil)}</span>
        </div>
        <div class="fm-panel-body tight">
          <div class="acct-sec">Receitas Recorrentes &amp; Não-Recorrentes</div>
          <div class="acct-row"><span>Direitos de TV (Fixa + Audiência + Performance)</span><span class="num">${fmtM(L.tv_recorrente + L.tv_performance)}</span></div>
          <div class="acct-row"><span>Matchday Líquido (Bruto ${fmtM(L.matchday_bruto)}) + Sócio Torcedor</span><span class="num">${fmtM(L.matchday_liquido + L.socio_torcedor)}</span></div>
          <div class="acct-row"><span>Patrocínios, Estádio, Social &amp; Incentivo</span><span class="num">${fmtM(L.patrocinios_comercial + L.clube_social_rec + L.lei_incentivo)}</span></div>
          <div class="acct-row"><span>Premiações + Shows + ${tip("Lucro Venda Atletas", "intangivel")}</span><span class="num ${dre.rec_nao_recorrente >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(dre.rec_nao_recorrente)}</span></div>
          <div class="acct-row total"><span>Receita Total (DRE)</span><span class="num">${fmtM(dre.rec_total)}</span></div>

          <div class="acct-sec">Despesas Operacionais, Não-Caixa &amp; Juros</div>
          <div class="acct-row"><span>Folha (CLT + Enc. + Imagem + Bichos ${fmtM(L.bichos_premiacoes || 0)})</span><span class="num neg-val">-${fmtM(dre.folha_total)}</span></div>
          <div class="acct-row"><span>Operação Futebol, Cotia &amp; Intermediação</span><span class="num neg-val">-${fmtM(L.operacao_futebol + L.cotia_base + L.intermediacao_comissoes)}</span></div>
          <div class="acct-row"><span>Clube Social, Estádio &amp; Admin</span><span class="num neg-val">-${fmtM(L.clube_social_desp + L.estadio_desp + L.admin_compliance)}</span></div>
          <div class="acct-row total"><span>${tip("EBITDA Operacional", "ebitda")}</span><span class="num ${dre.ebitda >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(dre.ebitda)}</span></div>
          <div class="acct-row sub"><span>Amortização Elenco + Depreciação (Não-Caixa)</span><span class="num neg-val">-${fmtM(dre.nao_caixa)}</span></div>
          <div class="acct-row"><span>Resultado Financeiro (Juros + Deságio FIDC)</span><span class="num neg-val">${fmtSignedM(dre.resultado_financeiro)}</span></div>
          <div class="acct-row grand"><span>RESULTADO CONTÁBIL (DRE)</span><span class="num ${dre.resultado_contabil >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(dre.resultado_contabil)}</span></div>

          <div class="acct-sec">${tip("Confronto com Fluxo de Caixa Livre (FC_t)", "fc")}</div>
          <div class="acct-row"><span>Entradas em Caixa</span><span class="num pos-val">+${fmtM(dre.cf_in)}</span></div>
          <div class="acct-row"><span>Saídas (Folha + Oper. + Compras ${fmtM(CF.saidas_parcelas_compras)} + Dívida ${fmtM(CF.saidas_servico_divida)})</span><span class="num neg-val">-${fmtM(dre.cf_out)}</span></div>
          <div class="acct-row grand"><span>FLUXO DE CAIXA LIVRE (FC<sub>t</sub>)</span><span class="num ${dre.cf_net >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(dre.cf_net)}</span></div>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Balanço Patrimonial — Posição Atual</span>
          <span class="tag-pill ${bal.patrimonio_liquido >= 0 ? "good" : "bad"}">PL ${fmtSignedM(bal.patrimonio_liquido)}</span>
        </div>
        <div class="fm-panel-body tight">
          <div class="acct-sec">${tip("Ativo de Curto Prazo (Circulante)", "ativo_cp")}</div>
          <div class="acct-row"><span>Caixa e Equivalentes</span><span class="num">${fmtM(bal.caixa)}</span></div>
          <div class="acct-row"><span>Contas a Receber (≤ 12 meses)</span><span class="num">${fmtM(bal.recebiveis_cp)}</span></div>
          <div class="acct-row total"><span>Total Ativo Circulante</span><span class="num">${fmtM(bal.ativo_circulante)}</span></div>

          <div class="acct-sec">Ativo Não Circulante</div>
          <div class="acct-row"><span>${tip("Ativo Intangível — Elenco", "intangivel")}</span><span class="num">${fmtM(bal.intangivel_elenco)}</span></div>
          ${bal.imobilizado_itens.map(im => `<div class="acct-row sub"><span>${esc(im.label)}</span><span class="num">${fmtM(im.valor)}</span></div>`).join("")}
          <div class="acct-row total"><span>TOTAL DO ATIVO</span><span class="num">${fmtM(bal.ativo_total)}</span></div>

          <div class="acct-sec">${tip("Passivo Imediato", "passivo_imediato")} &amp; ${tip("Passivo de Longo Prazo", "passivo_lp")}</div>
          <div class="acct-row"><span>Cesta 1 — Bancária &amp; FIDCs (CP ${fmtM(bal.bancaria_cp)} / LP ${fmtM(bal.bancaria_lp)})</span><span class="num neg-val">${fmtM(bal.bancaria_cp + bal.bancaria_lp)}</span></div>
          <div class="acct-row"><span>Cesta 2 — Operacional, Trabalhista &amp; Agentes</span><span class="num">${fmtM(bal.operacional)}</span></div>
          <div class="acct-row"><span>Cesta 3 — Fiscal &amp; PROFUT (Longo Prazo)</span><span class="num">${fmtM(bal.fiscal)}</span></div>
          <div class="acct-row"><span>Parcelas Futuras de Compras &amp; Intermediação</span><span class="num">${fmtM(bal.parcelas_pagar)}</span></div>
          <div class="acct-row total"><span>TOTAL DO PASSIVO (CP ${fmtM(bal.passivo_circulante)} / LP ${fmtM(bal.passivo_nao_circulante)})</span><span class="num neg-val">${fmtM(bal.passivo_total)}</span></div>
          <div class="acct-row grand"><span>PATRIMÔNIO LÍQUIDO (ATIVO − PASSIVO)</span><span class="num ${bal.patrimonio_liquido >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(bal.patrimonio_liquido)}</span></div>
        </div>
      </div>
    </div>

    ${hist.length ? `<div class="fm-panel mt12">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Histórico Mensal — DRE × Fluxo de Caixa (FC<sub>t</sub>) × ILC</span></div>
      <div class="fm-panel-body tight"><table class="fm-table">
        <thead><tr><th>Mês</th><th>DRE Rec.</th><th>DRE Desp.</th><th>Res. DRE</th><th>Caixa Entr.</th><th>Caixa Saíd.</th><th>Fluxo FC<sub>t</sub></th><th>Caixa Fim</th><th>Dívida</th><th data-tip-key="ilc">ILC</th></tr></thead>
        <tbody>${hist.map(h => `<tr>
          <td><b>${esc(h.month)}</b></td><td class="num">${fmtM(h.dre_rev)}</td><td class="num">${fmtM(h.dre_exp)}</td>
          <td class="num ${h.dre_net >= 0 ? "pos-val" : "neg-val"}"><b>${fmtSignedM(h.dre_net)}</b></td>
          <td class="num">${fmtM(h.cf_in)}</td><td class="num">${fmtM(h.cf_out)}</td>
          <td class="num ${h.cf_net >= 0 ? "pos-val" : "neg-val"}"><b>${fmtSignedM(h.cf_net)}</b></td>
          <td class="num">${fmtM(h.cash)}</td><td class="num">${fmtM(h.debt)}</td>
          <td class="num"><span class="tag-pill ${h.ilc < 0.4 ? "bad" : h.ilc < 0.75 ? "warn" : "good"}">${Number(h.ilc).toFixed(2).replace(".", ",")}</span></td>
        </tr>`).join("")}</tbody>
      </table></div>
    </div>` : ""}

    ${budgetSectionHtml}
  `;
}

// ==========================================================================
// 7B. INFRAESTRUTURA DO CLUBE (MORUMBIS, CT BARRA FUNDA, CFA COTIA & OBRAS)
// ==========================================================================
function viewInfraestrutura(sub) {
  const s = DATA.state, c = DATA.computed;
  const infra = s.infrastructure || { assets: {}, active_projects: [], completed_projects: [] };
  const eff = c.infra_effects || {};
  const projs = c.infra_projects_status || [];
  const aMor = infra.assets.morumbis || {};
  const aCt = infra.assets.ct_barra_funda || {};
  const aCot = infra.assets.cfa_cotia || {};
  const activeProjs = infra.active_projects || [];

  const prioEntries = Object.values(infra.priority_assets || {});
  const prioBanner = prioEntries.length ? `<div class="fm-panel" style="margin-bottom:12px;border-color:rgba(56,193,114,0.45)">
    <div class="fm-panel-hdr" style="background:rgba(56,193,114,0.08)">
      <span class="fm-panel-title">★ Pauta Prioritária do Conselho (${prioEntries.length})</span>
      <span class="tag-pill good">Efeito Ativo</span>
    </div>
    <div class="fm-panel-body">
      ${prioEntries.map(pr => `<div class="between" style="padding:4px 0">
        <span><b>${esc(pr.asset === "morumbis" ? (typeof getStadiumDisplayName === "function" ? getStadiumDisplayName("São Paulo") : "Estádio") : pr.asset)}</b> — ${esc(pr.label || "Prioridade")}</span>
        <span class="tag-pill good">-${pr.cost_discount_pct || 10}% custo • -${pr.time_discount_months || 1} mês em obras</span>
      </div>`).join("")}
    </div>
  </div>` : "";

  const activeBanner = prioBanner + (activeProjs.length ? `<div class="fm-panel" style="margin-bottom:12px">
    <div class="fm-panel-hdr"><span class="fm-panel-title">Obras em Execução (${activeProjs.length})</span><span class="tag-pill warn">Em Andamento</span></div>
    <div class="fm-panel-body">
      ${activeProjs.map(ap => {
        const pct = Math.min(100, Math.round(((ap.total_months - ap.months_left) / Math.max(1, ap.total_months)) * 100));
        return `<div class="budget-row">
          <div class="between">
            <b>${esc(ap.title)}</b>
            <span><b class="num">${ap.months_left}</b> mês(es) restantes • Parcela: <b class="num">${fmtM(ap.monthly_payment)}/mês</b></span>
          </div>
          <div class="fm-bar" style="height:8px;margin-top:6px"><i class="blue" style="width:${Math.max(8, pct)}%"></i></div>
        </div>`;
      }).join("")}
    </div>
  </div>` : "");

  if (sub === "obras") {
    const tierLbl = { pontual: ["blue", "Reforma Pontual"], media: ["good", "Modernização"], estrutural: ["warn", "Estrutural"], megaobra: ["bad", "MEGAOBRA (Alta Barreira)"] };
    const quorumLbl = { simples: "CD Maioria Simples", absoluta: "CD Maioria Absoluta (131)", dois_tercos: "CD 2/3 (174)" };
    return `${activeBanner}
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Catálogo de Reformas, Expansões &amp; Megaobras</span>
          <span class="muted">Caixa: <b>${fmtM(s.finance.cash)}</b> • ILC: <b>${c.ilc.ilc.toFixed(2).replace(".", ",")}</b> • Dívida Líq.: <b>${fmtM(c.net_debt)}</b> • Gov: <b>${s.metrics.governanca}/100</b></span>
        </div>
        <div class="fm-panel-body">
          <div class="infra-proj-grid">
            ${projs.map(p => {
              const tb = tierLbl[p.tier] || ["", p.tier];
              const gates = [];
              if (p.can_self_fund) {
                gates.push({ ok: true, txt: "Caixa Livre Suficiente (Autofinanciável)" });
              } else {
                gates.push({ ok: s.finance.cash >= p.upfront, txt: `Entrada ${fmtM(p.upfront)}` });
                gates.push({ ok: c.ilc.ilc >= p.min_ilc, txt: `ILC ≥ ${p.min_ilc.toFixed(2).replace(".", ",")}` });
              }
              gates.push({ ok: s.metrics.governanca >= p.min_gov || p.can_self_fund, txt: `Gov ≥ ${p.min_gov}` });
              if (p.max_net_debt != null && !p.can_self_fund) {
                const lim = p.max_net_debt + (s.statute.modelo_saf === "saf_49" ? 150 : 0);
                gates.push({ ok: c.net_debt <= lim, txt: `Dív.Líq ≤ ${fmtM(lim)}` });
              }
              if (p.requires_ca) gates.push({ ok: true, txt: "Aval do CA" });
              if (p.requires_cd_quorum) gates.push({ ok: true, txt: quorumLbl[p.requires_cd_quorum] || "CD" });
              if (p.requires_age) gates.push({ ok: true, txt: "Ratificação AGE" });

              return `<div class="infra-proj-card ${p.tier === "megaobra" ? "megaobra" : ""}">
                <div>
                  <div class="between" style="gap:6px;margin-bottom:4px">
                    <span class="tag-pill ${tb[0]}">${tb[1]}</span>
                    <b class="num">${fmtM(p.cost)} • ${p.months}m</b>
                  </div>
                  <div style="font-size:14px;font-weight:800;color:#fff;margin-bottom:4px">${esc(p.title)}</div>
                  <div style="font-size:12px;color:#cfc7ce;margin-bottom:6px">${esc(p.summary)}</div>
                  <div class="budget-effect" style="margin-bottom:6px"><b>Impacto:</b> ${esc(p.effects_desc)}</div>
                  <div>${gates.map(g => `<span class="gate-pill ${g.ok ? "ok" : "blocked"}">${g.ok ? "✓" : "✕"} ${esc(g.txt)}</span>`).join("")}</div>
                </div>
                <div class="between mt10" style="padding-top:8px;border-top:1px solid var(--border-subtle);flex-wrap:wrap;gap:6px">
                  <span class="muted" style="font-size:11px">${p.can_self_fund ? `À vista c/ caixa livre (${fmtM(p.cost)}) ou financiado ${fmtM(p.financed)}` : `Financiado: ${fmtM(p.financed)} (${fmtM(p.monthly_installment)}/mês)`}</span>
                  <div class="flex-row" style="gap:6px">
                    ${p.completed ? `<span class="tag-pill good">CONCLUÍDA</span>`
                      : p.in_progress ? `<span class="tag-pill warn">EM OBRA</span>`
                      : `${p.can_self_fund && p.eligible ? `<button class="fm-btn sm good" onclick="sendAction('start_infra_project',{project_id:'${p.id}',use_free_cash:true})">Executar c/ Caixa Livre</button>` : ""}
                        <button class="fm-btn sm ${p.eligible ? "primary" : ""}" ${p.eligible ? "" : "disabled"} title="${esc((p.reasons || []).join(" | "))}" onclick="sendAction('start_infra_project',{project_id:'${p.id}',use_free_cash:false})">${p.eligible ? "Submeter Projeto →" : "Bloqueado"}</button>`}
                  </div>
                </div>
              </div>`;
            }).join("")}
          </div>
        </div>
      </div>`;
  }

  const renderAssetCard = (a, cls, impactsHtml, maintCost) => `
    <div class="infra-asset-card ${cls}">
      <div>
        <div class="between" style="margin-bottom:4px">
          <b style="font-size:15px">${esc(a.name)}</b>
          <span class="tag-pill blue">Nível ${a.level}/${a.max_level || 5}</span>
        </div>
        <div class="muted" style="font-size:11.5px;margin-bottom:10px">${esc(a.subtitle)}</div>
        <div class="factor-row"><span>Conservação</span><b class="num" style="color:${a.condition < 60 ? "#ff8a90" : "var(--green)"}">${Math.round(a.condition)}%</b></div>
        <div class="fm-bar" style="height:6px;margin-bottom:8px"><i class="${a.condition >= 75 ? "good" : a.condition >= 55 ? "warn" : ""}" style="width:${a.condition}%"></i></div>
        <div class="factor-row"><span>Nível Tecnológico</span><b class="num">${Math.round(a.tech_level)}/100</b></div>
        <div class="fm-bar" style="height:6px;margin-bottom:8px"><i class="blue" style="width:${a.tech_level}%"></i></div>
        ${a.capacity ? `<div class="factor-row"><span>Capacidade Oficial</span><b class="num">${Number(a.capacity).toLocaleString("pt-BR")} lugares</b></div>` : ""}
        <div class="factor-row"><span>Manutenção Mensal</span><b class="num">${fmtM(a.monthly_maint)}/mês</b></div>
        <div class="basket-meta mt10">${impactsHtml}</div>
      </div>
      <div class="between" style="padding-top:8px;border-top:1px solid var(--border-subtle)">
        <button class="fm-btn sm" onclick="sendAction('maintain_infra',{asset_id:'${a.id}'})">Manutenção (-${fmtM(maintCost)})</button>
        <button class="fm-btn sm primary" onclick="setSubTab('obras')">Ver Obras →</button>
      </div>
    </div>
  `;

  return `${activeBanner}
    <div class="infra-asset-grid">
      ${renderAssetCard(
        aMor, "",
        `<div><span class="muted">Ticket / Matchday</span><br><b class="num">${Math.round((eff.ticket_price_mult || 1) * 100)}%</b></div>
         <div><span class="muted">Shows / Naming</span><br><b class="num">${Math.round((eff.show_value_mult || 1) * 100)}%</b></div>
         <div><span class="muted">Gramado Atual</span><br><b class="num">${s.football.pitch_condition || 88}%</b></div>
         <div><span class="muted">Resist. Gramado</span><br><b class="num">${eff.pitch_resilience || 1.0}×</b></div>`,
        4.5
      )}
      ${renderAssetCard(
        aCt, "ct",
        `<div><span class="muted">Mod. Lesões CT</span><br><b class="num ${(eff.ct_injury_pct_change || 0) <= 0 ? "pos-val" : "neg-val"}">${(eff.ct_injury_pct_change || 0) > 0 ? "+" : ""}${eff.ct_injury_pct_change || 0}%</b></div>
         <div><span class="muted">Recup. Física</span><br><b class="num">${(eff.ct_recovery_bonus || 0) >= 0 ? "+" : ""}${eff.ct_recovery_bonus || 0} pts</b></div>
         <div><span class="muted">Ganho Tático CT</span><br><b class="num">${(eff.ct_tactical_bonus || 0) >= 0 ? "+" : ""}${eff.ct_tactical_bonus || 0}</b></div>
         <div><span class="muted">Integração DM</span><br><b class="pos-val">REFFIS Plus</b></div>`,
        2.5
      )}
      ${renderAssetCard(
        aCot, "cotia",
        `<div><span class="muted" data-tip-key="k_scout">Bônus Captação (K)</span><br><b class="num">${(eff.cotia_k_bonus || 0) >= 0 ? "+" : ""}${eff.cotia_k_bonus || 0}</b></div>
         <div><span class="muted">Vel. Prontidão</span><br><b class="num">${(eff.cotia_readiness_bonus || 0) >= 0 ? "+" : ""}${eff.cotia_readiness_bonus || 0}/mês</b></div>
         <div><span class="muted">Custo Contábil</span><br><b class="pos-val">R$ 0 (DRE)</b></div>
         <div><span class="muted">Lei Incentivo</span><br><b class="${s.finance.cnd_valid ? "pos-val" : "neg-val"}">${s.finance.cnd_valid ? "Ativa" : "Bloq."}</b></div>`,
        2.5
      )}
    </div>

    <div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Obras Concluídas no Mandato (${(infra.completed_projects || []).length})</span>
        <span class="muted">Custo total mensal de manutenção patrimonial: <b>${fmtM(eff.total_monthly_maint || 8.7)}/mês</b></span>
      </div>
      <div class="fm-panel-body">
        ${(infra.completed_projects || []).length ? (infra.completed_projects || []).map(pid => {
          const pr = projs.find(x => x.id === pid);
          return `<span class="tag-pill good" style="margin-right:6px">✓ ${esc(pr ? pr.title : pid)}</span>`;
        }).join("") : `<div class="muted">Nenhuma reforma estrutural concluída ainda. Acesse a aba <b>Projetos &amp; Megaobras</b> para avaliar modernizações no MorumBIS, CT da Barra Funda e CFA de Cotia.</div>`}
      </div>
    </div>
  `;
}

// ==========================================================================
// 8. ELENCO PROFISSIONAL (GESTÃO ATIVA) & DEPARTAMENTO MÉDICO TRANSPARENTE
// ==========================================================================
function viewElenco(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football, pb = c.payroll_breakdown;

  if (sub === "dm") {
    const mods = c.medical_modifiers || {};
    const med = fb.medical || { chief: {}, monthly_reports: [] };
    const injured = fb.squad.filter(p => p.injured > 0);
    const fatigued = fb.squad.filter(p => p.injured === 0 && p.fitness < 78).sort((a, b) => a.fitness - b.fitness);

    return `
      <div class="fm-grid-4" style="margin-bottom:12px">
        <div class="fm-panel"><div class="fm-panel-body">
          <div class="muted">Modificador Lesões Musculares</div>
          <div class="kpi-big num" style="color:${mods.muscle_injury_change_pct <= 0 ? "var(--green)" : "#ff8a90"}">${mods.muscle_injury_change_pct > 0 ? "+" : ""}${Number(mods.muscle_injury_change_pct || 0).toFixed(1)}%</div>
          <div class="muted">CT Nv.${mods.ct_level} × Orç. × ${esc(mods.chief_name)}</div>
        </div></div>
        <div class="fm-panel"><div class="fm-panel-body">
          <div class="muted">Modificador Tempo de Recuperação</div>
          <div class="kpi-big num" style="color:${mods.recovery_time_change_pct <= 0 ? "var(--green)" : "#ff8a90"}">${mods.recovery_time_change_pct > 0 ? "+" : ""}${Number(mods.recovery_time_change_pct || 0).toFixed(1)}%</div>
          <div class="muted">Recup. diária bônus: +${mods.total_recovery_bonus || 0} pts</div>
        </div></div>
        <div class="fm-panel"><div class="fm-panel-body">
          <div class="muted">Estrutura REFFIS Plus (CT)</div>
          <div class="kpi-big num">Nv. ${mods.ct_level}/5</div>
          <div class="muted">Tech ${mods.ct_tech}/100 • Cons. ${mods.ct_condition}% <span class="fm-comp-link" onclick="goScreen('infraestrutura','ativos')">Melhorar CT →</span></div>
        </div></div>
        <div class="fm-panel"><div class="fm-panel-body">
          <div class="muted">No Departamento Médico Hoje</div>
          <div class="kpi-big num" style="color:${injured.length ? "#ff8a90" : "var(--green)"}">${injured.length}</div>
          <div class="muted">${fatigued.length} atleta(s) com fadiga &lt; 78%</div>
        </div></div>
      </div>

      <div class="fm-grid-2" style="margin-bottom:12px">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Chefia do Departamento Médico (REFFIS Plus)</span><span class="tag-pill blue">Atual: ${esc(mods.chief_name)}</span></div>
          <div class="fm-panel-body">
            ${(DATA.catalog.medical_chiefs || []).map(ch => {
              const cur = ch.name === mods.chief_name;
              return `<div class="budget-row">
                <div class="between">
                  <div><b>${esc(ch.name)}</b> <span class="tag-pill ${cur ? "good" : "blue"}">Nível ${ch.skill}</span> <span class="muted">R$ ${(ch.salary * 1000).toFixed(0)}k/mês</span></div>
                  ${cur ? `<span class="tag-pill good">EM EXERCÍCIO</span>` : `<button class="fm-btn sm primary" onclick="sendAction('hire_medical_chief',{name:'${escAttr(ch.name)}'})">Contratar</button>`}
                </div>
                <div class="budget-effect">${esc(ch.specialty)}</div>
              </div>`;
            }).join("")}
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Atletas em Tratamento &amp; Monitoramento Físico</span></div>
          <div class="fm-panel-body tight scroll-box thin-scroll">
            <table class="fm-table">
              <thead><tr><th>Atleta</th><th>Pos</th><th>Físico</th><th>Status DM</th></tr></thead>
              <tbody>
                ${fb.squad.slice().sort((a, b) => (b.injured - a.injured) || (a.fitness - b.fitness)).slice(0, 14).map(p => `
                  <tr>
                    <td><b>${esc(p.name)}</b></td>
                    <td><span class="tag-pill">${p.pos}</span></td>
                    <td class="num" style="color:${p.fitness < 65 ? "#ff8a90" : "var(--green)"}"><b>${p.fitness}%</b></td>
                    <td>${p.injured ? `<span class="tag-pill bad">Lesionado (${p.injured}J)</span>` : p.fitness < 75 ? `<span class="tag-pill warn">Fadiga Alta</span>` : `<span class="tag-pill good">Liberado</span>`}</td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Histórico de Relatórios Mensais do DM (${(med.monthly_reports || []).length})</span><span class="muted">Enviados automaticamente à Caixa de Entrada no fechamento de cada mês</span></div>
        <div class="fm-panel-body">
          ${(med.monthly_reports || []).length ? (med.monthly_reports || []).slice(0, 4).map(r => renderDmInboxCard({
            sender_name: r.modifiers?.chief_name || mods.chief_name,
            sender_role: "REFFIS Plus",
            date: r.date,
            subject: `Relatório Mensal do DM — ${r.month}`,
            sender_type: "dm",
            dm_report: r,
          })).join("") : `<div class="muted">O primeiro relatório mensal visual do DM será publicado na Caixa de Entrada no fechamento do mês.</div>`}
        </div>
      </div>
    `;
  }

  if (sub === "artilharia") {
    const scorers = c.top_scorers || [];
    const archLbls = (window.PITCH_CONSTANTS_V91 && window.PITCH_CONSTANTS_V91.ARCHETYPE_LABELS) || {};
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Artilharia &amp; Gols da Temporada</span>
        <span class="muted">${(c.season_goal_replays || []).length} gol(s) com Replay 2D disponível</span>
      </div>
      <div class="fm-panel-body tight thin-scroll" style="max-height:70vh;overflow-y:auto">
        <table class="fm-table">
          <thead><tr><th>#</th><th>Atleta</th><th>Pos</th><th>J</th><th>Gols</th><th>Assist.</th><th>Replays 2D dos Gols</th></tr></thead>
          <tbody>
            ${scorers.map(sc => `<tr>
              <td class="num">${sc.shirt_number || "—"}</td>
              <td><b class="fm-link" onclick="openPlayerModal(${sc.id})">${esc(sc.name)}</b></td>
              <td><span class="tag-pill">${sc.pos}</span></td>
              <td class="num">${sc.apps}</td>
              <td class="num"><b style="color:${sc.goals > 0 ? "var(--green)" : "inherit"}">${sc.goals}</b></td>
              <td class="num">${sc.assists}</td>
              <td>
                ${sc.replays && sc.replays.length
                  ? `<div class="flex-row" style="flex-wrap:wrap;gap:5px">${sc.replays.slice(0, 6).map(r => `<button class="fm-btn sm primary replay-inline-btn" title="${escAttr(r.comp_name)} vs ${escAttr(r.opp)} (${r.scoreAfter}) • ${escAttr(archLbls[r.archetype] || r.archetype)}" onclick="openGoalReplayById('${escAttr(r.id)}')">▶ ${r.minute}' vs ${esc(r.opp)}</button>`).join("")}</div>`
                  : `<span class="muted" style="font-size:11px">Sem gols registrados nesta temporada</span>`}
              </td>
            </tr>`).join("")}
          </tbody>
        </table>
      </div>
    </div>`;
  }

  const trustedIds = new Set((c.coach_status && c.coach_status.trusted_player_ids) || []);

  if (sub === "contratos") {
    const exp = c.expiring_contracts || [];
    const e6 = exp.filter(x => x.months_left <= 6).length;
    const free = exp.filter(x => x.pre_contract_club).length;
    return `
      <div class="fm-grid-4" style="margin-bottom:12px">
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Vencem em até 12 meses</div><div class="kpi-big num">${exp.length}</div><div class="muted">Alerta consolidado em Jan (12m) e Jul (6m)</div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Em zona crítica (≤ 6 meses)</div><div class="kpi-big num" style="color:${e6 ? "#ff8a90" : "var(--green)"}">${e6}</div><div class="muted">Podem assinar pré-contrato com outros clubes</div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Saída gratuita acordada</div><div class="kpi-big num" style="color:${free ? "#ff8a90" : "var(--green)"}">${free}</div><div class="muted">Saem em 31/12 sem custo de transferência</div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Regra de salários</div><div style="font-size:12px;margin-top:6px">Cortes salariais só ocorrem na renovação de veteranos 33+ sem mercado forte. Renovar exige luvas + comissão de agente.</div></div></div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Contratos a Vencer & Renovações (${exp.length})</span><span class="muted">Contratos terminam em 31/12 do último ano</span></div>
        <div class="fm-panel-body tight scroll-box">
          ${exp.length ? `<table class="fm-table">
            <thead><tr><th>Atleta</th><th>Pos</th><th>Idade</th><th><span data-tip-key="ovr">OVR</span> / <span data-tip-key="pot">POT</span></th><th>Salário</th><th>Pedido p/ renovar</th><th>Meses</th><th>Situação</th><th>Ação</th></tr></thead>
            <tbody>${exp.map(x => `<tr>
              <td><b class="fm-link" onclick="openPlayerModal(${x.id})">${esc(x.name)}</b> ${x.is_trusted ? `<span class="tag-pill good" title="Homem de confiança do técnico">★ Confiança</span>` : ""}</td>
              <td><span class="tag-pill">${x.pos}</span></td>
              <td class="num">${x.age}</td>
              <td class="num"><b>${x.ovr}</b> / <span class="muted">${x.pot}</span></td>
              <td class="num">${fmtSalary(x.salary)}</td>
              <td class="num">${fmtSalary(x.asked_salary)}${x.can_reduce_veteran ? ` <span class="tag-pill blue">redução veterano</span>` : ""}</td>
              <td class="num" style="color:${x.months_left <= 6 ? "#ff8a90" : "inherit"}"><b>${x.months_left}</b></td>
              <td>${x.pre_contract_club ? `<span class="tag-pill bad">Pré-contrato: ${esc(x.pre_contract_club)} (Saída gratuita acordada)</span>` : x.months_left <= 6 ? `<span class="tag-pill warn">Risco ≤ 6m</span>` : `<span class="tag-pill blue">Negociável</span>`}</td>
              <td>${x.pre_contract_club ? `<span class="muted">Bloqueado</span>` : `<button class="fm-btn sm primary" onclick="openPlayerModal(${x.id})">Negociar Renovação</button>`}</td>
            </tr>`).join("")}</tbody>
          </table>` : `<div class="muted" style="padding:14px">Nenhum contrato vence nos próximos 12 meses.</div>`}
        </div>
      </div>`;
  }

  const list = fb.squad.slice().sort((a, b) => (a.separated ? 1 : 0) - (b.separated ? 1 : 0) || b.ovr - a.ovr);
  const loaned = fb.loaned_out || [];
  return `<div class="fm-panel">
    <div class="fm-panel-hdr">
      <span class="fm-panel-title">Elenco Profissional (${fb.squad.length} atletas • Intangível: ${fmtM(c.balance_sheet.intangivel_elenco)})</span>
      <span class="muted">Folha: <b>${fmtM(pb.total)}/mês</b> (CLT ${fmtM(pb.clt)} + Enc. ${fmtM(pb.encargos)} + Imagem ${fmtM(pb.imagem)})</span>
    </div>
    <div class="fm-panel-body tight scroll-box">
      <table class="fm-table">
        <thead><tr><th>Atleta</th><th>Pos</th><th>Idade</th><th><span data-tip-key="ovr">OVR</span> / <span data-tip-key="pot">POT</span></th><th>Físico</th><th>Moral</th><th>Situação</th><th>Intangível</th><th>Salário</th><th>Contrato</th><th>G/A</th><th>Gestão</th></tr></thead>
        <tbody>
          ${list.map(p => {
            const bv = Number(p.book_value || 0);
            const intCell = p.cotia
              ? `<span class="tag-pill good">Cotia (R$ 0)</span>`
              : bv > 0 ? `<span class="num">${fmtM(bv)}</span>` : `<span class="muted">Amortizado</span>`;
            const flags = [];
            if (p.injured) flags.push(`<span class="tag-pill bad">LES ${p.injured}J</span>`);
            if (p.separated) flags.push(`<span class="tag-pill bad">Afastado</span>`);
            if (p.transfer_listed) flags.push(`<span class="tag-pill warn">Venda</span>`);
            if (p.loan_listed) flags.push(`<span class="tag-pill blue">Empr.</span>`);
            if (!flags.length) flags.push(`<span class="tag-pill good">Apto</span>`);
            return `<tr style="${p.separated ? "opacity:0.68" : ""}">
              <td><b class="fm-link" onclick="openPlayerModal(${p.id})">${esc(p.name)}</b> ${p.cotia ? `<span class="tag-pill blue">Cotia</span>` : ""} ${trustedIds.has(p.id) ? `<span class="tag-pill good" title="Homem de confiança do técnico">★ Confiança do Técnico</span>` : ""} ${p.pre_contract_club ? `<span class="tag-pill bad" title="Pré-contrato assinado: sai de graça em 31/12">Pré-contrato: ${esc(p.pre_contract_club)}</span>` : (Number(p.contract_end) - s.season) <= 0 && Number(s.date.split("-")[1]) >= 7 ? `<span class="tag-pill warn">≤6m risco</span>` : ""}</td>
              <td><span class="tag-pill">${p.pos}</span></td>
              <td class="num">${p.age}</td>
              <td class="num"><b>${p.ovr}</b> / <span class="muted">${p.pot}</span></td>
              <td class="num" style="color:${p.fitness < 65 ? "#ff7b82" : "var(--green)"}">${p.fitness}%</td>
              <td class="num">${p.morale}%</td>
              <td>${flags.join(" ")}</td>
              <td>${intCell}</td>
              <td class="num">${fmtSalary(p.salary)}</td>
              <td class="num">${p.contract_end}</td>
              <td class="num">${p.goals}/${p.assists}</td>
              <td><button class="fm-btn sm primary" onclick="openPlayerModal(${p.id})">Gerir</button></td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>
    </div>
    ${loaned.length ? `<div style="padding:9px 12px;border-top:1px solid var(--border);font-size:12px" class="muted">
      <b>Emprestados nesta temporada (${loaned.length}):</b> ${loaned.map(x => `${esc(x.name)} → ${esc(x.loaned_to)}`).join(" • ")}
    </div>` : ""}
  </div>`;
}

// ==========================================================================
// 8B. TÉCNICO, TÁTICA, ARBITRAGEM (CBF) & MERCADO DINÂMICO DE TREINADORES
// ==========================================================================
function viewTecnico(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football;
  const coach = fb.coach, mm = c.match_model, plan = mm.plan, probs = mm.probs;

  if (sub === "ultimo") {
    const lm = fb.last_match;
    if (!lm) return `<div class="fm-panel"><div class="fm-panel-body muted">Nenhuma partida disputada ainda.</div></div>`;
    return `<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Relatório Completo da Última Partida</span>${lm.match_id ? `<button class="fm-btn sm" onclick="openMatchReportModal(${lm.match_id})">Abrir em Modal</button>` : ""}</div>
      <div class="fm-panel-body">${renderMatchReportHtml(lm, false)}</div>
    </div>`;
  }

  if (sub === "arbitragem") {
    const refSt = fb.refereeing || { referees: [], history: [], complaints_total: 0, complaints_upheld: 0, unjustified_complaints: 0, cbf_warning_level: 0 };
    const pol = c.cbf_politics || refSt.cbf_politics || { alignment: 50, error_reduction_rounds: 0, allies_in_cbf: 0, ally_cooldown_days: 0, election_active: false, slates: [] };
    const nextRef = c.next_referee;
    const warnLbl = refSt.cbf_warning_level >= 2 ? ["bad", "Advertência Formal CBF/STJD"] : refSt.cbf_warning_level === 1 ? ["warn", "Alerta da Comissão CBF"] : ["good", "Relação Institucional Normal"];
    const cbfRefs = (refSt.referees || []).filter(r => (r.federation || "CBF") === "CBF");
    const conmRefs = (refSt.referees || []).filter(r => r.federation === "CONMEBOL");
    return `
      <div class="fm-grid-4" style="margin-bottom:12px">
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Próximo Árbitro Escalado</div><div style="font-size:16px;font-weight:800;margin-top:4px">${nextRef ? esc(nextRef.name) : "A definir"}</div><div class="muted">${nextRef ? `${nextRef.federation || "CBF"} • ${nextRef.country || "Brasil"} (${nextRef.uf}) • ${nextRef.profile}` : "Sem jogo agendado"}</div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Relação Institucional CBF</div><div class="kpi-big num" style="color:${pol.alignment >= 60 ? "var(--green)" : pol.alignment >= 40 ? "var(--blue)" : "#ff8a90"}">${pol.alignment || 50}/100</div><div class="muted">Aliados na CBF: <b>${pol.allies_in_cbf || 0}</b>${pol.error_reduction_rounds > 0 ? ` • <b style="color:#86efac">Proteção ${pol.error_reduction_rounds}R</b>` : ""}</div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Ofícios / Geladeira</div><div class="kpi-big num">${refSt.complaints_total || 0} <span class="muted" style="font-size:13px">(${refSt.complaints_upheld || 0} acolh.)</span></div><div class="muted">Infundadas: <b style="color:${(refSt.unjustified_complaints || 0) >= 2 ? "#ff8a90" : "var(--green)"}">${refSt.unjustified_complaints || 0}</b></div></div></div>
        <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Status na Comissão</div><div style="margin-top:8px"><span class="tag-pill ${warnLbl[0]}">${warnLbl[1]}</span></div><div class="muted mt10">Ações Políticas: <b>${s.politics.political_actions_left ?? 2}/sem</b></div></div></div>
      </div>

      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Relações Políticas na CBF (Ações Consequentes)</span><span class="tag-pill blue">Mandato CBF: ${esc((pol.voted_slate && pol.voted_slate.name) || ({ situacao: "Situação", oposicao: "Oposição", liga_moderna: "Liga Moderna", neutro: "Neutro" }[pol.mandate_slate] || "Situação"))}</span></div>
        <div class="fm-panel-body fm-grid-3">
          <div class="budget-row" style="margin:0">
            <b>1. Pressão Institucional na Comissão</b>
            <div class="muted mt10">Reunião de bastidor na CBF (-1 Ação Política, carência 30d). Reduz o risco de erros nas próximas <b>4 rodadas CBF</b>; sem erro recente, gera -3 Relação CBF.</div>
            <div class="mt10"><button class="fm-btn primary sm" ${pol.pressure_cooldown_days > 0 ? "disabled" : ""} onclick="sendAction('cbf_pressure',{})">${pol.pressure_cooldown_days > 0 ? `Carência (${pol.pressure_cooldown_days}d)` : "Exercer Pressão (-1 Ação)"}</button></div>
          </div>
          <div class="budget-row" style="margin:0">
            <b>2. Indicar Aliado para Comissão CBF</b>
            <div class="muted mt10">Custo: <b>R$ 0,25 mi</b> e <b>-4 Governança</b>. Ganho: <b>+12 Relação CBF</b> e <b>+4 Apoio no Conselho</b> (carência 90 dias).</div>
            <div class="mt10"><button class="fm-btn sm" ${pol.ally_cooldown_days > 0 ? "disabled" : ""} onclick="sendAction('cbf_ally_position',{})">${pol.ally_cooldown_days > 0 ? `Carência (${pol.ally_cooldown_days}d)` : "Nomear Aliado na CBF"}</button></div>
          </div>
          <div class="budget-row" style="margin:0">
            <b>3. Eleição da Presidência da CBF</b>
            ${pol.election_active ? `
              <div class="muted mt10">Ciclo eleitoral aberto! Escolha a chapa que o São Paulo apoiará:</div>
              <div style="display:flex;flex-direction:column;gap:5px;margin-top:8px">
                ${(pol.slates || []).map(sl => `<button class="fm-btn sm" onclick="sendAction('cbf_vote_election',{slate_id:'${escAttr(sl.id)}'})" title="${escAttr(sl.platform)}">${esc(sl.name)}</button>`).join("")}
              </div>
            ` : `<div class="muted mt10">Próxima eleição ocorre em Nov/Dez de anos pares. ${pol.voted_slate ? `Último voto: <b>${esc(pol.voted_slate.name)}</b> (FFP: ${esc(pol.voted_slate.ffp_rigor)}).` : "Sem eleição aberta no momento."}</div>`}
          </div>
        </div>
      </div>

      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Avaliações Pós-Jogo &amp; Recursos (${(refSt.history || []).length})</span></div>
        <div class="fm-panel-body tight">
          ${(refSt.history || []).length ? `<table class="fm-table">
            <thead><tr><th>Data</th><th>Jogo</th><th>Árbitro</th><th>Nota</th><th>Ocorrência / Erro Capital</th><th>Ação junto à Comissão</th></tr></thead>
            <tbody>
              ${refSt.history.map(h => `
                <tr>
                  <td class="num">${fmtDateBR(h.date)}</td>
                  <td>${esc(h.comp_name)} vs ${clubLink(h.opp)}</td>
                  <td><b>${esc(h.name)}</b> <span class="tag-pill">${esc(h.federation || "CBF")}/${esc(h.uf)}</span></td>
                  <td class="num"><span class="tag-pill ${h.rating <= 5.0 ? "bad" : h.rating < 6.5 ? "warn" : "good"}">${Number(h.rating).toFixed(1)}</span></td>
                  <td style="max-width:300px">${h.capital_error ? `<span style="color:${h.error_against_spfc ? "#fca5a5" : "#fcd34d"}">${esc(h.capital_error)}</span>` : `<span class="muted">Atuação regular sem erro capital</span>`}${h.cbf_outcome ? `<div class="muted" style="font-size:11px;margin-top:2px"><b>Comissão:</b> ${esc(h.cbf_outcome)}</div>` : ""}</td>
                  <td>${h.complained ? `<span class="tag-pill blue">Protocolado</span>` : `
                    <div class="flex-row">
                      <button class="fm-btn sm ${h.error_against_spfc ? "primary" : ""}" onclick="sendAction('complain_referee',{match_ref_id:'${escAttr(h.id)}',request_veto:false})">Reclamar</button>
                      <button class="fm-btn sm" title="Consome 1 Ação Política semanal" onclick="sendAction('complain_referee',{match_ref_id:'${escAttr(h.id)}',request_veto:true})">Pedir Veto (-1 Ação)</button>
                    </div>
                  `}</td>
                </tr>
              `).join("")}
            </tbody>
          </table>` : `<div style="padding:14px" class="muted">As notas e lances capitais de arbitragem aparecerão aqui após cada partida disputada.</div>`}
        </div>
      </div>

      <div class="fm-grid-2">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Quadro CBF / FIFA (${cbfRefs.length}) — Nacionais &amp; Estaduais</span></div>
          <div class="fm-panel-body tight">
            <table class="fm-table">
              <thead><tr><th>Árbitro</th><th>UF</th><th>Perfil</th><th>J</th><th>Média</th><th>Situação</th></tr></thead>
              <tbody>
                ${cbfRefs.map(r => `<tr>
                  <td><b>${esc(r.name)}</b></td><td>${r.cadre}/${r.uf}</td><td><span class="tag-pill">${esc(r.profile)}</span></td>
                  <td class="num">${r.games_spfc}</td><td class="num"><b>${Number(r.avg_rating).toFixed(1)}</b></td>
                  <td>${r.status === "geladeira" ? `<span class="tag-pill ref-geladeira">❄ ${r.geladeira_rounds}R</span>` : `<span class="tag-pill good">Ativo</span>`}${r.spfc_veto_games > 0 ? ` <span class="tag-pill ref-veto">Veto ${r.spfc_veto_games}J</span>` : ""}</td>
                </tr>`).join("")}
              </tbody>
            </table>
          </div>
        </div>
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Quadro CONMEBOL (${conmRefs.length}) — Libertadores &amp; Sul-Americana</span></div>
          <div class="fm-panel-body tight">
            <table class="fm-table">
              <thead><tr><th>Árbitro</th><th>País</th><th>Perfil</th><th>J</th><th>Média</th><th>Situação</th></tr></thead>
              <tbody>
                ${conmRefs.map(r => `<tr>
                  <td><b>${esc(r.name)}</b></td><td>${esc(r.country || r.uf)} (${r.uf})</td><td><span class="tag-pill">${esc(r.profile)}</span></td>
                  <td class="num">${r.games_spfc}</td><td class="num"><b>${Number(r.avg_rating).toFixed(1)}</b></td>
                  <td>${r.status === "geladeira" ? `<span class="tag-pill ref-geladeira">❄ ${r.geladeira_rounds}R</span>` : `<span class="tag-pill good">Ativo</span>`}</td>
                </tr>`).join("")}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    `;
  }

  if (sub === "mercado_tec") {
    const multa = (coach.salary * 6).toFixed(1);
    const market = fb.coach_market || DATA.catalog.coach_market || [];
    const neg = fb.coach_negotiation;
    const pendArr = fb.pending_coach_arrival;
    return `
      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Comando Técnico Atual — ${esc(coach.name)}</span>
          <div class="flex-row">
            ${coach.is_interim ? `<span class="tag-pill warn">Interino (${coach.interim_days || 0}d)</span>` : `<button class="fm-btn bad sm" onclick="sendAction('dismiss_coach',{})">Demitir Treinador (Multa R$ ${multa} mi)</button>`}
          </div>
        </div>
        <div class="fm-panel-body between">
          <div class="muted">${coach.is_interim ? "O clube está sob comando interino. Você pode negociar um novo técnico abaixo sem multa de saída." : `Contrato até ${coach.contract_end} • Salário ${fmtSalary(coach.salary * 1000)}/mês • Demitir aciona o Técnico Interino imediatamente.`}</div>
          ${pendArr ? `<span class="tag-pill good">Chegada Agendada: ${esc(pendArr.coach.name)} em ${pendArr.days_left} dia(s)</span>` : ""}
        </div>
      </div>
      ${neg ? `<div class="fm-urgent-banner" style="padding:10px 14px;border-left-color:#22c55e">
        <div class="between">
          <div><div class="tag" style="color:#86efac">Negociação Contratual em Aberto</div><b>${esc(neg.coach_name)}</b> — Salário pedido: ${fmtSalary(neg.salary_asked * 1000)}/mês</div>
          <button class="fm-btn primary sm" onclick="openCoachNegModal()">Retomar Negociação →</button>
        </div>
      </div>` : ""}
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Mercado de Treinadores Estilo FM (${market.length} disponíveis/monitorados)</span>
          <span class="muted">Novos treinadores chegam ao CT em 2 a 7 dias após assinatura</span>
        </div>
        <div class="fm-panel-body">
          <div class="fm-grid-2">
            ${market.map(cm => {
              const pTag = cm.adaptability >= 65 ? "Adaptável" : cm.adaptability >= 42 ? "Moderado" : "Teimoso";
              const pTone = cm.adaptability >= 65 ? "good" : cm.adaptability >= 42 ? "blue" : "warn";
              const emp = Boolean(cm.current_club);
              const rep = Math.round((cm.tatica * 0.5 + cm.motivacao * 0.3 + cm.gestao_elenco * 0.2));
              return `<div class="fm-coach-card">
                <div class="fm-coach-avatar">${abbr(cm.name)}</div>
                <div>
                  <div class="between" style="gap:6px;flex-wrap:wrap">
                    <div><b>${esc(cm.name)}</b> <span class="muted">(${esc(cm.nationality)}, ${cm.age}a)</span></div>
                    <span class="tag-pill ${emp ? "warn" : "good"}">${emp ? `${clubLink(cm.current_club)}` : "Livre sem multa"}</span>
                  </div>
                  <div class="flex-row mt10" style="flex-wrap:wrap;gap:5px">
                    <span class="tag-pill">${cm.preferred_formation}</span>
                    <span class="tag-pill">${esc(DATA.catalog.styles[cm.preferred_style]?.label || cm.preferred_style)}</span>
                    <span class="tag-pill ${pTone}">${pTag}</span>
                    ${typeof renderPersonalityBadge === "function" ? renderPersonalityBadge(getPersonalityProfile("coach_market", cm.name)) : ""}
                    <span class="tag-pill">Rep. ${rep}</span>
                    <span class="tag-pill">Sal. est. ${fmtSalary(cm.salary * 1000)}</span>
                    ${emp ? `<span class="tag-pill bad">Multa ${fmtM(cm.release_clause || 0)}</span>` : ""}
                  </div>
                  <div class="muted" style="font-size:11.5px;margin-top:6px">${esc(cm.bio)}</div>
                  <div class="between mt10">
                    <span class="muted" style="font-size:11px">Interesse: <b>${emp && (cm.project_stability || 65) > 76 ? "Baixo (projeto estável)" : emp ? "Moderado" : "Alto"}</b></span>
                    <button class="fm-btn primary sm" onclick="sendAction('start_coach_negotiation',{name:'${escAttr(cm.name)}'})">Negociar →</button>
                  </div>
                </div>
              </div>`;
            }).join("")}
          </div>
        </div>
      </div>`;
  }

  const spM = mm.spfc_metrics;
  const opM = mm.opp_metrics;
  const nxt = c.next_fixture;
  const nextRef = c.next_referee;
  const isSpHome = nxt ? Boolean(nxt.home) : true;
  const fmtSgn = (v, dec = 2) => `${v >= 0 ? "+" : ""}${Number(v).toFixed(dec).replace(".", ",")}`;
  const fmtDec = (v, dec = 1) => Number(v).toFixed(dec).replace(".", ",");

  const leftM = (spM && opM) ? (isSpHome ? spM : opM) : null;
  const rightM = (spM && opM) ? (isSpHome ? opM : spM) : null;
  const leftName = (spM && opM) ? (isSpHome ? "São Paulo" : opM.name) : "";
  const rightName = (spM && opM) ? (isSpHome ? opM.name : "São Paulo") : "";
  const leftLam = isSpHome ? mm.lambda_sp : mm.lambda_opp;
  const rightLam = isSpHome ? mm.lambda_opp : mm.lambda_sp;

  const oppPanelHtml = opM ? `
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Adversário — ${clubLink(opM.name)} (${isSpHome ? "Visitante no MorumBIS" : "Mandante"})</span>
          <div class="flex-row">
            ${opM.rotated ? `<span class="tag-pill good">Rodízio Provável</span>` : `<span class="tag-pill blue">Força Máxima</span>`}
            ${opM.salary_delay_months > 0 ? `<span class="tag-pill warn">${opM.salary_delay_months}m atraso salarial</span>` : ""}
          </div>
        </div>
        <div class="fm-panel-body">
          <div class="fm-grid-2" style="gap:10px">
            <div>
              <div class="factor-row"><span>Treinador Rival</span><b>${esc(opM.coach_name)}</b></div>
              <div class="factor-row"><span>Estilo Tático Provável</span><b>${esc(opM.style_label)}</b></div>
              <div class="factor-row"><span>Momento Físico / Moral</span><b>${fmtDec(opM.fitness, 0)}% / ${fmtDec(opM.morale, 0)}%</b></div>
            </div>
            <div>
              <div class="factor-row"><span>Gramado MorumBIS</span><b>${fb.pitch_condition || 88}%</b></div>
              <div class="factor-row"><span>Saúde Financeira Rival</span><b>${opM.financial_health}/100</b></div>
              <div class="factor-row"><span>Clima da Torcida SPFC</span><b>${esc((c.torcida_view && c.torcida_view.home_factor_label) || "Equilibrado")}</b></div>
            </div>
          </div>
        </div>
      </div>` : "";

  return `<div class="fm-grid-2-1">
    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Escalação &amp; Tática de ${esc(coach.name)}</span>
          <span class="tag-pill ${plan.adapted ? "good" : "warn"}">${plan.formation} • ${plan.style_label} • ${plan.mentality_label}</span>
        </div>
        <div class="fm-panel-body">
          <div class="pitch-box">
            ${plan.slots.map(sl => `
              <div class="pitch-node" style="left:${sl.x}%;top:${sl.y}%">
                <div class="pitch-jersey">${sl.ovr}</div>
                <div class="pitch-name">${esc(pitchLabel(sl.name))}</div>
                <div class="pitch-sub ${sl.suitability < 95 ? "warn" : ""}">${sl.slot} • ${sl.suitability}%</div>
              </div>
            `).join("")}
          </div>
          <div class="budget-effect mt10"><b>Leitura do Treinador (${plan.profile_tag}):</b> ${esc(plan.note)}</div>
        </div>
      </div>
      ${oppPanelHtml}
      <div class="between" style="padding:10px 14px;background:var(--bg-panel);border:1px solid var(--border);border-radius:6px">
        <span class="muted">Análise pré-jogo com intervalos de confiança e margem de erro do departamento de scout</span>
        <button class="fm-btn primary" onclick="openProbsModal()">Probabilidades do Próximo Jogo</button>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Perfil do Treinador &amp; Momento</span>
          <button class="fm-btn sm" onclick="setSubTab('mercado_tec')">Mercado</button>
        </div>
        <div class="fm-panel-body">
          ${(() => {
            const cs = c.coach_status || { satisfaction: coach.satisfaction ?? coach.confidence ?? 72, label: "Alinhado", tone: "good", trusted_player_ids: [], pending_replacements: [], friction_log: [], is_interim: false };
            const trustedPlayers = (cs.trusted_player_ids || []).map(id => fb.squad.find(x => x.id === id)).filter(Boolean);
            const pendReps = cs.pending_replacements || [];
            const fricLog = cs.friction_log || [];
            const pendArr = fb.pending_coach_arrival;
            return `
              <div class="between" style="gap:6px;flex-wrap:wrap">
                <div><b>${esc(coach.name)}</b> ${cs.is_interim ? `<span class="tag-pill warn">Interino (${coach.interim_days || 0}d)</span>` : ""}</div>
                <span class="tag-pill ${coach.adaptability >= 65 ? "good" : coach.adaptability >= 42 ? "blue" : "warn"}">${plan.profile_tag} (${coach.adaptability})</span>
              </div>
              ${pendArr ? `<div class="tag-pill good mt10" style="display:inline-block">Novo técnico ${esc(pendArr.coach.name)} chega em ${pendArr.days_left}d</div>` : ""}
              <p class="muted mt10">${esc(coach.bio || "")}</p>
              <div class="factor-row mt10"><span>Formação / Estilo</span><b>${coach.preferred_formation} • ${esc(DATA.catalog.styles[coach.preferred_style]?.label || coach.preferred_style)}</b></div>
              <div class="factor-row"><span>Tática / Motivação / Base</span><b class="num">${coach.tatica} / ${coach.motivacao} / ${coach.youth_trust || 70}</b></div>
              <div class="factor-row">
                <span>Satisfação com a Gestão</span>
                <span><span class="tag-pill ${cs.tone}">${esc(cs.label)}</span> <b class="num" style="margin-left:4px">${cs.satisfaction}/100</b></span>
              </div>
              <div class="fm-bar" style="height:6px;margin:4px 0 8px"><i class="${cs.tone === "good" ? "good" : cs.tone === "blue" ? "blue" : cs.tone === "warn" ? "warn" : ""}" style="width:${cs.satisfaction}%"></i></div>
              ${typeof renderPersonalityCard === "function" ? renderPersonalityCard(getPersonalityProfile("coach"), "coach_cur", { compact: true }) : ""}

              ${trustedPlayers.length ? `<div style="margin-top:8px;padding-top:8px;border-top:1px solid var(--border-subtle)">
                <div class="muted" style="font-size:11px;margin-bottom:5px"><b>★ Peças de Confiança (${trustedPlayers.length})</b>:</div>
                <div class="flex-row" style="flex-wrap:wrap;gap:5px">
                  ${trustedPlayers.map(tp => `<button class="fm-btn sm" style="padding:2px 7px;font-size:11px" onclick="openPlayerModal(${tp.id})">${esc(tp.name)} <span class="muted">(${tp.pos} ${tp.ovr})</span></button>`).join("")}
                </div>
              </div>` : ""}

              ${pendReps.length ? `<div style="margin-top:8px;padding:8px;background:rgba(217,30,42,0.12);border:1px solid rgba(217,30,42,0.35);border-radius:4px">
                <div style="font-size:11.5px;font-weight:700;color:#fca5a5;margin-bottom:4px">Reposições Exigidas (${pendReps.length})</div>
                ${pendReps.map(r => `<div style="font-size:11.5px">• <b>${esc(r.pos)}</b> (OVR ≥ ${r.min_ovr}) p/ ${esc(r.lost_name)} — <b class="num">${r.days_left}d</b></div>`).join("")}
              </div>` : ""}

              ${fricLog.length ? `<div style="margin-top:8px;padding-top:8px;border-top:1px solid var(--border-subtle)">
                <div class="muted" style="font-size:11px;margin-bottom:4px"><b>Histórico de Atritos:</b></div>
                ${fricLog.slice(0, 4).map(fl => `<div style="font-size:11px;display:flex;justify-content:space-between;gap:6px;padding:2px 0">
                  <span class="muted">${fmtDateBR(fl.date)} — ${esc(fl.reason)}</span>
                  <b class="num ${fl.delta >= 0 ? "pos-val" : "neg-val"}">${fl.delta >= 0 ? "+" : ""}${fl.delta}</b>
                </div>`).join("")}
              </div>` : ""}
            `;
          })()}
        </div>
      </div>

      ${nextRef ? `<div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Árbitro Escalado</span><button class="fm-btn sm" onclick="setSubTab('arbitragem')">CBF/CONMEBOL</button></div>
        <div class="fm-panel-body">
          <div class="between"><b>${esc(nextRef.name)}</b><span class="tag-pill blue">${esc(nextRef.federation || "CBF")} • ${esc(nextRef.country || "Brasil")} (${nextRef.uf})</span></div>
          <div class="factor-row mt10"><span>Perfil Disciplinar</span><b>${esc(nextRef.profile)}</b></div>
          <div class="factor-row"><span>Jogos do SPFC apitados</span><b class="num">${nextRef.games_spfc}</b></div>
          <div class="factor-row"><span>Média de Nota</span><b class="num">${Number(nextRef.avg_rating).toFixed(1)}/10</b></div>
          <div class="factor-row"><span>Erros contra o SPFC</span><b class="num ${nextRef.errors_against_spfc > 0 ? "neg-val" : ""}">${nextRef.errors_against_spfc}</b></div>
        </div>
      </div>` : ""}
    </div>
  </div>`;
}

// ==========================================================================
// 9. COMPETIÇÕES COMPLETAS: PAULISTÃO 8R/POTES, PIRÂMIDE A–D & 2 CONTINENTAIS
//    (PRESERVANDO EXATAMENTE O LAYOUT VISUAL APROVADO DE renderBracket!)
// ==========================================================================
function setCompYear(val) { COMP_YEAR = val; renderAll(); }
function setBrDiv(val) { BR_DIV = val; renderAll(); }
function setContTournament(val) { CONT_TOURNAMENT = val; renderAll(); }

function renderBracket(bracket, stageOrder) {
  return `<div class="bracket-grid">
    ${stageOrder.map(st => {
      const ms = (bracket && bracket[st]) || [];
      return `<div class="bracket-col">
        <h4>${esc(st)}</h4>
        ${ms.length ? ms.map(m => {
          const isSp = m.home === "São Paulo" || m.away === "São Paulo";
          return `<div class="bk-match ${isSp ? "spfc" : ""}">
            <div class="bk-line"><span class="${m.winner === m.home ? "bk-win" : ""}">${clubLink(m.home)}</span><b class="num">${m.score ? esc(m.score) : "vs"}</b></div>
            <div class="bk-line"><span class="${m.winner === m.away ? "bk-win" : ""}">${clubLink(m.away)}</span></div>
          </div>`;
        }).join("") : `<div class="muted">A definir</div>`}
      </div>`;
    }).join("")}
  </div>`;
}

function renderContinentalView(viewObj, yearLabel, topBar) {
  if (!viewObj) return `${topBar}<div class="fm-panel"><div class="fm-panel-body muted">Competição indisponível para esta temporada.</div></div>`;
  const allEntries = Object.entries(viewObj.group_tables || {});
  const validFilter = CONT_GROUP_FILTER !== "all" && allEntries.some(([k]) => k === CONT_GROUP_FILTER) ? CONT_GROUP_FILTER : "all";
  const gEntries = validFilter === "all" ? allEntries : allEntries.filter(([k]) => k === validFilter);
  const isSingle = gEntries.length <= 1;
  return `${topBar}
    <div class="fm-panel" style="margin-bottom:12px">
      <div class="fm-panel-hdr" style="flex-wrap:wrap;gap:8px">
        <span class="fm-panel-title">${esc(viewObj.name)} ${yearLabel} — ${allEntries.length} Grupos ${viewObj.spfc_participating ? "• São Paulo em Disputa" : "• Consulta Paralela"}</span>
        <div class="flex-row" style="gap:8px">
          ${allEntries.length > 1 ? `<select onchange="setContGroupFilter(this.value)" title="Filtrar grupo">
            <option value="all" ${validFilter === "all" ? "selected" : ""}>Todos os Grupos (${allEntries.length})</option>
            ${allEntries.map(([gn]) => `<option value="${escAttr(gn)}" ${validFilter === gn ? "selected" : ""}>${esc(gn)}</option>`).join("")}
          </select>` : ""}
          ${viewObj.champion ? `<span class="tag-pill good">Campeão: ${esc(viewObj.champion)}</span>` : `<span class="tag-pill ${viewObj.spfc_participating ? "blue" : ""}">${viewObj.spfc_participating ? "Top 2 às Oitavas" : "Simulação Ativa"}</span>`}
        </div>
      </div>
      <div class="fm-panel-body ${isSingle ? "tight" : "fm-grid-2"}">
        ${gEntries.map(([gname, gtbl]) => `
          <div class="${isSingle ? "" : "fm-panel"}" style="${isSingle ? "" : "margin:0"}">
            ${!isSingle ? `<div class="fm-panel-hdr"><span class="fm-panel-title">${esc(gname)}${viewObj.spfc_participating && gname === (viewObj.spfc_group_name || "Grupo A") ? ` <span class="tag-pill blue" style="margin-left:5px">SPFC</span>` : ""}</span></div>` : ""}
            <table class="fm-table">
              <thead><tr><th>#</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>SG</th><th>Pts</th></tr></thead>
              <tbody>${gtbl.map((r, i) => `<tr class="${r.team === "São Paulo" ? "row-spfc" : i < 2 ? "zone-lib" : ""}"><td>${i + 1}º</td><td>${clubLink(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.e}</td><td>${r.d}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`).join("")}</tbody>
            </table>
          </div>
        `).join("")}
      </div>
    </div>
    <div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Chaveamento Mata-Mata — ${esc(viewObj.name)}</span></div>
      <div class="fm-panel-body">${renderBracket(viewObj.bracket, viewObj.ko_stages || ["Oitavas de Final", "Quartas de Final", "Semifinal", "Final"])}</div>
    </div>`;
}

function viewCompeticoes(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football;
  const archive = fb.season_archive || [];
  const comps = fb.competitions;

  const isBr = sub === "brasileirao";
  const isCont = sub === "continental";
  const defaultCont = (comps.continental?.name || "").toLowerCase().includes("libert") ? "libertadores" : "sul_americana";
  const activeCont = CONT_TOURNAMENT === "auto" ? defaultCont : CONT_TOURNAMENT;
  const rulesKey = isBr ? BR_DIV : (isCont ? activeCont : sub);

  const topBar = `<div class="between" style="margin-bottom:10px;flex-wrap:wrap;gap:8px">
    <div class="flex-row" style="flex-wrap:wrap;gap:8px">
      <label class="muted">Temporada:</label>
      <select onchange="setCompYear(this.value)">
        <option value="current" ${COMP_YEAR === "current" ? "selected" : ""}>Temporada ${s.season} (Atual)</option>
        ${archive.map(a => `<option value="${a.year}" ${String(COMP_YEAR) === String(a.year) ? "selected" : ""}>Temporada ${a.year} (Arquivada)</option>`).join("")}
      </select>
      ${isBr ? `
        <label class="muted" style="margin-left:6px">Divisão:</label>
        <select onchange="setBrDiv(this.value)">
          <option value="serie_a" ${BR_DIV === "serie_a" ? "selected" : ""}>Série A</option>
          <option value="serie_b" ${BR_DIV === "serie_b" ? "selected" : ""}>Série B</option>
          <option value="serie_c" ${BR_DIV === "serie_c" ? "selected" : ""}>Série C</option>
          <option value="serie_d" ${BR_DIV === "serie_d" ? "selected" : ""}>Série D</option>
        </select>` : ""}
      ${isCont ? `
        <label class="muted" style="margin-left:6px">Torneio:</label>
        <select onchange="setContTournament(this.value)">
          <option value="libertadores" ${activeCont === "libertadores" ? "selected" : ""}>Libertadores</option>
          <option value="sul_americana" ${activeCont === "sul_americana" ? "selected" : ""}>Sul-Americana</option>
        </select>` : ""}
      ${sub !== "arquivo" ? `<button class="fm-btn sm" onclick="openCompRulesModal('${rulesKey}')">Regras</button>` : ""}
    </div>
    <div class="muted">Títulos no mandato: <b>${fb.titles.length ? fb.titles.join(", ") : "Nenhum ainda"}</b></div>
  </div>`;

  if (sub === "arquivo") {
    return `${topBar}<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Arquivo Histórico — Temporadas Concluídas (${archive.length})</span></div>
      <div class="fm-panel-body tight">
        ${archive.length ? `<table class="fm-table">
          <thead><tr><th>Ano</th><th>Paulistão</th><th>Brasileirão</th><th>Série B / C / D</th><th>Copa do Brasil</th><th>Continentais</th><th>Res. DRE</th><th></th></tr></thead>
          <tbody>
            ${archive.map(a => `
              <tr>
                <td><b>${a.year}</b></td>
                <td>${esc(a.paulistao.spfc_result)}<div class="muted">Camp.: ${esc(a.paulistao.champion)}</div></td>
                <td>${esc(a.brasileirao.spfc_result)}<div class="muted">Camp.: ${esc(a.brasileirao.champion)}</div></td>
                <td class="muted">B: ${esc(a.serie_b?.champion || "—")}<br>C: ${esc(a.serie_c?.champion || "—")} • D: ${esc(a.serie_d?.champion || "—")}</td>
                <td>${esc(a.copa_brasil.spfc_result)}<div class="muted">Camp.: ${esc(a.copa_brasil.champion)}</div></td>
                <td>${esc(a.continental.name)}: ${esc(a.continental.spfc_result)}<div class="muted">Camp.: ${esc(a.continental.champion)}${a.continental_secondary ? ` | ${esc(a.continental_secondary.name)}: ${esc(a.continental_secondary.champion)}` : ""}</div></td>
                <td class="num" style="color:${a.finance_net >= 0 ? "var(--green)" : "#ff7b82"}">${a.finance_net >= 0 ? "+" : ""}${fmtM(a.finance_net)}</td>
                <td><button class="fm-btn sm" onclick="setCompYear('${a.year}');BR_DIV='serie_a';setSubTab('brasileirao')">Ver Tabelas</button></td>
              </tr>
            `).join("")}
          </tbody>
        </table>` : `<div style="padding:16px" class="muted">As temporadas concluídas serão arquivadas aqui automaticamente a cada virada de ano (com todas as divisões A–D, tabelas e chaves).</div>`}
      </div>
    </div>`;
  }

  const arch = COMP_YEAR === "current" ? null : archive.find(a => String(a.year) === String(COMP_YEAR));
  const yearLbl = arch ? arch.year : s.season;

  if (sub === "paulistao") {
    const tbl = arch ? arch.paulistao.table : c.paulistao_table;
    const brk = arch ? arch.paulistao.bracket : comps.paulistao.bracket;
    const champ = arch ? arch.paulistao.champion : comps.paulistao.champion;
    const pots = comps.paulistao.pots || DATA.catalog.paulistao_pots || {};
    return `${topBar}
      <div class="fm-panel" style="margin-bottom:10px">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Paulistão ${yearLbl} — Potes da Primeira Fase</span><button class="fm-btn sm" onclick="openCompRulesModal('paulistao')">Regras</button></div>
        <div class="fm-panel-body fm-grid-4" style="font-size:11.5px">
          ${Object.entries(pots).map(([pName, teams]) => `
            <div><b>${esc(pName)}</b><div class="muted">${teams.map(t => clubLink(t)).join(", ")}</div></div>
          `).join("")}
        </div>
      </div>
      <div class="fm-grid-2-1">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Classificação Geral</span>${champ ? `<span class="tag-pill good">Campeão: ${esc(champ)}</span>` : `<span class="muted">Top 8 avançam às Quartas</span>`}</div>
          <div class="fm-panel-body tight"><table class="fm-table">
            <thead><tr><th>#</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>SG</th><th>Pts</th></tr></thead>
            <tbody>${tbl.map((r, i) => `<tr class="${r.team === "São Paulo" ? "row-spfc" : i < 8 ? "zone-lib" : ""}"><td>${i + 1}º</td><td>${clubLink(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.e}</td><td>${r.d}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`).join("")}</tbody>
          </table></div>
        </div>
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Mata-Mata do Paulistão</span></div>
          <div class="fm-panel-body">${renderBracket(brk, ["Quartas de Final", "Semifinal", "Final"])}</div>
        </div>
      </div>`;
  }

  if (sub === "copa_brasil") {
    const brk = arch ? arch.copa_brasil.bracket : comps.copa_brasil.bracket;
    const champ = arch ? arch.copa_brasil.champion : comps.copa_brasil.champion;
    return `${topBar}<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Copa do Brasil ${yearLbl}</span>${champ ? `<span class="tag-pill good">Campeão: ${esc(champ)}</span>` : ""}</div>
      <div class="fm-panel-body">${renderBracket(brk, ["3ª Fase", "Oitavas de Final", "Quartas de Final", "Semifinal", "Final"])}</div>
    </div>`;
  }

  if (isCont) {
    const wantLib = activeCont === "libertadores";
    if (arch) {
      const isPrim = (arch.continental.name === "Libertadores") === wantLib;
      const obj = isPrim ? {
        name: arch.continental.name, spfc_participating: true,
        group_tables: arch.continental.group_tables || { "Grupo A": arch.continental.group_table || [] },
        bracket: arch.continental.bracket, champion: arch.continental.champion,
      } : (arch.continental_secondary ? {
        name: arch.continental_secondary.name, spfc_participating: false,
        group_tables: arch.continental_secondary.group_tables || arch.continental_secondary.groups || {},
        bracket: arch.continental_secondary.bracket, champion: arch.continental_secondary.champion,
      } : null);
      return renderContinentalView(obj, yearLbl, topBar);
    }
    return renderContinentalView(wantLib ? c.libertadores_view : c.sul_americana_view, yearLbl, topBar);
  }

  // Brasileirão Consolidado (Série A | B | C | D)
  if (BR_DIV === "serie_b") {
    const tbl = arch ? (arch.serie_b?.table || []) : (c.serie_b_table || []);
    const champ = arch ? arch.serie_b?.champion : comps.serie_b?.champion;
    const po = arch ? arch.serie_b?.playoff_bracket : comps.serie_b?.playoff_bracket;
    return `${topBar}
      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Brasileirão Série B (${yearLbl}) ${arch ? "• Finalizado" : `• Rodada ${comps.serie_b?.round || 0}/38`}</span>
          ${champ ? `<span class="tag-pill good">Campeão: ${esc(champ)}</span>` : `<span class="muted">1º–2º Acesso Direto • 3º–6º Playoff de Acesso • Z4 Série C</span>`}
        </div>
        <div class="fm-panel-body tight"><table class="fm-table">
          <thead><tr><th>Pos</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>GP</th><th>GC</th><th>SG</th><th>Pts</th></tr></thead>
          <tbody>${tbl.map((r, i) => {
            const pos = i + 1;
            const cls = pos <= 2 ? "zone-lib" : pos <= 6 ? "zone-pre" : pos >= 17 ? "zone-z4" : "";
            return `<tr class="${cls}"><td>${pos}º</td><td>${clubLink(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.e}</td><td>${r.d}</td><td>${r.gp}</td><td>${r.gc}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`;
          }).join("")}</tbody>
        </table></div>
      </div>
      ${po ? `<div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Playoff de Acesso da Série B (3º–6º colocados)</span><span class="tag-pill good">Sobem: ${(po.direct || []).concat(po.promoted_playoff || []).map(esc).join(", ")}</span></div>
        <div class="fm-panel-body fm-grid-2">
          ${(po.semis || []).map(m => `<div class="budget-row" style="margin:0">
            <div class="between"><span><b>${esc(m.seed_home)}</b> ${clubLink(m.home)} × <b>${esc(m.seed_away)}</b> ${clubLink(m.away)}</span><b class="num">${esc(m.score)}</b></div>
            <div class="muted mt10">Acesso garantido à Série A: <b style="color:var(--green)">${esc(m.winner)}</b></div>
          </div>`).join("")}
        </div>
      </div>` : ""}`;
  }

  if (BR_DIV === "serie_c") {
    const tbl = arch ? (arch.serie_c?.table || []) : (c.serie_c_table || []);
    const champ = arch ? arch.serie_c?.champion : comps.serie_c?.champion;
    const quads = arch ? arch.serie_c?.quadrangulars : comps.serie_c?.quadrangulars;
    return `${topBar}
      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Brasileirão Série C (${yearLbl}) ${arch ? "• Finalizado" : `• Rodada ${comps.serie_c?.round || 0}/19`}</span>
          ${champ ? `<span class="tag-pill good">Campeão: ${esc(champ)}</span>` : `<span class="muted">Top 8 aos Quadrangulares de Acesso • Z4 Série D</span>`}
        </div>
        <div class="fm-panel-body tight"><table class="fm-table">
          <thead><tr><th>Pos</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>GP</th><th>GC</th><th>SG</th><th>Pts</th></tr></thead>
          <tbody>${tbl.map((r, i) => {
            const pos = i + 1;
            const cls = pos <= 8 ? "zone-lib" : pos >= 17 ? "zone-z4" : "";
            return `<tr class="${cls}"><td>${pos}º</td><td>${clubLink(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.e}</td><td>${r.d}</td><td>${r.gp}</td><td>${r.gc}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`;
          }).join("")}</tbody>
        </table></div>
      </div>
      ${quads ? `<div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Quadrangulares Finais de Acesso (Série C)</span>${quads.final ? `<span class="tag-pill good">Final: ${esc(quads.final.home)} ${esc(quads.final.score)} ${esc(quads.final.away)} (Camp.: ${esc(quads.final.winner)})</span>` : ""}</div>
        <div class="fm-panel-body fm-grid-2">
          ${Object.entries(quads.groups || {}).map(([qn, qtbl]) => `<div class="fm-panel" style="margin:0">
            <div class="fm-panel-hdr"><span class="fm-panel-title">${esc(qn)}</span><span class="muted">Top 2 sobem à Série B</span></div>
            <table class="fm-table">
              <thead><tr><th>#</th><th>Clube</th><th>J</th><th>V</th><th>SG</th><th>Pts</th></tr></thead>
              <tbody>${qtbl.map((r, i) => `<tr class="${i < 2 ? "zone-lib" : ""}"><td>${i + 1}º</td><td>${clubLink(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`).join("")}</tbody>
            </table>
          </div>`).join("")}
        </div>
      </div>` : ""}`;
  }

  if (BR_DIV === "serie_d") {
    const groups = arch ? (arch.serie_d?.groups || {}) : (c.serie_d_groups || {});
    const sdEntriesAll = Object.entries(groups);
    const sdValid = SD_GROUP_FILTER !== "all" && sdEntriesAll.some(([k]) => k === SD_GROUP_FILTER) ? SD_GROUP_FILTER : "all";
    const sdEntries = sdValid === "all" ? sdEntriesAll : sdEntriesAll.filter(([k]) => k === sdValid);
    const brk = arch ? (arch.serie_d?.bracket || {}) : (comps.serie_d?.bracket || {});
    const champ = arch ? arch.serie_d?.champion : comps.serie_d?.champion;
    return `${topBar}
      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr" style="flex-wrap:wrap;gap:8px">
          <span class="fm-panel-title">Brasileirão Série D (${yearLbl}) — ${sdEntriesAll.length} Grupos Regionais</span>
          <div class="flex-row" style="gap:8px">
            ${sdEntriesAll.length > 1 ? `<select onchange="setSdGroupFilter(this.value)" title="Filtrar grupo da Série D">
              <option value="all" ${sdValid === "all" ? "selected" : ""}>Todos os Grupos (${sdEntriesAll.length})</option>
              ${sdEntriesAll.map(([gn]) => `<option value="${escAttr(gn)}" ${sdValid === gn ? "selected" : ""}>${esc(gn)}</option>`).join("")}
            </select>` : ""}
            ${champ ? `<span class="tag-pill good">Campeão: ${esc(champ)}</span>` : `<span class="muted">Top 4 ao Mata-Mata • Semifinalistas sobem à Série C</span>`}
          </div>
        </div>
        <div class="fm-panel-body ${sdEntries.length <= 1 ? "tight" : "fm-grid-2"}">
          ${sdEntries.map(([gname, gtbl]) => `
            <div class="fm-panel" style="margin:0">
              <div class="fm-panel-hdr"><span class="fm-panel-title">${esc(gname)}</span></div>
              <table class="fm-table">
                <thead><tr><th>#</th><th>Clube</th><th>J</th><th>V</th><th>SG</th><th>Pts</th></tr></thead>
                <tbody>${gtbl.map((r, i) => `<tr class="${i < 4 ? "zone-lib" : ""}"><td>${i + 1}º</td><td>${clubLink(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`).join("")}</tbody>
              </table>
            </div>
          `).join("")}
        </div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Mata-Mata da Série D (Acesso à Série C)</span></div>
        <div class="fm-panel-body">${renderBracket(brk, ["Oitavas de Final", "Quartas de Final", "Semifinal", "Final"])}</div>
      </div>`;
  }

  // Série A (padrão)
  const brTbl = arch ? arch.brasileirao.table : c.brasileirao_table;
  const brChamp = arch ? arch.brasileirao.champion : comps.brasileirao.champion;
  return `${topBar}<div class="fm-panel">
    <div class="fm-panel-hdr">
      <span class="fm-panel-title">Brasileirão Série A (${yearLbl}) ${arch ? "• Finalizado" : `• Rodada ${comps.brasileirao.round}/38`}</span>
      ${brChamp ? `<span class="tag-pill good">Campeão: ${esc(brChamp)}</span>` : `<span class="muted">G4 Libertadores • G6 Pré-Lib • Z4 Rebaixamento à Série B</span>`}
    </div>
    <div class="fm-panel-body tight"><table class="fm-table">
      <thead><tr><th>Pos</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>GP</th><th>GC</th><th>SG</th><th>Pts</th></tr></thead>
      <tbody>${brTbl.map((r, i) => {
        const pos = i + 1;
        const cls = r.team === "São Paulo" ? "row-spfc" : pos <= 4 ? "zone-lib" : pos <= 6 ? "zone-pre" : pos >= 17 ? "zone-z4" : "";
        return `<tr class="${cls}"><td>${pos}º</td><td>${clubLink(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.e}</td><td>${r.d}</td><td>${r.gp}</td><td>${r.gc}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`;
      }).join("")}</tbody>
    </table></div>
  </div>`;
}

// ==========================================================================
// 10. MERCADO & SCOUT MULTIDISCIPLINAR (SINERGIA, OPORTUNIDADES & CAUDA LONGA)
// ==========================================================================
function submitClubPlan() {
  const gm = document.getElementById("plan-game-model")?.value || "pressao_alta";
  const acq = document.getElementById("plan-acq")?.value || "equilibrio_patrimonial";
  const ev = document.getElementById("plan-eval")?.value || "hibrido";
  const obs = parseFloat(document.getElementById("plan-obs")?.value || "0.35") || 0.35;
  sendAction("update_club_plan", {
    game_model: gm,
    acquisition_philosophy: acq,
    evaluation_criteria: ev,
    observation_budget_monthly: obs,
  });
}

function viewMercado(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football, sc = fb.scout;
  const met = c.scout_metrics || {
    k_scout: c.scout_capacity,
    synergy_score: 27,
    synergy_ceiling: 70,
    synergy_monthly_gain: 1.5,
    alignment_score: 28,
    alignment_ceiling: 72,
    alignment_monthly_gain: 1.5,
    estimation_error_pts: 5,
    observation_budget_monthly: 0.35,
    staff_count: 3,
    max_slots: 6,
    tail_prob_98_pct: 0.005,
  };
  const avail = Math.max(0, s.finance.budget["Contratações"] - s.finance.ytd_exp["Contratações"]);
  const ban = Boolean(s.finance.transfer_ban);
  const roleLbls = DATA.catalog.scout_role_labels || {};
  const specLbls = DATA.catalog.scout_specialty_labels || {};
  const persLbls = DATA.catalog.scout_personality_labels || {};
  const gameModels = DATA.catalog.game_models || {};
  const acqPhils = DATA.catalog.acquisition_philosophies || {};
  const evalCrits = DATA.catalog.evaluation_criteria || {};
  const obsTiers = DATA.catalog.observation_budget_tiers || [];
  const trustedIds = new Set((c.coach_status && c.coach_status.trusted_player_ids) || []);

  if (sub === "propostas") {
    return `<div class="fm-panel" data-dl="dl-transfer-offers">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Propostas Recebidas por Atletas do São Paulo (Venda &amp; Empréstimo)</span><span class="muted">IA monitora lista de transferências, empréstimos e contratos ≤ 6m</span></div>
      <div class="fm-panel-body">
        ${fb.incoming_offers.length ? fb.incoming_offers.map(o => {
          const pl = fb.squad.find(x => x.id === o.player_id);
          const bv = pl ? Number(pl.book_value || 0) : 0;
          const isLoan = o.offer_type === "loan";
          const isTrusted = trustedIds.has(o.player_id);
          const estProfit = isLoan ? o.amount : (o.amount - bv - o.amount * 0.12);
          const dl = o.days_left ?? 10;
          return `<div class="budget-row" data-dl="dl-tr-offer-${o.id}">
            <div class="between">
              <div>
                <span class="tag-pill ${isLoan ? "blue" : "good"}">${isLoan ? "EMPRÉSTIMO" : "COMPRA"}</span>
                <b style="margin-left:5px">${esc(o.player_name)}</b> (${o.pos}, ${o.age}a, OVR ${o.ovr})
                ${pl && pl.cotia ? `<span class="tag-pill good">Made in Cotia</span>` : ""}
                ${isTrusted ? `<span class="tag-pill bad" title="Vender/emprestar derruba a satisfação do técnico e exige reposição em 45d">★ Confiança do Técnico</span>` : ""}
                → <b>${clubLink(o.buyer)}</b>
                <span class="tag-pill ${dl <= 4 ? "bad" : "warn"}" style="margin-left:5px">Expira em ${dl}d</span>
              </div>
              <div class="flex-row">
                <b class="num" style="color:var(--green)">${fmtM(o.amount)}</b>
                <button class="fm-btn good sm" onclick="sendAction('respond_offer',{offer_id:${o.id},accept:true})">${isLoan ? "Emprestar" : "Vender"}</button>
                <button class="fm-btn sm" onclick="sendAction('respond_offer',{offer_id:${o.id},accept:false})">Recusar</button>
              </div>
            </div>
            <div class="budget-effect">${isLoan
              ? `Taxa à vista ${fmtM(o.upfront)} • Clube interessado cobre ${o.salary_cov_pct || 80}% do salário até o fim da temporada (atleta retorna na virada do ano).`
              : `Entrada: ${fmtM(o.upfront)} + ${o.months}x de ${fmtM(o.monthly)} (recebível elegível para ${tip("FIDC", "fidc")}) • ${tip("Baixa Intangível", "baixa_intangivel")}: <b>${fmtM(bv)}</b> • Lucro contábil est. na ${tip("DRE", "dre")}: <b class="${estProfit >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(estProfit)}</b>.${isTrusted ? ` <b style="color:#fca5a5">Alerta: peça de confiança do técnico (exige reposição em 45 dias).</b>` : ""}`
            }</div>
          </div>`;
        }).join("") : `<div class="muted">Nenhuma proposta recebida no momento. Dica: coloque atletas excedentes na Lista de Transferências ou Empréstimo na tela de Elenco. Recém-contratados passam por carência anti-flipping (~15 jogos / 1 semestre).</div>`}
      </div>
    </div>`;
  }

  if (sub === "equipe" || sub === "chefe") {
    const plan = sc.club_plan || {
      game_model: s.club_game_model || "pressao_alta",
      acquisition_philosophy: "equilibrio_patrimonial",
      evaluation_criteria: "hibrido",
      observation_budget_monthly: 0.35,
    };
    const curModel = plan.game_model || s.club_game_model || "pressao_alta";
    const curAcq = plan.acquisition_philosophy || "equilibrio_patrimonial";
    const curEval = plan.evaluation_criteria || "hibrido";
    const curObs = Number(plan.observation_budget_monthly ?? 0.35);

    return `
      <div class="fm-grid-4" style="margin-bottom:12px">
        <div class="fm-panel"><div class="fm-panel-body">
          <div class="muted" data-tip-key="k_scout">Capacidade de Scout (K)</div>
          <div class="kpi-big num">${met.k_scout}/100</div>
          <div class="muted">Precisão de relatório: <b>±${met.estimation_error_pts ?? 5} <span data-tip-key="ovr">OVR</span></b></div>
        </div></div>
        <div class="fm-panel"><div class="fm-panel-body">
          <div class="muted">Sinergia da Equipe (Horizonte 3–4 anos)</div>
          <div class="kpi-big num" style="color:${met.synergy_score >= 70 ? "var(--green)" : met.synergy_score >= 45 ? "var(--blue)" : "var(--amber)"}">${Number(met.synergy_score).toFixed(1).replace(".", ",")}% <span class="muted" style="font-size:13px">/ teto ${Number(met.synergy_ceiling || 85).toFixed(0)}%</span></div>
          <div class="muted">Evolução: <b>+${Number(met.synergy_monthly_gain || 1.4).toFixed(1).replace(".", ",")}/mês</b> • ${met.core_nuclei || 2}/3 núcleos</div>
        </div></div>
        <div class="fm-panel"><div class="fm-panel-body">
          <div class="muted">Aderência ao Planejamento</div>
          <div class="kpi-big num" style="color:${met.alignment_score >= 70 ? "var(--green)" : met.alignment_score >= 45 ? "var(--blue)" : "var(--amber)"}">${Number(met.alignment_score).toFixed(1).replace(".", ",")}% <span class="muted" style="font-size:13px">/ teto ${Number(met.alignment_ceiling || 85).toFixed(0)}%</span></div>
          <div class="muted">Evolução: <b>+${Number(met.alignment_monthly_gain || 1.4).toFixed(1).replace(".", ",")}/mês</b> • Modelo × Técnico</div>
        </div></div>
        <div class="fm-panel"><div class="fm-panel-body">
          <div class="muted">Chance Talento Geracional (98–99)</div>
          <div class="kpi-big num" style="font-size:17px">${(met.tail_prob_98_pct || 0) < 0.05 ? "Raridade extrema (&lt;0,05%)" : Number(met.tail_prob_98_pct).toFixed(2).replace(".", ",") + "%"}</div>
          <div class="muted">Staff R$ ${((met.staff_payroll_m || 0) * 1000).toFixed(0)}k + Obs. R$ ${(curObs * 1000).toFixed(0)}k/mês</div>
        </div></div>
      </div>

      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">4 Pilares de Inteligência Esportiva &amp; Planejamento do Clube</span>
          <span class="muted">Técnico atual: ${esc(fb.coach.name)} (${esc(DATA.catalog.styles[fb.coach.preferred_style]?.label || fb.coach.preferred_style)})</span>
        </div>
        <div class="fm-panel-body">
          <div class="fm-grid-2" style="gap:10px">
            <div class="field"><label>1. Modelo de Jogo do Clube (Identidade Global)</label><select id="plan-game-model">
              ${Object.entries(gameModels).map(([k, lbl]) => `<option value="${k}" ${curModel === k ? "selected" : ""}>${esc(lbl)}</option>`).join("")}
            </select></div>
            <div class="field"><label>2. Filosofia de Aquisição</label><select id="plan-acq">
              ${Object.entries(acqPhils).map(([k, lbl]) => `<option value="${k}" ${curAcq === k ? "selected" : ""}>${esc(lbl)}</option>`).join("")}
            </select></div>
            <div class="field"><label>3. Critério de Avaliação</label><select id="plan-eval">
              ${Object.entries(evalCrits).map(([k, lbl]) => `<option value="${k}" ${curEval === k ? "selected" : ""}>${esc(lbl)}</option>`).join("")}
            </select></div>
            <div class="field"><label>4. Orçamento de Observação (Precisão dos Relatórios)</label><select id="plan-obs">
              ${obsTiers.map(t => `<option value="${t.value}" ${Math.abs(curObs - Number(t.value)) < 0.05 ? "selected" : ""}>${esc(t.label)}</option>`).join("")}
            </select></div>
          </div>
          <div class="between mt10" style="flex-wrap:wrap;gap:8px">
            <span class="muted" style="font-size:11.5px">Atenção: trocar o <b>Modelo de Jogo</b> ou demitir analistas impõe custo de readaptação (-8 a -12 pts) na Sinergia e Aderência, que evoluem lentamente ao longo de 3–4 temporadas contínuas.</span>
            <button class="fm-btn primary sm" onclick="submitClubPlan()">Salvar 4 Pilares &amp; Recalibrar Scout</button>
          </div>
        </div>
      </div>

      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Equipe Multidisciplinar Atual (${(sc.staff || []).length}/${met.max_slots || 6} vagas)</span><span class="muted">Combine Olheiros + Analista de Dados + Analista Tático para maximizar o teto de sinergia</span></div>
        <div class="fm-panel-body">
          <div class="scout-staff-grid">
            ${(sc.staff || []).map(m => `
              <div class="budget-row" style="margin:0;display:flex;flex-direction:column;justify-content:space-between">
                <div>
                  <div class="between"><span class="tag-pill blue">${esc(roleLbls[m.role] || m.role)}</span><b class="num">Nv. ${m.skill}</b></div>
                  <div style="font-weight:800;margin:5px 0 3px">${esc(m.name)}</div>
                  <div class="flex-row" style="flex-wrap:wrap;gap:4px;margin-bottom:5px">
                    <span class="tag-pill">${esc(specLbls[m.specialty] || m.specialty)}</span>
                    <span class="tag-pill warn">${esc(persLbls[m.personality] || m.personality)}</span>
                  </div>
                  <div class="muted" style="font-size:11px">${esc(m.bio)}</div>
                  ${typeof renderPersonalityCard === "function" ? renderPersonalityCard(getPersonalityProfile("scout_staff", m.id || m.name), "ss_" + (m.id || m.name), { compact: true }) : ""}
                </div>
                <div class="between mt10">
                  <span class="num muted">R$ ${(m.salary * 1000).toFixed(0)}k/mês</span>
                  ${m.role === "chefe" ? `<span class="tag-pill good">Coordenador</span>` : `<button class="fm-btn sm" onclick="sendAction('fire_scout_member',{member_id:'${m.id}'})">Dispensar</button>`}
                </div>
              </div>
            `).join("")}
          </div>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Profissionais Disponíveis no Mercado (${(sc.candidates || []).length})</span></div>
        <div class="fm-panel-body tight scroll-box">
          <table class="fm-table">
            <thead><tr><th>Profissional</th><th>Núcleo</th><th>Especialidade</th><th>Personalidade</th><th>Nível</th><th>Salário</th><th></th></tr></thead>
            <tbody>
              ${(sc.candidates || []).map(cd => `
                <tr>
                  <td><b>${esc(cd.name)}</b><div class="muted" style="font-size:11px">${esc(cd.bio)}</div></td>
                  <td><span class="tag-pill blue">${esc(roleLbls[cd.role] || cd.role)}</span></td>
                  <td class="muted">${esc(specLbls[cd.specialty] || cd.specialty)}</td>
                  <td><span class="tag-pill warn">${esc(persLbls[cd.personality] || cd.personality)}</span>${typeof renderPersonalityBadge === "function" ? `<div style="margin-top:2px">${renderPersonalityBadge(getPersonalityProfile("scout_candidates", cd.id || cd.name))}</div>` : ""}</td>
                  <td class="num"><b>${cd.skill}</b></td>
                  <td class="num">R$ ${(cd.salary * 1000).toFixed(0)}k</td>
                  <td><button class="fm-btn sm primary" onclick="sendAction('hire_scout_member',{member_id:'${cd.id}'})">${cd.role === "chefe" ? "Trocar Coord." : "Contratar"}</button></td>
                </tr>
              `).join("")}
            </tbody>
          </table>
        </div>
      </div>
    `;
  }

  // Sub-aba padrão: Alvos do Treinador + Oportunidades de Mercado
  const opps = sc.opportunities || [];
  const renderMarketRows = (arr, isOpp = false) => arr.map(m => {
    const luvas = Number(m.luvas_est || 0);
    const compClubs = Array.isArray(m.competing_clubs) ? m.competing_clubs : [];
    const costHtml = m.fee === 0
      ? `<span class="tag-pill good">Livre</span>${luvas > 0 ? `<div class="muted" style="font-size:10.5px">Luvas est. ${fmtM(luvas)}</div>` : ""}`
      : `${fmtM(m.fee)}${luvas > 0 ? `<div class="muted" style="font-size:10.5px">+ Luvas ${fmtM(luvas)}</div>` : ""}`;
    const compBadge = compClubs.length
      ? `<div style="margin-top:3px"><span class="tag-pill warn" title="Clubes disputando a assinatura: ${esc(compClubs.join(', '))}">Disputado por ${esc(compClubs.slice(0, 2).join(", "))}${compClubs.length > 2 ? ` +${compClubs.length - 2}` : ""}</span></div>`
      : "";
    return `
    <tr>
      <td><b>${esc(m.name)}</b> ${m.generational_gem ? `<span class="gem-pill">★ Talento Raro</span>` : ""}${typeof renderPersonalityBadge === "function" ? `<div style="margin-top:2px">${renderPersonalityBadge(getPersonalityProfile("scout_targets", m.id || m.name))}</div>` : ""}${compBadge}</td>
      <td class="muted">${m.club === "Livre no mercado" ? `<span class="tag-pill good">Livre</span>` : esc(m.club)}</td>
      <td><span class="tag-pill">${m.pos}</span></td>
      <td class="num">${m.age}</td>
      <td class="num"><b>${esc(m.ovr_range)}</b></td>
      <td class="num"><span class="tag-pill ${m.fit_score >= 82 ? "good" : m.fit_score >= 70 ? "blue" : "warn"}">${m.fit_score}%</span></td>
      <td class="muted">${esc(isOpp ? (m.opportunity_reason || m.characteristic) : m.characteristic)}</td>
      <td class="num">${costHtml}</td>
      <td class="num">${fmtSalary(m.salary)}</td>
      <td><button class="fm-btn primary sm" ${ban ? "disabled title='Transfer Ban FIFA ativo'" : ""} onclick="sendAction('buy_player',{market_id:${m.id}})">${ban ? "Bloqueado" : "Contratar"}</button></td>
    </tr>`;
  }).join("");

  const pendingPres = (fb.last_signed_players || []).filter(p => !p.press_done);
  return `
    ${ban ? `<div class="alert-strip"><div><b>TRANSFER BAN NA FIFA / CNRD ATIVO:</b> novas contratações estão bloqueadas até a quitação da Cesta Operacional/Trabalhista (${s.finance.cnrd_cases} ações CNRD • ${s.finance.salary_delay_months}m atraso).</div><button class="fm-btn sm primary" onclick="goScreen('financas','dividas')">Regularizar em Finanças</button></div>` : ""}
    ${pendingPres.length ? `<div class="fm-panel" style="margin-bottom:12px;border-color:rgba(34,197,94,0.4)"><div class="fm-panel-body between" style="flex-wrap:wrap;gap:8px">
      <span><b>Reforços Recém-Contratados:</b> apresente à imprensa para engajar torcida e vestiário.</span>
      <div class="flex-row" style="flex-wrap:wrap;gap:6px">
        ${pendingPres.map(rp => `<button class="fm-btn good sm" onclick="sendAction('start_signing_press_conference',{player_id:${rp.id}})">Coletiva: ${esc(rp.name)} (${rp.pos})</button>`).join("")}
      </div>
    </div></div>` : ""}
    <div class="fm-grid-2" style="margin-bottom:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Pedidos de Características do Treinador (${esc(fb.coach.name)})</span></div>
        <div class="fm-panel-body">
          ${(sc.coach_requests || []).map(r => `
            <div class="factor-row">
              <div><span class="tag-pill ${r.priority === "Alta" ? "bad" : "warn"}">${r.priority}</span> <b style="margin-left:6px">${r.pos}</b> — ${esc(r.characteristic)}</div>
              <span class="muted">${esc(r.age_profile)}</span>
            </div>
          `).join("")}
        </div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title" data-tip-key="k_scout">Capacidade de Scout (K) &amp; Verba</span>
          <button class="fm-btn sm" onclick="setSubTab('equipe')">Gerir Equipe &amp; 4 Pilares</button>
        </div>
        <div class="fm-panel-body">
          <div class="between">
            <div><div class="muted" data-tip-key="k_scout">Índice K (Sinergia ${Number(met.synergy_score).toFixed(0)}% • Alinh. ${Number(met.alignment_score).toFixed(0)}% • Erro ±${met.estimation_error_pts ?? 5} OVR)</div><div class="kpi-big num">${met.k_scout}/100</div><div class="muted">${met.staff_count}/${met.max_slots} especialistas • Modelo: <b>${esc(gameModels[(sc.club_plan || {}).game_model || s.club_game_model] || "Pressão Alta")}</b></div></div>
            <div style="text-align:right"><div class="muted">Saldo no Teto Contratações</div><div class="kpi-big num">${fmtM(avail)}</div><div class="muted">Entrada 40% + Luvas + Intermediação (7–9%)</div></div>
          </div>
          <div class="fm-bar" style="height:8px;margin-top:8px"><i class="${met.k_scout >= 72 ? "good" : met.k_scout >= 55 ? "blue" : "warn"}" style="width:${met.k_scout}%"></i></div>
        </div>
      </div>
    </div>

    <div class="fm-panel" style="margin-bottom:12px">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Relatório Mensal (${sc.last_month}) — Alvos Alinhados ao Treinador (${sc.report.length})</span>
      </div>
      <div class="fm-panel-body tight scroll-box">
        <table class="fm-table">
          <thead><tr><th>Jogador</th><th>Clube</th><th>Pos</th><th>Idade</th><th><span data-tip-key="ovr">OVR</span> Est.</th><th>Aderência</th><th>Perfil Pedido</th><th>Valor / Luvas</th><th>Salário</th><th></th></tr></thead>
          <tbody>${renderMarketRows(sc.report, false)}</tbody>
        </table>
      </div>
    </div>

    <div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Oportunidades de Mercado — Agentes Livres &amp; Barganhas (${opps.length})</span>
        <span class="muted">Livres exigem luvas e sofrem disputa de clubes; recém-contratados têm carência anti-flipping</span>
      </div>
      <div class="fm-panel-body tight">
        ${opps.length ? `<table class="fm-table">
          <thead><tr><th>Jogador</th><th>Origem</th><th>Pos</th><th>Idade</th><th><span data-tip-key="ovr">OVR</span> Est.</th><th>Encaixe</th><th>Motivo da Oportunidade</th><th>Valor / Luvas</th><th>Salário</th><th></th></tr></thead>
          <tbody>${renderMarketRows(opps, true)}</tbody>
        </table>` : `<div style="padding:12px" class="muted">Nenhuma oportunidade listada neste mês.</div>`}
      </div>
    </div>
  `;
}

// ==========================================================================
// 11. BASE DE COTIA (PRONTIDÃO, PRESSÃO DE SAÍDA & DIRETRIZES AO TREINADOR)
// ==========================================================================
function viewCotia() {
  const s = DATA.state, c = DATA.computed, fb = s.football;
  const baseExec = s.politics.executives.find(e => e.role === "base");
  const cotiaBudget = s.finance.budget["Categorias de base"];
  const eff = c.budget_effects;
  const infraEff = c.infra_effects || {};
  const cfaAsset = (s.infrastructure?.assets?.cfa_cotia) || { level: 3, tech_level: 70 };
  const cndOk = s.finance.cnd_valid !== false;
  const directive = fb.youth_directive || "autonomia";

  return `
    ${!cndOk ? `<div class="alert-strip"><div><b>LEI DE INCENTIVO AO ESPORTE BLOQUEADA (SEM CND):</b> atrasos no parcelamento fiscal (PROFUT) suspenderam as certidões negativas, cortando R$ 1,4 mi/mês de verba incentivada e aplicando -2 OVR/POT na safra de Cotia!</div><button class="fm-btn sm primary" onclick="goScreen('financas','dividas')">Regularizar CND</button></div>` : ""}
    <div class="fm-grid-4" style="margin-bottom:12px">
      <div class="fm-panel"><div class="fm-panel-body"><div class="between"><span class="muted">Orçamento + CFA Cotia</span><span class="tag-pill ${cndOk ? "good" : "bad"}">${cndOk ? "CND OK" : "SEM CND"}</span></div><div class="kpi-big num">${fmtM(cotiaBudget)}/ano</div><div class="muted">CFA Nv.${cfaAsset.level}/5 (Tech ${Math.round(cfaAsset.tech_level)}) • Bônus K ${infraEff.cotia_k_bonus >= 0 ? "+" : ""}${infraEff.cotia_k_bonus || 0}</div></div></div>
      <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Diretor Executivo de Base</div><div style="font-size:16px;font-weight:800;margin-top:4px">${baseExec ? esc(baseExec.name) : "Cargo Vago"}</div><div class="muted">${baseExec ? `Nível ${baseExec.skill}` : "Contrate em Poderes & Diretoria"}</div></div></div>
      <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Treinador &amp; Confiança na Base</div><div style="font-size:16px;font-weight:800;margin-top:4px">${esc(fb.coach.name)}</div><div class="muted">Base: ${fb.coach.youth_trust || 70}/100 • Relação: ${fb.coach.confidence ?? 72}/100</div></div></div>
      <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Promovidos no Mandato</div><div class="kpi-big num">${(fb.cotia_promoted_log || []).length}</div><div class="muted">Captação sem teto fixo de potencial</div></div></div>
    </div>

    <div class="fm-panel" style="margin-bottom:12px">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Diretriz Presidencial ao Treinador sobre a Base (Presidente ↔ ${esc(fb.coach.name)})</span>
        <span class="tag-pill blue">Atual: ${directive === "usar_mais" ? "Utilizar Mais a Base" : directive === "reduzir_exposicao" ? "Reduzir Exposição" : "Autonomia da Comissão"}</span>
      </div>
      <div class="fm-panel-body">
        <div class="fm-grid-3">
          <div class="budget-row" style="margin:0;border-color:${directive === "usar_mais" ? "#22c55e" : "var(--border)"}">
            <b>Utilizar Mais a Base</b>
            <div class="budget-effect">Pressiona o técnico a promover jovens prontos mais cedo e dar minutos em campo, evitando assédio e saída de graça. Pode gerar atrito se o treinador preferir veteranos.</div>
            <div class="mt10"><button class="fm-btn sm ${directive === "usar_mais" ? "good" : "primary"}" ${directive === "usar_mais" ? "disabled" : ""} onclick="sendAction('set_youth_directive',{mode:'usar_mais'})">${directive === "usar_mais" ? "✓ Em Vigor" : "Cobrar Uso da Base"}</button></div>
          </div>
          <div class="budget-row" style="margin:0;border-color:${directive === "autonomia" ? "#60a5fa" : "var(--border)"}">
            <b>Autonomia da Comissão</b>
            <div class="budget-effect">Deixa o treinador decidir o ritmo natural de integração de Cotia conforme o perfil dele, sem interferência da presidência.</div>
            <div class="mt10"><button class="fm-btn sm ${directive === "autonomia" ? "good" : ""}" ${directive === "autonomia" ? "disabled" : ""} onclick="sendAction('set_youth_directive',{mode:'autonomia'})">${directive === "autonomia" ? "✓ Em Vigor" : "Dar Autonomia"}</button></div>
          </div>
          <div class="budget-row" style="margin:0;border-color:${directive === "reduzir_exposicao" ? "#f59e0b" : "var(--border)"}">
            <b>Reduzir Exposição da Base</b>
            <div class="budget-effect">Evita queimar garotos ainda verdes em jogos de alta pressão. Atenção: segurar jovens já prontos (≥ 84%) aumenta o risco de insatisfação e recusa de renovação!</div>
            <div class="mt10"><button class="fm-btn sm ${directive === "reduzir_exposicao" ? "good" : ""}" ${directive === "reduzir_exposicao" ? "disabled" : ""} onclick="sendAction('set_youth_directive',{mode:'reduzir_exposicao'})">${directive === "reduzir_exposicao" ? "✓ Em Vigor" : "Segurar Exposição"}</button></div>
          </div>
        </div>
      </div>
    </div>

    <div class="fm-grid-2-1">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Elenco Sub-20 / Sub-17 em Formação — CFA Laudo Natel (Cotia)</span>
          <span class="muted">Jovens prontos (≥ 84%) sem promoção sofrem assédio e podem sair de graça!</span>
        </div>
        <div class="fm-panel-body tight">
          <table class="fm-table">
            <thead><tr><th>Jovem</th><th>Pos</th><th>Idade</th><th><span data-tip-key="ovr">OVR</span> / <span data-tip-key="pot">POT</span></th><th>Contrato</th><th>Satisfação / Assédio</th><th>Prontidão</th><th></th></tr></thead>
            <tbody>
              ${(fb.cotia_academy || []).slice().sort((a, b) => b.readiness - a.readiness).map(y => {
                const sat = y.satisfaction ?? 78;
                const har = y.harassment_clubs || [];
                const refRen = Boolean(y.refusing_renewal);
                return `<tr>
                  <td><b>${esc(y.name)}</b> ${y.pot >= 90 ? `<span class="gem-pill">★ Joia</span>` : ""}<div class="muted" style="font-size:11px">${esc(y.trait)}</div></td>
                  <td><span class="tag-pill">${y.pos}</span></td>
                  <td class="num">${y.age}</td>
                  <td class="num"><b>${y.ovr}</b> / <span style="color:var(--green)"><b>${y.pot}</b></span></td>
                  <td class="num">${y.contract_end || s.season + 2}</td>
                  <td>
                    <span class="num" style="color:${sat < 50 ? "#ff8a90" : sat < 70 ? "var(--amber)" : "var(--green)"}"><b>${sat}%</b></span>
                    ${refRen ? `<div><span class="tag-pill bad">Recusa renovar!</span></div>` : ""}
                    ${har.length ? `<div class="muted" style="font-size:10.5px">Assédio: ${har.map(esc).join(", ")}</div>` : ""}
                  </td>
                  <td style="min-width:130px">
                    <div class="between" style="font-size:11px"><b class="num">${y.readiness}%</b><span class="muted">${y.readiness >= 84 ? "Pronto!" : "Formação"}</span></div>
                    <div class="fm-bar"><i class="${y.readiness >= 84 ? "good" : "blue"}" style="width:${y.readiness}%"></i></div>
                  </td>
                  <td><button class="fm-btn sm ${refRen ? "" : "primary"}" onclick="sendAction('renew_cotia_contract',{youth_id:${y.id}})">Renovar</button></td>
                </tr>`;
              }).join("")}
            </tbody>
          </table>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Histórico de Promoções (Decisão do Técnico)</span></div>
        <div class="fm-panel-body">
          ${(fb.cotia_promoted_log || []).length ? fb.cotia_promoted_log.map(p => `
            <div class="stat-row">
              <div class="stat-ico g">${p.pos}</div>
              <div><b>${esc(p.name)}</b> (${p.age}a • OVR ${p.ovr}/POT ${p.pot})<div class="muted">Promovido em ${fmtDateBR(p.date)} por ${esc(p.coach)}</div></div>
            </div>
          `).join("") : `<div class="muted">O treinador ainda não promoveu nenhum atleta de Cotia nesta temporada. Use as diretrizes acima se quiser acelerar a integração.</div>`}
        </div>
      </div>
    </div>
  `;
}

// ==========================================================================
// 11. TORCIDA (ESTILO FM), REGRAS, PROBABILIDADES & COLETIVA DE IMPRENSA (v8.2)
// ==========================================================================
function viewTorcida(sub) {
  const s = DATA.state, c = DATA.computed;
  const tv = c.torcida_view || {
    trust: s.metrics.torcida || 56,
    trend: 0,
    profiles: [],
    expectations: {},
    last_5_eval: "",
    ticket_policy: "padrao",
    home_factor_mod: 0,
    home_factor_label: "Clima neutro",
    active_demand: null,
    history: [],
    socio_membros: s.finance.socio_torcedor.membros,
    avg_attendance: c.team_stats?.avg_attendance || 38000,
  };
  const polMap = DATA.catalog.ticket_policies || {
    popular: { label: "Popular (Ingresso Acessível)", price_mult: 0.80, att_mult: 1.14 },
    padrao: { label: "Padrão (Equilíbrio MorumBIS)", price_mult: 1.00, att_mult: 1.00 },
    alto: { label: "Alto (Foco em Renda Máxima)", price_mult: 1.24, att_mult: 0.86 },
  };

  if (sub === "liderancas") {
    const dem = tv.active_demand;
    return `
      <div class="fm-grid-2-1">
        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Lideranças de Torcida &amp; Cobranças</span>${dem ? `<span class="tag-pill bad">Demanda Ativa</span>` : `<span class="tag-pill good">Sem Crise Aberta</span>`}</div>
          <div class="fm-panel-body">
            ${dem ? `
              <div class="budget-row" style="border-color:rgba(217,30,42,0.45)">
                <div class="between"><b>${esc(dem.title)}</b><span class="tag-pill warn">${esc(dem.group || dem.leader || "Lideranças")}</span></div>
                <p class="mt10">${esc(dem.body || dem.text || "")}</p>
                <div class="flex-row mt10" style="flex-wrap:wrap;gap:8px">
                  <button class="fm-btn primary sm" onclick="sendAction('respond_fan_demand',{mode:'dialogar'})">Dialogar (+2 Torcida, +1 Gov.)</button>
                  <button class="fm-btn good sm" onclick="sendAction('respond_fan_demand',{mode:'atender'})">Atender Demanda (+7 Torcida, -2 Gov.)</button>
                  <button class="fm-btn sm" onclick="sendAction('respond_fan_demand',{mode:'enfrentar'})">Enfrentar Publicamente (-4 Torcida, +3 Gov.)</button>
                </div>
              </div>
            ` : `<div class="muted" style="margin-bottom:12px">Nenhuma cobrança formal das lideranças no momento. Derrotas em clássicos, séries negativas ou ingresso caro podem acionar reuniões de pressão.</div>`}
            <div class="fm-panel-hdr" style="padding:8px 0;border-top:1px solid var(--border-subtle)"><span class="fm-panel-title">Histórico de Interações (${(tv.history || []).length})</span></div>
            ${(tv.history || []).length ? tv.history.map(h => `
              <div class="factor-row">
                <div><b>${esc(h.title)}</b><div class="muted">${fmtDateBR(h.date)} • ${esc(h.result || "")}</div></div>
                <span class="tag-pill blue">${esc(h.mode || "dialogar")}</span>
              </div>
            `).join("") : `<div class="muted">Nenhum registro de cobrança atendida/enfrentada ainda.</div>`}
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Política de Ingressos (MorumBIS)</span></div>
          <div class="fm-panel-body">
            <p class="muted" style="margin-bottom:10px">Define preço médio do bilhete, taxa de ocupação e impacto direto na satisfação da arquibancada.</p>
            ${Object.entries(polMap).map(([k, info]) => `
              <div class="budget-row" style="border-color:${tv.ticket_policy === k ? "#22c55e" : "var(--border)"}">
                <div class="between"><b>${esc(info.label)}</b>${tv.ticket_policy === k ? `<span class="tag-pill good">Ativa</span>` : `<button class="fm-btn sm primary" onclick="sendAction('set_ticket_policy',{policy:'${k}'})">Aplicar</button>`}</div>
              </div>
            `).join("")}
          </div>
        </div>
      </div>`;
  }

  const conf = Number(tv.trust || 56);
  const barCol = conf >= 68 ? "#22c55e" : conf >= 46 ? "#3b82f6" : conf >= 34 ? "#f59e0b" : "#ef4444";
  const profEntries = Array.isArray(tv.profiles) ? tv.profiles : Object.values(tv.profiles || {});
  const expMap = tv.expectations || {};
  const expRows = [
    ["Paulistão", expMap.paulistao || "Semifinal"],
    ["Brasileirão", expMap.brasileirao || "G6 (Libertadores)"],
    ["Copa do Brasil", expMap.copa_brasil || "Quartas de Final"],
    ["Continental", expMap.continental || "Oitavas de Final"],
  ];
  return `
    <div class="fm-grid-3" style="margin-bottom:12px">
      <div class="fm-panel"><div class="fm-panel-body">
        <div class="muted">Termômetro de Confiança da Torcida</div>
        <div class="torcida-gauge-wrap mt10">
          <div class="torcida-score num" style="color:${barCol}">${conf}</div>
          <div style="flex:1">
            <div class="torcida-track"><div class="torcida-fill" style="width:${conf}%;background:${barCol}"></div></div>
            <div class="between muted" style="font-size:11px;margin-top:4px">
              <span>Tendência: <b>${tv.trend >= 0 ? "+" : ""}${tv.trend}</b></span>
              <span>Pilar Confiança RC: <b>${conf}/100</b></span>
            </div>
          </div>
        </div>
      </div></div>
      <div class="fm-panel"><div class="fm-panel-body">
        <div class="muted">Fator Casa Dinâmico (MorumBIS)</div>
        <div class="kpi-big num" style="color:${tv.home_factor_mod >= 0 ? "var(--green)" : "#ff8a90"}">${tv.home_factor_mod >= 0 ? "+" : ""}${Number(tv.home_factor_mod).toFixed(2).replace(".", ",")}</div>
        <div class="muted">${esc(tv.home_factor_label)} • Público médio: <b>${Math.round(tv.avg_attendance || 44200).toLocaleString("pt-BR")}</b></div>
      </div></div>
      <div class="fm-panel"><div class="fm-panel-body">
        <div class="muted">Sócio-Torcedor &amp; Momento</div>
        <div class="kpi-big num">${Number(tv.socio_membros || s.finance.socio_torcedor.membros).toLocaleString("pt-BR")}</div>
        <div class="muted mt10">${esc(tv.last_5_eval || "Temporada em andamento.")}</div>
      </div></div>
    </div>

    <div class="fm-grid-2">
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Perfis da Torcida Tricolor (Segmentação)</span><button class="fm-btn sm" onclick="goScreen('inbox','feed')">Rede Social</button></div>
        <div class="fm-panel-body">
          ${profEntries.map(p => `
            <div class="torcida-profile-row">
              <div><b>${esc(p.label)}</b><div class="muted" style="font-size:10.5px">${p.share}% da base</div></div>
              <div class="fm-bar" style="height:8px"><i class="${p.mood >= 65 ? "good" : p.mood >= 45 ? "blue" : "warn"}" style="width:${p.mood}%"></i></div>
              <b class="num">${p.mood}/100</b>
            </div>
          `).join("")}
        </div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Expectativas da Torcida na Temporada</span><button class="fm-btn sm" onclick="setSubTab('liderancas')">Lideranças</button></div>
        <div class="fm-panel-body">
          ${expRows.map(([cName, tgt]) => `
            <div class="factor-row">
              <div><b>${esc(cName)}</b><div class="muted">Meta da arquibancada: ${esc(tgt)}</div></div>
              <span class="tag-pill blue">Monitorada</span>
            </div>
          `).join("")}
        </div>
      </div>
    </div>`;
}

function openCompRulesModal(compKey) {
  const fmts = DATA?.catalog?.competition_formats || {};
  const f = fmts[compKey];
  if (!f) return;
  const body = document.getElementById("rules-modal-body");
  const roundsTxt = f.rounds_first_phase ? `${f.rounds_first_phase} rodadas (1ª fase)` : "Mata-mata eliminatório";
  const tbTxt = Array.isArray(f.tiebreakers) ? f.tiebreakers.join(", ") : String(f.tiebreakers || "—");
  const zonesHtml = Array.isArray(f.zones) && f.zones.length
    ? `<ul style="margin:4px 0 0 18px;padding:0;font-size:12px;color:#d6cfd5">${f.zones.map(z => `<li style="margin-bottom:3px">${esc(z)}</li>`).join("")}</ul>`
    : `<span class="muted">—</span>`;
  body.innerHTML = `
    <div class="between" style="margin-bottom:10px">
      <div><h3 style="margin:0">${esc(f.title || f.name || compKey)}</h3><div class="muted">${esc(f.organizer || "")}${f.organizer ? " • " : ""}${esc(f.teams)} clubes • ${esc(roundsTxt)}</div></div>
      <button class="fm-btn sm" onclick="document.getElementById('modal-rules').classList.remove('show')">×</button>
    </div>
    <div class="budget-effect" style="margin-bottom:8px"><b>Formato:</b> ${esc(f.summary || f.format || "—")}</div>
    <div class="factor-row"><span>Critérios de Desempate</span><b>${esc(tbTxt)}</b></div>
    <div style="margin-top:8px;padding:8px 10px;background:rgba(255,255,255,0.03);border-radius:6px">
      <b style="font-size:12px">Zonas de Classificação, Acesso e Rebaixamento</b>
      ${zonesHtml}
    </div>
    <div class="budget-effect mt10"><b>Premiações &amp; Bicho:</b> ${esc(f.prizes_summary || f.prizes || "—")}</div>
    <div class="modal-actions mt10"><button class="fm-btn primary" onclick="document.getElementById('modal-rules').classList.remove('show')">Fechar</button></div>
  `;
  document.getElementById("modal-rules").classList.add("show");
}

function openProbsModal() {
  const mm = DATA?.computed?.match_model;
  const nxt = DATA?.computed?.next_fixture;
  if (!mm) return;
  const iv = mm.pre_game_intervals || {
    spfc_range: [72, 76], opp_range: [68, 72], margin_error: 2, analysis_quality: "Moderada",
    win_band: [38, 46], draw_band: [24, 30], loss_band: [28, 36], items: [],
  };
  const body = document.getElementById("probs-modal-body");
  body.innerHTML = `
    <div class="between" style="margin-bottom:10px">
      <div><h3 style="margin:0">Probabilidades do Próximo Jogo</h3><div class="muted">${nxt ? `${esc(nxt.comp_name)} • vs ${esc(getClubDisplayName(nxt.opp))}` : "Panorama do Elenco"} • Precisão da Análise: <b>${esc(iv.analysis_quality)} (±${iv.margin_error})</b></div></div>
      <button class="fm-btn sm" onclick="document.getElementById('modal-probs').classList.remove('show')">×</button>
    </div>
    <div class="fm-grid-3" style="margin-bottom:12px">
      <div class="budget-row" style="margin:0;text-align:center"><div class="muted">Vitória ${esc(getClubDisplayName("São Paulo"))}</div><b class="num" style="font-size:18px;color:var(--green)">${iv.win_band[0]}–${iv.win_band[1]}%</b></div>
      <div class="budget-row" style="margin:0;text-align:center"><div class="muted">Empate</div><b class="num" style="font-size:18px;color:var(--amber)">${iv.draw_band[0]}–${iv.draw_band[1]}%</b></div>
      <div class="budget-row" style="margin:0;text-align:center"><div class="muted">Derrota</div><b class="num" style="font-size:18px;color:#ff8a90">${iv.loss_band[0]}–${iv.loss_band[1]}%</b></div>
    </div>
    <div class="between" style="padding:8px 10px;background:rgba(255,255,255,0.03);border-radius:6px;margin-bottom:10px;font-size:12.5px">
      <span>Força Estimada <b>${esc(getClubDisplayName("São Paulo"))}</b>: <b class="num">${iv.spfc_range[0]}–${iv.spfc_range[1]}</b></span>
      <span>Força Estimada <b>${esc(nxt ? getClubDisplayName(nxt.opp) : "Adversário")}</b>: <b class="num">${iv.opp_range[0]}–${iv.opp_range[1]}</b></span>
    </div>
    <div class="fm-panel" style="margin:0">
      <div class="fm-panel-body tight">
        ${(iv.items || []).map(it => `
          <div class="prob-interval-row">
            <span><b>${esc(it.label)}</b></span>
            <div class="flex-row"><b class="num">${esc(it.range)}</b><span class="tag-pill ${it.status === "Favorável" ? "good" : it.status === "Neutro" ? "blue" : "bad"}">${esc(it.status)}</span></div>
          </div>
        `).join("")}
      </div>
    </div>
    <div class="modal-actions mt10"><button class="fm-btn primary" onclick="document.getElementById('modal-probs').classList.remove('show')">Fechar</button></div>
  `;
  document.getElementById("modal-probs").classList.add("show");
}

function openPressConferenceModal() {
  const pc = DATA?.state?.press_conference;
  if (!pc) return;
  LAST_PRESS_SHOWN_ID = pc.id;
  const qs = pc.questions || [];
  PRESS_ANSWERS = qs.map(() => "pragmatico");
  const postures = Object.entries(pc.postures || {});
  const body = document.getElementById("press-modal-body");
  body.innerHTML = `
    <div class="between" style="margin-bottom:10px">
      <div class="flex-row" style="gap:10px">
        ${typeof renderPresidentAvatar === "function" ? renderPresidentAvatar(38, DATA.state.president) : ""}
        <div><h3 style="margin:0">${esc(pc.title)}</h3><div class="muted">${esc(pc.subtitle)}</div></div>
      </div>
      <button class="fm-btn sm" onclick="submitPressConference(true)">Delegar à Comunicação</button>
    </div>
    ${qs.map((q, idx) => `
      <div class="press-q-card">
        <div class="muted" style="font-size:11px">${esc(q.reporter)}</div>
        <div style="font-weight:600;margin-top:3px">"${esc(q.text)}"</div>
        <div class="press-posture-grid">
          ${postures.map(([pk, pv]) => `
            <button type="button" id="press-btn-${idx}-${pk}" class="press-posture-btn ${PRESS_ANSWERS[idx] === pk ? "active" : ""}" onclick="selectPressPosture(${idx},'${pk}')">
              <b>${esc(pv.label)}</b>
              <div class="muted" style="font-size:10.5px;margin-top:2px">${esc(pv.desc)}</div>
            </button>
          `).join("")}
        </div>
      </div>
    `).join("")}
    <div class="modal-actions mt10">
      <button class="fm-btn" onclick="submitPressConference(true)">Pular / Delegar</button>
      <button class="fm-btn primary" onclick="submitPressConference(false)">Concluir Coletiva</button>
    </div>
  `;
  document.getElementById("modal-press").classList.add("show");
}

function selectPressPosture(qIdx, posture) {
  PRESS_ANSWERS[qIdx] = posture;
  document.querySelectorAll(`[id^="press-btn-${qIdx}-"]`).forEach(el => el.classList.remove("active"));
  const activeEl = document.getElementById(`press-btn-${qIdx}-${posture}`);
  if (activeEl) activeEl.classList.add("active");
}

async function submitPressConference(delegated) {
  document.getElementById("modal-press").classList.remove("show");
  await sendAction("answer_press_conference", { answers: PRESS_ANSWERS, delegated: Boolean(delegated) });
}

// Inicializa
loadState();
