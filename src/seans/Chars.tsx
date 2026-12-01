import React from "react";
import { random } from "remotion";
import { DimaFace } from "../train/GostOld";

/**
 * «Сеанс в восемь» — 2D-герои. Риг по железным правилам:
 * кости — вложенные <g> с осью ровно в суставе, нахлёст 6px, round caps; локоть 0..115° только вперёд/вверх;
 * глаза и веки в clipPath; предмет в руке между ладонью (back) и пальцами (front); пальцы веером из своих костяшек
 * с зазором > обводки, большой палец сбоку; ноги всегда целые, колено не выгибается назад.
 * Тень формы: копия фигуры через <use> в режиме multiply под градиентной маской. Падающая тень — размытый эллипс.
 * Система координат фигуры: стопы (0,0), рост ~1060 (вверх — минус).
 */
export const LINE = "#2a1f1c";
const OL = 7;
const SKIN = "#dcb79b";
const SKIN_SH = "#b88f76";
const KUZ_SKIN = "#c9a68c"; // землистый

export type Who = "sasha" | "kuz" | "rustem" | "bugor" | "ilya" | "extra";
export type HandShape = "open" | "grip" | "point" | "pocket" | "relax";
export type Item = "broom" | "vcr" | "suitcase" | "cig" | null;
export type Emo = "neutral" | "angry" | "worried" | "sad" | "smirk" | "scared" | "hard";
export type Pose = {
  lean?: number;
  head?: number;
  lSh?: number; lEl?: number; lDir?: 1 | -1; lHand?: number; lShape?: HandShape;
  rSh?: number; rEl?: number; rDir?: 1 | -1; rHand?: number; rShape?: HandShape;
  lHip?: number; lKn?: number; rHip?: number; rKn?: number;
  bob?: number;
};
type Hat = "none" | "kepka" | "ushanka" | "petushok" | "aero";
type Outfit = { top: string; topSh: string; pants: string; pantsSh: string; shoe: string; stripe?: string; sleeve: string; kind: "sport" | "vatnik" | "coat" | "leather" | "alaska" };
const OUT: Record<Exclude<Who, "extra">, Outfit> = {
  sasha: { top: "#3b4d63", topSh: "#2a384a", pants: "#3b4d63", pantsSh: "#2a384a", shoe: "#26262a", stripe: "#e9e4d6", sleeve: "#3b4d63", kind: "sport" },
  kuz: { top: "#4b5045", topSh: "#363a31", pants: "#33353a", pantsSh: "#25272b", shoe: "#241f1c", sleeve: "#4b5045", kind: "vatnik" },
  rustem: { top: "#6b4e3a", topSh: "#4f3828", pants: "#3a3633", pantsSh: "#2a2725", shoe: "#241f1c", sleeve: "#6b4e3a", kind: "coat" },
  bugor: { top: "#2b2422", topSh: "#1b1615", pants: "#383b42", pantsSh: "#27292e", shoe: "#1a1a1c", sleeve: "#2b2422", kind: "leather" },
  ilya: { top: "#7a3b30", topSh: "#5a2a22", pants: "#2e3440", pantsSh: "#1f242c", shoe: "#d6d0c2", stripe: "#e9e4d6", sleeve: "#7a3b30", kind: "sport" },
};
const EXTRA_TOPS: [string, string, Outfit["kind"]][] = [
  ["#2e2725", "#1d1817", "leather"], ["#3c4a3a", "#2b3629", "alaska"], ["#4b5045", "#363a31", "vatnik"],
  ["#4a3b5c", "#352a43", "sport"], ["#5a4636", "#41322a", "coat"], ["#2f3c4f", "#222c3a", "sport"], ["#5b3a34", "#432a26", "alaska"],
];
const extraOutfit = (seed: number): Outfit => {
  const [top, topSh, kind] = EXTRA_TOPS[Math.floor(random(`et${seed}`) * EXTRA_TOPS.length)];
  const p = ["#2f3238", "#3a3d44", "#2b2d30", "#3b3a36"][Math.floor(random(`ep${seed}`) * 4)];
  return { top, topSh, pants: p, pantsSh: "#202226", shoe: "#1c1c1e", sleeve: top, kind, stripe: kind === "sport" ? "#cfc9b8" : undefined };
};
const extraHat = (seed: number): Hat => (["kepka", "ushanka", "petushok", "none", "aero", "kepka"] as Hat[])[Math.floor(random(`eh${seed}`) * 6)];
const clampE = (e = 0) => Math.max(0, Math.min(115, e));

const Seg = ({ len, w, c }: { len: number; w: number; c: string }) => (
  <>
    <line x1={0} y1={-6} x2={0} y2={len} stroke={LINE} strokeWidth={w + OL * 2} strokeLinecap="round" />
    <line x1={0} y1={-6} x2={0} y2={len} stroke={c} strokeWidth={w} strokeLinecap="round" />
  </>
);

// ── Кисть ────────────────────────────────────────────────────────
/** Ладонь: трапеция с бугром большого пальца; нижний край (костяшки) на y≈52. */
export const Palm = ({ side }: { side: number }) => (
  <g>
    <path d="M-25 2 C-28 20 -29 38 -27 52 L27 52 C29 38 28 20 25 2 C14 -6 -14 -6 -25 2 Z" fill={SKIN} stroke={LINE} strokeWidth={5} strokeLinejoin="round" />
    <path d={`M${-side * 22} 6 C${-side * 26} 22 ${-side * 24} 40 ${-side * 18} 50`} stroke={SKIN_SH} strokeWidth={6} fill="none" strokeLinecap="round" />
  </g>
);
/** Палец-капсула, сужается к кончику; растёт из костяшки (x,y) под углом a (° от оси кисти). */
const finger = (x: number, y: number, a: number, len: number, w: number) => {
  const r = (a * Math.PI) / 180, dx = -Math.sin(r), dy = Math.cos(r);
  const nx = dy, ny = -dx, w0 = w / 2, w1 = w * 0.42;
  const ex = x + dx * len, ey = y + dy * len;
  return `M${x + nx * w0} ${y + ny * w0} L${ex + nx * w1} ${ey + ny * w1} A${w1} ${w1} 0 0 1 ${ex - nx * w1} ${ey - ny * w1} L${x - nx * w0} ${y - ny * w0} Z`;
};
// костяшки с шагом 14 при ширине пальца 9 → зазор 5 > обводки 4; основания на y=44 — под краем ладони (нахлёст 6–8px)
const KN = [-21, -7, 7, 21];
export const Fingers = ({ shape, side }: { shape: HandShape; side: number }) => {
  if (shape === "pocket") return null;
  // большой палец на внутренней стороне (-side), указательный — ближайший к нему
  const idxOf = (k: number) => (side > 0 ? k : 3 - k); // 0 указательный … 3 мизинец
  const lens = [32, 37, 34, 27];
  let d = "";
  const crease: string[] = [];
  KN.forEach((x, k) => {
    const f = idxOf(k);
    if (shape === "open") d += finger(x, 44, (k - 1.5) * 10, lens[f], 9);
    if (shape === "relax") d += finger(x, 44, (k - 1.5) * 6, lens[f] * 0.8, 9);
    if (shape === "grip") {
      d += finger(x, 44, 0, 15, 9);
      crease.push(`M${x - 3} 55 Q${x} 58 ${x + 3} 55`);
    }
    if (shape === "point") d += f === 0 ? finger(x, 44, 0, 46, 9) : finger(x, 44, 0, 13, 9);
  });
  const tx = -side * 27;
  d += finger(tx, 14, -side * (shape === "grip" ? 28 : 40), shape === "grip" ? 20 : 25, 10);
  return (
    <g>
      <path d={d} fill={SKIN} stroke={LINE} strokeWidth={4} strokeLinejoin="round" />
      {crease.map((c, i) => <path key={i} d={c} stroke={SKIN_SH} strokeWidth={2.5} fill="none" />)}
    </g>
  );
};

