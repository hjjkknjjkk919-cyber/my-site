import React, { useMemo } from "react";
import * as THREE from "three";
import { ThreeCanvas } from "@remotion/three";
import { Box, CamCfg, CamRig, makeProj, paintStreet, Plane, tex, View } from "./Room3D";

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
      grime(g, 256, 256, 16);
    }, [4, 1]);
    const tiles = tex(256, 128, (g) => {
      g.fillStyle = "#b8b4a0"; g.fillRect(0, 0, 256, 128);
      g.strokeStyle = "#6a685a"; g.lineWidth = 3;
      for (let i = 0; i <= 8; i++) { g.beginPath(); g.moveTo(i * 32, 0); g.lineTo(i * 32, 128); g.stroke(); }
      for (let j = 0; j <= 4; j++) { g.beginPath(); g.moveTo(0, j * 32); g.lineTo(256, j * 32); g.stroke(); }
      grime(g, 256, 128, 18);
      g.strokeStyle = "#2a2618"; g.lineWidth = 2; g.beginPath(); g.moveTo(40, 0); g.lineTo(58, 40); g.lineTo(50, 80); g.stroke();
    }, [3, 1]);
    const lino = tex(256, 256, (g) => {
      for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) {
        g.fillStyle = (i + j) % 2 ? "#4a3a2a" : "#5e5038";
        g.fillRect(i * 32, j * 32, 32, 32);
      }
      grime(g, 256, 256, 26);
    }, [4, 10]);
    const cloth = tex(128, 128, (g) => {
      g.fillStyle = "#8a2a2a"; g.fillRect(0, 0, 128, 128);
      g.fillStyle = "#e3c87a"; for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { g.beginPath(); g.arc(16 + i * 32, 16 + j * 32, 5, 0, 7); g.fill(); }
    }, [2, 2]);
    const night = tex(256, 256, (g) => paintStreet(g, 256, 256));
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

