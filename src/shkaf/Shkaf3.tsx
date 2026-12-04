import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { MONT } from "../pelmeni/kit";
import { DimaFlat, RimCold, RimDefs, TEMA_PAL, ValeraBlack } from "./chars2";
import { Room3D, ppm as roomPpm, proj as roomProj, View } from "./Room3D";
import { Hall3D, hallProj } from "./Hall3D";
import { Kitchen3D, kitchenProj } from "./Kitchen3D";
import { Film, Gazyava, Kiriki, Phone } from "./ShkafTest";
import { MamaCallScreen } from "./MamaCall";
import VO from "../../public/audio/shkaf3/vo3.json";

/* «Сосед в шкафу» v3 — ~100 с, 12 сцен: прихожая (врыв вдвоём), кухня (холодильник, стол, шкаф-пенал), гостиная с ёлкой.
   Тайминг из vo3.json: стык 0.03 с, перебивания −0.06 с, смена плана каждые ~2.2 с. */
export const FPS = 30;
type Line = { id: string; who: string; dur: number; text: string; env: number[] };
const V = VO as Line[];
const N = V.length;
type P2 = [number, number];

/* ── таймлайн ── */
const HALL_END = 2.4;
const GAP: Record<number, number> = {
  0: 0.2, // дверь вылетает с 0-го кадра
  1: 0.75, // холодильник пуст → ХРУСЬ! → ШКАФ-CAM
  2: -0.06, 6: -0.06, 9: -0.06, 19: -0.06, // перебивания
  8: 0.75, // дверца пенала распахивается
  21: 0.25, // флешбэк
  24: 0.3, // выбегает в гостиную
  26: 0.45, // гудок видеозвонка
  32: 0.3, // обратно на кухню
  36: 0.02, 37: 0.02,
  40: 0.3, // гостиная, финал
  41: 1.0, // хоррор-виньетка перед ответом Валеры
};
type Seg = { i: number; who: string; a: number; b: number };
export const TL3: Seg[] = (() => {
  let t = 0;
  return V.map((l, i) => {
    t += GAP[i] ?? 0.03;
    const s = { i, who: l.who, a: t, b: t + l.dur };
    t = s.b;
    return s;
  });
})();
const at = (i: number) => TL3[i];
const FREEZE = TL3[N - 1].b + 0.15;
export const SHKAF3_FRAMES = Math.ceil((FREEZE + 3.0) * FPS);

/* ── сцены, локации, планы ── */
const SCENE = [1, 2, 2, 3, 3, 3, 3, 3, 4, 4, 4, 5, 5, 5, 5, 5, 6, 6, 6, 6, 6, 7, 7, 7, 8, 8, 9, 9, 9, 9, 9, 9, 10, 10, 10, 11, 11, 11, 11, 11, 12, 12, 12, 12];
type Loc = "hall" | "kitchen" | "living";
const locOf = (i: number, t: number): Loc => (i === 0 ? (t < HALL_END ? "hall" : "kitchen") : [8, 9, 12].includes(SCENE[i]) ? "living" : "kitchen");
type Shot = "track" | "cam" | "D" | "DD" | "F" | "V" | "Vz" | "ward" | "wide" | "out" | "flash" | "call" | "VR";
// [основной план | [план, доля, план], запасной план для чередования, поза Димы, поза Валеры, поза Тёмы, эмоция Димы]
type Plan = [Shot | [Shot, number, Shot], Shot, string, string, string, string];
const PLAN: Plan[] = [
  ["track", "track", "rest", "hang", "rest", "build"], // 0 автор
  ["cam", "D", "rest", "hang", "rest", "build"], // 1 Валера в пенале
  ["D", "wide", "slam", "hang", "rest", "fury"], // 2 кулаком по столу
  ["D", "F", "point", "hang", "cheek", "fury"], // 3
  ["F", "D", "fists", "hang", "cheek", "build"], // 4
  ["F", "D", "fists", "hang", "cheek", "build"], // 5
  ["D", "F", "point", "hang", "cheek", "fury"], // 6
  ["F", "D", "rest", "hang", "rest", "angry"], // 7
  [["ward", 0.35, "V"], "wide", "panic", "wave", "rest", "panic"], // 8 Валера выходит из пенала
  ["D", "V", "point", "hang", "rest", "fury"], // 9
  ["V", "D", "rest", "shrug", "rest", "panic"], // 10
  ["D", "V", "point", "hang", "rest", "fury"], // 11
  ["V", "F", "rest", "shrug", "rest", "angry"], // 12
  ["F", "D", "rest", "hang", "rest", "angry"], // 13
  ["D", "F", "fists", "hang", "rest", "fury"], // 14
  ["V", "wide", "rest", "wave", "rest", "angry"], // 15
  ["D", "V", "point", "hang", "rest", "fury"], // 16
  ["Vz", "Vz", "point", "hang", "rest", "angry"], // 17 наезд на Валеру
  ["F", "D", "rest", "hang", "rest", "angry"], // 18
  ["out", "D", "head", "hang", "rest", "fury"], // 19 отъезд, Дима за голову
  ["V", "D", "head", "shrug", "rest", "panic"], // 20
  ["flash", "flash", "rest", "carry", "rest", "angry"], // 21 ФЛЕШБЭК
  ["D", "F", "fists", "hang", "rest", "fury"], // 22
  ["F", "D", "rest", "hang", "rest", "angry"], // 23
  ["D", "wide", "phone", "hang", "rest", "fury"], // 24 гостиная, ёлка
  ["VR", "D", "phone", "wave", "rest", "angry"], // 25
  ["call", "call", "phone", "hang", "rest", "innocent"], ["call", "call", "phone", "hang", "rest", "innocent"], ["call", "call", "phone", "hang", "rest", "innocent"],
  ["call", "call", "phone", "hang", "rest", "innocent"], ["call", "call", "phone", "hang", "rest", "innocent"], ["call", "call", "phone", "hang", "rest", "innocent"], // 26–31
  ["V", "wide", "rest", "offer", "rest", "build"], // 32 «КИРИКИ с хреном» на стол
  ["F", "wide", "rest", "offer", "reach", "build"], // 33
  ["D", "wide", "shove", "offer", "rest", "fury"], // 34 отбивает руку Тёмы
  ["DD", "DD", "eat", "hang", "rest", "bliss"], // 35
  ["DD", "DD", "eat", "hang", "rest", "bliss"], // 36
  ["DD", "DD", "panic", "hang", "rest", "panic"], // 37 «она шевелится»
  ["V", "D", "panic", "hang", "rest", "panic"], // 38
  ["F", "D", "rest", "hang", "rest", "panic"], // 39
  ["D", "wide", "bottle", "hang", "rest", "fury"], // 40 гостиная, общий
  ["V", "wide", "bottle", "hang", "rest", "angry"], // 41
  ["F", "wide", "bottle", "hang", "rest", "angry"], // 42
  ["D", "wide", "panic", "hang", "rest", "panic"], // 43
];

