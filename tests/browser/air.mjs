import { launch, report } from "./cdplib.mjs";

// Hava kalitesi istasyonları (EEA) ve il paneli satırı
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.go("#simge=air&il=76");
const on = await t.evaluate("window.turkciv.state.symbols.join(',')");
const row = await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText.split(String.fromCharCode(10)).join(' ')).find((s) => s.includes('Hava'))");
console.log("simgeler:", on, "| Iğdır:", row);
if (on !== "air") t.errors.push("hava kalitesi simgesi açılmadı");
if (!row || !/PM10/.test(row)) t.errors.push("il panelinde hava satırı yok");
await t.shot("air-igdir.png");
await t.go("#il=62");
const none = await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText).find((s) => s.includes('Hava'))");
console.log("Tunceli:", none?.split(String.fromCharCode(10)).join(" "));
report(t);
