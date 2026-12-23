"""Сборка ролика s2d02 из готовых частей out/s2d02/v3 и звука out/s2d02/snd (фоновой музыки нет: ноты выбивают удары шариков).
Барьер (приказ пользователя, сказан трижды): дорожка, где хлопки или стуки тонут, в ролик не попадает — sound_ok() читает замер рядом с wav.
Звук кладётся по началам частей; заставка «НАЗВАНИЕ #N» звучит нотами следующей механики; хвосты перетекают через стык.
Общей нормализации нет: механики уже сведены к −15 LUFS, при надобности работает только ограничитель пика (−1 dBTP).
Запуск: python3 build_s2d02.py audio  — только звук и замеры (секунды)
        python3 build_s2d02.py join   — только склейка (звук прежний)
        python3 build_s2d02.py        — камера → звук → готовый файл: части из out/s2d02/deliver (enc_deliver.sh — одни настройки у всех)
                                        склеиваются копией, поэтому сборка занимает секунды; главы, описание"""
import hashlib, json, math, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.io import wavfile
from sound_kit import SR, loudness, report, save, true_peak
import s2d02_late as L
from renumber import SRC

HERE = Path(__file__).parent; OUT = HERE / "out" / "s2d02"; V3 = OUT / "v3"; SND = OUT / "snd"; FIN = OUT / "final"; FPS = 30
#        файл видео, звук, имя для глав, строка описания
PARTS = [("m00_teaser", "teaser", None, None),
         ("m01_trap", "1", "LOVE TRAP", "The trap snaps shut and every ball it bites becomes 2. Can ONE ball make 8,000?"),
         ("m02_katana", "katana", "KATANA", "Every ball the blade touches is cut into 2. How many slices fill the screen?"),
         ("m03_press", "2", "HYDRAULIC PRESS", "Every CRUSHED ball splits into 3. How many until the screen is full?"),
         ("m04_blender", "3", "BLENDER", "Every blade hit makes 3. How big can the whirl get?"),
         ("m05_gear", "4", "GIANT GEAR", "The gear GROWS a tooth with every round. Will it fit the ring?"),
         ("m06_road", "5", "WEDDING ROAD", "One sticky ball rolls downhill and collects 500 guests"),
         ("m07_geode", "6", "CRYSTAL GEODE", "Every hit cracks the stone. What is inside?"),
         ("m08_triangle", "7", "TRIANGLE ESCAPE", "One escapes, 3 more are born. Can the triangle hold them?"),
         ("m09_polygon", "8", "POLYGON TO CIRCLE", "Every bounce adds a SIDE. How many until it is a circle?"),
         ("m10_circle", "9", "CIRCLE ESCAPE", "The clock hand points at the way out"),
         ("m11_climb", "10", "CLIMB THE FALLEN", "Every fallen ball becomes a STEP for the next one"),
         ("m12_garden", "12", "SHADOW GARDEN", "Lotuses open only in the SHADOW of the balls"),
         ("m13_tree", "14", "GOLDEN TREE", "It breaks 7 times. Gold puts it back together"),
         ("m14_ice", "ice", "CRACKING ICE", "Every hit cracks the frozen lake. How long will it hold?"),
         ("m15_sun", "16", "SUN HOURGLASS", "The sun runs out grain by grain. Then the world flips"),
         ("m16_end", "end", "ONE TRILLION", "Which one was your favorite?")]
LIMIT = 400                                                                     # МБ: больше инструмент отправки не принимает (22.12.2026: 481 МБ — отказ)
FIRST_CARD, LAST_CARD = 2, 15                                                   # заставки: в конце части n звучит карточка n + 1


