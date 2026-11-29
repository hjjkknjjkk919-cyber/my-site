import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
const [, , outDir, ...ids] = process.argv;
const serveUrl = await bundle({ entryPoint: "src/index.ts" });
const b = process.env.CHROME_BIN;
for (const id of ids) {
  const composition = await selectComposition({ serveUrl, id, browserExecutable: b });
  await renderStill({ composition, serveUrl, output: `${outDir}/${id}.png`, imageFormat: "png", browserExecutable: b });
  console.log("ok", id);
}
