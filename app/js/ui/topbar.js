// Üst bar: ulusal verimler (gerçek ve planlanan).

import * as fmt from "../format.js";
import { $, esc } from "./dom.js";

export function renderTopbar(nation, money = null) {
  const live = nation.yields.map((y) => {
    const v = nation[y.field];
    const year = nation[y.year_field] ?? nation.population_year;
    const full = y.money ? (money ? money.total(money.convert(v, year)) : fmt.tryMn(v)) : fmt.compact(v);
    const text = full.replace(" trilyon", " trn").replace(" milyar", " mlr"); // üst barda yer kazanmak için
    return `<span class="yield" style="--c:${y.color}" title="${esc(`${y.label} (${year}): ${full}. ${y.description}`)}">
      <span class="yield-ic" aria-hidden="true">${y.emoji}</span><b>${esc(text)}</b></span>`;
  });
  const planned = nation.planned_yields.map((y) =>
    `<span class="yield planned" title="${esc(`${y.label}: yakında. ${y.note}`)}"><span class="yield-ic" aria-hidden="true">${y.emoji}</span>—</span>`);
  $("#yields").innerHTML = live.join("") + `<span class="yield-sep" aria-hidden="true"></span>` + planned.join("");
}
