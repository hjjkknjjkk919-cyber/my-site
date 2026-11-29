import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import WORDS from "../../data/v2_words.json";
import LINES from "../../data/v2_lines.json";
import { fIt, fNorm } from "./RobloxPrice";
import { SCENES_V2, FX_V2, POPUPS_V2 } from "./scenesV2";

/* ══ «Ценник над головой» v2 (out/price_tag_v2.mp4): 1080×1920, 30 fps, 16 сцен = 16 фраз (scripts/price_v2_audio.py).
   Сцена N начинается со своей фразы; ролик обрывается ровно в конце дорожки (без чёрного хвоста). ══ */
const L = LINES as { starts: number[]; total: number };
export const V2_FRAMES = Math.round(L.total * 30);
export const V2_B = [...L.starts.map((t, i) => (i === 0 ? 0 : Math.round(t * 30))), V2_FRAMES];
export const CARD_AT = 124; // локальный кадр сцены 16, с которого — чёрная карточка «ПРОДАНО»

type Wd = { word: string; start: number; end: number; line: number };
const WL = WORDS as Wd[];
const COLORS = ["#FFFFFF", "#FFD60A", "#00F5D4"];
const clean = (w: string) => w.replace(/[.,!?…:;«»"—]/g, "").replace(/-$/, "").toUpperCase();

const Subs = ({ frame }: { frame: number }) => {
  let i = -1;
  for (let j = 0; j < WL.length; j++) if (Math.round(WL[j].start * 30) <= frame) i = j;
  if (i < 0) return null;
  const w = WL[i];
  if (w.line === 15 && frame >= V2_B[15] + CARD_AT) return null; // вопрос собирается на карточке
  const next = WL[i + 1];
  const endF = next ? Math.round(next.start * 30) : Math.round(w.end * 30) + 10;
  if (frame >= endF && frame > Math.round(w.end * 30) + 8) return null;
  const age = frame - Math.round(w.start * 30);
  const dir = i % 2 ? -1 : 1;
  const x = interpolate(age, [0, 2], [dir * 35, 0], { extrapolateRight: "clamp" });
  const sc = interpolate(age, [0, 2, 4, 6], [0.85, 1.08, 0.98, 1], { extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 140, right: 140, top: 1280 - 60, height: 120, display: "flex", justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          fontFamily: fIt.fontFamily,
          fontStyle: "italic",
          fontWeight: 900,
          fontSize: 84,
          color: COLORS[i % 3],
          WebkitTextStroke: "14px #000",
          paintOrder: "stroke fill",
          textShadow: "0 8px 0 rgba(0,0,0,.9)",
          transform: `translateX(${x}px) scale(${sc})`,
          filter: age === 0 ? "url(#v2mb22)" : age === 1 ? "url(#v2mb11)" : "none",
          whiteSpace: "nowrap",
        }}
      >
        {clean(w.word)}
      </div>
    </div>
  );
};

const FxLayer = ({ frame }: { frame: number }) => (
  <>
    {FX_V2.map(([li, f0, text, color, x, y, rot], k) => {
      const a = frame - (V2_B[li] + f0);
      if (a < 0 || a > 20) return null;
      const sc = interpolate(a, [0, 3, 6], [0.3, 1.25, 1], { extrapolateRight: "clamp" });
      const op = interpolate(a, [14, 20], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      return (
        <div key={k} style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${sc})`, opacity: op, fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: text.length > 6 ? 96 : 140, color, WebkitTextStroke: "16px #000", paintOrder: "stroke fill", textShadow: `0 10px 0 #000, 0 0 36px ${color}`, whiteSpace: "nowrap" }}>
          {text}
        </div>
      );
    })}
    {POPUPS_V2.map(([li, f0, f1, title, body], k) => {
      const a = frame - (V2_B[li] + f0);
      if (a < 0 || frame >= Math.min(V2_B[li] + f1, V2_B[li + 1])) return null;
      const sc = interpolate(a, [0, 4, 7], [0.4, 1.06, 1], { extrapolateRight: "clamp" });
      return (
        <div key={k} style={{ position: "absolute", left: 150, right: 150, top: 300, transform: `scale(${sc})`, background: "rgba(20,8,10,.92)", border: "8px solid #ff3b48", borderRadius: 28, padding: "26px 34px", boxShadow: "0 0 50px rgba(255,40,60,.55)", fontFamily: fNorm.fontFamily, color: "#fff", textAlign: "center" }}>
          <div style={{ fontWeight: 900, fontSize: 54, color: "#ff4b55", marginBottom: 12 }}>{title}</div>
          <div style={{ fontWeight: 800, fontSize: 40, lineHeight: 1.2 }}>{body}</div>
        </div>
      );
    })}
  </>
);

const Card = ({ f, frame }: { f: number; frame: number }) => {
  const g = f < 8 ? (Math.floor(f / 2) % 2 ? 14 : -10) : 0;
  const sc = interpolate(f, [0, 5, 9], [1.8, 0.92, 1], { extrapolateRight: "clamp" });
  const q = WL.filter((w) => w.line === 15 && Math.round(w.start * 30) <= frame && Math.round(w.start * 30) >= V2_B[15] + CARD_AT - 4);
  return (
    <AbsoluteFill style={{ background: "#000", alignItems: "center" }}>
      <div style={{ position: "absolute", top: 640, transform: `translateX(${g}px) rotate(-6deg) scale(${sc})`, fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: 170, color: "#ff1a2a", border: "14px solid #ff1a2a", borderRadius: 30, padding: "4px 40px", textShadow: `${-g * 0.6}px 0 #00e5ff, 0 0 40px rgba(255,20,40,.7)`, boxShadow: "0 0 50px rgba(255,20,40,.5)" }}>ПРОДАНО</div>
      <div style={{ position: "absolute", top: 1000, left: 140, right: 140, textAlign: "center", fontFamily: fIt.fontFamily, fontStyle: "italic", fontWeight: 900, fontSize: 100, lineHeight: 1.12, color: "#ff2b3a", WebkitTextStroke: "10px #000", paintOrder: "stroke fill" }}>
        {q.map((w) => clean(w.word)).join(" ")}
        {q.length >= 4 ? "?" : ""}
      </div>
    </AbsoluteFill>
  );
};

export const PriceTagV2 = () => {
  const frame = useCurrentFrame();
  const [handle] = useState(() => delayRender("fonts"));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    Promise.all([fNorm.waitUntilDone(), fIt.waitUntilDone(), document.fonts.load(`900 120px ${fNorm.fontFamily}`)]).then(() => {
      setReady(true);
      continueRender(handle);
    });
  }, [handle]);
  let si = 0;
  for (let k = 0; k < 16; k++) if (frame >= V2_B[k]) si = k;
  const local = frame - V2_B[si];
  const d = V2_B[si + 1] - V2_B[si];
  const card = si === 15 && local >= CARD_AT;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id="v2mb22" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="22 0" />
        </filter>
        <filter id="v2mb11" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="11 0" />
        </filter>
      </svg>
      {ready && !card && (
        <ThreeCanvas width={1080} height={1920} shadows dpr={1} gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.15, preserveDrawingBuffer: true }}>
          {SCENES_V2[si](local, d)}
        </ThreeCanvas>
      )}
      {card && <Card f={local - CARD_AT} frame={frame} />}
      <FxLayer frame={frame} />
      <Subs frame={frame} />
      <Audio src={staticFile("price_v2/audio_mix.wav")} />
    </AbsoluteFill>
  );
};
