import React from "react";
import * as THREE from "three";
import { signTex, tileTex, wallTex } from "./tex";
import { Model } from "./Model";
import { CityBelow } from "./world";
import type { V3 } from "./R6";

/* ══ Dense Roblox-style locations (world5) ══
   Все комнаты: свой пол, стены, без потолка (камера сверху видит внутрь).
   Персонажи ставятся в указанные точки; камера — в указанные координаты (см. комментарии у каждой комнаты).
   Модели из public/models/*.glb (tools/blender/make_rooms.py). Всё детерминировано, без Math.random. */

const GOLD_C = "#d4a53a";
const CREAM_C = "#f3e7cf";
const RED_C = "#b1122b";

/* ── Примитивы ── */
const B = ({ p, s, c, r = [0, 0, 0], rough = 0.8 }: { p: V3; s: V3; c: string; r?: V3; rough?: number }) => (
  <mesh position={p} rotation={r} castShadow receiveShadow>
    <boxGeometry args={s} />
    <meshStandardMaterial color={c} roughness={rough} />
  </mesh>
);

const Pl = ({ p, r = [0, 0, 0], s, map, c = "#ffffff", emissive = false }: { p: V3; r?: V3; s: [number, number]; map?: THREE.Texture; c?: string; emissive?: boolean }) => (
  <mesh position={p} rotation={r} receiveShadow>
    <planeGeometry args={s} />
    {emissive && map ? (
      <meshStandardMaterial map={map} emissiveMap={map} emissive="#ffffff" emissiveIntensity={1.1} roughness={0.5} />
    ) : (
      <meshStandardMaterial map={map} color={c} roughness={0.9} />
    )}
  </mesh>
);

const Cyl = ({ p, r = [0, 0, 0], rt, rb, h, c, seg = 16, rough = 0.6 }: { p: V3; r?: V3; rt: number; rb: number; h: number; c: string; seg?: number; rough?: number }) => (
  <mesh position={p} rotation={r} castShadow receiveShadow>
    <cylinderGeometry args={[rt, rb, h, seg]} />
    <meshStandardMaterial color={c} roughness={rough} />
  </mesh>
);

/* ══ Освещение ══ */
// Потолочные люстры BankHall (origin у потолка y=15): используются и для точечных ламп интерьера.
export const CHANDELIER_Z = [6, -2, -10, -18, -26];

export const SunsetLights = ({ interior = false }: { interior?: boolean }) => {
  const bg = interior ? "#3a2a20" : "#ffb36b";
  return (
    <>
      <color attach="background" args={[bg]} />
      <fog attach="fog" args={[bg, 60, 240]} />
      <hemisphereLight args={["#ffd8a8", "#7a4b3a", 1.3]} />
      <directionalLight
        position={[-30, 18, 20]}
        color="#ffb070"
        intensity={2.4}
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-left={-40}
        shadow-camera-right={40}
        shadow-camera-top={40}
        shadow-camera-bottom={-40}
        shadow-camera-near={1}
        shadow-camera-far={140}
      />
      <directionalLight position={[20, 12, -10]} color="#a8c8ff" intensity={0.35} />
      {interior &&
        CHANDELIER_Z.map((z) => (
          <pointLight key={z} position={[0, 12, z]} color="#ffd28a" intensity={60} distance={40} decay={1.6} />
        ))}
    </>
  );
};

/* ══ 1. BankHall — дворцовый банковский зал ══
   Размеры: x ∈ [−11, 11], z ∈ [−30, 10] (40 по −Z, 22 по X), потолка нет, высота стен 15.
   Ковёр: z 8 → −30. Персонажи: x ∈ [−1.5, 1.5], z ∈ [−2, 4] (на ковре, y = 0).
   Камера: [0, 7, 16] → смотрит в точку [0, 4, −6]. Сверху: [0, 30, 6] → [0, 0, −8].
   Места для зрителей: HALL_SEATS (y = 0.5, направлены к стойкам банка, z ∈ [−3, −12.6]). */
