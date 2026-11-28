import { launch, report } from "./cdplib.mjs";

// Coğrafi işaretler katmanı (TÜRKPATENT) ve il paneli satırı
const t = await launch({ out: process.argv[2] });
const text = (sel) => t.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); return e ? e.innerText.split(String.fromCharCode(10)).filter(Boolean).join(" / ") : null; })()`);
await t.view(1440, 900);
await t.go("#katman=geo_indications&il=27");
console.log("gösterge:", (await text(".legend"))?.slice(0, 80));
const row = await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText.split(String.fromCharCode(10)).join(' ')).find((s) => s.includes('Coğrafi işaret'))");
console.log("Gaziantep:", row);
if (!row || !row.includes("Antep Fıstığı")) t.errors.push("il panelinde coğrafi işaret satırı ya da örnek ürün yok");
await t.shot("geo-antep.png");
report(t);
