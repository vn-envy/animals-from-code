// Animals that walk (and two birds): footsteps, breathing, gaze, ears, tails, and calling out.
import * as THREE from 'three';
import { ACTS, D, TAU, clamp, lerp, ease, hump, bump, rnd } from './acts.js';

const V3 = THREE.Vector3,
  Q = THREE.Quaternion;
const wob = (t, s) => Math.sin(t * 1.0 + s) * 0.5 + Math.sin(t * 1.73 + s * 2.1) * 0.3 + Math.sin(t * 2.9 + s * 3.7) * 0.2;

export class Spring {
  constructor(f = 3, z = 0.7, x = 0) {
    this.w = f * TAU;
    this.z = z;
    this.x = x;
    this.v = 0;
  }
  step(to, dt) {
    // steps small enough for a stiff spring: on a slow phone (30 fps or less) two were too few, and the jaw flew apart
    const n = Math.max(2, Math.ceil((dt * this.w) / 0.45)),
      h = dt / n;
    for (let i = 0; i < n; i++) {
      this.v += (this.w * this.w * (to - this.x) - 2 * this.z * this.w * this.v) * h;
      this.x += this.v * h;
    }
    return this.x;
  }
}

const WALK = { hL: 0, fL: 0.25, hR: 0.5, fR: 0.75 },
  AMBLE = { hL: 0, fL: 0.12, hR: 0.5, fR: 0.62 },
  TROT = { hL: 0, fR: 0.02, hR: 0.5, fL: 0.52 },
  HOP = { hL: 0, hR: 0.02, fL: 0.52, fR: 0.6 };
const BASE = {
  fam: 'quad',
  scale: 1,
  yaw: -24,
  speed: 0.85,
  period: 1.05,
  duty: 0.64,
  gait: WALK,
  lift: 0.08,
  foldF: 62,
  foldH: 40,
  breath: 0.34,
  blink: 4.2,
  eyeIn: 3,
  lid: 0.86,
  jawTalk: 20,
  lookY: 34,
  lookP: 18,
  ear: 'up',
  tl: 'hang',
  tail: [0, 0, 0, 0, 0, 0, 0],
  heavy: 0,
  talkUp: 6,
  idles: ['ear', 'ear', 'glance', 'glance'],
  trick: 'nod',
};
const BIGCAT = {
  speed: 0.95,
  period: 1.05,
  lift: 0.09,
  foldF: 66,
  foldH: 36,
  breath: 0.4,
  eyeIn: 2,
  lid: 0.84,
  jawTalk: 26,
  lookY: 42,
  lookP: 22,
  tl: 'long',
  tail: [10, 4, 2, 0, -6, -10, -8],
  sit: 'cat',
  curl: 0.6,
  idles: ['ear', 'glance', 'slowblink', 'lick', 'tilt', 'sniff'],
};
const HOOF = {
  speed: 0.95,
  period: 1.12,
  lift: 0.1,
  foldF: 78,
  foldH: 46,
  eyeIn: 13,
  lid: 0.84,
  lookY: 30,
  lookP: 16,
  jawTalk: 16,
  idles: ['ear', 'ear', 'glance', 'stamp', 'swish', 'sniff'],
};
const SWIM = {
  fam: 'swim',
  yaw: -34,
  speed: 0.9,
  wave: 'v',
  wag: 9,
  beat: 1.05,
  lookY: 12,
  lookP: 10,
  jawTalk: 13,
  lid: 0.8,
  eyeIn: 0,
  blink: 6,
  y: 0.92,
  pitch: 0,
  idles: ['roll', 'nuzzle', 'glance'],
  breath: 0.2,
};