// ── Предметы ─────────────────────────────────────────────────────
const Broom = () => (
  <g>
    <line x1={0} y1={-330} x2={0} y2={420} stroke={LINE} strokeWidth={22} strokeLinecap="round" />
    <line x1={0} y1={-330} x2={0} y2={420} stroke="#7d5e40" strokeWidth={13} strokeLinecap="round" />
    <line x1={-3} y1={-320} x2={-3} y2={410} stroke="#9a7a58" strokeWidth={3} />
    <path d="M-12 400 C-40 470 -70 540 -90 610 L90 610 C70 540 40 470 12 400 Z" fill="#8f7444" stroke={LINE} strokeWidth={6} strokeLinejoin="round" />
    {[-70, -45, -20, 5, 30, 55, 75].map((x) => <line key={x} x1={x * 0.18} y1={420} x2={x * 1.2} y2={606} stroke="#6a5530" strokeWidth={4} />)}
    <path d="M-30 446 Q0 456 30 446" stroke="#4a3626" strokeWidth={9} fill="none" />
  </g>
);
export const Vcr = () => (
  <g>
    <rect x={-170} y={-48} width={340} height={96} rx={8} fill="#2a2a2d" stroke={LINE} strokeWidth={6} />
    <rect x={-166} y={-44} width={332} height={10} fill="#3c3c40" />
    <rect x={-150} y={-28} width={170} height={22} rx={3} fill="#121214" />
    <rect x={40} y={-30} width={92} height={30} rx={3} fill="#22322a" />
    <text x={86} y={-9} fontSize={20} fill="#9fe3a8" textAnchor="middle" fontFamily="monospace">19:40</text>
    {[0, 1, 2, 3].map((i) => <rect key={i} x={-140 + i * 34} y={14} width={24} height={12} rx={2} fill="#7f7f78" />)}
    <text x={-150} y={44} fontSize={15} fill="#a9a9a1" fontFamily="sans-serif">ЭЛЕКТРОНИКА ВМ-12</text>
    <path d="M150 20 C190 30 200 70 180 110" stroke="#1a1a1a" strokeWidth={6} fill="none" />
  </g>
);
const Suitcase = () => (
  <g>
    <path d="M-30 0 Q-30 -26 0 -26 Q30 -26 30 0" fill="none" stroke={LINE} strokeWidth={10} />
    <rect x={-120} y={0} width={240} height={170} rx={14} fill="#6e5034" stroke={LINE} strokeWidth={6} />
    <rect x={-112} y={6} width={224} height={20} rx={8} fill="#80603f" />
    <line x1={-120} y1={40} x2={120} y2={40} stroke="#4f3822" strokeWidth={6} />
    <rect x={-90} y={30} width={22} height={18} fill="#a8945a" />
    <rect x={68} y={30} width={22} height={18} fill="#a8945a" />
  </g>
);
const ItemG = ({ item, counter, t }: { item: Item; counter: number; t: number }) => {
  if (!item) return null;
  if (item === "broom") return <g transform={`translate(0 30) rotate(${counter + 8})`}><Broom /></g>;
  if (item === "vcr") return <g transform={`translate(0 30) rotate(${counter})`}><g transform="translate(-150 0)"><Vcr /></g></g>;
  if (item === "cig")
    return (
      <g transform={`translate(0 52) rotate(${counter - 90})`}>
        <rect x={-4} y={-4} width={46} height={8} rx={3} fill="#eee6d6" stroke={LINE} strokeWidth={2} />
        <circle cx={44} cy={0} r={4} fill="#ff8a3c" />
      </g>
    );
  return <g transform={`translate(0 40) rotate(${counter})`}><Suitcase /></g>;
};

// ── Рука: проход back (рукав+ладонь+предмет) и front (пальцы) ─────
const Arm = ({ side, sh = 0, el = 0, dir = 1, hand = 0, shape = "relax", item = null, layer, o, paint = 0, lean = 0, t }: {
  side: -1 | 1; sh?: number; el?: number; dir?: 1 | -1; hand?: number; shape?: HandShape; item?: Item; layer: "back" | "front"; o: Outfit; paint?: number; lean?: number; t: number;
}) => {
  const rs = -side * sh, re = side * dir * clampE(el), rh = hand;
  const counter = -(rs + re + rh + lean);
  const back = layer === "back";
  const quilt = o.kind === "vatnik" || o.kind === "alaska";
  return (
    <g transform={`translate(${side * 108} -300) rotate(${rs})`}>
      {back && <Seg len={170} w={o.kind === "alaska" ? 66 : 58} c={o.sleeve} />}
      {back && o.stripe && <line x1={side * 14} y1={0} x2={side * 14} y2={168} stroke={o.stripe} strokeWidth={7} />}
      {back && quilt && [40, 85, 130].map((y) => <line key={y} x1={-26} y1={y} x2={26} y2={y} stroke={o.topSh} strokeWidth={5} />)}
      {back && o.kind === "leather" && <line x1={side * -12} y1={10} x2={side * -16} y2={160} stroke="#5a4e48" strokeWidth={4} opacity={0.7} />}
      <g transform={`translate(0 170) rotate(${re})`}>
        {back && <Seg len={150} w={o.kind === "alaska" ? 58 : 50} c={o.sleeve} />}
        {back && o.stripe && <line x1={side * 12} y1={-4} x2={side * 12} y2={146} stroke={o.stripe} strokeWidth={7} />}
        {back && quilt && [30, 75].map((y) => <line key={y} x1={-23} y1={y} x2={23} y2={y} stroke={o.topSh} strokeWidth={5} />)}
        {back && paint > 0 && (
          <g fill="#a3342b" opacity={0.95}>
            <path d="M-22 40 C-6 30 14 44 20 60 C10 74 -14 70 -22 58 Z" />
            <path d="M-12 90 C2 84 16 92 18 104 C6 112 -10 108 -12 98 Z" />
            <circle cx={14} cy={20} r={6} />
          </g>
        )}
        {back && <rect x={-29} y={128} width={58} height={22} rx={8} fill={paint ? "#a3342b" : o.topSh} stroke={LINE} strokeWidth={5} />}
        <g transform={`translate(0 150) rotate(${rh})`}>
          {back && shape !== "pocket" && <Palm side={side} />}
          {back && paint > 0 && shape !== "pocket" && (
            <g fill="#a3342b">
              <circle cx={-8} cy={18} r={7} />
              <circle cx={10} cy={32} r={5} />
            </g>
          )}
          {back && <ItemG item={item} counter={counter} t={t} />}
          {!back && <Fingers shape={shape} side={side} />}
        </g>
      </g>
    </g>
  );
};

