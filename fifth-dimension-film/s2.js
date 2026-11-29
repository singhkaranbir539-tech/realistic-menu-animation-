import * as THREE from 'three';
import { W, H, NOISE, Lines, fsQuad, glowSprite, seg, sseg, eseg, lerp, hdr, v3, setOpacity, noiseCanvas, dust } from './lib.js';
import { makeClock } from './shared.js';

export const BG_NAVY = NOISE + `
uniform vec2 uRes; uniform float uTime, uK; varying vec2 vUv;
void main(){ vec2 p=(gl_FragCoord.xy-0.5*uRes)/uRes.x;
  vec3 c=mix(vec3(0.004,0.008,0.02), vec3(0.012,0.03,0.07), exp(-dot(p-vec2(0.0,0.15),p-vec2(0.0,0.15))*2.2));
  c+=vec3(0.01,0.02,0.04)*fbm(vec3(p*2.5,uTime*0.03))*uK;
  gl_FragColor=vec4(c,1.0); }`;

export function gridFloor(size, y, color, spacing = 0.5, falloff = 7) {
  const m = new THREE.ShaderMaterial({
    uniforms: { uColor: { value: color }, uSp: { value: spacing }, uFall: { value: falloff }, uOp: { value: 1 } },
    transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 vW; void main(){ vec4 w=modelMatrix*vec4(position,1.0); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }',
    fragmentShader: `uniform vec3 uColor; uniform float uSp,uFall,uOp; varying vec3 vW;
      void main(){ vec2 g=vW.xz/uSp; vec2 f=abs(fract(g-0.5)-0.5)/fwidth(g); float l=1.0-min(min(f.x,f.y),1.0);
        vec2 g2=vW.xz/(uSp*5.0); vec2 f2=abs(fract(g2-0.5)-0.5)/fwidth(g2); float l2=1.0-min(min(f2.x,f2.y),1.0);
        float d=length(vW.xz); float a=exp(-d/uFall);
        gl_FragColor=vec4(uColor*(l*0.5+l2*0.9)*a*uOp,1.0); }`,
  });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(size, size), m); p.rotation.x = -Math.PI / 2; p.position.y = y; return p;
}

export function letterSprite(txt, color = '#bfefff', size = 0.22) {
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  g.font = 'italic 92px "Liberation Serif"'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = color; g.shadowColor = '#4cc8ff'; g.shadowBlur = 12; g.fillText(txt, 64, 70);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false })); s.scale.setScalar(size); return s;
}

function woodTexture() {
  const { c } = noiseCanvas(512, 512, 3, (d, w, h, r) => {
    for (let y = 0; y < h; y++) { const plank = Math.floor(y / 64); const off = plank * 37.3; const tone = 0.8 + 0.25 * ((plank * 7919) % 13) / 13;
      for (let x = 0; x < w; x++) { const i = (y * w + x) * 4; const gr = 0.5 + 0.5 * Math.sin((x + off) * 0.05 + Math.sin(y * 0.3 + plank) * 2.0 + Math.sin(x * 0.011) * 3);
        const edge = (y % 64 < 2) ? 0.55 : 1; const v = tone * (0.82 + 0.18 * gr) * edge * (0.95 + 0.05 * r());
        d[i] = 150 * v; d[i + 1] = 98 * v; d[i + 2] = 60 * v; d[i + 3] = 255; } }
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(2, 2); t.anisotropy = 8; return t;
}

function mannequin() {
  const g = new THREE.Group();
  const m = new THREE.MeshStandardMaterial({ color: 0xd9dde2, roughness: 0.45, metalness: 0.05 });
  const cap = (r, l, x, y, z, rz = 0, rx = 0) => { const k = new THREE.Mesh(new THREE.CapsuleGeometry(r, l, 8, 24), m); k.position.set(x, y, z); k.rotation.z = rz; k.rotation.x = rx; k.castShadow = true; g.add(k); return k; };
  cap(0.042, 0.40, -0.055, 0.25, 0); cap(0.042, 0.40, 0.055, 0.25, 0.0);            // legs
  cap(0.075, 0.10, 0, 0.52, 0);                                                         // pelvis
  const torso = cap(0.085, 0.16, 0, 0.66, 0);
  torso.scale.set(1.05, 1, 0.72);
  cap(0.026, 0.30, -0.125, 0.6, 0, 0.08); cap(0.026, 0.30, 0.125, 0.6, 0, -0.08);   // arms
  cap(0.025, 0.04, 0, 0.83, 0);                                                         // neck
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.062, 32, 24), m); head.scale.set(0.9, 1.12, 0.98); head.position.set(0, 0.92, 0); g.add(head);
  return g;
}

