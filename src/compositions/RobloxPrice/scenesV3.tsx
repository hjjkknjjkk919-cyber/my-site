import type React from "react";
/* ВРЕМЕННАЯ заглушка: сцены v3 собираются отдельным шагом (16 сцен под src/data/v3_lines.json). */
export const SCENES_V3: ((f: number, d: number) => React.ReactNode)[] = Array.from({ length: 16 }, () => () => null);
export const FX_V3: [number, number, string, string, number, number, number][] = [];
export const POPUPS_V3: [number, number, number, string, string][] = [];
