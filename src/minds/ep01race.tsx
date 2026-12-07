/** 5 MINDS · EP 01 v2 — «WHO MAKES $1,000 FIRST?» 4 архетипа параллельно (7 дней, $1,000 на ИИ). 53.2 с, 60 fps.
 * Хук: батя в двери ржёт над 4 силуэтами → саб-удар → экран рассекают светящиеся линии на 4 полосы.
 * Полосы: EGO (корона) · MOTIVATION (кепка) · OBSESSION (повязка) · DISCIPLINE. Все безликие, батя тоже.
 * День 3: FAILED, клавиатура в стену / трещина и скотч, СМС бати → GAVE UP, QUIT. День 4: выбывшие уходят вниз (под интерфейс
 * Shorts), лидеры эластично раскрываются в центре; СМС мамы → вдох, вспышка, OBSESSION ходит со звонками. День 7: туннель,
 * 23:59 — побеждает ТОЛЬКО OBSESSION ($1,000), DISCIPLINE останавливается на $800. Финал: полоса OBSESSION на весь экран, батя
 * роняет телефон, «…HOW?», итоговые строки. Safe zones Shorts: сверху ≥160, справа ≥150, важное выше y=1610.
 * Без музыки и системных звуков: тишина, саб-бас, сердцебиение, вдох, сухой фоли — одна клавиатура в каждый момент. */
import React from "react";
import { AbsoluteFill, Audio, Sequence, random, staticFile, useCurrentFrame } from "remotion";
import { C, FONT, Pose, Stick, WALK, Wear, clamp, cycle, handPos, lerp, mix, mixHex, onGround, parse, track } from "../mindset/kit";
import { VT, makeWarp } from "./core";
import { CapProp, Can, KV, KbSide, Phone, Q, Shout, blend, ei, eio, eo, headPos, kv, legs, noise, sit, step, std } from "./ep01";

