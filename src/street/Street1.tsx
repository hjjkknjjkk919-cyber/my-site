// @ts-nocheck
// «Асфальт», серия 1 «Восемь минут» — 9:16, 30 fps. Действия привязаны к словам озвучки (vo.json).
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import VO from "./vo.json";
import * as A from "./art";

const FPS = 30;
export const ST1_FRAMES = Math.ceil(VO.total * FPS);

// ---------- время ----------
const ln = (i) => VO.lines[i];
const S = (i) => ln(i).start;
const E = (i) => ln(i).start + ln(i).dur;
const W = (i, sub) => {
  const w = ln(i).words.find((x) => x.w.toLowerCase().replace(/[^а-яёa-z0-9]/g, "").startsWith(sub));
  return S(i) + (w ? w.s : 0);
};
const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const rp = (t, a, b) => cl((t - a) / (b - a));
const ez = (x) => (x < 0.5 ? 2 * x * x : 1 - Math.pow(-2 * x + 2, 2) / 2);
const mixv = (a, b, k) => a + (b - a) * k;
const hash = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const talk = (t, i) => { const k = Math.floor((t - S(i)) * FPS); const e = ln(i).env; return k >= 0 && k < e.length ? e[k] : 0; };
const blink = (t, off = 0) => (((t + off) % 3.4) < 0.1 ? 1 : 0);
const pw = (t, keys) => { // кусочно-линейная интерполяция [[t,v],...]
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) return mixv(keys[i - 1][1], keys[i][1], rp(t, keys[i - 1][0], keys[i][0]));
  return keys[keys.length - 1][1];
};

// ---------- статичные фоны (считаются один раз) ----------
const BG = {
  garagesClean: A.bgGarages(false, false), garages: A.bgGarages(false, true), garagesFire: A.bgGarages(true, true),
  stop: A.bgStop(), street: A.bgStreet(false), streetEmpty: A.bgStreet(true), gym: A.bgGym(),
};

// ---------- лица ----------
const mouthTalk = (m, y = -772) => `<ellipse cx="0" cy="${y}" rx="${15 + m * 3}" ry="${2.5 + m * 11}" fill="#3a1d16"/>`;
const mouthFlat = `<path d="M-14 -772 L14 -774" stroke="#5a3428" stroke-width="5" stroke-linecap="round"/>`;
const mouthO = `<ellipse cx="0" cy="-770" rx="9" ry="11" fill="#3a1d16"/>`;
const whistleMouth = `<rect x="-6" y="-786" width="64" height="24" rx="11" fill="#b9bcc2"/><circle cx="48" cy="-774" r="15" fill="#9a9da4"/><rect x="-8" y="-780" width="10" height="12" fill="#7a7d84"/>`;
const sweat = `<path d="M62 -842 q8 14 0 20 q-8 -6 0 -20z" fill="#bfe0ef" opacity=".85"/>`;

const egorFace = (t, o = {}) => ({
  lid: blink(t) ? 1 : (o.fear ? 0.08 : 0.42), look: o.look ?? 3, pupil: o.fear ? 4 : 6, eyeH: o.fear ? 12 : 10,
  brow: o.fear ? [8, 8] : [3, -2], mouth: o.mouth || mouthFlat, extra: o.sweat ? sweat : "",
});
const egorPocket = (x, y, sc, t, o = {}) => A.egor(x, { y, scale: sc, headTilt: o.tilt || 0, head: egorFace(t, o), legs: o.legs, lift: o.lift });
const egorRun = (x, y, sc, t, ph, o = {}) => {
  const s = Math.sin(ph), arms = (k) => [-12 + 14 * k, -30 - 25 * Math.abs(k)];
  return A.egor(x, {
    y, scale: sc, lift: [Math.max(0, s) * 46, Math.max(0, -s) * 46], legs: [3, Math.max(0, s) * 10, 3, Math.max(0, -s) * 10],
    armL: arms(s), armR: arms(-s), armOpt: () => ({ hand: "fist", skin: A.C.skin }), pockets: [],
    head: egorFace(t, { fear: true, ...o }), headTilt: s * 3,
  });
};
const palychFace = (t, m = 0, o = {}) => ({
  lid: blink(t, 1.3) ? 1 : 0.5, look: o.look ?? -2, brow: o.brow || [-4, -2],
  mouth: m > 0.05 ? mouthTalk(m) : `<path d="M-18 -772 q18 -4 36 0" stroke="#5a3428" stroke-width="5" fill="none" stroke-linecap="round"/>`,
});

