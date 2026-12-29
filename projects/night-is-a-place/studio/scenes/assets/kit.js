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
    return Object.assign({ x: 540 - px * s, y: 960 - py * s, scale: s }, extra || {});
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
      el.style.cssText = "height:2400px;mix-blend-mode:screen;opacity:" + (k ? 0.7 : 0.55);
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
    const r = rng(o.seed || 9), cols = o.cols || ["#fff6e0", "#1d1670", "#ff3f66"];
    for (let i = 0; i < o.n; i++) {
      const len = 160 + r() * 420, y = o.y0 + r() * (o.y1 - o.y0), t = o.t0 + r() * (o.t1 - o.t0 - 0.35), d = 0.22 + r() * 0.2;
      const el = document.createElement("div"); el.className = "streak";
      el.style.cssText = "left:0;top:" + y + "px;width:" + len + "px;height:" + (5 + r() * 8) + "px;background:" + cols[Math.floor(r() * cols.length)] + ";opacity:0";
      host.appendChild(el);
      const a = o.dir > 0 ? -len - 60 : 1140, b = o.dir > 0 ? 1140 : -len - 60;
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

  function hud(unit) {
    html(".grade", '<div id="hud"><img class="dial" src="assets/gauge.png"/><div class="needle"></div><div class="hub"></div><div class="strip"><span class="num">0</span><span class="unit">' + (unit || "km/h") + '</span></div><div class="tag cream sm sub"></div></div>');
    gsap.set("#hud .sub", { xPercent: -50, scale: 0 }); gsap.set("#hud .needle", { rotation: -90 });
  }
  // Roll the odometer from a to b (geometric when both > 0) as discrete frame-accurate steps.
  function count(tl, a, b, t, d, prefix) {
    const n = Math.max(2, Math.round(d * 30)), el = "#hud .num";
    for (let i = 0; i <= n; i++) {
      const u = i / n, e = 1 - Math.pow(1 - u, 3), v = i === n ? b : a > 0 ? a * Math.pow(b / a, e) : a + (b - a) * e;
      tl.set(el, { textContent: (i === n && prefix ? prefix : "") + fmt(v) }, t + (i * d) / n);
    }
  }
  function needle(tl, a, t, d, ease) { tl.to("#hud .needle", { rotation: a, duration: d, ease: ease || "back.out(1.6)" }, t); }
  function quiver(tl, a, t0, t1, amp, seed) {
    const r = rng(seed || 5); for (let t = t0; t < t1; t += 1 / 20) tl.set("#hud .needle", { rotation: a + (r() - 0.5) * 2 * amp }, t);
  }
  function sub(tl, text, t) { tl.set("#hud .sub", { textContent: text }, t); tl.fromTo("#hud .sub", { scale: 0 }, { scale: 1, duration: 0.3, ease: "back.out(2.5)", immediateRender: false }, t); }
  // Paper label: stamp in with rotation, optional exit.
  function tag(tl, el, t, rot, out) {
    tl.fromTo(el, { scale: 0, rotation: rot - 10, opacity: 0 }, { scale: 1, rotation: rot, opacity: 1, duration: 0.3, ease: "back.out(2.6)" }, t);
    if (out) tl.to(el, { scale: 0, opacity: 0, duration: 0.18, ease: "power2.in" }, out);
  }


  // ---- night film helpers ----
  const S = window.SIZES;
  function fmt(v) { return Math.round(v).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ","); }
  function at(id, src, cx, cy, w, rot, cls, inner) {                       // centre-anchored piece, aspect kept
    const s = S[src], h = (w * s[1]) / s[0];
    return '<div class="pin ' + (cls === undefined ? "shadow" : cls) + '" id="' + id + '" style="left:' + (cx - w / 2) + "px;top:" + (cy - h / 2) + "px;width:" + w + "px;height:" + h + "px;transform:rotate(" + (rot || 0) + 'deg)"><div class="boil"><img src="assets/' + src + '"/></div>' + (inner || "") + "</div>";
  }
  function box(id, inner, st) { return '<div id="' + id + '" class="pin" style="left:0;top:0;width:1080px;height:1920px;' + (st || "") + '">' + inner + "</div>"; }
  function sky(id, src) { return '<div id="' + id + '" class="pin" style="left:-210px;top:-340px;width:1500px;height:2600px"><img src="assets/' + src + '"/></div>'; }
  function under(h) { document.querySelector("#cam").insertAdjacentHTML("beforebegin", h); }
  function band(id, src, x, y, w, cls) { const s = S[src]; return '<div class="pin ' + (cls === undefined ? "shadow-lg" : cls) + '" id="' + id + '" style="left:' + x + "px;top:" + y + "px;width:" + w + "px;height:" + (w * s[1]) / s[0] + 'px"><img src="assets/' + src + '"/></div>'; }
  function text(id, cls, y, size, str, x) { return '<div class="tag ' + cls + '" id="' + id + '" style="left:' + (x || 540) + "px;top:" + y + "px;font-size:" + size + 'px" data-c="1">' + str + "</div>"; }
  function centre() { document.querySelectorAll("[data-c]").forEach(function (e) { gsap.set(e, { xPercent: -50 }); }); }
  function stars(host, n, x, y, w, h, seed) { const r = rng(seed); let o = ""; for (let i = 0; i < n; i++) { const d = 4 + r() * 9; o += '<div style="position:absolute;left:' + (x + r() * w) + "px;top:" + (y + r() * h) + "px;width:" + d + "px;height:" + d + 'px;border-radius:50%;background:#fff3d6;opacity:' + (0.45 + r() * 0.5) + '"></div>'; } html(host, o); }
  function halo(id, cx, cy, d, col) { return '<div class="pin" id="' + id + '" style="left:' + (cx - d / 2) + "px;top:" + (cy - d / 2) + "px;width:" + d + "px;height:" + d + "px;border-radius:50%;background:radial-gradient(circle," + col + ' 0%,rgba(0,0,0,0) 68%)"></div>'; }
  // Half-disc of night laid over a globe of diameter d; rot 0 = night on the lower half.
  function dark(id, cx, cy, d, rot) { return '<div class="pin" id="' + id + '" style="left:' + (cx - d / 2) + "px;top:" + (cy - d / 2) + "px;width:" + d + "px;height:" + d + "px;transform:rotate(" + (rot || 0) + 'deg)"><div style="position:absolute;left:0;top:50%;width:100%;height:50%;border-radius:0 0 ' + d + "px " + d + 'px;background:rgba(14,8,58,.84)"></div><div style="position:absolute;left:0;top:calc(50% - 5px);width:100%;height:10px;border-radius:5px;background:#ff3f66"></div></div>'; }
  function roll(tl, el, a, b, t, d, p) { const n = Math.round(d * 30); for (let i = 0; i <= n; i++) { const u = i / n; tl.set(el, { textContent: fmt(a + (b - a) * (1 - Math.pow(1 - u, p || 2.2))) }, t + (i * d) / n); } }
  function hop(tl, el, t0, t1, amp, step) { let i = 0; for (let t = t0; t < t1; t += step || 0.16) { tl.to(el, { y: i % 2 ? 0 : -amp, rotation: i % 2 ? 2 : -2, duration: step || 0.16, ease: "sine.inOut" }, t); i++; } }
  function bed(id, cx, cy, w, rot) { return at(id, "bed.png", cx, cy, w, rot || 0, "shadow-lg"); }

  return { rng, boil, grain, leak, draw, cam, pop, blurIn, blurOut, finish, html, piece, wide, streaks, shake, hud, count, needle, quiver, sub, tag, at, box, sky, under, band, text, centre, stars, halo, dark, roll, hop, bed };
})();
