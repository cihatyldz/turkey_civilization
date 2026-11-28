import { launch, report, sleep } from "./cdplib.mjs";

const out = process.argv[2];
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
const tb = () => t.evaluate("document.getElementById('timebar').hidden ? 'gizli' : document.querySelector('.tb-year').textContent");

await t.go("#katman=pop_change&yil=2015");
console.log("zaman çubuğu:", await tb(), "| gösterge:", await t.evaluate("document.getElementById('legend').innerText.replace(/\\s+/g,' ').slice(0,80)"));
await t.shot("t-change-2015.png");

await t.evaluate(`(() => { const r = document.querySelector('.tb-range'); r.value = 2024; r.dispatchEvent(new Event('input')); })()`);
await sleep(200);
console.log("kaydırıcı → 2024:", await tb(), await t.evaluate("location.hash"));
await t.shot("t-change-2024.png");

await t.evaluate("window.dispatchEvent(new KeyboardEvent('keydown', {key: '['}))");
await sleep(100);
console.log("[ tuşu:", await tb());

await t.evaluate("document.querySelector('[data-play]').click()");
await sleep(1500);
const y1 = await tb();
await sleep(700);
console.log("oynatırken:", y1, "→", await tb(), "| düğme:", await t.evaluate("document.querySelector('[data-play]').textContent"));
await t.evaluate("document.querySelector('[data-play]').click()");

await t.go("#katman=population&il=06&yil=2010");
console.log("panel grafikleri:", await t.evaluate("document.querySelectorAll('#panel .spark').length"),
  "|", await t.evaluate("[...document.querySelectorAll('#panel .spark figcaption')].map(e => e.innerText.replace(/\\s+/g,' ')).join(' || ')"));
console.log("afiş nüfusu (2010):", await t.evaluate("window.turkciv.provinces.find(p => p.plate==='06') && document.querySelector('#panel') ? 'ok' : ''"));
await t.shot("t-panel.png");

await t.go("#katman=gdp&yil=2004");
console.log("GSYH gösterge:", await t.evaluate("document.getElementById('legend').innerText.replace(/\\s+/g,' ').slice(0,90)"));
await t.go("#katman=forest");
console.log("zaman dışı lens:", await tb());
report(t);
