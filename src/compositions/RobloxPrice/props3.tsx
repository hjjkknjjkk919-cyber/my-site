import React, { useMemo } from "react";
import * as THREE from "three";
import { RoundedBox } from "@react-three/drei";
import { R6, type R6P, type V3 } from "./R6";
import { FONT, billTex, type Face } from "./tex";

/* ══ Реквизит v4: кот Барсик, голуби, кормушка, Артур, родители, блокнот, купюра, стенд, терминал, телефон, чемодан ══ */

/* Детерминированный генератор: rnd(i) ∈ [0,1) */
const rnd = (i: number) => {
  const x = Math.sin(i * 12.9898) * 43758.5453;
  return x - Math.floor(x);
};

/* Кэш canvas-текстур (одна текстура на ключ на всю сессию рендера) */
const TEX = new Map<string, THREE.CanvasTexture>();
const cvTex = (key: string, w: number, h: number, draw: (c: CanvasRenderingContext2D) => void) => {
  const hit = TEX.get(key);
  if (hit) return hit;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  TEX.set(key, t);
  return t;
};

const rr = (c: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, r: number) => {
  c.beginPath();
  c.moveTo(x + r, y);
  c.arcTo(x + w, y, x + w, y + h, r);
  c.arcTo(x + w, y + h, x, y + h, r);
  c.arcTo(x, y + h, x, y, r);
  c.arcTo(x, y, x + w, y, r);
  c.closePath();
};

const wrapText = (c: CanvasRenderingContext2D, text: string, maxW: number) => {
  const out: string[] = [];
  let line = "";
  for (const w of text.split(" ")) {
    const t = line ? `${line} ${w}` : w;
    if (line && c.measureText(t).width > maxW) {
      out.push(line);
      line = w;
    } else line = t;
  }
  if (line) out.push(line);
  return out;
};

/* ── Материалы и коробки (как в props2: RoundedBox с дочерним материалом) ── */
const Mat = ({ c, r = 0.7, m = 0, e, ei = 1, tr, op = 1 }: { c: string; r?: number; m?: number; e?: string; ei?: number; tr?: boolean; op?: number }) => (
  <meshStandardMaterial color={c} roughness={r} metalness={m} emissive={e ?? "#000"} emissiveIntensity={e ? ei : 0} transparent={tr} opacity={op} />
);

const B = ({ s, p, c, rot, r, rad, m }: { s: V3; p: V3; c: string; rot?: V3; r?: number; rad?: number; m?: number }) => {
  // радиус всегда меньше половины минимальной стороны, иначе RoundedBox рвёт геометрию
  const safe = Math.min(rad ?? 0.06, Math.min(...s) * 0.45);
  return (
    <RoundedBox args={s} radius={safe} smoothness={3} position={p} rotation={rot} castShadow receiveShadow>
      <Mat c={c} r={r} m={m} />
    </RoundedBox>
  );
};

