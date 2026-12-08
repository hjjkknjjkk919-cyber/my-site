/** 5 MINDS · EP 03 v2 — «WHO REACHES FLOOR 100?». 4 вертикальные лестничные шахты: ANGER · MOTIVATION · OBSESSION · DISCIPLINE.
 * Темп = характер. DISCIPLINE — ровно, 1 шаг = 1 ступень, не спеша. MOTIVATION — рвёт через ступень, выдыхается; на 45 гаснет свет,
 * ветер срывает кепку, садится на ступень → QUIT. OBSESSION — бежит без остановки, суставы искрят, на 82 цепляет носком ребро,
 * падает на руки, ползёт, на 88 руки подламываются → BURNED OUT. ANGER — идёт раздражённо; на 60 запертая решётка:
 * дёргает, ищет ключ, бьёт ногой → срыв (краснеет), срывает решётку с петель, тяжело поднимает над головой и швыряет вниз
 * по маршу (решётка кувыркается по ступеням — физика твёрдого тела), дальше «машина» через 3 ступени → 1-я на 100.
 * Все ноги — IK точно на проступи; все действия: замах (вес) → удар → отскок. Музыки нет (пользователь ставит свою), только SFX. */
import React from "react";
import { AbsoluteFill, Audio, Sequence, random, staticFile, useCurrentFrame } from "remotion";
import { C, FONT, Limb, clamp, lerp, mixHex } from "../mindset/kit";
import { VT, sm } from "./core";
import { KV, ei, eio, eo, kv, noise } from "./ep01";
import {
  Gait, NFL, NST, P, PLACES, Place, RP, RUN, Rig, SC, SH, SOLE, SW, Shaft3, Wear3, armIk, gaitFloor, headW, ik, legFK,
  makeGait, sx0, treadY, walkPose, yL,
} from "./stairs3";

/* ───────── время ───────── */
const SEC = 30;
const END = 53.4, TXT = 47.3, ASK = 49.4;
export const MINDS03V2_FRAMES = Math.ceil(END * SEC * VT);
const rf = (s: number) => Math.round(s * SEC * VT);
const backOut = (u: number) => { const x = clamp(u, 0, 1), c1 = 1.25; return 1 + (c1 + 1) * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const pad2 = (n: number) => `${n < 10 ? "0" : ""}${n}`;
const r2d = 180 / Math.PI;

/* ───────── полосы ───────── */
type Who = "ang" | "mot" | "obs" | "dis";
const LANES: Who[] = ["ang", "mot", "obs", "dis"];
const COL: Record<Who, string> = { ang: "#E9E2DA", mot: "#F5B83D", obs: "#EF4444", dis: "#4DA3FF" };
const RAGE = "#FF3B1F";
const NAME: Record<Who, string> = { ang: "ANGER", mot: "MOTIVATION", obs: "OBSESSION", dis: "DISCIPLINE" };
const DEAD = "#4d5462";
const LX = 0, LW = 270, LT = 0, LH = 1920;
type Box = { x0: number; top: number; w: number; h: number };
/** Окна «на весь экран»: срыв/кульминация героя. */
const FOC: Record<Who, [number, number][]> = { mot: [[11.55, 16.35]], obs: [[18.85, 26.6]], ang: [[26.85, 33.4], [38.1, 42.0]], dis: [[44.2, 47.0]] };
const focusU = (w: Who, ts: number) => { let u = 0; for (const [a, b] of FOC[w]) u = Math.max(u, eio((ts - a) / 0.5) * (1 - eio((ts - b) / 0.5))); return u; };
const laneBox = (w: Who, ts: number): Box => {
  const b = { x0: LX + LW * LANES.indexOf(w), top: LT, w: LW, h: LH }, u = focusU(w, ts);
  if (u <= 0) return b;
  return { x0: lerp(b.x0, 0, u), top: lerp(LT, 0, u), w: lerp(LW, 1080, u), h: lerp(LH, 1920, u) };
};
const drawOrder = (ts: number): Who[] => {
  const o = [...LANES].sort((a, b) => focusU(a, ts) - focusU(b, ts));
  let i0 = 0;
  o.forEach((w, i) => { if (focusU(w, ts) > 0.999) i0 = i; });
  return o.slice(i0);
};

/* ───────── «актёрская» поза: таз, ступни (мир), руки (углы или точка кисти); L/R — физические ноги/руки ───────── */
type Ft = { x: number; y: number; toe?: number; ank?: number };
type Arm = Limb | { hx: number; hy: number };
type Act = { x: number; y: number; face: number; lean: number; head: number; rot?: number; fL: Ft; fR: Ft; aL: Arm; aR: Arm };
const isLimb = (a: Arm): a is Limb => Array.isArray(a);
const solve = (a: Act): RP => {
  const s = a.face >= 0 ? 1 : -1;
  const leg = (f: Ft) => { const l = ik(((f.x - a.x) * s) / SC, (f.y - a.y) / SC); return { l, ank: f.ank ?? l[0] - l[1] + (f.toe ?? 0) }; };
  const arm = (q: Arm): Limb => (isLimb(q) ? q : armIk(a.x, a.y, s, a.lean, q.hx, q.hy));
  const L = leg(a.fL), Rr = leg(a.fR), nr = s > 0;
  return {
    x: a.x, y: a.y, face: s, rot: a.rot ?? 0, lean: a.lean, head: a.head,
    legN: nr ? Rr.l : L.l, legF: nr ? L.l : Rr.l, ankN: nr ? Rr.ank : L.ank, ankF: nr ? L.ank : Rr.ank,
    armN: arm(nr ? a.aR : a.aL), armF: arm(nr ? a.aL : a.aR),
  };
};
const mixAct = (a: Act, b: Act, u: number): Act => {
  if (u <= 0) return a;
  if (u >= 1) return b;
  const ra = solve(a), rb = solve(b), L = (p: number, q: number) => p + (q - p) * u;
  const ank = (r: RP, right: boolean) => ((r.face > 0) === right ? r.ankN : r.ankF);
  const arm = (r: RP, right: boolean) => ((r.face > 0) === right ? r.armN : r.armF);
  const ft = (fa: Ft, fb: Ft, right: boolean): Ft => ({ x: L(fa.x, fb.x), y: L(fa.y, fb.y), ank: L(ank(ra, right), ank(rb, right)) });
  const am = (qa: Arm, qb: Arm, right: boolean): Arm => {
    if (!isLimb(qa) && !isLimb(qb)) return { hx: L(qa.hx, qb.hx), hy: L(qa.hy, qb.hy) };
    const la = arm(ra, right), lb = arm(rb, right);
    return [L(la[0], lb[0]), L(la[1], lb[1])];
  };
  return {
    x: L(a.x, b.x), y: L(a.y, b.y), face: u < 0.5 ? a.face : b.face, lean: L(a.lean, b.lean), head: L(a.head, b.head), rot: L(a.rot ?? 0, b.rot ?? 0),
    fL: ft(a.fL, b.fL, false), fR: ft(a.fR, b.fR, true), aL: am(a.aL, b.aL, false), aR: am(a.aR, b.aR, true),
  };
};
type Key = [number, Act, ((u: number) => number)?];
const track = (keys: Key[], t: number): Act => {
  const b = trackRaw(keys, t), a = trackRaw(keys, t - 0.07), h = trackRaw(keys, t - 0.045);
  return { ...b, aL: a.aL, aR: a.aR, head: h.head };
};
function trackRaw(keys: Key[], t: number): Act {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t < keys[i][0]) {
    const [t0, a] = keys[i - 1], [t1, b, e] = keys[i];
    return mixAct(a, b, (e ?? eio)((t - t0) / (t1 - t0)));
  }
  return keys[keys.length - 1][1];
}
const fromWalk = (g: Gait, t: number): Act => {
  const p = walkPose(g, t), n = legFK(p, p.legN, p.ankN), f = legFK(p, p.legF, p.ankF), right = p.face > 0;
  const FN: Ft = { x: n.ax, y: n.ay, ank: p.ankN }, FF: Ft = { x: f.ax, y: f.ay, ank: p.ankF };
  return { x: p.x, y: p.y, face: p.face, lean: p.lean, head: p.head, fR: right ? FN : FF, fL: right ? FF : FN, aR: right ? p.armN : p.armF, aL: right ? p.armF : p.armN };
};
const on = (x: number, y: number): Ft => ({ x, y: y - SOLE, toe: 0 });
const lin = (u: number) => clamp(u, 0, 1);

type CS = { p: RP; floor: number; col: string; trem: number; wear: Wear3; glow: number; gray: number };

/* ═════════ DISCIPLINE: каждая ступень, ровный каденс, без рывков ═════════ */
const GD = makeGait(PLACES, 0.35, () => 1, PLACES.length - 1, 46.0, { hip: 0.95, lift: 10, swing: [0.2, 0.8], lean: 12, arm: 26, elbow: 24, turn: [1.7, 0.42] });
const disAt = (ts: number): CS => {
  const p = walkPose(GD, ts);
  if (ts > 46.05) { const b = Math.sin((ts - 46.05) * 2 * Math.PI * 0.35); p.lean += 1.3 * b; p.head += 1.0 * b; }
  return { p, floor: gaitFloor(GD, ts), col: COL.dis, trem: 0, wear: null, glow: ts > 46.0 ? 1.3 : 1, gray: 0 };
};