const Leg = ({ side, hip = 0, kn = 0, o }: { side: -1 | 1; hip?: number; kn?: number; o: Outfit }) => (
  <g transform={`translate(${side * 52} -400) rotate(${hip})`}>
    <Seg len={205} w={78} c={side < 0 ? o.pants : o.pantsSh} />
    {o.stripe && <line x1={side * -30} y1={0} x2={side * -30} y2={205} stroke={o.stripe} strokeWidth={8} />}
    <path d="M-20 120 Q0 132 20 120" stroke={o.pantsSh} strokeWidth={4} fill="none" opacity={0.8} />
    {/* колено: голень отклоняется только назад, 0..40° */}
    <g transform={`translate(0 205) rotate(${-Math.max(0, Math.min(40, kn)) * 0.6})`}>
      <Seg len={175} w={68} c={side < 0 ? o.pants : o.pantsSh} />
      {o.stripe && <line x1={side * -26} y1={-4} x2={side * -26} y2={170} stroke={o.stripe} strokeWidth={8} />}
      <g transform="translate(0 182)">
        <path d={`M-36 -16 Q-38 18 ${side * 8} 22 L${side * 64} 22 Q${side * 74} 0 ${side * 40} -18 Z`} fill={o.shoe} stroke={LINE} strokeWidth={6} strokeLinejoin="round" />
        <path d={`M-30 16 L${side * 60} 16`} stroke="#4a4a4e" strokeWidth={4} />
      </g>
    </g>
  </g>
);

// ── Лица с мимикой ───────────────────────────────────────────────
type FaceP = { t: number; mouth?: number; look?: [number, number]; eyes?: number; fear?: number; emo?: Emo; seed?: number; cig?: Cig };
export type Cig = "filter" | "papirosa" | null;
const Eye = ({ id, cx, cy, open, look, iris, skin, white = "#efe8de", veins = 0, pr = 1 }: { id: string; cx: number; cy: number; open: number; look: [number, number]; iris: string; skin: string; white?: string; veins?: number; pr?: number }) => {
  const rx = 62, ry = 46;
  const up = cy - ry + (1 - Math.min(1, open)) * ry * 1.85;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <ellipse cx={cx} cy={cy} rx={rx} ry={ry} />
        </clipPath>
      </defs>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill={white} />
      <g clipPath={`url(#${id})`}>
        {veins > 0 && <path d={`M${cx - 62} ${cy - 4} l20 4 l10 -6 M${cx + 62} ${cy + 6} l-22 -2 l-10 7 M${cx - 58} ${cy + 18} l18 -4`} stroke="#b0443c" strokeWidth={2.5} fill="none" opacity={veins} />}
        <circle cx={cx + look[0] * 22} cy={cy + look[1] * 12} r={30} fill={iris} stroke={LINE} strokeWidth={4} />
        <circle cx={cx + look[0] * 22} cy={cy + look[1] * 12} r={15 * pr} fill="#100c0c" />
        <circle cx={cx + look[0] * 22 - 10} cy={cy + look[1] * 12 - 11} r={6} fill="#fff" />
        <rect x={cx - rx - 4} y={cy - ry - 4} width={rx * 2 + 8} height={16} fill="#000" opacity={0.15} />
        {/* прямое веко -_- (кожа внутри клипа) */}
        <rect x={cx - rx - 4} y={cy - ry - 80} width={rx * 2 + 8} height={up - (cy - ry - 80)} fill={skin} />
        <line x1={cx - rx} y1={up} x2={cx + rx} y2={up} stroke={LINE} strokeWidth={8} strokeLinecap="round" />
      </g>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="none" stroke={LINE} strokeWidth={6} />
    </g>
  );
};
const MouthE = ({ y, open, w = 70, emo }: { y: number; open: number; w?: number; emo: Emo }) => {
  if (open > 0.15) {
    const dn = emo === "angry" || emo === "hard" ? 8 : emo === "sad" || emo === "worried" || emo === "scared" ? 14 : 0;
    return (
      <g>
        <path d={`M${-w} ${y + dn} Q0 ${y + 16 + open * 50} ${w} ${y + dn} Q0 ${y + 4} ${-w} ${y + dn} Z`} fill="#4a2220" stroke={LINE} strokeWidth={6} strokeLinejoin="round" />
        {(emo === "angry" || emo === "hard") && <path d={`M${-w * 0.7} ${y + 8} L${w * 0.7} ${y + 8} L${w * 0.6} ${y + 20} L${-w * 0.6} ${y + 20} Z`} fill="#e9e2d2" />}
      </g>
    );
  }
  if (emo === "smirk") return <path d={`M${-w} ${y + 6} Q${-10} ${y + 10} ${w} ${y - 14}`} fill="none" stroke={LINE} strokeWidth={7} strokeLinecap="round" />;
  if (emo === "angry" || emo === "hard") return <path d={`M${-w} ${y + 14} Q0 ${y - 6} ${w} ${y + 14}`} fill="none" stroke={LINE} strokeWidth={8} strokeLinecap="round" />;
  if (emo === "sad" || emo === "worried" || emo === "scared") return <path d={`M${-w * 0.85} ${y + 16} Q0 ${y - 8} ${w * 0.85} ${y + 16}`} fill="none" stroke={LINE} strokeWidth={7} strokeLinecap="round" />;
  return <path d={`M${-w} ${y} Q0 ${y + 6} ${w} ${y}`} fill="none" stroke={LINE} strokeWidth={7} strokeLinecap="round" />;
};
/** Брови по эмоции: (dy внутреннего края, dy внешнего края) */
const BROW: Record<Emo, [number, number]> = { neutral: [0, 0], angry: [62, -22], hard: [38, -10], worried: [-56, 8], scared: [-70, -16], sad: [-44, 34], smirk: [0, 0] };
const PUPIL: Record<Emo, number> = { neutral: 1, angry: 0.85, hard: 0.9, worried: 0.8, scared: 0.55, sad: 1.1, smirk: 1 };

