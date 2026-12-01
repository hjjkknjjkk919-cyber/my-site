import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { MONT } from "../pelmeni/kit";
import { DimaD, RimDefs, ValeraD } from "./chars2";

/* «Сосед в шкафу» — пробные кадры графики: простой плоский 2D, тёмная грязная кухня (кадр 0) и комната (кадр 1). */
const FLOOR = 1560;
const O = { stroke: "#16120e", strokeWidth: 5, strokeLinejoin: "round" as const };
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

/* ── предметы ── */
const Kiriki = ({ empty = false, s = 1 }: { empty?: boolean; s?: number }) => (
  <g transform={`scale(${s}) translate(-34 -40)`}>
    <path d={empty ? "M0 8 L68 0 L72 86 C50 96 18 96 -2 88 Z" : "M0 6 L68 0 L72 90 L-2 94 Z"} fill="#d8a02a" {...O} />
    <path d="M0 6 L68 0 L66 -6 L2 0 Z" fill="#b07d16" {...O} strokeWidth={3} />
    <rect x={6} y={22} width={58} height={30} rx={4} fill="#b3171d" />
    <text x={35} y={43} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={15} fill="#fff4d6">КИРИКИ</text>
    <text x={35} y={72} textAnchor="middle" fontFamily={MONT} fontWeight={800} fontSize={10} fill="#5a3a08">с беконом</text>
    {empty && <path d="M10 88 L22 78 L30 90 L44 80 L56 92" stroke="#16120e" strokeWidth={3} fill="none" />}
  </g>
);
const Gazyava = ({ x, y }: { x: number; y: number }) => (
  <g transform={`translate(${x} ${y})`}>
    <path d="M-26 0 L-26 -120 C-26 -150 -10 -160 -10 -186 L-10 -204 L10 -204 L10 -186 C10 -160 26 -150 26 -120 L26 0 Z" fill="#3f8f45" opacity={0.92} {...O} />
    <rect x={-12} y={-218} width={24} height={16} rx={3} fill="#c62828" {...O} strokeWidth={4} />
    <rect x={-26} y={-104} width={52} height={44} fill="#e8e1c9" {...O} strokeWidth={4} />
    <text x={0} y={-76} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={13} fill="#2e6b33">ГАЗЯВА</text>
    <path d="M-16 -140 V-20" stroke="#a6e3a1" strokeWidth={5} opacity={0.5} strokeLinecap="round" />
    {[0, 1, 2, 3].map((i) => <circle key={i} cx={-8 + i * 6} cy={-40 - i * 22} r={3} fill="#c8f0c0" opacity={0.6} />)}
  </g>
);
const Phone = () => (
  <g transform="translate(-26 -92)">
    <rect x={0} y={0} width={56} height={104} rx={9} fill="#121418" {...O} strokeWidth={4} />
    <rect x={5} y={8} width={46} height={86} rx={4} fill="#f3d6b8" />
    {/* мама на видеосвязи */}
    <path d="M10 94 C12 74 44 74 46 94 Z" fill="#7b4fa0" />
    <circle cx={28} cy={54} r={13} fill="#f0c2a0" stroke="#16120e" strokeWidth={2} />
    <path d="M14 52 C14 34 42 34 42 52 C38 44 18 44 14 52 Z" fill="#8a4b2a" />
    <circle cx={23} cy={54} r={1.8} fill="#16120e" />
    <circle cx={33} cy={54} r={1.8} fill="#16120e" />
    <path d="M24 61 Q28 64 32 61" stroke="#16120e" strokeWidth={1.6} fill="none" />
    <text x={28} y={20} textAnchor="middle" fontFamily={MONT} fontWeight={800} fontSize={8} fill="#5a3a08">МАМА ❤</text>
  </g>
);

