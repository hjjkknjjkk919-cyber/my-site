import React from "react";
import { K, KS, KL, RIM_COLD } from "../components/art/Max";

/**
 * Крупные планы SURVIVAL2 (биты 15–16, понадобятся в SURVIVAL2_PART2):
 *  <AnatomicalLegBoot />   — анатомическая голень в профиль + трекинговый ботинок на мокром камне, отёк через swell.
 *  <ViperStage />          — мокрая каменная плита, валун с тёмной щелью слева, лужа, рябь от дождя.
 *  <CrawlingViperAttack /> — гадюка ползёт ПО поверхности (контактная тень), бросок 120 мс, отскок.
 * Все координаты «нативные» (кадр 1080×1920), сцену сдвигаем на STAGE_DY, чтобы действие было выше субтитров.
 */
const INK = "#1A1817";
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const sm = (k: number) => { const x = clamp(k); return x * x * (3 - 2 * x); };
const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
export type Pt = [number, number];
const rot = ([x, y]: Pt, deg: number): Pt => { const r = (deg * Math.PI) / 180, c = Math.cos(r), s = Math.sin(r); return [x * c - y * s, x * s + y * c]; };
const add = (a: Pt, b: Pt): Pt => [a[0] + b[0], a[1] + b[1]];
const sub = (a: Pt, b: Pt): Pt => [a[0] - b[0], a[1] - b[1]];
const mul = (a: Pt, k: number): Pt => [a[0] * k, a[1] * k];
const lp = (a: Pt, b: Pt, k: number): Pt => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
const dir = (deg: number): Pt => rot([1, 0], deg);
/** Применяет f ко всем парам «x,y» в пути (только абсолютные команды). */
const mapD = (d: string, f: (x: number, y: number) => Pt) =>
  d.replace(/(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)/g, (_m, a, b) => { const [x, y] = f(+a, +b); return `${x.toFixed(1)},${y.toFixed(1)}`; });

export const LEG = { pants: "#1E242B", cuff: "#262E37", skin: "#B88E6B", skinMid: "#7A5940", boot: "#3D2E24", bootDark: "#2A1F18", sole: "#141618", deep: "#0B0D10", wet: "#68A6D8", blood: "#EF4444" };
/** Сдвиг сцены вверх: щиколотка ≈ y 950, змея над зоной субтитров. */
export const STAGE_DY = -110;
/** Две точки клыков (латеральная щиколотка, над лодыжкой, у ахилла). */
export const LEG_BITE: Pt[] = [[562, 1038], [584, 1031]];
/** Куда указывает выноска «ЩИКОЛОТКА»/«ОТЁК» — открытая кожа рядом с укусом. */
export const LEG_ANKLE: Pt = [612, 1058];
const SW_CX = 590;
/** Отёк: расширение по X до +28 % в зоне щиколотки/ахилла (y 870 → 1000 → ботинок). */
export const swellPt = (x: number, y: number, sw: number): Pt => [SW_CX + (x - SW_CX) * (1 + 0.28 * clamp(sw) * sm((y - 870) / 130)), y];

const SKIN_D = "M458,834 C452,900 490,960 528,1010 C540,1030 536,1062 522,1082 C512,1094 506,1100 505,1106 L690,1114 C676,1086 660,1062 656,1030 L686,834 Z";
const PANTS_D = "M470,-40 C440,200 420,420 438,620 C446,700 452,760 456,800 L690,800 C694,600 700,300 708,-40 Z";
const BOOT_D = "M505,1100 C540,1106 640,1112 688,1112 C720,1116 760,1130 800,1142 C850,1156 900,1166 918,1192 C926,1210 920,1228 905,1232 L492,1232 C480,1200 482,1140 505,1100 Z";

