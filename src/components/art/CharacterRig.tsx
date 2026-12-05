import React from "react";
import { DimaFace } from "../../train/GostOld";
import { INK, P } from "./common";
// Дима (DimaFace из «Электрички») + тело в куртке #3b4d63/#2a384a. Кости — вложенные <g>, суставы = начало координат группы, нахлёст 6px.
const JK = "#3b4d63", JK_SH = "#2a384a", PANTS = P.graphite;
const Seg: React.FC<{ len: number; w: number; color: string }> = ({ len, w, color }) => (
  <g>
    <line x1={0} y1={-6} x2={0} y2={len + 6} stroke={P.ink} strokeWidth={w + 7} strokeLinecap="round" />
    <line x1={0} y1={-6} x2={0} y2={len + 6} stroke={color} strokeWidth={w} strokeLinecap="round" />
    <line x1={w * 0.18} y1={0} x2={w * 0.18} y2={len} stroke="rgba(0,0,0,0.22)" strokeWidth={w * 0.4} strokeLinecap="round" />
  </g>
);
export const Hand: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <g>
    <circle cx={0} cy={4} r={20} fill={P.skin} {...INK} />
    {children}
    {/* пальцы — один path поверх предмета (сэндвич-хват) */}
    <path d="M-17 6 q0 -6 5 -6 q5 0 5 6 q0 -6 5 -6 q5 0 5 6 q0 -6 5 -6 q5 0 5 6 l0 14 q-3 10 -13 10 q-12 0 -12 -10 z" fill={P.skin} {...INK} strokeWidth={2.5} />
    <path d="M-17 12 q-8 2 -6 12 q3 6 8 0" fill={P.skin} {...INK} strokeWidth={2.5} />
  </g>
);
const Leg: React.FC<{ x: number; hip: number; kn: number }> = ({ x, hip, kn }) => (
  <g transform={`translate(${x} -200) rotate(${hip})`}>
    <Seg len={100} w={46} color={PANTS} />
    <g transform={`translate(0 100) rotate(${kn})`}>
      <Seg len={96} w={42} color={PANTS} />
      <g transform="translate(0 96)">
        <path d="M-22 -4 q-2 18 8 20 l40 0 q10 -2 6 -12 q-8 -8 -22 -8 z" fill="#463a30" {...INK} />
      </g>
    </g>
  </g>
);
const Arm: React.FC<{ x: number; sh: number; el: number; item?: React.ReactNode }> = ({ x, sh, el, item }) => (
  <g transform={`translate(${x} -325) rotate(${sh})`}>
    <Seg len={88} w={36} color={JK} />
    <g transform={`translate(0 88) rotate(${-Math.min(115, Math.max(0, el))})`}>
      <Seg len={82} w={32} color={JK} />
      <g transform="translate(0 86)"><Hand>{item}</Hand></g>
    </g>
  </g>
);
export type Pose = { sh?: number; el?: number; shB?: number; elB?: number; hip?: number; kn?: number; hipB?: number; knB?: number; lean?: number };
export type Face = { fear?: number; eyes?: number; look?: [number, number]; mouth?: "closed" | "open" | "o" | "grit" | "clench"; sweat?: number; tears?: number; tremble?: number };
export const Hero: React.FC<{ t: number; pose?: Pose; face?: Face; item?: React.ReactNode; x?: number; y?: number; s?: number; rot?: number; flip?: boolean; shake?: number; backpack?: boolean; breathe?: number }> = ({ t, pose = {}, face = {}, item, x = 0, y = 0, s = 1, rot = 0, flip, shake = 0, backpack, breathe = 1 }) => {
  const p = { sh: 6, el: 8, shB: -6, elB: 8, hip: 0, kn: 0, hipB: 0, knB: 0, lean: 0, ...pose };
  const bu = (t + 0.7) % 3.4;
  const blink = bu < 0.12 ? Math.sin((bu / 0.12) * Math.PI) : 0; // моргание 120 мс раз в ~3.4 с
  const eyes = (face.eyes ?? 1) * (1 - 0.96 * blink);
  const br = 1 + 0.02 * Math.sin(t * 3.2) * breathe;
  const sx = shake * Math.sin(t * 61) * 2.5, sy = shake * Math.cos(t * 47) * 2.5;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${flip ? -s : s} ${s})`}>
      {/* 3) задняя рука и спина */}
      <Arm x={-58} sh={p.shB} el={p.elB} />
      {backpack && <g><rect x={-86} y={-330} width={56} height={120} rx={14} fill={P.olive} {...INK} /><rect x={-80} y={-290} width={44} height={36} rx={8} fill="#4b5a44" {...INK_S} /></g>}
      <Leg x={-26} hip={p.hipB} kn={p.knB} />
      <Leg x={26} hip={p.hip} kn={p.kn} />
      <g transform={`rotate(${p.lean} 0 -200)`}>
        <g transform={`translate(${sx} ${sy})`}>
          <g transform={`translate(0 -200) scale(1 ${br}) translate(0 200)`}>
            {/* 4) торс, шея */}
            <path d="M-66 -330 Q-70 -200 -52 -178 L52 -178 Q70 -200 66 -330 Q0 -352 -66 -330 Z" fill={JK} {...INK} />
            <clipPath id="hero-torso"><path d="M-66 -330 Q-70 -200 -52 -178 L52 -178 Q70 -200 66 -330 Q0 -352 -66 -330 Z" /></clipPath>
            <rect x={14} y={-350} width={60} height={180} fill="rgba(0,0,0,0.22)" clipPath="url(#hero-torso)" />
            <path d="M0 -346 L0 -182" stroke={JK_SH} strokeWidth={4} />
            <rect x={-20} y={-362} width={40} height={30} rx={10} fill={P.skin} {...INK} />
          </g>
          {/* 5) голова: DimaFace целиком (глаза в clipPath внутри) */}
          <g transform="translate(0 -418) scale(0.3) translate(-540 -900)">
            <DimaFace t={t} fear={face.fear ?? 0.3} eyes={eyes} look={face.look ?? [0, 0]} mouth={face.mouth ?? "closed"} sweat={face.sweat ?? 0} tears={face.tears ?? 0} tremble={face.tremble ?? 0} />
          </g>
        </g>
        {/* 6) передняя рука + предмет */}
      </g>
      <g transform={`rotate(${p.lean} 0 -200)`}>
        <Arm x={58} sh={p.sh} el={p.el} item={item} />
      </g>
    </g>
  );
};
const INK_S = { ...INK, strokeWidth: 2.5 };
