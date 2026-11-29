import React from "react";
import { R6, Tag } from "./R6";
import type { TagSpec, V3 } from "./R6";
import type { Face } from "./tex";
import { Cam, beat, closeUp, ei, safe, tg } from "./v2kit";
import type { CamP, StreetKind } from "./v2kit";
import { Burst, Shadow, Sparks } from "./world";
import { Lights } from "./world";
import { DayLights, FRIDGE_TOP, HomeInterior, NightLights, PenthouseV3, Plaza } from "./world3";
import { Arthur, BigPhone, Briefcase3, Cat, FeedMachine, Notebook, Parent, PhoneScreenTex, PigeonFlock, SukharikiSign, Terminal } from "./props3";
import { SuburbLights, SuburbStreet } from "./world4";
import { BankHall, CLASS_SEATS, Classroom, HALL_SEATS, MiniCity, PenthouseLobby, ShopInterior, SunsetLights } from "./world5";
import { Crowd5, MiniPerson } from "./crowd5";
import { street } from "./v2kit";

/* ══ Сцены «Ценник над головой» v3: 16 фраз = 16 функций (индекс = номер фразы).
   Каждая сцена возвращает свет, окружение, персонажей и план(ы) камеры. Паттерны — из scenesV2. ══ */

const one = (f: number): TagSpec => tg("$1", "red", f, true);
const BIG = (f: number): TagSpec => tg("$1,000,000,000", "gold", f, false, 0.55);
const SAM = (f: number, blink = false): TagSpec => tg("ВЛАДЕЛЕЦ: САМ СЕБЕ", "cyan", f, blink, 0.55);
const ARTHUR_TAG = (f: number): TagSpec => tg("$500,000", "gold", f);

/* скорость ходьбы героя по тротуару (ед./кадр); камера едет с той же скоростью */
const WALK = 0.07;

/* Камера на тротуаре: прижимаем камеру к бровке (z ≤ 4.6), как SW в scenesV2 */
const SW = (kind: StreetKind, C0: V3, C1: V3 = C0, o: Partial<CamP> & { side?: 1 | -1 } = {}): CamP => {
  const { cam } = street(kind, C0, C1, o);
  const keep = (p: V3, l: V3): V3 => {
    if (p[2] <= 4.6) return p;
    const dx = p[0] - l[0], dz = p[2] - l[2];
    const r = Math.hypot(dx, dz);
    const nz = 4.6 - l[2];
    const nx = (dx >= 0 ? 1 : -1) * Math.sqrt(Math.max(0, r * r - nz * nz));
    return [l[0] + nx, p[1], l[2] + nz];
  };
  return { ...cam, a: keep(cam.a, cam.la), b: keep(cam.b, cam.lb) };
};

/* улица: фон + свет (день/сумерки/ночь) */
const Street = ({ f, night = false }: { f: number; night?: boolean }) => (
  <>
    <SuburbLights />
    <SuburbStreet f={f} night={night} />
  </>
);

/* прохожие-NPC с ценниками (из scenesV2) */
type Npc = {
  x0: number;
  z: number;
  dir: 1 | -1;
  tint: string;
  tone: string;
  hair: string;
  hs: "short" | "long" | "cap";
  pat?: "knit" | "dots" | "stripes";
  price: string;
};
const NPCS: Npc[] = [
  { x0: -4.4, z: -2.5, dir: 1, tint: "#e2504a", tone: "#f3cfa9", hair: "#2b1d14", hs: "short", price: "$50,000" },
  { x0: -2.2, z: 2.2, dir: -1, tint: "#3f8fe0", tone: "#8d5a3b", hair: "#4a4038", hs: "long", pat: "knit", price: "$100,000" },
  { x0: -0.4, z: -4.2, dir: 1, tint: "#4dbb6b", tone: "#ffd9b8", hair: "#f2b632", hs: "cap", pat: "stripes", price: "$50,000" },
  { x0: 1.8, z: 3.4, dir: -1, tint: "#f2b632", tone: "#c58c5c", hair: "#1a1a1a", hs: "short", pat: "dots", price: "$100,000" },
];
const npc = (c: Npc, f: number, k: number) => (
  <R6
    key={k}
    skin="npc"
    face="npc"
    tint={c.tint}
    tone={c.tone}
    hair={c.hair}
    hairStyle={c.hs}
    pattern={c.pat}
    pos={[c.x0 + c.dir * f * 0.03, 0, c.z]}
    rot={c.dir > 0 ? Math.PI / 2 : -Math.PI / 2}
    walk={f * 0.22}
    frame={f}
    tag={tg(c.price, "green", f)}
  />
);

