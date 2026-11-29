import React from "react";
import { Easing, interpolate } from "remotion";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { R6, Tag, PhoneMesh, type R6P, type TagSpec, type V3 } from "./R6";
import { Alley, Bank, Briefcase, Burst, Car, Coin, DoorHall, FlyingBills, Lights, NightRoom, Penthouse, Shadow, Sparks, Street, Tower } from "./world";
import { BossDesk, CoinRain, Crowd, Dumpster, GlitchScreen, Raccoon, Tears, type Extra } from "./props2";
import { tagTex, type TagStyle } from "./tex";

/* ══ Режиссура v3: 15 сцен (= 15 реплик), внутри каждой 3–6 кадров, склейки по словам.
   Ракурсы чередуются: общий / сверху / снизу-слева / сбоку / через плечо / крупно / сверхкрупно + голландский угол. ══ */
const EIO = Easing.inOut(Easing.cubic);
const ei = (t: number, a: number, b: number, from = 0, to = 1) => interpolate(t, [a, b], [from, to], { easing: EIO, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
const lerp3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const tg = (text: string, st: TagStyle, frame: number, blink = false, scale = 1): TagSpec => ({ text, st, frame, blink, scale });
const RED = (f: number) => tg("$0.99", "red", f, true);
const CYAN = (f: number) => tg("ВЛАДЕЛЕЦ: САМ СЕБЕ", "cyan", f, false, 0.6);
const SOLD = (f: number) => tg("ПРОДАНО!", "red", f, true, 1.05);
const Hero = (p: Omit<R6P, "hero">) => <R6 hero {...p} />;
const fmt = (v: number) => "$" + Math.round(v).toLocaleString("en-US");

/* камера: позиция/цель с наездом, тряска, голландский угол (roll) */
type CamP = { a: V3; b: V3; la: V3; lb: V3; fov?: number; roll?: number; shake?: number };
const Cam = ({ f, d, a, b, la, lb, fov = 42, roll = 0, shake = 0 }: CamP & { f: number; d: number }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const k = ei(f, 0, Math.max(1, d));
  const p = lerp3(a, b, k);
  const l = lerp3(la, lb, k);
  const sx = shake * (Math.sin(f * 2.3) + Math.sin(f * 5.1) * 0.5);
  const sy = shake * (Math.cos(f * 1.9) + Math.sin(f * 4.3) * 0.5);
  cam.fov = fov;
  cam.near = 0.1;
  cam.far = 1500;
  cam.updateProjectionMatrix();
  cam.position.set(p[0] + sx, p[1] + sy, p[2]);
  cam.up.set(Math.sin(roll), Math.cos(roll), 0);
  cam.lookAt(l[0] + sx * 0.5, l[1] + sy * 0.5, l[2]);
  return null;
};
/* пресеты ракурсов вокруг цели T (уровень головы), yaw — куда смотрит персонаж */
type Kind = "wide" | "close" | "xclose" | "low" | "high" | "side" | "top" | "back";
const rig = (k: Kind, T: V3, yaw = 0, o: Partial<CamP> = {}): CamP => {
  const at = (ang: number, dist: number, h: number): V3 => [T[0] + Math.sin(ang) * dist, h, T[2] + Math.cos(ang) * dist];
  const base: Record<Kind, CamP> = {
    wide: { a: at(yaw, 15, T[1] + 1.4), b: at(yaw, 12.5, T[1] + 1.1), la: [T[0], T[1] - 1.2, T[2]], lb: [T[0], T[1] - 1, T[2]], fov: 46 },
    close: { a: at(yaw + 0.25, 4.1, T[1] + 0.25), b: at(yaw + 0.2, 3.4, T[1] + 0.2), la: [T[0], T[1] + 0.35, T[2]], lb: [T[0], T[1] + 0.35, T[2]], fov: 38 },
    xclose: { a: at(yaw, 2.7, T[1] + 0.05), b: at(yaw, 2.25, T[1] + 0.05), la: [T[0], T[1], T[2]], lb: [T[0], T[1], T[2]], fov: 36, roll: 0.06 },
    low: { a: at(yaw - 0.6, 6.5, 0.7), b: at(yaw - 0.5, 5.6, 0.9), la: [T[0], T[1] + 0.6, T[2]], lb: [T[0], T[1] + 0.8, T[2]], fov: 50 },
    high: { a: at(yaw + 0.5, 9, T[1] + 7.5), b: at(yaw + 0.45, 8, T[1] + 6.5), la: [T[0], T[1] - 2, T[2]], lb: [T[0], T[1] - 1.8, T[2]], fov: 44 },
    side: { a: at(yaw + Math.PI / 2, 8.5, T[1] + 0.2), b: at(yaw + Math.PI / 2 + 0.12, 8, T[1] + 0.2), la: [T[0], T[1] - 0.6, T[2]], lb: [T[0], T[1] - 0.6, T[2]], fov: 42 },
    top: { a: [T[0] + 0.3, T[1] + 17, T[2] + 2.2], b: [T[0] + 0.3, T[1] + 14, T[2] + 1.8], la: [T[0], 0, T[2]], lb: [T[0], 0, T[2]], fov: 40 },
    back: { a: at(yaw + Math.PI + 0.35, 4.2, T[1] + 0.6), b: at(yaw + Math.PI + 0.3, 3.8, T[1] + 0.6), la: [T[0] + Math.sin(yaw) * 6, T[1] - 0.3, T[2] + Math.cos(yaw) * 6], lb: [T[0] + Math.sin(yaw) * 6, T[1] - 0.3, T[2] + Math.cos(yaw) * 6], fov: 44 },
  };
  return { ...base[k], ...o };
};
/* номер кадра внутри сцены по склейкам */
const beat = (f: number, d: number, cuts: number[]) => {
  let i = 0;
  for (let k = 0; k < cuts.length; k++) if (f >= cuts[k]) i = k;
  const end = i + 1 < cuts.length ? cuts[i + 1] : d;
  return { i, bf: f - cuts[i], bd: end - cuts[i] };
};
const C = ({ f, d, p }: { f: number; d: number; p: CamP }) => <Cam f={f} d={d} {...p} />;

/* массовка */
const PEEPS: Pick<Extra, "tint" | "tone" | "hair" | "hairStyle" | "pattern">[] = [
  { tint: "#e2504a", tone: "#f3cfa9", hair: "#6b3d1f", hairStyle: "short", pattern: "knit" },
  { tint: "#3f8fe0", tone: "#8d5a3b", hair: "#1c1612", hairStyle: "cap", pattern: "stripes" },
  { tint: "#4dbb6b", tone: "#ffd9b8", hair: "#e9c35a", hairStyle: "long", pattern: "dots" },
  { tint: "#f2b632", tone: "#c58c5c", hair: "#3a2416", hairStyle: "short", pattern: "knit" },
  { tint: "#a463d6", tone: "#f6d2b6", hair: "#a33a1d", hairStyle: "long", pattern: "dots" },
  { tint: "#ff8fb8", tone: "#e0ac7e", hair: "#2a1d14", hairStyle: "long", pattern: "stripes" },
  { tint: "#33c0c0", tone: "#f3cfa9", hair: "#d6a23a", hairStyle: "cap", pattern: "knit" },
  { tint: "#ff8a3d", tone: "#7a4a2e", hair: "#111", hairStyle: "short", pattern: "dots" },
];
const npc = (i: number, e: Partial<Extra>): Extra => ({ skin: "npc", face: "npc", ...PEEPS[i % PEEPS.length], ...e });
const G = (i: number) => tg(["$50,000", "$42,000", "$75,000", "$31,500", "$64,000", "$58,000"][i % 6], "green", i * 7, false, 0.62);

type Scene = (f: number, d: number) => React.ReactNode;
export const SCENES: Scene[] = [
  /* 0: «В этом городе у каждого над башкой горит ценничек! И любой может купить тебя… Пик — и ты чей-то!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 44, 80, 141]);
    const walkers: Extra[] = [0, 1, 2, 3, 4, 5, 6].map((k) => npc(k, { pos: [-14 + k * 4.4, 0, -6 + (k % 3) * 3.2], rot: k % 2 ? -Math.PI / 2 : Math.PI / 2, act: "walk", speed: 0.05 + (k % 3) * 0.015, tag: G(k) }));
    const sold = bf > 22;
    return (
      <>
        <Lights kind="day" />
        <Street />
        {i === 0 && (
          <>
            <C f={bf} d={bd} p={rig("high", [0, 3, -2], 0.3, { a: [-8, 19, 17], b: [-6, 16, 14] })} />
            <Crowd list={walkers} f={f} />
            <Hero skin="broke" face="tired" pos={[0, 0, 1.5]} walk={f * 0.2} swing={0.4} head={[0.25, 0]} frame={f} tag={RED(f)} />
          </>
        )}
        {i === 1 && (
          <>
            <C f={bf} d={bd} p={rig("low", [0, 4.8, 0], 0.2, { la: [0, 5.6, 0], lb: [0, 6.0, 0] })} />
            <R6 {...npc(4, {})} face="happy" pos={[0, 0, 0]} rot={0.2} head={[-0.3, 0]} armR={[2.9, 0.75]} frame={f} tag={tg("$50,000", "green", f, false, 0.9)} />
            <Crowd list={walkers.slice(0, 4).map((w) => ({ ...w, pos: [w.pos![0], 0, w.pos![2] - 6] as V3 }))} f={f} />
          </>
        )}
        {i === 2 && (
          <>
            <C f={bf} d={bd} p={{ a: [0.3, 4.8, 12.5], b: [0.2, 4.6, 11.5], la: [0, 3.6, 0], lb: [0, 3.7, 0], fov: 52 }} />
            <R6 {...npc(1, {})} face={sold ? "happy" : "npc"} pos={[2.2 - (bf > 34 ? (bf - 34) * 0.08 : 0), 0, 0]} rot={-Math.PI / 2} armR={bf < 30 ? [1.45, 0] : [0, 0]} walk={bf > 34 ? bf * 0.22 : undefined} phone={null} frame={f} tag={G(1)} />
            <R6 {...npc(3, {})} face={sold ? "surprised" : "npc"} pos={[-1.6 - (bf > 38 ? (bf - 38) * 0.08 : 0), 0, 0.2]} rot={bf > 38 ? -Math.PI / 2 : Math.PI / 2} walk={bf > 38 ? bf * 0.22 : undefined} head={sold ? [-0.1, 0] : [0, 0]} frame={f} tag={sold ? tg("ПРОДАНО", "red", f, true, 0.75) : G(3)} />
            <Crowd list={[npc(5, { pos: [-6, 0, -5], act: "look", rot: 0.4 }), npc(6, { pos: [5, 0, -6], act: "look", rot: -0.5 })]} f={f} />
          </>
        )}
        {i === 3 && (
          <>
            <C f={bf} d={bd} p={rig("close", [0, 4.75, 0], 0.3, { la: [0, 5.5, 0], lb: [0, 5.6, 0], fov: 52 })} />
            <R6 {...npc(3, {})} face={bf < 12 ? "surprised" : "npc_sad"} pos={[0, 0, 0]} rot={0.3} frame={f} tag={tg("ВЛАДЕЛЕЦ: ДЯДЯ ВАСЯ", "red", f, false, 0.55)} />
          </>
        )}
      </>
    );
  },
  /* 1: «А мой ценник… девяносто девять центиков. Самый дешманский в городе!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 37, 99]);
    const tagBlink = { ...RED(f), blink: Math.sin(f * 1.7) * Math.sin(f * 0.53) > -0.25 };
    return (
      <>
        <Lights kind="day" />
        <Street />
        {i < 2 && <Hero skin="broke" face={i === 0 ? (bf > 20 && bf < 24 ? "blink" : "tired") : "npc_sad"} pos={[0, 0, 0]} head={i === 1 ? [-0.35, 0] : [0.12, 0.08]} frame={f} tag={tagBlink} />}
        {i === 0 && <C f={bf} d={bd} p={{ a: [1.3, 6.0, 5.4], b: [0.9, 5.9, 4.6], la: [0, 5.55, 0], lb: [0, 5.65, 0], fov: 40 }} />}
        {i === 1 && <C f={bf} d={bd} p={{ a: [0.9, 3.4, 2.9], b: [0.7, 3.2, 2.5], la: [0, 6.8, 0], lb: [0, 6.9, 0], fov: 52, roll: -0.08 }} />}
        {i < 2 && (
          <>
            <Sparks f={f} p={[0, 6.75, 0]} />
            <pointLight position={[0, 6.9, 0.8]} color="#ff3a3a" intensity={Math.sin(f * 1.7) > 0 ? 6 : 1} distance={5} />
          </>
        )}
        {i === 2 && (
          <>
            <C f={bf} d={bd} p={rig("wide", [0, 4, 0], 0, { a: [0, 6.5, 14], b: [0, 6, 12], roll: 0.05 })} />
            <Hero skin="broke" face="cry" pos={[0, 0, 0]} head={[0.15, 0]} frame={f} tag={RED(f)} />
            <Crowd list={[npc(0, { pos: [-3.2, 0, -1], rot: 0.9, act: "point" }), npc(2, { pos: [3.1, 0, -0.8], rot: -0.9, act: "laugh" }), npc(5, { pos: [-2.4, 0, -4.5], rot: 0.5, act: "laugh" }), npc(6, { pos: [2.8, 0, -4.2], rot: -0.6, act: "point" })]} f={f} />
          </>
        )}
      </>
    );
  },
  /* 2: «Мажоры тыкали в меня долларом: «Хас-хас-хас! Эй, малой, сбегай-ка за шаурмой!»» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 48, 74, 105]);
    const poke = 1.45 + Math.sin(f * 0.55) * 0.14;
    const rich = (face: R6P["face"], extra: Partial<R6P> = {}) => <R6 skin="rich" face={face} pos={[1.8, 0, 0.3]} rot={-1.05} armR={[poke, -0.1]} bill head={[-0.05, 0.15]} frame={f} tag={tg("$500,000", "gold", f, false, 0.85)} {...extra} />;
    return (
      <>
        <Lights kind="day" />
        <Street />
        <Hero skin="broke" face={i === 3 ? "angry" : i === 2 ? "surprised" : "tired"} pos={[-1.6, 0, 0]} rot={0.7} head={[0.2, -0.15]} armL={i === 3 ? [0.4, 0.5] : [0, 0]} armR={i === 3 ? [0.4, 0.5] : [0, 0]} frame={f} tag={RED(f)} />
        {i === 0 && (
          <>
            {rich("npc_mock")}
            <C f={bf} d={bd} p={{ a: [-4.6, 5.6, -2.0], b: [-4.1, 5.4, -1.4], la: [1.8, 4.5, 0.3], lb: [1.8, 4.6, 0.3], fov: 44 }} />
          </>
        )}
        {i === 1 && (
          <>
            {rich("laugh", { head: [Math.sin(f * 1.4) * 0.12 - 0.1, 0.15], lean: -0.1 })}
            <C f={bf} d={bd} p={{ a: [-1.4, 3.2, 2.6], b: [-1.1, 3.4, 2.3], la: [1.8, 4.9, 0.3], lb: [1.8, 4.9, 0.3], fov: 46, roll: 0.1 }} />
          </>
        )}
        {i >= 2 && rich("npc_mock", i === 2 ? { armR: [1.55, 0], bill: false } : {})}
        {i === 2 && <C f={bf} d={bd} p={{ a: [0.2, 4.8, 12], b: [0.1, 4.7, 11], la: [0.1, 3.8, 0.1], lb: [0.1, 3.9, 0.1], fov: 52 }} />}
        {i === 3 && <C f={bf} d={bd} p={rig("close", [-1.6, 4.7, 0], 0.7)} />}
        <Crowd list={[npc(2, { pos: [-7, 0, -6], act: "talk", rot: 0.7 }), npc(7, { pos: [-5, 0, -6.4], act: "talk", rot: -0.6 }), npc(1, { pos: [6, 0, -4], act: "look", rot: -0.4 })]} f={f} />
      </>
    );
  },
  /* 3: «Меня покупали каждые пять минут! Я спрятался в мусорку — меня и там купил енот!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 52, 101]);
    const hz = -16 + bf * 0.2;
    const jump = ei(bf, 4, 18);
    return (
      <>
        <Lights kind="alley" />
        <Alley />
        <pointLight position={[0, 6, 4]} color="#bfe9ff" intensity={14} distance={14} />
        {i === 0 && (
          <>
            <C f={bf} d={bd} p={{ a: [1.2, 2.0, hz + 7], b: [1.0, 2.2, hz + 7.5], la: [0, 4.2, hz], lb: [0, 4.3, hz + 0.6], fov: 50 }} />
            <Hero skin="broke" face="panic" pos={[0, 0, hz]} walk={f * 0.5} swing={1.0} lean={0.18} head={[-0.1, 0]} armL={[0.6, 0]} phone="dark" frame={f} tag={RED(f)} />
            <Crowd list={[npc(1, { pos: [-1.8, 0, hz - 5], rot: 0, act: "walk", speed: 0, armR: [1.5, 0], face: "happy" }), npc(4, { pos: [1.9, 0, hz - 6.5], rot: 0, act: "walk", speed: 0, armR: [1.5, 0], face: "laugh" })]} f={f} />
          </>
        )}
        {i >= 1 && <Dumpster p={[-3.0, 0, -5]} lid={i === 1 ? 1 - Math.abs(jump - 0.5) * 2 : 0.85} />}
        {i === 1 && (
          <>
            <C f={bf} d={bd} p={{ a: [3.2, 4.4, 4.5], b: [2.8, 4.2, 3.8], la: [-2.4, 2.8, -5], lb: [-2.4, 2.6, -5], fov: 48 }} />
            <Hero skin="broke" face="panic" pos={[-3 + (1 - jump) * 3.5, (jump < 0.5 ? jump * 6 : (1 - jump) * 6) - jump * 2.1, -5 + (1 - jump) * 2]} rot={-1.2} armL={[2.8, 0.2]} armR={[2.8, 0.2]} walk={jump < 0.2 ? f * 0.5 : undefined} frame={f} tag={RED(f)} />
          </>
        )}
        {i === 2 && (
          <>
            <C f={bf} d={bd} p={{ a: [-1.0, 3.0, 0.6], b: [-1.3, 2.9, 0.0], la: [-3.0, 2.6, -5], lb: [-3.0, 2.6, -5], fov: 44 }} />
            <Hero skin="broke" face={bf < 10 ? "surprised" : "shocked"} pos={[-3.6, -2.1, -5]} rot={0.35} head={[0, bf > 10 ? 0.5 : 0]} frame={f} tag={bf < 10 ? RED(f) : tg("ВЛАДЕЛЕЦ: ЕНОТ", "red", f, true, 0.6)} />
            <Raccoon p={[-2.0, ei(bf, 0, 8, -1.6, 1.85), -5.1]} rot={-0.5} s={0.85} f={f} phone />
          </>
        )}
      </>
    );
  },
  /* 4: «И тут — бац! — на асфальте доллар. Целенький баксик!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 25, 67]);
    const fall = Math.max(0, 9 - bf * 1.1);
    const bounce = bf > 8 ? Math.abs(Math.sin((bf - 8) * 0.5)) * Math.max(0, 0.6 - (bf - 8) * 0.04) : 0;
    return (
      <>
        <Lights kind="dusk" />
        <Street lampOn={0.7} />
        {i === 0 && (
          <>
            <C f={bf} d={bd} p={rig("top", [1.5, 0, 4.6], 0, { a: [1.8, 11, 6.8], b: [1.8, 8.5, 6.0] })} />
            <Coin p={[1.5, 0.05 + fall + bounce, 4.6]} rot={[bf * 0.5, 0, bf * 0.3]} s={1.4} />
            <Sparks f={f} p={[1.5, 0.3, 4.6]} c="#fff2a0" />
          </>
        )}
        {i === 1 && (
          <>
            <C f={bf} d={bd} p={{ a: [2.6, 0.6, 9.6], b: [2.4, 0.65, 9.1], la: [0.3, 3.0, 1.5], lb: [0.3, 3.3, 1.5], fov: 56 }} />
            <Coin p={[1.7, 0.05, 6.6]} s={1.5} />
            <Hero skin="broke" face={bf < 14 ? "tired" : "surprised"} pos={[0, 0, Math.min(3.2, -1 + bf * 0.18)]} walk={bf < 22 ? bf * 0.22 : undefined} lean={bf > 22 ? 0.3 : 0} head={bf > 14 ? [0.55, 0.15] : [0.2, 0]} frame={f} tag={RED(f)} />
          </>
        )}
        {i === 2 && (
          <>
            <C f={bf} d={bd} p={rig("close", [0, 4.7, 3.5], 0.15, { la: [0.25, 4.25, 3.5], lb: [0.25, 4.35, 3.5], fov: 46 })} />
            <Hero skin="broke" face="rich_eyes" pos={[0, 0, 3.5]} armR={[1.55, -0.1]} coin head={[-0.05, 0.1]} frame={f} tag={RED(f)} />
            <Sparks f={f + 7} p={[0.3, 4.0, 4.5]} c="#fff2a0" />
          </>
        )}
      </>
    );
  },
  /* 5: «А в правилах написано: купить можно любого. Любого… даже себя?!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 59, 90, 118]);
    const tap = ei(bf, 0, 8);
    const back = ei(bf, 14, 26);
    const cp = lerp3(lerp3([-1.4, 2.4, 7.6], [0.05, 3.7, 5.66], tap), [-0.9, 2.6, 7.2], back);
    const glow = bf >= 8 && bf < 26 ? 1 - (bf - 8) / 18 : 0;
    return (
      <>
        <Lights kind="dusk" />
        <Street lampOn={0.7} />
        {(i === 0 || i === 3) && (
          <>
            <C f={bf} d={bd} p={{ a: [0, 4, 10], b: [0, 4, 9.3], la: [0, 3.9, 0], lb: [0, 3.9, 0], fov: 40, roll: i === 0 ? 0.04 : -0.04, shake: i === 3 && bf >= 8 && bf < 26 ? 0.03 : 0 }} />
            <group position={[0.05, 4.1, 5.5]} rotation={[-0.05, -0.12, 0.04]} scale={2.25}>
              <PhoneMesh mode={i === 0 ? "rules" : "buy"} />
              {i === 3 && (
                <mesh position={[0, -0.18, 0.05]}>
                  <planeGeometry args={[0.44, 0.22]} />
                  <meshBasicMaterial color="#7dffb0" transparent opacity={glow} toneMapped={false} />
                </mesh>
              )}
            </group>
            {i === 3 && (
              <group position={cp}>
                <Coin p={[0, 0, 0]} rot={[Math.PI / 2, 0, 0]} s={1.6} />
                <mesh position={[0.15, -0.55, -0.35]}>
                  <boxGeometry args={[1.3, 1.3, 0.9]} />
                  <meshStandardMaterial color="#f1c9a5" roughness={0.6} />
                </mesh>
              </group>
            )}
          </>
        )}
        {i === 1 && (
          <>
            <C f={bf} d={bd} p={rig("close", [0, 4.7, 0], -0.6)} />
            <Hero skin="broke" face="scheming" pos={[0, 0, 0]} rot={-0.4} armR={[2.2, -0.65]} head={[0.05, -0.15]} phone="rules" armL={[0.9, 0.1]} frame={f} tag={RED(f)} />
          </>
        )}
        {i === 2 && (
          <>
            <C f={bf} d={bd} p={rig("xclose", [0, 4.72, 0], 0.15, { roll: 0.12 })} />
            <Hero skin="broke" face="scheming" pos={[0, 0, 0]} head={[0, Math.sin(bf * 0.2) * 0.1]} frame={f} />
          </>
        )}
      </>
    );
  },
  /* 6: «Пик! Я купил сам себя! Теперь я сам себе начальник, сам себе раб и сам себе мамочка! Хас-хас-хас!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 49, 95, 117, 147, 175]);
    if (i <= 2)
      return (
        <>
          <Lights kind="alley" flash={i === 0 ? Math.max(0, 1 - bf / 8) : 0} />
          <Alley neon="#00F0FF" />
          <pointLight position={[0, 5.5, 4]} color="#bfe9ff" intensity={16} distance={12} />
          {i === 0 && (
            <>
              <C f={bf} d={bd} p={rig("low", [0, 4.4, -1], 0)} />
              <Hero skin={bf >= 4 ? "hustle" : "broke"} face={bf >= 4 ? "happy" : "shocked"} pos={[0, 0, -1]} armL={bf < 6 ? [0.4, 0.95] : [2.9, 0.3]} armR={bf < 6 ? [0.4, 0.95] : [2.9, 0.3]} phone="market" frame={f} tag={bf >= 4 ? { ...CYAN(f), scale: 0.6 * ei(bf, 4, 10, 0.3, 1) } : RED(f)} />
              <Burst f={bf} c="#00F0FF" center={[0, 3.2, -1]} />
              <pointLight position={[0, 3, 1]} color="#00F0FF" intensity={Math.max(0, 1 - bf / 20) * 60} distance={14} />
            </>
          )}
          {i === 1 && (
            <>
              <C f={bf} d={bd} p={rig("low", [0, 4.6, -1], 0.5, { roll: -0.14, fov: 52 })} />
              <Hero skin="hustle" face="laugh" pos={[0, 0, -1]} rot={0.3} head={[Math.sin(f * 1.3) * 0.28, 0]} lean={Math.sin(f * 1.3) * 0.1} armL={[2.9 + Math.sin(f * 0.65) * 0.1, 0.35]} armR={[2.9 - Math.sin(f * 0.65) * 0.1, 0.35]} phone={null} frame={f} tag={CYAN(f)} />
              <pointLight position={[0, 3, 2]} color="#ff4fd8" intensity={20 + Math.sin(f * 0.9) * 10} distance={12} />
            </>
          )}
          {i === 2 && (
            <>
              <C f={bf} d={bd} p={{ a: [2.6, 5.0, 7.5], b: [2.1, 4.8, 6.6], la: [0, 4.0, -1], lb: [0, 4.1, -1], fov: 44 }} />
              <Hero skin="hustle" face="smug" pos={[0, 0, -1]} rot={0.4} armL={[0.3, 0.9]} armR={[0.3, 0.9]} phone={null} frame={f} tag={CYAN(f)} />
            </>
          )}
        </>
      );
    return (
      <>
        <Lights kind="bank" />
        <Bank />
        {i === 3 && (
          <>
            <C f={bf} d={bd} p={{ a: [-1.6, 3.4, 1.8], b: [-1.2, 3.5, 1.0], la: [0, 4.3, -6], lb: [0, 4.4, -6], fov: 46 }} />
            <BossDesk p={[0, 0, -4.4]} />
            <Hero skin="hustle" face="smug" shades pos={[0, 0, -6]} armR={[1.2, 0.1]} phone={null} frame={f} tag={CYAN(f)} />
          </>
        )}
        {i === 4 && (
          <>
            <C f={bf} d={bd} p={rig("high", [0, 3.5, -3], 0.6)} />
            <Hero skin="hustle" face="tired" pos={[0, 0, -3]} rot={0.5 + Math.sin(bf * 0.3) * 0.15} lean={0.45} hold="mop" armR={[0.9 + Math.sin(bf * 0.5) * 0.3, 0]} phone={null} frame={f} tag={CYAN(f)} />
          </>
        )}
        {i === 5 && (
          <>
            <C f={bf} d={bd} p={rig("close", [0, 4.7, -3], -0.5, { la: [0, 4.2, -3], lb: [0, 4.3, -3] })} />
            <Hero skin="hustle" face="happy" apron hold="pan" armR={[1.3, 0.1]} pos={[0, 0, -3]} rot={-0.4} head={[0, 0.25]} phone={null} frame={f} tag={CYAN(f)} />
          </>
        )}
      </>
    );
  },
  /* 7: «Система зависла и такая: «Ну всё, бери весь рынок». Ой-ой-ой, что щас будет…» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 50, 110]);
    return (
      <>
        <Lights kind="bank" />
        <Bank />
        <GlitchScreen p={[0, 7.6, -14.6]} f={f} s={1.2} />
        {i === 0 && <C f={bf} d={bd} p={{ a: [0, 7.0, 1.5], b: [0, 7.2, -0.5], la: [0, 7.6, -14.6], lb: [0, 7.6, -14.6], fov: 50, shake: 0.03 }} />}
        {i === 1 && (
          <>
            <C f={bf} d={bd} p={rig("wide", [0, 4, -3], 0)} />
            <Hero skin="hustle" face="smug" pos={[0, 0, -5.5 + bf * 0.06]} walk={bf * 0.2} swing={0.4} armL={[0.95, 0.1]} phone="market" frame={f} tag={CYAN(f)} />
            <FlyingBills f={f} center={[0, 0, -3]} />
            <Crowd list={[npc(3, { pos: [-4, 0, -11], rot: 0.3, act: "look" }), npc(5, { pos: [4, 0, -11], rot: -0.3, act: "cheer" })]} f={f} />
          </>
        )}
        {i === 2 && (
          <>
            <C f={bf} d={bd} p={rig("close", [0, 4.7, -2], 0.2, { roll: -0.1 })} />
            <Hero skin="hustle" face="scheming" pos={[0, 0, -2]} armL={[1.2 + Math.sin(f * 0.8) * 0.12, -0.35]} armR={[1.2 - Math.sin(f * 0.8) * 0.12, -0.35]} phone={null} frame={f} tag={CYAN(f)} />
            <FlyingBills f={f} center={[0, 0, -3]} n={20} />
          </>
        )}
      </>
    );
  },
  /* 8: «Я скупал чужие долги и толкал втридорога. Небоскрёбик — мой! Тачилка — моя! Даже енот теперь мой!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 52, 78, 111, 147]);
    if (i === 2)
      return (
        <>
          <Lights kind="day" />
          <Tower sold={bf < 4 ? 0 : interpolate(bf, [4, 8, 12], [2.2, 0.9, 1], { extrapolateRight: "clamp" })} />
          <C f={bf} d={bd} p={{ a: [0, 3, 23], b: [0, 2.8, 21], la: [0, 9.5, -14], lb: [0, 10.5, -14], fov: 58 }} />
          <Hero skin="hustle" face="smug" pos={[0, 0, 2]} rot={Math.PI} armR={[2.7, 0]} head={[-0.4, 0]} frame={f} tag={CYAN(f)} />
          <Crowd list={[npc(0, { pos: [-4, 0, 3], rot: Math.PI, act: "look" }), npc(2, { pos: [4, 0, 3.5], rot: Math.PI, act: "cheer" })]} f={f} />
        </>
      );
    return (
      <>
        <Lights kind="dusk" />
        <Street lampOn={0.7} />
        {i === 0 && (
          <>
            <C f={bf} d={bd} p={{ a: [-1.2, 5.0, 13.5], b: [-1.2, 4.8, 12.5], la: [-1.2, 3.6, 0], lb: [-1.2, 3.7, 0], fov: 54 }} />
            <Hero skin="hustle" face="smug" pos={[2.2, 0, 0]} rot={-Math.PI / 2} hold="papers" armR={[1.1, 0]} armL={[0.9, 0.1]} phone="market" frame={f} tag={CYAN(f)} />
            <Crowd list={[0, 1, 2].map((k) => npc(k + 3, { pos: [-0.6 - k * 2.2, 0, 0], rot: Math.PI / 2, act: k === 0 ? "talk" : "look", hold: k === 0 ? "papers" : null, tag: G(k) }))} f={f} />
          </>
        )}
        {i === 1 && (
          <>
            <C f={bf} d={bd} p={rig("low", [0, 4.6, 0], 0.4, { roll: 0.08 })} />
            <Hero skin="hustle" face="smug" pos={[0, 0, 0]} rot={0.3} bill armR={[1.6, 0.2]} phone="market" armL={[0.8, 0.1]} frame={f} tag={CYAN(f)} />
            <FlyingBills f={f} center={[0, 0, 0]} n={26} r={2.6} />
          </>
        )}
        {i === 3 && (
          <>
            <C f={bf} d={bd} p={{ a: [7.5, 3.0, 15], b: [6.6, 2.8, 13.5], la: [0.8, 2.4, 2.2], lb: [0.8, 2.5, 2.2], fov: 44, shake: 0.025 }} />
            <Car p={[-1.5 + bf * 0.02, 0, 2.6]} c="#d61a2a" sport />
            <Hero skin="hustle" face="happy" pos={[3.4, 0, 1.2]} rot={-0.4} armR={[2.8, 0.3]} armL={[0.9, 0.1]} phone="market" frame={f} tag={CYAN(f)} />
          </>
        )}
        {i === 4 && (
          <>
            <C f={bf} d={bd} p={rig("close", [0.4, 2.3, 3], 0.1, { la: [0.4, 2.4, 3], lb: [0.4, 2.5, 3], fov: 44 })} />
            <Raccoon p={[0.4, 0, 3]} s={1} f={f} shades tag={tg("ВЛАДЕЛЕЦ: ОН", "cyan", f, false, 0.45)} />
            <Car p={[-3, 0, -0.5]} c="#d61a2a" sport />
          </>
        )}
      </>
    );
  },
  /* 9: «За одну ночь — миллиардик! Корона сама на башку прилетела.» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 31, 61]);
    const on = !(i === 0 && bf < 5);
    return (
      <>
        <Lights kind="sunset" flash={i === 0 ? Math.max(0, 1 - bf / 9) : 0} />
        <Penthouse />
        <Hero
          skin={on ? "boss" : "hustle"}
          face={!on ? "shocked" : i === 1 ? "rich_eyes" : i === 2 ? (bf < 18 ? "surprised" : "happy") : "happy"}
          pos={[0, 0, 0]}
          armL={i === 0 ? (bf < 22 ? [0.35, 1.0] : [2.8, 0.3]) : i === 1 ? [2.8, 0.3] : [0.2, 0.4]}
          armR={i === 0 ? (bf < 22 ? [0.35, 1.0] : [2.8, 0.3]) : i === 1 ? [2.8, 0.3] : [0.2, 0.4]}
          crownY={i < 2 ? 50 : ei(bf, 0, 20, 7, 0)}
          crownSpin={f * 0.3}
          head={i === 2 ? [-0.35 + ei(bf, 10, 22) * 0.35, 0] : [0, 0]}
          frame={f}
          tag={on ? tg("$1,000,000,000", "gold", f, false, 0.8) : CYAN(f)}
        />
        {i === 0 && (
          <>
            <C f={bf} d={bd} p={rig("wide", [0, 4.5, 0], 0, { a: [0, 5.4, 11], b: [0, 5.2, 8.5] })} />
            <Burst f={bf} c="#FFC93C" n={90} />
            <pointLight position={[0, 4, 2]} color="#ffc93c" intensity={Math.max(0, 1 - bf / 22) * 70} distance={14} />
          </>
        )}
        {i === 1 && (
          <>
            <C f={bf} d={bd} p={rig("close", [0, 4.7, 0], -0.3)} />
            <CoinRain f={f} center={[0, 0, 0.5]} />
          </>
        )}
        {i === 2 && <C f={bf} d={bd} p={rig("low", [0, 5.6, 0], 0.4, { a: [-1.8, 2.4, 3.6], b: [-1.6, 2.6, 3.2], fov: 52 })} />}
      </>
    );
  },
  /* 10: «И я выставил себе самую-самую-пресамую дорогую цену. Чтоб все обзавидовались!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 24, 45, 58, 98]);
    const v = 1e6 + (999999999 - 1e6) * Math.pow(ei(f, 6, 92), 2.2);
    const tag = tg(f >= 92 ? "$999,999,999" : fmt(Math.floor(v / 1e4) * 1e4 + (f % 10) * 1111), "gold", f, false, 1.05);
    if (i === 4)
      return (
        <>
          <Lights kind="dusk" />
          <Street lampOn={0.7} />
          <C f={bf} d={bd} p={{ a: [0.5, 15, 7], b: [0.4, 13, 6], la: [0, 1.5, -1], lb: [0, 1.5, -1], fov: 46 }} />
          <Crowd list={[0, 1, 2, 3, 4, 5, 6].map((k) => npc(k, { pos: [-6 + k * 2, 0, -2 + (k % 2) * 2.5], rot: (k - 3) * 0.12, act: k % 3 === 0 ? "point" : "jealous", tag: G(k) }))} f={f} />
        </>
      );
    const dist = [0, 5.2, 3.6, 2.3][i];
    return (
      <>
        <Lights kind="sunset" />
        <Penthouse />
        <Hero skin="boss" face={i === 0 ? "smug" : "rich_eyes"} pos={[0, 0, 0]} armL={[0.95, 0.1]} phone="market" armR={i > 0 ? [0.3, 0.6] : [0.2, 0.2]} crownY={0} frame={f + 75} tag={tag} />
        {i === 0 ? (
          <C f={bf} d={bd} p={rig("side", [0, 4.6, 0], 0.6)} />
        ) : (
          <C f={bf} d={bd} p={{ a: [0.2, 6.6, dist], b: [0.2, 6.6, dist * 0.92], la: [0, 7.2, 0], lb: [0, 7.2, 0], fov: 44, roll: i === 3 ? 0.14 : i === 2 ? -0.07 : 0 }} />
        )}
      </>
    );
  },
  /* 11: «А тот мажор шлёпнулся на коленочки и разревелся. Хас-хас-хас! Кто теперь за шаурмой?» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 57, 84, 118]);
    return (
      <>
        <Lights kind="dusk" />
        <Street lampOn={0.7} />
        <R6 skin="rich" face={i === 0 ? "npc_sad" : i === 3 ? "surprised" : "cry"} pos={[1.2, 0, 0]} rot={-0.6} kneel={i === 0 ? ei(bf, 10, 22) : 1} head={i === 3 ? [-0.5, 0] : i === 1 ? [0.1, Math.sin(f * 0.6) * 0.25] : [-0.2, 0]} armR={i === 3 ? [1.2, 0] : [0, 0]} frame={f} tag={tg("$500,000", "grey", f, false, 0.8)} />
        {i === 1 && <Tears f={f} p={[1.2, 3.25, 0]} />}
        {i >= 2 && <Hero skin="boss" face={i === 2 ? "laugh" : "smug"} pos={[-2.0, 0, 1.4]} rot={2.2} armR={i === 2 ? [1.55, 0] : [1.35, 0]} hold={i === 3 ? "shawarma" : null} lean={i === 2 ? Math.sin(f * 0.9) * 0.08 : 0} crownY={0} frame={f} tag={tg("$999,999,999", "gold", f, false, 0.9)} />}
        <Crowd list={[npc(0, { pos: [-5, 0, -4], rot: 0.5, act: "look" }), npc(2, { pos: [5.5, 0, -3], rot: -0.6, act: "talk" }), npc(6, { pos: [4, 0, -6], rot: -0.3, act: "point" })]} f={f} />
        {i === 0 && <C f={bf} d={bd} p={rig("wide", [0.6, 4, 0], 0.15)} />}
        {i === 1 && <C f={bf} d={bd} p={rig("close", [1.2, 3.15, 0], -0.5, { la: [1.2, 3.3, 0], lb: [1.2, 3.35, 0] })} />}
        {i === 2 && <C f={bf} d={bd} p={{ a: [2.9, 1.7, 2.6], b: [2.7, 1.8, 2.4], la: [-2, 5.0, 1.4], lb: [-2, 5.2, 1.4], fov: 50, roll: 0.1 }} />}
        {i === 3 && <C f={bf} d={bd} p={{ a: [-0.2, 4.6, 11], b: [-0.3, 4.4, 10], la: [-0.4, 3.4, 0.7], lb: [-0.4, 3.5, 0.7], fov: 52 }} />}
      </>
    );
  },
  /* 12: «Но в полночь ценник мигнул: «ПРОДАНО». Чё?.. Кому?!» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 30, 81]);
    const bolt = f < 6 ? 1 - f / 6 : f >= 46 && f < 52 ? 1 - (f - 46) / 6 : 0;
    const glitch = i === 1 && bf < 18 && Math.floor(bf / 2) % 2 === 0;
    return (
      <>
        <Lights kind="night" flash={bolt * 0.35} />
        <NightRoom bolt={bolt} />
        <pointLight position={[0, 6, 4]} color="#7f9bff" intensity={10} distance={14} />
        <Hero skin="boss" face={i === 0 ? "smug" : i === 1 ? "surprised" : "shocked"} pos={[0, 0, 0]} head={i === 1 ? [-0.4, 0] : [0, 0]} crownY={0} frame={f} tag={i === 0 || glitch ? tg("$999,999,999", "gold", f, false, 1.05) : SOLD(f)} />
        {i === 0 && <C f={bf} d={bd} p={rig("wide", [0, 4.6, 0], 0.3, { a: [3, 6.2, 11.5], b: [2.2, 6, 9.8] })} />}
        {i === 1 && <C f={bf} d={bd} p={{ a: [0.3, 6.2, 4.6], b: [0.2, 6.4, 3.8], la: [0, 7.4, 0], lb: [0, 7.4, 0], fov: 46, shake: glitch ? 0.04 : 0 }} />}
        {i === 2 && <C f={bf} d={Math.min(bd, 6)} p={{ a: [0, 4.7, 5.2], b: [0, 4.72, 2.4], la: [0, 4.7, 0], lb: [0, 4.7, 0], fov: 38, roll: 0.1, shake: 0.02 }} />}
      </>
    );
  },
  /* 13: «Тук. Тук. Тук. Енот, это ты?.. Не-а. Под дверь заехал чемоданчик с миллиардом…» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 51, 92, 115]);
    const knock = [0, 9, 25].reduce((s, t) => s + (f >= t ? Math.max(0, 1 - (f - t) / 5) : 0), 0);
    const cz = interpolate(bf, [4, 30], [-3.6, 0.3], { easing: Easing.out(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    const label = tagTex("$1,000,000,000", "gold").tex;
    return (
      <>
        <Lights kind="night" />
        <DoorHall knock={i === 0 ? knock : 0} leak={i === 3 ? ei(bf, 0, 20) : 0.2} />
        {i === 0 && <C f={bf} d={bd} p={{ a: [-1.8, 1.0, 5.2], b: [-1.5, 1.1, 4.6], la: [0, 3.6, -3], lb: [0, 3.8, -3], fov: 48, shake: knock * 0.05 }} />}
        {(i === 1 || i === 2) && <Hero skin="boss" face={i === 1 ? "panic" : "surprised"} pos={[0.6, 0, 2.6]} rot={i === 1 ? Math.PI : Math.PI * 0.5} lean={i === 1 ? 0.22 : 0} head={i === 2 ? [0, 0.3] : [0, 0]} crownY={0} frame={f} tag={SOLD(f)} />}
        {i === 1 && <C f={bf} d={bd} p={{ a: [2.2, 5.6, 6.6], b: [1.9, 5.5, 6.0], la: [0, 3.8, -3], lb: [0, 3.8, -3], fov: 44 }} />}
        {i === 2 && (
          <>
            <Raccoon p={[3.6, 0, 2.2]} rot={-0.35} s={1.05} f={f} shake={1} shades />
            <C f={bf} d={bd} p={{ a: [1.6, 3.0, 6.6], b: [1.9, 2.9, 6.0], la: [3.3, 2.3, 2.2], lb: [3.3, 2.3, 2.2], fov: 46 }} />
            <pointLight position={[2.6, 4, 4.6]} color="#ffe2b0" intensity={18} distance={9} />
          </>
        )}
        {i === 3 && (
          <>
            <C f={bf} d={bd} p={{ a: [2.0, 1.9, 7.4], b: [1.4, 1.5, 6.2], la: [0, 1.8, -2], lb: [0, 1.4, -1.5], fov: 44 }} />
            <Briefcase p={[0, 0, cz]} label={label} />
            {bf >= 26 && (
              <group position={[0, 0, cz]}>
                <Tag t={tg("$1,000,000,000", "red", f, true, 0.3)} y={1.0} />
              </group>
            )}
          </>
        )}
      </>
    );
  },
  /* 14: «Если у тебя есть цена — всегда найдётся тот, кто заплатит. И за мной пришли новые хозяева… Хас… хас… хас…» */
  (f, d) => {
    const { i, bf, bd } = beat(f, d, [0, 45, 110, 180]);
    const has = [180, 194, 224].reduce((s, t) => s + (f >= t ? Math.max(0, 1 - (f - t) / 8) : 0), 0);
    const step = i >= 2 ? Math.min(2.4, (f - 110) * 0.03) : 0;
    const shadows = (eyes: number) => (
      <>
        <Shadow p={[-2.2, 0, -2.6 + step]} eyes={eyes} />
        <Shadow p={[0, 0, -3.2 + step]} eyes={eyes} />
        <Shadow p={[2.2, 0, -2.6 + step]} eyes={eyes} />
      </>
    );
    return (
      <>
        <Lights kind="void" />
        {i === 0 && (
          <>
            <C f={bf} d={bd} p={{ a: [0, 4.85, 4.4], b: [0, 4.83, 3.7], la: [0.6, 4.85, -1], lb: [0.6, 4.8, -1], fov: 40, shake: 0.008 }} />
            <Hero skin="boss" face="shocked" pos={[0, 0, 0]} crownY={0} frame={f} tag={SOLD(f)} />
            <Shadow p={[2.3, 0, -5.5]} eyes={ei(bf, 10, 30)} />
            <pointLight position={[0, 7, 3.2]} color="#9fb4ff" intensity={9} distance={9} />
          </>
        )}
        {i >= 1 && (
          <>
            <DoorHall knock={0} leak={1} />
            {shadows(i === 1 ? ei(bf, 6, 26) : 1 + has * 2)}
          </>
        )}
        {i === 1 && (
          <>
            <Hero skin="boss" face="panic" pos={[0, 0, 4.2]} rot={Math.PI} crownY={0} frame={f} tag={SOLD(f)} />
            <C f={bf} d={bd} p={{ a: [1.6, 6.8, 10.5], b: [1.3, 6.4, 9.5], la: [0, 3.4, -2], lb: [0, 3.4, -2], fov: 46 }} />
          </>
        )}
        {i === 2 && <C f={bf} d={bd} p={{ a: [-1.4, 0.6, 5.4], b: [-1.2, 0.7, 5.0], la: [0, 4.6, -2], lb: [0, 4.8, -1.5], fov: 54, roll: -0.08 }} />}
        {i === 3 && <C f={bf} d={bd} p={{ a: [0.2, 4.9, 2.2 + step - (f >= 224 ? 0.6 : f >= 194 ? 0.3 : 0)], b: [0.2, 4.9, 1.6 + step - (f >= 224 ? 0.6 : f >= 194 ? 0.3 : 0)], la: [0, 4.85, -3.2 + step], lb: [0, 4.85, -3.2 + step], fov: 40, shake: has * 0.04 }} />}
      </>
    );
  },
];

/* звуки текстом в кадре: [реплика, кадр от начала реплики, текст, цвет, x, y, наклон] */
export const FX: [number, number, string, string, number, number, number][] = [
  [0, 141, "ПИК!", "#7CFF6B", 720, 520, -8],
  [2, 48, "ХАС-ХАС-ХАС!", "#FFE14D", 540, 400, 6],
  [3, 101, "ПИК!", "#7CFF6B", 780, 560, 8],
  [4, 9, "БАЦ!", "#FF5A4D", 560, 520, -6],
  [6, 0, "ПИК!", "#00E5FF", 540, 470, -6],
  [6, 49, "РОК-Н-РОЛЛ!", "#FF5AA0", 540, 420, -6],
  [8, 80, "КА-ЧИНГ!", "#FFD23A", 560, 520, 5],
  [11, 84, "ХАС-ХАС-ХАС!", "#FFE14D", 540, 400, 5],
  [12, 81, "ЧЁ?!", "#FF5AA0", 560, 520, -8],
  [13, 0, "ТУК!", "#FFFFFF", 300, 520, -10],
  [13, 9, "ТУК!", "#FFFFFF", 780, 600, 8],
  [13, 25, "ТУК!", "#FFFFFF", 520, 420, -4],
  [13, 92, "НЕ-А", "#7CFF6B", 760, 480, 8],
  [14, 180, "хас…", "#FF2030", 300, 560, -6],
  [14, 194, "хас…", "#FF2030", 760, 640, 6],
  [14, 224, "хас…", "#FF2030", 540, 460, 0],
];
/* пузырь-мысль с шаурмой: [реплика, от, до] */
export const BUBBLES: [number, number, number][] = [[2, 100, 999]];
