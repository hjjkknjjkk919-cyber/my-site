/** 5 MINDS · EP 01 — MOTIVATION: «DAD SAID I CAN'T MAKE $1,000 WITH AI IN 7 DAYS». Стиль «тактильный удар + психологическое давление».
 * Безликие неоновые стикмены (эмоция — осанка, кепка, яркость неона, дрожь). Без музыки: тишина → саб-бас 40–60 Гц → сухой фоли.
 * Хук: папа ржёт в дверях → «WATCH ME!!!» (punch-in, импакт-кадры). День 2 — плашки $200/MONTH и $43.17 падают и пробивают камеру,
 * удар по столу. День 3 — BUILD FAILED (судорога, красное мерцание, аберрация), клавиатура в шкаф, СМС отца → 0.5 с тишины →
 * сердцебиение, сползает по шкафу, неон гаснет до 15 %, кепка падает. День 4 — СМС мамы, судорожный вдох, 0.5 с тьмы → вспышка
 * неона и взрывной подъём. Дни 5–7 — с каждой оплатой камера ближе на 6 %, туннельное зрение, искры; $1,010 — relief zoom.
 * Чёрные врезки дней по 0.35 с. 60 fps; время сюжета ts (сек) через варп слоумо. */
import React from "react";
import { AbsoluteFill, Audio, Sequence, random, spring, staticFile, useCurrentFrame } from "remotion";
import { C, FONT, Pose, R, Stick, WALK, Wear, clamp, cycle, handPos, lerp, mix, mixHex, onGround, parse, track } from "../mindset/kit";
import { CAST, VT, inout, makeWarp } from "./core";

/* ───────── время ───────── */
const SEC = 30;
const T = (s: number) => s * SEC;
const END = 41.0;
const W = makeWarp([{ a: T(14.55), b: T(14.72), rate: 0.3, ramp: 4 }, { a: T(33.3), b: T(33.55), rate: 0.38, ramp: 4 }], T(END));
export const MINDS01_FRAMES = Math.ceil(W.end * VT);
const rf = (s: number) => Math.round(W.real(T(s)) * VT); // сюжетная секунда → кадр рендера

/* ───────── кривые (без линейных движений) ───────── */
export type E = "io" | "o" | "i";
export type KV = [number, number, E?][];
export const EZ: Record<E, (u: number) => number> = { io: inout, o: (u) => 1 - Math.pow(1 - u, 4), i: (u) => u * u * u };
export const kv = (t: number, k: KV) => {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) if (t <= k[i][0]) { const [a, va] = k[i - 1], [b, vb, e = "io"] = k[i]; return lerp(va, vb, EZ[e](clamp((t - a) / Math.max(1e-6, b - a), 0, 1))); }
  return k[k.length - 1][1];
};
export const eo = (u: number) => EZ.o(clamp(u, 0, 1)), ei = (u: number) => EZ.i(clamp(u, 0, 1)), eio = (u: number) => inout(clamp(u, 0, 1));
export const blend = (a: Pose, b: Pose, ts: number, t0: number, d: number, e: (u: number) => number = eio) => mix(a, b, e((ts - t0) / d));
export const legs = (up: Pose, lg: Pose): Pose => ({ ...up, lF: lg.lF, lB: lg.lB });
export const noise = (ts: number, k: number) => Math.sin(ts * (1.3 + k * 0.37) + k * 1.7) * 0.6 + Math.sin(ts * (2.9 + k * 0.53) + k * 0.4) * 0.4;
export const step = (ts: number, rate: number, seed: string) => random(`${seed}${Math.floor(ts * rate)}`);

/* ───────── мир ───────── */
const FL = 1000, SEAT = 945, SC = 1, DSC = 1.12;
const HERO = CAST.motivation.color, DADC = "#a6afbb", DEAD = "#4d5462";
const gy = (p: Pose, sc = SC) => onGround(p, FL, sc);
export type Up = Omit<Pose, "lF" | "lB">;
export const sit = (p: Up): Pose => ({ ...p, lF: [88, 92], lB: [82, 88] });
export const flo = (p: Up): Pose => ({ ...p, lF: [128, 142], lB: [120, 136] });
export const std = (p: Up): Pose => ({ ...p, lF: [4, 2], lB: [-4, 2] });

export const Q = {
  // хук: стыд → сжатая пружина → выпрямился рывком
  shame: std({ lean: 14, head: 30, aF: [-2, 8], aB: [-8, 8] }),
  shame2: std({ lean: 18, head: 38, aF: [-4, 6], aB: [-10, 6] }),
  coil: { lean: 26, head: 40, aF: [10, 112], aB: [4, 112], lF: [30, 42], lB: [-8, 40] },
  watchOver: { lean: -14, head: -22, aF: [44, 98], aB: [-34, 84], lF: [18, 4], lB: [-18, 4] },
  watch: { lean: -8, head: -14, aF: [40, 95], aB: [-30, 80], lF: [16, 4], lB: [-16, 4] },
  // день 1
  hop: { lean: -4, head: -8, aF: [70, 60], aB: [56, 60], lF: [70, 90], lB: [60, 90] },
  slamIn: sit({ lean: -16, head: -10, aF: [120, 50], aB: [110, 50] }),
  knuckle0: sit({ lean: -4, head: -8, aF: [60, 110], aB: [52, 110] }),
  knuckle: sit({ lean: 16, head: 4, aF: [102, 18], aB: [96, 18] }),
  typeH1: sit({ lean: 22, head: 14, aF: [70, 64], aB: [60, 72] }),
  typeH2: sit({ lean: 24, head: 17, aF: [86, 46], aB: [74, 52] }),
  type1: sit({ lean: 15, head: 10, aF: [74, 58], aB: [64, 64] }),
  type2: sit({ lean: 15, head: 12, aF: [82, 48], aB: [70, 56] }),
  smug: sit({ lean: -14, head: -12, aF: [160, 115], aB: [150, 115] }),
  // день 2
  recoil: sit({ lean: -24, head: -18, aF: [72, 112], aB: [62, 112] }),
  phoneSit: sit({ lean: 8, head: 26, aF: [48, 108], aB: [26, 60] }),
  slumpSit: sit({ lean: 22, head: 44, aF: [40, 100], aB: [24, 40] }),
  windSlam: sit({ lean: -14, head: -22, aF: [174, 32], aB: [166, 32] }),
  slam: sit({ lean: 26, head: 20, aF: [108, 6], aB: [102, 6] }),
  slamRec: sit({ lean: 18, head: 10, aF: [102, 16], aB: [96, 16] }),
  handsHead: sit({ lean: 36, head: 34, aF: [80, 115], aB: [74, 115] }),
  // день 3
  hammer1: sit({ lean: 22, head: 10, aF: [140, 60], aB: [132, 60] }),
  hammer2: sit({ lean: 32, head: 22, aF: [100, 10], aB: [94, 10] }),
  rise: { lean: 30, head: 12, aF: [90, 30], aB: [84, 30], lF: [22, 30], lB: [-10, 30] },
  grab: { lean: 42, head: 14, aF: [100, 20], aB: [92, 20], lF: [12, 8], lB: [-6, 6] },
  liftMid: { lean: 0, head: -6, aF: [140, 60], aB: [132, 60], lF: [8, 4], lB: [-12, 6] },
  windUp: { lean: -20, head: -22, aF: [178, 42], aB: [170, 42], lF: [10, 6], lB: [-26, 12] },
  throwP: { lean: 36, head: 10, aF: [68, 0], aB: [8, 30], lF: [34, 22], lB: [-28, 10] },
  follow: { lean: 42, head: 28, aF: [28, 10], aB: [-12, 20], lF: [30, 26], lB: [-20, 10] },
  pant: { lean: 26, head: 24, aF: [6, 22], aB: [-2, 22], lF: [12, 8], lB: [-12, 8] },
  stagger: std({ lean: 12, head: 22, aF: [14, 30], aB: [-12, 30] }),
  bumpWall: std({ lean: -8, head: -10, aF: [10, 20], aB: [-12, 20] }),
  leanWall: std({ lean: -4, head: 8, aF: [4, 14], aB: [-6, 14] }),
  readPhone: std({ lean: 0, head: 30, aF: [52, 108], aB: [-4, 14] }),
  readPhone2: std({ lean: 2, head: 38, aF: [48, 104], aB: [-4, 12] }),
  headBack: std({ lean: -4, head: -28, aF: [8, 24], aB: [-6, 8] }),
  floorSit: flo({ lean: 2, head: 16, aF: [10, 16], aB: [4, 16] }),
  floorSitB: flo({ lean: 10, head: 28, aF: [16, 20], aB: [10, 20] }),
  floorHug: { lean: 30, head: 46, aF: [70, 64], aB: [64, 64], lF: [128, 142], lB: [120, 136] },
  // день 4
  lookPhone: flo({ lean: 14, head: 22, aF: [40, 40], aB: [30, 30] }),
  reachSide: flo({ lean: 24, head: 30, aF: [30, 10], aB: [64, 64] }),
  floorPhone: flo({ lean: 12, head: 24, aF: [62, 106], aB: [50, 70] }),
  gaspJolt: flo({ lean: -8, head: -16, aF: [66, 104], aB: [56, 80] }),
  floorPhone2: flo({ lean: 6, head: 14, aF: [62, 106], aB: [50, 70] }),
  reachCap: { lean: 46, head: 20, aF: [110, 0], aB: [70, 60], lF: [120, 140], lB: [112, 132] },
  holdCap: flo({ lean: 22, head: 36, aF: [74, 92], aB: [66, 92] }),
  crouch: { lean: 30, head: 18, aF: [30, 40], aB: [20, 40], lF: [85, 95], lB: [-5, 85] },
  launch: { lean: -12, head: -20, aF: [176, 112], aB: [40, 70], lF: [10, 4], lB: [-16, 6] },
  power: { lean: 6, head: -8, aF: [20, 88], aB: [12, 88], lF: [16, 4], lB: [-16, 4] },
  // дни 5–7: на пределе
  typeX1: sit({ lean: 34, head: 20, aF: [66, 70], aB: [58, 76] }),
  typeX2: sit({ lean: 36, head: 22, aF: [80, 56], aB: [70, 62] }),
  pumpUp: sit({ lean: -6, head: -14, aF: [175, 20], aB: [60, 70] }),
  pumpDown: sit({ lean: 28, head: 16, aF: [100, 8], aB: [60, 70] }),
  chug: sit({ lean: -16, head: -28, aF: [140, 112], aB: [30, 40] }),
  crush: sit({ lean: 12, head: 12, aF: [100, 115], aB: [30, 40] }),
  fling: sit({ lean: -6, head: -6, aF: [150, 10], aB: [30, 40] }),
  hover: sit({ lean: 38, head: 12, aF: [96, 46], aB: [88, 50] }),
  hoverLift: sit({ lean: 22, head: -6, aF: [96, 46], aB: [88, 50] }),
  cheerAir: { lean: -6, head: -18, aF: [164, 22], aB: [154, 22], lF: [50, 90], lB: [30, 80] },
  cheer: { lean: -3, head: -14, aF: [150, 22], aB: [142, 22], lF: [6, 4], lB: [-6, 4] },
  cheerCrouch: { lean: 14, head: 6, aF: [150, 40], aB: [140, 40], lF: [40, 70], lB: [-10, 60] },
  showPhone: std({ lean: 4, head: -4, aF: [98, 8], aB: [-6, 14] }),
  victory: std({ lean: -6, head: -14, aF: [98, 8], aB: [-14, 30] }),
  // папа
  dadLaugh: std({ lean: -16, head: -28, aF: [70, 95], aB: [96, 4] }),
  dadStand: std({ lean: 0, head: 4, aF: [62, 95], aB: [-4, 14] }),
  dadSmug: std({ lean: -6, head: -10, aF: [62, 95], aB: [20, 110] }),
  dadShock: std({ lean: -14, head: -14, aF: [50, 20], aB: [40, 20] }),
} satisfies Record<string, Pose>;

