"""10-секундный тест 9D-звука: шарик летает слева направо, бьётся о стенки (калимба + бульки),
делится (каскады), в конце большой каскад. Чёрный экран с точками — сверять глазами, откуда звук.
Запуск: python3 test_audio9d.py [out.mp4]"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
import audio9d as A

OUT = sys.argv[1] if len(sys.argv) > 1 else "out/s2d02/test_audio9d.mp4"
SEC, FPS, Wd, Hd = 10.0, 30, 640, 360
rng = np.random.default_rng(3)
balls = [[-0.9, 0.0, -1.7, 1.0, 1.0]]                         # x, y, vx, vy, размер (1 = большой)
ev = []; frames = []; dt = 1 / 240
splits = {3.0: 2, 5.5: 4, 7.5: 8}; done = set()
for i in range(int(SEC / dt)):
    t = i * dt
    for ts, k in splits.items():
        if t >= ts and ts not in done:
            done.add(ts); new = []
            for b in balls:
                for _ in range(2):
                    a = rng.uniform(0, 2 * np.pi); sp = np.hypot(b[2], b[3]) * 1.05
                    new.append([b[0], b[1], np.cos(a) * sp, np.sin(a) * sp, b[4] * 0.8])
                ev.append((t, "cascade", b[0], 0.1, 0.5))
            balls = new
    if abs(t - 9.0) < dt / 2: ev.append((t, "cascade", 0.0, 0.0, 1.0)); ev.append((t + 0.15, "cascade", -0.6, 0.2, 0.7)); ev.append((t + 0.3, "cascade", 0.6, 0.2, 0.7))
    for b in balls:
        b[0] += b[2] * dt; b[1] += b[3] * dt
        for ax, lim in ((0, 0.92), (1, 0.85)):
            if abs(b[ax]) > lim:
                b[ax] = np.sign(b[ax]) * lim; b[ax + 2] *= -1
                p = float(np.clip(1.2 - b[4], 0, 1) * 0.7 + rng.uniform(0, 0.3))      # меньше шарик → выше нота
                ev.append((t, "hit", b[0], 0.15, p))
                if rng.random() < 0.45: ev.append((t + 0.02, "bubble", b[0], 0.15, rng.uniform(0, 1)))
    if i % (240 // FPS) == 0: frames.append([(b[0], b[1], b[4]) for b in balls])

st = A.mix(SEC, ev)
wav = OUT.replace(".mp4", ".wav"); A.write_wav(wav, st)
ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{Wd}x{Hd}", "-r", str(FPS), "-i", "-",
                       "-i", wav, "-c:v", "libx264", "-crf", "28", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", OUT], stdin=subprocess.PIPE)
for fr in frames[: int(SEC * FPS)]:
    im = Image.new("RGB", (Wd, Hd)); d = ImageDraw.Draw(im)
    d.rectangle((Wd * 0.04, Hd * 0.075, Wd * 0.96, Hd * 0.925), outline=(60, 60, 80), width=2)
    for x, y, s in fr:
        cx, cy, r = Wd / 2 + x * Wd * 0.46, Hd / 2 + y * Hd * 0.425, 4 + 8 * s
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(140, 200, 255))
    d.text((10, 6), "L", fill=(200, 200, 200)); d.text((Wd - 18, 6), "R", fill=(200, 200, 200))
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait(); print(OUT, len(ev), "events")