/* ══ 1. Барсик: толстый рыжий кот, сидит ══ */
export const Cat = ({ p, rot = 0, f = 0, s = 1 }: { p: V3; rot?: number; f?: number; s?: number }) => {
  const sway = Math.sin(f * 0.15);
  const OR = "#f28c28";
  const DK = "#c4671a";
  const WH = "#fff6ea";
  return (
    <group position={p} rotation={[0, rot, 0]} scale={s}>
      {/* тело (сидит, база y=0) */}
      <B s={[0.9, 1.0, 0.85]} p={[0, 0.5, 0]} c={OR} rad={0.3} />
      <B s={[0.5, 0.6, 0.06]} p={[0, 0.5, 0.43]} c={WH} rad={0.2} />
      {/* полосы на боках */}
      <B s={[0.06, 0.26, 0.9]} p={[0.46, 0.8, 0]} c={DK} rad={0.02} />
      <B s={[0.06, 0.22, 0.86]} p={[0.46, 0.5, 0]} c={DK} rad={0.02} />
      <B s={[0.06, 0.26, 0.9]} p={[-0.46, 0.8, 0]} c={DK} rad={0.02} />
      <B s={[0.06, 0.22, 0.86]} p={[-0.46, 0.5, 0]} c={DK} rad={0.02} />
      {/* лапы */}
      <B s={[0.26, 0.2, 0.22]} p={[0.22, 0.1, 0.42]} c={WH} />
      <B s={[0.26, 0.2, 0.22]} p={[-0.22, 0.1, 0.42]} c={WH} />
      {/* хвост: два сегмента, качается по sin(f*0.15) */}
      <group position={[0.3, 0.15, -0.4]} rotation={[-0.6, 0, sway * 0.3]}>
        <B s={[0.18, 0.7, 0.18]} p={[0, 0.35, 0]} c={OR} />
        <group position={[0, 0.7, 0]} rotation={[-0.5 + sway * 0.1, 0, sway * 0.25]}>
          <B s={[0.16, 0.6, 0.16]} p={[0, 0.3, 0]} c={DK} />
        </group>
      </group>
      {/* голова */}
      <group position={[0, 1.25, 0]}>
        <B s={[0.8, 0.68, 0.7]} p={[0, 0, 0]} c={OR} rad={0.3} />
        {/* уши-конусы */}
        {[-1, 1].map((sd) => (
          <group key={sd}>
            <mesh position={[sd * 0.26, 0.41, 0]} rotation={[0, 0, -sd * 0.2]} castShadow>
              <coneGeometry args={[0.16, 0.32, 4]} />
              <Mat c={OR} />
            </mesh>
            <mesh position={[sd * 0.26, 0.38, 0.1]} rotation={[0, 0, -sd * 0.2]}>
              <coneGeometry args={[0.09, 0.2, 4]} />
              <Mat c="#ffb3b3" />
            </mesh>
          </group>
        ))}
        {/* полосы на лбу */}
        {[-0.14, 0, 0.14].map((x) => (
          <B key={x} s={[0.06, 0.2, 0.04]} p={[x, 0.25, 0.34]} c={DK} rad={0.015} />
        ))}
        {/* белая морда */}
        <B s={[0.42, 0.26, 0.1]} p={[0, -0.12, 0.33]} c={WH} rad={0.05} />
        {/* нос */}
        <B s={[0.1, 0.07, 0.05]} p={[0, -0.04, 0.38]} c="#ff8fa3" rad={0.02} />
        {/* глаза: зелёные светящиеся шары + чёрные зрачки */}
        {[-1, 1].map((sd) => (
          <group key={sd}>
            <mesh position={[sd * 0.18, 0.05, 0.36]} castShadow>
              <sphereGeometry args={[0.07, 12, 12]} />
              <Mat c="#58e070" e="#58e070" ei={0.8} />
            </mesh>
            <mesh position={[sd * 0.18, 0.05, 0.42]}>
              <sphereGeometry args={[0.03, 8, 8]} />
              <Mat c="#111" />
            </mesh>
          </group>
        ))}
      </group>
    </group>
  );
};

/* ══ 2. Голубь: серый, с радужной полосой на шее, крылья хлопают при fly>0 ══ */
export const Pigeon = ({ p, rot = 0, f = 0, fly = 0 }: { p: V3; rot?: number; f?: number; fly?: number }) => {
  const flying = fly > 0;
  const flap = flying ? Math.sin(f * 1.2) * 0.9 : 0.1;
  const peck = flying ? 0.1 : 0.55 + Math.sin(f * 0.5) * 0.35; // клюёт землю, голова качается
  const G = "#8c9199";
  return (
    <group position={p} rotation={[0, rot, 0]}>
      {/* тело */}
      <B s={[0.36, 0.34, 0.6]} p={[0, 0.4, 0]} c={G} rad={0.15} />
      {/* ноги */}
      {[-1, 1].map((sd) => (
        <B key={sd} s={[0.03, 0.24, 0.03]} p={[sd * 0.07, 0.12, 0]} c="#d07a4a" rad={0.01} />
      ))}
      {/* крылья: пивот у плеча, хлопают по sin(f*1.2) */}
      {[-1, 1].map((sd) => (
        <group key={sd} position={[sd * 0.15, 0.5, 0]} rotation={[0, 0, sd * flap]}>
          <B s={[0.4, 0.04, 0.22]} p={[sd * 0.2, 0, -0.08]} c="#6f747c" rad={0.015} />
        </group>
      ))}
      {/* шея + голова: пивот клюва */}
      <group position={[0, 0.5, 0.24]} rotation={[peck, 0, 0]}>
        {/* радужная полоса на шее */}
        <B s={[0.22, 0.05, 0.24]} p={[0, -0.05, 0]} c="#2fa37a" m={0.6} r={0.3} rad={0.02} />
        <B s={[0.23, 0.03, 0.25]} p={[0, -0.09, 0]} c="#8a4fc0" m={0.6} r={0.3} rad={0.01} />
        {/* голова */}
        <B s={[0.2, 0.2, 0.22]} p={[0, 0.1, 0.04]} c={G} rad={0.08} />
        {/* глаза оранжевые */}
        {[-1, 1].map((sd) => (
          <mesh key={sd} position={[sd * 0.105, 0.13, 0.1]}>
            <sphereGeometry args={[0.03, 8, 8]} />
            <Mat c="#f08a24" e="#f08a24" ei={0.5} />
          </mesh>
        ))}
        {/* клюв */}
        <mesh position={[0, 0.07, 0.19]} rotation={[Math.PI / 2, 0, 0]} castShadow>
          <coneGeometry args={[0.035, 0.1, 6]} />
          <Mat c="#444" />
        </mesh>
      </group>
    </group>
  );
};

