import React from "react";
import { RoundedBox } from "@react-three/drei";
import * as THREE from "three";
import { glassTex, signTex } from "./tex";
import { Building, CityBelow, Car, Lamp, Tree } from "./world";
import type { V3 } from "./R6";

/* ══ Мир 3D для Roblox-ролика: улица, квартира, пентхаус, ночь/день, площадь, школа. Всё детерминировано. ══ */

const rnd = (i: number) => {
  const x = Math.sin(i * 12.9898) * 43758.5453;
  return x - Math.floor(x);
};

const wrap = (v: number, lo: number, hi: number) => {
  const span = hi - lo;
  return ((((v - lo) % span) + span) % span) + lo;
};

/* ── Текстуры: свой кэш по ключу (как в tex.ts) ── */
const CACHE = new Map<string, THREE.CanvasTexture>();

const canvasTex = (
  key: string,
  w: number,
  h: number,
  draw: (c: CanvasRenderingContext2D, w: number, h: number) => void,
  rep?: [number, number],
) => {
  const k = `${key}|${rep ? `${rep[0]}x${rep[1]}` : "1"}`;
  const hit = CACHE.get(k);
  if (hit) return hit;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const cx = cv.getContext("2d");
  if (cx) draw(cx, w, h);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = THREE.RepeatWrapping;
  t.wrapT = THREE.RepeatWrapping;
  if (rep) t.repeat.set(rep[0], rep[1]);
  CACHE.set(k, t);
  return t;
};

export const studsTex = (color: string, rep: [number, number]) =>
  canvasTex(
    `studs:${color}`,
    128,
    128,
    (c) => {
      c.fillStyle = color;
      c.fillRect(0, 0, 128, 128);
      for (let gy = 0; gy < 4; gy++) {
        for (let gx = 0; gx < 4; gx++) {
          const x = 16 + gx * 32;
          const y = 16 + gy * 32;
          c.fillStyle = "rgba(0,0,0,0.28)";
          c.beginPath();
          c.arc(x + 2, y + 2, 9, 0, Math.PI * 2);
          c.fill();
          c.fillStyle = "rgba(255,255,255,0.22)";
          c.beginPath();
          c.arc(x, y, 8, 0, Math.PI * 2);
          c.fill();
          c.fillStyle = "rgba(255,255,255,0.7)";
          c.beginPath();
          c.arc(x - 3, y - 3, 3, 0, Math.PI * 2);
          c.fill();
        }
      }
    },
    rep,
  );

const parquetTex = () =>
  canvasTex("parquet", 256, 256, (c, w, h) => {
    const tones = ["#b07a4a", "#a46c3f", "#bb8553", "#9c6538", "#c18d5c"];
    for (let r = 0; r < 8; r++) {
      const y = r * 32;
      const off = (r % 2) * 32;
      for (let k = -1; k < 4; k++) {
        const x = k * 64 + off;
        c.fillStyle = tones[(r * 3 + k * 7 + 10) % tones.length];
        c.fillRect(x, y, 64, 32);
        c.strokeStyle = "rgba(60,35,18,0.7)";
        c.lineWidth = 2;
        c.strokeRect(x, y, 64, 32);
        c.strokeStyle = "rgba(90,55,28,0.25)";
        c.beginPath();
        c.moveTo(x + 8, y + 10 + (k & 1) * 6);
        c.lineTo(x + 52, y + 12 + (k & 1) * 6);
        c.stroke();
      }
    }
    c.fillStyle = "rgba(0,0,0,0)";
    c.fillRect(0, 0, w, h);
  });

const rugTex = () =>
  canvasTex("rug", 256, 192, (c, w, h) => {
    c.fillStyle = "#8f2d2d";
    c.fillRect(0, 0, w, h);
    c.strokeStyle = "#e8c77a";
    c.lineWidth = 10;
    c.strokeRect(14, 14, w - 28, h - 28);
    c.fillStyle = "#2f5f6e";
    c.fillRect(40, 36, w - 80, h - 72);
    c.fillStyle = "#e8c77a";
    for (let i = 0; i < 5; i++) {
      for (let j = 0; j < 3; j++) {
        const x = 40 + ((w - 80) * (i + 0.5)) / 5;
        const y = 36 + ((h - 72) * (j + 0.5)) / 3;
        c.beginPath();
        c.moveTo(x, y - 9);
        c.lineTo(x + 9, y);
        c.lineTo(x, y + 9);
        c.lineTo(x - 9, y);
        c.closePath();
        c.fill();
      }
    }
  });

