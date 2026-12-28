"""Насыщенность звука: сравнить ролики между собой одними и теми же числами (слова 28.12.2026: «я бы сделал еще насыщеннее звуки как у конкурентов»).
Окна по 20 секунд, в таблице середина по окнам:
  занято % — сколько времени что-то слышно (не ниже 30 дБ от громких мест);  полос — сколько из 25 третей октавы звучат (до 25 дБ от самой сильной);
  голосов — сколько тонов слышно разом;  хвост — за сколько миллисекунд звук падает на 20 дБ;  шир — стороны против середины, дБ;  соб/с — ударов в секунду;  низ…верх — доли по шести областям, дБ от целого.
python3 rich.py ролик… [--cuts 0,20.1,…]"""
import subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.ndimage import maximum_filter1d, median_filter
from scipy.signal import butter, sosfilt, stft

SR = 48000; EDGE = [30, 120, 400, 1200, 3500, 8000, 20000]


def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def window(x):
    db = lambda v: 10 * np.log10(np.maximum(v, 1e-14)); m = x.mean(1); s = (x[:, 0] - x[:, 1]) / 2; k = sosfilt(butter(2, 60, "high", fs=SR, output="sos"), m); h = 480; e = db((k[:len(k) // h * h].reshape(-1, h) ** 2).mean(1)); top = np.percentile(e, 97)
    f, _, Z = stft(m, SR, nperseg=4096, noverlap=2048, padded=False, boundary=None); P = np.abs(Z) ** 2; L = P.mean(1); tot = L.sum() + 1e-20; bands = [float(db(L[(f >= a) & (f < b)].sum() / tot)) for a, b in zip(EDGE, EDGE[1:])]
    c = 63 * 2 ** (np.arange(25) / 3); t3 = np.array([db(L[(f >= q * 2 ** (-1 / 6)) & (f < q * 2 ** (1 / 6))].sum() / tot) for q in c]); col = db(P); lev = col.max(0); loud = lev > np.percentile(lev, 95) - 30; pk = (col == maximum_filter1d(col, 5, axis=0)) & (col > lev - 26) & (f[:, None] > 60); w = col - median_filter(col, size=(31, 1), mode="nearest") > 9
    fl = np.maximum(0, np.diff(np.log1p(1e4 * np.abs(stft(m, SR, nperseg=1024, noverlap=768, padded=False, boundary=None)[2])), axis=1)).sum(0); th = np.convolve(fl, np.ones(47) / 47, "same") * 1.5 + .25 * np.percentile(fl, 90); on = np.flatnonzero((fl == maximum_filter1d(fl, 9)) & (fl > th)); tl = []
    for i in np.flatnonzero((e == maximum_filter1d(e, 15)) & (e > top - 22)): q = np.flatnonzero(e[i:i + 200] < e[i] - 20); tl.append(q[0] * 10 if len(q) else 2000)
    return dict(lev=float(db((k ** 2).mean())), busy=float((e > top - 30).mean() * 100), bands=int((t3 > t3.max() - 25).sum()), tones=float(np.median((pk & w).sum(0)[loud])) if loud.any() else 0.0, tail=float(np.median(tl)) if tl else 0.0, wide=float(db((s ** 2).mean() / ((m ** 2).mean() + 1e-14))), on=len(on) / (len(m) / SR), **{f"b{i}": b for i, b in enumerate(bands)})


def one(q):
    f, cuts = q; x = load(f); c = cuts or list(np.arange(0, len(x) / SR - 10, 20)); c = [*c, len(x) / SR]; return f, [window(x[int(a * SR):int(b * SR)]) for a, b in zip(c, c[1:]) if b - a > 5]


HEAD = ("уровень", "занято%", "полос", "голосов", "хвост", "шир", "соб/с", "<120", "-400", "-1200", "-3500", "-8000", "8000+"); KEY = ("lev", "busy", "bands", "tones", "tail", "wide", "on", *[f"b{i}" for i in range(6)])
row = lambda n, v: print(f"{n:26s}" + "".join(f"{x:8.1f}" for x in v), flush=True)

if __name__ == "__main__":
    a = sys.argv[1:]; cuts = None
    if "--cuts" in a: i = a.index("--cuts"); cuts = [float(v) for v in a[i + 1].split(",")]; a = a[:i] + a[i + 2:]
    print(" " * 26 + "".join(f"{h:>8s}" for h in HEAD))
    with ProcessPoolExecutor(4) as p:
        for f, r in p.map(one, [(f, cuts) for f in a]):
            n = f.split("/")[-2] if f.split("/")[-1].startswith(("a.", "v.")) else f.split("/")[-1]; row(n[:26], [np.median([w[k] for w in r]) for k in KEY])
            if cuts: [row(f"   {i + 1:02d}", [w[k] for k in KEY]) for i, w in enumerate(r)]
