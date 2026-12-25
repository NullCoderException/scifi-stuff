import * as THREE from 'three';
import { COVER, CHAPTERS } from './chapters.js';
import { paperGrain, table, page, coverArt, blob } from './print.js';

const $ = id => document.getElementById(id), N = CHAPTERS.length, STILL = new URLSearchParams(location.search).has('still'), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const THICK = .009, H = .72, AXIS = new THREE.Vector3(0, 0, 1);       // the gutter runs along z, toward the reader
const lerp = (a, b, t) => a + (b - a) * t, clamp = x => Math.min(1, Math.max(0, x)), ease = t => t * t * (3 - 2 * t);

const renderer = new THREE.WebGLRenderer({ canvas: $('view'), antialias: true, powerPreference: 'high-performance' });
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.12; renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(32, 1, .1, 30); scene.background = new THREE.Color('#150d09'); scene.fog = new THREE.Fog('#150d09', 3.6, 7.5);

// ---------------------------------------------------------------- light: one lamp on the left, and a little of the room
const lamp = new THREE.SpotLight('#ffc98a', 46, 0, .62, .7, 2); lamp.position.set(-1.75, 2.25, 1.45); lamp.target.position.set(.05, .1, -.05); lamp.castShadow = true;
lamp.shadow.mapSize.set(4096, 4096); lamp.shadow.camera.near = 1.2; lamp.shadow.camera.far = 6; lamp.shadow.bias = -.0004; lamp.shadow.normalBias = .004; lamp.shadow.radius = 3; scene.add(lamp, lamp.target);
scene.add(new THREE.HemisphereLight('#9fb4e0', '#5a3420', .85));
const rim = new THREE.DirectionalLight('#8fb0ff', .55); rim.position.set(2.2, 1.6, -2); scene.add(rim);

// ---------------------------------------------------------------- materials
const grain = paperGrain(), made = new Map();
/** Card: a little light comes through from behind. */
function through(m, amount) {
  m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <lights_lambert_pars_fragment>', THREE.ShaderChunk.lights_lambert_pars_fragment.replace('float dotNL = saturate( dot( geometryNormal, directLight.direction ) );', `float facing = dot( geometryNormal, directLight.direction ); float dotNL = saturate( facing ) + ${amount.toFixed(2)} * saturate( - facing );`)); };
  m.customProgramCacheKey = () => 'through' + amount; return m;
}
function card(color, lit) {
  const key = color + lit; if (made.has(key)) return made.get(key);
  const face = through(new THREE.MeshLambertMaterial({ color, map: grain, bumpMap: grain, bumpScale: 1.2, emissive: color, emissiveIntensity: lit * 1.5 }), .32);
  const edge = new THREE.MeshLambertMaterial({ color: new THREE.Color(color).lerp(new THREE.Color('#fff4e0'), .42), emissive: color, emissiveIntensity: lit });
  made.set(key, [face, edge]); return made.get(key);
}
const flat = map => through(new THREE.MeshLambertMaterial({ map, bumpMap: grain, bumpScale: .8 }), .05);

