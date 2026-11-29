import React, { useMemo } from "react";
import * as THREE from "three";
import { faceTex, type Face } from "./tex";

/* ══ Crowd5: дешёвая толпа для RobloxPrice (30–60 человек в кадре) ══
   MiniPerson — тот же силуэт и пропорции, что R6 (ноги 1×2×1 в x=±0.5, торс 2×2×1 с y 2..4,
   руки 1×2×1 на плечах y 3.75, голова центр y≈4.67), но 12 мешей вместо ~40 и без RoundedBox.
   Геометрии — общие модули-уровня, материалы — кэш Map по цвету (общие на всех людей).
   Все мешы помечены dispose={null}: общие ресурсы не уничтожаются при размонтировании кадра.
   Поведение полностью детерминировано от f (PRNG с фиксированным сидом, без Math.random). */

export type HairStyle = "short" | "long" | "cap" | "bun" | "bald";
export type MiniProps = {
  pos?: [number, number, number];
  rot?: number;
  scale?: number;
  tint?: string; // майка и рукава
  pants?: string;
  tone?: string; // цвет кожи
  hair?: string;
  hairStyle?: HairStyle;
  face?: Face;
  walk?: number; // фаза шага, рад
  swing?: number; // амплитуда шага
  armL?: [number, number]; // [вперёд-вверх, в сторону]
  armR?: [number, number];
  head?: [number, number]; // [кивок, поворот]
  sit?: number; // 0..1: ноги вперёд, таз опущен на 1.5 (таз на высоте 0.5 над корнем)
  lean?: number;
  frame?: number;
};

/* ── общие геометрии (создаются один раз) ── */
const geo = {
  head: new THREE.CylinderGeometry(0.62, 0.62, 1.0, 24),
  stud: new THREE.CylinderGeometry(0.34, 0.34, 0.18, 14),
  bun: new THREE.SphereGeometry(0.3, 10, 8),
  neck: new THREE.CylinderGeometry(0.3, 0.3, 0.16, 10),
  face: new THREE.CylinderGeometry(0.626, 0.626, 1.1, 24, 1, true, -Math.PI / 3, (2 * Math.PI) / 3),
  cap: new THREE.CylinderGeometry(0.645, 0.645, 0.3, 20),
  long: new THREE.BoxGeometry(1.3, 1.25, 0.42),
  torso: new THREE.BoxGeometry(2, 2, 1),
  arm: new THREE.BoxGeometry(0.98, 2, 0.98),
  leg: new THREE.BoxGeometry(0.98, 1.65, 0.98),
  shoe: new THREE.BoxGeometry(1, 0.4, 1.06),
};

/* ── общие материалы: кэш по цвету и шероховатости ── */
const matCache = new Map<string, THREE.MeshStandardMaterial>();
const mat = (color: string, rough: number): THREE.MeshStandardMaterial => {
  const k = `${color}|${rough}`;
  let m = matCache.get(k);
  if (!m) {
    m = new THREE.MeshStandardMaterial({ color, roughness: rough });
    matCache.set(k, m);
  }
  return m;
};
const faceCache = new Map<Face, THREE.MeshStandardMaterial>();
const faceMat = (f: Face): THREE.MeshStandardMaterial => {
  let m = faceCache.get(f);
  if (!m) {
    m = new THREE.MeshStandardMaterial({
      map: faceTex(f, false),
      transparent: true,
      roughness: 0.5,
      polygonOffset: true,
      polygonOffsetFactor: -2,
      depthWrite: false,
    });
    faceCache.set(f, m);
  }
  return m;
};

