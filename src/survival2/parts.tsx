import React from "react";
import { P, INK, INK_S, INK_L, rnd, clamp } from "../components/art/common";
import { FONT } from "../components/art/UI";
export const Cross: React.FC<{ x: number; y: number; s?: number; k?: number }> = ({ x, y, s = 60, k = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${0.6 + 0.4 * k})`} opacity={clamp(k * 3)}>
    <line x1={-s / 2} y1={-s / 2} x2={s / 2} y2={s / 2} stroke={P.ink} strokeWidth={s * 0.3} strokeLinecap="round" />
    <line x1={s / 2} y1={-s / 2} x2={-s / 2} y2={s / 2} stroke={P.ink} strokeWidth={s * 0.3} strokeLinecap="round" />
    <line x1={-s / 2} y1={-s / 2} x2={s / 2} y2={s / 2} stroke={P.red} strokeWidth={s * 0.2} strokeLinecap="round" />
    <line x1={s / 2} y1={-s / 2} x2={-s / 2} y2={s / 2} stroke={P.red} strokeWidth={s * 0.2} strokeLinecap="round" />
  </g>
);
export const Check: React.FC<{ x: number; y: number; s?: number; k?: number }> = ({ x, y, s = 60, k = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${0.6 + 0.4 * k})`} opacity={clamp(k * 3)}>
    <path d={`M${-s / 2} 0 L${-s / 6} ${s / 2.4} L${s / 2} ${-s / 2.2}`} fill="none" stroke={P.ink} strokeWidth={s * 0.3} strokeLinecap="round" strokeLinejoin="round" />
    <path d={`M${-s / 2} 0 L${-s / 6} ${s / 2.4} L${s / 2} ${-s / 2.2}`} fill="none" stroke="#4d9a5a" strokeWidth={s * 0.18} strokeLinecap="round" strokeLinejoin="round" />
  </g>
);
export const Skull: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M-34 4 Q-40 -40 0 -44 Q40 -40 34 4 Q30 14 20 14 L20 30 L-20 30 L-20 14 Q-30 14 -34 4 Z" fill={P.white} {...INK} />
    <circle cx={-14} cy={-6} r={9} fill={P.ink} /><circle cx={14} cy={-6} r={9} fill={P.ink} />
    <path d="M-6 10 L0 2 L6 10 Z" fill={P.ink} />
    <path d="M-10 30 V16 M0 30 V16 M10 30 V16" stroke={P.ink} strokeWidth={3} />
  </g>
);
export const Label: React.FC<{ x: number; y: number; text: string; size?: number; color?: string; anchor?: "start" | "middle" | "end"; o?: number }> = ({ x, y, text, size = 34, color = P.ink, anchor = "middle", o = 1 }) => (
  <text x={x} y={y} textAnchor={anchor} fontFamily={FONT} fontWeight={700} fontSize={size} fill={color} opacity={o} style={{ textTransform: "uppercase" }}>{text}</text>
);
export const Fire: React.FC<{ x: number; y: number; t: number; s?: number; out?: number }> = ({ x, y, t, s = 1, out = 0 }) => {
  const f = (1 - out) * s;
  return (
    <g transform={`translate(${x} ${y})`}>
      <ellipse cx={0} cy={6} rx={90 * s} ry={16 * s} fill="#2b2420" {...INK_S} />
      {[-52, -20, 18, 50].map((px, i) => <ellipse key={i} cx={px * s} cy={0} rx={22 * s} ry={14 * s} fill="#6b6259" {...INK_S} />)}
      <g transform={`scale(${f}) `}>
        <path d={`M-60 0 Q-70 -${70 + 8 * Math.sin(t * 9)} -20 -${120 + 14 * Math.sin(t * 7)} 0 -${170 + 18 * Math.sin(t * 8 + 1)} Q40 -${110 + 10 * Math.sin(t * 10)} 62 0 Z`} fill={P.terra} {...INK} />
        <path d={`M-34 0 Q-38 -${50 + 6 * Math.sin(t * 11)} -4 -${88 + 12 * Math.sin(t * 9 + 2)} 0 -${120 + 14 * Math.sin(t * 7 + 1)} Q26 -${70 + 8 * Math.sin(t * 8)} 34 0 Z`} fill={P.amber} {...INK_S} />
        <path d={`M-14 0 Q-14 -30 0 -52 Q14 -30 14 0 Z`} fill="#f9d77a" />
      </g>
    </g>
  );
};
export const Rain: React.FC<{ t: number; amount?: number; slant?: number; o?: number }> = ({ t, amount = 70, slant = 90, o = 0.5 }) => (
  <g opacity={o}>
    {Array.from({ length: amount }, (_, i) => {
      const x = rnd(i) * 1300 - 100 + ((t * 1400 * (0.8 + rnd(i + 1) * 0.5)) % 1) * 0;
      const y = ((rnd(i + 2) * 2200 + t * (1500 + rnd(i + 3) * 700)) % 2200) - 150;
      return <line key={i} x1={x} y1={y} x2={x - slant * 0.22} y2={y + 70} stroke="#9fb4c8" strokeWidth={3} strokeLinecap="round" />;
    })}
  </g>
);
export const Viper: React.FC<{ x: number; y: number; s?: number; strike?: number; flip?: boolean; headOnly?: boolean }> = ({ x, y, s = 1, strike = 0, flip, headOnly }) => (
  <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
    {!headOnly && (
      <g>
        <path d="M-120 20 Q-150 -20 -100 -30 Q-40 -40 -30 0 Q-20 40 40 30 Q100 20 90 -20" fill="none" stroke={P.ink} strokeWidth={50} strokeLinecap="round" />
        <path d="M-120 20 Q-150 -20 -100 -30 Q-40 -40 -30 0 Q-20 40 40 30 Q100 20 90 -20" fill="none" stroke="#8a7a62" strokeWidth={42} strokeLinecap="round" />
        <path d="M-120 20 Q-150 -20 -100 -30 Q-40 -40 -30 0 Q-20 40 40 30 Q100 20 90 -20" fill="none" stroke="#4a3f33" strokeWidth={8} strokeDasharray="14 18" strokeLinecap="round" />
      </g>
    )}
    <g transform={`translate(${90 + strike * 60} ${-20 - strike * 6}) rotate(${-10 + strike * 10})`}>
      <path d="M-10 -22 Q30 -34 54 -6 Q56 18 30 20 Q-6 22 -14 14 Z" fill="#8a7a62" {...INK} />
      <path d="M52 8 l24 6 l-24 2" fill="#c0463f" {...INK_S} />
      <path d="M44 14 l4 20 M36 16 l2 18" stroke={P.white} strokeWidth={4} strokeLinecap="round" />
      <ellipse cx={26} cy={-6} rx={8} ry={6} fill="#e5c250" {...INK_S} /><ellipse cx={26} cy={-6} rx={2} ry={5} fill={P.ink} />
    </g>
  </g>
);
export const Rat: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M-80 0 Q-150 20 -170 70 Q-180 100 -150 96" fill="none" stroke="#b9908a" strokeWidth={9} strokeLinecap="round" />
    <ellipse cx={0} cy={0} rx={90} ry={46} fill="#7b756c" {...INK} />
    <path d="M70 -20 Q130 -30 150 6 Q130 34 70 30 Z" fill="#8c867b" {...INK} />
    <circle cx={86} cy={-26} r={14} fill="#c79a96" {...INK_S} />
    <circle cx={118} cy={-4} r={5} fill={P.ink} />
    <circle cx={150} cy={8} r={6} fill="#c79a96" {...INK_S} />
    <path d="M148 14 l30 4 M146 20 l28 14" stroke={P.ink} strokeWidth={2} />
    <ellipse cx={-14} cy={30} rx={50} ry={16} fill="rgba(0,0,0,0.2)" />
  </g>
);
export const Larva: React.FC<{ x: number; y: number; rot?: number; s?: number; w?: number; head?: boolean }> = ({ x, y, rot = 0, s = 1, w = 0, head = true }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    {[0, 1, 2, 3, 4].map((i) => <ellipse key={i} cx={i * 17 - 34} cy={0} rx={13 * (1 - 0.1 * Math.abs(i - 2)) * (1 + 0.1 * w * (i % 2 ? 1 : -1))} ry={14 - 0.8 * Math.abs(i - 2)} fill="#efe6cf" {...INK_S} />)}
    {head && <circle cx={50} cy={0} r={8} fill="#5b4632" {...INK_S} />}
  </g>
);
export const Radio: React.FC<{ blink?: number; s?: number }> = ({ blink = 1, s = 1 }) => (
  <g transform={`scale(${s})`}>
    <line x1={-6} y1={-20} x2={-10} y2={-76} stroke={P.ink} strokeWidth={6} strokeLinecap="round" />
    <rect x={-22} y={-22} width={44} height={70} rx={9} fill={P.graphite} {...INK} />
    <rect x={-14} y={-14} width={28} height={18} rx={3} fill="#6c8a6a" {...INK_S} />
    <circle cx={0} cy={26} r={9} fill={P.red} opacity={0.55 + 0.45 * blink} {...INK_S} />
    <text x={0} y={46} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={9} fill={P.white}>SOS</text>
  </g>
);
export const Bottle: React.FC<{ wob?: number }> = ({ wob = 0 }) => (
  <g>
    <rect x={-22} y={-60} width={44} height={110} rx={14} fill="rgba(244,239,230,0.35)" {...INK} />
    <rect x={-8} y={-76} width={16} height={18} rx={4} fill={P.blue} {...INK_S} />
    <path d={`M-19 -10 Q-8 ${-16 + wob} 0 -10 Q10 ${-4 - wob} 19 -10 L19 40 Q19 48 10 48 L-10 48 Q-19 48 -19 40 Z`} fill="#e3c04a" opacity={0.95} />
  </g>
);
export const Rock: React.FC<{ x: number; y: number; w: number; h: number; c?: string }> = ({ x, y, w, h, c = "#5a554d" }) => (
  <g transform={`translate(${x} ${y})`}>
    <path d={`M${-w / 2} 0 Q${-w / 2} ${-h} ${-w * 0.15} ${-h} Q${w * 0.3} ${-h * 1.1} ${w / 2} 0 Z`} fill={c} {...INK_L} />
    <path d={`M${w * 0.1} ${-h * 0.9} Q${w * 0.4} ${-h * 0.8} ${w / 2 - 6} -4 L${w * 0.15} 0 Z`} fill="rgba(0,0,0,0.22)" />
  </g>
);
