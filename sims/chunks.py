"""Рендер одной сцены на всех ядрах без повторного счёта: главный процесс только считает физику и каждые n кадров отделяет копию себя —
копия рисует свой кусок и сжимает его, потом куски склеиваются без пересжатия. Всё, что копится от кадра к кадру (след клинка, место встречи
пары), главный процесс обязан обновлять и без рисования, иначе на границе куска будет скачок. Проверка этого: S2D_CH="60:12,450:12" рисует только
куски «начало:длина», S2D_MD5=файл пишет отпечаток каждого кадра — один и тот же кадр, нарисованный первым и десятым в куске, обязан совпасть."""
import hashlib, os, subprocess, sys
from pathlib import Path
import numpy as np

# цвет: матрица BT.709 и пометка о ней — иначе плеер покажет розовый и зелёный не теми, что на кадрах
ENC = ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", "15360"]
MASTER = [{"medium": "veryfast", "17": "11"}.get(q, q) for q in ENC]      # куски — почти без потерь и быстро: это исходник, до нормального размера готовый ролик ужимает shrink.py


def pipe(path, W, H, fps, enc=ENC): return subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", *enc, str(path)], stdin=subprocess.PIPE)


class Chunks:
    def __init__(s, out, W, H, fps, n=60, procs=4): s.out, s.n, s.procs, s.a = str(out), n, procs, (W, H, fps); s.child = False; s.pids = {}; s.segs = []; s.ff = None; s.bad = 0; s.stdin = s; s.only = dict(map(int, q.split(":")) for q in os.environ["S2D_CH"].split(",")) if os.environ.get("S2D_CH") else None; s.md5 = os.environ.get("S2D_MD5")

    def tick(s, fi):
        """Начало кадра fi. True — этот процесс его рисует."""
        if s.child:
            if fi >= s.stop: s.close()
            s.fi = fi; np.random.seed(fi); return True                          # дрожь у каждого кадра своя и всегда одинаковая
        if fi % s.n == 0 if s.only is None else fi in s.only:
            while len(s.pids) >= s.procs: s._reap()
            p = f"{s.out}.c{fi:05d}.mp4"; s.segs.append(p); sys.stdout.flush(); pid = os.fork()
            if pid == 0: s.child, s.stop, s.fi = True, fi + (s.n if s.only is None else s.only[fi]), fi; np.random.seed(fi); s.ff = pipe(p, *s.a, MASTER); return True
            s.pids[pid] = p
        return False

    def write(s, b):
        s.ff.stdin.write(b)
        if s.md5: open(s.md5, "a").write(f"{s.fi} {hashlib.md5(b).hexdigest()}\n")

    def _reap(s): pid, st = os.wait(); s.pids.pop(pid, None); s.bad += st != 0

    def close(s):
        """Копия — дожать кусок и выйти; главный — дождаться всех и склеить."""
        if s.child: s.ff.stdin.close(); os._exit(1 if s.ff.wait() else 0)
        while s.pids: s._reap()
        assert not s.bad, f"не дорисовано кусков: {s.bad}"; lst = Path(s.out + ".list.txt"); lst.write_text("".join(f"file '{os.path.abspath(p)}'\n" for p in s.segs))
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", s.out], check=True); lst.unlink(); [os.remove(p) for p in s.segs]

    def wait(s): return 0
