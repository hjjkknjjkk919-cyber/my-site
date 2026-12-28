"""Удержат ли сцены: заполнен ли экран в первую секунду и есть ли на нём что-то крупное в первой половине сцены.

Правило снято 28.12.2026 с графиков «Монстра», «Акулы» и «Дракона» (61 сцена; первая и последняя сцены не считаны):
начало, где светится меньше 20 % экрана, теряет зрителей в 1,6 раза быстрее, чем заполненное (27 сцен против 34).
«Первая секунда» — доля светлого экрана без колонки с надписью через 0,4–1,2 с после стыка.
«Крупное» — то же в первой половине сцены, если стереть всё тоньше 20 пикселей.
Вслепую (правило с двух роликов, сцены третьего) первая секунда угадывает уход сцен «Дракона» (связь +0,49), крупное — нет (+0,08).
  python3 keep.py видео.mp4 "0:00 0:20 0:37 ..."      начала сцен; печатает слабые сцены и прогноз удержания
  python3 keep.py видео.mp4 @"## Лонг s2d07"          начала сцен взять из описания в PUBLISH.md
"""
import os
import re
import subprocess
import sys
import cv2
import numpy as np
from concurrent.futures import ThreadPoolExecutor

C = (6.284, -.476, -.139, -.160)                          # ln(уход, % в мин) = a + b·ln(секунда) + c·ln(1 + крупное %) + d·ln(1 + первая секунда %)
SD, FIRST, FULL = .35, 42., 20.                           # разброс правила; уход в первой сцене с героем; заполненное начало, % экрана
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


def first(v, s):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(s + .4), '-i', v, '-t', '0.8', '-vf', f'fps=5,scale={W}:{H}:flags=area',
                        '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], capture_output=True).stdout
    return float((np.frombuffer(r, np.uint8).reshape(-1, H, W)[:, :, 170:] > 60).mean() * 100)


def curve(S, G, Z, L):
    w = np.ones(int(L) + 1)
    for i, s in enumerate(S):
        for k in range(int(s), min(int(S[i + 1] if i + 1 < len(S) else L), int(L))):
            r = FIRST if i == 0 else np.exp(C[0] + C[1] * np.log(max(k, 15)) + C[2] * np.log1p(G[i]) + C[3] * np.log1p(Z[i]) + SD * SD / 2)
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
    with ThreadPoolExecutor(4) as ex:
        Z = list(ex.map(lambda s: first(v, s), S))
    for i, (s, g, z) in enumerate(zip(S, G, Z)):
        bad = ('пустое начало' if z < FULL else '') + (', мелко' if z < FULL and g < 3 else 'мелко' if g < 3 else '')
        print(f"{i + 1:3d}  {mm(s):>5s}  первая секунда {z:4.1f}%  крупного {g:4.1f}%  {'<< ' + bad if i and bad else '':26s} {N[i] if N else ''}")
    w = curve(S, G, Z, L)
    print(f"сцен: {len(S)}, начинаются с заполненного экрана: {sum(z >= FULL for z in Z)} = {np.mean(np.array(Z) >= FULL) * 100:.0f}% («Монстр» 46, «Акула» 50, «Дракон» 36); середина по крупности {np.median(G):.0f}% (12, 20, 3)")
    print('прогноз, осталось: ' + '  '.join(f"{mm(x)} {w[x] * 100:.0f}%" for x in (60, 120, 240, 360) if x < L) + f"; средний просмотр {w.mean() * 100:.0f}% (ошибка ±4)")
