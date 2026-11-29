import React from "react";
import { RoundedBox } from "@react-three/drei";
import * as THREE from "three";
import { billTex, coinTex, glassTex, signTex, tileTex, wallTex } from "./tex";
import type { V3 } from "./R6";

/* ══ Блочный Roblox-мир: свет-пресеты, улица, переулок, банк, небоскрёб, пентхаус, дверь ══ */
const rnd = (i: number) => {
  const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453;
  return x - Math.floor(x);
};

type Preset = { bg: string; fog: [number, number]; sky: string; gnd: string; hemi: number; sun: string; sunI: number; sunP: V3; amb: number };
const PRE: Record<string, Preset> = {
  day: { bg: "#9fd2f5", fog: [55, 160], sky: "#dff1ff", gnd: "#c9b08a", hemi: 1.5, sun: "#fff0d2", sunI: 2.1, sunP: [28, 38, 22], amb: 0.25 },
  dusk: { bg: "#f6b27e", fog: [45, 140], sky: "#ffd6b0", gnd: "#9a7a6a", hemi: 1.35, sun: "#ffc08a", sunI: 2.0, sunP: [-30, 18, 16], amb: 0.22 },
  alley: { bg: "#1c2850", fog: [16, 60], sky: "#6f86d6", gnd: "#2a2440", hemi: 1.1, sun: "#a9bcff", sunI: 0.9, sunP: [8, 30, 10], amb: 0.12 },
  bank: { bg: "#efe0bf", fog: [30, 80], sky: "#fff4dc", gnd: "#c9ab7a", hemi: 1.45, sun: "#fff0d0", sunI: 1.6, sunP: [10, 30, 25], amb: 0.3 },
  sunset: { bg: "#ffa66a", fog: [80, 380], sky: "#ffdcb0", gnd: "#8a5b6a", hemi: 1.35, sun: "#ffbd7a", sunI: 2.2, sunP: [-10, 14, -30], amb: 0.25 },
  night: { bg: "#15204a", fog: [24, 170], sky: "#5a70c8", gnd: "#1c1a30", hemi: 0.95, sun: "#9fb2ff", sunI: 0.8, sunP: [-8, 20, -20], amb: 0.1 },
  void: { bg: "#06070f", fog: [6, 22], sky: "#3a4a80", gnd: "#000", hemi: 0.45, sun: "#b4c4ff", sunI: 1.1, sunP: [3, 10, 12], amb: 0.04 },
};

export const Lights = ({ kind, flash = 0, noBg = false }: { kind: keyof typeof PRE; flash?: number; noBg?: boolean }) => {
  const p = PRE[kind];
  const bg = new THREE.Color(p.bg).lerp(new THREE.Color("#ffffff"), flash);
  return (
    <>
      {!noBg && <color attach="background" args={[bg]} />}
      {!noBg && <fog attach="fog" args={[bg, p.fog[0], p.fog[1]]} />}
      <hemisphereLight args={[p.sky, p.gnd, p.hemi + flash * 2]} />
      <ambientLight intensity={p.amb} />
      <directionalLight
        position={p.sunP}
        color={p.sun}
        intensity={p.sunI + flash * 6}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-30}
        shadow-camera-right={30}
        shadow-camera-top={30}
        shadow-camera-bottom={-30}
        shadow-camera-far={120}
        shadow-bias={-0.0004}
        shadow-normalBias={0.03}
      />
    </>
  );
};

const Box = ({ s, p, c, r = 0.75, m = 0, e, ei = 1, map, rot, cast = true }: { s: V3; p: V3; c: string; r?: number; m?: number; e?: string; ei?: number; map?: THREE.Texture; rot?: V3; cast?: boolean }) => (
  <mesh position={p} rotation={rot} castShadow={cast} receiveShadow>
    <boxGeometry args={s} />
    <meshStandardMaterial color={c} roughness={r} metalness={m} map={map} emissive={e ?? "#000"} emissiveIntensity={e ? ei : 0} />
  </mesh>
);

