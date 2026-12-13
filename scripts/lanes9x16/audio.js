/* Web Audio foley for the lanes shorts (truck / boulder), rendered offline in Chromium (OfflineAudioContext).
   window.renderAudio() -> base64 16-bit stereo WAV at 48 kHz, peak-limited to -1 dBFS.
   Loudness is normalised to -14 LUFS afterwards with ffmpeg loudnorm. */
'use strict';
(function () {
  const SR = 48000;
  let seed = 7;
  const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };

  function makeIR(ac, dur, decay) {
    const n = Math.floor(SR * dur), b = ac.createBuffer(2, n, SR);
    for (let c = 0; c < 2; c++) {
      const d = b.getChannelData(c);
      let lp = 0;
      for (let i = 0; i < n; i++) { lp = lp * 0.55 + (rnd() * 2 - 1) * 0.45; d[i] = lp * Math.pow(1 - i / n, decay); }
    }
    return b;
  }

  window.renderAudio = async function () {
    const DUR = window.META.DUR, ac = new OfflineAudioContext(2, SR * DUR, SR);
    const ev = window.getAudioEvents();
    // ElevenLabs one-shots (screams, laughs, crack, wheeze...) handed over as base64 by render.js
    const BUF = {};
    for (const [name, b64] of Object.entries(window.SFX_B64 || {})) {
      const bin = atob(b64), u8 = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
      const b = await ac.decodeAudioData(u8.buffer);
      let pk = 1e-6; for (let c = 0; c < b.numberOfChannels; c++) { const d = b.getChannelData(c); for (let i = 0; i < d.length; i++) pk = Math.max(pk, Math.abs(d[i])); }
      b.norm = 0.9 / pk; BUF[name] = b;
    }
    const master = ac.createGain(); master.gain.value = 0.7;
    const warm = ac.createBiquadFilter(); warm.type = 'lowpass'; warm.frequency.value = 9000; warm.Q.value = 0.5;
    const comp = ac.createDynamicsCompressor();
    comp.threshold.value = -18; comp.knee.value = 10; comp.ratio.value = 3; comp.attack.value = 0.004; comp.release.value = 0.25;
    master.connect(warm); warm.connect(comp); comp.connect(ac.destination);
    const rev = ac.createConvolver(); rev.buffer = makeIR(ac, 2.6, 3.0);
    const revG = ac.createGain(); revG.gain.value = 0.32; rev.connect(revG); revG.connect(master);
    const NB = ac.createBuffer(1, SR * 2, SR); { const d = NB.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = rnd() * 2 - 1; }
    const shaper = (k) => { const ws = ac.createWaveShaper(), c = new Float32Array(1024); for (let i = 0; i < 1024; i++) { const x = i / 511.5 - 1; c[i] = Math.tanh(k * x) / Math.tanh(k); } ws.curve = c; return ws; };

    function out(pan, wet) {
      const p = ac.createStereoPanner(); p.pan.value = pan; p.connect(master);
      if (wet) { const s = ac.createGain(); s.gain.value = wet; p.connect(s); s.connect(rev); }
      return p;
    }
    function envGain(t, peak, att, dec, hold = 0) {
      const g = ac.createGain();
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(peak, t + att);
      if (hold) g.gain.setValueAtTime(peak, t + att + hold);
      g.gain.exponentialRampToValueAtTime(0.0001, t + att + hold + dec);
      return g;
    }
    function osc(type, t, f0, f1, glide, dur, peak, att, dec, dest) {
      const o = ac.createOscillator(); o.type = type;
      o.frequency.setValueAtTime(f0, t); if (f1 && f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + glide);
      const g = envGain(t, peak, att, dec); o.connect(g); g.connect(dest); o.start(t); o.stop(t + dur);
      return o;
    }
    function noise(t, dur, peak, att, dec, ftype, f, q, dest, f1) {
      const s = ac.createBufferSource(); s.buffer = NB; s.loop = true;
      const bq = ac.createBiquadFilter(); bq.type = ftype; bq.frequency.setValueAtTime(f, t); bq.Q.value = q || 0.7;
      if (f1) bq.frequency.exponentialRampToValueAtTime(f1, t + dur);
      const g = envGain(t, peak, att, dec); s.connect(bq); bq.connect(g); g.connect(dest);
      s.start(t, rnd() * 1.5); s.stop(t + dur + 0.05);
    }

    const S = {
      sub(e) {
        const d = out(e.pan, 0.12);
        osc('sine', e.t, 64, 29, 0.9, 2.0, 0.95 * e.g, 0.006, 1.8, d);
        osc('sine', e.t, 128, 70, 0.4, 0.5, 0.25 * e.g, 0.004, 0.35, d);
        noise(e.t, 0.06, 0.25 * e.g, 0.002, 0.05, 'lowpass', 1600, 0.7, d);
      },
      clank(e) {
        const w = e.w || 1, d = out(e.pan, 0.22), lp = ac.createBiquadFilter();
        lp.type = 'lowpass'; lp.frequency.value = 5200; lp.connect(d);
        const f0 = 300 / Math.sqrt(w), parts = [[1, 0.5, 0.42], [2.76, 0.3, 0.3], [5.4, 0.16, 0.2], [8.93, 0.09, 0.13], [13.3, 0.05, 0.08]];
        for (const [m, a, dec] of parts) osc('sine', e.t, f0 * m * (1 + (rnd() - 0.5) * 0.02), 0, 0, dec * w * 1.6 + 0.05, a * e.g * 0.6, 0.002, dec * w, lp);
        noise(e.t, 0.05, 0.35 * e.g, 0.001, 0.04, 'bandpass', 2600, 1.1, d);
        osc('sine', e.t, 110 / Math.sqrt(w), 48, 0.18, 0.4, 0.6 * e.g * Math.min(1.3, w), 0.003, 0.22, d);
      },
      plate(e) {
        S.clank({ ...e, w: 2.1 });
        const d = out(e.pan, 0.5);
        osc('sine', e.t, 52, 34, 1.0, 1.6, 0.8 * e.g, 0.004, 1.4, d);
        noise(e.t, 0.4, 0.45 * e.g, 0.002, 0.35, 'lowpass', 900, 0.7, d);
      },
      unrack(e) {
        S.clank({ ...e, w: 1.9 });
        const d = out(e.pan, 0.3), lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 380; lp.connect(d);
        osc('sawtooth', e.t, 62, 88, 0.6, 0.9, 0.18 * e.g, 0.05, 0.7, lp);
      },
      slam(e) {
        S.clank({ ...e, w: 2.4, g: e.g });
        const d = out(e.pan, 0.75);
        osc('sine', e.t, 46, 27, 1.6, 2.4, 1.0 * e.g, 0.003, 2.2, d);
        noise(e.t, 0.6, 0.55 * e.g, 0.002, 0.5, 'lowpass', 700, 0.7, d);
        noise(e.t, 0.08, 0.3 * e.g, 0.001, 0.07, 'bandpass', 3200, 1.2, d);
      },
      breath(e) { // one ragged breath: band-passed air, slow attack (no voice)
        const d = out(e.pan, 0.18), dur = e.dur || 0.55;
        noise(e.t, dur, 0.16 * e.g, dur * 0.35, dur * 0.6, 'bandpass', e.f || 950, 0.9, d, (e.f || 950) * 0.6);
      },
      bam(e) { // chest-rattling sub-bass punch: 85 Hz -> 32 Hz sweep over 0.22 s + transient click
        const d = out(e.pan, 0.2);
        osc('sine', e.t, 85, 32, 0.22, 0.9, 1.0 * e.g, 0.002, 0.55, d);
        osc('triangle', e.t, 170, 60, 0.12, 0.4, 0.28 * e.g, 0.001, 0.18, d);
        noise(e.t, 0.03, 0.45 * e.g, 0.0005, 0.02, 'highpass', 1800, 0.8, d);
        noise(e.t, 0.35, 0.3 * e.g, 0.002, 0.3, 'lowpass', 420, 0.7, d);
      },
      flick(e) {
        const d = out(e.pan, 0.08);
        noise(e.t, 0.05, 0.22 * e.g, 0.002, 0.045, 'bandpass', 3600, 0.9, d);
        noise(e.t + 0.03, 0.4, 0.05 * e.g, 0.12, 0.25, 'bandpass', 1500, 1.5, d, 3800);
      },
      paper(e) {
        const d = out(e.pan, 0.1);
        for (let i = 0; i < 6; i++) noise(e.t + i * 0.011 + rnd() * 0.006, 0.02, (0.12 + rnd() * 0.16) * e.g, 0.001, 0.015, 'highpass', 2400 + rnd() * 2000, 0.8, d);
        osc('sine', e.t, 210, 150, 0.05, 0.1, 0.12 * e.g, 0.002, 0.06, d);
      },
      smp(e) {
        const b = BUF[e.name]; if (!b) return;
        const src = ac.createBufferSource(); src.buffer = b;
        const dur = Math.min(e.dur || b.duration, b.duration), g = ac.createGain(), pk = e.g * b.norm * 0.8;
        g.gain.setValueAtTime(pk, e.t); g.gain.setValueAtTime(pk, e.t + Math.max(0.01, dur - 0.12)); g.gain.linearRampToValueAtTime(0.0001, e.t + dur);
        if (e.lp) { const f = ac.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = e.lp; f.Q.value = 0.7; src.connect(f); f.connect(g); } else src.connect(g);
        g.connect(out(e.pan, e.wet === undefined ? 0.14 : e.wet)); src.start(e.t); src.stop(e.t + dur + 0.01);
      },
      step(e) { const d = out(e.pan, 0.1); osc('sine', e.t, 95, 55, 0.06, 0.12, 0.35 * e.g, 0.003, 0.08, d); noise(e.t, 0.04, 0.08 * e.g, 0.002, 0.03, 'bandpass', 1800, 1, d); },
      thud(e) { const d = out(e.pan, 0.35); osc('sine', e.t, 70, 32, 0.3, 0.6, 0.95 * e.g, 0.004, 0.5, d); noise(e.t, 0.3, 0.5 * e.g, 0.003, 0.25, 'lowpass', 600, 0.7, d); noise(e.t, 0.05, 0.25 * e.g, 0.001, 0.04, 'bandpass', 2400, 1, d); },
      tick(e) { noise(e.t, 0.02, 0.1 * e.g, 0.001, 0.015, 'highpass', 3200, 0.8, out(e.pan, 0.05)); },
      puff(e) { noise(e.t, 0.3, 0.09 * e.g, 0.02, 0.25, 'lowpass', 1100, 0.7, out(e.pan, 0.15)); },
      drip(e) { const d = out(e.pan, 0.2); osc('sine', e.t, 1500, 480, 0.035, 0.07, 0.06 * e.g, 0.001, 0.05, d); },
      riser(e) { const d = out(e.pan, 0.3); noise(e.t, e.dur, 0.22 * e.g, e.dur * 0.95, 0.03, 'bandpass', 250, 1.4, d, 3200); osc('sawtooth', e.t, 40, 80, e.dur, e.dur + 0.05, 0.05 * e.g, e.dur * 0.9, 0.04, d); },
      whoomp(e) { const d = out(e.pan, 0.4); osc('sine', e.t, 85, 33, 0.7, 1.0, 0.9 * e.g, 0.004, 0.8, d); noise(e.t, 0.45, 0.35 * e.g, 0.004, 0.4, 'lowpass', 420, 0.7, d); },
      shimmer(e) {
        const d = out(e.pan, 0.7);
        for (const f of [1568, 2093, 2637, 3136]) osc('sine', e.t + rnd() * 0.03, f * (1 + (rnd() - 0.5) * 0.004), 0, 0, 1.7, 0.035 * e.g, 0.06, 1.5, d);
      },
      creak(e) {
        const d = out(e.pan, 0.25), lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 330; lp.Q.value = 3; lp.connect(d);
        const o = ac.createOscillator(); o.type = 'sawtooth';
        o.frequency.setValueAtTime(52, e.t); o.frequency.linearRampToValueAtTime(61, e.t + e.dur * 0.6); o.frequency.linearRampToValueAtTime(57, e.t + e.dur);
        const g = ac.createGain(); g.gain.setValueAtTime(0.0001, e.t); g.gain.linearRampToValueAtTime(0.16 * e.g, e.t + e.dur * 0.5); g.gain.linearRampToValueAtTime(0.0001, e.t + e.dur);
        o.connect(g); g.connect(lp); o.start(e.t); o.stop(e.t + e.dur + 0.02);
      },
      heart(e) {
        const d = out(0, 0.05), lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 170; lp.connect(d);
        osc('sine', e.t, 60, 42, 0.1, 0.2, 0.75 * e.g, 0.006, 0.13, lp);
        osc('sine', e.t + 0.24, 54, 40, 0.08, 0.18, 0.55 * e.g, 0.006, 0.1, lp);
      },
      lock(e) {
        const d = out(e.pan, 0.45);
        if (e.tone === 'red') {
          S.clank({ ...e, w: 1.4 }); S.sub({ ...e, g: 0.7 });
          const ws = shaper(4), g = envGain(e.t, 0.2 * e.g, 0.003, 0.5); ws.connect(g); g.connect(d);
          osc('sawtooth', e.t, 110, 55, 0.4, 0.6, 1, 0.002, 0.5, ws);
        } else if (e.tone === 'cyan') {
          S.clank({ ...e, w: 0.9 });
          for (const f of [1318.5, 1975.5]) osc('sine', e.t, f, 0, 0, 0.9, 0.11 * e.g, 0.003, 0.8, d);
          osc('sine', e.t, 70, 40, 0.4, 0.7, 0.5 * e.g, 0.004, 0.6, d);
        } else {
          S.clank({ ...e, w: 1.9 });
          S.shimmer({ ...e, g: 1.4 });
          osc('sine', e.t, 58, 30, 1.2, 1.8, 0.9 * e.g, 0.005, 1.5, d);
        }
      },
      bed(e) { // drone with gain keys, tension swells and an end chord, all given by the scene
        const d = out(0, 0.25), lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 260; lp.Q.value = 0.9;
        const lfo = ac.createOscillator(), lfoG = ac.createGain(); lfo.frequency.value = 0.13; lfoG.gain.value = 70; lfo.connect(lfoG); lfoG.connect(lp.frequency);
        const g = ac.createGain();
        g.gain.setValueAtTime(0.0001, 0);
        for (const [t, v] of e.keys) g.gain.linearRampToValueAtTime(v, t);
        g.gain.linearRampToValueAtTime(0.0001, e.end);
        lp.connect(g); g.connect(d);
        for (const [f, ty, a] of [[55, 'sawtooth', 0.5], [55.35, 'sawtooth', 0.5], [82.4, 'triangle', 0.4], [110.2, 'sine', 0.25]]) {
          const o = ac.createOscillator(), og = ac.createGain(); o.type = ty; o.frequency.value = f; og.gain.value = a; o.connect(og); og.connect(lp); o.start(0); o.stop(e.end + 0.05);
        }
        lfo.start(0); lfo.stop(e.end + 0.05);
        const tens = ac.createGain(); tens.connect(out(0.1, 0.5));
        const tg = tens.gain; tg.setValueAtTime(0.0001, 0);
        for (const [a, b] of e.tens) { tg.setValueAtTime(0.0001, a); tg.linearRampToValueAtTime(0.045, b - 0.03); tg.setValueAtTime(0.045, b); tg.linearRampToValueAtTime(0.0001, b + 0.02); }
        tg.setValueAtTime(0.0001, e.endT); tg.linearRampToValueAtTime(0.03, e.endT + 0.8); tg.linearRampToValueAtTime(0.0001, e.end);
        for (const f of [220, 329.6, 207.7]) { const o = ac.createOscillator(); o.type = 'sine'; o.frequency.value = f; o.connect(tens); o.start(0); o.stop(e.end + 0.05); }
      },
      yank(e) { // a heavy jerk on the rope: low thump plus gravel scrape
        const d = out(e.pan, 0.2);
        osc('sine', e.t, 90, 40, 0.15, 0.3, 0.7 * e.g, 0.004, 0.22, d);
        noise(e.t, 0.25, 0.22 * e.g, 0.01, 0.2, 'bandpass', 900, 0.8, d, 400);
      },
      shutter(e) { // phone camera click
        const d = out(e.pan, 0.05);
        noise(e.t, 0.02, 0.4 * e.g, 0.001, 0.015, 'highpass', 2600, 0.8, d);
        noise(e.t + 0.06, 0.03, 0.3 * e.g, 0.001, 0.02, 'highpass', 2000, 0.8, d);
      },
      subbam(e) { // the chest-rattling drop: 85 Hz -> 28 Hz sub sweep, transient thump, low body
        const d = out(e.pan, 0.18);
        osc('sine', e.t, 85, 28, 0.3, 1.1, 1.05 * e.g, 0.002, 0.75, d);
        osc('triangle', e.t, 160, 50, 0.1, 0.35, 0.3 * e.g, 0.001, 0.16, d);
        noise(e.t, 0.025, 0.5 * e.g, 0.0005, 0.018, 'highpass', 2000, 0.8, d);
        noise(e.t, 0.4, 0.32 * e.g, 0.002, 0.34, 'lowpass', 380, 0.7, d);
      },
      headbam(e) { // point-origin bass flash: 90 Hz -> 26 Hz drop with a hard transient
        const d = out(0, 0.25);
        osc('sine', e.t, 90, 26, 0.55, 1.5, 1.0 * e.g, 0.002, 1.3, d);
        osc('triangle', e.t, 180, 60, 0.08, 0.2, 0.35 * e.g, 0.001, 0.14, d);
        noise(e.t, 0.05, 0.5 * e.g, 0.0005, 0.04, 'bandpass', 2400, 0.9, d);
      },
      kick(e) { // synth kick: 85 Hz -> 30 Hz sub sweep with a short click
        const d = out(e.pan || 0, 0.04);
        osc('sine', e.t, 85, 30, 0.22, 0.42, 0.95 * e.g, 0.002, 0.38, d);
        noise(e.t, 0.02, 0.22 * e.g, 0.0005, 0.015, 'highpass', 2500, 0.7, d);
      },
      arp(e) { // dark-synth pluck: detuned saws through a closing low-pass
        const d = out(e.pan || 0, 0.3), lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.Q.value = 6;
        lp.frequency.setValueAtTime(2600, e.t); lp.frequency.exponentialRampToValueAtTime(380, e.t + 0.16); lp.connect(d);
        for (const dt of [-0.006, 0.006]) osc('sawtooth', e.t, e.f * (1 + dt), 0, 0, 0.26, 0.11 * e.g, 0.003, 0.2, lp);
      },
      keys(e) { // soft lo-fi electric piano: sine + quiet triangle overtone, slow decay
        const d = out(e.pan || 0, 0.35); osc('sine', e.t, e.f, 0, 0, 0.9, 0.12 * e.g, 0.004, 0.8, d); osc('triangle', e.t, e.f * 2, 0, 0, 0.4, 0.025 * e.g, 0.002, 0.3, d);
      },
      bass(e) { // pulsing saw bass under the arpeggio
        const d = out(0, 0.05), lp = ac.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 220; lp.Q.value = 2; lp.connect(d);
        osc('sawtooth', e.t, e.f, 0, 0, e.dur + 0.05, 0.3 * e.g, 0.01, e.dur, lp); osc('sine', e.t, e.f / 2, 0, 0, e.dur + 0.05, 0.35 * e.g, 0.01, e.dur, d);
      },
      wind(e) { // howling wind: two resonant noise bands that rise and fall
        const d = out(e.pan || 0, 0.3);
        for (const [f0, f1, q, a] of [[320, 620, 6, 0.16], [700, 420, 4, 0.1], [180, 260, 2, 0.12]]) noise(e.t, e.dur, a * e.g, e.dur * 0.25, e.dur * 0.3, 'bandpass', f0, q, d, f1);
      },
      hum(e) { // deep resonant air-hum of the light beam
        const d = out(0, 0.5), g = ac.createGain(); g.gain.setValueAtTime(0.0001, e.t); g.gain.linearRampToValueAtTime(0.22 * e.g, e.t + 0.8); g.gain.setValueAtTime(0.22 * e.g, e.t + e.dur - 0.6); g.gain.linearRampToValueAtTime(0.0001, e.t + e.dur); g.connect(d);
        for (const [f, a] of [[55, 0.6], [110.3, 0.35], [164.8, 0.18], [220.6, 0.08]]) { const o = ac.createOscillator(), og = ac.createGain(); o.type = 'sine'; o.frequency.value = f; og.gain.value = a; o.connect(og); og.connect(g); o.start(e.t); o.stop(e.t + e.dur + 0.05); }
      },
      rumble(e) { // long low rolling rumble for the boulder
        const d = out(e.pan, 0.3);
        noise(e.t, e.dur, 0.5 * e.g, Math.min(0.3, e.dur * 0.3), Math.min(0.5, e.dur * 0.4), 'lowpass', 180, 0.9, d);
        osc('sine', e.t, 42, 38, e.dur, e.dur, 0.3 * e.g, 0.2, Math.min(0.5, e.dur * 0.4), d);
      },
    };
    for (const e of ev) if (S[e.k]) S[e.k](e);
    const buf = await ac.startRendering();
    const L = buf.getChannelData(0), R = buf.getChannelData(1), n = L.length;
    let peak = 1e-9;
    for (let i = 0; i < n; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
    const k = Math.min(4, 0.89 / peak);
    const bytes = new Uint8Array(44 + n * 4), dv = new DataView(bytes.buffer);
    const wstr = (o, s) => { for (let i = 0; i < s.length; i++) bytes[o + i] = s.charCodeAt(i); };
    wstr(0, 'RIFF'); dv.setUint32(4, 36 + n * 4, true); wstr(8, 'WAVE'); wstr(12, 'fmt ');
    dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 2, true); dv.setUint32(24, SR, true);
    dv.setUint32(28, SR * 4, true); dv.setUint16(32, 4, true); dv.setUint16(34, 16, true); wstr(36, 'data'); dv.setUint32(40, n * 4, true);
    for (let i = 0; i < n; i++) {
      dv.setInt16(44 + i * 4, Math.max(-32767, Math.min(32767, Math.round(L[i] * k * 32767))), true);
      dv.setInt16(46 + i * 4, Math.max(-32767, Math.min(32767, Math.round(R[i] * k * 32767))), true);
    }
    let s = '';
    for (let i = 0; i < bytes.length; i += 0x8000) s += String.fromCharCode.apply(null, bytes.subarray(i, i + 0x8000));
    return { b64: btoa(s), peak, events: ev.length };
  };
})();