/* ─── класс: ученики на CLASS_SEATS, учитель у доски ─── */
const TINTS = ["#e2504a", "#3f8fe0", "#4dbb6b", "#f2b632", "#a463d6", "#ff8fb8"];
const KID_FACES: Face[] = ["happy", "laugh", "surprised", "smug", "laugh", "happy"];
const frontSeat = (): V3 => CLASS_SEATS.reduce((a, b) => (b[2] < a[2] ? b : a), CLASS_SEATS[0]);
const Kids = ({ f, skipFront = false }: { f: number; skipFront?: boolean }) => {
  const fs = frontSeat();
  return (
    <>
      {CLASS_SEATS.map((s, k) =>
        skipFront && s === fs ? null : (
          <MiniPerson
            key={k}
            pos={[s[0], s[1] - 0.5 * 0.72, s[2]]}
            rot={Math.PI}
            scale={0.72}
            sit={1}
            tint={TINTS[k % TINTS.length]}
            tone={k % 2 ? "#f3cfa9" : "#8d5a3b"}
            hair="#2b1d14"
            face={KID_FACES[k % KID_FACES.length]}
            frame={f}
          />
        ),
      )}
    </>
  );
};

/* ─── 0. «Продали» ─── */
const S0 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 37, 84, 140]);
  if (i === 0) {
    return (
      <>
        <MiniCity f={f} />
        <SunsetLights />
        <Cam f={bf} d={bd} a={[0, 34, 30]} b={[0, 33, 28.4]} la={[0, 0, 0]} lb={[0, 0, 0]} fov={40} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <Street f={f} />
        <Crowd5 f={f} preset="street" count={45} />
        {NPCS.map((c, k) => npc(c, f, k))}
        <R6 hero skin="broke" face="tired" pos={[-5.5 + bf * WALK, 0, -1.2]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...SW("establish", [-5.5, 0, -1.2], [-5.5 + bd * WALK, 0, -1.2])} />
      </>
    );
  }
  if (i === 2) {
    const sold = bf > 15;
    return (
      <>
        <Street f={f} />
        <R6 skin="npc" face="smug" tint="#3f8fe0" tone="#8d5a3b" hair="#4a4038" hairStyle="short" pos={[0, 0, 1.8]} rot={Math.PI} armR={[1.5, 0]} phone="buy" frame={f} tag={tg("$250,000", "gold", f)} />
        <R6
          skin="npc"
          face={sold ? "surprised" : "npc"}
          tint="#e2504a"
          tone="#f3cfa9"
          hair="#2b1d14"
          hairStyle="short"
          pos={[0, 0, -1.8]}
          rot={0}
          frame={f}
          tag={sold ? tg("ПРОДАНО", "red", f, true) : tg("$100,000", "green", f)}
        />
        <Cam f={bf} d={bd} {...SW("two", [0, 0, 0], [0, 0, 0], { side: 1 })} />
      </>
    );
  }
  return (
    <>
      <Street f={f} />
      <R6 skin="npc" face="surprised" tint="#e2504a" tone="#f3cfa9" hair="#2b1d14" hairStyle="short" pos={[0, 0, -1.8]} rot={0} frame={f} tag={tg("ПРОДАНО", "red", f, true)} />
      <Cam f={bf} d={bd} {...closeUp([0, 4.67, -1.8], -0.8)} />
    </>
  );
};

/* ─── 1. Родители и кот на холодильнике ─── */
const Home = ({ f }: { f: number }) => (
  <>
    <SunsetLights interior />
    <HomeInterior f={f} />
  </>
);