// ---------- силуэты толпы ----------
const fig = (x, y, k, rim = 1, hat = 0, op = 1) => `<g transform="translate(${x} ${y}) scale(${k})" opacity="${op}">
  <path d="M-22 0 L-18 -60 L-28 -110 Q0 -118 28 -110 L18 -60 L22 0z" fill="#0b0c0f"/><circle cy="-128" r="18" fill="#0b0c0f"/>
  ${hat ? `<path d="M-16 -140 Q0 -172 18 -142z" fill="#0b0c0f"/>` : `<ellipse cy="-142" rx="32" ry="9" fill="#0b0c0f"/>`}
  <path d="M${rim * 27} -110 L${rim * 18} -60 L${rim * 22} 0" stroke="#e8a24a" stroke-width="2.5" fill="none" opacity=".6"/>
  <path d="M${rim * 17} -140 a18 18 0 0 1 ${rim * 1} 22" stroke="#e8a24a" stroke-width="2.5" fill="none" opacity=".6"/></g>`;
const GROUP = (side, n = 9) => [...Array(n)].map((_, i) => ({
  x: side < 0 ? 40 + hash(i * 3 + 1) * 340 : 700 + hash(i * 5 + 2) * 340,
  y: 1330 + hash(i * 7 + 3) * 260, k: 2.4 + hash(i * 11 + 4) * 1.2, hat: hash(i * 13) < 0.4 ? 1 : 0, ph: hash(i * 17) * 6,
}));
const LEFT = GROUP(-1), RIGHT = GROUP(1);
const crowdDraw = (t, o = {}) => {
  const all = [...LEFT.map((f) => ({ ...f, s: -1 })), ...RIGHT.map((f) => ({ ...f, s: 1 }))].sort((a, b) => a.y - b.y);
  return all.map((f) => {
    const bob = o.freeze ? 0 : Math.abs(Math.sin(t * 7 + f.ph)) * 10;
    const dx = (o.dx || 0) * f.s, sc = o.k ?? 1;
    const x = 540 + (f.x - 540) * (o.spread ?? 1) + dx;
    const y = mixv(1000, f.y, sc) - bob;
    return fig(x, y, f.k * mixv(0.35, 1, sc), -f.s, f.hat, o.op ?? 1);
  }).join("");
};

// ---------- трамвай ----------
const tram = (x, glow = 1) => `<g transform="translate(${x} 260)">
  <path d="M60 760 Q60 700 140 700 L1060 700 Q1140 700 1140 760 L1140 1260 L60 1260z" fill="#b5a689"/>
  <rect x="60" y="1040" width="1080" height="220" fill="#7a3328"/><rect x="60" y="1030" width="1080" height="14" fill="#d8cbb0"/>
  ${[0, 1, 2, 3, 4, 5].map((i) => `<rect x="${110 + i * 165}" y="760" width="140" height="230" rx="10" fill="#f0c070" opacity="${0.75 + 0.25 * glow}"/>`).join("")}
  <path d="M520 700 L600 600 L680 700 M560 640 L640 640" stroke="#222" stroke-width="7" fill="none"/>
  <text x="1000" y="1150" font-size="70" font-family="DejaVu Sans, sans-serif" font-weight="700" fill="#e9dcc0">3</text>
  ${[200, 360, 840, 1000].map((cx) => `<circle cx="${cx}" cy="1270" r="38" fill="#141416"/>`).join("")}
  <circle cx="1120" cy="1180" r="22" fill="#fff4c8"/><circle cx="1120" cy="1180" r="200" fill="url(#glow)"/></g>`;

