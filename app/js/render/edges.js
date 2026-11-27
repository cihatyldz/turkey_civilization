// Altıgen kenarlarından çizgi katmanları: kıyı, göl kıyısı, il sınırı, ulusal sınır ve il başına iç şeritler.
// Bir kez hesaplanır (dünya km); çizerken yalnızca dönüşüm uygulanır.

import { CORNERS } from "../hex.js";

export function buildEdges(grid, world, provinceCount) {
  const { owner, water } = world;
  const R = grid.radius;
  const coast = [], lakeshore = [], province = [], national = [];
  const bands = Array.from({ length: provinceCount }, () => []);

  for (let i = 0; i < grid.size; i++) {
    const x = grid.cx[i], y = grid.cy[i];
    for (let k = 0; k < 6; k++) {
      const n = grid.neighbor(i, k);
      const ax = x + CORNERS[k][0] * R, ay = y + CORNERS[k][1] * R;
      const bx = x + CORNERS[(k + 1) % 6][0] * R, by = y + CORNERS[(k + 1) % 6][1] * R;
      const oi = owner[i], on = n >= 0 ? owner[n] : -1;
      const wi = water[i], wn = n >= 0 ? water[n] : wi; // ızgara dışı: kenar çizme

      // İç şerit: komşu başka ile (ya da yurt dışına, denize) aitse bu ilin kenarında
      if (oi >= 0 && oi !== on) {
        const mx = (ax + bx) / 2, my = (ay + by) / 2;
        const len = Math.hypot(x - mx, y - my);
        bands[oi].push(ax, ay, bx, by, (x - mx) / len, (y - my) / len);
      }
      if (n >= 0 && n < i) continue; // ortak kenarlar bir kez
      if (wi === 0 && wn === 1 || wi === 1 && wn === 0) coast.push(ax, ay, bx, by);
      else if (wi === 0 && wn === 2 || wi === 2 && wn === 0) lakeshore.push(ax, ay, bx, by);
      if (oi >= 0 && on >= 0 && oi !== on) province.push(ax, ay, bx, by);
      else if ((oi >= 0) !== (on >= 0) && wi !== 1 && wn !== 1 && n >= 0) national.push(ax, ay, bx, by);
    }
  }
  return {
    coast: new Float32Array(coast),
    lakeshore: new Float32Array(lakeshore),
    province: new Float32Array(province),
    national: new Float32Array(national),
    bands: bands.map((b) => new Float32Array(b)),
  };
}
