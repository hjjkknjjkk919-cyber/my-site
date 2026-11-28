import React from "react";
import { AbsoluteFill, Easing, interpolate, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { MONT } from "../../pelmeni/kit";
import { Human, type P2 } from "../NuansEp3/body";
import { CrackedPhone, Hero, HeroHead, Tag } from "./hero";
import VO from "./vo.json";

/* ══ «Ценник над головой»: 16 планов, переход вспышкой на каждой склейке, тайминг от голоса ══ */
type V = { id: string; dur: number; text: string; env: number[] };
const L = VO as V[];
const AT: number[] = [];
{
  let t = 0.25;
  for (const l of L) {
    AT.push(t);
    t += l.dur + 0.12;
  }
}
const END = AT[15] + L[15].dur + 1.2;
export const PRICE_FRAMES = Math.round(END * 30);
const FLOOR = 1430;
const EIO = Easing.inOut(Easing.cubic);
const ei = (t: number, a: number, b: number, from = 0, to = 1) => interpolate(t, [a, b], [from, to], { easing: EIO, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
const rnd = (i: number) => {
  const x = Math.sin(i * 12.9898 + 4.1) * 43758.5453;
  return x - Math.floor(x);
};
const ACC = ["#FFD700", "#FFD700", "#FF3B30", "#FF3B30", "#00F0FF", "#00F0FF", "#00F0FF", "#FFD700", "#FFD700", "#FFD700", "#FFD700", "#FFD700", "#FF3B30", "#FF3B30", "#FF3B30", "#FF3B30"];
const walkA = (ph: number, on = 1): { aL: P2; aR: P2 } => ({ aL: [-4 + 70 * Math.sin(ph) * on, -26 - 40 * Math.max(0, Math.cos(ph)) * on], aR: [4 - 70 * Math.sin(ph) * on, -26 - 40 * Math.max(0, -Math.cos(ph)) * on] });
const fmt = (n: number) => "$" + Math.round(n).toLocaleString("en-US");

/* ── задники ── */
const Street = ({ t, night = 0, billboard = false }: { t: number; night?: number; billboard?: boolean }) => (
  <g>
    <defs>
      <linearGradient id="ptSky" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={night ? "#05060c" : "#2b2350"} />
        <stop offset="1" stopColor={night ? "#141a2e" : "#c86b5a"} />
      </linearGradient>
    </defs>
    <rect width={1080} height={1430} fill="url(#ptSky)" />
    {Array.from({ length: 7 }, (_, i) => {
      const h = 600 + rnd(i) * 600;
      const x = i * 170 - 40;
      return (
        <g key={i}>
          <rect x={x} y={1430 - h} width={160} height={h} fill={["#2e2a44", "#3a3352", "#262238"][i % 3]} stroke="#15131f" strokeWidth={3} />
          {Array.from({ length: Math.floor(h / 70) * 3 }, (_, w) => <rect key={w} x={x + 18 + (w % 3) * 46} y={1430 - h + 30 + Math.floor(w / 3) * 70} width={26} height={36} fill={rnd(i * 40 + w) > 0.55 ? "#ffd27a" : "#1b1830"} opacity={0.9} />)}
        </g>
      );
    })}
    {billboard && (
      <g transform="translate(540 520)">
        <rect x={-300} y={-260} width={600} height={420} rx={14} fill="#111" stroke="#ffd21f" strokeWidth={12} />
        <rect x={-282} y={-242} width={564} height={384} fill="#1d1b2c" />
        <g transform="translate(0 -40) scale(0.4) translate(-540 -880)"><HeroHead t={t} emo="rich" amp={0} skin="boss" /></g>
        <text x={0} y={120} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={48} fill="#ffd21f">$999,999,999</text>
        <rect x={-200} y={160} width={20} height={400} fill="#333" />
        <rect x={180} y={160} width={20} height={400} fill="#333" />
      </g>
    )}
    <rect y={1430} width={1080} height={490} fill="#3a3b44" />
    <rect y={1430} width={1080} height={70} fill="#5a5b66" />
    {Array.from({ length: 8 }, (_, i) => <rect key={i} x={i * 150 - ((t * 120) % 150)} y={1640} width={90} height={22} fill="#e8e8e8" opacity={0.75} />)}
    <rect y={1418} width={1080} height={14} fill="#2a2b33" />
  </g>
);
const Alley = ({ t, pan = 0 }: { t: number; pan?: number }) => (
  <g transform={`translate(${-pan} 0)`}>
    <rect x={-200} width={1600} height={1430} fill="#14141c" />
    {Array.from({ length: 160 }, (_, i) => <rect key={i} x={-200 + (i % 16) * 100 + (Math.floor(i / 16) % 2) * 50} y={300 + Math.floor(i / 16) * 112} width={96} height={108} fill={rnd(i) > 0.5 ? "#2a1e22" : "#30232a"} stroke="#0d0a0e" strokeWidth={3} />)}
    <rect x={820} y={1140} width={300} height={290} rx={10} fill="#1f4a2a" stroke="#0d0a0e" strokeWidth={4} />
    <rect x={810} y={1120} width={320} height={40} rx={8} fill="#2a5a36" stroke="#0d0a0e" strokeWidth={4} />
    <ellipse cx={420} cy={1470} rx={220} ry={30} fill="#3a5a7a" opacity={0.4} />
    <rect x={-200} y={1430} width={1600} height={490} fill="#1d1d24" />
    <rect x={-200} y={1418} width={1600} height={14} fill="#0b0b10" />
    <circle cx={1100} cy={500} r={160} fill="#ffb347" opacity={0.08 + 0.03 * Math.sin(t * 9)} />
  </g>
);
const Exchange = ({ t }: { t: number }) => (
  <g>
    <rect width={1080} height={1430} fill="#1b2433" />
    {[60, 340, 620, 900].map((x) => <rect key={x} x={x} y={200} width={120} height={1230} fill="#d9d4c4" stroke="#8a8578" strokeWidth={4} />)}
    <rect x={120} y={300} width={840} height={260} rx={10} fill="#05080c" stroke="#333" strokeWidth={6} />
    {Array.from({ length: 12 }, (_, i) => <text key={i} x={150 + (i % 4) * 205} y={360 + Math.floor(i / 4) * 80} fontFamily="monospace" fontWeight={900} fontSize={34} fill={rnd(i + Math.floor(t * 4)) > 0.5 ? "#2ecc71" : "#ff3b30"}>{(rnd(i + Math.floor(t * 4)) * 999).toFixed(1)}</text>)}
    <rect y={1430} width={1080} height={490} fill="#cfc8b4" />
    {Array.from({ length: 9 }, (_, i) => <path key={i} d={`M${i * 140 - 100} 1920 L${540 + (i * 140 - 640) * 0.4} 1430`} stroke="#b3ab95" strokeWidth={3} />)}
    <rect y={1418} width={1080} height={14} fill="#8a8578" />
  </g>
);
const Penthouse = ({ t, dark = 0, flash = 0 }: { t: number; dark?: number; flash?: number }) => (
  <g>
    <rect width={1080} height={1430} fill="#1c1a24" />
    <rect x={80} y={160} width={920} height={1150} fill="#0a0e1e" stroke="#c9a24a" strokeWidth={14} />
    {Array.from({ length: 60 }, (_, i) => <rect key={i} x={100 + rnd(i) * 880} y={700 + rnd(i + 9) * 560} width={8 + rnd(i + 3) * 20} height={6} fill="#ffd27a" opacity={0.7 - dark * 0.4} />)}
    <path d="M540 160 V1310 M80 735 H1000" stroke="#c9a24a" strokeWidth={8} />
    {flash > 0 && <path d="M700 170 L640 420 L700 420 L610 720" stroke="#e8f4ff" strokeWidth={10} fill="none" opacity={flash} />}
    <rect x={40} y={1250} width={1000} height={20} fill="#c9a24a" />
    {Array.from({ length: 11 }, (_, i) => <rect key={i} x={50 + i * 98} y={1270} width={10} height={160} fill="#c9a24a" />)}
    <rect y={1430} width={1080} height={490} fill="#2b2633" />
    <rect y={1418} width={1080} height={14} fill="#c9a24a" />
    <rect width={1080} height={1920} fill="#000" opacity={dark * 0.7} />
    {flash > 0 && <rect width={1080} height={1920} fill="#cfe6ff" opacity={flash * 0.35} />}
  </g>
);

export const PriceTag = () => {
  const f = useCurrentFrame();
  const t = f / 30;
  let sh = 0;
  while (sh < 15 && t >= AT[sh + 1] - 0.06) sh++;
  const s0 = sh === 0 ? 0 : AT[sh] - 0.06;
  const s1 = sh < 15 ? AT[sh + 1] - 0.06 : END;
  const lt = t - s0;
  const p = Math.min(1, lt / (s1 - s0));
  const li = L.findIndex((l, i) => t >= AT[i] && t < AT[i] + l.dur);
  const amp = li >= 0 ? L[li].env[Math.floor((t - AT[li]) * 30)] ?? 0 : 0;
  const flash = sh > 0 ? Math.max(0, 1 - lt / 0.12) : 0;

  /* ── план ── */
  let scene: React.ReactNode = null;
  let cam = { z: 1, x: 540, y: 960, rot: 0 };
  const hoodTag = (x: number, y: number, s = 1) => <Tag x={x} y={y} s={s} text="$0.99" color="#FF3B30" blink={3} t={t} spark />;
  if (sh === 0) {
    cam = { z: 1 + 0.18 * p, x: 540, y: 1100, rot: 0 };
    scene = (
      <g>
        <Street t={t} />
        <g filter="url(#ptGray)">
          {[[120, "$50,000"], [330, "$120,000"], [760, "$50,000"], [930, "$120,000"]].map(([x0, tag], i) => {
            const x = (x0 as number) - lt * 60;
            return (
              <g key={i}>
                <Human kind={i % 2 ? "shopperW" : "shopperM"} x={x} y={FLOOR} s={0.62} t={t} flip pose={{ ...walkA((lt * 60) / 26 + i), wL: [-60, -300], wR: [60, -300] }} ph={i} />
              </g>
            );
          })}
        </g>
        {[[120, "$50,000"], [330, "$120,000"], [760, "$50,000"], [930, "$120,000"]].map(([x0, tag], i) => <Tag key={i} x={(x0 as number) - lt * 60} y={FLOOR - 560} s={0.7} text={tag as string} color="#2ecc71" />)}
        <Hero x={480 + lt * 50} y={FLOOR} s={0.78} t={t} skin="hoodie" emo="tired" amp={amp} pose={{ ...walkA((lt * 50) / 26), itemL: <CrackedPhone /> }} />
        {hoodTag(480 + lt * 50, FLOOR - 690)}
      </g>
    );
  } else if (sh === 1) {
    cam = { z: 1 + 0.06 * p, x: 540, y: 960, rot: 0 };
    scene = (
      <g>
        <Street t={t} />
        <rect width={1080} height={1920} fill="#000" opacity={0.35} />
        <Hero x={540} y={960 + 678 * 2.4} s={2.4} t={t} skin="hoodie" emo="tired" amp={amp} pose={{ itemL: <CrackedPhone /> }} />
        {hoodTag(540, 960 - 290 * 2.4 / 1.6, 2)}
        {[0, 1, 2].map((i) => <path key={i} d={`M${460 + i * 70} ${330 - ((lt * 4 + i) % 1) * 40} l20 -30 l-10 0 l20 -30`} stroke="#ffd166" strokeWidth={6} fill="none" opacity={Math.floor(t * 12 + i) % 2} />)}
      </g>
    );
  } else if (sh === 2) {
    cam = { z: 1.12, x: 560, y: 1050, rot: 0 };
    const laugh = Math.abs(Math.sin(t * 14));
    scene = (
      <g>
        <Street t={t} />
        <Hero x={260} y={FLOOR} s={1.15} t={t} skin="hoodie" emo="tired" amp={amp} pose={{ itemL: <CrackedPhone /> }} />
        {hoodTag(260, FLOOR - 1000)}
        <Human kind="rich" x={700} y={FLOOR} s={1.2} t={t} flip amp={laugh * 0.6} pose={{ wR: [150 + 20 * Math.sin(t * 8), -470], itemR: <g><rect x={-4} y={-30} width={60} height={30} rx={3} fill="#9bc29a" stroke="#1d1a1c" strokeWidth={3} /><text x={26} y={-9} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={16} fill="#2e5a2e">$1</text></g>, head: -6 }} />
        <Tag x={700} y={FLOOR - 990} text="$500,000" color="#2ecc71" />
      </g>
    );
  } else if (sh === 3) {
    const jump = ei(lt, 0, 0.6);
    cam = { z: 1.05, x: 540, y: 1000, rot: 0 };
    const X = 900 - 420 * jump;
    scene = (
      <g>
        <Alley t={t} pan={lt * 140} />
        <Hero x={X} y={FLOOR} s={1.1} t={t} flip skin="hoodie" emo="panic" amp={amp} pose={{ lift: Math.sin(jump * Math.PI) * 140, wL: lt > 0.6 ? [70, -560] : [-60, -420], itemL: <CrackedPhone glow={0.6} />, wR: lt > 0.6 ? [40, -660] : [74, -300], head: 8 }} />
        {hoodTag(X, FLOOR - 950)}
      </g>
    );
  } else if (sh === 4) {
    cam = { z: 1, x: 540, y: 960, rot: 0 };
    scene = (
      <g>
        <Alley t={t} pan={60} />
        <Hero x={360} y={1380} s={1.35} t={t} skin="hoodie" emo="scheming" amp={amp} pose={{ head: 14, itemL: <CrackedPhone /> }} look={[0.6, 0.6]} />
        {hoodTag(360, 1380 - 1130)}
        {/* передний план от асфальта: ливнёвка и монета */}
        <rect y={1500} width={1080} height={420} fill="#202027" />
        <g transform="translate(640 1640)">
          <rect x={-220} y={-60} width={440} height={140} rx={10} fill="#2c2c34" stroke="#0b0b10" strokeWidth={6} />
          {Array.from({ length: 9 }, (_, i) => <rect key={i} x={-200 + i * 46} y={-44} width={24} height={108} rx={4} fill="#0b0b10" />)}
          <g transform={`rotate(${Math.sin(t * 2) * 4})`}>
            <ellipse cx={0} cy={-40} rx={58} ry={58} fill="#ffd21f" stroke="#8a6a00" strokeWidth={8} />
            <text x={0} y={-22} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={54} fill="#8a6a00">$1</text>
            <path d="M-30 -80 l20 0" stroke="#fff" strokeWidth={8} opacity={0.5 + 0.5 * Math.sin(t * 10)} />
          </g>
        </g>
      </g>
    );
  } else if (sh === 5) {
    const coin = ei(lt, 0, 1.2);
    const buy = lt > 1.25;
    cam = { z: 1, x: 540, y: 960, rot: 0 };
    scene = (
      <g>
        <rect width={1080} height={1920} fill="#0b1320" />
        <g transform="translate(540 980) rotate(-6)">
          <rect x={-260} y={-480} width={520} height={960} rx={60} fill="#111" stroke="#2a2a2a" strokeWidth={10} />
          <rect x={-232} y={-440} width={464} height={880} rx={36} fill={buy ? "#00F0FF" : "#132a3a"} />
          <path d="M-200 -380 L-60 -240 L-100 -120 L40 0 M-60 -240 L120 -280" stroke="#e8ffff" strokeWidth={5} fill="none" opacity={0.8} />
          <text x={0} y={-150} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={42} fill={buy ? "#032" : "#9fdcff"}>ТОВАР: ТЫ</text>
          <text x={0} y={-80} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={72} fill={buy ? "#032" : "#ff3b30"}>$0.99</text>
          <rect x={-180} y={60} width={360} height={110} rx={24} fill={buy ? "#fff" : "#00F0FF"} />
          <text x={0} y={132} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={40} fill="#032">КУПИТЬ СЕБЯ</text>
        </g>
        <g transform={`translate(${900 - 320 * coin} ${1500 - 400 * coin})`}>
          <ellipse cx={0} cy={0} rx={70} ry={70} fill="#ffd21f" stroke="#8a6a00" strokeWidth={8} />
          <text x={0} y={22} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={64} fill="#8a6a00">$1</text>
        </g>
        {buy && <circle cx={540} cy={1100} r={100 + (lt - 1.25) * 1400} fill="none" stroke="#00F0FF" strokeWidth={30} opacity={Math.max(0, 1 - (lt - 1.25) * 1.5)} />}
      </g>
    );
  } else if (sh === 6) {
    const turn = Math.cos(Math.min(1, lt / 1.2) * Math.PI);
    const skin = lt < 0.6 ? "hoodie" : "bomber";
    cam = { z: 1.05, x: 540, y: 1000, rot: 0 };
    scene = (
      <g>
        <Street t={t} night={1} />
        <g transform={`translate(540 0) scale(${Math.abs(turn) < 0.08 ? 0.08 : turn} 1) translate(-540 0)`}>
          <Hero x={540} y={FLOOR} s={1.1} t={t} skin={skin} emo="smug" amp={amp} pose={{ itemL: <CrackedPhone glow={1} /> }} />
        </g>
        {Array.from({ length: 40 }, (_, i) => {
          const a = rnd(i) * Math.PI * 2;
          const r = lt * (300 + rnd(i + 3) * 600);
          return <circle key={i} cx={540 + Math.cos(a) * r} cy={900 + Math.sin(a) * r} r={6 + rnd(i + 5) * 10} fill={i % 2 ? "#00F0FF" : "#ffd21f"} opacity={Math.max(0, 1 - lt / 1.6)} />;
        })}
        {lt > 0.7 && <Tag x={540} y={FLOOR - 950} text="ВЛАДЕЛЕЦ: САМ СЕБЕ" color="#00F0FF" s={0.85} />}
      </g>
    );
  } else if (sh === 7) {
    cam = { z: 1.06 + 0.06 * p, x: 540, y: 1000, rot: 0 };
    const X = 300 + lt * 120;
    scene = (
      <g>
        <Exchange t={t} />
        <Hero x={X} y={FLOOR} s={1.05} t={t} skin="bomber" emo="smug" amp={amp} pose={{ ...walkA((lt * 120) / 30), wL: [40, -560], itemL: <CrackedPhone glow={1} />, wR: [90, -440] }} />
        <Tag x={X} y={FLOOR - 900} text={fmt(1000 + lt * 400000)} color="#FFD700" s={0.9} />
        {Array.from({ length: 14 }, (_, i) => {
          const a = t * 2 + (i / 14) * Math.PI * 2;
          return <rect key={i} x={X + Math.cos(a) * 260 - 30} y={900 + Math.sin(a) * 120 - 16} width={60} height={32} rx={4} fill="#9bc29a" stroke="#2e5a2e" strokeWidth={3} transform={`rotate(${a * 40} ${X + Math.cos(a) * 260} ${900 + Math.sin(a) * 120})`} />;
        })}
      </g>
    );
  } else if (sh === 8) {
    const half = p > 0.5;
    cam = { z: 1, x: 540, y: 960, rot: 0 };
    scene = half ? (
      <g>
        <Street t={t} night={1} />
        <g transform="translate(560 1430)">
          <path d="M-300 -60 C-280 -160 -160 -200 0 -200 C160 -200 260 -160 320 -60 L320 0 L-300 0 Z" fill="#0b0b0f" stroke="#00F0FF" strokeWidth={6} />
          <path d="M-150 -190 C-100 -260 80 -260 140 -190 Z" fill="#1d2a3a" stroke="#00F0FF" strokeWidth={4} />
          {[-180, 200].map((x) => <circle key={x} cx={x} cy={0} r={52} fill="#111" stroke="#666" strokeWidth={8} />)}
          <ellipse cx={0} cy={20} rx={380} ry={18} fill="#00F0FF" opacity={0.4} />
        </g>
        <Hero x={260} y={FLOOR} s={0.95} t={t} skin="bomber" emo="smug" amp={amp} pose={{ itemL: <CrackedPhone glow={1} />, wR: [140, -520] }} />
        <Tag x={300} y={FLOOR - 860} text={fmt(10_000_000 + (p - 0.5) * 2 * 990_000_000)} color="#FFD700" s={0.9} />
      </g>
    ) : (
      <g>
        <rect width={1080} height={1920} fill="#2b2350" />
        <rect x={290} y={160} width={500} height={1270} fill="#5a7aa8" stroke="#1d2a3a" strokeWidth={10} />
        {Array.from({ length: 60 }, (_, i) => <rect key={i} x={310 + (i % 5) * 96} y={190 + Math.floor(i / 5) * 100} width={80} height={80} fill="#9fd0ff" opacity={0.5} />)}
        <g transform={`translate(540 800) rotate(-8) scale(${ei(lt, 0, 0.3, 0.4, 1)})`}>
          <rect x={-260} y={-90} width={520} height={180} rx={20} fill="#e00000" stroke="#fff" strokeWidth={12} />
          <text x={0} y={40} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={130} fill="#fff">SOLD</text>
        </g>
        <rect y={1430} width={1080} height={490} fill="#3a3b44" />
      </g>
    );
  } else if (sh === 9) {
    const gold = Math.max(0, 1 - lt / 0.5);
    cam = { z: 1.15 - 0.05 * p, x: 540, y: 980, rot: 0 };
    scene = (
      <g>
        <Penthouse t={t} />
        <Hero x={540} y={FLOOR} s={1.2} t={t} skin={lt < 0.25 ? "bomber" : "boss"} emo="rich" amp={amp} pose={{ itemL: <CrackedPhone glow={1} />, wR: [120, -420] }} />
        <Tag x={540} y={FLOOR - 1130} text="$1,000,000,000" color="#FFD700" s={0.85} />
        <rect width={1080} height={1920} fill="#ffd21f" opacity={gold * 0.8} />
      </g>
    );
  } else if (sh === 10) {
    cam = { z: 1 + 0.25 * p, x: 540, y: 600, rot: 0 };
    const v = ei(lt, 0.2, 2.6, 1_000_000_000, 999_999_999_999);
    scene = (
      <g>
        <Penthouse t={t} />
        <Hero x={420} y={FLOOR} s={1.05} t={t} skin="boss" emo="smug" amp={amp} pose={{ wR: [110, -930], itemL: <CrackedPhone glow={1} /> }} />
        <Tag x={480} y={FLOOR - 1010} text={lt > 2.6 ? "$999,999,999" : fmt(Math.min(999_999_999, v / 1000))} color="#FFD700" s={0.9} />
      </g>
    );
  } else if (sh === 11) {
    cam = { z: 1, x: 540, y: 960, rot: 0 };
    const kneel = ei(lt, 0.6, 1.2);
    scene = (
      <g>
        <Street t={t} night={1} billboard />
        <Human kind="rich" x={540} y={FLOOR} s={1.2} t={t} amp={kneel > 0.5 ? 0.5 : 0} pose={{ lift: -190 * kneel, aL: [-30 - 110 * kneel, -26], aR: [30 - 90 * kneel, -26], wL: [-120, -560], wR: [120, -560], head: -18, look: 0 }} />
        <Tag x={540} y={FLOOR - 1000 + 190 * kneel * 1.2} text="$500,000" color="#2ecc71" s={0.8} />
      </g>
    );
  } else if (sh === 12) {
    const lightning = lt > 0.3 && lt < 0.5 ? 1 : lt > 0.6 && lt < 0.7 ? 0.7 : 0;
    cam = { z: 1.2 + 0.4 * p, x: 520, y: 560, rot: 0 };
    scene = (
      <g>
        <Penthouse t={t} dark={ei(lt, 0, 0.3)} flash={lightning} />
        <Hero x={520} y={FLOOR} s={1.1} t={t} skin="boss" emo="panic" amp={amp} pose={{ itemL: <CrackedPhone glow={1} /> }} />
        <Tag x={520} y={FLOOR - 1050} text={lt > 0.8 ? "ПРОДАНО!" : "$999,999,999"} color={lt > 0.8 ? "#FF3B30" : "#FFD700"} blink={lt > 0.8 ? 6 : 0} t={t} />
      </g>
    );
  } else if (sh === 13) {
    const knock = [0.15, 0.55, 0.95].some((k) => lt > k && lt < k + 0.12);
    const caseK = ei(lt, 1.3, 2.4);
    cam = { z: 1, x: 540, y: 960, rot: 0 };
    scene = (
      <g>
        <rect width={1080} height={1920} fill="#0b0a10" />
        <g transform={`translate(${knock ? 6 : 0} 0)`}>
          <rect x={190} y={200} width={700} height={1380} fill="#2a1d14" stroke="#c9a24a" strokeWidth={14} />
          <rect x={250} y={260} width={580} height={580} fill="#3a2a1e" />
          <rect x={250} y={900} width={580} height={600} fill="#3a2a1e" />
          <circle cx={820} cy={880} r={22} fill="#c9a24a" />
        </g>
        <rect x={190} y={1580} width={700} height={12} fill="#ffd27a" opacity={0.8} />
        <rect y={1592} width={1080} height={328} fill="#1a1620" />
        <g transform={`translate(${540 - 200 + 200 * caseK} ${1650})`} opacity={caseK > 0 ? 1 : 0}>
          <rect x={-220} y={-60} width={440} height={120} rx={14} fill="#111" stroke="#666" strokeWidth={6} />
          <text x={0} y={16} textAnchor="middle" fontFamily={MONT} fontWeight={900} fontSize={40} fill="#c9c9c9">$1,000,000,000</text>
        </g>
      </g>
    );
  } else if (sh === 14) {
    cam = { z: 1 + 0.5 * ei(lt, 0, 0.5), x: 540, y: 760, rot: 0 };
    scene = (
      <g>
        <rect width={1080} height={1920} fill="#050507" />
        {[[200, 520], [880, 560]].map(([x, y], i) => <g key={i} opacity={ei(lt, 0.6, 1.2)}><ellipse cx={x} cy={y} rx={30} ry={14} fill="#ff1f1f" /><ellipse cx={x} cy={y} rx={70} ry={34} fill="#ff1f1f" opacity={0.25} /></g>)}
        <Hero x={540} y={960 + 678 * 2.6} s={2.6} t={t} skin="boss" emo="shocked" amp={0} pose={{}} />
      </g>
    );
  } else {
    scene = <rect width={1080} height={1920} fill="#000" />;
  }

  /* ── пословные прыгающие субтитры ── */
  const sub = (() => {
    if (li < 0 || sh === 15) return null;
    const words = L[li].text.split(/\s+/).filter((w) => w !== "—");
    const tot = words.reduce((a, w) => a + w.length + 1, 0);
    const u = (t - AT[li]) / L[li].dur;
    let acc = 0;
    let wi = 0;
    for (let i = 0; i < words.length; i++) {
      acc += (words[i].length + 1) / tot;
      if (u < acc) {
        wi = i;
        break;
      }
      wi = i;
    }
    const st = Math.max(0, wi - 1);
    const chunk = words.slice(st, wi + 1);
    const pop = 1 + 0.18 * Math.max(0, 1 - ((u - (acc - (words[wi].length + 1) / tot)) * L[li].dur) / 0.12);
    return (
      <div style={{ position: "absolute", left: 60, width: 860, top: 1240, textAlign: "center", fontFamily: MONT, fontWeight: 900, fontSize: 84, lineHeight: 1.05, textTransform: "uppercase", WebkitTextStroke: "14px #000", paintOrder: "stroke fill" }}>
        {chunk.map((w, i) => {
          const isAcc = w.replace(/[^А-ЯЁA-Z]/g, "").length >= 3 && w === w.toUpperCase();
          const cur = st + i === wi;
          return <span key={i} style={{ display: "inline-block", margin: "0 12px", color: isAcc ? ACC[li] : "#fff", transform: `scale(${cur ? pop : 0.86})` }}>{w}</span>;
        })}
      </div>
    );
  })();

  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <defs>
          <filter id="ptGray"><feColorMatrix type="saturate" values="0" /></filter>
        </defs>
        <g transform={`translate(540 960) scale(${cam.z}) rotate(${cam.rot}) translate(${-cam.x} ${-cam.y + (960 - cam.y) * 0})`}>{scene}</g>
      </svg>
      {sh === 15 && (
        <AbsoluteFill style={{ alignItems: "center", justifyContent: "center", flexDirection: "column", gap: 40 }}>
          <div style={{ fontFamily: MONT, fontWeight: 900, fontSize: 150, color: "#FF3B30", textShadow: "0 0 40px #ff0000", transform: `scale(${1 + 0.04 * Math.sin(t * 10)})` }}>ПРОДАНО</div>
          <div style={{ fontFamily: MONT, fontWeight: 900, fontSize: 70, color: "#fff", opacity: ei(lt, 0.2, 0.6), textAlign: "center", width: 860 }}>А СКОЛЬКО СТОИШЬ ТЫ?</div>
        </AbsoluteFill>
      )}
      {sub}
      <AbsoluteFill style={{ background: "radial-gradient(85% 70% at 50% 45%, rgba(0,0,0,0) 62%, rgba(0,0,0,.5) 100%)", pointerEvents: "none" }} />
      <AbsoluteFill style={{ background: `rgba(255,255,255,${flash})`, pointerEvents: "none" }} />
      {/* звук */}
      <Sequence from={Math.round((AT[6] - 0.06) * 30)} durationInFrames={Math.round((AT[12] - AT[6]) * 30)} layout="none">
        <Audio src={staticFile("audio/price/sfx_phonk.mp3")} loop volume={(fr) => 0.16 * Math.min(1, fr / 20) * Math.max(0, Math.min(1, ((AT[12] - AT[6]) * 30 - fr) / 45))} />
      </Sequence>
      {AT.map((a, i) => (
        <Sequence key={`s${i}`} from={Math.max(0, Math.round((a - 0.06) * 30))} layout="none">
          <Audio src={staticFile(`audio/price/sfx_s${String(i).padStart(2, "0")}.mp3`)} volume={i === 15 ? 0.9 : 0.32} />
        </Sequence>
      ))}
      {L.map((l, i) => (
        <Sequence key={l.id} from={Math.round(AT[i] * 30)} layout="none">
          <Audio src={staticFile(`audio/price/${l.id}.mp3`)} volume={1} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
