// node make.js -> thumb_{a,b,c}.jpg (1920x1080) and thumb_a_vertical.jpg (1080x1920) + check.jpg-ready small versions. Needs NODE_PATH=$(npm root -g)
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
const A = "file://" + path.join(__dirname, "../studio/scenes/assets/");
const img = (f, x, y, w, r = 0, st = "") => `<img src="${A + f}" style="left:${x}px;top:${y}px;width:${w}px;transform:rotate(${r}deg);${st}">`;
const sh = "filter:drop-shadow(0 0 3px #fff3d6) drop-shadow(10px 18px 14px rgba(20,8,0,.6));";
const clock = (f, x, y, w, h, m, r = 0) => { const c = w / 2, hand = (s, l, a) => { const hw = l * 0.16; return `<img src="${A + s}" style="left:${c - hw / 2}px;top:${c - l * 0.86}px;width:${hw}px;height:${l}px;transform-origin:50% 86%;transform:rotate(${a}deg) scaleX(1.7);filter:drop-shadow(4px 6px 4px rgba(0,0,0,.4))">`; };
  return `<div style="position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${w}px;transform:rotate(${r}deg)">${img(f, 0, 0, w, 0, sh)}${hand("hand_h.png", w * 0.27, (h % 12) * 30 + m / 2)}${hand("hand_m.png", w * 0.39, m * 6)}<div style="position:absolute;left:${c - w * 0.028}px;top:${c - w * 0.028}px;width:${w * 0.056}px;height:${w * 0.056}px;border-radius:50%;background:#e8501f;box-shadow:0 3px 6px #0008"></div></div>`; };
const mini = (cx, cy, d) => [["h", 0.27, 280.5], ["m", 0.39, 126]].map(([k, l, a]) => `<div style="position:absolute;left:${cx - 4}px;top:${cy - d * l}px;width:8px;height:${d * l}px;border-radius:4px;background:#1c1412;transform-origin:50% 100%;transform:rotate(${a - 3}deg)"></div>`).join("");
const tag = (t, x, y, s, r, bg, fg) => `<div class="t" style="left:${x}px;top:${y}px;font-size:${s}px;transform:rotate(${r}deg);background:${bg};color:${fg}">${t}</div>`;
const K = "#1c1412", P = "#fff3d6", O = "#ea4a14";
const zig = "M960 -10 L1010 150 L930 300 L1000 470 L915 640 L990 800 L925 940 L965 1090";
const zv = "M-10 1265 L110 1130 L230 1190 L420 960 L600 1010 L760 790 L900 850 L1090 640";
const pages = {
  // same second, two times: 10:00 and 9:21
  a: `<div class="bg" style="background-image:url(${A}bg_orange.jpg);filter:saturate(1.15) brightness(1.08)"></div><div class="bg" style="background-image:url(${A}bg_teal.jpg);filter:saturate(1.25) brightness(1.12);clip-path:path('${zig} L1930 1090 L1930 -10 Z')"></div>
    ${clock("dial_a.png", 70, 300, 830, 10, 0, -4)}${clock("dial_b.png", 1030, 300, 830, 9, 21, 4)}<svg width="1920" height="1080"><path d="${zig}" fill="none" stroke="${P}" stroke-width="20" stroke-linejoin="round" style="filter:drop-shadow(0 0 10px #0009)"/></svg>
    ${tag("SAME CITY", 330, 36, 190, -2, K, P)}${tag("39 MIN", 700, 640, 146, -4, P, O)}${tag("APART", 790, 822, 108, 3, K, P)}`,
  // vertical 9:16 version of a; everything important sits inside the 3:4 profile-grid crop (y 240-1680)
  a_vertical: `<div class="bg" style="background-image:url(${A}bg_orange.jpg);filter:saturate(1.15) brightness(1.08)"></div><div class="bg" style="background-image:url(${A}bg_teal.jpg);filter:saturate(1.25) brightness(1.12);clip-path:path('${zv} L1090 1930 L-10 1930 Z')"></div>
    <svg width="1080" height="1920"><path d="${zv}" fill="none" stroke="${P}" stroke-width="20" stroke-linejoin="round" style="filter:drop-shadow(0 0 10px #0009)"/></svg>
    ${clock("dial_a.png", 30, 400, 700, 10, 0, -4)}${clock("dial_b.png", 350, 1010, 700, 9, 21, 4)}
    ${tag("SAME CITY", 78, 262, 138, -2, K, P)}${tag("39 MIN", 360, 880, 144, -4, P, O)}${tag("APART", 150, 1066, 118, 3, K, P)}`,
  b: `<div class="bg" style="background-image:url(${A}bg_teal.jpg);filter:saturate(1.25) brightness(1.15)"></div>${img("burst_i.png", 760, -170, 1300, 8, "opacity:.95")}${clock("dial_a.png", 1010, 40, 800, 10, 0, 9)}
    ${[["c", 40, 610], ["a", 250, 640], ["b", 470, 600], ["c", 700, 640], ["a", 900, 660], ["b", 1130, 690], ["c", 1360, 670], ["a", 1590, 690]].map(([k, x, y], i) => img(`work_${k}.png`, x, y + 55, 300, (i % 3 - 1) * 4, sh)).join("")}
    ${tag("THEY", 90, 40, 165, -3, K, P)}${tag("FOUGHT", 90, 212, 200, 2, O, P)}${tag("TIME", 150, 440, 180, -2, P, K)}`,
  c: `<div class="bg" style="background-image:url(${A}bg_ink.jpg);filter:brightness(1.4)"></div><div style="position:absolute;left:880px;top:-60px;width:1200px;height:1200px;border-radius:50%;background:radial-gradient(circle,#ffb648cc,#ff7a1e55 45%,transparent 68%)"></div>${img("tower.png", 60, 120, 430, -3, sh)}<div style="position:absolute;left:0;top:0">${mini(265, 717, 215)}</div>${img("gov.png", 1310, 95, 640, 4, sh)}${clock("dial_b.png", 560, 330, 770, 9, 21, -5)}
    ${tag("DON'T TOUCH", 330, 40, 142, -2, O, P)}${tag("OUR TIME", 420, 210, 142, 2, P, K)}`,
};
(async () => { const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const [k, h] of Object.entries(pages)) { const v = k.endsWith("vertical"), w = v ? 1080 : 1920, H = v ? 1920 : 1080; await p.setViewportSize({ width: w, height: H }); const f = path.join(__dirname, `.${k}.html`);
    fs.writeFileSync(f, `<style>@font-face{font-family:Alfa;src:url(${A}alfa-slab-one-latin-400-normal.woff2)}body{margin:0;width:${w}px;height:${H}px;overflow:hidden;position:relative;background:#000}img,svg,.t{position:absolute}.bg{position:absolute;inset:0;background-size:cover}.t{font-family:Alfa;line-height:1;padding:.1em .22em .16em;white-space:nowrap;box-shadow:12px 16px 0 rgba(20,8,0,.45)}.v{position:absolute;inset:0;background:radial-gradient(ellipse,transparent 62%,rgba(20,6,0,.42))}</style>${h}<div class="v"></div>`);
    await p.goto("file://" + f, { waitUntil: "networkidle" }); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: path.join(__dirname, `thumb_${k}.jpg`), quality: 90, type: "jpeg" }); fs.unlinkSync(f); }
  await b.close(); })();
