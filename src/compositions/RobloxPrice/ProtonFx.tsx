import React, {useLayoutEffect, useRef} from 'react';
// proton-engine ships its own typings (build/proton.d.ts).
import Proton, {Emitter} from 'proton-engine';

export const PROTON_PRESETS = [
	'sparks',
	'cyan',
	'gold',
	'money',
	'smoke',
	'confetti',
] as const;

export type ProtonPreset = (typeof PROTON_PRESETS)[number];

export type ProtonBurstProps = {
	frame: number;
	start: number;
	preset: ProtonPreset;
	x: number;
	y: number;
	width?: number;
	height?: number;
	duration?: number;
};

const FPS = 30;
const DT = 1 / FPS;

// ---------------------------------------------------------------------------
// Determinism helpers
// ---------------------------------------------------------------------------

const mulberry32 = (seed: number) => () => {
	seed = (seed + 0x6d2b79f5) | 0;
	let t = Math.imul(seed ^ (seed >>> 15), 1 | seed);
	t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
	return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
};

const hashSeed = (s: string) => {
	let h = 2166136261;
	for (let i = 0; i < s.length; i++) {
		h ^= s.charCodeAt(i);
		h = Math.imul(h, 16777619);
	}
	return h >>> 0;
};

const rr = (a: number, b: number) => a + Math.random() * (b - a);

// ---------------------------------------------------------------------------
// Presets: how many particles to spawn on each simulation step
// ---------------------------------------------------------------------------

type SpawnCtx = {
	emitter: any;
	i: number; // simulation step index (0 = first frame of the burst)
	x: number;
	y: number;
	W: number;
	H: number;
	dur: number;
	acc: number; // fractional emission accumulator (rate-based presets)
};

type Particle = any;

const add = (
	emitter: any,
	x: number,
	y: number,
	vx: number,
	vy: number,
	life: number,
	g: number,
	data: Record<string, unknown>,
): Particle => {
	const p: Particle = emitter.createParticle();
	p.p.set(x, y);
	p.v.set(vx, vy);
	p.a.set(0, 0);
	p.life = life;
	p.data.g = g;
	Object.assign(p.data, data);
	return p;
};

const SPARK_COLORS = ['#fff6b0', '#ffe14d', '#ffffff'];
const CONFETTI_COLORS = ['#ff4f6d', '#ffd23f', '#4fd1ff', '#7bff6b', '#c77dff', '#ff9f43'];

