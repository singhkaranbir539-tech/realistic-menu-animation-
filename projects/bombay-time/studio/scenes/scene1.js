// "For half a century, two clocks stared at each other across one Bombay square. And they never agreed. They were thirty-nine minutes apart."
const ST = [470, 560, 900], HA = [1450, 548, 860], fa = K.face("station", ...ST), fb = K.face("hall", ...HA), DW = 820, SA = fa[2] / (0.3568 * DW), SB = fb[2] / (0.3568 * DW), T0 = 594;      // 9:54 and 9:15, always 39 apart
K.html("#cam", K.back("bg_kraft.jpg") + K.at("sun", "sun.png", 960, 400, 560, 0, "shadow-lg") + K.strip("hl", "land_b.png", -900, 640, 400) + K.at("st", "station.png", ...ST, 0, "shadow-lg") + K.at("ha", "hall.png", ...HA, 0, "shadow-lg") + K.strip("gd", "land_a.png", -500, 820, 480) + K.at("p1", "palm.png", 962, 600, 330, 0, "shadow") + '<div id="tb" class="pin" style="left:0;top:0;width:1920px;height:1080px"><div>' + K.back("bg_teal.jpg") + "</div></div>" +
  '<svg class="ink" style="left:0;top:0" width="1920" height="1080"><path id="gap" stroke="#de5c22" stroke-width="16" d="M 790 250 C 880 150 1040 150 1130 250 M 1130 250 l -14 -58 M 1130 250 l -60 -12"/></svg>' +
  '<div id="wa" class="pin" style="left:' + fa[0] + "px;top:" + fa[1] + 'px;width:0;height:0">' + K.clock("ca", "dial_a", 0, 0, DW, T0) + '</div><div id="wb" class="pin" style="left:' + fb[0] + "px;top:" + fb[1] + 'px;width:0;height:0">' + K.clock("cb", "dial_b", 0, 0, DW, T0 - 39) + "</div>" +
  K.text("t0", "ink", 560, 70, 76, -2, "ONE BOMBAY SQUARE") + K.text("t1", "", 170, 90, 66, -4, "STANDARD TIME") + K.text("t2", "teal", 1230, 90, 66, 3, "BOMBAY TIME") + K.text("t3", "ink", 600, 770, 104, -3, "39 MINUTES"));
const cam = "#cam"; tl.set(cam, K.cam(960, 540, 1.12), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 2.6, ease: "power2.out" }), 0);
const L = { x: 500 - fa[0], y: 500 - fa[1] }, R = { x: 1420 - fb[0], y: 500 - fb[1] };
tl.fromTo("#wa", { x: L.x - 1100, y: L.y, rotation: -200, scale: 1 }, { x: L.x, rotation: 0, duration: 0.62, ease: "back.out(1.2)" }, 0.02); tl.fromTo("#wb", { x: R.x + 1100, y: R.y, rotation: 200, scale: 1 }, { x: R.x, rotation: 0, duration: 0.55, ease: "back.out(1.2)" }, 1.3);
tl.to("#wa", { x: L.x + 38, rotation: 7, duration: 0.3, ease: "power2.inOut" }, 2.15); tl.to("#wb", { x: R.x - 38, rotation: -7, duration: 0.3, ease: "power2.inOut" }, 2.3);
K.tick(tl, "#ca", T0, 0.5, 18); K.tick(tl, "#cb", T0 - 39, 0.5, 18);
tl.to("#tb", { y: -1750, rotation: -5, duration: 0.6, ease: "power3.in" }, 2.75);
tl.to("#wa", { x: 0, y: 0, rotation: 0, scale: SA, duration: 0.62, ease: "power3.inOut" }, 2.85); tl.to("#wb", { x: 0, y: 0, rotation: 0, scale: SB, duration: 0.62, ease: "power3.inOut" }, 2.92);
[["#st", 3.46], ["#ha", 3.53]].forEach(function (b) { tl.fromTo(b[0], { scaleY: 1 }, { scaleY: 0.985, transformOrigin: "50% 100%", duration: 0.07, immediateRender: false }, b[1]); tl.to(b[0], { scaleY: 1, duration: 0.3, ease: "elastic.out(1,0.4)" }, b[1] + 0.08); });
tl.to("#sun", { rotation: 40, duration: 8, ease: "none" }, 2);
K.tag(tl, "#t0", 3.68, -2, 5.3); tl.to(cam, Object.assign(K.cam(960, 520, 1.06), { duration: 3.4, ease: "sine.inOut" }), 3.6);
K.tag(tl, "#t1", 5.5, -4, 7.1); K.tag(tl, "#t2", 6.05, 3, 7.1);
tl.to("#wa", { x: L.x, y: L.y, scale: 0.98, duration: 0.6, ease: "back.inOut(1.2)" }, 7.1); tl.to("#wb", { x: R.x, y: R.y, scale: 0.98, duration: 0.6, ease: "back.inOut(1.2)" }, 7.16); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 0.6, ease: "power2.inOut" }), 7.05);
K.tag(tl, "#t3", 7.72, -3); K.draw(tl, document.getElementById("gap"), 8.35, 0.6);
tl.to(cam, Object.assign(K.cam(1420, 500, 4), { duration: 0.6, ease: "power3.in" }), 9.4); K.blurOut(tl, cam, 9.5, 0.5);