function chair() {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: 0x5a3a24, roughness: 0.55 });
  const box = (w, h, d, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.set(x, y, z); b.castShadow = true; g.add(b); };
  box(0.3, 0.025, 0.28, 0, 0.27, 0);
  for (const [x, z] of [[-0.13, -0.12], [0.13, -0.12], [-0.13, 0.12], [0.13, 0.12]]) box(0.022, 0.27, 0.022, x, 0.135, z);
  box(0.3, 0.3, 0.022, 0, 0.43, -0.13); return g;
}

export function buildS2(ctx) {
  const scene = new THREE.Scene(); scene.environment = ctx.envTex;
  const camera = new THREE.PerspectiveCamera(35, W / H, 0.02, 300);
  const bgU = { uRes: { value: new THREE.Vector2(W, H) }, uTime: { value: 0 }, uK: { value: 1 } };
  scene.add(fsQuad(BG_NAVY, bgU));
  const floor = gridFloor(80, -1.7, new THREE.Color(0.08, 0.35, 0.55)); scene.add(floor);
  scene.add(dust(400, 8, 21, 0x7fc8ff, 0.025));
  scene.add(new THREE.HemisphereLight(0x9fc8ff, 0x101820, 0.6));
  const key = new THREE.DirectionalLight(0xffffff, 1.2); key.position.set(3, 5, 4); scene.add(key);

  const P0 = v3(-1, -1, 1);
  const edges = new Lines(16, { color: hdr(0x7fe6ff, 1.6), width: 3.4 }); scene.add(edges.obj);
  const axes = new Lines(6, { color: hdr(0xbfdfff, 0.55), width: 1.6 }); scene.add(axes.obj);
  const lx = letterSprite('x'), ly = letterSprite('y'), lz = letterSprite('z'); scene.add(lx, ly, lz);
  const verts = []; for (let i = 0; i < 8; i++) { const s = glowSprite(hdr(0xcff4ff, 1.2), 0.22, 0); scene.add(s); verts.push(s); }
  const point = glowSprite(hdr(0xcff2ff, 1.3), 0.5, 1); scene.add(point);
  const pointCore = glowSprite(hdr(0xffffff, 1.2), 0.14, 1); scene.add(pointCore);
  const boxGeo = new THREE.BoxGeometry(1, 1, 1); boxGeo.translate(0.5, 0.5, -0.5);
  const glassM = new THREE.MeshStandardMaterial({ color: 0x6fd0ff, roughness: 0.04, metalness: 0.0, transparent: true, opacity: 0.055, envMapIntensity: 0.9, side: THREE.DoubleSide, depthWrite: false });
  const box = new THREE.Mesh(boxGeo, glassM); box.position.copy(P0); scene.add(box);

  // room
  const room = new THREE.Group(); scene.add(room);
  const fl = new THREE.Mesh(new THREE.PlaneGeometry(1.98, 1.98), new THREE.MeshStandardMaterial({ map: woodTexture(), roughness: 0.45, envMapIntensity: 0.4 }));
  fl.rotation.x = -Math.PI / 2; fl.position.y = -0.995; fl.receiveShadow = true; room.add(fl);
  const wallM = new THREE.MeshStandardMaterial({ color: 0x8f969c, roughness: 0.92, envMapIntensity: 0.3 });
  const w1 = new THREE.Mesh(new THREE.PlaneGeometry(1.98, 1.98), wallM); w1.rotation.y = Math.PI / 2; w1.position.x = -0.995; w1.receiveShadow = true; room.add(w1);
  const w2 = new THREE.Mesh(new THREE.PlaneGeometry(1.98, 1.98), wallM.clone()); w2.rotation.y = Math.PI; w2.position.z = 0.995; w2.receiveShadow = true; room.add(w2);
  const man = mannequin(); man.position.set(0.35, -1, -0.1); man.rotation.y = -0.6; room.add(man);
  const ch = chair(); ch.position.set(-0.45, -1, 0.45); ch.rotation.y = 2.2; room.add(ch);
  const clock = makeClock(); clock.position.set(-0.985, 0.25, -0.2); clock.rotation.y = Math.PI / 2; room.add(clock);
  const lamp = new THREE.PointLight(0xffd7a8, 2.2, 6, 1.5); lamp.position.set(0.4, 0.7, 0.5); lamp.castShadow = true; lamp.shadow.mapSize.set(512, 512); room.add(lamp);
  const fill = new THREE.PointLight(0x9fd0ff, 0.8, 6, 1.5); fill.position.set(0.8, 0.2, -0.8); room.add(fill);
  const clockPos = clock.position.clone(); const clockCam = clockPos.clone().add(v3(0.6, 0, 0));

  const cy = hdr(0x7fe6ff, 1.6);
  function update(t) {
    bgU.uTime.value = t;
    const kx = eseg(t, 11.5, 13.3), ky = eseg(t, 13.5, 15.6), kz = eseg(t, 16.0, 18.0);
    const ex = 2 * kx, ey = 2 * ky, ez = 2 * kz;
    edges.begin();
    const c = (x, y, z) => v3(P0.x + x, P0.y + y, P0.z - z);
    const corners = [];
    if (kx > 0) {
      const ys = ky > 0 ? [0, ey] : [0], zs = kz > 0 ? [0, ez] : [0];
      for (const y of ys) for (const z of zs) edges.add(c(0, y, z), c(ex, y, z));
      if (ky > 0) for (const x of [0, ex]) for (const z of zs) edges.add(c(x, 0, z), c(x, ey, z));
      if (kz > 0) for (const x of [0, ex]) for (const y of ys) edges.add(c(x, y, 0), c(x, y, ez));
      for (const x of [0, ex]) for (const y of ys) for (const z of zs) corners.push(c(x, y, z));
    }
    edges.end();
    const roomK = sseg(t, 18.5, 19.3);
    edges.mat.opacity = 1 - 0.55 * roomK;
    verts.forEach((s, i) => { if (corners[i]) { s.position.copy(corners[i]); s.material.opacity = 0.9 * (1 - 0.6 * roomK); } else s.material.opacity = 0; });
    // point
    const pulse = 1 + 0.06 * Math.sin((t - 8) * 5.0);
    point.position.copy(P0); pointCore.position.copy(P0);
    point.scale.setScalar(0.5 * pulse * (1 - 0.4 * kx)); point.material.opacity = 1 - 0.6 * sseg(t, 11.5, 12.5);
    pointCore.material.opacity = 1 - 0.3 * kx;
    // axes
    axes.begin();
    const ax = sseg(t, 11.5, 12.2), ay = sseg(t, 13.5, 14.2), az = sseg(t, 16.0, 16.7);
    const o = v3(-1.25, -1.25, 1.25);
    if (ax > 0) axes.add(o, v3(o.x + 2.9 * ax, o.y, o.z));
    if (ay > 0) axes.add(o, v3(o.x, o.y + 2.9 * ay, o.z));
    if (az > 0) axes.add(o, v3(o.x, o.y, o.z - 2.9 * az));
    axes.end();
    const lo = 1 - roomK;
    lx.position.set(o.x + 3.05, o.y, o.z); lx.material.opacity = ax * lo;
    ly.position.set(o.x, o.y + 3.05, o.z); ly.material.opacity = ay * lo;
    lz.position.set(o.x, o.y, o.z - 3.05); lz.material.opacity = az * lo;
    axes.mat.opacity = lo;
    // faces
    box.visible = ky > 0.001;
    box.scale.set(ex, Math.max(ey, 0.001), Math.max(ez, 0.004));
    glassM.opacity = 0.055 * (1 - 0.5 * roomK);
    // room
    setOpacity(room, roomK); room.visible = roomK > 0.001;
    clock.userData.setTime(t - 18.5);
    floor.material.uniforms.uOp.value = 1 - 0.5 * roomK;

    // camera
    let tgt, pos;
    const A = P0.clone();
    if (t < 11.5) { tgt = A; pos = A.clone().add(v3(0, 0, 7.2)); }
    else if (t < 13.5) { const k = eseg(t, 11.5, 13.5); tgt = A.clone().lerp(v3(0, -1, 1), k); pos = tgt.clone().add(v3(0, 0.35 * k, 7.2)); }
    else if (t < 16) { const k = eseg(t, 13.5, 16); tgt = v3(0, -1, 1).lerp(v3(0, 0, 1), k); pos = tgt.clone().add(v3(0, lerp(0.35, 1.7, k), lerp(7.2, 6.9, k))); }
    else {
      const k = eseg(t, 16, 18.6);
      const azm = THREE.MathUtils.degToRad(120 * k);
      const R = lerp(Math.hypot(1.7, 6.9), 7.4, k), el = lerp(Math.atan2(1.7, 6.9), THREE.MathUtils.degToRad(17), k);
      tgt = v3(0, 0, 1).lerp(v3(0, 0, 0), k);
      pos = v3(Math.sin(azm) * Math.cos(el) * R, Math.sin(el) * R, Math.cos(azm) * Math.cos(el) * R).add(tgt);
      if (t > 18.5) {
        const k2 = eseg(t, 18.5, 20.0), kl = sseg(t, 18.5, 19.4);
        const p0 = pos.clone();
        pos = p0.lerp(clockCam, k2);
        tgt = tgt.clone().lerp(clockPos, kl);
      }
    }
    camera.position.copy(pos); camera.lookAt(tgt);
    return { scene, camera, bloom: [lerp(0.9, 0.5, roomK), 0.5, lerp(0.6, 0.85, roomK)] };
  }
  return { update };
}
