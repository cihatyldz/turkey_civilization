// Sivri tepeli altıgen ızgara, "odd-r" ofset. src/turkciv/geo/hexgrid.py ile birebir aynı sözleşme.
// Hücre i = row * cols + col. Komşu / kenar sırası: [D, GD, GB, B, KB, KD] (E, SE, SW, W, NW, NE).

export const SQRT3 = Math.sqrt(3);
const NEIGHBORS_EVEN = [[1, 0], [0, 1], [-1, 1], [-1, 0], [-1, -1], [0, -1]];
const NEIGHBORS_ODD = [[1, 0], [1, 1], [0, 1], [-1, 0], [0, -1], [1, -1]];

// Köşe k'nin birim ofseti; kenar k = köşe k → köşe k+1, komşu k'ye bakar. Açı 60k − 30° (y aşağı).
export const CORNERS = Array.from({ length: 6 }, (_, k) => {
  const a = ((60 * k - 30) * Math.PI) / 180;
  return [Math.cos(a), Math.sin(a)];
});

export class HexGrid {
  constructor({ radius, cols, rows }) {
    this.radius = radius;
    this.cols = cols;
    this.rows = rows;
    this.size = cols * rows;
    this.colW = SQRT3 * radius;
    this.rowH = 1.5 * radius;
    this.cx = new Float32Array(this.size);
    this.cy = new Float32Array(this.size);
    for (let i = 0; i < this.size; i++) {
      const row = Math.floor(i / cols), col = i % cols;
      this.cx[i] = this.colW * (col + 0.5 * (row & 1)) + this.colW / 2;
      this.cy[i] = this.rowH * row + radius;
    }
  }

  cellAt(x, y) {
    const R = this.radius;
    const px = x - this.colW / 2, py = y - R;
    const q = ((SQRT3 / 3) * px - py / 3) / R;
    const r = ((2 / 3) * py) / R;
    let rx = Math.round(q), rz = Math.round(r);
    const ry = Math.round(-q - r);
    const dx = Math.abs(rx - q), dy = Math.abs(ry - (-q - r)), dz = Math.abs(rz - r);
    if (dx > dy && dx > dz) rx = -ry - rz;
    else if (dz >= dy) rz = -rx - ry;
    const row = rz, col = rx + (row - (row & 1)) / 2;
    if (row < 0 || row >= this.rows || col < 0 || col >= this.cols) return -1;
    return row * this.cols + col;
  }

  neighbor(i, k) {
    const row = Math.floor(i / this.cols), col = i % this.cols;
    const [dc, dr] = (row & 1 ? NEIGHBORS_ODD : NEIGHBORS_EVEN)[k];
    const r = row + dr, c = col + dc;
    return r >= 0 && r < this.rows && c >= 0 && c < this.cols ? r * this.cols + c : -1;
  }

  // Dünya dikdörtgeniyle kesişen satır/sütun aralığı (bir hücre pay ile).
  range(x0, y0, x1, y1) {
    return {
      r0: Math.max(0, Math.floor((y0 - 2 * this.radius) / this.rowH)),
      r1: Math.min(this.rows - 1, Math.ceil(y1 / this.rowH) + 1),
      c0: Math.max(0, Math.floor(x0 / this.colW) - 1),
      c1: Math.min(this.cols - 1, Math.ceil(x1 / this.colW) + 1),
    };
  }

  get width() { return this.colW * (this.cols + 0.5); }
  get height() { return this.rowH * (this.rows - 1) + 2 * this.radius; }
}

export function hexPath(path, x, y, r) {
  path.moveTo(x + CORNERS[0][0] * r, y + CORNERS[0][1] * r);
  for (let k = 1; k < 6; k++) path.lineTo(x + CORNERS[k][0] * r, y + CORNERS[k][1] * r);
  path.closePath();
}
