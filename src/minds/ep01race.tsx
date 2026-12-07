/** 5 MINDS · EP 01 — «WHO MAKES $1,000 FIRST?» 4 архетипа параллельно в одной задаче (7 дней, $1,000 на ИИ).
 * 4 горизонтальные полосы: EGO · MOTIVATION · OBSESSION · DISCIPLINE — у каждой своя комната, своя камера и свой счётчик денег.
 * Безликие неоновые стикмены: эмоция — силуэт, спина, свечение, микро-дрожь. Без музыки и звуков ошибок: тишина, саб-бас, сухой фоли.
 * Дни переключаются в углу щелчком, действие не останавливается. День 3: MOTIVATION бросает клавиатуру в постер и сползает (QUIT),
 * EGO уходит в телефон и засыпает (GAVE UP). С дня 4 полосы перестраиваются: OBSESSION и DISCIPLINE крупно сверху, серые — внизу.
 * День 7: DISCIPLINE — 1ST (ровно, целый), OBSESSION — 2ND (выжат в ноль). Финал: «MOTIVATION QUITS ON DAY 3. WHICH ONE ARE YOU?» */
import React from "react";
import { AbsoluteFill, Audio, Sequence, random, staticFile, useCurrentFrame } from "remotion";
import { C, FONT, Pose, Stick, WALK, Wear, clamp, cycle, handPos, lerp, mix, mixHex, onGround, track } from "../mindset/kit";
import { VT, makeWarp } from "./core";
import { CapProp, Can, KV, KbSide, Phone, Q, Shout, blend, ei, eio, eo, headPos, kv, legs, noise, sit, step, std } from "./ep01";

/* ───────── время ───────── */
const SEC = 30;
const T = (s: number) => s * SEC;
const END = 35.4;
const W = makeWarp([{ a: T(11.62), b: T(11.82), rate: 0.35, ramp: 4 }], T(END));
export const MINDS01R_FRAMES = Math.ceil(W.end * VT);
const rf = (s: number) => Math.round(W.real(T(s)) * VT);
const pulse = (ts: number, t: number, up: number, hold: number, down: number) => eo((ts - t) / up) * (1 - eio((ts - t - up - hold) / down));

/* ───────── полосы ───────── */
type Who = "ego" | "mot" | "obs" | "dis";
const LANES: Who[] = ["ego", "mot", "obs", "dis"];
const COL: Record<Who, string> = { ego: "#FF8A3D", mot: "#F5B83D", obs: "#EF4444", dis: "#4DA3FF" };
const NAME: Record<Who, string> = { ego: "EGO", mot: "MOTIVATION", obs: "OBSESSION", dis: "DISCIPLINE" };
const DEAD = "#4d5462";
const TOP = 300, LH = 360, RESORT = 16.6;
const ORDER1: Who[] = ["obs", "dis", "mot", "ego"];
const H1: Record<Who, number> = { obs: 490, dis: 490, mot: 230, ego: 230 };
const laneBox = (w: Who, ts: number) => {
  let t1 = TOP;
  for (const o of ORDER1) { if (o === w) break; t1 += H1[o]; }
  const u = eo((ts - RESORT) / 0.45);
  return { top: lerp(TOP + LANES.indexOf(w) * LH, t1, u), h: lerp(LH, H1[w], u) };
};
const DAYS: [number, number][] = [[0, 1], [5.2, 2], [9.6, 3], [16.6, 4], [20.1, 5], [23.6, 6], [27.0, 7]];
const dayAt = (ts: number) => DAYS.reduce((d, [t, n]) => (ts >= t ? n : d), 1);
const FIN = 31.8;

/* ───────── мир полосы ───────── */
const FL = 1000, SEAT = 945, HX = 480;
const gy = (p: Pose) => onGround(p, FL, 1);
const P = {
  egoStand: std({ lean: -8, head: -12, aF: [24, 40], aB: [-14, 30] }),
  motStand: std({ lean: -4, head: -8, aF: [36, 70], aB: [-20, 50] }),
  obsStand: std({ lean: 16, head: 16, aF: [10, 30], aB: [0, 30] }),
  disStand: std({ lean: 0, head: 2, aF: [4, 8], aB: [-4, 8] }),
  sitDown: { lean: 18, head: 6, aF: [50, 60], aB: [40, 60], lF: [60, 70], lB: [50, 70] },
  egoT1: sit({ lean: 6, head: 8, aF: [72, 62], aB: [62, 66] }),
  egoT2: sit({ lean: 6, head: 9, aF: [80, 52], aB: [66, 60] }),
  egoWind: sit({ lean: -8, head: -12, aF: [158, 70], aB: [62, 66] }),
  egoEnter: sit({ lean: 14, head: 4, aF: [94, 6], aB: [62, 66] }),
  egoJolt: sit({ lean: 18, head: 12, aF: [64, 96], aB: [54, 90] }),
  egoCross: sit({ lean: -20, head: -22, aF: [58, 115], aB: [48, 115] }),
  egoPhone: sit({ lean: -16, head: 18, aF: [62, 112], aB: [24, 40] }),
  egoSleep: sit({ lean: 44, head: 34, aF: [84, 112], aB: [76, 112] }),
  motCoil: sit({ lean: 24, head: 14, aF: [44, 100], aB: [34, 100] }),
  handsHead2: sit({ lean: 28, head: 26, aF: [84, 115], aB: [78, 115] }),
  disT1: sit({ lean: 6, head: 8, aF: [76, 60], aB: [66, 64] }),
  disT2: sit({ lean: 6, head: 8, aF: [82, 52], aB: [70, 58] }),
  disMouse: sit({ lean: 4, head: 10, aF: [70, 30], aB: [66, 64] }),
  disNod: sit({ lean: 8, head: 18, aF: [78, 58], aB: [68, 62] }),
  disSip: sit({ lean: -2, head: -14, aF: [136, 115], aB: [66, 64] }),
  disBack: sit({ lean: -4, head: -2, aF: [40, 96], aB: [32, 96] }),
  obsTape1: sit({ lean: 16, head: 20, aF: [96, 70], aB: [92, 70] }),
  obsTape2: sit({ lean: 10, head: 16, aF: [116, 6], aB: [58, 100] }),
  obsTape3: sit({ lean: 24, head: 28, aF: [80, 96], aB: [72, 100] }),
  obsPump: sit({ lean: -10, head: -18, aF: [150, 40], aB: [66, 70] }),
  obsSlam: sit({ lean: 30, head: 22, aF: [104, 8], aB: [66, 70] }),
  obsCollapse: sit({ lean: 52, head: 40, aF: [74, 30], aB: [66, 30] }),
} satisfies Record<string, Pose>;

type HoldX = "kb" | "phone" | "can" | "bottle" | null;
type CS = { x: number; y: number; pose: Pose; face: number; hold?: HoldX; trem?: number; live?: number; ls?: number };
const S = (pose: Pose, o: Partial<CS> = {}): CS => ({ x: HX, y: SEAT, pose, face: 1, ...o });
const G = (pose: Pose, x: number, o: Partial<CS> = {}): CS => ({ x, y: gy(pose), pose, face: 1, ...o });
/** Садится в кресло: стоит рядом → подскок → всем весом в сиденье → пружинит. hard — сила посадки. */
const sitIn = (ts: number, t0: number, stand: Pose, after: Pose, hard: number, x0 = 418): CS => {
  if (ts < t0) return G(stand, x0);
  const pose = track(ts, [[t0, stand], [t0 + 0.1, hard > 0.5 ? Q.hop : P.sitDown], [t0 + 0.2, hard > 0.5 ? Q.slamIn : P.sitDown], [t0 + 0.38, after]]);
  const y = kv(ts, [[t0, gy(stand)], [t0 + 0.1, SEAT - 40 * hard - 8, "o"], [t0 + 0.2, SEAT + 7 * hard, "i"], [t0 + 0.29, SEAT - 3 * hard, "o"], [t0 + 0.38, SEAT, "io"]]);
  return { x: kv(ts, [[t0, x0], [t0 + 0.2, HX, "o"]]), y, pose, face: 1 };
};

/** EGO: один промпт → «EASY.» → лимит: «SCAM.», руки скрещены → $0: телефон, «NOT WORTH IT» → голову на стол. */
const egoAt = (ts: number): CS => {
  if (ts < 0.75) return sitIn(ts, 0.35, P.egoStand, P.egoT1, 0.8);
  if (ts < 1.38) return S(cycle(ts, [P.egoT1, P.egoT2], 0.26));
  if (ts < 1.75) return S(track(ts, [[1.38, P.egoT1], [1.5, P.egoWind], [1.56, P.egoEnter], [1.64, P.egoEnter], [1.75, Q.smug]]));
  if (ts < 3.5) return S(Q.smug, { x: HX + 4 * Math.sin((ts - 1.75) * 2.4), live: 0.8 });
  if (ts < 5.62) return S(blend(Q.smug, P.egoPhone, ts, 3.5, 0.25, eo), { hold: ts > 3.6 ? "phone" : null });
  if (ts < 7.8) return S(track(ts, [[5.62, P.egoPhone], [5.72, P.egoJolt], [5.86, P.egoJolt], [5.98, P.egoCross], [7.8, P.egoCross]]), { trem: ts < 6.3 ? 0.4 : 0 });
  if (ts < 10.2) return S(blend(P.egoCross, P.egoPhone, ts, 7.8, 0.3), { hold: ts > 7.95 ? "phone" : null });
  if (ts < 13.4) return S(mix(P.egoPhone, P.egoJolt, pulse(ts, 10.2, 0.08, 0.1, 0.2)), { hold: "phone" });
  return S(blend(P.egoPhone, P.egoSleep, ts, 13.4, 0.55, ei), { live: 0.5, ls: 0.5 });
};

