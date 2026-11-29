import * as THREE from 'three';
import { W, H, NOISE, Lines, fsQuad, glowSprite, glowTex, starField, tesseract, project4, seg, sseg, eseg, lerp, hdr, v3, rng, noiseCanvas } from './lib.js';
import { makeEarth } from './shared.js';

function concreteTex() {
  const { c } = noiseCanvas(512, 512, 12, (d, w, h, r) => {
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; const seam = (x % 256 < 2 || y % 128 < 2) ? 0.7 : 1;
      const v = (0.62 + 0.08 * r() + 0.05 * Math.sin(x * 0.05 + y * 0.02)) * seam; d[i] = 200 * v; d[i + 1] = 198 * v; d[i + 2] = 192 * v; d[i + 3] = 255; } });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function holeTex() {
  const c = document.createElement('canvas'); c.width = c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#3a3d42'; g.fillRect(0, 0, 256, 256);
  for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { g.fillStyle = '#0c0d0f'; g.beginPath(); g.arc(16 + x * 32, 16 + y * 32, 4.5, 0, 7); g.fill(); g.strokeStyle = 'rgba(160,170,180,0.35)'; g.lineWidth = 1; g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
const BG_DARK = NOISE + `uniform vec2 uRes; uniform float uTime; uniform vec3 uA, uB; varying vec2 vUv;
void main(){ vec2 p=(gl_FragCoord.xy-0.5*uRes)/uRes.x; vec3 c=mix(uA,uB,exp(-dot(p,p)*2.5));
  for(int i=0;i<18;i++){ float fi=float(i); vec2 q=vec2(hash13(vec3(fi,1.,2.))-0.5,hash13(vec3(fi,3.,4.))-0.5)*vec2(1.0,1.7);
    float r=0.02+0.03*hash13(vec3(fi,5.,6.)); float d=length(p-q); c+=mix(vec3(0.1,0.5,0.9),vec3(0.9,0.7,0.4),step(0.75,hash13(vec3(fi,9.,9.))))*smoothstep(r,r*0.8,d)*0.08; }
  gl_FragColor=vec4(c,1.0); }`;

export function buildS6(ctx) {
  // ================= tunnel =================
  const st = new THREE.Scene(); st.environment = ctx.envTex; st.fog = new THREE.FogExp2(0x0b1016, 0.035); st.background = new THREE.Color(0x0b1016);
  const ct = new THREE.PerspectiveCamera(40, W / H, 0.05, 200);
  const ctex = concreteTex(); ctex.repeat.set(10, 40);
  const tun = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, 130, 48, 1, true), new THREE.MeshStandardMaterial({ map: ctex, roughness: 0.92, side: THREE.BackSide, envMapIntensity: 0.2 }));
  tun.rotation.x = Math.PI / 2; tun.position.z = -60; st.add(tun);
  const ftex = concreteTex(); ftex.repeat.set(2, 60);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 130), new THREE.MeshStandardMaterial({ map: ftex, color: 0x8a9096, roughness: 0.35, metalness: 0.1, envMapIntensity: 0.5 }));
  floor.rotation.x = -Math.PI / 2; floor.position.set(0, -1.25, -60); st.add(floor);
  const yl = new THREE.Mesh(new THREE.PlaneGeometry(0.06, 130), new THREE.MeshStandardMaterial({ color: 0xd8b020, roughness: 0.5 }));
  yl.rotation.x = -Math.PI / 2; yl.position.set(-0.55, -1.245, -60); st.add(yl);
  const NM = 38;
  const magM = new THREE.MeshStandardMaterial({ color: 0x1d4fc4, roughness: 0.32, metalness: 0.35, envMapIntensity: 0.9 });
  const mags = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.34, 0.34, 3.0, 40), magM, NM);
  const flM = new THREE.MeshStandardMaterial({ color: 0xb9c0c8, roughness: 0.25, metalness: 1.0 });
  const fls = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.37, 0.37, 0.12, 40), flM, NM * 2);
  const stM = new THREE.MeshStandardMaterial({ color: 0x6b7178, roughness: 0.6, metalness: 0.4 });
  const sts = new THREE.InstancedMesh(new THREE.BoxGeometry(0.3, 0.6, 0.35), stM, NM * 2);
  const lightM = new THREE.MeshBasicMaterial({ color: hdr(0xeef6ff, 3.2) });
  const lights = new THREE.InstancedMesh(new THREE.BoxGeometry(0.16, 0.05, 1.3), lightM, 26);
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0)), one = v3(1, 1, 1);
  for (let i = 0; i < NM; i++) { const z = -1 - i * 3.25;
    mags.setMatrixAt(i, m4.compose(v3(0.6, -0.42, z), q, one));
    fls.setMatrixAt(i * 2, m4.compose(v3(0.6, -0.42, z + 1.52), q, one)); fls.setMatrixAt(i * 2 + 1, m4.compose(v3(0.6, -0.42, z - 1.52), q, one));
    sts.setMatrixAt(i * 2, m4.compose(v3(0.6, -0.97, z + 1.0), new THREE.Quaternion(), one)); sts.setMatrixAt(i * 2 + 1, m4.compose(v3(0.6, -0.97, z - 1.0), new THREE.Quaternion(), one)); }
  for (let i = 0; i < 26; i++) lights.setMatrixAt(i, m4.compose(v3(0, 2.02, -i * 5), new THREE.Quaternion(), one));
  st.add(mags, fls, sts, lights);
  const trayM = new THREE.MeshStandardMaterial({ color: 0x8d949b, roughness: 0.45, metalness: 0.8 });
  for (const [x, y] of [[-1.72, 0.55], [-1.6, 1.0], [1.65, 0.95]]) { const tr = new THREE.Mesh(new THREE.BoxGeometry(0.32, 0.06, 130), trayM); tr.position.set(x, y, -60); st.add(tr); }
  const pipeM = new THREE.MeshStandardMaterial({ color: 0xc8ccd0, roughness: 0.3, metalness: 0.9 });
  for (const [x, y, r] of [[1.75, 0.35, 0.06], [1.82, 0.15, 0.045], [-1.85, 0.2, 0.05]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(r, r, 130, 16), pipeM); p.rotation.x = Math.PI / 2; p.position.set(x, y, -60); st.add(p); }
  st.add(new THREE.HemisphereLight(0xcfe0ff, 0x30343a, 0.5));
  const plights = []; for (let i = 0; i < 4; i++) { const l = new THREE.PointLight(0xeaf2ff, 6, 9, 1.6); st.add(l); plights.push(l); }

  function updT(t) {
    const k = seg(t, 50, 51.9); const e = k * k * (3 - 2 * k) * 0.35 + k * 0.65;
    const z = lerp(1.5, -36, e);
    ct.position.set(-0.3, 0.12, z); ct.lookAt(0.12, -0.12, z - 10);
    plights.forEach((l, i) => { const lz = Math.floor((z - 2 - i * 5) / 5) * 5; l.position.set(0, 1.8, lz); });
    return { scene: st, camera: ct, bloom: [0.6, 0.45, 0.85], exposure: 1.0, flash: 0.75 * sseg(t, 51.55, 51.85) };
  }

  // ================= detector =================
  const sd = new THREE.Scene(); sd.environment = ctx.envTex; sd.background = new THREE.Color(0x05080c);
  const cd = new THREE.PerspectiveCamera(42, W / H, 0.05, 200);
  const ring = (n, r, w, th, depth, mat, z0 = 0, rot = 0) => { const im = new THREE.InstancedMesh(new THREE.BoxGeometry(w, th, depth), mat, n);
    for (let i = 0; i < n; i++) { const a = (i / n) * Math.PI * 2 + rot; const qq = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, a - Math.PI / 2));
      im.setMatrixAt(i, m4.compose(v3(Math.cos(a) * r, Math.sin(a) * r, z0), qq, one)); } sd.add(im); return im; };
  const silM = new THREE.MeshStandardMaterial({ color: 0x2b3854, roughness: 0.22, metalness: 0.7 });
  const ecalM = new THREE.MeshStandardMaterial({ color: 0xa9c4d8, roughness: 0.12, metalness: 0.35, envMapIntensity: 1.4 });
  const hcalM = new THREE.MeshStandardMaterial({ color: 0xc2903c, roughness: 0.32, metalness: 0.95 });
  const solM = new THREE.MeshStandardMaterial({ color: 0xd5dbe2, roughness: 0.2, metalness: 1.0, side: THREE.DoubleSide });
  const yokeM = new THREE.MeshStandardMaterial({ color: 0x8a2222, roughness: 0.5, metalness: 0.5 });
  const chM = new THREE.MeshStandardMaterial({ color: 0xc9ced4, roughness: 0.3, metalness: 0.95 });
  [[12, 0.22], [20, 0.38], [28, 0.55]].forEach(([n, r], i) => ring(n, r, 2 * Math.PI * r / n * 1.05, 0.014, 4.0, silM, 0, i * 0.1));
  ring(64, 0.84, 0.075, 0.22, 4.6, ecalM);
  ring(32, 1.3, 0.25, 0.46, 4.8, hcalM);
  const sol = new THREE.Mesh(new THREE.CylinderGeometry(1.72, 1.72, 5.0, 96, 1, true), solM); sol.rotation.x = Math.PI / 2; sd.add(sol);
  const sol2 = new THREE.Mesh(new THREE.RingGeometry(1.6, 1.74, 96), solM); sol2.position.z = 2.5; sd.add(sol2);
  [1.95, 2.4, 2.85, 3.3].forEach((r, i) => { ring(12, r, (2 * Math.PI * r) / 12 * 0.93, 0.16, 5.2, i % 2 ? chM : yokeM, 0, Math.PI / 12);
    ring(12, r + 0.11, (2 * Math.PI * r) / 12 * 0.9, 0.04, 5.25, chM, 0, Math.PI / 12); });
  const spokes = ring(24, 2.65, 0.035, 1.9, 0.05, chM, 2.66); spokes.rotation.z = 0;
  const pipe = new THREE.Mesh(new THREE.CylinderGeometry(0.035, 0.035, 30, 24), new THREE.MeshStandardMaterial({ color: 0xe0e4e8, metalness: 1, roughness: 0.15 })); pipe.rotation.x = Math.PI / 2; sd.add(pipe);
  sd.add(new THREE.HemisphereLight(0xcfe6ff, 0x1a1e24, 0.25));
  const dl1 = new THREE.PointLight(0xdfefff, 5, 20, 1.5); dl1.position.set(0, 1.2, 6.5); sd.add(dl1);
  const dl2 = new THREE.PointLight(0x7fc0ff, 3.5, 20, 1.5); dl2.position.set(-2.5, -2, 5); sd.add(dl2);
  const tracks = new Lines(2000, { width: 2.8, vertexColors: true, depthTest: false }); sd.add(tracks.obj); tracks.obj.renderOrder = 10;
  const flashS = glowSprite(hdr(0xffffff, 3), 0.5, 0); flashS.material.depthTest = false; flashS.renderOrder = 11; flashS.position.set(0, 0, 2.7); sd.add(flashS);
  const deps = []; for (let i = 0; i < 26; i++) { const s = glowSprite(hdr(0xffd060, 1.6), 0.14, 0); s.material.depthTest = false; s.renderOrder = 11; sd.add(s); deps.push(s); }
  const rr = rng(1234); const TR = [];
  for (let i = 0; i < 26; i++) { const muon = i < 2; TR.push({ q: rr() < 0.5 ? 1 : -1, rho: muon ? 30 : 0.5 + rr() * 4, phi: rr() * Math.PI * 2, tl: (rr() - 0.5) * 0.5, rmax: muon ? 3.4 : (rr() < 0.75 ? 0.82 : 1.3), gold: rr() < 0.5 }); }
  function updD(t) {
    const k = seg(t, 51.8, 53.0);
    cd.position.set(0.25 * (1 - k), 0.15 * (1 - k), lerp(8.2, 5.4, eseg(t, 51.8, 53.0)));
    cd.up.set(Math.sin(k * 0.25), Math.cos(k * 0.25), 0); cd.lookAt(0, 0, 0);
    const tc = 52.15, dt = t - tc;
    flashS.material.opacity = dt > 0 ? Math.exp(-dt * 8) : 0; flashS.scale.setScalar(0.4 + 1.2 * Math.max(0, dt));
    tracks.begin();
    TR.forEach((tr, i) => {
      if (dt <= 0) { deps[i].material.opacity = 0; return; }
      const smax = dt * 9; let prev = null, done = false, last = null; const N = 60;
      for (let j = 0; j <= N; j++) { const s = (j / N) * Math.min(smax, 6);
        const a = tr.phi + tr.q * s / tr.rho; const x = tr.rho * tr.q * (Math.sin(a) - Math.sin(tr.phi)), y = -tr.rho * tr.q * (Math.cos(a) - Math.cos(tr.phi));
        if (Math.hypot(x, y) > tr.rmax) { done = true; break; }
        const p = v3(x, y, 2.7 + s * tr.tl * 0.2);
        const f = Math.exp(-Math.max(0, dt - 0.5) * 1.2);
        const c = tr.gold ? new THREE.Color(2.4, 1.6, 0.5).multiplyScalar(f) : new THREE.Color(0.4, 1.5, 2.4).multiplyScalar(f);
        if (prev) tracks.add(prev, p, c, c); prev = p; last = p; }
      if (done && last) { deps[i].position.copy(last); deps[i].material.opacity = Math.min(1, deps[i].material.opacity + 0.25) * Math.exp(-Math.max(0, dt - 0.5)); deps[i].material.opacity = 0.9 * Math.exp(-Math.max(0, dt - 0.4) * 1.0); } else deps[i].material.opacity = 0;
    });
    tracks.end();
    return { scene: sd, camera: cd, bloom: [0.8, 0.5, 0.8], exposure: 0.85, flash: 0.6 * (1 - sseg(t, 51.8, 52.05)) };
  }

  // ================= lab =================
  const sl = new THREE.Scene(); sl.environment = ctx.envTex;
  const cl = new THREE.PerspectiveCamera(30, W / H, 0.02, 100);
  const lbg = { uRes: { value: new THREE.Vector2(W, H) }, uTime: { value: 0 }, uA: { value: new THREE.Color(0.006, 0.01, 0.016) }, uB: { value: new THREE.Color(0.03, 0.05, 0.08) } };
  sl.add(fsQuad(BG_DARK, lbg));
  const ht = holeTex(); ht.repeat.set(12, 6.4);
  const table = new THREE.Mesh(new THREE.BoxGeometry(3, 0.12, 1.6), new THREE.MeshStandardMaterial({ map: ht, roughness: 0.38, metalness: 0.6, envMapIntensity: 0.6 }));
  table.position.y = -0.62; sl.add(table);
  const steel = new THREE.MeshStandardMaterial({ color: 0xc9cfd6, roughness: 0.18, metalness: 1.0, envMapIntensity: 1.3 });
  const cyl = (r, h, y, m = steel, seg2 = 64) => { const c = new THREE.Mesh(new THREE.CylinderGeometry(r, r, h, seg2), m); c.position.y = y; sl.add(c); return c; };
  cyl(0.44, 0.06, -0.53); cyl(0.42, 0.04, -0.48); cyl(0.44, 0.06, 0.46); cyl(0.42, 0.04, 0.41); cyl(0.07, 0.36, 0.67); cyl(0.11, 0.04, 0.86);
  for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI * 2; const b = new THREE.Mesh(new THREE.CylinderGeometry(0.012, 0.012, 0.1, 12), steel); b.position.set(Math.cos(a) * 0.4, 0.46, Math.sin(a) * 0.4); sl.add(b); }
  const glassM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: 'varying vec3 vN; varying vec3 vW; void main(){ vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `varying vec3 vN; varying vec3 vW; void main(){ vec3 V=normalize(cameraPosition-vW); float f=pow(1.0-abs(dot(normalize(vN),V)),3.0);
      float streak=smoothstep(0.97,1.0,sin(atan(vW.z,vW.x)*3.0+1.2))*0.08; gl_FragColor=vec4(vec3(0.55,0.8,1.0)*(f*0.9+streak+0.015),1.0); }` });
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(0.38, 0.38, 0.9, 96, 1, true), glassM); glass.position.y = -0.03; sl.add(glass);
  const fiber = new Lines(4, { color: hdr(0xffffff, 1.2), width: 1.2 }); sl.add(fiber.obj);
  const pend = new THREE.Group(); pend.position.y = 0.02; sl.add(pend);
  const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, 0.34, 16), steel); bar.rotation.z = Math.PI / 2; pend.add(bar);
  const goldM = new THREE.MeshStandardMaterial({ color: 0xe0b050, metalness: 1, roughness: 0.18 });
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.022, 32, 16), goldM); b.position.x = s * 0.17; pend.add(b); }
  const mirror = new THREE.Mesh(new THREE.BoxGeometry(0.045, 0.045, 0.004), new THREE.MeshStandardMaterial({ color: 0xffffff, metalness: 1, roughness: 0.02 })); mirror.position.set(0, -0.05, 0.004); pend.add(mirror);
  const wM = new THREE.MeshStandardMaterial({ color: 0x3a3d42, metalness: 1, roughness: 0.3 });
  const attr = new THREE.Group(); attr.position.y = 0.02; sl.add(attr);
  for (const s of [-1, 1]) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.062, 40, 24), wM); b.position.set(s * 0.2, 0, s * 0.11); attr.add(b); }
  const laser = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.08, 0.08), new THREE.MeshStandardMaterial({ color: 0x15171a, roughness: 0.4, metalness: 0.5 })); laser.position.set(0.85, -0.03, 0.75); laser.rotation.y = -0.6; sl.add(laser);
  const det = new THREE.Mesh(new THREE.BoxGeometry(0.12, 0.1, 0.06), new THREE.MeshStandardMaterial({ color: 0x15171a, roughness: 0.4, metalness: 0.5 })); det.position.set(-0.85, -0.03, 0.75); det.rotation.y = 0.6; sl.add(det);
  const beam = new Lines(4, { color: hdr(0xff2a1a, 2.4), width: 2.2 }); sl.add(beam.obj);
  const spot1 = glowSprite(hdr(0xff3020, 1.2), 0.05, 1); sl.add(spot1);
  const led = []; for (let i = 0; i < 6; i++) { const s = glowSprite(hdr(i % 2 ? 0x40d0ff : 0x60ff90, 1.0), 0.03, 1); s.position.set(-1.1 + i * 0.05, -0.45, -0.6); sl.add(s); led.push(s); }
  const rack = new THREE.Mesh(new THREE.BoxGeometry(0.5, 0.25, 0.3), new THREE.MeshStandardMaterial({ color: 0x2a2e34, roughness: 0.5, metalness: 0.6 })); rack.position.set(-0.95, -0.43, -0.45); sl.add(rack);
  sl.add(new THREE.HemisphereLight(0xbfd8ff, 0x101418, 0.35));
  const key = new THREE.SpotLight(0xffffff, 9, 6, 0.6, 0.6, 1.2); key.position.set(0.4, 2.2, 0.8); key.target.position.set(0, -0.2, 0); sl.add(key, key.target);
  const rimL = new THREE.PointLight(0x6fc8ff, 4, 5, 1.5); rimL.position.set(-1.2, 0.6, -1.0); sl.add(rimL);
  function updL(t) {
    lbg.uTime.value = t;
    const ang = 0.05 * Math.sin((t - 53) * 1.3); pend.rotation.y = ang; attr.rotation.y = 0.35 + (t - 53) * 0.05;
    fiber.begin(); fiber.add(v3(0, 0.41, 0), v3(0, 0.02, 0)); fiber.end();
    const M = v3(0, -0.03, 0.006); const L0 = laser.position.clone().add(v3(-0.08, 0, -0.05));
    const inc = M.clone().sub(L0).normalize(); const n = v3(Math.sin(ang), 0, Math.cos(ang)); const refl = inc.clone().addScaledVector(n, -2 * inc.dot(n));
    beam.begin(); beam.add(L0, M); beam.add(M, M.clone().addScaledVector(refl, 1.15)); beam.end();
    spot1.position.copy(M);
    const k = eseg(t, 53.0, 55.5);
    cl.position.set(lerp(-0.9, 0.45, k), lerp(0.32, 0.2, k), lerp(2.5, 2.25, k)); cl.lookAt(lerp(-0.1, 0.05, k), -0.04, 0);
    return { scene: sl, camera: cl, bloom: [0.7, 0.45, 0.8], exposure: 1.05 };
  }

  // ================= cosmos =================
  const sc = new THREE.Scene();
  const cc = new THREE.PerspectiveCamera(35, W / H, 0.01, 5000);
  const CD = v3(0, 0.42, 1).normalize(); cc.position.copy(CD).multiplyScalar(10); cc.lookAt(0, 0, 0);
  const sky = starField(6000, 900, 77, { size: 1.8, bright: 0.9 }); sc.add(sky);
  const LY = 1.485e9, AU = 23481;
  const Sg = new THREE.Vector3(0, 0, 0); const Gc = new THREE.Vector3(-26000 * LY * Math.cos(2.2), 0, -26000 * LY * Math.sin(2.2));
  const earthAng = -1.07; const Eg = Sg.clone().add(v3(AU * Math.cos(earthAng), 0, AU * Math.sin(earthAng)));
  const earth = makeEarth(ctx.tex); sc.add(earth);
  const Mg = Eg.clone().addScaledVector(CD, 1.0);
  // micro structure
  const micro = new Lines(64, { width: 2.2, vertexColors: true }); sc.add(micro.obj);
  const microGlow = glowSprite(hdr(0xcff2ff, 1.4), 0.6, 1); sc.add(microGlow);
  // sun + planets
  const sunS = glowSprite(hdr(0xfff1d0, 0.9), 1, 1); sc.add(sunS);
  const orbits = new Lines(8 * 128, { width: 1.3, vertexColors: true }); sc.add(orbits.obj);
  const PL = [[0.39, 0xbfb6a8], [0.72, 0xf0d9a8], [1.0, 0x6fd8ff], [1.52, 0xff9b6b], [5.2, 0xf1c48a], [9.54, 0xeadcab], [19.2, 0xa9e3ea], [30.1, 0x6f8fff]];
  const pdots = PL.map(([a, c], i) => { const s = glowSprite(hdr(c, i === 2 ? 2.2 : 1.4), 0.09, 1); sc.add(s); return { a, ang: i === 2 ? earthAng : 0.7 + i * 1.9, s }; });
  // galaxy
  const NGX = 90000, gr = rng(2024); const gp = new Float32Array(NGX * 3), gc = new Float32Array(NGX * 3); const RG = 5e4 * LY;
  for (let i = 0; i < NGX; i++) {
    let x, y, z, c;
    if (i < NGX * 0.22) { const r = Math.abs(gaussian(gr)) * 0.13 * RG; const th = gr() * Math.PI * 2; x = r * Math.cos(th); z = r * Math.sin(th) * 0.9; y = gaussian(gr) * 0.05 * RG * Math.exp(-r / (0.1 * RG));
      c = [1.0, 0.82, 0.58]; }
    else { const arm = Math.floor(gr() * 4); const r = (0.1 + 0.9 * Math.pow(gr(), 0.85)) * RG; const pitch = 0.22;
      const th = arm * Math.PI / 2 + Math.log(r / (0.1 * RG)) / Math.tan(pitch) + gaussian(gr) * (arm % 2 ? 0.45 : 0.25);
      x = r * Math.cos(th); z = r * Math.sin(th); y = gaussian(gr) * 0.012 * RG;
      const pr = gr(); c = pr < 0.04 ? [1.0, 0.45, 0.6] : pr < 0.5 ? [0.65, 0.78, 1.0] : [0.95, 0.92, 1.0]; }
    const b = 0.25 + 0.75 * Math.pow(gr(), 2.2);
    gp[i * 3] = x; gp[i * 3 + 1] = y; gp[i * 3 + 2] = z; gc[i * 3] = c[0] * b; gc[i * 3 + 1] = c[1] * b; gc[i * 3 + 2] = c[2] * b;
  }
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.BufferAttribute(gp, 3)); gg.setAttribute('color', new THREE.BufferAttribute(gc, 3));
  const gm = new THREE.PointsMaterial({ size: 2.8, sizeAttenuation: false, vertexColors: true, map: glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 1 });
  const galaxy = new THREE.Points(gg, gm); galaxy.frustumCulled = false; sc.add(galaxy);
  const core = glowSprite(hdr(0xffe0b0, 1.2), 1, 1); sc.add(core);
  const hyper = new Lines(64, { width: 1.6, vertexColors: true }); sc.add(hyper.obj);
  const T4 = tesseract();
  const keys = [[55.3, Math.log(2.5e-6)], [55.7, Math.log(6e-6)], [56.1, Math.log(0.4)], [56.7, Math.log(150)], [57.35, Math.log(2e5)], [57.75, Math.log(3e9)], [58.3, Math.log(2.3e14)], [60.0, Math.log(3.3e14)]];
  const pw = (t) => { if (t <= keys[0][0]) return keys[0][1]; for (let i = 0; i < keys.length - 1; i++) if (t <= keys[i + 1][0]) return lerp(keys[i][1], keys[i + 1][1], (t - keys[i][0]) / (keys[i + 1][0] - keys[i][0])); return keys[keys.length - 1][1]; };
  const logD = (t) => { let s = 0; const n = 9; for (let i = 0; i < n; i++) s += pw(t + ((i / (n - 1)) - 0.5) * 0.36); return s / n; };
  const lseg = (D, a, b) => sseg(Math.log(D), Math.log(a), Math.log(b));
  function updC(t) {
    const D = Math.exp(logD(t)); const K = 10 / D;
    const kf1 = lseg(D, 2e4, 2e5), kf2 = lseg(D, 2e10, 1e12);
    const focus = Mg.clone().lerp(Eg, lseg(D, 1e-3, 1)).lerp(Sg, kf1).lerp(Gc, kf2);
    const R = (p) => p.clone().sub(focus).multiplyScalar(K);
    // micro
    const mo = 1 - lseg(D, 3e-5, 4e-4);
    micro.begin();
    if (mo > 0) { const ang = { xw: t * 0.7, yw: t * 0.45, zw: t * 0.3, xy: 0.4, xz: 0.3 }; const s = 0.9e-6 * K; const c = R(Mg);
      for (const [i, j] of T4.e) { const a = project4(T4.v[i], ang).multiplyScalar(s).add(c), b = project4(T4.v[j], ang).multiplyScalar(s).add(c);
        const ca = new THREE.Color(0.4, 1.4, 2.2).multiplyScalar(mo), cb = new THREE.Color(1.1, 0.7, 2.2).multiplyScalar(mo); micro.add(a, b, ca, cb); } }
    micro.end(); microGlow.position.copy(R(Mg)); microGlow.material.opacity = mo * 0.6; microGlow.scale.setScalar(Math.min(3, 2.5e-6 * K));
    // earth
    const eo = lseg(D, 2e-5, 2e-4) * (1 - lseg(D, 2e3, 2e4));
    earth.visible = eo > 0.001; earth.position.copy(R(Eg)); earth.scale.setScalar(K);
    earth.userData.uniforms.uAlpha.value = eo; earth.userData.uniforms.uSun.value.copy(Sg.clone().sub(Eg).normalize());
    earth.userData.earth.rotation.y = 4.08;
    // sun + orbits
    const so = lseg(D, 20, 800) * (1 - lseg(D, 5e10, 5e11));
    sunS.position.copy(R(Sg)); sunS.scale.setScalar(Math.max(109 * K * 6, 0.6)); sunS.material.opacity = so;
    const oo = lseg(D, 150, 2e3) * (1 - lseg(D, 2e7, 5e8));
    orbits.begin();
    if (oo > 0) for (const [a] of PL) { const r = a * AU; const c = new THREE.Color(1.6, 1.15, 0.5).multiplyScalar(oo * 0.55);
      for (let i = 0; i < 128; i++) { const a0 = (i / 128) * Math.PI * 2, a1 = ((i + 1) / 128) * Math.PI * 2;
        orbits.add(R(Sg.clone().add(v3(r * Math.cos(a0), 0, r * Math.sin(a0)))), R(Sg.clone().add(v3(r * Math.cos(a1), 0, r * Math.sin(a1)))), c, c); } }
    orbits.end();
    pdots.forEach((p, i) => { const pos = Sg.clone().add(v3(p.a * AU * Math.cos(p.ang + t * 0.02 / Math.pow(p.a, 1.5)), 0, p.a * AU * Math.sin(p.ang + t * 0.02 / Math.pow(p.a, 1.5))));
      if (i === 2) pos.copy(Eg); p.s.position.copy(R(pos)); p.s.material.opacity = i === 2 ? lseg(D, 60, 600) * (1 - lseg(D, 1e7, 5e8)) : oo * 0.8; });
    // galaxy
    const go = lseg(D, 1e9, 1e11);
    galaxy.visible = go > 0.001; gm.opacity = go; galaxy.position.copy(R(Gc)); galaxy.scale.setScalar(K); galaxy.rotation.y = -(t - 55.5) * 0.012;
    core.position.copy(R(Gc)); core.scale.setScalar(0.3 * RG * K * 2.2); core.material.opacity = go * 0.5 * lseg(D, 6e13, 2.2e14);
    // hypothetical projection
    const ho = sseg(t, 58.0, 59.2) * (1 - sseg(t, 59.5, 60));
    hyper.begin();
    if (ho > 0) { const ang = { xw: 0.5 + t * 0.12, yw: 0.3 + t * 0.07, zw: t * 0.05, xy: 0.3, xz: 0.5 };
      for (const [i, j] of T4.e) { const a = project4(T4.v[i], ang).multiplyScalar(1.05), b = project4(T4.v[j], ang).multiplyScalar(1.05);
        hyper.add(a, b, new THREE.Color(0.3, 0.9, 1.5).multiplyScalar(ho * 0.3), new THREE.Color(0.9, 0.5, 1.6).multiplyScalar(ho * 0.3)); } }
    hyper.end();
    cc.position.copy(CD).multiplyScalar(10 + 0.6 * sseg(t, 58, 60)); cc.lookAt(0, 0, 0);
    return { scene: sc, camera: cc, bloom: [0.75, 0.3, 0.6], exposure: 1.0 };
  }
  return { update: (t) => (t < 51.8 ? updT(t) : t < 53.05 ? updD(t) : t < 55.5 ? updL(t) : updC(t)) };
}
function gaussian(r) { let u = 0, v = 0; while (u === 0) u = r(); while (v === 0) v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
