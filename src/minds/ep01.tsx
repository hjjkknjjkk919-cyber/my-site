/** 5 MINDS · EP 01 — MOTIVATION: «DAD SAID I CAN'T MAKE $1,000 WITH AI IN 7 DAYS». Один герой, одна комната, 7 дней.
 * Хук: папа ржёт в дверях → «WATCH ME!!!». День 1 — эйфория, день 2 — лимит ИИ за $200 (удар по столу), день 3 — ошибки,
 * клавиатура в шкаф, сползает по шкафу, кепка падает. День 4 — сообщение мамы, кепка задом наперёд, «I'M NOT DONE!!!» = дроп фонка.
 * Дни 5–7 — гринд, счётчик $ растёт; 23:59 — $1,010. Папа роняет кружку. Цитата + вопрос.
 * 60 fps; сюжетное время в секундах (ts) через варп слоумо; мир — в своих координатах, камера = translate·rotate·scale. */
import React from "react";
import { AbsoluteFill, Audio, Sequence, random, spring, staticFile, useCurrentFrame } from "remotion";
import { C, Emo, FONT, P, Pose, R, RUN, Stick, WALK, Wear, clamp, cycle, handPos, lerp, mix, mixHex, onGround, parse, track } from "../mindset/kit";
import { CAST, NameTag, VT, ekeys, lkeys, makeWarp, sm } from "./core";

/* ───────── время ───────── */
const SEC = 30;
const T = (s: number) => s * SEC;
const END = 41.8;
const W = makeWarp([{ a: T(15.12), b: T(15.5), rate: 0.33, ramp: 5 }, { a: T(33.42), b: T(33.86), rate: 0.35, ramp: 6 }], T(END));
export const MINDS01_FRAMES = Math.ceil(W.end * VT);
type K = [number, number][];

/* ───────── мир ───────── */
const FL = 1000, SEAT = 945, SC = 1, DSC = 1.12;
const HERO = CAST.motivation.color, DADC = "#a6afbb";
const gy = (p: Pose, sc = SC) => onGround(p, FL, sc);
type Up = Omit<Pose, "lF" | "lB">;
const sit = (p: Up): Pose => ({ ...p, lF: [88, 92], lB: [82, 88] });
const flo = (p: Up): Pose => ({ ...p, lF: [128, 142], lB: [120, 136] });
const std = (p: Up): Pose => ({ ...p, lF: [4, 2], lB: [-4, 2] });

const Q = {
  slump0: std({ lean: 2, head: 4, aF: [6, 12], aB: [-6, 12] }),
  slump: std({ lean: 12, head: 24, aF: [0, 8], aB: [-6, 8] }),
  clench: { lean: 6, head: 2, aF: [12, 85], aB: [6, 85], lF: [10, 6], lB: [-12, 6] },
  watch: { lean: 16, head: -12, aF: [78, 100], aB: [-24, 70], lF: [20, 8], lB: [-18, 6] },
  hop: { lean: 2, head: -4, aF: [50, 50], aB: [36, 50], lF: [70, 90], lB: [60, 90] },
  knuckle: sit({ lean: 6, head: 6, aF: [96, 45], aB: [90, 45] }),
  type1: sit({ lean: 15, head: 10, aF: [74, 58], aB: [64, 64] }),
  type2: sit({ lean: 15, head: 12, aF: [82, 48], aB: [70, 56] }),
  typeH1: sit({ lean: 20, head: 14, aF: [70, 64], aB: [60, 72] }),
  typeH2: sit({ lean: 22, head: 17, aF: [86, 46], aB: [74, 52] }),
  smug: sit({ lean: -10, head: -8, aF: [160, 115], aB: [150, 115] }),
  shock: sit({ lean: -14, head: -10, aF: [46, 26], aB: [38, 26] }),
  phoneSit: sit({ lean: 4, head: 20, aF: [48, 108], aB: [26, 60] }),
  fistsUp: sit({ lean: -6, head: -14, aF: [168, 35], aB: [160, 35] }),
  slam: sit({ lean: 22, head: 16, aF: [108, 6], aB: [102, 6] }),
  handsHead: sit({ lean: 30, head: 28, aF: [80, 115], aB: [74, 115] }),
  reachDesk: { lean: 42, head: 14, aF: [100, 20], aB: [92, 20], lF: [12, 8], lB: [-6, 6] },
  liftOver: { lean: -10, head: -14, aF: [172, 30], aB: [164, 30], lF: [8, 4], lB: [-12, 4] },
  throwA: { lean: 26, head: 8, aF: [76, 0], aB: [24, 30], lF: [28, 10], lB: [-20, 10] },
  pant: { lean: 20, head: 16, aF: [6, 22], aB: [-2, 22], lF: [12, 6], lB: [-12, 6] },
  phoneStand: std({ lean: 6, head: 24, aF: [52, 108], aB: [-4, 14] }),
  slumpPh: std({ lean: 6, head: 22, aF: [8, 24], aB: [-6, 10] }),
  bump: std({ lean: -5, head: -6, aF: [4, 14], aB: [-8, 14] }),
  headBack: std({ lean: -2, head: -26, aF: [4, 10], aB: [-6, 10] }),
  floorSit: flo({ lean: 2, head: 12, aF: [10, 16], aB: [4, 16] }),
  floorSit2: flo({ lean: 8, head: 22, aF: [16, 20], aB: [10, 20] }),
  floorHug: { lean: 28, head: 40, aF: [70, 64], aB: [64, 64], lF: [128, 142], lB: [120, 136] },
  reachSide: flo({ lean: 22, head: 30, aF: [30, 10], aB: [64, 64] }),
  floorPhone: flo({ lean: 12, head: 18, aF: [62, 106], aB: [50, 70] }),
  reachFwd: { lean: 46, head: 20, aF: [110, 0], aB: [70, 60], lF: [120, 140], lB: [112, 132] },
  capOn: flo({ lean: 4, head: 10, aF: [168, 115], aB: [56, 64] }),
  kneelR: { lean: 26, head: 10, aF: [40, 30], aB: [20, 30], lF: [85, 95], lB: [-5, 85] },
  power: { lean: 10, head: -4, aF: [16, 84], aB: [10, 84], lF: [14, 4], lB: [-14, 4] },
  phoneEar: std({ lean: 4, head: 2, aF: [150, 115], aB: [-4, 14] }),
  fistPump: { lean: -4, head: -14, aF: [172, 18], aB: [30, 90], lF: [40, 80], lB: [-6, 60] },
  chug: sit({ lean: -14, head: -26, aF: [140, 112], aB: [30, 40] }),
  stareA: sit({ lean: 28, head: 6, aF: [98, 40], aB: [72, 60] }),
  stareB: sit({ lean: 28, head: 6, aF: [104, 30], aB: [72, 60] }),
  cheerAir: { lean: -4, head: -16, aF: [160, 22], aB: [150, 22], lF: [50, 90], lB: [30, 80] },
  showPhone: std({ lean: 4, head: -4, aF: [98, 8], aB: [-6, 14] }),
  dadLaugh: std({ lean: -12, head: -22, aF: [70, 95], aB: [24, 112] }),
  dadStand: std({ lean: 0, head: 2, aF: [62, 95], aB: [-4, 14] }),
  dadShock: std({ lean: -8, head: -8, aF: [40, 30], aB: [-10, 30] }),
} satisfies Record<string, Pose>;

const blend = (a: Pose, b: Pose, ts: number, t0: number, d: number) => mix(a, b, sm((ts - t0) / d));
const legs = (up: Pose, lg: Pose): Pose => ({ ...up, lF: lg.lF, lB: lg.lB });
const typing = (ts: number, hard: boolean, period: number) => cycle(ts, hard ? [Q.typeH1, Q.typeH2] : [Q.type1, Q.type2], period);

type HoldK = "kb" | "phone" | "can" | "cap" | null;
type HS = { x: number; y: number; pose: Pose; face: number; hold?: HoldK; wear: Wear; live?: number; ls?: number };
const wearAt = (ts: number): Wear => (ts < 19.3 ? "cap" : ts < 24.55 ? null : "capb");

