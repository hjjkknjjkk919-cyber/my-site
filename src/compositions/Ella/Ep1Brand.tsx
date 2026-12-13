// Ella Elige · EP1 · miniatura (1280×720) y portada vertical (1080×1920) en estilo Nocturnal.
// Regla del portrait: ella es la figura que brilla, él queda gris; promesa concreta con número.
import React from "react";
import { AbsoluteFill } from "remotion";
// @ts-ignore: biblioteca JSX compartida con el prototipo
import * as Lib from "../../nocturnal/lib.jsx";
import "./Ep1HookNocturnal"; // carga de fuentes locales

const N: any = Lib;
const { C, SERIF, SANS, Defs, Closeup, ManBust, Dust, crack, glass } = N;
const T = 3.1;

const Grain = ({ w, h }: any) => (
  <svg width={w} height={h} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: 0.07 }}>
    <filter id="grB"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch" /><feColorMatrix type="saturate" values="0" /></filter>
    <rect width="100%" height="100%" filter="url(#grB)" />
  </svg>
);
const Vignette = () => <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 60% 45%, transparent 48%, rgba(5,6,10,.62) 100%)" }} />;
const GreyDefs = () => (
  <defs>
    <filter id="grey" colorInterpolationFilters="sRGB"><feColorMatrix type="saturate" values="0.15" /><feComponentTransfer><feFuncR type="linear" slope="0.62" /><feFuncG type="linear" slope="0.62" /><feFuncB type="linear" slope="0.7" /></feComponentTransfer></filter>
    <linearGradient id="bgB" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#14151F" /><stop offset="0.6" stopColor={C.night} /><stop offset="1" stopColor="#2A2238" /></linearGradient>
  </defs>
);

/* pareja: ella brilla (halo dorado + rim cálido), él gris; hilo dorado entre los dos */
const Pair = ({ her, him, thread }: any) => (
  <g>
    <g filter="url(#grey)" opacity="0.8"><ManBust t={T} x={him[0]} y={him[1]} s={him[2]} smile={0.35} look={[-7, 0]} rim="rimCold" /></g>
    <ellipse cx={her[0]} cy={her[1] - 30} rx={330 * her[2]} ry={360 * her[2]} fill={C.gold} opacity="0.2" filter="url(#soft)" />
    <ellipse cx={her[0]} cy={her[1] - 60} rx={200 * her[2]} ry={220 * her[2]} fill={C.warmRim} opacity="0.18" filter="url(#soft)" />
    <Closeup t={T} glow={0.2} rim="rimWarm" mood="soft" look={[8, -1]} pose={{ x: her[0], y: her[1], s: her[2] }} />
    <g filter="url(#goldGlow)"><path d={crack(thread, 3.2)} fill={C.gold} /></g>
  </g>
);

export const EllaEp1Thumb: React.FC = () => {
  const w = 1600, h = 900; // se dibuja en 1600×900 y se escala a 1280×720
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <div style={{ position: "absolute", width: w, height: h, transform: "scale(0.8)", transformOrigin: "0 0", overflow: "hidden" }}>
        <svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} style={{ position: "absolute", inset: 0 }}>
          <Defs /><GreyDefs />
          <rect width={w} height={h} fill="url(#bgB)" />
          <ellipse cx="1150" cy="200" rx="560" ry="420" fill="url(#amber)" opacity="0.6" />
          <Pair her={[1060, 560, 1.12]} him={[1440, 520, 0.82]} thread={[[1240, 830], [1300, 800], [1330, 840], [1390, 812], [1430, 850]]} />
          <Dust t={T} n={40} box={[760, 60, 800, 700]} color={C.warmRim} op={0.6} seed={4} />
        </svg>
        <Vignette />
        <div style={{ position: "absolute", left: 64, top: 70, width: 700, fontFamily: SERIF, color: C.cream, lineHeight: 0.98, letterSpacing: "-0.02em" }}>
          <div style={{ fontSize: 140 }}>¿Te elige</div>
          <div style={{ fontSize: 140 }}>o te <span style={{ color: C.gold, fontStyle: "italic", textShadow: `0 0 34px ${C.gold}aa` }}>confunde?</span></div>
          <div style={{ marginTop: 34, display: "inline-block", fontFamily: SANS, fontSize: 40, fontWeight: 600, letterSpacing: ".02em", padding: "12px 22px", borderRadius: 14, background: C.terra, color: C.ink }}>5 señales · la 4 duele</div>
        </div>
        <div style={{ ...glass, position: "absolute", left: 1380, top: 140, padding: "14px 22px", fontSize: 34, transform: "rotate(4deg)", opacity: 0.9 }}>
          <span style={{ opacity: 0.55, fontSize: 18, letterSpacing: ".1em", display: "block" }}>ÉL · 23:40</span>ok
        </div>
      </div>
      <Grain w={1280} h={720} />
    </AbsoluteFill>
  );
};

export const EllaEp1Cover: React.FC = () => {
  const w = 1080, h = 1920;
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} style={{ position: "absolute", inset: 0 }}>
        <Defs /><GreyDefs />
        <rect width={w} height={h} fill="url(#bgB)" />
        <ellipse cx="760" cy="760" rx="620" ry="560" fill="url(#amber)" opacity="0.55" />
        <Pair her={[470, 1180, 1.28]} him={[900, 1180, 0.9]} thread={[[640, 1400], [720, 1370], [760, 1410], [830, 1380], [880, 1420]]} />
        <Dust t={T} n={50} box={[100, 500, 900, 1000]} color={C.warmRim} op={0.6} seed={6} />
        <rect y="1640" width={w} height="280" fill={C.ink} opacity="0.55" />
      </svg>
      <Vignette />
      <div style={{ position: "absolute", left: 70, top: 170, width: 940, fontFamily: SERIF, color: C.cream, lineHeight: 0.98, letterSpacing: "-0.02em" }}>
        <div style={{ fontSize: 150 }}>¿Te elige</div>
        <div style={{ fontSize: 150 }}>o te <span style={{ color: C.gold, fontStyle: "italic", textShadow: `0 0 34px ${C.gold}aa` }}>confunde?</span></div>
      </div>
      <div style={{ ...glass, position: "absolute", left: 660, top: 700, padding: "16px 24px", fontSize: 38, transform: "rotate(4deg)" }}>
        <span style={{ opacity: 0.55, fontSize: 20, letterSpacing: ".1em", display: "block" }}>ÉL · 23:40</span>ok
      </div>
      <div style={{ ...glass, position: "absolute", left: 90, top: 680, width: 470, padding: "16px 24px", fontSize: 30, lineHeight: 1.3, transform: "rotate(-3deg)", background: "rgba(201,130,142,0.22)", border: "1px solid rgba(243,179,76,0.35)" }}>
        <span style={{ opacity: 0.6, fontSize: 20, letterSpacing: ".1em", display: "block" }}>TÚ · 23:41</span>Perdón, no quise ser intensa
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1690, textAlign: "center" }}>
        <div style={{ display: "inline-block", fontFamily: SANS, fontSize: 52, fontWeight: 600, padding: "16px 30px", borderRadius: 18, background: C.terra, color: C.ink }}>5 señales · la 4 duele</div>
        <div style={{ marginTop: 22, fontFamily: SERIF, fontStyle: "italic", fontSize: 40, color: "rgba(244,239,234,0.8)" }}>Ella Elige</div>
      </div>
      <Grain w={w} h={h} />
    </AbsoluteFill>
  );
};
