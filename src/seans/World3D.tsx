import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { random } from "remotion";

/** «Сеанс в восемь» — 3D плоский: двухтоновый toon, без теней и тумана, ровный фоновый свет. */
export type Loc = "foyer" | "porch" | "garages" | "city" | "kamorka";
export type Light = "morning" | "day" | "dusk" | "night";
type V3 = [number, number, number];

const GRAD = (() => {
  const d = new Uint8Array([120, 120, 120, 255, 255, 255, 255, 255]);
  const t = new THREE.DataTexture(d, 2, 1, THREE.RGBAFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
})();
const MC: Record<string, THREE.Material> = {};
const M = (c: string) => (MC[c] ??= new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD }));
const MB = (c: string) => (MC["b" + c] ??= new THREE.MeshBasicMaterial({ color: c }));

const Box = ({ p, s, c, r, basic }: { p: V3; s: V3; c: string; r?: V3; basic?: boolean }) => (
  <mesh position={p} rotation={r} material={basic ? MB(c) : M(c)}>
    <boxGeometry args={s} />
  </mesh>
);
const Cyl = ({ p, r, h, c, seg = 16, rot, basic }: { p: V3; r: number; h: number; c: string; seg?: number; rot?: V3; basic?: boolean }) => (
  <mesh position={p} rotation={rot} material={basic ? MB(c) : M(c)}>
    <cylinderGeometry args={[r, r, h, seg]} />
  </mesh>
);
const Plane = ({ p, s, c, r, map, basic }: { p: V3; s: [number, number]; c?: string; r?: V3; map?: THREE.Texture; basic?: boolean }) => (
  <mesh position={p} rotation={r}>
    <planeGeometry args={s} />
    {map ? <meshBasicMaterial map={map} transparent /> : basic ? <meshBasicMaterial color={c} /> : <meshToonMaterial color={c} gradientMap={GRAD} />}
  </mesh>
);

// ── текстуры canvas ──────────────────────────────────────────────
const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void) => {
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  return t;
};
const winTex = (seed: string, cols: number, rows: number, wall: string, lit: number) =>
  canvasTex(256, 256, (g) => {
    g.fillStyle = wall;
    g.fillRect(0, 0, 256, 256);
    const cw = 256 / cols, rh = 256 / rows;
    for (let y = 0; y < rows; y++)
      for (let x = 0; x < cols; x++) {
        const on = random(`${seed}${x}_${y}`) < lit;
        g.fillStyle = on ? "#e8c77a" : "#3a434b";
        g.fillRect(x * cw + cw * 0.22, y * rh + rh * 0.2, cw * 0.56, rh * 0.55);
      }
  });
const textTex = (lines: string[], bg: string, fg: string, w = 256, h = 360) =>
  canvasTex(w, h, (g) => {
    g.fillStyle = bg;
    g.fillRect(0, 0, w, h);
    g.fillStyle = fg;
    g.textAlign = "center";
    lines.forEach((l, i) => {
      g.font = `bold ${i === 0 ? 46 : 34}px sans-serif`;
      g.fillText(l, w / 2, 70 + i * 62);
    });
    g.strokeStyle = fg;
    g.lineWidth = 6;
    g.strokeRect(10, 10, w - 20, h - 20);
  });

/** Сапог «Сапогов» — плоская фигура */
const bootShape = (() => {
  const s = new THREE.Shape();
  s.moveTo(0, 0);
  s.lineTo(0.55, 0);
  s.quadraticCurveTo(0.68, 0.02, 0.66, 0.16);
  s.lineTo(0.28, 0.22);
  s.lineTo(0.26, 0.85);
  s.lineTo(0.0, 0.85);
  s.lineTo(0.02, 0.2);
  s.lineTo(0, 0);
  return s;
})();
const Boot = ({ p, scale = 1, drip = 1 }: { p: V3; scale?: number; drip?: number }) => (
  <group position={p} scale={scale}>
    <mesh material={MB("#a3342b")}>
      <shapeGeometry args={[bootShape]} />
    </mesh>
    {[0.05, 0.2, 0.45, 0.6].map((x, i) => {
      const l = (0.12 + random(`dr${i}`) * 0.25) * drip;
      return (
        <mesh key={i} position={[x, -l / 2, 0.001]} material={MB("#a3342b")}>
          <planeGeometry args={[0.025, l]} />
        </mesh>
      );
    })}
  </group>
);

