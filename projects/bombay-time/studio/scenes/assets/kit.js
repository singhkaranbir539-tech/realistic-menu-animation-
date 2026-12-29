// Shared helpers for the collage scenes. Deterministic only (seeded PRNG).
window.K = (function () {
  function rng(seed) {
    let a = seed >>> 0;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  // Stop-motion "boil": every element matching sel gets a tiny jitter at `fps`.
  function boil(tl, sel, opts) {
    const o = Object.assign({ amp: 1.6, rot: 0.7, fps: 8, from: 0, to: 10, seed: 1 }, opts || {});
    document.querySelectorAll(sel).forEach(function (el, i) {
      const r = rng(o.seed * 101 + i * 7);
      for (let t = o.from; t < o.to; t += 1 / o.fps) {
        tl.set(el, { x: (r() - 0.5) * 2 * o.amp, y: (r() - 0.5) * 2 * o.amp, rotation: (r() - 0.5) * 2 * o.rot }, t);
      }
    });
  }

  // Film grain: cycle three grain plates.
  function grain(tl, dur) {
    const g = document.querySelectorAll(".grain");
    let k = 0;
    for (let t = 0; t < dur; t += 1 / 12) {
      g.forEach(function (el, i) { tl.set(el, { opacity: i === k % g.length ? 0.55 : 0 }, t); });
      k++;
    }
  }

  // Light leak breathing.
  function leak(tl, dur) {
    const el = document.querySelector(".leak");
    if (!el) return;
    tl.fromTo(el, { opacity: 0.55 }, { opacity: 1, duration: dur / 2, ease: "sine.inOut", yoyo: true, repeat: 1 }, 0);
  }

  // Hand-drawn stroke reveal.
  function draw(tl, el, t, d, ease) {
    const len = el.getTotalLength();
    gsap.set(el, { strokeDasharray: len + 2, strokeDashoffset: len + 2, opacity: 0 });
    tl.set(el, { opacity: 1 }, t);
    tl.to(el, { strokeDashoffset: 0, duration: d, ease: ease || "power2.inOut" }, t);
  }

  // Camera: put world point (px,py) at frame centre with scale s.
  function cam(px, py, s, extra) {
    return Object.assign({ x: 960 - px * s, y: 540 - py * s, scale: s }, extra || {});
  }

  function pop(tl, el, t, opts) {
    const o = Object.assign({ d: 0.38, rot: 0, ease: "back.out(2.4)", from: 0 }, opts || {});
    tl.fromTo(el, { scale: o.from, rotation: o.rot - 12, opacity: 0 }, { scale: 1, rotation: o.rot, opacity: 1, duration: o.d, ease: o.ease }, t);
  }

  // Common scene open/close: emerge from blur, exit into blur.
  function blurIn(tl, el, t) {
    tl.fromTo(el, { filter: "blur(28px)" }, { filter: "blur(0px)", duration: 0.45, ease: "power3.out" }, t || 0);
  }
  function blurOut(tl, el, t, d) {
    tl.to(el, { filter: "blur(30px)", duration: d || 0.5, ease: "power2.in" }, t);
  }

  // Floating dust + soft bokeh, drifting at two speeds for depth.
  function dust(tl, dur) {
    const frame = document.querySelector(".frame");
    const leak = document.querySelector(".leak");
    if (!frame || document.querySelector(".dust")) return;
    [0, 1].forEach(function (k) {
      const el = document.createElement("img");
      el.src = "assets/dust_" + k + ".png";
      el.className = "overlay dust";
      el.style.cssText = "width:1920px;height:2400px;mix-blend-mode:screen;opacity:" + (k ? 0.7 : 0.55);
      frame.insertBefore(el, leak);
      tl.fromTo(el, { y: k ? -40 : 0, x: 0 }, { y: k ? -480 : -240, x: k ? 30 : -20, duration: dur, ease: "none" }, 0);
    });
  }

  function finish(id, tl, dur) {
    dust(tl, dur);
    grain(tl, dur);
    leak(tl, dur);
    tl.set({}, {}, dur);
    window.__timelines = window.__timelines || {};
    window.__timelines[id] = tl;
    tl.seek(0);
  }


  // ---- speedometer film helpers ----
  function html(sel, h) { (typeof sel === "string" ? document.querySelector(sel) : sel).insertAdjacentHTML("beforeend", h); }

  // Collage piece: positioned wrapper (animated) > boil wrapper > image.
  function piece(id, src, x, y, w, h, rot, cls) {
    return '<div class="pin ' + (cls === undefined ? "shadow" : cls) + '" id="' + id + '" style="left:' + x + "px;top:" + y + "px;width:" + w + "px;height:" + h + "px;transform:rotate(" + (rot || 0) + 'deg)"><div class="boil"><img src="assets/' + src + '" /></div></div>';
  }

  // Seamless wide background made from mirrored tiles.
  function wide(id, src, n, w, h, top) {
    let o = '<div id="' + id + '" style="position:absolute;left:-400px;top:' + top + 'px">';
    for (let i = 0; i < n; i++) o += '<img src="assets/' + src + '" style="position:absolute;left:' + i * (w - 1) + "px;top:0;width:" + w + "px;height:" + h + "px;transform:scaleX(" + (i % 2 ? -1 : 1) + ')" />';
    return o + "</div>";
  }

  // Seeded cartoon speed lines that cross the frame between t0 and t1 (dir -1 = towards left).
  function streaks(tl, host, o) {
    const r = rng(o.seed || 9), cols = o.cols || ["#f6e9cc", "#261c18", "#de5c22"];
    for (let i = 0; i < o.n; i++) {
      const len = 160 + r() * 420, y = o.y0 + r() * (o.y1 - o.y0), t = o.t0 + r() * (o.t1 - o.t0 - 0.35), d = 0.22 + r() * 0.2;
      const el = document.createElement("div"); el.className = "streak";
      el.style.cssText = "left:0;top:" + y + "px;width:" + len + "px;height:" + (5 + r() * 8) + "px;background:" + cols[Math.floor(r() * cols.length)] + ";opacity:0";
      host.appendChild(el);
      const a = o.dir > 0 ? -len - 60 : 1980, b = o.dir > 0 ? 1980 : -len - 60;
      tl.set(el, { x: a, opacity: 0 }, 0); tl.set(el, { opacity: 0.85 }, t);
      tl.fromTo(el, { x: a }, { x: b, duration: d, ease: "none", immediateRender: false }, t); tl.set(el, { opacity: 0 }, t + d);
    }
  }

  // Tremor on one element (dedicated wrapper only).
  function shake(tl, el, t0, t1, amp, seed) {
    const r = rng(seed || 77);
    for (let t = t0; t < t1; t += 1 / 24) tl.set(el, { x: (r() - 0.5) * 2 * amp, y: (r() - 0.5) * 2 * amp, rotation: (r() - 0.5) * amp * 0.12 }, t);
    tl.set(el, { x: 0, y: 0, rotation: 0 }, t1);
  }

  // ---- collage actors (sizes.js holds every asset's pixel size) ----
  const S = window.SIZES;
  function at(id, src, cx, cy, w, rot, cls, inner) {                       // centre-anchored piece, aspect kept
    const s = S[src], h = (w * s[1]) / s[0];
    return '<div class="pin ' + (cls === undefined ? "shadow" : cls) + '" id="' + id + '" style="left:' + (cx - w / 2) + "px;top:" + (cy - h / 2) + "px;width:" + w + "px;height:" + h + "px;transform:rotate(" + (rot || 0) + 'deg)"><div class="boil"><img src="assets/' + src + '"/></div>' + (inner || "") + "</div>";
  }
  // Clock: a dial (or a building with a dial) plus two paper hands pinned at the dial centre measured in the 3D render.
  const A = window.ANCH;
  function clock(id, src, cx, cy, w, min, rot, cls) {
    const s = S[src + ".png"], h = (w * s[1]) / s[0], a = A[src], r = a[2] * w, H = r * 1.16, W = H * 0.25, x = a[0] * w, y = a[1] * h, hub = r * 0.15;
    const hand = function (k) { return '<div class="' + k + '" style="position:absolute;left:' + (x - W / 2) + "px;top:" + (y - H * 0.8) + "px;width:" + W + "px;height:" + H + "px;transform-origin:50% 80%;transform:rotate(" + min * (k === "hm" ? 6 : 0.5) + 'deg)"><img src="assets/' + (k === "hm" ? "hand_m" : "hand_h") + '.png" style="width:100%;height:100%;display:block"/></div>'; };
    return '<div class="pin ' + (cls === undefined ? "shadow-lg" : cls) + '" id="' + id + '" style="left:' + (cx - w / 2) + "px;top:" + (cy - h / 2) + "px;width:" + w + "px;height:" + h + "px;transform:rotate(" + (rot || 0) + 'deg)"><div class="boil"><img src="assets/' + src + '.png"/>' + hand("hh") + hand("hm") + '<div style="position:absolute;left:' + (x - hub / 2) + "px;top:" + (y - hub / 2) + "px;width:" + hub + "px;height:" + hub + 'px;border-radius:50%;background:#de5c22;box-shadow:0 0 0 ' + hub * 0.12 + 'px #f6e9cc"></div></div></div>';
  }
  function face(src, cx, cy, w) { const s = S[src + ".png"], h = (w * s[1]) / s[0], a = A[src]; return [cx - w / 2 + a[0] * w, cy - h / 2 + a[1] * h, a[2] * w]; }   // dial centre + radius in world px
  function time(tl, id, a, b, t, d, ease) {
    tl.fromTo(id + " .hm", { rotation: a * 6 }, { rotation: b * 6, duration: d, ease: ease || "power2.inOut", immediateRender: false }, t); tl.fromTo(id + " .hh", { rotation: a * 0.5 }, { rotation: b * 0.5, duration: d, ease: ease || "power2.inOut", immediateRender: false }, t);
  }
  function tick(tl, id, a, t0, n, step) { for (let i = 0; i < n; i++) time(tl, id, a + i, a + i + 1, t0 + i * (step || 0.5), 0.16, "back.out(3)"); }   // one minute per beat
  function glow(id, x, y, w, op) { return '<div id="' + id + '" style="position:absolute;left:' + (x - w / 2) + "px;top:" + (y - w / 2) + "px;width:" + w + "px;height:" + w + "px;mix-blend-mode:screen;opacity:" + (op || 0) + ';background:radial-gradient(circle,rgba(255,196,96,.95) 0%,rgba(255,150,50,.42) 26%,rgba(255,120,30,0) 68%)"></div>'; }
  function stars(host, n, h, seed) { const r = rng(seed); for (let i = 0; i < n; i++) html(host, '<div style="position:absolute;left:' + (r() * 2300 - 190) + "px;top:" + (r() * h - 100) + "px;width:" + (3 + r() * 6) + "px;height:" + (3 + r() * 6) + 'px;border-radius:50%;background:#f6e9cc;opacity:.7"></div>'); }
  // Cut-paper smoke: puffs swell from (x,y), drift by (dx,dy), then shrink away.
  function smoke(tl, host, o) {
    const r = rng(o.seed || 3);
    for (let i = 0; i < o.n; i++) {
      const a = r() * 6.283, id = "sm" + (o.seed || 3) + "_" + i, w = o.size * (0.6 + r() * 0.7), t = o.t + (o.spread || 0) * (i / o.n), px = o.path ? o.path(i / o.n) : [o.x, o.y];
      html(host, at(id, "puff_" + (i % 3) + ".png", px[0], px[1], w, r() * 360, "smk"));
      const d = o.reach * (0.5 + r() * 0.6);
      tl.fromTo("#" + id, { scale: 0, x: 0, y: 0 }, { scale: 1, x: Math.cos(a) * d + (o.dx || 0), y: Math.sin(a) * d * 0.6 + (o.dy || 0), duration: o.full ? 0.02 : 0.45, ease: "power3.out" }, t);
      tl.to("#" + id, { scale: 0, y: "-=60", rotation: "+=50", duration: o.fade || 0.7, ease: "power2.in" }, t + (o.hold || 0.5) + r() * 0.3);
    }
  }
  function burst(tl, host, x, y, w, t, seed) {
    ["burst_k.png", "burst_o.png", "burst_i.png"].forEach(function (s, i) {
      const id = "bu" + (seed || 0) + "_" + i; html(host, at(id, s, x, y, w * [1, 0.86, 0.5][i], i * 20, "shadow"));
      tl.fromTo("#" + id, { scale: 0, rotation: -30 }, { scale: 1, rotation: i * 14, duration: 0.22, ease: "back.out(2)" }, t + i * 0.04);
      tl.to("#" + id, { scale: 0, rotation: 60, duration: 0.3, ease: "power2.in" }, t + 0.5 + (2 - i) * 0.05);
    });
  }
  // Discrete paper counter.
  function roll(tl, el, a, b, t, d, suf) {
    const n = Math.round(d * 30); for (let i = 0; i <= n; i++) { const u = i / n; tl.set(el, { textContent: Math.round(a + (b - a) * (1 - Math.pow(1 - u, 2.2))) + (suf || "") }, t + (i * d) / n); }
  }
  // Sideways strip of torn scenery (water, land, mountains).
  function strip(id, src, x, y, h) {                                      // second copy is mirrored, so the join is seamless
    const s = S[src], w = (h * s[0]) / s[1], im = '<img src="assets/' + src + '" style="position:absolute;top:0;width:' + w + "px;height:" + h + "px;left:";
    return '<div class="pin strip" id="' + id + '" style="left:' + x + "px;top:" + y + "px;width:" + 2 * w + "px;height:" + h + 'px">' + im + '0"/>' + im + (w - 2) + 'px;transform:scaleX(-1)"/></div>';
  }
  function back(src, x, y, w) { return '<img class="pin" id="bg" src="assets/' + src + '" style="left:' + (x || -340) + "px;top:" + (y || -310) + "px;width:" + (w || 2600) + 'px"/>'; }
  function text(id, cls, x, y, size, rot, str) { return '<div class="tag ' + cls + '" id="' + id + '" style="left:' + x + "px;top:" + y + "px;font-size:" + size + "px;transform:rotate(" + (rot || 0) + 'deg)">' + str + "</div>"; }
  // Paper label: stamp in with rotation, optional exit.
  function tag(tl, el, t, rot, out) {
    tl.fromTo(el, { scale: 0, rotation: rot - 10, opacity: 0 }, { scale: 1, rotation: rot, opacity: 1, duration: 0.3, ease: "back.out(2.6)" }, t);
    if (out) tl.to(el, { scale: 0, opacity: 0, duration: 0.18, ease: "power2.in" }, out);
  }

  return { rng, boil, grain, leak, draw, cam, pop, blurIn, blurOut, finish, html, piece, wide, streaks, shake, at, clock, face, time, tick, glow, stars, smoke, burst, roll, strip, back, text, tag };
})();