// How each animal carries itself.
const B = {
  cow: {
    ...HOOF,
    yaw: -27,
    speed: 0.78,
    period: 1.25,
    duty: 0.66,
    lift: 0.075,
    foldH: 42,
    eyeIn: 14,
    ear: 'side',
    heavy: 1,
    chew: 1,
    talkUp: 19,
    jawTalk: 17,
    trick: 'moo',
    idles: ['ear', 'ear', 'glance', 'lick', 'stamp', 'swish'],
  },
  elephant: {
    ...HOOF,
    scale: 1.12,
    yaw: -20,
    speed: 0.72,
    period: 1.45,
    duty: 0.7,
    gait: { hL: 0, fL: 0.22, hR: 0.5, fR: 0.72 },
    lift: 0.07,
    foldF: 42,
    foldH: 34,
    breath: 0.24,
    lid: 0.74,
    ear: 'fan',
    heavy: 1,
    lookY: 22,
    lookP: 12,
    jawTalk: 20,
    trick: 'spray',
    idles: ['ear', 'glance', 'curl', 'reach', 'sway'],
  },
  dog: {
    scale: 0.9,
    yaw: -20,
    speed: 1.75,
    period: 0.62,
    duty: 0.54,
    gait: TROT,
    lift: 0.13,
    foldF: 72,
    breath: 2.6,
    blink: 3.4,
    lid: 0.9,
    jawTalk: 22,
    lookY: 42,
    lookP: 24,
    ear: 'flop',
    tl: 'long',
    tail: [26, 14, 10, 6, 2],
    wagTail: 1,
    pant: 1,
    sit: 'dog',
    trick: 'bow',
    idles: ['ear', 'glance', 'tilt', 'tilt', 'lick', 'sniff'],
  },
  cat: {
    scale: 0.95,
    yaw: -22,
    speed: 1.05,
    period: 0.86,
    duty: 0.62,
    lift: 0.09,
    foldF: 68,
    foldH: 36,
    breath: 0.55,
    blink: 4.8,
    eyeIn: 2,
    lid: 0.92,
    jawTalk: 25,
    lookY: 46,
    lookP: 24,
    tl: 'long',
    curl: 1,
    tail: [42, 18, 6, -10, -26, -34],
    sit: 'cat',
    trick: 'bigblink',
    idles: ['ear', 'ear', 'glance', 'slowblink', 'groom', 'tilt'],
  },
  horse: { ...HOOF, scale: 0.92, yaw: -26, speed: 1.35, period: 0.98, talkUp: 14, trick: 'rearup' },
  sheep: {
    ...HOOF,
    scale: 1.18,
    yaw: -26,
    speed: 0.8,
    period: 0.9,
    ear: 'side',
    chew: 1,
    trick: 'spring',
    idles: ['ear', 'ear', 'glance', 'stamp', 'sniff'],
  },
  pig: {
    ...HOOF,
    scale: 1.38,
    yaw: -28,
    speed: 0.8,
    period: 0.8,
    foldF: 58,
    ear: 'side',
    trick: 'wallow',
    eyeIn: 5,
    idles: ['ear', 'glance', 'sniff', 'sniff', 'swish'],
  },
  rabbit: {
    scale: 1.42,
    yaw: -30,
    speed: 0.9,
    period: 0.62,
    duty: 0.46,
    gait: HOP,
    lift: 0.05,
    foldF: 40,
    foldH: 10,
    hop: 0.085,
    breath: 1.6,
    eyeIn: 14,
    lid: 0.92,
    lookY: 36,
    ear: 'long',
    twitchy: 1,
    jawTalk: 9,
    trick: 'binky',
    idles: ['ear', 'ear', 'ear', 'glance', 'standup', 'groom2', 'sniff'],
  },
  lion: { ...BIGCAT, scale: 1.0, yaw: -20, heavy: 1, jawTalk: 34, talkUp: 12, trick: 'roar' },
  tiger: { ...BIGCAT, yaw: -24, trick: 'pounce' },
  giraffe: {
    ...HOOF,
    scale: 0.98,
    yaw: -26,
    speed: 0.85,
    period: 1.35,
    gait: AMBLE,
    ear: 'side',
    talkUp: 4,
    chew: 1,
    lookY: 26,
    trick: 'longtongue',
    idles: ['ear', 'ear', 'glance', 'lick', 'swish'],
  },
  zebra: { ...HOOF, scale: 0.98, yaw: -26, speed: 1.2, period: 0.95, talkUp: 12, trick: 'buck' },
  panda: {
    scale: 1.22,
    yaw: -18,
    speed: 0.62,
    period: 1.2,
    duty: 0.68,
    heavy: 1,
    foldF: 46,
    lid: 0.8,
    lookY: 40,
    lookP: 20,
    sit: 'panda',
    jawTalk: 18,
    trick: 'tumble',
    idles: ['ear', 'glance', 'tilt', 'scratch', 'sniff'],
  },
  fox: {
    scale: 0.98,
    yaw: -22,
    speed: 1.4,
    period: 0.66,
    duty: 0.55,
    gait: TROT,
    lift: 0.11,
    foldF: 70,
    breath: 0.7,
    lid: 0.84,
    jawTalk: 24,
    lookY: 44,
    lookP: 24,
    tl: 'long',
    tail: [16, 4, 2, 0, -4, -6],
    curl: 0.4,
    sit: 'fox',
    trick: 'mouse',
    idles: ['ear', 'ear', 'glance', 'tilt', 'sniff', 'slowblink'],
  },
  redpanda: {
    scale: 1.45,
    yaw: -26,
    speed: 0.8,
    period: 0.8,
    foldF: 60,
    lid: 0.88,
    lookY: 42,
    lookP: 22,
    tl: 'long',
    tail: [14, 6, 2, 0, -4, -6],
    curl: 0.5,
    jawTalk: 22,
    trick: 'standtall',
    idles: ['ear', 'glance', 'tilt', 'sniff', 'groom2', 'lick'],
  },
  snowleopard: { ...BIGCAT, scale: 1.02, yaw: -26, tail: [14, 6, 4, 2, -4, -10, -14], trick: 'tailwrap' },
  pangolin: {
    scale: 1.72,
    yaw: -34,
    speed: 0.5,
    period: 0.95,
    duty: 0.66,
    lift: 0.045,
    foldF: 40,
    lid: 0.86,
    lookY: 34,
    tl: 'long',
    tail: [2, 1, 1, 0, 0, 0],
    drag: 1,
    jawTalk: 7,
    eyeIn: 9,
    ear: 'none',
    trick: 'ball',
    idles: ['glance', 'sniff', 'sniff', 'flick'],
  },
  okapi: {
    ...HOOF,
    scale: 0.95,
    yaw: -30,
    ear: 'side',
    chew: 1,
    trick: 'earlick',
    idles: ['ear', 'ear', 'glance', 'lick', 'stamp'],
  },
  rhino: {
    ...HOOF,
    scale: 1.08,
    yaw: -28,
    speed: 0.75,
    period: 1.2,
    duty: 0.68,
    foldF: 40,
    foldH: 32,
    lift: 0.07,
    heavy: 1,
    jawTalk: 14,
    lookY: 24,
    trick: 'toss',
    idles: ['ear', 'ear', 'glance', 'stamp', 'sniff'],
  },
  gharial: {
    scale: 1.45,
    yaw: -32,
    speed: 0.42,
    period: 1.3,
    duty: 0.7,
    lift: 0.05,
    foldF: 0,
    foldH: 0,
    sprawl: 1,
    breath: 0.16,
    lid: 0.8,
    lookY: 20,
    lookP: 6,
    tl: 'long',
    tail: [0, 0, 0, 0, 0, 0],
    drag: 1,
    ear: 'none',
    jawTalk: 26,
    eyeIn: 6,
    trick: 'bubble',
    idles: ['gape', 'swish', 'glance'],
  },
  shoebill: {
    fam: 'bird',
    legs: ['hL', 'hR'],
    scale: 1.02,
    yaw: -22,
    speed: 0.55,
    period: 1.3,
    duty: 0.66,
    gait: { hL: 0, hR: 0.5 },
    lift: 0.13,
    foldH: 60,
    breath: 0.3,
    lid: 0.9,
    lookY: 46,
    lookP: 24,
    ear: 'none',
    jawTalk: 14,
    trick: 'clatter',
    idles: ['stare', 'tilt', 'glance', 'wings'],
  },
  axolotl: {
    scale: 1.62,
    yaw: -26,
    y: 0.0,
    speed: 0.45,
    period: 1.1,
    duty: 0.62,
    lift: 0.05,
    foldF: 0,
    foldH: 0,
    sprawl: 1,
    breath: 0.4,
    lookY: 26,
    lookP: 12,
    tl: 'long',
    tail: [0, 0, 0, 0, 0],
    fishTail: 1,
    ear: 'none',
    gills: 1,
    jawTalk: 12,
    trick: 'float',
    idles: ['gillflick', 'gillflick', 'glance', 'gape', 'tilt'],
  },
  penguin: {
    fam: 'bird',
    legs: ['hL', 'hR'],
    scale: 1.18,
    yaw: -14,
    speed: 0.42,
    period: 0.72,
    duty: 0.58,
    gait: { hL: 0, hR: 0.5 },
    lift: 0.04,
    foldH: 14,
    waddle: 1,
    breath: 0.35,
    lid: 0.9,
    lookY: 52,
    lookP: 26,
    ear: 'none',
    eyeIn: 12,
    jawTalk: 16,
    talkUp: 30,
    trick: 'slide',
    idles: ['wings', 'shakeoff', 'tilt', 'glance', 'preen'],
  },
  dolphin: { ...SWIM, scale: 1.0, speed: 1.3, beat: 1.5, trick: 'loop', idles: ['nuzzle', 'roll', 'yes', 'yes'] },
  orca: { ...SWIM, scale: 0.98, trick: 'spyhop', heavy: 1 },
  humpback: {
    ...SWIM,
    scale: 1.05,
    speed: 0.6,
    beat: 0.55,
    wag: 7,
    bigfins: 1,
    trick: 'song',
    heavy: 1,
    idles: ['roll', 'glance', 'finwave'],
  },
  whaleshark: {
    ...SWIM,
    pitch: 0.06,
    scale: 1.05,
    yaw: -42,
    speed: 0.55,
    beat: 0.55,
    wave: 'h',
    wag: 8,
    jawTalk: 24,
    trick: 'gulp',
    heavy: 1,
    idles: ['glance', 'roll'],
  },
  turtle: {
    ...SWIM,
    y: 0.66,
    pitch: 0.2,
    scale: 1.08,
    yaw: -40,
    speed: 0.5,
    beat: 0.42,
    wave: 'flip',
    lookY: 30,
    lookP: 18,
    trick: 'glide',
    idles: ['glance', 'nuzzle', 'glance'],
  },
  octopus: {
    fam: 'octo',
    scale: 1.0,
    yaw: -8,
    y: 0.0,
    lid: 0.62,
    blink: 5,
    jawTalk: 0,
    trick: 'camouflage',
    idles: ['armwave', 'glance', 'armwave', 'squirt'],
  },
  manta: {
    ...SWIM,
    y: 0.8,
    pitch: 0.3,
    scale: 0.92,
    yaw: -22,
    speed: 0.7,
    beat: 0.38,
    wave: 'wing',
    trick: 'somersault',
    idles: ['roll', 'glance'],
  },
  clownfish: {
    ...SWIM,
    y: 0.8,
    scale: 1.25,
    yaw: -38,
    speed: 0.9,
    beat: 1.7,
    wave: 'h',
    wag: 9,
    jawTalk: 16,
    lookY: 16,
    trick: 'dance',
    idles: ['nuzzle', 'dart', 'dart', 'gape'],
  },
};
export const TINT = { pig: '#5a4230', octopus: '#8f8468' };
export const BODY = Object.fromEntries(Object.entries(B).map(([k, v]) => [k, { ...BASE, ...v }]));

