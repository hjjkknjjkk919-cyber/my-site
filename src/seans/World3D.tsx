import React, { useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { random } from "remotion";

/**
 * «Сеанс в восемь» — 3D-мир (Three.js). Toon-материал в 3 тона, мягкие тени, практические источники
 * (лампы, костёр, телевизор), лёгкая дымка. Детали — процедурные canvas-текстуры: облезлые панельки,
 * ржавые гаражи, двери с облупленной краской, асфальт с трещинами и лужами, снег со следами.
 */
export type Loc = "foyer" | "porch" | "garages" | "city" | "kamorka" | "shop";
export type Light = "morning" | "day" | "dusk" | "night";
type V3 = [number, number, number];

// ── PRNG и кэш текстур ───────────────────────────────────────────
const prng = (seed: string) => {
  let h = 2166136261;
  for (let i = 0; i < seed.length; i++) h = Math.imul(h ^ seed.charCodeAt(i), 16777619);
  return () => {
    h += 0x6d2b79f5;
    let t = h;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
};
const TEX = new Map<string, THREE.CanvasTexture>();
const tex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D, r: () => number) => void, repeat?: [number, number]) => {
  const hit = TEX.get(key);
  if (hit) return hit;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  draw(cv.getContext("2d")!, prng(key));
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(...repeat);
  }
  TEX.set(key, t);
  return t;
};
const noise = (g: CanvasRenderingContext2D, r: () => number, w: number, h: number, n: number, dark = "0,0,0", light = "255,255,255", a = 0.08) => {
  for (let i = 0; i < n; i++) {
    g.fillStyle = `rgba(${r() < 0.5 ? dark : light},${r() * a})`;
    const s = 1 + r() * 3;
    g.fillRect(r() * w, r() * h, s, s);
  }
};
const streak = (g: CanvasRenderingContext2D, x: number, y: number, w: number, len: number, col: string, a: number) => {
  const gr = g.createLinearGradient(0, y, 0, y + len);
  gr.addColorStop(0, `rgba(${col},${a})`);
  gr.addColorStop(1, `rgba(${col},0)`);
  g.fillStyle = gr;
  g.fillRect(x, y, w, len);
};
const blob = (g: CanvasRenderingContext2D, r: () => number, x: number, y: number, rad: number, col: string) => {
  g.fillStyle = col;
  g.beginPath();
  for (let i = 0; i <= 12; i++) {
    const a = (i / 12) * Math.PI * 2, rr = rad * (0.6 + r() * 0.5);
    i === 0 ? g.moveTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr) : g.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr);
  }
  g.fill();
};

