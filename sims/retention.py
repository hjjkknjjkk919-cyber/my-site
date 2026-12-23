"""Где уходят зрители: кривая удержания ролика, разложенная по сценам.

Данные читаются напрямую из YouTube пользователя: Windsor, коннектор `youtube`, поля
video, elapsed_video_time_ratio, audience_watch_ratio, фильтр [["video","eq","<id>"]] — ответ сохранить в JSON.
  python3 retention.py ответ.json <id> <длина, с> "0:00 0:20 0:39 ..."      (начала сцен)
"""
import json
import sys
import numpy as np

sec = lambda s: int(s.split(':')[0]) * 60 + float(s.split(':')[1])
mm = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"


def curve(fn, vid):
    d = json.load(open(fn))
    d = d['data'] if isinstance(d, dict) and 'data' in d else d
    r = sorted((x['elapsed_video_time_ratio'], x['audience_watch_ratio']) for x in d if x['video'] == vid)
    assert len(r) == 100, f'точек {len(r)}, нужно 100: у YouTube ещё нет графика для {vid}'
    return np.array([y for _, y in r])


def report(w, L, S):
    dt = L / 100
    t = (np.arange(1, 101) - .5) * dt                          # точка k — k-й процент ролика
    at = lambda x: float(np.interp(x, t, w))
    gone = lambda p: next((mm(t[i]) for i in range(100) if w[i] < p), 'не дошло')
    print('осталось: ' + '  '.join(f"{mm(s)} {at(s) * 100:.0f}%" for s in (10, 20, 30, 45, 60, 120, 240, 360) if s < L))
    print(f"меньше 75% с {gone(.75)}, половина ушла к {gone(.5)}, меньше 25% с {gone(.25)}")
    E = S[1:] + [L - 2 * dt]
    v = [np.log(at(a) / at(b)) / (b - a) * 6000 for a, b in zip(S, E)]     # уход, % в минуту
    n = 1 / min(q for q in np.diff(np.unique(np.round(w, 4))) if q > 2e-4)   # сколько просмотров в отчёте (шаг кривой = 1 зритель)
    er = [abs(x) / max(1., (at(a) - at(b)) * n) ** .5 for a, b, x in zip(S, E, v)]
    print(f'просмотров в отчёте ≈ {n:.0f}')
    for i, (a, b, x) in enumerate(zip(S, E, v)):
        near = np.mean([v[j] for j in (i - 1, i + 1) if 0 <= j < len(v)])
        print(f"{i + 1:3d}  {mm(a):>5s}  {at(a) * 100:4.0f}% -> {at(b) * 100:3.0f}%   уход {x:4.0f} ± {er[i]:.0f}% в мин"
              + ('   << хуже соседей' if i and x - near > 2 * er[i] else ''))
    m, h = np.arange(1, 100) * dt, np.log(w[:-1] / w[1:]) / dt * 6000
    off = np.array([min([x - s for s in S[1:] if x - s > -dt / 2] or [999]) for x in m])
    ok = (m > 30) & (m < L - 20)                               # первые 30 с и концовку не мешать: там уходят по другой причине
    a, b = h[ok & (off < 7.5)], h[ok & (off >= 15) & (off < 90)]
    if len(a) > 5 and len(b) > 5:
        e2 = np.hypot(a.std() / len(a) ** .5, b.std() / len(b) ** .5)
        print(f"у стыков (7 с после) {a.mean():.0f}% в мин, в глубине сцен {b.mean():.0f}% в мин, разница {a.mean() - b.mean():.0f} ± {e2:.0f}")


if __name__ == '__main__':
    fn, vid, L, S = sys.argv[1:5]
    report(curve(fn, vid), float(L), [sec(x) for x in S.split()])
