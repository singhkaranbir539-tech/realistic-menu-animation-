import * as THREE from 'three';
import { W, H, Lines, fsQuad, glowSprite, dust, mathTexture, textPlane, seg, sseg, eseg, lerp, loglerp, hdr, v3, rng } from './lib.js';
import { BG_NAVY } from './s2.js';

export function buildS4(ctx) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, W / H, 0.01, 2000);
  const bgU = { uRes: { value: new THREE.Vector2(W, H) }, uTime: { value: 0 }, uK: { value: 1.4 } };
  scene.add(fsQuad(BG_NAVY, bgU));
  const dst = dust(500, 6, 41, 0x7fc8ff, 0.02); scene.add(dst);

  // equations
  const eqs = new THREE.Group(); scene.add(eqs);
  const mk = (items, y, h, opts, z = 0, x = 0) => { const { tex, aspect } = mathTexture(items, opts); const p = textPlane(tex, aspect, h); p.position.set(x, y, z); eqs.add(p); return p; };
  const nameOpt = { font: '600', family: 'Inter', size: 64, color: '#ffd48a', glow: '#ff9d2e' };
  const eqOpt = { size: 96, color: '#e6f7ff', glow: '#3fbfff' };
  const items = [
    mk([['Theodor Kaluza · 1921', 'n']], 0.74, 0.17, nameOpt),
    mk([['ds', 'n'], ['2', 'sup'], [' = g', 'n'], ['μν', 'sub'], [' dx', 'n'], ['μ', 'sup'], [' dx', 'n'], ['ν', 'sup'], [' + φ', 'n'], ['2', 'sup'], [' (dy + A', 'n'], ['μ', 'sub'], [' dx', 'n'], ['μ', 'sup'], [')', 'n'], ['2', 'sup']], 0.53, 0.22, { ...eqOpt, size: 80 }),
    mk([['Oskar Klein · 1926', 'n']], 0.27, 0.17, nameOpt),
    mk([['y  ~  y + 2πR', 'n']], 0.07, 0.24, eqOpt),
    mk([['(5)', 'sup'], ['R', 'n'], ['AB', 'sub'], [' = 0', 'n']], -0.15, 0.24, eqOpt),
  ];
  const faintOpt = { size: 70, color: '#9fd8ff', glow: '#1f6fbf' };
  const faint = [
    mk([['F', 'n'], ['μν', 'sub'], [' = ∂', 'n'], ['μ', 'sub'], ['A', 'n'], ['ν', 'sub'], [' − ∂', 'n'], ['ν', 'sub'], ['A', 'n'], ['μ', 'sub']], 0.95, 0.2, faintOpt, -1.6, -0.5),
    mk([['μ, ν = 0, 1, 2, 3', 'n']], -0.75, 0.18, faintOpt, -1.2, 0.6),
    mk([['A, B = 0, …, 4', 'n']], 1.3, 0.18, faintOpt, -2.4, 0.9),
    mk([['g', 'n'], ['AB', 'sub']], -1.05, 0.22, faintOpt, -2.0, -0.7),
  ];
  faint.forEach((f) => (f.material.userData.base = 0.28));

  // lattice
  const SP = 0.8, N = 3;
  const lattice = new Lines(3 * 49 * 12, { width: 1.3, vertexColors: true }); scene.add(lattice.obj);
  const rings = new Lines(40 * 40, { width: 2.2, vertexColors: true }); scene.add(rings.obj);
  const tube = new Lines(12000, { width: 1.4, vertexColors: true }); scene.add(tube.obj);
  const arc = new Lines(80, { color: hdr(0xffd890, 3.0), width: 4.2 }); scene.add(arc.obj);
  const marker = glowSprite(hdr(0xfff0c8, 2.2), 0.09, 0); scene.add(marker);
  const startTick = glowSprite(hdr(0x9fe8ff, 1.6), 0.05, 0); scene.add(startTick);
  const RR = 0.12;
  const ringPts = [];
  for (let i = -N; i <= N; i++) for (let j = -N; j <= N; j++) for (let k = -N; k <= N; k++) {
    const onAxis = j === 0 && k === 0; const near = Math.abs(i) <= 1 && Math.abs(j) <= 1 && Math.abs(k) <= 1;
    if (onAxis || near) ringPts.push([i * SP, j * SP, k * SP]);
  }
  const r = rng(9); ringPts.forEach((p) => p.push(r()));
  const ringAt = (c, phi) => v3(c[0], c[1] + RR * Math.cos(phi), c[2] + RR * Math.sin(phi));

  function update(t) {
    bgU.uTime.value = t;
    // equations
    const eo = sseg(t, 30.05, 30.6) * (1 - sseg(t, 31.9, 32.8));
    items.forEach((p, i) => { p.material.opacity = eo * sseg(t, 30.05 + i * 0.12, 30.55 + i * 0.12); p.position.z = 0.0 + Math.sin(t * 0.6 + i) * 0.01 - (1 - eo) * 0.25; });
    faint.forEach((p) => (p.material.opacity = 0.28 * eo));
    eqs.visible = eo > 0.001;
    // lattice
    const g = eseg(t, 32.0, 33.3), lf = 1 - sseg(t, 38.3, 39.4);
    lattice.begin();
    if (g > 0 && lf > 0) {
      const ext = N * SP * g;
      for (let a = -N; a <= N; a++) for (let b = -N; b <= N; b++) {
        const A = a * SP, B = b * SP;
        const f = Math.exp(-(A * A + B * B) / 3.0) * lf * 0.9;
        const c = new THREE.Color(0.25, 0.9, 1.6).multiplyScalar(f);
        const S = 6; for (let s = 0; s < S; s++) { const x0 = -ext + (2 * ext * s) / S, x1 = -ext + (2 * ext * (s + 1)) / S;
          const f0 = Math.exp(-(x0 * x0) / 5), f1 = Math.exp(-(x1 * x1) / 5);
          const c0 = c.clone().multiplyScalar(f0), c1 = c.clone().multiplyScalar(f1);
          lattice.seg(x0, A, B, x1, A, B, c0, c1); lattice.seg(A, x0, B, A, x1, B, c0, c1); lattice.seg(A, B, x0, A, B, x1, c0, c1); }
      }
    }
    lattice.end();
    rings.begin();
    for (const p of ringPts) {
      const d = Math.hypot(p[0], p[1], p[2]);
      const st = 32.7 + d * 0.35 + p[3] * 0.3; const gr = eseg(t, st, st + 0.6);
      if (gr <= 0) continue;
      const isO = d < 0.01;
      const fo = (isO ? 1 : (1 - sseg(t, 38.3, 39.3))) * (isO ? 1 : Math.exp(-d / 2.2));
      if (fo <= 0) continue;
      const c = new THREE.Color(2.2, 1.45, 0.5).multiplyScalar(fo * (isO ? 1.0 : 0.85));
      const n = 40; for (let s = 0; s < n * gr; s++) rings.add(ringAt(p, (s / n) * Math.PI * 2), ringAt(p, ((s + 1) / n) * Math.PI * 2), c, c);
    }
    rings.end();
    // marker
    const mk = eio2(seg(t, 35.4, 37.8));
    const phi = mk * Math.PI * 2;
    const mo = sseg(t, 35.2, 35.5) * (1 - sseg(t, 38.0, 38.6));
    marker.position.copy(ringAt([0, 0, 0], phi)); marker.material.opacity = mo;
    startTick.position.copy(ringAt([0, 0, 0], 0)); startTick.material.opacity = mo;
    arc.begin(); const na = 64; for (let s = 0; s < na; s++) { const a0 = (s / na) * phi, a1 = ((s + 1) / na) * phi; arc.add(ringAt([0, 0, 0], a0).multiplyScalar(1.0), ringAt([0, 0, 0], a1)); }
    arc.end(); arc.mat.opacity = mo * (1 - 0.6 * sseg(t, 37.8, 38.2));
    // tube (line x circle)
    const to = sseg(t, 38.1, 39.0);
    tube.begin();
    if (to > 0) {
      const camD = camera.position.length();
      const dim = 1 / (1 + camD / 25);
      const ext = 60, step = 0.25;
      for (let x = -ext; x <= ext; x += step) {
        const f = to * Math.exp(-Math.abs(x) / 30) * 1.2 * dim; const c = new THREE.Color(0.4, 1.3, 2.0).multiplyScalar(f);
        const n = 16; for (let s = 0; s < n; s++) tube.add(ringAt([x, 0, 0], (s / n) * Math.PI * 2), ringAt([x, 0, 0], ((s + 1) / n) * Math.PI * 2), c, c);
      }
      for (let s = 0; s < 12; s++) { const p0 = ringAt([-ext, 0, 0], (s / 12) * Math.PI * 2), p1 = ringAt([ext, 0, 0], (s / 12) * Math.PI * 2);
        const c = new THREE.Color(0.5, 1.4, 2.2).multiplyScalar(to * 0.8); tube.add(p0, p1, c, c); }
    }
    tube.end();
    dst.material.opacity = 0.4 * (1 - sseg(t, 38, 39));

    // camera
    let dir, dist, tgt = v3(0, 0, 0);
    if (t < 32) { dir = v3(0, 0.0, 1); dist = 4.2; tgt = v3(lerp(-0.08, 0.08, seg(t, 30, 32)), 0.12, 0); camera.position.set(tgt.x * 0.5, 0.12, 4.2); camera.lookAt(tgt); }
    else {
      const k = eseg(t, 32, 35.0);
      const d0 = v3(-0.02, 0.0, 1).normalize(), d1 = v3(1, 0.22, 0.38).normalize(), d2 = v3(0.55, 0.3, 1).normalize(), d3 = v3(0.0, 0.03, 1).normalize();
      if (t < 35) { dir = d0.clone().lerp(d1, k).normalize(); dist = loglerp(4.2, 0.62, k); tgt = v3(lerp(0.08, 0, k), lerp(0.12, 0, k), 0); }
      else if (t < 38) { const k2 = eseg(t, 35, 38); dir = d1.clone().lerp(d2, k2).normalize(); dist = lerp(0.62, 0.7, k2); }
      else { const k3 = eseg(t, 38, 40.0); dir = d2.clone().lerp(d3, Math.min(1, k3 * 1.4)).normalize(); dist = loglerp(0.7, 230, Math.pow(k3, 1.15)); }
      camera.position.copy(dir.multiplyScalar(dist)).add(tgt); camera.lookAt(tgt);
    }
    return { scene, camera, bloom: [0.9, 0.5, 0.65] };
  }
  return { update };
}
function eio2(x) { return x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2; }
