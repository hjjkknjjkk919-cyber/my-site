import React from "react";
import { AbsoluteFill, Img, random, staticFile, useCurrentFrame } from "remotion";
import { loadFont } from "@remotion/google-fonts/RussoOne";

/** Переходы между кадрами (вместо белой вспышки). x — секунды от склейки: <0 до неё, >0 после. */
export type TransKind = "black" | "vhs" | "rewind" | "burn";
export const TRANS_LABEL: Record<TransKind, string> = { black: "1 · ЗАТЕМНЕНИЕ", vhs: "2 · VHS-СРЫВ", rewind: "3 · ПЕРЕМОТКА", burn: "4 · ОЖОГ ПЛЁНКИ" };
export const TRANS_SPAN: Record<TransKind, number> = { black: 0.22, vhs: 0.28, rewind: 0.32, burn: 0.3 };
const clamp = (v: number, a = 0, b = 1) => Math.min(b, Math.max(a, v));

export const transFx = (kind: TransKind, x: number, seed: number, w = 1080, h = 1920): { wrap: React.CSSProperties; filter: string; over: React.ReactNode } => {
  const span = TRANS_SPAN[kind];
  const k = clamp(1 - Math.abs(x) / span);
  if (k <= 0) return { wrap: {}, filter: "", over: null };
  const n = Math.floor((x + 100) * 30);
  if (kind === "black") return { wrap: {}, filter: "", over: <AbsoluteFill style={{ background: "#050506", opacity: Math.pow(k, 0.7) }} /> };
  if (kind === "vhs") {
    const jx = (random(`vj${seed}${n}`) - 0.5) * 120 * k;
    const bands = Array.from({ length: 7 }, (_, i) => ({ y: random(`vy${seed}${n}${i}`) * h, hh: 6 + random(`vb${seed}${n}${i}`) * 60 * k, dx: (random(`vx${seed}${n}${i}`) - 0.5) * 160 * k, o: 0.25 + random(`vo${seed}${n}${i}`) * 0.5 }));
    return {
      wrap: { transform: `translateX(${jx}px) skewX(${(random(`vs${seed}${n}`) - 0.5) * 8 * k}deg)` },
      filter: `contrast(${1 + 0.45 * k}) saturate(${1 + 0.9 * k}) hue-rotate(${(random(`vh${seed}${n}`) - 0.5) * 50 * k}deg)`,
      over: (
        <AbsoluteFill style={{ overflow: "hidden" }}>
          {bands.map((b, i) => (
            <div key={i} style={{ position: "absolute", left: b.dx, top: b.y, width: w, height: b.hh, opacity: b.o * k, background: i % 2 ? "repeating-linear-gradient(90deg,#ddd 0 3px,#333 3px 7px,#999 7px 9px)" : "rgba(10,10,12,.85)", mixBlendMode: i % 2 ? "screen" : "normal" }} />
          ))}
          <AbsoluteFill style={{ boxShadow: `inset ${14 * k}px 0 0 rgba(255,40,40,.35), inset ${-14 * k}px 0 0 rgba(40,200,255,.35)` }} />
        </AbsoluteFill>
      ),
    };
  }
  if (kind === "rewind") {
    // кадр «прокручивается» вверх с размытием, по нему бежит светлая полоса трекинга
    const dy = (x < 0 ? -1 : 1) * (1 - k) * 0 + (x / span) * h * 0.18 * k;
    const band = ((x / span + 1) / 2) * (h + 300) - 150;
    return {
      wrap: { transform: `translateY(${-dy}px) scaleY(${1 + 0.06 * k})` },
      filter: `blur(${2.5 * k}px) brightness(${1 - 0.25 * k})`,
      over: (
        <AbsoluteFill style={{ overflow: "hidden" }}>
          <div style={{ position: "absolute", left: 0, top: band, width: w, height: 110, background: "linear-gradient(180deg, transparent, rgba(230,230,220,.55) 45%, rgba(255,255,255,.75) 50%, rgba(230,230,220,.55) 55%, transparent)", opacity: k }} />
          <AbsoluteFill style={{ background: "repeating-linear-gradient(0deg, rgba(0,0,0,.25) 0 3px, transparent 3px 9px)", opacity: k }} />
          <div style={{ position: "absolute", left: w * 0.07, top: h * 0.2, fontFamily: RUSSO, fontSize: w * 0.06, color: "#e9f0e0", opacity: k, letterSpacing: 4, textShadow: "0 0 10px rgba(180,255,180,.6)" }}>{x < 0 ? "◀◀" : "▶ PLAY"}</div>
        </AbsoluteFill>
      ),
    };
  }
  // burn: тёплый ожог плёнки, пик на склейке
  const cx = 20 + random(`bx${seed}`) * 60, cy = 20 + random(`by${seed}`) * 60;
  return {
    wrap: {},
    filter: `brightness(${1 + 0.35 * k}) sepia(${0.45 * k})`,
    over: (
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at ${cx}% ${cy}%, rgba(255,250,220,${0.95 * k * k}) 0%, rgba(255,150,50,${0.85 * k}) 22%, rgba(190,40,20,${0.6 * k}) 48%, rgba(40,5,0,${0.35 * k}) 75%, transparent 100%)`, mixBlendMode: "screen" }} />
    ),
  };
};

const { fontFamily: RUSSO } = loadFont("normal", { weights: ["400"], subsets: ["latin", "cyrillic"] });

/** Демо 2×2: одна склейка (гаражи → фойе) четырьмя переходами. */
export const TransDemo: React.FC = () => {
  const f = useCurrentFrame();
  const x = (f - 45) / 30; // склейка на 1.5 с
  const kinds: TransKind[] = ["black", "vhs", "rewind", "burn"];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {kinds.map((kd, i) => {
        const fx = transFx(kd, x, 3, 540, 960);
        return (
          <div key={kd} style={{ position: "absolute", left: (i % 2) * 540, top: Math.floor(i / 2) * 960, width: 540, height: 960, overflow: "hidden", outline: "3px solid #000" }}>
            <div style={{ position: "absolute", inset: 0, ...fx.wrap, filter: fx.filter || undefined }}>
              <Img src={staticFile(x < 0 ? "seans_demo/a.jpg" : "seans_demo/b.jpg")} style={{ width: 540, height: 960 }} />
            </div>
            {fx.over}
            <div style={{ position: "absolute", left: 14, bottom: 18, fontFamily: RUSSO, fontSize: 34, color: "#121212", background: "#ffcf4a", padding: "4px 14px" }}>{TRANS_LABEL[kd]}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};
