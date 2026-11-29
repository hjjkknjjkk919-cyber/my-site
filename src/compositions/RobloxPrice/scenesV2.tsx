import React from "react";
import { R6, Tag } from "./R6";
import type { TagSpec, V3 } from "./R6";
import type { Face } from "./tex";
import { Cam, beat, ei, safe, street, tg } from "./v2kit";
import type { CamP, StreetKind } from "./v2kit";
import { Burst, Lights, Shadow, Sparks } from "./world";
import { DayLights, FRIDGE_TOP, HomeInterior, NightLights, PenthouseV3, Plaza, SchoolDesk } from "./world3";
import { Arthur, BigPhone, Briefcase3, Cat, FeedMachine, Notebook, Parent, PhoneScreenTex, PigeonFlock, SukharikiSign, Terminal } from "./props3";
import { SuburbLights, SuburbStreet } from "./world4";
import { Crowd4 } from "./crowd4";

/* ══ Сцены «Ценник над головой» v2: 16 фраз = 16 функций (индекс = номер фразы).
   Каждая сцена возвращает свет, окружение, персонажей и ровно один <Cam>. ══ */

const one = (f: number): TagSpec => tg("$1", "red", f, true);
const BIG = (f: number, st: "gold" | "cyan" = "gold"): TagSpec => tg("$1,000,000,000", st, f, false, 0.55);
const ARTHUR_TAG = (f: number): TagSpec => tg("$500,000", "gold", f);

/* скорость ходьбы героя по тротуару (ед./кадр); камера едет с той же скоростью */
const WALK = 0.07;
/* камера для интерьеров: ближе и на уровне глаз, персонаж ≈45% высоты кадра */
const CLOSE = { dist: 15, fov: 55 };

/* Камера на тротуаре: helper street() ставит 3/4, сверху и «два» за дорогой (z>6.4) —
   прижимаем камеру к бровке (z ≤ 4.6), чтобы не смотреть на людей через проезжую часть. */
const SW = (kind: StreetKind, C0: V3, C1: V3 = C0, o: Partial<CamP> & { side?: 1 | -1 } = {}): CamP => {
  const { cam } = street(kind, C0, C1, o);
  // камера остаётся на тротуаре (z ≤ 4.6), но сохраняет дистанцию: уходит вдоль улицы, а не подъезжает вплотную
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

const CROWD: Npc[] = [
  { x0: -4.4, z: -2.5, dir: 1, tint: "#e2504a", tone: "#f3cfa9", hair: "#2b1d14", hs: "short", price: "$50,000" },
  { x0: -2.2, z: 2.2, dir: -1, tint: "#3f8fe0", tone: "#8d5a3b", hair: "#4a4038", hs: "long", pat: "knit", price: "$100,000" },
  { x0: -0.4, z: -4.2, dir: 1, tint: "#4dbb6b", tone: "#ffd9b8", hair: "#f2b632", hs: "cap", pat: "stripes", price: "$50,000" },
  { x0: 1.8, z: 3.4, dir: -1, tint: "#f2b632", tone: "#c58c5c", hair: "#1a1a1a", hs: "short", pat: "dots", price: "$100,000" },
  { x0: 3.6, z: -1.2, dir: 1, tint: "#a463d6", tone: "#f3cfa9", hair: "#6b3a1e", hs: "long", price: "$100,000" },
  { x0: 5.2, z: 0.6, dir: -1, tint: "#ff8fb8", tone: "#8d5a3b", hair: "#3a2a20", hs: "short", pat: "knit", price: "$50,000" },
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

/* ─── 0. «Продали» ─── */
const S0 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 82, 155]);
  if (i === 0) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        {CROWD.map((c, k) => npc(c, f, k))}
        <R6 hero skin="broke" face="tired" pos={[-5.5 + bf * WALK, 0, -1.2]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...SW("establish", [-5.5, 0, -1.2], [-5.5 + bd * WALK, 0, -1.2])} />
      </>
    );
  }
  if (i === 1) {
    const sold = bf > 20;
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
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
      <SuburbLights />
      <SuburbStreet f={f} />
      <Crowd4 f={f} />
      <R6 skin="npc" face="smug" tint="#3f8fe0" tone="#8d5a3b" hair="#4a4038" hairStyle="short" pos={[1.8 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} frame={f} tag={tg("$250,000", "gold", f)} />
      <R6
        skin="npc"
        face="npc_sad"
        tint="#e2504a"
        tone="#f3cfa9"
        hair="#2b1d14"
        hairStyle="short"
        pos={[-1.8 + bf * WALK, 0, 0]}
        rot={Math.PI / 2}
        walk={bf * 0.22}
        frame={f}
        tag={tg("ПРОДАНО", "red", f, true)}
      />
      <Cam f={bf} d={bd} {...SW("threeq", [0, 0, 0], [bd * WALK, 0, 0])} />
    </>
  );
};

