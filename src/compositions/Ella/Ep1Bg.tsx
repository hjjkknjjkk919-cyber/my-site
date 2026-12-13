// Ella Elige · EP1 · fondos variados: cada línea de la locución elige su fondo por índice,
// así dos escenas seguidas nunca comparten el mismo decorado.
import React, { useContext } from "react";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";

const N: any = Lib;
const { C, W, H, Bedroom, Graphite, Dust, capsule, strand, crack, rnd } = N;

export const SceneIdx = React.createContext(0);

/* ───────── piezas ───────── */
const Bokeh = ({ t, n, box, seed = 1, op = 0.35 }: any) => (
  <>
    {Array.from({ length: n }, (_, i) => (
      <circle key={i} cx={box[0] + rnd(i * 3 + seed) * box[2]} cy={box[1] + rnd(i * 7 + seed) * box[3]} r={14 + rnd(i * 5 + seed) * 46}
        fill={i % 3 === 0 ? C.rose : i % 3 === 1 ? C.warmRim : C.coldRim} opacity={op * (0.5 + 0.5 * Math.sin(t * 0.6 + i))} filter="url(#soft6)" />
    ))}
  </>
);
const Rain = ({ t, box, n = 60, op = 0.22 }: any) => (
  <>
    {Array.from({ length: n }, (_, i) => {
      const sp = 300 + rnd(i) * 260;
      const y = box[1] + ((rnd(i * 9) * (box[3] + 100) + t * sp) % (box[3] + 100)) - 60;
      return <rect key={i} x={box[0] + rnd(i * 2) * box[2]} y={y} width="1.6" height={16 + rnd(i * 4) * 24} rx="0.8" fill={C.cream} opacity={op * (0.6 + rnd(i * 6) * 0.8)} />;
    })}
  </>
);
const City = ({ base, n = 30, seed = 0 }: any) => (
  <>
    {Array.from({ length: n }, (_, i) => {
      const bw = 34 + rnd(i * 5 + seed) * 70, bh = 30 + rnd(i * 9 + seed) * 120, bx = i * (W / n) - 20;
      return (
        <g key={i}>
          <rect x={bx} y={base - bh} width={bw} height={bh + 30} fill={i % 2 ? "#2A2337" : "#241E30"} />
          {Array.from({ length: 4 }, (_, k) => rnd(i * 13 + k + seed) > 0.55 && <rect key={k} x={bx + 8 + (k % 2) * 18} y={base - bh + 12 + Math.floor(k / 2) * 24} width="6" height="9" fill={C.warmRim} opacity="0.55" />)}
        </g>
      );
    })}
  </>
);
const Sky = ({ t, horizon = 720 }: any) => (
  <g>
    <defs>
      <linearGradient id="skyE" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor={C.ink} /><stop offset="0.45" stopColor={C.night} />
        <stop offset="0.7" stopColor={C.indigo} /><stop offset="0.84" stopColor="#6B4A5E" /><stop offset="0.93" stopColor={C.rose} />
      </linearGradient>
    </defs>
    <rect width={W} height={horizon + 20} fill="url(#skyE)" />
    {Array.from({ length: 90 }, (_, i) => {
      const y = rnd(i * 3 + 1) * horizon * 0.7;
      return <circle key={i} cx={rnd(i) * W} cy={y} r={0.6 + rnd(i * 7) * 1.8} fill={C.cream} opacity={(0.25 + 0.6 * rnd(i * 11)) * (1 - y / horizon) * (0.75 + 0.25 * Math.sin(t * 1.3 + i))} />;
    })}
    <ellipse cx={W * 0.62} cy={horizon} rx="700" ry="140" fill={C.terra} opacity="0.3" filter="url(#soft)" />
    <City base={horizon} seed={3} />
  </g>
);