/** Герой по сюжетному времени (сек). */
const heroAt = (ts: number): HS => {
  const wear = wearAt(ts);
  const S = (pose: Pose, hold: HoldK = null, x = 480): HS => ({ x, y: SEAT, pose, face: 1, hold, wear });
  if (ts < 3.15) { // хук: унижение → кулаки → «WATCH ME»
    const pose = track(ts, [[0, Q.slump0], [0.8, Q.slump], [1.6, Q.slump], [1.82, Q.clench], [2.04, Q.clench], [2.18, Q.watch], [2.95, Q.watch], [3.15, P.stand]]);
    return { x: 330, y: gy(pose), pose, face: ts < 3.02 ? -1 : 1, wear, ls: ts > 1.7 && ts < 2.2 ? 3 : 1 };
  }
  if (ts < 3.75) { const pose = cycle(ts, RUN, 0.42); return { x: lerp(330, 455, sm((ts - 3.15) / 0.6)), y: gy(pose), pose, face: 1, wear }; }
  if (ts < 4.05) { // прыжок в кресло
    const u = (ts - 3.75) / 0.3, e = sm(u), pose = track(ts, [[3.75, RUN[1]], [3.88, Q.hop], [4.05, Q.knuckle]]);
    return { x: lerp(455, 480, e), y: lerp(gy(RUN[1]), SEAT, e) - 34 * Math.sin(Math.PI * u), pose, face: 1, wear };
  }
  if (ts < 4.45) return S(track(ts, [[4.05, Q.knuckle], [4.2, Q.type1], [4.3, Q.knuckle], [4.45, Q.typeH1]]));
  if (ts < 8.3) return S(blend(typing(ts, true, 0.16), Q.smug, ts, 7.7, 0.3));
  if (ts < 9.1) return S(blend(Q.smug, typing(ts, false, 0.26), ts, 8.3, 0.25));
  if (ts < 12.6) { // день 2: лимит → баланс → кулаки → удар → голова в руках
    const pose = track(ts, [[9.1, Q.type1], [9.22, Q.shock], [9.85, Q.shock], [10.0, Q.phoneSit], [10.3, Q.phoneSit], [10.62, Q.fistsUp], [10.76, Q.fistsUp], [10.85, Q.slam], [11.3, Q.slam], [11.75, Q.handsHead], [12.6, Q.handsHead]]);
    return S(pose, ts > 9.9 && ts < 10.32 ? "phone" : null);
  }
  if (ts < 14.6) return S(blend(Q.handsHead, typing(ts, true, 0.12), ts, 12.6, 0.2));
  if (ts < 16.6) { // встаёт, хватает клавиатуру, бросок
    const pose = track(ts, [[14.6, Q.typeH1], [14.75, Q.reachDesk], [14.85, Q.reachDesk], [15.1, Q.liftOver], [15.18, Q.liftOver], [15.32, Q.throwA], [15.6, Q.throwA], [16.0, Q.pant], [16.6, Q.pant]]);
    const up = sm((ts - 14.6) / 0.15);
    return { x: lerp(480, 470, up) - 25 * sm((ts - 15.15) / 0.3), y: lerp(SEAT, gy(pose), up), pose, face: ts < 14.95 ? 1 : -1, hold: ts > 14.78 && ts < 15.3 ? "kb" : null, wear, ls: ts > 15.6 ? 3 : 1 };
  }
  if (ts < 17.8) { // СМС от папы
    const pose = track(ts, [[16.6, Q.pant], [16.85, Q.phoneStand], [17.55, Q.phoneStand], [17.8, Q.slumpPh]]);
    return { x: 445, y: gy(pose), pose, face: ts < 17.68 ? -1 : 1, hold: ts > 16.72 ? "phone" : null, wear, ls: 2 };
  }
  if (ts < 18.95) { // пятится к шкафу
    const pose = legs(Q.slumpPh, cycle(-ts, WALK, 1.1));
    return { x: lerp(445, 322, sm((ts - 17.8) / 1.15)), y: gy(pose), pose, face: 1, hold: "phone", wear, ls: 0.6 };
  }
  if (ts < 19.6) { const pose = track(ts, [[18.95, Q.slumpPh], [19.05, Q.bump], [19.3, Q.headBack], [19.6, Q.headBack]]); return { x: 322, y: gy(pose), pose, face: 1, hold: "phone", wear, live: 0.5 }; }
  if (ts < 20.75) { // сползает по шкафу: медленно, потом колени сдаются
    const u = clamp((ts - 19.6) / 1.15, 0, 1), c = 1 - Math.cos((u * Math.PI) / 2), pose = mix(Q.headBack, Q.floorSit, c);
    return { x: 322, y: gy(pose), pose, face: 1, hold: ts < 20.45 ? "phone" : null, wear, live: 0.3 };
  }
  if (ts < 22.4) { const pose = track(ts, [[20.75, Q.floorSit], [20.9, Q.floorSit2], [21.5, Q.floorHug], [22.4, Q.floorHug]]); return { x: 322, y: gy(pose), pose, face: 1, wear, live: 1.4, ls: 1.8 }; }
  if (ts < 24.6) { // мама: телефон → кепка задом наперёд
    const pose = track(ts, [[22.4, Q.floorHug], [22.9, Q.reachSide], [23.05, Q.reachSide], [23.35, Q.floorPhone], [24.0, Q.floorPhone], [24.3, Q.reachFwd], [24.38, Q.reachFwd], [24.6, Q.capOn]]);
    return { x: 322, y: gy(pose), pose, face: 1, hold: ts > 22.95 && ts < 24.05 ? "phone" : ts > 24.36 && ts < 24.55 ? "cap" : null, wear, live: 0.7 };
  }
  if (ts < 25.45) { const pose = track(ts, [[24.6, Q.capOn], [24.78, Q.kneelR], [24.98, Q.power], [25.45, Q.power]]); return { x: lerp(322, 336, sm((ts - 24.6) / 0.4)), y: gy(pose), pose, face: 1, wear, ls: 2.5 }; }
  if (ts < 27.2) return S(typing(ts, true, 0.1));
  if (ts < 28.8) { // звонок клиенту, шагает с телефоном у уха → «FIRST CLIENT!!!»
    if (ts < 27.38) { const pose = blend(Q.typeH1, Q.phoneEar, ts, 27.2, 0.18); return { x: lerp(480, 470, sm((ts - 27.2) / 0.18)), y: lerp(SEAT, gy(Q.phoneEar), sm((ts - 27.2) / 0.18)), pose, face: 1, hold: "phone", wear }; }
    if (ts < 28.05) { const pose = legs(Q.phoneEar, ts < 27.95 ? cycle(ts, WALK, 0.6) : Q.phoneEar); return { x: lerp(470, 400, sm((ts - 27.38) / 0.6)), y: gy(pose), pose, face: -1, hold: "phone", wear }; }
    const u = clamp((ts - 28.05) / 0.4, 0, 1), pose = track(ts, [[28.05, Q.phoneEar], [28.15, Q.fistPump], [28.4, Q.fistPump], [28.6, P.cheer], [28.8, P.cheer]]);
    return { x: 400, y: gy(pose) - 48 * Math.sin(Math.PI * u), pose, face: -1, hold: ts < 28.6 ? "phone" : null, wear };
  }
  if (ts < 31.0) return S(ts < 29.35 ? Q.chug : blend(Q.chug, typing(ts, true, 0.1), ts, 29.35, 0.15), ts < 29.35 ? "can" : null);
  if (ts < 33.82) return S(ts < 32.6 ? typing(ts, true, 0.11) : blend(typing(ts, true, 0.11), cycle(ts, [Q.stareA, Q.stareB], 0.34), ts, 32.6, 0.2));
  if (ts < 34.95) { // взрыв из кресла, два прыжка
    const j1 = clamp((ts - 33.82) / 0.45, 0, 1), j2 = clamp((ts - 34.45) / 0.32, 0, 1);
    const pose = track(ts, [[33.82, Q.stareA], [33.95, Q.cheerAir], [34.22, Q.cheerAir], [34.3, P.cheer], [34.45, P.cheer], [34.55, Q.cheerAir], [34.75, P.cheer]]);
    const y0 = lerp(SEAT, gy(P.cheer), sm(j1 * 2));
    return { x: lerp(480, 470, j1), y: y0 - 80 * Math.sin(Math.PI * j1) - 45 * Math.sin(Math.PI * j2), pose, face: 1, wear };
  }
  // финал: к папе с телефоном
  const walkU = clamp((ts - 35.15) / 0.65, 0, 1);
  const up = blend(P.cheer, Q.showPhone, ts, 34.95, 0.25), pose = walkU > 0 && walkU < 1 ? legs(up, cycle(ts, WALK, 0.55)) : up;
  return { x: lerp(470, 330, sm(walkU)), y: gy(pose), pose, face: ts < 35.05 ? 1 : -1, hold: ts > 35.1 ? "phone" : null, wear };
};