export const HALL_SEATS: V3[] = [];
for (const s of [-1, 1]) for (const x of [3.6, 5.2]) for (let r = 0; r < 5; r++) HALL_SEATS.push([s * x, 0.5, -3 - r * 2.4]);

export const BankHall = () => {
  const marble = tileTex("#f4efe6", "#d9cfc0", [11, 20], 2);
  const carpetZ = -11; // центр ковра z ∈ [8, −30]
  return (
    <group>
      {/* пол и стены */}
      <Pl p={[0, 0, -10]} r={[-Math.PI / 2, 0, 0]} s={[22, 40]} map={marble} />
      <B p={[-11.3, 7.5, -10]} s={[0.6, 15, 40]} c={CREAM_C} />
      <B p={[11.3, 7.5, -10]} s={[0.6, 15, 40]} c={CREAM_C} />
      <B p={[0, 7.5, -30.3]} s={[22, 15, 0.6]} c={CREAM_C} />
      <B p={[-11.3, 0.6, -10]} s={[0.4, 1.2, 40]} c={GOLD_C} />
      <B p={[11.3, 0.6, -10]} s={[0.4, 1.2, 40]} c={GOLD_C} />
      <B p={[-11.3, 14.5, -10]} s={[0.8, 0.6, 40]} c={GOLD_C} />
      <B p={[11.3, 14.5, -10]} s={[0.8, 0.6, 40]} c={GOLD_C} />
      <B p={[0, 14.5, -30.3]} s={[22, 0.6, 0.8]} c={GOLD_C} />

      {/* ковровая дорожка и золотая кайма */}
      <B p={[0, 0.03, carpetZ]} s={[4.4, 0.06, 38]} c={RED_C} rough={0.95} />
      <B p={[-2.3, 0.07, carpetZ]} s={[0.25, 0.05, 38]} c={GOLD_C} />
      <B p={[2.3, 0.07, carpetZ]} s={[0.25, 0.05, 38]} c={GOLD_C} />

      {/* ряды колонн: 2 × 6 при x = ±7, шаг 6 по z */}
      {[6, 0, -6, -12, -18, -24].map((z) => (
        <React.Fragment key={`col${z}`}>
          <Model name="column" p={[-7, 0, z]} />
          <Model name="column" p={[7, 0, z]} />
        </React.Fragment>
      ))}

      {/* люстры над ковром каждые 8 единиц, подвешены к золотой балке */}
      {CHANDELIER_Z.map((z) => (
        <React.Fragment key={`ch${z}`}>
          <Cyl p={[0, 14.8, z]} rt={0.18} rb={0.18} h={0.6} c={GOLD_C} seg={12} />
          <Model name="chandelier" p={[0, 15, z]} />
        </React.Fragment>
      ))}
      <B p={[0, 14.8, -10]} s={[4.6, 0.5, 40]} c={GOLD_C} />

      {/* ряды кресел по обе стороны ковра (HALL_SEATS) */}
      {HALL_SEATS.map((p, i) => (
        <Model key={`seat${i}`} name="chair" p={[p[0], 0, p[2]]} rot={Math.PI} />
      ))}

      {/* стойки кассиров у задней стены */}
      <B p={[0, 0.9, -27.2]} s={[16, 1.8, 2.2]} c="#8a5a2b" />
      <B p={[0, 1.9, -27.2]} s={[16.4, 0.2, 2.6]} c="#f4efe6" rough={0.4} />
      {[-6, -2, 2, 6].map((x) => (
        <Model key={`tel${x}`} name="plant" p={[x, 0, -24.5]} s={0.6} />
      ))}

      {/* золотая вывеска БАНК на задней стене */}
      <Pl p={[0, 10, -29.95]} s={[16, 4]} map={signTex("БАНК", "#FFC93C", "#2a1c00", 1024, 256, 180)} emissive />

      {/* флаги по бокам у задней стены */}
      {[-9, 9].map((x) => (
        <React.Fragment key={`flag${x}`}>
          <Cyl p={[x, 6, -22]} rt={0.12} rb={0.12} h={12} c={GOLD_C} seg={10} />
          <B p={[x + Math.sign(-x) * 1.2, 9.6, -21.9]} s={[2.2, 1.4, 0.1]} c={RED_C} />
          <B p={[x + Math.sign(-x) * 1.2, 9.6, -21.85]} s={[0.35, 1.4, 0.12]} c={GOLD_C} />
        </React.Fragment>
      ))}

      {/* растения и колонны у входа */}
      <Model name="plant" p={[-9.5, 0, 7]} s={1.4} />
      <Model name="plant" p={[9.5, 0, 7]} s={1.4} />
      <Model name="plant" p={[-9.5, 0, -14]} s={1.4} />
      <Model name="plant" p={[9.5, 0, -14]} s={1.4} />
    </group>
  );
};