export type HoldK = "kb" | "phone" | "can" | "cap" | null;
type HS = { x: number; y: number; pose: Pose; face: number; hold?: HoldK; wear: Wear; live?: number; ls?: number; trem?: number; gr?: number };
const wearAt = (ts: number): Wear => (ts < 18.55 ? "cap" : ts < 24.52 ? null : "capb");
const capTilt = (ts: number) => kv(ts, [[0, 0], [2.04, 0], [2.08, -14, "o"], [2.45, -4, "io"], [3.15, 0], [10.44, 0], [10.48, 10, "o"], [11.0, 6, "io"], [14.7, 6], [14.76, -12, "o"], [15.05, 10, "o"], [16.8, 14, "io"], [24.5, 0]]);
const typing = (ts: number, a: Pose, b: Pose, period: number) => cycle(ts, [a, b], period);

/** Герой по сюжетному времени (сек). */
const heroAt = (ts: number): HS => {
  const wear = wearAt(ts), gr = capTilt(ts);
  const S = (pose: Pose, o: Partial<HS> = {}): HS => ({ x: 480, y: SEAT, pose, face: 1, wear, gr, ...o });
  const G = (pose: Pose, x: number, o: Partial<HS> = {}): HS => ({ x, y: gy(pose), pose, face: 1, wear, gr, ...o });
  if (ts < 3.5) { // хук
    const pose = track(ts, [[0, Q.shame], [1.6, Q.shame2], [1.95, Q.coil], [2.05, Q.watchOver], [2.22, Q.watch], [3.5, Q.watch]]);
    return G(pose, 330, { face: -1, trem: ts < 2.05 ? kv(ts, [[0, 0.1], [1.65, 0.15], [2.0, 1.2, "i"]]) : 0.25, live: 0.7, ls: ts > 2.2 ? 2.2 : 1 });
  }
  if (ts < 3.8) { // падает в кресло всем весом
    const pose = track(ts, [[3.5, Q.hop], [3.6, Q.slamIn], [3.8, Q.knuckle0]]);
    return S(pose, { x: kv(ts, [[3.5, 470], [3.6, 480, "o"]]), y: kv(ts, [[3.5, SEAT - 45], [3.6, SEAT + 7, "i"], [3.7, SEAT - 3, "o"], [3.8, SEAT, "io"]]) });
  }
  if (ts < 4.15) return S(track(ts, [[3.8, Q.knuckle0], [3.92, Q.knuckle], [4.05, Q.knuckle], [4.15, Q.typeH1]]));
  if (ts < 7.45) return S(typing(ts, Q.typeH1, Q.typeH2, 0.13), { trem: 0.15 });
  if (ts < 8.35) return S(blend(typing(ts, Q.typeH1, Q.typeH2, 0.13), Q.smug, ts, 7.45, 0.14, eo), { live: 0.6 });
  if (ts < 9.2) return S(blend(Q.smug, typing(ts, Q.type1, Q.type2, 0.22), ts, 8.35, 0.2));
  if (ts < 10.9) { // плашки бьют → отдача → замах → удар по столу
    const pose = track(ts, [[9.2, Q.type1], [9.27, Q.recoil], [9.7, Q.recoil], [9.82, Q.phoneSit], [9.95, Q.phoneSit], [10.03, Q.slumpSit], [10.12, Q.slumpSit], [10.4, Q.windSlam], [10.46, Q.slam], [10.54, Q.slamRec], [10.66, Q.slam], [10.9, Q.slam]]);
    return S(pose, { hold: ts > 9.82 && ts < 10.12 ? "phone" : null, trem: ts < 9.7 ? 0.35 : ts < 10.12 ? 0.2 : ts < 10.46 ? kv(ts, [[10.12, 0.3], [10.4, 1.1, "i"]]) : 0.8 });
  }
  if (ts < 12.15) return S(blend(Q.slam, Q.handsHead, ts, 10.9, 0.7, ei), { live: 0.8, trem: 0.25 });
  if (ts < 13.55) { // ярость за клавиатурой; BUILD FAILED → судорога
    const conv = ts > 12.87 && ts < 13.3;
    return S(typing(ts, Q.typeH1, Q.typeH2, 0.11), { x: 480 + (conv ? (step(ts, 60, "cv") - 0.5) * 9 : 0), trem: conv ? 1.6 : 0.45 });
  }
  if (ts < 13.95) return S(track(ts, [[13.55, Q.typeH1], [13.6, Q.hammer1], [13.66, Q.hammer2], [13.76, Q.hammer1], [13.82, Q.hammer2], [13.95, Q.hammer2]]), { trem: 0.7 });
  if (ts < 14.12) { const u = eo((ts - 13.95) / 0.12), pose = mix(Q.hammer2, Q.rise, u); return { x: lerp(480, 470, u), y: lerp(SEAT, gy(Q.rise), u), pose, face: 1, wear, gr, trem: 0.5 }; }
  if (ts < 14.3) return G(blend(Q.rise, Q.grab, ts, 14.12, 0.12, eo), 470, { hold: ts > 14.24 ? "kb" : null, trem: 0.5 });
  if (ts < 14.72) { // замах всем корпусом (верх — в слоумо)
    const pose = track(ts, [[14.3, Q.grab], [14.42, Q.liftMid], [14.55, Q.windUp], [14.72, Q.windUp]]);
    return G(pose, kv(ts, [[14.3, 470], [14.72, 462, "io"]]), { face: ts < 14.33 ? 1 : -1, hold: "kb", trem: 0.6 });
  }
  if (ts < 15.9) { // сверхбыстрый бросок → проводка → одышка
    const pose = track(ts, [[14.72, Q.windUp], [14.79, Q.throwP], [14.95, Q.follow], [15.3, Q.pant], [15.9, Q.pant]]);
    return G(pose, kv(ts, [[14.72, 462], [14.86, 440, "o"]]), { face: -1, hold: ts < 14.79 ? "kb" : null, ls: 3, trem: 0.6 });
  }
  if (ts < 16.75) { // пятится к шкафу, ноги заплетаются
    const pose = legs(Q.stagger, cycle(-ts, WALK, 0.7));
    return G(pose, kv(ts, [[15.9, 440], [16.75, 322, "io"]]), { face: ts < 15.95 ? -1 : 1, ls: 2.5, trem: 0.4 });
  }
  if (ts < 18.4) { // СМС отца; 17.9–18.4 — мёртвая тишина, тело замирает
    const pose = track(ts, [[16.75, Q.bumpWall], [16.85, Q.leanWall], [17.05, Q.leanWall], [17.25, Q.readPhone], [17.9, Q.readPhone], [18.4, Q.readPhone2]]);
    return G(pose, 322, { hold: ts > 17.1 ? "phone" : null, live: ts > 17.9 ? 0.05 : 0.6, ls: ts < 17.05 ? 2.5 : 1 });
  }
  if (ts < 18.65) return G(blend(Q.readPhone2, Q.headBack, ts, 18.4, 0.25, ei), 322, { hold: "phone", live: 0.1 });
  if (ts < 19.85) { // сползает по шкафу под собственным весом — с ускорением
    const pose = mix(Q.headBack, Q.floorSit, ei((ts - 18.65) / 1.2) * 0.85 + eio((ts - 18.65) / 1.2) * 0.15);
    return G(pose, 322, { hold: ts < 19.8 ? "phone" : null, live: 0.2 });
  }
  if (ts < 21.55) {
    const pose = track(ts, [[19.85, Q.floorSit], [19.95, Q.floorSitB], [20.6, Q.floorHug], [21.55, Q.floorHug]]);
    return G(pose, 322, { y: gy(pose) + (ts < 19.95 ? 3 * Math.sin(((ts - 19.85) / 0.1) * Math.PI) : 0), live: 1.5, ls: 1.2, trem: 0.15 });
  }
  if (ts < 24.0) { // мама
    const pose = track(ts, [[21.55, Q.floorHug], [22.2, Q.floorHug], [22.45, Q.lookPhone], [22.55, Q.reachSide], [22.7, Q.floorPhone], [23.45, Q.floorPhone], [23.53, Q.gaspJolt], [23.7, Q.floorPhone2], [23.8, Q.reachCap], [23.92, Q.reachCap], [24.0, Q.holdCap]]);
    return G(pose, 322, { hold: ts > 22.62 && ts < 23.78 ? "phone" : ts > 23.9 ? "cap" : null, live: 0.7, trem: ts > 23.5 && ts < 23.8 ? 0.8 : 0.15 });
  }
  if (ts < 24.5) return G(blend(Q.holdCap, Q.crouch, ts, 24.05, 0.4), 322, { hold: "cap", live: 0.2 }); // во тьме — сжатие пружины
  if (ts < 25.35) { // взрыв: неон 100 %, кепка задом наперёд
    const pose = track(ts, [[24.5, Q.crouch], [24.6, Q.launch], [24.78, Q.power], [25.35, Q.power]]);
    return G(pose, kv(ts, [[24.5, 322], [24.62, 340, "o"]]), { y: gy(pose) - 22 * Math.sin(clamp((ts - 24.5) / 0.16, 0, 1) * Math.PI), hold: ts < 24.52 ? "cap" : null, ls: 2.6, trem: 0.4 });
  }
  if (ts < 26.6) return S(typing(ts, Q.typeX1, Q.typeX2, 0.1), { trem: 0.3 });
  if (ts < 26.95) return S(track(ts, [[26.6, Q.typeX1], [26.66, Q.pumpUp], [26.8, Q.pumpDown], [26.95, Q.typeX1]]));
  if (ts < 27.75) return S(typing(ts, Q.typeX1, Q.typeX2, 0.1), { trem: 0.3 });
  if (ts < 28.45) return S(track(ts, [[27.75, Q.chug], [28.15, Q.chug], [28.22, Q.crush], [28.32, Q.fling], [28.45, Q.typeX1]]), { hold: ts < 28.32 ? "can" : null });
  if (ts < 30.8) return S(typing(ts, Q.typeX1, Q.typeX2, 0.095), { trem: 0.4 });
  if (ts < 32.25) return S(typing(ts, Q.typeX1, Q.typeX2, 0.09), { trem: 0.55, live: 1.2 });
  if (ts < 33.3) return S(blend(typing(ts, Q.typeX1, Q.typeX2, 0.09), Q.hover, ts, 32.25, 0.15, eo), { trem: 1.0 });
  if (ts < 33.55) return S(blend(Q.hover, Q.hoverLift, ts, 33.3, 0.25, eo), { trem: 0.3, live: 0.1 });
  if (ts < 34.5) { // взрыв из кресла
    const j1 = clamp((ts - 33.55) / 0.4, 0, 1), j2 = clamp((ts - 34.12) / 0.3, 0, 1);
    const pose = track(ts, [[33.55, Q.hoverLift], [33.62, Q.cheerAir], [33.95, Q.cheer], [34.06, Q.cheerCrouch], [34.16, Q.cheerAir], [34.42, Q.cheer], [34.5, Q.cheer]]);
    const y0 = lerp(SEAT, gy(Q.cheer), eo(j1 * 2.5));
    return { x: lerp(480, 470, eo(j1)), y: y0 - 95 * Math.sin(Math.PI * j1) - 55 * Math.sin(Math.PI * j2), pose, face: 1, wear, gr };
  }
  const wu = clamp((ts - 34.7) / 0.65, 0, 1);
  const up = ts < 35.4 ? blend(Q.cheer, Q.showPhone, ts, 34.5, 0.2, eo) : blend(Q.showPhone, Q.victory, ts, 35.4, 0.15, eo);
  const pose = wu > 0 && wu < 1 ? legs(up, cycle(ts, WALK, 0.5)) : up;
  return G(pose, lerp(470, 330, eio(wu)), { face: ts < 34.62 ? 1 : -1, hold: ts > 34.6 ? "phone" : null, ls: 1.6 });
};

