/** Общие помощники эпизодов MINDSET: фазы циклов, лица во времени, контактные тени, кровь. */
import React from "react";
import { Emo, Pose, clamp, lerp, track } from "./kit";
import { G } from "./props";

export type K = [number, Pose];
/** Фаза цикла (0..1) → поза по сплайну через ключи. */
export const seg = (u: number, keys: K[]): Pose => track(u, keys);
export const idxAt = (st: number[], f: number) => { for (let k = st.length - 1; k >= 0; k--) if (f >= st[k]) return k; return -1; };
export const BLOOD = "#B3121B";
/** Плавный переход между состояниями лица. */
export const mixEmo = (a: Emo, b: Emo, k: number): Emo => {
  const out: Emo = {};
  const keys = new Set([...Object.keys(a), ...Object.keys(b)]) as Set<keyof Emo>;
  keys.forEach((q) => { out[q] = lerp(a[q] ?? (q === "lid" ? 0.08 : 0), b[q] ?? (q === "lid" ? 0.08 : 0), clamp(k, 0, 1)); });
  return out;
};
/** Состояния по времени: [кадр, лицо] — между соседними плавно за fade кадров. */
export const emoAt = (f: number, keys: [number, Emo][], fade = 6): Emo => {
  let k = 0;
  for (let i = 0; i < keys.length; i++) if (f >= keys[i][0]) k = i;
  if (k === 0 || f - keys[k][0] >= fade) return keys[k][1];
  return mixEmo(keys[k - 1][1], keys[k][1], (f - keys[k][0]) / fade);
};
export const CShadow: React.FC<{ x: number; w: number; op?: number; y?: number }> = ({ x, w, op = 0.45, y = G }) => (
  <ellipse cx={x} cy={y + 2} rx={w / 2} ry={Math.max(4, w * 0.08)} fill="url(#csh)" opacity={op} />
);
export const ShadowDefs: React.FC = () => (
  <defs><radialGradient id="csh"><stop offset="0" stopColor="#000" stopOpacity={1} /><stop offset="1" stopColor="#000" stopOpacity={0} /></radialGradient></defs>
);
/** Капли крови с кисти: from(t0) → точка кисти; падают и остаются пятнами на полу y. */
export const BloodDrops: React.FC<{ f: number; times: number[]; at: (t0: number) => { x: number; y: number }; y?: number; seed?: string }> = ({ f, times, at, y = G, seed = "bd" }) => (
  <g>
    {times.map((t0, k) => {
      const a = f - t0;
      if (a < 0) return null;
      const h = at(t0), yy = h.y + 6 + 0.45 * a * a;
      return yy < y ? <circle key={k} cx={h.x} cy={yy} r={2.2} fill={BLOOD} />
        : <ellipse key={k} cx={h.x} cy={y + 1.5} rx={3 + 2 * ((k * 37) % 10) / 10} ry={1.5} fill={BLOOD} opacity={0.8} />;
    })}
  </g>
);
