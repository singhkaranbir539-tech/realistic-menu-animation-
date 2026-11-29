import * as THREE from 'three';
import { W, H, NOISE, Lines, fsQuad, seg, sseg, eseg, lerp, loglerp, hdr, v3, rng, setOpacity, orient } from './lib.js';

const BG_OUT = NOISE + `
uniform vec2 uRes; uniform float uTime, uBlend, uPan; varying vec2 vUv;
void main(){
  vec2 uv=gl_FragCoord.xy/uRes; vec2 p=vec2((uv.x-0.5)*uRes.x/uRes.y, uv.y-0.5); p.x+=uPan;
  vec3 sky=mix(vec3(1.0,0.78,0.48), vec3(0.55,0.66,0.70), smoothstep(-0.2,0.6,p.y));
  vec3 col=sky;
  float hill=-0.12+0.05*fbm(vec3(p.x*2.0,0.0,1.0));
  col=mix(col, vec3(0.45,0.47,0.36), smoothstep(hill+0.04, hill-0.04, p.y));
  float f=fbm(vec3(p*vec2(1.6,1.9)+vec2(3.0,0.0), 3.0));
  float fmask=smoothstep(0.42,0.66, f+0.28*(p.y-0.05)*sign(p.y)+0.12*smoothstep(0.3,0.6,abs(p.x+0.25)));
  vec3 folC=mix(vec3(0.05,0.09,0.03), vec3(0.32,0.38,0.10), fbm(vec3(p*3.0,5.0)));
  folC+=vec3(0.45,0.3,0.08)*smoothstep(0.55,0.75,fbm(vec3(p*2.5,8.0)))*0.5;
  col=mix(col, folC, fmask*0.9);
  vec2 sun=vec2(0.32,0.38);
  float sd=length(p-sun);
  col+=vec3(1.0,0.72,0.38)*(exp(-sd*3.5)*0.9+exp(-sd*14.0)*1.2);
  for(int i=0;i<34;i++){
    float fi=float(i);
    vec2 c=vec2(hash13(vec3(fi,1.0,2.0))-0.5, hash13(vec3(fi,3.0,4.0))-0.5)*vec2(0.62,1.0);
    c+=vec2(sin(uTime*0.2+fi)*0.004, 0.0);
    float rad=0.018+0.04*hash13(vec3(fi,5.0,6.0));
    float d=length(p-c);
    float disc=smoothstep(rad,rad*0.86,d);
    float ring=smoothstep(rad*0.75,rad*0.98,d)*disc;
    float inten=(0.25+0.55*hash13(vec3(fi,7.0,8.0)))*(1.0-0.6*fmask)*(0.5+exp(-length(c-sun)*2.0));
    col+=vec3(1.0,0.82,0.55)*(disc*0.55+ring*0.35)*inten;
  }
  col*=0.92;
  vec3 navy=vec3(0.006,0.014,0.035)+vec3(0.01,0.03,0.07)*exp(-dot(p,p)*4.0);
  gl_FragColor=vec4(mix(navy,col,uBlend),1.0);
}`;

