// "But his real obsession was the mail. Where there was no bridge, letters crossed rivers by boat. Smith wanted them to cross by rocket."
let H = K.back("bg_ink.jpg", -340, -310) + '<img class="pin" src="assets/bg_kraft.jpg" style="left:-340px;top:1190px;width:2600px"/><div id="rain"></div>' + K.at("big", "envelope_0.png", 960, 560, 860, -6, "shadow-lg") + K.text("m1", "", 700, 130, 130, -4, "THE MAIL");
H += K.at("sun", "sun.png", 960, 1840, 520, 0, "shadow-lg") + K.strip("hill", "land_b.png", -700, 1890, 420) + K.strip("riv", "water_b.png", -900, 2060, 420) +
  '<svg class="ink" style="left:0;top:1500px" width="1920" height="1080"><g id="br"><path class="bd" stroke="#30241f" stroke-width="10" stroke-dasharray="26 20" d="M 330 560 L 1600 560 M 330 560 C 700 330 1220 330 1600 560"/><path class="bd" stroke="#30241f" stroke-width="7" stroke-dasharray="16 16" d="M 560 455 L 560 560 M 760 410 L 760 560 M 960 394 L 960 560 M 1160 410 L 1160 560 M 1370 458 L 1370 560"/></g><path id="x1" stroke="#c3421a" stroke-width="30" d="M 790 330 L 1140 640"/><path id="x2" stroke="#c3421a" stroke-width="30" d="M 1140 330 L 790 640"/></svg>' +
  '<div id="boatw" class="pin" style="left:0;top:0;width:10px;height:10px">' + K.at("boat", "boat.png", 480, 2090, 560, 0, "shadow") + "</div>" + K.strip("riv2", "water_a.png", -600, 2200, 420) +
  K.bank("bl", 620, 2130) + K.bank("brk", 1330, 2150, 1) +
  K.text("s1", "ink", 1180, 1590, 96, 4, "NO BRIDGE") + K.text("s2", "type", 800, 1760, 74, -3, "slow&hellip;") + '<div id="trail"></div><div id="rw" class="pin" style="left:0;top:0;width:10px;height:10px"><div id="ry" class="pin" style="left:0;top:0;width:10px;height:10px">' + K.rocket("rk", 0, 0, 760, 0, "rocket.png", "shadow-lg") + "</div></div>" + K.text("s3", "", 640, 1545, 104, -3, "BY ROCKET");
K.html("#cam", H);
const cam = "#cam", r = K.rng(12);
for (let i = 0; i < 26; i++) { K.html("#rain", K.at("e" + i, "envelope_" + (i % 2) + ".png", 60 + r() * 1800, 540, 170 + r() * 200, 0)); const t = -0.6 + r() * 1.6; tl.fromTo("#e" + i, { y: -900, rotation: r() * 200 - 100 }, { y: 1000, x: r() * 300 - 150, rotation: r() * 300 - 150, duration: 1.7 + r() * 0.8, ease: "none" }, Math.max(0, t)); if (t < 0) tl.set("#e" + i, { opacity: 1 }, 0); }
tl.set(cam, K.cam(960, 540, 2.6), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 1.4, ease: "power3.out" }), 0);
tl.fromTo("#big", { scale: 0.2, rotation: -120 }, { scale: 1, rotation: -6, duration: 0.8, ease: "back.out(1.4)" }, 0.6); K.tag(tl, "#m1", 1.7, -4);
tl.set("#rain", { opacity: 0 }, 2.84);
tl.to(cam, Object.assign(K.cam(960, 2040, 1), { duration: 0.85, ease: "power4.inOut" }), 2.35);
tl.fromTo(cam, { filter: "blur(0px)" }, { filter: "blur(16px)", duration: 0.4, ease: "power2.in", immediateRender: false }, 2.38); tl.to(cam, { filter: "blur(0px)", duration: 0.35, ease: "power2.out" }, 2.8);
gsap.set("#br", { opacity: 0 }); tl.to("#br", { opacity: 1, duration: 0.25 }, 3.0); K.draw(tl, document.getElementById("x1"), 3.5, 0.14, "power2.in"); K.draw(tl, document.getElementById("x2"), 3.68, 0.14, "power2.in"); K.tag(tl, "#s1", 3.62, 4, 5.3);
tl.to(["#br", "#x1", "#x2"], { opacity: 0, duration: 0.3 }, 4.6);
tl.to("#riv", { x: -170, duration: 7, ease: "none" }, 3); tl.to("#riv2", { x: 130, duration: 7, ease: "none" }, 3);
tl.fromTo("#boatw", { x: -160 }, { x: 560, duration: 6.4, ease: "none" }, 3.4); for (let t = 3.4; t < 9.8; t += 0.8) tl.to("#boat", { y: Math.round(t / 0.8) % 2 ? 9 : -9, rotation: Math.round(t / 0.8) % 2 ? 2.2 : -2.2, duration: 0.8, ease: "sine.inOut" }, t);
K.tag(tl, "#s2", 5.6, -3, 7.7);
// rocket overtakes the boat along an arc
K.burn(tl, "#rk", 7.6, 10, 3); tl.set("#rk", { opacity: 0 }, 0); tl.set("#rk", { opacity: 1 }, 7.8);
tl.fromTo("#rw", { x: -500 }, { x: 2500, duration: 1.7, ease: "none" }, 7.85); tl.fromTo("#ry", { y: 2140 }, { y: 1850, duration: 0.85, ease: "sine.out" }, 7.85); tl.to("#ry", { y: 2140, duration: 0.85, ease: "sine.in" }, 8.7); tl.fromTo("#rk", { rotation: -26 }, { rotation: 26, duration: 1.7, ease: "none", immediateRender: false }, 7.85);
K.smoke(tl, "#trail", { n: 16, size: 150, t: 8.0, spread: 1.45, reach: 26, hold: 0.7, seed: 15, path: function (u) { return [-480 + 2600 * u, 2140 - 290 * Math.sin(Math.PI * Math.min(1, u * 0.98))]; } });
K.tag(tl, "#s3", 8.36, -3);
tl.to(cam, Object.assign(K.cam(970, 2030, 1.05), { duration: 4, ease: "sine.inOut" }), 3.4);
tl.to(cam, { x: "-=2100", duration: 0.5, ease: "power3.in" }, 9.5); K.blurOut(tl, cam, 9.5, 0.5);
