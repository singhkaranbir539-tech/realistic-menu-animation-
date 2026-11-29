import * as THREE from 'three';
import { W, H, NOISE, Lines, fsQuad, glowSprite, dust, tesseract, cell16, project4, seg, sseg, eseg, lerp, rng, hdr } from './lib.js';

const EYE_FRAG = NOISE + /* glsl */ `
uniform vec2 uRes; uniform float uTime, uZoom, uDil, uAlpha;
varying vec2 vUv;
float lashes(float s, float d, float seed, float spacing, float lmin, float lmax, float curlK){
  float cov=0.0;
  for(int k=-5;k<=5;k++){
    float base=(floor(s/spacing)+float(k))*spacing;
    float h=hash13(vec3(base*97.0,seed,1.0));
    float h2=hash13(vec3(base*53.0,seed,4.0));
    float len=lmin+(lmax-lmin)*h;
    float lean=base*1.1+(h2-0.5)*0.25;
    float x=base+lean*d+curlK*d*d*sign(base+0.0001);
    float w=0.0026*(1.0-d/len)+0.0004;
    float m=step(0.0,d)*step(d,len)*smoothstep(w,w*0.35,abs(s-x));
    cov=max(cov,m*(0.75+0.25*h2));
  }
  return cov;
}
void main(){
  vec2 p=(gl_FragCoord.xy-0.5*uRes)/uRes.x;
  p.y-=0.02;
  p/=uZoom;
  vec2 eo=vec2(sin(uTime*1.3)*0.0025+sin(uTime*3.7+1.0)*0.0009, cos(uTime*1.1)*0.0018+sin(uTime*2.9)*0.0007);
  vec2 q=p-eo;
  float r=length(q); float a=atan(q.y,q.x);
  float RI=0.40; float RP=0.115*(1.0+uDil);
  float rn=clamp((r-RP)/(RI-RP),0.0,1.0);
  vec2 cs=vec2(cos(a),sin(a));
  float fib=fbm(vec3(cs*34.0, rn*2.2));
  float fib2=fbm(vec3(cs*95.0, rn*5.0+3.0));
  float fib3=fbm(vec3(cs*180.0, rn*9.0+7.0));
  float coll=0.33+0.08*(fbm(vec3(cs*5.0,1.7))-0.5)*2.0;
  vec3 outer=mix(vec3(0.02,0.14,0.22), vec3(0.06,0.42,0.52), fib);
  outer=mix(outer, vec3(0.22,0.42,0.26), smoothstep(0.45,0.75,fbm(vec3(cs*4.0,rn*3.0+5.0)))*0.7);
  vec3 inner=mix(vec3(0.42,0.22,0.05), vec3(1.0,0.66,0.2), fib2);
  vec3 iris=mix(inner, outer, smoothstep(coll-0.04, coll+0.06, rn));
  iris*=0.35+1.0*fib2*fib3*2.2;
  iris+=vec3(0.9,0.8,0.55)*smoothstep(0.62,0.8,fib2)*0.25*(1.0-rn);
  float cr=fbm(vec3(cs*11.0, rn*4.0+9.0));
  iris*=1.0-0.7*smoothstep(0.6,0.7,cr)*smoothstep(0.3,0.42,rn)*(1.0-smoothstep(0.78,0.9,rn));
  iris*=mix(1.0,0.18,smoothstep(0.80,1.0,rn));
  iris=mix(vec3(0.10,0.05,0.02), iris, smoothstep(0.0,0.03,rn));
  float sp=pow(vnoise(vec3(q*1400.0,1.0)),24.0)*step(0.08,rn)*(1.0-rn);
  iris+=vec3(0.35,0.9,1.0)*sp*4.0;
  // sclera
  vec3 scl=vec3(0.66,0.60,0.58);
  float vein=1.0-abs(fbm(vec3(q*12.0,2.0))*2.0-1.0); vein=pow(vein,16.0);
  float vein2=1.0-abs(fbm(vec3(q*34.0,7.0))*2.0-1.0); vein2=pow(vein2,22.0);
  float vmask=smoothstep(RI+0.01,RI+0.1,r);
  scl=mix(scl, vec3(0.55,0.08,0.07), clamp(vein*0.75+vein2*0.55,0.0,1.0)*vmask);
  scl*=1.0-0.5*smoothstep(0.42,0.62,r);
  float pupilM=smoothstep(RP+0.003,RP-0.002,r);
  float irisM=smoothstep(RI+0.008,RI-0.006,r);
  vec3 col=mix(scl, iris, irisM);
  col=mix(col, vec3(0.002,0.003,0.006), pupilM);
  // limbal shading of cornea dome
  col*=1.0-0.25*smoothstep(0.2,0.42,r)*irisM;
  // corneal reflections
  vec2 h1=q-vec2(-0.13,0.15);
  float box=max(abs(h1.x)-0.05,abs(h1.y)-0.034);
  float win=smoothstep(0.014,-0.012,box);
  float bars=step(0.004,abs(h1.x))*step(0.003,abs(h1.y));
  col+=vec3(1.0,0.98,0.95)*win*mix(0.55,1.0,bars)*0.9;
  col+=vec3(0.7,0.9,1.0)*exp(-dot(h1,h1)*40.0)*0.08;
  vec2 h2=q-vec2(0.105,-0.085);
  col+=vec3(0.85,0.95,1.0)*exp(-dot(h2,h2)*12000.0)*1.1;
  float rim=exp(-pow((r-RI*1.02)/0.013,2.0))*smoothstep(0.2,1.0,dot(cs,normalize(vec2(0.75,-0.65))));
  col+=vec3(0.15,0.75,1.0)*rim*1.1;
  col+=vec3(0.1,0.55,0.9)*exp(-pow((r-RI*0.97)/0.04,2.0))*0.08;
  // eyelids (fixed, do not follow the eye)
  float yu=0.355-0.80*p.x*p.x; float yl=-0.405+0.60*p.x*p.x;
  float du=p.y-yu; float dl=yl-p.y;
  col*=1.0-0.65*smoothstep(-0.09,0.0,du);
  col*=1.0-0.35*smoothstep(-0.05,0.0,dl);
  vec3 skin=vec3(0.36,0.22,0.17)*(0.75+0.35*fbm(vec3(p*160.0,3.0)));
  skin*=0.94+0.06*sin(p.y*260.0+fbm(vec3(p*30.0,1.0))*8.0);
  skin*=1.0-0.4*smoothstep(0.0,0.25,max(du,dl));
  float margin=smoothstep(0.0,0.004,du)*smoothstep(0.022,0.012,du);
  vec3 lidc=mix(skin, vec3(0.75,0.42,0.38), margin);
  lidc+=vec3(1.0)*smoothstep(0.004,0.008,du)*smoothstep(0.014,0.009,du)*0.35;
  float lowm=smoothstep(0.0,0.004,dl)*smoothstep(0.02,0.01,dl);
  vec3 lidl=mix(skin, vec3(0.78,0.45,0.42), lowm);
  lidl+=vec3(1.0)*smoothstep(0.0,0.003,dl)*smoothstep(0.008,0.004,dl)*0.45;
  col=mix(col, lidc, smoothstep(0.0,0.002,du));
  col=mix(col, lidl, smoothstep(0.0,0.002,dl));
  float lu=lashes(p.x, du-0.012, 1.0, 0.0095, 0.08, 0.16, 1.6);
  float ll=lashes(p.x, dl-0.012, 2.0, 0.013, 0.025, 0.05, 1.0);
  col=mix(col, vec3(0.025,0.018,0.015), max(lu,ll*0.9));
  // tear film sheen
  col+=vec3(0.6,0.8,1.0)*pow(fbm(vec3(q*40.0,uTime*0.05)),6.0)*0.08*irisM;
  gl_FragColor=vec4(col*0.92, uAlpha);
}`;

