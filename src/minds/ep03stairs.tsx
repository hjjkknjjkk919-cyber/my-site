/** 5 MINDS · EP 03 — «REACH FLOOR 100». 4 вертикальные неоновые лестничные шахты (EGO · MOTIVATION · OBSESSION · DISCIPLINE).
 * 53.8 с, 60 fps, 1080×1920. Побеждает ТОЛЬКО DISCIPLINE: ровный тяжёлый шаг, 1 шаг = 1 ступень (ступень вспыхивает под ногой).
 * 25 этаж: EGO садится («TOO EASY / ANYWAY»), смотрит вниз, теряет равновесие, кувырком вниз и в темноту → GAVE UP.
 * 45 этаж: гаснет свет во всём здании, гроза; у MOTIVATION сдувает кепку, он пятится к перилам, садится и замирает → QUIT.
 * 80–88: OBSESSION дрожит, сыплет искрами; на 82 спотыкается и ползёт на руках, на 88 спазм — не встаёт → BURNED OUT.
 * Финал: шахта DISCIPLINE раскрывается на весь экран, он проходит мимо лежащего OBSESSION, не оглядываясь, и доходит до 100.
 * Безликие стикмены, без музыки и системных звуков: саб-бас, шаги, дыхание, сердце, гроза, тишина. Safe zones: 160 / 300 / 150. */
import React from "react";
import { AbsoluteFill, Audio, Sequence, random, staticFile, useCurrentFrame } from "remotion";
import { C, FONT, Limb, Pose, Stick, Wear, clamp, cycle, handPos, lerp, mix, mixHex, onGround } from "../mindset/kit";
import { VT, sm } from "./core";
import { KV, blend, ei, eio, eo, headPos, kv, noise, step } from "./ep01";

/* ───────── время ───────── */
const SEC = 30;
const END = 53.8, TXT = 50.3, WINT = 49.5, EXP = 42.85, BURN = 42.0;
export const MINDS03_FRAMES = Math.ceil(END * SEC * VT);
const rf = (s: number) => Math.round(s * SEC * VT);
const rad = (d: number) => (d * Math.PI) / 180;
const backOut = (u: number) => { const x = clamp(u, 0, 1), c1 = 1.25; return 1 + (c1 + 1) * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const pad2 = (n: number) => `${n < 10 ? "0" : ""}${n}`;

/* ───────── полосы ───────── */
type Who = "ego" | "mot" | "obs" | "dis";
const LANES: Who[] = ["ego", "mot", "obs", "dis"];
const COL: Record<Who, string> = { ego: "#FF8A3D", mot: "#F5B83D", obs: "#EF4444", dis: "#4DA3FF" };
const NAME: Record<Who, string> = { ego: "EGO", mot: "MOTIVATION", obs: "OBSESSION", dis: "DISCIPLINE" };
const DEAD = "#4d5462";
const LX = 20, LW = 225, LT = 300, LH = 1620, RX = 920;
type Box = { x0: number; top: number; w: number; h: number };
/** Срыв героя — его шахта раскрывается на весь экран: [начало, возврат, длительность раскрытия]. */
const FOC: Record<Who, [number, number, number]> = { ego: [7.85, 13.75, 0.5], mot: [19.75, 25.6, 0.5], obs: [31.0, 999, 0.5], dis: [EXP, 999, 0.8] };
const focusU = (w: Who, ts: number) => { const [a, b, d] = FOC[w]; return eio((ts - a) / d) * (1 - eio((ts - b) / 0.5)); };
const laneBox = (w: Who, ts: number): Box => {
  const b = { x0: LX + LW * LANES.indexOf(w), top: LT, w: LW, h: LH }, u = focusU(w, ts);
  if (u <= 0) return b;
  return { x0: lerp(b.x0, 0, u), top: lerp(LT, 0, u), w: lerp(LW, 1080, u), h: lerp(LH, 1920, u) };
};
/** Порядок отрисовки: раскрытая полоса сверху, DISCIPLINE в финале — поверх всех; полностью закрытые не рисуем. */
const drawOrder = (ts: number): Who[] => {
  const o = LANES.filter((w) => w !== "dis" || ts < EXP).sort((a, b) => focusU(a, ts) - focusU(b, ts));
  if (ts >= EXP) o.push("dis");
  let i0 = 0;
  o.forEach((w, i) => { if (focusU(w, ts) > 0.999) i0 = i; });
  return o.slice(i0);
};

/* ───────── лестница (мир полосы): 20 маршей по 5 этажей, зигзаг; площадка k на высоте −FH·k ───────── */
const RUN = 160, LAND = 32, FH = 180, NST = 6, SW = RUN / NST, SH = FH / NST, PATH = RUN + LAND, TH = 22, SC = 0.64;
const yL = (k: number) => -FH * k;
const dirOf = (k: number) => (k % 2 === 0 ? 1 : -1);
const sx0 = (k: number) => (k % 2 === 0 ? 0 : RUN);
/** Линия по центрам проступей марша k (на площадках — горизонталь). */
const gLine = (k: number, x: number) => clamp(yL(k) - SH * ((dirOf(k) * (x - sx0(k))) / SW + 0.5), yL(k + 1), yL(k));
/** Положение на лестнице по «этажу» f ∈ [0,100]: x, земля под бедром, разворот на площадках. */
const pos = (f: number) => {
  const s = clamp(f, 0, 100) / 5, k = Math.min(Math.floor(s), 19), d = (s - k) * PATH, dir = dirOf(k);
  const x = sx0(k) + dir * (d - LAND / 2);
  const tin = k === 0 ? 1 : sm(d / (LAND / 2)), tout = k === 19 ? 1 : sm((PATH - d) / (LAND / 2));
  return { x, g: gLine(k, x), face: dir * Math.max(0.14, Math.min(tin, tout)), k, dir, xr: d - LAND / 2 };
};
const slopeF = (xr: number) => sm((xr + 2) / 12) * (1 - sm((xr - RUN + 10) / 12));
const SLOPE_DEG = (Math.atan(FH / RUN) * 180) / Math.PI;

/* ───────── этаж по времени: профиль скорости → интеграл, нормированный на цель ───────── */
const integ = (keys: [number, number][], target: number) => {
  const t0 = keys[0][0], t1 = keys[keys.length - 1][0], dt = 1 / 120, n = Math.ceil((t1 - t0) / dt) + 1, acc: number[] = [0];
  const v = (t: number) => {
    for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [a, va] = keys[i - 1], [b, vb] = keys[i]; return lerp(va, vb, sm((t - a) / (b - a))); }
    return keys[keys.length - 1][1];
  };
  for (let i = 1; i < n; i++) acc.push(acc[i - 1] + v(t0 + (i - 0.5) * dt) * dt);
  const k = target / acc[n - 1];
  return (t: number) => (t <= t0 ? 0 : t >= t1 ? target : k * lerp(acc[Math.floor((t - t0) / dt)], acc[Math.min(Math.floor((t - t0) / dt) + 1, n - 1)], ((t - t0) / dt) % 1));
};
const FE = integ([[0.4, 0], [1.0, 4.2], [5.6, 4.0], [7.1, 1.2], [7.7, 0]], 25);
const FM = integ([[0.45, 0], [1.1, 3.6], [6, 3.4], [10, 2.3], [17.5, 1.9], [19.2, 0.9], [19.9, 0]], 45);
const FO1 = integ([[0.5, 0], [1.1, 3.0], [20, 2.7], [28, 2.4], [31, 1.6], [33.6, 0.6], [34.5, 0]], 82);
const OSTUM = 34.45, CR0 = 35.2, CR1 = 40.6, CRP = 0.9;
const fObs = (ts: number) => (ts < CR0 ? FO1(ts) : ts < CR1 ? 82 + Math.floor((ts - CR0) / CRP) + eio(clamp((((ts - CR0) / CRP) % 1) * 1.5, 0, 1)) : 88);
const DRATE = 100 / (WINT - 0.8), DSTEP_T = 5 / 6 / DRATE;
const fDis = (ts: number) => clamp((ts - 0.8) * DRATE, 0, 100);
const FOF: Record<Who, (t: number) => number> = { ego: FE, mot: FM, obs: fObs, dis: fDis };

