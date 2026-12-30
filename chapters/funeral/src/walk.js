// Feet: a corridor of varying width along the room's path, free to wander inside it.
import { clamp, lerp } from './gl.js';
export class Path {
  constructor(pts, open = false) { this.p = pts; this.open = open; this.s = [0]; for (let i = 1; i < pts.length; i++) this.s.push(this.s[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])); this.len = this.s.at(-1); }
  at(s) { s = clamp(s, 0, this.len); let i = 1; while (i < this.p.length - 1 && this.s[i] < s) i++; const a = this.p[i - 1], b = this.p[i], t = (s - this.s[i - 1]) / Math.max(1e-6, this.s[i] - this.s[i - 1]); return [0, 1, 2, 3].map(k => lerp(a[k], b[k], t)); }
  /** nearest place on the path; a path that crosses over itself is searched only near where we already are */
  near(x, y, s0, max = 1e9) {
    let best = null; for (let i = 1; i < this.p.length; i++) { if (this.s[i - 1] > max) break; if (!this.open && (this.s[i] < s0 - 5 || this.s[i - 1] > s0 + 5)) continue; const a = this.p[i - 1], b = this.p[i], dx = b[0] - a[0], dy = b[1] - a[1], L = dx * dx + dy * dy, t = clamp(((x - a[0]) * dx + (y - a[1]) * dy) / L, 0, Math.min(1, (max - this.s[i - 1]) / Math.sqrt(L))), px = a[0] + dx * t, py = a[1] + dy * t, w = lerp(a[3], b[3], t), d = Math.hypot(x - px, y - py), over = Math.max(0, d - w); if (!best || over < best.over - 1e-5 || (over < best.over + 1e-5 && d < best.d - 1e-5)) best = { d, over, w, px, py, z: lerp(a[2], b[2], t), s: this.s[i - 1] + t * Math.sqrt(L) }; }
    return best;
  }
  move(me, dx, dy, max) { const n = this.near(me.x + dx, me.y + dy, me.s, max); let x = me.x + dx, y = me.y + dy; if (n.over > 0) { x = n.px + (x - n.px) * n.w / n.d; y = n.py + (y - n.py) * n.w / n.d; } me.x = x; me.y = y; me.s = n.s; me.z += (n.z - me.z) * .35; }
}