/* ───────── fondos «atlas» (texto y datos) ───────── */
const Desk = ({ t }: any) => (
  <g>
    <rect width={W} height={H} fill="#1B1517" />
    {Array.from({ length: 9 }, (_, i) => <rect key={i} x="0" y={i * 104} width={W} height="100" fill={i % 2 ? "#211A1B" : "#1E1719"} />)}
    {Array.from({ length: 9 }, (_, i) => <rect key={"s" + i} x="0" y={i * 104 + 100} width={W} height="4" fill="#120E10" />)}
    <ellipse cx="1300" cy="200" rx="640" ry="460" fill="url(#amber)" opacity="0.55" />
    {/* cuaderno abierto */}
    <g transform="translate(200 690) rotate(-8)" opacity="0.85">
      <rect x="-170" y="-110" width="340" height="230" rx="8" fill="#2C2730" />
      <rect x="-160" y="-100" width="155" height="210" rx="4" fill="#3A3340" />
      <rect x="5" y="-100" width="155" height="210" rx="4" fill="#3E3744" />
      {Array.from({ length: 7 }, (_, i) => <rect key={i} x="20" y={-80 + i * 26} width={110 - (i % 3) * 22} height="3" fill={C.cream} opacity="0.18" />)}
    </g>
    {/* taza vista desde arriba */}
    <g transform={`translate(1400 720)`} opacity="0.9">
      <rect x="62" y="-14" width="44" height="28" rx="14" fill="#A85A4C" />
      <circle r="72" fill={C.terra} />
      <circle r="58" fill="#3A2220" />
      <circle r="58" fill="url(#amber)" opacity="0.25" />
      {[0, 1, 2].map((k) => <circle key={k} cx={-20 + k * 20} cy={-90 - ((t * 30 + k * 30) % 90)} r={14} fill={C.cream} opacity={0.08 * (1 - ((t * 30 + k * 30) % 90) / 90)} filter="url(#soft6)" />)}
    </g>
    {/* teléfono boca abajo y llaves */}
    <g transform="translate(1380 150) rotate(14)"><rect x="-70" y="-130" width="140" height="260" rx="22" fill="#121019" /><circle cx="-36" cy="-96" r="14" fill="#1E1B26" /></g>
    <g transform="translate(250 170) rotate(-20)" opacity="0.8">
      <circle r="26" fill={C.gold} opacity="0.55" /><circle r="14" fill="#1B1517" />
      <rect x="20" y="-8" width="80" height="16" rx="8" fill={C.gold} opacity="0.5" />
      <rect x="80" y="8" width="10" height="14" rx="3" fill={C.gold} opacity="0.5" />
    </g>
    <Dust t={t} n={14} box={[900, 0, 700, 500]} color={C.warmRim} op={0.4} seed={31} />
  </g>
);
const Field = ({ t, hue }: any) => {
  const base = hue === "wine" ? "#26161F" : "#231816";
  const blob = hue === "wine" ? C.rose : C.terra;
  return (
    <g>
      <rect width={W} height={H} fill={base} />
      {[0, 1, 2].map((i) => (
        <circle key={i} cx={300 + i * 520 + Math.sin(t * 0.3 + i * 2) * 80} cy={300 + (i % 2) * 300 + Math.cos(t * 0.25 + i) * 60} r={260 + i * 40} fill={blob} opacity="0.2" filter="url(#soft)" />
      ))}
      <rect width={W} height={H} fill="url(#grid)" opacity="0.05" />
      <g filter="url(#goldGlow)" opacity="0.7">
        <path d={crack([[1600, 610], [1520, 640], [1490, 700], [1420, 730], [1380, 820], [1330, 900]], 3)} fill={C.gold} />
        <path d={crack([[1490, 700], [1440, 690], [1400, 650]], 2)} fill={C.gold} />
      </g>
    </g>
  );
};
const RainGlass = ({ t }: any) => (
  <g>
    <rect width={W} height={H} fill="#141722" />
    <Bokeh t={t} n={26} box={[0, 380, W, 480]} seed={4} op={0.32} />
    <rect y="0" width={W} height="420" fill={C.ink} opacity="0.4" />
    <Rain t={t} box={[0, 0, W, H]} n={90} op={0.2} />
  </g>
);
const DuskAtlas = ({ t }: any) => (
  <g>
    <Sky t={t} horizon={760} />
    <rect y="760" width={W} height="140" fill="#14131B" />
    <rect width={W} height={H} fill={C.ink} opacity="0.25" />
  </g>
);

