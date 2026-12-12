import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { C, UI as UIFONT, HAND, FPS, SMOOTH } from "./theme";

const appear = (f: number, at: number, out?: number) => {
  const a = interpolate(f, [at * FPS, at * FPS + 14], [0, 1], { easing: SMOOTH, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const b = out === undefined ? 1 : interpolate(f, [out * FPS - 12, out * FPS], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return a * b;
};

const box: React.CSSProperties = {
  position: "absolute",
  background: "rgba(203,213,225,0.08)",
  border: "1px solid rgba(203,213,225,0.25)",
  backdropFilter: "blur(8px)",
  borderRadius: 22,
  color: C.white,
  fontFamily: UIFONT,
  fontSize: 30,
  lineHeight: 1.3,
  padding: "16px 24px",
  boxShadow: "0 10px 40px rgba(0,0,0,0.35)",
};

/** Message bubble. side "in" = someone writes to her, "out" = her reply. */
export const Bubble: React.FC<{ text: string; x: number; y: number; at: number; out?: number; side?: "in" | "out"; who?: string; ping?: boolean; ticks?: boolean }> = ({
  text, x, y, at, out, side = "in", who, ping, ticks,
}) => {
  const f = useCurrentFrame();
  const o = appear(f, at, out);
  if (o <= 0) return null;
  const t = f / FPS - at;
  const ring = ping && t > 0 && t < 1.2 ? t / 1.2 : 0;
  return (
    <div
      style={{
        ...box,
        left: x,
        top: y,
        opacity: o,
        transform: `translateY(${(1 - o) * 18}px)`,
        borderBottomLeftRadius: side === "in" ? 6 : 22,
        borderBottomRightRadius: side === "out" ? 6 : 22,
        background: side === "out" ? "rgba(159,179,200,0.16)" : box.background,
        maxWidth: 620,
      }}
    >
      {who && <div style={{ fontSize: 20, color: C.steel, marginBottom: 4, letterSpacing: 0.5 }}>{who}</div>}
      {text}
      {ticks && <span style={{ color: C.steel, fontSize: 22, marginLeft: 10 }}>✓✓</span>}
      {ring > 0 && (
        <div style={{ position: "absolute", left: -14, top: -14, width: 28, height: 28, borderRadius: 14, border: `2px solid ${C.gold}`, transform: `scale(${1 + ring * 2.2})`, opacity: 1 - ring }} />
      )}
    </div>
  );
};

export const Typing: React.FC<{ x: number; y: number; at: number; out: number }> = ({ x, y, at, out }) => {
  const f = useCurrentFrame();
  const o = appear(f, at, out);
  if (o <= 0) return null;
  return (
    <div style={{ ...box, left: x, top: y, opacity: o, display: "flex", gap: 10, padding: "20px 26px", background: "rgba(159,179,200,0.16)" }}>
      {[0, 1, 2].map((i) => (
        <div key={i} style={{ width: 12, height: 12, borderRadius: 6, background: C.silver, opacity: 0.35 + 0.65 * Math.max(0, Math.sin(f / 5 - i * 0.9)) }} />
      ))}
    </div>
  );
};

/** Voice message with a waveform. */
export const Voice: React.FC<{ x: number; y: number; at: number; out?: number; who?: string; dur?: string }> = ({ x, y, at, out, who, dur = "4:37" }) => {
  const f = useCurrentFrame();
  const o = appear(f, at, out);
  if (o <= 0) return null;
  const prog = Math.min(1, Math.max(0, (f / FPS - at) / 6));
  return (
    <div style={{ ...box, left: x, top: y, opacity: o, width: 460 }}>
      {who && <div style={{ fontSize: 20, color: C.steel, marginBottom: 8 }}>{who}</div>}
      <div style={{ display: "flex", alignItems: "center", gap: 6, height: 44 }}>
        <div style={{ width: 0, height: 0, borderTop: "12px solid transparent", borderBottom: "12px solid transparent", borderLeft: `18px solid ${C.silver}`, marginRight: 12 }} />
        {Array.from({ length: 34 }, (_, i) => {
          const h = 8 + Math.abs(Math.sin(i * 1.7) * 26 + Math.sin(i * 0.6) * 8);
          return <div key={i} style={{ width: 5, height: h, borderRadius: 3, background: i / 34 < prog ? C.gold : C.steel, opacity: 0.85 }} />;
        })}
        <span style={{ fontSize: 20, color: C.steel, marginLeft: 12 }}>{dur}</span>
      </div>
    </div>
  );
};

/** Big handwritten title line. */
export const Title: React.FC<{ text: string; sub?: string; x: number; y: number; at: number; out?: number; size?: number; crack?: number }> = ({
  text, sub, x, y, at, out, size = 190, crack = 0,
}) => {
  const f = useCurrentFrame();
  const o = appear(f, at, out);
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: o, transform: `rotate(-2deg) translateY(${(1 - o) * 20}px)` }}>
      <div style={{ fontFamily: HAND, fontWeight: 700, fontSize: size, color: C.white, lineHeight: 1, transform: "scaleY(1.12)", transformOrigin: "left bottom", letterSpacing: -1, position: "relative" }}>
        <span style={{ color: C.gold, opacity: 0.75 }}>«</span>
        {text}
        <span style={{ color: C.gold, opacity: 0.75 }}>»</span>
        {crack > 0 && (
          <svg width={size * 4.4} height={size} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <defs>
              <filter id="tglow" x="-20%" y="-50%" width="140%" height="200%">
                <feGaussianBlur stdDeviation={3} result="b" />
                <feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge>
              </filter>
            </defs>
            <path
              d={`M ${size * 2.1} ${size * 0.05} L ${size * 2.25} ${size * 0.32} L ${size * 2.12} ${size * 0.5} L ${size * 2.35} ${size * 0.68} L ${size * 2.28} ${size * 0.95} M ${size * 2.25} ${size * 0.32} L ${size * 2.6} ${size * 0.38} L ${size * 2.9} ${size * 0.3}`}
              pathLength={1} strokeDasharray={`${crack} 1`} fill="none" stroke={C.gold} strokeWidth={4} strokeLinecap="round" strokeLinejoin="round" filter="url(#tglow)"
            />
          </svg>
        )}
      </div>
      {sub && <div style={{ fontFamily: HAND, fontSize: size * 0.3, color: C.steel, marginTop: 24, marginLeft: 8 }}>{sub}</div>}
    </div>
  );
};

/** Inner battery indicator. */
export const Battery: React.FC<{ x: number; y: number; level: number; o: number }> = ({ x, y, level, o }) => {
  if (o <= 0) return null;
  const col = level < 15 ? C.gold : C.silver;
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: o, display: "flex", alignItems: "center", gap: 14, fontFamily: UIFONT, color: col, fontSize: 26 }}>
      <div style={{ width: 90, height: 40, border: `2px solid ${col}`, borderRadius: 8, padding: 4, position: "relative" }}>
        <div style={{ width: `${level}%`, height: "100%", background: col, borderRadius: 4, opacity: 0.85 }} />
        <div style={{ position: "absolute", right: -9, top: 12, width: 6, height: 14, background: col, borderRadius: 2 }} />
      </div>
      {Math.round(level)}%
    </div>
  );
};