/* Стая: половина ходит и клюёт по кругу, половина кружит в небе на y 3–7 */
export const PigeonFlock = ({ center, f, n = 12, radius = 4 }: { center: V3; f: number; n?: number; radius?: number }) => {
  const ground = Math.floor(n / 2);
  return (
    <group>
      {Array.from({ length: n }, (_, i) => {
        if (i < ground) {
          const a = rnd(i) * Math.PI * 2;
          const r = radius * Math.sqrt(rnd(i + 100));
          const wob = Math.cos(f * 0.02 + i * 1.7) * 0.25;
          const pos: V3 = [center[0] + Math.cos(a) * r + wob, center[1], center[2] + Math.sin(a) * r];
          return <Pigeon key={i} p={pos} rot={rnd(i + 200) * Math.PI * 2} f={f + i * 13} fly={0} />;
        }
        const dir = i % 2 ? 1 : -1;
        const base = rnd(i) * Math.PI * 2;
        const th = base + dir * f * (0.012 + rnd(i + 50) * 0.01);
        const rr2 = radius * (0.8 + rnd(i + 60) * 0.6);
        const y = 3 + rnd(i + 70) * 4 + Math.sin(f * 0.1 + i) * 0.2;
        const pos: V3 = [center[0] + Math.cos(th) * rr2, y, center[2] + Math.sin(th) * rr2];
        const heading = dir > 0 ? -th : Math.PI - th; // касательная к кругу
        return <Pigeon key={i} p={pos} rot={heading} f={f + i * 7} fly={1} />;
      })}
    </group>
  );
};

/* ══ 4. Кормушка для голубей (синяя) ══ */
export const FEED_SCREEN_OFFSET: V3 = [0.95, 2.2, 1.04];

const PACKETS = ["#ff3b3b", "#ffd21f", "#2fd47a", "#ff8a1f", "#e05ad0", "#3bb4ff"];