/* ══ 2. ShopInterior — «СУХАРИКИ» ══
   Пол: x ∈ [−12, 12], z ∈ [−14, 8]. Проходы: центральный x ∈ [−4.2, 4.2] (там стоят персонажи),
   левый x = −7, правый x = +7. Персонажи: x ∈ [−3, 3], z ∈ [−2, 2].
   Камера: [0, 6, 13] → [0, 2, −4]. Сверху: [0, 26, 4] → [0, 0, −3].
   Касса у фронта: [0, 0, 4.2] (лицом к покупателям, −Z). */
export const ShopInterior = () => {
  const floor = tileTex("#f4f4f0", "#d6e2ea", [12, 11], 2);
  const shelfRows: [number, number][] = [
    [-9, 1], [-5, -1], [5, 1], [9, -1],
  ];
  const shelfZ = [-10, -4, 2];
  return (
    <group>
      <Pl p={[0, 0, -3]} r={[-Math.PI / 2, 0, 0]} s={[24, 22]} map={floor} />
      <B p={[-12.3, 5, -3]} s={[0.5, 10, 22]} c="#cfe6f2" />
      <B p={[12.3, 5, -3]} s={[0.5, 10, 22]} c="#cfe6f2" />
      <B p={[0, 5, -14.3]} s={[24, 10, 0.5]} c="#cfe6f2" />

      {/* 4 ряда стеллажей → 3 прохода */}
      {shelfRows.map(([x, facing]) =>
        shelfZ.map((z) => (
          <React.Fragment key={`sh${x}_${z}`}>
            <Model name="shop_shelf" p={[x, 0, z]} rot={facing > 0 ? Math.PI / 2 : -Math.PI / 2} />
            {/* ценники на фронтах полок */}
            {[-2.2, 0, 2.2].map((dz) => (
              <Pl
                key={`tag${x}_${z}_${dz}`}
                p={[x - facing * 0.84, 2.6, z + dz]}
                r={[0, facing > 0 ? Math.PI / 2 : -Math.PI / 2, 0]}
                s={[0.9, 0.45]}
                map={signTex("1 $", "#151515", "#FFE27A", 256, 128, 70)}
              />
            ))}
          </React.Fragment>
        )),
      )}

      {/* холодильники вдоль задней стены */}
      {[-2.4, 0, 2.4].map((x) => (
        <Model key={`fr${x}`} name="drinks_fridge" p={[x, 0, -13.2]} />
      ))}
      <Pl p={[0, 7.8, -13.95]} s={[9, 2.2]} map={signTex("СУХАРИКИ $1", "#ff2fa0", "#1a0a22", 1024, 256, 150)} emissive />

      {/* касса у фронта */}
      <Model name="register" p={[0, 0, 4.2]} rot={Math.PI} />

      {/* промо-стойки в концах проходов */}
      {[-7, 7].map((x) => (
        <React.Fragment key={`promo${x}`}>
          <B p={[x, 0.7, 6.5]} s={[1.8, 1.4, 1.4]} c="#ffd23a" />
          <Pl p={[x, 1.6, 6.5]} r={[-Math.PI / 2, 0, 0]} s={[1.8, 1.4]} map={signTex("СКИДКА", "#ff3b48", "#fff6c9", 512, 384, 96)} />
        </React.Fragment>
      ))}

      {/* горшки с растениями у стен */}
      <Model name="plant" p={[-10.5, 0, 6]} s={1.1} />
      <Model name="plant" p={[10.5, 0, 6]} s={1.1} />
      <Model name="plant" p={[-10.5, 0, -12]} s={1.1} />
      <Model name="plant" p={[10.5, 0, -12]} s={1.1} />
    </group>
  );
};

