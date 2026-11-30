import React from "react";
import { AbsoluteFill, random, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { loadFont } from "@remotion/google-fonts/RussoOne";
import { World, Loc, Light } from "./World3D";
import { Figure, KeyInset, Crowd, Shade, Pose, Person, Emo } from "./Chars";
import { transFx, TransKind, TRANS_SPAN } from "./Trans";
import WORDS from "./words.json";

const { fontFamily: RUSSO } = loadFont("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] });
const FPS = 30;
export const SEANS_FRAMES = Math.ceil((WORDS.total + 2) * FPS); // +2 с на финальный арт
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
/** Жест-«удар» на ударных словах реплики: 1 в момент слова, затухает за ~0.3 с. */
const beat = (t: number, line: number, from = 0, to = 99) => {
  let b = 0;
  lineWords(line).slice(from, to + 1).forEach((w, j) => { if (t >= w.s && j % 2 === 0) b = Math.exp(-(t - w.s) / 0.3); });
  return b;
};
/** Кто говорит (для плашки над субтитрами): строка → [с какого слова, кто] */
const SPK: Record<number, [number, string][]> = { 4: [[0, "КУЗЬМИЧ"], [4, "САША"]], 6: [[0, "САША"], [8, "ДЯДЯ РУСТЕМ"]], 8: [[0, "САША"], [6, "БУГОР"]], 14: [[0, "КУЗЬМИЧ"]], 16: [[0, "КУЗЬМИЧ"]] };
const SPK_COL: Record<string, string> = { "САША": "#7fb2e5", "КУЗЬМИЧ": "#d9b48f", "БУГОР": "#e3705a", "ДЯДЯ РУСТЕМ": "#9fcf8a" };
const speakerOf = (line: number, idx: number) => (SPK[line] ?? [[0, "САША"]]).reduce((n, [k, who]) => (idx >= k ? who : n), "САША");
/** Переход между кадрами (выбран пользователем: перемотка) */
const TRANS: TransKind = "rewind";
const walk = (t: number, amp = 1): Pose => {
  const ph = Math.sin(t * 7.5) * amp;
  return { lHip: ph * 14, rHip: -ph * 14, lKn: Math.max(0, -ph) * 30, rKn: Math.max(0, ph) * 30, bob: -Math.abs(ph) * 10 };
};
// массовка стоит на полу 3D-сцены: ворота гаражей z=-2, бочка (1.5, 0.2) — за бочкой никого (оверлей рисуется поверх 3D)
const GARAGE_CROWD: WP[] = [
  { X: -0.8, Z: 0.4, seed: 1, cig: true }, { X: 1.0, Z: -1.8, seed: 3, flip: true },
  { X: 2.2, Z: -1.4, seed: 4, cig: true, flip: true }, { X: 0.0, Z: 1.4, seed: 5, flip: true }, { X: 3.0, Z: -0.7, seed: 6 },
  { X: 3.8, Z: 0.6, seed: 7, flip: true, cig: true }, { X: 1.4, Z: 2.2, seed: 8 }, { X: 5.6, Z: 2.4, seed: 9, back: true },
];
const BUGOR_CROWD: WP[] = [
  // кадр узкий (9:16): все в поле зрения, справа — не за бочкой
  { X: -0.26, Z: -1.7, seed: 11, cig: true }, { X: 0.13, Z: -1.85, seed: 12 }, { X: 2.32, Z: -1.6, seed: 13, flip: true },
  { X: 1.85, Z: 0.8, seed: 14, flip: true }, { X: -0.24, Z: -0.9, seed: 15 }, { X: 2.45, Z: -1.95, seed: 16, cig: true, flip: true },
  { X: 0.3, Z: -0.4, seed: 17 },
];
const QUEUE: WP[] = [
  { X: -0.87, Z: -2.95, seed: 21, look: [-0.8, 0] }, { X: -0.61, Z: -3.48, seed: 22, look: [-0.8, 0] }, { X: -0.38, Z: -4.09, seed: 23, back: true },
  { X: -1.2, Z: -4.76, seed: 24, cig: true },
];
const QUEUE18: WP[] = [
  { X: 1.9, Z: -3.53, seed: 21, look: [-0.8, 0] }, { X: 2.32, Z: -4.02, seed: 22, look: [-0.8, 0] }, { X: 2.76, Z: -4.6, seed: 23, back: true },
  { X: 2.21, Z: -5.28, seed: 24, cig: true },
];
const POCKETS: Pose = { lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" };
const HOLD_VCR: Pose = { lSh: 20, lEl: 30, lShape: "grip", rSh: 20, rEl: 30, rShape: "grip" };

type Punch = "push" | "whip" | "none";
type GP = { x: number; y: number; h: number };
/** G(X,Z,m) — точка пола 3D-сцены в координатах оверлея + рост m метров в px; F(x,h,m) — y ступней для фигуры роста h px в колонке x */
type Ctx = { t: number; tl: number; k: number; dur: number; G: (X: number, Z: number, m?: number) => GP; F: (x: number, h: number, m?: number) => number };
/** Статист в мировых координатах пола */
type WP = Omit<Person, "x" | "y" | "h"> & { X: number; Z: number };
const onFloor = (G: Ctx["G"], ps: WP[]): Person[] => ps.map(({ X, Z, ...r }) => ({ ...r, ...G(X, Z, 1.66 + random(`ht${r.seed}`) * 0.16) }));
const emoAt = (t: number, steps: [number, Emo][], base: Emo): Emo => steps.reduce<Emo>((e, [s, v]) => (t >= s ? v : e), base);
type Shot = {
  loc: Loc; light: Light; a: [V3, V3]; b: [V3, V3]; fov: number; punch: Punch; label: string;
  hh?: number; mm?: number; poster?: boolean; tv?: number; flicker?: number; precip?: "rain" | "snow" | "window"; zoom?: number;
  draw?: (c: Ctx) => React.ReactNode;
  /** доп. цветокор кадра (CSS filter) и тонировка */
  grade?: string; tint?: string;
};

const SHOTS: Shot[] = [
  // 0 крючок: пустая тумба под «Рубином», 19:20
  { loc: "foyer", light: "night", a: [[1.5, 1.6, 1.8], [1.5, 1.25, -5.4]], b: [[1.5, 1.35, -3.2], [1.5, 1.2, -5.4]], fov: 50, punch: "push", label: "СУББОТА · 19:20", hh: 19, mm: 20, poster: false, tv: 1, flicker: 0.08, precip: "window", zoom: 0,
    grade: "brightness(0.8) contrast(1.15) saturate(0.45)", tint: "rgba(90,20,24,.28)",
    draw: ({ t, tl, F }) => {
      const hb = Math.pow(Math.max(0, Math.sin(tl * 5.2)), 12); // удары сердца
      const late = clamp((t - wordT(0, 6)) / 0.5);
      return (
        <>
          {/* силуэты старших в дверях — тень угрозы */}
          <g opacity={0.55 + 0.2 * late}>
            <Shade x={760} y={1010} h={330} t={t} seed={1} cap />
            <Shade x={860} y={1015} h={350} t={t} seed={2} />
            <Shade x={950} y={1005} h={320} t={t} seed={3} cap />
          </g>
          {/* пыль в свете экрана */}
          {Array.from({ length: 26 }, (_, i) => {
            const ph = (t * 0.06 + random(`ds${i}`)) % 1;
            return <circle key={i} cx={380 + random(`dx${i}`) * 420 + Math.sin(t * 0.7 + i) * 14} cy={420 + ph * 620} r={1.6 + random(`dr${i}`) * 2.6} fill="#cfe0ff" opacity={0.5 * Math.sin(ph * Math.PI)} />;
          })}
          <Figure who="sasha" t={t} x={300} y={F(300, 1350, 1.6)} h={1350} back pose={{ ...POCKETS, head: 9 + late * 3, lean: -2 - hb * 1.5, bob: hb * 6 }} dim={0.62} light={{ x: 1, k: 0.9 }} cast={0} />
        </>
      );
    },
  },
  // 1 утро, дверь салона снизу, замок
  { loc: "foyer", light: "morning", a: [[-3.2, 0.35, -3.4], [-3.7, 1.4, -6]], b: [[-3.45, 0.75, -4.7], [-3.6, 1.05, -6]], fov: 50, punch: "whip", label: "СУББОТА · 07:10", hh: 7, mm: 10, poster: true, precip: "window" },
  // 2 Саша, руки в карманах, ключ
  {
    loc: "foyer", light: "morning", a: [[2.6, 1.5, 4], [-0.5, 1.4, -5]], b: [[1.6, 1.45, 3], [-0.5, 1.4, -5]], fov: 50, punch: "none", label: "СУББОТА · 07:10", hh: 7, mm: 12, poster: true, precip: "window", zoom: 0.05,
    draw: ({ t, tl, F }) => {
      const kIn = out3(clamp((t - wordT(2, 7)) / 0.35));
      return (
        <>
          <Figure who="sasha" t={t} x={540} y={F(540, 1020, 1.6)} h={1020} pose={{ ...POCKETS, head: Math.sin(tl * 0.8) * 3 + beat(t, 2) * 5, lean: beat(t, 2, 7) * 4, bob: beat(t, 2) * 6 }} look={[-0.5, 0.1]} emo={emoAt(t, [[wordT(2, 1), "worried"], [wordT(2, 8), "hard"]], "neutral")} />
          {kIn > 0 && <g transform={`translate(800 560) scale(${kIn})`}><KeyInset k={kIn} /></g>}
        </>
      );
    },
  },
  // 3 крыльцо сверху: снег, выметенная полоса, Кузьмич метёт
  {
    loc: "porch", light: "morning", a: [[2, 15, 11], [0, 0, -2.5]], b: [[1.4, 12.5, 9], [0, 0, -2.5]], fov: 45, punch: "push", label: "СУББОТА · 07:10", precip: "snow", zoom: 0.08,
    draw: ({ t, tl, G }) => {
      const sw = Math.sin(tl * 5);
      const kz = G(-0.1, -1.9, 1.75);
      const wk = clamp(tl / 4);
      const sa = G(lerp(-0.35, -0.3, wk), lerp(4.6, 1.0, wk), 1.6);
      // дети пинают мяч на снегу слева
      const KA: [number, number] = [2.75, 2.1], KB: [number, number] = [3.05, 4.4];
      const u = tl / 1.3, seg = Math.floor(u), fr = u - seg;
      const [from, to] = seg % 2 ? [KB, KA] : [KA, KB];
      const bx = lerp(from[0], to[0], fr), bz = lerp(from[1], to[1], fr), bh = Math.sin(fr * Math.PI) * 0.5;
      const bg = G(bx, bz, 0.22), bl = G(bx, bz, bh + 0.11);
      const kick = (me: number) => (seg % 2 === me && fr < 0.25 ? Math.sin((fr / 0.25) * Math.PI) : 0);
      const kA = G(KA[0], KA[1], 1.3), kB = G(KB[0], KB[1], 1.25);
      return (
        <>
          <Figure who="extra" seed={41} t={t} x={kA.x} y={kA.y} h={kA.h} pose={{ lSh: 20, lEl: 30, rSh: 20, rEl: 30, rHip: kick(0) * 45, rKn: (1 - kick(0)) * 20, lKn: 8, bob: -kick(0) * 8, lean: kick(0) * 6 }} emo="smirk" cast={0.15} />
          <Figure who="extra" seed={42} t={t} x={kB.x} y={kB.y} h={kB.h} back pose={{ lSh: 20, lEl: 30, rSh: 20, rEl: 30, lHip: kick(1) * 45, lKn: (1 - kick(1)) * 20, rKn: 8, bob: -kick(1) * 8 }} cast={0.15} />
          <ellipse cx={bg.x} cy={bg.y} rx={bg.h * 0.5} ry={bg.h * 0.22} fill="#000" opacity={0.3} />
          <g transform={`translate(${bl.x} ${bl.y - bl.h}) rotate(${tl * 400})`}>
            <circle r={bg.h * 0.5} fill="#ece8de" stroke="#1d1d1f" strokeWidth={2} />
            <path d={`M${-bg.h * 0.2} ${-bg.h * 0.1} l${bg.h * 0.2} ${-bg.h * 0.12} l${bg.h * 0.18} ${bg.h * 0.14} l${-bg.h * 0.08} ${bg.h * 0.2} l${-bg.h * 0.2} 0 Z`} fill="#1d1d1f" />
          </g>
          <Figure who="kuz" t={t} x={kz.x + sw * 2} y={kz.y} h={kz.h} pose={{ lean: 14 + sw * 8, rSh: 25 + sw * 12, rEl: 55, rShape: "grip", lSh: 18 + sw * 10, lEl: 85, lShape: "grip" }} rItem="broom" look={[0, 1]} />
          <Crowd t={t} far={1100} people={onFloor(G, [{ X: 2.9, Z: 0.2, seed: 31, flip: true }, { X: 3.5, Z: 0.45, seed: 32 }, { X: -1.9, Z: -1.5, seed: 33, back: true }])} />
          <Figure who="sasha" t={t} x={sa.x} y={sa.y} h={sa.h} back pose={{ ...POCKETS, ...walk(tl, tl < 4 ? 1 : 0) }} />
        </>
      );
    },
  },
  // 4 крыльцо, глаза в глаза: «Я ничего не видел»
  {
    loc: "porch", light: "morning", a: [[2.6, 1.6, 2.2], [0, 1.7, -6]], b: [[2.3, 1.6, 1.5], [0, 1.7, -6]], fov: 50, punch: "none", label: "СУББОТА · 07:15", precip: "snow", zoom: 0.05,
    draw: ({ t, F }) => (
      <>
        <Figure who="kuz" t={t} x={330} y={F(330, 1000, 1.75)} h={1000} pose={{ rSh: 12, rEl: 70, rShape: "grip", lSh: 6 + beat(t, 4, 0, 3) * 34, lEl: 10 + beat(t, 4, 0, 3) * 60, lShape: "open", head: -4 + (talk(t, 4, 0, 3) > 0 ? Math.sin(t * 9) * 5 : 0), lean: -beat(t, 4, 0, 3) * 3 }} rItem="broom" mouth={talk(t, 4, 0, 3)} look={[-1, 0.4]} emo={emoAt(t, [[wordT(4, 3), "scared"], [wordT(4, 6), "worried"]], "worried")} light={{ x: 1, k: 0.7 }} />
        <Figure who="sasha" t={t} x={810} y={F(810, 1080, 1.6)} h={1080} flip pose={{ ...POCKETS, head: (t > wordT(4, 5) ? 6 : 0) + beat(t, 4, 6) * 5, lean: t > wordT(4, 6) ? 4 : 0, bob: beat(t, 4, 6) * 6 }} look={[0.8, 0]} emo={emoAt(t, [[wordT(4, 1), "worried"], [wordT(4, 5), "hard"]], "neutral")} light={{ x: 1, k: 0.7 }} />
      </>
    ),
  },
  // 5 рывок к боковой двери: сапог «Сапогов»
  { loc: "porch", light: "morning", a: [[3.6, 1.5, 0.5], [6.6, 1.3, -6]], b: [[6.4, 1.3, -3.4], [6.55, 1.3, -6]], fov: 50, punch: "whip", label: "СУББОТА · 07:20", precip: "snow" },
  // 6 Рустем срывает афишу, чемодан
  {
    loc: "foyer", light: "day", a: [[-1.4, 1.6, 0.8], [-3.2, 1.4, -6]], b: [[-1.8, 1.55, -0.3], [-3.2, 1.4, -6]], fov: 50, punch: "push", label: "СУББОТА · 09:00", hh: 9, mm: 0, poster: false, precip: "window", zoom: 0.06,
    draw: ({ t, F }) => {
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
          <Figure who="rustem" t={t} x={500} y={F(500, 1030, 1.75)} h={1030}
            pose={{ lSh: 30 + reach * 115, lEl: 20 + reach * 20, lDir: -1, lShape: reach > 0.5 ? "grip" : "open", rSh: 6, rEl: 4, rShape: "grip", head: -6 + reach * -6 + (t > wordT(6, 8) ? Math.sin(t * 7) * 4 * beat(t, 6, 8) : 0), lean: t > wordT(6, 8) ? -3 - beat(t, 6, 8) * 3 : 0 }}
            rItem="suitcase" mouth={talk(t, 6, 8)} look={reach > 0.4 ? [-0.8, -0.8] : [0.6, 0.2]} emo={emoAt(t, [[wordT(6, 3), "hard"], [wordT(6, 9), "worried"], [wordT(6, 11), "sad"]], "sad")} />
          <Figure who="sasha" t={t} x={890} y={F(890, 1120, 1.6)} h={1120} flip pose={{ ...POCKETS, lean: t > wordT(6, 9) ? 5 : 0, head: t > wordT(6, 9) ? -6 : 0 }} look={[0.9, 0]} emo={emoAt(t, [[wordT(6, 9), "scared"], [wordT(6, 13), "sad"]], "neutral")} />
        </>
      );
    },
  },
  // 7 гаражи сбоку: старшие у бочки
  {
    loc: "garages", light: "day", a: [[11, 2.4, 7], [0, 1.2, -2]], b: [[6.5, 1.9, 4.6], [0.5, 1.2, -2]], fov: 50, punch: "push", label: "СУББОТА · 12:00", precip: "rain", zoom: 0.12,
    draw: ({ t, G }) => (
      <>
        <Crowd t={t} light={{ x: 1, k: 0.8 }} emo="hard" far={1300} people={onFloor(G, GARAGE_CROWD)} />
      </>
    ),
  },
  // 8 Бугор снизу: «К восьми — вор»
  {
    loc: "garages", light: "day", a: [[1.0, 0.3, 4.6], [1.2, 2.5, -2]], b: [[1.0, 0.35, 3.8], [1.2, 2.5, -2]], fov: 52, punch: "push", label: "СУББОТА · 12:00", precip: "rain", zoom: 0.06,
    draw: ({ t, G, F }) => {
      const pt = clamp((t - wordT(8, 6)) / 0.4);
      return (
        <>
          <Crowd t={t} light={{ x: 1, k: 0.8 }} emo="angry" far={1500} people={onFloor(G, BUGOR_CROWD)} />
          <Figure who="bugor" t={t} x={540} y={F(540, 1380 * (1 + 0.07 * pt), 1.85)} h={1380 * (1 + 0.07 * pt)} pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 20 - pt * 6 + beat(t, 8, 6) * 6, rEl: 10 + pt * 104, rShape: pt > 0.5 ? "point" : "open", head: 3 + beat(t, 8, 6) * 6, lean: pt * 4 + beat(t, 8, 6) * 3 }} mouth={talk(t, 8, 6)} look={[0, 0.5]} emo={emoAt(t, [[wordT(8, 6), "angry"], [wordT(8, 9), "hard"], [wordT(8, 16), "smirk"]], "hard")} cig="filter" light={{ x: 1, k: 0.85 }} cast={0.5} />
        </>
      );
    },
  },
  // 9 город на Волге с высоты
  { loc: "city", light: "dusk", a: [[-34, 46, 78], [6, 0, -6]], b: [[-14, 40, 82], [12, 0, -6]], fov: 45, punch: "whip", label: "СУББОТА · 17:30", precip: "rain" },
  // 10 каморка дворника
  {
    loc: "kamorka", light: "dusk", a: [[1.6, 1.6, 3.6], [-0.6, 1.25, -1.6]], b: [[1.3, 1.55, 3.0], [-0.6, 1.25, -1.6]], fov: 52, punch: "push", label: "СУББОТА · 17:40", flicker: 0.12, precip: "window", zoom: 0.06,
    draw: ({ t, tl, F }) => (
      <>
        <Figure who="kuz" t={t} x={760} y={F(760, 900, 1.75)} h={900} pose={{ lSh: 6, lEl: 25, rSh: 6, rEl: 25, head: tl < 1.6 ? 5 : -4, lean: tl < 1.6 ? 3 : -2 }} look={tl < 1.6 ? [0.6, 0.8] : [-0.8, 0.1]} emo={tl < 1.6 ? "sad" : "worried"} cig="papirosa" light={{ x: -1, k: 0.8 }} />
        <Figure who="sasha" t={t} x={lerp(180, 320, clamp(tl / 1.6))} y={F(lerp(180, 320, clamp(tl / 1.6)), 980, 1.6)} h={980} pose={{ ...POCKETS, ...walk(tl, tl < 1.6 ? 1 : 0) }} look={[0.8, 0]} eyes={0.7} />
      </>
    ),
  },
  // 11 связка ключей — одного нет
  { loc: "kamorka", light: "dusk", a: [[-1.2, 1.5, -0.3], [-2.16, 1.45, -0.6]], b: [[-1.2, 1.5, -0.3], [-2.16, 1.45, -0.6]], fov: 45, punch: "push", label: "СУББОТА · 17:40", flicker: 0.3 },
  // 12 Саша крупно: «Ты знаешь, кто»
  {
    loc: "kamorka", light: "dusk", a: [[0.6, 1.6, 1.4], [-2, 1.7, 0.6]], b: [[0.4, 1.6, 1.3], [-2, 1.7, 0.6]], fov: 50, punch: "none", label: "СУББОТА · 17:41", flicker: 0.1, zoom: 0.04,
    draw: ({ t }) => <Figure who="sasha" t={t} x={540} y={3020} h={2600} pose={{ ...POCKETS, head: beat(t, 12, 0, 2) * 6, lean: beat(t, 12, 0, 2) * 3 }} mouth={talk(t, 12, 0, 2)} look={[0.7, 0]} emo={emoAt(t, [[wordT(12, 2), "angry"]], "hard")} eyes={0.55} breathe light={{ x: -1, k: 0.8 }} />,
  },
  // 13 через плечо Кузьмича: смотрит на НАШИ гаражи
  {
    loc: "kamorka", light: "dusk", a: [[-0.3, 1.62, 1.4], [1.1, 1.65, -2]], b: [[0.2, 1.68, 0.4], [1.1, 1.7, -2]], fov: 50, punch: "none", label: "СУББОТА · 17:41", flicker: 0.1, precip: "window", zoom: 0.1,
    draw: ({ t }) => <Figure who="kuz" t={t} x={250} y={2520} h={2300} back pose={{ lSh: 4, lEl: 8, rSh: 4, rEl: 8, head: Math.sin(t * 0.8) * 4 - 3, bob: Math.sin(t * 1.1) * 10 }} />,
  },
  // 14 Кузьмич крупно, рука к шраму
  {
    loc: "kamorka", light: "dusk", a: [[-1.0, 1.6, 1.6], [1.4, 1.7, -1.2]], b: [[-0.8, 1.6, 1.3], [1.4, 1.7, -1.2]], fov: 50, punch: "push", label: "СУББОТА · 17:42", flicker: 0.12, zoom: 0.04,
    draw: ({ t, tl }) => {
      const up = io(clamp((tl - 0.2) / 0.8));
      return <Figure who="kuz" t={t} x={540} y={2980} h={2500} pose={{ lSh: 5, lEl: 10, rSh: 10 + up * 112, rEl: up * 115, rDir: -1, rHand: -60 * up, rShape: "open", head: -4 + (t > wordT(14, 7) ? Math.sin(t * 8) * 5 : 0), lean: beat(t, 14) * 3 }} mouth={talk(t, 14, 0)} look={[-0.6, 0.7]} emo={emoAt(t, [[wordT(14, 4), "hard"], [wordT(14, 7), "scared"]], "sad")} cig={up < 0.3 ? "papirosa" : null} light={{ x: -1, k: 0.85 }} />;
    },
  },
  // 15 фойе ночью, 19:40: видик под телогрейкой
  {
    loc: "foyer", light: "night", a: [[1.1, 1.5, 3.2], [0.4, 1.3, -5]], b: [[0.7, 1.45, 2.3], [0.4, 1.3, -5]], fov: 50, punch: "whip", label: "СУББОТА · 19:40", hh: 19, mm: 40, poster: false, tv: 0.2, flicker: 0.08, precip: "window", zoom: 0.06,
    draw: ({ t, G, F }) => {
      const show = t >= wordT(15, 5);
      const rv = out3(clamp((t - wordT(15, 5)) / 0.45));
      return (
        <>
          <Crowd t={t} light={{ x: 1, k: 0.75 }} far={1500} people={onFloor(G, QUEUE)} />
          <Figure who="kuz" t={t} x={560} y={F(560, 1060, 1.75)} h={1060} pose={show ? { lSh: 6 + rv * 14, lEl: rv * 30, lShape: "grip", rSh: 6 + rv * 14, rEl: rv * 30, rShape: "grip", lean: -rv * 3, head: -3 * rv } : { lSh: 6, lEl: 20, rSh: 6, rEl: 20, head: Math.sin(t * 1.3) * 3 }} rItem={show ? "vcr" : null} look={[0.7, 0.2]} emo={show ? "sad" : "worried"} cig={show ? null : "papirosa"} />
          <Figure who="sasha" t={t} x={950} y={F(950, 1120, 1.6)} h={1120} flip pose={{ ...POCKETS, lean: show ? -5 * rv : 0, head: show ? -7 * rv : 0, bob: show ? -rv * 8 : 0 }} look={[0.8, 0.2]} emo={emoAt(t, [[wordT(15, 2), "hard"], [wordT(15, 6), "scared"]], "neutral")} eyes={show ? 0.95 : undefined} fear={show ? 0.6 : undefined} />
        </>
      );
    },
  },
  // 16 «Не спрашивай откуда» — шёпот
  {
    loc: "foyer", light: "night", a: [[0.5, 1.5, 1.4], [0.2, 1.45, -5]], b: [[0.45, 1.5, 1.1], [0.2, 1.45, -5]], fov: 50, punch: "none", label: "СУББОТА · 19:40", hh: 19, mm: 40, poster: false, tv: 0.2, flicker: 0.05, precip: "window", zoom: 0.03,
    draw: ({ t, tl }) => <Figure who="kuz" t={t} x={540} y={2380 + io(clamp(tl / 1.2)) * 60} h={1950 * (1 + 0.06 * io(clamp(tl / 1.2)))} pose={{ ...HOLD_VCR, lean: 4 * io(clamp(tl / 1.2)), head: beat(t, 16) * 5 }} rItem="vcr" mouth={talk(t, 16, 0) * 0.6} look={[-0.9, 0.3]} emo={emoAt(t, [[wordT(16, 1), "hard"]], "sad")} eyes={0.45} light={{ x: 1, k: 0.85 }} />,
  },
  // 17 рывок: краска на рукаве Кузьмича
  {
    loc: "foyer", light: "night", a: [[0.2, 1.2, 0.8], [-1, 1.1, -5]], b: [[0.2, 1.2, 0.6], [-1, 1.1, -5]], fov: 50, punch: "whip", label: "СУББОТА · 19:41", hh: 19, mm: 41, poster: false, tv: 0.2, flicker: 0.06, precip: "window", zoom: 0.08,
    draw: ({ t, tl }) => <Figure who="kuz" t={t} x={-80 + out3(clamp(tl / 0.6)) * 50} y={2150} h={3200} pose={{ ...HOLD_VCR, lEl: 30 + Math.sin(t * 22) * 2, rEl: 30 + Math.sin(t * 22 + 1) * 2 }} rItem="vcr" paint={1} />,
  },
  // 18 обрыв: Саша с видиком, двадцать минут
  {
    loc: "foyer", light: "night", a: [[1.6, 1.4, 2.6], [1.4, 1.25, -5.4]], b: [[1.6, 1.4, 1.4], [1.4, 1.25, -5.4]], fov: 50, punch: "push", label: "СУББОТА · 19:40", hh: 19, mm: 40, poster: false, tv: 1, flicker: 0.1, precip: "window", zoom: 0.08,
    draw: ({ t, G, F }) => <><Crowd t={t} light={{ x: 1, k: 0.75 }} far={1500} people={onFloor(G, QUEUE18)} /><Figure who="sasha" t={t} x={420} y={F(420, 1080, 1.6)} h={1080} pose={{ ...HOLD_VCR, head: t > wordT(18, 6) ? Math.sin(t * 2.4) * 6 : beat(t, 18) * 4, bob: Math.sin(t * 3.2) * 5 }} rItem="vcr" look={t > wordT(18, 6) ? [Math.sin(t * 2.4) > 0 ? 0.8 : -0.8, 0.1] : [0.1, 0.1]} emo={emoAt(t, [[wordT(18, 2), "scared"], [wordT(18, 5), "worried"], [wordT(18, 7), "hard"]], "worried")} light={{ x: 1, k: 0.8 }} /></>,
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
  const k = 0.5; // статичная камера
  let pos = lerp3(sh.a[0], sh.b[0], k);
  let tgt = lerp3(sh.a[1], sh.b[1], k);
  const p = 0;
  const dir = new THREE.Vector3(tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]);
  if (sh.punch === "push" && p > 0) pos = [pos[0] - dir.x * 0.35 * p, pos[1] - dir.y * 0.35 * p, pos[2] - dir.z * 0.35 * p];
  if (sh.punch === "whip" && p > 0) {
    const r = dir.clone().cross(new THREE.Vector3(0, 1, 0)).normalize().multiplyScalar(dir.length() * 0.5 * p);
    tgt = [tgt[0] - r.x, tgt[1], tgt[2] - r.z];
  }
  // «ручная» камера
  const hx = 0, hy = 0;
  tgt = [tgt[0] + hx * dir.length() * 0.2, tgt[1] + hy * dir.length() * 0.2, tgt[2]];
  return { pos, tgt, p, k };
};

