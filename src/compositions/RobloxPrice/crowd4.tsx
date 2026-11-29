import React from "react";
import * as THREE from "three";
import { Model } from "./Model";
import { R6, type R6P, type V3 } from "./R6";
import type { Face } from "./tex";

/* ══ Живая толпа для world4 (Brookhaven-стиль) ══
   Каждый человек — R6 skin="npc" с уникальным видом (майка, кожа, волосы, причёска, узор)
   + головные аксессуары из GLB (Model), которые ставятся в центр головы (0, 4.67, 0) с теми же pos/rot/scale.
   Движение детерминировано от f (кадр). Ходьба вдоль X сворачивается внутри [−40, 40];
   круговая «площадь» — по окружности радиуса R. Свободная зона x∈[−6,6], z∈[−4,4] не пересекается:
   все пешеходы идут по тротуарам (z ≤ −4.2 на северной стороне, z ≥ 21 на южной). */

export type Kind = "walker" | "jogger" | "elder" | "kid" | "dogwalker" | "cyclist" | "stroller" | "talkers" | "bench" | "phone" | "pointer";
export type CrowdSpec = {
  kind: Kind;
  x: number;
  z: number;
  dir?: 1 | -1; // направление движения вдоль X (линейная улица)
  ring?: { cx: number; cz: number; R: number; th0: number; dir?: 1 | -1 }; // движение по окружности (площадь)
  yaw?: number; // поворот для стоящих/сидящих (0 — лицом к +Z)
  seed?: number; // детерминированный вид
  face?: Face;
};

type Look = { tint: string; tone: string; hair: string; hairStyle: R6P["hairStyle"]; pattern: R6P["pattern"] };

const SPAN = 40; // полуширина улицы для линейного движения
const STRIDE = 4.2; // фаза шага (рад) на единицу пути
// фаза шага в единицу времени (рад/кадр); ходьба = f * rate
const RATE: Record<Kind, number> = { walker: 0.22, jogger: 0.4, elder: 0.13, kid: 0.36, dogwalker: 0.22, cyclist: 0.3, stroller: 0.2, talkers: 0, bench: 0, phone: 0, pointer: 0 };

const TONES = ["#f3cfa9", "#8d5a3b", "#ffd9b8", "#c58c5c", "#6b4630", "#f6d2b6"];
const TINTS = ["#e63946", "#2a9d8f", "#f4a261", "#457b9d", "#8ac926", "#ffca3a", "#6a4c93", "#ff6f91", "#1d3557", "#ffffff", "#ff8c42", "#4cc9f0"];
const HAIRS = ["#2b1d14", "#6b4226", "#111111", "#d9a441", "#b5542d", "#cfcfcf", "#e8c39e"];
const STYLES: NonNullable<R6P["hairStyle"]>[] = ["short", "long", "short", "cap"];
const PATS: R6P["pattern"][] = [undefined, "knit", "dots", "stripes"];

const lookOf = (seed: number): Look => ({
  tint: TINTS[seed % TINTS.length],
  tone: TONES[(seed * 5 + 1) % TONES.length],
  hair: HAIRS[(seed * 3) % HAIRS.length],
  hairStyle: STYLES[seed % STYLES.length],
  pattern: PATS[(seed * 7) % PATS.length],
});

const wrapX = (x: number) => ((((x + SPAN) % (2 * SPAN)) + 2 * SPAN) % (2 * SPAN)) - SPAN;

type Mv = { x: number; z: number; yaw: number; fx: number; fz: number; ph: number };
// Положение и направление движения на кадре f.
const move = (s: CrowdSpec, f: number): Mv => {
  const rate = RATE[s.kind];
  const ph = f * rate;
  const t = ph / STRIDE; // пройденный путь
  if (s.ring) {
    const { cx, cz, R } = s.ring;
    const d = s.ring.dir ?? 1;
    const th = s.ring.th0 + (d * t) / R;
    const mx = d * Math.cos(th);
    const mz = -d * Math.sin(th);
    return { x: cx + R * Math.sin(th), z: cz + R * Math.cos(th), yaw: Math.atan2(mx, mz), fx: mx, fz: mz, ph };
  }
  if (rate === 0) {
    const yaw = s.yaw ?? (s.z < 0 ? 0 : Math.PI);
    return { x: s.x, z: s.z, yaw, fx: Math.sin(yaw), fz: Math.cos(yaw), ph: 0 };
  }
  const d = s.dir ?? 1;
  return { x: wrapX(s.x + d * t), z: s.z, yaw: d > 0 ? Math.PI / 2 : -Math.PI / 2, fx: d, fz: 0, ph };
};

// Человек: R6 + аксессуар на голове (та же трансформация, голова на высоте 4.67).
type PP = {
  x: number;
  z: number;
  yaw: number;
  y?: number;
  s?: number;
  walk?: number;
  swing?: number;
  armL?: [number, number];
  armR?: [number, number];
  head?: [number, number];
  lean?: number;
  sit?: number;
  face: Face;
  look: Look;
  acc?: "headphones" | "bucket_hat" | "granny_bun";
  cane?: boolean;
  shades?: boolean;
};

