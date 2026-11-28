// Katman çubuğu ve gösterge.

import { css, ramp } from "../color.js";
import * as fmt from "../format.js";
import { lensDomain, RAMPS } from "../render/palette.js";
import { $, esc } from "./dom.js";

// Alt sırada gruplar (🗺️ Arazi görünümü + Halk, Ekonomi, Doğa, Afet…), üst sırada açık grubun katmanları.
let dock = null;

export function initLensDock(lenses, groups, onPick) {
  const byGroup = groups.map((g) => ({ ...g, lenses: lenses.filter((l) => l.group === g.id) })).filter((g) => g.lenses.length);
  dock = { byGroup, open: null, onPick, lensGroup: Object.fromEntries(lenses.map((l) => [l.id, l.group])) };
  $("#lens-dock").innerHTML = `<button class="lens-btn" data-lens="terrain" title="Arazi görünümü: yer şekli ve bitki örtüsü">
      <span aria-hidden="true">🗺️</span><span class="lens-name">Arazi</span></button>
    <span class="dock-sep" aria-hidden="true"></span>` +
    byGroup.map((g) => `<button class="lens-btn group-btn" data-group="${g.id}" aria-expanded="false" title="${esc(g.name)} katmanları">
      <span aria-hidden="true">${g.emoji || "•"}</span><span class="lens-name">${esc(g.name)}</span><span class="caret" aria-hidden="true">▴</span></button>`).join("");
  $("#lens-dock").addEventListener("click", (e) => {
    const b = e.target.closest("[data-lens], [data-group]");
    if (!b) return;
    if (b.dataset.lens) { openGroup(null); onPick(null); return; }
    openGroup(dock.open === b.dataset.group ? null : b.dataset.group);
  });
  const sub = $("#lens-sub");
  sub.addEventListener("click", (e) => {
    const b = e.target.closest("[data-lens]");
    if (b) onPick(b.dataset.lens);
  });
  // Satır sığmadığında fare tekerleği yatay kaydırır; sona gelince solma kalkar.
  sub.addEventListener("wheel", (e) => {
    if (sub.scrollWidth <= sub.clientWidth || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    sub.scrollLeft += e.deltaY;
    e.preventDefault();
  }, { passive: false });
  sub.addEventListener("scroll", () => clipEdges(sub));
  // il paneli açılınca satır daralır: aktif katman görünür kalsın, solmalar güncellensin
  if (typeof ResizeObserver === "function") new ResizeObserver(() => { showActive(sub); clipEdges(sub); }).observe(sub);
  return ["terrain", ...byGroup.flatMap((g) => g.lenses.map((l) => l.id))];
}

function openGroup(id) {
  dock.open = id;
  const sub = $("#lens-sub");
  const g = dock.byGroup.find((x) => x.id === id);
  for (const b of document.querySelectorAll("#lens-dock [data-group]")) b.setAttribute("aria-expanded", String(b.dataset.group === id));
  document.body.classList.toggle("has-sub", !!g);
  if (!g) { sub.hidden = true; return; }
  sub.innerHTML = g.lenses.map((l) => `<button class="lens-btn" data-lens="${l.id}" title="${esc(l.description || "")}">
    <span aria-hidden="true">${l.emoji}</span><span class="lens-name">${esc(l.name)}</span></button>`).join("");
  sub.hidden = false;
  sub.scrollLeft = 0;
  markActive();
  showActive(sub);
  clipEdges(sub);
}

// Aktif katman düğmesi satırın görünmeyen kısmındaysa satırı ona kaydırır (sayfayı kaydırmadan).
function showActive(el) {
  const b = el.querySelector('[aria-pressed="true"]');
  if (!b) return;
  const left = b.offsetLeft - el.offsetLeft, right = left + b.offsetWidth;
  if (left < el.scrollLeft) el.scrollLeft = left - 8;
  else if (right > el.scrollLeft + el.clientWidth) el.scrollLeft = right - el.clientWidth + 8;
}

// Satır sığmıyorsa görünmeyen taraf(lar)da solma: devamı olduğunu gösterir.
function clipEdges(el) {
  el.classList.toggle("clip-l", el.scrollLeft > 1);
  el.classList.toggle("clip-r", el.scrollLeft + el.clientWidth < el.scrollWidth - 1);
}

let activeId = null;
function markActive() {
  for (const b of document.querySelectorAll("#lens-dock [data-lens], #lens-sub [data-lens]")) {
    b.setAttribute("aria-pressed", String(b.dataset.lens === (activeId || "terrain")));
  }
  const group = activeId ? dock.lensGroup[activeId] : null;
  for (const b of document.querySelectorAll("#lens-dock [data-group]")) b.classList.toggle("has-active", b.dataset.group === group);
}

export function setActiveLens(id) {
  activeId = id;
  if (id && dock && dock.open !== dock.lensGroup[id]) openGroup(dock.lensGroup[id]);
  markActive();
}

export function renderLegend(lens, ctx) {
  const el = $("#legend");
  if (!lens) {
    const shown = ["forest", "grass", "crop", "shrub", "bare", "built", "snow"];
    const cover = (ctx.world.tables.cover || []).filter((c) => shown.includes(c.key));
    const name = (c) => (c.key === "grass" ? "Otlak / bozkır" : c.name);
    el.innerHTML = `<div class="lg-title">Arazi örtüsü</div>
      <ul class="lg-cats">${cover.map((c) => `<li><i style="background:${c.color}"></i>${esc(name(c))}</li>`).join("")}
      <li><i style="background:#5aa7c9"></i>Göl</li><li><i class="foreign"></i>Yurt dışı</li></ul>
      <p class="lg-desc">Renkler altıgendeki örtü oranlarının karışımı (ESA WorldCover). Simgeler: ▲ dağ · ⌒ tepelik · 🌲 orman (≥ %50).</p>`;
    el.hidden = false;
    return;
  }
  if (lens.kind === "category") {
    el.innerHTML = `<div class="lg-title">${esc(lens.name)}</div>
      <ul class="lg-cats">${ctx.nation.regions.map((r) => `<li><i style="background:${r.color}"></i>${esc(r.name)} <span class="muted">${r.provinces}</span></li>`).join("")}</ul>`;
    el.hidden = false;
    return;
  }
  const { lo, hi } = ctx.domainFor?.(lens) || lensDomain(lens, ctx.world, ctx.provinces);
  const stops = RAMPS[lens.ramp] || RAMPS.people;
  const grad = Array.from({ length: 11 }, (_, k) => css(ramp(stops, k / 10))).join(",");
  const year = ctx.yearFor?.(lens);
  el.innerHTML = `<div class="lg-title">${esc(lens.name + (ctx.titleSuffix?.(lens) || ""))} <span class="muted">${esc(lens.format === "pct" ? "" : lens.unit || "")}</span>${year ? `<span class="lg-year">${year}</span>` : ""}</div>
    <div class="lg-ramp" style="background:linear-gradient(90deg,${grad})"></div>
    <div class="lg-ticks"><span>${esc(fmt.lensValue({ ...lens, unit: "" }, lo))}</span>
      <span class="muted">${lens.kind === "diverging" ? "0" : lens.scale === "log" ? "logaritmik ölçek" : lens.scale === "sqrt" ? "karekök ölçek" : ""}${lens.time_domain === "year" ? " · yıl içi ölçek" : ""}</span>
      <span>${esc(fmt.lensValue({ ...lens, unit: "" }, hi))}</span></div>
    <p class="lg-desc">${esc(lens.description)}${lens.overlay === "quakes" ? " Daireler: M≥5,5 depremler (uzakta M≥6); çizgiler: diri faylar." : lens.overlay === "faults" ? " Çizgiler: diri fay izleri." : ""}</p>`;
  el.hidden = false;
}