const skyTex = () =>
  canvasTex("sky", 64, 128, (c, w, h) => {
    const g = c.createLinearGradient(0, 0, 0, h);
    g.addColorStop(0, "#4fa3e0");
    g.addColorStop(1, "#cfeaff");
    c.fillStyle = g;
    c.fillRect(0, 0, w, h);
  });

const photoTex = () =>
  canvasTex("photo", 128, 96, (c, w, h) => {
    c.fillStyle = "#9fd3ef";
    c.fillRect(0, 0, w, h);
    c.fillStyle = "#6aa84f";
    c.fillRect(0, h * 0.7, w, h * 0.3);
    const people: [number, string][] = [
      [30, "#d8443a"],
      [64, "#2f6fd6"],
      [98, "#f0c419"],
    ];
    for (const [x, col] of people) {
      c.fillStyle = "#f2c9a0";
      c.beginPath();
      c.arc(x, 36, 8, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = col;
      c.fillRect(x - 10, 46, 20, 30);
    }
  });

const paintingTex = () =>
  canvasTex("painting", 128, 96, (c, w, h) => {
    c.fillStyle = "#1e3a5f";
    c.fillRect(0, 0, w, h);
    c.fillStyle = "#e0a458";
    c.beginPath();
    c.arc(90, 36, 18, 0, Math.PI * 2);
    c.fill();
    c.fillStyle = "#b5523b";
    c.fillRect(0, 62, w, 34);
    c.fillStyle = "#3f7d6b";
    c.fillRect(0, 78, w, 18);
  });

/* ── Мелкие блоки в стиле world.tsx ── */
const Blk = ({
  s,
  p,
  c,
  r = 0.75,
  m = 0,
  map,
  e,
  ei = 1,
  rot,
}: {
  s: V3;
  p: V3;
  c: string;
  r?: number;
  m?: number;
  map?: THREE.Texture;
  e?: string;
  ei?: number;
  rot?: V3;
}) => (
  <mesh position={p} rotation={rot} castShadow receiveShadow>
    <boxGeometry args={s} />
    <meshStandardMaterial color={c} roughness={r} metalness={m} map={map} emissive={e ?? "#000"} emissiveIntensity={e ? ei : 0} />
  </mesh>
);

/* ══════════════════════════ УЛИЦА ══════════════════════════ */

const Bench = ({ p, rot = 0 }: { p: V3; rot?: number }) => (
  <group position={p} rotation={[0, rot, 0]}>
    <Blk s={[4, 0.25, 1.2]} p={[0, 1.6, 0]} c="#8b5a2b" r={0.7} />
    <Blk s={[4, 1.2, 0.22]} p={[0, 2.4, -0.55]} c="#8b5a2b" r={0.7} />
    <Blk s={[0.2, 1.5, 1.2]} p={[-1.8, 0.75, 0]} c="#3a3f47" m={0.6} r={0.4} />
    <Blk s={[0.2, 1.5, 1.2]} p={[1.8, 0.75, 0]} c="#3a3f47" m={0.6} r={0.4} />
  </group>
);

const Bin = ({ p }: { p: V3 }) => (
  <group position={p}>
    <mesh position={[0, 1.3, 0]} castShadow receiveShadow>
      <cylinderGeometry args={[0.9, 0.8, 2.6, 14]} />
      <meshStandardMaterial color="#2f8a57" roughness={0.6} />
    </mesh>
    <mesh position={[0, 2.7, 0]} castShadow>
      <cylinderGeometry args={[0.97, 0.97, 0.25, 14]} />
      <meshStandardMaterial color="#23322a" roughness={0.5} />
    </mesh>
  </group>
);

const Hydrant = ({ p }: { p: V3 }) => (
  <group position={p}>
    <mesh position={[0, 0.15, 0]}>
      <cylinderGeometry args={[0.6, 0.6, 0.3, 14]} />
      <meshStandardMaterial color="#8f2a22" roughness={0.6} />
    </mesh>
    <mesh position={[0, 0.9, 0]} castShadow>
      <cylinderGeometry args={[0.45, 0.5, 1.8, 14]} />
      <meshStandardMaterial color="#d8443a" roughness={0.5} />
    </mesh>
    <mesh position={[0, 1.9, 0]} castShadow>
      <sphereGeometry args={[0.5, 14, 10]} />
      <meshStandardMaterial color="#c0392b" roughness={0.5} />
    </mesh>
  </group>
);

/* Облака: фиксированный набор, дрейф по f */
const CLOUDS = Array.from({ length: 8 }, (_, i) => {
  const parts = Array.from({ length: 3 + (rnd(i + 3) > 0.5 ? 1 : 0) }, (__, j) => ({
    p: [(j - 1.5) * 3.2 + (rnd(i * 7 + j) - 0.5) * 1.2, (rnd(i * 11 + j) - 0.5) * 1.2, 0] as V3,
    s: [2.6 + rnd(i * 5 + j) * 1.2, 1.4, 2.0] as V3,
  }));
  return { x: -110 + i * 30 + rnd(i) * 10, y: 35 + rnd(i + 1) * 20, z: -75 - rnd(i + 2) * 40, parts };
});

const Clouds = ({ f }: { f: number }) => (
  <>
    {CLOUDS.map((cl, i) => (
      <group key={i} position={[wrap(cl.x + f * 0.01, -120, 120), cl.y, cl.z]}>
        {cl.parts.map((pt, j) => (
          <mesh key={j} position={pt.p} scale={pt.s}>
            <sphereGeometry args={[1, 14, 10]} />
            <meshBasicMaterial color="#ffffff" />
          </mesh>
        ))}
      </group>
    ))}
  </>
);

const SIGNS: [string, string, string][] = [
  ["BANK", "#F5C542", "#1e3a8a"],
  ["SHOP", "#ffffff", "#d8443a"],
  ["CAFE", "#6b3e1f", "#f4e9d1"],
  ["SHOP", "#ffffff", "#d8443a"],
  ["CAFE", "#6b3e1f", "#f4e9d1"],
  ["SHOP", "#ffffff", "#d8443a"],
  ["CAFE", "#6b3e1f", "#f4e9d1"],
  ["SHOP", "#ffffff", "#d8443a"],
  ["CAFE", "#6b3e1f", "#f4e9d1"],
];

const SKYLINE = Array.from({ length: 20 }, (_, i) => ({
  x: (rnd(i) - 0.5) * 240,
  z: -60 - rnd(i + 30) * 60,
  h: 25 + rnd(i + 60) * 45,
  w: 8 + rnd(i + 90) * 6,
}));

export const StreetV3 = ({ night = false, f = 0 }: { night?: boolean; f?: number }) => (
  <group>
    {/* тротуар, бордюр, дорога */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.5, -2]} receiveShadow>
      <planeGeometry args={[120, 16]} />
      <meshStandardMaterial map={studsTex("#d9dce0", [30, 4])} roughness={0.9} />
    </mesh>
    <Blk s={[120, 0.5, 0.4]} p={[0, 0.25, 6.4]} c="#d9d4c7" r={0.8} />
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.01, 12.3]} receiveShadow>
      <planeGeometry args={[120, 11.4]} />
      <meshStandardMaterial color="#3a3d42" roughness={0.95} />
    </mesh>
    {/* пунктир по центру (пропуск у перехода) */}
    {Array.from({ length: 19 }, (_, k) => -54 + k * 6)
      .filter((x) => Math.abs(x) > 8)
      .map((x) => (
        <Blk key={`d${x}`} s={[3, 0.02, 0.25]} p={[x, 0.03, 12.3]} c="#ffffff" r={0.9} />
      ))}
    {/* зебра у x=0 */}
    {Array.from({ length: 8 }, (_, k) => (
      <Blk key={`z${k}`} s={[0.8, 0.02, 10.5]} p={[-5.6 + k * 1.6, 0.035, 12.3]} c="#f4f4f4" r={0.9} />
    ))}

    {/* передний план: скамейки, урны, гидранты, фонари */}
    <Bench p={[-30, 0, -1.5]} />
    <Bench p={[-10, 0, -1.5]} />
    <Bench p={[14, 0, -1.5]} />
    <Bin p={[-27, 0, 3.6]} />
    <Bin p={[9, 0, 3.6]} />
    <Bin p={[27, 0, 3.6]} />
    <Hydrant p={[-9, 0.5, 3.4]} />
    <Hydrant p={[30, 0.5, 3.4]} />
    {[-36, -20, -10, 10, 20, 36].map((x) => (
      <Lamp key={`l${x}`} p={[x, 0.5, 4.2]} on={night ? 1 : 0.3} />
    ))}

    {/* средний план: 9 домов, вывески, подоконники */}
    {Array.from({ length: 9 }, (_, i) => {
      const x = -52 + i * 13;
      const w = 11 + rnd(i) * 2;
      const h = 16 + rnd(i + 3) * 12;
      const [txt, fg, bg] = SIGNS[i];
      const sills: number[] = [];
      for (let y = 4; y < h - 1; y += 4) sills.push(y);
      return (
        <group key={`b${i}`} position={[x, 0, -17]}>
          <Building p={[0, 0, 0]} w={w} h={h} d={10} i={i} night={night} />
          <Blk s={[w * 0.6, 1.8, 0.25]} p={[0, 5.2, 5.2]} c="#ffffff" map={signTex(txt, fg, bg, 512, 128, 92)} r={0.6} />
          {sills.map((y) => (
            <Blk key={`s${y}`} s={[w * 0.85, 0.35, 0.5]} p={[0, y, 5.25]} c="#c9c2b4" r={0.8} />
          ))}
        </group>
      );
    })}
    {[-44, -24, -12, 13, 34].map((x) => (
      <Tree key={`t${x}`} p={[x, 0, -7.5]} s={0.9} />
    ))}
    <Car p={[-30, 0, 9.5]} c="#2f6fd6" />
    <Car p={[17, 0, 9.5]} c="#d64545" />
    <Car p={[-22, 0, 15]} c="#f0c419" sport />

    {/* дальний план: небоскрёбы и облака */}
    {SKYLINE.map((b, i) => (
      <mesh key={`sk${i}`} position={[b.x, b.h / 2, b.z]} castShadow={false}>
        <boxGeometry args={[b.w, b.h, b.w]} />
        <meshStandardMaterial
          map={glassTex([Math.ceil(b.w / 4), Math.ceil(b.h / 6)], night)}
          roughness={0.4}
          emissive={night ? "#ffcf7a" : "#000"}
          emissiveIntensity={night ? 0.15 : 0}
        />
      </mesh>
    ))}
    <Clouds f={f} />
  </group>
);

