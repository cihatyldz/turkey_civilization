import { launch, report } from "./cdplib.mjs";

// Barajlar simge katmanı (Wikidata) ve il panelindeki baraj sayısı
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.go("#simge=dams&il=63");
const n = await t.evaluate("window.turkciv.state.symbols.join(',')");
console.log("açık simgeler:", n);
if (n !== "dams") t.errors.push(`baraj simgesi açılmadı: ${n}`);
const line = await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText).find((s) => s.includes('baraj'))");
console.log("Şanlıurfa paneli:", line?.split(String.fromCharCode(10)).join(" "));
if (!line) t.errors.push("il panelinde baraj sayısı yok");
await t.shot("dams-urfa.png");
report(t);