/** Папа: ржёт в дверях и тычет пальцем → замирает → уходит; в финале роняет кружку. */
const dadAt = (ts: number) => {
  if (ts < 2.5) {
    const lp = ts < 2.05;
    const pose = lp ? { ...Q.dadLaugh, lean: Q.dadLaugh.lean + 4 * Math.sin(ts * 13) } : blend(Q.dadLaugh, Q.dadStand, ts, 2.05, 0.12, eo);
    return { x: 118, y: gy(pose, DSC) - (lp ? Math.abs(Math.sin(ts * 13)) * 5 : 0), pose, face: 1, mug: true, ls: lp ? 4 : 0.3 };
  }
  if (ts < 3.0) { const pose = legs(Q.dadStand, cycle(ts, WALK, 0.6)); return { x: kv(ts, [[2.5, 118], [3.0, 40, "i"]]), y: gy(pose, DSC), pose, face: -1, mug: true, ls: 1 }; }
  const pose = ts < 35.45 ? Q.dadSmug : blend(Q.dadSmug, Q.dadShock, ts, 35.45, 0.1, eo);
  return { x: 118, y: gy(pose, DSC), pose, face: 1, mug: ts < 35.45, ls: 0.5 };
};
const doorOpen = (ts: number) => kv(ts, [[0, 1], [2.75, 1], [2.9, 0, "i"], [34.5, 0], [34.7, 1, "o"]]);

/* ───────── неон, свет, давление ───────── */
const NEON: KV = [[0, 0.5], [1.9, 0.5], [2.0, 0.3, "i"], [2.06, 2.0, "o"], [2.6, 1.3, "io"], [8.9, 1.3], [9.2, 0.85, "o"], [9.95, 0.7, "o"], [10.4, 1.1, "i"], [10.46, 1.7, "o"], [10.9, 1.0, "io"], [11.6, 0.75, "io"],
  [12.15, 1.15, "o"], [14.95, 1.4, "io"], [16.75, 0.9, "io"], [17.9, 0.65, "io"], [18.4, 0.6], [19.9, 0.15, "i"], [22.75, 0.15], [23.45, 0.3, "io"], [23.55, 0.45, "o"], [24.0, 0.32, "io"],
  [24.05, 0.04, "o"], [24.49, 0.04], [24.53, 2.2, "o"], [25.1, 1.35, "io"], [30.8, 1.3], [33.25, 1.0, "io"], [33.32, 2.3, "o"], [34.2, 1.5, "io"], [END, 1.4]];
const neonAt = (ts: number) => {
  let n = kv(ts, NEON);
  const fl = (a: number, b: number, amp: number) => { if (ts > a && ts < b) { const r = step(ts, 22, `nf${a}`); n *= 1 - amp * (r > 0.8 ? 1 : r > 0.55 ? 0.35 : 0); } };
  fl(12.35, 14.0, 0.45); fl(14.95, 16.75, 0.6); fl(31.0, 33.25, 0.3);
  return n;
};
const ERR_LAND = [12.47, 12.87, 13.27, 13.62];
const redAt = (ts: number) => {
  let r = 0;
  for (const t of ERR_LAND) if (ts >= t && ts < t + 0.45) r = Math.max(r, (1 - (ts - t) / 0.45) * (step(ts, 30, `rd${t}`) > 0.3 ? 0.85 : 0.3));
  if (ts > 12.87 && ts < 13.35) r = Math.max(r, step(ts, 30, "bf") > 0.4 ? 1 : 0.4);
  if (ts > 14.95 && ts < 16.0) r = Math.max(r, step(ts, 18, "pn") > 0.6 ? 0.45 : 0);
  return r;
};
const caAt = (ts: number) => {
  const w = (a: number, b: number, amp: number) => (ts >= a && ts < b ? amp * (1 - (ts - a) / (b - a)) : 0);
  return Math.max(w(12.87, 13.35, 7), ...ERR_LAND.map((t) => w(t, t + 0.2, 3.5)), w(14.95, 15.25, 6), w(24.5, 24.75, 5), w(33.3, 33.5, 4));
};
const VIG: KV = [[0, 0.5], [18.4, 0.5], [20.0, 0.92, "io"], [24.0, 0.92], [24.52, 0.42, "o"], [30.8, 0.42], [31.0, 0.97, "o"], [33.3, 0.97], [33.36, 0.35, "o"], [END, 0.4]];
const DARK: KV = [[0, 0], [19.9, 0], [20.6, 0.22, "io"], [24.0, 0.22], [24.05, 0.95, "o"], [24.48, 0.95], [24.52, 0, "o"], [END, 0]];
const DAYK: KV = [[0, 0.2], [3.1, 0.2], [3.15, 0, "o"], [8.0, 0], [8.05, 0.9, "o"], [11.8, 0.9], [11.85, 0.12, "o"], [16, 0, "io"], [24.45, 0], [24.55, 0.5, "o"], [25.0, 0.5], [25.05, 0, "o"], [END, 0]];
const WARMK: KV = [[0, 0.8], [3.1, 0.8], [3.15, 0, "o"], [24.45, 0], [24.55, 1, "o"], [25.0, 0.8], [25.05, 0, "o"], [END, 0]];
const rainAt = (ts: number) => (ts > 11.85 && ts < 21.2 ? 1 : 0);
const monColor = (ts: number) =>
  ts < 3.3 ? "#1c2636" : ts > 9.1 && ts < 9.9 ? "#f59e0b" : ts > 12.4 && ts < 18.4 ? "#e2403f" : ts >= 18.4 && ts < 25.0 ? "#1c2636" : ts >= 33.3 ? "#ffd36b" : "#6fb7ff";

