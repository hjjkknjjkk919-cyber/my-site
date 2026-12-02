import React, { useMemo } from "react";
import * as THREE from "three";
import { ThreeCanvas } from "@remotion/three";
import { Box, CamCfg, CamRig, makeProj, Plane, tex, View } from "./Room3D";

/* «Сосед в шкафу» — прихожая хрущёвки в 3D (метры): 1.7 × 6 м, потолок 2.6.
   В глубине дерматиновая входная дверь с ромбами (открывается внутрь, за ней зеленоватый свет подъезда),
   слева вешалка с куртками, полка, обувь и электросчётчик, справа зеркало и тумба. Дима входит и идёт на камеру. */
const HW = 0.85, HZ0 = -3.0, HZ1 = 3, HH = 2.6;
export const HCAM: CamCfg = { pos: [0.25, 1.5, 2.6], look: [-0.05, 1.05, -3.0], fov: 58 };
export const hallProj = makeProj(HCAM);

const useHTex = () =>
  useMemo(() => {
    const grime = (g: CanvasRenderingContext2D, w: number, h: number, n: number) => {
      for (let k = 0; k < n; k++) {
        const x = Math.random() * w, y = Math.random() * h, r = 15 + Math.random() * 45;
        const gr = g.createRadialGradient(x, y, 0, x, y, r);
        gr.addColorStop(0, "rgba(30,24,8,0.26)");
        gr.addColorStop(1, "rgba(30,24,8,0)");
        g.fillStyle = gr;
        g.fillRect(x - r, y - r, r * 2, r * 2);
      }
    };
    const wall = tex(256, 256, (g) => {
      g.fillStyle = "#6a5a3a"; g.fillRect(0, 0, 256, 256);
      g.strokeStyle = "#7a6a46"; g.lineWidth = 3;
      for (let i = 0; i < 8; i++) { g.beginPath(); g.moveTo(i * 32 + 16, 0); for (let y = 0; y <= 256; y += 16) g.lineTo(i * 32 + 16 + Math.sin(y / 16) * 5, y); g.stroke(); }
      grime(g, 256, 256, 30);
    }, [3, 1]);
    const lino = tex(256, 256, (g) => {
      g.fillStyle = "#5a4630"; g.fillRect(0, 0, 256, 256);
      g.strokeStyle = "#4a3824"; g.lineWidth = 2;
      for (let i = 0; i < 16; i++) { g.beginPath(); g.moveTo(0, i * 16); g.lineTo(256, i * 16); g.stroke(); }
      grime(g, 256, 256, 40);
    }, [2, 6]);
    const leather = tex(256, 512, (g) => {
      g.fillStyle = "#5a2e1e"; g.fillRect(0, 0, 256, 512);
      g.strokeStyle = "#3a1c10"; g.lineWidth = 4;
      for (let i = -8; i < 16; i++) { g.beginPath(); g.moveTo(i * 40, 0); g.lineTo(i * 40 + 512, 512); g.stroke(); g.beginPath(); g.moveTo(i * 40 + 512, 0); g.lineTo(i * 40, 512); g.stroke(); }
      g.fillStyle = "#c9a24a";
      for (let i = 0; i < 8; i++) for (let j = 0; j < 14; j++) { g.beginPath(); g.arc(i * 40 + (j % 2) * 20, j * 40, 4, 0, 7); g.fill(); }
    });
    const runner = tex(128, 256, (g) => {
      g.fillStyle = "#6a2a2a"; g.fillRect(0, 0, 128, 256);
      g.fillStyle = "#3a5a4a"; g.fillRect(0, 0, 14, 256); g.fillRect(114, 0, 14, 256);
      g.fillStyle = "#c9a24a"; for (let j = 0; j < 8; j++) { g.beginPath(); g.moveTo(64, j * 32); g.lineTo(84, j * 32 + 16); g.lineTo(64, j * 32 + 32); g.lineTo(44, j * 32 + 16); g.fill(); }
    });
    return { wall, lino, leather, runner };
  }, []);