/** Сигарета в углу рта: тлеющий кончик + дым вверх. kind filter — с фильтром, papirosa — беломор. */
const CigG = ({ t, kind, x, y, seed = 0 }: { t: number; kind: "filter" | "papirosa"; x: number; y: number; seed?: number }) => {
  const L = kind === "papirosa" ? 170 : 150;
  const glow = 0.75 + Math.sin(t * 3.1 + seed) * 0.25;
  const rot = 10 + Math.sin(t * 0.8 + seed) * 3;
  const a = (rot * Math.PI) / 180;
  const ex = x + Math.cos(a) * L, ey = y + Math.sin(a) * L;
  return (
    <g>
      <g transform={`translate(${x} ${y}) rotate(${rot})`}>
        {kind === "papirosa" ? (
          <>
            <rect x={-6} y={-11} width={86} height={22} rx={4} fill="#e8dfc8" stroke={LINE} strokeWidth={5} />
            <path d="M14 -11 L20 11 M30 -11 L24 11" stroke="#b9ae94" strokeWidth={3} />
            <rect x={80} y={-12} width={L - 80} height={24} rx={4} fill="#f4f0e6" stroke={LINE} strokeWidth={5} />
          </>
        ) : (
          <>
            <rect x={-6} y={-12} width={52} height={24} rx={4} fill="#c98a4a" stroke={LINE} strokeWidth={5} />
            <rect x={46} y={-12} width={L - 46} height={24} rx={4} fill="#f4f0e6" stroke={LINE} strokeWidth={5} />
          </>
        )}
        <rect x={L - 8} y={-12} width={14} height={24} rx={4} fill="#8a8580" />
        <circle cx={L + 6} cy={0} r={13} fill="#ff6a2a" opacity={glow} />
        <circle cx={L + 6} cy={0} r={30} fill="#ff8a3a" opacity={0.25 * glow} />
      </g>
      {[0, 1, 2, 3, 4].map((k) => {
        const ph = (t * 0.32 + k / 5 + seed * 0.13) % 1;
        return <circle key={k} cx={ex + 30 + ph * 140 + Math.sin(ph * 7 + k * 2 + t) * 30 * ph} cy={ey - 20 - ph * 340} r={14 + ph * 54} fill="#c3c7cc" opacity={(1 - ph) * 0.78} stroke="#6d737b" strokeWidth={4} strokeOpacity={(1 - ph) * 0.6} />;
      })}
    </g>
  );
};

const HatG = ({ hat, color }: { hat: Hat; color: string }) => {
  if (hat === "none") return null;
  if (hat === "kepka")
    return (
      <g>
        <path d="M-340 -150 C-350 -340 -190 -440 0 -440 C200 -440 350 -340 330 -150 C220 -200 120 -215 0 -215 C-120 -215 -240 -200 -340 -150 Z" fill={color} stroke={LINE} strokeWidth={OL} />
        <path d="M-300 -170 C-160 -230 160 -230 300 -170 C200 -120 -200 -120 -300 -170 Z" fill="#000" opacity={0.25} />
      </g>
    );
  if (hat === "aero")
    return (
      <g transform="translate(0 -170) scale(0.84 0.9) translate(0 170)">
        <path d="M-420 -150 C-430 -340 -200 -450 20 -450 C260 -445 450 -350 410 -170 C300 -215 160 -230 10 -230 C-150 -230 -300 -210 -420 -150 Z" fill={color} stroke={LINE} strokeWidth={OL} />
        <path d="M-320 -170 C-150 -235 170 -235 320 -175 C200 -130 -200 -130 -320 -170 Z" fill="#000" opacity={0.28} />
      </g>
    );
  if (hat === "ushanka")
    return (
      <g>
        <path d="M-360 -40 C-380 -330 -200 -450 0 -450 C200 -450 380 -330 360 -40 L330 120 L270 110 L280 -120 C180 -170 -180 -170 -280 -120 L-270 110 L-330 120 Z" fill={color} stroke={LINE} strokeWidth={OL} strokeLinejoin="round" />
        <path d="M-300 -150 C-150 -210 150 -210 300 -150" stroke="#000" strokeWidth={12} opacity={0.25} fill="none" />
      </g>
    );
  return (
    <g>
      <path d="M-330 -130 C-340 -380 -150 -470 0 -470 C150 -470 340 -380 330 -130 Z" fill={color} stroke={LINE} strokeWidth={OL} />
      <path d="M-325 -200 L325 -200 M-310 -280 L310 -280" stroke="#d9d2c0" strokeWidth={26} opacity={0.75} />
      <circle cx={0} cy={-480} r={50} fill="#d9d2c0" stroke={LINE} strokeWidth={6} />
    </g>
  );
};

