import React from "react";
import { AbsoluteFill, random, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { loadFont } from "@remotion/google-fonts/RussoOne";
import { World, Loc, Light, SHOP_P, SHOP_DOOR } from "../seans/World3D";
import { Figure, KeyInset, Crowd, Pose, Person, Emo } from "../seans/Chars";
import { transFx, TransKind, TRANS_SPAN } from "../seans/Trans";
import WORDS from "./words.json";

const { fontFamily: RUSSO } = loadFont("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] });
const FPS = 30;
export const OBSHAK_FRAMES = Math.ceil((WORDS.total + 3.4) * FPS); // +3.4 с: молчание Саши и финальный вопрос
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
/** Кто говорит (плашка над субтитрами): роль строки из words.json */
const NAME: Record<string, string> = { sasha: "САША", bugor: "БУГОР", ilya: "ИЛЮХА" };
const SPK_COL: Record<string, string> = { "САША": "#7fb2e5", "БУГОР": "#e3705a", "ИЛЮХА": "#e0a35a" };
const speakerOf = (line: number, _idx: number) => NAME[(WORDS.lines.find((l) => l.i === line) as { who?: string } | undefined)?.who ?? "sasha"] ?? "САША";
/** Переход между кадрами (выбран пользователем: перемотка); перед молчанием Саши — жёсткая склейка */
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
/** Покупатели «Продуктов» (цикл совпадает с дверью в World3D): чётный цикл — входит спиной, нечётный — выходит лицом. */
const Visitors = ({ t, G }: { t: number; G: Ctx["G"] }) => {
  const n = Math.floor(t / SHOP_P), ph = t / SHOP_P - n, enter = n % 2 === 0;
  const [dx] = SHOP_DOOR;
  // [фаза, X, Z, Y]: тропа → ступени (подъём 0..0.54 м) → дверь
  const IN: number[][] = [[0, 3.1, 0.5, 0], [0.4, dx + 0.1, -1.15, 0], [0.47, dx, -1.45, 0.18], [0.53, dx, -1.75, 0.36], [0.6, dx, -2.2, 0.54], [0.72, dx, -2.85, 0.54], [0.82, dx, -3.15, 0.54]];
  const OUTP: number[][] = [[0, dx, -3.15, 0.54], [0.1, dx, -2.85, 0.54], [0.2, dx, -2.2, 0.54], [0.27, dx, -1.75, 0.36], [0.33, dx, -1.45, 0.18], [0.4, dx + 0.1, -1.15, 0], [1, 3.3, 1.2, 0]];
  const P = enter ? IN : OUTP;
  let j = 0;
  while (j < P.length - 2 && ph > P[j + 1][0]) j++;
  const a = P[j], b = P[j + 1], k = clamp((ph - a[0]) / (b[0] - a[0]));
  const X = lerp(a[1], b[1], k), Z = lerp(a[2], b[2], k), Y = lerp(a[3], b[3], k);
  const op = enter ? 1 - clamp((ph - 0.72) / 0.08) : clamp((ph - 0.04) / 0.08);
  if (op <= 0) return null;
  const seed = 40 + (n % 7), g = G(X, Z, 1.62 + random(`vh${seed}`) * 0.16, Y), w = walk(t, 0.8), sw = Math.sin(t * 7.5);
  return (
    <g opacity={op}>
      <Figure who="extra" seed={seed} t={t} x={g.x} y={g.y} h={g.h} back={enter} pose={{ ...w, lSh: 8 + sw * 9, rSh: 8 - sw * 9, lEl: 18, rEl: 18, lShape: "relax", rShape: "relax" }} emo="neutral" look={[0, 0.1]} light={{ x: 1, k: 0.85 }} dim={0.25} cast={0.2} />
    </g>
  );
};
const POCKETS: Pose = { lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" };
const HOLD_VCR: Pose = { lSh: 20, lEl: 30, lShape: "grip", rSh: 20, rEl: 30, rShape: "grip" };

type Punch = "push" | "whip" | "none";
type GP = { x: number; y: number; h: number };
/** G(X,Z,m) — точка пола 3D-сцены в координатах оверлея + рост m метров в px; F(x,h,m) — y ступней для фигуры роста h px в колонке x */
type Ctx = { t: number; tl: number; k: number; dur: number; G: (X: number, Z: number, m?: number, Y?: number) => GP; F: (x: number, h: number, m?: number) => number };
/** Статист в мировых координатах пола */
type WP = Omit<Person, "x" | "y" | "h"> & { X: number; Z: number };
const onFloor = (G: Ctx["G"], ps: WP[]): Person[] => ps.map(({ X, Z, ...r }) => ({ ...r, ...G(X, Z, 1.66 + random(`ht${r.seed}`) * 0.16) }));
const emoAt = (t: number, steps: [number, Emo][], base: Emo): Emo => steps.reduce<Emo>((e, [s, v]) => (t >= s ? v : e), base);
type Shot = {
  loc: Loc; light: Light; a: [V3, V3]; b: [V3, V3]; fov: number; punch: Punch; label: string;
  hh?: number; mm?: number; poster?: boolean; tv?: number; flicker?: number; precip?: "rain" | "snow" | "window"; zoom?: number;
  draw?: (c: Ctx) => React.ReactNode;
  /** доп. цветокор кадра (CSS filter) и тонировка */
  grade?: string; tint?: string; winter?: boolean;
};

const SHOTS: Shot[] = [
  // 0 крючок: открытый гараж ночью, пустая жестянка общака, Саша со спины
  {
    loc: "garages", light: "night", a: [[4.75, 1.3, 2.4], [4.75, 1.0, -3]], b: [[4.75, 1.3, 2.4], [4.75, 1.0, -3]], fov: 50, punch: "none", label: "СУББОТА · 17:00", precip: "snow", winter: true,
    grade: "brightness(0.82) contrast(1.15) saturate(0.5)", tint: "rgba(90,20,24,.25)",
    draw: ({ t, tl, F }) => {
      const hb = Math.pow(Math.max(0, Math.sin(tl * 5.2)), 12);
      return (
        <>
          <Figure who="sasha" t={t} x={230} y={F(230, 1150, 1.6)} h={1150} back pose={{ ...POCKETS, head: 9, lean: -2 - hb * 1.5, bob: hb * 6 }} dim={0.55} light={{ x: 1, k: 0.9 }} cast={0} />
          <TinBox x={680} y={1230} s={0.95} t={t} />
        </>
      );
    },
  },
  // 1 «Ключ был только у меня»
  {
    loc: "garages", light: "night", a: [[3.6, 1.5, 1.6], [5.0, 1.15, -3.5]], b: [[3.6, 1.5, 1.6], [5.0, 1.15, -3.5]], fov: 50, punch: "none", label: "СУББОТА · 17:00", precip: "snow", winter: true,
    draw: ({ t, F }) => {
      const kIn = out3(clamp((t - wordT(1, 6)) / 0.35));
      return (
        <>
          <Figure who="sasha" t={t} x={560} y={F(560, 1120, 1.6)} h={1120} pose={{ ...POCKETS, head: beat(t, 1) * 5, bob: beat(t, 1) * 6 }} look={[-0.6, 0.2]} emo={emoAt(t, [[wordT(1, 3), "scared"], [wordT(1, 6), "worried"]], "worried")} light={{ x: 1, k: 0.85 }} />
          {kIn > 0 && <g transform={`translate(820 600) scale(${kIn})`}><KeyInset k={kIn} /></g>}
        </>
      );
    },
  },
  // 2 Бугор снизу: «А теперь запомни: ключ был у тебя»
  {
    loc: "garages", light: "night", a: [[1.0, 0.33, 4.2], [1.2, 2.5, -2]], b: [[1.0, 0.33, 4.2], [1.2, 2.5, -2]], fov: 52, punch: "none", label: "СУББОТА · 17:10", precip: "snow", winter: true,
    draw: ({ t, G, F }) => {
      const pt = clamp((t - wordT(2, 6)) / 0.4);
      const hB = 1380 * (1 + 0.07 * pt);
      return (
        <>
          <Crowd t={t} light={{ x: 1, k: 0.8 }} emo="angry" far={1500} people={onFloor(G, BUGOR_CROWD)} />
          <Figure who="bugor" t={t} x={540} y={F(540, hB, 1.85)} h={hB} pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 20 - pt * 6 + beat(t, 2) * 6, rEl: 10 + pt * 104, rShape: pt > 0.5 ? "point" : "open", head: 3 + beat(t, 2) * 6, lean: pt * 4 + beat(t, 2) * 3 }} mouth={talk(t, 2, 0)} look={[0, 0.5]} emo={emoAt(t, [[wordT(2, 4), "angry"], [wordT(2, 6), "smirk"]], "hard")} cig="filter" light={{ x: 1, k: 0.85 }} cast={0.5} />
        </>
      );
    },
  },
  // 3 следы кед на снегу, дыра в левой подошве
  {
    loc: "garages", light: "night", a: [[4.0, 1.4, 2.0], [4.0, 0, -1]], b: [[4.0, 1.4, 2.0], [4.0, 0, -1]], fov: 50, punch: "none", label: "СУББОТА · 17:30", precip: "snow", winter: true,
    draw: ({ t, tl }) => <Prints t={t} tl={tl} mark={clamp((t - wordT(3, 6)) / 0.3)} />,
  },
  // 4 Илюха у «Продуктов» тёти Любы, покупатели входят/выходят, Саша подходит (со спины)
  {
    loc: "shop", light: "night", a: [[-0.4, 1.5, 5.2], [0.6, 1.35, -3]], b: [[-0.4, 1.5, 5.2], [0.6, 1.35, -3]], fov: 50, punch: "none", label: "СУББОТА · 18:20", precip: "snow",
    draw: ({ t, G }) => {
      const il = G(-0.6, 1.1, 1.62), sa = G(0.2, 3.1, 1.62);
      return (
        <>
          <Visitors t={t} G={G} />
          <Figure who="ilya" t={t} x={il.x} y={il.y} h={il.h} pose={{ ...POCKETS, head: -6 + Math.sin(t * 1.4) * 3, lean: -2 }} look={[0.7, 0.4]} emo={emoAt(t, [[wordT(4, 2), "scared"]], "worried")} light={{ x: 1, k: 0.85 }} />
          <Figure who="sasha" t={t} x={sa.x} y={sa.y} h={sa.h} back pose={{ ...POCKETS, head: -4 }} light={{ x: 1, k: 0.85 }} dim={0.2} />
        </>
      );
    },
  },
  // 5 Илюха крупно, плачет: «мамке на операцию»
  {
    loc: "shop", light: "night", a: [[-1.4, 1.5, 3.4], [0.9, 1.45, -3]], b: [[-1.4, 1.5, 3.4], [0.9, 1.45, -3]], fov: 50, punch: "none", label: "СУББОТА · 18:21", precip: "snow",
    draw: ({ t, G }) => <><Visitors t={t} G={G} /><Figure who="ilya" t={t} x={430} y={3000} h={2550} pose={{ ...POCKETS, head: -5 + beat(t, 5) * 6 + Math.sin(t * 9) * 1.5, bob: beat(t, 5) * 8, lean: -beat(t, 5) * 3 }} mouth={talk(t, 5, 0)} look={[-0.5, 0.3]} emo={emoAt(t, [[wordT(5, 5), "scared"]], "sad")} eyes={0.6} light={{ x: 1, k: 0.85 }} /></>,
  },
  // 6 гаражи, 19:40: старшие у бочки, Саша идёт к ним
  {
    loc: "garages", light: "night", a: [[8.75, 2.15, 5.8], [0.25, 1.2, -2]], b: [[8.75, 2.15, 5.8], [0.25, 1.2, -2]], fov: 50, punch: "none", label: "СУББОТА · 19:40", precip: "snow", winter: true,
    draw: ({ t, G, F }) => (
      <>
        <Crowd t={t} light={{ x: 1, k: 0.8 }} emo="hard" far={1300} people={onFloor(G, GARAGE_CROWD)} />
        <Figure who="sasha" t={t} x={330} y={F(330, 1250, 1.6)} h={1250} back pose={{ ...POCKETS, head: Math.sin(t * 1.2) * 3 }} dim={0.35} light={{ x: 1, k: 0.9 }} />
      </>
    ),
  },
  // 7 Бугор вплотную: «Ну? Кто?»
  {
    loc: "garages", light: "night", a: [[1.0, 0.5, 3.6], [1.2, 2.2, -2]], b: [[1.0, 0.5, 3.6], [1.2, 2.2, -2]], fov: 50, punch: "none", label: "СУББОТА · 19:40", precip: "snow", winter: true,
    draw: ({ t, tl }) => {
      const k = out3(clamp(tl / 0.8));
      return <Figure who="bugor" t={t} x={540} y={2900 + k * 80} h={2350 * (1 + 0.05 * k)} pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket", lean: 4 * k, head: beat(t, 7) * 6 }} mouth={talk(t, 7, 0)} look={[0, 0.35]} emo={emoAt(t, [[wordT(7, 1), "angry"]], "hard")} cig="filter" eyes={0.45} light={{ x: 1, k: 0.9 }} />;
    },
  },
  // 8 Саша крупно, молчит — сердце, взгляд мечется
  {
    loc: "garages", light: "night", a: [[3.0, 1.6, 3.0], [0, 1.6, -2]], b: [[3.0, 1.6, 3.0], [0, 1.6, -2]], fov: 50, punch: "none", label: "СУББОТА · 19:40", precip: "snow", winter: true,
    grade: "contrast(1.1) saturate(0.6)", tint: "rgba(90,20,24,.18)",
    draw: ({ t, tl }) => {
      const hb = Math.pow(Math.max(0, Math.sin(tl * 3.93)), 10);
      return <Figure who="sasha" t={t} x={540} y={3020} h={2600 * (1 + hb * 0.012)} pose={{ ...POCKETS, head: Math.sin(t * 2.2) * 4, bob: hb * 8 }} look={[Math.sin(t * 2.6) > 0 ? 0.8 : -0.8, 0.1]} emo={tl < 0.9 ? "scared" : "hard"} eyes={0.7} light={{ x: 1, k: 0.85 }} />;
    },
  },
];

const TAIL = 3.4; // хвост: молчание Саши + финальный вопрос
const STARTS = [...LS.map((s, k) => (k === 0 ? 0 : s - 0.05)), WORDS.total - 0.15];
const END = WORDS.total + TAIL;
const shotAt = (t: number) => {
  let i = 0;
  for (let k = 0; k < STARTS.length; k++) if (t >= STARTS[k]) i = k;
  return { i, s: STARTS[i], e: STARTS[i + 1] ?? END };
};

/** Жестянка из-под монпансье на ящике — пустая, крышка рядом. */
const TinBox = ({ x, y, s, t }: { x: number; y: number; s: number; t: number }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-260} y={-40} width={520} height={260} fill="#5a4330" stroke={LINE_C} strokeWidth={8} />
    {[0, 1, 2].map((k) => <line key={k} x1={-260} y1={30 + k * 70} x2={260} y2={30 + k * 70} stroke="#3e2d20" strokeWidth={6} />)}
    <ellipse cx={0} cy={-40} rx={150} ry={46} fill="#2a2420" stroke={LINE_C} strokeWidth={7} />
    <ellipse cx={0} cy={-44} rx={132} ry={36} fill="#14110f" />
    <g transform="translate(200 -70) rotate(-24)">
      <ellipse cx={0} cy={0} rx={150} ry={46} fill="#b0402e" stroke={LINE_C} strokeWidth={7} />
      <ellipse cx={0} cy={-6} rx={118} ry={30} fill="#c9a35c" />
      <text x={0} y={4} fontSize={34} textAnchor="middle" fontFamily={RUSSO} fill="#5a2a1e">МОНПАНСЬЕ</text>
    </g>
    <circle cx={-90 + Math.sin(t * 0.8) * 4} cy={-30} r={6} fill="#c9c2b0" opacity={0.6} />
  </g>
);
const LINE_C = "#1d1d1f";

