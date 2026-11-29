import React from "react";
import { AbsoluteFill, random, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { loadFont } from "@remotion/google-fonts/RussoOne";
import { World, Loc, Light } from "./World3D";
import { Figure, KeyInset, Crowd, Pose, Person } from "./Chars";
import WORDS from "./words.json";

const { fontFamily: RUSSO } = loadFont("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] });
const FPS = 30;
export const SEANS_FRAMES = Math.ceil(WORDS.total * FPS);
type V3 = [number, number, number];
type Word = { w: string; s: number; e: number; line: number };
const WD = WORDS.words as Word[];
const LS = WORDS.lines.map((l) => l.s);
const lineWords = (i: number) => WD.filter((w) => w.line === i);
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const io = (k: number) => (k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2);
const out3 = (k: number) => 1 - Math.pow(1 - k, 3);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp3 = (a: V3, b: V3, k: number): V3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const wordT = (line: number, idx: number) => lineWords(line)[Math.min(idx, lineWords(line).length - 1)]?.s ?? LS[line];

/** Открытость рта: только на словах реплики персонажа (line, слова from..to). */
const talk = (t: number, line: number, from: number, to = 99) => {
  const ws = lineWords(line).slice(from, to + 1);
  for (const w of ws) if (t >= w.s && t <= w.e + 0.04) return 0.35 + 0.65 * Math.abs(Math.sin(((t - w.s) / Math.max(0.12, w.e - w.s)) * Math.PI * 1.5));
  return 0;
};
const walk = (t: number, amp = 1): Pose => {
  const ph = Math.sin(t * 7.5) * amp;
  return { lHip: ph * 14, rHip: -ph * 14, lKn: Math.max(0, -ph) * 30, rKn: Math.max(0, ph) * 30, bob: -Math.abs(ph) * 10 };
};
const GARAGE_CROWD: Person[] = [
  { x: 440, y: 1168, h: 270, seed: 1, cig: true }, { x: 520, y: 1160, h: 262, seed: 2, back: true }, { x: 640, y: 1162, h: 265, seed: 3, flip: true },
  { x: 730, y: 1172, h: 280, seed: 4, cig: true, flip: true }, { x: 360, y: 1215, h: 340, seed: 5, flip: true }, { x: 840, y: 1225, h: 350, seed: 6 },
  { x: 930, y: 1300, h: 430, seed: 7, flip: true, cig: true }, { x: 230, y: 1290, h: 420, seed: 8 }, { x: 760, y: 1440, h: 600, seed: 9, back: true },
];
const BUGOR_CROWD: Person[] = [
  { x: 150, y: 1400, h: 720, seed: 11, cig: true }, { x: 330, y: 1280, h: 560, seed: 12 }, { x: 770, y: 1270, h: 560, seed: 13, flip: true },
  { x: 930, y: 1380, h: 720, seed: 14, flip: true }, { x: 240, y: 1200, h: 430, seed: 15 }, { x: 860, y: 1200, h: 430, seed: 16, cig: true, flip: true },
  { x: 560, y: 1150, h: 360, seed: 17 },
];
const QUEUE: Person[] = [
  { x: 60, y: 1420, h: 700, seed: 21, look: [-0.8, 0] }, { x: 190, y: 1380, h: 640, seed: 22, look: [-0.8, 0] }, { x: 300, y: 1340, h: 580, seed: 23, back: true },
  { x: 120, y: 1300, h: 520, seed: 24, cig: true },
];
const POCKETS: Pose = { lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" };
const HOLD_VCR: Pose = { lSh: 20, lEl: 30, lShape: "grip", rSh: 20, rEl: 30, rShape: "grip" };

type Punch = "push" | "whip" | "none";
type Ctx = { t: number; tl: number; k: number; dur: number };
type Shot = {
  loc: Loc; light: Light; a: [V3, V3]; b: [V3, V3]; fov: number; punch: Punch; label: string;
  hh?: number; mm?: number; poster?: boolean; tv?: number; flicker?: number; precip?: "rain" | "snow" | "window"; zoom?: number;
  draw?: (c: Ctx) => React.ReactNode;
};

const SHOTS: Shot[] = [
  // 0 крючок: пустая тумба под «Рубином», 19:20
  { loc: "foyer", light: "night", a: [[1.5, 1.6, 1.8], [1.5, 1.25, -5.4]], b: [[1.5, 1.35, -3.2], [1.5, 1.2, -5.4]], fov: 50, punch: "push", label: "СУББОТА · 19:20", hh: 19, mm: 20, poster: false, tv: 1, flicker: 0.08, precip: "window", zoom: 0 },
  // 1 утро, дверь салона снизу, замок
  { loc: "foyer", light: "morning", a: [[-3.2, 0.35, -3.4], [-3.7, 1.4, -6]], b: [[-3.45, 0.75, -4.7], [-3.6, 1.05, -6]], fov: 50, punch: "whip", label: "СУББОТА · 07:10", hh: 7, mm: 10, poster: true, precip: "window" },
  // 2 Саша, руки в карманах, ключ
  {
    loc: "foyer", light: "morning", a: [[2.6, 1.5, 4], [-0.5, 1.4, -5]], b: [[1.6, 1.45, 3], [-0.5, 1.4, -5]], fov: 50, punch: "none", label: "СУББОТА · 07:10", hh: 7, mm: 12, poster: true, precip: "window", zoom: 0.05,
    draw: ({ t, tl }) => {
      const kIn = out3(clamp((t - wordT(2, 7)) / 0.35));
      return (
        <>
          <Figure who="sasha" t={t} x={540} y={1660} h={1020} pose={{ ...POCKETS, head: Math.sin(tl * 0.8) * 3 }} look={[-0.5, 0.1]} eyes={0.7} />
          {kIn > 0 && <g transform={`translate(800 560) scale(${kIn})`}><KeyInset k={kIn} /></g>}
        </>
      );
    },
  },
  // 3 крыльцо сверху: снег, выметенная полоса, Кузьмич метёт
  {
    loc: "porch", light: "morning", a: [[2, 15, 11], [0, 0, -2.5]], b: [[1.4, 12.5, 9], [0, 0, -2.5]], fov: 45, punch: "push", label: "СУББОТА · 07:10", precip: "snow", zoom: 0.08,
    draw: ({ t, tl }) => {
      const sw = Math.sin(tl * 5);
      return (
        <>
          <Figure who="kuz" t={t} x={520 + sw * 6} y={1010} h={330} pose={{ lean: 14 + sw * 8, rSh: 25 + sw * 12, rEl: 55, rShape: "grip", lSh: 18 + sw * 10, lEl: 85, lShape: "grip" }} rItem="broom" look={[0, 1]} />
          <Crowd t={t} far={1100} people={[{ x: 880, y: 1260, h: 240, seed: 31, flip: true }, { x: 960, y: 1300, h: 260, seed: 32 }, { x: 140, y: 1150, h: 200, seed: 33, back: true }]} />
          <Figure who="sasha" t={t} x={lerp(250, 400, clamp(tl / 4))} y={lerp(1700, 1420, clamp(tl / 4))} h={420} back pose={{ ...POCKETS, ...walk(tl, tl < 4 ? 1 : 0) }} />
        </>
      );
    },
  },
  // 4 крыльцо, глаза в глаза: «Я ничего не видел»
  {
    loc: "porch", light: "morning", a: [[2.6, 1.6, 2.2], [0, 1.7, -6]], b: [[2.3, 1.6, 1.5], [0, 1.7, -6]], fov: 50, punch: "none", label: "СУББОТА · 07:15", precip: "snow", zoom: 0.05,
    draw: ({ t }) => (
      <>
        <Figure who="kuz" t={t} x={330} y={1640} h={1000} pose={{ rSh: 12, rEl: 70, rShape: "grip", lSh: 6, lEl: 10, head: -4 }} rItem="broom" mouth={talk(t, 4, 0, 3)} look={[-1, 0.4]} emo="worried" eyes={0.6} light={{ x: 1, k: 0.7 }} />
        <Figure who="sasha" t={t} x={810} y={1730} h={1080} flip pose={{ ...POCKETS, head: t > wordT(4, 5) ? 6 : 0 }} look={[0.8, 0]} emo={t > wordT(4, 5) ? "hard" : "neutral"} eyes={t > wordT(4, 5) ? 0.55 : 0.75} light={{ x: 1, k: 0.7 }} />
      </>
    ),
  },
  // 5 рывок к боковой двери: сапог «Сапогов»
  { loc: "porch", light: "morning", a: [[3.6, 1.5, 0.5], [6.6, 1.3, -6]], b: [[6.4, 1.3, -3.4], [6.55, 1.3, -6]], fov: 50, punch: "whip", label: "СУББОТА · 07:20", precip: "snow" },
  // 6 Рустем срывает афишу, чемодан
  {
    loc: "foyer", light: "day", a: [[-1.4, 1.6, 0.8], [-3.2, 1.4, -6]], b: [[-1.8, 1.55, -0.3], [-3.2, 1.4, -6]], fov: 50, punch: "push", label: "СУББОТА · 09:00", hh: 9, mm: 0, poster: false, precip: "window", zoom: 0.06,
    draw: ({ t }) => {
      const rip = t - wordT(6, 4);
      const reach = clamp((t - LS[6]) / 0.6) * (1 - clamp((rip - 0.3) / 0.5));
      const fall = clamp(rip / 1.1);
      return (
        <>
          <g transform={`translate(${250 + fall * 60} ${700 + fall * fall * 900}) rotate(${fall * 70})`} opacity={1 - clamp((fall - 0.85) / 0.15)}>
            <rect x={-115} y={-160} width={230} height={320} fill="#c9a35c" stroke="#3b2b26" strokeWidth={6} />
            <text x={0} y={-90} fontSize={50} textAnchor="middle" fontFamily={RUSSO} fill="#3b2b26">СЕАНС</text>
            <text x={0} y={-30} fontSize={44} textAnchor="middle" fontFamily={RUSSO} fill="#3b2b26">20:00</text>
            <text x={0} y={40} fontSize={30} textAnchor="middle" fontFamily={RUSSO} fill="#7a2a22">«КОБРА»</text>
            {rip > 0 && <path d="M-115 60 L-60 40 L-20 70 L30 45 L80 75 L115 50" stroke="#3b2b26" strokeWidth={5} fill="none" />}
          </g>
          <Figure who="rustem" t={t} x={500} y={1660} h={1030}
            pose={{ lSh: 30 + reach * 115, lEl: 20 + reach * 20, lDir: -1, lShape: reach > 0.5 ? "grip" : "open", rSh: 6, rEl: 4, rShape: "grip", head: -6 + reach * -6 }}
            rItem="suitcase" mouth={talk(t, 6, 8)} look={reach > 0.4 ? [-0.8, -0.8] : [0.6, 0.2]} emo="sad" eyes={0.65} />
          <Figure who="sasha" t={t} x={960} y={1790} h={1120} flip pose={POCKETS} look={[0.9, 0]} eyes={0.7} />
        </>
      );
    },
  },
  // 7 гаражи сбоку: старшие у бочки
  {
    loc: "garages", light: "day", a: [[11, 2.4, 7], [0, 1.2, -2]], b: [[6.5, 1.9, 4.6], [0.5, 1.2, -2]], fov: 50, punch: "push", label: "СУББОТА · 12:00", precip: "rain", zoom: 0.12,
    draw: ({ t }) => (
      <>
        <Crowd t={t} light={{ x: 1, k: 0.8 }} emo="hard" far={1300} people={GARAGE_CROWD} />
      </>
    ),
  },
  // 8 Бугор снизу: «К восьми — вор»
  {
    loc: "garages", light: "day", a: [[1.0, 0.3, 4.6], [1.2, 2.5, -2]], b: [[1.0, 0.35, 3.8], [1.2, 2.5, -2]], fov: 52, punch: "push", label: "СУББОТА · 12:00", precip: "rain", zoom: 0.06,
    draw: ({ t }) => {
      const pt = clamp((t - wordT(8, 6)) / 0.4);
      return (
        <>
          <Crowd t={t} light={{ x: 1, k: 0.8 }} emo="angry" far={1500} people={BUGOR_CROWD} />
          <Figure who="bugor" t={t} x={540} y={1840} h={1380} pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 20 + pt * 60, rEl: 10, rShape: pt > 0.5 ? "point" : "open", head: 3 }} mouth={talk(t, 8, 6)} look={[0, 0.5]} emo="angry" light={{ x: 1, k: 0.85 }} cast={0.5} />
        </>
      );
    },
  },
  // 9 город на Волге с высоты
  { loc: "city", light: "dusk", a: [[-34, 46, 78], [6, 0, -6]], b: [[-14, 40, 82], [12, 0, -6]], fov: 45, punch: "whip", label: "СУББОТА · 17:30", precip: "rain" },
  // 10 каморка дворника
  {
    loc: "kamorka", light: "dusk", a: [[1.6, 1.6, 3.6], [-0.6, 1.25, -1.6]], b: [[1.3, 1.55, 3.0], [-0.6, 1.25, -1.6]], fov: 52, punch: "push", label: "СУББОТА · 17:40", flicker: 0.12, precip: "window", zoom: 0.06,
    draw: ({ t, tl }) => (
      <>
        <Figure who="kuz" t={t} x={760} y={1650} h={900} pose={{ lSh: 6, lEl: 25, rSh: 6, rEl: 25, head: 5 }} look={[0.6, 0.8]} emo="sad" light={{ x: -1, k: 0.8 }} />
        <Figure who="sasha" t={t} x={lerp(180, 320, clamp(tl / 1.6))} y={1720} h={980} pose={{ ...POCKETS, ...walk(tl, tl < 1.6 ? 1 : 0) }} look={[0.8, 0]} eyes={0.7} />
      </>
    ),
  },
  // 11 связка ключей — одного нет
  { loc: "kamorka", light: "dusk", a: [[-1.25, 1.66, -0.15], [-1.96, 1.56, -0.6]], b: [[-1.55, 1.62, -0.4], [-1.96, 1.56, -0.6]], fov: 45, punch: "push", label: "СУББОТА · 17:40", flicker: 0.3 },
  // 12 Саша крупно: «Ты знаешь, кто»
  {
    loc: "kamorka", light: "dusk", a: [[0.6, 1.6, 1.4], [-2, 1.7, 0.6]], b: [[0.4, 1.6, 1.3], [-2, 1.7, 0.6]], fov: 50, punch: "none", label: "СУББОТА · 17:41", flicker: 0.1, zoom: 0.04,
    draw: ({ t }) => <Figure who="sasha" t={t} x={540} y={3020} h={2600} pose={POCKETS} mouth={talk(t, 12, 0, 2)} look={[0.7, 0]} emo="hard" eyes={0.55} breathe light={{ x: -1, k: 0.8 }} />,
  },
  // 13 через плечо Кузьмича: смотрит на НАШИ гаражи
  {
    loc: "kamorka", light: "dusk", a: [[-0.3, 1.62, 1.4], [1.1, 1.65, -2]], b: [[0.2, 1.68, 0.4], [1.1, 1.7, -2]], fov: 50, punch: "none", label: "СУББОТА · 17:41", flicker: 0.1, precip: "window", zoom: 0.1,
    draw: ({ t }) => <Figure who="kuz" t={t} x={250} y={2520} h={2300} back pose={{ lSh: 4, lEl: 8, rSh: 4, rEl: 8 }} />,
  },
  // 14 Кузьмич крупно, рука к шраму
  {
    loc: "kamorka", light: "dusk", a: [[-1.0, 1.6, 1.6], [1.4, 1.7, -1.2]], b: [[-0.8, 1.6, 1.3], [1.4, 1.7, -1.2]], fov: 50, punch: "push", label: "СУББОТА · 17:42", flicker: 0.12, zoom: 0.04,
    draw: ({ t, tl }) => {
      const up = io(clamp((tl - 0.2) / 0.8));
      return <Figure who="kuz" t={t} x={540} y={2980} h={2500} pose={{ lSh: 5, lEl: 10, rSh: 10 + up * 112, rEl: up * 115, rDir: -1, rHand: -60 * up, rShape: "open", head: -4 }} mouth={talk(t, 14, 0)} look={[-0.6, 0.7]} emo="sad" eyes={0.5} light={{ x: -1, k: 0.85 }} />;
    },
  },
  // 15 фойе ночью, 19:40: видик под телогрейкой
  {
    loc: "foyer", light: "night", a: [[1.1, 1.5, 3.2], [0.4, 1.3, -5]], b: [[0.7, 1.45, 2.3], [0.4, 1.3, -5]], fov: 50, punch: "whip", label: "СУББОТА · 19:40", hh: 19, mm: 40, poster: false, tv: 0.2, flicker: 0.08, precip: "window", zoom: 0.06,
    draw: ({ t }) => {
      const show = t >= wordT(15, 5);
      return (
        <>
          <Crowd t={t} light={{ x: 1, k: 0.75 }} far={1500} people={QUEUE} />
          <Figure who="kuz" t={t} x={560} y={1600} h={1060} pose={show ? HOLD_VCR : { lSh: 6, lEl: 20, rSh: 6, rEl: 20 }} rItem={show ? "vcr" : null} look={[0.7, 0.2]} emo="worried" eyes={0.6} />
          <Figure who="sasha" t={t} x={950} y={1800} h={1120} flip pose={POCKETS} look={[0.8, 0.2]} eyes={show ? 0.95 : 0.7} fear={show ? 0.4 : 0.1} />
        </>
      );
    },
  },
  // 16 «Не спрашивай откуда» — шёпот
  {
    loc: "foyer", light: "night", a: [[0.5, 1.5, 1.4], [0.2, 1.45, -5]], b: [[0.45, 1.5, 1.1], [0.2, 1.45, -5]], fov: 50, punch: "none", label: "СУББОТА · 19:40", hh: 19, mm: 40, poster: false, tv: 0.2, flicker: 0.05, precip: "window", zoom: 0.03,
    draw: ({ t }) => <Figure who="kuz" t={t} x={540} y={2380} h={1950} pose={HOLD_VCR} rItem="vcr" mouth={talk(t, 16, 0) * 0.6} look={[-0.9, 0.3]} emo="sad" eyes={0.45} light={{ x: 1, k: 0.85 }} />,
  },
  // 17 рывок: краска на рукаве Кузьмича
  {
    loc: "foyer", light: "night", a: [[0.2, 1.2, 0.8], [-1, 1.1, -5]], b: [[0.2, 1.2, 0.6], [-1, 1.1, -5]], fov: 50, punch: "whip", label: "СУББОТА · 19:41", hh: 19, mm: 41, poster: false, tv: 0.2, flicker: 0.06, precip: "window", zoom: 0.08,
    draw: ({ t }) => <Figure who="kuz" t={t} x={-80} y={2150} h={3200} pose={HOLD_VCR} rItem="vcr" paint={1} />,
  },
  // 18 обрыв: Саша с видиком, двадцать минут
  {
    loc: "foyer", light: "night", a: [[1.6, 1.4, 2.6], [1.4, 1.25, -5.4]], b: [[1.6, 1.4, 1.4], [1.4, 1.25, -5.4]], fov: 50, punch: "push", label: "СУББОТА · 19:40", hh: 19, mm: 40, poster: false, tv: 1, flicker: 0.1, precip: "window", zoom: 0.08,
    draw: ({ t }) => <><Crowd t={t} light={{ x: 1, k: 0.75 }} far={1500} people={QUEUE.map((q) => ({ ...q, x: q.x + 640 }))} /><Figure who="sasha" t={t} x={420} y={1600} h={1080} pose={HOLD_VCR} rItem="vcr" look={[0.1, 0.1]} emo="worried" eyes={0.8} fear={0.35} light={{ x: 1, k: 0.8 }} /></>,
  },
];

const shotAt = (t: number) => {
  let i = 0;
  for (let k = 0; k < LS.length; k++) if (t >= (k === 0 ? 0 : LS[k] - 0.05)) i = k;
  const s = i === 0 ? 0 : LS[i] - 0.05;
  const e = i + 1 < LS.length ? LS[i + 1] - 0.05 : WORDS.total;
  return { i, s, e };
};

const camOf = (sh: Shot, tl: number, dur: number, t: number) => {
  const k = io(clamp(tl / dur));
  let pos = lerp3(sh.a[0], sh.b[0], k);
  let tgt = lerp3(sh.a[1], sh.b[1], k);
  const p = 1 - out3(clamp(tl / 0.45));
  const dir = new THREE.Vector3(tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]);
  if (sh.punch === "push" && p > 0) pos = [pos[0] - dir.x * 0.35 * p, pos[1] - dir.y * 0.35 * p, pos[2] - dir.z * 0.35 * p];
  if (sh.punch === "whip" && p > 0) {
    const r = dir.clone().cross(new THREE.Vector3(0, 1, 0)).normalize().multiplyScalar(dir.length() * 0.5 * p);
    tgt = [tgt[0] - r.x, tgt[1], tgt[2] - r.z];
  }
  // «ручная» камера
  const hx = Math.sin(t * 0.9) * 0.012 + Math.sin(t * 2.3) * 0.006, hy = Math.sin(t * 1.3) * 0.01;
  tgt = [tgt[0] + hx * dir.length() * 0.2, tgt[1] + hy * dir.length() * 0.2, tgt[2]];
  return { pos, tgt, p, k };
};

