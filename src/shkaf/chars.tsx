import React from "react";
import { DimaFace } from "../train/GostOld";

/* «Сосед в шкафу» — упрощённые персонажи: руки и ноги «резиновые шланги» без локтей/коленей,
   поэтому суставы не ломаются. Кость = вложенный <g> с поворотом в точке крепления. Стопы в (0,0), вверх −Y. */
const LINE = "#16120e";
const SW = 5;

/** Резиновая рука: поворот в плече (deg, 0 = вниз, + = вперёд), изгиб bend всегда наружу-вперёд. */
const HoseArm = ({ sh, a, len, w, c, bend = 0.18, hand }: { sh: [number, number]; a: number; len: number; w: number; c: string; bend?: number; hand: React.ReactNode }) => (
  <g transform={`translate(${sh[0]} ${sh[1]}) rotate(${-a})`}>
    <path d={`M0 -6 Q${len * Math.abs(bend)} ${len / 2} 0 ${len}`} stroke={LINE} strokeWidth={w + SW * 2} fill="none" strokeLinecap="round" />
    <path d={`M0 -6 Q${len * Math.abs(bend)} ${len / 2} 0 ${len}`} stroke={c} strokeWidth={w} fill="none" strokeLinecap="round" />
    <g transform={`translate(0 ${len}) rotate(${a})`}>{hand}</g>
  </g>
);

/** Кисть-«варежка»: ладонь сзади → предмет → большой палец спереди (сэндвич-хват). */
const Mitten = ({ c, r = 26, item, flip = false }: { c: string; r?: number; item?: React.ReactNode; flip?: boolean }) => (
  <g transform={flip ? "scale(-1 1)" : undefined}>
    <circle r={r} fill={c} stroke={LINE} strokeWidth={SW} />
    {item && <g transform={flip ? "scale(-1 1)" : undefined}>{item}</g>}
    <path d={`M${r * 0.3} ${-r * 0.2} C${r * 1.3} ${-r * 0.3} ${r * 1.3} ${r * 0.6} ${r * 0.4} ${r * 0.55}`} fill={c} stroke={LINE} strokeWidth={SW} strokeLinejoin="round" />
  </g>
);

/** Длинная тонкая кисть монстра: 4 пальца веером из своих костяшек + большой палец сбоку, без когтей. */
const LongHand = ({ c, item }: { c: string; item?: React.ReactNode }) => (
  <g>
    {[-30, -10, 10, 30].map((ang, i) => (
      <g key={i} transform={`rotate(${ang}) translate(0 10)`}>
        <path d={`M0 0 L0 ${70 - Math.abs(i - 1.5) * 10}`} stroke={LINE} strokeWidth={14 + SW * 2} strokeLinecap="round" />
        <path d={`M0 0 L0 ${70 - Math.abs(i - 1.5) * 10}`} stroke={c} strokeWidth={14} strokeLinecap="round" />
      </g>
    ))}
    <ellipse rx={24} ry={20} fill={c} stroke={LINE} strokeWidth={SW} />
    {item}
    <g transform="rotate(-70) translate(0 12)">
      <path d="M0 0 L0 34" stroke={LINE} strokeWidth={13 + SW * 2} strokeLinecap="round" />
      <path d="M0 0 L0 34" stroke={c} strokeWidth={13} strokeLinecap="round" />
    </g>
  </g>
);

const HoseLeg = ({ hip, foot, w, c, shoe }: { hip: [number, number]; foot: [number, number]; w: number; c: string; shoe: string }) => (
  <g>
    <path d={`M${hip[0]} ${hip[1]} L${foot[0]} ${foot[1] - 14}`} stroke={LINE} strokeWidth={w + SW * 2} strokeLinecap="round" />
    <path d={`M${hip[0]} ${hip[1]} L${foot[0]} ${foot[1] - 14}`} stroke={c} strokeWidth={w} strokeLinecap="round" />
    <ellipse cx={foot[0] + 12} cy={foot[1] - 8} rx={w * 0.95} ry={w * 0.45} fill={shoe} stroke={LINE} strokeWidth={SW} />
  </g>
);

export type ArmPose = { a: number; bend?: number; item?: React.ReactNode };