const BG_FRAG = NOISE + `
uniform vec2 uRes; uniform float uTime, uGlow; varying vec2 vUv;
void main(){ vec2 p=(gl_FragCoord.xy-0.5*uRes)/uRes.x;
  float r=length(p);
  vec3 c=vec3(0.004,0.006,0.014);
  c+=vec3(0.02,0.07,0.12)*exp(-r*r*3.0)*uGlow;
  c+=vec3(0.05,0.03,0.08)*fbm(vec3(p*3.0,uTime*0.05))*0.35*uGlow;
  gl_FragColor=vec4(c,1.0); }`;

export function buildS1(ctx) {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(35, W / H, 0.05, 500);
  const bgU = { uRes: { value: new THREE.Vector2(W, H) }, uTime: { value: 0 }, uGlow: { value: 0 } };
  const bg = fsQuad(BG_FRAG, bgU); scene.add(bg);
  const eyeU = { uRes: { value: new THREE.Vector2(W, H) }, uTime: { value: 0 }, uZoom: { value: 1 }, uDil: { value: 0 }, uAlpha: { value: 1 } };
  const eye = fsQuad(EYE_FRAG, eyeU); eye.material.transparent = true; eye.renderOrder = -999; scene.add(eye);

  const group = new THREE.Group(); scene.add(group);
  const T = tesseract(), C = cell16();
  const r = rng(7);
  const objs = [
    { shape: T, c: [0, 0, 0], s: 1.0, sp: [0.55, 0.32, 0.21], ph: 0, main: true },
    { shape: T, c: [0, 0, 0], s: 0.42, sp: [-0.7, 0.45, 0.3], ph: 1.2, main: true, gold: true },
  ];
  for (let i = 0; i < 9; i++) {
    const ang = r() * Math.PI * 2, rad = 1.6 + r() * 2.4;
    objs.push({ shape: r() < 0.5 ? T : C, c: [Math.cos(ang) * rad, Math.sin(ang) * rad * 1.4, -2.5 - r() * 7], s: 0.35 + r() * 0.5,
      sp: [r() - 0.5, r() - 0.5, r() - 0.5].map((x) => x * 1.6), ph: r() * 6, gold: r() < 0.22 });
  }
  const lines = new Lines(objs.length * 32, { width: 2.6, vertexColors: true });
  group.add(lines.obj);
  const dst = dust(900, 9, 11, 0x9fdcff, 0.035); group.add(dst);
  const nodes = []; // glowing vertex nodes for main tesseract
  for (let i = 0; i < 16; i++) { const s = glowSprite(hdr(0xbfefff, 1.4), 0.18, 0); group.add(s); nodes.push(s); }
  const point = glowSprite(hdr(0xcff2ff, 1.3), 0.5, 0); scene.add(point);
  const pointCore = glowSprite(hdr(0xffffff, 1.2), 0.14, 0); scene.add(pointCore);

  const cyan = new THREE.Color(0.35, 1.5, 2.4), vio = new THREE.Color(1.1, 0.6, 2.2), gold = new THREE.Color(2.4, 1.5, 0.45);
  const tmpA = new THREE.Color(), tmpB = new THREE.Color();
  const zoomAt = (t) => (t < 2 ? 1 + 0.06 * t : 1.12 * Math.exp(1.03 * Math.pow(t - 2, 1.5)));
  const K = (0.7 * 0.115 * 1080) / 304.5 / 1.3;

  function update(t) {
    bgU.uTime.value = t; eyeU.uTime.value = t;
    const zoom = zoomAt(t);
    eyeU.uZoom.value = zoom; eyeU.uDil.value = 0.05 * Math.sin(t * 0.9) + 0.06 * sseg(t, 1.0, 2.5);
    eyeU.uAlpha.value = 1 - sseg(t, 3.3, 4.0); eye.visible = t < 4.0;
    bgU.uGlow.value = sseg(t, 3.0, 4.5) * (1 - 0.6 * sseg(t, 5, 8));

    const S = K * zoomAt(Math.min(t, 3.6));
    group.scale.setScalar(S);
    // camera
    let z;
    if (t < 3.6) z = 10;
    else { const tau = Math.min(t - 3.6, 1.08); z = 10 * Math.exp(-1.95 * tau + 0.9 * tau * tau); }
    const zh = 10 * Math.exp(-1.95 * 1.08 + 0.9 * 1.08 * 1.08);
    if (t > 5) z = lerp(zh, 8, eseg(t, 5, 7.6));
    if (t > 8) z = lerp(8, 7.2, seg(t, 8, 10));
    const az = 0.5 * sseg(t, 3.9, 5.3) * (1 - eseg(t, 5.3, 7.8));
    const el = 0.18 * sseg(t, 4.0, 5.3) * (1 - eseg(t, 5.3, 7.8));
    camera.position.set(Math.sin(az) * Math.cos(el) * z, Math.sin(el) * z, Math.cos(az) * Math.cos(el) * z);
    camera.lookAt(0, 0, 0);

    const e = eseg(t, 5.0, 7.7);
    const mainOp = (t < 2 ? 0.45 : lerp(0.45, 1, seg(t, 2, 3))) * (1 - sseg(t, 7.4, 8.1));
    const satOp = sseg(t, 2.6, 3.6) * (1 - sseg(t, 5.0, 6.6));
    lines.begin();
    nodes.forEach((n) => (n.material.opacity = 0));
    for (const o of objs) {
      const op = o.main ? mainOp : satOp; if (op <= 0.001) continue;
      const ang = { xw: o.ph + t * o.sp[0], yw: o.ph * 0.7 + t * o.sp[1], zw: o.ph * 0.3 + t * o.sp[2], xy: 0.4 + t * 0.08, xz: 0.3 + t * 0.12 };
      const k = 1 - e;
      const P = o.shape.v.map((v) => project4(v, ang).multiplyScalar(o.s * Math.pow(k, 1.2)).add(new THREE.Vector3(o.c[0] * k, o.c[1] * k, o.c[2] * k)));
      for (const [i, j] of o.shape.e) {
        const ci = o.gold ? gold : cyan, cj = o.gold ? gold : vio;
        const wi = (o.shape.v[i][3] + 1) / 2, wj = (o.shape.v[j][3] + 1) / 2;
        tmpA.copy(ci).lerp(cj, wi).multiplyScalar(op * (0.4 + 0.8 * e));
        tmpB.copy(ci).lerp(cj, wj).multiplyScalar(op * (0.4 + 0.8 * e));
        lines.add(P[i], P[j], tmpA, tmpB);
      }
      if (o === objs[0]) P.forEach((p, i) => { nodes[i].position.copy(p); nodes[i].material.opacity = op * 0.9 * (1 - e * 0.3); });
    }
    lines.end();
    dst.material.opacity = 0.55 * sseg(t, 2.6, 3.6) * (1 - sseg(t, 5.0, 7.0));
    dst.rotation.y = t * 0.03;
    const po = sseg(t, 7.0, 8.0);
    const pulse = 1 + 0.07 * Math.sin((t - 8) * 5.0) * sseg(t, 8, 8.5);
    point.material.opacity = po; point.scale.setScalar(0.5 * pulse * (1 + 1.5 * (1 - po)));
    pointCore.material.opacity = po;
    const eb = sseg(t, 3.0, 3.8);
    return { scene, camera, bloom: [lerp(0.3, 1.0, eb), lerp(0.35, 0.55, eb), lerp(0.95, 0.6, eb)] };
  }
  return { update };
}