def frames(p): return int(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=nb_frames", "-of", "csv=p=0", str(p)], capture_output=True, text=True, check=True).stdout.strip().strip(","))
def vid(p): return V3 / f"{SRC.get(p, p)}.mp4.v.mp4"                              # у частей со сменой номера исходник под прежним именем (renumber.py)
def wav(k): r, x = wavfile.read(SND / f"{k}.wav"); assert r == SR and x.shape[1] == 2; return x.astype(np.float32) / 32768


def sound_ok():
    """Каждая дорожка прошла барьер слышимости (GATE в s2d02_sound.py) и с тех пор не менялась; иначе — список, что переделать."""
    bad = []
    for k in [s for _, s, *_ in PARTS] + [f"card_{n}" for n in range(FIRST_CARD, LAST_CARD + 1)]:
        w, j = SND / f"{k}.wav", SND / f"{k}.json"
        if not j.exists(): bad.append(f"{k}: нет замера"); continue
        q = json.loads(j.read_text())
        if q["bad"]: bad.append(f"{k}: " + " | ".join(q["bad"]))
        elif q["md5"] != hashlib.md5(w.read_bytes()).hexdigest(): bad.append(f"{k}: wav не тот, что проверяли")
    return bad


def limit(o, ceil=-1.0):
    """Ограничитель истинного пика: трогает только места, где сошлись два хвоста."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    from scipy.signal import resample_poly
    c = 10 ** (ceil / 20) * .985; pk = np.zeros(len(o), np.float32)
    for ch in (0, 1): pk = np.maximum(pk, np.abs(resample_poly(o[:, ch], 4, 1))[:len(o) * 4].reshape(-1, 4).max(1))
    need = np.minimum(1.0, c / np.maximum(pk, 1e-9)); w = 240; return o * np.minimum(uniform_filter1d(minimum_filter1d(need, 2 * w + 1), w), need)[:, None], float(need.min())


def timeline():
    n = [frames(vid(p)) for p, *_ in PARTS]; return n, np.r_[0, np.cumsum(n)] / FPS


def audio():
    n, st = timeline(); N = int(round(st[-1] * SR)); o = np.zeros((N + 2 * SR, 2), np.float32); log = []
    def put(x, t, name): i = int(round(t * SR)); m = min(len(x), len(o) - i); o[i:i + m] += x[:m]; log.append((round(t, 3), name, round(len(x) / SR, 2)))
    for k, (p, s, *_ ) in enumerate(PARTS):
        put(wav(s), st[k], s)
        if FIRST_CARD <= k + 1 <= LAST_CARD: put(wav(f"card_{k + 1}"), st[k + 1] - L.TDUR, f"card_{k + 1}")
    o = o[:N]; o[-int(.05 * SR):] *= np.linspace(1, 0, int(.05 * SR))[:, None]; tp = 20 * math.log10(true_peak(o)); o, g = limit(o) if tp > -1.0 else (o, 1.0)
    FIN.mkdir(parents=True, exist_ok=True); save(FIN / "s2d02.wav", o); return o, st, log, tp, g


def measure(o, st):
    """Замер: громкость целиком и по частям, самые длинные тихие места, щелчки на стыках (скачок между соседними отсчётами)."""
    r = report(o, "весь ролик"); print(json.dumps(r, ensure_ascii=False, default=float)); m = o.mean(1); e = np.sqrt(np.convolve(m * m, np.ones(960) / 960, "same"))[::480]; q = 20 * np.log10(e + 1e-7) < -58; runs = []; a = None
    for i, v in enumerate(np.r_[q, False]):
        if v and a is None: a = i
        if not v and a is not None: runs.append(((i - a) * .01, a * .01)); a = None
    print("тихо дольше 0.35 с:", [(round(d, 2), f"{int(t) // 60}:{t % 60:05.2f}") for d, t in sorted(runs, reverse=True)[:12] if d > .35])
    for k, (p, *_ ) in enumerate(PARTS):
        x = o[int(st[k] * SR):int(st[k + 1] * SR)]; j = int(st[k] * SR); w = np.abs(np.diff(m[max(0, j - 480):j + 480])); lo = np.abs(np.diff(m[max(0, j - 24000):j + 24000])); print(f"{p:13s} {int(st[k]) // 60}:{st[k] % 60:05.2f}  {st[k + 1] - st[k]:6.2f} с  {loudness(x):6.1f} LUFS  скачок на стыке {w.max():.3f} (рядом {np.percentile(lo, 99.99):.3f})")


def words(st):
    ch = [(0.0 if k == 1 else st[k], PARTS[k][2]) for k in range(1, len(PARTS))]; tm = lambda t: f"{int(t) // 60}:{int(t) % 60:02d}"; last = len(PARTS) - 1       # тизер короче 10 с — входит в первую главу, иначе YouTube не примет главы
    lines = [f"{tm(t)} {'#%d ' % (i + 1) if i + 1 < last else ''}{nm}" + (f" — {PARTS[i + 1][3]}" if PARTS[i + 1][3] else "") for i, (t, nm) in enumerate(ch)]
    txt = f"""These Satisfying Simulations Will Hug Your Brain

{last - 1} satisfying physics simulations. It all starts with ONE ball and ends with 1,000,000,000,000. Everything you see is coded from scratch.
Headphones on: there is no background track. The balls play the melody themselves: one knock on the wall = one note, and every simulation has its own instrument and its own pop.

Which one was your favorite? Comment the number 👇
Got a rule you want to see? Write it below and it might be in the next video.

""" + "\n".join(lines) + """

Follow the two mochi: they meet in #1 and stay together until the last star.

Melodies: public domain (first one: Habanera from Carmen, G. Bizet). Sounds: CC0 recordings and our own synths.

#satisfying #satisfyingsimulations #oddlysatisfying #physicssimulation #asmr #relaxing #mochiversesims
"""
    (FIN / "description.txt").write_text(txt); return txt


def main(job="all"):
    for p, s, *_ in PARTS: assert vid(p).exists() and (SND / f"{s}.wav").exists(), f"нет {p} или звука {s}"
    bad = sound_ok(); assert not bad, "звук не прошёл барьер: " + "; ".join(bad)
    if job == "all":
        import camcheck; assert camcheck.main() == 0, "камера не прошла проверку — ролик не собираю"
    if job == "join":                                                          # звук уже сведён и порядок тот же — только склейка (секунды)
        r, x = wavfile.read(FIN / "s2d02.wav"); n, st = timeline(); assert abs(len(x) / r - st[-1]) < .02, "звук от другой сборки"; print(f"всего {st[-1]:.2f} с, звук прежний")
    else:
        o, st, log, tp, g = audio(); print(f"пик до ограничителя {tp:.1f} dBTP, самое сильное приглушение {20 * math.log10(g):.1f} дБ"); measure(o, st); print(words(st)); total = st[-1]; print(f"всего {int(total) // 60}:{total % 60:05.2f}", flush=True)
    if job == "audio": return
    DEL = OUT / "deliver"; head = set(); pick = {}
    for p, *_ in PARTS:                                                        # сжатая часть свежее исходника, той же длины и с тем же заголовком — иначе копией не склеить
        q = DEL / f"{p}.mp4"; assert q.exists() and q.stat().st_mtime > vid(p).stat().st_mtime, f"{p}: сначала " + (f"python3 renumber.py {p}" if p in SRC else f"bash enc_deliver.sh {p}"); assert frames(q) == frames(vid(p)), f"{p}: длина не совпала"
        w = DEL / "small" / f"{p}.mp4"; pick[p] = w if w.exists() and w.stat().st_mtime > q.stat().st_mtime else q; assert frames(pick[p]) == frames(q), f"{p}: лёгкая копия другой длины"; q = pick[p]
        head.add(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=extradata_hash", "-show_data_hash", "md5", "-of", "csv=p=0", str(q)], capture_output=True, text=True, check=True).stdout.strip())
    assert len(head) == 1, f"части сжаты по-разному: {head}"
    lst = FIN / "list.txt"; lst.write_text("".join(f"file '{pick[p]}'\n" for p, *_ in PARTS)); ms = FIN / "s2d02_1080p.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-i", str(FIN / "s2d02.wav"), "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", str(ms)], check=True); lst.unlink()
    mb = ms.stat().st_size / 2**20; print(f"{ms.name} {mb:.0f} МБ (предел отправки {LIMIT}), лёгких копий {sum(q.parent.name == 'small' for q in pick.values())}, кадров {frames(ms)} из {sum(frames(vid(p)) for p, *_ in PARTS)}", flush=True); assert mb < LIMIT, f"не отправится: B=0.8 bash enc_deliver.sh <тяжёлые части>"


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "all")