/** Дима: лицо DimaFace (как есть) + простое тело в куртке #3b4d63. */
export const DimaS = ({ x, y, s = 1, t, flip = false, armL = { a: 12 }, armR = { a: -12 }, mouth = "open", fear = 0.2, look = [0, 0] as [number, number], rage = 0 }: { x: number; y: number; s?: number; t: number; flip?: boolean; armL?: ArmPose; armR?: ArmPose; mouth?: "closed" | "open" | "o" | "grit"; fear?: number; look?: [number, number]; rage?: number }) => {
  const bob = Math.sin(t * 3) * 3;
  const JK = "#3b4d63";
  const JK_SH = "#2a384a";
  const SKIN = "#f0c9a6";
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <ellipse cx={0} cy={0} rx={90} ry={12} fill="#000" opacity={0.35} />
      <HoseLeg hip={[-30, -210]} foot={[-36, 0]} w={44} c="#33465f" shoe="#1b1b1f" />
      <HoseLeg hip={[30, -210]} foot={[40, 0]} w={44} c="#33465f" shoe="#1b1b1f" />
      <g transform={`translate(0 ${bob})`}>
        {/* задняя рука */}
        <HoseArm sh={[-74, -400]} a={-armL.a} len={190} w={36} c={JK} bend={-(armL.bend ?? 0.15)} hand={<Mitten c={SKIN} item={armL.item} flip />} />
        {/* куртка */}
        <path d="M-86 -430 C-96 -340 -96 -250 -86 -200 L86 -200 C96 -250 96 -340 86 -430 C50 -452 -50 -452 -86 -430 Z" fill={JK} stroke={LINE} strokeWidth={SW} />
        <path d="M0 -440 V-202" stroke={JK_SH} strokeWidth={6} />
        <path d="M60 -430 C76 -340 76 -260 66 -204" stroke={JK_SH} strokeWidth={12} fill="none" opacity={0.6} />
        {/* голова: DimaFace без изменений */}
        <g transform={`translate(0 -515) scale(0.21) translate(-540 -900)`}>
          <DimaFace t={t} mouth={mouth} fear={fear} look={look} veins={rage} bulge={1 + rage * 0.15} tremble={rage * 0.5} />
        </g>
        {/* передняя рука */}
        <HoseArm sh={[74, -400]} a={armR.a} len={190} w={36} c={JK} bend={armR.bend ?? 0.15} hand={<Mitten c={SKIN} item={armR.item} />} />
      </g>
    </g>
  );
};

/** Валера: высокий тёмный монстр в растянутом свитере, глаза в clipPath, длинные тонкие пальцы без когтей. */
export const ValeraS = ({ x, y, s = 1, t, flip = false, armL = { a: 8 }, armR = { a: -8 }, talk = 0, lid = 0.45, look = 0, lean = 0, id = "v" }: { x: number; y: number; s?: number; t: number; flip?: boolean; armL?: ArmPose; armR?: ArmPose; talk?: number; lid?: number; look?: number; lean?: number; id?: string }) => {
  const SK = "#3a3f3a";
  const SW_C = "#56603f";
  const br = Math.sin(t * 2) * 4;
  const mo = Math.max(0, talk) * 26;
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <ellipse cx={0} cy={0} rx={80} ry={11} fill="#000" opacity={0.35} />
      <HoseLeg hip={[-26, -470]} foot={[-34, 0]} w={30} c={SK} shoe="#232622" />
      <HoseLeg hip={[26, -470]} foot={[38, 0]} w={30} c={SK} shoe="#232622" />
      <g transform={`rotate(${lean} 0 -470) translate(0 ${br})`}>
        <HoseArm sh={[-70, -880]} a={-armL.a} len={470} w={26} c={SK} bend={-(armL.bend ?? 0.1)} hand={<LongHand c={SK} item={armL.item} />} />
        {/* свитер */}
        <path d="M-80 -900 C-92 -760 -90 -560 -74 -450 L74 -450 C90 -560 92 -760 80 -900 C40 -924 -40 -924 -80 -900 Z" fill={SW_C} stroke={LINE} strokeWidth={SW} />
        {[-800, -640].map((yy) => <path key={yy} d={`M-86 ${yy} H86`} stroke="#3d4630" strokeWidth={18} />)}
        <path d="M-30 -912 Q0 -890 30 -912" stroke="#3d4630" strokeWidth={10} fill="none" />
        {/* шея */}
        <path d="M0 -910 V-960" stroke={LINE} strokeWidth={28 + SW * 2} strokeLinecap="round" />
        <path d="M0 -910 V-960" stroke={SK} strokeWidth={28} strokeLinecap="round" />
        {/* голова */}
        <g transform="translate(0 -1050)">
          <ellipse rx={86} ry={104} fill={SK} stroke={LINE} strokeWidth={SW} />
          <defs>
            {[-1, 1].map((d) => (
              <clipPath key={d} id={`${id}eye${d}`}>
                <ellipse cx={d * 36} cy={-14} rx={28} ry={32} />
              </clipPath>
            ))}
          </defs>
          {[-1, 1].map((d) => (
            <g key={d}>
              <ellipse cx={d * 36} cy={-14} rx={28} ry={32} fill="#e9e4d2" />
              <g clipPath={`url(#${id}eye${d})`}>
                <circle cx={d * 36 + look * 10} cy={-8} r={9} fill={LINE} />
                {/* прямое веко -_- */}
                <rect x={d * 36 - 32} y={-50} width={64} height={lid * 64} fill={SK} />
                <path d={`M${d * 36 - 30} ${-50 + lid * 64} H${d * 36 + 30}`} stroke={LINE} strokeWidth={5} />
              </g>
              <ellipse cx={d * 36} cy={-14} rx={28} ry={32} fill="none" stroke={LINE} strokeWidth={SW} />
            </g>
          ))}
          {mo > 2 ? <ellipse cx={0} cy={52} rx={22} ry={mo / 2 + 3} fill="#1a0e0c" stroke={LINE} strokeWidth={4} /> : <path d="M-22 52 H22" stroke={LINE} strokeWidth={5} strokeLinecap="round" />}
        </g>
        <HoseArm sh={[70, -880]} a={armR.a} len={470} w={26} c={SK} bend={armR.bend ?? 0.1} hand={<LongHand c={SK} item={armR.item} />} />
      </g>
    </g>
  );
};
