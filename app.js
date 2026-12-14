(() => {
  const DATA = window.DIOSYNTH_DATA || { totalSlots: 128, usedSlots: 0, freeSlots: 128, nextFreeSlot: "#001", banks: [], patches: [] };
  const REPO_URL = "https://github.com/petervroon-tech/diosynth";

  const GROUPS = [
    { id: "alles", label: `🎹 Alle Patches (${DATA.patches.length})` },
    { id: "synth80", label: "🕹️ 80s Roland & Akai (16)" },
    { id: "akkoord", label: "🎼 Piano & DAW Akkoorden (16)" },
    { id: "doedelzak", label: "🏴󠁧󠁢󠁳󠁣󠁴󠁿 Doedelzak (6)" },
    { id: "fluit", label: "🪈 Wereldfluiten (12)" },
    { id: "water", label: "🌊 Water & Natuur (10)" },
    { id: "warm", label: "🔥 Dik & Warm (20)" },
    { id: "floyd", label: "🎸 Floyd & Brecker (19)" },
  ];

  const isChordGrp = (g) => g === "akkoord" || g === "synth80";

  let activeGroup = "alles";
  let query = "";
  let sortMode = "nieuw";
  let versionInfo = null;

  const $ = (id) => document.getElementById(id);

  function esc(s) {
    return String(s ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderTabs() {
    const nav = $("tabs");
    nav.innerHTML = GROUPS.map(
      (g) => `<button type="button" class="tab${g.id === activeGroup ? " active" : ""}" data-id="${g.id}">${esc(g.label)}</button>`
    ).join("");
    nav.querySelectorAll(".tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeGroup = btn.dataset.id;
        document.body.dataset.group = activeGroup;
        renderTabs();
        renderList();
      });
    });
  }

  function renderBanks() {
    $("banksRail").innerHTML = DATA.banks
      .map(
        (b) => `
      <article class="bank-card">
        <div class="patch-top">
          <span class="slot-pill">${b.activeCount} patches</span>
          <span class="origin-pill">${b.sizeKb} KB</span>
        </div>
        <h3>${esc(b.title)}</h3>
        <p>${esc(b.desc)}</p>
        <div class="bank-meta">
          <a class="bank-dl" href="${esc(b.url)}" download="${esc(b.file)}">⬇️ Download .diobank</a>
        </div>
      </article>`
      )
      .join("");
  }

  function getFiltered() {
    let arr = DATA.patches.slice();
    if (activeGroup !== "alles") {
      arr = arr.filter((p) => p.group === activeGroup);
    }
    if (query) {
      const q = query.toLowerCase();
      arr = arr.filter(
        (p) =>
          p.name.toLowerCase().includes(q) ||
          p.num.toLowerCase().includes(q) ||
          p.origin.toLowerCase().includes(q) ||
          p.desc.toLowerCase().includes(q) ||
          p.p1Sample.toLowerCase().includes(q) ||
          p.p2Sample.toLowerCase().includes(q)
      );
    }
    if (sortMode === "nieuw") {
      arr.sort((a, b) => b.slot - a.slot);
    } else if (sortMode === "slot") {
      arr.sort((a, b) => a.slot - b.slot);
    } else if (sortMode === "az") {
      arr.sort((a, b) => a.name.localeCompare(b.name));
    }
    return arr;
  }

  function renderList() {
    const items = getFiltered();
    $("count").textContent = `${items.length} patches getoond · Tik op een patch voor alle synth-, sample- en filterlagen`;
    if (!items.length) {
      $("list").innerHTML = `<div class="empty">Geen patches gevonden voor "${esc(query)}".</div>`;
      return;
    }
    $("list").innerHTML = items
      .map(
        (p) => `
      <article class="patch-card" data-slot="${p.slot}" data-grp="${esc(p.group)}">
        <div class="patch-top">
          <span class="slot-pill">Bank F ${esc(p.num)}</span>
          <span class="origin-pill">${esc(p.origin)}</span>
        </div>
        <div class="oled-name">${esc(p.name)}</div>
        <p class="patch-desc">${esc(p.desc)}</p>
        <div class="patch-layers">
          <div class="layer-row"><span class="layer-lbl">${isChordGrp(p.group) ? (p.isSplit ? "Mineur (-1 Oct):" : "Part 1 (Bas/Grond):") : "Drone ≤ B3:"}</span><span class="layer-val">${esc(isChordGrp(p.group) ? p.p1Osc : p.p2Sample)}</span></div>
          <div class="layer-row"><span class="layer-lbl">${isChordGrp(p.group) ? (p.isSplit ? "Majeur (Normaal):" : "Part 2 (Akkoord):") : "Solo ≥ C4:"}</span><span class="layer-val">${esc(isChordGrp(p.group) ? p.p2Osc : p.p1Sample)}</span></div>
        </div>
      </article>`
      )
      .join("");

    $("list").querySelectorAll(".patch-card").forEach((card) => {
      card.addEventListener("click", () => {
        const slot = Number(card.dataset.slot);
        const patch = DATA.patches.find((x) => x.slot === slot);
        if (patch) openDetail(patch);
      });
    });
  }

  function openDetail(p) {
    $("detailCard").innerHTML = `
      <div class="modal-head">
        <div>
          <div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:6px">
            <span class="pill-tag gold">Bank F ${esc(p.num)} (Slot ${p.slot})</span>
            <span class="pill-tag cyan">${esc(p.category)}</span>
            <span class="pill-tag green">${esc(p.origin)}</span>
          </div>
          <h2 style="font-family:var(--mono)">${esc(p.name)}</h2>
        </div>
        <button class="btn-close" id="closeDetailBtn" type="button">✕</button>
      </div>
      <p class="modal-intro">${esc(p.desc)}</p>
      <div class="fact-box">
        <h4>Speelbereik &amp; Ruimte</h4>
        <div><strong>Split:</strong> ${esc(p.splitText)} · <strong>Glide:</strong> ${esc(p.glide)} · <strong>MFX1:</strong> ${esc(p.mfx1)} · <strong>Reverb:</strong> ${esc(p.reverbSec)}</div>
      </div>
      <div class="info-tiles">
        <div class="info-tile gold">
          <div class="info-tile-lbl">${isChordGrp(p.group) ? (p.isSplit ? "Part 1 · Mineur Akkoord (-1 Octaaf / ≤ A3)" : "Part 1 · Linkerhand (Bas &amp; Grondtoon)") : "Part 2 · Drone (B3 en lager)"}</div>
          <div class="info-tile-val">
            <strong>Sample:</strong> ${esc(isChordGrp(p.group) ? p.p1Sample : p.p2Sample)}<br/>
            <strong>Oscs:</strong> ${esc(isChordGrp(p.group) ? p.p1Osc : p.p2Osc)}<br/>
            <strong>Filter:</strong> ${esc(isChordGrp(p.group) ? p.p1Filter : p.p2Filter)}
          </div>
        </div>
        <div class="info-tile teal">
          <div class="info-tile-lbl">${isChordGrp(p.group) ? (p.isSplit ? "Part 2 · Majeur Akkoord (Standaard / ≥ Bb3)" : "Part 2 · Rechterhand (Akkoordligging)") : "Part 1 · Solo (C4 en hoger)"}</div>
          <div class="info-tile-val">
            <strong>Sample:</strong> ${esc(isChordGrp(p.group) ? p.p2Sample : p.p1Sample)}<br/>
            <strong>Oscs:</strong> ${esc(isChordGrp(p.group) ? p.p2Osc : p.p1Osc)}<br/>
            <strong>Filter:</strong> ${esc(isChordGrp(p.group) ? p.p2Filter : p.p1Filter)}
          </div>
        </div>
      </div>
      <div class="detail-actions">
        <button class="detail-cta" id="btnTweakPatch" type="button">✏️ Aanpassing aan ${esc(p.num)} vragen</button>
        <a class="detail-cta secondary" href="./banks/Bank%20F%20-%20Floyd.diobank" download="Bank F - Floyd.diobank">⬇️ Download Bank F</a>
      </div>
    `;
    $("detailModal").classList.add("open");
    $("closeDetailBtn").addEventListener("click", () => $("detailModal").classList.remove("open"));
    $("btnTweakPatch").addEventListener("click", () => {
      $("detailModal").classList.remove("open");
      openRequestModal(
        "Aanpassing bestaande patch in Bank F",
        1,
        `Pas ASM Diosynth patch ${p.num} ("${p.name}", slot ${p.slot} in Bank F) aan: `
      );
    });
  }

  function buildPromptText() {
    const type = $("reqType").value;
    const cnt = $("reqCount").value || "6";
    const desc = ($("reqDesc").value || "").trim() || "[beschrijf hier je gewenste geluid of instrument]";
    return (
      `Voor mijn ASM Diosynth (GitHub: petervroon-tech/diosynth · Bank F - Floyd.diobank):\n` +
      `- Type: ${type}\n` +
      `- Aantal: ${cnt} patches (vanaf eerstvolgende vrije slot ${DATA.nextFreeSlot})\n` +
      `- Wens: ${desc}\n` +
      `Zet lokaal alleen de .diobank bestanden in ~/Documents/ASM/Diosynth/Patch/User/ en publiceer verder alles via GitHub.`
    );
  }

  function syncRequestPreview() {
    const txt = buildPromptText();
    $("reqPreview").textContent = txt;
    const descShort = ($("reqDesc").value || "").trim().slice(0, 55) || "Nieuwe Diosynth patches";
    const title = encodeURIComponent(`[Diosynth] ${descShort}`);
    const body = encodeURIComponent(txt);
    $("btnGithubIssue").href = `${REPO_URL}/issues/new?title=${title}&body=${body}`;
  }

  function openRequestModal(presetType, presetCount, presetDesc) {
    if (presetType) $("reqType").value = presetType;
    if (presetCount) $("reqCount").value = String(presetCount);
    if (typeof presetDesc === "string") $("reqDesc").value = presetDesc;
    syncRequestPreview();
    $("requestModal").classList.add("open");
    setTimeout(() => $("reqDesc").focus(), 60);
  }

  function openInfoModal() {
    const v = versionInfo || {
      version: "1.0.0",
      build: 1,
      git_hash: "online",
      timestamp: new Date().toISOString(),
      features: ["ASM Diosynth Patch Studio & Communicatie-Hub"],
    };
    const dt = new Date(v.timestamp).toLocaleString("nl-NL", {
      dateStyle: "medium",
      timeStyle: "short",
    });
    $("infoCard").innerHTML = `
      <div class="modal-head">
        <div>
          <span class="pill-tag green">✓ Altijd Actueel</span>
          <h2 style="margin-top:6px">ASM Diosynth Patch Studio</h2>
        </div>
        <button class="btn-close" id="closeInfoBtn" type="button">✕</button>
      </div>
      <div style="font-size:.8rem;color:var(--cyan);font-family:var(--mono)">
        Versie v${esc(v.version)} · Build #${esc(v.build)} (${esc(v.git_hash)}) · Bijgewerkt: ${esc(dt)}
      </div>
      <div class="fact-box">
        <h4>Werkwijze: Lokaal alleen Diosynth, verder 100% GitHub</h4>
        <ul>
          <li><strong>Online via GitHub:</strong> Gebruik de knop <em>💬 Nieuw Geluid</em> op deze site of open een verzoek in <a href="${REPO_URL}/issues" target="_blank" rel="noopener" style="color:var(--cyan)">GitHub Issues (petervroon-tech/diosynth)</a>.</li>
          <li><strong>Lokaal alleen voor de Diosynth:</strong> Op je Mac staan uitsluitend de <code>.diobank</code> patchbestanden in <code>~/Documents/ASM/Diosynth/Patch/User/</code> voor ASM Diosynth Manager.</li>
        </ul>
      </div>
      <div class="fact-box">
        <h4>Recente Versiewijzigingen</h4>
        <ul>
          ${(v.features || []).map((f) => `<li>${esc(f)}</li>`).join("")}
        </ul>
      </div>
      <div class="detail-actions">
        <a class="detail-cta secondary" href="${REPO_URL}" target="_blank" rel="noopener">🐙 Bekijk GitHub Repository ↗</a>
      </div>
    `;
    $("infoModal").classList.add("open");
    $("closeInfoBtn").addEventListener("click", () => $("infoModal").classList.remove("open"));
  }

  async function loadVersion() {
    try {
      const res = await fetch(`./version.json?nocache=${Date.now()}`);
      if (res.ok) {
        versionInfo = await res.json();
        $("versionBadge").textContent = `v${versionInfo.version} #${versionInfo.build}`;
      }
    } catch (_) {}
  }

  function init() {
    $("usedCount").textContent = String(DATA.usedSlots);
    $("freeSlotHint").textContent = `${DATA.freeSlots} vrije slots vanaf ${DATA.nextFreeSlot}`;
    $("heroStats").textContent = `${DATA.usedSlots} patches · ${DATA.banks.length} .diobank pakketten`;

    renderTabs();
    renderBanks();
    renderList();
    loadVersion();

    $("q").addEventListener("input", (e) => {
      query = e.target.value.trim();
      renderList();
    });
    $("sortSel").addEventListener("change", (e) => {
      sortMode = e.target.value;
      renderList();
    });

    $("btnRequest").addEventListener("click", () => openRequestModal());
    $("btnHeroRequest").addEventListener("click", () => openRequestModal());
    $("closeRequest").addEventListener("click", () => $("requestModal").classList.remove("open"));
    $("reqType").addEventListener("change", syncRequestPreview);
    $("reqCount").addEventListener("input", syncRequestPreview);
    $("reqDesc").addEventListener("input", syncRequestPreview);

    $("btnCopyPrompt").addEventListener("click", async () => {
      syncRequestPreview();
      try {
        await navigator.clipboard.writeText(buildPromptText());
        const btn = $("btnCopyPrompt");
        const old = btn.textContent;
        btn.textContent = "✓ Gekopieerd! Plak in Antigravity";
        setTimeout(() => { btn.textContent = old; }, 2200);
      } catch (_) {}
    });

    $("btnHelp").addEventListener("click", openInfoModal);
    $("btnRefresh").addEventListener("click", () => {
      window.location.href = `${window.location.pathname}?nocache=${Date.now()}`;
    });

    ["detailModal", "requestModal", "infoModal"].forEach((id) => {
      $(id).addEventListener("click", (e) => {
        if (e.target === $(id)) $(id).classList.remove("open");
      });
    });
  }

  init();
})();
