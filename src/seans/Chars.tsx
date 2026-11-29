import React from "react";
import { random } from "remotion";
import { DimaFace } from "../train/GostOld";

/**
 * «Сеанс в восемь» — 2D-герои поверх 3D. Риг по железным правилам:
 * кости — вложенные <g> с осью ровно в суставе, нахлёст 6px, round caps; локоть 0..115° только вперёд/вверх;
 * глаза в clipPath; предмет в руке между ладонью (back) и пальцами (front); ноги всегда целые.
 * Система координат фигуры: стопы (0,0), рост ~1060 (вверх — минус).
 */
export const LINE = "#3b2b26";
const OL = 7;
const SKIN = "#e2bfa3";
const SKIN_SH = "#c49a80";

export type Who = "sasha" | "kuz" | "rustem" | "bugor";
export type HandShape = "open" | "grip" | "point" | "pocket";
export type Item = "broom" | "vcr" | "suitcase" | null;
export type Pose = {
  lean?: number; // наклон корпуса, °
  head?: number; // поворот головы, °
  lSh?: number; lEl?: number; lDir?: 1 | -1; lHand?: number; lShape?: HandShape;
  rSh?: number; rEl?: number; rDir?: 1 | -1; rHand?: number; rShape?: HandShape;
  lHip?: number; lKn?: number; rHip?: number; rKn?: number;
  bob?: number;
};
type Outfit = { top: string; topSh: string; pants: string; pantsSh: string; shoe: string; stripe?: string; sleeve: string };
const OUT: Record<Who, Outfit> = {
  sasha: { top: "#3b4d63", topSh: "#2a384a", pants: "#3b4d63", pantsSh: "#2a384a", shoe: "#2b2b2e", stripe: "#e9e4d6", sleeve: "#3b4d63" },
  kuz: { top: "#4b5045", topSh: "#383c33", pants: "#36383a", pantsSh: "#27292b", shoe: "#2a2622", sleeve: "#4b5045" },
  rustem: { top: "#6b4e3a", topSh: "#523a2a", pants: "#3e3a36", pantsSh: "#2d2a27", shoe: "#2a2622", sleeve: "#6b4e3a" },
  bugor: { top: "#2e2725", topSh: "#1f1a19", pants: "#3a3d44", pantsSh: "#2a2c31", shoe: "#1d1d1f", sleeve: "#2e2725" },
};
const clampE = (e = 0) => Math.max(0, Math.min(115, e));

/** Сегмент конечности: обводка + заливка, круглые концы, старт с нахлёстом 6px. */
const Seg = ({ len, w, c }: { len: number; w: number; c: string }) => (
  <>
    <line x1={0} y1={-6} x2={0} y2={len} stroke={LINE} strokeWidth={w + OL * 2} strokeLinecap="round" />
    <line x1={0} y1={-6} x2={0} y2={len} stroke={c} strokeWidth={w} strokeLinecap="round" />
  </>
);

// ── Кисть: палм (back) / пальцы (front) ───────────────────────────
const Palm = () => <ellipse cx={0} cy={26} rx={24} ry={28} fill={SKIN} stroke={LINE} strokeWidth={5} />;
const cap = (x: number, y: number, a: number, len: number, w: number) => {
  // капсула пальца, растёт из костяшки (x,y) под углом a (° от оси кисти)
  const r = (a * Math.PI) / 180, dx = Math.sin(r), dy = Math.cos(r), nx = dy * w / 2, ny = -dx * w / 2;
  const ex = x - dx * len * -1, ey = y + dy * len;
  return `M${x + nx} ${y + ny} L${ex + nx} ${ey + ny} A${w / 2} ${w / 2} 0 0 1 ${ex - nx} ${ey - ny} L${x - nx} ${y - ny} Z`;
};
const Fingers = ({ shape, side }: { shape: HandShape; side: number }) => {
  if (shape === "pocket") return null;
  // костяшки по нижнему краю ладони, основания спрятаны под ладонью (нахлёст 6px)
  const ks = [-15, -5, 5, 15];
  let d = "";
  if (shape === "open") ks.forEach((x, i) => (d += cap(x, 44, -18 + i * 12, 34 - Math.abs(i - 1.5) * 4, 9)));
  if (shape === "grip") ks.forEach((x, i) => (d += cap(x * 1.15, 40, 0, 20, 10)));
  if (shape === "point") ks.forEach((x, i) => (d += cap(x * 1.1, 42, i === 0 ? -6 : 0, i === 0 ? 44 : 14, 9)));
  // большой палец — сбоку ладони
  const tx = side * -22;
  d += cap(tx, 18, side * -38, shape === "grip" ? 22 : 26, 10);
  return <path d={d} fill={SKIN} stroke={LINE} strokeWidth={4} strokeLinejoin="round" />;
};

