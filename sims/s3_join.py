"""Сборка s2d03 целиком: 18 сцен подряд, мягкий уход в чёрный между ними, звук сцены вровень с картинкой. python3 s3_join.py → out/s2d03/full_master.mp4 + full.wav + full.json (начала сцен)"""
import json, subprocess, sys, wave
import numpy as np
from s3_base import FPS, OUT
SR = 48000; IN, UT = .22, .30

def nf(f): return int(json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=nb_frames", "-of", "json", str(f)], capture_output=True, text=True).stdout)["streams"][0]["nb_frames"])
def wav(f):
    with wave.open(str(f)) as w: a = np.frombuffer(w.readframes(w.getnframes()), "<i2" if w.getsampwidth() == 2 else "<i4").reshape(-1, w.getnchannels()).astype(np.float64) / (32768 if w.getsampwidth() == 2 else 2 ** 31)
    return a if a.shape[1] == 2 else np.repeat(a, 2, 1)

if __name__ == "__main__":
    A, t, L, seg = [], 0.0, [], []
    for k in range(1, 19):
        f = OUT / f"s{k:02d}_master.mp4"; n = nf(f); d = n / FPS; a = wav(OUT / "snd" / ("s01_glass.wav" if k == 1 else f"s{k:02d}.wav")); m = round(n * SR / FPS); a = np.r_[a, np.zeros((max(0, m - len(a)), 2))][:m].copy(); q = int(.25 * SR); a[-q:] *= np.linspace(1, 0, q)[:, None]; A.append(a); L.append(dict(no=k, start=round(t, 2), dur=round(d, 2), frames=n)); t += d
        g = OUT / "seg" / f"s{k:02d}.mp4"; g.parent.mkdir(exist_ok=True); seg.append(g)                       # готовый кусок пересобирается, только если сцена новее
        if not g.exists() or g.stat().st_mtime < f.stat().st_mtime: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-vf", ",".join(([f"fade=t=in:st=0:d={IN}"] if k > 1 else []) + [f"fade=t=out:st={d - UT:.4f}:d={UT}", "setsar=1"]), "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-video_track_timescale", "15360", str(g)], check=True)
    a = np.concatenate(A)
    with wave.open(str(OUT / "full.wav"), "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(a, -1, 1) * 32767).astype("<i2").tobytes())
    (OUT / "full.json").write_text(json.dumps(L, indent=0)); print("всего", round(t, 2), "с =", f"{int(t // 60)}:{t % 60:04.1f}", [q["start"] for q in L]); assert t > 480
    (OUT / "seg" / "list.txt").write_text("".join(f"file '{g.name}'\n" for g in seg)); subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-i", str(OUT / "seg" / "list.txt"), "-c", "copy", str(OUT / "full_master.mp4")], check=True); n = nf(OUT / "full_master.mp4"); print("кадров", n, "нужно", sum(q["frames"] for q in L)); assert n == sum(q["frames"] for q in L)
