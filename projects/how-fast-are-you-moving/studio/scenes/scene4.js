// "And the Sun isn't parked either. It drags us around the Milky Way at roughly 800,000 km/h."
K.html("#cam", K.wide("bg", "bg_cream.jpg", 3, 2200, 3813, -900) +
  K.piece("cr", "sheet_coral.png", 720, 480, 420, 380, 8, "shadow-lg") +
  '<svg class="ink" style="left:0;top:0" width="1080" height="1920"><path class="bay" stroke="#141d57" stroke-width="20" d="M 170 640 L 166 1400"/><path class="bay" stroke="#141d57" stroke-width="20" d="M 166 1400 L 914 1396"/><path class="bay" stroke="#141d57" stroke-width="20" d="M 914 1396 L 908 640"/></svg>' +
  '<div class="tag navy" id="pk" style="left:800px;top:560px;font-size:130px;padding:22px 38px;border:9px solid #fbf1d9">P</div>' +
  K.piece("gal", "galaxy.png", 30, 470, 1020, 1020, 0, "shadow-lg") +
  '<div id="orig" style="position:absolute;left:540px;top:980px;width:0;height:0"><svg class="ink" style="left:-300px;top:-300px" width="600" height="600"><path id="lap" stroke="#ffc62e" stroke-width="12" d="M 300 485 A 185 185 0 1 1 484 318"/></svg></div>' +
  '<div id="arm" style="position:absolute;left:540px;top:980px;width:0;height:0"><div id="sunp" style="position:absolute;left:0;top:185px;width:0;height:0"><div id="up" style="position:absolute;left:0;top:0;width:0;height:0">' + K.piece("sun", "sun.png", -270, -270, 540, 540, 0, "shadow-lg") + '</div></div></div>' +
  '<div id="lines" style="position:absolute;left:0;top:0"></div>');
K.html(".grade", '<div class="tag navy" id="t1" style="left:310px;top:1370px;font-size:70px">MILKY WAY</div><div class="tag sun sm" id="you" style="left:372px;top:1135px">YOU</div><div class="tag" id="t2" style="left:130px;top:1370px;font-size:52px">1 LAP = 230 MILLION YEARS</div>');
K.hud("km/h");
K.html("#hud", '<svg class="ink" style="left:75px;top:0" width="450" height="252"><path id="ck1" stroke="#141d57" stroke-width="7" d="M 330 60 L 292 104 L 318 128 L 262 176"/><path id="ck2" stroke="#141d57" stroke-width="6" d="M 292 104 L 232 92 L 205 118"/><path id="ck3" stroke="#141d57" stroke-width="6" d="M 318 128 L 372 146 L 384 184"/></svg>');
const cam = "#cam";
tl.set(cam, K.cam(540, 960, 1.1), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(540, 960, 1), { duration: 1.6, ease: "sine.out" }), 0);
// parked sun
tl.set("#sunp", { y: -160 }, 0);
K.pop(tl, "#sun", 0.05, { d: 0.45 });
document.querySelectorAll(".bay").forEach(function (b, i) { K.draw(tl, b, 0.25 + i * 0.22, 0.28); });
K.pop(tl, "#pk", 0.95, { rot: 6 });
// engine on: wobble, then the view tears open to the whole galaxy
K.shake(tl, "#up", 1.55, 2.6, 9, 4);
tl.to([".bay", "#pk", "#cr"], { opacity: 0, duration: 0.3 }, 2.7);
tl.fromTo("#gal", { scale: 4.2, opacity: 0, rotation: -40 }, { scale: 1, opacity: 1, rotation: 0, duration: 1.5, ease: "power3.inOut" }, 2.55);
tl.to("#sunp", { y: 0, scale: 0.11, duration: 1.5, ease: "power3.inOut" }, 2.55);
K.streaks(tl, document.getElementById("lines"), { n: 26, t0: 2.6, t1: 3.7, y0: 520, y1: 1500, dir: 1, seed: 6, cols: ["#ffc62e", "#f4513d", "#141d57"] });
K.tag(tl, "#t1", 4.1, -2.5, 7.75); K.tag(tl, "#you", 4.35, -5, 5.3);
// clockwise lap (galaxy seen from its north side)
tl.to("#gal", { rotation: 60, duration: 5.2, ease: "power1.in" }, 4.1);
tl.to("#arm", { rotation: 265, duration: 4.6, ease: "power1.inOut" }, 4.75); K.draw(tl, document.getElementById("lap"), 4.75, 4.6, "power1.inOut");
tl.set("#hud .num", { textContent: "107,000" }, 0); tl.set("#hud .needle", { rotation: 12 }, 0);
K.pop(tl, "#hud", 4.6); K.count(tl, 107000, 800000, 5.35, 1.5, "~"); K.needle(tl, 84, 5.35, 1.3, "power2.in"); K.quiver(tl, 84, 6.65, 9.45, 7); K.shake(tl, "#hud", 6.7, 9.4, 3, 9);
K.sub(tl, "~500,000 mph", 7.1);
K.draw(tl, document.getElementById("ck1"), 6.72, 0.12); K.draw(tl, document.getElementById("ck2"), 6.82, 0.1); K.draw(tl, document.getElementById("ck3"), 6.86, 0.1);
K.tag(tl, "#t2", 7.95, 2);
tl.to(cam, Object.assign(K.cam(540, 975, 1.08), { duration: 4.5, ease: "sine.inOut" }), 4.8);
tl.to(cam, Object.assign(K.cam(540, 980, 4), { duration: 0.55, ease: "power3.in" }), 9.45);
K.blurOut(tl, cam, 9.5, 0.5);