// ── Предметы ─────────────────────────────────────────────────────
const Broom = () => (
  <g>
    <line x1={0} y1={-330} x2={0} y2={420} stroke={LINE} strokeWidth={22} strokeLinecap="round" />
    <line x1={0} y1={-330} x2={0} y2={420} stroke="#8a6a4a" strokeWidth={13} strokeLinecap="round" />
    <path d="M-10 400 L-80 600 L80 600 L10 400 Z" fill="#a3884f" stroke={LINE} strokeWidth={6} strokeLinejoin="round" />
    {[-55, -30, -5, 20, 45].map((x) => (
      <line key={x} x1={x * 0.25} y1={420} x2={x * 1.3} y2={598} stroke="#7d6538" strokeWidth={4} />
    ))}
    <line x1={-28} y1={450} x2={28} y2={450} stroke="#5a4030" strokeWidth={8} />
  </g>
);
export const Vcr = () => (
  <g>
    <rect x={-170} y={-48} width={340} height={96} rx={8} fill="#2d2d30" stroke={LINE} strokeWidth={6} />
    <rect x={-150} y={-30} width={170} height={22} rx={3} fill="#151517" />
    <rect x={40} y={-30} width={92} height={30} rx={3} fill="#3e5244" />
    <text x={86} y={-9} fontSize={20} fill="#9fe3a8" textAnchor="middle" fontFamily="monospace">19:40</text>
    {[0, 1, 2, 3].map((i) => (
      <rect key={i} x={-140 + i * 34} y={14} width={24} height={12} rx={2} fill="#8f8f88" />
    ))}
    <text x={-150} y={44} fontSize={15} fill="#bdbdb5" fontFamily="sans-serif">ЭЛЕКТРОНИКА ВМ-12</text>
  </g>
);
const Suitcase = () => (
  <g>
    <path d="M-30 0 Q-30 -26 0 -26 Q30 -26 30 0" fill="none" stroke={LINE} strokeWidth={10} />
    <rect x={-120} y={0} width={240} height={170} rx={14} fill="#7a5a3a" stroke={LINE} strokeWidth={6} />
    <line x1={-120} y1={40} x2={120} y2={40} stroke="#5d4229" strokeWidth={6} />
    <rect x={-90} y={30} width={22} height={18} fill="#b8a46a" />
    <rect x={68} y={30} width={22} height={18} fill="#b8a46a" />
  </g>
);
const ItemG = ({ item, counter }: { item: Item; counter: number }) => {
  if (!item) return null;
  // предмет держится поперёк ладони; counter — компенсация поворота цепочки, чтобы предмет стоял ровно
  if (item === "broom") return <g transform={`translate(0 34) rotate(${counter + 8})`}><Broom /></g>;
  if (item === "vcr") return <g transform={`translate(0 30) rotate(${counter})`}><g transform="translate(-150 0)"><Vcr /></g></g>;
  return <g transform={`translate(0 40) rotate(${counter})`}><Suitcase /></g>;
};