type Pose = { R: P2; L: P2; item?: string };
const DP: Record<string, Pose> = {
  rest: { R: [104, -306], L: [-104, -306] },
  point: { R: [250, -600], L: [-104, -306] },
  fists: { R: [120, -640], L: [-140, -600] },
  slam: { R: [230, -350], L: [-104, -306] }, // кулак на столешнице
  shove: { R: [280, -500], L: [-104, -306] },
  panic: { R: [150, -780], L: [-150, -780] },
  head: { R: [96, -742], L: [-96, -742] },
  phone: { R: [120, -740], L: [-104, -306], item: "phone" },
  eat: { R: [150, -560], L: [-104, -306], item: "pack" },
  bottle: { R: [120, -420], L: [-104, -306], item: "bottle" },
};
const FPZ: Record<string, Pose> = {
  rest: { R: [102, -306], L: [-102, -306] },
  cheek: { R: [102, -306], L: [-26, -636] }, // подпирает щёку
  reach: { R: [300, -430], L: [-102, -306] }, // тянется к пачке
};
// руки Валеры — всегда ниже плеч (плечо ≈ −1110)
const VP: Record<string, Pose> = {
  hang: { R: [118, -470], L: [-118, -470] },
  shrug: { R: [260, -760], L: [-260, -760] },
  wave: { R: [320, -980], L: [-118, -470] },
  offer: { R: [400, -720], L: [-118, -470], item: "pack" },
  carry: { R: [230, -820], L: [150, -800], item: "box" },
};
type Emo = { rage: number; tired: number; blood: number; white: number; fear: number; flush: number; lean: number; jit: number; face?: "grin" | "smile" | "bliss" };
const E0: Emo = { rage: 0, tired: 0, blood: 0, white: 0, fear: 0, flush: 0, lean: 0, jit: 0 };
const EMO: Record<string, Emo> = {
  build: { ...E0, rage: 0.4, tired: 0.3, flush: 0.25, lean: 3 },
  angry: { ...E0, rage: 0.75, flush: 0.5, lean: 5 },
  fury: { ...E0, rage: 1, blood: 0.6, flush: 1, lean: 11, jit: 0.8, face: "grin" }, // RealHumanFury
  panic: { ...E0, rage: 0.55, white: 1, fear: 1, jit: 0.6, lean: -4 },
  innocent: { ...E0, fear: 0.6, face: "smile" },
  bliss: { ...E0, face: "bliss" },
};

const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const ease = (k: number) => k * k * (3 - 2 * k);
const cubic = (k: number) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp2 = (a: P2, b: P2, k: number): P2 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const envAt = (s: Seg, t: number) => {
  if (t < s.a || t > s.b) return 0;
  const e = V[s.i].env;
  const k = (t - s.a) * FPS;
  const i0 = Math.floor(k);
  return lerp(e[Math.min(i0, e.length - 1)] ?? 0, e[Math.min(i0 + 1, e.length - 1)] ?? 0, k - i0);
};
const lineAt = (t: number, lead = 0.25) => {
  let k = 0;
  for (let j = 0; j < N; j++) if (TL3[j].a - lead <= t) k = j;
  return k;
};

