// Marca «Ella Elige» en estilo Nocturnal Editorial & Kintsugi: miniatura EP1, avatar, banner.
// brand.html#thumb (1280×720) · #avatar (800×800) · #banner (2560×1440)
import React from "react";
import { createRoot } from "react-dom/client";
import { C, SERIF, SANS, Defs, Closeup, Dust, crack, capsule, strand, rnd } from "../../src/nocturnal/lib.jsx";

const T = 3.1; // instante congelado de las animaciones idle (ojos abiertos)
const glass = {
  background: "rgba(255,255,255,0.07)", backdropFilter: "blur(12px)", WebkitBackdropFilter: "blur(12px)",
  border: "1px solid rgba(255,255,255,0.14)", borderRadius: 22, color: C.cream, fontFamily: SANS,
};
const Grain = ({ w, h }) => (
  <svg width={w} height={h} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.07 }}>
    <filter id="gr"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter>
    <rect width="100%" height="100%" filter="url(#gr)" />
  </svg>
);
const Vignette = () => <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 55% 45%, transparent 50%, rgba(5,6,10,.6) 100%)" }} />;

/* ───────── MINIATURA EP1 ───────── */
function Thumb() {
  const w = 1280, h = 720;
  return (
    <div style={{ position: "relative", width: w, height: h, overflow: "hidden", background: C.ink }}>
      <svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <Defs />
        <defs>
          <linearGradient id="tbg" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#14151F" /><stop offset="0.55" stopColor={C.night} /><stop offset="1" stopColor="#262B44" />
          </linearGradient>
        </defs>
        <rect width={w} height={h} fill="url(#tbg)" />
        {/* dos luces que compiten: ámbar (ventana) y frío (teléfono) */}
        <ellipse cx="1220" cy="120" rx="420" ry="320" fill="url(#amber)" opacity="0.55" />
        <path d="M1280,0 L1280,260 L880,720 L620,720 Z" fill="url(#beam)" opacity="0.5" style={{ mixBlendMode: "screen" }} />
        <g transform="translate(70 -110)">
          <Closeup t={T} glow={1.15} tear={1} look={[-7, 7]} />
        </g>
        {/* grieta dorada en el hombro */}
        <g filter="url(#goldGlow)">
          <path d={crack([[1010, 600], [985, 628], [998, 660], [960, 700], [952, 740]], 5)} fill={C.gold} />
          <path d={crack([[985, 628], [950, 632], [925, 655]], 3)} fill={C.gold} />
        </g>
        <Dust t={T} n={40} box={[600, 0, 680, 720]} color={C.warmRim} op={0.55} seed={4} />
      </svg>
      <Vignette />
      {/* chips de vidrio */}
      <div style={{ ...glass, position: "absolute", left: 590, top: 470, padding: "14px 20px", fontSize: 26, transform: "rotate(-3deg)" }}>
        <span style={{ opacity: 0.55, fontSize: 16, letterSpacing: ".1em", display: "block" }}>ÉL</span>Visto 23:40
      </div>
      <div style={{ ...glass, position: "absolute", left: 470, top: 590, padding: "14px 20px", fontSize: 26, background: "rgba(201,130,142,0.22)", border: "1px solid rgba(243,179,76,0.35)", transform: "rotate(2deg)" }}>
        <span style={{ opacity: 0.6, fontSize: 16, letterSpacing: ".1em", display: "block" }}>TÚ</span>¿Llegaste bien?
      </div>
      {/* titular */}
      <div style={{ position: "absolute", left: 56, top: 70, width: 620, fontFamily: SERIF, color: C.cream, lineHeight: 0.98, letterSpacing: "-0.02em" }}>
        <div style={{ fontSize: 118 }}>¿Te elige</div>
        <div style={{ fontSize: 118 }}>o te <span style={{ color: C.gold, fontStyle: "italic", textShadow: `0 0 28px ${C.gold}99` }}>confunde?</span></div>
        <div style={{ marginTop: 26, display: "inline-block", fontFamily: SANS, fontSize: 30, letterSpacing: ".04em", padding: "10px 18px", borderRadius: 12, background: C.terra, color: C.ink, fontWeight: 500 }}>5 señales · la 4 duele</div>
      </div>
      <Grain w={w} h={h} />
    </div>
  );
}