/* ── грязь и стены ── */
const Stains = ({ seed, x0, y0, w, h, n, c = "#2a2412", o = 0.35 }: { seed: number; x0: number; y0: number; w: number; h: number; n: number; c?: string; o?: number }) => (
  <g>
    {Array.from({ length: n }, (_, i) => (
      <ellipse key={i} cx={x0 + rnd(seed + i) * w} cy={y0 + rnd(seed + i + 50) * h} rx={20 + rnd(seed + i + 90) * 70} ry={14 + rnd(seed + i + 130) * 60} fill={c} opacity={o * (0.4 + rnd(seed + i + 170) * 0.6)} />
    ))}
  </g>
);
const Bulb = ({ x, y }: { x: number; y: number }) => (
  <g>
    <circle cx={x} cy={y + 30} r={420} fill="url(#bulbGlow)" />
    <path d={`M${x} 0 V${y}`} stroke="#16120e" strokeWidth={4} />
    <path d={`M${x - 70} ${y + 10} L${x + 70} ${y + 10} L${x + 40} ${y - 26} L${x - 40} ${y - 26} Z`} fill="#4b4a2a" {...O} />
    <circle cx={x} cy={y + 30} r={20} fill="#ffe7a3" {...O} strokeWidth={3} />
  </g>
);
const Window = ({ x, y, w, h }: { x: number; y: number; w: number; h: number }) => (
  <g>
    <rect x={x} y={y} width={w} height={h} fill="#0f1a2a" {...O} strokeWidth={10} />
    <circle cx={x + w * 0.7} cy={y + h * 0.28} r={26} fill="#c9d6c0" opacity={0.7} />
    {[0, 1, 2, 3, 4].map((i) => <rect key={i} x={x + 14 + i * (w / 5)} y={y + h - 70 - rnd(i + 7) * 90} width={w / 6} height={200} fill="#18202a" />)}
    {[0, 1, 2, 3, 4, 5].map((i) => <rect key={i} x={x + 26 + rnd(i + 30) * (w - 50)} y={y + h - 50 - rnd(i + 40) * 60} width={8} height={10} fill="#d9b24a" opacity={0.7} />)}
    <path d={`M${x + w / 2} ${y} V${y + h} M${x} ${y + h * 0.42} H${x + w}`} stroke="#3b3424" strokeWidth={10} />
    <rect x={x - 22} y={y + h} width={w + 44} height={22} fill="#5c5440" {...O} strokeWidth={4} />
  </g>
);

