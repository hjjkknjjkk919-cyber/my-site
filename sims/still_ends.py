"""Не замерла ли последняя секунда сцен (правило: сцена обрывается в движении). Смотрит готовые куски sNN_master.mp4.
python3 still_ends.py out/s2d07 [s01g s19 …]   → сколько секунд в конце картинка почти стоит; больше 0,5 с — помечено"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

D = Path(sys.argv[1]); F = sys.argv[2:] or sorted(p.name[:-11] for p in D.glob("s*_master.mp4"))


def one(f):
    b = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-3.0", "-i", str(D / f"{f}_master.mp4"), "-vf", "crop=1300:1080:620:0,fps=20,scale=325:270", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(b, np.uint8).reshape(-1, 270, 325).astype(int); m = (np.abs(np.diff(a, axis=0)) > 12).sum((1, 2)); k = 0
    for v in m[::-1]:
        if v >= 25: break
        k += 1
    return f, k / 20, m


with ThreadPoolExecutor(3) as x: R = list(x.map(one, F))
for f, s, m in R: print(f"{f}: стоит в конце {s:.2f} с" + (" ← замерло" if s > .5 else ""), "| изменённых точек по четвертям секунды:", " ".join(str(int(m[j:j + 5].mean())) for j in range(0, len(m), 5)))
sys.exit(any(s > .5 for _, s, _ in R))
