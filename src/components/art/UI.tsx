import React from "react";
import { AbsoluteFill, spring, useVideoConfig } from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { P } from "./common";
const { fontFamily } = loadFont("normal", { weights: ["700", "800", "900"], subsets: ["cyrillic", "latin"] });
export const FONT = fontFamily;
/** Плашка-тезис, y=240 (safe-зона). */
export const TopBadge: React.FC<{ text: string; f: number; paper?: boolean }> = ({ text, f, paper }) => {
  const { fps } = useVideoConfig();
  if (!text) return null;
  const k = spring({ frame: f, fps, config: { damping: 14, stiffness: 120 } });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 240, display: "flex", justifyContent: "center", transform: `scale(${1.4 - 0.4 * k})`, opacity: Math.min(1, k * 2) }}>
      <div style={{ fontFamily, fontWeight: 800, fontSize: 36, color: paper ? P.ink : P.white, background: paper ? "#F4EFE6" : P.graphite, border: `3px solid ${P.ink}`, borderRadius: 12, padding: "10px 28px", letterSpacing: 1.5, textTransform: "uppercase", boxShadow: "0 5px 0 rgba(0,0,0,.35)" }}>{text}</div>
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
export const Subtitles: React.FC<{ chunks: Chunk[]; t: number; hotColor?: string }> = ({ chunks, t, hotColor = P.red }) => {
  const c = chunks.find((x) => t >= x.a && t < x.b) ?? (t >= chunks[chunks.length - 1]?.b ? chunks[chunks.length - 1] : undefined);
  if (!c) return null;
  const age = Math.min(1, (t - c.a) * 9);
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 40, right: 40, top: 1400, transform: `translateY(-50%) scale(${0.9 + 0.1 * age})`, textAlign: "center", fontFamily, fontWeight: 900, fontSize: 56, lineHeight: 1.1, letterSpacing: -1, color: c.hot ? hotColor : "#fff", WebkitTextStroke: "10px #000", paintOrder: "stroke fill", textTransform: "uppercase" }}>{c.words}</div>
    </AbsoluteFill>
  );
};
export { CharacterEyes } from "./Max";
