import React from "react";
import { AbsoluteFill } from "remotion";
import { P, rnd } from "./common";
type Tone = "dawn" | "night" | "heat" | "fire" | "black";
const TONES: Record<Tone, [string, string, string]> = {
  dawn: ["#151A1F", "#2c3a44", "#0a0d10"],
  heat: ["#1d1a17", "#4a3a2a", "#0c0a08"],
  fire: ["#14110f", "#4a2d18", "#080606"],
  night: ["#0B0E13", "#1a2230", "#05070a"],
  black: ["#0A0D10", "#0A0D10", "#0A0D10"],
};
/** Тёмный сумрак: радиальное пятно света в центре + виньетка + пылинки. */
export const DarkSpotlightBg: React.FC<{ tone?: Tone; t: number; dust?: boolean; spot?: number }> = ({ tone = "dawn", t, dust = true, spot = 1 }) => {
  const [base, mid, edge] = TONES[tone];
  return (
    <AbsoluteFill style={{ background: base }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 62% 42% at 50% 46%, ${mid} 0%, ${base} ${70 * spot}%, ${edge} 100%)` }} />
      {dust && (
        <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}>
          {Array.from({ length: 26 }, (_, i) => {
            const x = (rnd(i) * 1080 + t * (10 + rnd(i + 9) * 22)) % 1080;
            const y = 300 + rnd(i + 3) * 1000 + Math.sin(t * 0.8 + i) * 14;
            return <circle key={i} cx={x} cy={y} r={1.5 + rnd(i + 5) * 2.2} fill="#f4efe6" opacity={0.09 + rnd(i + 7) * 0.12} />;
          })}
        </svg>
      )}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 48%, transparent 45%, rgba(0,0,0,0.65) 100%)" }} />
    </AbsoluteFill>
  );
};
/** Тетрадная бумага: тёплый фон и линии шаг 48px. */
export const NotebookPaperBg: React.FC = () => (
  <AbsoluteFill style={{ background: P.paper }}>
    <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
      {Array.from({ length: 41 }, (_, i) => (
        <line key={i} x1={0} x2={1080} y1={48 * i + 24} y2={48 * i + 24} stroke="rgba(26,24,23,0.12)" strokeWidth={2} />
      ))}
      <line x1={96} x2={96} y1={0} y2={1920} stroke="rgba(168,90,72,0.25)" strokeWidth={3} />
    </svg>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 65% at 50% 48%, transparent 55%, rgba(60,40,20,0.22) 100%)" }} />
  </AbsoluteFill>
);