/* ══ 3. Classroom — школьный класс ══
   Пол: x ∈ [−10, 10], z ∈ [−8, 8]. Доска на задней стене z = −8 (y 0.8–4.3).
   Парты: 4 ряда × 3, ряды z = 3.8, 1.2, −1.4, −4.0; стулья (модель) со стороной +1.1 по z.
   Персонажи (ученики) сидят в CLASS_SEATS (y = 0.5, лицом к доске, −Z).
   Камера: [0, 6, 15] → [0, 3, −4]. Сверху: [0, 24, 6] → [0, 0, −2]. */
const CLASS_ROWS = [3.8, 1.2, -1.4, -4.0];
const CLASS_COLS = [-4, 0, 4];
export const CLASS_SEATS: V3[] = [];
for (const z of CLASS_ROWS) for (const x of CLASS_COLS) CLASS_SEATS.push([x, 0.5, z + 1.1]);

export const Classroom = () => {
  const floor = tileTex("#d9b27c", "#c9a06a", [10, 9], 4);
  const windowsTex = wallTex("#f1e6d2", "#ffb36b", [2, 1], "#fff1d6");
  return (
    <group>
      <Pl p={[0, 0, 0]} r={[-Math.PI / 2, 0, 0]} s={[20, 16]} map={floor} />
      <Pl p={[0, 5, -8.2]} r={[0, 0, 0]} s={[20, 10]} map={windowsTex} c="#f1e6d2" />
      <B p={[-10.2, 5, 0]} s={[0.4, 10, 16]} c="#f1e6d2" />
      <B p={[10.2, 5, 0]} s={[0.4, 10, 16]} c="#f1e6d2" />
      <B p={[0, 9.8, -8]} s={[20, 0.4, 0.4]} c={GOLD_C} />
      <B p={[0, 0.1, 8.2]} s={[20, 0.2, 0.4]} c="#8a5a2b" />

      {/* ряды парт */}
      {CLASS_ROWS.map((z) =>
        CLASS_COLS.map((x) => <Model key={`d${x}_${z}`} name="school_desk" p={[x, 0, z]} rot={Math.PI} />),
      )}

      {/* учительский стол и подиум */}
      <Model name="desk" p={[0, 0, -6.4]} />
      <Model name="podium" p={[5.2, 0, -6.6]} rot={Math.PI} />

      {/* доска с текстом (поверхность "board" в модели) */}
      <Model name="blackboard" p={[0, 0, -8]} />
      <Pl p={[0, 2.55, -7.95]} s={[7.6, 3.1]} map={signTex("АЛГЕБРА  2+2=?", "#f4f4f0", "#2f5d3a", 1024, 420, 120)} emissive />

      {/* постеры, шкаф, часы */}
      <Model name="poster" p={[-9.9, 3, -3]} rot={Math.PI / 2} />
      <Model name="poster" p={[-9.9, 3, 3]} rot={Math.PI / 2} />
      <Model name="poster" p={[-3.5, 3, -7.9]} />
      <Model name="poster" p={[3.5, 3, -7.9]} />
      <Model name="bookshelf" p={[9.3, 0, -2]} rot={-Math.PI / 2} />
      <Cyl p={[-6.5, 7.5, -7.85]} r={[Math.PI / 2, 0, 0]} rt={1.1} rb={1.1} h={0.2} c="#ffffff" seg={24} />
      <B p={[-6.5, 7.5, -7.7]} s={[0.1, 1.0, 0.05]} c="#151515" />
      <B p={[-6.5, 7.9, -7.7]} s={[0.1, 0.7, 0.05]} c="#151515" />

      {/* растения по углам */}
      <Model name="plant" p={[-9, 0, 6.5]} s={1.2} />
      <Model name="plant" p={[9, 0, 6.5]} s={1.2} />
    </group>
  );
};