const br01 = (t) => Math.sin(t * 2.1) * 0.5 + 0.5,
  axL = new V3(1, 0, 0);
const up = new V3(0, 1, 0),
  t1 = new V3(),
  t2 = new V3(),
  t3 = new V3(),
  t4 = new V3(),
  t5 = new V3(),
  q1 = new Q(),
  q2 = new Q(),
  qg = new Q(),
  qp = new Q(),
  axX = new V3();

class Leg {
  constructor(cr, id) {
    const b = cr.bones,
      f = id[0] === 'f',
      s = id[1];
    [this.U, this.L, this.C, this.F] = (f ? ['arm', 'fore', 'cann', 'ffoot'] : ['thigh', 'shin', 'hock', 'hfoot']).map(
      (n) => b[n + s],
    );
    const p = (o) => o.userData.bind;
    this.id = id;
    this.front = f;
    this.side = s === 'L' ? 1 : -1;
    this.b1 = p(this.L).clone().sub(p(this.U));
    this.b2 = p(this.C).clone().sub(p(this.L));
    this.b3 = p(this.F).clone().sub(p(this.C));
    this.l1 = this.b1.length();
    this.l2 = this.b2.length();
    this.l3 = this.b3.length();
    [this.b1, this.b2, this.b3].forEach((v) => v.normalize());
    this.home = p(this.F).clone();
    const uc = p(this.C).clone().sub(p(this.U)),
      ax = uc.clone().normalize();
    this.hint = this.b1
      .clone()
      .multiplyScalar(this.l1)
      .sub(ax.multiplyScalar(this.b1.dot(ax) * this.l1))
      .normalize();
    const uf = p(this.F).clone().sub(p(this.U));
    this.a0 = Math.atan2(-uf.z, -uf.y);
    this.p = new V3();
    this.from = new V3();
    this.to = new V3();
    this.u = -1;
    this.dur = 0.3;
    this.cycle = -1;
  }
}

export class Actor {
  constructor(cr) {
    this.cr = cr;
    this.kind = cr.kind;
    this.b = cr.bones;
    this.S = BODY[cr.kind];
    this.t = rnd(0, 50);
    this.root = cr.group;
    this.root.scale.setScalar(this.S.scale);
    this.legs = (this.S.legs || ['fL', 'fR', 'hL', 'hR']).map((i) => new Leg(cr, i));
    this.tint = 0;
    this.quake = 0;
    if (TINT[cr.kind]) cr.shared.tintCol.value.set(TINT[cr.kind]);
    this.wings = ['wingL', 'wingR', 'wingTipL', 'wingTipR'].map((n) => cr.bones[n]);
    this.gills = cr.list.filter((o) => /^gill/.test(o.name));
    this.food = 0;
    this.pose = { x: 0, z: 0, yaw: this.S.yaw * D };
    for (const n of ['head', 'neck1', 'neck2', 'chest', 'spine', 'pelvis']) if (this.b[n]) this.b[n].rotation.order = 'YXZ';
    this.tail = cr.list.filter((o) => /^tail/.test(o.name));
    this.trunk = cr.list.filter((o) => /^trunk/.test(o.name));
    this.look = { y: new Spring(1.7, 0.85), p: new Spring(1.7, 0.85), r: new Spring(1.5, 0.7) };
    this.eye = { y: new Spring(7, 0.9), p: new Spring(7, 0.9) };
    this.jaw = new Spring(this.S.heavy ? 6 : 10, 0.8);
    this.lvl = new Spring(6, 1);
    this.ear = { x: new Spring(2.4, 0.28), z: new Spring(2.4, 0.28), hy: 0, hp: 0 };
    this.earAt = {};
    for (const s of ['L', 'R']) this.earAt[s] = [cr.bones['ear' + s], cr.bones['earTip' + s]];
    this.sit = new Spring(1.5, 0.95);
    this.sitTo = 0;
    this.pet = new Spring(2, 1);
    this.petTo = 0;
    this.petZone = '';
    this.listen = new Spring(2, 0.8);
    this.attn = 0;
    this.level = 0;
    this.accent = 0;
    this.talking = 0;
    this.talkK = new Spring(3, 1);
    this.blinkAt = 1;
    this.blink = -1;
    this.acts = [];
    this.path = null;
    this.gaze = new V3(0, 1, 6);
    this.idleAt = 3;
    this.wag = 0.4;
    this.tiltTo = 0;
    this.earTwitch = { L: 0, R: 0 };
    this.happy = 0;
    this.lean = 0;
    this.trunkS = this.trunk.map((_, i) => new Spring(2.6 - i * 0.12, 0.55));
    this.placeFeet();
  }
  // ---- moving about ----
  place(x, z, yaw) {
    this.pose = { x, z, yaw };
    this.path = null;
    this.placeFeet();
  }
  placeFeet() {
    this.setRoot();
    this.root.updateMatrixWorld(true);
    for (const l of this.legs) {
      l.p.copy(l.home).applyMatrix4(this.root.matrixWorld);
      l.u = -1;
    }
  }
  setRoot(p = this.pose) {
    this.root.position.set(p.x, 0, p.z);
    this.root.rotation.set(0, p.yaw, 0);
  }
  walkIn() {
    const S = this.S,
      y = S.yaw * D,
      d = new V3(Math.sin(y), 0, Math.cos(y)),
      P = [
        [1.35, -2.7],
        [1.15, -1.9],
        [-d.x * 1.0, -d.z * 1.0],
        [0, 0],
      ];
    const L = Math.min(3.9, 3.15 / S.speed),
      near = (L * S.speed) / 3.15;
    P.forEach((q, i) => {
      if (i < 3) {
        q[0] *= near;
        q[1] *= near;
      }
    });
    const at = (u) => {
      const v = 1 - u,
        c = [v * v * v, 3 * v * v * u, 3 * v * u * u, u * u * u],
        e = [3 * v * v, 6 * v * u, 3 * u * u];
      let x = 0,
        z = 0,
        dx = 0,
        dz = 0;
      P.forEach((p, i) => {
        x += p[0] * c[i];
        z += p[1] * c[i];
        if (i < 3) {
          dx += (P[i + 1][0] - p[0]) * e[i];
          dz += (P[i + 1][1] - p[1]) * e[i];
        }
      });
      return { x, z, yaw: Math.atan2(dx, dz) };
    };
    this.sit.x = this.sit.v = 0;
    this.sitTo = 0;
    this.acts = [];
    this.path = { t: 0, dur: L, at: (u) => at(1 - Math.pow(1 - u, 1.35)), k: 1 };
    this.pose = at(0);
    this.phase = 0;
    this.placeFeet();
  }
  spin(dir = 1, dur = 1.7) {
    if (this.path) return;
    const p0 = { ...this.pose };
    this.phase = 0;
    this.path = {
      t: 0,
      dur,
      k: 0.8,
      at: (u) => {
        const e = ease(u);
        return { x: p0.x + Math.sin(e * TAU) * 0.16 * dir, z: p0.z - (1 - Math.cos(e * TAU)) * 0.1, yaw: p0.yaw + dir * TAU * e };
      },
      end: () => {
        this.pose.yaw = p0.yaw;
      },
    };
  }
  stepFeet(dt) {
    const S = this.S,
      pa = this.path;
    let moving = 0;
    if (pa) {
      pa.t += dt;
      const u = clamp(pa.t / pa.dur, 0, 1);
      this.pose = pa.at(u);
      moving = Math.min(1, (1 - u) * 6) * pa.k;
      const T = S.period * (pa.k < 1 ? 0.62 : 1);
      this.phase += dt / T;
      for (const l of this.legs) {
        const f = this.phase + S.gait[l.id],
          c = Math.floor(f);
        if (c !== l.cycle && f - c < 1 - S.duty) {
          l.cycle = c;
          l.from.copy(l.p);
          l.u = 0;
          l.dur = (1 - S.duty) * T;
          l.lift = 1;
          const ah = pa.at(clamp((pa.t + l.dur + S.duty * T * 0.5) / pa.dur, 0, 1));
          this.setRoot(ah);
          this.root.updateMatrixWorld(true);
          l.to.copy(l.home).applyMatrix4(this.root.matrixWorld);
        }
      }
      if (u >= 1) {
        this.path = null;
        pa.end && pa.end();
      }
    } else {
      this.setRoot();
      this.root.updateMatrixWorld(true);
      const busy = this.legs.filter((l) => l.u >= 0).length;
      if (!busy) {
        let w = null,
          wd = 0.035;
        for (const l of this.legs) {
          const d = t1.copy(l.home).applyMatrix4(this.root.matrixWorld).distanceTo(l.p);
          if (d > wd) {
            wd = d;
            w = l;
          }
        }
        if (w) {
          w.from.copy(w.p);
          w.to.copy(w.home).applyMatrix4(this.root.matrixWorld);
          w.u = 0;
          w.dur = 0.26;
          w.lift = 0.55;
        }
      }
    }
    this.moving = lerp(this.moving || 0, moving, 1 - Math.exp(-dt * 8));
    this.setRoot();
    for (const l of this.legs)
      if (l.u >= 0) {
        l.u += dt / l.dur;
        if (l.u >= 1) {
          l.u = -1;
          l.p.copy(l.to);
        } else {
          l.p.lerpVectors(l.from, l.to, ease(l.u));
          l.p.y += Math.sin(Math.PI * Math.pow(l.u, 0.85)) * S.lift * l.lift;
        }
      }
  }
  // ---- acting ----
  act(name, side = 1, k = 1, arg) {
    const a = ACTS[name];
    if (!a || this.acts.some((o) => o.name === name && o.t < o.dur * 0.5)) return;
    this.acts.push({ name, t: 0, dur: a.dur, f: a.f, side, k, arg });
    if (a.start) a.start(this, side);
  }
  busy(name) {
    return this.acts.some((a) => !name || a.name === name);
  }
  twitch(s) {
    this.earTwitch[s] = 1;
  }