/* ══════════════════════════ КВАРТИРА ══════════════════════════ */

export const FRIDGE_TOP: V3 = [7, 7.2, -6.8];

export const HomeInterior = ({ f = 0 }: { f?: number }) => (
  <group>
    {/* пол: паркет, комната z∈[-8,8], x∈[-11,11] */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 0]} receiveShadow>
      <planeGeometry args={[22, 16]} />
      <meshStandardMaterial map={parquetTex()} roughness={0.7} />
    </mesh>

    {/* стены и плинтусы */}
    <Blk s={[22, 14, 0.5]} p={[0, 7, -8.25]} c="#f3ead6" r={0.95} />
    <Blk s={[0.5, 14, 16]} p={[-11.25, 7, 0]} c="#f3ead6" r={0.95} />
    <Blk s={[0.5, 14, 16]} p={[11.25, 7, 0]} c="#f3ead6" r={0.95} />
    <Blk s={[22, 0.6, 0.3]} p={[0, 0.3, -7.85]} c="#3b2a1e" r={0.5} />
    <Blk s={[0.3, 0.6, 16]} p={[-10.85, 0.3, 0]} c="#3b2a1e" r={0.5} />
    <Blk s={[0.3, 0.6, 16]} p={[10.85, 0.3, 0]} c="#3b2a1e" r={0.5} />

    {/* окно с небом на задней стене */}
    <Blk s={[6.6, 4.6, 0.2]} p={[-2, 8, -7.9]} c="#ffffff" r={0.5} />
    <mesh position={[-2, 8, -7.78]}>
      <planeGeometry args={[6, 4]} />
      <meshBasicMaterial map={skyTex()} />
    </mesh>
    <Blk s={[0.2, 4, 0.2]} p={[-2, 8, -7.75]} c="#ffffff" r={0.5} />
    <Blk s={[6, 0.2, 0.2]} p={[-2, 8, -7.75]} c="#ffffff" r={0.5} />

    {/* фото семьи на стене */}
    <Blk s={[2.6, 2.0, 0.15]} p={[4, 8.8, -7.9]} c="#6b4a2f" r={0.6} />
    <mesh position={[4, 8.8, -7.8]}>
      <planeGeometry args={[2.2, 1.6]} />
      <meshStandardMaterial map={photoTex()} roughness={0.8} />
    </mesh>

    {/* люстра */}
    <Blk s={[0.1, 2.6, 0.1]} p={[-1, 12.3, -2]} c="#2f3338" m={0.5} />
    <mesh position={[-1, 10.8, -2]}>
      <cylinderGeometry args={[0.9, 1.4, 1, 16]} />
      <meshStandardMaterial color="#f8f1dc" emissive="#ffd98a" emissiveIntensity={0.8 + Math.sin(f * 0.1) * 0.02} />
    </mesh>

    {/* ковёр */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-2, 0.02, 0.5]} receiveShadow>
      <planeGeometry args={[9, 6]} />
      <meshStandardMaterial map={rugTex()} roughness={0.95} />
    </mesh>

    {/* диван (бирюзовый) */}
    <Blk s={[7, 1.2, 2.8]} p={[-4, 1.2, -5.2]} c="#2a8c8c" r={0.9} />
    <Blk s={[7, 2.6, 0.9]} p={[-4, 2.9, -6.4]} c="#2a8c8c" r={0.9} />
    <Blk s={[0.9, 2.4, 2.8]} p={[-7.05, 1.9, -5.2]} c="#237575" r={0.9} />
    <Blk s={[0.9, 2.4, 2.8]} p={[-0.95, 1.9, -5.2]} c="#237575" r={0.9} />
    <Blk s={[3.1, 0.4, 2.4]} p={[-5.6, 1.9, -5.0]} c="#3aa3a3" r={0.95} />
    <Blk s={[3.1, 0.4, 2.4]} p={[-2.4, 1.9, -5.0]} c="#3aa3a3" r={0.95} />

    {/* книжный шкаф в левом углу */}
    <Blk s={[4, 7, 0.3]} p={[-8.8, 3.5, -7.85]} c="#7a5230" r={0.7} />
    <Blk s={[0.3, 7, 1.2]} p={[-10.65, 3.5, -7.4]} c="#7a5230" r={0.7} />
    <Blk s={[0.3, 7, 1.2]} p={[-6.95, 3.5, -7.4]} c="#7a5230" r={0.7} />
    {[0.6, 2.4, 4.2, 6.0].map((sy) => (
      <Blk key={`sh${sy}`} s={[3.4, 0.25, 1.2]} p={[-8.8, sy, -7.4]} c="#8a5f38" r={0.7} />
    ))}
    {[0.6, 2.4, 4.2].map((sy, row) =>
      Array.from({ length: 6 }, (_, k) => {
        const bh = 1.0 + rnd(row * 10 + k) * 0.8;
        const cols = ["#d8443a", "#2f6fd6", "#f0c419", "#2f8a57", "#9b5f8f", "#f4efe3"];
        return (
          <Blk
            key={`bk${row}${k}`}
            s={[0.45, bh, 1.0]}
            p={[-10.3 + k * 0.55, sy + 0.125 + bh / 2, -7.4]}
            c={cols[(row * 6 + k) % cols.length]}
            r={0.8}
          />
        );
      }),
    )}

    {/* холодильник: верх ровно y=7.2 (FRIDGE_TOP) */}
    <RoundedBox args={[3.2, 7.2, 2.8]} radius={0.25} smoothness={3} position={[7, 3.6, -6.8]} castShadow receiveShadow>
      <meshStandardMaterial color="#f5f7fa" roughness={0.35} />
    </RoundedBox>
    <Blk s={[3.1, 0.08, 0.05]} p={[7, 4.8, -5.37]} c="#8a929c" r={0.4} />
    <Blk s={[0.18, 1.4, 0.2]} p={[5.7, 5.8, -5.2]} c="#8a929c" m={0.6} r={0.3} />
    <Blk s={[0.18, 1.4, 0.2]} p={[5.7, 2.4, -5.2]} c="#8a929c" m={0.6} r={0.3} />

    {/* кухонный гарнитур с мойкой */}
    <Blk s={[6, 3.2, 2.4]} p={[1.8, 1.6, -6.8]} c="#c9a57a" r={0.7} />
    <Blk s={[6.2, 0.25, 2.6]} p={[1.8, 3.325, -6.8]} c="#e9e4da" r={0.4} />
    <Blk s={[2, 0.05, 1.2]} p={[1.8, 3.47, -6.8]} c="#9aa3ad" m={0.8} r={0.25} />
    <Blk s={[0.15, 1.2, 0.15]} p={[1.8, 4.0, -7.5]} c="#c8ccd2" m={0.9} r={0.2} />

    {/* горшечное растение */}
    <mesh position={[-9.5, 0.7, -4]} castShadow>
      <cylinderGeometry args={[0.7, 0.55, 1.4, 12]} />
      <meshStandardMaterial color="#b5523b" roughness={0.8} />
    </mesh>
    {[
      [-9.5, 2.4, -4],
      [-9.0, 2.9, -4.3],
      [-10.0, 2.8, -3.7],
      [-9.5, 3.2, -4.1],
    ].map((pos, i) => (
      <mesh key={`pl${i}`} position={pos as V3} castShadow>
        <sphereGeometry args={[0.9, 10, 8]} />
        <meshStandardMaterial color="#3f8f3a" roughness={0.9} />
      </mesh>
    ))}
  </group>
);

