import { load } from './load.js';
import * as THREE from 'three';
import { G, C, RING_CENTER, RING_R, smooth, lerp, windowed, LY } from './world.js';
import { loadTerrain, buildRing, buildSky, buildNeighbours } from './ring.js';
import { buildHouse, bakeShadow, lamp } from './house.js';
import { loadCabin, lookAround } from './cabin.js';
import { loadTrees } from './trees.js';
import { buildBackdrop, loadShip, loadNebula, buildShip, buildSwarm, buildHole, buildMail, buildGalaxy } from './space.js';
import { viewAt, place, S_MIN, S_MAX } from './path.js';
import { Post } from './post.js';
import { Score } from './audio.js';
import { STOPS, VOICES, LANDMARKS, FILLINGS, BURN_DAYS, sayDistance, sayTime } from './story.js';

const $ = id => document.getElementById(id), Q = new URLSearchParams(location.search);
const phone = matchMedia('(pointer:coarse)').matches && Math.min(innerWidth, innerHeight) < 820, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const STILL = Q.has('still'), quality = +(Q.get('q') || (phone ? 0.55 : 1));
const nf = new Intl.NumberFormat('en-US');

// ------------------------------------------------------------------ memory
const KEY = 'one-slow-thought';
let mem = { filledAt: 0, count: FILLINGS }; try { mem = { ...mem, ...JSON.parse(localStorage.getItem(KEY) || '{}') }; } catch { /* private window */ }
const keep = () => { try { localStorage.setItem(KEY, JSON.stringify(mem)); } catch { /* fine */ } };
const oilNow = () => mem.filledAt ? Math.max(0, 1 - (Date.now() - mem.filledAt) / 864e5 / BURN_DAYS) : 0.07;
const flameFor = oil => 0.30 + 0.70 * smooth(0.0, 0.35, oil);

// ------------------------------------------------------------------ build
let renderer, post, layers = [], house, near, ringGroup, ringOrder, sky, hood, ship, cube;
const cam = new THREE.PerspectiveCamera(50, 1, 0.1, 1000), pos = new THREE.Vector3(), quat = new THREE.Quaternion(), rel = new THREE.Vector3();
const st = { s: 1.36, v: 0, goal: 1.36, mode: 'title', t: 0, yaw: 0, pitch: 0, yawT: 0, pitchT: 0, black: 0, wave: -1, stop: 0, held: 0, asked: false, done: false, rush: 0, flame: 0.75, labels: 1 };
G.uDpr = { value: 1 };