export const Ground = ({ c = "#c9c4b8", c2 = "#bdb7aa", size = 220, rep = 55, p = [0, 0, 0] as V3, r = 0.85 }: { c?: string; c2?: string; size?: number; rep?: number; p?: V3; r?: number }) => (
  <mesh rotation={[-Math.PI / 2, 0, 0]} position={p} receiveShadow>
    <planeGeometry args={[size, size]} />
    <meshStandardMaterial map={tileTex(c, c2, [rep, rep])} roughness={r} />
  </mesh>
);

const PAL = [
  ["#b5523b", "#7fb2d9"],
  ["#d9c29a", "#6aa0cc"],
  ["#4f8f8a", "#bfe2f0"],
  ["#efe6cf", "#5f8fc4"],
  ["#5b7fae", "#d6ecff"],
  ["#c98a4b", "#8ec3e6"],
  ["#9b5f8f", "#b5d9f2"],
];

export const Building = ({ p, w, h, d = 10, i, night = false }: { p: V3; w: number; h: number; d?: number; i: number; night?: boolean }) => {
  const [base, win] = PAL[i % PAL.length];
  const t = wallTex(base, night ? (rnd(i) > 0.4 ? "#ffd27a" : "#1a2440") : win, [Math.round(w / 4), Math.round(h / 4)]);
  return (
    <group position={p}>
      <Box s={[w, h, d]} p={[0, h / 2, 0]} c="#ffffff" map={t} />
      <Box s={[w + 0.6, 0.8, d + 0.6]} p={[0, h + 0.4, 0]} c="#5c5148" />
      <Box s={[2.4, 3.6, 0.3]} p={[0, 1.8, d / 2 + 0.1]} c="#4a3426" />
      {i % 3 === 0 && (
        <mesh position={[0, 4.4, d / 2 + 0.9]} rotation={[0.5, 0, 0]} castShadow>
          <boxGeometry args={[w * 0.7, 0.2, 2]} />
          <meshStandardMaterial map={tileTex(i % 2 ? "#d8443a" : "#2f8a57", "#f4efe3", [6, 1], 8)} roughness={0.8} />
        </mesh>
      )}
    </group>
  );
};

export const Tree = ({ p, s = 1 }: { p: V3; s?: number }) => (
  <group position={p} scale={s}>
    <Box s={[0.7, 3.4, 0.7]} p={[0, 1.7, 0]} c="#6b4a2f" />
    <RoundedBox args={[3.2, 2.6, 3.2]} radius={0.5} smoothness={3} position={[0, 4.4, 0]} castShadow receiveShadow>
      <meshStandardMaterial color="#4f9a3a" roughness={0.85} />
    </RoundedBox>
    <RoundedBox args={[2.2, 1.6, 2.2]} radius={0.4} smoothness={3} position={[0.3, 6, 0.2]} castShadow>
      <meshStandardMaterial color="#5fb247" roughness={0.85} />
    </RoundedBox>
  </group>
);

export const Lamp = ({ p, on = 0.3 }: { p: V3; on?: number }) => (
  <group position={p}>
    <Box s={[0.3, 6.5, 0.3]} p={[0, 3.25, 0]} c="#2f3338" m={0.4} r={0.4} />
    <Box s={[1.6, 0.2, 0.3]} p={[0.7, 6.4, 0]} c="#2f3338" />
    <Box s={[0.8, 0.35, 0.6]} p={[1.3, 6.2, 0]} c="#fff6d8" e="#ffd98a" ei={on * 4} />
  </group>
);

