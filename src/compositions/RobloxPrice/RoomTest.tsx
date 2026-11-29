import React from "react";
import { AbsoluteFill } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { Cam } from "./v2kit";
import { BankHall, ShopInterior, Classroom, PenthouseLobby, MiniCity, SunsetLights, HALL_SEATS, CLASS_SEATS } from "./world5";
import { Crowd5 } from "./crowd5";
import { DioramaCSS } from "./Diorama";
import { R6 } from "./R6";
import type { V3 } from "./R6";

/* проверочные кадры локаций v3 (не входят в ролик) */
const ROOMS: { el: React.ReactNode; a: V3; l: V3; fov?: number }[] = [
  { el: <><SunsetLights interior /><BankHall /><Crowd5 f={20} preset="hall" seats={HALL_SEATS.map((s) => [s[0], s[1], s[2]] as [number, number, number])} /><R6 hero skin="boss" face="smug" pos={[0, 0, 2]} frame={20} /></>, a: [0, 9, 18], l: [0, 4, -6] },
  { el: <><SunsetLights /><ShopInterior /><R6 hero skin="broke" face="tired" pos={[0, 0, 0]} frame={20} /></>, a: [0, 7, 13], l: [0, 3, -4] },
  { el: <><SunsetLights /><Classroom /><Crowd5 f={20} preset="hall" seats={CLASS_SEATS.map((s) => [s[0], s[1], s[2]] as [number, number, number])} /></>, a: [0, 13, 16], l: [0, 2, -3] },
  { el: <><SunsetLights /><PenthouseLobby /><R6 hero skin="boss" face="rich_eyes" pos={[0, 0, 1]} frame={20} /></>, a: [0, 8, 22], l: [0, 3, 0] },
  { el: <><SunsetLights /><MiniCity f={20} /></>, a: [0, 34, 30], l: [0, 0, 0], fov: 40 },
];
export const RoomTest = ({ i }: { i: number }) => {
  const r = ROOMS[i];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <ThreeCanvas width={540} height={960} shadows dpr={1} gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.15, preserveDrawingBuffer: true }}>
        {r.el}
        <Cam f={0} d={1} a={r.a} b={r.a} la={r.l} lb={r.l} fov={r.fov ?? 55} />
      </ThreeCanvas>
      {i === 4 && <DioramaCSS blur={5} />}
    </AbsoluteFill>
  );
};