/** MOTIVATION: прыгает от радости → паника на лимите → BUILD FAILED → клавиатура в постер → сползает → QUIT. */
const MOT_THROW = 11.89, MOT_IMP = 12.0, CAP_OFF = 13.45;
const motAt = (ts: number): CS => {
  if (ts < 0.88) return { ...sitIn(ts, 0.5, P.motStand, Q.typeH1, 1), live: 1.4, ls: 2 };
  if (ts < 2.0) return S(cycle(ts, [Q.typeH1, Q.typeH2], 0.12));
  if (ts < 2.1) return S(blend(Q.typeH1, P.motCoil, ts, 2.0, 0.1, ei));
  if (ts < 2.95) {
    const j = clamp((ts - 2.1) / 0.45, 0, 1);
    const pose = track(ts, [[2.1, P.motCoil], [2.17, Q.cheerAir], [2.55, Q.cheerAir], [2.62, Q.cheerCrouch], [2.78, Q.cheer], [2.95, Q.cheer]]);
    return { x: kv(ts, [[2.1, HX], [2.5, 440, "o"]]), y: gy(pose) - 75 * Math.sin(Math.PI * j), pose, face: 1 };
  }
  if (ts < 3.33) return sitIn(ts, 2.95, Q.cheer, Q.typeH1, 0.9, 440);
  if (ts < 5.7) return S(cycle(ts, [Q.typeH1, Q.typeH2], 0.12));
  if (ts < 7.6) return S(ts < 5.95 ? track(ts, [[5.7, Q.typeH1], [5.76, Q.recoil], [5.95, Q.handsHead]]) : cycle(ts, [Q.handsHead, P.handsHead2], 0.5), { trem: 0.5 });
  if (ts < 7.85) return S(blend(Q.handsHead, Q.typeH1, ts, 7.6, 0.25));
  if (ts < 10.0) return S(cycle(ts, [Q.typeH1, Q.typeH2], 0.11), { trem: 0.3 });
  if (ts < 10.9) {
    const conv = pulse(ts, 10.0, 0.05, 0.22, 0.1);
    return S(mix(cycle(ts, [Q.typeH1, Q.typeH2], 0.09), Q.recoil, conv), { x: HX + conv * (step(ts, 60, "mc") - 0.5) * 12, trem: 0.6 + conv });
  }
  if (ts < 11.3) return S(cycle(ts, [Q.hammer1, Q.hammer2], 0.16), { trem: 0.7 });
  if (ts < 11.45) { const u = eo((ts - 11.3) / 0.15); return { x: lerp(HX, 470, u), y: lerp(SEAT, gy(Q.rise), u), pose: mix(Q.hammer2, Q.rise, u), face: 1, trem: 0.5 }; }
  if (ts < 11.6) return G(blend(Q.rise, Q.grab, ts, 11.45, 0.12, eo), 470, { hold: ts > 11.55 ? "kb" : null, trem: 0.5 });
  if (ts < 11.82) return G(track(ts, [[11.6, Q.grab], [11.68, Q.liftMid], [11.75, Q.windUp], [11.82, Q.windUp]]), kv(ts, [[11.6, 470], [11.82, 478, "io"]]), { face: ts < 11.63 ? 1 : -1, hold: "kb", trem: 0.6 });
  if (ts < 12.4) return G(track(ts, [[11.82, Q.windUp], [MOT_THROW, Q.throwP], [MOT_IMP, Q.follow], [12.4, Q.pant]]), kv(ts, [[11.82, 478], [11.95, 455, "o"]]), { face: -1, hold: ts < MOT_THROW ? "kb" : null, ls: 3, trem: 0.6 });
  if (ts < 13.0) return G(legs(Q.stagger, cycle(-ts, WALK, 0.7)), kv(ts, [[12.4, 455], [13.0, 380, "io"]]), { face: ts < 12.45 ? -1 : 1, ls: 2.5, trem: 0.4 });
  if (ts < CAP_OFF) return G(track(ts, [[13.0, Q.bumpWall], [13.1, Q.leanWall], [13.3, Q.leanWall], [CAP_OFF, Q.headBack]]), 380, { live: 0.3 });
  if (ts < 14.45) { const u = (ts - CAP_OFF) / 1.0; return G(mix(Q.headBack, Q.floorSit, ei(u) * 0.85 + eio(u) * 0.15), 380, { live: 0.2 }); }
  return G(track(ts, [[14.45, Q.floorSit], [14.55, Q.floorSitB], [15.2, Q.floorHug], [END, Q.floorHug]]), 380, { live: 0.6, ls: 0.6 });
};
const motGear = (ts: number) => kv(ts, [[0, 0], [2.1, 0], [2.14, -12, "o"], [2.6, -4, "io"], [3.2, 0], [10.0, 0], [10.04, 10, "o"], [10.6, 6], [11.6, 6], [11.85, -12, "o"], [12.0, 10, "o"], [13.0, 14, "io"]]);

/** OBSESSION: молча печатает → на лимите вдвое быстрее, искры → ошибки бьют током, «AGAIN.», заклеивает руки → без сна, рывками. */
const ERR_O = [10.1, 10.9, 11.7, 12.5, 13.3];
const OPAY = [19.4, 22.9, 26.3];
const obsAt = (ts: number): CS => {
  if (ts < 1.03) return { ...sitIn(ts, 0.65, P.obsStand, Q.typeX1, 0.6), trem: 0.2 };
  if (ts < 5.78) return S(cycle(ts, [Q.typeX1, Q.typeX2], 0.12), { trem: 0.15 });
  if (ts < 6.0) return S(track(ts, [[5.78, Q.typeX1], [5.84, Q.recoil], [6.0, Q.typeX1]]), { trem: 0.3 });
  if (ts < 10.1) return S(cycle(ts, [Q.typeX1, Q.typeX2], 0.06), { trem: 0.6 });
  if (ts < 13.9) {
    const base = ts > 12.85 && ts < 13.25 ? cycle(ts, [Q.hammer1, P.obsSlam], 0.14) : cycle(ts, [Q.typeX1, Q.typeX2], 0.055);
    const c = Math.max(...ERR_O.map((t) => pulse(ts, t, 0.05, 0.17, 0.08)));
    return S(mix(base, Q.recoil, c), { x: HX + c * (step(ts, 60, "oc") - 0.5) * 14, trem: 0.9 + 0.8 * c });
  }
  if (ts < 14.9) return S(track(ts, [[13.9, Q.typeX1], [14.1, P.obsTape1], [14.3, P.obsTape1], [14.45, P.obsTape2], [14.6, P.obsTape2], [14.75, P.obsTape3], [14.9, Q.typeX1]]), { trem: 0.5 });
  if (ts >= 20.55 && ts < 21.25) return S(track(ts, [[20.55, Q.typeX1], [20.65, Q.chug], [20.95, Q.chug], [21.02, Q.crush], [21.12, Q.fling], [21.25, Q.typeX1]]), { hold: ts < 21.12 ? "can" : null, trem: 0.3 });
  if (ts < 30.55) {
    const base = cycle(ts, [Q.typeX1, Q.typeX2], 0.06);
    const p = OPAY.find((t) => ts >= t && ts < t + 0.45);
    if (p !== undefined) return S(track(ts, [[p, base], [p + 0.07, P.obsPump], [p + 0.2, P.obsSlam], [p + 0.45, base]]), { trem: 0.3 });
    return S(base, { trem: kv(ts, [[14.9, 0.4], [27, 1.0, "io"], [30.5, 1.2]]) });
  }
  if (ts < 30.75) return S(blend(Q.typeX1, P.obsPump, ts, 30.55, 0.07, eo), { trem: 0.4 });
  return S(blend(P.obsPump, P.obsCollapse, ts, 30.75, 0.4, ei), { trem: ts < 31.15 ? 0.4 : 0.22, live: 0.5 });
};

/** DISCIPLINE: ровно печатает; лимит — одно движение мышью; локальные магазины; кивок на каждую оплату; вода по расписанию. */
const DPAY = [15.6, 18.0, 21.6, 25.2];
const disAt = (ts: number): CS => {
  if (ts < 1.18) return sitIn(ts, 0.8, P.disStand, P.disT1, 0.15);
  if (ts >= 30.0) return S(blend(P.disT1, P.disBack, ts, 30.05, 0.35, eo), { live: 0.6 });
  const sip = [20.3, 23.8].find((t) => ts >= t && ts < t + 0.7);
  if (sip !== undefined) return S(track(ts, [[sip, P.disT1], [sip + 0.15, P.disSip], [sip + 0.5, P.disSip], [sip + 0.7, P.disT1]]), { hold: "bottle" });
  if (ts >= 5.95 && ts < 6.5) return S(track(ts, [[5.95, P.disT1], [6.1, P.disMouse], [6.35, P.disMouse], [6.5, P.disT1]]));
  const base = cycle(ts, [P.disT1, P.disT2], 0.2), n = DPAY.find((t) => ts >= t && ts < t + 0.45);
  return S(n !== undefined ? mix(base, P.disNod, pulse(ts, n, 0.08, 0.12, 0.2)) : base);
};
const AT: Record<Who, (ts: number) => CS> = { ego: egoAt, mot: motAt, obs: obsAt, dis: disAt };
const wearOf = (w: Who, ts: number): Wear => (w === "ego" ? "spikesw" : w === "mot" ? (ts < CAP_OFF ? "cap" : null) : w === "obs" ? "band" : null);

