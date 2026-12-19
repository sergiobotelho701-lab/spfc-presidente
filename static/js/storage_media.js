/* ==========================================================================
   PRESIDENTE TRICOLOR v8.1 — IndexedDB Saves, Hub Pré-Mandato & Central de Mídia
   ========================================================================== */

const IDB_NAME = "spfc_presidente_db";
const IDB_VERSION = 1;

const MEDIA_CACHE = {
  ready: false,
  assets: {},        // key -> { key, kind, value }
  regenPool: [],     // [{ id, name, dataUrl }]
  regenMap: {},      // playerId -> regenImgId
  saves: [],         // [{ id, name, isAutosave, updatedAt, date, season, president, cash, brPos, state }]
};

let HUB_ACTIVE_TAB = "new";      // "new" | "saves" | "media"
let MEDIA_ACTIVE_TAB = "pres";   // "pres" | "stadiums" | "clubs" | "comps" | "players"
let HUB_SELECTED_MODEL = "pressao_alta";
let HUB_PRES_PHOTO_DRAFT = null;
let MEDIA_SEARCH = "";
let LAST_AUTOSAVE_YM = null;

function mediaSlug(str) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_|_$/g, "");
}

function openSpfcDB() {
  return new Promise((resolve, reject) => {
    if (typeof indexedDB === "undefined") {
      resolve(null);
      return;
    }
    const req = indexedDB.open(IDB_NAME, IDB_VERSION);
    req.onupgradeneeded = (e) => {
      const db = e.target.result;
      if (!db.objectStoreNames.contains("saves")) {
        db.createObjectStore("saves", { keyPath: "id" });
      }
      if (!db.objectStoreNames.contains("media_assets")) {
        db.createObjectStore("media_assets", { keyPath: "key" });
      }
      if (!db.objectStoreNames.contains("regen_pack")) {
        db.createObjectStore("regen_pack", { keyPath: "key" });
      }
    };
    req.onsuccess = () => resolve(req.result);
    req.onerror = () => reject(req.error);
  });
}

async function idbGetAll(storeName) {
  try {
    const db = await openSpfcDB();
    if (!db) return [];
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(storeName, "readonly");
      const req = tx.objectStore(storeName).getAll();
      req.onsuccess = () => resolve(req.result || []);
      req.onerror = () => reject(req.error);
    });
  } catch (e) {
    return [];
  }
}

async function idbPut(storeName, obj) {
  try {
    const db = await openSpfcDB();
    if (!db) return false;
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(storeName, "readwrite");
      tx.objectStore(storeName).put(obj);
      tx.oncomplete = () => resolve(true);
      tx.onerror = () => reject(tx.error);
    });
  } catch (e) {
    return false;
  }
}

async function idbDelete(storeName, key) {
  try {
    const db = await openSpfcDB();
    if (!db) return false;
    return await new Promise((resolve, reject) => {
      const tx = db.transaction(storeName, "readwrite");
      tx.objectStore(storeName).delete(key);
      tx.oncomplete = () => resolve(true);
      tx.onerror = () => reject(tx.error);
    });
  } catch (e) {
    return false;
  }
}

async function initMediaAndSavesDB() {
  const [assets, rpack, saves] = await Promise.all([
    idbGetAll("media_assets"),
    idbGetAll("regen_pack"),
    idbGetAll("saves"),
  ]);
  MEDIA_CACHE.assets = {};
  assets.forEach(a => { MEDIA_CACHE.assets[a.key] = a; });
  const poolObj = rpack.find(x => x.key === "pool");
  const mapObj = rpack.find(x => x.key === "assignments");
  MEDIA_CACHE.regenPool = poolObj ? (poolObj.images || []) : [];
  MEDIA_CACHE.regenMap = mapObj ? (mapObj.map || {}) : {};
  MEDIA_CACHE.saves = (saves || []).sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0));
  MEDIA_CACHE.ready = true;
  if (typeof applyClubTheme === "function") applyClubTheme(getActiveThemeClub(), false);
}

function fileToCompressedDataUrl(file, maxW = 512, maxH = 512, quality = 0.86) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onerror = () => reject(new Error("Falha ao ler imagem."));
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        let w = img.width, h = img.height;
        if (w > maxW || h > maxH) {
          const ratio = Math.min(maxW / w, maxH / h);
          w = Math.max(1, Math.round(w * ratio));
          h = Math.max(1, Math.round(h * ratio));
        }
        const canvas = document.createElement("canvas");
        canvas.width = w;
        canvas.height = h;
        const ctx = canvas.getContext("2d");
        ctx.drawImage(img, 0, 0, w, h);
        const isPng = (file.type || "").includes("png") || (file.type || "").includes("webp");
        resolve(canvas.toDataURL(isPng ? "image/png" : "image/jpeg", quality));
      };
      img.onerror = () => resolve(reader.result);
      img.src = reader.result;
    };
    reader.readAsDataURL(file);
  });
}

async function setMediaAsset(key, kind, value) {
  const rec = { key, kind, value, updatedAt: Date.now() };
  MEDIA_CACHE.assets[key] = rec;
  await idbPut("media_assets", rec);
}

async function deleteMediaAsset(key) {
  delete MEDIA_CACHE.assets[key];
  await idbDelete("media_assets", key);
}