/* ── кухня ── */
const Kitchen = () => (
  <g>
    {/* стена: облезлые обои + кафель */}
    <rect x={0} y={0} width={1080} height={FLOOR} fill="#5d6143" />
    {Array.from({ length: 14 }, (_, i) => <path key={i} d={`M${i * 80} 0 V820`} stroke="#4f5338" strokeWidth={16} />)}
    <Stains seed={3} x0={0} y0={60} w={1080} h={700} n={16} c="#2e2a14" o={0.4} />
    <path d="M760 120 L800 150 L790 220 L760 260 Z" fill="#8a8c6c" {...O} strokeWidth={3} />
    <rect x={0} y={820} width={1080} height={FLOOR - 820} fill="#a3a48a" />
    {Array.from({ length: 15 }, (_, i) => <path key={i} d={`M${i * 74} 820 V${FLOOR}`} stroke="#6f705c" strokeWidth={3} />)}
    {Array.from({ length: 10 }, (_, i) => <path key={i} d={`M0 ${820 + i * 74} H1080`} stroke="#6f705c" strokeWidth={3} />)}
    <Stains seed={40} x0={0} y0={860} w={1080} h={640} n={18} c="#3c3418" o={0.32} />
    <path d="M300 830 L330 900 L318 960" stroke="#3a3626" strokeWidth={3} fill="none" />
    <Window x={70} y={250} w={300} h={380} />
    {/* верхние шкафчики */}
    <rect x={420} y={300} width={360} height={240} fill="#6e5a3c" {...O} />
    <path d="M600 300 V540" {...O} />
    <circle cx={585} cy={480} r={7} fill="#2a2016" />
    <circle cx={615} cy={480} r={7} fill="#2a2016" />
    {/* столешница, плита, мойка */}
    <rect x={380} y={1020} width={440} height={30} fill="#7d7766" {...O} />
    <rect x={390} y={1050} width={420} height={330} fill="#6e5a3c" {...O} />
    <path d="M600 1050 V1380" {...O} />
    <rect x={410} y={980} width={150} height={40} rx={6} fill="#8c8f92" {...O} />
    {[440, 500].map((cx) => <ellipse key={cx} cx={cx} cy={1000} rx={22} ry={8} fill="#2a2a2a" />)}
    <path d="M700 1020 V940 Q700 920 720 920 H740" stroke="#8c8f92" strokeWidth={10} fill="none" />
    <ellipse cx={706} cy={1030} rx={70} ry={10} fill="#3a3a36" />
    {/* старый холодильник с ржавчиной */}
    <rect x={20} y={820} width={180} height={560} rx={26} fill="#c9c3ad" {...O} />
    <path d="M20 1060 H200" {...O} />
    <rect x={170} y={900} width={12} height={100} rx={5} fill="#7d7766" />
    <Stains seed={70} x0={30} y0={1200} w={160} h={160} n={6} c="#7a4a22" o={0.5} />
    {/* высокий шкаф Валеры: дверца распахнута, внутри темно */}
    <rect x={840} y={360} width={230} height={1020} fill="#0b0a08" {...O} />
    <rect x={840} y={360} width={230} height={1020} fill="url(#closetDark)" />
    <path d="M840 360 L770 330 L770 1420 L840 1380 Z" fill="#5c4a30" {...O} />
    <circle cx={790} cy={880} r={8} fill="#2a2016" />
    {/* пол: линолеум */}
    <rect x={0} y={FLOOR - 180} width={1080} height={560} fill="#4a3a28" />
    {Array.from({ length: 9 }, (_, i) => <path key={i} d={`M${i * 140 - 60} ${FLOOR - 180} L${i * 170 - 200} 1920`} stroke="#3c2e1f" strokeWidth={4} />)}
    <Stains seed={90} x0={0} y0={FLOOR - 150} w={1080} h={420} n={12} c="#20180e" o={0.4} />
    {/* стол с клеёнкой */}
    <path d="M300 1430 H700 L720 1490 H280 Z" fill="#8a3b2e" {...O} />
    {Array.from({ length: 7 }, (_, i) => <circle key={i} cx={320 + i * 60} cy={1460} r={9} fill="#e3d6b0" opacity={0.6} />)}
    <rect x={300} y={1490} width={20} height={230} fill="#3a2c1c" {...O} strokeWidth={4} />
    <rect x={680} y={1490} width={20} height={230} fill="#3a2c1c" {...O} strokeWidth={4} />
    <Gazyava x={560} y={1440} />
    <g transform="translate(420 1446) rotate(-12)"><Kiriki empty s={0.8} /></g>
    {/* детали кухни: часы, шторки, магниты, полотенце, духовка, посуда */}
    <circle cx={250} cy={150} r={46} fill="#e8e1c9" {...O} />
    <path d="M250 150 V118 M250 150 L272 160" stroke="#16120e" strokeWidth={5} strokeLinecap="round" />
    <path d="M60 236 C110 300 120 420 90 640 L60 640 Z M380 236 C330 300 320 420 350 640 L380 640 Z" fill="#7a3d34" opacity={0.85} {...O} strokeWidth={3} />
    <path d="M50 236 H390" stroke="#3a3020" strokeWidth={10} strokeLinecap="round" />
    {[[60, 880, "#d94a3a"], [120, 910, "#3a8ad9"], [90, 960, "#e3c23a"]].map(([cx, cy, c], i) => <circle key={i} cx={cx as number} cy={cy as number} r={12} fill={c as string} {...O} strokeWidth={3} />)}
    <rect x={64} y={1100} width={60} height={70} fill="#efe6c8" {...O} strokeWidth={3} transform="rotate(-6 94 1135)" />
    <rect x={420} y={1090} width={160} height={150} rx={6} fill="#4a4a46" {...O} strokeWidth={4} />
    <rect x={436} y={1110} width={128} height={70} rx={4} fill="#1b1a16" />
    <path d="M590 1060 V1200" stroke="#16120e" strokeWidth={4} />
    <path d="M598 1066 C640 1066 640 1180 600 1190 Z" fill="#c9b27a" {...O} strokeWidth={3} />
    {[0, 1, 2].map((i) => <ellipse key={i} cx={690 + i * 8} cy={1006 - i * 10} rx={34} ry={8} fill="#d8d2c4" {...O} strokeWidth={3} />)}
    <rect x={640} y={430} width={40} height={60} fill="#b23a2a" {...O} strokeWidth={3} />
    <rect x={690} y={420} width={30} height={70} fill="#3a6a8a" {...O} strokeWidth={3} />
    <Bulb x={520} y={210} />
  </g>
);

