/** MINDSET kit: светящийся стикмен-риг (вложенные <g>, повороты ровно в суставах), позы, кинетический текст, фон дорожек.
 * Стандарт — PRODUCTION_JOURNAL.md §8. Все надписи — английские (EN-аккаунт). */
import React, { createContext, useContext, useId } from "react";
import { random, spring, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/Oswald";

export const { fontFamily: FONT } = loadFont("normal", { weights: ["500", "700"], subsets: ["latin"] });
export const FPS = 30;
export const s = (sec: number) => Math.round(sec * FPS);
export const C = {
  bg: "#040507", panelTop: "#121821", panelBot: "#07090c", white: "#F4F6F8", gold: "#F5A623", red: "#E53935",
  steel: "#9FB4C7", line: "#C9B27A", dim: "#59626e", night: "#0b1630",
};
/** Тема серии: night — ночь, светящийся белый стикмен; day — светлый день, чёрный стикмен, кирпич кирпичного цвета. */
export type Theme = "night" | "day";
export const ThemeCtx = createContext<Theme>("night");
export const useTheme = () => useContext(ThemeCtx);
export const DAY = { ink: "#15181d", sky0: "#86bde6", sky1: "#c4e2f5", sky2: "#eef3ee", far: "#c2cfda", farWin: "#e4ecf3", near: "#a7b7c5", nearWin: "#d6e1ea",
  ground: "#d8cebd", groundLine: "#8c806e", text: "#1c2430", sub: "#475569", gold: "#C2560C" };
export const clamp = (v: number, a: number, b: number) => Math.min(b, Math.max(a, v));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const ease = (t: number) => { const u = clamp(t, 0, 1); return u * u * (3 - 2 * u); };
/** 0→1 между кадрами a и b (сглажено). */
export const prog = (f: number, a: number, b: number) => ease((f - a) / Math.max(1, b - a));

/* ───────────── риг ───────────── */
export const R = { TH: 50, SH: 50, TO: 74, UA: 42, FA: 40, NK: 8, HR: 22, SW: 10 };
const SHY = R.TO - 8; // плечо ниже основания шеи
/** [мах вперёд в градусах (0 = вниз, 90 = вперёд, 180 = вверх), сгиб сустава]. Локоть 0..115 только вперёд/вверх, колено 0..150 только назад. */
export type Limb = [number, number];
export type Pose = { lean: number; head: number; aF: Limb; aB: Limb; lF: Limb; lB: Limb };
const L = (a: Limb, b: Limb, t: number): Limb => [lerp(a[0], b[0], t), lerp(a[1], b[1], t)];
export const mix = (a: Pose, b: Pose, t: number): Pose => ({
  lean: lerp(a.lean, b.lean, t), head: lerp(a.head, b.head, t), aF: L(a.aF, b.aF, t), aB: L(a.aB, b.aB, t), lF: L(a.lF, b.lF, t), lB: L(a.lB, b.lB, t),
});
/* ── плавность: сплайн через ключи (движение проходит ключ без остановки), мягкий вход только в удержания и разворот ── */
const toA = (p: Pose) => [p.lean, p.head, p.aF[0], p.aF[1], p.aB[0], p.aB[1], p.lF[0], p.lF[1], p.lB[0], p.lB[1]];
const toP = (a: number[]): Pose => ({ lean: a[0], head: a[1], aF: [a[2], a[3]], aB: [a[4], a[5]], lF: [a[6], a[7]], lB: [a[8], a[9]] });
const TENS = 0.9;
const herm = (p0: number, p1: number, m0: number, m1: number, t: number) => {
  const t2 = t * t, t3 = t2 * t;
  return (2 * t3 - 3 * t2 + 1) * p0 + (t3 - 2 * t2 + t) * m0 + (-2 * t3 + 3 * t2) * p1 + (t3 - t2) * m1;
};
export const splineK = (ts: number[], vs: number[][], t: number): number[] => {
  const n = ts.length;
  if (t <= ts[0]) return vs[0];
  if (t >= ts[n - 1]) return vs[n - 1];
  let i = 0;
  while (i < n - 2 && t >= ts[i + 1]) i++;
  const h = ts[i + 1] - ts[i], u = (t - ts[i]) / h;
  const slope = (k: number, c: number) => {
    if (k <= 0 || k >= n - 1) return 0;
    const a = vs[k - 1][c], v = vs[k][c], b = vs[k + 1][c];
    if (Math.abs(v - a) < 1e-6 || Math.abs(b - v) < 1e-6 || (v - a) * (b - v) < 0) return 0;
    return (TENS * (b - a)) / (ts[k + 1] - ts[k - 1]);
  };
  return vs[i].map((p0, c) => herm(p0, vs[i + 1][c], slope(i, c) * h, slope(i + 1, c) * h, u));
};
/** Ключевые позы по времени: [[кадр, поза], ...] — сплайн. */
export const track = (f: number, keys: [number, Pose][]): Pose => toP(splineK(keys.map((k) => k[0]), keys.map((k) => toA(k[1])), f));
/** Цикл из ключевых поз (шаг, бег) — замкнутый сплайн Catmull-Rom, без остановок в ключах. */
export const cycle = (f: number, poses: Pose[], period: number): Pose => {
  const n = poses.length, ph = ((((f % period) + period) % period) / period) * n, i = Math.floor(ph), u = ph - i;
  const A = (k: number) => toA(poses[((k % n) + n) % n]);
  const p0 = A(i - 1), p1 = A(i), p2 = A(i + 1), p3 = A(i + 2);
  return toP(p1.map((v, c) => herm(v, p2[c], (TENS * (p2[c] - p0[c])) / 2, (TENS * (p3[c] - v)) / 2, u)));
};
/** Число по ключам (сплайн). */
export const keyv = (f: number, keys: [number, number][]): number => splineK(keys.map((k) => k[0]), keys.map((k) => [k[1]]), f)[0];
/** Инерция: плечо отстаёт на 1.5 кадра, предплечье и голова — на 3 (follow-through). k — масштаб задержки. */
export const drag = (at: (f: number) => Pose, f: number, k = 1): Pose => {
  const p0 = at(f), p1 = at(f - 1.5 * k), p2 = at(f - 3 * k);
  return { lean: p0.lean, head: p2.head, aF: [p1.aF[0], p2.aF[1]], aB: [p1.aB[0], p2.aB[1]], lF: p0.lF, lB: p0.lB };
};
const vnoise = (seed: string, t: number) => {
  const i = Math.floor(t), fr = t - i, u = fr * fr * (3 - 2 * fr);
  const a = random(`${seed}${i}`) * 2 - 1, b = random(`${seed}${i + 1}`) * 2 - 1;
  return a + (b - a) * u;
};
/** Живое микродвижение (дыхание, покачивание, «нервы» при speed > 1) — сглаженный шум, ноги не трогает. */
export const alive = (p: Pose, f: number, seed: string, amt = 1, speed = 1): Pose => {
  const n = (k: string, sp = 1) => vnoise(seed + k, (f / 42) * speed * sp);
  return {
    ...p, lean: p.lean + 1.3 * amt * n("l"), head: p.head + 3.5 * amt * n("h", 1.4),
    aF: [p.aF[0] + 3 * amt * n("af", 1.1), p.aF[1] + 4 * amt * n("afb", 1.3)], aB: [p.aB[0] + 3 * amt * n("ab"), p.aB[1] + 4 * amt * n("abb", 1.2)],
  };
};
/** Линейно по ключам (для перемещений с постоянной скоростью). */
export const linv = (f: number, keys: [number, number][]): number => {
  if (f <= keys[0][0]) return keys[0][1];
  for (let i = 0; i < keys.length - 1; i++) {
    const [fa, a] = keys[i], [fb, b] = keys[i + 1];
    if (f < fb) return lerp(a, b, (f - fa) / (fb - fa));
  }
  return keys[keys.length - 1][1];
};

export const P = {
  stand: { lean: 0, head: 0, aF: [6, 12], aB: [-6, 12], lF: [4, 2], lB: [-4, 2] },
  lookUp: { lean: -3, head: -16, aF: [4, 10], aB: [-4, 10], lF: [5, 2], lB: [-5, 2] },
  sit: { lean: -6, head: 0, aF: [30, 40], aB: [22, 40], lF: [88, 92], lB: [82, 88] },
  sitPhone: { lean: -10, head: 16, aF: [42, 105], aB: [26, 100], lF: [88, 92], lB: [82, 88] },
  sitSleep: { lean: -22, head: -28, aF: [14, 25], aB: [8, 20], lF: [86, 88], lB: [80, 86] },
  sitWrite: { lean: 16, head: 20, aF: [58, 62], aB: [42, 55], lF: [88, 92], lB: [82, 88] },
  sitWrite2: { lean: 16, head: 22, aF: [66, 52], aB: [42, 55], lF: [88, 92], lB: [82, 88] },
  crumple: { lean: 10, head: 14, aF: [72, 110], aB: [66, 110], lF: [88, 92], lB: [82, 88] },
  throwBack: { lean: -8, head: -6, aF: [150, 25], aB: [30, 40], lF: [88, 92], lB: [82, 88] },
  type1: { lean: 14, head: 12, aF: [74, 58], aB: [66, 62], lF: [88, 92], lB: [82, 88] },
  type2: { lean: 14, head: 12, aF: [80, 50], aB: [70, 56], lF: [88, 92], lB: [82, 88] },
  sitSmug: { lean: -4, head: -12, aF: [152, 30], aB: [140, 30], lF: [88, 92], lB: [82, 88] },
  sitNod: { lean: 24, head: 38, aF: [40, 30], aB: [30, 30], lF: [88, 92], lB: [82, 88] },
  faceplant: { lean: 62, head: 26, aF: [96, 30], aB: [88, 30], lF: [88, 92], lB: [82, 88] },
  bend: { lean: 52, head: 18, aF: [76, 8], aB: [66, 8], lF: [34, 56], lB: [-6, 44] },
  carry: { lean: 4, head: 6, aF: [62, 95], aB: [50, 95], lF: [4, 4], lB: [-4, 4] },
  stretch: { lean: -4, head: -16, aF: [170, 4], aB: [160, 4], lF: [3, 0], lB: [-3, 0] },
  cheer: { lean: -3, head: -14, aF: [150, 22], aB: [142, 22], lF: [6, 4], lB: [-6, 4] },
  press: { lean: 6, head: 8, aF: [84, 12], aB: [-4, 12], lF: [4, 2], lB: [-4, 2] },
  lie: { lean: 0, head: 0, aF: [8, 10], aB: [-4, 10], lF: [2, 0], lB: [-2, 4] },
  liePhone: { lean: 0, head: 10, aF: [92, 70], aB: [80, 60], lF: [2, 0], lB: [-2, 4] },
  lieSlap: { lean: 0, head: -6, aF: [176, 6], aB: [-4, 10], lF: [2, 0], lB: [-2, 4] },
  longSit: { lean: 4, head: 0, aF: [30, 20], aB: [24, 20], lF: [90, 0], lB: [88, 2] },
  kneel: { lean: 26, head: 32, aF: [12, 12], aB: [4, 12], lF: [85, 95], lB: [-5, 85] },
  hug: { lean: 26, head: 28, aF: [72, 62], aB: [66, 62], lF: [125, 110], lB: [120, 108] },
  despair: { lean: 18, head: 34, aF: [-4, 6], aB: [-8, 6], lF: [3, 2], lB: [-3, 2] },
} satisfies Record<string, Pose>;
export const WALK: Pose[] = [
  { lean: 3, head: 0, aF: [-18, 15], aB: [20, 15], lF: [24, 4], lB: [-20, 12] },
  { lean: 3, head: 0, aF: [0, 12], aB: [0, 12], lF: [0, 6], lB: [18, 60] },
  { lean: 3, head: 0, aF: [20, 15], aB: [-18, 15], lF: [-20, 12], lB: [24, 4] },
  { lean: 3, head: 0, aF: [0, 12], aB: [0, 12], lF: [18, 60], lB: [0, 6] },
];
export const RUN: Pose[] = [
  { lean: 14, head: -4, aF: [-40, 100], aB: [50, 100], lF: [45, 20], lB: [-30, 70] },
  { lean: 14, head: -4, aF: [0, 95], aB: [10, 95], lF: [0, 20], lB: [30, 120] },
  { lean: 14, head: -4, aF: [50, 100], aB: [-40, 100], lF: [-30, 70], lB: [45, 20] },
  { lean: 14, head: -4, aF: [10, 95], aB: [0, 95], lF: [30, 120], lB: [0, 20] },
];

const rad = (d: number) => (d * Math.PI) / 180;
const legPts = (l: Limb) => {
  const a = rad(-l[0]), b = rad(-l[0] + clamp(l[1], 0, 150));
  const kx = -R.TH * Math.sin(a), ky = R.TH * Math.cos(a);
  return { kx, ky, fx: kx - R.SH * Math.sin(b), fy: ky + R.SH * Math.cos(b) };
};
/** y бедра, при котором самая низкая точка ног (стопа или колено) стоит на земле. */
export const onGround = (p: Pose, ground: number, sc = 0.85) => {
  const A = legPts(p.lF), B = legPts(p.lB);
  return ground - (Math.max(A.ky, A.fy, B.ky, B.fy) + R.SW / 2) * sc;
};
export const HEAD_TOP = (R.TO + R.NK + 2 * R.HR) * 0.85; // от бедра до макушки в стойке (масштаб 0.85)

type Hold = { node: React.ReactNode; level?: boolean };
type Pass = { color: string; sw: number; op: number; main: boolean };
const BLOOD = "#B3121B";
const Arm: React.FC<{ l: Limb; lean: number; ps: Pass; hold?: Hold; op: number; blood?: number; fr?: number }> = ({ l, lean, ps, hold, op, blood = 0, fr = 0 }) => {
  const bend = clamp(l[1], 0, 115);
  const ey = -SHY + R.UA, hy = ey + R.FA;
  const level = hold?.level ? l[0] + bend - lean : 0;
  const bl = ps.main ? blood : 0, dc = ((fr + (op < 1 ? 17 : 0)) % 34) / 34; // капля набухает и срывается
  const hand = <circle r={6.5 + (ps.sw - R.SW) / 2} fill={bl > 0 ? mixHex(ps.color, BLOOD, 0.35 + 0.6 * bl) : ps.color} />;
  return (
    <g opacity={op} transform={`rotate(${-l[0]} 0 ${-SHY})`}>
      <line x1={0} y1={-SHY - 3} x2={0} y2={ey} stroke={ps.color} strokeWidth={ps.sw} strokeLinecap="round" />
      <g transform={`rotate(${-bend} 0 ${ey})`}>
        <line x1={0} y1={ey - 6} x2={0} y2={hy} stroke={ps.color} strokeWidth={ps.sw} strokeLinecap="round" />
        {bl > 0 && <line x1={0} y1={hy - 14 * bl} x2={0} y2={hy} stroke={BLOOD} strokeWidth={ps.sw * 0.75} strokeLinecap="round" opacity={0.85} />}
        <g transform={`translate(0 ${hy})`}>
          {hand}
          {ps.main && hold && <g transform={`rotate(${level})`}>{hold.node}</g>}
          {ps.main && hold && <path d="M -6 -3 Q 0 7 6 -3" fill="none" stroke={bl > 0 ? BLOOD : ps.color} strokeWidth={5} strokeLinecap="round" />}
          {bl > 0.25 && (
            <g transform={`rotate(${l[0] + bend - lean})`}>
              <path d={`M -2.2 ${6 + 9 * dc} Q 0 ${2 + 6 * dc} 2.2 ${6 + 9 * dc} A 2.3 2.3 0 1 1 -2.2 ${6 + 9 * dc} Z`} fill={BLOOD} opacity={dc < 0.85 ? 1 : (1 - dc) / 0.15} />
            </g>
          )}
        </g>
      </g>
    </g>
  );
};
const Leg: React.FC<{ l: Limb; ps: Pass; op: number }> = ({ l, ps, op }) => (
  <g opacity={op} transform={`rotate(${-l[0]})`}>
    <line x1={0} y1={-3} x2={0} y2={R.TH} stroke={ps.color} strokeWidth={ps.sw} strokeLinecap="round" />
    <g transform={`rotate(${clamp(l[1], 0, 150)} 0 ${R.TH})`}>
      <line x1={0} y1={R.TH - 6} x2={0} y2={R.TH + R.SH} stroke={ps.color} strokeWidth={ps.sw} strokeLinecap="round" />
      <line x1={0} y1={R.TH + R.SH} x2={11} y2={R.TH + R.SH} stroke={ps.color} strokeWidth={ps.sw} strokeLinecap="round" />
    </g>
  </g>
);

/** Фирменная вещь героя дорожки: MOTIVATION — кепка, OBSESSION — повязка с хвостами, DISCIPLINE — капюшон. */
export type Wear = "cap" | "capb" | "band" | "hood" | "glasses" | "spikes" | "spikesw" | "crown" | null;
export const WearCtx = createContext<Wear>(null);
const HC = -R.TO - R.NK - R.HR + 2; // центр головы
const Gear: React.FC<{ w: Wear; back: boolean }> = ({ w, back }) => {
  if (w === "hood" && back) return <path d={`M 12 ${HC - 26} A 30 30 0 1 0 8 ${HC + 26} L 2 ${HC + 18} A 22 22 0 0 1 4 ${HC - 20} Z`} fill="#2c3a49" stroke={C.steel} strokeWidth={4} strokeLinejoin="round" />;
  if (w === "band" && back) return <path d={`M -18 ${HC - 8} Q -40 ${HC - 6} -52 ${HC + 6} M -18 ${HC - 6} Q -36 ${HC + 4} -44 ${HC + 18}`} fill="none" stroke={C.red} strokeWidth={6} strokeLinecap="round" />;
  if (w === "band" && !back) return <path d={`M -21 ${HC - 6} Q 0 ${HC - 13} 21 ${HC - 8}`} fill="none" stroke={C.red} strokeWidth={8} strokeLinecap="round" />;
  if (w === "glasses" && !back) return ( // OVERTHINKER: круглые очки
    <g fill="rgba(200,190,255,0.16)" stroke="#A78BFA" strokeWidth={2.4}>
      <circle cx={3.6} cy={HC} r={5.6} /><circle cx={14.6} cy={HC} r={5.6} />
      <path d={`M 9.2 ${HC - 0.6} L 9 ${HC - 0.6} M -2 ${HC - 1} L -19 ${HC - 4}`} fill="none" strokeLinecap="round" />
    </g>
  );
  if (w === "crown" && !back) return ( // EGO: корона поверх чистого круга головы
    <path d={`M -17 ${HC - 13} L -20 ${HC - 35} L -9 ${HC - 24} L 0 ${HC - 40} L 9 ${HC - 24} L 20 ${HC - 35} L 17 ${HC - 13} Z`} fill="#f5c542" stroke="#7a5a12" strokeWidth={2.5} strokeLinejoin="round" />
  );
  if ((w === "spikes" || w === "spikesw") && back) return ( // SPITE: колючие волосы назад-вверх; spikesw — белые (EGO)
    <path d={`M -21 ${HC - 6} L -36 ${HC - 22} L -16 ${HC - 15} L -22 ${HC - 36} L -4 ${HC - 21} L 0 ${HC - 40} L 8 ${HC - 21} L 18 ${HC - 33} L 17 ${HC - 15} Z`}
      fill={w === "spikesw" ? "#f4f1ea" : "#4ADE80"} stroke={w === "spikesw" ? "#7a5a3a" : "#14532d"} strokeWidth={2.5} strokeLinejoin="round" />
  );
  if (w === "capb" && !back) return ( // кепка задом наперёд: купол спереди, козырёк назад
    <path d={`M -23 ${HC - 2} A 23 23 0 0 1 23 ${HC - 4} Z`} fill={C.gold} stroke="#7a4f0e" strokeWidth={2.5} strokeLinejoin="round" />
  );
  if (w === "capb" && back) return (
    <path d={`M -14 ${HC - 6} L -40 ${HC - 13} L -41 ${HC - 8} L -15 ${HC - 1} Z`} fill={C.gold} stroke="#7a4f0e" strokeWidth={2.5} strokeLinejoin="round" />
  );
  if (w === "cap" && !back) return (
    <g fill={C.gold} stroke="#7a4f0e" strokeWidth={2.5} strokeLinejoin="round">
      <path d={`M -23 ${HC - 2} A 23 23 0 0 1 23 ${HC - 4} Z`} />
      <path d={`M 16 ${HC - 5} L 44 ${HC - 1} L 42 ${HC + 3} L 16 ${HC + 1} Z`} />
    </g>
  );
  return null;
};
/** Психологический портрет: lid — веко 0..1, brow −1 грусть/вина … +1 напор, mouth −1 уголки вниз … +1 улыбка, open — рот приоткрыт (одышка),
 * wide — распахнутые глаза (мания), bags — круги под глазами, red — покрасневшие веки, tear — слеза, sweat — пот, blood — кровь на кистях,
 * tremble — дрожь, look — взгляд (−1 вниз … +1 вверх). Глаза — внутри <clipPath> по контуру глаза, веко — прямая линия. */
export type Emo = { lid?: number; brow?: number; mouth?: number; open?: number; wide?: number; bags?: number; red?: number; tear?: number; sweat?: number; blood?: number; tremble?: number; look?: number };
const INK = "#0d1117";
const Face: React.FC<{ e: Emo; skin: string; wear: Wear; uid: string; fr: number; day?: boolean }> = ({ e, skin, wear, uid, fr, day }) => {
  const ey = (wear === "cap" || wear === "capb" ? HC + 4 : HC) + 1.5 * (e.look ?? 0) * -1, lid = clamp(e.lid ?? 0.08, 0, 1), b = clamp(e.brow ?? 0, -1, 1), m = clamp(e.mouth ?? 0, -1, 1);
  const wide = e.wide ?? 0, rx = (day ? 3.6 : 3) * (1 + 0.18 * wide), ry = (day ? 4.6 : 4.3) * (1 + 0.3 * wide), my = ey + 11.5;
  const eyes = [4, 13.5], feat = day ? "#eef1f4" : INK; // на чёрной голове черты лица светлые
  return (
    <g>
      <defs>{eyes.map((x, k) => <clipPath key={k} id={`${uid}e${k}`}><ellipse cx={x} cy={ey} rx={rx} ry={ry} /></clipPath>)}</defs>
      {(e.bags ?? 0) > 0 && eyes.map((x, k) => <path key={`b${k}`} d={`M ${x - 3.6} ${ey + ry + 1.2} Q ${x} ${ey + ry + 4.2} ${x + 3.6} ${ey + ry + 1.2}`} fill="none" stroke={day ? "#8b6a7a" : "#6d3a52"} strokeWidth={2} strokeLinecap="round" opacity={e.bags} />)}
      {(e.red ?? 0) > 0 && eyes.map((x, k) => <ellipse key={`r${k}`} cx={x} cy={ey} rx={rx + 1.4} ry={ry + 1.2} fill="#d2404d" opacity={(day ? 0.8 : 0.55) * (e.red ?? 0)} />)}
      {eyes.map((x, k) => (
        <g key={k} clipPath={`url(#${uid}e${k})`}>
          {day ? (
            <>
              <ellipse cx={x} cy={ey} rx={rx} ry={ry} fill={(e.red ?? 0) > 0.5 ? "#f6dede" : "#f7f8fa"} />
              <circle cx={x + 0.9} cy={ey + 0.6 - 1.4 * (e.look ?? 0)} r={rx * (0.62 - 0.2 * wide)} fill={INK} />
            </>
          ) : (
            <>
              <ellipse cx={x} cy={ey} rx={rx} ry={ry} fill={INK} />
              {wide > 0.3 && <circle cx={x + 1} cy={ey - 1.4} r={0.9} fill="#fff" />}
            </>
          )}
          <rect x={x - rx - 1} y={ey - ry - 1} width={2 * rx + 2} height={1 + 2 * ry * lid} fill={skin} />
          {lid > 0.06 && !day && <line x1={x - rx - 1} y1={ey - ry + 2 * ry * lid} x2={x + rx + 1} y2={ey - ry + 2 * ry * lid} stroke={INK} strokeWidth={1.8} />}
        </g>
      ))}
      {eyes.map((x, k) => {
        const inner = k === 0 ? x + 3.5 : x - 3.5, outer = k === 0 ? x - 3.5 : x + 3.5, by = ey - ry - 2.6;
        return <line key={`w${k}`} x1={outer} y1={by - 1.6 * b + 0.6} x2={inner} y2={by + 2.6 * b} stroke={feat} strokeWidth={2} strokeLinecap="round" />;
      })}
      {(e.open ?? 0) > 0.05
        ? <ellipse cx={10.5} cy={my + 1} rx={3.2} ry={1 + 3 * (e.open ?? 0)} fill={day ? "#6b1d22" : INK} stroke={day ? feat : "none"} strokeWidth={1.2} />
        : <path d={`M 5.5 ${my} Q 10.5 ${my + 5 * m} 15.5 ${my}`} fill="none" stroke={feat} strokeWidth={2} strokeLinecap="round" />}
      {(e.tear ?? 0) > 0 && (() => { const t = (fr % 40) / 40; return <path d={`M 15 ${ey + 4 + 10 * t} q 1.6 2.6 0 4 q -1.6 -1.4 0 -4 Z`} fill="#8fc8ff" opacity={(e.tear ?? 0) * (1 - t * 0.6)} />; })()}
      {(e.sweat ?? 0) > 0 && [0, 1].map((k) => {
        const t = ((fr + k * 23) % 46) / 46, x = k ? 19 : -15, y0 = k ? HC - 12 : HC - 6;
        return <path key={`s${k}`} d={`M ${x} ${y0 + 12 * t} q 1.8 3 0 4.6 q -1.8 -1.6 0 -4.6 Z`} fill={day ? "#5aa9e6" : "#9fd3ff"} opacity={(e.sweat ?? 0) * (1 - t)} />;
      })}
    </g>
  );
};
/** Скелет одного прохода (свечение / контровой / основной). */
const Bones: React.FC<{ pose: Pose; ps: Pass; wear: Wear; holdF?: Hold; holdB?: Hold; emo?: Emo; uid?: string; fr?: number; day?: boolean; faceless?: boolean; gr?: number }> = ({ pose, ps, wear, holdF, holdB, emo, uid = "x", fr = 0, day, faceless, gr = 0 }) => (
  <g opacity={ps.op}>
    <Leg l={pose.lB} ps={ps} op={0.72} />
    <g transform={`rotate(${pose.lean})`}>
      <Arm l={pose.aB} lean={pose.lean} ps={ps} hold={holdB} op={0.72} blood={emo?.blood} fr={fr} />
      <line x1={0} y1={4} x2={0} y2={-R.TO} stroke={ps.color} strokeWidth={ps.sw + 1} strokeLinecap="round" />
      <g transform={`rotate(${pose.head} 0 ${-R.TO})`}>
        <line x1={0} y1={-R.TO + 6} x2={0} y2={-R.TO - R.NK} stroke={ps.color} strokeWidth={ps.sw} strokeLinecap="round" />
        {ps.main && <g transform={gr ? `rotate(${gr} 0 ${HC})` : undefined}><Gear w={wear} back /></g>}
        <circle cx={0} cy={HC} r={R.HR + (ps.sw - R.SW) / 2} fill={ps.color} />
        {ps.main && <g transform={gr ? `rotate(${gr} 0 ${HC})` : undefined}><Gear w={wear} back={false} /></g>}
        {ps.main && emo && !faceless && <Face e={emo} skin={ps.color} wear={wear} uid={uid} fr={fr} day={day} />}
      </g>
      <Arm l={pose.aF} lean={pose.lean} ps={ps} hold={holdF} op={1} blood={emo?.blood} fr={fr} />
    </g>
    <Leg l={pose.lF} ps={ps} op={1} />
  </g>
);

/** Стикмен. x,y — бедро; face 1 — смотрит вправо; rot — поворот всего тела вокруг бедра (лёжа: −90, голова влево).
 * Свечение и контровой свет — подложкой из толстых полупрозрачных линий, БЕЗ фильтров: CSS/SVG-фильтр на подвижной группе
 * в покадровом рендере Chrome теряет части тела (на стоп-кадре всё на месте, в видео — пропадают голова и руки). */
export const Stick: React.FC<{
  x: number; y: number; pose: Pose; face?: number; rot?: number; sc?: number; color?: string; glow?: number; opacity?: number;
  holdF?: Hold; holdB?: Hold; rim?: string; rimDir?: number; live?: number; liveSpeed?: number; emo?: Emo; t?: number; wear?: Wear;
  faceless?: boolean; gearRot?: number; // безликий силуэт (5 MINDS): эмоция только телом; gearRot — сдвиг кепки при рывке
}> = ({ x, y, pose: base, face = 1, rot = 0, sc = 0.85, color: colorIn, glow: glowIn = 1, opacity = 1, holdF, holdB, rim: rimIn, rimDir = 1, live = 1, liveSpeed = 1, emo, t, wear: wearIn, faceless, gearRot }) => {
  const wearCtx = useContext(WearCtx), cf = useCurrentFrame(), fr = t ?? cf, wear = wearIn ?? wearCtx, uid = `fc${useId().replace(/[^a-zA-Z0-9]/g, "")}`;
  const day = useTheme() === "day"; // днём: чёрный стикмен без свечения и контрового
  const color = colorIn ?? (day ? DAY.ink : C.white), glow = day ? 0 : glowIn, rim = day ? undefined : rimIn;
  let pose = live > 0 ? alive(base, fr, `${wear ?? "x"}`, live, liveSpeed) : base;
  const tr = emo?.tremble ?? 0;
  if (tr > 0) {
    const j = (k: string) => (random(`${wear}${k}${fr}`) - 0.5) * 2 * tr;
    pose = { ...pose, head: pose.head + 1.5 * j("h"), aF: [pose.aF[0] + 2.2 * j("a"), pose.aF[1] + 2.5 * j("b")], aB: [pose.aB[0] + 2 * j("c"), pose.aB[1] + 2 * j("d")] };
  }
  const gc = rim ?? color;
  return (
    <g opacity={opacity} transform={`translate(${x} ${y}) rotate(${rot}) scale(${face * sc} ${sc})`}>
      {glow > 0 && <Bones pose={pose} wear={wear} ps={{ color: "#ffffff", sw: R.SW + 24, op: 0.035 * Math.min(glow, 1), main: false }} />}
      {glow > 0 && <Bones pose={pose} wear={wear} ps={{ color: "#ffffff", sw: R.SW + 12, op: 0.07 * Math.min(glow, 1), main: false }} />}
      {glow > 0 && <Bones pose={pose} wear={wear} ps={{ color: gc, sw: R.SW + 16 * glow, op: 0.07, main: false }} />}
      {glow > 0 && <Bones pose={pose} wear={wear} ps={{ color: gc, sw: R.SW + 7 * glow, op: 0.16, main: false }} />}
      {rim && <g transform={`translate(${2 * rimDir} -1.5)`}><Bones pose={pose} wear={wear} ps={{ color: rim, sw: R.SW, op: 0.95, main: false }} /></g>}
      <Bones pose={pose} wear={wear} holdF={holdF} holdB={holdB} emo={emo} uid={uid} fr={fr} day={day} faceless={faceless} gr={gearRot} ps={{ color, sw: R.SW, op: 1, main: true }} />
    </g>
  );
};

/* ───────────── текст ───────────── */
type Word = { w: string; c: string };
/** Разметка: *красный*, ^золото^ (можно на несколько слов). */
export const parse = (text: string): Word[] => {
  let mode: string | null = null;
  return text.split(" ").map((raw) => {
    let w = raw;
    if (w[0] === "*" || w[0] === "^") { mode = w[0]; w = w.slice(1); }
    const c = mode === "*" ? C.red : mode === "^" ? C.gold : C.white;
    if (mode && w.endsWith(mode)) { w = w.slice(0, -1); mode = null; }
    return { w, c };
  });
};
const ww = (w: string, size: number) => [...w].reduce((a, ch) => a + (/[.,'!?:]/.test(ch) ? 0.26 : /[MW]/.test(ch) ? 0.74 : /[I1J]/.test(ch) ? 0.32 : /[GOQDCU]/.test(ch) ? 0.62 : 0.56), 0) * size;
/** Реплика у героя: слова выскакивают по одному (3 кадра), гаснет к b. Координаты — дорожки. */
export const Say: React.FC<{ f: number; a: number; b: number; x: number; y: number; text: string; size?: number }> = ({ f, a, b, x, y, text, size = 42 }) => {
  const day = useTheme() === "day"; // днём — тёмный текст с белой обводкой
  if (f < a || f > b) return null;
  const words = parse(text), gap = size * 0.3;
  const widths = words.map((q) => ww(q.w, size));
  const total = widths.reduce((p, q) => p + q, 0) + gap * (words.length - 1);
  let cx = clamp(x - total / 2, 28, 1052 - total);
  const out = clamp((b - f) / 6, 0, 1);
  return (
    <g opacity={out}>
      {words.map((q, i) => {
        const lf = f - a - i * 3, wx = cx + widths[i] / 2;
        cx += widths[i] + gap;
        if (lf < 0) return null;
        const k = 1.35 - 0.35 * spring({ frame: lf, fps: 30, config: { damping: 9, stiffness: 240 } });
        return (
          <text key={i} x={0} y={0} transform={`translate(${wx} ${y}) scale(${k})`} textAnchor="middle" fontFamily={FONT} fontWeight={700}
            fontSize={size} fill={day ? (q.c === C.white ? DAY.text : q.c === C.gold ? DAY.gold : q.c) : q.c} opacity={clamp(lf / 3, 0, 1)}
            stroke={day ? "#ffffff" : "#000"} strokeWidth={day ? 7 : 6} strokeLinejoin="round" paintOrder="stroke" letterSpacing={0.5}
            >{q.w}</text>
        );
      })}
    </g>
  );
};
/** HTML-строка с разметкой акцентов (заголовок, цитата, финальный вопрос). */
export const Rich: React.FC<{ text: string; f?: number; a?: number; perWord?: number; day?: boolean }> = ({ text, f = 9999, a = 0, perWord = 3, day }) => (
  <>
    {parse(text).map((q, i) => {
      if (q.w === "|") return <br key={i} />;
      const lf = f - a - i * perWord;
      const k = 1 + 0.3 * (1 - clamp(lf / 5, 0, 1));
      const c = day ? (q.c === C.white ? DAY.text : q.c === C.gold ? DAY.gold : q.c) : q.c;
      return (
        <span key={i} style={{ color: c, opacity: clamp(lf / 3, 0, 1), display: "inline-block", transform: `scale(${k})`, marginRight: "0.24em",
          textShadow: day ? "0 2px 0 rgba(255,255,255,0.6)" : q.c !== C.white ? `0 0 18px ${q.c}99` : "0 0 10px rgba(255,255,255,0.25)" }}>{q.w}</span>
      );
    })}
  </>
);

/* ───────────── фон и эффекты ───────────── */
export const LaneBg: React.FC<{ top?: string; bot?: string }> = () => {
  const day = useTheme() === "day";
  return (
    <>
      <defs>
        {day
          ? <linearGradient id="lbg" x1="0" y1="-1600" x2="0" y2="330" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor={DAY.sky0} /><stop offset="0.82" stopColor={DAY.sky1} /><stop offset="1" stopColor={DAY.sky2} /></linearGradient>
          : <linearGradient id="lbg" x1="0" y1="-1600" x2="0" y2="330" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#05070c" /><stop offset="0.8" stopColor="#090D16" /><stop offset="1" stopColor="#131C2E" /></linearGradient>}
      </defs>
      <rect x={-400} y={-1600} width={1880} height={1980} fill="url(#lbg)" />
      {day && <Clouds />}
      <Skyline />
    </>
  );
};
/** Дневные облака (статичные, мягкие). */
const Clouds: React.FC = () => (
  <g fill="#ffffff">
    {Array.from({ length: 7 }, (_, i) => {
      const x = -200 + i * 230 + random(`cx${i}`) * 90, y = -60 + random(`cy${i}`) * 150, w = 70 + random(`cw${i}`) * 60;
      return (
        <g key={i} opacity={0.55 + 0.3 * random(`co${i}`)}>
          <ellipse cx={x} cy={y} rx={w} ry={w * 0.28} /><ellipse cx={x - w * 0.35} cy={y - w * 0.12} rx={w * 0.45} ry={w * 0.3} /><ellipse cx={x + w * 0.25} cy={y - w * 0.2} rx={w * 0.5} ry={w * 0.36} />
        </g>
      );
    })}
  </g>
);
/** Далёкий город-силуэт для глубины (статичный). */
export const Skyline: React.FC = () => {
  const day = useTheme() === "day";
  return (
    <g>
      {Array.from({ length: 44 }, (_, i) => {
        const w = 26 + random(`fw${i}`) * 34, h = 70 + random(`fh${i}`) * 190, x = -400 + i * 44;
        return (
          <g key={`f${i}`}>
            <rect x={x} y={330 - h} width={w} height={h} fill={day ? DAY.far : "#111a2a"} opacity={0.85} />
            {Array.from({ length: 6 }, (_, k) => random(`fl${i}_${k}`) > 0.78 && (
              <rect key={k} x={x + 5 + (k % 2) * (w / 2 - 2)} y={330 - h + 10 + Math.floor(k / 2) * 22} width={4} height={6} fill={day ? DAY.farWin : "#fbbf24"} opacity={day ? 0.9 : 0.35} />
            ))}
          </g>
        );
      })}
      {Array.from({ length: 34 }, (_, i) => {
        const w = 40 + random(`sw${i}`) * 50, h = 50 + random(`sh${i}`) * 150, x = -400 + i * 56;
        return (
          <g key={i}>
            <rect x={x} y={330 - h} width={w} height={h} fill={day ? DAY.near : "#0a0f18"} />
            {Array.from({ length: 4 }, (_, k) => random(`sl${i}_${k}`) > 0.55 && (
              <rect key={k} x={x + 8 + (k % 2) * (w / 2 - 6)} y={330 - h + 14 + Math.floor(k / 2) * 26} width={6} height={9}
                fill={day ? DAY.nearWin : random(`sc${i}_${k}`) > 0.6 ? "#f5b94a" : "#3a4658"} opacity={day ? 0.9 : 0.55} />
            ))}
          </g>
        );
      })}
    </g>
  );
};
export const Floor: React.FC<{ y?: number; color?: string }> = ({ y = 330, color = "#2a313b" }) => {
  const day = useTheme() === "day";
  return (
    <>
      <rect x={-400} y={y} width={1880} height={120} fill={day ? DAY.ground : "#05070a"} />
      <line x1={-400} y1={y} x2={1480} y2={y} stroke={day ? DAY.groundLine : color} strokeWidth={3} />
    </>
  );
};
/** Косой дождь (детерминированный). */
export const Rain: React.FC<{ f: number; n?: number; op?: number; seed?: string }> = ({ f, n = 150, op = 0.16, seed = "r" }) => (
  <g opacity={op} stroke="#b8c6d6" strokeWidth={2} strokeLinecap="round">
    {Array.from({ length: n }, (_, i) => {
      const x0 = random(`${seed}x${i}`) * 1480 - 200, sp = 26 + random(`${seed}s${i}`) * 18, len = 18 + random(`${seed}l${i}`) * 22;
      const y = ((random(`${seed}y${i}`) * 1980 + f * sp) % 1980) - 1600;
      const x = x0 - (y + 1600) * 0.18;
      return <line key={i} x1={x} y1={y} x2={x - len * 0.18} y2={y + len} />;
    })}
  </g>
);
/** Пыль/искры в воздухе. */
export const Dust: React.FC<{ f: number; n?: number; color?: string; seed?: string }> = ({ f, n = 30, color = "#ffffff", seed = "d" }) => (
  <g fill={useTheme() === "day" ? "#9c927f" : color}>
    {Array.from({ length: n }, (_, i) => {
      const x = (random(`${seed}x${i}`) * 1080 + f * (0.3 + random(`${seed}v${i}`) * 0.6)) % 1080;
      const y = -900 + random(`${seed}y${i}`) * 1220 - ((f * 0.25 * random(`${seed}w${i}`)) % 200);
      return <circle key={i} cx={x} cy={y} r={1 + random(`${seed}r${i}`) * 1.6} opacity={0.08 + 0.12 * random(`${seed}o${i}`)} />;
    })}
  </g>
);
/** Золотой взрыв-кульминация (t — кадры от момента победы). */
export const Burst: React.FC<{ t: number; x: number; y: number }> = ({ t, x, y }) => {
  if (t < 0) return null;
  const k = clamp(t / 18, 0, 1);
  return (
    <g transform={`translate(${x} ${y})`}>
      <defs>
        <radialGradient id="bglow"><stop offset="0" stopColor="#fff3c4" stopOpacity={0.95} /><stop offset="0.35" stopColor={C.gold} stopOpacity={0.55} /><stop offset="1" stopColor={C.gold} stopOpacity={0} /></radialGradient>
      </defs>
      <circle r={160 + 40 * clamp(t / 40, 0, 1)} fill="url(#bglow)" opacity={0.55 + 0.45 * (1 - k)} />
      <circle r={40 + 420 * k} fill="none" stroke="#ffe9a8" strokeWidth={10 * (1 - k)} opacity={1 - k} />
      {Array.from({ length: 14 }, (_, i) => {
        const a = (i / 14) * 360 + t * 0.6, r0 = 60 + 30 * k, r1 = 140 + 260 * k;
        return <line key={i} x1={r0} y1={0} x2={r1} y2={0} transform={`rotate(${a})`} stroke="#ffd98a" strokeWidth={4} strokeLinecap="round" opacity={(1 - k) * 0.9 + 0.12} />;
      })}
      {Array.from({ length: 22 }, (_, i) => {
        const a = random(`b${i}`) * Math.PI * 2, d = (60 + random(`bd${i}`) * 320) * k;
        return <circle key={i} cx={Math.cos(a) * d} cy={Math.sin(a) * d - t * 0.8} r={2 + random(`br${i}`) * 3} fill="#ffe4a0" opacity={clamp(1.4 - t / 50, 0, 1)} />;
      })}
    </g>
  );
};
/** «Z z z» над спящим. */
export const Zzz: React.FC<{ f: number; a: number; x: number; y: number; b?: number }> = ({ f, a, x, y, b = 1e9 }) => {
  const day = useTheme() === "day";
  if (f < a || f > b) return null;
  return (
    <g fontFamily={FONT} fontWeight={700} fill={day ? "#3b4654" : "#cfd8e3"}>
      {[0, 1, 2].map((i) => {
        const t = ((f - a + i * 20) % 60) / 60;
        return <text key={i} x={x + 20 * t + i * 8} y={y - 60 * t} fontSize={22 + 12 * t} opacity={Math.sin(Math.PI * t) * 0.85}>Z</text>;
      })}
    </g>
  );
};

/** Мировая точка кисти (для предметов, которые вылетают из руки). */
export const handPos = (p: Pose, x: number, y: number, face = 1, sc = 0.85, front = true, rot = 0) => {
  const l = front ? p.aF : p.aB;
  const lean = rad(p.lean), t1 = rad(p.lean - l[0]), t2 = rad(p.lean - l[0] - clamp(l[1], 0, 115));
  const sx = SHY * Math.sin(lean), sy = -SHY * Math.cos(lean);
  const hx = sx - R.UA * Math.sin(t1) - R.FA * Math.sin(t2), hy = sy + R.UA * Math.cos(t1) + R.FA * Math.cos(t2);
  const px = face * sc * hx, py = sc * hy, r = rad(rot);
  return { x: x + px * Math.cos(r) - py * Math.sin(r), y: y + px * Math.sin(r) + py * Math.cos(r) };
};
/** Смешение цветов #rrggbb. */
export const mixHex = (a: string, b: string, t: number) => {
  const pa = [1, 3, 5].map((i) => parseInt(a.slice(i, i + 2), 16)), pb = [1, 3, 5].map((i) => parseInt(b.slice(i, i + 2), 16));
  return "#" + pa.map((v, i) => Math.round(lerp(v, pb[i], clamp(t, 0, 1))).toString(16).padStart(2, "0")).join("");
};