// ── Осадки ───────────────────────────────────────────────────────
const Precip = ({ t, mode }: { t: number; mode?: "rain" | "snow" | "window" }) => {
  if (!mode) return null;
  if (mode === "snow")
    return (
      <svg width={1080} height={1920} style={{ position: "absolute" }}>
        {Array.from({ length: 90 }, (_, i) => {
          const sp = 80 + random(`sn${i}`) * 120, r = 3 + random(`sr${i}`) * 6;
          const y = (random(`sy${i}`) * 2100 + t * sp) % 2100 - 90;
          const x = (random(`sx${i}`) * 1180 + Math.sin(t * 1.2 + i) * 30 + t * 20) % 1180 - 50;
          return <circle key={i} cx={x} cy={y} r={r} fill="#eef1ee" opacity={0.75} />;
        })}
      </svg>
    );
  const n = mode === "rain" ? 120 : 40;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", opacity: mode === "rain" ? 0.45 : 0.22 }}>
      {Array.from({ length: n }, (_, i) => {
        const sp = 1500 + random(`rs${i}`) * 900, len = 40 + random(`rl${i}`) * 50;
        const y = (random(`ry${i}`) * 2100 + t * sp) % 2100 - 100;
        const x = (random(`rx${i}`) * 1250 + y * 0.12) % 1250 - 80;
        return <line key={i} x1={x} y1={y} x2={x - len * 0.12} y2={y - len} stroke="#cfd8dc" strokeWidth={2.5} />;
      })}
    </svg>
  );
};

