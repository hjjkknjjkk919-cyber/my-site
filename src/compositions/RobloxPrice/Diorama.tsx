import React from "react";
import { EffectComposer, TiltShift2 } from "@react-three/postprocessing";

/* Эффект диорамы (тилт-шифт): резкая полоса по центру, сверху и снизу размытие — город выглядит игрушечным. */
export const Diorama = ({ blur = 0.35 }: { blur?: number }) => (
  <EffectComposer multisampling={0}>
    <TiltShift2 blur={blur} taper={0.6} start={[0.5, 0.3]} end={[0.5, 0.7]} samples={10} />
  </EffectComposer>
);
