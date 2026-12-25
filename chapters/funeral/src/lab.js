// Look at one room without the story: lab.html?room=hall   window.still({pos, aim, fov, k, lamp})
import * as THREE from 'three';
import { V3, materials, LampShadow } from './gl.js';
import { Room, Mirror, sharedUniforms } from './room.js';
import { Post } from './post.js';
import { stage } from './stage.js';
const Q = new URLSearchParams(location.search), cv = document.getElementById('view'), log = s => { document.getElementById('log').textContent = s; };
const R = new THREE.WebGLRenderer({ canvas: cv, antialias: false, depth: false, powerPreference: 'high-performance', preserveDrawingBuffer: true }); R.outputColorSpace = THREE.LinearSRGBColorSpace; R.toneMapping = THREE.NoToneMapping; R.info.autoReset = false; R.debug.checkShaderErrors = true;
const post = new Post(R), mirror = new Mirror(), shadow = new LampShadow(768), cam = new THREE.PerspectiveCamera(70, 1, .05, 4000);
const size = () => { const w = innerWidth, h = innerHeight; R.setPixelRatio(1); R.setSize(w, h, false); post.size(w, h); mirror.size(w, h); cam.aspect = w / h; shared && shared.uRes.value.set(w, h); };
let shared; const t0 = performance.now(), mats = await materials(R, 'assets/mat/'); shared = sharedUniforms(mats, shadow); const room = await Room.load(Q.get('room') || 'hall', 'assets/', R, shared); size(); const S = stage(room, post, shared); log(`${room.name} loaded in ${Math.round(performance.now() - t0)} ms`);
window.room = room; window.S = S;
/** pos and aim in Blender's axes */
window.still = ({ pos, aim, fov = 70, k, done = 0, lamp = 0, snap = true, flip = 0, dt = .016, t = 1 }) => {
  const w = p => V3(p[0], p[2], -p[1]); cam.fov = fov; cam.position.copy(w(pos)); cam.lookAt(w(aim)); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); S.set(done, t); S.flip(flip); S.skyBox && 0; if (k) k.forEach((x, i) => { room.k[i] = x; });
  shared.uEye.value.copy(cam.position); shared.uTime.value = t; const L = shared.uLampP.value.set(.28, -.32, -.55).applyMatrix4(cam.matrixWorld); shared.uLampC.value.set(1, .62, .28).multiplyScalar(lamp === true ? S.lamp : lamp); shared.uShadowOn.value = lamp ? 1 : 0; R.info.reset(); if (lamp) shadow.render(R, room.scene, L);
  if (S.floor !== undefined) mirror.render(R, room.scene, cam, S.floor, shared); R.setRenderTarget(post.main); R.setClearColor(0, 1); R.clear(); R.render(room.scene, cam); post.run(cam, dt, t, { shafts: S.shafts, snap }); return R.info.render.calls + ' draws ' + R.info.render.triangles + ' tris';
};
window.bench = async (o, n = 40) => { const gl = R.getContext(), px = new Uint8Array(4); still(o); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); const a = performance.now(); for (let i = 0; i < n; i++) { still({ ...o, snap: false, t: 1 + i * .016 }); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px); } return +((performance.now() - a) / n).toFixed(2); };
window.ready = true; if (S.views) still(S.views[0]);