/* ═════════ MOTIVATION: рывок через ступень → выдохся → тьма, ветер, кепка → садится ═════════ */
const HM = PLACES.filter((p, n) => (n < 2 || p.i === 7 || p.i % (p.k < 4 ? 2 : 1) === 0 || p.i === NST) && (p.k < 4 || (p.k === 4 && p.i <= 4)));
const M_STOP = 11.8, M_OFF = 12.0, M_GUST = 12.45, M_QUIT = 15.75;
const GM = makeGait(HM, 0.3, (t) => lerp(2.3, 1.15, sm(t / 11)), HM.length - 1, M_STOP, { hip: 0.92, lift: 12, swing: [0.12, 0.74], lean: 18, arm: 34, elbow: 80, turn: [1.3, 0.3] });
const MS = fromWalk(GM, M_STOP + 0.02);
const M_UP: "fL" | "fR" = MS.fR.x > MS.fL.x ? "fR" : "fL", M_DN: "fL" | "fR" = M_UP === "fR" ? "fL" : "fR";
const S5 = P(4, 5), SEAT = { x: S5.x - 2, y: S5.y - 10 };
const M_KEYS: Key[] = (() => {
  const k0: Act = MS;
  const k1: Act = { ...MS, y: MS.y + 3, lean: 6, head: -22, aR: [26, 60], aL: [18, 50] };
  const k2: Act = { ...MS, x: MS.x - 5, y: MS.y + 1, lean: -8, head: -14, aR: [150, 25], aL: [-24, 20] };
  const k3: Act = { ...MS, y: MS.y + 5, lean: 18, head: 30, aR: [-2, 10], aL: [-4, 10] };
  const k4: Act = { ...k3, lean: 2, head: 12, aR: [0, 12], aL: [0, 12] };
  const k5: Act = { ...k4, face: -1 };
  const up = P(4, 4), dn = P(4, 3);
  const k6: Act = { ...k5, y: k5.y + 2, [M_UP]: { x: lerp(up.x, MS[M_DN].x + 3, 0.5), y: up.y - SOLE - 12, toe: 10 } } as Act;
  const k7: Act = { ...k5, y: k5.y + 3, [M_UP]: on(MS[M_DN].x + 3, dn.y) } as Act;
  const hand = { hx: S5.x + 14, hy: S5.y - 4 };
  const k8: Act = { ...k7, x: lerp(k7.x, SEAT.x, 0.45), y: lerp(k7.y, SEAT.y, 0.5), lean: 24, head: 14, aL: hand, aR: [24, 40] };
  const k9: Act = { ...k7, x: SEAT.x, y: SEAT.y, lean: 9, head: 10, aL: hand, aR: [10, 30] };
  const k10: Act = { ...k9, y: SEAT.y + 2.6 };
  const k11: Act = { ...k9 };
  const r11 = solve(k11), kn = legFK(r11, r11.legN, r11.ankN), kf = legFK(r11, r11.legF, r11.ankF);
  const k12: Act = { ...k9, lean: 34, head: 40, aL: { hx: kn.kx - 6, hy: kn.ky + 4 }, aR: { hx: kf.kx - 3, hy: kf.ky + 6 } };
  return [
    [M_STOP, k0], [M_OFF + 0.05, k0], [M_OFF + 0.28, k1, eo], [M_GUST, k1], [M_GUST + 0.3, k2, eo], [12.95, k2], [13.6, k3, eio],
    [13.92, k4], [14.0, k4], [14.01, k5, lin], [14.24, k6, eo], [14.42, k7, ei], [14.72, k8, eio], [15.02, k9, ei],
    [15.1, k10, eo], [15.24, k11, eio], [15.95, k12, eio],
  ];
})();
const motAt = (ts: number): CS => {
  const gray = eio((ts - M_QUIT - 0.1) / 0.7);
  if (ts < M_STOP) return { p: walkPose(GM, ts), floor: gaitFloor(GM, ts), col: COL.mot, trem: 0, wear: "cap", glow: 1, gray: 0 };
  const a = track(M_KEYS, ts);
  if (ts > 15.95) { const b = Math.sin((ts - 15.95) * 2 * Math.PI * 0.27); a.lean += 1.6 * b; a.head += 1.2 * b; }
  return { p: solve(a), floor: gaitFloor(GM, M_STOP), col: mixHex(COL.mot, DEAD, gray), trem: 0, wear: ts < M_GUST + 0.04 ? "cap" : null, glow: 1 - 0.6 * gray, gray };
};
/* кепка: сопротивление воздуха + порыв ветра + гравитация, кувыркается */
const CAP = (() => {
  const p0 = headW(solve(track(M_KEYS, M_GUST + 0.04)));
  let x = p0.x, y = p0.y - 24, vx = -150, vy = -260, a = 0, w = -9;
  const out: { x: number; y: number; a: number }[] = [], dt = 1 / 480;
  for (let n = 0; n <= 480 * 3; n++) {
    if (n % 8 === 0) out.push({ x, y, a });
    const t = n * dt, wx = -560 * Math.exp(-t / 0.8), wy = -70 * Math.exp(-t / 0.6), rx = wx - vx, ry = wy - vy, rv = Math.hypot(rx, ry);
    vx += 0.0032 * rv * rx * dt; vy += (700 + 0.0032 * rv * ry) * dt; x += vx * dt; y += vy * dt; w *= 0.999; a += w * dt;
  }
  return out;
})();
const FlyCap: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < M_GUST + 0.04 || ts > M_GUST + 3) return null;
  const s = CAP[Math.min(CAP.length - 1, Math.floor((ts - M_GUST - 0.04) * 60))];
  return (
    <g transform={`translate(${s.x} ${s.y}) rotate(${s.a * r2d}) scale(${SC})`} fill={C.gold} stroke="#7a4f0e" strokeWidth={2.5} strokeLinejoin="round">
      <path d="M -23 2 A 23 23 0 0 1 23 0 Z" /><path d="M 16 -1 L 44 3 L 42 7 L 16 5 Z" />
    </g>
  );
};
const Gust: React.FC<{ ts: number; x: number; y: number }> = ({ ts, x, y }) => {
  const a = ts - M_GUST;
  if (a < 0 || a > 1.6) return null;
  return (
    <g stroke="#b9c8dc" strokeLinecap="round" fill="none">
      {Array.from({ length: 9 }, (_, i) => {
        const u = (a * 1.6 + random(`gu${i}`)) % 1, yy = y - 40 - 150 * random(`gy${i}`), xx = x + 220 - u * 460;
        return <path key={i} d={`M ${xx} ${yy} q -30 ${-6 + 12 * random(`gq${i}`)} -70 0`} strokeWidth={2.4} opacity={0.5 * Math.sin(Math.PI * u) * (1 - a / 1.6)} />;
      })}
    </g>
  );
};

/* ═════════ OBSESSION: бег через ступень без остановки → носок цепляет ребро → руки → ползёт → руки подламываются ═════════ */
const HO = PLACES.filter((p, n) => (n < 2 || p.i === 7 || p.i % 2 === 0) && (p.k < 8 || (p.k === 8 && p.i <= 4)));
const GO = makeGait(HO, 0.3, (t) => lerp(1.55, 1.8, sm(t / 16)), HO.length - 1, 19.5, { hip: 0.92, lift: 12, swing: [0.12, 0.74], lean: 24, arm: 38, elbow: 85, turn: [1.25, 0.3] });
const NO = HO.length - 1;
const T_TRIP = GO.T[NO - 1] + 0.45 * (GO.T[NO] - GO.T[NO - 1]);
const CR0 = T_TRIP + 0.5;
const OK = 8, TL = 50 * SC, SLOPE = Math.atan2(SH, SW) * r2d;
const rX = (r: number) => sx0(OK) + r * SW;
const tTop = (r: number) => treadY(OK, rX(r));
type Pt = { x: number; y: number };
/** Голень лежит через ребро ступени, стопа (подъём вниз) касается нижней проступи — подбор углов по рельефу. */
const shinOf = (K: Pt): Ft => {
  const hitAt = (th: number) => {
    const c = Math.cos(th / r2d), si = Math.sin(th / r2d);
    for (let q = 0.12; q <= 1.001; q += 0.04) { const x = K.x - TL * c * q, y = K.y + TL * si * q + 3.4; if (y >= treadY(OK, x)) return true; }
    return false;
  };
  let th = 4;
  while (th < 70 && !hitAt(th + 0.5)) th += 0.5;
  const c = Math.cos(th / r2d), si = Math.sin(th / r2d), ax = K.x - TL * c, ay = K.y + TL * si;
  const clear = (fa: number) => {
    const cf = Math.cos(fa / r2d), sf = Math.sin(fa / r2d);
    for (const [lx, ly] of [[15.8, -3], [15.8, 5], [8, -3.5], [8, 5], [0, -4], [-7.8, 0]]) { const x = ax + SC * (lx * cf - ly * sf), y = ay + SC * (lx * sf + ly * cf); if (y > treadY(OK, x) + 0.4) return false; }
    return true;
  };
  let fa = 140 - th;
  while (fa < 182 - th && !clear(fa)) fa += 1;
  return { x: ax, y: ay, toe: fa };
};
/** Поза на четвереньках по точкам колен и кистей (мир). Таз — на длине бедра от обоих колен, по нормали к склону;
 * lie 0..1 — руки подломились: таз оседает к пяткам, грудь опускается (локоть не больше ~110°). */