/* ─── 1. Родители и кот на холодильнике ─── */
const S1 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 62, 98, 167]);
  const env = (
    <>
      <DayLights />
      <HomeInterior f={f} />
    </>
  );
  if (i === 0) {
    return (
      <>
        {env}
        <Parent who="dad" pos={[-2, 0, -2]} face="laugh" armR={[2.5 + 0.4 * Math.sin(f * 0.35), 0.5]} frame={f} tag={tg("$50,000", "green", f)} />
        <Cam f={bf} d={bd} {...safe("threeq", [-2, 0, -2], 0.3, CLOSE)} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        {env}
        <Parent who="mom" pos={[1, 0, -2]} face="happy" armL={[2.9, 0.3]} armR={[2.9, 0.3]} frame={f} tag={tg("$100,000", "green", f)} />
        <Cam f={bf} d={bd} {...safe("front", [1, 0, -2], -0.2, CLOSE)} />
      </>
    );
  }
  if (i === 2) {
    const T: V3 = [FRIDGE_TOP[0], FRIDGE_TOP[1] - 3, FRIDGE_TOP[2]];
    return (
      <>
        {env}
        <Cat p={FRIDGE_TOP} f={f} />
        <group position={[FRIDGE_TOP[0], FRIDGE_TOP[1] + 2.6, FRIDGE_TOP[2]]}>
          <Tag t={tg("$3,000", "green", f)} y={0} />
        </group>
        <Cam f={bf} d={bd} {...safe("low", T, 0.3, CLOSE)} />
      </>
    );
  }
  return (
    <>
      {env}
      <Parent who="dad" pos={[-2, 0, -2]} face="laugh" frame={f} />
      <Parent who="mom" pos={[1, 0, -2]} face="happy" frame={f} />
      <R6 hero skin="broke" face="npc_sad" pos={[-0.5, 0, 0.5]} frame={f} tag={tg("$1", "red", f, true)} />
      <Cat p={FRIDGE_TOP} f={f} />
      <Cam f={bf} d={bd} {...safe("wide", [2.5, 0, -2], 0.2, CLOSE)} />
    </>
  );
};

/* ─── 2. Сухарики ─── */
const S2 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 78]);
  if (i === 0) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <R6 hero skin="broke" face="tired" pos={[-5.5 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...SW("lead", [-5.5, 0, 0], [-5.5 + bd * WALK, 0, 0])} />
      </>
    );
  }
  return (
    <>
      <SuburbLights />
      <SuburbStreet f={f} />
      <Crowd4 f={f} />
      <SukharikiSign p={[2.5, 0, 0.5]} />
      <R6 hero skin="broke" face="cry" frame={f} tag={one(f)} />
      <Cam f={bf} d={bd} {...SW("high", [0, 0, 0])} />
    </>
  );
};

