import * as THREE from 'three';
import { load } from './load.js';
import { LETTERS, LOG, WAIT, LAST, SUNDAYS, ROOMS, NOTES } from './story.js';
import { GAP, NOTICE, LATE, SUNDAYS_LEFT, landsOn } from './physics.js';
import { Cabin } from './cabin.js';
import { Sheet } from './sheet.js';
import { buildFarrow, history, weather, DECK } from './farrow.js';
import { buildHalt, DOOR } from './halt.js';
import { F } from './air.js';
import { Post } from './post.js';
import { Score } from './audio.js';

const $ = id => document.getElementById(id), body = document.body, Q = new URLSearchParams(location.search), STILL = Q.has('still');
const phone = matchMedia('(pointer:coarse)').matches && Math.min(innerWidth, innerHeight) < 820, calm = matchMedia('(prefers-reduced-motion:reduce)').matches;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, nf = new Intl.NumberFormat('en-US', { maximumFractionDigits: 0 });

/** The running order. A letter is read in a room; between his letters and her answers, Farrow gets older. */
const STEPS = [
  { letter: 'dov1', room: 'dov0', tunes: [{ who: 'dov' }] },
  { lapse: 0, day: [.30, .44], name: 'Farrow, the first three hundred years' },
  { letter: 'ines1', room: 'ines0', tunes: [{ who: 'dov', rate: 1 / 3, drop: 1, gain: .11 }, { who: 'ines', gain: .055 }] },
  { letter: 'dov2', room: 'dov1', tunes: [{ who: 'ines', rate: 1 / 3, drop: 1, gain: .085 }, { who: 'dov' }] },
  { lapse: 1, day: [.44, .545], name: 'Farrow, to year 3,007' },
  { letter: 'ines2', room: 'ines1', tunes: [{ who: 'dov', rate: 1 / 3, drop: 1, gain: .11 }, { who: 'ines', gain: .055 }] },
  { letter: 'dov3', room: 'dov2', tunes: [{ who: 'ines', rate: 1 / 3, drop: 1, gain: .085 }, { who: 'dov' }] },
  { lapse: 2, day: [.545, 1.055], name: 'Farrow, to year 27,365' },
  { letter: 'ines3', room: 'ines2', tunes: [{ who: 'dov', rate: 1 / 3, drop: 1, gain: .11 }, { who: 'ines', gain: .055 }] },
  { letter: 'dov4', room: 'dov3', tunes: [{ who: 'ines', rate: 1 / 3, drop: 1, gain: .085 }, { who: 'dov', rate: .82 }] },
  { lapse: 3, day: [.055, .47], name: 'Farrow, to year 40,000' },
  { letter: 'ines4', platform: true, tunes: [{ who: 'ines', gain: .055 }] },
  { storm: true, name: 'Sixty-six years of Sundays' },
  { door: true, room: 'dov4', name: 'Dov, half an hour from Farrow', tunes: [{ who: 'ines', gain: .06 }] },
  { arrive: true, name: 'The four thirty' },
];
const SPLIT = [0, 301, 3007, 27365, 40000];
const st = { step: -1, t: 0, mode: 'cabin', since: 0, lift: 0, liftT: 0, send: -1, push: 0, white: 0, black: 0, blackT: 1, soft: 0, softT: 0, look: false, year: 0, day: .3, lapse: 0, mail: -1, yaw: 0, pitch: 0, yawT: 0, pitchT: 0, cam: null, lean: [0, 0], leanT: [0, 0], flash: new THREE.Vector3(1, .62, .28), seen: 0, busy: false, note: 0, clock: 0, ice: 0 };
let far = 0; try { far = +localStorage.getItem('forty-thousand-years') || 0; } catch { /* private window */ }

