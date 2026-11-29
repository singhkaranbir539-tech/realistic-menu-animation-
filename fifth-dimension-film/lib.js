import * as THREE from 'three';
import { LineSegments2 } from 'three/addons/lines/LineSegments2.js';
import { LineSegmentsGeometry } from 'three/addons/lines/LineSegmentsGeometry.js';
import { LineMaterial } from 'three/addons/lines/LineMaterial.js';

export const W = 1080, H = 1920;
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a, b, t) => a + (b - a) * t;
export const seg = (t, a, b) => clamp((t - a) / (b - a));
export const ss = (x) => x * x * (3 - 2 * x);
export const sseg = (t, a, b) => ss(seg(t, a, b));
export const eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
export const eseg = (t, a, b) => eio(seg(t, a, b));
export const fade = (t, a, b, f = 0.3) => sseg(t, a, a + f) * (1 - sseg(t, b - f, b));
export const loglerp = (a, b, x) => Math.exp(lerp(Math.log(a), Math.log(b), x));
export const v3 = (x, y, z) => new THREE.Vector3(x, y, z);

export function rng(seed) {
  return function () {
    seed |= 0; seed = (seed + 0x6d2b79f5) | 0;
    let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

export const NOISE = /* glsl */ `
float hash13(vec3 p){ p=fract(p*0.3183099+vec3(.1,.17,.23)); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float vnoise(vec3 x){ vec3 i=floor(x); vec3 f=fract(x); f=f*f*(3.0-2.0*f);
 return mix(mix(mix(hash13(i),hash13(i+vec3(1,0,0)),f.x),mix(hash13(i+vec3(0,1,0)),hash13(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(hash13(i+vec3(0,0,1)),hash13(i+vec3(1,0,1)),f.x),mix(hash13(i+vec3(0,1,1)),hash13(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=0.5,s=0.0; for(int i=0;i<5;i++){ s+=a*vnoise(p); p=p*2.03+vec3(1.7,9.2,3.1); a*=0.5; } return s; }
`;

let _glow;
export function glowTex() {
  if (_glow) return _glow;
  const N = 256, d = new Uint8Array(N * N * 4);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
    const dx = (x + 0.5) / N * 2 - 1, dy = (y + 0.5) / N * 2 - 1, r = Math.sqrt(dx * dx + dy * dy);
    let v = Math.exp(-r * r * 18) * 0.85 + Math.exp(-r * r * 4.5) * 0.18 + Math.exp(-r * 70) * 0.3;
    v *= Math.max(0, 1 - r * r); v = Math.min(1, v);
    const i = (y * N + x) * 4; d[i] = d[i + 1] = d[i + 2] = 255; d[i + 3] = Math.round(v * 255);
  }
  _glow = new THREE.DataTexture(d, N, N); _glow.needsUpdate = true; _glow.magFilter = THREE.LinearFilter; _glow.minFilter = THREE.LinearMipmapLinearFilter; _glow.generateMipmaps = true;
  return _glow;
}
export function glowSprite(color, size, opacity = 1) {
  const m = new THREE.SpriteMaterial({ map: glowTex(), color, transparent: true, opacity, blending: THREE.AdditiveBlending, depthWrite: false });
  const s = new THREE.Sprite(m); s.scale.setScalar(size); return s;
}
export function hdr(hex, k) { return new THREE.Color(hex).multiplyScalar(k); }

export class Lines {
  constructor(maxSeg, { color = 0xffffff, width = 2, opacity = 1, additive = true, vertexColors = false, depthTest = true } = {}) {
    this.max = maxSeg;
    const g = new LineSegmentsGeometry();
    g.setPositions(new Float32Array(maxSeg * 6));
    if (vertexColors) g.setColors(new Float32Array(maxSeg * 6));
    this.mat = new LineMaterial({ color, linewidth: width, transparent: true, opacity, depthWrite: false, depthTest,
      blending: additive ? THREE.AdditiveBlending : THREE.NormalBlending, vertexColors });
    this.mat.resolution.set(W, H);
    this.obj = new LineSegments2(g, this.mat); this.obj.frustumCulled = false;
    this.geo = g; this.n = 0; g.instanceCount = 0;
    this.pos = g.attributes.instanceStart.data;
    this.col = vertexColors ? g.attributes.instanceColorStart.data : null;
  }
  begin() { this.n = 0; return this; }
  seg(ax, ay, az, bx, by, bz, ca, cb) {
    if (this.n >= this.max) return;
    const i = this.n * 6, p = this.pos.array;
    p[i] = ax; p[i + 1] = ay; p[i + 2] = az; p[i + 3] = bx; p[i + 4] = by; p[i + 5] = bz;
    if (this.col && ca) { const c = this.col.array; cb = cb || ca;
      c[i] = ca.r; c[i + 1] = ca.g; c[i + 2] = ca.b; c[i + 3] = cb.r; c[i + 4] = cb.g; c[i + 5] = cb.b; }
    this.n++;
  }
  add(a, b, ca, cb) { this.seg(a.x, a.y, a.z, b.x, b.y, b.z, ca, cb); }
  poly(pts, closed = false, ca, cbFn) {
    for (let i = 0; i < pts.length - 1 + (closed ? 1 : 0); i++) {
      const a = pts[i], b = pts[(i + 1) % pts.length];
      this.add(a, b, cbFn ? cbFn(i) : ca, cbFn ? cbFn(i + 1) : ca);
    }
  }
  end() { this.geo.instanceCount = this.n; this.pos.needsUpdate = true; if (this.col) this.col.needsUpdate = true; }
}

// fullscreen background quad (drawn first, ignores camera)
export function fsQuad(frag, uniforms) {
  const m = new THREE.ShaderMaterial({
    uniforms,
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.9999,1.0); }',
    fragmentShader: frag, depthWrite: false, depthTest: false,
  });
  const mesh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), m);
  mesh.frustumCulled = false; mesh.renderOrder = -1000;
  return mesh;
}

