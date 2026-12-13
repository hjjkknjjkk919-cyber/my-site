import React from "react";
import { AbsoluteFill, Audio, interpolate, staticFile, useCurrentFrame } from "remotion";
import { LINES, HAS_VOICE } from "./ep1Timings";
import { Figure } from "./Figure";
import { PeachLayers } from "./Layers";
import { BigLine, Bed, MRI, NumCard, PaperBrain, PaperWipe, PhoneChat, Window, appear } from "./Props";
import { P, ROUND } from "./theme";

const FPS = 30;
const fr = (s: number) => Math.round(s * FPS);
/** Hook = script lines 0..7. Scene k starts at line k. */
const START = LINES.slice(0, 8).map((l) => fr(l.start));
const END = LINES.slice(0, 8).map((l) => fr(l.end));
export const EP1_HOOK_FRAMES = END[7] + fr(1.2);
const WIPES = [1, 4, 6]; // scene indices that enter with a torn-paper wipe

const Tag: React.FC<{ x: number; y: number; text: string; at: number; rot?: number; dark?: boolean }> = ({ x, y, text, at, rot = -3, dark }) => {
  const f = useCurrentFrame();
  const a = appear(f, at, 10);
  if (a <= 0) return null;
  return (
    <div style={{
      position: "absolute", left: x, top: y, opacity: a, transform: `rotate(${rot}deg) scale(${0.9 + 0.1 * a})`,
      padding: "12px 24px", borderRadius: 18, background: dark ? P.plum : "#FFF6EE", color: dark ? "#FFF6EE" : P.plum,
      border: `5px solid ${P.line}`, fontFamily: ROUND, fontWeight: 700, fontSize: 40, boxShadow: "8px 10px 0 rgba(58,30,44,0.28)",
    }}>{text}</div>
  );
};

