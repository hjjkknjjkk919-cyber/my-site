import React from "react";
import { random } from "remotion";
import { P } from "./theme";

/** ≥3 depth layers: gradient sky, soft blobs, three hill waves, bokeh, grain. t = parallax offset. */
/** Paper-cut diorama: every layer is cut paper with a soft shadow on the layer behind + paper fibre texture. */
export const PeachLayers: React.FC<{ w: number; h: number; t?: number; id: string; dark?: number; dusk?: boolean }> = ({ w, h, t = 0, id, dark = 0, dusk = false }) => {
  const wave = (y: number, amp: number, len: number, ph: number) => {
    let d = `M 0 ${h} L 0 ${y}`;
    let k = 0;
    for (let x = -len; x <= w + len; x += len / 2, k++) {
      d += ` Q ${x + len / 4 + (ph % len)} ${y + (k % 2 ? amp : -amp)} ${x + len / 2 + (ph % len)} ${y}`;
    }
    return d + ` L ${w} ${h} Z`;
  };
  const bokeh = Array.from({ length: Math.round((w * h) / 45000) }, (_, i) => ({
    x: random(`${id}bx${i}`) * w, y: random(`${id}by${i}`) * h * 0.75, r: 4 + random(`${id}br${i}`) * 26, o: 0.08 + random(`${id}bo${i}`) * 0.22,
  }));
  return (
    <svg width={w} height={h} style={{ position: "absolute", left: 0, top: 0 }}>
      <defs>
        <linearGradient id={`${id}-sky`} x1="0" y1="0" x2="0.3" y2="1">
          <stop offset="0" stopColor={dusk ? "#3A1E2C" : P.skyA} />
          {dusk && <stop offset="0.55" stopColor="#8A4558" />}
          <stop offset="1" stopColor={dusk ? "#F09A7C" : P.skyB} />
        </linearGradient>
        <radialGradient id={`${id}-sun`} cx="0.5" cy="0.5" r="0.5">
          <stop offset="0" stopColor="#FFF6EE" stopOpacity={0.9} />
          <stop offset="1" stopColor="#FFF6EE" stopOpacity={0} />
        </radialGradient>
        <filter id={`${id}-soft`}><feGaussianBlur stdDeviation={w / 60} /></filter>
        <filter id={`${id}-cut`} x="-5%" y="-20%" width="110%" height="140%">
          <feDropShadow dx={0} dy={-h / 160} stdDeviation={h / 120} floodColor={P.plum} floodOpacity={0.45} />
        </filter>
        <filter id={`${id}-paper`} x="0" y="0" width="100%" height="100%">
          <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves={4} seed={11} result="n" />
          <feDiffuseLighting in="n" lightingColor="#FFFFFF" surfaceScale={1.6} result="l"><feDistantLight azimuth={45} elevation={58} /></feDiffuseLighting>
          <feColorMatrix in="l" type="saturate" values="0" />
        </filter>
        <filter id={`${id}-grain`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={5} /><feColorMatrix type="saturate" values="0" /></filter>
        <radialGradient id={`${id}-vig`} cx="0.5" cy="0.5" r="0.75">
          <stop offset="0.6" stopColor={P.plum} stopOpacity={0} />
          <stop offset="1" stopColor={P.plum} stopOpacity={0.35 + dark} />
        </radialGradient>
      </defs>
      <rect width={w} height={h} fill={`url(#${id}-sky)`} />
      <g filter={`url(#${id}-soft)`} opacity={0.55}>
        <circle cx={w * 0.72 + t * 0.2} cy={h * 0.3} r={h * 0.38} fill={`url(#${id}-sun)`} />
        <ellipse cx={w * 0.15 + t * 0.3} cy={h * 0.2} rx={w * 0.2} ry={h * 0.12} fill="#FFD0BC" />
        <ellipse cx={w * 0.9 + t * 0.3} cy={h * 0.62} rx={w * 0.16} ry={h * 0.1} fill="#F6A98F" />
      </g>
      {bokeh.map((b, i) => <circle key={i} cx={b.x + t * 0.4} cy={b.y} r={b.r} fill="#FFF6EE" opacity={b.o} />)}
      {[
        [0.7, 0.03, 0.5, t * 0.5, dusk ? "#B8606A" : P.hill1],
        [0.8, 0.035, 0.38, -t * 0.8 + w * 0.07, dusk ? "#9A4A5C" : P.hill2],
        [0.9, 0.03, 0.3, t * 1.2 + w * 0.13, dusk ? "#6E3448" : P.hill3],
      ].map(([yy, a, l, ph, c], i) => (
        <g key={i} filter={`url(#${id}-cut)`}>
          <path d={wave(h * (yy as number), h * (a as number), w * (l as number), ph as number)} fill={c as string} />
          <path d={wave(h * (yy as number), h * (a as number), w * (l as number), ph as number)} fill="none" stroke="#FFD9BF" strokeOpacity={0.45} strokeWidth={Math.max(2, h / 400)} />
        </g>
      ))}
      <rect width={w} height={h} filter={`url(#${id}-paper)`} opacity={0.22} style={{ mixBlendMode: "multiply" }} />
      <rect width={w} height={h} filter={`url(#${id}-grain)`} opacity={0.07} />
      <rect width={w} height={h} fill={`url(#${id}-vig)`} />
    </svg>
  );
};
