#!/usr/bin/env python3
"""Оркестратор Blender-рендера по планам. Запуск системным python:
  python3 blender_pipeline/run_shots.py still [--only 3_1,4_0]   — по 1 кадру из середины каждого плана + коллаж
  python3 blender_pipeline/run_shots.py anim  [--only ...]       — полный рендер планов → out/aaa/shots/<id>.mp4
Каждый план — отдельный процесс Blender (строит только свой кусок мира). Параллельно WORKERS процессов."""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BP = ROOT / "blender_pipeline"
OUT = ROOT / "out/aaa"
LINES = json.loads((ROOT / "src/data/v4_lines.json").read_text())
CUTS = {int(k): v for k, v in json.loads((BP / "cuts.json").read_text()).items() if not k.startswith("_")}
WORKERS = int(os.environ.get("WORKERS", "3"))
TOTAL = round(LINES["total"] * 30)
B = [0 if i == 0 else round(t * 30) for i, t in enumerate(LINES["starts"])] + [TOTAL]


def shot_list():
    out = []
    for li in range(16):
        c = CUTS[li] + [B[li + 1] - B[li]]
        for k in range(len(CUTS[li])):
            out.append({"id": f"{li}_{k}", "line": li, "k": k, "g0": B[li] + c[k], "g1": B[li] + c[k + 1] - 1, "l0": c[k], "l1": c[k + 1] - 1})
    return out


def run(shot, mode):
    d = OUT / ("stills" if mode == "still" else "frames") / shot["id"]
    d.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, EGL_PLATFORM="surfaceless")
    cmd = ["blender", "-b", "--factory-startup", "-P", str(BP / "shots.py"), "--", shot["id"], mode, str(d) + "/f_", json.dumps(shot)]
    t = time.time()
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, timeout=36000)
    ok = r.returncode == 0 and any(d.iterdir())
    err = "" if ok else "\n".join([l for l in (r.stdout + r.stderr).splitlines() if "Error" in l or "Traceback" in l or "line " in l][-8:])
    print(f"{shot['id']:>6} {'OK ' if ok else 'ERR'} {time.time() - t:6.1f}s {err}", flush=True)
    if ok and mode == "anim":
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-start_number", str(shot["g0"]), "-i", str(d / "f_%04d.jpg"),
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", str(OUT / "shots" / f"{shot['id']}.mp4")], check=False)
    return ok


def collage(shots):
    from PIL import Image, ImageDraw
    ims = []
    for s in shots:
        fs = sorted((OUT / "stills" / s["id"]).glob("*.jpg"))
        ims.append((s["id"], Image.open(fs[0]).convert("RGB").resize((120, 213)) if fs else Image.new("RGB", (120, 213), "#400")))
    cols = 10
    c = Image.new("RGB", (120 * cols, 213 * ((len(ims) + cols - 1) // cols)))
    for i, (sid, im) in enumerate(ims):
        c.paste(im, ((i % cols) * 120, (i // cols) * 213))
        ImageDraw.Draw(c).text(((i % cols) * 120 + 3, (i // cols) * 213 + 3), sid, fill="yellow")
    c.save(OUT / "collage.jpg", quality=75)
    print("collage:", OUT / "collage.jpg")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "still"
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    shots = [s for s in shot_list() if not only or s["id"] in only]
    if mode == "anim":  # докат: готовые mp4 пропускаем, последний (возможно битый) кадр недорендеренного плана удаляем
        shots = [s for s in shots if not (OUT / "shots" / f"{s['id']}.mp4").exists()]
        for s in shots:
            fs = sorted((OUT / "frames" / s["id"]).glob("f_*.jpg"))
            if fs:
                fs[-1].unlink()
    (OUT / "shots").mkdir(parents=True, exist_ok=True)
    (OUT / "shotlist.json").write_text(json.dumps(shot_list(), ensure_ascii=False, indent=1))
    with ThreadPoolExecutor(WORKERS) as ex:
        res = list(ex.map(lambda s: run(s, mode), shots))
    print(f"done {sum(res)}/{len(res)}")
    if mode == "still":
        collage(shot_list() if not only else shots)