// ── Материалы ────────────────────────────────────────────────────
const GRAD = (() => {
  const d = new Uint8Array([70, 70, 70, 255, 160, 160, 160, 255, 255, 255, 255, 255]);
  const t = new THREE.DataTexture(d, 3, 1, THREE.RGBAFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
})();
const MC: Record<string, THREE.Material> = {};
const M = (c: string) => (MC[c] ??= new THREE.MeshToonMaterial({ color: c, gradientMap: GRAD }));
const MB = (c: string) => (MC["b" + c] ??= new THREE.MeshBasicMaterial({ color: c }));
const MT = (key: string, map: THREE.Texture, emissive?: THREE.Texture) =>
  (MC["t" + key] ??= new THREE.MeshToonMaterial({ map, gradientMap: GRAD, ...(emissive ? { emissiveMap: emissive, emissive: new THREE.Color("#ffffff"), emissiveIntensity: 0.9 } : {}) }));

const Box = ({ p, s, c, r, basic, mat, cs = true }: { p: V3; s: V3; c?: string; r?: V3; basic?: boolean; mat?: THREE.Material | THREE.Material[]; cs?: boolean }) => (
  <mesh position={p} rotation={r} material={mat ?? (basic ? MB(c!) : M(c!))} castShadow={cs} receiveShadow>
    <boxGeometry args={s} />
  </mesh>
);
const Cyl = ({ p, r, h, c, seg = 14, rot, basic, r2 }: { p: V3; r: number; h: number; c: string; seg?: number; rot?: V3; basic?: boolean; r2?: number }) => (
  <mesh position={p} rotation={rot} material={basic ? MB(c) : M(c)} castShadow receiveShadow>
    <cylinderGeometry args={[r2 ?? r, r, h, seg]} />
  </mesh>
);
const Plane = ({ p, s, c, r, mat, cs = false }: { p: V3; s: [number, number]; c?: string; r?: V3; mat?: THREE.Material; cs?: boolean }) => (
  <mesh position={p} rotation={r} material={mat ?? M(c!)} receiveShadow castShadow={cs}>
    <planeGeometry args={s} />
  </mesh>
);
const Glow = ({ p, r = 0.18, c = "#ffd98a" }: { p: V3; r?: number; c?: string }) => (
  <mesh position={p} material={MB(c)}>
    <sphereGeometry args={[r, 10, 8]} />
  </mesh>
);
const Lamp = ({ p, i = 6, c = "#ffc878", d = 10, shadow = false }: { p: V3; i?: number; c?: string; d?: number; shadow?: boolean }) => (
  <pointLight position={p} intensity={i} color={c} distance={d} decay={1.6} castShadow={shadow} shadow-mapSize-width={512} shadow-mapSize-height={512} shadow-bias={-0.002} shadow-normalBias={0.04} />
);

// ── Текстуры ─────────────────────────────────────────────────────

/** Витрина гастронома: тёплый свет, полки с банками, пирамида консервов, трёхлитровые банки, иней по углам. */
const shopWinTex = (key: string, w: number, h: number) =>
  tex(`sw${key}`, w, h, (g, r) => {
    const bg = g.createLinearGradient(0, 0, 0, h);
    bg.addColorStop(0, "#f0d08a"); bg.addColorStop(1, "#b98a4e");
    g.fillStyle = bg; g.fillRect(0, 0, w, h);
    const cols = ["#b0392c", "#d8c36a", "#4f7a52", "#c9cfd2", "#8a5a34", "#e0e0d0"];
    for (let sh = 0; sh < 3; sh++) {
      const y = h * (0.16 + sh * 0.2);
      g.fillStyle = "rgba(70,45,25,.85)"; g.fillRect(0, y + 22, w, 5);
      for (let x = 6; x < w - 14; x += 16 + r() * 6) { g.fillStyle = cols[Math.floor(r() * cols.length)]; g.fillRect(x, y + 22 - 14 - r() * 8, 11, 22); }
    }
    // пирамида консервов
    const cx = w * 0.3, base = h * 0.9;
    for (let row = 0; row < 6; row++) for (let k = 0; k <= 5 - row; k++) {
      const x = cx - (5 - row) * 11 + k * 22, y = base - row * 17;
      g.fillStyle = row % 2 ? "#c33a2e" : "#d9c470"; g.fillRect(x - 9, y - 15, 18, 15);
      g.fillStyle = "rgba(255,255,255,.35)"; g.fillRect(x - 9, y - 15, 18, 3);
    }
    // трёхлитровые банки с соком
    for (let k = 0; k < 3; k++) {
      const x = w * 0.68 + k * 30, y = base;
      g.fillStyle = ["#c8a040", "#9a3a2a", "#c8b070"][k]; g.fillRect(x - 11, y - 46, 22, 46);
      g.fillStyle = "rgba(255,255,255,.4)"; g.fillRect(x - 8, y - 42, 4, 36);
      g.fillStyle = "#8a8a80"; g.fillRect(x - 9, y - 52, 18, 6);
    }
    g.fillStyle = "rgba(60,35,20,.9)"; g.fillRect(0, h * 0.93, w, h * 0.07);
    // рама витрины
    g.strokeStyle = "#3a2a1e"; g.lineWidth = 9; g.strokeRect(0, 0, w, h);
    g.lineWidth = 6; g.beginPath(); g.moveTo(w / 2, 0); g.lineTo(w / 2, h); g.moveTo(0, h * 0.12); g.lineTo(w, h * 0.12); g.stroke();
    // иней по углам
    for (const [x, y] of [[0, 0], [w, 0], [0, h], [w, h]]) {
      const fr = g.createRadialGradient(x, y, 4, x, y, w * 0.32);
      fr.addColorStop(0, "rgba(235,242,245,.85)"); fr.addColorStop(1, "rgba(235,242,245,0)");
      g.fillStyle = fr; g.fillRect(0, 0, w, h);
    }
    noise(g, r, w, h, w * h / 25, "40,25,10", "255,250,230", 0.1);
  });
/** Что видно в открытую дверь: прилавок, весы, полки. */
const shopInTex = () =>
  tex("shopIn", 256, 420, (g, r) => {
    const bg = g.createLinearGradient(0, 0, 0, 420);
    bg.addColorStop(0, "#e6c27e"); bg.addColorStop(1, "#8a6238");
    g.fillStyle = bg; g.fillRect(0, 0, 256, 420);
    g.fillStyle = "rgba(70,45,25,.8)";
    for (let y = 60; y < 250; y += 60) g.fillRect(0, y, 256, 6);
    for (let y = 60; y < 250; y += 60) for (let x = 8; x < 250; x += 18) { g.fillStyle = ["#b0392c", "#d8c36a", "#4f7a52", "#e0e0d0"][Math.floor(r() * 4)]; g.fillRect(x, y - 22, 12, 22); }
    g.fillStyle = "#6a4a30"; g.fillRect(0, 300, 256, 120);
    g.fillStyle = "#c9cfd2"; g.fillRect(150, 270, 60, 30);
    g.fillStyle = "#2a2a28"; g.fillRect(170, 250, 20, 20);
    noise(g, r, 256, 420, 3000, "30,20,10", "255,240,210", 0.1);
  });
type Facade = { map: THREE.Texture; em: THREE.Texture };
const FAC = new Map<string, Facade>();
/** Фасад панельки: панели со швами, ремонтные заплаты, окна (рамы, шторы, свет, синий отсвет ТВ), подтёки, подъезды. */
const facade = (key: string, sections: number, floors: number, lit: number, tone: string): Facade => {
  const hit = FAC.get(key);
  if (hit) return hit;
  const CW = 56, CH = 72, cols = sections * 5, W = cols * CW, H = floors * CH;
  const lits: { x: number; y: number; w: number; h: number; c: string }[] = [];
  const map = tex(`fac${key}`, W, H, (g, r) => {
    g.fillStyle = tone;
    g.fillRect(0, 0, W, H);
    for (let fy = 0; fy < floors; fy++)
      for (let cx = 0; cx < cols; cx++) {
        const v = (r() - 0.5) * 26;
        g.fillStyle = `rgba(${v > 0 ? "255,250,240" : "40,35,30"},${Math.abs(v) / 120})`;
        g.fillRect(cx * CW, fy * CH, CW, CH);
        if (r() < 0.04) {
          g.fillStyle = "rgba(150,140,120,0.55)";
          g.fillRect(cx * CW + 2, fy * CH + 2, CW - 4, CH - 4);
        }
      }
    noise(g, r, W, H, W * H / 40, "30,28,25", "255,255,255", 0.12);
    g.strokeStyle = "rgba(55,50,45,0.85)";
    g.lineWidth = 2;
    for (let cx = 0; cx <= cols; cx++) { g.beginPath(); g.moveTo(cx * CW, 0); g.lineTo(cx * CW, H); g.stroke(); }
    for (let fy = 0; fy <= floors; fy++) { g.beginPath(); g.moveTo(0, fy * CH); g.lineTo(W, fy * CH); g.stroke(); }
    for (let fy = 0; fy < floors; fy++)
      for (let cx = 0; cx < cols; cx++) {
        const stair = cx % 5 === 2;
        const ground = fy === floors - 1;
        if (ground && stair) {
          // подъезд: дверь, козырёк-тень, табличка
          g.fillStyle = "#3a2c22";
          g.fillRect(cx * CW + 12, fy * CH + 22, CW - 24, CH - 22);
          g.fillStyle = "rgba(0,0,0,0.45)";
          g.fillRect(cx * CW + 4, fy * CH + 14, CW - 8, 10);
          g.fillStyle = "#3d5a8a";
          g.fillRect(cx * CW + 20, fy * CH + 6, 16, 8);
          continue;
        }
        const wx = cx * CW + (stair ? 18 : 10), wy = fy * CH + (stair ? 30 : 16), ww = stair ? CW - 36 : CW - 20, wh = stair ? CH - 34 : CH - 30;
        const on = r() < (stair ? lit * 0.4 : lit);
        const tv = on && r() < 0.18;
        const col = tv ? "#7fa6d6" : ["#f0c470", "#e8a85a", "#f3d79a", "#e09a50"][Math.floor(r() * 4)];
        g.fillStyle = r() < 0.5 ? "#d8d2c4" : "#6a4a32";
        g.fillRect(wx - 3, wy - 3, ww + 6, wh + 6);
        g.fillStyle = on ? col : ["#1b222b", "#232a31", "#2a2f33"][Math.floor(r() * 3)];
        g.fillRect(wx, wy, ww, wh);
        if (on) {
          lits.push({ x: wx, y: wy, w: ww, h: wh, c: col });
          if (r() < 0.6) {
            g.fillStyle = ["rgba(170,80,70,0.8)", "rgba(110,130,80,0.8)", "rgba(210,190,150,0.75)", "rgba(150,110,160,0.7)"][Math.floor(r() * 4)];
            g.fillRect(wx, wy, ww * (0.25 + r() * 0.3), wh);
            g.fillRect(wx + ww * (0.7 + r() * 0.1), wy, ww * 0.3, wh);
          }
        } else if (r() < 0.3) {
          g.fillStyle = "rgba(200,190,170,0.18)";
          g.fillRect(wx, wy, ww / 2, wh);
        }
        g.fillStyle = "#cfc8b8";
        g.fillRect(wx + ww / 2 - 1, wy, 2, wh);
        g.fillRect(wx, wy + wh * 0.32, ww, 2);
        if (r() < 0.25) streak(g, wx + ww * r(), wy + wh + 3, 4 + r() * 6, 30 + r() * 80, "50,40,30", 0.35);
      }
    // ржавые подтёки от водостоков и крыши
    for (let i = 0; i < sections * 2; i++) streak(g, r() * W, 0, 6 + r() * 14, H * (0.3 + r() * 0.6), "90,60,40", 0.25);
    // цоколь
    g.fillStyle = "rgba(40,36,32,0.6)";
    g.fillRect(0, H - 8, W, 8);
  });
  const em = tex(`fem${key}`, W, H, (g) => {
    g.fillStyle = "#000";
    g.fillRect(0, 0, W, H);
    lits.forEach((l) => {
      g.fillStyle = l.c;
      g.fillRect(l.x, l.y, l.w, l.h);
    });
  });
  const f = { map, em };
  FAC.set(key, f);
  return f;
};
const TAGS = ["КИНО", "ЗАВОДСКИЕ", "", "АЛИСА", "", "ЗАВОД", "Ч.Г.", "", "ДМБ-88", ""];
const garageTex = (key: string, color: string, num: number, tag: string) =>
  tex(`gar${key}`, 256, 220, (g, r) => {
    g.fillStyle = color;
    g.fillRect(0, 0, 256, 220);
    for (let x = 0; x < 256; x += 14) {
      g.fillStyle = "rgba(255,255,255,0.07)";
      g.fillRect(x, 0, 3, 220);
      g.fillStyle = "rgba(0,0,0,0.18)";
      g.fillRect(x + 10, 0, 3, 220);
    }
    noise(g, r, 256, 220, 2500, "40,25,15", "255,240,220", 0.12);
    // ржавчина: низ, края, пятна
    for (let i = 0; i < 9; i++) {
      const gr = g.createRadialGradient(r() * 256, 140 + r() * 80, 2, r() * 256, 170 + r() * 50, 30 + r() * 50);
      gr.addColorStop(0, "rgba(130,62,30,0.85)");
      gr.addColorStop(1, "rgba(130,62,30,0)");
      g.fillStyle = gr;
      g.fillRect(0, 0, 256, 220);
    }
    for (let i = 0; i < 7; i++) streak(g, r() * 256, r() * 60, 3 + r() * 5, 60 + r() * 120, "120,60,30", 0.55);
    for (let i = 0; i < 5; i++) blob(g, r, r() * 256, r() * 200, 6 + r() * 14, "rgba(150,120,95,0.8)");
    g.fillStyle = "rgba(0,0,0,0.55)";
    g.fillRect(126, 0, 4, 220);
    g.fillStyle = "#e6e0d0";
    g.font = "bold 34px sans-serif";
    g.fillText(String(num), 12, 40);
    if (tag) {
      g.save();
      g.translate(40 + r() * 60, 120 + r() * 50);
      g.rotate(-0.12 + r() * 0.2);
      g.font = "bold 40px sans-serif";
      g.shadowColor = "rgba(255,255,255,0.3)";
      g.shadowBlur = 6;
      g.fillStyle = ["#d8d2c0", "#b03a30", "#2a2a2a"][Math.floor(r() * 3)];
      g.fillText(tag, 0, 0);
      g.restore();
    }
    // ручка и проушины
    g.fillStyle = "#2a2622";
    g.fillRect(100, 108, 20, 6);
    g.fillRect(136, 108, 20, 6);
    streak(g, 0, 170, 256, 50, "30,25,20", 0.0);
    const dirt = g.createLinearGradient(0, 160, 0, 220);
    dirt.addColorStop(0, "rgba(40,32,24,0)");
    dirt.addColorStop(1, "rgba(40,32,24,0.7)");
    g.fillStyle = dirt;
    g.fillRect(0, 160, 256, 60);
  });
const woodDoorTex = (key: string, color: string, words: string[]) =>
  tex(`wd${key}`, 256, 460, (g, r) => {
    g.fillStyle = color;
    g.fillRect(0, 0, 256, 460);
    noise(g, r, 256, 460, 4000, "20,10,5", "255,230,200", 0.12);
    const panel = (x: number, y: number, w: number, h: number) => {
      g.fillStyle = "rgba(0,0,0,0.28)";
      g.fillRect(x, y, w, h);
      g.fillStyle = "rgba(255,230,200,0.12)";
      g.fillRect(x + 6, y + 6, w - 12, h - 12);
      g.strokeStyle = "rgba(0,0,0,0.5)";
      g.lineWidth = 3;
      g.strokeRect(x + 6, y + 6, w - 12, h - 12);
    };
    panel(28, 30, 200, 170);
    panel(28, 240, 200, 190);
    for (let i = 0; i < 14; i++) blob(g, r, r() * 256, r() * 460, 6 + r() * 18, "rgba(170,140,110,0.75)");
    g.strokeStyle = "rgba(230,215,190,0.35)";
    g.lineWidth = 1.5;
    for (let i = 0; i < 16; i++) {
      const x = r() * 256, y = r() * 460;
      g.beginPath();
      g.moveTo(x, y);
      g.lineTo(x + (r() - 0.5) * 60, y + (r() - 0.5) * 20);
      g.stroke();
    }
    g.font = "18px sans-serif";
    g.fillStyle = "rgba(240,225,200,0.5)";
    words.forEach((w, i) => g.fillText(w, 40 + r() * 100, 220 + i * 130 + r() * 30));
    const dirt = g.createLinearGradient(0, 380, 0, 460);
    dirt.addColorStop(0, "rgba(20,15,10,0)");
    dirt.addColorStop(1, "rgba(20,15,10,0.6)");
    g.fillStyle = dirt;
    g.fillRect(0, 380, 256, 80);
  });
const metalDoorTex = (key: string) =>
  tex(`md${key}`, 256, 460, (g, r) => {
    g.fillStyle = "#4e5a52";
    g.fillRect(0, 0, 256, 460);
    noise(g, r, 256, 460, 4000, "20,20,20", "220,230,220", 0.1);
    g.fillStyle = "#3d4741";
    g.fillRect(14, 14, 228, 432);
    g.fillStyle = "#56625a";
    g.fillRect(24, 24, 208, 412);
    g.fillStyle = "#2c3230";
    for (let y = 30; y < 440; y += 40) [20, 236].forEach((x) => g.fillRect(x - 3, y - 3, 6, 6));
    for (let i = 0; i < 8; i++) streak(g, r() * 256, r() * 100, 4 + r() * 6, 100 + r() * 200, "120,60,30", 0.5);
    for (let i = 0; i < 6; i++) blob(g, r, r() * 256, 300 + r() * 160, 10 + r() * 20, "rgba(125,60,28,0.7)");
  });
const plasterTex = (key: string, top: string, low: string, split: number) =>
  tex(`pl${key}`, 512, 512, (g, r) => {
    g.fillStyle = top;
    g.fillRect(0, 0, 512, 512);
    noise(g, r, 512, 512, 9000, "60,50,40", "255,255,250", 0.08);
    for (let i = 0; i < 10; i++) {
      const gr = g.createRadialGradient(r() * 512, r() * 200, 5, r() * 512, r() * 200, 40 + r() * 90);
      gr.addColorStop(0, "rgba(120,100,60,0.22)");
      gr.addColorStop(1, "rgba(120,100,60,0)");
      g.fillStyle = gr;
      g.fillRect(0, 0, 512, 512);
    }
    const sy = 512 * split;
    g.fillStyle = low;
    g.fillRect(0, sy, 512, 512 - sy);
    noise(g, r, 512, 512 - sy, 5000, "10,20,10", "255,255,255", 0.1);
    g.fillStyle = "rgba(180,170,140,0.9)";
    g.fillRect(0, sy - 4, 512, 6);
    for (let i = 0; i < 12; i++) blob(g, r, r() * 512, sy + r() * (512 - sy), 8 + r() * 26, "rgba(190,180,150,0.8)");
    for (let i = 0; i < 8; i++) {
      g.strokeStyle = "rgba(0,0,0,0.25)";
      g.lineWidth = 1;
      g.beginPath();
      let x = r() * 512, y = r() * sy;
      g.moveTo(x, y);
      for (let k = 0; k < 6; k++) { x += (r() - 0.5) * 30; y += r() * 20; g.lineTo(x, y); }
      g.stroke();
    }
  });
const asphaltTex = (key: string, wet = 1) =>
  tex(`as${key}`, 1024, 1024, (g, r) => {
    g.fillStyle = "#4a4945";
    g.fillRect(0, 0, 1024, 1024);
    noise(g, r, 1024, 1024, 60000, "20,20,20", "200,200,190", 0.18);
    for (let i = 0; i < 10; i++) {
      g.fillStyle = `rgba(${r() < 0.5 ? "90,88,82" : "55,54,50"},0.7)`;
      g.fillRect(r() * 1024, r() * 1024, 80 + r() * 200, 60 + r() * 160);
    }
    g.strokeStyle = "rgba(20,20,20,0.75)";
    for (let i = 0; i < 30; i++) {
      g.lineWidth = 1 + r() * 2;
      g.beginPath();
      let x = r() * 1024, y = r() * 1024;
      g.moveTo(x, y);
      for (let k = 0; k < 10; k++) { x += (r() - 0.5) * 60; y += (r() - 0.5) * 60; g.lineTo(x, y); }
      g.stroke();
    }
    for (let i = 0; i < 8 * wet; i++) {
      const x = r() * 1024, y = r() * 1024;
      blob(g, r, x, y, 40 + r() * 80, "rgba(60,72,84,0.85)");
      blob(g, r, x, y, 25 + r() * 50, "rgba(95,110,125,0.6)");
    }
    for (let i = 0; i < 6; i++) blob(g, r, r() * 1024, r() * 1024, 20 + r() * 30, "rgba(25,22,28,0.5)");
    for (let i = 0; i < 20; i++) blob(g, r, r() * 1024, r() * 1024, 4 + r() * 10, "rgba(140,120,90,0.4)");
  });
const snowTex = (key: string) =>
  tex(`sn${key}`, 1024, 1024, (g, r) => {
    g.fillStyle = "#d3d8db";
    g.fillRect(0, 0, 1024, 1024);
    noise(g, r, 1024, 1024, 40000, "120,130,140", "255,255,255", 0.15);
    for (let i = 0; i < 12; i++) {
      const gr = g.createRadialGradient(r() * 1024, r() * 1024, 10, r() * 1024, r() * 1024, 100 + r() * 200);
      gr.addColorStop(0, "rgba(150,160,175,0.25)");
      gr.addColorStop(1, "rgba(150,160,175,0)");
      g.fillStyle = gr;
      g.fillRect(0, 0, 1024, 1024);
    }
    // колея и цепочка следов
    g.strokeStyle = "rgba(120,128,138,0.6)";
    g.lineWidth = 16;
    g.beginPath(); g.moveTo(0, 860); g.bezierCurveTo(300, 820, 700, 900, 1024, 840); g.stroke();
    g.beginPath(); g.moveTo(0, 900); g.bezierCurveTo(300, 860, 700, 940, 1024, 880); g.stroke();
    for (let i = 0; i < 40; i++) {
      g.fillStyle = "rgba(110,118,130,0.7)";
      g.beginPath();
      g.ellipse(40 + i * 18, 720 - i * 6 + (i % 2) * 14, 5, 9, 0.4, 0, Math.PI * 2);
      g.fill();
    }
  });
const tilesTex = (key: string) =>
  tex(`ti${key}`, 1024, 1024, (g, r) => {
    const n = 16, s = 1024 / n;
    for (let y = 0; y < n; y++)
      for (let x = 0; x < n; x++) {
        const dark = (x + y) % 2 === 0;
        const v = (r() - 0.5) * 18;
        g.fillStyle = dark ? `rgb(${78 + v},${72 + v},${62 + v})` : `rgb(${168 + v},${158 + v},${138 + v})`;
        g.fillRect(x * s, y * s, s, s);
        if (r() < 0.06) {
          g.strokeStyle = "rgba(20,15,10,0.6)";
          g.lineWidth = 2;
          g.beginPath();
          g.moveTo(x * s + r() * s, y * s);
          g.lineTo(x * s + r() * s, y * s + s);
          g.stroke();
        }
        if (r() < 0.02) {
          g.fillStyle = "#3a3329";
          g.fillRect(x * s + 3, y * s + 3, s - 6, s - 6);
        }
      }
    g.strokeStyle = "rgba(30,25,20,0.5)";
    g.lineWidth = 2;
    for (let i = 0; i <= n; i++) { g.beginPath(); g.moveTo(i * s, 0); g.lineTo(i * s, 1024); g.stroke(); g.beginPath(); g.moveTo(0, i * s); g.lineTo(1024, i * s); g.stroke(); }
    noise(g, r, 1024, 1024, 30000, "30,25,20", "255,250,240", 0.12);
    for (let i = 0; i < 8; i++) blob(g, r, r() * 1024, r() * 1024, 30 + r() * 60, "rgba(60,50,40,0.18)");
  }, [2, 2]);
const textTex = (key: string, lines: string[], bg: string, fg: string, w = 256, h = 360, size = 46) =>
  tex(`tx${key}`, w, h, (g, r) => {
    g.fillStyle = bg;
    g.fillRect(0, 0, w, h);
    noise(g, r, w, h, w * h / 30, "0,0,0", "255,255,255", 0.12);
    g.fillStyle = fg;
    g.textAlign = "center";
    lines.forEach((l, i) => {
      g.font = `bold ${i === 0 ? size : size * 0.72}px sans-serif`;
      g.fillText(l, w / 2, size * 1.4 + i * size * 1.3);
    });
    g.strokeStyle = fg;
    g.lineWidth = 5;
    g.strokeRect(8, 8, w - 16, h - 16);
  });
const mosaicTex = () =>
  tex("mosaic", 512, 768, (g, r) => {
    const s = 8;
    for (let y = 0; y < 768; y += s)
      for (let x = 0; x < 512; x += s) {
        const v = (r() - 0.5) * 30;
        g.fillStyle = `rgb(${56 + v},${80 + v},${104 + v})`;
        g.fillRect(x, y, s - 1, s - 1);
      }
    const tile = (fn: (x: number, y: number) => string | null) => {
      for (let y = 0; y < 768; y += s)
        for (let x = 0; x < 512; x += s) {
          const c = fn(x, y);
          if (c) {
            const v = (r() - 0.5) * 30;
            const [rr, gg, bb] = c.split(",").map(Number);
            g.fillStyle = `rgb(${rr + v},${gg + v},${bb + v})`;
            g.fillRect(x, y, s - 1, s - 1);
          }
        }
    };
    tile((x, y) => (Math.hypot(x - 256, y - 220) < 120 ? "210,130,60" : null));
    tile((x, y) => { const d = Math.hypot(x - 256, y - 220), a = Math.atan2(y - 220, x - 256); return d > 130 && d < 190 && Math.sin(a * 12) > 0.3 ? "200,160,80" : null; });
    tile((x, y) => (y > 520 && y < 560 ? "170,60,50" : null));
    tile((x, y) => { const d = Math.hypot(x - 256, y - 640); return d < 80 && d > 50 ? "180,180,170" : null; });
    tile((x, y) => (Math.abs(x - 140) < 8 && y > 380 && y < 500 ? "200,170,90" : Math.abs(x - 372) < 8 && y > 380 && y < 500 ? "200,170,90" : null));
    g.fillStyle = "#e8dcc0";
    g.font = "bold 46px sans-serif";
    g.textAlign = "center";
    g.fillText("МИР · ТРУД", 256, 740);
  });
const honorTex = () =>
  tex("honor", 512, 360, (g, r) => {
    g.fillStyle = "#7a2a24";
    g.fillRect(0, 0, 512, 360);
    noise(g, r, 512, 360, 6000, "0,0,0", "255,220,200", 0.1);
    g.fillStyle = "#e3c88a";
    g.font = "bold 38px sans-serif";
    g.textAlign = "center";
    g.fillText("ДОСКА ПОЧЁТА", 256, 52);
    for (let i = 0; i < 8; i++) {
      const x = 40 + (i % 4) * 115, y = 80 + Math.floor(i / 4) * 140;
      g.fillStyle = "#d8d0bd";
      g.fillRect(x, y, 90, 115);
      g.fillStyle = `rgb(${90 + r() * 30},${85 + r() * 30},${80 + r() * 30})`;
      g.fillRect(x + 6, y + 6, 78, 90);
      g.fillStyle = "#4a4440";
      g.beginPath(); g.arc(x + 45, y + 42, 18, 0, Math.PI * 2); g.fill();
      g.fillRect(x + 22, y + 62, 46, 34);
      g.fillStyle = "#3a3a3a";
      g.fillRect(x + 10, y + 102, 70, 5);
    }
  });
const calendarTex = () =>
  tex("cal89", 256, 340, (g, r) => {
    g.fillStyle = "#e3dccb";
    g.fillRect(0, 0, 256, 340);
    noise(g, r, 256, 340, 3000, "80,60,40", "255,255,255", 0.1);
    g.fillStyle = "#a3342b";
    g.font = "bold 72px sans-serif";
    g.textAlign = "center";
    g.fillText("1989", 128, 82);
    g.fillStyle = "#3a3a3a";
    g.font = "bold 22px sans-serif";
    g.fillText("НОЯБРЬ", 128, 120);
    g.font = "16px sans-serif";
    for (let i = 0; i < 30; i++) {
      g.fillStyle = i % 7 >= 5 ? "#a3342b" : "#3a3a3a";
      g.fillText(String(i + 1), 34 + (i % 7) * 31, 160 + Math.floor(i / 7) * 34);
    }
    g.strokeStyle = "#a3342b";
    g.lineWidth = 3;
    g.strokeRect(34 + (24 % 7) * 31 - 14, 160 + Math.floor(24 / 7) * 34 - 20, 28, 28);
  });
const birchTex = () =>
  tex("birch", 64, 512, (g, r) => {
    g.fillStyle = "#d8d6cf";
    g.fillRect(0, 0, 64, 512);
    for (let i = 0; i < 60; i++) {
      g.fillStyle = "#2a2826";
      g.fillRect(r() * 40, r() * 512, 10 + r() * 30, 2 + r() * 5);
    }
  });
const fenceTex = () =>
  tex("fence", 512, 256, (g, r) => {
    g.fillStyle = "#8f8b82";
    g.fillRect(0, 0, 512, 256);
    g.strokeStyle = "rgba(60,58,52,0.7)";
    g.lineWidth = 4;
    for (let x = -256; x < 512; x += 32) {
      g.beginPath(); g.moveTo(x, 0); g.lineTo(x + 256, 256); g.stroke();
      g.beginPath(); g.moveTo(x + 256, 0); g.lineTo(x, 256); g.stroke();
    }
    noise(g, r, 512, 256, 8000, "30,30,30", "255,255,255", 0.15);
    for (let i = 0; i < 6; i++) streak(g, r() * 512, 0, 6 + r() * 10, 120 + r() * 120, "60,45,30", 0.4);
    g.font = "bold 58px sans-serif";
    g.fillStyle = "#b03a30";
    g.save(); g.translate(40, 150); g.rotate(-0.06); g.fillText("ЗАВОДСКИЕ", 0, 0); g.restore();
    g.fillStyle = "#e6e0d0";
    g.font = "bold 40px sans-serif";
    g.fillText("КИНО", 380, 220);
  });

// ── Объекты ──────────────────────────────────────────────────────
/** Сапог «Сапогов» */
const bootShape = (() => {
  const s = new THREE.Shape();
  s.moveTo(0, 0); s.lineTo(0.55, 0); s.quadraticCurveTo(0.68, 0.02, 0.66, 0.16); s.lineTo(0.28, 0.22); s.lineTo(0.26, 0.85); s.lineTo(0, 0.85); s.lineTo(0.02, 0.2); s.lineTo(0, 0);
  return s;
})();
const Boot = ({ p, scale = 1, drip = 1 }: { p: V3; scale?: number; drip?: number }) => (
  <group position={p} scale={scale}>
    <mesh material={MB("#9a2e26")}>
      <shapeGeometry args={[bootShape]} />
    </mesh>
    {[0.05, 0.2, 0.45, 0.6].map((x, i) => {
      const l = (0.12 + random(`dr${i}`) * 0.25) * drip;
      return (
        <mesh key={i} position={[x, -l / 2, 0.001]} material={MB("#9a2e26")}>
          <planeGeometry args={[0.025, l]} />
        </mesh>
      );
    })}
  </group>
);
const Clock = ({ p, hh, mm }: { p: V3; hh: number; mm: number }) => (
  <group position={p}>
    <mesh material={M("#d8d0bd")}><circleGeometry args={[0.42, 32]} /></mesh>
    <mesh position={[0, 0, -0.01]} material={M("#3b2b26")}><circleGeometry args={[0.47, 32]} /></mesh>
    {Array.from({ length: 12 }, (_, i) => (
      <mesh key={i} position={[Math.sin((i / 12) * Math.PI * 2) * 0.35, Math.cos((i / 12) * Math.PI * 2) * 0.35, 0.005]} material={MB("#3b2b26")}><circleGeometry args={[0.025, 8]} /></mesh>
    ))}
    <group rotation={[0, 0, -(((hh % 12) + mm / 60) / 12) * Math.PI * 2]}>
      <mesh position={[0, 0.1, 0.01]} material={MB("#2a1f1b")}><planeGeometry args={[0.05, 0.22]} /></mesh>
    </group>
    <group rotation={[0, 0, -(mm / 60) * Math.PI * 2]}>
      <mesh position={[0, 0.15, 0.015]} material={MB("#2a1f1b")}><planeGeometry args={[0.03, 0.32]} /></mesh>
    </group>
  </group>
);
const Rubin = ({ p, t, staticOn }: { p: V3; t: number; staticOn: number }) => {
  const n = Math.floor(t * 30);
  const scr = staticOn > 0 ? `hsl(205,12%,${36 + random(`st${Math.floor(n / 5)}`) * 5 * staticOn}%)` : "#1f2827";
  return (
    <group position={p}>
      <Box p={[0, 0.4, 0]} s={[1.7, 0.8, 0.65]} c="#5e402c" />
      <Box p={[0, 0.4, 0.33]} s={[1.6, 0.04, 0.01]} c="#3f2a1c" />
      <Box p={[-0.42, 0.4, 0.33]} s={[0.7, 0.6, 0.01]} c="#4f3524" />
      <Box p={[0.42, 0.4, 0.33]} s={[0.7, 0.6, 0.01]} c="#4f3524" />
      {/* пустое место видика + обрезанный кабель */}
      <Box p={[0.45, 0.805, 0.05]} s={[0.62, 0.01, 0.42]} c="#86664a" cs={false} />
      <mesh position={[0.2, 0.95, 0.1]} rotation={[0.3, 0, 1.2]} material={M("#151515")}>
        <torusGeometry args={[0.12, 0.012, 6, 16, Math.PI * 1.2]} />
      </mesh>
      <Box p={[-0.2, 1.2, 0]} s={[1.05, 0.82, 0.75]} c="#4a3a2e" />
      <Box p={[-0.2, 1.2, 0.38]} s={[1.0, 0.76, 0.01]} c="#2a211b" />
      <mesh position={[-0.28, 1.21, 0.39]} material={MB(scr)}><planeGeometry args={[0.72, 0.56]} /></mesh>
      <Cyl p={[0.2, 1.36, 0.39]} r={0.04} h={0.03} c="#bfae8e" rot={[Math.PI / 2, 0, 0]} />
      <Cyl p={[0.2, 1.2, 0.39]} r={0.04} h={0.03} c="#bfae8e" rot={[Math.PI / 2, 0, 0]} />
      <Cyl p={[-0.35, 1.85, 0]} r={0.012} h={0.7} c="#9a9a92" rot={[0, 0, 0.45]} />
      <Cyl p={[-0.05, 1.85, 0]} r={0.012} h={0.7} c="#9a9a92" rot={[0, 0, -0.45]} />
      {staticOn > 0 && <Lamp p={[-0.28, 1.2, 1.0]} i={2.0 * staticOn} c="#9fc3ff" d={5} />}
    </group>
  );
};
/** Свет не моргает: ровный тусклый (по просьбе — без мерцания). */
const lampOn = (..._a: unknown[]) => 1;

/** Панельный дом: фасад-текстура со светом окон, балконы (застеклённые/открытые, бельё), козырьки подъездов, антенны. */
const PanelHouse = ({ p, sections = 3, floors = 9, seed, lit = 0.35, rot = 0, detail = true, tone = "#a39e93" }: { p: V3; sections?: number; floors?: number; seed: string; lit?: number; rot?: number; detail?: boolean; tone?: string }) => {
  const W = sections * 5 * 1.3, H = floors * 2.8, D = 11;
  const f = facade(`${seed}_${sections}_${floors}_${lit}`, sections, floors, lit, tone);
  const mats = useMemo(() => {
    const side = M("#8f8a80");
    const front = MT(`face${seed}${sections}${floors}${lit}`, f.map, f.em);
    return [side, side, M("#5a5650"), side, front, side];
  }, [seed, sections, floors, lit, f]);
  const balc = useMemo(() => {
    const out: { x: number; y: number; glaz: boolean; laundry: boolean; c: string }[] = [];
    if (!detail) return out;
    const r = prng(`b${seed}`);
    for (let fl = 1; fl < floors; fl++)
      for (let sc = 0; sc < sections; sc++)
        for (const col of [0, 4]) {
          if (r() < 0.25) continue;
          out.push({ x: -W / 2 + (sc * 5 + col + 0.5) * 1.3, y: H - fl * 2.8 - 2.6, glaz: r() < 0.45, laundry: r() < 0.2, c: ["#7a8a8a", "#8a7a6a", "#6a7a6a", "#9a9488"][Math.floor(r() * 4)] });
        }
    return out;
  }, [seed, floors, sections, detail, W, H]);
  return (
    <group position={p} rotation={[0, rot, 0]}>
      <mesh position={[0, H / 2, 0]} material={mats} castShadow receiveShadow>
        <boxGeometry args={[W, H, D]} />
      </mesh>
      <Box p={[0, H + 0.25, 0]} s={[W + 0.2, 0.5, D + 0.2]} c="#6e6a62" />
      {detail && (
        <>
          {balc.map((b, i) => (
            <group key={i} position={[b.x, b.y, D / 2]}>
              <Box p={[0, 0, 0.6]} s={[1.25, 0.12, 1.2]} c="#8a857a" />
              <Box p={[0, 0.5, 1.18]} s={[1.25, 0.9, 0.06]} c={b.c} />
              {b.glaz && <Box p={[0, 1.6, 1.15]} s={[1.25, 1.3, 0.05]} c="#3a4550" />}
              {b.glaz && <Box p={[0, 2.3, 0.6]} s={[1.3, 0.08, 1.25]} c="#6e6a62" />}
              {b.laundry && [-0.4, -0.1, 0.25].map((x, k) => <Plane key={k} p={[x, 1.25, 1.0]} s={[0.22, 0.35]} c={["#c9c2b0", "#8a5a5a", "#5a6a8a"][k]} />)}
            </group>
          ))}
          {Array.from({ length: sections }, (_, sc) => {
            const x = -W / 2 + (sc * 5 + 2.5) * 1.3;
            return (
              <group key={sc} position={[x, 0, D / 2]}>
                <Box p={[0, 2.4, 0.8]} s={[2.2, 0.15, 1.6]} c="#6e6a62" />
                <Box p={[-0.9, 1.2, 1.5]} s={[0.1, 2.4, 0.1]} c="#555" />
                <Box p={[0.9, 1.2, 1.5]} s={[0.1, 2.4, 0.1]} c="#555" />
                <Box p={[0, 0.1, 0.9]} s={[2.4, 0.2, 1.8]} c="#7a766e" />
                <Glow p={[0, 2.2, 0.2]} r={0.1} c={random(`pl${seed}${sc}`) < 0.6 ? "#ffd98a" : "#3a3a3a"} />
              </group>
            );
          })}
          {[-W / 3, 0.3, W / 3].map((x, i) => (
            <group key={i} position={[x, H + 0.5, (i - 1) * 2]}>
              <Cyl p={[0, 1.2, 0]} r={0.03} h={2.4} c="#5a5a5a" />
              <Cyl p={[0, 2.2, 0]} r={0.02} h={1.4} c="#5a5a5a" rot={[0, 0, Math.PI / 2]} />
              <Cyl p={[0, 1.8, 0]} r={0.02} h={1.0} c="#5a5a5a" rot={[0, 0, Math.PI / 2]} />
            </group>
          ))}
          {floors > 6 && <Box p={[W / 4, H + 1.2, 0]} s={[3, 2, 3]} c="#8a857a" />}
        </>
      )}
    </group>
  );
};
const Birch = ({ p, h = 7, seed = "a" }: { p: V3; h?: number; seed?: string }) => {
  const mat = MT("birch", birchTex());
  const r = prng(`br${seed}`);
  return (
    <group position={p}>
      <mesh position={[0, h / 2, 0]} material={mat} castShadow><cylinderGeometry args={[0.1, 0.16, h, 8]} /></mesh>
      {Array.from({ length: 7 }, (_, i) => {
        const y = h * (0.45 + i * 0.07), a = r() * Math.PI * 2;
        return <Cyl key={i} p={[Math.cos(a) * 0.5, y, Math.sin(a) * 0.5]} r={0.03} h={1.6} c="#3a3430" rot={[Math.sin(a) * 0.8, 0, -Math.cos(a) * 0.8]} />;
      })}
    </group>
  );
};
const Zhiga = ({ p, rot = 0, c = "#8a6a4a" }: { p: V3; rot?: number; c?: string }) => (
  <group position={p} rotation={[0, rot, 0]}>
    <Box p={[0, 0.55, 0]} s={[1.6, 0.6, 4.1]} c={c} />
    <Box p={[0, 1.05, -0.2]} s={[1.45, 0.5, 2.0]} c={c} />
    <Box p={[0, 1.05, 0.81]} s={[1.35, 0.42, 0.04]} c="#2a333a" r={[-0.4, 0, 0]} />
    <Box p={[0, 1.05, -1.21]} s={[1.35, 0.42, 0.04]} c="#2a333a" r={[0.4, 0, 0]} />
    <Box p={[0.74, 1.05, -0.2]} s={[0.04, 0.4, 1.8]} c="#2a333a" />
    <Box p={[-0.74, 1.05, -0.2]} s={[0.04, 0.4, 1.8]} c="#2a333a" />
    {[[-0.75, 1.3], [0.75, 1.3], [-0.75, -1.3], [0.75, -1.3]].map(([x, z], i) => (
      <Cyl key={i} p={[x, 0.3, z]} r={0.3} h={0.22} c="#1a1a1a" rot={[0, 0, Math.PI / 2]} />
    ))}
    <Box p={[0, 0.55, 2.06]} s={[1.5, 0.18, 0.04]} c="#9a9a92" />
    <Glow p={[0.55, 0.62, 2.08]} r={0.08} c="#d8d0b0" />
    <Glow p={[-0.55, 0.62, 2.08]} r={0.08} c="#d8d0b0" />
  </group>
);
/** Бетонная урна-«вазон» с мусором. */
const Urn = ({ p, seed }: { p: V3; seed: string }) => {
  const r = prng(seed);
  return (
    <group position={p}>
      <Cyl p={[0, 0.06, 0]} r={0.16} h={0.12} c="#7d7a72" />
      <Cyl p={[0, 0.2, 0]} r={0.08} h={0.18} c="#85827a" />
      <Cyl p={[0, 0.45, 0]} r={0.14} r2={0.23} h={0.34} c="#8f8b82" />
      <Cyl p={[0, 0.615, 0]} r={0.2} h={0.01} c="#1c1a18" />
      {Array.from({ length: 4 }, (_, i) => (
        <Box key={i} p={[(r() - 0.5) * 0.24, 0.63 + r() * 0.06, (r() - 0.5) * 0.24]} s={[0.06 + r() * 0.06, 0.02, 0.05 + r() * 0.05]} c={["#d8d2c0", "#b03a30", "#7a8a6a", "#e8e4d8"][i]} r={[r(), r(), r()]} />
      ))}
      <Box p={[0.25, 0.01, 0.1]} s={[0.07, 0.01, 0.05]} c="#d8d2c0" r={[0, r() * 3, 0]} />
    </group>
  );
};

const Bench = ({ p, rot = 0, snow = false }: { p: V3; rot?: number; snow?: boolean }) => (
  <group position={p} rotation={[0, rot, 0]}>
    {[0, 0.18, 0.36].map((z) => <Box key={z} p={[0, 0.45, z - 0.18]} s={[1.8, 0.05, 0.14]} c="#5a4636" />)}
    {[0.6, 0.85].map((y) => <Box key={y} p={[0, y, -0.32]} s={[1.8, 0.14, 0.04]} c="#5a4636" />)}
    {[-0.8, 0.8].map((x) => <Box key={x} p={[x, 0.22, 0]} s={[0.06, 0.45, 0.5]} c="#2e2e2e" />)}
    {snow && <Box p={[0, 0.5, 0]} s={[1.8, 0.06, 0.45]} c="#e4e8ea" />}
  </group>
);
const Kiosk = ({ p, rot = 0 }: { p: V3; rot?: number }) => {
  const sign = MT("kiosk", textTex("kiosk", ["СОЮЗПЕЧАТЬ"], "#3d5a7a", "#e8dcc0", 512, 96, 52));
  return (
    <group position={p} rotation={[0, rot, 0]}>
      <Box p={[0, 1.2, 0]} s={[2.2, 2.4, 1.6]} c="#5d7a8a" />
      <Box p={[0, 1.4, 0.81]} s={[1.8, 1.0, 0.02]} c="#2a3540" />
      <Box p={[0, 2.5, 0]} s={[2.5, 0.12, 1.9]} c="#4a5a66" />
      <Plane p={[0, 2.25, 0.82]} s={[2.0, 0.36]} mat={sign} />
    </group>
  );
};
const StreetLamp = ({ p, on = 1, light = true, i = 8 }: { p: V3; on?: number; light?: boolean; i?: number }) => (
  <group position={p}>
    <Cyl p={[0, 2.5, 0]} r={0.07} h={5} c="#3d4148" r2={0.05} />
    <Cyl p={[0.4, 5, 0]} r={0.04} h={0.9} c="#3d4148" rot={[0, 0, Math.PI / 2]} />
    <Box p={[0.85, 4.95, 0]} s={[0.45, 0.12, 0.25]} c="#2e3136" />
    <Glow p={[0.85, 4.86, 0]} r={0.11} c={on > 0.5 ? "#ffd38a" : "#4a4a40"} />
    {light && on > 0.5 && <Lamp p={[0.85, 4.6, 0]} i={i} d={14} />}
  </group>
);

// ── Локации ──────────────────────────────────────────────────────
const Foyer = ({ t, hh, mm, poster, staticOn, flicker, night }: { t: number; hh: number; mm: number; poster: boolean; staticOn: number; flicker: number; night: boolean }) => {
  const wall = MT("fwall", plasterTex("fwall", "#8e9a8a", "#2f4a40", 0.62));
  const floor = MT("ftiles", tilesTex("ftiles"));
  const door = MT("fdoor", woodDoorTex("fdoor", "#6e3f30", ["ЗАВОД", "КИНО"]));
  const posterM = MT("poster", textTex("poster", ["СЕАНС", "20:00", "«КОБРА»", "вход 1 руб."], "#c9a35c", "#3b2b26"));
  const salon = MT("salon", textTex("salon", ["ВИДЕОСАЛОН"], "#2f3a3a", "#d8c9a0", 512, 110, 56));
  const mosaic = MT("mosaic", mosaicTex());
  const honor = MT("honor", honorTex());
  const l = lampOn(t, "fl", flicker);
  return (
    <group>
      <mesh position={[0, 0, -1]} rotation={[-Math.PI / 2, 0, 0]} material={floor} receiveShadow><planeGeometry args={[16, 14]} /></mesh>
      <Plane p={[0, 2.5, -6]} s={[16, 5]} mat={wall} />
      <Plane p={[-8, 2.5, -1]} s={[14, 5]} r={[0, Math.PI / 2, 0]} mat={wall} />
      <Plane p={[8, 2.5, -1]} s={[14, 5]} r={[0, -Math.PI / 2, 0]} mat={wall} />
      <Plane p={[0, 5, -1]} s={[16, 14]} r={[Math.PI / 2, 0, 0]} c="#b8ae96" />
      <Box p={[0, 4.85, -5.9]} s={[16, 0.3, 0.2]} c="#c9bfa8" />
      {[-5, 5].flatMap((x) => [-2.5, 2].map((z) => (
        <group key={`${x}${z}`}>
          <Cyl p={[x, 2.5, z]} r={0.36} h={5} c="#bfb093" seg={20} />
          <Box p={[x, 0.15, z]} s={[0.9, 0.3, 0.9]} c="#9a8e78" />
          <Box p={[x, 4.8, z]} s={[0.9, 0.3, 0.9]} c="#9a8e78" />
        </group>
      )))}
      {/* окна + батареи */}
      {[-4, -0.8, 2.4].map((z) => (
        <group key={z}>
          <Plane p={[-7.98, 2.6, z]} s={[1.7, 2.7]} r={[0, Math.PI / 2, 0]} mat={MB(night ? "#141c2a" : "#7f8c96")} />
          <Box p={[-7.95, 2.6, z]} s={[0.06, 2.8, 0.1]} c="#cfc6b2" />
          <Box p={[-7.95, 2.6, z]} s={[0.06, 0.1, 1.8]} c="#cfc6b2" />
          <Box p={[-7.92, 1.2, z]} s={[0.2, 0.08, 1.9]} c="#cfc6b2" />
          {Array.from({ length: 8 }, (_, k) => <Box key={k} p={[-7.85, 0.65, z - 0.6 + k * 0.17]} s={[0.1, 0.6, 0.1]} c="#b8b0a0" />)}
        </group>
      ))}
      {night && <Lamp p={[-6.5, 3, -1]} i={2.5} c="#7f9cc8" d={9} />}
      {/* мозаика и доска почёта */}
      <Plane p={[7.97, 2.6, -2]} s={[2.6, 3.9]} r={[0, -Math.PI / 2, 0]} mat={mosaic} />
      <Plane p={[5.6, 2.3, -5.97]} s={[2.2, 1.55]} mat={honor} />
      <Rubin p={[1.5, 0, -5.5]} t={t} staticOn={staticOn} />
      <Clock p={[2.75, 2.95, -5.97]} hh={hh} mm={mm} />
      {/* фикус */}
      <group position={[3.2, 0, -5.4]}>
        <Cyl p={[0, 0.3, 0]} r={0.28} r2={0.35} h={0.6} c="#6a4a3a" />
        {Array.from({ length: 9 }, (_, i) => (
          <mesh key={i} position={[Math.cos(i * 2.1) * 0.3, 0.9 + i * 0.12, Math.sin(i * 2.1) * 0.2]} rotation={[0.5, i * 2.1, 0.6]} material={M("#3e5a3a")} castShadow>
            <sphereGeometry args={[0.18, 8, 6]} />
          </mesh>
        ))}
      </group>
      {/* дверь видеосалона: наличник, текстура, замок */}
      <Box p={[-4, 1.22, -5.96]} s={[1.6, 2.55, 0.08]} c="#3b2b26" />
      <Plane p={[-4, 1.15, -5.9]} s={[1.3, 2.3]} mat={door} cs />
      <Box p={[-3.55, 1.12, -5.86]} s={[0.22, 0.06, 0.04]} c="#a08a5a" />
      <group position={[-3.55, 1.0, -5.84]}>
        <mesh material={M("#9a9a92")} position={[0, 0.07, 0]}><torusGeometry args={[0.06, 0.014, 8, 16, Math.PI]} /></mesh>
        <Box p={[0, -0.02, 0]} s={[0.14, 0.13, 0.05]} c="#6e6e66" />
      </group>
      <Plane p={[-4, 2.75, -5.95]} s={[1.6, 0.34]} mat={salon} />
      {poster && <Plane p={[-2.4, 1.75, -5.95]} s={[0.9, 1.26]} mat={posterM} />}
      {/* скамья у стены */}
      <Bench p={[-1.2, 0, -5.4]} />
      {/* люстры-плафоны со светом */}
      {[-3, 1.5].map((x, i) => (
        <group key={x}>
          <Cyl p={[x, 4.7, -2]} r={0.01} h={0.6} c="#3b2b26" />
          <mesh position={[x, 4.35, -2]} material={MB(l > 0.5 ? "#f2dca0" : "#5b5444")}><sphereGeometry args={[0.22, 14, 10]} /></mesh>
          <Lamp p={[x, 4.0, -2]} i={l > 0.5 ? (night ? 4.6 : 2.4) : 0.6} d={12} shadow={i === 1} />
        </group>
      ))}
    </group>
  );
};

const Porch = ({ t }: { t: number }) => {
  const snow = MT("snow", snowTex("snow"));
  const fac = MT("dkfac", plasterTex("dkfac", "#a8916a", "#8a7656", 0.85));
  const salon = MT("salon", textTex("salon", ["ВИДЕОСАЛОН"], "#2f3a3a", "#d8c9a0", 512, 110, 56));
  const dk = MT("dkname", textTex("dkname", ["ДК «ТРАКТОРОСТРОИТЕЛЬ»"], "#a8916a", "#4a3a26", 900, 110, 64));
  const side = MT("sidedoor", metalDoorTex("sidedoor"));
  const main = MT("maindoor", woodDoorTex("maindoor", "#4f3626", []));
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} material={snow} receiveShadow><planeGeometry args={[90, 90]} /></mesh>
      <Plane p={[0, 0.012, 3]} s={[1.7, 11]} r={[-Math.PI / 2, 0, 0]} c="#4e524f" />
      {Array.from({ length: 22 }, (_, i) => <Plane key={i} p={[-0.6 + (i % 5) * 0.3, 0.014, -2 + i * 0.5]} s={[0.04, 0.4]} r={[-Math.PI / 2, 0, 0.3]} c="#6a6e6a" />)}
      <mesh position={[0, 4, -11]} material={[fac, fac, M("#d1c3a3"), fac, fac, fac]} castShadow receiveShadow><boxGeometry args={[19, 8, 10]} /></mesh>
      <Box p={[0, 8.2, -11]} s={[19.4, 0.4, 10.4]} c="#c4b593" />
      <Box p={[0, 8.45, -11]} s={[19.4, 0.12, 10.4]} c="#e8ecee" />
      {([[-8, 2.2], [-6.2, 2.2], [8.6, 2.2], [-8, 5.2], [-6.2, 5.2], [6.2, 5.2], [8, 5.2]] as [number, number][]).map(([x, y]) => (
        <group key={`${x}${y}`}>
          <Box p={[x, y, -5.97]} s={[1.0, 1.8, 0.06]} c="#2e3a42" />
          <Box p={[x, y - 0.95, -5.9]} s={[1.2, 0.1, 0.2]} c="#e8ecee" />
        </group>
      ))}
      <Box p={[0, 0.3, -4.75]} s={[8.4, 0.6, 2.5]} c="#8f887c" />
      <Box p={[0, 0.61, -4.75]} s={[8.4, 0.02, 2.5]} c="#dfe4e6" cs={false} />
      {[0, 1, 2].map((k) => <Box key={k} p={[0, 0.1 + k * 0.0, -3.1 + k * 0.4]} s={[4.5 - k * 0.6, 0.2 + (2 - k) * 0.2, 0.4]} c="#857e72" />)}
      {[-3, -1, 1, 3].map((x) => <Cyl key={x} p={[x, 3.3, -4.2]} r={0.32} h={5.4} c="#d8ccb2" seg={20} />)}
      <Box p={[0, 6.4, -4.75]} s={[8.8, 0.8, 2.8]} c="#c4b593" />
      <mesh position={[0, 7.5, -4.75]} rotation={[Math.PI / 2, 0, 0]} scale={[4.6, 1, 1.4]} material={M("#bfae8e")} castShadow><cylinderGeometry args={[1, 1, 2.8, 3]} /></mesh>
      <Plane p={[0, 6.4, -3.34]} s={[7, 0.6]} mat={dk} />
      <Plane p={[0, 2.2, -5.9]} s={[1.9, 3.2]} mat={main} />
      <Plane p={[6.6, 1.2, -5.9]} s={[1.3, 2.4]} mat={side} cs />
      <Plane p={[6.6, 2.75, -5.88]} s={[1.6, 0.34]} mat={salon} />
      <Boot p={[6.32, 0.95, -5.86]} scale={0.95} drip={Math.min(1, 0.6 + t * 0.05)} />
      <StreetLamp p={[-5, 0, -1.2]} />
      <StreetLamp p={[5, 0, -1.2]} light={false} />
      {[0.6, 3.4, 6.2].map((z) => (
        <group key={z}>
          <Bench p={[-1.75, 0, z]} rot={Math.PI / 2} snow />
          <Bench p={[1.75, 0, z + 0.5]} rot={-Math.PI / 2} snow />
          <Urn p={[-1.7, 0, z + 1.25]} seed={`ul${z}`} />
          <Urn p={[1.7, 0, z - 0.75]} seed={`ur${z}`} />
        </group>
      ))}
      <Kiosk p={[-9, 0, 2]} rot={0.5} />
      {[[-11, -1, 8], [11, -3, 9], [-14, -5, 7], [13, 1, 6], [9, 5, 7.5]].map(([x, z, h], i) => <Birch key={i} p={[x, 0, z]} h={h} seed={`p${i}`} />)}
      <PanelHouse p={[-22, 0, -30]} sections={4} floors={9} seed="ph1" lit={0.25} rot={0.25} />
      <PanelHouse p={[22, 0, -26]} sections={3} floors={5} seed="ph2" lit={0.2} rot={-0.3} tone="#aaa293" />
    </group>
  );
};

