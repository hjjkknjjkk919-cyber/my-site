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
    <radialGradient id="contactSh">
      <stop offset="0" stopColor="#000" stopOpacity="0.75" />
      <stop offset="0.6" stopColor="#000" stopOpacity="0.35" />
      <stop offset="1" stopColor="#000" stopOpacity="0" />
    </radialGradient>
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

/* ═══ v3: Дима попроще (плоский мультяшный) и Валера — чёрный силуэт с белыми глазами ═══ */
export const RimCold = () => (
  <defs>
    <filter id="rimCold" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="-4" dy="-3" stdDeviation="2" floodColor="#b8c4d8" floodOpacity="0.5" />
      <feDropShadow dx="0" dy="0" stdDeviation="18" floodColor="#000" floodOpacity="0.7" />
    </filter>
    <filter id="eyeGlow" x="-50%" y="-50%" width="200%" height="200%">
      <feGaussianBlur stdDeviation="6" result="b" />
      <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
    </filter>
  </defs>
);

const FlatShoe = () => (
  <g>
    <path d="M-32 -16 C-34 -40 14 -42 38 -26 C62 -18 70 6 60 20 C56 25 50 26 44 26 L-28 26 C-38 26 -40 6 -32 -16 Z" fill="#2a2c30" {...O} />
    <path d="M-34 16 H64" stroke="#55575c" strokeWidth={5} />
  </g>
);

