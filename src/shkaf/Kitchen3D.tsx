import React, { useMemo } from "react";
import * as THREE from "three";
import { ThreeCanvas } from "@remotion/three";
import { Box, CamCfg, CamRig, makeProj, Plane, tex } from "./Room3D";

/* «Сосед в шкафу» — тёмная обшарпанная кухня в 3D (метры): 2.6 × 6.6 м, потолок 2.6.
   Слева гарнитур (холодильник, плита, мойка, навесные шкафы, фартук-плитка), в глубине окно и стол,
   справа тёмный дверной проём, откуда пришёл Валера. Дима — на табурете (сиденье 0.32 м). */
const KW = 1.3, KZ0 = -2.6, KZ1 = 4, KH = 2.6;
export const KCAM: CamCfg = { pos: [-0.85, 1.5, 3.6], look: [0.02, 1.0, -1.8], fov: 54 };
export const kitchenProj = makeProj(KCAM);
export const STOOL = { x: -0.35, z: -0.75 };

const useKTex = () =>
  useMemo(() => {
    const grime = (g: CanvasRenderingContext2D, w: number, h: number, n: number) => {
      for (let k = 0; k < n; k++) {
        const x = Math.random() * w, y = Math.random() * h, r = 15 + Math.random() * 50;
        const gr = g.createRadialGradient(x, y, 0, x, y, r);
        gr.addColorStop(0, "rgba(30,24,8,0.28)");
        gr.addColorStop(1, "rgba(30,24,8,0)");
        g.fillStyle = gr;
        g.fillRect(x - r, y - r, r * 2, r * 2);
      }
    };
    const wall = tex(256, 256, (g) => {
      g.fillStyle = "#3e4a32"; g.fillRect(0, 0, 256, 256);
      g.fillStyle = "#46533a"; for (let i = 0; i < 8; i++) g.fillRect(i * 32, 0, 14, 256);
      grime(g, 256, 256, 8);
    }, [4, 1]);
    const tiles = tex(256, 128, (g) => {
      g.fillStyle = "#b8b4a0"; g.fillRect(0, 0, 256, 128);
      g.strokeStyle = "#6a685a"; g.lineWidth = 3;
      for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, 128); g.stroke(); }
      for (let j = 0; j <= 4; j++) { g.beginPath(); g.moveTo(0, j * 32); g.lineTo(256, j * 32); g.stroke(); }
      grime(g, 256, 128, 10);
    }, [3, 1]);
    const lino = tex(256, 256, (g) => {
      for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
        g.fillStyle = (i + j) % 2 ? "#4a3a2a" : "#5e5038";
        g.fillRect(i * 32, j * 32, 32, 32);
      }
      grime(g, 256, 256, 14);
    }, [4, 10]);
    const cloth = tex(128, 128, (g) => {
      g.fillStyle = "#8a2a2a"; g.fillRect(0, 0, 128, 128);
      g.fillStyle = "#e3c87a"; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(16 + i * 32, 16 + j * 32, 5, 0, 7); g.fill(); }
    }, [2, 2]);
    const night = tex(128, 128, (g) => {
      g.fillStyle = "#1a2640"; g.fillRect(0, 0, 128, 128);
      g.fillStyle = "#e8e4c8"; g.beginPath(); g.arc(90, 34, 10, 0, 7); g.fill();
      g.fillStyle = "#121a2a"; g.fillRect(0, 84, 46, 44); g.fillRect(56, 70, 40, 58);
      g.fillStyle = "#e8c86a"; for (let i = 0; i < 6; i++) g.fillRect(8 + (i % 3) * 12 + (i > 2 ? 54 : 0), 92 + (i > 2 ? -8 : 0), 5, 7);
    });
    const kiriki = tex(64, 96, (g) => {
      g.fillStyle = "#e8b42a"; g.fillRect(0, 0, 64, 96);
      g.fillStyle = "#c62a2a"; g.fillRect(0, 30, 64, 22);
      g.fillStyle = "#fff"; g.font = "bold 13px sans-serif"; g.fillText("КИРИКИ", 6, 46);
    });
    const clock = tex(64, 64, (g) => {
      g.fillStyle = "#e8e0c8"; g.beginPath(); g.arc(32, 32, 30, 0, 7); g.fill();
      g.strokeStyle = "#16120e"; g.lineWidth = 4; g.stroke();
      g.beginPath(); g.moveTo(32, 32); g.lineTo(32, 12); g.moveTo(32, 32); g.lineTo(46, 36); g.stroke();
    });
    return { wall, tiles, lino, cloth, night, kiriki, clock };
  }, []);

