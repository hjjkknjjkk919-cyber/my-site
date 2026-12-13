import React from "react";
import { AbsoluteFill } from "remotion";
import { Figure, handAt, SitBack, sitHand } from "./Figure";
import { NightLayers, PeachLayers } from "./Layers";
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
    <NightLayers w={1280} h={720} id="th" horizon={0.68} sunX={0.72} />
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

/** Two people sitting on a paper bench, backs to camera, holding hands. Seat at (cx, seatY). */
export const CoupleBench: React.FC<{ id: string; cx: number; seatY: number; s: number }> = ({ id, cx, seatY, s }) => {
  const reach = 42;
  const hand = sitHand(0, 0, s, "R", reach);
  const gap = hand[0] * 2 - 14 * s; // hands overlap a little
  const gx = cx - gap / 2, mx = cx + gap / 2;
  const meet = [cx, seatY + hand[1]] as [number, number];
  return (
    <g>
      <SitBack id={`${id}g`} kind="f" x={gx} y={seatY} s={s} part="legs" inner="R" />
      <SitBack id={`${id}m`} kind="m" x={mx} y={seatY} s={s * 1.05} part="legs" inner="L" />
      {/* paper bench */}
      <g style={{ filter: "drop-shadow(4px 6px 4px rgba(14,6,12,0.5))" }}>
        <rect x={gx - 110 * s} y={seatY + 30 * s} width={16 * s} height={92 * s} fill="#2A1220" stroke={P.line} strokeWidth={3} />
        <rect x={mx + 94 * s} y={seatY + 30 * s} width={16 * s} height={92 * s} fill="#2A1220" stroke={P.line} strokeWidth={3} />
        <rect x={gx - 130 * s} y={seatY - 4 * s} width={gap + 260 * s} height={36 * s} rx={6 * s} fill="#5A2C3C" stroke={P.line} strokeWidth={4} />
        <path d={`M ${gx - 124 * s} ${seatY + 2 * s} L ${mx + 124 * s} ${seatY + 2 * s}`} stroke="#F6A88A" strokeOpacity={0.6} strokeWidth={3} />
      </g>
      <SitBack id={`${id}g`} kind="f" x={gx} y={seatY} s={s} part="body" inner="R" reach={reach} tilt={6} />
      <SitBack id={`${id}m`} kind="m" x={mx} y={seatY} s={s * 1.05} part="body" inner="L" reach={reach} tilt={-5} />
      {/* clasped hands glow */}
      <circle cx={meet[0]} cy={meet[1]} r={26 * s} fill={P.glow} opacity={0.35} style={{ filter: `blur(${10 * s}px)` }} />
    </g>
  );
};

/** Channel avatar 800×800: the girl, sunset behind her. */
export const EllaAvatar: React.FC = () => (
  <AbsoluteFill>
    <NightLayers w={800} h={800} id="av" horizon={0.8} sunX={0.5} />
    <svg width={800} height={800} style={{ position: "absolute" }}>
      <Figure id="af" kind="f" x={400} y={1150} s={2.7} glow={0.8} smile={1} blush={1} tilt={-6} />
    </svg>
  </AbsoluteFill>
);

/** Channel banner 2560×1440: dark plum sky, sunset, stars; the couple sits with backs to us; name on the left so it never covers them. */
export const EllaBanner: React.FC = () => (
  <AbsoluteFill>
    <NightLayers w={2560} h={1440} id="bn" horizon={0.66} sunX={0.7} />
    <svg width={2560} height={1440} style={{ position: "absolute" }}>
      <defs><filter id="mound" x="-5%" y="-20%" width="110%" height="140%"><feDropShadow dx={0} dy={-8} stdDeviation={12} floodColor="#0E060C" floodOpacity={0.6} /></filter></defs>
      <path filter="url(#mound)" d="M 1150 1440 Q 1800 410 2450 1440 Z" fill="#24101C" />
      <CoupleBench id="cb" cx={1800} seatY={808} s={1.0} />
    </svg>
    <div style={{ position: "absolute", left: 560, top: 600, transform: "rotate(-2deg)" }}>
      <div style={{ fontFamily: ROUND, fontWeight: 700, fontSize: 200, lineHeight: 1, color: "#FFF1E4", textShadow: `0 0 36px rgba(242,160,126,0.55)` }}>
        Ella <span style={{ color: "#F59A82" }}>Elige</span>
      </div>
      <div style={{ fontFamily: HAND, fontWeight: 700, fontSize: 72, color: "#F7C9B4", marginTop: 10, marginLeft: 8 }}>Para las que se cansaron de adivinar.</div>
    </div>
  </AbsoluteFill>
);
