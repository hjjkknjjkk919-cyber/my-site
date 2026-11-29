import React, { useMemo } from "react";
import { staticFile } from "remotion";
import { useGLTF } from "@react-three/drei";
import * as THREE from "three";
import type { V3 } from "./R6";

/* glTF-модели из Blender (public/models/*.glb, tools/blender/make_models.py).
   useGLTF приостанавливает рендер до загрузки; ThreeCanvas держит delayRender, пока модель не готова. */
export const Model = ({ name, p, rot, s = 1, tint }: { name: string; p?: V3; rot?: V3 | number; s?: number | V3; tint?: string }) => {
  const { scene } = useGLTF(staticFile(`models/${name}.glb`));
  const obj = useMemo(() => {
    const c = scene.clone(true);
    c.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) {
        m.castShadow = true;
        m.receiveShadow = true;
        if (tint && m.material && (m.material as THREE.MeshStandardMaterial).color) {
          const mat = (m.material as THREE.MeshStandardMaterial).clone();
          if (mat.name.toLowerCase().includes("tint")) mat.color.set(tint);
          m.material = mat;
        }
      }
    });
    return c;
  }, [scene, tint]);
  const r: V3 = typeof rot === "number" ? [0, rot, 0] : rot ?? [0, 0, 0];
  return <primitive object={obj} position={p} rotation={r} scale={s} />;
};
