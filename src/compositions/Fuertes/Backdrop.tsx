import React from "react";
import { AbsoluteFill, random, useCurrentFrame } from "remotion";
import { C } from "./theme";

const DUST = Array.from({ length: 42 }, (_, i) => ({
  x: random(`dx${i}`) * 1920,
  y: random(`dy${i}`) * 1080,
  r: 0.8 + random(`dr${i}`) * 1.8,
  o: 0.12 + random(`do${i}`) * 0.28,
  vx: (random(`dvx${i}`) - 0.5) * 0.25,
  vy: -0.08 - random(`dvy${i}`) * 0.22,
  ph: random(`dp${i}`) * 6.28,
}));

/** Matte graphite background, soft vignette, floating dust. Put content between <Backdrop/> and <FilmGrain/>. */
export const Backdrop: React.FC<{ warm?: number }> = ({ warm = 0 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <svg width={1920} height={1080}>
        <defs>
          <radialGradient id="bgv" cx="50%" cy="45%" r="75%">
            <stop offset="0%" stopColor="#1A2030" />
            <stop offset="55%" stopColor={C.bg} />
            <stop offset="100%" stopColor={C.bgEdge} />
          </radialGradient>
        </defs>
        <rect width={1920} height={1080} fill="url(#bgv)" />
        {DUST.map((d, i) => {
          const x = (((d.x + d.vx * f + Math.sin(f / 90 + d.ph) * 14) % 1920) + 1920) % 1920;
          const y = (((d.y + d.vy * f) % 1080) + 1080) % 1080;
          const tw = 0.7 + 0.3 * Math.sin(f / 40 + d.ph);
          return <circle key={i} cx={x} cy={y} r={d.r} fill={warm > 0.5 ? "#F3D9A8" : C.silver} opacity={d.o * tw} />;
        })}
      </svg>
    </AbsoluteFill>
  );
};

export const FilmGrain: React.FC<{ dim?: number }> = ({ dim = 0 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <svg width={1920} height={1080}>
        <defs>
          <filter id="grain" x="0" y="0" width="100%" height="100%">
            <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves={2} seed={f % 12} />
            <feColorMatrix type="saturate" values="0" />
          </filter>
          <radialGradient id="vig" cx="50%" cy="50%" r="70%">
            <stop offset="55%" stopColor="#000" stopOpacity={0} />
            <stop offset="100%" stopColor="#000" stopOpacity={0.55} />
          </radialGradient>
        </defs>
        <rect width={1920} height={1080} filter="url(#grain)" opacity={0.07} style={{ mixBlendMode: "overlay" }} />
        <rect width={1920} height={1080} fill="url(#vig)" />
        {dim > 0 && <rect width={1920} height={1080} fill="#000" opacity={dim} />}
      </svg>
    </AbsoluteFill>
  );
};
