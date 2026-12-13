import React from "react";
import { AbsoluteFill } from "remotion";
import { Figure, handAt } from "./Figure";
import { PeachLayers } from "./Layers";
import { HAND, P, ROUND } from "./theme";

export const CHANNEL_ES = "Ella Elige";

const outline = (px: number, c = "#FFF6EE"): React.CSSProperties => ({ WebkitTextStroke: `${px}px ${c}`, paintOrder: "stroke fill" });

/** Glowing thread with a heart between two hands. */
const Thread: React.FC<{ a: [number, number]; b: [number, number]; id: string }> = ({ a, b, id }) => {
  const mx = (a[0] + b[0]) / 2, my = Math.min(a[1], b[1]) - 60;
  return (
    <g>
      <defs><filter id={`${id}-g`} x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation={6} result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter></defs>
      <path d={`M ${a[0]} ${a[1]} Q ${mx} ${my} ${b[0]} ${b[1]}`} fill="none" stroke="#FFF1DC" strokeWidth={5} filter={`url(#${id}-g)`} />
      <path transform={`translate(${mx} ${my + 30}) scale(1.4)`} d="M 0 10 C -22 -8 -14 -26 0 -14 C 14 -26 22 -8 0 10 Z" fill={P.coral} stroke="#FFF1DC" strokeWidth={3} filter={`url(#${id}-g)`} />
    </g>
  );
};

/** Test thumbnail 1280×720 for EP1. */
export const EllaThumb: React.FC = () => (
  <AbsoluteFill>
    <PeachLayers w={1280} h={720} id="th" />
    <svg width={1280} height={720} style={{ position: "absolute" }}>
      <Figure id="tm" kind="m" x={1150} y={560} s={1.12} flip armL={[6, 0]} armR={[20, 0]} smile={0.8} look={[-1, 0]} />
      <Figure id="tf" kind="f" x={820} y={575} s={1.18} glow={1} armL={[6, 0]} armR={[20, 0]} smile={1} look={[1, 0]} blush={1} />
      <Thread id="tt" a={handAt(820, 575, 1.18, false, "R", 20)} b={handAt(1150, 560, 1.12, true, "R", 20)} />
    </svg>
    <div style={{ position: "absolute", left: 56, top: 70, width: 640, transform: "rotate(-2deg)" }}>
      <div style={{ fontFamily: ROUND, fontWeight: 700, fontSize: 96, lineHeight: 0.95, color: P.plum, ...outline(10) }}>CUANDO ES</div>
      <div style={{ fontFamily: ROUND, fontWeight: 700, fontSize: 150, lineHeight: 1, color: P.coral, ...outline(12) }}>PARA TI</div>
      <div style={{ display: "flex", alignItems: "center", gap: 18, marginTop: 18 }}>
        <div style={{ width: 120, height: 120, borderRadius: 60, background: P.plum, color: "#FFF6EE", fontFamily: ROUND, fontWeight: 700, fontSize: 92, display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 8px 24px rgba(58,30,44,0.35)" }}>5</div>
        <div style={{ fontFamily: HAND, fontWeight: 700, fontSize: 68, lineHeight: 0.95, color: P.plum, ...outline(6) }}>cosas que<br />siempre pasan</div>
      </div>
    </div>
  </AbsoluteFill>
);

/** Channel avatar 800×800. */
export const EllaAvatar: React.FC = () => (
  <AbsoluteFill>
    <PeachLayers w={800} h={800} id="av" />
    <svg width={800} height={800} style={{ position: "absolute" }}>
      <Figure id="af" kind="f" x={400} y={1150} s={2.7} glow={1} smile={1} blush={1} tilt={-6} />
    </svg>
  </AbsoluteFill>
);

/** Channel banner 2560×1440, key content inside the 1546×423 safe area. */
export const EllaBanner: React.FC = () => (
  <AbsoluteFill>
    <PeachLayers w={2560} h={1440} id="bn" />
    <svg width={2560} height={1440} style={{ position: "absolute" }}>
      <Figure id="bf" kind="f" x={1720} y={1030} s={1.6} glow={1} smile={1} blush={1} armR={[20, 0]} look={[1, 0]} />
      <Figure id="bm" kind="m" x={2120} y={1015} s={1.52} flip smile={0.8} armR={[20, 0]} look={[-1, 0]} />
      <Thread id="bt" a={handAt(1720, 1030, 1.6, false, "R", 20)} b={handAt(2120, 1015, 1.52, true, "R", 20)} />
    </svg>
    <div style={{ position: "absolute", left: 560, top: 545, transform: "rotate(-2deg)" }}>
      <div style={{ fontFamily: ROUND, fontWeight: 700, fontSize: 210, lineHeight: 1, color: P.plum, ...outline(12) }}>
        Ella <span style={{ color: P.coral }}>Elige</span>
      </div>
      <div style={{ fontFamily: HAND, fontWeight: 700, fontSize: 76, color: P.plum, marginTop: 14, marginLeft: 8, ...outline(6) }}>Para las que se cansaron de adivinar.</div>
    </div>
  </AbsoluteFill>
);