/* ───────── время ───────── */
const SEC = 30;
const T = (s: number) => s * SEC;
const END = 53.2;
const W = makeWarp([{ a: T(14.45), b: T(14.65), rate: 0.35, ramp: 4 }], T(END));
export const MINDS01R_FRAMES = Math.ceil(W.end * VT);
const rf = (s: number) => Math.round(W.real(T(s)) * VT);
const backOut = (u: number) => { const x = clamp(u, 0, 1), c1 = 1.25; return 1 + (c1 + 1) * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
const pulse = (ts: number, t: number, up: number, hold: number, down: number) => eo((ts - t) / up) * (1 - eio((ts - t - up - hold) / down));
const SPLIT = 4.3, D1 = 5.2, D2 = 8.8, D3 = 12.6, D4 = 24.2, D5 = 32.6, D6 = 37.0, D7 = 41.4, WIN = 45.9, FIN = 46.6, TXT = 49.7;
const DAYS: [number, number][] = [[D1, 1], [D2, 2], [D3, 3], [D4, 4], [D5, 5], [D6, 6], [D7, 7]];
const dayAt = (ts: number) => DAYS.reduce((d, [t, n]) => (ts >= t ? n : d), 1);
const CLK: [number, string][] = [[D7, "23:45"], [43.0, "23:52"], [44.6, "23:58"], [45.4, "23:59"]];
const clockAt = (ts: number) => CLK.reduce<string | null>((c, [t, v]) => (ts >= t ? v : c), null);

/* ───────── полосы и safe zones ───────── */
type Who = "ego" | "mot" | "obs" | "dis";
const LANES: Who[] = ["ego", "mot", "obs", "dis"];
const COL: Record<Who, string> = { ego: "#FF8A3D", mot: "#F5B83D", obs: "#EF4444", dis: "#4DA3FF" };
const NAME: Record<Who, string> = { ego: "EGO", mot: "MOTIVATION", obs: "OBSESSION", dis: "DISCIPLINE" };
const WEAR0: Record<Who, Wear> = { ego: "crown", mot: "cap", obs: "band", dis: null };
const DEAD = "#4d5462", DADC = "#a6afbb";
const RX = 925; // правая граница цифр/плашек/статусов (≥150 px от края)
const TOP = 300, BOT = 1610, LH = (BOT - TOP) / 4;
const LAY4: Record<Who, [number, number]> = { obs: [300, 650], dis: [950, 650], mot: [1622, 136], ego: [1764, 136] };
const laneBox = (w: Who, ts: number) => {
  const [t1, h1] = LAY4[w], u = w === "obs" || w === "dis" ? backOut((ts - D4) / 0.7) : eio((ts - D4) / 0.6);
  let top = lerp(TOP + LANES.indexOf(w) * LH, t1, u), h = lerp(LH, h1, u);
  if (ts > FIN) {
    if (w === "obs") { const v = eo((ts - FIN) / 0.8); top = lerp(top, 0, v); h = lerp(h, 1920, v); }
    else top += 520 * eio((ts - FIN) / 0.8);
  }
  return { top, h };
};
const revealOf = (w: Who, ts: number) => eo((ts - SPLIT - 0.1 - LANES.indexOf(w) * 0.06) / 0.4);
const scaleOf = (h: number) => clamp(h / LH, 0.42, 1.35);

/* ───────── позы ───────── */
const FL = 1000, SEAT = 945, HX = 480;
const gy = (p: Pose) => onGround(p, FL, 1);
const P = {
  egoStand: std({ lean: -8, head: -12, aF: [24, 40], aB: [-14, 30] }),
  motStand: std({ lean: -4, head: -8, aF: [36, 70], aB: [-20, 50] }),
  obsStand: std({ lean: 16, head: 16, aF: [10, 30], aB: [0, 30] }),
  disStand: std({ lean: 0, head: 2, aF: [4, 8], aB: [-4, 8] }),
  sitDown: { lean: 18, head: 6, aF: [50, 60], aB: [40, 60], lF: [60, 70], lB: [50, 70] },
  rise: { lean: 26, head: 10, aF: [60, 40], aB: [50, 40], lF: [22, 30], lB: [-10, 30] },
  egoPhoneS: sit({ lean: -12, head: 16, aF: [62, 112], aB: [24, 40] }),
  egoJolt: sit({ lean: 18, head: 12, aF: [64, 96], aB: [54, 90] }),
  egoCross: sit({ lean: -20, head: -22, aF: [58, 115], aB: [48, 115] }),
  egoHeadBack: sit({ lean: -22, head: -26, aF: [62, 112], aB: [24, 40] }),
  egoAway: sit({ lean: 30, head: 36, aF: [30, 90], aB: [24, 90] }),
  motCoil: sit({ lean: 24, head: 14, aF: [44, 100], aB: [34, 100] }),
  handsHead2: sit({ lean: 28, head: 26, aF: [84, 115], aB: [78, 115] }),
  motLift: { lean: 14, head: 2, aF: [16, 20], aB: [10, 20], lF: [128, 142], lB: [120, 136] },
  readWall: std({ lean: 0, head: 26, aF: [52, 108], aB: [-6, 12] }),
  slap: std({ lean: 4, head: -12, aF: [124, 12], aB: [10, 30] }),
  wallStand: std({ lean: 14, head: 8, aF: [70, 50], aB: [10, 30] }),
  pin: std({ lean: 0, head: -8, aF: [118, 10], aB: [-4, 8] }),
  disT1: sit({ lean: 6, head: 8, aF: [76, 60], aB: [66, 64] }),
  disT2: sit({ lean: 6, head: 8, aF: [82, 52], aB: [70, 58] }),
  disMouse: sit({ lean: 4, head: 10, aF: [70, 30], aB: [66, 64] }),
  disNod: sit({ lean: 8, head: 20, aF: [78, 58], aB: [68, 62] }),
  disFlip: sit({ lean: 14, head: 22, aF: [76, 18], aB: [66, 64] }),
  disHover: sit({ lean: 4, head: 6, aF: [70, 70], aB: [62, 72] }),
  disStretch: std({ lean: -4, head: -14, aF: [176, 10], aB: [170, 10] }),
  disBack: sit({ lean: -6, head: -4, aF: [40, 96], aB: [32, 96] }),
  obsDeep1: sit({ lean: 44, head: 30, aF: [62, 76], aB: [54, 80] }),
  obsDeep2: sit({ lean: 46, head: 32, aF: [74, 62], aB: [62, 68] }),
  obsTape1: sit({ lean: 16, head: 20, aF: [96, 70], aB: [92, 70] }),
  obsTape2: sit({ lean: 10, head: 16, aF: [116, 6], aB: [58, 100] }),
  obsTape3: sit({ lean: 24, head: 28, aF: [80, 96], aB: [72, 100] }),
  obsPunchUp: sit({ lean: 4, head: -6, aF: [168, 40], aB: [66, 70] }),
  obsPunch: sit({ lean: 34, head: 24, aF: [96, 4], aB: [66, 70] }),
  obsPhone: sit({ lean: 14, head: 26, aF: [56, 110], aB: [60, 70] }),
  obsFling: sit({ lean: -4, head: -6, aF: [146, 8], aB: [60, 70] }),
  obsHover: sit({ lean: 38, head: 22, aF: [70, 60], aB: [62, 64] }),
  obsRead: sit({ lean: 18, head: 8, aF: [66, 64], aB: [58, 66] }),
  obsGasp: sit({ lean: -16, head: -22, aF: [60, 100], aB: [50, 100] }),
  obsUp: std({ lean: -10, head: -16, aF: [80, 60], aB: [60, 60] }),
  obsPick: { lean: 62, head: 30, aF: [40, 10], aB: [30, 20], lF: [50, 70], lB: [-10, 60] },
  callA: std({ lean: 8, head: 6, aF: [132, 115], aB: [40, 60] }),
  callB: std({ lean: 4, head: 0, aF: [132, 115], aB: [86, 20] }),
  edit1: { lean: 38, head: 20, aF: [80, 40], aB: [74, 44], lF: [6, 4], lB: [-8, 4] },
  edit2: { lean: 40, head: 22, aF: [88, 30], aB: [80, 36], lF: [6, 4], lB: [-8, 4] },
  pumpStand: std({ lean: -6, head: -14, aF: [172, 20], aB: [60, 60] }),
  obsPump: sit({ lean: -10, head: -18, aF: [150, 40], aB: [66, 70] }),
  obsSlam: sit({ lean: 30, head: 22, aF: [104, 8], aB: [66, 70] }),
  obsRelief: sit({ lean: -8, head: -14, aF: [40, 60], aB: [30, 60] }),
  obsStandPhone: std({ lean: 4, head: 0, aF: [60, 100], aB: [-6, 14] }),
  obsThrust: std({ lean: 12, head: -2, aF: [96, 6], aB: [-10, 20] }),
  dadDrop: std({ lean: 6, head: 18, aF: [4, 6], aB: [-6, 6] }),
} satisfies Record<string, Pose>;

type HoldX = "kb" | "phone" | "can" | null;
type CS = { x: number; y: number; pose: Pose; face: number; hold?: HoldX; trem?: number; live?: number; ls?: number };
const S = (pose: Pose, o: Partial<CS> = {}): CS => ({ x: HX, y: SEAT, pose, face: 1, ...o });
const G = (pose: Pose, x: number, o: Partial<CS> = {}): CS => ({ x, y: gy(pose), pose, face: 1, ...o });
const sitIn = (ts: number, t0: number, stand: Pose, after: Pose, hard: number, x0 = 418): CS => {
  if (ts < t0) return G(stand, x0);
  const pose = track(ts, [[t0, stand], [t0 + 0.1, hard > 0.5 ? Q.hop : P.sitDown], [t0 + 0.2, hard > 0.5 ? Q.slamIn : P.sitDown], [t0 + 0.38, after]]);
  const y = kv(ts, [[t0, gy(stand)], [t0 + 0.1, SEAT - 40 * hard - 8, "o"], [t0 + 0.2, SEAT + 7 * hard, "i"], [t0 + 0.29, SEAT - 3 * hard, "o"], [t0 + 0.38, SEAT, "io"]]);
  return { x: kv(ts, [[t0, x0], [t0 + 0.2, HX, "o"]]), y, pose, face: 1 };
};
/** Встаёт со стула: сидя → полуприсед → стоя (ease-out с инерцией). */
const standUp = (ts: number, t0: number, from: Pose, to: Pose, x = HX): CS => {
  const u = eo((ts - t0) / 0.2), pose = u < 0.5 ? mix(from, P.rise, u * 2) : mix(P.rise, to, u * 2 - 1);
  return { x, y: lerp(SEAT, gy(to), u), pose, face: 1 };
};
const walk = (ts: number, up: Pose, x: number, face: number, moving: boolean, o: Partial<CS> = {}): CS => G(moving ? legs(up, cycle(ts, WALK, 0.55)) : up, x, { face, ...o });
const slapAt = (ts: number, times: number[], base: Pose, hit: Pose) => mix(base, hit, Math.max(0, ...times.map((t) => pulse(ts, t - 0.08, 0.08, 0.08, 0.18))));

/** EGO: садится, крутится на стуле с телефоном «EASY.» → лимит «SCAM.» → FAILED: закатывает голову → СМС бати: отворачивается к стене. */
const egoAt = (ts: number): CS => {
  if (ts < D1 + 0.1) return G(P.egoStand, 418);
  if (ts < D1 + 0.48) return sitIn(ts, D1 + 0.1, P.egoStand, P.egoPhoneS, 0.8);
  if (ts < 9.0) return S(P.egoPhoneS, { face: Math.cos(kv(ts, [[5.8, 0], [9.0, Math.PI * 4, "io"]])), hold: ts > 5.6 ? "phone" : null, live: 0.6 });
  if (ts < D3) return S(track(ts, [[9.0, P.egoPhoneS], [9.1, P.egoJolt], [9.22, P.egoJolt], [9.34, P.egoCross], [10.6, P.egoCross], [10.9, P.egoPhoneS], [D3, P.egoPhoneS]]), { hold: ts < 9.1 || ts > 10.75 ? "phone" : null, trem: ts < 9.6 ? 0.35 : 0 });
  if (ts < 18.6) return S(mix(P.egoPhoneS, P.egoHeadBack, pulse(ts, 13.05, 0.15, 0.5, 0.3)), { hold: "phone" });
  if (ts < 19.0) return S(blend(P.egoPhoneS, P.egoAway, ts, 18.6, 0.4), { face: Math.cos(Math.PI * eio((ts - 18.6) / 0.4)), hold: ts < 18.75 ? "phone" : null });
  return S(P.egoAway, { face: -1, live: 0.5, ls: 0.5 });
};

/** MOTIVATION: вскакивает «LET'S GOOO!» → лимит: за голову, «$200?!» → FAILED: клавиатура в левую стену → СМС бати: сползает (QUIT). */
const MOT_THROW = 14.72, MOT_IMP = 14.85, CAP_OFF = 19.0;
const motAt = (ts: number): CS => {
  if (ts < D1 + 0.2) return G(P.motStand, 418, { live: 1.4, ls: 2 });
  if (ts < D1 + 0.58) return sitIn(ts, D1 + 0.2, P.motStand, Q.typeH1, 1);
  if (ts < 6.2) return S(cycle(ts, [Q.typeH1, Q.typeH2], 0.12));
  if (ts < 6.3) return S(blend(Q.typeH1, P.motCoil, ts, 6.2, 0.1, ei));
  if (ts < 7.15) {
    const j = clamp((ts - 6.3) / 0.45, 0, 1);
    const pose = track(ts, [[6.3, P.motCoil], [6.37, Q.cheerAir], [6.75, Q.cheerAir], [6.82, Q.cheerCrouch], [6.98, Q.cheer], [7.15, Q.cheer]]);
    return { x: kv(ts, [[6.3, HX], [6.7, 440, "o"]]), y: gy(pose) - 75 * Math.sin(Math.PI * j), pose, face: 1 };
  }
  if (ts < 7.53) return sitIn(ts, 7.15, Q.cheer, Q.typeH1, 0.9, 440);
  if (ts < 9.08) return S(cycle(ts, [Q.typeH1, Q.typeH2], 0.12));
  if (ts < 11.2) return S(ts < 9.33 ? track(ts, [[9.08, Q.typeH1], [9.14, Q.recoil], [9.33, Q.handsHead]]) : cycle(ts, [Q.handsHead, P.handsHead2], 0.5), { trem: 0.5 });
  if (ts < 11.45) return S(blend(Q.handsHead, Q.typeH1, ts, 11.2, 0.25));
  if (ts < 13.0) return S(cycle(ts, [Q.typeH1, Q.typeH2], 0.11), { trem: 0.3 });
  if (ts < 13.75) {
    const conv = pulse(ts, 13.0, 0.05, 0.22, 0.1);
    return S(mix(cycle(ts, [Q.typeH1, Q.typeH2], 0.09), Q.recoil, conv), { x: HX + conv * (step(ts, 60, "mc") - 0.5) * 12, trem: 0.6 + conv });
  }
  if (ts < 14.0) return S(cycle(ts, [Q.hammer1, Q.hammer2], 0.14), { trem: 0.7 });
  if (ts < 14.15) { const u = eo((ts - 14.0) / 0.15); return { x: lerp(HX, 470, u), y: lerp(SEAT, gy(Q.rise), u), pose: mix(Q.hammer2, Q.rise, u), face: 1, trem: 0.5 }; }
  if (ts < 14.3) return G(blend(Q.rise, Q.grab, ts, 14.15, 0.12, eo), 470, { hold: ts > 14.25 ? "kb" : null, trem: 0.5 });
  if (ts < 14.65) return G(track(ts, [[14.3, Q.grab], [14.38, Q.liftMid], [14.45, Q.windUp], [14.65, Q.windUp]]), kv(ts, [[14.3, 470], [14.65, 478, "io"]]), { face: ts < 14.33 ? 1 : -1, hold: "kb", trem: 0.6 });
  if (ts < 15.3) return G(track(ts, [[14.65, Q.windUp], [MOT_THROW, Q.throwP], [MOT_IMP, Q.follow], [15.3, Q.pant]]), kv(ts, [[14.65, 478], [14.8, 455, "o"]]), { face: -1, hold: ts < MOT_THROW ? "kb" : null, ls: 3, trem: 0.6 });
  if (ts < 16.0) return G(legs(Q.stagger, cycle(-ts, WALK, 0.7)), kv(ts, [[15.3, 455], [16.0, 380, "io"]]), { face: ts < 15.35 ? -1 : 1, ls: 2.5, trem: 0.4 });
  if (ts < 18.75) return G(track(ts, [[16.0, Q.bumpWall], [16.1, Q.leanWall], [17.6, Q.leanWall], [17.8, P.readWall], [18.75, P.readWall]]), 380, { hold: ts > 17.7 ? "phone" : null, live: 1.3, ls: ts < 17.6 ? 2.2 : 1 });
  if (ts < 18.9) return G(blend(P.readWall, Q.headBack, ts, 18.75, 0.15, ei), 380, { hold: "phone", live: 0.1 });
  if (ts < 19.9) { const u = (ts - 18.9) / 1.0; return G(mix(Q.headBack, Q.floorSit, ei(u) * 0.85 + eio(u) * 0.15), 380, { hold: ts < 19.75 ? "phone" : null, live: 0.2 }); }
  if (ts < 26.6) return G(track(ts, [[19.9, Q.floorSit], [20.0, Q.floorSitB], [20.7, Q.floorHug], [26.6, Q.floorHug]]), 380, { live: 0.6, ls: 0.6 });
  return G(track(ts, [[26.6, Q.floorHug], [27.0, P.motLift], [27.4, P.motLift], [27.95, Q.floorHug], [END, Q.floorHug]]), 380, { live: 0.5, ls: 0.6 });
};
const motGear = (ts: number) => kv(ts, [[0, 0], [6.3, 0], [6.34, -12, "o"], [6.8, -4, "io"], [7.4, 0], [13.0, 0], [13.04, 10, "o"], [13.6, 6], [14.4, 6], [14.68, -12, "o"], [14.85, 10, "o"], [16.0, 14, "io"]]);

/** OBSESSION: клеит стикеры → сгорблен → на лимите замирает и ускоряется вдвое → FAILED: удар, клавиатура пополам, скотч →
 * СМС бати: швыряет телефон → СМС мамы: вдох, вспышка, вскакивает, ходит со звонками → день 5–7 рывками → 23:59 WIN. */
const OSLAP1 = [5.4, 5.8, 6.2], OSLAP2 = [38.4, 38.75], OPUNCH = 14.03;
const OWALK: [number, number, number, number][] = [[27.45, 27.7, 480, 600], [28.0, 29.4, 600, 400], [29.7, 31.0, 400, 660], [31.3, 32.6, 660, 420], [32.9, 33.6, 420, 470]];
const OPAY: [number, number][] = [[34.4, 150], [36.3, 400], [38.6, 650], [40.5, 850], [42.8, 940], [WIN, 1000]];
const obsWalk = (ts: number) => {
  let x = HX, f = 1, moving = false;
  for (const [a, b, x0, x1] of OWALK) if (ts >= a) { x = lerp(x0, x1, eio((ts - a) / (b - a))); f = x1 > x0 ? 1 : -1; moving = ts < b; }
  return { x, f, moving };
};
const obsPumpAt = (ts: number, base: Pose) => {
  const p = OPAY.slice(0, 5).find(([t]) => ts >= t && ts < t + 0.45);
  return p ? track(ts, [[p[0], base], [p[0] + 0.07, P.obsPump], [p[0] + 0.2, P.obsSlam], [p[0] + 0.45, base]]) : base;
};
const obsAt = (ts: number): CS => {
  if (ts < D1) return G(P.wallStand, 360, { face: -1, trem: 0.2 });
  if (ts < 6.55) return G(slapAt(ts, OSLAP1, P.wallStand, P.slap), 360, { face: -1, trem: 0.2 });
  if (ts < 6.85) return walk(ts, P.obsStand, kv(ts, [[6.55, 360], [6.85, 418, "io"]]), 1, true);
  if (ts < 7.23) return sitIn(ts, 6.85, P.obsStand, P.obsDeep1, 0.6);
  if (ts < 9.16) return S(cycle(ts, [Q.typeX1, Q.typeX2], 0.12), { trem: 0.15 });
  if (ts < 9.4) return S(Q.typeX1, { live: 0, trem: 0 }); // замер на 0.2 с
  if (ts < 13.0) return S(cycle(ts, [Q.typeX1, Q.typeX2], 0.06), { trem: 0.6 });
  if (ts < 13.95) { const c = pulse(ts, 13.0, 0.05, 0.2, 0.08); return S(mix(cycle(ts, [Q.typeX1, Q.typeX2], 0.055), Q.recoil, c), { x: HX + c * (step(ts, 60, "oc") - 0.5) * 14, trem: 0.9 + 0.8 * c }); }
  if (ts < 14.3) return S(track(ts, [[13.95, Q.typeX1], [13.99, P.obsPunchUp], [OPUNCH, P.obsPunch], [14.15, P.obsPunch], [14.3, P.obsTape1]]), { trem: 0.8 });
  if (ts < 15.05) return S(track(ts, [[14.3, P.obsTape1], [14.45, P.obsTape2], [14.62, P.obsTape1], [14.78, P.obsTape2], [14.92, P.obsTape3], [15.05, P.obsDeep1]]), { trem: 0.5 });
  if (ts < 18.4) return S(cycle(ts, [P.obsDeep1, P.obsDeep2], 0.055), { trem: 0.7 });
  if (ts < 19.05) return S(track(ts, [[18.4, P.obsDeep1], [18.5, P.obsPhone], [18.75, P.obsPhone], [18.85, P.obsFling], [19.05, P.obsDeep1]]), { hold: ts < 18.88 && ts > 18.45 ? "phone" : null, trem: 0.9 });
  if (ts < 25.0) return S(cycle(ts, [P.obsDeep1, P.obsDeep2], 0.055), { trem: 0.75 });
  if (ts < 27.1) return S(track(ts, [[25.0, P.obsDeep1], [25.2, P.obsHover], [25.9, P.obsHover], [26.2, P.obsRead], [27.1, P.obsRead]]), { live: 0.15, trem: 0.15 });
  if (ts < 27.35) return S(track(ts, [[27.1, P.obsRead], [27.18, P.obsGasp], [27.35, P.obsGasp]]), { trem: 0.8 });
  if (ts < 27.45) return standUp(ts, 27.35, P.obsGasp, P.obsUp);
  const wk = obsWalk(ts);
  if (ts < 27.7) return walk(ts, P.obsUp, wk.x, 1, true);
  if (ts < 28.0) return G(track(ts, [[27.7, P.obsUp], [27.82, P.obsPick], [27.88, P.obsPick], [28.0, P.callA]]), 600, { hold: ts > 27.85 ? "phone" : null });
  if (ts < 33.6) return walk(ts, cycle(ts, [P.callA, P.callB], 0.7), wk.x, wk.f, wk.moving, { hold: "phone", trem: 0.25 });
  if (ts < 34.8) return G(ts > 34.4 && ts < 34.75 ? track(ts, [[34.4, P.edit1], [34.48, P.pumpStand], [34.6, P.pumpStand], [34.75, P.edit1]]) : cycle(ts, [P.edit1, P.edit2], 0.08), 470, { trem: 0.4 });
  if (ts < 35.18) return sitIn(ts, 34.8, P.edit1, P.obsDeep1, 0.7, 470);
  if (ts < 37.1) return S(obsPumpAt(ts, cycle(ts, [P.obsDeep1, P.obsDeep2], 0.06)), { trem: 0.6 });
  if (ts < 37.9) return S(track(ts, [[37.1, P.obsDeep1], [37.2, Q.chug], [37.55, Q.chug], [37.62, Q.crush], [37.72, Q.fling], [37.9, P.obsDeep1]]), { hold: ts < 37.72 ? "can" : null, trem: 0.3 });
  if (ts < 38.1) return standUp(ts, 37.9, P.obsDeep1, P.wallStand);
  if (ts < 38.3) return walk(ts, P.wallStand, kv(ts, [[38.1, HX], [38.3, 360, "io"]]), -1, true);
  if (ts < 38.95) return G(slapAt(ts, OSLAP2, P.wallStand, P.slap), 360, { face: -1, trem: 0.5 });
  if (ts < 39.2) return walk(ts, P.obsStand, kv(ts, [[38.95, 360], [39.2, 418, "io"]]), 1, true);
  if (ts < 39.58) return sitIn(ts, 39.2, P.obsStand, P.obsDeep1, 0.7);
  if (ts < WIN) return S(obsPumpAt(ts, cycle(ts, [P.obsDeep1, P.obsDeep2], 0.055)), { trem: kv(ts, [[39.6, 0.6], [D7, 0.8], [45.8, 1.4, "io"]]) });
  if (ts < 47.0) return S(track(ts, [[WIN, P.obsDeep1], [WIN + 0.07, P.obsPump], [46.15, P.obsPump], [46.45, P.obsRelief], [47.0, P.obsRelief]]), { trem: 0.3, live: 1.4, ls: 1.8 });
  if (ts < 47.15) return S(blend(P.obsRelief, P.obsPhone, ts, 47.0, 0.12, eo), { hold: ts > 47.08 ? "phone" : null });
  if (ts < 47.35) return { ...standUp(ts, 47.15, P.obsPhone, P.obsStandPhone), hold: "phone" };
  if (ts < 47.5) return G(P.obsStandPhone, HX, { face: Math.cos(Math.PI * eio((ts - 47.35) / 0.15)), hold: "phone" });
  if (ts < 48.5) return walk(ts, P.obsStandPhone, kv(ts, [[47.5, HX], [48.5, 330, "io"]]), -1, true, { hold: "phone" });
  return G(blend(P.obsStandPhone, P.obsThrust, ts, 48.5, 0.12, eo), 330, { face: -1, hold: "phone", live: 0.8 });
};

/** DISCIPLINE: вешает чек-лист → ровно садится → лимит: бесплатный инструмент → СМС бати: телефон экраном вниз →
 * мама: кивок → перерыв по таймеру → 23:59 останавливается на $800. */
const DPAY: [number, number][] = [[28.6, 100], [35.0, 300], [39.6, 550], [43.6, 800]];
const disAt = (ts: number): CS => {
  if (ts < D1) return G(P.disStand, 360, { face: -1 });
  if (ts < 6.4) return G(slapAt(ts, [5.55, 5.95], P.disStand, P.pin), 360, { face: -1 });
  if (ts < 6.7) return walk(ts, P.disStand, kv(ts, [[6.4, 360], [6.7, 418, "io"]]), 1, true);
  if (ts < 7.08) return sitIn(ts, 6.7, P.disStand, P.disT1, 0.15);
  if (ts >= 45.4) return S(blend(P.disT1, P.disBack, ts, 45.4, 0.4, eo), { live: 0.5 });
  const base = cycle(ts, [P.disT1, P.disT2], 0.2);
  if (ts >= 9.45 && ts < 10.0) return S(track(ts, [[9.45, P.disT1], [9.6, P.disMouse], [9.85, P.disMouse], [10.0, P.disT1]]));
  if (ts >= 18.65 && ts < 19.2) return S(track(ts, [[18.65, P.disT1], [18.8, P.disFlip], [18.95, P.disFlip], [19.2, P.disT1]]));
  if (ts >= 25.0 && ts < 26.8) return S(mix(P.disHover, P.disNod, pulse(ts, 26.3, 0.1, 0.15, 0.25)), { live: 0.3 });
  if (ts >= 37.5 && ts < 38.95) {
    if (ts < 37.7) return standUp(ts, 37.5, P.disT1, P.disStand);
    if (ts < 38.55) return G(track(ts, [[37.7, P.disStand], [37.9, P.disStretch], [38.3, P.disStretch], [38.55, P.disStand]]), HX, { live: 0.8 });
    return sitIn(ts, 38.55, P.disStand, P.disT1, 0.15, HX);
  }
  const n = DPAY.find(([t]) => ts >= t && ts < t + 0.45);
  return S(n ? mix(base, P.disNod, pulse(ts, n[0], 0.08, 0.12, 0.2)) : base);
};
const AT: Record<Who, (ts: number) => CS> = { ego: egoAt, mot: motAt, obs: obsAt, dis: disAt };
const wearOf = (w: Who, ts: number): Wear => (w === "mot" && ts >= CAP_OFF ? null : WEAR0[w]);

/* ───────── свет и состояния ───────── */
const NEON: Record<Who, KV> = {
  ego: [[0, 1.1], [9.0, 1.1], [9.34, 1.4, "o"], [10.0, 1.0, "io"], [18.6, 0.9], [19.9, 0.12, "io"], [END, 0.1]],
  mot: [[0, 1.2], [6.3, 1.2], [6.35, 2.0, "o"], [7.1, 1.3, "io"], [9.08, 1.2], [9.14, 0.8, "o"], [11.2, 0.75], [11.5, 1.1, "io"], [13.0, 1.1], [MOT_THROW, 1.5, "io"], [MOT_IMP, 1.8, "o"], [15.3, 1.0, "io"], [18.75, 0.7, "io"], [19.9, 0.12, "i"], [END, 0.08]],
  obs: [[0, 1.1], [9.4, 1.4, "o"], [13.0, 1.3], [18.4, 1.3], [18.8, 1.7, "o"], [19.5, 1.2, "io"], [25.0, 0.95, "io"], [27.1, 0.85], [27.25, 2.4, "o"], [28.0, 1.5, "io"], [44.0, 1.7, "io"], [WIN, 2.4, "o"], [46.6, 1.6, "io"], [END, 1.6]],
  dis: [[0, 1.1], [45.4, 1.1], [46.3, 0.7, "io"], [END, 0.6]],
};
const neonOf = (w: Who, ts: number) => {
  let n = kv(ts, NEON[w]);
  const fl = (a: number, b: number, amp: number) => { if (ts > a && ts < b) { const r = step(ts, 22, `${w}${a}`); n *= 1 - amp * (r > 0.8 ? 1 : r > 0.55 ? 0.35 : 0); } };
  if (w === "mot") fl(13.0, 15.3, 0.45);
  if (w === "obs") { fl(13.0, 15.05, 0.4); fl(18.6, 19.3, 0.5); fl(D7, 45.85, 0.25); }
  return n;
};
const redOf = (w: Who, ts: number) => {
  if ((w === "mot" || w === "obs") && ts > 13.0 && ts < 13.4) return step(ts, 30, `bf${w}`) > 0.4 ? 1 : 0.4;
  if (w === "obs" && ts > 18.6 && ts < 19.3) return step(ts, 18, "rsm") > 0.45 ? 0.8 : 0.2;
  return 0;
};
const grayOf = (w: Who, ts: number) => (w === "ego" ? eio((ts - 19.1) / 0.8) : w === "mot" ? eio((ts - 20.1) / 0.8) : 0);
const caOf = (w: Who, ts: number) => {
  const wd = (a: number, d: number, amp: number) => (ts >= a && ts < a + d ? amp * (1 - (ts - a) / d) : 0);
  if (w === "mot") return Math.max(wd(13.0, 0.35, 6), wd(MOT_IMP, 0.25, 5));
  if (w === "obs") return Math.max(wd(13.0, 0.3, 4), wd(OPUNCH, 0.25, 4), wd(18.8, 0.3, 3), wd(27.25, 0.25, 4), wd(WIN, 0.3, 4));
  return 0;
};
const VIG: Record<Who, KV> = {
  ego: [[0, 0.5], [18.6, 0.5], [19.9, 0.75, "io"], [END, 0.75]],
  mot: [[0, 0.5], [18.9, 0.5], [20.5, 0.85, "io"], [END, 0.85]],
  obs: [[0, 0.45], [D7, 0.5], [45.8, 0.96, "io"], [45.95, 0.45, "o"], [END, 0.4]],
  dis: [[0, 0.42], [45.4, 0.42], [46.3, 0.6, "io"], [END, 0.6]],
};
const VIN: Record<Who, KV> = { ego: [[0, 0.45]], mot: [[0, 0.45]], obs: [[0, 0.45], [D7, 0.45], [45.8, 0.1, "io"], [45.95, 0.45, "o"], [END, 0.5]], dis: [[0, 0.45]] };

/* ───────── камеры полос ───────── */
const ZF = 285;
const ZK: Record<Who, KV> = {
  ego: [[0, 1], [5.4, 1.0], [6.0, 1.08, "io"], [8.95, 1.12, "io"], [9.0, 1.0, "o"], [9.34, 1.12, "o"], [12.6, 1.05, "io"], [13.05, 1.12, "o"], [18.5, 1.15, "io"], [19.9, 1.3, "io"], [END, 1.3]],
  mot: [[0, 1], [5.4, 1.0], [6.2, 1.12, "io"], [6.32, 0.86, "o"], [7.5, 1.0, "io"], [9.0, 1.12, "io"], [9.08, 1.0, "o"], [9.4, 1.18, "o"], [12.9, 1.2, "io"], [13.0, 1.28, "o"], [13.95, 1.32, "io"],
    [14.05, 0.9, "o"], [14.6, 0.96, "io"], [14.75, 1.06, "o"], [16.0, 1.0, "io"], [18.2, 1.12, "io"], [19.9, 1.3, "i"], [END, 1.35]],
  obs: [[0, 1], [5.2, 0.96], [6.5, 1.04, "io"], [9.1, 1.16, "io"], [9.16, 1.0, "o"], [9.45, 1.14, "o"], [12.9, 1.25, "io"], [13.0, 1.05, "o"], [13.95, 1.3, "io"], [14.05, 1.42, "o"], [15.05, 1.15, "o"],
    [18.3, 1.2, "io"], [18.36, 1.05, "o"], [19.2, 1.25, "io"], [24.2, 1.25], [24.9, 1.0, "o"], [27.1, 1.08, "io"], [27.3, 0.75, "o"], [32.9, 0.78, "io"], [33.6, 0.95, "io"], [34.35, 1.0, "io"], [34.4, 1.06, "o"],
    [36.25, 1.08, "io"], [36.3, 1.14, "o"], [37.85, 1.1, "io"], [38.1, 0.82, "o"], [39.2, 0.9, "io"], [39.6, 1.0, "io"], [40.45, 1.06, "io"], [40.5, 1.12, "o"], [42.75, 1.2, "io"], [42.8, 1.26, "o"], [45.85, 1.5, "io"], [WIN, 1.05, "o"], [FIN, 1.08, "io"], [END, 1.08]],
  dis: [[0, 1], [5.2, 0.96], [6.5, 1.04, "io"], [9.2, 1.1, "io"], [9.24, 1.0, "o"], [12.6, 1.08, "io"], [18.4, 1.1, "io"], [18.44, 1.0, "o"], [24.2, 1.08], [24.9, 1.0, "o"], [28.55, 1.04, "io"], [28.6, 1.09, "o"],
    [34.95, 1.12, "io"], [35.0, 1.17, "o"], [37.5, 1.0, "io"], [37.7, 0.85, "o"], [38.55, 0.9], [38.95, 1.05, "io"], [39.55, 1.06, "io"], [39.6, 1.11, "o"], [43.55, 1.18, "io"], [43.6, 1.23, "o"], [45.4, 1.28, "io"], [46.3, 1.1, "io"], [END, 1.1]],
};
const PXK: Partial<Record<Who, KV>> = { mot: [[0, 0], [14.0, 0], [14.15, -30, "o"], [MOT_IMP, -60, "o"], [16.0, -95, "io"], [END, -95]], obs: [[0, -40], [6.4, -40], [6.9, 0, "io"], [37.9, 0], [38.2, -40, "io"], [38.9, -40], [39.25, 0, "io"]], dis: [[0, -40], [6.3, -40], [6.8, 0, "io"]] };
const PYK: Partial<Record<Who, KV>> = {
  mot: [[0, 0], [6.3, 0], [6.38, -35, "o"], [7.1, 0, "io"], [14.0, 0], [14.15, -30, "o"], [18.9, -30], [19.9, 25, "i"], [D4, 40, "io"], [END, 40]],
  obs: [[0, -20], [6.6, -20], [7.0, 0, "io"], [27.3, 0], [27.5, -30, "o"], [34.6, -30], [35.1, 0, "io"], [37.85, 0], [38.1, -25, "io"], [39.2, -25], [39.5, 0, "io"]],
  dis: [[0, -20], [6.5, -20], [6.9, 0, "io"], [37.5, 0], [37.7, -30, "o"], [38.55, -30], [38.9, 0, "io"]],
};
const FZ: KV = [[0, 2.2], [47.4, 2.2], [48.0, 2.3, "io"], [48.6, 2.6, "o"], [49.6, 2.45, "io"], [END, 2.5, "io"]];
const FX: KV = [[0, 470], [47.4, 470], [48.5, 300, "io"], [48.6, 250, "o"], [END, 255, "io"]];
const RECOIL: Record<Who, [number, number][]> = {
  ego: [[9.0, 16], [13.0, 8], [18.2, 10]],
  mot: [[9.08, 16], [9.6, 8], [13.0, 14], [18.28, 10]],
  obs: [[9.16, 16], [13.0, 10], [OPUNCH, 10], [18.36, 10], [25.7, 6], ...OPAY.map(([t]): [number, number] => [t, 7]), [WIN, 16]],
  dis: [[9.24, 14], [18.44, 8], [25.78, 6], ...DPAY.map(([t]): [number, number] => [t, 4])],
};
type Sh = [number, number, number, number, number];
const SHAKE: Record<Who, Sh[]> = {
  ego: [[5.5, 5, 0.2, 0.3, 1], [9.1, 6, 0.25, 0.3, 1]],
  mot: [[5.6, 6, 0.2, 0.3, 1], [6.82, 8, 0.25, 0.3, 1], [7.35, 5, 0.2, 0.3, 1], [13.0, 10, 0.35, 1, 0.5], [13.8, 6, 0.15, 0.3, 1], [13.94, 6, 0.15, 0.3, 1], [14.0, 6, 0.2, 1, 0.5],
    [MOT_IMP, 30, 0.55, -1, 0.35], [16.0, 6, 0.2, -1, 0.4], [19.9, 9, 0.3, 0.3, 1]],
  obs: [[7.05, 5, 0.2, 0.3, 1], [13.0, 10, 0.3, 1, 0.6], [OPUNCH, 16, 0.35, 0.3, 1], [18.85, 6, 0.2, 1, 0.4], [27.25, 12, 0.35, 0.4, 1], [35.0, 5, 0.2, 0.3, 1], [39.4, 5, 0.2, 0.3, 1],
    ...OPAY.slice(0, 5).map(([t]): Sh => [t + 0.2, 7, 0.25, 0.3, 1]), [WIN, 14, 0.4, 0.4, 1]],
  dis: [[6.9, 3, 0.2, 0.3, 1]],
};
const laneCam = (w: Who, ts: number, frame: number, h: number) => {
  const hl = w === "obs" && ts > FIN ? 650 : h;
  let z = Math.max(hl / ZF, 1) * kv(ts, ZK[w]);
  let cx = HX + 140 / z + (PXK[w] ? kv(ts, PXK[w]!) : 0), cy = 885 + (PYK[w] ? kv(ts, PYK[w]!) : 0);
  if (w === "obs" && ts > FIN) { const u = eo((ts - FIN) / 0.8); z = lerp(z, kv(ts, FZ), u); cx = lerp(cx, kv(ts, FX), u); cy = lerp(cy, 880, u); }
  let ry = 0, sx = 0, sy = 0;
  for (const [t, a] of RECOIL[w]) if (ts >= t && ts < t + 0.8) { const d = ts - t; ry += a * Math.exp(-d / 0.1) * Math.cos((2 * Math.PI * d) / 0.24); }
  for (const [t, a, dur, dx, dy] of SHAKE[w]) if (ts >= t && ts < t + dur) {
    const d = ts - t, env = a * Math.exp(-d / (dur / 3)), osc = Math.cos((2 * Math.PI * d) / 0.075);
    sx += env * (dx * osc + 0.35 * (random(`${w}x${frame}`) - 0.5)); sy += env * (dy * osc * 0.8 + 0.35 * (random(`${w}y${frame}`) - 0.5));
  }
  const k = LANES.indexOf(w) * 3;
  return { z, cx, cy, sx: sx + 1.6 * noise(ts, 1 + k), sy: sy + ry + 1.4 * noise(ts, 2 + k), rot: 0.25 * noise(ts, 3 + k) };
};
const GSHAKE: Sh[] = [[3.6, 12, 0.4, 0.4, 1], [SPLIT, 6, 0.3, 0.3, 1], [9.0, 10, 0.4, 0.3, 1], [MOT_IMP, 6, 0.3, -1, 0.4], [18.2, 6, 0.3, 0.3, 1], [27.25, 8, 0.35, 0.3, 1], [WIN, 12, 0.45, 0.3, 1], [48.6, 6, 0.3, -0.6, 0.6], [50.8, 12, 0.45, 0.3, 1]];

/* ───────── комнаты ───────── */
const TH: Record<Who, { w0: string; w1: string; f0: string; f1: string; desk: string; deskE: string; chair: string }> = {
  ego: { w0: "#1c140e", w1: "#2c1d12", f0: "#2b2119", f1: "#0d0a08", desk: "#cfd4da", deskE: "#8d949c", chair: "#17171b" },
  mot: { w0: "#0f141e", w1: "#1c2433", f0: "#261d17", f1: "#0c0907", desk: "#3b2d22", deskE: "#6b543e", chair: "#232a36" },
  obs: { w0: "#120709", w1: "#220d10", f0: "#1a0f0f", f1: "#060303", desk: "#211719", deskE: "#3a2629", chair: "#1a1214" },
  dis: { w0: "#0e1622", w1: "#17283b", f0: "#1b2430", f1: "#0a0e14", desk: "#2b3442", deskE: "#4a5668", chair: "#1d2633" },
};
const NOTES = Array.from({ length: 34 }, (_, i) => ({ x: 182 + random(`nx${i}`) * 140, y: 728 + random(`ny${i}`) * 84, r: (random(`nr${i}`) - 0.5) * 24, c: ["#f5d547", "#ff7aa8", "#ff5a5a", "#ffd08a"][i % 4] }));
const notesAt = (ts: number) => 3 + OSLAP1.filter((t) => ts >= t).length * 2 + Math.max(0, dayAt(ts) - 2) * 3 + OSLAP2.filter((t) => ts >= t).length * 2;
const CITY = Array.from({ length: 6 }, (_, i) => ({ x: 852 + i * 21, w: 13 + random(`cw${i}`) * 8, h: 30 + random(`ch${i}`) * 60 }));
const OCLOCK = ["22:10", "01:47", "03:58", "02:36", "04:12", "05:09"];
const doorOf = (ts: number) => kv(ts, [[0, 0], [47.55, 0], [47.85, 1, "o"]]);
const Door: React.FC<{ open: number }> = ({ open }) => {
  const w = lerp(91, 12, open);
  return (
    <g>
      <rect x={72} y={702} width={91} height={FL - 702} fill="url(#hallG)" />
      <circle cx={118} cy={712} r={30} fill="#ffcf7a" opacity={0.18} />
      <rect x={64} y={694} width={107} height={FL - 694} fill="none" stroke="#2b2119" strokeWidth={9} />
      <rect x={72} y={702} width={w} height={FL - 702} fill="#33251c" stroke="#0a0d12" strokeWidth={2} />
      {w > 40 && <><rect x={80} y={716} width={w - 16} height={110} fill="none" stroke="#24190f" strokeWidth={3} /><rect x={80} y={846} width={w - 16} height={130} fill="none" stroke="#24190f" strokeWidth={3} /><circle cx={72 + w - 10} cy={852} r={4} fill="#a3895f" /></>}
      {open > 0.02 && <path d={`M 72 ${FL} L 163 ${FL} L 330 ${FL + 300} L -60 ${FL + 300} Z`} fill="#ffcf7a" opacity={0.08 * open} />}
    </g>
  );
};
const Backdrop: React.FC<{ w: Who; ts: number }> = ({ w, ts }) => {
  const d = dayAt(ts);
  const posterRot = w === "mot" ? kv(ts, [[0, 0], [MOT_IMP, 0], [MOT_IMP + 0.08, 24, "o"], [MOT_IMP + 0.35, 17, "io"]]) : 0;
  const pinU = w === "dis" ? eo((ts - 5.5) / 0.2) : 0, checks = w === "dis" ? Math.max(0, d - 1) + (ts > 15.6 ? 1 : 0) : 0;
  return (
    <g>
      <rect x={-900} y={300} width={2800} height={FL - 300} fill={`url(#wl_${w})`} />
      <rect x={-900} y={FL} width={2800} height={700} fill={`url(#fl_${w})`} />
      {[10, 26, 50, 86, 140, 210].map((dd, i) => <line key={i} x1={-900} y1={FL + dd} x2={1900} y2={FL + dd} stroke="#000" strokeOpacity={0.3} strokeWidth={2} />)}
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
          {NOTES.slice(0, notesAt(ts)).map((n, i) => <rect key={i} x={n.x} y={n.y} width={17} height={17} fill={n.c} opacity={0.75} transform={`rotate(${n.r} ${n.x + 8} ${n.y + 8})`} />)}
          <rect x={820} y={784} width={92} height={38} rx={4} fill="#0a0505" stroke="#3a1a1a" strokeWidth={2} />
          <text x={866} y={813} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} fill="#ff3b3b" letterSpacing={2}>{clockAt(ts) ?? OCLOCK[d - 1]}</text>
          <Door open={doorOf(ts)} />
        </g>
      )}
      {w === "dis" && pinU > 0 && (
        <g transform={`translate(260 832) scale(${lerp(0.6, 1, pinU)}) translate(-260 -832)`} opacity={pinU}>
          <rect x={204} y={782} width={112} height={100} rx={2} fill="#e8eef5" opacity={0.92} />
          <circle cx={260} cy={788} r={3.5} fill="#4DA3FF" />
          <text x={214} y={804} fontFamily={FONT} fontWeight={700} fontSize={12} fill="#1d2633" letterSpacing={2}>TODAY</text>
          {[0, 1, 2, 3, 4].map((i) => (
            <g key={i}>
              <rect x={214} y={812 + i * 13} width={9} height={9} fill="none" stroke="#5b6b80" strokeWidth={1.4} />
              {i < checks && <path d={`M 215 ${817 + i * 13} L 218 ${820 + i * 13} L 223 ${812 + i * 13}`} stroke="#2563eb" strokeWidth={2.2} fill="none" />}
              <rect x={229} y={815 + i * 13} width={50 + ((i * 17) % 30)} height={4} rx={2} fill="#9aa7b8" />
            </g>
          ))}
        </g>
      )}
      {w === "dis" && (
        <g>
          <rect x={845} y={772} width={150} height={6} fill="#2b3442" />
          {[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={852 + i * 15} y={742} width={11} height={30} fill={["#4a5668", "#5f6f86", "#3b4656"][i % 3]} />)}
          <path d="M 860 1000 L 852 960 L 888 960 L 880 1000 Z" fill="#3a4656" />
          <path d="M 870 960 Q 850 930 858 912 M 870 960 Q 880 924 896 918 M 870 960 Q 868 936 874 920" stroke="#3f7d4f" strokeWidth={5} fill="none" strokeLinecap="round" />
        </g>
      )}
    </g>
  );
};