const crawlPose = (KL: Pt, KR: Pt, HL: Pt, HR: Pt, lie = 0, bob = 0, QL: Pt = KL, QR: Pt = KR): Act => {
  const mx = (QL.x + QR.x) / 2, my = (QL.y + QR.y) / 2, ux = QL.x - QR.x, uy = QL.y - QR.y, d = Math.hypot(ux, uy), h = Math.min(d / 2, TL - 1);
  const b = (SLOPE + 4 + 30 * lie) / r2d;
  let nx = -Math.sin(b), ny = -Math.cos(b);
  if (d > 0.5) { const ex = ux / d, ey = uy / d, w = clamp((d - 6) / 14, 0, 1), dp = w * (nx * ex + ny * ey); nx -= dp * ex; ny -= dp * ey; const nn = Math.hypot(nx, ny); nx /= nn; ny /= nn; }
  const off = Math.sqrt(TL * TL - h * h), px = mx + off * nx, py = my + off * ny + bob;
  const want = lerp(60, 47, lie);
  let best = 30, err = 1e9;
  for (let l = 10; l <= 100; l += 0.5) {
    const sx = px + 62.7 * Math.sin(l / r2d), sy = py - 62.7 * Math.cos(l / r2d), e = Math.abs(Math.min(Math.hypot(sx - HL.x, sy - HL.y), Math.hypot(sx - HR.x, sy - HR.y)) - want);
    if (e < err) { err = e; best = l; }
  }
  return { x: px, y: py, face: 1, lean: best, head: lerp(-18, 50, lie), fL: shinOf(KL), fR: shinOf(KR), aL: { hx: HL.x, hy: HL.y }, aR: { hx: HR.x, hy: HR.y } };
};
type Mv = ["kL" | "kR" | "hL" | "hR", number, number, number];
const CR_START = { kL: 2.12, kR: 2.16, hL: 3.5, hR: 4.4 };
const MOVES: Mv[] = [
  ["hR", CR0 + 0.3, 4.4, 5.4], ["kL", CR0 + 0.78, 2.12, 3.12], ["hL", CR0 + 1.25, 3.5, 4.45], ["kR", CR0 + 1.72, 2.16, 3.14],
  ["hR", CR0 + 2.6, 5.4, 6.3], ["kL", CR0 + 3.08, 3.12, 4.12], ["hL", CR0 + 3.6, 4.45, 5.4], ["kR", CR0 + 4.12, 3.14, 4.13],
];
const MD = 0.44, COL_T = CR0 + 4.12 + MD + 0.42, O_BURN = COL_T + 1.0;
const ptOf = (r: number, hand: boolean): Pt => ({ x: rX(r), y: tTop(r) - (hand ? 4 : 5) });
const limbsAt = (ts: number) => {
  const pt: Record<Mv[0], Pt> = { kL: ptOf(CR_START.kL, false), kR: ptOf(CR_START.kR, false), hL: ptOf(CR_START.hL, true), hR: ptOf(CR_START.hR, true) };
  const q: Record<"kL" | "kR", Pt> = { kL: pt.kL, kR: pt.kR };
  let done = 0;
  for (const [l, t0, a, b] of MOVES) {
    const hand = l[0] === "h", A = ptOf(a, hand), B = ptOf(b, hand);
    if (!hand && ts > t0) { const e = eio(Math.min(1, (ts - t0) / MD)); q[l as "kL" | "kR"] = { x: lerp(A.x, B.x, e), y: lerp(A.y, B.y, e) }; }
    if (ts >= t0 + MD) { pt[l] = B; done += 1; }
    else if (ts > t0) {
      const u = (ts - t0) / MD, rise = 1 - Math.pow(1 - clamp(u * 1.45, 0, 1), 2);
      pt[l] = { x: lerp(A.x, B.x, eio(u)), y: lerp(A.y, B.y, rise) - (hand ? 8 : 6) * Math.sin(Math.PI * u) };
      done += eio(u);
    }
  }
  return { pt, q, done };
};
const crawlAt = (ts: number, lie = 0, bob = 0) => { const { pt, q } = limbsAt(ts); return crawlPose(pt.kL, pt.kR, pt.hL, pt.hR, lie, bob, q.kL, q.kR); };
const O_KEYS: Key[] = (() => {
  const o0 = fromWalk(GO, T_TRIP);
  const mvR = (NO + GO.par) % 2 === 1, mk: "fL" | "fR" = mvR ? "fR" : "fL";
  const catchF: Ft = { x: rX(2) - 13, y: tTop(1.5) - SOLE - 2, toe: 8 };
  const o1: Act = { ...o0, x: o0.x + 5, lean: o0.lean + 6, [mk]: catchF } as Act;
  const c0 = crawlAt(CR0);
  const o2: Act = { ...o1, x: o0.x + 20, y: o0.y + 14, lean: 58, head: -20, aL: [150, 16], aR: [160, 12] };
  const o3: Act = { ...c0, y: c0.y - 7, fL: o2.fL, fR: o2.fR, lean: c0.lean + 4 };
  const o4: Act = { ...c0, y: c0.y + 3 };
  return [[T_TRIP, o0], [T_TRIP + 0.07, o1, lin], [T_TRIP + 0.3, o2, ei], [CR0 - 0.12, o3, lin], [CR0 + 0.02, o4, eo], [CR0 + 0.16, c0, eio]];
})();
const obsAt = (ts: number): CS => {
  const trem = ts < T_TRIP ? 0.75 * sm((ts - 15.4) / 2.6) : ts < COL_T ? 0.35 : 0;
  const dim = eio((ts - COL_T - 0.3) / 1.4);
  const col = mixHex(COL.obs, "#5a1c1c", 0.72 * dim);
  if (ts < T_TRIP) return { p: walkPose(GO, ts), floor: gaitFloor(GO, ts), col, trem, wear: "band", glow: 1, gray: 0 };
  const fl = gaitFloor(GO, T_TRIP) + (88 - gaitFloor(GO, T_TRIP)) * Math.min(1, limbsAt(ts).done / MOVES.length);
  if (ts < CR0 + 0.16) return { p: solve(track(O_KEYS, ts)), floor: fl, col, trem, wear: "band", glow: 1, gray: 0 };
  if (ts < COL_T) {
    const a = crawlAt(ts), br = Math.sin(ts * 2 * Math.PI * 1.1);
    a.lean += 1.4 * br;
    return { p: solve(a), floor: fl, col, trem, wear: "band", glow: 1, gray: 0 };
  }
  // руки подламываются: падение с ускорением, удар грудью, малый отскок, покой
  const u = (ts - COL_T) / 0.32, lie = u < 1 ? ei(u) : 1, tc = ts - COL_T - 0.32;
  const sink = tc > 0 && tc < 0.16 ? -3.2 * Math.sin((Math.PI * tc) / 0.16) : 0;
  const a = crawlAt(ts, lie, sink);
  if (tc > 0.5) { const b = Math.sin((tc - 0.5) * 2 * Math.PI * 0.32) * Math.exp(-(tc - 0.5) / 6); a.lean += 1.6 * b; }
  return { p: solve(a), floor: 88, col, trem: 0, wear: "band", glow: 1 - 0.5 * dim, gray: 0 };
};
/** искры из коленей: суставы «стираются» */
const Sparks: React.FC<{ ts: number; p: RP }> = ({ ts, p }) => {
  if (ts < 15.6 || ts > T_TRIP + 0.4) return null;
  const amt = sm((ts - 15.6) / 2.4), kn = legFK(p, p.legN, p.ankN), kf = legFK(p, p.legF, p.ankF), fr = Math.floor(ts * 30);
  return (
    <g>
      {Array.from({ length: 10 }, (_, i) => {
        const j = i % 2 ? kn : kf, a = random(`sa${fr}${i}`) * Math.PI * 2, d = 6 + 22 * random(`sd${fr}${i}`);
        if (random(`sv${fr}${i}`) > 0.55 * amt) return null;
        return <line key={i} x1={j.kx} y1={j.ky} x2={j.kx + Math.cos(a) * d} y2={j.ky + Math.sin(a) * d} stroke={i % 3 ? "#ffd27a" : "#ffffff"} strokeWidth={2.2} strokeLinecap="round" />;
      })}
    </g>
  );
};

