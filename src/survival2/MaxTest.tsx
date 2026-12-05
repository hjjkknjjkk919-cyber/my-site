import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
import { MaxBust, MaxCharacter, RIM_WARM, RIM_COLD } from "../components/art/Max";
import { DarkSpotlightBg } from "../components/art/Backgrounds";
// Лист проверки персонажа: v=0 нейтрально, 1 вдох-шок (рот, зубы, язык), 2 боль (сжатые зубы, прищур, впалые щёки), 3 моргание, 4 сидя у костра, 5 вид сверху (лежит)
export const MaxTest: React.FC<{ v: number }> = ({ v }) => {
  const t = useCurrentFrame() / 30 + 0.5;
  const bust = (head: object, rim: string) => <g transform="translate(540 820) scale(2.8)"><MaxBust head={{ t, ...head }} light={{ side: 1, rim }} /></g>;
  return (
    <AbsoluteFill>
      <DarkSpotlightBg tone="dawn" t={t} />
      <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute" }}>
        {v === 0 && bust({ lid: 0.35, look: [0.1, 0.1], brow: 0.5 }, RIM_COLD)}
        {v === 1 && bust({ lid: 0.05, squint: 0, mouth: "gasp", brow: -0.7, veins: 0.6, look: [0, -0.6], noBlink: true }, RIM_COLD)}
        {v === 2 && bust({ lid: 0.45, squint: 0.7, mouth: "grit", brow: 1, gaunt: 1, tired: 1, sweat: 1, cracked: true, noBlink: true }, RIM_WARM)}
        {v === 3 && bust({ lid: 0.95, squint: 0.3, mouthOpen: 0.25, brow: 0.3, noBlink: true }, RIM_WARM)}
        {v === 4 && <MaxCharacter t={t} x={540} y={1160} s={0.56} shrug={0.4} light={{ side: 1, rim: RIM_WARM }}
          armL={{ e: [-330, -330], h: [-470, -470], hand: "grip" }} armR={{ e: [260, -310], h: [230, -110], hand: "flat", rot: 20 }}
          legL={{ k: [-300, 10], a: [70, 50], flex: 10 }} legR={{ k: [300, 10], a: [-60, 70], flex: -10 }} head={{ t, turn: -0.4, look: [-0.8, 0.2], lid: 0.4, gaunt: 0.6 }} />}
        {v === 5 && <MaxCharacter t={t} x={540} y={930} s={0.47} rot={-24} legsFront={false} poison={0.9} tremble={1} light={{ side: 1, rim: RIM_COLD }}
          armL={{ e: [-330, -300], h: [-380, -60], hand: "flat" }} armR={{ e: [360, -420], h: [560, -380], hand: "point", rot: -40 }}
          legL={{ k: [-130, 380], a: [-170, 760] }} legR={{ k: [130, 380], a: [190, 760] }} head={{ t, mouth: "grit", veins: 0.9, tired: 1, sweat: 1, gaunt: 0.8 }} />}
      </svg>
    </AbsoluteFill>
  );
};