/* ══ 4. PenthouseLobby — люкс-лобби ══
   Пол: x ∈ [−14, 14], z ∈ [−12, 12]. Фронт открыт (z = 12). Персонажи: около столика, x ∈ [−1.5, 1.5], z ∈ [−1, 2].
   Диван у круглого ковра: (0, −4.5), (−4.5, 0), (4.5, 0), ковёр и столик в (0, 0).
   Городская панорама: CityBelow смещён на +70 по Y, чтобы город стоял на уровне пола (внутри он на −70).
   Камера: [0, 7, 24] → [0, 3, 0]. Сверху: [0, 26, 14] → [0, 0, 0]. */
export const PenthouseLobby = () => {
  const marble = tileTex("#fbfbfb", "#e6e3dc", [14, 12], 4);
  return (
    <group>
      <Pl p={[0, 0.02, 0]} r={[-Math.PI / 2, 0, 0]} s={[28, 24]} map={marble} />
      {/* панорамные окна: задняя стена — стекло, за ней город */}
      <Pl p={[0, 7, -12.2]} s={[28, 14]} map={wallTex("#8fb6d8", "#ffd9a0", [4, 1], "#e9e2d0")} c="#b7d3ec" />
      <B p={[-14.2, 7, 0]} s={[0.4, 14, 24]} c="#f2efe9" />
      <B p={[14.2, 7, 0]} s={[0.4, 14, 24]} c="#f2efe9" />
      <B p={[0, 14.2, 0]} s={[28, 0.5, 24]} c="#f2efe9" />
      <group position={[0, 70, 0]}>
        <CityBelow />
      </group>

      {/* золотые колонны */}
      {[[-10, -9], [10, -9], [-10, 9], [10, 9]].map(([x, z]) => (
        <Model key={`pc${x}${z}`} name="column" p={[x, 0.02, z]} color="#f0c44c" />
      ))}
      {/* люстры */}
      {[-4, 4].map((x) => (
        <React.Fragment key={`pl${x}`}>
          <Cyl p={[x, 13.4, 0]} rt={0.12} rb={0.12} h={2.6} c={GOLD_C} seg={10} />
          <Model name="chandelier" p={[x, 12, 0]} s={0.9} />
        </React.Fragment>
      ))}

      {/* круглый ковёр, столик, диваны вокруг */}
      <Model name="rug_round" p={[0, 0.03, 0]} />
      <Cyl p={[0, 0.9, 0]} rt={1.2} rb={1.2} h={0.12} c={GOLD_C} seg={24} />
      <Cyl p={[0, 0.45, 0]} rt={0.12} rb={0.2} h={0.9} c={GOLD_C} seg={12} />
      <Model name="sofa_lux" p={[0, 0, -4.5]} />
      <Model name="sofa_lux" p={[-4.5, 0, 0]} rot={Math.PI / 2} />
      <Model name="sofa_lux" p={[4.5, 0, 0]} rot={-Math.PI / 2} />

      {/* большая лестница (стопка коробок) у левой стены */}
      {Array.from({ length: 8 }, (_, i) => (
        <B key={`st${i}`} p={[-13 + 1.2 * i, 0.25 + 0.5 * i, -9]} s={[1.2, 0.5, 5]} c={i % 2 ? "#f5f2ec" : "#e9e4da"} />
      ))}
      <B p={[-4.6, 4.2, -9]} s={[1.6, 0.4, 5.4]} c={GOLD_C} />
      <B p={[-13.4, 2, -6.4]} s={[0.12, 0.12, 0.12]} c={GOLD_C} />

      {/* лифт с золотыми рамами у правой стены */}
      <B p={[13.6, 3.5, -2]} s={[0.3, 7, 0.4]} c={GOLD_C} />
      <B p={[13.6, 3.5, 2.2]} s={[0.3, 7, 0.4]} c={GOLD_C} />
      <B p={[13.6, 7.3, 0.1]} s={[0.3, 0.4, 4.6]} c={GOLD_C} />
      <B p={[13.55, 3.5, 0.1]} s={[0.12, 6.9, 4.0]} c="#c8ccd2" rough={0.2} />

      {/* растения */}
      <Model name="plant" p={[-12, 0, 10]} s={1.5} />
      <Model name="plant" p={[12, 0, 10]} s={1.5} />
      <Model name="plant" p={[-12, 0, -10]} s={1.5} />
      <Model name="plant" p={[12, 0, -10]} s={1.5} />
      <Model name="flower_box" p={[-13.2, 4.5, 4]} rot={Math.PI / 2} s={1.2} />
      <Model name="flower_box" p={[-13.2, 4.5, -2]} rot={Math.PI / 2} s={1.2} />
    </group>
  );
};

