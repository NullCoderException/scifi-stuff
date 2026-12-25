// The score is generated. A Shepard tone falls for as long as you go out and never arrives;
// each scale has its own chord; the clock in the house is the only thing that keeps time.
import { smooth, windowed } from './world.js';

const N = n => 440 * 2 ** ((n - 69) / 12);
const CHORDS = [ // s, midi notes
  [0, [50, 57, 62, 66, 69]], [3.0, [50, 57, 61, 66, 73]], [6.6, [47, 54, 62, 66, 73]], [9.2, [43, 50, 59, 66, 69]], [11.1, [45, 52, 61, 64, 71]],
  [13.0, [41, 48, 56, 63, 67]], [14.8, [38, 45, 45, 57, 57]], [17.0, [46, 53, 62, 65, 72]], [19.4, [43, 50, 57, 62, 69]], [20.7, [38, 50, 57, 64, 69]]];
const SCALE = [0, 2, 4, 6, 7, 9, 11];

export class Score {
  constructor() { this.on = false; this.muted = false; this.tickAt = 0; this.chord = -1; this.v = 0; }
  start(ctx = null) {
    if (this.on) { this.ctx.resume?.(); return; }
    const AC = window.AudioContext || window.webkitAudioContext; if (!ctx && !AC) return;
    const c = this.ctx = ctx || new AC(); this.on = true;
    const master = this.master = c.createGain(); master.gain.value = 0; master.gain.linearRampToValueAtTime(this.muted ? 0 : 0.85, c.currentTime + 3);
    const comp = c.createDynamicsCompressor(); comp.threshold.value = -16; comp.ratio.value = 4; master.connect(comp); comp.connect(c.destination);
    // a room the size of whatever we're looking at
    const len = 6.5, buf = c.createBuffer(2, c.sampleRate * len, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) { const d = buf.getChannelData(ch); let lp = 0; for (let i = 0; i < d.length; i++) { const t = i / d.length, k = 0.75 - 0.62 * t; lp += (Math.random() * 2 - 1 - lp) * k; d[i] = lp * (1 - t) ** 3.2 * (i < 900 ? i / 900 : 1); } }
    const rev = c.createConvolver(); rev.buffer = buf; this.wet = c.createGain(); this.wet.gain.value = 0.5; rev.connect(this.wet); this.wet.connect(master); this.rev = rev;
    const noise = this.noise = c.createBuffer(1, c.sampleRate * 3, c.sampleRate); { const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }

    // the falling tone
    this.sh = [...Array(8)].map(() => { const o = c.createOscillator(), g = c.createGain(); o.type = 'sine'; g.gain.value = 0; o.connect(g); g.connect(master); g.connect(rev); o.start(); return { o, g }; });
    // pads
    this.padF = c.createBiquadFilter(); this.padF.type = 'lowpass'; this.padF.frequency.value = 500; this.padF.Q.value = 0.4; this.padG = c.createGain(); this.padG.gain.value = 0.10; this.padF.connect(this.padG); this.padG.connect(master); this.padG.connect(rev);
    this.pads = [...Array(5)].map((_, i) => { const g = c.createGain(); g.gain.value = 0.22; const pan = c.createStereoPanner ? c.createStereoPanner() : c.createGain(); if (pan.pan) pan.pan.value = (i - 2) * 0.33; g.connect(pan); pan.connect(this.padF);
      const os = [-6, 5].map(d => { const o = c.createOscillator(); o.type = i % 2 ? 'triangle' : 'sawtooth'; o.detune.value = d; o.frequency.value = N(CHORDS[0][1][i]); o.connect(g); o.start(); return o; });
      const l = c.createOscillator(), lg = c.createGain(); l.frequency.value = 0.05 + i * 0.023; lg.gain.value = 0.10; l.connect(lg); lg.connect(g.gain); l.start(); return { os, g }; });
    // weather, and rush
    const loop = (type, f, q) => { const s = c.createBufferSource(); s.buffer = noise; s.loop = true; const b = c.createBiquadFilter(); b.type = type; b.frequency.value = f; b.Q.value = q; const g = c.createGain(); g.gain.value = 0; s.connect(b); b.connect(g); g.connect(master); g.connect(rev); s.start(); return { b, g }; };
    this.wind = loop('bandpass', 420, 0.7); this.rush = loop('bandpass', 300, 0.5); this.fire = loop('lowpass', 90, 1.2); this.pour = loop('bandpass', 900, 5);
  }
  mute(m) { this.muted = m; if (this.on) this.master.gain.setTargetAtTime(m ? 0 : 0.85, this.ctx.currentTime, 0.15); }
  bell(f, g = 0.1, at = 0, dur = 4) {
    if (!this.on) return; const c = this.ctx, t = c.currentTime + at;
    for (const [m, a, d] of [[1, 1, 1], [2.756, 0.32, 0.5], [5.404, 0.12, 0.22]]) { if (f * m > 9000) continue; const o = c.createOscillator(), v = c.createGain(); o.frequency.value = f * m; v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g * a, t + 0.006); v.gain.exponentialRampToValueAtTime(1e-4, t + dur * d); o.connect(v); v.connect(this.master); v.connect(this.rev); o.start(t); o.stop(t + dur * d + 0.1); }
  }
  tick(g) { const c = this.ctx, t = c.currentTime, s = c.createBufferSource(), b = c.createBiquadFilter(), v = c.createGain(); s.buffer = this.noise; b.type = 'bandpass'; b.frequency.value = (this.tock = !this.tock) ? 2300 : 1750; b.Q.value = 9; v.gain.setValueAtTime(g, t); v.gain.exponentialRampToValueAtTime(1e-4, t + 0.05); s.connect(b); b.connect(v); v.connect(this.master); s.start(t, Math.random() * 2, 0.07); }
  /** a thought setting out: a note per scale, wide as you like */
  wave(s) { const root = CHORDS[Math.max(0, this.chord)][1][2]; for (let i = 0; i < 6; i++) this.bell(N(root + 12 + SCALE[(i * 2) % 7] + 12 * Math.floor(i * 2 / 7)), 0.028 * (1 - i * 0.12), i * 0.42 * (0.7 + s / 30), 5); }
  thanks() { [62, 66, 69, 74, 78, 81, 86].forEach((n, i) => this.bell(N(n), 0.075, i * 0.16, 7)); }
  update(dt, s, vel, { flame = 0.7, pour = 0, hush = 0 } = {}) {
    if (!this.on) return; const c = this.ctx, t = c.currentTime, set = (p, v, k = 0.12) => p.setTargetAtTime(v, t, k);
    const speed = Math.min(1, Math.abs(vel) / 1.6), quiet = 1 - 0.85 * windowed(s, 14.9, 16.2, 0.4), hs = 1 - hush;
    const ph = ((-s * 0.55) % 1 + 1) % 1;
    this.sh.forEach(({ o, g }, i) => { const x = (i + ph) / 8, f = 36.7 * 2 ** (i + ph); o.frequency.setValueAtTime(f, t); set(g.gain, 0.085 * Math.exp(-(((x - 0.30) / 0.17) ** 2)) * (0.30 + 0.9 * speed) * quiet * hs, 0.05); });
    let k = 0; CHORDS.forEach(([a], i) => { if (s >= a - 0.25) k = i; });
    if (k !== this.chord) { this.chord = k; this.pads.forEach((p, i) => p.os.forEach(o => o.frequency.setTargetAtTime(N(CHORDS[k][1][i]), t, 0.9 + i * 0.25))); }
    set(this.padF.frequency, 260 + 620 * smooth(2, 12, s) + 900 * smooth(19, 21, s) + 700 * speed, 0.6); set(this.padG.gain, (0.055 + 0.055 * smooth(1, 9, s) + 0.05 * smooth(19.5, 21, s)) * quiet * hs, 0.8); set(this.wet.gain, 0.30 + 0.55 * smooth(3, 10, s), 0.5);
    set(this.wind.g.gain, 0.075 * windowed(s, 0.7, 5, 0.8) * (0.7 + 0.3 * Math.sin(t * 0.31) * Math.sin(t * 0.17 + 1)) * hs, 0.4); set(this.wind.b.frequency, 380 + 160 * Math.sin(t * 0.23) + 60 * s, 0.5);
    set(this.rush.g.gain, 0.10 * speed * speed, 0.1); set(this.rush.b.frequency, 160 + 1500 * speed, 0.2);
    set(this.fire.g.gain, 0.25 * windowed(s, 13.2, 14.1, 0.5), 0.5); set(this.pour.g.gain, 0.10 * pour, 0.06); set(this.pour.b.frequency, 600 + 1500 * (this.level || 0), 0.1);
    const near = 1 - smooth(1.2, 2.5, s); if (near > 0.01 && t > this.tickAt) { this.tickAt = Math.max(this.tickAt + 1, t + 0.5); this.tick(0.10 * near); } void flame; void dt;
  }
}