const chalkText = (txt, x, y, size, reveal, rot = 0) => {
  const id = `ch${Math.round(x)}${Math.round(y)}`;
  return `<defs><clipPath id="${id}"><rect x="${x - 10}" y="${y - size}" width="${(txt.length * size * 0.62 + 20) * reveal}" height="${size * 1.3}"/></clipPath></defs>
  <g clip-path="url(#${id})" filter="url(#chalk)"><text x="${x}" y="${y}" font-size="${size}" font-family="DejaVu Sans, sans-serif" font-weight="700" fill="#e6e1d3" opacity=".9" transform="rotate(${rot} ${x} ${y})">${txt}</text></g>`;
};
const smoke = (t, x, y, col = "#4a4644") => [...Array(7)].map((_, i) => {
  const p = ((t * 0.12 + i / 7) % 1);
  return `<ellipse cx="${x + Math.sin(p * 5 + i) * 40 + p * 120}" cy="${y - p * 700}" rx="${60 + p * 160}" ry="${40 + p * 70}" fill="${col}" opacity="${0.5 * (1 - p)}" filter="url(#blur8)"/>`;
}).join("");

// ---------- сцены: [начало, рисовалка(t, lt), камера(t, lt) → [z, fx, fy], мерцание] ----------
const SCENES = [
  { at: 0, flick: 0.15, draw: (t) => BG.street + crowdDraw(t, { k: 0.55 + 0.2 * rp(t, 0, 3) }),
    cam: (t) => [1 + 0.12 * ez(rp(t, 0, 3.6)), 540, 1100] },
  { at: S(1), flick: 0.08, draw: (t) => {
      const up = ez(rp(t, W(1, "передай") - 0.2, W(1, "передай") + 0.25));
      return BG.garagesClean + A.shmel(220, { y: 1540, scale: 1, armR: [mixv(-12, -58, up), mixv(-5, -42, up)],
        head: { lid: blink(t, 0.7) ? 1 : 0.45, look: 6 } }) +
        egorPocket(800, 1560, 0.95, t, { look: -5, tilt: -6 * Math.sin(Math.PI * rp(t, W(1, "передал"), W(1, "передал") + 0.5)) });
    }, cam: (t) => { const k = ez(rp(t, W(1, "отказывать") - 0.3, W(1, "отказывать") + 0.6)); return [mixv(1.08, 1.75, k), mixv(520, 800, k), mixv(1080, 820, k)]; } },
  { at: S(2), flick: 0.08, draw: (t, lt) => {
      const x = mixv(-120, 620, ez(rp(lt, 0, 2.2))), s = Math.sin(lt * 14);
      return BG.garagesClean + A.temka(x, { y: 1600, lift: [Math.max(0, s) * 40, Math.max(0, -s) * 40], armL: [-120, -35], armR: [-15 + 15 * s, -25],
        head: { lid: blink(t) ? 1 : 0.12, look: 4 } }) + egorPocket(960, 1560, 0.95, t, { look: -6 });
    }, cam: (t, lt) => [1.12, mixv(420, 620, lt / 3), 1100] },
  { at: S(3), flick: 0.45, draw: (t, lt) => {
      const look = t < W(3, "никого") ? 3 : t < W(3, "весь") ? (Math.sin(lt * 2.4) > 0 ? -5 : 5) : t < W(3, "шмеля") ? 0 : -6;
      const px = -150 + ((lt * 260) % 1400);
      return BG.stop + `<path d="M${px} ${1560 + Math.sin(lt * 5) * 30} q30 -18 60 0 q-30 14 -60 0z" fill="#cfc8b6" opacity=".55" transform="rotate(${lt * 90} ${px + 30} 1560)"/>` +
        egorPocket(540, 1500, 0.9, t, { look, fear: t > W(3, "шмеля") });
    }, cam: (t, lt) => [mixv(1.35, 1.0, ez(rp(lt, 0, 6))), 540, 1050] },
  { at: S(4), flick: 0.12, draw: (t, lt) => {
      const k = ez(rp(lt, 0, 2.4)), st = Math.sin(lt * 9);
      return BG.gym + A.palych(540 + 30 * Math.sin(lt * 4.5) * (1 - k), { y: mixv(1270, 1560, k), scale: mixv(0.45, 0.95, k), lift: [Math.max(0, st) * 18 * (1 - k), Math.max(0, -st) * 18 * (1 - k)], head: palychFace(t) });
    }, cam: () => [1.05, 540, 1150] },
  { at: S(5), flick: 0.1, draw: (t) => BG.gym + A.palych(540, { y: 2350, scale: 1.65, head: palychFace(t, talk(t, 5), { look: 0, brow: [-6, -6] }) }),
    cam: (t, lt) => [1 + 0.05 * lt / 4, 540, 960] },
  { at: S(6), flick: 0.1, draw: (t) => {
      const rv = rp(t, W(6, "пять"), W(6, "восемь") + 0.4), wr = rv > 0 && rv < 1 ? Math.sin(t * 30) * 4 : 0;
      return BG.garagesClean + chalkText("17:08", 470, 1060, 96, rv) +
        A.palych(860, { y: 1560, scale: 1, armL: [-72 + wr, -38], armOpt: (s) => s === "L" ? { hand: "fist", item: (x, y) => `<rect x="${x - 5}" y="${y + 18}" width="10" height="24" rx="3" fill="#eeeae0"/>` } : {},
          head: palychFace(t, talk(t, 6), { look: -6 }) }) +
        egorPocket(220, 1600, 0.95, t, { look: 6, fear: t > W(6, "держи") });
    }, cam: (t) => { const k = ez(rp(t, W(6, "держи") - 0.2, W(6, "держи") + 0.6)); return [mixv(1.05, 1.5, k), mixv(540, 330, k), mixv(1100, 880, k)]; } },
  { at: S(7), flick: 0.2, draw: (t, lt) => {
      const slip = W(7, "льду"), up = W(7, "минута");
      const fall = ez(rp(t, slip, slip + 0.3)) * (1 - ez(rp(t, up + 0.2, up + 1.2)));
      const run = t < slip ? 1 : 0, sc = mixv(0.55, 1.05, rp(lt, 0, slip - S(7) + 0.3));
      const body = run ? egorRun(540, 1560, sc, t, lt * 13) : egorPocket(540, 1560, sc, t, { fear: true, mouth: mouthO });
      return BG.street + `<g transform="rotate(${fall * 78} 540 1560)">${body}</g>` +
        (run ? [...Array(8)].map((_, i) => `<line x1="${100 + i * 120}" y1="${(lt * 1400 + i * 260) % 1920}" x2="${100 + i * 120}" y2="${(lt * 1400 + i * 260) % 1920 + 90}" stroke="#cfc8b6" stroke-width="3" opacity=".25"/>`).join("") : "");
    }, cam: (t) => { const s = W(7, "льду"); const sh = rp(t, s, s + 0.5) > 0 && rp(t, s, s + 0.5) < 1 ? 1 : 0; return [1.08, 540 + sh * (hash(t * 99) - 0.5) * 40, 1150 + sh * (hash(t * 77) - 0.5) * 40]; } },
  { at: S(8), flick: 0.6, draw: (t, lt) => BG.street + `<rect width="1080" height="1920" fill="#000" opacity=".45"/>` +
      crowdDraw(t, { k: mixv(0.3, 0.95, ez(rp(lt, 0, 3.2))), spread: 0.8 }) + egorPocket(540, 1780, 1.05, t, { fear: true, look: 0, sweat: true }),
    cam: (t, lt) => [1.05, 540 + Math.sin(lt * 14) * 4, 1150 + Math.abs(Math.sin(lt * 7)) * 8] },
  { at: S(9), flick: 0.25, draw: (t, lt) => {
      const sv = W(9, "врассыпную");
      if (t < sv) {
        const w = W(9, "свистнул"), on = t > w;
        const rings = on ? [0, 1, 2].map((i) => { const p = ((t - w) * 1.4 + i / 3) % 1; return `<circle cx="640" cy="760" r="${40 + p * 520}" fill="none" stroke="#e6e1d3" stroke-width="${8 * (1 - p)}" opacity="${1 - p}"/>`; }).join("") : "";
        return BG.street + `<rect width="1080" height="1920" fill="#000" opacity=".35"/>` + egorPocket(540, 2600, 2.3, t, { fear: !on, look: 0, mouth: on ? whistleMouth : mouthFlat }) + rings;
      }
      return BG.street + crowdDraw(t, { k: 0.95, dx: 700 * ez(rp(t, sv, sv + 0.9)), spread: 0.8 });
    }, cam: (t) => (t < W(9, "врассыпную") ? [1, 540, 960] : [1.05, 540, 1150]) },
  { at: S(10), flick: 0.25, draw: (t) => {
      const back = ez(rp(t, S(11) + 0.2, S(11) + 1.6));
      return BG.street + crowdDraw(t, { k: 0.95, dx: mixv(700, 120, back), spread: 0.8, freeze: back < 0.05 });
    }, cam: (t) => [1.05 + 0.1 * rp(t, S(11), E(11)), 540, 1150] },
  { at: S(12), flick: 0.15, draw: (t) => {
      const dr = W(12, "асфальт"), d = rp(t, dr, dr + 0.18), boom = rp(t, dr + 0.18, dr + 1.2);
      const gy = mixv(0, 120, d * d);
      const g = d > 0 ? `<g transform="translate(${75 * d} ${gy})">${A.gira(565, 1320)}</g>` : "";
      return BG.street + crowdDraw(t, { k: 0.95, dx: 60, spread: 0.85, freeze: t > dr }) +
        A.palych(520, { y: 1560, scale: 1.0, armR: [-5, 4], armOpt: (s) => s === "R" ? { hand: d > 0 ? "open" : "grip", item: d > 0 ? () => "" : A.gira } : {}, head: palychFace(t, 0, { look: 0, brow: [-7, -7] }) }) +
        (d > 0 && d < 1 ? g : "") + (d >= 1 ? A.gira(640, 1440) : "") +
        (boom > 0 && boom < 1 ? `<ellipse cx="640" cy="1570" rx="${80 + boom * 420}" ry="${20 + boom * 60}" fill="none" stroke="#cfc8b6" stroke-width="${10 * (1 - boom)}" opacity="${1 - boom}"/>` : "");
    }, cam: (t) => { const dr = W(12, "асфальт"); const sh = t > dr + 0.18 && t < dr + 0.5; const k = ez(rp(t, dr + 0.3, E(12))); return [mixv(1.05, 1.35, k), 540 + (sh ? (hash(t * 91) - 0.5) * 50 : 0), mixv(1150, 1350, k) + (sh ? (hash(t * 53) - 0.5) * 50 : 0)]; } },
  { at: S(13), flick: 0.1, draw: (t) => {
      const tw = W(13, "трамвай"), k = ez(rp(t, tw - 0.15, tw + 0.7));
      const fl = t > W(13, "свет") ? 0.35 * Math.abs(Math.sin(t * 9)) : 0;
      return BG.street + crowdDraw(t, { k: 0.95, dx: 60, spread: 0.85, freeze: true }) + tram(mixv(1200, -60, k), 1) +
        `<rect width="1080" height="1920" fill="#ffe2a8" opacity="${fl}"/>`;
    }, cam: (t) => { const tw = W(13, "трамвай"); return [1.05, 540 + (t > tw && t < tw + 0.6 ? (hash(t * 41) - 0.5) * 24 : 0), 1150]; } },
  { at: S(14), flick: 0.12, draw: (t) => {
      if (t < W(14, "над") - 0.1) return BG.streetEmpty;
      return BG.garagesFire + smoke(t, 600, 860, "#5a3a2a") + `<rect width="1080" height="1100" fill="#c8602a" opacity="${0.08 + 0.06 * Math.sin(t * 11) * Math.sin(t * 7)}"/>`;
    }, cam: (t) => (t < W(14, "над") - 0.1 ? [1.05 + 0.05 * rp(t, S(14), W(14, "над")), 540, 1150] : [mixv(1.0, 1.6, ez(rp(t, W(14, "над"), E(14) + 0.3))), 370, 1000]) },
  { at: S(15), flick: 0.2, draw: (t) => {
      const turn = ez(rp(t, W(15, "я") - 0.1, W(15, "я") + 0.8));
      return BG.street + `<rect width="1080" height="1920" fill="#000" opacity=".3"/>` + crowdDraw(t, { k: 0.95, spread: mixv(0.95, 0.75, turn), freeze: true }) +
        egorPocket(540, 1640, 1.1, t, { fear: true, look: turn > 0.5 ? (Math.sin(t * 3) > 0 ? -5 : 5) : 0, sweat: turn > 0.5 });
    }, cam: (t, lt) => [mixv(1.0, 2.1, ez(rp(lt, 0, ln(15).dur + 1.5))), 540, mixv(1150, 820, ez(rp(lt, 0, ln(15).dur + 1.5)))] },
  { at: S(16) - 0.3, flick: 0, draw: (t) => {
      const off = t > S(16) + 0.2 ? 1 : 0;
      return `<rect width="1080" height="1920" fill="#060607"/>` + A.lampPost(470, 1920, 1500, off ? 0 : 0.5 + 0.5 * hash(Math.floor(t * 20)));
    }, cam: () => [1, 540, 960] },
];

