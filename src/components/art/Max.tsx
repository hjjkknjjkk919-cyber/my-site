import React from "react";
// МАКС — канонический герой серии SURVIVAL (30 лет). Единицы — «единицы головы»: голова 168 шириной, ~315 высотой.
// Правила: PRODUCTION_JOURNAL.md §1. Кости — вложенные <g> (сустав = начало координат группы, нахлёст 6),
// глаза в <clipPath> по белку, предмет в руке — между ладонью и пальцами, свет: тень 50% + контровой 4px.
const INKC = "#1A1817";
const NS = "non-scaling-stroke" as const;
export const K = { stroke: INKC, strokeWidth: 3.5, strokeLinecap: "round" as const, strokeLinejoin: "round" as const, vectorEffect: NS };
export const KS = { ...K, strokeWidth: 2.5 };
export const KL = { ...K, strokeWidth: 4 };
const FOLD = { stroke: "rgba(26,24,23,0.45)", strokeWidth: 2, fill: "none", strokeLinecap: "round" as const, vectorEffect: NS };
export const MAX = { skin: "#D7A587", skinWarm: "#C98E72", hair: "#B8A37E", hairDk: "#8E7B57", brow: "#6B5A3F", scar: "#9E6256", jacket: "#4E5D47", jacketDk: "#3F4C3A", hood: "#46553F", sweater: "#2B3036", pants: "#26292E", boot: "#3A2E25", sole: "#1F1A16", iris: "#4B7B9E", lip: "#8E5246", lipLo: "#A5604F" };
export const RIM_COLD = "#6B9AC4";
export const RIM_WARM = "#F59E0B";
export type Light = { side?: 1 | -1; shade?: number; rim?: string | null; top?: boolean; warm?: string; warmSide?: 1 | -1 };
/** Пресет «под кронами джунглей»: большая общая тень сверху вниз, без вертикальной границы, тёплый отблеск костра снизу слева. */
export const CANOPY_LIGHT: Light = { side: 1, top: true, rim: null, warm: "#F59E0B", warmSide: -1 };
/** Псевдоним из стандарта: «персонаж под большой тенью» = CANOPY_LIGHT. */
export const MaxUnderBigShadow = CANOPY_LIGHT;
const SHADOW = "#0B0D10";
const useUid = () => React.useId().replace(/[^a-zA-Z0-9]/g, "");
const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
type V = [number, number];

// ---------- глаз ----------
/** Глаз в <clipPath> по белку: ширина 44, высота 20. lid — верхнее веко (0..1), lower — подъём нижнего века (прищур). */
export const CharacterEyes: React.FC<{ cx: number; cy?: number; side: 1 | -1; lid: number; lower?: number; look: V; veins?: number; tired?: number; squash?: number; crease?: number }> = ({ cx, cy = 0, side, lid, lower = 0, look, veins = 0, tired = 0, squash = 1, crease = 0 }) => {
  const id = useUid();
  const eye = "M-22 1 C-12 -10 10 -11 22 -1 C12 8 -10 9 -22 1 Z";
  const d = 21 * clamp(lid);
  const u = 9 * clamp(lower);
  const lx = clamp(look[0], -1, 1) * 8 * side, ly = clamp(look[1], -1, 1) * 3;
  return (
    <g transform={`translate(${cx} ${cy}) scale(${side * squash} 1)`}>
      <clipPath id={`e${id}`}><path d={eye} /></clipPath>
      <path d={`M-24 ${-6 + d * 0.25} C-10 ${-19 + d * 0.35} 12 ${-19 + d * 0.35} 25 ${-8 + d * 0.25}`} {...FOLD} />
      <path d={eye} fill="#FFFFFF" />
      <g clipPath={`url(#e${id})`}>
        {veins > 0 && <path d="M-22 1 l9 -2 l5 3 M22 -1 l-8 3 l-4 -2 M-20 4 l7 1 M18 3 l-6 -1" stroke="#C0392B" strokeWidth={0.9} fill="none" opacity={veins} />}
        <circle cx={lx} cy={ly} r={9.5} fill={MAX.iris} stroke="#2F5470" strokeWidth={1.4} />
        <circle cx={lx} cy={ly} r={4.2} fill="#111111" />
        <circle cx={lx + 3 * side} cy={ly - 3} r={2.5} fill="#FFFFFF" />
        <path d={`M-30 ${9 - u} C-10 ${9 - u * 1.1} 12 ${8 - u * 1.1} 30 ${7 - u} L30 30 L-30 30 Z`} fill={MAX.skin} />
        <path d={`M-22 ${1 + 0} C-10 ${9 - u} 12 ${8 - u} 22 -1`} fill="none" stroke="rgba(120,70,60,0.55)" strokeWidth={3} />
        <path d={`M-30 -24 L30 -24 L30 ${-1 + d} L22 ${-1 + d} C10 ${-11 + d} -12 ${-10 + d} -22 ${1 + d} L-30 ${1 + d} Z`} fill={MAX.skin} />
        <path d={`M-30 ${-24} L30 -24 L30 ${-4 + d} C10 ${-14 + d} -12 ${-13 + d} -30 ${-2 + d} Z`} fill="rgba(0,0,0,0.12)" />
        <path d={`M-22 ${1 + d} C-12 ${-10 + d} 10 ${-11 + d} 22 ${-1 + d}`} fill="none" {...KL} />
      </g>
      <path d="M-22 1 C-12 -10 10 -11 22 -1" fill="none" {...KL} />
      <path d="M-22 1 C-10 9 12 8 22 -1" fill="none" {...KS} />
      {crease > 0 && <path d="M-19 13 C-6 19 9 18 20 11 M-12 18 C-2 21 8 20 14 17" {...FOLD} strokeWidth={2.2} opacity={crease} />}
      {tired > 0 && <path d="M-20 11 C-6 20 10 19 21 9" fill="none" stroke="rgba(90,50,70,0.42)" strokeWidth={5} opacity={tired} strokeLinecap="round" />}
    </g>
  );
};

// ---------- лицевой риг <MaxFacialRig /> ----------
/** Выражение лица (брови/лоб/нижнее веко) и состояние рта; задаются на бит через FaceDirection или пропсами MaxHead. */
export type FaceExpr = "neutral" | "pain" | "panic" | "exhaustion" | "determined" | "anger" | "shock" | "disgust";
export type MouthState = "thirsty" | "pain_clench" | "disgust" | "shock_gasp" | "exhausted";
export type FaceDir = {
  expr?: FaceExpr; mouthState?: MouthState;
  gaze?: V;            // куда смотрят зрачки (±1 → ±4px X / ±3px Y)
  dart?: [V, V];       // взгляд бегает между двумя объектами
  shockAt?: number;    // время шока (сцена): подброс бровей за 4 кадра + двойное моргание
  flinchAt?: number[]; // реактивный рывок головы 120–180 мс
  shiver?: number;     // высокочастотный озноб ±2px
};
export const FaceDirection = React.createContext<FaceDir>({});
/** Моргание каждые 95–120 кадров: 3 кадра закрытие, 5 кадров открытие; при шоке — двойной взмах. */
const blinkShape = (dt: number) => (dt < 0 ? 0 : dt < 0.1 ? dt / 0.1 : dt < 0.267 ? 1 - (dt - 0.1) / 0.167 : 0);
export const blinkAt = (t: number, shockAt?: number) => {
  let st = 0.8, i = 0, cur = -9;
  while (st <= t && i < 600) { cur = st; st += (95 + 25 * rnd(i + 11)) / 30; i++; }
  let b = blinkShape(t - cur);
  if (shockAt !== undefined) b = Math.max(b, blinkShape(t - shockAt - 0.03), blinkShape(t - shockAt - 0.33));
  return b;
};
const pulse = (t: number, at: number, up: number, down: number) => { const d = t - at; return d < 0 ? 0 : d < up ? d / up : d < up + down ? 1 - (d - up) / down : 0; };

// ---------- лицо ----------
const HW = 1.12; // ширина головы (горизонтальный масштаб черепа)
const FACE = "M-82 -20 C-90 -90 -66 -160 0 -168 C66 -160 90 -90 82 -20 C86 12 84 44 78 70 L68 110 C58 132 40 146 0 149 C-40 146 -58 132 -68 110 L-78 70 C-84 44 -86 12 -82 -20 Z";
const HAIR = "M-85 -12 C-93 -96 -66 -165 0 -173 C66 -165 93 -96 85 -12 C80 -50 76 -84 64 -100 C44 -114 22 -118 0 -118 C-22 -118 -44 -114 -64 -100 C-76 -84 -80 -50 -85 -12 Z";
const EAR_L = "M-80 -20 C-102 -30 -106 8 -98 30 C-94 42 -84 44 -77 34 Z";
const EAR_R = "M80 -20 C102 -30 106 8 98 30 C94 42 84 44 77 34 Z";
// зона бороды как у реального мужчины: от бакенбард по линии щёк к крыльям носа, усы, подбородок, челюсть
const BEARD = "M-90 -14 L-81 -14 C-80 18 -74 40 -60 58 C-50 70 -40 72 -30 70 C-24 66 -18 64 -10 64 C-4 66 4 66 10 64 C18 64 24 66 30 70 C40 72 50 70 60 58 C74 40 80 18 81 -14 L90 -14 L90 240 L-90 240 Z";