export const Car = ({ p, rot = 0, c = "#2f6fd6", sport = false }: { p: V3; rot?: number; c?: string; sport?: boolean }) => (
  <group position={p} rotation={[0, rot, 0]}>
    <RoundedBox args={sport ? [5, 0.9, 2.2] : [4.4, 1.2, 2]} radius={0.25} smoothness={3} position={[0, sport ? 0.85 : 1.0, 0]} castShadow receiveShadow>
      <meshStandardMaterial color={c} roughness={0.25} metalness={0.5} />
    </RoundedBox>
    <RoundedBox args={sport ? [2.2, 0.62, 1.85] : [2.4, 0.95, 1.8]} radius={0.22} smoothness={3} position={[sport ? -0.3 : -0.2, sport ? 1.55 : 2.0, 0]} castShadow>
      <meshStandardMaterial color="#1b2430" roughness={0.1} metalness={0.7} />
    </RoundedBox>
    {sport && <Box s={[0.3, 0.5, 2.1]} p={[-2.3, 1.5, 0]} c={c} r={0.25} m={0.5} />}
    {sport && <Box s={[0.9, 0.08, 2.3]} p={[-2.4, 1.78, 0]} c="#111" r={0.3} />}
    {[-1, 1].map((x) =>
      [-1, 1].map((z) => (
        <mesh key={`${x}${z}`} position={[x * (sport ? 1.6 : 1.4), 0.5, z * 1.05]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.5, 0.5, 0.4, 18]} />
          <meshStandardMaterial color="#111" roughness={0.6} />
        </mesh>
      )),
    )}
    <Box s={[0.1, 0.25, 0.5]} p={[sport ? 2.5 : 2.2, 1.0, 0.65]} c="#fff" e="#fff6c8" ei={2} />
    <Box s={[0.1, 0.25, 0.5]} p={[sport ? 2.5 : 2.2, 1.0, -0.65]} c="#fff" e="#fff6c8" ei={2} />
  </group>
);

/* ── Улица Brookhaven-типа: тротуар, дорога, ряд домов, деревья, фонари ── */
export const Street = ({ night = false, lampOn = 0.3 }: { night?: boolean; lampOn?: number }) => (
  <group>
    <Ground />
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, 12]} receiveShadow>
      <planeGeometry args={[220, 11]} />
      <meshStandardMaterial color="#3b3d42" roughness={0.9} />
    </mesh>
    {Array.from({ length: 22 }, (_, i) => (
      <Box key={i} s={[2.4, 0.04, 0.3]} p={[-105 + i * 10, 0.04, 12]} c="#f2d23a" cast={false} />
    ))}
    <Box s={[220, 0.3, 0.5]} p={[0, 0.15, 6.4]} c="#9d978b" />
    {Array.from({ length: 11 }, (_, i) => {
      const w = 9 + rnd(i) * 4;
      return <Building key={i} p={[-60 + i * 12, 0, -17]} w={w} h={9 + Math.round(rnd(i + 9) * 4) * 4} i={i} night={night} />;
    })}
    {[-34, -22, -10, 10, 22, 34].map((x, i) => (
      <Tree key={x} p={[x + 2, 0, -9.5]} s={0.9 + rnd(i) * 0.25} />
    ))}
    {[-28, -14, 0, 14, 28].map((x) => (
      <Lamp key={x} p={[x + 6, 0, -7]} on={lampOn} />
    ))}
    <Car p={[17, 0, 9.5]} c="#e04a3b" />
    <Car p={[-20, 0, 14.5]} rot={Math.PI} c="#f2f2f2" />
  </group>
);

/* ── Тёмный переулок ── */
export const Alley = ({ neon = "#ff2fa0" }: { neon?: string }) => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[14, 90]} />
      <meshStandardMaterial color="#25262e" roughness={0.22} metalness={0.35} />
    </mesh>
    <Box s={[1, 18, 90]} p={[-5.5, 9, 0]} c="#ffffff" map={wallTex("#5b2e2a", "#2a3355", [22, 4], "#3a2a2a")} />
    <Box s={[1, 18, 90]} p={[5.5, 9, 0]} c="#ffffff" map={wallTex("#3d3a44", "#ffcf7a", [22, 4], "#2b2a33")} />
    <Box s={[12, 18, 1]} p={[0, 9, -34]} c="#2a2730" />
    <Box s={[3.2, 1.8, 1.7]} p={[-3.4, 0.9, -5]} c="#2f5a3a" r={0.5} />
    <Box s={[3.3, 0.2, 1.8]} p={[-3.4, 1.85, -5]} c="#254a2f" r={0.5} />
    <Box s={[1.2, 1.2, 1.2]} p={[3.6, 0.6, -3]} c="#8a6a45" />
    <Box s={[1, 1, 1]} p={[3.9, 1.7, -3.2]} c="#7a5a38" rot={[0, 0.4, 0]} />
    {[-8, -16, -24].map((z) => (
      <Box key={z} s={[0.25, 18, 0.25]} p={[-4.9, 9, z]} c="#55595f" m={0.6} r={0.4} />
    ))}
    <mesh position={[4.95, 6, -9]} rotation={[0, -Math.PI / 2, 0]}>
      <planeGeometry args={[5, 1.4]} />
      <meshBasicMaterial map={signTex("OPEN 24", neon, "#12030c", 1024, 256, 170)} toneMapped={false} />
    </mesh>
    <pointLight position={[3.8, 6, -9]} color={neon} intensity={30} distance={16} />
    <pointLight position={[-3, 9, -18]} color="#4f7bff" intensity={40} distance={30} />
    <pointLight position={[0, 6, 6]} color="#9fb6ff" intensity={14} distance={20} />
  </group>
);

