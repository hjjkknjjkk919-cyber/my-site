import React from "react";
import { MONT } from "../../pelmeni/kit";
import { LINE } from "../AvitoWardrobe/rig";

/* ══ Серия 4: фоны гипермаркета в стиле серии 3 — плоский 2D-вектор, контур 3 px, cel-тени, пол y=1430, кадр 1080×1920 ══ */
const O = { stroke: LINE, strokeWidth: 3, strokeLinejoin: "round" as const, strokeLinecap: "round" as const };
const rnd = (i: number) => {
  const x = Math.sin(i * 12.9898) * 43758.5453;
  return x - Math.floor(x);
};
export const FLOOR = 1430;
/** линия пола заднего ряда (там ходит массовка) */
export const BACK = 1190;
const BOX = ["#c0504d", "#e3b04b", "#5f9e8f", "#8a6fa3", "#d98b4a", "#4f7cac", "#9bbf5a"];

const Floor = ({ c1 = "#7d8180", c2 = "#8c908e" }: { c1?: string; c2?: string }) => (
  <g>
    <rect x={0} y={BACK} width={1080} height={1920 - BACK} fill={c1} />
    {/* плитка с перспективой: горизонтали чаще к заднему ряду */}
    {Array.from({ length: 9 }, (_, i) => {
      const y = BACK + Math.pow(i / 8, 1.6) * (1920 - BACK);
      return <path key={i} d={`M0 ${y} H1080`} stroke={c2} strokeWidth={4} />;
    })}
    {Array.from({ length: 11 }, (_, i) => <path key={`v${i}`} d={`M${540 + (i - 5) * 70} ${BACK} L${540 + (i - 5) * 260} 1920`} stroke={c2} strokeWidth={4} />)}
    <rect x={0} y={BACK} width={1080} height={1920 - BACK} fill="#000" opacity={0.08} />
  </g>
);

const Lamps = ({ t, off = 0, flicker = 0 }: { t: number; off?: number; flicker?: number }) => (
  <g>
    <rect x={0} y={0} width={1080} height={120} fill="#2b313b" />
    {[0, 1, 2, 3].map((i) => {
      const fl = flicker > 0 && i === 2 ? (Math.sin(t * 37) > 0.2 ? 1 : 0.2) : 1;
      const on = (i % 2 === 1 ? 1 - off : 1) * fl;
      return (
        <g key={i}>
          <rect x={50 + i * 260} y={60} width={200} height={22} rx={6} fill={on > 0.5 ? "#fff3cf" : "#4b4f57"} {...O} />
          {on > 0.5 && <path d={`M${50 + i * 260} 82 L${10 + i * 260} 260 L${290 + i * 260} 260 L${250 + i * 260} 82 Z`} fill="#fff3cf" opacity={0.07} />}
        </g>
      );
    })}
  </g>
);

/** грязь на полу: пятна, разводы швабры, следы, лужа, мусор */
const FloorDirt = ({ seed = 0 }: { seed?: number }) => (
  <g>
    {Array.from({ length: 16 }, (_, i) => <ellipse key={i} cx={rnd(seed + i) * 1080} cy={BACK + 60 + rnd(seed + i + 40) * 640} rx={30 + rnd(seed + i + 7) * 90} ry={8 + rnd(seed + i + 9) * 22} fill="#3b3a30" opacity={0.26 + rnd(seed + i + 3) * 0.2} />)}
    {Array.from({ length: 6 }, (_, i) => {
      const x = 80 + rnd(seed + i + 60) * 900;
      const y = BACK + 200 + rnd(seed + i + 70) * 450;
      return <path key={`m${i}`} d={`M${x - 120} ${y} q60 -30 120 0 t120 0`} stroke="#4f4e45" strokeWidth={12} fill="none" opacity={0.35} strokeLinecap="round" />;
    })}
    {Array.from({ length: 7 }, (_, i) => <path key={`f${i}`} d={`M${150 + i * 120} ${BACK + 320 + (i % 2) * 40} c10 -6 26 -4 30 6 c2 12 -20 16 -30 -6 Z`} fill="#2f2e26" opacity={0.18} />)}
    <ellipse cx={210} cy={BACK + 470} rx={140} ry={28} fill="#5f7f8f" opacity={0.35} />
    <ellipse cx={180} cy={BACK + 464} rx={60} ry={8} fill="#cfe3ec" opacity={0.25} />
    <path d="M860 1690 l30 -10 l16 14 l-10 18 l-28 4 Z" fill="#e8e2cf" stroke="#9a937c" strokeWidth={2} />
    <path d="M300 1820 l70 -14 l8 30 l-66 12 Z" fill="#a8875a" stroke="#6e5838" strokeWidth={2} />
    <path d="M700 1560 c6 -10 22 -10 26 0 c-4 10 -20 12 -26 0 Z" fill="#c0504d" opacity={0.6} />
  </g>
);