const pause = () => new Promise(r => STILL ? r() : setTimeout(r, 0));
async function build() {
  const say = (t, k) => { $('loadword').textContent = t; $('loadbar').style.transform = `scaleX(${k})`; };
  renderer = new THREE.WebGLRenderer({ reversedDepthBuffer: !Q.has('plaindepth'), canvas: $('view'), antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: STILL });
  renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.toneMapping = THREE.NoToneMapping; renderer.autoClear = false; renderer.sortObjects = true;
  post = new Post(renderer, phone ? 2 : 4);
  const tick = setInterval(() => say('Fetching the valley, the house and the ship', load.part * 0.4), 120);
  try { await Promise.all([loadTerrain(renderer), loadCabin(renderer), loadTrees(renderer), loadShip(), loadNebula()]); } finally { clearInterval(tick); }
  say('Building the valley', 0.4); await pause();
  const it = buildRing(phone ? 0.62 : Math.min(1, quality)); let r; while (!(r = it.next()).done) { say('Building the valley', 0.4 + r.value * 0.15); await pause(); }
  near = new THREE.Scene(); ringGroup = r.value.mesh; ringOrder = r.value.order; ringGroup.renderOrder = .5;      // after the house and the trees, which hide a lot of it
  near.add(ringGroup);
  say('Building the house', 0.56); await pause();
  house = buildHouse(quality); near.add(house.group); bakeShadow(renderer, house.casters);
  hood = buildNeighbours(); hood.points.renderOrder = 1; hood.spire.renderOrder = 0; near.add(hood.points, hood.spire); lookAround(renderer, near, [...house.veil, hood.points], G); sky = new THREE.Scene(); sky.add(buildSky());
  say('Placing the stars', 0.64); await pause();
  const back = buildBackdrop(quality), cr = new THREE.WebGLCubeRenderTarget(phone ? 512 : 1024, { type: THREE.HalfFloatType }), cc = new THREE.CubeCamera(0.1, 10, cr); cc.update(renderer, back.scene); cube = cr.texture;
  say('Building the archive', 0.70); await pause(); const hole = buildHole(cube);
  say('Building the swarm', 0.76); await pause(); const swarm = buildSwarm(quality); ship = buildShip(quality);
  ship.origin.copy(place(7.35, 0.30, 0.17, 0.19)); { const q = new THREE.Quaternion(), p = new THREE.Vector3(); viewAt(7.35, p, q); ship.ship.quaternion.copy(q).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0.66, -0.58, 0.16))); }
  say('Placing the nearest stars', 0.82); await pause(); const mail = buildMail(quality); mail.nebula.position.copy(place(17.55, 0.34, -0.02, 1.62).divideScalar(LY));
  say('Building the galaxy', 0.90); await pause(); const gal = buildGalaxy(renderer, quality); gal.setAnswer(place(21.02, -0.62, 0.62, 9).normalize().multiplyScalar(2600));
  layers = { back, gal, mail, hole, swarm, ship };
  // go everywhere once, very small, so that nothing has to compile mid-journey
  makeLabels(); makeRuler(); resize(96, 60, 1);
  for (const [i, q] of STOPS.entries()) { say('Checking every stop', 0.93 + i * 0.007); await pause(); st.s = q.s; st.rush = 0; draw(); }
  st.s = 1.36; draw(); resize(); say('', 1);
}

// ------------------------------------------------------------------ draw
let W = 0, HH = 0, scale = 1;
function resize(w = innerWidth, h = innerHeight, dpr = null) {
  const cap = phone ? 1.1e6 : 3.0e6; let d = dpr ?? Math.min(devicePixelRatio || 1, 2); if (dpr === null) d = Math.min(d, Math.sqrt(cap / (w * h))) * scale;
  W = Math.max(2, Math.round(w * d)); HH = Math.max(2, Math.round(h * d)); renderer.setPixelRatio(1); renderer.setSize(W, HH, false); post.size(W, HH); cam.aspect = w / h; G.uDpr.value = Math.max(1, HH / 1000); st.w = w; st.h = h; drawRuler();
}
const EXPOSURE = [[-0.1, 1.05], [0.6, 1.25], [1.36, 2.5], [3.5, 2.5], [5, 2.3], [7.3, 2.1], [8.6, 1.45], [9.8, 1.25], [11, 1.1], [11.7, 0.95], [12.8, 1.1], [13.6, 1.0], [14.6, 1.5], [15.7, 1.7], [17.5, 1.35], [18.7, 1.0], [19.6, .55], [21, 1.25], [22, 1.3]];
const curve = (T, s) => { let i = 0; while (i < T.length - 2 && s > T[i + 1][0]) i++; return lerp(T[i][1], T[i + 1][1], smooth(T[i][0], T[i + 1][0], s)); };
const fade = (L, o) => L.scene.traverse(m => { if (m.material?.uniforms?.uFade) m.material.uniforms.uFade.value = o; });