/* ───────── позы (углы рук — от корпуса, ног — от вертикали; локоть 0..115 вперёд, колено только назад) ───────── */
const STAND: Pose = { lean: 2, head: 4, aF: [6, 12], aB: [-6, 12], lF: [4, 2], lB: [-4, 2] };
const READY: Pose = { lean: 26, head: -10, aF: [44, 70], aB: [-26, 50], lF: [42, 72], lB: [-20, 36] };
const SPR = (lean: number, head: number): Pose[] => [
  { lean, head, aF: [-40, 100], aB: [60, 95], lF: [78, 92], lB: [-24, 20] },
  { lean: lean + 2, head, aF: [8, 90], aB: [14, 90], lF: [30, 34], lB: [24, 110] },
  { lean, head, aF: [60, 95], aB: [-40, 100], lF: [-24, 20], lB: [78, 92] },
  { lean: lean + 2, head, aF: [14, 90], aB: [8, 90], lF: [24, 110], lB: [30, 34] },
];
const SPR_E = SPR(10, -12), SPR_M = SPR(16, -6), SPR_O = SPR(26, 2);
/** Тяжёлый ровный шаг вверх (DISCIPLINE): колено высоко, корпус почти прямо. */
const CLIMB: Pose[] = [
  { lean: 8, head: 6, aF: [-20, 20], aB: [22, 22], lF: [62, 78], lB: [-10, 6] },
  { lean: 9, head: 7, aF: [0, 16], aB: [2, 16], lF: [28, 26], lB: [12, 66] },
  { lean: 8, head: 6, aF: [22, 22], aB: [-20, 20], lF: [-10, 6], lB: [62, 78] },
  { lean: 9, head: 7, aF: [2, 16], aB: [0, 16], lF: [12, 66], lB: [28, 26] },
];
const CYC = 10 / 3, DCYC = 5 / 3;
const E = {
  pant: { lean: 40, head: 22, aF: [56, 14], aB: [48, 16], lF: [16, 12], lB: [-10, 8] },
  sit: { lean: -2, head: 4, aF: [34, 30], aB: [26, 30], lF: [86, 82], lB: [80, 76] },
  smug: { lean: -14, head: -16, aF: [158, 112], aB: [150, 112], lF: [88, 70], lB: [82, 84] },
  look: { lean: 24, head: 42, aF: [62, 28], aB: [52, 30], lF: [86, 84], lB: [80, 80] },
  peer: { lean: 44, head: 48, aF: [80, 16], aB: [66, 22], lF: [82, 88], lB: [76, 84] },
  flail: { lean: 52, head: 6, aF: [150, 40], aB: [104, 70], lF: [62, 40], lB: [30, 76] },
  tuck: { lean: 46, head: 44, aF: [92, 112], aB: [84, 112], lF: [112, 130], lB: [104, 126] },
} satisfies Record<string, Pose>;
const M = {
  alert: { lean: -4, head: -12, aF: [40, 60], aB: [30, 60], lF: [10, 6], lB: [-10, 6] },
  flinch: { lean: -18, head: 26, aF: [132, 112], aB: [122, 112], lF: [16, 22], lB: [-18, 14] },
  grab: { lean: -10, head: -8, aF: [168, 70], aB: [40, 60], lF: [12, 10], lB: [-14, 10] },
  back1: { lean: -10, head: 24, aF: [100, 110], aB: [90, 112], lF: [14, 10], lB: [-20, 18] },
  back2: { lean: -10, head: 24, aF: [100, 110], aB: [90, 112], lF: [-6, 8], lB: [6, 30] },
  sitW: { lean: -6, head: 20, aF: [40, 60], aB: [30, 60], lF: [128, 142], lB: [120, 136] },
  hug: { lean: 30, head: 50, aF: [72, 66], aB: [66, 66], lF: [128, 142], lB: [120, 136] },
} satisfies Record<string, Pose>;
const O = {
  crawlA: { lean: 88, head: -62, aF: [95, 75], aB: [85, 70], lF: [2, 90], lB: [-14, 84] },
  crawlB: { lean: 88, head: -62, aF: [85, 70], aB: [95, 75], lF: [-14, 84], lB: [2, 90] },
  kneel: { lean: 18, head: 8, aF: [40, 50], aB: [30, 50], lF: [0, 92], lB: [-12, 96] },
  spasm: { lean: -18, head: -46, aF: [124, 30], aB: [100, 44], lF: [0, 92], lB: [-12, 96] },
  prone: { lean: 0, head: -10, aF: [166, 8], aB: [136, 24], lF: [4, 4], lB: [-4, 12] },
} satisfies Record<string, Pose>;
const D_UP: Pose = { lean: -2, head: -18, aF: [6, 10], aB: [-6, 10], lF: [4, 2], lB: [-4, 2] };

/* ───────── опора: бедро так, чтобы колени/стопы/кисти не уходили в лестницу (с учётом поворота тела) ───────── */
type Pt = [number, number];
const legP = (l: Limb): Pt[] => {
  const a = rad(-l[0]), b = rad(-l[0] + clamp(l[1], 0, 150)), kx = -50 * Math.sin(a), ky = 50 * Math.cos(a);
  return [[kx, ky], [kx - 50 * Math.sin(b), ky + 50 * Math.cos(b)]];
};
const rest = (p: Pose, x: number, face: number, rot: number, g: (x: number) => number, body = false) => {
  const pts: Pt[] = [...legP(p.lF), ...legP(p.lB)];
  for (const fr of [true, false]) { const h = handPos(p, 0, 0, 1, 1, fr); pts.push([h.x, h.y]); }
  if (body) { const h = headPos(p, 0, 0, 1, 1); pts.push([0, 0], [h.x, h.y], [Math.sin(rad(p.lean)) * 40, -Math.cos(rad(p.lean)) * 40]); }
  const r = rad(rot);
  let y = Infinity;
  for (const [px, py] of pts) {
    const lx = face * SC * px, ly = SC * py, wx = lx * Math.cos(r) - ly * Math.sin(r), wy = lx * Math.sin(r) + ly * Math.cos(r);
    y = Math.min(y, g(x + wx) - wy - (body ? 9 : 5) * SC);
  }
  return y;
};

/* ───────── герои ───────── */
type CS = { x: number; y: number; pose: Pose; face: number; rot?: number; trem?: number; live?: number; ls?: number; op?: number };
const hopOf = (f: number) => Math.abs(Math.sin((Math.PI * f) / (CYC / 2)));
const runner = (ts: number, t0: number, f: number, poses: Pose[], hop: number): CS => {
  const p = pos(f), k = eo((ts - t0) / 0.3), pose = mix(READY, cycle(f, poses, CYC), k);
  return { x: p.x, y: onGround(pose, p.g, SC) - hop * hopOf(f) * k, pose, face: p.face, live: 0.3 };
};

// EGO
const egoRun = (ts: number): CS => {
  const f = FE(ts), p = pos(f), c = runner(ts, 0.4, f, SPR_E, 10), tired = eio((ts - 6.3) / 1.3);
  const pose = mix(c.pose, { ...c.pose, lean: c.pose.lean + 20, head: c.pose.head + 26, aF: [12, 30], aB: [-8, 30] }, tired * 0.85);
  return { ...c, pose, y: onGround(pose, p.g, SC) - 10 * hopOf(f) * (1 - tired) * eo((ts - 0.4) / 0.3), face: f > 24.5 ? 1 : c.face, live: 0.3 + tired, ls: 1 + tired * 1.5 };
};
const EX = 176, ESX = 141, EG = yL(5), EFALL = 11.95;
const egoAt = (ts: number): CS => {
  if (ts < 7.7) return egoRun(ts);
  const r = egoRun(7.7);
  if (ts < 8.2) { const pose = blend(r.pose, E.pant, ts, 7.7, 0.3); return { x: EX, y: onGround(pose, EG, SC), pose, face: 1, trem: 0.25, live: 1.3, ls: 2.4 }; }
  if (ts < 8.7) {
    const fc = Math.cos(Math.PI * eio((ts - 8.2) / 0.2)), u = eio((ts - 8.35) / 0.35);
    const pose = mix(mix(E.pant, STAND, eio((ts - 8.2) / 0.15)), E.sit, u);
    return { x: lerp(EX, ESX, u), y: lerp(onGround(STAND, EG, SC), EG - 7, u), pose, face: (fc >= 0 ? 1 : -1) * Math.max(0.14, Math.abs(fc)), live: 1, ls: 1.6 };
  }
  const S = (pose: Pose, o: Partial<CS> = {}): CS => ({ x: ESX, y: EG - 7, pose, face: -1, live: 0.8, ...o });
  if (ts < 10.5) return S(blend(E.sit, E.smug, ts, 8.6, 0.25));
  if (ts < 10.9) return S(blend(E.smug, E.look, ts, 10.5, 0.35));
  if (ts < 11.35) return S(blend(E.look, E.peer, ts, 10.9, 0.45), { x: ESX - 4 * eio((ts - 10.9) / 0.45), live: 0.4 });
  if (ts < 11.5) { const u = eio((ts - 11.35) / 0.15); return S(mix(E.peer, E.flail, u), { x: ESX - 4 - 10 * u, y: EG - 7 - 8 * u, rot: -40 * ei((ts - 11.35) / 0.15), live: 0 }); }
  if (ts < EFALL) {
    const u = (ts - 11.5) / 0.45, p = pos(lerp(24.0, 21.6, 0.4 * ei(u) + 0.6 * u));
    return { x: p.x, y: p.g - 26 - 16 * Math.abs(Math.sin(Math.PI * u * 2.2)), pose: blend(E.flail, E.tuck, ts, 11.5, 0.12), face: -1, rot: -(40 + 560 * u), live: 0 };
  }
  const t = ts - EFALL, p0 = pos(21.6);
  return { x: p0.x - 60 * t, y: p0.g - 26 - 120 * t + 1300 * t * t, pose: E.tuck, face: -1, rot: -(600 + 700 * t), op: 1 - eio((ts - 12.35) / 0.45), live: 0 };
};