/** Шрам одной линией: от верха левой брови через внешний угол глаза до низа скулы. */
export const FaceScar: React.FC = () => {
  // тонкая полоска от верха брови до низа скулы, целиком внутри овала лица
  const A: V = [-40, -70], B: V = [-60, 34];
  const L = Math.hypot(B[0] - A[0], B[1] - A[1]);
  const tx = (B[0] - A[0]) / L, ty = (B[1] - A[1]) / L, nx = -ty, ny = tx;
  const N = 20;
  const pt = (u: number, sgn: number): V => {
    const bow = Math.sin(u * Math.PI) * 2.5;
    const w = 0.4 + 1.5 * Math.sin(u * Math.PI);
    return [A[0] + tx * L * u + nx * (bow + sgn * w), A[1] + ty * L * u + ny * (bow + sgn * w)];
  };
  const left = Array.from({ length: N + 1 }, (_, i) => pt(i / N, 1));
  const right = Array.from({ length: N + 1 }, (_, i) => pt(1 - i / N, -1));
  const d = "M" + [...left, ...right].map((p) => `${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" L") + " Z";
  return (
    <g>
      <path d={d} fill="#B87566" opacity={0.45} transform="translate(1.2 0.8)" />
      <path d={d} fill={MAX.scar} stroke="#6E3D35" strokeWidth={0.8} />
    </g>
  );
};

/** Трёхдневная щетина: короткие чёрные штрихи по росту волос, внутри <clipPath> лица и зоны бороды. */
export const StubbleLayer: React.FC<{ clipId: string; gid: string }> = ({ clipId, gid }) => {
  const strokes = React.useMemo(() => {
    const out: string[] = [];
    let n = 0;
    for (let y = -16; y < 156; y += 3.0) {
      for (let x = -88; x < 88; x += 3.0) {
        n++;
        const jx = x + (rnd(n) - 0.5) * 2.8, jy = y + (rnd(n + 7) - 0.5) * 2.8;
        const must = Math.abs(jx) < 34 && jy > 60 && jy < 90;
        const deg = must ? 90 + jx * 1.4 : jy > 128 ? 90 - jx * 0.6 : 90 + jx * 0.45;
        const a = ((deg + (rnd(n + 3) - 0.5) * 16) * Math.PI) / 180;
        const Ls = 1.8 + rnd(n + 11) * 1.5;
        out.push(`M${jx.toFixed(1)} ${jy.toFixed(1)} l${(Math.cos(a) * Ls).toFixed(1)} ${(Math.sin(a) * Ls).toFixed(1)}`);
      }
    }
    return out.join(" ");
  }, []);
  return (
    <g clipPath={`url(#${clipId})`}>
      <defs>
        <linearGradient id={`bg${gid}`} x1="0" y1="-20" x2="0" y2="80" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#1B1714" stopOpacity={0.05} />
          <stop offset="1" stopColor="#1B1714" stopOpacity={0.32} />
        </linearGradient>
      </defs>
      <clipPath id={`bz${gid}`}><path d={BEARD} /></clipPath>
      <path d={BEARD} fill={`url(#bg${gid})`} />
      <path d={strokes} clipPath={`url(#bz${gid})`} stroke="rgba(14,12,10,0.78)" strokeWidth={1.25} strokeLinecap="round" fill="none" />
    </g>
  );
};


/** Стрижка «под троечку»: короткий ёжик по форме черепа (без объёма и без контура), мягкая неровная линия роста. */
const HL: V[] = [[0, -116], [12, -115], [24, -111], [36, -106], [46, -100], [58, -93], [68, -80], [76, -62], [82, -38], [86, -8]];
const hairlineY = (x: number) => {
  const ax = Math.abs(x);
  for (let i = 1; i < HL.length; i++) if (ax <= HL[i][0]) { const [x0, y0] = HL[i - 1], [x1, y1] = HL[i]; return y0 + ((ax - x0) / (x1 - x0)) * (y1 - y0); }
  return 40;
};
const HAIRZONE = "M-130 -230 L130 -230 L130 -8 " + HL.slice().reverse().map(([x, y]) => `L${x} ${y}`).join(" ") + " " + HL.slice(1).map(([x, y]) => `L${-x} ${y}`).join(" ") + " L-130 -8 Z";
const napeY = (x: number) => 36 + 0.0032 * x * x; // линия роста на затылке
const NAPEZONE = "M-130 -230 L130 -230 " + Array.from({ length: 27 }, (_, i) => { const x = 130 - i * 10; return `L${x} ${napeY(x).toFixed(1)}`; }).join(" ") + " Z";
export const BuzzCut: React.FC<{ clipId: string; gid: string; nape?: boolean }> = ({ clipId, gid, nape }) => {
  const edgeFn = nape ? napeY : hairlineY;
  const yMax = nape ? 80 : 0;
  const [dark, light] = React.useMemo(() => {
    const d: string[] = [], l: string[] = [];
    let n = 0;
    for (let y = -176; y < yMax; y += 2.9) {
      for (let x = -92; x < 92; x += 2.9) {
        n++;
        const jx = x + (rnd(n + 101) - 0.5) * 2.6, jy = y + (rnd(n + 103) - 0.5) * 2.6;
        const edge = edgeFn(jx) + (rnd(n + 107) - 0.5) * 6; // неровная линия роста
        if (jy > edge) continue;
        if (jy > edge - 5 && rnd(n + 109) < 0.5) continue; // редеет к краю
        const vx = jx, vy = jy + 150; // волос лежит от макушки наружу
        const len = Math.hypot(vx, vy) || 1;
        const L = 2.0 + rnd(n + 113) * 1.4;
        const seg = `M${jx.toFixed(1)} ${jy.toFixed(1)} l${((vx / len) * L).toFixed(1)} ${((vy / len) * L).toFixed(1)}`;
        (rnd(n + 117) < 0.72 ? d : l).push(seg);
      }
    }
    return [d.join(" "), l.join(" ")];
  }, [nape]);
  return (
    <g clipPath={`url(#${clipId})`}>
      <defs>
        <filter id={`hb${gid}`} x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation={2.2} /></filter>
        <radialGradient id={`hg${gid}`} cx="0" cy="-150" r="150" gradientUnits="userSpaceOnUse">
          <stop offset="0" stopColor="#A08A60" />
          <stop offset="1" stopColor={MAX.hair} />
        </radialGradient>
      </defs>
      <path d={nape ? NAPEZONE : HAIRZONE} fill={`url(#hg${gid})`} opacity={0.82} filter={`url(#hb${gid})`} />
      <path d={dark} stroke="rgba(96,78,48,0.6)" strokeWidth={1.05} strokeLinecap="round" fill="none" />
      <path d={light} stroke="rgba(238,226,190,0.5)" strokeWidth={1.0} strokeLinecap="round" fill="none" />
    </g>
  );
};

export type HeadProps = {
  t: number; lid?: number; squint?: number; look?: V; brow?: number; mouth?: "closed" | "open" | "grit" | "gasp"; mouthOpen?: number; lipTremble?: number;
  cracked?: boolean; veins?: number; tired?: number; gaunt?: number; sweat?: number; turn?: number; light?: Light; noBlink?: boolean;
} & FaceDir;
/** Рот: открытие o (0..1) — губы, полость, верхние/нижние зубы, язык; grit — сжатые зубы. */
const Mouth: React.FC<{ o: number; grit?: boolean; cracked?: boolean; trem: number; down?: number }> = ({ o, grit, cracked, trem, down = 0 }) => {
  const cy = 93 + down; // уголки рта: down > 0 — опущены (боль/жажда/усталость, не улыбка)
  const id = useUid();
  const cw = grit ? 34 : o > 0.7 ? 19 : 31 - 4 * o; // o > 0.7 — «О» шока
  const top = 92 - 2 * o - (grit ? 2 : 0);
  const bot = 94 + 28 * o + (grit ? 9 : 0) + trem;
  const cav = `M${-cw} ${cy} C-14 ${top} 14 ${top} ${cw} ${cy} C16 ${bot + 6} -16 ${bot + 6} ${-cw} ${cy} Z`;
  const open = o > 0.04 || grit;
  return (
    <g>
      {open && (
        <g>
          <clipPath id={`c${id}`}><path d={cav} /></clipPath>
          <path d={cav} fill="#2A1412" />
          <g clipPath={`url(#c${id})`}>
            <ellipse cx={0} cy={bot + 2} rx={20} ry={4 + 10 * o} fill="#A9505A" stroke="#5E2028" strokeWidth={1.2} />
            {(o > 0.2 || grit) && <path d={`M${-cw} ${top - 1} L${cw} ${top - 1} L${cw} ${top + 9} L${-cw} ${top + 9} Z`} fill="#EFE6D6" />}
            {(o > 0.2 || grit) && <path d={[-18, -9, 0, 9, 18].map((x) => `M${x} ${top} L${x} ${top + 9}`).join(" ")} stroke="rgba(26,24,23,0.45)" strokeWidth={1.2} />}
            {(o > 0.25 || grit) && <path d={`M${-cw} ${bot - 7} L${cw} ${bot - 7} L${cw} ${bot + 8} L${-cw} ${bot + 8} Z`} fill="#E4D9C6" />}
            {(o > 0.25 || grit) && <path d={[-14, -5, 4, 13].map((x) => `M${x} ${bot - 7} L${x} ${bot}`).join(" ")} stroke="rgba(26,24,23,0.45)" strokeWidth={1.2} />}
          </g>
          <path d={cav} fill="none" {...K} />
        </g>
      )}
      {/* верхняя губа (лук Купидона) и нижняя губа */}
      <path d={`M${-cw} ${cy} C-16 86 -6 90 0 88 C6 90 16 86 ${cw} ${cy} C14 ${top} -14 ${top} ${-cw} ${cy} Z`} fill={MAX.lip} />
      <path d={`M${-cw + 3} ${cy + 2 + (open ? bot - 96 : 0) * 0.15} C-14 ${open ? bot + 4 : 99} 14 ${open ? bot + 4 : 99} ${cw - 3} ${cy + 2 + (open ? bot - 96 : 0) * 0.15} C14 ${(open ? bot : 95) + 13} -14 ${(open ? bot : 95) + 13} ${-cw + 3} ${cy + 2 + (open ? bot - 96 : 0) * 0.15} Z`} fill={MAX.lipLo} />
      <path d={`M-10 ${(open ? bot : 95) + 8} C-4 ${(open ? bot : 95) + 10} 4 ${(open ? bot : 95) + 10} 10 ${(open ? bot : 95) + 8}`} stroke="rgba(255,255,255,0.25)" strokeWidth={2} fill="none" />
      {!open && <path d={`M${-cw - 2} ${cy} C-12 ${97 + trem} 12 ${97 + trem} ${cw + 2} ${cy}`} fill="none" {...K} />}
      <path d={down > 2 ? `M${-cw - 2} ${cy - 1} l-3 6 M${cw + 2} ${cy - 1} l3 6` : `M${-cw - 4} 91 l4 3 M${cw + 4} 91 l-4 3`} {...FOLD} />
      {cracked && <path d="M-18 90 l1 5 M-6 89 l-1 6 M8 89 l1 5 M19 91 l-1 5 M-12 99 l1 6 M10 99 l-1 6 M0 100 l0 5" stroke="#5E2E26" strokeWidth={1.3} strokeLinecap="round" />}
    </g>
  );
};
export const MaxHead: React.FC<HeadProps> = (props) => {
  const dirCtx = React.useContext(FaceDirection);
  const { t, lid = 0.32, squint: squint0 = 0.15, brow: brow0 = 0.3, lipTremble = 0, veins = 0, tired = 0, gaunt = 0.3, sweat = 0, turn = 0, light = {}, noBlink } = props;
  const expr = props.expr ?? dirCtx.expr ?? "neutral", ms = props.mouthState ?? dirCtx.mouthState;
  const shockAt = props.shockAt ?? dirCtx.shockAt, flinchAt = props.flinchAt ?? dirCtx.flinchAt ?? [], shiver = props.shiver ?? dirCtx.shiver ?? 0;
  const dart = props.dart ?? dirCtx.dart, gaze = props.gaze ?? dirCtx.gaze;
  // взгляд: цель режиссуры → бегающий взгляд (саккады 120 мс) → проп look
  const dk = dart ? (Math.floor(t / 0.7) % 2 === 0 ? 0 : 1) : 0, dsw = dart ? clamp(((t % 0.7) ) / 0.12) : 1;
  const look: V = dart ? [dart[1 - dk][0] + (dart[dk][0] - dart[1 - dk][0]) * dsw, dart[1 - dk][1] + (dart[dk][1] - dart[1 - dk][1]) * dsw] : gaze ?? props.look ?? [0, 0];
  const shockK = shockAt !== undefined ? clamp((t - shockAt) / 0.133) * (1 - clamp((t - shockAt - 0.9) / 1.2)) : expr === "shock" ? 1 : 0;
  const painK = expr === "pain" || expr === "panic" ? 1 : expr === "exhaustion" ? 0.6 : 0;
  const vK = expr === "determined" || expr === "anger" ? 1 : 0;
  const lowAdd = expr === "pain" || expr === "panic" ? 0.45 : expr === "disgust" ? 0.55 : expr === "exhaustion" ? 0.35 : shiver > 0 ? 0.4 : 0;
  const squint = Math.max(squint0, lowAdd);
  const brow = brow0 + 0.8 * vK - 0.5 * painK;
  const crease = Math.max(lowAdd > 0 ? 0.8 : 0, 0);
  // рот
  const mouth = ms === "pain_clench" ? "grit" : ms ? "open" : props.mouth ?? "closed";
  const breathM = 0.5 + 0.5 * Math.sin((t * 2 * Math.PI) / 1.6);
  const mouthOpen = ms === "thirsty" ? 0.14 : ms === "shock_gasp" ? 0.55 + 0.35 * (shockAt !== undefined ? clamp((t - shockAt) / 0.12) : 1) : ms === "exhausted" ? 0.18 + 0.16 * breathM : ms === "disgust" ? 0.12 : ms === "pain_clench" ? undefined : props.mouthOpen;
  const cracked = props.cracked ?? ms === "thirsty";
  const asym = ms === "pain_clench" ? { r: -4, dx: 3, dy: 0 } : ms === "disgust" ? { r: -7, dx: -4, dy: -4 } : { r: 0, dx: 0, dy: 0 };
  const nasoK = ms === "pain_clench" || ms === "disgust" ? 1 : 0;
  const swallow = ms === "thirsty" ? pulse(t % 2.4, 1.6, 0.18, 0.3) : 0;
  // микродвижения головы: дыхание ±1.5°, рывок 150 мс, озноб ±2px
  const breathR = 1.5 * Math.sin((t * 2 * Math.PI) / 3.4);
  const fl = flinchAt.reduce((m, a) => Math.max(m, pulse(t, a, 0.15, 0.45)), 0);
  const shx = shiver * 2 * Math.sin(t * 61), shy = shiver * 1.5 * Math.sin(t * 47 + 1);
  const headT = `translate(${shx.toFixed(2)} ${(shy - 8 * fl).toFixed(2)}) rotate(${(breathR - 4 * fl).toFixed(2)} 0 200) scale(${(1 - 0.03 * fl).toFixed(4)})`;
  const id = useUid();
  const side = light.side ?? 1, shade = light.shade ?? 0.68, rim = light.rim === undefined ? null : light.rim;
  const blink = noBlink ? 0 : blinkAt(t, shockAt);
  const low = Math.max(squint, blink * 0.3);
  // радужка и блик видны всегда, кроме моргания: зазор век ≥ 7 ед.
  // lid ≥ 0.9 — глаза закрыты намеренно (зажмурился)
  const L = lid >= 0.9 ? 0.92 : blink > 0.5 ? Math.max(lid, blink * 0.92) : Math.min(Math.max(lid, blink * 0.92), (13 - 9 * low) / 21);
  const fx = turn * 14;
  // брови: brow>0 — сведены вниз (V), painK — «домик страдания» (внутренние края вверх и внутрь), shockK — подброс на −6px
  const bIn = brow * 7 - painK * 9, ix = painK * 3, oy = -6 * shockK + painK * 2, iy = bIn - 6 * shockK;
  const browL = `M-66 ${-36 + oy} C-54 ${-49 + oy} -32 ${-49 + (oy + iy) / 2} ${-13 + ix} ${-38 + iy} L${-14 + ix} ${-29 + iy} C-31 ${-38 + (oy + iy) / 2} -50 ${-39 + oy} -64 ${-27 + oy} Z`;
  const browR = `M66 ${-36 + oy} C54 ${-49 + oy} 32 ${-49 + (oy + iy) / 2} ${13 - ix} ${-38 + iy} L${14 - ix} ${-29 + iy} C31 ${-38 + (oy + iy) / 2} 50 ${-39 + oy} 64 ${-27 + oy} Z`;
  const o = mouthOpen ?? (mouth === "open" ? 0.45 : mouth === "gasp" ? 0.9 : 0);
  const trem = lipTremble * 1.6 * Math.sin(t * 31);
  const shadowPath = "M8 -240 C20 -60 26 40 6 260 L320 260 L320 -240 Z";
  const jaw = mouth === "grit" ? 1 : 0;
  return (
    <g transform={headT}>
      <defs>
        <clipPath id={`f${id}`}><path d={FACE} transform={`scale(${HW} 1)`} /></clipPath>
        <clipPath id={`u${id}`}><path d={FACE} /><path d={HAIR} /><path d={EAR_L} /><path d={EAR_R} /><path d="M-50 100 L-56 240 L56 240 L50 100 Z" /></clipPath>
        <clipPath id={`s${id}`}><path d={FACE} /></clipPath>
      </defs>
      <g transform={`scale(${HW} 1)`}>
        <path d="M-50 100 L-56 240 L56 240 L50 100 Z" fill={MAX.skin} {...K} />
        <path d="M-40 150 L-14 232 M40 150 L14 232" {...FOLD} />
        <path d="M-8 176 Q0 186 8 176" {...FOLD} transform={`translate(0 ${(-7 * swallow).toFixed(2)})`} />
        <path d="M-42 196 Q0 206 42 196 M-38 214 Q0 222 38 214" {...FOLD} opacity={0.5} />
        <path d="M-50 120 C-30 160 30 160 50 120 L50 100 L-50 100 Z" fill="rgba(0,0,0,0.3)" />
        <path d={EAR_L} fill={MAX.skin} {...K} />
        <path d={EAR_R} fill={MAX.skin} {...K} />
        <path d="M-92 -8 C-98 6 -94 22 -88 26 M92 -8 C98 6 94 22 88 26" {...FOLD} />
        <path d={FACE} fill={MAX.skin} />
        <g clipPath={`url(#s${id})`}>
          {/* тени под скулами (впалые щёки от голода) и блик скулы */}
          <path d="M-84 14 C-70 40 -58 58 -40 72 C-52 50 -62 34 -70 12 Z M84 14 C70 40 58 58 40 72 C52 50 62 34 70 12 Z" fill="#5A2E22" opacity={0.16 + 0.34 * gaunt} />
          <path d="M-76 4 C-64 14 -52 18 -38 18 M76 4 C64 14 52 18 38 18" stroke="rgba(255,235,215,0.35)" strokeWidth={3} fill="none" />
          <ellipse cx={-52} cy={34} rx={22} ry={12} fill={MAX.skinWarm} opacity={0.25} />
          <ellipse cx={52} cy={34} rx={22} ry={12} fill={MAX.skinWarm} opacity={0.25} />
          {jaw > 0 && <path d="M-74 60 C-70 80 -66 96 -60 108 M74 60 C70 80 66 96 60 108" {...FOLD} strokeWidth={3} />}
          <g transform={`translate(${fx} 0)`}><StubbleLayer clipId={`s${id}`} gid={id} /></g>
        </g>
        <g transform={`translate(${fx} 0)`}>
          {/* морщины: лоб (сильнее, когда брови вверх), переносица (сильнее при хмурости), гусиные лапки, под глазами, носогубные, марионетки, шея */}
          <path d="M-6 -32 l-3 15 M6 -32 l3 15 M-14 -30 l-2 9" {...FOLD} opacity={Math.min(1, 0.5 + 0.5 * Math.max(0, brow, painK))} strokeWidth={2 + 1.2 * painK} />
          <path d="M-48 -90 C-34 -95 -18 -95 -4 -92 M6 -93 C20 -96 34 -95 48 -90 M-42 -78 C-24 -83 -8 -82 4 -80 M10 -80 C22 -83 34 -82 44 -78 M-30 -66 C-16 -70 -2 -69 8 -67 M14 -67 C22 -69 30 -68 36 -66" {...FOLD} opacity={Math.min(1, 0.5 + 0.5 * Math.max(0, -brow0, painK, shockK))} />
          <path d="M-6 -18 q6 -3 12 0" {...FOLD} opacity={0.6} />
          <path d="M60 -6 l11 -6 M62 1 l13 -1 M60 8 l11 5 M-62 -4 l-9 -6 M-63 8 l-10 5" {...FOLD} />
          <path d="M-56 12 C-46 22 -32 22 -22 15 M56 12 C46 22 32 22 22 15" {...FOLD} opacity={0.55} />
          <path d="M-34 100 C-36 110 -38 118 -42 128 M34 100 C36 110 38 118 42 128" {...FOLD} opacity={0.5} />
          <path d="M-74 22 C-62 36 -50 42 -36 44 M74 22 C62 36 50 42 36 44" {...FOLD} />
          {nasoK > 0 && <path d="M-22 50 C-34 64 -40 82 -36 98 M22 50 C34 64 40 82 36 98" {...FOLD} strokeWidth={3.4} opacity={0.85} />}
          {ms === "disgust" && <path d="M-14 22 l-9 -5 M-12 30 l-10 -2 M14 22 l9 -5" {...FOLD} strokeWidth={2.4} />}
          <path d={`M-24 54 C-36 68 ${-40 - 3 * o} ${84 + 6 * o} ${-38 - 2 * o} ${100 + 8 * o} M24 54 C36 68 ${40 + 3 * o} ${84 + 6 * o} ${38 + 2 * o} ${100 + 8 * o}`} {...FOLD} />
          <path d="M-14 126 Q0 121 14 126" {...FOLD} />
        </g>
      </g>
      {/* глаза — без растяжения черепа */}
      <g transform={`translate(${fx * HW} 0)`}>
        <CharacterEyes cx={-38 * HW} side={-1} lid={L} lower={low} look={look} veins={veins} tired={tired} squash={1 - Math.max(0, turn) * 0.22} crease={crease} />
        <CharacterEyes cx={38 * HW} side={1} lid={L} lower={low} look={look} veins={veins} tired={tired} squash={1 + Math.min(0, turn) * 0.22} crease={crease} />

        {lid >= 0.9 && [-1, 1].map((sd) => <g key={sd} transform={`translate(${sd * 38 * HW} 0)`}>
          <path d="M-22 1 C-12 -10 10 -11 22 -1 C12 8 -10 9 -22 1 Z" fill={MAX.skin} />
          <path d="M-22 1 C-12 -10 10 -11 22 -1 C12 8 -10 9 -22 1 Z" fill="#0B0D10" opacity={0.18} />
          <path d="M-22 0 C-10 7 10 7 22 0" fill="none" stroke="#1A1817" strokeWidth={2.6} strokeLinecap="round" />
          <path d="M-14 5 l-2 4 M-6 7 l-1 4 M3 7 l1 4 M12 5 l2 4" stroke="#1A1817" strokeWidth={1.4} strokeLinecap="round" />
          <path d="M-20 -6 C-8 -13 10 -13 20 -6" fill="none" stroke="rgba(0,0,0,0.25)" strokeWidth={1.5} />
        </g>)}
      </g>
      <g transform={`scale(${HW} 1)`}>
        <g transform={`translate(${fx} 0)`}>
          <path d={browL} fill={MAX.brow} {...KS} />
          <path d={browR} fill={MAX.brow} {...KS} />
          <FaceScar />
          {light.top && (
            <g fill={SHADOW}>
              <path d="M-70 -30 C-50 -40 -24 -40 -10 -30 C-20 -16 -56 -14 -70 -30 Z M70 -30 C50 -40 24 -40 10 -30 C20 -16 56 -14 70 -30 Z" opacity={0.12} />
              <path d="M-16 64 C-8 72 8 72 16 64 C8 76 -8 76 -16 64 Z" opacity={0.35} />
              <path d="M-20 102 C-8 110 8 110 20 102 C10 116 -10 116 -20 102 Z" opacity={0.3} />
            </g>
          )}
          <path d="M10 -22 C14 2 17 30 21 50" {...FOLD} />
          <path d="M-9 -20 C-12 4 -14 30 -17 48" {...FOLD} opacity={0.5} />
          <path d="M2 30 C6 44 8 52 4 58 C10 54 14 46 10 34 Z" fill="rgba(0,0,0,0.14)" />
          <path d="M-17 50 C-22 60 -13 68 -4 62 M4 62 C13 68 22 60 17 50" fill="none" {...KS} />
          <path d="M-8 64 Q0 69 8 64" fill="none" {...KS} />
          <path d="M-14 62 C-12 58 -6 60 -5 64 Z M14 62 C12 58 6 60 5 64 Z" fill="#3A221C" />
          <g transform={`translate(${asym.dx} ${asym.dy}) rotate(${asym.r} 0 94)`}><Mouth o={o} grit={mouth === "grit"} cracked={cracked} trem={trem} down={ms === "pain_clench" ? 8 : ms === "exhausted" ? 6 : ms === "thirsty" ? 5 : ms === "disgust" ? 4 : 0} /></g>
          {sweat > 0 && [[-52, -96], [40, -104], [70, -40]].map(([x, y], i) => {
            const yy = y + ((t * 12 + i * 17) % 30) * sweat;
            return <path key={i} d={`M${x} ${yy} q5 9 0 13 q-5 -4 0 -13 Z`} fill="#CFE3F0" stroke="#5B7C94" strokeWidth={1.4} opacity={sweat} />;
          })}
        </g>
        <BuzzCut clipId={`s${id}`} gid={id} />
        <g clipPath={`url(#u${id})`}>
          <g transform={`scale(${side} 1)`}><Shade o={shade} y0={-280} y1={320} top={light.top} /></g>
          {light.warm && <WarmBounce c={light.warm} sd={light.warmSide ?? -1} cy={150} r={230} />}
          {rim && (
            <g>
              <clipPath id={`r${id}`}><rect x={side === 1 ? 30 : -330} y={-260} width={300} height={520} /></clipPath>
              <g clipPath={`url(#r${id})`}>
                <path d={FACE} fill="none" stroke={rim} strokeWidth={8} vectorEffect={NS} />
                <path d={side === 1 ? EAR_R : EAR_L} fill="none" stroke={rim} strokeWidth={8} vectorEffect={NS} />
              </g>
            </g>
          )}
        </g>
        <path d={FACE} fill="none" {...K} />
      </g>
    </g>
  );
};

// ---------- кисть ----------
// Запястье в (0,0), кисть вниз (+y). Пальцы — один <path> из подпутей, веером, зазор > обводки, основания под ладонью.
export const MaxHand: React.FC<{ type?: "grip" | "point" | "flat"; item?: React.ReactNode; dark?: number; s?: number }> = ({ type = "grip", item, dark = 0, s = 1 }) => {
  const shadeO = 0.68 * dark;
  if (type === "flat") {
    const fingers = [-27, -9, 9, 27].map((x, i) => {
      const len = [44, 52, 50, 40][i], sp = (x / 27) * 6;
      return `M${x - 7} 60 L${x - 7 + sp} ${60 + len} Q${x + sp} ${68 + len} ${x + 7 + sp} ${60 + len} L${x + 7} 60 Z`;
    }).join(" ");
    return (
      <g transform={`scale(${s})`}>
        <path d={fingers} fill={MAX.skin} {...KS} />
        <path d="M-37 -4 C-42 30 -40 58 -34 70 L34 70 C40 56 42 30 37 -4 Z" fill={MAX.skin} {...K} />
        <path d="M-37 18 C-56 30 -62 52 -54 66 C-48 72 -40 64 -38 50" fill={MAX.skin} {...KS} />
        <path d="M-20 64 l0 -6 M0 66 l0 -6 M20 64 l0 -6" {...FOLD} />
        {shadeO > 0 && <path d="M-37 -4 C-42 30 -40 58 -34 70 L34 70 C40 56 42 30 37 -4 Z" fill={SHADOW} opacity={shadeO} />}
      </g>
    );
  }
  if (type === "point") {
    return (
      <g transform={`scale(${s})`}>
        <path d="M-8 64 L-8 128 Q0 138 8 128 L8 64 Z" fill={MAX.skin} {...KS} />
        <path d="M-36 -4 C-42 26 -40 54 -32 72 L32 72 C40 54 42 26 36 -4 Z" fill={MAX.skin} {...K} />
        <path d="M-30 58 h22 a7 7 0 0 1 0 14 h-22 a7 7 0 0 1 0 -14 Z M12 58 h20 a7 7 0 0 1 0 14 h-20 a7 7 0 0 1 0 -14 Z M14 40 h18 a7 7 0 0 1 0 14 h-18 a7 7 0 0 1 0 -14 Z" fill={MAX.skin} {...KS} />
        <path d="M-36 16 C-54 28 -56 48 -44 58 C-38 62 -32 56 -32 46" fill={MAX.skin} {...KS} />
        {shadeO > 0 && <path d="M-36 -4 C-42 26 -40 54 -32 72 L32 72 C40 54 42 26 36 -4 Z" fill={SHADOW} opacity={shadeO} />}
      </g>
    );
  }
  // grip: ладонь (сзади) → предмет → пальцы (спереди). Каждый палец растёт из своей костяшки, веером, зазор 4 > обводки.
  const FING: [number, number, number][] = [[-27, -5, 38], [-9, -1.5, 44], [9, 1.5, 42], [27, 5, 34]];
  return (
    <g transform={`scale(${s})`}>
      <path d="M-36 -4 C-42 26 -40 50 -32 64 L32 64 C40 50 42 26 36 -4 Z" fill={MAX.skin} {...K} />
      {item}
      {FING.map(([x, f, l], i) => {
        const d = `M${x} 48 Q${x + f * 0.4} ${48 + l * 0.6} ${x + f} ${48 + l}`;
        return (
          <g key={i}>
            <path d={d} fill="none" stroke={INKC} strokeWidth={14} strokeLinecap="round" />
            <path d={d} fill="none" stroke={MAX.skin} strokeWidth={10} strokeLinecap="round" />
            <path d={`M${x + f * 0.55 - 4} ${48 + l * 0.6} q4 2.5 8 0`} {...FOLD} />
          </g>
        );
      })}
      {/* тыльная сторона кисти и костяшки поверх оснований пальцев (нахлёст 6) */}
      <path d="M-37 24 C-39 42 -36 54 -30 56 C-12 60 12 60 30 56 C36 54 39 42 37 24 Z" fill={MAX.skin} {...KS} />
      <path d="M-33 54 q6 -5 12 0 M-15 56 q6 -5 12 0 M3 56 q6 -5 12 0 M21 54 q6 -5 12 0" {...FOLD} />
      {/* большой палец сбоку ладони */}
      <path d="M-36 8 C-52 16 -58 34 -50 46 C-45 52 -37 49 -35 41" fill={MAX.skin} {...KS} />
      {shadeO > 0 && <path d="M-37 -4 C-42 26 -44 60 -32 96 L32 96 C44 60 42 26 37 -4 Z" fill={SHADOW} opacity={shadeO * 0.8} />}
    </g>
  );
};

/** Тёплый отблеск снизу сбоку (костёр): мягкое радиальное пятно в режиме screen. */
const WarmBounce: React.FC<{ c: string; sd: 1 | -1; cy: number; r: number; cx?: number }> = ({ c, sd, cy, r, cx }) => {
  const id = useUid();
  return (
    <g style={{ mixBlendMode: "screen" }}>
      <defs><radialGradient id={`wb${id}`} cx={cx ?? sd * 110} cy={cy} r={r} gradientUnits="userSpaceOnUse"><stop offset="0" stopColor={c} stopOpacity={0.55} /><stop offset="1" stopColor={c} stopOpacity={0} /></radialGradient></defs>
      <rect x={-600} y={cy - r - 400} width={1200} height={2 * r + 800} fill={`url(#wb${id})`} />
    </g>
  );
};

/** Большая общая тень: персонаж целиком в тени (62% силы), плюс мягкий градиент к теневой стороне. Без жёсткой границы по лицу. */
const Shade: React.FC<{ o: number; y0: number; y1: number; top?: boolean }> = ({ o, y0, y1, top }) => {
  const id = useUid();
  return (
    <g>
      <defs>
        <linearGradient id={`sg${id}`} gradientUnits="userSpaceOnUse" x1={top ? 0 : -50} y1={top ? y0 + (y1 - y0) * 0.55 : 0} x2={top ? 0 : 140} y2={top ? y0 : 0}>
          <stop offset="0" stopColor={SHADOW} stopOpacity={0} />
          <stop offset="1" stopColor={SHADOW} stopOpacity={o * 0.5} />
        </linearGradient>
      </defs>
      <rect x={-600} y={y0} width={1200} height={y1 - y0} fill={SHADOW} opacity={o * 0.62} />
      <rect x={-600} y={y0} width={1200} height={y1 - y0} fill={`url(#sg${id})`} />
    </g>
  );
};

/** Кисть с рацией у уха (оси экрана, начало — запястье). Сэндвич: ладонь сзади → рация → 4 согнутых пальца спереди (по 2 фаланги, костяшки, тень между пальцами) → большой палец на левой грани. */
export const RadioHand: React.FC<{ t: number; dark?: number; radio: React.ReactNode }> = ({ dark = 0, radio }) => {
  const skin = MAX.skin, sh = 0.68 * dark;
  const rows = [-92, -76, -60, -44];
  const sd = (d: string) => sh > 0 ? <path d={d} fill={SHADOW} opacity={sh} /> : null;
  const PALM = "M2 4 C-30 6 -70 -8 -82 -40 C-88 -70 -84 -96 -72 -104 C-40 -100 -10 -96 8 -80 C16 -50 14 -20 2 4 Z";
  const THUMB = "M-4 -30 C6 -42 10 -62 6 -78 C2 -86 -6 -84 -8 -76 C-10 -64 -12 -50 -14 -40 Z";
  return (
    <g>
      {/* ладонь сзади корпуса, запястье справа снизу */}
      <path d={PALM} fill={skin} {...K} />{sd(PALM)}
      {/* рация */}
      <g transform="translate(-40 -66) scale(0.7)">{radio}</g>
      {/* 4 согнутых пальца: костяшка на левой грани → проксимальная фаланга по передней панели вправо → средняя загибается вниз; тень между пальцами */}
      {rows.map((y, i) => {
        const l1 = 26 - i * 2, l2 = 14 - i;
        const d = `M-74 ${y} L${-74 + l1} ${y + 2} Q${-70 + l1 + l2 * 0.6} ${y + 3} ${-72 + l1 + l2} ${y + 10}`;
        return (
          <g key={i}>
            <path d={`M-76 ${y + 8} L${-72 + l1} ${y + 10}`} stroke="rgba(0,0,0,0.45)" strokeWidth={3} />
            <path d={d} fill="none" stroke={INKC} strokeWidth={14} strokeLinecap="round" strokeLinejoin="round" />
            <path d={d} fill="none" stroke={skin} strokeWidth={10} strokeLinecap="round" strokeLinejoin="round" />
            {sh > 0 && <path d={d} fill="none" stroke={SHADOW} strokeWidth={10} strokeLinecap="round" opacity={sh * 0.9} />}
            <path d={`M${-74 + l1 - 3} ${y - 4} q3 5 0 11`} fill="none" stroke="rgba(26,24,23,0.55)" strokeWidth={1.6} />
            <ellipse cx={-76} cy={y} rx={6} ry={5} fill={skin} stroke={INKC} strokeWidth={1.6} />
            {sh > 0 && <ellipse cx={-76} cy={y} rx={6} ry={5} fill={SHADOW} opacity={sh} />}
          </g>
        );
      })}
      {/* большой палец обхватывает правую грань */}
      <path d={THUMB} fill={skin} {...KS} />{sd(THUMB)}
    </g>
  );
};

// ---------- кости ----------
const ang = (dx: number, dy: number) => (Math.atan2(-dx, dy) * 180) / Math.PI;
const Seg: React.FC<{ len: number; w1: number; w2: number; color: string; dark?: number; seam?: boolean }> = ({ len, w1, w2, color, dark = 0, seam }) => {
  const id = useUid();
  const d = `M${-w1 / 2} -6 L${-w2 / 2} ${len + 6} A${w2 / 2} ${w2 / 2} 0 0 0 ${w2 / 2} ${len + 6} L${w1 / 2} -6 A${w1 / 2} ${w1 / 2} 0 0 0 ${-w1 / 2} -6 Z`;
  return (
    <g>
      <clipPath id={`g${id}`}><path d={d} /></clipPath>
      <path d={d} fill={color} {...K} />
      <g clipPath={`url(#g${id})`}>
        <rect x={w1 * 0.12} y={-60} width={w1} height={len + 120} fill="rgba(0,0,0,0.22)" />
        {seam && <path d={`M${-w1 * 0.1} 10 L${-w2 * 0.1} ${len - 10}`} stroke="rgba(0,0,0,0.25)" strokeWidth={2} vectorEffect={NS} />}
        {dark > 0 && <rect x={-200} y={-60} width={400} height={len + 120} fill={SHADOW} opacity={0.68 * dark} />}
      </g>
      <path d={d} fill="none" {...K} />
    </g>
  );
};
export const Limb: React.FC<{ a: V; b: V; c: V; w: [number, number, number]; color: string; end?: React.ReactNode; endRot?: number; dark?: number; cuff?: string }> = ({ a, b, c, w, color, end, endRot = 0, dark = 0, cuff }) => {
  const l1 = Math.hypot(b[0] - a[0], b[1] - a[1]), l2 = Math.hypot(c[0] - b[0], c[1] - b[1]);
  const t1 = ang(b[0] - a[0], b[1] - a[1]), t2 = ang(c[0] - b[0], c[1] - b[1]);
  return (
    <g transform={`translate(${a[0]} ${a[1]}) rotate(${t1})`}>
      <Seg len={l1} w1={w[0]} w2={w[1]} color={color} dark={dark} seam />
      <g transform={`translate(0 ${l1}) rotate(${t2 - t1})`}>
        <Seg len={l2} w1={w[1]} w2={w[2]} color={color} dark={dark} />
        {cuff && <rect x={-w[2] / 2 - 2} y={l2 - 16} width={w[2] + 4} height={22} rx={8} fill={cuff} {...KS} />}
        <g transform={`translate(0 ${l2 - 4}) rotate(${endRot})`}>{end}</g>
      </g>
    </g>
  );
};
const Boot: React.FC<{ dark?: number; side?: 1 | -1 }> = ({ dark = 0, side = 1 }) => (
  <g transform={`scale(${side} 1)`}>
    <path d="M-44 -30 L-46 40 C-46 62 -30 70 0 70 L60 70 C84 70 92 54 80 40 C64 26 40 22 34 -30 Z" fill={MAX.boot} {...K} />
    <path d="M-48 58 L86 58 L86 74 C40 80 -10 80 -48 74 Z" fill={MAX.sole} {...KS} />
    <path d="M-20 -14 l40 0 M-20 2 l40 0 M-18 18 l38 0" stroke="#7a6a58" strokeWidth={2.5} vectorEffect={NS} />
    {dark > 0 && <path d="M-44 -30 L-46 40 C-46 62 -30 70 0 70 L60 70 C84 70 92 54 80 40 C64 26 40 22 34 -30 Z" fill={SHADOW} opacity={0.68 * dark} />}
  </g>
);

// ---------- тело ----------
export type Arm = { e: V; h: V; hand?: "grip" | "point" | "flat"; item?: React.ReactNode; rot?: number; custom?: React.ReactNode; upright?: boolean };
export type Leg = { k: V; a: V; bare?: boolean; swollen?: number; boot?: boolean; flex?: number };
export const MaxCharacter: React.FC<{
  t: number; x?: number; y?: number; s?: number; rot?: number;
  armL: Arm; armR: Arm; legL: Leg; legR: Leg; legsFront?: boolean;
  head?: HeadProps; headTilt?: number; light?: Light; tremble?: number; breathe?: number; poison?: number; shrug?: number; detail?: boolean;
}> = ({ t, x = 0, y = 0, s = 1, rot = 0, armL, armR, legL, legR, legsFront = true, head = { t }, headTilt = 0, light = {}, tremble = 0, breathe = 1, poison = 0, shrug = 0, detail }) => {
  const id = useUid();
  const side = light.side ?? 1;
  const br = 1 + 0.02 * (0.5 + 0.5 * Math.sin(t * 2.4)) * breathe;
  // дрожь — только торс+голова, плавный шум
  const n1 = Math.sin(t * 23.1) * 0.6 + Math.sin(t * 37.7) * 0.4, n2 = Math.cos(t * 29.3) * 0.6 + Math.sin(t * 41.9) * 0.4;
  const tx = 2.5 * tremble * n1, ty = 2.5 * tremble * n2;
  const shY = -300 * (br - 1) - 34 * shrug; // плечи поднимаются на вдохе и при напряжении
  const TORSO = "M-100 -600 C-150 -598 -212 -585 -228 -552 C-242 -480 -232 -300 -204 -120 L-196 10 L196 10 L204 -120 C232 -300 242 -480 228 -552 C212 -585 150 -598 100 -600 Z";
  const darkL = side === -1 ? 1 : 0.62, darkR = side === 1 ? 1 : 0.62; // общая тень на обеих сторонах
  const legEl = (lg: Leg, hip: V, sd: 1 | -1, dk: number) => (
    <Limb a={hip} b={lg.k} c={lg.a} w={[150, 118, 96]} color={MAX.pants} dark={dk} endRot={lg.flex ?? 0}
      end={lg.boot === false ? <g><ellipse cx={0} cy={30} rx={46 + 16 * (lg.swollen ?? 0)} ry={60} fill={lg.swollen ? "#A8606A" : MAX.skin} {...K} /></g> : <Boot dark={dk} side={sd} />} />
  );
  const legs = (
    <g>
      {legEl(legL, [-95, -10], -1, darkL)}
      {legEl(legR, [95, -10], 1, darkR)}
      {poison > 0 && (() => {
        const kx = legR.k, ax = legR.a, L = 260;
        const p = `M${ax[0]} ${ax[1] - 10} C${(ax[0] + kx[0]) / 2 + 20} ${(ax[1] + kx[1]) / 2} ${kx[0] - 10} ${kx[1] + 40} ${kx[0]} ${kx[1]}`;
        const p2 = `M${ax[0] + 24} ${ax[1] - 20} C${(ax[0] + kx[0]) / 2 + 40} ${(ax[1] + kx[1]) / 2 + 10} ${kx[0] + 20} ${kx[1] + 50} ${kx[0] + 26} ${kx[1] + 10}`;
        return (
          <g>
            <ellipse cx={ax[0]} cy={ax[1] - 30} rx={70 + 20 * poison} ry={90} fill="#8E3F52" opacity={0.75} {...K} />
            <path d={p} fill="none" stroke="#5A1424" strokeWidth={5} strokeDasharray={L} strokeDashoffset={L * (1 - poison)} vectorEffect={NS} />
            <path d={p2} fill="none" stroke="#5A1424" strokeWidth={4} strokeDasharray={L} strokeDashoffset={L * (1 - poison)} vectorEffect={NS} />
          </g>
        );
      })()}
    </g>
  );
  const arm = (a: Arm, sh: V, dk: number) => (
    <Limb a={sh} b={a.e} c={a.h} w={[106, 94, 78]} color={MAX.jacket} dark={dk} cuff={MAX.jacketDk} endRot={a.upright ? -ang(a.h[0] - a.e[0], a.h[1] - a.e[1]) : (a.rot ?? 0)}
      end={a.custom ?? <MaxHand type={a.hand} item={a.item} dark={dk} />} />
  );
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      {!legsFront && legs}
      <g transform={`translate(${tx} ${ty})`}>
        {/* капюшон за шеей */}
        <path d="M-160 -596 C-150 -668 -100 -690 0 -694 C100 -690 150 -668 160 -596 Z" fill={MAX.hood} {...K} />
        <g transform={`translate(0 -300) scale(1 ${br}) translate(0 300)`}>
          <clipPath id={`t${id}`}><path d={TORSO} /></clipPath>
          <path d={TORSO} fill={MAX.jacket} {...K} />
          <g clipPath={`url(#t${id})`}>
            <path d="M0 -600 L0 10" stroke={MAX.jacketDk} strokeWidth={5} vectorEffect={NS} />
            <path d="M-170 -420 L-50 -420 L-54 -340 L-166 -340 Z M50 -420 L170 -420 L166 -340 L54 -340 Z" fill={MAX.jacketDk} {...KS} />
            <path d="M-200 -200 L200 -200" stroke="rgba(0,0,0,0.25)" strokeWidth={3} vectorEffect={NS} />
            <path d="M-120 -560 C-80 -540 -40 -536 -6 -536 M120 -560 C80 -540 40 -536 6 -536" {...FOLD} />
            {detail && (
              <g>
                {/* ветрозащитная планка с молнией и кнопками */}
                <path d="M-16 -600 L16 -600 L16 10 L-16 10 Z" fill={MAX.jacketDk} />
                <path d={Array.from({ length: 50 }, (_, i) => `M-4 ${-596 + i * 12} l8 0`).join(" ")} stroke="#1B1F1A" strokeWidth={3} />
                {[-520, -400, -280, -160, -40].map((yy) => <circle key={yy} cx={0} cy={yy} r={7} fill="#2A3026" stroke={INKC} strokeWidth={2} />)}
                {/* клапаны карманов с кнопками */}
                <path d="M-176 -432 L-44 -432 L-48 -396 C-80 -388 -140 -388 -172 -396 Z M44 -432 L176 -432 L172 -396 C140 -388 80 -388 48 -396 Z" fill={MAX.jacket} stroke={INKC} strokeWidth={2.5} />
                <path d="M-172 -398 C-140 -390 -80 -390 -48 -398 M48 -398 C80 -390 140 -390 172 -398" stroke="#0E120E" strokeWidth={6} opacity={0.6} fill="none" />
                <circle cx={-110} cy={-408} r={6} fill="#2A3026" stroke={INKC} strokeWidth={2} /><circle cx={110} cy={-408} r={6} fill="#2A3026" stroke={INKC} strokeWidth={2} />
                {/* плечевые швы и строчки */}
                <path d="M-212 -540 C-170 -520 -130 -540 -96 -600 M212 -540 C170 -520 130 -540 96 -600" fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={3} vectorEffect={NS} />
                <path d="M-206 -534 C-166 -514 -128 -534 -92 -594 M206 -534 C166 -514 128 -534 92 -594" fill="none" stroke="rgba(0,0,0,0.3)" strokeWidth={1.5} strokeDasharray="6 6" vectorEffect={NS} />
                {/* жёсткие складки груди и живота */}
                <path d="M-150 -300 C-110 -280 -70 -284 -30 -300 M30 -300 C70 -284 110 -280 150 -300 M-160 -150 C-120 -130 -80 -136 -30 -150 M30 -150 C80 -136 120 -130 160 -150 M-180 -80 C-140 -60 -90 -64 -40 -80 M40 -80 C90 -64 140 -60 180 -80" fill="none" stroke="rgba(14,18,14,0.6)" strokeWidth={4} vectorEffect={NS} />
                {/* глубокие тени: подмышки, под клапанами */}
                <path d="M-232 -540 C-214 -470 -206 -420 -212 -360 L-176 -420 C-190 -470 -200 -510 -232 -540 Z M232 -540 C214 -470 206 -420 212 -360 L176 -420 C190 -470 200 -510 232 -540 Z" fill="#0E120E" opacity={0.8} />
                <path d="M-200 -10 C-100 4 100 4 200 -10 L196 10 L-196 10 Z" fill="#0E120E" opacity={0.6} />
              </g>
            )}
            <g transform={`scale(${side} 1)`}><Shade o={light.shade ?? 0.68} y0={-720} y1={60} top={light.top} /></g>
            {detail && light.warm && <g opacity={0.6}><WarmBounce c="#FF9436" sd={light.warmSide ?? -1} cy={-340} r={360} cx={(light.warmSide ?? -1) * 260} /></g>}
            {detail && light.warm && <path d={`M${(light.warmSide ?? -1) * 228} -552 C${(light.warmSide ?? -1) * 242} -480 ${(light.warmSide ?? -1) * 232} -300 ${(light.warmSide ?? -1) * 204} -120`} fill="none" stroke="#FF9436" strokeWidth={6} opacity={0.75} vectorEffect={NS} />}
          </g>
          {light.rim && (
            <g clipPath={`url(#t${id})`}>
              <clipPath id={`q${id}`}><rect x={side === 1 ? 60 : -360} y={-720} width={300} height={800} /></clipPath>
              <g clipPath={`url(#q${id})`}><path d={TORSO} fill="none" stroke={light.rim} strokeWidth={8} vectorEffect={NS} /></g>
            </g>
          )}
          <path d={TORSO} fill="none" {...K} />
          {/* воротник-стойка и кофта в вырезе */}
          <path d="M-80 -650 L-90 -588 Q0 -556 90 -588 L80 -650 Q0 -628 -80 -650 Z" fill={MAX.jacket} {...K} />
          <path d="M-30 -630 L0 -566 L30 -630 Z" fill={MAX.sweater} {...KS} />
          {detail && <path d="M-90 -588 Q0 -556 90 -588 Q60 -560 0 -548 Q-60 -560 -90 -588 Z" fill="#0E120E" opacity={0.8} />}
        </g>
        <g transform={`translate(0 ${detail ? -800 : -836}) rotate(${headTilt} 0 200)`}>
          <MaxHead {...head} light={{ ...light, ...(head.light ?? {}) }} />
        </g>
      </g>
      {legsFront && legs}
      {arm(armL, [-200 + tx, -540 + shY + ty], darkL)}
      {arm(armR, [200 + tx, -540 + shY + ty], darkR)}
    </g>
  );
};