const S1 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 40, 67, 104]);
  if (i === 0) {
    return (
      <>
        <Home f={f} />
        <Parent who="dad" pos={[-2, 0, -2]} face="happy" armR={[2.5 + 0.4 * Math.sin(f * 0.35), 0.5]} frame={f} tag={tg("$50,000", "green", f)} />
        <Cam f={bf} d={bd} {...safe("front", [-2, 0, -2], 0.3, { dist: 12, fov: 55 })} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <Home f={f} />
        <Parent who="mom" pos={[1, 0, -2]} face="laugh" armL={[2.9, 0.3]} armR={[2.9, 0.3]} frame={f} tag={tg("$100,000", "green", f)} />
        <Cam f={bf} d={bd} {...closeUp([1, 4.67, -2], 0)} />
      </>
    );
  }
  if (i === 2) {
    const T: V3 = [FRIDGE_TOP[0], FRIDGE_TOP[1] - 3, FRIDGE_TOP[2]];
    return (
      <>
        <Home f={f} />
        <Cat p={FRIDGE_TOP} f={f} />
        <group position={[FRIDGE_TOP[0], FRIDGE_TOP[1] + 2.6, FRIDGE_TOP[2]]}>
          <Tag t={tg("$3,000", "green", f)} y={0} />
        </group>
        <Cam f={bf} d={bd} {...safe("low", T, 0.3, { dist: 15, fov: 55 })} />
      </>
    );
  }
  return (
    <>
      <Home f={f} />
      <Parent who="dad" pos={[-2, 0, -2]} face="laugh" frame={f} />
      <Parent who="mom" pos={[1, 0, -2]} face="happy" frame={f} />
      <R6 hero skin="broke" face="npc_sad" pos={[-0.5, 0, 0.5]} frame={f} tag={one(f)} />
      <Cat p={FRIDGE_TOP} f={f} />
      <Cam f={bf} d={bd} {...safe("wide", [2.5, 0, -2], 0.2, { dist: 15, fov: 55 })} />
    </>
  );
};

/* ─── 2. Сухарики ─── */
const Shop = () => (
  <>
    <SunsetLights interior />
    <ShopInterior />
  </>
);

const S2 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 47]);
  if (i === 0) {
    return (
      <>
        <Shop />
        <R6 hero skin="broke" face="tired" head={[0.35, 0]} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0)} />
      </>
    );
  }
  return (
    <>
      <Shop />
      <SukharikiSign p={[2.4, 0, 0.5]} />
      <R6 hero skin="broke" face="cry" pos={[0, 0, 0.5]} rot={0} frame={f} tag={one(f)} />
      <Cam f={bf} d={bd} a={[0, 7, 13]} b={[0, 7, 12.4]} la={[0, 3, -4]} lb={[0, 3, -4]} />
    </>
  );
};

/* ─── 3. Артур и папки ─── */
const S3 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 37, 91]);
  if (i === 0) {
    return (
      <>
        <Street f={f} />
        <Arthur pos={[0, 0, 0]} face="npc_mock" frame={f} tag={ARTHUR_TAG(f)} />
        <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0, { up: -0.6 })} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <Street f={f} />
        <Crowd5 f={f} preset="street" count={35} />
        <Arthur pos={[1.8 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} face="npc_mock" frame={f} tag={ARTHUR_TAG(f)} />
        <R6 hero skin="broke" face="tired" pos={[-1.8 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} hold="papers" frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...SW("follow", [-1.8, 0, 0], [-1.8 + bd * WALK, 0, 0])} />
      </>
    );
  }
  const fs = frontSeat();
  return (
    <>
      <SunsetLights interior />
      <Classroom />
      <Kids f={f} skipFront />
      <Arthur pos={[fs[0], fs[1] - 0.5, fs[2]]} rot={Math.PI} sit={1} face="laugh" frame={f} tag={ARTHUR_TAG(f)} />
      <R6 hero skin="broke" face="tired" pos={[0, 0, -4.5]} rot={0} frame={f} tag={one(f)} />
      <Cam f={bf} d={bd} a={[0, 13, 16]} b={[0, 13, 15.2]} la={[0, 2, -3]} lb={[0, 2, -3]} />
    </>
  );
};

