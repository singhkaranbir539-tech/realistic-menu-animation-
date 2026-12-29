// "The British wanted one time for all of India, set by a line through the middle. But the sun reaches Bombay thirty-nine minutes later."
const BX = 513, BY = 609, LX = 1116;
K.html("#cam", '<img class="pin" src="assets/map.jpg" style="left:-240px;top:-244px;width:2400px"/><div id="ng" class="pin" style="left:-2700px;top:-310px;width:3000px;height:1700px;mix-blend-mode:multiply;opacity:.72"><img src="assets/night.png" style="width:100%;height:100%"/></div>' +
  '<svg class="ink" style="left:0;top:0" width="1920" height="1080"><path id="ln" stroke="#c3421a" stroke-width="14" stroke-dasharray="1" d="M 1116 -40 C 1121 200 1110 700 1117 1120"/><path id="ar" stroke="#f6e9cc" stroke-width="12" d="M 1085 512 C 930 440 720 450 560 575 M 560 575 l 58 -8 M 560 575 l 22 -54"/><circle cx="513" cy="609" r="17" style="fill:#de5c22" stroke="#f6e9cc" stroke-width="6"/><circle id="ps" cx="513" cy="609" r="28" stroke="#de5c22" stroke-width="10"/></svg>' +
  K.at("sun", "sun.png", 2300, 210, 330, 0, "shadow-lg") + K.text("t2", "", 1160, 610, 66, 3, "THE LINE") + K.text("t3", "ink", 250, 660, 70, -3, "BOMBAY") + '<div class="tag cream" id="t4" style="left:640px;top:300px;font-size:104px">+<span id="num">0</span> MIN</div>' +
  '<div id="tr" class="pin" style="left:0;top:0;width:1920px;height:1080px">' + K.strip("gd", "land_a.png", -500, 800, 480) + K.at("lo", "loco.png", 900, 610, 1050, 0, "shadow-lg") + '<div id="sm"></div></div>' + K.text("t1", "ink", 290, 90, 104, -3, "ONE INDIA, ONE TIME"));
const cam = "#cam"; tl.set(cam, K.cam(960, 540, 1), 0); K.blurIn(tl, cam, 0);
tl.fromTo("#lo", { x: -1500 }, { x: 90, duration: 1.3, ease: "power2.out" }, 0.05); tl.to("#lo", { x: 1900, duration: 1.0, ease: "power2.in" }, 1.85); tl.fromTo("#gd", { x: 0 }, { x: -420, duration: 3, ease: "none" }, 0);
for (let i = 0; i < 18; i++) tl.to("#lo > .boil > img", { y: i % 2 ? 0 : -7, duration: 0.08, ease: "none" }, 0.05 + i * 0.16);
K.smoke(tl, "#sm", { n: 13, size: 200, t: 0.3, spread: 1.9, reach: 45, dy: -110, dx: -90, hold: 0.3, seed: 22, path: function (u) { const t = 0.42 + 1.9 * u, p = Math.min(1, (t - 0.05) / 1.3), q = Math.max(0, t - 1.85); return [1225 - 1500 + 1590 * (1 - Math.pow(1 - p, 3)) + 1810 * q * q * q, 385]; } });
K.tag(tl, "#t1", 1.12, -3, 2.62); tl.to("#tr", { y: 700, duration: 0.5, ease: "power2.in" }, 2.55); tl.set("#tr", { opacity: 0 }, 2.86);
const ln = document.getElementById("ln"); K.draw(tl, ln, 2.95, 0.9, "power2.in"); K.tag(tl, "#t2", 3.9, 3, 9.3);
tl.fromTo("#t2", { y: 0 }, { y: 0, duration: 0.01 }, 0);
tl.set("#ps", { opacity: 0 }, 0); for (const t of [6.2, 6.7, 7.45, 7.95, 8.45]) tl.fromTo("#ps", { opacity: 1, scale: 0.4, transformOrigin: "50% 50%" }, { opacity: 0, scale: 2.8, duration: 0.5, ease: "power1.out", immediateRender: false }, t);
// night edge (sheet right edge ~ left + 2940): 0 = on the line at 5.5, on Bombay at 7.45
const at = function (x) { return x + 2700 - 2940; };
tl.fromTo("#ng", { x: -700 }, { x: at(2000), duration: 0.9, ease: "power2.inOut" }, 4.35); tl.to("#sun", { x: -90, duration: 0.6, ease: "power2.out" }, 4.9);
tl.to("#ng", { x: at(LX), duration: 0.55, ease: "none" }, 5.25); tl.to("#sun", { x: LX + 130 - 2300, duration: 0.55, ease: "none" }, 5.25);
tl.to("#ng", { x: at(BX - 24), duration: 1.65, ease: "none" }, 5.8); tl.to("#sun", { x: BX + 130 - 2300, duration: 1.65, ease: "none" }, 5.8); tl.to("#sun", { rotation: -160, duration: 4, ease: "none" }, 4.9);
K.tag(tl, "#t3", 6.05, -3); K.draw(tl, document.getElementById("ar"), 5.85, 1.55, "none"); K.tag(tl, "#t4", 6.45, -3); K.roll(tl, "#num", 0, 39, 6.5, 0.95);
tl.fromTo("#t3", { scale: 1 }, { scale: 1.18, duration: 0.14, yoyo: true, repeat: 1, immediateRender: false }, 7.45);
tl.to("#ng", { x: at(BX - 150), duration: 2.2, ease: "power1.out" }, 7.45); tl.to("#sun", { x: BX + 60 - 2300, duration: 2.2, ease: "power1.out" }, 7.45);
tl.to(cam, Object.assign(K.cam(820, 540, 1.14), { duration: 3.6, ease: "sine.inOut" }), 5.6);
tl.to(cam, Object.assign(K.cam(BX, BY, 6), { duration: 0.6, ease: "power3.in" }), 9.4); K.blurOut(tl, cam, 9.5, 0.5);
