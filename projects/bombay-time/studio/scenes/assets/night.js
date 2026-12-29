// The university tower square at night; shared by scenes 4 and 5.
K.tower = function (host, min) {
  const T = [960, 505, 262], f = K.face("tower", ...T), lx = [560, 1360];
  K.html(host, K.back("bg_ink.jpg") + '<div class="st" style="position:absolute;left:0;top:0"></div>' + K.at("mn", "moon.png", 1560, 210, 210, 0, "shadow-lg") + K.strip("hz", "land_c.png", -900, 690, 420) + K.at("pa", "palm.png", 250, 650, 420, 0, "shadow") + K.at("pb", "palm.png", 1700, 630, 460, 0, "shadow") + K.clock("tw", "tower", ...T, min) + K.strip("gr", "land_a.png", -500, 850, 460) +
    lx.map(function (x, i) { return K.at("lp" + i, "lamp.png", x, 640, 122, 0, "shadow"); }).join("") + '<div id="dark" style="position:absolute;left:-800px;top:-800px;width:3600px;height:2800px;background:#181224;mix-blend-mode:multiply;opacity:.45"></div>' + lx.map(function (x, i) { return K.glow("gl" + i, x, 440, 620); }).join("") + K.glow("gt", f[0], f[1], 520) + K.glow("ga", 960, 560, 2300));
  K.stars(host + " .st", 60, 700, 41); return f;
};
K.lamps = function (tl, ts, on) { ["#gl0", "#gl1", "#gt"].forEach(function (g, i) { const t = ts[i]; [on ? 1 : 0, on ? 0.3 : 0.8, on ? 1 : 0].forEach(function (v, k) { tl.set(g, { opacity: v * (i === 2 ? 0.5 : 0.95) }, t + k * 0.07); }); }); tl.to("#ga", { opacity: on ? 0.42 : 0, duration: 0.3 }, ts[0]); tl.to("#dark", { opacity: on ? 0.12 : 0.7, duration: 0.3 }, ts[0]); };