const GenericHead = ({ who, p, uid, back, hat = "none", hatColor = "#4f4438" }: { who: Who; p: FaceP; uid: string; back?: boolean; hat?: Hat; hatColor?: string }) => {
  const seed = p.seed ?? 0;
  const kuz = who === "kuz";
  const hair = kuz ? "#7d7a74" : who === "rustem" ? "#2f2420" : who === "bugor" ? "#3a2e28" : who === "ilya" ? "#a4552c" : ["#2f2420", "#4a3628", "#6b5236", "#1f1a18"][Math.floor(random(`hc${seed}`) * 4)];
  const skin = kuz ? KUZ_SKIN : who === "extra" ? ["#dcb79b", "#d0a688", "#e2c3a6"][Math.floor(random(`sk${seed}`) * 3)] : SKIN;
  const emo = p.emo ?? "neutral";
  const look = p.look ?? [0, 0];
  const baseOpen = p.eyes ?? (emo === "angry" ? 0.5 : emo === "hard" ? 0.55 : emo === "worried" || emo === "scared" ? 0.95 : emo === "sad" ? 0.6 : 0.75);
  const [bi, bo] = BROW[emo];
  const wide = who === "bugor" ? 1.06 : who === "ilya" ? 0.95 : who === "extra" ? 0.94 + random(`fw${seed}`) * 0.12 : 1;
  if (back)
    return (
      <g transform={`scale(${wide} 1)`}>
        <ellipse cx={-322} cy={10} rx={40} ry={66} fill={skin} stroke={LINE} strokeWidth={OL} />
        <ellipse cx={322} cy={10} rx={40} ry={66} fill={skin} stroke={LINE} strokeWidth={OL} />
        <path d="M0 -380 C230 -380 330 -240 330 -40 C330 160 250 300 0 320 C-250 300 -330 160 -330 -40 C-330 -240 -230 -380 0 -380 Z" fill={hair} stroke={LINE} strokeWidth={OL} />
        <path d="M-200 250 C-100 300 100 300 200 250" stroke="#000" strokeWidth={10} fill="none" opacity={0.25} />
        <HatG hat={hat} color={hatColor} />
      </g>
    );
  const face = who === "bugor"
    ? "M0 -360 C250 -360 330 -220 330 -20 C330 200 260 320 120 350 C60 362 -60 362 -120 350 C-260 320 -330 200 -330 -20 C-330 -220 -250 -360 0 -360 Z"
    : kuz
      ? "M0 -385 C220 -385 318 -250 315 -50 C312 90 280 170 230 250 C190 310 110 345 0 350 C-110 345 -190 310 -230 250 C-280 170 -312 90 -315 -50 C-318 -250 -220 -385 0 -385 Z"
      : "M0 -380 C220 -380 320 -240 320 -40 C320 160 250 270 160 315 C100 345 -100 345 -160 315 C-250 270 -320 160 -320 -40 C-320 -240 -220 -380 0 -380 Z";
  return (
    <g transform={`scale(${wide} 1)`}>
      <ellipse cx={-318} cy={20} rx={42} ry={70} fill={skin} stroke={LINE} strokeWidth={OL} />
      <ellipse cx={318} cy={20} rx={42} ry={70} fill={skin} stroke={LINE} strokeWidth={OL} />
      <path d={face} fill={skin} stroke={LINE} strokeWidth={OL} />
      <path d="M230 -260 C310 -140 320 60 260 210 C220 270 180 300 150 315 C230 210 260 40 230 -260 Z" fill={SKIN_SH} opacity={0.5} />
      {kuz && (
        <g>
          {/* впалые щёки, тёмные глазницы, мешки и синяки под глазами */}
          <path d="M-250 60 C-220 140 -180 200 -150 230 C-190 150 -205 110 -210 60 Z M250 60 C220 140 180 200 150 230 C190 150 205 110 210 60 Z" fill="#8f6a5a" opacity={0.55} />
          {[-130, 130].map((cx) => (
            <g key={cx}>
              <ellipse cx={cx} cy={-34} rx={92} ry={74} fill="#5e3f45" opacity={0.42} />
              <path d={`M${cx - 70} ${30} C${cx - 30} ${66} ${cx + 30} ${66} ${cx + 70} ${30} C${cx + 40} ${52} ${cx - 40} ${52} ${cx - 70} ${30} Z`} fill="#5a3a44" opacity={0.6} />
              <path d={`M${cx - 66} ${48} C${cx - 26} ${84} ${cx + 26} ${84} ${cx + 66} ${48}`} stroke="#6a4650" strokeWidth={6} fill="none" opacity={0.85} />
              <path d={`M${cx - 52} ${74} C${cx - 20} ${98} ${cx + 20} ${98} ${cx + 52} ${74}`} stroke="#8a6460" strokeWidth={5} fill="none" opacity={0.6} />
            </g>
          ))}
          {/* перебитый нос — горбинка и тень */}
          <path d="M-6 -20 C6 10 14 30 6 50" stroke="#8f6a5a" strokeWidth={10} fill="none" opacity={0.6} />
        </g>
      )}
      {(kuz || who === "bugor" || (who === "extra" && random(`st${seed}`) > 0.5)) &&
        Array.from({ length: kuz ? 170 : 70 }, (_, i) => {
          const x = -240 + random(`ks${i}`) * 480;
          const y = (kuz ? 90 : 160) + random(`ky${i}`) * (kuz ? 240 : 140) - Math.abs(x) * 0.12;
          return <circle key={i} cx={x} cy={y} r={kuz ? 4 : 3.4} fill={kuz ? "#6e655e" : "#5e4c42"} opacity={kuz ? 0.7 : 0.55} />;
        })}
      {kuz && <path d="M-325 -60 C-330 -300 -200 -400 0 -400 C200 -400 330 -300 325 -60 C300 -170 250 -230 180 -250 C80 -220 -60 -260 -160 -240 C-240 -210 -300 -150 -325 -60 Z" fill={hair} stroke={LINE} strokeWidth={OL} />}
      {(who === "rustem" || who === "extra" || who === "ilya") && <path d="M-322 -80 C-330 -320 -190 -410 0 -410 C190 -410 330 -320 322 -80 C290 -200 200 -270 60 -280 C-40 -250 -180 -260 -260 -200 C-290 -160 -310 -120 -322 -80 Z" fill={hair} stroke={LINE} strokeWidth={OL} />}
      {who === "bugor" && <path d="M-325 -90 C-320 -310 -180 -380 0 -380 C180 -380 320 -310 325 -90 C280 -230 160 -290 0 -290 C-160 -290 -280 -230 -325 -90 Z" fill={hair} stroke={LINE} strokeWidth={OL} />}
      {/* морщины мимики */}
      {(emo === "worried" || emo === "scared" || kuz) && (
        <g stroke={kuz ? "#8a6656" : SKIN_SH} strokeWidth={kuz ? 7 : 6} fill="none" strokeLinecap="round" opacity={emo === "worried" || emo === "scared" || kuz ? 0.9 : 0.5}>
          <path d="M-120 -205 C-40 -220 40 -220 120 -205" />
          <path d="M-90 -172 C-30 -184 30 -184 90 -172" />
          {kuz && <path d="M-140 -238 C-50 -252 50 -252 140 -238" />}
        </g>
      )}
      {(emo === "angry" || emo === "hard" || kuz) && <path d="M-16 -126 L-10 -84 M16 -126 L10 -84" stroke={kuz ? "#8a6656" : SKIN_SH} strokeWidth={6} strokeLinecap="round" />}
      {(emo === "angry" || emo === "sad" || kuz || who === "rustem") && (
        <path d="M-80 70 C-115 115 -118 160 -95 190 M80 70 C115 115 118 160 95 190" stroke={kuz ? "#7e5c4e" : SKIN_SH} strokeWidth={kuz ? 8 : 6} fill="none" opacity={0.8} />
      )}
      {kuz && [-1, 1].map((s) => <path key={s} d={`M${s * 200} -40 l${s * 40} -10 M${s * 200} -20 l${s * 44} 4 M${s * 198} 0 l${s * 38} 16`} stroke="#8a6656" strokeWidth={5} strokeLinecap="round" />)}
      <Eye id={`${uid}L`} cx={-130} cy={-30} open={baseOpen} look={look} iris={kuz ? "#5f7680" : "#5d4a3a"} skin={skin} white={kuz ? "#e2d8c4" : "#efe8de"} veins={kuz ? 0.8 : 0} pr={PUPIL[emo]} />
      <Eye id={`${uid}R`} cx={130} cy={-30} open={baseOpen * (emo === "smirk" ? 0.8 : 1)} look={look} iris={kuz ? "#5f7680" : "#5d4a3a"} skin={skin} white={kuz ? "#e2d8c4" : "#efe8de"} veins={kuz ? 0.8 : 0} pr={PUPIL[emo]} />
      {/* брови: внутренний край по эмоции; у Кузьмича тяжёлые, нависают */}
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s * 215} ${-110 + bo + (kuz ? 10 : 0)} C${s * 160} ${-140 + bo * 0.6} ${s * 100} ${-142 + bi * 0.6} ${s * 48} ${-122 + bi + (kuz ? 8 : 0)}`}
          stroke={kuz ? "#5e5a55" : hair} strokeWidth={who === "bugor" || kuz ? 34 : 26} strokeLinecap="round" fill="none"
          transform={emo === "smirk" && s > 0 ? "translate(0 -22)" : undefined} />
      ))}
      <path d="M-10 0 C-30 60 -44 100 -14 116 C8 122 30 114 40 100" stroke={LINE} strokeWidth={7} fill="none" strokeLinecap="round" />
      <path d="M-34 108 Q-24 100 -14 108" stroke={LINE} strokeWidth={4} fill="none" />
      {who === "rustem" && <path d="M-110 165 C-60 140 -20 145 0 160 C20 145 60 140 110 165 C80 185 40 185 0 175 C-40 185 -80 185 -110 165 Z" fill={hair} stroke={LINE} strokeWidth={5} />}
      <MouthE y={who === "rustem" ? 205 : 195} open={p.mouth ?? 0} w={who === "bugor" ? 80 : 66} emo={emo} />
      {who === "ilya" && Array.from({ length: 22 }, (_, i) => <circle key={`fr${i}`} cx={(i % 2 ? 1 : -1) * (70 + random(`fx${i}`) * 120)} cy={40 + random(`fy${i}`) * 70} r={5} fill="#b0623e" opacity={0.6} />)}
      {who === "ilya" && (emo === "sad" || emo === "scared") && [-1, 1].map((sd) => (
        <path key={`tr${sd}`} d={`M${sd * 130} 20 C${sd * 138} ${60 + ((p.t * 0.7) % 1) * 30} ${sd * 126} ${110 + ((p.t * 0.7) % 1) * 60} ${sd * 134} ${150 + ((p.t * 0.7) % 1) * 70}`} stroke="#bfe0ee" strokeWidth={14} strokeLinecap="round" fill="none" opacity={0.85} />
      ))}
      {(emo === "scared" || emo === "worried") && <path d={`M250 -190 C232 -150 236 -122 254 -120 C272 -122 274 -150 250 -190 Z`} fill="#bfe0ee" stroke={LINE} strokeWidth={4} opacity={0.85} transform={`translate(0 ${((p.t * 0.5 + seed) % 1) * 40})`} />}
      {kuz && (
        <g>
          {/* шрам: багровый рубец с синюшным ореолом и следами швов */}
          <path d="M140 20 L245 190" stroke="#7a4a52" strokeWidth={44} strokeLinecap="round" opacity={0.35} />
          <path d="M145 28 L240 182" stroke="#8e3b38" strokeWidth={18} strokeLinecap="round" />
          <path d="M150 32 L236 172" stroke="#c9837a" strokeWidth={5} strokeLinecap="round" opacity={0.8} />
          {[0.15, 0.35, 0.55, 0.75].map((k) => <line key={k} x1={145 + 95 * k - 22} y1={28 + 154 * k + 12} x2={145 + 95 * k + 22} y2={28 + 154 * k - 12} stroke="#7a2e2c" strokeWidth={7} strokeLinecap="round" />)}
        </g>
      )}
      {p.cig && <CigG t={p.t} kind={p.cig} x={(who === "bugor" ? 80 : 66) * 0.45} y={(who === "rustem" ? 205 : 195) + 6} seed={seed} />}
      <HatG hat={hat} color={hatColor} />
    </g>
  );
};

/** Голова Саши = лицо Димы (DimaFace) без куртки + кепка-«аэродром». Мимика через fear/eyes/mouth DimaFace. */
const SashaHead = ({ p, uid }: { p: FaceP; uid: string }) => {
  const emo = p.emo ?? "neutral";
  const hardE = emo === "hard" || emo === "angry";
  const mouth = (p.mouth ?? 0) > 0.15 ? (hardE ? ((p.mouth ?? 0) > 0.6 ? "grit" : "clench") : "open") : hardE ? "clench" : "closed";
  const fear = p.fear ?? (emo === "scared" ? 0.7 : emo === "worried" ? 0.45 : 0.08);
  return (
    <g>
      <defs>
        <clipPath id={`${uid}hd`}>
          <rect x={150} y={380} width={780} height={870} />
        </clipPath>
      </defs>
      <g transform="translate(-540 -900)">
        <g clipPath={`url(#${uid}hd)`}>
          <DimaFace t={p.t} fear={fear} eyes={p.eyes ?? 0.72} look={p.look ?? [0, 0]} mouth={mouth} />
        </g>
        <g transform="translate(545 600) scale(0.82 0.86) translate(-545 -600)">
        <path d="M150 640 C120 470 330 340 560 345 C800 350 980 450 940 620 C900 560 760 520 560 520 C360 520 220 560 150 640 Z" fill="#6b5d4f" stroke={LINE} strokeWidth={OL} strokeLinejoin="round" />
        <path d="M215 600 C320 548 450 530 560 530 C680 530 790 548 880 590 C780 620 680 640 560 642 C430 642 300 630 215 600 Z" fill="#4f4438" stroke={LINE} strokeWidth={OL} />
        <path d="M300 430 C420 400 560 395 700 420 M260 500 C420 460 640 455 860 500" stroke="#5a4e42" strokeWidth={6} fill="none" />
        <circle cx={560} cy={360} r={14} fill="#4f4438" stroke={LINE} strokeWidth={5} />
        <path d="M250 640 C380 610 700 610 850 640 C700 700 380 700 250 640 Z" fill="#000" opacity={0.18} />
        </g>
      </g>
    </g>
  );
};

