"""«Асфальт», серия 1 «Восемь минут»: озвучка ElevenLabs v3 с таймингами слов.
  python3 scripts/street_ep1_audio.py gen [N ...]  — сгенерировать фразы (NN.mp3 + NN.json alignment), тратит символы
  python3 scripts/street_ep1_audio.py master       — чистка как в общем конвейере (обрезка тишины по краям,
      loudnorm I=-16 TP=-1.5) → vNN.mp3, огибающая для ртов и слова → src/street/vo.json. Без запросов к API."""
import json, base64, os, re, subprocess, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from hyper_audio import dur, envelope, HDR  # noqa: E402  общий конвейер озвучки (как в price/ep3)
API = "https://api.elevenlabs.io/v1"
V = {"egor": "ws3YyKFd5whKb21yaXES",   # Evgeniy Rybakov — молодой, московский
     "palych": "txnCCHHGKmYIwrn7HfHQ", # Alexandr Vlasov — глубокий, взрослый
     "crowd": "0BcDz9UPwL3MpsnTeUlO"}  # Denis — голос из толпы
L = [
 ("egor", "[tense] Пятьдесят пацанов, одна улица и восемь минут."),
 ("egor", "Утром Шмель сказал: передай младшим — в пять у кольца... Я передал. Отказывать я не умею."),
 ("egor", "[quietly] Даже Тёмке сказал. Ему двенадцать."),
 ("egor", "[nervous] Без десяти пять. На остановке — никого... Ни бабок, ни смены с завода. Весь район знал. [whispers] И Шмеля нет."),
 ("egor", "Из подвала поднялся Палыч. С гирей."),
 ("palych", "[hoarse] Это не сбор. Это пробег. Заречные идут по путям."),
 ("palych", "[firm] Трамвай в пять ноль восемь. Встанет между вами. Держи их восемь минут."),
 ("egor", "[out of breath] Я побежал. Рельсы — в первом льду... Минута — мимо."),
 ("egor", "[whispers] Из темноты — топот. Их больше."),
 ("egor", "[sharply] Я свистнул в отцовский свисток. Милицейский. Все — врассыпную."),
 ("egor", "[nervous] Ровно на минуту."),
 ("crowd", "[shouting] Нет тут ментов!"),
 ("egor", "[slowly] Палыч поставил гирю на асфальт... Через неё никто не шагнул."),
 ("egor", "Потом — звон. Трамвай. Свет на всю улицу."),
 ("egor", "[quietly] Когда он прошёл — Заречных не было... А над нашими гаражами поднимался дым."),
 ("egor", "[scared] Пробег был для отвода глаз. А сбор назначил я... Это слышали все."),
 ("crowd", "[whispers] Это он."),
]

KEY = set("восемь минут шмель тёмке двенадцать никого знал шмеля пробег заречные трамвай держи льду мимо топот больше "
          "свисток милицейский врассыпную минуту ментов гирю никто звон свет дым отвода глаз я все он".split())
GAP = {0: 0.35, 3: 0.5, 4: 0.4, 6: 0.5, 11: 0.3, 12: 0.5, 15: 1.6}  # пауза ПОСЛЕ фразы, остальные 0.25 с
OUT = Path(__file__).resolve().parent.parent / "public/audio/street1"


def gen(only):
    print("символов:", sum(len(L[i][1]) for i in only))
    for i in only:
        who, text = L[i]
        req = urllib.request.Request(f"{API}/text-to-speech/{V[who]}/with-timestamps?output_format=mp3_44100_128",
            data=json.dumps({"text": text, "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}}).encode(), headers=HDR)
        d = json.load(urllib.request.urlopen(req, timeout=180))
        (OUT / f"{i:02d}.mp3").write_bytes(base64.b64decode(d["audio_base64"]))
        json.dump({"who": who, "text": text, "alignment": d.get("alignment")}, open(OUT / f"{i:02d}.json", "w"), ensure_ascii=False)
        print(i, who, "ok")


def words_of(a, shift):
    ch, st, en = a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]
    out, cur, s0, e0, tag = [], "", None, None, False
    for k, c in enumerate(ch + [" "]):
        if c == "[": tag = True
        if tag:
            tag = c != "]"; continue
        if c.isalnum():
            s0 = st[k] if s0 is None else s0; cur += c; e0 = en[k]
        elif cur and c in "!?.,…" and k < len(ch):
            cur += c
        elif cur and c.isspace():
            w = cur.rstrip(".…").rstrip(",") if cur.endswith(("...", "…")) else cur
            out.append({"w": w, "s": round(max(0, s0 - shift), 3), "e": round(max(0, e0 - shift), 3),
                        "k": re.sub(r"\W", "", w.lower()) in KEY})
            cur, s0 = "", None
    return out


def lead_silence(p):
    r = subprocess.run(["ffmpeg", "-i", str(p), "-af", "silencedetect=n=-45dB:d=0.05", "-f", "null", "-"], capture_output=True, text=True).stderr
    m = re.search(r"silence_start: (-?[\d.]+)\n.*?silence_end: ([\d.]+)", r, re.S)
    return float(m.group(2)) if m and float(m.group(1)) <= 0.01 else 0.0


def master():
    lines, t = [], 0.4
    for i in range(len(L)):
        src, fin = OUT / f"{i:02d}.mp3", OUT / f"v{i:02d}.mp3"
        lead = max(0.0, lead_silence(src) - 0.03)
        af = (f"atrim=start={lead:.3f},asetpts=PTS-STARTPTS,areverse,silenceremove=start_periods=1:start_threshold=-45dB,"
              "areverse,loudnorm=I=-16:TP=-1.5")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-af", af, "-ar", "44100", "-b:a", "160k", str(fin)], check=True)
        meta = json.load(open(OUT / f"{i:02d}.json"))
        d = round(dur(fin), 3)
        lines.append({"i": i, "id": f"v{i:02d}", "who": meta["who"], "start": round(t, 3), "dur": d,
                      "words": words_of(meta["alignment"], lead), "env": envelope(fin)})
        t += d + GAP.get(i, 0.25)
    vo = {"lines": lines, "total": round(t + 2.2, 3)}
    (OUT.parent.parent.parent / "src/street/vo.json").write_text(json.dumps(vo, ensure_ascii=False))
    print("total", vo["total"], "durs", [x["dur"] for x in lines])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    cmd, args = (sys.argv[1:2] or ["master"])[0], [int(x) for x in sys.argv[2:]]
    if cmd == "gen":
        gen(args or range(len(L)))
    master()