const Clock = ({ p, hh, mm }: { p: V3; hh: number; mm: number }) => (
  <group position={p}>
    <mesh material={M("#d8d0bd")}>
      <circleGeometry args={[0.42, 32]} />
    </mesh>
    <mesh position={[0, 0, -0.01]} material={M("#3b2b26")}>
      <circleGeometry args={[0.47, 32]} />
    </mesh>
    {Array.from({ length: 12 }, (_, i) => (
      <mesh key={i} position={[Math.sin((i / 12) * Math.PI * 2) * 0.35, Math.cos((i / 12) * Math.PI * 2) * 0.35, 0.005]} material={MB("#3b2b26")}>
        <circleGeometry args={[0.025, 8]} />
      </mesh>
    ))}
    <group rotation={[0, 0, -((hh % 12) + mm / 60) / 12 * Math.PI * 2]}>
      <mesh position={[0, 0.1, 0.01]} material={MB("#2a1f1b")}>
        <planeGeometry args={[0.05, 0.22]} />
      </mesh>
    </group>
    <group rotation={[0, 0, -(mm / 60) * Math.PI * 2]}>
      <mesh position={[0, 0.15, 0.015]} material={MB("#2a1f1b")}>
        <planeGeometry args={[0.03, 0.32]} />
      </mesh>
    </group>
  </group>
);

/** Телевизор «Рубин» на тумбе; пустое место видика */
const Rubin = ({ p, t, staticOn }: { p: V3; t: number; staticOn: number }) => {
  const n = Math.floor(t * 30);
  const scr = staticOn > 0 ? `hsl(160,6%,${30 + random(`st${n}`) * 30 * staticOn}%)` : "#2b3533";
  return (
    <group position={p}>
      <Box p={[0, 0.4, 0]} s={[1.7, 0.8, 0.65]} c="#6b4a33" />
      <Box p={[0, 0.4, 0.33]} s={[1.6, 0.04, 0.01]} c="#4f3524" />
      {/* пустое место видика: светлый прямоугольник без пыли */}
      <Box p={[0.45, 0.805, 0.05]} s={[0.62, 0.01, 0.42]} c="#8a6a4f" />
      <Box p={[-0.2, 1.2, 0]} s={[1.05, 0.82, 0.75]} c="#4a3a2e" />
      <Box p={[-0.2, 1.2, 0.38]} s={[1.0, 0.76, 0.01]} c="#2d241d" />
      <mesh position={[-0.28, 1.21, 0.39]} material={MB(scr)}>
        <planeGeometry args={[0.72, 0.56]} />
      </mesh>
      <Cyl p={[0.2, 1.36, 0.39]} r={0.04} h={0.03} c="#c9b99a" rot={[Math.PI / 2, 0, 0]} />
      <Cyl p={[0.2, 1.2, 0.39]} r={0.04} h={0.03} c="#c9b99a" rot={[Math.PI / 2, 0, 0]} />
      {/* антенна-рога */}
      <Cyl p={[-0.35, 1.85, 0]} r={0.012} h={0.7} c="#9a9a92" rot={[0, 0, 0.45]} />
      <Cyl p={[-0.05, 1.85, 0]} r={0.012} h={0.7} c="#9a9a92" rot={[0, 0, -0.45]} />
    </group>
  );
};

const lampOn = (t: number, seed: string, amt: number) => {
  const n = Math.floor(t * 12);
  return random(`${seed}${n}`) < amt ? 0.25 : 1;
};