/* ══ 5. MiniCity — игрушечный город для съёмки сверху (высота камеры 40–60) ══
   Сетка 120 × 120: дороги каждые 20 единиц (x, z ∈ {−40, −20, 0, 20, 40}), 36 кварталов по 20×20.
   В каждом квартале 2 дома (кроме парка в квартале (−30, 30)) и дерево. Парк: фонтан и скамейки.
   Машины едут по дорогам при f ∈ [0, 1] (полный круг за f = 1). Река — полоса за западным краем сетки (x ≈ −66).
   Камера: [0, 50, 0.01] → [0, 0, 0] (сверху). */
const wrap = (v: number) => ((((v + 60) % 120) + 120) % 120) - 60;
const CELLS = [-50, -30, -10, 10, 30, 50];
const PARK = [-30, 30];
const CAR_COLORS = ["#2f6fd6", "#d61a2a", "#ffd23a", "#36e27a", "#ff7f11", "#b56bff"];

export const MiniCity = ({ f = 0 }: { f?: number }) => {
  const roads = [-40, -20, 0, 20, 40];
  const houses: { p: V3; name: string; rot: number }[] = [];
  const trees: V3[] = [];
  CELLS.forEach((cx, ci) =>
    CELLS.forEach((cz, cj) => {
      if (cx === PARK[0] && cz === PARK[1]) return;
      const k = ci * 6 + cj;
      // плотная застройка как в диораме: 4 дома на квартал лицом к дорогам + деревья
      [[-4.6, -4.6, Math.PI], [4.6, -4.6, Math.PI], [-4.6, 4.6, 0], [4.6, 4.6, 0]].forEach(([dx, dz, r], q) =>
        houses.push({ p: [cx + dx, 0, cz + dz], name: (k + q) % 3 ? "house" : "house2", rot: r }),
      );
      trees.push([cx, 0, cz - 1.2], [cx - 7.6, 0, cz + 0.4], [cx + 7.6, 0, cz - 0.6]);
    }),
  );
  // машины: 6 на x-дорогах и 6 на z-дорогах
  const cars: { p: V3; rot: number; c: string }[] = [];
  for (let i = 0; i < 6; i++) {
    const z = roads[(i % 5)] + (i < 3 ? 1 : -1);
    const off = (i * 37) % 120 - 60;
    cars.push({ p: [wrap(off + f * 120 * (i % 2 ? -1 : 1)), 0.05, z], rot: i % 2 ? Math.PI : 0, c: CAR_COLORS[i] });
  }
  for (let i = 0; i < 6; i++) {
    const x = roads[(i % 5)] + (i < 3 ? 1 : -1);
    const off = (i * 53) % 120 - 60;
    cars.push({ p: [x, 0.05, wrap(off + f * 120 * (i % 2 ? 1 : -1))], rot: Math.PI / 2 + (i % 2 ? Math.PI : 0), c: CAR_COLORS[(i + 3) % 6] });
  }
  const sprayH = 0.8 + 0.5 * Math.sin(f * Math.PI * 4);
  return (
    <group>
      {/* трава, река, дороги */}
      <Pl p={[0, -0.01, 0]} r={[-Math.PI / 2, 0, 0]} s={[140, 120]} c="#7cc26b" />
      <Pl p={[-66, 0.02, 0]} r={[-Math.PI / 2, 0, 0]} s={[8, 120]} c="#3aa6e0" />
      {roads.map((z) => (
        <Pl key={`rx${z}`} p={[0, 0.02, z]} r={[-Math.PI / 2, 0, 0]} s={[120, 4]} c="#3a3f47" />
      ))}
      {roads.map((x) => (
        <Pl key={`rz${x}`} p={[x, 0.02, 0]} r={[-Math.PI / 2, 0, 0]} s={[4, 120]} c="#3a3f47" />
      ))}
      {/* разметка: белые пунктиры по центру дорог */}
      {roads.map((z) =>
        Array.from({ length: 12 }, (_, i) => (
          <Pl key={`mx${z}_${i}`} p={[-55 + i * 10, 0.03, z]} r={[-Math.PI / 2, 0, 0]} s={[3, 0.25]} c="#f4f4f0" />
        )),
      )}

      {/* дома и деревья */}
      {houses.map((h, i) => (
        <Model key={`h${i}`} name={h.name} p={h.p} rot={h.rot} s={0.55} />
      ))}
      {trees.map((p, i) => (
        <Model key={`t${i}`} name="tree" p={p} s={0.42} />
      ))}

      {/* парк с фонтаном */}
      <Pl p={[PARK[0], 0.03, PARK[1]]} r={[-Math.PI / 2, 0, 0]} s={[18, 18]} c="#5fbf5a" />
      <Cyl p={[PARK[0], 0.2, PARK[1]]} rt={2.6} rb={2.8} h={0.6} c="#d9dce0" seg={24} />
      <Cyl p={[PARK[0], 0.45, PARK[1]]} rt={2.2} rb={2.2} h={0.1} c="#3aa6e0" seg={24} />
      <Cyl p={[PARK[0], 1.0, PARK[1]]} rt={0.35} rb={0.45} h={1.2} c="#d9dce0" seg={12} />
      <Cyl p={[PARK[0], 1.9 + sprayH * 0.5, PARK[1]]} rt={0.12} rb={0.12} h={1.0 + sprayH} c="#9fdcff" seg={8} />
      {[[-5, -5], [5, -5], [-5, 5], [5, 5]].map(([dx, dz]) => (
        <Model key={`pt${dx}${dz}`} name="tree" p={[PARK[0] + dx, 0, PARK[1] + dz]} s={0.4} />
      ))}
      <Model name="bench" p={[PARK[0] - 3.5, 0, PARK[1]]} rot={Math.PI / 2} s={0.5} />
      <Model name="bench" p={[PARK[0] + 3.5, 0, PARK[1]]} rot={-Math.PI / 2} s={0.5} />

      {/* машины */}
      {cars.map((c, i) => (
        <Model key={`car${i}`} name="car" p={c.p} rot={c.rot} s={0.5} color={c.c} />
      ))}
    </group>
  );
};