/* ───────── свет и состояние полос ───────── */
const NEON: Record<Who, KV> = {
  ego: [[0, 1.1], [1.6, 1.1], [1.75, 1.6, "o"], [2.4, 1.15, "io"], [5.6, 1.1], [5.98, 1.4, "o"], [6.6, 1.0, "io"], [10.2, 0.9], [13.4, 0.7, "io"], [14.0, 0.35, "i"], [15.2, 0.12, "io"], [END, 0.1]],
  mot: [[0, 1.2], [2.1, 1.2], [2.15, 2.0, "o"], [2.9, 1.3, "io"], [5.7, 1.2], [5.76, 0.8, "o"], [7.6, 0.75], [8.0, 1.1, "io"], [10.0, 1.1], [11.89, 1.5, "io"], [12.0, 1.8, "o"], [12.4, 1.0, "io"], [13.45, 0.7, "io"], [14.45, 0.12, "i"], [END, 0.08]],
  obs: [[0, 1.1], [6.0, 1.4, "o"], [14.9, 1.5, "io"], [27, 1.7, "io"], [30.5, 1.7], [30.55, 2.1, "o"], [30.75, 1.6, "io"], [31.15, 0.5, "i"], [END, 0.45]],
  dis: [[0, 1.1], [30.0, 1.1], [30.05, 1.7, "o"], [30.6, 1.25, "io"], [END, 1.25]],
};
const neonOf = (w: Who, ts: number) => {
  let n = kv(ts, NEON[w]);
  const fl = (a: number, b: number, amp: number) => { if (ts > a && ts < b) { const r = step(ts, 22, `${w}${a}`); n *= 1 - amp * (r > 0.8 ? 1 : r > 0.55 ? 0.35 : 0); } };
  if (w === "mot") fl(10.0, 12.4, 0.45);
  if (w === "obs") { fl(10.1, 13.9, 0.45); fl(27.0, 30.5, 0.25); }
  return n;
};
const redOf = (w: Who, ts: number) => {
  if (w === "mot" && ts > 10.0 && ts < 10.4) return step(ts, 30, "bf") > 0.4 ? 1 : 0.4;
  if (w === "obs") return Math.max(0, ...ERR_O.map((t) => (ts >= t && ts < t + 0.4 ? (1 - (ts - t) / 0.4) * (step(ts, 30, `re${t}`) > 0.3 ? 0.9 : 0.35) : 0)));
  return 0;
};
const grayOf = (w: Who, ts: number) => (w === "mot" ? eo((ts - 14.6) / 0.4) : w === "ego" ? eo((ts - 15.0) / 0.4) : 0);
const caOf = (w: Who, ts: number) => {
  const wd = (a: number, d: number, amp: number) => (ts >= a && ts < a + d ? amp * (1 - (ts - a) / d) : 0);
  if (w === "mot") return Math.max(wd(10.0, 0.35, 6), wd(MOT_IMP, 0.25, 5));
  if (w === "obs") return Math.max(0, ...ERR_O.map((t) => wd(t, 0.25, 4)), wd(30.55, 0.25, 3));
  if (w === "dis") return wd(30.0, 0.2, 2.5);
  return 0;
};
const VIG: Record<Who, KV> = {
  ego: [[0, 0.5], [13.4, 0.5], [15.0, 0.75, "io"], [END, 0.75]],
  mot: [[0, 0.5], [13.45, 0.5], [14.6, 0.85, "io"], [END, 0.85]],
  obs: [[0, 0.45], [14.9, 0.5], [27, 0.92, "io"], [30.55, 0.92], [30.62, 0.55, "o"], [END, 0.6]],
  dis: [[0, 0.42], [END, 0.42]],
};

/* ───────── камеры полос: ключи + отдача + направленная тряска + «ручная» дрожь ───────── */
const ZK: Record<Who, KV> = {
  ego: [[0, 1], [1.5, 1.12, "io"], [1.72, 0.98, "o"], [3.5, 1.05, "io"], [5.55, 1.12, "io"], [5.6, 1.0, "o"], [6.0, 1.15, "o"], [9.6, 1.05, "io"], [10.2, 1.15, "o"], [13.4, 1.12, "io"], [14.0, 1.25, "i"], [END, 1.3, "io"]],
  mot: [[0, 1], [0.9, 1.04, "io"], [2.0, 1.14, "io"], [2.12, 0.86, "o"], [3.3, 1.0, "io"], [5.6, 1.12, "io"], [5.68, 1.0, "o"], [6.0, 1.18, "o"], [7.6, 1.22, "io"], [9.6, 1.12, "io"], [10.0, 1.25, "o"],
    [11.25, 1.32, "io"], [11.35, 0.9, "o"], [11.8, 0.96, "io"], [11.9, 1.06, "o"], [13.0, 1.0, "io"], [14.45, 1.3, "i"], [16.6, 1.25, "io"], [END, 1.3, "io"]],
  obs: [[0, 1], [1.0, 1.06, "io"], [5.7, 1.18, "io"], [5.76, 1.0, "o"], [6.05, 1.14, "o"], [9.6, 1.25, "io"], [10.1, 1.05, "o"], [13.9, 1.3, "io"], [14.45, 1.45, "o"], [14.9, 1.15, "o"], [16.6, 1.12],
    [17.0, 1.0, "o"], [19.35, 1.03, "io"], [19.4, 1.09, "o"], [22.85, 1.12, "io"], [22.9, 1.18, "o"], [26.25, 1.21, "io"], [26.3, 1.27, "o"], [30.5, 1.4, "io"], [30.55, 1.0, "o"], [31.2, 1.06, "io"], [END, 1.1, "io"]],
  dis: [[0, 1], [1.2, 1.03, "io"], [5.8, 1.1, "io"], [5.84, 1.0, "o"], [9.6, 1.08, "io"], [15.55, 1.12, "io"], [15.6, 1.17, "o"], [16.6, 1.17], [17.0, 1.0, "o"], [17.95, 1.02, "io"], [18.0, 1.07, "o"],
    [21.55, 1.09, "io"], [21.6, 1.14, "o"], [25.15, 1.16, "io"], [25.2, 1.21, "o"], [29.95, 1.35, "io"], [30.0, 1.0, "o"], [END, 1.05, "io"]],
};
const PXK: Partial<Record<Who, KV>> = { mot: [[0, 0], [11.3, 0], [11.45, -30, "o"], [12.0, -60, "o"], [13.0, -95, "io"], [END, -95]] };
const PYK: Partial<Record<Who, KV>> = { mot: [[0, 0], [2.1, 0], [2.18, -35, "o"], [2.9, 0, "io"], [11.3, 0], [11.45, -30, "o"], [CAP_OFF, -30], [14.45, 25, "i"], [16.6, 40, "io"], [END, 40]] };
const RECOIL: Record<Who, [number, number][]> = {
  ego: [[5.6, 22], [10.2, 14], [15.0, 10]],
  mot: [[5.68, 22], [10.0, 18], [14.6, 14]],
  obs: [[5.76, 20], ...ERR_O.map((t): [number, number] => [t, 9]), [19.4, 8], [22.9, 9], [26.3, 10], [30.55, 14]],
  dis: [[5.84, 18], ...DPAY.map((t): [number, number] => [t, 5]), [30.0, 14]],
};
const SHAKE: Record<Who, [number, number, number, number, number][]> = {
  ego: [[0.55, 5, 0.2, 0.3, 1], [1.56, 5, 0.18, 0.3, 1], [5.98, 7, 0.25, 0.3, 1], [13.95, 5, 0.25, 0.3, 1]],
  mot: [[0.7, 6, 0.2, 0.3, 1], [2.62, 8, 0.25, 0.3, 1], [3.15, 5, 0.2, 0.3, 1], [10.0, 10, 0.35, 1, 0.5], [11.0, 6, 0.15, 0.3, 1], [11.16, 6, 0.15, 0.3, 1], [11.3, 6, 0.2, 1, 0.5],
    [MOT_IMP, 30, 0.55, -1, 0.35], [13.0, 6, 0.2, -1, 0.4], [14.45, 9, 0.3, 0.3, 1]],
  obs: [[0.85, 5, 0.2, 0.3, 1], ...ERR_O.map((t): [number, number, number, number, number] => [t, 10, 0.3, 1, 0.6]), [12.92, 7, 0.15, 0.3, 1], [13.06, 7, 0.15, 0.3, 1], [13.2, 7, 0.15, 0.3, 1],
    [14.45, 4, 0.2, 1, 0.3], ...OPAY.map((t): [number, number, number, number, number] => [t + 0.2, 8, 0.25, 0.3, 1]), [30.55, 10, 0.35, 0.3, 1], [31.15, 8, 0.3, 0.3, 1]],
  dis: [[1.0, 3, 0.2, 0.3, 1], [30.0, 6, 0.3, 0.3, 1]],
};
const laneCam = (w: Who, ts: number, frame: number, h: number) => {
  const z = Math.max(h / 270, 1) * kv(ts, ZK[w]);
  let ry = 0, sx = 0, sy = 0;
  for (const [t, a] of RECOIL[w]) if (ts >= t && ts < t + 0.8) { const d = ts - t; ry += a * Math.exp(-d / 0.1) * Math.cos((2 * Math.PI * d) / 0.24); }
  for (const [t, a, dur, dx, dy] of SHAKE[w]) if (ts >= t && ts < t + dur) {
    const d = ts - t, env = a * Math.exp(-d / (dur / 3)), osc = Math.cos((2 * Math.PI * d) / 0.075);
    sx += env * (dx * osc + 0.35 * (random(`${w}x${frame}`) - 0.5)); sy += env * (dy * osc * 0.8 + 0.35 * (random(`${w}y${frame}`) - 0.5));
  }
  const k = LANES.indexOf(w) * 3;
  return { z, cx: HX - 20 / z + (PXK[w] ? kv(ts, PXK[w]!) : 0), cy: 885 + (PYK[w] ? kv(ts, PYK[w]!) : 0), sx: sx + 1.6 * noise(ts, 1 + k), sy: sy + ry + 1.4 * noise(ts, 2 + k), rot: 0.25 * noise(ts, 3 + k) };
};
const GSHAKE: [number, number, number, number, number][] = [[0.0, 10, 0.4, 0.5, 1], [5.6, 12, 0.45, 0.3, 1], [MOT_IMP, 8, 0.35, -1, 0.4], [14.6, 8, 0.3, 0.3, 1], [16.6, 6, 0.3, 0.3, 1], [27.0, 6, 0.3, 0.3, 1], [30.0, 10, 0.4, 0.3, 1], [33.2, 14, 0.5, 0.4, 1]];

