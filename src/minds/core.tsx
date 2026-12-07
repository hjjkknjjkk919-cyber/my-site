/** 5 MINDS — общий каркас серии: 60 fps на «виртуальном» времени 30 fps (кадр/2), слоумо-варп сюжетного времени,
 * плавная камера, каст из 5 героев, подписи над головами, пузыри мыслей, HUD. Персонажи — стикмены из src/mindset/kit. */
import React from "react";
import { spring } from "remotion";
import { FONT, Wear, clamp, lerp, parse } from "../mindset/kit";

export const MFPS = 60;
export const VT = 2; // кадров рендера на один виртуальный кадр (30 fps)

export type Mind = "motivation" | "obsession" | "discipline" | "overthinker" | "spite";
export const CAST: Record<Mind, { name: string; color: string; motto: string; wear: Wear }> = {
  motivation: { name: "MOTIVATION", color: "#F5B83D", motto: "RUNS ON FEELINGS", wear: "cap" },
  obsession: { name: "OBSESSION", color: "#EF4444", motto: "CAN'T STOP · NEEDS MORE", wear: "band" },
  discipline: { name: "DISCIPLINE", color: "#8FB3D9", motto: "TIRED · SHOWS UP ANYWAY", wear: "hood" },
  overthinker: { name: "OVERTHINKER", color: "#A78BFA", motto: "WHAT IF…", wear: "glasses" },
  spite: { name: "SPITE", color: "#4ADE80", motto: "PROVE THEM WRONG", wear: "spikes" },
};
export const ORDER: Mind[] = ["motivation", "obsession", "discipline", "overthinker", "spite"];

export const sm = (u: number) => { const x = clamp(u, 0, 1); return x * x * (3 - 2 * x); };
export const inout = (u: number) => { const x = clamp(u, 0, 1); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; };
export const win = (t: number, a: number, b: number) => sm((t - a) / Math.max(1e-6, b - a));

/** Сглаженные ключи (без перелёта): между соседними ключами — ease-in-out. */
export const ekeys = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) {
      const [a, va] = keys[i - 1], [b, vb] = keys[i];
      return lerp(va, vb, inout((t - a) / Math.max(1e-6, b - a)));
    }
  }
  return keys[keys.length - 1][1];
};
export const lkeys = (t: number, keys: [number, number][]) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [a, va] = keys[i - 1], [b, vb] = keys[i]; return lerp(va, vb, (t - a) / Math.max(1e-6, b - a)); }
  return keys[keys.length - 1][1];
};

/** Варп времени: сюжетное время замедляется в окне [a,b] до rate (с плавными рампами). Возвращает real↔story. */
export const makeWarp = (slows: { a: number; b: number; rate: number; ramp: number }[], storyEnd: number) => {
  const rateAt = (t: number) => {
    let r = 1;
    for (const q of slows) {
      const k = Math.min(sm((t - (q.a - q.ramp)) / q.ramp), 1 - sm((t - q.b) / q.ramp));
      r = Math.min(r, lerp(1, q.rate, clamp(k, 0, 1)));
    }
    return r;
  };
  const S: number[] = [0], Rl: number[] = [0], dt = 0.1;
  for (let t = 0; t < storyEnd + 2; t += dt) { S.push(t + dt); Rl.push(Rl[Rl.length - 1] + dt / rateAt(t + dt / 2)); }
  const interp = (xs: number[], ys: number[], x: number) => {
    if (x <= xs[0]) return ys[0];
    if (x >= xs[xs.length - 1]) return ys[ys.length - 1] + (x - xs[xs.length - 1]);
    let lo = 0, hi = xs.length - 1;
    while (hi - lo > 1) { const m = (lo + hi) >> 1; if (xs[m] <= x) lo = m; else hi = m; }
    return lerp(ys[lo], ys[hi], (x - xs[lo]) / (xs[hi] - xs[lo]));
  };
  return { story: (real: number) => interp(Rl, S, real), real: (story: number) => interp(S, Rl, story), end: interp(S, Rl, storyEnd) };
};

