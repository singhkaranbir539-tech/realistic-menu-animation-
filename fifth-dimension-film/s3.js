import * as THREE from 'three';
import { W, H, Lines, fsQuad, glowSprite, starField, seg, sseg, eseg, lerp, hdr, v3, setOpacity, noiseCanvas } from './lib.js';
import { makeClock, makeEarth } from './shared.js';
import { BG_NAVY, letterSprite } from './s2.js';

function wordSprite(txt, color, h = 0.12) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 128; const g = c.getContext('2d');
  g.font = '600 64px Inter'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = color; g.shadowColor = color; g.shadowBlur = 14; g.fillText(txt, 256, 66);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false })); s.scale.set(h * 4, h, 1); return s;
}

export function makeSatellite() {
  const g = new THREE.Group();
  const foil = new THREE.MeshStandardMaterial({ color: 0xd4a94a, metalness: 1, roughness: 0.32 });
  const { c } = noiseCanvas(256, 128, 5, (d, w, h) => { for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; const line = (x % 32 < 2 || y % 32 < 2); d[i] = line ? 150 : 18; d[i + 1] = line ? 160 : 34; d[i + 2] = line ? 175 : 92; d[i + 3] = 255; } });
  const pt = new THREE.CanvasTexture(c); pt.colorSpace = THREE.SRGBColorSpace;
  const panelM = new THREE.MeshStandardMaterial({ map: pt, metalness: 0.5, roughness: 0.25, envMapIntensity: 1.5 });
  const body = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.05, 0.07), foil); g.add(body);
  for (const s of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.15, 0.002, 0.05), panelM); p.position.x = s * 0.105; g.add(p);
    const strut = new THREE.Mesh(new THREE.CylinderGeometry(0.002, 0.002, 0.03), foil); strut.rotation.z = Math.PI / 2; strut.position.x = s * 0.035; g.add(strut); }
  const dish = new THREE.Mesh(new THREE.SphereGeometry(0.022, 24, 12, 0, Math.PI * 2, 0, 1.0), new THREE.MeshStandardMaterial({ color: 0xe8e8e8, roughness: 0.4, side: THREE.DoubleSide }));
  dish.rotation.x = Math.PI; dish.position.z = -0.045; g.add(dish);
  return g;
}

