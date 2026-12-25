// Animals of the water: whales and dolphins beat their tails up and down, fish side to side, rays fly, turtles row, and the octopus thinks with its arms.
import * as THREE from 'three';
import { D, TAU, clamp, lerp, ease, hump, bump, rnd } from './acts.js';
import { BODY, TINT, Spring } from './motion.js';

const V3 = THREE.Vector3,
  wob = (t, s) => Math.sin(t + s) * 0.5 + Math.sin(t * 1.73 + s * 2.1) * 0.3 + Math.sin(t * 2.9 + s * 3.7) * 0.2,
  t1 = new V3(),
  t2 = new V3();

class Floater {
  constructor(cr) {
    this.cr = cr;
    this.kind = cr.kind;
    this.b = cr.bones;
    this.S = BODY[cr.kind];
    this.root = cr.group;
    this.root.scale.setScalar(this.S.scale);
    this.root.rotation.order = 'YXZ';
    this.t = rnd(0, 50);
    this.legs = [];
    this.pose = { x: 0, y: this.S.y, z: 0, yaw: this.S.yaw * D, pitch: this.S.pitch || 0, roll: 0 };
    this.home = { ...this.pose };
    this.path = null;
    this.acts = [];
    this.gaze = new V3(0, 1, 6);
    for (const n of ['head', 'chest', 'neck1']) if (this.b[n]) this.b[n].rotation.order = 'YXZ';
    this.look = { y: new Spring(1.1, 0.9), p: new Spring(1.1, 0.9), b: new Spring(0.6, 0.95) };
    this.eye = { y: new Spring(6, 0.9), p: new Spring(6, 0.9) };
    this.jaw = new Spring(this.S.heavy ? 3 : 7, 0.85);
    this.pet = new Spring(1.6, 1);
    this.petTo = 0;
    this.lvl = new Spring(6, 1);
    this.talkK = new Spring(3, 1);
    this.talking = 0;
    this.level = 0;
    this.happy = 0;
    this.food = 0;
    this.sitTo = 0;
    this.sitN = 0;
    this.lean = 0;
    this.blinkAt = 2;
    this.blink = -1;
    this.idleAt = 3;
    this.tint = 0;
    this.quake = 0;
    if (TINT[cr.kind]) cr.shared.tintCol.value.set(TINT[cr.kind]);
    this.ph = 0;
    this.speed = 0;
    this.moving = 0;
    this.jawNow = 0;
  }
  act(name, side = 1, k = 1, arg) {
    const a = SWIMACTS[name];
    if (!a || this.acts.some((o) => o.name === name && o.t < o.dur * 0.5)) return;
    this.acts.push({ name, t: 0, dur: a.dur, f: a.f, side, k, arg });
    if (a.start) a.start(this, side, arg);
  }
  busy(name) {
    return this.acts.some((a) => !name || a.name === name);
  }
  busySit() {
    return true;
  }
  twitch() {}
  spin() {
    this.act('loop');
  }
  place(x, z, yaw) {
    Object.assign(this.pose, { x, z, yaw });
    this.path = null;
  }
  channels() {
    return {
      px: 0,
      py: 0,
      pz: 0,
      fz: 0,
      fwd: 0,
      yaw: 0,
      pitch: 0,
      roll: 0,
      wag: 1,
      beat: 1,
      jaw: 0,
      lid: 0,
      hy: 0,
      hp: 0,
      hr: 0,
      fin: 0,
      finF: 0,
      finL: 0,
      finR: 0,
      tongue: 0,
      tint: 0,
      quake: 0,
      look: 1,
      pupil: 0.5,
      arm: 0,
      armI: -1,
      gather: 0,
      flat: 0,
      curl: 0,
      breathe: 1,
      reach: 0,
    };
  }
  common(c, dt) {
    const t = this.t,
      S = this.S;
    this.idleAt -= dt;
    if (this.idleAt < 0 && !this.acts.length && !this.path) {
      this.idleAt = rnd(3, 6.5);
      if (!this.food && !this.talking)
        this.act(S.idles[Math.floor(Math.random() * S.idles.length)], Math.random() < 0.5 ? 1 : -1);
    }
    const lv = this.lvl.step(this.level, dt),
      on = this.talkK.step(this.talking, dt),
      pet = this.pet.step(this.petTo, dt);
    c.jaw += Math.pow(clamp(lv, 0, 1), 0.8) * S.jawTalk * on;
    c.hp -= 5 * lv * on;
    if (pet > 0.01) {
      this.happy = 1;
      c.lid = Math.max(c.lid, 0.8 * pet);
      c.roll += this.lean * 13 * pet;
      c.fz += 0.06 * pet;
      c.py += Math.sin(t * 2.4) * 0.012 * pet;
      c.curl += 14 * pet;
    }
    if (this.food > 0) {
      c.jaw += S.jawTalk * 1.3 * this.food;
      c.fz += 0.08 * this.food;
      c.reach = this.food;
    }
    for (const a of this.acts) {
      a.t += dt;
      a.f(Math.min(1, a.t / a.dur), a.t, c, a.k, a.side, this, a.arg);
    }
    this.acts = this.acts.filter((a) => a.t < a.dur);
    this.blinkAt -= dt;
    if (this.blinkAt < 0) {
      this.blink = 0;
      this.blinkAt = rnd(0.6, 1.5) * S.blink;
    }
    let cl = clamp(c.lid, 0, 1);
    if (this.blink >= 0) {
      this.blink += dt / 0.26;
      cl = Math.max(cl, Math.sin(Math.PI * Math.min(1, this.blink)));
      if (this.blink >= 1) this.blink = -1;
    }
    for (const l of this.cr.lids) {
      l.up.rotation.x = lerp(-S.lid, 0.34, cl);
      l.lo.rotation.x = lerp(0.84, 0.32, cl);
    }
    this.happy = Math.max(0, this.happy - dt * 0.25);
    this.quake = c.quake;
    this.tint = lerp(this.tint, c.tint, 1 - Math.exp(-dt * (c.tint > this.tint ? 2.2 : 0.9)));
    this.cr.shared.tint.value = this.tint;
    this.cr.shared.time.value = t;
  }
  mouth(c, dt) {
    const j = (this.jawNow = this.jaw.step(c.jaw, dt)),
      b = this.b.jaw;
    if (b) b.rotation.x = (Math.max(-1, j) - this.cr.info.jawShut) * D;
    if (this.cr.extras.teeth) for (const o of this.cr.extras.teeth) o.visible = j > 4;
    const T = this.cr.extras.tongue;
    if (T) T.mesh.visible = j > 1.5;
  }
  gazeAngles(c, dt) {
    t1.copy(this.gaze).sub(this.root.position);
    const dx = t1.x,
      dz = t1.z,
      y0 = this.pose.yaw;
    let wy = Math.atan2(dx, dz) - y0;
    wy = Math.atan2(Math.sin(wy), Math.cos(wy)) / D;
    const wp = -Math.atan2(t1.y, Math.hypot(dx, dz)) / D;
    return [clamp(wy, -80, 80) * c.look, clamp(wp, -50, 50) * c.look];
  }
  eyes(c, dt, ry, rp) {
    const ey = this.eye.y.step(clamp(ry * 0.5 + wob(this.t * 0.8, 2) * 2, -18, 18), dt),
      ep = this.eye.p.step(clamp(rp * 0.4, -12, 12), dt);
    this.cr.eyes.forEach((e) => {
      e.ball.rotation.set(ep * D, (ey - e.side * this.S.eyeIn) * D, 0);
      e.m.uniforms.open.value = clamp(c.pupil, 0, 1);
    });
  }
}

