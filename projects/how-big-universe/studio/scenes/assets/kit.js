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
    tl.set(el, { strokeDasharray: len + 2, strokeDashoffset: len + 2, opacity: 0 }, 0);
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

  return { rng, boil, grain, leak, draw, cam, pop, blurIn, blurOut, finish };
})();