function cableTextures() {
  const Wd = 512, Hd = 2048; const r = rng(77);
  const mk = () => { const c = document.createElement('canvas'); c.width = Wd; c.height = Hd; return c; };
  const cc = mk(), bc = mk(), rc = mk();
  const g = cc.getContext('2d'), gb = bc.getContext('2d'), gr = rc.getContext('2d');
  // value noise grid
  const grid = (n, seed) => { const rr = rng(seed); const a = new Float32Array(n * n); for (let i = 0; i < a.length; i++) a[i] = rr(); return (x, y) => { const xi = Math.floor(x), yi = Math.floor(y); const fx = x - xi, fy = y - yi;
    const at = (i, j) => a[((j % n + n) % n) * n + ((i % n + n) % n)]; const sx = fx * fx * (3 - 2 * fx), sy = fy * fy * (3 - 2 * fy);
    return (at(xi, yi) * (1 - sx) + at(xi + 1, yi) * sx) * (1 - sy) + (at(xi, yi + 1) * (1 - sx) + at(xi + 1, yi + 1) * sx) * sy; }; };
  const n1 = grid(64, 1), n2 = grid(64, 2), n3 = grid(64, 3);
  const img = g.createImageData(Wd, Hd), ib = gb.createImageData(Wd, Hd), ir = gr.createImageData(Wd, Hd);
  for (let y = 0; y < Hd; y++) for (let x = 0; x < Wd; x++) {
    const u = x / Wd * 8, v = y / Hd * 32;
    const m = n1(u, v) * 0.5 + n2(u * 2.3, v * 2.3) * 0.3 + n3(u * 6, v * 6) * 0.2;
    const strand = 0.5 + 0.5 * Math.sin((x / Wd) * Math.PI * 2 * 6 + (y / Hd) * Math.PI * 2 * 20);
    const blot = Math.max(0, n2(u * 0.7 + 5, v * 0.5) - 0.62) * 2.5;
    let base = 0.5 + 0.2 * m - 0.06 * strand;
    const i = (y * Wd + x) * 4;
    img.data[i] = 255 * (base * 0.96 - blot * 0.1); img.data[i + 1] = 255 * (base * 1.0 - blot * 0.12); img.data[i + 2] = 255 * (base * 1.06 - blot * 0.15); img.data[i + 3] = 255;
    const b = 0.5 + 0.25 * strand + 0.2 * (m - 0.5); ib.data[i] = ib.data[i + 1] = ib.data[i + 2] = 255 * b; ib.data[i + 3] = 255;
    const ro = 0.45 + 0.35 * m + blot * 0.3; ir.data[i] = ir.data[i + 1] = ir.data[i + 2] = 255 * Math.min(1, ro); ir.data[i + 3] = 255;
  }
  g.putImageData(img, 0, 0); gb.putImageData(ib, 0, 0); gr.putImageData(ir, 0, 0);
  // scratches along the length
  for (let k = 0; k < 260; k++) {
    const x = r() * Wd, y = r() * Hd, len = 20 + r() * 240, w = 0.5 + r() * 1.2, lt = r() < 0.7;
    const col = lt ? `rgba(220,226,232,${0.06 + r() * 0.14})` : `rgba(30,32,36,${0.08 + r() * 0.14})`;
    g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(x, y); g.lineTo(x + (r() - 0.5) * 6, y + len); g.stroke();
    gb.strokeStyle = lt ? 'rgba(0,0,0,0.5)' : 'rgba(255,255,255,0.4)'; gb.lineWidth = w; gb.beginPath(); gb.moveTo(x, y); gb.lineTo(x + (r() - 0.5) * 6, y + len); gb.stroke();
    gr.strokeStyle = 'rgba(40,40,40,0.5)'; gr.lineWidth = w; gr.beginPath(); gr.moveTo(x, y); gr.lineTo(x, y + len); gr.stroke();
  }
  const T = (c, srgb) => { const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t; };
  return { map: T(cc, true), bump: T(bc), rough: T(rc) };
}

