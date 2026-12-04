import React from "react";
import { MONT } from "../pelmeni/kit";
import { DimaFlat, ValeraBlack } from "./chars2";

/* «Сосед в шкафу» — мама Людмила Петровна: отдельный персонаж в стиле DimaFlat (обводка #16120e, плоские заливки),
   живёт только в телефоне — полноэкранный видеозвонок: её вечерняя кухня, интерфейс звонка, окошко с камерой Димы. */
const LINE = "#16120e";
const O = { stroke: LINE, strokeWidth: 5, strokeLinejoin: "round" as const };
const SKIN = "#f0c2a0";
const HAIR = "#8a2e34";

/** голова мамы в единичных координатах (центр лица в 0,0, полуширина ~92) */
const MamaHead = ({ t, mouth, surprise, smile }: { t: number; mouth: number; surprise: number; smile: number }) => {
  const blink = t % 3.3 < 0.11;
  const lid = blink ? 1 : Math.max(0, 0.2 - surprise * 0.2);
  const eyH = 23 * (1 + surprise * 0.25);
  const curls: [number, number, number][] = [
    [-96, -40, 30], [-104, -4, 26], [-92, -84, 32], [-62, -118, 34], [-20, -138, 36], [24, -138, 36], [64, -120, 34], [94, -86, 32], [104, -42, 30], [100, -2, 26],
    [-40, -150, 26], [6, -158, 28], [48, -150, 26],
  ];
  return (
    <g>
      {/* причёска-химия: сначала обводка всех завитков, потом заливка — единый силуэт */}
      {curls.map(([x, y, r], i) => <circle key={`o${i}`} cx={x} cy={y} r={r + 5} fill={LINE} />)}
      {curls.map(([x, y, r], i) => <circle key={`f${i}`} cx={x} cy={y} r={r} fill={HAIR} />)}
      {curls.map(([x, y, r], i) => <path key={`h${i}`} d={`M${x - r * 0.5} ${y - r * 0.2} q${r * 0.4} ${-r * 0.5} ${r * 0.8} 0`} stroke="#b04a50" strokeWidth={4} fill="none" strokeLinecap="round" />)}
      {/* очки, поднятые на макушку */}
      <g transform="translate(0 -128)">
        {[-1, 1].map((d) => <ellipse key={d} cx={d * 30} cy={0} rx={24} ry={16} fill="#cfe6f0" fillOpacity={0.35} stroke="#c9a24a" strokeWidth={5} />)}
        <path d="M-6 0 H6" stroke="#c9a24a" strokeWidth={5} />
      </g>
      {/* уши и золотые серьги */}
      {[-1, 1].map((d) => (
        <g key={d}>
          <path d={`M${d * 86} -6 C${d * 112} -16 ${d * 112} 34 ${d * 86} 40 Z`} fill={SKIN} {...O} strokeWidth={4} />
          <circle cx={d * 98} cy={52} r={11} fill="none" stroke="#e3c04a" strokeWidth={6} />
        </g>
      ))}
      {/* лицо: круглее, с мягкими щеками */}
      <path d="M-92 -20 C-94 -104 -50 -126 0 -126 C50 -126 94 -104 92 -20 C92 52 62 112 0 120 C-62 112 -92 52 -92 -20 Z" fill={SKIN} {...O} />
      <path d="M50 -118 C84 -96 92 -50 88 0 C84 56 58 104 20 116 C56 86 70 36 70 -12 C70 -60 64 -98 50 -118 Z" fill="#e2a888" opacity={0.6} />
      {/* чёлка из завитков поверх лба */}
      {[[-60, -104, 22], [-24, -116, 24], [16, -118, 24], [54, -106, 22]].map(([x, y, r], i) => (
        <g key={i}><circle cx={x} cy={y} r={r + 5} fill={LINE} /><circle cx={x} cy={y} r={r} fill={HAIR} /></g>
      ))}
      <ellipse cx={-50} cy={44} rx={22} ry={12} fill="#e8707a" opacity={0.45 + smile * 0.2} />
      <ellipse cx={50} cy={44} rx={22} ry={12} fill="#e8707a" opacity={0.45 + smile * 0.2} />
      {/* глаза в clipPath: белок, карие радужки, голубые тени на веках, ресницы */}
      <defs>
        {[-1, 1].map((d) => <clipPath key={d} id={`mme${d}`}><ellipse cx={d * 38} cy={-8} rx={22} ry={eyH} /></clipPath>)}
      </defs>
      {[-1, 1].map((d) => (
        <g key={d}>
          <ellipse cx={d * 38} cy={-8} rx={22} ry={eyH} fill="#fff" />
          <g clipPath={`url(#mme${d})`}>
            <circle cx={d * 38 + 2} cy={-6} r={11} fill="#6b4a2a" />
            <circle cx={d * 38 + 2} cy={-6} r={5.5} fill={LINE} />
            <circle cx={d * 38 - 2} cy={-10} r={3} fill="#fff" />
            <rect x={d * 38 - 26} y={-8 - eyH - 2} width={52} height={(eyH * 2 + 4) * lid} fill="#7a9ad8" />
            <path d={`M${d * 38 - 24} ${-8 - eyH + (eyH * 2 + 4) * lid} H${d * 38 + 24}`} stroke={LINE} strokeWidth={5} />
          </g>
          <ellipse cx={d * 38} cy={-8} rx={22} ry={eyH} fill="none" stroke={LINE} strokeWidth={5} />
          <path d={`M${d * 38 + d * 18} ${-8 - eyH * 0.7} l${d * 10} -8 M${d * 38 + d * 22} ${-8 - eyH * 0.3} l${d * 11} -4`} stroke={LINE} strokeWidth={4} strokeLinecap="round" />
          {/* нарисованные брови-ниточки */}
          <path d={`M${d * 16} ${-44 - surprise * 14} Q${d * 40} ${-62 - surprise * 18} ${d * 64} ${-46 - surprise * 10}`} stroke="#5a2a20" strokeWidth={5} fill="none" strokeLinecap="round" />
        </g>
      ))}
      <path d="M-4 0 C-8 22 -14 34 -4 40 C2 44 10 42 14 38" stroke={LINE} strokeWidth={4} fill="none" strokeLinecap="round" />
      {/* рот: красная помада */}
      {mouth > 0.08 ? (
        <g>
          <ellipse cx={0} cy={72} rx={30 + smile * 6} ry={6 + mouth * 24} fill="#5a1a1a" stroke="#c0303a" strokeWidth={8} />
          <path d={`M-20 ${68 - mouth * 20} H20`} stroke="#fff" strokeWidth={7} strokeLinecap="round" />
        </g>
      ) : (
        <path d={`M-30 ${68 - smile * 4} Q0 ${68 + 14 + smile * 12} 30 ${68 - smile * 4}`} stroke="#c0303a" strokeWidth={9} fill="none" strokeLinecap="round" />
      )}
    </g>
  );
};