/* ══════════════════════════ ПЕНТХАУС ══════════════════════════ */

export const PenthouseV3 = ({ night = false, bolt = 0 }: { night?: boolean; bolt?: number }) => (
  <group>
    {/* полированный пол: x∈[-11,10], z∈[-7,8] */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-0.5, 0, 0.5]} receiveShadow>
      <planeGeometry args={[21, 15]} />
      <meshStandardMaterial color="#1c1f26" roughness={0.15} metalness={0.3} />
    </mesh>

    {/* стены и потолок */}
    <Blk s={[0.5, 14, 15]} p={[-11.25, 7, 0.5]} c="#1b1f29" r={0.6} />
    <Blk s={[0.5, 14, 15]} p={[10.25, 7, 0.5]} c="#1b1f29" r={0.6} />
    <Blk s={[21, 0.5, 15]} p={[-0.5, 14.25, 0.5]} c="#14171f" r={0.7} />

    {/* панорамные окна на z=-7: стекло + чёрные импосты */}
    <mesh position={[-0.5, 7, -7]}>
      <planeGeometry args={[21, 14]} />
      <meshStandardMaterial
        color="#9bc4e6"
        transparent
        opacity={0.28}
        roughness={0.05}
        metalness={0.2}
        depthWrite={false}
        emissive={bolt > 0.05 ? "#ffffff" : "#3b82f6"}
        emissiveIntensity={(night ? 0.18 : 0) + bolt * 3}
      />
    </mesh>
    {Array.from({ length: 7 }, (_, k) => (
      <Blk key={`mu${k}`} s={[0.14, 14, 0.25]} p={[-9 + k * 3, 7, -6.95]} c="#0b0c10" r={0.4} m={0.6} />
    ))}

    {/* город за окнами */}
    <group position={[0, 30, 0]}>
      <CityBelow night={night} />
    </group>

    {/* кровать: x≈-5 */}
    <Blk s={[6.4, 1.4, 8.6]} p={[-5, 0.7, -2.2]} c="#2b2420" r={0.5} />
    <Blk s={[6.6, 3.4, 0.4]} p={[-5, 1.7, -6.3]} c="#2b2420" r={0.5} />
    <Blk s={[6, 1.0, 8]} p={[-5, 1.9, -2.2]} c="#f5f5f0" r={0.9} />
    <Blk s={[2.4, 0.6, 1.3]} p={[-6.4, 2.6, -5.2]} c="#ffffff" r={0.95} />
    <Blk s={[2.4, 0.6, 1.3]} p={[-3.6, 2.6, -5.2]} c="#ffffff" r={0.95} />
    <Blk s={[6.3, 0.3, 5.2]} p={[-5, 2.45, -0.6]} c="#d4a53a" m={0.2} r={0.5} />

    {/* тумбочка с тёплой лампой */}
    <Blk s={[1.6, 1.4, 1.6]} p={[-9.3, 0.7, -5.5]} c="#2b2420" r={0.5} />
    <mesh position={[-9.3, 1.5, -5.5]} castShadow>
      <cylinderGeometry args={[0.25, 0.3, 0.8, 10]} />
      <meshStandardMaterial color="#d4a53a" metalness={0.8} roughness={0.3} />
    </mesh>
    <mesh position={[-9.3, 2.5, -5.5]}>
      <cylinderGeometry args={[0.6, 0.9, 0.9, 12]} />
      <meshStandardMaterial color="#fff1d0" emissive="#ffd27a" emissiveIntensity={0.9} />
    </mesh>

    {/* картина в золотой раме на левой стене */}
    <Blk s={[0.25, 3.8, 5]} p={[-10.8, 6, -1]} c="#c9a227" m={0.7} r={0.3} />
    <mesh position={[-10.6, 6, -1]} rotation={[0, Math.PI / 2, 0]}>
      <planeGeometry args={[4.2, 3.2]} />
      <meshStandardMaterial map={paintingTex()} roughness={0.7} />
    </mesh>

    {/* ковёр */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[-3.5, 0.02, 1.2]} receiveShadow>
      <planeGeometry args={[8.5, 6]} />
      <meshStandardMaterial map={rugTex()} roughness={0.95} />
    </mesh>

    {/* дверь на правой стене x=+10 и тёплая щель под ней */}
    <Blk s={[0.3, 7.6, 3.2]} p={[9.85, 4.0, 5]} c="#3a2415" r={0.5} />
    <mesh position={[9.5, 3.6, 4.2]}>
      <sphereGeometry args={[0.22, 12, 8]} />
      <meshStandardMaterial color="#d4a53a" metalness={0.9} roughness={0.25} />
    </mesh>
    <Blk s={[0.12, 0.2, 3.0]} p={[9.65, 0.1, 5]} c="#F59E0B" e="#F59E0B" ei={2} r={0.5} />
    <pointLight color="#F59E0B" intensity={6} distance={9} position={[8.5, 1.2, 5]} />
  </group>
);