// MOTIVATION
const motRun = (ts: number): CS => {
  const f = FM(ts), p = pos(f), c = runner(ts, 0.45, f, SPR_M, 9), tired = eio((ts - 17.6) / 2.0) * 0.6;
  const pose = mix(c.pose, { ...c.pose, lean: c.pose.lean + 10, head: c.pose.head + 12 }, tired);
  return { ...c, pose, y: onGround(pose, p.g, SC) - 9 * hopOf(f) * (1 - tired) * eo((ts - 0.45) / 0.3), face: f > 44.5 ? 1 : c.face };
};
const MX = 176, MG = yL(9), CAPT = 21.25;
const motAt = (ts: number): CS => {
  if (ts < 19.9) return motRun(ts);
  const r = motRun(19.9);
  const G = (pose: Pose, o: Partial<CS> = {}): CS => ({ x: MX, y: onGround(pose, MG, SC), pose, face: -1, live: 0.6, ...o });
  if (ts < 20.5) {
    const fc = Math.cos(Math.PI * eio((ts - 20.08) / 0.12));
    return G(blend(r.pose, M.alert, ts, 19.9, 0.25), { face: (fc >= 0 ? 1 : -1) * Math.max(0.14, Math.abs(fc)), trem: 0.2, ls: 1.8 });
  }
  if (ts < 21.15) { const u = eo((ts - 20.5) / 0.14); return G(mix(M.alert, M.flinch, u), { x: MX + 6 * u, trem: 0.7, live: 0.3 }); }
  if (ts < 21.4) return G(blend(M.flinch, M.grab, ts, 21.15, 0.1), { x: MX + 6, trem: 0.5 });
  if (ts < 22.3) {
    const u = (ts - 21.4) / 0.9, wk = mix(M.back1, M.back2, (Math.sin(u * Math.PI * 3) + 1) / 2);
    return G(mix(M.grab, wk, eo((ts - 21.4) / 0.2)), { x: MX + 6 + 9 * eio(u), trem: 0.6 });
  }
  const x = MX + 15;
  if (ts < 22.8) { const u = eio((ts - 22.3) / 0.5); return { x, y: lerp(onGround(M.back1, MG, SC), onGround(M.sitW, MG, SC), u), pose: mix(M.back1, M.sitW, u), face: -1, trem: 0.6, live: 0.4 }; }
  const pose = blend(M.sitW, M.hug, ts, 22.8, 0.5);
  return { x, y: onGround(pose, MG, SC), pose, face: -1, trem: lerp(0.7, 0.3, eio((ts - 23) / 2)), live: 0.5, ls: 0.6 };
};

// OBSESSION
const obsRun = (ts: number): CS => {
  const f = FO1(ts), p = pos(f), c = runner(ts, 0.5, f, SPR_O, 11), heavy = eio((ts - 31.0) / 2.2);
  const hv = cycle(f, CLIMB, CYC), hvp: Pose = { ...hv, lean: hv.lean + 26, head: hv.head + 24, aF: [hv.aF[0] * 0.5 + 14, 30], aB: [hv.aB[0] * 0.5 + 6, 30] };
  const pose = mix(c.pose, hvp, heavy);
  return {
    x: p.x, y: onGround(pose, p.g, SC) - 11 * hopOf(f) * (1 - heavy) * eo((ts - 0.5) / 0.3), pose, face: p.face,
    rot: heavy * 6 * noise(ts * 2.4, 7), trem: ts > 27.5 ? 0.15 + 0.85 * eio((ts - 27.5) / 5) : 0, live: 0.3 + heavy, ls: 1.5,
  };
};
const obsAt = (ts: number): CS => {
  if (ts < OSTUM) return obsRun(ts);
  const f = fObs(ts), p = pos(f), gF = (xx: number) => gLine(p.k, xx), sgn = p.face >= 0 ? 1 : -1, crot = -sgn * SLOPE_DEG * slopeF(p.xr);
  if (ts < CR0) {
    const r = obsRun(OSTUM), u = eo((ts - OSTUM) / 0.22);
    return { x: p.x, y: lerp(r.y, rest(O.crawlA, p.x, r.face, crot, gF), ei(clamp((ts - OSTUM) / 0.2, 0, 1))), pose: mix(r.pose, O.crawlA, u), face: r.face, rot: lerp(r.rot ?? 0, crot, u), trem: 1, live: 0.5, ls: 2 };
  }
  if (ts < 40.8) {
    const pose = mix(cycle(Math.min((ts - CR0) / CRP, 6), [O.crawlA, O.crawlB], 2), O.kneel, 1 - slopeF(p.xr));
    const fc = sgn * Math.max(Math.abs(p.face), 0.5);
    return { x: p.x, y: rest(pose, p.x, fc, crot, gF), pose, face: fc, rot: crot, trem: ts > CR1 ? 1.2 : 0.8, live: 0.4, ls: 2 };
  }
  const cr = cycle(6, [O.crawlA, O.crawlB], 2), yCr = rest(cr, p.x, p.face, crot, gF), rs = -sgn * 14, ySp = rest(O.spasm, p.x, p.face, rs, gF);
  if (ts < 41.0) { const u = eo((ts - 40.8) / 0.08); return { x: p.x, y: lerp(yCr, ySp, u), pose: mix(cr, O.spasm, u), face: p.face, rot: lerp(crot, rs, u), trem: 1.6, live: 0 }; }
  const rp = sgn * (90 - SLOPE_DEG), yP = rest(O.prone, p.x, p.face, rp, gF, true);
  if (ts < 41.45) { const u = ei((ts - 41.0) / 0.45); return { x: p.x, y: lerp(ySp, yP, u), pose: mix(O.spasm, O.prone, u), face: p.face, rot: lerp(rs, rp, u), trem: 1.2, live: 0 }; }
  return { x: p.x, y: yP - 1.5 * Math.sin(ts * 3.1), pose: O.prone, face: p.face, rot: rp, trem: lerp(0.8, 0.12, eio((ts - 41.5) / 2.5)), live: 0.35, ls: 0.5 };
};

// DISCIPLINE
const disAt = (ts: number): CS => {
  const f = fDis(ts), p = pos(f);
  if (ts < WINT) { const pose = mix(STAND, cycle(f, CLIMB, DCYC), eo((ts - 0.8) / 0.3)); return { x: p.x, y: onGround(pose, p.g, SC), pose, face: p.face, live: 0.25, ls: 0.8 }; }
  const pose = mix(mix(cycle(100, CLIMB, DCYC), STAND, eio((ts - WINT) / 0.3)), D_UP, eio((ts - WINT - 0.25) / 0.5));
  return { x: p.x, y: onGround(pose, p.g, SC), pose, face: p.face, live: 0.3, ls: 0.6 };
};
const AT: Record<Who, (ts: number) => CS> = { ego: egoAt, mot: motAt, obs: obsAt, dis: disAt };
const wearOf = (w: Who, ts: number): Wear => (w === "ego" ? (ts < 11.5 ? "crown" : null) : w === "mot" ? (ts < CAPT ? "cap" : null) : w === "obs" ? "band" : null);