function antSkin() {
  const N = 256, r = rng(5); const c = document.createElement('canvas'); c.width = c.height = N; const g = c.getContext('2d');
  const img = g.createImageData(N, N);
  for (let i = 0; i < N * N; i++) { const v = 150 + r() * 60; img.data[i * 4] = img.data[i * 4 + 1] = img.data[i * 4 + 2] = v; img.data[i * 4 + 3] = 255; }
  g.putImageData(img, 0, 0); g.filter = 'blur(1px)'; g.drawImage(c, 0, 0);
  for (let k = 0; k < 900; k++) { g.fillStyle = `rgba(${r() < 0.5 ? 40 : 230},0,0,0.35)`; g.beginPath(); g.arc(r() * N, r() * N, 0.6 + r() * 1.4, 0, 7); g.fill(); }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(3, 3); return t;
}
function lathe(profile, len, n = 40) { // profile(u)->radius, along +Y from 0..len
  const pts = []; for (let i = 0; i <= n; i++) { const u = i / n; pts.push(new THREE.Vector2(Math.max(1e-5, profile(u)), u * len)); }
  const g = new THREE.LatheGeometry(pts, 40); g.translate(0, -len / 2, 0); return g;
}
function makeAnt() {
  const g = new THREE.Group(); const sk = antSkin();
  const bodyM = new THREE.MeshPhysicalMaterial({ color: 0x8f3a12, roughness: 0.42, roughnessMap: sk, bumpMap: sk, bumpScale: 0.35, clearcoat: 0.55, clearcoatRoughness: 0.3, sheen: 0.7, sheenRoughness: 0.45, sheenColor: new THREE.Color(0xff8a3a) });
  const gasterM = new THREE.MeshPhysicalMaterial({ color: 0xa9521e, roughness: 0.38, roughnessMap: sk, bumpMap: sk, bumpScale: 0.25, clearcoat: 0.75, clearcoatRoughness: 0.22, sheen: 0.6, sheenRoughness: 0.5, sheenColor: new THREE.Color(0xffa050) });
  const legM = new THREE.MeshPhysicalMaterial({ color: 0x9c4a1c, roughness: 0.5, clearcoat: 0.35, sheen: 0.5, sheenColor: new THREE.Color(0xff9a50) });
  const eyeM = new THREE.MeshPhysicalMaterial({ color: 0x0a0604, roughness: 0.12, clearcoat: 1 });
  const sph = new THREE.SphereGeometry(1, 40, 28);
  const part = (m, s, p, rz = 0, geo = sph) => { const k = new THREE.Mesh(geo, m); k.scale.set(...s); k.position.set(...p); k.rotation.z = rz; k.castShadow = true; g.add(k); return k; };
  part(bodyM, [0.0068, 0.0056, 0.0071], [0.0282, 0.0088, 0], -0.28);       // head
  part(bodyM, [0.0052, 0.004, 0.0058], [0.0315, 0.0072, 0], -0.5);          // clypeus / face
  part(eyeM, [0.0019, 0.0023, 0.0019], [0.0303, 0.0106, 0.0058]); part(eyeM, [0.0019, 0.0023, 0.0019], [0.0303, 0.0106, -0.0058]);
  part(bodyM, [0.0026, 0.0024, 0.0024], [0.0212, 0.0094, 0]);               // neck
  const meso = lathe((u) => 0.0042 * Math.pow(Math.sin(Math.PI * Math.min(1, u * 1.05)), 0.6) * (u < 0.45 ? 1 : u < 0.62 ? 0.62 : 0.8 - 0.1 * (u - 0.62)), 0.021);
  part(bodyM, [1, 1, 0.95], [0.0085, 0.0094, 0], -Math.PI / 2 + 0.12, meso); // mesosoma (lathe along body)
  part(bodyM, [0.0022, 0.0028, 0.0019], [-0.0042, 0.0086, 0]);              // petiole node
  part(bodyM, [0.0017, 0.0017, 0.0017], [-0.0068, 0.0084, 0]);
  const gas = lathe((u) => 0.0084 * Math.pow(Math.sin(Math.PI * Math.pow(u, 0.62)), 0.75), 0.024);
  part(gasterM, [1, 1, 0.98], [-0.0195, 0.0102, 0], Math.PI / 2 + 0.2, gas); // gaster (teardrop)
  const cone = new THREE.ConeGeometry(0.0011, 0.0075, 10);
  for (const s of [1, -1]) { const m = new THREE.Mesh(cone, bodyM); m.position.set(0.0355, 0.0058, s * 0.0024); m.rotation.z = -Math.PI / 2 - 0.35; m.rotation.y = s * 0.35; m.castShadow = true; g.add(m); }
  const cyl = new THREE.CylinderGeometry(0.72, 1, 1, 10);
  const seg = (rad, m = legM) => { const k = new THREE.Mesh(cyl, m); k.scale.set(rad, 1, rad); k.castShadow = true; g.add(k); return k; };
  const joint = (rad) => { const k = new THREE.Mesh(sph, legM); k.scale.setScalar(rad); g.add(k); return k; };
  const legs = [];
  const defs = [
    { hip: [0.0145, 0.0072, 0.0032], rest: [0.037, 0, 0.022], grp: 0 }, { hip: [0.0105, 0.0068, 0.0036], rest: [0.006, 0, 0.031], grp: 1 }, { hip: [0.0055, 0.0068, 0.0034], rest: [-0.029, 0, 0.026], grp: 0 },
  ];
  for (const side of [1, -1]) defs.forEach((d, i) => legs.push({ hip: v3(d.hip[0], d.hip[1], d.hip[2] * side), rest: v3(d.rest[0], d.rest[1], d.rest[2] * side), side,
    grp: side === 1 ? d.grp : 1 - d.grp, fem: seg(0.0008), tib: seg(0.00055), tar: seg(0.00035), jk: joint(0.00068), ja: joint(0.00045) }));
  const ant = [];
  for (const s of [1, -1]) ant.push({ s, sc: seg(0.00055, bodyM), fu: seg(0.00048, bodyM), fu2: seg(0.0004, bodyM) });
  return { g, legs, ant, mats: [bodyM, gasterM, legM, eyeM] };
}

