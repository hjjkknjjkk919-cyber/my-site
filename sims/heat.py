"""Что пересматривают у лидеров: открытая карта YouTube «самое пересматриваемое», разложенная по сценам.

  python3 heat.py id id id ...     пики каждого ролика (время, сцена, во сколько раз теплее соседей) и общий итог по стыкам
Берёт только открытые данные (youtubei/next), ответы лежат в out/heat/. Карта есть примерно у двух роликов из трёх,
у наших её пока нет. Тепло — не удержание: 1,00 у самого смотримого куска, туда попадают и перемотки вперёд.
"""
import json
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'scripts'))
import engagement_finder as E

OUT = HERE / 'out' / 'heat'
CTX = {'client': {'clientName': 'WEB', 'clientVersion': '2.20251120.01.00', 'hl': 'en', 'gl': 'US'}}
STR = r'((?:[^"\\]|\\.)*)'
mm = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"


def read(v):
    p = OUT / f'{v}.json'
    s = p.read_text() if p.exists() and p.stat().st_size > 5000 else E.post_next({'context': CTX, 'videoId': v})
    if not s:
        return None
    OUT.mkdir(parents=True, exist_ok=True)
    p.write_text(s)
    t = re.search(r'"videoPrimaryInfoRenderer":\{"title":\{"runs":\[\{"text":"' + STR + '"', s)
    H = re.findall(r'"startMillis":"(\d+)","durationMillis":"(\d+)","intensityScoreNormalized":([\d.eE+-]+)', s)
    C = re.findall(r'"chapterRenderer":\{"title":\{"simpleText":"' + STR + r'"\},"timeRangeStartMillis":(\d+)', s)
    return dict(title=t[1] if t else v, heat=np.array([[int(a) / 1e3, (int(a) + int(b)) / 1e3, float(c)] for a, b, c in H]),
                scenes=[(int(b) / 1e3, a) for a, b in C])


def peaks(H):
    """Пик: выше трёх соседей с каждой стороны и заметно теплее медианы вокруг."""
    w = H[:, 2]
    n = len(w)
    base = np.array([np.median(np.r_[w[max(0, i - 8):max(0, i - 1)], w[i + 2:i + 9]]) for i in range(n)])
    x = w / np.clip(base, .01, None)
    return sorted([(x[i], i) for i in range(5, n - 3) if w[i] == w[max(0, i - 3):i + 4].max() and x[i] > 1.5], reverse=True)[:5]


if __name__ == '__main__':
    V = sys.argv[1:]
    with ThreadPoolExecutor(6) as ex:
        R = dict(zip(V, ex.map(read, V)))
    near = total = 0
    chance = []
    for v, r in R.items():
        if r is None or not len(r['heat']):
            print(f"\n{v}  {'нет ответа' if r is None else r['title'][:70] + '  карты нет'}")
            continue
        H, S = r['heat'], r['scenes']
        L = H[-1, 1]
        cut = np.array([a for a, _ in S if 40 < a < L - 25])
        print(f"\n{v}  {r['title'][:70]}  ({mm(L)}, сцен {len(S)})")
        for x, i in peaks(H):
            t = H[i, :2].mean()
            k = max([j for j, s in enumerate(S) if s[0] <= t], default=None)
            print(f"   {mm(t)}  тепло {H[i, 2]:.2f}, в {x:.1f} раза теплее соседей" + (f"   сцена {k + 1} «{S[k][1][:50]}», {t - S[k][0]:.0f} с от начала" if k is not None else ''))
            if len(cut) > 4:
                total += 1
                near += np.min(abs(t - cut)) <= 5
        if len(cut) > 4:
            chance.append(np.mean([np.min(abs(t - cut)) <= 5 for t in np.linspace(40, L - 25, 3000)]))
    if total:
        print(f"\nглавных пиков {total}, из них не дальше 5 с от стыка сцен: {near / total * 100:.0f} % (случайно было бы {np.mean(chance) * 100:.0f} %)")