/** грязь на стене: тёмная полоса снизу, подтёки от потолка, облезлая краска */
const WallDirt = ({ seed = 0, h = BACK }: { seed?: number; h?: number }) => (
  <g>
    <rect x={0} y={h - 200} width={1080} height={200} fill="#1d1f17" opacity={0.3} />
    {Array.from({ length: 9 }, (_, i) => {
      const x = rnd(seed + i + 100) * 1080;
      const l = 80 + rnd(seed + i + 110) * 260;
      return <path key={i} d={`M${x} 120 q${-6 + rnd(i) * 12} ${l / 2} ${-4 + rnd(i + 1) * 8} ${l}`} stroke="#4a4632" strokeWidth={8 + rnd(seed + i) * 12} opacity={0.32} fill="none" strokeLinecap="round" />;
    })}
    {Array.from({ length: 5 }, (_, i) => <path key={`p${i}`} d={`M${rnd(seed + i + 130) * 1000} ${160 + rnd(seed + i + 140) * 120} l40 -12 l30 22 l-16 30 l-44 -6 Z`} fill="#8a8f86" opacity={0.35} stroke="#2a2d26" strokeWidth={2} />)}
  </g>
);

/** стеллаж с товаром у задней стены */
const Rack = ({ x, w, seed }: { x: number; w: number; seed: number }) => (
  <g>
    <rect x={x} y={330} width={w} height={BACK - 330 - 120} fill="#56606b" {...O} />
    {[0, 1, 2, 3].map((r) => {
      const y = 380 + r * 160;
      return (
        <g key={r}>
          <rect x={x + 6} y={y + 118} width={w - 12} height={14} fill="#3b434c" />
          {Array.from({ length: Math.floor((w - 20) / 52) }, (_, i) => {
            const bh = 70 + rnd(seed * 31 + r * 7 + i) * 40;
            return <rect key={i} x={x + 12 + i * 52} y={y + 118 - bh} width={44} height={bh} rx={4} fill={BOX[Math.floor(rnd(seed * 13 + r * 5 + i) * BOX.length)]} {...O} strokeWidth={2} />;
          })}
          <rect x={x + 20} y={y + 122} width={40} height={10} fill="#e7c44a" />
          <path d={`M${x + w - 30} ${y + 132} q4 30 -2 60`} stroke="#7a4a2a" strokeWidth={5} opacity={0.45} fill="none" />
        </g>
      );
    })}
    <rect x={x + 30} y={BACK - 150} width={50} height={36} rx={4} fill={BOX[seed % BOX.length]} transform={`rotate(${-18 + seed * 9} ${x + 55} ${BACK - 130})`} {...O} strokeWidth={2} />
  </g>
);

/** низкие лари заднего ряда со стеклом */
const BackChests = ({ glow = 1 }: { glow?: number }) => (
  <g>
    {Array.from({ length: 6 }, (_, i) => {
      const x = 10 + i * 180;
      return (
        <g key={i}>
          <rect x={x} y={BACK - 120} width={170} height={120} fill="#c9d2d6" {...O} />
          <path d={`M${x + 8} ${BACK - 120} L${x + 18} ${BACK - 146} L${x + 152} ${BACK - 146} L${x + 162} ${BACK - 120} Z`} fill="#9cc9de" opacity={0.75 * glow + 0.25} {...O} />
          <path d={`M${x + 30} ${BACK - 140} q30 10 60 -2 q20 -6 50 4`} stroke="#5b6b72" strokeWidth={6} opacity={0.35} fill="none" />
          <rect x={x + 60} y={BACK - 80} width={50} height={18} fill="#e7c44a" {...O} strokeWidth={2} />
          <rect x={x + 4} y={BACK - 48} width={162} height={26} fill="#5a5444" opacity={0.25} />
          <rect x={x} y={BACK - 22} width={170} height={22} fill="#4e5a61" />
        </g>
      );
    })}
  </g>
);