  update(dt, camPos) {
    dt = Math.min(dt, 0.05);
    this.t += dt;
    const t = this.t,
      S = this.S,
      k = this.kind,
      b = this.b,
      cr = this.cr;
    this.stepFeet(dt);
    const w = this.moving,
      ph = (this.phase || 0) * TAU;
    const c = {
      px: 0,
      py: 0,
      pz: 0,
      bp: 0,
      by: 0,
      br: 0,
      sp: 0,
      sy: 0,
      sr: 0,
      cp: 0,
      cy: 0,
      cr: 0,
      np: 0,
      ny: 0,
      nr: 0,
      hp: 0,
      hy: 0,
      hr: 0,
      jaw: 0,
      jawS: 0,
      lid: 0,
      earF: 0,
      earO: 0,
      eL: 0,
      eR: 0,
      tw: 0,
      tws: 5,
      tp: 0,
      ty: 0,
      tc: 0,
      tongue: 0,
      tongueUp: 0,
      tongueLong: 0,
      attF: 0,
      attH: 0,
      poseF: [-40, -60, 40, 20],
      poseH: [-50, 80, -60, 0],
      ball: 0,
      roll: 0,
      kick: 0,
      wing: 0,
      wingF: 0,
      wingS: 0,
      gill: 0,
      tint: 0,
      wrap: 0,
      quake: 0,
      tongueSide: 0,
      tongueCurl: 0,
      bodyY: 0,
      trL: 0,
      trC: 0,
      trS: 0,
      trP: 0,
      jump: 0,
      raise: { fL: 0, fR: 0, hL: 0, hR: 0 },
      reach: 0,
      pupil: 0.5,
      look: 1,
    };
    const talk = this.talkK.step(this.talking, dt),
      lv = this.lvl.step(this.level, dt),
      pet = this.pet.step(this.petTo, dt),
      lis = this.listen.step(this.attn, dt),
      sit = clamp(this.sit.step(this.sitTo && !this.path && !this.busySit() ? 1 : 0, dt), -0.03, 1.03);
    this.accent = Math.max(0, this.accent - dt * 4);
    if (this.level > this.last + 0.16) this.accent = Math.min(1, this.accent + 0.5);
    this.last = lerp(this.last || 0, this.level, 1 - Math.exp(-dt * 9));
    const ac = this.accent * talk;

    // breathing, weight shifting
    const br = Math.sin(t * S.breath * TAU),
      calm = 1 - w;
    const bs = 1 + br * (S.pant ? 0.012 : 0.018);
    b.belly.scale.set(1 + (bs - 1) * 1.4, bs, 1);
    b.chest.userData.breath = br;
    c.py += br * 0.0025;
    c.px += wob(t * 0.35, 1) * 0.014 * calm * (1 - sit);
    c.br += wob(t * 0.35, 1) * -1.3 * calm;
    c.np += br * 0.5;
    c.sy += wob(t * 0.27, 4) * 1.6 * calm;
    // walking sway
    if (w > 0.01) {
      const heavy = S.heavy;
      if (S.hop) {
        const h = Math.max(0, Math.sin(ph + 0.9));
        c.jump += S.hop * h * w;
        c.bp += -Math.cos(ph + 0.9) * 11 * w;
        c.np += Math.cos(ph + 0.9) * 9 * w;
        c.earF -= 20 * h * w;
      }
      if (S.waddle) {
        c.br += Math.sin(ph) * 7.5 * w;
        c.by += Math.cos(ph) * 6 * w;
        c.wing += 16 * w;
        c.hr -= Math.sin(ph) * 5 * w;
      }
      if (S.sprawl) {
        c.by += Math.sin(ph) * 9 * w;
        c.sy -= Math.sin(ph) * 11 * w;
        c.cy -= Math.sin(ph) * 5 * w;
        c.ny += Math.sin(ph) * 7 * w;
      }
      c.py += Math.cos(ph * 2 + 0.6) * (heavy ? 0.011 : 0.016) * w;
      c.br += Math.sin(ph) * 2.2 * w;
      c.sy += Math.sin(ph + 0.8) * (S.curl ? 5 : 3) * w;
      c.by += -Math.sin(ph + 0.4) * 2.5 * w;
      c.bp += Math.sin(ph * 2) * 0.8 * w;
      c.np +=
        Math.cos(ph * 2 - 0.5) *
        (S.fam === 'bird' ? 6 : S.chew || S.ear === 'side' ? 5 : S.heavy ? 3 : S.eyeIn === 13 ? 4.5 : 2) *
        w;
      c.hp += -Math.cos(ph * 2 - 0.9) * (S.fam === 'bird' ? 5.5 : 1.6) * w;
      c.ty += Math.sin(ph) * 6 * w;
      c.trS += Math.sin(ph) * 5 * w;
      c.earF += Math.sin(ph * 2) * 3 * w;
    }
    // small things animals do when nobody is asking anything of them
    this.idle(c, t, dt, calm, talk, lis);
    // paying attention
    c.hp += -4 * lis;
    c.np += 3 * lis;
    c.hr += this.look.r.step(lis > 0.3 ? this.tiltTo : 0, dt);
    c.earF += 16 * lis;
    c.pupil += 0.25 * lis;
    // being stroked
    if (pet > 0.01) this.petting(c, t, pet);
    // talking
    this.talk(c, t, talk, lv, ac);
    for (const a of this.acts) {
      a.t += dt;
      const u = Math.min(1, a.t / a.dur);
      a.f(u, a.t, c, a.k, a.side, this, a.arg);
    }
    this.acts = this.acts.filter((a) => a.t < a.dur);
    // blinking
    this.blinkAt -= dt;
    if (this.blinkAt < 0) {
      this.blink = 0;
      this.blinkAt = rnd(0.5, 1.5) * S.blink;
      if (Math.random() < 0.2) this.blinkAt = 0.35;
    }
    let cl = clamp(c.lid, 0, 1);
    if (this.blink >= 0) {
      this.blink += dt / (S.curl ? 0.24 : 0.19);
      cl = Math.max(cl, Math.sin(Math.PI * Math.min(1, this.blink)));
      if (this.blink >= 1) this.blink = -1;
    }
    for (const l of cr.lids) {
      l.up.rotation.x = lerp(-S.lid, 0.34, cl);
      l.lo.rotation.x = lerp(0.84, 0.32, cl);
    }

    if (this.food > 0) {
      const f = this.food;
      c.jaw += S.jawTalk * 1.05 * f;
      c.earF += 10 * f;
      c.pupil += 0.4 * f;
      c.tongue += 0.3 * f;
    }
    this.sitPose(c, sit);
    this.apply(c, dt, t, camPos, sit);
    this.solve(c, sit);
    this.tint = lerp(this.tint, c.tint, 1 - Math.exp(-dt * (c.tint > this.tint ? 4 : 0.35)));
    cr.shared.tint.value = this.tint;
    cr.shared.time.value = t;
    this.quake = c.quake;
    // the coat lags behind the body a little
    const wv = cr.shared.wind.value;
    wv.x = lerp(wv.x, Math.sin(t * 1.7) * 0.1 - this.look.y.v * 0.004, 0.2);
    wv.z = lerp(wv.z, Math.sin(t * 1.1 + 1) * 0.08 - w * 0.15, 0.2);
  }
  busySit() {
    return this.acts.some((a) => ACTS[a.name].stand);
  }