/* ═════════ ANGER: раздражённый шаг → решётка на 60 → срыв → швыряет решётку → «машина» через 3 ступени ═════════ */
const HA1 = PLACES.filter((p) => p.k < 5 || (p.k === 5 && p.i <= 7));
const A_ARR = 27.1, K1 = 29.66, K2 = 29.96, A_KICK = 30.3, A_SNAP = 30.75, A_ROAR = A_SNAP + 0.27, A_RIP = 31.62, A_LIFT = 32.36, A_REL = 32.56, A_RUN = 32.64, A_TOP = 38.5;
const GA1 = makeGait(HA1, 0.3, () => 1, HA1.length - 1, A_ARR, { hip: 0.95, lift: 12, swing: [0.18, 0.78], lean: 19, arm: 32, elbow: 72, turn: [1.45, 0.38] });
const GYL = yL(6), GX = 18, GW = 36, GH = 130; // решётка у подножия марша 6: левый край, ширина, высота
const AFL = { x: -24, y: GYL }, AFR = { x: -9, y: GYL };
const A0 = fromWalk(GA1, A_ARR + 0.02);
/** нога, стоявшая на 6-й ступени (правее), встаёт на −9; вторая отходит на −24 — так же их подхватывает бег (par) */
const A_FAR: "fL" | "fR" = A0.fR.x > A0.fL.x ? "fR" : "fL", A_OTH: "fL" | "fR" = A_FAR === "fR" ? "fL" : "fR";
const H2: Place[] = [
  { x: AFL.x, y: AFL.y, k: 6, i: 0, dir: 1 }, { x: AFR.x, y: AFR.y, k: 6, i: 0, dir: 1 },
  ...PLACES.filter((p) => p.k >= 6 && (p.i % 2 === 0 || p.i >= 7)),
];
const GA2 = makeGait(H2, A_RUN, () => 1, H2.length - 1, A_TOP, { hip: 0.92, lift: 8, swing: [0.1, 0.7], lean: 35, arm: 60, elbow: 98, turn: [1.15, 0.25], par: A_FAR === "fR" ? 0 : 1 });
/** тряска решётки: импульсы (время, сила) → затухающие колебания */
const GIMP: [number, number][] = [[27.8, 4], [28.04, 4.5], [28.28, 5], [28.48, 5], [K1, 5], [K2, 6.5], [A_KICK, 9]];
const gateShake = (ts: number) => { let d = 0; for (const [t, a] of GIMP) if (ts > t && ts < t + 0.8) d += a * Math.exp(-(ts - t) / 0.13) * Math.sin((2 * Math.PI * (ts - t)) / 0.075); return d; };
const A_KEYS: Key[] = (() => {
  const a0 = A0;
  const a1: Act = { ...a0, lean: 0, head: 6, aR: [0, 40], aL: [0, 40] };
  const a2: Act = { ...a1, face: 1 };
  const far0 = a0[A_FAR], oth0 = a0[A_OTH];
  const a3: Act = { ...a2, x: -6, [A_FAR]: { x: (far0.x + AFR.x) / 2, y: GYL - SOLE - 9, toe: 8 } } as Act;
  const b1: Act = { ...a2, x: -11, y: a2.y + 1, [A_FAR]: on(AFR.x, AFR.y), [A_OTH]: oth0 } as Act;
  const b2: Act = { ...b1, x: -14, [A_OTH]: { x: (oth0.x + AFL.x) / 2, y: GYL - SOLE - 7, toe: 6 } } as Act;
  const base: Act = { ...a2, x: -16, y: a2.y + 1, [A_FAR]: on(AFR.x, AFR.y), [A_OTH]: on(AFL.x, AFL.y) } as Act;
  // хват за прутья: ближняя рука ниже, дальняя выше — локти не больше ~100°
  const a4: Act = { ...base, lean: 6, head: -6, aR: { hx: GX + 3, hy: GYL - 104 }, aL: { hx: GX + 11, hy: GYL - 120 } };
  // поиск ключа: хлопки по карманам, взгляд по сторонам
  const pk = (k: number): Act => ({ ...base, lean: 6 + 3 * k, head: 24, aR: { hx: base.x + 12, hy: base.y + 10 - 4 * k }, aL: { hx: base.x - 10, hy: base.y + 8 + 3 * k } });
  const look1: Act = { ...base, lean: -5, head: -12, aR: [10, 70], aL: [-8, 60] };
  const look2: Act = { ...base, lean: 10, head: 20, aR: [14, 80], aL: [6, 70] };
  // удар ногой (прямой толчок стопой): подсед → колено вверх → разгиб в нижнюю перекладину → отскок → стопа на пол
  const KF: "fR" = "fR", KB = base[KF];
  const kc: Act = { ...base, x: base.x - 4, y: base.y + 3, lean: -9, head: -4, [KF]: { x: base.x + 16, y: base.y + 42, toe: 20 }, aR: [34, 70], aL: [-22, 40] };
  const kx: Act = { ...base, x: base.x - 9, y: base.y - 1, lean: -20, head: -8, [KF]: { x: GX + 7, y: GYL - 36, toe: -68 }, aR: [44, 50], aL: [-34, 30] };
  const kb: Act = { ...base, x: base.x - 6, lean: -10, head: -2, [KF]: { x: GX - 9, y: GYL - 30, toe: -35 }, aR: [30, 60], aL: [-20, 40] };
  const kb2: Act = { ...kb, x: base.x - 3, lean: -2, [KF]: { x: KB.x + 4, y: GYL - SOLE - 14, toe: -6 }, aR: [18, 60], aL: [-10, 46] };
  const kd: Act = { ...base, lean: 5, head: 4, [KF]: KB, aR: [8, 60], aL: [-4, 50] };
  const kx2: Act = { ...kx, lean: -23, head: -10, aR: [52, 44], aL: [-40, 28] };
  const kc3: Act = { ...kc, x: base.x - 6, y: base.y + 6, lean: -12, head: 6, [KF]: { x: base.x + 12, y: base.y + 34, toe: 25 }, aR: [40, 80], aL: [-30, 50] };
  const kx3: Act = { ...kx, x: base.x - 11, lean: -27, head: -14, aR: [62, 36], aL: [-50, 22] };
  // срыв: сжаться → рёв (грудь вперёд, голова назад, руки назад-вниз)
  const s1: Act = { ...base, y: base.y + 9, lean: 20, head: 26, aR: [-6, 104], aL: [-10, 100] };
  const s2: Act = { ...base, y: base.y - 3, lean: -22, head: -42, aR: [-62, 14], aL: [-70, 18] };
  // хват, рывок назад (с петель), подсед под весом, подъём к груди → над головой, бросок вперёд-вправо
  const g1: Act = { ...base, x: base.x + 2, lean: 6, head: 2, aR: { hx: GX + 3, hy: GYL - 100 }, aL: { hx: GX + 8, hy: GYL - 120 } };
  const g2: Act = { ...base, x: base.x - 8, y: base.y + 4, lean: -16, head: -6, aR: { hx: GX - 6, hy: GYL - 98 }, aL: { hx: GX - 1, hy: GYL - 118 } };
  const l1: Act = { ...base, x: base.x - 5, y: base.y + 12, lean: 6, head: 10, aR: { hx: base.x + 44, hy: base.y - 26 }, aL: { hx: base.x + 48, hy: base.y - 36 } };
  const l15: Act = { ...base, x: base.x - 5, y: base.y + 4, lean: -2, head: -6, aR: { hx: base.x + 38, hy: base.y - 92 }, aL: { hx: base.x + 42, hy: base.y - 102 } };
  const l2: Act = { ...base, x: base.x - 6, y: base.y - 2, lean: -10, head: -18, aR: { hx: base.x - 4, hy: base.y - 134 }, aL: { hx: base.x + 4, hy: base.y - 130 } };
  const l2w: Act = { ...l2, y: l2.y + 2, lean: -12 };
  const th: Act = { ...base, x: base.x + 6, y: base.y + 2, lean: 26, head: 4, aR: { hx: base.x + 82, hy: base.y - 70 }, aL: { hx: base.x + 78, hy: base.y - 58 } };
  return [
    [A_ARR, a0], [27.2, a1, eio], [27.21, a2, lin], [27.33, a3, eo], [27.46, b1, ei], [27.55, b2, eo], [27.64, base, ei], [27.74, a4, eo],
    [28.5, a4], [28.6, base, eo], [28.68, pk(1), eo], [28.76, pk(0), eo], [28.84, pk(1), eo], [28.92, pk(0), eo],
    [29.05, look1, eo], [29.2, look2, eo], [29.42, base, eio],
    [29.55, kc, eio], [K1, kx, ei], [29.75, kb, eo], [29.85, kc, eio], [K2, kx2, ei], [30.05, kb, eo], [30.18, kc3, eio], [A_KICK, kx3, ei], [30.42, kb, eo], [30.52, kb2, eio], [30.64, kd, ei],
    [30.84, s1, eio], [A_ROAR, s2, eo], [31.36, s2],
    [31.5, g1, eio], [A_RIP + 0.02, g2, ei], [31.9, l1, eio], [32.14, l15, eio], [A_LIFT, l2, eo], [A_LIFT + 0.08, l2w, eio], [A_REL + 0.05, th, ei],
  ];
})();
/** рывок «дыхания» и дрожь при рёве */
const angAt = (ts: number): CS => {
  const rage = eio((ts - A_SNAP) / 0.25);
  const col = mixHex(mixHex(COL.ang, "#ff9c8c", 0.45 * sm((ts - 27.5) / 3)), RAGE, rage);
  const trem = ts < A_SNAP ? 0.3 * sm((ts - 27.6) / 2) : ts < 31.45 ? 1.3 : ts < A_RUN ? 0.6 : ts < A_TOP ? 0.35 : ts < 40.4 ? 0.9 : 0.3;
  const glow = 1 + 0.6 * rage;
  if (ts < A_ARR) return { p: walkPose(GA1, ts), floor: gaitFloor(GA1, ts), col, trem, wear: null, glow, gray: 0 };
  if (ts < A_REL + 0.05) {
    const a = track(A_KEYS, ts);
    if (ts > 27.74 && ts < 28.5) { const r = Math.sin((2 * Math.PI * (ts - 27.74)) / 0.24) * sm((ts - 27.74) / 0.06) * (1 - sm((ts - 28.42) / 0.08)), pull = Math.max(0, r), push = Math.max(0, -r); a.x += -5 * pull + 2 * push; a.lean += -8 * pull + 3 * push; a.head += 7 * pull - 5 * push; const g = gateShake(ts); for (const k of ["aL", "aR"] as const) { const q = a[k]; if (!isLimb(q)) a[k] = { hx: q.hx + g, hy: q.hy }; } }
    return { p: solve(a), floor: 60, col, trem, wear: null, glow, gray: 0 };
  }
  if (ts < A_RUN + 0.16) {
    const u = (ts - A_REL - 0.05) / (A_RUN + 0.16 - A_REL - 0.05);
    return { p: solve(mixAct(track(A_KEYS, A_REL + 0.05), fromWalk(GA2, ts), eio(u))), floor: 60, col, trem, wear: null, glow, gray: 0 };
  }
  if (ts < A_TOP + 0.02) return { p: walkPose(GA2, ts), floor: gaitFloor(GA2, ts), col, trem, wear: null, glow, gray: 0 };
  // победа: руки вверх, рёв, тяжёлое дыхание
  const w0 = fromWalk(GA2, A_TOP + 0.03);
  const w1: Act = { ...w0, y: w0.y + 6, lean: -14, head: -36, aR: [168, 32], aL: [150, 42] };
  const w2: Act = { ...w0, y: w0.y + 2, lean: 8, head: 6, aR: [-8, 60], aL: [-12, 64] };
  const a = track([[A_TOP + 0.03, w0], [A_TOP + 0.3, w1, eo], [40.3, w1], [41.2, w2, eio]], ts);
  const b = Math.sin((ts - A_TOP) * 2 * Math.PI * 1.1) * (ts > 41.2 ? 0.7 : 1);
  a.lean += 2.4 * b; a.y += 1.6 * b;
  return { p: solve(a), floor: 100, col, trem, wear: null, glow: glow + 0.3, gray: 0 };
};
/* ── решётка: стоит → трясётся → в руках → свободный полёт и кувырки вниз по маршу 5 (твёрдое тело, удары о проступи) ── */
type GS = { x: number; y: number; a: number };
const carryGate = (ts: number): GS => {
  const a = track(A_KEYS, ts), L = a.aL as { hx: number; hy: number }, Rr = a.aR as { hx: number; hy: number };
  const a0 = track(A_KEYS, A_RIP), L0 = a0.aL as { hx: number; hy: number }, R0 = a0.aR as { hx: number; hy: number };
  const mx = (L.hx + Rr.hx) / 2, my = (L.hy + Rr.hy) / 2, m0x = (L0.hx + R0.hx) / 2, m0y = (L0.hy + R0.hy) / 2;
  const s = eio((ts - A_RIP - 0.02) / (A_LIFT - A_RIP - 0.02)), th = ts < A_LIFT ? -80 * s : -80 + 22 * eio((ts - A_LIFT) / (A_REL - A_LIFT));
  const off = { x: lerp(GX + GW / 2 - m0x, 0, s), y: lerp(GYL - GH / 2 - m0y, -8, s) };
  return { x: mx + off.x, y: my + off.y, a: th / r2d };
};
/** Опора для длинного тела — линия рёбер марша 5 (решётка длиннее ступени и ложится на рёбра), сверху площадка 6, снизу площадка 5, справа стена. */
const G5K = SH / SW, G5N = sx0(5) - (NST - 1) * SW;
const gGround = (x: number): [number, number] => (x < G5N ? [yL(6), 0] : x <= sx0(5) ? [yL(5) - SH - (sx0(5) - x) * G5K, G5K] : [yL(5), 0]);
const GSIM = (() => {
  const st = carryGate(A_REL), out: GS[] = [], hits: [number, number][] = [];
  const dt = 1 / 480, I = (GW * GW + GH * GH) / 12, g = 900, mu = 0.45, WALL = sx0(5) + 34;
  let { x, y, a } = st, vx = 175, vy = -130, w = 3.2, still = 0;
  const hit = (cx: number, cy: number, nx: number, ny: number, pen: number, e: number) => {
    x += nx * pen; y += ny * pen;
    const rx = cx - x, ry = cy - y, vcx = vx - w * ry, vcy = vy + w * rx, vn = vcx * nx + vcy * ny;
    if (vn >= 0) return 0;
    const rn = rx * ny - ry * nx, J = (-(1 + e) * vn) / (1 + (rn * rn) / I);
    vx += J * nx; vy += J * ny; w += (rn * J) / I;
    const tx = -ny, ty = nx, vt = (vx - w * ry) * tx + (vy + w * rx) * ty, rt = rx * ty - ry * tx;
    const Jt = clamp(-vt / (1 + (rt * rt) / I), -mu * J, mu * J);
    vx += Jt * tx; vy += Jt * ty; w += (rt * Jt) / I;
    return J;
  };
  for (let n = 0; n <= 480 * 3.5; n++) {
    if (n % 8 === 0) out.push({ x, y, a });
    if (still > 0.3) continue;
    vy += g * dt; x += vx * dt; y += vy * dt; a += w * dt;
    let Jmax = 0, touch = false;
    const cs = [[-GW / 2, -GH / 2], [GW / 2, -GH / 2], [GW / 2, GH / 2], [-GW / 2, GH / 2]].map(([qx, qy]) => [x + qx * Math.cos(a) - qy * Math.sin(a), y + qx * Math.sin(a) + qy * Math.cos(a)]);
    let deep = -1, dpen = 0;
    cs.forEach(([px, py], k) => { const [gy, gk] = gGround(px), pen = (py - gy) / Math.hypot(1, gk); if (pen > dpen) { dpen = pen; deep = k; } });
    if (deep >= 0) { const [px, py] = cs[deep], gk = gGround(px)[1], nn = Math.hypot(1, gk); Jmax = Math.max(Jmax, hit(px, py, gk / nn, -1 / nn, dpen, 0.28)); touch = true; }
    for (const [px, py] of cs) if (px > WALL) { Jmax = Math.max(Jmax, hit(px, py, -1, 0, px - WALL, 0.3)); touch = true; break; }
    if (touch) { w *= 0.997; }
    if (Jmax > 90 && (hits.length === 0 || n * dt - hits[hits.length - 1][0] > 0.12)) hits.push([n * dt, Jmax]);
    still = touch && Math.hypot(vx, vy) < 10 && Math.abs(w) < 0.35 ? still + dt : 0;
  }
  return { out, hits };
})();
const gateAt = (ts: number): GS => {
  if (ts < A_RIP) return { x: GX + GW / 2 + gateShake(ts), y: GYL - GH / 2, a: 0 };
  if (ts < A_REL) return carryGate(ts);
  return GSIM.out[Math.min(GSIM.out.length - 1, Math.floor((ts - A_REL) * 60))];
};
const Gate: React.FC<{ ts: number }> = ({ ts }) => {
  const g = gateAt(ts), lockA = ts < A_RIP ? 18 * gateShake(ts - 0.05) + 6 * Math.sin(ts * 3) : 0, torn = ts >= A_RIP;
  const bars = [0, 1, 2, 3, 4, 5].map((i) => -GW / 2 + 3 + i * ((GW - 6) / 5));
  return (
    <g>
      {!torn && <g stroke="#3a4352" strokeWidth={3}><line x1={GX + GW + 2} y1={GYL - 20} x2={GX + GW + 9} y2={GYL - 20} /><line x1={GX + GW + 2} y1={GYL - GH + 20} x2={GX + GW + 9} y2={GYL - GH + 20} /></g>}
      <g transform={`translate(${g.x} ${g.y}) rotate(${g.a * r2d})`}>
        <rect x={-GW / 2} y={-GH / 2} width={GW} height={GH} fill="none" stroke="#9aa6b6" strokeWidth={4.5} strokeLinejoin="round" />
        {bars.map((bx, i) => <line key={i} x1={bx} y1={-GH / 2} x2={bx} y2={GH / 2} stroke="#7d8898" strokeWidth={2.6} />)}
        <line x1={-GW / 2} y1={-GH / 2 + 14} x2={GW / 2} y2={-GH / 2 + 14} stroke="#9aa6b6" strokeWidth={3.2} />
        <line x1={-GW / 2} y1={GH / 2 - 14} x2={GW / 2} y2={GH / 2 - 14} stroke="#9aa6b6" strokeWidth={3.2} />
        {!torn && (
          <g transform={`translate(${-GW / 2 + 2} ${-6}) rotate(${lockA})`}>
            <path d="M -9 -4 Q -9 -16 0 -16 Q 9 -16 9 -4" fill="none" stroke="#c9b27a" strokeWidth={3} />
            <rect x={-10} y={-5} width={20} height={17} rx={3} fill="#c9a13a" stroke="#6b5212" strokeWidth={2} />
          </g>
        )}
      </g>
    </g>
  );
};
const HingeSparks: React.FC<{ ts: number }> = ({ ts }) => {
  const evs: [number, number, number][] = [[A_RIP, GX + GW + 4, GYL - 70], ...GSIM.hits.map(([t]) => [A_REL + t, gateAt(A_REL + t).x, gateAt(A_REL + t).y + 30] as [number, number, number])];
  return (
    <g>
      {evs.map(([t0, x, y], k) => {
        const a = ts - t0;
        if (a < 0 || a > 0.45) return null;
        return Array.from({ length: 12 }, (_, i) => {
          const an = -Math.PI * (0.15 + 0.7 * random(`hs${k}${i}`)), sp = 140 + 260 * random(`hv${k}${i}`), px = x + Math.cos(an) * sp * a, py = y + Math.sin(an) * sp * a + 600 * a * a;
          return <line key={`${k}-${i}`} x1={px} y1={py} x2={px - Math.cos(an) * 7} y2={py - Math.sin(an) * 7 - 4} stroke={i % 3 ? "#ffd27a" : "#ffffff"} strokeWidth={2.2} strokeLinecap="round" opacity={1 - a / 0.45} />;
        });
      })}
    </g>
  );
};
const Embers: React.FC<{ ts: number; p: RP }> = ({ ts, p }) => {
  const r = eio((ts - A_SNAP) / 0.4);
  if (r <= 0.01) return null;
  return (
    <g>
      {Array.from({ length: 14 }, (_, i) => {
        const ph = (ts * (0.6 + 0.5 * random(`ep${i}`)) + random(`eo${i}`)) % 1, x = p.x + (random(`ex${i}`) - 0.5) * 90 + 10 * Math.sin(ts * 3 + i), y = p.y + 40 - ph * 200;
        return <circle key={i} cx={x} cy={y} r={1.6 + 1.6 * random(`er${i}`)} fill={i % 3 ? "#ff6a2a" : "#ffd27a"} opacity={r * Math.sin(Math.PI * ph) * 0.85} />;
      })}
    </g>
  );
};
const Beam: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < A_TOP - 0.05) return null;
  const top = yL(NFL), b = eo((ts - A_TOP + 0.04) / 0.14) * (0.75 + 0.25 * Math.exp(-(ts - A_TOP) / 0.4));
  return <polygon points={`-110,${top - 260} -10,${top - 260} 40,${top} -170,${top}`} fill="url(#beamG)" opacity={b} />;
};

