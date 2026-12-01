import React from "react";
import { DimaFace } from "../train/GostOld";
import { ArmIK, DemonHand, HumanHand, LegIK, Slipper, type P2 } from "../compositions/NuansEp3/body";

/* «Сосед в шкафу» — детальные персонажи на IK-риге 3-й серии (локти только вперёд/вверх, колени вперёд,
   сэндвич-хват, пальцы без когтей). Стопы в (0,0), вверх −Y, лицом в +X. */
const LINE = "#16120e";
const SW = 5;
const O = { stroke: LINE, strokeWidth: SW, strokeLinejoin: "round" as const };

/** Тёплый контровой свет от лампы + тень вокруг силуэта: герои отделяются от фона. */
export const RimDefs = () => (
  <defs>
    <filter id="rimLight" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="-5" dy="-4" stdDeviation="2.5" floodColor="#ffd98a" floodOpacity="0.45" />
      <feDropShadow dx="0" dy="0" stdDeviation="14" floodColor="#000" floodOpacity="0.55" />
    </filter>
  </defs>
);

const Sneaker = () => (
  <g>
    <path d="M-24 -4 C-28 -30 -10 -40 10 -36 C30 -32 44 -20 58 -12 C66 -8 66 6 58 8 L-22 8 C-28 8 -28 2 -24 -4 Z" fill="#3a3d44" {...O} />
    <path d="M-26 4 H62" stroke="#e8e4d8" strokeWidth={9} strokeLinecap="round" />
    <path d="M-24 -4 C-28 -30 -10 -40 10 -36" fill="none" stroke="#e8e4d8" strokeWidth={4} opacity={0.6} />
    {[0, 1, 2].map((i) => <path key={i} d={`M${8 + i * 9} ${-30 + i * 5} l10 6`} stroke="#e8e4d8" strokeWidth={3} strokeLinecap="round" />)}
  </g>
);

export type Wrist = { w: P2; item?: React.ReactNode };