/** Дима v3: круглая голова, глаза-овалы с точками-зрачками (в clipPath), простая куртка #3b4d63. */
export type Pal = { jk: string; jkSh: string; skin: string; hair: string; pants: string };
/** друг Тёма: оливковая худи, серые штаны, русые волосы, круглое лицо */
export const TEMA_PAL: Pal = { jk: "#5f6b3c", jkSh: "#46502b", skin: "#efc29c", hair: "#a8834f", pants: "#55585e" };
export const DimaFlat = ({ x, y, s = 1, t, flip = false, L, R, mouth = 1, rage = 0, look = 0, sit = 0, walk = 0, phase = 0, pal, beanie, droop = 0, fear = 0, round = 0, iris = "#6b4a2a", messy = 0, lookY = 0, tired = 0, face, bloodshot = 0, white = 0, jit = [0, 0], lidBase = 0.46, noRim = false, lean = 0, flush = 0 }: { x: number; y: number; s?: number; t: number; flip?: boolean; L: Wrist; R: Wrist; mouth?: number; rage?: number; look?: number; sit?: number; walk?: number; phase?: number; pal?: Pal; beanie?: string; droop?: number; fear?: number; round?: number; iris?: string; messy?: number; lookY?: number; tired?: number; face?: "grin" | "smile" | "bliss" | "smirk"; bloodshot?: number; white?: number; jit?: [number, number]; lidBase?: number; noRim?: boolean; lean?: number; flush?: number }) => {
  const drop = sit * 150;
  const fe = Math.max(0, Math.min(1, fear)) * (1 - Math.min(1, rage * 1.5)); // страх виден на спокойном лице
  const JK = pal?.jk ?? "#3b4d63";
  const JK_SH = pal?.jkSh ?? "#2a384a";
  const SKIN = pal?.skin ?? "#f2c7a0";
  const HAIR = pal?.hair ?? "#3a2618";
  const PANTS = pal?.pants ?? "#2f4566";
  const br = Math.sin(t * 3.1) * 3;
  const shY = -560 + br;
  const m = Math.max(0, Math.min(1, mouth));
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} >
      <ellipse cx={6 + sit * 120} cy={2} rx={120 + sit * 70} ry={22} fill="url(#contactSh)" />
      <g filter={noRim ? undefined : "url(#rimLight)"}>
      {[-1, 1].map((d) => (
        <LegIK key={d} hip={[d * 32, -300 + drop]} ankle={[d * 38 + (178 + d * 10 - d * 38) * sit + walk * Math.sin(phase + (d > 0 ? 0 : Math.PI)) * 46, -24 - walk * Math.max(0, Math.cos(phase + (d > 0 ? 0 : Math.PI))) * 34]} l1={146} l2={136} r={[30, 26, 22]} c1={PANTS} c2={PANTS} foot={<FlatShoe />} />
      ))}
      <g transform={`translate(${jit[0]} ${drop + jit[1]}) rotate(${lean} 0 -300)`}>
      {/* левая рука — зеркало правой: IK в отражённом пространстве, локоть сгибается в свою сторону, кисть левая */}
      <g transform="scale(-1 1)">
        <ArmIK sh={[78, shY + 18]} wrist={[-L.w[0], L.w[1]]} l1={120} l2={112} r={[22, 19, 16]} c1={JK_SH} c2={JK_SH} hand={(world) => <HumanHand skin={SKIN} world={world} item={L.item} s={1.1} mirror />} />
      </g>
      {/* куртка: простой силуэт, молния, тень */}
      <path d={`M-84 ${shY + 8} C-98 -480 -96 -360 -88 -296 L88 -296 C96 -360 98 -480 84 ${shY + 8} C56 ${shY - 18} -56 ${shY - 18} -84 ${shY + 8} Z`} fill={JK} {...O} />
      <path d={`M44 ${shY - 6} C76 -480 80 -360 76 -296 L88 -296 C96 -360 98 -480 84 ${shY + 8} Z`} fill={JK_SH} />
      <path d={`M0 ${shY - 6} V-296`} stroke={JK_SH} strokeWidth={5} />
      <path d="M-88 -318 H88" stroke={JK_SH} strokeWidth={10} />
      {/* голова: одна объёмная причёска, лицо с сужающейся челюстью, сонные глаза; без реплики — обычное лицо */}
      <g transform={`translate(0 ${-690 + br}) rotate(${rage * Math.sin(t * 40) * 2})`}>
        <path d="M-16 100 V150 H16 V100 Z" fill="#dcae86" {...O} strokeWidth={4} />
        {/* уши */}
        {[-1, 1].map((d) => (
          <g key={d}>
            <path d={`M${d * 70} -4 C${d * 98} -14 ${d * 100} 34 ${d * 72} 40 Z`} fill={SKIN} {...O} strokeWidth={4} />
            <path d={`M${d * 76} 4 C${d * 90} 6 ${d * 88} 26 ${d * 76} 28`} stroke="#c98d6a" strokeWidth={3} fill="none" />
          </g>
        ))}
        {/* лицо */}
        <path d={round ? "M-80 -26 C-82 -100 -42 -120 0 -120 C42 -120 82 -100 80 -26 C80 44 62 102 0 108 C-62 102 -80 44 -80 -26 Z" : "M-74 -30 C-76 -100 -40 -118 0 -118 C40 -118 76 -100 74 -30 C72 40 50 100 0 110 C-50 100 -72 40 -74 -30 Z"} fill={SKIN} {...O} />
        <path d="M40 -112 C70 -96 76 -50 72 -10 C68 40 50 92 14 108 C44 80 58 30 58 -20 C58 -60 52 -92 40 -112 Z" fill="#e2b088" opacity={0.7} />
        {flush > 0 && (
          <g opacity={flush}>
            <defs>
              <radialGradient id={`fl${Math.round(x)}`} cx="50%" cy="50%" r="50%"><stop offset="0%" stopColor="#e8402e" stopOpacity={0.75} /><stop offset="100%" stopColor="#e8402e" stopOpacity={0} /></radialGradient>
            </defs>
            <ellipse cx={0} cy={-70} rx={66} ry={38} fill={`url(#fl${Math.round(x)})`} />
            <ellipse cx={-44} cy={40} rx={30} ry={22} fill={`url(#fl${Math.round(x)})`} />
            <ellipse cx={44} cy={40} rx={30} ry={22} fill={`url(#fl${Math.round(x)})`} />
          </g>
        )}
        <ellipse cx={-42} cy={46} rx={14} ry={8} fill="#e89a86" opacity={0.3 + rage * 0.6} />
        <ellipse cx={42} cy={46} rx={14} ry={8} fill="#e89a86" opacity={0.3 + rage * 0.6} />
        {/* причёска: одна масса с прядями чёлки */}
        {messy ? (
          /* растрёпанные волосы: торчащие во все стороны пряди */
          <path d="M-84 6 C-96 -10 -100 -30 -88 -44 L-108 -60 L-82 -70 C-90 -96 -76 -118 -54 -128 L-62 -158 L-30 -140 C-20 -150 -6 -156 8 -156 L18 -182 L34 -150 C50 -148 64 -140 74 -126 L104 -136 L88 -104 C96 -88 98 -70 96 -54 L118 -44 L92 -30 C92 -12 88 0 82 8 C76 -14 70 -28 60 -38 L56 -18 L42 -40 C34 -46 22 -50 10 -52 L4 -24 L-8 -50 C-20 -50 -32 -46 -40 -42 L-48 -16 L-56 -40 C-64 -34 -72 -24 -76 -14 Z" fill={HAIR} {...O} />
        ) : (
          <path d="M-78 4 C-88 -56 -74 -122 -16 -134 C34 -144 84 -122 88 -64 C90 -34 84 -8 78 6 C74 -20 68 -36 58 -46 C60 -32 54 -22 44 -16 C38 -34 26 -46 10 -52 C14 -36 8 -26 -2 -20 C-10 -38 -24 -48 -40 -50 C-34 -34 -38 -24 -48 -18 C-54 -32 -64 -38 -70 -32 C-74 -16 -76 -6 -78 4 Z" fill={HAIR} {...O} />
        )}
        {beanie ? (
          <g>
            {/* шапка-бини с отворотом поверх волос */}
            <path d="M-80 -46 C-86 -120 -42 -156 0 -156 C42 -156 86 -120 80 -46 Z" fill={beanie} {...O} />
            <path d="M-30 -146 C-34 -110 -36 -80 -36 -56 M20 -150 C22 -112 22 -82 20 -56" stroke="#16120e" strokeOpacity={0.25} strokeWidth={4} fill="none" />
            <rect x={-86} y={-66} width={172} height={26} rx={10} fill={beanie} {...O} />
            <path d="M-80 -54 H80" stroke="#16120e" strokeOpacity={0.3} strokeWidth={4} />
          </g>
        ) : (
          <path d="M-46 -112 C-22 -126 12 -128 36 -116 M4 -92 C26 -102 54 -96 66 -82" stroke="#5c3e26" strokeWidth={6} fill="none" strokeLinecap="round" />
        )}
        {/* глаза: радужка, блик, тяжёлое веко с ресницей в уголке */}
        <defs>
          {[-1, 1].map((d) => <clipPath key={d} id={`dfe${d}${x}`}><ellipse cx={d * (30 + rage * 6)} cy={-2 - rage * 6} rx={20 * (1 + rage * 0.5)} ry={23 * (1 + rage * 0.5)} /></clipPath>)}
        </defs>
        {[-1, 1].map((d) => {
          // злость: глаза на выкате (больше, веко поднято, зрачок-точка); спокойно — сонные
          const es = 1 + rage * 0.5;
          const lid = face === "bliss" ? 1.4 : Math.max(0, Math.min(0.9, lidBase * (1 - rage) + droop + tired * 0.18 - fe * 0.42));
          const ex = d * (30 + rage * 6);
          const pr = (1 - rage * 0.55) * (1 - fe * 0.45) * (1 - white * 0.88);
          return (
            <g key={d}>
              <ellipse cx={ex} cy={-2 - rage * 6} rx={20 * es} ry={23 * es} fill="#fbf7ee" />
              <g clipPath={`url(#dfe${d}${x})`}>
                <circle cx={ex + look * 11} cy={5 - rage * 8 + lookY * 9} r={(iris !== "#6b4a2a" ? 13 : 11) * pr} fill={iris} />
                {iris !== "#6b4a2a" && <circle cx={ex + look * 11} cy={5 - rage * 8 + lookY * 9} r={13 * pr} fill="none" stroke={LINE} strokeOpacity={0.5} strokeWidth={3} />}
                <circle cx={ex + look * 11} cy={5 - rage * 8 + lookY * 9} r={5.5 * pr} fill={LINE} />
                <circle cx={ex + look * 11 - 3} cy={2 - rage * 8 + lookY * 9} r={2.4 * (1 - white)} fill="#fff" />
                {bloodshot > 0 && [0, 1, 2, 3, 4].map((j) => { const a = j * 1.26 + 0.4, r0 = 26 * es; return <path key={j} d={`M${ex + Math.cos(a) * r0} ${-2 - rage * 6 + Math.sin(a) * r0} q${-Math.cos(a) * 6 + 3} ${-Math.sin(a) * 6} ${-Math.cos(a) * 12} ${-Math.sin(a) * 12}`} stroke="#e0302a" strokeWidth={2.2} fill="none" opacity={bloodshot} />; })}
                <rect x={ex - 34} y={-44} width={68} height={lid * 46 + 17 * (1 - rage)} fill={SKIN} />
                <path d={`M${ex - 22} ${-25 + lid * 46} Q${ex} ${-21 + lid * 46} ${ex + 22} ${-25 + lid * 46}`} stroke={LINE} strokeWidth={4.5} fill="none" strokeLinecap="round" />
              </g>
              <ellipse cx={ex} cy={-2 - rage * 6} rx={20 * es} ry={23 * es} fill="none" stroke={LINE} strokeWidth={3.5} />
              <path d={`M${ex + d * 18} ${-24 + lid * 46} l${d * 8} -4`} stroke={LINE} strokeWidth={3} strokeLinecap="round" />
              <path d={`M${ex - 14} 26 Q${ex} 32 ${ex + 14} 26`} stroke="#d49a7a" strokeWidth={3} fill="none" />
              {tired > 0 && <path d={`M${ex - 19} 24 Q${ex} 38 ${ex + 19} 24`} stroke="#7a4f7e" strokeWidth={6} fill="none" strokeLinecap="round" opacity={tired * 0.55} />}
              {face === "bliss" && <path d={`M${ex - 17} 2 Q${ex} -14 ${ex + 17} 2`} stroke={LINE} strokeWidth={5} fill="none" strokeLinecap="round" />}
              {/* брови: сужаются к краю; при крике сведены */}
              <path transform={`translate(0 ${-fe * 7}) rotate(${d * fe * 16} ${d * 31} -32)`} d={`M${d * 12} ${-30 + rage * 9} C${d * 26} ${-38 - rage * 2} ${d * 40} ${-40 - rage * 6} ${d * 50} ${-36 - rage * 10} L${d * 48} ${-30 - rage * 10} C${d * 38} ${-32 - rage * 6} ${d * 24} ${-30} ${d * 12} ${-24 + rage * 9} Z`} fill={HAIR} stroke={HAIR} strokeWidth={2} strokeLinejoin="round" />
            </g>
          );
        })}
        {/* страх: капля пота стекает по виску */}
        {(fe > 0.25 || face === "smile") && (() => {
          const ph = (t * 0.6) % 1;
          return <path transform={`translate(${66} ${-70 + ph * 70})`} d="M0 -14 C6 -4 10 4 6 10 C3 14 -3 14 -6 10 C-10 4 -6 -4 0 -14 Z" fill="#bfe6ff" stroke={LINE} strokeWidth={3} opacity={Math.max(fe, face === "smile" ? 0.9 : 0) * (1 - ph * 0.6)} />;
        })()}
        {/* нос */}
        <path d="M-2 14 C4 26 8 34 0 38 C-4 40 -8 38 -10 36" stroke={LINE} strokeWidth={3.5} fill="none" strokeLinecap="round" />
        {face === "grin" ? (
          <g>
            {/* оскал: стиснутые зубы, рот растянут */}
            <path d={`M-42 60 Q0 52 42 60 Q38 ${78 + 18 * m} 0 ${82 + 20 * m} Q-38 ${78 + 18 * m} -42 60 Z`} fill="#4a1414" {...O} strokeWidth={4} />
            <path d={`M-36 61 Q0 55 36 61 L34 ${68 + 4 * m} Q0 ${63 + 4 * m} -34 ${68 + 4 * m} Z`} fill="#fff" />
            <path d={`M-30 ${76 + 14 * m} Q0 ${80 + 16 * m} 30 ${76 + 14 * m} L28 ${70 + 12 * m} Q0 ${74 + 14 * m} -28 ${70 + 12 * m} Z`} fill="#fff" />
            {[-20, -7, 7, 20].map((tx) => <path key={tx} d={`M${tx} 58 V${80 + 16 * m}`} stroke="#4a1414" strokeWidth={2} />)}
          </g>
        ) : face === "smile" ? (
          <g>
            {/* натянутая улыбка перед мамой */}
            <path d={`M-40 58 Q0 ${96 + 8 * m} 40 58 Q0 70 -40 58 Z`} fill="#fff" {...O} strokeWidth={4} />
            <path d="M-40 58 l-8 -6 M40 58 l8 -6" stroke={LINE} strokeWidth={3.5} strokeLinecap="round" />
            {[-18, 0, 18].map((tx) => <path key={tx} d={`M${tx} 64 V${80 + 4 * m}`} stroke="#c9b9a8" strokeWidth={2} />)}
          </g>
        ) : face === "bliss" ? (
          <path d={`M-22 64 Q0 ${82 + 6 * m} 22 64`} stroke={LINE} strokeWidth={5} fill={m > 0.1 ? "#4a1414" : "none"} strokeLinecap="round" />
        ) : face === "smirk" && m <= 0.1 ? (
          <path d="M-14 70 Q6 73 24 60" stroke={LINE} strokeWidth={4} fill="none" strokeLinecap="round" />
        ) : m > 0.1 && rage > 0.5 ? (
          <g>
            {/* смешной крик: рот круглый «О» */}
            <ellipse cx={0} cy={72} rx={22 + 6 * m} ry={20 + 22 * m} fill="#4a1414" {...O} strokeWidth={4} />
            <path d={`M-14 ${56 - 12 * m} Q0 ${52 - 14 * m} 14 ${56 - 12 * m}`} stroke="#fff" strokeWidth={6} strokeLinecap="round" fill="none" />
            <ellipse cx={0} cy={80 + 14 * m} rx={13} ry={7} fill="#c45a5a" />
          </g>
        ) : m > 0.1 ? (
          <g>
            <path d={`M-32 60 C-22 54 22 54 32 60 C34 ${60 + 42 * m} 16 ${66 + 44 * m} 0 ${66 + 44 * m} C-16 ${66 + 44 * m} -34 ${60 + 42 * m} -32 60 Z`} fill="#4a1414" {...O} strokeWidth={4} />
            <path d="M-26 62 C-14 58 14 58 26 62 L24 70 C12 66 -12 66 -24 70 Z" fill="#fff" />
            <ellipse cx={0} cy={60 + 34 * m} rx={15} ry={8 * m} fill="#c45a5a" />
          </g>
        ) : (
          fe > 0.3 ? (
            <path d={`M-20 70 Q-13 ${64 + Math.sin(t * 30) * 2} -6 70 Q1 76 8 70 Q15 ${64 - Math.sin(t * 30) * 2} 22 70`} stroke={LINE} strokeWidth={4} fill="none" strokeLinecap="round" />
          ) : <g>
            <path d="M-16 66 C-6 70 8 70 18 64" stroke={LINE} strokeWidth={4} fill="none" strokeLinecap="round" />
            <path d="M-6 78 Q2 81 10 78" stroke="#d49a7a" strokeWidth={3} fill="none" strokeLinecap="round" />
          </g>
        )}
        {rage > 0.3 && (
          <g transform="translate(56 -100) scale(0.85)">
            {[0, 90, 180, 270].map((a) => <path key={a} transform={`rotate(${a})`} d="M4 -18 Q4 -4 18 -4" stroke="#d32f2f" strokeWidth={7} fill="none" strokeLinecap="round" />)}
          </g>
        )}
      </g>
      <ArmIK sh={[78, shY + 18]} wrist={R.w} l1={120} l2={112} r={[23, 19, 16]} c1={JK} c2={JK} hand={(world) => <HumanHand skin={SKIN} world={world} item={R.item} s={1.1} mirror />} />
      </g>
      </g>
    </g>
  );
};

