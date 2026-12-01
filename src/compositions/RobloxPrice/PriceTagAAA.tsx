import React from "react";
import { AbsoluteFill, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import WORDS from "../../data/v4_words.json";
import LINES from "../../data/v4_lines.json";
import SHOTS from "../../data/aaa_shots.json";
import { fIt, fNorm } from "./RobloxPrice";
import { ProtonBurst, type ProtonPreset } from "./ProtonFx";

/* ══ «Ценник над головой» AAA: 3D-кадры — Blender (blender_pipeline/, по планам → public/price_aaa/shots/<id>.mp4),
   здесь — звук, экраны смартфона, двухстрочные субтитры с цветным ключевым словом, SFX-слова, частицы, финальная карточка. ══ */
const L = LINES as { starts: number[]; total: number };
export const AAA_FRAMES = Math.round(L.total * 30);
const B = [...L.starts.map((t, i) => (i === 0 ? 0 : Math.round(t * 30))), AAA_FRAMES];
type Shot = { id: string; line: number; k: number; g0: number; g1: number };
const SH = SHOTS as Shot[];
type Wd = { word: string; start: number; end: number; line: number };
const WL = WORDS as Wd[];
const CARD_AT = B[15] + 141;
const clean = (w: string) => w.replace(/[.,!?…:;«»"—]/g, "").replace(/-$/, "").toUpperCase();

/* ── субтитры: 2 строки по 2–4 слова, одно ключевое слово цветом (#FFD60A / #00F5D4 / #FF3B30) ── */
type Chunk = { words: Wd[]; f0: number; f1: number; key: number; color: string };
const KEYCOL = ["#FFD60A", "#00F5D4", "#FF3B30"];
const CHUNKS: Chunk[] = (() => {
  const out: Chunk[] = [];
  let cur: Wd[] = [];
  const flush = () => {
    if (!cur.length) return;
    let key = 0;
    let best = -1;
    cur.forEach((w, i) => {
      const t = clean(w.word);
      const sc = (/[0-9$]/.test(w.word) ? 100 : 0) + t.length;
      if (sc > best) {
        best = sc;
        key = i;
      }
    });
    out.push({ words: cur, f0: Math.round(cur[0].start * 30), f1: Math.round(cur[cur.length - 1].end * 30), key, color: KEYCOL[out.length % 3] });
    cur = [];
  };
  WL.forEach((w, i) => {
    cur.push(w);
    const next = WL[i + 1];
    const chars = cur.reduce((s, x) => s + clean(x.word).length + 1, 0);
    const endPunct = /[.!?…»]$/.test(w.word);
    if (!next || next.line !== w.line || cur.length >= 4 || chars > 22 || endPunct) flush();
  });
  return out;
})();

const Subs = ({ frame }: { frame: number }) => {
  if (frame >= CARD_AT) return null;
  const c = CHUNKS.find((x, i) => frame >= x.f0 && frame < (CHUNKS[i + 1]?.f0 ?? x.f1 + 12));
  if (!c) return null;
  const age = frame - c.f0;
  const sc = interpolate(age, [0, 3, 6], [0.82, 1.07, 1], { extrapolateRight: "clamp" });
  const ws = c.words.map((w) => clean(w.word));
  const half = Math.ceil(ws.length / 2);
  const lines = ws.length > 2 ? [ws.slice(0, half), ws.slice(half)] : [ws];
  let idx = 0;
  return (
    <div style={{ position: "absolute", left: 140, right: 140, top: 1320 - 110, display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${sc})` }}>
      {lines.map((ln, li) => (
        <div key={li} style={{ fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: 84, lineHeight: 1.08, color: "#fff", WebkitTextStroke: "14px #000", paintOrder: "stroke fill", textShadow: "0 8px 0 rgba(0,0,0,.85)", whiteSpace: "nowrap" }}>
          {ln.map((w, wi) => {
            const isKey = idx++ === c.key;
            return (
              <span key={wi} style={{ color: isKey ? c.color : "#fff" }}>
                {w}
                {wi < ln.length - 1 ? " " : ""}
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

/* ── экран смартфона поверх размытого кадра (планы 5_2–5_4 и 9_1–9_2) ── */
const Phone = ({ children, frame, from }: { children: React.ReactNode; frame: number; from: number }) => {
  const a = frame - from;
  const y = interpolate(a, [0, 8], [260, 0], { extrapolateRight: "clamp" });
  return (
    <div style={{ position: "absolute", left: 230, top: 260 + y, width: 620, height: 1180, borderRadius: 70, background: "#0b0f19", border: "16px solid #1b1f27", boxShadow: "0 40px 80px rgba(0,0,0,.6)", overflow: "hidden", fontFamily: fNorm.fontFamily, color: "#e8eefc" }}>
      <div style={{ position: "absolute", top: 18, left: 250, width: 120, height: 30, borderRadius: 15, background: "#000" }} />
      {children}
    </div>
  );
};
const RulesUI = ({ frame }: { frame: number }) => {
  const hl = interpolate(frame - (B[5] + 127), [0, 10], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <div style={{ padding: "90px 46px" }}>
      <div style={{ fontWeight: 900, fontSize: 52, color: "#FFD60A", marginBottom: 30 }}>ПРАВИЛА ГОРОДА</div>
      {["§1. Цена каждого видна всем.", "§2. Купить можно на улице.", "§3. Возврату не подлежит.", "§4. Сдачи нет.", "§5. Мелкий шрифт обязателен к прочтению."].map((t, i) => (
        <div key={i} style={{ fontSize: 30, opacity: 0.75, margin: "14px 0" }}>{t}</div>
      ))}
      <div style={{ marginTop: 40, padding: 26, borderRadius: 24, background: `rgba(255,214,10,${0.15 + hl * 0.75})`, color: hl > 0.5 ? "#111" : "#e8eefc", fontWeight: 900, fontSize: 40, lineHeight: 1.25, transform: `scale(${1 + hl * 0.04})` }}>
        Купить можно любого гражданина. Владелец сам назначает новую цену.
      </div>
    </div>
  );
};
const SliderUI = ({ frame }: { frame: number }) => {
  const k = interpolate(frame, [B[9] + 77, B[9] + 150], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const v = Math.round(Math.pow(10, k * 9));
  return (
    <div style={{ padding: "110px 46px", textAlign: "center" }}>
      <div style={{ fontWeight: 900, fontSize: 46, opacity: 0.8 }}>МОЙ ЦЕННИК</div>
      <div style={{ fontWeight: 900, fontSize: v > 99999999 ? 66 : 90, color: k > 0.98 ? "#FFD60A" : "#36E27A", margin: "60px 0", whiteSpace: "nowrap" }}>${v.toLocaleString("en-US")}</div>
      <div style={{ position: "relative", height: 16, borderRadius: 8, background: "#2a3142", margin: "40px 20px" }}>
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${k * 100}%`, borderRadius: 8, background: "linear-gradient(90deg,#36E27A,#FFD60A)" }} />
        <div style={{ position: "absolute", left: `calc(${k * 100}% - 34px)`, top: -26, width: 68, height: 68, borderRadius: 34, background: "#fff", boxShadow: "0 6px 18px rgba(0,0,0,.5)" }} />
      </div>
      <div style={{ marginTop: 120, padding: "26px 0", borderRadius: 30, background: "#36E27A", color: "#08130c", fontWeight: 900, fontSize: 46 }}>СОХРАНИТЬ</div>
    </div>
  );
};

/* ── SFX-слова, плашка терминала, частицы ── */
const FX: [number, string, string, number, number, number][] = [
  [B[7] + 0, "ПИК!", "#36E27A", 760, 520, -8],
  [B[8] + 12, "ВЖУХ!", "#00F5D4", 540, 480, 6],
  [B[12] + 60, "БЛИНГ!", "#FFD60A", 540, 470, -6],
  [B[14] + 3, "ТУК!", "#FFFFFF", 320, 520, -10],
  [B[14] + 9, "ТУК!", "#FFFFFF", 780, 600, 8],
  [B[14] + 15, "ТУК!", "#FFFFFF", 520, 420, -4],
];
const BURSTS: [number, ProtonPreset, number, number, number][] = [
  [B[8] + 12, "cyan", 540, 900, 50],
  [B[10] + 98, "sparks", 540, 900, 30],
  [B[10] + 102, "smoke", 540, 900, 60],
  [B[11] + 179, "money", 540, 0, 60],
  [B[12] + 60, "gold", 540, 880, 50],
  [B[14] + 128, "money", 540, 0, 42],
];
const Fx = ({ frame }: { frame: number }) => (
  <>
    {FX.map(([g, text, color, x, y, rot], k) => {
      const a = frame - g;
      if (a < 0 || a > 20) return null;
      const sc = interpolate(a, [0, 3, 6], [0.3, 1.25, 1], { extrapolateRight: "clamp" });
      const op = interpolate(a, [14, 20], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
      return (
        <div key={k} style={{ position: "absolute", left: x, top: y, transform: `translate(-50%,-50%) rotate(${rot}deg) scale(${sc})`, opacity: op, fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: 140, color, WebkitTextStroke: "16px #000", paintOrder: "stroke fill", textShadow: `0 10px 0 #000, 0 0 36px ${color}` }}>
          {text}
        </div>
      );
    })}
    {frame >= B[10] + 142 && frame < B[11] && (
      <div style={{ position: "absolute", left: 140, right: 140, top: 300, transform: `scale(${interpolate(frame - B[10] - 142, [0, 4, 7], [0.4, 1.06, 1], { extrapolateRight: "clamp" })})`, background: "rgba(25,6,8,.94)", border: "8px solid #FF3B30", borderRadius: 28, padding: "26px 30px", textAlign: "center", fontFamily: fNorm.fontFamily, color: "#fff", boxShadow: "0 0 50px rgba(255,40,40,.55)" }}>
        <div style={{ fontWeight: 900, fontSize: 54, color: "#FF3B30" }}>НЕДОСТАТОЧНО СРЕДСТВ</div>
        <div style={{ fontWeight: 900, fontSize: 64, marginTop: 10 }}>ПРОДАЙТЕ ПОЧКУ</div>
        <div style={{ fontWeight: 700, fontSize: 32, opacity: 0.8, marginTop: 6 }}>и повторите попытку</div>
      </div>
    )}
    {BURSTS.map(([g, p, x, y, d], k) => (
      <ProtonBurst key={k} frame={frame} start={g} preset={p} x={x} y={y} duration={d} />
    ))}
  </>
);

const Card = ({ frame }: { frame: number }) => {
  const f = frame - CARD_AT;
  const g = f < 8 ? (Math.floor(f / 2) % 2 ? 14 : -10) : 0;
  const sc = interpolate(f, [0, 5, 9], [1.8, 0.92, 1], { extrapolateRight: "clamp" });
  const q = WL.filter((w) => w.line === 15 && Math.round(w.start * 30) <= frame && Math.round(w.start * 30) >= CARD_AT - 3);
  return (
    <AbsoluteFill style={{ background: "#000", alignItems: "center" }}>
      <div style={{ position: "absolute", top: 640, transform: `translateX(${g}px) rotate(-6deg) scale(${sc})`, fontFamily: fNorm.fontFamily, fontWeight: 900, fontSize: 170, color: "#ff1a2a", border: "14px solid #ff1a2a", borderRadius: 30, padding: "4px 40px", textShadow: `${-g * 0.6}px 0 #00e5ff, 0 0 40px rgba(255,20,40,.7)` }}>ПРОДАНО</div>
      <div style={{ position: "absolute", top: 1000, left: 140, right: 140, textAlign: "center", fontFamily: fIt.fontFamily, fontStyle: "italic", fontWeight: 900, fontSize: 100, lineHeight: 1.12, color: "#ff2b3a", WebkitTextStroke: "10px #000", paintOrder: "stroke fill" }}>
        {q.map((w) => clean(w.word)).join(" ")}
        {q.length >= 4 ? "?" : ""}
      </div>
    </AbsoluteFill>
  );
};

export const PriceTagAAA = () => {
  const frame = useCurrentFrame();
  const shot = SH.find((s) => frame >= s.g0 && frame <= s.g1);
  const phoneRules = shot && ["5_2", "5_3", "5_4"].includes(shot.id);
  const phoneSlider = shot && ["9_1", "9_2"].includes(shot.id);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {SH.filter((s) => s.id !== "15_4").map((s) => (
        <Sequence key={s.id} from={s.g0} durationInFrames={s.g1 - s.g0 + 1}>
          <OffthreadVideo src={staticFile(`price_aaa/shots/${s.id}.mp4`)} muted />
        </Sequence>
      ))}
      {phoneRules && (
        <Phone frame={frame} from={SH.find((s) => s.id === "5_2")!.g0}>
          <RulesUI frame={frame} />
        </Phone>
      )}
      {phoneSlider && (
        <Phone frame={frame} from={SH.find((s) => s.id === "9_1")!.g0}>
          <SliderUI frame={frame} />
        </Phone>
      )}
      {frame >= CARD_AT && <Card frame={frame} />}
      <Fx frame={frame} />
      <Subs frame={frame} />
      <Audio src={staticFile("price_v4/audio_mix.wav")} />
    </AbsoluteFill>
  );
};