function aim() {
  const fov = viewAt(st.s, pos, quat, cam.aspect, st.yaw, st.pitch); const d = 10 ** st.s;
  if (d < 4 && !calm) { pos.y += Math.sin(st.t * 0.7) * 0.004 * d; pos.z += Math.sin(st.t * 0.43) * 0.005 * d; }
  cam.fov = fov; cam.quaternion.copy(quat); G.uCam.value.copy(pos); G.uS.value = st.s; G.uPix.value = 2 * Math.tan(fov * Math.PI / 360) / HH;
}
function drawLayer(L) {
  const o = L.opacity(st.s); if (o <= 0.002) return;
  if (L.infinite) cam.position.set(0, 0, 0); else cam.position.copy(rel.copy(pos).sub(L.origin).divideScalar(L.unit));
  cam.near = L.near; cam.far = L.far; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); fade(L, o); L.update?.(cam, st.s, renderer); renderer.clearDepth(); renderer.render(L.scene, cam);
}
function draw() {
  aim(); G.uTime.value = st.t; G.uFlame.value = st.flame; G.uThought.value = st.wave; house.update();
  renderer.setRenderTarget(post.main); renderer.setClearColor(0x000000, 1); renderer.clear();
  const { back, gal, mail, hole, swarm, ship: sh } = layers;
  drawLayer(back); drawLayer(gal); drawLayer(mail);
  const holeInFront = pos.distanceTo(hole.origin) < pos.distanceTo(swarm.origin);
  if (holeInFront) { drawLayer(swarm); drawLayer(hole); } else { drawLayer(hole); drawLayer(swarm); }
  const d = 10 ** st.s;
  if (st.s < 5.6) { cam.position.copy(pos); cam.near = 0.1; cam.far = 10; cam.updateProjectionMatrix(); cam.updateMatrixWorld(); renderer.render(sky, cam); }
  if (st.s < 12.6) {
    cam.position.copy(pos); cam.near = Math.max(0.02, d * 0.004); cam.far = 2.4e10 + d * 4; G.uLogF.value = 1 / Math.log2(cam.far + 1); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
    house.group.visible = st.s < 4.4; hood.points.visible = hood.spire.visible = st.s < 6.3; ringOrder(pos); renderer.clearDepth(); renderer.render(near, cam);
  }
  drawLayer(sh);
  post.render({ exposure: curve(EXPOSURE, st.s) * (st.ex ?? 1), bloom: 0.075, time: st.t, rush: st.rush, black: st.black });
}

// ------------------------------------------------------------------ labels
let voices = [], rulerOn = false;
function makeLabels() {
  const box = $('voices');
  voices = VOICES().map(([a, b, p, name, line], i) => {
    const el = document.createElement('button'); el.className = 'voice'; el.innerHTML = '<i></i><b></b><span></span>'; el.children[1].textContent = name; el.children[2].textContent = line;
    el.onclick = () => { const o = el.classList.contains('open'); voices.forEach(v => v.el.classList.remove('open')); el.classList.toggle('open', !o); st.userOpen = performance.now(); }; el.tabIndex = -1; box.append(el);
    return { a, b, p: new THREE.Vector3(...p), el, i };
  });
}
let said = { top: 1e9, bottom: 0, left: 0, right: 0 };
const pv = new THREE.Vector3(), iq = new THREE.Quaternion();
function placeLabels() {
  const f = Math.tan(cam.fov * Math.PI / 360); iq.copy(quat).invert();
  for (const v of voices) {
    let o = windowed(st.s, v.a, v.b, 0.15) * st.labels;
    if (o > 0) { pv.copy(v.p).sub(pos).applyQuaternion(iq); const x = pv.x / (-pv.z * f * cam.aspect), y = pv.y / (-pv.z * f); if (pv.z >= 0 || Math.abs(x) > 0.96 || Math.abs(y) > 0.93) o = 0;
      else { const X = (x * .5 + .5) * st.w, Y = (.5 - y * .5) * st.h; if (Y > said.top - 18 && Y < said.bottom + 8 && X < said.right + 8 && X > said.left - 8) o = 0;      // never on top of what is being said
        v.el.style.transform = `translate(${X.toFixed(1)}px,${Y.toFixed(1)}px)`; v.el.classList.toggle('left', X > st.w - Math.min(330, st.w * .55)); v.el.classList.toggle('above', Y > st.h * 0.60); } }
    if (o !== v.o) { v.el.style.opacity = o; v.el.style.visibility = o > 0.02 ? 'visible' : 'hidden'; v.el.tabIndex = o > .5 ? 0 : -1; if (o < .02) v.el.classList.remove('open'); v.o = o; }
  }
}
let autoOpen = 0;
function cycleVoices(t) { // while drifting, let them speak in turn
  if (performance.now() - (st.userOpen || 0) < 9000) return; const live = voices.filter(v => v.o > 0.9); if (!live.length) return;
  const k = Math.floor((t - 2.6) / 3.6); if (t < 2.6 || k === autoOpen) return; autoOpen = k; voices.forEach(v => v.el.classList.remove('open')); if (k < live.length) live[k].el.classList.add('open');
}

