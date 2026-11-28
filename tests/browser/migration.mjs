import { launch, report } from "./cdplib.mjs";

// Göç (doğum yeri) katmanı: oklar ve il panelindeki iki yönlü liste; memleket bağları bozulmamalı
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.go("#katman=birthplace&il=75");
const heads = await t.evaluate("[...document.querySelectorAll('#panel h3')].map((h) => h.textContent).filter((s) => /Göç|Memleket/.test(s))");
console.log("panel başlıkları:", heads);
if (heads.length !== 2) t.errors.push(`Memleket ve Göç bölümleri bekleniyordu: ${heads}`);
const lists = await t.evaluate("[...document.querySelectorAll('#panel .reg-cols')].map((e) => e.innerText.split(String.fromCharCode(10)).slice(0, 3).join(' / '))");
console.log("listeler:", lists);
await t.shot("migration-ardahan.png");
await t.go("#katman=diaspora&il=75");
console.log("memleket katmanı:", await t.evaluate("location.hash"));
report(t);