/** Валера v3: полностью чёрный высокий силуэт, рваные края, белые светящиеся глаза; пальцы длинные, без когтей. */
export const ValeraBlack = ({ x, y, s = 1, t, flip = false, L, R, talk = 0, look = 0, lookY = 0, lean = 6, squint = 0, id = "vb", smile = 0, walk = 0, phase = 0, pupil = 1 }: { x: number; y: number; s?: number; t: number; flip?: boolean; L: Wrist; R: Wrist; talk?: number; look?: number; lookY?: number; lean?: number; squint?: number; id?: string; smile?: number; walk?: number; phase?: number; pupil?: number }) => {
  const B = "#060607";
  const B2 = "#141418";
  const br = Math.sin(t * 1.7) * 5;
  const shY = -1110 + br;
  const mo = Math.max(0, talk) * 40;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`} >
      <ellipse cx={10} cy={2} rx={150} ry={24} fill="url(#contactSh)" />
      <g filter="url(#rimCold)">
      {[-1, 1].map((d) => (
        <LegIK key={d} hip={[d * 30, -640]} ankle={[d * 46 + walk * Math.sin(phase + (d > 0 ? 0 : Math.PI)) * 70, -22 - walk * Math.max(0, Math.cos(phase + (d > 0 ? 0 : Math.PI))) * 50]} l1={330} l2={300} r={[22, 16, 12]} c1={B} c2={B}
          foot={<path d="M-20 -14 C-24 -28 10 -30 40 -20 C74 -12 90 10 74 22 L-16 22 C-24 22 -26 4 -20 -14 Z" fill={B} stroke="#000" strokeWidth={4} />} />
      ))}
      <g transform={`rotate(${lean} 0 -640)`}>
        <g transform="scale(-1 1)">
          <ArmIK sh={[84, shY + 30]} wrist={[-L.w[0], L.w[1]]} l1={340} l2={310} r={[18, 14, 11]} c1={B} c2={B} hand={(world) => <DemonHand color={B2} world={world} item={L.item} s={1.6} mirror />} />
        </g>
        {/* туловище: худое, рваный подол */}
        <path d={`M-92 ${shY + 20} C-110 -960 -96 -800 -78 -640 L-60 -600 L-40 -650 L-22 -590 L0 -640 L22 -596 L44 -646 L64 -604 L78 -640 C96 -800 110 -960 92 ${shY + 20} C60 ${shY - 16} -60 ${shY - 16} -92 ${shY + 20} Z`} fill={B} stroke="#000" strokeWidth={4} />
        {/* рёбра еле видны */}
        {[0, 1, 2, 3].map((i) => <path key={i} d={`M-50 ${-1000 + i * 40} Q0 ${-980 + i * 40} 50 ${-1000 + i * 40}`} stroke={B2} strokeWidth={6} fill="none" />)}
        {/* шея */}
        <path d={`M-18 ${shY + 6} C-20 ${shY - 50} -14 ${shY - 100} -10 ${shY - 130} L10 ${shY - 130} C14 ${shY - 100} 20 ${shY - 50} 18 ${shY + 6} Z`} fill={B} />
        {/* голова: вытянутая, клочья «волос» */}
        <g transform={`translate(8 ${shY - 270}) rotate(${look * 5})`}>
          {Array.from({ length: 9 }, (_, i) => {
            const a = -150 + i * 15;
            const r = 120;
            const hx = Math.cos((a * Math.PI) / 180) * r * 0.8;
            const hy = Math.sin((a * Math.PI) / 180) * r;
            return <path key={i} d={`M${hx * 0.7} ${hy * 0.7} Q${hx * 1.1} ${hy * 1.05} ${hx * 1.25 + Math.sin(t * 2 + i) * 4} ${hy * 1.2 + 30}`} stroke={B} strokeWidth={14} strokeLinecap="round" fill="none" />;
          })}
          <path d="M-84 -30 C-92 -120 -50 -150 0 -150 C52 -150 94 -120 86 -30 C80 50 50 130 0 140 C-50 130 -78 50 -84 -30 Z" fill={B} stroke="#000" strokeWidth={4} />
          {/* белые глаза */}
          <defs>
            {[-1, 1].map((d) => <clipPath key={d} id={`${id}w${d}`}><ellipse cx={d * 36} cy={-14} rx={26} ry={34} transform={`rotate(${d * -14} ${d * 36} -14)`} /></clipPath>)}
          </defs>
          <g filter="url(#eyeGlow)">
            {[-1, 1].map((d) => (
              <g key={d}>
                <ellipse cx={d * 36} cy={-14} rx={26} ry={34} transform={`rotate(${d * -14} ${d * 36} -14)`} fill="#f4f6fa" />
                <g clipPath={`url(#${id}w${d})`}>
                  <circle cx={d * 36 + look * 15} cy={-10 + lookY * 18} r={2.8 * pupil} fill="#000" />
                  <rect x={d * 36 - 30} y={-50} width={60} height={squint * 60} fill={B} />
                </g>
              </g>
            ))}
          </g>
          {/* рот: тонкая белая щель или открытая пасть с неровными зубами */}
          {mo > 3 ? (
            <g>
              <path d={`M-40 70 Q0 ${60} 40 70 Q30 ${80 + mo} 0 ${84 + mo} Q-30 ${80 + mo} -40 70 Z`} fill="#000" stroke="#d8dce4" strokeWidth={3} />
              {[-28, -14, 0, 14, 28].map((tx, i) => <path key={i} d={`M${tx - 5} ${68 + Math.abs(tx) * 0.1} l5 ${8 + (i % 2) * 4} l5 ${-8 - (i % 2) * 4} Z`} fill="#e8ecf2" />)}
            </g>
          ) : smile > 0 ? (
            <path d={`M-46 ${68 - 6 * smile} Q0 ${76 + 30 * smile} 46 ${68 - 6 * smile}`} stroke="#d8dce4" strokeWidth={4} fill="none" strokeLinecap="round" />
          ) : (
            <path d="M-38 74 Q-10 82 0 76 Q14 70 38 80" stroke="#d8dce4" strokeWidth={3.5} fill="none" strokeLinecap="round" />
          )}
        </g>
        <ArmIK sh={[84, shY + 30]} wrist={R.w} l1={340} l2={310} r={[18, 14, 11]} c1={B} c2={B} hand={(world) => <DemonHand color={B2} world={world} item={R.item} s={1.6} mirror />} />
      </g>
    </g>
    </g>
  );
};