/* ─── 4. Укрытие за урной и автомат ─── */
const S4 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 42]);
  const env = (
    <>
      <DayLights />
      <Plaza f={f} />
      <Crowd5 f={f} preset="plaza" count={35} />
    </>
  );
  if (i === 0) {
    return (
      <>
        {env}
        <R6 hero skin="broke" face="panic" kneel={0.5} lean={0.3} frame={f} tag={one(f)} />
        <mesh position={[0.2, 1.1, 1.4]}>
          <cylinderGeometry args={[1, 1, 2.2, 20]} />
          <meshStandardMaterial color="#2f9e5a" roughness={0.6} />
        </mesh>
        <Cam f={bf} d={bd} {...safe("high", [0, 0, 0], 0.3)} />
      </>
    );
  }
  return (
    <>
      {env}
      <FeedMachine p={[3, 0, -1.5]} rot={-0.3} f={f} glow={bf > 10 ? 1 : 0} />
      <R6 hero skin="broke" face="shocked" pos={[0, 0, 0]} rot={0} frame={f} tag={one(f)} />
      <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0, { dist: 4.6 })} />
    </>
  );
};

/* ─── 5. Правила города в телефоне ─── */
const S5 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 40, 75]);
  if (i === 0) {
    return (
      <>
        <Lights kind="dusk" />
        <SuburbStreet f={f} />
        <R6 hero skin="broke" face="tired" phone="rules" armL={[0.95, 0.1]} head={[0.35, 0]} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <Lights kind="dusk" />
        <BigPhone p={[0, 4, 0]} rot={[0, 0, 0]} s={4} tex={PhoneScreenTex("rules")} />
        <Cam f={bf} d={bd} a={[0, 4, 7]} b={[0, 4, 6.3]} la={[0, 4, 0]} lb={[0, 4, 0]} fov={42} />
      </>
    );
  }
  return (
    <>
      <Lights kind="dusk" />
      <SuburbStreet f={f} />
      <R6 hero skin="broke" face="scheming" armR={[2.2, -0.6]} frame={f} tag={one(f)} />
      <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0)} />
    </>
  );
};

/* ─── 6. Карман и банкнота ─── */
const S6 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 25]);
  if (i === 0) {
    return (
      <>
        <Lights kind="dusk" />
        <SuburbStreet f={f} />
        <R6 hero skin="broke" face="surprised" head={[-0.45, 0]} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0)} />
      </>
    );
  }
  return (
    <>
      <Lights kind="dusk" />
      <SuburbStreet f={f} />
      <R6 hero skin="broke" face="scheming" bill pos={[bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} armR={[2.3, 0.1]} frame={f} tag={one(f)} />
      <Cam f={bf} d={bd} {...SW("threeq", [0, 0, 0], [bd * WALK, 0, 0])} />
    </>
  );
};

/* ─── 7. Палец жмёт «КУПИТЬ» ─── */
const S7 = (f: number, d: number): React.ReactNode => {
  const { bf, bd } = beat(f, d, [0]);
  const fx = ei(f, 0, 6, 0.9, 0);
  const fy = ei(f, 0, 6, 2.4, 3.03);
  const fz = ei(f, 0, 6, 2.5, 0.25);
  const shake = f >= 6 && f <= 14 ? 0.03 : 0;
  return (
    <>
      <Street f={f} />
      <BigPhone p={[0, 4, 0]} rot={[0, 0, 0]} s={4} tex={PhoneScreenTex("buyself")} />
      <mesh position={[fx, fy, fz]}>
        <boxGeometry args={[0.35, 0.35, 1.2]} />
        <meshStandardMaterial color="#f1c9a5" />
      </mesh>
      <Cam f={bf} d={bd} a={[0, 4, 7]} b={[0, 4, 6.5]} la={[0, 4, 0]} lb={[0, 4, 0]} fov={42} shake={shake} />
    </>
  );
};

/* ─── 8. Превращение: «ВЛАДЕЛЕЦ» ─── */
const S8 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 56, 91]);
  const awake = f >= 16;
  const arms: [number, number] | undefined = awake ? [2.9, 0.3] : undefined;
  if (i === 0) {
    return (
      <>
        <Lights kind="alley" />
        <SuburbStreet f={f} night />
        <R6
          hero
          skin={awake ? "hustle" : "broke"}
          face={awake ? "happy" : "shocked"}
          armL={arms}
          armR={arms}
          frame={f}
          tag={awake ? SAM(f) : one(f)}
        />
        {awake && <Burst f={f - 16} c="#00F0FF" center={[0, 3.2, 0]} />}
        <Sparks f={f} p={[0, 6.8, 0]} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <Lights kind="alley" />
        <SuburbStreet f={f} night />
        <R6 hero skin="hustle" face="happy" armL={[2.9, 0.3]} armR={[2.9, 0.3]} frame={f} tag={SAM(f)} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
        <pointLight position={[0, 7.4, 3]} color="#ffffff" intensity={6} distance={6} />
      </>
    );
  }
  return (
    <>
      <Lights kind="alley" />
      <SuburbStreet f={f} night />
      <R6 hero skin="hustle" face="happy" frame={f} tag={SAM(f)} />
      <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0)} />
    </>
  );
};

