import React from "react";
import { RoundedBox } from "@react-three/drei";
import { R6, Tag, type R6P, type TagSpec, type V3 } from "./R6";
import { signTex } from "./tex";

/* ══ Реквизит v3: енот, стол начальника, экран-глюк, мусорка, живая массовка ══ */
const Mat = ({ c, r = 0.7, m = 0, e, ei = 1 }: { c: string; r?: number; m?: number; e?: string; ei?: number }) => (
  <meshStandardMaterial color={c} roughness={r} metalness={m} emissive={e ?? "#000"} emissiveIntensity={e ? ei : 0} />
);
const B = ({ s, p, c, rot, r, rad = 0.06 }: { s: V3; p: V3; c: string; rot?: V3; r?: number; rad?: number }) => (
  <RoundedBox args={s} radius={rad} smoothness={3} position={p} rotation={rot} castShadow receiveShadow>
    <Mat c={c} r={r} />
  </RoundedBox>
);

/* Енот: стоит на задних лапах, маска, полосатый хвост; nod — «не-а» (качание головой) */
export const Raccoon = ({ p, rot = 0, s = 1, f = 0, shake = 0, shades = false, phone = false, tag }: { p: V3; rot?: number; s?: number; f?: number; shake?: number; shades?: boolean; phone?: boolean; tag?: TagSpec }) => {
  const yaw = Math.sin(f * 0.9) * 0.6 * shake;
  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      <B s={[0.36, 0.7, 0.4]} p={[-0.25, 0.35, 0]} c="#6d6f78" />
      <B s={[0.36, 0.7, 0.4]} p={[0.25, 0.35, 0]} c="#6d6f78" />
      <B s={[1.05, 1.15, 0.8]} p={[0, 1.2, 0]} c="#8a8c96" rad={0.25} />
      <B s={[0.7, 0.75, 0.1]} p={[0, 1.15, 0.38]} c="#d9d6cf" rad={0.2} />
      {/* лапки */}
      <group position={[-0.62, 1.55, 0]} rotation={[phone ? -1.1 : 0, 0, 0.4]}>
        <B s={[0.26, 0.7, 0.26]} p={[0, -0.3, 0]} c="#5f616a" />
      </group>
      <group position={[0.62, 1.55, 0]} rotation={[phone ? -1.2 : 0, 0, -0.4]}>
        <B s={[0.26, 0.7, 0.26]} p={[0, -0.3, 0]} c="#5f616a" />
        {phone && (
          <mesh position={[0, -0.7, 0.12]}>
            <boxGeometry args={[0.32, 0.55, 0.05]} />
            <meshStandardMaterial color="#111" emissive="#2fd47a" emissiveIntensity={0.6} />
          </mesh>
        )}
      </group>
      {/* хвост */}
      {[0, 1, 2, 3, 4].map((i) => (
        <mesh key={i} position={[0.15 + i * 0.08, 0.55 + i * 0.22, -0.5 - i * 0.14]} rotation={[0.7, 0, -0.2]} castShadow>
          <cylinderGeometry args={[0.2 - i * 0.015, 0.2 - i * 0.015, 0.24, 12]} />
          <Mat c={i % 2 ? "#222228" : "#9a9ca6"} />
        </mesh>
      ))}
      {/* голова */}
      <group position={[0, 2.25, 0]} rotation={[0, yaw, 0]}>
        <B s={[1.15, 0.9, 0.85]} p={[0, 0, 0]} c="#9a9ca6" rad={0.3} />
        <B s={[1.17, 0.26, 0.6]} p={[0, 0.05, 0.16]} c="#1f1f25" rad={0.1} />
        <B s={[0.5, 0.36, 0.3]} p={[0, -0.2, 0.42]} c="#e8e5de" rad={0.14} />
        <mesh position={[0, -0.12, 0.58]}>
          <sphereGeometry args={[0.08, 10, 8]} />
          <Mat c="#111" r={0.3} />
        </mesh>
        {[-0.26, 0.26].map((x) => (
          <group key={x}>
            <mesh position={[x, 0.07, 0.47]}>
              <sphereGeometry args={[0.09, 12, 10]} />
              <meshStandardMaterial color="#fff" emissive="#fff" emissiveIntensity={0.3} />
            </mesh>
            <mesh position={[x * 1.15, 0.52, -0.05]} rotation={[0, 0, -x * 1.2]} castShadow>
              <coneGeometry args={[0.18, 0.36, 8]} />
              <Mat c="#55575f" />
            </mesh>
          </group>
        ))}
        {shades && <B s={[0.95, 0.2, 0.08]} p={[0, 0.08, 0.5]} c="#050505" r={0.15} rad={0.04} />}
      </group>
      {tag && <Tag t={tag} y={3.3} />}
    </group>
  );
};

/* Стол начальника с табличкой */
export const BossDesk = ({ p, label = "НАЧАЛЬНИК" }: { p: V3; label?: string }) => (
  <group position={p}>
    <B s={[5, 0.3, 2.2]} p={[0, 2.4, 0]} c="#6b4126" r={0.4} />
    <B s={[4.8, 2.3, 0.2]} p={[0, 1.2, -0.95]} c="#5a3520" />
    <mesh position={[0, 2.85, 0.6]} rotation={[-0.25, 0, 0]}>
      <boxGeometry args={[2.4, 0.6, 0.12]} />
      <meshStandardMaterial map={signTex(label, "#ffd34f", "#1d1a14", 1024, 256, 130)} />
    </mesh>
    <B s={[0.9, 0.6, 0.06]} p={[-1.6, 2.85, -0.5]} c="#1a1c22" />
  </group>
);

