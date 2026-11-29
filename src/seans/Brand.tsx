import React from "react";
import { AbsoluteFill, random } from "remotion";
import { loadFont } from "@remotion/google-fonts/RussoOne";
import { Figure, Shade } from "./Chars";

/** Аватар и баннер канала «Асфальт» (герои серии «Сеанс в восемь»). Стиль: выцветший плоский вектор, зерно. */
const { fontFamily: RUSSO } = loadFont("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] });
const T = 3.2; // фиксированное время для поз/дыхания

const Grain = ({ w, h, o = 0.25 }: { w: number; h: number; o?: number }) => (
  <svg width={w} height={h} style={{ position: "absolute", mixBlendMode: "overlay", opacity: o }}>
    <filter id="bgr">
      <feTurbulence type="fractalNoise" baseFrequency="0.8" numOctaves={2} seed={7} />
      <feColorMatrix type="saturate" values="0" />
    </filter>
    <rect width={w} height={h} filter="url(#bgr)" />
  </svg>
);

const BootTag = ({ x, y, s = 1, rot = 0 }: { x: number; y: number; s?: number; rot?: number }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`} fill="#a3342b">
    <path d="M0 0 L110 0 Q136 4 132 32 L56 44 L52 170 L0 170 L4 40 Z" />
    {[10, 40, 70, 100].map((dx, i) => <rect key={i} x={dx} y={0} width={6} height={30 + random(`bt${i}`) * 50} rx={3} transform="scale(1 -1)" />)}
    {[12, 44, 90].map((dx, i) => <rect key={`d${i}`} x={dx} y={168} width={6} height={20 + random(`bd${i}`) * 40} rx={3} />)}
  </g>
);

const Panel = ({ x, w, h, base, seed, wall = "#3a404a" }: { x: number; w: number; h: number; base: number; seed: string; wall?: string }) => {
  const cols = Math.floor(w / 46), rows = Math.floor(h / 54);
  return (
    <g>
      <rect x={x} y={base - h} width={w} height={h} fill={wall} />
      {Array.from({ length: cols * rows }, (_, i) => {
        const c = i % cols, r = Math.floor(i / cols);
        const on = random(`${seed}${i}`) < 0.33;
        return <rect key={i} x={x + 12 + c * 46} y={base - h + 14 + r * 54} width={22} height={28} fill={on ? "#e3bf72" : "#262b33"} opacity={on ? 0.9 : 1} />;
      })}
    </g>
  );
};

// ── Аватар 1080×1080 (читается в круге) ──────────────────────────
export const AsfaltAvatar: React.FC = () => (
  <AbsoluteFill style={{ background: "#1c2230" }}>
    <AbsoluteFill style={{ filter: "saturate(0.75) sepia(0.15) contrast(0.96)" }}>
      <svg width={1080} height={1080}>
        <defs>
          <radialGradient id="avbg" cx="50%" cy="38%" r="70%">
            <stop offset="0" stopColor="#c9a35c" />
            <stop offset="0.55" stopColor="#7a5a3e" />
            <stop offset="1" stopColor="#2a2622" />
          </radialGradient>
        </defs>
        <rect width={1080} height={1080} fill="url(#avbg)" />
        {/* кирпичная стена гаража */}
        {Array.from({ length: 14 }, (_, r) =>
          Array.from({ length: 9 }, (_, c) => (
            <rect key={`${r}_${c}`} x={c * 130 - (r % 2) * 65} y={r * 70} width={124} height={64} fill="none" stroke="#3b2b26" strokeWidth={3} opacity={0.18} />
          )),
        )}
        <BootTag x={40} y={190} s={1.3} rot={-8} />
        <Figure who="kuz" t={T} x={860} y={1640} h={1500} pose={{ rSh: 10, rEl: 60, rShape: "grip" }} rItem="broom" look={[-0.8, 0.2]} eyes={0.55} />
        <Figure who="sasha" t={T} x={510} y={2350} h={2050} pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" }} look={[0.25, 0]} eyes={0.6} />
      </svg>
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 50%, transparent 55%, rgba(10,10,12,.55) 72%)" }} />
    <Grain w={1080} h={1080} o={0.22} />
  </AbsoluteFill>
);

// ── Баннер YouTube 2560×1440 (безопасная зона 1546×423 в центре) ─
export const AsfaltBanner: React.FC = () => {
  const W = 2560, H = 1440, base = 1060;
  return (
    <AbsoluteFill style={{ background: "#1c2230" }}>
      <AbsoluteFill style={{ filter: "saturate(0.72) sepia(0.18) contrast(0.95)" }}>
        <svg width={W} height={H}>
          <defs>
            <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#262d3d" />
              <stop offset="0.55" stopColor="#5b5f6a" />
              <stop offset="0.8" stopColor="#c08a55" />
            </linearGradient>
          </defs>
          <rect width={W} height={H} fill="url(#sky)" />
          {/* дальний берег: завод с трубами */}
          <rect x={150} y={base - 300} width={560} height={300} fill="#3a3436" />
          {[220, 340, 460].map((x, i) => (
            <g key={x}>
              <rect x={x} y={base - 700} width={46} height={400} fill={i % 2 ? "#5a4a46" : "#6e4a40"} />
              {[0, 1, 2].map((k) => <circle key={k} cx={x + 23 + k * 60} cy={base - 740 - k * 70} r={40 + k * 25} fill="#7d7f86" opacity={0.5 - k * 0.12} />)}
            </g>
          ))}
          <Panel x={760} w={420} h={520} base={base} seed="a" />
          <Panel x={1900} w={380} h={600} base={base} seed="b" wall="#424852" />
          <Panel x={2290} w={300} h={420} base={base} seed="c" />
          <Panel x={-40} w={200} h={460} base={base} seed="d" wall="#424852" />
          {/* Волга и мост */}
          <rect x={0} y={base} width={W} height={60} fill="#3f525a" />
          {Array.from({ length: 30 }, (_, i) => <rect key={i} x={i * 90 + (i % 3) * 20} y={base + 18 + (i % 4) * 10} width={40} height={4} fill="#e3bf72" opacity={0.35} />)}
          <rect x={0} y={base - 70} width={W} height={18} fill="#2c3038" />
          {Array.from({ length: 22 }, (_, i) => <rect key={i} x={i * 120} y={base - 52} width={14} height={52} fill="#2c3038" />)}
          {/* ближний план: гаражи */}
          <rect x={0} y={base + 60} width={W} height={H - base - 60} fill="#4a4741" />
          {["#6e4f45", "#4f5c4a", "#4b5764", "#665c4b", "#6e4f45", "#4f5c4a", "#4b5764", "#665c4b", "#6e4f45", "#4b5764"].map((c, i) => (
            <g key={i}>
              <rect x={i * 260} y={base + 10} width={250} height={240} fill={c} />
              <rect x={i * 260 - 6} y={base} width={262} height={18} fill="#2f2e2a" />
              <rect x={i * 260 + 18} y={base + 50} width={100} height={200} fill="#2f2e2a" opacity={0.5} />
              <rect x={i * 260 + 132} y={base + 50} width={100} height={200} fill="#2f2e2a" opacity={0.35} />
            </g>
          ))}
          <BootTag x={1190} y={base + 62} s={0.9} rot={-6} />
          {/* силуэты старших на краях (видны на ТВ) */}
          <Shade x={300} y={1340} h={520} t={T} seed={1} cap />
          <Shade x={430} y={1360} h={560} t={T} seed={2} />
          <Shade x={2180} y={1350} h={540} t={T} seed={3} />
          <Shade x={2310} y={1330} h={500} t={T} seed={4} cap />
          {/* герои: лица внутри безопасной зоны y 508..931 */}
          <Figure who="bugor" t={T} x={1975} y={1560} h={1050} pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" }} look={[-0.6, 0.2]} eyes={0.5} />
          <Figure who="kuz" t={T} x={1520} y={1640} h={1150} pose={{ rSh: 10, rEl: 60, rShape: "grip", lSh: 6, lEl: 15 }} rItem="broom" look={[0.6, 0.2]} eyes={0.55} />
          <Figure who="sasha" t={T} x={1750} y={1700} h={1250} pose={{ lSh: 10, lEl: 34, lShape: "pocket", rSh: 10, rEl: 34, rShape: "pocket" }} look={[-0.3, 0]} eyes={0.62} />
        </svg>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, transparent 50%, rgba(8,8,10,.6) 100%)" }} />
      <Grain w={W} h={H} o={0.2} />
      {/* название — внутри безопасной зоны (x 507..2053, y 508..931) */}
      <div style={{ position: "absolute", left: 525, top: 560, fontFamily: RUSSO, color: "#f4efe4" }}>
        <div style={{ fontSize: 145, lineHeight: 0.95, letterSpacing: 6, WebkitTextStroke: "10px #121212", paintOrder: "stroke fill", textShadow: "0 12px 0 rgba(0,0,0,.45)" }}>АСФАЛЬТ</div>
        <div style={{ marginTop: 26, display: "inline-block", fontSize: 40, letterSpacing: 4, color: "#121212", background: "#ffcf4a", padding: "8px 26px", borderLeft: "14px solid #a3342b" }}>МУЛЬТСЕРИАЛ · ВОЛГА, 1989</div>
        <div style={{ marginTop: 20, fontSize: 34, letterSpacing: 3, color: "#f4efe4", WebkitTextStroke: "5px #121212", paintOrder: "stroke fill" }}>районы · старшие · общак · пробеги</div>
      </div>
    </AbsoluteFill>
  );
};