// ---------------- Catálogo de Identidades (Nomes Fictícios Steam-Safe + DB Oficial 1-Clique + Cores) ----------------
const CLUB_BRAND_CATALOG = {
  "São Paulo": {
    fakeName: "Tricolor Paulista", fakeAbbr: "MFC",
    officialName: "São Paulo", officialAbbr: "SPFC",
    officialStadium: "MorumBIS",
    wikiClub: "São Paulo Futebol Clube", wikiStadium: "Estádio do Morumbi",
    colors: { primary: "#d91e2a", dark: "#8e131d", deep: "#4e0f17", rgb: "217, 30, 42", top1: "#5e111b", top2: "#3d121a", glow: "rgba(130, 18, 30, 0.24)", s1: "#d91e2a", s2: "#ffffff", s3: "#111111" },
  },
  "Palmeiras": {
    fakeName: "Alviverde Paulista", fakeAbbr: "ALV",
    officialName: "Palmeiras", officialAbbr: "SEP",
    officialStadium: "Allianz Parque",
    wikiClub: "Sociedade Esportiva Palmeiras", wikiStadium: "Allianz Parque",
    colors: { primary: "#007a42", dark: "#00522c", deep: "#003019", rgb: "0, 122, 66", top1: "#074a2c", top2: "#0d3322", glow: "rgba(0, 122, 66, 0.26)", s1: "#007a42", s2: "#ffffff", s3: "#004d29" },
  },
  "Flamengo": {
    fakeName: "Rubro-Negro Carioca", fakeAbbr: "RNC",
    officialName: "Flamengo", officialAbbr: "CRF",
    officialStadium: "Maracanã",
    wikiClub: "Clube de Regatas do Flamengo", wikiStadium: "Estádio do Maracanã",
    colors: { primary: "#c8102e", dark: "#7d0a1c", deep: "#3e050e", rgb: "200, 16, 46", top1: "#6b0d1b", top2: "#2c0e13", glow: "rgba(200, 16, 46, 0.25)", s1: "#c8102e", s2: "#111111", s3: "#c8102e" },
  },
  "Corinthians": {
    fakeName: "Alvinegro do Parque", fakeAbbr: "ADP",
    officialName: "Corinthians", officialAbbr: "SCCP",
    officialStadium: "Neo Química Arena",
    wikiClub: "Sport Club Corinthians Paulista", wikiStadium: "Neo Química Arena",
    colors: { primary: "#9ca3af", dark: "#52525b", deep: "#27272a", rgb: "156, 163, 175", top1: "#2a2a2e", top2: "#1e1e22", glow: "rgba(180, 185, 195, 0.18)", s1: "#111111", s2: "#ffffff", s3: "#111111" },
  },
  "Atlético-MG": {
    fakeName: "Alvinegro de Minas", fakeAbbr: "AGM",
    officialName: "Atlético-MG", officialAbbr: "CAM",
    officialStadium: "Arena MRV",
    wikiClub: "Clube Atlético Mineiro", wikiStadium: "Arena MRV",
    colors: { primary: "#d4af37", dark: "#8c721f", deep: "#3f330d", rgb: "212, 175, 55", top1: "#2c2920", top2: "#1f1d18", glow: "rgba(212, 175, 55, 0.20)", s1: "#111111", s2: "#ffffff", s3: "#111111" },
  },
  "Grêmio": {
    fakeName: "Imortal Gaúcho", fakeAbbr: "IMO",
    officialName: "Grêmio", officialAbbr: "GFPA",
    officialStadium: "Arena do Grêmio",
    wikiClub: "Grêmio Foot-Ball Porto Alegrense", wikiStadium: "Arena do Grêmio",
    colors: { primary: "#0d80bf", dark: "#085480", deep: "#042c44", rgb: "13, 128, 191", top1: "#0c4666", top2: "#122b3a", glow: "rgba(13, 128, 191, 0.25)", s1: "#0d80bf", s2: "#111111", s3: "#ffffff" },
  },
  "Internacional": {
    fakeName: "Colorado do Sul", fakeAbbr: "COL",
    officialName: "Internacional", officialAbbr: "SCI",
    officialStadium: "Beira-Rio",
    wikiClub: "Sport Club Internacional", wikiStadium: "Estádio Beira-Rio",
    colors: { primary: "#e01a22", dark: "#961117", deep: "#4c080b", rgb: "224, 26, 34", top1: "#641014", top2: "#3b1113", glow: "rgba(224, 26, 34, 0.24)", s1: "#e01a22", s2: "#ffffff", s3: "#e01a22" },
  },
  "Botafogo": {
    fakeName: "Estrela Carioca", fakeAbbr: "EST",
    officialName: "Botafogo", officialAbbr: "BFR",
    officialStadium: "Estádio Nilton Santos",
    wikiClub: "Botafogo de Futebol e Regatas", wikiStadium: "Estádio Olímpico Nilton Santos",
    colors: { primary: "#a1a1aa", dark: "#52525b", deep: "#27272a", rgb: "161, 161, 170", top1: "#27272a", top2: "#1b1b1e", glow: "rgba(180, 180, 190, 0.17)", s1: "#111111", s2: "#e4e4e7", s3: "#111111" },
  },
  "Cruzeiro": {
    fakeName: "Raposa Celeste", fakeAbbr: "RAP",
    officialName: "Cruzeiro", officialAbbr: "CEC",
    officialStadium: "Mineirão",
    wikiClub: "Cruzeiro Esporte Clube", wikiStadium: "Estádio Mineirão",
    colors: { primary: "#2563eb", dark: "#1d4ed8", deep: "#1e3a8a", rgb: "37, 99, 235", top1: "#10326e", top2: "#142447", glow: "rgba(37, 99, 235, 0.25)", s1: "#2563eb", s2: "#ffffff", s3: "#1d4ed8" },
  },
  "Bahia": {
    fakeName: "Tricolor de Aço", fakeAbbr: "TDA",
    officialName: "Bahia", officialAbbr: "ECB",
    officialStadium: "Arena Fonte Nova",
    wikiClub: "Esporte Clube Bahia", wikiStadium: "Arena Fonte Nova",
    colors: { primary: "#1d63b8", dark: "#12427d", deep: "#0a2445", rgb: "29, 99, 184", top1: "#103a6e", top2: "#3b1720", glow: "rgba(29, 99, 184, 0.24)", s1: "#1d63b8", s2: "#ffffff", s3: "#d91e2a" },
  },
  "Fortaleza": {
    fakeName: "Leão do Pici", fakeAbbr: "LDP",
    officialName: "Fortaleza", officialAbbr: "FEC",
    officialStadium: "Arena Castelão",
    wikiClub: "Fortaleza Esporte Clube", wikiStadium: "Estádio Governador Plácido Castelo",
    colors: { primary: "#1856a3", dark: "#0e3a70", deep: "#071f3d", rgb: "24, 86, 163", top1: "#0f3564", top2: "#3a151b", glow: "rgba(24, 86, 163, 0.24)", s1: "#1856a3", s2: "#ffffff", s3: "#d91e2a" },
  },
  "Athletico-PR": {
    fakeName: "Furacão Paranaense", fakeAbbr: "FUR",
    officialName: "Athletico-PR", officialAbbr: "CAP",
    officialStadium: "Ligga Arena",
    wikiClub: "Club Athletico Paranaense", wikiStadium: "Arena da Baixada",
    colors: { primary: "#cc1822", dark: "#860f16", deep: "#42070b", rgb: "204, 24, 34", top1: "#580f14", top2: "#261215", glow: "rgba(204, 24, 34, 0.24)", s1: "#cc1822", s2: "#111111", s3: "#cc1822" },
  },
  "Fluminense": {
    fakeName: "Tricolor das Laranjeiras", fakeAbbr: "TDL",
    officialName: "Fluminense", officialAbbr: "FFC",
    officialStadium: "Maracanã",
    wikiClub: "Fluminense Football Club", wikiStadium: "Estádio do Maracanã",
    colors: { primary: "#9a1d3d", dark: "#661228", deep: "#360915", rgb: "154, 29, 61", top1: "#551326", top2: "#143528", glow: "rgba(154, 29, 61, 0.24)", s1: "#8a1538", s2: "#ffffff", s3: "#006341" },
  },
  "Vasco": {
    fakeName: "Gigante da Colina", fakeAbbr: "GDC",
    officialName: "Vasco da Gama", officialAbbr: "CRVG",
    officialStadium: "São Januário",
    wikiClub: "Club de Regatas Vasco da Gama", wikiStadium: "Estádio São Januário",
    colors: { primary: "#b4b4bc", dark: "#666670", deep: "#27272d", rgb: "180, 180, 188", top1: "#2e2e33", top2: "#1c1c20", glow: "rgba(180, 180, 190, 0.16)", s1: "#111111", s2: "#d91e2a", s3: "#ffffff" },
  },
  "Vasco da Gama": {
    fakeName: "Gigante da Colina", fakeAbbr: "GDC",
    officialName: "Vasco da Gama", officialAbbr: "CRVG",
    officialStadium: "São Januário",
    wikiClub: "Club de Regatas Vasco da Gama", wikiStadium: "Estádio São Januário",
    colors: { primary: "#b4b4bc", dark: "#666670", deep: "#27272d", rgb: "180, 180, 188", top1: "#2e2e33", top2: "#1c1c20", glow: "rgba(180, 180, 190, 0.16)", s1: "#111111", s2: "#d91e2a", s3: "#ffffff" },
  },
  "Santos": {
    fakeName: "Peixe da Vila", fakeAbbr: "PDV",
    officialName: "Santos", officialAbbr: "SFC",
    officialStadium: "Vila Belmiro",
    wikiClub: "Santos Futebol Clube", wikiStadium: "Estádio Urbano Caldeira",
    colors: { primary: "#d4d4d8", dark: "#71717a", deep: "#27272a", rgb: "212, 212, 216", top1: "#2d2d30", top2: "#1c1c20", glow: "rgba(212, 212, 216, 0.16)", s1: "#111111", s2: "#ffffff", s3: "#111111" },
  },
  "Red Bull Bragantino": {
    fakeName: "Braga Paulista", fakeAbbr: "BRG",
    officialName: "Red Bull Bragantino", officialAbbr: "RBB",
    officialStadium: "Nabi Abi Chedid",
    wikiClub: "Red Bull Bragantino", wikiStadium: "Estádio Nabi Abi Chedid",
    colors: { primary: "#d92638", dark: "#911824", deep: "#490b12", rgb: "217, 38, 56", top1: "#5e151d", top2: "#2f171b", glow: "rgba(217, 38, 56, 0.22)", s1: "#d92638", s2: "#ffffff", s3: "#1e293b" },
  },
  "Vitória": {
    fakeName: "Leão da Barra", fakeAbbr: "LDB",
    officialName: "Vitória", officialAbbr: "ECV",
    officialStadium: "Barradão",
    wikiClub: "Esporte Clube Vitória", wikiStadium: "Estádio Manoel Barradas",
    colors: { primary: "#c91c22", dark: "#841216", deep: "#41080a", rgb: "201, 28, 34", top1: "#5a1114", top2: "#291416", glow: "rgba(201, 28, 34, 0.23)", s1: "#c91c22", s2: "#111111", s3: "#c91c22" },
  },
  "Juventude": {
    fakeName: "Alviverde da Serra", fakeAbbr: "JUV",
    officialName: "Juventude", officialAbbr: "ECJ",
    officialStadium: "Alfredo Jaconi",
    wikiClub: "Esporte Clube Juventude", wikiStadium: "Estádio Alfredo Jaconi",
    colors: { primary: "#0b8a42", dark: "#075d2c", deep: "#033016", rgb: "11, 138, 66", top1: "#0a4c28", top2: "#112f20", glow: "rgba(11, 138, 66, 0.24)", s1: "#0b8a42", s2: "#ffffff", s3: "#0b8a42" },
  },
  "Ceará": {
    fakeName: "Vozão Alvinegro", fakeAbbr: "VOZ",
    officialName: "Ceará", officialAbbr: "CSC",
    officialStadium: "Arena Castelão",
    wikiClub: "Ceará Sporting Club", wikiStadium: "Estádio Governador Plácido Castelo",
    colors: { primary: "#94a3b8", dark: "#475569", deep: "#1e293b", rgb: "148, 163, 184", top1: "#262b33", top2: "#1a1d22", glow: "rgba(148, 163, 184, 0.17)", s1: "#111111", s2: "#ffffff", s3: "#111111" },
  },
  "Mirassol": {
    fakeName: "Leão do Oeste", fakeAbbr: "LDO",
    officialName: "Mirassol", officialAbbr: "MFC",
    officialStadium: "José Maria de Campos Maia",
    wikiClub: "Mirassol Futebol Clube", wikiStadium: "Estádio José Maria de Campos Maia",
    colors: { primary: "#d4a017", dark: "#967010", deep: "#4a3607", rgb: "212, 160, 23", top1: "#57430f", top2: "#163522", glow: "rgba(212, 160, 23, 0.22)", s1: "#d4a017", s2: "#007a42", s3: "#d4a017" },
  },
  "Coritiba": {
    fakeName: "Coxa Alviverde", fakeAbbr: "COX",
    officialName: "Coritiba", officialAbbr: "CFC",
    officialStadium: "Couto Pereira",
    wikiClub: "Coritiba Foot Ball Club", wikiStadium: "Estádio Couto Pereira",
    colors: { primary: "#007a4d", dark: "#005233", deep: "#00291a", rgb: "0, 122, 77", top1: "#074a30", top2: "#0d3022", glow: "rgba(0, 122, 77, 0.24)", s1: "#007a4d", s2: "#ffffff", s3: "#007a4d" },
  },
  "Remo": {
    fakeName: "Leão Azul", fakeAbbr: "LAZ",
    officialName: "Remo", officialAbbr: "CR",
    officialStadium: "Baenão",
    wikiClub: "Clube do Remo", wikiStadium: "Estádio Evandro Almeida",
    colors: { primary: "#1e4fa8", dark: "#133570", deep: "#091a38", rgb: "30, 79, 168", top1: "#112f64", top2: "#13213c", glow: "rgba(30, 79, 168, 0.24)", s1: "#1e4fa8", s2: "#ffffff", s3: "#1e4fa8" },
  },
};

function isOfficialDBMode() {
  return MEDIA_CACHE.assets["db_mode"]?.value === "official";
}

function getActiveThemeClub() {
  return MEDIA_CACHE.assets["active_theme_club"]?.value || "São Paulo";
}