// ---------- таймер «восемь минут» ----------
const TK = [[W(6, "держи"), 480], [S(7), 478], [W(7, "льду"), 470], [W(7, "минута") + 0.3, 412], [S(8), 400], [S(9), 330],
  [W(9, "врассыпную"), 300], [S(11), 240], [S(12), 150], [W(13, "трамвай"), 0]];
const timerOn = (t) => t > W(6, "держи") - 0.05 && t < E(13) + 0.6;
const clock = (t) => {
  if (t < S(1)) return "СБ 17:02";
  if (t < S(3)) return "СБ 09:14";
  if (t < W(6, "держи")) return `СБ 16:${String(50 + Math.floor(8 * rp(t, S(3), W(6, "держи")))).padStart(2, "0")}`;
  const m = 480 - pw(t, TK), mm = Math.floor(m / 60);
  return `СБ 17:${String(Math.min(8, mm)).padStart(2, "0")}`;
};

// ---------- субтитры ----------
const GROUPS = VO.lines.flatMap((l) => {
  const g = []; let cur = [];
  l.words.forEach((w, i) => { cur.push(w); if (cur.length >= 3 || /[.,!?…]$/.test(w.w) || i === l.words.length - 1) { g.push(cur); cur = []; } });
  return g.map((ws, j) => ({ who: l.who, ws: ws.map((w) => ({ ...w, s: l.start + w.s, e: l.start + w.e })), end: j < g.length - 1 ? l.start + g[j + 1][0].s : l.start + l.dur + 0.25 }));
});
const Subs = ({ t }) => {
  const g = GROUPS.find((x) => t >= x.ws[0].s - 0.05 && t < x.end);
  if (!g) return null;
  const crowd = g.who === "crowd";
  return (
    <div style={{ position: "absolute", left: 50, right: 50, top: 1500, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "8px 40px" }}>
      {g.ws.map((w, i) => {
        const on = t >= w.s - 0.03, cur = on && t < w.e + 0.05;
        const col = crowd ? "#ff5a3c" : w.k ? "#f2b45a" : "#f3eee2";
        return (
          <span key={i} style={{
            fontFamily: "DejaVu Sans, sans-serif", fontWeight: 800, fontSize: 92, lineHeight: 1.1, textTransform: "uppercase", letterSpacing: 1,
            color: col, opacity: on ? 1 : 0.35, transform: `scale(${cur ? 1.12 : 1})`, display: "inline-block",
            WebkitTextStroke: "6px #0b0b0c", paintOrder: "stroke fill", textShadow: "0 6px 0 #000, 0 0 24px rgba(0,0,0,.8)",
          }}>{w.w.replace(/[.,…]+$/, "")}</span>
        );
      })}
    </div>
  );
};