/** Папа: ржёт в дверях → уходит; в финале роняет кружку. */
const dadAt = (ts: number) => {
  if (ts < 2.7) {
    const pose = track(ts, [[0, Q.dadLaugh], [2.1, Q.dadLaugh], [2.25, Q.dadStand], [2.7, Q.dadStand]]);
    return { x: 118, y: gy(pose, DSC) - (ts < 2.15 ? Math.abs(Math.sin(ts * 11)) * 4 : 0), pose, face: 1, mug: true, ls: ts < 2.15 ? 4 : 1 };
  }
  if (ts < 3.2) { const pose = legs(Q.dadStand, cycle(ts, WALK, 0.6)); return { x: lerp(118, 40, sm((ts - 2.7) / 0.5)), y: gy(pose, DSC), pose, face: -1, mug: true, ls: 1 }; }
  const pose = ts < 35.9 ? Q.dadStand : blend(Q.dadStand, Q.dadShock, ts, 35.9, 0.15);
  return { x: 118, y: gy(pose, DSC), pose, face: 1, mug: ts < 35.9, ls: 1 };
};
const doorOpen = (ts: number) => (ts < 2.85 ? 1 : ts < 34.95 ? 1 - sm((ts - 2.85) / 0.2) : sm((ts - 34.95) / 0.25));

/* ───────── эмоции ───────── */
type EK = [number, Emo][];
const DEF: Required<Emo> = { lid: 0.08, brow: 0, mouth: 0, open: 0, wide: 0, bags: 0, red: 0, tear: 0, sweat: 0, blood: 0, tremble: 0, look: 0 };
const em = (ts: number, keys: EK): Emo => {
  const get = (e: Emo) => ({ ...DEF, ...e });
  if (ts <= keys[0][0]) return get(keys[0][1]);
  for (let i = 0; i < keys.length - 1; i++) {
    const [a, ea] = keys[i], [b, eb] = keys[i + 1];
    if (ts < b) {
      const d = Math.min(0.25, b - a), u = sm((ts - (b - d)) / d), A = get(ea), B = get(eb);
      return Object.fromEntries((Object.keys(DEF) as (keyof Emo)[]).map((k) => [k, lerp(A[k] as number, B[k] as number, u)])) as Emo;
    }
  }
  return get(keys[keys.length - 1][1]);
};
const HEMO: EK = [
  [0, { brow: -0.3, mouth: -0.4, look: -0.2 }], [0.8, { brow: -0.7, mouth: -0.6, lid: 0.35, look: -0.8 }], [1.6, { brow: -0.7, mouth: -0.6, lid: 0.35, look: -0.8 }],
  [1.82, { brow: 1, mouth: -0.7, lid: 0.2, tremble: 0.7 }], [2.15, { brow: 1, open: 1, wide: 0.2, tremble: 0.3 }], [2.95, { brow: 0.8, mouth: 0.3 }],
  [3.3, { brow: 0.6, mouth: 0.9, wide: 0.4 }], [4.5, { brow: 0.8, open: 0.8, wide: 0.5 }], [5.5, { brow: 0.6, mouth: 0.9, wide: 0.4 }],
  [6.25, { open: 0.8, wide: 0.5, brow: 0.8 }], [7.3, { mouth: 1, lid: 0.3, brow: 0.3 }], [8.3, { mouth: 0.4 }],
  [9.15, { wide: 1, open: 0.35, brow: -0.2 }], [9.9, { brow: -0.6, mouth: -0.7, lid: 0.2 }], [10.3, { brow: 1, mouth: -0.8, tremble: 0.5 }],
  [10.86, { brow: 1, open: 1, tremble: 0.4, red: 0.3 }], [11.5, { brow: -0.6, mouth: -0.6, lid: 0.5 }],
  [12.6, { brow: 0.6, mouth: -0.4, sweat: 0.4 }], [13.45, { brow: 1, open: 0.9, sweat: 0.8, tremble: 0.5, red: 0.4 }],
  [14.6, { brow: 1, open: 1, tremble: 0.7, red: 0.6, sweat: 0.8 }], [15.6, { brow: 0.8, open: 0.6, sweat: 0.8, red: 0.6 }],
  [16.85, { brow: -0.8, mouth: -0.8, look: -0.6, red: 0.5 }], [18.0, { brow: -1, mouth: -0.9, lid: 0.45, look: -0.5, red: 0.6 }],
  [19.3, { brow: -1, mouth: -1, lid: 0.6, look: 0.8, red: 0.7 }], [20.8, { brow: -1, mouth: -1, lid: 0.75, tear: 1, red: 0.8, look: -1 }],
  [22.4, { brow: -1, mouth: -1, lid: 0.7, tear: 0.8, red: 0.7, look: -1 }], [23.3, { brow: -0.4, mouth: -0.4, lid: 0.3, tear: 1, red: 0.6, look: -0.5 }],
  [24.0, { brow: 0.2, mouth: 0.3, lid: 0.2, tear: 0.5, red: 0.4 }], [24.6, { brow: 1, mouth: -0.2, lid: 0.15, red: 0.3 }], [25.0, { brow: 1, open: 1, tremble: 0.3 }],
  [25.5, { brow: 1, mouth: 0.2, wide: 0.3, bags: 0.2 }], [27.3, { brow: 0.5, mouth: 0.8, bags: 0.3 }], [28.06, { open: 1, wide: 0.6, bags: 0.3 }],
  [28.9, { brow: 0.8, mouth: 0.4, bags: 0.5 }], [29.5, { brow: 1, open: 0.8, bags: 0.6 }], [31.0, { brow: 1, mouth: -0.2, bags: 0.8, red: 0.4 }],
  [32.6, { brow: 0.4, mouth: -0.4, wide: 0.7, bags: 0.8, red: 0.5, tremble: 0.3 }], [33.42, { wide: 1, open: 0.4, bags: 0.8, red: 0.5 }],
  [33.9, { open: 1, wide: 0.6, brow: 1, bags: 0.6 }], [35.0, { mouth: 1, brow: 0.5, bags: 0.5 }], [36.0, { mouth: 0.9, lid: 0.35, brow: 0.6, bags: 0.5 }],
];
const DEMO: EK = [[0, { lid: 0.8, open: 0.9, mouth: 1 }], [2.15, { wide: 0.6, open: 0.2 }], [2.55, { mouth: 0.6, lid: 0.4 }], [35.9, { mouth: 0.6, lid: 0.4 }], [36.1, { wide: 1, open: 0.9 }]];

/* ───────── камера ───────── */
const CAMX: K = [[0, 230], [1.6, 250], [2.15, 300], [3.0, 310], [3.5, 500], [4.4, 520], [7.8, 560], [8.3, 520], [10.8, 530], [11.6, 520], [12.6, 520], [14.5, 555], [14.8, 450], [15.5, 330], [16.2, 390], [17.6, 420], [19.0, 360], [21.5, 350], [24.4, 360], [25.2, 380], [25.45, 520], [27.15, 565], [27.3, 440], [28.75, 440], [28.85, 520], [30.95, 565], [31.05, 520], [33.35, 585], [33.8, 520], [34.9, 450], [35.8, 260], [END, 260]];
const CAMY: K = [[0, 870], [2.15, 850], [3.5, 880], [7.8, 890], [8.3, 880], [12.6, 880], [14.5, 890], [14.8, 870], [15.5, 890], [17.6, 880], [19.0, 900], [21.5, 925], [24.4, 925], [25.2, 880], [25.45, 880], [27.15, 888], [27.3, 870], [28.75, 870], [28.85, 882], [30.95, 890], [31.05, 882], [33.35, 882], [33.8, 860], [34.9, 870], [35.8, 870], [END, 870]];
const CAMZ: K = [[0, 2.27], [1.6, 2.54], [2.15, 3.06], [3.0, 2.86], [3.5, 2.6], [4.4, 2.73], [7.8, 3.7], [8.3, 2.79], [10.8, 3.06], [11.6, 2.86], [12.6, 2.73], [14.5, 3.7], [14.8, 2.6], [15.5, 2.54], [16.2, 2.73], [17.6, 2.79], [19.0, 3.06], [21.5, 3.58], [24.4, 3.7], [25.2, 3.06], [25.45, 2.73], [27.15, 3.7], [27.3, 2.67], [28.75, 2.79], [28.85, 2.86], [30.95, 3.7], [31.05, 2.86], [33.35, 3.7], [33.8, 2.54], [34.9, 2.41], [35.8, 2.27], [END, 2.41]];
const CAMR: K = [[0, 0], [10.8, 0], [10.9, -3], [11.8, 0], [13.6, 0], [14.4, 3], [15.6, 0], [25.4, 0], [25.5, -2], [27.1, 0], [30.0, 0], [30.9, 2], [31.0, 0], [33.8, 0], [33.9, -3], [34.6, 0]];
const SHAKES: [number, number][] = [[2.18, 9], [10.85, 16], [15.5, 14], [25.0, 9], [25.45, 14], [28.06, 6], [33.86, 16], [36.1, 6]];

