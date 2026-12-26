"""Обычный результат в нише против выстрелившего: все длинные ролики каналов, рядом с которыми YouTube показывает наши (вкладка «Видео»).
python3 niche.py          → таблица: сколько длинных, медиана, просмотры подряд от новых к старым
python3 niche.py covers   → ещё лист обложек out/niche/covers.jpg: слева выстрелившие (от 20 тыс.), справа обычные того же канала
python3 niche.py after    → лист out/niche/after.jpg: всё, что каждый канал выпустил после первого хита, по порядку (повтор идеи против нового предмета)
Смотреть только на хиты нельзя: у тех же авторов тот же формат чаще всего набирает 200–3000."""
import io, json, re, statistics as S, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts")); import engagement_finder as E
OUT = Path(__file__).resolve().parent / "out" / "niche"; HIT = 20000
CH = {"tooba": "UCOOiE0FA9QJekxbNEFfukXA", "Lull Loops": "UCxsXPP4IMChzzbWFWizntzQ", "Benny Animations": "UCUCeWD2NB_ZDPKA2UwarqIA", "Vivid Sims": "UCHLbSeBQMgzPCU4tJufg-MA", "2D Physics": "UClfoFquEk5VkhvT1295Q8jw", "Tranquil Tech": "UCOi4_Z-gw2TgaFXpzEFLnSg", "2D Satisfy": "UCjZMowIk8JO4MCyhgf0yIMw", "Infinite Simulations": "UCrtYsOzGy-HhmEDTx_6I4_A", "Dopamine Sims": "UCZJOGlW6jJ8ENj-ODQ6Q3bA", "Satisfying Physics": "UCDSXR8e9ZmRFljukkHKxGRg", "Mango Sims": "UC21b3CnRbB_hg8pRI-P0ZRA", "Satisfying Animations": "UCYYMZwhLp_PdYxjoG87ilpw", "Satisfying Overflow": "UClZ1mwshu4LmuSYWcTgRW1A", "2d fun stims": "UCTPkTEj718s3HL93kmaiKtA", "Kinetic Calm": "UCMymc00OFq9XmncbvJueD4Q"}


def longs(c):
    b = json.dumps({"context": E.CTX, "browseId": c, "params": "EgZ2aWRlb3PyBgQKAjoA"}).encode(); r = urllib.request.Request("https://www.youtube.com/youtubei/v1/browse?prettyPrint=false", data=b, headers={"Content-Type": "application/json", **E.UA}); out = []

    def walk(o):
        if isinstance(o, dict):
            if "lockupViewModel" in o:
                q = json.dumps(o["lockupViewModel"], ensure_ascii=False); t = re.search(r'"lockupMetadataViewModel": \{"title": \{"content": "((?:[^"\\]|\\.)*)"', q); m = re.findall(r'"text": \{"content": "([^"]*)"', q); i = re.search(r'"contentId": "([\w-]{11})"', q); w = next((E.num(x) for x in m if "просмотр" in x), None)
                if w is not None and i: out.append((w, next((x for x in m if "назад" in x), ""), json.loads('"' + t[1] + '"') if t else "", i[1]))
                return
            for x in o.values(): walk(x)
        elif isinstance(o, list):
            for x in o: walk(x)
    walk(json.loads(urllib.request.urlopen(r, timeout=25).read())); return out


def cover(i):
    for q in ("maxresdefault", "hqdefault"):
        try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f"https://i.ytimg.com/vi/{i}/{q}.jpg", headers=E.UA), timeout=15).read())).convert("RGB")
        except Exception: pass


if __name__ == "__main__":
    with ThreadPoolExecutor(8) as p: R = dict(zip(CH, p.map(longs, CH.values())))
    A = [x[0] for r in R.values() for x in r if not re.search("час|минут", x[1])]
    for n, r in R.items(): v = [x[0] for x in r]; print(f"{n[:22]:22s} {len(v):2d}, медиана {int(S.median(v)) if v else 0:>6}:", " ".join(map(str, v[:14])))
    print(f"длинных старше суток {len(A)}: меньше 500 — {sum(x < 500 for x in A)}, 500–5000 — {sum(500 <= x < 5000 for x in A)}, 5–20 тыс. — {sum(5000 <= x < HIT for x in A)}, больше — {sum(x >= HIT for x in A)}; медиана {int(S.median(A))}")
    if "after" in sys.argv:
        W, H, K, F, L = 136, 76, 12, ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13), []
        for n, r in R.items():
            r = r[::-1]; h = next((i for i, x in enumerate(r) if x[0] >= HIT), None); q = r[h:] if h is not None else []; L += [(n if not s else "", q[s:s + K]) for s in range(0, len(q), K)]
        with ThreadPoolExecutor(10) as p: C = dict(zip([x[3] for _, q in L for x in q], p.map(cover, [x[3] for _, q in L for x in q])))
        im = Image.new("RGB", (W * K, (H + 18) * len(L)), (28, 28, 28)); D = ImageDraw.Draw(im)
        for k, (n, q) in enumerate(L):
            for a, x in enumerate(q): D.text((a * W + 2, k * (H + 18) + 1), (n[:7] + " " if n and not a else "") + f"{x[0]:,}", font=F, fill=(110, 255, 120) if x[0] >= HIT else (255, 150, 150)); c = C[x[3]]; c and im.paste(c.resize((W - 3, H), Image.LANCZOS), (a * W, k * (H + 18) + 17))
        OUT.mkdir(parents=True, exist_ok=True); im.save(OUT / "after.jpg", quality=80); print(OUT / "after.jpg")
    if "covers" in sys.argv:
        W, H, F = 240, 135, ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17); L = [(n, sorted([x for x in r if x[0] >= HIT], reverse=True)[:3], [x for x in r if x[0] < HIT][:4]) for n, r in R.items()]; im = Image.new("RGB", (W * 7 + 14, (H + 24) * len(L)), (30, 30, 30)); D = ImageDraw.Draw(im)
        for k, (n, h, l) in enumerate(L):
            y = k * (H + 24); D.text((4, y + 2), n[:15], font=F, fill=(255, 210, 80))
            for a, x in enumerate(h + l):
                a = a + 3 - len(h); c = cover(x[3]); X = a * W + 14 * (a > 2); D.text((X + (150 if a == 0 else 0), y + 2), f"{x[0]:,}", font=F, fill=(110, 255, 120) if a < 3 else (255, 130, 130)); c and im.paste(c.resize((W - 4, H), Image.LANCZOS), (X, y + 22))
        OUT.mkdir(parents=True, exist_ok=True); im.resize((1200, im.height * 1200 // im.width), Image.LANCZOS).save(OUT / "covers.jpg", quality=75); print(OUT / "covers.jpg")
