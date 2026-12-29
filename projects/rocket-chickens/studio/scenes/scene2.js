// "The man behind it was Stephen Smith of Calcutta. He had been a policeman, a customs officer, and a dentist."
const B = [540, 520, 1040];
K.html("#cam", K.back("bg_orange.jpg") + K.at("sh", "sheet_cream.png", 560, 520, 1120, -4, "shadow-lg") + K.at("dk", "sun.png", 540, 560, 860, 0, "shadow") +
  '<svg class="ink" style="left:0;top:0" width="1920" height="1080"><path id="ring" transform="translate(-72 -30)" stroke="#30241f" stroke-width="13" d="M 380 330 C 380 90 830 60 850 330 C 865 590 400 610 372 350 C 360 210 480 130 610 120"/></svg>' +
  '<div id="man" class="pin" style="left:0;top:0;width:1200px;height:1080px">' + K.at("bust", "bust.png", B[0], B[1], B[2], 0, "shadow-lg") + "</div>" + K.at("h1", "police.png", B[0], B[1], B[2]) + K.at("h2", "customs.png", B[0], B[1], B[2]) + K.at("h3", "dentist.png", B[0], B[1], B[2]) +
  K.text("n1", "ink", 960, 120, 84, -3, "STEPHEN SMITH") + K.text("n2", "type", 1000, 246, 54, 2, "Calcutta, India") +
  K.text("j1", "cream", 1000, 400, 82, -2, "POLICEMAN") + K.text("j2", "teal", 970, 535, 74, 2, "CUSTOMS OFFICER") + K.text("j3", "cream", 1020, 662, 82, -3, "DENTIST"));
const cam = "#cam";
tl.set(cam, K.cam(-500, 540, 1.05), 0); K.blurIn(tl, cam, 0); tl.to(cam, Object.assign(K.cam(960, 540, 1), { duration: 0.75, ease: "power4.out" }), 0);
tl.fromTo("#man", { y: 900 }, { y: 0, duration: 0.55, ease: "back.out(1.3)" }, 0.45); tl.fromTo("#dk", { scale: 0 }, { scale: 1, duration: 0.5, ease: "back.out(1.8)" }, 0.3);
K.draw(tl, document.getElementById("ring"), 0.95, 0.6);
K.tag(tl, "#n1", 1.42, -3); K.tag(tl, "#n2", 2.2, 2);
tl.to("#dk", { rotation: 30, duration: 7, ease: "none" }, 1);
[["#h1", 4.1, 4.82, 1], ["#h2", 4.88, 5.98, -1], ["#h3", 6.06, 0, 1]].forEach(function (h, i) {
  tl.fromTo(h[0], { y: -900, rotation: h[3] * 24 }, { y: 0, rotation: 0, duration: 0.24, ease: "power3.in" }, h[1] - 0.02);
  tl.fromTo("#man", { scaleY: 1 }, { scaleY: 0.955, transformOrigin: "50% 100%", duration: 0.06, immediateRender: false }, h[1] + 0.22); tl.to("#man", { scaleY: 1, duration: 0.35, ease: "elastic.out(1,0.4)" }, h[1] + 0.29);
  if (h[2]) tl.to(h[0], { x: h[3] * -900, y: -700, rotation: h[3] * -160, duration: 0.42, ease: "power2.in" }, h[2] - 0.2);
  K.tag(tl, "#j" + (i + 1), h[1] + 0.12, [-2, 2, -3][i]);
});
tl.to(cam, Object.assign(K.cam(935, 520, 1.05), { duration: 5.2, ease: "sine.inOut" }), 2.2);
tl.to(cam, Object.assign(K.cam(540, 330, 5), { duration: 0.6, ease: "power3.in" }), 7.4); K.blurOut(tl, cam, 7.5, 0.5);