/* ───────── свет и небо ───────── */
const DAYK: K = [[0, 0.25], [3.2, 0.25], [3.4, 0], [8.2, 0], [8.45, 1], [12.5, 1], [12.8, 0.45], [15.5, 0.2], [16.5, 0], [22.0, 0], [24.6, 0.55], [25.4, 0.7], [25.6, 1], [26.4, 0], [27.2, 1], [28.0, 0], [28.8, 1], [29.6, 0], [30.4, 1], [31.0, 0], [END, 0]];
const WARMK: K = [[0, 0.9], [3.2, 0.9], [3.4, 0], [22.0, 0], [24.6, 1], [25.4, 0.8], [25.6, 0], [END, 0]];
const RAINK: K = [[0, 0], [12.6, 0], [12.8, 1], [21.5, 1], [22.5, 0], [END, 0]];
const monColor = (ts: number) =>
  ts < 3.3 ? "#1c2636" : ts > 9.15 && ts < 10.05 ? "#f59e0b" : ts > 12.85 && ts < 21.6 ? "#e2403f" : ts >= 21.6 && ts < 25.45 ? "#1c2636" : ts >= 33.42 ? "#ffd36b" : "#6fb7ff";
const sadAt = (ts: number) => clamp(Math.min(sm((ts - 15.7) / 1.2), 1 - sm((ts - 24.4) / 0.6)), 0, 1);

/* ───────── реквизит ───────── */
const KbSide: React.FC<{ taped?: boolean }> = ({ taped }) => (
  <g>
    <rect x={-37} y={-8} width={74} height={8} rx={2.5} fill="#262c37" stroke="#0a0d12" strokeWidth={2} />
    {Array.from({ length: 11 }, (_, i) => <rect key={i} x={-33 + i * 6.2} y={-10.5} width={4.6} height={3} rx={1} fill="#3c4555" />)}
    {taped && <path d="M -14 -11 L 10 1 M 10 -11 L -14 1" stroke="#b9bec6" strokeWidth={5} strokeLinecap="square" opacity={0.92} />}
  </g>
);
const Phone: React.FC<{ lit?: number }> = ({ lit = 0.8 }) => (
  <g>
    <rect x={-6.5} y={-2} width={13} height={23} rx={3} fill="#0b0e13" stroke="#55606f" strokeWidth={1.4} />
    <rect x={-4.6} y={0.5} width={9.2} height={17} rx={1.5} fill="#bfe3ff" opacity={lit} />
  </g>
);
const CapProp: React.FC = () => (
  <g fill={C.gold} stroke="#7a4f0e" strokeWidth={2.5} strokeLinejoin="round">
    <path d="M -18 0 A 18 15 0 0 1 18 0 Z" />
    <path d="M 12 -2 L 34 1 L 33 5 L 12 3 Z" />
  </g>
);
const holdNode = (k: HoldK) => {
  if (k === "kb") return { node: <g transform="translate(0 -2)"><KbSide /></g>, level: true };
  if (k === "phone") return { node: <Phone /> };
  if (k === "can") return { node: <g><rect x={-5} y={-4} width={10} height={20} rx={2} fill="#14171d" stroke={C.gold} strokeWidth={1.6} /><path d="M 1 1 L -2 7 L 1 7 L -1 12" stroke={C.gold} strokeWidth={1.6} fill="none" /></g> };
  if (k === "cap") return { node: <g transform="translate(0 -6) scale(0.9)"><CapProp /></g>, level: true };
  return undefined;
};
const headPos = (p: Pose, x: number, y: number, face: number, sc: number) => {
  const L = (p.lean * Math.PI) / 180, H = ((p.lean + p.head) * Math.PI) / 180;
  return { x: x + face * sc * (Math.sin(L) * R.TO + Math.sin(H) * 28), y: y + sc * (-Math.cos(L) * R.TO - Math.cos(H) * 28) };
};