// ── проекция пола 3D-сцены в оверлей (статичная камера кадра) ──
const camCache = new Map<Shot, THREE.PerspectiveCamera>();
const camObj = (sh: Shot) => {
  let c = camCache.get(sh);
  if (!c) {
    const { pos, tgt } = camOf(sh, 0, 1, 0);
    c = new THREE.PerspectiveCamera(sh.fov, 1080 / 1920, 0.05, 700);
    c.position.set(...pos);
    c.lookAt(...tgt);
    c.updateMatrixWorld();
    c.updateProjectionMatrix();
    camCache.set(sh, c);
  }
  return c;
};
const zOf = (sh: Shot) => 1 + (sh.zoom ?? 0) * 0.5;
const toDraw = (sh: Shot, v: THREE.Vector3): [number, number] => {
  const z = zOf(sh);
  return [540 + ((v.x + 1) * 540 - 540) / z, 960 + ((1 - v.y) * 960 - 960) / z];
};
const gndOf = (sh: Shot) => (X: number, Z: number, m = 1.75): GP => {
  const c = camObj(sh);
  const [x, y] = toDraw(sh, new THREE.Vector3(X, 0, Z).project(c));
  const [, yt] = toDraw(sh, new THREE.Vector3(X, m, Z).project(c));
  return { x, y, h: y - yt };
};
const feetOf = (sh: Shot) => (x: number, h: number, m = 1.7): number => {
  const c = camObj(sh), z = zOf(sh), G = gndOf(sh);
  const sx = 540 + (x - 540) * z;
  let lo = 0, hi = 9000;
  for (let n = 0; n < 36; n++) {
    const mid = (lo + hi) / 2;
    const sy = 960 + (mid - 960) * z;
    const d = new THREE.Vector3(sx / 540 - 1, 1 - sy / 960, 0.5).unproject(c).sub(c.position).normalize();
    if (d.y >= -1e-4) { lo = mid; continue; }
    const k = -c.position.y / d.y;
    if (G(c.position.x + d.x * k, c.position.z + d.z * k, m).h < h) lo = mid; else hi = mid;
  }
  return hi;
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
  const who = speakerOf(c.line, lineWords(c.line).indexOf(c.ws[0]));
  return (
    <>
    <div style={{ position: "absolute", top: 1222, left: 60, right: 155, textAlign: "center", fontFamily: RUSSO }}>
      <span style={{ display: "inline-block", fontSize: 40, letterSpacing: 3, color: "#121212", background: SPK_COL[who] ?? "#ddd", padding: "4px 20px", borderRadius: 6, border: "4px solid #121212", boxShadow: "0 5px 0 rgba(0,0,0,.45)" }}>{who}</span>
    </div>
    <div style={{ position: "absolute", top: 1300, left: 60, right: 155, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "6px 38px", fontFamily: RUSSO }}>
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
    </>
  );
};