const Scene = ({ light, view, fridge = 0, pantry = 0, v3 = false }: { light: number; view?: View; fridge?: number; pantry?: number; v3?: boolean }) => {
  const T = useKTex();
  const midZ = (KZ0 + KZ1) / 2, depth = KZ1 - KZ0;
  const L = -KW; // левая стена
  return (
    <>
      <CamRig cfg={KCAM} view={view} />
      <color attach="background" args={["#080806"]} />
      <hemisphereLight args={["#ffe2b0", "#140e08", 0.05 + 0.09 * light]} />
      <ambientLight intensity={0.035} color="#ffd9a0" />
      {/* голая лампочка — тёплый тусклый свет с тенями */}
      <pointLight position={[0, 2.25, -0.9]} intensity={4.2 * light} distance={6} decay={1.8} color="#e2b058" castShadow shadow-mapSize={[1024, 1024]} shadow-radius={6} shadow-bias={-0.002} />
      <pointLight position={[0.2, 1.5, KZ0 + 0.4]} intensity={0.6} distance={3.5} color="#8aa8ff" />

      {/* пол, потолок, стены */}
      <Plane p={[0, 0, midZ]} s={[KW * 2, depth]} rot={[-Math.PI / 2, 0, 0]} c="#ffffff" map={T.lino} />
      <Plane p={[0, KH, midZ]} s={[KW * 2, depth]} rot={[Math.PI / 2, 0, 0]} c="#3a382c" />
      <Plane p={[0, KH / 2, KZ0]} s={[KW * 2, KH]} c="#ffffff" map={T.wall} />
      <Plane p={[L, KH / 2, midZ]} s={[depth, KH]} rot={[0, Math.PI / 2, 0]} c="#e8e0d0" map={T.wall} />
      <Plane p={[KW, KH / 2, midZ]} s={[depth, KH]} rot={[0, -Math.PI / 2, 0]} c="#e0d8c8" map={T.wall} />
      {/* фартук-плитка над гарнитуром */}
      <Plane p={[L + 0.01, 1.2, -1.1]} s={[1.9, 0.6]} rot={[0, Math.PI / 2, 0]} c="#ffffff" map={T.tiles} />

      {/* окно в глубине + шторки + подоконник + часы */}
      <Plane p={[0.25, 1.55, KZ0 + 0.01]} s={[1.0, 1.1]} c="#000000" emap={T.night} emissive="#ffffff" ei={0.85} />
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

      {/* ── хрущёвка: грязь на полу, веник и совок в углу, ведро, газовая труба, отклеенные обои, трещины, мухоловка ── */}
      {[[0.5, -0.2, 0.32], [-0.6, 0.6, 0.45], [0.9, 0.9, 0.28], [-0.1, -1.2, 0.3], [0.2, 1.6, 0.5], [-0.8, -1.9, 0.25]].map(([x, z, r], i) => (
        <mesh key={i} position={[x, 0.004, z]} rotation={[-Math.PI / 2, 0, i]}>
          <circleGeometry args={[r, 20]} />
          <meshStandardMaterial color="#1a1208" transparent opacity={0.5} roughness={1} />
        </mesh>
      ))}
      {Array.from({ length: 40 }, (_, i) => (
        <Box key={i} p={[-0.9 + ((i * 37) % 100) / 55, 0.008, -2.1 + ((i * 61) % 100) / 30]} s={[0.025, 0.012, 0.02]} c={i % 3 ? "#c89a4a" : "#6a5a3a"} e={false} />
      ))}
      {/* веник, прислонённый в правом дальнем углу, и совок (в v3 там стоит шкаф-пенал) */}
      {!v3 && <>
      <group position={[KW - 0.14, 0, KZ0 + 0.16]} rotation={[0.12, 0, -0.16]}>
        <mesh position={[0, 0.78, 0]}>
          <cylinderGeometry args={[0.016, 0.016, 1.05, 8]} />
          <meshStandardMaterial color="#8a6a3a" />
        </mesh>
        <mesh position={[0, 0.17, 0]}>
          <coneGeometry args={[0.13, 0.36, 14, 1, true]} />
          <meshStandardMaterial color="#c8a050" roughness={1} side={THREE.DoubleSide} />
        </mesh>
        <Box p={[0, 0.34, 0]} s={[0.07, 0.04, 0.07]} c="#7a2a2a" />
      </group>
      <Box p={[KW - 0.42, 0.02, KZ0 + 0.22]} s={[0.24, 0.03, 0.2]} c="#3a6a3a" />
      <Box p={[KW - 0.42, 0.06, KZ0 + 0.11]} s={[0.24, 0.1, 0.02]} c="#3a6a3a" />
      </>}
      {v3 && <>
        {/* холодильник: дверца на петле у задней кромки, внутри пусто и яркий холодный свет */}
        <Plane p={[L + 0.637, 0.95, -2.25]} s={[0.6, 1.7]} rot={[0, Math.PI / 2, 0]} c="#e8f4ff" emissive="#d8ecff" ei={1.6 * fridge} />
        {[0.55, 0.95, 1.35].map((y) => <Box key={y} p={[L + 0.6, y, -2.25]} s={[0.06, 0.015, 0.6]} c="#f0f6ff" />)}
        <group position={[L + 0.655, 0, -2.58]} rotation={[0, fridge * 1.7, 0]}>
          <Box p={[0, 0.9, 0.33]} s={[0.03, 1.76, 0.64]} c="#dcd8c8" />
          <Box p={[0.03, 1.3, 0.58]} s={[0.03, 0.3, 0.04]} c="#8a8a80" />
        </group>
        <pointLight position={[L + 0.9, 1.1, -2.25]} intensity={3.5 * fridge} distance={2.6} decay={1.6} color="#cfe6ff" />
        {/* микроволновка на холодильнике */}
        <Box p={[L + 0.32, 1.94, -2.25]} s={[0.45, 0.27, 0.55]} c="#d2cec0" />
        <Plane p={[L + 0.546, 1.94, -2.3]} s={[0.36, 0.2]} rot={[0, Math.PI / 2, 0]} c="#1a1a1a" />
        {/* шкаф-пенал в дальнем правом углу: отсюда выходит Валера */}
        <Box p={[1.0, 1.225, -2.31]} s={[0.56, 2.45, 0.56]} c="#6b4e2e" />
        <Plane p={[1.0, 1.2, -2.025]} s={[0.52, 2.38]} c="#040404" />
        <group position={[0.72, 0, -2.02]} rotation={[0, -pantry * 1.7, 0]}>
          <Box p={[0.28, 1.225, 0]} s={[0.56, 2.42, 0.03]} c="#7a5a36" />
          <Box p={[0.5, 1.15, 0.025]} s={[0.03, 0.14, 0.03]} c="#c9a24a" />
        </group>
        {/* стулья: Тёма сидит слева у стола, второй стул за столом */}
        {[[-0.32, -1.38, -1], [0.3, -2.48, 0]].map(([x, z, side], i) => (
          <group key={i} position={[x, 0, z]}>
            <Box p={[0, 0.33, 0]} s={[0.4, 0.04, 0.4]} c="#7a5a36" />
            {[[-0.17, -0.17], [0.17, -0.17], [-0.17, 0.17], [0.17, 0.17]].map(([dx, dz], j) => <Box key={j} p={[dx, 0.16, dz]} s={[0.04, 0.32, 0.04]} c="#5a4026" />)}
            <Box p={side ? [-0.19, 0.6, 0] : [0, 0.6, -0.19]} s={side ? [0.04, 0.5, 0.4] : [0.4, 0.5, 0.04]} c="#7a5a36" />
          </group>
        ))}
        {/* разорванная коробка из-под кириков и крошки на столе */}
        <group position={[0.3, 0.74, -1.9]} rotation={[0, 0.35, 0]}>
          <Box p={[0, 0.07, 0]} s={[0.26, 0.14, 0.18]} c="#b98a4a" />
          <Box p={[0.05, 0.16, 0.1]} s={[0.2, 0.012, 0.12]} rot={[-0.9, 0, 0.2]} c="#a8783a" />
          <Box p={[-0.14, 0.1, -0.02]} s={[0.012, 0.1, 0.16]} rot={[0, 0, 0.7]} c="#a8783a" />
        </group>
        {Array.from({ length: 22 }, (_, i) => <Box key={`c${i}`} p={[0.0 + ((i * 37) % 60) / 100, 0.745, -2.15 + ((i * 53) % 50) / 100]} s={[0.018, 0.012, 0.014]} rot={[0, i, 0]} c="#d8a02a" />)}
      </>}
      {/* ведро */}
      <mesh position={[KW - 0.3, 0.17, -0.05]}>
        <cylinderGeometry args={[0.15, 0.12, 0.32, 18]} />
        <meshStandardMaterial color="#7a8a8a" metalness={0.4} roughness={0.6} />
      </mesh>
      {/* газовая труба вдоль левой стены к плите */}
      <Box p={[L + 0.03, 1.02, -1.0]} s={[0.04, 0.04, 2.6]} c="#c8b828" />
      <Box p={[L + 0.03, 0.96, -1.6]} s={[0.04, 0.12, 0.04]} c="#c8b828" />
      {/* отклеенный угол обоев и трещины */}
      <mesh position={[-0.9, 2.3, KZ0 + 0.03]} rotation={[0.5, 0, 0.3]}>
        <planeGeometry args={[0.32, 0.26]} />
        <meshStandardMaterial color="#56633f" side={THREE.DoubleSide} />
      </mesh>
      <Box p={[0.95, 0.4, KZ0 + 0.012]} s={[0.35, 0.012, 0.004]} rot={[0, 0, 0.6]} c="#16120e" e={false} />
      <Box p={[-0.5, 2.2, KZ0 + 0.012]} s={[0.5, 0.012, 0.004]} rot={[0, 0, -0.3]} c="#16120e" e={false} />
      {/* липкая лента от мух у лампочки */}
      <Box p={[0.25, 2.3, -0.7]} s={[0.04, 0.55, 0.004]} c="#c8a848" e={false} />
      {/* старая чугунная батарея под окном */}
      <Box p={[0.25, 0.48, KZ0 + 0.08]} s={[0.9, 0.5, 0.1]} c="#8a8a82" />
      {[0, 1, 2, 3, 4, 5, 6, 7].map((i) => <Box key={i} p={[-0.15 + i * 0.115, 0.48, KZ0 + 0.14]} s={[0.05, 0.46, 0.03]} c="#6e6e68" e={false} />)}

      {/* голая лампочка на проводе */}
      <Box p={[0, 2.45, -0.9]} s={[0.012, 0.3, 0.012]} c="#16120e" e={false} />
      <mesh position={[0, 2.27, -0.9]}>
        <sphereGeometry args={[0.055, 16, 12]} />
        <meshBasicMaterial color={light > 0.5 ? "#fff0c0" : "#3a3428"} />
      </mesh>
    </>
  );
};

export const Kitchen3D = ({ light = 1, view, fridge = 0, pantry = 0, v3 = false }: { light?: number; view?: View; fridge?: number; pantry?: number; v3?: boolean }) => (
  <ThreeCanvas width={1080} height={1920} shadows="soft" dpr={1} gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.8, preserveDrawingBuffer: true }}>
    <Scene light={light} view={view} fridge={fridge} pantry={pantry} v3={v3} />
  </ThreeCanvas>
);
