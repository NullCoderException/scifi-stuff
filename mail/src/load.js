// Files come through here, so that the loading line can count what has arrived.
import * as THREE from 'three';
export const load = { got: 0, want: 1 };

export async function grab(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const count = new TransformStream({ transform(chunk, out) { load.got += chunk.byteLength; out.enqueue(chunk); } });
  return new Response(r.body.pipeThrough(count), { headers: { 'content-type': r.headers.get('content-type') || '' } });
}
export const json = async url => (await grab(url)).json();
export async function inflate(url) {
  const text = atob((await json(url)).gzip), raw = new Uint8Array(text.length); for (let i = 0; i < raw.length; i++) raw[i] = text.charCodeAt(i);
  return new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
export async function picture(url, { mips = false, aniso = 1 } = {}) {
  const b = await (await grab(url)).blob(), t = new THREE.Texture(await createImageBitmap(b, { colorSpaceConversion: 'none', imageOrientation: 'none' }));
  t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = mips; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
/** A model written by kit.write_mesh, as one geometry for each group. */
export async function model(name) {
  const [meta, bin] = await Promise.all([json(`assets/${name}.json`), inflate(`assets/${name}-data.json`)]), out = {};
  for (const [g, e] of Object.entries(meta)) {
    const geo = new THREE.BufferGeometry(), at = (T, k, n) => new T(bin, e[k], n), n = e.verts;
    geo.setAttribute('position', new THREE.BufferAttribute(at(Uint16Array, 'pos', n * 4), 4, true)); geo.setAttribute('aNor', new THREE.BufferAttribute(at(Int8Array, 'nor', n * 4), 4, true));
    geo.setAttribute('aCol', new THREE.BufferAttribute(at(Uint8Array, 'col', n * 4), 4, true)); geo.setAttribute('aLook', new THREE.BufferAttribute(at(Uint8Array, 'look', n * 4), 4, true)); geo.setIndex(new THREE.BufferAttribute(at(Uint32Array, 'idx', e.tris * 3), 1));
    out[g] = { geo, lo: new THREE.Vector3(...e.lo), size: new THREE.Vector3(...e.hi).sub(new THREE.Vector3(...e.lo)) };
  }
  return out;
}