/* ───────── комнаты: у каждого архетипа своя ───────── */
const TH: Record<Who, { w0: string; w1: string; f0: string; f1: string; desk: string; deskE: string; chair: string }> = {
  ego: { w0: "#1c140e", w1: "#2c1d12", f0: "#2b2119", f1: "#0d0a08", desk: "#cfd4da", deskE: "#8d949c", chair: "#17171b" },
  mot: { w0: "#0f141e", w1: "#1c2433", f0: "#261d17", f1: "#0c0907", desk: "#3b2d22", deskE: "#6b543e", chair: "#232a36" },
  obs: { w0: "#120709", w1: "#220d10", f0: "#1a0f0f", f1: "#060303", desk: "#211719", deskE: "#3a2629", chair: "#1a1214" },
  dis: { w0: "#0e1622", w1: "#17283b", f0: "#1b2430", f1: "#0a0e14", desk: "#2b3442", deskE: "#4a5668", chair: "#1d2633" },
};
const NOTES = Array.from({ length: 40 }, (_, i) => ({ x: 205 + random(`nx${i}`) * 200, y: 765 + random(`ny${i}`) * 105, r: (random(`nr${i}`) - 0.5) * 24, c: ["#f5d547", "#ff7aa8", "#ff5a5a", "#ffd08a"][i % 4] }));
const CITY = Array.from({ length: 6 }, (_, i) => ({ x: 852 + i * 21, w: 13 + random(`cw${i}`) * 8, h: 30 + random(`ch${i}`) * 60 }));
const OCLOCK = ["22:10", "01:47", "03:58", "02:36", "04:12", "05:09", "23:57"];
const Backdrop: React.FC<{ w: Who; ts: number }> = ({ w, ts }) => {
  const d = dayAt(ts);
  const posterRot = w === "mot" ? kv(ts, [[0, 0], [MOT_IMP, 0], [MOT_IMP + 0.08, 24, "o"], [MOT_IMP + 0.35, 17, "io"]]) : 0;
  return (
    <g>
      <rect x={-900} y={480} width={2800} height={FL - 480} fill={`url(#wl_${w})`} />
      <rect x={-900} y={FL} width={2800} height={500} fill={`url(#fl_${w})`} />
      {[10, 26, 50, 86, 140].map((dd, i) => <line key={i} x1={-900} y1={FL + dd} x2={1900} y2={FL + dd} stroke="#000" strokeOpacity={0.3} strokeWidth={2} />)}
      <rect x={-900} y={FL - 10} width={2800} height={10} fill="#07090d" />
      {w === "ego" && (
        <g>
          <line x1={-900} y1={742} x2={1900} y2={742} stroke="#ff8a3d" strokeWidth={26} strokeOpacity={0.1} />
          <line x1={-900} y1={742} x2={1900} y2={742} stroke="#ffc49a" strokeWidth={3} />
          <text x={340} y={868} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={40} fill="none" stroke="#ff8a3d" strokeWidth={9} strokeOpacity={0.22}>BOSS</text>
          <text x={340} y={868} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={40} fill="none" stroke="#ffe0c6" strokeWidth={2}>BOSS</text>
          <rect x={180} y={806} width={72} height={80} fill="#120d09" stroke="#c9a25a" strokeWidth={3} />
          <circle cx={216} cy={842} r={23} fill="#d4a63c" /><circle cx={216} cy={842} r={14} fill="none" stroke="#a37b25" strokeWidth={1.5} /><circle cx={216} cy={842} r={5} fill="#120d09" />
          <line x1={860} y1={836} x2={860} y2={FL} stroke="#2a2a30" strokeWidth={4} />
          <circle cx={860} cy={806} r={30} fill="none" stroke="#ffffff" strokeWidth={20} strokeOpacity={0.1} />
          <circle cx={860} cy={806} r={30} fill="none" stroke="#fff4e8" strokeWidth={6} />
        </g>
      )}
      {w === "mot" && (
        <g>
          <rect x={846} y={758} width={140} height={118} fill="#0a1222" />
          {CITY.map((b, i) => <rect key={i} x={b.x} y={876 - b.h} width={b.w} height={b.h} fill="#0f1726" />)}
          {CITY.map((b, i) => <rect key={`l${i}`} x={b.x + 4} y={876 - b.h + 8} width={3} height={4} fill="#ffd98a" opacity={0.7} />)}
          <rect x={846} y={758} width={140} height={118} fill="none" stroke="#0a0d12" strokeWidth={7} />
          <line x1={916} y1={758} x2={916} y2={876} stroke="#0a0d12" strokeWidth={4} />
          <rect x={150} y={782} width={66} height={60} fill="#2a1a12" stroke="#0a0d12" strokeWidth={3} />
          <text x={183} y={808} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={13} fill="#f5b83d">NO</text>
          <text x={183} y={826} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={13} fill="#f5b83d">EXCUSES</text>
          <g transform={`rotate(${posterRot} 262 770)`}>
            <rect x={262} y={770} width={76} height={102} fill="#16233b" stroke="#0a0d12" strokeWidth={3} />
            <path d="M 300 790 Q 311 808 307 828 L 293 828 Q 289 808 300 790 Z" fill={C.gold} opacity={0.9} />
            <path d="M 293 824 L 285 836 L 293 832 Z M 307 824 L 315 836 L 307 832 Z" fill={C.gold} opacity={0.9} />
            <text x={300} y={858} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={12} fill={C.gold} letterSpacing={1}>DREAM BIG</text>
            {ts > MOT_IMP && <path d="M 300 822 L 286 806 M 300 822 L 318 812 M 300 822 L 292 846 M 300 822 L 322 836 M 286 806 L 276 800" stroke="#e8eef5" strokeWidth={1.6} fill="none" opacity={0.85} />}
          </g>
        </g>
      )}
      {w === "obs" && (
        <g>
          {NOTES.slice(0, 10 + d * 4).map((n, i) => <rect key={i} x={n.x} y={n.y} width={17} height={17} fill={n.c} opacity={0.72} transform={`rotate(${n.r} ${n.x + 8} ${n.y + 8})`} />)}
          <rect x={820} y={784} width={92} height={38} rx={4} fill="#0a0505" stroke="#3a1a1a" strokeWidth={2} />
          <text x={866} y={813} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} fill="#ff3b3b" letterSpacing={2}>{OCLOCK[d - 1]}</text>
        </g>
      )}
      {w === "dis" && (
        <g>
          <rect x={196} y={790} width={222} height={84} rx={4} fill="#1c2a3c" stroke="#3a5272" strokeWidth={2} />
          <text x={208} y={808} fontFamily={FONT} fontWeight={700} fontSize={13} fill="#9fc4ea" letterSpacing={2}>7 DAYS</text>
          {Array.from({ length: 7 }, (_, i) => {
            const x = 206 + i * 29.5, y = 815;
            return (
              <g key={i}>
                <rect x={x} y={y} width={25} height={25} fill="none" stroke={i === d - 1 ? "#4DA3FF" : "#8a96a6"} strokeWidth={i === d - 1 ? 3 : 1.5} />
                {i < d - 1 && <path d={`M ${x + 5} ${y + 5} L ${x + 20} ${y + 20} M ${x + 20} ${y + 5} L ${x + 5} ${y + 20}`} stroke="#EF4444" strokeWidth={3} strokeLinecap="round" />}
              </g>
            );
          })}
          <rect x={206} y={851} width={190 * clamp(DPAY.filter((t) => ts >= t).length / 5 + (ts >= 30 ? 0.2 : 0), 0, 1)} height={8} rx={4} fill="#4DA3FF" />
          <rect x={845} y={772} width={150} height={6} fill="#2b3442" />
          {[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={852 + i * 15} y={742} width={11} height={30} fill={["#4a5668", "#5f6f86", "#3b4656"][i % 3]} />)}
          <path d="M 860 1000 L 852 960 L 888 960 L 880 1000 Z" fill="#3a4656" />
          <path d="M 870 960 Q 850 930 858 912 M 870 960 Q 880 924 896 918 M 870 960 Q 868 936 874 920" stroke="#3f7d4f" strokeWidth={5} fill="none" strokeLinecap="round" />
        </g>
      )}
    </g>
  );
};

