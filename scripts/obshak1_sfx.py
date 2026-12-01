"""«Асфальт» — «Общак»: фон и эффекты синтезируются ffmpeg-генераторами (свой звук, CC0), мастер −14 LUFS.
Хвост TAIL с ударами сердца под финальный вопрос. Выход: public/audio/obshak1/{bed,sfx,mix}.wav"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/public/audio/obshak1"; S = f"{A}/sfx"; os.makedirs(S, exist_ok=True)
W = json.load(open(f"{ROOT}/src/obshak/words.json")); TAIL = 3.4; T = W["total"] + TAIL
L = {l["i"]: l["s"] for l in W["lines"]}
def word(line, stem):
    for w in W["words"]:
        if w["line"] == line and w["w"].lower().startswith(stem): return w["s"]
    return L[line]
def ff(*a): subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
def gen(name, src, af, d):
    ff("-f", "lavfi", "-i", src, "-t", str(d), "-af", af, "-ar", "44100", "-ac", "1", f"{S}/{name}.wav")
gen("drone", f"sine=f=55:d={T}", "volume=0.6,tremolo=f=0.13:d=0.5,lowpass=f=200", T)
gen("drone2", f"sine=f=77.8:d={T}", "volume=0.35,tremolo=f=0.11:d=0.7,lowpass=f=300", T)
gen("wind", f"anoisesrc=c=brown:a=0.6:d={T}", "bandpass=f=420:w=300,tremolo=f=0.21:d=0.8", T)
gen("fire", f"anoisesrc=c=white:a=0.3:d={T}", "highpass=f=1800,lowpass=f=6000,tremolo=f=13:d=0.9,volume=0.5", T)
gen("thump", "sine=f=48:d=0.5", "afade=t=out:d=0.45,volume=1.6", 0.5)
gen("beat", "sine=f=52:d=0.22", "afade=t=out:d=0.2,volume=1.8,lowpass=f=150", 0.22)
gen("crunch", "anoisesrc=c=pink:a=0.9:d=0.2", "bandpass=f=1800:w=1500,afade=t=in:d=0.01,afade=t=out:st=0.05:d=0.15", 0.2)
gen("lid", "sine=f=1900:d=0.4", "vibrato=f=30:d=0.6,afade=t=out:d=0.38,volume=0.4", 0.4)
gen("creak", "sine=f=330:d=0.6", "vibrato=f=12:d=0.9,tremolo=f=25:d=0.7,bandpass=f=700:w=500,afade=t=in:d=0.08,afade=t=out:st=0.3:d=0.3,volume=0.5", 0.6)
gen("slam", "anoisesrc=c=brown:a=0.9:d=0.25", "lowpass=f=600,afade=t=in:d=0.005,afade=t=out:st=0.03:d=0.2,aecho=0.6:0.4:25:0.3", 0.25)
gen("sniff", "anoisesrc=c=pink:a=0.5:d=0.35", "bandpass=f=2500:w=1500,afade=t=in:d=0.12,afade=t=out:st=0.15:d=0.2", 0.35)
ev = [("lid", 0.25, 0.5), ("thump", word(0, "иначе"), 0.6), ("thump", word(2, "запомни"), 0.8)]
ev += [("crunch", L[3] + 0.2 + k * 0.45, 0.35) for k in range(5)]
ev += [("crunch", L[4] + 0.1 + k * 0.5, 0.25) for k in range(3)]
ev += [("sniff", L[5] + 0.1, 0.5), ("sniff", word(5, "вернул") - 0.4, 0.4), ("thump", word(7, "кто"), 0.9)]
# дверь «Продуктов»: цикл SHOP_P как в World3D (чётный — вход, ph 0.72; нечётный — выход, ph 0.1)
P = 2.7
for n in range(int(L[4] / P) - 1, int(L[6] / P) + 2):
    to = (n + (0.72 if n % 2 == 0 else 0.1) - 0.15) * P
    if L[4] - 0.1 <= to <= L[6] - 0.3: ev += [("creak", to, 0.35), ("slam", to + 0.3 * P, 0.4)]
hb = W["total"] - 0.4
ev += [(("beat"), hb + k * 0.8 + d, 0.9) for k in range(5) for d in (0, 0.22)]
ins, flt = [], []
for k, (n, t, v) in enumerate(ev):
    ins += ["-i", f"{S}/{n}.wav"]; ms = int(max(t, 0) * 1000)
    flt.append(f"[{k}]volume={v},adelay={ms}|{ms}[e{k}]")
flt.append("".join(f"[e{k}]" for k in range(len(ev))) + f"amix={len(ev)}:normalize=0,apad,atrim=0:{T}[o]")
ff(*ins, "-filter_complex", ";".join(flt), "-map", "[o]", f"{A}/sfx.wav")
ff("-i", f"{S}/drone.wav", "-i", f"{S}/drone2.wav", "-i", f"{S}/wind.wav", "-i", f"{S}/fire.wav", "-filter_complex",
   f"[3]volume=0.35[f];[0][1][2][f]amix=4:normalize=0,afade=t=in:d=1.0,afade=t=out:st={T-1.5}:d=1.5[o]", "-map", "[o]", f"{A}/bed.wav")
ff("-i", f"{A}/voice.wav", "-af", f"apad,atrim=0:{T}", f"{A}/voice_t.wav")
def lufs(p):
    o = subprocess.run(["ffmpeg", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
lv, lb, ls = lufs(f"{A}/voice_t.wav"), lufs(f"{A}/bed.wav"), lufs(f"{A}/sfx.wav")
gb = (lv - 19) - lb; gs = (lv - 13) - ls
ff("-i", f"{A}/voice_t.wav", "-i", f"{A}/bed.wav", "-i", f"{A}/sfx.wav", "-filter_complex",
   f"[1]volume={gb:.2f}dB[b];[2]volume={gs:.2f}dB[s];[0][b][s]amix=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.9dB,alimiter=limit=0.84:level=false[o]",
   "-map", "[o]", "-ar", "44100", "-ac", "2", f"{A}/mix.wav")
os.remove(f"{A}/voice_t.wav")
print(f"T {T:.2f} voice {lv} mix {lufs(f'{A}/mix.wav')} LUFS")