function applyClubTheme(rawName, persist = false) {
  const entry = CLUB_BRAND_CATALOG[rawName] || CLUB_BRAND_CATALOG["São Paulo"];
  const c = entry.colors;
  const r = document.documentElement.style;
  r.setProperty("--red", c.primary);
  r.setProperty("--red-dark", c.dark);
  r.setProperty("--red-deep", c.deep);
  r.setProperty("--club-rgb", c.rgb);
  r.setProperty("--club-topbar-bg", `linear-gradient(90deg, ${c.top1} 0%, ${c.top2} 38%, #241d22 75%, #1d161b 100%)`);
  r.setProperty("--club-glow", c.glow);
  r.setProperty("--club-stripe-1", c.s1);
  r.setProperty("--club-stripe-2", c.s2);
  r.setProperty("--club-stripe-3", c.s3);
  if (persist) {
    setMediaAsset("active_theme_club", "theme", rawName).catch(() => {});
  }
}

function getMediaClubList() {
  const fromData = Array.isArray(DATA?.catalog?.all_club_names) ? DATA.catalog.all_club_names : [];
  return Array.from(new Set(["São Paulo", ...fromData, ...Object.keys(CLUB_BRAND_CATALOG)])).sort((a, b) => a.localeCompare(b, "pt-BR"));
}

// ---------------- Helpers públicos de resolução de mídia + fallback ----------------
function getClubDisplayName(rawName) {
  if (!rawName) return "";
  const entry = CLUB_BRAND_CATALOG[rawName];
  const key = `club_name:${mediaSlug(rawName)}`;
  const hit = MEDIA_CACHE.assets[key];
  if (hit && hit.value && String(hit.value).trim()) return String(hit.value).trim();
  if (isOfficialDBMode()) {
    return entry ? entry.officialName : rawName;
  }
  return entry ? entry.fakeName : rawName;
}

function getClubAbbr(rawName) {
  const entry = CLUB_BRAND_CATALOG[rawName];
  if (entry) return isOfficialDBMode() ? entry.officialAbbr : entry.fakeAbbr;
  return abbr(getClubDisplayName(rawName));
}

function getClubCrestUrl(rawName) {
  const hit = MEDIA_CACHE.assets[`club_crest:${mediaSlug(rawName)}`];
  return hit ? hit.value : null;
}

function renderClubCrest(rawName, sizeClass = "sm", clickable = false) {
  const url = getClubCrestUrl(rawName);
  const disp = getClubDisplayName(rawName);
  const clickAttr = clickable ? `style="cursor:pointer" onclick="openClubModal('${escAttr(rawName)}')"` : "";
  if (url) {
    const dim = sizeClass === "lg" ? 44 : sizeClass === "md" ? 32 : 22;
    return `<img src="${url}" alt="${esc(disp)}" class="custom-crest ${sizeClass}" style="width:${dim}px;height:${dim}px;object-fit:contain;border-radius:4px;${clickable ? "cursor:pointer" : ""}" ${clickable ? `onclick="openClubModal('${escAttr(rawName)}')"` : ""} />`;
  }
  const entry = CLUB_BRAND_CATALOG[rawName];
  const label = getClubAbbr(rawName);
  if (rawName === "São Paulo") {
    return `<div class="spfc-crest ${sizeClass}" ${clickAttr} title="${esc(disp)}"><div class="crest-top">${esc(label)}</div><div class="crest-stripes"><i class="r"></i><i class="w"></i><i class="b"></i></div></div>`;
  }
  if (entry) {
    const c = entry.colors;
    return `<div class="spfc-crest ${sizeClass}" ${clickAttr} title="${esc(disp)}"><div class="crest-top">${esc(label)}</div><div class="crest-stripes"><i style="background:${c.s1};flex:1"></i><i style="background:${c.s2};width:22%"></i><i style="background:${c.s3};flex:1"></i></div></div>`;
  }
  return `<div class="opp-crest ${sizeClass === "sm" ? "xs" : ""}" ${clickAttr} title="${esc(disp)}">${esc(label)}</div>`;
}

function getStadiumBgUrl(homeClub, compName = "") {
  const cHit = homeClub ? MEDIA_CACHE.assets[`stadium:${mediaSlug(homeClub)}`] : null;
  if (cHit && cHit.value) return cHit.value;
  const compHit = compName ? MEDIA_CACHE.assets[`stadium:${mediaSlug(compName)}`] : null;
  if (compHit && compHit.value) return compHit.value;
  return "/static/img/morumbis_night.jpg";
}

function getCompLogoUrl(compName) {
  const hit = MEDIA_CACHE.assets[`comp_logo:${mediaSlug(compName)}`];
  return hit ? hit.value : null;
}

function renderCompLogo(compName, size = 18) {
  const url = getCompLogoUrl(compName);
  if (!url) return "";
  return `<img src="${url}" alt="${esc(compName)}" style="width:${size}px;height:${size}px;object-fit:contain;vertical-align:middle;margin-right:5px;border-radius:2px" />`;
}

function getPresidentPhotoUrl() {
  const hit = MEDIA_CACHE.assets["president_photo"];
  return hit ? hit.value : null;
}

function renderPresidentAvatar(size = 28, presName = "") {
  const url = getPresidentPhotoUrl();
  const initials = (presName || DATA?.state?.president || "PR").split(/\s+/).slice(0, 2).map(x => x[0]).join("").toUpperCase();
  if (url) {
    return `<img src="${url}" alt="${esc(presName || "Presidente")}" class="pres-avatar" style="width:${size}px;height:${size}px" />`;
  }
  return `<span class="pres-avatar-fallback" style="width:${size}px;height:${size}px;font-size:${Math.max(10, Math.round(size * 0.38))}px">${esc(initials)}</span>`;
}

function getPlayerPhotoUrl(player) {
  if (!player) return null;
  const pid = String(player.id ?? player.name);
  const direct = MEDIA_CACHE.assets[`player_photo:${pid}`];
  if (direct && direct.value) return direct.value;

  // Se for regen/Cotia/gerado proceduralmente e existir pack de regens, vincula persistentemente
  const isRegen = Boolean(player.cotia || player.is_regen || Number(player.id || 0) >= 100 || (player.signed_date && String(player.signed_date) >= "2027-01-05"));
  if (isRegen && MEDIA_CACHE.regenPool.length > 0) {
    let assignedId = MEDIA_CACHE.regenMap[pid];
    let imgObj = MEDIA_CACHE.regenPool.find(x => x.id === assignedId);
    if (!imgObj) {
      // Hash determinístico pelo ID para atribuir e persistir
      let h = 0;
      for (let i = 0; i < pid.length; i++) h = ((h * 31) + pid.charCodeAt(i)) >>> 0;
      imgObj = MEDIA_CACHE.regenPool[h % MEDIA_CACHE.regenPool.length];
      MEDIA_CACHE.regenMap[pid] = imgObj.id;
      idbPut("regen_pack", { key: "assignments", map: MEDIA_CACHE.regenMap });
    }
    return imgObj.dataUrl;
  }
  return null;
}

function renderPlayerAvatar(player, size = 32) {
  const url = getPlayerPhotoUrl(player);
  const initials = String(player?.name || "AT").split(/\s+/).slice(0, 2).map(x => x[0]).join("").toUpperCase();
  if (url) {
    return `<img src="${url}" alt="${esc(player.name)}" class="player-avatar" style="width:${size}px;height:${size}px" />`;
  }
  return `<span class="player-avatar-fallback" style="width:${size}px;height:${size}px;font-size:${Math.max(10, Math.round(size * 0.36))}px">${esc(initials)}</span>`;
}

// ---------------- Persistência de Saves em IndexedDB + Export/Import JSON ----------------
function buildSaveRecord(id, name, state, computed, isAutosave = false) {
  return {
    id,
    name,
    isAutosave: Boolean(isAutosave),
    updatedAt: Date.now(),
    date: state.date || "2027-01-04",
    season: state.season || 2027,
    president: state.president || "Presidente",
    cash: Number(state.finance?.cash || 0),
    brPos: Number(computed?.brasileirao_pos || 1),
    state: JSON.parse(JSON.stringify(state)),
  };
}

async function saveCurrentToIDB(customName = "", isAutosave = false) {
  if (!DATA?.state) return null;
  const s = DATA.state;
  const id = isAutosave ? "autosave_monthly" : `save_${Date.now()}`;
  const label = isAutosave
    ? `Autosave Mensal — ${s.president} (${s.date.slice(0, 7)})`
    : (customName.trim() || `${s.president} — ${fmtDateBR(s.date)} (Temp. ${s.season})`);
  const rec = buildSaveRecord(id, label, s, DATA.computed, isAutosave);
  await idbPut("saves", rec);
  MEDIA_CACHE.saves = [rec, ...MEDIA_CACHE.saves.filter(x => x.id !== id)].sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0));
  return rec;
}

async function maybeMonthlyAutosave() {
  if (!DATA?.state?.date) return;
  const ym = DATA.state.date.slice(0, 7);
  if (LAST_AUTOSAVE_YM && LAST_AUTOSAVE_YM !== ym) {
    await saveCurrentToIDB("", true);
  }
  LAST_AUTOSAVE_YM = ym;
}

async function loadSaveFromIDB(saveId) {
  const rec = MEDIA_CACHE.saves.find(x => x.id === saveId);
  if (!rec || !rec.state) {
    showToast(["Save não encontrado no armazenamento local."], true);
    return;
  }
  const res = await api("/api/import_save", { state: rec.state });
  if (res.ok && res.data) {
    DATA = res.data;
    if (typeof resetUiStateAndModals === "function") resetUiStateAndModals();
    CAL_MONTH = Number(DATA.state.date.split("-")[1]);
    COMP_YEAR = "current";
    FIN_YEAR = "current";
    LAST_AUTOSAVE_YM = DATA.state.date.slice(0, 7);
    syncLocalBudgetDraft(true);
    closePreMandateHub();
    renderAll();
    showToast(res.messages || [`Save '${rec.name}' carregado!`]);
  } else {
    showToast(res.messages || ["Falha ao carregar o save."], true);
  }
}