/* ══════════════════════════ СВЕТ ══════════════════════════ */

export const NightLights = ({ door = 1 }: { door?: number }) => (
  <>
    <color attach="background" args={["#0F172A"]} />
    <fog attach="fog" args={["#0F172A", 18, 90]} />
    <hemisphereLight args={["#7486c4", "#252b45", 1.05]} />
    <ambientLight intensity={0.22} />
    <directionalLight color="#3B82F6" intensity={2.6} position={[-12, 14, -14]} castShadow />
    <directionalLight color="#a9b8ff" intensity={0.7} position={[6, 9, 16]} />
    <pointLight color="#F59E0B" intensity={30 * door} distance={16} position={[8.5, 3, 5]} />
  </>
);

export const DayLights = () => (
  <>
    <color attach="background" args={["#93C5FD"]} />
    <fog attach="fog" args={["#93C5FD", 60, 220]} />
    <hemisphereLight args={["#e0f2fe", "#c9b08a", 1.5]} />
    <directionalLight
      color="#fff1d6"
      intensity={2}
      position={[20, 40, 25]}
      castShadow
      shadow-mapSize={[2048, 2048]}
      shadow-camera-left={-35}
      shadow-camera-right={35}
      shadow-camera-top={35}
      shadow-camera-bottom={-35}
    />
  </>
);