const Person = (p: PP) => {
  const y = p.y ?? 0;
  const sc = p.s ?? 1;
  return (
    <>
      <R6
        skin="npc"
        face={p.face}
        pos={[p.x, y, p.z]}
        rot={p.yaw}
        scale={sc}
        walk={p.walk}
        swing={p.swing}
        armL={p.armL}
        armR={p.armR}
        head={p.head}
        lean={p.lean}
        sit={p.sit}
        shades={p.shades}
        tint={p.look.tint}
        tone={p.look.tone}
        hair={p.look.hair}
        hairStyle={p.look.hairStyle}
        pattern={p.look.pattern}
      />
      {p.acc && (
        <group position={[p.x, y, p.z]} rotation={[0, p.yaw, 0]} scale={sc}>
          <group position={[0, 4.67, 0]}>
            <Model name={p.acc} />
          </group>
        </group>
      )}
      {p.cane && (
        <group position={[p.x, y, p.z]} rotation={[0, p.yaw, 0]} scale={sc}>
          <Model name="cane" p={[1.5, 0, 0.3]} />
        </group>
      )}
    </>
  );
};

// Поводок: тонкий цилиндр между двумя точками.
const Leash = ({ a, b }: { a: V3; b: V3 }) => {
  const dir = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  const len = dir.length();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.clone().normalize());
  const mid: V3 = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2];
  return (
    <mesh position={mid} quaternion={q}>
      <cylinderGeometry args={[0.03, 0.03, len, 6]} />
      <meshStandardMaterial color="#3b2a1a" roughness={0.8} />
    </mesh>
  );
};

function Actor({ s, f }: { s: CrowdSpec; f: number }) {
  const m = move(s, f);
  const look = lookOf(s.seed ?? 0);
  switch (s.kind) {
    case "walker":
      return <Person x={m.x} z={m.z} yaw={m.yaw} walk={m.ph} swing={0.7} face={s.face ?? "npc"} look={look} />;
    case "jogger":
      return (
        <Person x={m.x} z={m.z} yaw={m.yaw} walk={m.ph} swing={1.0} face={s.face ?? "happy"} look={look} acc="headphones" shades={(s.seed ?? 0) % 2 === 0} />
      );
    case "elder":
      return (
        <Person
          x={m.x}
          z={m.z}
          yaw={m.yaw}
          walk={m.ph}
          swing={0.45}
          lean={0.15}
          face={s.face ?? "npc"}
          look={{ ...look, hair: "#cfcfcf", hairStyle: "short" }}
          acc="granny_bun"
          cane
        />
      );
    case "kid": {
      const kidLook: Look = (s.seed ?? 0) % 2 ? { ...look, hairStyle: "short" } : { ...look, hairStyle: "cap" };
      return (
        <Person
          x={m.x}
          z={m.z}
          yaw={m.yaw}
          s={0.7}
          walk={m.ph}
          swing={1.1}
          face={s.face ?? "laugh"}
          look={kidLook}
          acc={(s.seed ?? 0) % 2 ? "bucket_hat" : undefined}
        />
      );
    }
    case "dogwalker": {
      const dx = m.x + m.fx * 2;
      const dz = m.z + m.fz * 2;
      const dogYaw = Math.atan2(-m.fz, m.fx); // у модели собаки голова смотрит на +X
      const collar: V3 = [dx + m.fx * 0.45, 1.0, dz + m.fz * 0.45];
      return (
        <>
          <Person x={m.x} z={m.z} yaw={m.yaw} walk={m.ph} swing={0.7} face={s.face ?? "npc"} look={look} />
          <Model name="dog" p={[dx, 0, dz]} rot={dogYaw} />
          <Leash a={[m.x, 2.2, m.z]} b={collar} />
        </>
      );
    }
    case "cyclist": {
      const bikeYaw = Math.atan2(-m.fz, m.fx);
      return (
        <>
          <Model name="bike" p={[m.x, 0, m.z]} rot={bikeYaw} />
          <Person
            x={m.x - m.fx * 0.55}
            z={m.z - m.fz * 0.55}
            y={1.5}
            yaw={Math.atan2(m.fx, m.fz)}
            sit={1}
            face={s.face ?? "happy"}
            look={look}
            armL={[1.1, 0]}
            armR={[1.1, 0]}
          />
        </>
      );
    }
    case "stroller": {
      const strollerYaw = Math.atan2(m.fz, -m.fx); // ручка (+X) остаётся позади по ходу
      return (
        <>
          <Model name="stroller" p={[m.x, 0, m.z]} rot={strollerYaw} />
          <Person
            x={m.x - m.fx * 1.7}
            z={m.z - m.fz * 1.7}
            yaw={Math.atan2(m.fx, m.fz)}
            walk={m.ph}
            swing={0.5}
            face={s.face ?? "npc"}
            look={look}
            armL={[1.0, -0.2]}
            armR={[1.0, 0.2]}
          />
        </>
      );
    }
    case "talkers": {
      // двое лицом друг к другу вдоль X, жестикулируют и кивают
      const flip = Math.floor(f / 45) % 2 === 1;
      const gA = 0.9 + 0.5 * Math.sin(f * 0.12);
      const gB = 0.9 + 0.5 * Math.sin(f * 0.12 + 1.5);
      const nod = 0.08 * Math.sin(f * 0.1);
      return (
        <>
          <Person x={s.x - 1.1} z={s.z} yaw={Math.PI / 2} face={flip ? "laugh" : "happy"} look={look} armR={[gA, 0.15]} head={[nod, 0]} />
          <Person
            x={s.x + 1.1}
            z={s.z}
            yaw={-Math.PI / 2}
            face={flip ? "happy" : "laugh"}
            look={lookOf((s.seed ?? 0) + 1)}
            armL={[gB, -0.15]}
            head={[-nod, 0]}
          />
        </>
      );
    }
    case "bench": {
      const yaw = s.yaw ?? (s.z < 0 ? 0 : Math.PI);
      return (
        <>
          <Model name="bench" p={[s.x, 0, s.z]} rot={yaw} />
          {/* сидит на скамье: таз опущен по sit=1; таз на высоте сиденья 0.5 */}
          <Person x={s.x} z={s.z} y={0.02} yaw={yaw} sit={1} face={s.face ?? "npc"} look={look} armL={[0.9, 0.1]} head={[0.4, 0]} />
        </>
      );
    }
    case "phone":
      return <Person x={s.x} z={s.z} yaw={m.yaw} face={s.face ?? "npc"} look={look} head={[0.4, 0]} armL={[1.0, 0.1]} />;
    case "pointer": {
      const toCenter = Math.atan2(-s.x, -s.z); // показывает на центр площадки
      return <Person x={s.x} z={s.z} yaw={toCenter} face={s.face ?? "laugh"} look={look} armR={[1.55, 0]} />;
    }
  }
  return null;
}

