#!/usr/bin/env python3
"""Download CC0 / CC-BY sound effects from Openverse into public/audio/sfx/openverse/.
Writes LICENSES.md with attribution (required for CC-BY). No personal data is sent."""
import json, os, re, sys, time, urllib.parse, urllib.request
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "audio", "sfx", "openverse")
Q = {  # name: (query, how many)
 "rain_heavy": ("heavy rain", 2), "rain_leaves": ("rain on leaves", 2), "thunder": ("thunder", 2),
 "jungle_night": ("jungle night insects", 2), "crickets": ("crickets night", 1), "wind": ("wind howling", 1),
 "waves": ("ocean waves beach", 2), "fire": ("campfire crackling", 2), "fire_hiss": ("fire extinguish hiss water", 1),
 "steps_rock": ("footsteps rock gravel", 2), "steps_sand": ("footsteps sand", 1), "steps_leaves": ("footsteps leaves forest", 1),
 "snake_hiss": ("snake hiss", 2), "rattle": ("rattlesnake", 1), "stone_drag": ("stone scrape drag", 2),
 "stick_snap": ("stick snap branch break", 2), "wood_chop": ("wood chop axe", 1), "dig": ("digging dirt shovel", 1),
 "water_pour": ("water pour", 1), "gulp": ("drinking gulp swallow", 2), "boil": ("boiling water bubbling", 1),
 "splash": ("water splash", 1), "leaves_rustle": ("leaves rustle bush", 2), "cloth": ("cloth rustle clothes", 1),
 "radio_static": ("radio static noise", 2), "radio_beep": ("walkie talkie beep", 1), "heartbeat": ("heartbeat", 2),
 "breath": ("heavy breathing", 2), "knife": ("knife cut", 1), "whoosh": ("whoosh swoosh", 2), "impact": ("cinematic impact hit", 2),
}
def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "sfx-fetch/1.0"})
            with urllib.request.urlopen(req, timeout=40) as r: return r.read()
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(4 * (i + 1))
def main():
    os.makedirs(OUT, exist_ok=True)
    lic = ["# Openverse SFX — лицензии и атрибуция", "", "CC-BY требует указать автора в описании ролика.", "",
           "| файл | название | автор | лицензия | источник |", "|---|---|---|---|---|"]
    for name, (q, n) in Q.items():
        p = urllib.parse.urlencode({"q": q, "license": "cc0,by", "page_size": 20})
        try: res = json.loads(get("https://api.openverse.org/v1/audio/?" + p))["results"]
        except Exception as e: print("FAIL search", name, e); continue
        res = [r for r in res if r.get("duration") and 800 < r["duration"] < 45000 and r.get("url")]
        res.sort(key=lambda r: (r["license"] != "cc0", -(r.get("bit_rate") or 0)))
        k = 0
        for r in res:
            if k >= n: break
            ext = (r.get("filetype") or r["url"].rsplit(".", 1)[-1] or "mp3").lower()[:4]
            fn = f"{name}_{k+1}.{ext}"
            try: data = get(r["url"])
            except Exception as e: print("FAIL dl", fn, e); continue
            if len(data) < 4000: continue
            open(os.path.join(OUT, fn), "wb").write(data); k += 1
            t = re.sub(r"[|\n]", " ", r.get("title") or "")
            lic.append(f"| {fn} | {t} | {r.get('creator') or '?'} | {r['license'].upper()} {r.get('license_version') or ''} | {r.get('foreign_landing_url') or r['url']} |")
            print("ok", fn, r["license"], round(r["duration"] / 1000, 1), "s")
        time.sleep(1.2)
    open(os.path.join(OUT, "LICENSES.md"), "w").write("\n".join(lic) + "\n")
if __name__ == "__main__": main()