  idle(c, t, dt, calm, talk, lis) {
    const S = this.S,
      q = calm * (1 - talk);
    this.idleAt -= dt;
    if (this.idleAt < 0 && !this.acts.length) {
      this.idleAt = rnd(2.2, 5.5);
      const pick = S.idles[Math.floor(Math.random() * S.idles.length)];
      if (pick === 'ear') this.twitch(Math.random() < 0.5 ? 'L' : 'R');
      else if (lis < 0.4 && talk < 0.2 && !this.food) this.act(pick, Math.random() < 0.5 ? 1 : -1);
    }
    for (const s of ['L', 'R']) {
      if (this.earTwitch[s] > 0) {
        this.earTwitch[s] = Math.max(0, this.earTwitch[s] - dt * 2.2);
        c['e' + s] += Math.sin(this.earTwitch[s] * 22) * 24 * this.earTwitch[s];
      }
    }
    if (S.chew) {
      const ch = q * (1 - lis) * clamp(Math.sin(t * 0.23) * 3 + 1.4, 0, 1) * (this.food > 0.05 ? 0 : 1);
      c.jaw += (1.8 + 1.8 * Math.sin(t * 6.2)) * ch;
      c.jawS += Math.sin(t * 6.2 + 1.2) * 3.6 * ch;
    }
    if (S.tl === 'hang' && !this.trunk.length) {
      c.tw += 7 + 6 * Math.max(0, wob(t * 0.5, 2));
      c.tws = 2.1;
    }
    if (S.ear === 'side' || S.ear === 'up' || S.ear === 'long') {
      c.earF += wob(t * 0.6, 5) * 5;
      c.eL += wob(t * 0.8, 7) * 4;
      c.eR += wob(t * 0.67, 3) * 4;
    }
    if (this.trunk.length) {
      const fl = Math.max(0, Math.sin(t * 1.15)) ** 2;
      c.earO += fl * 26 * (1 - talk * 0.4) + 4;
      c.trS += wob(t * 0.55, 3) * 9;
      c.trC += -8 + wob(t * 0.43, 6) * 14;
      c.px += Math.sin(t * 0.8) * 0.016 * calm;
      c.br += Math.sin(t * 0.8) * -1.2 * calm;
      c.tw += 12;
      c.tws = 1.9;
    }
    if (S.wagTail) {
      this.wag = lerp(this.wag, clamp(0.5 + this.happy, 0.3, 1.6), dt * 2);
      const pant = q * (1 - lis) * clamp(Math.sin(t * 0.31 + 1) * 3 + 1.2, 0, 1);
      c.jaw += (8.5 + 1.6 * Math.sin(t * 2.6 * TAU)) * pant;
      c.tongue += pant;
      c.tw += 26 * this.wag;
      c.tws = 11;
      c.br += Math.sin(t * 11) * 1.3 * this.wag * calm;
      c.by += Math.sin(t * 11 + 0.5) * 1.4 * this.wag * calm;
    }
    if (S.curl) {
      c.tc += (Math.sin(t * 1.3) * 12 + Math.max(0, Math.sin(t * 0.7)) * 14 * Math.sin(t * 5)) * S.curl;
      c.ty += wob(t * 0.5, 1) * 9 * S.curl;
      c.pupil += wob(t * 0.3, 2) * 0.2;
    }
    if (S.twitchy) {
      const n = Math.max(0, Math.sin(t * 0.9)) * calm;
      c.hp += Math.sin(t * 34) * 0.8 * n;
      c.jaw += (1 + Math.sin(t * 34)) * 0.7 * n;
    }
    if (S.fam === 'bird') {
      c.wing += 3 + br01(t) * 2;
      c.hy += Math.round(wob(t * 0.4, 2) * 2) * 5 * calm;
    }
    if (S.fishTail) {
      c.ty += Math.sin(t * 1.6) * 5;
      c.tw += 9;
      c.tws = 2.2;
      c.gill += Math.sin(t * 1.3) * 5;
    }
    if (S.drag) {
      c.ty += wob(t * 0.4, 1) * 5;
    }
    this.happy = Math.max(0, this.happy - dt * 0.25);
  }
  petting(c, t, p) {
    const S = this.S,
      z = this.petZone,
      s = this.lean;
    this.happy = 1;
    c.lid += (S.pant ? 0.55 : 1) * p;
    c.hr += -s * 9 * p;
    c.hy += s * 6 * p;
    c.nr += -s * 3 * p;
    c.hp += Math.sin(t * 2.1) * 2.5 * p;
    if (S.sit === 'cat' || S.sit === 'fox') {
      c.py += 0.02 * p;
      c.earF -= 8 * p;
      if (this.kind === 'cat') c.px += Math.sin(t * 150) * 0.0012 * p;
      c.hp += -7 * p;
      if (z === 'back') {
        c.bp += 7 * p;
        c.sp -= 9 * p;
        c.py += 0.03 * p;
        c.tp += 14 * p;
      }
    } else if (S.pant) {
      c.jaw += 7 * p;
      c.tongue += 0.9 * p;
      c.tw += 14 * p;
      c.earF -= 14 * p;
      c.hp -= 6 * p;
    } else if (this.trunk.length) {
      c.earO += (Math.sin(t * 3.2) * 0.5 + 0.5) * 22 * p;
      c.trC += -26 * p;
      c.br += Math.sin(t * 1.9) * 2.4 * p;
    } else {
      c.np += 4 * p;
      c.earF -= 12 * p;
      c.earO -= 8 * p;
      c.wing += 6 * p;
      c.gill += Math.sin(t * 5) * 9 * p;
    }
    if (z === 'belly') {
      c.br += Math.sin(t * 13) * 1.6 * p;
    }
  }
  // calling out: the mouth follows the sound
  talk(c, t, on, lv, ac) {
    if (on < 0.01) return;
    const S = this.S,
      j = Math.pow(clamp(lv, 0, 1), 0.75);
    c.jaw += j * S.jawTalk * on;
    c.lid = Math.max(c.lid - 0.2, 0);
    c.hp += (-3 - 5 * ac) * on;
    c.hy += wob(t * 1.6, 3) * 5 * on;
    c.hr += wob(t * 1.9, 9) * 4 * on;
    c.np -= S.talkUp * 0.5 * j * on;
    c.hp -= S.talkUp * 0.5 * j * on;
    if (S.tl === 'hang') {
      c.tw += 6 * on;
      c.earF -= 6 * on;
    }
    if (this.trunk.length) {
      c.trL += (0.42 + 0.3 * j) * on;
      c.trC += Math.sin(t * 6) * 8 * j * on;
      c.earO += (12 + 26 * j) * on;
    }
    if (S.wagTail || S.sit === 'fox') {
      c.py += 0.022 * ac;
      c.pz += 0.02 * ac;
      c.bp -= 3.5 * ac;
      c.earF += 10 * ac;
    }
    if (S.curl) c.tc += 20 * Math.sin(t * 7) * on * S.curl;
    if (S.fam === 'bird') c.wing += 22 * j * on;
  }
  sitPose(c, s) {
    this.sitN = s;
    if (s < 0.002 && s > -0.002) return;
    const k = SIT[this.S.sit] || SIT.cat,
      h = this.b.pelvis.userData.bind.y / k.ref;
    c.py += k.y * h * s;
    c.pz += k.z * h * s;
    c.bp += k.bp * s;
    c.sp += k.sp * s;
    c.cp += k.cp * s;
    c.np += k.np * s;
    c.hp += k.hp * s;
    c.tsit = s;
  }

