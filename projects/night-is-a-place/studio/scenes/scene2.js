// "Because night is just a shadow. Earth's shadow. And it's way bigger than you think."
const cam = "#cam";
K.under(K.sky("bg", "bg_night.jpg") + '<div id="st"></div>'); K.stars("#st", 60, -60, -60, 1200, 2000, 8);
K.html(cam, K.halo("gl", 540, -160, 1900, "rgba(255,190,70,.85)") + K.at("sun", "sun.png", 540, -190, 900, 0, "shadow-lg") +
  '<svg class="ink" style="left:0;top:0" width="1080" height="1920">' + [140, 240, 340, 440, 540, 640, 740, 840, 940].map(function (x, i) { const e = x < 280 || x > 800 ? 3200 : 830 - Math.sqrt(Math.max(0, 265 * 265 - (x - 540) * (x - 540))) - 20; return '<path class="ray" d="M ' + x + " 250 L " + x + " " + e + '" stroke="#ffb62a" stroke-width="13" stroke-dasharray="46 34"/>'; }).join("") + "</svg>" +
  '<div id="cn" class="pin" style="left:270px;top:830px;width:540px;height:5200px;transform-origin:50% 0"><img src="assets/cone.png"/></div>' + K.at("earth", "earth.png", 540, 830, 560, 0, "shadow-lg") + K.dark("dk", 540, 830, 536) + K.bed("bed", 540, 1140, 190, 180));
K.html(".grade", K.text("t1", "", 300, 90, "JUST A SHADOW") + K.text("t2", "sun", 1290, 80, "EARTH'S SHADOW") + K.text("t3", "", 1230, 112, "WAY BIGGER"));
tl.set(cam, K.cam(540, 1130, 3.4), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(540, 1060, 2.5), { duration: 1.7, ease: "power1.out" }), 0);
tl.fromTo("#sun", { rotation: 0 }, { rotation: 50, duration: 5.5, ease: "none" }, 0); tl.fromTo("#gl", { scale: 0.9 }, { scale: 1.1, duration: 1.3, yoyo: true, repeat: 3, ease: "sine.inOut" }, 0);
tl.fromTo(".ray", { strokeDashoffset: 0 }, { strokeDashoffset: -640, duration: 5.5, ease: "none" }, 0);
K.tag(tl, "#t1", 1.12, -3, 2.05); tl.to(cam, Object.assign(K.cam(540, 890, 1), { duration: 0.75, ease: "power3.inOut" }), 1.65);
tl.fromTo("#cn", { scaleY: 0 }, { scaleY: 1, duration: 0.75, ease: "power3.in" }, 1.85); K.shake(tl, "#earth", 2.5, 2.8, 8, 3); K.tag(tl, "#t2", 2.5, 3, 3.65);
tl.to(cam, Object.assign(K.cam(540, 2050, 0.42), { duration: 1.1, ease: "power3.inOut" }), 3.45); K.tag(tl, "#t3", 4.02, -4);
tl.to(cam, Object.assign(K.cam(540, 2600, 0.40), { duration: 0.95, ease: "sine.in" }), 4.55); K.blurOut(tl, cam, 5.2, 0.3);