/* ───────── свет, гроза, цвет ───────── */
const FLASH = [20.4, 23.6, 27.0, 33.5, 38.2, 45.4, 47.5];
const flashOf = (ts: number) => {
  let v = 0;
  for (const t of FLASH) { const a = ts - t; if (a >= 0 && a < 0.9) v = Math.max(v, a < 0.06 ? 1 : a < 0.11 ? 0.12 : a < 0.2 ? 0.8 : 0.8 * Math.exp(-(a - 0.2) / 0.14)); }
  return v;
};
const lampOf = (ts: number) => (ts < 19.9 ? 1 : ts < 20.22 ? (step(ts, 24, "lmp") > 0.5 ? 0.85 : 0.08) : 0);
const stormOf = (ts: number) => eo((ts - 20.2) / 0.5);
const neonOf = (w: Who, ts: number) => {
  if (w === "mot" && ts >= 19.95) return ts < 20.25 ? (step(ts, 20, "mn") > 0.45 ? 0.9 : 0.15) : 0.16 + 0.6 * flashOf(ts);
  if (w === "obs" && ts > 41.45) return lerp(1, 0.4, eio((ts - 41.45) / 1.2));
  return 1;
};
const darkOf = (w: Who, ts: number) => 0.28 * eio((ts - 19.9) / 0.3) + (w === "mot" ? 0.3 * eio((ts - 20.1) / 0.5) : 0) - 0.25 * flashOf(ts);
const grayOf = (w: Who, ts: number) => (w === "ego" ? eio((ts - 12.9) / 0.7) : w === "mot" ? eio((ts - 24.3) / 0.7) : 0);
const colOf = (w: Who, ts: number) => (w === "obs" ? mixHex(COL.obs, "#6a2020", 0.7 * eio((ts - 41.5) / 1.5)) : mixHex(COL[w], DEAD, grayOf(w, ts)));
const VIG: Record<Who, KV> = { ego: [[0, 0.55], [12.6, 0.55], [13.4, 0.8, "io"]], mot: [[0, 0.55], [19.9, 0.55], [20.6, 0.85, "io"]], obs: [[0, 0.5], [33, 0.62, "io"], [40.8, 0.7], [41.6, 0.97, "io"]], dis: [[0, 0.5], [EXP, 0.5], [EXP + 0.8, 0.62, "io"]] };
const VIN: Record<Who, KV> = { ego: [[0, 0.5]], mot: [[0, 0.5]], obs: [[0, 0.5], [40.8, 0.45], [41.7, 0.1, "io"]], dis: [[0, 0.5]] };
const wd = (ts: number, a: number, d: number, amp: number) => (ts >= a && ts < a + d ? amp * (1 - (ts - a) / d) : 0);
const caOf = (w: Who, ts: number) => (w === "obs" ? Math.max(wd(ts, OSTUM, 0.3, 4), wd(ts, 40.8, 0.45, 6)) : w === "mot" ? wd(ts, 20.4, 0.35, 4) : w === "ego" ? wd(ts, 11.45, 0.3, 4) : 0);

/* ───────── камеры полос ───────── */
const ZK: Record<Who, KV> = {
  ego: [[0, 1], [8.6, 1], [10.5, 1.06, "io"], [11.3, 1.14, "io"], [11.5, 0.98, "o"], [12.8, 0.9, "io"]],
  mot: [[0, 1], [20.4, 1], [20.5, 1.12, "o"], [22.5, 1.05, "io"], [25, 1.12, "io"]],
  obs: [[0, 1], [33, 1.0], [34.45, 1.04, "io"], [34.6, 1.14, "o"], [40.6, 1.08, "io"], [40.8, 1.22, "o"], [42, 1.12, "io"]],
  dis: [[0, 1], [EXP, 1], [EXP + 0.8, 2.2, "io"], [48.8, 2.3, "io"], [49.7, 1.6, "io"], [END, 1.55, "io"]],
};
type Sh = [number, number, number, number, number];
const SHAKE: Record<Who, Sh[]> = {
  ego: [[11.5, 10, 0.4, 0.6, 1], [11.75, 6, 0.3, 0.5, 1]],
  mot: [[20.4, 9, 0.5, 0.7, 1]],
  obs: [[OSTUM, 10, 0.4, 0.4, 1], [40.8, 12, 0.5, 0.6, 1], [41.4, 6, 0.3, 0.3, 1]],
  dis: [[WINT, 10, 0.5, 0.3, 1]],
};
const GSHAKE: Sh[] = [[0.38, 6, 0.3, 0.3, 1], [20.4, 7, 0.45, 0.5, 1], [TXT + 1.25, 8, 0.4, 0.3, 1]];
const shakeOf = (list: Sh[], ts: number, frame: number, seed: string) => {
  let sx = 0, sy = 0;
  for (const [t, a, dur, dx, dy] of list) if (ts >= t && ts < t + dur) {
    const d = ts - t, env = a * Math.exp(-d / (dur / 3)), osc = Math.cos((2 * Math.PI * d) / 0.075);
    sx += env * (dx * osc + 0.35 * (random(`${seed}x${frame}`) - 0.5)); sy += env * (dy * osc * 0.8 + 0.35 * (random(`${seed}y${frame}`) - 0.5));
  }
  return { sx, sy };
};
const laneCam = (w: Who, ts: number, frame: number, box: Box, charX: number) => {
  const u = focusU(w, ts), z0 = kv(ts, ZK[w]), z = w === "dis" ? z0 : z0 * lerp(1, 2.3, u);
  let yF = -36 * FOF[w](ts - 0.12);
  if (w === "ego" && ts > 11.45) yF += 110 * eio((ts - 11.45) / 1.0);
  const gs = lerp(0.62, 0.56, Math.max(u, clamp((z - 1) / 0.4, 0, 1)));
  const follow = w === "dis" ? 0.3 * clamp((z - 1) / 1.2, 0, 1) : lerp(clamp((z0 - 1) / 0.5, 0, 0.85), 0.55, u);
  const k = LANES.indexOf(w) * 3, sh = shakeOf(SHAKE[w], ts, frame, w);
  return { z, cx: 80 + (charX - 80) * follow, cy: yF - ((gs - 0.5) * box.h) / z, sx: sh.sx + 1.4 * noise(ts, 1 + k), sy: sh.sy + 1.2 * noise(ts, 2 + k), rot: 0.2 * noise(ts, 3 + k) };
};

