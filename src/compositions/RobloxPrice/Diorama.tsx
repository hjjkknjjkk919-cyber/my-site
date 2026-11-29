import React from "react";
import { EffectComposer, TiltShift2 } from "@react-three/postprocessing";

/* Эффект диорамы (тилт-шифт): резкая полоса по центру, сверху и снизу размытие — город выглядит игрушечным. */
export const Diorama = ({ blur = 0.35 }: { blur?: number }) => (
  <EffectComposer multisampling={0}>
    <TiltShift2 blur={blur} taper={0.6} start={[0.5, 0.3]} end={[0.5, 0.7]} samples={10} />
  </EffectComposer>
);

/* CSS-тилт-шифт поверх кадра (EffectComposer в покадровом рендере Remotion даёт чёрный кадр):
   верхняя и нижняя полосы размываются через backdrop-filter с градиентной маской, середина резкая. */
export const DioramaCSS = ({ blur = 9 }: { blur?: number }) => (
  <>
    <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: "42%", backdropFilter: `blur(${blur}px) saturate(1.25)`, WebkitMaskImage: "linear-gradient(to bottom, black 35%, transparent)", maskImage: "linear-gradient(to bottom, black 35%, transparent)", pointerEvents: "none" }} />
    <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: "40%", backdropFilter: `blur(${blur}px) saturate(1.25)`, WebkitMaskImage: "linear-gradient(to top, black 35%, transparent)", maskImage: "linear-gradient(to top, black 35%, transparent)", pointerEvents: "none" }} />
  </>
);
