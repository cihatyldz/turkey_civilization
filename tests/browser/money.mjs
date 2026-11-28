import { launch, report, sleep } from "./cdplib.mjs";

const out = process.argv[2];
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
const legend = () => t.evaluate("document.getElementById('legend').innerText.replace(/\\s+/g,' ').slice(0,110)");
const gold = () => t.evaluate("[...document.querySelectorAll('#yields .yield')][1].innerText.trim()");

await t.go("#katman=gdp_pc&para=usd");
console.log("seçici:", await t.evaluate("document.getElementById('currency').value"), "| seçenekler:",
  await t.evaluate("[...document.querySelectorAll('#currency option')].map(o=>o.textContent).join(', ')"));
console.log("üst bar altın:", await gold());
console.log("gösterge 2024 $:", await legend());
await t.evaluate("window.turkciv.setYear(2004)");
await sleep(200);
console.log("gösterge 2004 $:", await legend());
await t.shot("m-usd-2004.png");

await t.go("#il=34&para=gold");
console.log("panel GSYH:", await t.evaluate("[...document.querySelectorAll('#panel .stats > div')][3].innerText.replace(/\\s+/g,' ')"));
console.log("panel kişi başı:", await t.evaluate("[...document.querySelectorAll('#panel .stats > div')][4].innerText.replace(/\\s+/g,' ')"));
console.log("grafik:", await t.evaluate("[...document.querySelectorAll('#panel .spark figcaption')].map(e=>e.innerText.replace(/\\s+/g,' ')).join(' || ')"));
await t.shot("m-gold-panel.png");

await t.go("#katman=gdp&para=eur");
await t.evaluate(`(() => { const s = document.getElementById('currency'); s.value = 'try'; s.dispatchEvent(new Event('change')); })()`);
await sleep(200);
console.log("TL'ye geçince gösterge:", await legend(), "| hash:", await t.evaluate("location.hash"));

await t.evaluate("document.getElementById('btn-guide').click()");
await sleep(200);
await t.evaluate("document.querySelector('[data-page=rates]').click()");
await sleep(200);
console.log("kur tablosu satır:", await t.evaluate("document.querySelectorAll('table.rates tbody tr').length"),
  "| ilk satır:", await t.evaluate("document.querySelector('table.rates tbody tr').innerText.replace(/\\s+/g,' ')"));
await t.shot("m-rates.png");

await t.go("#il=06&vs=34&para=eur");
console.log("düello GSYH:", await t.evaluate("[...document.querySelectorAll('.duel-row')].find(r=>r.innerText.includes('Kişi başı')).innerText.replace(/\\s+/g,' ')"));
report(t);