/* ───────── AVATAR ───────── */
function Avatar() {
  const s = 800;
  return (
    <div style={{ position: "relative", width: s, height: s, overflow: "hidden", background: C.ink }}>
      <svg viewBox={`0 0 ${s} ${s}`} width={s} height={s} style={{ position: "absolute", inset: 0 }}>
        <Defs />
        <defs>
          <radialGradient id="abg" cx="78%" cy="20%" r="90%">
            <stop offset="0" stopColor="#5A3A3E" /><stop offset="0.45" stopColor={C.night} /><stop offset="1" stopColor={C.ink} />
          </radialGradient>
        </defs>
        <rect width={s} height={s} fill="url(#abg)" />
        <ellipse cx="660" cy="150" rx="320" ry="260" fill="url(#amber)" opacity="0.7" />
        <g transform={`translate(${400 - 830 * 0.92} ${405 - 453 * 0.92}) scale(0.92)`}>
          <Closeup t={T} glow={0.35} rim="rimWarm" look={[4, -1]} />
        </g>
        <g filter="url(#goldGlow)">
          <path d={crack([[520, 700], [490, 726], [500, 756], [462, 800]], 5)} fill={C.gold} />
        </g>
        <Dust t={T} n={26} box={[380, 40, 420, 500]} color={C.warmRim} op={0.6} seed={8} />
      </svg>
      <Vignette />
      <Grain w={s} h={s} />
    </div>
  );
}

