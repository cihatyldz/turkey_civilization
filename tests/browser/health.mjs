import { launch, report } from "./cdplib.mjs";

// Sağlık katmanları (hastane yatağı, hekim) ve il paneli satırı
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
for (const id of ["beds", "physicians"]) {
  await t.go(`#katman=${id}`);
  const legend = await t.evaluate("document.querySelector('.legend')?.innerText.split(String.fromCharCode(10)).slice(0, 3).join(' / ')");
  console.log(id, "→", legend);
  if (!legend) t.errors.push(`katman açılmadı: ${id}`);
}
await t.go("#katman=physicians&il=06");
const row = await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText.split(String.fromCharCode(10)).join(' ')).find((s) => s.includes('Sağlık'))");
console.log("Ankara:", row);
if (!row || !/hekim/.test(row)) t.errors.push("il panelinde sağlık satırı yok");
// il paneli açıkken (satır daralır) aktif katman düğmesi görünür olmalı
const vis = await t.evaluate(`(() => { const s = document.getElementById("lens-sub"), b = s.querySelector("[aria-pressed=true]");
  const r = b.getBoundingClientRect(), q = s.getBoundingClientRect(); return r.left >= q.left - 1 && r.right <= q.right + 1; })()`);
console.log("aktif katman görünür:", vis);
if (!vis) t.errors.push("il paneli açıkken aktif katman düğmesi satırın dışında");
await t.shot("health.png");
report(t);