/* ───────── камера: ключи + отдача + направленная тряска + «ручная» камера ───────── */
const CAM: [number, number, number, number, E?][] = [
  [0, 205, 865, 2.35], [1.95, 165, 850, 2.8, "io"], [2.05, 330, 840, 3.5, "o"], [3.1, 335, 835, 3.65, "io"],
  [3.15, 470, 870, 3.0, "o"], [3.5, 470, 870, 3.0], [3.8, 480, 865, 3.1, "o"], [7.45, 540, 872, 3.75, "io"], [7.75, 520, 865, 3.35, "o"],
  [8.0, 520, 865, 3.35], [8.05, 520, 870, 3.0, "o"], [9.0, 525, 868, 3.15, "io"], [10.4, 520, 868, 3.25, "io"], [10.46, 530, 872, 3.6, "o"], [11.6, 525, 870, 3.45, "io"],
  [11.8, 525, 870, 3.45], [11.85, 530, 870, 3.1, "o"], [13.55, 545, 872, 3.8, "io"], [13.95, 540, 870, 3.6], [14.12, 440, 860, 2.6, "o"], [14.55, 430, 852, 2.8, "io"],
  [14.75, 425, 850, 2.85], [14.92, 330, 865, 2.65, "o"], [15.9, 360, 865, 2.75, "io"], [16.75, 335, 865, 3.0, "io"], [17.9, 330, 845, 3.4, "io"], [18.4, 330, 845, 3.45],
  [20.0, 335, 905, 3.55, "i"], [21.2, 338, 925, 3.95, "io"], [21.25, 340, 925, 3.3, "o"], [22.75, 338, 920, 3.6, "io"], [24.0, 345, 925, 3.95, "io"],
  [24.45, 345, 900, 2.9, "io"], [24.6, 345, 855, 3.7, "o"], [25.0, 345, 850, 3.85, "io"],
  [25.05, 520, 870, 3.0, "o"], [26.55, 535, 872, 3.0, "io"], [26.65, 535, 870, 3.18, "o"], [27.4, 538, 870, 3.25, "io"], [27.45, 520, 868, 3.25, "o"],
  [28.5, 530, 870, 3.3, "io"], [28.6, 535, 870, 3.5, "o"], [29.15, 538, 870, 3.5], [29.25, 540, 870, 3.72, "o"], [29.8, 540, 870, 3.72], [29.9, 545, 870, 3.95, "o"],
  [30.45, 545, 870, 3.95], [30.5, 545, 868, 3.8, "o"], [31.35, 548, 868, 3.95, "io"], [31.45, 550, 868, 4.2, "o"], [31.9, 552, 868, 4.2], [32.0, 555, 868, 4.45, "o"],
  [33.3, 560, 866, 4.75, "io"], [33.55, 470, 850, 2.35, "o"], [34.5, 450, 850, 2.4, "io"], [35.35, 260, 860, 2.4, "io"], [END, 260, 860, 2.55, "io"],
];
const camK = (i: 1 | 2 | 3): KV => CAM.map((r) => [r[0], r[i], r[4]]);
const CX = camK(1), CY = camK(2), CZ = camK(3);
/** Отдача от падающих плашек: камера проваливается вниз и пружинит. */
const RECOIL: [number, number][] = [[4.35, 4], [9.2, 34], [9.95, 30], [12.47, 10], [12.87, 18], [13.27, 10], [13.62, 14], [17.15, 8], [22.75, 5], [25.45, 8]];
/** Тряска: [время, амплитуда px, длительность, направление x, y]. */
const SHAKE: [number, number, number, number, number][] = [
  [2.05, 14, 0.35, 0.8, 0.6], [2.9, 6, 0.2, 1, 0.8], [3.6, 6, 0.18, 0.3, 1], [9.2, 8, 0.25, 0.3, 1], [9.95, 8, 0.25, 0.3, 1], [10.46, 22, 0.4, 0.6, 1],
  [12.87, 10, 0.42, 1, 0.5], [13.66, 8, 0.15, 0.4, 1], [13.82, 8, 0.15, 0.4, 1], [14.12, 6, 0.2, 1, 0.5], [14.95, 34, 0.55, -1, 0.3], [16.75, 6, 0.2, -1, 0.4],
  [19.85, 10, 0.3, 0.3, 1], [24.5, 24, 0.45, 0.5, 1], [26.8, 8, 0.2, 0.3, 1], [28.22, 5, 0.15, 0.5, 0.5], [33.3, 26, 0.5, 0.6, 1], [33.95, 10, 0.25, 0.3, 1], [34.42, 8, 0.2, 0.3, 1], [35.65, 8, 0.25, 1, 0.6],
];
const DUTCH: [number, number, number][] = [[10.46, -4, 0.9], [12.87, 3, 0.5], [14.95, -5, 0.9], [24.5, 3, 0.7], [33.3, -3, 0.7]];
const camAt = (ts: number, frame: number) => {
  let ry = 0, sx = 0, sy = 0, rot = 0;
  for (const [t, a] of RECOIL) if (ts >= t && ts < t + 0.8) { const d = ts - t; ry += a * Math.exp(-d / 0.1) * Math.cos((2 * Math.PI * d) / 0.24); }
  for (const [t, a, dur, dx, dy] of SHAKE) if (ts >= t && ts < t + dur) {
    const d = ts - t, env = a * Math.exp(-d / (dur / 3)), osc = Math.cos((2 * Math.PI * d) / 0.075);
    sx += env * (dx * osc + 0.35 * (random(`sx${frame}`) - 0.5)); sy += env * (dy * osc * 0.8 + 0.35 * (random(`sy${frame}`) - 0.5));
  }
  for (const [t, a, dur] of DUTCH) if (ts >= t && ts < t + dur) rot += a * Math.exp(-(ts - t) / (dur / 3));
  return { cx: kv(ts, CX), cy: kv(ts, CY), z: kv(ts, CZ), sx: sx + 2.6 * noise(ts, 1), sy: sy + ry + 2.2 * noise(ts, 2), rot: rot + 0.35 * noise(ts, 3) };
};

/* ───────── реквизит ───────── */
export const KbSide: React.FC<{ taped?: boolean; col?: string }> = ({ taped, col }) => (
  <g>
    <rect x={-37} y={-8} width={74} height={8} rx={2.5} fill={col ?? "#262c37"} stroke={col ?? "#0a0d12"} strokeWidth={2} />
    {!col && Array.from({ length: 11 }, (_, i) => <rect key={i} x={-33 + i * 6.2} y={-10.5} width={4.6} height={3} rx={1} fill="#3c4555" />)}
    {taped && <path d="M -14 -11 L 10 1 M 10 -11 L -14 1" stroke="#b9bec6" strokeWidth={5} strokeLinecap="square" opacity={0.92} />}
  </g>
);
export const Phone: React.FC<{ lit?: number }> = ({ lit = 0.8 }) => (
  <g>
    <rect x={-6.5} y={-2} width={13} height={23} rx={3} fill="#0b0e13" stroke="#55606f" strokeWidth={1.4} />
    <rect x={-4.6} y={0.5} width={9.2} height={17} rx={1.5} fill="#bfe3ff" opacity={lit} />
  </g>
);
export const CapProp: React.FC = () => (
  <g fill={C.gold} stroke="#7a4f0e" strokeWidth={2.5} strokeLinejoin="round">
    <path d="M -18 0 A 18 15 0 0 1 18 0 Z" />
    <path d="M 12 -2 L 34 1 L 33 5 L 12 3 Z" />
  </g>
);
export const Can: React.FC = () => <g><rect x={-5} y={-4} width={10} height={20} rx={2} fill="#14171d" stroke={C.gold} strokeWidth={1.6} /><path d="M 1 1 L -2 7 L 1 7 L -1 12" stroke={C.gold} strokeWidth={1.6} fill="none" /></g>;
const holdNode = (k: HoldK, ts: number) => {
  if (k === "kb") return { node: <g transform="translate(0 -2)"><KbSide /></g>, level: true };
  if (k === "phone") return { node: <Phone lit={ts > 34 ? 1 : 0.85} /> };
  if (k === "can") return { node: <g transform={ts > 28.22 ? "scale(1 0.55)" : undefined}><Can /></g> };
  if (k === "cap") return { node: <g transform="translate(0 -6) scale(0.9)"><CapProp /></g>, level: true };
  return undefined;
};
export const headPos = (p: Pose, x: number, y: number, face: number, sc: number) => {
  const L = (p.lean * Math.PI) / 180, H = ((p.lean + p.head) * Math.PI) / 180;
  return { x: x + face * sc * (Math.sin(L) * R.TO + Math.sin(H) * 28), y: y + sc * (-Math.cos(L) * R.TO - Math.cos(H) * 28) };
};

