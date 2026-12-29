// "Smith launched around 270 rockets. Rocket mail never caught on. But rockets do carry passengers now. The chickens just went first."
K.html("#cam", '<div id="A" style="position:absolute;left:0;top:0">' + K.back("bg_kraft.jpg") + '<div id="grid"></div>' + '<div class="tag" id="ct" style="left:650px;top:330px;font-size:230px"><span id="num">0</span></div>' + K.text("ro", "ink", 715, 635, 96, 3, "ROCKETS") + K.text("nv", "", 270, 400, 118, -5, "NEVER CAUGHT ON") + "</div>" +
  '<div id="B" style="position:absolute;left:0;top:0;opacity:0"><img class="pin" src="assets/bg_teal.jpg" style="left:-700px;top:-620px;width:3400px"/>' + K.at("sn", "sun.png", 1330, 420, 620, 0, "shadow-lg") + K.strip("hl", "land_b.png", -900, 690, 420) + '<div id="s0"></div><div id="mr" class="pin" style="left:0;top:0;width:10px;height:10px"><div class="flame pin" id="mf" style="left:1235px;top:905px;width:190px;height:340px;opacity:0;transform-origin:50% 0"><img src="assets/flame_0.png" style="position:absolute;width:340px;height:190px;left:-75px;top:75px;transform:rotate(-90deg)"/></div>' + K.at("mo", "modern.png", 1330, 480, 290, 0, "shadow-lg") + '</div><div id="s1"></div>' + K.strip("ln", "land_a.png", -900, 860, 420) +
  '<div id="ro2" class="pin" style="left:0;top:0;width:10px;height:10px">' + K.at("rr", "rooster.png", 420, 560, 700, 0, "shadow-lg", '<svg class="ink" style="left:0;top:0" width="700" height="610"><circle cx="592" cy="106" r="150" style="fill:rgba(214,240,236,.24)" stroke="#f6e9cc" stroke-width="13"/><path d="M 498 60 C 515 20 545 -8 585 -14" stroke="#fffaf0" stroke-width="13"/><path d="M 512 232 C 560 264 630 264 676 230" stroke="#de5c22" stroke-width="30"/></svg>') + "</div>" +
  '<div id="hn2" class="pin" style="left:0;top:0;width:10px;height:10px">' + K.at("hh", "hen.png", 940, 665, 500, 0, "shadow-lg", '<svg class="ink" style="left:0;top:0" width="500" height="430"><circle cx="396" cy="72" r="106" style="fill:rgba(214,240,236,.24)" stroke="#f6e9cc" stroke-width="11"/><path d="M 330 42 C 342 12 364 -6 392 -12" stroke="#fffaf0" stroke-width="10"/><path d="M 340 160 C 375 182 425 182 456 158" stroke="#de5c22" stroke-width="24"/></svg>') + "</div>" + K.text("fc", "", 770, 95, 90, 3, "FIRST CLASS") + "</div>");
const cam = "#cam", r = K.rng(61); let g = "";
for (let i = 0; i < 270; i++) { const c = i % 18, q = Math.floor(i / 18); g += '<img class="mini" src="assets/rocket_s.png" style="position:absolute;left:' + (2 + c * 107) + "px;top:" + (8 + q * 70) + 'px;width:128px;transform:rotate(-28deg)"/>'; }
K.html("#grid", g);
document.querySelectorAll(".mini").forEach(function (m, i) { const c = i % 18, q = Math.floor(i / 18), t = 0.35 + (i / 270) * 1.9; tl.fromTo(m, { scale: 0, rotation: -90 }, { scale: 1, rotation: -28, duration: 0.2, ease: "back.out(2)" }, t); tl.to(m, { y: 1300, x: r() * 160 - 80, rotation: 60 + r() * 220, duration: 0.8 + r() * 0.4, ease: "power2.in" }, 4.45 + r() * 0.5 + (14 - q) * 0.02); });
tl.set(cam, K.cam(960, 540, 1.35), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 2.2, ease: "power2.out" }), 0);
K.tag(tl, "#ct", 1.0, -3, 4.2); K.roll(tl, "#num", 1, 270, 0.4, 2.0); K.tag(tl, "#ro", 2.38, 3, 4.15); K.tag(tl, "#nv", 4.5, -5);
tl.to(cam, { y: "-=1250", duration: 0.4, ease: "power3.in" }, 5.72); tl.to(cam, { filter: "blur(22px)", duration: 0.36 }, 5.74);
tl.set("#A", { opacity: 0 }, 6.12); tl.set("#B", { opacity: 1 }, 6.12); tl.set("#ro2", { x: -1100 }, 0); tl.set("#hn2", { x: -1500 }, 0);
tl.set(cam, K.cam(1330, -400, 1.15), 6.12); tl.to(cam, Object.assign(K.cam(1330, 520, 1.15), { duration: 0.6, ease: "power3.out" }), 6.13); tl.to(cam, { filter: "blur(0px)", duration: 0.35 }, 6.15);
tl.set("#mf", { opacity: 1 }, 6.8); for (let t = 6.8; t < 14; t += 1 / 15) tl.set("#mf", { scaleY: 0.8 + r() * 0.45, scaleX: 0.85 + r() * 0.3 }, t);
K.shake(tl, "#mo > .boil", 6.7, 7.4, 5, 6);
K.smoke(tl, "#s1", { x: 1330, y: 930, n: 26, size: 330, t: 6.75, spread: 1.6, reach: 520, hold: 0.9, seed: 62 });
tl.to("#mr", { y: -420, duration: 2.6, ease: "power2.in" }, 7.05); tl.to("#mr", { y: -1700, duration: 2.0, ease: "power1.in" }, 9.65);
tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 1.5, ease: "power2.inOut" }), 7.7);
tl.to("#ro2", { x: 0, duration: 0.7, ease: "power2.out" }, 9.0); tl.to("#hn2", { x: 0, duration: 0.8, ease: "power2.out" }, 9.15);
[9.0, 9.24, 9.48].forEach(function (t) { ["#rr", "#hh"].forEach(function (e, i) { tl.to(e, { y: -34, duration: 0.12, ease: "sine.out" }, t + i * 0.08); tl.to(e, { y: 0, duration: 0.12, ease: "sine.in" }, t + 0.12 + i * 0.08); }); });
K.tag(tl, "#fc", 10.3, 3);
tl.to("#rr", { y: -50, duration: 0.15, ease: "power2.out" }, 10.35); tl.to("#rr", { y: 0, duration: 0.25, ease: "bounce.out" }, 10.5);
tl.to(cam, Object.assign(K.cam(760, 510, 1.16), { duration: 4, ease: "sine.inOut" }), 9.8);
tl.to(".grade", { opacity: 0, duration: 0.55, ease: "power1.in" }, 13.4);