// ---------------------------------------------------------------- the book
const book = new THREE.Group(), leaves = [], spreads = []; scene.add(book);
function sheetShape(rings) {
  const pts = r => { const o = []; for (let i = 0; i < r.length; i += 2) o.push(new THREE.Vector2(r[i] / 1e4, r[i + 1] / 1e4)); return o; };
  const s = new THREE.Shape(pts(rings[0])); s.holes = rings.slice(1).map(r => new THREE.Path(pts(r))); return s;
}
const glows = [];
function buildSpread(data) {
  const folds = data.folds.map(f => {
    const sides = ['L', 'R'].map(k => {
      const g = new THREE.Group(); g.matrixAutoUpdate = false;
      for (const s of f.sheets) {
        if (!s[k].length) continue;
        const m = new THREE.Mesh(new THREE.ExtrudeGeometry(s[k].map(sheetShape), { depth: .0042, bevelEnabled: false, curveSegments: 1 }), card(s.c, s.e)); m.position.z = s.z * .0062; m.position.x = (k === 'R' ? 1 : -1) * (m.position.z + .0042) * Math.tan(f.b); /* so the halves meet at the crease */ m.castShadow = m.receiveShadow = true; g.add(m);
      }
      if (f.lamp && (f.lamp[0] < 0) === (k === 'L')) { const m = blob(f.lamp[2] * 6); m.position.set(f.lamp[0], f.lamp[1], .035); g.add(m); glows.push(m); }
      book.add(g); return g;
    });
    return { ...f, sides };
  });
  return { folds };
}
function buildLeaves(data) {
  const art = coverArt(), cloth = new THREE.MeshLambertMaterial({ color: '#7c2a22', map: grain, bumpMap: grain, bumpScale: 3 });
  for (let i = 0; i <= N; i++) {
    const board = i === 0 || i === N, w = board ? 1.03 : 1, h = board ? H + .03 : H, g = new THREE.Group(); g.matrixAutoUpdate = false;
    const edge = board ? cloth : new THREE.MeshLambertMaterial({ color: '#e9dcc2', map: grain }), body = new THREE.Mesh(new THREE.BoxGeometry(w, THICK * (board ? 1.6 : 1), h * 2), edge); body.position.set(w / 2, board ? (i ? -THICK * .8 : THICK * .8) : 0, 0); body.castShadow = body.receiveShadow = true; g.add(body);
    // the side you see before it turns, and the side you see after
    const face = (map, up) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, H * 2), flat(map)); if (up) m.rotation.x = -Math.PI / 2; else m.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(new THREE.Vector3(-1, 0, 0), new THREE.Vector3(0, 0, -1), new THREE.Vector3(0, -1, 0))); m.position.set(.5, (up ? 1 : -1) * (THICK / 2 + .0006), 0); m.receiveShadow = true; return m; };
    if (i === 0) { const m = new THREE.Mesh(new THREE.PlaneGeometry(1.03, h * 2), new THREE.MeshStandardMaterial({ map: art.color, metalnessMap: art.metal, roughnessMap: art.metal, metalness: 1, roughness: 1, bumpMap: art.bump, bumpScale: 4, envMap: room, envMapIntensity: 1.1 })); m.rotation.x = -Math.PI / 2; m.position.set(.515, THICK * 1.6 + .0008, 0); m.receiveShadow = true; g.add(m); }
    else g.add(face(page(data[i - 1].right, 'right', i), true));
    if (i < N) g.add(face(page(data[i].left, 'left', i + 1), false));
    book.add(g); leaves.push(g);
  }
}
const X = new THREE.Vector3(), Y = new THREE.Vector3(), Z = new THREE.Vector3(), up = new THREE.Vector3(), out = new THREE.Vector3(), dir = (a, v) => v.set(Math.cos(a), Math.sin(a), 0);
let t = 0, goal = 0;
const angle = i => i < 0 ? Math.PI : i >= N ? 0 : Math.PI * ease(clamp(t - i));
function fold() {
  leaves.forEach((g, i) => {
    const a = angle(i), k = a / Math.PI, right = -(Math.max(0, i - t) + .5) * THICK, left = (Math.max(0, t - 1 - i) + .5) * THICK, n = lerp(right, left, k);
    dir(a, X); Y.set(-X.y, X.x, 0); g.matrix.makeBasis(X, Y, Z.set(0, 0, 1)).setPosition(Y.x * n, Y.y * n, 0);
  });
  // A V-fold, worked out properly: each half is stiff and square to its own base line, and the crease goes where both allow.
  spreads.forEach((s, i) => {
    const aR = angle(i + 1), aL = angle(i), half = (aL - aR) / 2, open = half > .012;
    for (const f of s.folds) {
      f.sides.forEach(g => { g.visible = open; }); if (!open) continue;
      const cb = Math.cos(f.b), sb = Math.sin(f.b), psi = Math.atan2(-Math.sign(sb) * cb * Math.cos(half), Math.abs(sb));
      dir((aL + aR) / 2, up).multiplyScalar(Math.cos(psi)).addScaledVector(AXIS, Math.sin(psi));
      f.sides.forEach((g, k) => { dir(k ? aR : aL, out).multiplyScalar(cb).addScaledVector(AXIS, sb); if (!k) out.negate(); Z.crossVectors(out, up).multiplyScalar(ease(clamp(half / .7))); /* the card squashes flat as the pages shut, so it can't poke through them */ g.matrix.makeBasis(out, up, Z).setPosition(0, .0012, f.g); });
    }
  });
}