/* ───────── комната ───────── */
const CITY = Array.from({ length: 9 }, (_, i) => ({ x: 600 + i * 20 + random(`cx${i}`) * 6, w: 14 + random(`cw${i}`) * 10, h: 40 + random(`ch${i}`) * 90 }));
const Room: React.FC<{ ts: number }> = ({ ts }) => {
  const day = kv(ts, DAYK), warm = kv(ts, WARMK), rain = rainAt(ts), open = doorOpen(ts);
  const skyT = mixHex(mixHex("#0a1222", "#4f97d6", day), "#3b2a55", warm * 0.6), skyB = mixHex(mixHex("#1a2740", "#bfe0f4", day), "#f0a05a", warm);
  const winLight = day * 0.5 + warm * 0.35;
  return (
    <g>
      <defs>
        <linearGradient id="m1wall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0f141e" /><stop offset="1" stopColor="#1c2433" /></linearGradient>
        <linearGradient id="m1floor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#261d17" /><stop offset="1" stopColor="#0c0907" /></linearGradient>
        <linearGradient id="m1sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={skyT} /><stop offset="1" stopColor={skyB} /></linearGradient>
        <linearGradient id="m1hall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6b4a26" /><stop offset="1" stopColor="#2a1b10" /></linearGradient>
        <radialGradient id="m1lamp" cx="0.5" cy="0" r="1"><stop offset="0" stopColor="#ffcf7a" stopOpacity={0.55} /><stop offset="1" stopColor="#ffcf7a" stopOpacity={0} /></radialGradient>
        <linearGradient id="m1beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={warm > 0.3 ? "#ffc070" : "#bfe0ff"} stopOpacity={0.5} /><stop offset="1" stopColor={warm > 0.3 ? "#ffc070" : "#bfe0ff"} stopOpacity={0} /></linearGradient>
        <clipPath id="m1win"><rect x={606} y={646} width={158} height={178} /></clipPath>
      </defs>
      <rect x={-600} y={200} width={2200} height={FL - 200} fill="url(#m1wall)" />
      {Array.from({ length: 40 }, (_, i) => <line key={i} x1={-200 + i * 36} y1={200} x2={-200 + i * 36} y2={FL} stroke="#ffffff" strokeOpacity={0.018} strokeWidth={14} />)}
      <rect x={-600} y={FL} width={2200} height={900} fill="url(#m1floor)" />
      {[10, 24, 44, 72, 110, 160, 230, 330].map((d, i) => <line key={i} x1={-600} y1={FL + d} x2={1600} y2={FL + d} stroke="#000" strokeOpacity={0.28} strokeWidth={2} />)}
      {Array.from({ length: 26 }, (_, i) => { const x0 = -400 + i * 70; return <line key={i} x1={x0} y1={FL} x2={540 + (x0 - 540) * 3.2} y2={FL + 700} stroke="#000" strokeOpacity={0.18} strokeWidth={2} />; })}
      <rect x={-600} y={FL - 12} width={2200} height={12} fill="#0b0e14" />
      <ellipse cx={470} cy={1040} rx={250} ry={34} fill="#231d30" stroke="#3a2f4d" strokeWidth={3} />
      <g clipPath="url(#m1win)">
        <rect x={600} y={640} width={170} height={190} fill="url(#m1sky)" />
        {CITY.map((b, i) => (
          <g key={i}>
            <rect x={b.x} y={830 - b.h} width={b.w} height={b.h} fill={mixHex("#0a0f19", "#6d88a8", day * 0.7)} />
            {Array.from({ length: Math.floor(b.h / 12) }, (_, k) => random(`lw${i}_${k}`) > 0.45 && (
              <rect key={k} x={b.x + 3 + (k % 2) * 6} y={830 - b.h + 6 + k * 11} width={3} height={4} fill="#ffd98a" opacity={(1 - day) * 0.85} />
            ))}
          </g>
        ))}
        {rain > 0 && Array.from({ length: 34 }, (_, i) => {
          const x = 600 + random(`rx${i}`) * 175, y = 640 + (((ts * 520 + random(`ry${i}`) * 200) % 210) | 0);
          return <line key={i} x1={x} y1={y} x2={x - 4} y2={y + 14} stroke="#c9dcff" strokeWidth={1.4} opacity={0.4 * rain} />;
        })}
      </g>
      <rect x={603} y={643} width={164} height={184} fill="none" stroke="#0a0d12" strokeWidth={8} />
      <line x1={685} y1={643} x2={685} y2={827} stroke="#0a0d12" strokeWidth={5} />
      <line x1={603} y1={735} x2={767} y2={735} stroke="#0a0d12" strokeWidth={5} />
      <rect x={592} y={826} width={186} height={8} fill="#141922" />
      <path d="M 580 630 Q 596 730 588 840 L 600 840 Q 606 730 604 630 Z" fill="#2a2140" />
      <path d="M 790 630 Q 774 730 782 840 L 770 840 Q 764 730 766 630 Z" fill="#2a2140" />
      {winLight > 0.02 && <path d={`M 606 826 L 764 826 L ${820 - warm * 300} 1000 L ${560 - warm * 300} 1000 Z`} fill="url(#m1beam)" opacity={winLight} />}
      <rect x={515} y={600} width={250} height={7} fill="#3a2b20" />
      {([["#8a3b3b", 14, 30], ["#2f5d7c", 11, 26], ["#c58a2b", 13, 32], ["#4a4f63", 10, 24], ["#6a3f6f", 12, 28]] as [string, number, number][]).map(([c, w, h], i) => (
        <rect key={i} x={525 + i * 15} y={600 - h} width={w} height={h} fill={c} opacity={0.75} />
      ))}
      <path d="M 720 600 L 714 584 L 742 584 L 736 600 Z" fill="#5b3d2a" />
      <path d="M 728 584 Q 716 560 722 548 M 728 584 Q 736 556 748 552 M 728 584 Q 726 566 732 554" stroke="#3f7d4f" strokeWidth={4} fill="none" strokeLinecap="round" />
      <rect x={392} y={668} width={78} height={104} fill="#16233b" stroke="#0a0d12" strokeWidth={3} />
      <path d="M 431 690 Q 442 708 438 728 L 424 728 Q 420 708 431 690 Z" fill={C.gold} opacity={0.85} />
      <path d="M 424 724 L 416 736 L 424 732 Z M 438 724 L 446 736 L 438 732 Z" fill={C.gold} opacity={0.85} />
      <text x={431} y={756} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={11} fill={C.gold} letterSpacing={1}>DREAM BIG</text>
      <rect x={205} y={630} width={106} height={FL - 630} fill="#211915" stroke="#0a0d12" strokeWidth={3} />
      <rect x={200} y={622} width={116} height={12} fill="#2b211b" stroke="#0a0d12" strokeWidth={2} />
      <line x1={258} y1={640} x2={258} y2={FL - 14} stroke="#0a0d12" strokeWidth={3} />
      <rect x={248} y={790} width={4} height={26} rx={2} fill="#7d6a52" /><rect x={264} y={790} width={4} height={26} rx={2} fill="#7d6a52" />
      <line x1={308} y1={632} x2={308} y2={FL} stroke="#3b2f27" strokeWidth={3} />
      {ts > 14.95 && ts < 25.0 && <path d="M 262 828 L 272 818 L 268 834 L 282 830 M 262 828 L 254 842 M 262 828 L 250 822" stroke="#0a0d12" strokeWidth={2} fill="none" />}
      <rect x={72} y={702} width={91} height={FL - 702} fill="url(#m1hall)" />
      <circle cx={118} cy={712} r={30} fill="#ffcf7a" opacity={0.18} />
      <rect x={64} y={694} width={107} height={FL - 694} fill="none" stroke="#2b2119" strokeWidth={9} />
      {open > 0.02 && <path d={`M 72 ${FL} L 163 ${FL} L 330 ${FL + 300} L -60 ${FL + 300} Z`} fill="#ffcf7a" opacity={0.08 * open} />}
    </g>
  );
};
const DoorPanel: React.FC<{ open: number }> = ({ open }) => {
  const w = lerp(91, 12, open);
  return (
    <g>
      <rect x={72} y={702} width={w} height={FL - 702} fill="#33251c" stroke="#0a0d12" strokeWidth={2} />
      {w > 40 && <><rect x={80} y={716} width={w - 16} height={110} fill="none" stroke="#24190f" strokeWidth={3} /><rect x={80} y={846} width={w - 16} height={130} fill="none" stroke="#24190f" strokeWidth={3} /><circle cx={72 + w - 10} cy={852} r={4} fill="#a3895f" /></>}
    </g>
  );
};
const Chair: React.FC<{ x: number; tip: number; sink: number }> = ({ x, tip, sink }) => (
  <g transform={`rotate(${-80 * tip} ${x - 34} ${FL})`}>
    {[-26, 0, 26].map((d) => <line key={d} x1={x} y1={988} x2={x + d} y2={FL - 6} stroke="#11151c" strokeWidth={5} strokeLinecap="round" />)}
    {[-26, 0, 26].map((d) => <circle key={`w${d}`} cx={x + d} cy={FL - 4} r={4} fill="#0a0d12" />)}
    <g transform={`translate(0 ${sink})`}>
      <rect x={x - 3.5} y={955} width={7} height={34 - sink} fill="#1a1f28" />
      <rect x={x - 34} y={947} width={68} height={11} rx={5} fill="#232a36" stroke="#0a0d12" strokeWidth={2} />
      <path d={`M ${x - 30} 952 L ${x - 40} 862 Q ${x - 41} 852 ${x - 32} 852 L ${x - 26} 852 L ${x - 20} 950 Z`} fill="#232a36" stroke="#0a0d12" strokeWidth={2} />
    </g>
  </g>
);
const Desk: React.FC<{ ts: number }> = ({ ts }) => {
  const mc = monColor(ts);
  const hit = (t: number, d: number) => (ts > t && ts < t + d ? Math.sin(((ts - t) / d) * Math.PI) : 0);
  const slamK = Math.max(hit(10.46, 0.35), hit(13.66, 0.15) * 0.6, hit(13.82, 0.15) * 0.6, hit(26.8, 0.2) * 0.5);
  const typingNow = (ts > 4.15 && ts < 7.45) || (ts > 12.15 && ts < 13.55) || (ts > 25.35 && ts < 27.75) || (ts > 28.45 && ts < 32.25);
  const jit = typingNow ? (random(`kj${Math.floor(ts * 30)}`) - 0.5) * 2 : 0;
  const kbOnDesk = ts < 14.24 || ts >= 25.0;
  return (
    <g>
      <rect x={512} y={896} width={8} height={FL - 896} fill="#241b14" />
      <rect x={705} y={896} width={95} height={FL - 896} fill="#2c2119" stroke="#0a0d12" strokeWidth={2} />
      {[912, 942, 972].map((y) => <g key={y}><line x1={710} y1={y + 22} x2={795} y2={y + 22} stroke="#0a0d12" strokeWidth={2} /><rect x={744} y={y + 8} width={18} height={3} rx={1.5} fill="#7d6a52" /></g>)}
      <rect x={505} y={888} width={300} height={10} fill="#3b2d22" stroke="#0a0d12" strokeWidth={2} />
      <line x1={507} y1={889} x2={803} y2={889} stroke="#6b543e" strokeWidth={2} />
      <g transform={`translate(0 ${-7 * slamK})`}>
        <ellipse cx={680} cy={886} rx={24} ry={3.5} fill="#11151c" />
        <rect x={676} y={856} width={8} height={30} fill="#161b24" />
        <rect x={622} y={766} width={116} height={92} rx={4} fill="#0a0d12" />
        <rect x={628} y={772} width={104} height={80} fill={mc} opacity={0.9} />
        {mc !== "#1c2636" && [0, 1, 2, 3, 4].map((i) => <rect key={i} x={636} y={782 + i * 13} width={40 + ((i * 37) % 50)} height={5} rx={2} fill="#0a0d12" opacity={0.35} />)}
      </g>
      <path d="M 790 888 L 800 888 M 795 888 L 782 820 L 758 808" stroke="#1a1f28" strokeWidth={5} fill="none" strokeLinecap="round" />
      <path d="M 748 800 L 772 812 L 762 824 Z" fill="#2a303b" />
      <path d="M 758 818 L 700 888 L 800 888 Z" fill="url(#m1lamp)" />
      <g transform={`translate(0 ${-16 * slamK})`}>
        <rect x={740} y={866} width={16} height={22} rx={2} fill="#c9ced6" stroke="#0a0d12" strokeWidth={1.6} />
        <path d="M 756 871 Q 764 874 756 882" stroke="#c9ced6" strokeWidth={3} fill="none" />
      </g>
      {slamK > 0.2 && [0, 1, 2].map((i) => <circle key={i} cx={748 + (i - 1) * 7} cy={860 - 22 * slamK - i * 4} r={2.5} fill="#6b4226" />)}
      {kbOnDesk && <g transform={`translate(${581 + jit} ${888 - 4 * slamK})`}><KbSide taped={ts >= 25.0} /></g>}
      <ellipse cx={632} cy={886} rx={7} ry={3} fill="#262c37" />
    </g>
  );
};

/* ───────── летящие предметы и частицы ───────── */
const IMP = { x: 262, y: 835 };
const KbFlight: React.FC<{ ts: number; from: { x: number; y: number } }> = ({ ts, from }) => {
  if (ts < 14.79 || ts >= 25.0) return null;
  if (ts < 14.95) { const u = eo((ts - 14.79) / 0.16); return <g transform={`translate(${lerp(from.x, IMP.x, u)} ${lerp(from.y, IMP.y, u) - 24 * Math.sin(Math.PI * u)}) rotate(${-260 * u})`}><KbSide /></g>; }
  const keys = Array.from({ length: 18 }, (_, i) => {
    const vx = (random(`kx${i}`) - 0.25) * 320, vy = -140 - random(`ky${i}`) * 260, age = Math.min(ts - 14.95, 0.7);
    const x = IMP.x + vx * age, y = Math.min(FL - 3, IMP.y + vy * age + 1000 * age * age);
    return <rect key={i} x={x - 2.5} y={y - 2.5} width={5} height={4} rx={1} fill="#4a5466" transform={`rotate(${random(`kr${i}`) * 360 + age * 900} ${x} ${y})`} />;
  });
  const fall = clamp((ts - 14.95) / 0.3, 0, 1), y = lerp(IMP.y, FL - 6, ei(fall));
  return (
    <g>
      {fall < 1 ? <g transform={`translate(${IMP.x - 8 * fall} ${y}) rotate(${-260 - 160 * fall})`}><KbSide /></g> : (
        <g>
          <g transform={`translate(236 ${FL - 4}) rotate(-8)`}><rect x={-20} y={-7} width={38} height={7} rx={2} fill="#262c37" stroke="#0a0d12" strokeWidth={2} /></g>
          <g transform={`translate(292 ${FL - 3}) rotate(10)`}><rect x={-18} y={-7} width={34} height={7} rx={2} fill="#262c37" stroke="#0a0d12" strokeWidth={2} /></g>
        </g>
      )}
      {keys}
    </g>
  );
};
const CapFall: React.FC<{ ts: number; from: { x: number; y: number } }> = ({ ts, from }) => {
  if (ts < 18.55 || ts > 23.9) return null;
  const u = clamp((ts - 18.55) / 0.5, 0, 1), x = lerp(from.x, 392, eo(u)), y = u < 1 ? lerp(from.y - 6, FL - 6, ei(u)) - 30 * Math.sin(Math.PI * u * 0.5) : FL - 6;
  return <g transform={`translate(${x} ${y}) rotate(${lerp(0, 190, eo(u))})`}><CapProp /></g>;
};
const CanFly: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < 28.32) return null;
  const u = clamp((ts - 28.32) / 0.45, 0, 1), x = lerp(500, 380, u), y = u < 1 ? 840 - 150 * Math.sin(Math.PI * u) + 160 * u * u : FL - 6;
  return <g transform={`translate(${x} ${y}) rotate(${u * 540}) scale(1 0.55)`}><Can /></g>;
};
const Sparks: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < 30.8 || ts > 33.6) return null;
  const out: React.ReactNode[] = [];
  for (let i = 0; i < 64; i++) {
    const t0 = 30.8 + i * 0.044, age = ts - t0;
    if (age < 0 || age > 0.32 || t0 > 33.25) continue;
    const vx = (random(`spx${i}`) - 0.5) * 140, vy = 160 + random(`spy${i}`) * 140, x0 = 552 + random(`sp0${i}`) * 60;
    const x = x0 + vx * age, y = 878 - vy * age + 700 * age * age;
    out.push(<line key={i} x1={x} y1={y} x2={x - vx * 0.025} y2={y + (vy - 1400 * age) * 0.025} stroke="#ffe08a" strokeWidth={1.6} strokeLinecap="round" opacity={1 - age / 0.32} />);
  }
  return <g>{out}</g>;
};