  apply(c, dt, t, camPos, sit) {
    const b = this.b,
      S = this.S,
      k = this.kind,
      cr = this.cr,
      set = (n, x, y, z) => {
        const o = b[n];
        o && o.rotation.set(x * D, y * D, z * D);
      };
    // where to look
    this.root.updateMatrixWorld(true);
    t1.copy(this.gaze);
    this.root.worldToLocal(t1);
    t2.copy(b.head.userData.bind);
    t2.y += c.py;
    t2.z += c.pz;
    t1.sub(t2);
    if (c.look < 0.02) t1.set(0, 0, 1);
    const wy = clamp(Math.atan2(t1.x, t1.z) / D, -85, 85),
      wp = clamp(-Math.atan2(t1.y, Math.hypot(t1.x, t1.z)) / D, -60, 60);
    const ly = this.look.y.step(clamp(wy, -S.lookY, S.lookY) * c.look, dt),
      lp = this.look.p.step(clamp(wp * 0.7, -S.lookP, S.lookP) * c.look, dt);
    const ey = this.eye.y.step(clamp((wy - ly) * 0.8 + wob(t * 0.9, 2) * 1.2, -20, 20), dt),
      ep = this.eye.p.step(clamp((wp - lp) * 0.5, -13, 13), dt);
    const P = b.pelvis;
    P.position.copy(P.userData.rest).add(t1.set(c.px, c.py + c.jump, c.pz));
    if (c.ball) {
      const K = c.ball;
      c.sp += 34 * K;
      c.cp += 42 * K;
      c.np += 92 * K;
      c.hp += 34 * K;
    }
    if (c.roll) {
      const o = t3.set(0, S.rollC ? S.rollC[0] : -0.03, S.rollC ? S.rollC[1] : 0.1).multiplyScalar(P.userData.bind.y / 0.33);
      t4.copy(o).applyAxisAngle(axL, c.roll * D);
      P.position.add(o).sub(t4);
      c.bp += c.roll;
    }
    set('pelvis', c.bp, c.by, c.br);
    set('spine', c.sp, c.sy, c.sr);
    set('chest', c.cp, c.cy, c.cr - c.br * 0.6);
    const n2 = !!b.neck2;
    set('neck1', c.np * (n2 ? 0.55 : 0.7) + lp * 0.25, c.ny * 0.5 + ly * (n2 ? 0.3 : 0.4), c.nr);
    if (n2) set('neck2', c.np * 0.45 + lp * 0.25, c.ny * 0.5 + ly * 0.28, c.nr * 0.5);
    set('head', c.hp + lp * 0.5 + (n2 ? 0 : c.np * 0.3), c.hy + ly * (n2 ? 0.42 : 0.6), c.hr);
    this.headYaw = ly + c.hy + c.ny;
    const hy = this.headYaw,
      hp = lp + c.hp + c.np,
      E = this.ear,
      vy = (hy - E.hy) / Math.max(dt, 0.004),
      vp = (hp - E.hp) / Math.max(dt, 0.004);
    E.hy = hy;
    E.hp = hp;
    const ex = E.x.step(clamp(-vp * 0.06 + c.jump * -120, -30, 30), dt),
      ez = E.z.step(clamp(vy * 0.05 + c.hr * 0.4, -26, 26), dt);
    const j = this.jaw.step(c.jaw, dt);
    set('jaw', Math.max(-1, j) - cr.info.jawShut, c.jawS, c.jawS * 0.5);
    this.jawNow = j;
    if (cr.extras.teeth) for (const o of cr.extras.teeth) o.visible = j > 5;
    for (const s of ['L', 'R']) {
      const g = s === 'L' ? 1 : -1,
        tw = c['e' + s];
      if (!b['ear' + s]) continue;
      if (S.ear === 'flop') {
        set('ear' + s, ex * 0.5 - c.earF * 0.3, c.earF * -0.5 * g, ez * 0.6 + (c.earF * 0.5 + c.earO + tw * 0.5) * g);
        set('earTip' + s, ex * 1.2, 0, ez + (tw + c.earO * 0.4) * g);
      } else if (S.ear === 'fan') {
        const o = c.earO + tw * 0.5;
        set('ear' + s, ex * 0.3, (-14 + o * 0.62) * -g, ez * 0.3);
        set('earTip' + s, ex * 0.4, (-10 + o * 0.7 + E.x.v * 0.02) * -g, ez * 0.5);
      } else if (S.ear === 'side') {
        set(
          'ear' + s,
          tw * 0.6 + c.earF * -0.2 + ex * 0.3,
          (c.earF * 0.9 + tw * 0.3) * -g,
          (c.earO + 6 * Math.sin(t * 0.5) + tw * 0.7) * g + ez * 0.4,
        );
        set('earTip' + s, ex * 1.3 + tw * 0.5, 0, ez * 0.8);
      } else if (S.ear === 'long') {
        set('ear' + s, -10 + c.earF * -0.5 + ex * 0.5, tw * g, (4 - tw * 0.4) * -g + ez * 0.4);
        set('earTip' + s, ex * 1.6 - 4, 0, ez * 1.3 + tw * 0.5 * g);
      } else
        set(
          'ear' + s,
          c.earF * 0.15 + ex * 0.2,
          (c.earF * -1.1 + 8 + tw) * g,
          (-tw * 0.5 + (c.earF < 0 ? c.earF * 0.7 : 0)) * g + ez * 0.2,
        );
    }
    this.wings.forEach((o, i) => {
      if (!o) return;
      const g = i % 2 ? -1 : 1,
        tip = i > 1;
      o.rotation.set((tip ? c.wingS * 0.4 : c.wingS) * D, 0, (tip ? c.wing * 0.25 + c.wingF * 0.5 : c.wing + c.wingF) * g * D);
    });
    this.gills.forEach((o, i) => {
      const g = /R$/.test(o.name) ? -1 : 1,
        w = Math.sin(t * 1.7 - i * 0.4) * 4 + c.gill;
      o.rotation.set(w * 0.3 * D, w * -0.6 * g * D, w * 0.5 * g * D);
    });
    cr.eyes.forEach((e) => {
      e.ball.rotation.set(ep * D, (ey - e.side * S.eyeIn) * D, 0);
      e.m.uniforms.open.value = clamp(c.pupil, 0, 1);
    });
    // tail
    const n = this.tail.length,
      ts = c.tsit || 0,
      hang = S.tl === 'hang',
      SP = SIT[S.sit];
    this.tail.forEach((o, i) => {
      const f = n > 1 ? i / (n - 1) : 1,
        w = Math.sin(t * c.tws - i * 0.75) * c.tw * (hang ? 0.35 + 0.8 * f : 0.75);
      let x = (S.tail[i] || 0) * (1 - ts) + (hang ? 0 : c.tp / (1 + i)),
        y = w + c.ty * (i ? 0.5 : 1),
        z = 0;
      if (S.curl) {
        x += c.tc * f * (1 - ts);
        y += c.tc * f * ts * 0.8;
      }
      if (ts && SP) {
        x += (SP.tail[i] || 0) * ts;
        y += (SP.tailY[i] || 0) * ts * (1 + c.wrap * 0.55);
        x += c.wrap * (i > 3 ? 7 : 0);
      }
      if (hang) {
        z = w;
        y = 0;
        x = -c.tp * 0.4 + (i === 0 ? -6 : 0) + Math.abs(w) * 0.15;
      }
      if (S.drag) {
        x -= c.bp * (i === 0 ? 1 : 0) * 0.9 * (1 - c.ball);
      }
      if (c.ball) {
        x += c.ball * -[42, 48, 50, 44, 38, 30, 20][i];
        y *= 1 - c.ball;
      }
      o.rotation.set(x * D, y * D, z * D);
    });
    // trunk
    this.trunk.forEach((o, i) => {
      const f = i / 8,
        lift = c.trL;
      let x = -lift * (i < 4 ? 34 : i < 7 ? 12 : -14) + c.trC * f * 1.1 + c.trP * (i < 3 ? 14 : i < 6 ? 34 : 30);
      this.trunkS[i].step(x, dt);
      o.rotation.set(this.trunkS[i].x * D, 0, 0);
      o.rotation.z = c.trS * (0.35 + f * 0.5) * D * (1 - lift * 0.5) + Math.sin(t * 1.3 - i * 0.5) * 1.6 * D;
    });
    // tongue
    const T = cr.extras.tongue;
    if (T) {
      const o = clamp(c.tongue, 0, 1.3),
        g = S.pant;
      T.mesh.visible = j > 1.5 || o > 0.05;
      if (c.tongueLong > 0.02) curlTongue(T, 2 * T.s[2] * (1 + o * 0.4 + c.tongueLong), c.tongueCurl * D, c.tongueSide * D);
      else {
        if (T.bent) straighten(T);
        T.mesh.scale.set(T.s[0] * (1 + o * 0.12), T.s[1], T.s[2] * (1 + o * (g ? 0.42 : 0.5)));
        T.mesh.position.set(0, o * 0.012, o * T.s[2] * (g ? 0.75 : 0.85));
        T.mesh.rotation.set((o * (g ? 15 : 6) - c.tongueUp * 60) * D, c.tongueSide * D, 0);
      }
    }
  }