/** Дверь гастронома: заходят/выходят люди по циклу SHOP_P (оверлей Obshak использует тот же цикл).
 * Чётный цикл — человек входит (дверь открыта около ph=0.72), нечётный — выходит (около ph=0.1). */
export const SHOP_P = 2.7;
export const SHOP_DOOR: [number, number] = [1.0, -3.0];
export const shopDoor = (t: number) => {
  const n = Math.floor(t / SHOP_P), ph = t / SHOP_P - n, c = n % 2 === 0 ? 0.72 : 0.1;
  const k = Math.min(1, Math.max(0, (0.17 - Math.abs(ph - c)) / 0.08));
  return k * k * (3 - 2 * k);
};
/** Магазин «Продукты» у тёти Любы: крыльцо со ступенями, перила, дверь, светящиеся витрины. */
const Shop = ({ t }: { t: number }) => {
  const snow = MT("snowS", snowTex("snowS"));
  const fac = MT("shopfac", plasterTex("shopfac", "#8a9484", "#606b5c", 0.72));
  const sign = MT("shopsign", textTex("shopsign", ["ПРОДУКТЫ"], "#c4bda6", "#a3281e", 900, 120, 80));
  const hours = MT("shophrs", textTex("shophrs", ["РЕЖИМ РАБОТЫ", "8:00 – 20:00", "ОБЕД 13 – 14"], "#1f3a2e", "#e8e2cc", 256, 220, 30));
  const bread = MT("shopbr", textTex("shopbr", ["ХЛЕБ · МОЛОКО"], "#a3281e", "#f0e8d0", 512, 90, 50));
  const winL = (MC["shopWL"] ??= new THREE.MeshBasicMaterial({ map: shopWinTex("L", 512, 300) }));
  const winR = (MC["shopWR"] ??= new THREE.MeshBasicMaterial({ map: shopWinTex("R", 400, 300) }));
  const inside = (MC["shopIn"] ??= new THREE.MeshBasicMaterial({ map: shopInTex() }));
  const [dx, dz] = SHOP_DOOR;
  const open = shopDoor(t);
  const rail = "#3e5a46";
  // ступени: площадка 0.54 м (z -3..-1.9), две ступени по 0.18
  const RailSide = ({ x }: { x: number }) => {
    const a: V3 = [x, 1.08, -1.25], b: V3 = [x, 1.44, -1.9];
    const len = Math.hypot(a[1] - b[1], a[2] - b[2]), ang = Math.atan2(b[2] - a[2], b[1] - a[1]);
    return (
      <group>
        <Cyl p={[x, 0.54, -1.25]} r={0.03} h={1.08} c={rail} seg={8} />
        <Cyl p={[x, 0.99, -1.9]} r={0.03} h={0.9} c={rail} seg={8} />
        <Cyl p={[x, 0.99, -2.95]} r={0.03} h={0.9} c={rail} seg={8} />
        <Cyl p={[x, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} r={0.028} h={len} c={rail} seg={8} rot={[ang, 0, 0]} />
        <Cyl p={[x, 1.44, -2.43]} r={0.028} h={1.06} c={rail} seg={8} rot={[Math.PI / 2, 0, 0]} />
        <Cyl p={[x, 0.98, -2.43]} r={0.018} h={1.06} c={rail} seg={8} rot={[Math.PI / 2, 0, 0]} />
      </group>
    );
  };
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} material={snow} receiveShadow><planeGeometry args={[90, 90]} /></mesh>
      {/* протоптанная тропа к крыльцу */}
      <Plane p={[dx + 1.2, 0.012, 0.2]} s={[1.3, 2.6]} r={[-Math.PI / 2, 0, -0.75]} c="#5a5e5b" />
      <Plane p={[dx, 0.013, -0.95]} s={[1.6, 0.9]} r={[-Math.PI / 2, 0, 0]} c="#555955" />
      {/* здание */}
      <mesh position={[0, 2.2, -7]} material={[fac, fac, M("#c9cdc4"), fac, fac, fac]} castShadow receiveShadow><boxGeometry args={[11, 4.4, 8]} /></mesh>
      <Box p={[0, 4.48, -7]} s={[11.3, 0.18, 8.3]} c="#5d5f5c" />
      <Box p={[0, 4.6, -7]} s={[11.3, 0.08, 8.3]} c="#e6eaec" />
      <Box p={[0, 0.25, -2.98]} s={[11, 0.5, 0.06]} c="#6d6a62" />
      {/* вывеска */}
      <Box p={[0.4, 3.75, -2.93]} s={[6.2, 0.82, 0.08]} c="#2e2b26" />
      <Plane p={[0.4, 3.75, -2.88]} s={[6.0, 0.72]} mat={sign} />
      <Glow p={[-2.4, 4.24, -2.8]} r={0.05} c="#ffe2a8" /><Glow p={[3.2, 4.24, -2.8]} r={0.05} c="#ffe2a8" />
      {/* витрины */}
      <Box p={[-1.75, 1.75, -2.97]} s={[3.3, 2.1, 0.06]} c="#3a2a1e" />
      <Plane p={[-1.75, 1.75, -2.93]} s={[3.1, 1.9]} mat={winL} />
      <Plane p={[-1.75, 2.95, -2.92]} s={[2.4, 0.36]} mat={bread} />
      <Box p={[3.4, 1.75, -2.97]} s={[2.5, 2.1, 0.06]} c="#3a2a1e" />
      <Plane p={[3.4, 1.75, -2.93]} s={[2.3, 1.9]} mat={winR} />
      {[-1.75, 3.4].map((x) => <Box key={x} p={[x, 0.66, -2.85]} s={[x < 0 ? 3.4 : 2.6, 0.06, 0.2]} c="#e4e8ea" />)}
      {/* дверной проём, свет изнутри, створка на петлях (открывается наружу) */}
      <Box p={[dx, 1.65 + 0.27, dz + 0.01]} s={[1.3, 2.5, 0.08]} c="#2c2420" />
      <Plane p={[dx, 1.6, dz + 0.06]} s={[1.0, 2.1]} mat={inside} />
      <group position={[dx - 0.5, 0.54, dz + 0.1]} rotation={[0, -open * 1.25, 0]}>
        <Box p={[0.5, 1.06, 0]} s={[1.0, 2.12, 0.05]} c="#5a3a28" />
        <Plane p={[0.5, 1.45, 0.03]} s={[0.66, 0.95]} mat={MB("#d9b06a")} />
        <Box p={[0.5, 1.45, 0.035]} s={[0.04, 0.95, 0.01]} c="#3a2618" />
        <Box p={[0.88, 1.0, 0.06]} s={[0.05, 0.3, 0.05]} c="#9a9a92" />
        <Plane p={[0.5, 0.5, 0.03]} s={[0.6, 0.12]} mat={MB("#c9b98a")} />
      </group>
      <Plane p={[dx + 0.95, 1.85, dz + 0.05]} s={[0.42, 0.36]} mat={hours} />
      {/* лампа над дверью */}
      <Box p={[dx, 2.95, dz + 0.25]} s={[0.06, 0.06, 0.5]} c="#2e3136" />
      <Box p={[dx, 2.88, dz + 0.5]} s={[0.32, 0.1, 0.22]} c="#2e3136" />
      <Glow p={[dx, 2.8, dz + 0.5]} r={0.09} c="#ffd38a" />
      <Lamp p={[dx, 2.6, dz + 0.8]} i={3.4} d={7} shadow />
      {/* свет витрин на снег */}
      <Lamp p={[-1.75, 1.4, -1.9]} i={2.6} d={5} c="#ffc070" />
      <Lamp p={[3.4, 1.4, -1.9]} i={2.2} d={5} c="#ffc070" />
      <Lamp p={[dx, 1.5, -2.2]} i={3.5 * open} d={4} c="#ffcf80" />
      {/* крыльцо: площадка и две ступени, снег на краях */}
      <Box p={[dx, 0.27, -2.45]} s={[2.4, 0.54, 1.1]} c="#8a857a" />
      <Box p={[dx, 0.18, -1.75]} s={[2.4, 0.36, 0.3]} c="#837e73" />
      <Box p={[dx, 0.09, -1.45]} s={[2.4, 0.18, 0.3]} c="#7c776c" />
      {[[0.545, -2.45, 1.1], [0.365, -1.75, 0.3], [0.185, -1.45, 0.3]].map(([y, z, d], i) => (
        <group key={i}>
          <Box p={[dx - 1.05, y, z]} s={[0.3, 0.02, d]} c="#e4e8ea" cs={false} />
          <Box p={[dx + 1.05, y, z]} s={[0.3, 0.02, d]} c="#e4e8ea" cs={false} />
        </group>
      ))}
      <RailSide x={dx - 1.15} />
      <RailSide x={dx + 1.15} />
      {/* ящики, фляги, лавка с урной, «Жигули» */}
      {[[5.6, 0.2, -2.4, 0.2], [5.65, 0.6, -2.45, -0.1], [6.3, 0.2, -2.2, 0.4]].map(([x, y, z, r], i) => <Box key={i} p={[x, y, z]} s={[0.6, 0.4, 0.45]} c={i % 2 ? "#6a5236" : "#7a6040"} r={[0, r, 0]} />)}
      {[4.8, 5.15].map((x) => <Cyl key={x} p={[x, 0.38, -2.6]} r={0.16} r2={0.12} h={0.76} c="#a7aaa6" seg={14} />)}
      <Bench p={[-3.2, 0, -1.6]} snow />
      <Urn p={[-1.9, 0, -1.5]} seed="shopU" />
      <Zhiga p={[6.2, 0, 2.6]} rot={-0.25} c="#6d7a86" />
      <StreetLamp p={[-4.6, 0, 0.6]} i={6} />
      <Kiosk p={[-8.5, 0, -1]} rot={0.4} />
      {[[-9, -4, 8], [9, -4, 9], [-12, 2, 7], [11, 1, 7.5]].map(([x, z, h], i) => <Birch key={i} p={[x, 0, z]} h={h} seed={`s${i}`} />)}
      <PanelHouse p={[-6, 0, -26]} sections={4} floors={9} seed="sh1" lit={0.3} rot={0.15} />
      <PanelHouse p={[18, 0, -22]} sections={3} floors={5} seed="sh2" lit={0.25} rot={-0.35} tone="#aaa293" />
    </group>
  );
};

