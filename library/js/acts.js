// Everything an animal can do for a moment. Each action adds to the pose: u runs 0 to 1, t is seconds, k is strength, s is left (1) or right (-1).
export const D = Math.PI / 180,
  TAU = Math.PI * 2;
export const clamp = (x, a, b) => Math.min(b, Math.max(a, x)),
  lerp = (a, b, t) => a + (b - a) * t;
export const ease = (t) => {
  t = clamp(t, 0, 1);
  return t * t * (3 - 2 * t);
};
export const hump = (u, a = 0.2, b = 0.3) => ease(u / a) * ease((1 - u) / b); // rises, holds, falls
export const bump = (u, c, w) => Math.exp(-(((u - c) / w) ** 2)); // one soft pulse at c
export const rnd = (a, b) => a + Math.random() * (b - a);
// up on the hind legs. deg: how far back, lift: hips raised, pose: what the front legs do
function rear(c, e, deg, lift, pose) {
  c.bp -= deg * e;
  c.py += lift * e;
  c.np += deg * 0.52 * e;
  c.hp += deg * 0.3 * e;
  c.attF = Math.max(c.attF, e);
  c.poseF = pose;
  c.tp += deg * 0.55 * e;
}

export const ACTS = {
  glance: {
    dur: 2.2,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.25, 0.3);
      c.hy += s * 17 * e;
      c.ny += s * 14 * e;
      c.hr -= s * 4 * e;
      c.look *= 1 - 0.6 * e;
    },
  },
  tilt: {
    dur: 1.7,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.15, 0.25);
      c.hr += s * 19 * e;
      c.nr += s * 4 * e;
      c.earF += 14 * e;
    },
  },
  slowblink: {
    dur: 1.9,
    f: (u, t, c) => {
      c.lid = Math.max(c.lid, hump(u, 0.35, 0.35));
    },
  },
  swish: {
    dur: 1.8,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.2, 0.4);
      c.tw += 34 * e;
      c.tws = 6;
      c.hy += s * 8 * e;
    },
  },
  stamp: {
    dur: 0.75,
    stand: 1,
    f: (u, t, c, k, s) => {
      c.raise[s > 0 ? 'fL' : 'fR'] += 0.42 * bump(u, 0.35, 0.17);
      c.py -= 0.008 * bump(u, 0.62, 0.06);
      c.np += 5 * bump(u, 0.6, 0.12);
    },
  },
  sway: {
    dur: 3.0,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.25);
      c.px += Math.sin(t * 3.6) * 0.035 * e;
      c.br -= Math.sin(t * 3.6) * 3.5 * e;
      c.trS += Math.sin(t * 3.6 - 0.7) * 20 * e;
      c.earO += 14 * e;
    },
  },
  curl: {
    dur: 2.8,
    f: (u, t, c) => {
      const e = hump(u, 0.3, 0.3);
      c.trP += e * 1.0;
      c.hp += 5 * e;
      c.jaw += 11 * bump(u, 0.55, 0.16);
    },
  },
  reach: {
    dur: 2.8,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.28, 0.3);
      c.trL += 0.62 * e;
      c.trC += Math.sin(t * 7) * 9 * e - 6 * e;
      c.trS += s * 10 * e;
      c.hp -= 5 * e;
      c.earO += 16 * e;
    },
  },
  lick: {
    dur: 1.25,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.2, 0.3),
        d = A.S.pant;
      c.jaw += (d ? 12 : 9) * e;
      c.tongue += 1.2 * e;
      c.tongueUp += (d ? 0.8 : 0.95) * (0.5 + 0.5 * Math.sin(t * (d ? 17 : 8))) * e;
      c.hp -= 4 * Math.sin(t * (d ? 17 : 8)) * e;
    },
  },
  groom: {
    dur: 3.4,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.2, 0.2);
      c.raise[s > 0 ? 'fL' : 'fR'] += 0.92 * e;
      c.np += 11 * e;
      c.hp += 9 * e;
      c.hy += s * 9 * e;
      c.ny += s * 6 * e;
      c.hr += s * 9 * e;
      c.lid = Math.max(c.lid, 0.75 * e);
      c.jaw += (6 + 5 * Math.sin(t * 9)) * e;
      c.tongue += e;
      c.tongueUp += 0.45 * (0.5 + 0.5 * Math.sin(t * 9)) * e;
      c.hp += Math.sin(t * 9) * 5 * e;
      c.look *= 1 - e;
    },
  },
  nod: {
    dur: 1.4,
    f: (u, t, c) => {
      const e = hump(u, 0.15, 0.3);
      c.np += 5 * Math.sin(t * 10) * e;
      c.hp += 6 * Math.sin(t * 10 - 0.5) * e;
      c.lid = Math.max(c.lid, 0.8 * e);
      c.earF += 8 * e;
    },
  },
  boop: {
    dur: 1.1,
    f: (u, t, c, k, s, A) => {
      const b = bump(u, 0.12, 0.1);
      c.hp -= 13 * b;
      c.np -= 9 * b;
      c.pz -= 0.035 * b;
      c.lid = Math.max(c.lid, bump(u, 0.14, 0.12));
      const w = hump(clamp((u - 0.3) / 0.7, 0, 1), 0.2, 0.4);
      c.hr += Math.sin(t * 24) * 3.2 * w;
      c.earF -= 18 * b;
    },
  },
  sneeze: {
    dur: 1.5,
    f: (u, t, c) => {
      const a = ease(u / 0.42) * (1 - ease((u - 0.42) / 0.06)),
        b = bump(u, 0.52, 0.07);
      c.hp -= 16 * a;
      c.np -= 10 * a;
      c.jaw += 10 * a + 9 * b;
      c.lid = Math.max(c.lid, 0.5 * a, hump(clamp((u - 0.3) / 0.5, 0, 1), 0.2, 0.4));
      c.hp += 26 * b;
      c.np += 16 * b;
      c.py -= 0.025 * b;
      c.earF -= 26 * b;
      c.hr += Math.sin(t * 30) * 5 * bump(u, 0.76, 0.1);
    },
  },
  shake: {
    dur: 1.15,
    f: (u, t, c) => {
      const e = hump(u, 0.12, 0.35);
      c.hr += Math.sin(t * 30) * 15 * e;
      c.hy += Math.sin(t * 30 + 0.8) * 9 * e;
      c.nr += Math.sin(t * 30 - 0.5) * 5 * e;
      c.earO += Math.sin(t * 30 + 1.2) * 24 * e;
      c.lid = Math.max(c.lid, 0.85 * e);
    },
  },
  shakeoff: {
    dur: 1.7,
    stand: 1,
    f: (u, t, c) => {
      const f = ease(u / 0.15) * (1 - ease((u - 0.5) / 0.25)),
        m = hump(clamp((u - 0.1) / 0.8, 0, 1), 0.15, 0.3),
        r = hump(clamp((u - 0.25) / 0.75, 0, 1), 0.2, 0.3),
        s = Math.sin(t * 34);
      c.hr += s * 20 * f;
      c.cr += Math.sin(t * 34 - 0.7) * 11 * m;
      c.br += Math.sin(t * 34 - 1.4) * 8 * r;
      c.tw += 30 * r;
      c.earO += Math.sin(t * 34 + 1) * 34 * f;
      c.lid = Math.max(c.lid, 0.9 * f);
      c.np += 7 * m;
    },
  },
  wiggle: {
    dur: 1.7,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.12, 0.35),
        h = A.S.heavy ? 9 : 13;
      c.br += Math.sin(t * h) * 5 * e;
      c.px += Math.sin(t * h) * 0.02 * e;
      c.sy += Math.sin(t * h + 1) * 7 * e;
      c.py -= 0.02 * e;
      c.hr += Math.sin(t * h + 2) * 8 * e;
      c.jaw += (A.S.jawTalk < 10 ? 4 : 8) * e;
      c.lid = Math.max(c.lid, 0.7 * e);
      c.earO += Math.sin(t * h + 1) * 14 * e;
      c.tw += 14 * e;
      c.trC -= 24 * e;
    },
  },
  bow: {
    dur: 2.0,
    stand: 1,
    f: (u, t, c) => {
      const e = hump(u, 0.16, 0.22);
      c.bp += 21 * e;
      c.py += 0.015 * e;
      c.cp += 9 * e;
      c.np -= 26 * e;
      c.hp -= 12 * e;
      c.tw += 26 * e;
      c.jaw += 10 * e;
      c.tongue += 0.8 * e;
      c.tp += 22 * e;
      c.py += 0.012 * Math.abs(Math.sin(t * 9)) * e;
    },
  },
  arch: {
    dur: 2.0,
    stand: 1,
    f: (u, t, c) => {
      const e = hump(u, 0.22, 0.3);
      c.py += 0.055 * e;
      c.bp += 17 * e;
      c.sp -= 0;
      c.sp += -17 * e;
      c.cp -= 13 * e;
      c.np += 16 * e;
      c.tp += 40 * e;
      c.lid = Math.max(c.lid, 0.75 * e);
      c.earF -= 12 * e;
    },
  },
  shudder: {
    dur: 1.1,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.1, 0.5);
      c.br += Math.sin(t * 46) * 1.4 * e;
      c.sy += Math.sin(t * 46 + 1) * 1.8 * e;
      c.hy += s * 20 * hump(u, 0.3, 0.4);
      c.ny += s * 12 * hump(u, 0.3, 0.4);
      c.tw += 26 * e;
      c.look *= 0.6;
    },
  },
  jump: {
    dur: 0.85,
    stand: 1,
    f: (u, t, c) => {
      const a = ease(u / 0.22) * (1 - ease((u - 0.22) / 0.1)),
        h = clamp((u - 0.28) / 0.44, 0, 1),
        air = Math.sin(Math.PI * h);
      c.py -= 0.07 * a;
      c.jump += 0.17 * air;
      c.bp -= 9 * air * (1 - 2 * h);
      c.py -= 0.055 * bump(u, 0.8, 0.07);
      c.earF -= 20 * air;
      c.pupil += 0.5;
    },
  },
  paw: {
    dur: 1.9,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.22, 0.22);
      c.raise[s > 0 ? 'fL' : 'fR'] += (1 + 0.14 * Math.sin(t * 11)) * e;
      c.br += -s * 2 * e;
      c.px += -s * 0.02 * e;
      c.hr += s * 8 * e;
      c.jaw += 6 * e;
    },
  },
  foot: {
    dur: 1.9,
    stand: 1,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.3, 0.3);
      c.raise[s > 0 ? 'fL' : 'fR'] += 0.62 * e;
      c.px += -s * 0.03 * e;
      c.br -= s * 2.4 * e;
      c.trC += -16 * e;
      c.earO += 14 * e;
    },
  },
  hind: {
    dur: 0.9,
    stand: 1,
    f: (u, t, c, k, s) => {
      c.raise[s > 0 ? 'hL' : 'hR'] += 0.95 * bump(u, 0.4, 0.2);
      c.hy += s * 18 * hump(u, 0.3, 0.4);
      c.ny += s * 14 * hump(u, 0.3, 0.4);
      c.tw += 20 * hump(u, 0.2, 0.4);
    },
  },
  lookback: {
    dur: 1.8,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.25, 0.3);
      c.hy += s * 34 * e;
      c.ny += s * 44 * e;
      c.sy += s * 9 * e;
      c.look *= 1 - e;
      c.tw += 24 * e;
      c.tws = 7;
    },
  },
  spray: {
    dur: 2.3,
    f: (u, t, c) => {
      const d = hump(clamp(u / 0.4, 0, 1), 0.3, 0.3),
        e = hump(clamp((u - 0.34) / 0.66, 0, 1), 0.22, 0.22);
      c.trC -= 10 * d;
      c.trL += 0.92 * e;
      c.trC += -9 * e;
      c.hp -= 9 * e;
      c.np -= 5 * e;
      c.earO += 34 * e;
      c.jaw += 11 * e;
      c.px += Math.sin(t * 9) * 0.008 * e;
    },
  },
  trumpet: {
    dur: 1.9,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.25);
      c.trL += 1.02 * e;
      c.trC += -8 * e + Math.sin(t * 13) * 5 * e;
      c.hp -= 13 * e;
      c.np -= 6 * e;
      c.earO += 42 * e;
      c.jaw += 15 * e;
      c.bp -= 2 * e;
    },
  },
  call: {
    dur: 1.8,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.18, 0.3);
      c.np -= 5 * e;
      c.hp -= 5 * e;
      c.earF -= 6 * e;
    },
  },

  // ---- eating ----
  chew: {
    dur: 2.3,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.06, 0.2);
      c.jaw += (3.5 + 3.5 * Math.sin(t * 13)) * e * (A.S.jawTalk > 9 ? 1 : 0.5);
      c.jawS += Math.sin(t * 13 + 1) * 2.6 * e;
      c.hp += Math.sin(t * 6.5) * 2.5 * e;
      c.lid = Math.max(c.lid, 0.55 * hump(u, 0.3, 0.3));
      c.earF += 6 * e;
      c.tw += 14 * e;
      c.trP += 0.95 * hump(clamp(u / 0.5, 0, 1), 0.2, 0.4);
    },
  },
  snap: {
    dur: 0.5,
    f: (u, t, c, k, s, A) => {
      const e = bump(u, 0.25, 0.18);
      c.pz += 0.05 * e;
      c.hp += 7 * e;
      c.jaw += A.S.jawTalk * 0.5 * bump(u, 0.1, 0.1);
    },
  },
  // ---- small moments ----
  sniff: {
    dur: 2.6,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.3, 0.3);
      c.np += (A.S.fam === 'bird' ? 8 : 15) * e;
      c.hp -= 3 * e;
      c.pz += 0.05 * e;
      c.hp += Math.sin(t * 15) * 1.5 * e;
      c.hy += Math.sin(t * 2.2) * 6 * e;
      c.earF += 8 * e;
    },
  },
  gape: {
    dur: 2.4,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.3, 0.25);
      c.jaw += A.S.jawTalk * 0.95 * e;
      c.hp -= 6 * e;
      c.lid = Math.max(c.lid, 0.7 * e);
    },
  },
  scratch: {
    dur: 1.8,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.2, 0.2);
      c.raise[s > 0 ? 'fL' : 'fR'] += (0.95 + 0.12 * Math.sin(t * 16)) * e;
      c.hr -= s * 12 * e;
      c.lid = Math.max(c.lid, 0.8 * e);
    },
  },
  groom2: {
    dur: 2.6,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.2);
      c.raise.fL += (0.8 + 0.12 * Math.sin(t * 13)) * e;
      c.raise.fR += (0.8 - 0.12 * Math.sin(t * 13)) * e;
      c.np += 13 * e;
      c.hp += (9 + 5 * Math.sin(t * 13)) * e;
      c.lid = Math.max(c.lid, 0.8 * e);
      c.look *= 1 - e;
    },
  },
  flick: {
    dur: 1.4,
    f: (u, t, c) => {
      const e = hump(u, 0.15, 0.3);
      c.tongue += (1 + 0.5 * Math.sin(t * 22)) * e;
      c.tongueLong += (1.3 + 1.1 * Math.sin(t * 19)) * e;
      c.tongueCurl += Math.sin(t * 11) * 40 * e;
      c.jaw += 3 * e;
      c.np += 8 * e;
    },
  },
  gillflick: {
    dur: 0.9,
    f: (u, t, c) => {
      const e = hump(u, 0.1, 0.5);
      c.gill += Math.sin(t * 26) * 26 * e;
    },
  },
  standup: {
    dur: 2.6,
    stand: 1,
    f: (u, t, c) => {
      const e = hump(u, 0.22, 0.25);
      rear(c, e, 52, 0.0, [-46, -40, 20, 0]);
      c.earF += 14 * e;
      c.hy += Math.sin(t * 2.4) * 16 * e;
    },
  },
  stare: {
    dur: 3.2,
    f: (u, t, c) => {
      const e = hump(u, 0.1, 0.1);
      c.hp += 5 * e;
      c.lid -= 0.2 * e;
    },
  },
  wings: {
    dur: 1.7,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.2, 0.3);
      c.wing += (A.S.waddle ? 52 : 40) * e;
      c.wingF += Math.sin(t * (A.S.waddle ? 21 : 9)) * (A.S.waddle ? 16 : 13) * e;
      c.py += 0.012 * e;
      c.np -= 6 * e;
    },
  },
  preen: {
    dur: 2.6,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.25, 0.25);
      c.hy += s * 48 * e;
      c.ny += s * 40 * e;
      c.np += 20 * e;
      c.hp += (16 + 5 * Math.sin(t * 12)) * e;
      c.look *= 1 - e;
      c.jaw += 4 * (1 + Math.sin(t * 12)) * e;
    },
  },
  // ---- signature behaviours ----
  moo: {
    dur: 2.6,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.3);
      c.np -= 12 * e;
      c.hp -= 14 * e;
      c.tw += 20 * e;
      c.br += Math.sin(t * 5) * 1.5 * e;
    },
  },
  bigblink: {
    dur: 3.4,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.2);
      c.lid = Math.max(c.lid, Math.pow(Math.sin(u * Math.PI * 2), 2));
      c.hr += 9 * e;
      c.hp += 4 * e;
      c.tp += 22 * e;
    },
  },
  rearup: {
    dur: 2.5,
    stand: 1,
    f: (u, t, c) => {
      const e = hump(u, 0.26, 0.24);
      rear(c, e, 40, 0.05, [-58 + Math.sin(t * 9) * 16, -14, 96, 30]);
      c.jaw += 12 * e;
      c.earF -= 14 * e;
      c.tw += 24 * e;
      c.quake = Math.max(c.quake, 0.6 * bump(u, 0.86, 0.05));
    },
  },
  spring: {
    dur: 2.2,
    stand: 1,
    f: (u, t, c) => {
      for (const q of [0.25, 0.68]) {
        const h = clamp((u - q + 0.13) / 0.26, 0, 1),
          a = Math.sin(Math.PI * h);
        c.jump += 0.3 * a;
        c.py -= 0.05 * bump(u, q - 0.17, 0.05) + 0.05 * bump(u, q + 0.16, 0.05);
        c.bp += Math.sin(h * TAU) * -13 * (a > 0 ? 1 : 0);
        c.hr += 10 * a;
      }
    },
  },
  wallow: {
    dur: 4.4,
    stand: 1,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.16, 0.18),
        r = Math.sin(t * 3.4);
      c.py -= 0.235 * e;
      c.br += s * (78 + r * 24) * e;
      c.attF = c.attH = Math.max(c.attF, e);
      c.poseF = [-24 + r * 22, 10, 26, 0];
      c.poseH = [-16 - r * 22, 22, -24, 0];
      c.lid = Math.max(c.lid, 0.8 * e);
      c.jaw += 7 * e;
      c.look *= 1 - e;
      c.tint = Math.max(c.tint, 0.72 * ease((u - 0.15) / 0.3));
      c.hr -= s * 20 * e;
    },
  },
  binky: {
    dur: 1.5,
    stand: 1,
    f: (u, t, c, k, s) => {
      const h = clamp((u - 0.22) / 0.46, 0, 1),
        a = Math.sin(Math.PI * h);
      c.py -= 0.05 * bump(u, 0.14, 0.07);
      c.jump += 0.34 * a;
      c.by += s * Math.sin(h * Math.PI) * 58;
      c.cr += s * 26 * a;
      c.hy -= s * 34 * a;
      c.bp -= Math.sin(h * TAU) * 16;
      c.attH = a;
      c.poseH = [34, -10, 44, 40];
      c.attF = a * 0.8;
      c.poseF = [26, -30, 20, 0];
      c.earF -= 30 * a;
      c.py -= 0.04 * bump(u, 0.74, 0.06);
    },
  },
  roar: {
    dur: 2.9,
    f: (u, t, c) => {
      const p = hump(clamp(u / 0.3, 0, 1), 0.5, 0.4),
        e = hump(clamp((u - 0.2) / 0.8, 0, 1), 0.12, 0.3);
      c.np += 9 * p - 13 * e;
      c.hp += 8 * p - 15 * e;
      c.jaw += 34 * e;
      c.lid = Math.max(c.lid, 0.62 * e);
      c.hr += Math.sin(t * 31) * 1.3 * e;
      c.earF -= 26 * e;
      c.pz += 0.05 * e;
      c.quake = Math.max(c.quake, 0.8 * e);
      c.tongue += 0.2 * e;
    },
  },
  pounce: {
    dur: 2.9,
    stand: 1,
    f: (u, t, c) => {
      const a = hump(clamp(u / 0.55, 0, 1), 0.3, 0.12),
        h = clamp((u - 0.54) / 0.2, 0, 1),
        j = Math.sin(Math.PI * h),
        l = hump(clamp((u - 0.72) / 0.28, 0, 1), 0.1, 0.6);
      c.py -= 0.16 * a;
      c.bp += 5 * a;
      c.np += 8 * a;
      c.hp -= 9 * a;
      c.px += Math.sin(t * 13) * 0.018 * a;
      c.br += Math.sin(t * 13) * 2.6 * a;
      c.tw += 24 * a;
      c.jump += 0.3 * j;
      c.pz += 0.26 * ease(h) * (1 - ease((u - 0.82) / 0.18));
      c.bp -= Math.sin(h * TAU) * 18;
      c.py -= 0.1 * l;
      c.pupil += 0.6 * a;
      c.attF = Math.max(c.attF, j * 0.8);
      c.poseF = [-52, -20, 20, 10];
      c.quake = Math.max(c.quake, bump(u, 0.76, 0.03));
    },
  },
  longtongue: {
    dur: 3.4,
    f: (u, t, c) => {
      const e = hump(u, 0.25, 0.25);
      c.np += 24 * e;
      c.hp += 2 * e;
      c.jaw += 10 * e;
      c.tongue += e;
      c.tongueLong += (1.7 + 0.25 * Math.sin(t * 3)) * e;
      c.tongueCurl += (95 + 60 * Math.sin(t * 4)) * e;
      c.tongueSide += Math.sin(t * 2.3) * 40 * e;
      c.look *= 1 - 0.5 * e;
    },
  },
  earlick: {
    dur: 3.2,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.22, 0.25);
      c.hy += s * 14 * e;
      c.hr += s * 14 * e;
      c.jaw += 11 * e;
      c.tongue += e;
      c.tongueLong += (1.95 + 0.14 * Math.sin(t * 7)) * e;
      c.tongueCurl += (162 + 16 * Math.sin(t * 7)) * e;
      c.tongueSide += s * (58 + 9 * Math.sin(t * 3.5)) * e;
      c['e' + (s > 0 ? 'L' : 'R')] += 22 * e;
      c.lid = Math.max(c.lid, 0.6 * e);
      c.look *= 1 - e;
    },
  },
  buck: {
    dur: 1.9,
    stand: 1,
    f: (u, t, c) => {
      for (const q of [0.28, 0.66]) {
        const e = bump(u, q, 0.11);
        c.bp += 24 * e;
        c.kick = Math.max(c.kick, e);
        c.np -= 10 * e;
        c.py += 0.03 * e;
        c.earF -= 16 * e;
      }
      c.tw += 30;
    },
  },
  tumble: {
    dur: 2.8,
    stand: 1,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.2),
        r = ease((u - 0.16) / 0.6);
      c.ball = Math.max(c.ball, 0.62 * e);
      c.roll += 360 * r;
      c.py -= 0.06 * e;
      c.pz += 0.22 * Math.sin(Math.PI * r);
      c.attF = c.attH = Math.max(c.attF, e);
      c.poseF = [-58, -34, 20, 0];
      c.poseH = [-62, 70, -40, 0];
      c.look *= 1 - e;
      c.lid = Math.max(c.lid, 0.6 * e);
    },
  },
  mouse: {
    dur: 2.7,
    stand: 1,
    f: (u, t, c) => {
      const a = hump(clamp(u / 0.46, 0, 1), 0.3, 0.12),
        h = clamp((u - 0.42) / 0.26, 0, 1),
        j = Math.sin(Math.PI * h),
        d = hump(clamp((u - 0.66) / 0.34, 0, 1), 0.06, 0.4);
      c.py -= 0.13 * a;
      c.np += 14 * a;
      c.hr += 13 * a * Math.sin(t * 3);
      c.earF += 20 * a;
      c.jump += 0.56 * j;
      c.bp += lerp(-44, 62, h) * (h > 0 && h < 1 ? Math.min(1, j * 2.4) : 0) + 17 * d;
      c.pz += 0.22 * ease(h) * (1 - ease((u - 0.84) / 0.16));
      c.attF = Math.max(c.attF, j);
      c.poseF = [-64, 10, 24, 10];
      c.attH = Math.max(c.attH, j * 0.9);
      c.poseH = [30, -20, 40, 30];
      c.np += 32 * d;
      c.hp += 20 * d;
      c.look *= 1 - Math.max(j, d);
      c.tp += 26 * j;
    },
  },
  standtall: {
    dur: 3.8,
    stand: 1,
    f: (u, t, c) => {
      const e = hump(u, 0.16, 0.2);
      rear(c, e, 64, -0.045, [-112 + Math.sin(t * 5) * 6, -40, 6, 10]);
      c.hr += Math.sin(t * 2.3) * 8 * e;
      c.jaw += 7 * e;
      c.tw += 12 * e;
    },
  },
  tailwrap: {
    dur: 5,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.25, 0.2);
      A.sitTo = 1;
      c.wrap = e;
      c.np += 12 * e;
      c.hp += 8 * e;
      c.hr += 9 * e;
      c.lid = Math.max(c.lid, 0.85 * hump(clamp((u - 0.35) / 0.5, 0, 1), 0.2, 0.3));
    },
  },
  ball: {
    dur: 5.2,
    stand: 1,
    f: (u, t, c) => {
      const e = ease(u / 0.17) * (1 - ease((u - 0.8) / 0.2)),
        r = ease((u - 0.22) / 0.5);
      c.ball = e;
      c.roll += 360 * r;
      c.py -= 0.1 * e;
      c.pz += 0.34 * Math.sin(Math.PI * r);
      c.attF = c.attH = e;
      c.poseF = [-34, -46, 30, 0];
      c.poseH = [-46, 60, -40, 0];
      c.look *= 1 - e;
      c.lid = Math.max(c.lid, e);
    },
  },
  toss: {
    dur: 2.6,
    stand: 1,
    f: (u, t, c) => {
      const p = hump(clamp(u / 0.5, 0, 1), 0.15, 0.15);
      c.raise.fL += 0.55 * Math.max(0, Math.sin(t * 11)) * p;
      c.np += 12 * p;
      for (const q of [0.62, 0.82]) {
        const e = bump(u, q, 0.07);
        c.np -= 17 * e;
        c.hp -= 13 * e;
        c.quake = Math.max(c.quake, 0.5 * e);
      }
      c.earF -= 12;
      c.hy += Math.sin(t * 7) * 7 * hump(clamp((u - 0.5) / 0.5, 0, 1), 0.2, 0.3);
    },
  },
  bubble: {
    dur: 3.2,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.25);
      c.hp += 6 * e;
      c.np += 3 * e;
      c.jaw += (3 + 3 * Math.sin(t * 24)) * e;
      c.br += Math.sin(t * 27) * 0.9 * e;
      c.tp += 7 * e;
    },
  },
  clatter: {
    dur: 2.8,
    f: (u, t, c) => {
      const e = hump(u, 0.15, 0.2),
        q = hump(clamp((u - 0.12) / 0.76, 0, 1), 0.05, 0.05);
      c.np += -14 * e + 26 * hump(clamp((u - 0.5) / 0.5, 0, 1), 0.3, 0.3);
      c.hp += 16 * e;
      c.jaw += (6 + 6 * Math.sin(t * 62)) * q;
      c.hr += Math.sin(t * 5) * 9 * e;
      c.wing += 16 * e;
      c.wingF += Math.sin(t * 17) * 5 * e;
    },
  },
  float: {
    dur: 4.4,
    stand: 1,
    f: (u, t, c) => {
      const e = hump(u, 0.25, 0.3);
      c.jump += 0.3 * e;
      c.bp -= 20 * e;
      c.attF = c.attH = e;
      c.poseF = [Math.sin(t * 6) * 26, 0, 0, 0];
      c.poseH = [Math.sin(t * 6 + 1.5) * 20 + 20, 0, 0, 0];
      c.tw += 14 * e;
      c.tws = 7;
      c.gill += Math.sin(t * 7) * 12 * e;
      c.jaw += 6 * e;
      c.br += Math.sin(t * 3) * 6 * e;
    },
  },
  slide: {
    dur: 4.2,
    stand: 1,
    f: (u, t, c) => {
      const e = hump(u, 0.13, 0.16),
        g = ease((u - 0.14) / 0.62);
      c.bp += 82 * e;
      c.py -= 0.15 * e;
      c.np -= 34 * e;
      c.hp -= 40 * e;
      c.attH = e;
      c.poseH = [16, -8, 0, 60];
      c.wing += (34 + 16 * Math.sin(t * 13)) * e;
      c.wingS -= 20 * e;
      c.pz += Math.sin(g * Math.PI) * 0.42 - 0.2 * e;
      c.by += Math.sin(g * TAU) * 20 * e;
      c.br += Math.sin(t * 6) * 3 * e;
      c.look *= 1 - e;
    },
  },
};
