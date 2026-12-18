"""Сборка ролика «лазерная пила + гибриды»: рендер механик (параллельно), склейка, концовка, главы, описание.
python3 build_lz.py [--only a,b] [--jobs 4] [--resume]"""
import argparse, subprocess, wave
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import laser_ep as L, build_s2d as BS

HERE = Path(__file__).parent; OUT = HERE / "out" / "lz"; SR = L.SR
ORDER = ["saw_wood", "saw_steel", "saw_final", "panes", "popcorn", "lavaice", "merge", "paint", "balloons", "blackhole", "sides",
         "domino", "rocket", "hotair", "cage", "sort", "maze", "pomegranate"]
TITLE = "Normal Saw vs LASER SAW: Can It Cut a DIAMOND? | Satisfying Physics"


def job(a):
    name, resume, audio = a
    if audio: return name, L.run(name, OUT, audio_only=True)
    if resume and (OUT / f"{name}.mp4").exists() and (OUT / f"{name}.wav").exists(): return name, None
    return name, L.run(name, OUT)


def pad(n, k):
    """Тихий фоновый аккорд (свой тон у каждой механики), чтобы между звуками не было мёртвой тишины."""
    t = np.arange(n) / SR; root = 110 * 2 ** ([0, 5, 7, 3, 10, 2, 8][k % 7] / 12)
    x = sum(np.sin(2 * np.pi * root * m * t + m) * a for m, a in ((1, 1), (1.5, 0.6), (2, 0.45), (3, 0.15)))
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t)
    env = np.clip(t / 0.6, 0, 1) * np.clip((t[-1] - t) / 0.6, 0, 1)
    return x * env * 0.03


