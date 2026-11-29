import React, { useLayoutEffect, useRef } from "react";
import { useThree } from "@react-three/fiber";
import { RoundedBox } from "@react-three/drei";
import * as THREE from "three";
import { billTex, coinTex, faceTex, knitTex, phoneTex, tagTex, type Face, type TagStyle } from "./tex";

/* ══ R6-риг (Roblox-пропорции): ноги 1×2×1, торс 2×2×1, руки 1×2×1, голова 1.25×1.2×1.2.
   Иерархия: root → hips(ноги с пивотом в тазобедренном суставе) / torso → shoulders(пивот в плече) → кисть+предмет, neck → head. ══ */
export type V3 = [number, number, number];
export type Skin = "broke" | "hustle" | "boss" | "npc" | "rich";
export type TagSpec = { text: string; st: TagStyle; blink?: boolean; frame: number; scale?: number; y?: number };
export type R6P = {
  skin: Skin;
  face: Face;
  hero?: boolean;
  pos?: V3;
  rot?: number;
  scale?: number;
  walk?: number; // фаза шага, рад
  swing?: number; // амплитуда шага
  armL?: [number, number]; // [вперёд-вверх (−x), в сторону (z)]
  armR?: [number, number];
  head?: [number, number]; // [кивок, поворот]
  lean?: number;
  kneel?: number;
  frame?: number;
  tag?: TagSpec;
  phone?: "buy" | "market" | "dark" | "rules" | null;
  hold?: "mop" | "pan" | "shawarma" | "papers" | null;
  apron?: boolean;
  shades?: boolean;
  upside?: boolean;
  bill?: boolean;
  coin?: boolean;
  tint?: string;
  tone?: string; // цвет кожи
  pattern?: "knit" | "dots" | "stripes";
  hairStyle?: "short" | "long" | "cap";
  hair?: string;
  crownSpin?: number;
  crownY?: number;
};

const M = ({ c, r = 0.62, m = 0, e, ei = 1, map }: { c: string; r?: number; m?: number; e?: string; ei?: number; map?: THREE.Texture }) => (
  <meshStandardMaterial color={map ? "#ffffff" : c} map={map} roughness={r} metalness={m} emissive={e ?? "#000"} emissiveIntensity={e ? ei : 0} />
);
const Part = ({ s, p, c, r, m, e, ei, rad = 0.08, rot, map }: { s: V3; p: V3; c: string; r?: number; m?: number; e?: string; ei?: number; rad?: number; rot?: V3; map?: THREE.Texture }) => (
  <RoundedBox args={s} radius={rad} smoothness={3} position={p} rotation={rot} castShadow receiveShadow>
    <M c={c} r={r} m={m} e={e} ei={ei} map={map} />
  </RoundedBox>
);

const SKIN = "#f1c9a5";
type Look = { shirt: string; sleeve: string; pants: string; shoes: string; hand: string; gloss?: boolean };
const LOOK: Record<Skin, Look> = {
  broke: { shirt: "#5f6f86", sleeve: "#5a6a80", pants: "#34445f", shoes: "#2b2b30", hand: SKIN },
  hustle: { shirt: "#121216", sleeve: "#121216", pants: "#1b1b22", shoes: "#f2f2f2", hand: SKIN, gloss: true },
  boss: { shirt: "#f5f1e6", sleeve: "#f5f1e6", pants: "#efe9da", shoes: "#d9a521", hand: SKIN },
  npc: { shirt: "#8f969e", sleeve: "#8f969e", pants: "#3f5a8a", shoes: "#3a3d42", hand: SKIN },
  rich: { shirt: "#6b2659", sleeve: "#6b2659", pants: "#3e1736", shoes: "#111", hand: SKIN },
};