export const FeedMachine = ({ p, rot = 0, f = 0, glow = 0 }: { p: V3; rot?: number; f?: number; glow?: number }) => {
  const signTexture = cvTex("feed:sign", 1024, 256, (c) => {
    c.fillStyle = "#1e6fd9";
    c.fillRect(0, 0, 1024, 256);
    // иконка голубя
    c.fillStyle = "#d9dde3";
    c.beginPath();
    c.ellipse(190, 150, 90, 58, -0.2, 0, Math.PI * 2);
    c.fill();
    c.beginPath();
    c.arc(270, 90, 40, 0, Math.PI * 2);
    c.fill();
    c.fillStyle = "#f08a24";
    c.beginPath();
    c.moveTo(304, 88);
    c.lineTo(340, 98);
    c.lineTo(304, 108);
    c.fill();
    c.fillStyle = "#2fa37a";
    c.fillRect(240, 118, 36, 10);
    // надпись
    c.fillStyle = "#fff";
    c.font = `900 82px ${FONT}`;
    c.textAlign = "left";
    c.textBaseline = "middle";
    c.fillText("КОРМ ДЛЯ ГОЛУБЕЙ", 400, 130);
  });
  const screenTexture = cvTex("feed:screen", 256, 160, (c) => {
    c.fillStyle = "#0a2014";
    c.fillRect(0, 0, 256, 160);
    c.fillStyle = "#7cff9b";
    c.font = `900 110px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText("$1", 128, 84);
  });
  const shelves = [4.5, 3.7, 2.9, 2.1];
  const cols = [-1.25, -0.75, -0.25, 0.25];
  return (
    <group position={p} rotation={[0, rot, 0]}>
      {/* корпус 3 × 5.8 × 2 */}
      <B s={[3, 5.8, 2]} p={[0, 2.9, 0]} c="#1e6fd9" rad={0.18} />
      {/* вывеска сверху */}
      <B s={[2.8, 0.7, 0.12]} p={[0, 6.15, 0.9]} c="#1557b8" rad={0.05} />
      <mesh position={[0, 6.15, 0.965]} castShadow>
        <planeGeometry args={[2.6, 0.62]} />
        <meshStandardMaterial map={signTexture} roughness={0.6} />
      </mesh>
      {/* тёмная панель витрины + стекло */}
      <B s={[2.0, 3.6, 0.04]} p={[-0.5, 3.2, 1.02]} c="#0b2a52" rad={0.02} />
      {shelves.map((y, r) =>
        cols.map((x, c) => (
          <B
            key={`${r}-${c}`}
            s={[0.4, 0.55, 0.06]}
            p={[x, y, 1.06]}
            c={PACKETS[(r * 4 + c) % PACKETS.length]}
            rad={0.03}
          />
        )),
      )}
      <mesh position={[-0.5, 3.2, 1.12]}>
        <boxGeometry args={[2.0, 3.6, 0.03]} />
        <meshStandardMaterial color="#cfeaff" transparent opacity={0.2} roughness={0.05} />
      </mesh>
      {/* монетоприёмник */}
      <B s={[0.35, 0.1, 0.05]} p={[0.95, 1.7, 1.03]} c="#111" rad={0.01} />
      <B s={[0.42, 0.04, 0.06]} p={[0.95, 1.8, 1.04]} c="#d4af37" m={0.8} r={0.3} rad={0.01} />
      {/* экран: зелёное свечение по glow */}
      <mesh position={FEED_SCREEN_OFFSET} castShadow>
        <planeGeometry args={[0.6, 0.38]} />
        <meshStandardMaterial
          map={screenTexture}
          emissiveMap={screenTexture}
          emissive="#2fd47a"
          emissiveIntensity={0.25 + glow * 1.5 + Math.sin(f * 0.2) * 0.05 * glow}
        />
      </mesh>
      {/* лоток выдачи */}
      <B s={[1.6, 0.5, 0.4]} p={[-0.5, 0.8, 1.1]} c="#15355f" rad={0.08} />
      <B s={[1.2, 0.2, 0.05]} p={[-0.5, 0.8, 1.31]} c="#050505" rad={0.02} />
    </group>
  );
};

/* ══ 5. Мажор Артур: R6 «rich», рюкзак на спине ══ */
export type ArthurProps = Omit<R6P, "skin" | "face"> & { face?: Face; backpack?: boolean };

export const Arthur = ({ backpack = true, face = "npc_mock", shades = true, hair = "#d6a23a", hairStyle = "short", pos = [0, 0, 0], rot = 0, scale = 1, ...rest }: ArthurProps) => (
  <group>
    <R6 skin="rich" face={face} shades={shades} hair={hair} hairStyle={hairStyle} pos={pos} rot={rot} scale={scale} {...rest} />
    {backpack && (
      <group position={pos} rotation={[0, rot, 0]} scale={scale}>
        <B s={[1.1, 1.25, 0.5]} p={[0, 3.3, -0.8]} c="#7a4a22" rad={0.18} />
        <B s={[0.12, 0.9, 0.08]} p={[-0.4, 3.7, -0.5]} c="#4a2e14" rad={0.03} />
        <B s={[0.12, 0.9, 0.08]} p={[0.4, 3.7, -0.5]} c="#4a2e14" rad={0.03} />
      </group>
    )}
  </group>
);

/* ══ 6. Родители: R6 «npc», папа и мама ══ */
export type ParentProps = Omit<R6P, "skin" | "face"> & { who: "dad" | "mom"; face?: Face };

const PARENT_PRESET = {
  dad: { tint: "#3b6fb6", tone: "#f1c9a5", hair: "#4a3428", hairStyle: "short" as const, pattern: "stripes" as const },
  mom: { tint: "#e05a8a", tone: "#f6d2b6", hair: "#7a3b1d", hairStyle: "long" as const, pattern: "dots" as const },
};

export const Parent = ({ who, face = "happy", ...rest }: ParentProps) => (
  <R6 skin="npc" face={face} {...PARENT_PRESET[who]} {...rest} />
);

/* ══ 7. Школьная тетрадь: обложка на шарнире открывается по open 0..1 ══ */
export const Notebook = ({ p, rot = [0, 0, 0], open = 1, label = "АЛГЕБРА" }: { p: V3; rot?: V3; open?: number; label?: string }) => {
  const coverTex = cvTex(`nb:cover:${label}`, 512, 320, (c) => {
    c.fillStyle = "#1f7a8c";
    c.fillRect(0, 0, 512, 320);
    c.fillStyle = "#fff";
    rr(c, 60, 110, 392, 100, 14);
    c.fill();
    c.fillStyle = "#1f7a8c";
    c.font = `900 66px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText(label, 256, 162);
  });
  const pageTex = cvTex("nb:pages", 256, 360, (c) => {
    c.fillStyle = "#f7f6f0";
    c.fillRect(0, 0, 256, 360);
    c.strokeStyle = "#a9c4e0";
    c.lineWidth = 2;
    for (let y = 30; y < 360; y += 22) {
      c.beginPath();
      c.moveTo(0, y);
      c.lineTo(256, y);
      c.stroke();
    }
    c.strokeStyle = "#e07a7a";
    c.beginPath();
    c.moveTo(36, 0);
    c.lineTo(36, 360);
    c.stroke();
  });
  return (
    <group position={p} rotation={rot}>
      {/* нижняя обложка */}
      <B s={[1.0, 0.04, 1.4]} p={[0, 0.02, 0]} c="#1f7a8c" rad={0.015} />
      {/* страницы */}
      <B s={[0.94, 0.08, 1.3]} p={[0, 0.08, 0]} c="#f5f5f0" rad={0.01} />
      <mesh position={[0, 0.125, 0]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[0.92, 1.28]} />
        <meshStandardMaterial map={pageTex} roughness={0.9} />
      </mesh>
      {/* верхняя обложка на шарнире у корешка (z = -0.7) */}
      <group position={[0, 0.14, -0.7]} rotation={[-open * Math.PI * 0.97, 0, 0]}>
        <B s={[1.0, 0.05, 1.4]} p={[0, 0, 0.7]} c="#1f7a8c" rad={0.015} />
        <mesh position={[0, 0.03, 0.7]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[0.9, 0.56]} />
          <meshStandardMaterial map={coverTex} roughness={0.6} />
        </mesh>
      </group>
    </group>
  );
};

