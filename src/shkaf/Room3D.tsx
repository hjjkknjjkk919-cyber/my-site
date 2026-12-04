import React, { useLayoutEffect, useMemo } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Edges } from "@react-three/drei";
import { ThreeCanvas } from "@remotion/three";

/* «Сосед в шкафу» — комната в 3D (метры). x: лево→право, y: вверх, z: к камере.
   Комната 4 × 6.2 м, потолок 2.7 м. Персонажи — плоские SVG поверх, ставятся через proj() по точкам пола. */
export const RW = 1.5, RZ0 = -3.2, RZ1 = 4.6, RH = 2.7;
export type CamCfg = { pos: readonly [number, number, number]; look: readonly [number, number, number]; fov: number };
const CAM: CamCfg = { pos: [-0.9, 1.5, 4.2] as const, look: [-0.12, 0.95, -2.0] as const, fov: 58 };
const W = 1080, H = 1920;
export const LINE = "#16120e";

/** проекция для SVG-слоя: мировая точка → пиксели 1080×1920; ppm — пикселей на метр в точке пола */
export const makeProj = (cfg: CamCfg) => {
  const c = new THREE.PerspectiveCamera(cfg.fov, W / H, 0.05, 50);
  c.position.set(...cfg.pos);
  c.lookAt(...cfg.look);
  c.updateProjectionMatrix();
  c.updateMatrixWorld(true);
  const proj = (x: number, y: number, z: number): [number, number] => {
    const v = new THREE.Vector3(x, y, z).project(c);
    return [((v.x + 1) / 2) * W, ((1 - v.y) / 2) * H];
  };
  const ppm = (x: number, z: number) => proj(x, 0, z)[1] - proj(x, 1, z)[1];
  return { proj, ppm };
};
export const { proj, ppm } = makeProj(CAM);

/** view = кадрирование [x, y, w, h] в пикселях полного кадра 1080×1920 (setViewOffset): крупный план без потери резкости */
export type View = [number, number, number, number];
export const CamRig = ({ cfg, view }: { cfg: CamCfg; view?: View }) => {
  const { camera } = useThree();
  const vk = view ? view.map((v) => v.toFixed(2)).join(",") : "";
  useLayoutEffect(() => {
    const c = camera as THREE.PerspectiveCamera;
    c.fov = cfg.fov;
    c.position.set(...cfg.pos);
    c.lookAt(...cfg.look);
    if (view) c.setViewOffset(W, H, view[0], view[1], view[2], view[3]);
    else c.clearViewOffset();
    c.updateProjectionMatrix();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [camera, cfg, vk]);
  return null;
};

export const tex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, rep: [number, number] = [1, 1]) => {
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  draw(cv.getContext("2d")!);
  const t = new THREE.CanvasTexture(cv);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(...rep);
  t.anisotropy = 8;
  return t;
};

/** коробка с тёмной обводкой (как в 2D-стиле) */
export const Box = ({ p, s, c, e = true, emissive, ei = 0, map, rot }: { p: [number, number, number]; s: [number, number, number]; c: string; e?: boolean; emissive?: string; ei?: number; map?: THREE.Texture; rot?: [number, number, number] }) => (
  <mesh position={p} rotation={rot} castShadow receiveShadow>
    <boxGeometry args={s} />
    <meshStandardMaterial color={c} roughness={0.92} emissive={emissive ?? "#000"} emissiveIntensity={ei} map={map} />
    {e && <Edges color={LINE} lineWidth={2.2} threshold={20} />}
  </mesh>
);
export const Plane = ({ p, s, c, rot, map, emissive, ei = 0, e = false, emap }: { p: [number, number, number]; s: [number, number]; c: string; rot?: [number, number, number]; map?: THREE.Texture; emissive?: string; ei?: number; e?: boolean; emap?: THREE.Texture }) => (
  <mesh position={p} rotation={rot} receiveShadow>
    <planeGeometry args={s} />
    <meshStandardMaterial color={c} roughness={0.95} map={map} emissive={emissive ?? "#000"} emissiveIntensity={ei} emissiveMap={emap} />
    {e && <Edges color={LINE} lineWidth={2.2} />}
  </mesh>
);