/** Зал с морозилками: задняя стена со стеллажами, задний ряд ларей, пол. lampsOff — к полуночи гаснет половина ламп */
export const Aisle2D = ({ t, lampsOff = 0, flicker = 0 }: { t: number; lampsOff?: number; flicker?: number }) => (
  <g>
    <rect width={1080} height={BACK} fill="#3a4250" />
    <Rack x={20} w={330} seed={1} />
    <Rack x={375} w={330} seed={2} />
    <Rack x={730} w={330} seed={3} />
    <rect x={380} y={170} width={320} height={70} rx={10} fill="#c1121f" {...O} />
    <text x={540} y={218} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={40} fill="#fff">ЗАМОРОЗКА</text>
    <WallDirt seed={3} />
    <Lamps t={t} off={lampsOff} flicker={flicker} />
    <Floor />
    <FloorDirt seed={5} />
    <BackChests glow={1 - lampsOff * 0.6} />
    {lampsOff > 0 && <rect width={1080} height={1920} fill="#050a18" opacity={0.42 * lampsOff} />}
  </g>
);

/** Морозилка Снегурочки — передний план (отдельный слой поверх массовки, под героями). lift — крышка подпрыгивает от стука */
export const SnowFreezer = ({ t, frost = 0, lift = 0, shake = 0 }: { t: number; frost?: number; lift?: number; shake?: number }) => {
  const sx = shake * Math.sin(t * 60) * 6;
  return (
    <g transform={`translate(${sx} 0)`}>
      <ellipse cx={540} cy={FLOOR + 6} rx={200} ry={16} fill="#000" opacity={0.3} />
      <rect x={370} y={1222} width={340} height={208} rx={8} fill="#dfe8eb" {...O} />
      <rect x={640} y={1230} width={62} height={192} fill="#b9c6cb" opacity={0.7} />
      <rect x={470} y={1300} width={140} height={34} rx={6} fill="#ff6b6b" {...O} />
      <text x={540} y={1326} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={22} fill="#fff">НЕ ОТКРЫВАТЬ</text>
      {[0, 1, 2, 3].map((i) => <path key={i} d={`M${400 + i * 60} ${1250 + (i % 2) * 40} l${30 + i * 6} ${10 + i * 3}`} stroke="#8d9aa0" strokeWidth={2} />)}
      <ellipse cx={430} cy={1370} rx={30} ry={14} fill="#a9b6bb" opacity={0.7} />
      <path d="M372 1404 q40 -18 80 0 q50 -22 100 0 q60 -16 156 0" fill="#8a5a34" opacity={0.55} />
      <path d="M600 1300 l10 34 l-24 0 Z" fill="#dfe8eb" />
      <rect x={370} y={1404} width={340} height={26} fill="#4e5a61" {...O} />
      {/* стеклянная крышка в инее */}
      <g transform={`translate(0 ${-lift * 14})`}>
        <path d="M382 1222 L404 1160 L676 1160 L698 1222 Z" fill="#7fd9ff" opacity={0.85} {...O} />
        <path d="M382 1222 L404 1160 L676 1160 L698 1222 Z" fill="#0b2033" opacity={0.35} />
        <path d="M382 1222 L404 1160 L676 1160 L698 1222 Z" fill="#eaf6ff" opacity={0.15 + 0.55 * frost} />
        {Array.from({ length: 14 }, (_, i) => <path key={i} d={`M${410 + rnd(i) * 260} ${1170 + rnd(i + 3) * 44} l${6 + rnd(i + 5) * 10} ${-4 - rnd(i + 6) * 6}`} stroke="#ffffff" strokeWidth={3} opacity={0.4 + 0.5 * frost} />)}
        <path d="M376 1224 H704" stroke="#8fa1ab" strokeWidth={10} />
      </g>
    </g>
  );
};
/** где на экране глаза Снегурочки (под стеклом) */
export const EYES: [number, number] = [540, 1192];