// ── Локации ──────────────────────────────────────────────────────
const Foyer = ({ t, hh, mm, poster, staticOn, flicker, night }: { t: number; hh: number; mm: number; poster: boolean; staticOn: number; flicker: number; night: boolean }) => {
  const posterTex = useMemo(() => textTex(["СЕАНС", "20:00", "«КОБРА»", "вход 1 руб."], "#c9a35c", "#3b2b26"), []);
  const salonTex = useMemo(() => textTex(["ВИДЕОСАЛОН"], "#2f3a3a", "#d8c9a0", 512, 110), []);
  const l = lampOn(t, "fl", flicker);
  return (
    <group>
      {/* пол — шахматка */}
      {Array.from({ length: 16 * 14 }, (_, i) => {
        const x = (i % 16) - 7.5, z = Math.floor(i / 16) - 9.5;
        return <Box key={i} p={[x, -0.05, z]} s={[1, 0.1, 1]} c={(i % 16 + Math.floor(i / 16)) % 2 ? "#a49a86" : "#6d6759"} />;
      })}
      <Box p={[0, 2.5, -6.05]} s={[16, 5, 0.1]} c="#5f7a72" />
      <Box p={[0, 0.6, -5.98]} s={[16, 1.2, 0.04]} c="#4a5f58" />
      <Box p={[-8.05, 2.5, -1]} s={[0.1, 5, 14]} c="#667f77" />
      <Box p={[8.05, 2.5, -1]} s={[0.1, 5, 14]} c="#667f77" />
      <Box p={[0, 5.05, -1]} s={[16, 0.1, 14]} c="#c9bfa8" />
      {[-5, 5].flatMap((x) => [-2.5, 2].map((z) => <Cyl key={`${x}${z}`} p={[x, 2.5, z]} r={0.36} h={5} c="#c9b99a" />))}
      {/* окна на левой стене */}
      {[-4, -0.8, 2.4].map((z) => (
        <group key={z}>
          <Plane p={[-7.98, 2.5, z]} s={[1.7, 2.7]} c={night ? "#1d2633" : "#8d9aa3"} r={[0, Math.PI / 2, 0]} basic />
          <Box p={[-7.96, 2.5, z]} s={[0.04, 2.7, 0.08]} c="#d8d0bd" />
          <Box p={[-7.96, 2.5, z]} s={[0.04, 0.08, 1.7]} c="#d8d0bd" />
        </group>
      ))}
      <Rubin p={[1.5, 0, -5.5]} t={t} staticOn={staticOn} />
      <Clock p={[2.75, 2.95, -5.98]} hh={hh} mm={mm} />
      {/* дверь видеосалона + замок */}
      <Box p={[-4, 1.2, -5.98]} s={[1.5, 2.5, 0.06]} c="#3b2b26" />
      <Box p={[-4, 1.15, -5.94]} s={[1.3, 2.3, 0.06]} c="#7a4b3a" />
      <Box p={[-4, 1.65, -5.9]} s={[1.0, 0.7, 0.02]} c="#6a3f30" />
      <Box p={[-4, 0.6, -5.9]} s={[1.0, 0.7, 0.02]} c="#6a3f30" />
      <Box p={[-3.6, 1.12, -5.88]} s={[0.22, 0.06, 0.04]} c="#8f8f88" />
      <group position={[-3.55, 1.0, -5.86]}>
        <mesh material={M("#9a9a92")} position={[0, 0.07, 0]}>
          <torusGeometry args={[0.06, 0.014, 8, 16, Math.PI]} />
        </mesh>
        <Box p={[0, -0.02, 0]} s={[0.14, 0.13, 0.05]} c="#6e6e66" />
        <Cyl p={[0, -0.04, 0.03]} r={0.012} h={0.01} c="#2a2a26" rot={[Math.PI / 2, 0, 0]} />
      </group>
      <Plane p={[-4, 2.75, -5.97]} s={[1.6, 0.34]} map={salonTex} />
      {poster && <Plane p={[-2.4, 1.75, -5.97]} s={[0.9, 1.26]} map={posterTex} />}
      {/* лампы под потолком */}
      {[-3, 1.5, 5].map((x) => (
        <group key={x}>
          <Cyl p={[x, 4.75, -2]} r={0.01} h={0.5} c="#3b2b26" />
          <mesh position={[x, 4.4, -2]} material={MB(l > 0.5 ? "#f2dca0" : "#6b6352")}>
            <sphereGeometry args={[0.18, 12, 8]} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

const Porch = ({ t }: { t: number }) => {
  const salonTex = useMemo(() => textTex(["ВИДЕОСАЛОН"], "#2f3a3a", "#d8c9a0", 512, 110), []);
  const dkTex = useMemo(() => textTex(["ДК «ТРАКТОРОСТРОИТЕЛЬ»"], "#b39a6a", "#5a4630", 900, 110), []);
  const prints = useMemo(() => Array.from({ length: 40 }, (_, i) => ({ x: -14 + i * 0.32 + (i % 2) * 0.25, z: 6.5 - i * 0.12 + (i % 2) * 0.3 })), []);
  return (
    <group>
      <Plane p={[0, 0, 0]} s={[90, 90]} c="#d4d8d2" r={[-Math.PI / 2, 0, 0]} />
      {/* выметенная полоса — следов нет */}
      <Plane p={[0, 0.012, 3]} s={[1.7, 11]} c="#6f716b" r={[-Math.PI / 2, 0, 0]} />
      {prints.map((f, i) => (
        <Plane key={i} p={[f.x, 0.015, f.z]} s={[0.14, 0.26]} c="#9aa09a" r={[-Math.PI / 2, 0, 0.3]} />
      ))}
      <Box p={[0, 4, -11]} s={[19, 8, 10]} c="#b39a6a" />
      <Box p={[0, 8.2, -11]} s={[19.4, 0.4, 10.4]} c="#d1c3a3" />
      {/* окна фасада */}
      {[-8, -6.2, 6.2, 8].flatMap((x) => [2.2, 5.2].map((y) => <Box key={`${x}${y}`} p={[x, y, -5.98]} s={[1.0, 1.8, 0.06]} c="#3e4a52" />))}
      <Box p={[0, 0.3, -4.75]} s={[8.4, 0.6, 2.5]} c="#9c958a" />
      {[0, 1, 2].map((k) => (
        <Box key={k} p={[0, 0.1 + k * 0.0, -3.1 + k * 0.4]} s={[4.5 - k * 0.6, 0.2 + (2 - k) * 0.2, 0.4]} c="#8f887c" />
      ))}
      {[-3, -1, 1, 3].map((x) => (
        <Cyl key={x} p={[x, 3.3, -4.2]} r={0.32} h={5.4} c="#e1d6bd" />
      ))}
      <Box p={[0, 6.4, -4.75]} s={[8.8, 0.8, 2.8]} c="#d1c3a3" />
      <mesh position={[0, 7.5, -4.75]} rotation={[Math.PI / 2, 0, 0]} scale={[4.6, 1, 1.4]} material={M("#c9b99a")}>
        <cylinderGeometry args={[1, 1, 2.8, 3]} />
      </mesh>
      <Plane p={[0, 6.4, -3.34]} s={[7, 0.6]} map={dkTex} />
      <Box p={[0, 2.2, -5.96]} s={[1.9, 3.2, 0.08]} c="#5a3d2c" />
      {/* боковая дверь салона со знаком «Сапогов» */}
      <Box p={[6.6, 1.2, -5.96]} s={[1.3, 2.4, 0.08]} c="#6a4434" />
      <Plane p={[6.6, 2.75, -5.9]} s={[1.6, 0.34]} map={salonTex} />
      <Boot p={[6.32, 0.95, -5.9]} scale={0.95} drip={Math.min(1, 0.6 + t * 0.05)} />
      {[-5, 5].map((x) => (
        <group key={x}>
          <Cyl p={[x, 2.2, -1.2]} r={0.08} h={4.4} c="#3d4148" />
          <mesh position={[x, 4.45, -1.2]} material={MB("#f2dca0")}>
            <sphereGeometry args={[0.2, 10, 8]} />
          </mesh>
        </group>
      ))}
      {[-11, 11, -14].map((x, i) => (
        <group key={x} position={[x, 0, -1 - i * 2]}>
          <Cyl p={[0, 2, 0]} r={0.2} h={4} c="#4a3c33" />
          <Cyl p={[0.6, 3.6, 0]} r={0.07} h={1.8} c="#4a3c33" rot={[0, 0, -0.7]} />
          <Cyl p={[-0.5, 3.3, 0.2]} r={0.07} h={1.6} c="#4a3c33" rot={[0.2, 0, 0.8]} />
        </group>
      ))}
    </group>
  );
};

const PanelHouse = ({ p, s, seed, lit, wall = "#8b8f8a" }: { p: V3; s: V3; seed: string; lit: number; wall?: string }) => {
  const tex = useMemo(() => winTex(seed, Math.max(3, Math.round(s[0] / 1.6)), Math.max(3, Math.round(s[1] / 1.4)), wall, lit), [seed, lit, wall, s]);
  return (
    <group position={p}>
      <Box p={[0, s[1] / 2, 0]} s={s} c={wall} />
      <Plane p={[0, s[1] / 2, s[2] / 2 + 0.01]} s={[s[0], s[1]]} map={tex} />
    </group>
  );
};

const Garages = ({ t, fire = true }: { t: number; fire?: boolean }) => {
  const cols = ["#8a5a44", "#5d6e57", "#5b6b78", "#7b6f5a", "#6e4f45", "#5d6e57", "#8a7a5a", "#5b6b78"];
  const fl = 0.85 + Math.sin(t * 17) * 0.1 + Math.sin(t * 29) * 0.05;
  return (
    <group>
      <Plane p={[0, 0, 0]} s={[120, 120]} c="#8d8b80" r={[-Math.PI / 2, 0, 0]} />
      <Plane p={[0, 0.01, 1]} s={[30, 4]} c="#6c6a62" r={[-Math.PI / 2, 0, 0]} />
      {cols.map((c, i) => {
        const x = -10.5 + i * 3.05;
        return (
          <group key={i} position={[x, 0, -5]}>
            <Box p={[0, 1.3, 0]} s={[3, 2.6, 6]} c={c} />
            <Box p={[0, 2.66, 0.2]} s={[3.1, 0.12, 6.5]} c="#4b4a45" />
            <Box p={[-0.68, 1.1, 3.01]} s={[1.3, 2.1, 0.04]} c="#4a4842" />
            <Box p={[0.68, 1.1, 3.01]} s={[1.3, 2.1, 0.04]} c="#55534c" />
            <Cyl p={[0, 1.1, 3.05]} r={0.03} h={0.3} c="#2a2a26" />
          </group>
        );
      })}
      {/* бочка с огнём */}
      <Cyl p={[1.5, 0.45, 0.2]} r={0.32} h={0.9} c="#5a4636" />
      {fire && (
        <mesh position={[1.5, 1.05 + fl * 0.1, 0.2]} scale={[1, fl, 1]} material={MB("#e8963c")}>
          <coneGeometry args={[0.26, 0.6, 7]} />
        </mesh>
      )}
      <Cyl p={[-4, 2.4, 1.2]} r={0.07} h={4.8} c="#3d4148" />
      <mesh position={[-3.6, 4.7, 1.2]} material={MB("#f2dca0")}>
        <sphereGeometry args={[0.18, 10, 8]} />
      </mesh>
      <PanelHouse p={[-6, 0, -26]} s={[22, 16, 9]} seed="gA" lit={0.35} />
      <PanelHouse p={[16, 0, -30]} s={[16, 25, 9]} seed="gB" lit={0.3} wall="#9a948a" />
    </group>
  );
};

const City = ({ t }: { t: number }) => {
  const blocks = useMemo(() => {
    const out: { p: V3; s: V3; seed: string; wall: string }[] = [];
    for (let i = 0; i < 70; i++) {
      const side = i % 2 ? 1 : -1;
      const gx = (i % 10) - 5, gz = Math.floor(i / 10) % 4;
      const h = 6 + random(`ch${i}`) * 14;
      out.push({ p: [gx * 11 + random(`cx${i}`) * 3, 0, side * (14 + gz * 11)], s: [8, h, 3.5], seed: `c${i}`, wall: random(`cw${i}`) > 0.5 ? "#8b8f8a" : "#9a948a" });
    }
    return out;
  }, []);
  return (
    <group>
      <Plane p={[0, 0, 0]} s={[400, 400]} c="#6f7468" r={[-Math.PI / 2, 0, 0]} />
      <Plane p={[0, 0.05, 0]} s={[400, 14]} c="#4d6168" r={[-Math.PI / 2, 0, 0]} />
      {/* мост через Волгу */}
      <Box p={[6, 2.2, 0]} s={[3, 0.5, 22]} c="#a39d90" />
      {[-5, 0, 5].map((z) => (
        <Box key={z} p={[6, 1.1, z]} s={[2.2, 2.2, 0.8]} c="#8f887c" />
      ))}
      {Array.from({ length: 11 }, (_, i) => (
        <mesh key={i} position={[6, 2.6, -10 + i * 2]} material={MB("#f2dca0")}>
          <sphereGeometry args={[0.18, 6, 4]} />
        </mesh>
      ))}
      {blocks.map((b, i) => (
        <PanelHouse key={i} p={b.p} s={b.s} seed={b.seed} wall={b.wall} lit={0.4} />
      ))}
      {/* завод */}
      <Box p={[-30, 4, -40]} s={[24, 8, 12]} c="#7a5e50" />
      {[-36, -30, -24].map((x, i) => (
        <group key={x}>
          <Cyl p={[x, 11, -42]} r={1} h={22} c={i % 2 ? "#b8a99a" : "#8a5a44"} />
          {[0, 1, 2].map((k) => {
            const ph = (t * 0.15 + k / 3 + i * 0.2) % 1;
            return (
              <mesh key={k} position={[x + ph * 6, 22 + ph * 8, -42]} scale={1 + ph * 2.5} material={MB("#8e9196")}>
                <sphereGeometry args={[1, 8, 6]} />
              </mesh>
            );
          })}
        </group>
      ))}
      {/* ДК */}
      <Box p={[18, 3, 26]} s={[10, 6, 6]} c="#b39a6a" />
      <Box p={[18, 6.3, 26]} s={[10.4, 0.6, 6.4]} c="#d1c3a3" />
    </group>
  );
};

const Kamorka = ({ t, flicker }: { t: number; flicker: number }) => {
  const l = lampOn(t, "kb", flicker);
  const sway = Math.sin(t * 2.2) * 0.06;
  return (
    <group>
      <Box p={[0, -0.05, 0]} s={[4.4, 0.1, 6]} c="#6d6151" />
      <Box p={[0, 0.7, -2.05]} s={[4.4, 1.4, 0.1]} c="#5f6e55" />
      <Box p={[0, 2.1, -2.05]} s={[4.4, 1.4, 0.1]} c="#c9bfa8" />
      <Box p={[-2.05, 0.7, 0.5]} s={[0.1, 1.4, 5]} c="#5f6e55" />
      <Box p={[-2.05, 2.1, 0.5]} s={[0.1, 1.4, 5]} c="#c9bfa8" />
      <Box p={[2.05, 1.4, 0.5]} s={[0.1, 2.8, 5]} c="#b8ae96" />
      <Box p={[0, 2.85, 0.5]} s={[4.4, 0.1, 5]} c="#a89f8a" />
      {/* окно: видны НАШИ гаражи */}
      <Plane p={[1.1, 1.75, -1.99]} s={[1.2, 1.0]} c="#2c3644" basic />
      <group position={[1.1, 1.4, -6]} scale={0.32}>
        {[-3, 0, 3].map((x, i) => (
          <Box key={x} p={[x, 1.3, 0]} s={[2.9, 2.6, 2]} c={["#8a5a44", "#5d6e57", "#5b6b78"][i]} />
        ))}
        <mesh position={[1.5, 1, 1.5]} material={MB("#e8963c")}>
          <sphereGeometry args={[0.35, 8, 6]} />
        </mesh>
      </group>
      <Box p={[1.1, 1.75, -1.97]} s={[1.3, 0.06, 0.05]} c="#d8d0bd" />
      <Box p={[1.1, 1.75, -1.97]} s={[0.06, 1.1, 0.05]} c="#d8d0bd" />
      <Box p={[1.1, 1.22, -1.9]} s={[1.4, 0.06, 0.2]} c="#d8d0bd" />
      {/* стол, табурет, чайник */}
      <Box p={[0.9, 0.75, -1.4]} s={[1.4, 0.06, 0.8]} c="#7a5a3e" />
      {[[0.3, -1.7], [1.5, -1.7], [0.3, -1.1], [1.5, -1.1]].map(([x, z], i) => (
        <Box key={i} p={[x, 0.37, z]} s={[0.06, 0.74, 0.06]} c="#5a4030" />
      ))}
      <Cyl p={[1.2, 0.9, -1.4]} r={0.12} h={0.22} c="#8a9a9a" />
      <Box p={[-0.2, 0.45, -1.2]} s={[0.45, 0.06, 0.45]} c="#7a5a3e" />
      {/* гвоздь и связка ключей — одного ключа нет */}
      <Cyl p={[-1.98, 1.66, -0.6]} r={0.012} h={0.08} c="#2a2a26" rot={[0, 0, Math.PI / 2]} />
      <group position={[-1.96, 1.6, -0.6]} rotation={[sway, 0, 0]}>
        <mesh rotation={[0, Math.PI / 2, 0]} material={M("#a8a59a")}>
          <torusGeometry args={[0.07, 0.008, 6, 20]} />
        </mesh>
        {[-0.9, -0.45, 0.45, 0.9].map((a, i) => (
          <group key={i} position={[0, -0.07 * Math.cos(a), 0.07 * Math.sin(a)]} rotation={[a * 0.6, 0, 0]}>
            <Box p={[0, -0.07, 0]} s={[0.006, 0.12, 0.025]} c={i % 2 ? "#c9a85c" : "#a8a59a"} />
            <Cyl p={[0, 0, 0]} r={0.022} h={0.006} c={i % 2 ? "#c9a85c" : "#a8a59a"} rot={[0, 0, Math.PI / 2]} />
          </group>
        ))}
      </group>
      {/* метла у стены */}
      <Cyl p={[1.85, 0.9, 1.2]} r={0.025} h={1.8} c="#8a6a4a" rot={[0, 0, 0.12]} />
      <mesh position={[1.75, 0.15, 1.2]} rotation={[0, 0, 0.12]} material={M("#a3884f")}>
        <coneGeometry args={[0.18, 0.4, 8]} />
      </mesh>
      {/* лампочка */}
      <Cyl p={[0, 2.6, 0]} r={0.008} h={0.5} c="#3b2b26" />
      <mesh position={[0, 2.3, 0]} material={MB(l > 0.5 ? "#f6e3a8" : "#5d5646")}>
        <sphereGeometry args={[0.07, 10, 8]} />
      </mesh>
    </group>
  );
};

const LIGHT: Record<Light, { bg: string; amb: number; dir: number; col: string }> = {
  morning: { bg: "#8f989c", amb: 1.05, dir: 1.4, col: "#e3e8ea" },
  day: { bg: "#9c9c94", amb: 1.0, dir: 1.5, col: "#f0ead8" },
  dusk: { bg: "#3d4656", amb: 0.85, dir: 1.1, col: "#ffd9a8" },
  night: { bg: "#1c2230", amb: 0.75, dir: 1.0, col: "#ffcf8f" },
};

const Cam = ({ pos, tgt, fov }: { pos: V3; tgt: V3; fov: number }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  cam.position.set(...pos);
  cam.fov = fov;
  cam.near = 0.05;
  cam.far = 600;
  cam.lookAt(...tgt);
  cam.updateProjectionMatrix();
  return null;
};

export type WorldProps = {
  loc: Loc;
  light: Light;
  t: number;
  pos: V3;
  tgt: V3;
  fov: number;
  hh?: number;
  mm?: number;
  poster?: boolean;
  staticOn?: number;
  flicker?: number;
};
export const World = ({ loc, light, t, pos, tgt, fov, hh = 19, mm = 20, poster = true, staticOn = 0, flicker = 0 }: WorldProps) => {
  const L = LIGHT[light];
  return (
    <>
      <color attach="background" args={[L.bg]} />
      <ambientLight intensity={L.amb} />
      <hemisphereLight args={["#e6e2d6", "#5a5a52", 0.35]} />
      <directionalLight position={[6, 10, 7]} intensity={L.dir} color={L.col} />
      <Cam pos={pos} tgt={tgt} fov={fov} />
      {loc === "foyer" && <Foyer t={t} hh={hh} mm={mm} poster={poster} staticOn={staticOn} flicker={flicker} night={light === "night" || light === "dusk"} />}
      {loc === "porch" && <Porch t={t} />}
      {loc === "garages" && <Garages t={t} />}
      {loc === "city" && <City t={t} />}
      {loc === "kamorka" && <Kamorka t={t} flicker={flicker} />}
    </>
  );
};