/** окошко камеры Димы (правый верхний угол) */
const Pip = ({ t, valera, rage, tree = 0, vTalk = 0, smile = false }: { t: number; valera: number; rage: number; tree?: number; vTalk?: number; smile?: boolean }) => (
  <g>
    <defs>
      <clipPath id="pipClip"><rect x={772} y={118} width={250} height={350} rx={28} /></clipPath>
    </defs>
    <g clipPath="url(#pipClip)">
      <rect x={772} y={118} width={250} height={350} fill="#1a1610" />
      <circle cx={850} cy={140} r={120} fill="#ffc878" opacity={0.18} />
      {tree > 0 && (
        <g transform="translate(985 470)">
          {/* ёлка с гирляндой за Валерой */}
          <rect x={-8} y={-30} width={16} height={30} fill="#4a2e16" />
          {[[0, 120, 70], [-60, 100, 56], [-110, 78, 42], [-150, 52, 30]].map(([y, w, h], i) => <path key={i} d={`M${-w / 2} ${y - 30} L0 ${y - 30 - h} L${w / 2} ${y - 30} Z`} fill={i % 2 ? "#1f6b34" : "#25803e"} stroke="#0e2a14" strokeWidth={3} />)}
          {Array.from({ length: 12 }, (_, i) => <circle key={i} cx={Math.sin(i * 2.4) * (12 + (i % 4) * 9)} cy={-50 - i * 11} r={4} fill={["#ffd65a", "#ff4a3a", "#5ad0ff"][i % 3]} opacity={0.45 + 0.55 * (Math.sin(t * 5 + i) > 0 ? 1 : 0)} />)}
          <path d="M0 -232 l6 12 l13 1 l-10 8 l4 13 l-13 -7 l-13 7 l4 -13 l-10 -8 l13 -1 Z" fill="#ffd65a" stroke="#8a6a10" strokeWidth={2} />
        </g>
      )}
      {valera > 0 && (
        <g opacity={valera}>
          <ValeraBlack id="pipv" x={830} y={720} s={0.36} t={t} lean={18} R={{ w: [300, -1050 + Math.sin(t * 6) * 40] }} L={{ w: [-118, -470] }} talk={vTalk} look={1} smile={0.6} pupil={2.2} />
        </g>
      )}
      <DimaFlat x={910} y={720} s={0.56} t={t} R={{ w: [70, -360] }} L={{ w: [-100, -340] }} mouth={0} rage={rage} look={-0.4} face={smile ? "smile" : undefined} />
    </g>
    <rect x={772} y={118} width={250} height={350} rx={28} fill="none" stroke="#fff" strokeWidth={5} />
  </g>
);

