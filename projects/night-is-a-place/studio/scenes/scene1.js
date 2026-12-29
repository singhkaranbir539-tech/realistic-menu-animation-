// "Night isn't a time. It's a place. And every evening, you get dragged straight into it."
const cam = "#cam", NX = 560;
K.html(cam, K.sky("bg", "bg_day.jpg") + K.at("sun", "sun.png", 140, 770, 220) + K.band("hd", "hill_day.png", -560, 1120, 2200) +
  '<div id="ng" class="pin" style="left:' + NX + 'px;top:0;width:2300px;height:1920px"><div class="pin shadow-lg" style="left:0;top:-190px;width:1500px;height:2300px"><img src="assets/sh_night.png"/></div><div class="pin" style="left:1440px;top:-190px;width:1500px;height:2300px"><img src="assets/sh_night.png"/></div><div id="st"></div>' + K.at("moon", "moon.png", 345, 770, 220) +
  '<div style="position:absolute;left:14px;top:900px;width:2280px;height:1100px;overflow:hidden">' + K.band("hn", "hill_dark.png", -574, 220, 2200, "") + K.band("hn2", "hill_dark.png", 1500, 290, 2200, "") + "</div></div>" +
  '<div id="sg" class="pin shadow-lg" style="left:370px;top:800px;width:380px;height:560px"><div style="position:absolute;left:176px;top:150px;width:28px;height:420px;background:#fff3d6;border:6px solid #1d1670"></div><div class="sign"><small>NOW ENTERING</small><b>NIGHT</b></div></div>' +
  '<div id="bw" class="pin" style="left:0;top:0;width:560px;height:432px"><svg class="ink" style="left:520px;top:150px" width="10" height="10"><path id="rope" d="M0 30 C 200 -10 500 40 1500 -40" stroke="#ff3f66" stroke-width="15"/></svg><div id="bh" class="pin" style="left:0;top:0;width:560px;height:432px">' + K.bed("bed", 280, 216, 560) + "</div></div>" +
  '<div id="ck" class="pin" style="left:270px;top:690px;width:540px;height:680px">' + K.at("clk", "clock.png", 270, 340, 540, 0, "shadow-lg") + '<svg class="ink" style="left:0;top:0" width="540" height="680"><path id="x1" d="M 40 150 C 200 300 330 440 500 610" stroke="#ff3f66" stroke-width="44"/><path id="x2" d="M 500 140 C 360 300 210 430 50 620" stroke="#ff3f66" stroke-width="44"/></svg></div>');
K.stars("#st", 46, 40, 40, 1900, 900, 5);
K.html(".grade", K.text("t1", "navy", 236, 178, "NIGHT") + K.text("t2", "", 456, 92, "ISN'T A TIME") + K.text("t3", "sun", 456, 98, "IT'S A PLACE"));
tl.set(cam, K.cam(540, 960, 1), 0); tl.to(cam, Object.assign(K.cam(540, 985, 1.07), { duration: 1.4, ease: "sine.inOut" }), 0);
tl.set("#ng", { x: 330 }, 0); tl.set("#t1", { rotation: -3 }, 0); tl.set("#t2", { rotation: 2 }, 0);
K.shake(tl, "#clk", 0, 1.38, 9, 4); K.draw(tl, document.getElementById("x1"), 0.4, 0.15); K.draw(tl, document.getElementById("x2"), 0.6, 0.15);
tl.fromTo("#sun", { rotation: -20 }, { rotation: 40, duration: 5.5, ease: "none" }, 0);
tl.to("#t2", { scale: 0, opacity: 0, duration: 0.14, ease: "power2.in" }, 1.36);
tl.to("#ck", { x: -1050, y: 420, rotation: -260, duration: 0.5, ease: "power2.in" }, 1.36);
tl.to("#ng", { x: 0, duration: 0.42, ease: "back.out(1.3)" }, 1.42); tl.to(cam, Object.assign(K.cam(540, 960, 1), { duration: 0.4, ease: "power2.out" }), 1.45);
K.tag(tl, "#t3", 1.7, -2); tl.fromTo("#sg", { y: 1300, rotation: 14 }, { y: 0, rotation: -2, duration: 0.42, ease: "back.out(1.6)" }, 1.78);
tl.fromTo("#bw", { x: -700, y: 975 }, { x: 10, duration: 0.7, ease: "power2.out" }, 2.5); K.hop(tl, "#bh", 2.5, 3.2, 26, 0.14); tl.set("#rope", { opacity: 0 }, 0);
K.draw(tl, document.getElementById("rope"), 3.55, 0.3, "power2.out"); tl.to("#bw", { x: -40, duration: 0.3, ease: "sine.inOut" }, 3.75);
tl.to("#bw", { x: 1250, duration: 1.25, ease: "power2.in" }, 4.08); K.hop(tl, "#bh", 4.1, 5.4, 34, 0.12); tl.to("#sg", { rotation: 26, y: 40, duration: 0.3, ease: "power2.out" }, 4.75);
tl.to(["#t1", "#t3"], { scale: 0, opacity: 0, duration: 0.18, ease: "power2.in" }, 4.6);
tl.to(cam, Object.assign(K.cam(1560, 1080, 1.05), { duration: 1.2, ease: "power2.in" }), 4.3); tl.fromTo("#bed", { filter: "brightness(1) saturate(1)" }, { filter: "brightness(.62) saturate(.85)", duration: 0.35 }, 4.95);
