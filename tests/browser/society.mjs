import { launch, report } from "./cdplib.mjs";

// TÜİK toplum katmanları: doğurganlık, medyan yaş, okullaşma süresi, beyin göçü
const t = await launch({ out: process.argv[2] });
const text = (sel) => t.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); return e ? e.innerText.split(String.fromCharCode(10)).filter(Boolean).join(" / ") : null; })()`);
await t.view(1440, 900);
for (const id of ["fertility", "median_age", "school_life", "brain_drain"]) {
  await t.go(`#katman=${id}`);
  const legend = await text(".legend");
  console.log(id, "→", legend?.slice(0, 110));
  if (!legend || !(await t.evaluate(`location.hash.includes("katman=${id}")`))) t.errors.push(`katman açılmadı: ${id}`);
  await t.shot(`s-${id}.png`);
}
await t.go("#katman=brain_drain&il=34");
const rows = await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].map((d) => d.innerText.split(String.fromCharCode(10)).join(' ')).filter((s) => /Doğurganlık|Medyan|Okullaşma|Beyin/.test(s))");
console.log("İstanbul paneli:", rows);
if (rows.length !== 4) t.errors.push(`il panelinde 4 toplum satırı bekleniyordu, ${rows.length} var`);
console.log("rozetler:", await text("#panel .badges"));
await t.shot("s-istanbul.png");
// Dar ekranda katman satırı sığmazsa solma ve tekerlekle yatay kaydırma
await t.view(1280, 800);
await t.go("#katman=fertility");
const st = await t.evaluate("(() => { const s = document.getElementById('lens-sub'); return { over: s.scrollWidth > s.clientWidth, clipped: s.classList.contains('clip-r') || s.classList.contains('clip-l') }; })()");
console.log("1280 px Halk satırı:", JSON.stringify(st));
if (st.over && !st.clipped) t.errors.push("katman satırı taşıyor ama solma yok");
if (st.over) {
  const box = await t.evaluate("(() => { const r = document.getElementById('lens-sub').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; })()");
  await t.send("Input.dispatchMouseEvent", { type: "mouseWheel", x: box[0], y: box[1], deltaX: 0, deltaY: 400 });
  await new Promise((r) => setTimeout(r, 300));
  const left = await t.evaluate("document.getElementById('lens-sub').scrollLeft");
  console.log("tekerlekten sonra kaydırma:", left, "| sol solma:", await t.evaluate("document.getElementById('lens-sub').classList.contains('clip-l')"));
  if (!(left > 0)) t.errors.push("tekerlek katman satırını kaydırmadı");
}
await t.shot("s-1280.png");
await t.go("#katman=brain_drain");
console.log("Kültür ve eğitim satırı:", await t.evaluate("[...document.querySelectorAll('#lens-sub .lens-name')].map((e) => e.textContent).join(', ')"));
report(t);