def make_hook():
    """Хук 0–4.6 с: финальный рез радужного обсидиана (открытая петля), стоп-кадр и толстая надпись."""
    from PIL import Image, ImageDraw, ImageFont
    L.run("saw_final", OUT, audio_only=True); sim = L.LAST["saw_final"]
    s0 = [t for t, _ in sim.stamps][-3] + 1.3; a0, seg, hold = s0 + 1.2, 3.0, 1.6
    fb = "/usr/share/fonts/truetype/jetbrains-mono/JetBrainsMono-ExtraBold.ttf"; im = Image.new("RGBA", (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for txt, sz, y, col in (("CAN IT CUT DIAMOND?", 112, 150, (255, 214, 10)), ("ANSWER AT THE END", 60, 268, (255, 255, 255))):
        f = ImageFont.truetype(fb, sz); d.text((1110, y + 7), txt, font=f, anchor="mm", fill=(0, 0, 0, 200), stroke_width=sz // 18, stroke_fill=(0, 0, 0, 200))
        d.text((1110, y), txt, font=f, anchor="mm", fill=col + (255,), stroke_width=sz // 18, stroke_fill=(0, 0, 0, 255))
    im.save(OUT / "hook_text.png")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{a0:.3f}", "-t", f"{seg}", "-i", str(OUT / "saw_final.mp4"), "-loop", "1", "-i", str(OUT / "hook_text.png"),
                    "-filter_complex", f"[0:v]tpad=stop_mode=clone:stop_duration={hold}[v];[v][1:v]overlay=0:0:enable='gte(t,0.15)'[o]", "-map", "[o]",
                    "-t", f"{seg + hold}", "-r", "60", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", str(OUT / "hook.mp4")], check=True)
    with wave.open(str(OUT / "saw_final.wav")) as wf: x = np.frombuffer(wf.readframes(10 ** 9), np.int16).astype(float) / 32767
    a = x[int(a0 * SR): int((a0 + seg) * SR)]; n = int((seg + hold) * SR); out = np.zeros(n); out[:len(a)] = a
    tl = a[-int(0.4 * SR):]; k = len(a)
    for j in range(4): q = tl * (0.5 ** (j + 1)); i = k + j * len(tl); out[i:i + len(q)] += q[: n - i]   # хвост гула затухает
    b = L.snd("boom", 0) * 0.6; out[k:k + len(b)] += b[: n - k]
    BL_write(OUT / "hook.wav", out)


def BL_write(p, a):
    import build_long as BL; BL.write_wav(p, a)


def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--resume", action="store_true"); ap.add_argument("--audio", action="store_true"); a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True); names = a.only.split(",") if a.only else ["hook_diamond"] + ORDER
    big = {"saw_final": 0, "hook_diamond": 0, "blackhole": 1, "pomegranate": 2, "merge": 3}
    with Pool(a.jobs) as pool:
        for name, r in pool.imap_unordered(job, [(n, a.resume, a.audio) for n in sorted(names, key=lambda n: big.get(n, 9))]): print(name, r, flush=True)
    if a.only: return
    BS.render_end(10, OUT)
    parts = ["hook_diamond"] + ORDER + ["end"]; XF = 0.8
    clips = []                                                   # (имя, начало, конец) — срезаем свои затемнения, склеиваем наплывом
    for k, p in enumerate(parts):
        vd = dur(OUT / f"{p}.mp4"); s0 = 0.0 if k == 0 else 0.25; s1 = vd if p == "end" else vd - 0.3
        clips.append((p, s0, s1))
    # звук: те же отрезки, наплыв равной мощности
    out = np.zeros(0); starts = []
    for k, (p, s0, s1) in enumerate(clips):
        with wave.open(str(OUT / f"{p}.wav")) as wf: x = np.frombuffer(wf.readframes(10 ** 9), np.int16).astype(float) / 32767
        n_all = int(round(dur(OUT / f"{p}.mp4") * SR)); x = np.r_[x, np.zeros(max(0, n_all - len(x)))][:n_all]
        if p not in ("end", "hook_diamond"): x = x + pad(len(x), k)
        x = x[int(s0 * SR): int(s1 * SR)]
        if k == 0: starts.append(0.0); out = x; continue
        nx = int(XF * SR); starts.append(len(out) / SR - XF); u = np.linspace(0, 1, nx)
        head = out[:-nx]; mixz = out[-nx:] * np.cos(u * np.pi / 2) + x[:nx] * np.sin(u * np.pi / 2)
        out = np.r_[head, mixz, x[nx:]]
    BL_write(OUT / "all.wav", out)
    # видео: trim + xfade цепочкой
    args = ["ffmpeg", "-y", "-loglevel", "error"]
    for p, s0, s1 in clips: args += ["-i", str(OUT / f"{p}.mp4")]
    fc = []; acc = 0.0
    for k, (p, s0, s1) in enumerate(clips):
        fc.append(f"[{k}:v]trim=start={s0:.3f}:end={s1:.3f},setpts=PTS-STARTPTS,fps=60,format=yuv420p[v{k}]")
    last = "v0"; acc = clips[0][2] - clips[0][1]
    for k in range(1, len(clips)):
        off = acc - XF; fc.append(f"[{last}][v{k}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{k}]"); last = f"x{k}"
        acc = off + (clips[k][2] - clips[k][1])
    final = OUT / "lz01_long.mp4"
    args += ["-i", str(OUT / "all.wav"), "-filter_complex", ";".join(fc), "-map", f"[{last}]", "-map", f"{len(clips)}:a",
             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-maxrate", "14M", "-bufsize", "28M", "-pix_fmt", "yuv420p",
             "-af", "loudnorm=I=-17:TP=-2:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)]
    subprocess.run(args, check=True)
    secs = list(np.diff(starts + [acc]))
    st = np.array(starts + [acc]).astype(int)
    def q(n): return " ".join("".join(p if isinstance(p, str) else p[0] for p in line) for line in L.REG[n].q).replace("  ", " ")
    ch = "0:00 Can it cut a DIAMOND?\n" + "\n".join(f"{st[k + 1] // 60}:{st[k + 1] % 60:02d} {k + 1:02d} — {q(n)}" for k, n in enumerate(ORDER))
    desc = (f"{TITLE}\n\nA glowing red LASER SAW vs steel, titanium, wood, brick, gold, concrete, DIAMOND and rainbow obsidian — plus 15 more satisfying physics sims, "
            "each with its own sound: soft glass tinks, popcorn pops, bubble-wrap pops and a calm laser hum. Headphones on.\n"
            "Which material should the laser saw face next? Comment below 👇\n\n" + ch + f"\n{st[-2] // 60}:{st[-2] % 60:02d} end\n\n"
            "#satisfying #lasersaw #physicssimulation #oddlysatisfying #asmr #relaxing #satisfyingvideo #simulation #mochiversesims\n")
    (OUT / "description.txt").write_text(desc); print(final, f"{sum(secs):.1f}s")


if __name__ == "__main__":
    main()