// ------------------------------------------------------------------ the ruler of everything
const rTop = 0.06, rBot = 0.94, rs = s => (rBot - (s - S_MIN) / (S_MAX - S_MIN) * (rBot - rTop));
function makeRuler() {
  const r = $('ruler'); r.innerHTML = '<canvas></canvas>' + LANDMARKS.map(([s, n]) => `<span style="top:${rs(s) * 100}%">${n}</span>`).join('') + '<em></em><u></u>'; rulerOn = true;
  const go = e => { if (!free()) return; const b = r.getBoundingClientRect(), y = (e.clientY - b.top) / b.height; st.goal = Math.min(S_MAX, Math.max(S_MIN + .1, S_MIN + (rBot - y) / (rBot - rTop) * (S_MAX - S_MIN))); setDrift(false); };
  r.onpointerdown = e => { r.setPointerCapture(e.pointerId); go(e); r.onpointermove = go; }; r.onpointerup = r.onpointercancel = () => { r.onpointermove = null; };
}
function drawRuler() {
  if (!rulerOn) return; const c = $('ruler').firstChild, w = c.clientWidth, h = c.clientHeight, d = Math.min(2, devicePixelRatio || 1); c.width = w * d; c.height = h * d; const x = c.getContext('2d'); x.scale(d, d); x.strokeStyle = '#fff';
  for (let i = 0; i <= Math.floor(S_MAX) * 5; i++) { const s = i / 5, y = Math.round(rs(s) * h) + .5, m = i % 5 === 0, b = i % 15 === 0; x.globalAlpha = b ? .85 : m ? .5 : .2; x.beginPath(); x.moveTo(w, y); x.lineTo(w - (b ? 16 : m ? 10 : 5), y); x.stroke(); }
}
function lightOut() { return mem.filledAt ? (Date.now() - mem.filledAt) / 1000 * C : 0; }

