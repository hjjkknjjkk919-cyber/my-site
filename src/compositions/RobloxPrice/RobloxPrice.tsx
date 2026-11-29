import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, Easing, interpolate, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import * as THREE from "three";
import WORDS from "../../data/words.json";
import LINES from "../../data/lines.json";
import { R6, Tag, PhoneMesh, type R6P, type TagSpec, type V3 } from "./R6";
import { Alley, Bank, Briefcase, Burst, Car, Coin, DoorHall, FlyingBills, Lights, NightRoom, Penthouse, Shadow, Sparks, Street, Tower } from "./world";
import { tagTex, type TagStyle } from "./tex";
import { BUBBLES, FX, SCENES } from "./scenes2";

/* ══ Roblox-шортс «Ценник над головой»: 1080×1920, 30 fps, 1200 кадров (40.0 с).
   Полноэкранная 3D-анимация в стиле Roblox (как референс): R6-герой (бини с рожками, визор, пластырь, треснувший телефон),
   3 скина, 16 планов, пословные субтитры с горизонтальным motion blur. ══ */
/* план N начинается с реплики N (src/data/lines.json от scripts/roblox_audio2.py); хронометраж — от голоса */
const LS = (LINES as { starts: number[]; total: number }).starts.map((t, i) => (i === 0 ? 0 : Math.round(t * 30)));
export const RBX_FRAMES = Math.round((LINES as { total: number }).total * 30);
const CARD = LS[15] - 6;
const B = [...LS.slice(0, 15), CARD];
const W = 1080, H = 1920;
export const fNorm = loadFont("normal", { weights: ["900"], subsets: ["cyrillic", "latin"] });
export const fIt = loadFont("italic", { weights: ["900"], subsets: ["cyrillic", "latin"] });

