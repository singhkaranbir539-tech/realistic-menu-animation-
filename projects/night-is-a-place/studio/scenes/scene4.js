// "So, can you outrun the night? At the equator, its edge races at 1,670 kilometers an hour. Faster than sound."
const cam = "#cam", GY = 850, D = 800;
K.under(K.sky("bg", "bg_night.jpg") + '<div id="st"></div>'); K.stars("#st", 60, -60, -60, 1200, 2000, 21);
K.html(cam, K.halo("gl", 540, GY, 1250, "rgba(120,110,255,.55)") + '<div id="gw" class="pin" style="left:0;top:0;width:1080px;height:' + 2 * GY + 'px">' + K.at("ep", "earth_pole.png", 540, GY, D + 30, 0, "shadow-lg") + K.dark("dk", 540, GY, D, 0) + K.bed("bd", 540, GY - D / 2 - 66, 230) + "</div>" +
  '<svg class="ink" style="left:0;top:0" width="1080" height="1920"><circle id="eq" cx="540" cy="' + GY + '" r="' + (D / 2 + 2) + '" stroke="#ffb62a" stroke-width="16" transform="rotate(-90 540 ' + GY + ')"/></svg>');
K.html(".grade", K.box("pa", '<div id="pbg" style="position:absolute;left:0;top:0">' + K.wide("wb", "bg_day.jpg", 4, 1500, 2600, -340) + "</div>" + '<div id="gr" style="position:absolute;left:0;top:0">' + K.band("g1", "hill_day.png", -3400, 1120, 2200) + K.band("g2", "hill_day.png", -1210, 1120, 2200) + K.band("g3", "hill_day.png", 980, 1120, 2200) + '</div><div id="ln" style="position:absolute;left:0;top:0"></div><div id="nw" class="pin shadow-lg" style="left:0;top:-190px;width:1500px;height:2300px"><img src="assets/sh_night.png"/></div><div id="bx" class="pin" style="left:170px;top:890px;width:520px;height:402px">' + K.bed("bed", 260, 201, 520) + "</div>", "overflow:hidden") +
  K.text("t1", "", 290, 104, "CAN YOU") + K.text("t2", "navy", 435, 104, "OUTRUN IT?") + '<div id="ct" class="tag" data-c="1" style="left:540px;top:1290px;font-size:104px;width:940px;text-align:center"><span id="nu">0</span> KM/H</div>' + K.text("te", "sun", 215, 66, "AT THE EQUATOR") + K.text("t4", "sun", 205, 70, "FASTER THAN SOUND"));
tl.fromTo("#pbg", { x: -2600 }, { x: 0, duration: 2.5, ease: "none" }, 0); tl.fromTo("#gr", { x: 0 }, { x: 2600, duration: 2.5, ease: "none" }, 0);
K.streaks(tl, document.getElementById("ln"), { n: 46, t0: 0, t1: 2.4, y0: 620, y1: 1500, dir: 1, seed: 6 });
K.hop(tl, "#bx", 0, 2.4, 44, 0.13); tl.fromTo("#nw", { x: 1250 }, { x: 760, duration: 1.0, ease: "power2.out" }, 0); tl.to("#nw", { x: 820, duration: 0.45, ease: "sine.inOut" }, 1.0); tl.to("#nw", { x: -160, duration: 0.7, ease: "power3.in" }, 1.5);
K.tag(tl, "#t1", 0.72, -3, 2.02); K.tag(tl, "#t2", 1.02, 2, 2.02); tl.to("#pa", { opacity: 0, duration: 0.18 }, 2.2); tl.set("#pa", { display: "none" }, 2.4);
tl.set(cam, K.cam(540, 700, 1.7), 0); tl.to(cam, Object.assign(K.cam(540, 890, 1), { duration: 0.75, ease: "power3.out" }), 2.18);
tl.fromTo("#dk", { rotation: -60 }, { rotation: 120, duration: 3.6, ease: "none" }, 2.1); tl.to("#dk", { rotation: 480, duration: 2.3, ease: "power1.in" }, 5.7);
K.draw(tl, document.getElementById("eq"), 2.4, 0.6); K.tag(tl, "#te", 2.5, -3, 6.55);
K.tag(tl, "#ct", 4.0, 2); K.roll(tl, "#nu", 0, 1670, 4.05, 1.25);
tl.fromTo("#bd", { rotation: 0 }, { rotation: 6, duration: 0.12, yoyo: true, repeat: 43, ease: "sine.inOut" }, 2.4);
tl.fromTo("#bd", { filter: "brightness(1)" }, { filter: "brightness(.6)", duration: 0.3, immediateRender: false }, 5.05); 
K.tag(tl, "#t4", 6.7, -3); tl.to("#t4", { scale: 1.08, duration: 0.12, yoyo: true, repeat: 1 }, 7.36); K.shake(tl, "#gw", 6.7, 7.9, 7, 8); tl.to(cam, Object.assign(K.cam(540, 860, 1.1), { duration: 1.3, ease: "sine.in" }), 6.6);
tl.to(cam, { x: "+=1300", duration: 0.3, ease: "power3.in" }, 7.7); K.blurOut(tl, cam, 7.7, 0.3);