/** Дима: лицо DimaFace (без перерисовки), куртка #3b4d63/#2a384a с молнией, воротником, карманами и складками, джинсы, кеды. */
export const DimaD = ({ x, y, s = 1, t, flip = false, L, R, mouth = "open", rage = 0, fear = 0.2, look = [0, 0] as [number, number], lean = 0 }: { x: number; y: number; s?: number; t: number; flip?: boolean; L: Wrist; R: Wrist; mouth?: "closed" | "open" | "o" | "grit"; rage?: number; fear?: number; look?: [number, number]; lean?: number }) => {
  const JK = "#3b4d63";
  const JK_SH = "#2a384a";
  const JK_HI = "#51678a";
  const DEN = "#2f4566";
  const SKIN = "#f0c9a6";
  const br = Math.sin(t * 3.1) * 3;
  const shY = -740 + br;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} filter="url(#rimLight)">
      <ellipse cx={8} cy={4} rx={110} ry={14} fill="#000" opacity={0.4} />
      {/* ноги */}
      {[-1, 1].map((d) => (
        <LegIK key={d} hip={[d * 40, -410]} ankle={[d * 46, -30]} l1={200} l2={186} r={[36, 30, 26]} c1={DEN} c2={DEN} foot={<Sneaker />}
          decor1={<path d="M-10 60 Q4 100 -6 150" stroke="#22344f" strokeWidth={6} fill="none" opacity={0.7} />} decor2={<path d="M-14 20 Q0 40 12 26" stroke="#22344f" strokeWidth={5} fill="none" opacity={0.7} />} />
      ))}
      <g transform={`rotate(${lean} 0 -410)`}>
        {/* дальняя рука (за корпусом) */}
        <ArmIK sh={[-96, shY + 20]} wrist={L.w} l1={156} l2={146} r={[26, 22, 18]} c1={JK_SH} c2={JK_SH} hand={(world) => <HumanHand skin={SKIN} world={world} item={L.item} s={1.25} />} />
        {/* куртка */}
        <path d={`M-104 ${shY + 10} C-122 -640 -118 -500 -108 -404 L108 -404 C118 -500 122 -640 104 ${shY + 10} C70 ${shY - 22} -70 ${shY - 22} -104 ${shY + 10} Z`} fill={JK} {...O} />
        <path d={`M60 ${shY - 4} C96 -640 98 -500 92 -404 L108 -404 C118 -500 122 -640 104 ${shY + 10} Z`} fill={JK_SH} opacity={0.85} />
        <path d={`M-84 ${shY + 20} C-96 -640 -94 -560 -88 -470`} stroke={JK_HI} strokeWidth={10} fill="none" opacity={0.5} strokeLinecap="round" />
        {/* резинка низа */}
        <path d="M-110 -436 H110 L108 -404 H-108 Z" fill={JK_SH} {...O} strokeWidth={4} />
        {/* молния */}
        <path d={`M0 ${shY - 6} V-404`} stroke={LINE} strokeWidth={4} />
        <path d={`M0 ${shY - 6} V-404`} stroke="#9aa6b2" strokeWidth={3} strokeDasharray="5 5" opacity={0.7} />
        <rect x={-6} y={shY + 30} width={12} height={24} rx={3} fill="#c0c8d0" {...O} strokeWidth={3} />
        {/* воротник-стойка */}
        <path d={`M-62 ${shY - 14} C-40 ${shY - 40} 40 ${shY - 40} 62 ${shY - 14} L56 ${shY + 12} C30 ${shY - 4} -30 ${shY - 4} -56 ${shY + 12} Z`} fill={JK_SH} {...O} strokeWidth={4} />
        {/* карманы и складки */}
        <path d="M-86 -520 L-34 -530 M34 -530 L86 -520" stroke={LINE} strokeWidth={4} />
        <path d="M-70 -620 Q-50 -600 -30 -615 M30 -640 Q52 -620 70 -634" stroke={JK_SH} strokeWidth={6} fill="none" strokeLinecap="round" />
        <circle cx={-60} cy={-664} r={7} fill="#c94a3a" {...O} strokeWidth={2.5} />
        {/* шея */}
        <path d={`M-20 ${shY - 30} V${shY - 4} H20 V${shY - 30} Z`} fill="#d9ad88" {...O} strokeWidth={4} />
        {/* голова: DimaFace как есть */}
        <g transform={`translate(0 ${-872 + br}) scale(0.3) translate(-540 -900)`}>
          <DimaFace t={t} mouth={mouth} fear={fear} look={look} veins={rage} bulge={1 + rage * 0.12} tremble={rage * 0.4} sweat={rage * 0.4} />
        </g>
        {rage > 0.3 && (
          <g transform={`translate(62 ${-958 + br}) scale(${0.8 + rage * 0.3})`}>
            {[0, 90, 180, 270].map((a) => <path key={a} transform={`rotate(${a})`} d="M4 -18 Q4 -4 18 -4" stroke="#d32f2f" strokeWidth={7} fill="none" strokeLinecap="round" />)}
          </g>
        )}
        {/* ближняя рука */}
        <ArmIK sh={[96, shY + 20]} wrist={R.w} l1={156} l2={146} r={[27, 23, 18]} c1={JK} c2={JK} hand={(world) => <HumanHand skin={SKIN} world={world} item={R.item} s={1.25} mirror />} />
      </g>
    </g>
  );
};

/** Валера: высокий сутулый монстр-сосед. Бледно-серо-зелёная кожа, растянутый свитер с дырками, треники, тапки.
 *  Огромные сонные глаза с мешками (веки -_- в clipPath), длинный нос, длинные тонкие пальцы без когтей. */
