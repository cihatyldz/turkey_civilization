import { launch, report } from "./cdplib.mjs";

// İhracat katmanı (TİM) ve para birimi çevirisi
const t = await launch({ out: process.argv[2] });
const text = (sel) => t.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); return e ? e.innerText.split(String.fromCharCode(10)).filter(Boolean).join(" / ") : null; })()`);
const row = () => t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText.split(String.fromCharCode(10)).join(' ')).find((s) => s.includes('İhracat'))");
await t.view(1440, 900);
await t.go("#katman=exports&il=06");
console.log("gösterge:", (await text(".legend"))?.slice(0, 90));
const tl = await row();
console.log("Ankara (TL):", tl);
if (!tl) t.errors.push("il panelinde ihracat satırı yok");
await t.go("#katman=exports&il=06&para=usd");
const usd = await row();
console.log("Ankara ($):", usd);
if (!usd || !/\$/.test(usd.split("·")[0])) t.errors.push("para=usd ile ihracat dolar gösterilmedi");
// Göstergenin üst ucu dolar cinsinden olmalı (İstanbul ≈ 95 milyar $), TL değeri $ etiketiyle değil
const top = await t.evaluate("document.querySelector('.legend').innerText");
console.log("gösterge ($):", top.split(String.fromCharCode(10)).slice(0, 4).join(" / "));
if (/trilyon \$/.test(top)) t.errors.push("dolar göstergesinde trilyon $: TL değeri çevrilmemiş");
await t.shot("exports.png");
report(t);
