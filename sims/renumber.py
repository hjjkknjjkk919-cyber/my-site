"""Смена номеров в готовых частях s2d02 без пересчёта симуляций (порядок в ролике поменялся — 22.12: катана стала №2).
Меняются только две вещи: цифры в розовой плашке «#NN» и заставка «НАЗВАНИЕ #N» в конце. Остальные пиксели идут как есть:
кадр читается и пишется в YUV, без перевода в RGB. На наплыве заставки (10 кадров) фон под старой надписью восстанавливается точно.
Перед записью старая плашка и старая заставка сверяются с кадром: если рисунок не совпал — часть не трогаем.
Запуск: python3 renumber.py [новое имя …] [--check лист.jpg]  →  out/s2d02/deliver/<новое имя>.mp4 (настройки enc_deliver.sh)"""
import math, subprocess, sys, time
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import autocam
from mochi_style import W, H, F_TXT, PINK, WHITE, Transition, make_bg, smooth

OUT = Path(__file__).parent / "out" / "s2d02"; FPS = 30; LEAD = 1.0          # LEAD: заставка начинается через секунду после люка (DROP − XF)
TCX, TOP = 265, 270                                                          # место плашки — как в name_layer
card = lambda words, n, look, pal="night": dict(words=words.split("|"), n=n, look=look, pal=pal)
#   новое имя: исходник, события, старый номер, новый номер, старая заставка, новая заставка
PARTS = {"m01_trap": ("m01_trap", "1", None, None, card("HYDRAULIC|PRESS", 2, 2), card("KATANA", 2, 1)),
         "m04_blender": ("m03_blender", "3", "#03", "#04", card("GIANT|GEAR", 4, 4), card("GIANT|GEAR", 5, 4)),
         "m05_gear": ("m04_gear", "4", "#04", "#05", card("WEDDING|ROAD", 5, 5, "spring"), card("WEDDING|ROAD", 6, 5, "spring")),
         "m06_road": ("m05_road", "5", "#05", "#06", card("CRYSTAL|GEODE", 6, 6, "spring"), card("CRYSTAL|GEODE", 7, 6, "spring")),
         "m07_geode": ("m06_geode", "6", "#06", "#07", card("TRIANGLE|ESCAPE", 7, 7, "summer"), card("TRIANGLE|ESCAPE", 8, 7, "summer")),
         "m08_triangle": ("m07_triangle", "7", "#07", "#08", card("POLYGON|TO CIRCLE", 8, 8, "summer"), card("POLYGON|TO CIRCLE", 9, 8, "summer")),
         "m09_polygon": ("m08_polygon", "8", "#08", "#09", card("CIRCLE|ESCAPE", 9, 9, "summer"), card("CIRCLE|ESCAPE", 10, 9, "summer")),
         "m10_circle": ("m09_circle", "9", "#09", "#10", card("CLIMB|THE FALLEN", 10, 10, "sunset"), card("CLIMB|THE FALLEN", 11, 10, "sunset")),
         "m11_climb": ("m10_climb", "10", "#10", "#11", card("SHADOW|GARDEN", 11, 11, "sunset"), card("SHADOW|GARDEN", 12, 11, "sunset")),
         "m14_ice": ("m13_ice", "ice", "#13", "#14", card("FIRE|VS|WATER", 14, 19, "stars"), card("SUN|HOURGLASS", 15, 16, "sunset"))}
SRC = {k: v[0] for k, v in PARTS.items()}


