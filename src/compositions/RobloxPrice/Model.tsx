import React, { useMemo } from "react";
import { staticFile } from "remotion";
import { useGLTF } from "@react-three/drei";
import * as THREE from "three";
import type { V3 } from "./R6";

/* glTF-модели из Blender (public/models/*.glb, tools/blender/make_models.py).
   useGLTF приостанавливает рендер до загрузки; ThreeCanvas держит delayRender, пока модель не готова. */
export const Model = ({ name, p, rot, s = 1, tint, color }: { name: string; p?: V3; rot?: V3 | number; s?: number | V3; tint?: string; color?: string }) => {
  const { scene } = useGLTF(staticFile(`models/${name}.glb`));
  const obj = useMemo(() => {
    const c = scene.clone(true);
    c.traverse((o) => {
      const m = o as THREE.Mesh;
      if (m.isMesh) {
        m.castShadow = true;
        m.receiveShadow = true;
        const src = m.material as THREE.MeshStandardMaterial;
        if (src && src.color) {
          const mat = src.clone();
          // без env-map металл рендерится чёрным: ограничиваем металличность, золото/хром остаются читаемыми
          if (mat.metalness > 0.4) {
            mat.metalness = 0.35;
            mat.roughness = Math.max(mat.roughness, 0.3);
            mat.emissive = mat.color.clone().multiplyScalar(0.12);
          }
          if (color) mat.color.set(color);
          if (tint && mat.name.toLowerCase().includes("tint")) mat.color.set(tint);
          m.material = mat;
        }
      }
    });
    return c;
  }, [scene, tint, color]);
  const r: V3 = typeof rot === "number" ? [0, rot, 0] : rot ?? [0, 0, 0];
  return <primitive object={obj} position={p} rotation={r} scale={s} />;
};