export const AtlBg = ({ t, lt }: any) => {
  const i = useContext(SceneIdx);
  switch (i % 5) {
    case 1: return <Desk t={t} />;
    case 2: return <DuskAtlas t={t} />;
    case 3: return <Field t={t} hue={i % 2 ? "wine" : "terra"} />;
    case 4: return <RainGlass t={t} />;
    default: return <Graphite t={t} lt={lt} />;
  }
};

/* ───────── fondos de interior (primeros planos) ───────── */
const Living = ({ t }: any) => (
  <g>
    <rect width={W} height={H} fill="#1A1722" />
    <ellipse cx="1430" cy="260" rx="520" ry="420" fill="url(#amber)" opacity="0.5" />
    {/* cuadros en la pared */}
    <rect x="180" y="150" width="200" height="250" rx="4" fill="#262238" />
    <rect x="196" y="166" width="168" height="218" fill="#2F2A44" />
    <rect x="410" y="210" width="150" height="120" rx="4" fill="#262238" />
    <rect x="424" y="224" width="122" height="92" fill="#3A2C3C" />
    {/* lámpara de pie */}
    <rect x="1426" y="300" width="8" height="460" fill="#0F0E14" />
    <path d="M1370,210 L1490,210 L1460,300 L1400,300 Z" fill={C.warmRim} opacity="0.85" />
    <ellipse cx="1430" cy="770" rx="80" ry="12" fill="#0F0E14" />
    {/* sofá */}
    <path d="M0,640 C200,610 900,610 1100,640 L1120,900 L0,900 Z" fill="#221C2A" />
    <path d="M0,700 C300,680 800,680 1100,700 L1100,900 L0,900 Z" fill="#1A1521" />
    <Dust t={t} n={10} box={[1200, 150, 400, 400]} color={C.warmRim} op={0.45} seed={17} />
  </g>
);
const Kitchen = ({ t }: any) => (
  <g>
    <rect width={W} height={H} fill="#16181F" />
    <rect width={W} height="560" fill="url(#grid)" opacity="0.07" />
    {[0, 1, 2, 3].map((i) => <rect key={i} x={80 + i * 230} y="60" width="210" height="190" rx="6" fill="#1F2230" />)}
    {/* lámpara colgante + cono */}
    <rect x="1236" y="0" width="4" height="200" fill="#0E0F15" />
    <path d="M1190,200 L1286,200 L1262,250 L1214,250 Z" fill="#2A2533" />
    <path d="M1214,250 L1262,250 L1460,760 L1020,760 Z" fill="url(#beam)" opacity="0.55" style={{ mixBlendMode: "screen" }} />
    <ellipse cx="1238" cy="250" rx="30" ry="8" fill={C.warmRim} opacity="0.9" />
    {/* encimera */}
    <rect x="0" y="740" width={W} height="26" fill="#2A2533" />
    <rect x="0" y="766" width={W} height="134" fill="#13131A" />
    <g transform="translate(1320 690)"><rect width="70" height="50" rx="8" fill="#2A2F45" /><rect x="66" y="10" width="20" height="26" rx="8" fill="#2A2F45" /></g>
    <g transform="translate(200 640)"><rect width="30" height="100" rx="8" fill="#24382F" opacity="0.8" /><rect x="40" y="30" width="26" height="70" rx="6" fill="#3A2C3C" /></g>
  </g>
);
const RainRoom = ({ t }: any) => (
  <g>
    <rect width={W} height={H} fill={C.ink} />
    <rect width={W} height={H} fill={C.night} opacity="0.5" />
    <clipPath id="rrClip"><rect x="80" y="70" width="560" height="560" /></clipPath>
    <rect x="80" y="70" width="560" height="560" fill="#1E2030" />
    <g clipPath="url(#rrClip)">
      <Bokeh t={t} n={16} box={[80, 300, 560, 330]} seed={9} op={0.4} />
      <Rain t={t} box={[80, 70, 560, 560]} n={50} op={0.25} />
    </g>
    <rect x="352" y="70" width="14" height="560" fill={C.ink} />
    <rect x="80" y="344" width="560" height="12" fill={C.ink} />
    <path d="M640,90 L1100,300 L1100,820 L640,620 Z" fill="url(#beamCold)" />
    <rect x="1220" y="300" width="260" height="10" rx="5" fill={C.indigo} />
    <path d="M1250,300 C1250,250 1300,230 1320,240 L1320,300 Z" fill="#232740" />
    <path d="M0,780 L1600,760 L1600,900 L0,900 Z" fill="#161520" />
  </g>
);

