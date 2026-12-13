import { continueRender, delayRender, staticFile } from "remotion";

const loadLocal = (family: string, file: string, weights: string) => {
  if (typeof document === "undefined") return;
  const h = delayRender(`font ${family}`);
  const face = new FontFace(family, `url(${staticFile(`fonts/ella/${file}`)}) format("woff2")`, { weight: weights });
  face.load().then((f) => { document.fonts.add(f); continueRender(h); }).catch(() => continueRender(h));
};
loadLocal("EE Fredoka", "Fredoka.woff2", "300 700");
loadLocal("EE Caveat", "Caveat.woff2", "400 700");
export const ROUND = "'EE Fredoka', sans-serif";
export const HAND = "'EE Caveat', cursive";

/** Peach multi-layer palette (CLAUDE.md, Ella Elige rule 4). */
export const P = {
  skyA: "#FFE3D3",
  skyB: "#F7B9A0",
  hill1: "#EE9A80",
  hill2: "#DD7A66",
  hill3: "#B85A58",
  line: "#4A2B33",
  body: "#FFF3EA",
  coral: "#E2574C",
  plum: "#3A1E2C",
  dress: "#F4A48C",
  shirt: "#C9A7A8",
  hairF: "#7A3E3A",
  hairM: "#4A2B33",
  glow: "#FFD9A8",
};