/* ─── 9. Слайдер цены ─── */
const S9 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 34]);
  if (i === 0) {
    return (
      <>
        <Street f={f} />
        <R6 hero skin="hustle" face="smug" phone="market" pos={[bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} armL={[0.95, 0.1]} frame={f} tag={SAM(f)} />
        <Cam f={bf} d={bd} {...SW("threeq", [0, 0, 0], [bd * WALK, 0, 0])} />
      </>
    );
  }
  const value = Math.round(Math.pow(10, ei(bf, 4, bd - 6, 0, 9)));
  return (
    <>
      <Lights kind="dusk" />
      <BigPhone p={[0, 4, 0]} rot={[0, 0, 0]} s={4} tex={PhoneScreenTex("slider", value)} />
      <group position={[0, 9, 1]}>
        <Tag t={BIG(f)} y={0} />
      </group>
      <Cam f={bf} d={bd} a={[0, 4, 7]} b={[0, 4, 6.4]} la={[0, 4, 0]} lb={[0, 4, 0]} fov={42} />
    </>
  );
};

/* ─── 10. Терминал: «НЕДОСТАТОЧНО СРЕДСТВ» ─── */
const S10 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 40, 67, 111]);
  if (i === 0) {
    const az = 8 - 6 * Math.min(1, bf / 75);
    return (
      <>
        <BankHall />
        <SunsetLights interior />
        <Crowd5 f={f} preset="hall" seats={HALL_SEATS} />
        <Arthur pos={[0, 0, az]} rot={Math.PI} walk={bf * 0.22} swing={0.55} face="npc_mock" frame={f} tag={ARTHUR_TAG(f)} />
        <R6 hero skin="hustle" face="smug" pos={[0, 0, 0]} rot={0} frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} a={[0, 9, 18]} b={[0, 9, 17.2]} la={[0, 4, -6]} lb={[0, 4, -6]} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <BankHall />
        <SunsetLights interior />
        <Crowd5 f={f} preset="hall" seats={HALL_SEATS} />
        <Arthur pos={[0, 0, 1.2]} rot={Math.PI} armR={[1.5, 0]} face="npc_mock" frame={f} tag={ARTHUR_TAG(f)} />
        <Terminal p={[0.5, 2.3, 0.2]} f={f} />
        <R6 hero skin="hustle" face="smug" pos={[0, 0, -1.2]} rot={0} frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} a={[5.4, 6.2, 1.4]} b={[5.0, 6.0, 1.2]} la={[0, 3.8, 1]} lb={[0, 3.9, 1]} fov={58} />
      </>
    );
  }
  if (i === 2) {
    return (
      <>
        <DayLights />
        <group position={[0, 4, 0]} scale={3}>
          <Terminal p={[0, 0, 0]} rot={[0, 0, 0]} f={f} error={1} />
        </group>
        <Cam f={bf} d={bd} a={[0, 4, 7]} b={[0, 4, 6.2]} la={[0, 4, 0]} lb={[0, 4, 0]} fov={42} shake={0.02} />
      </>
    );
  }
  return (
    <>
      <BankHall />
      <SunsetLights interior />
      <Crowd5 f={f} preset="audience" count={40} center={[0, -2]} />
      <Arthur pos={[0, 0, 1.2]} rot={0} face="angry" frame={f} tag={ARTHUR_TAG(f)} />
      <Cam f={bf} d={bd} {...closeUp([0, 4.67, 1.2], 0)} />
    </>
  );
};

