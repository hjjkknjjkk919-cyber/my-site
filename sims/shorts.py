"""Три вертикальных ролика 1080×1920, 60 кадров/с (YouTube Shorts) из первых механик s2d02: LOVE TRAP, KATANA, HYDRAULIC PRESS. Последний кадр переходит в первый — ролик крутится без стыка.
python3 shorts.py [ev] [snd] [pic] [mux] [check] [1 katana 2]  — нужные шаги для нужных механик; без аргументов — всё подряд, готовые файлы в out/shorts/final.
mux сразу ужимает до нормального размера (shrink.py), check смотрит и на само движение: вспышки в один кадр и застывшие места (motion_check.py).
Картинка каждой механики рисуется на всех ядрах, поэтому механики идут по очереди; события, звук и проверки — разом."""
import json, os, subprocess, sys, time
os.environ.update(S2D_PORTRAIT="1", OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
from pathlib import Path
import numpy as np
from scipy.io import wavfile
import autocam, motion_check
from shrink import shrink

HERE = Path(__file__).parent; OUT = HERE / "out" / "shorts"; FIN = OUT / "final"; FPS, W, H, MB = autocam.VFPS, 1080, 1920, 60      # MB — больше этого готовый Short весить не должен
JOB = {"1": ("m1_trap.mp4", "s2d02_trap.py", "1_love_trap.mp4"), "katana": ("m2_katana.mp4", "s2d02_katana.py", "2_katana.mp4"), "2": ("m3_press.mp4", "s2d02_press.py", "3_hydraulic_press.mp4")}
py = lambda *a: subprocess.Popen([sys.executable, *map(str, a)], cwd=HERE)


def together(cmds):
    if any([p.wait() for p in [py(*c) for c in cmds]]): sys.exit("шаг не прошёл — смотри вывод выше")


def mux(k):
    """Картинка, ужатая до нормального размера, + звук. Длины обязаны совпасть до кадра, звук — пройти барьер громкости."""
    v = OUT / (JOB[k][0] + ".v.mp4"); a = OUT / "snd" / f"{k}.wav"; n = int(probe(v, "stream=nb_frames")[0]); sr, w = wavfile.read(a, mmap=True); j = json.loads((OUT / "snd" / f"{k}.json").read_text())
    assert not j["bad"], f"звук {k} не прошёл барьер: {j['bad']}"; assert abs(len(w) / sr - n / FPS) < .5 / FPS, f"{k}: звук {len(w) / sr:.3f} с, картинка {n / FPS:.3f} с"
    FIN.mkdir(parents=True, exist_ok=True); o = FIN / JOB[k][2]; j["shrink"] = shrink(v, o, a); (FIN / f"{k}.json").write_text(json.dumps(j, ensure_ascii=False)); return o


def probe(f, what, sel="v:0"): return subprocess.run(["ffprobe", "-v", "error", "-select_streams", sel, "-show_entries", what, "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout.strip().strip(",").split(",")


def grab(f, n, *seek): b = subprocess.run(["ffmpeg", "-loglevel", "error", *seek, "-i", str(f), "-frames:v", str(n), "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout; return np.frombuffer(b, np.uint8).reshape(-1, H, W).astype(np.float32)


def check(k):
    """Всё ли цело: размер, длина, чёрные и застывшие места, громкость, стык конца с началом (последний кадр против первого — не больше обычной разницы соседних кадров)."""
    f = FIN / JOB[k][2]; w, h, r, n = probe(f, "stream=width,height,r_frame_rate,nb_frames"); n = int(n); e = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-threads", "1", "-i", str(f), "-vf", "blackdetect=d=0.05:pix_th=0.05,freezedetect=n=-60dB:d=0.4", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
    a = grab(f, 3); z = grab(f, 9, "-ss", f"{(n - 3) / FPS - .001:.3f}")[-3:]; d = lambda p, q: float(np.abs(p - q).mean()); bad = [l.split("] ")[-1] for l in e.splitlines() if "black_start" in l or "freeze_start" in l or "rror" in l]; lu = [l.split() for l in e.splitlines() if l.strip().startswith(("I:", "Peak:"))]
    mv = motion_check.check(f, 2); fl = [q for q in mv["flashes"] if q[4] >= 10]; mb = f.stat().st_size / 2 ** 20
    ok = (w, h) == ("1080", "1920") and r == f"{FPS}/1" and mb <= MB and not fl and not mv["freezes"] and not bad and d(z[-1], a[0]) < 1.8 * max(d(a[0], a[1]), d(z[-2], z[-1])) + .3
    return f"{f.name}: {w}x{h}, {r} к/с, {n / FPS:.2f} с, {mb:.0f} МБ; громкость {lu[-2][1]} LUFS, пик {lu[-1][1]} дБ; стык {d(z[-1], a[0]):.2f} (соседние кадры: в конце {d(z[-2], z[-1]):.2f}, в начале {d(a[0], a[1]):.2f}); чёрных и застывших мест: {len(bad)} {bad[:4] if bad else ''}; вспышек в кадр-два: {len(fl)} {fl[:6] if fl else ''}, замерших кадров: {len(mv['freezes'])} {mv['freezes'][:6] if mv['freezes'] else ''} → {'OK' if ok else 'ПРОВЕРИТЬ'}"


if __name__ == "__main__":
    a = sys.argv[1:]; ks = [q for q in a if q in JOB] or list(JOB); st = [q for q in a if q not in JOB] or ["ev", "snd", "pic", "mux", "check"]; t = time.time()
    if "ev" in st: together([("s2d02_events.py", k) for k in ks])
    if "snd" in st: together([("s2d02_sound.py", k) for k in ks])
    if "pic" in st:
        for k in ks: q = time.time(); together([(JOB[k][1], "render", OUT / JOB[k][0])]); print(f"картинка {k}: {time.time() - q:.0f} с", flush=True)
    if "mux" in st: [print("готов", mux(k), flush=True) for k in ks]
    if "check" in st:
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(3) as p: print("\n".join(p.map(check, ks)))
    print(f"всего {time.time() - t:.0f} с")