/* ─── 3. Артур и папки ─── */
const S3 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 80, 107, 156]);
  const heroTag = f > 122 ? tg("ВЛАДЕЛЕЦ: АРТУР", "red", f, false, 0.55) : one(f);
  if (i === 0) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <R6 hero skin="broke" face="tired" pos={[-4 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...SW("follow", [-4, 0, 0], [-4 + bd * WALK, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <Arthur pos={[0, 0, 0]} face="npc_mock" frame={f} tag={ARTHUR_TAG(f)} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
      </>
    );
  }
  if (i === 2) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <Arthur pos={[0, 0, 1.8]} rot={Math.PI} face="npc_mock" armR={[1.5, 0]} phone="buy" frame={f} tag={ARTHUR_TAG(f)} />
        <R6 hero skin="broke" face="angry" pos={[0, 0, -1.8]} rot={0} frame={f} tag={heroTag} />
        <Cam f={bf} d={bd} {...SW("two", [0, 0, 0], [0, 0, 0], { side: 1 })} />
      </>
    );
  }
  return (
    <>
      <SuburbLights />
      <SuburbStreet f={f} />
      <Crowd4 f={f} />
      <Arthur pos={[1.8 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} face="npc_mock" frame={f} tag={ARTHUR_TAG(f)} />
      <R6 hero skin="broke" face="tired" pos={[-1.8 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} hold="papers" frame={f} tag={heroTag} />
      <Cam f={bf} d={bd} {...SW("threeq", [0, 0, 0], [bd * WALK, 0, 0])} />
    </>
  );
};

/* ─── 4. Укрытие за урной и автомат ─── */
const S4 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 102, 171]);
  const env = (
    <>
      <DayLights />
      <Plaza f={f} />
      <Crowd4 f={f} area="plaza" />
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
        <Cam f={bf} d={bd} {...safe("front", [0, 0, 0], -0.25, CLOSE)} />
      </>
    );
  }
  if (i === 1) {
    const T: V3 = [3.3, 0, 0.3];
    return (
      <>
        {env}
        <FeedMachine p={[5, 0, 0]} rot={-0.6} f={f} glow={bf > 10 ? 1 : 0} />
        <R6
          hero
          skin="broke"
          face="shocked"
          pos={[1.6, 0, 0.6]}
          rot={0.6}
          frame={f}
          tag={bf > 14 ? tg("ВЛАДЕЛЕЦ: АВТОМАТ", "red", f, false, 0.55) : one(f)}
        />
        <Cam f={bf} d={bd} {...safe("threeq", T, 0.2, CLOSE)} />
      </>
    );
  }
  const s = Math.sin(f * 0.5);
  return (
    <>
      {env}
      <R6 hero skin="broke" face="angry" armL={[2.2 + 0.7 * s, 0.3]} armR={[2.2 + 0.7 * s, 0.3]} frame={f} tag={one(f)} />
      <PigeonFlock center={[0, 0, 0]} f={f} n={14} radius={5} />
      <Cam f={bf} d={bd} {...safe("high", [0, 0, 0], 0.3, CLOSE)} />
    </>
  );
};

/* ─── 5. Правила города в телефоне ─── */
const S5 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 86, 173]);
  if (i === 0) {
    return (
      <>
        <Lights kind="dusk" />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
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
      <Crowd4 f={f} />
      <R6 hero skin="broke" face="scheming" armR={[2.2, -0.6]} frame={f} tag={one(f)} />
      <Cam f={bf} d={bd} {...SW("high", [0, 0, 0])} />
    </>
  );
};

