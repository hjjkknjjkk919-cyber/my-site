import React from "react";
import { K, KS } from "../components/art/Max";

/** Детали тропического острова: пальмы, листья, папоротники, лианы, камушки, ракушки, краб, самодельная палатка, плавник, кокосы. */
const INK = "#1A1817";
const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export const G = { deep: "#141C14", back: "#1C281C", mid: "#2A3A25", leaf: "#3B4F2E", leafLt: "#56693C", hi: "#76884C", trunk: "#4A3B2C", trunkDk: "#2E241A", sand: "#B39A6B", sandDk: "#7E6A48", tarp: "#3F5C6E", tarpDk: "#2A3F4D", crab: "#C2502E", crabDk: "#7E2E1A" };

/** Лист (банан/монстера): средняя жилка + боковые жилки. Растёт вверх по −y. */
export const Leaf: React.FC<{ x: number; y: number; len: number; w?: number; rot?: number; c?: string; vein?: string; split?: boolean; edge?: string }> = ({ x, y, len, w = len * 0.32, rot = 0, c = G.leaf, vein = "rgba(10,16,8,0.45)", split, edge }) => {
  const d = `M0 0 C${w} ${-len * 0.25} ${w * 0.9} ${-len * 0.78} 0 ${-len} C${-w * 0.9} ${-len * 0.78} ${-w} ${-len * 0.25} 0 0 Z`;
  const veins = Array.from({ length: 7 }, (_, i) => { const u = 0.15 + i * 0.11, yy = -len * u, ww = w * 0.85 * Math.sin(Math.PI * (0.2 + u * 0.8)); return `M0 ${yy} q${ww * 0.6} ${-len * 0.03} ${ww} ${-len * 0.09} M0 ${yy} q${-ww * 0.6} ${-len * 0.03} ${-ww} ${-len * 0.09}`; }).join(" ");
  const cuts = split ? Array.from({ length: 4 }, (_, i) => { const yy = -len * (0.3 + i * 0.15); return `M${w * 0.9} ${yy} L${w * 0.35} ${yy + 6} M${-w * 0.9} ${yy - 8} L${-w * 0.35} ${yy - 2}`; }).join(" ") : "";
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`}>
      <path d={d} fill={c} stroke={INK} strokeWidth={2.2} strokeLinejoin="round" />
      <path d={`M0 0 L0 ${-len * 0.97}`} stroke={vein} strokeWidth={2.4} />
      <path d={veins} fill="none" stroke={vein} strokeWidth={1.4} />
      {split && <path d={cuts} stroke={INK} strokeWidth={2.4} strokeLinecap="round" />}
      {edge && <path d={`M0 0 C${w} ${-len * 0.25} ${w * 0.9} ${-len * 0.78} 0 ${-len}`} fill="none" stroke={edge} strokeWidth={3} opacity={0.8} />}
    </g>
  );
};

/** Пальмовая ветвь: дуга + десятки листочков по обе стороны. dir 1 вправо, −1 влево. */
export const Frond: React.FC<{ x: number; y: number; L: number; dir: number; up?: number; droop?: number; c?: string; t?: number; seed?: number }> = ({ x, y, L, dir, up = 0.35, droop = 0.55, c = G.leaf, t = 0, seed = 0 }) => {
  const sway = Math.sin(t * 1.3 + seed) * 0.03;
  const P = (u: number): [number, number] => [x + dir * L * u, y - L * up * Math.sin(Math.PI * u * 0.85) + L * (droop + sway) * u * u];
  const N = 22, parts: string[] = [];
  for (let i = 1; i <= N; i++) {
    const u = i / N, [px, py] = P(u), [qx, qy] = P(u - 0.01);
    const tx = px - qx, ty = py - qy, l = Math.hypot(tx, ty) || 1, nx = -ty / l, ny = tx / l;
    const ln = L * 0.2 * (1 - 0.65 * u) * (0.85 + 0.3 * rnd(seed + i));
    for (const sd of [1, -1]) {
      const ex = px + nx * ln * sd + (tx / l) * ln * 0.35, ey = py + ny * ln * sd + (ty / l) * ln * 0.35 + ln * 0.45;
      parts.push(`M${px.toFixed(1)} ${py.toFixed(1)} Q${((px + ex) / 2 + nx * 3 * sd).toFixed(1)} ${((py + ey) / 2).toFixed(1)} ${ex.toFixed(1)} ${ey.toFixed(1)}`);
    }
  }
  const spine = Array.from({ length: 13 }, (_, i) => P(i / 12)).map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
  return (
    <g>
      <path d={parts.join(" ")} fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round" />
      <path d={parts.join(" ")} fill="none" stroke={c} strokeWidth={4.2} strokeLinecap="round" />
      <path d={spine} fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />
      <path d={spine} fill="none" stroke="#6E6A3A" strokeWidth={2.4} strokeLinecap="round" />
    </g>
  );
};

/** Пальма: изогнутый ствол с кольцами, кокосы, 7 ветвей. */
export const Palm: React.FC<{ x: number; y: number; h: number; lean?: number; t?: number; c?: string; trunk?: string; seed?: number; rim?: string; fs?: number }> = ({ x, y, h, lean = 60, t = 0, c = G.leaf, trunk = G.trunk, seed = 0, rim, fs = 1 }) => {
  const cx = x + lean, cy = y - h, w0 = h * 0.07, w1 = h * 0.04;
  const T = `M${x - w0} ${y} Q${x + lean * 0.2 - w0} ${y - h * 0.6} ${cx - w1} ${cy} L${cx + w1} ${cy} Q${x + lean * 0.2 + w0} ${y - h * 0.6} ${x + w0} ${y} Z`;
  const rings = Array.from({ length: 14 }, (_, i) => { const u = (i + 1) / 15, mx = (1 - u) * (1 - u) * x + 2 * (1 - u) * u * (x + lean * 0.2) + u * u * cx, my = y - h * u, ww = w0 + (w1 - w0) * u; return `M${(mx - ww).toFixed(1)} ${my.toFixed(1)} q${ww} ${5} ${ww * 2} 0`; }).join(" ");
  return (
    <g>
      <path d={T} fill={trunk} stroke={INK} strokeWidth={3} strokeLinejoin="round" />
      <path d={rings} fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={2} />
      {rim && <path d={`M${x + w0} ${y} Q${x + lean * 0.2 + w0} ${y - h * 0.6} ${cx + w1} ${cy}`} fill="none" stroke={rim} strokeWidth={3} opacity={0.8} />}
      {[[-10, 6], [8, 10], [0, 16]].map(([dx, dy], i) => <circle key={i} cx={cx + dx} cy={cy + dy} r={h * 0.028} fill="#5A4A2A" stroke={INK} strokeWidth={2} />)}
      {[[-1, 0.5, 0.6], [1, 0.45, 0.6], [-1, 0.2, 0.9], [1, 0.25, 0.85], [-1, 0.75, 0.35], [1, 0.7, 0.4], [1, 0.05, 1.1]].map(([dir, up, dr], i) => (
        <Frond key={i} x={cx} y={cy} L={h * fs * (0.55 + 0.12 * rnd(seed + i))} dir={dir} up={up} droop={dr} c={c} t={t} seed={seed + i * 3} />
      ))}
    </g>
  );
};

/** Папоротник: несколько арочных вай с листочками. */
export const Fern: React.FC<{ x: number; y: number; s?: number; c?: string; seed?: number }> = ({ x, y, s = 1, c = G.leafLt, seed = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[-1.2, -0.6, -0.15, 0.3, 0.8, 1.3].map((a, i) => <Frond key={i} x={0} y={0} L={110 + 30 * rnd(seed + i)} dir={a < 0 ? -1 : 1} up={1.1 - Math.abs(a) * 0.55} droop={0.5 + Math.abs(a) * 0.3} c={c} seed={seed + i * 5} />)}
  </g>
);

/** Лиана сверху вниз с листиками. */
export const Vine: React.FC<{ x: number; y0: number; y1: number; t?: number; seed?: number }> = ({ x, y0, y1, t = 0, seed = 0 }) => {
  const sw = Math.sin(t * 0.9 + seed) * 8;
  const d = `M${x} ${y0} C${x + 30 + sw} ${y0 + (y1 - y0) * 0.35} ${x - 26 + sw} ${y0 + (y1 - y0) * 0.65} ${x + sw} ${y1}`;
  return (
    <g>
      <path d={d} fill="none" stroke={INK} strokeWidth={6} />
      <path d={d} fill="none" stroke="#4E5A2E" strokeWidth={3} />
      {Array.from({ length: 6 }, (_, i) => { const u = (i + 1) / 7, yy = y0 + (y1 - y0) * u, xx = x + sw * u + Math.sin(u * Math.PI * 2) * 14; return <Leaf key={i} x={xx} y={yy} len={26} rot={i % 2 ? 120 : -120} c={G.leafLt} />; })}
    </g>
  );
};

/** Стена джунглей: дальний силуэт крон в дымке, стволы, большие листья, папоротники, лианы. */
export const JungleWall: React.FC<{ y0: number; y1: number; t?: number; seed?: number; light?: string }> = ({ y0, y1, t = 0, seed = 0, light }) => {
  const H = y1 - y0;
  const crown = (yy: number, amp: number, s: number) => "M-40 " + (y1 + 40) + " L-40 " + yy + " " + Array.from({ length: 12 }, (_, i) => { const x = i * 100; return `Q${x + 50} ${yy - amp * (0.6 + rnd(s + i) * 0.8)} ${x + 100} ${yy - amp * 0.2 * rnd(s + i + 9)}`; }).join(" ") + ` L1120 ${y1 + 40} Z`;
  return (
    <g>
      <path d={crown(y0 + H * 0.12, 70, seed)} fill="#263022" />
      <path d={`M0 ${y0} L1080 ${y0} L1080 ${y1} L0 ${y1} Z`} fill="#8A6A55" opacity={0.08} />
      <path d={crown(y0 + H * 0.28, 60, seed + 20)} fill={G.back} />
      {Array.from({ length: 7 }, (_, i) => { const x = 60 + i * 160 + rnd(seed + i) * 60; return <path key={i} d={`M${x} ${y1} C${x + 10} ${y0 + H * 0.7} ${x - 14} ${y0 + H * 0.45} ${x + 6} ${y0 + H * 0.25}`} stroke="#1A1510" strokeWidth={14 + rnd(i) * 10} fill="none" />; })}
      <path d={crown(y0 + H * 0.46, 50, seed + 40)} fill={G.mid} stroke={INK} strokeWidth={2} />
      {Array.from({ length: 4 }, (_, i) => <Vine key={i} x={140 + i * 250 + rnd(seed + i) * 60} y0={y0 + H * 0.2} y1={y0 + H * (0.6 + rnd(i + 2) * 0.25)} t={t} seed={seed + i} />)}
      {Array.from({ length: 16 }, (_, i) => { const x = rnd(seed + i * 3) * 1080, yy = y0 + H * (0.62 + rnd(seed + i * 5) * 0.38); return <Leaf key={i} x={x} y={yy} len={90 + rnd(i) * 90} rot={-60 + rnd(seed + i + 1) * 120} c={i % 3 ? G.leaf : G.leafLt} split={i % 4 === 0} edge={light} />; })}
      {Array.from({ length: 5 }, (_, i) => <Fern key={i} x={100 + i * 220 + rnd(seed + i + 7) * 60} y={y1} s={0.7 + rnd(i) * 0.4} seed={seed + i * 7} />)}
    </g>
  );
};

/** Камушки: эллипсы разных оттенков с бликом. */
export const Pebbles: React.FC<{ x: number; y: number; w: number; n?: number; seed?: number; light?: string }> = ({ x, y, w, n = 14, seed = 0, light }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const px = x + rnd(seed + i) * w, py = y + rnd(seed + i + 50) * 30, r = 5 + rnd(seed + i + 90) * 10;
      const c = ["#6B6660", "#8A847A", "#55514B", "#A09A8C"][i % 4];
      return (
        <g key={i}>
          <ellipse cx={px + 2} cy={py + r * 0.45} rx={r * 1.1} ry={r * 0.35} fill="#000" opacity={0.25} />
          <ellipse cx={px} cy={py} rx={r} ry={r * 0.62} fill={c} stroke={INK} strokeWidth={1.6} />
          <path d={`M${px - r * 0.5} ${py - r * 0.25} q${r * 0.4} ${-r * 0.3} ${r * 0.8} 0`} stroke={light ?? "rgba(255,255,255,0.5)"} strokeWidth={1.6} fill="none" />
        </g>
      );
    })}
  </g>
);

export const Shell: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M0 0 C-16 -2 -18 -18 -10 -26 C-4 -30 4 -30 10 -26 C18 -18 16 -2 0 0 Z" fill="#E8D8C0" stroke={INK} strokeWidth={1.6} />
    <path d="M0 -1 L-10 -22 M0 -1 L-4 -27 M0 -1 L4 -27 M0 -1 L10 -22" stroke="#A88E70" strokeWidth={1.3} />
  </g>
);

export const Coconut: React.FC<{ x: number; y: number; r?: number; open?: boolean }> = ({ x, y, r = 16, open }) => (
  <g>
    <ellipse cx={x + 3} cy={y + r * 0.8} rx={r * 1.1} ry={r * 0.3} fill="#000" opacity={0.25} />
    <circle cx={x} cy={y} r={r} fill="#5A422A" stroke={INK} strokeWidth={2} />
    <path d={`M${x - r * 0.7} ${y - r * 0.3} q${r * 0.4} ${-r * 0.4} ${r * 0.9} ${-r * 0.5} M${x - r * 0.4} ${y + r * 0.3} q${r * 0.5} ${-r * 0.2} ${r} ${-r * 0.1}`} stroke="#3A2A18" strokeWidth={1.5} fill="none" />
    {open && <ellipse cx={x} cy={y - r * 0.2} rx={r * 0.7} ry={r * 0.35} fill="#F0E8D8" stroke={INK} strokeWidth={1.5} />}
  </g>
);

/** Плавник (выброшенная коряга). */
export const Driftwood: React.FC<{ x: number; y: number; s?: number; rot?: number }> = ({ x, y, s = 1, rot = 0 }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M-120 -8 C-60 -16 40 -14 110 -10 C122 -8 124 8 110 10 C40 14 -60 14 -120 8 C-130 4 -130 -4 -120 -8 Z" fill="#8C7B66" stroke={INK} strokeWidth={2.5} />
    <path d="M40 -10 C60 -30 70 -44 92 -50 M-40 8 C-50 24 -64 30 -80 32" stroke={INK} strokeWidth={8} strokeLinecap="round" fill="none" />
    <path d="M40 -10 C60 -30 70 -44 92 -50 M-40 8 C-50 24 -64 30 -80 32" stroke="#8C7B66" strokeWidth={4.5} strokeLinecap="round" fill="none" />
    <path d="M-100 -2 L-20 -4 M0 2 L90 0 M-60 4 l30 0" stroke="rgba(0,0,0,0.35)" strokeWidth={1.5} />
  </g>
);

/** Краб: панцирь, стебельчатые глаза, клешни-щипцы, 6 ходильных ног из двух сегментов. Ходит боком. */
export const Crab: React.FC<{ x: number; y: number; s?: number; t?: number }> = ({ x, y, s = 1, t = 0 }) => {
  const step = Math.sin(t * 14) * 4;
  const leg = (sd: number, i: number) => {
    const bx = sd * (18 + i * 6), by = 4 + i * 5, kx = sd * (40 + i * 6), ky = -8 + i * 4 + (i % 2 ? step : -step), fx = sd * (52 + i * 6), fy = 18 + i * 3;
    return `M${bx} ${by} L${kx} ${ky} L${fx} ${fy}`;
  };
  return (
    <g transform={`translate(${x + Math.sin(t * 2) * 10} ${y}) scale(${s})`}>
      <ellipse cx={0} cy={24} rx={56} ry={8} fill="#000" opacity={0.25} />
      {[1, -1].map((sd) => [0, 1, 2].map((i) => <g key={`${sd}${i}`}><path d={leg(sd, i)} fill="none" stroke={INK} strokeWidth={7} strokeLinecap="round" strokeLinejoin="round" /><path d={leg(sd, i)} fill="none" stroke={G.crab} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" /></g>))}
      {[1, -1].map((sd) => (
        <g key={sd}>
          <path d={`M${sd * 20} -4 L${sd * 34} -22`} stroke={INK} strokeWidth={8} strokeLinecap="round" /><path d={`M${sd * 20} -4 L${sd * 34} -22`} stroke={G.crab} strokeWidth={5} strokeLinecap="round" />
          <g transform={`translate(${sd * 38} -28) rotate(${sd * -20})`}>
            <path d={`M0 6 C${sd * 6} -10 ${sd * 22} -14 ${sd * 26} -4 L${sd * 10} 0 Z`} fill={G.crab} stroke={INK} strokeWidth={2} />
            <path d={`M2 8 C${sd * 10} 12 ${sd * 22} 8 ${sd * 24} 2 L${sd * 10} 2 Z`} fill={G.crabDk} stroke={INK} strokeWidth={2} />
          </g>
        </g>
      ))}
      <path d="M-30 6 C-32 -14 -16 -22 0 -22 C16 -22 32 -14 30 6 C20 14 -20 14 -30 6 Z" fill={G.crab} stroke={INK} strokeWidth={2.4} />
      <path d="M-24 6 C-14 12 14 12 24 6" stroke={G.crabDk} strokeWidth={3} fill="none" />
      {[[-12, -10], [4, -14], [14, -6], [-2, -4]].map(([a, b], i) => <circle key={i} cx={a} cy={b} r={2.2} fill={G.crabDk} />)}
      {[-8, 8].map((ex) => <g key={ex}><path d={`M${ex} -20 L${ex} -30`} stroke={INK} strokeWidth={3} /><circle cx={ex} cy={-32} r={3.6} fill="#111" stroke={INK} strokeWidth={1} /><circle cx={ex - 1} cy={-33} r={1} fill="#fff" /></g>)}
    </g>
  );
};

/** Самодельная палатка: брезент на коньке между двумя рогатинами, растяжки, колышки, листья сверху, тёмный вход. */
export const Tent: React.FC<{ x: number; y: number; s?: number; t?: number; warm?: string }> = ({ x, y, s = 1, t = 0, warm }) => {
  const fl = Math.sin(t * 3) * 2;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <ellipse cx={30} cy={6} rx={190} ry={16} fill="#000" opacity={0.3} />
      <path d="M-160 0 L-46 -150 M-46 -150 L-6 0" stroke={INK} strokeWidth={9} strokeLinecap="round" />
      <path d="M-160 0 L-46 -150 M-46 -150 L-6 0" stroke="#6A5238" strokeWidth={5} strokeLinecap="round" />
      <path d="M-46 -150 L120 -128 L196 -6 L-6 0 Z" fill={G.tarp} stroke={INK} strokeWidth={3} strokeLinejoin="round" />
      <path d="M-20 -110 L150 -90 M10 -70 L172 -52 M-4 -40 L186 -26" stroke={G.tarpDk} strokeWidth={2.5} />
      <path d={`M40 -148 C70 -${150 + fl} 90 -150 120 -128`} fill="none" stroke={G.tarpDk} strokeWidth={2} />
      <path d="M-140 0 L-46 -138 L-16 0 Z" fill="#0C100C" stroke={INK} strokeWidth={2.5} />
      <path d="M-146 0 L-46 -146 L-68 -40 Z" fill={G.tarp} stroke={INK} strokeWidth={2.5} />
      <path d="M-46 -150 L120 -128" stroke={INK} strokeWidth={8} strokeLinecap="round" /><path d="M-46 -150 L120 -128" stroke="#7A6044" strokeWidth={4} strokeLinecap="round" />
      <path d="M128 -136 L120 -128 L112 -142 M120 -128 L122 -6" stroke={INK} strokeWidth={8} strokeLinecap="round" fill="none" /><path d="M128 -136 L120 -128 L112 -142 M120 -128 L122 -6" stroke="#6A5238" strokeWidth={4} strokeLinecap="round" fill="none" />
      <path d="M120 -128 L240 10 M-46 -150 L-210 12" stroke="#C9B48A" strokeWidth={1.6} />
      {[[240, 10], [-210, 12], [196, -4], [-160, 2]].map(([px, py], i) => <path key={i} d={`M${px} ${py - 14} L${px + 3} ${py + 4}`} stroke={INK} strokeWidth={5} strokeLinecap="round" />)}
      <Leaf x={20} y={-100} len={110} rot={-80} c={G.leafLt} />
      <Leaf x={70} y={-80} len={100} rot={-100} c={G.leaf} split />
      <Leaf x={110} y={-60} len={80} rot={-70} c={G.leafLt} />
      {warm && <path d="M-146 0 L-46 -146 L-6 0" fill="none" stroke={warm} strokeWidth={3} opacity={0.75} />}
    </g>
  );
};

/** Следы босых ног/ботинок на песке. */
export const Footprints: React.FC<{ pts: [number, number][]; s?: number }> = ({ pts, s = 1 }) => (
  <g>{pts.map(([x, y], i) => <ellipse key={i} cx={x + (i % 2 ? 10 : -10) * s} cy={y} rx={7 * s} ry={4 * s} fill="rgba(60,44,26,0.45)" />)}</g>
);

/** Размытый передний план из листьев по углам. */
export const ForegroundLeaves: React.FC<{ t?: number }> = ({ t = 0 }) => (
  <div style={{ position: "absolute", inset: 0, filter: "blur(5px)" }}>
    <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
      <g opacity={0.95}>
        <Leaf x={-40} y={1900} len={330} rot={48 + Math.sin(t) * 2} c="#0E150D" />
        <Leaf x={20} y={1940} len={260} rot={18} c="#111A10" />
        <Leaf x={1120} y={1890} len={340} rot={-50 + Math.sin(t * 1.2) * 2} c="#0E150D" />
        <Leaf x={1060} y={1950} len={240} rot={-16} c="#111A10" />
      </g>
    </svg>
  </div>
);

/** Чёткие кусты переднего плана от y до низа кадра: листья, папоротники, травинки; кромка подсвечена. */
export const Bushes: React.FC<{ y: number; t?: number; seed?: number; light?: string; dark?: number }> = ({ y, t = 0, seed = 0, light, dark = 0.35 }) => (
  <g>
    <path d={`M-40 1960 L-40 ${y + 60} ` + Array.from({ length: 12 }, (_, i) => `Q${i * 100 + 50} ${y - 40 - rnd(seed + i) * 60} ${i * 100 + 100} ${y + 30 + rnd(seed + i + 4) * 30}`).join(" ") + " L1120 1960 Z"} fill="#121A11" stroke={INK} strokeWidth={2.5} />
    {Array.from({ length: 22 }, (_, i) => { const x = rnd(seed + i * 3) * 1100 - 10, yy = y + 40 + rnd(seed + i * 5) * 160; return <Leaf key={i} x={x} y={yy} len={110 + rnd(seed + i) * 120} rot={-70 + rnd(seed + i + 1) * 140 + Math.sin(t * 1.1 + i) * 2} c={i % 3 ? "#22301F" : "#2E3F27"} split={i % 5 === 0} edge={light} />; })}
    {Array.from({ length: 4 }, (_, i) => <Fern key={i} x={80 + i * 300 + rnd(seed + i + 9) * 80} y={y + 120} s={0.9} c="#2A3A24" seed={seed + i * 11} />)}
    {Array.from({ length: 40 }, (_, i) => { const x = rnd(seed + i + 200) * 1080, h = 50 + rnd(seed + i + 300) * 90; return <path key={i} d={`M${x} ${y + 140} q${6 + Math.sin(t + i) * 4} ${-h / 2} ${14 + Math.sin(t * 1.3 + i) * 6} ${-h}`} stroke="#3B4A2C" strokeWidth={3} fill="none" strokeLinecap="round" />; })}
  </g>
);

// ================= Эталон «глубокий тропический лес» (без обводок) =================
/** Массивный ствол со досковидными корнями, фактурой коры и вертикальной тенью. */
export const BigTrunk: React.FC<{ x: number; y0: number; y1: number; w: number; c?: string; seed?: number; o?: number }> = ({ x, y0, y1, w, c = "#16241B", seed = 0, o = 1 }) => {
  const lean = (rnd(seed) - 0.5) * 30;
  const T = `M${x - w / 2} ${y1} C${x - w / 2 + lean * 0.3} ${(y0 + y1) / 2} ${x - w * 0.42 + lean} ${y0 + 80} ${x - w * 0.4 + lean} ${y0} L${x + w * 0.4 + lean} ${y0} C${x + w * 0.42 + lean} ${y0 + 80} ${x + w / 2 + lean * 0.3} ${(y0 + y1) / 2} ${x + w / 2} ${y1} Z`;
  const roots = [-1, 1].map((sd) => `M${x + sd * w * 0.3} ${y1 - w * 1.6} C${x + sd * w * 0.6} ${y1 - w * 0.8} ${x + sd * w * 1.2} ${y1 - w * 0.2} ${x + sd * w * 1.7} ${y1} L${x + sd * w * 0.2} ${y1} Z`).join(" ") + ` M${x - w * 0.1} ${y1 - w} C${x - w * 0.3} ${y1 - w * 0.4} ${x - w * 0.6} ${y1 - 10} ${x - w * 0.9} ${y1 + 6} L${x} ${y1} Z`;
  const bark = Array.from({ length: 7 }, (_, i) => { const xx = x - w * 0.35 + (i / 6) * w * 0.7 + lean * 0.5; return `M${xx} ${y0 + 20 + rnd(seed + i) * 60} C${xx + 4} ${(y0 + y1) / 2} ${xx - 4} ${y1 - 120} ${xx + 2} ${y1 - 40}`; }).join(" ");
  return (
    <g opacity={o}>
      <path d={T + " " + roots} fill={c} />
      <path d={bark} fill="none" stroke="rgba(0,0,0,0.35)" strokeWidth={Math.max(1.5, w * 0.03)} />
      <path d={`M${x + w * 0.1} ${y1} C${x + w * 0.15 + lean * 0.3} ${(y0 + y1) / 2} ${x + w * 0.12 + lean} ${y0 + 80} ${x + w * 0.1 + lean} ${y0} L${x + w * 0.4 + lean} ${y0} C${x + w * 0.42 + lean} ${y0 + 80} ${x + w / 2 + lean * 0.3} ${(y0 + y1) / 2} ${x + w / 2} ${y1} Z`} fill="#050806" opacity={0.45} />
      <path d={`M${x - w * 0.42} ${y1 - 30} C${x - w * 0.44 + lean * 0.3} ${(y0 + y1) / 2} ${x - w * 0.4 + lean} ${y0 + 80} ${x - w * 0.38 + lean} ${y0 + 10}`} fill="none" stroke="#3C5A44" strokeWidth={Math.max(2, w * 0.04)} opacity={0.35} />
    </g>
  );
};

/** Монстера: сердцевидный лист с прорезями от края и дырами. */
export const Monstera: React.FC<{ x: number; y: number; len: number; rot?: number; c?: string; warm?: string }> = ({ x, y, len, rot = 0, c = "#22392A", warm }) => {
  const w = len * 0.55;
  const outline = `M0 0 C${w} ${-len * 0.1} ${w * 1.05} ${-len * 0.75} 0 ${-len} C${-w * 1.05} ${-len * 0.75} ${-w} ${-len * 0.1} 0 0 Z`;
  const slits = Array.from({ length: 5 }, (_, i) => { const yy = -len * (0.18 + i * 0.15); const ww = w * Math.sin(Math.PI * (0.2 + (0.18 + i * 0.15) * 0.8)); return `M${ww * 1.02} ${yy - 4} L${ww * 0.45} ${yy + 2} L${ww * 1.02} ${yy + 6} Z M${-ww * 1.02} ${yy - 8} L${-ww * 0.45} ${yy - 2} L${-ww * 1.02} ${yy + 2} Z`; }).join(" ");
  const holes = [0.3, 0.5, 0.66].map((u, i) => `M${(i % 2 ? 1 : -1) * w * 0.28} ${-len * u} m-6 0 a6 4 0 1 0 12 0 a6 4 0 1 0 -12 0 Z`).join(" ");
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`}>
      <path d={outline + " " + slits + " " + holes} fill={c} fillRule="evenodd" />
      <path d={`M0 0 L0 ${-len * 0.95}`} stroke="rgba(0,0,0,0.3)" strokeWidth={2} />
      {warm && <path d={`M0 0 C${-w} ${-len * 0.1} ${-w * 1.05} ${-len * 0.75} 0 ${-len}`} fill="none" stroke={warm} strokeWidth={4} opacity={0.6} />}
    </g>
  );
};

