"""Живые короткие звуки (CC0, freesound.org) → sims/foley/foley.npz: режем записи на отдельные удары, чистим, выравниваем громкость.
Запуск (файлы скачаны заранее, это чужие данные — только чтение, флаг -I): python3 -I foley_build.py <папка с wav/, meta.json> <папка вывода>
В npz: «<вид>_<номер>» — моно int16 48 кГц. Удар начинается через 1 мс от начала файла — атака точно на кадре."""
import json, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, resample_poly, sosfilt, sosfiltfilt

SR = 48000
# вид: (записи, наибольшая длина мс, сколько вариантов, срез низа Гц, наименьший шаг между ударами мс)
SEL = dict(
    marble=("639754 334222 628994 448346 648957", 95, 14, 180, 45), cup=("568758 368614 536780", 420, 3, 180, 500), drop=("609207 611642 868281 792924 371274", 210, 7, 110, 90),
    pop=("744144 878245 527522 683100 813195 882269", 95, 10, 90, 45), cork=("622150 757257", 150, 2, 80, 200), slime=("463590 578806", 170, 6, 80, 90),
    ice=("719973 591152 837693 837694 665085 816968", 300, 14, 140, 70), fire=("714566 676385", 55, 14, 160, 40), wood=("533093 611501 676457 319223 319227", 130, 7, 90, 70),
    tick=("547305 616628 668355", 55, 9, 160, 45), stone=("150479 336612 431019 251464 583310", 190, 12, 110, 60), plate=("418194 565642 566453", 420, 9, 150, 110),
    sticky=("848519 223375 649362", 200, 5, 160, 120), paper=("181054 459433", 260, 7, 120, 90), bounce=("618961 878410", 300, 4, 70, 150), kiss=("446438 391895", 300, 2, 200, 250))
# жесты целиком: (запись, с какой секунды, сколько секунд, срез низа)
WIN = dict(slime=[("589835", 0, .25, 80), ("445109", 0, .36, 80), ("442772", 0, .42, 90)], match=[("423811", 0, 1.0, 160)], steam=[("155660", 0, 1.03, 220), ("471411", 0, .9, 220)],
           hydro=[("131302", .22, .98, 160)], blade=[("770035", .18, .95, 220), ("788532", 0, .95, 220), ("690158", 0, .38, 220)], gulp=[("400374", 0, .25, 60), ("534336", .37, .27, 70)],
           skate=[("655958", .12, .72, 200), ("655958", 1.0, .85, 200), ("655958", 1.86, .74, 200), ("655958", 2.6, .85, 200)], whistle=[("538422", 0, .5, 300)],
           snow=[("369777", .06, .36, 90), ("369778", .07, .34, 90)], chime=[("246258", .36, 1.2, 300), ("246258", 1.55, 1.0, 300)])
# непрерывные «пересыпания» — сырьё для мягкого гранулярного слоя: (запись, с какой секунды, сколько)
BEDS = dict(rice=("464007", 0.4, 4.0), beads=("708193", 0.3, 4.0), rain=("671913", 5.0, 4.0), stick=("159188", 0.3, 3.0), sand=("437567", 1.2, 3.5), sugar=("437566", 1.3, 3.5))


def load(p):
    sr, x = wavfile.read(p); x = x.astype(np.float64) / 32768
    return x if x.ndim == 1 else x.mean(1)


def env(x, w=48): return np.sqrt(np.convolve(x * x, np.ones(w) / w, "same") + 1e-14)


def onsets(x, gap):
    e = env(x, 144)[::48]; db = 20 * np.log10(e / e.max() + 1e-6); on, k = [], 0; pad = np.r_[np.full(6, -120.0), db]
    while k < len(db):
        if db[k] > -24 and pad[k + 6] - pad[k] > 8 and (not on or k - on[-1] >= gap): on.append(k); k += 20
        k += 1
    return [o * 48 for o in on] or [int(np.argmax(db > -20)) * 48]


