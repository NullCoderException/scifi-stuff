// The Funeral of a Ship. Seven rooms, seven switches, and the boats outside.
import * as THREE from 'three';
import { V3, materials, LampShadow, clamp, lerp, smooth } from './gl.js';
import { Room, Mirror, sharedUniforms } from './room.js';
import { Post } from './post.js';
import { stage } from './stage.js';
import { Path } from './walk.js';
import { Dust, Leaves, Fleet, rnd } from './bits.js';
import { Sound } from './sound.js';
const $ = s => document.querySelector(s), Q = new URLSearchParams(location.search), body = document.body, web = p => V3(p[0], p[2], -p[1]), wait = s => new Promise(r => timers.push({ t: now + s, r }));
const touch = matchMedia('(pointer:coarse)').matches, small = Q.has('small') || (touch && Math.min(screen.width, screen.height) < 900), calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
let now = 0, timers = [], story, times = {}, shared, hull, skiff, lampRoom, cur = null, mode = 'title', auto = false, paused = false, taken = new Set(), scale = 1, level = small ? 2 : 0;
// How much work a frame is. A machine starts where its first pictures say it belongs, and moves down quickly when frames run late.
//               scale, samples, reflection (part of the picture's size), a new lamp shadow every n frames, error allowed far away (pixels), half-size light
const LEVELS = [[1.5, 4, .5, 2, 1.2, 0], [1.25, 4, .5, 2, 1.4, 1], [1.05, 4, .5, 2, 1.6, 1], [.9, 2, .4, 3, 2, 1], [.75, 2, .35, 3, 2.4, 1], [.62, 2, .3, 4, 3, 1], [.5, 2, .25, 4, 3.5, 1]], L_ = i => LEVELS[level][i];
const cv = $('#view'), R = new THREE.WebGLRenderer({ canvas: cv, antialias: false, depth: false, powerPreference: 'high-performance', preserveDrawingBuffer: Q.has('shot') }); R.outputColorSpace = THREE.LinearSRGBColorSpace; R.toneMapping = THREE.NoToneMapping; R.info.autoReset = false; R.debug.checkShaderErrors = Q.has('shot');
const post = new Post(R, { samples: small ? 2 : 4 }), mirror = new Mirror(), shadow = new LampShadow(small ? 384 : 768), cam = new THREE.PerspectiveCamera(70, 1, .05, 4000), snd = new Sound();
const me = { x: 0, y: 0, z: 0, s: 0, yaw: 0, pitch: 0, vx: 0, vy: 0, bob: 0, looked: -9, as: 0 }, hand = { on: false, k: 0, p: V3(), v: V3(), sway: new THREE.Vector2() };
function size(k0 = L_(0)) { if (typeof k0 !== 'number') k0 = L_(0); scale = k0; const w = innerWidth, h = innerHeight, k = Math.min(scale, 2560 / Math.max(w, h)), W = Math.round(w * k), H = Math.round(h * k); R.setPixelRatio(1); R.setSize(W, H, false); post.size(W, H); post.msaa(small ? 2 : L_(1)); mirror.size(W, H, L_(2)); cam.aspect = w / h; shared?.uRes.value.set(W, H); }
addEventListener('resize', size);

