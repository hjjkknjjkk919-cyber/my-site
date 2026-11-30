"""«Сеанс в восемь»: фон и эффекты синтезируются ffmpeg-генераторами (свой звук, CC0), затем мастер −14 LUFS.
Фон ~19 дБ тише голоса. Выход: public/audio/seans1/{bed,sfx,mix}.wav"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = f"{ROOT}/public/audio/seans1"; S = f"{A}/sfx"; os.makedirs(S, exist_ok=True)
W = json.load(open(f"{ROOT}/src/seans/words.json")); T = W["total"]; L = {l["i"]: l["s"] for l in W["lines"]}
def word(line, stem):
    for w in W["words"]:
        if w["line"] == line and w["w"].lower().startswith(stem): return w["s"]
    return L[line]
def ff(*a): subprocess.run(["ffmpeg", "-y", "-v", "error", *a], check=True)
def gen(name, src, af, d):
    ff("-f", "lavfi", "-i", src, "-t", str(d), "-af", af, "-ar", "44100", "-ac", "1", f"{S}/{name}.wav")
# --- генерация эффектов ---
gen("drone", f"sine=f=55:d={T}", f"volume=0.6,tremolo=f=0.13:d=0.5,lowpass=f=200", T)
gen("drone2", f"sine=f=82.4:d={T}", f"volume=0.35,tremolo=f=0.11:d=0.7,lowpass=f=300", T)
gen("rumble", f"anoisesrc=c=brown:a=0.5:d={T}", "lowpass=f=120,volume=0.8", T)
gen("rain", f"anoisesrc=c=pink:a=0.35:d={T}", "highpass=f=900,lowpass=f=7000,tremolo=f=9:d=0.15", T)
gen("wind", f"anoisesrc=c=brown:a=0.6:d=14", "bandpass=f=420:w=300,tremolo=f=0.25:d=0.8,afade=t=in:d=2,afade=t=out:st=11:d=3", 14)
gen("static", "anoisesrc=c=white:a=0.25:d=4", "highpass=f=2500,tremolo=f=50:d=0.3,afade=t=out:st=3:d=1", 4)
gen("click", "anoisesrc=c=white:a=0.9:d=0.12", "highpass=f=1500,afade=t=out:d=0.08,aecho=0.6:0.4:18:0.4", 0.12)
gen("tick", "sine=f=2200:d=0.03", "afade=t=out:d=0.03,volume=0.6", 0.03)
gen("thump", "sine=f=48:d=0.5", "afade=t=out:d=0.45,volume=1.6", 0.5)
gen("rip", "anoisesrc=c=pink:a=0.8:d=0.6", "bandpass=f=2500:w=2000,tremolo=f=40:d=0.9,afade=t=in:d=0.05,afade=t=out:st=0.3:d=0.3", 0.6)
gen("creak", "sine=f=310:d=1.2", "vibrato=f=11:d=0.9,tremolo=f=23:d=0.7,bandpass=f=600:w=500,afade=t=in:d=0.2,afade=t=out:st=0.7:d=0.5,volume=0.5", 1.2)
gen("sweep", "anoisesrc=c=pink:a=0.6:d=0.45", "bandpass=f=3000:w=2500,afade=t=in:d=0.15,afade=t=out:st=0.15:d=0.3", 0.45)
gen("step", "anoisesrc=c=brown:a=0.9:d=0.18", "lowpass=f=900,highpass=f=120,afade=t=in:d=0.01,afade=t=out:st=0.04:d=0.14", 0.18)
# связка ключей: несколько металлических «звяков»
for k, f in enumerate([2850, 3420, 4100]):
    gen(f"jg{k}", f"sine=f={f}:d=0.35", "afade=t=out:d=0.33,volume=0.35", 0.35)
ff("-i", f"{S}/jg0.wav", "-i", f"{S}/jg1.wav", "-i", f"{S}/jg2.wav", "-filter_complex",
   "[1]adelay=60[b];[2]adelay=140[c];[0][b][c]amix=3:normalize=0,aecho=0.7:0.5:35:0.3", f"{S}/jingle.wav")
# --- расстановка по словам ---
ev = [("static", 0.0, 0.5), ("click", word(1, "замок") + 0.1, 0.5), ("jingle", word(2, "ключ"), 0.35),
      ("wind", L[3] - 0.5, 0.35)]
ev += [("step", L[3] + 0.4 + k * 0.55, 0.3) for k in range(5)]
ev += [("sweep", word(3, "замёл") + k * 0.5, 0.25) for k in range(3)]
ev += [("thump", word(5, "сапог"), 0.6), ("rip", word(6, "афишу"), 0.35), ("click", word(6, "замок"), 0.5),
       ("wind", L[8] - 0.5, 0.3), ("thump", word(8, "спросим"), 0.7), ("wind", L[9], 0.3)]
ev += [("step", L[10] + 0.2 + k * 0.5, 0.3) for k in range(4)]
ev += [("jingle", word(11, "связке"), 0.4), ("creak", L[15] + 0.6, 0.5), ("thump", word(17, "сапог"), 0.6), ("static", L[18] + 2.0, 0.45)]
ev += [("tick", L[18] + k * 1.0, 0.5) for k in range(6)]
ins, flt = [], []
for k, (n, t, v) in enumerate(ev):
    ins += ["-i", f"{S}/{n}.wav"]; ms = int(max(t, 0) * 1000)
    flt.append(f"[{k}]volume={v},adelay={ms}|{ms}[e{k}]")
flt.append("".join(f"[e{k}]" for k in range(len(ev))) + f"amix={len(ev)}:normalize=0,apad,atrim=0:{T}[o]")
ff(*ins, "-filter_complex", ";".join(flt), "-map", "[o]", f"{A}/sfx.wav")
ff("-i", f"{S}/drone.wav", "-i", f"{S}/drone2.wav", "-i", f"{S}/rumble.wav", "-i", f"{S}/rain.wav", "-filter_complex",
   f"[3]volume=0.5[r];[0][1][2][r]amix=4:normalize=0,afade=t=in:d=1.5,afade=t=out:st={T-2}:d=2[o]", "-map", "[o]", f"{A}/bed.wav")
def lufs(p):
    o = subprocess.run(["ffmpeg", "-i", p, "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", o)[-1])
lv, lb, ls = lufs(f"{A}/voice.wav"), lufs(f"{A}/bed.wav"), lufs(f"{A}/sfx.wav")
gb = (lv - 19) - lb; gs = (lv - 14) - ls  # фон −19 дБ, редкие эффекты −14 дБ от голоса (интегрально, они короткие)
ff("-i", f"{A}/voice.wav", "-i", f"{A}/bed.wav", "-i", f"{A}/sfx.wav", "-filter_complex",
   f"[1]volume={gb:.2f}dB[b];[2]volume={gs:.2f}dB[s];[0][b][s]amix=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.9dB,alimiter=limit=0.84:level=false[o]",
   "-map", "[o]", "-ar", "44100", "-ac", "2", f"{A}/mix.wav")
print(f"voice {lv} bed {lb}->{lb+gb:.1f} sfx {ls}->{ls+gs:.1f} mix {lufs(f'{A}/mix.wav')} LUFS")