async function deleteSaveFromIDB(saveId) {
  await idbDelete("saves", saveId);
  MEDIA_CACHE.saves = MEDIA_CACHE.saves.filter(x => x.id !== saveId);
  renderPreMandateHub();
  showToast(["Save removido do IndexedDB."]);
}

async function exportSaveJSON(saveId = null) {
  let stateObj = null;
  let filename = "spfc_save.json";
  if (saveId) {
    const rec = MEDIA_CACHE.saves.find(x => x.id === saveId);
    if (rec && rec.state) {
      stateObj = rec.state;
      filename = `spfc_${mediaSlug(rec.president)}_${rec.date}.json`;
    }
  } else if (DATA?.state) {
    stateObj = DATA.state;
    filename = `spfc_${mediaSlug(DATA.state.president)}_${DATA.state.date}.json`;
  }
  if (!stateObj) return;
  const payload = {
    app: "Presidente Tricolor",
    version: "9.5",
    exported_at: new Date().toISOString(),
    state: stateObj,
  };
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 200);
  showToast([`Backup exportado: ${filename}`]);
}

async function importSaveJSONFile(file) {
  if (!file) return;
  try {
    const txt = await file.text();
    const parsed = JSON.parse(txt);
    const stateObj = parsed.state || parsed;
    const res = await api("/api/import_save", { state: stateObj });
    if (res.ok && res.data) {
      DATA = res.data;
      if (typeof resetUiStateAndModals === "function") resetUiStateAndModals();
      CAL_MONTH = Number(DATA.state.date.split("-")[1]);
      COMP_YEAR = "current";
      FIN_YEAR = "current";
      LAST_AUTOSAVE_YM = DATA.state.date.slice(0, 7);
      syncLocalBudgetDraft(true);
      await saveCurrentToIDB(`Importado — ${DATA.state.president} (${DATA.state.date})`, false);
      closePreMandateHub();
      renderAll();
      showToast(res.messages || ["Save JSON importado com sucesso!"]);
    } else {
      showToast(res.messages || ["Arquivo JSON inválido."], true);
    }
  } catch (err) {
    showToast(["Não foi possível ler o arquivo .json selecionado."], true);
  }
}

// ---------------- Hub Pré-Mandato & Central de Mídia Customizável ----------------
function openPreMandateHub(tab = "new") {
  HUB_ACTIVE_TAB = tab;
  HUB_PRES_PHOTO_DRAFT = getPresidentPhotoUrl();
  HUB_SELECTED_MODEL = DATA?.state?.club_game_model || "pressao_alta";
  const el = document.getElementById("pre-mandate-hub");
  if (el) {
    el.classList.add("show");
    renderPreMandateHub();
  }
}

function closePreMandateHub() {
  const el = document.getElementById("pre-mandate-hub");
  if (el) el.classList.remove("show");
}

function setHubTab(tab) {
  HUB_ACTIVE_TAB = tab;
  renderPreMandateHub();
}

function setMediaTab(tab) {
  MEDIA_ACTIVE_TAB = tab;
  MEDIA_SEARCH = "";
  renderPreMandateHub();
}

function selectHubGameModel(modelKey) {
  HUB_SELECTED_MODEL = modelKey;
  renderPreMandateHub();
}

async function onHubPresPhotoUpload(inputEl) {
  const file = inputEl?.files?.[0];
  if (!file) return;
  const dataUrl = await fileToCompressedDataUrl(file, 320, 320, 0.88);
  HUB_PRES_PHOTO_DRAFT = dataUrl;
  await setMediaAsset("president_photo", "president", dataUrl);
  renderPreMandateHub();
  if (DATA) renderAll();
}

async function onHubStartNewGame() {
  const pres = (document.getElementById("hub-in-pres")?.value || "").trim() || "Henrique Alvarenga";
  const vice = (document.getElementById("hub-in-vice")?.value || "").trim() || "Paulo Cesar Mendonça";
  if (!HUB_SELECTED_MODEL) {
    showToast(["Selecione um Modelo de Jogo do Clube para iniciar o mandato."], true);
    return;
  }
  const res = await api("/api/new_game", {
    president: pres,
    vice: vice,
    club_game_model: HUB_SELECTED_MODEL,
  });
  if (res.data) {
    DATA = res.data;
    if (typeof resetUiStateAndModals === "function") resetUiStateAndModals();
    CAL_MONTH = Number(DATA.state.date.split("-")[1]);
    COMP_YEAR = "current";
    FIN_YEAR = "current";
    SELECTED_COUNCILOR_ID = null;
    LAST_CABINET_SHOWN_ID = null;
    CABINET_SELECTED_OPT_ID = null;
    INBOX_SELECTED_ID = null;
    LAST_AUTOSAVE_YM = DATA.state.date.slice(0, 7);
    syncLocalBudgetDraft(true);
    await saveCurrentToIDB(`Início — ${pres} (2027)`, false);
    closePreMandateHub();
    goScreen("home");
    showToast(res.messages || [`Mandato iniciado com ${pres}!`]);
  }
}

async function onManualSaveClick() {
  const name = document.getElementById("hub-save-name")?.value || "";
  const rec = await saveCurrentToIDB(name, false);
  if (rec) {
    renderPreMandateHub();
    showToast([`Jogo salvo no IndexedDB: ${rec.name}`]);
  }
}

async function onMediaUpload(key, kind, inputEl, maxW = 256, maxH = 256) {
  const file = inputEl?.files?.[0];
  if (!file) return;
  const url = await fileToCompressedDataUrl(file, maxW, maxH, 0.85);
  await setMediaAsset(key, kind, url);
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast(["Mídia customizada salva no IndexedDB!"]);
}

async function onClubNameSave(rawName, inputId) {
  const val = (document.getElementById(inputId)?.value || "").trim();
  const key = `club_name:${mediaSlug(rawName)}`;
  if (!val || val === rawName) {
    await deleteMediaAsset(key);
  } else {
    await setMediaAsset(key, "club_name", val);
  }
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast([`Nome de exibição atualizado para ${val || rawName}.`]);
}

// ==================== v9.3 BULK IMPORT (FM-STYLE PACKS: PASTA / MÚLTIPLOS / .ZIP + config.xml / mapping.json) ====================
let MEDIA_BULK_REPORT = null;

