import { existsSync, statSync } from "node:fs";
import { join } from "node:path";
import { launch, report, sleep } from "./cdplib.mjs";

const out = process.argv[2];
const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.downloadsTo(out);

// 1) URL'den düello
await t.go("#il=06&vs=34");
console.log("düello başlığı:", await t.evaluate("document.querySelector('.duel-head')?.innerText.replace(/\\s+/g,' ')"));
console.log("satır sayısı:", await t.evaluate("document.querySelectorAll('.duel-row').length"));
await t.shot("d-duel.png");

// 2) kart indir
await t.evaluate("document.querySelector('[data-card]').click()");
await sleep(3000);
const f = join(out, "turkciv-06-ankara-vs-34-istanbul.png");
console.log("kart:", existsSync(f) ? `${statSync(f).size} bayt` : "YOK");

// 3) yer değiştir
await t.evaluate("document.querySelector('[data-swap]').click()");
await sleep(300);
console.log("değişince hash:", await t.evaluate("location.hash"));

// 4) seçim modu: İzmir → Karşılaştır → aramadan Bursa
await t.go("#il=35");
await t.evaluate("document.querySelector('[data-compare]').click()");
await sleep(200);
console.log("bildirim:", await t.evaluate("document.getElementById('toast').hidden ? 'gizli' : document.getElementById('toast').textContent"));
await t.evaluate(`(() => { const i = document.getElementById('search-input'); i.focus(); i.value = 'bursa'; i.dispatchEvent(new Event('input')); })()`);
await sleep(200);
await t.evaluate(`document.getElementById('search-input').dispatchEvent(new KeyboardEvent('keydown', {key: 'Enter'}))`);
await sleep(1000);
console.log("aramadan sonra hash:", await t.evaluate("location.hash"));
await t.shot("d-duel2.png");

// 5) Esc düellodan il paneline döner, ikinci Esc paneli kapatır
await t.evaluate("window.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape'}))");
await sleep(300);
console.log("Esc #1:", await t.evaluate("location.hash"), "| panel başlığı:", await t.evaluate("document.querySelector('#panel h2')?.textContent"));
await t.evaluate("window.dispatchEvent(new KeyboardEvent('keydown', {key: 'Escape'}))");
await sleep(300);
console.log("Esc #2:", JSON.stringify(await t.evaluate("location.hash")), "| panel gizli:", await t.evaluate("document.getElementById('panel').hidden"));

// 6) telefon görünümü
await t.view(390, 844, 2, true);
await t.go("#il=06&vs=34");
console.log("taşma:", await t.evaluate("document.documentElement.scrollWidth + ' / ' + innerWidth"));
await t.shot("m-duel.png");
report(t);