/* ─── 6. Карман и банкнота ─── */
const S6 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 62, 103]);
  if (i === 0) {
    return (
      <>
        <Lights kind="dusk" />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <R6 hero skin="broke" face="npc_sad" head={[-0.45, 0]} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <Lights kind="dusk" />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <R6 hero skin="broke" face="surprised" armR={[-0.3, 0.1]} lean={0.1} frame={f} tag={one(f)} />
        <Cam f={bf} d={bd} {...SW("threeq", [0, 0, 0])} />
      </>
    );
  }
  return (
    <>
      <Lights kind="dusk" />
      <SuburbStreet f={f} />
      <Crowd4 f={f} />
      <R6 hero skin="broke" face="scheming" bill pos={[bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} armR={[2.3, 0.1]} frame={f} tag={one(f)} />
      <Cam f={bf} d={bd} {...SW("lead", [0, 0, 0], [bd * WALK, 0, 0])} />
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
      <SuburbLights />
      <SuburbStreet f={f} />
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
  const { i, bf, bd } = beat(f, d, [0, 86, 150]);
  const awake = f >= 8;
  const skin = awake ? "hustle" : "broke";
  const arms: [number, number] | undefined = awake ? [2.9, 0.3] : undefined;
  if (i === 0) {
    return (
      <>
        <Lights kind="alley" />
        <SuburbStreet f={f} night />
        <Crowd4 f={f} />
        <R6
          hero
          skin={skin}
          face={awake ? "happy" : "shocked"}
          armL={arms}
          armR={arms}
          frame={f}
          tag={awake ? tg("ВЛАДЕЛЕЦ: АРТУР", "red", f, false, 0.55) : one(f)}
        />
        {awake && <Burst f={f - 8} c="#00F0FF" center={[0, 3.2, 0]} />}
        <Sparks f={f} p={[0, 6.8, 0]} />
        <Cam f={bf} d={bd} {...SW("threeq", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <Lights kind="alley" />
        <SuburbStreet f={f} night />
        <Crowd4 f={f} />
        <R6 hero skin="hustle" face="happy" armL={[2.9, 0.3]} armR={[2.9, 0.3]} frame={f} tag={tg("ВЛАДЕЛЕЦ: АРТУР", "red", f, true, 0.55)} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
        <pointLight position={[0, 7.4, 3]} color="#ffffff" intensity={6} distance={6} />
      </>
    );
  }
  return (
    <>
      <Lights kind="alley" />
      <SuburbStreet f={f} night />
      <Crowd4 f={f} />
      <R6 hero skin="hustle" face="smug" frame={f} tag={tg("ВЛАДЕЛЕЦ: САМ СЕБЕ", "cyan", f, false, 0.55)} />
      <Cam f={bf} d={bd} {...SW("high", [0, 0, 0])} />
    </>
  );
};

/* ─── 9. Слайдер цены ─── */
const S9 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 52, 138]);
  if (i === 0) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <R6 hero skin="hustle" face="smug" phone="market" armL={[0.95, 0.1]} frame={f} tag={tg("ВЛАДЕЛЕЦ: САМ СЕБЕ", "cyan", f, false, 0.55)} />
        <Cam f={bf} d={bd} {...SW("threeq", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    const value = Math.round(Math.pow(10, ei(bf, 4, bd - 6, 0, 9)));
    return (
      <>
        <Lights kind="dusk" />
        <BigPhone p={[0, 4, 0]} rot={[0, 0, 0]} s={4} tex={PhoneScreenTex("slider", value)} />
        <Cam f={bf} d={bd} a={[0, 4, 7]} b={[0, 4, 6.4]} la={[0, 4, 0]} lb={[0, 4, 0]} fov={42} />
      </>
    );
  }
  return (
    <>
      <SuburbLights />
      <SuburbStreet f={f} />
      <Crowd4 f={f} />
      <R6 hero skin="hustle" face="rich_eyes" pos={[bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} armL={[2.9, 0.3]} armR={[2.9, 0.3]} frame={f} tag={BIG(f)} />
      <Cam f={bf} d={bd} {...SW("lead", [0, 0, 0], [bd * WALK, 0, 0])} />
    </>
  );
};

/* ─── 10. Терминал: «НЕДОСТАТОЧНО СРЕДСТВ» ─── */
const S10 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 75, 98, 153]);
  if (i === 0) {
    const ax = 6 - 4 * Math.min(1, bf / 75);
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <Arthur pos={[ax, 0, 0]} rot={-Math.PI / 2} walk={bf * 0.22} bill face="npc_mock" frame={f} tag={ARTHUR_TAG(f)} />
        <R6 hero skin="hustle" face="smug" pos={[-1.8, 0, 0]} rot={Math.PI / 2} frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} {...SW("high", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <Arthur pos={[1.8, 0, 0]} rot={-Math.PI / 2} face="npc_mock" armR={[1.5, 0]} frame={f} tag={ARTHUR_TAG(f)} />
        <Terminal p={[1.8 - 0.9, 2.3, 1.0]} f={f} />
        <R6 hero skin="hustle" face="smug" pos={[-1.8, 0, 0]} rot={Math.PI / 2} frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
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
      <SuburbLights />
      <SuburbStreet f={f} />
      <Crowd4 f={f} />
      <Arthur pos={[1.8, 0, 0]} rot={-Math.PI / 2} face="angry" frame={f} tag={ARTHUR_TAG(f)} />
      <R6 hero skin="hustle" face="laugh" pos={[-1.8 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} frame={f} tag={BIG(f)} />
      <Cam f={bf} d={bd} {...SW("follow", [-1.8, 0, 0], [-1.8 + bd * WALK, 0, 0])} />
    </>
  );
};

/* ─── 11. «ВЛАДЕЛЕЦ: ОН» и школа ─── */
const S11 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 88, 191, 223]);
  if (i === 0) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <Arthur pos={[0, 0, 0]} face="surprised" frame={f} tag={tg("$5", "grey", f, true)} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <Arthur pos={[0, 0, 0]} face="cry" head={[0.3, 0]} frame={f} tag={tg("$5", "grey", f, true)} />
        <Cam f={bf} d={bd} {...SW("threeq", [0, 0, 0])} />
      </>
    );
  }
  if (i === 2) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <Arthur
          pos={[0, 0, 1.8]}
          rot={Math.PI}
          face="cry"
          frame={f}
          tag={bf > 10 ? tg("ВЛАДЕЛЕЦ: ОН", "red", f, false, 0.55) : tg("$5", "grey", f, true)}
        />
        <R6 hero skin="hustle" face="smug" pos={[0, 0, -1.8]} rot={0} armL={[1.5, 0]} phone="market" frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} {...SW("two", [0, 0, 0], [0, 0, 0], { side: 1 })} />
      </>
    );
  }
  const T: V3 = [1.3, 0, -0.4];
  return (
    <>
      <DayLights />
      <HomeInterior f={f} />
      <SchoolDesk p={[0, 0, 0]} />
      <Arthur pos={[0, -1.0, -1.6]} face="cry" frame={f} />
      <Notebook p={[0, 3.1, 0.2]} open={1} />
      <R6 hero skin="hustle" face="smug" pos={[2.6, 0, 0.8]} rot={-0.6} frame={f} tag={BIG(f)} />
      <Cam f={bf} d={bd} {...safe("high", T, 0.2, CLOSE)} />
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
  const { i, bf, bd } = beat(f, d, [0, 68, 105, 144]);
  if (i === 0) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <R6 hero skin="hustle" face="smug" pos={[-4.5 + bf * WALK, 0, 0]} rot={Math.PI / 2} walk={bf * 0.22} swing={0.55} armL={[0.3, 0.6]} armR={[0.3, 0.6]} frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} {...SW("lead", [-4.5, 0, 0], [-4.5 + bd * WALK, 0, 0])} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        <SuburbLights />
        <SuburbStreet f={f} />
        <Crowd4 f={f} />
        <R6 hero skin="boss" face="rich_eyes" frame={f} tag={BIG(f)} />
        <Burst f={bf} c="#FFC93C" center={[0, 3.2, 0]} />
        <Cam f={bf} d={bd} {...SW("low", [0, 0, 0])} />
      </>
    );
  }
  if (i === 2) {
    const T: V3 = [0, 0, -2];
    return (
      <>
        <DayLights />
        <PenthouseV3 />
        <R6 hero skin="boss" face="happy" pos={[0, 0, -4 + bf * 0.05]} rot={0.3} walk={bf * 0.22} frame={f} tag={BIG(f)} />
        <Cam f={bf} d={bd} {...safe("wide", T, 0.2, CLOSE)} />
      </>
    );
  }
  return (
    <>
      <DayLights />
      <PenthouseV3 />
      {lying(f, "blink", BIG(f))}
      <Cam f={bf} d={bd} {...safe("high", [-5, 0, -1], 0.2, CLOSE)} />
    </>
  );
};

