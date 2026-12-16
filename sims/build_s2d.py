"""Длинный ролик в стиле S2DS: каждая механика через s2d.render → склейка, концовка, главы, описание, обложка.
Запуск: python3 build_s2d.py s2d01 [--only 3,5] [--jobs 3] [--resume]"""
import argparse, json, re, subprocess, wave
from multiprocessing import Pool
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import s2d, s2d_copy  # noqa: F401  (регистрирует копии в s2d.SIMS)
import build_long as BL
from engine import W, H, FPS

HERE = Path(__file__).parent; OUT = HERE / "out"; SR = s2d.SR


def entries(ep):
    out = []
    for k, s in enumerate(ep["sims"]):
        e = {"rule": s["rule"], "seed": s.get("seed", 1)}
        if s.get("shatter") and k: e["shatter_from"] = {"rule": ep["sims"][k - 1]["rule"], "seed": ep["sims"][k - 1].get("seed", 1)}
        out.append(e)
    return out


def job(a):
    num, entry, outdir, resume = a
    mp4, wav = outdir / f"sim{num:02d}.mp4", outdir / f"sim{num:02d}.wav"
    if resume and mp4.exists() and wav.exists():
        with wave.open(str(wav)) as wf: return num, wf.getnframes() / wf.getframerate(), None, None
    sec, val, tf = s2d.render(num, entry, outdir)
    return num, sec, val, tf


def render_end(sec, outdir):
    """Концовка 10 с под конечную заставку YouTube: тёмный фон, вопрос зрителю, наши шарики-моти."""
    ff = BL.ffmpeg_video(outdir / "end.mp4"); f1 = ImageFont.truetype(s2d.F_BOLD, 64); f2 = ImageFont.truetype(s2d.F_BOLD, 36)
    rng = np.random.default_rng(7); balls = [(rng.uniform(0, W), rng.uniform(-H, 0), rng.uniform(60, 160), int(rng.integers(1, 12)), int(rng.integers(18, 40))) for _ in range(60)]
    for fi in range(int(sec * FPS)):
        t = fi / FPS; im = Image.new("RGBA", (W, H), (0, 0, 0, 255)); im._blend = True; d = ImageDraw.Draw(im, "RGBA")
        for x, y, v, c, dd in balls:
            yy = (y + v * t) % (H + 80) - 40; im.alpha_composite(s2d.sprite(c, dd), (int(x), int(yy)))
        d = ImageDraw.Draw(im, "RGBA"); a = int(255 * min(1.0, t / 0.6, (sec - t) / 0.5))
        for txt, f, y, col in (("Which one was your favorite?", f1, 430, (255, 255, 255)), ("Comment the number below", f2, 520, (255, 214, 10)),
                               ("Mochiverse Sims", f2, 640, (150, 150, 160))):
            d.text((W / 2 - d.textlength(txt, font=f) / 2, y), txt, font=f, fill=col + (a,))
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    au = np.zeros(int(sec * SR))
    for k, m in enumerate((72, 76, 79, 84, 79, 76, 72)):
        n = s2d.note(m) * 0.5; i = int((0.4 + 0.42 * k) * SR); au[i:i + len(n)] += n[: len(au) - i]
    au *= np.clip((sec - np.arange(len(au)) / SR) / 1.5, 0, 1); BL.write_wav(outdir / "end.wav", au)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("episode"); ap.add_argument("--only"); ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--resume", action="store_true"); a = ap.parse_args()
    ep = json.loads((HERE / "episodes" / f"{a.episode}.json").read_text()); ents = entries(ep)
    outdir = OUT / a.episode; outdir.mkdir(parents=True, exist_ok=True)
    nums = [int(x) for x in a.only.split(",")] if a.only else list(range(1, len(ents) + 1))
    order = sorted(nums, key=lambda k: -{"s2star": 3, "s2waffle": 2, "s2jaws": 2}.get(ents[k - 1]["rule"], 1))   # долгие — первыми
    with Pool(a.jobs) as pool:
        res = pool.map(job, [(k, ents[k - 1], outdir, a.resume) for k in order], chunksize=1)
    for num, sec, val, tf in sorted(res): print(f"#{num:02d} {ents[num - 1]['rule']:12} {sec:6.1f} с  значение={val}  полный={tf}", flush=True)
    if a.only: return
    render_end(ep.get("endscreen_sec", 10), outdir)
    parts = [f"sim{k:02d}" for k in range(1, len(ents) + 1)] + ["end"]
    (outdir / "list.txt").write_text("".join(f"file '{p}.mp4'\n" for p in parts))
    secs = []; wav = []
    for p in parts:
        with wave.open(str(outdir / f"{p}.wav")) as wf: x = np.frombuffer(wf.readframes(10 ** 9), np.int16)
        vd = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(outdir / f"{p}.mp4")], capture_output=True, text=True).stdout)
        n = int(round(vd * SR)); x = np.r_[x, np.zeros(max(0, n - len(x)), np.int16)][:n]; wav.append(x); secs.append(vd)   # звук ровно по длине видео
    with wave.open(str(outdir / "all.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(np.concatenate(wav).tobytes())
    final = outdir / f"{a.episode}_long.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(outdir / "list.txt"), "-i", str(outdir / "all.wav"),
                    "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(final)], check=True)
    starts = np.r_[0, np.cumsum(secs)].astype(int)
    def q(rule):
        ls = ["".join(p if isinstance(p, str) else p[0] for p in line).replace("  ", " ").strip() for line in s2d.SIMS[rule].q]
        out = ls[0]
        for x in ls[1:]: out += (" " if x[:1].islower() or out[-1:] in ".?!" else ". ") + x      # «…в 2. Сможет ли…», но «FASTER until…»
        return out
    ch = [f"{starts[k] // 60}:{starts[k] % 60:02d} {k + 1:02d} — {q(e['rule'])}" for k, e in enumerate(ents)]
    end = f"{starts[len(ents)] // 60}:{starts[len(ents)] % 60:02d}"
    body = (f"{len(ents)} satisfying physics simulations — every one with its own rule, coded from scratch. Headphones on: every hit plays the next note.\n"
            "Which one was your favorite? Comment the number 👇  Got a rule you want to see? Write it below and it might be in the next video.\n\n"
            + "\n".join(ch) + f"\n{end} end\n\n#satisfying #simulation #physics #asmr #oddlysatisfying\n")
    (outdir / "description.txt").write_text(re.sub(r"(\w) ([.,?!])", r"\1\2", ep["title"] + "\n\n" + body)); print(final)


if __name__ == "__main__":
    main()
