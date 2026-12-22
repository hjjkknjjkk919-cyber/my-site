"""Рендер механики s2d02 кусками параллельно: python3 fast_render.py s2d02_climb.py out/s2d02/m10_climb.mp4 11,18,22
Границы (сек) — внутри игры, раньше финала. Каждый кусок — свой процесс (симуляция одинаковая), склейка без перекодирования."""
import os, subprocess, sys
import camcheck                                                       # камера с ошибкой — рендер не начинаем
if camcheck.main([k for k, m in camcheck.MODS.items() if m + ".py" == os.path.basename(sys.argv[1])]): sys.exit("камера не прошла проверку")
mod, out, cuts = sys.argv[1], sys.argv[2], [0.0] + [float(v) for v in sys.argv[3].split(",")]
env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"); ps = []
for a, b in zip(cuts, cuts[1:] + [None]): ps.append(subprocess.Popen([sys.executable, mod, "render", out, "30"], env=dict(env, SEG=f"{a},{'' if b is None else b}")))
if any([p.wait() for p in ps]): sys.exit("segment failed")
segs = [f"{out}.seg{round(a * 30):05d}.mp4" for a in cuts]; lst = out + ".segs.txt"
open(lst, "w").write("".join(f"file '{os.path.abspath(s)}'\n" for s in segs))
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out + ".v.mp4"], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", out + ".v.mp4", "-i", out + ".wav", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out], check=True)
for s in segs + [lst]: os.remove(s)
print(out)