/** Макро: цепочка следов кед на снегу под фонариком; в левой подошве дыра. */
const Prints = ({ t, tl, mark }: { t: number; tl: number; mark: number }) => {
  const steps = Array.from({ length: 7 }, (_, k) => {
    const d = k / 6; // 0 — ближний, 1 — дальний
    const sc = 1.35 - d * 0.95;
    return { x: 540 + (k % 2 ? 1 : -1) * 120 * sc + Math.sin(k * 1.7) * 30 * sc, y: 1720 - Math.pow(d, 0.8) * 1150, sc, left: k % 2 === 0 };
  });
  const near = steps[0];
  const swing = Math.sin(tl * 0.9) * 40;
  return (
    <>
      <defs>
        <linearGradient id="pSnow" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#1a2230" />
          <stop offset="0.4" stopColor="#5f6b7a" />
          <stop offset="1" stopColor="#c8d0d8" />
        </linearGradient>
        <radialGradient id="pTorch" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#fff6dc" stopOpacity={0.55} />
          <stop offset="0.6" stopColor="#fff6dc" stopOpacity={0.15} />
          <stop offset="1" stopColor="#fff6dc" stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#pSnow)" />
      {Array.from({ length: 160 }, (_, i) => <circle key={i} cx={random(`sx${i}`) * 1080} cy={500 + random(`sy${i}`) * 1420} r={1 + random(`sr${i}`) * 3} fill="#ffffff" opacity={0.25 + random(`so${i}`) * 0.3} />)}
      {steps.map((p, k) => (
        <g key={k} transform={`translate(${p.x} ${p.y}) scale(${p.sc} ${p.sc * 0.62}) rotate(${p.left ? -6 : 6})`}>
          <path d="M-70 -170 C-80 -230 80 -230 70 -170 L80 40 C85 130 50 190 0 190 C-50 190 -85 130 -80 40 Z" fill="#8f9aa6" stroke="#6d7884" strokeWidth={8} />
          {Array.from({ length: 9 }, (_, j) => <line key={j} x1={-60} y1={-160 + j * 38} x2={60} y2={-160 + j * 38} stroke="#74808c" strokeWidth={9} />)}
          {p.left && <ellipse cx={-8} cy={-70} rx={34} ry={44} fill="#2b2f36" stroke="#4a525c" strokeWidth={5} />}
        </g>
      ))}
      <ellipse cx={540 + swing} cy={1500} rx={520} ry={420} fill="url(#pTorch)" style={{ mixBlendMode: "screen" }} />
      {mark > 0 && (
        <g transform={`translate(${near.x - 8 * near.sc} ${near.y - 70 * near.sc * 0.62})`} opacity={mark}>
          <circle r={(70 + Math.sin(t * 8) * 6) * near.sc} fill="none" stroke="#e0392b" strokeWidth={10} />
          <line x1={60 * near.sc} y1={-60 * near.sc} x2={190} y2={-400} stroke="#e0392b" strokeWidth={8} />
          <g transform="translate(150 -474)">
            <rect x={0} y={0} width={190} height={74} fill="#e0392b" />
            <text x={95} y={54} fontSize={50} textAnchor="middle" fontFamily={RUSSO} fill="#fff">ДЫРА</text>
          </g>
        </g>
      )}
    </>
  );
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
const gndOf = (sh: Shot) => (X: number, Z: number, m = 1.75, Y = 0): GP => {
  const c = camObj(sh);
  const [x, y] = toDraw(sh, new THREE.Vector3(X, Y, Z).project(c));
  const [, yt] = toDraw(sh, new THREE.Vector3(X, Y + m, Z).project(c));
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
const KEY = ["вор", "отвечать", "общак", "деньги", "ключ", "запомни", "кед", "дыр", "илюха", "друг", "операци", "вернул", "двадцати", "старшие", "кто"];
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
    <div style={{ position: "absolute", top: 1372, left: 60, right: 60, textAlign: "center", fontFamily: RUSSO }}>
      <span style={{ display: "inline-block", fontSize: 40, letterSpacing: 3, color: "#121212", background: SPK_COL[who] ?? "#ddd", padding: "4px 20px", borderRadius: 6, border: "4px solid #121212", boxShadow: "0 5px 0 rgba(0,0,0,.45)" }}>{who}</span>
    </div>
    <div style={{ position: "absolute", top: 1450, left: 60, right: 60, display: "flex", flexWrap: "wrap", justifyContent: "center", gap: "6px 38px", fontFamily: RUSSO }}>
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

/** Финальный арт: двор ночью, Саша в центре, Илюха плачет, в тени — Бугор. */
const EndArt = ({ t, k }: { t: number; k: number }) => {
  const zz = 1.06 - k * 0.06;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
      <defs>
        <linearGradient id="eaSky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#0f131b" />
          <stop offset="0.5" stopColor="#252a36" />
          <stop offset="0.66" stopColor="#3a2a2c" />
          <stop offset="0.76" stopColor="#c9ced4" />
        </linearGradient>
        <radialGradient id="eaGlow" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#ff9a48" stopOpacity={0.5} />
          <stop offset="1" stopColor="#ff9a48" stopOpacity={0} />
        </radialGradient>
      </defs>
      <rect width={1080} height={1920} fill="url(#eaSky)" />
      <g transform={`translate(540 960) scale(${zz}) translate(-540 -960)`}>
        {[0, 1, 2, 3, 4].map((i) => (
          <g key={i}>
            <rect x={-20 + i * 230} y={880} width={224} height={330} fill={["#3b2e2a", "#2f3530", "#2c3340", "#3a3428", "#3b2e2a"][i]} />
            <rect x={-26 + i * 230} y={868} width={236} height={18} fill="#d9dde2" />
            <line x1={92 + i * 230} y1={900} x2={92 + i * 230} y2={1210} stroke="#121214" strokeWidth={4} />
          </g>
        ))}
        <rect x={0} y={1200} width={1080} height={720} fill="#c3c9d0" />
        <ellipse cx={540} cy={1000} rx={520} ry={520} fill="url(#eaGlow)" />
        <Figure who="bugor" t={t} x={870} y={1330} h={860} flip pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" }} look={[-0.7, 0.2]} emo="hard" cig="filter" dim={0.6} light={{ x: -1, k: 0.9 }} cast={0} />
        <Figure who="ilya" t={t} x={210} y={1350} h={820} pose={{ ...POCKETS, head: -6 }} look={[0.8, 0.3]} emo="sad" dim={0.25} light={{ x: 1, k: 0.85 }} cast={0} />
        <Figure who="sasha" t={t} x={540} y={1470} h={1060} pose={POCKETS} look={[0, 0.1]} emo="hard" eyes={0.6} light={{ x: 1, k: 0.8 }} cast={0.3} />
      </g>
      <rect y={1100} width={1080} height={820} fill="#0b0c0e" opacity={0.0} />
      <rect y={1180} width={1080} height={740} fill="url(#eaSky)" opacity={0} />
      <rect y={1240} width={1080} height={680} fill="#0b0c0e" opacity={0.72} />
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

export const Obshak1: React.FC = () => {
  const f = useCurrentFrame();
  const t = f / FPS;
  const { i, s, e } = shotAt(t);
  const sh = SHOTS[i];
  const tl = t - s, dur = e - s;
  const cam = camOf(sh, tl, dur, t);
  const dNext = e - t;
  const xT = i < SHOTS.length - 1 && i !== 7 && dNext < TRANS_SPAN[TRANS] ? -dNext : i > 0 ? tl : 99;
  const fx = transFx(TRANS, xT, i);
  const z = 1 + (sh.zoom ?? 0) * cam.k - (sh.punch === "push" ? 0.22 * cam.p : 0);
  const wx = sh.punch === "whip" ? 420 * cam.p : 0;
  const endK = clamp((t - (WORDS.total + 1.0)) / 0.4);
  return (
    <AbsoluteFill style={{ background: "#11141a" }}>
      <AbsoluteFill style={{ ...fx.wrap, filter: `saturate(0.68) sepia(0.2) contrast(0.94) brightness(0.92) ${sh.grade ?? ""} ${fx.filter}` }}>
        <ThreeCanvas width={1080} height={1920} dpr={1} shadows="soft" gl={{ antialias: true, preserveDrawingBuffer: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.1 }}>
          <World loc={sh.loc} light={sh.light} t={t} pos={cam.pos} tgt={cam.tgt} fov={sh.fov} hh={sh.hh} mm={sh.mm} poster={sh.poster} staticOn={sh.tv} flicker={sh.flicker} winter={sh.winter} />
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
        <div style={{ position: "absolute", top: 210, left: 54, fontFamily: RUSSO, fontSize: 34, color: "#ffcf4a", opacity: 1 - clamp((t - 3) / 0.6), letterSpacing: 3 }}>АСФАЛЬТ · СЕРИЯ 1 · «ОБЩАК»</div>
      )}
      {endK < 0.05 && <Subs t={t} />}
      {/* обрыв: затемнение + титр */}
      <AbsoluteFill style={{ background: "#0b0c0e", opacity: endK }} />
      {endK > 0 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "flex-end", paddingBottom: 230, fontFamily: RUSSO, color: "#f4efe4", opacity: endK, textAlign: "center" }}>
          <EndArt t={t} k={clamp((t - (WORDS.total + 1.0)) / 2.4)} />
          <div style={{ position: "relative", fontSize: 78, lineHeight: 1.05, WebkitTextStroke: "9px #121212", paintOrder: "stroke fill", textShadow: "0 10px 0 rgba(0,0,0,.5)" }}>СДАТЬ ДРУГА<br />ИЛИ ВЗЯТЬ<br />НА СЕБЯ?</div>
          <div style={{ position: "relative", display: "flex", gap: 24, marginTop: 34 }}>
            <div style={{ fontSize: 46, color: "#121212", background: "#e3705a", padding: "8px 26px", border: "5px solid #121212" }}>1 — СДАТЬ</div>
            <div style={{ fontSize: 46, color: "#121212", background: "#7fb2e5", padding: "8px 26px", border: "5px solid #121212" }}>2 — НА СЕБЯ</div>
          </div>
          <div style={{ position: "relative", fontSize: 36, marginTop: 26, color: "#ffcf4a", letterSpacing: 4 }}>ПИШИ В КОММЕНТАХ</div>
        </AbsoluteFill>
      )}
      <Audio src={staticFile("audio/obshak1/mix.wav")} />
    </AbsoluteFill>
  );
};