/* ── ярость: удары, ударная волна, шлейф, топот ── */
const landings = (g: Gait, t0: number, t1: number) => {
  const out: [number, number, number][] = [];
  for (let j = 2; j < g.H.length; j++) {
    const t = g.T[j - 1] + (g.turnStep[j] ? 0.92 : g.swing[1]) * (g.T[j] - g.T[j - 1]);
    if (t >= t0 && t <= t1) out.push([t, g.H[j].x, g.H[j].y]);
  }
  return out;
};
const STOMPS = landings(GA2, A_RUN + 0.1, A_TOP + 0.05);
const IMPACTS: [number, number][] = [[K1, 0.05], [K2, 0.06], [A_KICK, 0.09], [A_ROAR, 0.11], [A_RIP, 0.07], [A_TOP + 0.3, 0.09]];
const punchOf = (ts: number) => { let z = 1; for (const [t, a] of IMPACTS) if (ts >= t && ts < t + 0.6) z += a * Math.exp(-(ts - t) / 0.12); return z; };
const redOf = (ts: number) => { let r = 0; for (const [t, a] of IMPACTS) if (ts >= t && ts < t + 0.5) r = Math.max(r, 3.2 * a * Math.exp(-(ts - t) / 0.09)); return r; };
const Shock: React.FC<{ ts: number; p: RP }> = ({ ts, p }) => {
  const h = headW(p);
  return (
    <g fill="none">
      {[A_ROAR, A_TOP + 0.3].map((t, i) => {
        const a = ts - t;
        if (a < 0 || a > 0.55) return null;
        return [0, 0.08].map((d, j) => { const b = a - d; return b > 0 ? <circle key={`${i}${j}`} cx={h.x} cy={h.y} r={18 + 420 * eo(b / 0.55)} stroke={j ? "#ffd2b8" : RAGE} strokeWidth={(j ? 3 : 7) * (1 - b / 0.55)} opacity={0.9 * (1 - b / 0.55)} /> : null; });
      })}
    </g>
  );
};
/** топот: пыль/осколки из-под стопы и трещина на проступи */
const StompFX: React.FC<{ ts: number }> = ({ ts }) => (
  <g strokeLinecap="round">
    {STOMPS.map(([t, x, y], k) => {
      const a = ts - t;
      if (a < 0 || a > 0.7) return null;
      const f = 1 - a / 0.7;
      return (
        <g key={k}>
          <path d={`M ${x - 14} ${y + 0.5} l 6 1.5 l 5 -2 l 6 2 l 5 -1.5 l 6 1`} stroke="#ffb199" strokeWidth={2} fill="none" opacity={0.8 * f} />
          {a < 0.32 && Array.from({ length: 7 }, (_, i) => {
            const an = -Math.PI * (0.12 + 0.76 * random(`st${k}${i}`)), sp = 70 + 120 * random(`sv${k}${i}`), px = x + Math.cos(an) * sp * a, py = y + Math.sin(an) * sp * a + 500 * a * a;
            return <line key={i} x1={px} y1={py} x2={px - Math.cos(an) * 4} y2={py - Math.sin(an) * 4} stroke={i % 2 ? "#ff8a6a" : "#ffd2b8"} strokeWidth={2} opacity={1 - a / 0.32} />;
          })}
        </g>
      );
    })}
  </g>
);
/** шлейф скорости: прозрачные «отпечатки» позы в прошлом + штрихи ветра */
const ghostOn = (ts: number) => (ts > 29.5 && ts < 30.5) || (ts > A_RIP - 0.08 && ts < A_RIP + 0.2) || (ts > A_REL - 0.1 && ts < A_TOP + 0.05);
const Ghosts: React.FC<{ ts: number }> = ({ ts }) => {
  if (!ghostOn(ts)) return null;
  return (
    <g>
      {[0.1, 0.066, 0.033].map((d, i) => <Rig key={i} p={angAt(ts - d).p} color={RAGE} glow={0} opacity={[0.12, 0.2, 0.3][i]} />)}
    </g>
  );
};
const SpeedLines: React.FC<{ ts: number; p: RP }> = ({ ts, p }) => {
  if (ts < A_RUN || ts > A_TOP) return null;
  return (
    <g stroke="#ff9c8c" strokeLinecap="round">
      {Array.from({ length: 8 }, (_, i) => {
        const u = (ts * 2.2 + random(`sl${i}`)) % 1, len = 30 + 50 * random(`sn${i}`), yy = p.y - 130 + 150 * random(`sy${i}`), xx = p.x - p.face * (20 + 160 * u);
        return <line key={i} x1={xx} y1={yy + 0.6 * p.face * (xx - p.x) * 0} x2={xx - p.face * len} y2={yy} strokeWidth={2} opacity={0.45 * Math.sin(Math.PI * u)} />;
      })}
    </g>
  );
};

/* ───────── состояния ───────── */
const AT: Record<Who, (ts: number) => CS> = { ang: angAt, mot: motAt, obs: obsAt, dis: disAt };