/* ─── 13. Ночь: «ПРОДАНО» ─── */
const S13 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 66, 100]);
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
        <Cam f={bf} d={bd} {...safe("high", [-5, 0, -1], 0.2, CLOSE)} />
      </>
    );
  }
  if (i === 1) {
    return (
      <>
        {env}
        {lying(f, "shocked", tg("ПРОДАНО", "red", f, true))}
        <Cam f={bf} d={bd} {...safe("threeq", [-5, 0, -1], 0.2, CLOSE)} />
      </>
    );
  }
  return (
    <>
      {env}
      <R6 hero skin="boss" face="shocked" pos={[-1, 0, 0]} frame={f} tag={tg("ПРОДАНО", "red", f, true)} />
      <Cam f={bf} d={bd} {...safe("front", [-1, 0, 0], 0, CLOSE)} />
    </>
  );
};

/* ─── 14. Стук в дверь и чемоданчик ─── */
const S14 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 60, 110]);
  const knock = [2, 12, 22].reduce((s, t) => (f >= t ? s + Math.max(0, 1 - (f - t) / 5) : s), 0);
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
        <Briefcase3 p={[ei(bf, 0, 30, 9.5, 4), 0, 0]} open={0} />
        <R6 hero skin="boss" face="surprised" pos={[0, 0, 0]} rot={(Math.PI / 2) * 0.8} frame={f} />
        <Cam f={bf} d={bd} {...safe("low", [2, 0, 0], 0.2, CLOSE)} />
      </>
    );
  }
  return (
    <>
      <NightLights door={1} />
      <PenthouseV3 night />
      <group position={[4, 0, 0]}>
        <Tag t={tg("$1,000,000,000", "gold", f, false, 0.45)} y={2.2} />
      </group>
      <Briefcase3 p={[4, 0, 0]} open={ei(bf, 4, 20)} />
      <Cam f={bf} d={bd} a={[4, 3.2, 6.5]} b={[4, 3, 5.6]} la={[4, 0.6, 0]} lb={[4, 0.6, 0]} />
    </>
  );
};

