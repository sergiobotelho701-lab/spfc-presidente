/* Presidente Tricolor v9.3 — Componentes didáticos de Perfil e Comportamento (zero jargão técnico). */
(function (global) {
  "use strict";

  function _esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function _toneClass(tone) {
    if (tone === "good") return "psy-tone-good";
    if (tone === "warn") return "psy-tone-warn";
    return "psy-tone-info";
  }

  function _confClass(conf) {
    const c = String(conf || "");
    if (c.includes("Consolidado")) return "psy-conf-high";
    if (c.includes("Parcial")) return "psy-conf-mid";
    return "psy-conf-low";
  }

  function renderPersonalityBadge(profile, extraClass) {
    if (!profile || !profile.archetype) return "";
    const cls = _toneClass(profile.tone);
    const title = `${profile.archetype} — ${profile.summary || ""} (${profile.confidence || "Perfil Consolidado"})`;
    return `<span class="psy-badge ${cls} ${extraClass || ""}" title="${_esc(title)}">${_esc(profile.archetype)}</span>`;
  }

  function _renderAxis(ax) {
    const val = Math.max(0, Math.min(100, Number(ax.value || 50)));
    if (ax.growing) {
      return `
        <div class="psy-axis">
          <div class="psy-axis-head">
            <span class="psy-axis-label">${_esc(ax.label)}</span>
            <span class="psy-axis-zone psy-zone-grow">${_esc(ax.zone_label || "")}</span>
          </div>
          <div class="psy-bar-grow">
            <div class="psy-bar-grow-fill" style="width:${val}%"></div>
          </div>
          <div class="psy-axis-ends">
            <span>${_esc(ax.left_label || "Básica")}</span>
            <span>${_esc(ax.mid_label || "Forte")}</span>
            <span>${_esc(ax.right_label || "Referência")}</span>
          </div>
          ${ax.note ? `<div class="psy-axis-note">${_esc(ax.note)}</div>` : ""}
        </div>`;
    }
    const hasOpt = ax.opt_min != null && ax.opt_max != null;
    const optHtml = hasOpt
      ? `<div class="psy-opt-band" style="left:${ax.opt_min}%;width:${ax.opt_max - ax.opt_min}%" title="Faixa de equilíbrio ideal (${ax.opt_min}–${ax.opt_max})"></div>`
      : `<div class="psy-mid-tick"></div>`;
    const isOpt = hasOpt && val >= ax.opt_min && val <= ax.opt_max;
    const isExtreme = val <= 35 || val >= 85;
    const dotCls = isOpt ? "psy-dot-good" : (isExtreme ? "psy-dot-warn" : "psy-dot-mid");
    return `
      <div class="psy-axis">
        <div class="psy-axis-head">
          <span class="psy-axis-label">${_esc(ax.label)}</span>
          <span class="psy-axis-zone ${isExtreme ? "psy-zone-warn" : (isOpt ? "psy-zone-good" : "")}">${_esc(ax.zone_label || "")}</span>
        </div>
        <div class="psy-bar-bipolar">
          ${optHtml}
          <div class="psy-dot ${dotCls}" style="left:${val}%"></div>
        </div>
        <div class="psy-axis-ends">
          <span>${_esc(ax.left_label || "")}</span>
          <span>${_esc(ax.mid_label || "")}</span>
          <span>${_esc(ax.right_label || "")}</span>
        </div>
      </div>`;
  }

  function renderPersonalityCard(profile, uid, opts) {
    if (!profile || !profile.archetype) return "";
    const options = opts || {};
    const panelId = `psy-det-${String(uid || "x").replace(/[^a-zA-Z0-9_-]/g, "_")}`;
    const openDefault = !!options.expanded;
    const sigs = (profile.signals || []).map((s) => `
      <li class="psy-sig psy-sig-${s.kind === "warn" ? "warn" : "good"}">
        <span class="psy-sig-ico">${s.kind === "warn" ? "⚠" : "✓"}</span>
        <span>${_esc(s.text)}</span>
      </li>`).join("");
    const axesHtml = (profile.axes || []).map(_renderAxis).join("");

    return `
      <div class="psy-card ${options.compact ? "psy-card-compact" : ""}">
        <div class="psy-card-head">
          <div class="psy-card-title-row">
            <span class="psy-card-kicker">Perfil e Comportamento</span>
            <span class="psy-conf ${_confClass(profile.confidence)}">${_esc(profile.confidence || "Perfil Consolidado")}</span>
          </div>
          <div class="psy-arch-row">
            ${renderPersonalityBadge(profile, "psy-badge-lg")}
            <span class="psy-summary">${_esc(profile.summary || "")}</span>
          </div>
        </div>
        <ul class="psy-signals">${sigs}</ul>
        <button type="button" class="psy-toggle-btn" onclick="togglePersonalityDetail('${panelId}', this)">
          ${openDefault ? "Ocultar Detalhamento Comportamental ▴" : "Ver Detalhamento Comportamental ▾"}
        </button>
        <div id="${panelId}" class="psy-detail-panel ${openDefault ? "open" : ""}">
          <div class="psy-bipolar-hint">Nos 5 espectros abaixo, ambos os extremos têm prós e contrapesos — equilíbrio costuma render melhor.</div>
          <div class="psy-axes-grid">${axesHtml}</div>
        </div>
      </div>`;
  }

  function togglePersonalityDetail(panelId, btn) {
    const el = document.getElementById(panelId);
    if (!el) return;
    const open = el.classList.toggle("open");
    if (btn) {
      btn.textContent = open
        ? "Ocultar Detalhamento Comportamental ▴"
        : "Ver Detalhamento Comportamental ▾";
    }
  }

  function getPersonalityProfile(group, key) {
    const root = (typeof DATA !== "undefined" && DATA) ? DATA : global.DATA;
    const map = root && root.computed && root.computed.personality_profiles;
    if (!map) return null;
    if (group === "coach") return map.coach || null;
    const bucket = map[group];
    if (!bucket) return null;
    return bucket[String(key)] || null;
  }

  global.renderPersonalityBadge = renderPersonalityBadge;
  global.renderPersonalityCard = renderPersonalityCard;
  global.togglePersonalityDetail = togglePersonalityDetail;
  global.getPersonalityProfile = getPersonalityProfile;
})(window);
