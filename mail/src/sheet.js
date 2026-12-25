// A letter, held up. Handwriting is drawn a word at a time so that no two lines sit quite level.
import * as THREE from 'three';
export const FACE = { dov: ['"Nothing You Could Do"', 1, 1.56], ines: ['"Architects Daughter"', .90, 1.62] };
const jig = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s) - .5; };

/** Break text to a width. Blank lines are kept, at half height. */
export function lay(ctx, who, text, width, px) {
  ctx.font = `${px * FACE[who][1]}px ${FACE[who][0]}, cursive`; const out = [];
  for (const para of text.split('\n')) { if (!para) { out.push(null); continue; } let line = ''; for (const w of para.split(' ')) { const t = line ? `${line} ${w}` : w; if (line && ctx.measureText(t).width > width) { out.push(line); line = w; } else line = t; } out.push(line); }
  return out;
}
export function hand(ctx, who, text, x, y, width, px, { shake = 0, lines = lay(ctx, who, text, width, px) } = {}) {
  const lh = px * FACE[who][2], rows = []; ctx.font = `${px * FACE[who][1]}px ${FACE[who][0]}, cursive`; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic'; const sp = ctx.measureText(' ').width, loose = who === 'dov' ? 1 : .35;
  lines.forEach((l, i) => { if (l === null) { y += lh * .55; return; } let cx = x + jig(i, 3) * px * .22 * loose; const slope = jig(i, 9) * .006 * loose; rows.push([y - lh * .72, lh, ctx.measureText(l).width]);
    l.split(' ').forEach((w, k) => { const s = 1 + jig(i * 31 + k, 5) * (.03 * loose + .07 * shake); ctx.save(); ctx.translate(cx, y + (cx - x) * slope + jig(i * 17 + k, 7) * px * (.06 * loose + .10 * shake)); ctx.rotate(jig(i * 13 + k, 1) * (.012 * loose + .035 * shake)); ctx.scale(s, s); 
      ctx.lineWidth = px * (who === 'dov' ? .050 : .030); ctx.strokeStyle = ctx.fillStyle; ctx.lineJoin = 'round'; const ink = (t, a, b) => { ctx.fillText(t, a, b); ctx.strokeText(t, a, b); };
      if (shake > .3) { let g = 0; for (const ch of w) { ink(ch, g, jig(g + i, k) * px * .07 * shake); g += ctx.measureText(ch).width; } } else ink(w, 0, 0); ctx.restore(); cx += ctx.measureText(w).width * s + sp * (1 + jig(i * 7 + k, 2) * .3 * loose); }); y += lh; });
  return { rows, end: y };
}

const VS = `varying vec2 vU; varying vec3 vN,vP; uniform float uCurl,uFold; void main(){ vU=uv; vec3 p=position; float a=uFold*3.0; float y=p.y; p.z+=uCurl*(.020*cos(p.x*2.4+.5)-.016*p.y*p.y+.010*sin(p.y*5.+p.x*2.)); vec3 n=vec3(uCurl*.048*sin(p.x*2.4+.5),uCurl*(.032*p.y-.05*cos(p.y*5.+p.x*2.)),1.); if(uFold>0.&&y>0.){ p.z+=sin(a)*y; p.y=cos(a)*y; n=vec3(0.,-sin(a),cos(a)); } vN=normalize(n); vP=p; gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`;
const FS = /* glsl */`precision highp float; varying vec2 vU; varying vec3 vN,vP; uniform sampler2D uInk; uniform vec3 uLight,uPen; uniform float uDim,uSeed; uniform float uShow;
float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float vn(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y); }
void main(){ vec4 k=texture2D(uInk,vU); float seen=smoothstep(uShow+.004,uShow-.004,k.g); float ink=k.r*seen*(gl_FrontFacing?1.:.14); vec2 q=vU*vec2(640.,900.); float fib=vn(q*.35+uSeed)*.5+vn(q*vec2(.9,.12)+uSeed)*.3+vn(q*.03+uSeed)*.5; vec3 paper=vec3(.86,.80,.67)*(.90+.14*fib);
  float edge=min(min(vU.x,1.-vU.x)*.7,min(vU.y,1.-vU.y)); paper*=mix(.80,1.,smoothstep(0.,.035,edge+.012*vn(q*.05+uSeed))); float crease=smoothstep(.006,.0,abs(vU.y-.5)); vec3 n=normalize(vN); n.y+=crease*.25*sign(vU.y-.5); vec3 l=normalize(vec3(.45,.75,.62)); float d=max(dot(normalize(n),l),0.);
  vec3 c=mix(paper,uPen,min(1.,ink*1.5))*uLight*(.30+.85*d)*(.84+.26*smoothstep(-.2,1.1,vU.x*.5+vU.y*.6)); gl_FragColor=vec4(c*uDim,1.); }`;

