import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { MONT } from "../pelmeni/kit";
import { DimaFlat, RimCold, RimDefs, TEMA_PAL, ValeraBlack } from "./chars2";
import { Room3D, ppm as roomPpm, proj as roomProj, View } from "./Room3D";
import { Hall3D, hallProj } from "./Hall3D";
import { Film, Gazyava, Kiriki, Phone } from "./ShkafTest";
import { MamaCallScreen } from "./MamaCall";
import VO from "../../public/audio/shkaf2/vo2.json";

/* «Сосед в шкафу» v2 — врыв с двери, подводка автора, плотные диалоги (15 сцен).
   Тайминг из длительностей реплик (vo2.json): стык 0.03 с, перебивания −0.06 с. Риги — DimaFlat/ValeraBlack без изменений геометрии. */
export const FPS = 30;
type Line = { id: string; who: string; dur: number; text: string; env: number[] };
const V = VO as Line[];
const N = V.length;
type P2 = [number, number];

/* ── таймлайн ── */
const GAP: Record<number, number> = {
  0: 0.25, // дверь распахивается с 0-го кадра, автор вступает сразу
  1: 0.6, // ХРУСЬ! из шкафа → ШКАФ-CAM
  2: -0.06, 9: -0.06, 21: -0.06, // перебивания
  4: 0.02, 30: 0.02, 39: 0.02, 40: 0.02, 46: 0.02, // склейка одной фразы
  10: 0.9, // шкаф распахивается
  14: 0.35, // обрыв бита в тишину перед ответом Валеры
  19: 0, // «моментально»
  23: 0.3, // флешбэк
  28: 0.5, // гудок видеозвонка
  35: 0.3, // ШКАФ-CAM 0.6 с
  45: 1.0, // тёмная виньетка перед «Нет. Я остаюсь»
};
type Seg = { i: number; who: string; a: number; b: number };
export const TL2: Seg[] = (() => {
  let t = 0;
  return V.map((l, i) => {
    t += GAP[i] ?? 0.03;
    const s = { i, who: l.who, a: t, b: t + l.dur };
    t = s.b;
    return s;
  });
})();
const at = (i: number) => TL2[i];
const FREEZE = TL2[N - 1].b + 0.2;
export const SHKAF2_FRAMES = Math.ceil((FREEZE + 2.5) * FPS);
const HALL_END = 1.35;

/* ── план реплик: [план | [план, доля, план], поза Димы, поза Валеры, эмоция Димы] ── */
type Shot = "track" | "cam" | "D" | "F" | "V" | "Vz" | "ward" | "wide" | "out" | "flash" | "call";
type Plan = [Shot | [Shot, number, Shot], string, string, string];
const PLAN: Plan[] = [
  ["track", "rest", "hang", "tired"], // 0 автор
  ["cam", "rest", "hang", "build"], // 1 Валера в шкафу
  ["D", "point", "hang", "build"], // 2
  ["D", "fists", "hang", "hyst"], // 3
  [["D", 0.45, "F"], "fists", "hang", "hyst"], // 4 перевод камеры на диван
  ["F", "rest", "hang", "build"], // 5 Тёма (оригинал)
  ["F", "rest", "hang", "build"], // 6
  ["D", "point", "hang", "angry"], // 7
  ["F", "rest", "hang", "angry"], // 8
  ["D", "point", "hang", "angry"], // 9
  [["ward", 0.4, "V"], "rest", "wave", "panic"], // 10 Валера вылезает
  ["D", "panic", "hang", "panic"], // 11
  ["V", "panic", "shrug", "panic"], // 12
  ["D", "point", "hang", "angry"], // 13
  ["V", "rest", "shrug", "angry"], // 14
  ["F", "rest", "hang", "angry"], // 15
  ["D", "fists", "hang", "hyst"], // 16
  ["V", "rest", "hang", "angry"], // 17
  ["D", "point", "hang", "angry"], // 18
  ["Vz", "point", "hang", "angry"], // 19 наезд на Валеру
  ["F", "rest", "hang", "build"], // 20
  ["out", "head", "hang", "hyst"], // 21 отъезд, Дима за голову
  ["V", "head", "shrug", "panic"], // 22
  ["flash", "rest", "carry", "angry"], // 23 ФЛЕШБЭК
  ["D", "fists", "hang", "hyst"], // 24
  ["F", "rest", "hang", "angry"], // 25
  ["D", "phone", "hang", "hyst"], // 26
  ["V", "phone", "wave", "angry"], // 27
  ["call", "phone", "hang", "innocent"], ["call", "phone", "hang", "innocent"], ["call", "phone", "hang", "innocent"], ["call", "phone", "hang", "innocent"],
  ["call", "phone", "hang", "innocent"], ["call", "phone", "hang", "innocent"], ["call", "phone", "hang", "innocent"], // 28–34
  ["V", "rest", "offer", "build"], // 35 «КИРИКИ с хреном»
  ["F", "rest", "offer", "build"], // 36
  ["D", "point", "offer", "angry"], // 37
  ["D", "eat", "hang", "bliss"], // 38
  ["D", "eat", "hang", "bliss"], // 39
  ["D", "panic", "hang", "panic"], // 40 «она шевелится»
  ["V", "panic", "hang", "panic"], // 41
  ["F", "rest", "hang", "panic"], // 42
  ["wide", "bottle", "hang", "angry"], // 43 общий план
  ["wide", "bottle", "hang", "angry"], // 44
  ["V", "bottle", "hang", "angry"], // 45
  ["V", "bottle", "hang", "angry"], // 46
  ["F", "bottle", "hang", "angry"], // 47
  ["D", "panic", "hang", "panic"], // 48
];
const SCENE = [1, 2, 2, 3, 3, 4, 4, 4, 4, 4, 5, 5, 5, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 8, 8, 8, 9, 9, 10, 10, 10, 10, 10, 10, 10, 11, 11, 11, 12, 12, 12, 12, 12, 13, 13, 14, 14, 14, 14];