/* Ценник-билборд: всегда смотрит в камеру */
export const Tag = ({ t, y }: { t: TagSpec; y: number }) => {
  const ref = useRef<THREE.Group>(null);
  const cam = useThree((s) => s.camera);
  useLayoutEffect(() => {
    const g = ref.current;
    if (!g || !g.parent) return;
    g.parent.updateWorldMatrix(true, false);
    const pq = new THREE.Quaternion();
    g.parent.getWorldQuaternion(pq);
    g.quaternion.copy(pq.invert().multiply(cam.quaternion));
  });
  const { tex, aspect } = tagTex(t.text, t.st);
  const h = 1.0 * (t.scale ?? 1);
  const blink = t.blink ? (Math.sin(t.frame * 0.75) > -0.2 ? 1 : 0.35) : 1;
  const bob = Math.sin(t.frame * 0.12) * 0.08;
  return (
    <group ref={ref} position={[0, y + bob + (t.y ?? 0), 0]}>
      <mesh renderOrder={10}>
        <planeGeometry args={[h * aspect, h]} />
        <meshBasicMaterial map={tex} transparent opacity={blink} toneMapped={false} depthWrite={false} />
      </mesh>
    </group>
  );
};

export const Crown = ({ spin = 0 }: { spin?: number }) => (
  <group rotation={[0, spin, 0]}>
    <mesh castShadow>
      <cylinderGeometry args={[0.52, 0.48, 0.32, 24, 1, true]} />
      <meshStandardMaterial color="#ffc93c" metalness={0.9} roughness={0.22} emissive="#a86b00" emissiveIntensity={0.5} side={THREE.DoubleSide} />
    </mesh>
    {[0, 1, 2, 3, 4].map((i) => {
      const a = (i / 5) * Math.PI * 2;
      return (
        <group key={i}>
          <mesh position={[Math.sin(a) * 0.5, 0.3, Math.cos(a) * 0.5]} castShadow>
            <coneGeometry args={[0.11, 0.32, 4]} />
            <meshStandardMaterial color="#ffd34f" metalness={0.9} roughness={0.2} emissive="#a86b00" emissiveIntensity={0.5} />
          </mesh>
          <mesh position={[Math.sin(a) * 0.53, 0, Math.cos(a) * 0.53]}>
            <sphereGeometry args={[0.07, 10, 8]} />
            <meshStandardMaterial color={i % 2 ? "#e0164a" : "#1fb7ff"} emissive={i % 2 ? "#e0164a" : "#1fb7ff"} emissiveIntensity={0.8} />
          </mesh>
        </group>
      );
    })}
  </group>
);

export const PhoneMesh = ({ mode }: { mode: "buy" | "market" | "dark" | "rules" }) => (
  <group>
    <RoundedBox args={[0.56, 1.05, 0.08]} radius={0.04} smoothness={3} castShadow>
      <meshStandardMaterial color="#1a1c22" roughness={0.35} metalness={0.4} />
    </RoundedBox>
    <mesh position={[0, 0, 0.042]}>
      <planeGeometry args={[0.5, 0.97]} />
      <meshBasicMaterial map={phoneTex(mode)} toneMapped={false} />
    </mesh>
  </group>
);