const PRESETS: Record<ProtonPreset, {damping: number; spawn: (c: SpawnCtx) => void}> = {
	sparks: {
		damping: 0.04,
		spawn: (c) => {
			if (c.i >= 8) return;
			for (let k = 0; k < 6; k++) {
				const a = rr(0, Math.PI * 2);
				const s = rr(500, 1100);
				add(c.emitter, c.x, c.y, Math.cos(a) * s, Math.sin(a) * s, rr(0.35, 0.6), 1400, {
					kind: 'spark',
					color: SPARK_COLORS[Math.floor(rr(0, SPARK_COLORS.length))],
				});
			}
		},
	},
	cyan: {
		damping: 0.05,
		spawn: (c) => {
			if (c.i === 0) {
				// ring burst
				for (let k = 0; k < 72; k++) {
					const a = (k * Math.PI * 2) / 72;
					const s = 420;
					add(c.emitter, c.x, c.y, Math.cos(a) * s, Math.sin(a) * s, 0.55, 0, {
						kind: 'glow',
						color: Math.random() < 0.5 ? '#7ff7ff' : '#00e5ff',
						size: 22,
					});
				}
			}
			if (c.i < 24) {
				// rising sparkles
				for (let k = 0; k < 2; k++) {
					const a = -Math.PI / 2 + rr(-0.6, 0.6);
					const s = rr(120, 260);
					add(c.emitter, c.x + rr(-60, 60), c.y + rr(-20, 20), Math.cos(a) * s * 0.3, Math.sin(a) * s, rr(0.8, 1.2), 0, {
						kind: 'glow',
						color: '#bff9ff',
						size: 12,
					});
				}
			}
		},
	},
	gold: {
		damping: 0.04,
		spawn: (c) => {
			if (c.i === 0) {
				for (let k = 0; k < 40; k++) {
					const a = -Math.PI / 2 + rr(-1.1, 1.1);
					const s = rr(380, 800);
					add(c.emitter, c.x, c.y, Math.cos(a) * s, Math.sin(a) * s, rr(1.0, 1.3), 1100, {
						kind: 'coin',
						color: '#ffd54a',
						phase: rr(0, Math.PI * 2),
					});
				}
			}
			// slow falling glitter after the burst
			if (c.i >= 6 && c.i < c.dur - 12) {
				add(c.emitter, c.x + rr(-260, 260), c.y + rr(-120, 60), rr(-20, 20), rr(40, 110), rr(1.2, 1.6), 0, {
					kind: 'glitter',
					color: '#fff2a8',
					phase: rr(0, Math.PI * 2),
				});
			}
		},
	},
	money: {
		damping: 0,
		spawn: (c) => {
			// continuous rain across the full width, for the whole burst
			c.acc += 2.2;
			while (c.acc >= 1) {
				c.acc -= 1;
				add(c.emitter, rr(0, c.W), rr(-120, -30), rr(-25, 25), rr(260, 380), 6.5, 0, {
					kind: 'bill',
					phase: rr(0, Math.PI * 2),
				});
			}
		},
	},
	smoke: {
		damping: 0.02,
		spawn: (c) => {
			if (c.i >= 5) return;
			for (let k = 0; k < 4; k++) {
				add(c.emitter, c.x + rr(-50, 50), c.y + rr(-30, 30), rr(-25, 25), rr(-120, -60), rr(1.2, 1.4), 0, {
					kind: 'puff',
					color: '#c8c8cd',
					size: rr(70, 110),
					phase: rr(0, Math.PI * 2),
				});
			}
		},
	},
	confetti: {
		damping: 0.03,
		spawn: (c) => {
			if (c.i >= 3) return;
			for (let k = 0; k < 30; k++) {
				const a = -Math.PI / 2 + rr(-1.2, 1.2);
				const s = rr(420, 950);
				add(c.emitter, c.x, c.y, Math.cos(a) * s, Math.sin(a) * s, rr(1.0, 1.4), 1300, {
					kind: 'paper',
					color: CONFETTI_COLORS[Math.floor(rr(0, CONFETTI_COLORS.length))],
					phase: rr(0, Math.PI * 2),
					spin: rr(-8, 8),
				});
			}
		},
	},
};

// ---------------------------------------------------------------------------
// Drawing (pure function of particle state, no randomness)
// ---------------------------------------------------------------------------

let billSprite: HTMLCanvasElement | null = null;

const getBillSprite = (): HTMLCanvasElement => {
	if (billSprite) return billSprite;
	const c = document.createElement('canvas');
	c.width = 150;
	c.height = 70;
	const g = c.getContext('2d');
	if (!g) return c;
	const r = 12;
	const x = 4;
	const y = 4;
	const w = 142;
	const h = 62;
	g.beginPath();
	g.moveTo(x + r, y);
	g.arcTo(x + w, y, x + w, y + h, r);
	g.arcTo(x + w, y + h, x, y + h, r);
	g.arcTo(x, y + h, x, y, r);
	g.arcTo(x, y, x + w, y, r);
	g.closePath();
	const grad = g.createLinearGradient(0, y, 0, y + h);
	grad.addColorStop(0, '#3fbf5f');
	grad.addColorStop(1, '#1f7a3a');
	g.fillStyle = grad;
	g.fill();
	g.lineWidth = 5;
	g.strokeStyle = '#0f4d22';
	g.stroke();
	g.strokeStyle = 'rgba(191,245,201,0.7)';
	g.lineWidth = 2;
	g.strokeRect(x + 10, y + 8, w - 20, h - 16);
	g.fillStyle = '#e8ffe0';
	g.font = 'bold 52px Arial, Helvetica, sans-serif';
	g.textAlign = 'center';
	g.textBaseline = 'middle';
	g.fillText('$', 75, 38);
	billSprite = c;
	return c;
};