/* Экран «Система зависла»: мигает ошибкой */
export const GlitchScreen = ({ p, f, s = 1 }: { p: V3; f: number; s?: number }) => {
  const on = Math.floor(f / 3) % 2 === 0;
  return (
    <group position={p} scale={s}>
      <B s={[6.4, 3.9, 0.3]} p={[0, 0, -0.2]} c="#14161c" />
      <mesh position={[(Math.sin(f * 7.1) > 0.7 ? 0.08 : 0), 0, 0]}>
        <planeGeometry args={[6, 3.5]} />
        <meshBasicMaterial map={signTex(on ? "ОШИБКА 404" : "ЦЕННИК.EXE", on ? "#ff3b48" : "#00F0FF", "#060810", 1024, 600, 120)} toneMapped={false} />
      </mesh>
      <B s={[0.4, 2.2, 0.4]} p={[0, -2.9, -0.3]} c="#22252c" />
    </group>
  );
};

/* Мусорка (открытая), из которой торчат голова героя и енот */
export const Dumpster = ({ p, lid = 0 }: { p: V3; lid?: number }) => (
  <group position={p}>
    <B s={[3.4, 1.9, 2.0]} p={[0, 0.95, 0]} c="#2f6b46" r={0.5} rad={0.08} />
    <B s={[3.0, 0.1, 1.6]} p={[0, 1.88, 0]} c="#3b3326" r={0.9} />
    <group position={[0, 1.95, -1.0]} rotation={[-lid * 1.9, 0, 0]}>
      <B s={[3.5, 0.14, 2.05]} p={[0, 0, 1.0]} c="#245437" r={0.5} />
    </group>
    {[-1.1, 0.9].map((x) => (
      <mesh key={x} position={[x, 2.0, 0.3]} rotation={[0.3, x, 0.2]}>
        <boxGeometry args={[0.5, 0.35, 0.4]} />
        <Mat c={x < 0 ? "#c9b48a" : "#8fb4d8"} r={0.9} />
      </mesh>
    ))}
  </group>
);

/* Живая массовка: ходят, болтают (жесты/кивки), реагируют (удивление, смех, указывают на цель) */
export type Extra = Omit<R6P, "frame"> & { act?: "walk" | "talk" | "point" | "laugh" | "cheer" | "look" | "jealous"; speed?: number; dir?: number };
export const Crowd = ({ list, f }: { list: Extra[]; f: number }) => (
  <>
    {list.map((e, i) => {
      const t = f + i * 11;
      const act = e.act ?? "walk";
      const sp = e.speed ?? 0.06;
      const pos: V3 = act === "walk" && e.pos ? [e.pos[0] + Math.sin(e.rot ?? 0) * sp * f, 0, e.pos[2] + Math.cos(e.rot ?? 0) * sp * f] : e.pos ?? [0, 0, 0];
      const extra: Partial<R6P> =
        act === "walk"
          ? { walk: t * 0.22, swing: 0.6 }
          : act === "talk"
            ? { armR: [0.5 + Math.max(0, Math.sin(t * 0.35)) * 0.8, 0.2], head: [Math.sin(t * 0.3) * 0.12, 0], face: Math.sin(t * 0.2) > 0 ? "happy" : e.face }
            : act === "point"
              ? { armR: [1.55, 0.05], face: "laugh", head: [0, 0], lean: Math.sin(t * 0.8) * 0.05 }
              : act === "laugh"
                ? { armL: [0.4, 0.2], armR: [0.4, 0.2], lean: -0.08 + Math.sin(t * 0.9) * 0.08, face: "laugh" }
                : act === "cheer"
                  ? { armL: [2.8 + Math.sin(t * 0.6) * 0.15, 0.25], armR: [2.8 - Math.sin(t * 0.6) * 0.15, 0.25], face: "happy" }
                  : act === "jealous"
                    ? { armL: [2.5, -0.5], armR: [2.5, -0.5], face: "angry", head: [-0.4, 0] }
                    : { head: [-0.45, 0], face: "surprised" };
      return <R6 key={i} {...e} {...extra} face={(extra.face ?? e.face) as R6P["face"]} pos={pos} frame={t} />;
    })}
  </>
);

/* Летящие монеты (дождь) */
export const CoinRain = ({ f, center = [0, 0, 0] as V3, n = 40 }: { f: number; center?: V3; n?: number }) => (
  <group position={center}>
    {Array.from({ length: n }, (_, i) => {
      const r = Math.sin(i * 91.7) * 0.5 + 0.5;
      const q = Math.sin(i * 37.3) * 0.5 + 0.5;
      const y = 12 - ((f * (0.18 + q * 0.12) + i * 1.7) % 13);
      return (
        <mesh key={i} position={[(r - 0.5) * 9, y, (q - 0.5) * 5]} rotation={[f * 0.2 + i, f * 0.1, 0]}>
          <cylinderGeometry args={[0.22, 0.22, 0.05, 16]} />
          <meshStandardMaterial color="#ffc93c" metalness={0.85} roughness={0.25} emissive="#7a4b00" emissiveIntensity={0.4} />
        </mesh>
      );
    })}
  </group>
);

export const Tears = ({ f, p }: { f: number; p: V3 }) => (
  <group position={p}>
    {Array.from({ length: 14 }, (_, i) => {
      const side = i % 2 ? 1 : -1;
      const a = ((f + i * 4) % 18) / 18;
      return (
        <mesh key={i} position={[side * (0.35 + a * 0.9), -a * a * 1.6, 0.65 + a * 0.4]}>
          <sphereGeometry args={[0.07, 8, 6]} />
          <meshBasicMaterial color="#7fd8ff" transparent opacity={1 - a} toneMapped={false} />
        </mesh>
      );
    })}
  </group>
);

