import React from "react";
import { P, INK, INK_S, INK_L, seg, ease, lerp, clamp, rnd } from "../components/art/common";
import { Hero } from "../components/art/CharacterRig";
import { DimaFace } from "../train/GostOld";
import { Bottle, Check, Cross, Fire, Label, Larva, Radio, Rain, Rat, Rock, Skull, Viper } from "./parts";
export type SP = { t: number; k: number; len: number };
const Svg: React.FC<{ children: React.ReactNode; style?: React.CSSProperties }> = ({ children, style }) => (
  <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0, ...style }}>{children}</svg>
);
const Ground: React.FC<{ y: number; c?: string; from?: number; to?: number }> = ({ y, c = "#8a7550", from = 0, to = 1080 }) => (
  <g>
    <path d={`M${from} ${y} Q${(from + to) / 2} ${y - 26} ${to} ${y} L${to} ${y + 400} L${from} ${y + 400} Z`} fill={c} {...INK_L} />
    <path d={`M${from} ${y + 40} Q${(from + to) / 2} ${y + 14} ${to} ${y + 40}`} fill="none" stroke="rgba(0,0,0,0.22)" strokeWidth={10} />
  </g>
);
const Dash: React.FC<{ d: string; p: number; w?: number; c: string; len?: number }> = ({ d, p, w = 12, c, len = 900 }) => (
  <g>
    <path d={d} fill="none" stroke={P.ink} strokeWidth={w + 7} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
    <path d={d} fill="none" stroke={c} strokeWidth={w} strokeLinecap="round" strokeDasharray={len} strokeDashoffset={len * (1 - p)} />
  </g>
);
const FaceClose: React.FC<{ t: number; fear?: number; eyes?: number; mouth?: "closed" | "open" | "o" | "grit"; sweat?: number; s?: number; cy?: number; look?: [number, number]; tremble?: number }> = ({ t, fear = 0.5, eyes = 0.8, mouth = "closed", sweat = 1, s = 0.95, cy = 800, look, tremble = 0.3 }) => (
  <g transform={`translate(540 ${cy}) scale(${s}) translate(-540 -880)`}>
    <DimaFace t={t} fear={fear} eyes={eyes * (1 - 0.96 * (((t + 0.7) % 3.4) < 0.12 ? Math.sin((((t + 0.7) % 3.4) / 0.12) * Math.PI) : 0))} mouth={mouth} sweat={sweat} tremble={tremble} look={look ?? [Math.sin(t * 0.7) * 0.3, 0.2]} />
  </g>
);
const Wave: React.FC<{ y: number; t: number; c: string; amp?: number }> = ({ y, t, c, amp = 8 }) => (
  <path d={`M-40 ${y} ` + Array.from({ length: 14 }, (_, i) => `Q${i * 90 + 25 + Math.sin(t * 1.4 + i) * 6} ${y - amp} ${i * 90 + 70} ${y}`).join(" ")} fill="none" stroke={c} strokeWidth={4} strokeLinecap="round" />
);