const hexToRgb = (hex: string) => {
	const n = parseInt(hex.slice(1), 16);
	return {r: (n >> 16) & 255, g: (n >> 8) & 255, b: n & 255};
};

const rgba = (hex: string, a: number) => {
	const {r, g, b} = hexToRgb(hex);
	return `rgba(${r},${g},${b},${Math.max(0, Math.min(1, a))})`;
};

const drawParticle = (g: CanvasRenderingContext2D, p: Particle) => {
	const d = p.data;
	const age: number = p.age;
	const t = Math.min(1, age / p.life);
	const x: number = p.p.x;
	const y: number = p.p.y;

	switch (d.kind) {
		case 'spark': {
			const a = Math.pow(1 - t, 0.8);
			const vx: number = p.v.x;
			const vy: number = p.v.y;
			g.globalAlpha = a;
			g.strokeStyle = d.color;
			g.lineCap = 'round';
			g.lineWidth = 5 * (1 - t) + 1.5;
			g.beginPath();
			g.moveTo(x, y);
			g.lineTo(x - vx * 0.045, y - vy * 0.045);
			g.stroke();
			g.fillStyle = '#ffffff';
			g.beginPath();
			g.arc(x, y, 3.5 * (1 - t) + 1, 0, Math.PI * 2);
			g.fill();
			break;
		}
		case 'glow': {
			const a = Math.pow(1 - t, 0.7);
			const r: number = d.size;
			const grad = g.createRadialGradient(x, y, 0, x, y, r);
			grad.addColorStop(0, rgba(d.color, 1));
			grad.addColorStop(0.35, rgba(d.color, 0.45));
			grad.addColorStop(1, rgba(d.color, 0));
			g.globalAlpha = a;
			g.fillStyle = grad;
			g.beginPath();
			g.arc(x, y, r, 0, Math.PI * 2);
			g.fill();
			g.fillStyle = '#ffffff';
			g.beginPath();
			g.arc(x, y, 3.5 * a + 0.5, 0, Math.PI * 2);
			g.fill();
			break;
		}
		case 'coin': {
			const a = t < 0.6 ? 1 : 1 - (t - 0.6) / 0.4;
			const flip = Math.cos(d.phase + age * 9);
			g.globalAlpha = a;
			g.save();
			g.translate(x, y);
			g.scale(flip, 1);
			g.beginPath();
			g.arc(0, 0, 18, 0, Math.PI * 2);
			g.fillStyle = d.color;
			g.fill();
			g.lineWidth = 4;
			g.strokeStyle = '#b8860b';
			g.stroke();
			g.fillStyle = '#fff3b0';
			g.beginPath();
			g.arc(-6, -6, 4, 0, Math.PI * 2);
			g.fill();
			g.restore();
			break;
		}
		case 'glitter': {
			const twinkle = 0.5 + 0.5 * Math.sin(age * 14 + d.phase);
			const a = twinkle * (1 - t);
			const s = 7;
			g.globalAlpha = a;
			g.strokeStyle = d.color;
			g.lineWidth = 2;
			g.beginPath();
			g.moveTo(x - s, y);
			g.lineTo(x + s, y);
			g.moveTo(x, y - s);
			g.lineTo(x, y + s);
			g.stroke();
			break;
		}
		case 'bill': {
			const sprite = getBillSprite();
			const sway = Math.sin(age * 2.2 + d.phase) * 30;
			const flip = Math.cos(age * 5 + d.phase);
			const w = 96;
			const h = 45;
			g.globalAlpha = 1;
			g.save();
			g.translate(x + sway, y);
			g.rotate(0.35 * Math.sin(age * 2.6 + d.phase));
			g.scale(flip, 1);
			g.drawImage(sprite, -w / 2, -h / 2, w, h);
			g.restore();
			break;
		}
		case 'puff': {
			const a = 0.55 * (1 - t) * Math.min(1, t * 6);
			const r = d.size * (1 + t * 0.9);
			const grad = g.createRadialGradient(x, y, 0, x, y, r);
			grad.addColorStop(0, rgba(d.color, 1));
			grad.addColorStop(0.5, rgba(d.color, 0.5));
			grad.addColorStop(1, rgba(d.color, 0));
			g.globalAlpha = a;
			g.fillStyle = grad;
			g.beginPath();
			g.arc(x, y, r, 0, Math.PI * 2);
			g.fill();
			break;
		}
		case 'paper': {
			const flip = Math.cos(age * 10 + d.phase);
			g.globalAlpha = t < 0.7 ? 1 : 1 - (t - 0.7) / 0.3;
			g.save();
			g.translate(x, y);
			g.rotate(d.spin * age);
			g.scale(1, flip);
			g.fillStyle = d.color;
			g.fillRect(-7, -4, 14, 8);
			g.restore();
			break;
		}
		default:
			break;
	}
	g.globalAlpha = 1;
};

