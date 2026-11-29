import React, { useMemo } from "react";
import { staticFile } from "remotion";
import { useGLTF } from "@react-three/drei";
import * as THREE from "three";
import { Model } from "./Model";
import { studsTex } from "./world3";

/* ══ Brookhaven-style suburban street, daylight (world4) ══
   Улица идёт вдоль X (x ∈ [−160, 160]). Камера стоит на тротуаре (z ∈ [−6, 6]) и смотрит вдоль улицы.
   Свободная зона для главных персонажей: x ∈ [−8, 8], z ∈ [−6, 6] — здесь нет высоких пропов.
   Дома смотрят фасадом на улицу (+Z для северной стороны, −Z для южной). */

const TINTS = ["#f1e3c6", "#cfe8f3", "#f7d6d0", "#d8f0d2", "#fff1b8", "#e3d7f5"];
const GRASS = "#7cc26b";
const LAWN = "#8ed27a";
const NORTH_HOUSE_Z = -19;
const SOUTH_HOUSE_Z = 40;

// Дом из GLB: стены с именем материала "tint" перекрашиваются, стёкла с именем "glass" светятся ночью.
const Bldg = ({ name, p, rot = 0, tint, night = false }: { name: string; p: [number, number, number]; rot?: number; tint?: string; night?: boolean }) => {
  const { scene } = useGLTF(staticFile(`models/${name}.glb`));
  const obj = useMemo(() => {
    const c = scene.clone(true);
    c.traverse((o) => {
      const m = o as THREE.Mesh;
      if (!m.isMesh) return;
      m.castShadow = true;
      m.receiveShadow = true;
      const mat = (m.material as THREE.MeshStandardMaterial).clone();
      const nm = mat.name.toLowerCase();
      if (tint && nm.includes("tint")) mat.color.set(tint);
      if (nm.includes("glass")) {
        mat.emissive = new THREE.Color("#ffb347");
        mat.emissiveIntensity = night ? 1.2 : 0;
      }
      m.material = mat;
    });
    return c;
  }, [scene, tint, night]);
  return <primitive object={obj} position={p} rotation={[0, rot, 0]} />;
};

const Flat = ({ x, z, w, h, color, y = 0.02 }: { x: number; z: number; w: number; h: number; color: string; y?: number }) => (
  <mesh position={[x, y, z]} rotation={[-Math.PI / 2, 0, 0]}>
    <planeGeometry args={[w, h]} />
    <meshStandardMaterial color={color} roughness={0.9} />
  </mesh>
);

// Один участок: газон, дом, дорожка, забор с калиткой, почтовый ящик, кусты и (через один) дерево.
const Lot = ({ x, side, k, night }: { x: number; side: -1 | 1; k: number; night: boolean }) => {
  const houseZ = side < 0 ? NORTH_HOUSE_Z : SOUTH_HOUSE_Z;
  const fenceZ = side < 0 ? -7 : 28;
  const frontZ = houseZ - side * 4.8;
  const rot = side < 0 ? 0 : Math.PI;
  const pathMid = (fenceZ + frontZ) / 2;
  const pathLen = Math.abs(frontZ - fenceZ);
  const lawnZ = side < 0 ? -18 : 39;
  const big = k % 2 === 1;
  return (
    <group>
      <Flat x={x} z={lawnZ} w={15} h={22} color={LAWN} y={0.03} />
      <Bldg name={big ? "house2" : "house"} p={[x, 0, houseZ]} rot={rot} tint={TINTS[k % TINTS.length]} night={night} />
      <mesh position={[x, 0.04, pathMid]}>
        <boxGeometry args={[2.2, 0.06, pathLen]} />
        <meshStandardMaterial color="#efe6d2" roughness={0.8} />
      </mesh>
      {/* забор с разрывом под дорожку */}
      <Model name="fence" p={[x - 6, 0, fenceZ]} rot={0} />
      <Model name="fence" p={[x + 6, 0, fenceZ]} rot={0} />
      <Model name="mailbox" p={[x + 1.4, 0, fenceZ - side * 0.9]} rot={side < 0 ? 0 : Math.PI} />
      <Model name="bush" p={[x - 5.8, 0, frontZ - side * 0.7]} />
      <Model name="bush" p={[x + 5.8, 0, frontZ - side * 0.7]} s={1.1} />
      {k % 2 === 0 && <Model name="tree" p={[x + 7.5, 0, houseZ]} />}
    </group>
  );
};

// Облако: три белых сферы, дрейфует по X (wrap внутри ±170).
const wrap = (v: number) => ((((v + 170) % 340) + 340) % 340) - 170;
const CLOUDS = Array.from({ length: 10 }, (_, i) => ({
  x0: -170 + ((i * 97) % 340),
  y: 30 + (i % 3) * 5,
  z: -70 + ((i * 53) % 140),
  sp: 0.02 + (i % 4) * 0.01,
}));
const Cloud = ({ x, y, z }: { x: number; y: number; z: number }) => (
  <group position={[x, y, z]}>
    <mesh scale={[6, 3, 3]}><sphereGeometry args={[1, 16, 12]} /><meshStandardMaterial color="#ffffff" roughness={1} /></mesh>
    <mesh position={[3.5, -0.4, 0.5]} scale={[4, 2.4, 2.6]}><sphereGeometry args={[1, 14, 10]} /><meshStandardMaterial color="#ffffff" roughness={1} /></mesh>
    <mesh position={[-3.4, -0.3, -0.4]} scale={[3.6, 2.2, 2.4]}><sphereGeometry args={[1, 14, 10]} /><meshStandardMaterial color="#ffffff" roughness={1} /></mesh>
  </group>
);

