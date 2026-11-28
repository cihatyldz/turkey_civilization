import { launch, report, sleep } from "./cdplib.mjs";

const t = await launch({ out: process.argv[2] });
const text = (sel) => t.evaluate(`(() => { const e = document.querySelector(${JSON.stringify(sel)}); return e ? e.innerText.split(String.fromCharCode(10)).filter(Boolean).join(" / ") : null; })()`);
await t.view(1440, 900);
await t.go("#katman=diaspora&il=75");
console.log("memleket paneli:", await t.evaluate("[...document.querySelectorAll('#panel h3')].map(h => h.textContent).join(' | ')"));
console.log("hemşehri listesi:", (await text(".reg-cols"))?.slice(0, 220));
await t.shot("d-ardahan.png");
await t.go("#katman=district_density&il=34");
await t.evaluate("window.turkciv.cam.set({ cx: window.turkciv.provinces.find(p => p.plate === '34').capital.x, cy: window.turkciv.provinces.find(p => p.plate === '34').capital.y, scale: 2.2 })");
await sleep(400);
const pt = await t.evaluate("(() => { const c = window.turkciv.cam; return [c.w / 2 - 120, c.h / 2 + 30]; })()");
await t.send("Input.dispatchMouseEvent", { type: "mouseMoved", x: pt[0], y: pt[1] });
await sleep(300);
console.log("bilgi:", await text("#tooltip"));
await t.shot("d-istanbul.png");
report(t);