export const RoomBg = ({ t }: any) => {
  const i = useContext(SceneIdx);
  switch (i % 4) {
    case 1: return <Living t={t} />;
    case 2: return <Kitchen t={t} />;
    case 3: return <RainRoom t={t} />;
    default: return <Bedroom t={t} />;
  }
};

/* ───────── escena: pareja de espaldas en la azotea (manos unidas) ───────── */
function SitBack({ x, kind, armIn, armOut }: any) {
  const her = kind === "f";
  const shW = her ? 96 : 122;
  const top = her ? "#7E5262" : "#2E3550", topSh = her ? "#644052" : "#232940";
  const headY = her ? 690 : 672, headR = her ? [60, 70] : [64, 74];
  const leg = her ? "#2A2F45" : "#1E2233";
  return (
    <g>
      {[-34, 34].map((dx, i) => (
        <g key={i}>
          <path d={capsule(x + dx, 1050, x + dx * 1.1, 1186, 22, 18)} fill={leg} />
          <ellipse cx={x + dx * 1.1} cy={1196} rx="26" ry="14" fill="#14131B" />
        </g>
      ))}
      <path d={`M${x - shW},${800} C${x - shW - 14},${880} ${x - shW + 4},${960} ${x - shW + 24},${1012} L${x + shW - 24},${1012} C${x + shW - 4},${960} ${x + shW + 14},${880} ${x + shW},${800} C${x + shW - 30},${766} ${x - shW + 30},${766} ${x - shW},${800} Z`} fill={top} />
      <path d={`M${x - 10},${790} C${x - 18},${870} ${x - 8},${940} ${x - 18},${1010} L${x + 4},${1010} C${x + 8},${940} ${x},${870} ${x + 4},${790} Z`} fill={topSh} opacity="0.7" />
      {[armOut, armIn].map((a: any, i: number) => a && (
        <g key={i}>
          <path d={capsule(a[0][0], a[0][1], a[1][0], a[1][1], her ? 26 : 30, her ? 22 : 26)} fill={top} />
          <path d={capsule(a[1][0], a[1][1], a[2][0], a[2][1], her ? 22 : 26, her ? 17 : 20)} fill={top} />
          <ellipse cx={a[2][0]} cy={a[2][1] + 8} rx={her ? 17 : 20} ry={her ? 20 : 23} fill={her ? C.skinSh : "#8A5C55"} />
        </g>
      ))}
      <path d={`M${x - 24},${headY + 50} L${x - 26},${790} L${x + 26},${790} L${x + 24},${headY + 50} Z`} fill={her ? C.skinDk : "#5C3E3C"} />
      <ellipse cx={x} cy={headY} rx={headR[0]} ry={headR[1]} fill={C.hair} />
      {her ? (
        <g>
          <ellipse cx={x + 4} cy={headY - 72} rx="40" ry="34" fill={C.hair} />
          <path d={strand(x - 50, headY + 10, x - 62, headY + 96, x - 66, headY + 56, 5)} fill={C.hair} />
          <path d={strand(x - 20, headY - 30, x - 4, headY + 60, x - 20, headY + 20, 6)} fill={C.hairHi} opacity="0.6" />
        </g>
      ) : (
        <g>
          <ellipse cx={x - headR[0] + 2} cy={headY + 6} rx="11" ry="20" fill="#5C3E3C" />
          <ellipse cx={x + headR[0] - 2} cy={headY + 6} rx="11" ry="20" fill="#5C3E3C" />
          <path d={`M${x - 64},${headY + 20} C${x - 70},${headY - 70} ${x + 70},${headY - 70} ${x + 64},${headY + 20} C${x + 40},${headY + 60} ${x - 40},${headY + 60} ${x - 64},${headY + 20} Z`} fill="#1E171C" />
        </g>
      )}
    </g>
  );
}

