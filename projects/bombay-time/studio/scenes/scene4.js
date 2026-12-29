// "Then came the fight over the university clock tower. The government would pay for its lights, but only if it showed Madras time."
const T = 570, f = K.tower("#cam", T), cam = "#cam";
K.html("#cam", K.text("n1", "cream", 600, 760, 72, -2, "UNIVERSITY TOWER") + '<div id="gv" class="pin" style="left:0;top:0;width:900px;height:1080px">' + K.at("go", "gov.png", 250, 590, 470, 0, "shadow-lg") + "</div>" + K.at("co", "coins.png", 620, 800, 270, 0, "shadow-lg") + K.text("n2", "", 1040, 110, 96, 4, "ONLY IF...") + K.text("n3", "cream", 1000, 250, 84, -3, "MADRAS TIME"));
tl.set(cam, K.cam(f[0], f[1], 3.4), 0); K.blurIn(tl, cam, 0); K.tick(tl, "#tw", T - 2, 0.2, 2, 0.6); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 1.7, ease: "power3.inOut" }), 0.5);
K.tag(tl, "#n1", 1.56, -2, 3.7); tl.to(cam, Object.assign(K.cam(960, 530, 1.04), { duration: 1.5, ease: "sine.inOut" }), 2.3);
tl.fromTo("#gv", { x: -800 }, { x: 0, duration: 0.5, ease: "back.out(1.2)" }, 3.72); tl.fromTo("#co", { y: 500, scale: 0.6, rotation: -20 }, { y: 0, scale: 1, rotation: 0, duration: 0.4, ease: "back.out(1.8)" }, 4.45);
K.lamps(tl, [5.08, 5.26, 5.44], true);
K.tag(tl, "#n2", 5.72, 4); K.tag(tl, "#n3", 6.55, -3); K.time(tl, "#tw", T, T + 30, 6.55, 0.6, "steps(12)"); K.shake(tl, "#tw > .boil", 6.55, 7.15, 3, 3);
tl.to(cam, Object.assign(K.cam(1010, 500, 1.12), { duration: 2.6, ease: "sine.inOut" }), 4.6);
tl.to(cam, { y: "-=1400", duration: 0.46, ease: "power3.in" }, 7.52); K.blurOut(tl, cam, 7.48, 0.5);
