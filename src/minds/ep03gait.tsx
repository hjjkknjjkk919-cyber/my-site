/** Тест физичной походки для EP03: слева DISCIPLINE (1 шаг = 1 ступень, тяжёлый перенос веса),
 * справа OBSESSION (бег через ступень с фазой полёта). 8 с, 60 fps. Камера плавно следует за тазом. */
import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { FONT } from "../mindset/kit";
import { Rig, Shaft3, holdsFor, makeGait, walkPose, yL } from "./stairs3";

export const GAIT_FRAMES = 8 * 60;
const GD = (() => { const H = holdsFor(() => 1); return makeGait(H, 0.4, () => 1.5, 20, 0.4 + 19 / 1.5 + 0.7 / 1.5, { hip: 0.95, lift: 10, swing: [0.2, 0.8], lean: 12, arm: 26, elbow: 24 }); })();
const GO = (() => { const H = holdsFor(() => 2); return makeGait(H, 0.4, () => 1.3, 14, 0.4 + 13 / 1.3 + 0.7 / 1.3, { hip: 0.92, lift: 12, swing: [0.12, 0.74], bound: 0, lean: 24, arm: 38, elbow: 85, turn: [1.25, 0.3] }); })();

const Panel: React.FC<{ x0: number; ts: number; who: "dis" | "obs" }> = ({ x0, ts, who }) => {
  const g = who === "dis" ? GD : GO, col = who === "dis" ? "#4DA3FF" : "#EF4444";
  const p = walkPose(g, ts), c = walkPose(g, Math.max(0, ts - 0.25));
  const z = 2.1, cx = 80 + (c.x - 80) * 0.35, cy = c.y + 30;
  const k = Math.floor(-(cy + 900 / z) / 140) - 1, k1 = Math.ceil(-(cy - 900 / z) / 140) + 1;
  return (
    <g>
      <defs><clipPath id={`gp${who}`}><rect x={x0} y={0} width={540} height={1920} /></clipPath></defs>
      <g clipPath={`url(#gp${who})`}>
        <rect x={x0} y={0} width={540} height={1920} fill="#0a0e15" />
        <g transform={`translate(${x0 + 270} 1000) scale(${z}) translate(${-cx} ${-cy})`}>
          <Shaft3 ts={ts} k0={k} k1={k1} col={col} neon={1} lamp={1} flash={0} storm={0} />
          <Rig p={p} color={col} wear={who === "obs" ? "band" : null} />
        </g>
        <text x={x0 + 270} y={330} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={44} letterSpacing={3} fill={col} stroke="#05070a" strokeWidth={8} paintOrder="stroke">{who === "dis" ? "DISCIPLINE" : "OBSESSION"}</text>
        <text x={x0 + 270} y={380} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={28} fill="#8d99a6">{who === "dis" ? "1 STEP = 1 STAIR" : "2 STAIRS PER STRIDE"}</text>
      </g>
    </g>
  );
};
export const Ep03Gait: React.FC = () => {
  const ts = useCurrentFrame() / 60;
  return (
    <AbsoluteFill style={{ background: "#05070a" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs><radialGradient id="lampG" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#dfe8ff" stopOpacity={0.5} /><stop offset="1" stopColor="#dfe8ff" stopOpacity={0} /></radialGradient></defs>
        <Panel x0={0} ts={ts} who="dis" />
        <Panel x0={540} ts={ts} who="obs" />
        <rect x={538} y={0} width={4} height={1920} fill="#1c2430" />
      </svg>
    </AbsoluteFill>
  );
};
/** Контактный лист поз: 4×4 клетки, в каждой — поза в момент t0 + n·dt крупно (для проверки стоп/коленей). */
export const Ep03Sheet: React.FC<{ who: "dis" | "obs"; t0: number; dt: number }> = ({ who, t0, dt }) => {
  const g = who === "dis" ? GD : GO, col = who === "dis" ? "#4DA3FF" : "#EF4444";
  return (
    <AbsoluteFill style={{ background: "#05070a" }}>
      <svg width={1080} height={1920} viewBox="0 0 1080 1920">
        <defs><radialGradient id="lampG" cx="0.5" cy="0.5" r="0.5"><stop offset="0" stopColor="#dfe8ff" stopOpacity={0.5} /><stop offset="1" stopColor="#dfe8ff" stopOpacity={0} /></radialGradient></defs>
        {Array.from({ length: 16 }, (_, n) => {
          const ts = t0 + n * dt, p = walkPose(g, ts), cx0 = (n % 4) * 270, cy0 = Math.floor(n / 4) * 480;
          const z = 1.6, k = Math.floor(-(p.y + 300) / 140) - 1, k1 = Math.ceil(-(p.y - 300) / 140) + 1;
          return (
            <g key={n}>
              <defs><clipPath id={`sc${n}`}><rect x={cx0} y={cy0} width={268} height={478} /></clipPath></defs>
              <g clipPath={`url(#sc${n})`}>
                <rect x={cx0} y={cy0} width={270} height={480} fill="#0a0e15" />
                <g transform={`translate(${cx0 + 135} ${cy0 + 250}) scale(${z}) translate(${-p.x} ${-p.y})`}>
                  <Shaft3 ts={ts} k0={k} k1={k1} col={col} neon={1} lamp={0} flash={0} storm={0} />
                  <Rig p={p} color={col} glow={0} wear={who === "obs" ? "band" : null} />
                </g>
                <text x={cx0 + 10} y={cy0 + 30} fontFamily={FONT} fontSize={24} fill="#8d99a6">{ts.toFixed(2)}</text>
              </g>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
export { yL };
