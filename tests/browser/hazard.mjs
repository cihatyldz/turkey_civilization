import { launch, report } from "./cdplib.mjs";

// Deprem tehlikesi katmanı (ESHM20) ve il panelindeki PGA
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.go("#katman=hazard&il=77");
const legend = await t.evaluate("document.querySelector('.legend')?.innerText.split(String.fromCharCode(10)).slice(0, 3).join(' / ')");
const row = await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText.split(String.fromCharCode(10)).join(' ')).find((s) => s.includes('Deprem'))");
console.log("gösterge:", legend, "\nYalova:", row);
if (!legend || !/Deprem tehlikesi/.test(legend)) t.errors.push("deprem tehlikesi katmanı açılmadı");
if (!row || !/PGA/.test(row)) t.errors.push("il panelinde PGA yok");
await t.shot("hazard.png");
report(t);