const Torso = ({ who, o, back }: { who: Who; o: Outfit; back?: boolean }) => {
  const body = o.kind === "alaska" ? "M-128 -320 C-162 -260 -156 -120 -122 -10 L122 -10 C156 -120 162 -260 128 -320 C60 -352 -60 -352 -128 -320 Z" : "M-118 -320 C-150 -260 -142 -120 -112 -10 L112 -10 C142 -120 150 -260 118 -320 C60 -350 -60 -350 -118 -320 Z";
  return (
    <g>
      <path d={body} fill={o.top} stroke={LINE} strokeWidth={OL} strokeLinejoin="round" />
      <path d="M60 -330 C120 -300 140 -160 112 -10 L70 -10 C92 -140 84 -260 60 -330 Z" fill={o.topSh} />
      {o.kind === "sport" && !back && (
        <g>
          <line x1={0} y1={-330} x2={0} y2={-12} stroke="#e9e4d6" strokeWidth={6} />
          <path d="M-40 -336 L0 -290 L40 -336" fill="none" stroke="#e9e4d6" strokeWidth={8} />
          <rect x={-114} y={-40} width={228} height={34} rx={8} fill={o.topSh} stroke={LINE} strokeWidth={5} />
        </g>
      )}
      {o.kind === "vatnik" && !back && who === "kuz" && (
        <g>
          <path d="M-46 -336 L46 -336 L40 -10 L-40 -10 Z" fill="#e6e8e2" stroke={LINE} strokeWidth={5} />
          {[-300, -260, -220, -180, -140, -100, -60, -24].map((y) => <line key={y} x1={-44} y1={y} x2={44} y2={y} stroke="#34507a" strokeWidth={13} />)}
          <line x1={-48} y1={-336} x2={-44} y2={-10} stroke={LINE} strokeWidth={6} />
          <line x1={48} y1={-336} x2={44} y2={-10} stroke={LINE} strokeWidth={6} />
        </g>
      )}
      {(o.kind === "vatnik" || o.kind === "alaska") && [-270, -210, -150, -90, -40].map((y) => (
        <g key={y} stroke={o.topSh} strokeWidth={5}>
          <line x1={-130} y1={y} x2={back || who !== "kuz" ? 130 : -52} y2={y} />
          {!back && who === "kuz" && <line x1={52} y1={y} x2={130} y2={y} />}
        </g>
      ))}
      {o.kind === "alaska" && !back && <path d="M-70 -340 C-40 -300 40 -300 70 -340 L80 -320 C40 -280 -40 -280 -80 -320 Z" fill="#b8a27a" stroke={LINE} strokeWidth={5} />}
      {o.kind === "leather" && !back && (
        <g>
          <path d="M-20 -336 L-70 -200 L-20 -180 Z M20 -336 L70 -200 L20 -180 Z" fill="#3a302d" stroke={LINE} strokeWidth={5} />
          <line x1={0} y1={-330} x2={0} y2={-12} stroke="#5a4e48" strokeWidth={6} />
        </g>
      )}
      {o.kind === "coat" && !back && (
        <g>
          <path d="M-60 -336 L0 -240 L60 -336" fill="#c9b99a" stroke={LINE} strokeWidth={5} />
          {[-220, -150, -80].map((y) => <circle key={y} cx={14} cy={y} r={8} fill="#3d2c20" />)}
          <line x1={0} y1={-240} x2={0} y2={-12} stroke={LINE} strokeWidth={5} />
        </g>
      )}
    </g>
  );
};

