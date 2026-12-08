"""Self-verification & anti-slideshow audit for the stick-race videos.
Each video is decoded once, front to back (seeking with -ss can repeat a frame and fake a static pair).
1) 20 random consecutive frame pairs per video: pixel MSE must be > 0.5 (every pair is also checked).
2) Right safety margin: no character extends past x=1620 before it reaches the finish (engine joint data),
   finish crossings match the storyboard (+-0.2 s), and decoded frames are black at x>1660 before the first finish.
3) ffprobe: H.264 video + AAC audio, exact durations and frame counts; ls -lh."""
import json
import os
import random
import subprocess
import sys

import numpy as np

OUT = os.path.abspath(sys.argv[1])
SPEC = [('video_1_iq', 28.0, 1680), ('video_2_hp', 27.0, 1620), ('video_3_luck', 28.0, 1680)]
W, H = 1920, 1080


def scan(path, upto):
    """One sequential decode: MSE of every consecutive pair, and the right-margin max for frames < upto."""
    proc = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                            stdout=subprocess.PIPE)
    mse, dark, prev, f = [], [], None, 0
    while True:
        b = proc.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        a = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32)
        if prev is not None:
            mse.append(float(np.mean((a - prev) ** 2)))
        if f < upto:
            dark.append(float(a[:, 1660:, :].max()))
        prev, f = a, f + 1
    proc.wait()
    return mse, dark


def probe(path):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-count_frames',
                                   '-of', 'json', path], capture_output=True, check=True).stdout)
    v = [s for s in j['streams'] if s['codec_type'] == 'video'][0]
    a = [s for s in j['streams'] if s['codec_type'] == 'audio'][0]
    return v['codec_name'], int(v['nb_read_frames']), v['r_frame_rate'], a['codec_name'], float(j['format']['duration'])


rows, ok_all = [], True
rng = random.Random(2026)
for name, dur, nf in SPEC:
    path = os.path.join(OUT, name + '.mp4')
    st = json.load(open(os.path.join(OUT, name + '_stats.json')))
    end_t = {'video_1_iq': 26.0, 'video_2_hp': 25.0, 'video_3_luck': 26.0}[name]
    nrace = int(end_t * 60)
    # 2a) first finish crossing, from the engine's joint data
    maxx = np.array(st['maxx'])
    first_cross = nrace
    for i, fin in enumerate(st['finish']):
        crossed = np.nonzero(maxx[:nrace, i] >= 1600)[0]
        if fin is not None and len(crossed):
            first_cross = min(first_cross, int(crossed[0]))
    all_mse, dark = scan(path, first_cross)
    # 1) anti-slideshow MSE: 20 random consecutive pairs, plus every pair as a stricter check
    mses = [all_mse[f] for f in sorted(rng.sample(range(0, nf - 1), 20))]
    mse_ok = min(mses) > 0.5 and min(all_mse) > 0.5
    # 2) right safety margin
    margin_ok, cross_ok, notes = True, True, []
    for i, (who, fin) in enumerate(zip(st['names'], st['finish'])):
        col = maxx[:nrace, i]
        crossed = np.nonzero(col >= 1600)[0]
        fc = int(crossed[0]) if len(crossed) else nrace
        if fin is not None:
            if abs(fc / 60.0 - fin) > 0.2:
                cross_ok = False
                notes.append(f'{who} crossed at {fc / 60:.2f}s (storyboard {fin}s)')
        else:
            fc = nrace
        pre = col[:fc]
        if len(pre) and pre.max() > 1620:
            margin_ok = False
            notes.append(f'{who} reaches x={pre.max():.0f} before finishing')
    pix_ok = max(dark) < 30  # every decoded frame before the first finish is black at x > 1660
    if not pix_ok:
        notes.append(f'right margin lit (max {max(dark):.0f}) at {np.argmax(np.array(dark) >= 30) / 60:.2f}s')
    codec_v, nread, rate, codec_a, fdur = probe(path)
    fmt_ok = codec_v == 'h264' and codec_a == 'aac' and nread == nf and abs(fdur - dur) < 0.03 and rate == '60/1'
    ok = mse_ok and margin_ok and cross_ok and pix_ok and fmt_ok
    ok_all &= ok
    rows.append((name, f'{fdur:.2f}s', nread, f'{codec_v}+{codec_a}', f'{min(mses):.1f}', f'{np.median(mses):.1f}',
                 f'{min(all_mse):.2f}',
                 'OK' if margin_ok and cross_ok and pix_ok else 'FAIL', 'PASS' if ok else 'FAIL'))
    for n_ in notes:
        print('  note:', name, n_)
print(subprocess.run(['ls', '-lh'] + [os.path.join(OUT, n + '.mp4') for n, _, _ in SPEC], capture_output=True,
                     text=True).stdout)
hdr = ('video', 'duration', 'frames', 'codecs', 'min MSE (20)', 'median MSE (20)', 'min MSE (all)', 'right margin',
       'result')
w = [max(len(str(r[i])) for r in rows + [hdr]) for i in range(len(hdr))]
for r in [hdr] + rows:
    print(' | '.join(str(c).ljust(w[i]) for i, c in enumerate(r)))
sys.exit(0 if ok_all else 1)