export function buildS3(ctx) {
  // ---------- A: worldline ----------
  const sa = new THREE.Scene(); sa.environment = ctx.envTex;
  const ca = new THREE.PerspectiveCamera(35, W / H, 0.01, 200);
  const bgU = { uRes: { value: new THREE.Vector2(W, H) }, uTime: { value: 0 }, uK: { value: 1 } };
  sa.add(fsQuad(BG_NAVY, bgU));
  sa.add(new THREE.HemisphereLight(0x9fc8ff, 0x101820, 0.45));
  const cl1 = new THREE.PointLight(0xffd7a8, 1.6, 6, 1.5); cl1.position.set(0.6, 0.5, 1.2); sa.add(cl1);
  const clock = makeClock(); sa.add(clock);
  const C = v3(0, 0, -4.6);
  const slices = new Lines(80, { color: hdr(0x6fd8ff, 0.9), width: 1.6 }); sa.add(slices.obj);
  const wl = new Lines(200, { color: hdr(0xffc46a, 2.2), width: 3.2 }); sa.add(wl.obj);
  const tAxis = new Lines(4, { color: hdr(0xffc46a, 1.2), width: 2 }); sa.add(tAxis.obj);
  const ghosts = []; for (let k = 0; k < 7; k++) { const s = glowSprite(hdr(0x9fe8ff, 1.4), 0.16, 0); sa.add(s); ghosts.push(s); }
  const ghostBalls = []; const ballM = new THREE.MeshStandardMaterial({ color: 0x9fe8ff, emissive: 0x2a7fa0, roughness: 0.2, metalness: 0.2, transparent: true });
  for (let k = 0; k < 7; k++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.03, 24, 16), ballM.clone()); sa.add(b); ghostBalls.push(b); }
  const head = glowSprite(hdr(0xffe2a8, 2.0), 0.18, 0); sa.add(head);
  const timeWord = wordSprite('TIME', '#ffcf80', 0.07); sa.add(timeWord);
  const spaceWord = wordSprite('SPACE', '#9fe8ff', 0.07); sa.add(spaceWord);
  const xs = (tau) => 0.36 * Math.sin(0.75 * tau - 1.6) + 0.07 * tau - 0.18;
  const yAt = (tau) => -0.62 + 0.21 * tau;

  function updA(t) {
    bgU.uTime.value = t;
    clock.userData.setTime(t - 18.5);
    const k = 1 - Math.pow(1 - seg(t, 20.0, 22.0), 2.2);
    const cz = lerp(0.6, -0.9, k);
    ca.position.set(0, lerp(0, 0.35, k), cz);
    ca.lookAt(lerp(0, C.x, k), lerp(0, 0.05, k), C.z);
    const clockOp = sseg(cz, 0.05, 0.3);
    setOpacity(clock, clockOp);
    const reveal = seg(t, 20.15, 21.7) * 6.2;
    slices.begin(); wl.begin(); tAxis.begin();
    const cs = new THREE.Color();
    for (let i = 0; i < 7; i++) {
      const a = sseg(reveal, i - 0.2, i + 0.6);
      const y = yAt(i);
      if (a > 0) {
        cs.setRGB(0.4, 1.3, 2.0).multiplyScalar(0.55 * a);
        const w = 0.55, d = 0.32;
        const p = [v3(-w, y, -d), v3(w, y, -d), v3(w, y, d), v3(-w, y, d)].map((q) => q.add(C));
        for (let j = 0; j < 4; j++) slices.add(p[j], p[(j + 1) % 4], cs, cs);
      }
      ghosts[i].position.set(C.x + xs(i), y + C.y, C.z); ghosts[i].material.opacity = a * (i <= reveal - 1 ? 0.45 : 1.0);
      ghostBalls[i].position.copy(ghosts[i].position); ghostBalls[i].material.opacity = a; ghostBalls[i].visible = a > 0.01;
    }
    const N = 120; const tauMax = Math.max(0, reveal - 0.2);
    let prev = null;
    for (let j = 0; j <= N; j++) { const tau = (j / N) * 6; if (tau > tauMax) break; const p = v3(C.x + xs(tau), C.y + yAt(tau), C.z); if (prev) wl.add(prev, p); prev = p; }
    if (prev) { head.position.copy(prev); head.material.opacity = sseg(t, 20.2, 20.5); } else head.material.opacity = 0;
    const ao = sseg(t, 20.3, 20.9);
    tAxis.add(v3(C.x - 0.55, C.y - 0.72, C.z + 0.32), v3(C.x - 0.55, C.y - 0.72 + 1.34 * ao, C.z + 0.32));
    timeWord.position.set(C.x - 0.55, C.y + 0.72, C.z + 0.32); timeWord.material.opacity = ao;
    spaceWord.position.set(C.x + 0.4, C.y - 0.8, C.z + 0.32); spaceWord.material.opacity = ao;
    slices.end(); wl.end(); tAxis.end();
    return { scene: sa, camera: ca, bloom: [0.85, 0.5, 0.7] };
  }

  // ---------- B: Earth + spacetime grid ----------
  const sb = new THREE.Scene(); sb.environment = ctx.envTex;
  const cb = new THREE.PerspectiveCamera(35, W / H, 0.01, 1000);
  sb.add(starField(5000, 400, 31, { size: 2.0 }));
  const sunDir = v3(1, 0.22, 0.25).normalize();
  const earth = makeEarth(ctx.tex); earth.userData.uniforms.uSun.value.copy(sunDir); sb.add(earth);
  const sunL = new THREE.DirectionalLight(0xfff1dd, 3.0); sunL.position.copy(sunDir).multiplyScalar(10); sb.add(sunL);
  sb.add(new THREE.AmbientLight(0x223344, 0.4));
  const sunGlow = glowSprite(hdr(0xfff0d0, 4), 30, 1); sunGlow.position.copy(sunDir).multiplyScalar(160); sb.add(sunGlow);
  const NG = 41, EXT = 6, SEGS = 64;
  const grid = new Lines(NG * 2 * SEGS, { width: 1.5, vertexColors: true }); sb.add(grid.obj);
  const fine = new Lines(2 * 25 * 24, { width: 1.2, vertexColors: true }); sb.add(fine.obj);
  const orbit = new Lines(128, { color: hdr(0x6fd8ff, 0.5), width: 1.2 }); sb.add(orbit.obj);
  const trail = new Lines(80, { width: 2.6, vertexColors: true }); sb.add(trail.obj);
  const sat = makeSatellite(); sb.add(sat);
  const satGlow = glowSprite(hdr(0xffe0a0, 1.0), 0.12, 1); sb.add(satGlow);
  const inc = THREE.MathUtils.degToRad(18), RO = 1.6, OM = 0.75;
  const orbitPos = (a) => v3(RO * Math.cos(a), RO * Math.sin(a) * Math.sin(inc), -RO * Math.sin(a) * Math.cos(inc));
  let gk = 0;
  const gy = (x, z) => { const r = Math.hypot(x, z); const curved = -1.18 / Math.pow(1 + (r / 1.15) ** 2, 0.85); return lerp(-1.15, curved, gk); };
  const G = v3(3.0, 0, 2.4);

  function trackPose(t) {
    const a = 0.9 + OM * (t - 22); const s = orbitPos(a); const v = orbitPos(a + 0.01).sub(s).normalize();
    const n = s.clone().normalize();
    const pos = s.clone().addScaledVector(n, 0.5).add(v3(0, 0.2, 0)).addScaledVector(v, -0.95);
    const tgt = s.clone().addScaledVector(n, -0.12).addScaledVector(v, 0.1);
    return { pos, tgt };
  }
  function updB(t) {
    earth.userData.earth.rotation.y = -1.2 + t * 0.035;
    earth.userData.uniforms.uCloudRot.value = t * 0.0015;
    gk = eseg(t, 25.0, 27.6);
    const go = sseg(t, 22.3, 23.4);
    grid.begin(); const c = new THREE.Color();
    for (let i = 0; i < NG; i++) {
      const u = -EXT + (2 * EXT * i) / (NG - 1);
      for (let j = 0; j < SEGS; j++) {
        const a = -EXT + (2 * EXT * j) / SEGS, b = -EXT + (2 * EXT * (j + 1)) / SEGS;
        const f1 = Math.exp(-Math.hypot(u, a) / 4.2) * go, f2 = Math.exp(-Math.hypot(u, b) / 4.2) * go;
        const c1 = new THREE.Color(0.3, 1.1, 1.8).multiplyScalar(f1), c2 = new THREE.Color(0.3, 1.1, 1.8).multiplyScalar(f2);
        grid.seg(u, gy(u, a), a, u, gy(u, b), b, c1, c2);
        grid.seg(a, gy(a, u), u, b, gy(b, u), u, c1, c2);
      }
    }
    grid.end();
    // fine structure near G
    const fo = sseg(t, 28.5, 29.4); fine.begin();
    if (fo > 0) { const n = 25, e = 0.6, sp = (2 * e) / (n - 1);
      for (let i = 0; i < n; i++) for (let j = 0; j < 24; j++) {
        const u = -e + i * sp, a = -e + (j * 2 * e) / 24, b = -e + ((j + 1) * 2 * e) / 24;
        const cc = new THREE.Color(0.5, 1.4, 2.0).multiplyScalar(fo * 0.5 * Math.exp(-Math.hypot(u, a) * 1.5));
        fine.seg(G.x + u, gy(G.x + u, G.z + a) + 0.001, G.z + a, G.x + u, gy(G.x + u, G.z + b) + 0.001, G.z + b, cc, cc);
        fine.seg(G.x + a, gy(G.x + a, G.z + u) + 0.001, G.z + u, G.x + b, gy(G.x + b, G.z + u) + 0.001, G.z + u, cc, cc);
      } }
    fine.end();
    // satellite
    const ang = 0.9 + OM * (t - 22); const sp = orbitPos(ang);
    sat.position.copy(sp); sat.lookAt(0, 0, 0); satGlow.position.copy(sp);
    const so = sseg(t, 23.2, 24.0); setOpacity(sat, so); satGlow.material.opacity = 0.6 * so;
    orbit.begin(); for (let i = 0; i < 128; i++) orbit.add(orbitPos((i / 128) * Math.PI * 2), orbitPos(((i + 1) / 128) * Math.PI * 2)); orbit.end();
    orbit.mat.opacity = so * 0.6;
    trail.begin(); for (let i = 0; i < 60; i++) { const a0 = ang - (i / 60) * 1.4, a1 = ang - ((i + 1) / 60) * 1.4;
      const f0 = (1 - i / 60) * so, f1 = (1 - (i + 1) / 60) * so; trail.add(orbitPos(a0), orbitPos(a1), new THREE.Color(2.2, 1.5, 0.6).multiplyScalar(f0), new THREE.Color(2.2, 1.5, 0.6).multiplyScalar(f1)); }
    trail.end();
    // camera
    const az = THREE.MathUtils.degToRad(lerp(28, 46, seg(t, 22, 25))), el = THREE.MathUtils.degToRad(15), R = lerp(6.8, 6.0, seg(t, 22, 25));
    const wide = { pos: v3(Math.sin(az) * Math.cos(el) * R, Math.sin(el) * R, Math.cos(az) * Math.cos(el) * R), tgt: v3(0, -0.2, 0) };
    let pos = wide.pos, tgt = wide.tgt;
    if (t > 25) { const tr = trackPose(t); const k = eseg(t, 25, 26.0); pos = wide.pos.clone().lerp(tr.pos, k); tgt = wide.tgt.clone().lerp(tr.tgt, k); }
    if (t > 28) { const gp = v3(G.x, gy(G.x, G.z), G.z); const fp = gp.clone().add(v3(-0.05, 0.16, 0.22)); const k = eseg(t, 28, 29.85);
      const kk = Math.pow(k, 1.6); pos = pos.clone().lerp(fp, kk); tgt = tgt.clone().lerp(gp, Math.min(1, k * 1.4)); }
    cb.position.copy(pos); cb.lookAt(tgt);
    return { scene: sb, camera: cb, bloom: [0.7, 0.45, 0.8], exposure: 1.05 };
  }
  return { update: (t) => (t < 22 ? updA(t) : updB(t)) };
}