export function buildS5(ctx) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(20, W / H, 0.004, 1000);
  const bgU = { uRes: { value: new THREE.Vector2(W, H) }, uTime: { value: 0 }, uBlend: { value: 0 }, uPan: { value: 0 } };
  scene.add(fsQuad(BG_OUT, bgU));
  // outdoor environment map
  const envScene = new THREE.Scene();
  const envGeo = new THREE.SphereGeometry(10, 64, 32); const cols = [];
  const pa = envGeo.attributes.position;
  for (let i = 0; i < pa.count; i++) { const y = pa.getY(i) / 10, x = pa.getX(i) / 10, z = pa.getZ(i) / 10;
    let c = y > 0 ? new THREE.Color(0.9, 0.78, 0.6).lerp(new THREE.Color(0.55, 0.68, 0.85), y) : new THREE.Color(0.25, 0.3, 0.15).lerp(new THREE.Color(0.08, 0.1, 0.05), -y);
    const sd = new THREE.Vector3(x, y, z).dot(new THREE.Vector3(-0.5, 0.6, -0.6).normalize()); c.add(new THREE.Color(3, 2.2, 1.2).multiplyScalar(Math.pow(Math.max(0, sd), 40)));
    cols.push(c.r, c.g, c.b); }
  envGeo.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
  envScene.add(new THREE.Mesh(envGeo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
  const pm = new THREE.PMREMGenerator(ctx.renderer); scene.environment = pm.fromScene(envScene, 0.02).texture;

  const R = 0.05, LEN = 260;
  const tx = cableTextures();
  for (const k of ['map', 'bump', 'rough']) tx[k].repeat.set(1, LEN / (Math.PI * 2 * R * 4));
  const cableM = new THREE.MeshStandardMaterial({ map: tx.map, bumpMap: tx.bump, bumpScale: 0.9, roughnessMap: tx.rough, roughness: 0.7, metalness: 0.55, envMapIntensity: 1.1, emissive: new THREE.Color(0, 0, 0) });
  const cable = new THREE.Mesh(new THREE.CylinderGeometry(R, R, LEN, 128, 1, true), cableM);
  cable.rotation.z = Math.PI / 2; cable.receiveShadow = true; scene.add(cable);
  const hemi = new THREE.HemisphereLight(0xcfe0ff, 0x3a3420, 0.7); scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffd6a0, 3.2); sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048); sun.shadow.camera.left = -0.09; sun.shadow.camera.right = 0.09; sun.shadow.camera.top = 0.09; sun.shadow.camera.bottom = -0.09; sun.shadow.camera.near = 0.01; sun.shadow.camera.far = 2; sun.shadow.bias = -0.0002; sun.shadow.normalBias = 0.0005; sun.shadow.camera.updateProjectionMatrix(); sun.shadow.radius = 3;
  scene.add(sun); scene.add(sun.target);
  const rim = new THREE.DirectionalLight(0xffe0b0, 1.2); scene.add(rim); scene.add(rim.target);

  const A = makeAnt(); scene.add(A.g);
  const arrows = new Lines(200, { width: 4, vertexColors: true }); scene.add(arrows.obj);
  const wire = new Lines(16000, { width: 1.3, vertexColors: true }); scene.add(wire.obj);

  // path table
  const T0 = 43.4, SPEED = 0.031, ds = 0.0005; const table = [{ x: -0.07, th: Math.PI / 2, a: 0 }];
  for (let s = ds; s < 0.3; s += ds) { const p = table[table.length - 1]; const a = (Math.PI / 2) * 0.96 * sseg(s, 0.03, 0.075);
    table.push({ x: p.x + Math.cos(a) * ds, th: p.th - Math.sin(a) * ds / R, a }); }
  const pathAt = (s) => { const f = Math.max(0, s) / ds; const i = Math.min(table.length - 2, Math.floor(f)); const k = f - i; const a = table[i], b = table[i + 1];
    return { x: lerp(a.x, b.x, k), th: lerp(a.th, b.th, k), a: lerp(a.a, b.a, k) }; };
  const frame = (st) => {
    const P = v3(st.x, R * Math.sin(st.th), R * Math.cos(st.th)); const N = v3(0, Math.sin(st.th), Math.cos(st.th));
    const F = v3(Math.cos(st.a), -Math.sin(st.a) * Math.cos(st.th), Math.sin(st.a) * Math.sin(st.th)).normalize();
    const S = new THREE.Vector3().crossVectors(F, N); return { P, N, F, S };
  };
  const onSurface = (w, lift = 0) => { const r2 = Math.hypot(w.y, w.z) || 1; return v3(w.x, (w.y / r2) * (R + lift), (w.z / r2) * (R + lift)); };
  const STRIDE = 0.02;
  const macroCam = (t) => {
    const s = SPEED * Math.max(0, t - T0); const st = pathAt(s); const f = frame(st);
    const thc = st.th - 0.62; const rc = R + 0.40;
    const pos = v3(st.x - 0.09, rc * Math.sin(thc), rc * Math.cos(thc));
    const tgt = f.P.clone().addScaledVector(f.N, 0.006).addScaledVector(f.F, 0.004);
    return { pos, tgt };
  };

  function updateAnt(t, op) {
    const s = SPEED * Math.max(0, t - T0); const st = pathAt(s); const { P, N, F, S } = frame(st);
    const m = new THREE.Matrix4().makeBasis(F, N, S); A.g.position.copy(P); A.g.quaternion.setFromRotationMatrix(m); A.g.scale.setScalar(1);
    const bob = 0.0003 * Math.sin((s / STRIDE) * Math.PI * 4);
    A.g.position.addScaledVector(N, bob);
    A.g.updateMatrixWorld(true);
    const inv = new THREE.Matrix4().copy(A.g.matrixWorld).invert();
    const phase = (s / STRIDE) * Math.PI * 2;
    for (const L of A.legs) {
      let psi = (phase + L.grp * Math.PI) % (Math.PI * 2);
      let off, lift = 0;
      if (psi < Math.PI) off = STRIDE / 2 - STRIDE * (psi / Math.PI);
      else { const q = (psi - Math.PI) / Math.PI; const e = q * q * (3 - 2 * q); off = -STRIDE / 2 + STRIDE * e; lift = Math.sin(q * Math.PI) * 0.0045; }
      if (s <= 0) { off = 0; lift = 0; }
      const fl = L.rest.clone(); fl.x += off;
      const fw = fl.clone().applyMatrix4(A.g.matrixWorld);
      const foot = onSurface(fw, lift).applyMatrix4(inv);
      const outward = v3(0, 0, L.side);
      const ank = foot.clone().add(v3(0, 0.0028, 0)).addScaledVector(outward, -0.0035).add(v3(-Math.sign(L.rest.x) * 0.0015, 0, 0));
      const a = 0.0165, b = 0.0205; const H = L.hip; const d = new THREE.Vector3().subVectors(ank, H);
      let dist = Math.min(d.length(), a + b - 1e-4); const dir = d.normalize();
      const along = (a * a - b * b + dist * dist) / (2 * dist); const h = Math.sqrt(Math.max(0, a * a - along * along));
      const hint = v3(0, 1, 0).addScaledVector(outward, 0.5); const perp = hint.addScaledVector(dir, -hint.dot(dir)).normalize();
      const K = H.clone().addScaledVector(dir, along).addScaledVector(perp, h);
      const Aa = H.clone().addScaledVector(dir, dist);
      orient(L.fem, H, K); orient(L.tib, K, Aa); orient(L.tar, Aa, foot);
      [L.fem, L.tib, L.tar].forEach((k, i) => { const r = [0.00085, 0.00056, 0.00034][i]; k.scale.x = r; k.scale.z = r; });
      L.jk.position.copy(K); L.ja.position.copy(Aa);
    }
    for (const an of A.ant) {
      const wv = Math.sin(t * 3.1 + an.s) * 0.18, wv2 = Math.sin(t * 2.3 + an.s * 2) * 0.15;
      const b0 = v3(0.033, 0.0112, an.s * 0.0028);
      const e1 = b0.clone().add(v3(0.6, 0.55 + wv, an.s * 0.42).normalize().multiplyScalar(0.0135));
      const e2 = e1.clone().add(v3(0.85, -0.25 + wv2, an.s * 0.3).normalize().multiplyScalar(0.012));
      const e3 = e2.clone().add(v3(0.75, -0.55 + wv2, an.s * 0.2).normalize().multiplyScalar(0.0065));
      orient(an.sc, b0, e1); orient(an.fu, e1, e2); orient(an.fu2, e2, e3);
      an.sc.scale.x = an.sc.scale.z = 0.00055; an.fu.scale.x = an.fu.scale.z = 0.00045; an.fu2.scale.x = an.fu2.scale.z = 0.0005;
    }
    setOpacity(A.g, op);
    if (op >= 0.999) A.g.traverse((k) => { if (k.material) k.material.transparent = false; });
    // lights follow the ant
    sun.position.copy(P).add(v3(-0.25, 0.55, -0.12)); sun.target.position.copy(P);
    rim.position.copy(P).add(v3(0.2, 0.3, -0.5)); rim.target.position.copy(P);
    return { P, N, F, st };
  }

  function update(t) {
    bgU.uTime.value = t;
    bgU.uBlend.value = sseg(t, 40.0, 40.8) * (1 - sseg(t, 47.8, 49.0));
    bgU.uPan.value = (t - 40) * 0.004;
    const glow = 1 - sseg(t, 40.0, 40.7);
    cableM.emissive.setRGB(0.3 * glow, 1.0 * glow, 1.6 * glow);
    const cf = 1 - sseg(t, 47.6, 48.6);
    cableM.transparent = cf < 0.999; cableM.opacity = cf; cableM.depthWrite = cf > 0.5; cable.visible = cf > 0.001;
    const antOp = sseg(t, 41.6, 42.4) * (1 - sseg(t, 47.5, 48.2));
    const a = updateAnt(t, antOp);
    // arrows
    arrows.begin();
    const ao = sseg(t, 45.3, 45.8) * (1 - sseg(t, 47.3, 47.8));
    if (ao > 0) {
      const g1 = eseg(t, 45.3, 46.1), g2 = eseg(t, 45.6, 46.6);
      const cyan = new THREE.Color(0.4, 1.6, 2.4).multiplyScalar(ao), gold = new THREE.Color(2.6, 1.7, 0.5).multiplyScalar(ao);
      const th1 = a.st.th - 0.36, x0 = a.st.x - 0.06, x1 = x0 + 0.11 * g1; const rr = R * 1.07;
      const pa = (x, th, r = rr) => v3(x, r * Math.sin(th), r * Math.cos(th));
      arrows.add(pa(x0, th1), pa(x1, th1), cyan, cyan);
      if (g1 > 0.9) { arrows.add(pa(x1, th1), pa(x1 - 0.008, th1 + 0.12), cyan, cyan); arrows.add(pa(x1, th1), pa(x1 - 0.008, th1 - 0.12), cyan, cyan); }
      const xa = a.st.x + 0.03, ths = a.st.th + 0.95, the = ths - 1.9 * g2; const rg = R * 1.12; const n = 40;
      for (let i = 0; i < n; i++) { const t0 = lerp(ths, the, i / n), t1 = lerp(ths, the, (i + 1) / n); arrows.add(pa(xa, t0, rg), pa(xa, t1, rg), gold, gold); }
      if (g2 > 0.9) { const tip = pa(xa, the, rg); arrows.add(tip, pa(xa - 0.006, the + 0.13, rg), gold, gold); arrows.add(tip, pa(xa + 0.006, the + 0.13, rg), gold, gold); }
    }
    arrows.end();
    // wire cylinder
    wire.begin();
    const wo = sseg(t, 47.5, 48.4);
    if (wo > 0) {
      const camD = camera.position.length(); const dim = 1 / (1 + camD / 6);
      const c = new THREE.Color(0.35, 1.2, 1.9);
      const ring = (x, n, k) => { const cc = c.clone().multiplyScalar(k); for (let i = 0; i < n; i++) { const a0 = (i / n) * Math.PI * 2, a1 = ((i + 1) / n) * Math.PI * 2;
        wire.seg(x, R * Math.sin(a0), R * Math.cos(a0), x, R * Math.sin(a1), R * Math.cos(a1), cc, cc); } };
      for (let x = -1.2; x <= 1.2; x += 0.012) ring(x, 24, wo * 0.5 * dim * Math.exp(-Math.abs(x)));
      for (let x = -60; x <= 60; x += 0.25) if (Math.abs(x) > 1.2) ring(x, 12, wo * 0.9 * dim * Math.exp(-Math.abs(x) / 30));
      for (let i = 0; i < 16; i++) { const an = (i / 16) * Math.PI * 2; const cc = c.clone().multiplyScalar(wo * 0.9); wire.seg(-60, R * Math.sin(an), R * Math.cos(an), 60, R * Math.sin(an), R * Math.cos(an), cc, cc); }
    }
    wire.end();
    // camera
    const far = (d, pan = 0) => ({ pos: v3(pan, d * 0.02, d), tgt: v3(pan, 0, 0) });
    let pos, tgt;
    if (t < 42) { const f = far(loglerp(170, 140, seg(t, 40, 42)), -0.07 * seg(t, 40, 42)); pos = f.pos; tgt = f.tgt; }
    else if (t < 47.5) {
      const mc = macroCam(t); const f = far(140, -0.07);
      const k = eseg(t, 42.0, 44.6);
      const dirF = f.pos.clone().sub(f.tgt).normalize(), dirM = mc.pos.clone().sub(mc.tgt);
      const dM = dirM.length(); dirM.normalize();
      const dist = loglerp(140, dM, k);
      const kd = sseg(k, 0.25, 1.0);
      const dir = dirF.clone().lerp(dirM, kd).normalize();
      tgt = f.tgt.clone().lerp(mc.tgt, Math.min(1, k * 1.15)); pos = tgt.clone().addScaledVector(dir, dist);
    } else {
      const mc = macroCam(47.5); const k = eseg(t, 47.5, 50.0);
      const dirM = mc.pos.clone().sub(mc.tgt); const dM = dirM.length(); dirM.normalize();
      const dirF = v3(0, 0.02, 1).normalize();
      const dist = loglerp(dM, 200, Math.pow(k, 1.2));
      const dir = dirM.clone().lerp(dirF, sseg(k, 0.0, 0.7)).normalize();
      tgt = mc.tgt.clone().lerp(v3(0, 0, 0), sseg(k, 0.2, 0.9)); pos = tgt.clone().addScaledVector(dir, dist);
    }
    camera.position.copy(pos); camera.lookAt(tgt);
    const navy = 1 - bgU.uBlend.value;
    return { scene, camera, bloom: [lerp(0.3, 0.9, navy), 0.45, lerp(0.92, 0.6, navy)], exposure: 1.0 };
  }
  return { update };
}