/** полноэкранный видеозвонок */
export const MamaCallScreen = ({ t, k, mouth, surprise, smile, valera, dimaRage, tree = 0, vTalk = 0, dimaSmile = false }: { t: number; k: number; mouth: number; surprise: number; smile: number; valera: number; dimaRage: number; tree?: number; vTalk?: number; dimaSmile?: boolean }) => {
  // мама держит телефон в руке: лёгкое покачивание кадра
  const hx = Math.sin(t * 1.6) * 10, hy = Math.cos(t * 1.2) * 8, hr = Math.sin(t * 0.9) * 1.2;
  const lean = 1 + surprise * 0.06 + smile * 0.03;
  const nod = Math.sin(t * 2.3) * 3 + mouth * 6;
  const secs = Math.max(0, Math.floor(k));
  return (
    <g>
      <defs>
        <filter id="dof"><feGaussianBlur stdDeviation="5" /></filter>
        <radialGradient id="mamaLamp"><stop offset="0" stopColor="#ffd890" stopOpacity={0.7} /><stop offset="1" stopColor="#ffd890" stopOpacity={0} /></radialGradient>
        <linearGradient id="uiTop" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stopColor="#000" stopOpacity={0.7} /><stop offset="1" stopColor="#000" stopOpacity={0} /></linearGradient>
      </defs>
      <g transform={`translate(${hx} ${hy}) rotate(${hr} 540 960) translate(540 960) scale(1.06) translate(-540 -960)`}>
        {/* её вечерняя кухня, размытая как на фронталке */}
        <g filter="url(#dof)">
          <rect x={-60} y={-60} width={1200} height={2040} fill="#8a7a52" />
          <rect x={-60} y={1100} width={1200} height={900} fill="#c8c4b0" />
          {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M${-60 + i * 110} 1100 V1980`} stroke="#9a9888" strokeWidth={5} />)}
          {Array.from({ length: 8 }, (_, j) => <path key={j} d={`M-60 ${1100 + j * 110} H1140`} stroke="#9a9888" strokeWidth={5} />)}
          <rect x={-40} y={120} width={420} height={420} fill="#6a4a2a" stroke={LINE} strokeWidth={6} />
          <path d="M170 120 V540" stroke={LINE} strokeWidth={5} />
          <rect x={820} y={560} width={180} height={240} fill="#f4f1e6" stroke={LINE} strokeWidth={5} />
          <rect x={840} y={580} width={140} height={110} fill="#e8a040" />
          <circle cx={910} cy={630} r={34} fill="#5a3a20" />
          <circle cx={700} cy={260} r={260} fill="url(#mamaLamp)" />
          <path d="M700 -60 V180" stroke={LINE} strokeWidth={6} />
          <path d="M620 180 H780 L740 240 H660 Z" fill="#c84a3a" stroke={LINE} strokeWidth={6} />
        </g>
        {/* халат с цветочками */}
        <path d="M120 1920 C130 1500 220 1290 420 1230 L540 1380 L660 1230 C860 1290 950 1500 960 1920 Z" fill="#a83a7a" {...O} strokeWidth={7} />
        {Array.from({ length: 18 }, (_, i) => {
          const x = 200 + ((i * 173) % 680), y = 1330 + ((i * 97) % 560);
          return <g key={i} transform={`translate(${x} ${y})`}>{[0, 72, 144, 216, 288].map((a) => <circle key={a} cx={Math.cos((a * Math.PI) / 180) * 12} cy={Math.sin((a * Math.PI) / 180) * 12} r={9} fill="#f4d0e0" />)}<circle r={7} fill="#e3c04a" /></g>;
        })}
        <path d="M420 1230 L540 1380 L660 1230 C620 1210 604 1160 604 1020 L476 1020 C476 1160 460 1210 420 1230 Z" fill={SKIN} {...O} strokeWidth={6} />
        <path d="M476 1060 C510 1090 570 1090 604 1060" stroke="#d8a080" strokeWidth={8} fill="none" />
        <path d="M420 1230 L540 1420 L660 1230" fill="none" stroke="#7a2a5a" strokeWidth={16} strokeLinejoin="round" />
        {/* голова */}
        <g transform={`translate(540 ${770 + nod}) rotate(${Math.sin(t * 1.3) * 3}) scale(${2.55 * lean})`}>
          <MamaHead t={t} mouth={mouth} surprise={surprise} smile={smile} />
        </g>
      </g>
      {/* интерфейс звонка */}
      <rect x={0} y={0} width={1080} height={320} fill="url(#uiTop)" />
      <text x={60} y={150} fontFamily={MONT} fontWeight={900} fontSize={54} fill="#fff">Мама ❤</text>
      <text x={60} y={206} fontFamily={MONT} fontWeight={700} fontSize={34} fill="#d8d8d8">00:{String(secs).padStart(2, "0")}</text>
      <Pip t={t} valera={valera} rage={dimaRage} tree={tree} vTalk={vTalk} smile={dimaSmile} />
      {[[300, "#3a3a3e"], [540, "#e03a3a"], [780, "#3a3a3e"]].map(([x, c], i) => (
        <g key={i} transform={`translate(${x} 1760)`}>
          <circle r={66} fill={c as string} opacity={0.92} />
          {i === 0 && <path d="M-12 -26 a12 12 0 0 1 24 0 v24 a12 12 0 0 1 -24 0 Z M-24 0 a24 24 0 0 0 48 0 M0 24 v14" stroke="#fff" strokeWidth={6} fill="none" strokeLinecap="round" />}
          {i === 1 && <path d="M-34 6 C-20 -12 20 -12 34 6 L26 16 L12 8 V0 C4 -2 -4 -2 -12 0 V8 L-26 16 Z" fill="#fff" />}
          {i === 2 && <path d="M-30 -16 H14 V16 H-30 Z M14 -6 L32 -18 V18 L14 6" stroke="#fff" strokeWidth={6} fill="none" strokeLinejoin="round" />}
        </g>
      ))}
    </g>
  );
};