type MonK = "off" | "chat" | "limit" | "failed" | "code" | "free" | "shop" | "money" | "call";
const monOf = (w: Who, ts: number): MonK => {
  if (ts < 5.6) return "off";
  if (ts > 13.0 && ts < 13.9 && w !== "dis") return "failed";
  if (w === "ego") return ts < 9.0 ? "chat" : ts < 19.0 ? "limit" : "off";
  if (w === "mot") return ts < 9.08 ? "chat" : ts < 11.45 ? "limit" : ts < 13.0 ? "chat" : "failed";
  if (w === "obs") return ts >= WIN ? "money" : ts >= 9.16 && ts < 9.4 ? "limit" : ts < 9.16 ? "chat" : ts > 27.9 && ts < 33.6 ? "call" : "code";
  return ts < 9.24 ? "chat" : ts < 9.7 ? "limit" : ts < 15.0 ? "free" : "shop";
};
const MON_BG: Record<MonK, string> = { off: "#10151d", chat: "#5fa8f0", limit: "#f59e0b", failed: "#e2403f", code: "#101a13", free: "#1f9d55", shop: "#e7f2ea", money: "#ffd36b", call: "#2a1013" };
const Monitor: React.FC<{ k: MonK; ts: number }> = ({ k, ts }) => {
  const tx = (s: string, y: number, size: number, fill: string) => <text x={680} y={y} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={size} fill={fill}>{s}</text>;
  return (
    <g>
      <ellipse cx={680} cy={886} rx={24} ry={3.5} fill="#11151c" />
      <rect x={676} y={856} width={8} height={30} fill="#161b24" />
      <rect x={622} y={766} width={116} height={92} rx={4} fill="#0a0d12" />
      <rect x={628} y={772} width={104} height={80} fill={MON_BG[k]} opacity={k === "failed" && step(ts, 16, "mf") > 0.7 ? 0.6 : 0.95} />
      {k === "chat" && <g opacity={0.6}><rect x={636} y={782} width={52} height={10} rx={4} fill="#ffffff" /><rect x={668} y={798} width={56} height={10} rx={4} fill="#0a2540" /><rect x={636} y={814} width={70} height={10} rx={4} fill="#ffffff" /><rect x={676} y={830} width={48} height={10} rx={4} fill="#0a2540" /></g>}
      {k === "limit" && <>{tx("LIMIT", 796, 12, "#3a2203")}{tx("$200/MO", 826, 24, "#1a1206")}</>}
      {k === "failed" && <>{tx("FAILED", 822, 26, "#ffffff")}<path d="M 640 838 L 720 838" stroke="#ffffff" strokeWidth={2} opacity={0.6} /></>}
      {k === "code" && Array.from({ length: 6 }, (_, i) => <rect key={i} x={634 + ((i * 13) % 20)} y={780 + i * 11} width={30 + ((i * 37 + Math.floor(ts * 12)) % 60)} height={5} rx={2} fill="#ff6b6b" opacity={0.7} />)}
      {k === "call" && <>{tx("CLIENTS", 796, 12, "#ff9a9a")}{[0, 1, 2].map((i) => <rect key={i} x={638} y={806 + i * 13} width={84} height={8} rx={3} fill="#ff6b6b" opacity={0.5} />)}</>}
      {k === "free" && <>{tx("FREE TOOLS", 790, 11, "#eafff1")}<rect x={636} y={800} width={88} height={8} rx={3} fill="#eafff1" opacity={0.6} /><rect x={636} y={814} width={60} height={8} rx={3} fill="#eafff1" opacity={0.6} /><rect x={636} y={828} width={76} height={8} rx={3} fill="#eafff1" opacity={0.6} /></>}
      {k === "shop" && <>{Array.from({ length: 6 }, (_, i) => <rect key={i} x={634 + (i % 3) * 32} y={778 + Math.floor(i / 3) * 30} width={28} height={26} rx={2} fill={["#f59e0b", "#4DA3FF", "#ef4444", "#22c55e", "#a78bfa", "#f472b6"][i]} opacity={0.85} />)}</>}
      {k === "money" && <>{tx("$1,000", 822, 26, "#3a2a00")}{tx("GOAL", 840, 10, "#5a4200")}</>}
    </g>
  );
};
const TYPING: Record<Who, [number, number][]> = { ego: [], mot: [[5.78, 6.2], [7.53, 9.08], [11.45, 13.75]], obs: [[7.23, 9.16], [9.4, 13.95], [15.05, 18.4], [19.05, 25.0], [35.18, 37.1], [39.58, WIN]], dis: [[7.08, 45.4]] };
const OCANS = [0, 1, 2, 3, 5, 7, 9];
const ObsKb: React.FC<{ ts: number; jit: number }> = ({ ts, jit }) => {
  if (ts < OPUNCH || ts >= 14.95) return <g transform={`translate(${581 + jit} 888)`}><KbSide taped={ts >= 14.95} /></g>;
  const u = eo((ts - OPUNCH) / 0.12), j = clamp((ts - 14.45) / 0.45, 0, 1);
  const half = (sgn: number) => (
    <g transform={`translate(${581 + sgn * lerp(0, 9, u) * (1 - j)} 888) rotate(${sgn * lerp(0, 9, u) * (1 - j)} ${sgn * 2} 0)`}>
      <rect x={sgn < 0 ? -37 : 1} y={-8} width={36} height={8} rx={2} fill="#262c37" stroke="#0a0d12" strokeWidth={2} />
    </g>
  );
  return <g>{half(-1)}{half(1)}{j > 0.5 && <path d="M 567 877 L 591 889 M 591 877 L 567 889" stroke="#b9bec6" strokeWidth={5} opacity={(j - 0.5) * 2} />}</g>;
};
const Desk: React.FC<{ w: Who; ts: number; hold?: HoldX }> = ({ w, ts, hold }) => {
  const th = TH[w], typing = TYPING[w].some(([a, b]) => ts > a && ts < b);
  const jit = typing ? (random(`kj${w}${Math.floor(ts * 30)}`) - 0.5) * (w === "obs" ? 3 : 1.6) : 0;
  const k = monOf(w, ts), d = dayAt(ts);
  const timerOn = w === "dis" && ts > 37.45 && ts < 38.95;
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
          : <g key={i} transform={`translate(${540 + (i - 4) * 34} ${FL - 5}) rotate(${80 + i * 23})`}><Can /></g>)}
        {ts > 33.6 && hold !== "phone" && <rect x={628} y={883} width={22} height={5} rx={1.5} fill="#0b0e13" stroke="#55606f" strokeWidth={1} />}
        <ObsKb ts={ts} jit={jit} />
      </g>}
      {w === "dis" && <g>
        <g transform="translate(790 876)"><rect x={-5} y={-12} width={10} height={24} rx={3} fill="#9fd0ff" fillOpacity={0.45} stroke="#4DA3FF" strokeWidth={1.6} /><rect x={-3} y={-16} width={6} height={4} rx={1} fill="#2b3a4d" /></g>
        <rect x={628} y={883} width={22} height={5} rx={1.5} fill={ts > 18.9 ? "#0b0e13" : "#bfe3ff"} stroke="#55606f" strokeWidth={1} />
        <rect x={742} y={870} width={30} height={18} rx={3} fill="#0b111a" stroke={timerOn ? "#4DA3FF" : "#2b3442"} strokeWidth={1.5} />
        {timerOn && <text x={757} y={883} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={9} fill="#9fd0ff">{`0${Math.max(0, 4 - Math.floor((ts - 37.45) * 3))}:00`}</text>}
      </g>}
      {w === "ego" && <g><rect x={738} y={866} width={18} height={22} rx={2} fill="#1b1b1f" stroke="#ff8a3d" strokeWidth={1.5} /><text x={747} y={882} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={8} fill="#ff8a3d">CEO</text></g>}
      {w !== "obs" && !(w === "mot" && ts > 14.25) && <g transform={`translate(${581 + jit} 888)`}><KbSide /></g>}
    </g>
  );
};
const Chair: React.FC<{ w: Who; x: number; face: number }> = ({ w, x, face }) => {
  const c = TH[w].chair, bt = w === "ego" ? 812 : w === "obs" ? 872 : 852;
  return (
    <g transform={`translate(${HX} 0) scale(${face} 1) translate(${-HX} 0)`}>
      {[-26, 0, 26].map((d) => <line key={d} x1={x} y1={988} x2={x + d} y2={FL - 6} stroke="#11151c" strokeWidth={5} strokeLinecap="round" />)}
      <rect x={x - 3.5} y={955} width={7} height={34} fill="#1a1f28" />
      <rect x={x - 34} y={947} width={68} height={11} rx={5} fill={c} stroke="#0a0d12" strokeWidth={2} />
      <path d={`M ${x - 30} 952 L ${x - 40} ${bt + 10} Q ${x - 41} ${bt} ${x - 32} ${bt} L ${x - 26} ${bt} L ${x - 20} 950 Z`} fill={c} stroke="#0a0d12" strokeWidth={2} />
      {w === "ego" && <path d={`M ${x - 35} ${bt + 14} L ${x - 26} 938`} stroke="#ff8a3d" strokeWidth={4} />}
    </g>
  );
};