/* ───────── комната ───────── */
const CITY = Array.from({ length: 9 }, (_, i) => ({ x: 600 + i * 20 + random(`cx${i}`) * 6, w: 14 + random(`cw${i}`) * 10, h: 40 + random(`ch${i}`) * 90 }));
const Room: React.FC<{ ts: number }> = ({ ts }) => {
  const day = lkeys(ts, DAYK), warm = lkeys(ts, WARMK), rain = lkeys(ts, RAINK), open = doorOpen(ts);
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
      {/* стена и пол */}
      <rect x={-600} y={200} width={2200} height={FL - 200} fill="url(#m1wall)" />
      {Array.from({ length: 40 }, (_, i) => <line key={i} x1={-200 + i * 36} y1={200} x2={-200 + i * 36} y2={FL} stroke="#ffffff" strokeOpacity={0.018} strokeWidth={14} />)}
      <rect x={-600} y={FL} width={2200} height={900} fill="url(#m1floor)" />
      {[10, 24, 44, 72, 110, 160, 230, 330].map((d, i) => <line key={i} x1={-600} y1={FL + d} x2={1600} y2={FL + d} stroke="#000" strokeOpacity={0.28} strokeWidth={2} />)}
      {Array.from({ length: 26 }, (_, i) => { const x0 = -400 + i * 70; return <line key={i} x1={x0} y1={FL} x2={540 + (x0 - 540) * 3.2} y2={FL + 700} stroke="#000" strokeOpacity={0.18} strokeWidth={2} />; })}
      <rect x={-600} y={FL - 12} width={2200} height={12} fill="#0b0e14" />
      <ellipse cx={470} cy={1040} rx={250} ry={34} fill="#231d30" stroke="#3a2f4d" strokeWidth={3} />
      {/* окно: небо, город, дождь */}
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
          return <line key={i} x1={x} y1={y} x2={x - 4} y2={y + 14} stroke="#c9dcff" strokeWidth={1.4} opacity={0.45 * rain} />;
        })}
      </g>
      <rect x={603} y={643} width={164} height={184} fill="none" stroke="#0a0d12" strokeWidth={8} />
      <line x1={685} y1={643} x2={685} y2={827} stroke="#0a0d12" strokeWidth={5} />
      <line x1={603} y1={735} x2={767} y2={735} stroke="#0a0d12" strokeWidth={5} />
      <rect x={592} y={826} width={186} height={8} fill="#141922" />
      <path d="M 580 630 Q 596 730 588 840 L 600 840 Q 606 730 604 630 Z" fill="#2a2140" />
      <path d="M 790 630 Q 774 730 782 840 L 770 840 Q 764 730 766 630 Z" fill="#2a2140" />
      {winLight > 0.02 && <path d={`M 606 826 L 764 826 L ${820 - warm * 300} 1000 L ${560 - warm * 300} 1000 Z`} fill="url(#m1beam)" opacity={winLight} />}
      {/* полка */}
      <rect x={515} y={600} width={250} height={7} fill="#3a2b20" />
      {[["#8a3b3b", 14, 30], ["#2f5d7c", 11, 26], ["#c58a2b", 13, 32], ["#4a4f63", 10, 24], ["#6a3f6f", 12, 28]].map(([c, w, h], i) => (
        <rect key={i} x={525 + i * 15} y={600 - (h as number)} width={w as number} height={h as number} fill={c as string} opacity={0.75} />
      ))}
      <path d="M 720 600 L 714 584 L 742 584 L 736 600 Z" fill="#5b3d2a" />
      <path d="M 728 584 Q 716 560 722 548 M 728 584 Q 736 556 748 552 M 728 584 Q 726 566 732 554" stroke="#3f7d4f" strokeWidth={4} fill="none" strokeLinecap="round" />
      {/* постер DREAM BIG */}
      <rect x={392} y={668} width={78} height={104} fill="#16233b" stroke="#0a0d12" strokeWidth={3} />
      <path d="M 431 690 Q 442 708 438 728 L 424 728 Q 420 708 431 690 Z" fill={C.gold} opacity={0.85} />
      <path d="M 424 724 L 416 736 L 424 732 Z M 438 724 L 446 736 L 438 732 Z" fill={C.gold} opacity={0.85} />
      <text x={431} y={756} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={11} fill={C.gold} letterSpacing={1}>DREAM BIG</text>
      {/* шкаф */}
      <rect x={205} y={630} width={106} height={FL - 630} fill="#211915" stroke="#0a0d12" strokeWidth={3} />
      <rect x={200} y={622} width={116} height={12} fill="#2b211b" stroke="#0a0d12" strokeWidth={2} />
      <line x1={258} y1={640} x2={258} y2={FL - 14} stroke="#0a0d12" strokeWidth={3} />
      <rect x={248} y={790} width={4} height={26} rx={2} fill="#7d6a52" /><rect x={264} y={790} width={4} height={26} rx={2} fill="#7d6a52" />
      <line x1={308} y1={632} x2={308} y2={FL} stroke="#3b2f27" strokeWidth={3} />
      {ts > 15.5 && ts < 25.45 && <path d="M 262 828 L 272 818 L 268 834 L 282 830 M 262 828 L 254 842" stroke="#0a0d12" strokeWidth={2} fill="none" />}
      {/* дверь и коридор */}
      <rect x={72} y={702} width={91} height={FL - 702} fill="url(#m1hall)" />
      <circle cx={118} cy={712} r={30} fill="#ffcf7a" opacity={0.18} />
      <rect x={64} y={694} width={107} height={FL - 694} fill="none" stroke="#2b2119" strokeWidth={9} />
      {open > 0.02 && <path d={`M 72 ${FL} L 163 ${FL} L ${330} ${FL + 300} L ${-60} ${FL + 300} Z`} fill="#ffcf7a" opacity={0.08 * open} />}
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
const Chair: React.FC<{ x: number; tip: number }> = ({ x, tip }) => (
  <g transform={`rotate(${-80 * tip} ${x - 34} ${FL})`}>
    {[-26, 0, 26].map((d) => <line key={d} x1={x} y1={988} x2={x + d} y2={FL - 6} stroke="#11151c" strokeWidth={5} strokeLinecap="round" />)}
    {[-26, 0, 26].map((d) => <circle key={`w${d}`} cx={x + d} cy={FL - 4} r={4} fill="#0a0d12" />)}
    <rect x={x - 3.5} y={955} width={7} height={34} fill="#1a1f28" />
    <rect x={x - 34} y={947} width={68} height={11} rx={5} fill="#232a36" stroke="#0a0d12" strokeWidth={2} />
    <path d={`M ${x - 30} 952 L ${x - 40} 862 Q ${x - 41} 852 ${x - 32} 852 L ${x - 26} 852 L ${x - 20} 950 Z`} fill="#232a36" stroke="#0a0d12" strokeWidth={2} />
  </g>
);
const Desk: React.FC<{ ts: number }> = ({ ts }) => {
  const mc = monColor(ts), slamK = ts > 10.85 && ts < 11.25 ? Math.sin(((ts - 10.85) / 0.4) * Math.PI) : 0;
  const jit = (ts > 4.45 && ts < 7.7) || (ts > 12.6 && ts < 14.6) || (ts > 25.45 && ts < 27.2) || (ts > 29.35 && ts < 32.6) ? (random(`kj${Math.floor(ts * 30)}`) - 0.5) * 1.6 : 0;
  const kbOnDesk = ts < 14.78 || ts >= 25.45;
  return (
    <g>
      <rect x={512} y={896} width={8} height={FL - 896} fill="#241b14" />
      <rect x={705} y={896} width={95} height={FL - 896} fill="#2c2119" stroke="#0a0d12" strokeWidth={2} />
      {[912, 942, 972].map((y) => <g key={y}><line x1={710} y1={y + 22} x2={795} y2={y + 22} stroke="#0a0d12" strokeWidth={2} /><rect x={744} y={y + 8} width={18} height={3} rx={1.5} fill="#7d6a52" /></g>)}
      <rect x={505} y={888} width={300} height={10} fill="#3b2d22" stroke="#0a0d12" strokeWidth={2} />
      <line x1={507} y1={889} x2={803} y2={889} stroke="#6b543e" strokeWidth={2} />
      {/* монитор */}
      <g transform={`translate(0 ${-6 * slamK})`}>
        <ellipse cx={680} cy={886} rx={24} ry={3.5} fill="#11151c" />
        <rect x={676} y={856} width={8} height={30} fill="#161b24" />
        <rect x={622} y={766} width={116} height={92} rx={4} fill="#0a0d12" />
        <rect x={628} y={772} width={104} height={80} fill={mc} opacity={0.9} />
        {mc !== "#1c2636" && [0, 1, 2, 3, 4].map((i) => <rect key={i} x={636} y={782 + i * 13} width={40 + ((i * 37) % 50)} height={5} rx={2} fill="#0a0d12" opacity={0.35} />)}
      </g>
      {/* лампа */}
      <path d="M 790 888 L 800 888 M 795 888 L 782 820 L 758 808" stroke="#1a1f28" strokeWidth={5} fill="none" strokeLinecap="round" />
      <path d="M 748 800 L 772 812 L 762 824 Z" fill="#2a303b" />
      <path d="M 758 818 L 700 888 L 800 888 Z" fill="url(#m1lamp)" />
      {/* кружка */}
      <g transform={`translate(0 ${-14 * slamK})`}>
        <rect x={740} y={866} width={16} height={22} rx={2} fill="#c9ced6" stroke="#0a0d12" strokeWidth={1.6} />
        <path d="M 756 871 Q 764 874 756 882" stroke="#c9ced6" strokeWidth={3} fill="none" />
      </g>
      {slamK > 0 && [0, 1, 2].map((i) => <circle key={i} cx={748 + (i - 1) * 7} cy={860 - 20 * slamK - i * 4} r={2.5} fill="#6b4226" />)}
      {kbOnDesk && <g transform={`translate(${581 + jit} ${888 - 3 * slamK})`}><KbSide taped={ts >= 25.45} /></g>}
      <ellipse cx={632} cy={886} rx={7} ry={3} fill="#262c37" />
    </g>
  );
};