const Scene: React.FC<{ k: number; children: (lf: number, len: number) => React.ReactNode }> = ({ k, children }) => {
  const f = useCurrentFrame();
  const a = START[k] - (WIPES.includes(k) ? 0 : 8);
  const b = k < 7 ? START[k + 1] : EP1_HOOK_FRAMES;
  if (f < a - 1 || f > b + 8) return null;
  const fadeIn = WIPES.includes(k) ? 1 : interpolate(f, [a, a + 8], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lf = f - START[k];
  const push = 1 + 0.05 * Math.min(1, Math.max(0, lf / (b - START[k])));
  return (
    <AbsoluteFill style={{ opacity: fadeIn, transform: `scale(${push})` }}>
      {children(lf, b - START[k])}
    </AbsoluteFill>
  );
};

export const EllaEp1Hook: React.FC = () => {
  const f = useCurrentFrame();
  const t = f * 0.6;
  const wipe = WIPES.map((k) => interpolate(f, [START[k] - 10, START[k] + 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const L = (k: number) => END[k] - START[k];
  return (
    <AbsoluteFill style={{ background: P.skyA }}>
      {HAS_VOICE && <Audio src={staticFile("audio/ella/ep1/voice.mp3")} endAt={EP1_HOOK_FRAMES} />}

      {/* 0 — three long messages, one «ok» */}
      <Scene k={0}>{(lf) => (
        <>
          <PeachLayers w={1920} h={1080} id="s0" t={t} dusk />
          <PhoneChat x={330} y={80} title="Andrés" typingAt={L(0) - 60} msgs={[
            ["out", "Oye, lo de ayer me dolió.", 8],
            ["out", "No quiero pelear. Solo quiero que entiendas por qué.", 30],
            ["out", "Para mí sí importa, ¿me explicas qué pasó?", 52],
            ["in", "ok", L(0) - 22],
          ]} />
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <Figure id="v0" kind="f" x={1400} y={900} s={1.5} holdL="phone" armL={[-6, 105, 95]} look={[0, 1]} smile={lf > L(0) - 22 ? -0.3 : 0.2} brows={lf > L(0) - 22 ? -1 : 0} screenGlow={1} />
          </svg>
        </>
      )}</Scene>

      {/* 1 — Helen Fisher's scanner, photo of the ex */}
      <Scene k={1}>{(lf) => (
        <>
          <PeachLayers w={1920} h={1080} id="s1" t={t} />
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <g transform="translate(860 610) rotate(90)">
              <Figure id="v1" kind="f" x={0} y={0} s={0.9} lid={0.2} smile={0} />
            </g>
            <MRI x={1080} y={560} s={1} />
            <g opacity={appear(lf + START[1], START[1] + 40, 14)} style={{ filter: "drop-shadow(8px 10px 0 rgba(58,30,44,0.28))" }}>
              <rect x={250} y={150} width={340} height={300} rx={20} fill={P.plum} stroke={P.line} strokeWidth={6} />
              <rect x={272} y={172} width={296} height={220} rx={10} fill="#E9DCE3" />
              <circle cx={420} cy={250} r={46} fill={P.shirt} stroke={P.line} strokeWidth={5} />
              <path d="M 340 392 Q 420 300 500 392 Z" fill={P.shirt} stroke={P.line} strokeWidth={5} />
              <text x={420} y={432} textAnchor="middle" fontFamily={ROUND} fontWeight={700} fontSize={34} fill="#FFF6EE">tu ex</text>
            </g>
          </svg>
          <Tag x={1290} y={110} text="Helen Fisher · 2010" at={START[1] + 8} rot={3} />
        </>
      )}</Scene>

      {/* 2 — the same zone as cocaine */}
      <Scene k={2}>{(lf) => (
        <>
          <PeachLayers w={1920} h={1080} id="s2" t={t} dusk />
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <PaperBrain x={860} y={470} s={1.35} glow={interpolate(lf, [10, 40], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} label="cocaína" labelAt={START[2] + Math.round(L(2) * 0.55)} />
          </svg>
        </>
      )}</Scene>

      {/* 3 — «tonta no eres»: reward that arrives now and then */}
      <Scene k={3}>{(lf, len) => {
        const blink = Math.floor(lf / 23) % 3 === 0 ? 1 : 0.1;
        return (
          <>
            <PeachLayers w={1920} h={1080} id="s3" t={t} />
            <svg width={1920} height={1080} style={{ position: "absolute" }}>
              <Figure id="v3" kind="f" x={960} y={1010} s={1.55} smile={0.5} look={[1, -1]} blush={0.8} />
              <PaperBrain x={1330} y={260} s={0.42} glow={blink} />
            </svg>
            <BigLine text="Tonta no eres." at={START[3] + Math.round(len * 0.45)} y={150} size={120} />
          </>
        );
      }}</Scene>

      {/* 4 — «no te voy a decir déjalo» */}
      <Scene k={4}>{(lf) => {
        const strike = interpolate(lf, [40, 62], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return (
          <>
            <PeachLayers w={1920} h={1080} id="s4" t={t} dusk />
            <svg width={1920} height={1080} style={{ position: "absolute" }}>
              <Window x={1480} y={420} s={1} />
              <Bed x={560} y={800} s={1} />
              <Figure id="v4" kind="f" x={1080} y={960} s={1.4} holdL="phone" armL={[-6, 105, 95]} look={[lf > 70 ? -1 : 0, lf > 70 ? 0 : 1]} smile={0.4} screenGlow={0.6} />
              <g transform="translate(300 170) rotate(-6)" opacity={appear(lf + START[4], START[4] + 12, 10)} style={{ filter: "drop-shadow(8px 10px 0 rgba(58,30,44,0.28))" }}>
                <rect x={0} y={0} width={420} height={200} rx={10} fill="#FFF3C9" stroke={P.line} strokeWidth={6} />
                <text x={210} y={130} textAnchor="middle" fontFamily={ROUND} fontWeight={700} fontSize={84} fill={P.plum}>«Déjalo»</text>
                <path d={`M 30 105 L ${30 + 360 * strike} ${105 - 20 * strike}`} stroke={P.coral} strokeWidth={16} strokeLinecap="round" />
              </g>
            </svg>
          </>
        );
      }}</Scene>

      {/* 5 — five cards, the 4th flips to «?» */}
      <Scene k={5}>{(lf, len) => {
        const fl = interpolate(lf, [len * 0.45, len * 0.45 + 14], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        return (
          <>
            <PeachLayers w={1920} h={1080} id="s5" t={t} />
            {["1", "2", "3", "4", "5"].map((n, i) => (
              <NumCard key={n} x={300 + i * 270} y={360 + Math.abs(i - 2) * 26} n={n} at={START[5] + i * 6} rot={(i - 2) * 5} flip={i === 3 ? fl : 0} hot={i === 3 ? fl : 0} />
            ))}
            <Tag x={1180} y={130} text="la 4 casi nadie la nota" at={START[5] + Math.round(len * 0.45)} rot={4} dark />
          </>
        );
      }}</Scene>

      {/* 6 — 15 years married, still watching */}
      <Scene k={6}>{(lf) => (
        <>
          <PeachLayers w={1920} h={1080} id="s6" t={t} />
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <Figure id="v6" kind="f" x={960} y={1000} s={1.5} hairColor="#CFC6CC" glasses holdL="popcorn" armL={[-6, 105, 95]} smile={1} blush={1} look={[0.6, 0]} mouthOpen={Math.max(0, Math.sin(lf / 4)) * 0.6} />
            {[0, 1, 2, 3, 4].map((k) => {
              const ph = ((lf + k * 13) % 40) / 40;
              return <circle key={k} cx={830 + k * 22 + ph * (k - 2) * 30} cy={640 - ph * 160} r={11} fill="#FFF3C9" stroke={P.line} strokeWidth={2.5} opacity={1 - ph} />;
            })}
          </svg>
          <Tag x={1240} y={240} text="15 años casada" at={START[6] + 6} rot={5} />
        </>
      )}</Scene>

      {/* 7 — open loop: what Vale did that night */}
      <Scene k={7}>{(lf, len) => (
        <>
          <PeachLayers w={1920} h={1080} id="s7" t={t} dusk dark={0.25} />
          <svg width={1920} height={1080} style={{ position: "absolute" }}>
            <Figure id="v7" kind="f" x={760} y={980} s={1.5} holdL="phone" armL={[-6, 105, 95]} look={[0, 1]} smile={0} screenGlow={1} />
          </svg>
          <Tag x={1100} y={300} text="Vale · 23:40" at={START[7] + 6} rot={-4} dark />
          <BigLine text="Al final te cuento qué hizo." at={START[7] + Math.round(len * 0.35)} x={380} y={470} size={92} hand />
        </>
      )}</Scene>

      {wipe.map((p, i) => <PaperWipe key={i} p={p} />)}
    </AbsoluteFill>
  );
};
