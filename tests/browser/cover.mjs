import { launch, report, sleep } from "./cdplib.mjs";

const out = process.argv[2];
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.go("");
await t.shot("c-home.png");
await t.go("#il=74");
await t.shot("c-bartin.png");
console.log("panel örtü:", await t.evaluate("[...document.querySelectorAll('#panel .terrain-legend')][0]?.innerText.replace(/\\s+/g,' ')"));
await t.go("#lens=forest");
await t.shot("c-forest.png");
console.log("gösterge:", await t.evaluate("document.getElementById('legend').innerText.replace(/\\s+/g,' ')"));
await t.go("#lens=built&il=34");
await t.shot("c-built.png");
// tooltip
const pt = await t.evaluate(`(() => { const c = window.turkciv.cam; const p = window.turkciv.provinces.find(p => p.plate === '34'); return c.toScreen(p.capital.x, p.capital.y); })()`);
await t.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: pt[0] + 30, y: pt[1] + 20 });
await sleep(300);
console.log("tooltip:", await t.evaluate("document.getElementById('tooltip').innerText.replace(/\\s+/g,' ')"));
report(t);