export const Rooftop = ({ t, cx = 1060, glow = 1 }: any) => (
  <g>
    <defs>
      <filter id="rimTopE" x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
        <feOffset in="SourceAlpha" dx="0" dy="9" result="off" />
        <feComposite in="SourceAlpha" in2="off" operator="out" result="edge" />
        <feGaussianBlur in="edge" stdDeviation="2.6" result="eb" />
        <feFlood floodColor={C.warmRim} floodOpacity="0.85" />
        <feComposite in2="eb" operator="in" result="rim" />
        <feComposite in="rim" in2="SourceAlpha" operator="in" result="rimIn" />
        <feMerge><feMergeNode in="SourceGraphic" /><feMergeNode in="rimIn" /></feMerge>
      </filter>
    </defs>
    <Sky t={t} horizon={690} />
    <rect x="0" y="700" width={W} height="200" fill="#14131B" />
    <rect x="0" y="672" width={W} height="30" fill="#1F1D29" />
    <rect x="0" y="672" width={W} height="5" fill="#3A2F3C" />
    <g transform={`translate(${cx} 680) scale(0.72) translate(-1739 -1012)`}>
      <g filter="url(#rimTopE)">
        <SitBack x={1620} kind="f" armOut={[[1530, 800], [1512, 905], [1520, 998]]} armIn={[[1704, 800], [1726, 900], [1752, 975]]} />
        <SitBack x={1858} kind="m" armOut={[[1964, 790], [1984, 905], [1976, 998]]} armIn={[[1748, 790], [1730, 895], [1762, 972]]} />
      </g>
      <circle cx="1757" cy="982" r={14} fill={C.gold} opacity={0.6 + 0.3 * glow * Math.sin(t * 2.4)} filter="url(#goldGlow)" />
    </g>
    <Dust t={t} n={30} box={[600, 300, 900, 380]} color={C.warmRim} op={0.45} seed={21} />
  </g>
);

/* ventana + silueta: el mismo plano con encuadre distinto según la línea */
export const WinZoom = ({ children }: any) => {
  const i = useContext(SceneIdx);
  const v = i % 3;
  if (v === 1) return <g transform="translate(1180 470) scale(1.4) translate(-1180 -470)">{children}</g>;
  if (v === 2) return <g transform="translate(900 640) scale(1.22) translate(-900 -640)"><g>{children}</g><rect x="-400" y="-400" width="2400" height="1700" fill={C.rose} opacity="0.08" /></g>;
  return <>{children}</>;
};

/* ═════════ kit de escenas (referencia para próximos episodios) ═════════ */
export { Desk };
export const SalsaShoes = () => <Shoes />;

