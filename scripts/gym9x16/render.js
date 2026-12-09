/* End-to-end pipeline: headless Chromium (Playwright) renders index.html frame by frame,
   PNG frames are piped to ffmpeg (image2pipe), Web Audio is rendered offline in the page,
   loudness-normalised to -14 LUFS (two-pass loudnorm), muxed, then verified.
   usage: node render.js [outdir] */
'use strict';
const { chromium } = require('playwright');
const { spawn, spawnSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const OUT = path.resolve(process.argv.slice(2).find((a) => !a.startsWith('--')) || path.join(__dirname, '..', '..', 'research_output', 'gym9x16'));
const NAME = 'video_1_gym_9x16_v3', AUDIO_ONLY = process.argv.includes('--audio-only');
const STILLS = { 756: 'v3_frame_12_agg_fullscreen.png', 1290: 'v3_frame_21_ego_rebirth_fullscreen.png', 1950: 'v3_frame_32_win.png' };

function run(cmd, args) {
  const r = spawnSync(cmd, args, { encoding: 'utf8', maxBuffer: 64 << 20 });
  if (r.status !== 0) throw new Error(`${cmd} failed: ${r.stderr}`);
  return r;
}

async function main() {
  fs.mkdirSync(OUT, { recursive: true });
  const t0 = Date.now();
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  const errors = [];
  page.on('pageerror', (e) => errors.push(e.message));
  await page.goto('file://' + path.join(__dirname, 'index.html'));
  await page.evaluate(() => window.ready);
  const meta = await page.evaluate(() => window.META);

  // 1) audio: Web Audio offline render -> WAV -> two-pass loudnorm to -14 LUFS
  const sfxDir = path.join(__dirname, 'sfx'), sfx = {};
  for (const f of fs.readdirSync(sfxDir)) if (f.endsWith('.mp3')) sfx[f.slice(0, -4)] = fs.readFileSync(path.join(sfxDir, f)).toString('base64');
  await page.evaluate((m) => { window.SFX_B64 = m; }, sfx);
  const au = await page.evaluate(() => window.renderAudio());
  const raw = path.join(OUT, `.${NAME}_raw.wav`), norm = path.join(OUT, `.${NAME}_norm.wav`);
  fs.writeFileSync(raw, Buffer.from(au.b64, 'base64'));
  const p1 = run('ffmpeg', ['-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-']).stderr;
  const m = JSON.parse(p1.slice(p1.lastIndexOf('{'), p1.lastIndexOf('}') + 1));
  run('ffmpeg', ['-y', '-loglevel', 'error', '-i', raw, '-af',
    `loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=${m.input_i}:measured_TP=${m.input_tp}:measured_LRA=${m.input_lra}:measured_thresh=${m.input_thresh}:offset=${m.target_offset}:linear=true`,
    '-ar', '48000', '-ac', '2', norm]);
  console.log(`audio: ${au.events} events, pre-norm ${m.input_i} LUFS -> -14 LUFS (${((Date.now() - t0) / 1000).toFixed(0)}s)`);

  // 2) video: deterministic frame stepping, PNG frames piped to ffmpeg
  const vtmp = path.join(OUT, `.${NAME}_video.mp4`);
  if (AUDIO_ONLY) { // re-mux new audio onto the video stream of the last render (frames are deterministic)
    fs.renameSync(path.join(OUT, NAME + '.mp4'), vtmp);
    await page.evaluate(() => { resetSim(); simulateTo(NF - 1); });
  } else {
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-vcodec', 'png', '-r', String(meta.FPS), '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', String(meta.FPS), vtmp],
    { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => ff.on('close', (c) => (c === 0 ? res() : rej(new Error('ffmpeg exit ' + c)))));
  for (let f = 0; f < meta.NF; f++) {
    await page.evaluate((t) => window.renderAtTime(t), f / meta.FPS);
    const png = await page.screenshot({ type: 'png' });
    if (STILLS[f]) fs.writeFileSync(path.join(OUT, STILLS[f]), png);
    if (!ff.stdin.write(png)) await new Promise((r) => ff.stdin.once('drain', r));
    if (f % 240 === 0) console.log(`frame ${f}/${meta.NF} (${((Date.now() - t0) / 1000).toFixed(0)}s)`);
  }
  ff.stdin.end();
  await done;
  }
  const rigStats = await page.evaluate(() => window.rigStats());
  await browser.close();
  if (errors.length) throw new Error('page errors: ' + errors.join('; '));

  // 3) mux H.264 + AAC
  const final = path.join(OUT, NAME + '.mp4');
  run('ffmpeg', ['-y', '-loglevel', 'error', '-i', vtmp, '-i', norm, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', meta.DUR.toFixed(3), '-movflags', '+faststart', final]);
  for (const f of [raw, norm, vtmp]) fs.unlinkSync(f);
  console.log(`render done in ${((Date.now() - t0) / 1000).toFixed(0)}s`);

  // 4) verify
  verify(final, rigStats, meta);
}

function verify(final, rig, meta) {
  const rows = [], fails = [];
  const pj = JSON.parse(run('ffprobe', ['-v', 'error', '-count_frames', '-show_streams', '-show_format', '-of', 'json', final]).stdout);
  const v = pj.streams.find((s) => s.codec_type === 'video'), a = pj.streams.find((s) => s.codec_type === 'audio');
  const dur = parseFloat(pj.format.duration), frames = parseInt(v.nb_read_frames, 10);
  const lr = run('ffmpeg', ['-hide_banner', '-nostats', '-i', final, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr;
  const lufs = parseFloat(lr.match(/I:\s+(-?[\d.]+) LUFS/g).pop().match(/-?[\d.]+/)[0]);
  const tp = parseFloat(lr.match(/Peak:\s+(-?[\d.]+) dBFS/g).pop().match(/-?[\d.]+/)[0]);
  const vok = v.codec_name === 'h264' && v.width === 1080 && v.height === 1920 && v.r_frame_rate === '60/1' && frames === meta.NF && Math.abs(dur - meta.DUR) < 0.03;
  const aok = a && a.codec_name === 'aac' && a.sample_rate === '48000' && a.channels === 2 && Math.abs(lufs + 14) <= 1.0 && tp <= -0.5;
  if (!vok) fails.push('video stream');
  if (!aok) fails.push('audio stream/loudness');
  const size = (p) => run('ls', ['-lh', p]).stdout.split(/\s+/)[4];
  rows.push([path.basename(final), `${v.width}x${v.height}`, `${v.r_frame_rate} fps, ${frames} fr`, `${dur.toFixed(2)}s`,
    `${v.codec_name}+${a ? a.codec_name : '-'} ${lufs.toFixed(1)} LUFS, TP ${tp.toFixed(1)}`, size(final), vok && aok ? 'PASS' : 'FAIL']);
  for (const [f, name] of Object.entries(STILLS)) {
    const p = path.join(OUT, name);
    const s = JSON.parse(run('ffprobe', ['-v', 'error', '-show_streams', '-of', 'json', p]).stdout).streams[0];
    // safe zones (three-column frames only): y < 200 and y > 1540 must stay black; full-screen frames fill the whole picture
    const full = name.includes('fullscreen');
    const rawPx = spawnSync('ffmpeg', ['-loglevel', 'error', '-i', p, '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], { maxBuffer: 64 << 20 }).stdout;
    let mx = 0;
    for (let y = 14; y < 1906; y++) {
      if (full || (y >= 200 && y <= 1540)) continue;
      for (let x = 14; x < 1066; x++) mx = Math.max(mx, rawPx[y * 1080 + x]);
    }
    const ok = s.codec_name === 'png' && s.width === 1080 && s.height === 1920 && mx < 16;
    if (!ok) fails.push(name + (mx >= 16 ? ` (safe zone max ${mx})` : ''));
    rows.push([name, `${s.width}x${s.height}`, `t=${(f / meta.FPS).toFixed(1)}s`, '-', full ? 'png, full-screen' : `png, safe-zone max ${mx}`, size(p), ok ? 'PASS' : 'FAIL']);
  }
  const rigOk = rig.maxElbow <= 115 && rig.minKneeFwd > 0;
  if (!rigOk) fails.push('rig limits');
  rows.push(['rig check', '-', '-', '-', `max elbow ${rig.maxElbow.toFixed(1)} deg (<=115), knees fwd ${rig.minKneeFwd.toFixed(2)}`, '-', rigOk ? 'PASS' : 'FAIL']);
  console.log(run('ls', ['-lh', OUT]).stdout);
  const hdr = ['file', 'resolution', 'rate / frames', 'duration', 'codecs / notes', 'size', 'result'];
  const w = hdr.map((h, i) => Math.max(h.length, ...rows.map((r) => String(r[i]).length)));
  for (const r of [hdr, ...rows]) console.log(r.map((c, i) => String(c).padEnd(w[i])).join(' | '));
  if (fails.length) { console.log('FAILED: ' + fails.join(', ')); process.exitCode = 1; }
}

main().catch((e) => { console.error(e); process.exit(1); });