/* ── Летающие купюры ── */
export const FlyingBills = ({ f, n = 46, r = 3.5, y0 = 0.5, center = [0, 0, 0] as V3 }: { f: number; n?: number; r?: number; y0?: number; center?: V3 }) => (
  <group position={center}>
    {Array.from({ length: n }, (_, i) => {
      const a = i * 2.39996 + f * (0.04 + rnd(i) * 0.03);
      const rr = r + rnd(i + 3) * 4;
      const y = y0 + ((i * 1.37 + f * (0.05 + rnd(i + 7) * 0.05)) % 10);
      return (
        <mesh key={i} position={[Math.cos(a) * rr, y, Math.sin(a) * rr]} rotation={[f * 0.1 + i, f * 0.07 + i * 2, i]}>
          <planeGeometry args={[0.9, 0.4]} />
          <meshStandardMaterial color="#9fd88a" map={billTex()} side={THREE.DoubleSide} roughness={0.8} />
        </mesh>
      );
    })}
  </group>
);

/* ── Банк ── */
export const Bank = () => (
  <group>
    <Ground c="#ece6d8" c2="#c2b8a3" size={60} rep={14} r={0.3} />
    <Box s={[60, 18, 1]} p={[0, 9, -16]} c="#efe3c7" />
    <Box s={[1, 18, 60]} p={[-17, 9, 0]} c="#e8dabb" />
    <Box s={[1, 18, 60]} p={[17, 9, 0]} c="#e8dabb" />
    {[-10, -5, 5, 10].map((x) =>
      [-10, -3].map((z) => (
        <group key={`${x}${z}`} position={[x, 0, z]}>
          <mesh position={[0, 6, 0]} castShadow receiveShadow>
            <cylinderGeometry args={[0.75, 0.75, 12, 20]} />
            <meshStandardMaterial color="#f4ede0" roughness={0.35} />
          </mesh>
          <Box s={[2, 0.6, 2]} p={[0, 0.3, 0]} c="#d6a73a" m={0.8} r={0.3} />
          <Box s={[2, 0.6, 2]} p={[0, 11.7, 0]} c="#d6a73a" m={0.8} r={0.3} />
        </group>
      )),
    )}
    <Box s={[16, 2.4, 2]} p={[0, 1.2, -12]} c="#5a3a22" r={0.4} />
    <Box s={[16.2, 0.2, 2.2]} p={[0, 2.5, -12]} c="#d6a73a" m={0.8} r={0.3} />
    <mesh position={[0, 11, -15.4]}>
      <planeGeometry args={[12, 3]} />
      <meshBasicMaterial map={signTex("BANK", "#ffd34f", "#2b2116")} toneMapped={false} />
    </mesh>
    <group position={[10.5, 4.5, -15.3]}>
      <mesh rotation={[Math.PI / 2, 0, 0]} castShadow>
        <cylinderGeometry args={[3.4, 3.4, 0.6, 32]} />
        <meshStandardMaterial color="#9aa3ad" metalness={0.85} roughness={0.3} />
      </mesh>
      {[0, 1, 2].map((i) => (
        <Box key={i} s={[5, 0.3, 0.3]} p={[0, 0, 0.45]} rot={[0, 0, (i * Math.PI) / 3]} c="#c9cfd6" m={0.9} r={0.25} />
      ))}
    </group>
    {[-8, 0, 8].map((x) => (
      <mesh key={x} position={[x, 15, -4]}>
        <sphereGeometry args={[0.9, 16, 12]} />
        <meshStandardMaterial color="#fff6d8" emissive="#ffe2a0" emissiveIntensity={2.5} />
      </mesh>
    ))}
  </group>
);