/* ───────── летящий реквизит ───────── */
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
/** Телефон OBSESSION: брошен на день 3 → лежит на полу → поднят на день 4. */
const ObsPhoneFloor: React.FC<{ ts: number; from: { x: number; y: number } }> = ({ ts, from }) => {
  if (ts < 18.88 || ts > 27.85) return null;
  const u = clamp((ts - 18.88) / 0.3, 0, 1), x = lerp(from.x, 612, eo(u)), y = u < 1 ? lerp(from.y, FL - 4, ei(u)) - 40 * Math.sin(Math.PI * u) : FL - 4;
  return <g transform={`translate(${x} ${y}) rotate(${u < 1 ? 600 * u : 90})`}><Phone lit={ts > 25.7 && ts < 27.85 ? 1 : 0.35} /></g>;
};
const CanFly: React.FC<{ ts: number; from: { x: number; y: number } }> = ({ ts, from }) => {
  if (ts < 37.72 || ts > 41.4) return null;
  const u = clamp((ts - 37.72) / 0.4, 0, 1), x = lerp(from.x, 380, u), y = u < 1 ? from.y - 120 * Math.sin(Math.PI * u) + (FL - 5 - from.y) * u * u : FL - 5;
  return <g transform={`translate(${x} ${y}) rotate(${u * 540}) scale(1 0.55)`}><Can /></g>;
};
const SPARK_W: [number, number, number][] = [[9.4, 13.0, 0.5], [13.0, 13.95, 1], [15.05, 25.0, 0.55], [39.58, WIN, 0.9]];
const Sparks: React.FC<{ ts: number }> = ({ ts }) => {
  const out: React.ReactNode[] = [];
  for (const [a, b, dens] of SPARK_W) {
    if (ts < a || ts > b + 0.35) continue;
    const n = Math.floor((b - a) / 0.05);
    for (let i = Math.max(0, Math.floor((ts - a) / 0.05) - 8); i <= Math.min(n, Math.floor((ts - a) / 0.05)); i++) {
      if (random(`sd${a}${i}`) > dens * (ts > D7 ? 1.1 : 0.8)) continue;
      const t0 = a + i * 0.05, age = ts - t0;
      if (age < 0 || age > 0.32) continue;
      const vx = (random(`spx${a}${i}`) - 0.5) * 150, vy = 150 + random(`spy${a}${i}`) * 140, x0 = 556 + random(`sp0${a}${i}`) * 56;
      const x = x0 + vx * age, y = 882 - vy * age + 700 * age * age;
      out.push(<line key={`${a}${i}`} x1={x} y1={y} x2={x - vx * 0.025} y2={y + (vy - 1400 * age) * 0.025} stroke="#ff7a5c" strokeWidth={1.6} strokeLinecap="round" opacity={1 - age / 0.32} />);
    }
  }
  return <g>{out}</g>;
};
const TAPE = <g><rect x={-6} y={-5} width={12} height={9} rx={2} fill="#e9e4d8" stroke="#9a948a" strokeWidth={1} /><line x1={-6} y1={-1} x2={6} y2={-1} stroke="#b9b2a5" strokeWidth={1} /></g>;
const holdNode = (k: HoldX | undefined, w: Who, ts: number) =>
  k === "kb" ? { node: <g transform="translate(0 -2)"><KbSide /></g>, level: true }
    : k === "phone" ? { node: <g>{w === "obs" && ts > 48.4 && <><circle cx={0} cy={9} r={26} fill="#ffd36b" opacity={0.25} /><g transform="scale(-1 1)"><rect x={-27} y={-36} width={54} height={22} rx={11} fill="#0b0d11" stroke={C.gold} strokeWidth={2} /><text x={0} y={-19} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={15} fill={C.gold}>$1,000</text></g></>}<Phone lit={0.9} /></g>, level: w === "obs" && ts > 48.4 }
      : k === "can" ? { node: <Can /> } : undefined;

