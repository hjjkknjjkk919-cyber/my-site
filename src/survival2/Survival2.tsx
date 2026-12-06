import React from "react";
import { AbsoluteFill, Img, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Audio } from "@remotion/media";
import SFX_RU from "./sfx_cues.json";
import SFX_EN from "./sfx_cues_en.json";
import MARKS_RU from "./word_marks.json";
import MARKS_EN from "./word_marks_en.json";
import { lang, setLang } from "./i18n";
import { S2_BEATS as BEATS_RU, S2_FRAMES } from "./beats";
import { S2_BEATS as BEATS_EN, S2_FRAMES as S2_FRAMES_EN } from "./beats_en";
type BeatT = { n: number; start: number; len: number; dur: number; badge: string; text: string; dark?: boolean };
type Cue = { file: string; start: number; len: number; vol: number; loop: boolean; duck: boolean };
type SfxPlan = { duck: number; total: number; voice: number[][]; cues: Cue[] };
/** Данные версии: рубли (ru) или доллары (en). */
const BEATS = (): readonly BeatT[] => (lang() === "en" ? BEATS_EN : BEATS_RU);
const SFXP = (): SfxPlan => (lang() === "en" ? SFX_EN : SFX_RU) as SfxPlan;
const MK = (): Record<string, number> => (lang() === "en" ? MARKS_EN : MARKS_RU) as Record<string, number>;
import { DarkSpotlightBg, NotebookPaperBg } from "../components/art/Backgrounds";
import { Subtitles, TopBadge, makeChunks, FONT } from "../components/art/UI";
import { P, seg } from "../components/art/common";
import * as S from "./scenes2";
import { Stamp } from "./fauna";
import { FaceDirection, type FaceDir } from "../components/art/Max";
export { S2_FRAMES };
const pad = (n: number) => String(n).padStart(2, "0");
const SCENES = [S.S1, S.S2, S.S3, S.S4, S.S5, S.S6, S.S7, S.S8, S.S9, S.S10, S.S11, S.S12, S.S13, S.S14, S.S15, S.S16];
const PAPER = new Set([4, 5, 8, 10, 12]);
/** Утверждённые длины битов (под которые нарисованы и утверждены картинки). После переозвучки (Сергей Лебедев)
 *  время сцены растягивается: sceneT = t · APPROVED_LEN / len — те же кадры, в том же порядке, чуть дольше. */
const APPROVED_LEN = [5.05, 4.43, 2.07, 8.99, 7.04, 7.62, 8.1, 9.37, 5.31, 10.81, 3.54, 12.63, 4.69, 3.78, 4.38, 5.07, 6.5];
/** Тетрадные листы (биты 4, 5, 8, 10, 12): 1–2 цельных листа по 3.5–5 с, без прыжков в лес.
 *  Каждый лист проигрывает отрезок «времени сцены» [t0, t1] утверждённой схемы — элементы появляются поэтапно. */