/** Экран монитора: что сейчас происходит у героя. */
type MonK = "off" | "chat" | "limit" | "error" | "code" | "free" | "shop" | "money";
const monOf = (w: Who, ts: number): MonK => {
  if (ts < 0.9) return "off";
  if (w === "ego") return ts < 5.6 ? "chat" : ts < 13.4 ? "limit" : "off";
  if (w === "mot") return ts < 5.68 ? "chat" : ts < 7.85 ? "limit" : ts < 10.0 ? "chat" : "error";
  if (w === "obs") {
    if (ts >= 30.55) return "money";
    if (ts >= 5.76 && ts < 6.0) return "limit";
    if (ERR_O.some((t) => ts >= t && ts < t + 0.45)) return "error";
    return ts < 5.76 ? "chat" : "code";
  }
  return ts >= 30.0 ? "money" : ts < 5.84 ? "chat" : ts < 6.3 ? "limit" : ts < 12.4 ? "free" : "shop";
};
const MON_BG: Record<MonK, string> = { off: "#10151d", chat: "#5fa8f0", limit: "#f59e0b", error: "#e2403f", code: "#101a13", free: "#1f9d55", shop: "#e7f2ea", money: "#ffd36b" };
const Monitor: React.FC<{ k: MonK; ts: number }> = ({ k, ts }) => {
  const tx = (s: string, y: number, size: number, fill: string) => <text x={680} y={y} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={size} fill={fill}>{s}</text>;
  return (
    <g>
      <ellipse cx={680} cy={886} rx={24} ry={3.5} fill="#11151c" />
      <rect x={676} y={856} width={8} height={30} fill="#161b24" />
      <rect x={622} y={766} width={116} height={92} rx={4} fill="#0a0d12" />
      <rect x={628} y={772} width={104} height={80} fill={MON_BG[k]} opacity={k === "error" && step(ts, 16, "mf") > 0.7 ? 0.6 : 0.95} />
      {k === "chat" && <g opacity={0.6}><rect x={636} y={782} width={52} height={10} rx={4} fill="#ffffff" /><rect x={668} y={798} width={56} height={10} rx={4} fill="#0a2540" /><rect x={636} y={814} width={70} height={10} rx={4} fill="#ffffff" /><rect x={676} y={830} width={48} height={10} rx={4} fill="#0a2540" /></g>}
      {k === "limit" && <>{tx("LIMIT REACHED", 794, 11, "#3a2203")}{tx("$200/MO", 826, 24, "#1a1206")}</>}
      {k === "error" && <>{tx("ERROR", 822, 26, "#ffffff")}<path d="M 640 838 L 720 838" stroke="#ffffff" strokeWidth={2} opacity={0.6} /></>}
      {k === "code" && Array.from({ length: 6 }, (_, i) => <rect key={i} x={634 + ((i * 13) % 20)} y={780 + i * 11} width={30 + ((i * 37 + Math.floor(ts * 12)) % 60)} height={5} rx={2} fill="#4ade80" opacity={0.75} />)}
      {k === "free" && <>{tx("FREE AI TOOLS", 790, 11, "#eafff1")}<rect x={636} y={800} width={88} height={8} rx={3} fill="#eafff1" opacity={0.6} /><rect x={636} y={814} width={60} height={8} rx={3} fill="#eafff1" opacity={0.6} /><rect x={636} y={828} width={76} height={8} rx={3} fill="#eafff1" opacity={0.6} /></>}
      {k === "shop" && <>
        {Array.from({ length: 6 }, (_, i) => <rect key={i} x={634 + (i % 3) * 32} y={778 + Math.floor(i / 3) * 30} width={28} height={26} rx={2} fill={["#f59e0b", "#4DA3FF", "#ef4444", "#22c55e", "#a78bfa", "#f472b6"][i]} opacity={0.85} />)}
        <rect x={694} y={834} width={34} height={14} rx={3} fill="#16a34a" />{tx("$50", 845, 11, "#ffffff")}
      </>}
      {k === "money" && <>{tx("$1,000", 822, 26, "#3a2a00")}{tx("GOAL REACHED", 840, 10, "#5a4200")}</>}
    </g>
  );
};
const TYPING: Record<Who, [number, number][]> = { ego: [[1.0, 1.38]], mot: [[0.95, 2.0], [3.3, 5.7], [7.85, 10.9]], obs: [[1.0, 5.78], [6.0, 13.9], [14.9, 30.55]], dis: [[1.2, 30.0]] };
const OCANS = [0, 1, 2, 3, 5, 7, 9];
const Bottle: React.FC = () => <g><rect x={-5} y={-12} width={10} height={24} rx={3} fill="#9fd0ff" fillOpacity={0.45} stroke="#4DA3FF" strokeWidth={1.6} /><rect x={-3} y={-16} width={6} height={4} rx={1} fill="#2b3a4d" /></g>;
const Desk: React.FC<{ w: Who; ts: number; hold?: HoldX }> = ({ w, ts, hold }) => {
  const th = TH[w], typing = TYPING[w].some(([a, b]) => ts > a && ts < b);
  const jit = typing ? (random(`kj${w}${Math.floor(ts * 30)}`) - 0.5) * (w === "obs" ? 3 : 1.6) : 0;
  const k = monOf(w, ts), d = dayAt(ts);
  return (
    <g>
      <ellipse cx={680} cy={815} rx={150} ry={110} fill={`url(#mg_${w})`} />
      <rect x={512} y={896} width={8} height={FL - 896} fill={th.deskE} opacity={0.6} />
      <rect x={705} y={896} width={95} height={FL - 896} fill={th.desk} stroke="#0a0d12" strokeWidth={2} opacity={w === "ego" ? 0.85 : 1} />
      {[912, 942, 972].map((y) => <line key={y} x1={710} y1={y + 22} x2={795} y2={y + 22} stroke="#0a0d12" strokeWidth={2} opacity={0.6} />)}
      <rect x={505} y={888} width={300} height={10} fill={th.desk} stroke="#0a0d12" strokeWidth={2} />
      <line x1={507} y1={889} x2={803} y2={889} stroke={th.deskE} strokeWidth={2} />
      <Monitor k={k} ts={ts} />
      {w === "mot" && <g><path d="M 790 888 L 800 888 M 795 888 L 782 820 L 758 808" stroke="#1a1f28" strokeWidth={5} fill="none" strokeLinecap="round" /><path d="M 748 800 L 772 812 L 762 824 Z" fill="#2a303b" /><path d="M 758 818 L 700 888 L 800 888 Z" fill="#ffcf7a" opacity={0.1} /></g>}
      {w === "obs" && <g>
        <path d="M 795 888 L 790 830 L 770 818" stroke="#1a1012" strokeWidth={5} fill="none" strokeLinecap="round" /><path d="M 760 810 L 782 822 L 772 832 Z" fill="#3a1416" />
        <path d="M 772 826 L 720 888 L 805 888 Z" fill="#ff3b3b" opacity={0.12} />
        {Array.from({ length: OCANS[d - 1] }, (_, i) => i < 4
          ? <g key={i} transform={`translate(${752 + i * 12} ${880})`}><Can /></g>
          : <g key={i} transform={`translate(${560 + (i - 4) * 30} ${FL - 5}) rotate(${80 + i * 23})`}><Can /></g>)}
      </g>}
      {w === "dis" && hold !== "bottle" && <g transform="translate(772 876)"><Bottle /></g>}
      {w === "ego" && <g><rect x={738} y={866} width={18} height={22} rx={2} fill="#1b1b1f" stroke="#ff8a3d" strokeWidth={1.5} /><text x={747} y={882} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={8} fill="#ff8a3d">CEO</text></g>}
      {w === "ego" && ts > 13.5 && <rect x={548} y={883} width={22} height={5} rx={1.5} fill="#0b0e13" stroke="#55606f" strokeWidth={1} />}
      {!(w === "mot" && ts > 11.55) && <g transform={`translate(${581 + jit} 888)`}><KbSide taped={w === "obs" && ts > 14.75} /></g>}
    </g>
  );
};
const Chair: React.FC<{ w: Who; x: number }> = ({ w, x }) => {
  const c = TH[w].chair, bt = w === "ego" ? 812 : w === "obs" ? 872 : 852;
  return (
    <g>
      {[-26, 0, 26].map((d) => <line key={d} x1={x} y1={988} x2={x + d} y2={FL - 6} stroke="#11151c" strokeWidth={5} strokeLinecap="round" />)}
      <rect x={x - 3.5} y={955} width={7} height={34} fill="#1a1f28" />
      <rect x={x - 34} y={947} width={68} height={11} rx={5} fill={c} stroke="#0a0d12" strokeWidth={2} />
      <path d={`M ${x - 30} 952 L ${x - 40} ${bt + 10} Q ${x - 41} ${bt} ${x - 32} ${bt} L ${x - 26} ${bt} L ${x - 20} 950 Z`} fill={c} stroke="#0a0d12" strokeWidth={2} />
      {w === "ego" && <path d={`M ${x - 35} ${bt + 14} L ${x - 26} 938`} stroke="#ff8a3d" strokeWidth={4} />}
    </g>
  );
};

