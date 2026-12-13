import React from "react";
import { interpolate, useCurrentFrame } from "remotion";
import { HAND, P, ROUND } from "./theme";

const paper = "drop-shadow(8px 10px 0 rgba(58,30,44,0.28))";
export const appear = (f: number, at: number, len = 12) => interpolate(f, [at, at + len], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
export const pop = (f: number, at: number) => {
  const a = appear(f, at, 10);
  return { opacity: a, transform: `scale(${0.85 + 0.15 * a}) translateY(${(1 - a) * 16}px)` };
};

/** Big paper phone with a chat. msgs: [side, text, frame]. */
export const PhoneChat: React.FC<{ x: number; y: number; s?: number; title: string; msgs: [("in" | "out"), string, number][]; typingAt?: number }> = ({ x, y, s = 1, title, msgs, typingAt }) => {
  const f = useCurrentFrame();
  return (
    <div style={{ position: "absolute", left: x, top: y, width: 520, height: 900, transform: `scale(${s})`, transformOrigin: "top left", filter: paper }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: 64, background: P.plum, border: `6px solid ${P.line}` }} />
      <div style={{ position: "absolute", inset: 22, borderRadius: 46, background: "#FFF6EE", overflow: "hidden" }}>
        <div style={{ height: 110, background: "#F4D6C8", display: "flex", alignItems: "center", gap: 18, padding: "0 28px", fontFamily: ROUND, fontWeight: 600, fontSize: 34, color: P.plum }}>
          <div style={{ width: 62, height: 62, borderRadius: 31, background: P.shirt, border: `3px solid ${P.line}` }} />
          {title}
        </div>
        <div style={{ display: "flex", flexDirection: "column", gap: 16, padding: 24 }}>
          {msgs.map(([side, text, at], i) => {
            const a = appear(f, at, 10);
            if (a <= 0) return null;
            return (
              <div key={i} style={{
                alignSelf: side === "out" ? "flex-end" : "flex-start", maxWidth: "82%", padding: "16px 22px", borderRadius: 26,
                borderBottomRightRadius: side === "out" ? 6 : 26, borderBottomLeftRadius: side === "in" ? 6 : 26,
                background: side === "out" ? P.coral : "#E9DCE3", color: side === "out" ? "#FFF6EE" : P.plum,
                fontFamily: ROUND, fontSize: side === "in" && text.length < 4 ? 44 : 29, fontWeight: side === "in" && text.length < 4 ? 700 : 400,
                lineHeight: 1.25, opacity: a, transform: `translateY(${(1 - a) * 20}px) scale(${0.9 + 0.1 * a})`,
              }}>{text}</div>
            );
          })}
          {typingAt !== undefined && f > typingAt && (
            <div style={{ alignSelf: "flex-start", display: "flex", gap: 8, padding: "18px 22px", borderRadius: 26, background: "#E9DCE3" }}>
              {[0, 1, 2].map((k) => <div key={k} style={{ width: 12, height: 12, borderRadius: 6, background: P.plum, opacity: 0.3 + 0.7 * Math.max(0, Math.sin(f / 5 - k)) }} />)}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

/** Paper brain with a glowing reward zone. */
export const PaperBrain: React.FC<{ x: number; y: number; s?: number; glow: number; label?: string; labelAt?: number }> = ({ x, y, s = 1, glow, label, labelAt = 0 }) => {
  const f = useCurrentFrame();
  const pulse = 0.6 + 0.4 * Math.sin(f / 5);
  const la = label ? appear(f, labelAt, 12) : 0;
  return (
    <g transform={`translate(${x} ${y}) scale(${s})`} style={{ filter: paper }}>
      <path d="M -230 20 C -260 -80 -190 -190 -80 -200 C -30 -240 60 -240 110 -200 C 210 -190 270 -100 240 0 C 260 80 200 150 110 150 C 60 190 -40 190 -90 150 C -190 160 -250 100 -230 20 Z" fill="#F6C1B4" stroke={P.line} strokeWidth={7} />
      <path d="M -150 -90 Q -100 -130 -50 -90 Q 0 -50 50 -100 Q 110 -140 160 -80 M -170 30 Q -110 0 -60 40 Q 0 80 60 30 Q 120 -10 180 40 M -60 -170 Q -40 -120 -70 -60 M 60 -170 Q 40 -110 80 -40 M 0 -210 L 0 160" fill="none" stroke={P.line} strokeWidth={5} strokeLinecap="round" opacity={0.55} />
      <ellipse cx={30} cy={40} rx={58} ry={40} fill={P.coral} opacity={glow * pulse} style={{ filter: `blur(${4 + 10 * glow}px)` }} />
      <ellipse cx={30} cy={40} rx={34} ry={22} fill="#FFE1A8" opacity={glow} />
      {la > 0 && (
        <g opacity={la}>
          <path d="M 70 60 Q 200 140 280 150" fill="none" stroke={P.line} strokeWidth={4} strokeDasharray="10 10" />
          <rect x={270} y={120} width={250} height={70} rx={16} fill="#FFF6EE" stroke={P.line} strokeWidth={5} />
          <text x={395} y={168} textAnchor="middle" fontFamily={ROUND} fontWeight={700} fontSize={40} fill={P.coral}>{label}</text>
        </g>
      )}
    </g>
  );
};

/** Paper MRI ring. */
export const MRI: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} style={{ filter: paper }}>
    <rect x={-420} y={120} width={840} height={40} rx={18} fill="#E9DCE3" stroke={P.line} strokeWidth={6} />
    <circle cx={180} cy={0} r={250} fill="#F3E7EC" stroke={P.line} strokeWidth={7} />
    <circle cx={180} cy={0} r={150} fill="#D9C3CE" stroke={P.line} strokeWidth={6} />
    <circle cx={180} cy={0} r={120} fill="#3A1E2C" opacity={0.85} />
  </g>
);

/** Paper card with a number; flip from front to "?". */
export const NumCard: React.FC<{ x: number; y: number; n: string; at: number; rot?: number; hot?: number; flip?: number }> = ({ x, y, n, at, rot = 0, hot = 0, flip = 0 }) => {
  const f = useCurrentFrame();
  const a = appear(f, at, 12);
  if (a <= 0) return null;
  const sx = Math.cos(flip * Math.PI);
  const back = flip > 0.5;
  return (
    <div style={{
      position: "absolute", left: x, top: y + (1 - a) * 60, width: 210, height: 290, borderRadius: 22, opacity: a,
      transform: `rotate(${rot}deg) scaleX(${Math.abs(sx) < 0.02 ? 0.02 : Math.abs(sx)})`,
      background: back ? P.coral : "#FFF6EE", border: `6px solid ${P.line}`, filter: paper,
      boxShadow: hot ? `0 0 ${60 * hot}px rgba(255,217,168,${hot})` : undefined,
      display: "flex", alignItems: "center", justifyContent: "center",
      fontFamily: ROUND, fontWeight: 700, fontSize: 170, color: back ? "#FFF6EE" : P.plum,
    }}>{back ? "?" : n}</div>
  );
};

/** Big on-screen phrase (the "loud" line). */
export const BigLine: React.FC<{ text: string; at: number; x?: number; y?: number; size?: number; color?: string; hand?: boolean }> = ({ text, at, x = 0, y = 760, size = 96, color = "#FFF6EE", hand }) => {
  const f = useCurrentFrame();
  const a = appear(f, at, 14);
  if (a <= 0) return null;
  return (
    <div style={{
      position: "absolute", left: x, top: y, width: 1920, textAlign: "center", opacity: a, transform: `translateY(${(1 - a) * 24}px) rotate(-1.5deg)`,
      fontFamily: hand ? HAND : ROUND, fontWeight: 700, fontSize: size, color, WebkitTextStroke: `10px ${P.plum}`, paintOrder: "stroke fill",
    }}>{text}</div>
  );
};

/** Paper bed (side view), sitting point at (x, y). */
export const Bed: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} style={{ filter: paper }}>
    <rect x={-380} y={-20} width={760} height={120} rx={26} fill="#F4D6C8" stroke={P.line} strokeWidth={6} />
    <rect x={-400} y={90} width={800} height={50} rx={14} fill="#B85A58" stroke={P.line} strokeWidth={6} />
    <rect x={-420} y={-200} width={60} height={340} rx={20} fill="#B85A58" stroke={P.line} strokeWidth={6} />
    <rect x={-350} y={-80} width={170} height={70} rx={30} fill="#FFF6EE" stroke={P.line} strokeWidth={5} />
    <path d="M -100 -20 Q 120 -50 380 -20 L 380 40 Q 120 20 -100 40 Z" fill={P.coral} opacity={0.8} stroke={P.line} strokeWidth={5} />
  </g>
);