const SHEETS: Record<number, [number, number][]> = {
  4: [[3, 3.999], [7, 7.999]],                 // соль снова в крови → отказ почек
  5: [[0, 2.999], [3, 4.999]], // яма+водоросли+плёнка на берегу → схема (по ≈5 с)                             // солнечный дистиллятор (+200 МЛ)
  8: [[0, 0.999], [4, 5.999]],                 // древесные vs падаль → шаг 1–2
  10: [[0, 1.08], [5.405, 8.647]],             // тепло → в землю → рогатины, жерди, листья
  12: [[3.887, 4.857], [10.688, 11.657]],      // яд в желудке = белок → таймер 20 минут
};
/** Режиссура лица Макса по битам (<MaxFacialRig />). Времена — в секундах бита, переводятся во время сцены. */
const FACE: Record<number, (r: (sec: number) => number) => FaceDir> = {
  1: () => ({ expr: "determined", gaze: [0.5, -0.6] }),                                   // смотрит на уходящий катер (окно POV)
  2: () => ({ expr: "exhaustion", mouthState: "thirsty", gaze: [0.15, 1] }),              // вниз на бутылку
  3: (r) => ({ expr: "shock", mouthState: "shock_gasp", gaze: [0, 0], shockAt: r(0), flinchAt: [r(0)] }), // в камеру на «СТОП!»
  6: () => ({ expr: "pain", mouthState: "pain_clench", dart: [[0.2, 1], [-0.5, 0.3]] }),  // живот ↔ кнопка SOS
  7: () => ({ expr: "disgust", mouthState: "disgust", gaze: [0.1, 0.7] }),
  9: () => ({ expr: "exhaustion", mouthState: "exhausted" }),
  11: () => ({ expr: "determined", gaze: [0.2, 0.8] }),
  13: () => ({ expr: "exhaustion", mouthState: "exhausted", gaze: [0.1, 0.9] }),          // устало вниз на костёр
  14: (r) => ({ expr: "panic", mouthState: "pain_clench", shiver: 1, shockAt: r(MK()[14]), flinchAt: [r(MK()[14])] }), // гром
  15: (r) => ({ expr: "shock", mouthState: "shock_gasp", shockAt: r(MK()[15]), flinchAt: [r(MK()[15])] }),           // укус
  16: () => ({ expr: "panic", mouthState: "pain_clench", shiver: 1, dart: [[0.2, 1], [-0.5, 0.2]] }),       // рана ↔ SOS
};
const TONE: Record<number, "dawn" | "heat" | "fire" | "night" | "black"> = { 1: "dawn", 2: "heat", 3: "heat", 6: "heat", 7: "heat", 9: "fire", 11: "heat", 13: "fire", 14: "night", 15: "night", 16: "night", 17: "black" };
const Q_LINES = { ru: ["НАЖАТЬ КНОПКУ И", "ПОТЕРЯТЬ МИЛЛИОН", "ИЛИ ПЕРЕЖИТЬ УКУС ГАДЮКИ", "ДО УТРА БЕЗ ВРАЧЕЙ?"], en: ["PRESS THE BUTTON AND", "LOSE THE MILLION", "OR SURVIVE A VIPER BITE", "TILL MORNING, NO DOCTORS?"] };
/** Бит 17: глухой чёрный фон и СТАТИЧНЫЙ вопрос с первого кадра (без анимации по словам), плашка «ЧАСТЬ 2 — СКОРО». */
const Finale: React.FC = () => (
  <AbsoluteFill style={{ background: "#080A0D" }}>
    <div style={{ position: "absolute", left: 60, right: 60, top: 758, height: 224, display: "flex", flexDirection: "column", justifyContent: "center", textAlign: "center", fontFamily: FONT, fontWeight: 800, fontSize: 52, letterSpacing: -1, lineHeight: 1.08, color: P.white, textTransform: "uppercase" }}>
      {Q_LINES[lang()].map((l, i) => <div key={i} style={{ color: i === 1 ? P.red : P.white }}>{l}</div>)}
    </div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 1100, display: "flex", justifyContent: "center" }}>
      <div style={{ fontFamily: FONT, fontWeight: 800, fontSize: 44, color: P.white, background: "#14171C", border: `4px solid ${P.red}`, borderRadius: 12, padding: "10px 30px", letterSpacing: 2 }}>{lang() === "en" ? "PART 2 — " : "ЧАСТЬ 2 — "}<span style={{ color: P.red }}>{lang() === "en" ? "COMING SOON" : "СКОРО"}</span></div>
    </div>
  </AbsoluteFill>
);
const Beat: React.FC<{ i: number }> = ({ i }) => {
  const b = BEATS()[i];
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps, k = t / b.len;
  const n = b.n;
  const paper = PAPER.has(n);
  const Scene = n === 17 ? null : SCENES[i];
  const chunks = React.useMemo(() => makeChunks(b.text, b.dur), [b]);
  const sl = APPROVED_LEN[i];
  const sheets = SHEETS[n];
  const sd = sheets ? b.len / sheets.length : 0, si = sheets ? Math.min(sheets.length - 1, Math.floor(t / sd)) : 0, sp = sheets ? Math.min(1, (t - si * sd) / sd) : 0;
  const st = sheets ? sheets[si][0] + (sheets[si][1] - sheets[si][0]) * sp : (t * sl) / b.len;
  const slide = sheets ? 1 - Math.min(1, (t - si * sd) / 0.22) : 0; // перелистывание: лист въезжает за 0.22 с
  return (
    <AbsoluteFill>
      {n === 17 ? null : paper ? <NotebookPaperBg /> : <DarkSpotlightBg tone={TONE[n] ?? "heat"} t={t} />}
      {Scene && !sheets && <FaceDirection.Provider value={FACE[n] ? FACE[n]((sec) => (sec * sl) / b.len) : {}}><Scene t={st} k={k} len={sl} /></FaceDirection.Provider>}
      {Scene && sheets && <AbsoluteFill style={{ transform: `translateY(${(slide * slide * 40).toFixed(1)}px)`, opacity: 1 - 0.6 * slide * slide }}><Scene t={st} k={k} len={sl} /></AbsoluteFill>}
      {n === 5 && si === 1 && <svg viewBox="0 0 1080 1920" width={1080} height={1920} style={{ position: "absolute", inset: 0 }}><Stamp x={540} y={1180} text="+200 МЛ" ok k={seg(sp, 0.72, 0.85)} size={54} rot={-5} /></svg>}
      {n === 17 && <Finale />}
      {n !== 17 && <TopBadge text={b.badge} f={f} paper={paper} />}
      {n !== 17 && <Subtitles chunks={chunks} t={t} hotColor={P.red} />}
      <Audio src={staticFile(`audio/${lang() === "en" ? "survival2_en" : "survival2"}/b${pad(n)}.mp3`)} />
    </AbsoluteFill>
  );
};
/** Зерно 0.06 без feTurbulence: 4 заранее посчитанных кадра шума, смена каждые 2 кадра. */
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return <Img src={staticFile(`fx/grain_${Math.floor(f / 2) % 4}.png`)} style={{ position: "absolute", inset: 0, width: 1080, height: 1920, mixBlendMode: "overlay", opacity: 0.06 * 4 * 0.6, pointerEvents: "none" }} />;
};
/** Саунд-дизайн по плану scripts/build_sfx.py → sfx_cues.json: эмбиенты и SFX, −4 дБ (×0.63) пока звучит голос. */
const voiceK = (t: number) => {
  let k = 0;
  const SFX = SFXP();
  for (const [a, e] of SFX.voice) k = Math.max(k, Math.min(1, Math.max(0, (t - a + 0.08) / 0.08)) * Math.min(1, Math.max(0, (e + 0.08 - t) / 0.08)));
  return k;
};
const SfxLayer: React.FC = () => { const SFX = SFXP(); return (
  <>
    {SFX.cues.map((q, i) => {
      const from = Math.round(q.start * 30), dur = Math.max(1, Math.round(q.len * 30));
      return (
        <Sequence key={i} from={from} durationInFrames={dur}>
          <Audio src={staticFile(`sfx/${q.file}`)} loop={q.loop} volume={(fr) => {
            const out = Math.min(1, (dur - fr) / 4.5); // 0.15 с в конце реплики
            return Math.max(0, q.vol * out * (q.duck ? 1 - (1 - SFX.duck) * voiceK((from + fr) / 30) : 1));
          }} />
        </Sequence>
      );
    })}
  </>
); };
const Body: React.FC = () => {
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {BEATS().map((b, i) => (
        <Sequence key={b.n} from={Math.round(b.start * 30)} durationInFrames={Math.round(b.len * 30) + 1}>
          <Beat i={i} />
        </Sequence>
      ))}
      <Grain />
      <SfxLayer />
    </AbsoluteFill>
  );
};
export const Survival2: React.FC = () => { setLang("ru"); return <Body />; };
export const Survival2EN: React.FC = () => { setLang("en"); return <Body />; };
export { S2_FRAMES_EN };