// ── Субтитры по словам ───────────────────────────────────────────
const KEY = ["видик", "восьми", "отвечать", "ключ", "следа", "кузьмич", "видел", "сапог", "нижн", "общак", "вор", "передер", "гараж", "шрам", "телогре", "откуда", "сдавать", "двадцать", "минут", "рустем", "бугор", "уезжаю", "спросим"];
const chunks = (() => {
  const out: { line: number; ws: Word[] }[] = [];
  WORDS.lines.forEach((l) => {
    let cur: Word[] = [];
    lineWords(l.i).forEach((w) => {
      cur.push(w);
      if (cur.length >= 4 || /[.,:!?»]$/.test(w.w) && cur.length >= 2) {
        out.push({ line: l.i, ws: cur });
        cur = [];
      }
    });
    if (cur.length) out.push({ line: l.i, ws: cur });
  });
  return out;
})();
const Subs = ({ t }: { t: number }) => {
  const c = chunks.find((ch, i) => t >= ch.ws[0].s - 0.05 && t < (chunks[i + 1]?.ws[0].s ?? 1e9) - 0.05 && t < ch.ws[ch.ws.length - 1].e + 0.6);
  if (!c) return null;
  return (
    <div style={{ position: "absolute", top: 1300, left: 60, right: 60, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "6px 38px", fontFamily: RUSSO }}>
      {c.ws.map((w, i) => {
        const clean = w.w.replace(/[«»"—.,:!?]/g, "");
        const key = KEY.some((k) => clean.toLowerCase().startsWith(k));
        const on = t >= w.s - 0.03;
        const act = t >= w.s - 0.03 && t <= w.e + 0.05;
        const pop = act ? 1 + 0.12 * (1 - clamp((t - w.s) / 0.15)) : 1;
        return (
          <span key={i} style={{
            fontSize: 86, lineHeight: 1.08, textTransform: "uppercase", color: key ? "#ffcf4a" : "#f4efe4",
            opacity: on ? 1 : 0.0, transform: `scale(${pop})`, display: "inline-block",
            WebkitTextStroke: "8px #121212", paintOrder: "stroke fill", textShadow: key ? "0 0 22px rgba(255,170,40,.45)" : "0 6px 0 rgba(0,0,0,.45)",
          }}>{clean}</span>
        );
      })}
    </div>
  );
};

const Grain = ({ f }: { f: number }) => (
  <svg width={1080} height={1920} style={{ position: "absolute", mixBlendMode: "overlay", opacity: 0.28 }}>
    <filter id="gr">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 37} />
      <feColorMatrix type="saturate" values="0" />
    </filter>
    <rect width={1080} height={1920} filter="url(#gr)" />
  </svg>
);

export const Seans1: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const { i, s, e } = shotAt(t);
  const sh = SHOTS[i];
  const tl = t - s, dur = e - s;
  const cam = camOf(sh, tl, dur, t);
  const lampDim = sh.flicker && random(`fl${Math.floor(t * 12)}`) < sh.flicker ? 0.75 : 1;
  const z = 1 + (sh.zoom ?? 0) * cam.k - (sh.punch === "push" ? 0.22 * cam.p : 0);
  const wx = sh.punch === "whip" ? 420 * cam.p : 0;
  const flash = tl < 0.07 && i > 0 ? 0.5 : 0;
  const endK = clamp((t - (WORDS.total - 1.35)) / 0.5);
  const vhsShift = Math.max(0, 1 - tl / 0.25) * 6;
  return (
    <AbsoluteFill style={{ background: "#11141a" }}>
      <AbsoluteFill style={{ filter: `saturate(0.68) sepia(0.2) contrast(0.94) brightness(${lampDim})` }}>
        <ThreeCanvas width={1080} height={1920} dpr={1} shadows="soft" gl={{ antialias: true, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.1 }}>
          <World loc={sh.loc} light={sh.light} t={t} pos={cam.pos} tgt={cam.tgt} fov={sh.fov} hh={sh.hh} mm={sh.mm} poster={sh.poster} staticOn={sh.tv} flicker={sh.flicker} />
        </ThreeCanvas>
        <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
          <g transform={`translate(${540 + wx} 960) scale(${z}) translate(-540 -960)`}>{sh.draw?.({ t, tl, k: cam.k, dur })}</g>
        </svg>
        <Precip t={t} mode={sh.precip} />
      </AbsoluteFill>
      {/* VHS: виньетка, полосы, рассинхрон на склейке */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(8,10,8,.55) 100%)" }} />
      <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(0,0,0,.08) 0 2px, transparent 2px 5px)" }} />
      {vhsShift > 0 && <AbsoluteFill style={{ boxShadow: `inset ${vhsShift}px 0 0 rgba(255,40,40,.25), inset ${-vhsShift}px 0 0 rgba(40,200,255,.25)` }} />}
      <Grain f={f} />
      <AbsoluteFill style={{ background: "#fff", opacity: flash }} />
      {/* плашка времени */}
      <div style={{ position: "absolute", top: 120, left: 54, fontFamily: RUSSO, fontSize: 40, color: "#f4efe4", background: "rgba(14,16,18,.72)", padding: "8px 20px", borderRadius: 8, letterSpacing: 2, borderLeft: "8px solid #c0392b" }}>{sh.label}</div>
      {t < 3.6 && (
        <div style={{ position: "absolute", top: 210, left: 54, fontFamily: RUSSO, fontSize: 34, color: "#ffcf4a", opacity: 1 - clamp((t - 3) / 0.6), letterSpacing: 3 }}>СЕРИЯ 1 · «СЕАНС В ВОСЕМЬ»</div>
      )}
      <Subs t={t} />
      {/* обрыв: затемнение + титр */}
      <AbsoluteFill style={{ background: "#0b0c0e", opacity: endK }} />
      {endK > 0 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", fontFamily: RUSSO, color: "#f4efe4", opacity: endK, textAlign: "center" }}>
          <div style={{ fontSize: 92, lineHeight: 1.05 }}>СЕАНС<br />В ВОСЕМЬ</div>
          <div style={{ fontSize: 40, marginTop: 30, color: "#ffcf4a", letterSpacing: 4 }}>ПРОДОЛЖЕНИЕ СЛЕДУЕТ</div>
        </AbsoluteFill>
      )}
      <Audio src={staticFile("audio/seans1/mix.wav")} />
    </AbsoluteFill>
  );
};
