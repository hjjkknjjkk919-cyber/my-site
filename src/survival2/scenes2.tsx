import React from "react";
import { MaxBack, MaxBackWithRadio, CANOPY_LIGHT, RadioHand, MaxBust, MaxCharacter, MaxHand, Limb, MAX, K, KS, KL, RIM_COLD, RIM_WARM } from "../components/art/Max";
import { FONT } from "../components/art/UI";
import { tr, fmtMoney } from "./i18n";
import { Palm, JungleWall, Pebbles, Shell, Coconut, Driftwood, Crab, Tent, Footprints, ForegroundLeaves, Leaf, Bushes, G, DeepRainforestBg, ForestFloorCamp, BigTrunk, Monstera, BananaLeaf, FernFrondNS, MossVine } from "./jungle";
import { AnatomicalLegBoot, CrawlingViperAttack, ViperStage, LEG_ANKLE, STAGE_DY, swellPt } from "./closeups";
import { C, Callout, Cell, Draw, Drop, Fly, Grub, Hatch, KidneySection, Label, Rat, RottenMeat, Ruler, Stamp, Thermometer, VMark, ViperBody, ViperHead, XMark } from "./fauna";
// SURVIVAL2 v2 — сцены по PRODUCTION_JOURNAL.md. Каждая сцена: t (с от начала бита), k (0..1), len.
export type SP = { t: number; k: number; len: number };
const INKC = "#1A1817";
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a: number, b: number, k: number) => a + (b - a) * clamp(k);
const io = (k: number) => { const x = clamp(k); return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2; }; // Easing.inOut(cubic)
const seg = (t: number, a: number, b: number, v0 = 0, v1 = 1) => lerp(v0, v1, io((t - a) / (b - a)));
const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const noise = (t: number, s = 0) => Math.sin(t * 2.3 + s) * 0.5 + Math.sin(t * 3.7 + s * 2) * 0.3 + Math.sin(t * 5.9 + s * 3) * 0.2; // плавный шум
const mix = (a: [number, number], b: [number, number], k: number): [number, number] => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];

// ---------- общий холст ----------
const Svg: React.FC<{ children: React.ReactNode; style?: React.CSSProperties; grit?: boolean }> = ({ children, style, grit = false }) => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0, ...style }}>
    <defs>
      <filter id="gritty-ink" x="-5%" y="-5%" width="110%" height="110%">
        <feTurbulence type="fractalNoise" baseFrequency="0.04" numOctaves={3} seed={7} result="n" />
        <feDisplacementMap in="SourceGraphic" in2="n" scale={2.2} xChannelSelector="R" yChannelSelector="G" />
      </filter>
    </defs>
    <g filter={grit ? "url(#gritty-ink)" : undefined}>{children}</g>
  </svg>
);
/** Размытый передний план (stdDeviation 4 ≈ blur 4px). */
const Foreground: React.FC<{ kind?: "rocks" | "grass" | "rain"; t?: number; c?: string }> = ({ kind = "rocks", t = 0, c = "#07090B" }) => (
  <div style={{ position: "absolute", inset: 0, filter: "blur(4px)" }}>
    <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
      {kind === "rocks" && <path d="M-40 1920 L-40 1420 C40 1380 120 1400 190 1470 C240 1520 260 1600 250 1920 Z M1120 1920 L1120 1500 C1040 1470 980 1500 940 1560 C910 1610 900 1700 910 1920 Z" fill={c} />}
      {kind === "grass" && Array.from({ length: 26 }, (_, i) => { const x = (i < 13 ? i * 18 - 30 : 840 + (i - 13) * 20); const h = 180 + rnd(i) * 220; return <path key={i} d={`M${x} 1920 Q${x + 10 + Math.sin(t + i) * 8} ${1920 - h / 2} ${x + 30 + Math.sin(t * 1.3 + i) * 14} ${1920 - h} L${x + 22} 1920 Z`} fill={c} />; })}
      {kind === "rain" && Array.from({ length: 14 }, (_, i) => { const x = rnd(i) * 1080, y = ((rnd(i + 3) * 2200 + t * 2600) % 2300) - 200; return <path key={i} d={`M${x} ${y} l-40 160`} stroke="rgba(170,195,220,0.35)" strokeWidth={10} strokeLinecap="round" />; })}
    </svg>
  </div>
);
const Rock: React.FC<{ x: number; y: number; w: number; h: number; c?: string; wet?: boolean; light?: string }> = ({ x, y, w, h, c = "#4A4640", wet, light }) => {
  const d = `M${-w / 2} 0 C${-w / 2} ${-h * 0.6} ${-w * 0.3} ${-h} ${-w * 0.05} ${-h} C${w * 0.25} ${-h * 1.05} ${w * 0.48} ${-h * 0.55} ${w / 2} 0 Z`;
  return (
    <g transform={`translate(${x} ${y})`}>
      <path d={d} fill={c} {...KL} />
      <Hatch d={d} step={9} angle={-40} o={0.35} box={[-w / 2, -h * 1.1, w, h * 1.2]} />
      <path d={`M${w * 0.08} ${-h * 0.98} C${w * 0.3} ${-h * 0.9} ${w * 0.45} ${-h * 0.5} ${w / 2 - 4} -2 L${w * 0.12} -2 Z`} fill="rgba(0,0,0,0.3)" />
      {light && <path d={`M${-w * 0.45} ${-h * 0.4} C${-w * 0.35} ${-h * 0.85} ${-w * 0.15} ${-h * 0.97} ${w * 0.05} ${-h * 0.98}`} fill="none" stroke={light} strokeWidth={4} opacity={0.8} />}
      {wet && <path d={`M${-w * 0.2} ${-h * 0.8} l${w * 0.12} -4 M${w * 0.1} ${-h * 0.7} l${w * 0.1} 2`} stroke="#B9D3EA" strokeWidth={4} strokeLinecap="round" opacity={0.8} />}
    </g>
  );
};
const Fire: React.FC<{ x: number; y: number; t: number; s?: number; out?: number }> = ({ x, y, t, s = 1, out = 0 }) => {
  const f = 1 - clamp(out);
  const fl = (ph: number, amp: number) => amp * noise(t * 2.2, ph);
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      {[-1, 1].map((sd) => (
        <g key={sd} transform={`rotate(${sd * 16})`}>
          <path d="M-110 -14 L110 -14 C120 -14 124 14 110 14 L-110 14 C-120 14 -124 -14 -110 -14 Z" fill="#4A3423" {...K} />
          <path d="M-90 -6 l40 0 M-30 4 l50 0 M40 -4 l40 0" stroke="rgba(0,0,0,0.4)" strokeWidth={2.5} />
          <ellipse cx={110 * sd} cy={0} rx={8} ry={13} fill="#7A5A3A" {...KS} />
        </g>
      ))}
      {Array.from({ length: 7 }, (_, i) => <ellipse key={i} cx={-60 + i * 20} cy={10} rx={12} ry={7} fill={out > 0.5 ? "#3a3632" : "#C4501E"} {...KS} />)}
      <g transform={`scale(${f} ${f})`} opacity={f > 0.02 ? 1 : 0}>
        <path d={`M-70 0 C-86 ${-60 + fl(0, 10)} -40 ${-110 + fl(1, 14)} -16 ${-200 + fl(2, 20)} C-6 ${-130 + fl(3, 10)} 6 ${-150 + fl(4, 14)} 20 ${-230 + fl(5, 22)} C40 ${-150 + fl(6, 12)} 90 ${-90 + fl(7, 10)} 72 0 Z`} fill="#B2452A" {...K} />
        <path d={`M-44 0 C-52 ${-50 + fl(8, 8)} -20 ${-90 + fl(9, 10)} -2 ${-150 + fl(10, 14)} C14 ${-100 + fl(11, 10)} 50 ${-60 + fl(12, 8)} 44 0 Z`} fill={C.amber} {...KS} />
        <path d={`M-18 0 C-20 -30 -6 ${-56 + fl(13, 6)} 2 ${-80 + fl(14, 8)} C14 -50 22 -26 18 0 Z`} fill="#FBE3A0" />
        {Array.from({ length: 6 }, (_, i) => { const ph = (t * 0.6 + rnd(i)) % 1; return <circle key={i} cx={-40 + rnd(i + 3) * 80 + Math.sin(t * 3 + i) * 12} cy={-80 - ph * 260} r={3} fill="#FBC56A" opacity={1 - ph} />; })}
      </g>
    </g>
  );
};
const Rain: React.FC<{ t: number; n?: number; o?: number; slant?: number }> = ({ t, n = 90, o = 0.5, slant = 0.25 }) => (
  <g opacity={o}>
    {Array.from({ length: n }, (_, i) => {
      const x = rnd(i) * 1300 - 100, y = ((rnd(i + 2) * 2300 + t * (1700 + rnd(i + 3) * 600)) % 2300) - 200;
      return <path key={i} d={`M${x} ${y} l${-80 * slant} 80`} stroke="#A9C1D8" strokeWidth={3} strokeLinecap="round" />;
    })}
  </g>
);
export const Radio: React.FC<{ t: number; s?: number }> = ({ t, s = 1 }) => {
  const on = Math.floor(t * 3) % 2 === 0;
  return (
    <g transform={`scale(${s})`}>
      <path d="M-14 -70 L-18 -150 C-18 -158 -8 -158 -8 -150 L-4 -70 Z" fill="#1F2226" {...KS} />
      <path d="M-40 -70 C-40 -78 -32 -84 -24 -84 L24 -84 C32 -84 40 -78 40 -70 L40 84 C40 94 32 100 22 100 L-22 100 C-32 100 -40 94 -40 84 Z" fill="#2F3338" {...K} />
      <path d="M-40 -60 L-46 -60 L-46 70 L-40 70 M40 -60 L46 -60 L46 70 L40 70" fill="#1A1C1F" {...KS} />
      <path d="M-26 -66 L26 -66 L26 -30 L-26 -30 Z" fill="#7C9474" {...KS} />
      <text x={0} y={-42} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={12} fill="#1A1817">CH 16</text>
      {Array.from({ length: 5 }, (_, i) => <path key={i} d={`M-22 ${-18 + i * 9} L22 ${-18 + i * 9}`} stroke="#14161A" strokeWidth={3} strokeLinecap="round" />)}
      <circle cx={0} cy={56} r={20} fill={on ? C.red : "#8E2A2A"} {...K} />
      <circle cx={-6} cy={50} r={5} fill="rgba(255,255,255,0.45)" />
      <text x={0} y={92} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={13} fill="#F4EFE6">SOS</text>
    </g>
  );
};
const Bottle: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <path d="M-30 -70 C-30 -84 -14 -92 -12 -110 L-12 -134 L12 -134 L12 -110 C14 -92 30 -84 30 -70 L30 120 C30 132 22 138 12 138 L-12 138 C-22 138 -30 132 -30 120 Z" fill="rgba(236,232,220,0.28)" {...K} />
    <path d={`M-28 ${-20 + 5 * noise(t * 3)} C-10 ${-26 - 6 * noise(t * 3, 2)} 10 ${-14 + 6 * noise(t * 3, 4)} 28 ${-20 - 4 * noise(t * 3, 1)} L28 120 C28 130 20 136 12 136 L-12 136 C-20 136 -28 130 -28 120 Z`} fill="#C9A83A" opacity={0.85} />
    <path d="M-16 -134 L16 -134 L16 -150 L-16 -150 Z" fill="#3B5B76" {...KS} />
    <path d="M18 -60 L18 100" stroke="rgba(255,255,255,0.5)" strokeWidth={5} strokeLinecap="round" />
  </g>
);
/** Рукав + кисть, входящие в кадр (ECU рук). */
const ArmIn: React.FC<{ from: [number, number]; to: [number, number]; hand: "grip" | "point" | "flat"; item?: React.ReactNode; s?: number; dark?: number; rim?: string }> = ({ from, to, hand, item, s = 1, dark = 0, rim }) => {
  const a = (Math.atan2(-(to[0] - from[0]), to[1] - from[1]) * 180) / Math.PI;
  const L = Math.hypot(to[0] - from[0], to[1] - from[1]) / s;
  const d = `M-44 -40 L-38 ${L} L38 ${L} L44 -40 Z`;
  return (
    <g transform={`translate(${from[0]} ${from[1]}) rotate(${a}) scale(${s})`}>
      <path d={d} fill={MAX.jacket} {...K} />
      <path d={`M10 -40 L10 ${L}`} stroke="rgba(0,0,0,0.22)" strokeWidth={30} />
      {dark > 0 && <path d={d} fill="#0B0D10" opacity={0.68 * dark} />}
      {rim && <path d={`M44 -40 L38 ${L}`} stroke={rim} strokeWidth={4} vectorEffect="non-scaling-stroke" />}
      <path d={`M-42 ${L - 24} L42 ${L - 24} L40 ${L + 4} L-40 ${L + 4} Z`} fill={MAX.jacketDk} {...KS} />
      <g transform={`translate(0 ${L})`}><MaxHand type={hand} item={item} dark={dark * 0.5} /></g>
    </g>
  );
};
/** Море с перспективой: волны мельче и плотнее к горизонту, дымка у горизонта, солнечная дорожка. */
const Sea: React.FC<{ t: number; y?: number; sunX?: number; bottom?: number }> = ({ t, y = 880, sunX = 800, bottom = 1420 }) => {
  const H = bottom - y, N = 16;
  return (
    <g>
      <defs>
        <linearGradient id="seaG" x1="0" y1={y} x2="0" y2={bottom} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#4E5F69" /><stop offset="0.18" stopColor="#2F4654" /><stop offset="1" stopColor="#14222B" />
        </linearGradient>
        <linearGradient id="hazeG" x1="0" y1={y - 40} x2="0" y2={y + 60} gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#C9A27A" stopOpacity={0} /><stop offset="0.45" stopColor="#C9A27A" stopOpacity={0.28} /><stop offset="1" stopColor="#C9A27A" stopOpacity={0} />
        </linearGradient>
      </defs>
      <path d={`M0 ${y} L1080 ${y} L1080 ${bottom} L0 ${bottom} Z`} fill="url(#seaG)" />
      {Array.from({ length: N }, (_, i) => {
        const k = (i + 1) / N, yy = y + H * Math.pow(k, 1.9), sc = 0.12 + 1.1 * k, wl = 90 * sc;
        const off = ((t * (8 + 34 * k) + i * 37) % wl) - wl;
        return <path key={i} d={`M${off} ${yy} ` + Array.from({ length: Math.ceil(1180 / wl) + 1 }, () => `q${wl / 2} ${-7 * sc} ${wl} 0`).join(" ")} fill="none" stroke="rgba(190,210,220,1)" strokeOpacity={0.08 + 0.2 * k} strokeWidth={1 + 3.2 * k} />;
      })}
      {Array.from({ length: 12 }, (_, i) => {
        const k = (i + 1) / 12, yy = y + 6 + H * 0.5 * Math.pow(k, 1.7), w = 16 + 70 * k, sh = Math.sin(t * 3 + i * 1.7) * 6 * k;
        return <path key={i} d={`M${sunX - w / 2 + sh} ${yy} l${w} 0`} stroke="#E6B36A" strokeOpacity={0.55 - 0.35 * k} strokeWidth={2 + 2.5 * k} strokeLinecap="round" />;
      })}
      <rect x={0} y={y - 40} width={1080} height={100} fill="url(#hazeG)" />
      <path d={`M0 ${y} L1080 ${y}`} stroke="#E6B36A" strokeWidth={2} opacity={0.5} />
    </g>
  );
};
/** Катер: корпус с полосой и тенью, леер, рубка с крышей, окна с бликом, мачта с флажком, мотор, кильватер и отражение. */
const Boat: React.FC<{ x: number; y: number; s: number; t: number }> = ({ x, y, s, t }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M-120 54 C-220 50 -300 40 -420 34 M-120 60 C-220 70 -300 86 -420 104" stroke="rgba(230,240,240,0.35)" strokeWidth={6} strokeLinecap="round" fill="none" />
    <path d="M-132 54 C-200 52 -250 46 -320 48" stroke="rgba(236,242,240,0.7)" strokeWidth={12} strokeLinecap="round" fill="none" />
    <path d="M-112 62 L112 62 L88 96 L-86 96 Z" fill="#0C151C" opacity={0.45} />
    <path d="M-140 6 L-158 6 L-162 44 L-148 48 Z" fill="#2B3036" {...KS} />
    <path d="M-130 0 L130 0 C122 34 92 56 50 60 L-80 60 C-110 52 -128 30 -130 0 Z" fill={C.terra} {...K} />
    <path d="M-127 15 L127 15" stroke={C.white} strokeWidth={6} />
    <path d="M-118 34 L118 34 C102 50 80 58 50 60 L-80 60 C-102 54 -114 44 -118 34 Z" fill="#000" opacity={0.28} />
    <path d="M-122 -10 L112 -10 M-104 -10 v10 M-64 -10 v10 M64 -10 v10 M104 -10 v10" stroke={INKC} strokeWidth={3} />
    <path d="M-70 0 L-70 -60 L40 -60 L56 0 Z" fill={C.white} {...K} />
    <path d="M10 -60 L40 -60 L56 0 L10 0 Z" fill="#000" opacity={0.2} />
    <path d="M-80 -60 L50 -60 L44 -72 L-74 -72 Z" fill="#8A8F94" {...KS} />
    <path d="M-56 -48 L-24 -48 L-24 -22 L-56 -22 Z M-12 -48 L22 -48 L27 -22 L-12 -22 Z" fill="#3B5B76" {...KS} />
    <path d="M-52 -26 L-40 -44 M-8 -26 L4 -44" stroke="rgba(255,255,255,0.45)" strokeWidth={3} />
    <path d="M-60 -72 L-60 -136" stroke={INKC} strokeWidth={5} />
    <path d={`M-60 -134 l30 ${5 + 3 * Math.sin(t * 6)} l-30 11 Z`} fill={C.red} stroke={INKC} strokeWidth={2} />
  </g>
);
const Money: React.FC<{ k: number; v?: string; y?: number; red?: boolean }> = ({ k, v = "1 000 000 ₽", y = 480, red }) => (
  <g transform={`translate(540 ${y}) scale(${1.4 - 0.4 * clamp(k)})`} opacity={clamp(k * 3)}>
    <rect x={-230} y={-56} width={460} height={112} rx={12} fill="#1F2328" stroke={INKC} strokeWidth={4} />
    <rect x={-222} y={-48} width={444} height={96} rx={8} fill="none" stroke={C.red} strokeWidth={3} />
    <text x={0} y={20} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={60} fill={C.red}>{tr(v)}</text>
  </g>
);

// ===================== БИТЫ =====================
// 1. Через плечо: лодка уплывает; затем Макс 3/4 провожает её, всплывает миллион
/** Песок с градиентом и зерном внутри path. */
const Sand: React.FC<{ d: string; id: string; y0: number; y1: number; n?: number; seed?: number }> = ({ d, id, y0, y1, n = 380, seed = 0 }) => (
  <g>
    <defs>
      <linearGradient id={`sd${id}`} x1="0" y1={y0} x2="0" y2={y1} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#BFA676" /><stop offset="1" stopColor="#6E5B3E" /></linearGradient>
      <clipPath id={`sc${id}`}><path d={d} /></clipPath>
    </defs>
    <path d={d} fill={`url(#sd${id})`} {...K} />
    <g clipPath={`url(#sc${id})`}>
      {Array.from({ length: n }, (_, i) => <circle key={i} cx={rnd(seed + i * 3) * 1080} cy={y0 + rnd(seed + i * 7) * (y1 - y0)} r={0.9 + rnd(seed + i * 11) * 1.6} fill={rnd(seed + i * 13) < 0.72 ? "rgba(70,52,30,0.5)" : "rgba(240,225,190,0.55)"} />)}
      {Array.from({ length: 8 }, (_, i) => { const y = y0 + (i + 1) * (y1 - y0) / 9, x = rnd(seed + i) * 700; return <path key={i} d={`M${x} ${y} q90 -8 180 0 q90 8 180 0`} fill="none" stroke="rgba(60,44,26,0.3)" strokeWidth={2} />; })}
    </g>
  </g>
);
const Foam: React.FC<{ y: number; t: number; amp?: number; o?: number }> = ({ y, t, amp = 6, o = 0.8 }) => (
  <path d={"M-20 " + y + " " + Array.from({ length: 23 }, (_, i) => `L${(i + 1) * 50 - 20} ${(y + amp * Math.sin(t * 3 + i * 1.1)).toFixed(1)}`).join(" ")} fill="none" stroke={`rgba(236,242,240,${o})`} strokeWidth={5} strokeLinecap="round" />
);
const FireGlow: React.FC<{ x: number; y: number; r: number; t: number; o?: number; id: string }> = ({ x, y, r, t, o = 0.35, id }) => (
  <g style={{ mixBlendMode: "screen" }}>
    <defs><radialGradient id={`fg${id}`} cx={x} cy={y} r={r} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#F59E0B" stopOpacity={1} /><stop offset="0.45" stopColor="#E2622A" stopOpacity={0.45} /><stop offset="1" stopColor="#E2622A" stopOpacity={0} /></radialGradient></defs>
    <rect x={0} y={0} width={1080} height={1920} fill={`url(#fg${id})`} opacity={o * (0.88 + 0.12 * noise(t * 3, 5))} />
  </g>
);