const COMPOSITE: Record<ProtonPreset, GlobalCompositeOperation> = {
	sparks: 'lighter',
	cyan: 'lighter',
	gold: 'lighter',
	money: 'source-over',
	smoke: 'source-over',
	confetti: 'source-over',
};

/**
 * Runs the whole simulation from step 0 to `steps` with fixed DT, using a seeded
 * Math.random, then draws the final state. Pure function of (preset, start, frame).
 */
const renderBurst = (
	g: CanvasRenderingContext2D,
	opts: {
		preset: ProtonPreset;
		start: number;
		steps: number;
		x: number;
		y: number;
		W: number;
		H: number;
		dur: number;
	},
) => {
	const spec = PRESETS[opts.preset];
	const prevRandom = Math.random;
	Math.random = mulberry32(hashSeed(`${opts.start}:${opts.preset}`));
	let proton: any = null;
	let emitter: any = null;
	try {
		proton = new Proton();
		emitter = new Emitter();
		emitter.bindEmitter = false; // particles are positioned explicitly
		emitter.stop(); // spawning is driven by our own step loop
		emitter.damping = spec.damping;
		proton.addEmitter(emitter);

		const ctx: SpawnCtx = {
			emitter,
			i: 0,
			x: opts.x,
			y: opts.y,
			W: opts.W,
			H: opts.H,
			dur: opts.dur,
			acc: 0,
		};

		for (let i = 0; i < opts.steps; i++) {
			ctx.i = i;
			spec.spawn(ctx);
			// gravity is consumed by the integrator each step, so re-apply it before every update
			for (const p of emitter.particles as Particle[]) p.a.y += p.data.g || 0;
			emitter.update(DT);
		}

		g.save();
		g.globalCompositeOperation = COMPOSITE[opts.preset];
		for (const p of emitter.particles as Particle[]) drawParticle(g, p);
		g.restore();
	} finally {
		Math.random = prevRandom;
		if (emitter) {
			emitter.removeAllParticles();
			proton?.removeEmitter(emitter);
		}
		proton?.pool?.destroy();
	}
};

// ---------------------------------------------------------------------------
// Component
// ---------------------------------------------------------------------------

export const ProtonBurst: React.FC<ProtonBurstProps> = ({
	frame,
	start,
	preset,
	x,
	y,
	width = 1080,
	height = 1920,
	duration = 45,
}) => {
	const ref = useRef<HTMLCanvasElement>(null);
	const active = frame >= start && frame < start + duration;

	useLayoutEffect(() => {
		const canvas = ref.current;
		if (!canvas) return;
		canvas.width = width;
		canvas.height = height;
		const g = canvas.getContext('2d');
		if (!g) return;
		g.clearRect(0, 0, width, height);
		if (frame < start || frame >= start + duration) return;
		renderBurst(g, {
			preset,
			start,
			steps: frame - start + 1,
			x,
			y,
			W: width,
			H: height,
			dur: duration,
		});
	}, [frame, start, preset, x, y, width, height, duration]);

	if (!active) return null;

	return (
		<canvas
			ref={ref}
			style={{
				position: 'absolute',
				left: 0,
				top: 0,
				width: '100%',
				height: '100%',
				pointerEvents: 'none',
			}}
		/>
	);
};