export type FigureProps = {
  who: Who;
  t: number;
  x: number;
  y: number;
  h?: number;
  flip?: boolean;
  pose?: Pose;
  mouth?: number;
  look?: [number, number];
  eyes?: number;
  fear?: number;
  emo?: Emo;
  lItem?: Item;
  rItem?: Item;
  back?: boolean;
  paint?: number;
  breathe?: boolean;
  seed?: number;
  /** сторона света: -1 свет слева, 1 справа; k — сила тени формы */
  light?: { x: number; k?: number };
  /** падающая тень: длина в долях роста (0 — только контактная) */
  cast?: number;
  /** затемнение для дальнего плана 0..1 */
  dim?: number;
  /** сигарета в зубах */
  cig?: Cig;
};

export const Figure = ({ who, t, x, y, h = 900, flip, pose = {}, mouth = 0, look, eyes, fear, emo, lItem = null, rItem = null, back, paint = 0, breathe = true, seed = 0, light = { x: -1, k: 0.7 }, cast = 0.25, dim = 0, cig = null }: FigureProps) => {
  const o = who === "extra" ? extraOutfit(seed) : OUT[who];
  const s = h / 1060;
  const uid = `f${who}${seed}${Math.round(x)}${Math.round(y)}${back ? "b" : ""}`;
  const br = breathe ? Math.sin(t * 2.1 + seed) * 4 : 0;
  const bob = pose.bob ?? 0;
  const lean = pose.lean ?? 0;
  // моргание: раз в ~3.7 с на 0.13 с
  const blinking = ((t + random(`bl${who}${seed}`) * 3) % 3.7) < 0.13;
  const eyesE = blinking ? 0.06 : eyes;
  const hat: Hat = who === "extra" ? extraHat(seed) : who === "sasha" && back ? "aero" : "none";
  const hatColor = who === "sasha" ? "#6b5d4f" : ["#4f4438", "#3a3530", "#5a4a3a", "#2e3440"][Math.floor(random(`hcl${seed}`) * 4)];
  const lx = flip ? -light.x : light.x;
  const arms = (layer: "back" | "front") => (
    <>
      <Arm side={-1} sh={pose.lSh} el={pose.lEl} dir={pose.lDir} hand={pose.lHand} shape={pose.lShape} item={lItem} layer={layer} o={o} lean={lean} t={t} />
      <Arm side={1} sh={pose.rSh} el={pose.rEl} dir={pose.rDir} hand={pose.rHand} shape={pose.rShape} item={rItem} layer={layer} o={o} paint={paint} lean={lean} t={t} />
    </>
  );
  // саккады: взгляд дёргается каждые ~0.9 с
  const sac = Math.floor((t + random(`sc${who}${seed}`) * 2) / 0.9);
  const lk = look ?? [0, 0];
  const lookE: [number, number] = [Math.max(-1, Math.min(1, lk[0] + (random(`sx${who}${seed}${sac}`) - 0.5) * 0.32)), lk[1] + (random(`sy${who}${seed}${sac}`) - 0.5) * 0.22];
  const fp: FaceP = { t, mouth, look: lookE, eyes: eyesE, fear, emo, seed, cig };
  return (
    <g transform={`translate(${x} ${y})`}>
      <defs>
        <filter id={`${uid}bl`} x="-50%" y="-200%" width="200%" height="500%">
          <feGaussianBlur stdDeviation={8 * s + 2} />
        </filter>
        <linearGradient id={`${uid}lg`} x1={lx < 0 ? 0 : 1} x2={lx < 0 ? 1 : 0} y1={0} y2={0}>
          <stop offset="0" stopColor="#fff" stopOpacity={0} />
          <stop offset="0.48" stopColor="#fff" stopOpacity={0} />
          <stop offset="0.72" stopColor="#fff" stopOpacity={1} />
        </linearGradient>
        <mask id={`${uid}m`} maskContentUnits="objectBoundingBox">
          <rect width={1} height={1} fill={`url(#${uid}lg)`} />
        </mask>
      </defs>
      {/* падающая и контактная тени */}
      <g filter={`url(#${uid}bl)`}>
        {cast !== 0 && <ellipse cx={-light.x * h * cast * 0.5} cy={6} rx={h * (0.18 + Math.abs(cast) * 0.35)} ry={h * 0.03} fill="#000" opacity={0.4} />}
        <ellipse cx={0} cy={6} rx={h * 0.16} ry={h * 0.022} fill="#000" opacity={0.6} />
      </g>
      <g transform={`scale(${flip ? -s : s} ${s})`}>
        <g id={uid}>
          <Leg side={-1} hip={pose.lHip} kn={pose.lKn} o={o} />
          <Leg side={1} hip={pose.rHip} kn={pose.rKn} o={o} />
          <g transform={`translate(0 ${-400 + bob}) rotate(${lean})`}>
            <path d="M-122 -30 L122 -30 L118 30 L-118 30 Z" fill={o.pants} stroke={LINE} strokeWidth={OL} strokeLinejoin="round" />
            <g transform={`translate(0 ${br * 0.3})`}>
              {arms("back")}
              <Torso who={who} o={o} back={back} />
              {pose.lShape === "pocket" && <path d="M-150 -100 L-60 -100 L-66 -40 L-144 -40 Z" fill={o.topSh} stroke={LINE} strokeWidth={5} />}
              {pose.rShape === "pocket" && <path d="M150 -100 L60 -100 L66 -40 L144 -40 Z" fill={o.topSh} stroke={LINE} strokeWidth={5} />}
              <g transform={`translate(0 -330) rotate(${pose.head ?? 0})`}>
                <Seg len={-40} w={64} c={SKIN_SH} />
                {who === "sasha" && !back && <path d="M-60 -10 C-40 20 40 20 60 -10" fill="#e9e4d6" stroke={LINE} strokeWidth={5} />}
                {(o.kind === "vatnik" || o.kind === "alaska") && <path d="M-130 -20 C-110 30 110 30 130 -20 L110 10 C60 34 -60 34 -110 10 Z" fill={o.topSh} stroke={LINE} strokeWidth={5} />}
                <g transform="translate(0 -140) scale(0.345)">
                  {who === "sasha" && !back ? <SashaHead p={fp} uid={uid} /> : <GenericHead who={back && who === "sasha" ? "rustem" : who} p={fp} uid={uid} back={back} hat={hat} hatColor={hatColor} />}
                </g>
              </g>
              {arms("front")}
            </g>
          </g>
        </g>
        {/* тень формы: самоумножение под градиентной маской */}
        <use href={`#${uid}`} mask={`url(#${uid}m)`} style={{ mixBlendMode: "multiply" }} opacity={light.k ?? 0.7} />
        {dim > 0 && <use href={`#${uid}`} style={{ mixBlendMode: "multiply" }} opacity={dim} />}
      </g>
    </g>
  );
};