/* ───────── плашки (компактные, справа сверху у монитора, правая граница RX) ───────── */
type LCard = { w: Who; land: number; b: number; kind: "limit" | "bank" | "dad" | "mom"; k?: number };
const LCARDS: LCard[] = [
  { w: "ego", land: 9.0, b: 10.4, kind: "limit" }, { w: "mot", land: 9.08, b: 10.9, kind: "limit" }, { w: "obs", land: 9.16, b: 9.9, kind: "limit" }, { w: "dis", land: 9.24, b: 9.8, kind: "limit" },
  { w: "mot", land: 9.6, b: 10.9, kind: "bank", k: 1 },
  { w: "ego", land: 18.2, b: 19.5, kind: "dad" }, { w: "mot", land: 18.28, b: 19.6, kind: "dad" }, { w: "obs", land: 18.36, b: 19.2, kind: "dad" }, { w: "dis", land: 18.44, b: 19.3, kind: "dad" },
  { w: "obs", land: 25.7, b: 27.08, kind: "mom" }, { w: "dis", land: 25.78, b: 27.2, kind: "mom" }, { w: "mot", land: 25.86, b: 27.0, kind: "mom" },
];
const CARD_WH: Record<LCard["kind"], [number, number]> = { limit: [250, 70], bank: [190, 64], dad: [270, 100], mom: [300, 100] };
const Heart: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <path transform={`translate(${x} ${y}) scale(${s})`} d="M 0 6 C -2 -2 -14 -2 -14 7 C -14 14 -4 19 0 24 C 4 19 14 14 14 7 C 14 -2 2 -2 0 6 Z" fill="#EF4444" />
);
const LaneCard: React.FC<{ c: LCard; ts: number; top: number; s: number }> = ({ c, ts, top, s }) => {
  const a = c.land - 0.1;
  if (ts < a || ts > c.b) return null;
  const [cw, ch] = CARD_WH[c.kind], sw = cw * s, sh = ch * s;
  const cx = RX - sw / 2, cy = top + 14 * s + sh / 2 + (c.k ?? 0) * 78 * s;
  const fall = ei((ts - a) / 0.1), dy = -(cy - top + sh) * (1 - fall);
  const sc = ts < c.land ? 1.12 : lerp(1.12, 1, eo((ts - c.land) / 0.14)), op = clamp((c.b - ts) / 0.12, 0, 1) * clamp((ts - a) / 0.03, 0, 1);
  const L = -cw / 2, Tt = -ch / 2, sms = c.kind === "dad" || c.kind === "mom";
  const acc = c.kind === "limit" ? "#f59e0b" : c.kind === "bank" ? C.red : c.kind === "mom" ? "#EF4444" : "#9aa4b1";
  const t2 = (s0: string, x: number, y: number, size: number, fill: string, anchor: "start" | "end" = "start", ls = 0) => <text x={x} y={y} textAnchor={anchor} fontFamily={FONT} fontWeight={700} fontSize={size} letterSpacing={ls} fill={fill}>{s0}</text>;
  const typed = (txt: string, t0: number) => txt.slice(0, Math.max(0, Math.floor((ts - t0) * 32)));
  return (
    <g opacity={op} transform={`translate(${cx} ${cy + dy}) scale(${sc * s})`}>
      <rect x={L + 4} y={Tt + 6} width={cw} height={ch} rx={12} fill="#000" opacity={0.45} />
      <rect x={L} y={Tt} width={cw} height={ch} rx={12} fill="#0d1219" stroke={acc} strokeWidth={2} />
      <rect x={L} y={Tt + 10} width={5} height={ch - 20} rx={2.5} fill={acc} />
      {c.kind === "limit" && <>{t2("CLAUDE · LIMIT", L + 16, Tt + 22, 14, "#f5b36b", "start", 2)}{t2("$200", L + 16, Tt + 58, 34, "#ffffff")}{t2("/MONTH", L + 92, Tt + 58, 20, "#f59e0b")}</>}
      {c.kind === "bank" && <>{t2("MY BANK", L + 16, Tt + 21, 13, "#9aa4b1", "start", 2)}{t2("$43.17", L + 16, Tt + 54, 30, C.red)}</>}
      {sms && <>
        {t2(c.kind === "dad" ? "DAD" : "MOM", L + 16, Tt + 21, 14, "#cdd6e1", "start", 3)}
        {c.kind === "mom" && <Heart x={L + 62} y={Tt + 8} s={0.55} />}
        <rect x={L + 14} y={Tt + 30} width={cw - 28} height={28} rx={10} fill="#1f2937" />
        {c.kind === "dad" ? t2("still $0? lol", L + 24, Tt + 50, 19, "#e8eef5") : t2(typed("whatever happens —", c.land + 0.1), L + 24, Tt + 50, 18, "#e8eef5")}
        {(c.kind === "mom" || ts > c.land + 0.45) && <rect x={L + 14} y={Tt + 64} width={cw - 28} height={28} rx={10} fill="#1f2937" />}
        {c.kind === "dad" ? ts > c.land + 0.45 && t2("told ya.", L + 24, Tt + 84, 19, "#e8eef5") : t2(typed("i'm proud of you.", c.land + 0.7), L + 24, Tt + 84, 18, "#e8eef5")}
      </>}
    </g>
  );
};
const PAYS: Record<Who, [number, number][]> = { ego: [], mot: [], obs: OPAY, dis: DPAY };
const moneyOf = (w: Who, ts: number) => {
  let m = 0;
  PAYS[w].forEach(([t, v], i) => { if (ts >= t) m = lerp(i ? PAYS[w][i - 1][1] : 0, v, eo((ts - t) / 0.3)); });
  return m;
};
const STAMPS: [Who, number, string, string][] = [["ego", 19.9, "GAVE UP", "#EF4444"], ["mot", 20.9, "QUIT", "#EF4444"], ["obs", WIN, "1ST · WINNER", C.gold], ["dis", 46.3, "OUT OF TIME", "#8fb3d9"]];
const LaneInfo: React.FC<{ w: Who; ts: number; top: number; h: number; s: number; gray: number }> = ({ w, ts, top, h, s, gray }) => {
  const m = moneyOf(w, ts), col = mixHex(COL[w], "#6b7380", gray), full = m >= 1000;
  const pay = PAYS[w].find(([t]) => ts >= t - 0.08 && ts < t + 0.9);
  return (
    <g>
      <text x={36} y={top + 46 * s} fontFamily={FONT} fontWeight={700} fontSize={30 * s} letterSpacing={3 * s} fill={col} stroke="#05070a" strokeWidth={7 * s} paintOrder="stroke">{NAME[w]}</text>
      <text x={36 + 186 * s} y={top + 48 * s} fontFamily={FONT} fontWeight={700} fontSize={46 * s} fill={full ? C.gold : mixHex("#ffffff", "#8d99a6", gray)} stroke="#05070a" strokeWidth={8 * s} paintOrder="stroke">
        ${Math.round(m).toLocaleString("en-US")}<tspan fontSize={20 * s} fill="#8d99a6"> / $1,000</tspan>
      </text>
      <rect x={36} y={top + 60 * s} width={380 * s} height={7 * s} rx={3.5 * s} fill="#141922" stroke="#2c3541" strokeWidth={1.2} />
      <rect x={36} y={top + 60 * s} width={380 * s * clamp(m / 1000, 0, 1)} height={7 * s} rx={3.5 * s} fill={full ? C.gold : COL[w]} />
      {pay && (() => {
        const [t, v] = pay, i = PAYS[w].findIndex((p) => p[0] === t), add = v - (i ? PAYS[w][i - 1][1] : 0);
        const fall = ei((ts - t + 0.08) / 0.08), k = ts < t ? 1.2 : lerp(1.2, 1, backOut((ts - t) / 0.2)), op = clamp((t + 0.9 - ts) / 0.15, 0, 1);
        return (
          <g opacity={op} transform={`translate(${36 + 470 * s} ${top + 34 * s - 50 * s * (1 - fall)}) scale(${k * s * 0.62})`}>
            <rect x={-82} y={-30} width={164} height={60} rx={30} fill="#0f1a12" stroke={w === "obs" ? "#ff8a5c" : "#22c55e"} strokeWidth={4} />
            <text x={0} y={13} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={36} fill={w === "obs" ? "#ffb08a" : "#4ade80"}>+${add}</text>
          </g>
        );
      })()}
      {STAMPS.filter(([sw, t]) => sw === w && ts >= t).map(([, t, txt, sc]) => {
        const k = lerp(1.7, 1, eo((ts - t) / 0.16)), fs = Math.min((txt === "QUIT" ? 70 : 52) * s, 56), wd = txt.length * 0.5 * fs + 36 * Math.min(s, 1);
        const x = h > 400 ? RX - wd / 2 - 10 : Math.min(700, RX - wd / 2 - 10);
        return (
          <g key={txt} opacity={eo((ts - t) / 0.06)} transform={`translate(${x} ${top + h * (h > 400 ? 0.42 : 0.6)}) rotate(-7) scale(${k})`}>
            <rect x={-wd / 2} y={-fs * 0.74} width={wd} height={fs * 1.12} rx={9 * s} fill="#05070a" fillOpacity={0.6} stroke={sc} strokeWidth={6 * s} />
            <text x={0} y={fs * 0.27} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={fs} letterSpacing={3 * s} fill={sc}>{txt}</text>
          </g>
        );
      })}
    </g>
  );
};

