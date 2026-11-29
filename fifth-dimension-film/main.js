import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { W, H, sseg } from './lib.js';
import { overlay, loadSubs } from './overlay.js';

const mods = await Promise.all(['./s1.js','./s2.js','./s3.js','./s4.js','./s5.js','./s6.js'].map(async (p) => { try { return await import(p); } catch (e) { console.warn('missing', p, e); return null; } }));

const canvas = document.getElementById('c');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true });
renderer.setPixelRatio(1); renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const loader = new THREE.TextureLoader();
const L = async (u, srgb) => { const t = await loader.loadAsync(u); if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const tex = { day: await L('tex/earth-blue-marble.jpg', true), night: await L('tex/earth-night.jpg', true), water: await L('tex/water.png'), clouds: await L('tex/clouds_a.png') };
const pmrem = new THREE.PMREMGenerator(renderer);
const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
const ctx = { renderer, tex, envTex };

const builders = [];
mods.forEach((m, i) => { if (m) builders[i] = m['buildS' + (i + 1)](ctx); });

const rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 });
const composer = new EffectComposer(renderer, rt);
composer.setPixelRatio(1); composer.setSize(W, H);
const rp = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera());
const bloom = new UnrealBloomPass(new THREE.Vector2(W, H), 1.0, 0.5, 0.7);
const grade = new ShaderPass({
  uniforms: { tDiffuse: { value: null }, uFade: { value: 1 }, uFlash: { value: 0 }, uTime: { value: 0 }, uVig: { value: 0.55 } },
  vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
  fragmentShader: `uniform sampler2D tDiffuse; uniform float uFade,uFlash,uTime,uVig; varying vec2 vUv;
  void main(){ vec2 uv=vUv; vec2 d=uv-0.5; float ca=0.0035*dot(d,d)*4.0;
    vec3 c; c.r=texture2D(tDiffuse,uv-d*ca).r; c.g=texture2D(tDiffuse,uv).g; c.b=texture2D(tDiffuse,uv+d*ca).b;
    float v=1.0-uVig*smoothstep(0.3,1.0,length(d*vec2(1.0,0.62))*1.45); c*=v;
    float l=dot(c,vec3(0.2126,0.7152,0.0722));
    c=mix(c,c*vec3(0.9,1.0,1.1),(1.0-smoothstep(0.0,0.45,l))*0.45);
    float n=fract(sin(dot(uv*vec2(1080.,1920.)+fract(uTime*7.13)*100.0,vec2(12.9898,78.233)))*43758.5453);
    c+=(n-0.5)*0.022;
    c=mix(c,vec3(0.85,0.95,1.0),uFlash); c*=uFade;
    gl_FragColor=vec4(c,1.0); }`,
});
composer.addPass(rp); composer.addPass(bloom); composer.addPass(new OutputPass()); composer.addPass(grade);

const dips = [[21.7, 22.3], [29.7, 30.3], [49.75, 50.25], [52.9, 53.2], [55.3, 55.7]];
await loadSubs();

window.renderAt = (t) => {
  const i = Math.min(5, Math.floor(t / 10));
  const b = builders[i];
  if (!b) return false;
  const r = b.update(t);
  rp.scene = r.scene; rp.camera = r.camera;
  bloom.strength = r.bloom[0]; bloom.radius = r.bloom[1]; bloom.threshold = r.bloom[2];
  renderer.toneMappingExposure = r.exposure ?? 1.0;
  let f = 1;
  for (const [a, c] of dips) { const m = (a + c) / 2; if (t > a && t < c) f = Math.min(f, Math.abs(t - m) / ((c - a) / 2)); }
  f = Math.min(f, 1 - sseg(t, 59.3, 60.0));
  f = Math.min(f, sseg(t, 0.0, 0.12) * 0.999 + 0.001);
  grade.uniforms.uFade.value = f;
  grade.uniforms.uFlash.value = r.flash || 0;
  grade.uniforms.uTime.value = t;
  composer.render();
  overlay(t);
  return true;
};
window.ready = true;