// ── Рука: проход back (рукав+ладонь+предмет) и front (пальцы) ─────
const Arm = ({ side, sh = 0, el = 0, dir = 1, hand = 0, shape = "open", item = null, layer, sleeve, stripe, paint = 0, lean = 0 }: {
  side: -1 | 1; sh?: number; el?: number; dir?: 1 | -1; hand?: number; shape?: HandShape; item?: Item; layer: "back" | "front"; sleeve: string; stripe?: string; paint?: number; lean?: number;
}) => {
  const rs = -side * sh, re = side * dir * clampE(el), rh = hand;
  const counter = -(rs + re + rh + lean);
  const back = layer === "back";
  return (
    <g transform={`translate(${side * 108} -300) rotate(${rs})`}>
      {back && <Seg len={170} w={58} c={sleeve} />}
      {back && stripe && <line x1={side * 14} y1={0} x2={side * 14} y2={168} stroke={stripe} strokeWidth={7} />}
      <g transform={`translate(0 170) rotate(${re})`}>
        {back && <Seg len={150} w={50} c={sleeve} />}
        {back && stripe && <line x1={side * 12} y1={-4} x2={side * 12} y2={146} stroke={stripe} strokeWidth={7} />}
        {back && paint > 0 && (
          <g fill="#a3342b" opacity={0.95}>
            <path d="M-22 40 C-6 30 14 44 20 60 C10 74 -14 70 -22 58 Z" />
            <path d="M-12 90 C2 84 16 92 18 104 C6 112 -10 108 -12 98 Z" />
            <circle cx={14} cy={20} r={6} />
          </g>
        )}
        {back && <rect x={-29} y={128} width={58} height={22} rx={8} fill={paint ? "#a3342b" : sleeve} stroke={LINE} strokeWidth={5} />}
        <g transform={`translate(0 152) rotate(${rh})`}>
          {back && shape !== "pocket" && <Palm />}
          {back && paint > 0 && shape !== "pocket" && (
            <g fill="#a3342b">
              <circle cx={-8} cy={18} r={7} />
              <circle cx={10} cy={32} r={5} />
              <circle cx={-2} cy={40} r={4} />
            </g>
          )}
          {back && <ItemG item={item} counter={counter} />}
          {!back && <Fingers shape={shape} side={side} />}
        </g>
      </g>
    </g>
  );
};

// ── Нога ─────────────────────────────────────────────────────────
const Leg = ({ side, hip = 0, kn = 0, o, stripe }: { side: -1 | 1; hip?: number; kn?: number; o: Outfit; stripe?: string }) => (
  <g transform={`translate(${side * 52} -400) rotate(${hip})`}>
    <Seg len={205} w={78} c={side < 0 ? o.pants : o.pantsSh} />
    {stripe && <line x1={side * -30} y1={0} x2={side * -30} y2={205} stroke={stripe} strokeWidth={8} />}
    {/* колено сгибается только назад (голень от бедра под углом 0..40°) */}
    <g transform={`translate(0 205) rotate(${-Math.max(0, Math.min(40, kn)) * 0.6})`}>
      <Seg len={175} w={68} c={side < 0 ? o.pants : o.pantsSh} />
      {stripe && <line x1={side * -26} y1={-4} x2={side * -26} y2={170} stroke={stripe} strokeWidth={8} />}
      <g transform="translate(0 182)">
        <path d={`M${-34} -14 Q-36 18 ${side * 10} 20 L${side * 62 + (side > 0 ? 0 : 0)} 20 Q${side * 70} 0 ${side * 40} -16 Z`} fill={o.shoe} stroke={LINE} strokeWidth={6} strokeLinejoin="round" />
      </g>
    </g>
  </g>
);

// ── Лица ─────────────────────────────────────────────────────────
type FaceP = { t: number; mouth?: number; look?: [number, number]; eyes?: number; fear?: number };
const Eye = ({ id, cx, cy, open, look, iris }: { id: string; cx: number; cy: number; open: number; look: [number, number]; iris: string }) => {
  const rx = 62, ry = 46;
  const up = cy - ry + (1 - open) * ry * 1.7;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <ellipse cx={cx} cy={cy} rx={rx} ry={ry} />
        </clipPath>
      </defs>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="#f7f1ea" />
      <g clipPath={`url(#${id})`}>
        <circle cx={cx + look[0] * 22} cy={cy + look[1] * 12} r={30} fill={iris} stroke={LINE} strokeWidth={4} />
        <circle cx={cx + look[0] * 22} cy={cy + look[1] * 12} r={15} fill="#141010" />
        <circle cx={cx + look[0] * 22 - 10} cy={cy + look[1] * 12 - 10} r={7} fill="#fff" />
        {/* прямое веко -_- : кожа сверху внутри клипа */}
        <rect x={cx - rx - 4} y={cy - ry - 60} width={rx * 2 + 8} height={up - (cy - ry - 60)} fill={SKIN} />
        <line x1={cx - rx} y1={up} x2={cx + rx} y2={up} stroke={LINE} strokeWidth={7} strokeLinecap="round" />
      </g>
      <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="none" stroke={LINE} strokeWidth={6} />
    </g>
  );
};
const Mouth = ({ y, open, w = 70 }: { y: number; open: number; w?: number }) =>
  open > 0.15 ? (
    <path d={`M${-w} ${y} Q0 ${y + 18 + open * 46} ${w} ${y} Q0 ${y + 6} ${-w} ${y} Z`} fill="#5a2a26" stroke={LINE} strokeWidth={6} strokeLinejoin="round" />
  ) : (
    <path d={`M${-w} ${y} Q0 ${y + 6} ${w} ${y}`} fill="none" stroke={LINE} strokeWidth={7} strokeLinecap="round" />
  );