let W = 1, H = 1, scale = 1, renderer, post, cabin, sheet, farrow, halt, outside; const score = new Score(), cam = new THREE.PerspectiveCamera(52, 1, 4, 80000), hand = new THREE.PerspectiveCamera(52, 1, .08, 4000);
renderer = new THREE.WebGLRenderer({ canvas: $('view'), antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance', preserveDrawingBuffer: STILL }); renderer.outputColorSpace = THREE.LinearSRGBColorSpace; renderer.autoClear = false; renderer.debug.checkShaderErrors = STILL;
post = new Post(renderer, phone ? 2 : 4); cabin = new Cabin(renderer, !phone && renderer.capabilities.maxTextureSize >= 4096); sheet = new Sheet(renderer);

function resize() {
  W = innerWidth; H = innerHeight; const dpr = Math.min(devicePixelRatio || 1, phone ? 1.75 : 2) * scale; renderer.setPixelRatio(dpr); renderer.setSize(W, H, false); const w = Math.round(W * dpr), h = Math.round(H * dpr); post.size(w, h); farrow?.size(w, h); hand.aspect = cam.aspect = W / H; hand.fov = cam.fov = W / H < .8 ? 66 : 52; cam.updateProjectionMatrix(); hand.updateProjectionMatrix();
}
const refit = () => { resize(); if (sheet.letter && (st.mode === 'cabin' || st.paper)) { const i = sheet.i; sheet.open(sheet.letter, W, H); if (i) sheet.show(Math.min(i, sheet.pages.length - 1)); sheet.finish(); buttons(); } else if (sheet.letter && st.mode === 'farrow') sheet.openNote(sheet.letter, W, H); };

// ------------------------------------------------------------------ building the outdoors, while somebody reads
async function goOutside() {
  farrow = await buildFarrow(renderer, phone ? .5 : 1); halt = await buildHalt(renderer, phone ? .5 : 1); resize();
  // draw everything once, very small, so nothing has to compile in the middle of a scene
  if (!STILL) { const keep = { ...st }; const dpr = renderer.getPixelRatio(); renderer.setPixelRatio(1); renderer.setSize(64, 40, false); post.size(64, 40); farrow.size(64, 40); st.mode = 'farrow'; st.white = 0; st.black = 0; halt.N.uDoor.value = 1; halt.berth(1); setYear(3007); render(0); Object.assign(st, keep); halt.N.uDoor.value = 0; halt.berth(0); renderer.setPixelRatio(dpr); resize(); render(0); }
}

function setYear(y) { st.year = y; history(y); st.ice = smooth(DECK - 5, DECK + 1.2, F.uIce.value); if (halt) { halt.bench.visible = y < 12300 || y > 18850; halt.lamps.visible = halt.bulbs.visible = y > 260 && (y < 12000 || y > 22600); halt.N.uLamps.value = halt.lamps.visible ? (.10 + .9 * F.uNight.value) : 0; halt.bulbs.glow.value = 1.5 + 12 * F.uNight.value; } }
/** Where the stationmaster is standing: a new place for each entry in the log. */
const POSTS = [[-2.35, -7.2, .3], [1.2, -8.4, -.6], [.35, -6.4, .8], [1.9, -5.0, -1.1], [-2.6, -5.6, .9], [.7, -10.5, .1], [2.2, -7.4, -.9]];

// ------------------------------------------------------------------ drawing
function render(dt) {
  const full = () => { renderer.setRenderTarget(post.main); renderer.setClearColor(0, 1); renderer.clear(); }; st.lean[0] += (st.leanT[0] - st.lean[0]) * Math.min(1, dt * 4); st.lean[1] += (st.leanT[1] - st.lean[1]) * Math.min(1, dt * 4); let film = 0, ex = 1, bl = .05;
  if (st.mode === 'cabin') {
    cabin.lean = st.lean; const wide = W >= 760; cabin.update(st.t, dt, W, H, { shift: (wide ? .19 : 0) * (body.classList.contains('title') ? 1 : smooth(0, 1, st.lift)), push: st.push, soft: st.soft * (wide ? .8 : 1) }); cabin.u.uGain.value = 1 - .30 * st.soft; full(); renderer.render(cabin.scene, cabin.cam); bl = .10 - .05 * st.soft + .25 * st.push;
  } else if (farrow) {
    st.yaw += (st.yawT - st.yaw) * Math.min(1, dt * 5); st.pitch += (st.pitchT - st.pitch) * Math.min(1, dt * 5); const c = st.cam || { x: .35, y: 1.66, z: .3, yaw: 0, pitch: .0 }, tall = W / H < .8; hand.position.set(c.x + st.lean[0] * .10 + .012 * Math.sin(st.t * .4), DECK + c.y + .010 * Math.sin(st.t * .6) - st.lean[1] * .04, c.z); hand.rotation.set(c.pitch + st.pitch, c.yaw + (tall ? (c.turn || 0) : 0) + st.yaw, 0, 'YXZ'); hand.updateMatrixWorld(); cam.position.copy(hand.position); cam.quaternion.copy(hand.quaternion); cam.updateMatrixWorld();
    F.uTime.value = st.t; F.uCam.value.copy(cam.position); weather(((st.day % 1) + 1) % 1, st.lapse, .45 + .06 * Math.sin(st.year * .013)); setYear(st.year); if (halt) { halt.post.day.value = st.mail; halt.post.here.value = st.mail > 0 ? 1 : 0; const w = Math.sin(st.t * 2.6); halt.broom.rotation.set(-.10, .25 * w, .34 * w * (1 - st.lapse * .7) * (st.sweep ?? 1)); }
    farrow.cast(); farrow.reflect(cam); if (halt) halt.cast(); full(); renderer.render(farrow.scene, cam); if (halt) { renderer.clearDepth(); renderer.render(halt.scene, hand); }
    film = 1; bl = .06 + .05 * F.uNight.value; ex = 1.02 + .55 * F.uNight.value;
  }
  if (st.lift > .002 || (st.mode === 'farrow' && st.note > 0)) { renderer.setRenderTarget(post.main); renderer.clearDepth(); renderer.render(sheet.scene, sheet.cam); }
  let white = st.white, flash = st.flash; if (st.mode === 'farrow' && st.ice > .001) { white = Math.max(white, .10 * st.ice); if (st.white < .05) flash = ICE; ex *= 1 - .93 * st.ice; }
  post.render({ ex, bl, time: st.t, black: 1 - st.black, film, white, flash }); renderer.setRenderTarget(null);
}
const ICE = new THREE.Vector3(.16, .48, .66);

// ------------------------------------------------------------------ the clock that runs everything
const waits = new Set(); let stepNo = 0;
/** Resolves after `s` seconds of story time. `each` hears how far along it is, 0 to 1. */
const over = (s, each) => { const no = stepNo; return new Promise((ok, stop) => waits.add({ s, t: 0, each, ok, stop, no })); };
let press = null; const pressed = () => { const no = stepNo; return new Promise((ok, stop) => { press = () => { press = null; no === stepNo ? ok() : stop(GONE); }; press.stop = () => stop(GONE); }); }; const GONE = Symbol('left');
function tick(dt) {
  st.t += dt; st.since += dt; const k = 1 - Math.exp(-dt * 3.2); st.lift += clamp(st.liftT - st.lift, -dt * 1.9, dt * 1.25); st.soft += (st.softT - st.soft) * k; st.black += clamp(st.blackT - st.black, -dt * .9, dt * 1.6);
  if (sheet.letter && sheet.written < 1 && st.lift > .7) sheet.written = Math.min(1, sheet.written + dt / sheet.time);
  for (const w of [...waits]) { if (w.no !== stepNo) { waits.delete(w); w.stop(GONE); continue; } w.t += dt; w.each?.(clamp(w.t / w.s), dt); if (w.t >= w.s) { waits.delete(w); w.ok(); } }
  if (st.mode === 'cabin' || st.paper) sheet.place(st.t, st.lift, Math.max(0, st.send), st.lean); else if (st.note > 0) { const n = F.uNight.value; sheet.u.uLight.value.set(lerp(.80, .20, n), lerp(.74, .155, n), lerp(.64, .105, n)); sheet.placeNote(st.t, st.note); }
  const out = st.mode === 'farrow'; score.update({ air: out ? .15 : 1, sea: out ? 1 - st.ice * .8 : 0, rush: out ? st.lapse : 0, paper: (st.mode === 'cabin' || st.paper) && st.lift > .7 && sheet.written < 1 && !st.look ? 1 : 0 }); if (st.clock) { const left = Math.max(0, st.clock - st.since); $('clock').textContent = `${Math.floor(left / 60)}:${String(Math.floor(left % 60)).padStart(2, '0')}`; if (!left) { st.clock = 0; press?.(); } }
}

// ------------------------------------------------------------------ things to look at
let things = [];
function putThings(room) {
  $('things').replaceChildren(); things = (ROOMS[room] || []).map(([at, name, text]) => { const d = document.createElement('div'), b = document.createElement('button'), p = document.createElement('p'), s = document.createElement('b'); d.className = 'thing'; b.setAttribute('aria-label', name); s.textContent = name; p.append(s, text); d.append(b, p); b.onclick = () => { const o = d.classList.contains('open'); things.forEach(q => q.d.classList.remove('open')); if (!o) { d.classList.add('open'); score.note(74, .03); } }; $('things').append(d); return { d, at }; });
}
function moveThings() { const on = st.mode === 'cabin' && st.look && st.lift < .15; $('things').classList.toggle('off', !on); if (!on) return; for (const { d, at } of things) { const p = cabin.project(at, W, H), ok = p && p[0] > 8 && p[0] < W - 8 && p[1] > 8 && p[1] < H - 8; d.style.visibility = ok ? 'visible' : 'hidden'; if (ok) { d.style.transform = `translate(${p[0].toFixed(1)}px,${p[1].toFixed(1)}px)`; d.classList.toggle('left', p[0] > W - 290); d.style.setProperty('--x', `${p[0].toFixed(1)}px`); } } }
function buttons() {
  const s = STEPS[st.step]; if (!s) return; const l = $('look'), n = $('next'), end = s.door ? 'Go to the door' : 'Mail it'; l.hidden = !s.room; l.textContent = !st.look ? 'Look around' : s.door ? 'Read her letter' : 'Pick up the letter'; n.hidden = (st.look && !s.door) || (s.lapse === undefined && !s.letter && !s.storm && !s.door); if (s.letter || s.door) n.textContent = sheet.last || st.look ? end : 'Turn over';
}
const foot = on => document.querySelector('footer').classList.toggle('on', on);
let logging = 0;
const log = (year, text) => { const el = $('log'), no = stepNo; clearTimeout(logging); el.classList.remove('on'); if (!text) return; logging = setTimeout(() => { if (no !== stepNo) return; el.querySelector('time').textContent = year; el.querySelector('p').textContent = text; el.classList.add('on'); }, STILL ? 0 : 260); };

// ------------------------------------------------------------------ steps
async function go(i) {
  $('year').style.visibility = ''; stepNo++; press?.stop?.(); press = null; for (const w of waits) w.stop(GONE); waits.clear(); st.step = i; st.since = 0; st.clock = 0; st.look = false; st.send = -1; st.push = 0; st.note = 0; st.paper = false; st.yawT = st.pitchT = 0; st.cam = null; st.sweep = 1; cabin.yaw = cabin.pitch = 0; foot(false); log(); $('clock').classList.remove('on'); $('note').classList.remove('on'); $('end').classList.remove('on'); $('end').hidden = true; $('index').hidden = true; body.classList.remove('storm', 'letter', 'farrow', 'platform');
  const s = STEPS[i]; far = Math.max(far, i); try { localStorage.setItem('forty-thousand-years', far); } catch { /* fine */ } listing();
  try { if (s.platform) await writing(s); else if (s.letter) await reading(s); else if (s.door) await waking(s); else if (s.lapse !== undefined) await ageing(s); else if (s.storm) await waiting(); else await arriving(); } catch (e) { if (e !== GONE) throw e; }
}
/** Turns the sheets of whatever letter is up, until the last one is done with. */
async function pages(leave = () => false) { for (;;) { await pressed(); if (leave()) return; if (st.look) continue; if (sheet.written < .98) { sheet.finish(); continue; } if (sheet.last) return; score.flick(); st.liftT = .0; await over(.45); sheet.show(sheet.i + 1); st.lift = .25; st.liftT = 1; buttons(); } }
async function reading(s) {
  const L = LETTERS[s.letter]; st.liftT = 0; st.softT = 0; st.lift = 0; await cabin.enter(s.room); const after = STEPS.slice(st.step + 1).find(q => q.room); if (after) cabin.load(after.room).catch(() => {}); Object.keys(cabin.cache).forEach(k => { if (k !== after?.room) cabin.drop(k); });
  st.mode = 'cabin'; putThings(s.room); const his = s.room.startsWith('dov'); $('view').setAttribute('aria-label', his ? 'Dov’s cabin on the Quarry Road' : 'Ines’s cabin on the Mill Road'); sheet.u.uLight.value.set(...(his ? [1.24, .98, .70] : [.94, 1.02, 1.10])); L.age = L.by === 'Dov' ? clamp((L.at - 20) / 60) : 0; const age = Math.floor((L.by === 'Dov' ? 34.1 : 31.4) + L.at); $('who').textContent = `${L.by}, ${age}`; $('when').textContent = L.when; sheet.open(L, W, H); $('read').textContent = `${L.by} to ${L.to}. ${L.when}. ${L.text}`;
  score.play(s.tunes); score.pad(his ? [38, 45, 54, 62] : [43, 50, 59, 66], .035); st.blackT = 0; st.white = Math.max(0, st.white); over(1.2, k => { st.white *= 1 - k; }).catch(() => {}); body.classList.add('letter'); await over(calm ? .6 : 2.4); st.liftT = 1; st.softT = 1; score.flick(); buttons(); await over(1); foot(true);
  await pages(); foot(false); score.play([]); body.classList.remove('letter');
  score.flick(); score.chord(his ? [62, 69, 74, 78] : [79, 74, 71, 67], .05, .12, 5); st.softT = 0;
  if (his) { st.flash.set(1, .62, .28); over(2.6, k => { st.push = k * k * (3 - 2 * k); st.white = smooth(.45, 1, k) ** 2; }).catch(() => {}); } await over(1.5, k => { st.send = k; }); st.liftT = st.lift = 0; if (!his) st.blackT = 1; await over(1.15); return go(st.step + 1);
}
async function outdoors() { if (!farrow || !halt) { $('note').textContent = 'Waiting for Farrow to load'; $('note').classList.add('on'); try { await outside; } finally { $('note').classList.remove('on'); } } st.lift = st.liftT = 0; st.mode = 'farrow'; $('things').classList.add('off'); body.classList.add('farrow'); $('view').setAttribute('aria-label', 'Farrow harbor, seen from the station platform'); halt.dov.visible = halt.lemon.visible = halt.ines.visible = false; halt.berth(0); halt.N.uDoor.value = 0; st.mail = -1; }
const stand = i => { const [x, z, r] = POSTS[i % POSTS.length]; halt.master.position.set(x, DECK, z); halt.master.rotation.y = r; };
async function ageing(s) {
  const no = stepNo; await outdoors(); if (no !== stepNo) throw GONE; const a = SPLIT[s.lapse], b = SPLIT[s.lapse + 1], list = LOG.filter(([y]) => (s.lapse === 0 ? y >= a : y > a) && y <= b), beat = 3.3, lead = s.lapse === 0 ? 3.4 : 1.6, knots = [[0, a], ...(s.lapse === 0 ? list.slice(1) : list).map(([y], i) => [lead + (i + 1) * beat - (s.lapse === 0 ? .3 : 1.4), y])], total = knots.at(-1)[0], u = y => Math.log(y + 60);
  st.year = a; st.day = s.day[0]; st.lapse = 0; stand(s.lapse * 2); $('year').querySelector('b').textContent = nf.format(a); st.blackT = 0; const w0 = st.white; over(1.8, k => { st.white = w0 * (1 - k) ** 2; }).catch(() => {}); score.play([{ who: 'dov', rate: 1 / 3, drop: 1, gain: .05 }]); score.pad([[43, 50, 57, 62], [40, 47, 55, 62], [36, 43, 52, 59], [38, 45, 57, 64]][s.lapse], .05); let shown = -1; $('next').hidden = false; $('look').hidden = true; $('next').textContent = 'Skip ahead'; foot(true); let skip = false; const p = pressed(); p.then(() => { skip = true; }, () => {});
  const at = t => { let i = 0; while (i < knots.length - 2 && t > knots[i + 1][0]) i++; const [t0, y0] = knots[i], [t1, y1] = knots[i + 1], k = clamp((t - t0) / (t1 - t0)); return Math.exp(lerp(u(y0), u(y1), k)) - 60; }; const spins = calm ? 0 : 6;
  st.ageing = t => { const k = clamp(t / total); st.year = k >= 1 ? b : at(t); st.lapse = smooth(.10, .26, k) * (1 - smooth(.80, .97, k)); const turn = k * k * (3 - 2 * k); st.day = lerp(s.day[0], s.day[1], turn) + spins * turn; const y = Math.round(st.year); $('year').querySelector('b').textContent = nf.format(y); let n = -1; list.forEach(([q], i) => { if (y >= q - .5) n = i; }); if (n !== shown && n >= 0) { shown = n; stand(n + s.lapse * 2); log(`Year ${nf.format(list[n][0])}`, list[n][1]); score.sweep(1); score.note([62, 66, 69, 57, 64][n % 5] - 12, .05, 0, 5); } };
  let t = 0; while (t < total) { await over(.001, (_, dt) => { t += dt * (skip ? 3.2 : 1); st.ageing(Math.min(t, total)); }); }
  if (s.lapse === 3) { await over(1.2); st.sweep = 0; halt.N.uIn.value.set(.80, .92, 1.1); score.pad([38, 50, 57, 66], .09); over(4, k => { st.yawT = -.34 * smooth(0, 1, k); }).catch(() => {}); await over(5.2, k => halt.berth(k)); score.chord([50, 62, 66, 69, 74], .07); await over(1.5, k => { halt.N.uDoor.value = k * .8; }); await over(2.6); st.blackT = 1; await over(.9); return go(st.step + 1); }
  $('next').textContent = 'Her answer'; if (!skip) p.catch(() => {}); if (skip) await pressed(); else await p; foot(false); st.blackT = 1; await over(1); return go(st.step + 1);
}
/** Her last letter, written on the platform beside the ship she came on. */
async function writing(s) {
  const no = stepNo; await outdoors(); if (no !== stepNo) throw GONE; const L = LETTERS[s.letter]; cabin.load('dov4').catch(() => {}); st.year = 40000; st.lapse = 0; st.day = .47; st.mail = -1; st.cam = { x: .1, y: 1.72, z: 1.6, yaw: .20, pitch: -.035, turn: -.12 }; st.yaw = st.yawT = 0; halt.ines.visible = true; halt.berth(1); halt.N.uIn.value.set(.80, .92, 1.1); halt.N.uDoor.value = .8; stand(3); st.white = 0; st.paper = true;
  $('who').textContent = `${L.by}, ${Math.floor(31.4 + L.at)}`; $('when').textContent = L.when; sheet.open(L, W, H); sheet.u.uLight.value.set(.94, .87, .77); $('read').textContent = `${L.by} to ${L.to}. ${L.when}. ${L.text}`; score.play(s.tunes); score.pad([43, 50, 59, 66], .04); st.blackT = 0; body.classList.add('letter', 'platform'); await over(calm ? .6 : 2.6); st.liftT = 1; score.flick(); buttons(); await over(1); foot(true);
  await pages(); foot(false); score.play([]); body.classList.remove('letter'); score.flick(); score.chord([79, 74, 71, 67], .05, .12, 5); await over(1.5, k => { st.send = k; }); st.liftT = st.lift = 0; st.blackT = 1; await over(1.15); return go(st.step + 1);
}
/** His cabin with everything packed. Her letter has just come, and the clock is what's left of the trip. */
async function waking(s) {
  const L = LETTERS.ines4; st.liftT = st.lift = 0; st.softT = 0; await cabin.enter(s.room); Object.keys(cabin.cache).forEach(k => cabin.drop(k)); st.mode = 'cabin'; st.look = true; putThings(s.room); $('view').setAttribute('aria-label', 'Dov’s cabin on the Quarry Road, packed up'); sheet.u.uLight.value.set(1.24, .98, .70); sheet.open(L, W, H); sheet.finish(); $('who').textContent = `Dov, ${Math.floor(34.1 + 74.35)}`; $('when').textContent = 'Half an hour from Farrow'; $('read').textContent = 'Dov’s cabin, half an hour from Farrow. Ines’s letter has arrived.';
  score.play(s.tunes); score.pad([38, 45, 54, 62], .035); st.white = 0; st.blackT = 0; body.classList.add('letter'); await over(calm ? .6 : 2); buttons(); foot(true); st.since = 0; st.clock = NOTICE * 60; $('clock').classList.add('on');
  await pages(() => st.look || !st.clock); foot(false); score.play([]); st.clock = 0; $('clock').classList.remove('on'); body.classList.remove('letter'); st.look = false; st.liftT = 0; st.softT = 0; await over(1.4); st.blackT = 1; await over(1.1); return go(st.step + 1);
}
async function waiting() {
  const no = stepNo; await outdoors(); if (no !== stepNo) throw GONE; body.classList.add('storm'); st.year = 40000; st.lapse = 0; st.day = .47; st.cam = { x: -.10, y: 1.72, z: 1.15, yaw: .03, pitch: -.035, turn: .16 }; st.yaw = 0; halt.ines.visible = true; stand(3); st.mail = 0; $('year').querySelector('b').textContent = nf.format(40000); st.white = 0; st.blackT = 0; score.play([{ who: 'ines', rate: .8, gain: .035 }]); score.pad([43, 50, 59, 66], .045);
  const FD = (GAP - LATE) / 22; let seen = -1; const set = d => { st.mail = d; st.day = .47 + d / FD; const n = d / FD; let i = -1; WAIT.forEach(([q], k) => { if (n >= q - .35) i = k; }); if (i !== seen) { seen = i; if (i >= 0) { stand(i + 1); log(`Day ${WAIT[i][0]}`, WAIT[i][1]); if (i < 5) score.sweep(.8); else st.sweep = 0; } } };
  st.setMail = set; await over(3.2, k => set(k * .05)); $('look').hidden = true; $('next').hidden = false; $('next').textContent = 'Next one'; foot(true); let d = .05;
  for (const [i, [y, text]] of SUNDAYS.entries()) {
    const to = i === SUNDAYS.length - 1 ? GAP : Math.min(GAP - .1, Math.max(d + .02, landsOn(y + .6))), from = d; $('read').textContent = `Year ${Math.floor(y)}. ${text}`; sheet.openNote({ by: 'Dov', text: `Year ${Math.floor(y)}\n\n${text}`, at: y, age: clamp((y - 20) / 60), side: i % 2 }, W, H); score.flick(); const dur = 2.1 + text.length * .047; let gone = false; const p = pressed(); p.then(() => { gone = true; }, () => {}); let t = 0; if (i === SUNDAYS.length - 1) $('next').textContent = 'Four thirty';
    while (t < 1 || (i === SUNDAYS.length - 1 && !gone)) { await over(.001, (_, dt) => { t += dt / dur; if (gone) t = Math.max(t, 1); st.note = Math.min(1, t * dur / .9); const n = lerp(from, to, smooth(0, 1, t)); if (n > st.mail) set(n); score.flurry(dt, 26 * (i < SUNDAYS.length - 1 ? 1 : .1)); }); }
    press = null; d = to; const a = st.mail; await over(gone ? .28 : .55, k => { st.note = 1 + k; set(Math.max(a, lerp(a, to, k))); });
  }
  st.note = 0; foot(false); st.blackT = 1; score.play([]); await over(1.1); return go(st.step + 1);
}
async function arriving() {
  const no = stepNo; await outdoors(); if (no !== stepNo) throw GONE; body.classList.remove('farrow'); st.year = 40000; st.lapse = 0; st.day = .528; st.mail = 40; st.cam = { x: -1.35, y: 1.60, z: -2.35, yaw: -.80, pitch: -.055, turn: -.06 }; st.sweep = 0; halt.master.position.set(1.55, DECK, -9.0); halt.master.rotation.y = -1.0; st.white = 0; halt.N.uIn.value.set(1.15, .66, .30); halt.berth(0); st.yaw = st.yawT = .28; st.blackT = 0; score.pad([38, 45, 57, 62], .05); await over(2.2); over(6, k => { st.yawT = .28 * (1 - smooth(.2, 1, k)); }).catch(() => {});
  await over(6.4, k => halt.berth(k)); score.chord([38, 50, 57, 62], .08, .05, 9); await over(1.6); body.classList.add('farrow'); $('year').style.visibility = 'hidden'; log('Year 40,000, day 22', LAST[0]); await over(2.6);
  halt.dov.visible = halt.lemon.visible = true; halt.lemon.position.set(DOOR.x + .85, DECK + .02, DOOR.z - .42); halt.dov.position.set(DOOR.x + .95, DECK + .02, DOOR.z + .40); halt.dov.rotation.y = Math.PI / 2; score.play([{ who: 'dov', gain: .075, rate: .8 }, { who: 'ines', gain: .06, rate: .8 }]);
  await over(3.4, k => { halt.N.uDoor.value = smooth(0, 1, k); }); await over(8, k => { const e = smooth(0, 1, k); halt.dov.position.x = DOOR.x + .95 - 1.30 * e; halt.dov.position.y = DECK + .02 + .022 * Math.abs(Math.sin(k * 15)) * (1 - e * e); halt.lemon.position.x = DOOR.x + .85 - 1.55 * e; }); log('Year 40,000, day 22', LAST[1]); await over(5.5); log(); finish();
}
function finish() {
  const e = $('end'); e.hidden = false; e.replaceChildren(); const d = document.createElement('div'); const b = (t, f) => { const q = document.createElement('button'); q.textContent = t; q.onclick = f; d.append(q); return q; }; b('Start again', () => { st.blackT = 1; go(0); });
  const s = document.createElement('div'); s.id = 'sums'; s.hidden = true; for (const t of NOTES.map(n => n.replace('{letters}', nf.format(SUNDAYS_LEFT)))) { const p = document.createElement('p'); p.textContent = t; s.append(p); }
  b('Is any of that true?', () => { s.hidden = !s.hidden; $('index').hidden = true; }); const a = document.createElement('a'); a.className = 'go'; a.href = 'https://claude.ai/artifact/TP2enbUzjdn4scqhma2eSq'; a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'Back to the book'; d.append(a); e.append(s, d); requestAnimationFrame(() => e.classList.add('on'));
}

// ------------------------------------------------------------------ hands
const next = () => { if (press) press(); };
$('next').onclick = next; $('look').onclick = () => { st.look = !st.look; st.liftT = st.look ? 0 : 1; st.softT = st.look ? 0 : 1; if (!st.look) { cabin.yaw = cabin.pitch = 0; things.forEach(q => q.d.classList.remove('open')); } score.flick(); buttons(); };
$('sound').onclick = () => { score.mute(!score.muted); $('sound').textContent = score.muted ? 'Sound off' : 'Sound on'; };
$('chapters').onclick = () => { const x = $('index'), sums = $('sums'); x.hidden = !x.hidden; if (sums) sums.hidden = true; $('chapters').setAttribute('aria-expanded', !x.hidden); };
function listing() { $('index').replaceChildren(...STEPS.map((s, i) => { const b = document.createElement('button'), L = s.letter && LETTERS[s.letter]; b.textContent = L ? `${L.by} to ${L.to}. ${L.when}` : s.name; b.disabled = i > far; if (i === st.step) b.setAttribute('aria-current', 'step'); b.onclick = async () => { $('index').hidden = true; st.blackT = 1; await new Promise(r => setTimeout(r, 650)); go(i); }; return b; })); }
let drag = null; $('view').addEventListener('pointerdown', e => { drag = { x: e.clientX, y: e.clientY, far: 0 }; $('view').setPointerCapture(e.pointerId); $('index').hidden = true; });
$('view').addEventListener('pointermove', e => { st.leanT = [(e.clientX / W) * 2 - 1, (e.clientY / H) * 2 - 1]; if (!drag) return; const dx = e.clientX - drag.x, dy = e.clientY - drag.y; drag.x = e.clientX; drag.y = e.clientY; drag.far += Math.abs(dx) + Math.abs(dy); const k = 1.15 / H; if (st.mode === 'cabin') { cabin.yaw = clamp(cabin.yaw + dx * k, -.92, .92); cabin.pitch = clamp(cabin.pitch + dy * k, -.42, .52); } else { st.yawT = clamp(st.yawT + dx * k, -.9, .9); st.pitchT = clamp(st.pitchT + dy * k, -.45, .4); } });
$('view').addEventListener('pointerup', () => { if (drag && drag.far < 8) { if (st.look) things.forEach(q => q.d.classList.remove('open')); else next(); } drag = null; }); $('view').addEventListener('pointercancel', () => { drag = null; });
addEventListener('keydown', e => { if (body.classList.contains('title') || e.target.closest?.('button,a')) return; if ([' ', 'Enter', 'ArrowRight'].includes(e.key)) { e.preventDefault(); next(); } else if (e.key === 'm') $('sound').click(); else if (e.key === 'l' && !$('look').hidden) $('look').click(); });
let rz = 0; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(refit, 120); }); document.addEventListener('visibilitychange', () => { if (score.on) document.hidden ? score.ctx.suspend() : score.ctx.resume(); });

