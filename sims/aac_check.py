"""Звук готового ролика против исходной дорожки: сжатие AAC иногда само добавляет громкий щелчок (27.12.2026: 0,7 на 3:58 сборника, в исходнике 0,2).
AAC — настройки, при которых щелчков нет: без TNS и PNS. Запуск: python3 aac_check.py ролик.mp4 дорожка.wav"""
import subprocess, sys
import numpy as np
from scipy.io import wavfile

AAC = ["-c:a", "aac", "-b:a", "256k", "-aac_tns", "0", "-aac_pns", "0"]


def check(video, wav, hop=480):
    """Отсчёты по 10 мс: где добавка громче 0,06 и громче самого звука рядом. Возвращает [(секунда, добавка, звук рядом)]."""
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "2", "-ar", "48000", "-f", "f32le", "-"], capture_output=True, check=True).stdout; a = np.frombuffer(b, np.float32).reshape(-1, 2)
    m = wavfile.read(wav)[1]; m = (m / 32768 if m.dtype == np.int16 else m).astype(np.float32); m = m if m.ndim == 2 else np.c_[m, m]; n = min(len(a), len(m)); assert abs(len(a) - len(m)) < 4800, ("длина звука", len(a) / 48000, len(m) / 48000)
    k = n // hop; top = lambda q: np.abs(q[:k * hop]).max(1).reshape(k, hop).max(1); e, s = top(a[:n] - m[:n]), top(m[:n]); s = np.maximum.reduce([np.roll(s, j) for j in (-1, 0, 1)])
    bad = np.flatnonzero((e > .06) & (e > s)); G = np.split(bad, np.flatnonzero(np.diff(bad) > 20) + 1) if len(bad) else []; R = [(round(q[e[q].argmax()] * hop / 48000, 2), round(float(e[q].max()), 2), round(float(s[q[e[q].argmax()]]), 2)) for q in G]
    print(f"звук против исходника: обычная разница {np.median(e):.4f}, щелчков от сжатия {len(R)}", R[:8]); return R


if __name__ == "__main__": sys.exit(1 if check(*sys.argv[1:3]) else 0)
