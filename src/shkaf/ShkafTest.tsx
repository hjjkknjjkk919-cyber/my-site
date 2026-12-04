import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { MONT } from "../pelmeni/kit";
import { DimaFlat, RimCold, RimDefs, ValeraBlack } from "./chars2";
import { Room3D, ppm, proj } from "./Room3D";
import { Kitchen3D, kitchenProj, STOOL } from "./Kitchen3D";

/* «Сосед в шкафу» — пробные кадры графики: простой плоский 2D, тёмная грязная кухня (кадр 0) и комната (кадр 1). */
const FLOOR = 1560;
const O = { stroke: "#16120e", strokeWidth: 5, strokeLinejoin: "round" as const };
const rnd = (i: number) => {
  const x = Math.sin(i * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

/* ── предметы ── */
export const Kiriki = ({ empty = false, s = 1, label = "с беконом" }: { empty?: boolean; s?: number; label?: string }) => (
  <g transform={`scale(${s}) translate(-34 -40)`}>
    <path d={empty ? "M0 8 L68 0 L72 86 C50 96 18 96 -2 88 Z" : "M0 6 L68 0 L72 90 L-2 94 Z"} fill="#d8a02a" {...O} />
    <path d="M0 6 L68 0 L66 -6 L2 0 Z" fill="#b07d16" {...O} strokeWidth={3} />
    <rect x={6} y={22} width={58} height={30} rx={4} fill="#b3171d" />
    <text x={35} y={43} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={15} fill="#fff4d6">КИРИКИ</text>
    <text x={35} y={label === "с беконом" ? 72 : 74} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={label === "с беконом" ? 10 : 14} fill="#5a3a08">{label}</text>
    {empty && <path d="M10 88 L22 78 L30 90 L44 80 L56 92" stroke="#16120e" strokeWidth={3} fill="none" />}
  </g>
);
export const Gazyava = ({ x, y }: { x: number; y: number }) => (
  <g transform={`translate(${x} ${y})`}>
    <path d="M-26 0 L-26 -120 C-26 -150 -10 -160 -10 -186 L-10 -204 L10 -204 L10 -186 C10 -160 26 -150 26 -120 L26 0 Z" fill="#3f8f45" opacity={0.92} {...O} />
    <rect x={-12} y={-218} width={24} height={16} rx={3} fill="#c62828" {...O} strokeWidth={4} />
    <rect x={-26} y={-104} width={52} height={44} fill="#e8e1c9" {...O} strokeWidth={4} />
    <text x={0} y={-76} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={13} fill="#2e6b33">ГАЗЯВА</text>
    <path d="M-16 -140 V-20" stroke="#a6e3a1" strokeWidth={5} opacity={0.5} strokeLinecap="round" />
    {[0, 1, 2, 3].map((i) => <circle key={i} cx={-8 + i * 6} cy={-40 - i * 22} r={3} fill="#c8f0c0" opacity={0.6} />)}
  </g>
);
export const Phone = () => (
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
/* перспектива комнаты: точка P(X 0..1 слева→справа, Y 0..1 пол→потолок, Z 0..1 от нас→вглубь) */
const BL = 330, BR = 750, BT = 260, BB = 1150, FT = 0, FB = 1640;
const P = (X: number, Y: number, Z: number): [number, number] => {
  const l = BL * Z, r = 1080 - (1080 - BR) * Z, top = FT + (BT - FT) * Z, bot = FB + (BB - FB) * Z;
  return [l + X * (r - l), bot - Y * (bot - top)];
};
const lw = (u: number, v: number) => P(0, 1 - v, u);
const rw = (u: number, v: number) => P(1, 1 - v, u);
const pts = (a: [number, number][]) => a.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(" ");
const Poly = ({ p, fill, sw = 4, op = 1 }: { p: [number, number][]; fill: string; sw?: number; op?: number }) => (
  <polygon points={pts(p)} fill={fill} stroke="#16120e" strokeWidth={sw} strokeLinejoin="round" opacity={op} />
);
const Q = ({ f, u0, u1, v0, v1, fill, sw = 4, op = 1 }: { f: (u: number, v: number) => [number, number]; u0: number; u1: number; v0: number; v1: number; fill: string; sw?: number; op?: number }) => (
  <Poly p={[f(u0, v0), f(u1, v0), f(u1, v1), f(u0, v1)]} fill={fill} sw={sw} op={op} />
);

/** объёмная кровать вдоль правой стены: каркас, матрас, одеяло со складками, подушка, спинка */
const Bed = () => {
  const X0 = 0.6, Z0 = 0.04, Z1 = 0.74, H = 0.15;
  return (
    <g>
      {/* спинка у изголовья */}
      <Poly p={[P(X0, 0, Z1), P(1, 0, Z1), P(1, 0.34, Z1), P(X0, 0.34, Z1)]} fill="#5a3c22" sw={5} />
      <Poly p={[P(X0 + 0.03, 0.18, Z1), P(0.97, 0.18, Z1), P(0.97, 0.3, Z1), P(X0 + 0.03, 0.3, Z1)]} fill="#6e4c2c" sw={3} />
      {/* каркас: бок к нам и торец */}
      <Poly p={[P(X0, 0, Z0), P(X0, 0, Z1), P(X0, 0.08, Z1), P(X0, 0.08, Z0)]} fill="#4a301a" sw={4} />
      <Poly p={[P(X0, 0, Z0), P(1, 0, Z0), P(1, 0.08, Z0), P(X0, 0.08, Z0)]} fill="#5a3c22" sw={4} />
      {/* матрас */}
      <Poly p={[P(X0, 0.08, Z0), P(X0, 0.08, Z1), P(X0, H, Z1), P(X0, H, Z0)]} fill="#d8d0bc" sw={4} />
      <Poly p={[P(X0, 0.08, Z0), P(1, 0.08, Z0), P(1, H, Z0), P(X0, H, Z0)]} fill="#e4ddc9" sw={4} />
      <Poly p={[P(X0, H, Z0), P(1, H, Z0), P(1, H, Z1), P(X0, H, Z1)]} fill="#efe8d6" sw={4} />
      {/* подушка */}
      <Poly p={[P(X0 + 0.04, H, 0.6), P(0.96, H, 0.6), P(0.96, H + 0.06, 0.66), P(X0 + 0.04, H + 0.06, 0.66)]} fill="#f6f2e6" sw={4} />
      {/* одеяло: свисает с бока и торца, складки */}
      <Poly p={[P(X0 - 0.02, 0.05, Z0 - 0.01), P(X0 - 0.02, 0.05, 0.56), P(X0, H + 0.03, 0.56), P(1, H + 0.03, 0.56), P(1, H + 0.03, Z0), P(X0, H + 0.03, Z0)]} fill="#3a6a8a" sw={5} />
      <Poly p={[P(X0 - 0.02, 0.05, Z0 - 0.01), P(1, 0.05, Z0 - 0.01), P(1, H + 0.03, Z0), P(X0, H + 0.03, Z0)]} fill="#2e5672" sw={4} />
      {[0.14, 0.27, 0.4].map((z, i) => (
        <path key={i} d={`M${P(X0 + 0.04, H + 0.03, z).join(" ")} Q${P(0.8, H + 0.05, z + 0.04).join(" ")} ${P(0.96, H + 0.03, z).join(" ")}`} stroke="#264a62" strokeWidth={5} fill="none" strokeLinecap="round" />
      ))}
      {Array.from({ length: 6 }, (_, i) => <circle key={i} cx={P(X0 + 0.07 + i * 0.06, H + 0.035, 0.1)[0]} cy={P(X0 + 0.07 + i * 0.06, H + 0.035, 0.1)[1]} r={5} fill="#e3c87a" opacity={0.7} />)}
    </g>
  );
};

const Room = () => (
  <g>
    <polygon points={pts([[0, 0], [1080, 0], [BR, BT], [BL, BT]])} fill="#3a3628" />
    <path d={`M${BL} ${BT} L0 0 M${BR} ${BT} L1080 0`} stroke="#16120e" strokeWidth={4} />
    {/* задняя стена */}
    <rect x={BL} y={BT} width={BR - BL} height={BB - BT} fill="#4a4636" />
    {Array.from({ length: 8 }, (_, i) => Array.from({ length: 16 }, (_, j) => (
      <path key={`${i}-${j}`} d={`M${BL + 20 + i * 56 + (j % 2) * 28} ${BT + 20 + j * 56} l9 14 l-9 14 l-9 -14 Z`} fill="#56513e" />
    )))}
    <Stains seed={12} x0={BL} y0={BT} w={BR - BL} h={BB - BT} n={10} c="#221d10" o={0.35} />
    {/* боковые стены */}
    <polygon points={pts([[0, FT], [BL, BT], [BL, BB], [0, FB]])} fill="#3f3b2e" />
    <polygon points={pts([[1080, FT], [BR, BT], [BR, BB], [1080, FB]])} fill="#3a3629" />
    {Array.from({ length: 10 }, (_, i) => <path key={i} d={`M${lw(i / 10, 0).join(" ")} L${lw(i / 10, 1).join(" ")}`} stroke="#4a4536" strokeWidth={10} opacity={0.7} />)}
    {Array.from({ length: 10 }, (_, i) => <path key={i} d={`M${rw(i / 10, 0).join(" ")} L${rw(i / 10, 1).join(" ")}`} stroke="#45412f" strokeWidth={10} opacity={0.7} />)}
    <path d={`M${BL} ${BT} V${BB} M${BR} ${BT} V${BB}`} stroke="#16120e" strokeWidth={4} />
    {/* пол */}
    <polygon points={pts([[0, FB], [BL, BB], [BR, BB], [1080, FB], [1080, 1920], [0, 1920]])} fill="#3e3222" />
    {Array.from({ length: 15 }, (_, i) => <path key={i} d={`M${BL + ((BR - BL) * i) / 14} ${BB} L${-400 + (1880 * i) / 14} 1920`} stroke="#33291b" strokeWidth={4} />)}
    {[0.15, 0.35, 0.6, 0.9].map((k, i) => <path key={i} d={`M0 ${BB + (1920 - BB) * k} H1080`} stroke="#33291b" strokeWidth={3} opacity={0.6} />)}
    <path d={`M0 ${FB} L${BL} ${BB} H${BR} L1080 ${FB}`} stroke="#2a1e10" strokeWidth={12} fill="none" />
    <ellipse cx={500} cy={1480} rx={340} ry={86} fill="#5a2a2a" opacity={0.8} {...O} strokeWidth={4} />
    <ellipse cx={500} cy={1480} rx={284} ry={62} fill="none" stroke="#c9a24a" strokeWidth={4} opacity={0.6} />
    {/* большое окно со шторами + батарея */}
    <Window x={410} y={330} w={240} h={390} />
    <g transform="translate(58 0)">
    <path d="M344 310 C380 380 384 560 362 730 L344 730 Z M612 310 C576 380 572 560 594 730 L612 730 Z" fill="#7a5a4a" opacity={0.9} {...O} strokeWidth={3} />
    <path d="M336 306 H620" stroke="#3a3020" strokeWidth={8} strokeLinecap="round" />
    <rect x={392} y={770} width={170} height={74} rx={6} fill="#8a8a80" {...O} strokeWidth={3} />
    {Array.from({ length: 8 }, (_, i) => <path key={i} d={`M${404 + i * 20} 776 V838`} stroke="#5e5e56" strokeWidth={4} />)}
    </g>
    {/* маленький телик на тумбе в углу */}
    <circle cx={392} cy={1000} r={110} fill="url(#tvGlow)" />
    <rect x={340} y={1056} width={104} height={92} fill="#4e3820" {...O} strokeWidth={4} />
    <rect x={344} y={968} width={96} height={88} rx={9} fill="#2a2a2a" {...O} strokeWidth={4} />
    <rect x={352} y={978} width={68} height={54} rx={10} fill="#9ec5ff" opacity={0.9} />
    <path d="M374 968 L358 930 M410 968 L428 926" stroke="#16120e" strokeWidth={3.5} strokeLinecap="round" />
    {/* большой стол с компом */}
    <circle cx={612} cy={880} r={190} fill="url(#pcGlow)" />
    <rect x={460} y={950} width={286} height={20} fill="#6e5a3c" {...O} strokeWidth={4} />
    <rect x={470} y={970} width={14} height={180} fill="#4a3a26" {...O} strokeWidth={3} />
    <rect x={722} y={970} width={14} height={180} fill="#4a3a26" {...O} strokeWidth={3} />
    <rect x={650} y={980} width={64} height={156} fill="#c9c3ad" {...O} strokeWidth={4} />
    <rect x={660} y={994} width={44} height={10} fill="#8a8470" />
    <circle cx={682} cy={1030} r={6} fill="#5ad45a" />
    <rect x={494} y={770} width={196} height={160} rx={10} fill="#c9c3ad" {...O} strokeWidth={5} />
    <rect x={510} y={786} width={164} height={118} rx={6} fill="#173a2a" />
    {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M522 ${806 + i * 20} h${50 + rnd(i + 3) * 80}`} stroke="#5ad45a" strokeWidth={4} opacity={0.8} />)}
    <rect x={570} y={930} width={44} height={20} fill="#a8a28c" {...O} strokeWidth={3} />
    <rect x={500} y={936} width={150} height={12} rx={3} fill="#d8d2c4" {...O} strokeWidth={3} />
    <ellipse cx={676} cy={942} rx={14} ry={8} fill="#d8d2c4" {...O} strokeWidth={2.5} />
    <path d="M736 950 V840 L712 820" stroke="#2a2a2a" strokeWidth={6} fill="none" />
    <path d="M694 806 L732 806 L724 830 L702 830 Z" fill="#2a5a3a" {...O} strokeWidth={3} />
    <rect x={520} y={1010} width={110} height={130} rx={16} fill="#2a2a32" {...O} strokeWidth={4} />
    <rect x={512} y={1130} width={126} height={24} rx={9} fill="#2a2a32" {...O} strokeWidth={4} />
    <path d="M575 1154 V1210 M535 1216 H615" stroke="#16120e" strokeWidth={7} strokeLinecap="round" />
    {/* правая стена: ковёр над кроватью */}
    {(() => {
      // большой настенный ковёр: u 0.14..0.92, v 0.18..0.7
      const U0 = 0.14, U1 = 0.92, V0 = 0.18, V1 = 0.7, uc = (U0 + U1) / 2, vc = (V0 + V1) / 2, du = (U1 - U0) / 2, dv = (V1 - V0) / 2;
      const R = (fu: number, fv: number) => rw(uc + fu * du, vc + fv * dv);
      const dia = (k: number) => [R(0, -k), R(k, 0), R(0, k), R(-k, 0)] as [number, number][];
      return (
        <g>
          <Q f={rw} u0={U0} u1={U1} v0={V0} v1={V1} fill="#7a2626" sw={5} />
          <polygon points={pts([R(-0.9, -0.88), R(0.9, -0.88), R(0.9, 0.88), R(-0.9, 0.88)])} fill="none" stroke="#c9a24a" strokeWidth={5} />
          <polygon points={pts([R(-0.82, -0.78), R(0.82, -0.78), R(0.82, 0.78), R(-0.82, 0.78)])} fill="none" stroke="#3a5a6a" strokeWidth={6} />
          <polygon points={pts(dia(0.7))} fill="#3a5a6a" stroke="#c9a24a" strokeWidth={4} />
          <polygon points={pts(dia(0.45))} fill="#7a2626" stroke="#e3c87a" strokeWidth={4} />
          <polygon points={pts(dia(0.2))} fill="#c9a24a" stroke="#16120e" strokeWidth={3} />
          {[[-0.62, -0.6], [0.62, -0.6], [-0.62, 0.6], [0.62, 0.6]].map(([fu, fv], i) => {
            const q = 0.12;
            return <polygon key={i} points={pts([R(fu, fv - q), R(fu + q, fv), R(fu, fv + q), R(fu - q, fv)])} fill="#e3c87a" stroke="#16120e" strokeWidth={2} />;
          })}
          {Array.from({ length: 18 }, (_, i) => {
            const [x1, y1] = rw(U0 + 0.01 + (i * (U1 - U0 - 0.02)) / 17, V1);
            return <path key={i} d={`M${x1} ${y1} v14`} stroke="#c9a24a" strokeWidth={3} />;
          })}
        </g>
      );
    })()}
    <Bed />
    {/* левая стена: шкаф Валеры, дверца распахнута, внутри вешалки */}
    <Q f={lw} u0={0.06} u1={0.8} v0={0.08} v1={1} fill="#5a4026" sw={5} />
    <Q f={lw} u0={0.1} u1={0.76} v0={0.12} v1={0.97} fill="#070605" sw={3} />
    {[[0.18, "#7a3a3a", 0.42], [0.32, "#3a5a7a", 0.5], [0.46, "#6a6a3a", 0.38], [0.6, "#4a4a4a", 0.55]].map(([u, c, len], i) => (
      <g key={i} opacity={0.6}>
        <Q f={lw} u0={(u as number) - 0.06} u1={(u as number) + 0.06} v0={0.2} v1={0.2 + (len as number)} fill={c as string} sw={2} />
        <path d={`M${lw(u as number, 0.15).join(" ")} L${lw((u as number) - 0.06, 0.2).join(" ")} M${lw(u as number, 0.15).join(" ")} L${lw((u as number) + 0.06, 0.2).join(" ")}`} stroke="#8a8070" strokeWidth={3} />
      </g>
    ))}
    <path d={`M${lw(0.1, 0.15).join(" ")} L${lw(0.76, 0.15).join(" ")}`} stroke="#8a7050" strokeWidth={6} />
    {(() => {
      const [hx, hy0] = lw(0.8, 0.08);
      const [, hy1] = lw(0.8, 1);
      return (
        <g>
          <polygon points={`${hx},${hy0} ${hx + 150},${hy0 - 30} ${hx + 150},${hy1 + 40} ${hx},${hy1}`} fill="#6b4e2e" stroke="#16120e" strokeWidth={5} strokeLinejoin="round" />
          <circle cx={hx + 126} cy={(hy0 + hy1) / 2} r={7} fill="#c9a24a" />
        </g>
      );
    })()}
    <Bulb x={540} y={300} />
  </g>
);

export const BgGrade = () => (
  <g>
    <defs>
      <radialGradient id="vig" cx="50%" cy="40%" r="80%">
        <stop offset="60%" stopColor="#000" stopOpacity={0} />
        <stop offset="100%" stopColor="#000" stopOpacity={0.55} />
      </radialGradient>
    </defs>
    {/* мягкий тёплый полумрак без VHS */}
    <rect width={1080} height={1920} fill="#2a2414" opacity={0.22} style={{ mixBlendMode: "multiply" }} />
    <rect width={1080} height={1920} fill="url(#vig)" />
  </g>
);

export const Film = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
    <defs>
      <radialGradient id="softLight" cx="50%" cy="22%" r="65%">
        <stop offset="0%" stopColor="#ffe2a8" stopOpacity={0.32} />
        <stop offset="55%" stopColor="#ffd590" stopOpacity={0.08} />
        <stop offset="100%" stopColor="#ffd590" stopOpacity={0} />
      </radialGradient>
      <filter id="soft"><feGaussianBlur stdDeviation="40" /></filter>
    </defs>
    {/* нежный свет от лампы: мягкое свечение сверху, лёгкая дымка */}
    <rect width={1080} height={1920} fill="url(#softLight)" style={{ mixBlendMode: "screen" }} />
    <ellipse cx={540} cy={420} rx={520} ry={360} fill="#fff1d0" opacity={0.06} filter="url(#soft)" style={{ mixBlendMode: "screen" }} />
  </svg>
);

export const Sub = ({ text, who }: { text: string; who: string }) => (
  <g>
    <rect x={540 - who.length * 9 - 14} y={1106} width={who.length * 18 + 28} height={34} rx={6} fill="#f4f1e6" />
    <text x={540} y={1130} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={22} fill="#16120e">{who}</text>
    <text x={540} y={1212} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={Math.min(66, 1450 / text.length)} fill="#fff" stroke="#000" strokeWidth={12} paintOrder="stroke" strokeLinejoin="round">{text}</text>
  </g>
);

/** кухня в 3D: Дима на табурете, Валера вышел из тёмного проёма с пачкой кириков */
const KIT_V = { x: 0.85, z: -1.0 };
const KitchenShot = ({ t }: { t: number }) => {
  const { proj: kp, ppm: kppm } = kitchenProj;
  const sV = (kppm(KIT_V.x, KIT_V.z) * 2.4) / 1500;
  const [vx, vy] = kp(KIT_V.x, 0, KIT_V.z);
  const sD = (kppm(STOOL.x, STOOL.z) * 1.75) / 830;
  const [dx] = kp(STOOL.x, 0.32, STOOL.z);
  const [, dy] = kp(STOOL.x + 0.375, 0, STOOL.z);
  return (
    <AbsoluteFill style={{ background: "#080806" }}>
      <Kitchen3D />
      <AbsoluteFill>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          <RimDefs />
          <RimCold />
          <ValeraBlack id="vk" x={vx} y={vy} s={sV} t={t} flip lean={10} R={{ w: [270, -800], item: <g transform="scale(-1 1)"><Kiriki s={1.3} /></g> }} L={{ w: [-118, -470] }} talk={0} look={1} />
          <DimaFlat x={dx} y={dy} s={sD} t={t} sit={1} R={{ w: [130, -760], item: <Kiriki empty /> }} L={{ w: [-110, -330] }} mouth={1} rage={0.9} look={1} />
          <Sub who="ДИМА" text="КИРИКОВ НЕ ОСТАЛОСЬ!!" />
        </svg>
      </AbsoluteFill>
      <Film />
    </AbsoluteFill>
  );
};

/** комната в 3D: персонажи стоят/сидят в точках пола, масштаб — по реальному росту на своей глубине */
const ROOM_V = { x: -0.75, z: -1.95 }; // Валера у распахнутого шкафа
const ROOM_D = { x: 0.6, z: -0.6 }; // Дима сидит на краю кровати (сиденье 0.32 м)
const RoomShot = ({ t }: { t: number }) => {
  const sV = (ppm(ROOM_V.x, ROOM_V.z) * 2.4) / 1500;
  const [vx, vy] = proj(ROOM_V.x, 0, ROOM_V.z);
  const sD = (ppm(ROOM_D.x, ROOM_D.z) * 1.75) / 830;
  const [dx] = proj(ROOM_D.x, 0.32, ROOM_D.z);
  const [, dy] = proj(ROOM_D.x - 0.375, 0, ROOM_D.z);
  return (
    <AbsoluteFill style={{ background: "#0c0b08" }}>
      <Room3D />
      <AbsoluteFill>
        <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
          <RimDefs />
          <RimCold />
          <ValeraBlack id="vr" x={vx} y={vy} s={sV} t={t} lean={6} R={{ w: [300, -1160] }} L={{ w: [-118, -470] }} talk={0.8} look={1} />
          <DimaFlat x={dx} y={dy} s={sD} t={t} sit={1} flip R={{ w: [120, -740], item: <g transform="scale(-1 1)"><Phone /></g> }} L={{ w: [-120, -400] }} mouth={0} rage={0} look={1} />
          <Sub who="ВАЛЕРА" text="ЗДРАВСТВУЙТЕ, ЛЮДМИЛА ПЕТРОВНА" />
        </svg>
      </AbsoluteFill>
      <Film />
    </AbsoluteFill>
  );
};

export const ShkafTest = () => {
  const f = useCurrentFrame();
  const kitchen = f === 0;
  const t = 1.3;
  return kitchen ? <KitchenShot t={t} /> : <RoomShot t={t} />;
}; // eslint-disable-next-line
const _OldFlat = ({ kitchen, t }: { kitchen: boolean; t: number }) => {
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
        <RimCold />
        {kitchen ? <Kitchen /> : <Room />}
        <BgGrade />
        {kitchen ? (
          <>
            <ValeraBlack id="vk" x={920} y={FLOOR - 150} s={0.9} t={t} flip lean={10} R={{ w: [270, -800], item: <g transform="scale(-1 1)"><Kiriki s={1.3} /></g> }} L={{ w: [-118, -470] }} talk={0} look={1} />
            <g>
              <rect x={150} y={1386} width={160} height={26} rx={8} fill="#7a5a36" stroke="#16120e" strokeWidth={5} />
              <path d="M168 1412 L156 1640 M292 1412 L304 1640 M190 1412 L196 1600 M270 1412 L264 1600 M162 1540 H298" stroke="#16120e" strokeWidth={16} strokeLinecap="round" />
              <path d="M168 1412 L156 1640 M292 1412 L304 1640 M190 1412 L196 1600 M270 1412 L264 1600 M162 1540 H298" stroke="#6a4c2c" strokeWidth={8} strokeLinecap="round" />
            </g>
            <DimaFlat x={200} y={1610} s={1.35} t={t} sit={1} R={{ w: [130, -760], item: <Kiriki empty /> }} L={{ w: [-110, -330] }} mouth={1} rage={0.9} look={1} />
            <Sub who="ДИМА" text="КИРИКОВ НЕ ОСТАЛОСЬ!!" />
          </>
        ) : (
          <>
            <ValeraBlack id="vr" x={140} y={FLOOR - 40} s={0.95} t={t} lean={8} R={{ w: [300, -1160] }} L={{ w: [-118, -470] }} talk={0.8} look={1} />
            <DimaFlat x={665} y={1468} s={1.37} t={t} sit={1} flip R={{ w: [120, -740], item: <g transform="scale(-1 1)"><Phone /></g> }} L={{ w: [-120, -400] }} mouth={0} rage={0} look={1} />
            <Sub who="ВАЛЕРА" text="ЗДРАВСТВУЙТЕ, ЛЮДМИЛА ПЕТРОВНА" />
          </>
        )}
      </svg>
      <Film />
    </AbsoluteFill>
  );
};