export class Swimmer extends Floater {
  constructor(cr) {
    super(cr);
    this.tail = cr.list.filter((o) => /^tail/.test(o.name));
    this.wing = cr.list.filter((o) => /^wing/.test(o.name));
  }
  walkIn() {
    const y = this.home.yaw,
      d = new V3(Math.sin(y), 0, Math.cos(y)),
      h = this.home,
      P = [
        [2.3, h.y + 0.75, -4.2],
        [2.0, h.y + 0.5, -2.4],
        [-d.x * 1.35, h.y + 0.1, -d.z * 1.35],
        [h.x, h.y, h.z],
      ];
    this.acts = [];
    const at = (u) => {
      const v = 1 - u,
        c = [v * v * v, 3 * v * v * u, 3 * v * u * u, u * u * u],
        e = [3 * v * v, 6 * v * u, 3 * u * u],
        p = [0, 0, 0],
        q = [0, 0, 0];
      P.forEach((a, i) => {
        for (let k = 0; k < 3; k++) {
          p[k] += a[k] * c[i];
          if (i < 3) q[k] += (P[i + 1][k] - a[k]) * e[i];
        }
      });
      return {
        x: p[0],
        y: p[1],
        z: p[2],
        yaw: Math.atan2(q[0], q[2]),
        pitch: -Math.atan2(q[1], Math.hypot(q[0], q[2])) * 0.8 * (1 - u * u),
        roll: 0,
      };
    };
    let last = null;
    this.path = {
      t: 0,
      dur: Math.min(4.4, 4.0 / Math.sqrt(this.S.speed)),
      at: (u) => {
        const p = at(1 - Math.pow(1 - u, 1.5));
        if (last) p.roll = clamp((last.yaw - p.yaw) * 9, -0.5, 0.5) * (1 - u);
        last = p;
        return p;
      },
    };
    this.pose = this.path.at(0);
  }
  update(dt) {
    dt = Math.min(dt, 0.05);
    this.t += dt;
    const t = this.t,
      S = this.S,
      b = this.b,
      set = (n, x, y, z) => {
        b[n] && b[n].rotation.set(x * D, y * D, z * D);
      };
    let w = 0;
    if (this.path) {
      this.path.t += dt;
      const u = clamp(this.path.t / this.path.dur, 0, 1);
      this.pose = this.path.at(u);
      w = Math.min(1, (1 - u) * 3);
      if (u >= 1) {
        this.path = null;
        Object.assign(this.pose, this.home);
      }
    }
    this.moving = lerp(this.moving, w, 1 - Math.exp(-dt * 3));
    w = this.moving;
    const c = this.channels();
    this.common(c, dt);
    const calm = 1 - w;
    this.ph += dt * TAU * S.beat * (0.42 + 0.75 * w) * c.beat;
    const ph = this.ph,
      A = S.wag * (0.55 + 0.75 * w) * c.wag;
    const [gy, gp] = this.gazeAngles(c, dt),
      turn = this.look.b.step(clamp(gy * 0.35, -16, 16) * calm, dt),
      ly = this.look.y.step(clamp(gy - turn, -S.lookY, S.lookY), dt),
      lp = this.look.p.step(clamp(gp, -S.lookP, S.lookP), dt);
    const p = this.pose,
      yaw = p.yaw + (turn + c.yaw) * D,
      fx = Math.sin(yaw),
      fz = Math.cos(yaw),
      bob = S.wave === 'flip' ? -Math.cos(ph) * 0.035 : S.wave === 'wing' ? -Math.cos(ph) * 0.03 : 0;
    this.root.position.set(
      p.x + c.px + fx * c.fwd + wob(t * 0.5, 1) * 0.03 * calm,
      p.y + c.py + bob + Math.sin(t * 0.8) * 0.022 * calm,
      p.z + c.pz + fz * c.fwd + c.fz,
    );
    this.root.rotation.set(
      p.pitch + (c.pitch + lp * 0.3 + wob(t * 0.45, 5) * 2 * calm) * D,
      yaw,
      p.roll + (c.roll + wob(t * 0.4, 8) * 3 * calm) * D,
    );
    const v = S.wave === 'v',
      hz = S.wave === 'h',
      s0 = Math.sin(ph + 0.9) * A;
    set('chest', lp * 0.3 + (v ? -s0 * 0.22 : 0), ly * 0.4 + (hz ? -s0 * 0.35 : 0), 0);
    set('neck1', lp * 0.5 + c.hp * 0.5, ly * 0.5 + c.hy * 0.5, 0);
    set('head', lp * 0.5 + c.hp + (v ? -s0 * 0.16 : 0), ly * 0.6 + c.hy + (hz ? -s0 * 0.25 : 0), c.hr);
    if (v || hz)
      this.tail.forEach((o, i) => {
        const q = Math.sin(ph - i * 0.78) * A * (0.38 + i * 0.36);
        o.rotation.set((v ? q : 0) * D, (hz ? q : 0) * D + (v ? wob(t * 0.5, i) * 1.5 * D : 0), 0);
      });
    if (S.wave === 'wing') {
      this.wing.forEach((o) => {
        const i = +o.name[4] - 1,
          g = /R$/.test(o.name) ? -1 : 1;
        o.rotation.set(
          Math.sin(ph - i * 0.5 - 1.2) * (2 + i) * D,
          0,
          (Math.sin(ph - i * 0.62) * (9 + i * 4.5) * (0.7 + 0.5 * w) * c.wag + c.fin * 0.3 + 2) * g * D,
        );
      });
      this.tail.forEach((o, i) => o.rotation.set(Math.sin(ph - i) * 4 * D, wob(t * 0.6, i) * 7 * D, 0));
      if (b.hornL)
        for (const s of ['L', 'R'])
          b['horn' + s].rotation.set((c.jaw * 0.4 + Math.sin(t * 1.1) * 4) * D, (s === 'L' ? -1 : 1) * (c.jaw * 0.8) * D, 0);
    }
    if (S.wave === 'flip')
      for (const s of ['L', 'R']) {
        const g = s === 'L' ? 1 : -1,
          x = Math.sin(ph) * c.wag * (0.75 + 0.4 * w),
          y = Math.cos(ph) * c.wag;
        set('fin' + s, x * -9 + c['fin' + s] * -0.5, (y * 13 - 4) * g, (x * 27 + 3 + c.fin + c['fin' + s]) * g);
        const x2 = Math.sin(ph - 0.55) * c.wag;
        set('finMid' + s, 0, y * 6 * g, x2 * 15 * g);
        set('finTip' + s, 0, 0, Math.sin(ph - 1.05) * 17 * c.wag * g);
        set('hin' + s, 0, Math.sin(t * 1.1 + (g > 0 ? 0 : 1.6)) * 11 * g, Math.sin(ph * 0.5) * 7 * g);
      }
    else if (b.finL)
      for (const s of ['L', 'R']) {
        const g = s === 'L' ? 1 : -1,
          big = S.bigfins ? 1.9 : 1,
          f = this.kind === 'clownfish' ? Math.sin(t * 11 + (g > 0 ? 0 : 1.3)) * 24 : Math.sin(ph * 0.5 + 0.6) * 6 * big;
        set(
          'fin' + s,
          wob(t * 0.7, g) * 4,
          (this.kind === 'clownfish' ? f : 0) * g,
          (f * 0.8 + c.fin + c.finF * Math.sin(t * 9) + c['fin' + s]) * g,
        );
        set('finTip' + s, 0, 0, (Math.sin(ph * 0.5 - 0.3) * 7 * big + c['fin' + s] * 0.4) * g);
      }
    this.mouth(c, dt);
    this.eyes(c, dt, gy - turn - ly, gp - lp);
  }
}

