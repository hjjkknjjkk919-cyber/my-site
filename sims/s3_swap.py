"""Замена сцены №1 в готовом сжатом s2d03: пересжимается только она, остальные сцены копируются из прошлого файла байт в байт (в нём уже проверено всё, и пользователь их утвердил).
python3 s3_swap.py s2d03_full_v2.mp4 s2d03_full_v3.mp4   (сначала s3_shark.py render, s3_sound.py 1 glass, s3_join.py)
Стык — на первом опорном кадре прошлого файла после конца сцены №1; настройки сжатия те же, поэтому заголовки потока обязаны совпасть (проверяется)."""
import json, subprocess, sys
import clean_meta
from s3_base import FPS, OUT
from shrink import compare, shrink

run = lambda *a: subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, a)], check=True)
ask = lambda f, *a: subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", *a, "-of", "csv=p=0", str(f)], capture_output=True, text=True, check=True).stdout


def head(f):      # SPS и PPS: ими плеер расшифровывает весь поток
    return subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-map", "0:v", "-c", "copy", "-frames:v", "1", "-bsf:v", "h264_mp4toannexb,filter_units=pass_types=7-8", "-f", "h264", "-"], capture_output=True, check=True).stdout


if __name__ == "__main__":
    old, new = OUT / sys.argv[1], OUT / sys.argv[2]; T = OUT / "swap"; T.mkdir(exist_ok=True); L = json.loads((OUT / "full.json").read_text()); n1 = L[0]["frames"]
    key = [round(float(v.strip(",")) * FPS) for v in ask(old, "-skip_frame", "nokey", "-show_entries", "frame=pts_time", "-read_intervals", f"%+{n1 / FPS + 6}").split()]; k = min(q for q in key if q >= n1); was = json.loads((OUT / "v2_8192" / "full.json").read_text())[0]["frames"]; assert was == n1, "длина сцены №1 изменилась: хвост прошлого файла не подойдёт"
    run("-i", OUT / "full_master.mp4", "-map", "0:v", "-c", "copy", "-frames:v", k, T / "a_src.mp4"); r = shrink(T / "a_src.mp4", T / "a.mp4"); assert r["crf"] == 25, "сжалось с другой силой: заголовки не совпадут"
    run("-ss", f"{k / FPS:.6f}", "-i", old, "-map", "0:v", "-c", "copy", "-video_track_timescale", "15360", T / "b.mp4"); assert head(T / "a.mp4") == head(old), "заголовки потока разные"
    (T / "l.txt").write_text("file 'a.mp4'\nfile 'b.mp4'\n"); run("-f", "concat", "-safe", "0", "-i", T / "l.txt", "-i", OUT / "full.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", *clean_meta.NO_META, "-movflags", "+faststart", "-video_track_timescale", "15360", new); clean_meta.hush(new); clean_meta.check(new)
    p = [int(v.strip(",")) for v in ask(new, "-show_entries", "packet=pts").split()]; p.sort(); q = ask(old, "-show_entries", "stream=nb_frames").strip(); print("стык на кадре", k, "| кадров", len(p), "было", q, "| шаг", {b - a for a, b in zip(p, p[1:])}, "|", round(new.stat().st_size / 2 ** 20), "МБ")
