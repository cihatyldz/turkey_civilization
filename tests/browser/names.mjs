import { launch, report } from "./cdplib.mjs";
const t = await launch({ out: process.argv[2] });
for (const [w, h, dpr, mob, name] of [[1440, 900, 1, false, "n-desktop"], [1920, 1080, 1, false, "n-fullhd"], [390, 844, 2, true, "n-mobile"]]) {
  await t.view(w, h, dpr, mob);
  await t.go("");
  const r = await t.evaluate(`(() => { const s = new Set(window.turkciv.bannerBoxes().map(b => b.i)); const miss = window.turkciv.provinces.filter((p, i) => !s.has(i)).map(p => p.name); return s.size + ' görünür; eksik: ' + (miss.join(', ') || 'yok'); })()`);
  console.log(name, w + "x" + h + ":", r);
  await t.shot(name + ".png");
}
report(t);