/** Голова в координатах «большого лица»: центр (0,0), ширина ~620. */
const GenericHead = ({ who, p, uid, back }: { who: Who; p: FaceP; uid: string; back?: boolean }) => {
  const hair = who === "kuz" ? "#8d8a84" : who === "rustem" ? "#2f2420" : "#3a2e28";
  const look = p.look ?? [0, 0];
  const eo = p.eyes ?? (who === "bugor" ? 0.55 : who === "kuz" ? 0.7 : 0.85);
  if (back)
    return (
      <g>
        <ellipse cx={-322} cy={10} rx={40} ry={66} fill={SKIN} stroke={LINE} strokeWidth={OL} />
        <ellipse cx={322} cy={10} rx={40} ry={66} fill={SKIN} stroke={LINE} strokeWidth={OL} />
        <path d="M0 -380 C230 -380 330 -240 330 -40 C330 160 250 300 0 320 C-250 300 -330 160 -330 -40 C-330 -240 -230 -380 0 -380 Z" fill={hair} stroke={LINE} strokeWidth={OL} />
        <path d="M-200 250 C-100 300 100 300 200 250" stroke="#6e6a64" strokeWidth={10} fill="none" />
      </g>
    );
  return (
    <g>
      <ellipse cx={-318} cy={20} rx={42} ry={70} fill={SKIN} stroke={LINE} strokeWidth={OL} />
      <ellipse cx={318} cy={20} rx={42} ry={70} fill={SKIN} stroke={LINE} strokeWidth={OL} />
      <path d={who === "bugor" ? "M0 -360 C250 -360 330 -220 330 -20 C330 200 260 320 120 350 C60 362 -60 362 -120 350 C-260 320 -330 200 -330 -20 C-330 -220 -250 -360 0 -360 Z" : "M0 -380 C220 -380 320 -240 320 -40 C320 160 250 270 160 315 C100 345 -100 345 -160 315 C-250 270 -320 160 -320 -40 C-320 -240 -220 -380 0 -380 Z"} fill={SKIN} stroke={LINE} strokeWidth={OL} />
      <path d="M230 -260 C310 -140 320 60 260 210 C220 270 180 300 150 315 C230 210 260 40 230 -260 Z" fill={SKIN_SH} opacity={0.55} />
      {who === "kuz" &&
        Array.from({ length: 70 }, (_, i) => {
          const x = -220 + random(`ks${i}`) * 440;
          const y = 160 + random(`ky${i}`) * 140 - Math.abs(x) * 0.12;
          return <circle key={i} cx={x} cy={y} r={3.4} fill="#8a7d72" opacity={0.6} />;
        })}
      {/* волосы */}
      {who === "kuz" && <path d="M-325 -60 C-330 -300 -200 -400 0 -400 C200 -400 330 -300 325 -60 C300 -170 250 -230 180 -250 C80 -220 -60 -260 -160 -240 C-240 -210 -300 -150 -325 -60 Z" fill={hair} stroke={LINE} strokeWidth={OL} />}
      {who === "rustem" && <path d="M-322 -80 C-330 -320 -190 -410 0 -410 C190 -410 330 -320 322 -80 C290 -200 200 -270 60 -280 C-40 -250 -180 -260 -260 -200 C-290 -160 -310 -120 -322 -80 Z" fill={hair} stroke={LINE} strokeWidth={OL} />}
      {who === "bugor" && <path d="M-325 -90 C-320 -310 -180 -380 0 -380 C180 -380 320 -310 325 -90 C280 -230 160 -290 0 -290 C-160 -290 -280 -230 -325 -90 Z" fill={hair} stroke={LINE} strokeWidth={OL} />}
      <Eye id={`${uid}L`} cx={-130} cy={-30} open={eo} look={look} iris={who === "kuz" ? "#6d8a96" : "#5d4a3a"} />
      <Eye id={`${uid}R`} cx={130} cy={-30} open={eo} look={look} iris={who === "kuz" ? "#6d8a96" : "#5d4a3a"} />
      {/* брови */}
      <path d="M-215 -110 C-160 -135 -100 -138 -50 -120" stroke={hair === "#8d8a84" ? "#6e6a64" : hair} strokeWidth={who === "bugor" ? 34 : 24} strokeLinecap="round" fill="none" />
      <path d="M215 -110 C160 -135 100 -138 50 -120" stroke={hair === "#8d8a84" ? "#6e6a64" : hair} strokeWidth={who === "bugor" ? 34 : 24} strokeLinecap="round" fill="none" />
      {/* нос */}
      <path d="M-10 0 C-30 60 -40 100 -10 115 C10 120 30 112 40 100" stroke={LINE} strokeWidth={7} fill="none" strokeLinecap="round" />
      {who === "rustem" && <path d="M-110 165 C-60 140 -20 145 0 160 C20 145 60 140 110 165 C80 185 40 185 0 175 C-40 185 -80 185 -110 165 Z" fill={hair} stroke={LINE} strokeWidth={5} />}
      <Mouth y={who === "rustem" ? 205 : 195} open={p.mouth ?? 0} w={who === "bugor" ? 80 : 66} />
      {/* шрам Кузьмича на правой щеке */}
      {who === "kuz" && (
        <g>
          <path d="M150 40 L235 175" stroke="#b5615a" strokeWidth={14} strokeLinecap="round" />
          {[0.2, 0.45, 0.7].map((k) => (
            <line key={k} x1={150 + 85 * k - 18} y1={40 + 135 * k + 10} x2={150 + 85 * k + 18} y2={40 + 135 * k - 10} stroke="#b5615a" strokeWidth={6} strokeLinecap="round" />
          ))}
        </g>
      )}
      {who === "bugor" && <path d="M-250 150 C-180 260 -80 300 0 300 C80 300 180 260 250 150" stroke="#9a8070" strokeWidth={8} fill="none" opacity={0.5} />}
    </g>
  );
};

