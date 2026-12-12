import React from "react";
import { AbsoluteFill } from "remotion";
import { Heroine } from "./Heroine";
import { C, HAND, UI } from "./theme";

export const CHANNEL = "Grietas de Oro";
export const TAGLINE = "Psicología para las que siempre sostienen a todos";

const Bg: React.FC<{ w: number; h: number }> = ({ w, h }) => (
  <svg width={w} height={h} style={{ position: "absolute" }}>
    <defs>
      <radialGradient id="bbg" cx="60%" cy="50%" r="75%">
        <stop offset="0%" stopColor="#1C2232" />
        <stop offset="60%" stopColor={C.bg} />
        <stop offset="100%" stopColor={C.bgEdge} />
      </radialGradient>
      <filter id="bgrain"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={3} /><feColorMatrix type="saturate" values="0" /></filter>
    </defs>
    <rect width={w} height={h} fill="url(#bbg)" />
    {Array.from({ length: Math.round((w * h) / 60000) }, (_, i) => (
      <circle key={i} cx={(i * 7919) % w} cy={(i * 104729) % h} r={1 + (i % 3) * 0.7} fill={C.silver} opacity={0.12 + (i % 5) * 0.05} />
    ))}
    <rect width={w} height={h} filter="url(#bgrain)" opacity={0.06} />
  </svg>
);

/** Channel avatar 800×800 (YouTube crops to a circle). */
export const ChannelAvatarES: React.FC = () => (
  <AbsoluteFill>
    <Bg w={800} h={800} />
    <svg width={800} height={800} style={{ position: "absolute" }}>
      <Heroine id="av" x={400} y={1235} scale={1.95} crack={1} heat={0} lid={0.3} tilt={-4} />
      <circle cx={400} cy={400} r={392} fill="none" stroke={C.gold} strokeOpacity={0.55} strokeWidth={4} />
    </svg>
  </AbsoluteFill>
);

/** Channel banner 2560×1440. Everything important stays inside the 1546×423 safe area. */
export const ChannelBannerES: React.FC = () => (
  <AbsoluteFill>
    <Bg w={2560} h={1440} />
    <svg width={2560} height={1440} style={{ position: "absolute" }}>
      <defs>
        <filter id="bglow" x="-20%" y="-50%" width="140%" height="200%">
          <feGaussianBlur stdDeviation={4} result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
        </filter>
      </defs>
      {/* kintsugi seam across the whole banner (TV/desktop decoration) */}
      <path d="M 0 980 L 340 940 L 420 990 L 700 950 L 760 1010 L 1100 975 M 2050 470 L 2200 430 L 2290 470 L 2560 420" fill="none" stroke={C.gold} strokeWidth={3} strokeOpacity={0.6} filter="url(#bglow)" />
      <Heroine id="bn" x={1850} y={1060} scale={1.0} crack={1} heat={0} lid={0.3} spheres={{ r: 1 }} />
    </svg>
    <div style={{ position: "absolute", left: 600, top: 540, transform: "rotate(-2deg)" }}>
      <div style={{ fontFamily: HAND, fontWeight: 700, fontSize: 190, color: C.white, lineHeight: 1, transform: "scaleY(1.12)", transformOrigin: "left bottom" }}>
        Grietas de <span style={{ color: C.gold }}>Oro</span>
      </div>
      <div style={{ fontFamily: HAND, fontSize: 58, color: C.steel, marginTop: 26, marginLeft: 6 }}>{TAGLINE}</div>
      <div style={{ fontFamily: UI, fontSize: 30, color: C.silver, opacity: 0.7, marginTop: 22, marginLeft: 8, letterSpacing: 2 }}>NUEVO VIDEO CADA SEMANA</div>
    </div>
  </AbsoluteFill>
);