def cut(x, i, j, ms, hp):
    """Один удар: точная атака, срез низа, мягкий хвост. Возвращает None, если удар грязный (шум громче -22 дБ перед атакой)."""
    a = max(0, i - 480); s = x[a:min(len(x), j)]; e = env(s, 48); pk = int(np.argmax(e[:480 + 1440])); top = e[pk]
    st = pk
    while st > 0 and e[st] > top * 0.05: st -= 1
    pre = e[:max(1, st - 48)]; noise = np.median(pre) / top if len(pre) > 60 else 0
    if noise > 0.08: return None
    st = max(0, st - 24); s = s[st:st + int(ms * SR / 1000)].copy()
    if len(s) < 300: return None
    s = sosfilt(butter(2, hp, "high", fs=SR, output="sos"), s); e = env(s, 96); pk = int(np.argmax(e)); q = np.where(e[pk:] < e[pk] * 0.012)[0]
    if len(q): s = s[:pk + int(q[0]) + 200]
    n = len(s); f = max(120, int(n * 0.35)); s[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2; s[:20] *= np.linspace(0, 1, 20)
    r = np.sqrt((s[:int(.05 * SR)] ** 2).mean()); g = 1 / max(np.abs(s).max(), 3.4 * r, 1e-9); return s * g


def gesture(x, t0, d, hp):
    """Жест целиком (шипение, конёк, глоток): без тишины в начале, мягкие края."""
    s = sosfilt(butter(2, hp, "high", fs=SR, output="sos"), x[int(t0 * SR):int((t0 + d) * SR)]); e = env(s, 240); st = int(np.argmax(e > e.max() * .07)); st = max(0, st - 48); s = s[st:]
    e = e[st:]; q = np.where(e > e.max() * .012)[0]; s = s[:int(q[-1]) + 1].copy(); f = max(240, int(len(s) * .3)); s[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2; s[:96] *= np.linspace(0, 1, 96)
    r = np.sqrt((s ** 2).mean()); return s / max(np.abs(s).max(), 3.4 * r)


def main(src, dst):
    meta = {i: (n, c, a) for _, i, n, c, a in json.load(open(src + "/meta.json")) + json.load(open(src + "/meta2.json"))}; out, used = {}, {}
    for kind, (ids, ms, cnt, hp, gap) in SEL.items():
        got = []
        for i in ids.split():
            x = load(f"{src}/wav/{i}.wav"); on = onsets(x, gap) + [len(x)]
            for a, b in zip(on, on[1:]):
                s = cut(x, a, b - 60 if b < len(x) else b, ms, hp)
                if s is not None: got.append((i, s))
        by = {}; [by.setdefault(i, []).append(s) for i, s in got]; pick = []                       # поровну из разных записей: разнообразие
        while len(pick) < cnt and any(by.values()):
            for i in list(by):
                if by[i] and len(pick) < cnt: pick.append((i, by[i].pop(0)))
        for i, t0, d, hp_ in WIN.get(kind, ()): pick.append((i, gesture(load(f"{src}/wav/{i}.wav"), t0, d, hp_)))
        for k, (i, s) in enumerate(pick): out[f"{kind}_{k}"] = (np.clip(s, -1, 1) * 32000).astype(np.int16); used[i] = kind
        print(f"{kind:8s} {len(pick):2d} шт из {len(set(i for i, _ in pick))} записей, длины мс:", [round(len(s) / 48) for _, s in pick])
    for kind, lst in WIN.items():
        if kind in SEL: continue
        for k, (i, t0, d, hp_) in enumerate(lst):
            v = gesture(load(f"{src}/wav/{i}.wav"), t0, d, hp_); out[f"{kind}_{k}"] = (np.clip(v, -1, 1) * 32000).astype(np.int16); used[i] = kind
        print(f"{kind:8s} {len(lst):2d} жестов, длины мс:", [round(len(out[f"{kind}_{k}"]) / 48) for k in range(len(lst))])
    for kind, (i, t0, d) in BEDS.items():
        x = load(f"{src}/wav/{i}.wav")[int(t0 * SR):int((t0 + d) * SR)]; x = sosfiltfilt(butter(2, 250, "high", fs=SR, output="sos"), x)
        lv = env(x, 9600); x = x / np.maximum(lv, lv.max() * .15); x /= np.percentile(np.abs(x), 99.9)                    # ровная плотность по всей длине
        out[f"bed_{kind}"] = (np.clip(x, -1, 1) * 30000).astype(np.int16); used[i] = kind
    np.savez_compressed(dst + "/foley.npz", **out)
    bad = [i for i in used if meta[i][1] != "CC0"]; assert not bad, bad
    with open(dst + "/CREDITS.md", "w") as f:
        f.write("# Живые звуки (foley.npz)\n\nВсе записи — freesound.org, лицензия CC0 (можно без указания автора, но спасибо им). Нарезаны на короткие удары скриптом `foley_build.py`.\n\n| № | Название | Автор | Где |\n|---|---|---|---|\n")
        for i in sorted(used, key=lambda q: (used[q], int(q))): f.write(f"| {i} | {meta[i][0].replace('|', '/')} | {meta[i][2]} | {used[i]} |\n")
    print("всего", len(out), "звуков из", len(used), "записей,", round(sum(len(v) for v in out.values()) / SR, 1), "с")


# второй набор (26.12, foley2.npz): монеты, скорлупа, писк малыша. coin и shell — по одному удару: (запись, какие удары годны — отобраны по замеру: чистый тон, без шума)
COIN = dict(coin=(("17502", (1, 2, 4, 6, 9, 11, 13)), ("173990", (1, 3, 4, 5, 6, 8, 10, 12)), ("842172", (0, 1, 2)), ("343462", (0, 1)), ("629985", (0, 2, 4, 10))), chink=(("497942", (0, 1, 2, 3, 4)), ("497937", (0, 1, 4, 5)), ("265011", (0, 1))),
            shell=(("244735", (0, 1, 2, 7)), ("843346", (0, 2)), ("119082", (0,)), ("253798", (1, 3, 4)), ("244728", (0, 8)), ("272224", (0, 4, 16))), bit=(("244735", (4, 6, 8, 10)), ("203228", (0, 4, 8, 13)), ("253798", (10, 11, 12, 13, 15))))
WIN2 = dict(pour=("184372", .75, 3.0, 300), chirp=("519193", .335, .315, 700), quack=("548099", .0, .115, 700))


def more(src, dst):
    """python3 -I foley_build.py more <папка с wav/ и page/> <папка вывода> → foley2.npz и строки в CREDITS.md. Лицензия читается со страницы записи: не CC0 — стоп."""
    import html, re
    out, used = {}, {}
    for kind, lst in COIN.items():
        k = 0
        for i, pick in lst:
            x = load(f"{src}/wav/{i}.wav"); on = onsets(x, 45 if kind != "bit" else 35) + [len(x)]; used[i] = kind
            for j, (a, b) in enumerate(zip(on, on[1:])):
                s = cut(x, a, b - 60 if b < len(x) else b, dict(coin=190, chink=170, shell=95, bit=70)[kind], dict(coin=600, chink=600, shell=70, bit=250)[kind]) if j in pick else None
                if s is not None: out[f"{kind}_{k}"] = (np.clip(s, -1, 1) * 32000).astype(np.int16); k += 1
        print(f"{kind:6s} {k:2d} шт, длины мс:", [round(len(out[f"{kind}_{j}"]) / 48) for j in range(k)])
    for kind, (i, t0, d, hp) in WIN2.items(): v = gesture(load(f"{src}/wav/{i}.wav"), t0, d, hp); out[f"{kind}_0"] = (np.clip(v, -1, 1) * 32000).astype(np.int16); used[i] = kind; print(f"{kind:6s} {len(v) / SR:.2f} с")
    np.savez_compressed(dst + "/foley2.npz", **out); rows = []
    for i in sorted(used, key=lambda q: (used[q], int(q))):
        p = open(f"{src}/page/{i}.html", errors="replace").read(); assert set(re.findall(r"creativecommons\.org/(publicdomain/zero|licenses/[a-z-]+)", p)) == {"publicdomain/zero"}, i; t = html.unescape(re.search(r"<title>(.*?)</title>", p, re.S)[1]).strip().removeprefix("Freesound - "); a, b = t.rsplit(" by ", 1); rows.append(f"| {i} | {a.replace('|', '/')} | {b.replace('|', '/')} | {used[i]} |\n")
    old = open(dst + "/CREDITS.md").read().split("\n## Второй набор")[0].rstrip("\n"); open(dst + "/CREDITS.md", "w").write(old + "\n\n## Второй набор (foley2.npz)\n\n| № | Название | Автор | Где |\n|---|---|---|---|\n" + "".join(rows)); print("всего", len(out), "звуков из", len(used), "записей")


if __name__ == "__main__": more(*sys.argv[2:4]) if sys.argv[1] == "more" else main(sys.argv[1], sys.argv[2])