/* ── Небоскрёб с SOLD ── */
export const Tower = ({ sold }: { sold: number }) => (
  <group>
    <Ground />
    <Box s={[16, 80, 16]} p={[0, 40, -22]} c="#ffffff" map={glassTex([8, 40])} r={0.15} m={0.4} />
    <Box s={[17, 1.2, 17]} p={[0, 80.6, -22]} c="#d6dde6" m={0.6} r={0.3} />
    <Building p={[-20, 0, -18]} w={10} h={22} i={2} />
    <Building p={[20, 0, -18]} w={10} h={26} i={4} />
    {sold > 0 && (
      <mesh position={[0, 16, -13.6]} rotation={[0, 0, -0.18]} scale={sold}>
        <planeGeometry args={[13, 4]} />
        <meshBasicMaterial map={signTex("SOLD", "#ffffff", "#d81e2c")} toneMapped={false} />
      </mesh>
    )}
  </group>
);

/* ── Город внизу (вид с балкона пентхауса) ── */
export const CityBelow = ({ night = false }: { night?: boolean }) => (
  <group position={[0, -70, 0]}>
    <mesh rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[900, 900]} />
      <meshStandardMaterial color={night ? "#0a0d18" : "#5e6b70"} roughness={1} />
    </mesh>
    {Array.from({ length: 120 }, (_, i) => {
      const x = (rnd(i) - 0.5) * 420;
      const z = -40 - rnd(i + 50) * 340;
      const h = 20 + rnd(i + 99) * 70;
      const w = 10 + rnd(i + 7) * 14;
      return (
        <mesh key={i} position={[x, h / 2, z]}>
          <boxGeometry args={[w, h, w]} />
          <meshStandardMaterial map={glassTex([Math.ceil(w / 4), Math.ceil(h / 6)], night)} roughness={0.4} emissive={night ? "#ffcf7a" : "#000"} emissiveIntensity={night ? 0.15 : 0} />
        </mesh>
      );
    })}
  </group>
);

export const Penthouse = ({ night = false, sunset = true }: { night?: boolean; sunset?: boolean }) => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[30, 30]} />
      <meshStandardMaterial map={tileTex(night ? "#2a1e18" : "#6b4a33", night ? "#241a15" : "#5e412d", [10, 40], 2)} roughness={0.45} />
    </mesh>
    {/* стеклянное ограждение + золотой поручень */}
    <mesh position={[0, 0.9, -4]}>
      <boxGeometry args={[30, 1.8, 0.1]} />
      <meshStandardMaterial color="#bfe6ff" transparent opacity={0.22} roughness={0.05} metalness={0.2} />
    </mesh>
    <Box s={[30, 0.16, 0.24]} p={[0, 1.85, -4]} c="#ffc93c" m={0.9} r={0.2} />
    <CityBelow night={night} />
    {sunset && !night && (
      <mesh position={[-60, 6, -380]}>
        <sphereGeometry args={[28, 24, 16]} />
        <meshBasicMaterial color="#ffd27a" toneMapped={false} fog={false} />
      </mesh>
    )}
  </group>
);