/* perfil opaco con cerebro «en escáner»: sustituye al busto de cristal en los datos de neurociencia */
export const ProfileHead = ({ t, x = 800, y = 470, s = 1, spot = [40, -110], spotColor = C.gold, spotP = 1, scan = 1 }: any) => {
  const head = "M-90,260 C-170,180 -200,40 -180,-60 C-160,-180 -60,-240 40,-230 C140,-220 190,-140 196,-60 C200,-20 236,36 244,58 C247,70 228,75 212,77 C219,92 222,104 214,112 C220,122 218,134 208,141 C206,162 194,182 168,190 C140,196 112,192 98,202 L92,290 C160,320 262,352 300,420 L300,480 L-330,480 L-330,420 C-290,340 -170,310 -90,260 Z";
  const pulse = 0.6 + 0.4 * Math.sin(t * 2.4);
  const sweep = ((t * 0.35) % 1);
  return (
    <g transform={`translate(${x} ${y}) scale(${s}) translate(0 ${Math.sin(t * 1.5) * 3})`}>
      <defs><clipPath id="phClip"><path d={head} /></clipPath></defs>
      <g filter="url(#rimCold)"><path d={head} fill="#262A40" /></g>
      <g clipPath="url(#phClip)">
        {/* cabello: casquete + moño */}
        <path d="M176,-120 C150,-220 40,-250 -60,-226 C-170,-196 -214,-60 -190,60 C-178,130 -140,190 -110,236 C-120,150 -130,60 -110,-30 C-80,-120 40,-150 176,-120 Z" fill={C.hair} />
        {/* cerebro translúcido sobre el cabello (modo escáner) */}
        <g opacity={0.9 * scan}>
          <ellipse cx="10" cy="-100" rx="160" ry="112" fill="#3A3552" opacity="0.85" />
          {[[-80, -150, 70, 34], [10, -170, 80, 30], [90, -140, 60, 32], [-100, -80, 60, 36], [0, -95, 70, 34], [95, -80, 50, 30], [-40, -30, 80, 26], [60, -30, 60, 22]].map(([cx, cy, rx, ry], i) => (
            <ellipse key={i} cx={cx} cy={cy} rx={rx} ry={ry} fill={i % 2 ? "#4A4366" : "#433C5E"} transform={`rotate(${(i % 3 - 1) * 12} ${cx} ${cy})`} />
          ))}
          <ellipse cx="-110" cy="10" rx="56" ry="34" fill="#352F4A" />
          <circle cx={spot[0]} cy={spot[1]} r={46 + 10 * pulse} fill={spotColor} opacity={0.4 * spotP * pulse} filter="url(#soft)" />
          <circle cx={spot[0]} cy={spot[1]} r={13} fill={spotColor} opacity={spotP} filter="url(#goldGlow)" />
        </g>
        {/* barrido del escáner */}
        <rect x={-340 + sweep * 680} y="-260" width="6" height="760" fill={C.coldRim} opacity={0.35 * scan} filter="url(#soft6)" />
        {/* oreja, ojo, mejilla */}
        <ellipse cx="-16" cy="30" rx="24" ry="38" fill="#1E2134" />
        <g><clipPath id="phEye"><ellipse cx="150" cy="-8" rx="15" ry="7" /></clipPath>
          <g clipPath="url(#phEye)"><rect x="132" y="-16" width="36" height="16" fill={C.cream} opacity="0.75" /><circle cx="158" cy="-8" r="6" fill="#120F18" /></g></g>
        <ellipse cx="150" cy="40" rx="30" ry="16" fill={C.rose} opacity="0.18" />
        {/* jersey */}
        <path d="M-330,400 C-260,330 -150,300 -80,290 L100,300 C180,320 270,350 300,420 L300,480 L-330,480 Z" fill={C.knit} />
        <path d="M-80,290 C-40,320 60,326 100,300 L96,320 C50,346 -40,342 -84,312 Z" fill={C.knitSh} />
      </g>
    </g>
  );
};