/* предметы в правой руке (сэндвич: кисть → предмет) */
export const Held = ({ kind }: { kind: "mop" | "pan" | "shawarma" | "papers" }) => {
  if (kind === "mop")
    return (
      <group position={[0, -1.75, 0.2]} rotation={[0.5, 0, 0]}>
        <mesh position={[0, -1.2, 0]} castShadow>
          <cylinderGeometry args={[0.07, 0.07, 3.6, 10]} />
          <meshStandardMaterial color="#c58a4b" roughness={0.6} />
        </mesh>
        <mesh position={[0, -3.0, 0]} castShadow>
          <boxGeometry args={[1.1, 0.35, 0.5]} />
          <meshStandardMaterial color="#5fb7e8" roughness={0.9} />
        </mesh>
      </group>
    );
  if (kind === "pan")
    return (
      <group position={[0, -1.85, 0.5]} rotation={[-1.2, 0, 0]}>
        <mesh position={[0, -0.6, 0]} castShadow>
          <cylinderGeometry args={[0.07, 0.07, 1.0, 10]} />
          <meshStandardMaterial color="#222" roughness={0.5} />
        </mesh>
        <mesh position={[0, -1.35, 0]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <cylinderGeometry args={[0.6, 0.5, 0.16, 24]} />
          <meshStandardMaterial color="#2b2b30" metalness={0.6} roughness={0.35} />
        </mesh>
        <mesh position={[0, -1.35, 0.09]} rotation={[Math.PI / 2, 0, 0]}>
          <cylinderGeometry args={[0.26, 0.26, 0.04, 20]} />
          <meshStandardMaterial color="#ffd23a" roughness={0.6} />
        </mesh>
      </group>
    );
  if (kind === "shawarma")
    return (
      <group position={[0, -2.0, 0.45]} rotation={[0.2, 0, 0.1]}>
        <mesh castShadow>
          <cylinderGeometry args={[0.28, 0.22, 1.1, 16]} />
          <meshStandardMaterial color="#e9cf9a" roughness={0.85} />
        </mesh>
        <mesh position={[0, 0.58, 0]}>
          <cylinderGeometry args={[0.27, 0.28, 0.12, 16]} />
          <meshStandardMaterial color="#8a4a22" roughness={0.8} />
        </mesh>
        <mesh position={[0, 0.66, 0.05]}>
          <sphereGeometry args={[0.12, 10, 8]} />
          <meshStandardMaterial color="#4fae3a" roughness={0.8} />
        </mesh>
      </group>
    );
  return (
    <group position={[0, -1.95, 0.5]} rotation={[-0.9, 0, 0]}>
      {[0, 1, 2].map((i) => (
        <mesh key={i} position={[i * 0.05, i * 0.03, -i * 0.02]} rotation={[0, 0, (i - 1) * 0.15]}>
          <boxGeometry args={[0.8, 1.0, 0.02]} />
          <meshStandardMaterial color="#f5f5ef" roughness={0.9} />
        </mesh>
      ))}
    </group>
  );
};

export const R6 = (p: R6P) => {
  const L = LOOK[p.skin];
  const f = p.frame ?? 0;
  const sw = p.swing ?? 0.7;
  const ph = p.walk ?? 0;
  const walking = p.walk !== undefined;
  const legA = walking ? Math.sin(ph) * sw : 0;
  const k = p.kneel ?? 0;
  const breathe = Math.sin(f * 0.09) * 0.025;
  const bob = walking ? Math.abs(Math.cos(ph)) * 0.12 : 0;
  const aL = p.armL ?? [0, 0];
  const aR = p.armR ?? [0, 0];
  const armSwing = walking ? -legA * 0.85 : Math.sin(f * 0.09) * 0.03;
  const hd = p.head ?? [0, 0];
  const hair = p.hair ?? (p.skin === "npc" ? "#4a4038" : "#5a3a24");
  const tagY = 6.75 + (p.skin === "boss" && p.hero ? 0.65 : 0);
  const shirtR = L.gloss ? 0.22 : 0.68;
  const shirtM = L.gloss ? 0.35 : 0;
  const tone = p.tone ?? SKIN;
  const knit = p.skin === "broke" || p.skin === "npc" ? knitTex(p.tint ?? L.shirt, [1, 1], p.pattern ?? "knit") : undefined;
  const shirt = p.tint ?? L.shirt;
  const sleeve = p.tint ?? L.sleeve;

  const arm = (side: -1 | 1) => {
    const a = side < 0 ? aL : aR;
    const rx = -a[0] + (side < 0 ? armSwing : -armSwing);
    const rz = side * a[1];
    return (
      <group position={[side * 1.5, 3.75, 0]} rotation={[rx, 0, rz]}>
        <Part s={[0.98, 1.6, 0.98]} p={[0, -0.55, 0]} c={sleeve} r={shirtR} m={shirtM} map={knit} />
        <Part s={[0.94, 0.5, 0.94]} p={[0, -1.5, 0]} c={tone} rad={0.12} />
        {p.skin === "hustle" && <Part s={[0.06, 1.5, 0.06]} p={[side * 0.5, -0.55, 0.2]} c="#00F0FF" e="#00F0FF" ei={2.2} rad={0.02} />}
        {p.skin === "boss" && <Part s={[1.0, 0.12, 1.0]} p={[0, -1.22, 0]} c="#ffc93c" m={0.9} r={0.25} rad={0.03} />}
        {p.skin === "rich" && side > 0 && <Part s={[1.0, 0.16, 1.0]} p={[0, -1.18, 0]} c="#ffcf40" m={0.9} r={0.2} rad={0.03} />}
        {side < 0 && p.hero && p.phone !== null && (
          <group position={[0, -1.75, 0.5]} rotation={[0.25, 0, 0]}>
            <PhoneMesh mode={p.phone ?? "dark"} />
          </group>
        )}
        {side > 0 && p.hold && <Held kind={p.hold} />}
        {side > 0 && p.coin && (
          <mesh position={[0, -1.85, 0.45]} rotation={[Math.PI / 2, 0, 0]} castShadow>
            <cylinderGeometry args={[0.36, 0.36, 0.08, 32]} />
            <meshStandardMaterial attach="material-0" color="#d9a521" metalness={0.9} roughness={0.25} />
            <meshStandardMaterial attach="material-1" map={coinTex()} metalness={0.6} roughness={0.3} />
            <meshStandardMaterial attach="material-2" map={coinTex()} metalness={0.6} roughness={0.3} />
          </mesh>
        )}
        {side > 0 && p.bill && (
          <mesh position={[0, -1.85, 0.55]} rotation={[-0.3, 0, 0.15]}>
            <planeGeometry args={[1.05, 0.45]} />
            <meshStandardMaterial map={billTex()} side={THREE.DoubleSide} roughness={0.8} />
          </mesh>
        )}
      </group>
    );
  };

  return (
    <group position={p.pos} rotation={[0, p.rot ?? 0, p.upside ? Math.PI : 0]} scale={p.scale ?? 1}>
      <group position={[0, bob - k * 1.5, 0]}>
        {/* ноги: пивот в тазобедренном суставе; при коленях — назад горизонтально, целые */}
        {[-1, 1].map((s) => (
          <group key={s} position={[s * 0.5, 2, 0]} rotation={[k * 1.45 + (walking ? s * legA : 0), 0, 0]}>
            <Part s={[0.98, 1.65, 0.98]} p={[0, -0.85, 0]} c={L.pants} />
            <Part s={[1.0, 0.4, 1.06]} p={[0, -1.8, 0.03]} c={L.shoes} />
          </group>
        ))}
        <group rotation={[(p.lean ?? 0) + k * 0.2, 0, 0]} position={[0, 2, 0]}>
          <group position={[0, -2 + breathe, 0]}>
            {/* торс */}
            <Part s={[2, 2, 1]} p={[0, 3, 0]} c={shirt} r={shirtR} m={shirtM} rad={0.1} map={knit} />
            {p.skin === "broke" && (
              <>
                <Part s={[1.55, 0.6, 0.45]} p={[0, 3.85, -0.62]} c="#56657a" rad={0.18} />
                <Part s={[1.25, 0.5, 0.06]} p={[0, 2.45, 0.51]} c="#4d5c72" rad={0.03} />
                <Part s={[0.52, 0.46, 0.06]} p={[0.48, 3.15, 0.52]} c="#8b6b45" rad={0.03} rot={[0, 0, 0.12]} />
                <Part s={[0.06, 0.7, 0.04]} p={[-0.2, 3.35, 0.53]} c="#d8d8d8" rad={0.01} />
                <Part s={[0.06, 0.7, 0.04]} p={[0.2, 3.35, 0.53]} c="#d8d8d8" rad={0.01} />
              </>
            )}
            {p.skin === "hustle" && (
              <>
                <Part s={[2.04, 0.22, 1.04]} p={[0, 2.12, 0]} c="#24242c" rad={0.05} />
                <Part s={[1.3, 0.2, 1.08]} p={[0, 3.92, 0]} c="#24242c" rad={0.05} />
                <Part s={[0.05, 1.8, 0.04]} p={[0, 3, 0.52]} c="#00F0FF" e="#00F0FF" ei={2.4} rad={0.01} />
                <Part s={[2.02, 0.05, 0.04]} p={[0, 2.35, 0.52]} c="#00F0FF" e="#00F0FF" ei={2.4} rad={0.01} />
                <mesh position={[0, 3.5, 0.56]} rotation={[1.25, 0, 0]} castShadow>
                  <torusGeometry args={[0.56, 0.07, 10, 28]} />
                  <meshStandardMaterial color="#ffc93c" metalness={0.95} roughness={0.18} emissive="#7a4b00" emissiveIntensity={0.4} />
                </mesh>
                <Part s={[0.32, 0.4, 0.08]} p={[0, 2.95, 0.58]} c="#ffc93c" m={0.95} r={0.18} rad={0.05} />
              </>
            )}
            {p.skin === "boss" && (
              <>
                <Part s={[0.18, 1.3, 0.05]} p={[-0.32, 3.25, 0.52]} c="#ffc93c" m={0.9} r={0.25} rad={0.02} rot={[0, 0, 0.32]} />
                <Part s={[0.18, 1.3, 0.05]} p={[0.32, 3.25, 0.52]} c="#ffc93c" m={0.9} r={0.25} rad={0.02} rot={[0, 0, -0.32]} />
                <Part s={[0.22, 1.0, 0.05]} p={[0, 3.2, 0.53]} c="#d99a12" m={0.6} r={0.3} rad={0.03} />
                {[2.55, 2.25].map((y) => (
                  <Part key={y} s={[0.12, 0.12, 0.05]} p={[0.25, y, 0.53]} c="#ffc93c" m={0.9} rad={0.03} />
                ))}
              </>
            )}
            {p.skin === "rich" && (
              <>
                <Part s={[0.5, 1.1, 0.05]} p={[0, 3.3, 0.52]} c="#f4f4f4" rad={0.02} />
                <Part s={[0.16, 0.9, 0.05]} p={[0, 3.25, 0.54]} c="#111" rad={0.02} />
              </>
            )}
            {arm(-1)}
            {arm(1)}
            {/* шея → голова */}
            {p.apron && (
              <>
                <Part s={[1.7, 1.9, 0.06]} p={[0, 2.85, 0.53]} c="#ff7fb5" rad={0.05} />
                <Part s={[0.9, 0.5, 0.05]} p={[0, 2.4, 0.57]} c="#ffc2dc" rad={0.03} />
              </>
            )}
            <group position={[0, 4.05, 0]} rotation={[hd[0], hd[1], 0]}>
              <group position={[0, 0.62, 0]}>
                <RoundedBox args={[1.25, 1.2, 1.2]} radius={0.28} smoothness={4} castShadow receiveShadow>
                  <meshStandardMaterial color={tone} roughness={0.6} />
                </RoundedBox>
                <mesh position={[0, 0, 0.605]}>
                  <planeGeometry args={[1.15, 1.15]} />
                  <meshStandardMaterial map={faceTex(p.face, !!p.hero)} transparent roughness={0.7} polygonOffset polygonOffsetFactor={-2} />
                </mesh>
                {p.hero ? (
                  <>
                    {/* асимметричная гладкая чёлка (над бровями, не закрывает глаза) */}
                    <RoundedBox args={[0.78, 0.2, 0.16]} radius={0.08} smoothness={4} position={[-0.2, 0.34, 0.6]} rotation={[0, 0, 0.2]} castShadow>
                      <meshStandardMaterial color="#231d2b" roughness={0.45} />
                    </RoundedBox>
                    <RoundedBox args={[0.3, 0.3, 0.14]} radius={0.12} smoothness={4} position={[0.3, 0.3, 0.6]} rotation={[0, 0, -0.35]} castShadow>
                      <meshStandardMaterial color="#231d2b" roughness={0.45} />
                    </RoundedBox>
                    <RoundedBox args={[0.16, 0.44, 0.62]} radius={0.07} smoothness={4} position={[-0.66, 0.16, 0.08]} castShadow>
                      <meshStandardMaterial color="#231d2b" roughness={0.45} />
                    </RoundedBox>
                    <RoundedBox args={[0.16, 0.32, 0.62]} radius={0.07} smoothness={4} position={[0.66, 0.22, 0.08]} castShadow>
                      <meshStandardMaterial color="#231d2b" roughness={0.45} />
                    </RoundedBox>
                    {/* бини с рожками */}
                    <Part s={[1.4, 0.2, 1.36]} p={[0, 0.4, 0]} c="#26262d" rad={0.08} />
                    <Part s={[1.32, 0.46, 1.28]} p={[0, 0.66, -0.02]} c="#141418" rad={0.2} />
                    {[-1, 1].map((s) => (
                      <mesh key={s} position={[s * 0.4, 1.0, 0]} rotation={[0, 0, -s * 0.35]} castShadow>
                        <coneGeometry args={[0.15, 0.36, 12]} />
                        <meshStandardMaterial color="#141418" roughness={0.55} />
                      </mesh>
                    ))}
                    {/* неоновый визор на лбу */}
                    <Part s={[1.16, 0.2, 0.12]} p={[0, 0.56, 0.7]} c="#06424c" e="#00F0FF" ei={0.35} r={0.1} m={0.3} rad={0.06} />
                    <Part s={[1.0, 0.035, 0.02]} p={[0, 0.6, 0.765]} c="#00F0FF" e="#00F0FF" ei={1.6} rad={0.01} />
                    <Part s={[1.46, 0.08, 1.42]} p={[0, 0.56, 0]} c="#0b0b0e" rad={0.04} />
                  </>
                ) : (
                  <>
                    {/* гладкие волосы-меши */}
                    <RoundedBox args={[1.36, 0.5, 1.32]} radius={0.24} smoothness={4} position={[0, 0.5, -0.04]} castShadow>
                      <meshStandardMaterial color={hair} roughness={0.45} />
                    </RoundedBox>
                    {p.hairStyle === "long" && (
                      <RoundedBox args={[1.38, 1.2, 0.5]} radius={0.22} smoothness={4} position={[0, -0.05, -0.48]} castShadow>
                        <meshStandardMaterial color={hair} roughness={0.45} />
                      </RoundedBox>
                    )}
                    {p.hairStyle === "cap" ? (
                      <>
                        <RoundedBox args={[1.4, 0.4, 1.36]} radius={0.18} smoothness={4} position={[0, 0.66, -0.02]} castShadow>
                          <meshStandardMaterial color={p.tint ?? "#d83b3b"} roughness={0.6} />
                        </RoundedBox>
                        <RoundedBox args={[1.1, 0.08, 0.6]} radius={0.04} smoothness={3} position={[0, 0.5, 0.8]} castShadow>
                          <meshStandardMaterial color={p.tint ?? "#d83b3b"} roughness={0.6} />
                        </RoundedBox>
                      </>
                    ) : (
                      <RoundedBox args={[0.9, 0.2, 0.16]} radius={0.09} smoothness={4} position={[-0.15, 0.38, 0.6]} rotation={[0, 0, 0.12]} castShadow>
                        <meshStandardMaterial color={hair} roughness={0.45} />
                      </RoundedBox>
                    )}
                  </>
                )}
                {p.shades && <Part s={[1.08, 0.24, 0.08]} p={[0, 0.06, 0.66]} c="#0b0b0b" r={0.15} m={0.4} rad={0.05} />}
                {p.skin === "rich" && <Part s={[1.05, 0.22, 0.08]} p={[0, 0.06, 0.64]} c="#0b0b0b" r={0.15} m={0.4} rad={0.05} />}
                {p.skin === "boss" && p.hero && (
                  <group position={[0, 1.55 + (p.crownY ?? 0) + Math.sin(f * 0.1) * 0.08, 0]}>
                    <Crown spin={p.crownSpin ?? f * 0.04} />
                  </group>
                )}
              </group>
            </group>
          </group>
        </group>
      </group>
      {p.tag && <Tag t={p.tag} y={tagY} />}
    </group>
  );
};