/* ───────── шахта: стены, окна с дождём, лампы, номера этажей, марши с неоновым кантом, перила ───────── */
const FP = Array.from({ length: 20 }, (_, k) => {
  const d = dirOf(k), x0 = sx0(k), y0 = yL(k);
  let s = `M ${x0 - d * LAND} ${y0} L ${x0} ${y0}`;
  for (let i = 1; i <= NST; i++) s += ` L ${x0 + d * (i - 1) * SW} ${y0 - i * SH} L ${x0 + d * i * SW} ${y0 - i * SH}`;
  return s;
});
const FB = FP.map((p, k) => { const d = dirOf(k), x0 = sx0(k), y0 = yL(k); return `${p} L ${x0 + d * RUN} ${y0 - FH + TH} L ${x0} ${y0 + TH} L ${x0 - d * LAND} ${y0 + TH} Z`; });
const RAIL = FP.map((_, k) => {
  const d = dirOf(k), x0 = sx0(k), y0 = yL(k), lp = x0 - d * (LAND - 4), ry = (xr: number) => y0 - SH - 62 - SH * (xr / SW);
  let s = `M ${lp} ${y0} L ${lp} ${y0 - 76} L ${x0 - d * 4} ${y0 - 76} L ${x0} ${ry(0)} L ${x0 + d * 5 * SW} ${ry(5 * SW)}`;
  for (const i of [1, 3, 5]) { const xr = (i - 0.5) * SW; s += ` M ${x0 + d * xr} ${y0 - i * SH} L ${x0 + d * xr} ${ry(xr)}`; }
  return s;
});
const MILE: Record<Who, number> = { ego: 25, mot: 45, obs: 85, dis: 100 };
const Shaft: React.FC<{ w: Who; ts: number; k0: number; k1: number; col: string; neon: number }> = ({ w, ts, k0, k1, col, neon }) => {
  const lamp = lampOf(ts), fl = flashOf(ts), storm = stormOf(ts), glass = mixHex("#0b131e", "#c9dcff", fl * 0.9), js: number[] = [];
  for (let j = k0; j <= k1; j++) js.push(j);
  const ks = js.filter((k) => k < 20), top = yL(20), hatch = ts < WINT ? 0.3 + 0.1 * Math.sin(ts * 4) : 1;
  return (
    <g>
      {k0 === 0 && <rect x={-400} y={TH} width={800} height={700} fill="#07090d" />}
      {js.filter((j) => j >= 1 && j <= 19).map((j) => {
        const xw = j % 2 ? 45 : 115, yw = yL(j);
        return (
          <g key={`w${j}`}>
            <rect x={xw - 16} y={yw - 76} width={32} height={152} rx={3} fill={glass} stroke="#263040" strokeWidth={3} />
            <line x1={xw - 14} y1={yw} x2={xw + 14} y2={yw} stroke="#263040" strokeWidth={2.5} />
            {storm > 0.01
              ? [0, 1, 2, 3].map((r) => { const yy = ((ts * 540 + random(`rw${j}${r}`) * 132) % 132) - 72, x = xw - 10 + r * 6.5; return <line key={r} x1={x} y1={yw + yy} x2={x - 3} y2={yw + yy + 18} stroke="#9fb6d6" strokeWidth={1.6} opacity={0.5 * storm} />; })
              : [0, 1].map((r) => <circle key={r} cx={xw - 8 + 16 * random(`cl${j}${r}`)} cy={yw + 20 + 40 * random(`cy${j}${r}`)} r={1.7} fill="#ffd27a" opacity={0.55} />)}
          </g>
        );
      })}
      {js.map((j) => {
        const lx = j % 2 ? 176 : -16, ly = yL(j) - 168;
        return (
          <g key={`l${j}`}>
            {lamp > 0.02 && <circle cx={lx} cy={ly + 24} r={78} fill="url(#lampG)" opacity={0.38 * lamp} />}
            <rect x={lx - 12} y={ly - 3} width={24} height={6} rx={2} fill="#1f2632" />
            <line x1={lx - 9} y1={ly + 3} x2={lx + 9} y2={ly + 3} stroke="#e6eeff" strokeWidth={2.5} opacity={0.12 + 0.88 * lamp} />
          </g>
        );
      })}
      {js.map((j) => {
        const n = j === 0 ? 1 : 5 * j, right = j % 2 === 1, big = j === 20;
        return <text key={`n${j}`} x={big ? -40 : right ? 188 : -28} y={yL(j) - 116} textAnchor={right || big ? "end" : "start"} fontFamily={FONT} fontWeight={700} fontSize={big ? 46 : 28} fill={big ? C.gold : col} opacity={big ? 0.95 : n === MILE[w] ? 0.95 : 0.4}>{n}</text>;
      })}
      {ks.map((k) => <path key={`b${k}`} d={FB[k]} fill="#111720" />)}
      {ks.map((k) => <path key={`r${k}`} d={RAIL[k]} fill="none" stroke="#2f3846" strokeWidth={3} strokeLinecap="round" strokeLinejoin="round" />)}
      {ks.map((k) => (
        <g key={`n${k}`}>
          <path d={FP[k]} fill="none" stroke={col} strokeWidth={9} strokeOpacity={0.14 * neon} strokeLinejoin="round" />
          <path d={FP[k]} fill="none" stroke={col} strokeWidth={2.6} strokeOpacity={0.25 + 0.7 * neon} strokeLinejoin="round" />
        </g>
      ))}
      {k1 >= 19 && (
        <g>
          <rect x={-330} y={top} width={330} height={TH} fill="#111720" />
          <line x1={-330} y1={top} x2={0} y2={top} stroke={col} strokeWidth={9} strokeOpacity={0.14 * neon} />
          <line x1={-330} y1={top} x2={0} y2={top} stroke={col} strokeWidth={2.6} strokeOpacity={0.25 + 0.7 * neon} />
          <rect x={-200} y={top - 160} width={56} height={160} fill="#0d1118" stroke="#2f3846" strokeWidth={3} />
          <rect x={-340} y={top - 292} width={700} height={42} fill="#0c1016" />
          <rect x={-58} y={top - 294} width={84} height={46} fill={mixHex("#1a1408", "#fff3c4", hatch)} />
        </g>
      )}
    </g>
  );
};

/* ───────── детали полос ───────── */
const TreadLight: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < 0.8 || ts > WINT + 0.5) return null;
  const n = Math.floor((ts - 0.8) / DSTEP_T + 1e-6), tn = 0.8 + n * DSTEP_T, a = Math.exp(-(ts - tn) / 0.22), p = pos(fDis(tn)), xr = p.xr + 20;
  if (xr < 0 || xr > RUN) return null;
  const i = Math.floor(xr / SW) + 1, x0 = sx0(p.k), y = yL(p.k) - i * SH, xa = x0 + p.dir * (i - 1) * SW, xb = x0 + p.dir * i * SW;
  return (
    <g>
      <line x1={xa} y1={y} x2={xb} y2={y} stroke={COL.dis} strokeWidth={12} strokeOpacity={0.28 * a} strokeLinecap="round" />
      <line x1={xa} y1={y} x2={xb} y2={y} stroke="#e4f2ff" strokeWidth={3} strokeOpacity={0.9 * a} strokeLinecap="round" />
    </g>
  );
};
const CROWN = "M -17 13 L -20 -9 L -9 2 L 0 -14 L 9 2 L 20 -9 L 17 13 Z";
const Crown: React.FC<{ ts: number; gray: number }> = ({ ts, gray }) => {
  if (ts < 11.5) return null;
  const s0 = egoAt(11.5), h = headPos(s0.pose, s0.x, s0.y, s0.face, SC), u = clamp((ts - 11.5) / 0.55, 0, 1);
  const x = lerp(h.x, 100, eo(u)), y = lerp(h.y - 17, -846, ei(u)) - 70 * Math.sin(Math.PI * Math.min(u * 1.1, 1)) * (1 - u * 0.3);
  return <g transform={`translate(${x} ${y}) rotate(${lerp(-30, -200, eo(u))}) scale(${SC})`}><path d={CROWN} fill={mixHex("#f5c542", "#5d6470", gray)} stroke="#7a5a12" strokeWidth={2.5} strokeLinejoin="round" /></g>;
};
const FlyCap: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < CAPT || ts > 23.6) return null;
  const s0 = motAt(CAPT), h = headPos(s0.pose, s0.x, s0.y, s0.face, SC), t = ts - CAPT;
  const x = h.x - 160 * eo(t / 1.0) - 30 * t, y = h.y - 18 - 56 * Math.sin(Math.PI * clamp(t / 0.7, 0, 1)) + 1100 * Math.max(0, t - 0.5) ** 2;
  return (
    <g opacity={1 - eio((t - 1.4) / 0.6)} transform={`translate(${x} ${y}) rotate(${-480 * t}) scale(${-SC} ${SC})`}>
      <g fill={C.gold} stroke="#7a4f0e" strokeWidth={2.5} strokeLinejoin="round"><path d="M -23 0 A 23 23 0 0 1 23 -2 Z" /><path d="M 16 -3 L 44 1 L 42 5 L 16 3 Z" /></g>
    </g>
  );
};
const Gust: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < 20.95 || ts > 21.9) return null;
  return <g>{Array.from({ length: 7 }, (_, i) => { const u = (ts - 20.95 - i * 0.06) / 0.45; if (u < 0 || u > 1) return null; const x = lerp(300, -90, u), y = MG - 150 + i * 16; return <line key={i} x1={x} y1={y} x2={x + 46} y2={y + 4} stroke="#cfe0ff" strokeWidth={2} opacity={0.4 * Math.sin(Math.PI * u)} strokeLinecap="round" />; })}</g>;
};
const sparkAmt = (ts: number) => (ts < 28 ? 0 : ts < OSTUM ? eio((ts - 28) / 4) : ts < 40.8 ? 0.45 : ts < 41.7 ? 1.4 * (1 - (ts - 40.8) / 0.9) : 0);
const Sparks: React.FC<{ ts: number; cs: CS }> = ({ ts, cs }) => {
  const amt = sparkAmt(ts);
  if (amt <= 0.01) return null;
  return (
    <g>
      {Array.from({ length: 12 }, (_, i) => {
        const q = ts * 1.8 + i / 12, ph = q % 1, sd = `${i}_${Math.floor(q)}`;
        const ox = (random(`${sd}x`) - 0.5) * 50, oy = -20 - random(`${sd}y`) * 70, vx = (random(`${sd}vx`) - 0.5) * 170, vy = -60 - random(`${sd}vy`) * 120;
        const x = cs.x + ox + vx * ph * 0.5, y = cs.y + oy + vy * ph * 0.5 + 130 * ph * ph;
        return <line key={i} x1={x} y1={y} x2={x - vx * 0.035} y2={y - (vy + 260 * ph) * 0.035} stroke="#ff6a3d" strokeWidth={2.2} strokeLinecap="round" opacity={Math.min(1, amt) * (1 - ph)} />;
      })}
    </g>
  );
};
const Beam: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < WINT - 0.05) return null;
  const top = yL(20), b = eo((ts - WINT + 0.04) / 0.12) * (0.7 + 0.3 * Math.exp(-(ts - WINT) / 0.4));
  return <polygon points={`-58,${top - 250} 26,${top - 250} 74,${top} -110,${top}`} fill="url(#beamG)" opacity={b} />;
};