// ---------------------------------------------------------------- speech
const talk = { q: [], line: null, end: 0 };
const lineUrl = (r, k) => `assets/voice/${r}_${k}.mp3`;
function say(room, key, text, o = {}) { if (!text) return; const l = { room, key, text, ...o }; if (o.now && talk.line && !talk.line.keep) stopTalk(); if (o.now) talk.q.unshift(l); else talk.q.push(l); if (snd.on) snd.load(lineUrl(room, key)); }
function stopTalk() { snd.hush(); talk.line = null; talk.q = talk.q.filter(l => l.keep); $('#say').classList.remove('on'); }
const cues = l => times[`${l.room}_${l.key}`] || (() => { let t = 0; return l.text.match(/[^.?!]+[.?!]+["”]?\s*/g).map(s => { const a = t; t += .9 + s.split(' ').length * .30; return [a, t - .25, s.trim()]; }); })();
function speak() {
  const el = $('#say'); if (!talk.line && talk.q.length && now > talk.end + .55) { const l = talk.line = talk.q.shift(); l.cues = cues(l); l.t0 = now + .05; l.dur = l.cues.at(-1)[1]; l.i = -1; snd.say(lineUrl(l.room, l.key)).then(d => { if (d && talk.line === l) { l.t0 = now + .05; l.dur = d; } }); }
  const l = talk.line; if (!l) return; const t = now - l.t0; let i = -1; l.cues.forEach((c, k) => { if (t >= c[0] - .05) i = k; }); if (i !== l.i && i >= 0) { l.i = i; el.textContent = l.cues[i][2]; el.classList.add('on'); }
  if (t > l.dur + .35) { talk.line = null; talk.end = now; el.classList.remove('on'); l.done?.(); }
}

// ---------------------------------------------------------------- things to look at
let spots = [];
function addSpot(o) { const b = document.createElement('button'); b.className = 'spot' + (o.sw ? ' switch' : ''); b.innerHTML = '<i></i><span></span>'; b.lastChild.textContent = o.label; b.tabIndex = -1; b.onclick = () => { b.blur(); use(o); }; $('#spots').append(b); o.el = b; o.w = web(o.pos); spots.push(o); return o; }
function clearSpots() { spots.forEach(s => s.el.remove()); spots = []; }
function use(o) { if (!o.live || o.off) return; if (o.sw) return throwSwitch(); snd.tick_(); if (o.act) o.act(); o.used = true; o.el.classList.add('done'); if (o.text) { me.face = { w: o.w, t: now }; say(cur.key, o.id, o.text, { now: true, look: true }); } if (o.paper) { cur.read = true; paper(story.docket); } if (o.id === 'coat') setTimeout(() => paper('H.\n\nFOUND 1073, ROW SCHOOL, BEHIND THE RADIATOR.\n\nKEEP FOR COLLECTION.'), 900); }
function paper(t) { const p = $('#paper'); p.firstChild.textContent = t; p.hidden = false; document.exitPointerLock?.(); p.lastElementChild.focus(); }
$('#paper button').onclick = () => { $('#paper').hidden = true; cv.focus(); };
const tmp = V3();
function layout() {
  let best = null; const W = innerWidth, H = innerHeight; for (const o of spots) {
    tmp.copy(o.w); const d = tmp.distanceTo(cam.position); tmp.project(cam); const front = tmp.z < 1, x = (tmp.x * .5 + .5) * W, y = (.5 - tmp.y * .5) * H, inn = x > 8 && x < W - 8 && y > 8 && y < H - 8;
    o.live = !o.off && mode === 'walk' && front && d < o.range && inn && (!o.when || o.when()); o.el.classList.toggle('on', o.live); o.el.tabIndex = o.live ? 0 : -1; o.el.classList.remove('near'); if (!o.live) continue; o.el.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translateY(-50%)`; const a = Math.hypot(x - W / 2, y - H / 2) / H; if (a < .30 && (!best || a < best.a)) best = { o, a };
  } spots.near = best?.o; best?.o.el.classList.add('near'); }

// ---------------------------------------------------------------- rooms
const base = 'assets/', DATA = k => story.rooms.find(r => r.key === k);
async function load(k, o = {}) { return Room.load(k, base, R, shared, { small: small || !!L_(5), ...o }); }
let warming = 0;
/** fetches the next room's files ahead of time, one after another and at low priority, so this room stays smooth */
async function warm(k) { if (!k || Q.has('shot')) return; const me_ = ++warming, get = f => fetch(`${base}${k}/${f}`, { priority: 'low' }); try { const j = await get('room.json').then(r => r.json()); for (const f of ['geo.png', ...Object.keys(j.maps).map(m => `${m}${small || L_(5) ? '.s' : ''}.webp`)]) { if (me_ !== warming) return; await get(f).then(r => r.blob()); } } catch { /* it will be fetched when it is needed */ } }
async function enter(k) {
  const d = DATA(k), i = story.rooms.indexOf(d); if (cur) { clearSpots(); cur.room.dispose(); cur = null; } talk.q = talk.q.filter(l => l.keep);
  const room = await load(k); const S = stage(room, post, shared), P = new Path(room.info.meta.path, k === 'bridge' || k === 'cupboard'); cur = { key: k, i, d, room, S, P, done: 0, flip: 0, state: 'walk', said: 0, t: 0, ymode: !P.open };
  const a = P.at(0), b = P.at(Math.min(3, P.len)); Object.assign(me, { x: a[0], y: a[1], z: a[2], s: 0, as: 0, yaw: Math.atan2(b[0] - a[0], b[1] - a[1]), pitch: 0, vx: 0, vy: 0, face: null });
  cur.gate = swS(k, P, d.switch.pos);
  for (const l of d.looks) { const o = addSpot({ ...l }); if (l.take === 'pear') o.act = () => { o.off = true; taken.add('pear'); hidePart('pear'); }; if (l.take === 'coat') o.act = () => { taken.add('coat'); hidePart('coat'); }; if (l.take === 'mop') o.act = () => { cur.mop = now; }; if (l.take) o.off = false; if (taken.has(l.take) && l.take !== 'mop') { hidePart(l.take); o.off = true; } }
  cur.sw = addSpot({ sw: true, label: d.switch.do, pos: d.switch.pos, range: k === 'cupboard' ? 1.6 : 3.4, when: () => cur.state === 'walk' && (hand.on || k !== 'hall') && (k !== 'cupboard' || cur.read) });
  if (k === 'hall' && !hand.on) { const L = room.info.meta.bench || [1.9, 37.92, .49]; cur.lampAt = web(L); addSpot({ id: 'lamp', label: 'Take the lamp', pos: [L[0], L[1], L[2] + .2], range: 14, act() { this.off = true; hand.on = true; hand.k = 0; hint(''); } }); }
  if (S.dust) { const u = new Dust(shared, small ? 600 : 1500); room.scene.add(u.mesh); cur.dust = u; } if (S.leaves) { const u = new Leaves(shared, room, small ? 160 : 460); room.scene.add(u.mesh); cur.leaves = u; }
  if (S.boats) windowBoats(room); snd.room(k); snd.lose(i); warm(story.rooms[i + 1]?.key); S.set(0, now);
}
const swS = (k, P, p) => k === 'bridge' ? 14.6 : k === 'cupboard' ? P.len - .02 : P.near(p[0], p[1], 0, 1e9) && (() => { let b = [1e9, 0]; for (let s = 0; s < P.len; s += .1) { const q = P.at(s), d = Math.hypot(q[0] - p[0], q[1] - p[1]); if (d < b[0]) b = [d, s]; } return b[1] - .55; })();
const hidePart = n => { const p = cur.room.parts['P' + n]; if (p) p.visible = false; };
const SPAN = [[-205, -132], [-132, -64], [-64, -4], [-4, 52], [52, 104], [104, 163], [163, 215]];
const VIEW = [[[-215, -92, 10], [-128, 0, 6], 50], [[-150, -66, 34], [-84, 0, 2], 55], [[-70, -86, 46], [-22, 0, 4], 52], [[-46, -74, -34], [30, 0, 4], 55], [[40, -92, 22], [86, 0, 2], 50], [[190, -78, 30], [128, 0, 4], 52]];
/** outside for a moment: one more part of the ship goes dark while the next room is made ready */
async function between(i) {
  mode = 'between'; $('#stick').classList.remove('on'); const next = story.rooms[i + 1]; await fade(0, 1.1); outside.view = VIEW[i]; outside.t0 = now + .3; outside.S.span = SPAN[i]; outside.S.enter(); outside.on = true; snd.room('outside'); snap = 2; hintOff(); fade(1, 1.6); setTimeout(() => { for (let q = 0; q < 26; q++) setTimeout(() => snd.relay(.35), 400 + q * 150 * (1 + Math.random() * .4)); }, 900);
  const old = cur; cur = null; clearSpots(); await wait(1.5); old.room.dispose(); const job = enterHeld(next.key); await wait(6.6); await job; await fade(0, 1); outside.on = false; cur.S.enter(); snap = 2; begin();
}
let snap = 0; async function enterHeld(k) { const o = outside.on; await enter(k); if (o) outside.S.enter(); }
async function begin() { mode = 'walk'; const c = cur; fade(1, 1.8); const w = $('#where'); w.textContent = c.d.title; w.classList.add('on'); if (touch && !auto) $('#stick').classList.add('on'); await wait(2.6); w.classList.remove('on'); if (cur !== c) return; say(c.key, 'arrive', c.d.arrive, { main: true }); if (c.key === 'hall') hint(auto ? '' : touch ? 'Drag to look. The ring walks you.' : 'Drag to look, or press L to lock the pointer. W A S D or the arrows walk you.', 14); }
async function throwSwitch() {
  const c = cur; if (c.state !== 'walk') return; stopTalk(); c.state = 'flip'; c.sw.off = true; me.face = { w: c.sw.w, t: now, hold: 3 }; c.flipT = now; c.flipLen = { cistern: 4.2, hall: .7, orchard: .6, bridge: 1.1, cupboard: 1.0 }[c.key] || .35; if (c.key === 'cistern') for (let q = 0; q < 8; q++) setTimeout(() => snd.burst(700 + Math.random() * 300, 6, .10, .28), q * 520);
  await wait(c.flipLen); snd.clunk(); if (c.key === 'cupboard') return finish(); await wait(.45); c.state = 'dying'; c.dieT = now; snd.lose(c.i + 1); const n = c.S.len; for (let q = 0; q < n * 3; q++) setTimeout(() => snd.relay(1 - .6 * q / (n * 3)), (q / 3 + Math.random() * .2) * 1000);
  await wait(n * .86); if (cur !== c) return; say(c.key, 'after', c.d.switch.after, { keep: true, main: true, done: () => { c.free = true; } }); c.free = true; if (!auto) hint(c.key === 'bridge' ? 'The small door on the right is open.' : 'Go on through.', 9);
}
// ---------------------------------------------------------------- the end
const outside = { on: false, sky: 0 };
async function finish() {
  const c = cur; c.dead = true; mode = 'end'; clearSpots(); snd.lose(7); post.mOut.uniforms.uFade.value = 0; fadeV = 0; hand.on = false; await wait(1.2); snd.air?.gain.setTargetAtTime(0, snd.ctx.currentTime, .8); await wait(5); c.room.dispose(); cur = null; await endScene();
}
async function endScene() {
  mode = 'end'; await ready.skiff; outside.S.span = [230, 230]; outside.S.enter(); outside.on = true; outside.end = now; outside.view = null; outside.S.skyBox.set(V3(.16, -.34, -.93).normalize(), .74, V3(-.30, .62, -.72), { spin: 3.0, town: 1 }); outside.room.k[0] = .10; outside.room.k[1] = .26; snd.room('skiff'); me.yaw = 0; me.pitch = .06; snap = 2; if (skiff.parts.Pfolded) skiff.parts.Pfolded.visible = taken.has('coat'); fleet(); fade(1, 5); await wait(5); snd.finale(); hint(touch ? 'Drag to look around.' : 'Drag to look around.', 7); await wait(76); $('#card p').textContent = story.end; $('#card').classList.add('on'); await wait(9); $('#card').classList.add('more');
}
$('#again').onclick = () => location.reload();
let near = [];
const ownLamp = (m, p, c) => new THREE.RawShaderMaterial({ glslVersion: m.glslVersion, vertexShader: m.vertexShader, fragmentShader: m.fragmentShader, defines: m.defines, side: m.side, uniforms: { ...m.uniforms, uLampP: { value: p }, uLampC: { value: c }, uShadowOn: { value: 0 } } });
const PATHOUT = t => { const u = clamp(t / 74), e = u * u * (3 - 2 * u); return [-150 + 46 * e, -17.1 - 150 * (.03 * u + .97 * e), 0 + 16 * e]; };
function fleet() {
  if (outside.fleet) return; const pts = [], end = PATHOUT(74); for (let i = 0; i < (small ? 2600 : 7000); i++) { const x = -20 + (rnd() + rnd() * .7 - .85) * 330, y = -24 - Math.pow(rnd(), .8) * 170, z = (rnd() + rnd() + rnd() - 1.5) * 62 + 4; pts.push([x, z, -y, 5 + Math.hypot((x + 150) / 7.2, (y + 20) / 9, z / 12) + rnd() * 1.6]); }
  void end; outside.fleet = new Fleet(pts, { size: .11, sun: V3(.34, .32, .29) }); outside.room.scene.add(outside.fleet.mesh); outside.fleet.mesh.renderOrder = 70;
  { const L = web(skiff.info.meta.lamp); L.y += .22; skiff.parts.Pfolded?.traverse(q => { if (q.isMesh) q.material = ownLamp(q.material, L, V3(1, .6, .3).multiplyScalar(1.1)); }); }
  const far = skiff.parts.Pfar; far.visible = false; const lamps = []; near = []; for (let i = 0; i < 46; i++) { const a = -2.5 + 5 * rnd(), r = 13 + 85 * Math.pow(rnd(), 1.3), o = far.clone(); o.visible = true; const p = V3(Math.sin(a) * r, (rnd() - .5) * r * .34 - .4, -Math.cos(a) * r); if (Math.abs(p.x) < 3.4) p.x += Math.sign(p.x || 1) * 5; const lp = V3(p.x, p.y + .75, p.z), lc = V3(); o.traverse(q => { if (q.isMesh) { q.material = ownLamp(q.material, lp, lc); } }); o.position.copy(p); o.rotation.set((rnd() - .5) * .1, Math.PI * (rnd() < .6 ? 0 : rnd() * 2) + (rnd() - .5) * .5, (rnd() - .5) * .14); skiff.scene.add(o); near.push({ o, p, h: rnd(), lc, at: 5 + r * .11 }); lamps.push([p.x, p.y + .75, p.z, 5 + r * .11 + rnd() * .8]); }
  outside.lamps = new Fleet(lamps, { size: .42, sun: V3(0, 0, 0) }); skiff.scene.add(outside.lamps.mesh);
}
function windowBoats(room) {
  const pts = [], c = web([0, 0, 1.5]); for (let i = 0; i < (small ? 1800 : 4200); i++) { const a = -1.15 + 2.3 * rnd(), r = 260 + 5200 * Math.pow(rnd(), 1.3), z = (rnd() - .42) * r * .46; pts.push([c.x + Math.sin(a) * r, z, c.z - Math.cos(a) * r - 12, 1e9]); }
  const f = new Fleet(pts, { size: 3.4, sun: V3(.30, .27, .22) }); room.scene.add(f.mesh); f.mesh.renderOrder = 55; cur.fleet = f; ready.skiff.then(() => { if (cur?.room !== room) return; const far = skiff.parts.Pfar; for (let i = 0; i < 34; i++) { const o = far.clone(); o.visible = true; const a = -1.1 + 2.2 * rnd(), r = 24 + 120 * rnd(); o.position.set(Math.sin(a) * r, (rnd() - .45) * r * .32 + 1, -12 - Math.cos(a) * r); o.rotation.set((rnd() - .5) * .16, rnd() * 6.28, (rnd() - .5) * .2); const lp = V3(-12, 8, 9).add(o.position), lc = V3(1, .90, .74).multiplyScalar(520); o.traverse(q => { q.userData.noShadow = true; if (q.isMesh) q.material = ownLamp(q.material, lp, lc); }); room.scene.add(o); } far.visible = false; });
}
// ---------------------------------------------------------------- input
const keys = new Set(), stick = { x: 0, y: 0 }; let drag = null, moved = 0;
addEventListener('keydown', e => { if (e.metaKey || e.ctrlKey || e.altKey) return; const k = e.key.toLowerCase(); if (!$('#paper').hidden) { if (k === 'escape') $('#paper button').click(); return; } if (/^arrow|^[wasd ]$/.test(k) && mode !== 'title') { if (k === ' ' && document.activeElement?.tagName === 'BUTTON') return; e.preventDefault(); } keys.add(k); if (e.repeat || mode === 'title') return; if ((k === 'e' || k === ' ' || (k === 'enter' && document.activeElement === cv)) && spots.near) use(spots.near); if (k === 'l') document.pointerLockElement ? document.exitPointerLock() : cv.requestPointerLock?.(); if (k === 'm') setSound(); if (k === 'f') { meter = !meter; $('#rate').textContent = ''; } if (/^arrow|^[wasd]$/.test(k) && auto) setAuto(false); });
addEventListener('keyup', e => keys.delete(e.key.toLowerCase())); addEventListener('blur', () => keys.clear());
const turn = (dx, dy, k) => { me.yaw += dx * k; me.pitch = clamp(me.pitch - dy * k, -1.25, 1.25); me.looked = now; me.face = null; };
cv.addEventListener('pointerdown', e => { cv.focus(); if (document.pointerLockElement) { if (spots.near) use(spots.near); return; } drag = { id: e.pointerId, x: e.clientX, y: e.clientY }; moved = 0; cv.setPointerCapture(e.pointerId); });
cv.addEventListener('pointermove', e => { if (document.pointerLockElement) return turn(e.movementX, e.movementY, .0021); if (!drag || drag.id !== e.pointerId) return; turn(-(e.clientX - drag.x), -(e.clientY - drag.y), touch ? .0055 : .0036); moved += Math.abs(e.clientX - drag.x) + Math.abs(e.clientY - drag.y); drag.x = e.clientX; drag.y = e.clientY; });
const up = () => drag = null; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); document.addEventListener('pointerlockchange', () => body.classList.toggle('locked', !!document.pointerLockElement));
{ const s = $('#stick'), k = s.firstElementChild; let id = null; const mv = e => { const r = s.getBoundingClientRect(); let x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1; const l = Math.max(1, Math.hypot(x, y)); x /= l; y /= l; stick.x = x; stick.y = -y; k.style.transform = `translate(${x * 34}px,${y * 34}px)`; }; s.onpointerdown = e => { id = e.pointerId; s.setPointerCapture(id); mv(e); }; s.onpointermove = e => e.pointerId === id && mv(e); s.onpointerup = s.onpointercancel = () => { id = null; stick.x = stick.y = 0; k.style.transform = ''; }; }
function setAuto(v) { auto = v; const b = $('#bLead'); b.setAttribute('aria-pressed', v); b.textContent = v ? 'The ship is leading' : 'Let the ship lead'; $('#stick').classList.toggle('on', touch && !v && mode === 'walk'); if (v && cur) { me.as = me.s; } if (v) hint(''); }
$('#bLead').onclick = e => { setAuto(!auto); e.currentTarget.blur(); }; function setSound() { snd.mute(!snd.muted); const b = $('#bSound'); b.textContent = snd.muted ? 'Sound off' : 'Sound on'; b.setAttribute('aria-pressed', !snd.muted); } $('#bSound').onclick = e => { setSound(); e.currentTarget.blur(); };
$('#bRooms').onclick = () => { const r = $('#rooms'); r.hidden = !r.hidden; $('#bRooms').setAttribute('aria-expanded', !r.hidden); };
let hintT = 0; function hint(t, s = 6) { const h = $('#hint'); if (!t) { h.classList.remove('on'); return; } h.textContent = t; h.classList.add('on'); hintT = now + s; } const hintOff = () => $('#hint').classList.remove('on');
let fadeV = 0, fadeTo = 0, fadeK = 1, fadeR = null; function fade(v, s) { fadeR?.(); fadeTo = v; fadeK = 1 / s; return new Promise(r => fadeR = r); }
let jump = 0; async function goTo(k) { const j = ++jump; timers = []; stopTalk(); talk.q = []; $('#rooms').hidden = true; await fade(0, .5); if (j !== jump) return; outside.on = false; if (k !== 'hall') hand.on = true, hand.k = 1; await enter(k); if (j !== jump) return; snap = 2; begin(); }

// ---------------------------------------------------------------- the frame
function walk(dt) {
  const c = cur; if (!c) return; const k = keys, f = (k.has('w') || k.has('arrowup') ? 1 : 0) - (k.has('s') || k.has('arrowdown') ? 1 : 0) + stick.y, r = (k.has('d') || k.has('arrowright') ? 1 : 0) - (k.has('a') || k.has('arrowleft') ? 1 : 0) + stick.x; let sp = (k.has('shift') ? 4.6 : 2.3) * (c.key === 'cupboard' ? .5 : c.key === 'bridge' ? .75 : 1), max = c.free ? c.P.len : c.key === 'bridge' ? c.P.s[5] : c.gate + (c.key === 'cupboard' ? .02 : .5), tx = 0, ty = 0;
  const talking = talk.line?.main || talk.q.some(l => l.main);
  if (auto) {
    const look = talk.line?.look, stop = c.free ? c.P.len : c.gate; let v = look || !$('#paper').hidden ? 0 : 1.75 * (c.key === 'cupboard' ? .35 : c.key === 'bridge' ? .5 : c.key === 'stacks' ? .45 : 1); const nx = c.d.walks[c.said]; if (nx && talking && pos(c, me.as) > nx.at - 3) v = 0; if (c.key === 'hall' && !hand.on && c.P.at(me.as)[1] > 37.5) { const l = spots.find(o => o.id === 'lamp'); if (l && !talking) { l.off = false; l.act(); } v = 0; } if (c.state === 'flip' || (c.state === 'dying' && !c.free)) v = 0;
    me.v = lerp(me.v || 0, v, 1 - Math.exp(-dt * 2)); me.as = Math.min(stop, me.as + me.v * dt); const p = c.P.at(me.as); tx = (p[0] - me.x); ty = (p[1] - me.y); const d = Math.hypot(tx, ty), m = Math.min(1, 3.2 * dt / Math.max(d, 1e-4)); c.P.move(me, tx * m, ty * m, Math.max(max, me.as)); if (!c.P.open) me.s = me.as; me.speed = me.v * (d > .001 ? 1 : 0);
    if (now - me.looked > 3.5 && !drag) { let a = c.P.at(Math.min(c.P.len, me.as + (c.key === 'cupboard' ? .5 : 5))), w = web([a[0], a[1], a[2] + 1.75]); if (me.face && now - me.face.t < (me.face.hold || 7)) w = me.face.w; else if (c.state === 'walk' && me.as > c.gate - 1.6) w = c.sw.w; else if (c.state === 'dying' && !c.free && c.key !== 'bridge') { const b = c.P.at(Math.max(0, me.as - 12)); w = web([b[0], b[1], b[2] + 3]); } aimAt(w, dt, 1.5); }
  } else {
    const l = Math.max(1, Math.hypot(f, r)), a = me.yaw; tx = (Math.sin(a) * f + Math.cos(a) * r) / l * sp; ty = (Math.cos(a) * f - Math.sin(a) * r) / l * sp; const q = 1 - Math.exp(-dt * 9); me.vx += (tx - me.vx) * q; me.vy += (ty - me.vy) * q; const x0 = me.x, y0 = me.y; c.P.move(me, me.vx * dt, me.vy * dt, max); me.speed = Math.hypot(me.x - x0, me.y - y0) / Math.max(dt, 1e-3); if (me.face && !drag && now - me.face.t < 1.1) aimAt(me.face.w, dt, 4);
  }
  if (c.key === 'hall' && !hand.on && me.y > 40.5) { const l = spots.find(o => o.id === 'lamp'); l?.act(); if (l) l.off = true; }
  const b0 = Math.floor(me.bob); me.bob += me.speed * dt / .78; if (Math.floor(me.bob) !== b0) snd.step(c.key === 'street' && me.z > 1 ? 'stone' : c.d.surface, Math.floor(me.bob) % 2 ? 1 : -1);
  // the story, by where you have got to
  const y = pos(c, me.s); while (c.said < c.d.walks.length && (c.far = Math.max(c.far || 0, y)) >= c.d.walks[c.said].at) { say(c.key, 'walk' + c.said, c.d.walks[c.said].text, { main: true }); c.said++; }
  const nearSw = Math.hypot(me.x - c.d.switch.pos[0], me.y - c.d.switch.pos[1]) < (c.key === 'cupboard' ? 1.0 : 5) && c.said >= c.d.walks.length && (c.key !== 'cupboard' || c.read); if (c.key === 'cupboard' && !c.read && c.said > 0 && !talking) { if (auto) { c.wait = (c.wait || 0) + dt; if (c.wait > 1.5) { const o = spots.find(q => q.id === 'docket'); o.live = true; use(o); wait(36).then(() => { const p = $('#paper'); if (auto && !p.hidden && p.firstChild.textContent === story.docket) p.lastElementChild.click(); }); } } else if (!c.told) { c.told = true; hint('There is a paper pinned to the wall.', 20); } } if (nearSw && $('#paper').hidden && !c.before && c.state === 'walk') { c.before = true; say(c.key, 'before', c.d.switch.before, { main: true, done: () => cur === c && c.state === 'walk' && hint(touch ? 'Touch the switch when you are ready.' : 'Click the switch when you are ready.', 12) }); }
  if (c.free && !c.left && me.s > c.P.len - (c.key === 'bridge' ? .35 : .8)) { c.left = true; between(c.i); }
}
const pos = (c, s) => c.ymode ? c.P.at(s)[1] : s;
function aimAt(w, dt, k) { const d = w.clone().sub(cam.position), y = Math.atan2(d.x, -d.z), p = Math.atan2(d.y, Math.hypot(d.x, d.z)), q = 1 - Math.exp(-dt * k); let e = (y - me.yaw) % (Math.PI * 2); if (e > Math.PI) e -= Math.PI * 2; if (e < -Math.PI) e += Math.PI * 2; me.yaw += e * q; me.pitch += (p - me.pitch) * q; }
const gl = R.getContext(), off = V3(), HAND = V3(.40, -.43, -.78);
function lampTo(dt) {
  if (!lampRoom || !cur) return false; const g = lampRoom.scene; const c = cur; hand.k = clamp(hand.k + (hand.on ? dt / 1.1 : 0)); const e = smooth(0, 1, hand.k), b = me.bob * Math.PI, amp = calm ? .3 : 1; off.copy(HAND); off.x = .326 * Math.min(2.1, innerWidth / innerHeight); if (c.key === 'cupboard') off.set(innerWidth < innerHeight ? .13 : .26, -.22, -.36); if (innerWidth < innerHeight) off.x = .15; off.x += Math.sin(b) * .010 * amp; off.y += Math.abs(Math.cos(b)) * .012 * amp + Math.sin(now * 1.3) * .003; off.applyQuaternion(cam.quaternion).add(cam.position); if (hand.k < 1 && c.lampAt) off.lerpVectors(c.lampAt, off, e); else if (!hand.on) return false;
  g.position.copy(off); g.rotation.set(Math.sin(b) * .05 * amp * e, me.yaw * -e + .5, Math.cos(b * .5) * .04 * amp * e); g.scale.setScalar(c.key === 'cupboard' ? .62 : 1); g.updateMatrixWorld(true); return true;
}
const drawLamp = () => { gl.depthRange(0, .04); R.render(lampRoom.scene, cam); gl.depthRange(0, 1); };
const HEAVY = +Q.get('heavy') || 1;   // for testing: draw every picture this many times, to play a slower machine
let tick = 0, last = 0; const clear = () => { R.setRenderTarget(post.main); R.setClearColor(0, 1); R.clear(); };
function frame(t) {
  requestAnimationFrame(frame); if (Q.has('shot') && !window.live) return; const ms = t - last || 16, dt = Math.min(.1, ms / 1000); last = t; step(dt); for (let i = 1; i < HEAVY; i++) step(1e-6); adapt(ms); if (meter) rate(ms);
}
let meter = false, rateT = 0, rateN = 0;
/** F shows the frame rate, for finding out what a slow machine is doing */
function rate(ms) { rateT += ms; rateN++; if (rateT < 1000) return; $('#rate').textContent = `${Math.round(rateN * 1000 / rateT)} frames a second, ${post.w} × ${post.h}, level ${level} of ${LEVELS.length - 1}`; rateT = rateN = 0; }
const pace = { a: [], wall: 0, hold: 2500, up: 0, wait: 20, cap: 1, best: 0, climbed: -1e9 };
/** real milliseconds between frames, not story time: story time runs slow when frames do */
function adapt(ms) {
  if (document.hidden || Q.has('shot') || mode === 'between' || ms > 1500) { pace.a.length = 0; return; } const P = pace; P.wall += ms; if (P.wall < P.hold) return; P.a.push(ms); P.sum = (P.sum || 0) + ms; if (P.a.length < 8 || P.sum < 700) return;
  const a = P.a.sort((x, y) => x - y), n = Math.max(6, a.length - 2), avg = a.slice(0, n).reduce((x, y) => x + y) / n; P.a = []; P.sum = 0; const late = 19.6 * P.cap, last = LEVELS.length - 1, to = l => { level = clamp(l, 0, last); size(); P.hold = P.wall + 350; if (L_(5)) cur?.room.shrink(); };
  if (avg > late) { if (P.wall - P.climbed < 20000) P.wait = Math.min(600, P.wait * 3); P.up = P.wall + P.wait * 1000; if (level === last) return;
    if (P.from === undefined) { P.from = level; P.was = avg; } else if (P.cap === 1 && level - P.from > 1 && avg > 31 && avg < 35 && P.was < 35) { P.cap = 2; const b = P.from; P.from = undefined; return to(b); }   // a browser saving power shows 30 frames a second whatever we do: give the picture back
    to(level + (avg > 45 * P.cap ? 3 : avg > 27 * P.cap ? 2 : 1)); }
  else { P.from = undefined; if (avg < 17.7 * P.cap && level > P.best && P.wall > P.up) { P.climbed = P.wall; P.up = P.wall + 8000; to(level - 1); } }
}
/** times the title picture on this machine, to choose where to start */
function measure() { const g = R.getContext(), p = new Uint8Array(4); let best = 1e9; for (let i = 0; i < 14; i++) { const t = performance.now(); step(1e-4); R.setRenderTarget(null); g.readPixels(0, 0, 1, 1, g.RGBA, g.UNSIGNED_BYTE, p); best = Math.min(best, performance.now() - t); } return best; }
function step(dt) {
  now += dt; tick++; if (fadeV !== fadeTo) { fadeV = fadeTo > fadeV ? Math.min(fadeTo, fadeV + dt * fadeK) : Math.max(fadeTo, fadeV - dt * fadeK); } if (fadeV === fadeTo && fadeR) { const r = fadeR; fadeR = null; r(); } post.mOut.uniforms.uFade.value = smooth(0, 1, fadeV);
  const due = timers.filter(x => x.t <= now); timers = timers.filter(x => x.t > now); due.forEach(x => x.r()); if (hintT && now > hintT) { hintT = 0; hintOff(); } speak(); body.classList.toggle('still', now - me.looked > 5 && mode !== 'title' && !touch);
  if (!shared) return; shared.uTime.value = now; R.info.reset();
  if (outside.on && outside.room) return drawOutside(dt); if (!cur || cur.dead) { clear(); post.run(cam, dt, now, {}); return; }
  if (mode === 'walk') walk(dt); const c = cur, S = c.S, bob = calm ? 0 : .012 * Math.abs(Math.sin(me.bob * Math.PI)); cam.near = .05; cam.far = 4000; cam.fov = innerWidth < innerHeight ? 82 : 68; cam.position.set(me.x, me.z + 1.64 - bob, -me.y); cam.rotation.set(me.pitch, -me.yaw, 0, 'YXZ'); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  if (c.state === 'flip') c.flip = smooth(0, 1, (now - c.flipT) / c.flipLen); if (c.state === 'dying') { c.flip = 1; c.done = clamp((now - c.dieT) / S.len); } S.set(c.done, now); S.flip(c.flip); if (c.mop && c.room.parts.Pmop) { const e = smooth(0, 1.4, now - c.mop); c.room.parts.Pmop.position.y = (c.room.parts.Pmop.userData.y ??= c.room.parts.Pmop.position.y) + .14 * e; }
  const px = 2 * Math.tan(cam.fov * Math.PI / 360) / post.h; const lamp = lampTo(dt); shared.uEye.value.copy(cam.position); const fl = 1 + .05 * Math.sin(now * 9.1) + .03 * Math.sin(now * 23.7); if (lamp) { if (tick % L_(3) === 0 || snap) shared.uLampP.value.set(0, .125, 0).applyMatrix4(lampRoom.scene.matrixWorld); const k = S.lamp * lerp(.5, 1, c.done) * fl * (hand.on || c.key === 'hall' ? 1 : 0); shared.uLampC.value.set(1, .60, .27).multiplyScalar(k); shared.uShadowOn.value = 1; if (tick % L_(3) === 0 || snap) c.room.detail(shared.uLampP.value, .006), shadow.render(R, c.room.scene, shared.uLampP.value); } else { shared.uLampC.value.setScalar(0); shared.uShadowOn.value = 0; }
  if (c.dust) { c.dust.u.uPx.value = post.h; c.dust.u.uAmb.value.set(.030, .024, .016).multiplyScalar(S.dust * (1 - c.done)); } if (c.fleet) { c.fleet.u.uTime.value = now; c.fleet.u.uPx.value = post.h; } if (c.key === 'cistern' && Math.random() < dt * .5) snd.drip();
  if (S.floor !== undefined) { if (c.key === 'street' && me.z > 1) { shared.uReflOn.value.x = 0; } else { shared.uReflOn.value.x = c.key === 'cistern' ? 0 : 1; } if (shared.uReflOn.value.x || S.wet) { c.room.detail(cam.position, L_(4) * 2 / L_(2) / 1.2 * px); mirror.render(R, c.room.scene, cam, S.floor, shared); } } c.room.detail(cam.position, L_(4) * px); clear(); R.render(c.room.scene, cam); if (lamp) { Object.assign(shared.uReflOn.value, { x: 0 }); const lc = shared.uLampC.value.clone(); shared.uLampC.value.multiplyScalar(.10); shared.uShadowOn.value = 0; R.autoClear = false; drawLamp(); shared.uLampC.value.copy(lc); }
  layout(); post.run(cam, dt, now, { shafts: S.shafts && post.mShaft.uniforms.uMode.value > .5, snap: snap > 0 }); if (snap) snap--;
}
R.autoClear = false;
function drawOutside(dt) {
  const O = outside, S = O.S; O.S.set(O.view ? smooth(0, 1, (now - O.t0 - .8) / 5) : 1, now); cam.near = .05; cam.far = 4000; shared.uLampC.value.setScalar(0); shared.uShadowOn.value = 0; shared.uReflOn.value.x = 0;
  if (O.end === undefined) { const [a, b, f] = O.view || (innerWidth < innerHeight ? TALL : TITLE), t = now - (O.t0 || 0), p = web(a), q = web(b); p.lerp(q, .010 * Math.min(t, 14)); p.x += t * .45; cam.fov = innerWidth < innerHeight ? f * 1.35 : f; cam.position.copy(p); cam.lookAt(q); if (!O.view) S.set(0); if (O.sky !== O.view) { O.sky = O.view; O.view ? S.skyBox.set(...S.sky0) : S.skyBox.set(web([.78, .40, -.50]).normalize(), .50, web([-.75, .20, .55]), { spin: 2.4, town: 1, bright: .7 }); } }
  else { const t = now - O.end, p = PATHOUT(t); cam.fov = innerWidth < innerHeight ? 84 : 66; cam.position.copy(web(p)); const a = Math.sin(now * .5) * .008, b = Math.sin(now * .37) * .010; cam.rotation.set(me.pitch + a, -me.yaw, b, 'YXZ'); if (O.fleet) { O.fleet.u.uT.value = t; O.fleet.u.uTime.value = now; O.fleet.u.uPx.value = post.h; } }
  cam.updateProjectionMatrix(); cam.updateMatrixWorld(); shared.uEye.value.copy(cam.position); O.room.detail(cam.position, L_(4) * 2 * Math.tan(cam.fov * Math.PI / 360) / post.h); clear(); R.render(O.room.scene, cam);
  if (O.end !== undefined) { const t = now - O.end; R.clearDepth(); cam.position.set(0, .98, .35); cam.updateMatrixWorld(); shared.uEye.value.copy(cam.position); const L = web(skiff.info.meta.lamp); skiff.k[1] = 1 + .06 * Math.sin(now * 9); O.lamps.u.uT.value = t; O.lamps.u.uTime.value = now; O.lamps.u.uPx.value = post.h; near.forEach(({ o, p, h, lc, at }) => { lc.set(1, .58, .26).multiplyScalar(5 * smooth(at, at + 1.2, t)); o.position.y = p.y + .12 * Math.sin(now * .6 + h * 40); o.rotation.z = .04 * Math.sin(now * .5 + h * 30); }); shared.uLampP.value.copy(L).add(V3(0, .125, 0)); R.render(skiff.scene, cam);
    lampRoom.scene.position.copy(L); lampRoom.scene.rotation.set(0, .6, 0); lampRoom.scene.updateMatrixWorld(true); R.render(lampRoom.scene, cam); }
  post.run(cam, dt, now, { snap: snap > 0 }); if (snap) snap--;
}
const TALL = [[-285, -190, 40], [-70, 0, -78], 50];
const TITLE = [[-262, -108, 14], [-166, 22, 6], 58];

// ---------------------------------------------------------------- start
const ready = {}; let got = 0; const tickLoad = () => { got++; };
const START = m => m < 6.2 ? 0 : m < 10 ? 1 : m < 15 ? 2 : m < 22 ? 3 : 4;
async function boot() {
  size(); story = await fetch('src/story.json').then(r => r.json()); times = await fetch('assets/voice/times.json').then(r => r.ok ? r.json() : {}).catch(() => ({})); const mats = await materials(R, base + 'mat/', small, tickLoad); shared = sharedUniforms(mats, shadow); size();
  outside.room = await load('outside'); outside.S = stage(outside.room, post, shared); outside.on = true; outside.t0 = now; outside.S.span = [-230, -230]; snap = 3; lampRoom = await load('props', { three: true }); lampRoom.scene.children.slice().forEach(o => { if (o.geometry && o.geometry.boundingBox.min.y < -.3) lampRoom.scene.remove(o); }); if (lampRoom.parts.Pglass) lampRoom.parts.Pglass.visible = false; fade(1, 3); if (!small && !Q.has('shot')) { const m = measure(); level = pace.best = Q.has('level') ? +Q.get('level') : START(m); console.info(`title ${m.toFixed(1)} ms, level ${level}`); size(); snap = 3; } requestAnimationFrame(frame);
  $('#rooms').append(...story.rooms.map(r => { const b = document.createElement('button'); b.textContent = r.title; b.onclick = () => goTo(r.key); return b; })); ready.skiff = load('skiff').then(r => { skiff = r; if (r.parts.Pfar) r.parts.Pfar.visible = false; return r; }); warm('hall');
  for (const b of ['#walk', '#lead']) { $(b).disabled = false; $(b).onclick = () => start(b === '#lead'); } $('#load').textContent = ''; window.booted = true; if (Q.has('shot') || Q.has('peek')) hooks();
}
async function start(a) { snd.start(); setAuto(a); $('#title').classList.add('gone'); body.classList.add('playing'); cv.focus(); await fade(0, 1.4); outside.on = false; await enter(Q.get('room') || 'hall'); snap = 2; begin(); }
function hooks() { Object.defineProperty(window, 'cur', { get: () => cur }); Object.assign(window, { mirror, shadow, cam_: cam, me, hand, talk, outside, now0: () => now, snd, R, post, step, use, goTo, enter, begin, endScene, start, setAuto, throwSwitch, spotsList: () => spots, taken, setScale(s) { size(s); }, setLevel(l) { level = l; size(); if (L_(5)) cur?.room.shrink(); }, measure, pace: Object.assign(pace, { lvl: () => level }), adapt, run(n, dt = 1 / 30) { for (let i = 0; i < n; i++) step(dt); }, state: () => ({ mode, key: cur?.key, st: cur?.state, s: +me.s.toFixed(1), y: +me.y.toFixed(1), len: cur?.P.len, line: talk.line?.key, q: talk.q.map(l => l.key), fade: fadeV, now: +now.toFixed(1), draws: R.info.render.calls, tris: R.info.render.triangles, near: spots.near?.label }) }); }
boot().catch(e => { $('#load').textContent = 'The ship would not open here. It needs a browser with WebGL 2. ' + e.message; console.error(e); });