/* ───────── реквизит в движении ───────── */
const IMPM = { x: 300, y: 822 };
const MotKb: React.FC<{ ts: number; from: { x: number; y: number } }> = ({ ts, from }) => {
  if (ts < MOT_THROW) return null;
  if (ts < MOT_IMP) { const u = eo((ts - MOT_THROW) / (MOT_IMP - MOT_THROW)); return <g transform={`translate(${lerp(from.x, IMPM.x, u)} ${lerp(from.y, IMPM.y, u) - 20 * Math.sin(Math.PI * u)}) rotate(${-260 * u})`}><KbSide /></g>; }
  const age = Math.min(ts - MOT_IMP, 0.7), fall = clamp((ts - MOT_IMP) / 0.3, 0, 1);
  return (
    <g>
      {fall < 1 ? <g transform={`translate(${IMPM.x + 10 * fall} ${lerp(IMPM.y, FL - 6, ei(fall))}) rotate(${-260 - 160 * fall})`}><KbSide /></g> : (
        <g>
          <g transform={`translate(290 ${FL - 4}) rotate(-8)`}><rect x={-20} y={-7} width={38} height={7} rx={2} fill="#262c37" stroke="#0a0d12" strokeWidth={2} /></g>
          <g transform={`translate(336 ${FL - 3}) rotate(10)`}><rect x={-18} y={-7} width={34} height={7} rx={2} fill="#262c37" stroke="#0a0d12" strokeWidth={2} /></g>
        </g>
      )}
      {Array.from({ length: 18 }, (_, i) => {
        const vx = (random(`kx${i}`) - 0.25) * 320, vy = -140 - random(`ky${i}`) * 260;
        const x = IMPM.x + vx * age, y = Math.min(FL - 3, IMPM.y + vy * age + 1000 * age * age);
        return <rect key={i} x={x - 2.5} y={y - 2.5} width={5} height={4} rx={1} fill="#4a5466" transform={`rotate(${random(`kr${i}`) * 360 + age * 900} ${x} ${y})`} />;
      })}
    </g>
  );
};
const MotCap: React.FC<{ ts: number; from: { x: number; y: number } }> = ({ ts, from }) => {
  if (ts < CAP_OFF) return null;
  const u = clamp((ts - CAP_OFF) / 0.45, 0, 1), x = lerp(from.x, 432, eo(u)), y = u < 1 ? lerp(from.y - 6, FL - 6, ei(u)) - 26 * Math.sin(Math.PI * u * 0.5) : FL - 6;
  return <g transform={`translate(${x} ${y}) rotate(${lerp(0, 190, eo(u))})`}><CapProp /></g>;
};
const SPARK_W: [number, number, number][] = [[6.0, 10.1, 0.5], [10.1, 13.9, 1], [14.9, 30.55, 0.8]];
const Sparks: React.FC<{ ts: number }> = ({ ts }) => {
  const out: React.ReactNode[] = [];
  for (const [a, b, dens] of SPARK_W) {
    if (ts < a || ts > b + 0.35) continue;
    const n = Math.floor((b - a) / 0.05);
    for (let i = Math.max(0, Math.floor((ts - a) / 0.05) - 8); i <= Math.min(n, Math.floor((ts - a) / 0.05)); i++) {
      if (random(`sd${a}${i}`) > dens * (ts > 27 ? 1 : 0.8)) continue;
      const t0 = a + i * 0.05, age = ts - t0;
      if (age < 0 || age > 0.32) continue;
      const vx = (random(`spx${a}${i}`) - 0.5) * 150, vy = 150 + random(`spy${a}${i}`) * 140, x0 = 556 + random(`sp0${a}${i}`) * 56;
      const x = x0 + vx * age, y = 882 - vy * age + 700 * age * age;
      out.push(<line key={`${a}${i}`} x1={x} y1={y} x2={x - vx * 0.025} y2={y + (vy - 1400 * age) * 0.025} stroke="#ffb08a" strokeWidth={1.6} strokeLinecap="round" opacity={1 - age / 0.32} />);
    }
  }
  return <g>{out}</g>;
};
const Zzz: React.FC<{ ts: number; x: number; y: number }> = ({ ts, x, y }) => (
  <g>{[0, 1, 2].map((i) => { const u = ((ts - 14.2 + i * 0.45) % 1.35) / 1.35; return ts > 14.2 + i * 0.1 && <text key={i} x={x + 10 + 26 * u} y={y - 20 - 50 * u} fontFamily={FONT} fontWeight={700} fontSize={14 + 10 * u} fill="#9aa4b1" opacity={Math.sin(Math.PI * u) * 0.8}>z</text>; })}</g>
);
const TAPE = <g><rect x={-6} y={-5} width={12} height={9} rx={2} fill="#e9e4d8" stroke="#9a948a" strokeWidth={1} /><line x1={-6} y1={-1} x2={6} y2={-1} stroke="#b9b2a5" strokeWidth={1} /></g>;
const holdNode = (k: HoldX | undefined) =>
  k === "kb" ? { node: <g transform="translate(0 -2)"><KbSide /></g>, level: true }
    : k === "phone" ? { node: <Phone lit={0.9} /> }
      : k === "can" ? { node: <Can /> }
        : k === "bottle" ? { node: <Bottle />, level: true } : undefined;

/* ───────── плашки, оплаты, штампы ───────── */
type LCard = { w: Who; land: number; b: number; kind: "limit" | "bal0" | "build" | "err"; k?: number };
const LCARDS: LCard[] = [
  { w: "ego", land: 5.6, b: 7.2, kind: "limit" }, { w: "mot", land: 5.68, b: 7.3, kind: "limit" }, { w: "obs", land: 5.76, b: 6.5, kind: "limit" }, { w: "dis", land: 5.84, b: 6.3, kind: "limit" },
  { w: "mot", land: 10.0, b: 11.25, kind: "build" }, { w: "ego", land: 10.2, b: 11.6, kind: "bal0" },
  ...ERR_O.map((t, i): LCard => ({ w: "obs", land: t, b: Math.min(t + 0.75, 13.95), kind: "err", k: i })),
];
const ERRTXT = ["ERROR 500", "TIMEOUT", "CRASHED", "ERROR 429", "FATAL ERROR"];
const LaneCard: React.FC<{ c: LCard; ts: number; top: number; h: number; s: number }> = ({ c, ts, top, h, s }) => {
  const a = c.land - 0.12;
  if (ts < a || ts > c.b) return null;
  const fall = ei((ts - a) / 0.12), sc = ts < c.land ? 1.15 : lerp(1.15, 1, eo((ts - c.land) / 0.14));
  const cx = 770 + (c.k ?? 0) * 8, cy = top + h * 0.42 + (c.k ?? 0) * 10 - (1 - fall) * (h * 0.42 + 90 * s);
  const op = clamp((c.b - ts) / 0.1, 0, 1), W2 = 210, H2 = 64;
  const ttl = c.kind === "limit" ? "CLAUDE" : c.kind === "bal0" ? "MY BANK" : "ERROR";
  const acc = c.kind === "limit" ? "#f59e0b" : c.kind === "bal0" ? "#22c55e" : C.red;
  return (
    <g opacity={op} transform={`translate(${cx} ${cy}) scale(${sc * s}) rotate(${c.kind === "err" ? (c.k! % 2 ? 2 : -2) : 0})`}>
      <rect x={-W2 + 6} y={-H2 + 8} width={W2 * 2} height={H2 * 2} rx={18} fill="#000" opacity={0.5} />
      <rect x={-W2} y={-H2} width={W2 * 2} height={H2 * 2} rx={18} fill={c.kind === "limit" || c.kind === "bal0" ? "#0f141c" : "#1a0b0d"} stroke={c.kind === "limit" || c.kind === "bal0" ? "#2a3442" : "#7f1d1d"} strokeWidth={3} />
      <circle cx={-W2 + 30} cy={-H2 + 26} r={8} fill={acc} />
      <text x={-W2 + 48} y={-H2 + 35} fontFamily={FONT} fontWeight={700} fontSize={24} letterSpacing={3} fill="#cdd6e1">{ttl}</text>
      {c.kind === "limit" && <text x={0} y={48} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={64} fill="#ffffff">$200<tspan fontSize={34} fill="#f59e0b">/MONTH</tspan></text>}
      {c.kind === "bal0" && <text x={0} y={50} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={70} fill={C.red}>$0.00</text>}
      {c.kind === "build" && <text x={0} y={44} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={58} fill={C.red}>BUILD FAILED</text>}
      {c.kind === "err" && <text x={0} y={44} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={54} fill={C.red}>{ERRTXT[c.k!]}</text>}
    </g>
  );
};
const PAYS: Record<Who, [number, number][]> = { ego: [], mot: [], obs: [[19.4, 200], [22.9, 600], [26.3, 900], [30.55, 1000]], dis: [[15.6, 50], [18.0, 150], [21.6, 400], [25.2, 750], [30.0, 1000]] };
const moneyOf = (w: Who, ts: number) => {
  let m = 0;
  PAYS[w].forEach(([t, v], i) => { if (ts >= t) m = lerp(i ? PAYS[w][i - 1][1] : 0, v, eo((ts - t) / 0.3)); });
  return m;
};
const STAMPS: [Who, number, string, string][] = [["mot", 14.6, "QUIT", "#EF4444"], ["ego", 15.0, "GAVE UP", "#EF4444"], ["dis", 30.0, "1ST", C.gold], ["obs", 30.55, "2ND", "#d6dde6"]];
const LaneInfo: React.FC<{ w: Who; ts: number; top: number; h: number; s: number; gray: number }> = ({ w, ts, top, h, s, gray }) => {
  const m = moneyOf(w, ts), col = mixHex(COL[w], "#6b7380", gray), full = m >= 1000;
  const pay = PAYS[w].find(([t]) => ts >= t - 0.08 && ts < t + 0.9);
  return (
    <g>
      <text x={36} y={top + 50 * s} fontFamily={FONT} fontWeight={700} fontSize={32 * s} letterSpacing={3 * s} fill={col} stroke="#05070a" strokeWidth={7 * s} paintOrder="stroke">{NAME[w]}</text>
      <text x={36 + 196 * s} y={top + 52 * s} fontFamily={FONT} fontWeight={700} fontSize={50 * s} fill={full ? C.gold : mixHex("#ffffff", "#8d99a6", gray)} stroke="#05070a" strokeWidth={8 * s} paintOrder="stroke">
        ${Math.round(m).toLocaleString("en-US")}<tspan fontSize={22 * s} fill="#8d99a6"> / $1,000</tspan>
      </text>
      <rect x={36} y={top + 64 * s} width={400 * s} height={8 * s} rx={4 * s} fill="#141922" stroke="#2c3541" strokeWidth={1.5} />
      <rect x={36} y={top + 64 * s} width={400 * s * clamp(m / 1000, 0, 1)} height={8 * s} rx={4 * s} fill={full ? C.gold : COL[w]} />
      {pay && (() => {
        const [t, v] = pay, i = PAYS[w].findIndex((p) => p[0] === t), add = v - (i ? PAYS[w][i - 1][1] : 0);
        const fall = ei((ts - t + 0.08) / 0.08), k = ts < t ? 1.2 : lerp(1.2, 1, eo((ts - t) / 0.12)), op = clamp((t + 0.9 - ts) / 0.15, 0, 1);
        return (
          <g opacity={op} transform={`translate(${36 + 530 * s} ${top + 44 * s - 60 * s * (1 - fall)}) scale(${k * s * 0.85})`}>
            <rect x={-82} y={-30} width={164} height={60} rx={30} fill="#0f1a12" stroke={w === "obs" ? "#ff8a5c" : "#22c55e"} strokeWidth={4} />
            <text x={0} y={13} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={36} fill={w === "obs" ? "#ffb08a" : "#4ade80"}>+${add}</text>
          </g>
        );
      })()}
      {STAMPS.filter(([sw, t]) => sw === w && ts >= t).map(([, t, txt, sc]) => {
        const k = lerp(1.7, 1, eo((ts - t) / 0.16)), big = txt.length < 5, fs = (big ? 96 : 66) * s;
        const wd = (big ? txt.length * 0.62 : txt.length * 0.52) * fs + 40 * s;
        return (
          <g key={txt} opacity={eo((ts - t) / 0.06)} transform={`translate(${840} ${top + h * 0.55}) rotate(-8) scale(${k})`}>
            <rect x={-wd / 2} y={-fs * 0.72} width={wd} height={fs * 1.1} rx={10 * s} fill="#05070a" fillOpacity={0.55} stroke={sc} strokeWidth={7 * s} />
            <text x={0} y={fs * 0.28} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={fs} letterSpacing={4 * s} fill={sc}>{txt}</text>
          </g>
        );
      })}
    </g>
  );
};
const LSHOUTS: [Who, number, number, string, number][] = [
  ["ego", 1.75, 3.1, "EASY.", 84], ["mot", 2.15, 3.3, "LET'S ^GOOO!^", 84], ["ego", 6.0, 7.3, "*SCAM.*", 88], ["mot", 6.0, 7.4, "$200?!", 84],
  ["mot", 10.05, 10.9, "*WORK!!!*", 84], ["ego", 10.6, 12.0, "NOT WORTH IT", 70], ["obs", 10.95, 11.7, "*AGAIN.*", 80], ["mot", 11.82, 12.7, "*AAARGH!!!*", 90],
];
const IMPACT_F = () => rf(MOT_IMP);