/* ───────── текст: «выстрел» по кривой с лёгкой инерцией ───────── */
const Pop: React.FC<{ ts: number; a: number; b: number; x: number; y: number; text: string; size: number; anchor?: "start" | "middle"; glow?: string }> = ({ ts, a, b, x, y, text, size, anchor = "start", glow }) => {
  if (ts < a || ts > b) return null;
  const age = ts - a, k = lerp(1.45, 1, backOut(age / 0.24)), op = clamp(age / 0.05, 0, 1) * clamp((b - ts) / 0.15, 0, 1);
  const sh = age < 0.25 ? 1 - age / 0.25 : 0, fr = Math.floor(ts * 60);
  const jx = (random(`px${fr}${a}`) - 0.5) * 10 * sh, jy = (random(`py${fr}${a}`) - 0.5) * 8 * sh;
  const words = parse(text), tsp = words.map((q, i) => <tspan key={i} fill={q.c}>{q.w}{i < words.length - 1 ? " " : ""}</tspan>);
  return (
    <g opacity={op} transform={`translate(${x + jx} ${y + jy}) scale(${k})`}>
      {glow && <text textAnchor={anchor} fontFamily={FONT} fontWeight={700} fontSize={size} fill="none" stroke={glow} strokeWidth={size * 0.42} strokeOpacity={0.16} strokeLinejoin="round">{tsp}</text>}
      {glow && <text textAnchor={anchor} fontFamily={FONT} fontWeight={700} fontSize={size} fill="none" stroke={glow} strokeWidth={size * 0.2} strokeOpacity={0.3} strokeLinejoin="round">{tsp}</text>}
      <text textAnchor={anchor} fontFamily={FONT} fontWeight={700} fontSize={size} stroke="#05070a" strokeWidth={size * 0.13} strokeLinejoin="round" paintOrder="stroke">{tsp}</text>
    </g>
  );
};
const LSHOUTS: [Who, number, number, string, number][] = [["ego", 6.1, 7.6, "EASY.", 58], ["mot", 6.35, 7.4, "LET'S ^GOOO!^", 54], ["ego", 9.3, 10.7, "*SCAM.*", 60], ["mot", 9.35, 10.8, "$200?!", 60]];

/* ───────── хук: батя в двери (полный экран) ───────── */
const KIDS: [Who, number][] = [["ego", 300], ["mot", 405], ["obs", 510], ["dis", 615]];
const READY = std({ lean: -6, head: -10, aF: [34, 104], aB: [22, 104] });
const KID_SHAME: Record<Who, Pose> = { ego: P.egoStand, mot: Q.shame2, obs: P.obsStand, dis: P.disStand };
const Intro: React.FC<{ ts: number; tf: number }> = ({ ts, tf }) => {
  if (ts > SPLIT + 0.75) return null;
  const z = kv(ts, [[0, 1.75], [3.5, 1.9, "io"], [3.6, 2.15, "o"], [SPLIT + 0.7, 2.22, "io"]]), cx = kv(ts, [[0, 370], [3.5, 360, "io"], [3.6, 458, "o"], [SPLIT + 0.7, 462]]), cy = 870;
  const fade = 1 - eio((ts - SPLIT - 0.15) / 0.5), flare = kv(ts, [[0, 0.35], [3.55, 0.35], [3.62, 2.0, "o"], [4.2, 1.3, "io"]]);
  const lp = ts < 3.6, dpose = lp ? { ...Q.dadLaugh, lean: Q.dadLaugh.lean + 4 * Math.sin(ts * 13) } : blend(Q.dadLaugh, Q.dadStand, ts, 3.6, 0.15, eo);
  return (
    <g opacity={fade} transform={`translate(540 960) scale(${z}) translate(${-cx} ${-cy})`}>
      <rect x={-900} y={200} width={2800} height={FL - 200} fill="url(#inW)" />
      <rect x={-900} y={FL} width={2800} height={800} fill="url(#inF)" />
      {[10, 26, 50, 86, 140, 210, 300].map((d, i) => <line key={i} x1={-900} y1={FL + d} x2={1900} y2={FL + d} stroke="#000" strokeOpacity={0.3} strokeWidth={2} />)}
      <rect x={-900} y={FL - 10} width={2800} height={10} fill="#07090d" />
      <rect x={420} y={700} width={90} height={64} fill="#141a24" stroke="#3a3326" strokeWidth={3} />
      <rect x={430} y={710} width={70} height={44} fill="#2a2f3a" />
      <Door open={1} />
      <g clipPath="url(#inDoor)">
        <Stick x={118} y={gy(dpose) - (lp ? Math.abs(Math.sin(ts * 13)) * 5 : 0)} pose={dpose} face={1} sc={1.12} color={DADC} glow={0.3} t={tf} wear={null} faceless liveSpeed={lp ? 4 : 0.4}
          holdF={{ node: <Phone lit={0.9} /> }} />
      </g>
      {KIDS.map(([w, x], i) => {
        const pose = ts < 3.55 ? KID_SHAME[w] : blend(Q.coil, READY, ts, 3.6 + i * 0.03, 0.12, eo);
        const col = mixHex(DEAD, COL[w], clamp(flare, 0, 1));
        return (
          <g key={w}>
            <ellipse cx={x} cy={FL + 4} rx={46} ry={6} fill={COL[w]} opacity={0.12 * flare} />
            <Stick x={x} y={gy(pose)} pose={pose} face={-1} sc={1} color={col} glow={flare} t={tf + i * 7} wear={WEAR0[w]} faceless live={0.8} liveSpeed={ts < 3.6 ? 1 : 2} />
            <text x={x} y={FL + 34} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={13} letterSpacing={1.5} fill={COL[w]} opacity={0.5 + 0.5 * clamp(flare - 0.35, 0, 1)}>{NAME[w]}</text>
          </g>
        );
      })}
    </g>
  );
};
/** Светящиеся линии раскола экрана на 4 полосы. */
const SplitLines: React.FC<{ ts: number }> = ({ ts }) => {
  if (ts < SPLIT || ts > SPLIT + 1.2) return null;
  const out = clamp((SPLIT + 1.2 - ts) / 0.4, 0, 1);
  return (
    <g opacity={out}>
      {[0, 1, 2, 3, 4].map((i) => {
        const u = eo((ts - SPLIT - i * 0.04) / 0.28), y = TOP + i * LH, half = 540 * u;
        return (
          <g key={i}>
            <line x1={540 - half} y1={y} x2={540 + half} y2={y} stroke="#ffd98a" strokeWidth={18} strokeOpacity={0.18} />
            <line x1={540 - half} y1={y} x2={540 + half} y2={y} stroke="#ffffff" strokeWidth={3} />
          </g>
        );
      })}
    </g>
  );
};