/** Голова Саши = лицо Димы (DimaFace) без его куртки + кепка-«аэродром». */
const SashaHead = ({ p, uid }: { p: FaceP; uid: string }) => (
  <g>
    <defs>
      <clipPath id={`${uid}hd`}>
        <rect x={150} y={380} width={780} height={870} />
      </clipPath>
    </defs>
    <g transform="translate(-540 -900)">
      <g clipPath={`url(#${uid}hd)`}>
        <DimaFace t={p.t} fear={p.fear ?? 0.1} eyes={p.eyes ?? 0.75} look={p.look ?? [0, 0]} mouth={(p.mouth ?? 0) > 0.15 ? "open" : "closed"} />
      </g>
      {/* кепка-«аэродром»: широкий плоский верх + короткий козырёк */}
      <path d="M150 640 C120 470 330 340 560 345 C800 350 980 450 940 620 C900 560 760 520 560 520 C360 520 220 560 150 640 Z" fill="#6b5d4f" stroke={LINE} strokeWidth={OL} strokeLinejoin="round" />
      <path d="M215 600 C320 548 450 530 560 530 C680 530 790 548 880 590 C780 620 680 640 560 642 C430 642 300 630 215 600 Z" fill="#4f4438" stroke={LINE} strokeWidth={OL} />
      <path d="M300 430 C420 400 560 395 700 420 M260 500 C420 460 640 455 860 500" stroke="#5a4e42" strokeWidth={6} fill="none" />
      <circle cx={560} cy={360} r={14} fill="#4f4438" stroke={LINE} strokeWidth={5} />
    </g>
  </g>
);