export const ValeraD = ({ x, y, s = 1, t, flip = false, L, R, talk = 0, lid = 0.45, look = 0, lean = 6, id = "v" }: { x: number; y: number; s?: number; t: number; flip?: boolean; L: Wrist; R: Wrist; talk?: number; lid?: number; look?: number; lean?: number; id?: string }) => {
  const SK = "#9aa592";
  const SK_SH = "#76806e";
  const SWT = "#5d6a44";
  const SWT_SH = "#465233";
  const PNT = "#4b4e55";
  const br = Math.sin(t * 1.7) * 5;
  const shY = -1110 + br;
  const mo = Math.max(0, talk) * 34;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} filter="url(#rimLight)">
      <ellipse cx={10} cy={4} rx={110} ry={14} fill="#000" opacity={0.4} />
      {[-1, 1].map((d) => (
        <LegIK key={d} hip={[d * 34, -640]} ankle={[d * 42, -24]} l1={330} l2={300} r={[26, 20, 16]} c1={PNT} c2={PNT} foot={<Slipper c="#6b5a3a" />}
          decor1={<path d="M-6 120 Q8 180 -2 250" stroke="#3a3c42" strokeWidth={5} fill="none" opacity={0.8} />} decor2={<ellipse cx={0} cy={10} rx={14} ry={22} fill="#3a3c42" opacity={0.5} />} />
      ))}
      <g transform={`rotate(${lean} 0 -640)`}>
        <ArmIK sh={[-92, shY + 30]} wrist={L.w} l1={330} l2={300} r={[22, 17, 13]} c1={SWT_SH} c2={SK_SH} hand={(world) => <DemonHand color={SK_SH} world={world} item={L.item} s={1.45} />} />
        {/* свитер: растянут, сутулость */}
        <path d={`M-100 ${shY + 20} C-124 -960 -112 -760 -96 -630 L96 -630 C112 -760 124 -960 100 ${shY + 20} C64 ${shY - 18} -64 ${shY - 18} -100 ${shY + 20} Z`} fill={SWT} {...O} />
        <path d={`M56 ${shY + 4} C96 -960 104 -760 94 -630 L96 -630 C112 -760 124 -960 100 ${shY + 20} Z`} fill={SWT_SH} />
        {/* вязка: ряды «ёлочкой» */}
        {Array.from({ length: 9 }, (_, r) => (
          <path key={r} d={Array.from({ length: 7 }, (_, c) => `M${-78 + c * 26} ${-1040 + r * 44} l8 10 l8 -10`).join(" ")} stroke={SWT_SH} strokeWidth={3} fill="none" opacity={0.7} />
        ))}
        {/* резинка, растянутый ворот, дырки с нитками, пятно */}
        <path d="M-98 -672 H98 L96 -630 H-96 Z" fill={SWT_SH} {...O} strokeWidth={4} />
        {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M${-90 + i * 16} -668 V-634`} stroke="#33401f" strokeWidth={3} />)}
        <path d={`M-48 ${shY - 6} C-30 ${shY + 40} 30 ${shY + 40} 48 ${shY - 6}`} stroke={SWT_SH} strokeWidth={14} fill="none" strokeLinecap="round" />
        <ellipse cx={-46} cy={-880} rx={16} ry={11} fill="#1d2214" {...O} strokeWidth={3} />
        <path d="M-40 -870 q6 14 -2 26" stroke={SWT} strokeWidth={3} fill="none" />
        <ellipse cx={52} cy={-760} rx={10} ry={8} fill="#1d2214" {...O} strokeWidth={3} />
        <ellipse cx={20} cy={-960} rx={26} ry={16} fill="#7a6a3a" opacity={0.45} />
        {/* длинная тонкая шея, кадык */}
        <path d={`M-22 ${shY + 6} C-24 ${shY - 50} -18 ${shY - 100} -14 ${shY - 120} L14 ${shY - 120} C18 ${shY - 100} 24 ${shY - 50} 22 ${shY + 6} Z`} fill={SK} {...O} />
        <path d={`M2 ${shY - 70} q8 8 0 16`} stroke={SK_SH} strokeWidth={4} fill="none" />
        {/* голова-«лампочка» */}
        <g transform={`translate(10 ${shY - 250}) rotate(${look * 4})`}>
          <path d="M-96 -20 C-104 -110 -60 -160 0 -160 C64 -160 106 -110 98 -20 C92 50 64 120 0 124 C-62 120 -90 50 -96 -20 Z" fill={SK} {...O} />
          <path d="M40 -150 C90 -120 104 -40 94 20 C86 70 66 110 30 122 C60 80 74 20 70 -40 C66 -90 56 -130 40 -150 Z" fill={SK_SH} opacity={0.8} />
          {/* редкие волоски */}
          {[-30, -6, 20].map((hx, i) => <path key={i} d={`M${hx} -158 q${6 + i * 3} -26 ${-4 + i * 6} -42`} stroke={LINE} strokeWidth={3} fill="none" />)}
          {/* уши */}
          <path d="M-96 -10 C-124 -20 -128 30 -100 36" fill={SK} {...O} strokeWidth={4} />
          <path d="M96 -10 C124 -20 128 30 100 36" fill={SK_SH} {...O} strokeWidth={4} />
          {/* мешки под глазами */}
          {[-1, 1].map((d) => <path key={d} d={`M${d * 40 - 34} 30 Q${d * 40} 54 ${d * 40 + 34} 30`} stroke={SK_SH} strokeWidth={7} fill="none" strokeLinecap="round" />)}
          <defs>
            {[-1, 1].map((d) => (
              <clipPath key={d} id={`${id}e${d}`}>
                <ellipse cx={d * 40} cy={-14} rx={34} ry={40} />
              </clipPath>
            ))}
          </defs>
          {[-1, 1].map((d) => (
            <g key={d}>
              <ellipse cx={d * 40} cy={-14} rx={34} ry={40} fill="#efead8" />
              <g clipPath={`url(#${id}e${d})`}>
                {/* красные прожилки */}
                <path d={`M${d * 40 - 30} 6 l14 -6 l6 8 M${d * 40 + 30} 0 l-12 -4`} stroke="#c45a5a" strokeWidth={2} fill="none" opacity={0.7} />
                <circle cx={d * 40 + look * 12} cy={-2} r={12} fill="#2b2418" />
                <circle cx={d * 40 + look * 12 - 4} cy={-6} r={3.5} fill="#fff" />
                {/* прямое тяжёлое веко */}
                <rect x={d * 40 - 40} y={-60} width={80} height={lid * 80} fill={SK} />
                <path d={`M${d * 40 - 36} ${-60 + lid * 80} H${d * 40 + 36}`} stroke={LINE} strokeWidth={5} strokeLinecap="round" />
              </g>
              <ellipse cx={d * 40} cy={-14} rx={34} ry={40} fill="none" stroke={LINE} strokeWidth={SW} />
            </g>
          ))}
          {/* длинный нос */}
          <path d="M-6 0 C-2 30 6 60 14 70 C10 80 -6 80 -14 72" fill={SK} {...O} strokeWidth={4} />
          {/* рот: ровная линия или вялое «о» */}
          {mo > 3 ? (
            <g>
              <ellipse cx={0} cy={96} rx={26} ry={mo / 2 + 4} fill="#2a1410" {...O} strokeWidth={4} />
              <rect x={-8} y={96 - mo / 2 - 2} width={10} height={9} fill="#e8e0c8" />
            </g>
          ) : (
            <path d="M-26 96 Q0 92 26 98" stroke={LINE} strokeWidth={5} fill="none" strokeLinecap="round" />
          )}
        </g>
        <ArmIK sh={[92, shY + 30]} wrist={R.w} l1={330} l2={300} r={[23, 18, 13]} c1={SWT} c2={SK} hand={(world) => <DemonHand color={SK} world={world} item={R.item} s={1.45} mirror />} />
      </g>
    </g>
  );
};
