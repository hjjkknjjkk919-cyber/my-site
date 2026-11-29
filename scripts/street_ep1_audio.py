"""Улица, серия 1 «Восемь минут»: озвучка ElevenLabs v3 с таймингами слов.
Каждая фраза — отдельный файл public/audio/street1/NN.mp3 + NN.json (alignment)."""
import json, base64, os, sys, urllib.request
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
if __name__ == "__main__":
    only = [int(x) for x in sys.argv[1:]] or range(len(L))
    print("символов:", sum(len(L[i][1]) for i in only))
    out = "public/audio/street1"; os.makedirs(out, exist_ok=True)
    for i in only:
        who, text = L[i]
        req = urllib.request.Request(f"{API}/text-to-speech/{V[who]}/with-timestamps?output_format=mp3_44100_128",
            data=json.dumps({"text": text, "model_id": "eleven_v3",
                             "voice_settings": {"stability": 0.5}}).encode(),
            headers={"xi-api-key": "x", "Content-Type": "application/json"})
        d = json.load(urllib.request.urlopen(req, timeout=180))
        open(f"{out}/{i:02d}.mp3", "wb").write(base64.b64decode(d["audio_base64"]))
        json.dump({"who": who, "text": text, "alignment": d.get("alignment")}, open(f"{out}/{i:02d}.json", "w"), ensure_ascii=False)
        print(i, who, "ok")
