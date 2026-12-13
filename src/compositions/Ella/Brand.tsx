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

const Chip: React.FC<{ x: number; y: number; text: string; sub?: string; cold?: boolean; rot?: number }> = ({ x, y, text, sub, cold, rot = 0 }) => (
  <div style={{
    position: "absolute", left: x, top: y, transform: `rotate(${rot}deg)`, padding: "12px 20px", borderRadius: 20,
    background: cold ? "rgba(46,42,62,0.92)" : "#FFF6EE", color: cold ? "#C9D3E6" : P.plum,
    fontFamily: ROUND, fontWeight: 600, fontSize: 34, boxShadow: "6px 8px 0 rgba(58,30,44,0.35)",
    border: `3px solid ${cold ? "#5C5672" : P.line}`,
  }}>
    {text}
    {sub && <span style={{ fontSize: 24, opacity: 0.8, marginLeft: 10 }}>{sub}</span>}
  </div>
);

/** Test thumbnail 1280×720 for EP1: dramatic split, torn paper between cold and warm. */
export const EllaThumb: React.FC = () => (
  <AbsoluteFill>
    <PeachLayers w={1280} h={720} id="th" dusk />
    <svg width={1280} height={720} style={{ position: "absolute" }}>
      <defs>
        <filter id="torn" x="-10%" y="-10%" width="130%" height="120%"><feDropShadow dx={10} dy={0} stdDeviation={6} floodColor="#1A0E16" floodOpacity={0.55} /></filter>
      </defs>
      {/* cold side: torn paper panel */}
      <path filter="url(#torn)" fill="#2E2A3E" opacity={0.93}
        d="M 0 0 L 470 0 L 452 60 L 478 120 L 446 190 L 470 260 L 440 330 L 468 410 L 438 480 L 462 560 L 436 640 L 456 720 L 0 720 Z" />
      <path fill="none" stroke="#FFE4CF" strokeOpacity={0.55} strokeWidth={3}
        d="M 470 0 L 452 60 L 478 120 L 446 190 L 470 260 L 440 330 L 468 410 L 438 480 L 462 560 L 436 640 L 456 720" />
      <Figure id="tc" kind="m" x={235} y={640} s={0.92} cold={1} phoneL armL={[-6, 105, 95]} look={[0, 1]} smile={0} lid={0.35} screenGlow={1} />
      <Figure id="tw" kind="m" x={1095} y={640} s={0.92} flip armR={[34, 0]} smile={0.9} look={[-1, 0]} glow={0.4} />
      <Figure id="tf" kind="f" x={730} y={650} s={1.0} glow={1} armR={[26, 0]} look={[1, 0]} smile={0.1} brows={-1} tear={1} blush={0.6} tilt={4} />
      <Thread id="tt" a={handAt(730, 650, 1.0, false, "R", 26)} b={handAt(1095, 640, 0.92, true, "R", 34)} />
    </svg>
    <Chip x={40} y={238} text="Visto" sub="23:40" cold rot={-4} />
    <Chip x={960} y={236} text="¿Llegaste bien?" rot={3} />
    <div style={{ position: "absolute", left: 0, top: 26, width: 1280, textAlign: "center" }}>
      <div style={{ fontFamily: ROUND, fontWeight: 700, fontSize: 118, lineHeight: 1, color: "#FFF6EE", ...outline(14, P.plum), textShadow: `0 0 30px ${P.glow}` }}>¿TE ELIGE</div>
      <div style={{ fontFamily: ROUND, fontWeight: 700, fontSize: 104, lineHeight: 1, color: P.coral, ...outline(14, "#FFF6EE") }}>O TE CONFUNDE?</div>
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