/* ── один человечек: 12 мешей (11 без волос) ── */
export const MiniPerson = ({
  pos = [0, 0, 0],
  rot = 0,
  scale = 1,
  tint = "#e2504a",
  pants = "#2f3e5c",
  tone = "#f3cfa9",
  hair = "#2b1d14",
  hairStyle = "short",
  face = "npc",
  walk,
  swing = 0.7,
  armL = [0, 0],
  armR = [0, 0],
  head = [0, 0],
  sit = 0,
  lean = 0,
  frame = 0,
}: MiniProps) => {
  const walking = walk !== undefined;
  const legA = walking ? Math.sin(walk) * swing : 0;
  const armSwing = walking ? -legA * 0.85 : Math.sin(frame * 0.09) * 0.03;
  const bob = walking ? Math.abs(Math.cos(walk)) * 0.12 : 0;
  const breathe = Math.sin(frame * 0.09) * 0.025;
  const legRot = -sit * 1.5;

  const skinM = mat(tone, 0.35);
  const tintM = mat(tint, 0.68);
  const pantsM = mat(pants, 0.7);
  const hairM = mat(hair, 0.45);
  const shoeM = mat("#2b2b30", 0.6);

  // рука: пивот в плече (y 1.75 в системе торса), та же кинематика, что у R6
  const arm = (side: -1 | 1) => {
    const a = side < 0 ? armL : armR;
    const rx = -a[0] + (side < 0 ? armSwing : -armSwing);
    const rz = side * a[1];
    return (
      <group position={[side * 1.5, 1.75, 0]} rotation={[rx, 0, rz]}>
        <mesh geometry={geo.arm} material={tintM} position={[0, -0.75, 0]} dispose={null} />
      </group>
    );
  };
  // нога: пивот в тазу (y 2), колено не сгибается назад — только наклон бедра
  const leg = (side: -1 | 1) => (
    <group position={[side * 0.5, 2, 0]} rotation={[legRot + (walking ? side * legA : 0), 0, 0]}>
      <mesh geometry={geo.leg} material={pantsM} position={[0, -0.85, 0]} dispose={null} />
      <mesh geometry={geo.shoe} material={shoeM} position={[0, -1.8, 0.03]} dispose={null} />
    </group>
  );

  return (
    <group position={pos} rotation={[0, rot, 0]} scale={scale}>
      <group position={[0, bob - sit * 1.5, 0]}>
        {leg(-1)}
        {leg(1)}
        <group position={[0, 2, 0]} rotation={[lean, 0, 0]}>
          <group position={[0, breathe, 0]}>
            <mesh geometry={geo.torso} material={tintM} position={[0, 1, 0]} castShadow dispose={null} />
            {arm(-1)}
            {arm(1)}
            {/* голова: шея → цилиндр Lego-головы → шип (или булочка) → лицо на дуге 120° */}
            <group position={[0, 2.05, 0]} rotation={[head[0], head[1], 0]}>
              <mesh geometry={geo.neck} material={skinM} position={[0, 0, 0]} dispose={null} />
              <group position={[0, 0.62, 0]}>
                <mesh geometry={geo.head} material={skinM} castShadow dispose={null} />
                {hairStyle === "bun" ? (
                  <mesh geometry={geo.bun} material={hairM} position={[0, 0.8, -0.12]} dispose={null} />
                ) : (
                  <mesh geometry={geo.stud} material={skinM} position={[0, 0.63, 0]} dispose={null} />
                )}
                <mesh geometry={geo.face} material={faceMat(face)} dispose={null} />
                {hairStyle === "long" && <mesh geometry={geo.long} material={hairM} position={[0, 0, -0.42]} dispose={null} />}
                {hairStyle !== "long" && hairStyle !== "bald" && (
                  <mesh geometry={geo.cap} material={hairStyle === "cap" ? tintM : hairM} position={[0, 0.36, 0]} dispose={null} />
                )}
              </group>
            </group>
          </group>
        </group>
      </group>
    </group>
  );
};

/* ══ Толпа ══ */
export type CrowdPreset = "street" | "plaza" | "hall" | "audience" | "envy";
export type Crowd5Props = {
  f: number;
  preset: CrowdPreset;
  count?: number;
  center?: [number, number]; // [x, z]
  seats?: [number, number, number][]; // [x, y поверхности сиденья, z]
};

type Mode = "walk" | "ring" | "still" | "sit";
type Gesture = "none" | "talk" | "phone" | "point" | "clap" | "cheer" | "envy" | "surprise";
type Look = { tint: string; pants: string; tone: string; hair: string; hairStyle: HairStyle };
type Spec = {
  mode: Mode;
  x: number;
  y: number;
  z: number;
  dir: 1 | -1;
  R: number;
  th0: number;
  cx: number;
  cz: number;
  rate: number; // рад фазы шага на кадр
  ph: number;
  gp: number; // фаза жестов
  yaw: number;
  gesture: Gesture;
  face: Face;
  alt: boolean; // чередовать happy/laugh
  jump: number; // амплитуда подпрыгивания
  scale: number;
  swing: number;
  lean: number;
  look: Look;
};

