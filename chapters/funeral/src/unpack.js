// Worker: turns geo.png back into typed arrays. See blender/pack.py for the layout.
// Lighter versions of a mesh for things far away. Corners that share a small box, a facing and a material become one corner, and
// triangles that collapse are dropped. The corners themselves are not copied: a lighter version is only another list of triangles.
const CELLS = [.012, .035, .10, .28];
function lighter(k, m, out, move) {
  const P = out[k + '.pos'], N = out[k + '.nor'], M = out[k + '.mat'], U = out[k + '.uv1'], I = out[k + '.idx'], n = P.length / 3, tris = I.length / 3; m.lod = m.chunks.map(() => []); if (tris < 15000) return;
  let bits = 1; while (1 << bits < n * 2) bits++; const mask = (1 << bits) - 1, slot = new Int32Array(1 << bits), rep = new Uint32Array(n), K = new Int32Array(n * 4), parts = [I]; let at = I.length, from = m.chunks.map(([s, c]) => I.subarray(s, s + c));
  for (const cell of CELLS) {
    slot.fill(-1); const q = 1 / cell; for (let i = 0; i < n; i++) {
      const a = Math.floor(P[i * 3] * q), b = Math.floor(P[i * 3 + 1] * q), c = Math.floor(P[i * 3 + 2] * q), d = (N[i * 2] >> 6) | (N[i * 2 + 1] >> 6) << 2 | M[i] << 4 | (U ? (U[i * 2] >> 10) << 12 | (U[i * 2 + 1] >> 10) << 18 : 0), j = i * 4; K[j] = a; K[j + 1] = b; K[j + 2] = c; K[j + 3] = d;
      let h = (Math.imul(a, 73856093) ^ Math.imul(b, 19349663) ^ Math.imul(c, 83492791) ^ Math.imul(d, 2654435761 | 0)); h = (h ^ h >>> 15) & mask;
      for (;;) { const e = slot[h]; if (e < 0) { slot[h] = i; rep[i] = i; break; } const f = e * 4; if (K[f] === a && K[f + 1] === b && K[f + 2] === c && K[f + 3] === d) { rep[i] = e; break; } h = (h + 1) & mask; }
    }
    from = from.map((src, ci) => { const o = new Uint32Array(src.length); let w = 0; for (let i = 0; i < src.length; i += 3) { const a = rep[src[i]], b = rep[src[i + 1]], c = rep[src[i + 2]]; if (a !== b && b !== c && a !== c) { o[w++] = a; o[w++] = b; o[w++] = c; } }
      if (w > src.length * .8) return src; const r = o.slice(0, w); parts.push(r); m.lod[ci].push([cell, at, w]); at += w; return r; });
  }
  const all = new Uint32Array(at); let o = 0; for (const p of parts) { all.set(p, o); o += p.length; } out[k + '.idx'] = all; move.splice(move.indexOf(I.buffer), 1, all.buffer);
}
self.onmessage = async ({ data: { url, id } }) => {
  try {
    const [room, blob] = await Promise.all([fetch(url + 'room.json').then(r => r.json()), fetch(url + 'geo.png').then(r => { if (!r.ok) throw Error(r.status + ' ' + url); return r.blob(); })]);
    const bmp = await createImageBitmap(blob, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), w = bmp.width, rows = 512, cv = new OffscreenCanvas(w, rows), cx = cv.getContext('2d', { willReadFrequently: true, alpha: false }), B = new Uint8Array(w * bmp.height * 3);
    for (let y = 0, o = 0; y < bmp.height; y += rows) { const h = Math.min(rows, bmp.height - y); cx.drawImage(bmp, 0, -y); const d = cx.getImageData(0, 0, w, h).data; for (let i = 0; i < d.length; i += 4) { B[o++] = d[i]; B[o++] = d[i + 1]; B[o++] = d[i + 2]; } }
    bmp.close(); const out = {}, move = [];
    const kinds = { pos: Float32Array, uv: Float32Array, nor: Uint8Array, mat: Uint8Array, tint: Uint8Array, uv1: Uint16Array, idx: Uint32Array };
    for (const [name, [at, n, k, width, delta]] of Object.entries(room.buffers)) {
      const what = name.slice(name.indexOf('.') + 1), A = new (kinds[what] || Uint8Array)(n * k), [ox, oy, oz] = room.origin, s = room.step; let p = at;
      for (let c = 0; c < k; c++) {
        const b0 = p, b1 = p + n, b2 = p + 2 * n; let acc = 0;
        const base = what === 'pos' ? [ox, oy, oz][c] : 0, mul = what === 'pos' ? s : what === 'uv' ? 1 / 1024 : 1;
        for (let i = 0; i < n; i++) {
          let v = B[b0 + i]; if (width > 1) v |= B[b1 + i] << 8; if (width > 2) v |= B[b2 + i] << 16;
          if (delta) { if (width > 1) acc += (v >>> 1) ^ -(v & 1); else acc = (acc + v) & 255; v = acc; }
          A[i * k + c] = v * mul + base;
        }
        p += n * width;
      }
      if (what === 'pos') for (let i = 0; i < A.length; i += 3) { const y = A[i + 1]; A[i + 1] = A[i + 2]; A[i + 2] = -y; }   // z up -> y up
      out[name] = A; move.push(A.buffer);
    }
    for (const k in room.meshes) if (k.length === 1) lighter(k, room.meshes[k], out, move);
    self.postMessage({ id, room, out }, move);
  } catch (e) { self.postMessage({ id, error: String(e && e.stack || e) }); }
};