/** Макс со спины (вид через плечо): затылок, уши, капюшон, плечи. */
const SKULL_B = "M-82 -20 C-90 -90 -66 -160 0 -168 C66 -160 90 -90 82 -20 C80 20 60 60 40 70 L-40 70 C-60 60 -80 20 -82 -20 Z";
const TORSO_B = "M-252 220 C-248 340 -232 460 -214 590 C-120 604 120 604 214 590 C232 460 248 340 252 220 Z";
const PANTS_B = "M-206 576 L206 576 C214 640 218 700 216 820 L22 820 L6 690 L-6 690 L-22 820 L-216 820 C-218 700 -214 640 -206 576 Z";
/** Вид со спины. full — туловище до бёдер: подол куртки, ремень, штаны с задними карманами, левая рука висит вдоль тела. */
export const MaxBack: React.FC<{ t: number; light?: Light; full?: boolean }> = ({ t, light = {}, full }) => {
  const id = useUid();
  const side = light.side ?? 1;
  const BACK = "M-260 260 C-250 120 -200 70 -110 52 C-60 44 -40 30 -40 0 L40 0 C40 30 60 44 110 52 C200 70 250 120 260 260 Z";
  const br = 1 + 0.015 * Math.sin(t * 2.4);
  return (
    <g>
      <clipPath id={`b${id}`}><path d={BACK} />{full && <><path d={TORSO_B} /><path d={PANTS_B} /></>}<path d="M-82 -20 C-90 -90 -66 -160 0 -168 C66 -160 90 -90 82 -20 C80 20 60 60 40 70 L-40 70 C-60 60 -80 20 -82 -20 Z" transform="translate(0 -120)" /></clipPath>
      {full && (
        <g>
          <path d={PANTS_B} fill={MAX.pants} {...K} />
          <path d="M-170 640 L-70 640 L-74 712 L-166 712 Z M70 640 L170 640 L166 712 L74 712 Z" fill="none" stroke="rgba(0,0,0,0.45)" strokeWidth={2.5} vectorEffect={NS} />
          <path d="M0 600 L0 690 M-120 780 C-100 740 -90 720 -70 700 M120 780 C100 740 90 720 70 700" {...FOLD} />
          <path d="M-208 574 L208 574 L208 596 L-208 596 Z" fill="#1B1D20" {...KS} />
          <path d={TORSO_B} fill={MAX.jacket} {...K} />
          <path d="M-214 560 C-120 574 120 574 214 560 L214 590 C120 604 -120 604 -214 590 Z" fill={MAX.jacketDk} {...KS} />
          <path d="M0 240 L0 590 M-200 330 C-180 400 -176 470 -184 540 M200 330 C180 400 176 470 184 540 M-120 420 C-60 440 60 440 120 420" {...FOLD} />
        </g>
      )}
      <g transform={`scale(1 ${br})`}>
        <path d="M-150 70 C-140 0 -90 -20 0 -24 C90 -20 140 0 150 70 Z" fill={MAX.hood} {...K} />
        <path d={BACK} fill={MAX.jacket} {...K} />
        <path d="M-120 140 C-60 120 60 120 120 140" {...FOLD} />
      </g>
      <g transform="translate(0 -120)">
        <path d="M-40 60 L-46 140 L46 140 L40 60 Z" fill={MAX.skin} {...K} />
        <path d={EAR_L} fill={MAX.skin} {...K} />
        <path d={EAR_R} fill={MAX.skin} {...K} />
        <clipPath id={`k${id}`}><path d={SKULL_B} /></clipPath>
        <path d={SKULL_B} fill={MAX.skin} />
        <BuzzCut clipId={`k${id}`} gid={`bk${id}`} nape />
        <path d={SKULL_B} fill="none" {...K} />
        <path d="M-40 60 C-20 66 20 66 40 60" {...FOLD} />
      </g>
      <g clipPath={`url(#b${id})`}>
        <g transform={`scale(${side} 1)`}><Shade o={light.shade ?? 0.68} y0={-320} y1={full ? 840 : 300} top={light.top} /></g>
        {light.rim && <g transform={`scale(${side} 1)`}><path d={"M260 260 C250 120 200 70 110 52 C60 44 40 30 40 0" + (full ? " M252 220 C248 340 232 460 214 590 M206 576 C214 640 218 700 216 820" : "")} fill="none" stroke={light.rim} strokeWidth={8} vectorEffect={NS} /></g>}
      </g>
      {full && (
        <Limb a={[-200, 80]} b={[-238, 330]} c={[-228, 560]} w={[92, 82, 66]} color={MAX.jacket} dark={side === 1 ? 0.62 : 1} cuff={MAX.jacketDk} endRot={4}
          end={<MaxHand type="flat" dark={side === 1 ? 0.62 : 1} s={0.8} />} />
      )}
    </g>
  );
};

