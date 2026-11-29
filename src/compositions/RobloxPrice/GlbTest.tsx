import React, { useMemo } from "react";
import { AbsoluteFill, staticFile } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useGLTF } from "@react-three/drei";
import * as THREE from "three";
import { Model } from "./Model";
import { FONT } from "./tex";

export const MODELS = ["beanie", "bangs", "visor", "crown", "hair_short", "hair_long", "cap", "car", "sportscar", "tree", "bench", "lamp", "hydrant", "bin", "sofa", "bed", "fridge", "cat", "pigeon"];

/* один экспонат: модель вписана в единичный куб, вид 3/4 спереди */
const Fit = ({ name, x, y }: { name: string; x: number; y: number }) => {
  const { scene } = useGLTF(staticFile(`models/${name}.glb`));
  const [s, c] = useMemo(() => {
    const b = new THREE.Box3().setFromObject(scene);
    const size = b.getSize(new THREE.Vector3());
    return [1.6 / Math.max(size.x, size.y, size.z), b.getCenter(new THREE.Vector3())] as const;
  }, [scene]);
  return (
    <group position={[x, y, 0]} rotation={[0.25, -0.6, 0]} scale={s}>
      <group position={[-c.x, -c.y, -c.z]}>
        <Model name={name} />
      </group>
    </group>
  );
};

export const GlbTest = () => (
  <AbsoluteFill style={{ background: "#cfe3f3" }}>
    <ThreeCanvas width={1200} height={960} orthographic camera={{ position: [0, 0, 20], zoom: 100 }}>
      <hemisphereLight args={["#ffffff", "#8a8a8a", 1.6]} />
      <directionalLight position={[3, 5, 6]} intensity={2.2} />
      {MODELS.map((n, i) => (
        <Fit key={n} name={n} x={-5 + (i % 5) * 2.5} y={3.6 - Math.floor(i / 5) * 2.4} />
      ))}
    </ThreeCanvas>
    {MODELS.map((n, i) => (
      <div key={n} style={{ position: "absolute", left: 600 + (-5 + (i % 5) * 2.5) * 100 - 100, width: 200, top: 480 - (3.6 - Math.floor(i / 5) * 2.4) * 100 + 88, textAlign: "center", font: `700 18px ${FONT}`, color: "#123" }}>{n}</div>
    ))}
  </AbsoluteFill>
);