/** Эталон общего плана острова: вода спереди с пеной → пляж в перспективе (мокрый/сухой песок, галька, ракушки, ветки, лагерь, Макс у костра) → справа открытое море до горизонта с закатом и уходящим катером → сверху и слева стена джунглей вглубь (за джунглями моря нет). */
const IslandCampSpace: React.FC<{ t: number; boat: number; Sky: React.FC; JungleBg: React.FC<{ seed: number; y1: number; near: number; tt: number }>; pitRing: (cx: number, cy: number, r: number, key: string) => React.ReactNode }> = ({ t, boat, Sky, JungleBg, pitRing }) => {
  // рваный край джунглей: от правого верха вниз к берегу
  const E: [number, number][] = [[1120, 300], [980, 330], [880, 420], [820, 540], [780, 680], [752, 820], [730, 940], [710, 1010]];
  const pts: [number, number][] = [];
  for (let i = 0; i < E.length - 1; i++) for (let j = 0; j < 5; j++) { const u = j / 5; pts.push([E[i][0] + (E[i + 1][0] - E[i][0]) * u, E[i][1] + (E[i + 1][1] - E[i][1]) * u]); }
  pts.push(E[E.length - 1]);
  const edge = pts.map((p, i) => { if (!i) return `L${p[0]} ${p[1]}`; const q = pts[i - 1], mx = (p[0] + q[0]) / 2 + 10 + rnd(i + 300) * 22, my = (p[1] + q[1]) / 2 - 6 - rnd(i + 301) * 10; return `Q${mx.toFixed(1)} ${my.toFixed(1)} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`; }).join(" ");
  const JG = `M-40 -40 L1120 -40 ${edge} L-40 1010 Z`;
  const BEACH = "M-40 985 C260 958 560 956 720 968 C840 980 960 1012 1120 1040 L1120 1460 L-40 1460 Z";
  return (
    <>
      <Sky /><circle cx={940} cy={846} r={36} fill="#E6A45A" opacity={0.9} />
      <Sea t={t} y={880} sunX={940} bottom={1080} />
      <Boat x={850 + boat * 180} y={898} s={0.2 - 0.06 * boat} t={t} />
      <defs><clipPath id="jgS"><path d={JG} /></clipPath></defs>
      <g clipPath="url(#jgS)"><JungleBg seed={23} y1={1010} near={640} tt={t} /></g>
      {/* мягкий край джунглей: листья и пальмовые ветки свешиваются в сторону моря */}
      {pts.filter((_, i) => i % 2 === 0).map((p, i) => <Leaf key={i} x={p[0] - 14} y={p[1]} len={70 + rnd(i + 600) * 70} rot={70 + rnd(i + 601) * 50} c={i % 3 ? G.leaf : G.leafLt} split={i % 4 === 1} edge="rgba(245,158,11,0.35)" />)}
      {pts.filter((_, i) => i % 3 === 1).map((p, i) => <Leaf key={"b" + i} x={p[0] - 20} y={p[1] + 10} len={60 + rnd(i + 700) * 50} rot={120 + rnd(i + 701) * 30} c={G.mid} />)}
      {/* мокрая полоса и пена вдоль правого берега */}
      <Sand d={BEACH} id="b" y0={956} y1={1460} n={520} seed={7} />
      <path d="M720 968 C840 980 960 1012 1120 1040 L1120 1064 C960 1036 840 1004 720 990 Z" fill="#5E4E36" opacity={0.75} />
      <path d={"M700 970 " + Array.from({ length: 9 }, (_, i) => { const x = 700 + (i + 1) * 48; return `L${x} ${(968 + (x - 700) * 0.17 + 4 * Math.sin(t * 3 + i)).toFixed(1)}`; }).join(" ")} fill="none" stroke="rgba(236,242,240,0.8)" strokeWidth={4} strokeLinecap="round" />
      <path d="M-40 985 C260 958 560 956 720 968 L720 990 C560 978 260 980 -40 1008 Z" fill="#0B0D10" opacity={0.35} />
      {/* передний план: мокрый песок с отражением неба → многослойная пена → вода с перспективной рябью и бликами */}
      <path d="M-40 1290 C300 1282 760 1282 1120 1290 L1120 1340 L-40 1340 Z" fill="#4A3C2A" />
      {Array.from({ length: 7 }, (_, i) => <path key={i} d={`M${120 + i * 140 + rnd(i + 500) * 40} ${1300 + (i % 3) * 10} l${50 + rnd(i + 501) * 40} 0`} stroke="#C98A55" strokeOpacity={0.35} strokeWidth={3} strokeLinecap="round" />)}
      <defs><linearGradient id="frontW" x1="0" y1="1330" x2="0" y2="1960" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#3C5868" /><stop offset="0.35" stopColor="#26404F" /><stop offset="1" stopColor="#14222B" /></linearGradient></defs>
      <path d={"M-40 1330 " + Array.from({ length: 23 }, (_, i) => `L${(i + 1) * 50 - 40} ${(1330 + 8 * Math.sin(t * 2.6 + i * 0.9)).toFixed(1)}`).join(" ") + " L1120 1960 L-40 1960 Z"} fill="url(#frontW)" />
      {Array.from({ length: 12 }, (_, i) => {
        const k = (i + 1) / 12, yy = 1350 + 600 * Math.pow(k, 1.6), sc = 0.35 + 1.4 * k, wl = 90 * sc, off = ((t * (10 + 30 * k) + i * 41) % wl) - wl;
        return <path key={i} d={`M${off} ${yy.toFixed(1)} ` + Array.from({ length: Math.ceil(1200 / wl) + 1 }, () => `q${wl / 2} ${-6 * sc} ${wl} 0`).join(" ")} fill="none" stroke="rgba(200,220,228,1)" strokeOpacity={0.12 + 0.18 * (1 - k)} strokeWidth={1.5 + 3 * k} />;
      })}
      {Array.from({ length: 10 }, (_, i) => { const k = (i + 1) / 10, yy = 1360 + 560 * Math.pow(k, 1.5), w = 20 + 80 * k, x = 140 + rnd(i + 520) * 800 + Math.sin(t * 2 + i) * 10 * k; return <path key={i} d={`M${x} ${yy} l${w} 0`} stroke="#E6B36A" strokeOpacity={0.35 - 0.2 * k} strokeWidth={2 + 2 * k} strokeLinecap="round" />; })}
      <path d={"M-40 1330 " + Array.from({ length: 23 }, (_, i) => `L${(i + 1) * 50 - 40} ${(1330 + 8 * Math.sin(t * 2.6 + i * 0.9)).toFixed(1)}`).join(" ")} fill="none" stroke="rgba(240,245,242,0.9)" strokeWidth={7} strokeLinecap="round" />
      <Foam y={1348} t={t + 1} amp={6} o={0.55} />
      <Foam y={1372} t={t + 2} amp={7} o={0.3} />
      <Foam y={1404} t={t + 3} amp={8} o={0.18} />
      {/* лагерь и мелочи */}
      <Tent x={230} y={1030} s={0.56} t={t} warm="#F59E0B" />
      <Driftwood x={640} y={1030} s={0.42} rot={-4} /><Driftwood x={120} y={1250} s={0.5} rot={8} />
      <Pebbles x={460} y={1020} w={160} n={8} seed={21} light="#F5B56A" />
      <Pebbles x={760} y={1080} w={220} n={12} seed={33} />
      <Pebbles x={300} y={1280} w={260} n={10} seed={45} />
      {/* длинные тени от костра (огонь справа от Макса → тени влево) */}
      <path d="M430 1192 L520 1192 L250 1232 L190 1226 Z" fill="#0B0D10" opacity={0.32} />
      <path d="M150 1036 L330 1036 L60 1074 L-20 1066 Z" fill="#0B0D10" opacity={0.3} />
      <ellipse cx={640} cy={1176} rx={240} ry={46} fill="#F59E0B" opacity={0.12} />
      {pitRing(640, 1172, 64, "q")}
      <Fire x={640} y={1168} t={t} s={0.46} />
      <MaxCharacter t={t} x={470} y={1184} s={0.3} light={CANOPY_LIGHT}
        armL={{ e: [-260, -320], h: [-250, -110], hand: "flat", rot: -20 }} armR={{ e: [260, -310], h: [230, -110], hand: "flat", rot: 20 }}
        legL={{ k: [-300, 10], a: [70, 50] }} legR={{ k: [300, 10], a: [-60, 70] }}
        head={{ t, turn: 0.45, look: [0.85, 0.05], lid: 0.42, tired: 0.4, brow: 0.4 }} />
      <ellipse cx={470} cy={1196} rx={130} ry={14} fill="#0B0D10" opacity={0.3} />
      <Crab x={860} y={1240} s={0.7} t={t} />
      <Coconut x={780} y={1236} r={14} open /><Coconut x={810} y={1244} r={13} />
      <Shell x={930} y={1180} s={0.9} rot={15} /><Shell x={180} y={1300} s={0.8} rot={-20} /><Shell x={650} y={1290} s={0.7} rot={40} />
      <Footprints pts={[[520, 1290], [530, 1262], [520, 1236], [528, 1212]]} />
      <FireGlow x={640} y={1120} r={600} t={t} o={0.36} id="b" />
    </>
  );
};
/** Эталон: общий план полуострова. Ровный горизонт y=680; справа открытое море с закатом и уходящим катером; слева остров тремя ярусами леса без обводок спускается песчаной косой к воде; лагерь на песке; спереди тёмная вода с перспективой волн. */
const DetailedIslandPeninsula: React.FC<{ t: number; boat: number; pitRing: (cx: number, cy: number, r: number, key: string) => React.ReactNode }> = ({ t, boat, pitRing }) => {
  const H = 680;
  const SAND = "M-40 770 C200 758 470 762 640 774 C770 792 880 842 950 902 C900 946 760 986 600 1026 C400 1082 200 1122 -40 1142 Z";
  const DRY = "M-40 770 C200 758 470 762 640 774 C750 790 840 830 900 884 C840 920 720 956 580 994 C390 1046 190 1086 -40 1104 Z";
  const edge = "M950 902 C900 946 760 986 600 1026 C400 1082 200 1122 -40 1142";
  const crowns = (pts: [number, number][], amp: number, sd: number) => pts.map((p, i) => { if (!i) return `M${p[0]} ${p[1]}`; const q = pts[i - 1]; return `Q${((p[0] + q[0]) / 2).toFixed(1)} ${(Math.min(p[1], q[1]) - amp * (0.5 + rnd(sd + i))).toFixed(1)} ${p[0]} ${p[1]}`; }).join(" ");
  const line = (x0: number, x1: number, f: (x: number) => number, n: number): [number, number][] => Array.from({ length: n + 1 }, (_, i) => { const x = x0 + ((x1 - x0) * i) / n; return [x, f(x)]; });
  const farTop = crowns(line(-40, 730, (x) => 330 + Math.pow(Math.max(0, x - 150) / 580, 1.8) * 350 - (x < 150 ? (150 - x) * 0.2 : 0), 16), 26, 900);
  const midTop = crowns(line(-40, 664, (x) => 440 + Math.pow(Math.max(0, x - 120) / 544, 1.7) * 330, 14), 22, 950);
  const crownPts = line(-40, 748, (x) => 300 + Math.pow(Math.max(0, x - 120) / 628, 1.8) * 470 + 18 * Math.sin(x * 0.05), 30);
  const forestTop = crownPts.map((p, i) => { if (!i) return `M${p[0]} ${p[1]}`; const q = crownPts[i - 1]; return `Q${((p[0] + q[0]) / 2).toFixed(1)} ${(Math.min(p[1], q[1]) - 14 - rnd(980 + i) * 20).toFixed(1)} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`; }).join(" ");
  return (
    <>
      <defs>
        <linearGradient id="pSky" x1="0" y1="0" x2="0" y2={H} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#141C26" /><stop offset="0.6" stopColor="#2B3440" /><stop offset="1" stopColor="#8C5230" /></linearGradient>
        <radialGradient id="pSun" cx={880} cy={H - 10} r={190} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#F2B36A" stopOpacity={0.55} /><stop offset="1" stopColor="#F2B36A" stopOpacity={0} /></radialGradient>
        <linearGradient id="pFront" x1="0" y1="1000" x2="0" y2="1960" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#162634" stopOpacity={0} /><stop offset="0.18" stopColor="#162634" stopOpacity={1} /><stop offset="1" stopColor="#0B131B" /></linearGradient>
        <linearGradient id="pShadow" x1="0" y1="760" x2="0" y2="830" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#0B0D10" stopOpacity={0.55} /><stop offset="1" stopColor="#0B0D10" stopOpacity={0} /></linearGradient>
        <clipPath id="pDry"><path d={DRY} /></clipPath>
      </defs>
      {/* слой 1: небо, солнце, открытое море, катер */}
      <path d={`M-40 -40 L1120 -40 L1120 ${H} L-40 ${H} Z`} fill="url(#pSky)" />
      <path d="M520 470 C700 462 860 468 1060 476 M600 560 C760 554 900 558 1080 566" stroke="rgba(214,150,100,0.22)" strokeWidth={12} strokeLinecap="round" fill="none" />
      <rect x={600} y={H - 200} width={560} height={260} fill="url(#pSun)" />
      <circle cx={880} cy={H - 8} r={34} fill="#F0A85E" />
      <Sea t={t} y={H} sunX={880} bottom={1960} />
      <path d="M0 1000 L1080 1000 L1080 1960 L0 1960 Z" fill="url(#pFront)" />
      {Array.from({ length: 14 }, (_, i) => { const k = (i + 1) / 14, yy = 1150 + 780 * Math.pow(k, 1.7), wl = 40 + 260 * k, off = ((t * (12 + 40 * k) + i * 53) % (wl * 2)) - wl * 2; return <path key={i} d={Array.from({ length: Math.ceil(1200 / (wl * 2)) + 2 }, (_, j) => `M${off + j * wl * 2} ${yy.toFixed(1)} l${wl * (0.5 + 0.4 * rnd(i * 7 + j))} 0`).join(" ")} stroke="rgba(190,210,222,1)" strokeOpacity={0.28 - 0.14 * k} strokeWidth={1.5 + 2.5 * k} strokeLinecap="round" />; })}
      <Boat x={960 + boat * 70} y={H + 6} s={0.1 - 0.03 * boat} t={t} />
      {/* слой 2: остров — тот же глубокий лес, что в кадре 3 (DeepRainforestBg), обрезанный по живому рваному силуэту крон */}
      <defs>
        <clipPath id="pForest"><path d={`${forestTop} L748 792 L-40 792 Z`} /></clipPath>
        <radialGradient id="pWarm" cx={470} cy={800} r={330} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#4F3017" stopOpacity={0.45} /><stop offset="1" stopColor="#4F3017" stopOpacity={0} /></radialGradient>
      </defs>
      <g clipPath="url(#pForest)">
        <DeepRainforestBg y1={792} t={t} seed={5} warmX={-400} />
        <rect x={-40} y={300} width={800} height={500} fill="url(#pWarm)" style={{ mixBlendMode: "screen" }} />
      </g>
      {/* рваный край: кроны, пальмы над лесом, листья на фоне неба */}
      {crownPts.filter((_, i) => i % 2 === 0).map(([x, y], i) => <g key={i}>
        <FernFrondNS x={x} y={y + 18} L={70 + rnd(i + 400) * 50} dir={-1} up={0.8} droop={0.7} c="#0F1B14" seed={i + 400} />
        <FernFrondNS x={x} y={y + 18} L={70 + rnd(i + 410) * 50} dir={1} up={0.8} droop={0.7} c="#0F1B14" seed={i + 410} />
        <Monstera x={x + 10} y={y + 40} len={60 + rnd(i + 420) * 30} rot={-30 + rnd(i + 421) * 60} c="#10201A" />
      </g>)}
      {[[120, 360, 250, 30], [330, 410, 230, -20], [560, 560, 190, 26]].map(([x, top, h, lean], i) => {
        const cx = x + lean, cy = top - 20;
        return <g key={i}>
          <path d={`M${x - 7} ${top + h} Q${x + lean * 0.3} ${top + h * 0.4} ${cx - 4} ${cy} L${cx + 4} ${cy} Q${x + lean * 0.3 + 8} ${top + h * 0.4} ${x + 7} ${top + h} Z`} fill="#16211A" />
          {[[-1, 0.5, 0.6], [1, 0.45, 0.6], [-1, 0.2, 0.9], [1, 0.25, 0.85], [1, 0.05, 1.1], [-1, 0.75, 0.35]].map(([dir, up, dr], j) => <FernFrondNS key={j} x={cx} y={cy} L={80 + rnd(i * 9 + j) * 30} dir={dir} up={up} droop={dr} c="#121E17" seed={i * 9 + j} />)}
        </g>;
      })}
      {/* ближний край леса: папоротник, монстера, пальмы — без обводок */}
      {[[40, 790], [180, 784], [320, 786], [450, 790], [560, 796]].map(([x, y], i) => <g key={i}><FernFrondNS x={x} y={y} L={110} dir={-1} up={0.9} droop={0.6} c="#182B21" seed={i} /><FernFrondNS x={x} y={y} L={110} dir={1} up={0.9} droop={0.6} c="#182B21" seed={i + 5} /><FernFrondNS x={x} y={y} L={90} dir={0.3} up={1.4} droop={0.3} c="#1E3428" seed={i + 9} /></g>)}
      {[[100, 790, -20], [260, 788, 15], [400, 792, -10], [520, 798, 25]].map(([x, y, r], i) => <Monstera key={i} x={x} y={y} len={90} rot={r} c="#182B21" />)}
      {[[150, 786, -30], [470, 794, 20]].map(([x, y, r], i) => <BananaLeaf key={i} x={x} y={y} len={160} rot={r} c="#1A2E22" seed={i} />)}
      {/* слой 3: песчаная коса — мокрый песок по кромке, сухой выше, пена */}
      <path d={SAND} fill="#6E5A41" />
      <path d={DRY} fill="#B89A6E" />
      <g clipPath="url(#pDry)">
        {Array.from({ length: 420 }, (_, i) => <circle key={i} cx={rnd(i * 3 + 1) * 1000 - 40} cy={756 + rnd(i * 7 + 2) * 360} r={0.8 + rnd(i * 11 + 3) * 1.4} fill={rnd(i * 13) < 0.7 ? "rgba(90,70,44,0.45)" : "rgba(240,226,196,0.5)"} />)}
        {Array.from({ length: 9 }, (_, i) => { const y = 800 + i * 34, x = rnd(i + 900) * 500; return <path key={i} d={`M${x} ${y} q70 -8 140 0 q70 8 140 0`} fill="none" stroke="rgba(90,70,44,0.28)" strokeWidth={3} />; })}
        <path d="M-40 756 L1120 756 L1120 830 L-40 830 Z" fill="url(#pShadow)" />
      </g>
      <path d={edge} fill="none" stroke="#D8D5CE" strokeOpacity={0.65} strokeWidth={4} strokeDasharray="38 10 20 8" strokeDashoffset={-t * 30} />
      <path d={edge} fill="none" stroke="#D8D5CE" strokeOpacity={0.3} strokeWidth={3} transform={`translate(0 ${12 + 3 * Math.sin(t * 2.5)})`} />
      {/* лагерь */}
      <ellipse cx={470} cy={960} rx={190} ry={44} fill="#F59E0B" opacity={0.16} />
      <path d="M300 976 L380 976 L120 1006 L70 1000 Z" fill="#0B0D10" opacity={0.3} />
      <path d="M150 886 L330 886 L40 914 L-30 908 Z" fill="#0B0D10" opacity={0.28} />
      <Tent x={230} y={884} s={0.5} t={t} warm="#F59E0B" />
      {pitRing(470, 962, 54, "pe")}
      <Fire x={470} y={958} t={t} s={0.38} />
      <MaxCharacter t={t} x={340} y={978} s={0.25} light={CANOPY_LIGHT}
        armL={{ e: [-260, -320], h: [-250, -110], hand: "flat", rot: -20 }} armR={{ e: [260, -310], h: [230, -110], hand: "flat", rot: 20 }}
        legL={{ k: [-300, 10], a: [70, 50] }} legR={{ k: [300, 10], a: [-60, 70] }}
        head={{ t, turn: 0.45, look: [0.9, 0.05], lid: 0.1, squint: 0, tired: 0.2, brow: 0.3 }} />
      <Driftwood x={640} y={1010} s={0.45} rot={-8} />
      <Pebbles x={540} y={900} w={200} n={10} seed={61} light="#F5B56A" />
      <Pebbles x={120} y={1050} w={260} n={12} seed={63} />
      <Shell x={720} y={930} s={0.8} rot={10} /><Shell x={380} y={1060} s={0.9} rot={-25} /><Shell x={820} y={880} s={0.6} rot={40} />
      <Crab x={790} y={950} s={0.55} t={t} />
      <Coconut x={560} y={980} r={11} open />
      <FireGlow x={470} y={920} r={520} t={t} o={0.32} id="pe" />
    </>
  );
};
export const S1: React.FC<SP> = ({ t }) => {
  // 0–1.2 через плечо на берегу | 1.2–2.4 остров: джунгли, лагерь | 2.4–5 Макс у джунглей смотрит на уходящий катер, свет от костра
  const shot = t < 1.2 ? 0 : t < 2.4 ? 1 : 2;
  const boat = seg(t, 0, 5, 0, 1);
  const Sky = () => (<>
    <path d="M0 0 L1080 0 L1080 1000 L0 1000 Z" fill="url(#sky1)" />
    <defs><linearGradient id="sky1" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#151A1F" /><stop offset="0.6" stopColor="#3A3A3A" /><stop offset="0.9" stopColor="#8A5A3A" /></linearGradient></defs>
    <path d="M80 430 C260 420 420 426 560 436 M620 500 C760 492 900 498 1010 508 M140 580 C300 572 420 576 520 586" stroke="rgba(214,170,130,0.22)" strokeWidth={14} strokeLinecap="round" fill="none" />
  </>);
  const pitRing = (cx: number, cy: number, r: number, key: string) => Array.from({ length: 10 }, (_, i) => <ellipse key={key + i} cx={cx + Math.cos((i / 10) * Math.PI * 2) * r} cy={cy + Math.sin((i / 10) * Math.PI * 2) * r * 0.26} rx={r * 0.2} ry={r * 0.13} fill={i % 2 ? "#6B6660" : "#55514B"} stroke={INKC} strokeWidth={1.6} />);
  const JungleBg = ({ seed, y1, near, tt }: { seed: number; y1: number; near: number; tt: number }) => (<>
    <defs><linearGradient id={`jb${seed}`} x1="0" y1="0" x2="0" y2={y1} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#0B100B" /><stop offset="1" stopColor="#1C281C" /></linearGradient></defs>
    <path d={`M-40 -40 L1120 -40 L1120 ${y1 + 40} L-40 ${y1 + 40} Z`} fill={`url(#jb${seed})`} />
    {/* дальний ярус в дымке */}
    <JungleWall y0={60} y1={near - 40} t={tt} seed={seed} />
    <path d={`M-40 0 L1120 0 L1120 ${near} L-40 ${near} Z`} fill="#6E7E74" opacity={0.2} />
    {/* лучи сквозь кроны */}
    <path d="M300 0 L380 0 L560 900 L420 900 Z M640 0 L690 0 L820 820 L740 820 Z" fill="#D8C9A0" opacity={0.05} />
    {/* средний ярус: стволы пальм */}
    {[[120, -20, 1], [430, 30, 2], [700, -40, 3], [980, 20, 4]].map(([x, l, sd]) => <Palm key={sd} x={x} y={near + 120} h={near - 120} lean={l} t={tt} seed={seed + sd} c="#1C281A" trunk="#2A2118" fs={0.45} />)}
    <path d={`M-40 0 L1120 0 L1120 ${near + 140} L-40 ${near + 140} Z`} fill="#4E5E54" opacity={0.1} />
    {/* ближний ярус */}
    <JungleWall y0={near - 120} y1={y1} t={tt} seed={seed + 7} light="rgba(245,158,11,0.55)" />
    <path d="M-40 -40 L1120 -40 L1120 260 L-40 260 Z" fill="url(#topDk)" />
    <defs><linearGradient id="topDk" x1="0" y1="-40" x2="0" y2="260" gradientUnits="userSpaceOnUse"><stop offset="0" stopColor="#07090B" stopOpacity={0.9} /><stop offset="1" stopColor="#07090B" stopOpacity={0} /></linearGradient></defs>
  </>);
  if (shot === 0) {
    const push = 1 + 0.04 * clamp(t / 1.2);
    const BEACH = "M-40 1110 C260 1086 620 1094 1120 1124 L1120 1960 L-40 1960 Z";
    return (<>
      <Svg>
        <g transform={`translate(540 1150) scale(${push}) translate(-540 -1150)`}>
          <Sky /><circle cx={790} cy={820} r={62} fill="#E6A45A" opacity={0.9} />
          <path d="M20 822 C70 796 140 790 200 810 C230 806 262 812 290 822 Z" fill="#59626A" opacity={0.75} />
          <Sea t={t} y={822} sunX={790} bottom={1130} />
          <Boat x={640 + boat * 360} y={900} s={0.72 - 0.28 * boat} t={t} />
          <path d="M-40 1124 C260 1100 620 1108 1120 1138 L1120 1150 L-40 1150 Z" fill="#4E3F2B" opacity={0.8} />
          <Sand d={BEACH} id="a" y0={1086} y1={1960} n={520} seed={3} />
          <Foam y={1112} t={t} />
          <Foam y={1128} t={t + 1} amp={4} o={0.4} />
          <Pebbles x={60} y={1240} w={220} n={10} seed={9} light={RIM_WARM} />
          <Shell x={250} y={1300} s={1} rot={-30} /><Shell x={930} y={1330} s={1.1} rot={18} />
          <Driftwood x={900} y={1200} s={0.7} rot={-6} />
          <Coconut x={180} y={1350} r={20} />
          {pitRing(760, 1262, 70, "p")}
          <Fire x={760} y={1258} t={t} s={0.5} />
          <FireGlow x={760} y={1200} r={560} t={t} o={0.34} id="a" />
          <g transform="translate(400 1090) scale(0.84)">
            <MaxBackWithRadio t={t} light={{ side: 1, rim: RIM_WARM }} radio={<Radio t={t} />} />
          </g>
          <Bushes y={1660} t={t} seed={5} light="rgba(245,158,11,0.5)" />
        </g>
      </Svg>
      <ForegroundLeaves t={t} />
    </>);
  }
  if (shot === 1) {
    const k = (t - 1.2) / 1.2, zoom = 1.06 - 0.06 * io(k);
    return (<>
      <Svg>
        <g transform={`translate(540 1000) scale(${zoom}) translate(-540 -1000)`}>
          <DetailedIslandPeninsula t={t} boat={boat} pitRing={pitRing} />
        </g>
        <XMark x={190} y={340} s={80} k={seg(t, 1.25, 1.42)} />
        <Label x={190} y={450} text="ЕДА" size={54} color={C.white} o={clamp((t - 1.3) * 6)} />
        <XMark x={890} y={340} s={80} k={seg(t, 1.75, 1.92)} />
        <Label x={890} y={450} text="ВОДА" size={54} color={C.white} o={clamp((t - 1.8) * 6)} />
      </Svg>
    </>);
  }
  const k = t - 2.4, push = 1 + 0.06 * clamp(k / 2.65);
  const days = Math.min(7, Math.floor(seg(t, 2.42, 3.0, 0, 7.99)));
  const tallyO = 1 - seg(t, 3.5, 3.8);
  const pov = seg(t, 2.4, 5.05);
  return (<>
    <Svg>
      <g transform={`translate(540 1000) scale(${push}) translate(-540 -1000)`}>
        <DeepRainforestBg y1={1250} t={t} seed={41} warmX={0} />
        <ForestFloorCamp y0={1190} warmX={130} seed={2} />
        {pitRing(130, 1496, 84, "c")}
        <Fire x={130} y={1490} t={t} s={0.62} />
        <MaxCharacter t={t} x={540} y={1960} s={1.2} detail legsFront={false} light={CANOPY_LIGHT}
          armL={{ e: [-262, -300], h: [-254, 60], hand: "flat", rot: -6 }} armR={{ e: [262, -300], h: [254, 60], hand: "flat", rot: 6 }}
          legL={{ k: [-100, 300], a: [-100, 600] }} legR={{ k: [100, 300], a: [100, 600] }}
          head={{ t, turn: 0.3, look: [0.7, -0.12], lid: 0.08, squint: 0, brow: seg(t, 3.9, 4.5, 0.3, 0.7) }} />
        <FireGlow x={150} y={1400} r={900} t={t} o={0.34} id="c" />
      </g>
      {/* кадр от первого лица: катер уходит всё дальше */}
      <g>
        <rect x={642} y={320} width={376} height={256} rx={16} fill="#07090B" />
        <svg x={650} y={328} width={360} height={240} viewBox="0 640 1080 720" preserveAspectRatio="xMidYMid slice">
          <Sky /><circle cx={820} cy={860} r={46} fill="#E6A45A" opacity={0.9} />
          <Sea t={t} y={880} sunX={820} bottom={1400} />
          <Boat x={420 + pov * 260} y={1180 - pov * 270} s={1.1 - 0.95 * pov} t={t} />
          <path d={"M0 1300 " + Array.from({ length: 23 }, (_, i) => `L${(i + 1) * 50} ${(1300 + 10 * Math.sin(t * 2.6 + i)).toFixed(1)}`).join(" ") + " L1080 1400 L0 1400 Z"} fill="#9C845A" />
        </svg>
        <rect x={650} y={328} width={360} height={240} rx={10} fill="none" stroke={C.white} strokeWidth={4} />
        <circle cx={676} cy={354} r={8} fill={C.red} opacity={Math.floor(t * 2) % 2 ? 1 : 0.3} />
        <text x={692} y={363} fontFamily={FONT} fontWeight={800} fontSize={26} fill={C.white}>POV</text>
      </g>
      <g opacity={tallyO}>
        {Array.from({ length: days }, (_, i) => i < 4 || i > 4
          ? <path key={i} d={`M${70 + (i > 4 ? i - 1 : i) * 30 + (i > 4 ? 36 : 0)} 390 l${(i % 2) * 6} 100`} stroke={C.white} strokeWidth={10} strokeLinecap="round" />
          : <path key={i} d="M58 462 L176 414" stroke={C.white} strokeWidth={10} strokeLinecap="round" />)}
        <Label x={160} y={560} text="7 ДНЕЙ" size={50} color={C.red} o={clamp((t - 2.6) * 5)} />
      </g>
      <Money k={seg(t, 3.55, 3.9)} y={684} />
    </Svg>
  </>);
};
/** Двухзвенная IK: локоть по длинам сегментов, наружу (+x). Сгиб не больше 115° при |a−c| ≥ 1.07·L. */
const ik = (a: [number, number], c: [number, number], L = 250): [number, number] => {
  const dx = c[0] - a[0], dy = c[1] - a[1], d = Math.min(Math.hypot(dx, dy), 2 * L - 1), mx = a[0] + dx / 2, my = a[1] + dy / 2;
  const h = Math.sqrt(Math.max(0, L * L - (d / 2) * (d / 2))), n = Math.hypot(dx, dy) || 1;
  const p1: [number, number] = [mx + (dy / n) * h, my - (dx / n) * h], p2: [number, number] = [mx - (dy / n) * h, my + (dx / n) * h];
  return p1[0] > p2[0] ? p1 : p2;
};
const DAY_SHADE = { side: 1 as const, top: true, rim: null };
/** Дневные лучи сквозь кроны и жар. */
const SunShafts: React.FC<{ t: number; o?: number }> = ({ t, o = 1 }) => (
  <g style={{ mixBlendMode: "screen" }} opacity={o}>
    <path d="M760 -40 L860 -40 L560 1500 L380 1500 Z M940 -40 L990 -40 L820 1300 L720 1300 Z M560 -40 L590 -40 L300 1200 L240 1200 Z" fill="#F4E2B0" opacity={0.09 + 0.02 * Math.sin(t * 1.3)} />
    {Array.from({ length: 14 }, (_, i) => { const ph = (t * 0.15 + rnd(i + 900)) % 1; return <circle key={i} cx={420 + rnd(i + 901) * 500 + Math.sin(t + i) * 12} cy={200 + ph * 1100} r={2 + rnd(i + 902) * 2} fill="#F4E2B0" opacity={0.5 * (1 - ph)} />; })}
  </g>
);
/** Размытый лесной фон для крупных планов. */
const BlurForest: React.FC<{ t: number; seed: number; px?: number }> = ({ t, seed, px = 7 }) => (
  <div style={{ position: "absolute", inset: 0, filter: `blur(${px}px)`, transform: "scale(1.06)" }}>
    <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
      <DeepRainforestBg y1={1500} t={t} seed={seed} warmX={-400} />
      <ForestFloorCamp y0={1420} warmX={-400} seed={seed} />
      <SunShafts t={t} />
    </svg>
  </div>
);
// 2. ДЕНЬ 2: в тени у джунглей → губы трескаются → подносит бутылку → горлышко у губ (финальный кадр замораживается в бите 3)
export const S2: React.FC<SP & { frozen?: number; shut?: boolean }> = ({ t, frozen, shut }) => {
  const tt = frozen ?? t;
  const shot = tt < 1.1 ? 0 : tt < 2.2 ? 1 : tt < 3.3 ? 2 : 3;
  if (shot === 0) {
    const push = 1 + 0.04 * clamp(tt / 1.1);
    return (<>
      <Svg>
        <g transform={`translate(540 1100) scale(${push}) translate(-540 -1100)`}>
          <DeepRainforestBg y1={1240} t={tt} seed={51} warmX={-400} />
          <ForestFloorCamp y0={1180} warmX={-400} seed={5} />
          {/* потухший костёр: угли, пепел, дымок */}
          {Array.from({ length: 10 }, (_, i) => <ellipse key={i} cx={250 + Math.cos((i / 10) * Math.PI * 2) * 70} cy={1300 + Math.sin((i / 10) * Math.PI * 2) * 18} rx={14} ry={9} fill={i % 2 ? "#4A4844" : "#3A3834"} />)}
          <ellipse cx={250} cy={1300} rx={56} ry={14} fill="#2A2724" />
          {[-30, 0, 26].map((x, i) => <path key={i} d={`M${220 + x} 1300 L${280 + x} 1290`} stroke="#1A1612" strokeWidth={9} strokeLinecap="round" />)}
          <path d={`M250 1290 C${236 + Math.sin(tt * 2) * 10} 1220 ${266 + Math.sin(tt * 2.4) * 12} 1160 ${246 + Math.sin(tt * 1.7) * 14} 1080`} fill="none" stroke="rgba(200,200,190,0.18)" strokeWidth={16} strokeLinecap="round" />
          {/* бутылка с мочой на земле — «ружьё» */}
          <g transform="translate(790 1290) rotate(-8) scale(0.55)"><Bottle t={tt} /></g>
          <ellipse cx={790} cy={1366} rx={40} ry={8} fill="#080B09" opacity={0.6} />
          <MaxCharacter t={tt} x={540} y={1330} s={0.55} light={DAY_SHADE}
            armL={{ e: [-260, -320], h: [-250, -110], hand: "flat", rot: -20 }} armR={{ e: [260, -310], h: [230, -110], hand: "flat", rot: 20 }}
            legL={{ k: [-300, 10], a: [70, 50] }} legR={{ k: [300, 10], a: [-60, 70] }}
            head={{ t: tt, lid: 0.12, squint: 0.1, tired: 0.5, sweat: 0.7, cracked: true, look: [0.55, 0.35], brow: 0.5 }} />
          <ellipse cx={540} cy={1342} rx={240} ry={22} fill="#080B09" opacity={0.45} />
          <SunShafts t={tt} />
        </g>
      </Svg>
    </>);
  }
  if (shot === 1) {
    const k = (tt - 1.1) / 1.1, push = 1 + 0.06 * io(k);
    return (<>
      <BlurForest t={tt} seed={53} />
      <Svg>
        <g transform={`translate(540 860) scale(${push}) translate(-540 -860)`}>
          <g transform="translate(540 640) scale(3.4)">
            <MaxBust head={{ t: tt, cracked: true, lid: 0.14, squint: 0.15, tired: 0.6, sweat: 0.95, look: [0.1, 0.4], brow: 0.6, mouthOpen: 0, gaunt: 0.6, lipTremble: 0.5 }} light={DAY_SHADE} />
          </g>
        </g>
      </Svg>
    </>);
  }
  if (shot === 2) {
    // предплечье идёт из-за нижнего края на камеру (локоть за кадром), кисть с бутылкой поднимается к груди
    const k = io(clamp((tt - 2.2) / 1.1)), push = 1 + 0.05 * k;
    const W: [number, number] = [720 - 30 * k, 1760 - 260 * k];
    return (<>
      <Svg>
        <g transform={`translate(540 1000) scale(${push}) translate(-540 -1000)`}>
          <DeepRainforestBg y1={1250} t={tt} seed={57} warmX={-400} />
          <ForestFloorCamp y0={1190} warmX={-400} seed={7} />
          <SunShafts t={tt} o={0.8} />
          <MaxCharacter t={tt} x={540} y={1960} s={1.2} detail legsFront={false} light={DAY_SHADE}
            armL={{ e: [-262, -300], h: [-254, 60], hand: "flat", rot: -6 }}
            armR={{ e: [272, 200], h: [272, 500], hand: "flat" }}
            legL={{ k: [-100, 300], a: [-100, 600] }} legR={{ k: [100, 300], a: [100, 600] }}
            head={{ t: tt, cracked: true, sweat: 0.7, lid: 0.12, squint: 0, look: [0.15, 0.7], brow: 0.75, tired: 0.4 }} />
          <ForeArm W={W} rot={-14 - 6 * k} S={1.6} t={tt} />
        </g>
      </Svg>
    </>);
  }
  // shot 3: ECU — губы, горлышко и кисть; горлышко идёт к губам снизу (глаза открыты, смотрят на бутылку)
  const p = seg(tt, 3.22, 3.95);
  const push = 1 + 0.04 * clamp((tt - 3.3) / 1.1);
  const th = 40 * p, r = (-th * Math.PI) / 180, S = 3.2, K2 = 1.15, HS = 5.5;
  const capL: [number, number] = [-40, -66 - 0.7 * K2 * 150];
  const cap: [number, number] = [548, 1065 + 560 * (1 - p)];
  const W: [number, number] = [cap[0] - S * (capL[0] * Math.cos(r) - capL[1] * Math.sin(r)), cap[1] - S * (capL[0] * Math.sin(r) + capL[1] * Math.cos(r))];
  return (
    <>
      <BlurForest t={tt} seed={59} px={10} />
      <Svg>
        <g transform={`translate(540 1060) scale(${push}) translate(-540 -1060)`}>
          <g transform={`translate(${540 - 3 * HS} ${1060 - 94 * HS}) scale(${HS})`}>
            <MaxBust head={{ t: tt, cracked: true, lid: shut ? 1 : 0.12, squint: 0.05, tired: 0.6, veins: 0.35, sweat: 0.8, look: [-0.05, 0.85], brow: 0.8, mouth: p > 0.9 ? "open" : "closed", lipTremble: 0.4 }} light={DAY_SHADE} />
          </g>
          <ForeArm W={W} rot={-th} S={S} t={tt} />
        </g>
      </Svg>
    </>
  );
};
/** Предплечье «на камеру»: прямой рукав из-за кадра + кисть-сэндвич (ладонь / бутылка / пальцы). */
const ForeArm: React.FC<{ W: [number, number]; rot: number; S: number; t: number; item?: React.ReactNode }> = ({ W, rot, S, t, item }) => (
  <g transform={`translate(${W[0]} ${W[1]}) rotate(${rot}) scale(${S})`}>
    <path d="M-46 -6 L-58 900 L58 900 L40 -6 Z" fill={MAX.jacket} {...K} />
    <path d="M8 -6 L12 900" stroke="rgba(0,0,0,0.22)" strokeWidth={30} />
    <path d="M-46 -6 L-58 900 L58 900 L40 -6 Z" fill="#0B0D10" opacity={0.3} />
    <path d="M-30 120 C-10 128 14 128 30 118 M-34 260 C-12 270 16 270 36 258" fill="none" stroke="rgba(0,0,0,0.3)" strokeWidth={4} strokeLinecap="round" />
    <path d="M-48 -8 L42 -8 L44 22 L-50 22 Z" fill={MAX.jacketDk} {...KS} />
    <RadioHand t={t} dark={0.3} radio={item ?? <g transform="scale(1.15)"><Bottle t={t} /></g>} />
  </g>
);
// 3. СТОП: (1) стоп-кадр губ с бутылкой + штамп; (2) крупно: Макс отводит бутылку, на неё ложится красный ❌
export const S3: React.FC<SP> = ({ t }) => {
  if (t < 1.0) {
    const z = 1 + 0.05 * io(t / 0.25);
    const st = io((t - 0.08) / 0.25);
    return (
      <>
        <div style={{ position: "absolute", inset: 0, transform: `scale(${z})`, transformOrigin: "50% 42%", filter: "grayscale(0.6) contrast(1.1)" }}>
          <S2 t={4.3} k={1} len={4.43} frozen={4.3} shut />
        </div>
        <Svg grit={false}>
          <g transform={`translate(470 1215) rotate(-7) scale(${1.4 - 0.6 * st})`} opacity={clamp(st * 3)}>
            <rect x={-250} y={-86} width={500} height={172} rx={14} fill="rgba(20,10,10,0.35)" stroke={INKC} strokeWidth={22} />
            <rect x={-250} y={-86} width={500} height={172} rx={14} fill="none" stroke={C.red} strokeWidth={13} />
            <text x={0} y={46} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={136} fill={C.red} stroke={INKC} strokeWidth={6} paintOrder="stroke" letterSpacing={-1}>{tr("СТОП")}</text>
          </g>
        </Svg>
      </>
    );
  }
  const k = io(clamp((t - 1.0) / 0.45)), x = seg(t, 1.3, 1.6), HS = 4.2;
  const rot = -20 + 38 * k, S = 3.0, r = (rot * Math.PI) / 180;
  const W: [number, number] = [740 + 170 * k, 1380 + 260 * k];
  const bc: [number, number] = [W[0] + S * (-40 * Math.cos(r) + 110 * Math.sin(r)), W[1] + S * (-40 * Math.sin(r) - 110 * Math.cos(r))];
  return (
    <>
      <BlurForest t={t + 4.3} seed={59} px={10} />
      <Svg>
        <g transform={`translate(540 ${880 - 4 * k}) scale(${1 + 0.03 * k}) translate(-540 -880)`}>
          <g transform={`translate(${540 - 3 * HS} ${880 - 94 * HS}) scale(${HS})`}>
            <MaxBust head={{ t: t + 4.3, cracked: true, lid: 0, squint: 0, noBlink: true, tired: 0.4, veins: 0.5, sweat: 0.9, look: [0.35, 0.55], brow: -0.9, mouth: "gasp", lipTremble: 0.7, gaunt: 0.5 }} light={DAY_SHADE} />
          </g>
          <ForeArm W={W} rot={rot} S={S} t={t + 4.3} />
        </g>
        <XMark x={bc[0] - 30} y={bc[1]} s={190} k={x} />
      </Svg>
      {/* красная виньетка шока */}
      <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: 0.4 + 0.5 * k, background: "radial-gradient(ellipse 78% 62% at 50% 44%, rgba(0,0,0,0) 62%, rgba(150,12,12,0.45) 84%, rgba(90,0,0,0.9) 100%)" }} />
    </>
  );
};
// 4. СОЛЬ + МОЧЕВИНА = ОТКАЗ — 9 картинок по секунде: бутылка на просвет → справочник (почка, выноски, глоток, осмос, клетка, шкала, отказ) → Макс держится за бок
const Crystal: React.FC<{ x: number; y: number; r: number; s?: number; o?: number }> = ({ x, y, r, s = 1, o = 1 }) => (
  <path d="M0 -9 L8 -2 L5 9 L-6 8 L-9 -1 Z" transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`} fill="#F4EFE6" stroke={INKC} strokeWidth={1.6} opacity={o} />
);
const BODY = "M540 330 C600 330 640 375 640 440 C640 505 605 545 575 555 L575 600 C700 610 790 640 820 700 L860 1000 L780 1010 L760 760 L750 1250 L330 1250 L320 760 L300 1010 L220 1000 L260 700 C290 640 380 610 505 600 L505 555 C475 545 440 505 440 440 C440 375 480 330 540 330 Z";
const STOM = "M560 820 C640 800 700 850 690 920 C680 990 600 1010 560 980 C520 950 540 900 520 880 C505 865 530 830 560 820 Z";
const BEAN = "M-10 -40 C25 -48 46 -20 44 6 C42 34 18 48 -4 44 C-20 40 -24 26 -16 14 C-10 4 -26 -4 -26 -16 C-26 -30 -20 -38 -10 -40 Z";
const Paper: React.FC<{ f: number; children: React.ReactNode }> = ({ f, children }) => (
  <Svg grit={false}><g transform={`translate(540 860) scale(${1 + 0.035 * f}) translate(-540 -860)`}>{children}</g></Svg>
);
export const S4: React.FC<SP> = ({ t }) => {
  const shot = Math.min(8, Math.floor(t)), f = clamp(t - shot);
  if (shot === 0) {
    return (<>
      <BlurForest t={t + 5} seed={61} px={12} />
      <Svg>
        <g transform={`translate(540 860) scale(${1 + 0.05 * f}) translate(-540 -860)`}>
          {/* контровой свет сквозь бутылку */}
          <defs><radialGradient id="b4halo"><stop offset="0" stopColor="#F4D27A" stopOpacity={0.35} /><stop offset="1" stopColor="#F4D27A" stopOpacity={0} /></radialGradient></defs>
          <ellipse cx={540} cy={860} rx={420} ry={600} fill="url(#b4halo)" style={{ mixBlendMode: "screen" }} />
          <g transform="translate(540 880) rotate(-6) scale(3)"><Bottle t={t} /></g>
          <g transform="translate(540 880) rotate(-6)">
            {Array.from({ length: 16 }, (_, i) => <Crystal key={i} x={-70 + rnd(i + 300) * 140} y={-40 + ((rnd(i + 301) * 380 + t * 40 * (0.5 + rnd(i + 302))) % 380)} r={rnd(i + 303) * 360 + t * 40} s={0.8 + rnd(i + 304)} o={0.85} />)}
          </g>
          <ellipse cx={540} cy={1330} rx={140} ry={16} fill="#050706" opacity={0.6} />
        </g>
        <Callout x={600} y={1000} tx={760} ty={560} text="СОЛЬ" color={C.red} p={seg(t, 0.25, 0.7)} size={40} />
        <Callout x={600} y={1180} tx={700} ty={1260} text="МОЧЕВИНА" p={seg(t, 0.45, 0.9)} size={34} color="#F4EFE6" />
      </Svg>
    </>);
  }
  if (shot === 1) {
    const d = seg(t, 1.0, 1.8);
    return (
      <Paper f={f}>
        <Label x={540} y={370} text="полевой справочник · почка в разрезе" size={30} o={0.6} />
        <path d="M150 395 L930 395" stroke={INKC} strokeWidth={2} opacity={0.4} />
        <g transform="translate(600 820) scale(1.7)"><KidneySection p={d} /></g>
        <Ruler x={600} y={1280} len={300} label="≈ 12 СМ" />
        <Callout x={760} y={700} tx={850} ty={500} text="КОРА" p={seg(t, 1.35, 1.8)} size={28} />
        <Callout x={390} y={1020} tx={330} ty={1150} text="МОЧЕТОЧНИК" p={seg(t, 1.5, 1.95)} size={26} />
      </Paper>
    );
  }
  if (shot === 2) {
    return (
      <Paper f={f}>
        <Label x={540} y={370} text="что почка выводит с мочой" size={30} o={0.6} />
        <g transform="translate(640 800) scale(1.45)">
          <KidneySection p={1} />
          {Array.from({ length: 9 }, (_, i) => { const pr = (f * 1.3 + i / 9) % 1; return <Crystal key={i} x={-50 - pr * 80 + (i % 2) * 10} y={20 + pr * 220} r={i * 40 + t * 90} s={1.1} o={pr < 0.95 ? 1 : 0} />; })}
        </g>
        <Callout x={540} y={890} tx={380} ty={520} text="NaCl (СОЛЬ)" p={seg(t, 2.1, 2.5)} color={C.red} size={36} />
        <Callout x={500} y={1000} tx={380} ty={1170} text="МОЧЕВИНА" p={seg(t, 2.35, 2.75)} size={36} />
        <Stamp x={660} y={1260} text="КОНЦЕНТРАТ" k={seg(t, 2.55, 2.8)} size={34} rot={-5} />
      </Paper>
    );
  }
  if (shot === 3) {
    const pr = seg(t, 3.05, 3.85);
    return (
      <Paper f={f}>
        <path d={BODY} fill="#EDE5D6" stroke={INKC} strokeWidth={4} strokeLinejoin="round" />
        <Hatch d={BODY} step={14} angle={35} o={0.12} box={[200, 320, 680, 940]} />
        <path d="M540 505 L540 600 C540 700 545 760 560 820" fill="none" stroke={INKC} strokeWidth={14} strokeLinecap="round" opacity={0.25} />
        <Draw d="M540 505 L540 600 C540 700 545 760 560 820" p={pr} w={9} c="#D9B23A" len={330} />
        <path d={STOM} fill="#D9B23A" opacity={0.15 + 0.7 * seg(t, 3.5, 3.95)} stroke={INKC} strokeWidth={3} />
        {[[470, 1080], [610, 1080]].map(([x, y], i) => <g key={i} transform={`translate(${x} ${y}) scale(${i ? -1 : 1} 1)`}><path d={BEAN} fill="#A85A48" stroke={INKC} strokeWidth={3} /></g>)}
        <Draw d="M590 990 C600 1020 600 1040 605 1050" p={seg(t, 3.6, 3.95)} w={5} c={C.red} len={80} />
        <Draw d="M540 990 C510 1020 490 1035 482 1048" p={seg(t, 3.6, 3.95)} w={5} c={C.red} len={80} />
        {/* бутылка-иконка и стрелка в рот */}
        <g transform="translate(250 470) rotate(-35) scale(0.55)"><Bottle t={t} /></g>
        <Draw d="M300 400 C360 360 430 380 500 470" p={seg(t, 3.0, 3.4)} w={6} c={C.red} len={260} />
        <path d="M500 470 l-22 -6 l10 -18" fill="none" stroke={C.red} strokeWidth={6} strokeLinecap="round" opacity={seg(t, 3.3, 3.45)} />
        <Label x={540} y={1200} text="соль снова в крови" size={30} color={C.red} o={seg(t, 3.5, 3.9)} />
      </Paper>
    );
  }
  if (shot === 4 || shot === 5) {
    const k = shot === 4 ? 0.3 * f : 0.3 + 0.7 * io(seg(t, 5.0, 5.7));
    return (
      <Paper f={f}>
        <Label x={540} y={370} text={shot === 4 ? "клетка · осмос" : "клетка без воды"} size={30} o={0.6} />
        <g transform="translate(540 820) scale(4)"><Cell k={k} /></g>
        {/* соль снаружи клетки */}
        {Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * Math.PI * 2 + 0.2; return <Crystal key={i} x={540 + Math.cos(a) * 330} y={820 + Math.sin(a) * 300} r={i * 30} s={1.6} />; })}
        {/* вода уходит наружу */}
        {Array.from({ length: 10 }, (_, i) => { const a = (i / 10) * Math.PI * 2, pr = (f * 0.9 + i * 0.13) % 1; const r0 = 200 * (1 - 0.35 * k); return <Drop key={i} x={540 + Math.cos(a) * (r0 + 170 * pr)} y={820 + Math.sin(a) * (r0 + 160 * pr)} s={1.5} o={shot === 4 || f < 0.6 ? 1 - pr * 0.6 : 0} />; })}
        {shot === 4 && [0, 1, 2, 3].map((i) => { const a = (i / 4) * Math.PI * 2 + 0.78; return <Draw key={i} d={`M${540 + Math.cos(a) * 170} ${820 + Math.sin(a) * 160} L${540 + Math.cos(a) * 290} ${820 + Math.sin(a) * 270}`} p={seg(t, 4.1 + i * 0.1, 4.5 + i * 0.1)} w={6} c={C.blue} len={160} />; })}
        {shot === 4 && <Callout x={700} y={600} tx={820} ty={470} text="ОСМОС" p={seg(t, 4.3, 4.7)} color={C.blue} size={34} />}
        {shot === 5 && <Hatch d="M-170 0 C-170 -160 170 -160 170 0 C170 160 -170 160 -170 0 Z" step={12} angle={-35} o={0.25 * k} box={[370, 650, 340, 340]} />}
        {shot === 5 && <Stamp x={540} y={1230} text="КЛЕТКА ВЫСОХЛА" k={seg(t, 5.55, 5.85)} size={38} />}
        <Ruler x={150} y={1150} len={220} label="10 МКМ" />
      </Paper>
    );
  }
  if (shot === 6) {
    const k = io(seg(t, 6.05, 6.9));
    const marks = [["2%", "ЖАЖДА"], ["5%", "СЛАБОСТЬ"], ["10%", "СУДОРОГИ"], ["15%", "ОТКАЗ"]];
    return (
      <Paper f={f}>
        <Label x={540} y={400} text="потеря воды от массы тела" size={30} o={0.6} />
        <g transform="translate(150 760)">
          <rect x={0} y={-30} width={780} height={60} rx={30} fill="#F4EFE6" stroke={INKC} strokeWidth={4} />
          <rect x={6} y={-24} width={768 * k} height={48} rx={24} fill={k > 0.7 ? C.red : C.amber} />
          <Hatch d={`M6 -24 L${6 + 768 * k} -24 L${6 + 768 * k} 24 L6 24 Z`} step={10} angle={40} o={0.25} box={[0, -30, 780, 60]} />
          {marks.map(([pc, lb], i) => { const x = 120 + i * 200, on = k * 780 > x; return (
            <g key={pc}>
              <path d={`M${x} -44 L${x} 44`} stroke={INKC} strokeWidth={3} />
              <Label x={x} y={-60} text={pc} size={34} />
              <Label x={x} y={110} text={lb} size={26} color={i === 3 ? C.red : INKC} o={on ? 1 : 0.3} />
              {on && (i === 3 ? <XMark x={x} y={190} s={60} k={seg(t, 6.75, 6.95)} /> : <Drop x={x} y={185} s={1.4} />)}
            </g>); })}
        </g>
        <Ruler x={150} y={1150} len={780} label="ДНИ БЕЗ ВОДЫ: 1 → 3" />
      </Paper>
    );
  }
  if (shot === 7) {
    const dd = io(seg(t, 7.05, 7.6));
    return (
      <Paper f={f}>
        <Label x={540} y={370} text="почки не справляются" size={30} o={0.6} />
        <g transform="translate(600 800) scale(1.7)">
          <KidneySection p={1} dead={dd} />
          <Draw d="M40 -150 L20 -90 L48 -40 L18 20 L40 70" p={seg(t, 7.3, 7.7)} w={4} c={C.red} len={260} />
          <Draw d="M120 -60 L90 -20 L110 30" p={seg(t, 7.4, 7.8)} w={4} c={C.red} len={120} />
        </g>
        <Callout x={440} y={760} tx={360} ty={540} text="ЯД В КРОВИ" p={seg(t, 7.3, 7.7)} color={C.red} size={34} />
        <Stamp x={560} y={1230} text="ОТКАЗ ПОЧЕК" k={seg(t, 7.55, 7.85)} size={44} />
      </Paper>
    );
  }
  // shot 8: Макс по пояс держится за бок, красная виньетка
  const k = io(seg(t, 8.0, 8.35));
  return (<>
    <Svg>
      <g transform={`translate(540 1000) scale(${1 + 0.04 * f}) translate(-540 -1000)`}>
        <DeepRainforestBg y1={1250} t={t} seed={67} warmX={-400} />
        <ForestFloorCamp y0={1190} warmX={-400} seed={9} />
        <SunShafts t={t} o={0.5} />
        <MaxCharacter t={t} x={540} y={1880} s={1.2} detail legsFront={false} light={DAY_SHADE}
          armL={{ e: [-262, -300], h: [-254, 60], hand: "flat", rot: -6 }}
          armR={{ e: [336, -330], h: [176 - 10 * k, -226], hand: "flat", rot: 8 }}
          legL={{ k: [-100, 300], a: [-100, 600] }} legR={{ k: [100, 300], a: [100, 600] }}
          head={{ t, cracked: true, sweat: 0.9, lid: 0.22, squint: 0.35, look: [0.2, 0.5], brow: 0.95, mouth: "closed", lipTremble: 0.8, gaunt: 0.6, tired: 0.6, veins: 0.5 }} />
        {/* красное «пульсирующее» пятно боли у почки */}
        <ellipse cx={540 + 190 * 1.2} cy={1880 - 220 * 1.2} rx={150} ry={120} fill={C.red} opacity={(0.25 + 0.15 * Math.sin(t * 9)) * k} style={{ mixBlendMode: "screen" }} />
      </g>
    </Svg>
    <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: 0.4 + 0.5 * k, background: "radial-gradient(ellipse 78% 62% at 50% 44%, rgba(0,0,0,0) 62%, rgba(150,12,12,0.45) 84%, rgba(90,0,0,0.9) 100%)" }} />
  </>);
};
// ===== общие детали битов 5–7 =====
const Seaweed: React.FC<{ s?: number; seed?: number }> = ({ s = 1, seed = 0 }) => (
  <g transform={`scale(${s})`}>
    {Array.from({ length: 6 }, (_, i) => { const a = (i - 2.5) * 16 + rnd(seed + i) * 10; return <path key={i} d={`M0 0 C${-14 + a * 0.4} -30 ${18 + a * 0.6} -60 ${a * 1.4} -96`} transform={`rotate(${a * 0.6})`} fill="none" stroke={i % 2 ? "#4B6A2C" : "#33501F"} strokeWidth={14 - i} strokeLinecap="round" />; })}
    <ellipse cx={0} cy={4} rx={38} ry={16} fill="#2C4219" stroke={INKC} strokeWidth={2.5} />
    {[-20, 4, 22].map((x, i) => <circle key={i} cx={x} cy={-4 - i * 3} r={5} fill="#6E8A3A" />)}
  </g>
);
const Mug: React.FC<{ fill?: number }> = ({ fill = 0.8 }) => {
  const wy = 90 - 160 * fill;
  return (
    <g>
      <path d="M58 -40 C110 -40 110 50 58 50" fill="none" stroke="#5E646B" strokeWidth={14} />
      <path d="M-62 -80 L62 -80 L56 90 C56 98 -56 98 -56 90 Z" fill="#8C939B" {...K} />
      <ellipse cx={0} cy={-80} rx={62} ry={16} fill="#5E646B" {...K} />
      <ellipse cx={0} cy={-80 + 6 * fill} rx={56} ry={12} fill="#7FB3D9" />
      <path d="M-30 -84 C-10 -90 14 -90 30 -84" fill="none" stroke="#E6F4FC" strokeWidth={4} strokeLinecap="round" />
      <path d="M-40 -60 L-40 70" stroke="rgba(255,255,255,0.45)" strokeWidth={8} strokeLinecap="round" />
      {[0, 1, 2].map((i) => <path key={i} d={`M-56 ${-50 + i * 50} C-20 ${-44 + i * 50} 20 ${-44 + i * 50} 56 ${-50 + i * 50}`} fill="none" stroke="rgba(26,24,23,0.25)" strokeWidth={3} />)}
    </g>
  );
};
const Flames: React.FC<{ x0: number; x1: number; y: number; h: number; t: number; o?: number }> = ({ x0, x1, y, h, t, o = 1 }) => (
  <g opacity={o} style={{ mixBlendMode: "screen" }}>
    {Array.from({ length: 12 }, (_, i) => { const x = x0 + ((i + 0.5) / 12) * (x1 - x0), hh = h * (0.6 + 0.4 * rnd(i + 50)) * (0.85 + 0.15 * Math.sin(t * 9 + i * 2)), w = (x1 - x0) / 9, sw = 10 * Math.sin(t * 7 + i);
      return <g key={i}>
        <path d={`M${x - w} ${y} C${x - w} ${y - hh * 0.45} ${x - w * 0.2 + sw} ${y - hh * 0.7} ${x + sw} ${y - hh} C${x + w * 0.3 + sw} ${y - hh * 0.6} ${x + w} ${y - hh * 0.4} ${x + w} ${y} Z`} fill="#E2622A" opacity={0.85} />
        <path d={`M${x - w * 0.5} ${y} C${x - w * 0.5} ${y - hh * 0.3} ${x + sw * 0.6} ${y - hh * 0.5} ${x + sw * 0.6} ${y - hh * 0.62} C${x + w * 0.4} ${y - hh * 0.35} ${x + w * 0.5} ${y - hh * 0.2} ${x + w * 0.5} ${y} Z`} fill="#F5C04B" />
      </g>; })}
  </g>
);
const Embers: React.FC<{ t: number; x: number; y: number; w: number; n?: number }> = ({ t, x, y, w, n = 30 }) => (
  <g>{Array.from({ length: n }, (_, i) => { const ph = (t * (0.4 + rnd(i + 70) * 0.5) + rnd(i + 71)) % 1; return <circle key={i} cx={x + (rnd(i + 72) - 0.5) * w + Math.sin(t * 2 + i) * 20} cy={y - ph * 700} r={2 + rnd(i + 73) * 3} fill={i % 3 ? "#F59E0B" : "#EF4444"} opacity={1 - ph} />; })}</g>
);
const Vignette: React.FC<{ o: number; c?: string; inner?: number }> = ({ o, c = "0,0,0", inner = 55 }) => (
  <div style={{ position: "absolute", inset: 0, pointerEvents: "none", opacity: o, background: `radial-gradient(ellipse 75% 60% at 50% 45%, rgba(${c},0) ${inner}%, rgba(${c},0.75) 85%, rgba(${c},0.98) 100%)` }} />
);
/** Лист полевого справочника, лежащий в темноте. */
const PaperCard: React.FC<{ children: React.ReactNode; rot?: number }> = ({ children, rot = -2 }) => (
  <g transform={`rotate(${rot} 540 840)`}>
    <rect x={130} y={350} width={840} height={980} rx={10} fill="#000" opacity={0.45} transform="translate(14 18)" />
    <rect x={130} y={350} width={840} height={980} rx={10} fill={C.paper} stroke={INKC} strokeWidth={3} />
    {Array.from({ length: 23 }, (_, i) => <path key={i} d={`M140 ${400 + i * 40} L960 ${400 + i * 40}`} stroke="#8FB3CC" strokeWidth={1.4} opacity={0.5} />)}
    <path d="M210 352 L210 1328" stroke={C.red} strokeWidth={2} opacity={0.5} />
    {children}
  </g>
);
const Log: React.FC<{ y: number }> = ({ y }) => (
  <g>
    <path d={`M-60 ${y} C300 ${y - 30} 780 ${y - 30} 1140 ${y} L1140 ${y + 380} C780 ${y + 410} 300 ${y + 410} -60 ${y + 380} Z`} fill="#3B2C1E" {...KL} />
    <Hatch d={`M-60 ${y} C300 ${y - 30} 780 ${y - 30} 1140 ${y} L1140 ${y + 380} C780 ${y + 410} 300 ${y + 410} -60 ${y + 380} Z`} step={14} angle={84} o={0.4} box={[-70, y - 40, 1220, 460]} />
    {Array.from({ length: 9 }, (_, i) => <ellipse key={i} cx={60 + i * 120 + rnd(i + 90) * 40} cy={y - 8 + rnd(i + 91) * 10} rx={50 + rnd(i) * 30} ry={14} fill="#3F5A2A" opacity={0.85} />)}
    {[[180, -10], [820, -6], [900, -12]].map(([x, d], i) => <g key={i} transform={`translate(${x} ${y + d})`}><path d="M-4 0 L-3 -26 L3 -26 L4 0 Z" fill="#D9CDB4" /><path d="M-22 -24 C-20 -44 20 -44 22 -24 Z" fill="#A85A48" stroke={INKC} strokeWidth={2} /></g>)}
  </g>
);
const DawnBeach: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <defs><linearGradient id="dwn" x1="0" y1="0" x2="0" y2="720"><stop offset="0" stopColor="#151C2A" /><stop offset="0.55" stopColor="#5A4458" /><stop offset="1" stopColor="#E0874A" /></linearGradient>
      <radialGradient id="dwns"><stop offset="0" stopColor="#FFD38A" stopOpacity={0.9} /><stop offset="1" stopColor="#FFB060" stopOpacity={0} /></radialGradient></defs>
    <rect x={0} y={0} width={1080} height={720} fill="url(#dwn)" />
    <circle cx={700} cy={720} r={260} fill="url(#dwns)" />
    <path d="M630 720 A70 70 0 0 1 770 720 Z" fill="#FFD38A" />
    <rect x={0} y={720} width={1080} height={200} fill="#2A3442" />
    {Array.from({ length: 12 }, (_, i) => <path key={i} d={`M${560 + Math.sin(t * 2 + i) * 30 + i * 6} ${732 + i * 15} l${120 - i * 6} 0`} stroke="#F2B36A" strokeWidth={3} opacity={0.7 - i * 0.05} />)}
    <Sand d="M0 900 L1080 900 L1080 1920 L0 1920 Z" id="dw" y0={900} y1={1920} n={300} seed={15} />
    <Foam y={905} t={t} o={0.6} />
    <rect x={0} y={900} width={1080} height={1020} fill="#3A2A40" opacity={0.25} />
  </g>
);

// 5. Солнечный дистиллятор: яма → водоросли → плёнка → разрез (2) → рассвет → кружка 200 мл
const Distiller: React.FC<{ t: number }> = ({ t }) => {
  const sun = seg(t, 0.2, 1.0), film = seg(t, 0.6, 1.6), cond = seg(t, 1.6, 3.4), vol = Math.round(seg(t, 2.2, 5.0, 0, 200));
  const filmD = "M150 760 C300 800 440 880 540 900 C640 880 780 800 930 760";
  return (
    <g>
      <g transform="translate(200 470)">
        <path d="M-50 0 C-50 -30 -30 -50 0 -50 C30 -50 50 -30 50 0 C50 30 30 50 0 50 C-30 50 -50 30 -50 0 Z" fill={C.amber} {...K} />
        {Array.from({ length: 8 }, (_, i) => { const a = (i / 8) * Math.PI * 2; return <Draw key={i} d={`M${Math.cos(a) * 64} ${Math.sin(a) * 64} L${Math.cos(a) * 92} ${Math.sin(a) * 92}`} p={sun} w={6} c={INKC} len={40} />; })}
      </g>
      {[0, 1, 2, 3].map((i) => <Draw key={i} d={`M${300 + i * 40} ${520 + i * 10} L${420 + i * 110} ${740}`} p={sun} w={4} c={C.amber} len={320} />)}
      <path d="M80 760 L1000 760 L1000 1230 L80 1230 Z" fill={C.sand} {...KL} />
      {Array.from({ length: 140 }, (_, i) => <circle key={i} cx={90 + rnd(i) * 900} cy={770 + rnd(i + 5) * 230} r={1.6} fill="rgba(26,24,23,0.45)" />)}
      <path d="M80 1020 L1000 1020" stroke={INKC} strokeWidth={2.5} strokeDasharray="10 8" />
      {Array.from({ length: 34 }, (_, i) => { const x = 100 + rnd(i + 40) * 880, y = 1040 + rnd(i + 41) * 170; return <path key={i} d={`M${x - 12} ${y} C${x - 12} ${y - 9} ${x + 12} ${y - 9} ${x + 12} ${y} C${x + 12} ${y + 8} ${x - 12} ${y + 8} ${x - 12} ${y} Z`} fill="#9A8A70" stroke={INKC} strokeWidth={1.8} />; })}
      <path d="M180 760 C220 880 300 1000 360 1060 L720 1060 C780 1000 860 880 900 760 Z" fill="#5E4A30" {...KL} />
      <Hatch d="M180 760 C220 880 300 1000 360 1060 L720 1060 C780 1000 860 880 900 760 Z" step={10} angle={45} o={0.3} box={[170, 750, 740, 320]} />
      {Array.from({ length: 7 }, (_, i) => <path key={i} d={`M${330 + i * 62} 1058 C${320 + i * 62} 1020 ${350 + i * 62} 1000 ${340 + i * 62} 960 C${360 + i * 62} 990 ${368 + i * 62} 1030 ${360 + i * 62} 1058 Z`} fill={C.olive} stroke={INKC} strokeWidth={2.5} />)}
      <path d="M490 960 L590 960 L582 1058 L498 1058 Z" fill="rgba(244,239,230,0.55)" {...K} />
      <path d={`M496 ${1056 - (vol / 200) * 90} L584 ${1056 - (vol / 200) * 90} L582 1056 L498 1056 Z`} fill="#6FA3D6" />
      <Draw d={filmD} p={film} w={7} c="rgba(220,235,245,0.95)" len={900} />
      <path d={filmD} fill="none" stroke={INKC} strokeWidth={2} opacity={film} />
      <g opacity={film}><path d="M505 868 C505 846 520 836 540 836 C560 836 575 846 575 868 C575 884 560 892 540 892 C520 892 505 884 505 868 Z" fill="#6A645A" {...K} /></g>
      {Array.from({ length: 12 }, (_, i) => { const u = (i + 0.5) / 12, x = 160 + u * 760, y = 760 + Math.sin(u * Math.PI) * 140 + 10; return <Drop key={i} x={x} y={y} s={0.6} o={cond > i / 12 ? 1 : 0} />; })}
      {[0, 1].map((i) => { const ph = ((t * 0.9 + i * 0.5) % 1); return <Drop key={i} x={540} y={lerp(910, 960, ph)} s={0.7} o={cond > 0.5 ? 1 : 0} />; })}
      <Callout x={300} y={812} tx={330} ty={640} text="ПЛЁНКА" p={seg(t, 1.0, 1.6)} size={26} />
      <Callout x={560} y={846} tx={700} ty={640} text="КАМЕНЬ-ГРУЗ" p={seg(t, 1.3, 1.9)} size={26} />
      <Callout x={420} y={1020} tx={330} ty={1150} text="ВОДОРОСЛИ" p={seg(t, 1.6, 2.2)} size={26} />
      <Callout x={760} y={812} tx={800} ty={940} text="КОНДЕНСАТ" p={seg(t, 2.0, 2.6)} size={26} color={C.blue} />
      <Ruler x={180} y={1270} len={720} label="0 ——— 90 СМ" />
    </g>
  );
};
const Stone: React.FC<{ x: number; y: number; w: number; h: number; light?: string }> = ({ x, y, w, h, light }) => (
  <g transform={`translate(${x} ${y})`}>
    <ellipse cx={4} cy={h * 0.35} rx={w * 0.55} ry={h * 0.3} fill="#000" opacity={0.35} />
    <path d={`M${-w / 2} 0 C${-w / 2} ${-h * 0.7} ${-w * 0.1} ${-h * 0.62} ${w * 0.1} ${-h * 0.6} C${w * 0.4} ${-h * 0.58} ${w / 2} ${-h * 0.3} ${w / 2} 0 C${w / 2} ${h * 0.35} ${-w / 2} ${h * 0.35} ${-w / 2} 0 Z`} fill="#6A645A" {...K} />
    <path d={`M${-w * 0.3} ${-h * 0.3} C${-w * 0.15} ${-h * 0.5} ${w * 0.15} ${-h * 0.5} ${w * 0.25} ${-h * 0.4}`} fill="none" stroke={light ?? "rgba(255,255,255,0.35)"} strokeWidth={5} strokeLinecap="round" />
  </g>
);
const Pit: React.FC<{ k: number; cx?: number; cy?: number }> = ({ k, cx = 540, cy = 1020 }) => (
  <g>
    <defs><radialGradient id="pitg"><stop offset="0" stopColor="#2E2215" /><stop offset="0.7" stopColor="#5A4529" /><stop offset="1" stopColor="#8A7048" /></radialGradient></defs>
    <ellipse cx={cx} cy={cy} rx={330 * k + 20} ry={150 * k + 10} fill="none" stroke="#C9AF80" strokeWidth={34 * k} opacity={0.9} />
    <ellipse cx={cx} cy={cy} rx={300 * k} ry={130 * k} fill="url(#pitg)" stroke={INKC} strokeWidth={3} />
    {Array.from({ length: 14 }, (_, i) => { const a = (i / 14) * Math.PI * 2; return <ellipse key={i} cx={cx + Math.cos(a) * (350 * k + 10)} cy={cy + Math.sin(a) * (165 * k + 6)} rx={22 * k + 2} ry={10 * k + 1} fill="#B89A6E" stroke="rgba(26,24,23,0.4)" strokeWidth={1.5} />; })}
  </g>
);
const BeachTop: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <defs><linearGradient id="btw" x1="0" y1="0" x2="0" y2="420"><stop offset="0" stopColor="#123040" /><stop offset="1" stopColor="#2F5F6E" /></linearGradient></defs>
    <rect x={0} y={0} width={1080} height={440} fill="url(#btw)" />
    {Array.from({ length: 8 }, (_, i) => <path key={i} d={`M${-40 + i * 150 + Math.sin(t + i) * 20} ${120 + i * 36} q60 -10 120 0`} fill="none" stroke="rgba(200,230,235,0.3)" strokeWidth={4} />)}
    <Sand d="M0 420 L1080 420 L1080 1920 L0 1920 Z" id="bt" y0={420} y1={1920} n={420} seed={21} />
    <path d="M0 420 L1080 420 L1080 520 C700 540 300 500 0 520 Z" fill="#6E5A41" opacity={0.8} />
    <Foam y={425} t={t} amp={8} o={0.75} />
    {[[180, 640], [900, 700], [820, 1500], [140, 1420]].map(([x, y], i) => <Shell key={i} x={x} y={y} s={1.4 + i * 0.15} rot={i * 50} />)}
    <rect x={0} y={0} width={1080} height={1920} fill="#0B0D10" opacity={0.18} />
  </g>
);
export const S5: React.FC<SP> = ({ t }) => {
  const shot = Math.min(6, Math.floor(t)), f = clamp(t - shot);
  const push = (cy: number, a = 0.04) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  if (shot <= 2) {
    const dig = shot === 0 ? 0.35 + 0.65 * io(f) : 1, w = shot === 2 ? io(clamp(f * 1.2)) : 0;
    const o = Math.sin(t * 9);
    return (<Svg>
      <g transform={push(1020)}>
        <BeachTop t={t} />
        <Pit k={dig} />
        {shot >= 1 && Array.from({ length: shot === 1 ? Math.floor(1 + f * 5) : 6 }, (_, i) => <g key={i} transform={`translate(${380 + i * 64} ${1040 + (i % 2) * 30})`}><Seaweed s={1.1} seed={i * 7} /></g>)}
        {shot === 2 && (<g>
          <defs><clipPath id="flmc"><rect x={170} y={800} width={760 * w} height={460} /></clipPath></defs>
          <g clipPath="url(#flmc)">
            <ellipse cx={540} cy={1030} rx={380} ry={190} fill="rgba(220,235,245,0.32)" stroke="rgba(240,248,252,0.9)" strokeWidth={4} />
            {[0, 1, 2, 3].map((i) => <path key={i} d={`M${240 + i * 150} ${900 + i * 12} C${300 + i * 150} ${980} ${260 + i * 150} ${1080} ${330 + i * 150} ${1160 - i * 10}`} fill="none" stroke="rgba(255,255,255,0.45)" strokeWidth={5} />)}
            <path d="M200 960 C400 900 700 900 880 980" fill="none" stroke="rgba(255,255,255,0.7)" strokeWidth={8} strokeLinecap="round" />
          </g>
          {w > 0.95 && <g><Stone x={540} y={1040} w={80} h={56} />{[[170, 1020], [910, 1030], [540, 845], [540, 1220]].map(([x, y], i) => <Stone key={i} x={x} y={y} w={100} h={64} />)}</g>}
          {/* рюкзак, из которого взята плёнка */}
          <g transform="translate(170 640) rotate(-12)">
            <path d="M-80 -90 C-80 -130 80 -130 80 -90 L90 100 C90 120 -90 120 -90 100 Z" fill="#3F4C3A" {...K} />
            <path d="M-60 -20 L60 -20 L64 70 L-64 70 Z" fill="#33402F" {...KS} />
            <path d="M-80 -90 C-40 -60 40 -60 80 -90" fill="none" stroke="#1A1817" strokeWidth={4} />
            <path d="M-20 -130 C-20 -160 20 -160 20 -130" fill="none" stroke="#2A2D30" strokeWidth={10} />
            <path d="M-84 -96 C-60 -40 60 -40 84 -96 C60 -128 -60 -128 -84 -96 Z" fill="#46553F" {...KS} />
            <path d="M-96 -70 C-130 -20 -130 60 -96 90 M96 -70 C130 -20 130 60 96 90" fill="none" stroke="#2A2D30" strokeWidth={12} strokeLinecap="round" />
            <path d="M-10 -50 L10 -50 L10 -20 L-10 -20 Z" fill="#8C939B" {...KS} />
          </g>
        </g>)}
        {shot === 0 && <>
          <ArmIn from={[120, 1990]} to={[380 + 26 * o, 1080 + 16 * Math.cos(t * 9)]} hand="flat" s={1.5} dark={0.25} />
          <ArmIn from={[960, 1990]} to={[700 - 26 * o, 1080 - 16 * Math.cos(t * 9)]} hand="flat" s={1.5} dark={0.25} />
          {Array.from({ length: 10 }, (_, i) => { const ph = (t * 1.6 + i * 0.1) % 1; return <circle key={i} cx={540 + (i % 2 ? 1 : -1) * (200 + ph * 260)} cy={1000 - Math.sin(ph * Math.PI) * 160} r={6 + rnd(i) * 6} fill="#B89A6E" stroke="rgba(26,24,23,0.4)" strokeWidth={1.5} />; })}
        </>}
        {shot === 1 && <ArmIn from={[1040, 1990]} to={[700, 900 + 80 * io(f)]} hand="grip" s={1.5} dark={0.25} item={<g transform="translate(0 40) rotate(180) scale(1.1)"><Seaweed seed={3} /></g>} />}
        {shot === 2 && <ArmIn from={[1060, 1990]} to={[190 + 760 * w, 1120]} hand="grip" s={1.5} dark={0.25} />}
      </g>
    </Svg>);
  }
  if (shot <= 4) {
    const tt = shot === 3 ? f * 1.6 : 1.6 + f * 3.6;
    return <Svg grit={false}><g transform={push(900, 0.03)}>
      <Label x={540} y={370} text="полевой справочник · солнечный дистиллятор" size={28} o={0.6} />
      <Distiller t={tt} />
      {shot === 4 && Array.from({ length: 3 }, (_, i) => { const ph = (f * 1.5 + i / 3) % 1; return <path key={i} d={`M${330 + i * 200} ${1000 - ph * 140} q12 -18 0 -36 q-12 -18 0 -36`} fill="none" stroke="#8FB3CC" strokeWidth={4} opacity={1 - ph} />; })}
    </g></Svg>;
  }
  if (shot === 5) {
    return <Svg><g transform={push(1200, 0.05)}>
      <DawnBeach t={t} />
      <g transform="translate(540 1260) scale(1 0.42)">
        <ellipse cx={0} cy={0} rx={380} ry={300} fill="#5A4529" stroke={INKC} strokeWidth={4} />
        <ellipse cx={0} cy={0} rx={360} ry={280} fill="rgba(240,200,170,0.35)" stroke="rgba(255,230,200,0.9)" strokeWidth={5} />
        {Array.from({ length: 60 }, (_, i) => { const a = rnd(i + 120) * Math.PI * 2, r = Math.sqrt(rnd(i + 121)) * 320; return <circle key={i} cx={Math.cos(a) * r} cy={Math.sin(a) * r} r={5 + rnd(i + 122) * 6} fill="#FFFFFF" opacity={0.5 + 0.5 * Math.sin(t * 6 + i)} />; })}
        <ellipse cx={0} cy={0} rx={50} ry={40} fill="#6A645A" stroke={INKC} strokeWidth={3} />
      </g>
      {[[170, 1260], [910, 1270], [540, 1135], [540, 1385]].map(([x, y], i) => <Stone key={i} x={x} y={y} w={100} h={50} light="#F2B36A" />)}
      <path d="M0 1520 C300 1490 700 1500 1080 1530 L1080 1920 L0 1920 Z" fill="#1A1410" opacity={0.75} />
    </g></Svg>;
  }
  // shot 6: кружка 200 мл в руке на фоне рассвета
  return (<>
    <div style={{ position: "absolute", inset: 0, filter: "blur(9px)", transform: "scale(1.06)" }}><svg viewBox="0 0 1080 1920" width={1080} height={1920}><DawnBeach t={t} /></svg></div>
    <Svg><g transform={push(1000, 0.05)}>
      <ForeArm W={[640, 1330]} rot={-8} S={2.3} t={t} item={<g transform="scale(1.35)"><Mug fill={0.8} /></g>} />
    </g>
      <Stamp x={540} y={560} text="+200 МЛ" ok k={seg(t, 6.35, 6.65)} size={54} rot={-5} />
    </Svg>
  </>);
};

// 6. Голод: лагерь → спазм → темнеет в глазах → двоится → рация → палец на SOS → миллион горит → 0 ₽
export const S6: React.FC<SP> = ({ t }) => {
  const shot = Math.min(7, Math.floor(t)), f = clamp(t - shot);
  const push = (cy: number, a = 0.04) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  const hunch = { e: [-250, -310] as [number, number], h: [-60, -250] as [number, number] };
  if (shot === 0) return (<Svg><g transform={push(1150)}>
    <DeepRainforestBg y1={1240} t={t} seed={71} warmX={-400} />
    <ForestFloorCamp y0={1180} warmX={-400} seed={11} />
    {/* зарубки дней на стволе */}
    <path d="M150 560 C160 800 150 1100 170 1320 L290 1320 C270 1100 280 800 270 560 Z" fill="#4A3826" {...K} />
    <Hatch d="M150 560 C160 800 150 1100 170 1320 L290 1320 C270 1100 280 800 270 560 Z" step={12} angle={82} o={0.35} box={[140, 550, 160, 780]} />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M${182 + i * 20} 860 L${186 + i * 20} 960`} stroke="#E8DFC8" strokeWidth={7} strokeLinecap="round" opacity={i < 3 || f > 0.4 ? 1 : 0} />)}
    <Label x={215} y={1010} text="ДЕНЬ 4" size={30} color={C.red} o={seg(t, 0.4, 0.7)} />
    <MaxCharacter t={t} x={600} y={1330} s={0.55} tremble={1} headTilt={8} light={DAY_SHADE}
      armL={{ ...hunch, hand: "flat", rot: -70 }} armR={{ e: [250, -300], h: [70, -220], hand: "flat", rot: 70 }}
      legL={{ k: [-300, 10], a: [70, 50] }} legR={{ k: [300, 10], a: [-60, 70] }}
      head={{ t, brow: 0.9, lid: 0.2, squint: 0.3, mouth: "closed", lipTremble: 0.6, tired: 0.9, sweat: 0.8, look: [0.1, 0.8], cracked: true }} />
    <ellipse cx={600} cy={1342} rx={240} ry={22} fill="#080B09" opacity={0.45} />
    <SunShafts t={t} o={0.6} />
  </g></Svg>);
  if (shot === 1) {
    const ring = (t * 1.6) % 1;
    return (<Svg><g transform={push(1000)}>
      <DeepRainforestBg y1={1250} t={t} seed={73} warmX={-400} />
      <ForestFloorCamp y0={1190} warmX={-400} seed={13} />
      <MaxCharacter t={t} x={540} y={1880} s={1.2} detail legsFront={false} tremble={1.5} headTilt={6} light={DAY_SHADE}
        armL={{ e: [-300, -330], h: [-90, -240], hand: "flat", rot: -60 }} armR={{ e: [300, -330], h: [90, -240], hand: "flat", rot: 60 }}
        legL={{ k: [-100, 300], a: [-100, 600] }} legR={{ k: [100, 300], a: [100, 600] }}
        head={{ t, brow: 1, lid: 0.2, squint: 0.5, mouth: "closed", lipTremble: 0.9, gaunt: 0.7, tired: 0.9, sweat: 0.9, look: [0, 0.6], veins: 0.5 }} />
      {[0, 1, 2].map((i) => { const r = (ring + i / 3) % 1; return <ellipse key={i} cx={540} cy={1600} rx={80 + r * 220} ry={40 + r * 90} fill="none" stroke={C.red} strokeWidth={7} opacity={(1 - r) * 0.9} />; })}
    </g></Svg>);
  }
  if (shot === 2) return (<>
    <BlurForest t={t} seed={75} />
    <div style={{ position: "absolute", inset: 0, filter: `blur(${f * 3}px)` }}><Svg><g transform={push(640, 0.06)}>
      <g transform="translate(540 640) scale(3.4)">
        <MaxBust head={{ t, cracked: true, lid: 0.35 + 0.2 * f, squint: 0.3, tired: 0.9, sweat: 1, look: [0.05, 0.3], brow: 0.9, lipTremble: 0.6, gaunt: 0.7, veins: 0.6, noBlink: true }} light={DAY_SHADE} />
      </g>
    </g></Svg></div>
    <Vignette o={0.5 + 0.5 * f} inner={40 - 25 * f} />
  </>);
  if (shot === 3) {
    const d = 16 + 12 * Math.sin(t * 5);
    const scene = (<g>
      <DeepRainforestBg y1={1240} t={t} seed={77} warmX={-400} />
      <ForestFloorCamp y0={1180} warmX={-400} seed={15} />
      <path d="M220 1220 C400 1200 700 1200 880 1222 L880 1330 C700 1350 400 1350 220 1330 Z" fill="#3B2C1E" {...K} />
      <g transform="translate(540 1050) rotate(-6)"><Radio t={t} s={2} /></g>
    </g>);
    return (<>
      <div style={{ position: "absolute", inset: 0, filter: "blur(4px)" }}><svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <g transform={push(1100, 0.05)}><g opacity={0.6} transform={`translate(${-d} 0)`}>{scene}</g><g opacity={0.6} transform={`translate(${d} 4)`}>{scene}</g></g>
      </svg></div>
      <Vignette o={0.6 + 0.15 * Math.sin(t * 6)} inner={42} />
    </>);
  }
  if (shot === 4 || shot === 5) {
    const reach = shot === 4 ? io(f) : 1, press = shot === 5 ? seg(t, 5.05, 5.25) : 0;
    const R = (Math.PI / 180) * -6, bx = 540 + (0 * Math.cos(R) - 56 * Math.sin(R)) * 3.6, by = 880 + (0 * Math.sin(R) + 56 * Math.cos(R)) * 3.6;
    return (<>
      <BlurForest t={t} seed={79} />
      <Svg><g transform={push(1000, shot === 5 ? 0.08 : 0.04)}>
        <Log y={1190} />
        <g transform={`translate(540 880) rotate(-6) scale(${3.6 * (1 - 0.01 * press)})`}><Radio t={shot === 5 ? 0 : t} s={1} /></g>
        {shot === 5 && [0, 1, 2].map((i) => { const r = ((t - 5) * 1.4 + i / 3) % 1; return <circle key={i} cx={bx} cy={by} r={60 + r * 300} fill="none" stroke={C.red} strokeWidth={8} opacity={(1 - r) * press} />; })}
        <ArmIn from={[1080, 1990]} to={mix([1000, 1800], [bx + 120, by + 240], reach)} hand="point" s={1.9} dark={0.3} />
      </g></Svg>
      {shot === 5 && <div style={{ position: "absolute", inset: 0, background: "#fff", opacity: 0.5 * (1 - seg(t, 5.2, 5.5)) * press, pointerEvents: "none" }} />}
    </>);
  }
  const money = shot === 6 ? Math.round(lerp(1000000, 0, seg(t, 6.45, 7.0)) / 1000) * 1000 : 0;
  return (<Svg><g transform={push(860, 0.05)}>
    <defs><radialGradient id="b6g"><stop offset="0" stopColor="#E2622A" stopOpacity={0.45} /><stop offset="1" stopColor="#E2622A" stopOpacity={0} /></radialGradient></defs>
    <ellipse cx={540} cy={900} rx={560} ry={500} fill="url(#b6g)" />
    <Flames x0={160} x1={920} y={990} h={shot === 6 ? 200 + 260 * f : 220} t={t} o={shot === 6 ? 0.6 + 0.4 * f : 0.8} />
    <g>
      <g transform="translate(540 860) scale(1.6) translate(-540 -860)"><Money k={1} y={860} v={fmtMoney(money)} red /></g>
      {shot === 7 && <path d="M172 860 L172 772 L230 790 L300 760 L380 795 L460 765 L540 800 L620 768 L700 798 L780 762 L860 790 L908 772 L908 860 Z" fill="#0B0D10" opacity={0.75} />}
    </g>
    <Flames x0={180} x1={900} y={985} h={50 + 20 * f} t={t + 1} o={0.9} />
    <Embers t={t} x={540} y={980} w={760} n={40} />
    {shot === 7 && <Stamp x={540} y={1180} text="МИЛЛИОН СГОРЕЛ" k={seg(t, 7.15, 7.45)} size={42} />}
  </g></Svg>);
};

