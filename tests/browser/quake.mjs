import { launch, report, sleep } from "./cdplib.mjs";

const out = process.argv[2];
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.go("#katman=quake");
console.log("gösterge:", await t.evaluate("document.getElementById('legend').innerText.replace(/\\s+/g,' ').slice(0,140)"));
await t.shot("q-quake.png");
await t.go("#katman=fault&il=20");
console.log("panel deprem:", await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].find(d=>d.innerText.includes('Deprem'))?.innerText.replace(/\\s+/g,' ')"));
await t.shot("q-fault.png");
await t.go("#katman=quake&il=46");
await t.shot("q-maras.png");
await t.go("#il=43&vs=65");
console.log("düello deprem:", await t.evaluate("[...document.querySelectorAll('.duel-row')].find(r=>r.innerText.includes('deprem'))?.innerText.replace(/\\s+/g,' ')"));
report(t);
