// turkciv: giriş noktası. Veriyi yükler, haritayı kurar, girdileri ve arayüzü bağlar.

import { Camera } from "./camera.js";
import { HexGrid } from "./hex.js";
import { makeProjection } from "./projection.js";
import { Banners } from "./render/banners.js";
import { buildEdges } from "./render/edges.js";
import { MapRenderer } from "./render/map.js";
import { hillshade, lensColors, provinceBandColors, terrainColors } from "./render/palette.js";
import { openAlmanac, openHelp, closeModals } from "./ui/almanac.js";
import { $ } from "./ui/dom.js";
import { initLensDock, renderLegend, setActiveLens } from "./ui/lenses.js";
import { closeProvincePanel, openProvincePanel } from "./ui/panel.js";
import { initSearch } from "./ui/search.js";
import { hideTooltip, showCellTooltip } from "./ui/tooltip.js";
import { renderTopbar } from "./ui/topbar.js";

async function loadJSON(name) {
  const r = await fetch(`data/${name}.json`);
  if (!r.ok) throw new Error(`data/${name}.json: HTTP ${r.status}`);
  return r.json();
}

const isMobile = () => matchMedia("(max-width: 720px)").matches;
const PULSE_MS = 1800;

async function main() {
  const [world, provinces, nation, lenses, sources] = await Promise.all(
    ["world", "provinces", "nation", "lenses", "sources"].map(loadJSON));

  const grid = new HexGrid(world.grid);
  const proj = makeProjection(world.projection);
  const regionName = Object.fromEntries(nation.regions.map((r) => [r.id, r.name]));
  provinces.forEach((p) => (p.regionName = regionName[p.region]));

  const edges = buildEdges(grid, world, provinces.length);
  const shadeArr = hillshade(grid, world);
  const renderer = new MapRenderer({ grid, world, provinces, edges, proj });
  const banners = new Banners(provinces, nation);
  const bandColors = provinceBandColors(provinces, nation);
  const lensById = Object.fromEntries(lenses.lenses.map((l) => [l.id, l]));
  const colorCache = new Map();
  const colorsFor = (id) => {
    if (!colorCache.has(id)) {
      colorCache.set(id, id ? lensColors(lensById[id], grid, world, provinces, nation, shadeArr) : terrainColors(grid, world, shadeArr));
    }
    return colorCache.get(id);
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

  const state = { lens: null, selected: -1, hover: -1, pulseUntil: 0 };
  const ui = { world, provinces, nation, lenses, sources };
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
    const fit = cam.fitView(tr.x0, tr.y0, tr.x1, tr.y1, padding());
    cam.minScale = fit.scale * 0.6;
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
      colors: colorsFor(state.lens), terrainView: !state.lens, selected: state.selected, hover: state.hover,
      bandColors, dimBands: !!state.lens, time: pulsing ? now : Math.PI * 150,
    });
    banners.draw(ctx, cam, dpr, grid.radius * cam.scale, state.selected);
    if (animating || pulsing) requestDraw();
  }

  // --- durum değişiklikleri ---
  function writeHash() {
    const params = new URLSearchParams();
    if (state.selected >= 0) params.set("il", provinces[state.selected].plate);
    if (state.lens) params.set("lens", state.lens);
    const h = params.toString();
    history.replaceState(null, "", h ? `#${h}` : location.pathname + location.search);
  }

  function select(i, { fly = true } = {}) {
    state.selected = i;
    state.pulseUntil = performance.now() + PULSE_MS;
    document.body.classList.add("panel-open");
    openProvincePanel(provinces[i], {
      nation, world,
      onClose: deselect,
      onAlmanac: () => openAlmanac(ui, "sources"),
    });
    if (fly) {
      const b = boxes[i], m = grid.radius * 3;
      const target = cam.fitView(b.x0 - m, b.y0 - m, b.x1 + m, b.y1 + m, padding());
      target.scale = Math.min(target.scale, 16 / grid.radius); // küçük illerde aşırı yakınlaşma olmasın
      cam.animateTo(target, 700);
    }
    writeHash();
    requestDraw();
  }

  function deselect() {
    state.selected = -1;
    closeProvincePanel();
    document.body.classList.remove("panel-open");
    writeHash();
    requestDraw();
  }

  function setLens(id) {
    state.lens = id && lensById[id] ? id : null;
    setActiveLens(state.lens);
    renderLegend(state.lens ? lensById[state.lens] : null, ui);
    writeHash();
    requestDraw();
  }

  function resetView() {
    cam.animateTo(cam.fitView(tr.x0, tr.y0, tr.x1, tr.y1, padding()), 600);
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
    const bi = banners.hit(sx, sy);
    const i = cellAtScreen(sx, sy);
    canvas.style.cursor = bi >= 0 || (i >= 0 && world.owner[i] >= 0) ? "pointer" : "grab";
    if (i !== state.hover) {
      state.hover = i;
      requestDraw();
    }
    if (i >= 0) showCellTooltip(sx, sy, i, { world, provinces, lens: state.lens ? lensById[state.lens] : null });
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

  const lensOrder = initLensDock(lenses.lenses, setLens);
  addEventListener("keydown", (e) => {
    if (e.target instanceof Element && e.target.closest("input, textarea")) return;
    const step = 80;
    if (e.key === "/" || (e.key === "k" && (e.ctrlKey || e.metaKey))) { e.preventDefault(); $("#search-input").focus(); }
    else if (e.key === "Escape") { if (!closeModals()) deselect(); }
    else if (e.key === "l" || e.key === "L") {
      const k = lensOrder.indexOf(state.lens || "terrain");
      const next = lensOrder[(k + (e.shiftKey ? lensOrder.length - 1 : 1)) % lensOrder.length];
      setLens(next === "terrain" ? null : next);
    }
    else if (e.key === "?") openHelp();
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
  renderTopbar(nation);
  initSearch(provinces, (i) => select(i));
  $("#btn-almanac").onclick = () => openAlmanac(ui);
  $("#btn-help").onclick = openHelp;
  $("#btn-home").onclick = resetView;
  addEventListener("resize", resize);

  // URL'deki durum: #il=06&lens=density
  const params = new URLSearchParams(location.hash.slice(1));
  resize();
  setLens(params.get("lens"));
  const fromHash = provinces.findIndex((p) => p.plate === params.get("il"));
  if (fromHash >= 0) select(fromHash, { fly: true });

  $("#loading").hidden = true;
  window.turkciv = { state, cam, select, setLens, provinces }; // geliştirici konsolu için
}

main().catch((err) => {
  console.error(err);
  $("#loading").textContent = `Harita yüklenemedi: ${err.message}`;
});