type Pose = { R: P2; L: P2; item?: string };
const DP: Record<string, Pose> = {
  rest: { R: [104, -306], L: [-104, -306] },
  point: { R: [250, -600], L: [-104, -306] },
  fists: { R: [120, -640], L: [-140, -600] },
  panic: { R: [150, -780], L: [-150, -780] },
  head: { R: [96, -742], L: [-96, -742] },
  phone: { R: [120, -740], L: [-104, -306], item: "phone" },
  eat: { R: [150, -560], L: [-104, -306], item: "pack" },
  bottle: { R: [120, -420], L: [-104, -306], item: "bottle" }, // ниже плеч — лицо Тёмы открыто
};
// руки Валеры — всегда ниже уровня плеч (плечо ≈ −1110)
const VP: Record<string, Pose> = {
  hang: { R: [118, -470], L: [-118, -470] },
  shrug: { R: [260, -760], L: [-260, -760] },
  wave: { R: [320, -980], L: [-118, -470] },
  offer: { R: [400, -720], L: [-118, -470], item: "pack" },
  carry: { R: [230, -820], L: [150, -800], item: "box" },
};
type Emo = { rage: number; tired: number; blood: number; white: number; fear: number; aura: number; jit: number; face?: "grin" | "smile" | "bliss" };
const E0: Emo = { rage: 0, tired: 0, blood: 0, white: 0, fear: 0, aura: 0, jit: 0 };
const EMO: Record<string, Emo> = {
  tired: { ...E0, tired: 1 },
  build: { ...E0, rage: 0.45, tired: 0.4, aura: 0.35 },
  angry: { ...E0, rage: 0.8, aura: 0.55 },
  hyst: { ...E0, rage: 1, blood: 1, aura: 1, jit: 1, face: "grin" },
  panic: { ...E0, rage: 0.55, white: 1, fear: 1, jit: 0.6 },
  innocent: { ...E0, fear: 0.6, face: "smile" },
  bliss: { ...E0, face: "bliss" },
};

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = (k: number) => k * k * (3 - 2 * k);
const cubic = (k: number) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2); // Easing.inOut(Easing.cubic)
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp2 = (a: P2, b: P2, k: number): P2 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const envAt = (s: Seg, t: number) => {
  if (t < s.a || t > s.b) return 0;
  const e = V[s.i].env;
  const k = (t - s.a) * FPS;
  const i0 = Math.floor(k);
  return lerp(e[Math.min(i0, e.length - 1)] ?? 0, e[Math.min(i0 + 1, e.length - 1)] ?? 0, k - i0);
};
/** индекс реплики, к которой уже идёт переход (за 0.25 с до начала) */
const lineAt = (t: number, lead = 0.25) => {
  let k = 0;
  for (let j = 0; j < N; j++) if (TL2[j].a - lead <= t) k = j;
  return k;
};
/** смена поз и эмоций — плавно за 15 кадров (0.5 с), Easing.inOut(cubic) */
const blendAt = (t: number) => {
  const k = lineAt(t);
  const kk = cubic(clamp((t - (TL2[k].a - 0.25)) / 0.5));
  return { k, prev: Math.max(0, k - 1), kk };
};

/* ── пути ── */
type Key = [number, number, number];
const pathAt = (K: Key[], t: number, speed = 9) => {
  if (t <= K[0][0]) return { x: K[0][1], z: K[0][2], walk: 0, d: 0 };
  for (let i = 0; i < K.length - 1; i++) {
    const [ta, xa, za] = K[i], [tb, xb, zb] = K[i + 1];
    if (t < tb) {
      const k = (t - ta) / (tb - ta);
      const moving = Math.hypot(xb - xa, zb - za) > 0.01;
      return { x: lerp(xa, xb, k), z: lerp(za, zb, k), walk: moving ? 1 : 0, d: (t - ta) * speed };
    }
  }
  const L = K[K.length - 1];
  return { x: L[1], z: L[2], walk: 0, d: 0 };
};
const dimaHall = (t: number) => pathAt([[0, 0, -3.05], [HALL_END, -0.1, -0.85]], t, 13);
const dimaRoom = (t: number) => pathAt([
  [HALL_END + 0.02, 1.25, -2.55], [HALL_END + 0.65, 0.25, -2.2], [HALL_END + 1.35, -0.075, -0.85],
  [at(11).a - 0.05, -0.075, -0.85], [at(11).a + 0.35, 0.08, -0.55], // отшатывается от шкафа
], t, 13);
const ROOM_V = { x: -0.75, z: -1.95 };
const WARD = { x: -1.1, z: -2.52 };
const ROOM_F = { x: 0.62, z: -1.0 }; // Тёма сидит на краю «дивана»
const valeraFlash = (t: number) => pathAt([[at(23).a - 0.2, 1.15, -2.3], [at(23).b - 0.2, -0.85, -2.4]], t, 4.5);