export const crowdPreset = (name: "street" | "plaza"): CrowdSpec[] => {
  if (name === "plaza") {
    const R = 17;
    const c = { cx: 0, cz: 0 };
    return [
      { kind: "walker", x: 0, z: 0, ring: { ...c, R, th0: 0, dir: 1 }, seed: 11 },
      { kind: "walker", x: 0, z: 0, ring: { ...c, R, th0: Math.PI / 2, dir: -1 }, seed: 12 },
      { kind: "jogger", x: 0, z: 0, ring: { ...c, R, th0: Math.PI, dir: 1 }, seed: 13 },
      { kind: "kid", x: 0, z: 0, ring: { ...c, R, th0: (3 * Math.PI) / 2, dir: 1 }, seed: 14 },
      { kind: "elder", x: 0, z: 0, ring: { ...c, R, th0: 0.6, dir: 1 }, seed: 15 },
      { kind: "dogwalker", x: 0, z: 0, ring: { ...c, R, th0: 2.2, dir: 1 }, seed: 16 },
      { kind: "talkers", x: -4, z: -4, seed: 17 },
      { kind: "bench", x: 6, z: -6, yaw: Math.atan2(-6, 6), seed: 18 },
      { kind: "phone", x: -9, z: -9, yaw: Math.atan2(9, 9), seed: 19 },
      { kind: "pointer", x: -11, z: -6, seed: 20 },
    ];
  }
  return [
    // северный тротуар (z ∈ [−5.2, −4.2])
    { kind: "walker", x: -34, z: -4.6, dir: 1, seed: 1 },
    { kind: "jogger", x: -22, z: -5.0, dir: 1, seed: 2 },
    { kind: "elder", x: 20, z: -4.4, dir: -1, seed: 3 },
    { kind: "kid", x: -15, z: -4.2, dir: 1, seed: 4 },
    { kind: "dogwalker", x: 30, z: -4.8, dir: -1, seed: 5 },
    { kind: "stroller", x: -36, z: -4.5, dir: 1, seed: 6 },
    { kind: "phone", x: -24, z: -5.0, seed: 7 },
    { kind: "talkers", x: 27, z: -5.0, seed: 8 },
    // южный тротуар (z ∈ [21, 25])
    { kind: "walker", x: -30, z: 22.5, dir: 1, seed: 9 },
    { kind: "jogger", x: 10, z: 23.5, dir: -1, seed: 10 },
    { kind: "cyclist", x: -10, z: 22.8, dir: 1, seed: 11 },
    { kind: "bench", x: -24, z: 23.5, yaw: Math.PI, seed: 12 },
    { kind: "pointer", x: 18, z: 23.0, seed: 13 },
  ];
};

export const Crowd4 = ({
  f = 0,
  area = "street",
  kinds,
  count,
  list,
}: {
  f?: number;
  area?: "street" | "plaza";
  kinds?: Kind[];
  count?: number;
  list?: CrowdSpec[];
}) => {
  let specs = list ?? crowdPreset(area);
  if (kinds) specs = specs.filter((s) => kinds.includes(s.kind));
  if (count !== undefined) specs = specs.slice(0, count);
  return (
    <group>
      {specs.map((s, i) => (
        <Actor key={i} s={s} f={f} />
      ))}
    </group>
  );
};