/** ночная улица за окном: тёмное небо, хрущёвка напротив с редкими горящими окнами, голые деревья, фонарь */
export const paintStreet = (g: CanvasRenderingContext2D, w: number, h: number) => {
  const sky = g.createLinearGradient(0, 0, 0, h);
  sky.addColorStop(0, "#010207"); sky.addColorStop(0.55, "#05070f"); sky.addColorStop(1, "#141018");
  g.fillStyle = sky; g.fillRect(0, 0, w, h);
  // дом напротив
  const top = h * 0.3;
  g.fillStyle = "#0b0d13"; g.fillRect(0, top, w, h - top);
  const cols = 8, rows = 6, cw = w / cols, rh = (h * 0.62) / rows;
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const k = (r * 7 + c * 13 + r * c * 3) % 17;
    g.fillStyle = k === 3 || k === 9 ? "#c89442" : k === 12 ? "#4a64a8" : k === 6 ? "#7a5a2a" : "#06070b";
    g.fillRect(c * cw + cw * 0.28, top + 8 + r * rh, cw * 0.44, rh * 0.55);
  }
  // фонарь: столб и рыжее натриевое пятно
  const lx = w * 0.78, ly = h * 0.74;
  const glow = g.createRadialGradient(lx, ly, 0, lx, ly, w * 0.28);
  glow.addColorStop(0, "rgba(230,150,60,0.55)"); glow.addColorStop(1, "rgba(230,150,60,0)");
  g.fillStyle = glow; g.fillRect(0, 0, w, h);
  g.fillStyle = "#020203"; g.fillRect(lx - 2, ly, 4, h - ly);
  g.fillStyle = "#ffd890"; g.beginPath(); g.arc(lx, ly, 4, 0, 7); g.fill();
  // голые деревья
  g.strokeStyle = "#020203"; g.lineCap = "round";
  const br = (x: number, y: number, a: number, l: number, wd: number, d: number) => {
    if (d === 0) return;
    const x2 = x + Math.cos(a) * l, y2 = y - Math.sin(a) * l;
    g.lineWidth = wd; g.beginPath(); g.moveTo(x, y); g.lineTo(x2, y2); g.stroke();
    br(x2, y2, a + 0.45, l * 0.7, wd * 0.65, d - 1); br(x2, y2, a - 0.38, l * 0.72, wd * 0.65, d - 1);
  };
  br(w * 0.18, h, Math.PI / 2, h * 0.28, w * 0.035, 6);
  br(w * 0.52, h, Math.PI / 2 + 0.1, h * 0.2, w * 0.025, 5);
  g.fillStyle = "#050507"; g.fillRect(0, h * 0.94, w, h * 0.06);
};

