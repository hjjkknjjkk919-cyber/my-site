import React, { useMemo } from "react";
import { useThree } from "@react-three/fiber";
import { Outlines } from "@react-three/drei";
import * as THREE from "three";

/* ══ «3D плоский»: двухтоновый toon-материал (тёмный/светлый), без теней и тумана, ровный фоновый свет, выцветшая палитра ══
   Мир гипермаркета (метры, +Z к камере у входа, -Z вглубь зала):
   ряд морозилок x=±2.6 вдоль z∈[-26,2]; «морозилка Снегурочки» FREEZER; касса CHECKOUT; гриль GRILL; туалет WC; инфостойка с микрофоном INFO. */
export const FREEZER: [number, number, number] = [0, 0, -4];
export const CHECKOUT: [number, number, number] = [7.5, 0, 4];
export const GRILL: [number, number, number] = [-7.5, 0, -10];
export const WC: [number, number, number] = [9.5, 0, -14];
export const INFO: [number, number, number] = [0, 0, -24];

export type Cam = { pos: [number, number, number]; look: [number, number, number]; fov: number };

/** тот же расчёт, что у THREE.PerspectiveCamera: мировая точка → пиксели кадра + масштаб (пикс/метр) для 2D-героев поверх сцены */
export const project = (c: Cam, p: [number, number, number], W = 1080, H = 1920) => {
  const C = new THREE.Vector3(...c.pos);
  const f = new THREE.Vector3(...c.look).sub(C).normalize();
  const r = new THREE.Vector3().crossVectors(f, new THREE.Vector3(0, 1, 0)).normalize();
  const u = new THREE.Vector3().crossVectors(r, f);
  const d = new THREE.Vector3(...p).sub(C);
  const z = Math.max(0.05, d.dot(f));
  const foc = H / 2 / Math.tan(((c.fov / 2) * Math.PI) / 180);
  return { x: W / 2 + (d.dot(r) / z) * foc, y: H / 2 - (d.dot(u) / z) * foc, k: foc / z, z };
};

const CamRig = ({ cam }: { cam: Cam }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.fov = cam.fov;
  camera.near = 0.05;
  camera.far = 120;
  camera.position.set(...cam.pos);
  camera.up.set(0, 1, 0);
  camera.lookAt(...cam.look);
  camera.updateProjectionMatrix();
  return null;
};

const useGrad = () =>
  useMemo(() => {
    const g = new THREE.DataTexture(new Uint8Array([96, 96, 96, 255, 214, 214, 214, 255]), 2, 1, THREE.RGBAFormat);
    g.minFilter = g.magFilter = THREE.NearestFilter;
    g.needsUpdate = true;
    return g;
  }, []);

const INK = "#1d1a1c";
type BoxP = { s: [number, number, number]; p: [number, number, number]; c: string; r?: [number, number, number]; o?: boolean; glow?: boolean; op?: number };