const Scene = ({ door, view }: { door: number; view?: View }) => {
  const T = useHTex();
  const midZ = (HZ0 + HZ1) / 2, depth = HZ1 - HZ0;
  return (
    <>
      <CamRig cfg={HCAM} view={view} />
      <color attach="background" args={["#060504"]} />
      <hemisphereLight args={["#ffe2b0", "#140e08", 0.12]} />
      <ambientLight intensity={0.04} color="#ffd9a0" />
      {/* голая лампочка */}
      <pointLight position={[0, 2.3, -0.8]} intensity={3.2} distance={5} decay={1.8} color="#e2b058" castShadow shadow-mapSize={[1024, 1024]} shadow-radius={6} shadow-bias={-0.002} />
      {/* свет подъезда из открытой двери */}
      <pointLight position={[0, 1.8, HZ0 - 0.5]} intensity={5 * door} distance={4} decay={1.5} color="#b8e0b0" />
      <Plane p={[0, 0, midZ]} s={[HW * 2, depth]} rot={[-Math.PI / 2, 0, 0]} c="#ffffff" map={T.lino} />
      <Plane p={[0, HH, midZ]} s={[HW * 2, depth]} rot={[Math.PI / 2, 0, 0]} c="#3a382c" />
      {/* задняя стена с проёмом под входную дверь (x −0.45…0.45, h 2.06) */}
      <Plane p={[-(HW + 0.45) / 2, HH / 2, HZ0]} s={[HW - 0.45, HH]} c="#ffffff" map={T.wall} />
      <Plane p={[(HW + 0.45) / 2, HH / 2, HZ0]} s={[HW - 0.45, HH]} c="#ffffff" map={T.wall} />
      <Plane p={[0, (HH + 2.06) / 2, HZ0]} s={[0.9, HH - 2.06]} c="#ffffff" map={T.wall} />
      {/* подъезд за дверью: зелёная стена, перила */}
      <Plane p={[0, 1.2, HZ0 - 0.9]} s={[2.2, 2.4]} c="#3a5242" emissive="#a8cca0" ei={0.35 * door} />
      <Box p={[0.3, 0.95, HZ0 - 0.6]} s={[0.04, 0.04, 0.9]} c="#2a2a2a" />
      <Box p={[0.3, 0.5, HZ0 - 0.6]} s={[0.03, 0.9, 0.03]} c="#2a2a2a" />
      <Plane p={[-HW, HH / 2, midZ]} s={[depth, HH]} rot={[0, Math.PI / 2, 0]} c="#e8e0d0" map={T.wall} />
      <Plane p={[HW, HH / 2, midZ]} s={[depth, HH]} rot={[0, -Math.PI / 2, 0]} c="#e0d8c8" map={T.wall} />
      {/* дорожка на полу */}
      <Plane p={[0, 0.006, -1.0]} s={[0.8, 3.2]} rot={[-Math.PI / 2, 0, 0]} c="#ffffff" map={T.runner} />
      {/* входная дверь: проём с подъездом, дерматиновое полотно на петле справа, глазок, ручка */}
      <Plane p={[0, 0.003, HZ0 - 0.45]} s={[0.9, 0.9]} rot={[-Math.PI / 2, 0, 0]} c="#5a5a52" emissive="#b8e0b0" ei={0.25 * door} />
      <Box p={[0, 2.1, HZ0 + 0.03]} s={[1.06, 0.08, 0.06]} c="#5a4026" />
      <Box p={[-0.5, 1.05, HZ0 + 0.03]} s={[0.06, 2.1, 0.06]} c="#5a4026" />
      <Box p={[0.5, 1.05, HZ0 + 0.03]} s={[0.06, 2.1, 0.06]} c="#5a4026" />
      <group position={[0.45, 0, HZ0 + 0.04]} rotation={[0, -door * 1.6, 0]}>
        <Box p={[-0.45, 1.03, 0]} s={[0.9, 2.04, 0.07]} c="#ffffff" map={T.leather} />
        <Box p={[-0.8, 1.0, 0.06]} s={[0.04, 0.16, 0.06]} c="#c9a24a" />
        <mesh position={[-0.45, 1.6, 0.04]}>
          <cylinderGeometry args={[0.02, 0.02, 0.02, 12]} />
          <meshStandardMaterial color="#c9a24a" />
        </mesh>
      </group>
      {/* левая стена: вешалка с куртками, полка, обувь, электросчётчик */}
      <Box p={[-HW + 0.06, 1.75, -1.5]} s={[0.08, 0.06, 1.4]} c="#6b4e2e" />
      <Box p={[-HW + 0.14, 2.0, -1.5]} s={[0.26, 0.03, 1.4]} c="#6b4e2e" />
      {[["#3a4a2a", -2.0, 0.85], ["#5a3a2a", -1.65, 0.7], ["#2a3a5a", -1.3, 0.9], ["#6a6a6a", -0.95, 0.6]].map(([c, z, h], i) => (
        <Box key={i} p={[-HW + 0.16, 1.72 - (h as number) / 2, z as number]} s={[0.22, h as number, 0.3]} c={c as string} />
      ))}
      <Box p={[-HW + 0.16, 2.08, -1.8]} s={[0.24, 0.12, 0.28]} c="#7a2a2a" />
      <Box p={[-HW + 0.18, 0.16, -1.4]} s={[0.32, 0.03, 1.2]} c="#4a3a26" />
      {[[-1.85, "#1a1a1a"], [-1.6, "#5a3a1a"], [-1.3, "#2a2a3a"], [-1.05, "#8a2a2a"]].map(([z, c], i) => (
        <Box key={i} p={[-HW + 0.18, 0.06, z as number]} s={[0.26, 0.09, 0.11]} c={c as string} />
      ))}
      <Box p={[-HW + 0.04, 1.9, -0.35]} s={[0.06, 0.4, 0.3]} c="#c8c4b0" />
      <Plane p={[-HW + 0.075, 1.93, -0.35]} s={[0.18, 0.1]} rot={[0, Math.PI / 2, 0]} c="#1a1a1a" />
      {/* правая стена: зеркало в раме и тумба с ключницей */}
      <Box p={[HW - 0.03, 1.45, -1.6]} s={[0.04, 0.9, 0.6]} c="#5a4026" />
      <Plane p={[HW - 0.055, 1.45, -1.6]} s={[0.5, 0.8]} rot={[0, -Math.PI / 2, 0]} c="#8aa0b0" emissive="#3a4a5a" ei={0.3} />
      <Box p={[HW - 0.2, 0.4, -1.6]} s={[0.36, 0.8, 0.7]} c="#6b4e2e" />
      <Box p={[HW - 0.03, 1.2, -0.7]} s={[0.04, 0.2, 0.3]} c="#7a5a3a" />
      {/* голая лампочка на проводе */}
      <Box p={[0, 2.45, -0.8]} s={[0.012, 0.3, 0.012]} c="#16120e" e={false} />
      <mesh position={[0, 2.27, -0.8]}>
        <sphereGeometry args={[0.055, 16, 12]} />
        <meshBasicMaterial color="#fff0c0" />
      </mesh>
    </>
  );
};

export const Hall3D = ({ door = 0, view }: { door?: number; view?: View }) => (
  <ThreeCanvas width={1080} height={1920} shadows="soft" dpr={1} gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.8, preserveDrawingBuffer: true }}>
    <Scene door={door} view={view} />
  </ThreeCanvas>
);
