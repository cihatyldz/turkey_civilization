// turkciv: giriş noktası. Veriyi yükler, haritayı kurar, girdileri ve arayüzü bağlar.

import { Camera } from "./camera.js";
import { HexGrid } from "./hex.js";
import { moneyCtx } from "./metrics.js";
import { Money } from "./money.js";
import { Timeline } from "./timeline.js";
import { makeProjection } from "./projection.js";
import { Banners } from "./render/banners.js";
import { buildEdges } from "./render/edges.js";
import { drawSeismic, MapRenderer } from "./render/map.js";
import { Markers } from "./render/markers.js";
import { buildDistrictEdges, drawDistrictEdges, drawDistrictLabels, drawRegistryArrows } from "./render/districts.js";
import { badgesFor, growthRanks } from "./ui/badges.js";
import { closeReport, initReports, refreshReport, reportOpen } from "./ui/report.js";
import { initSymbols, setSymbolsChecked } from "./ui/symbols.js";
import { hillshade, lensColors, provinceBandColors, terrainColors } from "./render/palette.js";
import { openGuide, openHelp, closeModals } from "./ui/guide.js";
import { downloadCard } from "./ui/card.js";
import { $ } from "./ui/dom.js";
import { openDuelPanel } from "./ui/compare.js";
import { initLensDock, renderLegend, setActiveLens } from "./ui/layers.js";
import { closeProvincePanel, openProvincePanel } from "./ui/panel.js";
import { initSearch } from "./ui/search.js";
import { initTimebar, renderTimebar } from "./ui/timebar.js";
import { hideTooltip, showCellTooltip, showMarkerTooltip } from "./ui/tooltip.js";
import { renderTopbar } from "./ui/topbar.js";

async function loadJSON(name, optional = false) {
  const r = await fetch(`data/${name}.json`);
  if (!r.ok) {
    if (optional) return null;
    throw new Error(`data/${name}.json: HTTP ${r.status}`);
  }
  return r.json();
}

const isMobile = () => matchMedia("(max-width: 720px)").matches;
const PULSE_MS = 1800;