// ---------------------------------------------------------------- the table
let room; { const c = document.createElement('canvas'); c.width = 64; c.height = 32; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, 32); g.addColorStop(0, '#6a5a50'); g.addColorStop(.5, '#2c1c14'); g.addColorStop(1, '#120a06'); x.fillStyle = g; x.fillRect(0, 0, 64, 32); x.fillStyle = '#ffe0a8'; x.fillRect(12, 5, 9, 8); x.fillStyle = '#7f9ad0'; x.fillRect(42, 8, 8, 7);
  const e = new THREE.CanvasTexture(c); e.mapping = THREE.EquirectangularReflectionMapping; e.colorSpace = THREE.SRGBColorSpace; const p = new THREE.PMREMGenerator(renderer); room = p.fromEquirectangular(e).texture; }
{ const w = table(), m = new THREE.Mesh(new THREE.PlaneGeometry(9, 9), new THREE.MeshStandardMaterial({ map: w.color, roughnessMap: w.rough, roughness: 1, bumpMap: w.rough, bumpScale: 2, envMap: room, envMapIntensity: .5 })); m.rotation.x = -Math.PI / 2; m.position.set(0, -THICK * (N + 2.2), -1); m.receiveShadow = true; scene.add(m); }

// ---------------------------------------------------------------- looking
const look = { x: 0, y: 0, tx: 0, ty: 0 };
function frame(time) {
  const w = innerWidth, h = innerHeight, asp = w / h, tall = asp < .9, shut = 1 - ease(clamp(t)), fov = 32 * Math.PI / 360;
  look.x += (look.tx - look.x) * .05; look.y += (look.ty - look.y) * .05;
  const wide = lerp(2.34, 1.6, shut), need = Math.max(wide / 2 / Math.tan(fov) / asp, lerp(3.72, 3.1, shut)), el = lerp(tall ? .60 : .46, .92, shut) + look.y * .07, az = look.x * .16;
  const cx = .5 * shut, cy = lerp(.27, 0, shut), cz = .05;
  cam.position.set(cx + Math.sin(az) * need * Math.cos(el), cy + Math.sin(el) * need, cz + Math.cos(az) * Math.cos(el) * need); cam.lookAt(cx, cy, cz);
  if (cam.aspect !== asp) { cam.aspect = asp; } cam.setViewOffset(w, h, 0, h * (tall ? .10 : .085), w, h); scene.fog.near = need + .5; scene.fog.far = need + 4.2; cam.updateProjectionMatrix();
  const f = calm ? 1 : 1 + .018 * Math.sin(time * 9.1) * Math.sin(time * 3.7) + .012 * Math.sin(time * 23); lamp.intensity = 46 * f; glows.forEach(m => { m.material.opacity = .62 * f; m.quaternion.setFromRotationMatrix(new THREE.Matrix4().extractRotation(m.parent.matrix).invert()).multiply(cam.quaternion); });
  fold(); renderer.render(scene, cam);
}
function resize() { const d = Math.min(devicePixelRatio || 1, 2, Math.sqrt(4.5e6 / (innerWidth * innerHeight))); renderer.setPixelRatio(d); renderer.setSize(innerWidth, innerHeight, false); }

