// "In June 1935, a rocket lifted off from a riverbank in India. Its passengers were a rooster, and a hen."
K.html("#cam", '<div id="A" style="position:absolute;left:0;top:0">' + K.back("bg_kraft.jpg") + K.at("sun", "sun.png", 1370, 400, 560, 0, "shadow-lg") + K.at("c1", "puff_0.png", 780, 170, 300, 20) + K.at("c2", "puff_1.png", 1730, 200, 260, -30) +
  K.strip("hill", "land_b.png", -500, 560, 420) + K.strip("riv", "water_a.png", -900, 730, 470) + K.bank("bank", 1330, 800) +
  '<div id="far"></div>' + K.at("ramp", "ramp.png", 470, 700, 700, 0, "shadow-lg") + K.rocket("rk", 505, 520, 820, -37, "rocket.png", "shadow-lg") + '<div id="smA"></div>' + K.text("d1", "ink", 960, 190, 118, -4, "JUNE 1935") + K.text("d2", "type", 1120, 350, 62, 2, "a riverbank in India") + "</div>" +
  '<div id="B" style="position:absolute;left:0;top:0;opacity:0"><img class="pin" src="assets/bg_teal.jpg" style="left:-340px;top:-310px;width:2600px"/>' + K.at("moonb", "sun.png", 960, 470, 860, 0, "shadow-lg") + '<div id="clB"></div><div id="ride" class="pin" style="left:0;top:0;width:1920px;height:1080px">' +
  K.at("roo", "rooster.png", 960, 425, 520, -4, "shadow") + K.at("hen", "hen.png", 1330, 445, 420, 5, "shadow") + K.rocket("rb", 960, 660, 1560, 0, "open.png", "shadow-lg") + '</div><div id="stB"></div>' + K.text("t1", "", 300, 190, 92, -5, "A ROOSTER") + K.text("t2", "cream", 1395, 175, 92, 4, "A HEN") + "</div>");
const cam = "#cam";
tl.set(cam, K.cam(260, 700, 2.1), 0); K.blurIn(tl, cam, 0);
tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 1.9, ease: "power3.inOut" }), 0.1);
K.tag(tl, "#d1", 0.86, -4); K.tag(tl, "#d2", 3.1, 2);
tl.to("#c1", { x: 120, duration: 4, ease: "none" }, 0); tl.to("#c2", { x: -90, duration: 4, ease: "none" }, 0); tl.to("#riv", { x: -140, duration: 4.4, ease: "none" }, 0);
K.shake(tl, "#rk > .boil", 1.7, 2.6, 7, 4);
K.burn(tl, "#rk", 2.0, 4.4, 5);
K.smoke(tl, "#smA", { x: 235, y: 800, n: 16, size: 300, t: 2.1, spread: 1.0, reach: 260, hold: 0.9, seed: 2, dy: -30 });
tl.to("#rk", { x: 1640, y: -1236, duration: 1.35, ease: "power2.in" }, 2.6);
K.smoke(tl, "#far", { n: 12, size: 170, t: 2.95, spread: 0.75, reach: 40, hold: 0.6, seed: 8, path: function (u) { return [420 + 1500 * u, 600 - 1130 * u]; } });
tl.to(cam, Object.assign(K.cam(1040, 470, 1.12), { duration: 1.1, ease: "power2.in" }), 2.7);
// whip up into the sky
tl.to(cam, { y: "+=1300", duration: 0.4, ease: "power3.in" }, 3.95); K.blurOut(tl, cam, 3.95, 0.38);
tl.set("#A", { opacity: 0 }, 4.36); tl.set("#B", { opacity: 1 }, 4.36); tl.set(cam, K.cam(960, 1300, 1), 4.36); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 0.6, ease: "power3.out" }), 4.37); tl.to(cam, { filter: "blur(0px)", duration: 0.4 }, 4.38);
K.burn(tl, "#rb", 4.36, 10, 7);
const r = K.rng(4);
for (let i = 0; i < 9; i++) { K.html("#clB", K.at("cb" + i, "puff_" + (i % 3) + ".png", 2300, 90 + r() * 900, 240 + r() * 260, r() * 360, "smk")); tl.fromTo("#cb" + i, { x: 0 }, { x: -2900, duration: 1.5 + r() * 0.9, ease: "none" }, 4.0 + i * 0.62); }
K.streaks(tl, document.getElementById("stB"), { n: 34, y0: 60, y1: 1020, t0: 4.4, t1: 10, dir: -1, seed: 6 });
for (let t = 4.4; t < 10; t += 1.4) tl.to("#ride", { y: (t * 10) % 28 < 14 ? 16 : -14, rotation: (t * 10) % 28 < 14 ? 0.8 : -1.1, duration: 1.4, ease: "sine.inOut" }, t);
tl.fromTo("#roo", { y: 480 }, { y: 0, duration: 0.42, ease: "back.out(1.9)" }, 6.3); tl.fromTo("#hen", { y: 420 }, { y: 0, duration: 0.42, ease: "back.out(1.9)" }, 7.08);
tl.set("#roo", { opacity: 0 }, 0); tl.set("#roo", { opacity: 1 }, 6.28); tl.set("#hen", { opacity: 0 }, 0); tl.set("#hen", { opacity: 1 }, 7.06);
K.tag(tl, "#t1", 6.45, -5); K.tag(tl, "#t2", 7.2, 4);
tl.to(cam, Object.assign(K.cam(1010, 500, 1.1), { duration: 2.3, ease: "sine.inOut" }), 7.1);
tl.to(cam, { x: "-=2100", duration: 0.55, ease: "power3.in" }, 9.45); K.blurOut(tl, cam, 9.5, 0.5);
