// node make.js -> thumb_*.jpg (static collages from the film's own cut-outs)
const { chromium } = require("playwright"), fs = require("fs"), path = require("path"), A = path.join(__dirname, "../studio/scenes/assets");
const U = (f) => "file://" + A + "/" + f;
const img = (f, x, y, w, r = 0, s = "") => `<img src="${U(f)}" style="position:absolute;left:${x}px;top:${y}px;width:${w}px;transform:rotate(${r}deg);filter:drop-shadow(16px 24px 14px rgba(40,20,0,.45));${s}">`;
const tag = (t, x, y, size, r, bg, fg) => `<div style="position:absolute;left:${x}px;top:${y}px;font-size:${size}px;transform:translateX(-50%) rotate(${r}deg);background:${bg};color:${fg};padding:.14em .3em .18em;white-space:nowrap;line-height:1;letter-spacing:-.02em;box-shadow:12px 14px 0 rgba(10,10,40,.35)">${t}</div>`;
const NAVY = "#141a5c", RED = "#e8423c", YEL = "#ffd91a", CREAM = "#fbf3dc";
const lines = (W, H, seed, y0, y1, n = 34) => { let s = seed, o = ""; const r = () => (s = (s * 16807) % 2147483647) / 2147483647; for (let i = 0; i < n; i++) { const w = 200 + r() * 620; o += `<div style="position:absolute;left:${r() * W * 0.75 - 260}px;top:${y0 + r() * (y1 - y0)}px;width:${w}px;height:${7 + r() * 15}px;border-radius:9px;background:${[NAVY, RED, CREAM][Math.floor(r() * 3)]}"></div>`; } return o; };
const ghost = (x, y, w, r) => [3, 2, 1].map((k) => img("chair.png", x - k * w * 0.13, y, w, r, `opacity:${0.34 - k * 0.07};filter:blur(${k * 5}px)`)).join("");
const bg = (f, d) => `<img src="${U(f)}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover"><div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 50%,transparent 45%,${d} 125%)"></div>`;
const yellow = (d) => `<div style="position:absolute;inset:0;background:#ffd200"></div>` + `<img src="${U("bg_cream.jpg")}" style="position:absolute;inset:0;width:100%;height:100%;object-fit:cover;mix-blend-mode:multiply;filter:grayscale(1) contrast(1.5) brightness(1.25)">` + `<div style="position:absolute;inset:0;background:radial-gradient(circle at 50% 50%,transparent 45%,${d} 125%)"></div>`;
const T = {
  thumb_1_speed: [1080, 1920, () => yellow("#e07800") + lines(1080, 1920, 77, 900, 1640) + ghost(130, 800, 860, 9) + img("chair.png", 130, 800, 860, 9) + tag("SITTING STILL?", 540, 262, 112, -4, NAVY, "#fff") + tag("800,000", 540, 430, 200, 2, RED, "#fff") + tag("KM/H", 790, 690, 112, -4, NAVY, YEL)],
  thumb_2_earth: [1080, 1920, () => bg("bg_navy.jpg", "#050828") + `<img src="${U("starfield.png")}" style="position:absolute;left:-15%;top:-10%;width:130%;height:120%;object-fit:cover;mix-blend-mode:screen;opacity:.75">` + img("sun.png", -330, 1130, 760, 0) + img("earth.png", 265, 1060, 820, -12) + img("chair.png", 335, 606, 660, 10) + tag("YOU ARE MOVING", 540, 250, 104, -3, YEL, NAVY) + tag("107,000 KM/H", 540, 408, 134, 2, RED, "#fff")],
  thumb_3_coffee: [1080, 1920, () => bg("bg_coral.jpg", "#8e130f") + `<div style="position:absolute;left:110px;top:800px;width:860px;height:800px;background:${CREAM};border-radius:50%;box-shadow:0 0 0 14px ${NAVY}"></div>` + img("mug.png", 130, 800, 850, -3, "filter:brightness(1.18) contrast(1.05) drop-shadow(18px 26px 14px rgba(40,10,0,.5))") + tag("WHY CAN'T YOU", 540, 252, 114, -3, NAVY, "#fff") + tag("FEEL IT?", 540, 414, 206, 2, YEL, NAVY) + tag("107,000 KM/H", 540, 1500, 116, -3, NAVY, YEL)],
  thumb_4_wide: [1280, 720, () => yellow("#e07800") + lines(1000, 720, 55, 470, 690, 18) + ghost(700, 90, 570, 8) + img("chair.png", 700, 90, 570, 8) + tag("SITTING STILL?", 365, 62, 76, -4, NAVY, "#fff") + tag("800,000", 365, 194, 136, 2, RED, "#fff") + tag("KM/H", 520, 376, 100, -4, NAVY, YEL)],
};
(async () => {
  const b = await chromium.launch(), p = await b.newPage();
  for (const [n, [w, h, f]] of Object.entries(T)) {
    const F = path.join(__dirname, ".t.html"); fs.writeFileSync(F, `<style>*{margin:0;box-sizing:border-box}body{font-family:"Inter Display",Inter,sans-serif;font-weight:900;width:${w}px;height:${h}px;overflow:hidden;position:relative}</style>` + f());
    await p.setViewportSize({ width: w, height: h }); await p.goto("file://" + F, { waitUntil: "networkidle" }); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: path.join(__dirname, n + ".jpg"), type: "jpeg", quality: 93 }); fs.unlinkSync(F);
  }
  await b.close();
})();