const Scene = () => {
  const T = useKTex();
  const midZ = (KZ0 + KZ1) / 2, depth = KZ1 - KZ0;
  const L = -KW; // левая стена
  return (
    <>
      <CamRig cfg={KCAM} />
      <color attach="background" args={["#080806"]} />
      <hemisphereLight args={["#ffe2b0", "#140e08", 0.14]} />
      <ambientLight intensity={0.035} color="#ffd9a0" />
      {/* голая лампочка — тёплый тусклый свет с тенями */}
      <pointLight position={[0, 2.25, -0.9]} intensity={4.2} distance={6} decay={1.8} color="#ffc070" castShadow shadow-mapSize={[1024, 1024]} shadow-radius={6} shadow-bias={-0.002} />
      <pointLight position={[0.2, 1.5, KZ0 + 0.4]} intensity={1.2} distance={3.5} color="#8aa8ff" />

      {/* пол, потолок, стены */}
      <Plane p={[0, 0, midZ]} s={[KW * 2, depth]} rot={[-Math.PI / 2, 0, 0]} c="#ffffff" map={T.lino} />
      <Plane p={[0, KH, midZ]} s={[KW * 2, depth]} rot={[Math.PI / 2, 0, 0]} c="#3a382c" />
      <Plane p={[0, KH / 2, KZ0]} s={[KW * 2, KH]} c="#ffffff" map={T.wall} />
      <Plane p={[L, KH / 2, midZ]} s={[depth, KH]} rot={[0, Math.PI / 2, 0]} c="#e8e0d0" map={T.wall} />
      <Plane p={[KW, KH / 2, midZ]} s={[depth, KH]} rot={[0, -Math.PI / 2, 0]} c="#e0d8c8" map={T.wall} />
      {/* фартук-плитка над гарнитуром */}
      <Plane p={[L + 0.01, 1.2, -1.1]} s={[1.9, 0.6]} rot={[0, Math.PI / 2, 0]} c="#ffffff" map={T.tiles} />

      {/* окно в глубине + шторки + подоконник + часы */}
      <Plane p={[0.25, 1.55, KZ0 + 0.01]} s={[1.0, 1.1]} c="#ffffff" map={T.night} emissive="#ffffff" ei={0.16} />
      <Box p={[0.25, 2.12, KZ0 + 0.04]} s={[1.1, 0.07, 0.07]} c="#cfc8b4" />
      <Box p={[0.25, 0.99, KZ0 + 0.04]} s={[1.1, 0.07, 0.07]} c="#cfc8b4" />
      <Box p={[-0.27, 1.55, KZ0 + 0.04]} s={[0.07, 1.2, 0.07]} c="#cfc8b4" />
      <Box p={[0.77, 1.55, KZ0 + 0.04]} s={[0.07, 1.2, 0.07]} c="#cfc8b4" />
      <Box p={[0.25, 1.55, KZ0 + 0.04]} s={[0.04, 1.1, 0.04]} c="#cfc8b4" />
      <Box p={[0.25, 0.94, KZ0 + 0.12]} s={[1.3, 0.04, 0.24]} c="#d8d4c4" />
      <Box p={[-0.38, 1.72, KZ0 + 0.1]} s={[0.3, 0.8, 0.05]} c="#7a3a32" />
      <Box p={[0.88, 1.72, KZ0 + 0.1]} s={[0.3, 0.8, 0.05]} c="#7a3a32" />
      <Plane p={[1.0, 2.25, KZ0 + 0.02]} s={[0.3, 0.3]} c="#ffffff" map={T.clock} />

      {/* стол с клеёнкой у окна: газява и пустая пачка кириков */}
      <Box p={[0.3, 0.72, -1.95]} s={[0.9, 0.04, 0.7]} c="#ffffff" map={T.cloth} />
      {[[-0.1, -2.25], [0.7, -2.25], [-0.1, -1.65], [0.7, -1.65]].map(([x, z], i) => <Box key={i} p={[x, 0.35, z]} s={[0.05, 0.7, 0.05]} c="#4a3a26" />)}
      <mesh position={[0.45, 0.88, -1.85]} castShadow>
        <cylinderGeometry args={[0.045, 0.05, 0.28, 16]} />
        <meshStandardMaterial color="#2e7a3a" roughness={0.3} emissive="#1a4a22" emissiveIntensity={0.3} />
      </mesh>
      <mesh position={[0.45, 1.06, -1.85]}>
        <cylinderGeometry args={[0.018, 0.04, 0.08, 12]} />
        <meshStandardMaterial color="#2e7a3a" roughness={0.3} />
      </mesh>
      <Box p={[0.12, 0.76, -1.82]} s={[0.16, 0.03, 0.22]} rot={[0, 0.5, 0]} c="#ffffff" map={T.kiriki} />

      {/* табурет Димы */}
      <Box p={[STOOL.x, 0.31, STOOL.z]} s={[0.36, 0.04, 0.36]} c="#7a5a36" />
      {[[-0.14, -0.14], [0.14, -0.14], [-0.14, 0.14], [0.14, 0.14]].map(([dx, dz], i) => <Box key={i} p={[STOOL.x + dx, 0.15, STOOL.z + dz]} s={[0.04, 0.3, 0.04]} c="#5a4026" />)}

      {/* гарнитур вдоль левой стены: холодильник, плита, мойка, столешница, навесные шкафы */}
      <Box p={[L + 0.32, 0.9, -2.25]} s={[0.62, 1.8, 0.66]} c="#d8d4c4" />
      <Box p={[L + 0.64, 1.3, -2.0]} s={[0.03, 0.3, 0.04]} c="#8a8a80" />
      <Box p={[L + 0.3, 0.44, -1.6]} s={[0.6, 0.88, 0.6]} c="#c8c4b4" />
      <Box p={[L + 0.61, 0.4, -1.6]} s={[0.02, 0.4, 0.46]} c="#2a2a2a" />
      {[[-1.75, 0.15], [-1.45, 0.15], [-1.75, 0.42], [-1.45, 0.42]].map(([z, dx], i) => (
        <mesh key={i} position={[L + dx, 0.89, z]}>
          <cylinderGeometry args={[0.08, 0.08, 0.02, 20]} />
          <meshStandardMaterial color="#1a1a1a" />
        </mesh>
      ))}
      <Box p={[L + 0.3, 0.43, -0.75]} s={[0.6, 0.86, 1.1]} c="#6a5038" />
      <Box p={[L + 0.31, 0.88, -0.75]} s={[0.64, 0.04, 1.12]} c="#8a8270" />
      <Box p={[L + 0.3, 0.88, -0.6]} s={[0.42, 0.05, 0.4]} c="#9a9a96" />
      {[0, 1, 2].map((i) => (
        <mesh key={i} position={[L + 0.28, 0.93 + i * 0.03, -0.95]}>
          <cylinderGeometry args={[0.11, 0.11, 0.02, 20]} />
          <meshStandardMaterial color="#e8e4d8" />
        </mesh>
      ))}
      <Box p={[L + 0.18, 1.82, -1.05]} s={[0.36, 0.7, 1.5]} c="#7a5a3a" />

      {/* тёмный дверной проём справа — оттуда пришёл Валера */}
      <Plane p={[KW - 0.01, 1.0, -0.6]} s={[0.85, 2.0]} rot={[0, -Math.PI / 2, 0]} c="#030303" />
      <Box p={[KW - 0.03, 2.03, -0.6]} s={[0.06, 0.07, 1.0]} c="#6b4e2e" />
      <Box p={[KW - 0.03, 1.0, -1.06]} s={[0.06, 2.06, 0.07]} c="#6b4e2e" />
      <Box p={[KW - 0.03, 1.0, -0.14]} s={[0.06, 2.06, 0.07]} c="#6b4e2e" />

      {/* голая лампочка на проводе */}
      <Box p={[0, 2.45, -0.9]} s={[0.012, 0.3, 0.012]} c="#16120e" e={false} />
      <mesh position={[0, 2.27, -0.9]}>
        <sphereGeometry args={[0.055, 16, 12]} />
        <meshBasicMaterial color="#fff0c0" />
      </mesh>
    </>
  );
};

export const Kitchen3D = () => (
  <ThreeCanvas width={1080} height={1920} shadows="soft" dpr={1} gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.8, preserveDrawingBuffer: true }}>
    <Scene />
  </ThreeCanvas>
);