/* ───────── полоса ───────── */
const Lane: React.FC<{ w: Who; ts: number; tf: number; frame: number }> = ({ w, ts, tf, frame }) => {
  const rev = revealOf(w, ts);
  if (rev <= 0) return null;
  const { top, h } = laneBox(w, ts), s = scaleOf(ts > FIN && w === "obs" ? 650 : h);
  const cam = laneCam(w, ts, frame, h), cs = AT[w](ts), wear = wearOf(w, ts);
  const neon = neonOf(w, ts), red = redOf(w, ts), gray = grayOf(w, ts), ca = caOf(w, ts);
  const col = mixHex(mixHex(DEAD, COL[w], clamp(neon, 0, 1)), "#ff2b2b", red * (w === "obs" ? 0.5 : 0.85));
  const ls = 1 + 0.1 * (1 - rev), mid = top + h / 2;
  const world = `translate(${540 + cam.sx} ${mid + cam.sy}) rotate(${cam.rot}) scale(${cam.z * ls}) translate(${-cam.cx} ${-cam.cy})`;
  const flash = (t0: number) => { const r0 = rf(t0); return frame >= r0 && frame < r0 + 2; };
  const imp = (w === "mot" && flash(MOT_IMP)) || (w === "obs" && flash(WIN));
  const taped = w === "obs" && ts > 14.95 && ts < FIN;
  const hc = headPos(cs.pose, cs.x, cs.y, cs.face, 1);
  const chairX = w === "mot" && ts >= 14.0 ? lerp(470, 405, eo((ts - 14.0) / 0.3)) : w === "obs" && ts >= 27.35 && ts < 35.0 ? lerp(470, 430, eo((ts - 27.35) / 0.3)) : 470;
  const chairFace = w === "ego" ? (Math.abs(cs.face) < 0.05 ? 0.05 : cs.face) : 1;
  const vig = kv(ts, VIG[w]), vin = kv(ts, VIN[w]);
  const redT = w === "obs" ? Math.max(red * 0.3, ts > 15.05 && ts < FIN ? 0.03 + 0.03 * Math.sin(ts * 5) : 0) : red * 0.22;
  const stick = (c: string, glow: number, op = 1, dx = 0, simple = false) => (
    <Stick x={cs.x + dx} y={cs.y} pose={cs.pose} face={cs.face} sc={1} color={c} glow={glow} opacity={op} t={tf} wear={simple ? null : wear} faceless gearRot={w === "mot" ? motGear(ts) : undefined}
      emo={simple ? undefined : { tremble: cs.trem ?? 0 }} holdF={simple ? undefined : taped && !cs.hold ? { node: TAPE } : holdNode(cs.hold, w, ts)} holdB={simple ? undefined : taped ? { node: TAPE } : undefined}
      live={simple ? 0 : cs.live ?? 1} liveSpeed={cs.ls ?? 1} />
  );
  const relCs = motAt(MOT_THROW), rel = handPos(relCs.pose, relCs.x, relCs.y, relCs.face, 1);
  const capCs = motAt(CAP_OFF), capFrom = headPos(capCs.pose, capCs.x, capCs.y, capCs.face, 1);
  const flCs = obsAt(18.87), flFrom = handPos(flCs.pose, flCs.x, flCs.y, flCs.face, 1);
  const canCs = obsAt(37.71), canFrom = handPos(canCs.pose, canCs.x, canCs.y, canCs.face, 1);
  const dad = w === "obs" && ts > 47.4;
  const dpose = ts < 49.1 ? Q.dadStand : blend(Q.dadStand, P.dadDrop, ts, 49.1, 0.18, ei), dHand = handPos(Q.dadStand, 118, gy(Q.dadStand), 1, 1.12);
  const cy0 = mid - (h / 2) * rev;
  return (
    <g>
      <defs>
        <clipPath id={`lc_${w}`}><rect x={0} y={cy0} width={1080} height={h * rev} /></clipPath>
        <linearGradient id={`wl_${w}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={TH[w].w0} /><stop offset="1" stopColor={TH[w].w1} /></linearGradient>
        <linearGradient id={`fl_${w}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={TH[w].f0} /><stop offset="1" stopColor={TH[w].f1} /></linearGradient>
        <radialGradient id={`mg_${w}`} cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={MON_BG[monOf(w, ts)]} stopOpacity={0.3} /><stop offset="1" stopColor={MON_BG[monOf(w, ts)]} stopOpacity={0} /></radialGradient>
        <radialGradient id={`ha_${w}`} cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor={col} stopOpacity={0.5} /><stop offset="1" stopColor={col} stopOpacity={0} /></radialGradient>
        <radialGradient id={`vg_${w}`} cx="0.5" cy="0.5" r="0.72"><stop offset={vin} stopColor="#000" stopOpacity={0} /><stop offset="1" stopColor="#000" stopOpacity={vig} /></radialGradient>
        <clipPath id={`dc_${w}`}><rect x={72} y={600} width={91} height={FL - 598} /></clipPath>
      </defs>
      <g clipPath={`url(#lc_${w})`}>
        <rect x={0} y={top} width={1080} height={h} fill="#07090d" />
        <g transform={world}>
          <Backdrop w={w} ts={ts} />
          {dad && (
            <g clipPath={`url(#dc_${w})`}>
              <Stick x={118} y={gy(dpose)} pose={dpose} face={1} sc={1.12} color={DADC} glow={0.3} t={tf} wear={null} faceless liveSpeed={0.4} holdF={ts < 49.12 ? { node: <Phone lit={0.8} /> } : undefined} />
            </g>
          )}
          {dad && ts >= 49.12 && (() => { const u = clamp((ts - 49.12) / 0.3, 0, 1); return <g transform={`translate(${dHand.x + 6 * u} ${u < 1 ? lerp(dHand.y, FL - 4, ei(u)) : FL - 4}) rotate(${u < 1 ? 300 * u : 90})`}><Phone lit={0.5} /></g>; })()}
          <Chair w={w} x={chairX} face={chairFace} />
          <Desk w={w} ts={ts} hold={cs.hold} />
          <ellipse cx={(cs.x + hc.x) / 2} cy={(cs.y + hc.y) / 2} rx={95} ry={135} fill={`url(#ha_${w})`} opacity={0.6 * clamp(neon, 0, 2.4) / 2.4} />
          {ca > 0 && stick("#ff1f4b", 0, 0.55, ca, true)}
          {ca > 0 && stick("#22e6ff", 0, 0.55, -ca, true)}
          {stick(col, clamp(neon, 0.05, 2.4))}
          {w === "mot" && <MotKb ts={ts} from={rel} />}
          {w === "mot" && <MotCap ts={ts} from={capFrom} />}
          {w === "obs" && <ObsPhoneFloor ts={ts} from={flFrom} />}
          {w === "obs" && <CanFly ts={ts} from={canFrom} />}
          {w === "obs" && <Sparks ts={ts} />}
          {imp && (
            <g>
              <rect x={-3000} y={-3000} width={8000} height={8000} fill="#ffffff" />
              {stick("#000", 0, 1, 0, true)}
              {w === "mot" && <g transform={`translate(${IMPM.x} ${IMPM.y})`}>{Array.from({ length: 10 }, (_, i) => <line key={i} x1={0} y1={0} x2={Math.cos(i * 0.63) * 60} y2={Math.sin(i * 0.63) * 60} stroke="#000" strokeWidth={4} />)}</g>}
            </g>
          )}
        </g>
        {redT > 0.01 && <rect x={0} y={top} width={1080} height={h} fill="#ff1a1a" opacity={redT} />}
        <rect x={0} y={top} width={1080} height={h} fill={`url(#vg_${w})`} />
        {gray > 0 && <rect x={0} y={top} width={1080} height={h} fill="#0b0d11" opacity={0.5 * gray} />}
        {ts < FIN + 0.3 && <g opacity={w === "obs" ? 1 - eo((ts - FIN) / 0.3) : 1}>
          <rect x={0} y={top} width={1080} height={92 * s} fill="url(#lgT)" />
          {LCARDS.filter((c) => c.w === w).map((c, i) => <LaneCard key={i} c={c} ts={ts} top={top} s={s} />)}
          <LaneInfo w={w} ts={ts} top={top} h={h} s={s} gray={gray} />
        </g>}
        {w !== "obs" && ts > FIN && <rect x={0} y={top} width={1080} height={h} fill="#05070a" opacity={0.85 * eo((ts - FIN) / 0.6)} />}
      </g>
      {rev > 0.95 && !(w === "obs" && ts > FIN + 0.5) && <><rect x={0} y={top - 2} width={1080} height={4} fill="#05070a" /><rect x={0} y={top - 1} width={1080} height={2} fill={mixHex(COL[w], "#3a4250", gray)} opacity={0.75} /></>}
    </g>
  );
};

/* ───────── шапка и финал ───────── */
const Hud: React.FC<{ ts: number }> = ({ ts }) => {
  const out = 1 - eio((ts - 46.8) / 0.4);
  if (out <= 0) return null;
  const hk = clamp((SPLIT + 0.15 - ts) / 0.15, 0, 1);
  const k = lerp(1.3, 1, backOut((ts - SPLIT - 0.18) / 0.3)), on = clamp((ts - SPLIT - 0.18) / 0.08, 0, 1);
  const d = dayAt(ts), dt = DAYS[d - 1][0], fk = ts >= D1 ? lerp(1.35, 1, backOut((ts - dt) / 0.25)) : 1, fl = ts >= D1 ? clamp(1 - (ts - dt) / 0.25, 0, 1) : 0, clk = clockAt(ts);
  return (
    <g opacity={out}>
      {hk > 0 && <g opacity={hk} transform={`translate(0 ${-60 * (1 - hk)})`}><Shout ts={ts + 10} a={10} b={30} y={322} text="DAD SAID WE CAN'T MAKE | ^$1,000^ WITH AI IN *7 DAYS*" size={62} /></g>}
      {on > 0 && (
        <g opacity={on}>
          <g transform={`translate(540 226) scale(${k})`}>
            <text x={0} y={0} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={64} letterSpacing={1} fill="#ffffff" stroke="#05070a" strokeWidth={10} paintOrder="stroke">
              WHO MAKES <tspan fill={C.gold}>$1,000</tspan> FIRST?
            </text>
          </g>
          <text x={150} y={278} fontFamily={FONT} fontWeight={700} fontSize={24} letterSpacing={4} fill="#9aa4b1">7 DAYS · AI CHALLENGE</text>
          {ts >= D1 && <g transform={`translate(${RX} 280) scale(${fk})`}>
            {fl > 0 && <rect x={-200} y={-40} width={210} height={52} rx={10} fill="#ffffff" opacity={0.3 * fl} />}
            <text x={0} y={0} textAnchor="end" fontFamily={FONT} fontWeight={700} fontSize={40} fill="#ffffff" stroke="#05070a" strokeWidth={8} paintOrder="stroke">
              DAY {d}<tspan fontSize={24} fill="#8d99a6">/7</tspan>{clk && <tspan fontSize={30} fill={clk === "23:59" ? C.red : "#cfd6df"}>{`  ${clk}`}</tspan>}
            </text>
          </g>}
        </g>
      )}
    </g>
  );
};
const FINAL: [number, string, number][] = [[TXT, "EGO QUITS ON DAY 2.", 60], [TXT + 0.35, "MOTIVATION DIES ON DAY 3.", 60], [TXT + 0.7, "DISCIPLINE TAKES 30 DAYS.", 60], [TXT + 1.1, "*OBSESSION TAKES 7.*", 80]];
const Finale: React.FC<{ ts: number; frame: number }> = ({ ts, frame }) => {
  if (ts < 49.3) return null;
  const hx = 540 + (125 - kv(ts, FX)) * kv(ts, FZ), hy = 960 + (770 - 880) * kv(ts, FZ);
  return (
    <g>
      <Pop ts={ts} a={49.35} b={TXT + 0.6} x={clamp(hx + 40, 120, 600)} y={hy - 60} text="…HOW?" size={78} anchor="middle" />
      {ts > TXT && <rect x={0} y={0} width={1080} height={1920} fill="#05070a" opacity={0.72 * eo((ts - TXT) / 0.35)} />}
      {FINAL.map(([a, txt, size], i) => <Pop key={i} ts={ts} a={a} b={END + 1} x={480} y={830 + i * 84 + (i === 3 ? 26 : 0)} text={txt} size={size} anchor="middle" glow={i === 3 ? "#ff2b2b" : undefined} />)}
      {frame < 0 && null}
    </g>
  );
};

/* ───────── звук: одна клавиатура за раз, тишина, саб-бас, сухой фоли ───────── */
type SF = [number, string, number, number, number?];
const loopS = (file: string, t0: number, t1: number, vol: number, rate = 1, len = 4.0): SF[] => {
  const seg = len / rate, out: SF[] = [];
  for (let t = t0; t < t1 - 0.05; t += seg) out.push([t, file, vol, Math.min(seg, t1 - t), rate]);
  return out;
};
const TYP = "minds/typing_fast.mp3", THUD = "minds/punch_thud.mp3", CH = "minds/chair_heavy.mp3";
const flip = (t: number, sub = "minds/sub_soft.wav", v = 0.6): SF[] => [[t, "minds/day_flip.wav", 0.9, 0.45], [t, sub, v, 0.9]];
const SFX: SF[] = [
  [0.1, "minds/dad_laugh.mp3", 0.85, 2.25], [2.2, "minds/dad_laugh.mp3", 0.6, 1.4], [3.6, "minds/sub_big.wav", 1.0, 1.5], [3.6, THUD, 0.6, 0.5],
  [SPLIT, "minds/whoosh.mp3", 0.8, 0.6], [SPLIT, "minds/sub_mid.wav", 0.7, 0.9], [SPLIT + 0.18, "minds/whoosh.mp3", 0.4, 0.5, 1.3],
  ...flip(D1), [5.4, THUD, 0.3, 0.3, 1.6], [5.5, CH, 0.55, 0.9], [5.55, THUD, 0.2, 0.3, 1.8], [5.6, CH, 0.7, 0.9], [5.8, THUD, 0.3, 0.3, 1.6], [5.95, THUD, 0.2, 0.3, 1.8], [6.2, THUD, 0.3, 0.3, 1.6],
  [5.85, CH, 0.25, 0.9, 1.4], [6.3, "minds/whoosh.mp3", 0.45, 0.6], [6.82, "mindset/real_land.wav", 0.55, 0.5], [6.9, CH, 0.25, 0.9, 0.9], [7.05, CH, 0.5, 0.9], [7.35, CH, 0.6, 0.9], [7.5, CH, 0.2, 0.9, 1.4],
  ...loopS(TYP, 7.53, 9.0, 0.45),
  ...flip(D2), [9.0, "minds/sub_big.wav", 1.0, 1.5], [9.0, THUD, 0.8, 0.5], [9.08, THUD, 0.6, 0.5], [9.16, THUD, 0.5, 0.5], [9.24, THUD, 0.4, 0.5], [9.1, CH, 0.6, 0.9], [9.6, THUD, 0.45, 0.5],
  ...loopS(TYP, 9.4, 12.6, 0.5, 1.8), [9.6, "minds/sparks.mp3", 0.3, 1.6], [11.2, "minds/sparks.mp3", 0.3, 1.6],
  ...flip(D3, "minds/sub_mid.wav", 0.8), [13.0, "minds/sub_mid.wav", 0.85, 0.9], [13.0, THUD, 0.7, 0.5], ...loopS(TYP, 13.3, 13.75, 0.5), [13.75, "minds/key_hammer.mp3", 0.9, 0.73],
  [14.0, "minds/chair_shove.mp3", 0.8, 1.0], [OPUNCH, "minds/desk_slam.mp3", 0.75, 0.8], [OPUNCH + 0.03, "mindset/crack.mp3", 0.85, 1.2], [14.45, "minds/whoosh.mp3", 0.45, 0.6],
  [14.45, "minds/tape_rip.mp3", 0.6, 1.0], [14.68, "minds/whoosh.mp3", 0.9, 0.6], [MOT_IMP, "minds/kb_smash.mp3", 1.0, 1.8], [MOT_IMP, "minds/sub_big.wav", 1.0, 1.5], [15.0, "minds/tape_rip.mp3", 0.85, 1.0],
  ...loopS(TYP, 15.1, 18.2, 0.42, 1.8), [16.0, "mindset/real_land.wav", 0.4, 0.5], [16.5, "minds/sparks.mp3", 0.3, 1.6],
  [18.2, "minds/sub_mid.wav", 0.85, 0.9], [18.2, THUD, 0.5, 0.5], [18.28, THUD, 0.4, 0.5], [18.36, THUD, 0.35, 0.5], [18.44, THUD, 0.3, 0.5],
  [18.6, CH, 0.4, 0.9, 1.3], [18.85, "minds/whoosh.mp3", 0.6, 0.6], [18.88, THUD, 0.2, 0.3, 1.6], [19.15, "mindset/real_phone_drop.wav", 0.55, 0.9],
  [18.9, "minds/body_slide.mp3", 0.7, 1.6], [19.4, "minds/cap_thud.mp3", 0.7, 0.5], [19.9, "mindset/real_land.wav", 0.5, 0.5], [19.9, "minds/sub_mid.wav", 0.75, 0.9], [20.9, "minds/sub_big.wav", 0.85, 1.5],
  ...loopS(TYP, 20.2, 25.0, 0.42, 1.8), [21.5, "minds/sparks.mp3", 0.3, 1.6], [23.4, "minds/sparks.mp3", 0.3, 1.6],
  ...flip(D4, "minds/sub_mid.wav", 0.8), [D4, "minds/whoosh.mp3", 0.7, 0.6],
  // 25.0–25.6 — тишина
  [25.6, "minds/heart_slow.wav", 0.95, 1.5], [25.7, THUD, 0.22, 0.4], [27.1, "minds/gasp.mp3", 1.0, 0.9], [27.25, "minds/sub_big.wav", 1.0, 1.5], [27.35, "minds/chair_shove.mp3", 0.7, 1.0],
  ...loopS("mindset/real_run_steps.wav", 28.0, 33.6, 0.18, 0.75, 1.76), ...loopS(TYP, 28.2, 34.4, 0.28),
  [28.6, "minds/pay_p4.wav", 0.75, 0.9],
  ...flip(D5), ...loopS(TYP, 33.7, 34.75, 0.42, 1.4), [34.4, "minds/pay_p0.wav", 0.85, 0.9], [34.4, "minds/sub_soft.wav", 0.6, 0.7], [34.62, THUD, 0.45, 0.5], [35.0, "minds/pay_p4.wav", 0.75, 0.9],
  [35.0, CH, 0.5, 0.9], ...loopS(TYP, 35.2, 37.1, 0.45, 1.6), [36.3, "minds/pay_p2.wav", 0.85, 0.9], [36.3, "minds/sub_soft.wav", 0.6, 0.7], [36.5, THUD, 0.45, 0.5],
  ...flip(D6), [37.2, "minds/can_gulp.mp3", 0.6, 0.45], [37.62, "minds/can_crush.mp3", 0.75, 0.73], [37.72, "minds/whoosh.mp3", 0.4, 0.6], [38.12, "mindset/real_land.wav", 0.3, 0.5],
  [37.45, "minds/clock_tick.mp3", 0.3, 1.4], [38.4, THUD, 0.3, 0.3, 1.6], [38.6, "minds/pay_p4.wav", 0.85, 0.9], [38.6, "minds/sub_soft.wav", 0.6, 0.7], [38.75, THUD, 0.3, 0.3, 1.6],
  [39.4, CH, 0.5, 0.9], ...loopS(TYP, 39.6, WIN, 0.48, 1.7), [39.6, "minds/pay_p4.wav", 0.7, 0.9], [40.5, "minds/pay_p5.wav", 0.85, 0.9], [40.5, "minds/sub_soft.wav", 0.6, 0.7], [40.7, THUD, 0.45, 0.5],
  ...flip(D7, "minds/sub_mid.wav", 0.8), [41.8, "minds/sparks.mp3", 0.35, 1.6], [43.2, "minds/sparks.mp3", 0.4, 1.6], [44.6, "minds/sparks.mp3", 0.45, 1.3],
  [42.8, "minds/pay_p7.wav", 0.85, 0.9], [42.8, "minds/sub_soft.wav", 0.6, 0.7], [43.0, THUD, 0.45, 0.5], [43.6, "minds/pay_p4.wav", 0.7, 0.9], [44.3, "minds/heart_fast.wav", 0.85, 1.6], [45.4, CH, 0.3, 0.9, 0.9],
  [WIN, "minds/pay_p12.wav", 0.95, 0.9], [WIN, "minds/sub_big.wav", 1.0, 1.5], [WIN + 0.2, THUD, 0.5, 0.5], [46.3, "minds/sub_soft.wav", 0.6, 0.7],
  [FIN, "minds/whoosh.mp3", 0.7, 0.6], [FIN, "minds/sub_mid.wav", 0.6, 0.9], [47.15, "minds/chair_shove.mp3", 0.5, 1.0], [47.55, "minds/door_creak.mp3", 0.7, 1.0],
  ...loopS("mindset/real_run_steps.wav", 47.5, 48.5, 0.2, 0.75, 1.76), [48.6, "minds/sub_mid.wav", 0.8, 0.9], [49.42, "mindset/real_phone_drop.wav", 0.85, 0.9],
  [TXT, "minds/sub_soft.wav", 0.7, 0.7], [TXT + 0.35, "minds/sub_soft.wav", 0.7, 0.7], [TXT + 0.7, "minds/sub_soft.wav", 0.7, 0.7], [TXT + 1.1, "minds/sub_big.wav", 1.0, 1.5], [TXT + 1.4, "minds/heart_slow.wav", 0.5, 2.1],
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
  const order: Who[] = ["ego", "mot", "dis", "obs"];
  return (
    <AbsoluteFill style={{ background: "#05070a" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920" style={{ display: "block" }}>
        <defs>
          <linearGradient id="lgT" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#05070a" stopOpacity={0.7} /><stop offset="1" stopColor="#05070a" stopOpacity={0} /></linearGradient>
          <linearGradient id="inW" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#090c12" /><stop offset="1" stopColor="#1a2130" /></linearGradient>
          <linearGradient id="inF" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#241c16" /><stop offset="1" stopColor="#07090d" /></linearGradient>
          <linearGradient id="hallG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#6b4a26" /><stop offset="1" stopColor="#2a1b10" /></linearGradient>
          <clipPath id="inDoor"><rect x={72} y={600} width={91} height={FL - 598} /></clipPath>
        </defs>
        <g transform={`translate(${gx} ${gy2})`}>
          <Intro ts={ts} tf={tf} />
          {order.map((w) => <Lane key={w} w={w} ts={ts} tf={tf} frame={frame} />)}
          <SplitLines ts={ts} />
          {ts < 3.5 && <Pop ts={ts} a={0.3} b={3.5} x={300} y={640} text="HAHAHA" size={90} anchor="middle" />}
          <Hud ts={ts} />
          {LSHOUTS.map(([w, a, b, text, size], i) => {
            if (ts < a || ts > b) return null;
            const { top, h } = laneBox(w, ts), s = scaleOf(h);
            return <Pop key={i} ts={ts} a={a} b={b} x={40} y={top + h * 0.82} text={text} size={size * s} />;
          })}
          <Finale ts={ts} frame={frame} />
        </g>
      </svg>
      <Sound />
    </AbsoluteFill>
  );
};