  // leg placement: the hoof or paw stays where it was planted, the joints work out the rest
  solve(c, sit) {
    this.root.updateMatrixWorld(true);
    this.root.getWorldQuaternion(qg);
    const sc = this.root.scale.x;
    axX.set(1, 0, 0).applyQuaternion(qg);
    for (const l of this.legs) {
      const A = t1.copy(l.p),
        rz = c.raise[l.id] || 0,
        K = SIT[this.S.sit] || SIT.cat;
      let fold = 0,
        foot = 0;
      A.y += c.jump * sc;
      if (sit > 0.002) {
        const o = l.front ? K.ff : K.hf;
        A.add(
          t2
            .set(o[0] * l.side, o[1], o[2])
            .multiplyScalar(sit * sc)
            .applyQuaternion(qg),
        );
        fold += (l.front ? K.fFold : K.hFold) * sit;
      }
      if (rz) {
        A.add(
          t2
            .set(0.035 * l.side, l.front ? 0.3 : 0.13, l.front ? 0.2 : -0.02)
            .multiplyScalar(rz * sc)
            .applyQuaternion(qg),
        );
        fold += (l.front ? -28 : 25) * rz;
        foot += (l.front ? 30 : 20) * rz;
      }
      if (c.kick && !l.front) {
        A.add(
          t2
            .set(0.03 * l.side, 0.46, -0.52)
            .multiplyScalar(c.kick * sc)
            .applyQuaternion(qg),
        );
        fold += 40 * c.kick;
        foot += 50 * c.kick;
      }
      if (l.u >= 0) {
        const s = Math.sin(Math.PI * l.u) * l.lift;
        fold += (l.front ? this.S.foldF : this.S.foldH) * s;
        foot += (Math.sin(Math.PI * Math.min(1, l.u * 1.4)) * 34 - 14 * bump(l.u, 0.85, 0.16)) * l.lift;
      }
      if (c.jump > 0.01 && !this.S.sprawl) {
        const s = Math.min(1, c.jump * 7);
        fold += (l.front ? 50 : 30) * s;
        foot += 25 * s;
        A.y += (l.front ? 0.05 : 0.02) * s * sc;
      }
      const U = l.U.getWorldPosition(t3);
      t2.copy(A).sub(U);
      const lean = Math.atan2(-t2.dot(t4.set(0, 0, 1).applyQuaternion(qg)), -t2.y) - l.a0;
      const pit = lean * (l.front ? 0.9 : 0.55) * (1 - sit) + fold * D;
      q1.setFromAxisAngle(axX, pit);
      const d3 = t4.copy(l.b3).applyQuaternion(qg).applyQuaternion(q1),
        W = t5.copy(A).addScaledVector(d3, -l.l3 * sc);
      const v = t2.copy(W).sub(U);
      let dist = v.length();
      const a = l.l1 * sc,
        b2 = l.l2 * sc,
        mx = (a + b2) * 0.9995;
      if (dist > mx) {
        dist = mx;
      }
      v.normalize();
      const ca = clamp((a * a + dist * dist - b2 * b2) / (2 * a * dist), -1, 1),
        sa = Math.sqrt(1 - ca * ca),
        h = l.hint.clone().applyQuaternion(qg);
      h.addScaledVector(v, -h.dot(v)).normalize();
      const d1 = v.clone().multiplyScalar(ca).addScaledVector(h, sa),
        Lp = U.clone().addScaledVector(d1, a),
        Wp = U.clone().addScaledVector(v, dist),
        d2 = Wp.clone().sub(Lp).normalize(),
        dd3 = A.clone().sub(Wp).normalize();
      let par = l.U.parent.getWorldQuaternion(qp.clone());
      for (const [bone, bd, dir] of [
        [l.U, l.b1, d1],
        [l.L, l.b2, d2],
        [l.C, l.b3, dd3],
      ]) {
        const wq = new Q().setFromUnitVectors(bd.clone().applyQuaternion(qg), dir).multiply(qg);
        bone.quaternion.copy(par.clone().invert().multiply(wq));
        par = wq;
      }
      q2.setFromAxisAngle(axX, foot * D).multiply(qg);
      l.F.quaternion.copy(par.invert().multiply(q2));
      const at = clamp(l.front ? c.attF : c.attH, 0, 1);
      if (at > 0.003) {
        const p = l.front ? c.poseF : c.poseH;
        [l.U, l.L, l.C, l.F].forEach((o, i) => {
          q1.setFromAxisAngle(axL, (p[i] || 0) * D);
          o.quaternion.slerp(q1, at);
        });
      }
    }
  }
}