const useTextures = () =>
  useMemo(() => {
    const wall = tex(256, 256, (g) => {
      g.fillStyle = "#4e4834";
      g.fillRect(0, 0, 256, 256);
      g.fillStyle = "#575038";
      for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) {
        const x = i * 64 + (j % 2) * 32 + 16, y = j * 64 + 16;
        g.beginPath(); g.moveTo(x, y - 12); g.lineTo(x + 9, y); g.lineTo(x, y + 12); g.lineTo(x - 9, y); g.fill();
      }
      g.fillStyle = "rgba(40,30,10,0.18)";
      for (let k = 0; k < 14; k++) { g.beginPath(); g.arc(Math.random() * 256, Math.random() * 256, 14 + Math.random() * 44, 0, 7); g.fill(); }
      // подтёки
      g.strokeStyle = "rgba(30,22,8,0.22)"; g.lineWidth = 5;
      for (let k = 0; k < 7; k++) { const x = Math.random() * 256, y = Math.random() * 120; g.beginPath(); g.moveTo(x, y); g.lineTo(x + Math.random() * 6 - 3, y + 60 + Math.random() * 90); g.stroke(); }
    }, [4, 3]);
    const floor = tex(512, 512, (g) => {
      for (let i = 0; i < 8; i++) {
        g.fillStyle = i % 2 ? "#5a4228" : "#634a2e";
        g.fillRect(i * 64, 0, 64, 512);
        g.fillStyle = "#3a2a18";
        g.fillRect(i * 64, 0, 3, 512);
        g.fillRect(i * 64, ((i * 137) % 512), 64, 3);
      }
      // пятна и затёртости
      for (let k = 0; k < 18; k++) {
        const x = Math.random() * 512, y = Math.random() * 512, r = 12 + Math.random() * 40;
        const gr = g.createRadialGradient(x, y, 0, x, y, r);
        gr.addColorStop(0, "rgba(20,14,6,0.35)"); gr.addColorStop(1, "rgba(20,14,6,0)");
        g.fillStyle = gr; g.fillRect(x - r, y - r, r * 2, r * 2);
      }
    }, [3, 5]);
    const carpet = tex(512, 340, (g) => {
      g.fillStyle = "#7a2626"; g.fillRect(0, 0, 512, 340);
      g.strokeStyle = "#c9a24a"; g.lineWidth = 8; g.strokeRect(18, 18, 476, 304);
      g.strokeStyle = "#3a5a6a"; g.lineWidth = 10; g.strokeRect(36, 36, 440, 268);
      const dia = (k: number, f: string, s: string) => { g.beginPath(); g.moveTo(256, 170 - 130 * k); g.lineTo(256 + 200 * k, 170); g.lineTo(256, 170 + 130 * k); g.lineTo(256 - 200 * k, 170); g.closePath(); g.fillStyle = f; g.fill(); g.strokeStyle = s; g.lineWidth = 6; g.stroke(); };
      dia(1, "#3a5a6a", "#c9a24a"); dia(0.65, "#7a2626", "#e3c87a"); dia(0.3, "#c9a24a", LINE);
      g.fillStyle = "#e3c87a";
      [[90, 80], [422, 80], [90, 260], [422, 260]].forEach(([x, y]) => { g.beginPath(); g.moveTo(x, y - 18); g.lineTo(x + 18, y); g.lineTo(x, y + 18); g.lineTo(x - 18, y); g.fill(); });
    });
    const rug = tex(256, 256, (g) => {
      g.fillStyle = "#5a2a2a"; g.beginPath(); g.arc(128, 128, 126, 0, 7); g.fill();
      g.strokeStyle = "#c9a24a"; g.lineWidth = 6; g.beginPath(); g.arc(128, 128, 100, 0, 7); g.stroke();
      g.beginPath(); g.arc(128, 128, 60, 0, 7); g.stroke();
    });
    const night = tex(256, 256, (g) => paintStreet(g, 256, 256));
    const code = tex(128, 96, (g) => {
      g.fillStyle = "#173a2a"; g.fillRect(0, 0, 128, 96);
      g.fillStyle = "#5ad45a"; for (let i = 0; i < 6; i++) g.fillRect(10, 10 + i * 13, 30 + ((i * 37) % 70), 5);
    });
    return { wall, floor, carpet, rug, night, code };
  }, []);