/** Подпись над головой: имя цветом + девиз, всплывает пружинкой. */
export const NameTag: React.FC<{ t: number; a: number; who: Mind; x: number; y: number; b?: number; motto?: boolean; sz?: number }> = ({ t, a, who, x, y, b = 1e9, motto = true, sz = 1 }) => {
  if (t < a || t > b) return null;
  const c = CAST[who], k = spring({ frame: t - a, fps: 30, config: { damping: 11, stiffness: 220 } }), out = clamp((b - t) / 8, 0, 1);
  return (
    <g transform={`translate(${x} ${y}) scale(${(0.6 + 0.4 * k) * sz})`} opacity={clamp((t - a) / 4, 0, 1) * out}>
      <text y={0} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={25} letterSpacing={2.5} fill={c.color}
        stroke="#05070a" strokeWidth={6} paintOrder="stroke" style={{ filter: undefined }}>{c.name}</text>
      {motto && <text y={22} textAnchor="middle" fontFamily={FONT} fontWeight={500} fontSize={15} letterSpacing={1.8} fill="#cfd6df" opacity={0.85}
        stroke="#05070a" strokeWidth={5} paintOrder="stroke">“{c.motto}”</text>}
      <path d={`M -6 ${motto ? 32 : 10} L 0 ${motto ? 40 : 18} L 6 ${motto ? 32 : 10}`} fill={c.color} opacity={0.9} />
    </g>
  );
};

/** Пузырь мыслей (облако + хвост из кружков к голове). Текст строками через «|». */
export const Thought: React.FC<{ t: number; a: number; b: number; x: number; y: number; hx: number; hy: number; text: string; color?: string; size?: number }> = ({ t, a, b, x, y, hx, hy, text, color = "#A78BFA", size = 30 }) => {
  if (t < a || t > b) return null;
  const k = spring({ frame: t - a, fps: 30, config: { damping: 10, stiffness: 200 } }), out = clamp((b - t) / 7, 0, 1);
  const lines = text.split("|").map((q) => q.trim());
  const w = Math.max(...lines.map((l) => l.length)) * size * 0.56 + 56, h = lines.length * size * 1.12 + 40;
  const bob = Math.sin(t / 11) * 3;
  const puffs = Array.from({ length: 10 }, (_, i) => {
    const an = (i / 10) * Math.PI * 2, rx = w / 2, ry = h / 2;
    return { cx: Math.cos(an) * rx * 0.92, cy: Math.sin(an) * ry * 0.92, r: 0.3 * Math.min(w, h) + ((i * 37) % 9) };
  });
  return (
    <g opacity={clamp((t - a) / 4, 0, 1) * out}>
      {[0, 1, 2].map((i) => {
        const q = (i + 1) / 4, r = 5 + 4 * i;
        return <circle key={i} cx={lerp(hx, x, q)} cy={lerp(hy, y + h / 2, q) + bob * q} r={r * k} fill="#11131c" stroke={color} strokeWidth={3} />;
      })}
      <g transform={`translate(${x} ${y + bob}) scale(${0.5 + 0.5 * k})`}>
        {puffs.map((p, i) => <circle key={`o${i}`} cx={p.cx} cy={p.cy} r={p.r} fill={color} />)}
        <ellipse cx={0} cy={0} rx={w / 2 + 6} ry={h / 2 + 6} fill={color} />
        {puffs.map((p, i) => <circle key={`i${i}`} cx={p.cx} cy={p.cy} r={p.r - 3.5} fill="#11131c" />)}
        <ellipse cx={0} cy={0} rx={w / 2 + 2.5} ry={h / 2 + 2.5} fill="#11131c" />
        {lines.map((l, i) => {
          const words = parse(l);
          return (
            <text key={i} x={0} y={(i - (lines.length - 1) / 2) * size * 1.12 + size * 0.36} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={size} letterSpacing={0.5}>
              {words.map((q, j) => <tspan key={j} fill={q.c}>{q.w}{j < words.length - 1 ? " " : ""}</tspan>)}
            </text>
          );
        })}
      </g>
    </g>
  );
};

/** Шлейф скорости: горизонтальные штрихи позади бегущего. */
export const Streaks: React.FC<{ t: number; x: number; y: number; dir?: number; color: string; k: number; n?: number; seed?: number }> = ({ t, x, y, dir = 1, color, k, n = 6, seed = 1 }) => {
  if (k <= 0.01) return null;
  return (
    <g opacity={k}>
      {Array.from({ length: n }, (_, i) => {
        const ph = ((t * 1.7 + i * 13 + seed * 7) % 20) / 20, yy = y - 150 + ((i * 53 + seed * 11) % 170), len = 60 + ((i * 29) % 70);
        const x0 = x - dir * (40 + ph * 140);
        return <line key={i} x1={x0} y1={yy} x2={x0 - dir * len} y2={yy} stroke={color} strokeWidth={3 + (i % 2)} strokeLinecap="round" opacity={(1 - ph) * 0.55} />;
      })}
    </g>
  );
};