// ------------------------------------------------------------------ story
let current = null, lineTimer = 0;
function speak(text, cls = '') { const n = $('line'); clearTimeout(lineTimer); n.classList.remove('on'); lineTimer = setTimeout(() => { n.textContent = text || ''; n.className = cls + (text ? ' on' : ''); }, STILL ? 0 : 420); }
function thoughtSoFar(k, q = '') { $('thought').innerHTML = k ? '<small>The thought so far</small><p></p>' : ''; if (k) { $('thought').lastChild.textContent = STOPS.slice(0, k + 1).filter(s => s.word).map(s => s.word).join(' ') + q; } $('thought').classList.toggle('on', !!k); }
const free = () => ['drift', 'manual'].includes(st.mode);
function setDrift(on) { if (!free()) return; st.mode = on ? 'drift' : 'manual'; $('drift').textContent = on ? 'Pause' : 'Drift'; if (on) { st.stop = STOPS.findIndex(q => q.s > st.s + 0.05); if (st.stop < 0) st.stop = STOPS.length - 1; st.held = 0; } }
let heard = -1;
function narrate() {
  let best = -1; STOPS.forEach((q, i) => { if (Math.abs(q.s - st.s) < 0.42) best = i; });
  if (best !== current) { current = best; speak(best >= 0 ? STOPS[best].text : ''); st.arrived = st.t; autoOpen = -1; if (best >= 0 && STOPS[best].word) score.wave(st.s); }
  let k = 0; STOPS.forEach((q, i) => { if (q.word && st.s > q.s - 0.35) k = i; }); if (k !== heard && !st.done) { heard = k; thoughtSoFar(k); }
}
// waits run on the piece's own clock, so a hidden tab pauses the story too
const waits = []; const wait = ms => new Promise(r => waits.push([st.t + ms / 1000, r]));
async function ask() {
  st.asked = true; st.mode = 'ask'; await wait(9500); speak(''); st.labels = 0; await wait(900); thoughtSoFar(0); await wait(700); document.body.classList.add('quiet'); speak('did I leave the light on?', 'big'); score.bell(293.66, .09); score.bell(440, .06, .5); await wait(3600); offer([['Go and see', dive]]);
}
function offer(list) { const b = $('offer'); b.innerHTML = ''; for (const [t, f] of list) { const e = document.createElement('button'); e.textContent = t; e.onclick = () => { b.classList.remove('on'); setTimeout(() => { b.innerHTML = ''; }, 500); f(); }; b.append(e); } b.classList.add('on'); }
function dive() { speak(''); st.mode = 'dive'; st.t0 = st.t; st.from = st.s; st.yawT = st.pitchT = 0; document.body.classList.add('quiet'); }
async function arrive() {
  st.mode = 'lamp'; document.body.classList.add('lampside'); const oil = oilNow(); await wait(1500); speak('It’s on.'); await wait(3400);
  if (mem.filledAt && oil > 0.02) { const days = Math.floor((Date.now() - mem.filledAt) / 864e5), next = new Date(mem.filledAt + BURN_DAYS * 864e5); speak(`${days < 1 ? 'You filled it today' : days === 1 ? 'You filled it yesterday' : `You filled it ${days} days ago`}. It’ll need filling again on ${next.toLocaleDateString('en-US', { day: 'numeric', month: 'long' })}.`); await wait(6500); return finish(); }
  speak('One filling of oil only lasts nine days, and I left a hundred thousand years ago.'); await wait(6200);
  speak(`Somebody’s filled this lamp ${nf.format(mem.count)} times and kept count on the walls.`); await wait(7200); speak('It’s almost out again.'); await wait(1300);
  st.mode = 'pour'; $('hold').classList.add('on');
}
let pressing = false, poured = 0;
async function filled() {
  st.mode = 'filled'; pressing = false; $('hold').classList.remove('on'); mem.filledAt = Date.now(); mem.count += 1; keep(); score.thanks(); st.wave = 0; st.sent = st.t; speak(nf.format(mem.count), 'count'); await wait(4200);
  speak('The light from this window takes thirty-two hours to reach the archive, and fifty thousand years to make it to the farthest part of me.'); await wait(8200); speak('Thank you. I’d been worrying about that lamp for a while.'); await wait(6000); finish();
}
function leave() { document.body.classList.remove('lampside'); speak(''); st.mode = 'manual'; st.goal = 1.36; st.labels = 1; current = null; setDrift(false); }
function finish() { st.done = true; document.body.classList.remove('quiet'); document.body.classList.add('visited'); offer([['Go back out', leave], ['Stay a while', () => { speak(''); wait(20000).then(() => offer([['Go back out', leave]])); }]]); }