/* ───────── полоса целиком ───────── */
const Lane: React.FC<{ w: Who; ts: number; tf: number; frame: number }> = ({ w, ts, tf, frame }) => {
  const { top, h } = laneBox(w, ts), s = clamp(h / LH, 0.62, 1.3);
  const cam = laneCam(w, ts, frame, h), cs = AT[w](ts), wear = wearOf(w, ts);
  const neon = neonOf(w, ts), red = redOf(w, ts), gray = grayOf(w, ts), ca = caOf(w, ts);
  const col = mixHex(mixHex(DEAD, COL[w], clamp(neon, 0, 1)), "#ff2b2b", red * (w === "obs" ? 0.5 : 0.85));
  const world = `translate(${540 + cam.sx} ${top + h / 2 + cam.sy}) rotate(${cam.rot}) scale(${cam.z}) translate(${-cam.cx} ${-cam.cy})`;
  const r0 = IMPACT_F(), imp = w === "mot" && frame >= r0 && frame < r0 + 4 ? (frame < r0 + 2 ? "w" : "b") : null;
  const taped = w === "obs" && ts > 14.75;
  const hc = headPos(cs.pose, cs.x, cs.y, cs.face, 1);
  const chairX = w === "mot" && ts >= 11.3 ? lerp(470, 405, eo((ts - 11.3) / 0.3)) : 470;
  const vig = kv(ts, VIG[w]), redT = w === "obs" ? Math.max(red * 0.35, ts > 14.9 ? 0.05 + 0.04 * Math.sin(ts * 5) : 0) : red * 0.25;
  const stick = (c: string, glow: number, op = 1, dx = 0, simple = false) => (
    <Stick x={cs.x + dx} y={cs.y} pose={cs.pose} face={cs.face} sc={1} color={c} glow={glow} opacity={op} t={tf} wear={simple ? null : wear} faceless gearRot={w === "mot" ? motGear(ts) : undefined}
      emo={simple ? undefined : { tremble: cs.trem ?? 0 }} holdF={simple ? undefined : taped && !cs.hold ? { node: TAPE } : holdNode(cs.hold)} holdB={simple ? undefined : taped ? { node: TAPE } : undefined}
      live={simple ? 0 : cs.live ?? 1} liveSpeed={cs.ls ?? 1} />
  );
  const relCs = motAt(MOT_THROW), rel = handPos(relCs.pose, relCs.x, relCs.y, relCs.face, 1);
  const capCs = motAt(CAP_OFF), capFrom = headPos(capCs.pose, capCs.x, capCs.y, capCs.face, 1);
  return (
    <g>
      <defs>
        <clipPath id={`lc_${w}`}><rect x={0} y={top} width={1080} height={h} /></clipPath>
        <linearGradient id={`wl_${w}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={TH[w].w0} /><stop offset="1" stopColor={TH[w].w1} /></linearGradient>
        <linearGradient id={`fl_${w}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={TH[w].f0} /><stop offset="1" stopColor={TH[w].f1} /></linearGradient>
        <radialGradient id={`mg_${w}`} cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={MON_BG[monOf(w, ts)]} stopOpacity={0.3} /><stop offset="1" stopColor={MON_BG[monOf(w, ts)]} stopOpacity={0} /></radialGradient>
        <radialGradient id={`ha_${w}`} cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={col} stopOpacity={0.5} /><stop offset="1" stopColor={col} stopOpacity={0} /></radialGradient>
        <radialGradient id={`vg_${w}`} cx="0.5" cy="0.5" r="0.72"><stop offset="0.45" stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={vig} /></radialGradient>
      </defs>
      <g clipPath={`url(#lc_${w})`}>
        <rect x={0} y={top} width={1080} height={h} fill="#07090d" />
        <g transform={world}>
          <Backdrop w={w} ts={ts} />
          <Chair w={w} x={chairX} />
          <Desk w={w} ts={ts} hold={cs.hold} />
          <ellipse cx={(cs.x + hc.x) / 2} cy={(cs.y + hc.y) / 2} rx={95} ry={135} fill={`url(#ha_${w})`} opacity={0.6 * clamp(neon, 0, 2.2) / 2.2} />
          {ca > 0 && stick("#ff1f4b", 0, 0.55, ca, true)}
          {ca > 0 && stick("#22e6ff", 0, 0.55, -ca, true)}
          {stick(col, clamp(neon, 0.05, 2.2))}
          {w === "mot" && <MotKb ts={ts} from={rel} />}
          {w === "mot" && <MotCap ts={ts} from={capFrom} />}
          {w === "obs" && <Sparks ts={ts} />}
          {w === "ego" && ts > 14.2 && <Zzz ts={ts} x={hc.x} y={hc.y} />}
          {imp && (
            <g>
              <rect x={-3000} y={-3000} width={8000} height={8000} fill={imp === "w" ? "#ffffff" : "#000000"} />
              {stick(imp === "w" ? "#000" : "#fff", 0, 1, 0, true)}
              <g transform={`translate(${IMPM.x} ${IMPM.y})`}>{Array.from({ length: 10 }, (_, i) => <line key={i} x1={0} y1={0} x2={Math.cos(i * 0.63) * 60} y2={Math.sin(i * 0.63) * 60} stroke={imp === "w" ? "#000" : "#fff"} strokeWidth={4} />)}</g>
            </g>
          )}
        </g>
        {redT > 0.01 && <rect x={0} y={top} width={1080} height={h} fill="#ff1a1a" opacity={redT} />}
        <rect x={0} y={top} width={1080} height={h} fill={`url(#vg_${w})`} />
        {gray > 0 && <rect x={0} y={top} width={1080} height={h} fill="#0b0d11" opacity={0.5 * gray} />}
        <rect x={0} y={top} width={1080} height={100 * s} fill="url(#lgT)" />
        {LCARDS.filter((c) => c.w === w).map((c, i) => <LaneCard key={i} c={c} ts={ts} top={top} h={h} s={s} />)}
        <LaneInfo w={w} ts={ts} top={top} h={h} s={s} gray={gray} />
      </g>
      <rect x={0} y={top - 2} width={1080} height={4} fill="#05070a" />
      <rect x={0} y={top - 1} width={1080} height={2} fill={mixHex(COL[w], "#3a4250", gray)} opacity={0.75} />
    </g>
  );
};

/* ───────── шапка, финал ───────── */
const Hud: React.FC<{ ts: number }> = ({ ts }) => {
  const k = lerp(1.35, 1, eo(ts / 0.25)), d = dayAt(ts), dt = DAYS[d - 1][0], fk = d > 1 ? lerp(1.4, 1, eo((ts - dt) / 0.2)) : 1, fl = d > 1 ? clamp(1 - (ts - dt) / 0.25, 0, 1) : 0;
  return (
    <g>
      <g transform={`translate(540 222) scale(${k})`} opacity={clamp(ts / 0.05, 0, 1)}>
        <text x={0} y={0} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={70} letterSpacing={1} fill="#ffffff" stroke="#05070a" strokeWidth={10} paintOrder="stroke">
          WHO MAKES <tspan fill={C.gold}>$1,000</tspan> FIRST?
        </text>
      </g>
      <text x={60} y={276} fontFamily={FONT} fontWeight={700} fontSize={26} letterSpacing={4} fill="#9aa4b1">7 DAYS · AI CHALLENGE</text>
      <g transform={`translate(1020 278) scale(${fk})`}>
        {fl > 0 && <rect x={-176} y={-44} width={186} height={56} rx={10} fill="#ffffff" opacity={0.35 * fl} />}
        <text x={0} y={0} textAnchor="end" fontFamily={FONT} fontWeight={700} fontSize={46} fill="#ffffff" stroke="#05070a" strokeWidth={8} paintOrder="stroke">
          DAY {d}<tspan fontSize={28} fill="#8d99a6">/7</tspan>
        </text>
      </g>
    </g>
  );
};
const Finale: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < FIN) return null;
  return (
    <g>
      <rect x={0} y={290} width={1080} height={1420} fill="#05070a" opacity={0.74 * eo((ts - FIN) / 0.25)} />
      <Shout ts={ts} a={31.9} b={END + 1} y={930} text="MOTIVATION QUITS | ON *DAY 3.*" size={104} />
      <Shout ts={ts} a={33.2} b={END + 1} y={1230} text="WHICH ONE | ARE *YOU?*" size={124} />
      {ts > 34.4 && <text x={540} y={1340} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={30} letterSpacing={5} fill="#8d99a6" opacity={eo((ts - 34.4) / 0.2)}>EGO · MOTIVATION · OBSESSION · DISCIPLINE</text>}
    </g>
  );
};