const qa = new THREE.Quaternion(),
  qb = new THREE.Quaternion(),
  upv = new V3(0, 1, 0);
export class Octo extends Floater {
  constructor(cr) {
    super(cr);
    this.arms = [];
    for (let i = 0; i < 8; i++) {
      const L = [];
      for (let k = 0; cr.bones[`arm${i}_${k}`]; k++) L.push(cr.bones[`arm${i}_${k}`]);
      L.forEach((o, k) => {
        const n = L[k + 1],
          a = o.userData.bind,
          d = n ? n.userData.bind.clone().sub(a) : a.clone().sub(L[k - 1].userData.bind);
        o.userData.dir = d.normalize();
        o.userData.lift = new V3().crossVectors(d, upv).normalize();
      });
      this.arms.push({
        L,
        up: L.map((_, k) => new Spring(1.5 - k * 0.06, 0.75)),
        side: L.map((_, k) => new Spring(1.4 - k * 0.05, 0.75)),
        ph: i * 1.9,
      });
    }
  }
  walkIn() {
    const h = this.home;
    this.acts = [];
    this.path = {
      t: 0,
      dur: 3.4,
      at: (u) => {
        const e = 1 - Math.pow(1 - u, 2.2),
          pulse = Math.max(0, Math.sin(u * 14)) * 0.08 * (1 - u);
        return {
          x: lerp(1.6, h.x, e),
          y: lerp(1.9, h.y, ease(u)) + pulse,
          z: lerp(-3, h.z, e),
          yaw: h.yaw + (1 - e) * 1.6,
          pitch: 0.55 * (1 - e),
          roll: 0,
        };
      },
    };
    this.pose = this.path.at(0);
  }
  update(dt) {
    dt = Math.min(dt, 0.05);
    this.t += dt;
    const t = this.t,
      S = this.S,
      b = this.b;
    let w = 0;
    if (this.path) {
      this.path.t += dt;
      const u = clamp(this.path.t / this.path.dur, 0, 1);
      this.pose = this.path.at(u);
      w = 1 - ease((u - 0.55) / 0.45);
      if (u >= 1) {
        this.path = null;
        Object.assign(this.pose, this.home);
      }
    }
    this.moving = w;
    const c = this.channels();
    this.common(c, dt);
    const G = Math.max(w, c.gather),
      [gy, gp] = this.gazeAngles(c, dt),
      turn = this.look.b.step(clamp(gy * 0.4, -26, 26), dt),
      ly = this.look.y.step(clamp(gy - turn, -16, 16), dt),
      lp = this.look.p.step(clamp(gp, -12, 12), dt),
      p = this.pose;
    this.root.position.set(p.x + c.px, Math.max(0, p.y + c.py), p.z + c.pz + c.fz);
    this.root.rotation.set(p.pitch, p.yaw + (turn + c.yaw) * D, p.roll);
    const br = Math.sin(t * 1.7),
      sq = c.flat;
    b.pelvis.position.copy(b.pelvis.userData.rest);
    b.pelvis.position.y += br * 0.006 - 0.055 * sq + 0.05 * G + c.arm * 0.0;
    b.pelvis.rotation.set(c.pitch * D, 0, c.roll * D);
    b.head.rotation.set((lp * 0.7 + c.hp) * D, (ly + c.hy) * D, (c.hr + wob(t * 0.5, 3) * 3) * D);
    b.mantle.rotation.set((br * 2 + 16 * sq - 10 * G + wob(t * 0.4, 1) * 4) * D, 0, wob(t * 0.6, 6) * 5 * D);
    b.mantle2.rotation.set((br * 3 + 12 * sq) * D, 0, wob(t * 0.6 - 0.8, 6) * 7 * D);
    const k1 = (1 + br * 0.045 * c.breathe) * (1 - 0.1 * sq);
    b.mantle.scale.set(k1 * (1 + 0.1 * sq), 2 - k1 - 0.22 * sq, k1);
    b.siphon.scale.setScalar(1 - br * 0.16);
    b.siphon.rotation.set(0, wob(t * 0.7, 2) * 16 * D, 0);
    this.arms.forEach((a, i) => {
      const mine = c.armI === i || c.armI === -2;
      a.L.forEach((o, k) => {
        const n = k / 7,
          wv = Math.sin(t * 0.95 - k * 0.75 + a.ph),
          wv2 = Math.sin(t * 0.62 - k * 0.55 + a.ph * 1.7);
        let up = (k > 2 ? wv2 * 7 * n : 0) + (k > 4 ? 9 * n : 0) + c.curl * n,
          side = wv * (4 + 7 * n);
        if (G) {
          up = lerp(up, k === 0 ? -58 : k === 1 ? -22 : Math.sin(t * 5 - k * 0.8) * 5, G);
          side = lerp(side, Math.sin(t * 2.4 - k * 0.6 + i) * 4, G);
        }
        if (sq) {
          up *= 1 - sq;
          side = lerp(side, k > 1 ? 24 * (i % 2 ? 1 : -1) : 0, sq);
        }
        if (mine && c.arm) {
          up = lerp(up, k === 0 ? 34 : k < 4 ? 20 : 8 + 24 * Math.sin(t * 5 - k * 0.5), c.arm);
          side = lerp(side, Math.sin(t * 4.2 - k * 0.5) * 15, c.arm);
        }
        up = a.up[k].step(up, dt);
        side = a.side[k].step(side, dt);
        qa.setFromAxisAngle(o.userData.lift, up * D);
        qb.setFromAxisAngle(upv, side * D);
        o.quaternion.copy(qa).multiply(qb);
      });
    });
    this.eyes(c, dt, gy - turn - ly, gp - lp);
  }
}

