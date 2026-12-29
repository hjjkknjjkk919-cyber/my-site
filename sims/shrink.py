"""Ужать готовый ролик до нормального размера без видимой потери качества — ВСЕГДА, перед каждой отправкой
(приказ пользователя 23.12.2026: «и ужимай их до нормального размера всегда без потери качества»).

python3 shrink.py исходник.mp4 готовый.mp4 [звук.wav] [--crf 25] [--peak 28]

Исходник — почти без потерь (chunks.MASTER). Сжатие H.264 — играет везде; пик потока ограничен (--peak, Мбит/с): телефоны
захлёбываются на скачках 60–80 Мбит/с, и картинка дёргается. После сжатия готовый файл сравнивается с исходником кадр в кадр меркой VMAF
(100 — не отличить, от 95 разницы на глаз не видно) — и в целом, и по секундам: тысячи шаров, летящих кто куда, сжимаются хуже всего. Если хуже
нормы — жмём мягче и меряем снова, поэтому ролик с испорченной картинкой наружу не выходит. VMAF есть в ffmpeg из pip install imageio-ffmpeg (в системном нет); без него мерка попроще — SSIM."""
import functools, json, os, re, subprocess, sys, tempfile
from pathlib import Path
import aac_check
from clean_meta import NO_META, check, hush

NORM = dict(VMAF=(95.0, 86.0), SSIM=(.950, .860))                          # в среднем и у худшей секунды
VIDEO = ["-c:v", "libx264", "-preset", "slow", "-profile:v", "high", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-video_track_timescale", "15360"]


def probe(f): return json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate,nb_frames,duration:format=size", "-of", "json", str(f)], capture_output=True, text=True, check=True).stdout)


@functools.lru_cache
def vmaf_exe():
    c = ["ffmpeg"]
    try: import imageio_ffmpeg; c.append(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception: pass
    return next((f for f in c if " libvmaf " in subprocess.run([f, "-hide_banner", "-filters"], capture_output=True, text=True).stdout), None)


def compare(a, b, every=3):
    """Насколько a отличается от исходника b: (мерка, среднее, худшая секунда, сколько кадров)."""
    n = int(probe(a)["streams"][0]["nb_frames"]); L = max(1, round(n / float(probe(a)["streams"][0]["duration"]))); assert n == int(probe(b)["streams"][0]["nb_frames"]), "в готовом ролике другое число кадров"; f = vmaf_exe()
    pre = "[0:v]settb=AVTB,setpts=N[x];[1:v]settb=AVTB,setpts=N[y];[x][y]"
    if f:
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([f, "-hide_banner", "-loglevel", "error", "-i", str(a), "-i", str(b), "-lavfi", pre + f"libvmaf=n_threads={os.cpu_count()}:n_subsample={every}:log_fmt=json:log_path={d}/v.json", "-f", "null", "-"], check=True); v = [q["metrics"]["vmaf"] for q in json.load(open(d + "/v.json"))["frames"] if "vmaf" in q["metrics"]]; L = max(1, L // every)
    else: v = list(float(x) for x in re.findall(r"Y:([\d.]+)", subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(a), "-i", str(b), "-lavfi", pre + "ssim=stats_file=-", "-f", "null", "-"], capture_output=True, text=True, check=True).stdout))
    return "VMAF" if f else "SSIM", sum(v) / len(v), min(sum(v[i:i + L]) / len(v[i:i + L]) for i in range(0, max(1, len(v) - L // 2), max(1, L // 2))), n


def shrink(src, dst, wav=None, crf=25.0, peak=28, extra=(), norm=None):
    while True:
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), *(["-i", str(wav)] if wav else []), "-map", "0:v", "-map", "1:a" if wav else "0:a?", *VIDEO, *extra, "-crf", f"{crf:g}", "-maxrate", f"{peak}M", "-bufsize", f"{peak * 3 // 2}M", "-c:a", *(aac_check.AAC[1:] if wav else ["copy"]), *NO_META, "-movflags", "+faststart", str(dst)], check=True)
        k, m, w, n = compare(dst, src); mb = Path(dst).stat().st_size / 2 ** 20; sec = float(probe(dst)["streams"][0]["duration"])
        print(f"{Path(dst).name}: {Path(src).stat().st_size / 2 ** 20:.0f} → {mb:.0f} МБ ({mb * 8.389 / sec:.1f} Мбит/с), {k} {m:.4g}, худшая секунда {w:.4g} (crf {crf:g}, пик {peak} Мбит/с)", flush=True)
        if m >= (norm or NORM[k])[0] and w >= (norm or NORM[k])[1]: hush(dst); check(dst); return dict(mb=round(mb, 1), meter=k, mean=round(m, 4), worst=round(w, 4), crf=crf, peak=peak)
        if crf <= 18 and peak >= 48: raise SystemExit("не ужимается без видимой потери — смотри исходник")
        crf, peak = (max(18, crf - 1), min(48, peak + 4)) if m < (norm or NORM[k])[0] else (crf, peak + 6) if peak < 48 else (max(18, crf - 1), peak)


if __name__ == "__main__":
    a = [q for q in sys.argv[1:] if not q.startswith("--")]; o = dict(zip(sys.argv[1:], sys.argv[2:])); num = [o[k] for k in ("--crf", "--peak") if k in o]; a = [q for q in a if q not in num]
    shrink(a[0], a[1], a[2] if len(a) > 2 else None, float(o.get("--crf", 25)), int(o.get("--peak", 28)))
