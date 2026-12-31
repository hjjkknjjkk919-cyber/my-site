"""Подбор окраса сцен s2d09 (как s7_eq.py): соседи отличаются не меньше чем на 5,7 дБ, любые две — на 3,65; низа не меньше 0,48 силы, гула ниже 120 Гц не больше −9,2 дБ. Печатает строку EQ для s9_sound.py."""
import sys
import numpy as np
from scipy import signal
from scipy.io import wavfile
import s7_rich
import s9_sound as Q
D = Q.D; K = Q.order(); ed = np.geomspace(60, 14000, 25); c = np.sqrt(ed[1:] * ed[:-1]); AN = np.array([90, 250, 800, 2500, 8000.]); B = np.stack([np.interp(np.log(c), np.log(AN), np.eye(5)[i]) for i in range(5)], 1); E = []; G0 = np.array([s7_rich.EQ.get(k, (0,) * 5) for k in K], float)
for k in K: r, a = wavfile.read(D / f"{k}.wav"); a = a.astype(float) / 32768; f, _, Z = signal.stft(a.mean(1), r, nperseg=1536, noverlap=1296, boundary=None, padded=False); p = (np.abs(Z) ** 2).mean(1); E.append(np.array([p[(f >= u) & (f < w)].sum() for u, w in zip(ed, ed[1:])]))
E = np.array(E); n = len(K); lo = np.array([-7, -6, -5, -6, -8.]); hi = np.array([3, 6, 5, 5, 5.]); G = np.zeros((n, 5)); need = np.full((n, n), 3.65); low, rum = c < 700, c < 120
for i in range(n - 1): need[i, i + 1] = need[i + 1, i] = 5.75
np.fill_diagonal(need, 0)
def mel(e, g): v = e * 10 ** ((B @ g) / 10); return 10 * np.log10(v / v.sum() + 1e-6), v / v.sum()
M = np.array([mel(e, g)[0] for e, g in zip(E, G)])
def cost(i, g): m, v = mel(E[i], g); d = np.sqrt(((M - m) ** 2).mean(1)); d[i] = 99; return (np.maximum(0, need[i] - d) ** 2).sum() * 4 + .008 * ((g + G0[i]) ** 2).sum() + 900 * max(0, .53 - v[low].sum()) ** 2 + 6 * max(0, 10 * np.log10(v[rum].sum() + 1e-9) + 11.6) ** 2
rg = np.random.default_rng(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
for it in range(230):
    for i in rg.permutation(n):
        best = cost(i, G[i])
        for _ in range(14):
            g = np.clip(G[i] + G0[i] + rg.normal(0, 2.4 if it < 110 else .8, 5) * (rg.random(5) < .6), lo, hi) - G0[i]; v = cost(i, g)
            if v < best: best, G[i] = v, g
        M[i] = mel(E[i], G[i])[0]
X = np.array([[np.sqrt(((M[a] - M[b]) ** 2).mean()) if a != b else 99 for b in range(n)] for a in range(n)]); T = G + G0
print("соседи мин", round(min(X[i, i + 1] for i in range(n - 1)), 2), "любые мин", round(X.min(), 2), "среднее |окрас|", round(np.abs(T).mean(), 2), "низа мин", round(min(mel(E[i], G[i])[1][low].sum() for i in range(n)), 2))
print("s7_rich.EQ.update(dict(" + ", ".join(f"{k}=({', '.join(f'{v:.1f}'.rstrip('0').rstrip('.') for v in g)})" for k, g in sorted(zip(K, T.tolist()))) + "))")