/* ── Ночной интерьер пентхауса с окном и молнией ── */
export const NightRoom = ({ bolt }: { bolt: number }) => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[30, 30]} />
      <meshStandardMaterial map={tileTex("#1b1a22", "#15141b", [8, 8], 2)} roughness={0.25} metalness={0.2} />
    </mesh>
    {/* рама окна */}
    {[-9, -3, 3, 9].map((x) => (
      <Box key={x} s={[0.4, 14, 0.4]} p={[x, 7, -6]} c="#101016" m={0.5} r={0.3} />
    ))}
    <Box s={[20, 0.4, 0.4]} p={[0, 0.2, -6]} c="#101016" />
    <Box s={[20, 0.4, 0.4]} p={[0, 13.8, -6]} c="#101016" />
    <mesh position={[0, 7, -6.1]}>
      <planeGeometry args={[19, 13.6]} />
      <meshStandardMaterial color="#9ec3ff" transparent opacity={0.08 + bolt * 0.3} emissive="#cfe0ff" emissiveIntensity={bolt * 2} />
    </mesh>
    <group position={[0, -2, -10]}>
      <CityBelow night />
    </group>
    {bolt > 0.05 && (
      <group position={[4, 10, -60]}>
        {[
          [0, 22, -3, 12],
          [-3, 12, 2, 4],
          [2, 4, -2, -6],
          [-3, 12, -8, 6],
        ].map(([x1, y1, x2, y2], i) => {
          const dx = x2 - x1, dy = y2 - y1;
          const len = Math.hypot(dx, dy);
          return (
            <mesh key={i} position={[(x1 + x2) / 2, (y1 + y2) / 2, 0]} rotation={[0, 0, Math.atan2(dy, dx) - Math.PI / 2]}>
              <boxGeometry args={[0.6, len, 0.6]} />
              <meshBasicMaterial color="#e8f0ff" toneMapped={false} transparent opacity={bolt} fog={false} />
            </mesh>
          );
        })}
      </group>
    )}
    <Box s={[6, 1.2, 2.6]} p={[-6, 0.6, 2]} c="#2a2433" r={0.6} />
    <Box s={[6, 1.6, 0.8]} p={[-6, 1.4, 0.9]} c="#2a2433" r={0.6} />
  </group>
);

/* ── Коридор с дверью ── */
export const DoorHall = ({ knock, leak }: { knock: number; leak: number }) => (
  <group>
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[30, 30]} />
      <meshStandardMaterial map={tileTex("#22202a", "#1a1820", [8, 8], 2)} roughness={0.2} metalness={0.25} />
    </mesh>
    <Box s={[30, 14, 1]} p={[0, 7, -3.6]} c="#2b2530" />
    <group position={[knock * 0.03, 0, knock * 0.06]}>
      <Box s={[3.6, 6.6, 0.4]} p={[0, 3.45, -2.95]} c="#3a2418" r={0.5} />
      <Box s={[2.6, 2.4, 0.1]} p={[0, 4.9, -2.72]} c="#4a2e1e" r={0.5} />
      <Box s={[2.6, 2.4, 0.1]} p={[0, 1.95, -2.72]} c="#4a2e1e" r={0.5} />
      <mesh position={[1.35, 3.3, -2.6]} castShadow>
        <sphereGeometry args={[0.16, 14, 10]} />
        <meshStandardMaterial color="#ffc93c" metalness={0.9} roughness={0.2} />
      </mesh>
    </group>
    <Box s={[4.2, 0.4, 0.5]} p={[0, 6.95, -2.9]} c="#1a1418" />
    {/* щель под дверью: красный свет */}
    <mesh position={[0, 0.06, -2.7]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[3.4, 1.4]} />
      <meshBasicMaterial color="#ff2030" transparent opacity={0.12 + leak * 0.35} toneMapped={false} />
    </mesh>
    <pointLight position={[0, 0.4, -2.2]} color="#ff2a2a" intensity={6 + leak * 18} distance={8} />
    <pointLight position={[1.2, 5.5, 1.2]} color="#ffd9a0" intensity={45} distance={14} />
  </group>
);

export const Briefcase = ({ p, label }: { p: V3; label: THREE.Texture }) => (
  <group position={p}>
    <RoundedBox args={[2.4, 0.42, 1.6]} radius={0.08} smoothness={3} position={[0, 0.21, 0]} castShadow receiveShadow>
      <meshStandardMaterial color="#0d0d10" roughness={0.3} metalness={0.4} />
    </RoundedBox>
    <Box s={[2.42, 0.06, 1.62]} p={[0, 0.22, 0]} c="#c9a227" m={0.9} r={0.25} />
    <mesh position={[0, 0.43, 0.1]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[2.0, 0.55]} />
      <meshBasicMaterial map={label} toneMapped={false} transparent />
    </mesh>
  </group>
);