// ------------------------------------------------------------------ the loop
const score = new Score();
const DIVE = calm ? 6 : 19;
function step(dt) {
  st.t += dt; const s0 = st.s; for (let i = waits.length - 1; i >= 0; i--) if (st.t >= waits[i][0]) waits.splice(i, 1)[0][1]();
  if (st.mode === 'title') { st.goal = 1.36; }
  if (st.mode === 'drift') { const q = STOPS[st.stop]; const left = q.s - st.s; if (Math.abs(left) < 0.015) { st.held += dt; cycleVoices(st.held); if (st.held > q.hold + 2.5 && st.stop < STOPS.length - 1) { st.stop++; st.held = 0; } } else { const v = 0.50 * Math.min(1, Math.abs(left) / 0.55 + 0.02); st.dv = lerp(st.dv || 0, v, 1 - Math.exp(-dt * 1.4)); st.s += Math.sign(left) * Math.min(Math.abs(left), st.dv * dt); } st.goal = st.s; }
  else if (st.mode === 'dive') { const u = Math.min(1, (st.t - st.t0) / DIVE), e = u < 0.16 ? 0 : (u - 0.16) / 0.84; const pull = 0.10 * Math.sin(Math.min(1, u / 0.16) * Math.PI); const k = 1 - Math.pow(1 - e, 2.5), ez = k * smooth(0, 0.22, e) + (1 - smooth(0, 0.22, e)) * e * e * 3; st.s = lerp(st.from, 0.0, Math.min(1, ez)) + pull; st.goal = st.s; if (u >= 1) { st.s = 0; arrive(); } }
  else if (free() || st.mode === 'title' || st.mode === 'ask') { st.s += (st.goal - st.s) * (1 - Math.exp(-dt * 3.2)); }
  st.v = lerp(st.v, (st.s - s0) / Math.max(dt, 1e-3), 0.3);
  st.rush = calm ? 0 : lerp(st.rush, smooth(0.8, 3.2, Math.abs(st.v)), 1 - Math.exp(-dt * 5));
  st.yaw += (st.yawT - st.yaw) * (1 - Math.exp(-dt * 5)); st.pitch += (st.pitchT - st.pitch) * (1 - Math.exp(-dt * 5)); if (st.mode === 'drift') { st.yawT *= Math.exp(-dt * .25); st.pitchT *= Math.exp(-dt * .25); }
  if (!st.asked && free() && st.s > 20.95) ask();

  // the lamp
  if (st.mode === 'pour') { const p = lamp.pour; p.value += ((pressing ? 1 : 0) - p.value) * (1 - Math.exp(-dt * 4)); if (p.value > .85) poured = Math.min(1, poured + dt / 5); lamp.oil.value = Math.max(oilNow(), poured); score.level = poured; $('hold').style.setProperty('--k', poured); if (poured >= 1) filled(); }
  else { lamp.pour.value *= Math.exp(-dt * 3); if (st.mode !== 'filled') lamp.oil.value = mem.filledAt ? Math.max(.03, oilNow()) : .07; }
  const target = st.mode === 'title' || !st.asked && !mem.filledAt ? 0.8 : flameFor(lamp.oil.value); const low = 1 - smooth(.35, .8, st.flame);
  st.f0 = lerp(st.f0 ?? target, target, 1 - Math.exp(-dt * 1.2)); st.flame = st.f0 * (1 + 0.05 * Math.sin(st.t * 7.1) * Math.sin(st.t * 3.3) + low * .22 * Math.sin(st.t * 11.) * Math.sin(st.t * 4.7) * Math.sin(st.t * 1.3));

  // thoughts, setting out from home
  const period = 9.5, run = 5.2; if (st.sent) { const u = (st.t - st.sent) / 4; st.wave = u < 1.3 ? u : -1; if (u > 1.3) st.sent = 0; } else if (st.s > 6) { const u = (st.t % period) / run; st.wave = u < 1.25 ? u : -1; } else st.wave = -1;
  st.black = Math.min(1, st.black + dt / 2.5);
  narrateMaybe(); score.update(dt, st.s, st.v, { flame: st.flame, pour: lamp.pour.value * (pressing ? 1 : .2), hush: st.mode === 'lamp' || st.mode === 'pour' ? .6 : 0 });
}
function narrateMaybe() { if (free()) narrate(); }
let hudT = 0;
function hud(now) {
  placeLabels(); if (now - hudT < 80) return; hudT = now; said = $('line').textContent ? $('line').getBoundingClientRect() : { top: 1e9, bottom: 0, left: 0, right: 0 }; const d = 10 ** st.s; const q = STOPS.reduce((a, b) => Math.abs(b.s - st.s) < Math.abs(a.s - st.s) ? b : a);
  $('where').textContent = st.s < .7 ? 'The lamp' : q.name; $('size').textContent = sayDistance(d) + ' from the lamp'; $('lag').textContent = `Light takes ${sayTime(d / C)}`;
  $('ruler').children[LANDMARKS.length + 1].style.top = rs(st.s) * 100 + '%'; const L = lightOut(), m = $('ruler').children[LANDMARKS.length + 2]; if (L > 1) { m.style.display = 'block'; m.style.top = rs(Math.min(S_MAX, Math.log10(L))) * 100 + '%'; m.title = 'Your light: ' + sayDistance(L) + ' out'; $('yours').textContent = 'Your light is ' + sayDistance(L) + ' out'; }
}
let last = 0, slow = 1 / 60, frames = 0, clean = 0, raised = -99, before = 1, lid = 1, lidAt = 0, lidS = 0;
function loop(now) {
  requestAnimationFrame(loop); const raw = (now - last) / 1000; last = now; if (raw <= 0) return; step(Math.min(raw, 0.05)); draw(); hud(now);
  // stay smooth: trade pixels for frames
  // A 60 Hz screen never shows a frame sooner than 16.7 ms, so keeping up counts as room to spare. When a raise turns out to
  // be too much, go straight back and hold there until the view has changed, so a still picture never pulses.
  const now_s = now / 1000; frames++; slow = lerp(slow, Math.min(raw, 0.05), 0.07);
  if (Math.abs(st.s - lidS) > 0.6 || now_s - lidAt > 25) lid = 1;
  const moving = Math.abs(st.v) > 0.04;
  if (frames > 30 && slow > 0.0225 && scale > 0.45) {
    if (now_s - raised < 4) { scale = lid = before; lidAt = now_s; lidS = st.s; raised = -99; } else scale = Math.max(0.45, scale * (slow > 0.030 ? 0.78 : 0.88));
    frames = 0; clean = 0; slow = 1 / 60; resize();
  } else if (slow < 0.0178) {
    clean += raw; if (clean > (moving ? 0.9 : 1.6) && scale < lid - 0.005) { before = scale; scale = Math.min(lid, scale * (moving ? 1.12 : 1.04)); raised = now_s; frames = 0; clean = 0; resize(); }
  } else clean = 0;
}

