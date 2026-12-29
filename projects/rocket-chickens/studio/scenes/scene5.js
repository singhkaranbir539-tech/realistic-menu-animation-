// "So he kept going. In the Himalayan kingdom of Sikkim, his rockets carried tea, sugar, and cigarettes across a river."
K.html("#cam", '<div id="A" style="position:absolute;left:0;top:0">' + K.back("bg_orange.jpg") + K.at("map", "map.png", 960, 540, 1200, 0, "shadow-lg") +
  '<svg class="ink" style="left:0;top:0" width="1920" height="1080"><path id="rt" stroke="#c3421a" stroke-width="13" d="M 1003 753 C 880 560 900 300 1033 123"/><circle cx="1003" cy="753" r="15" style="fill:#30241f"/><circle id="ps" cx="1033" cy="123" r="26" stroke="#c3421a" stroke-width="10"/></svg>' + K.text("ca", "ink", 1040, 720, 50, -2, "CALCUTTA") + K.text("sk", "", 1080, 74, 84, 3, "SIKKIM") + "</div>" +
  '<div id="B" style="position:absolute;left:0;top:0;opacity:0"><img class="pin" src="assets/bg_kraft.jpg" style="left:-340px;top:-310px;width:2600px"/>' + K.at("sun", "sun.png", 420, 260, 360, 0, "shadow-lg") + K.strip("m2", "mount_b.png", -300, 60, 900) + K.strip("m1", "mount.png", -900, 330, 800) + K.strip("fo", "land_b.png", -500, 700, 420) + K.strip("rv", "water_a.png", -400, 830, 420) +
  '<div id="stB"></div><div id="fly" class="pin" style="left:0;top:0;width:1920px;height:1080px">' + K.at("i1", "tea.png", 760, 330, 200, -8, "shadow") + K.at("i2", "sugar.png", 1040, 310, 300, 5, "shadow") + K.at("i3", "cigs.png", 1330, 320, 180, 9, "shadow") + K.rocket("rk", 940, 600, 1400, -3, "open.png", "shadow-lg") + "</div>" +
  K.text("t0", "ink", 105, 70, 56, -3, "APRIL 1935") + K.text("t1", "cream", 560, 130, 64, -5, "TEA") + K.text("t2", "", 920, 90, 64, 3, "SUGAR") + K.text("t3", "cream", 1270, 85, 64, -2, "CIGARETTES") + "</div>");
const cam = "#cam";
tl.set(cam, K.cam(965, 1500, 1.7), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(965, 700, 1.7), { duration: 0.8, ease: "power3.out" }), 0);
K.tag(tl, "#ca", 0.55, -2); K.draw(tl, document.getElementById("rt"), 1.0, 2.0, "power1.inOut"); tl.to(cam, Object.assign(K.cam(965, 260, 1.7), { duration: 2.2, ease: "power2.inOut" }), 1.0);
tl.set("#ps", { opacity: 0 }, 0); for (let t = 3.0; t < 4; t += 0.45) tl.fromTo("#ps", { opacity: 1, scale: 0.4, transformOrigin: "50% 50%" }, { opacity: 0, scale: 2.4, duration: 0.45, ease: "power1.out", immediateRender: false }, t);
K.tag(tl, "#sk", 3.4, 3);
tl.to(cam, Object.assign(K.cam(1033, 123, 7), { duration: 0.5, ease: "power3.in" }), 3.98); tl.to(cam, { filter: "blur(24px)", duration: 0.45, ease: "power2.in" }, 4.02);
tl.set("#A", { opacity: 0 }, 4.48); tl.set("#B", { opacity: 1 }, 4.48); tl.set(cam, K.cam(960, 480, 1.5), 4.48); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 0.7, ease: "power3.out" }), 4.49); tl.to(cam, { filter: "blur(0px)", duration: 0.35 }, 4.5);
[["#m2", -260], ["#m1", -700], ["#fo", -1200], ["#rv", -1900]].forEach(function (m) { tl.fromTo(m[0], { x: 0 }, { x: m[1], duration: 5.5, ease: "none" }, 4.48); });
K.burn(tl, "#rk", 4.48, 10, 12); K.streaks(tl, document.getElementById("stB"), { n: 22, y0: 80, y1: 800, t0: 4.6, t1: 10, dir: -1, seed: 16 });
tl.fromTo("#fly", { x: -1900 }, { x: 0, duration: 0.55, ease: "power3.out" }, 4.4);
for (let t = 5; t < 9.4; t += 1.1) tl.to("#fly", { y: (t * 10) % 22 < 11 ? 14 : -14, duration: 1.1, ease: "sine.inOut" }, t);
K.tag(tl, "#t0", 4.6, -3, 9.2);
[5.02, 5.52, 6.18].forEach(function (t, i) { const e = "#i" + (i + 1), R = [-8, 5, 9][i]; tl.fromTo(e, { y: 300, scale: 0.2, rotation: R - 60 }, { y: 0, scale: 1, rotation: R, duration: 0.42, ease: "back.out(2)" }, t); tl.set(e, { opacity: 0 }, 0); tl.set(e, { opacity: 1 }, t); K.tag(tl, "#t" + (i + 1), t + 0.12, [-5, 3, -2][i], 9.2); });
tl.to(cam, Object.assign(K.cam(985, 520, 1.07), { duration: 3.4, ease: "sine.inOut" }), 5.6);
tl.to("#fly", { x: 2300, duration: 0.6, ease: "power3.in" }, 9.15); tl.to(cam, { x: "-=1400", duration: 0.45, ease: "power3.in" }, 9.55); K.blurOut(tl, cam, 9.5, 0.5);