/** Эталон: Макс со спины до бёдер, правая рука поднята, рация у уха (сгиб локтя ~95°, складки рукава), левая рука вдоль тела. */
export const MaxBackWithRadio: React.FC<{ t: number; light?: Light; radio: React.ReactNode }> = ({ t, light = {}, radio }) => {
  const a: V = [180, 70], b: V = [262, -20], c: V = [150, -112];
  const t2 = ang(c[0] - b[0], c[1] - b[1]);
  const dk = (light.side ?? 1) === 1 ? 1 : 0.62;
  const folds = [0.3, 0.5, 0.7].map((u) => { const x = b[0] + (c[0] - b[0]) * u, y = b[1] + (c[1] - b[1]) * u; return `M${x - 20} ${y - 14} q10 8 26 6`; }).join(" ");
  return (
    <g>
      <MaxBack t={t} full light={light} />
      <Limb a={a} b={b} c={c} w={[92, 84, 70]} color={MAX.jacket} dark={dk} cuff={MAX.jacketDk} endRot={-t2}
        end={<RadioHand t={t} dark={dk * 0.55} radio={radio} />} />
      <path d={folds} fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={2.4} vectorEffect={NS} />
      <path d={`M${b[0] - 30} ${b[1] - 4} q16 10 34 4`} fill="none" stroke="rgba(0,0,0,0.4)" strokeWidth={2.4} vectorEffect={NS} />
    </g>
  );
};

