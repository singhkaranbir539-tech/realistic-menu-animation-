import * as THREE from 'three';

export function makeEarth(tex, radius = 1) {
  const uniforms = {
    uDay: { value: tex.day }, uNight: { value: tex.night }, uWater: { value: tex.water }, uClouds: { value: tex.clouds },
    uSun: { value: new THREE.Vector3(1, 0.25, 0.45).normalize() }, uCloudRot: { value: 0 }, uAlpha: { value: 1 },
  };
  const mat = new THREE.ShaderMaterial({
    uniforms, transparent: true,
    vertexShader: `varying vec2 vUv; varying vec3 vN; varying vec3 vW;
      void main(){ vUv=uv; vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform sampler2D uDay,uNight,uWater,uClouds; uniform vec3 uSun; uniform float uCloudRot,uAlpha;
      varying vec2 vUv; varying vec3 vN; varying vec3 vW;
      void main(){
        vec3 N=normalize(vN); vec3 V=normalize(cameraPosition-vW); vec3 L=normalize(uSun);
        vec3 day=texture2D(uDay,vUv).rgb;
        float water=texture2D(uWater,vUv).r;
        vec2 cuv=vUv+vec2(uCloudRot,0.0);
        float cl=texture2D(uClouds,cuv).r;
        float shadow=texture2D(uClouds,cuv+vec2(-0.0015,0.001)).r;
        float ndl=dot(N,L);
        float dayF=smoothstep(-0.15,0.2,ndl);
        vec3 col=day*1.5*max(ndl,0.0)*(1.0-0.35*shadow);
        col=mix(col, col*vec3(0.75,0.9,1.1), water*0.5);
        vec3 Hh=normalize(L+V);
        col+=vec3(1.0,0.85,0.65)*pow(max(dot(N,Hh),0.0),220.0)*water*0.5*dayF;
        col=mix(col, vec3(1.0)*(max(ndl,0.0)*1.35+0.004), cl*0.9);
        vec3 night=texture2D(uNight,vUv).rgb;
        col+=night*vec3(1.0,0.72,0.42)*1.1*(1.0-dayF)*(1.0-cl*0.8);
        float fres=pow(1.0-max(dot(N,V),0.0),2.6);
        col+=vec3(0.28,0.58,1.0)*fres*(0.06+1.3*smoothstep(-0.25,0.7,ndl));
        gl_FragColor=vec4(col,uAlpha);
      }`,
  });
  const earth = new THREE.Mesh(new THREE.SphereGeometry(radius, 128, 96), mat);
  const atmMat = new THREE.ShaderMaterial({
    uniforms: { uSun: uniforms.uSun, uAlpha: uniforms.uAlpha }, transparent: true, side: THREE.BackSide, blending: THREE.AdditiveBlending, depthWrite: false,
    vertexShader: `varying vec3 vN; varying vec3 vW; void main(){ vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vW=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform vec3 uSun; uniform float uAlpha; varying vec3 vN; varying vec3 vW;
      void main(){ vec3 V=normalize(cameraPosition-vW); vec3 N=normalize(vN);
        float rim=pow(clamp(-dot(N,V)/0.32,0.0,1.0),2.2);
        float lit=smoothstep(-0.4,0.6,dot(N,normalize(uSun)));
        gl_FragColor=vec4(vec3(0.3,0.6,1.0)*rim*(0.05+1.1*lit)*uAlpha,1.0); }`,
  });
  const atm = new THREE.Mesh(new THREE.SphereGeometry(radius * 1.05, 96, 64), atmMat);
  const g = new THREE.Group(); const tilt = new THREE.Group();
  tilt.rotation.z = THREE.MathUtils.degToRad(23.4);
  tilt.add(earth); g.add(tilt); g.add(atm);
  g.userData = { earth, uniforms, atm };
  return g;
}

export function makeClock() {
  const g = new THREE.Group();
  const face = new THREE.Mesh(new THREE.CircleGeometry(0.22, 96), new THREE.MeshStandardMaterial({ color: 0xf2ede2, roughness: 0.35, metalness: 0.0 }));
  g.add(face);
  const rim = new THREE.Mesh(new THREE.TorusGeometry(0.225, 0.014, 24, 128), new THREE.MeshStandardMaterial({ color: 0x9aa3ad, roughness: 0.25, metalness: 1.0 }));
  g.add(rim);
  const glass = new THREE.Mesh(new THREE.CircleGeometry(0.222, 96), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.02, metalness: 0.0, transparent: true, opacity: 0.08, envMapIntensity: 2.5 }));
  glass.position.z = 0.02; g.add(glass);
  const tickM = new THREE.MeshStandardMaterial({ color: 0x1b1f26, roughness: 0.5 });
  for (let i = 0; i < 60; i++) {
    const big = i % 5 === 0; const t = new THREE.Mesh(new THREE.BoxGeometry(big ? 0.008 : 0.003, big ? 0.03 : 0.012, 0.002), tickM);
    const a = (i / 60) * Math.PI * 2; const r = big ? 0.185 : 0.194;
    t.position.set(Math.sin(a) * r, Math.cos(a) * r, 0.002); t.rotation.z = -a; g.add(t);
  }
  const handM = new THREE.MeshStandardMaterial({ color: 0x15181d, roughness: 0.4, metalness: 0.3 });
  const mk = (w, l, m) => { const h = new THREE.Group(); const b = new THREE.Mesh(new THREE.BoxGeometry(w, l, 0.003), m); b.position.y = l * 0.4; h.add(b); return h; };
  const hour = mk(0.012, 0.11, handM), minute = mk(0.008, 0.16, handM);
  const second = mk(0.003, 0.19, new THREE.MeshStandardMaterial({ color: 0xc2302a, roughness: 0.4, emissive: 0x300000 }));
  hour.position.z = 0.005; minute.position.z = 0.008; second.position.z = 0.011;
  g.add(hour, minute, second);
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.006, 24), new THREE.MeshStandardMaterial({ color: 0x9aa3ad, metalness: 1, roughness: 0.2 }));
  cap.rotation.x = Math.PI / 2; cap.position.z = 0.013; g.add(cap);
  g.userData.setTime = (t) => { // t seconds
    const sec = 52 + t; second.rotation.z = -(Math.floor(sec) + Math.min(1, (sec % 1) / 0.12)) / 60 * Math.PI * 2;
    minute.rotation.z = -((14 + sec / 60) / 60) * Math.PI * 2;
    hour.rotation.z = -((10 + 14 / 60) / 12) * Math.PI * 2;
  };
  return g;
}
