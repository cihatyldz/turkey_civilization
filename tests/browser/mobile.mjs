import { launch, report, sleep } from "./cdplib.mjs";

const out = process.argv[2];
const t = await launch({ out: process.argv[2] });
await t.view(390, 844, 2, true);
for (const [name, hash] of [["mm-home", ""], ["mm-time", "#katman=pop_change&yil=2015"], ["mm-quake", "#katman=quake&para=usd"], ["mm-duel", "#il=06&vs=34&para=gold"]]) {
  await t.go(hash);
  console.log(name, "taşma:", await t.evaluate("document.documentElement.scrollWidth + '/' + innerWidth"),
    "| üst bar yüksekliği:", await t.evaluate("Math.round(document.getElementById('topbar').getBoundingClientRect().height)"));
  await t.shot(name + ".png");
}
report(t);