export type Person = { x: number; y: number; h: number; seed: number; flip?: boolean; cig?: boolean; back?: boolean; look?: [number, number] };
/** Массовка: люди с разной одеждой/шапками/позами, дальние темнее. */
export const Crowd = ({ t, people, light, emo = "neutral", far = 1400 }: { t: number; people: Person[]; light?: { x: number; k?: number }; emo?: Emo; far?: number }) => (
  <>
    {[...people].sort((a, b) => a.y - b.y).map((p) => {
      const pose: Pose = p.cig
        ? (() => {
            // затяжка раз в ~4 с: рука к губам и обратно
            const ph = (t / 4 + random(`cg${p.seed}`)) % 1;
            const up = ph < 0.35 ? Math.sin((ph / 0.35) * Math.PI) : 0;
            return { lSh: 10, lEl: 34, lShape: "pocket", rSh: 12 + up * 10, rEl: 70 + up * 42, rShape: "grip", rHand: -10 } as Pose;
          })()
        : random(`cp${p.seed}`) > 0.4
          ? { lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" }
          : { lSh: 6, lEl: 16, lShape: "relax", rSh: 6, rEl: 16, rShape: "relax" };
      const dimK = Math.min(0.7, Math.max(0, (far - p.y) / 600) * 0.55 + 0.12);
      const e: Emo = random(`ce${p.seed}`) > 0.5 ? emo : random(`ce2${p.seed}`) > 0.5 ? "hard" : "neutral";
      return (
        <Figure key={p.seed} who="extra" seed={p.seed} t={t} x={p.x} y={p.y} h={p.h} flip={p.flip} back={p.back} pose={{ ...pose, head: Math.sin(t * 0.5 + p.seed) * 5 + (random(`hd${p.seed}${Math.floor(t / 1.7 + p.seed)}`) - 0.5) * 8, bob: Math.sin(t * 1.4 + p.seed) * 6, lean: Math.sin(t * 0.6 + p.seed * 2) * 2.5 }}
          rItem={p.cig ? "cig" : null} cig={!p.cig && random(`ct${p.seed}`) > 0.72 ? "papirosa" : null} emo={e} look={p.look ?? [random(`lk${p.seed}`) - 0.5, 0.1]} light={light} dim={dimK} cast={0.2} />
      );
    })}
  </>
);

/** Дальний силуэт (без лица, ноги целые). */
export const Shade = ({ x, y, h, t, seed, cap = false }: { x: number; y: number; h: number; t: number; seed: number; cap?: boolean }) => {
  const s = h / 1000, sw = Math.sin(t * 1.3 + seed) * 2;
  const c = "#14161b";
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={0.95}>
      <g transform={`rotate(${sw})`}>
        <line x1={-45} y1={-420} x2={-55} y2={-20} stroke={c} strokeWidth={80} strokeLinecap="round" />
        <line x1={45} y1={-420} x2={55} y2={-20} stroke={c} strokeWidth={80} strokeLinecap="round" />
        <path d="M-120 -760 C-150 -600 -140 -460 -110 -400 L110 -400 C140 -460 150 -600 120 -760 C60 -790 -60 -790 -120 -760 Z" fill={c} />
        <line x1={-125} y1={-740} x2={-150} y2={-440} stroke={c} strokeWidth={56} strokeLinecap="round" />
        <line x1={125} y1={-740} x2={150} y2={-440} stroke={c} strokeWidth={56} strokeLinecap="round" />
        <circle cx={0} cy={-880} r={115} fill={c} />
        {cap && <ellipse cx={0} cy={-960} rx={150} ry={42} fill={c} />}
      </g>
    </g>
  );
};

/** Врезка: кисть в кармане сжимает ключ (сэндвич: ладонь → ключ → пальцы). */
export const KeyInset = ({ k }: { k: number }) => (
  <g transform={`scale(${0.9 + k * 0.1})`}>
    <defs>
      <clipPath id="keyin">
        <circle r={205} />
      </clipPath>
      <radialGradient id="keybg" cx="40%" cy="35%" r="70%">
        <stop offset="0" stopColor="#4a5d78" />
        <stop offset="1" stopColor="#1c2533" />
      </radialGradient>
    </defs>
    <circle r={210} fill="url(#keybg)" stroke="#e9e4d6" strokeWidth={10} />
    <g clipPath="url(#keyin)">
      <path d="M-260 70 L260 70 L260 260 L-260 260 Z" fill="#2a384a" />
      <path d="M-260 70 L260 70" stroke={LINE} strokeWidth={8} />
      <g transform="translate(-10 -40) scale(3.1) rotate(-90)">
        <Palm side={1} />
        <g transform="translate(2 30) rotate(90)">
          <circle cx={-44} cy={0} r={15} fill="none" stroke="#c9a85c" strokeWidth={7} />
          <rect x={-31} y={-4} width={62} height={8} fill="#c9a85c" stroke={LINE} strokeWidth={1.5} />
          <path d="M18 4 v9 h6 v-5 h6 v8 h6 v-12" fill="none" stroke="#c9a85c" strokeWidth={4} />
        </g>
        <Fingers shape="grip" side={1} />
      </g>
    </g>
  </g>
);
