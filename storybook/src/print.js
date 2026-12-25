// Everything printed or grown: paper grain, the pages, the cover, the table top.
import * as THREE from 'three';
const make = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
const seeded = s => () => (s = Math.imul(s ^ s >>> 15, 1 | s), s ^= s + Math.imul(s ^ s >>> 7, 61 | s), ((s ^ s >>> 14) >>> 0) / 4294967296);
const tex = (c, srgb = true, rep) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; if (rep) { t.wrapS = t.wrapT = rep < 2 ? THREE.MirroredRepeatWrapping : THREE.RepeatWrapping; t.repeat.set(rep, rep); } return t; };

export function paperGrain() {
  const n = 512, [c, x] = make(n, n), r = seeded(7), d = x.createImageData(n, n); for (let i = 0; i < n * n; i++) { const v = 236 + r() * 19; d.data.set([v, v, v, 255], i * 4); } x.putImageData(d, 0, 0);
  for (let i = 0; i < 1500; i++) { const a = r() * 6.28, l = 4 + r() * 14, px = r() * n, py = r() * n; x.strokeStyle = r() < .5 ? 'rgba(255,255,255,.35)' : 'rgba(150,140,125,.16)'; x.lineWidth = .7 + r() * .6; for (const ox of [0, n]) { x.beginPath(); x.moveTo(px - ox, py); x.quadraticCurveTo(px - ox + Math.cos(a) * l * .5 + r() * 4, py + Math.sin(a) * l * .5, px - ox + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); } }
  return tex(c, true, 2.2);
}
export function page(color, side, n) {
  const w = 1024, h = Math.round(w * 1.44), [c, x] = make(w, h), r = seeded(n * 31 + (side === 'left' ? 1 : 2)); x.fillStyle = color; x.fillRect(0, 0, w, h);
  for (let i = 0; i < 500; i++) { x.fillStyle = r() < .5 ? 'rgba(255,255,255,.028)' : 'rgba(60,30,10,.022)'; const q = 20 + r() * 120; x.beginPath(); x.ellipse(r() * w, r() * h, q, q * .6, r() * 3, 0, 7); x.fill(); }
  const gut = side === 'left' ? w : 0, g = x.createLinearGradient(gut, 0, side === 'left' ? w - 110 : 110, 0); g.addColorStop(0, 'rgba(30,14,6,.40)'); g.addColorStop(1, 'rgba(30,14,6,0)'); x.fillStyle = g; x.fillRect(0, 0, w, h);
  return tex(c);
}
export function coverArt() {
  const w = 1200, h = Math.round(w * 1.5 / 1.03), [c, x] = make(w, h), [m, y] = make(w, h), [b, z] = make(w, h), r = seeded(5);
  x.fillStyle = '#7c2a22'; x.fillRect(0, 0, w, h); y.fillStyle = 'rgb(0,225,0)'; y.fillRect(0, 0, w, h); z.fillStyle = '#808080'; z.fillRect(0, 0, w, h);
  for (let i = 0; i < w; i += 4) { const a = r(); x.fillStyle = `rgba(${a < .5 ? '0,0,0' : '255,190,160'},.055)`; x.fillRect(i, 0, 2, h); z.fillStyle = `rgba(0,0,0,${.05 + a * .10})`; z.fillRect(i, 0, 2, h); } for (let i = 0; i < h; i += 4) { const a = r(); x.fillStyle = `rgba(${a < .5 ? '0,0,0' : '255,190,160'},.055)`; x.fillRect(0, i, w, 2); z.fillStyle = `rgba(0,0,0,${.05 + a * .10})`; z.fillRect(0, i, w, 2); }
  // gold: drawn the same on all three, so that it shines and sits a little into the cloth
  const gold = f => { for (const [q, col] of [[x, '#e8b55a'], [y, 'rgb(0,74,255)'], [z, '#3a3a3a']]) { q.save(); q.strokeStyle = q.fillStyle = col; q.lineCap = 'round'; f(q); q.restore(); } };
  gold(q => { q.lineWidth = 7; q.strokeRect(64, 64, w - 128, h - 128); q.lineWidth = 2.5; q.strokeRect(84, 84, w - 168, h - 168); });
  const cx = w / 2, cy = h * .655;
  gold(q => { // a very large place, with one lit window in it
    for (let i = 0; i < 9; i++) { q.lineWidth = i === 6 ? 13 : 3; q.beginPath(); q.ellipse(cx, cy, 110 + i * 40, (110 + i * 40) * .36, -.32, 0, 7); q.stroke(); }
    const s = seeded(11); for (let i = 0; i < 150; i++) { const a = s() * 6.28, d = 60 + s() * 400, px = cx + Math.cos(a) * d, py = cy + Math.sin(a) * d * .9; if (px < 110 || px > w - 110 || py > h - 110 || py < h * .42) continue; q.beginPath(); q.arc(px, py, 1.5 + s() * s() * 6, 0, 7); q.fill(); }
  });
  x.fillStyle = '#7c2a22'; y.fillStyle = 'rgb(0,225,0)'; z.fillStyle = '#707070'; for (const q of [x, y, z]) { q.beginPath(); q.arc(cx, cy, 96, 0, 7); q.fill(); }
  gold(q => { q.beginPath(); q.moveTo(cx - 62, cy + 2); q.lineTo(cx, cy - 56); q.lineTo(cx + 62, cy + 2); q.lineTo(cx + 44, cy + 2); q.lineTo(cx + 44, cy + 52); q.lineTo(cx - 44, cy + 52); q.lineTo(cx - 44, cy + 2); q.closePath(); q.moveTo(cx - 14, cy + 34); q.lineTo(cx + 14, cy + 34); q.lineTo(cx + 14, cy + 4); q.lineTo(cx - 14, cy + 4); q.closePath(); q.fill('evenodd'); });
  const lines = ['Small Stories', 'from a Very', 'Large Place']; gold(q => { q.textAlign = 'center'; q.font = '400 150px Newsreader, Georgia, serif'; lines.forEach((l, i) => q.fillText(l, cx, 270 + i * 148)); });
  return { color: tex(c), metal: tex(m, false), bump: tex(b, false) };
}
export function table() {
  const n = 2048, [c, x] = make(n, n), [q, y] = make(n, n), r = seeded(3); x.fillStyle = '#43291b'; x.fillRect(0, 0, n, n); y.fillStyle = 'rgb(0,120,0)'; y.fillRect(0, 0, n, n); const plank = n / 6;
  for (let p = 0; p < 6; p++) {
    const y0 = p * plank; x.save(); y.save(); for (const k of [x, y]) { k.beginPath(); k.rect(0, y0, n, plank); k.clip(); } x.fillStyle = `rgba(${r() < .5 ? '20,8,2' : '150,90,50'},${.08 + r() * .14})`; x.fillRect(0, y0, n, plank); const kx = r() * n, ky = y0 + plank * (.25 + r() * .5), ks = r() < .7 ? 1 : 0, a = r() * 6, b = r() * 6;
    for (let i = 0; i < 95; i++) {
      const v = y0 + i / 95 * plank * 1.1 - 8, dark = r(); x.strokeStyle = dark < .6 ? `rgba(24,10,4,${.08 + r() * .26})` : `rgba(190,120,70,${.04 + r() * .10})`; x.lineWidth = .8 + r() * 2.6; y.strokeStyle = `rgba(0,${150 + r() * 80 | 0},0,.25)`; y.lineWidth = x.lineWidth;
      for (const k of [x, y]) { k.beginPath(); for (let u = 0; u <= n; u += 32) { const d = (u - kx) / 130, off = ks * Math.exp(-d * d) * 46 * Math.sign(v - ky) * Math.exp(-Math.abs(v - ky) / 80); const yy = v + Math.sin(u * .0021 + a) * 13 + Math.sin(u * .0063 + b + i * .02) * 4 + off; if (u) k.lineTo(u, yy); else k.moveTo(u, yy); } k.stroke(); }
    }
    if (ks) for (let i = 8; i > 0; i--) { x.strokeStyle = `rgba(20,8,3,${.10 + i * .02})`; x.lineWidth = 3; x.beginPath(); x.ellipse(kx, ky, i * 6, i * 3.6, 0, 0, 7); x.stroke(); }
    x.restore(); y.restore(); x.fillStyle = 'rgba(10,4,1,.85)'; x.fillRect(0, y0 - 2, n, 4); y.fillStyle = 'rgb(0,255,0)'; y.fillRect(0, y0 - 2, n, 4);
  }
  const color = tex(c, true, 1.6), rough = tex(q, false, 1.6); return { color, rough };
}
export function blob(size) {
  const [c, x] = make(128, 128), g = x.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, 'rgba(255,190,100,.55)'); g.addColorStop(.35, 'rgba(255,150,70,.16)'); g.addColorStop(1, 'rgba(255,120,40,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.MeshBasicMaterial({ map: tex(c), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); m.renderOrder = 5; return m;
}
