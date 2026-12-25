// Worker: turns geo.png back into typed arrays. See blender/pack.py for the layout.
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
    self.postMessage({ id, room, out }, move);
  } catch (e) { self.postMessage({ id, error: String(e && e.stack || e) }); }
};
