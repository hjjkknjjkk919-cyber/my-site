import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import fs from "fs";
const words = JSON.parse(fs.readFileSync("src/obshak/words.json"));
const ls = words.lines.map((l) => l.s), T = words.total;
const out = process.argv[2];
const frames = process.argv[3] ? process.argv[3].split(",").map(Number) : ls.map((s, i) => Math.round(((s + (ls[i + 1] ?? T)) / 2) * 30));
const serveUrl = await bundle({ entryPoint: "src/index.ts" });
const comp = await selectComposition({ serveUrl, id: "Obshak1", browserExecutable: process.env.CHROME_BIN });
for (const f of frames) {
  await renderStill({ composition: comp, serveUrl, frame: f, output: `${out}/f${String(f).padStart(4, "0")}.jpg`, imageFormat: "jpeg", jpegQuality: 80, chromiumOptions: { gl: "angle" }, browserExecutable: process.env.CHROME_BIN });
  console.log("ok", f);
}
