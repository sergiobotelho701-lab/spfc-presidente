/* ==========================================================================
   PRESIDENTE TRICOLOR v6 — Frontend SPA estilo Football Manager 24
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
let SELECTED_SPOT = null;         // {category, id} selecionado no SVG 2D Camisa/MorumBIS
let BUDGET_DRAFT_LOCAL = null;    // valores atuais nos sliders da janela de Nov–Dez
let BUDGET_SALES_LOCAL = 180.0;
let FIN_COMP_MODE = "receitas";   // "receitas" | "despesas" no donut interativo
let FIN_BUD_MODE = "areas";       // "areas" | "execucao" no bloco de orçamento
let HIGHLIGHT_TARGET = null;      // data-dl alvo para destaque pós-deep-link
let LAST_CABINET_SHOWN_ID = null; // controla abertura automática única do modal de Gabinete

const MONTHS_PT = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"];
const MONTHS_FULL = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"];

const SCREEN_META = {
  home: { title: "Início", tabs: [["resumo", "Visão Geral"], ["noticias", "Bastidores & Diário"]] },
  inbox: { title: "Caixa de Entrada", tabs: [["mensagens", "Mensagens & Pendências"], ["feed", "Feed do Clube"]] },
  calendario: { title: "Calendário", tabs: [["mensal", "Calendário Mês a Mês"], ["lista", "Todos os Jogos do Ano"]] },
  conselho: { title: "Conselho Deliberativo", tabs: [["parlamento", "Parlamento (260)"], ["lista", "Busca Nominal & Mesa"], ["votacoes", "Atas de Votações"]] },
  poderes: { title: "Poderes & Diretoria", tabs: [["ca", "Conselho de Administração"], ["executiva", "Diretoria Executiva"], ["sociais", "Diretorias Sociais"], ["orgaos", "Consultivo & Fiscal"]] },
  estatuto: { title: "Estatuto & Reformas", tabs: [["reformas", "Propor Reformas (Art. 145)"], ["vigente", "Estatuto Vigente"]] },
  financas: {
    title: "Finanças & Orçamento",
    hideSubbar: true,
    tabs: [
      ["visao", "Visão Geral & Fluxo"],
      ["dividas", "Dívidas, FIDC & Comercial"],
      ["glossario", "Glossário & Regras"],
    ],
  },
  elenco: { title: "Elenco Profissional", tabs: [["plantel", "Plantel & Intangível"], ["dm", "Físico & DM"]] },
  tecnico: { title: "Técnico & Tática", tabs: [["plano", "Tática do Treinador & Probabilidades"], ["ultimo", "Último Jogo"], ["mercado_tec", "Trocar Treinador"]] },
  competicoes: { title: "Competições", tabs: [["brasileirao", "Brasileirão"], ["paulistao", "Paulistão"], ["copa_brasil", "Copa do Brasil"], ["continental", "Continental"], ["arquivo", "Arquivo Histórico"]] },
  mercado: { title: "Mercado & Scout", tabs: [["scout", "Relatório Mensal do Scout"], ["chefe", "Departamento de Scout"], ["propostas", "Propostas de Venda"]] },
  cotia: { title: "Base de Cotia", tabs: [["academia", "Safra Sub-20 & Promoções"]] },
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
};

function tip(label, key, showIcon = false) {
  return `<span class="fm-tip" data-tip-key="${key}" tabindex="0">${label}${showIcon ? `<span class="fm-tip-q">?</span>` : ""}</span>`;
}

// Anotador seguro de Glossário Inline para Feed de Notícias, Toasts e Briefings (v6)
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

// ---------------- Utilitários ----------------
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

function showToast(msgs, isErr = false) {
  const area = document.getElementById("toast-area");
  if (!msgs || !msgs.length) return;
  area.innerHTML = `<div class="fm-toast ${isErr ? "err" : ""}">
    <div>${msgs.map(m => `<div>• ${annotateFinancialTerms(m)}</div>`).join("")}</div>
    <button onclick="document.getElementById('toast-area').innerHTML=''">✕</button>
  </div>`;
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

// ---------------- Modal de Evento de Gabinete (v6) ----------------
function tradeOffChipClass(txt) {
  const s = String(txt || "");
  if (s.includes("⚠") || s.includes("Risco") || s.includes("Abre mão") || s.includes("R$ 0")) return "warn";
  if ((s.startsWith("+R$") && (s.includes("Custo") || s.includes("Folha"))) || s.includes("Atraso")) return "neg";
  if (s.startsWith("-R$") && s.includes("Custo")) return "pos";
  if (s.startsWith("+")) return "pos";
  if (s.startsWith("-")) return "neg";
  return "";
}

function openCabinetModal() {
  const ev = DATA?.state?.cabinet?.active;
  const modal = document.getElementById("modal-cabinet");
  const body = document.getElementById("cabinet-modal-body");
  if (!ev || !modal || !body) return;
  const dl = ev.days_left ?? ev.urgencyDays ?? 5;
  body.innerHTML = `
    <div class="cab-meta-row">
      <div class="flex-row">
        <span class="cab-cat-pill ${esc(ev.category)}">${esc(ev.category)}</span>
        <span class="muted">Remetente: <b style="color:#fff">${esc(ev.senderRole)}</b></span>
      </div>
      <div class="flex-row">
        <span class="tag-pill warn">Prazo: ${dl} dia(s)</span>
        <button class="icon-close" title="Minimizar para consultar telas" onclick="closeCabinetModal()">✕</button>
      </div>
    </div>
    <h3 style="font-size:19px;margin:4px 0 10px">${esc(ev.title)}</h3>
    <div class="cab-briefing">${annotateFinancialTerms(ev.briefing)}</div>
    <div class="cab-options-list">
      ${ev.options.map(opt => `
        <button class="cab-option-card" onclick="resolveCabinetEvent('${esc(opt.id)}')">
          <div class="cab-opt-title">
            <span>${esc(opt.label)}</span>
            ${opt.delayedConsequence ? `<span class="tag-pill warn" style="font-size:10px">Repercussão futura possível</span>` : ""}
          </div>
          <div class="cab-opt-summary">${annotateFinancialTerms(opt.summary)}</div>
          <div class="cab-advisor">${annotateFinancialTerms(opt.advisorNote)}</div>
          <div class="cab-tradeoffs">
            ${(opt.visibleTradeoffs || []).map(tr => `<span class="cab-chip ${tradeOffChipClass(tr)}">${esc(tr)}</span>`).join("")}
          </div>
        </button>
      `).join("")}
    </div>
    <div class="between mt12" style="padding-top:10px;border-top:1px solid var(--border-subtle)">
      <span class="muted" style="font-size:11px">Toda opção envolve ganhos e custos em dimensões diferentes. Você pode minimizar para inspecionar o clube antes de decidir.</span>
      <div class="flex-row">
        <button class="fm-btn sm" onclick="closeCabinetModal()">Inspecionar Clube</button>
        ${dl > 1 && !ev.deferred ? `<button class="fm-btn sm" onclick="deferCabinetEvent()">Adiar (${dl}d)</button>` : ""}
      </div>
    </div>
  `;
  modal.classList.add("show");
  LAST_CABINET_SHOWN_ID = `${ev.id}_${ev.created_date || ""}`;
}

function closeCabinetModal() {
  const modal = document.getElementById("modal-cabinet");
  if (modal) modal.classList.remove("show");
}

async function resolveCabinetEvent(optionId) {
  closeCabinetModal();
  await sendAction("resolve_cabinet_event", { option_id: optionId });
}

async function deferCabinetEvent() {
  closeCabinetModal();
  await sendAction("defer_cabinet_event", {});
}

// ---------------- Ações da API & Botão Continuar Inteligente ----------------
async function loadState() {
  DATA = await api("/api/state");
  CAL_MONTH = Number(DATA.state.date.split("-")[1]);
  syncLocalBudgetDraft(true);
  renderAll();
}

function handleContinueClick() {
  if (!DATA || DATA.state.game_over) return;
  const tasks = DATA.computed.blocking_tasks || [];
  if (tasks.length > 0) {
    const first = tasks[0];
    if (first.open_cabinet_modal) {
      openCabinetModal();
    } else {
      deepLink(first.screen, first.sub, first.target);
    }
    return;
  }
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
    }
    showToast(res.messages, !res.ok);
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
}

async function sendAction(kind, extra = {}) {
  const res = await api("/api/action", { kind, ...extra });
  if (res.data) DATA = res.data;
  showToast(res.messages, !res.ok);
  renderAll();
}

function openNewGame() { document.getElementById("modal-new").classList.add("show"); }
function closeNewGame() { document.getElementById("modal-new").classList.remove("show"); }
async function startNewGame() {
  const res = await api("/api/new_game", {
    president: document.getElementById("in-pres").value,
    vice: document.getElementById("in-vice").value,
  });
  closeNewGame();
  if (res.data) {
    DATA = res.data;
    CAL_MONTH = Number(DATA.state.date.split("-")[1]);
    COMP_YEAR = "current";
    SELECTED_COUNCILOR_ID = null;
    LAST_CABINET_SHOWN_ID = null;
    closeCabinetModal();
    syncLocalBudgetDraft(true);
  }
  showToast(res.messages);
  goScreen("home");
}

function syncLocalBudgetDraft(force = false) {
  if (!DATA) return;
  const bw = DATA.state.finance.budget_window;
  if (bw && bw.open && bw.draft && (force || !BUDGET_DRAFT_LOCAL)) {
    BUDGET_DRAFT_LOCAL = {};
    DATA.catalog.budget_specs.forEach(sp => { BUDGET_DRAFT_LOCAL[sp.key] = Number(bw.draft[sp.key] ?? sp.ref); });
    BUDGET_SALES_LOCAL = Number(bw.draft["Venda de atletas"] ?? 180);
  } else if (!bw || !bw.open) {
    BUDGET_DRAFT_LOCAL = null;
  }
}

// ---------------- Renderização Principal ----------------
function renderAll() {
  if (!DATA) return;
  const s = DATA.state, c = DATA.computed;
  syncLocalBudgetDraft(false);

  document.querySelectorAll("#sb-nav .sb-item").forEach(b => b.classList.toggle("active", b.dataset.screen === SCREEN));
  const badge = document.getElementById("sb-inbox-badge");
  if (c.inbox_count > 0) { badge.style.display = "inline-block"; badge.textContent = c.inbox_count; }
  else { badge.style.display = "none"; }

  document.getElementById("sb-cash").textContent = fmtM(s.finance.cash);
  document.getElementById("sb-cd").textContent = `${c.cd_approval}%`;
  document.getElementById("sb-gov").textContent = `${s.metrics.governanca}/100`;

  initHoverTooltips();
  const meta = SCREEN_META[SCREEN];
  document.getElementById("tb-title").textContent = meta.title;
  document.getElementById("tb-sub").textContent = `${s.president} — São Paulo FC • Mandato ${s.mandate_start_year}–${s.mandate_end_year}`;
  document.getElementById("tb-date").textContent = fmtDateFM(s.date);
  document.getElementById("tb-week").textContent = `Temp. ${s.season} • Ver Calendário`;
  document.getElementById("btn-back").disabled = NAV_IDX <= 0;
  document.getElementById("btn-fwd").disabled = NAV_IDX >= NAV_HIST.length - 1;

  // Botão Continuar Inteligente (v6: bloqueadores transformam em 'Responder Pendência (N)')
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
    <div class="tb-pill ${cdTone}">CD <b>${c.cd_approval}%</b></div>
  `;

  const validTabs = meta.tabs.map(t => t[0]);
  const curSub = validTabs.includes(SUBTAB[SCREEN]) ? SUBTAB[SCREEN] : meta.tabs[0][0];
  SUBTAB[SCREEN] = curSub;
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

  // Banners urgentes
  const bSlot = document.getElementById("banner-slot");
  const cabActive = s.cabinet && s.cabinet.active;
  if (s.game_over) {
    bSlot.innerHTML = `<div class="fm-urgent-banner">
      <div class="tag">Encerramento de Mandato</div>
      <h3>${esc(s.game_over.title)}</h3>
      <p>${annotateFinancialTerms(s.game_over.detail)}</p>
      <button class="fm-btn primary" onclick="openNewGame()">Iniciar Novo Mandato</button>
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
  } else if (cabActive) {
    const dl = cabActive.days_left ?? cabActive.urgencyDays ?? 5;
    bSlot.innerHTML = `<div class="fm-urgent-banner" style="padding:10px 14px;border-left-color:#f59e0b" data-dl="dl-cabinet-modal">
      <div class="between">
        <div>
          <div class="tag" style="color:#fcd34d">Evento de Gabinete [${esc(cabActive.category)}] • Prazo: ${dl} dia(s)</div>
          <b>${esc(cabActive.title)}</b> <span class="muted">(${esc(cabActive.senderRole)})</span>
        </div>
        <button class="fm-btn primary" onclick="openCabinetModal()">Responder Dilema →</button>
      </div>
    </div>`;
    const cabKey = `${cabActive.id}_${cabActive.created_date || ""}`;
    if (!cabActive.deferred && LAST_CABINET_SHOWN_ID !== cabKey) {
      openCabinetModal();
    }
  } else if (s.finance.budget_window.open && SCREEN !== "financas") {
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
  else if (SCREEN === "elenco") root.innerHTML = viewElenco(curSub);
  else if (SCREEN === "tecnico") root.innerHTML = viewTecnico(curSub);
  else if (SCREEN === "competicoes") root.innerHTML = viewCompeticoes(curSub);
  else if (SCREEN === "mercado") root.innerHTML = viewMercado(curSub);
  else if (SCREEN === "cotia") root.innerHTML = viewCotia();
}

// ==========================================================================
// 1. TELA INÍCIO (FM24)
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

function viewHome(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football;
  if (sub === "noticias") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Diário Oficial &amp; Bastidores do MorumBIS</span></div>
      <div class="fm-panel-body">
        ${s.news.map(n => `<div class="stat-row"><span class="tag-pill">${esc(n.cat)}</span><div style="flex:1">${annotateFinancialTerms(n.text)}<div class="muted">${fmtDateBR(n.date)}</div></div></div>`).join("")}
      </div>
    </div>`;
  }

  const nxt = c.next_fixture;
  const mm = c.match_model, plan = mm.plan, probs = mm.probs;
  const eff = c.budget_effects, ts = c.team_stats;
  const injured = fb.squad.filter(p => p.injured > 0);
  const comps = fb.competitions;
  const spPau = comps.paulistao.table["São Paulo"];
  const recent = fb.history.slice(0, 3).reverse();
  const upc = c.upcoming_fixtures.slice(0, 4);

  // Convenção universal: Mandante SEMPRE à esquerda, Visitante SEMPRE à direita
  const spfcSideHtml = nxt ? `
    <div class="mh-side spfc-highlight">
      <div class="spfc-crest lg"><div class="crest-top">SPFC</div><div class="crest-stripes"><i class="r"></i><i class="w"></i><i class="b"></i></div></div>
      <b>São Paulo <span class="spfc-mini-tag" title="Seu Clube"></span></b>
      <span>${nxt.home ? "Mandante" : "Visitante"} • ${esc(fb.coach.name)} (${plan.formation})</span>
    </div>` : "";
  const oppSideHtml = nxt ? `
    <div class="mh-side">
      <div class="opp-crest">${abbr(nxt.opp)}</div>
      <b>${esc(nxt.opp)}</b>
      <span>${nxt.home ? "Visitante" : "Mandante"} • F ${nxt.opp_str} • ${plan.opp_style_label}</span>
    </div>` : "";
  const leftSideHtml = nxt ? (nxt.home ? spfcSideHtml : oppSideHtml) : "";
  const rightSideHtml = nxt ? (nxt.home ? oppSideHtml : spfcSideHtml) : "";

  const leftProb = probs ? (nxt.home ? probs.win : probs.loss) : 0;
  const rightProb = probs ? (nxt.home ? probs.loss : probs.win) : 0;
  const leftXg = probs ? (nxt.home ? probs.xg_sp : probs.xg_opp) : 0;
  const rightXg = probs ? (nxt.home ? probs.xg_opp : probs.xg_sp) : 0;
  const leftTeamLbl = nxt ? (nxt.home ? "São Paulo" : nxt.opp) : "";
  const rightTeamLbl = nxt ? (nxt.home ? nxt.opp : "São Paulo") : "";

  return `
    <div class="fm-hero-grid">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Agenda (Mandante × Visitante)</span>
          <button class="fm-btn sm" onclick="openCalendarScreen()">Calendário</button>
        </div>
        <div class="fm-panel-body tight">
          ${recent.map(h => {
            const ht = h.home_team || (h.home ? "São Paulo" : h.opp);
            const at = h.away_team || (h.home ? h.opp : "São Paulo");
            const lbl = h.home
              ? `<b class="spfc-inline">SPFC</b> × ${esc(at)}`
              : `${esc(ht)} × <b class="spfc-inline">SPFC</b>`;
            return `<div class="fx-row">
              <span class="muted">${h.date.slice(8)}/${h.date.slice(5, 7)}</span>
              <span class="muted">${h.home ? "M" : "V"}</span>
              <span>${lbl}</span>
              <span><i class="fx-dot ${h.res}"></i> <b class="num">${esc(h.score)}</b></span>
            </div>`;
          }).join("")}
          ${upc.map(u => {
            const lbl = u.home
              ? `<b class="spfc-inline">SPFC</b> × ${esc(u.opp)}`
              : `${esc(u.opp)} × <b class="spfc-inline">SPFC</b>`;
            return `<div class="fx-row">
              <span class="muted">${u.date.slice(8)}/${u.date.slice(5, 7)}</span>
              <span class="tag-pill">${u.tag}</span>
              <span>${lbl}</span>
              <span class="muted">F ${u.opp_str}</span>
            </div>`;
          }).join("")}
        </div>
      </div>

      <div class="match-hero">
        <div class="mh-top">
          <div class="mh-comp">${nxt ? `${esc(nxt.comp_name)} • ${fmtDateBR(nxt.date)}` : "Sem Jogo Agendado"}</div>
          ${nxt ? `
            <div class="mh-teams">
              ${leftSideHtml}
              <div class="mh-vs">
                <div class="vs-tag">VS</div>
                <div class="vs-loc">${nxt.home ? (s.commercial.next_home_alt_stadium > 0 ? `<span style="color:var(--amber)">Arena Alt. (Show)</span>` : "MorumBIS") : `Mando: ${esc(nxt.opp)}`}</div>
                <div class="muted">${plan.style_label} • ${plan.mentality_label}</div>
              </div>
              ${rightSideHtml}
            </div>
          ` : `<div style="padding:36px 0;color:#ccc">Calendário esportivo concluído nesta temporada.</div>`}
        </div>
        ${probs ? `
          <div class="prob-bar-wrap">
            <div class="prob-labels num">
              <span style="color:${nxt.home ? "var(--green)" : "#ff8a90"}"><b>${esc(leftTeamLbl)} ${leftProb}%</b> (λ ${leftXg})</span>
              <span style="color:var(--amber)">Empate ${probs.draw}%</span>
              <span style="color:${nxt.home ? "#ff8a90" : "var(--green)"}"><b>${esc(rightTeamLbl)} ${rightProb}%</b> (λ ${rightXg})</span>
            </div>
            <div class="prob-track">
              <div class="${nxt.home ? "prob-w" : "prob-l"}" style="width:${leftProb}%"></div>
              <div class="prob-d" style="width:${probs.draw}%"></div>
              <div class="${nxt.home ? "prob-l" : "prob-w"}" style="width:${rightProb}%"></div>
            </div>
          </div>
        ` : ""}
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Boletim Médico &amp; Gabinete</span>
          <button class="fm-btn sm" onclick="goScreen('inbox')">Inbox (${c.inbox_count})</button>
        </div>
        <div class="fm-panel-body">
          <div class="stat-row">
            <div class="stat-ico ${injured.length ? "r" : "g"}">${injured.length}</div>
            <div><b>Departamento Médico</b><div class="muted">${injured.length ? injured.slice(0, 3).map(p => `${p.name} (${p.injured}J)`).join(", ") : "Nenhum atleta lesionado."}</div></div>
          </div>
          <div class="stat-row">
            <div class="stat-ico ${c.ilc.tone === "bad" || s.finance.transfer_ban || !s.finance.cnd_valid ? "r" : c.ilc.tone === "warn" ? "a" : "g"}">${c.ilc.ilc.toFixed(2).replace(".", ",")}</div>
            <div><b>Liquidez (ILC) &amp; Riscos</b><div class="muted">${s.finance.transfer_ban ? "TRANSFER BAN FIFA ATIVO!" : !s.finance.cnd_valid ? "SEM CND — Cotia sem Lei de Incentivo!" : `Rating ${c.credit_rating.grade} • Juros ${fmtM(c.monthly_interest)}/mês`}</div></div>
          </div>
          <div class="stat-row">
            <div class="stat-ico ${c.unread_messages > 0 ? "a" : "b"}">${c.unread_messages}</div>
            <div><b>Mensagens &amp; Scout</b><div class="muted">${c.unread_messages > 0 ? `${c.unread_messages} mensagem(ns) aguardando resposta.` : `Scout (${c.scout_capacity}/100): ${fb.scout.report.length} atletas no relatório.`}</div></div>
          </div>
        </div>
      </div>
    </div>

    <div class="fm-home-grid">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Brasileirão Série A</span>
          <button class="fm-btn sm" onclick="goScreen('competicoes','brasileirao')">Tabela</button>
        </div>
        <div style="padding:6px 10px;border-bottom:1px solid var(--border-subtle)">${buildSparkline(fb.position_history)}</div>
        <div class="fm-panel-body tight scroll-sm">
          <table class="fm-table">
            <thead><tr><th>#</th><th>Clube</th><th>J</th><th>V</th><th>SG</th><th>Pts</th></tr></thead>
            <tbody>
              ${c.brasileirao_table.map((r, i) => {
                const pos = i + 1;
                const cls = r.team === "São Paulo" ? "row-spfc" : pos <= 4 ? "zone-lib" : pos <= 6 ? "zone-pre" : pos >= 17 ? "zone-z4" : "";
                return `<tr class="${cls}"><td>${pos}º</td><td>${esc(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`;
              }).join("")}
            </tbody>
          </table>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Finanças &amp; Orçamento</span>
          <button class="fm-btn sm" onclick="goScreen('financas','visao')">Painel Contábil</button>
        </div>
        <div class="fm-panel-body">
          <div class="between" style="background:var(--bg-panel-deep);padding:8px 10px;border-radius:4px;margin-bottom:8px">
            <div><div class="muted">DRE / Fluxo Caixa</div><b class="num" style="color:${c.dre_summary.resultado_contabil >= 0 ? "var(--green)" : "#ff8a90"}">${fmtSignedM(c.dre_summary.resultado_contabil)}</b></div>
            <div style="text-align:right"><div class="muted">Folha (CLT+Enc.+Img)</div><b class="num">${fmtM(c.monthly_payroll)}/mês</b></div>
          </div>
          ${eff.areas.slice(0, 5).map(a => `
            <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;padding:5px 0;border-bottom:1px solid var(--border-subtle);font-size:11.5px;white-space:nowrap">
              <span style="overflow:hidden;text-overflow:ellipsis">${esc(a.short)}</span>
              <span style="flex-shrink:0"><b class="num">${fmtM(a.allocated)}</b> <span class="tag-pill ${a.tone}">${a.status}</span></span>
            </div>
          `).join("")}
          <div class="muted mt10">Camisa: <b>${fmtM(c.commercial_totals.shirt)}/ano</b> • MorumBIS: <b>${fmtM(c.commercial_totals.stadium)}/ano</b> • RC: <b>${c.commercial_rating ? c.commercial_rating.rc.toFixed(1) : "—"}</b></div>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Estatísticas da Temporada</span>
          <button class="fm-btn sm" onclick="goScreen('tecnico','plano')">Modelo</button>
        </div>
        <div class="fm-panel-body">
          <div class="stat-row"><div class="stat-ico g">${ts.goals_for}</div><div><b>Gols Marcados</b><div class="muted">${ts.matches_played} jogos disputados</div></div></div>
          <div class="stat-row"><div class="stat-ico r">${ts.goals_against}</div><div><b>Gols Sofridos</b><div class="muted">Força DEF ${mm.def} / ATA ${mm.atk}</div></div></div>
          <div class="stat-row"><div class="stat-ico a">${ts.yellow_cards}</div><div><b>Cartões Amarelos</b><div class="muted">Vermelhos: ${ts.red_cards}</div></div></div>
          <div class="stat-row"><div class="stat-ico b">${Math.round(ts.avg_attendance / 1000)}k</div><div><b>Público Médio MorumBIS</b><div class="muted">${ts.avg_attendance.toLocaleString("pt-BR")} pagantes</div></div></div>
          <div class="stat-row"><div class="stat-ico">${mm.overall}</div><div><b>Rating Efetivo do 11</b><div class="muted">Adequação ${mm.avg_suitability}% • Físico ${mm.avg_fitness}%</div></div></div>
        </div>
      </div>

      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Competições &amp; Parlamento</span>
          <button class="fm-btn sm" onclick="goScreen('conselho','parlamento')">CD (260)</button>
        </div>
        <div class="fm-panel-body">
          <div class="stat-row"><div class="stat-ico r">PAU</div><div><b>Paulistão</b><div class="muted">${esc(comps.paulistao.result || `${spPau.pts} pts (${spPau.j}/12J)`)}</div></div></div>
          <div class="stat-row"><div class="stat-ico g">BRA</div><div><b>Brasileirão Série A</b><div class="muted">${c.brasileirao_pos}º lugar • Rodada ${comps.brasileirao.round}/38</div></div></div>
          <div class="stat-row"><div class="stat-ico a">CDB</div><div><b>Copa do Brasil</b><div class="muted">${esc(comps.copa_brasil.result || (comps.copa_brasil.stage_idx < 5 ? comps.copa_brasil.stages[comps.copa_brasil.stage_idx] : "Concluída"))}</div></div></div>
          <div class="stat-row"><div class="stat-ico b">CON</div><div><b>${esc(comps.continental.name)}</b><div class="muted">${esc(comps.continental.result || (comps.continental.ko_stage_idx < 4 && comps.continental.current_pairs.length ? comps.continental.ko_stages[comps.continental.ko_stage_idx] : "Fase de Grupos"))}</div></div></div>
          <div class="stat-row"><div class="stat-ico">${s.politics.impeachment_risk}%</div><div><b>Risco de Destituição</b><div class="muted">Apoio CD: ${c.cd_approval}% • Sócios: ${s.metrics.associados}/100</div></div></div>
        </div>
      </div>
    </div>
  `;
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
                ? `<b class="spfc-inline">${esc(ht)}</b> × ${esc(at)}`
                : `${esc(ht)} × <b class="spfc-inline">${esc(at)}</b>`;
              return `<tr class="${m.date === s.date ? "row-spfc" : ""}">
                <td class="num">${fmtDateBR(m.date)}</td>
                <td><span class="tag-pill">${m.tag}</span></td>
                <td class="muted">${esc(m.subtitle)}</td>
                <td>${matchupHtml}</td>
                <td>${m.played ? `<b class="num">${esc(m.score)}</b>` : `<span class="muted">Agendado</span>`}</td>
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
        return `<div class="cal-chip ${e.tag}" title="${esc(tipTitle)}">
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
        <span class="muted" style="margin-left:auto">Convenção: <b>Mandante × Visitante</b></span>
      </div>
      <div class="cal-grid">
        ${["DOM", "SEG", "TER", "QUA", "QUI", "SEX", "SÁB"].map(w => `<div class="cal-dow">${w}</div>`).join("")}
        ${cells.join("")}
      </div>
    </div>
  </div>`;
}

// ==========================================================================
// 3. CAIXA DE ENTRADA (DEEP-LINKING OBRIGATÓRIO + PENDÊNCIAS BLOQUEANTES)
// ==========================================================================
function messageDeepLinkBtn(m) {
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

function renderMessageCards(msgs) {
  if (!msgs || !msgs.length) return `<div class="muted">Nenhuma mensagem recebida recentemente. Mensagens de conselheiros, membros do CA, técnico e atletas chegam esporadicamente conforme o contexto do clube.</div>`;
  const typeLbl = { ca: "Conselho de Administração", conselheiro: "Conselho Deliberativo", tecnico: "Comissão Técnica", jogador: "Elenco" };
  return msgs.map(m => `
    <div class="msg-card ${m.sender_type} ${m.status !== "pendente" ? "done" : ""}">
      <div class="between">
        <div>
          <span class="tag-pill">${typeLbl[m.sender_type] || m.sender_type}</span>
          <b style="margin-left:6px">${esc(m.sender_name)}</b>
          <span class="muted">• ${esc(m.sender_role)}</span>
        </div>
        <div class="flex-row">
          ${messageDeepLinkBtn(m)}
          <span class="muted">${fmtDateBR(m.date)}</span>
        </div>
      </div>
      <div style="font-weight:700;margin:6px 0 4px">${esc(m.subject)}</div>
      <p style="font-size:12.5px;color:#ddd6dc;margin-bottom:8px">${annotateFinancialTerms(m.body)}</p>
      ${m.status === "pendente" ? `
        <div class="choice-grid">
          ${m.choices.map(ch => `
            <button class="choice-item" onclick="sendAction('reply_message',{msg_id:${m.id},choice_id:'${ch.id}'})">
              <b>${esc(ch.label)}</b><small>${annotateFinancialTerms(ch.hint)}</small>
            </button>
          `).join("")}
        </div>
      ` : `<div class="muted">✓ Respondida: ${annotateFinancialTerms(m.reply_note || "")}</div>`}
    </div>
  `).join("");
}

function viewInbox(sub) {
  const s = DATA.state, c = DATA.computed;
  if (sub === "feed") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Feed Completo do Clube (${s.news.length}) — Passe o mouse sobre termos contábeis</span></div>
      <div class="fm-panel-body">
        ${s.news.map(n => `<div class="stat-row"><span class="tag-pill">${esc(n.cat)}</span><div style="flex:1">${annotateFinancialTerms(n.text)}<div class="muted">${fmtDateBR(n.date)}</div></div></div>`).join("")}
      </div>
    </div>`;
  }

  const blocking = c.blocking_tasks || [];
  const pend = [];
  if (c.ilc.crisis || s.finance.transfer_ban || !s.finance.cnd_valid) {
    const reasons = [];
    if (c.ilc.crisis) reasons.push(`ILC crítico (${c.ilc.ilc.toFixed(2).replace(".", ",")})`);
    if (s.finance.transfer_ban) reasons.push("Transfer Ban FIFA");
    if (!s.finance.cnd_valid) reasons.push("Perda da CND (PROFUT)");
    const fiscalTab = (s.finance.transfer_ban || !s.finance.cnd_valid) ? "dividas" : "visao";
    pend.push({ cat: "Alerta Fiscal", title: reasons.join(" • "), desc: "Risco imediato no caixa, desempenho esportivo ou Cotia. Atue no Painel de Liquidez & 3 Cestas.", action: `deepLink('financas','${fiscalTab}','dl-debt-baskets')`, btn: "Abrir Finanças →" });
  }
  if (s.finance.budget_window.open) {
    pend.push({ cat: "Arts. 129–131", title: `Janela Orçamentária ${s.finance.budget_window.target_year} Aberta`, desc: s.finance.budget_window.last_note, action: "deepLink('financas','visao','dl-budget-window')", btn: "Abrir Orçamento →" });
  }
  if (c.ca_cur_indep < c.ca_req_indep) {
    pend.push({ cat: "Art. 100", title: `Indicar ${c.ca_req_indep - c.ca_cur_indep} Independente(s) ao CA`, desc: "Complete a composição estatutária do Conselho de Administração.", action: "deepLink('poderes','ca','dl-ca-indep')", btn: "Abrir CA →" });
  }
  if (!s.politics.executives.some(e => e.role === "futebol")) {
    pend.push({ cat: "Art. 117 'c'", title: "Contratar Diretor Executivo de Futebol", desc: "A pasta está vaga — submeta o nome ao CA.", action: "deepLink('poderes','executiva','dl-exec-futebol')", btn: "Abrir Executiva →" });
  }
  if (s.politics.pending_reform) {
    const pr = s.politics.pending_reform;
    pend.push({ cat: "Estatuto", title: `Tramitação de Reforma: ${pr.title || pr.id}`, desc: `Etapa atual: ${pr.stage || "Plenário"} (${pr.days_left}d restantes).`, action: "deepLink('estatuto','reformas','dl-statute-vote')", btn: "Abrir Votação →" });
  }
  // Cada oferta comercial com deep-link direto ao seu card!
  (s.commercial.pending_offers || []).forEach(o => {
    const dl = o.days_left ?? 14;
    pend.push({
      cat: "Comercial",
      title: `Patrocínio ${o.brand} — ${o.spot_label} (${fmtM(o.annual_value)}/ano)`,
      desc: `Contrato de ${o.years} ano(s) (total ${fmtM(o.total_value)}) • Expira em ${dl} dia(s). ${o.needs_cd ? "Requer aval do CA e CD." : "Alçada direta da Presidência."}`,
      action: `deepLink('financas','dividas','dl-com-offer-${o.id}')`,
      btn: "Analisar Proposta →",
    });
  });
  // Cada proposta de venda de atleta com deep-link direto ao seu card!
  (s.football.incoming_offers || []).forEach(o => {
    const dl = o.days_left ?? 10;
    pend.push({
      cat: "Mercado",
      title: `Oferta por ${o.player_name} → ${o.buyer} (${fmtM(o.amount)})`,
      desc: `Entrada ${fmtM(o.upfront)} + ${o.months}x ${fmtM(o.monthly)} (elegível para FIDC) • Expira em ${dl} dia(s).`,
      action: `deepLink('mercado','propostas','dl-tr-offer-${o.id}')`,
      btn: "Ir para Mercado →",
    });
  });

  const cabHist = (s.cabinet && s.cabinet.history) || [];

  return `<div class="fm-grid-2-1">
    <div style="display:flex;flex-direction:column;gap:12px">
      ${blocking.length ? `<div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Pendências Bloqueantes — Ação Imediata (${blocking.length})</span>
          <span class="tag-pill bad">Bloqueia Continuar</span>
        </div>
        <div class="fm-panel-body">
          ${blocking.map(t => `
            <div class="blocking-card">
              <div class="between">
                <div><span class="tag-pill warn">${esc(t.category)}</span> <b style="margin-left:5px">${esc(t.title)}</b> <span class="tag-pill bad" style="margin-left:4px">${esc(t.urgency)}</span></div>
                <button class="fm-btn sm primary" onclick="${t.open_cabinet_modal ? "openCabinetModal()" : `deepLink('${t.screen}','${t.sub}','${t.target}')`}">${esc(t.actionLabel)}</button>
              </div>
              <div class="budget-effect" style="margin-top:4px">${annotateFinancialTerms(t.subtitle)}</div>
            </div>
          `).join("")}
        </div>
      </div>` : ""}

      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Mensagens Diretas — Conselheiros, CA, Técnico e Jogadores (${(s.messages || []).length})</span></div>
        <div class="fm-panel-body scroll-box">${renderMessageCards(s.messages || [])}</div>
      </div>

      ${cabHist.length ? `<div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Decisões Recentes de Gabinete (${cabHist.length})</span></div>
        <div class="fm-panel-body tight">
          ${cabHist.slice(0, 6).map(h => `
            <div class="stat-row">
              <span class="cab-cat-pill ${esc(h.category)}">${esc(h.category)}</span>
              <div style="flex:1">
                <b>${esc(h.title)}</b> → <span style="color:#86efac">${esc(h.chosen_label)}</span>
                <div class="muted">${fmtDateBR(h.date)} • ${annotateFinancialTerms(h.effects_summary || "")}</div>
              </div>
            </div>
          `).join("")}
        </div>
      </div>` : ""}
    </div>

    <div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Ações Diretas do Gabinete (${pend.length})</span></div>
      <div class="fm-panel-body">
        ${pend.length ? pend.map(it => `
          <div class="budget-row">
            <div class="between" style="gap:8px">
              <div><span class="tag-pill warn">${esc(it.cat)}</span> <b style="margin-left:5px">${esc(it.title)}</b></div>
              <button class="fm-btn sm primary" style="flex-shrink:0" onclick="${it.action}">${esc(it.btn)}</button>
            </div>
            <div class="budget-effect">${annotateFinancialTerms(it.desc)}</div>
          </div>
        `).join("") : `<div class="muted">Nenhuma pendência acionável no momento.</div>`}
      </div>
    </div>
  </div>`;
}

// ==========================================================================
// 4. CONSELHO DELIBERATIVO — PARLAMENTO DE 260 BOLINHAS (HEMICICLO)
// ==========================================================================
function setParlMode(m) { PARL_MODE = m; renderAll(); }
function selectCouncilor(id) { SELECTED_COUNCILOR_ID = id; renderAll(); }
function setCdFilter(k, v) { CD_FILTER[k] = v; renderAll(); }

function buildParliamentSVG(councilors, factions) {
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

  const facOrder = Object.fromEntries(factions.map((f, i) => [f.id, i]));
  const facColor = Object.fromEntries(factions.map(f => [f.id, f.color || "#999"]));
  const facName = Object.fromEntries(factions.map(f => [f.id, f.name || f.id]));
  const ordered = councilors.slice().sort((a, b) => (facOrder[a.faction] - facOrder[b.faction]) || (a.type === "vitalicio" ? -1 : 1) || (a.id - b.id));

  const dots = ordered.map((m, idx) => {
    const pt = coords[idx] || { x: cx, y: cy };
    const fCol = facColor[m.faction] || "#888";
    const fLbl = facName[m.faction] || m.faction;
    let fill = fCol;
    if (PARL_MODE === "vote") {
      fill = m.last_vote === "Sim" ? "#22c55e" : m.last_vote === "Não" ? "#ef4444" : m.last_vote === "Ausente" ? "#64748b" : m.last_vote === "Impedido" ? "#f59e0b" : "#3f3740";
    } else if (PARL_MODE === "type") {
      fill = m.type === "vitalicio" ? "#f59e0b" : "#3b82f6";
    }
    const sel = m.id === SELECTED_COUNCILOR_ID ? "sel" : "";
    const supColor = m.support >= 60 ? "#86efac" : m.support >= 45 ? "#fcd34d" : "#fca5a5";
    const mandLbl = m.type === "vitalicio" ? "Vitalício" : "Eleito";
    const tipHtml = esc(
      `<div class="parl-tt-hdr"><span class="tt-title" style="margin:0">${esc(m.name)}</span><span style="font-size:10px;color:#aaa">#${m.id}</span></div>` +
      `<div class="parl-tt-row"><span>Bloco Político</span><b><span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:${fCol};margin-right:4px"></span>${esc(fLbl)}</b></div>` +
      `<div class="parl-tt-row"><span>Mandato</span><b>${mandLbl}</b></div>` +
      `<div class="parl-tt-row"><span>Apoio à Gestão</span><b style="color:${supColor}">${Number(m.support).toFixed(1).replace(".", ",")}%</b></div>` +
      (m.last_vote ? `<div class="parl-tt-row"><span>Último Voto</span><b>${esc(m.last_vote)}</b></div>` : "") +
      `<div class="tt-impact" style="margin-top:4px;padding-top:4px">Clique para abrir a ficha detalhada e articulação.</div>`
    );
    return `<circle class="parl-dot ${sel}" cx="${pt.x.toFixed(1)}" cy="${pt.y.toFixed(1)}" r="7.4" fill="${fill}" data-tip-html="${tipHtml}" onclick="selectCouncilor(${m.id})"></circle>`;
  }).join("");

  const vitN = councilors.filter(x => x.type === "vitalicio").length;
  const eleN = councilors.length - vitN;

  return `<svg class="parl-svg" data-dl="dl-hemiciclo" viewBox="0 0 620 315" xmlns="http://www.w3.org/2000/svg">
    ${dots}
    <!-- Escudo SPFC estilizado no centro da base -->
    <g transform="translate(287, 198)">
      <rect width="46" height="46" rx="5" fill="#0f0d0f" stroke="#f5f5f5" stroke-width="2"/>
      <rect x="2" y="2" width="42" height="14" fill="#111"/>
      <text x="23" y="12.5" text-anchor="middle" fill="#fff" font-size="10.5" font-weight="800" font-family="Barlow Condensed, sans-serif">SPFC</text>
      <rect x="2" y="16" width="16" height="28" fill="#d91e2a"/>
      <rect x="18" y="16" width="10" height="28" fill="#ffffff"/>
      <rect x="28" y="16" width="16" height="28" fill="#000000"/>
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
            <thead><tr><th>Data</th><th>Órgão</th><th>Matéria</th><th>Quórum</th><th>Placar</th><th>Resultado</th></tr></thead>
            <tbody>
              ${pol.vote_log.map(v => `
                <tr>
                  <td>${fmtDateBR(v.date)}</td>
                  <td><span class="tag-pill">${esc(v.orgao)}</span></td>
                  <td><b>${esc(v.title)}</b></td>
                  <td class="muted">${esc(v.quorum_label || (v.casting_vote ? "Voto de minerva" : "Maioria"))}</td>
                  <td class="num"><b>${v.yes}</b> × ${v.no}${v.absent != null ? ` <span class="muted">(${v.absent} aus.)</span>` : ""}</td>
                  <td><span class="tag-pill ${v.approved ? "good" : "bad"}">${v.approved ? "APROVADO" : "REJEITADO"}</span></td>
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
                  <td class="muted">${esc(m.role)}</td>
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
  const lastCdVote = pol.vote_log.find(v => v.orgao === "Conselho Deliberativo");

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
          ${buildParliamentSVG(all, pol.factions)}
          ${PARL_MODE === "vote" ? `<div class="muted" style="margin-top:4px">${lastCdVote ? `Última votação: <b>${esc(lastCdVote.title)}</b> (${lastCdVote.yes} Sim • ${lastCdVote.no} Não • ${lastCdVote.absent} Aus/Imp)` : "Nenhuma votação realizada ainda no CD."}</div>` : ""}
          ${PARL_MODE === "type" ? `<div class="muted" style="margin-top:4px"><span class="party-dot" style="background:#f59e0b"></span>Vitalícios (160) &nbsp; <span class="party-dot" style="background:#3b82f6"></span>Eleitos (100)</div>` : ""}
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
                  <td><span class="party-dot" style="background:${f.color}"></span><b>${esc(f.name)}</b></td>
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
                <div class="factor-row"><span>Personalidade</span><span class="muted">Previsto na próxima etapa</span></div>
              </div>
            ` : ""}
          </div>
        </div>

        <div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">Termômetro do Plenário</span></div>
          <div class="fm-panel-body">
            <div class="factor-row"><span>Apoio Médio Geral</span><b class="num">${c.cd_approval}%</b></div>
            <div class="factor-row"><span>Maioria Absoluta (Reformas)</span><b class="num">131 votos</b></div>
            <div class="factor-row"><span>Quórum 2/3 (Destituição)</span><b class="num">174 votos</b></div>
            <div class="factor-row"><span>Quórum 75% (Separação / SAF)</span><b class="num">195 votos</b></div>
            <div class="factor-row"><span>Risco de Destituição</span><b class="num" style="color:${pol.impeachment_risk >= 50 ? "#ff7b82" : "var(--green)"}">${pol.impeachment_risk}%</b></div>
          </div>
        </div>
      </div>
    </div>
  `;
}

// ==========================================================================
// 5. PODERES & DIRETORIA (INTEGRADA COM COMUNICAÇÕES DO CA E CONSELHEIROS)
// ==========================================================================
function viewPoderes(sub) {
  const s = DATA.state, c = DATA.computed, pol = s.politics;
  const roles = DATA.catalog.exec_roles;
  const govMsgs = (s.messages || []).filter(m => m.sender_type === "ca" || m.sender_type === "conselheiro").slice(0, 4);

  if (sub === "executiva") {
    return `<div class="fm-grid-2">
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Diretoria Executiva Contratada (${pol.executives.length}/${s.statute.limite_diretores_exec})</span></div>
        <div class="fm-panel-body tight">
          <table class="fm-table">
            <thead><tr><th>Pasta</th><th>Profissional</th><th>Nível</th><th>Salário</th><th></th></tr></thead>
            <tbody>
              ${pol.executives.map(e => `
                <tr><td>${esc(roles[e.role] || e.role)}</td><td><b>${esc(e.name)}</b></td><td class="num"><b>${e.skill}</b></td><td class="num">R$ ${(e.salary * 1000).toFixed(0)}k</td>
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
            <thead><tr><th>Profissional / Pasta</th><th>Nível</th><th>Salário</th><th></th></tr></thead>
            <tbody>
              ${pol.exec_candidates.map(ec => `
                <tr><td><b>${esc(ec.name)}</b><div class="muted">${esc(roles[ec.role] || ec.role)}</div></td><td class="num"><b>${ec.skill}</b></td><td class="num">R$ ${(ec.salary * 1000).toFixed(0)}k</td>
                <td><button class="fm-btn sm primary" onclick="sendAction('hire_exec',{name:'${ec.name.replace(/'/g, "\\'")}'})">Submeter ao CA</button></td></tr>
              `).join("")}
            </tbody>
          </table>
        </div>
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
              <td><select onchange="sendAction('assign_social',{post:'${sd.post.replace(/'/g, "\\'")}',faction:this.value})">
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

  // CA + Comunicações dos Poderes
  return `<div class="fm-grid-2">
    <div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Conselho de Administração (${pol.ca_members.length} membros — Arts. 99–106)</span>
        <span class="tag-pill ${c.ca_cur_indep < c.ca_req_indep ? "warn" : "good"}">Indep.: ${c.ca_cur_indep}/${c.ca_req_indep}</span>
      </div>
      <div class="fm-panel-body tight">
        <div style="padding:8px 12px" class="muted">O CA vota parecer do orçamento anual, contratações da Diretoria Executiva, empréstimos, renegociações e contratos relevantes.</div>
        <table class="fm-table">
          <thead><tr><th>Conselheiro</th><th>Origem</th><th>Alinh.</th><th>Rigor</th></tr></thead>
          <tbody>
            ${pol.ca_members.map(m => `<tr><td><b>${esc(m.name)}</b></td><td><span class="tag-pill">${esc(m.origem)}</span></td><td class="num">${m.alinhamento}</td><td class="num">${m.rigor}</td></tr>`).join("")}
          </tbody>
        </table>
      </div>
    </div>

    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="fm-panel" data-dl="dl-ca-indep">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Indicar Conselheiros Independentes (Art. 100)</span></div>
        <div class="fm-panel-body">
          ${c.ca_cur_indep < c.ca_req_indep ? pol.independent_pool.map(ic => `
            <div class="budget-row">
              <div class="between">
                <div><b>${esc(ic.name)}</b> <span class="tag-pill">Rigor ${ic.rigor}</span></div>
                <button class="fm-btn sm primary" onclick="sendAction('indicate_ca',{name:'${ic.name.replace(/'/g, "\\'")}'})">Indicar ao CA</button>
              </div>
              <div class="budget-effect">${esc(ic.perfil)} • R$ ${(ic.remuneracao * 1000).toFixed(0)}k/mês</div>
            </div>
          `).join("") : `<div class="muted">Todas as ${c.ca_req_indep} vagas independentes do CA estão preenchidas. Os conselheiros participarão das votações e enviarão comunicações estratégicas periodicamente.</div>`}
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
// 6. ESTATUTO & REFORMAS
// ==========================================================================
function viewEstatuto(sub) {
  const s = DATA.state, st = s.statute, pr = s.politics.pending_reform;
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
  return `
    ${pr ? `<div class="fm-urgent-banner" data-dl="dl-statute-vote"><div class="tag">Reforma em Trâmite — Art. 145</div>
      <h3>${esc((DATA.catalog.reforms.find(r => r.id === pr.id) || {}).title || pr.id)}</h3>
      <p>Etapa: <b>${pr.stage.toUpperCase()}</b> • ${pr.days_left} dias restantes.</p></div>` : ""}
    <div class="fm-grid-2">
      ${DATA.catalog.reforms.map(r => {
        const done = st.reformas_aprovadas.includes(r.id);
        const missing = (r.requires || []).filter(req => req === "estudo_saf" ? !st.estudo_saf_concluido : !st.reformas_aprovadas.includes(req));
        return `<div class="fm-panel">
          <div class="fm-panel-hdr"><span class="fm-panel-title">${esc(r.artigo)}</span>
            ${done ? `<span class="tag-pill good">EM VIGOR</span>` : `<span class="tag-pill ${r.quorum_cd === "qualificado_75" ? "warn" : "blue"}">${r.quorum_cd === "qualificado_75" ? "75% CD + AGE" : "Maioria Abs. + AGE"}</span>`}
          </div>
          <div class="fm-panel-body">
            <h3 style="font-size:14.5px;margin-bottom:6px">${esc(r.title)}</h3>
            <p style="font-size:12.5px;color:#d6cfd5">${esc(r.summary)}</p>
            <p class="muted mt10"><b>Impacto:</b> ${esc(r.effects_desc)}</p>
            <div class="mt10">
              ${done ? "" : missing.length ? `<span class="tag-pill warn">Requer: ${missing.join(", ")}</span>`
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
function submitAnnualBudget() {
  if (!BUDGET_DRAFT_LOCAL) return;
  sendAction("submit_annual_budget", { areas: BUDGET_DRAFT_LOCAL, sales_target: BUDGET_SALES_LOCAL });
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
    <button class="fin-subtab ${activeTab === "dividas" ? "active" : ""}" onclick="setSubTab('dividas')">Dívidas, FIDC &amp; Comercial</button>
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
      </div>

      <!-- NOVO BLOCO v5: RATING COMERCIAL (CONFIANÇA × RELEVÂNCIA) -->
      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">${tip("Rating Comercial — Confiança Geral × Relevância Nacional", "rc", true)}</span>
          <span class="tag-pill ${rc.tone}">${esc(rc.tier_label)}</span>
        </div>
        <div class="fm-panel-body">
          <div class="rc-grid">
            <div>
              <div class="between" style="margin-bottom:5px"><b>${tip("Confiança Geral (Pilar C • peso 60%)", "confianca", true)}</b><b class="num" style="font-size:15px">${rc.confianca.toFixed(1).replace(".", ",")}/100</b></div>
              <div class="fm-bar" style="height:8px;margin-bottom:8px"><i class="${rc.confianca >= 72 ? "good" : rc.confianca >= 48 ? "blue" : ""}" style="width:${rc.confianca}%"></i></div>
              <div class="basket-meta">
                <div><span class="muted">Governança (30%)</span><br><b class="num">${rc.components.governanca}</b></div>
                <div><span class="muted">Financeiro/ILC (40%)</span><br><b class="num">${rc.components.financeiro}</b></div>
                <div><span class="muted">Esportivo (15%)</span><br><b class="num">${rc.components.esportivo}</b></div>
                <div><span class="muted">Estabilidade (15%)</span><br><b class="num">${rc.components.institucional}</b></div>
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
          <div class="fm-panel-hdr"><span class="fm-panel-title">Detalhes &amp; Prospecção de Propriedades</span></div>
          <div class="fm-panel-body tight">
            ${selSp ? `<div style="padding:10px 12px;background:var(--bg-panel-deep);border-bottom:1px solid var(--border)">
              <div class="between">
                <div><span class="tag-pill">${selSp.cat_label}</span> <b style="margin-left:6px">${esc(selSp.label)}</b></div>
                ${selSp.sponsor ? `<span class="tag-pill good">VENDIDO até ${selSp.end_year}</span>` : `<span class="tag-pill warn">LIVRE</span>`}
              </div>
              <div class="between mt10">
                <span class="muted">${selSp.sponsor ? `Parceiro: <b>${esc(selSp.sponsor)}</b> • ${fmtM(selSp.annual_value)}/ano` : `Teto (RC 100): ${fmtM(selSp.base_val)} • Est. no RC atual (${rc.rc.toFixed(1)}): ~<b>${fmtM(selSp.base_val * Math.pow(rc.rc / 100, 1.15))}/ano</b>`}</span>
                ${!selSp.sponsor ? `<button class="fm-btn primary sm" onclick="sendAction('prospect_commercial',{category:'${selSp.category}',spot_id:'${selSp.id}'})">Prospectar Oferta</button>` : ""}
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
                    <td>${!sp.sponsor ? `<button class="fm-btn sm primary" onclick="event.stopPropagation();sendAction('prospect_commercial',{category:'${sp.category}',spot_id:'${sp.id}'})">Prospectar</button>` : ""}</td>
                  </tr>
                `).join("")}
              </tbody>
            </table>
          </div>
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
            <div class="fm-panel-hdr"><span class="fm-panel-title">Shows Realizados no MorumBIS (${s.season})</span></div>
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
  // ABA 1 (PADRÃO): VISÃO GERAL & FLUXO (GRÁFICOS + ILC + DRE/BALANÇO + ORÇAMENTO CD)
  // ========================================================================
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
        { label: "Folha (CLT+Enc.+Imagem)", value: dre.folha_total, color: "#d91e2a" },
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

  // Bloco Orçamento Anual (CD): janela aberta Nov–Dez ou leitura + Orçado × Realizado
  const specsMap = Object.fromEntries(DATA.catalog.budget_specs.map(x => [x.key, x]));
  let budgetSectionHtml = "";
  if (bw.open && BUDGET_DRAFT_LOCAL) {
    const fixedRec = ["Direitos de TV", "Patrocínios e licenciamento", "Bilheteria e sócio-torcedor", "Clube social", "Estádio e eventos", "Premiações"]
      .reduce((acc, k) => acc + Number(bw.draft[k] || 0), 0);
    const projRec = fixedRec + Number(BUDGET_SALES_LOCAL || 0);
    const projExp = DATA.catalog.budget_specs.reduce((acc, sp) => acc + Number(BUDGET_DRAFT_LOCAL[sp.key] || 0), 0) + Number(bw.draft["Financeiro (juros)"] || 118);
    const projNet = projRec - projExp;

    budgetSectionHtml = `
      <div class="fm-urgent-banner mt12" style="border-left-color:var(--green)" data-dl="dl-budget-window">
        <div class="tag" style="color:#86efac">Janela Orçamentária Anual Aberta — Arts. 129 a 132</div>
        <h3>Elaborar Proposta Orçamentária de ${bw.target_year} para o CA e Conselho Deliberativo</h3>
        <p>${esc(bw.last_note)}</p>
        <div class="between" style="background:rgba(0,0,0,0.35);padding:10px 12px;border-radius:4px">
          <div class="flex-row">
            <span>Receita Projetada: <b class="num">${fmtM(projRec)}</b></span>
            <span>Despesa Proposta: <b class="num">${fmtM(projExp)}</b></span>
            <span>Resultado Previsto: <b class="num" style="color:${projNet >= 0 ? "var(--green)" : "#ff7b82"}">${fmtSignedM(projNet)}</b></span>
          </div>
          <button class="fm-btn primary" onclick="submitAnnualBudget()">Submeter Proposta ${bw.target_year} ao CA e CD (260)</button>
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
    </div>`;
  }

  return `${finHeader}${alertsHtml}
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
          <div class="acct-row"><span>Folha (CLT + Enc. + Imagem + Bichos)</span><span class="num neg-val">-${fmtM(dre.folha_total)}</span></div>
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
        <thead><tr><th>Mês</th><th>DRE Rec.</th><th>DRE Desp.</th><th>Res. DRE</th><th>Caixa Entr.</th><th>Caixa Saíd.</th><th>Fluxo FC<sub>t</sub></th><th>Caixa Fim</th><th>Dívida</th><th>ILC</th></tr></thead>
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
// 8. ELENCO & TÉCNICO
// ==========================================================================
function viewElenco(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football, pb = c.payroll_breakdown;
  const list = sub === "dm"
    ? fb.squad.slice().sort((a, b) => (b.injured - a.injured) || (a.fitness - b.fitness))
    : fb.squad.slice().sort((a, b) => b.ovr - a.ovr);
  return `<div class="fm-panel">
    <div class="fm-panel-hdr">
      <span class="fm-panel-title">Elenco Profissional (${fb.squad.length} atletas • Intangível: ${fmtM(c.balance_sheet.intangivel_elenco)})</span>
      <span class="muted">Folha: <b>${fmtM(pb.total)}/mês</b> (CLT ${fmtM(pb.clt)} + Enc. ${fmtM(pb.encargos)} + Imagem ${fmtM(pb.imagem)})</span>
    </div>
    <div class="fm-panel-body tight scroll-box">
      <table class="fm-table">
        <thead><tr><th>Atleta</th><th>Pos</th><th>Idade</th><th>OVR / POT</th><th>Físico</th><th>Moral</th><th>Status</th><th>Intangível (Balanço)</th><th>Salário</th><th>Contrato</th><th>G/A</th><th>Ação</th></tr></thead>
        <tbody>
          ${list.map(p => {
            const bv = Number(p.book_value || 0);
            const intCell = p.cotia
              ? `<span class="tag-pill good">Cotia (R$ 0)</span>`
              : bv > 0 ? `<span class="num">${fmtM(bv)}</span>` : `<span class="muted">Amortizado</span>`;
            return `<tr>
              <td><b>${esc(p.name)}</b> ${p.cotia ? `<span class="tag-pill blue">Cotia</span>` : ""}</td>
              <td><span class="tag-pill">${p.pos}</span></td>
              <td class="num">${p.age}</td>
              <td class="num"><b>${p.ovr}</b> / <span class="muted">${p.pot}</span></td>
              <td class="num" style="color:${p.fitness < 65 ? "#ff7b82" : "var(--green)"}">${p.fitness}%</td>
              <td class="num">${p.morale}%</td>
              <td>${p.injured ? `<span class="tag-pill bad">LES ${p.injured}J</span>` : `<span class="tag-pill good">Apto</span>`}</td>
              <td>${intCell}</td>
              <td class="num">R$ ${p.salary}k</td>
              <td class="num">${p.contract_end}</td>
              <td class="num">${p.goals}/${p.assists}</td>
              <td>${p.salary >= 250 ? `<button class="fm-btn sm" onclick="sendAction('renegotiate_salary',{player_id:${p.id}})">Readequar</button>` : "—"}</td>
            </tr>`;
          }).join("")}
        </tbody>
      </table>
    </div>
  </div>`;
}

function viewTecnico(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football;
  const coach = fb.coach, mm = c.match_model, plan = mm.plan, probs = mm.probs;

  if (sub === "ultimo") {
    const lm = fb.last_match;
    if (!lm) return `<div class="fm-panel"><div class="fm-panel-body muted">Nenhuma partida disputada ainda.</div></div>`;
    const ht = lm.home_team || (lm.home ? "São Paulo" : lm.opp);
    const at = lm.away_team || (lm.home ? lm.opp : "São Paulo");
    const hg = lm.home_goals != null ? lm.home_goals : (lm.home ? lm.sp_goals : lm.opp_goals);
    const ag = lm.away_goals != null ? lm.away_goals : (lm.home ? lm.opp_goals : lm.sp_goals);
    const pha = lm.penalties_ha || lm.penalties;
    return `<div class="fm-grid-2">
      <div class="fm-panel"><div class="fm-panel-hdr"><span class="fm-panel-title">${esc(lm.comp_name)} • ${fmtDateBR(lm.date)}</span></div>
        <div class="fm-panel-body">
          <div style="font-size:22px;font-weight:800;margin-bottom:6px">${lm.home ? `<span class="spfc-inline">${esc(ht)}</span>` : esc(ht)} ${hg} × ${ag} ${!lm.home ? `<span class="spfc-inline">${esc(at)}</span>` : esc(at)} ${pha ? `(${pha[0]}-${pha[1]} pên.)` : ""}</div>
          <div class="muted">Esquema: <b>${lm.formation} • ${esc(lm.style)} • ${esc(lm.mentality)}</b></div>
          <div class="muted mt10">${esc(lm.coach_note || "")}</div>
          <div class="mt12">${lm.events.map(e => `<div class="factor-row"><span><b>${e.min}'</b> ${esc(e.text)}</span></div>`).join("")}</div>
        </div>
      </div>
      <div class="fm-panel"><div class="fm-panel-hdr"><span class="fm-panel-title">Fatores Probabilísticos do Jogo (Dixon-Coles v6)</span></div>
        <div class="fm-panel-body">
          ${(lm.factors || []).map(f => `<div class="factor-row"><div><b>${esc(f.label)}</b><div class="muted">${esc(f.detail)}</div></div><span class="num ${f.value > 0 ? "f-pos" : f.value < 0 ? "f-neg" : "f-neu"}">${f.value >= 0 ? "+" : ""}${f.value.toFixed(2)}</span></div>`).join("")}
        </div>
      </div>
    </div>`;
  }

  if (sub === "mercado_tec") {
    const multa = (coach.salary * 3).toFixed(1);
    return `<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Mercado de Treinadores</span><span class="tag-pill warn">Multa atual: R$ ${multa} mi</span></div>
      <div class="fm-panel-body fm-grid-2">
        ${DATA.catalog.coach_market.map(cm => {
          const pTag = cm.adaptability >= 65 ? "Adaptável" : cm.adaptability >= 42 ? "Moderado" : "Teimoso (Fixo)";
          const pTone = cm.adaptability >= 65 ? "good" : cm.adaptability >= 42 ? "blue" : "warn";
          return `<div class="budget-row">
            <div class="between"><div><b>${esc(cm.name)}</b> <span class="muted">(${esc(cm.nationality)}, ${cm.age}a)</span></div><span class="tag-pill ${pTone}">${pTag} (${cm.adaptability})</span></div>
            <div class="flex-row mt10"><span class="tag-pill">${cm.preferred_formation}</span><span class="tag-pill">${esc(DATA.catalog.styles[cm.preferred_style]?.label)}</span><span class="tag-pill">Tát ${cm.tatica}</span><span class="tag-pill">Base ${cm.youth_trust}</span><span class="tag-pill">R$ ${(cm.salary * 1000).toFixed(0)}k</span></div>
            <div class="budget-effect">${esc(cm.bio)}</div>
            <div class="mt10"><button class="fm-btn primary sm" onclick="sendAction('hire_coach',{name:'${cm.name.replace(/'/g, "\\'")}'})">Contratar Treinador</button></div>
          </div>`;
        }).join("")}
      </div>
    </div>`;
  }

  const spM = mm.spfc_metrics;
  const opM = mm.opp_metrics;
  const nxt = c.next_fixture;
  const isSpHome = nxt ? Boolean(nxt.home) : true;
  const fmtSgn = (v, dec = 2) => `${v >= 0 ? "+" : ""}${Number(v).toFixed(dec).replace(".", ",")}`;
  const fmtDec = (v, dec = 1) => Number(v).toFixed(dec).replace(".", ",");

  // Mandante sempre à esquerda, Visitante sempre à direita
  const leftM = (spM && opM) ? (isSpHome ? spM : opM) : null;
  const rightM = (spM && opM) ? (isSpHome ? opM : spM) : null;
  const leftName = (spM && opM) ? (isSpHome ? "São Paulo" : opM.name) : "";
  const rightName = (spM && opM) ? (isSpHome ? opM.name : "São Paulo") : "";
  const leftLam = isSpHome ? mm.lambda_sp : mm.lambda_opp;
  const rightLam = isSpHome ? mm.lambda_opp : mm.lambda_sp;

  const symPanelHtml = (leftM && rightM) ? `
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Comparativo Simétrico v6 — ${isSpHome ? `<span class="spfc-inline">São Paulo</span> × ${esc(opM.name)}` : `${esc(opM.name)} × <span class="spfc-inline">São Paulo</span>`}</span>
          <div class="flex-row">
            ${opM.salary_delay_months > 0 ? `<span class="tag-pill warn">Rival com ${opM.salary_delay_months}m atraso salarial</span>` : `<span class="tag-pill">Rival: Saúde Fin. ${opM.financial_health}/100</span>`}
            <span class="tag-pill ${mm.delta_s >= 0 ? "good" : "bad"}">ΔS SPFC ${fmtSgn(mm.delta_s)}</span>
          </div>
        </div>
        <div class="fm-panel-body tight">
          <div style="padding:8px 10px;border-bottom:1px solid var(--border-subtle);display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;font-size:11.5px;background:rgba(0,0,0,0.18)">
            <span><b>Téc. Rival:</b> ${esc(opM.coach_name)} • <b>Estilo:</b> ${esc(opM.style_label)}${opM.rotated ? ` • <span style="color:#86efac">IA Rodou Elenco</span>` : ""}</span>
            <span class="muted">Físico ${fmtDec(opM.fitness)}% • Moral ${fmtDec(opM.morale)}% • Gramado MorumBIS ${fb.pitch_condition || 88}%</span>
          </div>
          <table class="sym-table">
            <thead>
              <tr>
                <th>Componente (Dixon-Coles α=0,030 • ρ=-0,10)</th>
                <th class="num">${isSpHome ? `<span class="spfc-inline">São Paulo</span> (M)` : `${esc(leftName)} (M)`}</th>
                <th class="num">${!isSpHome ? `<span class="spfc-inline">São Paulo</span> (V)` : `${esc(rightName)} (V)`}</th>
                <th class="num">Dif. SPFC</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><b>Overall Técnico Base (O)</b> <span class="muted">— fator dominante</span></td>
                <td class="num"><b>${fmtDec(leftM.O, 2)}</b></td>
                <td class="num"><b>${fmtDec(rightM.O, 2)}</b></td>
                <td class="num ${spM.O >= opM.O ? "pos-val" : "neg-val"}"><b>${fmtSgn(spM.O - opM.O)}</b></td>
              </tr>
              <tr>
                <td>Treinador &amp; Encaixe Tático (T / máx. ±4,0)</td>
                <td class="num">${fmtDec(leftM.T, 0)} <span class="muted">(${fmtSgn(leftM.mod_t)})</span></td>
                <td class="num">${fmtDec(rightM.T, 0)} <span class="muted">(${fmtSgn(rightM.mod_t)})</span></td>
                <td class="num ${spM.mod_t >= opM.mod_t ? "pos-val" : "neg-val"}">${fmtSgn(spM.mod_t - opM.mod_t)}</td>
              </tr>
              <tr>
                <td>Adequação Posicional (P / máx. ±3,0)</td>
                <td class="num">${fmtDec(leftM.P, 0)} <span class="muted">(${fmtSgn(leftM.mod_p)})</span></td>
                <td class="num">${fmtDec(rightM.P, 0)} <span class="muted">(${fmtSgn(rightM.mod_p)})</span></td>
                <td class="num ${spM.mod_p >= opM.mod_p ? "pos-val" : "neg-val"}">${fmtSgn(spM.mod_p - opM.mod_p)}</td>
              </tr>
              <tr>
                <td>Físico &amp; Dinâmica (F / máx. ±3,0)</td>
                <td class="num">${fmtDec(leftM.F, 0)} <span class="muted">(${fmtSgn(leftM.mod_f)})</span></td>
                <td class="num">${fmtDec(rightM.F, 0)} <span class="muted">(${fmtSgn(rightM.mod_f)})</span></td>
                <td class="num ${spM.mod_f >= opM.mod_f ? "pos-val" : "neg-val"}">${fmtSgn(spM.mod_f - opM.mod_f)}</td>
              </tr>
              <tr>
                <td>Penalidade Salarial (Π<sub>fin</sub> = 6×D)</td>
                <td class="num ${leftM.pi_fin > 0 ? "neg-val" : ""}">${leftM.pi_fin > 0 ? `-${fmtDec(leftM.pi_fin, 2)}` : "0,00"}</td>
                <td class="num ${rightM.pi_fin > 0 ? "neg-val" : ""}">${rightM.pi_fin > 0 ? `-${fmtDec(rightM.pi_fin, 2)}` : "0,00"}</td>
                <td class="num ${opM.pi_fin >= spM.pi_fin ? "pos-val" : "neg-val"}">${fmtSgn(opM.pi_fin - spM.pi_fin)}</td>
              </tr>
              <tr>
                <td>Pré-Temporada (J1–J6) &amp; Fadiga Sequência (≤3d)</td>
                <td class="num ${(leftM.preseason_pen + leftM.seq_fatigue_pen) < 0 ? "neg-val" : ""}">${fmtSgn((leftM.preseason_pen || 0) + (leftM.seq_fatigue_pen || 0))}</td>
                <td class="num ${(rightM.preseason_pen + rightM.seq_fatigue_pen) < 0 ? "neg-val" : ""}">${fmtSgn((rightM.preseason_pen || 0) + (rightM.seq_fatigue_pen || 0))}</td>
                <td class="num ${((spM.preseason_pen || 0) + (spM.seq_fatigue_pen || 0)) >= ((opM.preseason_pen || 0) + (opM.seq_fatigue_pen || 0)) ? "pos-val" : "neg-val"}">${fmtSgn(((spM.preseason_pen || 0) + (spM.seq_fatigue_pen || 0)) - ((opM.preseason_pen || 0) + (opM.seq_fatigue_pen || 0)))}</td>
              </tr>
              <tr class="row-spfc">
                <td><b>Força Efetiva Final (S<sub>eff</sub>)</b></td>
                <td class="num"><b>${fmtDec(leftM.s_eff, 2)}</b></td>
                <td class="num"><b>${fmtDec(rightM.s_eff, 2)}</b></td>
                <td class="num ${spM.s_eff >= opM.s_eff ? "pos-val" : "neg-val"}"><b>${fmtSgn(spM.s_eff - opM.s_eff)}</b></td>
              </tr>
              <tr>
                <td>Mando (H) &amp; Gols Esperados (λ Dixon-Coles)</td>
                <td class="num">Mandante • <b>λ ${fmtDec(leftLam, 2)}</b></td>
                <td class="num">Visitante • <b>λ ${fmtDec(rightLam, 2)}</b></td>
                <td class="num ${mm.delta_s >= 0 ? "pos-val" : "neg-val"}"><b>ΔS ${fmtSgn(mm.delta_s)}</b></td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>` : "";

  const leftProbT = probs ? (isSpHome ? probs.win : probs.loss) : 0;
  const rightProbT = probs ? (isSpHome ? probs.loss : probs.win) : 0;

  return `<div class="fm-grid-2-1">
    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Escalação &amp; Tática de ${esc(coach.name)} (Autonomia da Comissão Técnica)</span>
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
      ${symPanelHtml}
    </div>

    <div style="display:flex;flex-direction:column;gap:12px">
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Perfil do Treinador</span><button class="fm-btn sm" onclick="setSubTab('mercado_tec')">Trocar</button></div>
        <div class="fm-panel-body">
          <div class="between"><b>${esc(coach.name)}</b><span class="tag-pill ${coach.adaptability >= 65 ? "good" : coach.adaptability >= 42 ? "blue" : "warn"}">${plan.profile_tag} (${coach.adaptability})</span></div>
          <p class="muted mt10">${esc(coach.bio || "")}</p>
          <div class="factor-row mt10"><span>Formação / Estilo</span><b>${coach.preferred_formation} • ${esc(DATA.catalog.styles[coach.preferred_style]?.label)}</b></div>
          <div class="factor-row"><span>Tática / Motivação / Base</span><b class="num">${coach.tatica} / ${coach.motivacao} / ${coach.youth_trust || 70}</b></div>
          <div class="factor-row"><span>Relação com a Presidência</span><b class="num">${coach.confidence ?? 72}/100</b></div>
        </div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Dixon-Coles 9×9 (α=0,030) — Próximo Jogo</span>${probs ? `<span class="tag-pill good">SPFC ${probs.win}%</span>` : ""}</div>
        <div class="fm-panel-body">
          ${probs ? `<div class="prob-labels num"><span style="color:${isSpHome ? "var(--green)" : "#ff8a90"}">${esc(leftName)} ${leftProbT}% (λ ${fmtDec(leftLam, 2)})</span><span style="color:var(--amber)">E ${probs.draw}%</span><span style="color:${isSpHome ? "#ff8a90" : "var(--green)"}">${esc(rightName)} ${rightProbT}% (λ ${fmtDec(rightLam, 2)})</span></div>
            <div class="prob-track" style="margin-bottom:6px"><div class="${isSpHome ? "prob-w" : "prob-l"}" style="width:${leftProbT}%"></div><div class="prob-d" style="width:${probs.draw}%"></div><div class="${isSpHome ? "prob-l" : "prob-w"}" style="width:${rightProbT}%"></div></div>
            <div class="muted" style="font-size:11px;margin-bottom:8px">Correção placar baixo (ρ<sub>eff</sub>=${probs.rho_eff}): P(0×0)=<b>${probs.p_00}%</b> • P(1×1)=<b>${probs.p_11}%</b></div>` : ""}
          ${mm.factors.map(f => `<div class="factor-row"><div><b>${esc(f.label)}</b><div class="muted">${esc(f.detail)}</div></div><span class="num ${f.value > 0 ? "f-pos" : f.value < 0 ? "f-neg" : "f-neu"}">${f.value >= 0 ? "+" : ""}${f.value.toFixed(2)}</span></div>`).join("")}
        </div>
      </div>
    </div>
  </div>`;
}

// ==========================================================================
// 9. COMPETIÇÕES COMPLETAS + ARQUIVO HISTÓRICO ANO A ANO
// ==========================================================================
function setCompYear(val) { COMP_YEAR = val; renderAll(); }

function renderBracket(bracket, stageOrder) {
  return `<div class="bracket-grid">
    ${stageOrder.map(st => {
      const ms = (bracket && bracket[st]) || [];
      return `<div class="bracket-col">
        <h4>${esc(st)}</h4>
        ${ms.length ? ms.map(m => {
          const isSp = m.home === "São Paulo" || m.away === "São Paulo";
          return `<div class="bk-match ${isSp ? "spfc" : ""}">
            <div class="bk-line"><span class="${m.winner === m.home ? "bk-win" : ""}">${esc(m.home)}</span><b class="num">${m.score ? esc(m.score) : "vs"}</b></div>
            <div class="bk-line"><span class="${m.winner === m.away ? "bk-win" : ""}">${esc(m.away)}</span></div>
          </div>`;
        }).join("") : `<div class="muted">A definir</div>`}
      </div>`;
    }).join("")}
  </div>`;
}

function viewCompeticoes(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football;
  const archive = fb.season_archive || [];

  // Seletor de temporada (Atual ou Arquivada)
  const yearBar = `<div class="between" style="margin-bottom:10px">
    <div class="flex-row">
      <label class="muted">Temporada:</label>
      <select onchange="setCompYear(this.value)">
        <option value="current" ${COMP_YEAR === "current" ? "selected" : ""}>Temporada ${s.season} (Atual)</option>
        ${archive.map(a => `<option value="${a.year}" ${String(COMP_YEAR) === String(a.year) ? "selected" : ""}>Temporada ${a.year} (Arquivada)</option>`).join("")}
      </select>
    </div>
    <div class="muted">Títulos conquistados no mandato: <b>${fb.titles.length ? fb.titles.join(", ") : "Nenhum ainda"}</b></div>
  </div>`;

  if (sub === "arquivo") {
    return `${yearBar}<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Arquivo Histórico — Temporadas Concluídas (${archive.length})</span></div>
      <div class="fm-panel-body tight">
        ${archive.length ? `<table class="fm-table">
          <thead><tr><th>Ano</th><th>Paulistão</th><th>Brasileirão</th><th>Copa do Brasil</th><th>Continental</th><th>Res. Financeiro</th><th></th></tr></thead>
          <tbody>
            ${archive.map(a => `
              <tr>
                <td><b>${a.year}</b></td>
                <td>${esc(a.paulistao.spfc_result)}<div class="muted">Camp.: ${esc(a.paulistao.champion)}</div></td>
                <td>${esc(a.brasileirao.spfc_result)}<div class="muted">Camp.: ${esc(a.brasileirao.champion)}</div></td>
                <td>${esc(a.copa_brasil.spfc_result)}<div class="muted">Camp.: ${esc(a.copa_brasil.champion)}</div></td>
                <td>${esc(a.continental.name)}: ${esc(a.continental.spfc_result)}<div class="muted">Camp.: ${esc(a.continental.champion)}</div></td>
                <td class="num" style="color:${a.finance_net >= 0 ? "var(--green)" : "#ff7b82"}">${a.finance_net >= 0 ? "+" : ""}${fmtM(a.finance_net)}</td>
                <td><button class="fm-btn sm" onclick="setCompYear('${a.year}');setSubTab('brasileirao')">Ver Tabelas</button></td>
              </tr>
            `).join("")}
          </tbody>
        </table>` : `<div style="padding:16px" class="muted">As temporadas concluídas serão arquivadas aqui automaticamente a cada virada de ano (com todas as tabelas e chaves).</div>`}
      </div>
    </div>`;
  }

  // Resolve qual temporada exibir (atual ou arquivada)
  const arch = COMP_YEAR === "current" ? null : archive.find(a => String(a.year) === String(COMP_YEAR));
  const comps = fb.competitions;

  if (sub === "paulistao") {
    const tbl = arch ? arch.paulistao.table : c.paulistao_table;
    const brk = arch ? arch.paulistao.bracket : comps.paulistao.bracket;
    const champ = arch ? arch.paulistao.champion : comps.paulistao.champion;
    return `${yearBar}<div class="fm-grid-2-1">
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Paulistão ${arch ? arch.year : s.season} — Classificação (Top 8 às Quartas)</span>${champ ? `<span class="tag-pill good">Campeão: ${esc(champ)}</span>` : ""}</div>
        <div class="fm-panel-body tight"><table class="fm-table">
          <thead><tr><th>#</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>SG</th><th>Pts</th></tr></thead>
          <tbody>${tbl.map((r, i) => `<tr class="${r.team === "São Paulo" ? "row-spfc" : i < 8 ? "zone-lib" : ""}"><td>${i + 1}º</td><td>${esc(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.e}</td><td>${r.d}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`).join("")}</tbody>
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
    return `${yearBar}<div class="fm-panel">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Copa do Brasil ${arch ? arch.year : s.season} — Fases &amp; Confrontos</span>${champ ? `<span class="tag-pill good">Campeão: ${esc(champ)}</span>` : ""}</div>
      <div class="fm-panel-body">${renderBracket(brk, ["3ª Fase", "Oitavas de Final", "Quartas de Final", "Semifinal", "Final"])}</div>
    </div>`;
  }

  if (sub === "continental") {
    const cname = arch ? arch.continental.name : comps.continental.name;
    const gtbl = arch ? arch.continental.group_table : c.continental_group_table;
    const brk = arch ? arch.continental.bracket : comps.continental.bracket;
    const champ = arch ? arch.continental.champion : comps.continental.champion;
    return `${yearBar}
      <div class="fm-panel" style="margin-bottom:12px">
        <div class="fm-panel-hdr"><span class="fm-panel-title">${esc(cname)} ${arch ? arch.year : s.season} — Grupo do São Paulo (Top 2 às Oitavas)</span>${champ ? `<span class="tag-pill good">Campeão: ${esc(champ)}</span>` : ""}</div>
        <div class="fm-panel-body tight"><table class="fm-table">
          <thead><tr><th>#</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>GP</th><th>GC</th><th>SG</th><th>Pts</th></tr></thead>
          <tbody>${gtbl.map((r, i) => `<tr class="${r.team === "São Paulo" ? "row-spfc" : i < 2 ? "zone-lib" : ""}"><td>${i + 1}º</td><td>${esc(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.e}</td><td>${r.d}</td><td>${r.gp}</td><td>${r.gc}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`).join("")}</tbody>
        </table></div>
      </div>
      <div class="fm-panel">
        <div class="fm-panel-hdr"><span class="fm-panel-title">Chaveamento Mata-Mata — ${esc(cname)}</span></div>
        <div class="fm-panel-body">${renderBracket(brk, ["Oitavas de Final", "Quartas de Final", "Semifinal", "Final"])}</div>
      </div>`;
  }

  // Brasileirão (padrão)
  const brTbl = arch ? arch.brasileirao.table : c.brasileirao_table;
  const brChamp = arch ? arch.brasileirao.champion : comps.brasileirao.champion;
  return `${yearBar}<div class="fm-panel">
    <div class="fm-panel-hdr">
      <span class="fm-panel-title">Brasileirão Série A (${arch ? arch.year : s.season}) ${arch ? "• Finalizado" : `• Rodada ${comps.brasileirao.round}/38`}</span>
      ${brChamp ? `<span class="tag-pill good">Campeão: ${esc(brChamp)}</span>` : `<span class="muted">G4 Libertadores • G6 Pré-Lib • Z4 Rebaixamento</span>`}
    </div>
    <div class="fm-panel-body tight"><table class="fm-table">
      <thead><tr><th>Pos</th><th>Clube</th><th>J</th><th>V</th><th>E</th><th>D</th><th>GP</th><th>GC</th><th>SG</th><th>Pts</th></tr></thead>
      <tbody>${brTbl.map((r, i) => {
        const pos = i + 1;
        const cls = r.team === "São Paulo" ? "row-spfc" : pos <= 4 ? "zone-lib" : pos <= 6 ? "zone-pre" : pos >= 17 ? "zone-z4" : "";
        return `<tr class="${cls}"><td>${pos}º</td><td>${esc(r.team)}</td><td>${r.j}</td><td>${r.v}</td><td>${r.e}</td><td>${r.d}</td><td>${r.gp}</td><td>${r.gc}</td><td>${r.gp - r.gc}</td><td><b>${r.pts}</b></td></tr>`;
      }).join("")}</tbody>
    </table></div>
  </div>`;
}

// ==========================================================================
// 10. MERCADO & SCOUT (GUIADO PELO TREINADOR, ATUALIZADO MENSALMENTE)
// ==========================================================================
function viewMercado(sub) {
  const s = DATA.state, c = DATA.computed, fb = s.football, sc = fb.scout;
  const avail = Math.max(0, s.finance.budget["Contratações"] - s.finance.ytd_exp["Contratações"]);
  const ban = Boolean(s.finance.transfer_ban);

  if (sub === "propostas") {
    return `<div class="fm-panel" data-dl="dl-transfer-offers">
      <div class="fm-panel-hdr"><span class="fm-panel-title">Propostas Recebidas por Atletas do São Paulo</span></div>
      <div class="fm-panel-body">
        ${fb.incoming_offers.length ? fb.incoming_offers.map(o => {
          const pl = fb.squad.find(x => x.id === o.player_id);
          const bv = pl ? Number(pl.book_value || 0) : 0;
          const estProfit = o.amount - bv - o.amount * 0.12;
          const dl = o.days_left ?? 10;
          return `<div class="budget-row" data-dl="dl-tr-offer-${o.id}">
            <div class="between">
              <div><b>${esc(o.player_name)}</b> (${o.pos}, ${o.age}a, OVR ${o.ovr}) ${pl && pl.cotia ? `<span class="tag-pill good">Made in Cotia</span>` : ""} → <b>${esc(o.buyer)}</b> <span class="tag-pill ${dl <= 4 ? "bad" : "warn"}" style="margin-left:5px">Expira em ${dl}d</span></div>
              <div class="flex-row">
                <b class="num" style="color:var(--green)">${fmtM(o.amount)}</b>
                <button class="fm-btn good sm" onclick="sendAction('respond_offer',{offer_id:${o.id},accept:true})">Vender</button>
                <button class="fm-btn sm" onclick="sendAction('respond_offer',{offer_id:${o.id},accept:false})">Recusar</button>
              </div>
            </div>
            <div class="budget-effect">Entrada: ${fmtM(o.upfront)} + ${o.months}x de ${fmtM(o.monthly)} (recebível elegível para ${tip("FIDC", "fidc")}) • ${tip("Baixa Intangível", "baixa_intangivel")}: <b>${fmtM(bv)}</b> • Lucro contábil est. na ${tip("DRE", "dre")} (após 5% solidariedade e 7% agente): <b class="${estProfit >= 0 ? "pos-val" : "neg-val"}">${fmtSignedM(estProfit)}</b>.</div>
          </div>`;
        }).join("") : `<div class="muted">Nenhuma proposta recebida no momento.</div>`}
      </div>
    </div>`;
  }

  if (sub === "chefe") {
    return `<div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Departamento de Scout • Capacidade Atual: ${c.scout_capacity}/100</span>
        <span class="tag-pill blue">Chefe Atual: ${esc(sc.chief.name)}</span>
      </div>
      <div class="fm-panel-body">
        <p class="muted" style="margin-bottom:10px">A Capacidade do Scout combina o nível do Chefe de Scout (60%), Diretor Executivo de Futebol (22%) e o orçamento de CT/DM &amp; Scout (18%). Quanto maior a capacidade, maior a probabilidade de encontrar reforços de alto nível, oportunidades livres e avaliações exatas no relatório mensal.</p>
        <div class="fm-grid-2">
          ${DATA.catalog.scout_chiefs.map(ch => {
            const cur = ch.name === sc.chief.name;
            return `<div class="budget-row">
              <div class="between"><b>${esc(ch.name)}</b><span class="tag-pill ${cur ? "good" : "blue"}">Nível ${ch.skill} • R$ ${(ch.salary * 1000).toFixed(0)}k/mês</span></div>
              <div class="muted mt10">${esc(ch.specialty)}</div>
              <div class="budget-effect">${esc(ch.bio)}</div>
              <div class="mt10">${cur ? `<span class="tag-pill good">EM EXERCÍCIO</span>` : `<button class="fm-btn primary sm" onclick="sendAction('hire_scout_chief',{name:'${ch.name.replace(/'/g, "\\'")}'})">Contratar Chefe de Scout</button>`}</div>
            </div>`;
          }).join("")}
        </div>
      </div>
    </div>`;
  }

  // Sub-aba padrão: Relatório Mensal do Scout guiado pelo Treinador
  return `
    ${ban ? `<div class="alert-strip"><div><b>TRANSFER BAN NA FIFA / CNRD ATIVO:</b> novas contratações estão bloqueadas até a quitação da Cesta Operacional/Trabalhista (${s.finance.cnrd_cases} ações CNRD • ${s.finance.salary_delay_months}m atraso).</div><button class="fm-btn sm primary" onclick="goScreen('financas','dividas')">Regularizar em Finanças</button></div>` : ""}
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
          <span class="fm-panel-title">Capacidade do Scout &amp; Verba</span>
          <button class="fm-btn sm" onclick="setSubTab('chefe')">Gerir Scout</button>
        </div>
        <div class="fm-panel-body">
          <div class="between">
            <div><div class="muted">Capacidade do Scout</div><div class="kpi-big num">${c.scout_capacity}/100</div><div class="muted">Chefe: ${esc(sc.chief.name)} • Atualiza todo dia 01</div></div>
            <div style="text-align:right"><div class="muted">Saldo no Teto Contratações</div><div class="kpi-big num">${fmtM(avail)}</div><div class="muted">Entrada 40% + Luvas + Intermediação (6–9%)</div></div>
          </div>
          <div class="fm-bar" style="height:8px;margin-top:8px"><i class="${c.scout_capacity >= 72 ? "good" : c.scout_capacity >= 55 ? "blue" : "warn"}" style="width:${c.scout_capacity}%"></i></div>
        </div>
      </div>
    </div>

    <div class="fm-panel">
      <div class="fm-panel-hdr">
        <span class="fm-panel-title">Relatório Mensal do Scout (${sc.last_month}) — Atletas Disponíveis para Contratação (${sc.report.length})</span>
      </div>
      <div class="fm-panel-body tight scroll-box">
        <table class="fm-table">
          <thead><tr><th>Jogador</th><th>Clube</th><th>Pos</th><th>Idade</th><th>OVR Est.</th><th>Aderência</th><th>Perfil Pedido</th><th>Valor</th><th>Salário</th><th></th></tr></thead>
          <tbody>
            ${sc.report.map(m => `
              <tr>
                <td><b>${esc(m.name)}</b></td>
                <td class="muted">${esc(m.club)}</td>
                <td><span class="tag-pill">${m.pos}</span></td>
                <td class="num">${m.age}</td>
                <td class="num"><b>${esc(m.ovr_range)}</b></td>
                <td class="num"><span class="tag-pill ${m.fit_score >= 82 ? "good" : m.fit_score >= 70 ? "blue" : "warn"}">${m.fit_score}%</span></td>
                <td class="muted">${esc(m.characteristic)}</td>
                <td class="num">${m.fee === 0 ? `<span class="tag-pill good">Livre</span>` : fmtM(m.fee)}</td>
                <td class="num">R$ ${m.salary}k</td>
                <td><button class="fm-btn primary sm" ${ban ? "disabled title='Transfer Ban FIFA ativo'" : ""} onclick="sendAction('buy_player',{market_id:${m.id}})">${ban ? "Bloqueado" : "Contratar"}</button></td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    </div>
  `;
}

// ==========================================================================
// 11. BASE DE COTIA (SEPARADA DO MERCADO — PROMOÇÃO AUTOMÁTICA PELO TÉCNICO)
// ==========================================================================
function viewCotia() {
  const s = DATA.state, c = DATA.computed, fb = s.football;
  const baseExec = s.politics.executives.find(e => e.role === "base");
  const cotiaBudget = s.finance.budget["Categorias de base"];
  const eff = c.budget_effects;
  const cndOk = s.finance.cnd_valid !== false;

  return `
    ${!cndOk ? `<div class="alert-strip"><div><b>LEI DE INCENTIVO AO ESPORTE BLOQUEADA (SEM CND):</b> atrasos no parcelamento fiscal (PROFUT) suspenderam as certidões negativas, cortando R$ 1,4 mi/mês de verba incentivada e aplicando -2 OVR/POT na safra de Cotia!</div><button class="fm-btn sm primary" onclick="goScreen('financas','dividas')">Regularizar CND</button></div>` : ""}
    <div class="fm-grid-4" style="margin-bottom:12px">
      <div class="fm-panel"><div class="fm-panel-body"><div class="between"><span class="muted">Orçamento CFA Cotia</span><span class="tag-pill ${cndOk ? "good" : "bad"}">${cndOk ? "CND OK" : "SEM CND"}</span></div><div class="kpi-big num">${fmtM(cotiaBudget)}/ano</div><div class="muted">Impacto na safra: ${eff.cotia_ovr_bonus >= 0 ? "+" : ""}${eff.cotia_ovr_bonus} OVR/POT • Custo contábil R$ 0</div></div></div>
      <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Diretor Executivo de Base</div><div style="font-size:16px;font-weight:800;margin-top:4px">${baseExec ? esc(baseExec.name) : "Cargo Vago"}</div><div class="muted">${baseExec ? `Nível ${baseExec.skill}` : "Contrate em Poderes & Diretoria"}</div></div></div>
      <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Autonomia de Promoção</div><div style="font-size:16px;font-weight:800;margin-top:4px">${esc(fb.coach.name)}</div><div class="muted">Confiança na base: ${fb.coach.youth_trust || 70}/100</div></div></div>
      <div class="fm-panel"><div class="fm-panel-body"><div class="muted">Promovidos no Mandato</div><div class="kpi-big num">${(fb.cotia_promoted_log || []).length}</div><div class="muted">Subidas automáticas decididas pelo técnico</div></div></div>
    </div>

    <div class="fm-grid-2-1">
      <div class="fm-panel">
        <div class="fm-panel-hdr">
          <span class="fm-panel-title">Elenco Sub-20 / Sub-17 em Formação — CFA Laudo Natel (Cotia)</span>
          <span class="muted">A presidência define o orçamento; o técnico decide quem sobe</span>
        </div>
        <div class="fm-panel-body tight">
          <table class="fm-table">
            <thead><tr><th>Jovem</th><th>Pos</th><th>Idade</th><th>OVR / POT</th><th>Perfil</th><th>Prontidão p/ Profissional</th></tr></thead>
            <tbody>
              ${(fb.cotia_academy || []).slice().sort((a, b) => b.readiness - a.readiness).map(y => `
                <tr>
                  <td><b>${esc(y.name)}</b></td>
                  <td><span class="tag-pill">${y.pos}</span></td>
                  <td class="num">${y.age}</td>
                  <td class="num"><b>${y.ovr}</b> / <span style="color:var(--green)">${y.pot}</span></td>
                  <td class="muted">${esc(y.trait)}</td>
                  <td style="min-width:150px">
                    <div class="between" style="font-size:11px"><b class="num">${y.readiness}%</b><span class="muted">${y.readiness >= 82 ? "No radar do técnico" : "Em formação"}</span></div>
                    <div class="fm-bar"><i class="${y.readiness >= 82 ? "good" : "blue"}" style="width:${y.readiness}%"></i></div>
                  </td>
                </tr>
              `).join("")}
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
          `).join("") : `<div class="muted">O treinador ainda não promoveu nenhum atleta de Cotia nesta temporada. Acompanhe a evolução mensal de prontidão ao lado.</div>`}
        </div>
      </div>
    </div>
  `;
}

// Inicializa
loadState();
