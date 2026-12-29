// "Astronauts have it worse. The space station crashes through night about sixteen times a day."
const cam = "#cam", GY = 800, R = 400;
K.under(K.sky("bg", "bg_night.jpg") + '<div id="st"></div>'); K.stars("#st", 70, -60, -60, 1200, 2000, 44);
K.html(cam, K.halo("gl", 540, GY - 300, 1300, "rgba(255,190,70,.6)") + '<div id="cn" class="pin" style="left:260px;top:' + GY + 'px;width:560px;height:4200px"><img src="assets/cone.png"/></div>' + '<svg class="ink" style="left:0;top:0" width="1080" height="1920"><circle cx="540" cy="' + GY + '" r="' + R + '" stroke="#ffb62a" stroke-width="9" stroke-dasharray="26 24"/></svg>' + K.at("earth", "earth.png", 540, GY, 575, 0, "shadow-lg") + K.dark("dk", 540, GY, 548) +
  '<div id="arm" style="position:absolute;left:540px;top:' + GY + 'px;width:0;height:0"><div id="up" style="position:absolute;left:0;top:' + -R + 'px;width:0;height:0">' + K.at("iss", "iss.png", 0, 0, 430, 0, "shadow-lg") + "</div></div>");
K.html(".grade", K.text("t1", "", 262, 100, "ASTRONAUTS?") + K.text("t2", "navy", 395, 84, "HAVE IT WORSE") + '<div id="ct" class="tag" data-c="1" style="left:540px;top:1262px;font-size:134px"><span id="nu">1</span>× A DAY</div>');
const O = [[0, -14], [1.9, 24], [2.8, 125], [3.5, 235], [4.2, 400], [5.0, 720], [5.5, 930]];                              // orbit angle keyframes; 180 = middle of the shadow
for (let i = 1; i < O.length; i++) { tl.fromTo("#arm", { rotation: O[i - 1][1] }, { rotation: O[i][1], duration: O[i][0] - O[i - 1][0], ease: "none", immediateRender: false }, O[i - 1][0]); tl.fromTo("#up", { rotation: -O[i - 1][1] }, { rotation: -O[i][1], duration: O[i][0] - O[i - 1][0], ease: "none", immediateRender: false }, O[i - 1][0]); }
let was = false; for (let t = 0; t < 5.5; t += 1 / 30) { let j = 1; while (j < O.length - 1 && t > O[j][0]) j++; const a = ((O[j - 1][1] + ((O[j][1] - O[j - 1][1]) * (t - O[j - 1][0])) / (O[j][0] - O[j - 1][0])) % 360 + 360) % 360, d = a > 140 && a < 220; if (d !== was || t === 0) { tl.set("#iss", { filter: d ? "brightness(.5) saturate(.8)" : "brightness(1.12)" }, t); was = d; } }
tl.fromTo("#iss", { scale: 1 }, { scale: 0.7, duration: 0.7, ease: "power2.inOut" }, 1.7);
tl.set(cam, K.cam(540, 470, 2.1), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(560, 480, 1.9), { duration: 1.7, ease: "sine.inOut" }), 0); tl.to(cam, Object.assign(K.cam(540, 890, 0.98), { duration: 0.75, ease: "power3.inOut" }), 1.7);
K.tag(tl, "#t1", 0.2, -3, 1.9); K.tag(tl, "#t2", 0.95, 2, 1.9);
tl.to("#earth", { scale: 1.04, duration: 0.15, yoyo: true, repeat: 1 }, 3.0); K.shake(tl, "#cn", 2.95, 3.35, 12, 9);
K.tag(tl, "#ct", 3.9, -3); K.roll(tl, "#nu", 1, 16, 3.95, 0.75, 1.2); tl.to("#ct", { scale: 1.12, duration: 0.12, yoyo: true, repeat: 1 }, 4.72);
tl.to(cam, Object.assign(K.cam(540, 890, 1.08), { duration: 2.4, ease: "sine.in" }), 2.8); tl.to(cam, { y: "-=1700", duration: 0.28, ease: "power3.in" }, 5.22); K.blurOut(tl, cam, 5.22, 0.28);