/** Финальный арт: двор ночью, Саша с видиком, за ним Кузьмич с беломором, в тени — Бугор. */
const EndArt = ({ t, k }: { t: number; k: number }) => {
  const zz = 1.06 - k * 0.06;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
      <defs>
        <linearGradient id="eaSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0f131b" />
          <stop offset="0.45" stopColor="#232733" />
          <stop offset="0.62" stopColor="#5a3c2c" />
          <stop offset="0.75" stopColor="#1a1714" />
        </linearGradient>
        <radialGradient id="eaGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#ff9a48" stopOpacity={0.55} />
          <stop offset="1" stopColor="#ff9a48" stopOpacity={0} />
        </radialGradient>
        <linearGradient id="eaFade" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0b0c0e" stopOpacity={0} />
          <stop offset="1" stopColor="#0b0c0e" stopOpacity={1} />
        </linearGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#eaSky)" />
      <g transform={`translate(540 960) scale(${zz}) translate(-540 -960)`}>
        {/* панельки с окнами */}
        {[[-30, 300, 620], [250, 260, 760], [690, 330, 680], [1010, 200, 560]].map(([x, w, h], i) => (
          <g key={i}>
            <rect x={x} y={1180 - h} width={w} height={h} fill={i % 2 ? "#1d222b" : "#232832"} />
            {Array.from({ length: Math.floor(w / 46) * Math.floor(h / 58) }, (_, n) => {
              const cols = Math.floor(w / 46);
              const on = random(`ea${i}${n}`) < 0.22;
              return <rect key={n} x={x + 12 + (n % cols) * 46} y={1180 - h + 16 + Math.floor(n / cols) * 58} width={22} height={30} fill={on ? (random(`eb${i}${n}`) < 0.2 ? "#7fa6d6" : "#e3b366") : "#14171d"} opacity={on ? 0.85 : 1} />;
            })}
          </g>
        ))}
        {/* гаражи и красный сапог */}
        {[0, 1, 2, 3, 4].map((i) => (
          <g key={i}>
            <rect x={-20 + i * 230} y={1060} width={224} height={260} fill={["#3b2e2a", "#2f3530", "#2c3340", "#3a3428", "#3b2e2a"][i]} />
            <rect x={-26 + i * 230} y={1050} width={236} height={16} fill="#17161a" />
            <line x1={92 + i * 230} y1={1080} x2={92 + i * 230} y2={1320} stroke="#121214" strokeWidth={4} />
          </g>
        ))}
        <g transform="translate(760 1110) rotate(-6) scale(0.7)" fill="#a3342b" opacity={0.9}>
          <path d="M0 0 L110 0 Q136 4 132 32 L56 44 L52 170 L0 170 L4 40 Z" />
        </g>
        <rect x={0} y={1320} width={1080} height={600} fill="#121214" />
        <ellipse cx={540} cy={1000} rx={520} ry={560} fill="url(#eaGlow)" />
        <Figure who="bugor" t={t} x={880} y={1500} h={820} flip pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" }} look={[-0.7, 0.2]} emo="smirk" cig="filter" dim={0.62} light={{ x: -1, k: 0.9 }} cast={0} />
        <Figure who="kuz" t={t} x={220} y={1520} h={860} pose={{ lSh: 6, lEl: 20, rSh: 6, rEl: 20 }} look={[0.8, 0.3]} emo="sad" cig="papirosa" dim={0.35} light={{ x: 1, k: 0.85 }} cast={0} />
        <Figure who="sasha" t={t} x={540} y={1640} h={1100} pose={HOLD_VCR} rItem="vcr" look={[0, 0.1]} emo="hard" eyes={0.6} light={{ x: 1, k: 0.8 }} cast={0.3} />
      </g>
      <rect y={1250} width={1080} height={670} fill="url(#eaFade)" />
    </svg>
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
  const dNext = e - t;
  const xT = i < SHOTS.length - 1 && dNext < TRANS_SPAN[TRANS] ? -dNext : i > 0 ? tl : 99;
  const fx = transFx(TRANS, xT, i);
  const z = 1 + (sh.zoom ?? 0) * cam.k - (sh.punch === "push" ? 0.22 * cam.p : 0);
  const wx = sh.punch === "whip" ? 420 * cam.p : 0;
  const endK = clamp((t - (WORDS.total - 1.35)) / 0.5);
  return (
    <AbsoluteFill style={{ background: "#11141a" }}>
      <AbsoluteFill style={{ ...fx.wrap, filter: `saturate(0.68) sepia(0.2) contrast(0.94) brightness(0.92) ${sh.grade ?? ""} ${fx.filter}` }}>
        <ThreeCanvas width={1080} height={1920} dpr={1} shadows="soft" gl={{ antialias: true, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.1 }}>
          <World loc={sh.loc} light={sh.light} t={t} pos={cam.pos} tgt={cam.tgt} fov={sh.fov} hh={sh.hh} mm={sh.mm} poster={sh.poster} staticOn={sh.tv} flicker={sh.flicker} />
        </ThreeCanvas>
        <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
          <g transform={`translate(${540 + wx} 960) scale(${z}) translate(-540 -960)`}>{sh.draw?.({ t, tl, k: cam.k, dur, G: gndOf(sh), F: feetOf(sh) })}</g>
        </svg>
        <Precip t={t} mode={sh.precip} />
      </AbsoluteFill>
      {/* VHS: виньетка, полосы, рассинхрон на склейке */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(8,10,8,.55) 100%)" }} />
      <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(0,0,0,.08) 0 2px, transparent 2px 5px)" }} />
      {sh.tint && <AbsoluteFill style={{ background: sh.tint, mixBlendMode: "multiply" }} />}
      <Grain f={f} />
      {fx.over}
      {i === 0 && <AbsoluteFill style={{ background: "#000", opacity: 1 - clamp(t / 0.6) }} />}
      {/* плашка времени */}
      <div style={{ position: "absolute", top: 120, left: 54, fontFamily: RUSSO, fontSize: 40, color: "#f4efe4", background: "rgba(14,16,18,.72)", padding: "8px 20px", borderRadius: 8, letterSpacing: 2, borderLeft: "8px solid #c0392b" }}>{sh.label}</div>
      {t < 3.6 && (
        <div style={{ position: "absolute", top: 210, left: 54, fontFamily: RUSSO, fontSize: 34, color: "#ffcf4a", opacity: 1 - clamp((t - 3) / 0.6), letterSpacing: 3 }}>СЕРИЯ 1 · «СЕАНС В ВОСЕМЬ»</div>
      )}
      {endK < 0.05 && <Subs t={t} />}
      {/* обрыв: затемнение + титр */}
      <AbsoluteFill style={{ background: "#0b0c0e", opacity: endK }} />
      {endK > 0 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-end", paddingBottom: 230, fontFamily: RUSSO, color: "#f4efe4", opacity: endK, textAlign: "center" }}>
          <EndArt t={t} k={clamp((t - (WORDS.total - 1.35)) / 3.4)} />
          <div style={{ position: "relative", fontSize: 104, lineHeight: 1.0, WebkitTextStroke: "10px #121212", paintOrder: "stroke fill", textShadow: "0 10px 0 rgba(0,0,0,.5)" }}>СЕАНС<br />В ВОСЕМЬ</div>
          <div style={{ position: "relative", fontSize: 40, marginTop: 30, color: "#121212", background: "#ffcf4a", padding: "6px 22px", borderLeft: "12px solid #a3342b", letterSpacing: 4 }}>ПРОДОЛЖЕНИЕ СЛЕДУЕТ</div>
        </AbsoluteFill>
      )}
      <Audio src={staticFile("audio/seans1/mix.wav")} />
    </AbsoluteFill>
  );
};
