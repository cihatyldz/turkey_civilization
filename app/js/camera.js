// Kamera: dünya km ↔ ekran px. (cx, cy) görünümün merkezindeki dünya noktası, scale px/km.

export class Camera {
  constructor() {
    this.cx = 0;
    this.cy = 0;
    this.scale = 1;
    this.w = 1;
    this.h = 1;
    this.minScale = 0.2;
    this.maxScale = 12;
    this.bounds = null; // {x0, y0, x1, y1}: merkezin dışarı kaçmasın diye
    this.anim = null;
  }

  resize(w, h) {
    this.w = w;
    this.h = h;
  }

  toScreen(x, y) {
    return [(x - this.cx) * this.scale + this.w / 2, (y - this.cy) * this.scale + this.h / 2];
  }

  toWorld(sx, sy) {
    return [(sx - this.w / 2) / this.scale + this.cx, (sy - this.h / 2) / this.scale + this.cy];
  }

  // Dünya dikdörtgenini (pay bırakarak) ekrana sığdıran ölçek ve merkez.
  fitView(x0, y0, x1, y1, pad = { top: 0, right: 0, bottom: 0, left: 0 }) {
    const w = Math.max(50, this.w - pad.left - pad.right);
    const h = Math.max(50, this.h - pad.top - pad.bottom);
    const scale = Math.min(w / (x1 - x0), h / (y1 - y0));
    const cx = (x0 + x1) / 2 - (pad.left - pad.right) / 2 / scale;
    const cy = (y0 + y1) / 2 - (pad.top - pad.bottom) / 2 / scale;
    return { cx, cy, scale };
  }

  set({ cx, cy, scale }) {
    this.scale = Math.min(this.maxScale, Math.max(this.minScale, scale));
    this.cx = cx;
    this.cy = cy;
    this.clamp();
  }

  clamp() {
    if (!this.bounds) return;
    const b = this.bounds;
    this.cx = Math.min(b.x1, Math.max(b.x0, this.cx));
    this.cy = Math.min(b.y1, Math.max(b.y0, this.cy));
  }

  panBy(dx, dy) {
    this.cx -= dx / this.scale;
    this.cy -= dy / this.scale;
    this.clamp();
  }

  zoomAt(sx, sy, factor) {
    const [wx, wy] = this.toWorld(sx, sy);
    this.scale = Math.min(this.maxScale, Math.max(this.minScale, this.scale * factor));
    // imlecin altındaki dünya noktası yerinde kalsın
    this.cx = wx - (sx - this.w / 2) / this.scale;
    this.cy = wy - (sy - this.h / 2) / this.scale;
    this.clamp();
  }

  // Yumuşak geçiş; her karede step(now) çağrılır, true dönerse devam ediyor.
  animateTo(target, ms = 600) {
    this.anim = { from: { cx: this.cx, cy: this.cy, scale: this.scale }, to: target, t0: performance.now(), ms };
  }

  step(now) {
    if (!this.anim) return false;
    const { from, to, t0, ms } = this.anim;
    const t = Math.min(1, (now - t0) / ms);
    const e = t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
    const ls = Math.log(from.scale) + (Math.log(to.scale) - Math.log(from.scale)) * e;
    this.set({ cx: from.cx + (to.cx - from.cx) * e, cy: from.cy + (to.cy - from.cy) * e, scale: Math.exp(ls) });
    if (t >= 1) this.anim = null;
    return true;
  }
}