/* ─── 15. Тени за спиной ─── */
const S15 = (f: number, d: number): React.ReactNode => {
  const { i, bf, bd } = beat(f, d, [0, 61, 124]);
  if (i === 0) {
    return (
      <>
        <NightLights door={1} />
        <PenthouseV3 night />
        <Shadow p={[-2.6, 0, -3]} eyes={ei(bf, 10, 40)} />
        <Shadow p={[0, 0, -3]} eyes={ei(bf, 10, 40)} />
        <Shadow p={[2.6, 0, -3]} eyes={ei(bf, 10, 40)} />
        <R6 hero skin="boss" face="shocked" frame={f} tag={tg("ПРОДАНО", "red", f, true)} />
        <Cam f={bf} d={bd} {...safe("front", [0, 0, 0], 0.2, CLOSE)} />
      </>
    );
  }
  if (i === 1) {
    const z = ei(bf, 0, 61, -3, -1.5);
    return (
      <>
        <NightLights door={1} />
        <PenthouseV3 night />
        <Shadow p={[-2.6, 0, z]} eyes={1} />
        <Shadow p={[0, 0, z]} eyes={1} />
        <Shadow p={[2.6, 0, z]} eyes={1} />
        <R6 hero skin="boss" face="panic" frame={f} tag={tg("ПРОДАНО", "red", f, true)} />
        <Cam f={bf} d={bd} {...safe("low", [0, 0, 0], -0.2, CLOSE)} />
      </>
    );
  }
  return (
    <>
      <Cam f={bf} d={bd} {...safe("front", [0, 0, 0], 0, CLOSE)} />
    </>
  );
};

export const SCENES_V2: ((f: number, d: number) => React.ReactNode)[] = [S0, S1, S2, S3, S4, S5, S6, S7, S8, S9, S10, S11, S12, S13, S14, S15];

export const FX_V2: [number, number, string, string, number, number, number][] = [
  [0, 155, "ПИК!", "#7CFF6B", 760, 520, -8],
  [7, 6, "ПИК!", "#00F5D4", 540, 480, -6],
  [8, 8, "ВЖУХ!", "#00F0FF", 540, 470, 6],
  [10, 98, "ERROR", "#FF3B48", 540, 520, -5],
  [11, 191, "ПИК!", "#7CFF6B", 760, 520, 8],
  [12, 68, "БЛИНГ!", "#FFD60A", 540, 470, -6],
  [14, 2, "ТУК!", "#FFFFFF", 320, 520, -10],
  [14, 12, "ТУК!", "#FFFFFF", 780, 600, 8],
  [14, 22, "ТУК!", "#FFFFFF", 520, 420, -4],
];

export const POPUPS_V2: [number, number, number, string, string][] = [[10, 153, 999, "НЕДОСТАТОЧНО СРЕДСТВ", "Продайте почку и повторите попытку"]];