export class Sheet {
  constructor(renderer) {
    this.r = renderer; this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(40, 1, .01, 10); this.canvas = document.createElement('canvas'); this.ctx = this.canvas.getContext('2d'); this.tex = new THREE.CanvasTexture(this.canvas); this.tex.colorSpace = THREE.NoColorSpace; this.tex.generateMipmaps = false; this.tex.minFilter = THREE.LinearFilter;
    this.u = { uInk: { value: this.tex }, uLight: { value: new THREE.Vector3(1, .8, .6) }, uPen: { value: new THREE.Vector3(.035, .045, .13) }, uDim: { value: 1 }, uSeed: { value: 0 }, uShow: { value: 0 }, uCurl: { value: 1 }, uFold: { value: 0 } };
    this.mesh = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, 30, 40), new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: this.u, side: THREE.DoubleSide })); this.mesh.frustumCulled = false; this.scene.add(this.mesh); this.on = 0;
  }
  /** Choose a size of paper and writing for this window, and cut the letter into sheets. */
  open(letter, W, H) {
    this.letter = letter; const who = letter.by.toLowerCase(); this.who = who; const narrow = W < 760, w = Math.min(narrow ? W - 24 : 590, narrow ? 560 : W * .46), most = Math.min(H - (narrow ? 178 : 132), 900), pad = Math.round(w * .085); let px = narrow ? 21.5 : 25;
    const cut = p => { const lh = p * FACE[who][2], L = lay(this.ctx, who, letter.text, w - pad * 2, p), out = [[]]; let y = 0; for (const l of L) { const dy = l === null ? lh * .55 : lh; if (y + dy > most - pad * 2.0) { out.push([]); y = 0; } if (l === null && !out.at(-1).length) continue; out.at(-1).push(l); y += dy; } return out; };
    let best = cut(px); for (let p = px; p >= (narrow ? 19 : 21); p -= .5) { const c = cut(p); if (c.length < best.length || c.length === 1) { best = c; px = p; if (c.length === 1) break; } }
    // no sheet should end on one stray line
    const last = best.at(-1); if (best.length > 1 && last.length < 5) { const prev = best.at(-2); while (last.length < 6 && prev.length > 8) last.unshift(prev.pop()); while (last[0] === null) last.shift(); }
    this.pages = best; this.px = px; this.w = w; this.h = most; this.pad = pad; this.W = W; this.H = H; this.narrow = narrow;
    this.cam.aspect = W / H; this.cam.updateProjectionMatrix(); const unit = 2 * Math.tan(this.cam.fov * Math.PI / 360) / H; this.unit = unit; this.cx = narrow ? 0 : -(W / 2 - w / 2 - Math.max(40, W * .055)); this.cy = narrow ? 34 : 6; this.show(0);
  }
  show(i) {
    this.i = i; const k = Math.min(2, this.r.getPixelRatio() * (this.narrow ? 1 : 1.1)), { w, h, pad, px, ctx, who } = this, lines = this.pages[i]; let used = pad * 1.6; for (const l of lines) used += px * FACE[who][2] * (l === null ? .55 : 1); const tall = this.pages.length > 1 ? h : Math.max(Math.min(h, used + pad), w * .8); this.tall = tall; this.canvas.width = Math.round(w * k); this.canvas.height = Math.round(tall * k); this.tex.dispose(); ctx.setTransform(k, 0, 0, k, 0, 0); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, w, tall); ctx.fillStyle = '#f00';
    const old = this.letter.age || 0, { rows } = hand(ctx, who, '', pad, pad * 1.1 + px, w - pad * 2, px, { shake: old, lines });
    // green holds when each spot was written, so that the ink can arrive in order
    ctx.globalCompositeOperation = 'lighter'; const total = rows.reduce((s, r) => s + r[2] + 40, 0); let at = 0; for (const [y, lh, len] of rows) { const g = ctx.createLinearGradient(pad, 0, pad + len, 0), c = t => `rgb(0,${Math.round(8 + 240 * t / total)},0)`; g.addColorStop(0, c(at)); g.addColorStop(1, c(at + len)); ctx.fillStyle = g; ctx.fillRect(0, y, w, lh + .5); at += len + 40; } ctx.globalCompositeOperation = 'source-over';
    this.tex.needsUpdate = true; this.u.uSeed.value = i * 7.3 + this.letter.at * 13 % 50; this.u.uShow.value = 0; this.written = 0; this.time = total / (who === 'ines' ? 900 : 1000);
  }
  get last() { return this.i >= this.pages.length - 1; }
  finish() { this.written = 1; }
  /** `lift` 0 is out of sight below, 1 is up; `send` carries it off to the window or the slot. */
  place(t, lift, send = 0, lean = [0, 0]) {
    this.u.uDim.value = 1; const u = this.unit, m = this.mesh, e = 1 - (1 - lift) ** 3, s = send * send * (3 - 2 * send), to = this.who === 'dov' ? [this.W * .12, this.H * .24] : [this.W * .62, -this.H * .02]; m.visible = lift > .002 && send < .999; const cx = this.cx * (1 - s) + to[0] * s, cy = (this.cy - (1 - e) * this.H * .95) * (1 - s) + to[1] * s, k = 1 - .93 * s; m.position.set(cx * u, cy * u, -1 + .02 * Math.sin(t * .6) * .3); m.scale.set(this.w * u * k, this.tall * u * k, this.w * u * k); m.rotation.set(-.03 + .012 * Math.sin(t * .7) + lean[1] * .05 + (1 - e) * .5 - s * .7, lean[0] * .06 + .010 * Math.sin(t * .53) + s * (this.who === 'dov' ? -.6 : .9), .006 * Math.sin(t * .41) + (this.narrow ? 0 : -.008) + (1 - e) * .12); this.u.uFold.value = Math.min(.98, send * 1.6) * (send > 0 ? 1 : 0); this.u.uShow.value = .02 + this.written * 1.0;
  }
  /** One of the Sundays: a small sheet with everything already on it. */
  openNote(letter, W, H) {
    this.letter = letter; this.who = 'dov'; const narrow = W < 760; this.narrow = narrow; this.W = W; this.H = H; const w = Math.min(W - 40, narrow ? 330 : 430), px = narrow ? 22 : 26; this.w = w; this.pad = Math.round(w * .09); this.px = px; this.h = H * .7; this.pages = [lay(this.ctx, 'dov', letter.text, w - this.pad * 2, px)]; this.cam.aspect = W / H; this.cam.updateProjectionMatrix(); this.unit = 2 * Math.tan(this.cam.fov * Math.PI / 360) / H; this.show(0); this.written = 1; this.u.uFold.value = 0; this.side = letter.side ? 1 : -1; this.turn = jig(letter.at, 4) * .16; this.cx = narrow ? 0 : W * .16 + jig(letter.at, 2) * W * .10; this.cy = narrow ? -H * .02 : H * .02;
  }
  /** `k` 0 to 1 drops it in; 1 to 2 lets it go. */
  placeNote(t, k) {
    const a = 1 - (1 - Math.min(1, k)) ** 3, b = Math.max(0, k - 1) ** 2, u = this.unit, m = this.mesh; m.visible = true; const x = this.cx + (1 - a) * this.side * this.W * .22 - b * this.side * this.W * .18, y = this.cy + (1 - a) * this.H * .95 - b * this.H * 1.05; m.position.set(x * u, y * u, -1); m.scale.set(this.w * u, this.tall * u, this.w * u); m.rotation.set((1 - a) * 1.3 + b * 1.1 + .02 * Math.sin(t * .9), (1 - a) * this.side * 1.1 + .03 * Math.sin(t * .7), this.turn + (1 - a) * this.side * .8 - b * this.side * .9); this.u.uShow.value = 1.1; const n = this.lit ?? 1; this.u.uDim.value = n;
  }
}
