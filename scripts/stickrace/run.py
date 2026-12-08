"""Render all three stick-race videos (in parallel), synthesize audio, mux, then verify.
usage: python3 run.py [outdir] [v1_iq,v2_hp,v3_luck]"""
import importlib
import multiprocessing as mp
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', 'research_output',
                                                                            'stickrace')
MODS = sys.argv[2].split(',') if len(sys.argv) > 2 else ['v1_iq', 'v2_hp', 'v3_luck']


def job(modname):
    import engine
    import audio
    t0 = time.time()
    scene = importlib.import_module(modname).SCENE()
    vtmp = os.path.join(OUT, f'.{scene.name}_video.mp4')
    wav = os.path.join(OUT, f'.{scene.name}.wav')
    stats = os.path.join(OUT, f'{scene.name}_stats.json')
    steps = engine.render(scene, vtmp, stats_path=stats)
    audio.build(scene, steps, wav)
    final = os.path.join(OUT, f'{scene.name}.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', vtmp, '-i', wav, '-map', '0:v', '-map', '1:a',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{scene.dur:.3f}', '-movflags', '+faststart',
                    final], check=True)
    os.remove(vtmp)
    os.remove(wav)
    return f'{scene.name}: {time.time() - t0:.0f}s'


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    with mp.Pool(len(MODS)) as pool:
        for r in pool.imap_unordered(job, MODS):
            print('done', r, flush=True)
    subprocess.run([sys.executable, os.path.join(HERE, 'verify.py'), OUT], check=False)