// where each swimmer's act takes it. fwd is along the body, fz toward the viewer.
const circle = (c, a, r, dir = 1) => {
  c.fwd += Math.sin(a) * r;
  c.py += (1 - Math.cos(a)) * r * dir;
  c.pitch -= (a / D) * dir;
};
export const SWIMACTS = {
  glance: {
    dur: 2.4,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.25, 0.3);
      c.hy += s * 13 * e;
      c.yaw += s * 9 * e;
      c.roll -= s * 7 * e;
    },
  },
  tilt: {
    dur: 2.0,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.25, 0.3);
      c.roll += s * 22 * e;
    },
  },
  roll: {
    dur: 3.4,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.3, 0.3);
      c.roll += s * 42 * e;
      c.finL += 18 * e;
      c.finR += 18 * e;
      c.py += 0.02 * e;
    },
  },
  nuzzle: {
    dur: 3.0,
    f: (u, t, c) => {
      const e = hump(u, 0.3, 0.35);
      c.fz += 0.42 * e;
      c.pitch -= 5 * e;
      c.hp += Math.sin(t * 5) * 5 * e;
      c.wag *= 1 + 0.5 * e;
    },
  },
  yes: {
    dur: 1.6,
    f: (u, t, c) => {
      const e = hump(u, 0.15, 0.3);
      c.hp += Math.sin(t * 13) * 13 * e;
      c.jaw += 9 * e * (Math.sin(t * 13) > 0 ? 1 : 0.3);
      c.pitch -= 10 * e;
    },
  },
  gape: {
    dur: 2.2,
    f: (u, t, c, k, s, A) => {
      c.jaw += A.S.jawTalk * hump(u, 0.3, 0.3);
    },
  },
  dart: {
    dur: 1.7,
    f: (u, t, c, k, s) => {
      c.px += s * 0.28 * Math.sin(u * TAU) * hump(u, 0.1, 0.2);
      c.yaw += s * 48 * Math.cos(u * TAU) * hump(u, 0.1, 0.2);
      c.wag *= 1 + 1.4 * hump(u, 0.1, 0.3);
      c.beat *= 1 + 1.8 * hump(u, 0.1, 0.3);
    },
  },
  finwave: {
    dur: 3,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.25, 0.3);
      c[s > 0 ? 'finL' : 'finR'] += (48 + 12 * Math.sin(t * 4)) * e;
      c.roll -= s * 22 * e;
    },
  },
  chew: {
    dur: 1.9,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.08, 0.25);
      c.jaw += (0.5 + 0.5 * Math.sin(t * 14)) * A.S.jawTalk * 0.45 * e;
      c.hp += Math.sin(t * 7) * 3 * e;
      c.wag *= 1 + 0.8 * e;
      c.roll += Math.sin(t * 6) * 8 * e;
      c.curl += 26 * e;
    },
  },
  snap: {
    dur: 0.5,
    f: (u, t, c) => {
      c.fwd += 0.08 * bump(u, 0.25, 0.18);
    },
  },
  boop: {
    dur: 1.2,
    f: (u, t, c) => {
      const e = bump(u, 0.16, 0.12);
      c.fwd -= 0.14 * e;
      c.pitch -= 9 * e;
      c.lid = Math.max(c.lid, e);
      c.roll += Math.sin(t * 16) * 7 * hump(clamp((u - 0.3) / 0.7, 0, 1), 0.2, 0.4);
      c.flat = Math.max(c.flat, 0.8 * e);
    },
  },
  shake: {
    dur: 1.2,
    f: (u, t, c) => {
      const e = hump(u, 0.12, 0.35);
      c.roll += Math.sin(t * 24) * 13 * e;
      c.hy += Math.sin(t * 24) * 6 * e;
      c.wag *= 1 + e;
    },
  },
  wiggle: {
    dur: 1.8,
    f: (u, t, c) => {
      const e = hump(u, 0.12, 0.35);
      c.roll += Math.sin(t * 12) * 20 * e;
      c.finF += 26 * e;
      c.jaw += 7 * e;
      c.wag *= 1 + 1.2 * e;
      c.beat *= 1 + e;
      c.lid = Math.max(c.lid, 0.5 * e);
      c.curl += Math.sin(t * 12) * 24 * e;
    },
  },
  flick: {
    dur: 1.4,
    f: (u, t, c) => {
      const e = hump(u, 0.1, 0.4);
      c.wag *= 1 + 2.4 * e;
      c.beat *= 1 + 1.6 * e;
      c.fwd += 0.1 * e;
    },
  },
  bank: {
    dur: 2.2,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.25, 0.35);
      c[s > 0 ? 'finL' : 'finR'] += 34 * e;
      c.roll -= s * 34 * e;
      c.yaw += s * 14 * e;
    },
  },
  barrel: {
    dur: 2.3,
    f: (u, t, c, k, s) => {
      c.roll += s * 360 * ease(u);
      c.wag *= 1 + hump(u);
    },
  },
  loop: {
    dur: 3.0,
    f: (u, t, c) => {
      circle(c, ease(u) * TAU, 0.4);
      c.wag *= 1 + 1.2 * hump(u);
      c.beat *= 1 + 0.9 * hump(u);
      c.look *= 1 - hump(u, 0.1, 0.1);
      c.jaw += 6 * hump(u);
    },
  },
  spyhop: {
    dur: 5.0,
    f: (u, t, c, k, s) => {
      const e = hump(u, 0.22, 0.22);
      c.pitch -= 74 * e;
      c.py += 0.26 * e + Math.sin(t * 2) * 0.02 * e;
      c.yaw += s * 46 * Math.sin((u - 0.5) * 5) * e;
      c.finL += 16 * e;
      c.finR += 16 * e;
      c.wag *= 1 + 0.6 * e;
      c.look *= 1 - 0.7 * e;
    },
  },
  song: {
    dur: 6.2,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.2);
      c.pitch += 16 * Math.sin(t * 0.9) * e;
      c.fin += (18 + 14 * Math.sin(t * 1.1)) * e;
      c.finL += 10 * e;
      c.finR += 10 * e;
      c.roll += Math.sin(t * 0.7) * 16 * e;
      c.lid = Math.max(c.lid, 0.7 * e);
      c.fz += 0.1 * e;
    },
  },
  gulp: {
    dur: 4.6,
    f: (u, t, c, k, s, A) => {
      const e = hump(u, 0.2, 0.2);
      c.yaw -= A.S.yaw * 0.8 * e;
      c.jaw += 52 * e;
      c.fz += 0.3 * e;
      c.pitch -= 7 * e;
      c.wag *= 1 + 0.5 * e;
    },
  },
  glide: {
    dur: 5.2,
    f: (u, t, c, k, s) => {
      const a = ease(u) * TAU,
        e = hump(u, 0.15, 0.15);
      c.px += -Math.sin(a) * 0.34 * s;
      c.pz += -(1 - Math.cos(a)) * 0.34;
      c.py += 0.1 * e;
      c.yaw += (-s * a) / D;
      c.roll += s * 24 * e;
      c.look *= 1 - e;
      c.wag *= 1 + 0.35 * e;
      c.beat *= 1.5;
    },
  },
  somersault: {
    dur: 4.4,
    f: (u, t, c) => {
      circle(c, ease(u) * TAU, 0.3);
      c.look *= 1 - hump(u, 0.1, 0.1);
      c.jaw += 7 * hump(u);
      c.beat *= 1.5;
    },
  },
  dance: {
    dur: 4.0,
    f: (u, t, c) => {
      const e = hump(u, 0.12, 0.2);
      c.px += Math.sin(t * 5) * 0.16 * e;
      c.yaw += Math.cos(t * 5) * 38 * e;
      c.py += Math.abs(Math.sin(t * 5)) * 0.06 * e;
      c.wag *= 1 + 1.6 * e;
      c.beat *= 1 + 1.4 * e;
      c.roll += Math.sin(t * 10) * 9 * e;
      c.jaw += 5 * (1 + Math.sin(t * 20)) * e;
    },
  },
  // the octopus
  armwave: {
    dur: 3.2,
    start: (A, s, arg) => {
      const a = A.acts[A.acts.length - 1];
      if (a.arg === undefined) a.arg = Math.random() < 0.5 ? 0 : 7;
    },
    f: (u, t, c, k, s, A, arg) => {
      c.arm = Math.max(c.arm, hump(u, 0.25, 0.3));
      c.armI = arg;
    },
  },
  squirt: {
    dur: 1.9,
    f: (u, t, c) => {
      const e = bump(u, 0.22, 0.1),
        g = hump(clamp((u - 0.12) / 0.7, 0, 1), 0.15, 0.5);
      c.gather = g;
      c.py += 0.3 * g;
      c.pz -= 0.24 * g;
      c.breathe += 3 * e;
    },
  },
  camouflage: {
    dur: 6.5,
    f: (u, t, c) => {
      const e = hump(u, 0.16, 0.2);
      c.flat = e * 0.9;
      c.tint = 0.95 * hump(u, 0.1, 0.28);
      c.lid = Math.max(c.lid, 0.45 * e);
      c.hy += Math.sin(t * 1.3) * 9 * e;
    },
  },
  hug: {
    dur: 2.6,
    f: (u, t, c) => {
      const e = hump(u, 0.2, 0.3);
      c.arm = Math.max(c.arm, 0.8 * e);
      c.armI = -2;
    },
  },
};