/* ── комната: шкаф с вешалками, ковёр, телик, стол с компом и стулом, книжный шкаф, окно, батарея ── */
const Book = ({ x, y, w, h, c, tilt = 0 }: { x: number; y: number; w: number; h: number; c: string; tilt?: number }) => (
  <g transform={`rotate(${tilt} ${x} ${y + h})`}>
    <rect x={x} y={y} width={w} height={h} fill={c} {...O} strokeWidth={3} />
    <path d={`M${x + 3} ${y + 10} H${x + w - 3} M${x + 3} ${y + h - 12} H${x + w - 3}`} stroke="#e8d9a8" strokeWidth={2} opacity={0.7} />
  </g>
);
const BOOKC = ["#7a2626", "#2e4a6a", "#5a6a2e", "#8a6a2a", "#4a2e5a", "#a3542e", "#2e5a52", "#6a6a6a"];
const Room = () => (
  <g>
    {/* обои с ромбами */}
    <rect x={0} y={0} width={1080} height={FLOOR} fill="#4a4636" />
    {Array.from({ length: 13 }, (_, i) => Array.from({ length: 18 }, (_, j) => (
      <path key={`${i}-${j}`} d={`M${i * 90 + (j % 2) * 45} ${j * 90 + 20} l14 22 l-14 22 l-14 -22 Z`} fill="#56513e" />
    )))}
    <Stains seed={11} x0={0} y0={0} w={1080} h={1300} n={20} c="#221d10" o={0.45} />
    <path d="M520 0 V60 M640 40 L700 120 L690 60" stroke="#2a2618" strokeWidth={4} fill="none" />
    {/* плинтус */}
    <rect x={0} y={FLOOR - 170} width={1080} height={26} fill="#3a2c1c" {...O} strokeWidth={3} />
    {/* шкаф Валеры: дверца открыта, внутри вешалки с одеждой */}
    <rect x={10} y={290} width={280} height={1110} fill="#0b0a08" {...O} />
    <path d="M24 340 H276" stroke="#5a4a32" strokeWidth={8} strokeLinecap="round" />
    {[[50, "#7a3a3a", 300], [110, "#3a5a7a", 360], [175, "#6a6a3a", 280], [235, "#4a4a4a", 420]].map(([hx, c, len], i) => (
      <g key={i} opacity={0.55}>
        <path d={`M${hx} 340 q0 -14 10 -14 M${(hx as number) - 34} 378 L${hx} 352 L${(hx as number) + 34} 378 Z`} stroke="#8a8070" strokeWidth={4} fill="none" />
        <path d={`M${(hx as number) - 36} 380 H${(hx as number) + 36} L${(hx as number) + 40} ${380 + (len as number)} H${(hx as number) - 40} Z`} fill={c as string} {...O} strokeWidth={3} />
      </g>
    ))}
    <rect x={10} y={290} width={280} height={1110} fill="url(#closetDark)" />
    <path d="M290 290 L360 262 L360 1430 L290 1400 Z" fill="#6b4e2e" {...O} />
    <path d="M300 320 L350 300 V700 L300 716 Z M300 760 L350 744 V1380 L300 1376 Z" fill="none" stroke="#4a3420" strokeWidth={4} />
    <circle cx={346} cy={850} r={8} fill="#c9a24a" {...O} strokeWidth={2} />
    <rect x={0} y={266} width={310} height={30} fill="#5a4026" {...O} />
    <rect x={40} y={210} width={100} height={56} fill="#8a6a3a" {...O} strokeWidth={3} />
    <rect x={160} y={226} width={90} height={40} fill="#6a5a4a" {...O} strokeWidth={3} />
    {/* ковёр на стене целиком */}
    <g>
      <rect x={390} y={300} width={400} height={300} rx={8} fill="#7a2626" {...O} />
      <rect x={414} y={324} width={352} height={252} fill="none" stroke="#c9a24a" strokeWidth={7} />
      <rect x={432} y={342} width={316} height={216} fill="none" stroke="#3a5a6a" strokeWidth={5} />
      <path d="M590 360 L730 450 L590 540 L450 450 Z" fill="#3a5a6a" stroke="#c9a24a" strokeWidth={6} />
      <path d="M590 400 L670 450 L590 500 L510 450 Z" fill="#7a2626" stroke="#e3c87a" strokeWidth={4} />
      <circle cx={590} cy={450} r={14} fill="#e3c87a" />
      {[[440, 370], [740, 370], [440, 530], [740, 530]].map(([cx, cy], i) => <circle key={i} cx={cx} cy={cy} r={10} fill="#c9a24a" />)}
      {Array.from({ length: 20 }, (_, i) => <path key={i} d={`M${400 + i * 20} 600 v14`} stroke="#c9a24a" strokeWidth={4} />)}
    </g>
    {/* окно с занавеской и батарея */}
    <Window x={830} y={250} w={220} h={330} />
    <path d="M820 236 C860 300 860 460 836 600 L820 600 Z" fill="#6a6a4a" opacity={0.85} {...O} strokeWidth={3} />
    <rect x={850} y={680} width={190} height={130} rx={8} fill="#9a9a90" {...O} strokeWidth={4} />
    {Array.from({ length: 8 }, (_, i) => <path key={i} d={`M${866 + i * 22} 690 V800`} stroke="#6a6a62" strokeWidth={6} />)}
    {/* книжный шкаф */}
    <rect x={820} y={860} width={250} height={540} fill="#4e3820" {...O} />
    {[0, 1, 2, 3].map((r) => (
      <g key={r}>
        <rect x={836} y={884 + r * 128} width={218} height={104} fill="#1e160c" />
        {Array.from({ length: 7 }, (_, i) => {
          const w = 20 + rnd(r * 9 + i) * 14;
          const h = 70 + rnd(r * 9 + i + 40) * 30;
          const bx = 840 + i * 30;
          return bx + w < 1052 ? <Book key={i} x={bx} y={988 + r * 128 - h} w={w} h={h} c={BOOKC[(r * 3 + i) % 8]} tilt={i === 6 ? 14 : 0} /> : null;
        })}
        <rect x={826} y={988 + r * 128} width={238} height={14} fill="#5e4428" {...O} strokeWidth={3} />
      </g>
    ))}
    <path d="M1000 860 q-20 -60 10 -90 M1010 860 q10 -70 40 -80 M1005 860 q-40 -40 -50 -70" stroke="#4a6a2e" strokeWidth={8} fill="none" strokeLinecap="round" />
    <rect x={985} y={830} width={44} height={32} fill="#a3542e" {...O} strokeWidth={3} />
    {/* пол: паркет «ёлочкой», дорожка */}
    <rect x={0} y={FLOOR - 144} width={1080} height={560} fill="#3e3222" />
    {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M0 ${FLOOR - 144 + i * 46} H1080`} stroke="#33291b" strokeWidth={4} />)}
    {Array.from({ length: 30 }, (_, i) => <path key={i} d={`M${(i % 6) * 190 + ((Math.floor(i / 6) % 2) * 95)} ${FLOOR - 144 + Math.floor(i / 6) * 92} v46`} stroke="#33291b" strokeWidth={3} />)}
    <ellipse cx={560} cy={1720} rx={420} ry={96} fill="#5a2a2a" opacity={0.75} {...O} strokeWidth={4} />
    <ellipse cx={560} cy={1720} rx={360} ry={70} fill="none" stroke="#c9a24a" strokeWidth={4} opacity={0.6} />
    {/* телик-кинескоп на тумбе */}
    <rect x={370} y={1250} width={190} height={160} fill="#4e3820" {...O} />
    <path d="M465 1260 V1400" stroke="#2a1e10" strokeWidth={4} />
    <circle cx={450} cy={1330} r={6} fill="#c9a24a" />
    <circle cx={480} cy={1330} r={6} fill="#c9a24a" />
    <circle cx={465} cy={1140} r={260} fill="url(#tvGlow)" />
    <rect x={378} y={1060} width={176} height={190} rx={14} fill="#2a2a2a" {...O} />
    <rect x={394} y={1076} width={124} height={100} rx={18} fill="#9ec5ff" opacity={0.9} />
    {Array.from({ length: 8 }, (_, i) => <path key={i} d={`M398 ${1082 + i * 12} H514`} stroke="#6f9ad8" strokeWidth={3} opacity={0.6} />)}
    <circle cx={536} cy={1100} r={7} fill="#6a6a6a" />
    <circle cx={536} cy={1130} r={7} fill="#6a6a6a" />
    <path d="M440 1060 L410 1000 M490 1060 L530 990" stroke="#16120e" strokeWidth={5} strokeLinecap="round" />
    {/* стол с компом, стул */}
    <rect x={580} y={1180} width={230} height={22} fill="#6e5a3c" {...O} />
    <rect x={590} y={1202} width={16} height={200} fill="#4a3a26" {...O} strokeWidth={3} />
    <rect x={784} y={1202} width={16} height={200} fill="#4a3a26" {...O} strokeWidth={3} />
    <rect x={700} y={1210} width={70} height={170} fill="#c9c3ad" {...O} strokeWidth={4} />
    <circle cx={735} cy={1240} r={6} fill="#5ad45a" />
    <circle cx={695} cy={1060} r={180} fill="url(#pcGlow)" />
    <rect x={620} y={1020} width={160} height={140} rx={10} fill="#c9c3ad" {...O} />
    <rect x={636} y={1034} width={128} height={98} rx={6} fill="#173a2a" />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M646 ${1050 + i * 18} h${40 + rnd(i + 3) * 60}`} stroke="#5ad45a" strokeWidth={4} opacity={0.8} />)}
    <rect x={680} y={1160} width={40} height={20} fill="#a8a28c" {...O} strokeWidth={3} />
    <rect x={620} y={1170} width={130} height={14} rx={3} fill="#d8d2c4" {...O} strokeWidth={3} />
    <path d="M790 1180 L790 1080 L760 1060" stroke="#2a2a2a" strokeWidth={6} fill="none" />
    <path d="M740 1050 L780 1050 L770 1076 L750 1076 Z" fill="#2a5a3a" {...O} strokeWidth={3} />
    <g>
      <rect x={610} y={1220} width={120} height={150} rx={18} fill="#2a2a32" {...O} />
      <rect x={604} y={1360} width={132} height={26} rx={10} fill="#2a2a32" {...O} strokeWidth={4} />
      <path d="M670 1386 V1460 M620 1470 H720" stroke="#16120e" strokeWidth={8} strokeLinecap="round" />
    </g>
    <Bulb x={600} y={150} />
  </g>
);