/** Касса: лента, терминал, табличка, за ней зал */
export const Checkout2D = ({ t }: { t: number }) => (
  <g>
    <Aisle2D t={t} />
    <rect x={0} y={1180} width={1080} height={740} fill="#000" opacity={0.12} />
    <g>
      <rect x={60} y={1260} width={960} height={240} fill="#8d5a3b" {...O} />
      <rect x={80} y={1236} width={700} height={30} fill="#2a2d33" {...O} />
      {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M${100 + ((i * 60 + t * 120) % 680)} 1240 v22`} stroke="#4b4f57" strokeWidth={4} />)}
      <rect x={820} y={1120} width={150} height={120} rx={10} fill="#3b4250" {...O} />
      <rect x={838} y={1136} width={114} height={66} rx={6} fill="#7fe0a0" {...O} strokeWidth={2} />
      <text x={895} y={1180} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={24} fill="#1d3a2a">0,00</text>
      <rect x={120} y={900} width={16} height={340} fill="#4b4f57" />
      <rect x={70} y={860} width={120} height={60} rx={8} fill="#c1121f" {...O} />
      <text x={130} y={900} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={30} fill="#fff">1</text>
    </g>
    <rect x={0} y={1500} width={1080} height={420} fill="#6b6f6e" />
  </g>
);

/** Гриль с курицами: тёплая витрина; frost — куры покрываются инеем */
export const Grill2D = ({ t, frost = 0 }: { t: number; frost?: number }) => (
  <g>
    <Aisle2D t={t} />
    <g>
      <rect x={180} y={1250} width={720} height={180} fill="#7a5a47" {...O} />
      <rect x={200} y={940} width={680} height={310} rx={14} fill={frost > 0.5 ? "#cfeeff" : "#ffb35c"} opacity={0.92} {...O} />
      <rect x={200} y={940} width={680} height={310} rx={14} fill="#fff" opacity={0.12} />
      {[0, 1, 2].map((r) =>
        [0, 1, 2, 3].map((i) => {
          const cx = 290 + i * 165;
          const cy = 1010 + r * 90;
          const rot = (t * 90 * (1 - frost) + i * 40) % 360;
          return (
            <g key={`${r}${i}`} transform={`translate(${cx} ${cy}) rotate(${rot})`}>
              <ellipse cx={0} cy={0} rx={52} ry={34} fill={frost > 0.5 ? "#eaf7ff" : "#c9773a"} {...O} />
              <ellipse cx={-14} cy={-10} rx={18} ry={9} fill={frost > 0.5 ? "#ffffff" : "#e09a55"} />
            </g>
          );
        }),
      )}
      <path d="M200 1000 H880 M200 1090 H880 M200 1180 H880" stroke="#5a3a20" strokeWidth={6} />
      <rect x={180} y={880} width={720} height={70} rx={10} fill="#3b4250" {...O} />
      <text x={540} y={928} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={40} fill={frost > 0.5 ? "#9fdcff" : "#ffd166"}>КУРИЦА ГРИЛЬ</text>
      {frost > 0.5 && Array.from({ length: 16 }, (_, i) => <path key={i} d={`M${210 + rnd(i) * 660} ${950 + rnd(i + 4) * 290} l10 -8 M${210 + rnd(i) * 660} ${950 + rnd(i + 4) * 290} l-8 -10`} stroke="#ffffff" strokeWidth={3} />)}
    </g>
  </g>
);

/** Инфостойка с микрофоном и громкоговорителем */
/** передняя часть инфостойки — рисуется поверх мамы (она стоит за стойкой) */
export const InfoDesk = () => (
  <g>
    <rect x={160} y={1250} width={760} height={180} fill="#2f5d8a" {...O} />
    <rect x={260} y={1290} width={560} height={60} rx={8} fill="#e7c44a" {...O} />
    <text x={540} y={1334} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={38} fill="#1d1a1c">ИНФОРМАЦИЯ</text>
  </g>
);
export const Info2D = ({ t }: { t: number }) => (
  <g>
    <Aisle2D t={t} flicker={1} />
    <g>
      <rect x={900} y={330} width={18} height={500} fill="#4b4f57" />
      <path d="M880 330 L960 290 L960 400 L880 360 Z" fill="#2a2d33" {...O} />
      {[0, 1, 2].map((i) => <path key={i} d={`M${975 + i * 22} ${310 - i * 6} q${14 + i * 6} ${35 + i * 6} 0 ${70 + i * 12}`} stroke="#ffd166" strokeWidth={5} fill="none" opacity={0.5 + 0.5 * Math.sin(t * 9 - i)} />)}
    </g>
  </g>
);

/** Туалет гипермаркета: плитка, кабинка с распахнутой дверью, унитаз; Шрам садится на y=FLOOR в кабинке */
export const WC2D = ({ t }: { t: number }) => (
  <g>
    <defs>
      <pattern id="e4tile" width={70} height={70} patternUnits="userSpaceOnUse">
        <rect width={70} height={70} fill="#b9c9c4" stroke="#9aaba5" strokeWidth={3} />
      </pattern>
    </defs>
    <rect width={1080} height={FLOOR} fill="url(#e4tile)" />
    <rect width={1080} height={FLOOR} fill="#1b2a2a" opacity={0.18} />
    <rect x={0} y={0} width={1080} height={100} fill="#2b313b" />
    <rect x={420} y={50} width={240} height={22} rx={6} fill="#fff3cf" opacity={Math.sin(t * 23) > -0.8 ? 1 : 0.3} {...O} />
    <rect x={0} y={FLOOR} width={1080} height={490} fill="#6f7d79" />
    {Array.from({ length: 8 }, (_, i) => <path key={i} d={`M0 ${FLOOR + 30 + i * 60} H1080`} stroke="#61706c" strokeWidth={4} />)}
    {/* кабинка: перегородки, задняя стенка, унитаз */}
    <rect x={430} y={520} width={460} height={910} fill="#a7b8b2" {...O} />
    <rect x={410} y={500} width={30} height={930} fill="#5b8086" {...O} />
    <rect x={880} y={500} width={30} height={930} fill="#5b8086" {...O} />
    <g>
      <rect x={720} y={1050} width={110} height={190} rx={14} fill="#eef1f2" {...O} />
      <path d="M560 1270 C560 1230 620 1220 700 1222 L800 1222 C840 1222 850 1250 846 1290 L840 1330 L700 1350 C640 1350 600 1330 590 1310 Z" fill="#eef1f2" {...O} />
      <path d="M640 1350 L650 1430 L770 1430 L780 1340 Z" fill="#dfe5e7" {...O} />
      <rect x={540} y={760} width={70} height={90} rx={8} fill="#f4f4f2" {...O} />
    </g>
    {/* грязь туалета: трещины, ржавые подтёки, бумага, каракули */}
    <path d="M120 300 l40 60 l-20 50 l50 70 M960 200 l-30 80 l30 40" stroke="#5b6a65" strokeWidth={4} fill="none" />
    {Array.from({ length: 7 }, (_, i) => <path key={i} d={`M${60 + i * 150} 110 q-4 ${120 + (i % 3) * 60} 4 ${240 + (i % 3) * 80}`} stroke="#6b5a32" strokeWidth={8} opacity={0.25} fill="none" />)}
    <rect x={430} y={1340} width={460} height={90} fill="#3b3a30" opacity={0.18} />
    <path d="M520 1430 c30 -14 70 -8 90 6 c-10 18 -70 22 -90 -6 Z" fill="#f4f4f2" stroke="#b9bbb6" strokeWidth={2} />
    <path d="M610 1428 q40 30 110 20" stroke="#f4f4f2" strokeWidth={10} fill="none" strokeLinecap="round" />
    <ellipse cx={760} cy={1500} rx={120} ry={20} fill="#c9b85a" opacity={0.25} />
    <path d="M470 700 q20 -30 40 0 t40 0 M480 760 l60 -10" stroke="#2b3a8a" strokeWidth={5} fill="none" opacity={0.7} />
    <text x={790} y={980} fontFamily={MONT} fontWeight={900} fontSize={30} fill="#7a2a2a" opacity={0.6} transform="rotate(-8 790 980)">ВАЛЕРА ЛОХ</text>
    {/* распахнутая дверь кабинки (к камере, сбоку) */}
    <path d="M410 520 L250 470 L250 1480 L410 1430 Z" fill="#6a8f95" {...O} />
    <rect x={262} y={950} width={20} height={60} rx={6} fill="#c9a24a" {...O} />
    <rect x={560} y={560} width={200} height={80} rx={10} fill="#e7c44a" {...O} />
    <text x={660} y={614} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={44} fill="#1d1a1c">WC</text>
  </g>
);