// ---------------------------------------------------------------- turning
const list = $('list'), rows = [COVER, ...CHAPTERS].map((c, i) => { const li = document.createElement('li'), b = document.createElement('button'); b.textContent = i ? c.title : 'Cover'; b.dataset.n = i || '·'; b.setAttribute('aria-label', b.textContent); b.onclick = () => go(i); li.append(b); list.append(li); return b; });
let words = 0;
function tell(i) { $('page').classList.toggle('cover', !i);
  const c = i ? CHAPTERS[i - 1] : COVER; $('page').querySelector('h1').textContent = c.title; $('blurb').textContent = c.blurb; const act = $('act'); act.replaceChildren();
  if (!i) { const b = document.createElement('button'); b.textContent = 'Open the book'; b.onclick = () => go(1); act.append(b); }
  else if (c.link) { const a = document.createElement('a'); a.href = c.link; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Read this story'; const s = document.createElement('span'); s.textContent = c.note || ''; act.append(a, s); }
  else act.textContent = 'Still being made';
}
function go(i) {
  i = Math.max(0, Math.min(N, i)); if (i === goal) return; goal = i; rows.forEach((b, k) => b.setAttribute('aria-current', k === i)); $('back').disabled = !i; $('on').disabled = i === N;
  $('page').classList.add('turning'); clearTimeout(words); words = setTimeout(() => { tell(i); $('page').classList.remove('turning'); }, calm ? 0 : 420); if (calm) t = i;
  try { history.replaceState(null, '', i ? '#chapter-' + i : location.pathname + location.search); } catch { /* the address is only a convenience */ }
}
$('back').onclick = () => go(goal - 1); $('on').onclick = () => go(goal + 1);
addEventListener('keydown', e => { if (e.key === 'ArrowRight' || e.key === 'PageDown') go(goal + 1); else if (e.key === 'ArrowLeft' || e.key === 'PageUp') go(goal - 1); });
let from = null; const view = $('view');
view.addEventListener('pointerdown', e => { from = [e.clientX, e.clientY]; });
view.addEventListener('pointerup', e => { if (!from) return; const dx = e.clientX - from[0], dy = e.clientY - from[1]; from = null; if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) go(goal + (dx < 0 ? 1 : -1)); else if (Math.hypot(dx, dy) < 8) go(goal + (e.clientX < innerWidth / 2 && goal ? -1 : 1)); });
view.addEventListener('pointercancel', () => { from = null; });
addEventListener('pointermove', e => { if (calm || e.pointerType === 'touch') return; look.tx = e.clientX / innerWidth * 2 - 1; look.ty = 1 - e.clientY / innerHeight * 2; });
addEventListener('resize', resize);
const start = () => { const m = /^#chapter-(\d)$/.exec(location.hash); return m ? Math.min(N, +m[1]) : 0; };
addEventListener('hashchange', () => go(start()));

(async () => {
  const [data] = await Promise.all([fetch('paper.json').then(r => r.json()), Promise.race([document.fonts.load('60px Newsreader', 'Aa'), new Promise(r => setTimeout(r, 2500))]).catch(() => 0)]);
  buildLeaves(data); data.forEach(d => spreads.push(buildSpread(d))); resize(); tell(0); rows[0].setAttribute('aria-current', true); $('back').disabled = true;
  const first = start(); if (first) { go(first); t = first; }
  if (STILL) { window.still = o => { t = o.t; look.x = look.tx = o.x || 0; look.y = look.ty = o.y || 0; clearTimeout(words); tell(Math.round(t)); $('page').classList.remove('turning'); frame(0); }; window.isReady = true; return; }
  let last = performance.now();
  const loop = now => {
    const dt = Math.min(.05, (now - last) / 1000); last = now; const d = goal - t, v = dt * Math.max(.62, Math.min(2.4, Math.abs(d) * .8)); t = Math.abs(d) <= v ? goal : t + Math.sign(d) * v;
    frame(now / 1000); requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
})().catch(e => { console.error(e); $('blurb').textContent = 'The book needs WebGL 2, and something went wrong opening it: ' + e.message; });