/** Paper window with a sunset. */
export const Window: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} style={{ filter: paper }}>
    <rect x={-170} y={-220} width={340} height={380} rx={20} fill="#FFF6EE" stroke={P.line} strokeWidth={7} />
    <defs><linearGradient id="winsky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor="#3A1E2C" /><stop offset="0.7" stopColor="#B4575E" /><stop offset="1" stopColor="#F2A07E" /></linearGradient></defs>
    <rect x={-145} y={-195} width={290} height={330} rx={10} fill="url(#winsky)" />
    <circle cx={40} cy={110} r={44} fill="#FFE3C4" />
    <path d="M -145 120 Q -40 80 40 115 Q 100 140 145 100 L 145 135 L -145 135 Z" fill="#6E3448" />
    <path d="M 0 -195 L 0 135 M -145 -30 L 145 -30" stroke="#FFF6EE" strokeWidth={10} />
    {[[-90, -150], [70, -120], [-40, -90], [100, -170]].map(([sx, sy], i) => <circle key={i} cx={sx} cy={sy} r={3} fill="#FFF1E4" />)}
  </g>
);

/** Torn-paper wipe between scenes. p: 0..1 */
export const PaperWipe: React.FC<{ p: number }> = ({ p }) => {
  if (p <= 0 || p >= 1) return null;
  // sheet 2100px wide: fully covers the frame at p=0.5 (switch scenes there), gone at p=1
  const x = interpolate(p, [0, 1], [-100, 4100]);
  let d = `M ${x - 2100} 0 L ${x} 0`;
  for (let yy = 0; yy <= 1080; yy += 60) d += ` L ${x + ((yy / 60) % 2 ? 30 : -20)} ${yy}`;
  for (let yy = 1080; yy >= 0; yy -= 60) d += ` L ${x - 2100 + ((yy / 60) % 2 ? -26 : 18)} ${yy}`;
  d += " Z";
  return (
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
      <path d={d} fill="#F4D6C8" stroke={P.line} strokeWidth={5} style={{ filter: "drop-shadow(14px 0 8px rgba(58,30,44,0.4))" }} />
    </svg>
  );
};
