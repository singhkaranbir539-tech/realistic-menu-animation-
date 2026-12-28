// "Start small. At the equator, Earth's spin carries you at 1,670 km/h. Faster than sound."
K.html("#cam", '<div style="position:absolute;left:-1000px;top:0">' + K.wide("bg", "bg_teal.jpg", 3, 3000, 5200, -700) + "</div>" +
  '<div id="sky" style="position:absolute;left:540px;top:1900px;width:0;height:0"></div>' +
  '<svg class="ink" id="snd" style="left:0;top:0" width="1080" height="1920"></svg>' +
  '<div id="rig" style="position:absolute;left:540px;top:1900px;width:0;height:0">' + K.piece("chair", "chair.png", -205, -1240, 410, 418, 0) + K.piece("earth", "earth_pole.png", -860, -860, 1720, 1720, 0, "shadow-lg") +
  '<svg class="ink" style="left:-900px;top:-900px" width="1800" height="1800"><path id="eq" stroke="#ffc62e" stroke-width="20" stroke-dasharray="none" d="M 900 62 A 838 838 0 1 0 901 62"/><path id="ar" stroke="#fff6e0" stroke-width="20" d="M 1250 330 C 1120 215 900 180 690 250"/><path id="ah" stroke="#fff6e0" stroke-width="20" d="M 765 165 L 680 252 L 792 300"/></svg></div>');
K.html(".grade", '<div class="tag sun" id="t1" style="left:335px;top:1330px;font-size:66px">EQUATOR</div><div class="tag" id="t2" style="left:120px;top:1335px;font-size:72px">FASTER THAN SOUND</div><div class="tag navy sm" id="t3" style="left:640px;top:1225px">sound: 1,235 km/h</div>');
K.hud("km/h");
(function () {
  const r = K.rng(77), src = ["cloud_0.png", "cloud_1.png", "sheet_navy.png", "cloud_2.png", "cloud_0.png", "sheet_coral.png", "cloud_1.png"], S = document.getElementById("sky");
  for (let i = 0; i < 26; i++) {
    const a = i / 26 * 360 + r() * 6, R = 1130 + r() * 520, w = 150 + r() * 190;
    K.html(S, '<div style="position:absolute;transform:rotate(' + a + "deg) translateY(" + -R + 'px)">' + K.piece("s" + i, src[i % 7], -w / 2, -w / 2, i % 7 === 2 || i % 7 === 5 ? w * 0.7 : w * 1.35, w * 0.72, (r() - 0.5) * 16) + "</div>");
  }
})();
const cam = "#cam";
tl.set(cam, K.cam(540, 1900, 0.46), 0); K.blurIn(tl, cam, 0);
tl.fromTo("#rig", { rotation: 118 }, { rotation: 0, duration: 3.0, ease: "power2.out" }, 0);
K.pop(tl, "#chair", 0.3, { d: 0.4 });
tl.to(cam, Object.assign(K.cam(540, 990, 1), { duration: 1.8, ease: "power3.inOut" }), 1.55);
K.draw(tl, document.getElementById("eq"), 2.1, 1.1); K.tag(tl, "#t1", 2.55, -3, 4.1);
// camera now rides with the chair: the sky wheels past instead
tl.fromTo("#sky", { rotation: 0 }, { rotation: 215, duration: 7.4, ease: "power1.in" }, 2.6);
tl.fromTo("#bg", { x: 0 }, { x: -1500, duration: 7.4, ease: "power1.in" }, 2.6);
K.draw(tl, document.getElementById("ar"), 3.4, 0.6); K.draw(tl, document.getElementById("ah"), 3.95, 0.2);
K.pop(tl, "#hud", 4.1); K.count(tl, 0, 1670, 4.4, 1.7); K.needle(tl, -62, 4.4, 1.5); K.quiver(tl, -62, 6.0, 9.4, 2);
K.sub(tl, "1,037 mph", 6.4);
// sound waves pile up behind the chair (it travels left)
(function () {
  const svg = document.getElementById("snd"), cx = 560, cy = 1080;
  for (let k = 1; k <= 7; k++) {
    const c = document.createElementNS("http://www.w3.org/2000/svg", "circle"), R = k * 62;
    c.setAttribute("cx", cx + k * 84); c.setAttribute("cy", 850); c.setAttribute("r", R); c.setAttribute("stroke", k % 2 ? "#fff6e0" : "#ffc62e"); c.setAttribute("stroke-width", 12);
    svg.appendChild(c);
    tl.fromTo(c, { attr: { r: 0 }, opacity: 0 }, { attr: { r: R }, opacity: 0.95, duration: 0.5, ease: "power2.out" }, 7.55 + (7 - k) * 0.07);
    tl.to(c, { attr: { r: R * 1.1 }, x: 50, duration: 1.6, ease: "none" }, 8.4);
  }
})();
tl.to(["#ar", "#ah"], { opacity: 0, duration: 0.2 }, 7.6);
K.tag(tl, "#t2", 7.85, -3); K.tag(tl, "#t3", 8.5, 3);
tl.to(cam, Object.assign(K.cam(540, 995, 1.04), { duration: 2.0, ease: "sine.inOut" }), 7.4);
tl.to(cam, { x: "+=1500", duration: 0.55, ease: "power3.in" }, 9.45);
K.blurOut(tl, cam, 9.5, 0.5);