/** Банановый лист: длинный, широкий, порванный ветром поперечными разрывами. */
export const BananaLeaf: React.FC<{ x: number; y: number; len: number; rot?: number; c?: string; seed?: number }> = ({ x, y, len, rot = 0, c = "#1F3527", seed = 0 }) => {
  const w = len * 0.2;
  const tears = Array.from({ length: 9 }, (_, i) => { const yy = -len * (0.12 + i * 0.09), sd = rnd(seed + i) < 0.5 ? 1 : -1, d = w * (0.6 + rnd(seed + i + 3) * 0.4); return `M${sd * w * 1.05} ${yy} L${sd * (w - d)} ${yy - 2} L${sd * w * 1.05} ${yy - 5} Z`; }).join(" ");
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot})`}>
      <path d={`M0 0 C${w * 1.1} ${-len * 0.1} ${w} ${-len * 0.85} 0 ${-len} C${-w} ${-len * 0.85} ${-w * 1.1} ${-len * 0.1} 0 0 Z ` + tears} fill={c} fillRule="evenodd" />
      <path d={`M0 0 L0 ${-len}`} stroke="#3A5440" strokeWidth={3} opacity={0.6} />
      <path d={Array.from({ length: 12 }, (_, i) => `M0 ${-len * (0.08 + i * 0.075)} l${w * 0.9} ${-len * 0.03} M0 ${-len * (0.08 + i * 0.075)} l${-w * 0.9} ${-len * 0.03}`).join(" ")} stroke="rgba(0,0,0,0.25)" strokeWidth={1.2} />
    </g>
  );
};

/** Перистая вайя папоротника без обводки. */
export const FernFrondNS: React.FC<{ x: number; y: number; L: number; dir: number; up?: number; droop?: number; c?: string; seed?: number }> = ({ x, y, L, dir, up = 0.6, droop = 0.6, c = "#20372A", seed = 0 }) => {
  const P = (u: number): [number, number] => [x + dir * L * u, y - L * up * Math.sin(Math.PI * u * 0.85) + L * droop * u * u];
  const parts: string[] = [];
  for (let i = 1; i <= 20; i++) {
    const u = i / 20, [px, py] = P(u), [qx, qy] = P(u - 0.01), tx = px - qx, ty = py - qy, l = Math.hypot(tx, ty) || 1, nx = -ty / l, ny = tx / l;
    const ln = L * 0.13 * (1 - 0.7 * u) * (0.85 + 0.3 * rnd(seed + i));
    for (const sd of [1, -1]) parts.push(`M${px.toFixed(1)} ${py.toFixed(1)} L${(px + nx * ln * sd + (tx / l) * ln * 0.4).toFixed(1)} ${(py + ny * ln * sd + (ty / l) * ln * 0.4 + ln * 0.3).toFixed(1)}`);
  }
  const spine = Array.from({ length: 13 }, (_, i) => P(i / 12)).map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
  return (
    <g>
      <path d={parts.join(" ")} fill="none" stroke={c} strokeWidth={5} strokeLinecap="round" />
      <path d={spine} fill="none" stroke={c} strokeWidth={3} />
    </g>
  );
};

/** Лиана с мхом и воздушными корнями (без обводки). */
export const MossVine: React.FC<{ x: number; y0: number; y1: number; t?: number; seed?: number; c?: string }> = ({ x, y0, y1, t = 0, seed = 0, c = "#22392A" }) => {
  const sw = Math.sin(t * 0.8 + seed) * 6;
  const d = `M${x} ${y0} C${x + 26 + sw} ${y0 + (y1 - y0) * 0.3} ${x - 22 + sw} ${y0 + (y1 - y0) * 0.7} ${x + sw} ${y1}`;
  return (
    <g>
      <path d={d} fill="none" stroke="#1A2A1F" strokeWidth={7} />
      {Array.from({ length: 7 }, (_, i) => { const u = (i + 0.5) / 7, yy = y0 + (y1 - y0) * u, xx = x + sw * u + Math.sin(u * 6) * 8; return <ellipse key={i} cx={xx} cy={yy} rx={8 + rnd(seed + i) * 6} ry={5} fill={c} />; })}
      {Array.from({ length: 3 }, (_, i) => { const xx = x + (i - 1) * 14 + sw; return <path key={i} d={`M${xx} ${y1 - 40} q${4 - i * 4} 40 ${2 - i * 2} ${70 + i * 20}`} fill="none" stroke="#2A2218" strokeWidth={2} />; })}
    </g>
  );
};

/** Эталон фона: глубокий кинематографичный тропический лес. Дальний ярус стволов с корнями в дымке → лианы/мох → папоротники, монстера, банановые листья → ближние стволы с корой. Без обводок, без штампованных пальм. */
export const DeepRainforestBg: React.FC<{ y1: number; t?: number; seed?: number; warmX?: number }> = ({ y1, t = 0, seed = 0, warmX = 0 }) => {
  const warm = (x: number) => (x < warmX + 360 ? "#4F3017" : undefined);
  return (
    <g>
      <defs>
        <linearGradient id={`drf${seed}`} x1="0" y1="0" x2="0" y2={y1} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#09110D" /><stop offset="1" stopColor="#13221B" /></linearGradient>
        <linearGradient id={`fog${seed}`} x1="0" y1="0" x2="0" y2={y1} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#2E4236" stopOpacity={0} /><stop offset="0.55" stopColor="#2E4236" stopOpacity={0.35} /><stop offset="1" stopColor="#2E4236" stopOpacity={0.1} /></linearGradient>
      </defs>
      <path d={`M-40 -40 L1120 -40 L1120 ${y1 + 40} L-40 ${y1 + 40} Z`} fill={`url(#drf${seed})`} />
      {/* дальний ярус: старые стволы в дымке */}
      {Array.from({ length: 7 }, (_, i) => <BigTrunk key={i} x={60 + i * 160 + rnd(seed + i) * 70} y0={-40} y1={y1 * 0.78 + rnd(seed + i + 4) * 40} w={40 + rnd(seed + i + 8) * 70} c="#13201A" seed={seed + i} o={0.55} />)}
      <path d={`M-40 -40 L1120 -40 L1120 ${y1} L-40 ${y1} Z`} fill={`url(#fog${seed})`} />
      {/* свет сквозь кроны */}
      <path d="M260 -40 L330 -40 L520 900 L400 900 Z M700 -40 L740 -40 L860 760 L790 760 Z" fill="#9FB49A" opacity={0.05} />
      {/* средний ярус: стволы с корнями, лианы, мох */}
      {[[160, 120], [600, 150], [930, 110]].map(([x, w], i) => <BigTrunk key={i} x={x + rnd(seed + 20 + i) * 60} y0={-40} y1={y1 * 0.95} w={w} c="#122119" seed={seed + 20 + i} />)}
      {Array.from({ length: 6 }, (_, i) => <MossVine key={i} x={80 + i * 180 + rnd(seed + i + 30) * 60} y0={-40} y1={y1 * (0.35 + rnd(seed + i + 31) * 0.3)} t={t} seed={seed + i} />)}
      {/* растительность: папоротник, монстера, банан */}
      {Array.from({ length: 6 }, (_, i) => { const x = 40 + i * 190 + rnd(seed + i + 40) * 60, y = y1 * (0.7 + rnd(seed + i + 41) * 0.2); return <BananaLeaf key={i} x={x} y={y} len={260 + rnd(seed + i + 42) * 140} rot={-40 + rnd(seed + i + 43) * 80} c={i % 2 ? "#1F3527" : "#1A2E22"} seed={seed + i} />; })}
      {Array.from({ length: 8 }, (_, i) => { const x = rnd(seed + i + 50) * 1080, y = y1 * (0.8 + rnd(seed + i + 51) * 0.22); return <Monstera key={i} x={x} y={y} len={150 + rnd(seed + i + 52) * 110} rot={-60 + rnd(seed + i + 53) * 120} c={i % 3 ? "#22392A" : "#2B4532"} warm={warm(x)} />; })}
      {Array.from({ length: 7 }, (_, i) => { const x = 60 + i * 160 + rnd(seed + i + 60) * 50, y = y1 + 10; return <g key={i}><FernFrondNS x={x} y={y} L={170 + rnd(seed + i) * 80} dir={-1} up={0.9} droop={0.7} c={warm(x) ? "#3A3A22" : "#20372A"} seed={seed + i} /><FernFrondNS x={x} y={y} L={170 + rnd(seed + i + 1) * 80} dir={1} up={0.9} droop={0.7} c="#20372A" seed={seed + i + 9} /><FernFrondNS x={x} y={y} L={140} dir={0.25} up={1.5} droop={0.3} c="#25402F" seed={seed + i + 3} /></g>; })}
    </g>
  );
};

