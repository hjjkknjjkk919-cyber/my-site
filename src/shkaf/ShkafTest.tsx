import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { MONT } from "../pelmeni/kit";
import { Demon, Human } from "../compositions/NuansEp3/body";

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
    <Bulb x={520} y={210} />
  </g>
);

/* ── комната ── */
const Room = () => (
  <g>
    <rect x={0} y={0} width={1080} height={FLOOR} fill="#4f4a3a" />
    {Array.from({ length: 12 }, (_, i) => Array.from({ length: 16 }, (_, j) => <circle key={`${i}-${j}`} cx={45 + i * 90 + (j % 2) * 45} cy={40 + j * 90} r={10} fill="#5e5844" />))}
    <Stains seed={11} x0={0} y0={0} w={1080} h={1300} n={18} c="#262012" o={0.4} />
    {/* ковёр на стене */}
    <rect x={250} y={420} width={520} height={360} rx={10} fill="#7a2626" {...O} />
    <rect x={280} y={450} width={460} height={300} fill="none" stroke="#c9a24a" strokeWidth={8} />
    <path d="M510 470 L700 600 L510 730 L320 600 Z" fill="#3a5a6a" stroke="#c9a24a" strokeWidth={6} />
    <circle cx={510} cy={600} r={40} fill="#c9a24a" />
    <Window x={790} y={300} w={250} h={360} />
    {/* шкаф-стенка, дверца открыта */}
    <rect x={10} y={300} width={300} height={1110} fill="#0b0a08" {...O} />
    <rect x={10} y={300} width={300} height={1110} fill="url(#closetDark)" />
    <path d="M310 300 L380 270 L380 1440 L310 1410 Z" fill="#6b4e2e" {...O} />
    <rect x={0} y={280} width={330} height={30} fill="#5a4026" {...O} />
    {/* диван */}
    <rect x={430} y={1100} width={600} height={260} rx={30} fill="#5a5f3a" {...O} />
    <rect x={460} y={980} width={540} height={170} rx={30} fill="#646a42" {...O} />
    <path d="M730 1110 V1350" {...O} />
    <Stains seed={60} x0={470} y0={1120} w={520} h={200} n={6} c="#2a2a14" o={0.45} />
    {/* пол */}
    <rect x={0} y={FLOOR - 150} width={1080} height={560} fill="#3e3222" />
    {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M0 ${FLOOR - 150 + i * 46} H1080`} stroke="#33291b" strokeWidth={4} />)}
    <ellipse cx={600} cy={1720} rx={380} ry={90} fill="#5a2a2a" opacity={0.7} {...O} strokeWidth={4} />
    {/* телевизор светит голубым */}
    <circle cx={1040} cy={1300} r={300} fill="url(#tvGlow)" />
    <rect x={930} y={1260} width={150} height={120} rx={10} fill="#2a2a2a" {...O} />
    <rect x={945} y={1274} width={120} height={84} fill="#9ec5ff" opacity={0.85} />
    <Bulb x={600} y={160} />
  </g>
);

const Grade = () => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0 }}>
    <defs>
      <filter id="grain">
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={4} />
        <feColorMatrix values="0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 0 0.5  0 0 0 1.4 -0.45" />
      </filter>
      <radialGradient id="vig" cx="50%" cy="45%" r="75%">
        <stop offset="55%" stopColor="#000" stopOpacity={0} />
        <stop offset="100%" stopColor="#000" stopOpacity={0.85} />
      </radialGradient>
    </defs>
    {/* болотный тон и полумрак */}
    <rect width={1080} height={1920} fill="#26341a" opacity={0.32} style={{ mixBlendMode: "multiply" }} />
    <rect width={1080} height={1920} fill="url(#vig)" />
    <rect width={1080} height={1920} filter="url(#grain)" opacity={0.22} style={{ mixBlendMode: "overlay" }} />
    {Array.from({ length: 240 }, (_, i) => <rect key={i} x={0} y={i * 8} width={1080} height={2} fill="#000" opacity={0.08} />)}
  </svg>
);

const Sub = ({ text, who }: { text: string; who: string }) => (
  <g>
    <rect x={540 - who.length * 9 - 14} y={1586} width={who.length * 18 + 28} height={34} rx={6} fill="#f4f1e6" />
    <text x={540} y={1610} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={22} fill="#16120e">{who}</text>
    <text x={540} y={1690} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={Math.min(66, 1450 / text.length)} fill="#fff" stroke="#000" strokeWidth={12} paintOrder="stroke" strokeLinejoin="round">{text}</text>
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
            <stop offset="0%" stopColor="#9ec5ff" stopOpacity={0.35} />
            <stop offset="100%" stopColor="#9ec5ff" stopOpacity={0} />
          </radialGradient>
          <linearGradient id="closetDark" x1="0" x2="1">
            <stop offset="0%" stopColor="#000" stopOpacity={0.9} />
            <stop offset="100%" stopColor="#1c1a12" stopOpacity={0.6} />
          </linearGradient>
        </defs>
        {kitchen ? <Kitchen /> : <Room />}
        {kitchen ? (
          <>
            {/* Валера вылезает из высокого шкафа с целой пачкой */}
            <Demon kind="valera" x={930} y={FLOOR - 160} s={0.92} t={t} flip pose={{ wR: [150, -880], itemR: <g transform="scale(-1 1)"><Kiriki s={1.6} /></g>, wL: [-60, -560], head: 10, lean: -6 }} amp={0.15} ph={0.4} />
            {/* Дима орёт, трясёт пустой пачкой */}
            <Human kind="dima" x={250} y={FLOOR + 40} s={1.15} t={t} pose={{ wR: [120, -640], itemR: <Kiriki empty />, wL: [-110, -600], head: -6 }} amp={0.95} anger={{ irr: 1, rage: 0.9 }} />
            <Sub who="ДИМА" text="КИРИКОВ НЕ ОСТАЛОСЬ!!" />
          </>
        ) : (
          <>
            {/* Валера наклоняется из шкафа в видеозвонок */}
            <Demon kind="valera" x={170} y={FLOOR - 150} s={0.9} t={t} pose={{ wR: [180, -760], wL: [-40, -540], head: 18, lean: 12 }} amp={0.4} ph={0.4} />
            {/* Дима с телефоном, на экране мама */}
            <Human kind="dima" x={620} y={FLOOR + 40} s={1.15} t={t} flip pose={{ wR: [110, -560], itemR: <g transform="scale(-1 1)"><Phone /></g>, wL: [-120, -620], head: 4 }} amp={0.85} anger={{ irr: 0.9, rage: 0.6 }} />
            <Sub who="ВАЛЕРА" text="ЗДРАВСТВУЙТЕ, ЛЮДМИЛА ПЕТРОВНА" />
          </>
        )}
      </svg>
      <Grade />
    </AbsoluteFill>
  );
};