const Garages = ({ t, winter = false }: { t: number; winter?: boolean }) => {
  const as = winter ? MT("snowG", snowTex("snowG")) : MT("asph", asphaltTex("asph"));
  const cols = ["#5f4a3c", "#4d5a48", "#4b5866", "#6b604c", "#5e4038", "#4d5a48", "#7a6a4a", "#4b5866"];
  const fl = 0.85 + Math.sin(t * 17) * 0.1 + Math.sin(t * 29) * 0.05;
  const fence = MT("fence", fenceTex());
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} material={as} receiveShadow><planeGeometry args={[120, 120]} /></mesh>
      {cols.map((c, i) => {
        const x = -10.5 + i * 3.05;
        const open = i === 5;
        const g = MT(`gd${i}`, garageTex(`g${i}`, c, 14 + i, TAGS[i]));
        return (
          <group key={i} position={[x, 0, -5]}>
            <Box p={[0, 1.3, 0]} s={[3, 2.6, 6]} c={c} />
            <Box p={[0, 2.68, 0.25]} s={[3.12, 0.14, 6.6]} c="#2f2e2b" />
            {open ? (
              <>
                <Plane p={[0, 0.55, 3.0]} s={[2.8, 1.1]} mat={MB("#2a1e14")} />
                <Plane p={[0, 1.7, 3.01]} s={[2.8, 1.3]} mat={g} />
                <Lamp p={[0, 1.2, 2.2]} i={5} c="#ffb860" d={7} />
              </>
            ) : (
              <Plane p={[0, 1.1, 3.01]} s={[2.8, 2.2]} mat={g} />
            )}
            {!open && (
              <group position={[0.15, 1.05, 3.06]}>
                <mesh material={M("#8a8a82")} position={[0, 0.05, 0]}><torusGeometry args={[0.045, 0.01, 6, 12, Math.PI]} /></mesh>
                <Box p={[0, -0.02, 0]} s={[0.1, 0.1, 0.04]} c="#5e5e58" />
              </group>
            )}
            {i % 3 === 0 && [0, 1].map((k) => <mesh key={k} position={[-0.6 + k * 0.8, 2.9, 1]} rotation={[Math.PI / 2, 0, 0]} material={M("#1c1c1c")} castShadow><torusGeometry args={[0.32, 0.12, 8, 16]} /></mesh>)}
            {i === 2 && <Box p={[0.3, 2.85, -0.5]} s={[2.2, 0.06, 0.4]} c="#6e5a40" r={[0, 0.3, 0]} />}
          </group>
        );
      })}
      {/* бочка-костёр: свет с тенями */}
      <Cyl p={[1.5, 0.45, 0.2]} r={0.32} h={0.9} c="#4a3626" />
      {[0.2, 0.7].map((y) => <Cyl key={y} p={[1.5, y, 0.2]} r={0.335} h={0.05} c="#2e2218" />)}
      <mesh position={[1.5, 1.05 + fl * 0.1, 0.2]} scale={[1, fl, 1]} material={MB("#ff9a3c")}><coneGeometry args={[0.26, 0.7, 7]} /></mesh>
      <mesh position={[1.45, 1.0 + fl * 0.06, 0.25]} scale={[0.7, fl * 0.8, 0.7]} material={MB("#ffd36a")}><coneGeometry args={[0.2, 0.5, 7]} /></mesh>
      <Lamp p={[1.5, 1.6, 0.2]} i={9 * fl} c="#ff9440" d={14} shadow />
      {Array.from({ length: 8 }, (_, k) => {
        const ph = (t * 0.7 + k / 8) % 1;
        return <Glow key={k} p={[1.5 + Math.sin(k * 3 + t) * 0.3, 1.3 + ph * 2.5, 0.2 + Math.cos(k * 2) * 0.2]} r={0.025 * (1 - ph)} c="#ffb860" />;
      })}
      <Zhiga p={[-6.2, 0, 1.6]} rot={0.35} c="#7a5a3e" />
      <StreetLamp p={[-4, 0, 1.2]} on={lampOn(t, "gl", 0.1)} i={6} />
      {/* бетонный забор ПО-2, ящики, мусорка */}
      {[-14, -10, -6, 6, 10, 14].map((x) => <Plane key={x} p={[x, 1.25, -12]} s={[4, 2.5]} mat={fence} cs />)}
      <Box p={[5.6, 0.6, 0.8]} s={[1.6, 1.2, 1.0]} c="#3e4e44" />
      <Box p={[3.6, 0.25, 1.5]} s={[0.6, 0.5, 0.5]} c="#6a5236" r={[0, 0.4, 0]} />
      {/* столбы с проводами */}
      {[-14, 0, 14].map((x) => <Cyl key={x} p={[x, 4, -9]} r={0.12} h={8} c="#3a322a" />)}
      {[-7, 7].map((x) => <Cyl key={x} p={[x, 7.6, -9]} r={0.012} h={14} c="#1a1a1a" rot={[0, 0, Math.PI / 2 + 0.02]} />)}
      {[[-12, -8, 8], [12, -7, 9], [8, -9, 7], [-8, -10, 8.5]].map(([x, z, h], i) => <Birch key={i} p={[x, 0, z]} h={h} seed={`g${i}`} />)}
      <PanelHouse p={[-8, 0, -30]} sections={5} floors={9} seed="gA" lit={0.4} />
      <PanelHouse p={[20, 0, -34]} sections={3} floors={12} seed="gB" lit={0.35} rot={-0.35} tone="#9a948a" />
      <PanelHouse p={[-30, 0, -26]} sections={3} floors={5} seed="gC" lit={0.3} rot={0.4} tone="#a9a395" />
    </group>
  );
};