/** Эталон земли: влажная лесная подстилка тропиков в перспективе. */
export const ForestFloorCamp: React.FC<{ y0: number; warmX?: number; seed?: number }> = ({ y0, warmX = 120, seed = 0 }) => (
  <g>
    <defs>
      <linearGradient id={`ff${seed}`} x1="0" y1={y0} x2="0" y2="1960" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#0C120E" /><stop offset="1" stopColor="#101612" /></linearGradient>
      <radialGradient id={`ffw${seed}`} cx={warmX} cy={y0 + 260} r={420} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#4A2912" stopOpacity={0.65} /><stop offset="1" stopColor="#4A2912" stopOpacity={0} /></radialGradient>
    </defs>
    <path d={`M-40 ${y0 + 30} C300 ${y0} 760 ${y0 + 6} 1120 ${y0 + 34} L1120 1960 L-40 1960 Z`} fill={`url(#ff${seed})`} />
    {Array.from({ length: 10 }, (_, i) => { const k = (i + 1) / 10, y = y0 + 40 + 700 * Math.pow(k, 1.6), x = rnd(seed + i) * 1080; return <ellipse key={i} cx={x} cy={y} rx={60 + 120 * k} ry={10 + 22 * k} fill="#19241B" />; })}
    {Array.from({ length: 6 }, (_, i) => { const y = y0 + 60 + i * 90, x = rnd(seed + i + 10) * 900; return <path key={i} d={`M${x - 200} ${y} C${x - 80} ${y - 30} ${x + 60} ${y + 26} ${x + 260} ${y - 6}`} fill="none" stroke="#1C1610" strokeWidth={8 + i * 2} strokeLinecap="round" />; })}
    {Array.from({ length: 40 }, (_, i) => { const k = rnd(seed + i + 20), y = y0 + 30 + 760 * k * k, x = rnd(seed + i + 21) * 1080, s = 0.5 + k * 1.4; return <path key={i} d={`M${x} ${y} c${8 * s} ${-6 * s} ${18 * s} ${-4 * s} ${22 * s} ${2 * s} c${-6 * s} ${5 * s} ${-16 * s} ${6 * s} ${-22 * s} ${-2 * s} Z`} fill={i % 3 ? "#2A2418" : "#1E2A1C"} transform={`rotate(${rnd(seed + i + 22) * 180} ${x} ${y})`} />; })}
    {Array.from({ length: 8 }, (_, i) => { const k = rnd(seed + i + 70), y = y0 + 50 + 600 * k, x = rnd(seed + i + 71) * 1080, r = 8 + 20 * k; return <g key={i}><ellipse cx={x + 3} cy={y + r * 0.4} rx={r * 1.2} ry={r * 0.35} fill="#080B09" /><ellipse cx={x} cy={y} rx={r} ry={r * 0.6} fill="#3A3C36" /><path d={`M${x - r * 0.5} ${y - r * 0.25} q${r * 0.4} ${-r * 0.3} ${r * 0.8} 0`} stroke="#5E5A4E" strokeWidth={1.5} fill="none" /></g>; })}
    <path d={`M-40 ${y0 + 30} C300 ${y0} 760 ${y0 + 6} 1120 ${y0 + 34} L1120 ${y0 + 90} L-40 ${y0 + 90} Z`} fill="#080B09" opacity={0.6} />
    <rect x={-40} y={y0} width={1160} height={1960 - y0} fill={`url(#ffw${seed})`} style={{ mixBlendMode: "screen" }} />
  </g>
);