const EIO = Easing.inOut(Easing.cubic);
const ei = (t: number, a: number, b: number, from = 0, to = 1) => interpolate(t, [a, b], [from, to], { easing: EIO, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
const lerp3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const tg = (text: string, st: TagStyle, frame: number, blink = false, scale = 1): TagSpec => ({ text, st, frame, blink, scale });
const RED = (f: number) => tg("$0.99", "red", f, true);
const CYAN = (f: number) => tg("ВЛАДЕЛЕЦ: САМ СЕБЕ", "cyan", f, false, 0.6);
const SOLD = (f: number) => tg("ПРОДАНО!", "red", f, true, 1.05);
const Hero = (p: Omit<R6P, "hero">) => <R6 hero {...p} />;

const Cam = ({ f, d, a, b, la, lb, fov = 42, shake = 0 }: { f: number; d: number; a: V3; b: V3; la: V3; lb: V3; fov?: number; shake?: number }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const k = ei(f, 0, d);
  const p = lerp3(a, b, k);
  const l = lerp3(la, lb, k);
  const sx = shake * (Math.sin(f * 2.3) + Math.sin(f * 5.1) * 0.5);
  const sy = shake * (Math.cos(f * 1.9) + Math.sin(f * 4.3) * 0.5);
  cam.fov = fov;
  cam.near = 0.1;
  cam.far = 1500;
  cam.updateProjectionMatrix();
  cam.position.set(p[0] + sx, p[1] + sy, p[2]);
  cam.lookAt(l[0] + sx * 0.5, l[1] + sy * 0.5, l[2]);
  return null;
};

const fmt = (v: number) => "$" + Math.round(v).toLocaleString("en-US");

/* ── 16 планов (кадры по ТЗ) ── */
type Shot = { from: number; to: number; r: (f: number, d: number) => React.ReactNode };
const NPCS: { x: number; z: number; dir: number; tint: string; sp: number; tone: string; hair: string; hs: "short" | "long" | "cap"; pat: "knit" | "dots" | "stripes" }[] = [
  { x: -8, z: -4, dir: 1, tint: "#e2504a", sp: 0.06, tone: "#f3cfa9", hair: "#6b3d1f", hs: "short", pat: "knit" },
  { x: 8, z: -6.5, dir: -1, tint: "#3f8fe0", sp: 0.07, tone: "#8d5a3b", hair: "#1c1612", hs: "cap", pat: "stripes" },
  { x: -3, z: -11, dir: 1, tint: "#4dbb6b", sp: 0.05, tone: "#ffd9b8", hair: "#e9c35a", hs: "long", pat: "dots" },
  { x: 10, z: 1.5, dir: -1, tint: "#f2b632", sp: 0.08, tone: "#c58c5c", hair: "#3a2416", hs: "short", pat: "knit" },
  { x: -11, z: 0.5, dir: 1, tint: "#a463d6", sp: 0.07, tone: "#f6d2b6", hair: "#a33a1d", hs: "long", pat: "dots" },
];
const npcLook = (n: (typeof NPCS)[number]) => ({ tint: n.tint, tone: n.tone, hair: n.hair, hairStyle: n.hs, pattern: n.pat });

export const SHOTS: Shot[] = [
  {
    from: B[0], to: B[1], r: (f, d) => (
      <>
        <Lights kind="day" />
        <Street />
        <Cam f={f} d={d} a={[0, 4.6, 14]} b={[0, 4.3, 10.5]} la={[0, 3.6, -1]} lb={[0, 3.9, 0]} fov={46} />
        <Hero skin="broke" face="tired" pos={[0, 0, -1.6 + f * 0.022]} walk={f * 0.2} swing={0.45} head={[0.22, 0]} frame={f} tag={RED(f)} />
        {NPCS.map((n, i) => (
          <R6 key={i} skin="npc" face="npc" {...npcLook(n)} pos={[n.x + n.dir * n.sp * f, 0, n.z]} rot={(n.dir * Math.PI) / 2} walk={f * 0.22 + i} swing={0.6} frame={f + i * 9} tag={tg("$50,000", "green", f + i * 7, false, 0.7)} />
        ))}
      </>
    ),
  },
  {
    from: B[1], to: B[2], r: (f, d) => (
      <>
        <Lights kind="day" />
        <Street />
        <Cam f={f} d={d} a={[1.3, 6.0, 5.4]} b={[0.8, 5.9, 4.5]} la={[0, 5.55, 0]} lb={[0, 5.65, 0]} fov={40} />
        <Hero skin="broke" face={f >= 34 && f < 38 ? "blink" : "tired"} pos={[0, 0, 0]} head={[0.12, 0.08]} frame={f} tag={{ ...RED(f), blink: Math.sin(f * 1.7) * Math.sin(f * 0.53) > -0.25 }} />
        <Sparks f={f} p={[0, 6.75, 0]} />
        <pointLight position={[0, 6.9, 0.8]} color="#ff3a3a" intensity={Math.sin(f * 1.7) > 0 ? 6 : 1} distance={5} />
      </>
    ),
  },
  {
    from: B[2], to: B[3], r: (f, d) => (
      <>
        <Lights kind="day" />
        <Street />
        <Cam f={f} d={d} a={[0.2, 4.4, 14]} b={[0.1, 4.3, 12.2]} la={[0.1, 3.9, 0]} lb={[0.1, 4.0, 0]} fov={44} />
        <Hero skin="broke" face={f < 30 ? "tired" : "panic"} pos={[-1.6, 0, 0]} rot={0.7} head={[0.22, -0.2]} frame={f} tag={RED(f)} />
        <R6 skin="rich" face="npc_mock" pos={[1.8, 0, 0.3]} rot={-1.05} armR={[1.45 + Math.sin(f * 0.55) * 0.14, -0.1]} armL={[0, 0.05]} head={[-0.05, 0.15]} bill frame={f} tag={tg("$500,000", "gold", f, false, 0.85)} />
      </>
    ),
  },
  {
    from: B[3], to: B[4], r: (f, d) => (
      <>
        <Lights kind="alley" />
        <Alley />
        <Cam f={f} d={d} a={[2.4, 5.2, 5.4]} b={[1.6, 5.0, 4.0]} la={[0, 4.2, -2]} lb={[0, 4.3, -2]} fov={44} />
        <Hero skin="broke" face="panic" pos={[0, 0, -2]} rot={0.15 + Math.sin(f * 1.7) * 0.02} armL={[0.85, 0.22]} head={[0.42, 0.12]} phone="buy" frame={f} tag={RED(f)} />
      </>
    ),
  },
  {
    from: B[4], to: B[5], r: (f, d) => {
      const got = f >= 40;
      const k = ei(f, 22, 40);
      return (
        <>
          <Lights kind="dusk" />
          <Street lampOn={0.7} />
          <Cam f={f} d={d} a={[5.6, 3.4, 13]} b={[4.6, 3.0, 11.4]} la={[0.8, 2.3, 4]} lb={[0.6, 2.6, 4]} fov={44} />
          <Hero
            skin="broke"
            face="scheming"
            pos={[0, 0, 3.5]}
            rot={0.4}
            kneel={got ? 0.55 - ei(f, 40, 55) * 0.55 : 0.55}
            lean={got ? 0.35 - ei(f, 40, 55) * 0.35 : 0.35}
            armR={got ? [0.7 + ei(f, 40, 55) * 0.8, 0] : [0.35 + k * 0.4, 0]}
            head={got ? [0.25, 0.2] : [0.55, 0.1]}
            coin={got}
            frame={f}
            tag={RED(f)}
          />
          {!got && (
            <>
              <Coin p={[1.57, 0.05, 4.9]} />
              <Sparks f={f} p={[1.57, 0.2, 4.9]} c="#fff2a0" />
            </>
          )}
        </>
      );
    },
  },
  {
    from: B[5], to: B[6], r: (f, d) => {
      const tap = ei(f, 0, 8);
      const back = ei(f, 16, 30);
      const cp = lerp3(lerp3([-1.4, 2.4, 7.6], [0.05, 3.7, 5.66], tap), [-0.9, 2.6, 7.2], back);
      const glow = f >= 8 && f < 26 ? 1 - (f - 8) / 18 : 0;
      const sh = f >= 8 && f < 30 ? (1 - (f - 8) / 22) * 0.04 : 0;
      return (
        <>
          <Lights kind="dusk" />
          <Street lampOn={0.7} />
          <Cam f={f} d={d} a={[0, 4, 10]} b={[0, 4, 9.6]} la={[0, 3.9, 0]} lb={[0, 3.9, 0]} fov={40} shake={sh} />
          <group position={[0.05, 4.1, 5.5]} rotation={[-0.05, -0.12, 0.04]} scale={2.25}>
            <PhoneMesh mode="buy" />
            <mesh position={[0, -0.18, 0.05]}>
              <planeGeometry args={[0.44, 0.22]} />
              <meshBasicMaterial color="#7dffb0" transparent opacity={glow} toneMapped={false} />
            </mesh>
          </group>
          <group position={cp}>
            <Coin p={[0, 0, 0]} rot={[Math.PI / 2, 0, 0]} s={1.6} />
            <mesh position={[0.15, -0.55, -0.35]} castShadow>
              <boxGeometry args={[1.3, 1.3, 0.9]} />
              <meshStandardMaterial color="#f1c9a5" roughness={0.6} />
            </mesh>
          </group>
        </>
      );
    },
  },
  {
    from: B[6], to: B[7], r: (f, d) => {
      const on = f >= 5;
      return (
        <>
          <Lights kind="alley" flash={Math.max(0, 1 - f / 8)} />
          <Alley neon="#00F0FF" />
          <Cam f={f} d={d} a={[0, 4.4, 12.5]} b={[0, 4.5, 9.5]} la={[0, 4.0, -1]} lb={[0, 4.3, -1]} fov={44} />
          <pointLight position={[0, 5.5, 4]} color="#bfe9ff" intensity={16} distance={12} />
          <Hero
            skin={on ? "hustle" : "broke"}
            face={on ? "smug" : "shocked"}
            pos={[0, 0, -1]}
            armL={f < 22 ? [0.4, 0.95] : [0.85, 0.15]}
            armR={f < 22 ? [0.4, 0.95] : [0.1, 0.1]}
            phone={f < 22 ? "dark" : "market"}
            head={f < 22 ? [-0.15, 0] : [0.2, 0]}
            frame={f}
            tag={on ? { ...CYAN(f), scale: 0.6 * ei(f, 5, 12, 0.3, 1) } : RED(f)}
          />
          <Burst f={f} c="#00F0FF" center={[0, 3.2, -1]} />
          <pointLight position={[0, 3, 1]} color="#00F0FF" intensity={Math.max(0, 1 - f / 20) * 60} distance={14} />
        </>
      );
    },
  },
  {
    from: B[7], to: B[8], r: (f, d) => (
      <>
        <Lights kind="bank" />
        <Bank />
        <Cam f={f} d={d} a={[0, 4.6, 12]} b={[0, 4.4, 9.2]} la={[0, 3.8, -3]} lb={[0, 3.9, -2]} fov={46} />
        <Hero skin="hustle" face="smug" pos={[0, 0, -5.5 + f * 0.05]} walk={f * 0.2} swing={0.4} armL={[0.95, 0.1]} phone="market" head={[0.05, 0]} frame={f} tag={CYAN(f)} />
        <FlyingBills f={f} center={[0, 0, -3]} />
      </>
    ),
  },
  {
    from: B[8], to: B[9], r: (f, d) =>
      f < Math.round(d / 2) ? (
        <>
          <Lights kind="day" />
          <Tower sold={f < 6 ? 0 : interpolate(f, [6, 10, 14], [2.2, 0.9, 1], { extrapolateRight: "clamp" })} />
          <Cam f={f} d={Math.round(d / 2)} a={[0, 3, 23]} b={[0, 2.8, 21]} la={[0, 9.5, -14]} lb={[0, 10.5, -14]} fov={58} />
          <Hero skin="hustle" face="smug" pos={[0, 0, 2]} rot={Math.PI} armR={[2.7, 0]} head={[-0.4, 0]} frame={f} tag={CYAN(f)} />
        </>
      ) : (
        <>
          <Lights kind="dusk" />
          <Street lampOn={0.7} />
          <Cam f={f - Math.round(d / 2)} d={d - Math.round(d / 2)} a={[5.5, 3.8, 19]} b={[4.5, 3.4, 16.5]} la={[0.8, 2.6, 2.5]} lb={[0.8, 2.8, 2.5]} fov={44} shake={0.03} />
          <Car p={[-2.5 + (f - Math.round(d / 2)) * 0.03, 0, 2.6]} c="#d61a2a" sport />
          <Hero skin="hustle" face="smug" pos={[3.6, 0, 1.4]} rot={-0.75} armR={[0.3, 0.45]} armL={[0.9, 0.1]} phone="market" frame={f} tag={CYAN(f)} />
        </>
      ),
  },
  {
    from: B[9], to: B[10], r: (f, d) => {
      const on = f >= 5;
      return (
        <>
          <Lights kind="sunset" flash={Math.max(0, 1 - f / 9)} />
          <Penthouse />
          <Cam f={f} d={d} a={[0, 4.9, 9.2]} b={[0, 5.2, 7.2]} la={[0, 4.6, 0]} lb={[0, 5.0, 0]} fov={44} />
          <Hero
            skin={on ? "boss" : "hustle"}
            face={on ? "rich_eyes" : "shocked"}
            pos={[0, 0, 0]}
            armL={f < 25 ? [0.35, 1.0] : [0.2, 0.25]}
            armR={f < 25 ? [0.35, 1.0] : [0.2, 0.25]}
            crownY={on ? ei(f, 5, 28, 3.5, 0) : 0}
            frame={f}
            tag={on ? tg("$1,000,000", "gold", f, false, 0.95) : CYAN(f)}
          />
          <Burst f={f} c="#FFC93C" n={90} />
          <pointLight position={[0, 4, 2]} color="#ffc93c" intensity={Math.max(0, 1 - f / 22) * 70} distance={14} />
        </>
      );
    },
  },
  {
    from: B[10], to: B[11], r: (f, d) => {
      const k = ei(f, 4, d - 14);
      const v = 1e6 + (999999999 - 1e6) * Math.pow(k, 2.2);
      const a = -0.75 + ei(f, 0, d) * 1.2;
      return (
        <>
          <Lights kind="sunset" />
          <Penthouse />
          <Cam f={f} d={d} a={[Math.sin(a) * 9.5, 5.4, Math.cos(a) * 9.5]} b={[Math.sin(a) * 9.5, 5.4, Math.cos(a) * 9.5]} la={[0, 5.4, 0]} lb={[0, 5.6, 0]} fov={46} />
          <Hero skin="boss" face="smug" pos={[0, 0, 0]} armL={[0.25, 0.55]} armR={[0.25, 0.55]} head={[-0.08, 0]} frame={f + 75} tag={tg(f >= d - 14 ? "$999,999,999" : fmt(Math.floor(v / 1e4) * 1e4 + (f % 10) * 1111), "gold", f, false, 1.05)} />
        </>
      );
    },
  },
  {
    from: B[11], to: B[12], r: (f, d) => (
      <>
        <Lights kind="dusk" />
        <Street lampOn={0.7} />
        <Cam f={f} d={d} a={[0.6, 4.6, 15]} b={[0.4, 4.3, 12.5]} la={[0, 3.0, 0]} lb={[0, 3.2, 0]} fov={44} />
        <R6 skin="rich" face="npc_sad" pos={[0, 0, 0]} rot={0.15} kneel={ei(f, 8, 22)} head={[-0.42 * ei(f, 14, 30), 0]} armR={[ei(f, 26, 40) * 2.3, 0.1]} frame={f} tag={tg("$500,000", "grey", f, false, 0.85)} />
        {[
          [-4.5, -3, 0.5],
          [4.2, -4, -0.6],
          [-6.5, 1, 0.9],
        ].map(([x, z, r], i) => (
          <R6 key={i} skin="npc" face="npc_sad" {...npcLook(NPCS[i])} pos={[x, 0, z]} rot={r} head={[-0.45, 0]} frame={f + i * 13} tag={tg("$50,000", "green", f, false, 0.65)} />
        ))}
        <pointLight position={[0, 14, 2]} color="#ffcf4a" intensity={40} distance={30} />
      </>
    ),
  },
  {
    from: B[12], to: B[13], r: (f, d) => {
      const bolt = f < 6 ? 1 - f / 6 : f >= 40 && f < 46 ? 1 - (f - 40) / 6 : 0;
      const glitch = f < 12 && Math.floor(f / 2) % 2 === 0;
      return (
        <>
          <Lights kind="night" flash={bolt * 0.35} />
          <NightRoom bolt={bolt} />
          <Cam f={f} d={d} a={[2.4, 5.7, 10.8]} b={[1.5, 5.6, 9]} la={[0, 5.0, 0]} lb={[0, 5.1, 0]} fov={44} shake={bolt * 0.05} />
          <Hero skin="boss" face={f < 12 ? "smug" : "panic"} pos={[0, 0, 0]} head={f < 12 ? [0, 0] : [-0.1, 0.25 * Math.sin(f * 0.3)]} frame={f} tag={glitch ? tg("$999,999,999", "gold", f, false, 1.05) : SOLD(f)} />
          <pointLight position={[0, 6, 4]} color="#7f9bff" intensity={10} distance={14} />
        </>
      );
    },
  },
  {
    from: B[13], to: B[14], r: (f, d) => {
      const knock = [0, 9, 18].reduce((s, t) => s + (f >= t ? Math.max(0, 1 - (f - t) / 5) : 0), 0);
      const cz = interpolate(f, [28, 56], [-3.6, 0.3], { easing: Easing.out(Easing.cubic), extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      const label = tagTex("$1,000,000,000", "gold").tex;
      return (
        <>
          <Lights kind="night" />
          <DoorHall knock={knock} leak={ei(f, 22, 50)} />
          <Cam f={f} d={d} a={[2.0, 1.9, 7.4]} b={[1.4, 1.5, 6.2]} la={[0, 1.8, -2]} lb={[0, 1.4, -1.5]} fov={44} shake={knock * 0.04} />
          <Briefcase p={[0, 0, cz]} label={label} />
          {f >= 50 && (
            <group position={[0, 0, cz]}>
              <Tag t={tg("$1,000,000,000", "red", f, true, 0.3)} y={1.0} />
            </group>
          )}
        </>
      );
    },
  },
  {
    from: B[14], to: B[15], r: (f, d) => (
      <>
        <Lights kind="void" />
        <Cam f={f} d={d} a={[0, 4.85, 4.4]} b={[0, 4.83, 3.7]} la={[0.6, 4.85, -1]} lb={[0.6, 4.8, -1]} fov={40} shake={0.008} />
        <Hero skin="boss" face="shocked" pos={[0, 0, 0]} frame={f} crownY={0} tag={SOLD(f)} />
        <Shadow p={[2.3, 0, -5.5]} eyes={ei(f, 22, 44)} />
        <pointLight position={[0, 7, 3.2]} color="#9fb4ff" intensity={9} distance={9} />
      </>
    ),
  },
];

/* ── Пословные субтитры: 1 слово, y=1240, горизонтальный motion blur 2 кадра ── */
type Wd = { word: string; start: number; end: number };
const WL = WORDS as Wd[];
const QSTART = WL.length - 4; // «А сколько стоишь ты?» собирается на финальной карточке
const COLORS = ["#FFFFFF", "#7CFF6B", "#FF7AD9", "#FFE14D", "#5CE1FF"];
const clean = (w: string) => w.replace(/[.,!?…:;«»"—-]/g, "").toUpperCase();

const Subs = ({ frame }: { frame: number }) => {
  let i = -1;
  for (let j = 0; j < WL.length; j++) if (Math.round(WL[j].start * 30) <= frame) i = j;
  if (i < 0 || i >= QSTART) return null;
  const w = WL[i];
  const next = WL[i + 1];
  const endF = next ? Math.round(next.start * 30) : Math.round(w.end * 30) + 10;
  if (frame >= endF && frame > Math.round(w.end * 30) + 8) return null;
  const age = frame - Math.round(w.start * 30);
  const dir = i % 2 ? -1 : 1;
  const blur = age === 0 ? "url(#mb22)" : age === 1 ? "url(#mb11)" : "none";
  const x = interpolate(age, [0, 2], [dir * 35, 0], { extrapolateRight: "clamp" });
  const sc = interpolate(age, [0, 2, 4, 6], [0.85, 1.08, 0.98, 1], { extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 1240 - 60, height: 120, display: "flex", justifyContent: "center", alignItems: "center" }}>
      <div
        style={{
          fontFamily: fNorm.fontFamily,
          fontWeight: 900,
          fontSize: 88,
          letterSpacing: 1,
          color: COLORS[i % 5],
          WebkitTextStroke: "14px #000",
          paintOrder: "stroke fill",
          textShadow: `0 8px 0 rgba(0,0,0,.9), 0 0 26px ${COLORS[i % 5]}88`,
          transform: `translateX(${x}px) scale(${sc})`,
          filter: blur,
          whiteSpace: "nowrap",
        }}
      >
        {clean(w.word)}
      </div>
    </div>
  );
};

/* звуки текстом в кадре (поп-ап) + пузырь-мысль с шаурмой */
const Shawarma = () => (
  <svg width={300} height={250} viewBox="0 0 300 250">
    <ellipse cx={150} cy={110} rx={135} ry={95} fill="#fff" stroke="#000" strokeWidth={10} />
    <circle cx={60} cy={225} r={14} fill="#fff" stroke="#000" strokeWidth={7} />
    <circle cx={95} cy={200} r={20} fill="#fff" stroke="#000" strokeWidth={8} />
    <g transform="rotate(-25 150 110)">
      <rect x={95} y={70} width={110} height={70} rx={30} fill="#e9cf9a" stroke="#000" strokeWidth={8} />
      <rect x={180} y={64} width={40} height={82} rx={18} fill="#8a4a22" stroke="#000" strokeWidth={8} />
      <circle cx={205} cy={80} r={10} fill="#4fae3a" />
      <circle cx={210} cy={122} r={9} fill="#e24a3a" />
      <path d="M110 92 L170 92 M110 118 L165 118" stroke="#c9a46a" strokeWidth={6} />
    </g>
  </svg>
);
const FxLayer = ({ frame }: { frame: number }) => (
  <>
    {FX.map(([li, f0, text, color, x, y, rot], k) => {
      const g = B[li] + f0;
      const a = frame - g;
      if (a < 0 || a > 20) return null;
      const sc = interpolate(a, [0, 3, 6], [0.3, 1.25, 1], { extrapolateRight: "clamp" });
      const op = interpolate(a, [14, 20], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      return (
        <div key={k} style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${sc})`, opacity: op, fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: text.length > 6 ? 104 : 150, color, WebkitTextStroke: "16px #000", paintOrder: "stroke fill", textShadow: `0 10px 0 #000, 0 0 40px ${color}`, whiteSpace: "nowrap" }}>
          {text}
        </div>
      );
    })}
    {BUBBLES.map(([li, f0, f1], k) => {
      const a = frame - (B[li] + f0);
      if (a < 0 || frame >= Math.min(B[li] + f1, B[li + 1])) return null;
      const sc = interpolate(a, [0, 4, 7], [0.2, 1.1, 1], { extrapolateRight: "clamp" });
      return (
        <div key={k} style={{ position: "absolute", left: 560, top: 230, transform: `scale(${sc * 1.35}) rotate(${Math.sin(frame * 0.2) * 3}deg)`, transformOrigin: "20% 100%" }}>
          <Shawarma />
        </div>
      );
    })}
  </>
);

const FinalCard = ({ f }: { f: number }) => {
  const g = f < 8 ? (Math.floor(f / 2) % 2 ? 14 : -10) : 0;
  const sc = interpolate(f, [0, 5, 9], [1.8, 0.92, 1], { extrapolateRight: "clamp" });
  const frame = f + CARD;
  const shown = WL.slice(QSTART).filter((w) => Math.round(w.start * 30) <= frame);
  return (
    <AbsoluteFill style={{ background: "#000", alignItems: "center" }}>
      <div style={{ position: "absolute", top: 640, transform: `translateX(${g}px) rotate(-6deg) scale(${sc})`, fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: 170, color: "#ff1a2a", border: "14px solid #ff1a2a", borderRadius: 30, padding: "4px 40px", textShadow: `${-g * 0.6}px 0 #00e5ff, 0 0 40px rgba(255,20,40,.7)`, boxShadow: "0 0 50px rgba(255,20,40,.5)" }}>
        ПРОДАНО
      </div>
      <div style={{ position: "absolute", top: 1000, left: 60, right: 60, textAlign: "center", fontFamily: fIt.fontFamily, fontStyle: "italic", fontWeight: 900, fontSize: 104, lineHeight: 1.12, color: "#ff2b3a", WebkitTextStroke: "10px #000", paintOrder: "stroke fill", textShadow: "0 0 30px rgba(255,30,50,.6)" }}>
        {shown.map((w) => clean(w.word)).join(" ")}
        {shown.length === 4 ? "?" : ""}
      </div>
      <div style={{ position: "absolute", top: 1560, left: 0, right: 0, textAlign: "center", opacity: interpolate(frame, [RBX_FRAMES - 30, RBX_FRAMES - 24], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }), transform: `scale(${interpolate(frame, [RBX_FRAMES - 30, RBX_FRAMES - 24, RBX_FRAMES - 20], [0.7, 1.08, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })})` }}>
        <div style={{ fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: 96, color: "#FFE14D", WebkitTextStroke: "12px #000", paintOrder: "stroke fill" }}>ПОДПИШИСЬ</div>
        <div style={{ fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: 44, color: "#fff", WebkitTextStroke: "8px #000", paintOrder: "stroke fill" }}>ЕЩЁ ИСТОРИИ — НА КАНАЛЕ</div>
      </div>
    </AbsoluteFill>
  );
};

export const RobloxPrice = () => {
  const frame = useCurrentFrame();
  const [handle] = useState(() => delayRender("fonts"));
  const [ready, setReady] = useState(false);
  useEffect(() => {
    Promise.all([fNorm.waitUntilDone(), fIt.waitUntilDone(), document.fonts.load(`900 120px ${fNorm.fontFamily}`)]).then(() => {
      setReady(true);
      continueRender(handle);
    });
  }, [handle]);
  const si = SHOTS.findIndex((s) => frame >= s.from && frame < s.to);
  const shot = si >= 0 ? SHOTS[si] : undefined;
  const local = shot ? frame - shot.from : 0;
  const zoom = shot ? 1 + 0.07 * (local / (shot.to - shot.from)) : 1;
  const flash = frame >= B[6] && frame < B[6] + 12 ? 1 - (frame - B[6]) / 12 : frame >= B[9] && frame < B[9] + 12 ? 1 - (frame - B[9]) / 12 : 0;
  const flashC = frame >= B[9] ? "#fff3c4" : "#d8fdff";
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <svg width={0} height={0} style={{ position: "absolute" }}>
        <filter id="mb22" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="22 0" />
        </filter>
        <filter id="mb11" x="-30%" y="-30%" width="160%" height="160%">
          <feGaussianBlur stdDeviation="11 0" />
        </filter>
      </svg>
      {ready && shot && (
        <AbsoluteFill style={{ transform: `scale(${zoom})` }}>
          <ThreeCanvas width={W} height={H} shadows dpr={1} gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.18, preserveDrawingBuffer: true }}>
            {SCENES[si](local, shot.to - shot.from)}
          </ThreeCanvas>
        </AbsoluteFill>
      )}
      {!shot && <FinalCard f={frame - CARD} />}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 65%, rgba(0,0,0,.18) 100%)", pointerEvents: "none" }} />
      {flash > 0 && <AbsoluteFill style={{ background: flashC, opacity: flash }} />}
      <FxLayer frame={frame} />
      <Subs frame={frame} />
      <Audio src={staticFile("audio_mix.wav")} />
    </AbsoluteFill>
  );
};
