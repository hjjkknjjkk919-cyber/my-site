import React from "react";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { Model } from "./Model";

export const GlbTest = () => (
  <AbsoluteFill style={{ background: "#9fd2f5" }}>
    <ThreeCanvas width={540} height={540} camera={{ position: [0, 0, 4], fov: 40 }}>
      <hemisphereLight args={["#fff", "#666", 1.5]} />
      <directionalLight position={[2, 3, 4]} intensity={2} />
      <Model name={(globalThis as unknown as { __glb?: string }).__glb ?? "_test"} />
    </ThreeCanvas>
  </AbsoluteFill>
);
