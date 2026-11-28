import { launch, report, sleep } from "./cdplib.mjs";

const t = await launch({ out: process.argv[2] });
const text = (sel) => t.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); return e ? e.innerText.split(String.fromCharCode(10)).filter(Boolean).join(" / ") : null; })()`);
await t.view(1440, 900);
await t.go("#simge=unesco,ancient,worship");
console.log("menü öğeleri:", await t.evaluate("document.querySelectorAll('#symbols-pop input').length"), "| seçili:", await t.evaluate("document.querySelector('.sy-count').textContent"));
console.log("çizilen simge:", await t.evaluate("window.turkciv.markerCount()"));
await t.shot("s-culture.png");
const pt = await t.evaluate("(() => { const d = window.turkciv.drawnMarkers()[0]; return d ? [d.sx, d.sy] : null; })()");
if (pt) { await t.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: pt[0], y: pt[1] }); await sleep(300); }
console.log("simge bilgisi:", await text("#tooltip"));
await t.evaluate("document.getElementById('btn-symbols').click()");
await sleep(200);
await t.shot("s-menu.png");
await t.go("#il=34&simge=museums");
console.log("panel simgeler:", (await text(".sym-list"))?.slice(0, 200));
await t.go("#il=27");
console.log("üst bar:", await text("#yields"));
await t.view(390, 844, 2, true);
await t.go("#simge=unesco");
await t.shot("s-mobile.png");
report(t);