/* ───────── летящие предметы ───────── */
const KbFlight: React.FC<{ ts: number; from: { x: number; y: number } }> = ({ ts, from }) => {
  if (ts < 15.3 || ts >= 25.45) return null;
  const IMP = { x: 262, y: 835 };
  if (ts < 15.5) { const u = (ts - 15.3) / 0.2; return <g transform={`translate(${lerp(from.x, IMP.x, u)} ${lerp(from.y, IMP.y, u) - 30 * Math.sin(Math.PI * u)}) rotate(${-200 * u})`}><KbSide /></g>; }
  const keys = Array.from({ length: 14 }, (_, i) => {
    const vx = (random(`kx${i}`) - 0.3) * 260, vy = -120 - random(`ky${i}`) * 220, age = Math.min(ts - 15.5, 0.6);
    const x = IMP.x + vx * age, y = Math.min(FL - 3, IMP.y + vy * age + 900 * age * age);
    return <rect key={i} x={x - 2.5} y={y - 2.5} width={5} height={4} rx={1} fill="#3c4555" transform={`rotate(${random(`kr${i}`) * 360} ${x} ${y})`} />;
  });
  const fall = clamp((ts - 15.5) / 0.28, 0, 1), y = lerp(IMP.y, FL - 6, fall * fall);
  return (
    <g>
      {fall < 1 ? <g transform={`translate(${IMP.x - 6 * fall} ${y}) rotate(${-200 - 140 * fall})`}><KbSide /></g> : (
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
  if (ts < 19.3 || ts > 24.36) return null;
  const u = clamp((ts - 19.3) / 0.45, 0, 1), x = lerp(from.x, 425, u), y = ts < 19.75 ? lerp(from.y - 10, FL - 6, u * u) - 40 * Math.sin(Math.PI * u * 0.6) : FL - 6;
  return <g transform={`translate(${x} ${y}) rotate(${lerp(0, 180, u)})`}><CapProp /></g>;
};

/* ───────── экранный текст ───────── */
const cw = (ch: string) => (/[.,'!?:;…]/.test(ch) ? 0.24 : ch === " " ? 0.26 : /[MW]/.test(ch) ? 0.7 : /[I1]/.test(ch) ? 0.26 : 0.5); // Oswald 700 (только для автоподбора кегля)
const wordW = (w: string, size: number) => [...w].reduce((a, ch) => a + cw(ch), 0) * size;
/** Крик / реплика: слова выскакивают, первые 0.3 с дрожат. Строки через «|», *красный*, ^золото^. */
const Shout: React.FC<{ ts: number; a: number; b: number; x: number; y: number; text: string; size: number; who?: string }> = ({ ts, a, b, x, y, text, size: size0, who }) => {
  if (ts < a || ts > b) return null;
  const lines = text.split("|").map((l) => l.trim());
  const maxW = Math.max(...lines.map((l) => wordW(l.replace(/[*^]/g, ""), 1)));
  const size = Math.min(size0, 860 / maxW), lh = size * 1.02, age = ts - a;
  const cx = clamp(x, 100 + (maxW * size) / 2, 980 - (maxW * size) / 2), top = y - lines.length * lh;
  const sh = age < 0.3 ? 1 - age / 0.3 : 0, fr = Math.floor(ts * 60);
  const jx = (random(`sx${fr}`) - 0.5) * 10 * sh, jy = (random(`sy${fr}`) - 0.5) * 8 * sh;
  let wi = 0;
  return (
    <g opacity={clamp((b - ts) / 0.15, 0, 1)} transform={`translate(${jx} ${jy}) rotate(-2 ${cx} ${top})`}>
      {who && <text x={cx} y={top - size * 0.2} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} letterSpacing={4} fill="#9aa4b1" stroke="#05070a" strokeWidth={6} paintOrder="stroke">{who}</text>}
      {lines.map((l, li) => {
        // строка — один <text> с tspan: межсловные пробелы считает браузер; слова проявляются по очереди, строка «выстреливает» целиком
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
  [0.25, 1.95, "dad", "$1,000? IN *7 DAYS?* | WITH AI? HAHAHA", 64],
  [2.18, 3.1, "hero", "WATCH *ME!!!*", 120],
  [4.55, 5.6, "hero", "LET'S ^GOOO!!!^", 104],
  [6.25, 7.4, "hero", "EASY ^MONEY!!!^", 104],
  [10.86, 11.9, "hero", "$200?! FOR A | *CHATBOT?!*", 96],
  [13.45, 14.1, "hero", "*WORK!!!*", 120],
  [14.12, 14.75, "hero", "WHY WON'T | YOU *WORK?!*", 100],
  [15.2, 15.8, "hero", "*AAARGH!!!*", 120],
  [25.0, 25.5, "hero", "I'M NOT | *DONE!!!*", 120],
  [25.7, 26.6, "hero", "ONE MORE ^POST!!!^", 96],
  [28.06, 28.75, "hero", "FIRST ^CLIENT!!!^", 104],
  [29.5, 30.4, "hero", "KEEP *GOING!!!*", 104],
  [31.1, 31.9, "hero", "NO *SLEEP!!!*", 110],
  [32.7, 33.4, "hero", "COME ON… | COME ON…", 84],
  [33.9, 35.0, "hero", "I DID IT!!! | LET'S ^GOOOO!!!^", 104],
  [36.1, 36.9, "dad", "…HOW?", 90],
];

/** Окно приложения поверх кадра (y 360–650). */
const Card: React.FC<{ ts: number; a: number; b: number; title: string; accent: string; h: number; y?: number; children: React.ReactNode }> = ({ ts, a, b, title, accent, h, y = 370, children }) => {
  if (ts < a || ts > b) return null;
  const k = spring({ frame: (ts - a) * 30, fps: 30, config: { damping: 13, stiffness: 240 } }), op = clamp((ts - a) / 0.08, 0, 1) * clamp((b - ts) / 0.15, 0, 1);
  return (
    <g opacity={op} transform={`translate(540 ${y + h / 2}) scale(${0.86 + 0.14 * k}) translate(-540 ${-y - h / 2})`}>
      <rect x={146} y={y + 10} width={800} height={h} rx={22} fill="#000" opacity={0.45} />
      <rect x={140} y={y} width={800} height={h} rx={22} fill="#0f141c" stroke="#2a3442" strokeWidth={3} />
      <path d={`M 140 ${y + 22} Q 140 ${y} 162 ${y} L 918 ${y} Q 940 ${y} 940 ${y + 22} L 940 ${y + 54} L 140 ${y + 54} Z`} fill="#161d28" />
      <circle cx={176} cy={y + 27} r={9} fill={accent} />
      <text x={198} y={y + 37} fontFamily={FONT} fontWeight={700} fontSize={28} letterSpacing={3} fill="#cdd6e1">{title}</text>
      {children}
    </g>
  );
};
const typed = (text: string, ts: number, a: number, cps = 32) => text.slice(0, Math.max(0, Math.floor((ts - a) * cps)));
const TX: React.FC<{ x: number; y: number; size?: number; fill?: string; w?: number; anchor?: "start" | "middle" | "end"; children: React.ReactNode }> = ({ x, y, size = 34, fill = "#e8eef5", w = 700, anchor = "start", children }) => (
  <text x={x} y={y} fontFamily={FONT} fontWeight={w} fontSize={size} fill={fill} textAnchor={anchor}>{children}</text>
);
const Heart: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M 0 6 C -2 -2 -14 -2 -14 7 C -14 14 -4 19 0 24 C 4 19 14 14 14 7 C 14 -2 2 -2 0 6 Z" fill="#EF4444" />
);
const PAYS: [number, number][] = [[28.0, 50], [29.45, 150], [29.95, 300], [30.5, 500], [31.6, 720], [32.2, 950], [33.42, 1010]];
const moneyAt = (ts: number) => {
  let m = 0;
  for (let i = 0; i < PAYS.length; i++) { const [t, v] = PAYS[i], prev = i ? PAYS[i - 1][1] : 0; if (ts >= t) m = lerp(prev, v, sm((ts - t) / 0.3)); }
  return m;
};
const DAYS: [number, number][] = [[3.3, 1], [8.3, 2], [12.6, 3], [21.55, 4], [25.45, 5], [28.8, 6], [31.0, 7]];
const dayAt = (ts: number) => DAYS.reduce((d, [t, n]) => (ts >= t ? n : d), 0);

const Overlay: React.FC<{ ts: number; heroHead: { x: number; y: number }; dadHead: { x: number; y: number } }> = ({ ts, heroHead, dadHead }) => {
  const money = moneyAt(ts), day = dayAt(ts), full = money >= 1000;
  const clock = ts >= 31.0 ? (ts < 32.6 ? `23:${41 + Math.floor(((ts - 31.0) / 1.6) * 17)}` : ts < 33.2 ? "23:58" : "23:59") : null;
  const quote = ts > 36.9;
  return (
    <g>
      {/* серия + HUD */}
      <text x={540} y={222} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={24} letterSpacing={7} fill="#8a7650">5 MINDS · EP 01 · MOTIVATION</text>
      {ts >= 3.3 && !quote && (
        <g opacity={clamp((ts - 3.3) / 0.2, 0, 1)}>
          <text x={110} y={278} fontFamily={FONT} fontWeight={700} fontSize={44} fill="#e8eef5" stroke="#05070a" strokeWidth={8} paintOrder="stroke">
            DAY {day}<tspan fontSize={26} fill="#8d99a6">/7</tspan>{clock && <tspan fontSize={30} fill={clock === "23:59" ? C.red : "#cfd6df"}>{`  ·  ${clock}`}</tspan>}
          </text>
          <text x={970} y={278} textAnchor="end" fontFamily={FONT} fontWeight={700} fontSize={44} fill={full ? C.gold : "#e8eef5"} stroke="#05070a" strokeWidth={8} paintOrder="stroke">
            ${Math.round(money).toLocaleString("en-US")}<tspan fontSize={26} fill="#8d99a6"> / $1,000</tspan>
          </text>
          <rect x={110} y={298} width={860} height={14} rx={7} fill="#1a2029" stroke="#2c3541" strokeWidth={2} />
          <rect x={110} y={298} width={860 * clamp(money / 1000, 0, 1)} height={14} rx={7} fill={C.gold} />
        </g>
      )}
      {/* хук */}
      {ts < 3.25 && (
        <g opacity={clamp((3.25 - ts) / 0.2, 0, 1)}>
          <Shout ts={ts + 10} a={10} b={20} x={540} y={560} text="DAD SAID I CAN'T MAKE | ^$1,000^ WITH AI IN *7 DAYS*" size={88} />
        </g>
      )}
      {/* окна приложений */}
      <Card ts={ts} a={4.55} b={7.75} title="AI CHAT" accent="#6fb7ff" h={250}>
        <rect x={460} y={448} width={450} height={64} rx={18} fill="#2563eb" />
        <TX x={480} y={490} size={30}>{typed("make me $1,000. go.", ts, 4.6)}</TX>
        {ts > 5.6 && <><rect x={170} y={528} width={600} height={64} rx={18} fill="#1f2937" /><TX x={190} y={570} size={30} fill="#cfd6df" w={500}>{typed("Sure! Step 1: build an AI app…", ts, 5.6)}</TX></>}
      </Card>
      <Card ts={ts} a={9.15} b={10.05} title="CLAUDE" accent="#f59e0b" h={250}>
        <TX x={540} y={480} size={36} anchor="middle" fill="#f59e0b">YOU'VE HIT YOUR LIMIT</TX>
        <rect x={250} y={516} width={580} height={70} rx={35} fill="#f59e0b" />
        <TX x={540} y={562} size={32} anchor="middle" fill="#111">UPGRADE · $200/MONTH</TX>
      </Card>
      <Card ts={ts} a={10.05} b={10.75} title="MY BANK" accent="#22c55e" h={230}>
        <TX x={540} y={470} size={28} anchor="middle" fill="#8d99a6" w={500}>BALANCE</TX>
        <TX x={540} y={560} size={84} anchor="middle" fill={C.red}>$43.17</TX>
      </Card>
      {([[12.85, "ERROR 500"], [13.2, "BUILD FAILED"], [13.55, "SOMETHING WENT WRONG"], [13.9, "ERROR"], [14.15, "ERROR"], [14.35, "FATAL ERROR"]] as [number, string][]).map(([a, msg], i) => (
        <Card key={i} ts={ts} a={a} b={14.75} title="ERROR" accent={C.red} h={150} y={360 + i * 34}>
          <TX x={540} y={360 + i * 34 + 112} size={40} anchor="middle" fill={C.red}>{msg}</TX>
        </Card>
      ))}
      <Card ts={ts} a={16.8} b={17.75} title="DAD" accent="#9aa4b1" h={230}>
        <rect x={170} y={448} width={420} height={64} rx={18} fill="#1f2937" /><TX x={190} y={490} size={32} fill="#e8eef5" w={500}>still $0? lol</TX>
        {ts > 17.15 && <><rect x={170} y={524} width={300} height={64} rx={18} fill="#1f2937" /><TX x={190} y={566} size={32} fill="#e8eef5" w={500}>told ya.</TX></>}
      </Card>
      <Card ts={ts} a={22.2} b={24.25} title="MOM" accent="#EF4444" h={250}>
        <rect x={170} y={448} width={740} height={120} rx={18} fill="#1f2937" />
        <TX x={192} y={494} size={32} fill="#e8eef5" w={500}>{typed("whatever happens —", ts, 22.4, 26)}</TX>
        <TX x={192} y={544} size={32} fill="#e8eef5" w={500}>{typed("i'm proud of you.", ts, 23.1, 26)}</TX>
        {ts > 23.8 && <Heart x={500} y={522} s={1.3} />}
      </Card>
      <Card ts={ts} a={25.6} b={27.15} title="NEW POST" accent="#22c55e" h={250}>
        <TX x={540} y={470} size={32} anchor="middle">AI PRODUCT PHOTOS</TX>
        <TX x={540} y={512} size={32} anchor="middle">FOR LOCAL SHOPS — <tspan fill={C.gold}>$50</tspan></TX>
        <TX x={540} y={580} size={28} anchor="middle" fill="#22c55e">✓ POSTED IN 14 GROUPS</TX>
      </Card>
      {PAYS.map(([a, v], i) => {
        const big = i === PAYS.length - 1, b = a + (big ? 1.6 : 0.95);
        if (ts < a || ts > b) return null;
        const k = spring({ frame: (ts - a) * 30, fps: 30, config: { damping: 12, stiffness: 260 } }), add = v - (i ? PAYS[i - 1][1] : 0);
        return (
          <g key={i} opacity={clamp((b - ts) / 0.2, 0, 1)} transform={`translate(540 ${lerp(330, 400, k)}) scale(${big ? 1.25 : 1})`}>
            <rect x={-300} y={-40} width={600} height={80} rx={40} fill="#0f1a12" stroke={big ? C.gold : "#22c55e"} strokeWidth={4} />
            <TX x={0} y={13} size={36} anchor="middle" fill={big ? C.gold : "#4ade80"}>+${add} · PAYMENT RECEIVED</TX>
          </g>
        );
      })}
      {/* дни */}
      {DAYS.map(([a, n]) => {
        const d4 = n === 4, b = a + (d4 ? 1.0 : 0.6);
        if (ts < a || ts > b) return null;
        const k = spring({ frame: (ts - a) * 30, fps: 30, config: { damping: 11, stiffness: 300 } }), op = clamp((b - ts) / 0.2, 0, 1);
        return (
          <g key={n} opacity={op}>
            <rect x={0} y={0} width={1080} height={1920} fill="#000" opacity={0.28 * op} />
            <g transform={`translate(540 900) scale(${1.6 - 0.6 * k})`}>
              <text textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={190} fill={d4 ? "#9aa4b1" : "#ffffff"} stroke="#05070a" strokeWidth={14} paintOrder="stroke">DAY {n}</text>
              <text y={70} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={40} letterSpacing={8} fill={d4 ? "#6b7583" : C.gold}>OF 7</text>
            </g>
          </g>
        );
      })}
      {/* реплики */}
      {SHOUTS.map(([a, b, who, text, size], i) => {
        const h = who === "dad" ? dadHead : heroHead;
        return <Shout key={i} ts={ts} a={a} b={b} x={540 + 0 * h.x} y={1525} text={text} size={size} who={who === "dad" ? "DAD" : undefined} />;
      })}
      {/* финал */}
      {quote && (
        <g>
          <rect x={0} y={0} width={1080} height={1920} fill="#05070a" opacity={0.62 * sm((ts - 36.9) / 0.4)} />
          <Shout ts={ts} a={37.0} b={END + 1} x={540} y={760} text="MOTIVATION DIES | ON *DAY 3.*" size={92} />
          <Shout ts={ts} a={37.9} b={END + 1} x={540} y={980} text="WINNERS GET UP | ON ^DAY 4.^" size={92} />
          <Shout ts={ts} a={39.3} b={END + 1} x={540} y={1240} text="WHAT DAY DO | *YOU* QUIT?" size={84} />
          {ts > 40.3 && <text x={540} y={1440} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={30} letterSpacing={4} fill="#8d99a6" opacity={sm((ts - 40.3) / 0.3)}>NEXT: <tspan fill={C.red}>OBSESSION</tspan> · $1,000 IN 7 DAYS</text>}
        </g>
      )}
    </g>
  );
};

/* ───────── звук ───────── */
// [сюжетная секунда, файл (mindset/… или minds/…), громкость, длительность в сюжетных секундах]
const SFX: [number, string, number, number][] = [
  [0.0, "minds/dad_laugh.mp3", 0.75, 2.2], [2.18, "minds/impact.mp3", 0.9, 1.5], [2.95, "minds/door_slam.mp3", 0.75, 1.0],
  [3.15, "mindset/real_run_steps.wav", 0.55, 0.65], [3.98, "minds/jump_chair.mp3", 0.7, 0.8], [4.18, "mindset/crack.mp3", 0.6, 0.5],
  [4.45, "minds/typing_fast.mp3", 0.55, 3.25], [8.3, "minds/typing_fast.mp3", 0.35, 0.8], [9.15, "mindset/sfx_phone_chime.wav", 0.6, 1.0],
  [10.85, "minds/desk_slam.mp3", 1.0, 1.2], [12.6, "minds/rain_window.mp3", 0.3, 9.9], [12.6, "minds/typing_fast.mp3", 0.6, 2.0],
  [12.85, "minds/error_beep.mp3", 0.5, 0.6], [13.2, "minds/error_beep.mp3", 0.5, 0.6], [13.55, "minds/error_beep.mp3", 0.55, 0.6],
  [13.9, "minds/error_beep.mp3", 0.55, 0.6], [14.15, "minds/error_beep.mp3", 0.6, 0.6], [14.35, "minds/error_beep.mp3", 0.65, 0.6],
  [15.15, "minds/whoosh.mp3", 0.8, 0.6], [15.5, "minds/kb_smash.mp3", 1.0, 1.8], [16.7, "mindset/real_phone_buzz.wav", 0.7, 1.0],
  [19.03, "mindset/real_land.wav", 0.25, 0.5], [19.6, "minds/body_slide.mp3", 0.7, 1.6], [20.45, "mindset/real_phone_drop.wav", 0.45, 0.8],
  [20.95, "mindset/sfx_sigh.wav", 0.6, 1.6], [22.15, "mindset/real_phone_buzz.wav", 0.6, 1.0], [24.45, "minds/whoosh.mp3", 0.3, 0.6],
  [25.0, "minds/impact.mp3", 0.8, 1.5], [25.45, "minds/impact.mp3", 1.0, 1.5], [25.45, "minds/typing_fast.mp3", 0.55, 1.75],
  [28.0, "minds/kaching.mp3", 0.8, 1.0], [28.4, "mindset/real_land.wav", 0.45, 0.5], [28.85, "minds/can_gulp.mp3", 0.8, 1.5],
  [29.35, "minds/typing_fast.mp3", 0.55, 3.25], [29.45, "minds/kaching.mp3", 0.7, 1.0], [29.95, "minds/kaching.mp3", 0.7, 1.0],
  [30.5, "minds/kaching.mp3", 0.7, 1.0], [31.6, "minds/kaching.mp3", 0.7, 1.0], [32.2, "minds/kaching.mp3", 0.75, 1.0],
  [32.6, "minds/clock_tick.mp3", 0.6, 0.82], [33.42, "minds/kaching.mp3", 1.0, 1.0], [33.42, "minds/impact.mp3", 0.8, 1.5],
  [33.86, "minds/chair_fall.mp3", 0.8, 1.2], [34.25, "mindset/real_land.wav", 0.45, 0.5], [34.75, "mindset/real_land.wav", 0.4, 0.5],
  [34.95, "minds/door_creak.mp3", 0.7, 1.0], [36.1, "minds/mug_shatter.mp3", 0.9, 1.2],
  ...DAYS.map(([t]) => [t, "minds/whoosh.mp3", 0.45, 0.6] as [number, string, number, number]),
  [37.0, "minds/impact.mp3", 0.45, 1.5], [37.9, "minds/impact.mp3", 0.45, 1.5], [39.3, "minds/impact.mp3", 0.5, 1.5],
];
const rf = (s: number) => Math.round(W.real(T(s)) * VT);
/** Музыка: громкость по реальному кадру — приглушение на «COME ON…» перед последним платежом. */
const musicVol = (f: number) => {
  const a = rf(32.6), b = rf(33.42);
  return 0.5 * (f > a && f < b ? lerp(1, 0.35, clamp((f - a) / 20, 0, 1)) : 1);
};
const Sound: React.FC = () => (
  <>
    <Audio src={staticFile("audio/minds/ep01_music.wav")} volume={musicVol} />
    {SFX.map(([t, file, vol, dur], i) => {
      const a = rf(t), d = Math.max(1, rf(t + dur) - a);
      return <Sequence key={i} from={a} durationInFrames={d}><Audio src={staticFile(`sfx/${file}`)} volume={vol} /></Sequence>;
    })}
  </>
);

/* ───────── кадр ───────── */
export const Minds01: React.FC = () => {
  const frame = useCurrentFrame();
  const tf = W.story(frame / VT), ts = tf / SEC;
  const cx = ekeys(ts, CAMX), cy = ekeys(ts, CAMY), z = ekeys(ts, CAMZ), rot = ekeys(ts, CAMR);
  const amp = SHAKES.reduce((m, [t, a]) => (ts >= t && ts < t + 0.35 ? Math.max(m, a * (1 - (ts - t) / 0.35)) : m), 0);
  const shx = (random(`shx${frame}`) - 0.5) * 2 * amp, shy = (random(`shy${frame}`) - 0.5) * 2 * amp * 0.7;
  const hs = heroAt(ts), dd = dadAt(ts), open = doorOpen(ts);
  const hHead = headPos(hs.pose, hs.x, hs.y, hs.face, SC), dHead = headPos(dd.pose, dd.x, dd.y, dd.face, DSC);
  const pj = (p: { x: number; y: number }) => ({ x: 540 + shx + z * (p.x - cx), y: 960 + shy + z * (p.y - cy) });
  const rel = heroAt(15.3), relHand = handPos(rel.pose, rel.x, rel.y, rel.face, SC);
  const h193 = heroAt(19.3), capFrom = headPos(h193.pose, h193.x, h193.y, 1, SC);
  const phoneFloor = ts >= 20.45 && ts < 22.95, phoneLit = ts > 22.15 ? 1 : 0.15;
  const chairX = ts < 14.65 || ts >= 25.45 ? 470 : lerp(470, 425, sm((ts - 14.65) / 0.35));
  const tip = ts < 33.86 ? 0 : Math.min(1, ((ts - 33.86) / 0.3) ** 2);
  const mc = monColor(ts), sad = sadAt(ts);
  const flash = ts >= 25.45 && ts < 25.75 ? 0.75 * (1 - (ts - 25.45) / 0.3) : 0, gflash = ts >= 33.42 && ts < 33.95 ? 0.5 * (1 - (ts - 33.42) / 0.53) : 0;
  const dadHand = handPos(dd.pose, dd.x, dd.y, dd.face, DSC), mugU = clamp((ts - 35.9) / 0.2, 0, 1);
  return (
    <AbsoluteFill style={{ background: "#07090d" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ display: "block" }}>
        <defs>
          <radialGradient id="m1mon" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={mc} stopOpacity={0.32} /><stop offset="1" stopColor={mc} stopOpacity={0} /></radialGradient>
          <radialGradient id="m1ph" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#bfe3ff" stopOpacity={0.35} /><stop offset="1" stopColor="#bfe3ff" stopOpacity={0} /></radialGradient>
          <radialGradient id="m1vig" cx="0.5" cy="0.5" r="0.72"><stop offset="0.55" stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={0.6} /></radialGradient>
          <clipPath id="m1door"><rect x={72} y={600} width={91} height={FL - 598} /></clipPath>
        </defs>
        <g transform={`translate(${540 + shx} ${960 + shy}) rotate(${rot}) scale(${z}) translate(${-cx} ${-cy})`}>
          <Room ts={ts} />
          {open > 0.02 && (
            <g clipPath="url(#m1door)">
              <Stick x={dd.x} y={dd.y} pose={dd.pose} face={dd.face} sc={DSC} color={DADC} glow={0.3} t={tf} wear={null} emo={em(ts, DEMO)} liveSpeed={dd.ls}
                holdF={dd.mug ? { node: <g><rect x={-8} y={-6} width={16} height={20} rx={2} fill="#e8edf3" stroke="#0a0d12" strokeWidth={1.6} /><text y={8} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={6} fill={C.red}>#1 DAD</text></g>, level: true } : undefined} />
            </g>
          )}
          <DoorPanel open={open} />
          {ts > 35.9 && ts < 37 && (mugU < 1
            ? <rect x={dadHand.x - 8} y={lerp(dadHand.y, FL - 20, mugU * mugU) - 6} width={16} height={20} rx={2} fill="#e8edf3" stroke="#0a0d12" strokeWidth={1.6} />
            : [0, 1, 2, 3, 4].map((i) => <rect key={i} x={dadHand.x - 16 + i * 8 + (ts - 36.1) * 60 * (i - 2)} y={FL - 6} width={6} height={4} fill="#e8edf3" />))}
          <Chair x={chairX} tip={tip} />
          <Desk ts={ts} />
          <ellipse cx={600} cy={830} rx={190} ry={150} fill="url(#m1mon)" />
          {phoneFloor && <g><rect x={340} y={FL - 5} width={22} height={5} rx={1.5} fill="#0b0e13" stroke="#55606f" strokeWidth={1} />{phoneLit > 0.5 && <ellipse cx={351} cy={FL - 40} rx={60} ry={60} fill="url(#m1ph)" />}</g>}
          {ts > 22.95 && ts < 24.05 && <ellipse cx={hHead.x + 10} cy={hHead.y + 10} rx={70} ry={70} fill="url(#m1ph)" />}
          <Stick x={hs.x} y={hs.y} pose={hs.pose} face={hs.face} sc={SC} color={HERO} t={tf} wear={hs.wear} emo={em(ts, HEMO)} holdF={holdNode(hs.hold ?? null)} live={hs.live ?? 1} liveSpeed={hs.ls ?? 1} />
          {ts < 2.0 && <NameTag t={tf} a={T(0.3)} b={T(2.0)} who="motivation" x={hHead.x} y={hHead.y - 52} sz={0.6} />}
          <KbFlight ts={ts} from={relHand} />
          <CapFall ts={ts} from={capFrom} />
          {ts > 24.6 && ts < 25.5 && <path d={`M 606 650 L 764 650 L ${hs.x + 60} ${FL} L ${hs.x - 80} ${FL} Z`} fill="#ffc070" opacity={0.16 * Math.sin(Math.PI * clamp((ts - 24.6) / 0.9, 0, 1))} />}
        </g>
        <rect x={0} y={0} width={1080} height={1920} fill="#0b1a3a" opacity={0.26 * sad} />
        <rect x={0} y={0} width={1080} height={1920} fill="url(#m1vig)" />
        {flash > 0 && <rect x={0} y={0} width={1080} height={1920} fill="#ffffff" opacity={flash} />}
        {gflash > 0 && <rect x={0} y={0} width={1080} height={1920} fill={C.gold} opacity={gflash} />}
        <Overlay ts={ts} heroHead={pj(hHead)} dadHead={pj(dHead)} />
      </svg>
      <Sound />
    </AbsoluteFill>
  );
};
