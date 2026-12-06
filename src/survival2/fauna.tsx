import React from "react";
import { K, KS, KL, MAX } from "../components/art/Max";
import { FONT } from "../components/art/UI";
import { tr } from "./i18n";
// Фауна и элементы «полевого справочника»: кривые Безье, штриховка, выноски, штампы. Без голых circle/rect.
const INKC = "#1A1817";
const NS = "non-scaling-stroke" as const;
export const C = { paper: "#E8DFC8", ink: INKC, red: "#EF4444", amber: "#F59E0B", green: "#3F7A4A", blue: "#3B5B76", sand: "#D4B483", olive: "#5C6B54", terra: "#A85A48", graphite: "#2B3036", white: "#F4EFE6" };
const rnd = (n: number) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const useUid = () => React.useId().replace(/[^a-zA-Z0-9]/g, "");

/** Штриховка внутри формы (clipPath по d). */
export const Hatch: React.FC<{ d: string; step?: number; angle?: number; o?: number; box?: [number, number, number, number] }> = ({ d, step = 9, angle = 35, o = 0.35, box = [-400, -400, 800, 800] }) => {
  const id = useUid();
  const [x, y, w, h] = box;
  const lines: string[] = [];
  for (let i = -h; i < w + h; i += step) lines.push(`M${x + i} ${y} l${-Math.tan((angle * Math.PI) / 180) * h} ${h}`);
  return (
    <g>
      <clipPath id={`h${id}`}><path d={d} /></clipPath>
      <path d={lines.join(" ")} clipPath={`url(#h${id})`} stroke={INKC} strokeWidth={1.4} opacity={o} vectorEffect={NS} />
    </g>
  );
};
/** Кегль, при котором подпись не вылезает за край кадра (поля 24 px): ширина ≈ 0.68 em на знак (Montserrat Bold, капс). */
const fit = (text: string, size: number, x: number, anchor: "start" | "middle" | "end") => {
  const avail = anchor === "end" ? x - 24 : anchor === "start" ? 1056 - x : 2 * Math.min(x - 24, 1056 - x);
  const w = text.length * size * 0.68;
  return w > avail ? Math.max(14, (size * avail) / w) : size;
};
/** Выноска: точка на объекте → излом → подпись. */
export const Callout: React.FC<{ x: number; y: number; tx: number; ty: number; text: string; color?: string; p?: number; size?: number; line?: string }> = ({ x, y, tx, ty, text, color = INKC, p = 1, size = 30, line = INKC }) => {
  const right = tx >= x;
  const L = Math.hypot(tx - x, ty - y) + 60;
  return (
    <g opacity={clamp(p * 3)}>
      <circle cx={x} cy={y} r={6} fill={color} stroke={line === INKC ? INKC : "#fff"} strokeWidth={2} />
      <path d={`M${x} ${y} L${tx} ${ty} L${tx + (right ? 60 : -60)} ${ty}`} fill="none" stroke={line} strokeWidth={line === INKC ? 2.5 : 3.5} strokeDasharray={L} strokeDashoffset={L * (1 - clamp(p))} />
      <text x={tx + (right ? 68 : -68)} y={ty + size * 0.35} textAnchor={right ? "start" : "end"} fontFamily={FONT} fontWeight={700} fontSize={fit(tr(text), size, tx + (right ? 68 : -68), right ? "start" : "end")} fill={color} opacity={clamp(p * 2 - 0.6)}>{tr(text)}</text>
    </g>
  );
};
export const Label: React.FC<{ x: number; y: number; text: string; size?: number; color?: string; anchor?: "start" | "middle" | "end"; o?: number }> = ({ x, y, text, size = 32, color = INKC, anchor = "middle", o = 1 }) => (
  <text x={x} y={y} textAnchor={anchor} fontFamily={FONT} fontWeight={700} fontSize={fit(tr(text), size, x, anchor)} fill={color} opacity={o} style={{ textTransform: "uppercase" }}>{tr(text)}</text>
);
export const XMark: React.FC<{ x: number; y: number; s?: number; k?: number }> = ({ x, y, s = 60, k = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${1.6 - 0.6 * clamp(k)}) rotate(-6)`} opacity={clamp(k * 3)}>
    <path d={`M${-s / 2} ${-s / 2} L${s / 2} ${s / 2} M${s / 2} ${-s / 2} L${-s / 2} ${s / 2}`} stroke={INKC} strokeWidth={s * 0.32} strokeLinecap="round" />
    <path d={`M${-s / 2} ${-s / 2} L${s / 2} ${s / 2} M${s / 2} ${-s / 2} L${-s / 2} ${s / 2}`} stroke={C.red} strokeWidth={s * 0.2} strokeLinecap="round" />
  </g>
);
export const VMark: React.FC<{ x: number; y: number; s?: number; k?: number }> = ({ x, y, s = 60, k = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${1.6 - 0.6 * clamp(k)})`} opacity={clamp(k * 3)}>
    <path d={`M${-s / 2} 0 L${-s / 6} ${s / 2.4} L${s / 2} ${-s / 2.2}`} fill="none" stroke={INKC} strokeWidth={s * 0.32} strokeLinecap="round" strokeLinejoin="round" />
    <path d={`M${-s / 2} 0 L${-s / 6} ${s / 2.4} L${s / 2} ${-s / 2.2}`} fill="none" stroke="#4d9a5a" strokeWidth={s * 0.2} strokeLinecap="round" strokeLinejoin="round" />
  </g>
);
/** Штамп: рамка + текст, падает с масштаба. */
export const Stamp: React.FC<{ x: number; y: number; text: string; ok?: boolean; k?: number; size?: number; rot?: number }> = ({ x, y, text, ok, k = 1, size = 44, rot = -7 }) => {
  const col = ok ? "#3F7A4A" : C.red;
  const w = text.length * (size * 0.8 + 2) + 130;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${1.7 - 0.7 * clamp(k)})`} opacity={clamp(k * 3)}>
      <rect x={-w / 2} y={-size * 0.95} width={w} height={size * 1.9} rx={10} fill="rgba(244,239,230,0.55)" stroke={col} strokeWidth={7} />
      <rect x={-w / 2 + 8} y={-size * 0.95 + 8} width={w - 16} height={size * 1.9 - 16} rx={6} fill="none" stroke={col} strokeWidth={2} />
      {ok ? <VMark x={-w / 2 + 50} y={0} s={size * 0.8} /> : <XMark x={-w / 2 + 50} y={0} s={size * 0.7} />}
      <text x={-w / 2 + 92} y={size * 0.36} fontFamily={FONT} fontWeight={700} fontSize={size} fill={col} letterSpacing={2}>{tr(text)}</text>
    </g>
  );
};
/** Масштабная линейка. */
export const Ruler: React.FC<{ x: number; y: number; len: number; label: string; vertical?: boolean }> = ({ x, y, len, label, vertical }) => (
  <g transform={`translate(${x} ${y}) ${vertical ? "rotate(90)" : ""}`}>
    <path d={`M0 0 L${len} 0`} stroke={INKC} strokeWidth={3} />
    {Array.from({ length: 11 }, (_, i) => <path key={i} d={`M${(len / 10) * i} 0 l0 ${i % 5 === 0 ? -16 : -8}`} stroke={INKC} strokeWidth={2.5} />)}
    <text x={len / 2} y={34} textAnchor="middle" fontFamily={FONT} fontWeight={700} fontSize={26} fill={INKC} transform={vertical ? `rotate(-90 ${len / 2} 24)` : undefined}>{tr(label)}</text>
  </g>
);
/** Проявление линии через strokeDashoffset. */
export const Draw: React.FC<{ d: string; p: number; w?: number; c?: string; len?: number; fill?: string }> = ({ d, p, w = 3.5, c = INKC, len = 1600, fill = "none" }) => (
  <path d={d} fill={fill} stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={len} strokeDashoffset={len * (1 - clamp(p))} />
);

// ---------- КРЫСА (бок, голова вправо) ----------
export const Rat: React.FC<{ s?: number; furP?: number; cutP?: number; tailWave?: number; noTail?: boolean }> = ({ s = 1, cutP = 0, tailWave = 0, noTail }) => {
  const BODY = "M-150 10 C-160 -50 -110 -92 -30 -96 C40 -98 92 -76 120 -48 C140 -60 168 -60 186 -42 C204 -30 222 -14 236 -4 C240 4 234 12 222 14 C200 20 176 22 150 20 C130 36 100 52 60 58 C0 66 -90 66 -130 48 C-148 40 -154 26 -150 10 Z";
  const tail = `M-148 24 C-210 ${40 + tailWave * 20} -260 ${80 - tailWave * 30} -300 ${150 + tailWave * 10} C-320 ${190} -330 220 -310 250`;
  return (
    <g transform={`scale(${s})`}>
      {!noTail && (
        <g>
          <path d={tail} fill="none" stroke={INKC} strokeWidth={17} strokeLinecap="round" />
          <path d={tail} fill="none" stroke="#C9A39C" strokeWidth={11} strokeLinecap="round" />
          <path d={tail} fill="none" stroke="#8E6C66" strokeWidth={11} strokeDasharray="2 9" />
        </g>
      )}
      {/* задняя и передняя лапы */}
      <path d="M-90 50 C-100 80 -96 96 -76 100 L-50 102 C-44 98 -46 92 -54 90 L-66 88 C-70 76 -66 64 -62 56 Z" fill="#6E675D" {...KS} />
      <path d="M-74 100 l-4 9 M-64 102 l-1 9 M-54 101 l2 8" stroke={INKC} strokeWidth={2.5} strokeLinecap="round" />
      <path d="M90 46 C88 70 92 84 104 90 L120 92 C124 88 122 84 116 82 L108 80 C106 70 108 58 110 50 Z" fill="#6E675D" {...KS} />
      <path d="M112 92 l1 8 M120 91 l3 7" stroke={INKC} strokeWidth={2.5} strokeLinecap="round" />
      <path d={BODY} fill="#7A7368" {...K} />
      <Hatch d={BODY} step={8} angle={-28} o={0.28} box={[-170, -110, 420, 190]} />
      <path d="M-120 40 C-60 58 20 58 80 44" fill="none" stroke="rgba(0,0,0,0.25)" strokeWidth={14} />
      {/* шерсть — короткие штрихи по контуру спины */}
      {Array.from({ length: 22 }, (_, i) => { const u = i / 21, x = -140 + u * 250, y = -88 + Math.pow(u - 0.45, 2) * 160; return <path key={i} d={`M${x} ${y} l${-6 - rnd(i) * 4} ${-4 - rnd(i + 2) * 3}`} stroke={INKC} strokeWidth={2} strokeLinecap="round" />; })}
      <path d="M120 -50 C116 -84 136 -100 156 -90 C168 -80 162 -58 148 -52 Z" fill="#C79A96" {...KS} />
      <path d="M128 -60 C130 -78 144 -86 152 -80" fill="none" stroke="#8E5E5A" strokeWidth={3} />
      <ellipse cx={186} cy={-24} rx={8} ry={6} fill="#111" />
      <circle cx={188} cy={-26} r={2} fill="#fff" />
      <ellipse cx={236} cy={4} rx={8} ry={6} fill="#C79A96" {...KS} />
      <path d="M226 10 l46 -10 M226 14 l48 4 M224 18 l40 16 M228 6 l40 -22" stroke={INKC} strokeWidth={1.5} />
      {cutP > 0 && (
        <g>
          <path d="M-130 -40 C-60 -70 60 -70 120 -40" fill="none" stroke={C.red} strokeWidth={5} strokeDasharray="14 10" opacity={clamp(cutP * 2)} />
          <path d="M-120 30 C-40 44 40 44 100 26" fill="none" stroke={C.red} strokeWidth={5} strokeDasharray="14 10" opacity={clamp(cutP * 2 - 0.5)} />
        </g>
      )}
    </g>
  );
};

// ---------- ГАДЮКА ----------
/** Голова гадюки сбоку (вправо): треугольная, щиток, вертикальный зрачок, пасть с трубчатыми зубами. */
export const ViperHead: React.FC<{ open?: number; s?: number }> = ({ open = 0, s = 1 }) => {
  const o = clamp(open);
  return (
    <g transform={`scale(${s})`}>
      {/* нижняя челюсть */}
      <g transform={`rotate(${o * 38} -20 10)`}>
        <path d="M-40 6 C0 10 50 12 86 16 C70 30 20 34 -30 26 Z" fill="#8A7A62" {...K} />
        {o > 0.2 && <path d="M-20 14 C20 18 50 18 76 18 C50 24 10 26 -20 22 Z" fill="#C98A86" />}
      </g>
      {/* верхняя челюсть + голова */}
      <g transform={`rotate(${-o * 14} -20 0)`}>
        <path d="M-60 -24 C-30 -46 30 -46 70 -26 C92 -16 98 0 90 8 C60 12 0 12 -40 8 C-56 4 -66 -10 -60 -24 Z" fill="#8F7F66" {...K} />
        <path d="M-30 -36 C0 -42 40 -40 62 -28 C40 -32 0 -34 -30 -30 Z" fill="#4A3F33" />
        <path d="M-50 -18 l18 -8 l18 8 l18 -8 l18 8 l18 -8" fill="none" stroke="#4A3F33" strokeWidth={4} />
        {o > 0.2 && <path d="M-40 8 C0 12 60 12 88 8 C60 2 0 2 -40 4 Z" fill="#C98A86" />}
        {o > 0.2 && (
          <g>
            <path d="M58 6 C62 20 64 32 60 40 C58 30 54 18 52 8 Z" fill="#F4EFE6" stroke={INKC} strokeWidth={2} />
            <path d="M74 6 C78 18 80 30 76 38 C74 28 70 18 68 8 Z" fill="#F4EFE6" stroke={INKC} strokeWidth={2} />
          </g>
        )}
        <ellipse cx={42} cy={-12} rx={11} ry={9} fill="#D9B44A" {...KS} />
        <ellipse cx={43} cy={-12} rx={2.4} ry={8} fill="#111" />
        <path d="M30 -22 C38 -26 50 -26 56 -20" fill="none" stroke={INKC} strokeWidth={3} />
        <path d="M80 -6 l6 2" stroke={INKC} strokeWidth={3} strokeLinecap="round" />
      </g>
    </g>
  );
};
/** Тело гадюки по кривой с ромбическим зигзагом. */
export const ViperBody: React.FC<{ d: string; w?: number }> = ({ d, w = 44 }) => (
  <g>
    <path d={d} fill="none" stroke={INKC} strokeWidth={w + 7} strokeLinecap="round" />
    <path d={d} fill="none" stroke="#8F7F66" strokeWidth={w} strokeLinecap="round" />
    <path d={d} fill="none" stroke="#3E342A" strokeWidth={w * 0.42} strokeDasharray="18 14" strokeLinecap="butt" />
    <path d={d} fill="none" stroke="#8F7F66" strokeWidth={w * 0.16} strokeDasharray="9 23" strokeDashoffset={-4} />
    <path d={d} fill="none" stroke="rgba(0,0,0,0.22)" strokeWidth={w * 0.3} transform="translate(0 10)" />
  </g>
);

// ---------- ЛИЧИНКА (жук-усач, С-образная) ----------
export const Grub: React.FC<{ s?: number; wiggle?: number; head?: boolean; cooked?: number }> = ({ s = 1, wiggle = 0, head = true, cooked = 0 }) => {
  const segs = 9;
  const col = cooked > 0 ? `rgb(${Math.round(239 - 60 * cooked)},${Math.round(230 - 110 * cooked)},${Math.round(207 - 150 * cooked)})` : "#EFE6CF";
  return (
    <g transform={`scale(${s})`}>
      {Array.from({ length: segs }, (_, i) => {
        const a = (-200 + i * (170 / segs) + wiggle * 6 * Math.sin(i)) * (Math.PI / 180);
        const r = 46;
        const x = Math.cos(a) * r, y = Math.sin(a) * r * 0.9;
        const sz = 18 - Math.abs(i - 4) * 1.2;
        return (
          <g key={i} transform={`translate(${x} ${y}) rotate(${(a * 180) / Math.PI + 90})`}>
            <ellipse cx={0} cy={0} rx={sz * 0.62} ry={sz} fill={col} {...KS} />
            <path d={`M${-sz * 0.4} ${-sz * 0.4} Q0 ${-sz * 0.6} ${sz * 0.4} ${-sz * 0.4}`} fill="none" stroke="rgba(120,100,70,0.6)" strokeWidth={1.4} />
            {i % 2 === 0 && <circle cx={sz * 0.3} cy={0} r={1.8} fill="#6B4E2E" />}
          </g>
        );
      })}
      {head && (() => {
        const a = (-200 - 8) * (Math.PI / 180), x = Math.cos(a) * 46, y = Math.sin(a) * 41;
        return (
          <g transform={`translate(${x} ${y})`}>
            <path d="M-14 -8 C-12 -18 10 -18 14 -8 C16 6 8 14 0 14 C-8 14 -16 6 -14 -8 Z" fill="#6B4A2A" {...KS} />
            <path d="M-6 12 l-4 8 M6 12 l4 8" stroke={INKC} strokeWidth={3} strokeLinecap="round" />
            <path d="M-8 -6 C-2 -10 4 -10 8 -6" fill="none" stroke="#B08A5A" strokeWidth={2} />
          </g>
        );
      })()}
    </g>
  );
};
export const Fly: React.FC<{ x: number; y: number; s?: number; t: number }> = ({ x, y, s = 1, t }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <ellipse cx={-6} cy={-8} rx={12} ry={6} fill="rgba(230,240,250,0.7)" stroke={INKC} strokeWidth={1.5} transform={`rotate(${-30 + 20 * Math.sin(t * 60)})`} />
    <ellipse cx={6} cy={-8} rx={12} ry={6} fill="rgba(230,240,250,0.7)" stroke={INKC} strokeWidth={1.5} transform={`rotate(${30 - 20 * Math.sin(t * 60)})`} />
    <ellipse cx={0} cy={2} rx={7} ry={11} fill="#1d2a22" stroke={INKC} strokeWidth={1.5} />
    <circle cx={0} cy={-9} r={5} fill="#7a1f1f" stroke={INKC} strokeWidth={1.5} />
  </g>
);
/** Испорченное мясо: мраморность, гнилые пятна, штриховка. */
export const RottenMeat: React.FC<{ s?: number }> = ({ s = 1 }) => {
  const M = "M-160 -40 C-170 -110 -60 -130 0 -110 C80 -140 170 -100 172 -20 C176 50 120 96 30 100 C-60 108 -150 80 -166 20 C-170 0 -166 -20 -160 -40 Z";
  return (
    <g transform={`scale(${s})`}>
      <path d={M} fill="#8A3F3A" {...K} />
      <Hatch d={M} step={10} angle={40} o={0.3} box={[-180, -150, 360, 260]} />
      <path d="M-110 -40 C-60 -70 0 -60 40 -80 M-80 10 C-20 -10 60 0 120 -30 M-60 60 C0 50 60 60 110 40" fill="none" stroke="#D9B3A6" strokeWidth={7} strokeLinecap="round" />
      <path d="M40 -90 C70 -100 110 -80 100 -50 C80 -40 50 -50 40 -90 Z M-130 30 C-110 10 -80 20 -86 50 C-100 60 -126 52 -130 30 Z" fill="#6E7A3E" {...KS} />
      <path d="M60 30 C80 20 110 30 104 54 C90 64 64 56 60 30 Z" fill="#59623A" {...KS} />
      <path d="M-160 -40 C-150 -20 -120 0 -60 10" fill="none" stroke="rgba(0,0,0,0.3)" strokeWidth={10} />
    </g>
  );
};
/** Срез почки: кора, пирамиды мозгового вещества, лоханка, мочеточник, артерия и вена. */
export const KidneySection: React.FC<{ p: number; dead?: number }> = ({ p, dead = 0 }) => {
  const OUT = "M-30 -200 C80 -236 190 -160 196 -20 C202 120 110 214 0 206 C-60 200 -96 160 -72 110 C-56 76 -96 52 -100 0 C-104 -52 -70 -60 -64 -100 C-60 -140 -80 -180 -30 -200 Z";
  const IN = "M-18 -170 C70 -196 160 -134 164 -18 C168 100 96 176 4 172 C-40 168 -66 140 -48 104 C-34 76 -70 50 -72 0 C-74 -44 -46 -54 -40 -90 C-36 -124 -56 -152 -18 -170 Z";
  const col = dead > 0 ? `rgb(${Math.round(168 - 80 * dead)},${Math.round(90 - 40 * dead)},${Math.round(72 - 20 * dead)})` : "#A85A48";
  return (
    <g>
      <path d={OUT} fill={col} {...KL} />
      <path d={IN} fill={dead > 0 ? "#6d3a33" : "#C27A62"} {...KS} />
      {[[-40, -120, -150], [20, -150, -100], [90, -120, -40], [120, -40, 10], [100, 60, 50], [40, 130, 100], [-20, 140, 140]].map(([x, y, r], i) => (
        <g key={i} transform={`translate(${x} ${y}) rotate(${r})`}>
          <path d="M-26 -10 L26 -10 L4 44 L-4 44 Z" fill={dead > 0 ? "#5a2c27" : "#8E4436"} stroke={INKC} strokeWidth={2} />
          <path d="M-14 -6 L0 38 M0 -8 L0 40 M14 -6 L0 38" stroke="rgba(26,24,23,0.45)" strokeWidth={1.4} />
        </g>
      ))}
      <path d="M-40 -30 C0 -50 30 -10 10 20 C-10 50 -40 40 -50 20 Z" fill="#E5C25B" opacity={0.85} stroke={INKC} strokeWidth={2.5} />
      <Draw d="M-50 20 C-90 60 -120 120 -130 260" p={p} w={16} c="#E3C04A" len={300} />
      <Draw d="M-60 -10 C-120 -20 -170 -40 -230 -40" p={p} w={18} c="#B83A3A" len={200} />
      <Draw d="M-60 4 C-120 10 -170 20 -230 30" p={p} w={18} c="#3B5B9E" len={200} />
      <Hatch d={OUT} step={11} angle={30} o={0.18} box={[-110, -240, 320, 460]} />
    </g>
  );
};
/** Клетка: оболочка, ядро, вода внутри (сморщивание). */
export const Cell: React.FC<{ k: number }> = ({ k }) => {
  const sx = 1 - 0.35 * k;
  const d = `M-60 0 C-60 ${-40 * sx - 6 * k} -30 -60 0 ${-58 * sx} C40 -58 60 ${-30 * sx} 60 0 C60 ${36 * sx} ${30 + 6 * k} 56 0 ${56 * sx} C-34 ${56 - 6 * k} -60 ${30 * sx} -60 0 Z`;
  return (
    <g transform={`scale(${sx})`}>
      <path d={d} fill="#8FB3CC" {...K} />
      <path d={`M-40 0 C-40 -26 -20 -40 0 -40 C26 -40 40 -20 40 0 C40 24 22 38 0 38 C-24 38 -40 24 -40 0 Z`} fill="rgba(255,255,255,0.18)" />
      <path d="M-4 -20 C10 -28 26 -16 22 -2 C18 12 0 14 -8 4 C-14 -4 -12 -14 -4 -20 Z" fill="#3B5B76" stroke={INKC} strokeWidth={2} />
      {k > 0.3 && <path d="M-50 -10 l10 4 M44 12 l-10 -2 M-20 44 l4 -10" stroke={INKC} strokeWidth={2} />}
    </g>
  );
};
export const Drop: React.FC<{ x: number; y: number; s?: number; c?: string; o?: number }> = ({ x, y, s = 1, c = "#6FA3D6", o = 1 }) => (
  <path d="M0 -14 C6 -4 11 2 11 7 C11 14 6 18 0 18 C-6 18 -11 14 -11 7 C-11 2 -6 -4 0 -14 Z" transform={`translate(${x} ${y}) scale(${s})`} fill={c} stroke={INKC} strokeWidth={2} opacity={o} />
);
/** Лабораторный термометр. */
export const Thermometer: React.FC<{ p: number; label: string }> = ({ p, label }) => (
  <g>
    <path d="M-18 -300 C-18 -322 18 -322 18 -300 L18 90 C34 100 42 116 42 132 C42 160 20 180 0 180 C-20 180 -42 160 -42 132 C-42 116 -34 100 -18 90 Z" fill={C.white} {...K} />
    <path d={`M-7 ${100 - 380 * clamp(p)} L7 ${100 - 380 * clamp(p)} L7 110 L-7 110 Z`} fill={C.red} />
    <circle cx={0} cy={132} r={28} fill={C.red} stroke={INKC} strokeWidth={2.5} />
    {Array.from({ length: 13 }, (_, i) => <path key={i} d={`M18 ${90 - i * 30} l${i % 2 ? 12 : 22} 0`} stroke={INKC} strokeWidth={2.5} />)}
    <path d="M18 -170 l40 0" stroke={C.red} strokeWidth={4} strokeDasharray="8 6" />
    <Label x={66} y={-160} text={label} size={40} color={C.red} anchor="start" />
  </g>
);