/* ── оверлеи ── */
const Sfx = ({ text, x, y, k, c = "#ffe08a", rot = -8, size = 96 }: { text: string; x: number; y: number; k: number; c?: string; rot?: number; size?: number }) => {
  if (k < 0 || k > 1) return null;
  const sc = k < 0.15 ? lerp(0.4, 1.15, k / 0.15) : lerp(1.15, 1, clamp((k - 0.15) / 0.2));
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${sc})`} opacity={k > 0.75 ? (1 - k) / 0.25 : 1}>
      <text textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={size} fill={c} stroke="#16120e" strokeWidth={14} paintOrder="stroke" strokeLinejoin="round">{text}</text>
    </g>
  );
};
/** ударная волна от «ХРУСЬ!» */
const Shock = ({ x, y, k }: { x: number; y: number; k: number }) => {
  if (k < 0 || k > 1) return null;
  return <g>{[0, 0.18, 0.36].map((d, i) => { const q = clamp((k - d) / 0.6); return q > 0 && q < 1 ? <circle key={i} cx={x} cy={y} r={40 + q * 420} fill="none" stroke="#ffe08a" strokeWidth={16 * (1 - q)} opacity={1 - q} /> : null; })}</g>;
};

/* субтитры по 2–4 слова, ударное слово цветом */
const MAT = /(сук|бля|хуй|хуя|пизд|ебал|ёб|еб твою|заеб|въёб|жмур|бледот)/i;
const FOOD = /(кирик|хрен|пачк|коробк|пив|просрочк)/i;
const KEY = /(валер|шкаф|шифоньер|парол|вай|мам|жэк|антресол|диван|роутер|регистрац|коммуналк|подъезд|тём|двенадцат|эхо|скелет)/i;
type Chunk = { a: number; words: string[] };
const CHUNKS: Chunk[][] = V.map((l, i) => {
  const words = l.text.split(/\s+/).filter(Boolean);
  const groups: string[][] = [];
  let cur: string[] = [];
  for (const w of words) {
    cur.push(w);
    const punct = /[.,!?…—]$/.test(w) || w === "—";
    if (cur.length >= 4 || (punct && cur.length >= 2)) { groups.push(cur); cur = []; }
  }
  if (cur.length) { if (cur.length === 1 && groups.length && groups[groups.length - 1].length < 4) groups[groups.length - 1].push(...cur); else groups.push(cur); }
  const tot = groups.reduce((s, g) => s + g.join(" ").length, 0);
  let acc = 0;
  return groups.map((g) => { const c = { a: TL2[i].a + (V[i].dur * acc) / tot, words: g }; acc += g.join(" ").length; return c; });
});
const hiColor = (w: string) => (MAT.test(w) ? "#FF3B30" : FOOD.test(w) ? "#FFD60A" : KEY.test(w) ? "#00F5D4" : null);
const Sub = ({ c, k }: { c: Chunk; k: number }) => {
  const text = c.words.join(" ").toUpperCase();
  const fs = Math.min(80, 860 / (Math.max(6, text.length) * 0.72));
  const pop = 1 + 0.12 * Math.exp(-k * 12);
  let hi = -1;
  c.words.forEach((w, j) => { if (hi < 0 && hiColor(w)) hi = j; });
  return (
    <g transform={`translate(540 1360) scale(${pop}) translate(-540 -1360)`}>
      <text x={540} y={1360} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={fs} stroke="#000" strokeWidth={14} paintOrder="stroke" strokeLinejoin="round" fill="#fff">
        {c.words.map((w, j) => <tspan key={j} fill={j === hi ? hiColor(w)! : "#fff"}>{(j ? " " : "") + w.toUpperCase()}</tspan>)}
      </text>
    </g>
  );
};
const NameTag = ({ name, x, y }: { name: string; x: number; y: number }) => {
  const w = name.length * 21 + 40;
  return (
    <g transform={`translate(${clamp(x, w / 2 + 20, 1060 - w / 2)} ${clamp(y, 150, 1200)})`}>
      <rect x={-w / 2} y={-22} width={w} height={44} rx={10} fill="#f4f1e6" stroke="#16120e" strokeWidth={4} />
      <text y={11} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={30} fill="#16120e">{name}</text>
    </g>
  );
};

/* HUD: шкала нервов Димы */
const NERVE: [number, number][] = [[HALL_END + 0.2, 45], [at(2).a, 65], [at(3).a, 75], [at(5).a, 55], [at(11).a, 80], [at(13).a, 90], [at(18).a, 95], [at(26).a, 100]];
const nerveAt = (t: number) => {
  let v = 40;
  for (const [tt, val] of NERVE) if (t >= tt) v = lerp(v, val, cubic(clamp((t - tt) / 0.4)));
  return v;
};
const RageMeter = ({ t, y = 150 }: { t: number; y?: number }) => {
  const v = nerveAt(t);
  const over = v >= 99.5;
  const tOver = t - at(26).a;
  const blink = over && Math.floor(t * 4) % 2 === 0;
  const W = 330;
  const show = clamp((t - HALL_END) / 0.3);
  const jx = over && tOver < 0.6 ? Math.sin(t * 90) * 6 : 0;
  return (
    <g transform={`translate(${36 + jx} ${y})`} opacity={show}>
      <rect width={430} height={104} rx={16} fill="#0c0b09" opacity={0.72} stroke={over ? "#FF3B30" : "#3a352a"} strokeWidth={4} />
      <text x={22} y={38} fontFamily={MONT} fontWeight={900} fontSize={27} fill="#f4f1e6">НЕРВЫ ДИМЫ</text>
      <text x={408} y={38} textAnchor="end" fontFamily={MONT} fontWeight={900} fontSize={27} fill={v > 85 ? "#FF3B30" : v > 60 ? "#FFD60A" : "#9be08a"}>{Math.round(v)}%</text>
      <defs>
        <linearGradient id="nerveG" x1="0" x2="1"><stop offset="0" stopColor="#5fd35a" /><stop offset="0.55" stopColor="#FFD60A" /><stop offset="1" stopColor="#FF3B30" /></linearGradient>
        <clipPath id="nerveC"><rect x={22} y={56} width={(W * v) / 100} height={30} rx={8} /></clipPath>
      </defs>
      <rect x={22} y={56} width={W} height={30} rx={8} fill="#2a2620" />
      <rect x={22} y={56} width={W} height={30} rx={8} fill="url(#nerveG)" clipPath="url(#nerveC)" />
      <rect x={22} y={56} width={W} height={30} rx={8} fill="none" stroke="#16120e" strokeWidth={3} />
      {over && <path d="M120 56 L138 70 L128 76 L150 86 M240 56 L228 68 L246 74 L236 86 M300 56 L312 72 L298 86" stroke="#16120e" strokeWidth={4} fill="none" strokeLinejoin="round" />}
      {over && <text x={372} y={80} textAnchor="end" fontFamily={MONT} fontWeight={900} fontSize={22} fill={blink ? "#fff" : "#FF3B30"} stroke="#16120e" strokeWidth={5} paintOrder="stroke">ПЕРЕГРЕВ</text>}
      {over && Array.from({ length: 7 }, (_, i) => {
        const ph = (tOver * 0.55 + i * 0.143) % 1;
        return <circle key={i} cx={60 + i * 48 + Math.sin(t * 2 + i) * 14} cy={50 - ph * 150} r={10 + ph * 26} fill="#8a8780" opacity={0.42 * (1 - ph) * clamp(tOver / 0.3)} />;
      })}
    </g>
  );
};

/* ШКАФ-CAM: ночное видение из шкафа */
const ShkafCam = ({ t, k, mouth, id }: { t: number; k: number; mouth: number; id: string }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ filter: "grayscale(1) sepia(1) hue-rotate(58deg) saturate(3.4) brightness(1.15) contrast(1.15)" }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <RimDefs />
        <RimCold />
        <rect width={1080} height={1920} fill="#1b1f1b" />
        {/* внутренность шкафа: штанга, вешалки с куртками, полка */}
        <rect x={0} y={300} width={1080} height={14} fill="#4a4f4a" />
        {[80, 290, 820, 980].map((x, i) => <path key={i} d={`M${x} 314 l-60 70 C${x - 120} 700 ${x - 90} 1100 ${x - 70} 1240 L${x + 70} 1240 C${x + 90} 1100 ${x + 120} 700 ${x + 60} 384 Z`} fill={i % 2 ? "#2c322c" : "#353b35"} />)}
        <rect x={0} y={1560} width={1080} height={360} fill="#2a2e2a" />
        <ValeraBlack id={id} x={560} y={2260} s={1.15} t={t} lean={2} talk={mouth} smile={0.7} look={0.1} lookY={0.2}
          R={{ w: [40, -1262], item: <Kiriki s={1.3} label="с хреном" /> }} L={{ w: [-118, -470] }} />
      </svg>
    </AbsoluteFill>
    <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
      <defs>
        <radialGradient id="camVig" cx="50%" cy="45%" r="75%"><stop offset="55%" stopColor="#000" stopOpacity={0} /><stop offset="100%" stopColor="#000" stopOpacity={0.8} /></radialGradient>
      </defs>
      {Array.from({ length: 96 }, (_, i) => <rect key={i} y={i * 20 + ((t * 120) % 20)} width={1080} height={3} fill="#000" opacity={0.18} />)}
      <rect width={1080} height={1920} fill="url(#camVig)" />
      <path d="M60 260 v-70 h70 M1020 260 v-70 h-70 M60 1700 v70 h70 M1020 1700 v70 h-70" stroke="#c8ffc0" strokeWidth={6} fill="none" />
      {Math.floor(t * 2) % 2 === 0 && <circle cx={110} cy={330} r={18} fill="#ff2a2a" />}
      <text x={142} y={344} fontFamily="monospace" fontWeight={700} fontSize={44} fill="#e8ffe0">REC</text>
      <text x={1000} y={344} textAnchor="end" fontFamily="monospace" fontWeight={700} fontSize={40} fill="#e8ffe0">ШКАФ-CAM 01</text>
      <text x={110} y={1650} fontFamily="monospace" fontWeight={700} fontSize={36} fill="#e8ffe0">{`02:47:${String(13 + Math.floor(k)).padStart(2, "0")}  NIGHT`}</text>
      <rect width={1080} height={1920} fill="#fff" opacity={clamp(1 - k / 0.08) * 0.7} />
    </svg>
  </AbsoluteFill>
);

/** коробка «КИРИКИ» для флешбэка (в руке Валеры, между ладонью и пальцами) */
const Box = () => (
  <g transform="scale(1.5) translate(-20 -50)">
    <path d="M-60 -40 L60 -40 L60 60 L-60 60 Z" fill="#b98a4a" stroke="#16120e" strokeWidth={5} strokeLinejoin="round" />
    <path d="M-60 -40 L-40 -62 L80 -62 L60 -40 Z M60 -40 L80 -62 L80 38 L60 60 Z" fill="#9a6e34" stroke="#16120e" strokeWidth={5} strokeLinejoin="round" />
    <path d="M-60 -10 H60" stroke="#e0c890" strokeWidth={8} />
    <text x={0} y={34} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={22} fill="#7a1010">КИРИКИ</text>
  </g>
);

const DimaItem = ({ item }: { item?: string }) => {
  if (item === "phone") return <g transform="scale(-1 1)"><Phone /></g>;
  // Дима отзеркален (смотрит влево) — надписи на пачке и бутылке разворачиваем обратно
  if (item === "pack") return <g transform="scale(-1 1)"><Kiriki label="с хреном" /></g>;
  if (item === "bottle") return <g transform="scale(-0.55 0.55) translate(0 110)"><Gazyava x={0} y={0} /></g>;
  return null;
};
const NAME: Record<string, string> = { dima: "ДИМА", valera: "ВАЛЕРА", mama: "МАМА", tema: "ТЁМА", narrator: "" };

export const Shkaf2 = ({ audioOnly = false }: { audioOnly?: boolean }) => {
  const f = useCurrentFrame();
  const tRaw = f / FPS;
  const t = Math.min(tRaw, FREEZE); // финал — стоп-кадр
  const frozen = tRaw > FREEZE;
  const hall = t < HALL_END;
  const B = blendAt(t);
  const pc = PLAN[B.k], pp = PLAN[B.prev];
  const speaking = TL2.find((s) => t >= s.a && t <= s.b);
  const env = speaking ? envAt(speaking, t) : 0;
  const who = speaking?.who;
  const scene = SCENE[lineAt(t, 0.1)];

  // эмоция Димы (плавно), в подводке автора — усталость → закипание
  const eA = EMO[pp[3]], eB = EMO[pc[3]];
  const emo: Emo = { ...E0 };
  (Object.keys(E0) as (keyof Emo)[]).forEach((key) => { if (key !== "face") (emo[key] as number) = lerp(eA[key] as number, eB[key] as number, B.kk); });
  emo.face = B.kk > 0.5 ? eB.face : eA.face;
  if (B.k === 0) { const q = clamp(((t - at(0).a) / V[0].dur) * 1.1); emo.rage = 0.45 * clamp((q - 0.5) * 2); emo.aura = 0.3 * clamp((q - 0.6) * 2.5); }
  const dimaSp = who === "dima", valeraSp = who === "valera", temaSp = who === "tema";
  const mouthD = dimaSp ? clamp(env * 1.3) : 0;

  // позы (без колебаний рук)
  const dA = DP[pp[1]], dB = DP[pc[1]], vA = VP[pp[2]], vB = VP[pc[2]];
  const dR = lerp2(dA.R, dB.R, B.kk), dL = lerp2(dA.L, dB.L, B.kk);
  const dItem = B.kk > 0.5 ? dB.item : dA.item;
  const vR = lerp2(vA.R, vB.R, B.kk), vL = lerp2(vA.L, vB.L, B.kk);
  const vItem = B.kk > 0.5 ? vB.item : vA.item;

  // шкаф: распахивается перед «Здорово, мужики», Валера вылезает и разгибается
  const a10 = at(10).a;
  const flash = scene === 8 && t >= at(23).a - 0.3 && t < at(23).b + 0.02;
  const ward = flash ? 1 : ease(clamp((t - (a10 - 0.9)) / 0.35));
  const outK = ease(clamp((t - (a10 - 0.6)) / 1.1));
  const door = hall ? 0 : ease(clamp((t - (HALL_END - 0.05)) / 0.35));
  const hallDoor = ease(clamp(t / 0.22));

  // проекции
  let dx: number, dy: number, sD: number, walkA = 0, walkPh = 0;
  if (hall) {
    const H = dimaHall(t);
    sD = (hallProj.ppm(H.x, H.z) * 1.75) / 830;
    [dx, dy] = hallProj.proj(H.x, 0, H.z);
    walkA = H.walk; walkPh = H.d;
  } else {
    const P = dimaRoom(t);
    sD = (roomPpm(P.x, P.z) * 1.75) / 830;
    [dx, dy] = roomProj(P.x, 0, P.z);
    walkA = P.walk; walkPh = P.d;
  }
  const flipD = true; // Дима справа и смотрит влево (на шкаф/Валеру)
  const head: P2 = [dx - 6 * sD, dy - 690 * sD];
  // Валера
  const VPOS = flash ? valeraFlash(t) : { x: lerp(WARD.x, ROOM_V.x, outK), z: lerp(WARD.z, ROOM_V.z, outK), walk: 0, d: 0 };
  const sV = (roomPpm(VPOS.x, VPOS.z) * 2.4) / 1500;
  let [vx, vy] = roomProj(VPOS.x, 0, VPOS.z);
  if (!flash) vy += (1 - outK) * 0.75 * roomPpm(VPOS.x, VPOS.z);
  const lean = flash ? 4 : lerp(3, 6, outK);
  const vHead: P2 = [vx + Math.sin((lean * Math.PI) / 180) * 900 * sV, vy - 1380 * sV];
  const showV = !hall && (flash || t >= a10 - 0.9);
  // Тёма
  const sF = (roomPpm(ROOM_F.x, ROOM_F.z) * 1.8) / 830;
  const [fx, fy] = roomProj(ROOM_F.x, 0, ROOM_F.z);
  const fHead: P2 = [fx - 6 * sF, fy + (-690 + 150) * sF];
  const showF = !hall && !flash;
  const wardC = roomProj(-1.1, 1.5, -2.59) as P2;

  // ── камера: план на каждую реплику, медленный наезд внутри плана ──
  const def = pc[0];
  const cur = TL2[lineAt(t, 0.1)];
  const shotDef = PLAN[cur.i][0];
  let shot: Shot, t0: number;
  if (Array.isArray(shotDef)) { const split = cur.a + (cur.b - cur.a) * shotDef[1]; [shot, t0] = t < split ? [shotDef[0], cur.a - 0.1] : [shotDef[2], split]; }
  else { shot = shotDef; t0 = cur.a - 0.1; }
  if (!hall && t < at(1).a - 0.7 && B.k === 0) { shot = "track"; t0 = HALL_END; }
  if (B.k === 0 && t >= at(1).a - 0.7) { shot = "D"; t0 = at(1).a - 0.7; } // резко тормозит на ХРУСЬ
  if (def && frozen) shot = "D";
  const push = 1 + Math.min(t - t0, 4) * 0.025;
  let cx = 540, cy = 880, z = 1.12, hf = 0.42;
  const fit = (h: P2, zz: number, frac = 0.36) => { cx = h[0]; cy = h[1]; z = zz; hf = frac; };
  if (hall) { fit([head[0], head[1] - 40], 1.0 + 0.15 * clamp(t / HALL_END), 0.3); }
  else if (shot === "track") fit([head[0] - 60, head[1]], 1.15 + 0.15 * clamp((t - HALL_END) / 3), 0.34);
  else if (shot === "D") fit(head, 2.0, 0.36);
  else if (shot === "F") fit(fHead, 2.0, 0.36);
  else if (shot === "V") fit(vHead, 1.9, 0.33);
  else if (shot === "Vz") fit(vHead, lerp(1.5, 2.5, cubic(clamp((t - t0) / 0.35))), 0.34);
  else if (shot === "ward") fit(wardC, 1.8, 0.4);
  else if (shot === "out") fit([head[0] - 80, head[1]], lerp(2.2, 1.2, cubic(clamp((t - t0) / 0.3))), 0.3);
  const vw = 1080 / (z * push), vh = 1920 / (z * push);
  const view: View = [clamp(cx - vw / 2, 0, 1080 - vw), clamp(cy - (shot === "wide" || shot === "flash" ? vh * 0.42 : vh * hf), 0, 1920 - vh), vw, vh];
  const zs = 1080 / view[2];
  const toScreen = (p: P2): P2 => [(p[0] - view[0]) * zs, (p[1] - view[1]) * zs];

  // вибрация гнева ±2.5 px — только торс и голова Димы
  const jA = (emo.jit * 2.5) / (sD * zs);
  const jit: P2 = [Math.sin(f * 2.3) * jA, Math.cos(f * 3.1) * jA * 0.8];
  // шейк камеры только на «она шевелится»
  const s40 = at(40);
  const shake = t >= s40.a && t < s40.b + 0.2 ? 1 : 0;
  const camX = Math.sin(t * 47) * 12 * shake, camY = Math.cos(t * 53) * 9 * shake;

  // взгляды: на того, кто говорит / к кому обращаются
  const gz = (from: P2, to: P2 | null, fl: boolean): [number, number] => {
    if (!to) return [0, 0];
    const ax = to[0] - from[0], ay = to[1] - from[1], dd = Math.hypot(ax, ay) || 1;
    return [clamp((ax / dd) * (fl ? -1 : 1) * 1.2, -1, 1), clamp((ay / dd) * 1.2, -1, 1)];
  };
  const prevOther = (() => { for (let j = lineAt(t, 0); j >= 0; j--) if (TL2[j].who !== "dima" && TL2[j].who !== "narrator") return TL2[j].who; return null; })();
  const valeraPos = t >= a10 - 0.5 ? vHead : wardC;
  const dTarget: P2 | null = t < at(1).a - 0.7 ? null : temaSp ? fHead : valeraSp ? valeraPos : prevOther === "tema" ? fHead : prevOther === "valera" ? valeraPos : wardC;
  const fTarget: P2 = valeraSp ? valeraPos : head;
  const vTarget: P2 = temaSp ? fHead : head;
  const dGaze = gz(head, dTarget, flipD), fGaze = gz(fHead, fTarget, true), vGaze = gz(vHead, vTarget, false);

  // вставки
  const s1 = at(1), s35 = at(35);
  const cam1 = t >= s1.a - 0.12 && t < s1.b + 0.08;
  const cam2 = t >= s35.a - 0.3 && t < s35.a + 0.3;
  const callOn = t >= at(28).a - 0.4 && t <= at(34).b + 0.15;
  // тёмная виньетка перед «Нет. Я остаюсь» и сброс в тишину
  const s45 = at(45);
  const darkV = t >= s45.a - 1.0 && t < s45.a ? cubic(clamp((t - (s45.a - 1.0)) / 0.5)) : 0;
  const redV = Math.max(emo.blood * (dimaSp ? 0.8 : 0.45), t >= s40.a && t < s40.b + 0.3 ? 0.9 : 0);

  const dimaLight = 1;
  const nameXY = (): [string, P2] | null => {
    if (!speaking || who === "narrator") return null;
    if (cam1 || cam2 || callOn || flash) return [NAME[who!], [540, 1262]];
    const h = who === "dima" ? [head[0], head[1] - 150 * sD] : who === "valera" ? [vHead[0], vHead[1] - 170 * sV] : who === "tema" ? [fHead[0], fHead[1] - 150 * sF] : null;
    if (!h) return null;
    const p = toScreen(h as P2);
    if (p[0] < -40 || p[0] > 1120) return [NAME[who!], [540, 1262]];
    return [NAME[who!], [p[0], p[1] - 45]];
  };
  const tag = nameXY();
  const chunk = (() => {
    if (!speaking) return null;
    const cs = CHUNKS[speaking.i];
    let c = cs[0];
    for (const x of cs) if (t >= x.a) c = x;
    return c;
  })();
  const crunchK = (t - (s1.a - 0.55)) / 0.9;
  const crumbs = dimaSp && (speaking!.i === 38 || speaking!.i === 39);
  const voteK = tRaw - FREEZE;

  return (
    <AbsoluteFill style={{ background: "#080806", overflow: "hidden" }}>
      {!audioOnly && (<>
      <AbsoluteFill style={{ transform: `translate(${camX}px, ${camY}px)`, filter: flash ? "grayscale(1) contrast(1.15) sepia(0.15)" : undefined }}>
        {hall ? <Hall3D door={hallDoor} view={view} /> : <Room3D light={1} view={view} door={door} ward={ward} />}
        <AbsoluteFill>
          <svg viewBox={view.join(" ")} width={1080} height={1920} preserveAspectRatio="none">
            <RimDefs />
            <RimCold />
            <defs>
              <radialGradient id="auraG"><stop offset="0%" stopColor="#ff2a1a" stopOpacity={0.55} /><stop offset="100%" stopColor="#ff2a1a" stopOpacity={0} /></radialGradient>
              {showV && !flash && outK < 1 && (
                <clipPath id="wardClip2">
                  {(() => {
                    const [x0, y0] = roomProj(-1.444, 2.08, -2.59);
                    const [x1, y1] = roomProj(-0.756, 0.0, -2.59);
                    return <rect x={x0} y={y0} width={(x1 - x0) * ward + outK * 900} height={y1 - y0 + outK * 300} />;
                  })()}
                </clipPath>
              )}
            </defs>
            {showF && (
              <DimaFlat x={fx} y={fy} s={sF} t={t + 1.7} flip sit={1} R={{ w: temaSp ? lerp2([102, -306], [130, -390], clamp(env * 2)) : [102, -306] }} L={{ w: [-102, -306] }}
                mouth={temaSp ? clamp(env * 1.2) : 0} look={fGaze[0]} lookY={fGaze[1]} pal={TEMA_PAL} round={1} iris="#3d8fe0" messy={1} droop={0.32}
                face={!temaSp && scene >= 6 ? "smirk" : undefined} />
            )}
            {showV && (
              <g clipPath={!flash && outK < 1 ? "url(#wardClip2)" : undefined}>
                <ValeraBlack id="v2" x={vx} y={vy} s={sV} t={t} lean={lean} talk={valeraSp ? clamp(env * 1.15) : 0} look={vGaze[0]} lookY={vGaze[1]}
                  squint={[17, 22, 44, 45, 46].includes(cur.i) ? 0.35 : t % 3.1 < 0.09 ? 1 : 0} smile={[17, 22, 44, 45, 46].includes(cur.i) ? 0 : 0.6}
                  walk={flash ? VPOS.walk * 0.8 : 0} phase={VPOS.d}
                  R={{ w: vR, item: vItem === "pack" ? <Kiriki s={1.3} label="с хреном" /> : vItem === "box" ? <Box /> : undefined }} L={{ w: vL }} />
              </g>
            )}
            {!flash && (
              <g style={{ filter: emo.aura > 0.05 ? `drop-shadow(0 0 ${3 + emo.aura * 5}px rgba(255,59,48,${0.5 + emo.aura * 0.5}))` : undefined }}>
                {emo.aura > 0.6 && <ellipse cx={dx} cy={dy - 430 * sD} rx={330 * sD} ry={520 * sD} fill="url(#auraG)" opacity={(emo.aura - 0.6) * 2.5} />}
                <DimaFlat x={dx} y={dy + (walkA ? -Math.abs(Math.sin(walkPh)) * 10 * sD : 0)} s={sD} t={t} walk={walkA} phase={walkPh} flip={flipD}
                  R={{ w: dR, item: <DimaItem item={dItem} /> }} L={{ w: dL }} mouth={mouthD} rage={emo.rage} fear={emo.fear} look={dGaze[0]} lookY={dGaze[1]}
                  tired={emo.tired} droop={emo.tired * 0.15} bloodshot={emo.blood} white={emo.white} face={emo.face} jit={jit} />
              </g>
            )}
            {crumbs && Array.from({ length: 10 }, (_, i) => {
              const ph = (t * 1.8 + i * 0.29) % 1;
              return <rect key={i} x={head[0] - (40 + ph * 160 + i * 6) * sD} y={head[1] + (60 + ph * ph * 260 - i * 4) * sD} width={7} height={6} rx={1.5} fill="#d8a02a" stroke="#16120e" strokeWidth={1.5} opacity={1 - ph} />;
            })}
            <Shock x={wardC[0]} y={wardC[1]} k={crunchK} />
          </svg>
        </AbsoluteFill>
      </AbsoluteFill>
      {flash && (
        <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
          <rect x={14} y={14} width={1052} height={1892} fill="none" stroke="#f4f1e6" strokeWidth={22} />
          <rect x={340} y={250} width={400} height={78} rx={8} fill="#f4f1e6" />
          <text x={540} y={306} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={50} fill="#16120e">ФЛЕШБЭК</text>
          <rect width={1080} height={1920} fill="#fff" opacity={clamp(1 - (t - (at(23).a - 0.3)) / 0.15) * 0.8} />
        </svg>
      )}
      {cam1 && <ShkafCam t={t} k={t - (s1.a - 0.12)} mouth={valeraSp ? clamp(env * 1.15) : 0} id="cam1" />}
      {cam2 && <ShkafCam t={t} k={t - (s35.a - 0.3)} mouth={valeraSp ? clamp(env * 1.15) : 0} id="cam2" />}
      {callOn && (
        <AbsoluteFill style={{ background: "#000" }}>
          <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
            <g transform={`translate(540 960) scale(${1 + Math.min(t - (at(28).a - 0.4), 4) * 0.015}) translate(-540 -960)`}>
              <MamaCallScreen t={t} k={t - (at(28).a - 0.4) + 1} mouth={who === "mama" ? clamp(env * 1.2) : 0} surprise={Math.exp(-Math.pow((t - (at(31).a + 0.25)) / 0.45, 2))}
                smile={t >= at(31).a ? 1 : 0.7} valera={t >= at(29).a - 0.2 ? 1 : 0} dimaRage={0} />
            </g>
          </svg>
        </AbsoluteFill>
      )}
      {!cam1 && !cam2 && !callOn && <Film />}
      <AbsoluteFill>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          <defs>
            <radialGradient id="redVig" cx="50%" cy="45%" r="72%"><stop offset="50%" stopColor="#ff1a0a" stopOpacity={0} /><stop offset="100%" stopColor="#c00000" stopOpacity={0.75} /></radialGradient>
            <radialGradient id="darkVig" cx="50%" cy="42%" r="70%"><stop offset="25%" stopColor="#000" stopOpacity={0} /><stop offset="100%" stopColor="#000" stopOpacity={0.96} /></radialGradient>
          </defs>
          {redV > 0 && !callOn && <rect width={1080} height={1920} fill="url(#redVig)" opacity={redV} />}
          {darkV > 0 && <rect width={1080} height={1920} fill="url(#darkVig)" opacity={darkV} />}
          <Sfx text="БАМ!" x={540} y={560} k={t / 0.7} c="#ff7a5a" size={120} />
          <Sfx text="ХРУСЬ!" x={300} y={620} k={crunchK} rot={-10} size={120} />
          <Sfx text="СКРИИИП" x={330} y={520} k={(t - (a10 - 0.9)) / 0.7} c="#e8d8b8" rot={-6} />
          {!frozen && tag && tag[0] && <NameTag name={tag[0]} x={tag[1][0]} y={tag[1][1]} />}
          {!frozen && chunk && <Sub c={chunk} k={t - chunk.a} />}
          <RageMeter t={t} y={callOn ? 270 : 150} />
          <rect width={1080} height={1920} fill="#000" opacity={clamp(1 - Math.abs(t - HALL_END) / 0.1)} />
          {frozen && (() => {
            const pop = voteK < 0.25 ? lerp(0.6, 1.06, voteK / 0.25) : lerp(1.06, 1, clamp((voteK - 0.25) / 0.15));
            return (
              <g transform={`translate(540 1250) scale(${pop})`}>
                <rect x={-470} y={-210} width={940} height={420} rx={28} fill="#0c0b09" opacity={0.9} stroke="#FFD60A" strokeWidth={8} />
                <text y={-120} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={60} fill="#FFD60A">ЧТО ДЕЛАТЬ С ВАЛЕРОЙ?</text>
                {[["1", "Сдать ему антресоли"], ["2", "Отправить в ночной за кириками"]].map(([n, s], i) => (
                  <g key={n} transform={`translate(0 ${-10 + i * 120})`} opacity={clamp((voteK - 0.2 - i * 0.2) / 0.2)}>
                    <rect x={-430} y={-48} width={860} height={96} rx={18} fill="#1f1c16" stroke="#f4f1e6" strokeWidth={4} />
                    <rect x={-418} y={-36} width={72} height={72} rx={12} fill={i ? "#00F5D4" : "#FF3B30"} />
                    <text x={-382} y={14} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={48} fill="#16120e">{n}</text>
                    <text x={-320} y={13} fontFamily={MONT} fontWeight={900} fontSize={37} fill="#f4f1e6">{s}</text>
                  </g>
                ))}
              </g>
            );
          })()}
        </svg>
      </AbsoluteFill>
      </>)}

      {/* звук */}
      <Sequence durationInFrames={Math.round(s45.a * FPS)}><Audio src={staticFile("audio/shkaf/sfx_hum.mp3")} loop volume={0.2} /></Sequence>
      <Audio src={staticFile("audio/shkaf/sfx_hit.mp3")} volume={0.7} />
      <Sequence from={2}><Audio src={staticFile("audio/shkaf/sfx_door.mp3")} volume={0.5} /></Sequence>
      <Sequence from={Math.round((HALL_END - 0.05) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_creak.mp3")} volume={0.4} /></Sequence>
      <Sequence from={Math.round((s1.a - 0.55) * FPS)} durationInFrames={27}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} volume={0.95} /></Sequence>
      <Sequence from={Math.round(s1.a * FPS)} durationInFrames={Math.round(V[1].dur * FPS)}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} loop volume={0.3} /></Sequence>
      <Sequence from={Math.round((a10 - 0.9) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_creak.mp3")} volume={0.75} /></Sequence>
      <Sequence from={Math.round((at(23).a - 0.3) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_pop.mp3")} volume={0.6} /></Sequence>
      <Sequence from={Math.round((at(28).a - 0.6) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_call.mp3")} volume={0.55} /></Sequence>
      <Sequence from={Math.round((s35.a - 0.3) * FPS)} durationInFrames={20}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} volume={0.45} /></Sequence>
      <Sequence from={Math.round(at(38).a * FPS)} durationInFrames={Math.round((at(39).b - at(38).a) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} loop volume={0.32} /></Sequence>
      <Sequence from={Math.round(s40.a * FPS)}><Audio src={staticFile("audio/shkaf/sfx_hit.mp3")} volume={0.5} /></Sequence>
      <Sequence from={Math.round(FREEZE * FPS)}><Audio src={staticFile("audio/shkaf/sfx_pop.mp3")} volume={0.7} /></Sequence>
      {([["gas", at(5).a, 0.14], ["pipes", at(14).a, 0.16], ["dog", at(20).a, 0.12], ["neighbors", at(25).a, 0.1], ["kettle", at(37).a, 0.1], ["pipes", at(42).a, 0.12]] as [string, number, number][]).map(([k, tt, vol], i) => (
        <Sequence key={`amb${i}`} from={Math.round(tt * FPS)} durationInFrames={Math.max(1, Math.round((s45.a - tt) * FPS))}><Audio src={staticFile(`audio/shkaf/sfx_${k}.mp3`)} volume={vol} /></Sequence>
      ))}
      {TL2.map((s) => (
        <Sequence key={s.i} from={Math.max(0, Math.round(s.a * FPS))} durationInFrames={Math.ceil(V[s.i].dur * FPS) + 2}>
          <Audio src={staticFile(`audio/shkaf2/${V[s.i].id}.mp3`)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
