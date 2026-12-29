// "It stretches 1.4 million kilometers into space. More than three times farther than the Moon. And when the whole Moon flies into it, it turns red."
const cam = "#cam", E0 = 500, L = 5600, MY = E0 + L * 0.2746, mk = function (k) { return E0 + L * 0.2746 * k; };   // distances along the cone are to scale
K.under(K.sky("bg", "bg_night.jpg"));
K.html(cam, '<div id="st"></div><div id="cn" class="pin" style="left:370px;top:' + E0 + "px;width:340px;height:" + L + 'px"><img src="assets/cone.png"/></div>' + K.at("earth", "earth.png", 540, E0, 356, 0, "shadow-lg") + K.dark("dk", 540, E0, 340) +
  [1, 2, 3].map(function (k) { return '<svg class="ink" style="left:0;top:' + mk(k) + 'px" width="1080" height="10"><path id="m' + k + '" d="M 60 0 L 1020 0" stroke="#ffb62a" stroke-width="10" stroke-dasharray="30 24"/></svg>' + (k > 1 ? K.text("k" + k, "sun", mk(k) - 130, 84, k + "×", 250) : ""); }).join("") +
  K.at("mo", "moon.png", 230, MY, 97, 0, "") + '<div id="mh">' + K.halo("rh", 540, MY, 420, "rgba(255,60,40,.9)") + "</div>" + K.at("mr", "moon_red.png", 540, MY, 97, 0, ""));
K.stars("#st", 150, -100, 0, 1280, 6900, 15);
K.html(".grade", '<div id="ct" class="tag" data-c="1" style="left:540px;top:270px;font-size:96px;width:900px;text-align:center"><span id="nu">0</span> KM</div>' + K.text("ns", "cream", 425, 34, "DISTANCE TO SCALE, WIDTH ISN'T") + K.text("t3", "sun", 300, 100, "3× FARTHER") + K.text("t4", "cream", 440, 70, "THAN THE MOON") + K.text("t5", "", 300, 108, "BLOOD MOON"));
tl.set(cam, K.cam(540, 760, 1.25), 0); K.blurIn(tl, cam, 0); K.tag(tl, "#ct", 0.25, -2, 3.55); K.tag(tl, "#ns", 0.7, 1, 3.5); K.roll(tl, "#nu", 0, 1400000, 0.45, 2.1, 1.5);
tl.to(cam, Object.assign(K.cam(540, 5750, 1.0), { duration: 2.35, ease: "power2.inOut" }), 0.4); tl.to(cam, Object.assign(K.cam(540, 5830, 1.12), { duration: 0.85, ease: "sine.out" }), 2.75);
K.tag(tl, "#t3", 4.05, -3, 6.1); K.tag(tl, "#t4", 4.85, 2, 6.1); tl.set("#mo", { filter: "brightness(1.35)" }, 0);
tl.to(cam, Object.assign(K.cam(540, mk(3) - 40, 1), { duration: 0.42, ease: "power2.inOut" }), 3.6); tl.to(cam, Object.assign(K.cam(540, mk(2) - 40, 1), { duration: 0.42, ease: "power2.inOut" }), 4.2); tl.to(cam, Object.assign(K.cam(540, mk(1) - 40, 1.25), { duration: 0.5, ease: "power2.inOut" }), 4.85);
[[3, 3.95], [2, 4.55], [1, 5.25]].forEach(function (a) { tl.fromTo("#m" + a[0], { opacity: 0, strokeDashoffset: 200 }, { opacity: 1, strokeDashoffset: 0, duration: 0.3 }, a[1]); if (a[0] > 1) K.tag(tl, "#k" + a[0], a[1], -4); });
tl.fromTo("#mo", { scale: 1 }, { scale: 1.9, duration: 0.2, yoyo: true, repeat: 1, ease: "power2.out" }, 5.35);
tl.to(cam, Object.assign(K.cam(540, MY, 3.1), { duration: 0.8, ease: "power3.inOut" }), 6.05); tl.to("#m1", { opacity: 0, duration: 0.3 }, 6.1); tl.to("#mo", { x: 170, duration: 0.7, ease: "power2.inOut" }, 6.05);
tl.to("#mo", { x: 310, duration: 1.15, ease: "sine.inOut" }, 6.85); tl.to("#mo", { filter: "brightness(.38)", duration: 0.75, ease: "none" }, 7.05);
tl.set("#mr", { opacity: 0 }, 0); tl.set("#rh", { opacity: 0 }, 0); tl.to("#mr", { opacity: 1, duration: 0.2 }, 8.12); tl.fromTo("#mr", { scale: 1 }, { scale: 1.55, duration: 0.3, ease: "back.out(2.5)" }, 8.25); tl.fromTo("#rh", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.35, ease: "power2.out", immediateRender: false }, 8.22);
K.tag(tl, "#t5", 8.42, -3); tl.to(cam, Object.assign(K.cam(540, MY, 3.5), { duration: 1.2, ease: "none" }), 8.0); K.blurOut(tl, cam, 9.34, 0.16);