// ------------------------------------------------------------------ start
let last = 0, slow = 0, count = 0; function frame(now) { requestAnimationFrame(frame); const raw = (now - last) / 1000, dt = Math.min(.1, raw); last = now; if (document.hidden) return; tick(dt); render(dt); moveThings();
  if (raw < .5) { slow += raw; if (++count === 45) { const ms = slow / count * 1000; if (ms > 24 && scale > .5) { scale = Math.max(.5, scale * .82); resize(); } count = slow = 0; } } }
async function begin() {
  resize(); load.want = cabin.big ? 1.7e6 : .7e6; const bar = setInterval(() => { $('loadbar').style.transform = `scaleX(${Math.min(1, load.got / load.want)})`; }, 100);
  await Promise.all([cabin.enter('dov0'), ...['30px "Nothing You Could Do"', '30px "Architects Daughter"', '600 30px Overpass', '400 30px Overpass'].map(f => Promise.race([document.fonts.load(f), new Promise(r => setTimeout(r, 5000))]).catch(() => {}))]); clearInterval(bar); st.blackT = 0; body.classList.add('ready'); if (!STILL) requestAnimationFrame(frame); outside = goOutside(); outside.catch(e => { console.error(e); });
  $('begin').onclick = () => { score.start(); score.mute(score.muted); body.classList.remove('title'); go(0); };
}
begin().catch(e => { console.error(e); $('loadword').textContent = 'This couldn’t load here. It needs WebGL 2 and a connection. Reloading sometimes helps.'; });
if (STILL) window.lab = { st, go, tick, render, next, sheet, cabin, STEPS, get halt() { return halt; }, get farrow() { return farrow; }, get outside() { return outside; }, moveThings, buttons, refit, F, score,
  async run(s, dt = .1) { for (let t = 0; t < s; t += dt) { tick(dt); await 0; await 0; await 0; await 0; } render(dt); moveThings(); } };