const BgGrade = () => (
  <g>
    <defs>
      <radialGradient id="vig" cx="50%" cy="42%" r="72%">
        <stop offset="50%" stopColor="#000" stopOpacity={0} />
        <stop offset="100%" stopColor="#000" stopOpacity={0.88} />
      </radialGradient>
    </defs>
    {/* фон темнее и болотнее героев */}
    <rect width={1080} height={1920} fill="#1e2a14" opacity={0.42} style={{ mixBlendMode: "multiply" }} />
    <rect width={1080} height={1920} fill="#000" opacity={0.18} />
    <rect width={1080} height={1920} fill="url(#vig)" />
  </g>
);

const Film = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
    <defs>
      <filter id="grain">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={4} />
        <feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 1.4 -0.45" />
      </filter>
    </defs>
    <rect width={1080} height={1920} fill="#26341a" opacity={0.12} style={{ mixBlendMode: "multiply" }} />
    <rect width={1080} height={1920} filter="url(#grain)" opacity={0.2} style={{ mixBlendMode: "overlay" }} />
    {Array.from({ length: 240 }, (_, i) => <rect key={i} x={0} y={i * 8} width={1080} height={2} fill="#000" opacity={0.07} />)}
  </svg>
);

const Sub = ({ text, who }: { text: string; who: string }) => (
  <g>
    <rect x={540 - who.length * 9 - 14} y={1606} width={who.length * 18 + 28} height={34} rx={6} fill="#f4f1e6" />
    <text x={540} y={1630} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={22} fill="#16120e">{who}</text>
    <text x={540} y={1712} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={Math.min(66, 1450 / text.length)} fill="#fff" stroke="#000" strokeWidth={12} paintOrder="stroke" strokeLinejoin="round">{text}</text>
  </g>
);

