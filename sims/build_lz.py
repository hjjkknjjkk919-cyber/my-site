"""Сборка ролика «лазерная пила + гибриды»: рендер механик (параллельно), склейка, концовка, главы, описание.
python3 build_lz.py [--only a,b] [--jobs 4] [--resume]"""
import argparse, subprocess, wave
from multiprocessing import Pool
from pathlib import Path
import numpy as np
import laser_ep as L, build_s2d as BS

HERE = Path(__file__).parent; OUT = HERE / "out" / "lz"; SR = L.SR
ORDER = ["saw_glass", "panes", "popcorn", "lavaice", "merge", "paint", "balloons", "blackhole", "sides",
         "domino", "saw_wood", "rocket", "hotair", "cage", "sort", "maze", "pomegranate", "saw_final"]
TITLE = "Can the LASER SAW Cut EVERYTHING? 18 Satisfying Physics Simulations"


def job(a):
    name, resume = a
    if resume and (OUT / f"{name}.mp4").exists() and (OUT / f"{name}.wav").exists(): return name, None
    return name, L.run(name, OUT)


def pad(n, k):
    """Тихий фоновый аккорд (свой тон у каждой механики), чтобы между звуками не было мёртвой тишины."""
    t = np.arange(n) / SR; root = 110 * 2 ** ([0, 5, 7, 3, 10, 2, 8][k % 7] / 12)
    x = sum(np.sin(2 * np.pi * root * m * t + m) * a for m, a in ((1, 1), (1.5, 0.6), (2, 0.45), (3, 0.15)))
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t)
    env = np.clip(t / 0.6, 0, 1) * np.clip((t[-1] - t) / 0.6, 0, 1)
    return x * env * 0.045


def dur(p): return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--only"); ap.add_argument("--jobs", type=int, default=4); ap.add_argument("--resume", action="store_true"); a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True); names = a.only.split(",") if a.only else ORDER
    big = {"saw_final": 0, "blackhole": 1, "pomegranate": 2, "merge": 3}
    with Pool(a.jobs) as pool:
        for name, r in pool.imap_unordered(job, [(n, a.resume) for n in sorted(names, key=lambda n: big.get(n, 9))]): print(name, r, flush=True)
    if a.only: return
    BS.render_end(10, OUT)
    parts = ORDER + ["end"]; wav = []; secs = []
    for p in parts:
        with wave.open(str(OUT / f"{p}.wav")) as wf: x = np.frombuffer(wf.readframes(10 ** 9), np.int16)
        vd = dur(OUT / f"{p}.mp4"); n = int(round(vd * SR)); x = np.r_[x, np.zeros(max(0, n - len(x)), np.int16)][:n]
        if p != "end": x = np.clip(x + pad(n, len(secs)) * 32767, -32767, 32767).astype(np.int16)
        wav.append(x); secs.append(vd)
    (OUT / "list.txt").write_text("".join(f"file '{p}.mp4'\n" for p in parts))
    with wave.open(str(OUT / "all.wav"), "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(np.concatenate(wav).tobytes())
    final = OUT / "lz01_long.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(OUT / "list.txt"), "-i", str(OUT / "all.wav"), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)], check=True)
    st = np.r_[0, np.cumsum(secs)].astype(int)
    def q(n): return " ".join("".join(p if isinstance(p, str) else p[0] for p in line) for line in L.REG[n].q).replace("  ", " ")
    ch = "\n".join(f"{st[k] // 60}:{st[k] % 60:02d} {k + 1:02d} — {q(n)}" for k, n in enumerate(ORDER))
    desc = (f"{TITLE}\n\nA red LASER SAW vs glass, wood, brick, steel, gold, titanium, diamond and rainbow obsidian — plus 15 more satisfying physics sims, "
            "each with its own sound: glass tinks, popcorn pams, bubble-wrap pops and a laser hum. Headphones on.\n"
            "Which material should the laser saw face next? Comment below 👇\n\n" + ch + f"\n{st[-2] // 60}:{st[-2] % 60:02d} end\n\n"
            "#satisfying #lasersaw #physicssimulation #oddlysatisfying #asmr #relaxing #satisfyingvideo #simulation #mochiversesims\n")
    (OUT / "description.txt").write_text(desc); print(final, f"{sum(secs):.1f}s")


if __name__ == "__main__":
    main()
