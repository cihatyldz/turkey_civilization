import { launch, report } from "./cdplib.mjs";

// Turizm katmanı (Kültür ve Turizm Bakanlığı) ve il paneli satırı
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.go("#katman=tourism&il=07");
const row = await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText.split(String.fromCharCode(10)).join(' ')).find((s) => s.includes('Turizm'))");
console.log("Antalya:", row);
if (!row || !/yabancı payı/.test(row)) t.errors.push("il panelinde turizm satırı yok");
await t.shot("tourism.png");
report(t);