/* ─── 11. «ВЛАДЕЛЕЦ: ОН» и школа ─── */
const S11 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 43, 80, 106]);
  if (i === 0) {
    return (
      <>
        <Street f={f} />
        <Arthur pos={[0, 0, 0]} face="surprised" frame={f} tag={tg("$5", "grey", f, true)} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <Street f={f} />
        <Arthur pos={[0, 0, 0]} face="cry" head={[0.3, 0]} frame={f} tag={tg("$5", "grey", f, true)} />
        <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0)} />
      </>
    );
  }
  if (i === 2) {
    return (
      <>
        <Street f={f} />
        <Arthur
          pos={[0, 0, 1.8]}
          rot={Math.PI}
          face="cry"
          frame={f}
          tag={bf > 8 ? tg("ВЛАДЕЛЕЦ: ОН", "red", f, false, 0.55) : tg("$5", "grey", f, true)}
        />
        <R6 hero skin="hustle" face="smug" pos={[0, 0, -1.8]} rot={0} armL={[1.5, 0]} phone="market" frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} {...SW("two", [0, 0, 0], [0, 0, 0], { side: 1 })} />
      </>
    );
  }
  const fs = frontSeat();
  return (
    <>
      <SunsetLights interior />
      <Classroom />
      <Kids f={f} skipFront />
      <Arthur
        pos={[fs[0], fs[1] - 0.5, fs[2]]}
        rot={Math.PI}
        sit={1}
        face="cry"
        frame={f}
        tag={tg("ВЛАДЕЛЕЦ: ОН", "red", f, false, 0.55)}
      />
      <Notebook p={[fs[0], 2.2, fs[2] - 0.5]} open={1} />
      <R6 hero skin="hustle" face="smug" pos={[2.6, 0, -4.5]} rot={0} frame={f} tag={BIG(f)} />
      <Cam f={bf} d={bd} a={[-4, 9, 11]} b={[-4, 9, 10.3]} la={[0, 2.5, -3]} lb={[0, 2.5, -3]} />
    </>
  );
};

/* ─── 12. Босс и пентхаус ─── */
const lying = (f: number, face: Face, tag: TagSpec): React.ReactNode => (
  <group position={[-5, 2.9, -0.15]} rotation={[-Math.PI / 2, 0, 0]}>
    <R6 hero skin="boss" face={face} pos={[0, 0, 0]} frame={f} tag={tag} />
  </group>
);

const S12 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 32, 54]);
  if (i === 0) {
    return (
      <>
        <Street f={f} />
        <Crowd5 f={f} preset="envy" count={30} center={[0, 0]} />
        <R6 hero skin={f >= 4 ? "boss" : "hustle"} face="rich_eyes" pos={[0, 0, 0]} rot={0} armL={[2.9, 0.3]} armR={[2.9, 0.3]} frame={f} tag={BIG(f)} />
        {f >= 4 && <Burst f={f - 4} c="#FFC93C" center={[0, 3.2, 0]} />}
        <Cam f={bf} d={bd} {...SW("high", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <SunsetLights interior />
        <PenthouseLobby />
        <R6 hero skin="boss" face="happy" pos={[0, 0, -1 + bf * 0.04]} rot={0} walk={bf * 0.22} swing={0.55} frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} a={[0, 8, 22]} b={[0, 8, 21.4]} la={[0, 3, 0]} lb={[0, 3, 0]} />
      </>
    );
  }
  return (
    <>
      <DayLights />
      <PenthouseV3 />
      {lying(f, "blink", BIG(f))}
      <Cam f={bf} d={bd} {...safe("high", [-5, 0, -1], 0.2, { dist: 15, fov: 55 })} />
    </>
  );
};

/* ─── 13. Ночь: «ПРОДАНО» ─── */
const S13 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 31]);
  const bolt = f < 6 ? 1 - f / 6 : f >= 60 && f < 66 ? 1 - (f - 60) / 6 : 0;
  const env = (
    <>
      <NightLights door={0.3} />
      <PenthouseV3 night bolt={bolt} />
    </>
  );
  if (i === 0) {
    return (
      <>
        {env}
        {lying(f, "blink", BIG(f))}
        <Cam f={bf} d={bd} {...safe("high", [-5, 0, -1], 0.2, { dist: 15, fov: 55 })} />
      </>
    );
  }
  return (
    <>
      {env}
      <R6 hero skin="boss" face="shocked" pos={[-3, 0, -1]} rot={0} frame={f} tag={tg("ПРОДАНО", "red", f, true)} />
      <Cam f={bf} d={bd} a={[-3, 6, 4.5]} b={[-3, 6, 3.9]} la={[-3, 6.8, -1]} lb={[-3, 6.8, -1]} fov={50} />
    </>
  );
};