/* ───────── BANNER: pareja de espaldas, tomados de la mano, en la azotea ───────── */
// figura sentada de espaldas (sin contornos); piernas: espinillas cuelgan bajo la cornisa
function SitBack({ x, kind, armIn, armOut }) {
  const her = kind === "f";
  const shW = her ? 96 : 122;
  const top = her ? "#7E5262" : "#2E3550", topSh = her ? "#644052" : "#232940";
  const headY = her ? 690 : 672, headR = her ? [60, 70] : [64, 74];
  const leg = her ? "#2A2F45" : "#1E2233";
  return (
    <g>
      {/* piernas: espinillas y pies bajo la cornisa (rodillas detrás del borde) */}
      {[-34, 34].map((dx, i) => (
        <g key={i}>
          <path d={capsule(x + dx, 1050, x + dx * 1.1, 1186, 22, 18)} fill={leg} />
          <ellipse cx={x + dx * 1.1} cy={1196} rx="26" ry="14" fill="#14131B" />
        </g>
      ))}
      {/* torso */}
      <path d={`M${x - shW},${800} C${x - shW - 14},${880} ${x - shW + 4},${960} ${x - shW + 24},${1012} L${x + shW - 24},${1012} C${x + shW - 4},${960} ${x + shW + 14},${880} ${x + shW},${800} C${x + shW - 30},${766} ${x - shW + 30},${766} ${x - shW},${800} Z`} fill={top} />
      <path d={`M${x - 10},${790} C${x - 18},${870} ${x - 8},${940} ${x - 18},${1010} L${x + 4},${1010} C${x + 8},${940} ${x},${870} ${x + 4},${790} Z`} fill={topSh} opacity="0.7" />
      {/* brazos: hombro → codo → mano (codos hacia delante) */}
      {[armOut, armIn].map((a, i) => a && (
        <g key={i}>
          <path d={capsule(a[0][0], a[0][1], a[1][0], a[1][1], her ? 26 : 30, her ? 22 : 26)} fill={top} />
          <path d={capsule(a[1][0], a[1][1], a[2][0], a[2][1], her ? 22 : 26, her ? 17 : 20)} fill={top} />
          <ellipse cx={a[2][0]} cy={a[2][1] + 8} rx={her ? 17 : 20} ry={her ? 20 : 23} fill={her ? C.skinSh : "#8A5C55"} />
        </g>
      ))}
      {/* cuello y cabeza de espaldas */}
      <path d={`M${x - 24},${headY + 50} L${x - 26},${790} L${x + 26},${790} L${x + 24},${headY + 50} Z`} fill={her ? C.skinDk : "#5C3E3C"} />
      <ellipse cx={x} cy={headY} rx={headR[0]} ry={headR[1]} fill={C.hair} />
      {her ? (
        <g>
          <ellipse cx={x + 4} cy={headY - 72} rx="40" ry="34" fill={C.hair} />
          <path d={strand(x - 50, headY + 10, x - 62, headY + 96, x - 66, headY + 56, 5)} fill={C.hair} />
          <path d={strand(x + 18, headY - 96, x + 48, headY - 124, x + 40, headY - 112, 3)} fill={C.hair} />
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

function Banner() {
  const w = 2560, h = 1440;
  const stars = Array.from({ length: 160 }, (_, i) => [rnd(i) * w, rnd(i * 3 + 1) * 820, 0.6 + rnd(i * 7) * 2.2, 0.25 + rnd(i * 11) * 0.7]);
  return (
    <div style={{ position: "relative", width: w, height: h, overflow: "hidden", background: C.ink }}>
      <svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <Defs />
        <defs>
          <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={C.ink} /><stop offset="0.38" stopColor={C.night} />
            <stop offset="0.56" stopColor={C.indigo} /><stop offset="0.66" stopColor="#6B4A5E" />
            <stop offset="0.71" stopColor={C.rose} /><stop offset="0.745" stopColor={C.terra} />
          </linearGradient>
          <filter id="rimTop" x="-20%" y="-20%" width="140%" height="140%" colorInterpolationFilters="sRGB">
            <feOffset in="SourceAlpha" dx="0" dy="9" result="off" />
            <feComposite in="SourceAlpha" in2="off" operator="out" result="edge" />
            <feGaussianBlur in="edge" stdDeviation="2.6" result="eb" />
            <feFlood floodColor={C.warmRim} floodOpacity="0.85" />
            <feComposite in2="eb" operator="in" result="rim" />
            <feComposite in="rim" in2="SourceAlpha" operator="in" result="rimIn" />
            <feMerge><feMergeNode in="SourceGraphic" /><feMergeNode in="rimIn" /></feMerge>
          </filter>
        </defs>
        <rect width={w} height={h} fill="url(#sky)" />
        {stars.map(([x, y, r, o], i) => <circle key={i} cx={x} cy={y} r={r} fill={C.cream} opacity={o * (1 - y / 900)} />)}
        <ellipse cx="1760" cy="1060" rx="900" ry="220" fill={C.terra} opacity="0.35" filter="url(#soft)" />
        <ellipse cx="1760" cy="1040" rx="420" ry="120" fill={C.gold} opacity="0.25" filter="url(#soft)" />
        {/* ciudad lejana con ventanas cálidas */}
        {Array.from({ length: 44 }, (_, i) => {
          const bw = 40 + rnd(i * 5) * 90, bh = 40 + rnd(i * 9) * 150, bx = i * 60 - 30;
          return (
            <g key={i}>
              <rect x={bx} y={1060 - bh} width={bw} height={bh + 40} fill={i % 2 ? "#2A2337" : "#241E30"} />
              {Array.from({ length: 4 }, (_, k) => rnd(i * 13 + k) > 0.55 && <rect key={k} x={bx + 10 + (k % 2) * 22} y={1060 - bh + 16 + Math.floor(k / 2) * 30} width="8" height="12" fill={C.warmRim} opacity="0.55" />)}
            </g>
          );
        })}
        {/* azotea: fachada + cornisa */}
        <rect x="0" y="1050" width={w} height="390" fill="#14131B" />
        <rect x="0" y="1012" width={w} height="40" fill="#1F1D29" />
        <rect x="0" y="1012" width={w} height="6" fill="#3A2F3C" />
        {/* pareja (escala para que entre en la zona segura) */}
        <g transform="translate(1760 920) scale(0.82) translate(-1735 -1012)">
          <g filter="url(#rimTop)">
            <SitBack x={1620} kind="f" armOut={[[1530, 800], [1512, 905], [1520, 998]]} armIn={[[1704, 800], [1726, 900], [1752, 975]]} />
            <SitBack x={1858} kind="m" armOut={[[1964, 790], [1984, 905], [1976, 998]]} armIn={[[1748, 790], [1730, 895], [1762, 972]]} />
          </g>
          {/* manos unidas: hilo de oro kintsugi */}
          <circle cx="1757" cy="982" r="14" fill={C.gold} opacity="0.85" filter="url(#goldGlow)" />
          <g filter="url(#goldGlow)" opacity="0.9">
            <path d={crack([[1640, 820], [1618, 852], [1628, 890], [1600, 930]], 3.5)} fill={C.gold} />
          </g>
        </g>
        <Dust t={T} n={60} box={[1300, 600, 900, 420]} color={C.warmRim} op={0.5} seed={21} />
      </svg>
      <Vignette />
      {/* nombre del canal dentro de la zona segura (507–2053 × 508–931) */}
      <div style={{ position: "absolute", left: 560, top: 560, color: C.cream }}>
        <div style={{ fontFamily: SERIF, fontSize: 176, lineHeight: 1, letterSpacing: "-0.02em" }}>
          Ella <span style={{ fontStyle: "italic", color: C.gold, textShadow: `0 0 40px ${C.gold}88` }}>Elige</span>
        </div>
        <div style={{ width: 120, height: 2, background: C.gold, margin: "34px 0 26px", opacity: 0.8 }} />
        <div style={{ fontFamily: SANS, fontSize: 40, opacity: 0.85, letterSpacing: ".01em" }}>Para las que se cansaron de adivinar.</div>
      </div>
      <Grain w={w} h={h} />
    </div>
  );
}

const which = (location.hash || "#thumb").slice(1);
createRoot(document.getElementById("root")).render(which === "banner" ? <Banner /> : which === "avatar" ? <Avatar /> : <Thumb />);
