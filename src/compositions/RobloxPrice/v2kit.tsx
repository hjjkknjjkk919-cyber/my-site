import React from "react";
import { Easing, interpolate } from "remotion";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import type { TagSpec, V3 } from "./R6";
import type { TagStyle } from "./tex";

/* ══ Каркас v2: камера с безопасным кадрированием, склейки по словам, ценники 0.75 ══
   Персонаж R6 ≈ 6.5 ед. + ценник ≈ 7.6 ед. Кадр 9:16, FOV 42° → видимая высота = 0.768·D.
   При D = 24 персонаж с ценником ≈ 40% высоты экрана; полуширина кадра 5.2 ед., с полями 140 px — 3.8 ед. */
export const EIO = Easing.inOut(Easing.cubic);
export const ei = (t: number, a: number, b: number, from = 0, to = 1) => interpolate(t, [a, b], [from, to], { easing: EIO, extrapolateLeft: "clamp", extrapolateRight: "clamp" });
export const lerp3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
export const tg = (text: string, st: TagStyle, frame: number, blink = false, scale = 0.75): TagSpec => ({ text, st, frame, blink, scale });

export type CamP = { a: V3; b: V3; la: V3; lb: V3; fov?: number; roll?: number; shake?: number };
export const Cam = ({ f, d, a, b, la, lb, fov = 42, roll = 0, shake = 0 }: CamP & { f: number; d: number }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const k = ei(f, 0, Math.max(1, d));
  const p = lerp3(a, b, k);
  const l = lerp3(la, lb, k);
  // «ручная» камера (приём из stick-figure/zach-d-films): постоянный мягкий дрейф + тряска на ударах (window.__punch из композиции)
  const g = typeof window !== "undefined" ? ((window as unknown as { __punch?: number }).__punch ?? 0) : 0;
  const amp = shake + g * 0.18;
  const sx = amp * (Math.sin(f * 2.3) + Math.sin(f * 5.1) * 0.5) + Math.sin(f * 0.07 + 1.3) * 0.07 + Math.sin(f * 0.13) * 0.03;
  const sy = amp * (Math.cos(f * 1.9) + Math.sin(f * 4.3) * 0.5) + Math.sin(f * 0.09 + 0.4) * 0.05;
  cam.fov = fov;
  cam.near = 0.1;
  cam.far = 1500;
  cam.updateProjectionMatrix();
  cam.position.set(p[0] + sx, p[1] + sy, p[2]);
  cam.up.set(Math.sin(roll), Math.cos(roll), 0);
  cam.lookAt(l[0] + sx * 0.5, l[1] + sy * 0.5, l[2]);
  return null;
};

/* Безопасный кадр вокруг точки на земле T (где стоят персонажи), yaw — куда смотрит камера ОТ сцены (0 = камера на +Z).
   kind: front — на уровне груди; low — снизу-слева; high — сверху; side — сбоку; threeq — 3/4; wide — общий для группы (D·1.35).
   Все варианты держат D ≥ 20, чтобы персонаж с ценником был 35–45% высоты, без обрезанных лиц. Лёгкий наезд 6% за план. */
export type Kind = "front" | "low" | "high" | "side" | "threeq" | "wide";
export const safe = (kind: Kind, T: V3, yaw = 0, o: Partial<CamP> & { dist?: number } = {}): CamP => {
  const D = (o.dist ?? 24) * (kind === "wide" ? 1.35 : 1);
  const ang = yaw + (kind === "side" ? Math.PI / 2 : kind === "threeq" ? 0.6 : kind === "low" ? -0.45 : kind === "high" ? 0.35 : 0);
  const h = T[1] + (kind === "low" ? 2.4 : kind === "high" ? 16 : kind === "wide" ? 11 : 8.5);
  const look: V3 = [T[0], T[1] + (kind === "high" ? 2.2 : kind === "low" ? 4.4 : 3.1), T[2]];
  const at = (dd: number): V3 => [T[0] + Math.sin(ang) * dd, h, T[2] + Math.cos(ang) * dd];
  return { a: at(D), b: at(D * 0.94), la: look, lb: [look[0], look[1] + 0.15, look[2]], fov: 42, ...o };
};

/* номер плана внутри сцены по склейкам (локальные кадры реплики) */
export const beat = (f: number, d: number, cuts: number[]) => {
  let i = 0;
  for (let k = 0; k < cuts.length; k++) if (f >= cuts[k]) i = k;
  const end = i + 1 < cuts.length ? cuts[i + 1] : d;
  return { i, bf: f - cuts[i], bd: end - cuts[i] };
};

/* ── Камера «как в кино» на тротуаре (v3): стоит на дорожке для пешеходов, смотрит вдоль улицы под углом,
   едет вместе с персонажем от C0 (начало плана) к C1 (конец плана). Улица идёт вдоль X, тротуар z∈[-6,6], дорога z>6.
   Дистанция ~16 ед. при FOV 55° → персонаж с ценником ≈ 40–45% высоты. face — угол rot для персонажа «лицом в камеру». */
export type StreetKind = "lead" | "follow" | "threeq" | "high" | "low" | "establish" | "two";
const OFF: Record<StreetKind, V3> = {
  lead: [13, 10, 4.5], // спереди по ходу, камера отъезжает перед идущим
  follow: [-12, 11, 4.0], // сзади-сбоку, едет следом
  threeq: [10, 10, 9], // 3/4 спереди с края тротуара
  high: [7, 17, 7], // сверху
  low: [9, 2.6, 6.5], // снизу-сбоку
  establish: [20, 15, 6], // общий вдоль улицы
  two: [3, 10, 15], // двое лицом друг к другу (по X), камера сбоку с края тротуара
};
export const street = (kind: StreetKind, C0: V3, C1: V3 = C0, o: Partial<CamP> & { side?: 1 | -1 } = {}) => {
  const sx = o.side ?? 1; // 1 — камера со стороны +X, −1 — со стороны −X
  const v = OFF[kind];
  const off: V3 = [v[0] * sx, v[1], v[2]];
  const head = kind === "high" ? 2.2 : kind === "low" ? 4.4 : 3.0; // камера выше и смотрит на персонажа сверху вниз, как в Roblox
  const cam: CamP = {
    a: [C0[0] + off[0], C0[1] + off[1], C0[2] + off[2]],
    b: [C1[0] + off[0] * 0.94, C1[1] + off[1], C1[2] + off[2] * 0.94],
    la: [C0[0], C0[1] + head, C0[2]],
    lb: [C1[0], C1[1] + head + 0.1, C1[2]],
    fov: 55,
    ...o,
  };
  const face = Math.atan2(off[0], off[2]);
  return { cam, face };
};

/* ── Крупный план «как в роликах»: широкоугольник почти вплотную к лицу (лёгкое искажение перспективы).
   H — центр головы персонажа (y≈4.67 у стоящего), yaw — направление камеры от лица (0 = камера на +Z). */
export const closeUp = (H: V3, yaw = 0, o: Partial<CamP> & { dist?: number; up?: number } = {}): CamP => {
  const d = o.dist ?? 3.4;
  const up = o.up ?? 0.35;
  const at = (dd: number): V3 => [H[0] + Math.sin(yaw) * dd, H[1] + up, H[2] + Math.cos(yaw) * dd];
  return { a: at(d), b: at(d * 0.86), la: [H[0], H[1] + 0.15, H[2]], lb: [H[0], H[1] + 0.18, H[2]], fov: 72, ...o };
};