function normalizeMediaKey(raw) {
  return String(raw || "")
    .replace(/\.[a-zA-Z0-9]{2,5}$/, "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "");
}

function _mimeFromName(name) {
  const ext = String(name || "").split(".").pop().toLowerCase();
  if (ext === "png") return "image/png";
  if (ext === "webp") return "image/webp";
  if (ext === "gif") return "image/gif";
  if (ext === "svg") return "image/svg+xml";
  return "image/jpeg";
}

function _isImageName(name) {
  return /\.(png|jpe?g|webp|gif)$/i.test(String(name || ""));
}

async function extractZipEntries(zipFile) {
  const buf = await zipFile.arrayBuffer();
  const view = new DataView(buf);
  const bytes = new Uint8Array(buf);
  // Procura End of Central Directory (0x06054b50)
  let eocd = -1;
  for (let i = bytes.length - 22; i >= Math.max(0, bytes.length - 65557); i--) {
    if (view.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
  }
  if (eocd < 0) throw new Error("Arquivo ZIP inválido ou não suportado.");
  const count = view.getUint16(eocd + 10, true);
  let cdOff = view.getUint32(eocd + 16, true);
  const dec = new TextDecoder("utf-8");
  const out = [];
  for (let idx = 0; idx < count && cdOff + 46 <= bytes.length; idx++) {
    if (view.getUint32(cdOff, true) !== 0x02014b50) break;
    const method = view.getUint16(cdOff + 10, true);
    const compSize = view.getUint32(cdOff + 20, true);
    const nameLen = view.getUint16(cdOff + 28, true);
    const extraLen = view.getUint16(cdOff + 30, true);
    const commentLen = view.getUint16(cdOff + 32, true);
    const localOff = view.getUint32(cdOff + 42, true);
    const rawName = dec.decode(bytes.slice(cdOff + 46, cdOff + 46 + nameLen));
    cdOff += 46 + nameLen + extraLen + commentLen;
    if (!rawName || rawName.endsWith("/") || rawName.includes("__MACOSX/")) continue;
    if (view.getUint32(localOff, true) !== 0x04034b50) continue;
    const lNameLen = view.getUint16(localOff + 26, true);
    const lExtraLen = view.getUint16(localOff + 28, true);
    const dataStart = localOff + 30 + lNameLen + lExtraLen;
    const slice = bytes.slice(dataStart, dataStart + compSize);
    let dataBytes = null;
    if (method === 0) {
      dataBytes = slice;
    } else if (method === 8 && typeof DecompressionStream !== "undefined") {
      try {
        const ds = new DecompressionStream("deflate-raw");
        const stream = new Blob([slice]).stream().pipeThrough(ds);
        const ab = await new Response(stream).arrayBuffer();
        dataBytes = new Uint8Array(ab);
      } catch (_e) {
        continue;
      }
    } else {
      continue;
    }
    const baseName = rawName.split("/").pop();
    const mime = rawName.toLowerCase().endsWith(".json")
      ? "application/json"
      : (rawName.toLowerCase().endsWith(".xml") ? "text/xml" : _mimeFromName(baseName));
    out.push(new File([dataBytes], baseName, { type: mime }));
  }
  return out;
}

async function parsePackMappings(files) {
  const mapByFile = {}; // normalizedFilename -> targetIdOrName
  for (const f of files) {
    const ln = String(f.name || "").toLowerCase();
    if (ln === "mapping.json") {
      try {
        const obj = JSON.parse(await f.text());
        if (obj && typeof obj === "object") {
          for (const [k, v] of Object.entries(obj)) {
            mapByFile[normalizeMediaKey(k)] = String(v);
          }
        }
      } catch (_e) {}
    } else if (ln === "config.xml") {
      try {
        const txt = await f.text();
        // Padrão FM: <record from="arquivo" to="graphics/pictures/club/1234/logo"/>
        const re = /<record\b[^>]*from=["']([^"']+)["'][^>]*to=["']([^"']+)["'][^>]*>/gi;
        let m;
        while ((m = re.exec(txt)) !== null) {
          const fromKey = normalizeMediaKey(m[1].split("/").pop());
          const toParts = m[2].split("/").filter(Boolean);
          const targetId = toParts.find(p => /^\d+$/.test(p)) || toParts[toParts.length - 2] || toParts[toParts.length - 1];
          if (fromKey && targetId) mapByFile[fromKey] = targetId;
        }
      } catch (_e) {}
    }
  }
  return mapByFile;
}

function _getBulkTargets(category) {
  const clubs = DATA?.catalog?.all_club_names || ["São Paulo", "Palmeiras", "Corinthians", "Santos", "Flamengo"];
  const comps = DATA?.catalog?.all_comp_names || ["Brasileirão Série A", "Brasileirão Série B", "Brasileirão Série C", "Brasileirão Série D", "Paulistão", "Copa do Brasil", "Libertadores", "Sul-Americana"];
  const squad = DATA?.state?.football?.squad || [];
  if (category === "stadiums") {
    return [...clubs, ...comps].map(nm => ({ key: `stadium:${mediaSlug(nm)}`, label: nm, aliases: [normalizeMediaKey(nm), normalizeMediaKey(mediaSlug(nm))] }));
  }
  if (category === "clubs") {
    return clubs.map(nm => ({ key: `club_crest:${mediaSlug(nm)}`, label: nm, aliases: [normalizeMediaKey(nm), normalizeMediaKey(mediaSlug(nm)), normalizeMediaKey(getClubDisplayName(nm))] }));
  }
  if (category === "comps") {
    return comps.map(nm => ({ key: `comp_logo:${mediaSlug(nm)}`, label: nm, aliases: [normalizeMediaKey(nm), normalizeMediaKey(mediaSlug(nm))] }));
  }
  if (category === "players") {
    return squad.map(p => ({ key: `player_photo:${p.id}`, label: `${p.name} (#${p.id})`, aliases: [String(p.id), normalizeMediaKey(p.name), normalizeMediaKey(String(p.name).split(" ").pop())] }));
  }
  return [];
}

async function bulkImportMedia(category, inputEl) {
  const rawFiles = Array.from(inputEl?.files || []);
  if (!rawFiles.length) return;
  let allFiles = [];
  for (const f of rawFiles) {
    if (/\.zip$/i.test(f.name)) {
      try {
        const inner = await extractZipEntries(f);
        allFiles.push(...inner);
      } catch (err) {
        showToast([`Erro ao ler ${f.name}: ${err.message || err}`]);
      }
    } else {
      allFiles.push(f);
    }
  }
  if (inputEl) inputEl.value = "";

  const imgFiles = allFiles.filter(f => _isImageName(f.name));
  if (!imgFiles.length) {
    showToast(["Nenhuma imagem PNG/JPG/WEBP válida encontrada no pacote selecionado."]);
    return;
  }

  if (category === "regens") {
    let added = 0;
    for (const f of imgFiles.slice(0, 120)) {
      const url = await fileToCompressedDataUrl(f, 220, 220, 0.82);
      MEDIA_CACHE.regenPool.push({
        id: `rg_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
        name: f.name,
        dataUrl: url,
      });
      added++;
    }
    await idbPut("regen_pack", { key: "pool", images: MEDIA_CACHE.regenPool });
    MEDIA_BULK_REPORT = { category, matched: added, unmatched: [] };
    renderPreMandateHub();
    if (DATA) renderAll();
    showToast([`${added} imagem(ns) adicionada(s) ao Pack de Regens (total: ${MEDIA_CACHE.regenPool.length}).`]);
    return;
  }

  const mapByFile = await parsePackMappings(allFiles);
  const targets = _getBulkTargets(category);
  const maxDim = category === "stadiums" ? [960, 540] : (category === "players" ? [220, 220] : [160, 160]);
  const assetType = category === "stadiums" ? "stadium" : (category === "clubs" ? "club_crest" : (category === "comps" ? "comp_logo" : "player_photo"));

  let matched = 0;
  const unmatched = [];
  for (const f of imgFiles.slice(0, 150)) {
    const fNorm = normalizeMediaKey(f.name);
    const mappedRaw = mapByFile[fNorm];
    const mappedNorm = mappedRaw ? normalizeMediaKey(mappedRaw) : null;
    let target = targets.find(t => t.aliases.includes(fNorm) || (mappedNorm && t.aliases.includes(mappedNorm)));
    if (!target) {
      target = targets.find(t => t.aliases.some(a => a && a.length >= 4 && (fNorm.includes(a) || a.includes(fNorm))));
    }
    const dataUrl = await fileToCompressedDataUrl(f, maxDim[0], maxDim[1], 0.84);
    if (target) {
      await setMediaAsset(target.key, assetType, dataUrl);
      matched++;
    } else {
      unmatched.push({ name: f.name, dataUrl, assetType });
    }
  }
  MEDIA_BULK_REPORT = { category, matched, unmatched };
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast([`${matched} arquivo(s) vinculado(s) automaticamente${unmatched.length ? `, ${unmatched.length} não reconhecido(s)` : "!"}`]);
}

async function assignUnmatchedBulk(idx, targetKey) {
  if (!MEDIA_BULK_REPORT || !targetKey) return;
  const item = MEDIA_BULK_REPORT.unmatched[idx];
  if (!item) return;
  await setMediaAsset(targetKey, item.assetType, item.dataUrl);
  MEDIA_BULK_REPORT.unmatched.splice(idx, 1);
  MEDIA_BULK_REPORT.matched++;
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast([`${item.name} vinculado manualmente!`]);
}

function renderBulkToolbar(category, labelTxt) {
  return `
    <div class="flex-row" style="gap:6px;flex-wrap:wrap;margin-bottom:8px;padding:7px 9px;background:rgba(15,23,42,0.55);border:1px solid var(--border-subtle);border-radius:6px">
      <span class="muted" style="font-size:11px;margin-right:auto">${esc(labelTxt)}</span>
      <label class="fm-btn sm primary" style="cursor:pointer" title="Selecione vários arquivos PNG/JPG/WEBP ou um arquivo .ZIP">Importar Pack (Múltiplos / .ZIP)<input type="file" accept="image/*,.zip,.json,.xml" multiple style="display:none" onchange="bulkImportMedia('${category}',this)"></label>
      <label class="fm-btn sm" style="cursor:pointer" title="Importar pasta inteira (suporta mapping.json ou config.xml estilo FM)">Importar Pasta<input type="file" webkitdirectory multiple style="display:none" onchange="bulkImportMedia('${category}',this)"></label>
    </div>`;
}

function renderBulkReportBox(category) {
  if (!MEDIA_BULK_REPORT || MEDIA_BULK_REPORT.category !== category) return "";
  const rep = MEDIA_BULK_REPORT;
  const targets = _getBulkTargets(category);
  return `
    <div class="bulk-report-box">
      <div class="between">
        <b>Resumo da Importação: <span style="color:#4ade80">${rep.matched} vinculado(s)</span>${rep.unmatched.length ? ` • <span style="color:#fbbf24">${rep.unmatched.length} não reconhecido(s)</span>` : ""}</b>
        <button class="fm-btn sm" onclick="MEDIA_BULK_REPORT=null;renderPreMandateHub()">Fechar</button>
      </div>
      ${rep.unmatched.slice(0, 12).map((u, i) => `
        <div class="bulk-unmatched-row">
          <img src="${u.dataUrl}" style="width:26px;height:26px;object-fit:cover;border-radius:4px" />
          <span style="flex:1;min-width:120px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(u.name)}</span>
          <select onchange="assignUnmatchedBulk(${i},this.value)" style="max-width:220px">
            <option value="">Vincular a...</option>
            ${targets.slice(0, 60).map(t => `<option value="${escAttr(t.key)}">${esc(t.label)}</option>`).join("")}
          </select>
        </div>`).join("")}
    </div>`;
}

async function onImportRivalSquadsJson(inputEl) {
  const file = inputEl?.files?.[0];
  if (!file) return;
  try {
    const obj = JSON.parse(await file.text());
    if (typeof sendAction === "function") {
      await sendAction("import_rival_squads", { squads: obj });
    }
  } catch (err) {
    showToast([`JSON de elencos rivais inválido: ${err.message || err}`]);
  } finally {
    if (inputEl) inputEl.value = "";
  }
}

async function onRegenPackUpload(inputEl) {
  const files = Array.from(inputEl?.files || []);
  if (!files.length) return;
  for (const f of files.slice(0, 40)) {
    const url = await fileToCompressedDataUrl(f, 220, 220, 0.82);
    MEDIA_CACHE.regenPool.push({
      id: `rg_${Date.now()}_${Math.random().toString(36).slice(2, 7)}`,
      name: f.name,
      dataUrl: url,
    });
  }
  await idbPut("regen_pack", { key: "pool", images: MEDIA_CACHE.regenPool });
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast([`${files.length} imagem(ns) adicionada(s) ao Pack de Regens (total: ${MEDIA_CACHE.regenPool.length}).`]);
}

async function onClearRegenPack() {
  MEDIA_CACHE.regenPool = [];
  MEDIA_CACHE.regenMap = {};
  await idbPut("regen_pack", { key: "pool", images: [] });
  await idbPut("regen_pack", { key: "assignments", map: {} });
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast(["Pack de Regens limpo."]);
}

function renderMediaCenterBody() {
  const clubs = DATA?.catalog?.all_club_names || ["São Paulo", "Palmeiras", "Corinthians", "Santos", "Flamengo", "Botafogo", "Internacional", "Atlético-MG", "Grêmio", "Cruzeiro", "Fluminense", "Bahia", "Fortaleza"];
  const comps = DATA?.catalog?.all_comp_names || ["Brasileirão Série A", "Brasileirão Série B", "Brasileirão Série C", "Brasileirão Série D", "Paulistão", "Copa do Brasil", "Libertadores", "Sul-Americana"];
  const squad = DATA?.state?.football?.squad || [];
  const q = MEDIA_SEARCH.trim().toLowerCase();

  const subTabs = `
    <div class="hub-subtabs">
      <button class="fm-btn sm ${MEDIA_ACTIVE_TAB === "pres" ? "primary" : ""}" onclick="setMediaTab('pres')">Foto do Presidente</button>
      <button class="fm-btn sm ${MEDIA_ACTIVE_TAB === "stadiums" ? "primary" : ""}" onclick="setMediaTab('stadiums')">Estádios</button>
      <button class="fm-btn sm ${MEDIA_ACTIVE_TAB === "clubs" ? "primary" : ""}" onclick="setMediaTab('clubs')">Clubes (Nome &amp; Escudo)</button>
      <button class="fm-btn sm ${MEDIA_ACTIVE_TAB === "comps" ? "primary" : ""}" onclick="setMediaTab('comps')">Competições</button>
      <button class="fm-btn sm ${MEDIA_ACTIVE_TAB === "players" ? "primary" : ""}" onclick="setMediaTab('players')">Jogadores &amp; Pack de Regens</button>
    </div>`;

  if (MEDIA_ACTIVE_TAB === "pres") {
    const pUrl = getPresidentPhotoUrl();
    return `${subTabs}
      <div class="hub-media-card">
        <div class="flex-row" style="gap:16px;align-items:center">
          ${renderPresidentAvatar(72, DATA?.state?.president)}
          <div style="flex:1">
            <b>Foto Pessoal do Presidente</b>
            <div class="muted" style="font-size:12px;margin:4px 0 8px">Exibida no topo, nas respostas enviadas na Caixa de Entrada e em notas oficiais/coletivas.</div>
            <div class="flex-row" style="gap:8px;flex-wrap:wrap">
              <label class="fm-btn sm primary" style="cursor:pointer">Carregar Foto<input type="file" accept="image/*" style="display:none" onchange="onMediaUpload('president_photo','president',this,320,320)"></label>
              ${pUrl ? `<button class="fm-btn sm" onclick="deleteMediaAsset('president_photo').then(()=>{renderPreMandateHub();if(DATA)renderAll();})">Remover Foto</button>` : ""}
            </div>
          </div>
        </div>
      </div>`;
  }

  if (MEDIA_ACTIVE_TAB === "stadiums") {
    const targets = [...clubs.slice(0, 28), ...comps].filter(x => !q || x.toLowerCase().includes(q));
    return `${subTabs}
      ${renderBulkToolbar("stadiums", "Importe estádios em lote (ex.: morumbis.jpg, palmeiras.png) ou ZIP/pasta com mapping.json.")}
      ${renderBulkReportBox("stadiums")}
      <div class="between" style="margin-bottom:8px;gap:8px">
        <span class="muted" style="font-size:12px">Substitui o fundo do card de Próximo Jogo pelo estádio do mandante (ex.: MorumBIS em casa, estádio rival fora).</span>
        <input type="text" placeholder="Filtrar clube/competição..." value="${esc(MEDIA_SEARCH)}" oninput="MEDIA_SEARCH=this.value;renderPreMandateHub()" style="width:220px" />
      </div>
      <div class="hub-media-list thin-scroll">
        ${targets.map(nm => {
          const k = `stadium:${mediaSlug(nm)}`;
          const url = MEDIA_CACHE.assets[k]?.value;
          return `<div class="hub-media-row">
            <div class="flex-row" style="gap:10px">
              <div class="media-thumb-wide" style="background-image:url('${url || "/static/img/morumbis_night.jpg"}')"></div>
              <div><b>${esc(nm)}</b><div class="muted" style="font-size:11px">${url ? "Imagem customizada ativa" : "Usando fundo padrão (fallback)"}</div></div>
            </div>
            <div class="flex-row" style="gap:6px">
              <button class="fm-btn sm" onclick="fetchClubFromWikipedia('${escAttr(nm)}','stadium')">Wikipédia</button>
              <label class="fm-btn sm primary" style="cursor:pointer">Upload<input type="file" accept="image/*" style="display:none" onchange="onMediaUpload('${k}','stadium',this,960,540)"></label>
              ${url ? `<button class="fm-btn sm" onclick="deleteMediaAsset('${k}').then(()=>{renderPreMandateHub();if(DATA)renderAll();})">Padrão</button>` : ""}
            </div>
          </div>`;
        }).join("")}
      </div>`;
  }

  if (MEDIA_ACTIVE_TAB === "clubs") {
    const allClubs = getMediaClubList();
    const list = allClubs.filter(c => !q || c.toLowerCase().includes(q) || getClubDisplayName(c).toLowerCase().includes(q));
    return `${subTabs}
      ${renderBulkToolbar("clubs", "Importe pack de escudos (ex.: sao_paulo.png, palmeiras.png) ou ZIP/pasta com config.xml/mapping.json.")}
      <div class="between" style="margin-bottom:8px;gap:8px;padding:8px 10px;background:var(--bg-panel-deep);border:1px solid var(--border-subtle);border-radius:6px;flex-wrap:wrap">
        <span class="muted" style="font-size:11.5px"><b>DB Extraoficial / Wikipédia:</b> crie sua própria DB editando os nomes/estádios abaixo, busque na Wikipédia ou importe/exporte um JSON.</span>
        <div class="flex-row" style="gap:6px">
          <button class="fm-btn sm primary" onclick="exportCustomMediaDB()">Exportar Minha DB (.json)</button>
          <label class="fm-btn sm good" style="cursor:pointer">Importar DB (.json)<input type="file" accept=".json,application/json" style="display:none" onchange="importUnofficialMediaDBFile(this.files[0])"></label>
        </div>
      </div>
      ${renderBulkReportBox("clubs")}
      <div class="between" style="margin-bottom:8px;gap:8px">
        <span class="muted" style="font-size:12px">Edite o nome exibido e mapeie o escudo (PNG/JPG/WEBP) por ID de clube com persistência em IndexedDB.</span>
        <input type="text" placeholder="Buscar clube..." value="${esc(MEDIA_SEARCH)}" oninput="MEDIA_SEARCH=this.value;renderPreMandateHub()" style="width:220px" />
      </div>
      <div class="hub-media-list thin-scroll">
        ${list.map((nm, idx) => {
          const cKey = `club_crest:${mediaSlug(nm)}`;
          const url = MEDIA_CACHE.assets[cKey]?.value;
          const inpId = `club-nm-${idx}`;
          return `<div class="hub-media-row">
            <div class="flex-row" style="gap:10px;flex:1">
              ${renderClubCrest(nm, "md", false)}
              <input id="${inpId}" type="text" value="${esc(getClubDisplayName(nm))}" style="width:180px" />
              <button class="fm-btn sm" onclick="onClubNameSave('${escAttr(nm)}','${inpId}')">Renomear</button>
              <button class="fm-btn sm" onclick="fetchClubFromWikipedia('${escAttr(nm)}','club')">Wikipédia</button>
              <span class="muted" style="font-size:10.5px">ID: ${mediaSlug(nm)}</span>
            </div>
            <div class="flex-row" style="gap:6px">
              <label class="fm-btn sm primary" style="cursor:pointer">Escudo<input type="file" accept="image/*" style="display:none" onchange="onMediaUpload('${cKey}','club_crest',this,160,160)"></label>
              ${url ? `<button class="fm-btn sm" onclick="deleteMediaAsset('${cKey}').then(()=>{renderPreMandateHub();if(DATA)renderAll();})">Limpar</button>` : ""}
            </div>
          </div>`;
        }).join("")}
      </div>`;
  }

  if (MEDIA_ACTIVE_TAB === "comps") {
    return `${subTabs}
      ${renderBulkToolbar("comps", "Importe logos de competições em lote (ex.: libertadores.png, paulistao.png).")}
      ${renderBulkReportBox("comps")}
      <div class="muted" style="font-size:12px;margin-bottom:8px">Carregue logos oficiais ou customizados para cada torneio (exibidos no cabeçalho das partidas e competições).</div>
      <div class="hub-media-list thin-scroll">
        ${comps.map(nm => {
          const k = `comp_logo:${mediaSlug(nm)}`;
          const url = MEDIA_CACHE.assets[k]?.value;
          return `<div class="hub-media-row">
            <div class="flex-row" style="gap:10px">
              ${url ? `<img src="${url}" style="width:32px;height:32px;object-fit:contain;border-radius:4px;background:#111;padding:2px" />` : `<span class="tag-pill blue">${abbr(nm)}</span>`}
              <div><b>${esc(nm)}</b><div class="muted" style="font-size:11px">ID: ${mediaSlug(nm)}</div></div>
            </div>
            <div class="flex-row" style="gap:6px">
              <label class="fm-btn sm primary" style="cursor:pointer">Logo<input type="file" accept="image/*" style="display:none" onchange="onMediaUpload('${k}','comp_logo',this,160,160)"></label>
              ${url ? `<button class="fm-btn sm" onclick="deleteMediaAsset('${k}').then(()=>{renderPreMandateHub();if(DATA)renderAll();})">Limpar</button>` : ""}
            </div>
          </div>`;
        }).join("")}
      </div>`;
  }

  // Jogadores & Pack de Regens
  const filteredSq = squad.filter(p => !q || p.name.toLowerCase().includes(q) || String(p.id) === q).slice(0, 35);
  return `${subTabs}
    <div class="hub-media-card" style="margin-bottom:10px">
      <div class="between" style="flex-wrap:wrap;gap:8px">
        <div>
          <b>Pack / Pool de Imagens para Regens (${MEDIA_CACHE.regenPool.length} imagem(ns))</b>
          <div class="muted" style="font-size:11.5px">Carregue várias fotos de rosto de uma vez. Cada atleta gerado proceduralmente (Cotia/regens) recebe uma foto persistente vinculada ao seu ID.</div>
        </div>
        <div class="flex-row" style="gap:6px;flex-wrap:wrap">
          <label class="fm-btn sm primary" style="cursor:pointer">Importar Regens (Múltiplas / .ZIP)<input type="file" accept="image/*,.zip" multiple style="display:none" onchange="bulkImportMedia('regens',this)"></label>
          <label class="fm-btn sm" style="cursor:pointer">Elencos Rivais (JSON)<input type="file" accept=".json,application/json" style="display:none" onchange="onImportRivalSquadsJson(this)"></label>
          ${MEDIA_CACHE.regenPool.length ? `<button class="fm-btn sm" onclick="onClearRegenPack()">Limpar Pack</button>` : ""}
        </div>
      </div>
      ${MEDIA_CACHE.regenPool.length ? `<div class="flex-row mt10" style="flex-wrap:wrap;gap:6px">${MEDIA_CACHE.regenPool.slice(0, 14).map(r => `<img src="${r.dataUrl}" title="${esc(r.name)}" style="width:34px;height:34px;object-fit:cover;border-radius:50%;border:1px solid var(--border)" />`).join("")}${MEDIA_CACHE.regenPool.length > 14 ? `<span class="muted">+${MEDIA_CACHE.regenPool.length - 14}</span>` : ""}</div>` : ""}
    </div>
    ${renderBulkToolbar("players", "Importe pack de fotos do elenco (nome ou ID, ex.: lucas_moura.png ou 10.png).")}
    ${renderBulkReportBox("players")}
    ${renderBulkReportBox("regens")}
    <div class="between" style="margin-bottom:8px;gap:8px">
      <span class="muted" style="font-size:12px">Mapeamento individual de fotos por ID de jogador do elenco atual:</span>
      <input type="text" placeholder="Buscar atleta ou ID..." value="${esc(MEDIA_SEARCH)}" oninput="MEDIA_SEARCH=this.value;renderPreMandateHub()" style="width:220px" />
    </div>
    <div class="hub-media-list thin-scroll" style="max-height:240px">
      ${filteredSq.map(p => {
        const k = `player_photo:${p.id}`;
        const url = MEDIA_CACHE.assets[k]?.value;
        return `<div class="hub-media-row">
          <div class="flex-row" style="gap:10px">
            ${renderPlayerAvatar(p, 32)}
            <div><b>${esc(p.name)}</b> <span class="tag-pill">${p.pos}</span> <span class="muted" style="font-size:11px">ID #${p.id} • OVR ${p.ovr}</span></div>
          </div>
          <div class="flex-row" style="gap:6px">
            <label class="fm-btn sm primary" style="cursor:pointer">Foto<input type="file" accept="image/*" style="display:none" onchange="onMediaUpload('${k}','player_photo',this,220,220)"></label>
            ${url ? `<button class="fm-btn sm" onclick="deleteMediaAsset('${k}').then(()=>{renderPreMandateHub();if(DATA)renderAll();})">Limpar</button>` : ""}
          </div>
        </div>`;
      }).join("")}
    </div>`;
}

function renderPreMandateHub() {
  const root = document.getElementById("pre-mandate-hub-card");
  if (!root) return;
  const gameModels = DATA?.catalog?.game_models || {
    pressao_alta: "Pressão Alta",
    posse: "Posse de Bola",
    equilibrado: "Equilibrado",
    transicao_rapida: "Transição Rápida",
    bloco_baixo: "Bloco Baixo / Reativo",
    jogo_direto: "Jogo Direto / Vertical",
  };
  const modelDesc = {
    pressao_alta: "Recuperação alta, intensidade física e linhas adiantadas.",
    posse: "Controle territorial, circulação curta e construção apoiada.",
    equilibrado: "Compactação entre linhas com adaptação ao adversário.",
    transicao_rapida: "Ataque em velocidade logo após a recuperação da bola.",
    bloco_baixo: "Solidez defensiva em bloco compacto e saídas letais.",
    jogo_direto: "Verticalidade imediata, bola longa e força na área.",
  };

  let bodyHtml = "";
  if (HUB_ACTIVE_TAB === "new") {
    const curPres = DATA?.state?.president || "Marcelo Portugal Gouvêa";
    const curVice = DATA?.state?.vice || "Eduardo Alfano Vieira";
    bodyHtml = `
      <div class="fm-grid-2" style="gap:16px">
        <div>
          <div class="hub-sec-title">1. Perfil da Chapa Presidencial (2027–2029)</div>
          <div class="flex-row" style="gap:14px;align-items:center;margin-bottom:12px;padding:10px;background:var(--bg-panel-deep);border:1px solid var(--border-subtle);border-radius:6px">
            ${renderPresidentAvatar(62, curPres)}
            <div>
              <div style="font-weight:700;font-size:13px">Foto do Presidente</div>
              <div class="muted" style="font-size:11px;margin:2px 0 6px">Exibida no perfil, mensagens e coletivas.</div>
              <label class="fm-btn sm primary" style="cursor:pointer">Upload de Foto<input type="file" accept="image/*" style="display:none" onchange="onHubPresPhotoUpload(this)"></label>
            </div>
          </div>
          <div class="field"><label for="hub-in-pres">Presidente Eleito</label><input type="text" id="hub-in-pres" value="${esc(curPres)}" /></div>
          <div class="field"><label for="hub-in-vice">Vice-Presidente Eleito</label><input type="text" id="hub-in-vice" value="${esc(curVice)}" /></div>
        </div>
        <div>
          <div class="hub-sec-title">2. Modelo de Jogo do Clube (Obrigatório • Inicializa o Scout)</div>
          <div class="hub-model-grid">
            ${Object.entries(gameModels).map(([k, lbl]) => `
              <button type="button" class="hub-model-card ${HUB_SELECTED_MODEL === k ? "selected" : ""}" onclick="selectHubGameModel('${k}')">
                <b>${esc(lbl)}</b>
                <small>${esc(modelDesc[k] || "")}</small>
              </button>
            `).join("")}
          </div>
        </div>
      </div>
      <div class="between mt12" style="padding-top:12px;border-top:1px solid var(--border-subtle)">
        <span class="muted" style="font-size:12px">Inicia em 04/01/2027 • Estatuto do Clube, pirâmide Séries A–D e motor v9.8.</span>
        <button class="fm-btn primary" onclick="onHubStartNewGame()">Empossar Chapa &amp; Iniciar Mandato →</button>
      </div>`;
  } else if (HUB_ACTIVE_TAB === "saves") {
    const saves = MEDIA_CACHE.saves || [];
    bodyHtml = `
      <div class="between" style="flex-wrap:wrap;gap:8px;margin-bottom:12px;padding:10px;background:var(--bg-panel-deep);border:1px solid var(--border-subtle);border-radius:6px">
        <div class="flex-row" style="gap:8px;flex-wrap:wrap">
          <input id="hub-save-name" type="text" placeholder="Nome do save (opcional)..." style="width:220px" />
          <button class="fm-btn sm primary" onclick="onManualSaveClick()">Salvar Jogo Atual</button>
        </div>
        <div class="flex-row" style="gap:8px">
          <button class="fm-btn sm" onclick="exportSaveJSON(null)">Exportar Atual (.json)</button>
          <label class="fm-btn sm good" style="cursor:pointer">Importar Backup (.json)<input type="file" accept=".json,application/json" style="display:none" onchange="importSaveJSONFile(this.files[0])"></label>
        </div>
      </div>
      <div class="hub-media-list thin-scroll" style="max-height:340px">
        ${saves.length ? saves.map(sv => `
          <div class="hub-media-row">
            <div>
              <div class="flex-row" style="gap:6px">
                ${sv.isAutosave ? `<span class="tag-pill blue">AUTOSAVE MENSAL</span>` : `<span class="tag-pill">SAVE MANUAL</span>`}
                <b>${esc(sv.name)}</b>
              </div>
              <div class="muted" style="font-size:11.5px;margin-top:3px">
                Data: <b>${fmtDateBR(sv.date)}</b> • Temp. ${sv.season} • Presidente: ${esc(sv.president)} • Caixa: <b>${fmtM(sv.cash)}</b> • Brasileirão: <b>${sv.brPos}º</b>
              </div>
            </div>
            <div class="flex-row" style="gap:6px">
              <button class="fm-btn sm primary" onclick="loadSaveFromIDB('${escAttr(sv.id)}')">Carregar</button>
              <button class="fm-btn sm" onclick="exportSaveJSON('${escAttr(sv.id)}')">.json</button>
              <button class="fm-btn sm" style="color:#fca5a5" onclick="deleteSaveFromIDB('${escAttr(sv.id)}')">Excluir</button>
            </div>
          </div>
        `).join("") : `<div class="muted" style="padding:18px;text-align:center">Nenhum save armazenado no IndexedDB ainda. Salve seu mandato atual ou aguarde o autosave mensal automático.</div>`}
      </div>`;
  } else if (HUB_ACTIVE_TAB === "clubs") {
    const activeTheme = getActiveThemeClub();
    const soonClubs = [
      "Palmeiras", "Flamengo", "Corinthians", "Atlético-MG", "Grêmio", "Internacional",
      "Botafogo", "Cruzeiro", "Bahia", "Fortaleza", "Athletico-PR", "Fluminense",
      "Vasco da Gama", "Santos", "Red Bull Bragantino", "Vitória", "Juventude", "Ceará",
    ];
    bodyHtml = `
      <div class="between" style="flex-wrap:wrap;gap:8px;margin-bottom:10px;padding:8px 10px;background:var(--bg-panel-deep);border:1px solid var(--border-subtle);border-radius:6px">
        <span class="muted" style="font-size:11.5px">Clique em qualquer clube para <b>aplicar suas cores no jogo</b> imediatamente. Carreira completa dos demais clubes está <b>Em breve</b>.</span>
        <button class="fm-btn sm ${activeTheme === "São Paulo" ? "primary" : ""}" onclick="selectClubTheme('São Paulo')">Tema Padrão (${esc(getClubDisplayName("São Paulo"))})</button>
      </div>
      <div class="hub-model-grid" style="grid-template-columns:repeat(auto-fill,minmax(220px,1fr));max-height:345px;overflow-y:auto">
        <button type="button" class="hub-model-card ${activeTheme === "São Paulo" ? "selected" : ""}" onclick="selectClubTheme('São Paulo');setHubTab('new')">
          <div class="flex-row" style="gap:8px;align-items:center">
            ${renderClubCrest("São Paulo", "sm", false)}
            <b>${esc(getClubDisplayName("São Paulo"))}</b>
          </div>
          <small style="color:var(--green)">Disponível agora • Estatuto &amp; 260 Conselheiros</small>
        </button>
        ${soonClubs.map(c => {
          const isSel = activeTheme === c;
          const clr = (CLUB_BRAND_CATALOG[c]?.colors?.primary) || "#555";
          return `
          <button type="button" class="hub-model-card ${isSel ? "selected" : ""}" style="text-align:left;${isSel ? `border-color:${clr}` : "opacity:0.86"}" onclick="selectClubTheme('${escAttr(c)}')">
            <div class="flex-row" style="gap:8px;align-items:center;justify-content:space-between;width:100%">
              <div class="flex-row" style="gap:8px;align-items:center">
                ${renderClubCrest(c, "sm", false)}
                <b>${esc(getClubDisplayName(c))}</b>
              </div>
              <span class="tag-pill" style="background:${clr}28;border-color:${clr}88;color:#fff">Em breve</span>
            </div>
            <small>${isSel ? "Cores aplicadas! Carreira completa em breve" : "Clique para aplicar as cores deste clube"}</small>
          </button>`;
        }).join("")}
      </div>`;
  } else {
    bodyHtml = renderMediaCenterBody();
  }

  const offMode = isOfficialDBMode();
  root.innerHTML = `
    <div class="hub-hero-hdr">
      <div class="flex-row" style="gap:12px">
        ${renderClubCrest("São Paulo", "lg", false)}
        <div>
          <div style="font-family:var(--font-disp);font-size:22px;font-weight:800;letter-spacing:0.04em;color:#fff">MANDATO FC <span style="color:var(--red)">v9.8</span></div>
          <div class="muted" style="font-size:12px">${offMode ? "DB Oficial Ativa (nomes reais)" : "Modo Padrão (nomes fictícios)"} • Escolha de Clube • Saves • Mídia &amp; DB</div>
        </div>
      </div>
      <div class="flex-row" style="gap:6px;flex-wrap:wrap;justify-content:flex-end">
        ${offMode
          ? `<button class="fm-btn sm" onclick="restoreFictionalDB()">Restaurar Nomes Fictícios</button>`
          : `<button class="fm-btn sm primary" onclick="applyOfficialDBOneClick()">⚡ Aplicar DB Oficial (1 clique)</button>`}
        <button class="fm-btn sm" id="btn-wiki-batch" onclick="fetchTopClubsWikipediaBatch()">🌐 Buscar Fotos (Wikipédia)</button>
        ${DATA?.state ? `<button class="fm-btn good" onclick="closePreMandateHub()">Voltar ao Mandato →</button>` : ""}
      </div>
    </div>
    <div class="hub-main-tabs">
      <button class="hub-tab-btn ${HUB_ACTIVE_TAB === "new" ? "active" : ""}" onclick="setHubTab('new')">1. Novo Jogo</button>
      <button class="hub-tab-btn ${HUB_ACTIVE_TAB === "clubs" ? "active" : ""}" onclick="setHubTab('clubs')">2. Clubes &amp; Cores</button>
      <button class="hub-tab-btn ${HUB_ACTIVE_TAB === "saves" ? "active" : ""}" onclick="setHubTab('saves')">3. Jogos Salvos (${(MEDIA_CACHE.saves || []).length})</button>
      <button class="hub-tab-btn ${HUB_ACTIVE_TAB === "media" ? "active" : ""}" onclick="setHubTab('media')">4. Mídia &amp; DB</button>
    </div>
    <div class="hub-body">${bodyHtml}</div>
  `;
}

function selectClubTheme(rawClubName) {
  applyClubTheme(rawClubName, true);
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast([`Cores de ${getClubDisplayName(rawClubName)} aplicadas!`]);
}

async function applyOfficialDBOneClick() {
  const allClubs = getMediaClubList();
  await setMediaAsset("db_mode", "db_mode", "official");
  for (const rawKey of allClubs) {
    const slug = mediaSlug(rawKey);
    const info = CLUB_BRAND_CATALOG[rawKey];
    const officialNm = info ? info.officialName : rawKey;
    await setMediaAsset(`club_name:${slug}`, "club_name", officialNm);
    if (info && info.officialStadium) {
      await setMediaAsset(`stadium_name:${slug}`, "stadium_name", info.officialStadium);
    }
  }
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast([`DB Oficial aplicada em 1 clique! ${allClubs.length} clubes restaurados com nomes oficiais.`]);
}

async function restoreFictionalDB() {
  const allClubs = getMediaClubList();
  await setMediaAsset("db_mode", "db_mode", "fictional");
  for (const rawKey of allClubs) {
    const slug = mediaSlug(rawKey);
    await deleteMediaAsset(`club_name:${slug}`);
    await deleteMediaAsset(`stadium_name:${slug}`);
  }
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast([`Nomes fictícios padrão restaurados (${allClubs.length} clubes)!`]);
}

async function fetchClubFromWikipedia(clubName, mode = "club", silent = false) {
  const entry = CLUB_BRAND_CATALOG[clubName];
  const query = mode === "stadium"
    ? (entry?.wikiStadium || `Estádio ${clubName}`)
    : (entry?.wikiClub || `${clubName} Futebol Clube`);
  try {
    const res = await fetch(`/api/wiki_lookup?q=${encodeURIComponent(query)}`);
    const data = await res.json();
    if (!res.ok || !data?.ok || !data?.image_url) {
      if (!silent) showToast([data?.error || `Wikipédia não encontrou imagem para "${query}".`], true);
      return false;
    }
    const slug = mediaSlug(clubName);
    if (mode === "stadium") {
      await setMediaAsset(`stadium:${slug}`, "stadium", data.image_url);
      if (data.title) await setMediaAsset(`stadium_name:${slug}`, "stadium_name", data.title);
      if (!silent) showToast([`Estádio via Wikipédia: ${data.title}`]);
    } else {
      await setMediaAsset(`club_crest:${slug}`, "club_crest", data.image_url);
      if (!silent) showToast([`Imagem via Wikipédia: ${data.title}`]);
    }
    if (!silent) {
      renderPreMandateHub();
      if (DATA) renderAll();
    }
    return true;
  } catch (err) {
    if (!silent) showToast(["Erro ao consultar a Wikipédia pelo servidor local."], true);
    return false;
  }
}

async function fetchTopClubsWikipediaBatch() {
  const btn = document.getElementById("btn-wiki-batch");
  if (btn) { btn.disabled = true; btn.textContent = "Buscando..."; }
  const keys = Object.keys(CLUB_BRAND_CATALOG).filter(k => k !== "Vasco da Gama").slice(0, 12);
  let ok = 0;
  for (let i = 0; i < keys.length; i++) {
    const nm = keys[i];
    if (btn) btn.textContent = `Wikipédia ${i + 1}/${keys.length}...`;
    const r1 = await fetchClubFromWikipedia(nm, "club", true);
    const r2 = await fetchClubFromWikipedia(nm, "stadium", true);
    if (r1) ok++;
    if (r2) ok++;
  }
  if (btn) { btn.disabled = false; btn.textContent = "🌐 Buscar Fotos (Wikipédia)"; }
  renderPreMandateHub();
  if (DATA) renderAll();
  showToast([`Wikipédia concluída: ${ok} imagens de clubes/estádios salvas!`]);
}

async function importUnofficialMediaDBFile(file) {
  if (!file) return;
  try {
    const txt = await file.text();
    const raw = JSON.parse(txt);
    const items = Array.isArray(raw) ? raw : Object.entries(raw).map(([k, v]) => ({ id: k, ...(v || {}) }));
    let count = 0;
    for (const item of items) {
      const keyName = item.id || item.name || item.club;
      if (!keyName) continue;
      const slug = mediaSlug(keyName);
      if (item.crest_url || item.crest || item.logo) {
        await setMediaAsset(`club_crest:${slug}`, "club_crest", item.crest_url || item.crest || item.logo);
        count++;
      }
      if (item.stadium_url || item.stadium_photo) {
        await setMediaAsset(`stadium:${slug}`, "stadium", item.stadium_url || item.stadium_photo);
        count++;
      }
      if (item.stadium_name) {
        await setMediaAsset(`stadium_name:${slug}`, "stadium_name", item.stadium_name);
      }
      if (item.display_name) {
        await setMediaAsset(`club_name:${slug}`, "club_name", item.display_name);
      }
    }
    renderPreMandateHub();
    if (DATA) renderAll();
    showToast([`DB Extraoficial importada: ${count} mídias vinculadas no IndexedDB.`]);
  } catch (err) {
    showToast(["Arquivo JSON de DB extraoficial inválido."], true);
  }
}

function exportCustomMediaDB() {
  const clubs = getMediaClubList();
  const out = clubs.map(nm => {
    const slug = mediaSlug(nm);
    return {
      id: slug,
      display_name: getClubDisplayName(nm),
      stadium_name: MEDIA_CACHE.assets[`stadium_name:${slug}`]?.value || "",
      crest_url: MEDIA_CACHE.assets[`club_crest:${slug}`]?.value || "",
      stadium_url: MEDIA_CACHE.assets[`stadium:${slug}`]?.value || "",
    };
  });
  const blob = new Blob([JSON.stringify(out, null, 2)], { type: "application/json" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "mandato_fc_db_custom.json";
  document.body.appendChild(a);
  a.click();
  setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 200);
  showToast([`DB personalizada exportada (${out.length} clubes)!`]);
}
