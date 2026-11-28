import { launch, report } from "./cdplib.mjs";

const t = await launch({ out: process.argv[2] });
await t.view(1440, 900);
await t.go("#katman=climate_prec&il=53");
console.log("iklim grafiği:", await t.evaluate("!!document.querySelector('svg.climograph')"), "| çubuk:", await t.evaluate("document.querySelectorAll('svg.climograph rect').length"));
console.log("rozetler:", await t.evaluate("[...document.querySelectorAll('.badge')].map(b => b.textContent).join(' | ')"));
await t.shot("c-rize.png");
await t.go("#katman=climate_temp");
await t.shot("c-temp.png");
report(t);
