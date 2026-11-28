// Üst bar: ulusal göstergeler. Her biri bir düğme: değer + küçük etiket; tıklanınca ulusal rapor açılır (ui/report.js).

import * as fmt from "../format.js";
import { $, esc } from "./dom.js";

export function renderTopbar(nation, money = null) {
  const items = nation.yields.map((y) => {
    const v = nation[y.field];
    const year = nation[y.year_field] ?? nation.population_year;
    const full = y.money ? (money ? money.total(money.convert(v, year)) : fmt.tryMn(v)) : fmt.compact(v);
    const text = full.replace(" trilyon", " trn").replace(" milyar", " mlr"); // üst barda yer kazanmak için
    return `<button type="button" class="yield" data-report="${y.key}" style="--c:${y.color}" aria-haspopup="dialog"
        title="${esc(`${y.label} (${year}): ${full}. Rapor için tıklayın.`)}" aria-label="${esc(`${y.label}: ${full}. Raporu aç`)}">
      <span class="yield-ic" aria-hidden="true">${y.emoji}</span>
      <span class="yield-txt"><b>${esc(text)}</b><small>${esc(y.label)}</small></span>
      <span class="caret" aria-hidden="true"></span></button>`;
  });
  const planned = nation.planned_yields.map((y) =>
    `<span class="yield planned" title="${esc(`${y.label}: yakında. ${y.note}`)}"><span class="yield-ic" aria-hidden="true">${y.emoji}</span>—</span>`);
  const el = $("#yields");
  el.innerHTML = items.join("") + (planned.length ? `<span class="yield-sep" aria-hidden="true"></span>` + planned.join("") : "");
  const check = () => el.classList.toggle("clipped", el.scrollWidth > el.clientWidth + 1);
  if (typeof ResizeObserver === "function") new ResizeObserver(check).observe(el);
  check();
}