export function starField(n, radius, seed, { size = 1.6, bright = 1 } = {}) {
  const r = rng(seed); const pos = new Float32Array(n * 3), col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const u = r() * 2 - 1, th = r() * Math.PI * 2, s = Math.sqrt(1 - u * u);
    pos[i * 3] = s * Math.cos(th) * radius; pos[i * 3 + 1] = u * radius; pos[i * 3 + 2] = s * Math.sin(th) * radius;
    const b = Math.pow(r(), 3.0) * 2.2 * bright + 0.08; const tint = r();
    const c = tint < 0.2 ? [1.0, 0.85, 0.7] : tint < 0.5 ? [0.75, 0.85, 1.0] : [1, 1, 1];
    col[i * 3] = c[0] * b; col[i * 3 + 1] = c[1] * b; col[i * 3 + 2] = c[2] * b;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3));
  const m = new THREE.PointsMaterial({ size, sizeAttenuation: false, vertexColors: true, map: glowTex(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
  const p = new THREE.Points(g, m); p.frustumCulled = false; return p;
}

export function dust(n, extent, seed, color, size = 0.03) {
  const r = rng(seed); const pos = new Float32Array(n * 3);
  for (let i = 0; i < n * 3; i++) pos[i] = (r() * 2 - 1) * extent;
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const m = new THREE.PointsMaterial({ size, color, map: glowTex(), transparent: true, opacity: 0.6, depthWrite: false, blending: THREE.AdditiveBlending });
  const p = new THREE.Points(g, m); p.frustumCulled = false; return p;
}

// --- 4D geometry ---------------------------------------------------------
export function tesseract() {
  const v = []; for (let i = 0; i < 16; i++) v.push([(i & 1 ? 1 : -1), (i & 2 ? 1 : -1), (i & 4 ? 1 : -1), (i & 8 ? 1 : -1)]);
  const e = []; for (let i = 0; i < 16; i++) for (let b = 0; b < 4; b++) { const j = i ^ (1 << b); if (j > i) e.push([i, j]); }
  return { v, e };
}
export function cell16() {
  const v = []; for (let a = 0; a < 4; a++) for (const s of [1, -1]) { const p = [0, 0, 0, 0]; p[a] = s * 1.4; v.push(p); }
  const e = []; for (let i = 0; i < 8; i++) for (let j = i + 1; j < 8; j++) if ((i >> 1) !== (j >> 1)) e.push([i, j]);
  return { v, e };
}
export function project4(p, ang, wDist = 3.2) {
  let [x, y, z, w] = p;
  const r = (a, b, t) => [a * Math.cos(t) - b * Math.sin(t), a * Math.sin(t) + b * Math.cos(t)];
  [x, w] = r(x, w, ang.xw || 0); [y, w] = r(y, w, ang.yw || 0); [z, w] = r(z, w, ang.zw || 0);
  [x, y] = r(x, y, ang.xy || 0); [x, z] = r(x, z, ang.xz || 0);
  const f = wDist / (wDist - w);
  return new THREE.Vector3(x * f, y * f, z * f);
}

// --- canvas text texture --------------------------------------------------
// items: [text, kind] kind: 'n' normal, 'sub', 'sup'
export function mathTexture(items, { size = 72, color = '#e9f6ff', font = 'italic', family = 'Liberation Serif', w = 1600, h = 220, glow = '#4cc8ff', align = 'center' } = {}) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  const fnt = (k) => `${font} ${k === 'n' ? size : Math.round(size * 0.62)}px "${family}"`;
  let total = 0; for (const [t, k] of items) { g.font = fnt(k); total += g.measureText(t).width; }
  let x = align === 'center' ? (w - total) / 2 : 20; const base = h * 0.62;
  g.shadowColor = glow; g.shadowBlur = 18; g.fillStyle = color;
  for (const [t, k] of items) {
    g.font = fnt(k);
    const y = k === 'sub' ? base + size * 0.22 : k === 'sup' ? base - size * 0.42 : base;
    g.fillText(t, x, y); x += g.measureText(t).width;
  }
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 4;
  return { tex, aspect: w / h };
}
export function textPlane(tex, aspect, height, opacity = 1) {
  const m = new THREE.MeshBasicMaterial({ map: tex, transparent: true, opacity, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide });
  return new THREE.Mesh(new THREE.PlaneGeometry(height * aspect, height), m);
}

// noise canvas helper
export function noiseCanvas(w, h, seed, fn) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d');
  const img = g.createImageData(w, h); const r = rng(seed);
  fn(img.data, w, h, r, g);
  g.putImageData(img, 0, 0);
  return { c, g };
}

export function setOpacity(obj, o) {
  obj.traverse((m) => { if (m.material) { const mats = Array.isArray(m.material) ? m.material : [m.material];
    for (const mt of mats) { if (mt.userData.baseOpacity === undefined) mt.userData.baseOpacity = mt.opacity; mt.transparent = true; mt.opacity = mt.userData.baseOpacity * o; } } });
  obj.visible = o > 0.002;
}

export function orient(mesh, a, b) { // place unit-Y cylinder between a and b
  const d = new THREE.Vector3().subVectors(b, a); const L = d.length();
  mesh.position.copy(a).addScaledVector(d, 0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize());
  mesh.scale.set(1, L, 1);
}