/* mariposas que se vuelven chispas (nervios) */
export const Butterflies = ({ t, m = 0, n = 9, box = [520, 180, 640, 520] }: any) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const u = t * (0.25 + rnd(i) * 0.2) + i;
      const x = box[0] + box[2] * (0.5 + 0.45 * Math.sin(u * 1.3 + i));
      const y = box[1] + box[3] * (0.5 + 0.42 * Math.sin(u * 0.9 + i * 2));
      const flap = 0.25 + 0.75 * Math.abs(Math.sin(t * 11 + i * 1.7));
      const col = m > 0.5 ? C.gold : i % 2 ? C.rose : C.terra;
      const sz = 0.8 + rnd(i * 3) * 0.6;
      return (
        <g key={i} transform={`translate(${x} ${y}) rotate(${Math.sin(u * 2) * 25}) scale(${sz})`}>
          <g opacity={1 - m}>
            <g transform={`scale(${flap} 1)`}>
              <ellipse cx="-17" cy="-8" rx="17" ry="13" fill={col} opacity="0.9" />
              <ellipse cx="17" cy="-8" rx="17" ry="13" fill={col} opacity="0.9" />
              <ellipse cx="-12" cy="10" rx="11" ry="9" fill={col} opacity="0.75" />
              <ellipse cx="12" cy="10" rx="11" ry="9" fill={col} opacity="0.75" />
            </g>
            <path d={capsule(0, -14, 0, 16, 3, 2.4)} fill={C.ink} />
          </g>
          <g opacity={m} filter="url(#goldGlow)">
            <path d={crack([[-26, -14], [-8, -2], [-14, 10], [8, 2], [4, 18], [26, 10]], 2.4 + 1.2 * Math.abs(Math.sin(t * 17 + i)))} fill={C.gold} />
          </g>
        </g>
      );
    })}
  </g>
);

/* objetos de «tu vida de antes» vistos desde arriba */
const Shoes = () => (
  <g>
    {[-1, 1].map((k) => (
      <g key={k} transform={`translate(${k * 46} ${k * 8}) rotate(${k * 8})`}>
        <path d="M0,-128 C26,-124 34,-96 32,-70 L36,40 C38,82 -38,82 -36,40 L-32,-70 C-34,-96 -26,-124 0,-128 Z" fill={C.terra} />
        <path d="M0,-96 C16,-94 22,-76 21,-60 L23,34 C23,58 -23,58 -23,34 L-21,-60 C-22,-76 -16,-94 0,-96 Z" fill="#7E3A33" />
        <ellipse cx="0" cy="40" rx="18" ry="14" fill="#9A4A40" />
        <path d="M-24,-70 L24,-60 L24,-50 L-24,-60 Z" fill={C.gold} opacity="0.8" />
        <path d="M-26,-10 L26,0 L26,10 L-26,0 Z" fill={C.gold} opacity="0.8" />
        <ellipse cx="0" cy="74" rx="12" ry="8" fill="#5A2A24" />
      </g>
    ))}
  </g>
);
const Sketch = () => (
  <g transform="rotate(-6)">
    <rect x="-110" y="-80" width="220" height="160" rx="6" fill="#E8E0D6" />
    <path d="M-80,40 C-60,-30 -20,-50 10,-10 C40,-40 70,-20 80,30 Z" fill={C.rose} opacity="0.6" />
    <circle cx="50" cy="-40" r="16" fill={C.gold} opacity="0.7" />
    <rect x="80" y="40" width="120" height="10" rx="5" fill={C.gold} transform="rotate(-30 80 40)" />
  </g>
);
const Polaroid = () => (
  <g transform="rotate(7)">
    <rect x="-90" y="-100" width="180" height="210" rx="4" fill="#F1EBE3" />
    <rect x="-76" y="-86" width="152" height="148" fill="#3A3048" />
    <circle cx="-26" cy="-26" r="22" fill={C.hair} /><path d="M-62,62 C-60,20 10,20 10,62 Z" fill={C.rose} />
    <circle cx="30" cy="-22" r="22" fill="#3E2C38" /><path d="M-6,62 C-4,24 66,24 66,62 Z" fill={C.terra} />
    <ellipse cx="20" cy="-70" rx="50" ry="20" fill={C.warmRim} opacity="0.3" />
  </g>
);
const Calendar = () => (
  <g transform="rotate(-4)">
    <rect x="-100" y="-90" width="200" height="190" rx="12" fill="#2C2F45" />
    <rect x="-100" y="-90" width="200" height="44" rx="12" fill={C.rose} />
    {Array.from({ length: 12 }, (_, i) => <rect key={i} x={-84 + (i % 4) * 44} y={-30 + Math.floor(i / 4) * 40} width="32" height="28" rx="6" fill={i === 6 ? C.gold : "#3A3E5A"} />)}
    <text x="0" y="-60" textAnchor="middle" fontFamily="Inter" fontSize="18" fill={C.ink}>DOM</text>
  </g>
);
const THINGS = [Shoes, Polaroid, Sketch, Calendar];
// fade[i]: 0 = presente y cálido, 1 = apagado; glow[i]: vuelve con luz dorada
export const Things = ({ t, fade = [0, 0, 0, 0], glow = [0, 0, 0, 0], y = 560 }: any) => (
  <g>
    <defs><filter id="ashes"><feColorMatrix type="saturate" values="0.05" /></filter></defs>
    {THINGS.map((Th, i) => {
      const x = 280 + i * 350, f = fade[i], g = glow[i];
      return (
        <g key={i} transform={`translate(${x} ${y + Math.sin(t * 0.8 + i) * 4})`}>
          <ellipse cx="0" cy="20" rx="150" ry="150" fill={C.gold} opacity={0.25 * g} filter="url(#soft)" />
          <g opacity={1 - 0.75 * f}><Th /></g>
          <g opacity={f * 0.8} filter="url(#ashes)"><g opacity="0.5"><Th /></g></g>
          {f > 0.05 && <rect x="-160" y="-140" width="320" height="280" fill="#1B1517" opacity={0.5 * f} />}
        </g>
      );
    })}
  </g>
);