// a very long tongue: straight until it leaves the lips, then curling round toward an ear
function straighten(T) {
  T.mesh.geometry.attributes.position.array.set(T.base);
  T.mesh.geometry.attributes.position.needsUpdate = true;
  T.mesh.geometry.computeVertexNormals();
  T.bent = false;
}
function curlTongue(T, len, curl, roll) {
  const P = T.mesh.geometry.attributes.position;
  T.base = T.base || P.array.slice();
  T.bent = true;
  const n = 28,
    s0 = Math.min(len * 0.5, 2 * T.s[2] * 1.35),
    arc = Math.max(0.02, (len - s0) * 0.55),
    z = [-T.s[2]],
    u = [0],
    a = [0];
  for (let i = 1; i <= n; i++) {
    const s = ((i - 0.5) / n) * len,
      h = curl * clamp((s - s0) / arc, 0, 1);
    a.push(h);
    z.push(z[i - 1] + (Math.cos(h) * len) / n);
    u.push(u[i - 1] + (Math.sin(h) * len) / n);
  }
  const sr = Math.sin(roll),
    cr = Math.cos(roll),
    B = T.base;
  for (let i = 0; i < P.count; i++) {
    const f = clamp((B[i * 3 + 2] + 1) / 2, 0, 1) * n,
      k = Math.min(n - 1, Math.floor(f)),
      q = f - k,
      h = lerp(a[k], a[k + 1], q),
      w = B[i * 3] * T.s[0] * 0.82,
      y = B[i * 3 + 1] * T.s[1],
      U = lerp(u[k], u[k + 1], q) + y * Math.cos(h),
      Z = lerp(z[k], z[k + 1], q) - y * Math.sin(h);
    P.setXYZ(i, U * sr + w * cr, U * cr - w * sr, Z);
  }
  P.needsUpdate = true;
  T.mesh.geometry.computeVertexNormals();
  T.mesh.scale.set(1, 1, 1);
  T.mesh.position.set(0, 0, 0);
  T.mesh.rotation.set(0, 0, 0);
  T.mesh.frustumCulled = false;
}

export const SIT = {
  cat: {
    ref: 0.76,
    y: -0.455,
    z: 0.1,
    bp: -47,
    sp: -10,
    cp: 17,
    np: 24,
    hp: 14,
    ff: [-0.012, 0, -0.06],
    hf: [0.075, 0.0, 0.3],
    fFold: -4,
    hFold: -72,
    tail: [44, 6, 3, 0, 0, 0, 0],
    tailY: [22, 30, 34, 34, 30, 26, 22],
  },
  dog: {
    ref: 0.8,
    y: -0.47,
    z: 0.13,
    bp: -44,
    sp: -8,
    cp: 14,
    np: 22,
    hp: 14,
    ff: [0, 0, -0.02],
    hf: [0.08, 0.0, 0.3],
    fFold: -4,
    hFold: -70,
    tail: [36, 4, 2, 0, 0],
    tailY: [0, 0, 0, 0, 0],
  },
  fox: {
    ref: 0.785,
    y: -0.47,
    z: 0.1,
    bp: -46,
    sp: -8,
    cp: 15,
    np: 23,
    hp: 14,
    ff: [0, 0, -0.03],
    hf: [0.065, 0.0, 0.29],
    fFold: -4,
    hFold: -72,
    tail: [42, 5, 3, 0, 0, 0],
    tailY: [24, 32, 34, 32, 26, 20],
  },
  panda: {
    ref: 0.6,
    y: -0.3,
    z: 0.06,
    bp: -42,
    sp: -8,
    cp: 12,
    np: 22,
    hp: 14,
    ff: [0.0, 0, -0.06],
    hf: [0.1, 0.0, 0.3],
    fFold: 0,
    hFold: -60,
    tail: [0, 0],
    tailY: [0, 0],
  },
};