/** Бюст для крупных планов: капюшон, голова, плечи куртки, воротник-стойка. Единицы головы. */
export const MaxBust: React.FC<{ head: HeadProps; light?: Light }> = ({ head, light = {} }) => {
  const id = useUid();
  const side = light.side ?? 1;
  const dirCtx = React.useContext(FaceDirection);
  const sh = head.shiver ?? dirCtx.shiver ?? 0; // озноб плеч вместе с головой
  const SH = "M-56 214 C-150 218 -236 244 -256 306 L-268 470 L268 470 L256 306 C236 244 150 218 56 214 Z";
  return (
    <g transform={sh ? `translate(${(1.6 * sh * Math.sin(head.t * 59)).toFixed(2)} ${(1.2 * sh * Math.sin(head.t * 43)).toFixed(2)})` : undefined}>
      <path d="M-150 250 C-140 186 -96 168 0 166 C96 168 140 186 150 250 Z" fill={MAX.hood} {...K} />
      <MaxHead {...head} light={{ ...light, ...(head.light ?? {}) }} />
      <clipPath id={`m${id}`}><path d={SH} /></clipPath>
      <path d={SH} fill={MAX.jacket} {...K} />
      <g clipPath={`url(#m${id})`}>
        <path d="M0 230 L0 480" stroke={MAX.jacketDk} strokeWidth={5} vectorEffect={NS} />
        <path d="M-180 330 L-60 330 L-62 400 L-176 400 Z M60 330 L180 330 L176 400 L62 400 Z" fill={MAX.jacketDk} {...KS} />
        <g transform={`scale(${side} 1)`}><Shade o={light.shade ?? 0.68} y0={160} y1={480} top={light.top} /></g>
        {light.warm && <g opacity={0.45}><WarmBounce c={light.warm} sd={light.warmSide ?? -1} cy={360} r={240} /></g>}
        {light.rim && <g><clipPath id={`n${id}`}><rect x={side === 1 ? 80 : -380} y={160} width={300} height={320} /></clipPath><g clipPath={`url(#n${id})`}><path d={SH} fill="none" stroke={light.rim} strokeWidth={8} vectorEffect={NS} /></g></g>}
      </g>
      <path d={SH} fill="none" {...K} />
      <path d="M-74 168 L-86 240 Q0 270 86 240 L74 168 Q0 192 -74 168 Z" fill={MAX.jacket} {...K} />
      <path d="M-74 168 L-86 240 Q0 270 86 240 L74 168 Q0 192 -74 168 Z" fill={SHADOW} opacity={(light.shade ?? 0.68) * 0.62} />
      <path d="M-26 186 L0 250 L26 186 Z" fill={MAX.sweater} {...KS} />
    </g>
  );
};