const City = ({ t }: { t: number }) => {
  const blocks = useMemo(() => {
    const out: { p: V3; seed: string; sec: number; fl: number; rot: number }[] = [];
    for (let i = 0; i < 44; i++) {
      const side = i % 2 ? 1 : -1;
      const gx = (i % 11) - 5, gz = Math.floor(i / 11) % 2;
      out.push({ p: [gx * 16 + random(`cx${i}`) * 5, 0, side * (22 + gz * 22 + random(`cz${i}`) * 4)], seed: `c${i}`, sec: 2 + Math.floor(random(`cs${i}`) * 3), fl: random(`cf${i}`) > 0.5 ? 9 : 5, rot: (random(`cr${i}`) - 0.5) * 0.4 });
    }
    return out;
  }, []);
  return (
    <group>
      <Plane p={[0, 0, 0]} s={[500, 500]} r={[-Math.PI / 2, 0, 0]} c="#4f5348" />
      <Plane p={[0, 0.05, 0]} s={[500, 22]} r={[-Math.PI / 2, 0, 0]} mat={MB("#2e3d44")} />
      {Array.from({ length: 30 }, (_, i) => <Plane key={i} p={[-60 + i * 4 + Math.sin(t + i) * 0.3, 0.07, -3 + (i % 5) * 1.5]} s={[1.6, 0.15]} r={[-Math.PI / 2, 0, 0]} mat={MB("#c9a060")} />)}
      <Box p={[6, 2.6, 0]} s={[4, 0.6, 30]} c="#8f887c" />
      {[-9, -3, 3, 9].map((z) => <Box key={z} p={[6, 1.2, z]} s={[2.6, 2.4, 1]} c="#77706a" />)}
      {Array.from({ length: 15 }, (_, i) => <Glow key={i} p={[7.8, 3.3, -14 + i * 2]} r={0.25} />)}
      {blocks.map((b, i) => <PanelHouse key={i} p={b.p} seed={b.seed} sections={b.sec} floors={b.fl} lit={0.45} rot={b.rot} detail={false} />)}
      <Box p={[-30, 5, -50]} s={[30, 10, 14]} c="#5e4a40" />
      {[-38, -30, -22].map((x, i) => (
        <group key={x}>
          {[0, 1, 2, 3, 4].map((k) => <Cyl key={k} p={[x, 3 + k * 5, -52]} r={1.2 - k * 0.1} r2={1.1 - k * 0.1} h={5} c={k % 2 ? "#c9c0b4" : "#9a4a3a"} />)}
          {[0, 1, 2, 3].map((k) => {
            const ph = (t * 0.12 + k / 4 + i * 0.2) % 1;
            return <mesh key={k} position={[x + ph * 10, 27 + ph * 10, -52]} scale={1.4 + ph * 3.5} material={M("#7e8288")}><sphereGeometry args={[1, 8, 6]} /></mesh>;
          })}
          <Glow p={[x, 27.5, -52]} r={0.3} c="#ff4a3a" />
        </group>
      ))}
      <Box p={[18, 3, 30]} s={[10, 6, 6]} c="#a8916a" />
      <Box p={[18, 6.3, 30]} s={[10.4, 0.6, 6.4]} c="#c4b593" />
    </group>
  );
};

