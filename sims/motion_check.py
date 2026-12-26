"""Проверка движения готового ролика — то, чего не видно на отдельных кадрах:
вспышка — картинка на один-два кадра подменяется и возвращается (куча шаров на 21-й секунде капкана, 23.12.2026, прошла все проверки стоп-кадрами);
    печатается (секунда, кадр, сколько кадров, сила, сколько клеток, место на экране): сначала посмотреть, что в этом месте, потом чинить;
замирание — кадр повторяет соседний, хотя вокруг всё движется (так видно рывки);
стоянка — картинка не меняется дольше 0,9 с (25.12.2026: по одной сцене этого не видно, хвост одной и начало другой складываются).
Точка разворота (челюсть жуёт: дошла до края и пошла назад) — не поломка: движение туда и обратно равномерное, кадры до и после похожи зеркально.
Запуск: python3 motion_check.py ролик.mp4 […]"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np


def probe(f): w, h, r, n = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames", "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(","); a, b = map(int, r.split("/")); return int(w), int(h), a / b, int(n)


def small(f, a, n, fps, w, h):
    b = subprocess.run(["ffmpeg", "-loglevel", "error", "-threads", "1", "-ss", f"{max(0, a / fps - .001):.4f}", "-i", str(f), "-frames:v", str(n), "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, h, w).astype(np.int16)


def part(q):
    f, a, n, fps, w, h, B = q; z = small(f, max(0, a - 3), n + 6, fps, w, h); o = max(0, a - 3); g = lambda d: d.reshape(len(d), h // B, B, w // B, B).mean((2, 4)); D = lambda k: g(np.abs(z[k:] - z[:-k]).astype(np.float32)); d1, d2, d3 = D(1), D(2), D(3); fl = []; st = d1.max((1, 2)); lead = lambda i, k: np.minimum(d1[i - 2] if i > 1 else 0, d1[i + k] if i + k < len(d1) else 0)      # обычный ход места до и после подозрительного кадра
    for i in range(1, len(z) - 1):                                              # кадр i не похож на оба соседа, а соседи похожи друг на друга
        s = np.minimum(d1[i - 1], d1[i]) - 1.6 * d2[i - 1] - lead(i, 1)
        if s.max() > 6: fl.append((o + i, 1, float(s.max()), int((s > 6).sum()), np.unravel_index(s.argmax(), s.shape)))
        if i < len(z) - 2:
            s = np.minimum(d1[i - 1], d1[i + 1]) - 1.6 * d3[i - 1] - .5 * d1[i] - lead(i, 2)
            if s.max() > 8: fl.append((o + i, 2, float(s.max()), int((s > 8).sum()), np.unravel_index(s.argmax(), s.shape)))
    def turn(i):                                                                # 1 — движение шло дальше (кадр застыл), 0 — повернуло назад: кадры через стоянку похожи
        if not 0 < i <= len(d3) or i + 1 >= len(d1): return 0.0
        m = np.maximum(d1[i - 1], d1[i + 1]); k = m > .5 * m.max(); return float(np.median(d3[i - 1][k] / np.maximum(1e-3, m[k])))
    return [q for q in fl if a <= q[0] < a + n], [(o + i + 1, float(v), turn(i)) for i, v in enumerate(st) if a <= o + i + 1 < a + n]


def runs(q, least):
    """Где условие q держится не меньше least отсчётов подряд: [(начало, сколько)]."""
    e = np.flatnonzero(np.diff(np.r_[0, np.asarray(q, np.int8), 0])); return [(int(a), int(b - a)) for a, b in zip(e[::2], e[1::2]) if b - a >= least]


def check(f, procs=4):
    W, H, fps, n = probe(f); w, h, B = (270, 480, 30) if H > W else (480, 270, 30); m = min(900, -(-n // (procs * 2))); q = [(f, a, min(m, n - a), fps, w, h, B) for a in range(0, n, m)]
    with ThreadPoolExecutor(procs) as p: r = list(p.map(part, q))
    fl = sorted((x for a, _ in r for x in a), key=lambda v: v[:2]); st, go = np.array([v[1:] for v in sorted(x for _, b in r for x in b)]).T; med = np.array([np.median(st[max(0, i - 6): i + 7]) for i in range(len(st))]); fr = np.where((st < .12 * med) & (med > 1.5) & (go > .75))[0] + 1
    return dict(file=str(f), fps=fps, frames=n, flashes=[(round(a / fps, 2), a, k, round(s, 1), c, (int((q[1] + .5) * B * W / w), int((q[0] + .5) * B * H / h))) for a, k, s, c, q in fl], freezes=[(round(float(i) / fps, 2), int(i)) for i in fr], still=[(round(a / fps, 1), round(k / fps, 1)) for a, k in runs(st < .06, .9 * fps)], steps=st)


if __name__ == "__main__":
    for f in sys.argv[1:]: r = check(f); print(f"{f}: {r['frames']} кадров, {r['fps']:g} к/с; вспышек {len(r['flashes'])} {r['flashes'][:12]}; замираний {len(r['freezes'])} {r['freezes'][:12]}; картинка стоит дольше 0,9 с: {r['still'] or 'нигде'}", flush=True)