// 1. Остров, лодка уплывает
export const S1: React.FC<SP> = ({ t, k }) => {
  const boat = ease(k * 1.1);
  return (
    <Svg>
      <circle cx={850} cy={820} r={110} fill="#d98f4a" opacity={0.35} />
      <circle cx={850} cy={820} r={48} fill="#f0b35e" />
      <rect x={0} y={880} width={1080} height={260} fill={P.blue} />
      {[930, 990, 1050, 1110].map((y, i) => <Wave key={y} y={y} t={t + i} c="rgba(244,239,230,0.35)" />)}
      <g transform={`translate(${780 + boat * 380} ${1010}) scale(${1 - 0.35 * boat}) translate(-780 -1010)`}>
        <path d="M640 990 L900 990 Q880 1060 820 1066 L700 1066 Q650 1050 640 990 Z" fill={P.terra} {...INK} />
        <rect x={720} y={930} width={90} height={60} rx={6} fill={P.white} {...INK} />
        <rect x={738} y={944} width={26} height={22} fill={P.blue} {...INK_S} />
        <path d="M900 1010 l60 10 M900 1030 l50 14 M900 1046 l40 16" stroke="rgba(244,239,230,0.7)" strokeWidth={5} strokeLinecap="round" />
      </g>
      <Ground y={1140} c="#9a8560" from={-40} to={640} />
      <Rock x={90} y={1160} w={170} h={80} />
      <Rock x={560} y={1150} w={120} h={60} c="#6a645a" />
      <Hero t={t} x={290} y={1210} s={1.15} backpack pose={{ sh: -14, el: 75, shB: -4 }} item={<g transform="translate(6 -4) rotate(8)"><Radio blink={Math.sin(t * 6) > 0 ? 1 : 0} /></g>} face={{ fear: 0.15, eyes: 1, look: [0.8, 0], mouth: "closed" }} breathe={1} />
    </Svg>
  );
};
// 2. Бутылка с мочой, потрескавшиеся губы
export const S2: React.FC<SP & { frozen?: boolean }> = ({ t, frozen }) => {
  const p = seg(t, 0.6, 3.0);
  const tt = frozen ? 3 : t;
  const sh = 3 * Math.sin(tt * 55);
  return (
    <Svg>
      <FaceClose t={tt} mouth={p > 0.9 ? "open" : "closed"} />
      <g transform={`translate(${470 + sh * 0.4} ${1000 + 170 * (1 - p)}) rotate(${p * 55})`}>
        <Bottle wob={Math.sin(tt * 9) * 5} />
      </g>
      <g transform={`translate(${650 + sh * 0.4} ${1150 + 150 * (1 - p)}) rotate(${p * -10})`}>
        <circle r={0} />
      </g>
      <path d="M500 930 l6 12 M520 940 l-4 12 M560 936 l6 10" stroke="#8a4a3c" strokeWidth={3} strokeLinecap="round" />
    </Svg>
  );
};
// 3. СТОП — стоп-кадр со штампом
export const S3: React.FC<SP> = ({ t, k }) => {
  const zoom = 1 + 0.2 * ease(t / 0.25);
  const st = ease((t - 0.1) / 0.3);
  return (
    <>
      <div style={{ position: "absolute", inset: 0, transform: `scale(${zoom})`, transformOrigin: "50% 45%", filter: "grayscale(0.6) brightness(0.8)" }}>
        <S2 t={3} k={1} len={1} frozen />
      </div>
      <Svg>
        <g transform={`translate(540 760) rotate(-8) scale(${1.7 - 0.7 * st})`} opacity={clamp(st * 3)}>
          <rect x={-250} y={-90} width={500} height={180} rx={14} fill="none" stroke={P.ink} strokeWidth={22} />
          <rect x={-250} y={-90} width={500} height={180} rx={14} fill="none" stroke={P.red} strokeWidth={12} />
          <text x={0} y={42} textAnchor="middle" fontFamily="Oswald, Impact, sans-serif" fontWeight={700} fontSize={140} fill={P.red} stroke={P.ink} strokeWidth={6} paintOrder="stroke">СТОП</text>
        </g>
      </Svg>
    </>
  );
};
// 4. Почка, соль и мочевина
export const S4: React.FC<SP> = ({ t, k }) => {
  const flow = seg(t, 0.5, 2.2), shrink = seg(t, 2.4, 5.0), dead = seg(t, 5.0, 6.2);
  return (
    <Svg>
      <Label x={540} y={430} text="Что происходит внутри" size={34} o={0.6} />
      <Dash d="M120 640 Q300 700 430 690" p={flow} c="#e3c04a" w={30} len={420} />
      {Array.from({ length: 7 }, (_, i) => <path key={i} d="M0 -9 L9 0 L0 9 L-9 0 Z" transform={`translate(${150 + i * 45} ${650 + Math.sin(i) * 12}) rotate(${i * 20})`} fill={P.white} {...INK_S} opacity={flow > i / 8 ? 1 : 0} />)}
      <Label x={250} y={600} text="мочевина" size={32} color={P.terra} anchor="middle" o={flow} />
      <path d="M560 560 Q760 520 780 700 Q790 860 640 880 Q560 860 600 760 Q640 700 560 650 Z" fill={lerp(0, 1, dead) > 0.5 ? "#4d3a35" : P.terra} {...INK_L} />
      <path d="M600 600 Q700 600 700 700" stroke="rgba(0,0,0,0.25)" strokeWidth={8} fill="none" />
      {[0, 1, 2, 3, 4, 5].map((i) => {
        const cx = 190 + (i % 3) * 150, cy = 1000 + Math.floor(i / 3) * 140, sc = 1 - 0.35 * shrink;
        return (
          <g key={i}>
            <circle cx={cx} cy={cy} r={54 * sc} fill="#7fa0b8" {...INK} />
            <circle cx={cx + 12 * sc} cy={cy - 8 * sc} r={14 * sc} fill={P.blue} {...INK_S} />
          </g>
        );
      })}
      {[0, 1, 2, 3].map((i) => { const pr = clamp(shrink * 1.3 - i * 0.15); return <path key={i} d="M0 -12 Q10 0 0 10 Q-10 0 0 -12Z" fill="#6fa3d6" {...INK_S} transform={`translate(${lerp(260 + i * 60, 470, pr)} ${lerp(1030, 700, pr) - Math.sin(pr * Math.PI) * 50})`} opacity={pr > 0 && pr < 1 ? 1 : 0} />; })}
      <Label x={640} y={1010} text="клетки теряют воду" size={30} anchor="start" />
      <Cross x={680} y={730} s={110} k={dead} />
    </Svg>
  );
};
// 5. Солнечный дистиллятор
export const S5: React.FC<SP> = ({ t, k }) => {
  const sun = seg(t, 0.3, 1.2), drops = (t * 0.7) % 1, vol = seg(t, 2.5, 6.0, 0, 200);
  return (
    <Svg>
      <circle cx={540} cy={470} r={64} fill={P.amber} {...INK} />
      {[-2, -1, 0, 1, 2].map((i) => <path key={i} d={`M${540 + i * 90} 560 L${540 + i * 70} ${560 + 110 * sun}`} stroke={P.amber} strokeWidth={10} strokeLinecap="round" markerEnd="" opacity={sun} />)}
      <rect x={60} y={760} width={960} height={420} fill={P.sand} {...INK_L} />
      <path d="M200 760 L330 1060 L750 1060 L880 760 Z" fill="#6b563a" {...INK_L} />
      {[0, 1, 2, 3, 4, 5].map((i) => <ellipse key={i} cx={360 + i * 70} cy={1030 - (i % 2) * 14} rx={46} ry={20} fill={P.olive} {...INK_S} transform={`rotate(${i * 12} ${360 + i * 70} 1030)`} />)}
      <path d={`M190 770 Q540 ${820 + 40 * sun} 890 770`} fill="none" stroke="rgba(244,239,230,0.85)" strokeWidth={9} strokeLinecap="round" />
      <Rock x={540} y={846 + 20 * sun} w={80} h={40} />
      <rect x={500} y={990} width={80} height={72} rx={8} fill="rgba(244,239,230,0.5)" {...INK} />
      <rect x={504} y={1062 - vol / 4} width={72} height={vol / 4} fill="#6fa3d6" />
      {[0, 1, 2].map((i) => <path key={i} d={`M${380 + i * 90} 940 q-12 -30 8 -50 q20 -20 0 -50`} fill="none" stroke="rgba(244,239,230,0.65)" strokeWidth={6} strokeLinecap="round" opacity={sun} transform={`translate(0 ${-((t * 30 + i * 20) % 40)})`} />)}
      {[0, 1, 2, 3].map((i) => { const pp = (drops + i * 0.25) % 1; return <path key={i} d="M0 -10 Q9 0 0 9 Q-9 0 0 -10Z" fill="#6fa3d6" {...INK_S} transform={`translate(${lerp(380 + i * 70, 540, pp)} ${lerp(800 + Math.abs(i - 1.5) * 12, 990, pp * pp)})`} opacity={sun} />; })}
      <Label x={540} y={1280} text={`+${Math.round(vol)} мл`} size={64} color={P.blue} />
      <Check x={820} y={1270} s={70} k={seg(t, 5.5, 6.1)} />
    </Svg>
  );
};
// 6. Голод, SOS, счётчик
export const S6: React.FC<SP> = ({ t, k }) => {
  const reach = seg(t, 1.8, 3.0) - seg(t, 3.6, 4.2);
  const money = Math.round(lerp(1000000, 0, seg(t, 2.2, 3.6)));
  const belly = (t * 1.6) % 1;
  return (
    <Svg>
      <Ground y={1150} c="#7a6a4c" />
      <Rock x={150} y={1160} w={200} h={90} />
      {[0, 1, 2].map((i) => <circle key={i} cx={360} cy={1010} r={40 + ((belly + i / 3) % 1) * 90} fill="none" stroke={P.red} strokeWidth={5} opacity={1 - ((belly + i / 3) % 1)} />)}
      <Hero t={t} x={360} y={1180} s={1.1} rot={18} shake={0.8} pose={{ hip: -92, kn: 92, hipB: -88, knB: 90, lean: 10, sh: -50 + reach * -40, el: 100 - reach * 80, shB: -40, elB: 100 }} face={{ fear: 0.7, eyes: 0.6, mouth: "grit", sweat: 0.7, look: [0.5, 0.5] }} />
      <g transform="translate(790 1130)"><Rock x={0} y={30} w={190} h={70} c="#6a645a" /><g transform="translate(0 -70)"><Radio s={1.7} blink={Math.sin(t * 7) > 0 ? 1 : 0} /></g></g>
      <g transform="translate(790 520)">
        <rect x={-200} y={-70} width={400} height={130} rx={14} fill={P.graphite} {...INK} />
        <text x={0} y={5} textAnchor="middle" fontFamily="Oswald, Impact, sans-serif" fontWeight={700} fontSize={52} fill={money === 0 ? P.red : P.white}>{money.toLocaleString("ru-RU").replace(/ /g, " ")} ₽</text>
        <g transform="translate(0 32)"><rect x={-18} y={-4} width={36} height={26} rx={4} fill={P.amber} {...INK_S} /><path d="M-11 -4 v-10 a11 11 0 0 1 22 0 v10" fill="none" stroke={P.ink} strokeWidth={4} /></g>
      </g>
    </Svg>
  );
};
// 7. Гнилой ствол, личинки
export const S7: React.FC<SP> = ({ t, k }) => {
  const bark = seg(t, 0.4, 2.0), z = 1 + 0.18 * k;
  return (
    <Svg>
      <g transform={`translate(540 820) scale(${z}) translate(-540 -820)`}>
        <Ground y={1130} c="#3f372b" />
        <path d="M-40 640 Q540 560 1120 640 L1120 1000 Q540 1070 -40 1000 Z" fill="#4e3b29" {...INK_L} />
        <path d="M200 700 Q540 660 880 700 L880 940 Q540 980 200 940 Z" fill="#c9a77a" {...INK} />
        {[0, 1, 2, 3].map((i) => <path key={i} d={`M${210} ${740 + i * 55} Q540 ${720 + i * 55} 870 ${740 + i * 55}`} stroke="rgba(90,60,30,0.35)" strokeWidth={4} fill="none" />)}
        <g transform={`translate(${-220 * bark} ${-30 * bark}) rotate(${-35 * bark} 200 700)`}>
          <path d="M-40 640 Q130 610 240 650 L240 990 Q100 1030 -40 1000 Z" fill="#4e3b29" {...INK_L} />
          {[0, 1, 2].map((i) => <line key={i} x1={40 + i * 60} y1={670} x2={50 + i * 60} y2={980} stroke="rgba(0,0,0,0.25)" strokeWidth={5} />)}
        </g>
        {Array.from({ length: 9 }, (_, i) => <Larva key={i} x={300 + (i % 3) * 190 + rnd(i) * 40} y={760 + Math.floor(i / 3) * 80 + rnd(i + 4) * 20} rot={-25 + rnd(i + 2) * 50 + (i % 2 ? 180 : 0)} s={1.5} w={Math.sin(t * 6 + (i % 2) * Math.PI)} />)}
      </g>
    </Svg>
  );
};
// 8. Древесные vs падаль
export const S8: React.FC<SP> = ({ t, k }) => {
  const head = seg(t, 1.5, 2.4), cook = seg(t, 3.0, 6.0);
  return (
    <Svg>
      <line x1={540} y1={400} x2={540} y2={1300} stroke={P.ink} strokeWidth={6} strokeDasharray="22 14" />
      <Label x={290} y={450} text="Древесные" size={40} color="#3d7a49" />
      <Label x={790} y={450} text="Падаль" size={40} color={P.red} />
      <g transform="translate(790 820)">
        <path d="M-150 -60 Q-160 -130 -40 -110 Q60 -140 130 -70 Q170 20 110 70 Q20 110 -90 80 Q-170 50 -150 -60 Z" fill="#7a3a34" {...INK_L} />
        <path d="M-60 -40 Q0 -70 70 -30" stroke="#a65c55" strokeWidth={10} fill="none" strokeLinecap="round" />
        {[0, 1, 2, 3, 4].map((i) => { const a = t * 3 + i * 1.3; return <g key={i} transform={`translate(${Math.cos(a) * 120} ${-110 + Math.sin(a * 1.3) * 40})`}><circle r={7} fill={P.ink} /><ellipse cx={-6} cy={-6} rx={7} ry={4} fill="rgba(244,239,230,0.7)" /></g>; })}
      </g>
      <Cross x={790} y={1010} s={90} k={seg(t, 1.0, 1.5)} />
      <Label x={790} y={1120} text="токсины" size={40} color={P.red} o={seg(t, 1.0, 1.5)} />
      <g transform="translate(290 800)">
        <Larva x={-20 + 60 * head} y={0} s={2.1} head={false} />
        <circle cx={lerp(100, 200, head)} cy={lerp(0, -80, head) + (head > 0 ? 80 * head * head : 0)} r={14} fill="#5b4632" {...INK_S} />
      </g>
      <g transform="translate(290 1030)">
        <line x1={-200} y1={-30} x2={200} y2={-60} stroke="#6b4a2d" strokeWidth={12} strokeLinecap="round" />
        <Larva x={0} y={-45} s={1.9} head={false} />
        <rect x={-50} y={-45} width={100} height={30} fill={P.amber} opacity={0.75 * cook} rx={15} />
        <Fire x={0} y={80} t={t} s={0.6} />
      </g>
      <Check x={290} y={1250} s={80} k={seg(t, 5.2, 5.9)} />
    </Svg>
  );
};
// 9. Крыса над огнём → стоп «НЕ ЦЕЛИКОМ»
export const S9: React.FC<SP> = ({ t, k, len }) => {
  const frz = seg(t, 0, 1) >= 0 && t > len * 0.66;
  const tt = frz ? len * 0.66 : t;
  const rot = 180 + 5 * Math.sin(tt * 3);
  const ff = frz ? seg(t, len * 0.66, len * 0.66 + 0.2) : 0;
  return (
    <Svg>
      <Ground y={1180} c="#4a3f30" />
      <Fire x={540} y={1160} t={tt} s={1.2} />
      <g transform={`translate(540 540)`}>
        <line x1={0} y1={-200} x2={0} y2={0} stroke={P.skin} strokeWidth={0} />
        <g transform="translate(0 0)"><path d="M0 -240 L0 -60" stroke={P.ink} strokeWidth={0} /></g>
      </g>
      <g transform={`translate(540 600)`}>
        <g transform={`rotate(${5 * Math.sin(tt * 3)} 0 -140)`}>
          <g transform="translate(0 -140)"><g transform="scale(1.1)"><circle cx={0} cy={-6} r={0} /></g></g>
          <rect x={-34} y={-330} width={68} height={190} rx={30} fill={JKX} {...INK} />
          <g transform="translate(0 -140)"><g transform="translate(0 0)"><circle r={24} fill={P.skin} {...INK} /><path d="M-18 4 q0 22 8 22 q8 0 8 -22 M2 4 q0 22 8 22 q8 0 8 -22" fill={P.skin} {...INK_S} /></g></g>
          <path d="M0 -118 L0 -60" stroke="#b9908a" strokeWidth={8} strokeLinecap="round" />
          <g transform="translate(0 -60) rotate(180)"><g transform="scale(0.9)"><Rat x={-30} y={-40} s={1} rot={-90} /></g></g>
        </g>
      </g>
      {frz && <rect x={150} y={760} width={780} height={300} fill="none" stroke={P.red} strokeWidth={10} strokeDasharray="30 16" opacity={ff} />}
      {frz && <g opacity={ff}><Cross x={540} y={940} s={120} k={ff} /></g>}
      {frz && <Label x={540} y={1150} text="не целиком" size={64} color={P.red} o={ff} />}
    </Svg>
  );
};
const JKX = "#3b4d63";
// 10. Протокол разделки
export const S10: React.FC<SP> = ({ t, k }) => {
  const mark = seg(t, 1.2, 2.2), away = seg(t, 2.6, 4.0), heat = seg(t, 4.6, 7.0);
  return (
    <Svg>
      <g transform="translate(330 760)">
        <Rat x={0} y={0} s={1.4} />
        <ellipse cx={-10} cy={20} rx={120} ry={46} fill={P.red} opacity={0.35 * mark * (1 - away)} />
        <ellipse cx={180} cy={-20} rx={50} ry={34} fill={P.red} opacity={0.35 * mark * (1 - away)} />
        <Label x={-30} y={-110} text="лептоспироз" size={34} color={P.red} o={mark * (1 - away)} />
        <Label x={190} y={-86} text="паразиты" size={34} color={P.red} o={mark * (1 - away)} />
      </g>
      <g transform={`translate(${-400 * away} 0)`}><Cross x={330} y={1010} s={100} k={away} /></g>
      <g transform="translate(330 1110)" opacity={away}>
        <line x1={-200} y1={0} x2={200} y2={0} stroke="#6b4a2d" strokeWidth={12} strokeLinecap="round" />
        <ellipse cx={0} cy={-26} rx={110} ry={34} fill={lerp(0, 1, heat) > 0.5 ? "#4a2b1c" : "#d6a07d"} {...INK} />
        <Label x={0} y={120} text="чистая тушка" size={34} />
      </g>
      <g transform="translate(850 860)">
        <rect x={-26} y={-300} width={52} height={420} rx={26} fill={P.white} {...INK} />
        <circle cx={0} cy={120} r={46} fill={P.red} {...INK} />
        <rect x={-12} y={lerp(100, -250, heat)} width={24} height={lerp(20, 370, heat)} fill={P.red} />
        <Label x={0} y={-330} text="> 75°C" size={44} color={P.red} />
        {[-250, -150, -50, 50].map((y) => <line key={y} x1={26} y1={y} x2={46} y2={y} stroke={P.ink} strokeWidth={4} />)}
      </g>
      <Check x={850} y={1060} s={80} k={seg(t, 6.2, 6.8)} />
    </Svg>
  );
};
// 11. Гадюка и палка
export const S11: React.FC<SP> = ({ t, k }) => {
  const strike = seg(t, 0.8, 1.1), hit = seg(t, 1.9, 2.08), shk = t > 2.05 && t < 2.5 ? 8 * Math.sin(t * 90) * (1 - (t - 2.05) / 0.45) : 0;
  return (
    <Svg style={{ transform: `translate(${shk}px ${shk * 0.6}px)` }}>
      <Ground y={1150} c="#5a5043" />
      <Rock x={540} y={1160} w={700} h={150} c="#6a645a" />
      <Viper x={430} y={1020} s={1.5} strike={strike * (1 - hit)} />
      <g transform={`translate(${790 - 40 * hit} ${lerp(420, 1000, hit)}) rotate(${-30 + 20 * hit})`}>
        <rect x={-14} y={-260} width={28} height={330} rx={12} fill="#7a5a36" {...INK} />
        <line x1={0} y1={-240} x2={0} y2={40} stroke="rgba(0,0,0,0.22)" strokeWidth={6} />
      </g>
      {hit > 0.5 && <g opacity={1 - seg(t, 2.1, 2.7)}><circle cx={620} cy={1000} r={lerp(20, 90, seg(t, 2.05, 2.5))} fill="none" stroke={P.white} strokeWidth={6} /></g>}
    </Svg>
  );
};
// 12. Яд в желудке, закопать голову, таймер
export const S12: React.FC<SP> = ({ t, k }) => {
  const a = seg(t, 0.6, 2.0), b = seg(t, 3.0, 4.6), cut = seg(t, 5.6, 6.4), bury = seg(t, 6.6, 8.0), tm = seg(t, 8.0, 11.5);
  return (
    <Svg>
      <g transform="translate(300 600)">
        <rect x={-200} y={-150} width={400} height={300} rx={20} fill="#f4efe6" {...INK} />
        <path d="M-180 60 Q0 20 180 60 L180 100 Q0 70 -180 100 Z" fill="#c0463f" {...INK_S} />
        <path d="M-60 -120 L-20 40" stroke="#efe6cf" strokeWidth={22} strokeLinecap="round" opacity={a} />
        <path d="M-60 -120 L-20 40" stroke={P.ink} strokeWidth={4} strokeLinecap="round" opacity={a} fill="none" />
        <circle cx={-20} cy={60} r={14 * a} fill="#e3c04a" {...INK_S} />
        <Skull x={110} y={-70} s={1.1} />
        <Label x={0} y={200} text="кровь = смерть" size={36} color={P.red} />
      </g>
      <g transform="translate(790 600)" opacity={b}>
        <rect x={-200} y={-150} width={400} height={300} rx={20} fill="#f4efe6" {...INK} />
        <path d="M-80 -90 Q60 -140 110 -30 Q130 70 20 100 Q-90 100 -100 20 Q-100 -40 -80 -90 Z" fill="#d68b7c" {...INK} />
        <circle cx={10} cy={-30} r={lerp(24, 0, seg(t, 3.6, 5.0))} fill="#e3c04a" {...INK_S} />
        <Label x={0} y={200} text="желудок = безопасно" size={32} color="#3d7a49" />
        <Check x={140} y={-90} s={60} k={seg(t, 4.6, 5.2)} />
      </g>
      <g transform="translate(300 1060)">
        <rect x={-200} y={-100} width={400} height={220} rx={20} fill="#f4efe6" {...INK} />
        <Viper x={-40} y={0} s={0.9} headOnly flip={false} />
        <line x1={-140} y1={-70} x2={-20} y2={70} stroke={P.red} strokeWidth={5} strokeDasharray="12 8" opacity={cut > 0 ? 1 : 0} />
        <g transform={`translate(${-30 * cut} ${60 * cut})`} opacity={1}><Viper x={-130} y={10} s={0.5} headOnly /></g>
        <path d="M-200 100 Q-100 60 0 100 Q100 60 200 100 L200 120 L-200 120 Z" fill={P.sand} {...INK_S} opacity={bury} />
      </g>
      <g transform="translate(790 1060)">
        <circle r={110} fill="#f4efe6" {...INK} />
        <path d={`M0 0 L0 -100 A100 100 0 ${tm > 0.5 ? 1 : 0} 1 ${100 * Math.sin(tm * 2 * Math.PI)} ${-100 * Math.cos(tm * 2 * Math.PI)} Z`} fill={P.red} opacity={0.75} />
        <circle r={110} fill="none" {...INK_L} />
        <Label x={0} y={170} text="20 минут" size={44} />
        <Label x={0} y={220} text="рефлекс укуса" size={30} color={P.red} o={Math.sin(t * 8) > 0 ? 1 : 0.4} />
      </g>
    </Svg>
  );
};
// 13. Шестая ночь у костра
export const S13: React.FC<SP> = ({ t, k }) => (
  <Svg>
    <Ground y={1160} c="#4a3f30" />
    <Fire x={760} y={1130} t={t} s={1.1} />
    <Hero t={t} x={330} y={1190} s={1.15} pose={{ hip: -90, kn: 90, hipB: -88, knB: 90, sh: -30, el: 70 }} face={{ fear: 0.1, eyes: 0.7, mouth: "closed", look: [0.6, 0] }} item={<g transform="rotate(-30)"><line x1={-10} y1={-80} x2={-10} y2={60} stroke="#6b4a2d" strokeWidth={9} strokeLinecap="round" /><ellipse cx={-10} cy={-70} rx={30} ry={22} fill="#b9764a" {...INK_S} /></g>} />
    <g transform="translate(540 520)">
      <rect x={-300} y={-40} width={600} height={90} rx={14} fill={P.graphite} {...INK} />
      <Label x={0} y={8} text="Осталось: 12 часов" size={46} color={P.white} />
      <rect x={-300} y={70} width={600} height={34} rx={17} fill="#1d2126" {...INK} />
      <rect x={-296} y={74} width={592 * 0.93 * seg(t, 0, 1.5)} height={26} rx={13} fill="#4d9a5a" />
    </g>
  </Svg>
);
// 14. Ливень гасит костёр
export const S14: React.FC<SP> = ({ t, k }) => {
  const fl = t > 0.6 && t < 0.85 ? 0.85 * (1 - (t - 0.6) / 0.25) : 0, out = seg(t, 0.9, 2.4);
  return (
    <>
      <Svg>
        <Ground y={1160} c="#2c2924" />
        <Fire x={760} y={1130} t={t} s={1.1} out={out} />
        {[0, 1, 2, 3].map((i) => <path key={i} d={`M${740 + i * 12} 1100 q-30 -70 0 -140 q30 -80 -10 -160`} fill="none" stroke="rgba(244,239,230,0.45)" strokeWidth={14} strokeLinecap="round" opacity={out} transform={`translate(${Math.sin(t * 2 + i) * 14} ${-((t * 60 + i * 30) % 90)})`} />)}
        <Hero t={t} x={330} y={1190} s={1.15} pose={{ hip: -90, kn: 90, hipB: -88, knB: 90, sh: -20, el: 50 }} face={{ fear: 0.8, eyes: 1.2, mouth: "open", look: [0.8, -0.4] }} shake={0.4} />
        <Rain t={t} amount={90} o={0.55} />
      </Svg>
      <div style={{ position: "absolute", inset: 0, background: `radial-gradient(circle at 540px 960px, transparent ${lerp(450, 140, out)}px, rgba(0,0,0,0.88) ${lerp(900, 420, out)}px)` }} />
      <div style={{ position: "absolute", inset: 0, background: "#fff", opacity: fl }} />
    </>
  );
};
// 15. Укус в темноте
export const S15: React.FC<SP> = ({ t, k }) => {
  const step = seg(t, 0.4, 1.4), bite = seg(t, 1.9, 2.02), flash = t > 2.0 && t < 2.2 ? 0.6 * (1 - (t - 2.0) / 0.2) : 0;
  return (
    <>
      <Svg>
        <Ground y={1220} c="#2a2824" />
        <Rock x={250} y={1230} w={400} h={120} c="#3c3a35" />
        <Rock x={820} y={1230} w={380} h={90} c="#3c3a35" />
        <path d="M600 1220 L640 1330 L700 1220 Z" fill="#050505" />
        <g transform={`translate(0 ${lerp(-80, 0, step)})`}>
          <rect x={520} y={420} width={150} height={630} rx={70} fill="#4a5560" {...INK_L} />
          <rect x={532} y={900} width={126} height={120} rx={40} fill={P.skin} {...INK} />
          <path d="M470 1010 Q440 1100 480 1140 L720 1150 Q760 1090 700 1020 Z" fill="#6a5846" {...INK_L} />
          <ellipse cx={600} cy={1060} rx={44} ry={20} fill="rgba(239,68,68,0.0)" />
        </g>
        <Viper x={lerp(430, 590, bite)} y={1150} s={1.2} headOnly strike={bite} flip />
        <Rain t={t} amount={60} o={0.35} />
      </Svg>
      <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle at 600px 1050px, transparent 260px, rgba(0,0,0,0.72) 760px)" }} />
      <div style={{ position: "absolute", inset: 0, background: P.red, opacity: flash }} />
    </>
  );
};
// 16. Распухшая нога, SOS
export const S16: React.FC<SP> = ({ t, k }) => {
  const vein = seg(t, 0.5, 3.5), tremble = Math.sin(t * 70) * 4;
  return (
    <Svg>
      <Ground y={1130} c="#2c2924" />
      <Hero t={t} x={720} y={1110} s={1.2} rot={-90} pose={{ sh: -30, el: 60, hip: 0, kn: 0 }} face={{ fear: 0.9, eyes: 0.9, mouth: "grit", sweat: 1, tears: 0.7 }} shake={1} />
      <g transform="translate(610 1088)">
        <ellipse cx={0} cy={0} rx={120} ry={58} fill="#a85a6a" {...INK_L} />
        <Dash d="M-100 -10 Q-10 -40 100 -10" p={vein} c="#6a1f2c" w={7} len={260} />
        <Dash d="M-100 20 Q0 0 100 22" p={vein} c="#6a1f2c" w={6} len={260} />
      </g>
      <g transform="translate(900 1140)"><Rock x={0} y={30} w={170} h={50} c="#4a463f" /><g transform="translate(0 -52)"><Radio s={1.3} blink={Math.sin(t * 7) > 0 ? 1 : 0} /></g></g>
      <g transform={`translate(${tremble} 0)`}><g transform="translate(900 930) rotate(180)"><circle r={20} fill={P.skin} {...INK} /><path d="M-12 8 q0 22 8 22 q8 0 8 -22" fill={P.skin} {...INK_S} /></g></g>
      <Rain t={t} amount={70} o={0.4} />
    </Svg>
  );
};
