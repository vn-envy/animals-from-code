// Plays the animals' calls and the small sounds around them. Each clip also carries its loudness, so mouths can follow it.
import { CALLS, GAIN } from './animals.js';
const FX = ['munch', 'crunch', 'gulp', 'bubbles', 'pop', 'friend', 'thud', 'whoosh', 'squelch', 'purr', 'water'];

function envelope(x, sr) {
  const n = Math.floor(sr / 60),
    out = new Float32Array(Math.ceil(x.length / n));
  let mx = 1e-6;
  for (let i = 0; i < out.length; i++) {
    let s = 0;
    const e = Math.min(x.length, (i + 1) * n);
    for (let j = i * n; j < e; j++) s += x[j] * x[j];
    out[i] = Math.sqrt(s / n);
    mx = Math.max(mx, out[i]);
  }
  for (let i = 0; i < out.length; i++) out[i] = Math.min(1, (out[i] / mx) * 1.15);
  return out;
}

export class Sound {
  constructor() {
    this.clips = {};
  }
  // must be called from a tap, otherwise phones keep the sound off
  async wake() {
    if (!this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      this.ctx = new AC({ latencyHint: 'interactive' });
      try {
        if (navigator.audioSession) navigator.audioSession.type = 'playback';
      } catch {
        /* only on iPhone */
      }
      const comp = this.ctx.createDynamicsCompressor();
      comp.threshold.value = -10;
      comp.ratio.value = 6;
      comp.attack.value = 0.004;
      comp.release.value = 0.16;
      this.out = this.ctx.createGain();
      this.out.gain.value = 0.95;
      this.out.connect(comp).connect(this.ctx.destination);
      FX.forEach((n) => this.load(n));
    }
    try {
      await this.ctx.resume();
    } catch {
      /* resumes on the next tap */
    }
  }
  load(n) {
    return (
      this.clips[n] ||
      (this.clips[n] = (async () => {
        try {
          const b = await (await fetch(new URL('../snd/' + n + '.mp3', import.meta.url))).arrayBuffer(),
            a = await new Promise((ok, no) => this.ctx.decodeAudioData(b, ok, no));
          return { buf: a, env: envelope(a.getChannelData(0), a.sampleRate) };
        } catch (e) {
          console.warn('sound missing', n, e);
          return null;
        }
      })())
    );
  }
  prepare(kind) {
    return this.ctx ? Promise.all(Array.from({ length: CALLS[kind] }, (_, i) => this.load(kind + (i + 1)))) : null;
  }

  // starts a clip and returns something a mouth can follow
  play(n, { rate = 1, gain = 1, loop = false, delay = 0 } = {}) {
    if (!this.ctx) return null;
    const c = this.ctx,
      h = {
        done: false,
        stopped: false,
        level: () => 0,
        stop: () => {
          h.stopped = true;
        },
      };
    h.end = this.load(n).then(
      (q) =>
        new Promise((ok) => {
          if (!q || h.stopped) {
            h.done = true;
            ok();
            return;
          }
          const s = c.createBufferSource(),
            g = c.createGain(),
            t0 = c.currentTime + 0.02 + delay;
          s.buffer = q.buf;
          s.playbackRate.value = rate;
          s.loop = loop;
          g.gain.value = gain;
          s.connect(g).connect(this.out);
          s.start(t0);
          const lag = c.outputLatency || c.baseLatency || 0.02,
            dur = q.buf.duration / rate;
          h.level = () => {
            const u = c.currentTime - t0 - lag;
            return h.done || u < 0 || (!loop && u > dur) ? 0 : q.env[Math.floor((u % dur) * rate * 60)] || 0;
          };
          h.stop = (f = 0.12) => {
            if (h.done) return;
            g.gain.setTargetAtTime(0, c.currentTime, f / 3);
            try {
              s.stop(c.currentTime + f * 2);
            } catch {
              /* already stopped */
            }
          };
          const fin = () => {
            if (h.done) return;
            h.done = true;
            g.disconnect();
            ok();
          };
          s.onended = fin;
          if (!loop) setTimeout(fin, (dur + delay + 1.2) * 1000);
        }),
    );
    return h;
  }
  call(kind, i = -1, o = {}) {
    const n = CALLS[kind],
      j = i < 0 ? Math.floor(Math.random() * n) : i % n;
    return this.play(kind + (j + 1), { rate: 0.95 + Math.random() * 0.1, gain: GAIN[kind] || 0.8, ...o });
  }
}