/* ───────── звук: тишина → саб-бас → сухой фоли (без музыки и системных звуков) ───────── */
type SF = [number, string, number, number, number?];
const loopS = (file: string, t0: number, t1: number, vol: number, rate = 1, len = 4.0): SF[] => {
  const seg = len / rate, out: SF[] = [];
  for (let t = t0; t < t1 - 0.05; t += seg) out.push([t, file, vol, Math.min(seg, t1 - t), rate]);
  return out;
};
const TYP = "minds/typing_fast.mp3";
const SFX: SF[] = [
  [0.0, "minds/sub_big.wav", 1.0, 1.5], [0.0, "minds/whoosh.mp3", 0.6, 0.6],
  [0.53, "minds/chair_heavy.mp3", 0.55, 0.9], [0.68, "minds/chair_heavy.mp3", 0.8, 0.9], [0.83, "minds/chair_heavy.mp3", 0.5, 0.9, 1.15], [0.98, "minds/chair_heavy.mp3", 0.3, 0.9, 0.9],
  ...loopS(TYP, 0.95, 5.2, 0.45), [1.56, "minds/punch_thud.mp3", 0.45, 0.5], [2.1, "minds/whoosh.mp3", 0.45, 0.6], [2.6, "mindset/real_land.wav", 0.55, 0.5], [3.13, "minds/chair_heavy.mp3", 0.6, 0.9],
  [5.2, "minds/day_flip.wav", 0.9, 0.45], [5.2, "minds/sub_soft.wav", 0.7, 0.7],
  [5.6, "minds/sub_big.wav", 1.0, 1.5], [5.6, "minds/punch_thud.mp3", 0.8, 0.5], [5.68, "minds/punch_thud.mp3", 0.6, 0.5], [5.76, "minds/punch_thud.mp3", 0.5, 0.5], [5.84, "minds/punch_thud.mp3", 0.4, 0.5],
  [5.98, "minds/chair_heavy.mp3", 0.7, 0.9], ...loopS(TYP, 6.0, 9.6, 0.5, 1.7), [6.0, "minds/sparks.mp3", 0.35, 1.6], [8.0, "minds/sparks.mp3", 0.3, 1.6], ...loopS(TYP, 6.5, 9.6, 0.25),
  [9.6, "minds/day_flip.wav", 0.9, 0.45], [9.6, "minds/sub_mid.wav", 0.8, 0.9],
  [10.0, "minds/punch_thud.mp3", 0.9, 0.5], [10.0, "minds/sub_mid.wav", 0.75, 0.9], [10.2, "minds/punch_thud.mp3", 0.5, 0.5],
  ...ERR_O.map((t): SF => [t, "minds/punch_thud.mp3", 0.55, 0.5]), ...loopS(TYP, 10.1, 13.9, 0.5, 1.8), [10.4, "minds/sparks.mp3", 0.4, 1.6], [12.0, "minds/sparks.mp3", 0.4, 1.6],
  [10.35, TYP, 0.5, 0.55], [10.95, "minds/key_hammer.mp3", 0.9, 0.73], [12.88, "minds/desk_slam.mp3", 0.55, 0.6],
  [11.3, "minds/chair_shove.mp3", 0.9, 1.0], [11.62, "minds/whoosh.mp3", 0.45, 0.6], [11.84, "minds/whoosh.mp3", 0.9, 0.6], [MOT_IMP, "minds/kb_smash.mp3", 1.0, 1.8], [MOT_IMP, "minds/sub_big.wav", 1.0, 1.5],
  [13.0, "mindset/real_land.wav", 0.4, 0.5], [CAP_OFF, "minds/body_slide.mp3", 0.75, 1.6], [13.9, "minds/cap_thud.mp3", 0.7, 0.5], [13.95, "minds/punch_thud.mp3", 0.35, 0.5], [14.45, "mindset/real_land.wav", 0.55, 0.5],
  [14.42, "minds/tape_rip.mp3", 0.9, 1.0], [14.6, "minds/sub_big.wav", 0.95, 1.5], [15.0, "minds/sub_mid.wav", 0.8, 0.9], [15.6, "minds/pay_p5.wav", 0.8, 0.9], [15.6, "minds/sub_soft.wav", 0.5, 0.7],
  ...loopS(TYP, 9.6, 16.6, 0.25),
  [RESORT, "minds/day_flip.wav", 0.9, 0.45], [RESORT, "minds/sub_mid.wav", 0.8, 0.9], [RESORT, "minds/whoosh.mp3", 0.7, 0.6],
  ...loopS(TYP, 14.9, 30.55, 0.5, 1.75), ...loopS(TYP, 16.9, 30.0, 0.28),
  ...[15.5, 18.2, 21.5, 24.3, 27.2, 29.0].map((t, i): SF => [t, "minds/sparks.mp3", 0.3 + i * 0.04, 1.6]),
  ...DPAY.slice(1).map((t): SF => [t, "minds/pay_p5.wav", 0.8, 0.9]),
  ...OPAY.map((t, i): SF => [t, `minds/pay_p${[2, 7, 9][i]}.wav`, 0.85, 0.9]), ...OPAY.map((t): SF => [t, "minds/sub_soft.wav", 0.7, 0.7]), ...OPAY.map((t): SF => [t + 0.2, "minds/punch_thud.mp3", 0.5, 0.5]),
  [20.1, "minds/day_flip.wav", 0.9, 0.45], [20.1, "minds/sub_soft.wav", 0.6, 0.7], [23.6, "minds/day_flip.wav", 0.9, 0.45], [23.6, "minds/sub_soft.wav", 0.6, 0.7],
  [27.0, "minds/day_flip.wav", 0.9, 0.45], [27.0, "minds/sub_mid.wav", 0.85, 0.9], [20.65, "minds/can_gulp.mp3", 0.6, 0.4], [21.02, "minds/can_crush.mp3", 0.8, 0.73],
  [28.4, "minds/heart_fast.wav", 0.8, 1.6],
  [30.0, "minds/pay_p5.wav", 0.95, 0.9], [30.0, "minds/sub_big.wav", 1.0, 1.5], [30.55, "minds/pay_p12.wav", 0.9, 0.9], [30.55, "minds/sub_mid.wav", 0.85, 0.9], [31.15, "minds/punch_thud.mp3", 0.5, 0.5],
  [31.9, "minds/sub_mid.wav", 0.85, 0.9], [33.2, "minds/sub_big.wav", 1.0, 1.5],
];
const Sound: React.FC = () => (
  <>
    {SFX.map(([t, file, vol, dur, rate], i) => {
      const a = rf(t), d = Math.max(1, rf(t + dur) - a);
      return <Sequence key={i} from={a} durationInFrames={d}><Audio src={staticFile(`sfx/${file}`)} volume={vol} playbackRate={rate ?? 1} /></Sequence>;
    })}
  </>
);

/* ───────── кадр ───────── */
export const Minds01Race: React.FC = () => {
  const frame = useCurrentFrame();
  const tf = W.story(frame / VT), ts = tf / SEC;
  let gx = 0, gy2 = 0;
  for (const [t, a, dur, dx, dy] of GSHAKE) if (ts >= t && ts < t + dur) {
    const d = ts - t, env = a * Math.exp(-d / (dur / 3)), osc = Math.cos((2 * Math.PI * d) / 0.075);
    gx += env * (dx * osc + 0.3 * (random(`gx${frame}`) - 0.5)); gy2 += env * (dy * osc * 0.8 + 0.3 * (random(`gy${frame}`) - 0.5));
  }
  const order: Who[] = ["ego", "mot", "obs", "dis"];
  return (
    <AbsoluteFill style={{ background: "#05070a" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ display: "block" }}>
        <defs>
          <linearGradient id="lgT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070a" stopOpacity={0.7} /><stop offset="1" stopColor="#05070a" stopOpacity={0} /></linearGradient>
        </defs>
        <g transform={`translate(${gx} ${gy2})`}>
          {order.map((w) => <Lane key={w} w={w} ts={ts} tf={tf} frame={frame} />)}
          <Hud ts={ts} />
          {LSHOUTS.map(([w, a, b, text, size], i) => {
            if (ts < a || ts > b) return null;
            const { top, h } = laneBox(w, ts), s = clamp(h / LH, 0.62, 1.3), cam = laneCam(w, ts, frame, h), cs = AT[w](ts), hc = headPos(cs.pose, cs.x, cs.y, cs.face, 1);
            const hx = 540 + cam.sx + (hc.x - cam.cx) * cam.z, hy = top + h / 2 + cam.sy + (hc.y - cam.cy) * cam.z;
            return <Shout key={i} ts={ts} a={a} b={b} y={clamp(hy - 34 * s, top + 140 * s, top + h - 10)} x={hx + 120 * s} text={text} size={size * s} />;
          })}
          <Finale ts={ts} />
        </g>
      </svg>
      <Sound />
    </AbsoluteFill>
  );
};
