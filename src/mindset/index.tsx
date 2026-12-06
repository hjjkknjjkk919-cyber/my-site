import React from "react";
import { MindsetEp } from "./Mindset";
import { EP01 } from "./ep01";
import { EP06 } from "./ep06";
import { EP10 } from "./ep10";
export { MS_FRAMES } from "./Mindset";
export const Mindset01: React.FC = () => <MindsetEp ep={EP01} />;
export const Mindset06: React.FC = () => <MindsetEp ep={EP06} />;
export const Mindset10: React.FC = () => <MindsetEp ep={EP10} />;
