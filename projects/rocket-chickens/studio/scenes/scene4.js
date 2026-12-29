// "His first attempt flew from a ship toward a lighthouse. It exploded in midair. Somehow, almost every letter survived."
K.html("#cam", K.back("bg_ink.jpg") + K.at("moon", "moon.png", 960, 250, 300, 0, "shadow-lg") + '<div id="stars"></div><svg class="ink" style="left:0;top:0" width="1920" height="1080"><defs><linearGradient id="bm" x1="1" x2="0"><stop offset="0" stop-color="#f8d58a" stop-opacity=".75"/><stop offset="1" stop-color="#f8d58a" stop-opacity="0"/></linearGradient></defs><polygon id="beam" points="1570,236 120,-20 120,430" fill="url(#bm)"/></svg>' +
  K.strip("w0", "water_b.png", -700, 700, 480) + K.at("light", "light.png", 1580, 510, 440, 0, "shadow-lg") + '<div id="shw" class="pin" style="left:0;top:0;width:760px;height:900px">' + K.at("ship", "ship.png", 380, 610, 740, 0, "shadow-lg") + '</div><div id="sink"></div>' + K.strip("w1", "water_a.png", -1100, 830, 480) + '<div id="trail"></div>' + K.rocket("rk", 470, 560, 520, -30, "rocket.png", "shadow-lg") + '<div id="boom"></div><div id="let"></div>' +
  K.text("y1", "", 540, 110, 88, -4, "FIRST TRY, 1934") + K.text("k1", "cream", 590, 85, 80, 3, "143 LETTERS") + '<div class="tag" id="k2" style="left:520px;top:205px;font-size:92px"><span id="num">0</span> RECOVERED</div>');
const cam = "#cam", r = K.rng(21);
for (let i = 0; i < 46; i++) K.html("#stars", '<div style="position:absolute;left:' + r() * 1920 + "px;top:" + r() * 620 + "px;width:" + (3 + r() * 6) + "px;height:" + (3 + r() * 6) + 'px;border-radius:50%;background:#f6e9cc;opacity:.7"></div>');
tl.set(cam, K.cam(380, 600, 1.7), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 1.7, ease: "power3.inOut" }), 0.5);
tl.fromTo("#beam", { rotation: -9, svgOrigin: "1570 236" }, { rotation: 9, duration: 2.5, ease: "sine.inOut", yoyo: true, repeat: 3 }, 0);
for (let t = 0; t < 10; t += 1) { const s = t % 2 ? 1 : -1; tl.to("#shw", { rotation: s * 1.3, y: s * 6, duration: 1, ease: "sine.inOut" }, t); }
tl.to("#w0", { x: -160, duration: 10, ease: "none" }, 0); tl.to("#w1", { x: 180, duration: 10, ease: "none" }, 0);
K.tag(tl, "#y1", 0.6, -4, 4.0);
tl.set("#rk", { opacity: 0 }, 0); tl.set("#rk", { opacity: 1 }, 1.22); K.burn(tl, "#rk", 1.22, 4.34, 9);
tl.to("#rk", { x: 560, duration: 3.1, ease: "power1.in" }, 1.24); tl.to("#rk", { y: -190, rotation: 0, duration: 3.1, ease: "sine.out" }, 1.24);
K.smoke(tl, "#trail", { n: 12, size: 120, t: 1.4, spread: 2.7, reach: 22, hold: 0.8, seed: 5, path: function (u) { return [330 + 500 * Math.pow(u, 1.5), 640 - 270 * Math.sin(u * 1.5)]; } });
K.shake(tl, "#rk > .boil", 3.3, 4.33, 10, 8);
tl.set("#rk", { opacity: 0 }, 4.4); K.burst(tl, "#boom", 1050, 380, 1050, 4.32, 1);
K.smoke(tl, "#boom", { x: 1050, y: 380, n: 16, size: 300, t: 4.5, reach: 360, hold: 0.6, seed: 13 });
tl.fromTo("#w1", { y: 0 }, { y: 14, duration: 0.08, yoyo: true, repeat: 3, immediateRender: false }, 4.34);
tl.to(cam, Object.assign(K.cam(1000, 500, 1.14), { duration: 0.1, ease: "power4.out" }), 4.32); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 0.9, ease: "power2.out" }), 4.46);
for (let i = 0; i < 30; i++) {
  const lost = i < 3, x = lost ? 860 + i * 230 : 140 + r() * 1640, y = lost ? 900 : 650 + r() * 260, w = 120 + r() * 70, id = "#l" + i, R = r() * 50 - 25;
  K.html(lost ? "#sink" : "#let", K.at("l" + i, "envelope_" + (i % 2) + ".png", 1050, 380, w, 0)); tl.set(id, { opacity: 0 }, 0); tl.set(id, { opacity: 1 }, 4.4);
  tl.fromTo(id, { x: 0, y: 0, scale: 0.4, rotation: 0 }, { x: (x - 1050) * 0.85, y: -260 + r() * 330, scale: 1, rotation: r() * 500 - 250, duration: 0.55, ease: "power3.out", immediateRender: false }, 4.4);
  tl.to(id, { x: x - 1050, duration: 2.1 + r() * 0.8, ease: "sine.inOut" }, 4.97); tl.to(id, { y: y - 380, rotation: R, duration: 2.1 + r() * 0.8, ease: "sine.in" }, 4.97);
  if (lost) tl.to(id, { y: 760, rotation: 70, duration: 0.9, ease: "power1.in" }, 7.9);
}
K.tag(tl, "#k1", 5.3, 3); K.tag(tl, "#k2", 6.95, -2); K.roll(tl, "#num", 0, 140, 6.95, 0.95);
tl.to(cam, Object.assign(K.cam(960, 560, 1.06), { duration: 3.8, ease: "sine.inOut" }), 5.6);
tl.to(cam, { y: "+=1300", duration: 0.5, ease: "power3.in" }, 9.5); K.blurOut(tl, cam, 9.5, 0.5);
