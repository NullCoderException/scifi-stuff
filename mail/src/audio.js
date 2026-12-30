// The score. They each have a tune. By the time one of them hears the other's, the road has stretched it to a third of
// its speed, which also drops it by a third of its pitch: an octave and a fifth, exactly. Nothing here is recorded.
const N = n => 440 * 2 ** ((n - 69) / 12), TWELFTH = 12 * Math.log2(3);
export const TUNE = {
  dov: [[62, 2], [69, 1], [67, 1], [66, 2], [64, 1], [62, 1], [57, 2], [59, 3], [null, 1], [62, 2], [69, 1], [71, 1], [69, 2], [66, 1], [64, 1], [62, 5], [null, 3]],
  ines: [[78, 1], [76, 1], [74, 2], [71, 1], [69, 1], [71, 2], [74, 3], [null, 1], [78, 1], [81, 1], [79, 2], [78, 1], [74, 1], [76, 4], [null, 3]],
};
export class Score {
  constructor() { this.on = false; this.muted = false; this.parts = []; this.level = {}; }
  start(ctx = null) {
    if (this.on) { this.ctx.resume?.(); return; } const AC = window.AudioContext || window.webkitAudioContext; if (!ctx && !AC) return; const c = this.ctx = ctx || new AC(); this.on = true;
    const master = this.master = c.createGain(); master.gain.value = 0; master.gain.linearRampToValueAtTime(this.muted ? 0 : 1.25, c.currentTime + 2); const comp = c.createDynamicsCompressor(); comp.threshold.value = -15; comp.ratio.value = 3.5; master.connect(comp); comp.connect(c.destination);
    const len = 4.8, buf = c.createBuffer(2, c.sampleRate * len, c.sampleRate); for (let ch = 0; ch < 2; ch++) { const d = buf.getChannelData(ch); let lp = 0; for (let i = 0; i < d.length; i++) { const t = i / d.length; lp += (Math.random() * 2 - 1 - lp) * (.62 - .50 * t); d[i] = lp * (1 - t) ** 3.4 * Math.min(1, i / 500); } } this.rev = c.createConvolver(); this.rev.buffer = buf; const wet = c.createGain(); wet.gain.value = .55; this.rev.connect(wet); wet.connect(master);
    const noise = this.noise = c.createBuffer(1, c.sampleRate * 4, c.sampleRate); { const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
    const loop = (type, f, q) => { const s = c.createBufferSource(), b = c.createBiquadFilter(), g = c.createGain(); s.buffer = noise; s.loop = true; b.type = type; b.frequency.value = f; b.Q.value = q; g.gain.value = 0; s.connect(b); b.connect(g); g.connect(master); s.start(); return { b, g }; }; this.air = loop('lowpass', 110, .6); this.sea = loop('bandpass', 420, .5); this.rush = loop('bandpass', 900, .7); this.paper = loop('bandpass', 3200, 1.1);
    this.padF = c.createBiquadFilter(); this.padF.type = 'lowpass'; this.padF.frequency.value = 520; this.padG = c.createGain(); this.padG.gain.value = 0; this.padF.connect(this.padG); this.padG.connect(master); this.padG.connect(this.rev); this.pads = [0, 1, 2, 3].map(i => { const g = c.createGain(); g.gain.value = .16; g.connect(this.padF); const os = [-5, 6].map(d => { const o = c.createOscillator(); o.type = i % 2 ? 'triangle' : 'sawtooth'; o.detune.value = d; o.frequency.value = N(50 + i * 7); o.connect(g); o.start(); return o; }); return os; });
  }
  mute(m) { this.muted = m; if (this.on) this.master.gain.setTargetAtTime(m ? 0 : 1.25, this.ctx.currentTime, .12); }
  /** A felted string, struck once. */
  note(n, g = .1, at = 0, dur = 3, soft = 1, pan = 0) {
    if (!this.on) return; const c = this.ctx, t = Math.max(c.currentTime, at || c.currentTime), f = N(n), out = c.createGain(), p = c.createStereoPanner ? c.createStereoPanner() : c.createGain(); if (p.pan) p.pan.value = pan; out.connect(p); p.connect(this.master); p.connect(this.rev);
    for (const [k, a, d] of [[1, 1, 1], [2.001, .42 / soft, .7], [3.004, .20 / soft, .5], [4.01, .09 / soft, .32], [5.02, .05 / soft, .22]]) { if (f * k > 9000) continue; const o = c.createOscillator(), v = c.createGain(), T = dur * d; o.frequency.value = f * k; v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(g * a, t + .008 + .01 * soft); v.gain.exponentialRampToValueAtTime(g * a * .25, t + T * .3); v.gain.exponentialRampToValueAtTime(1e-4, t + T); o.connect(v); v.connect(out); o.start(t); o.stop(t + T + .05); }
  }
  /** Play tunes over each other: [{ who, rate, drop, gain }]. rate 1/3 with drop 1 is what arrives. */
  play(parts) { this.parts = parts.map((p, i) => ({ rate: 1, drop: 0, gain: .07, ...p, i: 0, at: this.on ? this.ctx.currentTime + .6 + i * 1.4 : 0 })); }
  pad(notes, g) { if (!this.on) return; const t = this.ctx.currentTime; if (notes) this.pads.forEach((os, i) => os.forEach(o => o.frequency.setTargetAtTime(N(notes[i]), t, 1.4))); this.padG.gain.setTargetAtTime(g, t, 1.6); }
  sweep(k = 1) { if (!this.on) return; const c = this.ctx; for (let i = 0; i < 2; i++) { const t = c.currentTime + i * .42, s = c.createBufferSource(), b = c.createBiquadFilter(), v = c.createGain(); s.buffer = this.noise; b.type = 'bandpass'; b.Q.value = .8; b.frequency.setValueAtTime(1700, t); b.frequency.linearRampToValueAtTime(3400, t + .26); v.gain.setValueAtTime(0, t); v.gain.linearRampToValueAtTime(.055 * k, t + .10); v.gain.exponentialRampToValueAtTime(1e-4, t + .32); s.connect(b); b.connect(v); v.connect(this.master); s.start(t, Math.random() * 3, .4); } }
  flick() { if (!this.on) return; const c = this.ctx, t = c.currentTime, s = c.createBufferSource(), b = c.createBiquadFilter(), v = c.createGain(); s.buffer = this.noise; b.type = 'highpass'; b.frequency.value = 2400; v.gain.setValueAtTime(.05, t); v.gain.exponentialRampToValueAtTime(1e-4, t + .13); s.connect(b); b.connect(v); v.connect(this.master); s.start(t, Math.random() * 3, .2); }
  chord(notes, g = .06, gap = .09, dur = 7) { notes.forEach((n, i) => this.note(n, g, this.on ? this.ctx.currentTime + i * gap : 0, dur, 1, (i / notes.length - .5) * .7)); }
  /** Mail coming in faster than anybody could play it: `rate` letters a second. */
  flurry(dt, rate) { if (!this.on) return; if (Math.random() < Math.min(.8, rate * dt)) { const T = TUNE.dov, n = T[Math.floor(Math.random() * T.length)][0]; if (n) this.note(n + 12 + 12 * Math.floor(Math.random() * 3), .006 + .012 * Math.random(), 0, 1.2, 1.6, Math.random() * 1.6 - .8); } }
  update({ air = 0, sea = 0, rush = 0, paper = 0 }) {
    if (!this.on) return; const c = this.ctx, t = c.currentTime, set = (l, v, k = .4) => l.g.gain.setTargetAtTime(v, t, k); set(this.air, air * .20); set(this.sea, sea * .035 * (.7 + .3 * Math.sin(t * .55) + .2 * Math.sin(t * .23))); set(this.rush, rush * .05); set(this.paper, paper * .010 * (.5 + .5 * Math.sin(t * 23) * Math.sin(t * 7.3)), .04);
    for (const p of this.parts) while (p.at < t + .25) { const T = TUNE[p.who], [n, d] = T[p.i % T.length], beat = .46 / p.rate; if (p.at < t - 1) p.at = t; if (n !== null) this.note(n - p.drop * TWELFTH, p.gain, p.at, Math.min(9, (1.6 + d * .7) / Math.sqrt(p.rate)), p.who === 'dov' ? 1.3 : 1, p.who === 'dov' ? -.22 : .22); p.at += d * beat * (1 + .03 * Math.sin(p.i * 1.7)); p.i++; }
  }
}