/* teléfono sobre la mesa, pantalla encendida con chat (vista cenital) */
export const PhoneHero = ({ t, x = 1050, y = 470, rot = -8, msgs = [], typing = false, s = 1 }: any) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <ellipse cx="0" cy="0" rx="330" ry="420" fill={C.coldRim} opacity="0.12" filter="url(#soft)" />
    <rect x="-190" y="-380" width="380" height="760" rx="52" fill="#0E0D14" />
    <rect x="-176" y="-366" width="352" height="732" rx="42" fill="#191C2C" />
    <rect x="-50" y="-352" width="100" height="22" rx="11" fill="#0E0D14" />
    <rect x="-176" y="-300" width="352" height="64" fill="#22263A" />
    <circle cx="-130" cy="-268" r="20" fill={C.indigo} />
    <text x="-98" y="-262" fontFamily="Inter" fontSize="22" fill={C.cream}>{msgs.title || "Chat"}</text>
    {(msgs.list || []).map((m: any, i: number) => {
      const w = Math.min(280, 30 + m.text.length * 11.5);
      const bx = m.me ? 160 - w : -160, by = -200 + i * 84;
      return (
        <g key={i} opacity={m.p ?? 1}>
          <rect x={bx} y={by} width={w} height="58" rx="22" fill={m.me ? C.rose : "#2E3350"} />
          <text x={bx + 18} y={by + 37} fontFamily="Inter" fontSize="21" fill={m.me ? C.ink : C.cream}>{m.text}</text>
        </g>
      );
    })}
    {typing && (
      <g transform={`translate(70 ${-200 + (msgs.list || []).length * 84})`}>
        <rect x="0" y="0" width="90" height="52" rx="22" fill={C.rose} />
        {[0, 1, 2].map((k) => <circle key={k} cx={24 + k * 21} cy={26 - 5 * Math.max(0, Math.sin(t * 7 - k))} r="6" fill={C.ink} opacity="0.8" />)}
      </g>
    )}
    <rect x="-176" y="160" width="352" height="206" fill="#14172A" />
    {Array.from({ length: 30 }, (_, i) => <rect key={i} x={-162 + (i % 10) * 33} y={178 + Math.floor(i / 10) * 52} width="28" height="42" rx="6" fill="#262A40" opacity={Math.sin(t * 9 + i * 1.3) > 0.85 ? 1 : 0.6} />)}
  </g>
);