// ------------------------------------------------------------------ hands
function push(ds) { if (!free()) return; if (st.mode === 'drift') setDrift(false); st.goal = Math.min(S_MAX, Math.max(st.done || st.asked ? 0.1 : 0.55, st.goal + ds)); }
function wire() {
  addEventListener('resize', () => resize());
  addEventListener('wheel', e => { e.preventDefault(); push(Math.max(-90, Math.min(90, e.deltaY * (e.deltaMode ? 18 : 1))) * (e.ctrlKey ? .02 : 0.0022)); }, { passive: false });
  const v = $('view'), P = new Map(); let gap = 0;
  v.addEventListener('pointerdown', e => { v.setPointerCapture(e.pointerId); P.set(e.pointerId, [e.clientX, e.clientY]); gap = 0; voices.forEach(q => q.el.classList.remove('open')); });
  v.addEventListener('pointermove', e => { const p = P.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; P.set(e.pointerId, [e.clientX, e.clientY]);
    if (P.size === 2) { const [a, b] = [...P.values()], g = Math.hypot(a[0] - b[0], a[1] - b[1]); if (gap) push(Math.log10(gap / g) * 2.2); gap = g; return; }
    const lim = st.s < 1 ? 0.25 : st.s < 5 ? 0.9 : 3; st.yawT = Math.max(-lim, Math.min(lim, st.yawT - dx * 0.0032)); if (e.pointerType === 'touch') push(-dy * 0.0085); else st.pitchT = Math.max(-.5, Math.min(.6, st.pitchT + dy * 0.0028)); });
  for (const n of ['pointerup', 'pointercancel']) v.addEventListener(n, e => P.delete(e.pointerId));
  addEventListener('keydown', e => { if (e.target.tagName === 'BUTTON' && (e.key === ' ' || e.key === 'Enter')) return; if (e.key === 'ArrowUp' || e.key === 'ArrowRight' || e.key === 'PageUp') push(.35); else if (e.key === 'ArrowDown' || e.key === 'ArrowLeft' || e.key === 'PageDown') push(-.35); else if (e.key === ' ') { e.preventDefault(); if (st.mode === 'pour') pressing = true; else if (free()) setDrift(st.mode !== 'drift'); } else if (e.key === 'm') $('sound').click(); });
  addEventListener('keyup', e => { if (e.key === ' ' || e.key === 'Enter') pressing = false; });
  const h = $('hold'); h.addEventListener('pointerdown', e => { e.preventDefault(); h.setPointerCapture(e.pointerId); pressing = true; }); for (const n of ['pointerup', 'pointercancel', 'blur']) h.addEventListener(n, () => { pressing = false; }); h.addEventListener('contextmenu', e => e.preventDefault()); h.addEventListener('keydown', e => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); pressing = true; } });
  $('drift').onclick = () => setDrift(st.mode !== 'drift');
  $('sound').onclick = () => { score.mute(!score.muted); $('sound').textContent = score.muted ? 'Sound off' : 'Sound on'; };
  $('begin').onclick = () => { score.start(); document.body.classList.remove('title'); st.mode = 'drift'; st.stop = 0; st.held = -1; $('drift').textContent = 'Pause'; };
}