export const Coin = ({ p, rot = [0, 0, 0] as V3, s = 1 }: { p: V3; rot?: V3; s?: number }) => (
  <mesh position={p} rotation={rot} scale={s} castShadow>
    <cylinderGeometry args={[0.32, 0.32, 0.07, 32]} />
    <meshStandardMaterial attach="material-0" color="#d9a521" metalness={0.9} roughness={0.25} />
    <meshStandardMaterial attach="material-1" map={coinTex()} metalness={0.6} roughness={0.3} />
    <meshStandardMaterial attach="material-2" map={coinTex()} metalness={0.6} roughness={0.3} />
  </mesh>
);

/* ── Частицы: взрыв кубиков (смена скина) и искры ── */
export const Burst = ({ f, c, n = 70, center = [0, 3.2, 0] as V3, speed = 0.32, life = 34 }: { f: number; c: string; n?: number; center?: V3; speed?: number; life?: number }) => {
  if (f < 0 || f > life) return null;
  const k = f / life;
  return (
    <group position={center}>
      {Array.from({ length: n }, (_, i) => {
        const th = rnd(i) * Math.PI * 2;
        const ph = Math.acos(2 * rnd(i + 31) - 1);
        const v = speed * (0.5 + rnd(i + 61));
        const d = v * f;
        const s = (0.12 + rnd(i + 5) * 0.22) * (1 - k);
        return (
          <mesh key={i} position={[Math.sin(ph) * Math.cos(th) * d, Math.cos(ph) * d - 0.004 * f * f, Math.sin(ph) * Math.sin(th) * d]} rotation={[f * 0.2 + i, f * 0.15, 0]}>
            <boxGeometry args={[s, s, s]} />
            <meshBasicMaterial color={c} toneMapped={false} />
          </mesh>
        );
      })}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -3.1, 0]} scale={1 + f * 0.35}>
        <ringGeometry args={[0.9, 1.1, 48]} />
        <meshBasicMaterial color={c} transparent opacity={1 - k} toneMapped={false} side={THREE.DoubleSide} />
      </mesh>
    </group>
  );
};

export const Sparks = ({ f, p, c = "#ffd84a" }: { f: number; p: V3; c?: string }) => (
  <group position={p}>
    {Array.from({ length: 26 }, (_, i) => {
      const t0 = Math.floor(rnd(i) * 40);
      const age = (f - t0 + 400) % 22;
      const vx = (rnd(i + 3) - 0.5) * 0.25;
      const vy = 0.08 + rnd(i + 8) * 0.12;
      const x = (rnd(i + 11) - 0.5) * 2.8 + vx * age;
      const y = vy * age - 0.012 * age * age;
      const s = 0.09 * (1 - age / 22);
      return (
        <mesh key={i} position={[x, y, 0.1]}>
          <boxGeometry args={[s, s, s]} />
          <meshBasicMaterial color={c} toneMapped={false} />
        </mesh>
      );
    })}
  </group>
);

/* ── Тень с красными глазами ── */
export const Shadow = ({ p, eyes }: { p: V3; eyes: number }) => (
  <group position={p}>
    <Box s={[2.2, 2.2, 1]} p={[0, 3, 0]} c="#030304" r={1} />
    <Box s={[1.1, 2.1, 1]} p={[-0.55, 1, 0]} c="#030304" r={1} />
    <Box s={[1.1, 2.1, 1]} p={[0.55, 1, 0]} c="#030304" r={1} />
    <Box s={[1, 2.6, 1]} p={[-1.6, 2.9, 0]} c="#030304" r={1} />
    <Box s={[1, 2.6, 1]} p={[1.6, 2.9, 0]} c="#030304" r={1} />
    <Box s={[1.4, 1.3, 1.3]} p={[0, 4.75, 0]} c="#030304" r={1} />
    {[-0.3, 0.3].map((x) => (
      <mesh key={x} position={[x, 4.85, 0.67]}>
        <boxGeometry args={[0.3, 0.13, 0.02]} />
        <meshBasicMaterial color="#ff1020" transparent opacity={eyes} toneMapped={false} />
      </mesh>
    ))}
    <pointLight position={[0, 4.85, 1.4]} color="#ff1020" intensity={eyes * 3} distance={4} />
  </group>
);