/* ───────── экранный текст ───────── */
const cw = (ch: string) => (/[.,'!?:;…]/.test(ch) ? 0.24 : ch === " " ? 0.26 : /[MW]/.test(ch) ? 0.7 : /[I1]/.test(ch) ? 0.26 : 0.5); // Oswald 700 (для автоподбора кегля)
const wordW = (w: string, size: number) => [...w].reduce((a, ch) => a + cw(ch), 0) * size;
/** Крик: строка «выстреливает» (скейл 145 %→100 %), слова проявляются по очереди, первые 0.3 с дрожат. */
export const Shout: React.FC<{ ts: number; a: number; b: number; y: number; text: string; size: number; who?: string; x?: number }> = ({ ts, a, b, y, text, size: size0, who, x = 540 }) => {
  if (ts < a || ts > b) return null;
  const lines = text.split("|").map((l) => l.trim());
  const maxW = Math.max(...lines.map((l) => wordW(l.replace(/[*^]/g, ""), 1)));
  const size = Math.min(size0, 860 / maxW), lh = size * 1.02, age = ts - a;
  const cx = clamp(x, 100 + (maxW * size) / 2, 980 - (maxW * size) / 2), top = y - lines.length * lh;
  const sh = age < 0.3 ? 1 - age / 0.3 : 0, fr = Math.floor(ts * 60);
  const jx = (random(`sx${fr}`) - 0.5) * 12 * sh, jy = (random(`sy${fr}`) - 0.5) * 9 * sh;
  let wi = 0;
  return (
    <g opacity={clamp((b - ts) / 0.12, 0, 1)} transform={`translate(${jx} ${jy}) rotate(-2 ${cx} ${top})`}>
      {who && <text x={cx} y={top - size * 0.2} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} letterSpacing={4} fill="#9aa4b1" stroke="#05070a" strokeWidth={6} paintOrder="stroke">{who}</text>}
      {lines.map((l, li) => {
        const words = parse(l), w0 = wi, lf0 = (ts - a) * 30 - w0 * 2;
        wi += words.length;
        if (lf0 < 0) return null;
        const k = 1.45 - 0.45 * spring({ frame: lf0, fps: 30, config: { damping: 9, stiffness: 260 } }), by = top + (li + 0.8) * lh;
        return (
          <text key={li} transform={`translate(${cx} ${by}) scale(${k})`} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={size}
            stroke="#05070a" strokeWidth={size * 0.13} strokeLinejoin="round" paintOrder="stroke" letterSpacing={size * 0.01}>
            {words.map((q, i) => {
              const o = clamp(((ts - a) * 30 - (w0 + i) * 2) / 2, 0, 1);
              return <tspan key={i} fill={q.c} fillOpacity={o} strokeOpacity={o}>{q.w}{i < words.length - 1 ? " " : ""}</tspan>;
            })}
          </text>
        );
      })}
    </g>
  );
};
const SHOUTS: [number, number, "hero" | "dad", string, number][] = [
  [0.15, 1.95, "dad", "$1,000? IN *7 DAYS?* | WITH AI? HAHAHA", 64],
  [2.05, 3.12, "hero", "WATCH *ME!!!*", 124],
  [3.9, 4.9, "hero", "LET'S ^GOOO!!!^", 108],
  [7.5, 7.98, "hero", "EASY ^MONEY!!!^", 108],
  [10.46, 11.75, "hero", "$200?! FOR A | *CHATBOT?!*", 100],
  [12.88, 13.5, "hero", "*WORK!!!*", 124],
  [13.6, 14.3, "hero", "WHY WON'T | YOU *WORK?!*", 104],
  [14.72, 15.6, "hero", "*AAARGH!!!*", 124],
  [24.52, 25.33, "hero", "I'M NOT | *DONE!!!*", 124],
  [25.5, 26.5, "hero", "ONE MORE ^POST!!!^", 100],
  [26.62, 27.38, "hero", "FIRST ^CLIENT!!!^", 108],
  [28.6, 29.6, "hero", "KEEP *GOING!!!*", 108],
  [30.85, 31.8, "hero", "NO *SLEEP!!!*", 116],
  [32.3, 33.28, "hero", "COME ON… | COME ON…", 88],
  [33.56, 34.6, "hero", "I DID IT!!! | LET'S ^GOOOO!!!^", 108],
  [35.7, 36.48, "dad", "…HOW?", 96],
];

/** Плашка падает сверху (ускоряясь), на касании 115 % → 100 %, камера проваливается (RECOIL). */
type CardK = { land: number; b: number; title: string; accent: string; h: number; y?: number; err?: boolean; body: (ts: number) => React.ReactNode };
const Card: React.FC<{ ts: number; c: CardK }> = ({ ts, c }) => {
  const a = c.land - 0.12, y = c.y ?? 370;
  if (ts < a || ts > c.b) return null;
  const fall = ei((ts - a) / 0.12), dy = -340 * (1 - fall), sc = ts < c.land ? 1.15 : lerp(1.15, 1, eo((ts - c.land) / 0.14));
  const op = clamp((ts - a) / 0.04, 0, 1) * clamp((c.b - ts) / 0.12, 0, 1), ca = c.err && ts > c.land && ts < c.land + 0.25 ? 5 * (1 - (ts - c.land) / 0.25) : 0;
  const box = (dx: number, tint?: string, o = 1) => (
    <g transform={`translate(${dx} 0)`} opacity={o}>
      <rect x={146} y={y + 10} width={800} height={c.h} rx={22} fill="#000" opacity={tint ? 0 : 0.5} />
      <rect x={140} y={y} width={800} height={c.h} rx={22} fill={tint ?? "#0f141c"} stroke={tint ?? (c.err ? "#7f1d1d" : "#2a3442")} strokeWidth={3} />
      {!tint && <path d={`M 140 ${y + 22} Q 140 ${y} 162 ${y} L 918 ${y} Q 940 ${y} 940 ${y + 22} L 940 ${y + 54} L 140 ${y + 54} Z`} fill={c.err ? "#2a0f12" : "#161d28"} />}
      {!tint && <circle cx={176} cy={y + 27} r={9} fill={c.accent} />}
      {!tint && <text x={198} y={y + 37} fontFamily={FONT} fontWeight={700} fontSize={28} letterSpacing={3} fill="#cdd6e1">{c.title}</text>}
      {!tint && c.body(ts)}
    </g>
  );
  return (
    <g opacity={op} transform={`translate(0 ${dy}) translate(540 ${y + c.h / 2}) scale(${sc}) translate(-540 ${-y - c.h / 2})`}>
      {ca > 0 && box(-ca, "#ff1f4b", 0.5)}
      {ca > 0 && box(ca, "#22e6ff", 0.5)}
      {box(0)}
    </g>
  );
};
export const typed = (text: string, ts: number, a: number, cps = 30) => text.slice(0, Math.max(0, Math.floor((ts - a) * cps)));
export const TX: React.FC<{ x: number; y: number; size?: number; fill?: string; w?: number; anchor?: "start" | "middle" | "end"; children: React.ReactNode }> = ({ x, y, size = 34, fill = "#e8eef5", w = 700, anchor = "start", children }) => (
  <text x={x} y={y} fontFamily={FONT} fontWeight={w} fontSize={size} fill={fill} textAnchor={anchor}>{children}</text>
);
const Heart: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M 0 6 C -2 -2 -14 -2 -14 7 C -14 14 -4 19 0 24 C 4 19 14 14 14 7 C 14 -2 2 -2 0 6 Z" fill="#EF4444" />
);
const ERRS: [number, string][] = [[12.47, "ERROR 500"], [12.87, "BUILD FAILED"], [13.27, "SOMETHING WENT WRONG"], [13.62, "FATAL ERROR"]];
const CARDS: CardK[] = [
  { land: 4.35, b: 7.4, title: "AI CHAT", accent: "#6fb7ff", h: 250, body: (ts) => <>
    <rect x={460} y={448} width={450} height={64} rx={18} fill="#2563eb" /><TX x={480} y={490} size={30}>{typed("make me $1,000. go.", ts, 4.4)}</TX>
    {ts > 5.4 && <><rect x={170} y={528} width={600} height={64} rx={18} fill="#1f2937" /><TX x={190} y={570} size={30} fill="#cfd6df" w={500}>{typed("Sure! Step 1: build an AI app…", ts, 5.4)}</TX></>}
  </> },
  { land: 9.2, b: 9.9, title: "CLAUDE", accent: "#f59e0b", h: 270, body: () => <>
    <TX x={540} y={470} size={30} anchor="middle" fill="#f59e0b">YOU'VE HIT YOUR LIMIT</TX>
    <TX x={540} y={590} size={110} anchor="middle" fill="#ffffff">$200<tspan fontSize={54} fill="#f59e0b">/MONTH</tspan></TX>
  </> },
  { land: 9.95, b: 10.85, title: "MY BANK", accent: "#22c55e", h: 250, body: () => <>
    <TX x={540} y={466} size={28} anchor="middle" fill="#8d99a6" w={500}>BALANCE</TX>
    <TX x={540} y={590} size={120} anchor="middle" fill={C.red}>$43.17</TX>
  </> },
  ...ERRS.map(([land, msg], i): CardK => ({ land, b: 13.95, title: "ERROR", accent: C.red, h: 150, y: 360 + i * 36, err: true,
    body: () => <TX x={540} y={360 + i * 36 + 114} size={44} anchor="middle" fill={C.red}>{msg}</TX> })),
  { land: 17.15, b: 17.88, title: "DAD", accent: "#9aa4b1", h: 230, body: (ts) => <>
    <rect x={170} y={448} width={420} height={64} rx={18} fill="#1f2937" /><TX x={190} y={490} size={32} fill="#e8eef5" w={500}>still $0? lol</TX>
    {ts > 17.5 && <><rect x={170} y={524} width={300} height={64} rx={18} fill="#1f2937" /><TX x={190} y={566} size={32} fill="#e8eef5" w={500}>told ya.</TX></>}
  </> },
  { land: 22.75, b: 23.95, title: "MOM", accent: "#EF4444", h: 250, body: (ts) => <>
    <rect x={170} y={448} width={740} height={120} rx={18} fill="#1f2937" />
    <TX x={192} y={494} size={32} fill="#e8eef5" w={500}>{typed("whatever happens —", ts, 22.85, 30)}</TX>
    <TX x={192} y={544} size={32} fill="#e8eef5" w={500}>{typed("i'm proud of you.", ts, 23.05, 30)}</TX>
    {ts > 23.45 && <Heart x={500} y={522} s={1.3} />}
  </> },
  { land: 25.45, b: 26.5, title: "NEW POST", accent: "#22c55e", h: 250, body: () => <>
    <TX x={540} y={470} size={32} anchor="middle">AI PRODUCT PHOTOS</TX>
    <TX x={540} y={512} size={32} anchor="middle">FOR LOCAL SHOPS — <tspan fill={C.gold}>$50</tspan></TX>
    <TX x={540} y={580} size={28} anchor="middle" fill="#22c55e">✓ POSTED IN 14 GROUPS</TX>
  </> },
];
/** Оплаты: [время, сумма после]. Клик каждой следующей — выше по тону. */
const PAYS: [number, number][] = [[26.6, 50], [28.55, 150], [29.15, 300], [29.8, 530], [31.35, 730], [31.9, 950], [33.3, 1010]];
const PITCH = [0, 2, 4, 5, 7, 9, 12];
const moneyAt = (ts: number) => {
  let m = 0;
  for (let i = 0; i < PAYS.length; i++) { const [t, v] = PAYS[i], prev = i ? PAYS[i - 1][1] : 0; if (ts >= t) m = lerp(prev, v, eo((ts - t) / 0.25)); }
  return m;
};
/** Чёрные врезки дней — удары метронома. */
const CUTS: [number, number][] = [[3.15, 1], [8.0, 2], [11.8, 3], [21.2, 4], [25.0, 5], [27.4, 6], [30.45, 7]];
const CUT_D = 0.35;
const dayAt = (ts: number) => CUTS.reduce((d, [t, n]) => (ts >= t + CUT_D * 0.5 ? n : d), 0);