/* ───────── свет/непогода/виньетки по полосам ───────── */
const FLASH = [M_GUST, 14.3, 15.9];
const flashOf = (ts: number) => { let v = 0; for (const t of FLASH) { const a = ts - t; if (a >= 0 && a < 0.9) v = Math.max(v, a < 0.06 ? 1 : a < 0.11 ? 0.12 : a < 0.2 ? 0.8 : 0.8 * Math.exp(-(a - 0.2) / 0.14)); } return v; };
const lampOf = (w: Who, ts: number) => (w !== "mot" || ts < M_OFF ? 1 : ts < M_OFF + 0.3 ? (random(`lmp${Math.floor(ts * 24)}`) > 0.5 ? 0.85 : 0.08) : 0);
const darkOf = (w: Who, ts: number) => (w === "mot" ? 0.42 * eio((ts - M_OFF) / 0.35) - 0.3 * flashOf(ts) : 0);
const VIG: Record<Who, KV> = { ang: [[0, 0.55], [30.65, 0.55], [31.05, 0.75, "io"], [33.8, 0.55, "io"]], mot: [[0, 0.55], [M_OFF, 0.55], [M_OFF + 0.6, 0.85, "io"]], obs: [[0, 0.5], [17, 0.62, "io"], [COL_T, 0.7], [COL_T + 0.8, 0.95, "io"]], dis: [[0, 0.5]] };
type Sh = [number, number, number];
const SHAKE: Record<Who, Sh[]> = {
  ang: [...GIMP.map(([t, a]) => [t, a * 1.2, 0.28] as Sh), [A_KICK, 14, 0.4], [A_ROAR, 12, 0.8], [A_RIP, 13, 0.45], ...GSIM.hits.map(([t, J]) => [A_REL + t, Math.min(10, J / 35), 0.3] as Sh), ...STOMPS.map(([t]) => [t, 3.5, 0.2] as Sh), [A_TOP + 0.3, 11, 0.6]],
  mot: [[M_GUST, 7, 0.5], [15.03, 3, 0.25]],
  obs: [[T_TRIP + 0.38, 9, 0.35], [COL_T + 0.32, 11, 0.5]],
  dis: [[46.0, 4, 0.3]],
};
const shakeOf = (list: Sh[], ts: number, frame: number, seed: string) => {
  let sx = 0, sy = 0;
  for (const [t, a, dur] of list) if (ts >= t && ts < t + dur) {
    const d = ts - t, env = a * Math.exp(-d / (dur / 3)), osc = Math.cos((2 * Math.PI * d) / 0.075);
    sx += env * (osc + 0.35 * (random(`${seed}x${frame}`) - 0.5)); sy += env * (osc * 0.8 + 0.35 * (random(`${seed}y${frame}`) - 0.5));
  }
  return { sx, sy };
};

/* ───────── текст: машинка (спокойные) и рваный глитч (злость) ───────── */
type SayT = { w: Who; a: number; b: number; t: string; rage?: boolean; col?: string };
const SAYS: SayT[] = [
  { w: "mot", a: 1.0, b: 3.2, t: "I'LL BE FIRST!" },
  { w: "dis", a: 3.4, b: 5.6, t: "ONE STEP AT A TIME." },
  { w: "obs", a: 5.8, b: 7.4, t: "FASTER.", col: "#ff7b7b" },
  { w: "ang", a: 7.6, b: 9.5, t: "WHO BUILT THESE STAIRS?!", col: "#ffb3a6" },
  { w: "obs", a: 9.7, b: 11.4, t: "I CAN'T STOP.", col: "#ff7b7b" },
  { w: "mot", a: 13.0, b: 15.2, t: "WHAT'S THE POINT?" },
  { w: "obs", a: 16.5, b: 18.5, t: "NOT NOW.", col: "#ff7b7b" },
  { w: "obs", a: 21.8, b: 24.0, t: "NOT... DONE...", col: "#ff7b7b" },
  { w: "ang", a: 27.76, b: 28.62, t: "LOCKED?!", col: "#ffb3a6" },
  { w: "ang", a: 28.66, b: 29.7, t: "WHERE'S THE KEY?!", col: "#ffb3a6" },
  { w: "ang", a: 30.92, b: 32.75, t: "I DON'T NEED A KEY.", rage: true },
  { w: "ang", a: 33.7, b: 35.9, t: "NOTHING STOPS ME.", rage: true },
  { w: "dis", a: 44.45, b: 46.6, t: "NO RUSH." },
];
const wrap = (t: string, max: number) => {
  const out: string[] = []; let cur = "";
  for (const w of t.split(" ")) { if (cur && (cur + " " + w).length > max) { out.push(cur); cur = w; } else cur = cur ? `${cur} ${w}` : w; }
  if (cur) out.push(cur);
  return out;
};
const CWD = (ch: string) => (" .,'!:".includes(ch) ? 0.27 : "IJ1".includes(ch) ? 0.28 : "MW".includes(ch) ? 0.66 : ch === "?" ? 0.42 : 0.5);
const Say: React.FC<{ ts: number; s: SayT; x: number; y: number; size: number; max: number }> = ({ ts, s, x, y, size, max }) => {
  if (ts < s.a || ts > s.b) return null;
  const lines = wrap(s.t, max), n = (ts - s.a) * 17, lh = size * 1.14;
  const base = s.col ?? "#ffffff";
  if (!s.rage) {
    const k = clamp((s.b - ts) / 0.45, 0, 1), col = mixHex("#7d8794", base, k);
    let c0 = 0;
    return (
      <g opacity={0.25 + 0.75 * k} fontFamily={FONT} fontWeight={700} fontSize={size} letterSpacing={2} textAnchor="middle">
        {lines.map((ln, i) => {
          const vis = clamp(Math.floor(n - c0), 0, ln.length), part = n - c0 - vis > 0 && vis < ln.length;
          const el = (
            <text key={i} x={x} y={y + i * lh}>
              <tspan fill={col} stroke="#05070a" strokeWidth={size * 0.16} paintOrder="stroke">{ln.slice(0, vis)}</tspan>
              <tspan fill="#8d99a6" stroke="#05070a" strokeWidth={size * 0.16} paintOrder="stroke">{part ? ln[vis] : ""}</tspan>
              <tspan fillOpacity={0}>{ln.slice(vis + (part ? 1 : 0))}</tspan>
            </text>
          );
          c0 += ln.length + 1;
          return el;
        })}
      </g>
    );
  }
  // злость: буквы дрожат по отдельности, появляются с ударом, уходят распадом (падают и тают)
  const q = Math.floor(ts * 15), exit = ts - (s.b - 0.55), sp = size * 0.06;
  let c0 = 0;
  return (
    <g fontFamily={FONT} fontWeight={700} fontSize={size}>
      {lines.map((ln, li) => {
        const wds = [...ln].map(CWD), W = wds.reduce((a, b) => a + b, 0) * size + sp * (ln.length - 1);
        let cx = x - W / 2;
        const out = [...ln].map((ch, i) => {
          const gi = c0 + i, cw = wds[i] * size, lx = cx + cw / 2;
          cx += cw + sp;
          if (ch === " " || n <= gi) return null;
          const age = (n - gi) / 17, pop = lerp(1.7, 1, eo(age / 0.12));
          const jx = (random(`rx${q}${gi}`) - 0.5) * size * 0.12, jy = (random(`ry${q}${gi}`) - 0.5) * size * 0.14, jr = (random(`rr${q}${gi}`) - 0.5) * 14;
          let ex = 0, ey = 0, er = 0, op = 1;
          if (exit > 0) {
            const vx = (random(`vx${gi}`) - 0.5) * 160, vy = -80 + 100 * random(`vy${gi}`), vr = (random(`vr${gi}`) - 0.5) * 420;
            ex = vx * exit; ey = vy * exit + 700 * exit * exit; er = vr * exit; op = clamp(1 - exit / 0.55, 0, 1);
          }
          return (
            <g key={i} opacity={op} transform={`translate(${lx + jx + ex} ${y + li * lh + jy + ey}) rotate(${jr + er}) scale(${pop})`}>
              <text x={0} y={0} textAnchor="middle" fill="none" stroke="#ff2a1a" strokeWidth={size * 0.38} strokeOpacity={0.16}>{ch}</text>
              <text x={0} y={0} textAnchor="middle" fill="#ff2a2a" stroke="#05070a" strokeWidth={size * 0.14} paintOrder="stroke">{ch}</text>
            </g>
          );
        });
        c0 += ln.length + 1;
        return <g key={li}>{out}</g>;
      })}
    </g>
  );
};

/* ───────── штампы ───────── */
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
const STAMPS: [Who, number, string, number, string][] = [["mot", M_QUIT, "QUIT", 58, "#EF4444"], ["obs", O_BURN, "BURNED OUT", 34, "#EF4444"], ["ang", A_TOP + 0.55, "1ST • WINNER", 27, C.gold], ["dis", 46.15, "2ND", 58, "#8FB3D9"]];