export const AnatomicalLegBoot: React.FC<{ uid?: string; swell?: number; bite?: number; trickle?: number; t?: number }> = ({ uid = "alb", swell = 0, bite = 0, trickle = 1, t = 0 }) => {
  const sw = clamp(swell);
  const S = (x: number, y: number) => swellPt(x, y, sw);
  const m = (d: string) => mapD(d, S);
  const skin = m(SKIN_D);
  const [xb] = S(505, 1106), [xf] = S(690, 1114);
  const roll = sw > 0.02 ? `M${xb + 2},1092 C${xb - 10},1112 ${xb + 4},${1122 + 10 * sw} ${xb + 40},${1124 + 8 * sw} C${(xb + xf) / 2},${1132 + 10 * sw} ${xf - 40},${1134 + 8 * sw} ${xf - 8},${1126 + 5 * sw} C${xf + 8},1120 ${xf + 6},1104 ${xf - 6},1094 Z` : "";
  const b = LEG_BITE.map(([x, y]) => S(x, y));
  const bc: Pt = mul(add(b[0], b[1]), 0.5);
  const infR = sw > 0 ? 46 + 74 * sw : 48;
  const infO = sw > 0 ? 0.35 + 0.65 * sw : 0.85 * clamp(bite);
  const lace = (i: number): Pt => [704 + 34 * i, 1118 + 10 * i];
  return (
    <g>
      <defs>
        <clipPath id={`${uid}-skin`}><path d={skin} />{roll && <path d={roll} />}</clipPath>
        <clipPath id={`${uid}-boot`}><path d={BOOT_D} /></clipPath>
        <clipPath id={`${uid}-pants`}><path d={PANTS_D} /></clipPath>
        <radialGradient id={`${uid}-inf`} gradientUnits="userSpaceOnUse" cx={bc[0]} cy={bc[1]} r={infR}>
          {sw > 0 ? (<>
            <stop offset="0" stopColor="#5C232E" stopOpacity={1} />
            <stop offset="0.3" stopColor="#6E2840" stopOpacity={0.95} />
            <stop offset="0.62" stopColor="#9E3B3B" stopOpacity={0.8} />
            <stop offset="1" stopColor="#B88E6B" stopOpacity={0} />
          </>) : (<>
            <stop offset="0" stopColor="#9E3B3B" stopOpacity={0.95} />
            <stop offset="0.55" stopColor="#C0605A" stopOpacity={0.5} />
            <stop offset="1" stopColor="#B88E6B" stopOpacity={0} />
          </>)}
        </radialGradient>
        <linearGradient id={`${uid}-refl`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#3D2E24" stopOpacity={0.45} /><stop offset="1" stopColor="#3D2E24" stopOpacity={0} />
        </linearGradient>
      </defs>
      {/* контакт подошвы с мокрым камнем + отражение */}
      <rect x={480} y={1262} width={440} height={46} fill={`url(#${uid}-refl)`} />
      <ellipse cx={700} cy={1260} rx={250} ry={11} fill="#000" opacity={0.85} />

      {/* ---- БОТИНОК ---- */}
      <path d={BOOT_D} fill={LEG.boot} />
      <g clipPath={`url(#${uid}-boot)`}>
        <path d="M470,1090 L560,1100 C550,1150 556,1200 568,1240 L470,1240 Z" fill={LEG.deep} opacity={0.72} />
        <path d="M560,1210 C680,1214 800,1214 930,1206 L930,1240 L470,1240 Z" fill={LEG.deep} opacity={0.45} />
        <path d="M840,1150 C880,1160 915,1175 918,1195 C924,1215 918,1228 905,1232 L830,1232 C820,1200 822,1170 840,1150 Z" fill={LEG.bootDark} {...KS} />
        <path d="M540,1104 C530,1150 534,1200 546,1232" fill="none" stroke="#1E1610" strokeWidth={4} />
        <path d="M512,1116 C560,1122 640,1126 690,1126" fill="none" stroke="#8A6E52" strokeWidth={2} strokeDasharray="6 6" />
        <path d="M600,1148 C650,1154 700,1162 760,1174" fill="none" stroke="rgba(170,205,235,0.32)" strokeWidth={5} strokeLinecap="round" />
        <path d="M700,1120 C760,1132 840,1150 900,1172 C914,1180 920,1190 920,1200" fill="none" stroke={LEG.wet} strokeWidth={5} opacity={0.85} />
      </g>
      <path d={BOOT_D} fill="none" {...KL} />
      {/* рифлёная подошва */}
      <path d="M478,1230 L922,1230 C931,1238 930,1252 920,1258 L486,1258 C474,1252 474,1238 478,1230 Z" fill={LEG.sole} {...KS} />
      <path d="M484,1233 L918,1233" stroke="#2E3236" strokeWidth={5} />
      {Array.from({ length: 12 }, (_, i) => <rect key={i} x={492 + i * 35} y={1254} width={20} height={9} rx={2} fill={LEG.sole} />)}

      {/* ---- КОЖА: голень → ахилл → щиколотка ---- */}
      <path d={skin} fill={LEG.skin} />
      {roll && <path d={roll} fill={LEG.skin} />}
      <g clipPath={`url(#${uid}-skin)`}>
        <path d={m("M430,826 L520,826 C524,900 552,960 566,1010 C574,1046 566,1088 556,1140 L430,1140 Z")} fill={LEG.skinMid} opacity={0.8} />
        <path d={m("M430,826 L474,826 C476,900 506,960 534,1006 C548,1032 548,1070 530,1140 L430,1140 Z")} fill={LEG.deep} opacity={0.55} />
        {/* сухожилие + лодыжка */}
        <path d={m("M512,900 C530,960 548,1000 556,1050")} fill="none" stroke="#6A4A34" strokeWidth={6} opacity={0.7} strokeLinecap="round" />
        <path d={m("M522,896 C540,950 556,996 566,1040")} fill="none" stroke="#D2A983" strokeWidth={3} opacity={0.6} strokeLinecap="round" />
        <ellipse cx={S(594, 1062)[0]} cy={1062} rx={22 * (1 + 0.28 * sw)} ry={26} fill="#C79C78" opacity={0.55} />
        <path d={m("M574,1058 C576,1042 598,1036 612,1048")} fill="none" stroke="#E4C29C" strokeWidth={5} strokeLinecap="round" />
        <path d={m("M616,1066 C614,1086 596,1094 578,1086")} fill="none" stroke="#6E4E38" strokeWidth={5} strokeLinecap="round" />
        {/* воспаление внутри кожи */}
        {sw > 0.05 && <rect x={300} y={900} width={600} height={260} fill="#6B2A45" opacity={0.22 * sw} />}
        {infO > 0.01 && <rect x={300} y={800} width={600} height={360} fill={`url(#${uid}-inf)`} opacity={infO} />}
        {/* лимфа/сосуды ползут вверх под штанину */}
        {sw > 0.05 && [
          "M566,1024 C552,996 562,960 546,930 C536,906 544,884 538,860", "M582,1018 C600,990 590,960 604,930 C612,906 604,882 610,856", "M574,1004 C582,972 566,946 576,916 C582,892 574,872 580,852",
          "M552,990 C540,960 530,930 520,900", "M596,980 C610,950 626,930 636,900",
        ].map((d, i) => { const L = 220; return <path key={i} d={m(d)} fill="none" stroke="#3E1426" strokeWidth={i < 3 ? 3.2 : 2.2} strokeLinecap="round" opacity={0.6} strokeDasharray={L} strokeDashoffset={L * (1 - clamp(sw * 1.3 - i * 0.08))} />; })}
        {/* холодный мокрый блик по передней кромке (большеберцовая) */}
        <path d={m("M686,834 L656,1030 C660,1062 676,1086 690,1114")} fill="none" stroke={LEG.wet} strokeWidth={8} opacity={0.9} />
        <path d={m("M646,870 L636,960")} fill="none" stroke="rgba(225,238,255,0.6)" strokeWidth={4} strokeLinecap="round" />
        <path d={m("M628,982 L622,1012")} fill="none" stroke="rgba(225,238,255,0.55)" strokeWidth={3.5} strokeLinecap="round" />
        {sw > 0.05 && <path d={m("M620,960 C640,990 648,1030 640,1076")} fill="none" stroke="rgba(255,236,236,0.65)" strokeWidth={6} strokeLinecap="round" opacity={sw} />}
        {sw > 0.05 && <path d={m("M548,1000 C556,1030 558,1060 552,1090")} fill="none" stroke="rgba(255,236,236,0.4)" strokeWidth={4} strokeLinecap="round" opacity={sw} />}
        {[[630, 1000], [602, 930], [548, 968], [640, 1080]].map(([x, y], i) => { const [px] = S(x, y); const dy = ((t * 0.6 + rnd(i)) % 1) * 16; return <g key={i}><ellipse cx={px} cy={y + dy} rx={4} ry={5} fill="rgba(200,225,250,0.55)" /><circle cx={px - 1.5} cy={y + dy - 2} r={1.4} fill="#fff" /></g>; })}
        {/* тень под отворотом штанины */}
        <path d="M430,826 C520,850 620,850 710,826 L710,876 C620,896 520,896 430,876 Z" fill={LEG.deep} opacity={0.6} />
        {/* следы клыков */}
        {bite > 0 && b.map(([x, y], i) => (
          <g key={i}>
            <path d={`M${x},${y + 5} C${x - 3 + i * 2},${y + 18 * trickle} ${x + 2},${y + 30 * trickle} ${x - 1 + i},${y + 6 + 40 * trickle}`} fill="none" stroke="#7A1018" strokeWidth={5.5} strokeLinecap="round" opacity={clamp(bite)} />
            <path d={`M${x},${y + 5} C${x - 3 + i * 2},${y + 18 * trickle} ${x + 2},${y + 30 * trickle} ${x - 1 + i},${y + 6 + 40 * trickle}`} fill="none" stroke={LEG.blood} strokeWidth={3} strokeLinecap="round" opacity={clamp(bite)} />
            <circle cx={x} cy={y} r={7} fill={LEG.blood} stroke="#5A0A10" strokeWidth={2} opacity={clamp(bite)} />
            <circle cx={x} cy={y} r={2.8} fill="#3A0508" opacity={clamp(bite)} />
          </g>
        ))}
      </g>
      <path d={skin} fill="none" {...K} />
      {roll && <path d={roll} fill="none" {...KS} />}

      {/* язык ботинка + шнуровка поверх подъёма стопы */}
      <path d="M676,1114 C672,1094 676,1080 690,1076 C706,1074 718,1082 722,1096 L732,1122 Z" fill="#4A382B" {...KS} />
      <path d="M690,1080 C700,1078 712,1084 716,1094" fill="none" stroke={LEG.wet} strokeWidth={3} opacity={0.7} />
      {[0, 1, 2].map((i) => { const a = lace(i), c = lace(i + 1); return <g key={i}><path d={`M${a[0]},${a[1] - 8} L${c[0]},${c[1] + 6} M${a[0]},${a[1] + 6} L${c[0]},${c[1] - 8}`} stroke="#8F7E62" strokeWidth={5} strokeLinecap="round" /><path d={`M${a[0]},${a[1] - 8} L${c[0]},${c[1] + 6}`} stroke="#1A1714" strokeWidth={1.5} opacity={0.5} /></g>; })}
      {[0, 1, 2, 3].map((i) => { const [x, y] = lace(i); return <g key={i}><circle cx={x} cy={y - 8} r={5} fill="#7E7A70" stroke={INK} strokeWidth={2} /><circle cx={x} cy={y + 6} r={5} fill="#5E5A52" stroke={INK} strokeWidth={2} /></g>; })}
      <path d="M700,1104 C686,1090 690,1078 704,1084 C712,1088 708,1100 700,1104 C714,1098 724,1102 720,1112" fill="none" stroke="#8F7E62" strokeWidth={4.5} strokeLinecap="round" />

      {/* ---- ШТАНИНА #1E242B: икроножная выпуклость сзади, прямая кость спереди ---- */}
      <path d={PANTS_D} fill={LEG.pants} />
      <g clipPath={`url(#${uid}-pants)`}>
        <path d="M470,-40 C440,200 420,420 438,620 C446,700 452,760 456,800 L506,800 C494,700 482,500 508,-40 Z" fill={LEG.deep} opacity={0.65} />
        <path d="M450,520 C520,560 600,555 700,520" fill="none" stroke="rgba(0,0,0,0.5)" strokeWidth={5} />
        <path d="M446,680 C530,712 612,708 696,684" fill="none" stroke="rgba(0,0,0,0.5)" strokeWidth={5} />
        <path d="M560,560 C580,610 584,650 578,700" fill="none" stroke="rgba(0,0,0,0.35)" strokeWidth={4} />
        <path d="M708,-40 C700,300 694,600 690,800" fill="none" stroke={LEG.wet} strokeWidth={5} opacity={0.75} />
        <path d="M660,120 C656,300 650,480 646,640" fill="none" stroke="rgba(150,190,225,0.18)" strokeWidth={10} />
      </g>
      <path d={PANTS_D} fill="none" {...KL} />
      {/* подвёрнутый отворот, собранный в складки */}
      <path d="M448,782 C520,770 620,768 698,780 L704,846 C620,862 520,862 444,846 Z" fill={LEG.cuff} {...KL} />
      <path d="M470,800 C520,812 560,812 604,800 M612,832 C640,826 670,826 698,818 M458,834 C488,820 518,822 548,838 M560,790 C590,800 640,800 690,792" fill="none" stroke="rgba(0,0,0,0.55)" strokeWidth={4} strokeLinecap="round" />
      <path d="M450,784 C520,774 620,772 696,782" fill="none" stroke={LEG.wet} strokeWidth={3} opacity={0.55} />
      <path d="M448,786 L446,846" stroke={LEG.deep} strokeWidth={14} opacity={0.6} />
    </g>
  );
};

/* ===================== СЦЕНА: мокрые камни ===================== */
export const ViperStage: React.FC<{ uid?: string; t: number }> = ({ uid = "vs", t }) => (
  <g>
    <defs>
      <linearGradient id={`${uid}-slab`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1B232B" /><stop offset="0.35" stopColor="#10161B" /><stop offset="1" stopColor="#080B0E" /></linearGradient>
      <linearGradient id={`${uid}-bld`} x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#1E262E" /><stop offset="1" stopColor="#0A0D11" /></linearGradient>
      <linearGradient id={`${uid}-fog`} x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#0E151C" stopOpacity={0} /><stop offset="0.6" stopColor="#16212B" stopOpacity={0.55} /><stop offset="1" stopColor="#0E151C" stopOpacity={0} /></linearGradient>
    </defs>
    <rect x={-40} y={-200} width={1160} height={2300} fill="#04060A" />
    <path d="M-40,760 C60,700 140,740 220,680 C300,620 380,700 460,660 C560,610 640,690 760,640 C860,600 960,680 1120,630 L1120,1240 L-40,1240 Z" fill="#070B10" />
    <path d="M-40,980 C120,940 260,990 420,960 C600,930 760,990 920,950 C1000,935 1060,950 1120,940 L1120,1240 L-40,1240 Z" fill="#0A0F14" />
    <rect x={-40} y={900} width={1160} height={320} fill={`url(#${uid}-fog)`} />
    {/* плита, на которой стоит ботинок */}
    <path d="M-40,1236 C200,1210 500,1198 760,1194 C900,1194 1000,1198 1120,1206 L1120,2000 L-40,2000 Z" fill={`url(#${uid}-slab)`} />
    <path d="M-40,1236 C200,1210 500,1198 760,1194 C900,1194 1000,1198 1120,1206" fill="none" stroke={RIM_COLD} strokeWidth={3} opacity={0.45} />
    <ellipse cx={720} cy={1300} rx={320} ry={30} fill={RIM_COLD} opacity={0.08} />
    <ellipse cx={360} cy={1480} rx={300} ry={40} fill={RIM_COLD} opacity={0.05} />
    <path d="M940,1240 C900,1290 930,1340 880,1400 M640,1330 C600,1360 610,1420 560,1470 M1000,1460 C960,1500 990,1560 940,1620" fill="none" stroke="#05080B" strokeWidth={4} strokeLinecap="round" />
    <ellipse cx={850} cy={1330} rx={170} ry={22} fill="#0A1622" stroke="rgba(104,166,216,0.25)" strokeWidth={2} />
    {Array.from({ length: 12 }, (_, i) => { const ph = (t * 1.4 + rnd(i)) % 1; return <ellipse key={i} cx={rnd(i + 3) * 1080} cy={1240 + rnd(i + 7) * 300} rx={ph * 34} ry={ph * 7} fill="none" stroke="rgba(150,190,220,0.5)" strokeWidth={2} opacity={1 - ph} />; })}
    {/* валун слева с тёмной щелью у основания */}
    <path d="M-60,1430 C-50,1260 40,1130 170,1120 C262,1114 324,1200 334,1300 C338,1356 318,1396 296,1412 C200,1356 60,1372 -60,1430 Z" fill={`url(#${uid}-bld)`} {...KL} />
    <path d="M20,1190 C80,1140 200,1108 282,1170" fill="none" stroke={RIM_COLD} strokeWidth={4} opacity={0.5} strokeLinecap="round" />
    <path d="M60,1260 C110,1240 160,1250 200,1280 M120,1320 C170,1300 230,1310 270,1340" fill="none" stroke="rgba(0,0,0,0.5)" strokeWidth={4} />
    <path d="M-60,1440 C40,1376 190,1352 300,1414 C306,1430 296,1446 280,1452 L-60,1458 Z" fill="#000" />
  </g>
);

/* ===================== ГАДЮКА ===================== */
type Seg = [Pt, Pt, Pt, Pt];
const bez = ([p0, p1, p2, p3]: Seg, t: number): Pt => {
  const u = 1 - t;
  return [u * u * u * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t * t * t * p3[0], u * u * u * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t * t * t * p3[1]];
};
const poly = (pts: Pt[]) => pts.map((p, i) => `${i ? "L" : "M"}${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");

const ViperColors = { base: "#5C5243", zig: "#1A1714", belly: "#8C8068", mouth: "#D9788A", throat: "#5A1A2A", eye: "#E0B53A", fang: "#F7F3EA" };

/** Тело: центральная линия из кубических сегментов, сужение к хвосту и шее, зигзаг, мокрые блики, контактная тень. */
const SnakeBody: React.FC<{ uid: string; segs: Seg[]; W: number; groundSegs: number }> = ({ uid, segs, W, groundSegs }) => {
  const per = 26;
  const pts: Pt[] = [];
  segs.forEach((s, i) => { for (let j = i ? 1 : 0; j <= per; j++) pts.push(bez(s, j / per)); });
  const cum: number[] = [0];
  for (let i = 1; i < pts.length; i++) cum.push(cum[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = cum[cum.length - 1] || 1;
  const wf = (s: number) => (s < 0.3 ? 0.12 + 0.88 * sm(s / 0.3) : s > 0.86 ? 1 - 0.3 * sm((s - 0.86) / 0.14) : 1);
  const nrm = pts.map((_, i) => {
    const a = pts[Math.max(0, i - 1)], b = pts[Math.min(pts.length - 1, i + 1)];
    const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
    let n: Pt = [-(b[1] - a[1]) / d, (b[0] - a[0]) / d];
    if (n[1] > 0) n = mul(n, -1); // n смотрит «вверх» по экрану (спина)
    return n;
  });
  const wAt = (i: number) => W * wf(cum[i] / L);
  const left = pts.map((p, i) => add(p, mul(nrm[i], wAt(i) / 2)));
  const right = pts.map((p, i) => sub(p, mul(nrm[i], wAt(i) / 2)));
  const outline = `${poly(left)} ${poly(right.slice().reverse()).replace(/^M/, "L")} Z`;
  const gi = Math.min(pts.length - 1, groundSegs * per);
  const off = (k: number, to = pts.length) => poly(pts.slice(0, to).map((p, i) => add(p, mul(nrm[i], wAt(i) * k))));
  // зигзаг
  const zig: Pt[] = [];
  const step = W * 0.5;
  for (let d = L * 0.06, k = 0; d < L * 0.97; d += step, k++) {
    let i = 1; while (i < cum.length - 1 && cum[i] < d) i++;
    const f = (d - cum[i - 1]) / ((cum[i] - cum[i - 1]) || 1);
    const p = lp(pts[i - 1], pts[i], f), n = nrm[i];
    zig.push(add(p, mul(n, (k % 2 ? 0.2 : -0.2) * W * wf(d / L))));
  }
  return (
    <g>
      <defs>
        <filter id={`${uid}-bl`} x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation={6} /></filter>
        <clipPath id={`${uid}-body`}><path d={outline} /></clipPath>
      </defs>
      {/* контактная тень на мокром камне */}
      {gi > 1 && <path d={poly(pts.slice(0, gi + 1).map((p, i) => [p[0], p[1] + wAt(i) * 0.42] as Pt))} fill="none" stroke="#000" strokeWidth={W * 1.25} strokeLinecap="round" opacity={0.8} filter={`url(#${uid}-bl)`} />}
      {gi > 1 && <path d={poly(pts.slice(0, gi + 1).map((p, i) => [p[0], p[1] + wAt(i) * 0.42] as Pt))} fill="none" stroke="#000" strokeWidth={W * 0.45} strokeLinecap="round" opacity={0.9} />}
      <path d={outline} fill={ViperColors.base} />
      <g clipPath={`url(#${uid}-body)`}>
        <path d={off(-0.34)} fill="none" stroke="#2E271F" strokeWidth={W * 0.42} opacity={0.75} />
        <path d={off(-0.5)} fill="none" stroke={ViperColors.belly} strokeWidth={W * 0.18} opacity={0.7} />
        <path d={poly(zig)} fill="none" stroke={ViperColors.zig} strokeWidth={W * 0.24} strokeLinejoin="miter" strokeMiterlimit={6} />
        <path d={off(0)} fill="none" stroke="rgba(0,0,0,0.22)" strokeWidth={W * 0.85} strokeDasharray="3 8" />
        <path d={off(0.3)} fill="none" stroke="rgba(150,195,230,0.55)" strokeWidth={3} strokeDasharray="10 8" strokeLinecap="round" />
        <path d={off(0.4)} fill="none" stroke={RIM_COLD} strokeWidth={2.5} opacity={0.6} />
      </g>
      <path d={outline} fill="none" {...K} />
    </g>
  );
};

/** Голова гадюки в профиль, смотрит в +x, шея в (0,0). gape 0..1 — пасть до ~120°. */
const GAPE_UP = -40, GAPE_LO = 70, HINGE: Pt = [14, 2];
export const viperFangTip = (gape: number): Pt => add(HINGE, rot(sub([90, 62], HINGE), GAPE_UP * clamp(gape)));
const SnakeHead: React.FC<{ gape: number; tongue?: number }> = ({ gape, tongue = 0 }) => {
  const g = clamp(gape);
  const up = GAPE_UP * g, lo = GAPE_LO * g;
  const tipU = add(HINGE, rot([112, 4], up)), tipL = add(HINGE, rot([92, 14], lo));
  return (
    <g>
      {/* шея/скулы — широкая треугольная голова */}
      <path d="M-14,-12 C-18,10 -2,32 22,34 C40,34 48,22 42,8 C30,-4 6,-16 -14,-12 Z" fill={ViperColors.base} {...KS} />
      {/* пасть изнутри: розовая слизистая и глотка */}
      {g > 0.08 && <path d={`M${HINGE[0]} ${HINGE[1]} L${tipU[0]} ${tipU[1]} Q${HINGE[0] + 70} ${HINGE[1] + 10} ${tipL[0]} ${tipL[1]} Z`} fill={ViperColors.mouth} {...KS} />}
      {g > 0.08 && <ellipse cx={HINGE[0] + 14} cy={HINGE[1] + 2} rx={14} ry={9} fill={ViperColors.throat} />}
      {/* нижняя челюсть */}
      <g transform={`rotate(${lo} ${HINGE[0]} ${HINGE[1]})`}>
        <path d="M4,4 C30,10 64,14 96,12 C92,24 74,30 48,30 C28,30 12,24 4,14 Z" fill={ViperColors.belly} {...KS} />
        {g > 0.08 && <path d="M18,6 C44,9 70,10 92,10 C74,15 46,16 20,12 Z" fill="#E59AA8" />}
        <path d="M10,22 C34,28 64,28 88,20" fill="none" stroke="rgba(0,0,0,0.3)" strokeWidth={3} />
      </g>
      {/* верхняя челюсть + череп */}
      <g transform={`rotate(${up} ${HINGE[0]} ${HINGE[1]})`}>
        {g > 0.2 && <path d="M110,6 C118,24 118,46 106,64 C109,46 107,26 102,8 Z" fill="#E6DFD0" stroke={INK} strokeWidth={2} />}
        {g > 0.2 && <path d="M92,6 C100,26 100,46 90,62 C92,44 90,26 84,8 Z" fill={ViperColors.fang} stroke={INK} strokeWidth={2.2} />}
        {g > 0.08 && <path d="M20,4 C50,9 90,9 118,5 C92,14 52,14 24,10 Z" fill="#E59AA8" />}
        <path d="M-6,-14 C4,-36 34,-46 66,-40 C92,-35 114,-22 124,-8 C128,-1 124,5 116,7 C80,10 40,8 14,6 C0,6 -10,-2 -6,-14 Z" fill={ViperColors.base} {...K} />
        <path d="M6,-30 L30,-20 L22,-38 L48,-28 L44,-42" fill="none" stroke={ViperColors.zig} strokeWidth={8} strokeLinejoin="miter" />
        <path d="M70,-14 C52,-6 32,-1 10,2" fill="none" stroke={ViperColors.zig} strokeWidth={9} strokeLinecap="round" opacity={0.92} />
        <path d="M18,4 C52,7 90,7 120,2" fill="none" stroke="#9A8C70" strokeWidth={5} strokeLinecap="round" />
        <path d="M28,-36 C54,-44 82,-40 104,-28" fill="none" stroke="rgba(170,205,235,0.65)" strokeWidth={3.5} strokeLinecap="round" />
        <ellipse cx={74} cy={-18} rx={11.5} ry={10} fill={ViperColors.eye} stroke={INK} strokeWidth={2.5} />
        <ellipse cx={74.5} cy={-18} rx={2.2} ry={8.6} fill="#070707" />
        <circle cx={78.5} cy={-22} r={2} fill="#fff" />
        <path d="M56,-30 C66,-36 82,-34 90,-24" fill="none" stroke={INK} strokeWidth={5.5} strokeLinecap="round" />
        <ellipse cx={116} cy={-7} rx={3.2} ry={2.2} fill={ViperColors.zig} />
      </g>
      {tongue > 0 && g < 0.15 && (
        <g transform="translate(124 4)">
          <path d={`M0 0 L${26 * tongue} 2 L${38 * tongue} -6 M${26 * tongue} 2 L${38 * tongue} 10`} fill="none" stroke="#2A0E12" strokeWidth={4.5} strokeLinecap="round" />
          <path d={`M0 0 L${26 * tongue} 2 L${38 * tongue} -6 M${26 * tongue} 2 L${38 * tongue} 10`} fill="none" stroke="#8A1C24" strokeWidth={2} strokeLinecap="round" />
        </g>
      )}
    </g>
  );
};

/** Цель броска (середина двух укусов). */
const TARGET: Pt = [573, 1034];
const HEAD_S = 1.05, W_BODY = 40, A_STRIKE = -10;
const groundSegs = (G: Pt, dx = 0): Seg[] => {
  const s = (p: Pt): Pt => [p[0] + dx, p[1]];
  return [
    [s([10, 1394]), s([80, 1442]), s([150, 1450]), s([200, 1420])],
    [s([200, 1420]), s([250, 1392]), [G[0] - 60, G[1] - 26], G],
  ];
};
/** Голова, у которой кончик клыка попадает точно в цель. */
const strikeHead = (gape: number, a: number): Pt => sub(TARGET, rot(mul(viperFangTip(gape), HEAD_S), a));

/**
 * phase: "crawl" — выползает из щели вдоль камня в S-изгибе, голова поднята и нацелена на щиколотку;
 *        "strike" — бросок 120 мс (k 0→1), клыки входят в кожу; "recoil" — отскок обратно на камень (k 0→1).
 */
export const CrawlingViperAttack: React.FC<{ uid?: string; phase: "crawl" | "strike" | "recoil"; k: number; t: number }> = ({ uid = "cva", phase, k, t }) => {
  const c = clamp(k);
  const aimH: Pt = [430, 1236], aimA = -42;
  let G: Pt, H: Pt, a: number, gape: number, tongue = 0, dx = 0;
  if (phase === "crawl") {
    dx = -(1 - c) * 240;
    G = [360 + dx, 1394];
    const rise = sm((c - 0.45) / 0.55);
    H = lp([G[0] + 96, G[1] - 22], aimH, rise);
    a = lerp(-6, aimA, rise);
    gape = 0;
    tongue = 0.6 + 0.4 * Math.abs(Math.sin(t * 11));
  } else if (phase === "strike") {
    G = [384, 1398];
    gape = lerp(0.35, 1, c);
    a = lerp(aimA, A_STRIKE, c);
    H = lp(aimH, strikeHead(1, A_STRIKE), c);
  } else {
    const q = sm(c);
    G = lp([384, 1398], [318, 1404], q);
    a = lerp(A_STRIKE, -12, q);
    gape = 1 - clamp(c * 1.6);
    H = lp(strikeHead(1, A_STRIKE), [372, 1342], q);
    tongue = c > 0.75 ? 0.5 + 0.5 * Math.abs(Math.sin(t * 12)) : 0;
  }
  const d = dir(a);
  const neck: Seg = [G, add(G, [58, 2]), sub(H, mul(d, 70)), H];
  const segs = [...groundSegs(G, dx), neck];
  const gs = phase === "recoil" && c > 0.85 ? 3 : 2;
  return (
    <g>
      <defs>
        <linearGradient id={`${uid}-cav`} x1="0" y1="0" x2="1" y2="0"><stop offset="0" stopColor="#000" stopOpacity={1} /><stop offset="0.55" stopColor="#000" stopOpacity={0.92} /><stop offset="1" stopColor="#000" stopOpacity={0} /></linearGradient>
        <filter id={`${uid}-sh`} x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={10} /></filter>
      </defs>
      {/* падающая тень поднятой головы на камне */}
      {phase !== "recoil" && <ellipse cx={H[0] + 20} cy={1404} rx={60} ry={12} fill="#000" opacity={0.55} filter={`url(#${uid}-sh)`} />}
      <SnakeBody uid={uid} segs={segs} W={W_BODY} groundSegs={gs} />
      <g transform={`translate(${H[0].toFixed(1)} ${H[1].toFixed(1)}) rotate(${a.toFixed(2)}) scale(${HEAD_S})`}><SnakeHead gape={gape} tongue={tongue} /></g>
      {/* хвост уходит в темноту щели */}
      <path d="M-60,1440 C40,1376 190,1352 300,1414 C306,1430 300,1462 280,1470 L-60,1476 Z" fill={`url(#${uid}-cav)`} />
    </g>
  );
};
