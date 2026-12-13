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
  const w = 1600, h = 900; // conflicto: ella dolida y cálida, él frío con el celular; grieta dorada entre los dos
  const split = "M760,0 L900,0 L820,300 L880,520 L790,900 L640,900 L720,520 L660,300 Z";
  return (
    <AbsoluteFill style={{ background: C.ink }}>
      <div style={{ position: "absolute", width: w, height: h, transform: "scale(0.8)", transformOrigin: "0 0", overflow: "hidden" }}>
        <svg viewBox={`0 0 ${w} ${h}`} width={w} height={h} style={{ position: "absolute", inset: 0 }}>
          <Defs /><GreyDefs />
          <defs>
            <linearGradient id="warmSide" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#3A2230" /><stop offset="1" stopColor="#1C1420" /></linearGradient>
            <linearGradient id="coldSide" x1="1" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#1E2A44" /><stop offset="1" stopColor="#10131D" /></linearGradient>
            <clipPath id="leftHalf"><path d="M0,0 L830,0 L760,300 L820,520 L730,900 L0,900 Z" /></clipPath>
            <clipPath id="rightHalf"><path d="M830,0 L1600,0 L1600,900 L730,900 L820,520 L760,300 Z" /></clipPath>
          </defs>
          {/* lado de él: fiesta, ríe con otros; ella no le importa */}
          <g clipPath="url(#rightHalf)">
            <rect width={w} height={h} fill="#1A1230" />
            <ellipse cx="1300" cy="200" rx="520" ry="320" fill="#B0408A" opacity="0.35" filter="url(#soft)" />
            <ellipse cx="900" cy="700" rx="420" ry="260" fill="#2FA4C8" opacity="0.22" filter="url(#soft)" />
            {/* bokeh de luces de fiesta */}
            {Array.from({ length: 26 }, (_, i) => (
              <circle key={i} cx={760 + ((i * 137) % 840)} cy={40 + ((i * 89) % 520)} r={10 + (i % 5) * 8} fill={["#FF6FB5", "#6FD8FF", C.gold, "#B78CFF"][i % 4]} opacity={0.3} filter="url(#soft6)" />
            ))}
            {/* guirnalda de luces */}
            {Array.from({ length: 16 }, (_, i) => {
              const x = 780 + i * 56, y = 40 + Math.sin((i / 15) * Math.PI) * 70;
              return <circle key={"g" + i} cx={x} cy={y} r="7" fill={[C.gold, "#FF6FB5", "#6FD8FF"][i % 3]} filter="url(#goldGlow)" />;
            })}
            {/* gente alrededor (siluetas sin contorno, luz de color en el borde) */}
            {[[900, 300, 0.95, "#FF6FB5"], [1540, 280, 1.0, "#6FD8FF"], [1010, 420, 0.8, "#B78CFF"], [1470, 430, 0.8, C.gold]].map(([px, py, ps, col]: any, i) => (
              <g key={"p" + i} transform={`translate(${px} ${py}) scale(${ps})`}>
                <path d="M-150,420 C-150,250 -90,170 0,170 C90,170 150,250 150,420 Z" fill="#2A2040" />
                <path d="M-26,110 L-30,180 L30,180 L26,110 Z" fill="#2A2040" />
                <ellipse cx="0" cy="60" rx="70" ry="84" fill="#2A2040" />
                <path d="M-60,-6 C-30,-34 30,-34 60,-6 C40,-20 -40,-20 -60,-6 Z" fill="#1A1428" />
                <path d="M60,0 C86,30 88,96 60,130 C80,90 80,40 60,0 Z" fill={col} opacity="0.7" />
                <path d="M120,220 C140,260 148,320 150,420 L136,420 C134,330 128,270 110,230 Z" fill={col} opacity="0.45" />
              </g>
            ))}
            <ManBust t={T} x={1230} y={430} s={1.0} laugh={1} rim="rimWarm" />
            {/* confeti */}
            {Array.from({ length: 34 }, (_, i) => (
              <rect key={"c" + i} x={780 + ((i * 211) % 820)} y={((i * 97) % 700)} width="12" height="6" rx="2" fill={["#FF6FB5", "#6FD8FF", C.gold, C.cream][i % 4]} opacity="0.75" transform={`rotate(${(i * 47) % 180} ${780 + ((i * 211) % 820)} ${(i * 97) % 700})`} />
            ))}
          </g>
          {/* lado de ella: cálido, brilla */}
          <g clipPath="url(#leftHalf)">
            <rect width={w} height={h} fill="url(#warmSide)" />
            <ellipse cx="460" cy="380" rx="420" ry="380" fill={C.gold} opacity="0.22" filter="url(#soft)" />
            <ellipse cx="300" cy="160" rx="460" ry="300" fill="url(#amber)" opacity="0.6" />
            <Closeup t={T + 1.75} glow={0.2} rim="rimWarm" mood="hurt" tear={1} look={[10, 0]} pose={{ x: 470, y: 520, s: 1.2, tilt: -4 }} />
          </g>
          {/* grieta dorada kintsugi en la división */}
          <g filter="url(#goldGlow)">
            <path d={crack([[830, 0], [800, 120], [760, 300], [800, 420], [820, 520], [770, 700], [730, 900]], 7)} fill={C.gold} />
            <path d={crack([[760, 300], [700, 330], [660, 380]], 4)} fill={C.gold} />
            <path d={crack([[820, 520], [880, 560], [910, 620]], 4)} fill={C.gold} />
          </g>
          <Dust t={T} n={30} box={[0, 0, 800, 900]} color={C.warmRim} op={0.6} seed={4} />
          <rect y="700" width={w} height="200" fill={C.ink} opacity="0.55" />
        </svg>
        <Vignette />
        {/* sus mensajes largos vs. su «ok» */}
        <div style={{ position: "absolute", left: 830, top: 70, width: 330 }}>
          {["Te lo explico otra vez…", "Lo que me dolió fue…", "¿Sigues ahí?"].map((m, i) => (
            <div key={i} style={{ ...glass, marginBottom: 12, padding: "12px 18px", fontSize: 26, background: "rgba(201,130,142,0.25)", border: "1px solid rgba(243,179,76,0.35)", transform: `rotate(${-2 + i * 1.5}deg)` }}>{m}</div>
          ))}
        </div>
        <div style={{ ...glass, position: "absolute", left: 1170, top: 250, padding: "12px 26px", fontSize: 64, fontFamily: SERIF, color: C.cream, background: "rgba(40,30,70,0.8)", transform: "rotate(5deg)", boxShadow: "0 0 40px rgba(255,111,181,0.35)", whiteSpace: "nowrap" }}><span style={{ display: "block", fontFamily: SANS, fontSize: 18, letterSpacing: ".1em", opacity: 0.6 }}>ÉL · 23:40</span>jajaja ok 🤣</div>
        {/* titular */}
        <div style={{ position: "absolute", left: 50, top: 712, fontFamily: SERIF, color: C.cream, fontSize: 112, lineHeight: 1, letterSpacing: "-0.02em", whiteSpace: "nowrap" }}>
          ¿Te elige o te <span style={{ color: C.gold, fontStyle: "italic", textShadow: `0 0 34px ${C.gold}aa` }}>confunde?</span>
        </div>
        <div style={{ position: "absolute", left: 50, top: 50, fontFamily: SANS, fontSize: 38, fontWeight: 700, padding: "10px 20px", borderRadius: 14, background: C.terra, color: C.ink, transform: "rotate(-2deg)" }}>5 señales · la 4 duele</div>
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
