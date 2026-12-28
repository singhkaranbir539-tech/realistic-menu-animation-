// "Meanwhile, Earth races around the Sun at 107,000 km/h. That's New York to London in three minutes."
K.html("#cam", K.wide("bg", "bg_navy.jpg", 3, 2200, 3813, -900) +
  K.piece("st1", "starfield.png", 30, 1180, 330, 420, -8) + K.piece("st2", "starfield.png", 760, 470, 300, 380, 9) + K.piece("co", "sheet_coral.png", 740, 1260, 330, 280, 7) +
  '<svg class="ink" style="left:0;top:0" width="1080" height="1920"><circle id="orb" cx="540" cy="1075" r="350" stroke="#ffc62e" stroke-width="9" stroke-dasharray="26 24"/></svg>' +
  '<div class="pin" id="glow" style="left:90px;top:625px;width:900px;height:900px;border-radius:50%;background:radial-gradient(circle,rgba(255,190,60,.75),rgba(255,120,30,0) 66%)"></div>' +
  K.piece("sun", "sun.png", 320, 855, 440, 440, 0, "shadow-lg") +
  '<div id="arm" style="position:absolute;left:540px;top:1075px;width:0;height:0"><svg class="ink" style="left:-500px;top:-500px" width="1000" height="1000"><path id="trail" stroke="#fff6e0" stroke-width="16" opacity=".85" d="M 850 500 A 350 350 0 0 1 500 850"/></svg><div id="up" style="position:absolute;left:350px;top:0;width:0;height:0">' +
  K.piece("chair", "chair.png", -68, -194, 136, 139, 0) + K.piece("earth", "earth.png", -84, -84, 168, 168, 0) + '</div></div>');
K.html(".grade", '<div id="mapw" class="pin shadow-lg" style="left:-15px;top:585px;width:1110px;height:962px"><img src="assets/map_atlantic.png"/><svg class="ink" style="left:0;top:0" viewBox="0 0 1500 1300" width="1110" height="962"><path id="rt" stroke="#f4513d" stroke-width="15" d="M143 647 L229 626 L317 605 L408 584 L501 564 L595 544 L689 524 L784 505 L879 487 L973 470 L1066 454 L1158 439 L1247 425"/><circle id="p1" cx="143" cy="647" r="25" style="fill:#ffc62e" stroke="#141d57" stroke-width="10"/><circle id="p2" cx="1247" cy="425" r="25" style="fill:#ffc62e" stroke="#141d57" stroke-width="10"/></svg>' +
  '<div id="jet" class="pin shadow" style="left:150px;top:585px;width:210px;height:164px"><img src="assets/jet.png"/></div>' +
  '<div class="tag cream sm" id="c1" style="left:32px;top:512px">NEW YORK</div><div class="tag cream sm" id="c2" style="left:810px;top:350px">LONDON</div>' +
  '<div class="tag navy sm" id="tj" style="left:120px;top:755px">jet: 7 hours</div><div class="tag" id="t3" style="left:425px;top:592px;font-size:92px">3 MINUTES</div>' +
  '<div id="ch2" class="pin shadow" style="left:0;top:0;width:210px;height:214px"><img src="assets/chair.png"/></div></div>');
K.hud("km/h");
const cam = "#cam";
tl.set(cam, K.cam(890, 1010, 2.6), 0); K.blurIn(tl, cam, 0);
tl.to(cam, Object.assign(K.cam(540, 960, 1), { duration: 2.0, ease: "power3.inOut" }), 0.2);
tl.fromTo("#arm", { rotation: 0 }, { rotation: -560, duration: 6.3, ease: "power1.in" }, 0);
tl.fromTo("#up", { rotation: 0 }, { rotation: 560, duration: 6.3, ease: "power1.in" }, 0);
tl.fromTo("#sun", { rotation: 0 }, { rotation: -22, duration: 6.3, ease: "none" }, 0);
tl.fromTo("#glow", { scale: 0.85 }, { scale: 1.12, duration: 1.5, ease: "sine.inOut", yoyo: true, repeat: 3 }, 0);
tl.fromTo("#orb", { opacity: 0 }, { opacity: 1, duration: 0.5 }, 1.2); tl.fromTo("#trail", { opacity: 0 }, { opacity: 0.85, duration: 0.8 }, 1.4);
tl.set("#hud .num", { textContent: "1,670" }, 0); tl.set("#hud .needle", { rotation: -62 }, 0);
K.pop(tl, "#hud", 2.2); K.count(tl, 1670, 107000, 2.8, 1.6); K.needle(tl, 12, 2.8, 1.5); K.quiver(tl, 12, 4.35, 9.4, 3); K.sub(tl, "67,000 mph", 4.8);
// Atlantic chart slams down
tl.fromTo("#mapw", { y: 2000, rotation: 14, scale: 1.15 }, { y: 0, rotation: -2, scale: 1, duration: 0.5, ease: "back.out(1.2)" }, 5.75);
["#p1", "#p2"].forEach(function (p, i) { tl.fromTo(p, { attr: { r: 0 }, opacity: 0 }, { attr: { r: 25 }, opacity: 1, duration: 0.3, ease: "back.out(3)" }, i ? 7.05 : 6.42); });
K.tag(tl, "#c1", 6.45, -3); K.tag(tl, "#c2", 7.06, 3);
tl.fromTo("#jet", { opacity: 0, scale: 0 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)" }, 6.7);
tl.fromTo("#jet", { x: 0, y: 0 }, { x: 34, y: -7, duration: 3, ease: "none" }, 6.95);
// the chair crosses the whole ocean while the jet barely leaves the coast
const pts = [[143, 647], [317, 605], [501, 564], [689, 524], [879, 487], [1066, 454], [1247, 425]].map(function (p) { return { x: p[0] * 0.74 - 105, y: p[1] * 0.74 - 205 }; });
tl.set("#ch2", Object.assign({ scale: 0, opacity: 0 }, pts[0]), 0);
tl.to("#ch2", { scale: 1, opacity: 1, duration: 0.25, ease: "back.out(2)" }, 7.0);
tl.to("#ch2", { keyframes: { x: pts.map(function (p) { return p.x; }), y: pts.map(function (p) { return p.y; }) }, duration: 0.95, ease: "power2.inOut" }, 7.3);
K.draw(tl, document.getElementById("rt"), 7.3, 0.95);
K.tag(tl, "#t3", 7.7, -4); K.tag(tl, "#tj", 8.35, 2);
tl.to("#mapw", { scale: 1.05, duration: 1.4, ease: "sine.inOut" }, 8.1);
tl.to("#mapw", { x: -1500, duration: 0.5, ease: "power3.in" }, 9.5); tl.to(cam, { x: "-=1400", duration: 0.5, ease: "power3.in" }, 9.5);
K.blurOut(tl, cam, 9.5, 0.5); K.blurOut(tl, "#mapw", 9.5, 0.5);