export const ShkafTest = () => {
  const f = useCurrentFrame();
  const kitchen = f === 0;
  const t = 1.3;
  return (
    <AbsoluteFill style={{ background: "#0c0b08" }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <defs>
          <radialGradient id="bulbGlow">
            <stop offset="0%" stopColor="#ffd98a" stopOpacity={0.45} />
            <stop offset="100%" stopColor="#ffd98a" stopOpacity={0} />
          </radialGradient>
          <radialGradient id="tvGlow">
            <stop offset="0%" stopColor="#9ec5ff" stopOpacity={0.4} />
            <stop offset="100%" stopColor="#9ec5ff" stopOpacity={0} />
          </radialGradient>
          <radialGradient id="pcGlow">
            <stop offset="0%" stopColor="#5ad45a" stopOpacity={0.25} />
            <stop offset="100%" stopColor="#5ad45a" stopOpacity={0} />
          </radialGradient>
          <linearGradient id="closetDark" x1="0" x2="1">
            <stop offset="0%" stopColor="#000" stopOpacity={0.85} />
            <stop offset="100%" stopColor="#1c1a12" stopOpacity={0.45} />
          </linearGradient>
        </defs>
        <RimDefs />
        {kitchen ? <Kitchen /> : <Room />}
        <BgGrade />
        {kitchen ? (
          <>
            <ValeraD id="vk" x={900} y={FLOOR - 150} s={0.9} t={t} flip lean={8} R={{ w: [210, -960], item: <g transform="scale(-1 1)"><Kiriki s={1.3} /></g> }} L={{ w: [-118, -470] }} talk={0.1} lid={0.5} look={1} />
            <DimaD x={290} y={FLOOR + 40} s={1.08} t={t} R={{ w: [170, -1010], item: <Kiriki empty /> }} L={{ w: [-150, -520] }} mouth="open" rage={0.9} fear={0} look={[0.7, -0.3]} />
            <Sub who="ДИМА" text="КИРИКОВ НЕ ОСТАЛОСЬ!!" />
          </>
        ) : (
          <>
            <ValeraD id="vr" x={180} y={FLOOR - 140} s={0.9} t={t} lean={12} R={{ w: [300, -1160] }} L={{ w: [-118, -470] }} talk={0.7} lid={0.4} look={1} />
            <DimaD x={520} y={FLOOR + 40} s={1.08} t={t} flip R={{ w: [150, -960], item: <g transform="scale(-1 1)"><Phone /></g> }} L={{ w: [-140, -540] }} mouth="open" rage={0.6} fear={0.1} look={[0.6, 0]} />
            <Sub who="ВАЛЕРА" text="ЗДРАВСТВУЙТЕ, ЛЮДМИЛА ПЕТРОВНА" />
          </>
        )}
      </svg>
      <Film />
    </AbsoluteFill>
  );
};