/* ───────── текст ───────── */
const Pop: React.FC<{ ts: number; a: number; b: number; x: number; y: number; text: string; size: number; fill?: string; glow?: string; anchor?: "start" | "middle" }> = ({ ts, a, b, x, y, text, size, fill = "#ffffff", glow, anchor = "middle" }) => {
  if (ts < a || ts > b) return null;
  const age = ts - a, k = lerp(1.45, 1, backOut(age / 0.24)), op = clamp(age / 0.05, 0, 1) * clamp((b - ts) / 0.15, 0, 1);
  const sh = age < 0.25 ? 1 - age / 0.25 : 0, fr = Math.floor(ts * 60), jx = (random(`px${fr}${a}`) - 0.5) * 10 * sh, jy = (random(`py${fr}${a}`) - 0.5) * 8 * sh;
  const T = (p: React.SVGProps<SVGTextElement>) => <text textAnchor={anchor} fontFamily={FONT} fontWeight={700} fontSize={size} strokeLinejoin="round" {...p}>{text}</text>;
  return (
    <g opacity={op} transform={`translate(${x + jx} ${y + jy}) scale(${k})`}>
      {glow && <T fill="none" stroke={glow} strokeWidth={size * 0.42} strokeOpacity={0.16} />}
      {glow && <T fill="none" stroke={glow} strokeWidth={size * 0.2} strokeOpacity={0.3} />}
      <T fill={fill} stroke="#05070a" strokeWidth={size * 0.13} paintOrder="stroke" />
    </g>
  );
};
const STAMPS: [Who, number, string, number][] = [["ego", 13.1, "GAVE UP", 40], ["mot", 25.0, "QUIT", 58], ["obs", BURN, "BURNED OUT", 34]];
const Stamp: React.FC<{ ts: number; t: number; txt: string; fs: number; x: number; y: number; c: string }> = ({ ts, t, txt, fs, x, y, c }) => {
  if (ts < t) return null;
  const k = lerp(1.7, 1, eo((ts - t) / 0.16)), wdt = txt.length * 0.52 * fs + 30;
  return (
    <g opacity={eo((ts - t) / 0.06)} transform={`translate(${x} ${y}) rotate(-8) scale(${k})`}>
      <rect x={-wdt / 2} y={-fs * 0.74} width={wdt} height={fs * 1.12} rx={8} fill="#05070a" fillOpacity={0.65} stroke={c} strokeWidth={5} />
      <text x={0} y={fs * 0.27} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={fs} letterSpacing={2} fill={c}>{txt}</text>
    </g>
  );
};

