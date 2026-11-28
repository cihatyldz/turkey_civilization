import { launch, report, sleep } from "./cdplib.mjs";

const t = await launch({ out: process.argv[2] });
const text = (sel) => t.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); return e ? e.innerText.split(String.fromCharCode(10)).filter(Boolean).join(" / ") : null; })()`);
await t.view(1440, 900);
await t.go("#katman=drive&simge=motorway,rail,airports");
console.log("gösterge (Ankara):", (await text("#legend"))?.slice(0, 70));
await t.shot("u-ankara.png");
await t.go("#katman=drive&il=21&simge=airports");
console.log("gösterge (Diyarbakır):", (await text("#legend"))?.slice(0, 70));
const pt = await t.evaluate("(() => { const c = window.turkciv.cam; const p = window.turkciv.provinces.find(p => p.plate === '34'); return c.toScreen(p.capital.x, p.capital.y); })()");
await t.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: pt[0] + 60, y: pt[1] + 40 });
await sleep(300);
console.log("bilgi:", await text("#tooltip"));
console.log("panel ulaşım:", await t.evaluate("[...document.querySelectorAll('#panel .stats > div')].find(d => d.innerText.includes('Ulaşım'))?.innerText.split(String.fromCharCode(10)).join(' ')"));
await t.shot("u-diyarbakir.png");
report(t);
