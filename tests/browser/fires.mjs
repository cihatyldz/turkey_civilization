import { launch, report, sleep } from "./cdplib.mjs";

const t = await launch({ out: process.argv[2] });
const text = (sel) => t.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); return e ? e.innerText.split(String.fromCharCode(10)).filter(Boolean).join(" / ") : null; })()`);
await t.view(1440, 900);
await t.go("#katman=burned&yil=2021&simge=fires&il=07");
console.log("zaman çubuğu:", await t.evaluate("document.querySelector('.tb-year')?.textContent"));
console.log("panel yangın:", await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].find(d => d.innerText.includes('Yangın'))?.innerText.split(String.fromCharCode(10)).join(' ')"));
await t.shot("f-antalya-2021.png");
await t.go("#katman=fire_cells");
await t.shot("f-cells.png");
report(t);
