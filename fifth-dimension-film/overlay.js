import { clamp } from './lib.js';
let SUBS = [];
export async function loadSubs() { SUBS = await (await fetch('subs.json')).json(); }
const $ = (id) => document.getElementById(id);
const op = (t, a, b, f = 0.3) => clamp(Math.min((t - a) / f, (b - t) / f));
const TITLES = [[0.5, 3.5, 'CAN WE SEE THE<br><span class="c">5TH DIMENSION?</span>'], [30.2, 32.7, 'KALUZA–KLEIN<br><span class="c">THEORY</span>']];
const LABELS = [
  [10.05, 11.5, '0D — POINT', 'NO LENGTH · NO WIDTH · NO HEIGHT'],
  [11.5, 13.5, '1D — LENGTH', 'ONE COORDINATE: x'],
  [13.5, 16.0, '2D — LENGTH + WIDTH', 'TWO COORDINATES: x, y'],
  [16.0, 18.5, '3D — LENGTH + WIDTH + HEIGHT', 'THREE COORDINATES: x, y, z'],
  [20.25, 21.75, 'SPACE + TIME', 'ONE OBJECT · SUCCESSIVE MOMENTS'],
  [25.2, 28.2, '4D — SPACETIME', 'SIMPLIFIED VISUALIZATION OF CURVATURE'],
  [32.9, 34.9, 'COMPACTIFICATION', 'THEORETICAL PROPOSAL · NOT OBSERVED'],
  [35.2, 38.0, 'HYPOTHETICAL EXTRA<br>SPATIAL DIRECTION', 'A TINY CLOSED LOOP AT EVERY POINT'],
  [40.15, 42.0, 'FROM FAR AWAY', 'A CABLE LOOKS ONE-DIMENSIONAL'],
  [44.9, 47.5, 'AN EXTRA DIRECTION', 'ANALOGY — NOT A REAL 5TH DIMENSION'],
  [50.3, 52.85, 'SEARCHING FOR EVIDENCE', 'HIGH-ENERGY PARTICLE COLLISIONS'],
  [53.3, 55.3, 'SEARCHING FOR EVIDENCE', 'PRECISION TESTS OF GRAVITY'],
];
let last = {};
function setHTML(el, key, html) { if (last[key] !== html) { el.innerHTML = html; last[key] = html; } }
export function overlay(t) {
  let tt = TITLES.find((x) => t >= x[0] && t <= x[1]);
  const T = $('title');
  if (tt) { const o = op(t, tt[0], tt[1], 0.45); setHTML(T, 't', tt[2]); T.style.opacity = o; T.style.transform = `translateY(${(1 - o) * 16}px)`; T.style.letterSpacing = `${1 + (1 - o) * 6}px`; }
  else T.style.opacity = 0;
  const lb = LABELS.find((x) => t >= x[0] && t <= x[1]); const Lb = $('label');
  if (lb) { const o = op(t, lb[0], lb[1], 0.25); setHTML(Lb, 'l', `<div class="k">${lb[2]}</div><div class="s">${lb[3]}</div>`); Lb.style.opacity = o; Lb.style.transform = `translateY(${(1 - o) * -12}px)`; }
  else Lb.style.opacity = 0;
  const s = SUBS.find((x) => t >= x.s && t <= x.e); const S = $('sub');
  if (s) { const o = op(t, s.s, s.e, 0.12); setHTML(S, 's', s.w.map(([w, h]) => h ? `<span class="h">${w}</span>` : w).join(' ')); S.style.opacity = o; S.style.transform = `translateY(${(1 - o) * 10}px)`; }
  else S.style.opacity = 0;
  const E = $('end'); const eo = op(t, 58.0, 60.4, 0.6);
  setHTML(E, 'e', 'NO CONFIRMED<br>EVIDENCE — <span class="c">YET</span>'); E.style.opacity = t > 58 ? eo : 0;
}
