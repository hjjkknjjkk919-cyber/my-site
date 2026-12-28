"""Удержат ли сцены: есть ли на экране что-то крупное в первой половине каждой сцены.

Правило снято 28.12.2026 с графиков «Монстра» и «Акулы» (38 сцен, 190 тыс. просмотров в отчётах):
сцены с мелкими точками и почти пустым экраном теряют зрителей в 1,65 раза быстрее, чем сцены с крупным предметом.
«Крупное» — доля экрана (без колонки с надписью), которая остаётся светлой, если стереть всё тоньше 20 пикселей.
  python3 keep.py видео.mp4 "0:00 0:20 0:37 ..."      начала сцен; печатает слабые сцены и прогноз удержания
  python3 keep.py видео.mp4 @"## Лонг s2d07"          начала сцен взять из описания в PUBLISH.md
"""
import os
import re
import subprocess
import sys
import cv2
import numpy as np

C = (6.149, -.483, -.251)                                 # ln(уход, % в мин) = a + b·ln(секунда) + c·ln(1 + крупное %)
SD, FIRST = .35, 42.                                      # разброс правила; уход в первой сцене с героем
W, H = 480, 270
sec = lambda s: int(s.split(':')[0]) * 60 + int(s.split(':')[1])
mm = lambda x: f"{int(x) // 60}:{int(x) % 60:02d}"


def keys(v):
    """Опорные кадры ролика: время и серая картинка."""
    p = subprocess.run(['ffprobe', '-v', 'error', '-skip_frame', 'nokey', '-select_streams', 'v', '-show_entries', 'frame=pts_time',
                        '-of', 'csv=p=0', v], capture_output=True, text=True).stdout.split()
    r = subprocess.run(['ffmpeg', '-v', 'error', '-skip_frame', 'nokey', '-i', v, '-vf', f'scale={W}:{H}', '-fps_mode', 'passthrough',
                        '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    T, F = [float(x.strip(',')) for x in p], np.frombuffer(r, np.uint8).reshape(-1, H, W)
    n = min(len(T), len(F))
    return np.array(T[:n]), F[:n]


def big(f):
    m = (f[:, 170:] > 60).astype(np.uint8)
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)).mean() * 100


def scenes(v, S, L):
    T, F = keys(v)
    out = []
    for i, s in enumerate(S):
        e = S[i + 1] if i + 1 < len(S) else L
        q = [big(f) for f in F[(T > s + .8) & (T < e - .3)]] or [0.]
        out.append(float(np.mean(q[: max(1, len(q) // 2)])))
    return out


def curve(S, G, L):
    w = np.ones(int(L) + 1)
    for i, s in enumerate(S):
        for k in range(int(s), min(int(S[i + 1] if i + 1 < len(S) else L), int(L))):
            r = FIRST if i == 0 else np.exp(C[0] + C[1] * np.log(max(k, 15)) + C[2] * np.log1p(G[i]) + SD * SD / 2)
            w[k + 1] = w[k] * np.exp(-r / 6000)
    return w


def chapters(head):
    p = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'PUBLISH.md')).read()
    b = p[p.index(head):]
    b = b[b.index('\n0:00') + 1:].split('\n\n')[0]
    r = [l.split(' ', 1) for l in b.splitlines() if re.match(r'\d+:\d\d ', l)]
    return [sec(a) for a, _ in r], [n for _, n in r]


if __name__ == '__main__':
    v, a = sys.argv[1:3]
    L = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
    S, N = chapters(a[1:]) if a[0] == '@' else ([sec(x) for x in a.split()], None)
    G = scenes(v, S, L)
    for i, (s, g) in enumerate(zip(S, G)):
        print(f"{i + 1:3d}  {mm(s):>5s}  крупного {g:4.1f}%  {'<< мелко, будут уходить' if i and g < 3 else ''}  {N[i] if N else ''}")
    w = curve(S, G, L)
    print(f"сцен: {len(S)}, мелких: {sum(g < 3 for g in G[1:])}; середина по крупности {np.median(G):.0f}% («Монстр» 12, «Акула» 20)")
    print('прогноз, осталось: ' + '  '.join(f"{mm(x)} {w[x] * 100:.0f}%" for x in (60, 120, 240, 360) if x < L) + f"; средний просмотр {w.mean() * 100:.0f}% (ошибка ±4)")