const TAU = Math.PI * 2;
const STRIDE = 4.2; // путь на фазу шага (как в crowd4)
const SEEDS: Record<CrowdPreset, number> = { street: 11, plaza: 23, hall: 37, audience: 41, envy: 53 };

const rng = (seed: number) => {
  let s = seed >>> 0;
  return () => {
    s = (s + 0x6d2b79f5) >>> 0;
    let t = s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};
function pick<T>(a: readonly T[], r: () => number): T {
  return a[Math.floor(r() * a.length)];
}

const TINTS = ["#e2504a", "#3f8fe0", "#4dbb6b", "#f2b632", "#a463d6", "#ff8fb8", "#33c0c0", "#ff8a3d", "#ffffff", "#2b2b2b"];
const TONES = ["#f3cfa9", "#8d5a3b", "#ffd9b8", "#c58c5c", "#6b4630", "#f6d2b6"];
const PANTS = ["#2f3e5c", "#3a3a3a", "#6b4f2a", "#1f5f8b"];
const HAIRS = ["#2b1d14", "#6b4226", "#111111", "#d9a441", "#b5542d", "#e8c39e", "#7a2e1e"];
const GREY = "#cfcfcf";

const mkLook = (r: () => number, kind: "adult" | "kid" | "elder"): Look => {
  if (kind === "elder")
    return { tint: pick(TINTS, r), pants: pick(PANTS, r), tone: pick(TONES, r), hair: GREY, hairStyle: "bun" };
  const roll = r();
  let hairStyle: HairStyle;
  if (kind === "kid") hairStyle = roll < 0.5 ? "cap" : "short";
  else hairStyle = roll < 0.35 ? "short" : roll < 0.6 ? "long" : roll < 0.75 ? "cap" : roll < 0.9 ? "bald" : "short";
  return { tint: pick(TINTS, r), pants: pick(PANTS, r), tone: pick(TONES, r), hair: pick(HAIRS, r), hairStyle };
};

// базовая спецификация с разумными значениями по умолчанию; o перекрывает их
const spec = (r: () => number, o: Partial<Spec>): Spec => ({
  mode: "still",
  x: 0,
  y: 0,
  z: 0,
  dir: 1,
  R: 0,
  th0: 0,
  cx: 0,
  cz: 0,
  rate: 0.2 + r() * 0.12,
  ph: r() * TAU,
  gp: r() * TAU,
  yaw: 0,
  gesture: "none",
  face: "npc",
  alt: false,
  jump: 0,
  scale: 1,
  swing: 0.7,
  lean: 0,
  look: mkLook(r, "adult"),
  ...o,
});

// x внутри [-60, 60] (улица), по кругу
const wrap = (x: number, L = 60) => ((((x + L) % (2 * L)) + 2 * L) % (2 * L)) - L;

type Pose = {
  x: number;
  y: number;
  z: number;
  yaw: number;
  walk?: number;
  armL: [number, number];
  armR: [number, number];
  head: [number, number];
  lean: number;
  sit: number;
  face: Face;
};

// положение и жесты человека на кадре f
const pose = (s: Spec, f: number): Pose => {
  const ph = f * s.rate;
  let x = s.x;
  let y = s.y;
  let z = s.z;
  let yaw = s.yaw;
  let walk: number | undefined;
  if (s.mode === "walk") {
    x = wrap(s.x + s.dir * (ph / STRIDE));
    yaw = s.dir > 0 ? Math.PI / 2 : -Math.PI / 2;
    walk = ph + s.ph;
  } else if (s.mode === "ring") {
    const th = s.th0 + (s.dir * (ph / STRIDE)) / s.R;
    x = s.cx + s.R * Math.sin(th);
    z = s.cz + s.R * Math.cos(th);
    yaw = Math.atan2(s.dir * Math.cos(th), -s.dir * Math.sin(th));
    walk = ph + s.ph;
  }

  let armL: [number, number] = [0, 0];
  let armR: [number, number] = [0, 0];
  let head: [number, number] = [0, 0];
  let face = s.face;
  const g = s.gp;
  const idle = s.mode === "still" || s.mode === "sit";
  if (idle) head = [0.04 * Math.sin(f * 0.03 + g), 0.2 * Math.sin(f * 0.02 + g)];

  switch (s.gesture) {
    case "talk":
      armR = [0.75 + 0.45 * Math.sin(f * 0.13 + g), 0.2];
      armL = [0.35 + 0.2 * Math.sin(f * 0.09 + g * 1.3), 0.12];
      head = [0.05, 0.22 * Math.sin(f * 0.04 + g)];
      break;
    case "phone":
      armL = [1.15, 0.12]; // предплечье к груди, телефон в руке
      armR = [0.15, 0];
      head = [0.4 + 0.03 * Math.sin(f * 0.05 + g), 0];
      break;
    case "point":
      armR = [1.5 + 0.05 * Math.sin(f * 0.1 + g), 0.05];
      armL = [0.2, 0.12];
      head = [0, 0.1 * Math.sin(f * 0.03 + g)];
      break;
    case "clap": // редкие хлопки: обе руки сходятся перед грудью
      if ((f + g * 50) % 300 < 90) {
        const k = 0.5 + 0.5 * Math.sin(f * 0.7 + g);
        armL = [1.25, -0.45 * k];
        armR = [1.25, -0.45 * k];
      }
      break;
    case "cheer": // руки вверх (до 115°), мах
      armL = [1.85 + 0.12 * Math.sin(f * 0.25 + g), 0.35];
      armR = [1.85 + 0.12 * Math.cos(f * 0.25 + g), 0.35];
      break;
    case "envy": // смотрят вверх, руки тянутся
      armL = [1.45 + 0.2 * Math.sin(f * 0.1 + g), 0.2];
      armR = [1.45 + 0.2 * Math.cos(f * 0.1 + g), 0.2];
      head = [-0.45, 0.15 * Math.sin(f * 0.03 + g)];
      break;
    case "surprise":
      armL = [0.5, 0.35];
      armR = [0.5, 0.35];
      head = [-0.12, 0];
      break;
    default:
      break;
  }
  if (s.alt) face = Math.floor(f / 45 + g) % 2 ? "laugh" : "happy";
  if (s.jump > 0) y += s.jump * Math.abs(Math.sin(f * 0.2 + g)) * 0.35; // лёгкие подпрыгивания

  return {
    x,
    y,
    z,
    yaw,
    walk,
    armL,
    armR,
    head,
    lean: s.lean,
    sit: s.mode === "sit" ? 1 : 0,
    face,
  };
};

/* ── генераторы составов (детерминированы от сида и числа людей) ── */
const streetSpecs = (n: number, r: () => number): Spec[] => {
  const out: Spec[] = [];
  const walkZ = () => (r() < 0.5 ? -5.5 + r() * 1.1 : 21 + r() * 4); // проход: север [-5.5,-4.4] или юг [21,25]
  const standZ = () => (r() < 0.5 ? -5.5 + r() * 2.5 : 21 + r() * 4); // стоящие: север [-5.5,-3]
  const standX = () => (r() < 0.5 ? -1 : 1) * (9 + r() * 49); // |x| ≥ 9: свободная зона x∈[-7,7] не занята
  while (out.length < n) {
    const left = n - out.length;
    const u = r();
    if (u < 0.5 || (u < 0.7 && left < 2)) {
      const kid = r() < 0.12;
      out.push(
        spec(r, {
          mode: "walk",
          x: -60 + r() * 120,
          z: walkZ(),
          dir: r() < 0.5 ? 1 : -1,
          rate: kid ? 0.3 + r() * 0.1 : 0.2 + r() * 0.14,
          swing: kid ? 1.0 : 0.7,
          scale: kid ? 0.72 : 1,
          face: pick<Face>(["npc", "smug", "tired"], r),
          look: mkLook(r, kid ? "kid" : "adult"),
        }),
      );
    } else if (u < 0.7) {
      // пара болтает лицом друг к другу
      const sx = standX();
      const sz = standZ();
      const g = r() * TAU;
      out.push(spec(r, { mode: "still", x: sx, z: sz, yaw: Math.PI / 2, gesture: "talk", alt: true, gp: g, look: mkLook(r, "adult") }));
      out.push(spec(r, { mode: "still", x: sx + 1.4, z: sz, yaw: -Math.PI / 2, gesture: "talk", alt: true, gp: g, look: mkLook(r, "adult") }));
    } else if (u < 0.85) {
      const z = standZ();
      out.push(
        spec(r, {
          mode: "still",
          x: standX(),
          z,
          yaw: pick<number>([0, Math.PI / 2, -Math.PI / 2], r),
          gesture: "phone",
          face: pick<Face>(["tired", "npc"], r),
          look: mkLook(r, "adult"),
        }),
      );
    } else {
      const z = standZ();
      out.push(
        spec(r, {
          mode: "still",
          x: standX(),
          z,
          yaw: z < 0 ? 0 : Math.PI, // указывают на проезжую часть
          gesture: "point",
          face: "smug",
          look: mkLook(r, "adult"),
        }),
      );
    }
  }
  return out.slice(0, n);
};

const plazaSpecs = (n: number, r: () => number, cx: number, cz: number): Spec[] => {
  const out: Spec[] = [];
  while (out.length < n) {
    const left = n - out.length;
    const u = r();
    const R = 9 + r() * 13;
    const th0 = r() * TAU;
    const dir: 1 | -1 = r() < 0.5 ? 1 : -1;
    if (u < 0.5) {
      out.push(
        spec(r, {
          mode: "ring",
          cx,
          cz,
          R,
          th0,
          dir,
          rate: 0.18 + r() * 0.1,
          face: pick<Face>(["npc", "smug", "happy"], r),
          look: mkLook(r, "adult"),
        }),
      );
    } else if (u < 0.7 && left >= 2) {
      // группа 2–4 человека, стоят кружком и болтают
      const size = Math.min(left, 2 + Math.floor(r() * 3));
      const gx = cx + R * Math.sin(th0);
      const gz = cz + R * Math.cos(th0);
      const g = r() * TAU;
      const d = size === 2 ? 0.55 : 0.8;
      for (let j = 0; j < size; j++) {
        const phi = (j / size) * TAU + r() * 0.3;
        const x = gx + d * Math.cos(phi);
        const z = gz + d * Math.sin(phi);
        out.push(
          spec(r, {
            mode: "still",
            x,
            z,
            yaw: Math.atan2(gx - x, gz - z),
            gesture: "talk",
            alt: true,
            gp: g,
            face: "happy",
            look: mkLook(r, "adult"),
          }),
        );
      }
    } else if (u < 0.9) {
      // ребёнок бегает по кругу
      out.push(
        spec(r, {
          mode: "ring",
          cx,
          cz,
          R,
          th0,
          dir,
          rate: 0.5 + r() * 0.15,
          swing: 1.1,
          scale: 0.72,
          face: pick<Face>(["laugh", "happy"], r),
          look: mkLook(r, "kid"),
        }),
      );
    } else {
      // пожилой медленно гуляет, с сутулостью
      out.push(
        spec(r, {
          mode: "ring",
          cx,
          cz,
          R,
          th0,
          dir,
          rate: 0.1,
          swing: 0.45,
          lean: 0.15,
          face: pick<Face>(["npc_sad", "npc"], r),
          look: mkLook(r, "elder"),
        }),
      );
    }
  }
  return out.slice(0, n);
};

const hallSpecs = (n: number, r: () => number, seats: [number, number, number][]): Spec[] =>
  seats.slice(0, n).map(([x, y, z]) =>
    spec(r, {
      mode: "sit",
      x,
      y: y - 0.5, // корень ниже поверхности сиденья на 0.5: таз (y 2 − 1.5) оказывается на сиденье
      z,
      yaw: Math.PI, // лицом к −Z (фронт зала)
      gesture: r() < 0.4 ? "clap" : "none",
      face: pick<Face>(["happy", "npc", "smug", "laugh"], r),
      look: mkLook(r, "adult"),
    }),
  );

const audienceSpecs = (n: number, r: () => number, cx: number, cz: number): Spec[] => {
  const per = Math.ceil(n / 3);
  const out: Spec[] = [];
  for (let i = 0; i < n; i++) {
    // полукруг перед центром: 3 ряда, радиусы 6.5 / 8.3 / 10.1
    const row = i % 3;
    const idx = Math.floor(i / 3);
    const a = -Math.PI / 2 + ((idx + 0.5 + (r() - 0.5) * 0.4) / per) * Math.PI;
    const R = 6.5 + row * 1.8 + r() * 0.3;
    const x = cx + R * Math.sin(a);
    const z = cz + R * Math.cos(a);
    const roll = r();
    const gesture: Gesture = roll < 0.4 ? "cheer" : roll < 0.6 ? "point" : roll < 0.8 ? "surprise" : "none";
    const face: Face =
      gesture === "cheer"
        ? pick<Face>(["happy", "laugh"], r)
        : gesture === "surprise"
          ? "shocked"
          : gesture === "point"
            ? "surprised"
            : pick<Face>(["happy", "surprised"], r);
    const kid = r() < 0.1;
    out.push(
      spec(r, {
        mode: "still",
        x,
        z,
        yaw: Math.atan2(cx - x, cz - z),
        gesture,
        face,
        jump: 0.1 + r() * 0.25,
        scale: kid ? 0.72 : 1,
        look: mkLook(r, kid ? "kid" : "adult"),
        gp: r() * TAU,
      }),
    );
  }
  return out;
};

const envySpecs = (n: number, r: () => number, cx: number, cz: number): Spec[] => {
  const out: Spec[] = [];
  for (let i = 0; i < n; i++) {
    const th = (i / n) * TAU + (r() - 0.5) * 0.3;
    const R = 4 + r() * 3;
    const x = cx + R * Math.sin(th);
    const z = cz + R * Math.cos(th);
    out.push(
      spec(r, {
        mode: "still",
        x,
        z,
        yaw: Math.atan2(cx - x, cz - z), // смотрят на центр, голова задрана
        gesture: "envy",
        face: pick<Face>(["angry", "surprised", "shocked", "panic"], r),
        gp: r() * TAU,
        look: mkLook(r, "adult"),
      }),
    );
  }
  return out;
};

const buildSpecs = (
  preset: CrowdPreset,
  count: number | undefined,
  cx: number,
  cz: number,
  seats: [number, number, number][] | undefined,
): Spec[] => {
  const r = rng(SEEDS[preset]);
  switch (preset) {
    case "street":
      return streetSpecs(count ?? 40, r);
    case "plaza":
      return plazaSpecs(count ?? 45, r, cx, cz);
    case "hall":
      return hallSpecs(count ?? seats?.length ?? 0, r, seats ?? []);
    case "audience":
      return audienceSpecs(count ?? 50, r, cx, cz);
    case "envy":
      return envySpecs(count ?? 30, r, cx, cz);
  }
};

/* ── толпа: все люди в одной группе, позы считаются из f ── */
export const Crowd5 = ({ f, preset, count, center = [0, 0], seats }: Crowd5Props) => {
  const [cx, cz] = center;
  const seatKey = seats ? seats.map((s) => s.join(",")).join(";") : "";
  const specs = useMemo(
    () => buildSpecs(preset, count, cx, cz, seats),
    // seats сравниваются по seatKey, чтобы не пересчитывать на каждом кадре при новом массиве
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [preset, count, cx, cz, seatKey],
  );
  return (
    <group>
      {specs.map((s, i) => {
        const p = pose(s, f);
        return (
          <MiniPerson
            key={i}
            pos={[p.x, p.y, p.z]}
            rot={p.yaw}
            scale={s.scale}
            tint={s.look.tint}
            pants={s.look.pants}
            tone={s.look.tone}
            hair={s.look.hair}
            hairStyle={s.look.hairStyle}
            face={p.face}
            walk={p.walk}
            swing={s.swing}
            armL={p.armL}
            armR={p.armR}
            head={p.head}
            sit={p.sit}
            lean={p.lean}
            frame={f}
          />
        );
      })}
    </group>
  );
};
