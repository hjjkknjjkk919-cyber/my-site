import { continueRender, delayRender, Easing, interpolate, staticFile } from "remotion";

// Self-hosted variable fonts (public/fonts/fuertes): renders without Google Fonts / network.
const loadLocal = (family: string, file: string, weights: string) => {
  if (typeof document === "undefined") return;
  const h = delayRender(`font ${family}`);
  const face = new FontFace(family, `url(${staticFile(`fonts/fuertes/${file}`)}) format("woff2")`, { weight: weights });
  face.load().then((f) => { document.fonts.add(f); continueRender(h); }).catch(() => continueRender(h));
};
loadLocal("GDO Caveat", "Caveat.woff2", "400 700");
loadLocal("GDO Inter", "Inter.woff2", "100 900");
export const HAND = "'GDO Caveat', cursive";
export const UI = "'GDO Inter', sans-serif";

export const C = {
  bg: "#131720",
  bgEdge: "#0B0E14",
  silver: "#CBD5E1",
  steel: "#9FB3C8",
  white: "#F1F5F9",
  gold: "#F5A623",
  void: "#090B10",
  armorA: "#2A3342",
  armorB: "#1C2330",
  skin: "#1A2130",
};

export const FPS = 30;
export const sec = (s: number) => Math.round(s * FPS);
export const SMOOTH = Easing.bezier(0.45, 0, 0.2, 1);

/** Keyframes [[seconds, value], ...] → smooth interpolation (no cartoon bounces). */
export const kf = (frame: number, keys: [number, number][]) =>
  interpolate(
    frame,
    keys.map(([t]) => t * FPS),
    keys.map(([, v]) => v),
    { easing: SMOOTH, extrapolateLeft: "clamp", extrapolateRight: "clamp" },
  );

/** 0→1 fade-in at `a`, 1→0 fade-out at `b` (seconds). */
export const window01 = (frame: number, a: number, b: number, fade = 0.6) =>
  kf(frame, [[a, 0], [a + fade, 1], [b - fade, 1], [b, 0]]);
