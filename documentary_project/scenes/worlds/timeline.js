// 12-week periodisation visual: dark glass week tiles floating over a reflective
// floor, lit by phase. Params: mode 'onoff' | 'phases' | 'neutral', reveal (0..1),
// focusPhase (-1 none, 0..3), raise12 (0..1)
import { bokehParticles, rng, clamp, ease, smooth } from '../lib.js';

const PHASES = [ { w: [1, 4], col: 0xff4a36, name: 'STRENGTH + HYPERTROPHY' }, { w: [5, 8], col: 0xffa040, name: 'SLOW NEGATIVES' },
  { w: [9, 11], col: 0x4fd0e0, name: 'REST-PAUSE · CLUSTER' }, { w: [12, 12], col: 0xb0c4ff, name: 'DELOAD' } ];
export const TILE_X = (i) => (i - 6.5) * 1.32;
// 9:16 recomposition: the 12-week row becomes a 3 x 4 grid (one row per 4-week block)
const GRID = (i) => { const c = (i - 1) % 4, r = Math.floor((i - 1) / 4); return [(c - 1.5) * 1.32, 0.2 + (2 - r) * 2.05]; };

export async function build({ THREE, env, vertical }) {
  const pos = (i) => (vertical ? GRID(i) : [TILE_X(i), 0.2]);
  const scene = new THREE.Scene();
  scene.environment = env; scene.environmentIntensity = 0.35;
  scene.fog = new THREE.FogExp2(0x060609, 0.05);
  const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 80), new THREE.MeshPhysicalMaterial({ color: 0x08080a, roughness: 0.22, metalness: 0.2, clearcoat: 1, clearcoatRoughness: 0.08 }));
  floor.rotation.x = -Math.PI / 2; floor.position.y = -1.2; scene.add(floor);
  const tiles = [];
  const mkLabel = (txt) => { const c = document.createElement('canvas'); c.width = 256; c.height = 256; const x = c.getContext('2d');
    x.fillStyle = '#000'; x.fillRect(0, 0, 256, 256); x.fillStyle = '#fff'; x.textAlign = 'center';
    x.font = '600 34px Inter'; x.fillText('WEEK', 128, 92); x.font = '300 104px Inter'; x.fillText(txt, 128, 196);
    const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; };
  for (let i = 1; i <= 12; i++) {
    const g = new THREE.Group(); g.position.set(pos(i)[0], pos(i)[1], 0);
    const glass = new THREE.Mesh(new THREE.BoxGeometry(1.08, 1.5, 0.12), new THREE.MeshPhysicalMaterial({ color: 0x101216, roughness: 0.12, metalness: 0.1, clearcoat: 1, clearcoatRoughness: 0.05, emissive: 0x000000 }));
    const face = new THREE.Mesh(new THREE.PlaneGeometry(0.8, 0.8), new THREE.MeshBasicMaterial({ map: mkLabel(String(i)), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, color: 0x555555 }));
    face.position.set(0, 0.1, 0.065);
    const bar = new THREE.Mesh(new THREE.BoxGeometry(1.0, 0.035, 0.02), new THREE.MeshBasicMaterial({ color: 0x222222 }));
    bar.position.set(0, -0.62, 0.07);
    const edge = new THREE.LineSegments(new THREE.EdgesGeometry(new THREE.BoxGeometry(1.08, 1.5, 0.12)), new THREE.LineBasicMaterial({ color: 0x444a50, transparent: true, opacity: 0.6 }));
    const light = new THREE.PointLight(0xffffff, 0, 3.5, 2); light.position.set(0, -0.2, 0.6);
    g.add(glass, face, bar, edge, light); scene.add(g);
    tiles.push({ g, glass, face, bar, edge, light, phase: PHASES.findIndex(p => i >= p.w[0] && i <= p.w[1]) });
  }
  // backdrop: soft volumetric gradient wall
  const wall = new THREE.Mesh(new THREE.PlaneGeometry(60, 20), new THREE.ShaderMaterial({ depthWrite: false,
    vertexShader: 'varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }',
    fragmentShader: 'varying vec2 vUv; void main(){ float d=length((vUv-vec2(0.5,0.42))*vec2(1.0,2.2)); vec3 c=mix(vec3(0.07,0.02,0.025),vec3(0.012,0.012,0.016),smoothstep(0.0,0.5,d)); gl_FragColor=vec4(c,1.0);} ' }));
  wall.position.set(0, 3, -10); scene.add(wall);
  const key = new THREE.SpotLight(0xffe0d0, 60, 40, 0.8, 0.9, 1.5); key.position.set(0, 8, 6);
  scene.add(key, new THREE.HemisphereLight(0x20242c, 0x050505, 0.5));
  scene.add(bokehParticles({ count: 700, box: [30, 10, 16], center: [0, 1.5, -2], colors: [0xff6a50, 0x60c8e0, 0xffc080], size: 0.02, intensity: 0.7 }));
  const col = new THREE.Color(), dim = new THREE.Color(0x30343a);
  const anchors = {};
  for (let i = 1; i <= 12; i++) anchors['w' + i] = () => [pos(i)[0], tiles[i - 1].g.position.y + 0.8, 0];
  const mid = (a, b) => [(pos(a)[0] + pos(b)[0]) / 2, Math.max(pos(a)[1], pos(b)[1]) + 0.95, 0];
  PHASES.forEach((p, k) => anchors['p' + k] = () => (vertical ? [pos(p.w[1])[0] + 0.2, pos(p.w[1])[1] + 0.95, 0] : mid(p.w[0], p.w[1])));
  anchors.on = () => mid(1, 4); anchors.off = () => (vertical ? [pos(8)[0], pos(8)[1] + 0.95, 0] : mid(5, 12));
  // vertical: move the landscape camera onto the grid. The point the camera looks at on the tile plane is
  // read as a fractional week index; the camera is translated by (grid position - row position) of that week,
  // interpolating between neighbouring tiles so pans sweep smoothly between rows. Wide shots are tightened.
  const fw = (w) => { const a = Math.max(1, Math.min(12, Math.floor(w))), b = Math.min(12, a + 1), k = Math.max(0, Math.min(1, w - a));
    const A = pos(a), B = pos(b), ka = k * k * (3 - 2 * k); return [A[0] + (B[0] - A[0]) * ka, A[1] + (B[1] - A[1]) * ka]; };
  const remap = (cam) => {
    const d = new THREE.Vector3(); cam.getWorldDirection(d); if (Math.abs(d.z) < 1e-3) return;
    const tt = -cam.position.z / d.z; const x = cam.position.x + d.x * tt;
    const w = Math.max(1, Math.min(12, x / 1.32 + 6.5)); const g = fw(w);
    cam.position.x += g[0] - x; cam.position.y += g[1] - 0.2;
    if (tt > 9) { cam.fov *= 0.52; cam.updateProjectionMatrix(); }
  };
  return {
    anchors,
    scene, clear: 0x060608,
    update({ t, P, cam }) {
      if (vertical) remap(cam);
      const mode = P('mode', 'phases'), reveal = P('reveal', 1), fp = P('focusPhase', -1), raise12 = P('raise12', 0);
      tiles.forEach((T, idx) => {
        const i = idx + 1; const k = ease.out(clamp(reveal * 13 - idx));
        let c = dim, on = 0.15;
        if (mode === 'onoff') { if (i <= 4) { c = col.set(0xff4a36); on = 1; } else { c = col.set(0x8090a0); on = 0.22; } }
        else if (mode === 'phases') { c = col.set(PHASES[T.phase].col); on = fp < 0 ? 0.85 : (T.phase === fp ? 1.1 : 0.12); }
        on *= k;
        T.bar.material.color.copy(c).multiplyScalar(0.25 + on * 2.2);
        T.face.material.color.setScalar(0.25 + on * 0.75);
        T.edge.material.color.copy(c).multiplyScalar(0.3 + on * 0.9);
        T.glass.material.emissive.copy(c).multiplyScalar(on * 0.09);
        T.light.color.copy(c); T.light.intensity = on * 1.6;
        const lift = (mode === 'phases' && T.phase === fp ? 0.18 : 0) + (i === 12 ? raise12 * 0.5 : 0);
        T.g.position.y = pos(i)[1] + lift + Math.sin(t * 0.8 + idx * 0.5) * 0.025 + (1 - k) * -0.4;
        T.g.rotation.y = Math.sin(t * 0.3 + idx) * 0.03;
        T.g.visible = k > 0.001;
      });
    },
  };
}