export const World3D = ({ cam, t, lampsOff = 0, frost = 0, flicker = 0 }: { cam: Cam; t: number; lampsOff?: number; frost?: number; flicker?: number }) => {
  const grad = useGrad();
  const Box = ({ s, p, c, r, o = true, glow = false, op = 1 }: BoxP) => (
    <mesh position={p} rotation={r}>
      <boxGeometry args={s} />
      {glow ? <meshBasicMaterial color={c} transparent={op < 1} opacity={op} toneMapped={false} /> : <meshToonMaterial color={c} gradientMap={grad} />}
      {o && !glow && <Outlines thickness={0.025} color={INK} />}
    </mesh>
  );

  // ряды морозилок-ларей со стеклянными крышками вдоль прохода
  const chests: [number, number][] = [];
  for (let z = 1.5; z > -24; z -= 2.1) {
    chests.push([-2.6, z]);
    chests.push([2.6, z]);
  }
  // стеллажи-«горки» за ларями
  const racks: [number, number][] = [];
  for (let z = 0.5; z > -24; z -= 3.2) {
    racks.push([-4.6, z]);
    racks.push([4.6, z]);
  }
  const lamps: number[] = [];
  for (let z = 3; z > -26; z -= 3.6) lamps.push(z);
  const snow = useMemo(() => Array.from({ length: 70 }, (_, i) => [Math.sin(i * 12.9898) * 43758.5453 % 1, Math.sin(i * 78.233) * 12345.678 % 1, Math.sin(i * 3.7) * 999.1 % 1]), []);

  const lampOn = (i: number) => {
    if (lampsOff > 0 && i % 2 === 1) return 1 - lampsOff;
    if (flicker > 0 && i === 2) return Math.sin(t * 37) > 0.2 ? 1 : 0.15;
    return 1;
  };

  return (
    <>
      <CamRig cam={cam} />
      <color attach="background" args={["#262b33"]} />
      <ambientLight intensity={1.05 - 0.35 * lampsOff} color="#c9cfd8" />
      <directionalLight position={[-6, 12, 8]} intensity={1.35 - 0.5 * lampsOff} color="#f3e8cf" />

      {/* пол-плитка и потолок */}
      <Box s={[30, 0.1, 50]} p={[0, -0.05, -10]} c="#6d7066" o={false} />
      {Array.from({ length: 14 }, (_, i) => <Box key={`fl${i}`} s={[30, 0.012, 0.04]} p={[0, 0.01, 6 - i * 3.4]} c="#5a5d55" o={false} glow />)}
      <Box s={[30, 0.1, 50]} p={[0, 5.2, -10]} c="#3a3f47" o={false} />
      {/* стены */}
      <Box s={[0.2, 5.2, 50]} p={[-11, 2.6, -10]} c="#7b8279" o={false} />
      <Box s={[0.2, 5.2, 50]} p={[11, 2.6, -10]} c="#7b8279" o={false} />
      <Box s={[22, 5.2, 0.2]} p={[0, 2.6, -28]} c="#6f766d" o={false} />
      {/* потолочные лампы-панели (часть гаснет к полуночи, одна мигает) */}
      {lamps.map((z, i) => (
        <group key={`lp${i}`}>
          <Box s={[1.6, 0.06, 0.45]} p={[-2.6, 5.1, z]} c={lampOn(i) > 0.5 ? "#fff2c9" : "#4b4f57"} glow />
          <Box s={[1.6, 0.06, 0.45]} p={[2.6, 5.1, z]} c={lampOn(i + 1) > 0.5 ? "#fff2c9" : "#4b4f57"} glow />
        </group>
      ))}

      {/* лари */}
      {chests.map(([x, z], i) => {
        return (
          <group key={`ch${i}`} position={[x, 0, z]}>
            <Box s={[1.5, 0.9, 1.9]} p={[0, 0.45, 0]} c="#c9d2d6" />
            <Box s={[1.5, 0.08, 1.9]} p={[0, 0.94, 0]} c="#8fa1ab" />
            <Box s={[1.3, 0.02, 1.7]} p={[0, 0.99, 0]} c="#9cc9de" glow op={0.85} />
            <Box s={[1.52, 0.18, 1.92]} p={[0, 0.1, 0]} c="#4e5a61" />
            {/* ценник */}
            <Box s={[0.36, 0.16, 0.02]} p={[x < 0 ? 0.76 : -0.76, 0.7, 0]} r={[0, Math.PI / 2, 0]} c="#e7c44a" glow />
          </group>
        );
      })}

      {/* МОРОЗИЛКА СНЕГУРОЧКИ — отдельный ларь посреди прохода, крышка в инее */}
      <group position={FREEZER}>
        <Box s={[1.7, 0.95, 1.2]} p={[0, 0.475, 0]} c="#d9e3e6" />
        <Box s={[1.72, 0.2, 1.22]} p={[0, 0.1, 0]} c="#4e5a61" />
        <Box s={[1.5, 0.03, 1.0]} p={[0, 0.97, 0]} c="#7fd9ff" glow op={0.55 + 0.35 * frost} />
        <Box s={[1.74, 0.06, 1.24]} p={[0, 0.99, 0]} c="#eaf6ff" o={false} glow op={0.25 + 0.6 * frost} />
        <Box s={[0.6, 0.14, 0.02]} p={[0, 0.62, 0.61]} c="#ff6b6b" glow />
      </group>

      {/* стеллажи с товаром: полки + коробки двух тонов */}
      {racks.map(([x, z], i) => (
        <group key={`rk${i}`} position={[x, 0, z]}>
          <Box s={[1.0, 2.6, 2.8]} p={[0, 1.3, 0]} c="#5c6670" />
          {[0.5, 1.2, 1.9].map((y, j) => (
            <group key={j}>
              <Box s={[1.04, 0.05, 2.8]} p={[0, y - 0.05, 0]} c="#3f474f" o={false} />
              {[-0.9, -0.3, 0.3, 0.9].map((zz, q) => (
                <Box key={q} s={[0.5, 0.42, 0.46]} p={[x < 0 ? 0.25 : -0.25, y + 0.2, zz]} c={["#b5654e", "#d9b35b", "#6f9a8d", "#8a6fa3", "#c98a5b"][(i + j + q) % 5]} o={false} />
              ))}
            </group>
          ))}
        </group>
      ))}

      {/* КАССА: короб, лента, терминал, табличка */}
      <group position={CHECKOUT}>
        <Box s={[1.2, 0.95, 3.2]} p={[0, 0.475, 0]} c="#8d5a3b" />
        <Box s={[0.9, 0.04, 3.0]} p={[0, 0.97, 0]} c="#2a2d33" />
        <Box s={[0.5, 0.4, 0.4]} p={[0, 1.2, -1.2]} c="#3b4250" />
        <Box s={[0.42, 0.26, 0.02]} p={[0, 1.24, -0.99]} c="#7fe0a0" glow />
        <Box s={[0.08, 2.2, 0.08]} p={[0.5, 1.1, 1.5]} c="#4b4f57" />
        <Box s={[0.7, 0.4, 0.06]} p={[0.5, 2.3, 1.5]} c="#c1121f" glow />
      </group>

      {/* ГРИЛЬ с курицами: тёплая витрина (к реплике «курица гриль» куры покрываются инеем) */}
      <group position={GRILL}>
        <Box s={[2.4, 1.0, 1.0]} p={[0, 0.5, 0]} c="#7a5a47" />
        <Box s={[2.2, 1.0, 0.9]} p={[0, 1.5, 0]} c={frost > 0.5 ? "#bfe6ff" : "#ffb35c"} glow op={0.6} />
        {[-0.7, 0, 0.7].map((x, i) => (
          <mesh key={i} position={[x, 1.45, 0]}>
            <sphereGeometry args={[0.22, 14, 10]} />
            <meshToonMaterial color={frost > 0.5 ? "#e6f6ff" : "#c9773a"} gradientMap={grad} />
            <Outlines thickness={0.02} color={INK} />
          </mesh>
        ))}
        <Box s={[2.4, 0.3, 1.0]} p={[0, 2.1, 0]} c="#3b4250" />
      </group>

      {/* ТУАЛЕТ: коридор, кабинка с приоткрытой дверью, унитаз, табличка «WC» */}
      <group position={WC}>
        <Box s={[3.2, 3.0, 0.15]} p={[0, 1.5, -1.2]} c="#9aa7a0" o={false} />
        <Box s={[0.12, 2.4, 2.4]} p={[-1.0, 1.2, 0]} c="#6a8f95" />
        <Box s={[0.12, 2.4, 2.4]} p={[1.0, 1.2, 0]} c="#6a8f95" />
        <group position={[0.95, 0, 1.2]} rotation={[0, -1.1, 0]}>
          <Box s={[0.08, 2.2, 1.9]} p={[0, 1.15, -0.95]} c="#5b8086" />
        </group>
        <Box s={[0.55, 0.42, 0.7]} p={[0, 0.21, -0.75]} c="#eef1f2" />
        <Box s={[0.6, 0.6, 0.2]} p={[0, 0.75, -1.08]} c="#eef1f2" />
        <Box s={[0.5, 0.3, 0.02]} p={[0, 2.7, 1.25]} c="#e7c44a" glow />
        <Box s={[0.4, 0.06, 0.25]} p={[0, 2.95, 0]} c="#fff2c9" glow />
      </group>

      {/* ИНФОСТОЙКА с микрофоном и динамиком на столбе */}
      <group position={INFO}>
        <Box s={[2.6, 1.1, 1.0]} p={[0, 0.55, 0]} c="#2f5d8a" />
        <Box s={[2.0, 0.3, 0.05]} p={[0, 0.8, 0.53]} c="#e7c44a" glow />
        <Box s={[0.1, 3.6, 0.1]} p={[1.6, 1.8, 0.2]} c="#4b4f57" />
        <Box s={[0.5, 0.35, 0.35]} p={[1.6, 3.7, 0.3]} c="#2a2d33" />
      </group>

      {/* вход: стеклянные двери, за ними метель */}
      <group position={[0, 0, 8.5]}>
        <Box s={[6, 3.4, 0.1]} p={[0, 1.7, 0]} c="#0d1a2c" glow />
        <Box s={[6, 0.9, 0.12]} p={[0, 0.45, 0]} c="#dbeaf7" glow />
        {snow.map(([a, b, c], i) => (
          <mesh key={i} position={[(a - 0.5) * 6, ((b + t * (0.25 + 0.3 * Math.abs(c))) % 1) * -3.2 + 3.3, 0.1]}>
            <planeGeometry args={[0.05, 0.05]} />
            <meshBasicMaterial color="#ffffff" toneMapped={false} />
          </mesh>
        ))}
      </group>
    </>
  );
};
