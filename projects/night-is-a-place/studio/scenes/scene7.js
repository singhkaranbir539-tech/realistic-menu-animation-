// "Now the best part. You can watch the shadow coming. Right after sunset, turn your back to the sun. See that dark blue band? That's Earth's shadow, climbing into the sky."
const cam = "#cam", X = 2600;
K.html(cam, '<div class="pin" style="left:-210px;top:-340px;width:1500px;height:2600px"><img src="assets/bg_day.jpg"/></div>' + '<div class="pin" style="left:1280px;top:-340px;width:1200px;height:2600px;background:linear-gradient(90deg,#f39a3a,#e8879a 55%,#b9a3cf)"></div>' + '<div class="pin" id="ds" style="left:' + (X - 210) + 'px;top:-340px;width:1500px;height:2600px"><img src="assets/bg_dusk.jpg"/></div>' +
  K.halo("gl", 540, 860, 1500, "rgba(255,90,70,.75)") + K.at("sun", "sun.png", 540, 800, 480, 0, "shadow-lg") + K.band("hm", "hill_dark.png", 1150, 1130, 2200) + K.band("hw", "hill_dark.png", -560, 1090, 2200) + K.bed("b1", 540, 1130, 380) +
  '<div id="nt" class="pin" style="left:' + (X - 210) + 'px;top:-340px;width:1500px;height:2600px;opacity:0"><img src="assets/bg_night.jpg"/></div><div id="st" style="position:absolute;left:' + X + 'px;top:0;opacity:0"></div>' + K.band("bp", "band_pink.png", X - 400, 820, 1900) + K.band("bb", "band_blue.png", X - 380, 985, 1900) + K.band("he", "hill_dark.png", X - 560, 1090, 2200) +
  '<div id="bf" class="pin" style="left:' + (X + 350) + 'px;top:980px;width:380px;height:294px">' + K.bed("b2", 190, 147, 380) + "</div>" +
  '<svg class="ink" style="left:' + X + 'px;top:0" width="1080" height="1920"><path id="ar" d="M 890 640 C 960 760 940 880 850 1010 M 850 1010 l 10 -76 M 850 1010 l 72 -34" stroke="#fff3d6" stroke-width="20"/></svg>');
K.stars("#st", 60, 0, 60, 1080, 900, 71);
K.html(".grade", K.text("t1", "", 262, 100, "THE BEST PART") + K.text("t2", "navy", 395, 74, "YOU CAN SEE IT") + K.text("tw", "navy", 280, 104, "SUNSET") + K.text("tt", "", 270, 104, "TURN AROUND") + K.text("t4", "navy", 300, 88, "THIS BLUE BAND") + K.text("t5", "", 230, 88, "EARTH'S SHADOW") + K.text("t6", "sun", 365, 66, "RISING IN THE EAST"));
tl.set(cam, K.cam(540, 960, 1.18), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(540, 960, 1), { duration: 3.4, ease: "sine.inOut" }), 0);
tl.fromTo("#sun", { rotation: 0 }, { rotation: 50, duration: 5, ease: "none" }, 0); tl.fromTo("#sun", { y: -60 }, { y: 40, duration: 3.4, ease: "none" }, 0); tl.to("#sun", { y: 700, duration: 1.15, ease: "power1.in" }, 3.45); tl.to("#gl", { opacity: 0.35, y: 160, duration: 1.2 }, 3.45);
K.hop(tl, "#b1", 0.1, 1.1, 16, 0.25); K.tag(tl, "#t1", 0.45, -3, 3.25); K.tag(tl, "#t2", 1.6, 2, 3.25); K.tag(tl, "#tw", 3.75, -3, 4.75); K.tag(tl, "#tt", 4.85, 3, 6.35);
tl.to("#b1", { scaleX: 0, duration: 0.18, ease: "power2.in" }, 4.8);
tl.to(cam, Object.assign(K.cam(X + 540, 960, 1), { duration: 0.75, ease: "power3.inOut" }), 4.95); tl.to(cam, { filter: "blur(9px)", duration: 0.3 }, 5.0); tl.to(cam, { filter: "blur(0px)", duration: 0.3 }, 5.4);
tl.fromTo("#bf", { scaleX: 0 }, { scaleX: -1, duration: 0.4, ease: "back.out(1.6)" }, 5.5); tl.fromTo("#bp", { y: 260 }, { y: 0, duration: 1.0, ease: "power2.out" }, 5.3); tl.fromTo("#bb", { y: 240 }, { y: 0, duration: 1.0, ease: "power2.out" }, 6.2);
K.tag(tl, "#t4", 6.85, -3, 8.35); K.draw(tl, document.getElementById("ar"), 7.0, 0.45); tl.to("#ar", { opacity: 0, duration: 0.2 }, 8.3);
tl.to(cam, Object.assign(K.cam(X + 540, 980, 1.14), { duration: 2.0, ease: "sine.inOut" }), 6.3);
K.tag(tl, "#t5", 8.5, -3); K.tag(tl, "#t6", 9.5, 2); tl.to(cam, Object.assign(K.cam(X + 540, 930, 1), { duration: 1.4, ease: "sine.inOut" }), 8.5);
tl.to("#bb", { y: -170, duration: 1.2, ease: "power1.in" }, 8.3); tl.to("#bp", { y: -190, duration: 1.2, ease: "power1.in" }, 8.3); tl.to("#bb", { y: -900, duration: 1.45, ease: "power2.in" }, 9.5); tl.to("#bp", { y: -1000, duration: 1.4, ease: "power2.in" }, 9.5);
tl.fromTo("#b2", { filter: "brightness(1)" }, { filter: "brightness(.62)", duration: 1.0 }, 9.6); K.blurOut(tl, cam, 10.75, 0.25);