/* ══ 8. Смятая купюра $1: низкополигональный комок + плоская развернутая купюра ══ */
export const CrumpledBill = ({ p, rot = [0, 0, 0], s = 1 }: { p: V3; rot?: V3; s?: number }) => {
  const blob = useMemo(() => {
    const g = new THREE.IcosahedronGeometry(1, 0);
    const pos = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < pos.count; i++) {
      const x = pos.getX(i);
      const y = pos.getY(i);
      const z = pos.getZ(i);
      // одинаковые вершины получают одинаковый сдвиг (нет трещин)
      const seed = Math.round(x * 1000) * 7 + Math.round(y * 1000) * 13 + Math.round(z * 1000) * 31;
      const k = 0.85 + rnd(seed) * 0.3;
      pos.setXYZ(i, x * k, y * k, z * k);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <group position={p} rotation={rot} scale={s}>
      <mesh geometry={blob} scale={[0.5, 0.35, 0.4]} position={[0, 0.3, 0]} castShadow receiveShadow>
        <meshStandardMaterial map={billTex()} color="#ffffff" roughness={0.8} />
      </mesh>
      {/* развернутая купюра на полу */}
      <mesh position={[0.9, 0.01, 0.3]} rotation={[-Math.PI / 2, 0, 0.4]} receiveShadow>
        <planeGeometry args={[1.2, 0.52]} />
        <meshStandardMaterial map={billTex()} roughness={0.7} />
      </mesh>
    </group>
  );
};

/* ══ 9. Рекламный А-стенд «СУХАРИКИ» + горка пакетов ══ */
export const SukharikiSign = ({ p, rot = 0 }: { p: V3; rot?: number }) => {
  const tex = cvTex("sukh:sign", 1024, 512, (c) => {
    c.fillStyle = "#d6242c";
    c.fillRect(0, 0, 1024, 512);
    c.fillStyle = "#ffe14d";
    c.font = `900 96px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText("СУХАРИКИ  $1  АКЦИЯ", 512, 256);
  });
  const bagColors = ["#ff8a1f", "#ffd21f", "#3bb4ff", "#e05ad0", "#2fd47a"];
  return (
    <group position={p} rotation={[0, rot, 0]}>
      {/* две доски А-образного стенда, верх сходится к центру */}
      {[1, -1].map((sd) => (
        <group key={sd} position={[0, 0.6, sd * 0.35]} rotation={[-sd * 0.4, 0, 0]}>
          <B s={[1.5, 1.0, 0.07]} p={[0, 0, 0]} c="#2a2a30" rad={0.03} />
          <mesh position={[0, 0, sd * 0.04]} castShadow>
            <planeGeometry args={[1.42, 0.92]} />
            <meshStandardMaterial map={tex} roughness={0.5} />
          </mesh>
        </group>
      ))}
      {/* горка пакетов с чипсами */}
      {Array.from({ length: 6 }, (_, i) => (
        <B
          key={i}
          s={[0.3, 0.4, 0.1]}
          p={[1.1 + (rnd(i + 1) - 0.5) * 0.4, 0.2 + Math.floor(i / 3) * 0.3, 0.4 + (rnd(i + 9) - 0.5) * 0.3]}
          rot={[0, (rnd(i + 3) - 0.5) * 0.8, 0]}
          c={bagColors[i % bagColors.length]}
          rad={0.03}
          r={0.4}
        />
      ))}
    </group>
  );
};

/* ══ 10. Платёжный терминал: экран, клавиши; при error>0 — ERROR, искры и дым ══ */
export const Terminal = ({ p, rot = [0, 0, 0], f = 0, error = 0 }: { p: V3; rot?: V3; f?: number; error?: number }) => {
  const isErr = error > 0;
  const okTex = cvTex("term:ok", 256, 200, (c) => {
    c.fillStyle = "#1c6b4a";
    c.fillRect(0, 0, 256, 200);
    c.fillStyle = "#bff5d6";
    c.font = `900 30px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText("СУММА", 128, 52);
    c.font = `900 66px ${FONT}`;
    c.fillText("$1.00", 128, 128);
  });
  const errTex = cvTex("term:err", 256, 200, (c) => {
    c.fillStyle = "#c4161c";
    c.fillRect(0, 0, 256, 200);
    c.fillStyle = "#fff";
    c.font = `900 72px ${FONT}`;
    c.textAlign = "center";
    c.textBaseline = "middle";
    c.fillText("ERROR", 128, 100);
  });
  const n = Math.ceil(14 * Math.min(1, error));
  const smokeN = 6;
  return (
    <group position={p} rotation={rot}>
      {/* корпус */}
      <B s={[0.7, 1.2, 0.25]} p={[0, 0, 0]} c="#1a1d22" r={0.4} rad={0.07} />
      {/* экран */}
      <mesh position={[0, 0.27, 0.13]} castShadow>
        <planeGeometry args={[0.5, 0.36]} />
        <meshStandardMaterial map={isErr ? errTex : okTex} emissiveMap={isErr ? errTex : okTex} emissive="#ffffff" emissiveIntensity={0.35} />
      </mesh>
      {/* слот для карты */}
      <B s={[0.4, 0.03, 0.04]} p={[0, -0.5, 0.13]} c="#050505" rad={0.01} />
      {/* клавиши 3×4 */}
      {[-0.12, -0.24, -0.36, -0.48].map((y) =>
        [-0.18, 0, 0.18].map((x) => (
          <B key={`${x}-${y}`} s={[0.1, 0.06, 0.03]} p={[x, y - 0.0, 0.135]} c="#3a3f47" r={0.5} rad={0.01} />
        )),
      )}
      {/* искры: кубики из экрана, разлетаются и гаснут */}
      {isErr &&
        Array.from({ length: n }, (_, i) => {
          const t = (f * 0.06 + rnd(i)) % 1;
          const vx = (rnd(i + 1) - 0.5) * 1.2;
          const vy = 0.6 + rnd(i + 2) * 0.9;
          const vz = 0.3 + rnd(i + 3) * 0.6;
          const size = (1 - t) * 0.07 + 0.01;
          return (
            <mesh key={`s${i}`} position={[vx * t, 0.27 + vy * t - 1.8 * t * t, 0.14 + vz * t]} scale={size / 0.07} rotation={[t * 6, t * 4, 0]}>
              <boxGeometry args={[0.07, 0.07, 0.07]} />
              <meshStandardMaterial color="#ffd21f" emissive="#ffd21f" emissiveIntensity={1.2} />
            </mesh>
          );
        })}
      {/* дым: серые полупрозрачные сферы, растут и поднимаются */}
      {isErr &&
        Array.from({ length: smokeN }, (_, i) => {
          const t = (f * 0.025 + rnd(i + 40)) % 1;
          const x = (rnd(i + 50) - 0.5) * 0.4 + t * 0.2;
          const y = 0.6 + t * 1.6;
          const sc = 0.15 + t * 0.5;
          return (
            <mesh key={`d${i}`} position={[x, y, 0.1]} scale={sc}>
              <sphereGeometry args={[1, 10, 10]} />
              <meshStandardMaterial color="#9a9ca6" transparent opacity={(1 - t) * 0.5 * Math.min(1, error)} roughness={1} />
            </mesh>
          );
        })}
    </group>
  );
};

/* ══ 11. Экраны телефона (360×720) и сам телефон ══ */
export const PhoneScreenTex = (mode: "rules" | "slider" | "buyself", value = 1): THREE.CanvasTexture => {
  const v = Math.round(value);
  return cvTex(`phone:${mode}:${v}`, 360, 720, (c) => {
    c.fillStyle = "#0d1117";
    c.fillRect(0, 0, 360, 720);
    c.textAlign = "center";
    c.textBaseline = "middle";
    if (mode === "rules") {
      c.fillStyle = "#fff";
      c.font = `900 34px ${FONT}`;
      c.fillText("ПРАВИЛА ГОРОДА", 180, 70);
      c.font = `500 17px ${FONT}`;
      c.fillStyle = "#8b949e";
      c.textAlign = "left";
      const fine = [
        "§1. Город принадлежит всем жителям.",
        "§2. Граждане могут быть куплены.",
        "§3. Цену назначает владелец.",
        "§4. Возврат товара не предусмотрен.",
        "§5. Жаловаться на продажу нельзя.",
      ];
      let y = 140;
      for (const line of fine) {
        for (const l of wrapText(c, line, 300)) {
          c.fillText(l, 30, y);
          y += 24;
        }
        y += 8;
      }
      const body = "Купить можно любого гражданина. Владелец сам назначает новую цену.";
      c.font = `900 26px ${FONT}`;
      const lines = wrapText(c, body, 270);
      const h = lines.length * 34 + 30;
      c.fillStyle = "#ffd21f";
      rr(c, 30, 430, 300, h, 16);
      c.fill();
      c.fillStyle = "#111";
      c.textAlign = "left";
      lines.forEach((l, i) => c.fillText(l, 50, 430 + 24 + i * 34));
    } else if (mode === "slider") {
      c.fillStyle = "#fff";
      c.font = `900 34px ${FONT}`;
      c.fillText("МОЙ ЦЕННИК", 180, 70);
      c.fillStyle = "#7cff9b";
      c.font = `900 60px ${FONT}`;
      c.fillText(`$${v.toLocaleString("en-US")}`, 180, 260);
      // ползунок: позиция = log10(value)/9 ширины трека
      const x0 = 50;
      const tw = 260;
      c.fillStyle = "#30363d";
      rr(c, x0, 396, tw, 12, 6);
      c.fill();
      const kx = x0 + (Math.log10(Math.max(1, v)) / 9) * tw;
      c.fillStyle = "#fff";
      c.beginPath();
      c.arc(kx, 402, 18, 0, Math.PI * 2);
      c.fill();
      c.fillStyle = "#2fd47a";
      rr(c, 40, 540, 280, 86, 20);
      c.fill();
      c.fillStyle = "#06210f";
      c.font = `900 32px ${FONT}`;
      c.fillText("СОХРАНИТЬ", 180, 583);
    } else {
      c.fillStyle = "#fff";
      c.font = `900 120px ${FONT}`;
      c.fillText("$1", 180, 200);
      c.font = `700 28px ${FONT}`;
      c.fillStyle = "#8b949e";
      c.fillText("ВЛАДЕЛЕЦ: АРТУР", 180, 330);
      c.fillStyle = "#2fd47a";
      rr(c, 70, 500, 220, 100, 26);
      c.fill();
      // рябь от нажатия пальца
      c.strokeStyle = "rgba(255,255,255,0.55)";
      c.lineWidth = 6;
      c.beginPath();
      c.arc(180, 550, 62, 0, Math.PI * 2);
      c.stroke();
      c.fillStyle = "#06210f";
      c.font = `900 38px ${FONT}`;
      c.fillText("КУПИТЬ", 180, 550);
    }
  });
};

export const BigPhone = ({ p, rot = [0, 0, 0], s = 1, tex }: { p: V3; rot?: V3; s?: number; tex: THREE.Texture }) => (
  <group position={p} rotation={rot} scale={s}>
    <RoundedBox args={[0.56, 1.05, 0.08]} radius={0.04} smoothness={3} castShadow receiveShadow>
      <Mat c="#15171c" r={0.3} m={0.4} />
    </RoundedBox>
    {/* экран */}
    <mesh position={[0, 0, 0.041]}>
      <planeGeometry args={[0.48, 0.92]} />
      <meshBasicMaterial map={tex} />
    </mesh>
    {/* трещины на стекле */}
    {[
      [0.08, 0.1, 0.5],
      [-0.1, -0.05, -0.7],
      [0.02, -0.25, 0.2],
    ].map(([x, y, a], i) => (
      <mesh key={i} position={[x, y, 0.047]} rotation={[0, 0, a]}>
        <boxGeometry args={[0.008, 0.26, 0.002]} />
        <meshBasicMaterial color="#ffffff" transparent opacity={0.45} />
      </mesh>
    ))}
  </group>
);

/* ══ 12. Чемоданчик: чёрный, золотые уголки, крышка открывается, внутри пачки кэша ══ */
export const Briefcase3 = ({ p, rot = 0, open = 0 }: { p: V3; rot?: number; open?: number }) => (
  <group position={p} rotation={[0, rot, 0]}>
    {/* корпус: низ в y=0, верх в y=0.8 */}
    <B s={[1.2, 0.8, 0.4]} p={[0, 0.4, 0]} c="#141414" r={0.5} rad={0.05} />
    {/* золотые уголки */}
    {[-1, 1].map((sx) =>
      [-1, 1].map((sz) => (
        <B key={`${sx}${sz}`} s={[0.06, 0.84, 0.06]} p={[sx * 0.57, 0.4, sz * 0.17]} c="#d4af37" m={0.8} r={0.3} rad={0.01} />
      )),
    )}
    {/* ручка-дуга */}
    <mesh position={[0, 0.8, 0]} castShadow>
      <torusGeometry args={[0.2, 0.035, 8, 16, Math.PI]} />
      <Mat c="#222" r={0.4} />
    </mesh>
    {/* пачки кэша: видны, когда крышка открыта */}
    <group visible={open > 0.02} scale={Math.min(1, open)} position={[0, 0.8, 0]}>
      {[-0.3, 0.3].map((x) =>
        [0, 1].map((k) => (
          <group key={`${x}${k}`} position={[x, 0.05 + k * 0.13, 0]}>
            <B s={[0.5, 0.1, 0.28]} p={[0, 0, 0]} c="#3f7a3a" r={0.6} rad={0.02} />
            <B s={[0.52, 0.02, 0.1]} p={[0, 0.05, 0]} c="#2c5e28" r={0.6} rad={0.01} />
          </group>
        )),
      )}
    </group>
    {/* крышка: шарнир на задней кромке, открывается назад-вверх */}
    <group position={[0, 0.8, -0.2]} rotation={[-open * 2.3, 0, 0]}>
      <B s={[1.2, 0.06, 0.4]} p={[0, 0.03, 0.2]} c="#141414" r={0.5} rad={0.02} />
      <B s={[0.16, 0.08, 0.04]} p={[0, 0.03, 0.42]} c="#d4af37" m={0.8} r={0.3} rad={0.01} />
    </group>
  </group>
);
