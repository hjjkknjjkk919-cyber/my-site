// Сборка: App.jsx + React → один самодостаточный index.html
import { build } from "esbuild";
import fs from "fs";
const r = await build({ entryPoints: ["App.jsx"], bundle: true, minify: true, write: false, format: "iife",
  jsx: "automatic", define: { "process.env.NODE_ENV": '"production"' }, nodePaths: ["../../node_modules"] });
const js = r.outputFiles[0].text.replace(/<\/script/gi, "<\\/script");
fs.writeFileSync("index.html", fs.readFileSync("shell.html", "utf8").replace("/*BUNDLE*/", () => js));
console.log("ok", (fs.statSync("index.html").size / 1024).toFixed(0) + "KB");