const Overlay: React.FC<{ ts: number }> = ({ ts }) => {
  const money = moneyAt(ts), day = dayAt(ts), full = money >= 1000;
  const clock = ts >= 30.6 ? (ts < 31.9 ? "23:45" : ts < 32.4 ? "23:58" : "23:59") : null;
  const quote = ts > 36.5, barFlash = ts >= 33.3 && ts < 33.9 ? 1 - (ts - 33.3) / 0.6 : 0;
  return (
    <g>
      <text x={540} y={222} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={24} letterSpacing={7} fill="#8a7650">5 MINDS · EP 01 · MOTIVATION</text>
      {ts >= 3.3 && !quote && (
        <g>
          <text x={110} y={278} fontFamily={FONT} fontWeight={700} fontSize={44} fill="#e8eef5" stroke="#05070a" strokeWidth={8} paintOrder="stroke">
            DAY {day}<tspan fontSize={26} fill="#8d99a6">/7</tspan>{clock && <tspan fontSize={32} fill={clock === "23:45" ? "#cfd6df" : C.red}>{`  ·  ${clock}`}</tspan>}
          </text>
          <text x={970} y={278} textAnchor="end" fontFamily={FONT} fontWeight={700} fontSize={44} fill={full ? C.gold : "#e8eef5"} stroke="#05070a" strokeWidth={8} paintOrder="stroke">
            ${Math.round(money).toLocaleString("en-US")}<tspan fontSize={26} fill="#8d99a6"> / $1,000</tspan>
          </text>
          {barFlash > 0 && <rect x={100} y={288} width={880} height={34} rx={17} fill={C.gold} opacity={0.45 * barFlash} />}
          <rect x={110} y={298} width={860} height={14} rx={7} fill="#1a2029" stroke="#2c3541" strokeWidth={2} />
          <rect x={110} y={298} width={860 * clamp(money / 1000, 0, 1)} height={14} rx={7} fill={barFlash > 0 ? mixHex(C.gold, "#ffffff", barFlash) : C.gold} />
        </g>
      )}
      {ts < 3.15 && (
        <g opacity={clamp((3.15 - ts) / 0.12, 0, 1)}>
          <Shout ts={ts + 10} a={10} b={20} y={560} text="DAD SAID I CAN'T MAKE | ^$1,000^ WITH AI IN *7 DAYS*" size={88} />
        </g>
      )}
      {CARDS.map((c, i) => <Card key={i} ts={ts} c={c} />)}
      {PAYS.map(([a, v], i) => {
        const big = i === PAYS.length - 1, b = a + (big ? 1.6 : 0.9);
        if (ts < a - 0.08 || ts > b) return null;
        const fall = ei((ts - a + 0.08) / 0.08), sc = ts < a ? 1.15 : lerp(1.15, 1, eo((ts - a) / 0.12)), add = v - (i ? PAYS[i - 1][1] : 0);
        return (
          <g key={i} opacity={clamp((b - ts) / 0.15, 0, 1)} transform={`translate(540 ${400 - 200 * (1 - fall)}) scale(${(big ? 1.3 : 1) * sc})`}>
            <rect x={-300} y={-40} width={600} height={80} rx={40} fill="#0f1a12" stroke={big ? C.gold : "#22c55e"} strokeWidth={4} />
            <TX x={0} y={13} size={36} anchor="middle" fill={big ? C.gold : "#4ade80"}>+${add} · PAYMENT RECEIVED</TX>
          </g>
        );
      })}
      {SHOUTS.map(([a, b, who, text, size], i) => <Shout key={i} ts={ts} a={a} b={b} y={1525} text={text} size={size} who={who === "dad" ? "DAD" : undefined} />)}
      {quote && (
        <g>
          <rect x={0} y={0} width={1080} height={1920} fill="#05070a" opacity={0.88 * eo((ts - 36.5) / 0.12)} />
          <Shout ts={ts} a={36.6} b={END + 1} y={760} text="MOTIVATION DIES | ON *DAY 3.*" size={96} />
          <Shout ts={ts} a={37.5} b={END + 1} y={990} text="WINNERS GET UP | ON ^DAY 4.^" size={96} />
          <Shout ts={ts} a={38.9} b={END + 1} y={1250} text="WHAT DAY DO | *YOU* QUIT?" size={88} />
          {ts > 39.9 && <text x={540} y={1440} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={30} letterSpacing={4} fill="#8d99a6" opacity={eo((ts - 39.9) / 0.2)}>NEXT: <tspan fill={C.red}>OBSESSION</tspan> · $1,000 IN 7 DAYS</text>}
        </g>
      )}
      {CUTS.map(([t, n]) => ts >= t && ts < t + CUT_D && (
        <g key={n}>
          <rect x={0} y={0} width={1080} height={1920} fill="#000" />
          <text x={540} y={1030} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={230} fill="#ffffff" letterSpacing={4}>DAY {n}</text>
          <text x={540} y={1100} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={36} letterSpacing={10} fill="#6b7583">OF 7</text>
        </g>
      ))}
    </g>
  );
};

/* ───────── звук: тишина → саб-бас → сухой фоли (без музыки и системных писков) ───────── */
const SFX: [number, string, number, number][] = [
  [0.0, "minds/dad_laugh.mp3", 0.8, 2.05], [2.05, "minds/sub_big.wav", 1.0, 1.5], [2.05, "minds/punch_thud.mp3", 0.7, 0.5], [2.9, "minds/door_slam.mp3", 0.75, 1.0],
  [3.15, "minds/sub_mid.wav", 0.85, 0.9], [3.56, "minds/chair_heavy.mp3", 0.9, 0.9], [3.88, "mindset/crack.mp3", 0.6, 0.5], [4.15, "minds/typing_fast.mp3", 0.6, 3.3],
  [7.45, "minds/chair_heavy.mp3", 0.45, 0.6], [8.0, "minds/sub_mid.wav", 0.85, 0.9], [8.35, "minds/typing_fast.mp3", 0.35, 0.85],
  [9.2, "minds/sub_big.wav", 1.0, 1.5], [9.95, "minds/sub_big.wav", 0.95, 1.5], [10.46, "minds/desk_slam.mp3", 1.0, 1.2], [10.46, "minds/sub_mid.wav", 0.8, 0.9],
  [11.8, "minds/sub_mid.wav", 0.85, 0.9], [12.15, "minds/typing_fast.mp3", 0.65, 1.4], [13.55, "minds/key_hammer.mp3", 0.9, 0.7],
  ...ERRS.map(([t], i) => [t, "minds/punch_thud.mp3", i === 1 ? 1.0 : 0.65, 0.5] as [number, string, number, number]), [12.87, "minds/sub_mid.wav", 0.7, 0.9],
  [13.95, "minds/chair_shove.mp3", 0.9, 1.0], [14.55, "minds/whoosh.mp3", 0.5, 0.6], [14.76, "minds/whoosh.mp3", 0.9, 0.6],
  [14.95, "minds/kb_smash.mp3", 1.0, 1.8], [14.95, "minds/sub_big.wav", 1.0, 1.5], [16.75, "mindset/real_land.wav", 0.4, 0.5],
  // 17.9–18.4 — мёртвая тишина
  [18.4, "minds/heart_slow.wav", 0.9, 5.6], [18.65, "minds/body_slide.mp3", 0.75, 1.3], [19.05, "minds/cap_thud.mp3", 0.8, 0.5], [19.82, "mindset/real_land.wav", 0.55, 0.5],
  [19.82, "mindset/real_phone_drop.wav", 0.4, 0.8], [21.2, "minds/sub_soft.wav", 0.8, 0.7], [23.5, "minds/gasp.mp3", 0.95, 0.9],
  // 24.0–24.5 — тьма и тишина
  [24.5, "minds/sub_big.wav", 1.0, 1.5], [24.5, "minds/punch_thud.mp3", 0.8, 0.5], [25.0, "minds/sub_mid.wav", 0.85, 0.9],
  [25.35, "minds/typing_fast.mp3", 0.6, 1.25], [26.8, "minds/punch_thud.mp3", 0.7, 0.5], [26.95, "minds/typing_fast.mp3", 0.55, 0.45],
  [27.4, "minds/sub_mid.wav", 0.85, 0.9], [27.75, "minds/can_gulp.mp3", 0.8, 0.5], [28.2, "minds/can_crush.mp3", 0.9, 0.7], [28.45, "minds/typing_fast.mp3", 0.6, 2.0],
  [30.45, "minds/sub_mid.wav", 0.9, 0.9], [30.8, "minds/typing_fast.mp3", 0.65, 1.45], [32.25, "minds/heart_fast.wav", 0.8, 1.05],
  [33.3, "minds/sub_big.wav", 1.0, 1.5], [33.56, "minds/chair_fall.mp3", 0.8, 1.2], [33.95, "mindset/real_land.wav", 0.5, 0.5], [34.42, "mindset/real_land.wav", 0.45, 0.5],
  [34.5, "minds/door_creak.mp3", 0.7, 1.0], [35.6, "minds/mug_shatter.mp3", 0.9, 1.2],
  [36.5, "minds/sub_mid.wav", 0.8, 0.9], [37.5, "minds/sub_mid.wav", 0.8, 0.9], [38.9, "minds/sub_big.wav", 0.9, 1.5],
  ...PAYS.map(([t], i) => [t, `minds/pay_p${PITCH[i]}.wav`, 0.75 + i * 0.04, 0.9] as [number, string, number, number]),
];
const Sound: React.FC = () => (
  <>
    {SFX.map(([t, file, vol, dur], i) => {
      const a = rf(t), d = Math.max(1, rf(t + dur) - a);
      return <Sequence key={i} from={a} durationInFrames={d}><Audio src={staticFile(`sfx/${file}`)} volume={vol} /></Sequence>;
    })}
  </>
);

