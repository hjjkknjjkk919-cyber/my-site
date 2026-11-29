// Отдельная точка входа серии «Асфальт» (без остальных композиций и их Google-шрифтов).
import React from "react";
import { Composition, registerRoot } from "remotion";
import { Street1, ST1_FRAMES } from "./Street1";

const StreetRoot = () => React.createElement(Composition, { id: "Street1", component: Street1, width: 1080, height: 1920, fps: 30, durationInFrames: ST1_FRAMES });
registerRoot(StreetRoot);
