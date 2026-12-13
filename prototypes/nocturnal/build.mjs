// Сборка: App.jsx → index.html (прототип), brand.jsx → brand.out.html (обложка/ава/баннер)
import { build } from "esbuild";
import fs from "fs";
for (const [entry, shell, out] of [["App.jsx", "shell.html", "index.html"], ["brand.jsx", "brand.html", "brand.out.html"]]) {
  const r = await build({ entryPoints: [entry], bundle: true, minify: true, write: false, format: "iife",
    jsx: "automatic", define: { "process.env.NODE_ENV": '"production"' } });
  const js = r.outputFiles[0].text.replace(/<\/script/gi, "<\\/script");
  fs.writeFileSync(out, fs.readFileSync(shell, "utf8").replace("/*BUNDLE*/", () => js));
  console.log(out, (fs.statSync(out).size / 1024).toFixed(0) + "KB");
}
