#!/usr/bin/env node
// GIF preview of a segment of an mp4.
// Usage: node scripts/gif_preview.mjs <input.mp4> <output.gif> [--start 10] [--dur 3] [--width 360] [--fps 12]
import {spawn, execFileSync} from 'node:child_process';
import {writeFileSync, statSync} from 'node:fs';
import gifenc from 'gifenc';

const {GIFEncoder, quantize, applyPalette} = gifenc;

const argv = process.argv.slice(2);
const pos = [];
const opt = {start: 0, dur: 3, width: 360, fps: 12};
for (let i = 0; i < argv.length; i++) {
	const a = argv[i];
	if (a.startsWith('--')) {
		const key = a.slice(2);
		if (!(key in opt)) throw new Error(`unknown option --${key}`);
		opt[key] = Number(argv[++i]);
		if (!Number.isFinite(opt[key])) throw new Error(`--${key} needs a number`);
	} else {
		pos.push(a);
	}
}
if (pos.length !== 2) {
	console.error('usage: node scripts/gif_preview.mjs <input.mp4> <output.gif> [--start 10] [--dur 3] [--width 360] [--fps 12]');
	process.exit(1);
}
const [input, output] = pos;

// Source size -> output size (height keeps aspect ratio, even number)
const probe = JSON.parse(
	execFileSync(
		'ffprobe',
		['-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', input],
		{encoding: 'utf8'},
	),
);
const srcW = probe.streams[0].width;
const srcH = probe.streams[0].height;
const W = Math.round(opt.width);
const H = 2 * Math.round((srcH * W) / srcW / 2);
const frameBytes = W * H * 4;
const delay = Math.round(1000 / opt.fps); // ms per frame

const ff = spawn(
	'ffmpeg',
	[
		'-v', 'error',
		'-ss', String(opt.start),
		'-t', String(opt.dur),
		'-i', input,
		'-vf', `fps=${opt.fps},scale=${W}:${H}:flags=lanczos`,
		'-f', 'rawvideo',
		'-pix_fmt', 'rgba',
		'-',
	],
	{stdio: ['ignore', 'pipe', 'inherit']},
);

const gif = GIFEncoder();
let pending = Buffer.alloc(0);
let frames = 0;
let ffError = null;

const encodeFrame = (buf) => {
	const rgba = new Uint8Array(buf.buffer, buf.byteOffset, buf.length);
	const palette = quantize(rgba, 256, {format: 'rgb565'});
	const index = applyPalette(rgba, palette, 'rgb565');
	// repeat: 0 = loop forever (written in the header on the first frame)
	gif.writeFrame(index, W, H, {palette, delay, repeat: 0});
	frames++;
};

ff.stdout.on('data', (chunk) => {
	pending = Buffer.concat([pending, chunk]);
	while (pending.length >= frameBytes) {
		// copy so the encoder never reads a buffer we later reuse
		encodeFrame(Buffer.from(pending.subarray(0, frameBytes)));
		pending = pending.subarray(frameBytes);
	}
});

ff.on('error', (err) => {
	ffError = err;
});

ff.on('close', (code) => {
	if (ffError || code !== 0) {
		console.error(`ffmpeg failed (exit ${code})${ffError ? `: ${ffError.message}` : ''}`);
		process.exit(1);
	}
	if (frames === 0) {
		console.error('no frames decoded: check --start/--dur against the video length');
		process.exit(1);
	}
	gif.finish();
	writeFileSync(output, Buffer.from(gif.bytes()));
	const size = statSync(output).size;
	console.log(`${output}`);
	console.log(`${frames} frames, ${W}x${H}, ${opt.fps} fps, ${(size / 1024).toFixed(1)} KB (${size} bytes)`);
});
