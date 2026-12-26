"""Кривая удержания с фотографии экрана YouTube Studio: выпрямляет наклон телефона и пишет JSON для retention.py.

python3 studio_photo.py фото.jpg <id ролика> <длина, с> x,y x,y x,y x,y ответ.json
Четыре точки на фото, в пикселях: 100 % слева, 100 % справа, 0 % слева, 0 % справа (концы линий сетки).
Проверка: среднее по кривой должно совпасть с процентом «Удержание аудитории» в Studio, разница до 1–2 %.
"""
import json, sys
import numpy as np
from PIL import Image


def flat(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst): A += [[x, y, 1, 0, 0, 0, -u * x, -u * y, -u], [0, 0, 0, x, y, 1, -v * x, -v * y, -v]]
    M = np.linalg.svd(np.array(A, float))[2][-1].reshape(3, 3)
    return lambda x, y: (lambda w: (w[0] / w[2], w[1] / w[2]))(M @ np.array([x, y, 1.]))


def curve(photo, L, q):
    im = np.asarray(Image.open(photo).convert("RGB"), float); f = flat(q, [(0, 100), (L, 100), (0, 0), (L, 0)])
    pink = (im[:, :, 0] - im[:, :, 1] > 85) & (im[:, :, 0] > 190); top, low = min(p[1] for p in q) - 40, max(p[1] for p in q) + 8; out = []
    for x in range(int(min(q[0][0], q[2][0])) - 2, int(max(q[1][0], q[3][0])) + 4):
        y = np.where(pink[int(top):int(low), x])[0]
        if len(y): out.append(f(float(x), top + y.mean()))
    return np.array(sorted(out)).T


if __name__ == "__main__":
    photo, vid, L, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), sys.argv[8]; t, v = curve(photo, L, [tuple(map(float, a.split(","))) for a in sys.argv[4:8]])
    w = np.interp((np.arange(1, 101) - .5) * L / 100, t, v); print(f"среднее {w.mean():.1f} %, на 0:30 {np.interp(30, t, v):.0f} %")
    json.dump({"data": [{"video": vid, "elapsed_video_time_ratio": (i + 1) / 100, "audience_watch_ratio": round(float(x) / 100, 4)} for i, x in enumerate(w)]}, open(out, "w"))