const Scene = ({ light, view, door, ward, tree = -1 }: { light: number; view?: View; door: number; ward: number; tree?: number }) => {
  const T = useTextures();
  const midZ = (RZ0 + RZ1) / 2, depth = RZ1 - RZ0;
  return (
    <>
      <CamRig cfg={CAM} view={view} />
      <color attach="background" args={["#0c0b08"]} />
      <hemisphereLight args={["#ffe2b0", "#1a120a", 0.05 + 0.11 * light]} />
      <ambientLight intensity={0.04} color="#ffd9a0" />
      {/* лампа под абажуром — тёплый мягкий свет */}
      <pointLight position={[0.2, 2.25, -0.4]} intensity={5 * light} distance={6} decay={1.8} color="#e6b45c" castShadow shadow-mapSize={[1024, 1024]} shadow-radius={6} shadow-bias={-0.002} />
      {/* холодный лунный из окна + зелёный от монитора */}
      <pointLight position={[0.35, 1.6, RZ0 + 0.4]} intensity={0.8} distance={4} color="#8aa8ff" />
      <pointLight position={[0.45, 1.1, RZ0 + 0.8]} intensity={0.9} distance={2.2} color="#7ae07a" />

      {/* пол, потолок, стены */}
      <Plane p={[0, 0, midZ]} s={[RW * 2, depth]} rot={[-Math.PI / 2, 0, 0]} c="#ffffff" map={T.floor} />
      <Plane p={[0, RH, midZ]} s={[RW * 2, depth]} rot={[Math.PI / 2, 0, 0]} c="#4a4434" />
      <Plane p={[0, RH / 2, RZ0]} s={[RW * 2, RH]} c="#ffffff" map={T.wall} />
      <Plane p={[-RW, RH / 2, midZ]} s={[depth, RH]} rot={[0, Math.PI / 2, 0]} c="#e8e0d0" map={T.wall} />
      <Plane p={[RW, RH / 2, midZ]} s={[depth, RH]} rot={[0, -Math.PI / 2, 0]} c="#e0d8c8" map={T.wall} />
      {/* плинтусы */}
      <Box p={[0, 0.05, RZ0 + 0.01]} s={[RW * 2, 0.1, 0.02]} c="#3a2a18" />
      <Box p={[-RW + 0.01, 0.05, midZ]} s={[0.02, 0.1, depth]} c="#3a2a18" />
      <Box p={[RW - 0.01, 0.05, midZ]} s={[0.02, 0.1, depth]} c="#3a2a18" />

      {/* круглый ковёр на полу */}
      <mesh position={[-0.15, 0.006, -0.4]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <circleGeometry args={[1.05, 48]} />
        <meshStandardMaterial map={T.rug} roughness={1} transparent />
      </mesh>

      <group position={[-0.15, 0, 0]}>
      {/* окно на задней стене по центру: рама, ночь, шторы, подоконник, батарея */}
      <Plane p={[0.35, 1.55, RZ0 + 0.01]} s={[1.3, 1.3]} c="#000000" emap={T.night} emissive="#ffffff" ei={0.85} />
      <Box p={[0.35, 2.22, RZ0 + 0.04]} s={[1.42, 0.08, 0.08]} c="#d8d2c0" />
      <Box p={[0.35, 0.88, RZ0 + 0.04]} s={[1.42, 0.08, 0.08]} c="#d8d2c0" />
      <Box p={[-0.32, 1.55, RZ0 + 0.04]} s={[0.08, 1.42, 0.08]} c="#d8d2c0" />
      <Box p={[1.02, 1.55, RZ0 + 0.04]} s={[0.08, 1.42, 0.08]} c="#d8d2c0" />
      <Box p={[0.35, 1.55, RZ0 + 0.04]} s={[0.05, 1.3, 0.05]} c="#d8d2c0" />
      <Box p={[0.35, 0.82, RZ0 + 0.13]} s={[1.6, 0.05, 0.26]} c="#e0dccc" />
      <Box p={[-0.47, 1.4, RZ0 + 0.12]} s={[0.36, 1.9, 0.08]} c="#8a5a46" />
      <Box p={[1.17, 1.4, RZ0 + 0.12]} s={[0.36, 1.9, 0.08]} c="#8a5a46" />
      <Box p={[0.35, 2.42, RZ0 + 0.1]} s={[2.2, 0.04, 0.04]} c="#3a3020" />

      {/* стол с компом под окном + стул */}
      <Box p={[0.35, 0.74, RZ0 + 0.45]} s={[1.5, 0.05, 0.7]} c="#7a6444" />
      <Box p={[-0.35, 0.36, RZ0 + 0.45]} s={[0.05, 0.72, 0.64]} c="#5a4630" />
      <Box p={[1.05, 0.36, RZ0 + 0.45]} s={[0.05, 0.72, 0.64]} c="#5a4630" />
      <Box p={[0.82, 0.3, RZ0 + 0.45]} s={[0.22, 0.46, 0.5]} c="#c9c3ad" />
      <Box p={[0.3, 1.08, RZ0 + 0.3]} s={[0.66, 0.5, 0.08]} c="#c9c3ad" />
      <Plane p={[0.3, 1.08, RZ0 + 0.35]} s={[0.58, 0.42]} c="#ffffff" map={T.code} emissive="#5ad45a" ei={0.5} />
      <Box p={[0.3, 0.8, RZ0 + 0.32]} s={[0.12, 0.1, 0.1]} c="#a8a28c" />
      <Box p={[0.3, 0.78, RZ0 + 0.6]} s={[0.5, 0.025, 0.16]} c="#d8d2c4" />
      <Box p={[-0.2, 0.34, RZ0 + 1.1]} s={[0.46, 0.06, 0.44]} c="#2a2a32" />
      <Box p={[-0.2, 0.64, RZ0 + 1.32]} s={[0.46, 0.56, 0.06]} c="#2a2a32" />
      <Box p={[-0.2, 0.16, RZ0 + 1.1]} s={[0.06, 0.32, 0.06]} c="#16120e" />

      </group>
      {/* дверь из коридора на правой стене (подальше от окна): открывается, из коридора бьёт тёплый свет */}
      <group position={[RW - 0.012, 0, -2.55]} rotation={[0, -Math.PI / 2, 0]}>
        <Plane p={[0, 1.02, 0]} s={[0.82, 2.04]} c="#ffe0a8" emissive="#ffd890" ei={1.4 * door} />
        <Box p={[0, 2.08, 0.03]} s={[0.96, 0.08, 0.06]} c="#5a4026" />
        <Box p={[-0.45, 1.04, 0.03]} s={[0.06, 2.1, 0.06]} c="#5a4026" />
        <Box p={[0.45, 1.04, 0.03]} s={[0.06, 2.1, 0.06]} c="#5a4026" />
        <group position={[0.41, 0, 0.04]} rotation={[0, door * 1.75, 0]}>
          <Box p={[-0.41, 1.02, 0]} s={[0.82, 2.04, 0.05]} c="#6b4426" />
          <Box p={[-0.72, 1.0, 0.04]} s={[0.05, 0.05, 0.08]} c="#c9a24a" />
          <Box p={[-0.41, 1.5, 0.03]} s={[0.6, 0.6, 0.01]} c="#5a3820" />
          <Box p={[-0.41, 0.6, 0.03]} s={[0.6, 0.6, 0.01]} c="#5a3820" />
        </group>
      </group>
      <pointLight position={[RW - 0.6, 1.6, -2.55]} intensity={3.2 * door} distance={4.5} decay={1.6} color="#ffd890" />
      <group position={[RW - 2, 0, -1.5]}>
      {/* кровать вдоль правой стены ближе к нам: каркас, матрас, одеяло, подушка, спинка */}
      <Box p={[1.5, 0.11, 0.7]} s={[1.0, 0.22, 2.0]} c="#5a3c22" />
      <Box p={[1.5, 0.27, 0.7]} s={[0.96, 0.1, 1.96]} c="#e4ddc9" />
      <Box p={[1.48, 0.335, 0.92]} s={[1.02, 0.04, 1.5]} c="#3a6a8a" />
      <Box p={[0.99, 0.2, 0.92]} s={[0.02, 0.28, 1.5]} c="#2e5672" />
      <Box p={[1.55, 0.37, -0.1]} s={[0.7, 0.1, 0.34]} c="#f6f2e6" />
      <Box p={[1.5, 0.5, -0.32]} s={[1.0, 1.0, 0.06]} c="#5a3c22" />
      {/* большой ковёр на правой стене над кроватью */}
      <Plane p={[1.98, 1.45, 0.6]} s={[2.6, 1.68]} rot={[0, -Math.PI / 2, 0]} c="#ffffff" map={T.carpet} e />

      </group>
      <group position={[0.06, 0, 0]} scale={[0.8, 1, 1]}>
      {/* шкаф Валеры на задней стене слева: дверца распахнута к стене, внутри темно и вешалки */}
      <Box p={[-1.45, 1.1, RZ0 + 0.3]} s={[1.0, 2.2, 0.6]} c="#5a4026" />
      <Box p={[-1.45, 1.08, RZ0 + 0.61]} s={[0.86, 2.0, 0.02]} c="#050404" e={false} />
      {[["#7a3a3a", -1.78], ["#3a5a7a", -1.56], ["#6a6a3a", -1.34], ["#4a4a4a", -1.12]].map(([col, x], i) => (
        <Box key={i} p={[x as number, 1.45, RZ0 + 0.66]} s={[0.17, 0.75, 0.06]} c={col as string} />
      ))}
      {/* дверца шкафа на петле у левого края: ward 0 — закрыта, 1 — распахнута к стене */}
      <group position={[-1.88, 0, RZ0 + 0.63]} rotation={[0, -ward * 1.5, 0]}>
        <Box p={[0.43, 1.1, 0]} s={[0.86, 2.1, 0.04]} c="#6b4e2e" />
        <Box p={[0.78, 1.1, 0.04]} s={[0.04, 0.12, 0.05]} c="#c9a24a" />
      </group>

      </group>
      {/* бардак: смятые бумажки, носки, коробка от пиццы, бутылки, тарелки на столе */}
      {[[0.95, -2.0], [1.15, -1.75], [-1.2, -0.3], [0.75, 0.6], [-0.95, 1.2]].map(([x, z], i) => (
        <mesh key={`p${i}`} position={[x, 0.035, z]} rotation={[i, i * 2, 0]}>
          <icosahedronGeometry args={[0.045, 0]} />
          <meshStandardMaterial color="#d8d0bc" flatShading />
        </mesh>
      ))}
      <Box p={[0.4, 0.012, -0.25]} s={[0.22, 0.02, 0.08]} c="#8a8a8a" />
      <Box p={[0.5, 0.012, -0.12]} s={[0.08, 0.02, 0.2]} c="#3a3a4a" />
      <group position={[-1.2, 0, 0.9]} rotation={[0, 0.4, 0]}>
        <Box p={[0, 0.025, 0]} s={[0.36, 0.05, 0.36]} c="#b8915a" />
        <Box p={[0, 0.16, -0.17]} s={[0.36, 0.3, 0.02]} c="#c8a46a" />
      </group>
      {[[1.25, -2.2, "#2f6a3a"], [1.32, -2.05, "#6a4a1a"], [-0.95, 0.5, "#2f6a3a"]].map(([x, z, c], i) => (
        <mesh key={`b${i}`} position={[x as number, i === 2 ? 0.04 : 0.14, z as number]} rotation={[0, 0, i === 2 ? Math.PI / 2 : 0]}>
          <cylinderGeometry args={[0.035, 0.04, 0.28, 12]} />
          <meshStandardMaterial color={c as string} roughness={0.3} />
        </mesh>
      ))}
      <group position={[0.7, 0.78, RZ0 + 0.55]}>
        <mesh><cylinderGeometry args={[0.11, 0.09, 0.02, 20]} /><meshStandardMaterial color="#d8d4c8" /></mesh>
        <mesh position={[0.02, 0.025, 0]}><cylinderGeometry args={[0.1, 0.08, 0.02, 20]} /><meshStandardMaterial color="#c8c4b6" /></mesh>
        <Box p={[0.12, 0.06, 0.05]} s={[0.06, 0.1, 0.06]} c="#7a2a2a" />
      </group>
      {[[-0.3, 1.4, 1.0], [0.6, -1.6, 0.7], [-0.6, 0.2, 0.55]].map(([x, z, r], i) => (
        <mesh key={`s${i}`} position={[x, 0.004, z]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[0.18 * r, 20]} />
          <meshBasicMaterial color="#120c04" transparent opacity={0.35} />
        </mesh>
      ))}
      {/* новогодняя ёлка в правом дальнем углу (перед дверью): ярусы, шары, мигающая гирлянда, звезда */}
      {tree >= 0 && (
        <group position={[1.08, 0, -2.5]}>
          <Box p={[0, 0.12, 0]} s={[0.3, 0.24, 0.3]} c="#8a2a22" />
          <mesh position={[0, 0.32, 0]}><cylinderGeometry args={[0.05, 0.06, 0.2, 10]} /><meshStandardMaterial color="#4a2e16" /></mesh>
          {[[0.62, 0.52, 0.7], [1.05, 0.42, 0.6], [1.42, 0.31, 0.5], [1.74, 0.2, 0.4]].map(([y, r, h], i) => (
            <mesh key={i} position={[0, y, 0]} castShadow><coneGeometry args={[r, h, 18]} /><meshStandardMaterial color={i % 2 ? "#1f6b34" : "#25803e"} roughness={0.9} /></mesh>
          ))}
          {Array.from({ length: 16 }, (_, i) => {
            const y = 0.5 + (i % 8) * 0.17, r = 0.5 - (y - 0.4) * 0.3, a = i * 2.3;
            return <mesh key={`b${i}`} position={[Math.cos(a) * r, y, Math.sin(a) * r]}><sphereGeometry args={[0.045, 12, 10]} /><meshStandardMaterial color={i % 2 ? "#c81e1e" : "#d8a82a"} metalness={0.6} roughness={0.3} /></mesh>;
          })}
          {Array.from({ length: 30 }, (_, i) => {
            const y = 0.42 + i * 0.048, r = Math.max(0.06, 0.53 - (y - 0.35) * 0.32), a = i * 1.1;
            const on = Math.sin(tree * 6 + i * 1.7) > -0.2;
            return <mesh key={`l${i}`} position={[Math.cos(a) * r, y, Math.sin(a) * r]}><sphereGeometry args={[0.018, 8, 6]} /><meshBasicMaterial color={on ? ["#ffd65a", "#ff6a4a", "#6ad0ff"][i % 3] : "#3a3020"} /></mesh>;
          })}
          <mesh position={[0, 2.0, 0]}><octahedronGeometry args={[0.09, 0]} /><meshBasicMaterial color="#ffe070" /></mesh>
          <pointLight position={[0.3, 1.2, 0.5]} intensity={1.4 + Math.sin(tree * 6) * 0.4} distance={2.4} decay={1.6} color="#ffb860" />
        </group>
      )}
      {/* абажур */}
      <Box p={[0.2, 2.6, -0.4]} s={[0.02, 0.2, 0.02]} c="#16120e" />
      <mesh position={[0.2, 2.42, -0.4]}>
        <cylinderGeometry args={[0.12, 0.3, 0.2, 24, 1, true]} />
        <meshStandardMaterial color="#5a6a4a" side={THREE.DoubleSide} emissive="#ffd08a" emissiveIntensity={0.15} />
      </mesh>
      <mesh position={[0.2, 2.33, -0.4]}>
        <sphereGeometry args={[0.07, 16, 12]} />
        <meshBasicMaterial color={light > 0.5 ? "#fff0c0" : "#3a3428"} />
      </mesh>
    </>
  );
};

export const Room3D = ({ light = 1, view, door = 0, ward = 1, tree = -1 }: { light?: number; view?: View; door?: number; ward?: number; tree?: number }) => (
  <ThreeCanvas width={W} height={H} shadows="soft" dpr={1} gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 0.78, preserveDrawingBuffer: true }}>
    <Scene light={light} view={view} door={door} ward={ward} tree={tree} />
  </ThreeCanvas>
);
