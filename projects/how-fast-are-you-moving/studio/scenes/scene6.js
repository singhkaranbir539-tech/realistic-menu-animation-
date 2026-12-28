// "Measured against the oldest light in the universe, you've traveled 20,000 km since this video began. Still sitting still?"
K.html("#cam", K.wide("bg", "bg_navy.jpg", 3, 2200, 3813, -900) + K.piece("s1", "starfield.png", -60, 560, 380, 470, -8) + K.piece("s2", "starfield.png", 770, 1130, 380, 460, 8) +
  '<div class="pin" id="glow" style="left:-110px;top:500px;width:1300px;height:1040px;border-radius:50%;background:radial-gradient(ellipse,rgba(120,190,255,.6),rgba(80,120,255,0) 66%)"></div>' +
  K.piece("cmb", "cmb.png", 15, 735, 1050, 546, -2, "shadow-lg") +
  '<svg class="ink" style="left:0;top:0" width="1080" height="1920"><path id="path" stroke="#141d57" stroke-width="30" d="M 130 1130 C 300 1250 420 860 600 960 C 740 1040 800 930 930 850"/><path id="path2" stroke="#ffc62e" stroke-width="15" d="M 130 1130 C 300 1250 420 860 600 960 C 740 1040 800 930 930 850"/></svg>' +
  '<div id="ride" class="pin shadow" style="left:0;top:0;width:250px;height:255px"><img src="assets/chair.png"/></div>');
K.html(".grade", '<div class="tag" id="t1" style="left:95px;top:1330px;font-size:60px">OLDEST LIGHT WE CAN SEE</div><div class="tag sun" id="t3" style="left:135px;top:1340px;font-size:56px">SINCE THIS VIDEO BEGAN</div>');
K.hud("km");
// final set: identical to the first frame of scene 1, so the Short loops
K.html(".grade", '<div id="end" style="position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden"><div id="cam2" style="position:absolute;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0">' + K.wide("bg2", "bg_paper.png", 2, 2240, 3840, -900) +
  '<div class="pin" id="chw" style="left:160px;top:590px;width:760px;height:775px">' + K.piece("chair", "chair.png", 0, 0, 760, 775, 0, "shadow-lg") + '</div><svg class="ink" id="qm" style="left:0;top:0" width="1080" height="1920"><path id="ring" stroke="#f4513d" stroke-width="18" d="M 560 545 C 860 540 1010 740 990 1000 C 970 1270 760 1430 520 1420 C 250 1410 80 1230 90 960 C 100 700 280 550 600 552"/></svg></div>' +
  '<div class="tag" id="t2" style="left:125px;top:330px;font-size:96px">SITTING STILL?</div></div>');
const cam = "#cam";
tl.set(cam, K.cam(540, 1000, 1.9), 0); K.blurIn(tl, cam, 0);
tl.to(cam, Object.assign(K.cam(540, 960, 1), { duration: 1.5, ease: "power3.out" }), 0.05);
K.pop(tl, "#cmb", 0.1, { rot: -2, from: 0.5, d: 0.5, ease: "back.out(1.4)" });
tl.fromTo("#glow", { scale: 0.9 }, { scale: 1.12, duration: 1.6, ease: "sine.inOut", yoyo: true, repeat: 3 }, 0);
K.tag(tl, "#t1", 1.2, -2.5, 2.85);
const P = document.getElementById("path"), PL = P.getTotalLength(), xs = [], ys = [];
for (let i = 0; i <= 24; i++) { const q = P.getPointAtLength((PL * i) / 24); xs.push(q.x - 125); ys.push(q.y - 235); }
tl.set("#ride", { x: xs[0], y: ys[0], scale: 0 }, 0); tl.to("#ride", { scale: 1, duration: 0.35, ease: "back.out(2.2)" }, 2.5);
tl.to("#ride", { keyframes: { x: xs, y: ys, easeEach: "none" }, duration: 2.7, ease: "power1.inOut" }, 3.0);
K.draw(tl, P, 3.0, 2.7, "power1.inOut"); K.draw(tl, document.getElementById("path2"), 3.0, 2.7, "power1.inOut");
K.pop(tl, "#hud", 2.7); K.needle(tl, 86, 2.9, 0.8); K.quiver(tl, 84, 3.7, 6.3, 5); K.count(tl, 0, 20000, 3.0, 1.9, "~"); K.sub(tl, "370 km every second", 5.0);
K.tag(tl, "#t3", 4.85, 2);
tl.to(cam, Object.assign(K.cam(560, 965, 1.08), { duration: 3.4, ease: "sine.inOut" }), 2.9);
// yellow paper drops back in
tl.fromTo("#end", { y: -1960 }, { y: 0, duration: 0.42, ease: "power3.in" }, 6.12);
tl.set("#cam2", K.cam(540, 960, 1.12), 0); tl.to("#cam2", Object.assign(K.cam(540, 960, 1), { duration: 3.0, ease: "power2.out" }), 6.54);
tl.fromTo("#chw", { scaleY: 0.86, scaleX: 1.08, transformOrigin: "50% 100%" }, { scaleY: 1, scaleX: 1, duration: 0.7, ease: "elastic.out(1,0.4)", immediateRender: false }, 6.54);
K.tag(tl, "#t2", 7.35, -3, 9.55);
K.draw(tl, document.getElementById("ring"), 7.8, 0.9); tl.to("#qm", { opacity: 0, duration: 0.25 }, 9.55);
