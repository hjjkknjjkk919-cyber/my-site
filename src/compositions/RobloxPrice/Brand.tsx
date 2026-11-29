import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { R6, type V3 } from "./R6";
import { Burst, FlyingBills, Lights, Penthouse, Street } from "./world";
import { fIt, fNorm } from "./RobloxPrice";

/* ══ Брендинг канала: ава 1080×1080, баннер YouTube 2560×1440 (безопасная зона 1546×423), обложка 1080×1920 (TikTok/Reels) ══ */
export type BrandProps = { name: string; tagline: string };
export const BRAND_DEFAULT: BrandProps = { name: "ROBLOX ИСТОРИИ", tagline: "КОРОТКИЕ ИСТОРИИ ИЗ РОБЛОКСА" };

const useFonts = () => {
  const [h] = useState(() => delayRender("fonts"));
  const [ok, setOk] = useState(false);
  useEffect(() => {
    Promise.all([fNorm.waitUntilDone(), fIt.waitUntilDone(), document.fonts.load(`900 120px ${fNorm.fontFamily}`)]).then(() => {
      setOk(true);
      continueRender(h);
    });
  }, [h]);
  return ok;
};

const Cam = ({ p, l, fov }: { p: V3; l: V3; fov: number }) => {
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  cam.fov = fov;
  cam.near = 0.1;
  cam.far = 1500;
  cam.updateProjectionMatrix();
  cam.position.set(...p);
  cam.lookAt(...l);
  return null;
};

const GL = { antialias: true, alpha: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: 1.1, preserveDrawingBuffer: true };
const title = (size: number, color = "#fff", stroke = 16): React.CSSProperties => ({
  fontFamily: fIt.fontFamily,
  fontStyle: "italic",
  fontWeight: 900,
  fontSize: size,
  lineHeight: 0.95,
  color,
  WebkitTextStroke: `${stroke}px #000`,
  paintOrder: "stroke fill",
  textShadow: `0 ${stroke * 0.7}px 0 #000, 0 0 ${stroke * 3}px rgba(0,0,0,.45)`,
  textTransform: "uppercase",
  whiteSpace: "nowrap",
});

/* ── Аватар: голова + плечи, лицо читается в круге ── */
export const RbxAvatar = () => {
  const ok = useFonts();
  return (
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 42%, #2ef2ff 0%, #0aa8c9 38%, #10204a 78%, #070b1a 100%)" }}>
      {/* лучи */}
      <AbsoluteFill style={{ background: "repeating-conic-gradient(from 0deg at 50% 45%, rgba(255,255,255,.10) 0deg 9deg, rgba(255,255,255,0) 9deg 22deg)" }} />
      {ok && (
        <ThreeCanvas width={1080} height={1080} shadows dpr={1} gl={GL}>
          <Lights kind="bank" noBg />
          <pointLight position={[-4, 7, 5]} color="#00F0FF" intensity={50} distance={20} />
          <pointLight position={[4, 6, 4]} color="#ffc93c" intensity={40} distance={20} />
          <Cam p={[0.5, 5.0, 6.4]} l={[0, 4.9, 0]} fov={40} />
          <R6 hero skin="hustle" face="smug" pos={[0, 0, 0]} rot={0.12} head={[0.02, -0.08]} armL={[0.9, 0.15]} phone="market" frame={20} />
        </ThreeCanvas>
      )}
    </AbsoluteFill>
  );
};

/* ── Баннер YouTube: текст и герой внутри безопасной зоны 1546×423 по центру ── */
export const RbxBanner = ({ name, tagline }: BrandProps) => {
  const ok = useFonts();
  return (
    <AbsoluteFill style={{ background: "#ff9a5c" }}>
      {ok && (
        <ThreeCanvas width={2560} height={1440} shadows dpr={1} gl={{ ...GL, alpha: false }}>
          <Lights kind="sunset" />
          <Penthouse />
          <Cam p={[0, 5.0, 15]} l={[-0.6, 5.0, 0]} fov={34} />
          <R6 hero skin="boss" face="rich_eyes" pos={[2.9, 0, 0]} rot={-0.35} armL={[0.25, 0.6]} armR={[0.25, 0.6]} frame={40} tag={{ text: "$999,999,999", st: "gold", frame: 0, scale: 0.9 }} />
          <R6 hero skin="broke" face="tired" pos={[6.2, 0, -3]} rot={-0.6} frame={10} tag={{ text: "$0.99", st: "red", frame: 0, scale: 0.8 }} />
          <FlyingBills f={30} n={30} r={5} center={[4, 0, -2]} />
        </ThreeCanvas>
      )}
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,.15) 45%, rgba(0,0,0,0) 70%)" }} />
      {/* безопасная зона: x 507..2053, y 508..931 */}
      <div style={{ position: "absolute", left: 560, top: 540, width: 1000, display: "flex", flexDirection: "column", gap: 26 }}>
        <div style={{ ...title(116, "#FFD700", 16) }}>{name}</div>
        <div style={{ ...title(50, "#00E5FF", 9) }}>{tagline}</div>
        <div style={{ display: "flex", gap: 18, marginTop: 6 }}>
          {["$0.99", "→", "$999,999,999"].map((t, i) => (
            <div key={i} style={{ fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: 48, color: i === 0 ? "#FF4B55" : i === 2 ? "#FFE27A" : "#fff", background: i === 1 ? "none" : "rgba(10,10,14,.8)", border: i === 1 ? "none" : `6px solid ${i === 0 ? "#FF2B3A" : "#FFC93C"}`, borderRadius: 18, padding: "2px 22px" }}>
              {t}
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

/* ── Вертикальная обложка (TikTok / Reels / закреп): герой в полный рост ── */
export const RbxCover = ({ name, tagline }: BrandProps) => {
  const ok = useFonts();
  return (
    <AbsoluteFill style={{ background: "#9fd2f5" }}>
      {ok && (
        <ThreeCanvas width={1080} height={1920} shadows dpr={1} gl={{ ...GL, alpha: false }}>
          <Lights kind="dusk" />
          <Street lampOn={0.7} />
          <Cam p={[0, 4.4, 12.5]} l={[0, 4.6, 0]} fov={46} />
          <R6 hero skin="hustle" face="scheming" pos={[0, 0, 0]} rot={0.15} armL={[0.9, 0.15]} phone="market" armR={[0.3, 0.4]} frame={20} tag={{ text: "ВЛАДЕЛЕЦ: САМ СЕБЕ", st: "cyan", frame: 0, scale: 0.6 }} />
          <Burst f={24} c="#00F0FF" n={45} center={[0, 3.2, 0]} />
        </ThreeCanvas>
      )}
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,.55) 0%, rgba(0,0,0,0) 26%, rgba(0,0,0,0) 70%, rgba(0,0,0,.6) 100%)" }} />
      <div style={{ position: "absolute", top: 150, left: 0, right: 0, display: "flex", flexDirection: "column", alignItems: "center", gap: 18 }}>
        <div style={{ ...title(90, "#FFD700", 14) }}>{name}</div>
        <div style={{ ...title(38, "#00E5FF", 8) }}>{tagline}</div>
      </div>
    </AbsoluteFill>
  );
};