const Kamorka = ({ t, flicker }: { t: number; flicker: number }) => {
  const l = lampOn(t, "kb", flicker);
  const sway = Math.sin(t * 2.2) * 0.06;
  const wall = MT("kwall", plasterTex("kwall", "#b0a88f", "#3d5040", 0.5));
  const cal = MT("cal", calendarTex());
  const floor = MT("kfloor", tex("kfloor", 512, 512, (g, r) => {
    for (let i = 0; i < 8; i++) {
      g.fillStyle = `rgb(${92 + r() * 20},${70 + r() * 14},${50 + r() * 10})`;
      g.fillRect(i * 64, 0, 64, 512);
      g.fillStyle = "rgba(0,0,0,0.5)";
      g.fillRect(i * 64, 0, 3, 512);
    }
    noise(g, r, 512, 512, 12000, "20,10,5", "255,230,200", 0.12);
  }));
  return (
    <group>
      <mesh position={[0, 0, 0.5]} rotation={[-Math.PI / 2, 0, 0]} material={floor} receiveShadow><planeGeometry args={[4.4, 5]} /></mesh>
      <Plane p={[0, 1.4, -2]} s={[4.4, 2.8]} mat={wall} />
      <Plane p={[-2.2, 1.4, 0.5]} s={[5, 2.8]} r={[0, Math.PI / 2, 0]} mat={wall} />
      <Plane p={[2.2, 1.4, 0.5]} s={[5, 2.8]} r={[0, -Math.PI / 2, 0]} mat={wall} />
      <Plane p={[0, 2.8, 0.5]} s={[4.4, 5]} r={[Math.PI / 2, 0, 0]} c="#9a917c" />
      {/* окно: видны НАШИ гаражи с костром */}
      <Plane p={[1.1, 1.75, -1.99]} s={[1.2, 1.0]} mat={MB("#1c2434")} />
      <group position={[1.1, 1.4, -6]} scale={0.32}>
        {[-3, 0, 3].map((x, i) => <Box key={x} p={[x, 1.3, 0]} s={[2.9, 2.6, 2]} c={["#5f4a3c", "#4d5a48", "#4b5866"][i]} />)}
        <Glow p={[1.5, 1, 1.5]} r={0.35} c="#ff9a3c" />
      </group>
      <Box p={[1.1, 1.75, -1.97]} s={[1.3, 0.06, 0.05]} c="#cfc6b2" />
      <Box p={[1.1, 1.75, -1.97]} s={[0.06, 1.1, 0.05]} c="#cfc6b2" />
      <Box p={[1.1, 1.22, -1.9]} s={[1.4, 0.06, 0.2]} c="#cfc6b2" />
      <Plane p={[0.55, 1.75, -1.95]} s={[0.35, 1.15]} c="#8a5a50" />
      <Plane p={[-1.2, 1.9, -1.98]} s={[0.55, 0.73]} mat={cal} />
      {/* стол с клеёнкой, чайник, стакан в подстаканнике, радиоприёмник */}
      <Box p={[0.9, 0.75, -1.4]} s={[1.4, 0.06, 0.8]} c="#a0806a" />
      <Box p={[0.9, 0.78, -1.4]} s={[1.42, 0.005, 0.82]} c="#b8a088" cs={false} />
      {[[0.3, -1.7], [1.5, -1.7], [0.3, -1.1], [1.5, -1.1]].map(([x, z], i) => <Box key={i} p={[x, 0.37, z]} s={[0.06, 0.74, 0.06]} c="#5a4030" />)}
      <Cyl p={[1.25, 0.9, -1.45]} r={0.12} r2={0.09} h={0.22} c="#5a7a8a" />
      <Cyl p={[0.75, 0.86, -1.3]} r={0.04} h={0.14} c="#a89a6a" />
      <Box p={[0.45, 0.88, -1.6]} s={[0.36, 0.2, 0.14]} c="#4a3a30" />
      <Box p={[-0.2, 0.45, -1.2]} s={[0.45, 0.06, 0.45]} c="#7a5a3e" />
      {/* полка с банками */}
      <Box p={[-1.5, 2.3, -1.85]} s={[1.1, 0.04, 0.25]} c="#6a5038" />
      {[-1.85, -1.6, -1.35, -1.1].map((x, i) => <Cyl key={x} p={[x, 2.42, -1.85]} r={0.06} h={0.2} c={["#8a9a7a", "#b0a080", "#7a8a9a", "#9a7a6a"][i]} />)}
      {/* гвоздь и связка ключей — одного ключа нет */}
      <Cyl p={[-2.18, 1.66, -0.6]} r={0.012} h={0.08} c="#2a2a26" rot={[0, 0, Math.PI / 2]} />
      <group position={[-2.16, 1.6, -0.6]} rotation={[sway, 0, 0]} scale={1.8}>
        <mesh rotation={[0, Math.PI / 2, 0]} material={M("#4e4c47")}><torusGeometry args={[0.07, 0.008, 6, 20]} /></mesh>
        {[-0.045, -0.015, 0.015, 0.045].map((z, i) => {
          const a = Math.asin(z / 0.07);
          const c = ["#6c6a63", "#b8862a", "#8a8880", "#a8782a"][i];
          return (
            <group key={i} position={[0, -Math.sqrt(0.07 * 0.07 - z * z), z]} rotation={[-a * 0.35, 0, 0]}>
              <Cyl p={[0, -0.012, 0]} r={0.0125} h={0.006} c={c} rot={[0, 0, Math.PI / 2]} />
              <Box p={[0, -0.075, 0]} s={[0.006, 0.105, 0.009]} c={c} />
              {[0, 1, 2].map((k) => <Box key={k} p={[0, -0.06 - k * 0.022, 0.007]} s={[0.006, 0.01, 0.008 + ((i + k) % 2) * 0.004]} c={c} />)}
            </group>
          );
        })}
      </group>
      {/* «тень» пропавшего ключа на пыльной стене */}
      <Plane p={[-2.195, 1.36, -0.6]} s={[0.09, 0.26]} r={[0, Math.PI / 2, 0]} c="#e6e0cf" />
      <Cyl p={[1.85, 0.9, 1.2]} r={0.025} h={1.8} c="#7d5e40" rot={[0, 0, 0.12]} />
      <mesh position={[1.75, 0.15, 1.2]} rotation={[0, 0, 0.12]} material={M("#8f7444")}><coneGeometry args={[0.18, 0.4, 8]} /></mesh>
      <Box p={[2.0, 0.7, 0.4]} s={[0.05, 1.3, 0.25]} c="#5a5a52" r={[0, 0, 0.1]} />
      <Cyl p={[0, 2.6, 0]} r={0.008} h={0.4} c="#3b2b26" />
      <mesh position={[0, 2.35, 0]} material={MB(l > 0.5 ? "#f6e3a8" : "#4d4636")}><sphereGeometry args={[0.07, 10, 8]} /></mesh>
      <Lamp p={[0, 2.25, 0]} i={l > 0.5 ? 3.4 : 0.4} d={7} shadow />
      <Lamp p={[1.1, 1.8, -1.6]} i={0.8} c="#6f8cc0" d={3} />
    </group>
  );
};

