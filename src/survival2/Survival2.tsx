import React from "react";
import { AbsoluteFill, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import { S2_BEATS, S2_FRAMES } from "./beats";
import { DarkSpotlightBg, NotebookPaperBg } from "../components/art/Backgrounds";
import { Subtitles, TopBadge, makeChunks, FONT } from "../components/art/UI";
import { P, seg } from "../components/art/common";
import * as S from "./scenes2";
export { S2_FRAMES };
const pad = (n: number) => String(n).padStart(2, "0");
const SCENES = [S.S1, S.S2, S.S3, S.S4, S.S5, S.S6, S.S7, S.S8, S.S9, S.S10, S.S11, S.S12, S.S13, S.S14, S.S15, S.S16];
const PAPER = new Set([4, 5, 8, 10, 12]);
/** Утверждённые длины битов (под которые нарисованы и утверждены картинки). После переозвучки (Сергей Лебедев)
 *  время сцены растягивается: sceneT = t · APPROVED_LEN / len — те же кадры, в том же порядке, чуть дольше. */
const APPROVED_LEN = [5.05, 4.43, 2.07, 8.99, 7.04, 7.62, 8.1, 9.37, 5.31, 10.81, 3.54, 12.63, 4.69, 3.78, 4.38, 5.07, 6.5];
const FINALE_DUR = 4.06; // озвучка бита 17, под которую выставлен вопрос финала
const TONE: Record<number, "dawn" | "heat" | "fire" | "night" | "black"> = { 1: "dawn", 2: "heat", 3: "heat", 6: "heat", 7: "heat", 9: "fire", 11: "heat", 13: "fire", 14: "night", 15: "night", 16: "night", 17: "black" };
const Q = "НАЖАТЬ КНОПКУ И ПОТЕРЯТЬ МИЛЛИОН ИЛИ ПЕРЕЖИТЬ УКУС ГАДЮКИ ДО УТРА БЕЗ ВРАЧЕЙ?".split(" ");
const Finale: React.FC<{ t: number }> = ({ t }) => {
  const n = Math.floor(seg(t, 0.3, 3.6, 0, Q.length + 0.999)); // весь вопрос к 4.0 с бита (≙ 87500 ms)
  return (
    <AbsoluteFill>
      <div style={{ position: "absolute", left: 100, right: 100, top: 780, transform: "translateY(-50%)", textAlign: "center", fontFamily: FONT, fontWeight: 900, fontSize: 64, letterSpacing: -1, lineHeight: 1.15, color: P.white, textTransform: "uppercase" }}>
        {Q.slice(0, n).map((w, i) => (
          <span key={i} style={{ color: i >= 3 && i <= 4 ? P.red : P.white }}>{w} </span>
        ))}
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1110, display: "flex", justifyContent: "center", opacity: seg(t, 3.9, 4.15), transform: `scale(${1.3 - 0.3 * seg(t, 3.9, 4.15)})` }}>
        <div style={{ fontFamily: FONT, fontWeight: 700, fontSize: 44, color: P.white, background: P.graphite, border: `3px solid ${P.ink}`, borderRadius: 12, padding: "10px 30px", letterSpacing: 2 }}>ЧАСТЬ 2 — СКОРО</div>
      </div>
    </AbsoluteFill>
  );
};
const Beat: React.FC<{ i: number }> = ({ i }) => {
  const b = S2_BEATS[i];
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps, k = t / b.len;
  const n = b.n;
  const paper = PAPER.has(n);
  const Scene = n === 17 ? null : SCENES[i];
  const chunks = React.useMemo(() => makeChunks(b.text, b.dur), [b]);
  const sl = APPROVED_LEN[i], st = (t * sl) / b.len;
  const fade = n === 17 ? 1 - seg(t, 0, 0.7) : 0; // затухание из предыдущей сцены в чёрный
  return (
    <AbsoluteFill>
      {paper ? <NotebookPaperBg /> : <DarkSpotlightBg tone={TONE[n] ?? "heat"} t={t} />}
      {Scene && <Scene t={st} k={k} len={sl} />}
      {n === 17 && <S.S17 t={st} k={k} len={sl} />}
      {n === 17 && <Finale t={(t * FINALE_DUR) / b.dur} />}
      {n !== 17 && <TopBadge text={b.badge} f={f} paper={paper} />}
      {n !== 17 && <Subtitles chunks={chunks} t={t} hotColor={P.red} />}
      <Audio src={staticFile(`audio/survival2/b${pad(n)}.mp3`)} />
    </AbsoluteFill>
  );
};
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", mixBlendMode: "overlay", opacity: 0.06 * 4 }}>
      <svg viewBox="0 0 1080 1920" width={1080} height={1920}>
        <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={Math.floor(f / 2)} /><feColorMatrix type="saturate" values="0" /></filter>
        <rect width={1080} height={1920} filter="url(#grain)" opacity={0.25} />
      </svg>
    </AbsoluteFill>
  );
};
export const Survival2: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {/* фоновый дрон, полный обрыв в Бите 3 */}
      <Audio src={staticFile("audio/survival2/bed.mp3")} loop volume={(fr) => { const a = Math.round(S2_BEATS[2].start * 30), e = Math.round((S2_BEATS[2].start + S2_BEATS[2].len) * 30); return fr >= a && fr < e ? 0 : n17(fr); }} />
      {S2_BEATS.map((b, i) => (
        <Sequence key={b.n} from={Math.round(b.start * 30)} durationInFrames={Math.round(b.len * 30) + 1}>
          <Beat i={i} />
        </Sequence>
      ))}
      <Grain />
      <Sequence from={0} durationInFrames={60}><Audio src={staticFile("audio/survival2/boat.mp3")} volume={0.7} /></Sequence>
      <Sequence from={Math.round(S2_BEATS[2].start * 30)} durationInFrames={40}><Audio src={staticFile("audio/survival2/impact.mp3")} volume={0.9} /></Sequence>
      <Sequence from={Math.round((S2_BEATS[13].start + 0.6) * 30)} durationInFrames={120}><Audio src={staticFile("audio/survival2/thunder.mp3")} volume={0.8} /></Sequence>
      <Sequence from={Math.round(S2_BEATS[15].start * 30)} durationInFrames={Math.round(S2_BEATS[15].len * 30) + 60}><Audio src={staticFile("audio/survival2/heart.mp3")} loop volume={0.7} /></Sequence>
    </AbsoluteFill>
  );
};
const n17 = (fr: number) => 0.28;