async function main() {
  const [world, provinces, nation, lenses, sources, timeseries, quakes] = await Promise.all([
    ...["world", "provinces", "nation", "lenses", "sources"].map((n) => loadJSON(n)),
    loadJSON("timeseries", true), loadJSON("quakes", true)]);
  const markers = new Markers(await loadJSON("markers", true));
  const drive = await loadJSON("drive", true);
  const [districtsData, registry, birthplace] = await Promise.all([loadJSON("districts", true), loadJSON("registry", true), loadJSON("birthplace", true)]);
  const matrices = { registry, birthplace }; // il × il matrisleri: memleket ve doğum yeri (oklar ve panel listeleri)
  const districts = districtsData?.districts || null;
  const growth = growthRanks(timeseries);

  const grid = new HexGrid(world.grid);
  const proj = makeProjection(world.projection);
  const regionName = Object.fromEntries(nation.regions.map((r) => [r.id, r.name]));
  provinces.forEach((p) => (p.regionName = regionName[p.region]));

  const edges = buildEdges(grid, world, provinces.length);
  const shadeArr = hillshade(grid, world);
  const renderer = new MapRenderer({ grid, world, provinces, edges, proj });
  const banners = new Banners(provinces, nation);
  const bandColors = provinceBandColors(provinces, nation);
  const money = new Money(timeseries?.rates);
  const timeline = timeseries ? new Timeline(timeseries, provinces, money) : null;
  // Zaman serisi yoksa zaman lenslerini (nüfus değişimi) gösterme
  lenses.lenses = lenses.lenses.filter((l) => (l.time !== "pop_change" || timeline) && (l.dynamic !== "drive" || drive)
    && (!l.overlay || (l.overlay in matrices ? matrices[l.overlay] : quakes)));
  const districtEdges = buildDistrictEdges(grid, world);
  const lensById = Object.fromEntries(lenses.lenses.map((l) => [l.id, l]));
  const timeLens = (id) => (id && timeline?.supports(lensById[id]) ? lensById[id] : null);
  const colorCache = new Map();
  const colorsFor = (id) => {
    const tl = timeLens(id);
    const year = tl ? timeline.clampYear(tl, state.year) : null;
    const key = tl ? `${id}:${year}` : id === "drive" ? `drive:${driveOrigin()}` : id;
    if (!colorCache.has(key)) {
      let colors;
      if (!id) colors = terrainColors(grid, world, shadeArr);
      else if (lensById[id].dynamic === "drive") colors = lensColors(lensById[id], grid, world, provinces, nation, shadeArr, driveOverride());
      else if (tl) colors = lensColors(tl, grid, world, provinces, nation, shadeArr, { values: timeline.values(tl, year), dom: timeline.domain(tl, year) });
      else colors = lensColors(lensById[id], grid, world, provinces, nation, shadeArr);
      colorCache.set(key, colors);
    }
    return colorCache.get(key);
  };

  // İl ve ülke sınır kutuları (dünya km)
  const boxes = provinces.map(() => ({ x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity }));
  const tr = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity };
  for (let i = 0; i < grid.size; i++) {
    const o = world.owner[i];
    if (o < 0) continue;
    for (const b of [boxes[o], tr]) {
      b.x0 = Math.min(b.x0, grid.cx[i]); b.y0 = Math.min(b.y0, grid.cy[i]);
      b.x1 = Math.max(b.x1, grid.cx[i]); b.y1 = Math.max(b.y1, grid.cy[i]);
    }
  }

  const state = { symbols: [], lens: null, year: null, playing: false, selected: -1, compare: -1, picking: false, hover: -1, pulseUntil: 0 };
  const ui = {
    world, provinces, nation, lenses, sources, rates: timeseries?.rates,
    domainFor: (lens) => (lens.dynamic === "drive" ? driveOverride().dom
      : timeline?.supports(lens) ? timeline.domain(lens, timeline.clampYear(lens, state.year)) : null),
    titleSuffix: (lens) => (lens.dynamic === "drive" ? ` · ${provinces[driveOrigin()].name}'dan` : ""),
    yearFor: (lens) => (timeline?.supports(lens) ? timeline.clampYear(lens, state.year) : null),
  };
  const canvas = $("#map");
  const ctx = canvas.getContext("2d");
  const cam = new Camera();
  let dpr = 1;

  const padding = () => ({
    top: isMobile() ? 96 : 64,
    bottom: isMobile() ? (state.selected >= 0 ? innerHeight * 0.6 : 150) : 76, // telefonda panel alttan açılır
    left: 24,
    right: state.selected >= 0 && !isMobile() ? 420 : 24,
  });

  function resize() {
    dpr = Math.min(2, devicePixelRatio || 1);
    canvas.width = Math.round(innerWidth * dpr);
    canvas.height = Math.round(innerHeight * dpr);
    canvas.style.width = `${innerWidth}px`;
    canvas.style.height = `${innerHeight}px`;
    cam.resize(innerWidth, innerHeight);
    const fit = homeView();
    cam.minScale = fit.scale * (isMobile() && innerHeight > innerWidth ? 0.4 : 0.6);
    cam.maxScale = 70 / grid.radius;
    cam.bounds = { x0: 0, y0: 0, x1: grid.width, y1: grid.height };
    cam.set(cam.ready ? cam : fit); // ilk açılışta tüm Türkiye
    cam.ready = true;
    requestDraw();
  }

  let raf = 0;
  function requestDraw() {
    if (!raf) raf = requestAnimationFrame(frame);
  }
  function frame(now) {
    raf = 0;
    const animating = cam.step(now);
    const pulsing = now < state.pulseUntil;
    renderer.draw(ctx, cam, dpr, {
      colors: colorsFor(state.lens), terrainView: !state.lens, selected: state.selected, compare: state.compare,
      hover: state.hover, bandColors, dimBands: !!state.lens, time: pulsing ? now : Math.PI * 150,
    });
    const overlay = state.lens ? lensById[state.lens].overlay : null;
    const rpx = grid.radius * cam.scale;
    drawDistrictEdges(ctx, cam, dpr, districtEdges, rpx);
    if (state.symbols.length) markers.drawLines(ctx, cam, dpr, state.symbols);
    if (overlay && !(overlay in matrices) && quakes) drawSeismic(ctx, cam, dpr, quakes, { faults: true, events: overlay === "quakes", strong: overlay === "faults" });
    if (state.symbols.length) markers.drawPoints(ctx, cam, dpr, state.symbols, grid.radius * cam.scale);
    banners.draw(ctx, cam, dpr, grid.radius * cam.scale, state.selected, state.compare);
    drawDistrictLabels(ctx, cam, dpr, districts, rpx, banners.boxes);
    if (matrices[overlay]) drawRegistryArrows(ctx, cam, dpr, provinces, matrices[overlay].matrix, state.selected);
    if (animating || pulsing) requestDraw();
  }

  // --- durum değişiklikleri ---
  function writeHash() {
    const params = new URLSearchParams();
    if (state.selected >= 0) params.set("il", provinces[state.selected].plate);
    if (state.compare >= 0) params.set("vs", provinces[state.compare].plate);
    if (state.lens) params.set("katman", state.lens);
    if (state.year != null && timeLens(state.lens)) params.set("yil", state.year);
    if (money.currency !== "try") params.set("para", money.currency);
    if (state.symbols.length) params.set("simge", state.symbols.join(","));
    const h = params.toString();
    history.replaceState(null, "", h ? `#${h}` : location.pathname + location.search);
  }

  function unionBox(indices, margin) {
    const b = { x0: Infinity, y0: Infinity, x1: -Infinity, y1: -Infinity };
    for (const i of indices) {
      b.x0 = Math.min(b.x0, boxes[i].x0 - margin); b.y0 = Math.min(b.y0, boxes[i].y0 - margin);
      b.x1 = Math.max(b.x1, boxes[i].x1 + margin); b.y1 = Math.max(b.y1, boxes[i].y1 + margin);
    }
    return b;
  }

  function flyTo(indices) {
    const b = unionBox(indices, grid.radius * 3);
    const target = cam.fitView(b.x0, b.y0, b.x1, b.y1, padding());
    target.scale = Math.min(target.scale, 16 / grid.radius); // küçük illerde aşırı yakınlaşma olmasın
    cam.animateTo(target, 700);
  }

  function select(i, { fly = true } = {}) {
    if (state.picking && state.selected >= 0 && i !== state.selected) return compare(i);
    stopPicking();
    state.selected = i;
    state.compare = -1;
    state.pulseUntil = performance.now() + PULSE_MS;
    document.body.classList.add("panel-open");
    openProvincePanel(provinces[i], {
      nation, world,
      onClose: deselect,
      onGuide: () => openGuide(ui, "sources"),
      onCompare: startPicking,
      onCard: card,
      onLink: copyLink,
      series: timeline?.provinceSeries(i),
      money,
      provinces,
      badges: badgesFor(provinces[i], provinces, { growthRank: growth?.[i] }),
      registry: registry ? { year: registry.year, row: registry.matrix[i], col: registry.matrix.map((r) => r[i]) } : null,
      birthplace: birthplace ? { year: birthplace.year, row: birthplace.matrix[i], col: birthplace.matrix.map((r) => r[i]) } : null,
      symbols: markers.provinceSummary(i),
      year: timeLens(state.lens) ? timeline.clampYear(timeLens(state.lens), state.year) : null,
    });
    if (fly) flyTo([i]);
    if (state.lens === "drive") renderLegend(lensById.drive, ui);
    writeHash();
    requestDraw();
  }

  // --- il karşılaştırma ---
  function startPicking() {
    state.picking = true;
    canvas.classList.add("picking");
    toast("Karşılaştırmak için ikinci ili seç (haritadan ya da aramadan) · Esc iptal", 0);
  }

  function stopPicking() {
    if (!state.picking) return;
    state.picking = false;
    canvas.classList.remove("picking");
    toast(null);
  }

  function compare(j, { fly = true } = {}) {
    stopPicking();
    state.compare = j;
    state.pulseUntil = performance.now() + PULSE_MS;
    openDuelPanel(provinces[state.selected], provinces[j], {
      nation, world,
      onClose: endDuel,
      onSwap: () => { const a = state.selected; state.selected = state.compare; compare(a, { fly: false }); },
      onCard: card,
      onLink: copyLink,
    });
    if (fly) flyTo([state.selected, j]);
    writeHash();
    requestDraw();
  }

  function endDuel() {
    select(state.selected, { fly: true });
  }

  // --- paylaşım ---
  function snapshot(w, h, indices) {
    const c = document.createElement("canvas");
    c.width = w * 2;
    c.height = h * 2;
    const sc = new Camera();
    sc.resize(w, h);
    sc.maxScale = 3;
    const b = unionBox(indices, grid.radius * 4);
    sc.set(sc.fitView(b.x0, b.y0, b.x1, b.y1, { top: 30, right: 20, bottom: 20, left: 20 }));
    renderer.draw(c.getContext("2d"), sc, 2, {
      colors: colorsFor(state.lens), terrainView: !state.lens, selected: indices[0], compare: indices[1] ?? -1,
      hover: -1, bandColors, dimBands: !!state.lens, time: Math.PI * 150,
    });
    banners.draw(c.getContext("2d"), sc, 2, grid.radius * sc.scale, indices[0], indices[1] ?? -1);
    return c;
  }

  async function card() {
    const indices = [state.selected, state.compare].filter((i) => i >= 0);
    if (!indices.length) return;
    toast("Kart hazırlanıyor…", 0);
    await downloadCard({ provinces: indices.map((i) => provinces[i]), nation, world,
      snapshot: (w, h) => snapshot(w, h, indices), url: location.origin + location.pathname + location.hash });
    toast("Kart indirildi");
  }

  function copyLink() {
    const done = () => toast("Bağlantı kopyalandı");
    if (navigator.clipboard) navigator.clipboard.writeText(location.href).then(done, () => toast(location.href, 5000));
    else toast(location.href, 5000);
  }

  let toastTimer = 0;
  function toast(msg, ms = 2200) {
    const el = $("#toast");
    clearTimeout(toastTimer);
    el.hidden = !msg;
    if (!msg) return;
    el.textContent = msg;
    if (ms) toastTimer = setTimeout(() => (el.hidden = true), ms);
  }

  function deselect() {
    stopPicking();
    state.selected = -1;
    state.compare = -1;
    closeProvincePanel();
    document.body.classList.remove("panel-open");
    if (state.lens === "drive") renderLegend(lensById.drive, ui);
    writeHash();
    requestDraw();
  }

  function setLens(id) {
    state.lens = id && lensById[id] ? id : null;
    setActiveLens(state.lens);
    refreshTime();
  }

  // --- sürüş süresi: seçili ilden (yoksa Ankara'dan) ---
  const ankaraIndex = provinces.findIndex((p) => p.plate === "06");
  const driveOrigin = () => (state.selected >= 0 ? state.selected : ankaraIndex);
  function driveOverride() {
    const values = drive.minutes[driveOrigin()].map((v, i) => (i === driveOrigin() ? 0 : v));
    const all = values.filter((v) => v != null);
    const lo = 0, hi = Math.max(...all);
    return { values, dom: { lo, hi, norm: (v) => (hi === lo ? 0.5 : (v - lo) / (hi - lo)) } };
  }

  // --- para birimi ---
  function setCurrency(cur) {
    money.currency = money.available().some((c) => c.id === cur) ? cur : "try";
    moneyCtx.convert = (v, year) => money.convert(v, year);
    moneyCtx.total = (v) => money.total(v);
    moneyCtx.perCapita = (v) => money.perCapita(v);
    for (const l of lenses.lenses) {
      if (!l.money) continue;
      l.moneyFmt = l.money === "total" ? (v) => money.total(v) : (v) => money.perCapita(v);
      const sym = { try: "₺", usd: "$", eur: "€", gold: l.money === "total" ? "ton altın" : "gr altın" }[money.currency];
      l.unit = l.money === "total" ? sym : `${sym} / kişi`;
      l.time_domain = money.currency === "try" ? "year" : undefined; // TL: enflasyon → yıl içi ölçek
    }
    $("#currency").value = money.currency;
    colorCache.clear();
    renderTopbar(nation, money);
    refreshReport({ nation, provinces, timeseries, money, hasLens: (id) => !!lensById[id] });
    refreshTime();
    if (state.selected >= 0) state.compare >= 0 ? compare(state.compare, { fly: false }) : select(state.selected, { fly: false });
  }

  // --- zaman makinesi ---
  function refreshTime() {
    const tl = timeLens(state.lens);
    if (!tl && state.playing) togglePlay();
    const year = tl ? timeline.clampYear(tl, state.year) : null;
    renderTimebar(tl ? timeline.years(tl) : null, year, state.playing);
    renderLegend(state.lens ? lensById[state.lens] : null, ui);
    const popLens = tl && ["population", "density", "pop_change"].includes(tl.time);
    banners.popValues = popLens ? timeline.values({ time: "population" }, year) : null;
    banners.widthCache.clear();
    writeHash();
    requestDraw();
  }

  function setYear(y) {
    state.year = y;
    refreshTime();
    if (state.selected >= 0 && state.compare < 0) select(state.selected, { fly: false });
  }

  let playTimer = 0;
  function togglePlay() {
    const tl = timeLens(state.lens);
    state.playing = !state.playing && !!tl;
    clearInterval(playTimer);
    if (state.playing) {
      const ys = timeline.years(tl);
      if (timeline.clampYear(tl, state.year) >= ys[ys.length - 1]) state.year = ys[0];
      playTimer = setInterval(() => {
        const cur = timeline.clampYear(tl, state.year);
        if (cur >= ys[ys.length - 1]) return togglePlay();
        setYear(cur + 1);
      }, 650);
    }
    renderTimebar(tl ? timeline.years(tl) : null, tl ? timeline.clampYear(tl, state.year) : null, state.playing);
  }

  function stepYear(d) {
    const tl = timeLens(state.lens);
    if (tl) setYear(timeline.clampYear(tl, timeline.clampYear(tl, state.year) + d));
  }

  // Tüm Türkiye; dik telefonda ülke yatay olduğu için 1,5 kat yakın (kenarlar kaydırılarak görülür)
  function homeView() {
    const v = cam.fitView(tr.x0, tr.y0, tr.x1, tr.y1, padding());
    if (isMobile() && innerHeight > innerWidth) v.scale *= 1.5;
    return v;
  }

  function resetView() {
    cam.animateTo(homeView(), 600);
    requestDraw();
  }

  // --- girdiler ---
  const pointers = new Map();
  let drag = null;

  canvas.addEventListener("pointerdown", (e) => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    drag = { x: e.clientX, y: e.clientY, moved: false, pinch: pointers.size > 1 ? pinchInfo() : null };
    cam.anim = null;
  });

  canvas.addEventListener("pointermove", (e) => {
    const prev = pointers.get(e.pointerId);
    if (!prev) {
      hover(e.clientX, e.clientY);
      return;
    }
    pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    if (pointers.size > 1) {
      const now = pinchInfo();
      if (drag.pinch) {
        cam.zoomAt(now.x, now.y, now.d / drag.pinch.d);
        cam.panBy(now.x - drag.pinch.x, now.y - drag.pinch.y);
      }
      drag.pinch = now;
      drag.moved = true;
    } else {
      const dx = e.clientX - prev.x, dy = e.clientY - prev.y;
      if (Math.hypot(e.clientX - drag.x, e.clientY - drag.y) > 4) drag.moved = true;
      if (drag.moved) cam.panBy(dx, dy);
    }
    hideTooltip();
    requestDraw();
  });

  const endPointer = (e) => {
    if (!pointers.has(e.pointerId)) return;
    pointers.delete(e.pointerId);
    if (pointers.size === 0) {
      if (drag && !drag.moved && e.type === "pointerup") click(e.clientX, e.clientY);
      drag = null;
    } else drag.pinch = pinchInfo();
  };
  canvas.addEventListener("pointerup", endPointer);
  canvas.addEventListener("pointercancel", endPointer);
  canvas.addEventListener("pointerleave", () => {
    if (pointers.size) return;
    state.hover = -1;
    hideTooltip();
    requestDraw();
  });

  function pinchInfo() {
    const [a, b] = [...pointers.values()];
    return { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2, d: Math.max(10, Math.hypot(a.x - b.x, a.y - b.y)) };
  }

  canvas.addEventListener("wheel", (e) => {
    e.preventDefault();
    const k = e.ctrlKey ? 0.012 : 0.0018; // ctrlKey: dokunmatik yüzeyde kıstırma
    cam.anim = null;
    cam.zoomAt(e.clientX, e.clientY, Math.exp(-e.deltaY * k));
    hideTooltip();
    requestDraw();
  }, { passive: false });

  canvas.addEventListener("dblclick", (e) => {
    const [wx, wy] = cam.toWorld(e.clientX, e.clientY);
    cam.animateTo({ cx: wx, cy: wy, scale: cam.scale * 2 }, 400);
    requestDraw();
  });

  function cellAtScreen(sx, sy) {
    const [wx, wy] = cam.toWorld(sx, sy);
    return grid.cellAt(wx, wy);
  }

  function hover(sx, sy) {
    const mk = markers.hit(sx, sy);
    if (mk) {
      canvas.style.cursor = "help";
      showMarkerTooltip(sx, sy, mk);
      return;
    }
    const bi = banners.hit(sx, sy);
    const i = cellAtScreen(sx, sy);
    canvas.style.cursor = bi >= 0 || (i >= 0 && world.owner[i] >= 0) ? "pointer" : "grab";
    if (i !== state.hover) {
      state.hover = i;
      requestDraw();
    }
    const tl = timeLens(state.lens), year = tl ? timeline.clampYear(tl, state.year) : null;
    const isDrive = state.lens && lensById[state.lens].dynamic === "drive";
    if (i >= 0) showCellTooltip(sx, sy, i, { world, provinces, districts, lens: state.lens ? lensById[state.lens] : null,
      valueOf: tl ? (o) => timeline.value(tl, o, year) : isDrive ? (o) => driveOverride().values[o] : null, year });
    else hideTooltip();
  }

  function click(sx, sy) {
    const bi = banners.hit(sx, sy);
    if (bi >= 0) return select(bi);
    const i = cellAtScreen(sx, sy);
    const o = i >= 0 ? world.owner[i] : -1;
    if (o >= 0) select(o, { fly: o !== state.selected });
    else deselect();
  }

  const lensOrder = initLensDock(lenses.lenses, lenses.groups, setLens);
  function setSymbols(ids) {
    state.symbols = ids.filter((id) => markers.byId[id]);
    setSymbolsChecked(state.symbols);
    writeHash();
    requestDraw();
  }
  initSymbols(markers, setSymbols);
  addEventListener("keydown", (e) => {
    if (e.target instanceof Element && e.target.closest("input, textarea")) return;
    const step = 80;
    if (e.key === "/" || (e.key === "k" && (e.ctrlKey || e.metaKey))) { e.preventDefault(); $("#search-input").focus(); }
    else if (e.key === "Escape") {
      if (state.picking) stopPicking();
      else if (reportOpen()) closeReport();
      else if (!closeModals()) state.compare >= 0 ? endDuel() : deselect();
    }
    else if (e.key === "l" || e.key === "L") {
      const k = lensOrder.indexOf(state.lens || "terrain");
      const next = lensOrder[(k + (e.shiftKey ? lensOrder.length - 1 : 1)) % lensOrder.length];
      setLens(next === "terrain" ? null : next);
    }
    else if (e.key === "?") openHelp();
    else if (e.key === "[" || e.key === "]") stepYear(e.key === "]" ? 1 : -1);
    else if (e.key === " " && timeLens(state.lens)) { e.preventDefault(); togglePlay(); }
    else if (e.key === "0") resetView();
    else if (e.key === "+" || e.key === "=") { cam.zoomAt(cam.w / 2, cam.h / 2, 1.4); requestDraw(); }
    else if (e.key === "-" || e.key === "_") { cam.zoomAt(cam.w / 2, cam.h / 2, 1 / 1.4); requestDraw(); }
    else if (e.key.startsWith("Arrow")) {
      const d = { ArrowLeft: [step, 0], ArrowRight: [-step, 0], ArrowUp: [0, step], ArrowDown: [0, -step] }[e.key];
      cam.panBy(...d);
      requestDraw();
    }
  });

  // --- arayüz ---
  $("#currency").innerHTML = money.available().map((c) => `<option value="${c.id}">${c.label}</option>`).join("");
  $("#currency").addEventListener("change", (e) => setCurrency(e.target.value));
  initTimebar({ onYear: (y) => { if (state.playing) togglePlay(); setYear(y); }, onPlay: togglePlay });
  initSearch(provinces, (i) => select(i));
  $("#btn-guide").onclick = () => openGuide(ui);
  $("#btn-help").onclick = openHelp;
  initReports({
    nation, provinces, timeseries, money,
    onSelect: (i) => select(i),
    onLens: (id) => setLens(id),
    hasLens: (id) => !!lensById[id],
  });
  addEventListener("resize", resize);

  // URL'deki durum: #il=06&vs=34&katman=density&yil=2015&para=usd
  const params = new URLSearchParams(location.hash.slice(1));
  resize();
  if (params.get("yil")) state.year = Number(params.get("yil"));
  const lensParam = params.get("katman") || params.get("lens"); // eski bağlantılar: lens=
  state.lens = lensParam && lensById[lensParam] ? lensParam : null;
  setActiveLens(state.lens);
  setCurrency(params.get("para") || "try"); // katmanları, üst barı ve göstergeyi de tazeler
  if (params.get("simge")) setSymbols(params.get("simge").split(","));
  const fromHash = provinces.findIndex((p) => p.plate === params.get("il"));
  if (fromHash >= 0) {
    const vs = provinces.findIndex((p) => p.plate === params.get("vs"));
    if (vs >= 0 && vs !== fromHash) {
      select(fromHash, { fly: false });
      compare(vs);
    } else select(fromHash, { fly: true });
  }

  $("#loading").hidden = true;
  window.turkciv = { state, cam, select, compare, setLens, setYear, setCurrency, togglePlay, provinces, snapshot, money,
    bannerBoxes: () => banners.boxes, drawnMarkers: () => markers.drawn, markerCount: () => markers.drawn.length }; // geliştirici konsolu için
}

main().catch((err) => {
  console.error(err);
  $("#loading").textContent = `Harita yüklenemedi: ${err.message}`;
});