def yuv(rgb):
    """RGB → плоскости Y, U, V 4:2:0 (BT.601, как у ffmpeg по умолчанию)."""
    f = np.asarray(rgb, np.float32) / 255; s = cv2.resize(f, (f.shape[1] // 2, f.shape[0] // 2), interpolation=cv2.INTER_AREA)
    return f @ np.float32([65.481, 128.553, 24.966]) + 16, s @ np.float32([-37.797, -74.203, 112.0]) + 128, s @ np.float32([112.0, -93.786, -18.214]) + 128


def rgb(Y, U, V):
    u, v = (cv2.resize(p.astype(np.float32), (Y.shape[1], Y.shape[0]), interpolation=cv2.INTER_LINEAR) - 128 for p in (U, V)); y = (Y.astype(np.float32) - 16) * (255 / 219)
    return np.clip(np.dstack([y + 1.596027 * v, y - .391762 * u - .812968 * v, y + 2.017232 * u]), 0, 255)


def pill(tag, geo):
    """Плашка с цифрами tag в границах плашки geo: ширина прежняя, поэтому тень и край не меняются."""
    ft = ImageFont.truetype(F_TXT, 34); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); tw, t2 = d.textlength(geo, font=ft), d.textlength(tag, font=ft)
    d.rounded_rectangle((TCX - tw / 2 - 20, TOP, TCX + tw / 2 + 20, TOP + 52), 26, fill=PINK + (255,)); d.text((TCX - t2 / 2, TOP + 6), tag, font=ft, fill=WHITE); return np.asarray(lay.convert("RGB")), tw


def trans(c): return Transition(c["words"], c["n"], make_bg(shogun=False, palette=c["pal"], look=c["look"])[0], pair=True)
def draw(tr, u, back=0): im = Image.new("RGBA", (W, H), (back,) * 3 + (255,)); tr.draw(im, u); return np.asarray(im.convert("RGB"), np.float32)


def run(name, sheet=None):
    src, ev, t0_, t1_, ca, cb = PARTS[name]; z = np.load(OUT / "ev" / f"{ev}.npz"); T0, ttr = float(z["T0"]), float(z["t_tr"]); p = OUT / "v3" / f"{src}.mp4.v.mp4"; a = time.time()
    old, new = trans(ca), trans(cb); hy, hx = H // 2, W // 2; n = W * H * 3 // 2; box = None
    if t0_:
        A, tw = pill(t0_, t0_); B, _ = pill(t1_, t0_); ys, xs = np.where((A != B).any(2)); x0, x1 = (int(xs.min()) - 4) // 2 * 2, (int(xs.max()) + 6) // 2 * 2; y0, y1 = (int(ys.min()) - 4) // 2 * 2, (int(ys.max()) + 6) // 2 * 2
        assert x0 > TCX - tw / 2 - 14 and x1 < TCX + tw / 2 + 14 and y0 >= TOP and y1 <= TOP + 52, (x0, x1, y0, y1); box = (y0, y1, x0, x1); PA, PB = (yuv(q[y0:y1, x0:x1]) for q in (A, B))
    def planes(b): q = np.frombuffer(b, np.uint8).copy(); return q, q[:W * H].reshape(H, W), q[W * H:W * H * 5 // 4].reshape(hy, hx), q[W * H * 5 // 4:].reshape(hy, hx)
    rd = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-i", str(p), "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"], stdout=subprocess.PIPE, bufsize=n)
    dst = OUT / "deliver" / f"{name}.mp4"; tmp = dst.with_suffix(".tmp.mp4")
    wr = None if sheet else subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-an", "-c:v", "libx264", "-preset", "fast", "-refs", "3", "-crf", "22.6", "-pix_fmt", "yuv420p", "-video_track_timescale", "15360", str(tmp)], stdin=subprocess.PIPE)
    fi, ep, ec, shots = -1, [], [], []; keep = {int((T0 + .06 - .34 + .1) * FPS), int(T0 * FPS) + 60, int((ttr + .3) * FPS), int((ttr + LEAD + .2) * FPS), int((ttr + LEAD + .27) * FPS) + 1, int((ttr + LEAD + 2.2) * FPS)}
    while True:
        b = rd.stdout.read(n)
        if len(b) < n: break
        fi += 1; t = fi / FPS; u = t - ttr; u2 = u - LEAD
        k = autocam.hud_in(t, T0) * (1 - smooth(u / .8) if u > 0 else 1) if box else 0; k = int(255 * k) / 255
        if u2 < 0 and k <= 0: out = b
        else:
            q, Y, U, V = planes(b)
            if k > 0:                                                          # плашка непрозрачная: разница цифр × её видимость
                bx = (slice(y0, y1), slice(x0, x1)), (slice(y0 // 2, y1 // 2), slice(x0 // 2, x1 // 2))
                if k >= 1 and fi % 60 == 0: ep.append(float(np.abs(Y[bx[0]] - PA[0]).mean()))
                for P, o_, n_, s_ in ((Y, PA[0], PB[0], bx[0]), (U, PA[1], PB[1], bx[1]), (V, PA[2], PB[2], bx[1])): P[s_] = np.clip(np.rint(n_ if k >= 1 else P[s_] + k * (n_ - o_)), 0, 255)
            if u2 >= 0:
                if u2 >= .35:
                    if len(ec) < 6 and int(u2 * FPS) % 20 == 12: ec.append(float(np.abs(Y - yuv(draw(old, u2))[0]).mean()))
                    im = draw(new, u2)
                else:                                                          # фон из-под старой надписи: её цвет и прозрачность — по отрисовке на чёрном и белом
                    c0 = draw(old, u2); al = 1 - (draw(old, u2, 255) - c0) / 255; under = np.clip((rgb(Y, U, V) - c0) / np.maximum(1 - al, .03), 0, 255); d0 = draw(new, u2); im = np.clip(under * (draw(new, u2, 255) - d0) / 255 + d0, 0, 255)
                for P, v in zip((Y, U, V), yuv(im)): P[:] = np.clip(np.rint(v), 0, 255)
            out = q.tobytes()
        if sheet:
            if fi in keep: _, Y, U, V = planes(out); shots.append(Image.fromarray(rgb(Y, U, V).astype(np.uint8)).resize((400, 225), Image.LANCZOS))
        else: wr.stdin.write(out)
    rd.wait(); ep, ec = max(ep or [0]), max(ec or [0]); assert ep < 3.5 and ec < 2.5, f"{name}: старый рисунок не совпал с кадром — плашка {ep:.1f}, заставка {ec:.1f}"
    if not sheet: wr.stdin.close(); assert wr.wait() == 0; tmp.replace(dst)
    print(f"{name} ← {src}: {fi + 1} кадров, расхождение со старым рисунком: плашка {ep:.2f}, заставка {ec:.2f}; {time.time() - a:.0f} с", flush=True); return shots


if __name__ == "__main__":
    ar = sys.argv[1:]; sheet = ar[ar.index("--check") + 1] if "--check" in ar else None; names = [q for q in ar if q in PARTS] or list(PARTS); rows = [run(q, sheet) for q in names]
    if sheet:
        im = Image.new("RGB", (400 * max(map(len, rows)), 225 * len(rows)))
        for j, r in enumerate(rows): [im.paste(s, (400 * i, 225 * j)) for i, s in enumerate(r)]
        im.save(sheet, quality=80)