/* ─── 14. Стук в дверь и чемоданчик ─── */
const S14 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 44, 76]);
  const knock = [2, 10, 18].reduce((s, t) => (f >= t ? s + Math.max(0, 1 - (f - t) / 5) : s), 0);
  if (i === 0) {
    return (
      <>
        <NightLights door={1} />
        <PenthouseV3 night />
        <Cam f={bf} d={bd} a={[2.5, 3.6, 5.6]} b={[3.6, 3.5, 5.4]} la={[10, 3.4, 5]} lb={[10, 3.4, 5]} fov={44} shake={knock * 0.06} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <NightLights door={1} />
        <PenthouseV3 night />
        <R6 hero skin="boss" face="panic" pos={[0, 0, 0]} rot={0} frame={f} />
        <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0, { dist: 3.6 })} />
      </>
    );
  }
  const bx = ei(bf, 0, 30, 9.5, 4);
  return (
    <>
      <NightLights door={1} />
      <PenthouseV3 night />
      <group position={[bx, 0, 0]}>
        <Tag t={BIG(f)} y={2.2} />
      </group>
      <Briefcase3 p={[bx, 0, 0]} open={ei(bf, 10, 30)} />
      <Cam f={bf} d={bd} a={[4, 3.2, 6.5]} b={[4, 3, 5.6]} la={[4, 0.6, 0]} lb={[4, 0.6, 0]} />
    </>
  );
};

/* ─── 15. Тени за спиной ─── */
const S15 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 34, 70]);
  if (i === 0) {
    return (
      <>
        <NightLights door={1} />
        <PenthouseV3 night />
        <Shadow p={[1.6, 0, -1.6]} eyes={ei(bf, 10, 40)} />
        <R6 hero skin="boss" face="shocked" pos={[0, 0, 0]} rot={0} frame={f} tag={tg("ПРОДАНО", "red", f, true)} />
        <Cam f={bf} d={bd} {...closeUp([0, 4.67, 0], 0, { dist: 3.4 })} />
      </>
    );
  }
  if (i === 1) {
    const z = ei(bf, 0, 34, -3, -1.5);
    return (
      <>
        <NightLights door={1} />
        <PenthouseV3 night />
        <Shadow p={[-2.6, 0, z]} eyes={1} />
        <Shadow p={[0, 0, z]} eyes={1} />
        <Shadow p={[2.6, 0, z]} eyes={1} />
        <R6 hero skin="boss" face="panic" pos={[0, 0, 0]} rot={0} frame={f} tag={tg("ПРОДАНО", "red", f, true)} />
        <Cam f={bf} d={bd} {...safe("low", [0, 0, 0], -0.2, { dist: 15, fov: 55 })} />
      </>
    );
  }
  /* конечная карточка «ПРОДАНО» собирается поверх чёрного экрана: здесь только камера */
  return <Cam f={bf} d={bd} {...safe("front", [0, 0, 0], 0, { dist: 15, fov: 55 })} />;
};

export const SCENES_V3: ((f: number, d: number) => React.ReactNode)[] = [S0, S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15];

export const FX_V3: [number, number, string, string, number, number, number][] = [
  [0, 140, "ПИК!", "#7CFF6B", 760, 520, -8],
  [7, 4, "ПИК!", "#00F5D4", 540, 480, -6],
  [8, 16, "ВЖУХ!", "#00F0FF", 540, 470, 6],
  [10, 80, "ERROR", "#FF3B48", 540, 520, -5],
  [11, 83, "ПИК!", "#7CFF6B", 760, 520, 8],
  [12, 4, "БЛИНГ!", "#FFD60A", 540, 470, -6],
  [14, 2, "ТУК!", "#FFFFFF", 320, 520, -10],
  [14, 10, "ТУК!", "#FFFFFF", 780, 600, 8],
  [14, 18, "ТУК!", "#FFFFFF", 520, 420, -4],
];

export const POPUPS_V3: [number, number, number, string, string][] = [[10, 111, 999, "НЕДОСТАТОЧНО СРЕДСТВ", "Продайте почку и повторите попытку"]];

/* план диорамы (tilt-shift): [сцена, с локального кадра, до локального кадра] */
export const DIO_V3: [number, number, number][] = [[0, 0, 37]];
