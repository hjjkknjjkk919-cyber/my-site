/** Предметы MINDSET: линейная графика (золотистый/стальной контур, тёмная заливка). */
import React from "react";
import { random } from "remotion";
import { C, FONT, clamp, lerp, mixHex } from "./kit";

export const G = 330; // линия пола в координатах дорожки
const ST = { strokeWidth: 4, strokeLinejoin: "round" as const, strokeLinecap: "round" as const };

export const Brick: React.FC<{ x: number; y: number; op?: number }> = ({ x, y, op = 1 }) => (
  <rect x={x} y={y} width={38} height={17} rx={2} fill="#24160f" stroke="#d48a55" strokeWidth={3} opacity={op} />
);
export const Pile: React.FC<{ x: number; n?: number }> = ({ x, n = 6 }) => {
  const pos = [[0, 0], [40, 0], [80, 0], [20, -18], [60, -18], [40, -36]].slice(0, n);
  return <g>{pos.map(([dx, dy], i) => <Brick key={i} x={x + dx - 59} y={G - 17 + dy} />)}</g>;
};
export const Couch: React.FC<{ x: number }> = ({ x }) => (
  <g stroke={C.line} fill="#15120e" {...ST}>
    <rect x={x} y={214} width={28} height={110} rx={10} />
    <rect x={x} y={284} width={112} height={28} rx={9} />
    <line x1={x + 8} y1={314} x2={x + 8} y2={G} /><line x1={x + 102} y1={314} x2={x + 102} y2={G} />
  </g>
);
export const Stool: React.FC<{ x: number }> = ({ x }) => (
  <g stroke={C.line} fill="#15120e" {...ST}>
    <rect x={x - 28} y={284} width={56} height={10} rx={3} />
    <line x1={x - 18} y1={294} x2={x - 24} y2={G} /><line x1={x + 18} y1={294} x2={x + 24} y2={G} />
  </g>
);
export const DraftTable: React.FC<{ x: number; drafts: number }> = ({ x, drafts }) => (
  <g>
    <g stroke={C.line} fill="none" {...ST}>
      <line x1={x + 20} y1={G} x2={x + 60} y2={236} /><line x1={x + 120} y1={G} x2={x + 80} y2={236} />
    </g>
    <g transform={`translate(${x + 70} 222) rotate(-14)`}>
      <rect x={-78} y={-16} width={156} height={30} rx={3} fill="#e8e2d2" stroke={C.line} strokeWidth={3} />
      <text x={0} y={6} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={17} fill="#7a2420">DRAFT #{drafts}</text>
    </g>
  </g>
);
/** Скомканный лист. */
export const Paper: React.FC<{ x: number; y: number; r?: number }> = ({ x, y, r = 11 }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill="#e9e4d8" stroke="#8d877a" strokeWidth={2} />
    <path d={`M ${-r * 0.6} ${-r * 0.2} L ${-r * 0.1} ${r * 0.25} L ${r * 0.5} ${-r * 0.35} M ${-r * 0.3} ${r * 0.55} L ${r * 0.2} ${r * 0.1}`} stroke="#9b9586" strokeWidth={1.6} fill="none" />
  </g>
);
/** Куча скомканных листов: n штук, растёт вверх. */
export const PaperHeap: React.FC<{ x: number; n: number }> = ({ x, n }) => (
  <g>
    {Array.from({ length: n }, (_, k) => {
      const lv = random(`ph${k}`) * Math.min(1, (k + 4) / 50);
      return <Paper key={k} x={x + (random(`px${k}`) - 0.5) * 190 * (1 - lv * 0.75)} y={G - 11 - lv * 120} />;
    })}
  </g>
);
export const Phone: React.FC<{ on?: number }> = ({ on = 1 }) => (
  <g>
    <rect x={-8} y={-30} width={16} height={27} rx={3} fill="#121a26" stroke="#9fb4c7" strokeWidth={2} />
    <rect x={-5.5} y={-27} width={11} height={21} rx={1.5} fill="#d6e8ff" opacity={0.25 + 0.75 * on}
      style={{ filter: on > 0.1 ? `drop-shadow(0 0 ${10 * on}px #9cc8ff)` : undefined }} />
  </g>
);
/* ── спальня ── */
export const Room: React.FC = () => (
  <>
    <rect x={-400} y={-1600} width={1880} height={1930} fill="#0c1016" />
    <rect x={-400} y={G - 6} width={1880} height={6} fill="#141922" />
  </>
);
/** Окно: m — минуты с 22:00 (ночь → рассвет → день). */
export const Window: React.FC<{ x: number; m: number; id: string }> = ({ x, m, id }) => {
  const dawn = clamp((m - 440) / 90, 0, 1), day = clamp((m - 530) / 90, 0, 1);
  const top = day > 0 ? mixHex("#f08a4b", "#8ec5f0", day) : mixHex("#0b1630", "#f08a4b", dawn);
  const bot = day > 0 ? mixHex("#ffcf8a", "#cfe6f7", day) : mixHex("#101b33", "#ffcf8a", dawn);
  const sunY = lerp(268, 150, clamp((m - 470) / 110, 0, 1));
  return (
    <g>
      <defs>
        <linearGradient id={`sky${id}`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={top} /><stop offset="1" stopColor={bot} /></linearGradient>
        <clipPath id={`win${id}`}><rect x={x} y={110} width={150} height={140} /></clipPath>
      </defs>
      <rect x={x} y={110} width={150} height={140} fill={`url(#sky${id})`} />
      <g clipPath={`url(#win${id})`}>
        {m < 470 && <circle cx={x + 110} cy={145} r={13} fill="#e9eef5" opacity={1 - dawn} />}
        <circle cx={x + 70} cy={sunY} r={26} fill="#ffd27a" opacity={dawn} style={{ filter: "drop-shadow(0 0 18px #ffb347)" }} />
        <path d={`M ${x} 236 L ${x + 40} 214 L ${x + 80} 228 L ${x + 120} 206 L ${x + 150} 222 L ${x + 150} 250 L ${x} 250 Z`} fill="#0a0e14" opacity={0.85} />
      </g>
      <rect x={x} y={110} width={150} height={140} fill="none" stroke={C.line} strokeWidth={5} />
      <line x1={x + 75} y1={110} x2={x + 75} y2={250} stroke={C.line} strokeWidth={4} />
      <line x1={x} y1={180} x2={x + 150} y2={180} stroke={C.line} strokeWidth={4} />
      <polygon points={`${x},250 ${x + 150},250 ${x + 60},${G} ${x - 150},${G}`} fill="#ffcf8a" opacity={0.12 * dawn + 0.08 * day} />
    </g>
  );
};
export const Bed: React.FC<{ x: number }> = ({ x }) => (
  <g stroke="#8fa3b8" {...ST}>
    <rect x={x - 8} y={206} width={16} height={124} rx={5} fill="#151b25" />
    <rect x={x} y={270} width={280} height={26} rx={7} fill="#1a2130" />
    <line x1={x + 10} y1={296} x2={x + 10} y2={G} /><line x1={x + 270} y1={296} x2={x + 270} y2={G} />
    <ellipse cx={x + 40} cy={262} rx={32} ry={10} fill="#dfe6ee" stroke="#8fa3b8" strokeWidth={3} />
  </g>
);
export const Blanket: React.FC<{ x: number; op?: number }> = ({ x, op = 1 }) => (
  <rect x={x + 120} y={250} width={158} height={24} rx={10} fill="#2b3a52" stroke="#8fa3b8" strokeWidth={3} opacity={op} />
);
export const Nightstand: React.FC<{ x: number }> = ({ x }) => (
  <g stroke={C.line} fill="#15120e" {...ST}><rect x={x - 26} y={G - 66} width={52} height={66} rx={4} /><line x1={x - 18} y1={G - 36} x2={x + 18} y2={G - 36} /></g>
);
const hhmm = (m: number) => {
  const t = (22 * 60 + Math.floor(m)) % 1440;
  return `${String(Math.floor(t / 60)).padStart(2, "0")}:${String(t % 60).padStart(2, "0")}`;
};
/** Электронные часы; ring — звенит (мигает и трясётся). */
export const Clock: React.FC<{ x: number; y: number; m: number; ring?: boolean; f: number; note?: string }> = ({ x, y, m, ring, f, note }) => {
  const on = !ring || Math.floor(f / 4) % 2 === 0, j = ring ? (f % 2 ? 2.5 : -2.5) : 0;
  return (
    <g transform={`translate(${x + j} ${y})`}>
      <rect x={-46} y={-34} width={92} height={40} rx={6} fill="#090b0f" stroke="#6b7480" strokeWidth={3} />
      <text x={0} y={-3} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={30} fill={on ? "#ff4d4d" : "#5a1c1c"}
        style={{ filter: on ? "drop-shadow(0 0 6px #ff3b3b)" : undefined }}>{hhmm(m)}</text>
      {ring && <g stroke="#ff6b6b" strokeWidth={3} strokeLinecap="round">
        <line x1={-56} y1={-40} x2={-68} y2={-52} /><line x1={56} y1={-40} x2={68} y2={-52} /><line x1={-60} y1={-14} x2={-76} y2={-14} /><line x1={60} y1={-14} x2={76} y2={-14} />
      </g>}
      {note && <text x={-46} y={-48} textAnchor="start" fontFamily={FONT} fontWeight={700} fontSize={24} fill={C.red} stroke="#000" strokeWidth={5} paintOrder="stroke">{note}</text>}
    </g>
  );
};
export const Lamp: React.FC<{ x: number; y: number; on: number }> = ({ x, y, on }) => (
  <g>
    {on > 0 && <polygon points={`${x - 16},${y - 20} ${x + 16},${y - 20} ${x + 120},${G} ${x - 120},${G}`} fill="#ffcf8a" opacity={0.1 * on} />}
    <g stroke={C.line} {...ST}>
      <line x1={x} y1={y} x2={x} y2={y - 30} />
      <polygon points={`${x - 20},${y - 22} ${x + 20},${y - 22} ${x + 12},${y - 46} ${x - 12},${y - 46}`} fill={on > 0.5 ? "#ffd99a" : "#2a2418"}
        style={{ filter: on > 0.5 ? "drop-shadow(0 0 14px #ffc46b)" : undefined }} />
    </g>
  </g>
);
export const Desk: React.FC<{ x: number; w?: number }> = ({ x, w = 230 }) => (
  <g stroke={C.line} fill="#15120e" {...ST}>
    <rect x={x} y={G - 104} width={w} height={14} rx={3} />
    <line x1={x + 14} y1={G - 90} x2={x + 14} y2={G} /><line x1={x + w - 14} y1={G - 90} x2={x + w - 14} y2={G} />
  </g>
);
export const Laptop: React.FC<{ x: number; glow: number }> = ({ x, glow }) => (
  <g>
    <polygon points={`${x},${G - 104} ${x + 70},${G - 104} ${x + 70},${G - 108} ${x},${G - 108}`} fill="#9fb4c7" />
    <polygon points={`${x + 66},${G - 106} ${x + 84},${G - 168} ${x + 90},${G - 166} ${x + 72},${G - 104}`} fill="#1b2635" stroke="#9fb4c7" strokeWidth={2}
      style={{ filter: glow > 0 ? `drop-shadow(0 0 ${14 * glow}px #9cc8ff)` : undefined }} />
  </g>
);
export const Chair: React.FC<{ x: number }> = ({ x }) => (
  <g stroke={C.line} fill="#15120e" {...ST}>
    <rect x={x - 34} y={210} width={12} height={84} rx={4} />
    <rect x={x - 34} y={284} width={64} height={10} rx={3} />
    <line x1={x - 24} y1={294} x2={x - 28} y2={G} /><line x1={x + 20} y1={294} x2={x + 26} y2={G} />
  </g>
);
