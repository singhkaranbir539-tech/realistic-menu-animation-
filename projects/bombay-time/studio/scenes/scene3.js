// "They had tried this before. In eighteen eighty-one, the governor put Bombay's offices on Madras time, half an hour ahead of its own sun."
const T = 570;
K.html("#cam", K.back("bg_orange.jpg") + K.at("sh", "sheet_cream.png", 500, 540, 1080, -4, "shadow-lg") + K.at("dk", "moon.png", 1370, 520, 880, 0, "shadow") +
  '<svg class="ink" style="left:0;top:0" width="1920" height="1080"><path id="arc" stroke="#30241f" stroke-width="15" d="M 1660 330 C 1740 460 1740 620 1650 740 M 1650 740 l 62 -22 M 1650 740 l 0 -64"/></svg>' + K.clock("wt", "watch", 1370, 510, 590, T) + '<div id="gv" class="pin" style="left:0;top:0;width:1200px;height:1080px">' + K.at("go", "gov.png", 510, 625, 520, 0, "shadow-lg") + "</div>" +
  '<div class="tag ink" id="yr" style="left:115px;top:360px;font-size:290px"><span id="num">1906</span></div>' + K.text("n1", "ink", 90, 48, 76, -3, "THE GOVERNOR") + K.text("n2", "", 1010, 34, 84, 3, "MADRAS TIME") + K.text("n3", "teal", 990, 790, 88, -3, "+30 MINUTES"));
const cam = "#cam"; tl.set(cam, K.cam(960, 540, 1.25), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 0.9, ease: "power3.out" }), 0);
tl.set(["#sh", "#gv"], { opacity: 0 }, 0); tl.fromTo("#wt", { x: 0, scale: 1.0 }, { x: 0, scale: 1, duration: 0.1 }, 0);
K.time(tl, "#wt", T + 60 * 9, T, 0.2, 2.55, "power2.inOut"); tl.fromTo("#wt", { rotation: 14 }, { rotation: -10, duration: 1.2, ease: "sine.inOut", immediateRender: true }, 0); tl.to("#wt", { rotation: 0, duration: 1.4, ease: "sine.inOut" }, 1.2); tl.to("#dk", { rotation: -260, duration: 2.6, ease: "power2.inOut" }, 0.1);
tl.fromTo("#yr", { scale: 0.7, rotation: 4, opacity: 1 }, { scale: 0.94, rotation: -2, duration: 2.6, ease: "power2.in" }, 0); const yrs = 25; for (let i = 0; i <= yrs; i++) tl.set("#num", { textContent: 1906 - i }, 0.35 + 2.35 * Math.pow(i / yrs, 0.8));
tl.to("#yr", { scale: 1.12, duration: 0.09, ease: "power4.out" }, 2.84); tl.to("#yr", { scale: 1, duration: 0.4, ease: "elastic.out(1,0.4)" }, 2.94);
tl.to("#yr", { scale: 0.32, x: -265, y: 330, rotation: -5, duration: 0.5, ease: "power3.inOut" }, 3.62); tl.set(["#sh", "#gv"], { opacity: 1 }, 3.6);
tl.fromTo("#sh", { x: -1300, rotation: -24 }, { x: 0, rotation: -4, duration: 0.5, ease: "power3.out" }, 3.62); tl.fromTo("#gv", { y: 1100 }, { y: 0, duration: 0.55, ease: "back.out(1.25)" }, 3.78); K.tag(tl, "#n1", 4.18, -3);
for (let t = 4.6; t < 9; t += 1) tl.to("#go", { rotation: (t * 10) % 20 < 10 ? 1.6 : -1.6, transformOrigin: "50% 100%", duration: 1, ease: "sine.inOut" }, t);
tl.to("#go", { x: 60, duration: 0.3, ease: "power2.in" }, 5.3); K.time(tl, "#wt", T, T + 30, 5.55, 0.95, "steps(15)"); K.shake(tl, "#wt > .boil", 5.55, 6.5, 5, 4); K.tag(tl, "#n2", 5.68, 3); K.draw(tl, document.getElementById("arc"), 6.05, 0.7); K.tag(tl, "#n3", 6.98, -3);
tl.fromTo("#wt", { scale: 1 }, { scale: 1.07, duration: 0.12, yoyo: true, repeat: 1, immediateRender: false }, 6.5);
tl.to(cam, Object.assign(K.cam(985, 520, 1.06), { duration: 5, ease: "sine.inOut" }), 4.3); tl.to(cam, { x: "-=1500", duration: 0.5, ease: "power3.in" }, 9.5); K.blurOut(tl, cam, 9.48, 0.52);