// ---------- кадр ----------
const SNOW = [...Array(110)].map((_, i) => ({ x: hash(i + 1) * 1180, y: hash(i + 50) * 1920, v: 120 + hash(i + 99) * 160, o: 0.15 + hash(i + 7) * 0.35 }));

export const Street1: React.FC = () => {
  const f = useCurrentFrame(), t = f / FPS;
  let si = 0; SCENES.forEach((s, i) => { if (t >= s.at) si = i; });
  const sc = SCENES[si], lt = t - sc.at;
  const [z, fx, fy] = sc.cam(t, lt);
  const flick = sc.flick * (hash(Math.floor(t * 12)) > 0.82 ? 1 : 0.15 * hash(f));
  const snow = SNOW.map((p) => { const y = (p.y + t * p.v) % 1960 - 20, x = (p.x - t * 30 + 1180) % 1180 - 50; return `<line x1="${x}" y1="${y}" x2="${x - 5}" y2="${y + 22}" stroke="#d6d0c4" stroke-width="2.4" opacity="${p.o}"/>`; }).join("");
  const band = (t * 260) % 2400 - 200;
  const tm = timerOn(t) ? pw(t, TK) : null;
  const flash = tm !== null && tm <= 0 ? Math.abs(Math.sin(t * 12)) : 1;
  const tmStr = tm === null ? "" : `${String(Math.floor(tm / 60)).padStart(2, "0")}:${String(Math.floor(tm % 60)).padStart(2, "0")}`;
  const svg = `${A.defsCommon}<defs><filter id="vhsN" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="${f % 13}"/><feColorMatrix values="0 0 0 0 .8  0 0 0 0 .8  0 0 0 0 .75  0 0 0 .55 0"/></filter></defs>
    <g transform="translate(540 960) scale(${z}) translate(${-fx} ${-fy})">${sc.draw(t, lt)}</g>
    ${si < SCENES.length - 1 ? snow : ""}
    <rect width="1080" height="1920" fill="#000" opacity="${flick}"/>
    <rect width="1080" height="1920" fill="#2a3a20" opacity=".10" style="mix-blend-mode:multiply"/>
    <rect width="540" height="960" transform="scale(2)" filter="url(#vhsN)" opacity=".22"/>
    <rect width="1080" height="1920" fill="url(#scan)"/><rect width="1080" height="1920" fill="url(#vign)"/>
    <rect y="${band}" width="1080" height="7" fill="#e9e3d2" opacity=".07"/><rect y="${band + 14}" width="1080" height="2" fill="#e9e3d2" opacity=".1"/>
    <g transform="translate(46 74)"><rect width="436" height="64" fill="#0d0e10" opacity=".7"/><rect width="8" height="64" fill="#c8402e"/>
      <text x="26" y="44" font-family="DejaVu Sans Mono, monospace" font-size="36" font-weight="700" fill="#e9e3d2" letter-spacing="2">1988 · ЗАВОДСКОЙ</text></g>
    <text x="1034" y="122" text-anchor="end" font-family="DejaVu Sans Mono, monospace" font-size="34" fill="#e9e3d2" opacity=".8">▶ PLAY  ${clock(t)}</text>
    ${tm !== null ? `<g opacity="${flash}"><rect x="340" y="190" width="400" height="130" rx="12" fill="#0d0e10" opacity=".75"/>
      <text x="540" y="290" text-anchor="middle" font-family="DejaVu Sans Mono, monospace" font-size="104" font-weight="700" fill="${tm < 60 ? "#ff5a3c" : "#f2b45a"}">${tmStr}</text></g>` : ""}`;
  const endCard = t > E(16) + 0.4;
  return (
    <AbsoluteFill style={{ backgroundColor: "#0b0b0c" }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} dangerouslySetInnerHTML={{ __html: svg }} />
      {!endCard && <Subs t={t} />}
      {endCard && (
        <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 24,
          opacity: rp(t, E(16) + 0.4, E(16) + 1.0), fontFamily: "DejaVu Sans, sans-serif", color: "#e9e3d2" }}>
          <div style={{ fontSize: 120, fontWeight: 800, letterSpacing: 6 }}>АСФАЛЬТ</div>
          <div style={{ fontSize: 46, color: "#f2b45a" }}>СЕРИЯ 2 — СКОРО</div>
        </div>
      )}
      {VO.lines.map((l) => (
        <Sequence key={l.id} from={Math.round(l.start * FPS)} durationInFrames={Math.ceil((l.dur + 0.3) * FPS)}>
          <Audio src={staticFile(`audio/street1/${l.id}.mp3`)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