/* ───────── полоса ───────── */
const Lane: React.FC<{ w: Who; ts: number; tf: number; frame: number }> = ({ w, ts, tf, frame }) => {
  const box = laneBox(w, ts), cs = AT[w](ts), cam = laneCam(w, ts, frame, box, cs.x);
  const mid = box.top + box.h / 2, cxs = box.x0 + box.w / 2, z = cam.z;
  const world = `translate(${cxs + cam.sx} ${mid + cam.sy}) rotate(${cam.rot}) scale(${z}) translate(${-cam.cx} ${-cam.cy})`;
  const ws = (x: number, y: number) => ({ x: cxs + cam.sx + (x - cam.cx) * z, y: mid + cam.sy + (y - cam.cy) * z });
  const halfH = box.h / 2 / z + 80, k0 = clamp(Math.floor(-(cam.cy + halfH) / FH) - 1, 0, 20), k1 = clamp(Math.ceil(-(cam.cy - halfH) / FH) + 1, 0, 20);
  const gray = grayOf(w, ts), col = colOf(w, ts), neon = neonOf(w, ts), ca = caOf(w, ts), wear = wearOf(w, ts), fl = flashOf(ts);
  const vig = kv(ts, VIG[w]), vin = kv(ts, VIN[w]), dark = clamp(darkOf(w, ts), 0, 1);
  const redT = w === "obs" ? (ts > 28 && ts < 41.6 ? 0.035 + 0.035 * Math.sin(ts * 6.3) + (ts > 40.8 ? 0.12 : 0) : 0) : 0;
  const imp = w === "obs" && frame >= rf(40.8) && frame < rf(40.8) + 2;
  const stick = (c: string, glow: number, op = 1, dx = 0, simple = false, s: CS = cs, wr: Wear = wear) => (
    <Stick x={s.x + dx} y={s.y} pose={s.pose} face={s.face} rot={s.rot ?? 0} sc={SC} color={c} glow={glow} opacity={op * (s.op ?? 1)} t={tf} wear={simple ? null : wr} faceless
      emo={simple ? undefined : { tremble: s.trem ?? 0 }} live={simple ? 0 : s.live ?? 1} liveSpeed={s.ls ?? 1} />
  );
  const fu = w === "dis" ? 0 : focusU(w, ts), ls = 1 + 0.4 * fu, ps = 1 + fu;
  const lblOp = w === "dis" ? 1 - clamp((ts - EXP) / 0.25, 0, 1) : 1;
  const eh = w === "ego" ? ws(cs.x, cs.y - 120 * SC) : null;
  return (
    <g>
      <defs>
        <clipPath id={`lc_${w}`}><rect x={box.x0} y={box.top} width={box.w} height={box.h} /></clipPath>
        <radialGradient id={`vg_${w}`} cx="0.5" cy="0.5" r="0.75"><stop offset={vin} stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={vig} /></radialGradient>
      </defs>
      <g clipPath={`url(#lc_${w})`}>
        <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#0a0e15" />
        <g transform={world}>
          <Shaft w={w} ts={ts} k0={k0} k1={k1} col={col} neon={neon} />
          {w === "dis" && <TreadLight ts={ts} />}
          {w === "dis" && <Beam ts={ts} />}
          {w === "ego" && <Crown ts={ts} gray={gray} />}
          {w === "mot" && <Gust ts={ts} />}
          {w === "mot" && <FlyCap ts={ts} />}
          {w === "dis" && ts > EXP && (() => { const o = obsAt(ts); return <g opacity={0.85 * eo((ts - EXP - 0.1) / 0.35)}>{stick(colOf("obs", ts), 0.3, 1, 0, false, o, "band")}</g>; })()}
          <ellipse cx={cs.x} cy={cs.y - 40} rx={62} ry={88} fill={`url(#ha_${w})`} opacity={0.32 * Math.min(neon, 1) * (1 - 0.7 * gray) * (cs.op ?? 1)} />
          {w === "obs" && <Sparks ts={ts} cs={cs} />}
          {ca > 0 && stick("#ff1f4b", 0, 0.55, ca, true)}
          {ca > 0 && stick("#22e6ff", 0, 0.55, -ca, true)}
          {stick(col, w === "dis" && ts > WINT ? 1.6 : 1)}
          {imp && <g><rect x={-3000} y={-6000} width={8000} height={9000} fill="#ffffff" />{stick("#000", 0, 1, 0, true)}</g>}
        </g>
        {dark > 0.01 && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#000" opacity={dark} />}
        {fl > 0.01 && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#cfe0ff" opacity={0.07 * fl} />}
        {redT > 0.01 && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#ff1a1a" opacity={redT} />}
        <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill={`url(#vg_${w})`} />
        {gray > 0 && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#0b0d11" opacity={0.45 * gray} />}
        {lblOp > 0 && (
          <g opacity={lblOp}>
            <rect x={box.x0} y={LT} width={box.w} height={130 * ls} fill="url(#topG)" />
            <text x={cxs} y={LT + 40 * ls} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={25 * ls} letterSpacing={2} fill={col} stroke="#05070a" strokeWidth={6} paintOrder="stroke">{NAME[w]}</text>
            <text x={cxs} y={LT + 92 * ls} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={46 * ls} fill={mixHex("#ffffff", "#8d99a6", gray)} stroke="#05070a" strokeWidth={8} paintOrder="stroke">
              {Math.max(1, Math.floor(FOF[w](ts) + 1e-6))}<tspan fontSize={20 * ls} fill="#8d99a6">/100</tspan>
            </text>
          </g>
        )}
        {STAMPS.filter(([sw]) => sw === w).map(([, t, txt, fs]) => <Stamp key={txt} ts={ts} t={t} txt={txt} fs={fs * lerp(1, 2.1, fu)} x={cxs - 70 * fu} y={lerp(LT + 0.4 * LH, 780, fu)} c="#EF4444" />)}
        {eh && <Pop ts={ts} a={8.65} b={10.4} x={cxs - 40 * fu} y={eh.y - 110 * ps} text="TOO EASY" size={40 * ps} />}
        {eh && <Pop ts={ts} a={9.0} b={10.4} x={cxs - 40 * fu} y={eh.y - 62 * ps} text="ANYWAY" size={40 * ps} fill={COL.ego} />}
      </g>
    </g>
  );
};

/* ───────── разделители, правая полоса-высотомер, шапка, финал ───────── */
const Seps: React.FC<{ ts: number }> = ({ ts }) => {
  const o = 1 - Math.max(...LANES.map((w) => clamp(focusU(w, ts) * 3, 0, 1))), go = ts >= 0.38 ? Math.exp(-(ts - 0.38) / 0.25) : 0;
  if (o <= 0) return null;
  return (
    <g opacity={o}>
      <rect x={LX} y={LT - 2} width={RX - LX} height={4} fill="#05070a" />
      {[0, 1, 2, 3, 4].map((i) => {
        const x = LX + LW * i;
        return (
          <g key={i}>
            <rect x={x - 3} y={LT} width={6} height={LH} fill="#05070a" />
            <line x1={x} y1={LT} x2={x} y2={1920} stroke="#cfe0ff" strokeWidth={9} opacity={0.05 + 0.25 * go} />
            <line x1={x} y1={LT} x2={x} y2={1920} stroke="#9fb3cc" strokeWidth={1.6} opacity={0.25 + 0.6 * go} />
          </g>
        );
      })}
    </g>
  );
};
const Strip: React.FC<{ ts: number }> = ({ ts }) => {
  const storm = stormOf(ts), fl = flashOf(ts);
  const fy = (f: number) => 1560 - 12 * f;
  return (
    <g>
      <rect x={RX} y={LT} width={1080 - RX} height={LH} fill="#05070b" />
      {fl > 0.01 && <rect x={RX} y={LT} width={1080 - RX} height={LH} fill="#cfe0ff" opacity={0.14 * fl} />}
      {storm > 0.01 && Array.from({ length: 22 }, (_, i) => { const x = RX + 12 + random(`sx${i}`) * 140, y = LT + ((ts * 900 + random(`sy${i}`) * LH) % LH); return <line key={i} x1={x} y1={y} x2={x - 6} y2={y + 26} stroke="#8fa6c4" strokeWidth={1.6} opacity={0.28 * storm} />; })}
      <line x1={1000} y1={fy(100)} x2={1000} y2={fy(0)} stroke="#222a36" strokeWidth={4} strokeLinecap="round" />
      {[0, 25, 50, 75, 100].map((f) => <line key={f} x1={990} y1={fy(f)} x2={1010} y2={fy(f)} stroke="#2c3644" strokeWidth={3} />)}
      {LANES.map((w, i) => {
        let f = FOF[w](ts), op = 1;
        if (w === "ego" && ts > 11.5) { f = 25 * (1 - ei((ts - 11.5) / 1.1)); op = 1 - eio((ts - 12.2) / 0.5); }
        const x = 1000 + (i - 1.5) * 12, c = colOf(w, ts);
        return <g key={w} opacity={op}><circle cx={x} cy={fy(f)} r={14} fill={c} opacity={0.22} /><circle cx={x} cy={fy(f)} r={6.5} fill={c} /></g>;
      })}
    </g>
  );
};
const Hud: React.FC<{ ts: number }> = ({ ts }) => {
  const out = 1 - eio((ts - TXT) / 0.35);
  if (out <= 0) return null;
  const k = lerp(1.16, 1, backOut(ts / 0.4)), secs = Math.min(ts, WINT) * 25, mm = Math.floor(secs / 60), ss = Math.floor(secs % 60);
  const n = Math.max(1, Math.floor(Math.max(FE(ts), FM(ts), fObs(ts), fDis(ts)) + 1e-6)), win = ts >= WINT, fk = win ? lerp(1.45, 1, backOut((ts - WINT) / 0.35)) : 1;
  return (
    <g opacity={out}>
      <rect x={0} y={150} width={1080} height={150} fill="url(#hudG)" />
      <g transform={`translate(470 228) scale(${k})`}>
        <text x={0} y={0} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={66} letterSpacing={1} fill="#ffffff" stroke="#05070a" strokeWidth={10} paintOrder="stroke">REACH FLOOR <tspan fill={C.gold}>100</tspan></text>
      </g>
      <text x={30} y={284} fontFamily={FONT} fontWeight={700} fontSize={22} letterSpacing={3} fill="#8d99a6">TIME</text>
      <text x={98} y={286} fontFamily={FONT} fontWeight={700} fontSize={34} fill="#e8edf3" stroke="#05070a" strokeWidth={6} paintOrder="stroke">{`${pad2(mm)}:${pad2(ss)}`}</text>
      <g transform={`translate(${RX} 286) scale(${fk})`}>
        <text x={0} y={0} textAnchor="end" fontFamily={FONT} fontWeight={700} fontSize={40} fill={win ? C.gold : "#ffffff"} stroke="#05070a" strokeWidth={7} paintOrder="stroke">
          <tspan fontSize={22} letterSpacing={3} fill="#8d99a6">FLOOR </tspan>{n}
        </text>
      </g>
    </g>
  );
};
const FINAL: [number, string, string, number][] = [[TXT, "EGO", " STOPS EARLY.", 56], [TXT + 0.4, "MOTIVATION", " FADES IN THE DARK.", 56], [TXT + 0.8, "OBSESSION", " BURNS OUT AT 88.", 56], [TXT + 1.25, "DISCIPLINE", " FINISHES.", 76]];
const FW: Who[] = ["ego", "mot", "obs", "dis"];
const Finale: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < WINT - 0.02) return null;
  const fl = ts < WINT + 1 ? 0.85 * Math.exp(-(ts - WINT) / 0.18) : 0;
  return (
    <g>
      {fl > 0.01 && <rect x={0} y={0} width={1080} height={1920} fill="#fff8e1" opacity={fl} />}
      <Stamp ts={ts} t={WINT + 0.05} txt="1ST • WINNER" fs={74} x={470} y={640} c={C.gold} />
      {ts > TXT && <rect x={0} y={0} width={1080} height={1920} fill="#05070a" opacity={0.76 * eo((ts - TXT) / 0.35)} />}
      {FINAL.map(([a, first, rest2, size], i) => {
        if (ts < a) return null;
        const age = ts - a, k = lerp(1.45, 1, backOut(age / 0.24)), last = i === 3, c = COL[FW[i]];
        const T = (p: React.SVGProps<SVGTextElement>) => <text textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={size} strokeLinejoin="round" {...p}><tspan fill={c}>{first}</tspan><tspan fill={last ? c : "#ffffff"}>{rest2}</tspan></text>;
        return (
          <g key={i} opacity={clamp(age / 0.05, 0, 1)} transform={`translate(470 ${830 + i * 86 + (last ? 30 : 0)}) scale(${k})`}>
            {last && <T stroke={c} strokeWidth={size * 0.42} strokeOpacity={0.16} />}
            {last && <T stroke={c} strokeWidth={size * 0.2} strokeOpacity={0.3} />}
            <T stroke="#05070a" strokeWidth={size * 0.13} paintOrder="stroke" />
          </g>
        );
      })}
    </g>
  );
};

/* ───────── звук: шаги, бег, дыхание, гроза, саб-бас, тишина ───────── */
type SF = [number, string, number, number, number?, number?, number?]; // t, файл, громкость, длительность, скорость, fade-in, fade-out
const loopS = (file: string, t0: number, t1: number, vol: number, rate: number, len: number, fin = 0.25, fout = 0.25): SF[] => {
  const seg = len / rate, out: SF[] = [];
  for (let t = t0; t < t1 - 0.05; t += seg) out.push([t, file, vol, Math.min(seg, t1 - t), rate, t === t0 ? fin : 0, t + seg >= t1 - 0.05 ? fout : 0]);
  return out;
};
const RUNS = "minds/run_stairs.mp3", STEP = "minds/step_heavy.mp3", PANT = "minds/panting.mp3", WIND = "minds/wind_rain.mp3", THN = "minds/thunder.mp3";
const THUD = "minds/punch_thud.mp3", LND = "mindset/real_land.wav", SUBB = "minds/sub_big.wav", SUBM = "minds/sub_mid.wav", SUBS = "minds/sub_soft.wav";
const STEPS: SF[] = Array.from({ length: 121 }, (_, n) => { const t = 0.8 + n * DSTEP_T; return [t, STEP, n === 120 ? 0.75 : t > EXP ? 0.5 : 0.3, 0.62, 0.92 + 0.16 * random(`st${n}`)] as SF; });
const SFX: SF[] = [
  [0.0, SUBM, 0.65, 0.9], [0.0, "minds/whoosh.mp3", 0.45, 0.6], [0.38, SUBB, 1.0, 1.5], [0.38, THUD, 0.55, 0.5],
  ...loopS(RUNS, 0.45, 7.7, 0.5, 1.0, 3.03), ...loopS(RUNS, 7.6, 19.9, 0.36, 1.08, 3.03), ...loopS(RUNS, 19.8, 31.2, 0.3, 1.0, 3.03), ...loopS(RUNS, 31.1, 34.4, 0.2, 0.82, 3.03),
  ...STEPS,
  ...loopS(PANT, 6.9, 10.4, 0.5, 1, 3.03, 0.4, 0.5), [8.45, LND, 0.35, 0.5],
  [11.38, "minds/gasp.mp3", 0.55, 0.9], [11.48, "minds/tumble.mp3", 0.95, 1.65], [11.5, SUBM, 0.85, 0.9], [11.52, THUD, 0.55, 0.5], [11.72, THUD, 0.45, 0.5], [11.9, THUD, 0.35, 0.5],
  [12.95, THUD, 0.22, 0.5, 0.7], [13.1, SUBB, 0.9, 1.5], [13.1, THUD, 0.5, 0.5],
  [7.85, "minds/whoosh.mp3", 0.5, 0.6], [7.85, SUBS, 0.45, 0.7], [13.75, "minds/whoosh.mp3", 0.35, 0.6, 1.2], [19.75, "minds/whoosh.mp3", 0.5, 0.6],
  [25.6, "minds/whoosh.mp3", 0.35, 0.6, 1.2], [31.0, "minds/whoosh.mp3", 0.5, 0.6], [31.0, SUBS, 0.45, 0.7],
  [19.9, "minds/light_off.mp3", 0.85, 1.23], [19.9, SUBS, 0.55, 0.7], [20.4, THN, 1.0, 2.5], [20.4, SUBB, 0.9, 1.5],
  ...loopS(WIND, 20.25, 26.3, 0.42, 1, 6.03, 0.4, 0.3), ...loopS(WIND, 26.0, 43.3, 0.26, 1, 6.03, 0.3, 0.3), ...loopS(WIND, 43.0, 49.0, 0.16, 1, 6.03, 0.3, 0.45),
  [20.55, "minds/gasp.mp3", 0.7, 0.9], [21.2, "minds/whoosh.mp3", 0.7, 0.6], [21.27, "minds/whoosh.mp3", 0.35, 0.6, 0.8], [21.8, "minds/body_slide.mp3", 0.45, 1.2], [22.45, LND, 0.4, 0.5],
  [23.6, THN, 0.55, 2.5], [25.0, SUBB, 0.85, 1.5], [25.0, THUD, 0.45, 0.5], [27.0, THN, 0.45, 2.5],
  ...loopS(PANT, 28.0, 41.0, 0.42, 1, 3.03, 0.6, 0.4), [28.4, "minds/sparks.mp3", 0.3, 1.6], [30.1, "minds/sparks.mp3", 0.32, 1.6], [31.9, "minds/sparks.mp3", 0.32, 1.6], [33.2, "minds/sparks.mp3", 0.3, 1.6],
  [33.5, THN, 0.45, 2.5], [OSTUM, THUD, 0.85, 0.5], [OSTUM + 0.05, LND, 0.6, 0.5], [OSTUM, SUBM, 0.85, 0.9],
  ...loopS("minds/crawl_drag.mp3", CR0, CR1, 0.62, 1, 2.51), [38.2, THN, 0.4, 2.5],
  [40.8, "minds/gasp.mp3", 1.0, 0.9], [40.8, SUBB, 1.0, 1.5], [40.82, "mindset/crack.mp3", 0.55, 1.2], [41.4, LND, 0.6, 0.5], [41.42, THUD, 0.5, 0.5],
  [41.3, "minds/heart_slow.wav", 0.95, 6.0], [BURN, SUBM, 0.8, 0.9], [BURN, THUD, 0.4, 0.5],
  [EXP, "minds/whoosh.mp3", 0.7, 0.6], [EXP, SUBS, 0.6, 0.7], [45.4, THN, 0.35, 2.5], [47.5, THN, 0.3, 1.4],
  [WINT, SUBB, 1.0, 1.5], [WINT, "minds/whoosh.mp3", 0.6, 0.6], [WINT + 0.02, THUD, 0.45, 0.5],
  [TXT, SUBS, 0.7, 0.7], [TXT + 0.4, SUBS, 0.7, 0.7], [TXT + 0.8, SUBS, 0.7, 0.7], [TXT + 1.25, SUBB, 1.0, 1.5], [TXT + 1.5, "minds/heart_slow.wav", 0.5, 2.2],
];
const Sound: React.FC = () => (
  <>
    {SFX.map(([t, file, vol, dur, rate, fin, fout], i) => {
      const a = rf(t), d = Math.max(1, rf(t + dur) - a);
      const v = (f: number) => vol * (fin ? clamp(f / (fin * 60), 0, 1) : 1) * (fout ? clamp((d - f) / (fout * 60), 0, 1) : 1);
      return <Sequence key={i} from={a} durationInFrames={d}><Audio src={staticFile(`sfx/${file}`)} volume={fin || fout ? v : vol} playbackRate={rate ?? 1} /></Sequence>;
    })}
  </>
);

/* ───────── кадр ───────── */
export const Minds03: React.FC = () => {
  const frame = useCurrentFrame(), tf = frame / VT, ts = tf / SEC, g = shakeOf(GSHAKE, ts, frame, "g");
  return (
    <AbsoluteFill style={{ background: "#05070a" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ display: "block" }}>
        <defs>
          <radialGradient id="lampG" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#dfe8ff" stopOpacity={0.5} /><stop offset="1" stopColor="#dfe8ff" stopOpacity={0} /></radialGradient>
          {LANES.map((w) => <radialGradient key={w} id={`ha_${w}`} cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={COL[w]} stopOpacity={0.55} /><stop offset="1" stopColor={COL[w]} stopOpacity={0} /></radialGradient>)}
          <linearGradient id="topG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070a" stopOpacity={0.85} /><stop offset="1" stopColor="#05070a" stopOpacity={0} /></linearGradient>
          <linearGradient id="hudG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070a" stopOpacity={0} /><stop offset="0.35" stopColor="#05070a" stopOpacity={0.7} /><stop offset="1" stopColor="#05070a" stopOpacity={0.7} /></linearGradient>
          <linearGradient id="fogG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070a" stopOpacity={0} /><stop offset="1" stopColor="#05070a" stopOpacity={0.92} /></linearGradient>
          <linearGradient id="beamG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#fff7d6" stopOpacity={0.9} /><stop offset="1" stopColor="#fff7d6" stopOpacity={0.12} /></linearGradient>
        </defs>
        <g transform={`translate(${g.sx} ${g.sy})`}>
          <Strip ts={ts} />
          {drawOrder(ts).map((w) => <Lane key={w} w={w} ts={ts} tf={tf} frame={frame} />)}
          <Seps ts={ts} />
          <rect x={0} y={1420} width={1080} height={500} fill="url(#fogG)" />
          <Hud ts={ts} />
          <Pop ts={ts} a={0.38} b={1.05} x={470} y={980} text="GO" size={150} glow="#ffffff" />
          <Finale ts={ts} />
        </g>
      </svg>
      <Sound />
    </AbsoluteFill>
  );
};
