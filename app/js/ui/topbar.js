// Üst bar: ulusal verimler (gerçek ve planlanan).

import * as fmt from "../format.js";
import { $, esc } from "./dom.js";

export function renderTopbar(nation, money = null) {
  const live = nation.yields.map((y) => {
    const v = nation[y.field];
    const text = y.key === "gold" ? (money ? money.total(money.convert(v, nation.gdp_year)) : fmt.tryMn(v)) : fmt.compact(v);
    const year = y.key === "gold" ? nation.gdp_year : nation.population_year;
    return `<span class="yield" style="--c:${y.color}" title="${esc(`${y.label} (${year}): ${y.description}`)}">
      <span class="yield-ic" aria-hidden="true">${y.emoji}</span><b>${esc(text)}</b></span>`;
  });
  const planned = nation.planned_yields.map((y) =>
    `<span class="yield planned" title="${esc(`${y.label}: yakında. ${y.note}`)}"><span class="yield-ic" aria-hidden="true">${y.emoji}</span>—</span>`);
  $("#yields").innerHTML = live.join("") + `<span class="yield-sep" aria-hidden="true"></span>` + planned.join("");
}
