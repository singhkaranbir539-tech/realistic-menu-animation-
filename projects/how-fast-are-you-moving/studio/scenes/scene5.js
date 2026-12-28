// "So why don't you feel it? Because your body only notices changes in speed. And this ride is almost perfectly smooth."
const card = function (id, title, d, col) {
  return '<div class="pin shadow-lg" id="' + id + '" style="left:70px;top:170px;width:940px;height:480px"><img src="assets/sheet_navy.png" style="width:940px;height:480px"/>' +
    '<svg class="ink" style="left:0;top:0" width="940" height="480"><path stroke="#fff6e0" stroke-width="9" d="M 95 80 L 95 400 L 860 400"/><path stroke="#fff6e0" stroke-width="4" opacity=".3" d="M 95 180 L 860 180 M 95 290 L 860 290"/><path id="' + id + 'l" stroke="' + col + '" stroke-width="17" d="' + d + '"/></svg>' +
    '<div class="tag cream sm" style="left:125px;top:-22px;transform:rotate(-2deg)">' + title + '</div><div style="position:absolute;left:112px;top:52px;font:800 30px Inter;color:#fff6e0;opacity:.8">SPEED</div><div style="position:absolute;right:92px;top:412px;font:800 30px Inter;color:#fff6e0;opacity:.8">TIME</div></div>';
};
K.html("#cam", K.wide("bg", "bg_coral.jpg", 3, 2200, 3813, -900) + K.piece("cs", "sheet_cream.png", 110, 740, 860, 740, -3, "shadow-lg") + K.piece("sf", "starfield.png", 740, 1130, 300, 370, 9) +
  '<div id="jolt" class="pin" style="filter:brightness(1.13);left:210px;top:820px;width:640px;height:600px"><div id="mug" class="pin" style="left:0;top:0;width:640px;height:600px">' + K.piece("m1", "mug.png", 0, 0, 640, 600, 0, "shadow-lg") + '</div>' +
  '<div id="spl" class="pin" style="left:0;top:-365px;width:898px;height:965px">' + K.piece("m2", "splash.png", 0, 0, 898, 965, 0, "shadow-lg") + '</div></div>' +
  '<svg class="ink" style="left:0;top:0" width="1080" height="1920"><path class="v" stroke="#141d57" stroke-width="15" d="M 150 1000 C 120 1050 120 1110 150 1160"/><path class="v" stroke="#141d57" stroke-width="15" d="M 105 960 C 60 1040 60 1120 105 1200"/><path id="lvl" transform="translate(-2 -34)" stroke="#f4513d" stroke-width="13" d="M 235 965 C 300 930 560 925 640 962 C 690 990 600 1015 440 1017 C 300 1018 215 1000 240 962"/></svg>');
K.html(".grade", card("ca", "BRAKING CAR", "M 95 140 L 470 140 C 515 140 520 372 575 376 L 640 378", "#f4513d") + card("cb", "PLANET EARTH", "M 95 140 L 860 137", "#ffc62e") +
  '<div class="tag navy" id="q" style="left:92px;top:330px;font-size:67px">WHY CAN&rsquo;T YOU FEEL IT?</div><div class="tag navy" id="t1" style="left:390px;top:1385px;font-size:72px">YOU FEEL THIS</div><div class="tag navy" id="t2" style="left:190px;top:1385px;font-size:72px">NOTHING TO FEEL</div>');
const cam = "#cam";
tl.set(cam, K.cam(500, 1040, 2.1), 0); K.blurIn(tl, cam, 0);
tl.to(cam, Object.assign(K.cam(540, 960, 1), { duration: 1.9, ease: "power3.inOut" }), 0.25);
tl.set("#spl", { opacity: 0 }, 0);
K.tag(tl, "#q", 0.95, -3, 2.2);
tl.fromTo("#ca", { y: -760, rotation: 8 }, { y: 0, rotation: -1.5, duration: 0.45, ease: "back.out(1.3)" }, 2.35);
// line runs flat, then the brakes hit exactly on "changes in speed"
const la = document.getElementById("cal"), L = la.getTotalLength();
tl.set(la, { strokeDasharray: L + 2, strokeDashoffset: L + 2 }, 0);
tl.to(la, { strokeDashoffset: L - 380, duration: 1.3, ease: "none" }, 2.8); tl.to(la, { strokeDashoffset: 0, duration: 0.5, ease: "power2.out" }, 4.1);
tl.set("#mug", { opacity: 0 }, 4.16); tl.set("#spl", { opacity: 1 }, 4.16);
tl.fromTo("#jolt", { x: 0, rotation: 0 }, { x: 46, rotation: 7, duration: 0.09, ease: "power4.out", immediateRender: false }, 4.14); tl.to("#jolt", { x: 0, rotation: 0, duration: 0.9, ease: "elastic.out(1,0.35)" }, 4.26);
tl.fromTo("#spl", { scaleX: 0.82, scaleY: 0.86, transformOrigin: "20% 80%" }, { scaleX: 1, scaleY: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }, 4.16);
document.querySelectorAll(".v").forEach(function (v, i) { K.draw(tl, v, 4.2 + i * 0.06, 0.15); tl.to(v, { opacity: 0, duration: 0.2 }, 5.4); });
K.tag(tl, "#t1", 4.55, -4, 5.75);
tl.to(cam, Object.assign(K.cam(560, 975, 1.05), { duration: 0.12, ease: "power4.out" }), 4.14); tl.to(cam, Object.assign(K.cam(540, 960, 1), { duration: 0.8, ease: "power2.out" }), 4.3);
// reset: Earth's line never dips
tl.to("#ca", { x: -1150, rotation: -14, duration: 0.4, ease: "power3.in" }, 5.6);
tl.set("#spl", { opacity: 0 }, 5.85); tl.set("#mug", { opacity: 1 }, 5.85); tl.fromTo("#mug", { scale: 0.9 }, { scale: 1, duration: 0.4, ease: "back.out(2.5)", immediateRender: false }, 5.85);
tl.fromTo("#cb", { x: 1150, rotation: 12 }, { x: 0, rotation: 1.2, duration: 0.45, ease: "back.out(1.3)" }, 5.8);
K.draw(tl, document.getElementById("cbl"), 6.3, 3.0, "none");
K.draw(tl, document.getElementById("lvl"), 7.3, 0.7); K.tag(tl, "#t2", 7.9, 2.5);
tl.to(cam, Object.assign(K.cam(530, 975, 1.1), { duration: 3.2, ease: "sine.inOut" }), 6.2);
tl.to(cam, { y: "+=1500", duration: 0.55, ease: "power3.in" }, 9.45); tl.to(["#cb", "#t2"], { y: "+=1500", duration: 0.55, ease: "power3.in" }, 9.45);
K.blurOut(tl, cam, 9.5, 0.5);
