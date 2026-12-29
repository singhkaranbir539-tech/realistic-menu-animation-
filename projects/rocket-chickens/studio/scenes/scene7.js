// "And both of them survived. The birds reportedly lived out their days in a private zoo in Calcutta, safely on the ground."
K.html("#cam", K.back("bg_orange.jpg", -340, -310, 2600) + '<img class="pin" src="assets/bg_orange.jpg" style="left:2258px;top:-310px;width:2600px;transform:scaleX(-1)"/>' + K.at("sn", "moon.png", 960, 430, 780, 0, "shadow-lg") + K.at("s2", "moon.png", 2920, 470, 820, 0, "shadow-lg") + K.strip("hl", "land_b.png", -500, 600, 470) + '<img class="pin" src="assets/land_b.png" style="left:2000px;top:600px;width:3525px;height:470px;transform:scaleX(-1)"/>' +
  K.at("p1", "palm.png", 2330, 470, 520, 0, "shadow") + K.at("p2", "palm.png", 3560, 440, 560, 0, "shadow") + K.at("co", "coop.png", 2920, 540, 600, 0, "shadow-lg") + '<div class="pin strip" style="left:-600px;top:800px;width:5200px;height:480px"><img src="assets/land_a.png"/></div>' +
  K.rocket("wr", 1010, 770, 1000, 14, "open.png", "shadow-lg") + K.at("ro", "rooster.png", 690, 560, 560, 0, "shadow-lg") + K.at("he", "hen.png", 1260, 620, 440, 0, "shadow-lg") + '<div id="sm"></div>' + K.text("b1", "", 400, 100, 120, -4, "BOTH SURVIVED") +
  '<div id="wk" class="pin" style="left:0;top:0;width:10px;height:10px">' + K.at("r2", "rooster.png", 2380, 720, 400, 0, "shadow-lg") + '</div><div id="wh" class="pin" style="left:0;top:0;width:10px;height:10px">' + K.at("h2", "hen.png", 3420, 760, 330, 0, "shadow-lg") + "</div>" + K.text("z1", "ink", 2560, 36, 84, -2, "PRIVATE ZOO") + K.text("z2", "type", 3200, 122, 54, 3, "Calcutta"));
gsap.set("#h2", { scaleX: -1 });
const cam = "#cam";
tl.set(cam, K.cam(960, 600, 1.5), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 1.1, ease: "power3.out" }), 0);
K.smoke(tl, "#sm", { x: 960, y: 620, n: 30, size: 520, t: 0, full: 1, reach: 620, hold: 0.5, fade: 0.5, seed: 51 });
[["#ro", 0.95], ["#he", 1.1], ["#ro", 1.55], ["#he", 1.7]].forEach(function (h) { tl.to(h[0], { y: -60, rotation: -4, duration: 0.16, ease: "power2.out" }, h[1]); tl.to(h[0], { y: 0, rotation: 0, duration: 0.26, ease: "bounce.out" }, h[1] + 0.16); });
K.tag(tl, "#b1", 1.05, -4, 2.75);
tl.to(cam, Object.assign(K.cam(2930, 540, 1), { duration: 1.25, ease: "power3.inOut" }), 2.75); tl.to(cam, { filter: "blur(9px)", duration: 0.5, ease: "power2.in" }, 2.85); tl.to(cam, { filter: "blur(0px)", duration: 0.45, ease: "power2.out" }, 3.4);
tl.fromTo("#wk", { x: -330 }, { x: 60, duration: 4.6, ease: "none" }, 3.0); tl.fromTo("#wh", { x: 330 }, { x: -20, duration: 4.6, ease: "none" }, 3.0);
for (let i = 0; i < 12; i++) { const t = 3.0 + i * 0.38; tl.to("#r2", { y: -12, rotation: 3, duration: 0.19, ease: "sine.out" }, t); tl.to("#r2", { y: 0, rotation: -2, duration: 0.19, ease: "sine.in" }, t + 0.19); tl.to("#h2", { y: -10, rotation: -3, duration: 0.19, ease: "sine.out" }, t + 0.1); tl.to("#h2", { y: 0, rotation: 2, duration: 0.19, ease: "sine.in" }, t + 0.29); }
tl.set(["#wk", "#wh"], { opacity: 0 }, 0); tl.set(["#wk", "#wh"], { opacity: 1 }, 2.7);
K.tag(tl, "#z1", 4.82, -2); K.tag(tl, "#z2", 5.72, 3);
tl.to(cam, Object.assign(K.cam(2930, 525, 1.07), { duration: 3.2, ease: "sine.inOut" }), 4.2);
tl.to(cam, { y: "-=1300", duration: 0.45, ease: "power3.in" }, 7.55); K.blurOut(tl, cam, 7.52, 0.48);
