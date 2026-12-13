// Ella Elige · EP1 completo (~11:24): todas las partes en orden sobre una sola pista de voz.
import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile } from "remotion";
import { HAS_VOICE } from "./ep1Timings";
import { EllaEp1HookNocturnal } from "./Ep1HookNocturnal";
import { EllaEp1Part2, P2_T0 } from "./Ep1Part2";
import { EllaEp1Part3, P3_T0 } from "./Ep1Part3";
import { EllaEp1Part4, P4_T0 } from "./Ep1Part4";
import { P5, P6, P7, P8 } from "./Ep1Rest";

const FPS = 30;
const PARTS: { C: React.FC<{ noAudio?: boolean }>; T0: number }[] = [
  { C: EllaEp1HookNocturnal, T0: 0 },
  { C: EllaEp1Part2, T0: P2_T0 },
  { C: EllaEp1Part3, T0: P3_T0 },
  { C: EllaEp1Part4, T0: P4_T0 },
  { C: P5.Comp, T0: P5.T0 },
  { C: P6.Comp, T0: P6.T0 },
  { C: P7.Comp, T0: P7.T0 },
  { C: P8.Comp, T0: P8.T0 },
];
export const EP1_FULL_FRAMES = Math.ceil(P8.T1 * FPS);

export const EllaEp1Full: React.FC = () => (
  <AbsoluteFill style={{ background: "#12141D" }}>
    {HAS_VOICE && <Audio src={staticFile("audio/ella/ep1/voice.mp3")} />}
    {PARTS.map(({ C, T0 }, i) => {
      const from = Math.round(T0 * FPS);
      const to = i < PARTS.length - 1 ? Math.round(PARTS[i + 1].T0 * FPS) : EP1_FULL_FRAMES;
      return <Sequence key={i} from={from} durationInFrames={to - from}><C noAudio /></Sequence>;
    })}
  </AbsoluteFill>
);