/* ───────── полоса ───────── */
const Lane: React.FC<{ w: Who; ts: number; frame: number; cover?: number }> = ({ w, ts, frame, cover = 0 }) => {
  const box = cover ? { x0: LX + LW * LANES.indexOf(w), top: 0, w: LW, h: 1920 } : laneBox(w, ts), cs = AT[w](ts), lag = AT[w](Math.max(0, ts - 0.22)).p, u = cover ? 0 : focusU(w, ts);
  const z = (cover || lerp(1.55, 2.3, u)) * (w === "ang" && !cover ? punchOf(ts) : 1);
  const follow = cover ? 1 : lerp(0.9, 0.85, u), lagX = AT[w](Math.max(0, ts - 0.08)).p.x + 0.5 * (headW(cs.p).x - cs.p.x), cx = 80 + (lagX - 80) * follow, cy = lag.y - 30 - (cover ? 40 : 110) * (1 - u);
  const sh = shakeOf(SHAKE[w], ts, frame, w), k3 = LANES.indexOf(w) * 3;
  const mid = box.top + box.h / 2, cxs = box.x0 + box.w / 2;
  const sx = sh.sx + 1.2 * noise(ts, 1 + k3), sy = sh.sy + 1.0 * noise(ts, 2 + k3);
  const world = `translate(${cxs + sx} ${mid + sy}) scale(${z}) translate(${-cx} ${-cy})`;
  const ws = (x: number, y: number) => ({ x: cxs + sx + (x - cx) * z, y: mid + sy + (y - cy) * z });
  const halfH = box.h / 2 / z + 80, k0 = clamp(Math.floor(-(cy + halfH) / 140) - 1, 0, NFL), k1 = clamp(Math.ceil(-(cy - halfH) / 140) + 1, 0, NFL);
  const fl = w === "mot" ? flashOf(ts) : 0, storm = w === "mot" ? eo((ts - M_GUST) / 0.5) : 0, lamp = lampOf(w, ts);
  const vig = kv(ts, VIG[w]), dark = clamp(darkOf(w, ts), 0, 1), ls = 1 + 0.45 * u;
  const hp = headW(cs.p), hs = ws(hp.x, hp.y), imp = w === "ang" && [K1, K2, A_KICK].some((t) => frame >= rf(t) && frame < rf(t) + (t === A_KICK ? 2 : 1));
  const says = SAYS.filter((s) => s.w === w && ts >= s.a && ts <= s.b);
  const size = lerp(34, 68, u), max = u > 0.5 ? 20 : 12;
  return (
    <g>
      <defs>
        <clipPath id={`lc_${w}`}><rect x={box.x0} y={box.top} width={box.w} height={box.h} /></clipPath>
        <radialGradient id={`vg_${w}`} cx="0.5" cy="0.5" r="0.75"><stop offset={0.5} stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={vig} /></radialGradient>
      </defs>
      <g clipPath={`url(#lc_${w})`}>
        <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#0a0e15" />
        <g transform={world}>
          {k0 === 0 && <g><rect x={-600} y={0} width={1400} height={900} fill="#0c1018" /><line x1={-600} y1={0} x2={800} y2={0} stroke={COL[w]} strokeWidth={3} opacity={0.35} /></g>}
          <Shaft3 ts={ts} k0={k0} k1={k1} col={mixHex(w === "ang" ? (ts > A_SNAP ? RAGE : "#c9cfd8") : COL[w], DEAD, cs.gray)} neon={w === "mot" ? (ts < M_OFF ? 1 : 0.18 + 0.6 * fl) : 1} lamp={lamp} flash={fl} storm={storm} mile={w === "ang" ? 60 : w === "mot" ? 40 : w === "obs" ? 80 : -1} />
          {w === "ang" && ts > 20 && <Gate ts={ts} />}
          {w === "ang" && <HingeSparks ts={ts} />}
          {w === "ang" && <Beam ts={ts} />}
          {w === "mot" && <Gust ts={ts} x={cs.p.x} y={cs.p.y} />}
          {w === "mot" && <FlyCap ts={ts} />}
          <ellipse cx={cs.p.x} cy={cs.p.y - 40} rx={66} ry={92} fill={`url(#ha_${w})`} opacity={(w === "ang" ? 0.12 + 0.4 * eio((ts - A_SNAP) / 0.3) : 0.3) * (1 - 0.8 * cs.gray)} />
          {w === "obs" && <Sparks ts={ts} p={cs.p} />}
          {w === "ang" && <StompFX ts={ts} />}
          {w === "ang" && <SpeedLines ts={ts} p={cs.p} />}
          {w === "ang" && <Ghosts ts={ts} />}
          <Rig p={cs.p} color={cs.col} glow={cs.glow} trem={cs.trem} seed={frame} wear={cs.wear} />
          {w === "ang" && <Embers ts={ts} p={cs.p} />}
          {w === "ang" && <Shock ts={ts} p={cs.p} />}
          {imp && <g><rect x={-3000} y={-6000} width={8000} height={9000} fill="#ffffff" /><Rig p={cs.p} color="#000" glow={0} /></g>}
        </g>
        {dark > 0.01 && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#000" opacity={dark} />}
        {fl > 0.01 && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#cfe0ff" opacity={0.08 * fl} />}
        {w === "ang" && ts > A_SNAP && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#ff1a0a" opacity={0.05 + 0.05 * Math.sin(ts * 9) * (ts < A_RUN ? 1 : 0.4)} />}
        {w === "ang" && redOf(ts) > 0.01 && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#ff2a12" opacity={Math.min(0.4, redOf(ts))} />}
        <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill={`url(#vg_${w})`} />
        {cs.gray > 0 && <rect x={box.x0} y={box.top} width={box.w} height={box.h} fill="#0b0d11" opacity={0.45 * cs.gray} />}
        {!cover && <g>
          <text x={cxs} y={346 + 34 * u} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={27 * ls} letterSpacing={2} fill={cs.col} stroke="#05070a" strokeWidth={7} paintOrder="stroke">{NAME[w]}</text>
          <text x={cxs} y={402 + 74 * u} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={50 * ls} fill={mixHex("#ffffff", "#8d99a6", cs.gray)} stroke="#05070a" strokeWidth={8} paintOrder="stroke">
            {Math.max(1, Math.floor(cs.floor + 0.06))}<tspan fontSize={22 * ls} fill="#8d99a6">/100</tspan>
          </text>
        </g>}
        {cover > 0 && <text x={cxs} y={1650} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={w === "mot" ? 34 : 38} letterSpacing={2} fill={w === "ang" ? RAGE : COL[w]} stroke="#05070a" strokeWidth={9} paintOrder="stroke">{NAME[w]}</text>}
        {!cover && says.map((s, i) => <Say key={i} ts={ts} s={s} x={cxs} y={clamp(hs.y - (60 + 30 * u) - size * 1.14 * (wrap(s.t, max).length - 1), 520 + 60 * u, 1500)} size={size} max={max} />)}
        {!cover && STAMPS.filter(([sw]) => sw === w).map(([, t, txt, fs, c]) => <Stamp key={txt} ts={ts} t={t} txt={txt} fs={fs * lerp(1, 2.0, u)} x={cxs} y={lerp(880, 1330, u)} c={c} />)}
      </g>
    </g>
  );
};

/* ───────── разделители, высотомер, шапка, финал ───────── */
const Seps: React.FC<{ ts: number }> = ({ ts }) => {
  const o = 1 - Math.max(...LANES.map((w) => clamp(focusU(w, ts) * 3, 0, 1)));
  if (o <= 0) return null;
  return (
    <g opacity={o}>
      {[1, 2, 3].map((i) => (
        <g key={i}><rect x={LW * i - 3} y={0} width={6} height={1920} fill="#05070a" /><line x1={LW * i} y1={0} x2={LW * i} y2={1920} stroke="#9fb3cc" strokeWidth={1.6} opacity={0.3} /></g>
      ))}
    </g>
  );
};
const Hud: React.FC<{ ts: number }> = ({ ts }) => {
  const k = lerp(1.16, 1, backOut(ts / 0.4)), secs = Math.min(ts, 46.0) * 25, mm = Math.floor(secs / 60), ss = Math.floor(secs % 60);
  const n = Math.max(1, Math.floor(Math.max(...LANES.map((w) => AT[w](ts).floor)) + 0.06)), ask = eio((ts - ASK) / 0.4);
  return (
    <g>
      <rect x={0} y={0} width={1080} height={470} fill="url(#hudG)" />
      <g transform={`translate(540 228) scale(${k})`}>
        <text x={0} y={0} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={62} letterSpacing={2} fill="#ffffff" stroke="#05070a" strokeWidth={10} paintOrder="stroke" opacity={1 - ask}>WHO REACHES <tspan fill={C.gold}>FLOOR 100?</tspan></text>
        <text x={0} y={0} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={70} letterSpacing={2} fill="#ffffff" stroke="#05070a" strokeWidth={10} paintOrder="stroke" opacity={ask}>WHICH ONE ARE <tspan fill={C.gold}>YOU?</tspan></text>
      </g>
      <g opacity={1 - eio((ts - TXT) / 0.35)}>
        <text x={30} y={284} fontFamily={FONT} fontWeight={700} fontSize={22} letterSpacing={3} fill="#8d99a6">TIME</text>
        <text x={98} y={286} fontFamily={FONT} fontWeight={700} fontSize={34} fill="#e8edf3" stroke="#05070a" strokeWidth={6} paintOrder="stroke">{`${pad2(mm)}:${pad2(ss)}`}</text>
        <text x={1050} y={286} textAnchor="end" fontFamily={FONT} fontWeight={700} fontSize={40} fill={n >= 100 ? C.gold : "#ffffff"} stroke="#05070a" strokeWidth={7} paintOrder="stroke"><tspan fontSize={22} letterSpacing={3} fill="#8d99a6">FLOOR </tspan>{n}</text>
      </g>
    </g>
  );
};
const FINAL: [number, Who, string, string, number][] = [
  [TXT + 0.1, "mot", "MOTIVATION", " QUIT AT 45.", 56], [TXT + 0.55, "obs", "OBSESSION", " BROKE AT 88.", 56],
  [TXT + 1.0, "dis", "DISCIPLINE", " CAME SECOND.", 56], [TXT + 1.5, "ang", "ANGER", " TORE THROUGH.", 80],
];
const Finale: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < TXT) return null;
  return (
    <g>
      <rect x={0} y={0} width={1080} height={1920} fill="#05070a" opacity={0.88 * eo((ts - TXT) / 0.35)} />
      {FINAL.map(([a, w, first, rest, size], i) => {
        if (ts < a) return null;
        const age = ts - a, k = lerp(1.45, 1, backOut(age / 0.24)), last = i === 3, c = w === "ang" ? RAGE : COL[w];
        const T = (p: React.SVGProps<SVGTextElement>) => <text textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={size} letterSpacing={1} strokeLinejoin="round" {...p}><tspan fill={c}>{first}</tspan><tspan fill={last ? c : "#ffffff"}>{rest}</tspan></text>;
        return (
          <g key={i} opacity={clamp(age / 0.05, 0, 1)} transform={`translate(540 ${820 + i * 96 + (last ? 36 : 0)}) scale(${k})`}>
            {last && <T stroke={c} strokeWidth={size * 0.42} strokeOpacity={0.16} />}
            <T stroke="#05070a" strokeWidth={size * 0.13} paintOrder="stroke" />
          </g>
        );
      })}
    </g>
  );
};

/* ───────── звук (без музыки: пользователь кладёт свою) ───────── */
type SF = [number, string, number, number, number?, number?, number?];
const loopS = (file: string, t0: number, t1: number, vol: number, rate: number, len: number, fin = 0.25, fout = 0.25): SF[] => {
  const seg = len / rate, out: SF[] = [];
  for (let t = t0; t < t1 - 0.05; t += seg) out.push([t, file, vol, Math.min(seg, t1 - t), rate, t === t0 ? fin : 0, t + seg >= t1 - 0.05 ? fout : 0]);
  return out;
};
const RUNS = "minds/run_stairs.mp3", STEP = "minds/step_heavy.mp3", PANT = "minds/panting.mp3", WIND = "minds/wind_rain.mp3", THN = "minds/thunder.mp3";
const THUD = "minds/punch_thud.mp3", LND = "mindset/real_land.wav", SUBB = "minds/sub_big.wav", SUBM = "minds/sub_mid.wav", SUBS = "minds/sub_soft.wav", STAMP = "mindset/real_stamp.wav", WH = "minds/whoosh.mp3";
const stepsOf = (g: Gait, t0: number, t1: number, vol: (t: number) => number, seed: string): SF[] => {
  const out: SF[] = [];
  for (let j = 2; j < g.H.length; j++) {
    const t = g.T[j - 1] + (g.turnStep[j] ? 0.92 : g.swing[1]) * (g.T[j] - g.T[j - 1]);
    if (t >= t0 && t <= t1) out.push([t, STEP, vol(t), 0.62, 0.9 + 0.18 * random(`${seed}${j}`)]);
  }
  return out;
};
const focusVol = (w: Who, base: number, hi: number) => (t: number) => lerp(base, hi, focusU(w, t));
const SFX: SF[] = [
  [0.0, SUBM, 0.6, 0.9], [0.0, WH, 0.4, 0.6],
  ...loopS(RUNS, 0.3, 11.8, 0.32, 1.06, 3.03), ...loopS(RUNS, 11.8, T_TRIP, 0.26, 1.0, 3.03),
  ...stepsOf(GD, 0, 46.1, focusVol("dis", 0.16, 0.95), "d"), ...stepsOf(GA1, 0, A_ARR, () => 0.3, "a"), ...stepsOf(GA2, A_RUN, A_TOP + 0.1, () => 0.6, "r"),
  ...loopS(RUNS, A_RUN, A_TOP, 0.45, 1.25, 3.03),
  // мотивация
  [11.55, WH, 0.45, 0.6], [11.55, SUBS, 0.4, 0.7], [M_OFF, "minds/light_off.mp3", 0.85, 1.23], [M_OFF, SUBS, 0.5, 0.7], [M_OFF + 0.08, "minds/gasp.mp3", 0.5, 0.9],
  [M_GUST, THN, 0.9, 2.5], [M_GUST, SUBB, 0.8, 1.5], [M_GUST + 0.05, WH, 0.7, 0.6], ...loopS(WIND, M_GUST, 16.3, 0.4, 1, 6.03, 0.3, 0.4),
  [14.25, "minds/body_slide.mp3", 0.35, 1.2], [15.03, LND, 0.4, 0.5], [15.4, "mindset/sfx_sigh.wav", 0.6, 1.6], [M_QUIT, STAMP, 0.55, 0.8], [M_QUIT, SUBM, 0.6, 0.9], [16.35, WH, 0.3, 0.6, 1.2],
  // одержимость
  ...loopS(PANT, 13.5, T_TRIP, 0.32, 1.08, 3.03, 0.5, 0.3), [15.8, "minds/sparks.mp3", 0.28, 1.6], [17.2, "minds/sparks.mp3", 0.3, 1.6], [18.4, "minds/sparks.mp3", 0.3, 1.6],
  [18.85, WH, 0.45, 0.6], [18.85, SUBS, 0.4, 0.7], [T_TRIP + 0.02, THUD, 0.6, 0.5], [T_TRIP, SUBM, 0.7, 0.9], [CR0 - 0.12, LND, 0.55, 0.5], [CR0, THUD, 0.55, 0.5],
  ...loopS("minds/crawl_drag.mp3", CR0 + 0.25, COL_T, 0.5, 1, 2.51), ...loopS(PANT, CR0, COL_T, 0.4, 0.82, 3.03, 0.4, 0.4),
  [COL_T, "minds/gasp.mp3", 0.9, 0.9], [COL_T + 0.3, SUBB, 0.95, 1.5], [COL_T + 0.32, LND, 0.7, 0.5], [COL_T + 0.32, THUD, 0.5, 0.5], [COL_T + 0.6, "minds/heart_slow.wav", 0.85, 6.0],
  [O_BURN, STAMP, 0.55, 0.8], [O_BURN, SUBM, 0.6, 0.9], [26.6, WH, 0.3, 0.6, 1.2],
  // злость
  [26.85, WH, 0.5, 0.6], [26.85, SUBS, 0.45, 0.7], [27.72, "minds/gate_rattle.mp3", 0.95, 2.2], [28.62, "minds/pocket_pat.mp3", 0.75, 1.0],
  [K1, "minds/metal_kick.mp3", 0.8, 1.2, 1.06], [K1, THUD, 0.5, 0.5], [K2, "minds/metal_kick.mp3", 0.9, 1.2, 0.96], [K2, THUD, 0.6, 0.5],
  [A_KICK, "minds/metal_kick.mp3", 1.0, 1.4, 0.88], [A_KICK + 0.02, "minds/metal_ring.mp3", 0.6, 2.0], [A_KICK, SUBM, 0.85, 0.9],
  [A_SNAP - 0.08, "minds/rage_growl.mp3", 1.0, 2.0], [A_ROAR, SUBB, 1.0, 1.5], [A_ROAR, WH, 0.6, 0.6, 0.8], [A_RIP, "minds/gate_tear.mp3", 0.9, 0.9], [A_RIP, THUD, 0.7, 0.5], [A_RIP, SUBM, 0.8, 0.9],
  [31.88, "mindset/sfx_tired_breath.wav", 0.45, 1.0], [A_REL - 0.04, WH, 0.85, 0.6], [A_REL, SUBM, 0.7, 0.9],
  ...GSIM.hits.map(([t, J], i) => [A_REL + t, i === GSIM.hits.length - 1 ? "minds/gate_tear.mp3" : "minds/metal_kick.mp3", clamp(J / 420, 0.25, 0.85), i === GSIM.hits.length - 1 ? 1.6 : 1.2, 0.8 + 0.25 * random(`gh${i}`)] as SF),
  ...STOMPS.map(([t], i) => [t, THUD, 0.42, 0.5, 0.85 + 0.2 * random(`sd${i}`)] as SF),
  [33.4, WH, 0.3, 0.6, 1.2], [38.1, WH, 0.5, 0.6], ...loopS(PANT, A_TOP + 0.9, 43.4, 0.45, 0.85, 3.03, 0.3, 0.5), [A_TOP + 0.3, SUBB, 1.0, 1.5], [A_TOP + 0.2, "minds/rage_growl.mp3", 1.0, 2.0], [A_TOP + 0.55, STAMP, 0.6, 0.8],
  // дисциплина и финал
  [43.1, WH, 0.3, 0.6, 1.2], [44.2, WH, 0.45, 0.6], ...loopS(PANT, 44.3, 46.4, 0.18, 0.7, 3.03, 0.5, 0.5), [46.1, "mindset/sfx_sigh.wav", 0.5, 1.6], [46.0, SUBM, 0.6, 0.9], [46.15, STAMP, 0.45, 0.8], [47.0, WH, 0.3, 0.6, 1.2],
  [TXT + 0.1, SUBS, 0.6, 0.7], [TXT + 0.55, SUBS, 0.6, 0.7], [TXT + 1.0, SUBS, 0.6, 0.7], [TXT + 1.5, SUBB, 1.0, 1.5], [ASK, SUBM, 0.6, 0.9], [ASK + 0.3, "minds/heart_slow.wav", 0.5, 3.0],
];
const MG = 0.7; // мастер-гейн: пик ≤ −3 dBFS после лимитера
const Sound: React.FC = () => (
  <>
    {SFX.map(([t, file, vol, dur, rate, fin, fout], i) => {
      const a = rf(t), d = Math.max(1, rf(t + dur) - a);
      const v = (f: number) => MG * vol * (fin ? clamp(f / (fin * 60), 0, 1) : 1) * (fout ? clamp((d - f) / (fout * 60), 0, 1) : 1);
      return <Sequence key={i} from={a} durationInFrames={d}><Audio src={staticFile(`sfx/${file}`)} volume={fin || fout ? v : MG * vol} playbackRate={rate ?? 1} /></Sequence>;
    })}
  </>
);

/* ───────── кадр ───────── */
const Defs: React.FC = () => (
  <defs>
          <radialGradient id="lampG" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#dfe8ff" stopOpacity={0.5} /><stop offset="1" stopColor="#dfe8ff" stopOpacity={0} /></radialGradient>
          {LANES.map((w) => <radialGradient key={w} id={`ha_${w}`} cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={w === "ang" ? RAGE : COL[w]} stopOpacity={0.55} /><stop offset="1" stopColor={w === "ang" ? RAGE : COL[w]} stopOpacity={0} /></radialGradient>)}
          <linearGradient id="topG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070a" stopOpacity={0.85} /><stop offset="1" stopColor="#05070a" stopOpacity={0} /></linearGradient>
          <linearGradient id="hudG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070a" stopOpacity={0.82} /><stop offset="0.55" stopColor="#05070a" stopOpacity={0.72} /><stop offset="0.7" stopColor="#05070a" stopOpacity={0} /></linearGradient>
          <linearGradient id="fogG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070a" stopOpacity={0} /><stop offset="1" stopColor="#05070a" stopOpacity={0.7} /></linearGradient>
          <linearGradient id="beamG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#ffe2c8" stopOpacity={0.9} /><stop offset="1" stopColor="#ffb08a" stopOpacity={0.1} /></linearGradient>
  </defs>
);
export const Minds03v2: React.FC = () => {
  const frame = useCurrentFrame(), ts = frame / (SEC * VT);
  return (
    <AbsoluteFill style={{ background: "#05070a" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ display: "block" }}>
        <Defs />
        {drawOrder(ts).map((w) => <Lane key={w} w={w} ts={ts} frame={frame} />)}
        <Seps ts={ts} />
        <rect x={0} y={1580} width={1080} height={340} fill="url(#fogG)" />
        <Finale ts={ts} />
        <Hud ts={ts} />
      </svg>
      <Sound />
    </AbsoluteFill>
  );
};
/** Обложка: 4 полосы в характерных моментах, злость в ярости; крупный вопрос сверху. */
export const Minds03Cover: React.FC = () => {
  const T: Record<Who, number> = { ang: 31.1, mot: 12.7, obs: 22.25, dis: 9.2 };
  return (
    <AbsoluteFill style={{ background: "#05070a" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ display: "block" }}>
        <Defs />
        {LANES.map((w) => <Lane key={w} w={w} ts={T[w]} frame={rf(T[w])} cover={w === "ang" ? 2.15 : 1.9} />)}
        <Seps ts={0} />
        <rect x={0} y={0} width={1080} height={560} fill="url(#hudG)" />
        <rect x={0} y={1500} width={1080} height={420} fill="url(#fogG)" />
        <text x={540} y={250} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={118} letterSpacing={3} fill="#ffffff" stroke="#05070a" strokeWidth={16} paintOrder="stroke">WHO REACHES</text>
        <text x={540} y={410} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={168} letterSpacing={3} fill={C.gold} stroke="#05070a" strokeWidth={18} paintOrder="stroke">FLOOR 100?</text>
      </svg>
    </AbsoluteFill>
  );
};
export { RUN, SH };
export const __AT = AT;
