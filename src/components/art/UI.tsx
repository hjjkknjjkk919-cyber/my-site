import React from "react";
import { AbsoluteFill, spring, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Oswald";
import { P } from "./common";
const { fontFamily } = loadFont();
export const FONT = fontFamily;
/** Плашка-тезис, y=240 (safe-зона). */
export const TopBadge: React.FC<{ text: string; f: number; paper?: boolean }> = ({ text, f, paper }) => {
  const { fps } = useVideoConfig();
  if (!text) return null;
  const k = spring({ frame: f, fps, config: { damping: 14, stiffness: 120 } });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 240, display: "flex", justifyContent: "center", transform: `scale(${1.4 - 0.4 * k})`, opacity: Math.min(1, k * 2) }}>
      <div style={{ fontFamily, fontWeight: 700, fontSize: 40, color: paper ? P.ink : P.white, background: paper ? "#F4EFE6" : P.graphite, border: `3px solid ${P.ink}`, borderRadius: 12, padding: "10px 28px", letterSpacing: 1.5, textTransform: "uppercase", boxShadow: "0 5px 0 rgba(0,0,0,.35)" }}>{text}</div>
    </div>
  );
};
export type Chunk = { words: string; hot: boolean; a: number; b: number };
/** Разбивка реплики на чанки по 2–4 слова; [СКОБКИ] — ударные. Тайминг пропорционален длине. */
export const makeChunks = (text: string, dur: number): Chunk[] => {
  const toks: { w: string; hot: boolean }[] = [];
  let hot = false;
  for (const raw of text.split(/\s+/)) {
    let w = raw;
    if (w.startsWith("[")) hot = true;
    const end = w.includes("]");
    toks.push({ w: w.replace(/[\[\]]/g, ""), hot });
    if (end) hot = false;
  }
  const out: { words: string; hot: boolean }[] = [];
  let cur: typeof toks = [];
  const flush = () => { if (cur.length) out.push({ words: cur.map((c) => c.w).join(" "), hot: cur.some((c) => c.hot) }); cur = []; };
  for (const tk of toks) {
    if (cur.length && (cur.length >= 3 || cur[0].hot !== tk.hot || /[.:?!—]$/.test(cur[cur.length - 1].w))) flush();
    cur.push(tk);
  }
  flush();
  const total = out.reduce((s, c) => s + c.words.length + 3, 0);
  let acc = 0;
  return out.map((c) => { const a = (acc / total) * dur; acc += c.words.length + 3; return { ...c, a, b: (acc / total) * dur }; });
};
/** Ударные субтитры, y=1400, 60px, обводка 12px. */
export const Subtitles: React.FC<{ chunks: Chunk[]; t: number; hotColor?: string }> = ({ chunks, t, hotColor = P.amber }) => {
  const c = chunks.find((x) => t >= x.a && t < x.b) ?? (t >= chunks[chunks.length - 1]?.b ? chunks[chunks.length - 1] : undefined);
  if (!c) return null;
  const age = Math.min(1, (t - c.a) * 9);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 90, right: 90, top: 1400, transform: `translateY(-50%) scale(${0.9 + 0.1 * age})`, textAlign: "center", fontFamily, fontWeight: 700, fontSize: 60, lineHeight: 1.1, color: c.hot ? hotColor : "#fff", WebkitTextStroke: "12px #000", paintOrder: "stroke fill", textTransform: "uppercase" }}>{c.words}</div>
    </AbsoluteFill>
  );
};
export const CharacterEyes: React.FC<{ cx: number; cy: number; id: string; w?: number; h?: number; look?: [number, number]; lid?: number; iris?: string; veins?: boolean }> = ({ cx, cy, id, w = 46, h = 30, look = [0, 0], lid = 0.35, iris = "#4A3525", veins }) => {
  const d = `M${cx - w / 2} ${cy} Q${cx} ${cy - h} ${cx + w / 2} ${cy} Q${cx} ${cy + h * 0.8} ${cx - w / 2} ${cy} Z`;
  const px = cx + look[0] * w * 0.2, py = cy + look[1] * h * 0.2;
  return (
    <g>
      <clipPath id={id}><path d={d} /></clipPath>
      <path d={d} fill="#fff" />
      <g clipPath={`url(#${id})`}>
        {veins && <path d={`M${cx - w / 2} ${cy} l12 -4 M${cx + w / 2} ${cy} l-12 5 M${cx - 6} ${cy - h * 0.5} l2 10`} stroke="#c33" strokeWidth={1.4} />}
        <circle cx={px} cy={py} r={h * 0.45} fill={iris} />
        <circle cx={px} cy={py} r={h * 0.22} fill="#111" />
        <circle cx={px + h * 0.14} cy={py - h * 0.14} r={2.5} fill="#fff" />
        <rect x={cx - w / 2 - 2} y={cy - h - 2} width={w + 4} height={(h * 1.3) * lid + h * 0.0} fill={P.skin} />
        <line x1={cx - w / 2 - 2} x2={cx + w / 2 + 2} y1={cy - h + h * 1.3 * lid} y2={cy - h + h * 1.3 * lid} stroke={P.ink} strokeWidth={3} />
      </g>
      <path d={d} fill="none" stroke={P.ink} strokeWidth={3} strokeLinejoin="round" />
    </g>
  );
};