/* ───────── импакт-кадры: 2 кадра белого с чёрным силуэтом + 2 кадра инверсии ───────── */
const IMPACTS = [2.05, 14.95, 24.5];
const impactMode = (frame: number): "w" | "b" | null => {
  for (const t of IMPACTS) { const r0 = rf(t); if (frame >= r0 && frame < r0 + 2) return "w"; if (frame >= r0 + 2 && frame < r0 + 4) return "b"; }
  return null;
};

/* ───────── кадр ───────── */
export const Minds01: React.FC = () => {
  const frame = useCurrentFrame();
  const tf = W.story(frame / VT), ts = tf / SEC;
  const cam = camAt(ts, frame);
  const hs = heroAt(ts), dd = dadAt(ts), open = doorOpen(ts);
  const neon = neonAt(ts), red = redAt(ts), ca = caAt(ts), vig = kv(ts, VIG), dark = kv(ts, DARK), imp = impactMode(frame);
  const heroCol = mixHex(mixHex(DEAD, HERO, clamp(neon, 0, 1)), "#ff2b2b", red * 0.85);
  const rel = heroAt(14.79), relHand = handPos(rel.pose, rel.x, rel.y, rel.face, SC);
  const hCap = heroAt(18.55), capFrom = headPos(hCap.pose, hCap.x, hCap.y, 1, SC);
  const phoneFloor = (ts >= 19.8 && ts < 22.62) || (ts >= 23.78 && ts < 25.0), phoneLit = ts > 21.7 && ts < 22.62;
  const chairX = ts < 13.95 || ts >= 25.0 ? 470 : lerp(470, 405, eo((ts - 13.95) / 0.3));
  const sink = ts > 3.56 && ts < 3.85 ? 6 * Math.sin(((ts - 3.56) / 0.29) * Math.PI) : 0;
  const tip = ts < 33.56 ? 0 : Math.min(1, ei((ts - 33.56) / 0.3) * 1.0);
  const mc = monColor(ts);
  const dadHand = handPos(dd.pose, dd.x, dd.y, dd.face, DSC), mugU = clamp((ts - 35.45) / 0.2, 0, 1);
  const hc = headPos(hs.pose, hs.x, hs.y, hs.face, SC);
  const world = `translate(${540 + cam.sx} ${960 + cam.sy}) rotate(${cam.rot}) scale(${cam.z}) translate(${-cam.cx} ${-cam.cy})`;
  const inner = lerp(0.6, 0.16, clamp((vig - 0.42) / 0.55, 0, 1));
  const heroStick = (col: string, glow: number, op = 1, dx = 0) => (
    <Stick x={hs.x + dx} y={hs.y} pose={hs.pose} face={hs.face} sc={SC} color={col} glow={glow} opacity={op} t={tf} wear={hs.wear} faceless gearRot={hs.gr}
      emo={{ tremble: hs.trem ?? 0 }} holdF={op === 1 && glow > 0 ? holdNode(hs.hold ?? null, ts) : undefined} live={hs.live ?? 1} liveSpeed={hs.ls ?? 1} />
  );
  return (
    <AbsoluteFill style={{ background: "#07090d" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ display: "block" }}>
        <defs>
          <radialGradient id="m1mon" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={mc} stopOpacity={0.32} /><stop offset="1" stopColor={mc} stopOpacity={0} /></radialGradient>
          <radialGradient id="m1ph" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#bfe3ff" stopOpacity={0.4} /><stop offset="1" stopColor="#bfe3ff" stopOpacity={0} /></radialGradient>
          <radialGradient id="m1halo" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={heroCol} stopOpacity={0.5} /><stop offset="1" stopColor={heroCol} stopOpacity={0} /></radialGradient>
          <radialGradient id="m1vig" cx="0.5" cy="0.47" r="0.75"><stop offset={inner} stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={vig} /></radialGradient>
          <clipPath id="m1door"><rect x={72} y={600} width={91} height={FL - 598} /></clipPath>
        </defs>
        <g transform={world}>
          <Room ts={ts} />
          {open > 0.02 && (
            <g clipPath="url(#m1door)">
              <Stick x={dd.x} y={dd.y} pose={dd.pose} face={dd.face} sc={DSC} color={DADC} glow={0.3} t={tf} wear={null} faceless liveSpeed={dd.ls}
                holdF={dd.mug ? { node: <g><rect x={-8} y={-6} width={16} height={20} rx={2} fill="#e8edf3" stroke="#0a0d12" strokeWidth={1.6} /><text y={8} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={6} fill={C.red}>#1 DAD</text></g>, level: true } : undefined} />
            </g>
          )}
          <DoorPanel open={open} />
          {ts > 35.45 && ts < 36.6 && (mugU < 1
            ? <rect x={dadHand.x - 8} y={lerp(dadHand.y, FL - 20, ei(mugU)) - 6} width={16} height={20} rx={2} fill="#e8edf3" stroke="#0a0d12" strokeWidth={1.6} />
            : [0, 1, 2, 3, 4].map((i) => <rect key={i} x={dadHand.x - 16 + i * 8 + eo((ts - 35.65) / 0.3) * 18 * (i - 2)} y={FL - 6} width={6} height={4} fill="#e8edf3" />))}
          <Chair x={chairX} tip={tip} sink={sink} />
          <Desk ts={ts} />
          <ellipse cx={600} cy={830} rx={190} ry={150} fill="url(#m1mon)" />
          {phoneFloor && <g><rect x={340} y={FL - 5} width={22} height={5} rx={1.5} fill="#0b0e13" stroke="#55606f" strokeWidth={1} />{phoneLit && <ellipse cx={351} cy={FL - 40} rx={70} ry={70} fill="url(#m1ph)" />}</g>}
          {ts > 22.62 && ts < 23.78 && <ellipse cx={hc.x + 10} cy={hc.y + 14} rx={70} ry={70} fill="url(#m1ph)" />}
          <ellipse cx={(hs.x + hc.x) / 2} cy={(hs.y + hc.y) / 2} rx={95} ry={140} fill="url(#m1halo)" opacity={0.55 * clamp(neon, 0, 2.2) / 2.2} />
          {ca > 0 && heroStick("#ff1f4b", 0, 0.55, ca)}
          {ca > 0 && heroStick("#22e6ff", 0, 0.55, -ca)}
          {heroStick(heroCol, clamp(neon, 0.05, 2.2))}
          <KbFlight ts={ts} from={relHand} />
          <CapFall ts={ts} from={capFrom} />
          <CanFly ts={ts} />
          <Sparks ts={ts} />
          {ts > 24.5 && ts < 25.3 && <path d={`M 606 650 L 764 650 L ${hs.x + 60} ${FL} L ${hs.x - 80} ${FL} Z`} fill="#ffc070" opacity={0.2 * Math.sin(Math.PI * clamp((ts - 24.5) / 0.8, 0, 1))} />}
          {imp && (
            <g>
              <rect x={-3000} y={-3000} width={8000} height={8000} fill={imp === "w" ? "#ffffff" : "#000000"} />
              <Stick x={hs.x} y={hs.y} pose={hs.pose} face={hs.face} sc={SC} color={imp === "w" ? "#000" : "#fff"} glow={0} t={tf} wear={null} faceless live={0} />
              {open > 0.02 && <Stick x={dd.x} y={dd.y} pose={dd.pose} face={dd.face} sc={DSC} color={imp === "w" ? "#000" : "#fff"} glow={0} t={tf} wear={null} faceless live={0} />}
              {ts > 14.9 && ts < 15.1 && <g transform={`translate(${IMP.x} ${IMP.y})`}>{Array.from({ length: 10 }, (_, i) => <line key={i} x1={0} y1={0} x2={Math.cos(i * 0.63) * 60} y2={Math.sin(i * 0.63) * 60} stroke={imp === "w" ? "#000" : "#fff"} strokeWidth={4} />)}</g>}
            </g>
          )}
        </g>
        <rect x={0} y={0} width={1080} height={1920} fill="#000" opacity={dark} />
        <rect x={0} y={0} width={1080} height={1920} fill="url(#m1vig)" />
        {red > 0.05 && <rect x={0} y={0} width={1080} height={1920} fill="#ff1a1a" opacity={0.12 * red} />}
        <Overlay ts={ts} />
      </svg>
      <Sound />
    </AbsoluteFill>
  );
};
