"""Склейка s2d02 из готовых механик out/s2d02/mNN_*.mp4 (видео .v.mp4 + звук .wav, звук без разрывов).
Выход: out/s2d02/s2d02_<tag>.mp4 (полное качество), ..._preview.mp4 (≤ 72 МБ, 720p) и главы в ..._chapters.txt.
Запуск: python3 build_s2d02.py [число_механик=19] [--tag first9]"""
import argparse, subprocess, wave
from pathlib import Path
import numpy as np

HERE = Path(__file__).parent; OUT = HERE / "out" / "s2d02"
PARTS = [("m01_katana", "Katana"), ("m02_press", "Press"), ("m03_blender", "Blender"), ("m04_gear", "Gear"), ("m05_road", "Wedding Road"),
         ("m06_geode", "Crystal Geode"), ("m07_triangle", "Triangle Escape"), ("m08_polygon", "Polygon to Circle"), ("m09_circle", "Circle Escape"), ("m10_climb", "Climb the Fallen")]


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)], capture_output=True, text=True).stdout)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("n", nargs="?", type=int, default=len(PARTS)); ap.add_argument("--tag", default=None)
    ap.add_argument("--mb", type=float, default=72.0); ap.add_argument("--no-teaser", action="store_true"); a = ap.parse_args()
    import camcheck; assert camcheck.main(list(range(1, len(PARTS[: a.n]) + 1))) == 0, "камера не прошла проверку — ролик не собираю"
    parts = PARTS[: a.n]; tag = a.tag or f"first{len(parts)}"
    if not a.no_teaser and (OUT / "m00_teaser.mp4.v.mp4").exists(): parts = [("m00_teaser", "Intro")] + parts   # тизер будущих механик
    for p, _ in parts:
        for ext in (".mp4.v.mp4", ".mp4.wav"):
            assert (OUT / (p + ext)).exists(), f"нет {p + ext}"
    wav, secs, ch, sr = [], [], None, None
    for p, _ in parts:
        vd = dur(OUT / f"{p}.mp4.v.mp4")
        with wave.open(str(OUT / f"{p}.mp4.wav")) as wf:
            ch, sr, sw = wf.getnchannels(), wf.getframerate(), wf.getsampwidth(); assert sw == 2
            x = np.frombuffer(wf.readframes(10 ** 9), np.int16).reshape(-1, ch)
        n = int(round(vd * sr)); x = np.r_[x, np.zeros((max(0, n - len(x)), ch), np.int16)][:n]     # звук ровно по длине видео
        wav.append(x); secs.append(vd)
    aw = OUT / f"s2d02_{tag}.wav"
    with wave.open(str(aw), "wb") as wf:
        wf.setnchannels(ch); wf.setsampwidth(2); wf.setframerate(sr); wf.writeframes(np.concatenate(wav).tobytes())
    lst = OUT / f"s2d02_{tag}_list.txt"; lst.write_text("".join(f"file '{p}.mp4.v.mp4'\n" for p, _ in parts))
    full = OUT / f"s2d02_{tag}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(aw), "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(full)], check=True)
    total = sum(secs); vk = int(a.mb * 8 * 1024 / total - 130)                                       # кбит/с видео под лимит
    prev = OUT / f"s2d02_{tag}_preview.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(full), "-vf", "scale=1280:720:flags=lanczos", "-c:v", "libx264", "-preset", "medium",
                    "-b:v", f"{vk}k", "-maxrate", f"{int(vk * 1.6)}k", "-bufsize", f"{vk * 3}k", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(prev)], check=True)
    st = np.r_[0, np.cumsum(secs)]
    txt = "\n".join(f"{int(st[k]) // 60}:{int(st[k]) % 60:02d} {k + 1:02d} — {nm}" for k, (_, nm) in enumerate(parts))
    (OUT / f"s2d02_{tag}_chapters.txt").write_text(txt + "\n"); aw.unlink(); lst.unlink()
    print(txt); print(f"{full}  {total:.1f} с  {full.stat().st_size / 2**20:.1f} МБ"); print(f"{prev}  {prev.stat().st_size / 2**20:.1f} МБ")


if __name__ == "__main__":
    main()