build().then(() => {
  document.body.classList.add('ready'); wire();
  if (mem.filledAt) $('again').textContent = `You filled the lamp ${sayTime((Date.now() - mem.filledAt) / 1000)} ago. Its light is ${sayDistance(lightOut())} out.`;
  if (STILL) {
    window.still = (o = {}) => { Object.assign(st, { black: 1, wave: -1, rush: 0, yaw: 0, pitch: 0, flame: .8, labels: 1 }, o); if ('oil' in o) lamp.oil.value = o.oil; if ('pour' in o) lamp.pour.value = o.pour; if (o.w) resize(o.w, o.h, o.dpr || 1); draw(); hudT = -1e9; hud(performance.now()); if (o.ui) { document.body.className = 'ready ' + (o.cls || ''); st.mode = 'manual'; current = null; heard = -1; narrate(); } renderer.getContext().finish(); return true; };
    window.bench = (s, n = 40) => { Object.assign(st, { s, black: 1 }); const gl = renderer.getContext(), px = new Uint8Array(4), go = () => { draw(); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); }; go(); go(); const t = performance.now(); for (let i = 0; i < n; i++) { st.t += .016; go(); } return (performance.now() - t) / n; };
    window.sim = async (sec, dt = 1 / 30) => { for (let i = 0; i < sec / dt; i++) { step(dt); await null; } return { s: +st.s.toFixed(3), mode: st.mode, line: $('line').textContent, flame: +st.flame.toFixed(2), oil: +lamp.oil.value.toFixed(2), rush: +st.rush.toFixed(2), wave: +st.wave.toFixed(2) }; };
    window.press = v => { pressing = v; }; window.st = st; window.isReady = true; return;
  }
  window.__ost = st; requestAnimationFrame(t => { last = t; loop(t); });
}).catch(e => { console.error(e); $('loadword').textContent = 'This needs WebGL 2, and something went wrong starting it: ' + e.message; });