/* ══════════════════════════ ПЛОЩАДЬ ══════════════════════════ */

export const Plaza = ({ f = 0 }: { f?: number }) => {
  const spray = 1 + Math.sin(f * 0.15) * 0.15;
  return (
    <group>
      {/* брусчатка с шипами; x∈[3,7], z∈[-2,2] оставлено пустым под автомат */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.02, -6]} receiveShadow>
        <planeGeometry args={[60, 40]} />
        <meshStandardMaterial map={studsTex("#d6d3cc", [15, 10])} roughness={0.9} />
      </mesh>

      {/* фонтан в центре (x=-4, z=-6) */}
      <mesh position={[-4, 0.6, -6]} castShadow receiveShadow>
        <cylinderGeometry args={[4.2, 4.4, 1.2, 24]} />
        <meshStandardMaterial color="#b8b2a6" roughness={0.8} />
      </mesh>
      <mesh position={[-4, 1.15, -6]} receiveShadow>
        <cylinderGeometry args={[3.8, 3.8, 0.1, 24]} />
        <meshStandardMaterial color="#7dd3fc" transparent opacity={0.8} roughness={0.1} metalness={0.2} />
      </mesh>
      <mesh position={[-4, 1.8, -6]} castShadow>
        <cylinderGeometry args={[0.4, 0.5, 1.4, 12]} />
        <meshStandardMaterial color="#b8b2a6" roughness={0.8} />
      </mesh>
      <mesh position={[-4, 3.6, -6]} scale={spray}>
        <sphereGeometry args={[0.5, 12, 8]} />
        <meshStandardMaterial color="#bae6fd" transparent opacity={0.7} roughness={0.1} />
      </mesh>

      {/* 4 скамейки вокруг фонтана */}
      <Bench p={[-4 + 7, 0, -6]} rot={Math.PI / 2} />
      <Bench p={[-4 - 7, 0, -6]} rot={Math.PI / 2} />
      <Bench p={[-4, 0, -6 + 7]} />
      <Bench p={[-4, 0, -6 - 7]} />

      <Tree p={[-15, 0, -3]} />
      <Tree p={[11, 0, -14]} />

      {/* ряд домов позади */}
      {Array.from({ length: 5 }, (_, i) => (
        <Building key={`pb${i}`} p={[-28 + i * 12, 0, -30]} w={10} h={16 + rnd(i) * 12} d={10} i={i + 2} />
      ))}
    </group>
  );
};