// 7. Личинки: рука срывает кору → кишат → макро → тошнота → личинка в руке → 40% белка → сравнение
export const S7: React.FC<SP> = ({ t }) => {
  const shot = Math.min(7, Math.floor(t)), f = clamp(t - shot);
  const push = (cy: number, a = 0.04) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  if (shot <= 3) {
    const bark = shot === 0 ? 0.15 * io(f) : shot === 1 ? 0.15 + 0.85 * io(f) : 1;
    const z = shot === 3 ? 1.6 + 0.1 * f : shot === 2 ? 1.15 + 0.1 * f : 1 + 0.04 * f;
    return (<>
      <BlurForest t={t} seed={81} />
      <Svg><g transform={`translate(540 840) scale(${z}) translate(-540 -${shot === 3 ? 860 : 840})`}>
        <path d="M-60 560 C300 520 780 520 1140 560 L1140 1120 C780 1160 300 1160 -60 1120 Z" fill="#3B2C1E" {...KL} />
        <path d="M120 620 C380 590 700 590 960 620 L960 1060 C700 1090 380 1090 120 1060 Z" fill="#B58D5E" {...K} />
        <Hatch d="M120 620 C380 590 700 590 960 620 L960 1060 C700 1090 380 1090 120 1060 Z" step={12} angle={8} o={0.3} box={[110, 580, 860, 520]} />
        {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M160 ${660 + i * 85} C400 ${640 + i * 85 + (i % 2 ? 20 : -16)} 650 ${660 + i * 85} 920 ${650 + i * 85}`} fill="none" stroke="#6B4A2D" strokeWidth={6} opacity={0.6} />)}
        {Array.from({ length: 12 }, (_, i) => <g key={i} transform={`translate(${230 + (i % 4) * 175 + rnd(i) * 40} ${690 + Math.floor(i / 4) * 125 + rnd(i + 3) * 30}) rotate(${rnd(i + 7) * 360 + Math.sin(t * 2 + i) * 10})`}><Grub s={1.05} wiggle={Math.sin(t * 6 + i)} /></g>)}
        <g transform={`translate(${-420 * bark} ${-60 * bark}) rotate(${-30 * bark} 150 600)`}>
          <path d="M-60 560 C140 540 400 548 640 566 C700 700 690 900 660 1120 C400 1140 160 1140 -60 1120 Z" fill="#3B2C1E" {...KL} />
          <Hatch d="M-60 560 C140 540 400 548 640 566 C700 700 690 900 660 1120 C400 1140 160 1140 -60 1120 Z" step={14} angle={80} o={0.45} box={[-70, 530, 780, 620]} />
          {[0, 1, 2, 3, 4].map((i) => <path key={i} d={`M${40 + i * 130} 580 l${10 - i * 4} 520`} stroke="#120C08" strokeWidth={6} />)}
          {Array.from({ length: 6 }, (_, i) => <ellipse key={i} cx={60 + i * 100} cy={572} rx={46} ry={12} fill="#3F5A2A" opacity={0.85} />)}
          {/* рукав из-за левого края → кисть, пальцы обхватывают край коры */}
          <path d="M-500 700 L560 712 L560 812 L-500 824 Z" fill={MAX.jacket} {...K} />
          <path d="M-500 760 L560 762" stroke="rgba(0,0,0,0.22)" strokeWidth={30} />
          <path d="M520 704 L566 704 L566 820 L520 820 Z" fill={MAX.jacketDk} {...KS} />
          <g transform="translate(566 762) rotate(-90) scale(1.3)"><MaxHand type="grip" dark={0.3} /></g>
        </g>
      </g></Svg>
      {shot === 3 && <Svg grit={false}><Callout x={640} y={900} tx={600} ty={560} text="ЛИЧИНКИ" p={seg(t, 3.2, 3.6)} color={C.red} size={44} /></Svg>}
    </>);
  }
  if (shot <= 5) {
    const swirl = (t * 2) % 1;
    return (<>
      <BlurForest t={t} seed={83} />
      <Svg><g transform={push(700, 0.05)}>
        <g transform={`translate(540 ${shot === 4 ? 660 : 620}) scale(${shot === 4 ? 3.4 : 3.0})`}>
          <MaxBust head={{ t, cracked: true, lid: 0.18, squint: 0.45, tired: 0.6, sweat: 0.7, look: [0.1, 0.85], brow: 0.95, mouth: "closed", lipTremble: 1, gaunt: 0.4 }} light={DAY_SHADE} />
        </g>
        <defs><radialGradient id="nau"><stop offset="0" stopColor="#7FA35A" stopOpacity={0.4} /><stop offset="1" stopColor="#7FA35A" stopOpacity={0} /></radialGradient></defs>
        <ellipse cx={540} cy={shot === 4 ? 780 : 720} rx={380} ry={440} fill="url(#nau)" style={{ mixBlendMode: "color" }} />
        {[0, 1, 2].map((i) => { const x = [230, 850, 820][i], y = [520, 470, 760][i]; return <path key={i} d={`M${x} ${y} m-30 0 a30 30 0 1 1 30 30 a18 18 0 1 1 -18 -18`} fill="none" stroke="#8FBF5A" strokeWidth={6} strokeLinecap="round" transform={`rotate(${swirl * 360 * (i % 2 ? -1 : 1)} ${x} ${y})`} opacity={0.85} />; })}
        {shot === 5 && <ForeArm W={[650, 1560 - 120 * io(f)]} rot={-10} S={2.4} t={t} item={<g transform="rotate(90) scale(2.1)"><Grub s={1} wiggle={Math.sin(t * 7)} /></g>} />}
      </g></Svg>
    </>);
  }
  if (shot === 6) {
    const p = seg(t, 6.1, 6.8), a1 = -Math.PI / 2, a2 = a1 + p * 0.4 * Math.PI * 2, r = 150, cx = 700, cy = 760;
    return (<Svg grit={false}><g transform={push(840, 0.03)}>
      <PaperCard>
        <Label x={570} y={430} text="полевой справочник · личинка жука" size={26} o={0.6} />
        <g transform="translate(330 760) rotate(90) scale(3)"><Grub s={1} wiggle={Math.sin(t * 4)} /></g>
        <circle cx={cx} cy={cy} r={r} fill="#F4EFE6" stroke={INKC} strokeWidth={4} />
        {p > 0 && <path d={`M${cx} ${cy} L${cx + r * Math.cos(a1)} ${cy + r * Math.sin(a1)} A${r} ${r} 0 ${p * 0.4 > 0.5 ? 1 : 0} 1 ${cx + r * Math.cos(a2)} ${cy + r * Math.sin(a2)} Z`} fill={C.red} stroke={INKC} strokeWidth={3} />}
        <Hatch d={`M${cx - r} ${cy} A${r} ${r} 0 1 0 ${cx + r} ${cy} A${r} ${r} 0 1 0 ${cx - r} ${cy} Z`} step={12} angle={-35} o={0.15} box={[cx - r, cy - r, 2 * r, 2 * r]} />
        <text x={cx} y={cy + r + 80} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={64} fill={C.red} letterSpacing={-1} opacity={p}>{tr("40% БЕЛОК")}</text>
        <Callout x={330} y={900} tx={360} ty={1150} text="ЖИР · ВОДА" p={seg(t, 6.4, 6.8)} size={26} />
        <Ruler x={240} y={1250} len={200} label="3 СМ" />
      </PaperCard>
    </g></Svg>);
  }
  const rows: [string, number, boolean][] = [["ЛИЧИНКА", 40, true], ["ГОВЯДИНА", 26, false], ["КУРИЦА", 23, false], ["ЯЙЦО", 13, false]];
  return (<Svg grit={false}><g transform={push(840, 0.03)}>
    <PaperCard rot={1.5}>
      <Label x={570} y={440} text="белок на 100 г" size={30} o={0.7} />
      {rows.map(([n, v, hot], i) => { const y = 560 + i * 170, k = seg(t, 7.05 + i * 0.1, 7.5 + i * 0.1), w = (v / 40) * 560 * k; return (
        <g key={n}>
          <text x={250} y={y} fontFamily={FONT} fontWeight={800} fontSize={34} fill={hot ? C.red : INKC} letterSpacing={-1}>{tr(String(n))}</text>
          <rect x={250} y={y + 20} width={600} height={56} rx={10} fill="none" stroke={INKC} strokeWidth={3} />
          <rect x={256} y={y + 26} width={w} height={44} rx={8} fill={hot ? C.red : "#8E9A86"} />
          <Hatch d={`M256 ${y + 26} L${256 + w} ${y + 26} L${256 + w} ${y + 70} L256 ${y + 70} Z`} step={10} angle={40} o={0.2} box={[250, y + 20, 610, 60]} />
          <text x={870} y={y + 62} fontFamily={FONT} fontWeight={800} fontSize={34} fill={hot ? C.red : INKC} opacity={k}>{v}%</text>
        </g>); })}
      <Stamp x={560} y={1240} text="40% БЕЛКА" ok k={seg(t, 7.55, 7.85)} size={44} />
    </PaperCard>
  </g></Svg>);
};
// 8. Древесные ✅ vs падаль ❌ — 9 картинок: правило → падаль с опарышами → токсины → древесная личинка → оторви голову → на прутик → угли → жар → паразиты
const Nematode: React.FC<{ x: number; y: number; s?: number; t: number; dead?: number }> = ({ x, y, s = 1, t, dead = 0 }) => {
  const a = (1 - dead) * 14;
  const d = Array.from({ length: 13 }, (_, i) => `${i ? "L" : "M"}${-120 + i * 20} ${Math.sin(t * 5 + i * 0.9) * a + (dead ? (i - 6) * (i - 6) * 0.6 : 0)}`).join(" ");
  return <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d={d} fill="none" stroke={INKC} strokeWidth={16} strokeLinecap="round" strokeLinejoin="round" />
    <path d={d} fill="none" stroke={dead ? "#B9A58A" : "#E8D9C0"} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
    <circle cx={120} cy={Math.sin(t * 5 + 12 * 0.9) * a + (dead ? 36 * 0.6 : 0)} r={2.5} fill={INKC} />
  </g>;
};
const Coals: React.FC<{ t: number; y: number }> = ({ t, y }) => (
  <g>
    <ellipse cx={540} cy={y + 30} rx={520} ry={120} fill="#1A1210" />
    {Array.from({ length: 26 }, (_, i) => { const x = 80 + (i % 13) * 76 + rnd(i + 200) * 30, yy = y + (i < 13 ? 0 : 60) + rnd(i + 201) * 20, g = 0.6 + 0.4 * Math.sin(t * 3 + i);
      return <g key={i}><ellipse cx={x} cy={yy} rx={40 + rnd(i) * 14} ry={22} fill="#2A1A14" stroke={INKC} strokeWidth={2} />
        <path d={`M${x - 26} ${yy} q10 -10 22 -2 q10 8 26 -4`} fill="none" stroke={i % 3 ? "#F59E0B" : "#E2622A"} strokeWidth={5} opacity={g} /></g>; })}
  </g>
);
const Skewer: React.FC<{ t: number; cook: number; y: number }> = ({ t, cook, y }) => (
  <g>
    {[150, 930].map((x, i) => <g key={i}><path d={`M${x} ${y + 260} L${x} ${y + 10} M${x} ${y + 40} L${x - 34} ${y - 30} M${x} ${y + 40} L${x + 34} ${y - 30}`} fill="none" stroke="#5A3F28" strokeWidth={22} strokeLinecap="round" /><path d={`M${x} ${y + 260} L${x} ${y + 10}`} stroke="rgba(0,0,0,0.3)" strokeWidth={8} /></g>)}
    <path d={`M60 ${y + 6} L1020 ${y - 14}`} stroke="#7A5634" strokeWidth={16} strokeLinecap="round" />
    {[0, 1, 2, 3].map((i) => <g key={i} transform={`translate(${300 + i * 160} ${y - 4 - i * 3}) rotate(${-2 + Math.sin(t * 2 + i) * 2}) scale(1.9)`}><Grub s={1} head={false} cooked={cook} /></g>)}
  </g>
);
export const S8: React.FC<SP> = ({ t }) => {
  const shot = Math.min(8, Math.floor(t)), f = clamp(t - shot);
  const push = (cy: number, a = 0.04) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  if (shot === 0) return (
    <Paper f={f}>
      <Label x={540} y={420} text="главное правило" size={56} color={C.red} />
      <Draw d="M260 450 C420 462 660 456 820 446" p={seg(t, 0.2, 0.6)} w={6} c={C.red} len={600} />
      <Draw d="M540 520 L540 1260" p={seg(t, 0.3, 0.8)} w={4} len={760} />
      <Label x={300} y={600} text="древесные" size={42} color={C.green} o={seg(t, 0.4, 0.7)} />
      <Label x={790} y={600} text="падаль" size={42} color={C.red} o={seg(t, 0.5, 0.8)} />
      <g transform="translate(300 860) rotate(-10) scale(2.2)" opacity={seg(t, 0.5, 0.8)}><Grub s={1} wiggle={Math.sin(t * 4)} /></g>
      <g transform="translate(790 860) scale(0.8)" opacity={seg(t, 0.6, 0.9)}><RottenMeat s={1} /></g>
      <VMark x={300} y={1120} s={90} k={seg(t, 0.7, 0.95)} />
      <XMark x={790} y={1120} s={90} k={seg(t, 0.75, 1.0)} />
    </Paper>
  );
  if (shot === 1) return (<>
    <BlurForest t={t} seed={85} px={10} />
    <Svg><g transform={push(1000)}>
      <path d="M0 1050 C300 1020 760 1030 1080 1060 L1080 1920 L0 1920 Z" fill="#101612" />
      <g transform="translate(540 1080) scale(2.6)"><RottenMeat s={1} /></g>
      {Array.from({ length: 14 }, (_, i) => <g key={i} transform={`translate(${330 + (i % 7) * 70 + rnd(i + 210) * 20} ${980 + Math.floor(i / 7) * 120 + rnd(i + 211) * 30}) rotate(${rnd(i + 212) * 360}) scale(0.8)`}><Grub s={1} wiggle={Math.sin(t * 8 + i)} /></g>)}
      {Array.from({ length: 7 }, (_, i) => { const a = t * (1.8 + i * 0.3) + i * 1.3; return <Fly key={i} x={540 + Math.cos(a) * (300 + i * 12)} y={820 + Math.sin(a * 1.2) * 120} t={t} s={2} />; })}
      <path d="M260 700 q20 -40 0 -80 M540 660 q-20 -40 0 -80 M800 700 q20 -40 0 -80" fill="none" stroke="#7FA35A" strokeWidth={6} opacity={0.6} transform={`translate(0 ${-20 * f})`} />
      <ArmIn from={[1080, 1990]} to={[820 - 40 * io(f), 1460 - 60 * io(f)]} hand="flat" s={1.8} dark={0.35} />
    </g>
    <XMark x={540} y={1000} s={300} k={seg(t, 1.5, 1.75)} />
    </Svg>
  </>);
  if (shot === 2) return (
    <Paper f={f}>
      <Label x={540} y={370} text="падаль · что внутри" size={30} o={0.6} />
      <g transform="translate(540 800) scale(1.6)"><RottenMeat s={1} /></g>
      {Array.from({ length: 5 }, (_, i) => { const a = t * (1.6 + i * 0.3) + i * 1.3; return <Fly key={i} x={540 + Math.cos(a) * 300} y={620 + Math.sin(a * 1.2) * 70} t={t} s={1.3} />; })}
      <Callout x={430} y={760} tx={430} ty={540} text="БОТУЛОТОКСИН" p={seg(t, 2.1, 2.45)} color={C.red} size={32} />
      <Callout x={650} y={880} tx={720} ty={1080} text="ТРУПНЫЙ ЯД" p={seg(t, 2.3, 2.65)} color={C.red} size={32} />
      <Stamp x={540} y={1240} text="СМЕРТЕЛЬНО" k={seg(t, 2.55, 2.85)} size={46} />
    </Paper>
  );
  if (shot === 3) return (<>
    <BlurForest t={t} seed={81} px={10} />
    <Svg><g transform={push(900, 0.05)}>
      <path d="M-60 980 C300 950 780 950 1140 980 L1140 1500 C780 1530 300 1530 -60 1500 Z" fill="#3B2C1E" {...KL} />
      <path d="M100 1020 C380 1000 700 1000 980 1020 L980 1420 C700 1440 380 1440 100 1420 Z" fill="#B58D5E" {...K} />
      <Hatch d="M100 1020 C380 1000 700 1000 980 1020 L980 1420 C700 1440 380 1440 100 1420 Z" step={12} angle={8} o={0.3} box={[90, 990, 900, 460]} />
      {Array.from({ length: 6 }, (_, i) => <g key={i} transform={`translate(${220 + i * 130} ${1150 + (i % 2) * 120}) rotate(${i * 50})`}><Grub s={1.2} wiggle={Math.sin(t * 6 + i)} /></g>)}
      <ForeArm W={[680, 960 - 60 * io(f)]} rot={-12} S={2.2} t={t} item={<g transform="rotate(90) scale(2)"><Grub s={1} wiggle={Math.sin(t * 7)} /></g>} />
    </g>
    <VMark x={300} y={640} s={140} k={seg(t, 3.4, 3.65)} />
    </Svg>
  </>);
  if (shot === 4 || shot === 5) {
    const head = shot === 4 ? seg(t, 4.3, 4.85) : 1, sk = shot === 5 ? seg(t, 5.1, 5.7) : 0;
    return (
      <Paper f={f}>
        <Label x={540} y={370} text={shot === 4 ? "шаг 1 · оторви голову" : "шаг 2 · на прутик"} size={34} />
        {shot === 4 && <g transform="translate(600 860) scale(1.3)">
          <Grub s={3.4} head={false} wiggle={Math.sin(t * 4) * (1 - head)} />
          <g transform={`translate(${lerp(-150, -330, head)} ${lerp(-30, 90, head)}) rotate(${head * 70}) scale(3.4)`}><path d="M-14 -8 C-12 -18 10 -18 14 -8 C16 6 8 14 0 14 C-8 14 -16 6 -14 -8 Z" fill="#6B4A2A" {...KS} /></g>
          <path d="M-200 -140 L-110 120" stroke={C.red} strokeWidth={6} strokeDasharray="14 10" opacity={1 - head} />
          <Callout x={-170} y={-20} tx={-60} ty={-260} text="КИШЕЧНИК С ГРЯЗЬЮ" p={seg(t, 4.2, 4.6)} size={28} />
        </g>}
        {shot === 4 && <VMark x={820} y={1200} s={90} k={seg(t, 4.75, 4.95)} />}
        {shot === 5 && <g>
          <path d={`M140 ${860} L${140 + 820 * sk} ${860 - 40 * sk}`} stroke="#7A5634" strokeWidth={14} strokeLinecap="round" />
          {[0, 1, 2, 3].map((i) => <g key={i} transform={`translate(${300 + i * 160} ${852 - i * 8}) scale(1.9)`} opacity={sk > (i + 1) / 5 ? 1 : 0.25}><Grub s={1} head={false} /></g>)}
          <Ruler x={300} y={1100} len={480} label="ПРУТИК ≈ 50 СМ" />
        </g>}
      </Paper>
    );
  }
  if (shot === 6) {
    const cook = 0.2 + 0.5 * f;
    return (<Svg><g transform={push(1000, 0.05)}>
      <rect x={0} y={0} width={1080} height={1920} fill="#0B0908" />
      <BlurForestFlat />
      <Coals t={t} y={1240} />
      <FireGlow x={540} y={1240} r={700} t={t} o={0.55} id="b8c" />
      <Skewer t={t} cook={cook} y={960} />
      {Array.from({ length: 5 }, (_, i) => { const ph = (t * 0.7 + i * 0.2) % 1; return <path key={i} d={`M${330 + i * 120} ${930 - ph * 300} q-16 -30 0 -60 q16 -30 0 -60`} fill="none" stroke="rgba(220,220,210,0.25)" strokeWidth={8} opacity={1 - ph} />; })}
      <Embers t={t} x={540} y={1240} w={900} n={30} />
    </g></Svg>);
  }
  if (shot === 7) return (<Svg><g transform={push(900, 0.06)}>
    <rect x={0} y={0} width={1080} height={1920} fill="#0B0908" />
    <BlurForestFlat />
    <Coals t={t} y={1240} />
    <FireGlow x={540} y={1240} r={700} t={t} o={0.6} id="b8d" />
    <g transform="translate(540 960) scale(1.5) translate(-540 -960)"><Skewer t={t} cook={0.7 + 0.3 * f} y={960} /></g>
    <Embers t={t} x={540} y={1240} w={900} n={30} />
  </g>
    <VMark x={540} y={560} s={150} k={seg(t, 7.4, 7.7)} />
  </Svg>);
  const kill = seg(t, 8.05, 8.5);
  return (
    <Paper f={f}>
      <Label x={540} y={370} text="под лупой · паразиты" size={30} o={0.6} />
      <circle cx={470} cy={800} r={300} fill="#F4EFE6" stroke={INKC} strokeWidth={14} />
      <circle cx={470} cy={800} r={300} fill="none" stroke="#8FB3CC" strokeWidth={5} opacity={0.6} />
      <path d="M680 1010 L860 1190" stroke={INKC} strokeWidth={46} strokeLinecap="round" />
      <path d="M680 1010 L860 1190" stroke="#6B4A2D" strokeWidth={32} strokeLinecap="round" />
      <defs><clipPath id="lup"><circle cx={470} cy={800} r={290} /></clipPath></defs>
      <g clipPath="url(#lup)">
        <Nematode x={440} y={680} s={1.4} t={t} dead={kill} />
        <Nematode x={500} y={830} s={1.2} t={t + 1} dead={kill} />
        <Nematode x={430} y={960} s={1.3} t={t + 2} dead={kill} />
      </g>
      <g transform="translate(860 760)"><Thermometer p={0.4 + 0.5 * kill} label="70°C" /></g>
      <Stamp x={480} y={1250} text="ПАРАЗИТЫ МЕРТВЫ" ok k={seg(t, 8.45, 8.75)} size={36} />
    </Paper>
  );
};
const BlurForestFlat: React.FC = () => (
  <g opacity={0.35}><DeepRainforestBg y1={1100} t={0} seed={87} warmX={540} /></g>
);
// 9. ДЕНЬ 5: НОЧЛЕГ — падает спать на сырую землю у костра → стоп-кадр ❌
const GroundTop: React.FC<{ t: number; seed: number; wet?: boolean }> = ({ t, seed, wet = true }) => (
  <g>
    <rect x={0} y={0} width={1080} height={1920} fill="#141B15" />
    {Array.from({ length: 40 }, (_, i) => <ellipse key={i} cx={rnd(seed + i) * 1080} cy={rnd(seed + i + 50) * 1920} rx={60 + rnd(seed + i + 9) * 120} ry={40 + rnd(seed + i + 7) * 70} fill={i % 3 ? "#1B241C" : "#22301F"} opacity={0.8} />)}
    {wet && Array.from({ length: 9 }, (_, i) => <g key={i}><ellipse cx={rnd(seed + i + 300) * 1080} cy={rnd(seed + i + 301) * 1920} rx={70 + rnd(i) * 60} ry={30 + rnd(i + 1) * 20} fill="#2B3A44" opacity={0.75} /><ellipse cx={rnd(seed + i + 300) * 1080 - 20} cy={rnd(seed + i + 301) * 1920 - 8} rx={30} ry={6} fill="#8FB3CC" opacity={0.25 + 0.1 * Math.sin(t * 2 + i)} /></g>)}
    {Array.from({ length: 60 }, (_, i) => <Leaf key={i} x={rnd(seed + i + 100) * 1080} y={rnd(seed + i + 101) * 1920} len={40 + rnd(seed + i + 102) * 50} rot={rnd(seed + i + 103) * 360} c={i % 3 ? "#3A3220" : "#2E3A22"} />)}
    {Array.from({ length: 30 }, (_, i) => <circle key={i} cx={rnd(seed + i + 400) * 1080} cy={rnd(seed + i + 401) * 1920} r={6 + rnd(i + 402) * 10} fill="#3A3834" stroke="#0B0D10" strokeWidth={2} />)}
  </g>
);
const FireTop: React.FC<{ x: number; y: number; t: number; s?: number }> = ({ x, y, t, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {Array.from({ length: 10 }, (_, i) => { const a = (i / 10) * Math.PI * 2; return <ellipse key={i} cx={Math.cos(a) * 120} cy={Math.sin(a) * 120} rx={34} ry={26} fill={i % 2 ? "#4A4844" : "#3A3834"} stroke="#0B0D10" strokeWidth={3} />; })}
    <circle cx={0} cy={0} r={92} fill="#1A1210" />
    {[0, 1, 2].map((k) => { const r = [90, 64, 36][k], c = ["#E2622A", "#F59E0B", "#FFE08A"][k]; return <path key={k} d={Array.from({ length: 28 }, (_, i) => { const a = (i / 28) * Math.PI * 2 + t * (k + 1) * 0.6, rr = r * (0.78 + 0.22 * Math.sin(i * 2.7 + t * 7 + k)); return `${i ? "L" : "M"}${(Math.cos(a) * rr).toFixed(1)} ${(Math.sin(a) * rr).toFixed(1)}`; }).join(" ") + "Z"} fill={c} />; })}
  </g>
);
const LyingMax: React.FC<{ t: number; x: number; y: number; s: number; head?: any; rot?: number }> = ({ t, x, y, s, head, rot = -90 }) => (
  <MaxCharacter t={t} x={x} y={y} s={s} rot={rot} breathe={0.6} light={{ side: 1, top: true, rim: null }}
    armL={{ e: [-280, -260], h: [-270, 60], hand: "flat", rot: -4 }} armR={{ e: [280, -260], h: [300, 40], hand: "flat", rot: 10 }}
    legL={{ k: [-90, 300], a: [-110, 600] }} legR={{ k: [90, 300], a: [130, 590] }}
    head={{ t, lid: 1, squint: 0, tired: 0.9, sweat: 0.4, cracked: true, look: [0, 0], ...(head ?? {}) }} />
);
export const S9: React.FC<SP> = ({ t, len }) => {
  const N = Math.max(4, Math.round(len)), shot = Math.min(N - 1, Math.floor((t / len) * N)), f = clamp((t / len) * N - shot);
  const push = (cy: number, a = 0.04) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  if (shot === 0) return (<Svg><g transform={push(1150)}>
    <DeepRainforestBg y1={1240} t={t} seed={91} warmX={300} />
    <ForestFloorCamp y0={1180} warmX={300} seed={17} />
    <rect x={0} y={0} width={1080} height={1920} fill="#0A0E1A" opacity={0.45} />
    <FireGlow x={300} y={1300} r={700} t={t} o={0.55} id="b9a" />
    <g transform="translate(300 1300)"><Flames x0={-90} x1={90} y={0} h={140} t={t} /></g>
    <MaxCharacter t={t} x={660} y={1330} s={0.55} rot={-6 - 10 * io(f)} tremble={0.6} light={{ side: -1, top: true, rim: RIM_WARM }}
      armL={{ e: [-260, -320], h: [-250, -110], hand: "flat", rot: -20 }} armR={{ e: [260, -310], h: [230, -110], hand: "flat", rot: 20 }}
      legL={{ k: [-300, 10], a: [70, 50] }} legR={{ k: [300, 10], a: [-60, 70] }}
      head={{ t, lid: 0.45 + 0.3 * f, squint: 0.2, tired: 1, sweat: 0.4, look: [-0.3, 0.4], brow: 0.3, noBlink: true }} />
    <Label x={880} y={980} text="ДЕНЬ 5" size={34} color={C.red} o={seg(t, 0.2, 0.5)} />
  </g></Svg>);
  if (shot === 1) {
    const fall = io(f);
    return (<Svg><g transform={push(960)}>
      <GroundTop t={t} seed={31} />
      <FireTop x={260} y={560} t={t} />
      <FireGlow x={260} y={560} r={800} t={t} o={0.45} id="b9b" />
      <LyingMax t={t} x={640 + 40 * (1 - fall)} y={1060} s={0.5 * (1.1 - 0.1 * fall)} rot={-90 + 20 * (1 - fall)} />
      <rect x={0} y={0} width={1080} height={1920} fill="#0A0E1A" opacity={0.35} />
    </g></Svg>);
  }
  if (shot === 2) return (<Svg><g transform={push(900, 0.06)}>
    <GroundTop t={t} seed={33} />
    <g transform="translate(560 900) rotate(-78) scale(3.2)">
      <MaxBust head={{ t, lid: 1, squint: 0, tired: 0.9, sweat: 0.6, cracked: true, look: [0, 0] }} light={{ side: 1, top: true, rim: null }} />
    </g>
    {/* грязь и вода на щеке, мокрая земля поджимает лицо */}
    {Array.from({ length: 14 }, (_, i) => <ellipse key={i} cx={300 + rnd(i + 500) * 520} cy={1180 + rnd(i + 501) * 240} rx={20 + rnd(i + 502) * 30} ry={10 + rnd(i + 503) * 12} fill="#2A2218" opacity={0.85} />)}
    <path d="M140 1260 C380 1200 700 1220 980 1280 L980 1920 L140 1920 Z" fill="#141B15" />
    {Array.from({ length: 6 }, (_, i) => { const ph = (t * 0.6 + i / 6) % 1; return <circle key={i} cx={300 + i * 100} cy={1240 - ph * 30} r={6} fill="#8FB3CC" opacity={(1 - ph) * 0.7} />; })}
    <rect x={0} y={0} width={1080} height={1920} fill="#0A0E1A" opacity={0.3} />
    <FireGlow x={-100} y={500} r={900} t={t} o={0.35} id="b9c" />
  </g></Svg>);
  // 3–4: стоп-кадр сверху, красная рамка вокруг тела → ❌
  const z = shot === 3 ? 1 + 0.06 * io(f) : 1.06;
  return (<>
    <div style={{ position: "absolute", inset: 0, filter: "grayscale(0.7) contrast(1.1)", transform: `scale(${z})` }}>
      <Svg><GroundTop t={1.5} seed={31} /><FireTop x={260} y={560} t={1.5} /><FireGlow x={260} y={560} r={800} t={1.5} o={0.45} id="b9d" /><LyingMax t={1.5} x={640} y={1060} s={0.5} /><rect x={0} y={0} width={1080} height={1920} fill="#0A0E1A" opacity={0.35} /></Svg>
    </div>
    <Svg grit={false}>
      <rect x={150} y={880} width={800} height={360} rx={30} fill="none" stroke={C.red} strokeWidth={12} strokeDasharray="34 20" opacity={shot === 3 ? seg(t, len * 0.62, len * 0.7) : 1} />
      {shot >= 4 && <XMark x={540} y={1070} s={300} k={io(f * 3)} />}
      {shot >= 4 && <Stamp x={540} y={640} text="НЕ НА ЗЕМЛЮ" k={io(f * 3 - 0.3)} size={50} />}
    </Svg>
  </>);
};
// 10. ЛЕЖАНКА: тепло уходит в землю → гипотермия → муравьи / скорпион / пиявка → рогатины → жерди → листья в ладонь → готово
const Scorpion: React.FC<{ s?: number; t: number }> = ({ s = 1, t }) => {
  const w = Math.sin(t * 6) * 4;
  const tail = [[70, 0], [100, -14], [118, -40], [120, -70], [104, -96]];
  return (
    <g transform={`scale(${s})`}>
      {[-1, 1].map((sd) => [0, 1, 2, 3].map((i) => <path key={`${sd}${i}`} d={`M${-20 + i * 22} ${sd * 10} L${-30 + i * 26} ${sd * 34} L${-40 + i * 30 + (i % 2 ? w : -w)} ${sd * 52}`} fill="none" stroke="#2A1E14" strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />))}
      {[-1, 1].map((sd) => <g key={sd}>
        <path d={`M-50 ${sd * 8} L-86 ${sd * 30} L-116 ${sd * 26}`} fill="none" stroke="#2A1E14" strokeWidth={9} strokeLinecap="round" />
        <path d={`M-114 ${sd * 26} C-140 ${sd * 10} -170 ${sd * 22} -160 ${sd * 40} C-150 ${sd * 52} -126 ${sd * 46} -114 ${sd * 34} Z`} fill="#4A3424" stroke={INKC} strokeWidth={2.5} />
        <path d={`M-160 ${sd * 30} L-140 ${sd * 32}`} stroke={INKC} strokeWidth={2} />
      </g>)}
      {[0, 1, 2, 3, 4, 5].map((i) => <ellipse key={i} cx={-50 + i * 22} cy={0} rx={16} ry={20 - i * 1.4} fill="#4A3424" stroke={INKC} strokeWidth={2.5} />)}
      {tail.map(([x, y], i) => <ellipse key={i} cx={x} cy={y} rx={13 - i} ry={10 - i * 0.8} fill="#5A3E2A" stroke={INKC} strokeWidth={2.5} />)}
      <path d="M104 -96 C88 -116 70 -112 66 -98 C80 -96 92 -92 104 -96 Z" fill="#A85A48" stroke={INKC} strokeWidth={2.5} />
      <circle cx={-60} cy={-4} r={3} fill="#E8DFC8" /><circle cx={-60} cy={4} r={3} fill="#E8DFC8" />
    </g>
  );
};
const Leech: React.FC<{ s?: number; t: number }> = ({ s = 1, t }) => {
  const k = 1 + 0.1 * Math.sin(t * 4);
  return (
    <g transform={`scale(${s * k} ${s / k})`}>
      <path d="M-90 0 C-90 -22 -40 -30 0 -28 C50 -26 92 -16 96 0 C92 16 50 26 0 28 C-40 30 -90 22 -90 0 Z" fill="#2E2A22" stroke={INKC} strokeWidth={3} />
      {[-50, -20, 10, 40, 66].map((x, i) => <path key={i} d={`M${x} -24 C${x + 4} -8 ${x + 4} 8 ${x} 24`} fill="none" stroke="#4F4A36" strokeWidth={2.5} />)}
      <path d="M-70 -6 C-20 -14 40 -12 80 -4" fill="none" stroke="#8A6A3A" strokeWidth={4} opacity={0.7} />
      <ellipse cx={-88} cy={0} rx={8} ry={12} fill="#1A1612" />
    </g>
  );
};
const Ant: React.FC<{ x: number; y: number; r: number; t: number; s?: number }> = ({ x, y, r, t, s = 1 }) => (
  <g transform={`translate(${x} ${y}) rotate(${r}) scale(${s})`}>
    {[-1, 1].map((sd) => [-6, 0, 6].map((xx, i) => <path key={`${sd}${i}`} d={`M${xx} 0 L${xx + 4 * Math.sin(t * 20 + i)} ${sd * 10}`} stroke="#1A0E0A" strokeWidth={1.6} />))}
    <ellipse cx={-10} cy={0} rx={5} ry={4} fill="#3A1A10" /><ellipse cx={0} cy={0} rx={4} ry={3} fill="#3A1A10" /><ellipse cx={11} cy={0} rx={7} ry={5} fill="#3A1A10" />
  </g>
);
const RaisedBed: React.FC<{ k: number; ox?: number; oy?: number; s?: number }> = ({ k, ox = 0, oy = 0, s = 1 }) => {
  const st = clamp(k), po = clamp(k - 1), le = clamp(k - 2);
  const FL: [number, number] = [230, 1000], FR: [number, number] = [830, 1000], BL: [number, number] = [330, 860], BR: [number, number] = [930, 860];
  const H = 190;
  const stake = ([x, y]: [number, number], i: number) => (
    <g key={i} opacity={clamp(st * 4 - i)}>
      <path d={`M${x} ${y + H} L${x} ${y} M${x} ${y + 14} L${x - 26} ${y - 30} M${x} ${y + 14} L${x + 26} ${y - 30}`} fill="none" stroke={INKC} strokeWidth={20} strokeLinecap="round" />
      <path d={`M${x} ${y + H} L${x} ${y} M${x} ${y + 14} L${x - 26} ${y - 30} M${x} ${y + 14} L${x + 26} ${y - 30}`} fill="none" stroke="#7A5634" strokeWidth={13} strokeLinecap="round" />
      <path d={`M${x - 30} ${y + H + 4} C${x - 10} ${y + H - 8} ${x + 10} ${y + H - 8} ${x + 30} ${y + H + 4}`} fill="none" stroke={INKC} strokeWidth={3} />
    </g>
  );
  return (
    <g transform={`translate(${ox} ${oy}) scale(${s})`}>
      <path d="M120 1200 L1000 1200 L1060 1070 L180 1070 Z" fill="#B7A27A" opacity={0.35} />
      <Hatch d="M120 1200 L1000 1200 L1060 1070 L180 1070 Z" step={14} angle={20} o={0.25} box={[110, 1060, 960, 150]} />
      {[BL, BR].map(stake)}
      {po > 0 && <g>
        <path d={`M${BL[0]} ${BL[1] - 6} L${BL[0] + (BR[0] - BL[0]) * clamp(po * 2)} ${BR[1] - 6}`} stroke="#6B4A2D" strokeWidth={18} strokeLinecap="round" />
        {Array.from({ length: 9 }, (_, i) => { const u = i / 8; return <path key={i} d={`M${FL[0] + u * 600} ${FL[1] - 6} L${BL[0] + u * 600} ${BL[1] - 6}`} stroke="#7A5634" strokeWidth={14} strokeLinecap="round" opacity={clamp(po * 10 - 2 - i)} />; })}
      </g>}
      {le > 0 && Array.from({ length: 14 }, (_, i) => { const u = (i % 7) / 6, row = Math.floor(i / 7); return <g key={i} opacity={clamp(le * 14 - i)}>
        <Leaf x={FL[0] + 40 + u * 540 + row * 50} y={FL[1] - 40 - row * 70} len={190} w={60} rot={-110 + row * 8} c={row ? "#3F6A34" : "#335A2C"} vein="#7FA35A" />
      </g>; })}
      {[FL, FR].map((p, i) => stake(p, i + 2))}
      {po > 0 && <path d={`M${FL[0]} ${FL[1] - 6} L${FL[0] + (FR[0] - FL[0]) * clamp(po * 2)} ${FR[1] - 6}`} stroke="#6B4A2D" strokeWidth={18} strokeLinecap="round" />}
    </g>
  );
};
export const S10: React.FC<SP> = ({ t, len }) => {
  const ids = ["heat", "hypo", "ants", "scorp", "leech", "stakes", "poles", "leaves", "done", "height"];
  const N = Math.max(8, Math.min(ids.length, Math.round(len)));
  const use = N >= 10 ? ids : ids.filter((x) => x !== "hypo" && (N >= 9 || x !== "height"));
  const i = Math.min(use.length - 1, Math.floor((t / len) * use.length)), id = use[i], f = clamp((t / len) * use.length - i);
  const at = (a: number, b: number) => io(clamp((f - a) / (b - a)));
  const push = (cy: number, a = 0.04) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  if (id === "heat") return (
    <Paper f={f}>
      <Label x={540} y={370} text="сырая земля · куда уходит тепло" size={30} o={0.6} />
      <path d="M100 900 L980 900 L980 1260 L100 1260 Z" fill="#6E5A41" opacity={0.5} />
      <Hatch d="M100 900 L980 900 L980 1260 L100 1260 Z" step={12} angle={30} o={0.35} box={[100, 900, 880, 360]} />
      {Array.from({ length: 8 }, (_, k) => <Drop key={k} x={160 + k * 110} y={1000 + (k % 2) * 120} s={1.1} />)}
      <path d="M200 830 C200 790 240 780 280 790 L800 790 C840 790 860 810 860 840 C860 870 840 890 800 890 L280 890 C240 890 200 870 200 830 Z" fill="#E8DFC8" stroke={INKC} strokeWidth={4} />
      <circle cx={190} cy={820} r={56} fill="#E8DFC8" stroke={INKC} strokeWidth={4} />
      {[300, 440, 580, 720].map((x, k) => <Draw key={k} d={`M${x} 880 L${x} 1130`} p={at(0.1 + k * 0.1, 0.6 + k * 0.1)} w={12} c={k % 2 ? "#E2622A" : C.red} len={260} />)}
      {[300, 440, 580, 720].map((x, k) => <path key={k} d={`M${x - 18} 1110 L${x} 1140 L${x + 18} 1110`} fill="none" stroke={C.red} strokeWidth={10} strokeLinecap="round" opacity={at(0.5 + k * 0.1, 0.6 + k * 0.1)} />)}
      <Label x={540} y={720} text="тепло → в землю" size={44} color={C.red} o={at(0.4, 0.7)} />
    </Paper>
  );
  if (id === "hypo") return (
    <Paper f={f}>
      <Label x={540} y={370} text="за одну ночь" size={30} o={0.6} />
      <g transform="translate(400 820)"><Thermometer p={0.75 - 0.3 * at(0.1, 0.8)} label={f > 0.6 ? "35°" : "36,6°"} /></g>
      <Label x={720} y={760} text="36,6° → 35°" size={44} />
      <Stamp x={560} y={1220} text="ГИПОТЕРМИЯ" k={at(0.6, 0.85)} size={44} />
    </Paper>
  );
  if (id === "ants" || id === "scorp" || id === "leech") return (<Svg><g transform={push(1000, 0.06)}>
    <GroundTop t={t} seed={id === "ants" ? 35 : id === "scorp" ? 37 : 39} />
    <rect x={0} y={0} width={1080} height={1920} fill="#0A0E1A" opacity={0.45} />
    <FireGlow x={-200} y={300} r={1000} t={t} o={0.35} id={`b10${id}`} />
    {id === "ants" && <g>
      <g transform="translate(700 760) rotate(-90) scale(1.6)"><MaxHand type="flat" dark={0.4} /></g>
      <path d="M1100 760 L900 760 L860 760" stroke={MAX.jacket} strokeWidth={170} />
      {Array.from({ length: 18 }, (_, k) => { const u = ((k / 18) + t * 0.1) % 1, x = lerp(120, 700, u) + Math.sin(u * 10) * 50, y = lerp(1750, 840, u) + Math.cos(u * 8) * 40; return <Ant key={k} x={x} y={y} r={-60 + Math.sin(u * 10) * 30} t={t} s={3.6} />; })}
    </g>}
    {id === "scorp" && <g>
      <g transform="translate(470 620) rotate(-90) scale(2.6)"><MaxBust head={{ t, lid: 1, squint: 0, tired: 0.9, sweat: 0.5, look: [0, 0] }} light={{ side: 1, top: true, rim: null }} /></g>
      <g transform={`translate(${760 - 140 * at(0, 1)} ${1330 - 170 * at(0, 1)}) rotate(-120) scale(3)`}><Scorpion t={t} /></g>
    </g>}
    {id === "leech" && <g>
      <path d="M170 880 C400 850 640 840 800 830 L800 1010 C640 1010 400 1010 170 1000 Z" fill={MAX.skin} {...K} />
      <path d="M220 960 C420 975 620 975 790 960" fill="none" stroke="rgba(120,60,40,0.3)" strokeWidth={14} />
      <g transform="translate(176 940) rotate(90) scale(1.9)"><MaxHand type="flat" dark={0.2} /></g>
      <path d="M780 800 L1120 780 L1120 1060 L780 1040 C800 960 800 880 780 800 Z" fill={MAX.jacket} {...K} />
      <path d="M780 800 C800 880 800 960 780 1040" fill="none" stroke={MAX.jacketDk} strokeWidth={26} />
      <g transform={`translate(${520 - 60 * at(0, 1)} 905) rotate(-3) scale(1.9)`}><Leech t={t} /></g>
      <circle cx={630} cy={930} r={9} fill={C.red} opacity={at(0.5, 0.9)} />
    </g>}
    <Callout x={id === "ants" ? 400 : id === "scorp" ? 600 : 520} y={id === "ants" ? 1300 : id === "scorp" ? 1150 : 860} tx={id === "scorp" ? 700 : 600} ty={id === "leech" ? 600 : 1160} text={id === "ants" ? "МУРАВЬИ" : id === "scorp" ? "СКОРПИОН" : "ПИЯВКА"} p={at(0.15, 0.5)} color={C.red} size={44} />
  </g></Svg>);
  if (id === "stakes" || id === "poles" || id === "leaves") {
    const k = id === "stakes" ? at(0, 0.8) : id === "poles" ? 1 + at(0, 0.8) : 2 + at(0, 0.8);
    const title = id === "stakes" ? "шаг 1 · вбей 4 рогатины" : id === "poles" ? "шаг 2 · жерди поперёк" : "шаг 3 · листья в ладонь";
    return (
      <Paper f={f}>
        <Label x={540} y={400} text={title} size={36} />
        <g transform="translate(0 -40)"><RaisedBed k={k} /></g>
        {id === "stakes" && <Callout x={330} y={820} tx={260} ty={600} text="РОГАТИНА" p={at(0.4, 0.8)} size={30} />}
        {id === "leaves" && <g><Ruler x={980} y={800} len={140} label="≈ 10 СМ" vertical /><path d="M960 800 L960 940" stroke={C.red} strokeWidth={4} /></g>}
        <Ruler x={140} y={970} len={200} label="40 СМ" vertical />
      </Paper>
    );
  }
  if (id === "done") return (<Svg><g transform={push(1000, 0.05)}>
    <GroundTop t={t} seed={41} wet />
    <FireTop x={230} y={520} t={t} />
    <FireGlow x={230} y={520} r={900} t={t} o={0.5} id="b10d" />
    {/* лежанка сверху: рамка из жердей + слой листьев */}
    <rect x={250} y={830} width={640} height={420} rx={14} fill="#000" opacity={0.45} transform="translate(30 40)" />
    {Array.from({ length: 11 }, (_, k) => <path key={k} d={`M${250 + k * 64} 820 L${250 + k * 64} 1260`} stroke="#7A5634" strokeWidth={22} strokeLinecap="round" />)}
    <path d="M230 840 L910 840 M230 1240 L910 1240" stroke="#6B4A2D" strokeWidth={26} strokeLinecap="round" />
    {Array.from({ length: 16 }, (_, k) => <Leaf key={k} x={300 + (k % 8) * 78} y={900 + Math.floor(k / 8) * 250} len={230} w={70} rot={80 + (k % 3) * 6} c={k % 2 ? "#3F6A34" : "#335A2C"} vein="#7FA35A" />)}
    <LyingMax t={t} x={630} y={1050} s={0.38} head={{ lid: 1 }} />
    {Array.from({ length: 16 }, (_, k) => { const u = ((k / 16) + t * 0.1) % 1; return <Ant key={k} x={lerp(60, 230, u)} y={1700 - u * 400} r={-70} t={t} s={1.6} />; })}
    <rect x={0} y={0} width={1080} height={1920} fill="#0A0E1A" opacity={0.3} />
  </g>
    <VMark x={860} y={620} s={150} k={at(0.3, 0.6)} />
  </Svg>);
  return (
    <Paper f={f}>
      <Label x={540} y={400} text="готовая лежанка" size={36} />
      <g transform="translate(0 -40)"><RaisedBed k={3} /></g>
      <Ruler x={140} y={970} len={200} label="40 СМ" vertical />
      <Stamp x={560} y={1260} text="40 СМ НАД ЗЕМЛЁЙ" ok k={at(0.2, 0.5)} size={40} />
    </Paper>
  );
};
// 11. ГАДЮКА — 4 картинки: вечерние камни → гадюка шипит → палка → удар
const DuskSky: React.FC<{ t: number; night?: boolean }> = ({ t, night }) => (
  <g>
    <defs><linearGradient id={night ? "nsk" : "dsk"} x1="0" y1="0" x2="0" y2="900"><stop offset="0" stopColor={night ? "#05070D" : "#1B1F30"} /><stop offset="0.7" stopColor={night ? "#0E1626" : "#6A3E3A"} /><stop offset="1" stopColor={night ? "#1A2638" : "#D9773A"} /></linearGradient></defs>
    <rect x={0} y={0} width={1080} height={920} fill={`url(#${night ? "nsk" : "dsk"})`} />
    {night && Array.from({ length: 70 }, (_, i) => <circle key={i} cx={rnd(i + 600) * 1080} cy={rnd(i + 601) * 760} r={0.8 + rnd(i + 602) * 2} fill="#E8EEF8" opacity={0.4 + 0.6 * Math.abs(Math.sin(t * 1.5 + i))} />)}
    {night && <g><circle cx={850} cy={520} r={120} fill="#C8D6EA" opacity={0.12} /><circle cx={850} cy={520} r={54} fill="#E8EEF8" /><circle cx={834} cy={510} r={10} fill="#C8D2DE" /><circle cx={866} cy={538} r={7} fill="#C8D2DE" /></g>}
    {!night && <g><circle cx={300} cy={880} r={260} fill="#F2B36A" opacity={0.25} /><path d="M220 920 A80 80 0 0 1 380 920 Z" fill="#F7C27A" /></g>}
    <rect x={0} y={900} width={1080} height={120} fill={night ? "#0B1420" : "#2A2C38"} />
    {Array.from({ length: 8 }, (_, i) => <path key={i} d={`M${(night ? 700 : 200) + Math.sin(t * 2 + i) * 20 + i * 4} ${912 + i * 12} l${110 - i * 8} 0`} stroke={night ? "#C8D6EA" : "#F2B36A"} strokeWidth={3} opacity={0.5 - i * 0.05} />)}
  </g>
);
const Stick: React.FC<{ len?: number }> = ({ len = 360 }) => (
  <g>
    <path d={`M-20 ${-len} C-24 ${-len * 0.6} -18 -60 -20 60 L22 64 C24 -60 20 ${-len * 0.6} 18 ${-len} Z`} fill="#6E5034" {...K} />
    <Hatch d={`M-20 ${-len} C-24 ${-len * 0.6} -18 -60 -20 60 L22 64 C24 -60 20 ${-len * 0.6} 18 ${-len} Z`} step={8} angle={80} o={0.4} box={[-30, -len - 10, 60, len + 80]} />
    <path d="M-22 -120 l-24 -20 M20 -40 l20 -18" stroke={INKC} strokeWidth={6} strokeLinecap="round" />
  </g>
);
const ViperOnRock: React.FC<{ t: number; strike: number; hit: number; cut?: number }> = ({ t, strike, hit, cut = 0 }) => (
  <g>
    <ViperBody d="M-240 60 C-300 20 -260 -40 -160 -30 C-60 -20 -80 50 0 50 C60 50 70 0 60 -30" w={46} />
    <g transform={`translate(${60 + strike * 80 - hit * 20 - cut * 90} ${-60 - strike * 20 + hit * 40 + cut * 30}) rotate(${-10 + strike * 6 + hit * 30 + cut * 50})`}><ViperHead open={strike > 0.2 && hit < 0.5 ? 1 : 0.15 + 0.1 * Math.sin(t * 9)} s={2.0} /></g>
    {cut > 0 && <ellipse cx={60} cy={-30} rx={22} ry={14} fill="#8E2A2A" stroke={INKC} strokeWidth={3} />}
  </g>
);
// 11. ГАДЮКА под камнем — 4 картинки: руки поднимают плоский камень → под ним свернулась гадюка → палка над ней → удар за голову
const coilPath = (cx: number, cy: number, r0: number, r1: number, turns: number, sq = 0.55) => {
  const n = 64;
  return Array.from({ length: n + 1 }, (_, i) => { const u = i / n, a = u * turns * Math.PI * 2 + 0.6, r = lerp(r0, r1, u); return `${i ? "L" : "M"}${(cx + Math.cos(a) * r).toFixed(1)} ${(cy + Math.sin(a) * r * sq).toFixed(1)}`; }).join(" ");
};
const Tongue: React.FC<{ t: number }> = ({ t }) => {
  const k = Math.max(0, Math.sin(t * 9));
  return <path d={`M88 4 L${88 + 34 * k} ${6} M${88 + 34 * k} 6 l10 -7 M${88 + 34 * k} 6 l10 7`} stroke="#8E2A2A" strokeWidth={3.5} strokeLinecap="round" fill="none" opacity={k > 0.1 ? 1 : 0} />;
};
const RockyGround: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <GroundTop t={t} seed={57} wet={false} />
    {Array.from({ length: 18 }, (_, i) => <Stone key={i} x={rnd(i + 800) * 1080} y={300 + rnd(i + 801) * 1600} w={70 + rnd(i + 802) * 120} h={40 + rnd(i + 803) * 60} light="#D9773A" />)}
    <rect x={0} y={0} width={1080} height={1920} fill="#3A1E10" opacity={0.18} style={{ mixBlendMode: "multiply" }} />
  </g>
);
const Hollow: React.FC<{ t: number; raise: number; cut?: number }> = ({ t, raise, cut = 0 }) => (
  <g>
    <ellipse cx={540} cy={1000} rx={360} ry={210} fill="#120E0A" />
    <ellipse cx={540} cy={1010} rx={330} ry={186} fill="#1E1710" stroke="#0A0806" strokeWidth={4} />
    {Array.from({ length: 14 }, (_, i) => <ellipse key={i} cx={300 + rnd(i + 820) * 480} cy={900 + rnd(i + 821) * 220} rx={8 + rnd(i) * 8} ry={5} fill="#3A3430" />)}
    <ViperBody d={coilPath(540, 1030, 250, 80, 2.4)} w={50} />
    <g transform={`translate(${540 + 80 * Math.cos(2.4 * Math.PI * 2 + 0.6) - 20 - cut * 160} ${1030 - 40 - 90 * raise + cut * 30}) rotate(${-20 - 15 * raise + cut * 60}) scale(1.05)`}>
      <Tongue t={t} />
      <ViperHead open={raise > 0.7 && cut < 0.1 ? 0.6 : 0.05} s={1} />
    </g>
    {raise > 0 && <path d={`M${540 + 80 * Math.cos(2.4 * Math.PI * 2 + 0.6)} ${1030 + 80 * 0.55 * Math.sin(2.4 * Math.PI * 2 + 0.6)} C${520} ${1000 - 40 * raise} ${510} ${990 - 70 * raise} ${520} ${985 - 80 * raise}`} fill="none" stroke={INKC} strokeWidth={50} strokeLinecap="round" opacity={1 - cut} />}
    {raise > 0 && <path d={`M${540 + 80 * Math.cos(2.4 * Math.PI * 2 + 0.6)} ${1030 + 80 * 0.55 * Math.sin(2.4 * Math.PI * 2 + 0.6)} C${520} ${1000 - 40 * raise} ${510} ${990 - 70 * raise} ${520} ${985 - 80 * raise}`} fill="none" stroke="#8F7F66" strokeWidth={42} strokeLinecap="round" opacity={1 - cut} />}
    {cut > 0 && <ellipse cx={520} cy={990} rx={16} ry={11} fill="#8E2A2A" stroke={INKC} strokeWidth={3} />}
  </g>
);
export const S11: React.FC<SP> = ({ t, len }) => {
  const N = Math.max(3, Math.round(len)), shot = Math.min(N - 1, Math.floor((t / len) * N)), f = clamp((t / len) * N - shot);
  const push = (cy: number, a = 0.05) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  if (shot === 0) {
    const lift = io(f);
    return (<Svg><g transform={push(1000)}>
      <RockyGround t={t} />
      <Hollow t={t} raise={0} />
      <g transform={`translate(540 ${1000 - 420 * lift}) rotate(${-14 * lift}) scale(${1 + 0.12 * lift})`}>
        <ellipse cx={20} cy={60 + 80 * lift} rx={420} ry={150} fill="#000" opacity={0.35 * (1 - lift * 0.5)} />
        <path d="M-420 0 C-430 -150 -200 -230 40 -220 C260 -210 430 -140 420 10 C410 150 220 220 -20 214 C-260 208 -414 130 -420 0 Z" fill="#5A554D" {...KL} />
        <Hatch d="M-420 0 C-430 -150 -200 -230 40 -220 C260 -210 430 -140 420 10 C410 150 220 220 -20 214 C-260 208 -414 130 -420 0 Z" step={14} angle={30} o={0.15} box={[-430, -230, 860, 450]} />
        <path d="M-300 -120 C-160 -180 120 -190 300 -120" fill="none" stroke="#D9773A" strokeWidth={6} opacity={0.6} />
        {[[-200, -40], [80, 60], [220, -80]].map(([x, y], i) => <path key={i} d={`M${x} ${y} l40 10 l20 -14`} fill="none" stroke="rgba(0,0,0,0.35)" strokeWidth={4} />)}
      </g>
      <ArmIn from={[-40, 1990]} to={[150 + 20 * lift, 1080 - 400 * lift]} hand="grip" s={1.6} dark={0.3} />
      <ArmIn from={[1120, 1990]} to={[930 - 20 * lift, 1060 - 420 * lift]} hand="grip" s={1.6} dark={0.3} />
    </g></Svg>);
  }
  if (shot === 1) return (<Svg><g transform={push(1000, 0.08)}>
    <RockyGround t={t} />
    <Hollow t={t} raise={0.35 * io(f)} />
    <path d="M-40 -40 L1120 -40 L1120 330 C800 380 300 390 -40 330 Z" fill="#2A2622" {...KL} />
    <Hatch d="M-40 -40 L1120 -40 L1120 330 C800 380 300 390 -40 330 Z" step={12} angle={25} o={0.25} box={[-40, -40, 1160, 430]} />
    {Array.from({ length: 6 }, (_, i) => <path key={i} d={`M${120 + i * 170} 330 q10 30 -6 60 q-14 26 4 50`} fill="none" stroke="#6B5A40" strokeWidth={4} />)}
    <Callout x={500} y={940} tx={640} ty={560} text="ГАДЮКА" p={io(clamp((f - 0.2) / 0.4))} color={C.red} size={48} />
  </g></Svg>);
  const hit = shot === 2 ? 0 : io(clamp(f / 0.22)), raise = shot === 2 ? 0.35 + 0.65 * io(f) : 1;
  const shk = shot >= 3 && f > 0.22 && f < 0.7 ? 10 * Math.sin(t * 95) * (1 - (f - 0.22) / 0.48) : 0;
  return (<>
    <Svg style={{ transform: `translate(${shk}px ${shk * 0.6}px)` }}><g transform={push(1000, 0.06)}>
      <RockyGround t={t} />
      <Hollow t={t} raise={raise} cut={shot >= 3 ? io(clamp((f - 0.2) / 0.4)) : 0} />
      {/* длинная палка в руке: замах сверху справа → удар сразу за головой */}
      <g transform={`translate(${lerp(880, 560, hit)} ${lerp(420, 1000, hit)}) rotate(${lerp(-70, -35, hit)})`}>
        <g transform="rotate(180)"><Stick len={560} /></g>
      </g>
      <ArmIn from={[1130, 1990]} to={[lerp(950, 760, hit), lerp(560, 1240, hit)]} hand="grip" s={1.6} dark={0.3} />
      {shot >= 3 && hit >= 1 && <g opacity={1 - io(clamp((f - 0.3) / 0.5))}>{Array.from({ length: 10 }, (_, i) => { const a = (i / 10) * Math.PI * 2; return <path key={i} d={`M${540 + Math.cos(a) * 60} ${990 + Math.sin(a) * 40} l${Math.cos(a) * 70} ${Math.sin(a) * 45}`} stroke="#C9AF80" strokeWidth={8} strokeLinecap="round" />; })}</g>}
    </g></Svg>
    {shot >= 3 && <div style={{ position: "absolute", inset: 0, background: "#fff", opacity: f > 0.2 ? 0.45 * (1 - io(clamp((f - 0.2) / 0.25))) : 0, pointerEvents: "none" }} />}
  </>);
};

// 12. ЯД В ЖЕЛУДКЕ БЕЗОПАСЕН — 13 картинок
const Vessel: React.FC<{ t: number; venom: number; dead?: number }> = ({ t, venom, dead = 0 }) => (
  <g>
    <path d="M100 760 C400 720 680 720 980 760 L980 1020 C680 980 400 980 100 1020 Z" fill="#B03A3A" {...KL} />
    <Hatch d="M100 760 C400 720 680 720 980 760 L980 1020 C680 980 400 980 100 1020 Z" step={10} angle={20} o={0.2} box={[100, 720, 880, 300]} />
    {Array.from({ length: 12 }, (_, i) => { const x = 140 + ((i * 74 + t * 120 * (1 - dead)) % 820); return <ellipse key={i} cx={x + (dead ? (i % 3) * 8 : 0)} cy={830 + (i % 3) * 50} rx={30} ry={16} fill={dead ? "#7A2A2A" : "#D65050"} stroke={INKC} strokeWidth={2} />; })}
    {Array.from({ length: 14 }, (_, i) => { const x = 140 + ((i * 60 + t * 120 * (1 - dead)) % 820); return <circle key={i} cx={x} cy={800 + (i % 4) * 50} r={7} fill="#E3C04A" stroke={INKC} strokeWidth={1.5} opacity={clamp(venom * 14 - i)} />; })}
  </g>
);
const Stomach: React.FC<{ t: number; dig: number }> = ({ t, dig }) => (
  <g>
    <path d="M300 620 C420 560 640 580 720 680 C830 800 800 1000 640 1060 C470 1110 320 1020 330 900 C334 840 250 760 300 620 Z" fill="#D68B7C" {...KL} />
    <Hatch d="M300 620 C420 560 640 580 720 680 C830 800 800 1000 640 1060 C470 1110 320 1020 330 900 C334 840 250 760 300 620 Z" step={12} angle={35} o={0.2} box={[250, 560, 600, 560]} />
    <path d="M320 640 C300 560 290 500 300 420" fill="none" stroke={INKC} strokeWidth={46} strokeLinecap="round" /><path d="M320 640 C300 560 290 500 300 420" fill="none" stroke="#D68B7C" strokeWidth={36} strokeLinecap="round" />
    <path d="M400 860 C480 900 600 900 700 860 C680 960 600 1020 520 1020 C440 1020 400 950 400 860 Z" fill="#E3C04A" opacity={0.5} />
    {Array.from({ length: 10 }, (_, i) => { const r = dig; return <circle key={i} cx={540 + Math.cos(i) * 120 * r} cy={900 + Math.sin(i * 2) * 60 * r} r={lerp(20, 6, r)} fill="#E3C04A" stroke={INKC} strokeWidth={1.5} />; })}
    {Array.from({ length: 8 }, (_, i) => <circle key={i} cx={440 + i * 30} cy={1000 - ((t * 50 + i * 17) % 120)} r={6} fill="none" stroke={INKC} strokeWidth={1.5} />)}
  </g>
);
const Chain: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) => (
  <g transform={`translate(${x} ${y})`}>
    {Array.from({ length: 8 }, (_, i) => { const dx = i * 56 + k * (i - 3.5) * 40, dy = k * Math.sin(i * 2.1) * 90; return <g key={i}>
      {i > 0 && k < 0.5 && <path d={`M${(i - 1) * 56 + k * (i - 4.5) * 40} ${k * Math.sin((i - 1) * 2.1) * 90} L${dx} ${dy}`} stroke={INKC} strokeWidth={5} />}
      <circle cx={dx} cy={dy} r={22} fill={["#E3C04A", "#8FB3CC", "#D68B7C", "#9DBE7A"][i % 4]} stroke={INKC} strokeWidth={3} /></g>; })}
  </g>
);
export const S12: React.FC<SP> = ({ t, len }) => {
  const ids = ["fear", "gland", "blood", "bloodX", "stomach", "protein", "chop", "dig", "deep", "snap", "reflex", "timer", "warn"];
  const n = Math.min(ids.length, Math.max(10, Math.round(len)));
  const use = n >= 13 ? ids : ids.filter((x) => !["warn", "reflex", "bloodX"].slice(0, 13 - n).includes(x));
  const i = Math.min(use.length - 1, Math.floor((t / len) * use.length)), id = use[i], f = clamp((t / len) * use.length - i);
  const at = (a: number, b: number) => io(clamp((f - a) / (b - a)));
  const push = (cy: number, a = 0.04) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  if (id === "fear") return (<>
    <div style={{ position: "absolute", inset: 0, filter: "blur(9px)", transform: "scale(1.06)" }}><svg viewBox="0 0 1080 1920" width={1080} height={1920}><DuskSky t={t} /><Rock x={540} y={1500} w={1400} h={900} c="#3A3832" /></svg></div>
    <Svg><g transform={push(800, 0.05)}>
      <g transform="translate(540 640) scale(3.2)"><MaxBust head={{ t, lid: 0.12, squint: 0.35, look: [0.1, 0.8], brow: 0.85, tired: 0.6, sweat: 0.4, mouth: "closed", lipTremble: 0.3 }} light={{ side: -1, top: true, rim: RIM_WARM }} /></g>
      <g transform="translate(560 1330) scale(2.2)"><ViperBody d="M-240 20 C-160 -20 -80 40 0 10 C80 -20 160 30 240 0" w={46} /></g>
      <g transform="translate(1020 1310) rotate(10)"><ViperHead open={0} s={3} /></g>
    </g></Svg>
  </>);
  if (id === "chop" || id === "dig") return (<Svg><g transform={push(1000, 0.05)}>
    <BeachTop t={t} />
    {id === "chop" && <g>
      <path d="M60 1080 C300 1040 760 1040 1020 1080 L1020 1200 C760 1240 300 1240 60 1200 Z" fill="#5A3F28" {...KL} />
      <g transform="translate(560 1060) scale(-2 2)"><ViperBody d="M-240 20 C-160 -10 -80 30 0 10 C60 -6 100 10 130 4" w={40} /></g>
      <g transform={`translate(${190 - 60 * at(0.4, 0.8)} ${1040 - 20 * at(0.4, 0.8)}) rotate(${-40 * at(0.4, 0.8)}) scale(-1 1)`}><ViperHead open={0.3} s={2.4} /></g>
      <ellipse cx={290} cy={1066} rx={20} ry={14} fill="#8E2A2A" stroke={INKC} strokeWidth={3} opacity={at(0.35, 0.5)} />
      <ForeArm W={[600 - 40 * at(0, 0.4), 760 + 160 * at(0, 0.4)]} rot={-24} S={2} t={t} item={<g transform="rotate(90) scale(1.3)"><path d="M-110 -26 L90 -40 L120 0 L90 30 L-110 22 Z" fill="#6A645A" {...K} /><path d="M-100 -16 L100 -28" stroke="rgba(255,255,255,0.4)" strokeWidth={6} /></g>} />
    </g>}
    {id === "dig" && <g>
      <ellipse cx={540} cy={1060} rx={220} ry={110} fill="#2E2215" stroke={INKC} strokeWidth={3} />
      <ellipse cx={540} cy={1060} rx={260} ry={140} fill="none" stroke="#C9AF80" strokeWidth={30} />
      <g transform={`translate(540 ${lerp(820, 1060, at(0.1, 0.6))}) rotate(30)`}><ViperHead open={0.4} s={2} /></g>
      <ArmIn from={[1060, 1990]} to={[700, 1180]} hand="flat" s={1.6} dark={0.3} />
      {Array.from({ length: 8 }, (_, k) => { const ph = (t * 1.5 + k * 0.12) % 1; return <circle key={k} cx={700 + ph * 200} cy={1100 - Math.sin(ph * Math.PI) * 160} r={8} fill="#B89A6E" />; })}
    </g>}
  </g></Svg>);
  if (id === "snap") return (<>
    <div style={{ position: "absolute", inset: 0, filter: "blur(10px)", transform: "scale(1.06)" }}><svg viewBox="0 0 1080 1920" width={1080} height={1920}><BeachTop t={t} /></svg></div>
    <Svg><g transform={push(900, 0.08)}>
      <g transform="translate(500 900) rotate(-10)"><ViperHead open={Math.abs(Math.sin(t * 7))} s={5.5} /></g>
      <ellipse cx={130} cy={980} rx={50} ry={34} fill="#8E2A2A" stroke={INKC} strokeWidth={4} />
    </g></Svg>
    <Vignette o={0.7} c="150,12,12" inner={55} />
  </>);
  const titles: Record<string, string> = { gland: "голова гадюки · где яд", blood: "яд + кровь", bloodX: "яд + кровь", stomach: "яд + желудок", protein: "яд = белок", deep: "закопай поглубже", reflex: "отрезанная голова", timer: "сколько ждать", warn: "правило" };
  return (
    <Paper f={f}>
      <Label x={540} y={370} text={titles[id]} size={36} color={id === "blood" || id === "bloodX" || id === "reflex" ? C.red : INKC} />
      {id === "gland" && <g>
        <g transform="translate(560 820) scale(5)"><ViperHead open={0.7} s={1} /></g>
        <Callout x={470} y={760} tx={500} ty={540} text="ЯДОВИТАЯ ЖЕЛЕЗА" p={at(0.2, 0.6)} color={C.red} size={30} />
        <Callout x={640} y={930} tx={720} ty={1150} text="ЗУБЫ" p={at(0.4, 0.8)} size={30} />
      </g>}
      {(id === "blood" || id === "bloodX") && <g>
        <Vessel t={t} venom={id === "blood" ? at(0.2, 0.9) : 1} dead={id === "bloodX" ? at(0.1, 0.7) : 0} />
        {id === "blood" && <g transform={`translate(520 ${lerp(500, 700, at(0, 0.4))}) rotate(15)`}><path d="M-14 -120 C-8 -40 -6 0 0 50 C6 0 8 -40 14 -120 Z" fill="#F4EFE6" {...K} /></g>}
        {id === "bloodX" && <Stamp x={540} y={1200} text="СМЕРТЕЛЬНО" k={at(0.4, 0.7)} size={50} />}
        {id === "bloodX" && <XMark x={540} y={580} s={120} k={at(0.2, 0.5)} />}
      </g>}
      {id === "stomach" && <g><Stomach t={t} dig={at(0.2, 0.9)} /><Label x={540} y={1180} text="соляная кислота расщепляет яд" size={28} color={C.green} o={at(0.4, 0.7)} /></g>}
      {id === "protein" && <g><Chain x={340} y={780} k={at(0.1, 0.7)} /><Label x={540} y={1060} text="яд — это белок" size={40} o={at(0.4, 0.7)} /><Stamp x={540} y={1220} text="ПЕРЕВАРИТСЯ" ok k={at(0.6, 0.85)} size={44} /></g>}
      {id === "deep" && <g>
        <path d="M80 760 C300 750 500 770 1000 760 L1000 1250 L80 1250 Z" fill={C.sand} {...KL} />
        {Array.from({ length: 90 }, (_, k) => <circle key={k} cx={90 + rnd(k) * 900} cy={770 + rnd(k + 9) * 470} r={1.8} fill="rgba(26,24,23,0.5)" />)}
        <path d="M400 758 L400 1160 L600 1160 L600 758" fill="#7E6A48" stroke={INKC} strokeWidth={3} strokeDasharray="12 8" />
        <g transform={`translate(500 ${lerp(700, 1100, at(0, 0.5))})`}><ViperHead open={0.6} s={1.4} /></g>
        <path d={`M400 ${lerp(1160, 760, at(0.5, 0.95))} L600 ${lerp(1160, 760, at(0.5, 0.95))} L600 1160 L400 1160 Z`} fill="#BFA06E" stroke={INKC} strokeWidth={2.5} opacity={at(0.5, 0.6)} />
        <Ruler x={700} y={760} len={400} label="40 СМ" vertical />
      </g>}
      {id === "reflex" && <g>
        <g transform="translate(540 820) rotate(-8)"><ViperHead open={Math.abs(Math.sin(t * 8))} s={4.5} /></g>
        {[0, 1, 2].map((k) => <path key={k} d={`M${300 + k * 220} ${560 + (k % 2) * 40} l30 50 l-24 4 l30 56`} fill="none" stroke={C.amber} strokeWidth={8} strokeLinejoin="round" opacity={0.5 + 0.5 * Math.sin(t * 10 + k)} />)}
        <Label x={540} y={1160} text="рефлекс укуса" size={44} color={C.red} />
      </g>}
      {(id === "timer" || id === "warn") && <g transform="translate(540 820)">
        <circle r={230} fill="#F4EFE6" {...KL} />
        <path d={`M0 0 L0 -210 A210 210 0 ${(id === "warn" ? 1 : at(0, 1)) > 0.5 ? 1 : 0} 1 ${210 * Math.sin((id === "warn" ? 0.999 : Math.max(0.001, at(0, 1))) * 2 * Math.PI)} ${-210 * Math.cos((id === "warn" ? 0.999 : Math.max(0.001, at(0, 1))) * 2 * Math.PI)} Z`} fill={C.red} opacity={0.75} />
        {Array.from({ length: 12 }, (_, k) => { const an = (k / 12) * Math.PI * 2; return <path key={k} d={`M${Math.sin(an) * 196} ${-Math.cos(an) * 196} L${Math.sin(an) * 222} ${-Math.cos(an) * 222}`} stroke={INKC} strokeWidth={5} />; })}
        <circle r={230} fill="none" {...KL} />
        <text x={0} y={330} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={72} fill={C.red} letterSpacing={-1}>{tr("20 МИНУТ")}</text>
        {id === "warn" && <Stamp x={0} y={-320} text="НЕ ТРОГАЙ ГОЛОВУ" k={at(0.1, 0.4)} size={38} />}
      </g>}
    </Paper>
  );
};

// 13. ДЕНЬ 6: ПОЧТИ ФИНАЛ — 5 картинок: ночь над лагерем → у костра → лицо → море → таймер 12 часов
export const S13: React.FC<SP> = ({ t, len }) => {
  const N = Math.max(4, Math.round(len)), shot = Math.min(N - 1, Math.floor((t / len) * N)), f = clamp((t / len) * N - shot);
  const push = (cy: number, a = 0.04) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  const camp = (tt: number) => (<g>
    <DuskSky t={tt} night />
    <g opacity={0.85}><DeepRainforestBg y1={1240} t={tt} seed={95} warmX={300} /></g>
    <ForestFloorCamp y0={1180} warmX={300} seed={19} />
    <rect x={0} y={0} width={1080} height={1920} fill="#060A14" opacity={0.45} />
    <Fire x={300} y={1300} t={tt} s={1.1} />
    <FireGlow x={300} y={1260} r={760} t={tt} o={0.6} id="b13" />
  </g>);
  if (shot === 0) return (<Svg><g transform={push(700, 0.05)}>
    <DuskSky t={t} night />
    <rect x={0} y={1000} width={1080} height={920} fill="#081018" />
    <path d={"M0 1100 " + Array.from({ length: 28 }, (_, i) => `L${i * 40} ${980 - 70 * Math.abs(Math.sin(i * 1.7)) - 30 * rnd(i + 700)}`).join(" ") + " L1080 1000 L1080 1920 L0 1920 Z"} fill="#05080C" />
    <path d="M0 1500 C300 1470 700 1480 1080 1510 L1080 1920 L0 1920 Z" fill="#0C0F12" />
    <Fire x={540} y={1490} t={t} s={0.6} />
    <FireGlow x={540} y={1460} r={600} t={t} o={0.55} id="b13a" />
    <Label x={540} y={1180} text="ночь 6" size={44} color={C.red} o={at6(f)} />
  </g></Svg>);
  if (shot === 1) return (<Svg><g transform={push(1150)}>
    {camp(t)}
    <MaxCharacter t={t} x={660} y={1330} s={0.55} light={{ side: -1, top: true, rim: RIM_WARM }}
      armL={{ e: [-300, -330], h: [-330, -170], hand: "flat", rot: -30 }} armR={{ e: [260, -310], h: [230, -110], hand: "flat", rot: 20 }}
      legL={{ k: [-300, 10], a: [70, 50] }} legR={{ k: [300, 10], a: [-60, 70] }}
      head={{ t, turn: -0.4, look: [-0.8, 0.25], lid: 0.15, squint: 0, tired: 0.6, brow: 0.3 }} />
  </g></Svg>);
  if (shot === 2) return (<>
    <div style={{ position: "absolute", inset: 0, filter: "blur(9px)", transform: "scale(1.06)" }}><svg viewBox="0 0 1080 1920" width={1080} height={1920}>{camp(t)}</svg></div>
    <Svg><g transform={push(700, 0.05)}>
      <g transform="translate(540 640) scale(3.3)"><MaxBust head={{ t, lid: 0.1, squint: 0, look: [0.6, -0.2], brow: 0.2, tired: 0.5, turn: 0.2 }} light={{ side: -1, top: true, rim: RIM_WARM, warm: "#F59E0B", warmSide: -1 }} /></g>
      <FireGlow x={0} y={900} r={900} t={t} o={0.45} id="b13c" />
    </g></Svg>
  </>);
  if (shot === 3) return (<Svg><g transform={push(900, 0.06)}>
    <DuskSky t={t} night />
    <Sea t={t} y={920} sunX={800} bottom={1920} />
    <rect x={0} y={900} width={1080} height={1020} fill="#060A14" opacity={0.4} />
    <g transform="translate(700 930)"><circle r={8 + 3 * Math.sin(t * 4)} fill="#F59E0B" /><circle r={30} fill="#F59E0B" opacity={0.2} /></g>
    <Callout x={700} y={930} tx={600} ty={700} text="ЛОДКА · УТРОМ" p={at6(f)} size={34} color="#F4EFE6" />
  </g></Svg>);
  return (<Svg><g transform={push(900, 0.04)}>
    {camp(t)}
    <rect x={0} y={0} width={1080} height={1920} fill="#060A14" opacity={0.35} />
    <g transform="translate(540 820)">
      <rect x={-330} y={-60} width={660} height={120} rx={14} fill="#1F2328" stroke={INKC} strokeWidth={4} />
      <rect x={-322} y={-52} width={644} height={104} rx={10} fill="none" stroke={C.red} strokeWidth={3} />
      <text x={0} y={22} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={58} fill={C.red} letterSpacing={-1}>{tr("ОСТАЛОСЬ 12 ЧАСОВ")}</text>
      <rect x={-330} y={90} width={660} height={40} rx={20} fill="#15181C" stroke={INKC} strokeWidth={3} />
      <rect x={-324} y={96} width={648 * 0.93 * io(clamp(f * 1.5))} height={28} rx={14} fill="#4D9A5A" />
      <text x={0} y={190} textAnchor="middle" fontFamily={FONT} fontWeight={800} fontSize={34} fill="#F4EFE6">{tr("ДЕНЬ 6 ИЗ 7")} · {Math.round(93 * io(clamp(f * 1.5)))}%</text>
    </g>
  </g></Svg>);
};
const at6 = (f: number) => io(clamp((f - 0.15) / 0.35));
const sitArms = (t: number, mode: "fire" | "storm") => ({
  armR: { e: [260, -310] as [number, number], h: [230, -110] as [number, number], hand: "flat" as const, rot: 20 },
  armL: mode === "fire"
    ? { e: [-330, -330] as [number, number], h: [-470, -470] as [number, number], hand: "grip" as const, rot: 0, item: <g transform="rotate(-60)"><path d="M-6 -60 L6 -60 L6 330 L-6 330 Z" fill="#6B4A2D" stroke={INKC} strokeWidth={2.5} /><path d="M-44 300 C-44 260 44 260 44 300 C44 340 -44 340 -44 300 Z" fill="#7A3E22" stroke={INKC} strokeWidth={3} /><path d="M-30 290 l60 0 M-30 310 l60 0" stroke="#3a1a0e" strokeWidth={3} /></g> }
    : { e: [-260, -320] as [number, number], h: [-250, -110] as [number, number], hand: "flat" as const, rot: -20 },
});
// 14. ТРОПИЧЕСКИЙ ЛИВЕНЬ — 4 картинки: первые капли у костра → молния над джунглями → дождь бьёт в огонь → костёр потух
const NightCamp: React.FC<{ t: number; out: number; seed?: number }> = ({ t, out, seed = 97 }) => (
  <g>
    <DuskSky t={t} night />
    <g opacity={0.85}><DeepRainforestBg y1={1240} t={t} seed={seed} warmX={300} /></g>
    <ForestFloorCamp y0={1180} warmX={300} seed={21} />
    <rect x={0} y={0} width={1080} height={1920} fill="#060A14" opacity={0.45 + 0.3 * out} />
    <Fire x={300} y={1300} t={t} s={1.1} out={out} />
    <FireGlow x={300} y={1260} r={760} t={t} o={0.6 * (1 - out)} id={`nc${seed}`} />
  </g>
);
export const S14: React.FC<SP> = ({ t, len }) => {
  const N = Math.max(3, Math.round(len)), shot = Math.min(N - 1, Math.floor((t / len) * N)), f = clamp((t / len) * N - shot);
  const push = (cy: number, a = 0.05) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  const tilt = (c: React.ReactNode) => <div style={{ position: "absolute", inset: 0, transform: "rotate(-4deg) scale(1.1)" }}>{c}</div>;
  const maxSit = (head: object) => (
    <MaxCharacter t={t} x={660} y={1330} s={0.55} tremble={shot >= 2 ? 1.2 : 0.3} light={{ side: -1, top: true, rim: shot >= 3 ? RIM_COLD : RIM_WARM }}
      armL={{ e: [-300, -330], h: [-330, -170], hand: "flat", rot: -30 }} armR={{ e: [260, -310], h: [230, -110], hand: "flat", rot: 20 }}
      legL={{ k: [-300, 10], a: [70, 50] }} legR={{ k: [300, 10], a: [-60, 70] }} head={{ t, ...head }} />
  );
  if (shot === 0) return tilt(<Svg><g transform={push(1150)}>
    <NightCamp t={t} out={0} />
    {maxSit({ turn: 0.2, look: [0.2, -0.8], lid: 0.08, squint: 0, brow: -0.4 })}
    <Rain t={t} n={30 + Math.round(60 * f)} o={0.5} slant={0.3} />
  </g></Svg>);
  if (shot === 1) {
    const fl = f > 0.15 && f < 0.45 ? 1 - (f - 0.15) / 0.3 : 0;
    return (<>{tilt(<Svg><g transform={push(900)}>
      <DuskSky t={t} night />
      <path d={"M0 1100 " + Array.from({ length: 28 }, (_, i) => `L${i * 40} ${980 - 70 * Math.abs(Math.sin(i * 1.7)) - 30 * rnd(i + 700)}`).join(" ") + " L1080 1000 L1080 1920 L0 1920 Z"} fill="#05080C" />
      <rect x={0} y={0} width={1080} height={1000} fill="#2A3442" opacity={0.6} />
      <path d="M640 0 L600 180 L660 200 L560 420 L620 430 L520 700" fill="none" stroke="#EAF2FF" strokeWidth={10} strokeLinejoin="round" opacity={fl > 0 ? 1 : 0} />
      <path d="M640 0 L600 180 L660 200 L560 420 L620 430 L520 700" fill="none" stroke="#9FC3FF" strokeWidth={30} strokeLinejoin="round" opacity={fl * 0.5} />
      <Rain t={t} n={160} o={0.7} slant={0.35} />
    </g></Svg>)}
      <div style={{ position: "absolute", inset: 0, background: "#EAF2FF", opacity: fl * 0.7, pointerEvents: "none" }} />
    </>);
  }
  if (shot === 2) {
    const out = 0.2 + 0.6 * io(f);
    return tilt(<Svg><g transform={`translate(300 1300) scale(${2.4 + 0.1 * f}) translate(-300 -1300) translate(240 -250)`}>
      <NightCamp t={t} out={out} />
      {Array.from({ length: 6 }, (_, i) => { const ph = (t * 0.9 + i / 6) % 1; return <path key={i} d={`M${250 + i * 20} ${1260 - ph * 260} q-14 -26 0 -52 q14 -26 0 -52`} fill="none" stroke="rgba(220,225,230,0.5)" strokeWidth={10} opacity={(1 - ph) * out} />; })}
      {Array.from({ length: 12 }, (_, i) => { const ph = (t * 2 + i / 12) % 1; return <ellipse key={i} cx={220 + rnd(i + 900) * 160} cy={1300} rx={ph * 20} ry={ph * 6} fill="none" stroke="rgba(200,215,230,0.7)" strokeWidth={2} opacity={1 - ph} />; })}
      <Rain t={t} n={120} o={0.6} slant={0.3} />
    </g></Svg>);
  }
  return tilt(<Svg><g transform={push(1150)}>
    <NightCamp t={t} out={1} />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M${290 + i * 14} 1280 C${260 + i * 10} 1200 ${330 + i * 10} 1140 ${300 + i * 12} 1040`} fill="none" stroke="rgba(220,225,230,0.4)" strokeWidth={16} strokeLinecap="round" transform={`translate(${6 * noise(t + i)} ${-((t * 50 + i * 25) % 70)})`} />)}
    {maxSit({ turn: -0.3, look: [-0.6, 0.3], lid: 0.1, squint: 0.1, brow: 0.6, mouth: "closed", lipTremble: 1, sweat: 0.6 })}
    <Rain t={t} n={140} o={0.65} slant={0.3} />
    <rect x={0} y={0} width={1080} height={1920} fill="#0A1A2E" opacity={0.3} style={{ mixBlendMode: "color" }} />
  </g></Svg>);
};

// 15. УКУС В ТЕМНОТЕ — 4 картинки: тьма и дождь → шаг к камням → из-под камня бросок → укус в щиколотку
// старый плоский Leg — только для тусклого фона финала (S17, утверждён)
const Leg: React.FC<{ ly: number; bite: number }> = ({ ly, bite }) => (
  <g transform={`translate(0 ${ly})`}>
    <path d="M520 340 L700 340 L690 980 L530 980 Z" fill={MAX.pants} {...KL} />
    <Hatch d="M520 340 L700 340 L690 980 L530 980 Z" step={12} angle={-20} o={0.3} box={[510, 330, 200, 660]} />
    <path d="M540 520 C580 540 640 530 690 510 M536 760 C590 780 650 770 694 750" fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={4} />
    <path d="M700 340 L690 980" stroke={RIM_COLD} strokeWidth={5} />
    <path d="M532 980 L690 980 L688 1032 L534 1032 Z" fill={MAX.skin} {...K} />
    <path d="M600 982 L690 982 L688 1032 L600 1032 Z" fill="#0B0D10" opacity={0.5} />
    <path d="M520 1030 L704 1030 L716 1160 C760 1170 800 1180 800 1210 L800 1232 L470 1232 L470 1170 C480 1120 500 1080 520 1030 Z" fill={MAX.boot} {...KL} />
    <path d="M470 1214 L800 1214 L800 1240 L470 1240 Z" fill={MAX.sole} {...K} />
    {[0, 1, 2, 3].map((i) => <path key={i} d={`M${560 + i * 30} ${1060 + i * 26} l60 -10`} stroke="#8A7A62" strokeWidth={4} strokeLinecap="round" />)}
    {bite >= 1 && <g><circle cx={548} cy={1006} r={7} fill="#6A0F18" /><circle cx={576} cy={1010} r={7} fill="#6A0F18" /><path d="M548 1013 l-2 20 M576 1017 l1 16" stroke="#8A1C24" strokeWidth={4} strokeLinecap="round" /></g>}
  </g>
);
const DarkRocks: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <rect x={0} y={0} width={1080} height={1920} fill="#05070A" />
    <Stone x={240} y={1290} w={560} h={240} light={RIM_COLD} />
    <Stone x={860} y={1300} w={520} h={200} light={RIM_COLD} />
    <path d="M0 1320 C300 1300 700 1310 1080 1330 L1080 1920 L0 1920 Z" fill="#0B0E12" />
    {Array.from({ length: 14 }, (_, i) => { const ph = (t * 1.5 + rnd(i)) % 1; return <ellipse key={i} cx={rnd(i + 4) * 1080} cy={1340 + rnd(i + 6) * 300} rx={ph * 30} ry={ph * 8} fill="none" stroke="rgba(180,200,220,0.5)" strokeWidth={2} opacity={1 - ph} />; })}
  </g>
);
export const S15: React.FC<SP> = ({ t, len }) => {
  const N = Math.max(3, Math.round(len)), shot = Math.min(N - 1, Math.floor((t / len) * N)), f = clamp((t / len) * N - shot);
  const tilt = (c: React.ReactNode) => <div style={{ position: "absolute", inset: 0, transform: "rotate(-4deg) scale(1.08)" }}>{c}</div>;
  const vig = <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 55% 45% at 56% 52%, transparent 40%, rgba(3,4,7,0.9) 100%)" }} />;
  if (shot === 0) return (<>
    {tilt(<Svg><DuskSky t={t} night /><rect x={0} y={0} width={1080} height={1920} fill="#020306" opacity={0.75} />
      <g transform={`translate(540 ${1180 - 30 * f}) scale(0.95)`}><MaxBack t={t} light={{ side: 1, rim: RIM_COLD }} full /></g>
      <Rain t={t} n={140} o={0.55} slant={0.3} /></Svg>)}
    {vig}
  </>);
  // кадры 2–4: <CrawlingViperAttack /> по мокрому камню + <AnatomicalLegBoot />
  const phase = shot === 1 ? "crawl" : shot === 2 ? "strike" : "recoil";
  const k = shot === 1 ? io(clamp(f / 0.85)) : shot === 2 ? clamp(f / 0.12) : io(clamp(f / 0.4));
  const hit = shot === 2 && f >= 0.12;
  const flash = shot === 2 && f > 0.12 && f < 0.42 ? 0.6 * (1 - (f - 0.12) / 0.3) : 0;
  const cam = shot === 2 ? "translate(540 880) scale(1.7) translate(-573 -1050)" : `translate(540 ${960 + STAGE_DY}) scale(${shot === 3 ? 1 + 0.05 * f : 1}) translate(-540 -960)`;
  const tiltPt = ([x, y]: [number, number]): [number, number] => { const r = (-4 * Math.PI) / 180, dx = x - 540, dy = y - 960; return [540 + 1.08 * (dx * Math.cos(r) - dy * Math.sin(r)), 960 + 1.08 * (dx * Math.sin(r) + dy * Math.cos(r))]; };
  const sc = 1 + 0.05 * f, anc = tiltPt([540 + (LEG_ANKLE[0] - 540) * sc, 960 + STAGE_DY + (LEG_ANKLE[1] - 960) * sc]);
  return (<>
    {tilt(<Svg><g transform={cam}>
      <ViperStage uid="s15st" t={t} />
      <AnatomicalLegBoot uid="s15lg" bite={shot === 3 ? 1 : hit ? 0.7 : 0} trickle={shot === 3 ? 0.35 + 0.65 * io(f) : 0.15} t={t} />
      <CrawlingViperAttack uid="s15vp" phase={phase} k={k} t={t} />
      {hit && [0, 1, 2, 3, 4].map((i) => { const q = clamp((f - 0.12) / 0.35); return <circle key={i} cx={566 - q * (20 + 30 * rnd(i))} cy={1030 - q * (30 + 40 * rnd(i + 9)) + q * q * 60} r={3 + 2 * rnd(i + 2)} fill={C.red} opacity={1 - q} />; })}
    </g>
      <Rain t={t} n={80} o={0.45} slant={0.3} />
    </Svg>)}
    {vig}
    <div style={{ position: "absolute", inset: 0, background: C.red, opacity: flash, pointerEvents: "none" }} />
    {shot === 3 && <Svg grit={false}><Callout x={anc[0]} y={anc[1]} tx={690} ty={760} text="ЩИКОЛОТКА" p={io(clamp((f - 0.3) / 0.4))} color={C.red} size={40} line="#E8EEF4" /></Svg>}
  </>);
};

// 16. 1 000 000 ₽ или ЖИЗНЬ — 5 картинок: отёк → яд по лимфе (вид сверху) → лицо → рация в грязи → палец над SOS
export const S16: React.FC<SP> = ({ t, len }) => {
  const N = Math.max(4, Math.round(len)), shot = Math.min(N - 1, Math.floor((t / len) * N)), f = clamp((t / len) * N - shot);
  const push = (cy: number, a = 0.05) => `translate(540 ${cy}) scale(${1 + a * f}) translate(-540 -${cy})`;
  if (shot === 0) {
    // <AnatomicalLegBoot swell> — щиколотка +28 %, глянец, воспаление внутри кожи, лимфа под штанину
    const sw = 0.3 + 0.7 * io(clamp(f / 0.8)), sc = 1 + 0.08 * f;
    const [ax, ay] = swellPt(LEG_ANKLE[0] + 6, LEG_ANKLE[1], sw);
    return (<Svg><g transform={push(1000, 0.08)}><g transform={`translate(0 ${STAGE_DY})`}>
      <ViperStage uid="s16st" t={t} />
      <AnatomicalLegBoot uid="s16lg" swell={sw} bite={1} trickle={1} t={t} />
    </g>
      <Rain t={t} n={70} o={0.4} slant={0.3} />
    </g>
      <Callout x={540 + (ax - 540) * sc} y={1000 + (ay + STAGE_DY - 1000) * sc} tx={740} ty={720} text="ОТЁК" p={io(clamp((f - 0.3) / 0.4))} color={C.red} size={44} line="#E8EEF4" />
    </Svg>);
  }
  if (shot === 1) {
    const poison = 0.3 + 0.7 * io(f);
    return (<Svg><g transform={push(930)}>
      <GroundTop t={t} seed={43} />
      <rect x={0} y={0} width={1080} height={1920} fill="#060A14" opacity={0.5} />
      <MaxCharacter t={t} x={560} y={930} s={0.47} rot={-24} legsFront={false} poison={poison} tremble={1} light={{ side: 1, rim: RIM_COLD }}
        armL={{ e: [-330, -300], h: [-380, -60], hand: "flat" }} armR={{ e: [360, -300], h: [420, -40], hand: "flat" }}
        legL={{ k: [-130, 380], a: [-170, 760] }} legR={{ k: [130, 380], a: [190, 760] }}
        head={{ t, mouth: "grit", veins: 0.9, tired: 1, sweat: 1, lid: 0.3, brow: 0.9, look: [0.6, 0.3] }} />
      <Rain t={t} n={70} o={0.45} slant={0.05} />
    </g>
      <Callout x={700} y={1120} tx={640} ty={480} text="ЯД ПО ЛИМФЕ" p={io(clamp((f - 0.2) / 0.4))} color={C.red} size={34} />
    </Svg>);
  }
  if (shot === 2) return (<>
    <div style={{ position: "absolute", inset: 0, filter: "blur(10px)", transform: "scale(1.06)" }}><svg viewBox="0 0 1080 1920" width={1080} height={1920}><DarkRocks t={t} /></svg></div>
    <Svg><g transform={push(700, 0.06)}>
      <g transform="translate(540 660) scale(3.3)"><MaxBust head={{ t, lid: 0.25, squint: 0.4, look: [0.5, 0.5], brow: 0.95, tired: 1, sweat: 1, veins: 0.9, mouth: "closed", lipTremble: 1, gaunt: 0.7 }} light={{ side: 1, top: true, rim: RIM_COLD }} /></g>
      <Rain t={t} n={90} o={0.5} slant={0.2} />
    </g></Svg>
    <Vignette o={0.8} inner={45} />
  </>);
  if (shot === 3) return (<Svg><g transform={push(1000, 0.08)}>
    <GroundTop t={t} seed={45} />
    <rect x={0} y={0} width={1080} height={1920} fill="#060A14" opacity={0.55} />
    <g transform="translate(560 980) rotate(-18)"><Radio t={t} s={2.4} /></g>
    <FireGlow x={560} y={1110} r={300} t={t} o={0.35 + 0.25 * Math.sin(t * 6)} id="sos16" />
    <Rain t={t} n={90} o={0.5} slant={0.1} />
  </g></Svg>);
  const hov: [number, number] = [6 * noise(t * 3, 1), 4 * noise(t * 3, 5)];
  return (<Svg><g transform={push(1000, 0.06)}>
    <GroundTop t={t} seed={45} />
    <rect x={0} y={0} width={1080} height={1920} fill="#060A14" opacity={0.55} />
    <g transform="translate(560 960) rotate(-6)"><Radio t={t} s={3.0} /></g>
    <g transform={`translate(${hov[0]} ${hov[1]})`}><ArmIn from={[1080, 1990]} to={[700, 1250]} hand="point" s={1.8} dark={0.45} rim={RIM_COLD} /></g>
    <Rain t={t} n={70} o={0.45} slant={0.3} />
  </g></Svg>);
};

// 17. Финал: затемнённые картинки под вопросом — SOS → миллион → лицо → укус → рассвет с лодкой → чёрный
export const S17: React.FC<SP> = ({ t, len }) => {
  const N = Math.max(5, Math.round(len)), shot = Math.min(N - 1, Math.floor((t / len) * N)), f = clamp((t / len) * N - shot);
  const ids = ["sos", "money", "face", "bite", "dawn", "split", "black"];
  const id = ids[Math.min(ids.length - 1, Math.floor((shot / N) * ids.length))];
  const push = `translate(540 960) scale(${1 + 0.04 * f}) translate(-540 -960)`;
  const dim = <rect x={0} y={0} width={1080} height={1920} fill="#000" opacity={0.62} />;
  if (id === "black") return null;
  return (<Svg grit={false}><g transform={push}>
    {id === "sos" && <g><GroundTop t={t} seed={45} /><g transform="translate(540 1000) rotate(-6)"><Radio t={t} s={3.2} /></g><FireGlow x={540} y={1180} r={360} t={t} o={0.5} id="f17a" /></g>}
    {id === "money" && <g><rect x={0} y={0} width={1080} height={1920} fill="#0B0908" /><g transform="translate(540 1300) scale(1.4) translate(-540 -1300)"><Money k={1} y={1300} /></g><Embers t={t} x={540} y={1500} w={800} n={30} /></g>}
    {id === "face" && <g><rect x={0} y={0} width={1080} height={1920} fill="#05070A" /><g transform="translate(540 1200) scale(3.2)"><MaxBust head={{ t, lid: 0.2, squint: 0.4, look: [0, 0.2], brow: 0.95, tired: 1, sweat: 1, veins: 0.9, mouth: "closed", lipTremble: 1 }} light={{ side: 1, top: true, rim: RIM_COLD }} /></g></g>}
    {id === "bite" && <g><DarkRocks t={t} /><Leg ly={0} bite={1} /></g>}
    {id === "dawn" && <g><DawnBeach t={t} /><Boat x={780} y={760} s={0.5} t={t} /></g>}
    {id === "split" && <g>
      <rect x={0} y={0} width={540} height={1920} fill="#2A0A0A" /><rect x={540} y={0} width={540} height={1920} fill="#0A1420" />
      <g transform="translate(270 1300) rotate(-6)"><Radio t={t} s={2} /></g>
      <g transform="translate(810 1300)"><circle r={90} fill="#F7C27A" opacity={0.8} /><path d="M-200 60 L200 60" stroke="#F2B36A" strokeWidth={6} /></g>
      <path d="M540 0 L540 1920" stroke="#F4EFE6" strokeWidth={6} />
    </g>}
    {dim}
  </g></Svg>);
};