/* ── пути (метры) ── */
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
const K_CHAIR = { x: -0.32, z: -1.38 };
const K_V = { x: 0.88, z: -1.5 }, K_VIN = { x: 1.0, z: -2.3 };
const L_F = { x: 0.62, z: -1.0 }, L_V = { x: -0.75, z: -1.95 }, L_PEEK = { x: -1.2, z: -1.1 };
const dimaHall = (t: number) => pathAt([[0.08, 0, -3.35], [HALL_END, -0.1, -0.9]], t, 13);
const temaHall = (t: number) => pathAt([[0.3, 0.32, -3.55], [HALL_END, 0.3, -1.4]], t, 12);
const dimaKitchen = (t: number) => pathAt([
  [HALL_END, 1.15, -0.6], [HALL_END + 0.9, -0.42, -1.95], [at(1).a - 0.4, -0.42, -1.95], [at(2).a + 0.1, 0.3, -1.2],
  [at(8).a - 0.3, 0.3, -1.2], [at(8).a + 0.25, -0.08, -1.05], // отшатывается к плите
], t, 13);
const temaKitchen = (t: number) => pathAt([[HALL_END + 0.35, 1.15, -0.6], [HALL_END + 1.5, K_CHAIR.x + 0.375, K_CHAIR.z]], t, 11);
const TEMA_SIT = HALL_END + 1.5;
const valeraFlash = (t: number) => pathAt([[at(21).a - 0.15, 0.62, -1.45], [at(21).b - 0.2, 1.0, -2.15]], t, 4.5);
const dimaLiving = (t: number) => pathAt([[at(24).a - 0.3, -1.25, 0.4], [at(24).a + 0.5, 0.02, -0.9]], t, 13);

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
const Shock = ({ x, y, k }: { x: number; y: number; k: number }) => {
  if (k < 0 || k > 1) return null;
  return <g>{[0, 0.18, 0.36].map((d, i) => { const q = clamp((k - d) / 0.6); return q > 0 && q < 1 ? <circle key={i} cx={x} cy={y} r={40 + q * 420} fill="none" stroke="#ffe08a" strokeWidth={16 * (1 - q)} opacity={1 - q} /> : null; })}</g>;
};
const MAT = /(сук|бля|хуй|хуя|пизд|ебал|ёб|ебуч|заеб|въёб|жмур|матер)/i;
const FOOD = /(кирик|хрен|пачк|коробк|пив|просрочк|бекон|крупа|крупах)/i;
const KEY = /(валер|шкаф|парол|вай|мам|жэк|антресол|роутер|коммуналк|подъезд|тём|двенадцат|скелет|гирлянд|ёлк|дверь|кухн|сантехник|духовк|пульс)/i;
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
  return groups.map((g) => { const c = { a: TL3[i].a + (V[i].dur * acc) / tot, words: g }; acc += g.join(" ").length; return c; });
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
const NERVE: [number, number][] = [[0.4, 45], [at(2).a, 65], [at(3).a, 75], [at(6).a, 85], [at(9).a, 90], [at(16).a, 95], [at(24).a, 100]];
const nerveAt = (t: number) => {
  let v = 40;
  for (const [tt, val] of NERVE) if (t >= tt) v = lerp(v, val, cubic(clamp((t - tt) / 0.4)));
  return v;
};
const RageMeter = ({ t, y = 150 }: { t: number; y?: number }) => {
  const v = nerveAt(t);
  const over = v >= 99.5;
  const tOver = t - at(24).a;
  const blink = over && Math.floor(t * 4) % 2 === 0;
  const W = 330;
  const jx = over && tOver < 0.6 ? Math.sin(t * 90) * 6 : 0;
  return (
    <g transform={`translate(${36 + jx} ${y})`} opacity={clamp((t - 0.3) / 0.3)}>
      <rect width={430} height={104} rx={16} fill="#0c0b09" opacity={0.72} stroke={over ? "#FF3B30" : "#3a352a"} strokeWidth={4} />
      <text x={22} y={38} fontFamily={MONT} fontWeight={900} fontSize={27} fill="#f4f1e6">НЕРВЫ ДИМЫ</text>
      <text x={408} y={38} textAnchor="end" fontFamily={MONT} fontWeight={900} fontSize={27} fill={v > 85 ? "#FF3B30" : v > 60 ? "#FFD60A" : "#9be08a"}>{Math.round(v)}%</text>
      <defs>
        <linearGradient id="nerveG3" x1="0" x2="1"><stop offset="0" stopColor="#5fd35a" /><stop offset="0.55" stopColor="#FFD60A" /><stop offset="1" stopColor="#FF3B30" /></linearGradient>
        <clipPath id="nerveC3"><rect x={22} y={56} width={(W * v) / 100} height={30} rx={8} /></clipPath>
      </defs>
      <rect x={22} y={56} width={W} height={30} rx={8} fill="#2a2620" />
      <rect x={22} y={56} width={W} height={30} rx={8} fill="url(#nerveG3)" clipPath="url(#nerveC3)" />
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
const ShkafCam = ({ t, k, mouth }: { t: number; k: number; mouth: number }) => (
  <AbsoluteFill>
    <AbsoluteFill style={{ filter: "grayscale(1) sepia(1) hue-rotate(58deg) saturate(3.4) brightness(1.15) contrast(1.15)" }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <RimDefs />
        <RimCold />
        <rect width={1080} height={1920} fill="#1b1f1b" />
        {/* внутри пенала: полки с банками круп и сковородки */}
        {[420, 900, 1380].map((y) => <rect key={y} x={0} y={y} width={1080} height={22} fill="#4a4f4a" />)}
        {[60, 190, 850, 980].map((x, i) => <rect key={i} x={x} y={300 + (i % 2) * 480} width={90} height={120} rx={14} fill="#3a403a" />)}
        <ellipse cx={170} cy={1360} rx={120} ry={30} fill="#2f352f" />
        <ValeraBlack id="cam3" x={560} y={2260} s={1.15} t={t} lean={2} talk={mouth} smile={0.7} look={0.1} lookY={0.2} pupil={2.4 + mouth * 1.5}
          R={{ w: [40, -1262], item: <Kiriki s={1.3} label="с беконом" /> }} L={{ w: [-118, -470] }} />
      </svg>
    </AbsoluteFill>
    <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
      <defs>
        <radialGradient id="camVig3" cx="50%" cy="45%" r="75%"><stop offset="55%" stopColor="#000" stopOpacity={0} /><stop offset="100%" stopColor="#000" stopOpacity={0.8} /></radialGradient>
      </defs>
      {Array.from({ length: 96 }, (_, i) => <rect key={i} y={i * 20 + ((t * 120) % 20)} width={1080} height={3} fill="#000" opacity={0.18} />)}
      <rect width={1080} height={1920} fill="url(#camVig3)" />
      <path d="M60 260 v-70 h70 M1020 260 v-70 h-70 M60 1700 v70 h70 M1020 1700 v70 h-70" stroke="#c8ffc0" strokeWidth={6} fill="none" />
      {Math.floor(t * 2) % 2 === 0 && <circle cx={110} cy={330} r={18} fill="#ff2a2a" />}
      <text x={142} y={344} fontFamily="monospace" fontWeight={700} fontSize={44} fill="#e8ffe0">REC</text>
      <text x={1000} y={344} textAnchor="end" fontFamily="monospace" fontWeight={700} fontSize={40} fill="#e8ffe0">ШКАФ-CAM 01</text>
      <text x={110} y={1650} fontFamily="monospace" fontWeight={700} fontSize={36} fill="#e8ffe0">{`02:47:${String(13 + Math.floor(k)).padStart(2, "0")}  NIGHT`}</text>
      <rect width={1080} height={1920} fill="#fff" opacity={clamp(1 - k / 0.08) * 0.7} />
    </svg>
  </AbsoluteFill>
);
const Box = () => (
  <g transform="scale(1.5) translate(-20 -50)">
    <path d="M-60 -40 L60 -40 L60 60 L-60 60 Z" fill="#b98a4a" stroke="#16120e" strokeWidth={5} strokeLinejoin="round" />
    <path d="M-60 -40 L-40 -62 L80 -62 L60 -40 Z M60 -40 L80 -62 L80 38 L60 60 Z" fill="#9a6e34" stroke="#16120e" strokeWidth={5} strokeLinejoin="round" />
    <path d="M-60 -10 H60" stroke="#e0c890" strokeWidth={8} />
    <text x={0} y={34} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={22} fill="#7a1010">КИРИКИ</text>
  </g>
);
const DimaItem = ({ item, flip }: { item?: string; flip: boolean }) => {
  const m = flip ? -1 : 1; // надписи не зеркалим
  if (item === "phone") return <g transform="scale(-1 1)"><Phone /></g>;
  if (item === "pack") return <g transform={`scale(${m} 1)`}><Kiriki label="с хреном" /></g>;
  if (item === "bottle") return <g transform={`scale(${0.55 * m} 0.55) translate(0 110)`}><Gazyava x={0} y={0} /></g>;
  return null;
};
const NAME: Record<string, string> = { dima: "ДИМА", valera: "ВАЛЕРА", mama: "МАМА", tema: "ТЁМА", narrator: "" };

export const Shkaf3 = ({ audioOnly = false }: { audioOnly?: boolean }) => {
  const f = useCurrentFrame();
  const tRaw = f / FPS;
  const t = Math.min(tRaw, FREEZE);
  const frozen = tRaw > FREEZE;
  const kCur = lineAt(t, 0.1);
  const loc = locOf(kCur, t);
  const hall = loc === "hall", kitchen = loc === "kitchen", living = loc === "living";
  const kB = lineAt(t);
  const kk = cubic(clamp((t - (TL3[kB].a - 0.25)) / 0.5)); // смена поз за 15 кадров
  const pc = PLAN[kB], pp = PLAN[Math.max(0, kB - 1)];
  const speaking = TL3.find((s) => t >= s.a && t <= s.b);
  const env = speaking ? envAt(speaking, t) : 0;
  const who = speaking?.who;
  const dimaSp = who === "dima", valeraSp = who === "valera", temaSp = who === "tema";
  const scene = SCENE[kCur];

  // эмоция Димы
  const eA = EMO[pp[5]], eB = EMO[pc[5]];
  const emo: Emo = { ...E0 };
  (Object.keys(E0) as (keyof Emo)[]).forEach((key) => { if (key !== "face") (emo[key] as number) = lerp(eA[key] as number, eB[key] as number, kk); });
  emo.face = kk > 0.5 ? eB.face : eA.face;
  if (emo.face === "grin" && dimaSp && env > 0.08) emo.face = undefined; // широкий крик вместо стиснутых зубов
  const mouthD = dimaSp ? clamp(env * 1.3) : 0;

  // позы
  const dA = DP[pp[2]], dB = DP[pc[2]], vA = VP[pp[3]], vB = VP[pc[3]], fA = FPZ[pp[4]], fB = FPZ[pc[4]];
  const dR = lerp2(dA.R, dB.R, kk), dL = lerp2(dA.L, dB.L, kk), dItem = kk > 0.5 ? dB.item : dA.item;
  const vR = lerp2(vA.R, vB.R, kk), vL = lerp2(vA.L, vB.L, kk), vItem = kk > 0.5 ? vB.item : vA.item;
  const fRp = lerp2(fA.R, fB.R, kk), fLp = lerp2(fA.L, fB.L, kk);

  // проекция текущей локации
  const P = hall ? hallProj : kitchen ? kitchenProj : { proj: roomProj, ppm: roomPpm };
  const flash = scene === 7 && t >= at(21).a - 0.25 && t < at(21).b + 0.02;
  const kitchenB = kitchen && kCur >= 32;

  // Дима
  const DPth = hall ? dimaHall(t) : kitchen ? (kitchenB ? { x: 0.3, z: -1.2, walk: 0, d: 0 } : dimaKitchen(t)) : dimaLiving(t);
  const sD = (P.ppm(DPth.x, DPth.z) * 1.75) / 830;
  const [dx, dy] = P.proj(DPth.x, 0, DPth.z);
  // Тёма
  let fx = 0, fy = 0, sF = 0, fSit = 0, fWalk = 0, fPh = 0, showF = false;
  if (hall) {
    const T = temaHall(t); sF = (P.ppm(T.x, T.z) * 1.8) / 830; [fx, fy] = P.proj(T.x, 0, T.z); fWalk = T.walk; fPh = T.d; showF = t > 0.25;
  } else if (kitchen) {
    const T = kitchenB || kCur > 0 ? { x: K_CHAIR.x + 0.375, z: K_CHAIR.z, walk: 0, d: 0 } : temaKitchen(t);
    fSit = kitchenB || kCur > 0 ? 1 : ease(clamp((t - TEMA_SIT) / 0.35));
    sF = (P.ppm(K_CHAIR.x, K_CHAIR.z) * 1.8) / 830;
    const [ffx, ffy] = P.proj(T.x, 0, T.z);
    const [hx] = P.proj(K_CHAIR.x, 0.32, K_CHAIR.z);
    fx = lerp(ffx, hx, fSit); fy = ffy; fWalk = T.walk; fPh = T.d; showF = !flash && t > HALL_END + 0.3;
  } else {
    showF = kCur >= 40;
    fSit = 1; sF = (P.ppm(L_F.x, L_F.z) * 1.8) / 830; [fx, fy] = P.proj(L_F.x, 0, L_F.z);
  }
  const fFlip = living; // на кухне Тёма смотрит вправо, на диване — влево
  const fHead: P2 = [fx + (fFlip ? -6 : 6) * sF, fy + (-690 + fSit * 150) * sF];
  // Валера
  const a8 = at(8).a;
  const pantry = kitchen ? (flash ? 1 : ease(clamp((t - (a8 - 0.85)) / 0.35))) : 0;
  const outK = ease(clamp((t - (a8 - 0.55)) / 1.1));
  let VPOS = { x: 0, z: 0, walk: 0, d: 0 };
  let showV = false, vFlip = false;
  if (kitchen) {
    VPOS = flash ? valeraFlash(t) : { x: lerp(K_VIN.x, K_V.x, outK), z: lerp(K_VIN.z, K_V.z, outK), walk: outK > 0 && outK < 1 ? 1 : 0, d: t * 5 };
    showV = flash || t >= a8 - 0.85; vFlip = true;
  } else if (living) {
    const peek = kCur === 25 || (kCur === 24 && t > at(25).a - 0.4);
    VPOS = kCur >= 40 ? { ...L_V, walk: 0, d: 0 } : { ...L_PEEK, walk: 0, d: 0 };
    showV = kCur >= 40 || peek; vFlip = false;
  }
  const sV = (P.ppm(VPOS.x, VPOS.z) * 2.4) / 1500;
  const [vx, vy] = showV ? P.proj(VPOS.x, 0, VPOS.z) : [-9999, 0];
  const vlean = 5;
  const vHead: P2 = [vx + (vFlip ? -1 : 1) * Math.sin((vlean * Math.PI) / 180) * 900 * sV, vy - 1380 * sV];
  const pantryC = kitchenProj.proj(1.0, 1.5, -2.03) as P2;

  // кому смотрим / куда повёрнут Дима
  const prevOther = (() => { for (let j = lineAt(t, 0); j >= 0; j--) if (TL3[j].who === "tema" || TL3[j].who === "valera") return TL3[j].who; return null; })();
  const vVisible = showV && (!kitchen || t >= a8 - 0.4);
  const valeraPt: P2 = vVisible ? vHead : kitchen ? pantryC : [dx - 400, dy - 600];
  const head0: P2 = [dx, dy - 690 * sD];
  const dTarget: P2 | null = hall || (kitchen && kCur === 0) ? null : temaSp ? fHead : valeraSp ? valeraPt : [6, 3, 4, 5].includes(kCur) ? fHead : prevOther === "tema" && kCur !== 2 ? fHead : valeraPt;
  const flipD = hall ? false : dTarget ? dTarget[0] < dx : living;
  const head: P2 = [dx + (flipD ? -6 : 6) * sD, dy - 690 * sD];

  // ── камера ──
  const curSeg = TL3[kCur];
  const def = PLAN[kCur][0], alt = PLAN[kCur][1];
  let shot: Shot, t0: number;
  if (Array.isArray(def)) { const split = curSeg.a + (curSeg.b - curSeg.a) * def[1]; [shot, t0] = t < split ? [def[0], curSeg.a - 0.1] : [def[2], split]; }
  else {
    // смена крупности каждые ~2.2 с: основной ↔ запасной план
    const n = Math.max(1, Math.round(V[kCur].dur / 2.2));
    const seg = clamp(Math.floor(((t - curSeg.a) / V[kCur].dur) * n), 0, n - 1);
    shot = seg % 2 ? alt : def; t0 = seg ? curSeg.a + (V[kCur].dur * seg) / n : curSeg.a - 0.1;
  }
  if (kCur === 0 && kitchen) { shot = "track"; t0 = HALL_END; }
  if (kCur === 1 && t < curSeg.a - 0.12) { shot = "D"; t0 = curSeg.a - 0.9; }
  if (frozen) shot = "D";
  if (!vVisible && (shot === "V" || shot === "Vz")) shot = "D";
  const push = 1 + Math.min(t - t0, 4) * 0.025;
  // punch-zoom 1.0 → 1.22 на ярости
  const furyLine = EMO[PLAN[kCur][5]] === EMO.fury && dimaSp;
  const punch = furyLine && t - t0 < 2.4 ? 1 + 0.22 * cubic(clamp((t - t0) / 0.15)) : 1;
  let cx = 540, cy = 880, z = 1.08, hf = 0.42;
  const fit = (h: P2, zz: number, frac = 0.36) => { cx = h[0]; cy = h[1]; z = zz; hf = frac; };
  if (hall) fit([head[0] + 60, head[1] - 40], 1.0 + 0.15 * clamp(t / HALL_END), 0.3);
  else if (shot === "track") fit([head[0] + 80, head[1]], 1.12 + 0.1 * clamp((t - HALL_END) / 2), 0.32);
  else if (shot === "D") fit(head, 1.9, 0.36);
  else if (shot === "DD") fit(head, 2.6, 0.38);
  else if (shot === "F") fit(fHead, 1.9, 0.36);
  else if (shot === "V") fit(vHead, 1.8, 0.33);
  else if (shot === "VR") fit([vHead[0] + 200, vHead[1]], 1.6, 0.33);
  else if (shot === "Vz") fit(vHead, lerp(1.5, 2.4, cubic(clamp((t - t0) / 0.35))), 0.34);
  else if (shot === "ward") fit(pantryC, 1.7, 0.4);
  else if (shot === "out") fit([head[0] - 60, head[1]], lerp(2.2, 1.2, cubic(clamp((t - t0) / 0.3))), 0.3);
  z *= push * punch;
  const vw = 1080 / z, vh = 1920 / z;
  const view: View = [clamp(cx - vw / 2, 0, 1080 - vw), clamp(cy - (shot === "wide" || shot === "flash" ? vh * 0.42 : vh * hf), 0, 1920 - vh), vw, vh];
  const zs = 1080 / view[2];
  const toScreen = (p: P2): P2 => [(p[0] - view[0]) * zs, (p[1] - view[1]) * zs];

  // взгляды (зрачки не уходят под веко)
  const gz = (from: P2, to: P2 | null, fl: boolean): [number, number] => {
    if (!to) return [0, 0];
    const ax = to[0] - from[0], ay = to[1] - from[1], dd = Math.hypot(ax, ay) || 1;
    return [clamp((ax / dd) * (fl ? -1 : 1) * 1.3, -1, 1), clamp((ay / dd) * 1.2, -0.3, 0.6)];
  };
  const fTarget: P2 = valeraSp && vVisible ? vHead : head;
  const vTarget: P2 = temaSp ? fHead : head;
  const dGaze = gz(head, dTarget, flipD), fGaze = gz(fHead, fTarget, fFlip), vGaze = gz(vHead, vTarget, vFlip);

  // вибрация гнева — торс и голова, ±2.5 px
  const jA = (emo.jit * 2.5) / (sD * zs);
  const jit: P2 = [Math.sin(f * 2.3) * jA, Math.cos(f * 3.1) * jA * 0.8];
  // тряска камеры: выбитая дверь ±10 px, «она шевелится»
  const s37 = at(37);
  const kick = Math.exp(-t * 5) * (t < 0.8 ? 1 : 0);
  const shake = Math.max(kick, t >= s37.a && t < s37.b + 0.2 ? 0.8 : 0);
  const camX = Math.sin(t * 61) * 10 * shake, camY = Math.cos(t * 53) * 10 * shake;
  // дверь в прихожей: вылетает с ноги, бьётся об стену и отскакивает
  const hallDoor = t < 0.14 ? t / 0.14 : 1 - 0.14 * Math.exp(-(t - 0.14) * 6) * Math.abs(Math.cos((t - 0.14) * 14));
  const fridge = kitchen && !kitchenB ? ease(clamp((t - (HALL_END + 0.85)) / 0.3)) * (1 - ease(clamp((t - (a8 - 1.4)) / 0.4))) : 0;

  const s1 = at(1);
  const cam1 = t >= s1.a - 0.12 && t < s1.a + 1.2;
  const callOn = t >= at(26).a - 0.4 && t <= at(31).b + 0.15;
  const s41 = at(41);
  const darkV = t >= s41.a - 1.0 && t < s41.a ? cubic(clamp((t - (s41.a - 1.0)) / 0.5)) : 0;
  const redV = Math.max(emo.blood * (dimaSp ? 0.6 : 0.3), t >= s37.a && t < s37.b + 0.3 ? 0.85 : 0);
  const crunchK = (t - (s1.a - 0.5)) / 0.9;
  const crumbs = dimaSp && (speaking!.i === 35 || speaking!.i === 36);
  const voteK = tRaw - FREEZE;

  const tag = (() => {
    if (!speaking || who === "narrator") return null;
    if (cam1 || callOn || flash) return { name: NAME[who!], p: [540, 1262] as P2 };
    const h = who === "dima" ? [head[0], head[1] - 150 * sD] : who === "valera" ? [vHead[0], vHead[1] - 170 * sV] : who === "tema" ? [fHead[0], fHead[1] - 150 * sF] : null;
    if (!h || (who === "valera" && !vVisible)) return { name: NAME[who!], p: [540, 1262] as P2 };
    const p = toScreen(h as P2);
    if (p[0] < -40 || p[0] > 1120 || p[1] < 60) return { name: NAME[who!], p: [540, 1262] as P2 };
    return { name: NAME[who!], p: [p[0], p[1] - 45] as P2 };
  })();
  const chunk = (() => {
    if (!speaking) return null;
    let c = CHUNKS[speaking.i][0];
    for (const x of CHUNKS[speaking.i]) if (t >= x.a) c = x;
    return c;
  })();
  const vPupil = 2.0 + (valeraSp ? env * 1.8 : 0) + 0.5 * Math.sin(t * 2.2);
  const doorK = hallProj.proj(0.45, 1.1, -3.0) as P2;

  return (
    <AbsoluteFill style={{ background: "#080806", overflow: "hidden" }}>
      {!audioOnly && (<>
      <AbsoluteFill style={{ transform: `translate(${camX}px, ${camY}px)`, filter: flash ? "grayscale(1) contrast(1.15) sepia(0.15)" : undefined }}>
        {hall ? <Hall3D door={hallDoor} view={view} /> : kitchen ? <Kitchen3D light={1} view={view} v3 fridge={fridge} pantry={pantry} /> : <Room3D light={1} view={view} door={0} ward={0} tree={t} />}
        <AbsoluteFill>
          <svg viewBox={view.join(" ")} width={1080} height={1920} preserveAspectRatio="none">
            <RimDefs />
            <RimCold />
            <defs>
              {kitchen && !flash && outK < 1 && (
                <clipPath id="pantryClip">
                  {(() => {
                    const [x0, y0] = kitchenProj.proj(0.72, 2.42, -2.03);
                    const [x1, y1] = kitchenProj.proj(1.28, 0.0, -2.03);
                    return <rect x={x0 - outK * 900} y={y0} width={(x1 - x0) * pantry + outK * 1800} height={y1 - y0 + outK * 400} />;
                  })()}
                </clipPath>
              )}
            </defs>
            {showF && (
              <DimaFlat x={fx} y={fy + (fWalk ? -Math.abs(Math.sin(fPh)) * 9 * sF : 0)} s={sF} t={t + 1.7} flip={fFlip} sit={fSit} walk={fWalk * 0.9} phase={fPh}
                R={{ w: temaSp && pc[4] === "rest" ? lerp2(fRp, [130, -390], clamp(env * 2)) : fRp }} L={{ w: fLp }}
                mouth={temaSp ? clamp(env * 1.2) : 0} look={fGaze[0]} lookY={fGaze[1]} pal={TEMA_PAL} round={1} iris="#3B5249" messy={1} lidBase={0.35} noRim
                face={!temaSp && scene >= 5 && scene !== 11 ? "smirk" : undefined} />
            )}
            {showV && (
              <g clipPath={kitchen && !flash && outK < 1 ? "url(#pantryClip)" : undefined}>
                <ValeraBlack id="v3" x={vx} y={vy} s={sV} t={t} flip={vFlip} lean={vlean} talk={valeraSp ? clamp(env * 1.15) : 0} look={vGaze[0]} lookY={vGaze[1]}
                  squint={kCur === 41 ? 0.35 : t % 3.1 < 0.09 ? 1 : 0} smile={kCur === 41 ? 0 : 0.6} pupil={vPupil}
                  walk={flash ? VPOS.walk * 0.8 : VPOS.walk * 0.6} phase={VPOS.d}
                  R={{ w: vR, item: vItem === "pack" ? <g transform={vFlip ? "scale(-1 1)" : undefined}><Kiriki s={1.3} label="с хреном" /></g> : vItem === "box" ? <g transform={vFlip ? "scale(-1 1)" : undefined}><Box /></g> : undefined }} L={{ w: vL }} />
              </g>
            )}
            {!flash && (
              <DimaFlat x={dx} y={dy + (DPth.walk ? -Math.abs(Math.sin(DPth.d)) * 10 * sD : 0)} s={sD} t={t} walk={DPth.walk} phase={DPth.d} flip={flipD}
                R={{ w: dR, item: <DimaItem item={dItem} flip={flipD} /> }} L={{ w: dL }} mouth={mouthD} rage={emo.rage} fear={emo.fear} look={dGaze[0]} lookY={dGaze[1]}
                iris="#4A3525" lidBase={0.28} noRim tired={emo.tired} bloodshot={emo.blood} white={emo.white} face={emo.face} jit={jit} lean={emo.lean} flush={emo.flush} />
            )}
            {crumbs && Array.from({ length: 10 }, (_, i) => {
              const ph = (t * 1.8 + i * 0.29) % 1;
              return <rect key={i} x={head[0] + (flipD ? -1 : 1) * (40 + ph * 160 + i * 6) * sD} y={head[1] + (60 + ph * ph * 260 - i * 4) * sD} width={7} height={6} rx={1.5} fill="#d8a02a" stroke="#16120e" strokeWidth={1.5} opacity={1 - ph} />;
            })}
            {hall && t < 0.9 && Array.from({ length: 14 }, (_, i) => {
              // щепки от косяка
              const q = clamp(t / 0.9), a = i * 0.45 - 1.2;
              return <rect key={i} x={doorK[0] + Math.cos(a) * q * (120 + i * 18)} y={doorK[1] + Math.sin(a) * q * 90 + q * q * 260} width={14} height={4} fill="#6b4426" stroke="#16120e" strokeWidth={1.5} opacity={1 - q} transform={`rotate(${i * 50 + t * 600} ${doorK[0]} ${doorK[1]})`} />;
            })}
            {kitchen && <Shock x={pantryC[0]} y={pantryC[1]} k={crunchK} />}
          </svg>
        </AbsoluteFill>
      </AbsoluteFill>
      {flash && (
        <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
          <rect x={14} y={14} width={1052} height={1892} fill="none" stroke="#f4f1e6" strokeWidth={22} />
          <rect x={340} y={250} width={400} height={78} rx={8} fill="#f4f1e6" />
          <text x={540} y={306} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={50} fill="#16120e">ФЛЕШБЭК</text>
          <rect width={1080} height={1920} fill="#fff" opacity={clamp(1 - (t - (at(21).a - 0.25)) / 0.15) * 0.8} />
        </svg>
      )}
      {cam1 && <ShkafCam t={t} k={t - (s1.a - 0.12)} mouth={valeraSp ? clamp(env * 1.15) : 0} />}
      {callOn && (
        <AbsoluteFill style={{ background: "#000" }}>
          <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
            <g transform={`translate(540 960) scale(${1 + Math.min(t - (at(26).a - 0.4), 4) * 0.015}) translate(-540 -960)`}>
              <MamaCallScreen t={t} k={t - (at(26).a - 0.4) + 1} mouth={who === "mama" ? clamp(env * 1.2) : 0} surprise={Math.exp(-Math.pow((t - (at(28).a + 0.25)) / 0.45, 2))}
                smile={t >= at(28).a ? 1 : 0.7} valera={t >= at(27).a - 0.2 ? 1 : 0} dimaRage={dimaSp ? 0.9 : 0} tree={1} vTalk={valeraSp ? clamp(env * 1.15) : 0} dimaSmile={!dimaSp} />
            </g>
          </svg>
        </AbsoluteFill>
      )}
      {!cam1 && !callOn && <Film />}
      <AbsoluteFill>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          <defs>
            <radialGradient id="redVig3" cx="50%" cy="45%" r="72%"><stop offset="50%" stopColor="#ff1a0a" stopOpacity={0} /><stop offset="100%" stopColor="#c00000" stopOpacity={0.75} /></radialGradient>
            <radialGradient id="darkVig3" cx="50%" cy="42%" r="70%"><stop offset="25%" stopColor="#000" stopOpacity={0} /><stop offset="100%" stopColor="#000" stopOpacity={0.96} /></radialGradient>
          </defs>
          {redV > 0 && !callOn && <rect width={1080} height={1920} fill="url(#redVig3)" opacity={redV} />}
          {darkV > 0 && <rect width={1080} height={1920} fill="url(#darkVig3)" opacity={darkV} />}
          <Sfx text="БАБАХ!" x={540} y={560} k={t / 0.8} c="#ff7a5a" size={130} />
          <Sfx text="ХРУСЬ!" x={760} y={620} k={crunchK} rot={8} size={120} />
          <Sfx text="СКРИИИП" x={720} y={520} k={(t - (a8 - 0.85)) / 0.7} c="#e8d8b8" rot={6} />
          <Sfx text="БАМ!" x={600} y={760} k={(t - (at(2).a + 0.25)) / 0.6} c="#ff7a5a" />
          {!frozen && tag && tag.name && <NameTag name={tag.name} x={tag.p[0]} y={tag.p[1]} />}
          {!frozen && chunk && <Sub c={chunk} k={t - chunk.a} />}
          <RageMeter t={t} y={callOn ? 270 : 150} />
          <rect width={1080} height={1920} fill="#000" opacity={Math.max(clamp(1 - Math.abs(t - HALL_END) / 0.08), clamp(1 - Math.abs(t - (at(24).a - 0.3)) / 0.08), clamp(1 - Math.abs(t - (at(32).a - 0.3)) / 0.08), clamp(1 - Math.abs(t - (at(40).a - 0.3)) / 0.08))} />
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
      <Sequence durationInFrames={Math.round(s41.a * FPS)}><Audio src={staticFile("audio/shkaf/sfx_hum.mp3")} loop volume={0.18} /></Sequence>
      <Audio src={staticFile("audio/shkaf3/sfx_kick.mp3")} volume={1} />
      <Audio src={staticFile("audio/shkaf3/sfx_sub.mp3")} volume={0.9} />
      <Audio src={staticFile("audio/shkaf/sfx_hit.mp3")} volume={0.6} />
      <Sequence from={Math.round((HALL_END + 0.8) * FPS)}><Audio src={staticFile("audio/shkaf3/sfx_fridge.mp3")} volume={0.7} /></Sequence>
      <Sequence from={Math.round((s1.a - 0.5) * FPS)} durationInFrames={27}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} volume={0.95} /></Sequence>
      <Sequence from={Math.round(s1.a * FPS)} durationInFrames={Math.round(V[1].dur * FPS)}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} loop volume={0.28} /></Sequence>
      <Sequence from={Math.round((at(2).a + 0.25) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_hit.mp3")} volume={0.75} /></Sequence>
      <Sequence from={Math.round((a8 - 0.85) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_creak.mp3")} volume={0.75} /></Sequence>
      <Sequence from={Math.round((at(21).a - 0.25) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_pop.mp3")} volume={0.6} /></Sequence>
      <Sequence from={Math.round((at(26).a - 0.55) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_call.mp3")} volume={0.55} /></Sequence>
      <Sequence from={Math.round(at(35).a * FPS)} durationInFrames={Math.round((at(36).b - at(35).a) * FPS)}><Audio src={staticFile("audio/shkaf/sfx_crunch.mp3")} loop volume={0.3} /></Sequence>
      <Sequence from={Math.round(s37.a * FPS)}><Audio src={staticFile("audio/shkaf/sfx_hit.mp3")} volume={0.5} /></Sequence>
      <Sequence from={Math.round(FREEZE * FPS)}><Audio src={staticFile("audio/shkaf/sfx_pop.mp3")} volume={0.7} /></Sequence>
      {([["gas", at(3).a, 0.12], ["kettle", at(12).a, 0.1], ["pipes", at(18).a, 0.12], ["neighbors", at(25).a, 0.1], ["gas", at(33).a, 0.12], ["dog", at(40).a, 0.1]] as [string, number, number][]).map(([k, tt, vol], i) => (
        <Sequence key={`amb${i}`} from={Math.round(tt * FPS)} durationInFrames={Math.max(1, Math.round((s41.a - tt) * FPS))}><Audio src={staticFile(`audio/shkaf/sfx_${k}.mp3`)} volume={vol} /></Sequence>
      ))}
      {TL3.map((s) => (
        <Sequence key={s.i} from={Math.max(0, Math.round(s.a * FPS))} durationInFrames={Math.ceil(V[s.i].dur * FPS) + 2}>
          <Audio src={staticFile(`audio/shkaf3/${V[s.i].id}.mp3`)} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