/* ══════════════════════════ ШКОЛЬНАЯ ПАРТА ══════════════════════════ */

export const SchoolDesk = ({ p }: { p: V3 }) => (
  <group position={p}>
    {/* столешница: верх на y≈3.0 */}
    <Blk s={[7, 0.4, 3.5]} p={[0, 2.8, 0]} c="#c08457" r={0.6} />
    {[-3.1, 3.1].map((x) =>
      [-1.4, 1.4].map((z) => (
        <Blk key={`dl${x}${z}`} s={[0.25, 2.8, 0.25]} p={[x, 1.4, z]} c="#6b7280" m={0.6} r={0.4} />
      )),
    )}
    <Blk s={[6.2, 0.2, 0.2]} p={[0, 0.9, -1.4]} c="#6b7280" m={0.6} r={0.4} />
    <Blk s={[6.2, 0.2, 0.2]} p={[0, 0.9, 1.4]} c="#6b7280" m={0.6} r={0.4} />

    {/* стул позади парты */}
    <Blk s={[3.2, 0.4, 3.2]} p={[0, 1.5, -1.6]} c="#c08457" r={0.6} />
    <Blk s={[3.2, 2.4, 0.3]} p={[0, 2.9, -3.0]} c="#c08457" r={0.6} />
    {[-1.4, 1.4].map((x) =>
      [-1.4, 1.4].map((dz) => (
        <Blk key={`cl${x}${dz}`} s={[0.2, 1.5, 0.2]} p={[x, 0.75, -1.6 + dz]} c="#6b7280" m={0.6} r={0.4} />
      )),
    )}
  </group>
);
