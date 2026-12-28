// "Sit perfectly still. Right now, you are moving faster than any bullet ever fired. You just can't feel it."
K.html("#cam", K.wide("bg", "bg_paper.png", 4, 2240, 3840, -900) +
  '<div id="junk" style="position:absolute;left:0;top:0"></div><div id="lines" style="position:absolute;left:0;top:0"></div>' +
  '<div id="bul" class="pin" style="left:0;top:1335px;width:560px;height:168px">' + K.piece("bimg", "bullet.png", 0, 0, 560, 168, 0) + '</div>' +
  '<div id="shk" class="pin" style="left:160px;top:590px;width:760px;height:775px">' + K.piece("chair", "chair.png", 0, 0, 760, 775, 0, "shadow-lg") +
  '<img id="tp1" class="tape" src="assets/tape_strip.png" style="left:105px;top:712px;width:210px;height:60px;transform:rotate(-12deg)"/><img id="tp2" class="tape" src="assets/tape_strip.png" style="left:560px;top:640px;width:210px;height:60px;transform:rotate(16deg)"/>' +
  '<svg class="ink" style="left:0;top:0" width="760" height="775"><path id="ring" transform="translate(-58 -12) scale(1.07)" stroke="#f4513d" stroke-width="11" d="M 655 168 C 725 168 762 205 755 250 C 748 300 690 325 635 315 C 580 304 560 262 575 222 C 590 180 640 160 700 172"/></svg></div>');
K.html(".grade", '<div class="tag" id="t1" style="left:290px;top:330px;font-size:104px">SIT STILL</div><div class="tag navy" id="h1" style="left:195px;top:215px;font-size:112px">HOW FAST</div><div class="tag" id="h2" style="left:150px;top:365px;font-size:74px">ARE YOU MOVING?</div><div class="tag navy" id="t2" style="left:255px;top:250px;font-size:72px">FEEL ANYTHING?</div><div class="tag navy sm" id="tb" style="left:560px;top:1255px">BULLET</div>');
K.hud("km/h");
const cam = "#cam";
tl.set(cam, K.cam(540, 960, 1), 0);
tl.to(cam, Object.assign(K.cam(540, 975, 1.07), { duration: 2.4, ease: "sine.inOut" }), 0);
K.pop(tl, "#tp1", 0.62, { rot: -12, d: 0.22 }); K.pop(tl, "#tp2", 0.86, { rot: 16, d: 0.22 });
tl.set("#h1", { rotation: -3 }, 0); tl.set("#h2", { rotation: 1.5 }, 0);
tl.to("#h1", { scale: 0, opacity: 0, duration: 0.16, ease: "power2.in" }, 1.0); tl.to("#h2", { scale: 0, opacity: 0, duration: 0.16, ease: "power2.in" }, 1.05);
K.tag(tl, "#t1", 1.2, -3, 2.4);
// the paper world starts streaming past; the chair never leaves its spot
tl.to("#bg", { x: -5400, duration: 4.35, ease: "power2.in" }, 2.5);
tl.set("#bg", { x: -5400 }, 6.86);
tl.to(cam, Object.assign(K.cam(540, 985, 0.97), { duration: 0.8, ease: "power2.inOut" }), 2.5);
(function () {
  const r = K.rng(31), src = ["cloud_0.png", "sheet_coral.png", "cloud_1.png", "sheet_navy.png"], J = document.getElementById("junk");
  for (let i = 0; i < 17; i++) {
    const w = 170 + r() * 270, h = i % 2 ? w * (0.8 + r() * 0.6) : w * 0.5, y = i % 2 ? 520 + r() * 260 : 1080 + r() * 420, t = 2.7 + i * 0.235, d = 1.0 - i * 0.034;
    K.html(J, K.piece("j" + i, src[i % 4], 0, y, w, h, 0)); const e = "#j" + i;
    tl.fromTo(e, { x: 1180, rotation: (r() - 0.5) * 30 }, { x: -560, rotation: (r() - 0.5) * 60, duration: d, ease: "none" }, t);
  }
})();
K.streaks(tl, document.getElementById("lines"), { n: 90, t0: 2.75, t1: 6.86, y0: 420, y1: 1560, dir: -1, seed: 3 });
K.shake(tl, "#shk", 2.7, 6.84, 5, 12);
K.pop(tl, "#hud", 2.62); K.needle(tl, 78, 2.9, 1.1, "power3.in"); K.quiver(tl, 80, 4.0, 6.84, 7);
tl.set("#hud .num", { textContent: "???,???" }, 0);
// chair overtakes the bullet: it appears ahead (right) and falls behind (left)
tl.fromTo("#bul", { x: 1200 }, { x: 330, duration: 0.9, ease: "power2.out" }, 4.05);
tl.to("#bul", { x: 250, duration: 0.75, ease: "none" }, 4.95); tl.to("#bul", { x: -900, duration: 0.75, ease: "power3.in" }, 5.7);
K.tag(tl, "#tb", 4.75, -4, 5.7);
// dead stop
tl.to("#hud", { scale: 0, opacity: 0, duration: 0.2, ease: "power2.in" }, 6.8);
tl.set("#lines", { opacity: 0 }, 6.86);
K.tag(tl, "#t2", 7.15, 2.5, 9.3);
tl.to(cam, Object.assign(K.cam(735, 850, 1.9), { duration: 1.7, ease: "power3.inOut" }), 7.0);
K.draw(tl, document.getElementById("ring"), 8.0, 0.7);
tl.to(cam, { y: "-=1700", duration: 0.55, ease: "power3.in" }, 9.45);
K.blurOut(tl, cam, 9.5, 0.5);