const HILL_COLOR = "#8fd17a";

export const SuburbStreet = ({ f = 0, night = false }: { f?: number; night?: boolean }) => {
  const lots: React.ReactNode[] = [];
  let k = 0;
  for (let x = -160; x <= 160; x += 16) {
    lots.push(<Lot key={`n${x}`} x={x} side={-1} k={k} night={night} />);
    k++;
  }
  for (let x = -160; x <= 160; x += 16) {
    lots.push(<Lot key={`s${x}`} x={x} side={1} k={k} night={night} />);
    k++;
  }
  const lamps: React.ReactNode[] = [];
  for (let x = -150; x <= 150; x += 20) {
    lamps.push(
      <group key={`lamp${x}`}>
        <Model name="lamp" p={[x, 0, 5]} rot={-Math.PI / 2} />
        {night && <pointLight color="#ffb866" intensity={14} distance={12} position={[x, 4.2, 6]} />}
      </group>,
    );
  }
  const benches: React.ReactNode[] = [];
  for (let i = 0; i < 10; i++) benches.push(<Model key={`bench${i}`} name="bench" p={[-135 + 30 * i, 0, 1.5]} />);
  const cars: React.ReactNode[] = [];
  for (let i = 0; i < 13; i++) {
    const x = -150 + 25 * i;
    cars.push(<Model key={`car${i}`} name={i % 3 === 0 ? "sportscar" : "car"} p={[x, 0, 8.5]} rot={i % 2 ? Math.PI : 0} />);
  }

  return (
    <group>
      {/* земля и полосы */}
      <Flat x={0} z={0} w={400} h={400} color={GRASS} y={-0.05} />
      <mesh position={[0, 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[320, 12]} />
        <meshStandardMaterial map={studsTex("#d9d4c8", [80, 2])} roughness={0.9} />
      </mesh>
      <mesh position={[0, 0.15, 6.2]}>
        <boxGeometry args={[320, 0.3, 0.4]} />
        <meshStandardMaterial color="#e8e4da" roughness={0.8} />
      </mesh>
      <Flat x={0} z={13.2} w={320} h={13.6} color="#4a4f57" y={0.01} />
      {Array.from({ length: 40 }, (_, i) => (
        <mesh key={`dash${i}`} position={[-156 + i * 8, 0.03, 13.2]}>
          <boxGeometry args={[4, 0.02, 0.25]} />
          <meshStandardMaterial color="#f5c542" />
        </mesh>
      ))}
      <mesh position={[0, 0.01, 23.1]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[320, 5.8]} />
        <meshStandardMaterial map={studsTex("#d9d4c8", [80, 1])} roughness={0.9} />
      </mesh>

      {/* участки с обеих сторон */}
      {lots}

      {/* уличная мебель (центральная зона x∈[−8,8] свободна) */}
      {lamps}
      {benches}
      {[-60, 40, 110].map((x) => (
        <Model key={`bin${x}`} name="bin" p={[x, 0, 4.2]} />
      ))}
      {[-25, 90].map((x) => (
        <Model key={`hyd${x}`} name="hydrant" p={[x, 0, 3.2]} />
      ))}
      {cars}

      {/* далёкий фон */}
      {[-140, -60, 20, 100, 170].map((x) => (
        <mesh key={`hillN${x}`} position={[x, -14, -120]} scale={[90, 30, 40]}>
          <sphereGeometry args={[1, 24, 16]} />
          <meshStandardMaterial color={HILL_COLOR} roughness={1} />
        </mesh>
      ))}
      {[-120, -20, 80, 170].map((x) => (
        <mesh key={`hillS${x}`} position={[x, -14, 140]} scale={[90, 30, 40]}>
          <sphereGeometry args={[1, 24, 16]} />
          <meshStandardMaterial color={HILL_COLOR} roughness={1} />
        </mesh>
      ))}
      {[-120, -60, 0, 60, 120].map((x, i) => (
        <mesh key={`towerN${x}`} position={[x, [28, 44, 36, 52, 30][i] / 2, -100]}>
          <boxGeometry args={[14, [28, 44, 36, 52, 30][i], 14]} />
          <meshStandardMaterial color={["#f3e9d2", "#dfe7ef", "#e9d8c4"][i % 3]} roughness={0.7} />
        </mesh>
      ))}
      {[-90, 30, 110].map((x, i) => (
        <mesh key={`towerS${x}`} position={[x, [34, 46, 30][i] / 2, 100]}>
          <boxGeometry args={[12, [34, 46, 30][i], 12]} />
          <meshStandardMaterial color={["#e9d8c4", "#f3e9d2", "#dfe7ef"][i]} roughness={0.7} />
        </mesh>
      ))}
      {CLOUDS.map((c, i) => (
        <Cloud key={`cloud${i}`} x={wrap(c.x0 + f * c.sp)} y={c.y} z={c.z} />
      ))}
    </group>
  );
};

/* Яркий мягкий дневной свет, как в Roblox. */
export const SuburbLights = () => (
  <>
    <color attach="background" args={["#a9d8ff"]} />
    <fog attach="fog" args={["#a9d8ff", 70, 260]} />
    <hemisphereLight args={["#eaf6ff", "#9ccf7a", 1.6]} />
    <directionalLight
      color="#fff1d6"
      intensity={2.2}
      position={[30, 45, 25]}
      castShadow
      shadow-mapSize={[2048, 2048]}
      shadow-camera-left={-40}
      shadow-camera-right={40}
      shadow-camera-top={40}
      shadow-camera-bottom={-40}
    />
  </>
);