// ── Торс ─────────────────────────────────────────────────────────
const Torso = ({ who, o, back }: { who: Who; o: Outfit; back?: boolean }) => {
  const body = "M-118 -320 C-150 -260 -142 -120 -112 -10 L112 -10 C142 -120 150 -260 118 -320 C60 -350 -60 -350 -118 -320 Z";
  return (
    <g>
      <path d={body} fill={o.top} stroke={LINE} strokeWidth={OL} strokeLinejoin="round" />
      <path d="M60 -330 C120 -300 140 -160 112 -10 L70 -10 C92 -140 84 -260 60 -330 Z" fill={o.topSh} />
      {who === "sasha" && !back && (
        <g>
          <line x1={0} y1={-330} x2={0} y2={-12} stroke="#e9e4d6" strokeWidth={6} />
          <path d="M-40 -336 L0 -290 L40 -336" fill="none" stroke="#e9e4d6" strokeWidth={8} />
          <rect x={-114} y={-40} width={228} height={34} rx={8} fill={o.topSh} stroke={LINE} strokeWidth={5} />
        </g>
      )}
      {who === "kuz" && !back && (
        <g>
          {/* распахнутая телогрейка, под ней тельняшка */}
          <path d="M-46 -336 L46 -336 L40 -10 L-40 -10 Z" fill="#eef0ea" stroke={LINE} strokeWidth={5} />
          {[-300, -260, -220, -180, -140, -100, -60, -24].map((y) => (
            <line key={y} x1={-44} y1={y} x2={44} y2={y} stroke="#3c5a86" strokeWidth={13} />
          ))}
          <line x1={-48} y1={-336} x2={-44} y2={-10} stroke={LINE} strokeWidth={6} />
          <line x1={48} y1={-336} x2={44} y2={-10} stroke={LINE} strokeWidth={6} />
        </g>
      )}
      {who === "kuz" && [-270, -210, -150, -90, -40].map((y) => (
        <g key={y} stroke={o.topSh} strokeWidth={5}>
          <line x1={-130} y1={y} x2={back ? 130 : -52} y2={y} />
          {!back && <line x1={52} y1={y} x2={130} y2={y} />}
        </g>
      ))}
      {who === "bugor" && !back && (
        <g>
          <path d="M-20 -336 L-70 -200 L-20 -180 Z M20 -336 L70 -200 L20 -180 Z" fill="#3d3431" stroke={LINE} strokeWidth={5} />
          <line x1={0} y1={-330} x2={0} y2={-12} stroke="#5a4e48" strokeWidth={6} />
        </g>
      )}
      {who === "rustem" && !back && (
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
  h?: number; // рост в пикселях экрана
  flip?: boolean;
  pose?: Pose;
  mouth?: number;
  look?: [number, number];
  eyes?: number;
  fear?: number;
  lItem?: Item;
  rItem?: Item;
  back?: boolean;
  paint?: number;
  breathe?: boolean;
};

/** Полная фигура с риг-иерархией: hip → torso → neck → head; shoulder → forearm → hand; hip → knee → foot. */
export const Figure = ({ who, t, x, y, h = 900, flip, pose = {}, mouth = 0, look, eyes, fear, lItem = null, rItem = null, back, paint = 0, breathe = true }: FigureProps) => {
  const o = OUT[who];
  const s = h / 1060;
  const uid = `f${who}${Math.round(x)}${Math.round(y)}${back ? "b" : ""}`;
  const br = breathe ? Math.sin(t * 2.1) * 4 : 0;
  const bob = pose.bob ?? 0;
  const lean = pose.lean ?? 0;
  const stripe = who === "sasha" ? o.stripe : undefined;
  const arms = (layer: "back" | "front") => (
    <>
      <Arm side={-1} sh={pose.lSh} el={pose.lEl} dir={pose.lDir} hand={pose.lHand} shape={pose.lShape} item={lItem} layer={layer} sleeve={o.sleeve} stripe={stripe} lean={lean} />
      <Arm side={1} sh={pose.rSh} el={pose.rEl} dir={pose.rDir} hand={pose.rHand} shape={pose.rShape} item={rItem} layer={layer} sleeve={o.sleeve} stripe={stripe} paint={paint} lean={lean} />
    </>
  );
  return (
    <g transform={`translate(${x} ${y}) scale(${flip ? -s : s} ${s})`}>
      <ellipse cx={0} cy={8} rx={170} ry={24} fill="#000" opacity={0.18} />
      <Leg side={-1} hip={pose.lHip} kn={pose.lKn} o={o} stripe={stripe} />
      <Leg side={1} hip={pose.rHip} kn={pose.rKn} o={o} stripe={stripe} />
      {/* таз → корпус */}
      <g transform={`translate(0 ${-400 + bob}) rotate(${lean})`}>
        <path d="M-122 -30 L122 -30 L118 30 L-118 30 Z" fill={o.pants} stroke={LINE} strokeWidth={OL} strokeLinejoin="round" />
        <g transform={`translate(0 ${br * 0.3})`}>
          {arms("back")}
          <Torso who={who} o={o} back={back} />
          {/* карманы поверх кистей (руки в карманах) */}
          {pose.lShape === "pocket" && <path d="M-150 -100 L-60 -100 L-66 -40 L-144 -40 Z" fill={o.topSh} stroke={LINE} strokeWidth={5} />}
          {pose.rShape === "pocket" && <path d="M150 -100 L60 -100 L66 -40 L144 -40 Z" fill={o.topSh} stroke={LINE} strokeWidth={5} />}
          {/* шея → голова */}
          <g transform={`translate(0 -330) rotate(${pose.head ?? 0})`}>
            <Seg len={-40} w={64} c={SKIN_SH} />
            {who === "sasha" && !back && <path d="M-60 -10 C-40 20 40 20 60 -10" fill="#e9e4d6" stroke={LINE} strokeWidth={5} />}
            {who === "kuz" && <path d="M-130 -20 C-110 30 110 30 130 -20 L110 10 C60 34 -60 34 -110 10 Z" fill={o.topSh} stroke={LINE} strokeWidth={5} />}
            <g transform="translate(0 -150) scale(0.38)">
              {who === "sasha" && !back ? <SashaHead p={{ t, mouth, look, eyes, fear }} uid={uid} /> : <GenericHead who={back && who === "sasha" ? "bugor" : who} p={{ t, mouth, look, eyes, fear }} uid={uid} back={back} />}
              {who === "sasha" && back && (
                <g>
                  <path d="M-390 -150 C-400 -330 -200 -430 0 -432 C220 -430 410 -340 390 -150 C300 -200 160 -220 0 -220 C-160 -220 -300 -200 -390 -150 Z" fill="#6b5d4f" stroke={LINE} strokeWidth={OL} />
                  <path d="M-260 -330 C-120 -370 120 -370 260 -330" stroke="#5a4e42" strokeWidth={6} fill="none" />
                </g>
              )}
            </g>
          </g>
          {arms("front")}
        </g>
      </g>
    </g>
  );
};

/** Силуэт младшего/старшего на сборе (тёмный, без лица, ноги целые). */
export const Shade = ({ x, y, h, t, seed, cap = false }: { x: number; y: number; h: number; t: number; seed: number; cap?: boolean }) => {
  const s = h / 1000, sw = Math.sin(t * 1.3 + seed) * 2;
  const c = "#1d2027";
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} opacity={0.92}>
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

/** Врезка: ладонь в кармане сжимает ключ (сэндвич: ладонь → ключ → пальцы). */
export const KeyInset = ({ k }: { k: number }) => (
  <g transform={`translate(0 0) scale(${0.9 + k * 0.1})`}>
    <circle r={210} fill="#2a384a" stroke="#e9e4d6" strokeWidth={10} />
    <defs>
      <clipPath id="keyin">
        <circle r={205} />
      </clipPath>
    </defs>
    <g clipPath="url(#keyin)">
      <rect x={-260} y={60} width={520} height={200} fill="#3b4d63" />
      <line x1={-260} y1={60} x2={260} y2={60} stroke={LINE} strokeWidth={8} />
      <g transform="translate(0 -30) scale(3.2) rotate(-90)">
        <Palm />
        <g transform="translate(0 26) rotate(90)">
          <circle cx={-40} cy={0} r={14} fill="none" stroke="#c9a85c" strokeWidth={6} />
          <rect x={-28} y={-3} width={56} height={7} fill="#c9a85c" stroke={LINE} strokeWidth={1.5} />
          <path d="M18 4 v8 h6 v-5 h6 v7 h6 v-10" fill="none" stroke="#c9a85c" strokeWidth={4} />
        </g>
        <Fingers shape="grip" side={1} />
      </g>
    </g>
  </g>
);