const LIGHT: Record<Light, { bg: string; amb: number; hemi: number; dir: number; col: string; fog?: [number, number] }> = {
  morning: { bg: "#6f787e", amb: 0.55, hemi: 0.45, dir: 1.3, col: "#d6dde2", fog: [28, 95] },
  day: { bg: "#7a7b75", amb: 0.55, hemi: 0.45, dir: 1.4, col: "#e6dcc6", fog: [30, 100] },
  dusk: { bg: "#343a4c", amb: 0.42, hemi: 0.4, dir: 0.7, col: "#ffad78", fog: [30, 140] },
  night: { bg: "#10141c", amb: 0.24, hemi: 0.22, dir: 0.3, col: "#8aa0c8", fog: [20, 80] },
};

const Cam = ({ pos, tgt, fov }: { pos: V3; tgt: V3; fov: number }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  cam.position.set(...pos);
  cam.fov = fov;
  cam.near = 0.05;
  cam.far = 700;
  cam.lookAt(...tgt);
  cam.updateProjectionMatrix();
  return null;
};

export type WorldProps = { loc: Loc; light: Light; t: number; pos: V3; tgt: V3; fov: number; hh?: number; mm?: number; poster?: boolean; staticOn?: number; flicker?: number; winter?: boolean };
export const World = ({ loc, light, t, pos, tgt, fov, hh = 19, mm = 20, poster = true, staticOn = 0, flicker = 0, winter = false }: WorldProps) => {
  const L = LIGHT[light];
  const outdoor = loc === "porch" || loc === "garages" || loc === "city" || loc === "shop";
  const sc = loc === "city" ? 80 : 22;
  return (
    <>
      <color attach="background" args={[L.bg]} />
      {outdoor && L.fog && <fog attach="fog" args={[L.bg, L.fog[0] * (loc === "city" ? 2 : 1), L.fog[1] * (loc === "city" ? 2.5 : 1)]} />}
      <ambientLight intensity={outdoor ? L.amb : L.amb * 0.7} />
      <hemisphereLight args={["#d6d2c6", "#3a3a34", outdoor ? L.hemi : L.hemi * 0.5]} />
      <directionalLight position={[8, 14, 9]} intensity={outdoor ? L.dir : L.dir * 0.35} color={L.col} castShadow
        shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-bias={-0.0008} shadow-normalBias={0.04}
        shadow-camera-left={-sc} shadow-camera-right={sc} shadow-camera-top={sc} shadow-camera-bottom={-sc} shadow-camera-far={loc === "city" ? 300 : 80} />
      <Cam pos={pos} tgt={tgt} fov={fov} />
      {loc === "foyer" && <Foyer t={t} hh={hh} mm={mm} poster={poster} staticOn={staticOn} flicker={flicker} night={light === "night" || light === "dusk"} />}
      {loc === "porch" && <Porch t={t} />}
      {loc === "shop" && <Shop t={t} />}
      {loc === "garages" && <Garages t={t} winter={winter} />}
      {loc === "city" && <City t={t} />}
      {loc === "kamorka" && <Kamorka t={t} flicker={flicker} />}
    </>
  );
};
