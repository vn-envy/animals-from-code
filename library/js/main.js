import * as THREE from 'three';
import { loadCreature } from './creature.js';
import { Actor, BODY } from './motion.js';
import { Swimmer, Octo } from './swim.js';
import { makeWorld, waterOf, placeOf, Bits } from './world.js';
import { FOOD, CRUMB, DRY } from './food.js';
import { ANIMALS, KINDS, GROUPS, TOUCH, TRICK_SOUND } from './animals.js';
import { Sound } from './sound.js';

const $ = (id) => document.getElementById(id),
  D = Math.PI / 180,
  V3 = THREE.Vector3,
  clamp = (x, a, b) => Math.min(b, Math.max(a, x)),
  rnd = (a, b) => a + Math.random() * (b - a),
  ease = (t) => {
    t = clamp(t, 0, 1);
    return t * t * (3 - 2 * t);
  };
const keep = {
  get(k) {
    try {
      return localStorage.getItem(k);
    } catch {
      return null;
    }
  },
  set(k, v) {
    try {
      localStorage.setItem(k, v);
    } catch {
      /* private mode: nothing is kept */
    }
  },
};
const friends = new Set((keep.get('friends') || '').split(',').filter((k) => ANIMALS[k]));

const canvas = $('stage'),
  renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
const scene = new THREE.Scene(),
  camera = new THREE.PerspectiveCamera(34, 1, 0.1, 40),
  bits = new Bits();
scene.add(bits.points);
const quality = { dpr: Math.min(window.devicePixelRatio || 1, 2), shells: 14, slow: 0, n: 0, sum: 0 };

let kind = ANIMALS[keep.get('animal')] ? keep.get('animal') : 'cow',
  actor = null,
  world = null,
  awake = false,
  busy = false,
  speech = null,
  gazeHold = 0,
  clock = 0,
  camYaw = 0;
const gazeAt = new V3(0, 1, 5),
  sound = new Sound(),
  timers = new Set(),
  later = (s, f) => {
    const id = setTimeout(() => {
      timers.delete(id);
      f();
    }, s * 1000);
    timers.add(id);
  };

// ---- the cast: loaded when needed, and let go again so a phone doesn't run out of memory ----
const cast = new Map(),
  worlds = new Map(),
  loadActor = async (k) => {
    const c = await loadCreature(k, new URL('../animals/' + k + '.txt', import.meta.url), quality.shells, waterOf(k));
    return new ({ swim: Swimmer, octo: Octo }[BODY[k].fam] || Actor)(c);
  };
function hold(map, k, make, max, drop) {
  let p = map.get(k);
  if (p) {
    map.delete(k);
    map.set(k, p);
    return p;
  }
  p = make(k);
  p.catch(() => map.delete(k));
  map.set(k, p);
  for (const q of [...map.keys()]) {
    if (map.size <= max) break;
    if (q === k || q === kind) continue;
    const old = map.get(q);
    map.delete(q);
    old.then(drop, () => {});
  }
  return p;
}
const getActor = (k) =>
    hold(cast, k, loadActor, 3, (a) => {
      scene.remove(a.root);
      a.cr.dispose();
    }),
  getWorld = (k) =>
    hold(
      worlds,
      k,
      (q) => makeWorld(q, renderer),
      2,
      (w) => {
        scene.remove(w.group);
        w.dispose();
      },
    );

// ---- looking at it ----
let dist = 5,
  eyeY = 1,
  F = { w: 1.2, h: 1.3, x: 0, keys: [], m: 0 },
  zoom = 1,
  shake = 0;
function measure(a) {
  // how much room this animal takes up, seen from the front
  const p = a.cr.skin.geometry.attributes.position,
    S = a.S.scale,
    yaw = a.S.yaw * D,
    c = Math.cos(yaw),
    s = Math.sin(yaw),
    y0 = a.S.y || 0;
  let x0 = 9,
    x1 = -9,
    h = 0,
    lo = 9;
  for (let i = 0; i < p.count; i += 4) {
    const x = (p.getX(i) * c + p.getZ(i) * s) * S;
    x0 = Math.min(x0, x);
    x1 = Math.max(x1, x);
    h = Math.max(h, p.getY(i) * S + y0);
    lo = Math.min(lo, p.getY(i) * S + y0);
  }
  const keys = ['head', 'pelvis', 'earTipL', a.cr.list.filter((o) => /^tail/.test(o.name)).at(-1)?.name]
    .map((n) => a.b[n])
    .filter(Boolean);
  if (a.S.ear === 'fan') {
    x0 -= 0.1;
    x1 += 0.04;
  }
  return { w: x1 - x0, h, x: (x0 + x1) / 2, keys, top: null, cy: (h + lo) / 2, free: a.S.fam === 'swim' && !placeOf(a.kind).g };
}
let floorAt = 0.4,
  side = 0,
  distNow = 0,
  floorNow = 0; // where the feet stand on the screen (0 middle, 1 bottom), how far the animal is moved aside
function frame(snap) {
  const w = innerWidth,
    h = innerHeight,
    wide = w > h,
    low = wide && h < 520;
  renderer.setPixelRatio(quality.dpr);
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  const v = Math.tan(17 * D),
    hh = v * camera.aspect,
    W = Math.min(F.w, 1.75);
  const head = $('where').getBoundingClientRect().bottom || 90,
    ui = (awake ? $('controls') : $('start')).getBoundingClientRect().top || h * 0.7,
    feet = low ? h * 0.86 : awake ? ui - clamp(h * 0.062, 36, 64) : ui - 26;
  let room = Math.max(0.25, (feet - (wide ? 24 : head + 4)) / h);
  floorAt = (feet / h) * 2 - 1;
  side = low && awake ? 0.2 : 0;
  dist = Math.max(W / (2 * hh * (low ? 0.34 : wide ? 0.5 : 0.91)), (F.free ? 1.0 : Math.max(F.h, 0.95)) / (2 * v * room)) + 0.35;
  eyeY = F.free ? F.cy + 0.16 : clamp(F.h * 0.72, 0.55, 1.05);
  if (F.free) floorAt = ((head + feet) / 2 / h) * 2 - 1 - (wide ? 0 : 0.06);
  if (snap || !distNow) {
    distNow = dist;
    floorNow = floorAt;
  }
  camera.updateProjectionMatrix();
  bits.points.material.uniforms.px.value = (h * quality.dpr) / (2 * v);
  if (snack) layFood();
}
function aim(t) {
  const d = distNow * zoom,
    v = Math.tan(17 * D),
    phi = Math.atan(floorNow * v),
    th = Math.atan((eyeY - (F.free ? F.cy : 0)) / d) - phi,
    a = camYaw + Math.sin(t * 0.21) * 0.025,
    y = eyeY + Math.sin(t * 0.17) * 0.02,
    k = shake * 0.014,
    off = side * 2 * v * camera.aspect * d;
  camera.position.set(
    Math.sin(a) * d + Math.cos(a) * off + F.x * 0.85 + Math.sin(t * 83) * k,
    y + Math.sin(t * 97) * k,
    Math.cos(a) * d - Math.sin(a) * off,
  );
  camera.rotation.set(0, 0, 0);
  camera.rotation.order = 'YXZ';
  camera.rotation.y = a;
  camera.rotation.x = -th;
  camera.updateMatrixWorld();
  if (world) {
    const q = Math.max(1, (9 + d) / 14) * (1 + side * 1.6);
    world.back.scale.setScalar(q);
    world.back.position.y = 1.17 * q - 0.09;
    if (world.water) world.water.wNear.value = d - 0.5;
  }
}

function paint(k) {
  const P = placeOf(k),
    r = document.documentElement.style,
    A = ANIMALS[k];
  r.setProperty('--ink', P.ink);
  r.setProperty('--accent', P.accent);
  r.setProperty('--sky', P.sky);
  r.setProperty('--veil', P.ink === '#f2fbff' ? '6,38,72' : '255,255,250');
  $('name').textContent = A.name;
  $('where').textContent = (A.group === 2 ? 'Rare. ' : '') + A.where;
  $('name').classList.toggle('long', A.name.length > 9);
  for (const b of document.querySelectorAll('[data-k]')) {
    b.setAttribute('aria-current', b.dataset.k === k);
    b.classList.toggle('friend', friends.has(b.dataset.k));
  }
  const b = $('pick').querySelector(`[data-k=${k}]`);
  if (b)
    $('pick').scrollTo({
      left: b.offsetLeft - ($('pick').clientWidth - b.offsetWidth) / 2,
      behavior: awake && !calm() ? 'smooth' : 'auto',
    });
}
const calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches;
let arrived = false,
  sitWait = 1;
function enter(k, a, w) {
  timers.forEach(clearTimeout);
  timers.clear();
  if (actor) scene.remove(actor.root);
  if (world) scene.remove(world.group);
  kind = k;
  actor = a;
  world = w;
  scene.add(world.group, actor.root);
  scene.environment = world.env;
  scene.environmentIntensity = 0.55;
  actor.cr.shared.rim.value.set(world.place.rim).multiplyScalar(0.42);
  Object.assign(actor, { talking: 0, level: 0, petTo: 0, sitTo: 0, food: 0, acts: [] });
  F = measure(a);
  zoom = 1;
  wanted = false;
  dropFood();
  paint(k);
  frame(true);
  aim(clock);
  actor.walkIn();
  arrived = false;
  say();
  sound.prepare(k);
}
async function choose(k) {
  if (busy || !ANIMALS[k]) return;
  if (k === kind && actor) {
    greet();
    return;
  }
  busy = true;
  hush();
  const w = $('wipe'),
    still = calm();
  w.style.background = placeOf(k).accent;
  $('face').src = 'faces/' + k + '.jpg';
  $('wait').classList.add('on');
  const go = (a, b, ms) =>
    w.animate
      ? w.animate([{ transform: `scale(${a})` }, { transform: `scale(${b})` }], {
          duration: still ? 1 : ms,
          easing: 'cubic-bezier(.6,0,.3,1)',
          fill: 'forwards',
        }).finished
      : Promise.resolve();
  const next = Promise.all([getActor(k), getWorld(k)]);
  next.catch(() => {});
  await go(0, 1, 340);
  try {
    const [a, wd] = await next;
    enter(k, a, wd);
    keep.set('animal', k);
    for (let i = 0; i < 12; i++) actor.update(1 / 60);
    renderer.compile(scene, camera);
    render();
  } catch (e) {
    console.error(e);
    say('The ' + ANIMALS[k].name.toLowerCase() + ' couldn’t come. Check the connection and try again.', 6);
  }
  $('wait').classList.remove('on');
  await go(1, 0, 400);
  busy = false;
}
const step = (n) => choose(KINDS[(KINDS.indexOf(kind) + n + KINDS.length) % KINDS.length]);

// ---- words and voices ----
let sayUntil = 0;
function say(t, secs = 5) {
  const el = $('words'),
    A = ANIMALS[kind];
  if (t) sayUntil = clock + secs;
  else sayUntil = 0;
  const s = t || (friends.has(kind) ? A.fact : A.ask + '.');
  if (el.textContent !== s) {
    el.textContent = s;
    if (el.animate && !calm())
      el.animate(
        [
          { opacity: 0, transform: 'translateY(5px)' },
          { opacity: 1, transform: 'none' },
        ],
        200,
      );
  }
}
function hush() {
  if (speech) {
    speech.stop();
    speech = null;
  }
  if (purr) {
    purr.stop(0.3);
    purr = null;
  }
  if (actor) {
    actor.talking = 0;
    actor.level = 0;
  }
}
function mouth(h) {
  if (!h) return null;
  if (speech) speech.stop(0.05);
  speech = h;
  actor.talking = 1;
  h.end.then(() => {
    if (speech === h) {
      speech = null;
      if (actor) {
        actor.talking = 0;
        actor.level = 0;
      }
    }
  });
  return h;
} // the mouth moves with the sound
const isCall = (n) => new RegExp('^' + kind + '\\d').test(n);
function call(i = -1) {
  const e = kind === 'elephant' && i !== 2;
  if (e) actor.act('trumpet', 1);
  else if (BODY[kind].fam === 'quad' || BODY[kind].fam === 'bird') actor.act('call', 1);
  if (i < 0 && e) i = Math.random() < 0.5 ? 0 : 1;
  return mouth(sound.call(kind, i));
}
function greet() {
  actor.happy = 1;
  const g =
    {
      elephant: 'reach',
      dog: 'jump',
      cat: 'arch',
      octopus: 'armwave',
      shoebill: 'wings',
      penguin: 'wings',
      rabbit: 'standup',
      axolotl: 'gillflick',
      dolphin: 'yes',
    }[kind] || (BODY[kind].fam === 'swim' ? 'nuzzle' : 'nod');
  actor.act(g, 1);
  later(0.18, () => {
    if (!speech) mouth(sound.call(kind));
  });
}

// ---- the star: what this animal is famous for ----
const ROOM = {
  sheep: 1.3,
  rabbit: 1.42,
  fox: 1.45,
  tiger: 1.28,
  horse: 1.38,
  redpanda: 1.2,
  dolphin: 1.35,
  orca: 1.25,
  manta: 1.2,
  okapi: 1.12,
  turtle: 1.2,
  axolotl: 1.15,
  pangolin: 1.1,
  penguin: 1.1,
  clownfish: 1.15,
};
let wanted = false,
  spray = 0,
  purr = null,
  held = null,
  fx = null;
function trick() {
  if (!actor || busy) return;
  if (actor.path && !arrived) {
    wanted = true;
    return;
  }
  if (actor.path || (snack && snack.state === 'eat')) return;
  hush();
  actor.acts = [];
  actor.sitTo = 0;
  sitWait = 5;
  const S = BODY[kind];
  actor.act(S.trick, 1);
  fx = { k: kind, t: 0 };
  if (kind === 'elephant') spray = 2.15;
  const s = TRICK_SOUND[kind] || [];
  for (let i = 0; i < s.length; i += 2)
    later(s[i + 1], () => {
      if (isCall(s[i])) mouth(sound.call(kind, +s[i].slice(-1) - 1));
      else sound.play(s[i], { gain: 0.7 });
    });
  say(ANIMALS[kind].trick, 7);
}
const tmp = new V3(),
  tmp2 = new V3(),
  bone = (n, o) => (actor.b[n] || actor.b.pelvis).localToWorld((o || tmp2.set(0, 0, 0)).clone());
function trickBits(dt) {
  // mud, leaves, snow and bubbles kicked up by the big moves
  if (!fx || fx.k !== kind) return;
  fx.t += dt;
  const t = fx.t,
    S = actor.root.scale.x,
    on = (a, b, rate) => t > a && t < b && Math.random() < rate * dt,
    puffs = (at, n, c, size = 0.1, up = 0.3) => {
      for (let i = 0; i < n; i++) bits.add(5, at, tmp.set(rnd(-0.5, 0.5), rnd(0.05, up), rnd(-0.3, 0.5)), size, rnd(0.5, 0.9), c);
    },
    spit = (at, n, c) => {
      for (let i = 0; i < n; i++)
        bits.add(3, at, tmp.set(rnd(-0.7, 0.7), rnd(0.5, 1.3), rnd(-0.3, 0.8)), rnd(0.018, 0.04), 1.2, c);
    };
  if (kind === 'pig' && on(0.7, 3.7, 26)) spit(bone('chest').setY(0.05), 1, '#5a4230');
  if (kind === 'fox' && t > 1.75 && !fx.a) {
    fx.a = 1;
    spit(bone('head').setY(0.04), 16, '#dd7d22');
    spit(bone('head').setY(0.04), 10, '#f2c04c');
  }
  if (kind === 'penguin' && on(0.8, 3.4, 22)) puffs(bone('chest').setY(0.03), 1, '#ffffff', 0.12);
  if (kind === 'tiger' && t > 2.1 && !fx.a) {
    fx.a = 1;
    puffs(bone('chest').setY(0.03), 8, '#c8d0a0');
  }
  if (kind === 'horse' && t > 2.1 && !fx.a) {
    fx.a = 1;
    puffs(bone('chest').setY(0.03), 8, '#d8d8b0');
  }
  if (kind === 'rhino' && on(0.1, 1.3, 14)) puffs(bone('ffootL').setY(0.03), 1, '#c8b890');
  if (kind === 'gharial' && on(0.3, 2.9, 40))
    bits.add(
      1,
      bone('head')
        .setY(0.04)
        .add(tmp.set(rnd(-0.3, 0.3), 0, rnd(0, 0.4))),
      tmp2.set(rnd(-0.2, 0.2), rnd(0.5, 1.0), rnd(-0.1, 0.2)),
      rnd(0.014, 0.03),
      1,
    );
  if (world.water && on(0.2, 3.5, kind === 'octopus' ? 5 : 16))
    bits.add(
      2,
      bone('chest').add(tmp.set(rnd(-0.3, 0.3), rnd(-0.1, 0.3), rnd(-0.2, 0.3))),
      tmp2.set(rnd(-0.2, 0.2), 0.2, 0),
      rnd(0.03, 0.07),
      rnd(1.2, 2.2),
    );
  if (t > 7) fx = null;
}

// ---- touching ----
const ray = new THREE.Raycaster(),
  ndc = new THREE.Vector2(),
  count = {},
  sight = (x, y) => {
    ndc.set((x / innerWidth) * 2 - 1, 1 - (y / innerHeight) * 2);
    ray.setFromCamera(ndc, camera);
    return ray.ray;
  };
function under(x, y) {
  if (!actor) return null;
  const r0 = sight(x, y);
  let best = null,
    bt = 1e9;
  const S = actor.root.scale.x;
  for (const pass of [1.0, 1.35]) {
    for (const z of actor.cr.zones) {
      z.bone.localToWorld(tmp.copy(z.pos));
      const oc = tmp.sub(r0.origin),
        b = oc.dot(r0.direction),
        r = z.r * S * pass,
        d2 = oc.lengthSq() - b * b;
      if (d2 > r * r) continue;
      const t = b - Math.sqrt(r * r - d2);
      if (t < bt) {
        bt = t;
        best = { zone: z.name, side: /R(\d*|_\d)$/.test(z.bone.name) ? -1 : 1, bone: z.bone.name };
      }
    }
    if (best) break;
  }
  if (best) {
    best.at = r0.at(bt, new V3());
    if (best.zone === 'leg' && /^(thigh|shin|hock|hfoot)/.test(best.bone)) best.zone = 'hind';
  }
  return best;
}
function lookAt(h) {
  gazeAt.copy(h ? h.at : ray.ray.at(dist * 0.75, tmp)).addScaledVector(ray.ray.direction, h ? -0.9 : 0);
  gazeHold = 1.6;
}
function react(h) {
  const T = TOUCH[kind],
    list = T[h.zone] || T.back || T.head,
    key = kind + h.zone,
    n = (count[key] = (count[key] ?? -1) + 1),
    [move, snd] = list[n % list.length];
  actor.happy = Math.min(1.4, (actor.happy || 0) + 0.6);
  actor.idleAt = 4;
  actor.acts = actor.acts.filter((a) => a.t > a.dur * 0.7);
  if (h.zone === 'ear') actor.twitch(h.side > 0 ? 'L' : 'R');
  const arm = /^arm(\d)/.exec(h.bone);
  if (move === 'chase') {
    actor.sitTo = 0;
    actor.spin(1);
  } else actor.act(move, move === 'lookback' ? 1 : h.side, 1, arm ? +arm[1] : undefined);
  if (world.water && Math.random() < 0.6)
    for (let i = 0; i < 3; i++) bits.add(2, h.at, tmp.set(rnd(-0.15, 0.15), rnd(0.1, 0.3), 0.1), rnd(0.03, 0.06), rnd(1, 1.8));
  if (speech) return;
  if (snd === 'water') {
    spray = 2.15;
    later(1.1, () => sound.play('water', { gain: 0.5 }));
  } else if (typeof snd === 'string') sound.play(snd, { gain: 0.8 });
  else if (snd !== undefined) mouth(sound.call(kind, snd));
}
function poke(x, y) {
  // a tap beside the animal
  const r = sight(x, y).direction,
    o = ray.ray.origin,
    id = world.id;
  let at;
  if (world.floor && r.y < -0.02 && -o.y / r.y < 9)
    at = o
      .clone()
      .addScaledVector(r, -o.y / r.y)
      .setY(0.03);
  else at = o.clone().addScaledVector(r, dist * 0.9);
  if (world.water) {
    for (let i = 0; i < 7; i++)
      bits.add(
        2,
        at.clone().add(tmp.set(rnd(-0.08, 0.08), rnd(0, 0.1), 0)),
        tmp2.set(rnd(-0.12, 0.12), rnd(0.05, 0.4), 0),
        rnd(0.03, 0.09),
        rnd(1.4, 2.6),
      );
    sound.play('bubbles', { gain: 0.5 });
    return;
  }
  if (at.y > 0.1) return;
  const c = {
    farm: ['#7fb83c', '#a3cc54'],
    meadow: ['#7fb83c', '#ffffff'],
    savanna: ['#dcbf6e', '#c8a058'],
    beach: ['#f6e2b8', '#ecd2a0'],
    autumn: ['#dd7d22', '#f2a93c'],
    jungle: ['#6fae44', '#a9cd68'],
    bamboo: ['#8fbf4c', '#b5d472'],
    peaks: ['#ffffff', '#e8f0fa'],
    ice: ['#ffffff', '#dcecf8'],
    wetland: ['#c9e2e8', '#a8c8d0'],
    room: ['#f0dfc0', '#d9785a'],
  }[id];
  for (let i = 0; i < 9; i++)
    bits.add(3, at, tmp.set(rnd(-0.5, 0.5), rnd(0.5, 1.1), rnd(-0.3, 0.4)), rnd(0.014, 0.03), 1, c[i % 2]);
}

// ---- feeding ----
let snack = null;
const YUM = { fish: 1, krill: 1, plankton: 1, worm: 1, ants: 1, shrimp: 1 },
  mouthPos = new V3();
function mouthAt(v = mouthPos) {
  const cr = actor.cr;
  if (kind === 'octopus') return cr.bones.pelvis.localToWorld(v.set(0, 0.06, 0.26));
  const z = cr.zones.filter((q) => q.name === 'nose');
  if (kind === 'elephant') {
    const e = z.at(-1);
    return e.bone.localToWorld(v.copy(e.pos));
  }
  if (cr.extras.mouthAt) return cr.extras.mouthAt.bone.localToWorld(v.copy(cr.extras.mouthAt.pos));
  return z[0].bone.localToWorld(v.copy(z[0].pos));
}
const toScreen = (p) => {
  const q = tmp2.copy(p).project(camera);
  return [((q.x + 1) / 2) * innerWidth, ((1 - q.y) / 2) * innerHeight];
};
function dropFood() {
  if (snack) {
    scene.remove(snack.o);
    snack.o.traverse((m) => {
      if (m.geometry) m.geometry.dispose();
      if (m.material) m.material.dispose();
    });
    snack = null;
  }
}
function serve() {
  dropFood();
  const o = FOOD[ANIMALS[kind].food](),
    g = new THREE.Group();
  g.add(o);
  const bb = new THREE.Box3().setFromObject(o).getSize(tmp);
  o.scale.setScalar(1.12 / Math.max(bb.x, bb.y, 0.8));
  snack = { o: g, in: o, home: new V3(), pos: new V3(), state: 'rest', t: 0, s: 1, grow: 0, spin: rnd(-0.5, 0.5) };
  o.position.y = 0;
  const b = new THREE.Box3().setFromObject(o);
  snack.low = -b.min.y;
  scene.add(g);
  layFood();
  snack.pos.copy(snack.home);
}
function layFood() {
  // rests on the ground beside the animal, always inside the picture
  const w = innerWidth,
    h = innerHeight,
    wide = w > h,
    low = wide && h < 520,
    ui = $('controls').getBoundingClientRect().top || h * 0.8,
    x = low ? 0.47 : wide ? 0.26 : 0.785,
    y = low ? 0.84 : wide ? 0.8 : (ui - clamp(h * 0.036, 24, 34)) / h,
    z0 = zoom,
    d0 = distNow,
    f0 = floorNow;
  zoom = 1;
  distNow = dist;
  floorNow = floorAt;
  aim(clock);
  zoom = z0;
  distNow = d0;
  floorNow = f0;
  const r = sight(w * x, h * y);
  snack.size = dist * (wide ? 0.085 : 0.068) * ({ krill: 1.25, plankton: 1.25 }[ANIMALS[kind].food] || 1);
  const hh = snack.low * snack.size + 0.012;
  if (world.floor) snack.home.copy(r.origin).addScaledVector(r.direction, (hh - r.origin.y) / r.direction.y);
  else snack.home.copy(r.origin).addScaledVector(r.direction, dist * 0.86);
}
const near = (x, y) => {
  if (!snack || snack.state === 'eat') return false;
  const [a, b] = toScreen(snack.pos);
  return Math.hypot(a - x, b - y) < Math.max(46, innerHeight * 0.055);
};
function dragFood(x, y) {
  snack.fx = x;
  snack.fy = y;
}
function eat() {
  const f = ANIMALS[kind].food;
  snack.state = 'eat';
  snack.t = 0;
  snack.from = snack.pos.clone();
  snack.bites = YUM[f] || kind === 'elephant' || kind === 'octopus' ? 1 : 3;
  snack.bit = 0;
  actor.food = 0;
  actor.acts = [];
  actor.happy = 1.4;
  actor.act('snap');
  if (kind === 'octopus') actor.act('hug');
  later(0.22, () => {
    if (snack) actor.act('chew');
  });
  hush();
  later(0.3, () => sound.play(snack && snack.bites === 1 ? 'gulp' : DRY.has(f) ? 'crunch' : 'munch', { gain: 0.8 }));
  const first = !friends.has(kind);
  friends.add(kind);
  keep.set('friends', [...friends].join(','));
  later(1.5, () => {
    for (let i = 0; i < (first ? 12 : 5); i++)
      bits.add(
        i % 3 && first ? 4 : 0,
        bone('head').add(tmp.set(rnd(-0.35, 0.35), rnd(0, 0.3), 0.25)),
        tmp2.set(rnd(-0.2, 0.2), rnd(0.15, 0.4), 0),
        rnd(0.07, 0.11),
        rnd(1.1, 1.8),
      );
    if (first) {
      sound.play('friend', { gain: 0.7 });
      tally();
      say(friends.size === KINDS.length ? 'You’re friends with every animal here!' : 'You made a new friend!', 3.2);
    } else say(ANIMALS[kind].fact, 6);
  });
  later(2.5, () => {
    if (!speech) mouth(sound.call(kind));
  });
  later(5.2, () => {
    if (snack && snack.state === 'gone') serve();
  });
}
function feedStep(dt) {
  const s = snack;
  if (!s) return;
  s.t += dt;
  s.grow = Math.min(1, s.grow + dt * 3.2);
  const m = mouthAt(),
    [mx, my] = toScreen(m),
    dM = camera.position.distanceTo(m);
  let want = 0,
    k = 1;
  if (s.state === 'held') {
    const lift = innerHeight * 0.045,
      x = s.fx,
      y = s.fy - lift,
      near01 = 1 - clamp(Math.hypot(x - mx, y - my) / (innerHeight * 0.34), 0, 1),
      dF = camera.position.distanceTo(s.home) * 0.93,
      r = sight(x, y);
    tmp.copy(r.origin).addScaledVector(r.direction, dF + (dM - 0.06 - dF) * ease(near01 * 1.5));
    if (world.floor) tmp.y = Math.max(tmp.y, s.low * s.size);
    s.pos.lerp(tmp, 1 - Math.exp(-dt * 22));
    want = ease((near01 - 0.25) / 0.55);
    gazeAt.copy(s.pos);
    gazeHold = 0.6;
    actor.idleAt = 2;
    if (near01 > 0.84) {
      eat();
      return;
    }
  } else if (s.state === 'fly') {
    const u = ease(s.t / 0.75);
    s.pos.lerpVectors(s.from, m, u);
    s.pos.y += Math.sin(u * Math.PI) * 0.25;
    want = ease((u - 0.2) / 0.5);
    gazeAt.copy(s.pos);
    gazeHold = 0.6;
    if (u >= 0.97) {
      eat();
      return;
    }
  } else if (s.state === 'rest') s.pos.lerp(s.home, 1 - Math.exp(-dt * 9));
  else if (s.state === 'eat') {
    s.pos.lerpVectors(s.from, m, ease(s.t / 0.2));
    if (kind === 'elephant') k = 1 - ease((s.t - 0.75) / 0.3);
    else if (s.bites === 1) k = 1 - ease((s.t - 0.12) / 0.3);
    else {
      const b = Math.min(3, Math.floor((s.t + 0.28) / 0.55));
      if (b > s.bit) {
        s.bit = b;
        if (!YUM[ANIMALS[kind].food])
          for (let i = 0; i < 5; i++)
            bits.add(
              world.water ? 2 : 3,
              m,
              tmp.set(rnd(-0.3, 0.3), rnd(0.05, 0.4), rnd(0.1, 0.4)),
              rnd(0.012, 0.024),
              1,
              CRUMB[ANIMALS[kind].food],
            );
      }
      k = 1 - b / 3;
    }
    if (k <= 0.01 && s.t > 0.4) {
      s.state = 'gone';
      s.o.visible = false;
    }
  }
  if (s.state === 'gone') {
    actor.food = 0;
    return;
  }
  actor.food += (want - actor.food) * Math.min(1, dt * 10);
  if (actor.food < 0.01) actor.food = 0;
  s.s += (k - s.s) * Math.min(1, dt * 16);
  s.o.position.copy(s.pos);
  if (!world.floor && s.state === 'rest') s.o.position.y += Math.sin(clock * 1.4) * 0.03;
  const q = s.size * s.s * (1 - Math.pow(1 - s.grow, 3)) * (s.state === 'held' ? 1.12 : 1);
  s.o.scale.setScalar(Math.max(0.0001, q));
  s.o.rotation.y = s.spin + (s.state === 'rest' ? Math.sin(clock * 0.7) * 0.12 : 0);
  const hop = s.state === 'rest' ? Math.max(0, Math.sin(clock * 1.05)) ** 30 : 0;
  s.o.position.y += hop * 0.06;
  s.in.userData.tick && s.in.userData.tick(clock);
}

const pts = new Map();
canvas.addEventListener('pointerdown', (e) => {
  if (!awake || busy) return;
  sound.ctx && sound.ctx.state !== 'running' && sound.wake();
  try {
    canvas.setPointerCapture(e.pointerId);
  } catch {
    /* fine */
  }
  const p = { x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, h: null, moved: 0 };
  pts.set(e.pointerId, p);
  if (near(p.x, p.y) && snack.state === 'rest') {
    p.food = true;
    snack.state = 'held';
    dragFood(p.x, p.y);
    return;
  }
  p.h = under(p.x, p.y);
  lookAt(p.h);
  if (p.h) react(p.h);
});
canvas.addEventListener('pointermove', (e) => {
  const p = pts.get(e.pointerId);
  if (!p) return;
  p.moved += Math.hypot(e.clientX - p.x, e.clientY - p.y);
  p.x = e.clientX;
  p.y = e.clientY;
  if (p.food) {
    dragFood(p.x, p.y);
    return;
  }
  if (!p.h) return;
  const h = under(p.x, p.y);
  lookAt(h);
  if (h && p.moved > 34) {
    held = e.pointerId;
    actor.petTo = 1;
    actor.petZone = h.zone;
    actor.lean = Math.sign(p.x - innerWidth / 2) || 1;
    if (/^(cat|tiger|lion)$/.test(kind) && !purr)
      purr = sound.play('purr', { gain: 1, loop: true, rate: kind === 'cat' ? 1 : 0.78 });
    if (Math.random() < 0.1)
      bits.add(0, h.at.addScaledVector(ray.ray.direction, -0.12), tmp.set((Math.random() - 0.5) * 0.12, 0.26, 0), 0.085, 1.5);
  }
});
const lift = (e) => {
  const p = pts.get(e.pointerId);
  if (!p) return;
  pts.delete(e.pointerId);
  if (held === e.pointerId) {
    held = null;
    actor.petTo = 0;
    if (purr) {
      purr.stop(0.5);
      purr = null;
    }
  }
  if (p.food) {
    if (snack && snack.state === 'held') {
      if (p.moved < 12) {
        snack.state = 'fly';
        snack.t = 0;
        snack.from = snack.pos.clone();
      } else {
        snack.state = 'rest';
        say();
      }
    }
    return;
  }
  const dx = e.clientX - p.x0;
  if (!p.h && Math.abs(dx) > 46 && Math.abs(dx) > Math.abs(e.clientY - p.y0) * 1.3) step(dx < 0 ? 1 : -1);
  else if (!p.h && p.moved < 14 && world) poke(p.x, p.y);
};
canvas.addEventListener('pointerup', lift);
canvas.addEventListener('pointercancel', lift);
for (const n of ['contextmenu', 'gesturestart', 'dblclick']) document.addEventListener(n, (e) => e.preventDefault());
canvas.addEventListener('keydown', (e) => {
  if (!awake) return;
  if (e.key === 'ArrowRight') step(1);
  else if (e.key === 'ArrowLeft') step(-1);
  else if (e.key === 'f' && snack && snack.state === 'rest') {
    snack.state = 'fly';
    snack.t = 0;
    snack.from = snack.pos.clone();
  } else if (e.key === 's') trick();
  else if (e.key === ' ' || e.key === 'Enter') {
    e.preventDefault();
    call();
  }
});

// ---- every frame ----
const nose = new V3(),
  foot = new V3();
function tick(dt) {
  clock += dt;
  {
    const q = 1 - Math.exp(-dt * 5);
    distNow += (dist - distNow) * q;
    floorNow += (floorAt - floorNow) * q;
  }
  aim(clock);
  if (!actor) return;
  const S = actor.S;
  if (!actor.path && !arrived) {
    arrived = true;
    sitWait = kind === 'dog' ? 2.6 : kind === 'cat' ? 1.4 : rnd(4, 7);
    if (awake) {
      if (!speech) mouth(sound.call(kind));
      if (kind === 'dog') actor.act('bow');
      serve();
      later(2.5, () => {
        getActor(KINDS[(KINDS.indexOf(kind) + 1) % KINDS.length]).catch(() => {});
      });
      if (wanted) {
        wanted = false;
        later(0.35, trick);
      }
    }
  }
  if (arrived && S.sit) {
    sitWait -= dt;
    if (!actor.busySit()) {
      if (sitWait < 0) actor.sitTo = 1;
    } else sitWait = 2.4;
  }
  gazeHold -= dt;
  if (gazeHold > 0) actor.gaze.lerp(gazeAt, 1 - Math.exp(-dt * 9));
  else actor.gaze.lerp(camera.position, 1 - Math.exp(-dt * 4));
  if (sayUntil && clock > sayUntil) say();
  feedStep(dt);
  actor.level = speech ? speech.level() : 0;
  actor.update(dt);
  shake += ((actor.quake || 0) - shake) * Math.min(1, dt * 14);
  trickBits(dt);
  // step back when it stands up tall or leaps
  let top = 0;
  for (const b of F.keys) top = Math.max(top, b.getWorldPosition(tmp).y);
  if (!actor.path) {
    if (F.top === null) F.top = top;
    F.top = Math.max(F.top, 0);
    const ahead = fx && fx.t < 4.5 && actor.busy(S.trick) ? ROOM[kind] || 1 : 1,
      need = clamp(1 + ((top - F.top - 0.1) / Math.max(1.0, F.h)) * 0.95, ahead, 1.75);
    zoom += (need - zoom) * Math.min(1, dt * (need > zoom ? 6 : 1.6));
  } else zoom += (1 - zoom) * Math.min(1, dt * 3);
  if (spray > 0) {
    spray -= dt;
    if (spray < 1.05 && kind === 'elephant') {
      const b = actor.b.trunk9,
        d = tmp.set(Math.sin(actor.pose.yaw), 1.05, Math.cos(actor.pose.yaw));
      nose.set(0, -0.03, 0.05);
      b.localToWorld(nose);
      for (let i = 0; i < 3; i++)
        bits.add(
          1,
          nose,
          d
            .clone()
            .multiplyScalar(0.9 + Math.random() * 0.5)
            .add(new V3((Math.random() - 0.5) * 0.8, Math.random() * 0.4, (Math.random() - 0.5) * 0.6)),
          0.026 + Math.random() * 0.024,
          1.7,
        );
    }
  }
  if (world.water && Math.random() < dt * 0.9) {
    mouthAt(nose);
    for (let i = 0; i < 2; i++)
      bits.add(2, nose, tmp.set(rnd(-0.06, 0.06), rnd(0.05, 0.2), 0.05), rnd(0.018, 0.042), rnd(1.4, 2.4));
  }
  if (world.floor) {
    const q = actor.root.scale.x,
      sit = Math.max(0, actor.sitN || 0),
      P = actor.b.pelvis.getWorldPosition(tmp),
      high = S.fam === 'swim' ? clamp(1 - P.y * 0.55, 0.1, 1) : clamp(1.25 - (P.y - (F.p0 || (F.p0 = P.y))) * 1.6, 0.25, 1);
    world.shade.position.x = P.x;
    world.shade.position.z = P.z - 0.03;
    world.shade.rotation.z = actor.pose.yaw;
    world.shade.scale.set(
      Math.min(1.5, 0.62 * q * (S.fam === 'octo' ? 2.6 : 1)),
      Math.min(1.9, (S.fam === 'bird' ? 0.7 : S.fam === 'octo' ? 1.5 : 1.45) - sit * 0.5) * q,
      1,
    );
    world.shade.material.opacity = high;
    world.steps.forEach((m, i) => {
      const l = actor.legs[i];
      if (!l) {
        m.visible = false;
        return;
      }
      const z = l.F.getWorldPosition(foot),
        up = Math.max(0, z.y - l.home.y * q),
        k = kind === 'elephant' || kind === 'rhino' ? 0.36 : 0.21;
      m.visible = true;
      m.position.x = z.x;
      m.position.z = z.z + 0.03;
      m.scale.setScalar(k * Math.min(1.2, q) * (1 + up * 2));
      m.material.opacity = Math.max(0, 1 - up * 6);
    });
  }
  camYaw += ((actor.gaze.x - camera.position.x) * 0.006 - camYaw) * Math.min(1, dt * 2);
  world.update(clock);
  bits.update(dt);
}
const render = () => renderer.render(scene, camera);
// phones differ a lot: give up a little sharpness and fur if frames come slowly
function adapt(ms) {
  if (!awake || busy || ms > 250) return;
  quality.sum += ms;
  if (++quality.n < 50) return;
  const avg = quality.sum / quality.n;
  quality.n = quality.sum = 0;
  if (avg < 23) {
    quality.slow = 0;
    return;
  }
  if (++quality.slow < 2) return;
  quality.slow = 0;
  if (quality.shells > 10) quality.shells = 10;
  else if (quality.dpr > 1.5) quality.dpr = 1.5;
  else if (quality.shells > 7) quality.shells = 7;
  else if (quality.dpr > 1.1) quality.dpr = 1.1;
  else return;
  for (const c of cast.values())
    c.then(
      (a) => a.cr.fur && a.cr.fur.setShells(quality.shells),
      () => {},
    );
  frame();
}
let prev = 0;
const manual = window.__manual;
function loop(t) {
  const ms = t - prev;
  prev = t;
  if (!$('library').open) {
    tick(Math.min(0.05, ms / 1000));
    render();
    adapt(ms);
  }
  requestAnimationFrame(loop);
}
addEventListener('resize', () => frame(true));

// ---- choosing an animal ----
const HEART =
  '<svg class="heart" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21C5 15.5 2.5 12 2.5 8.3A5 5 0 0 1 12 6a5 5 0 0 1 9.5 2.3C21.5 12 19 15.5 12 21z"/></svg>';
function face(k, name) {
  const b = document.createElement('button'),
    i = new Image();
  i.loading = 'lazy';
  i.src = 'faces/' + k + '.jpg';
  i.alt = '';
  b.dataset.k = k;
  const r = document.createElement('span');
  r.className = 'ring';
  r.append(i);
  r.insertAdjacentHTML('beforeend', HEART);
  b.append(r);
  if (name) {
    const s = document.createElement('span');
    s.textContent = ANIMALS[k].name;
    b.append(s);
  } else b.setAttribute('aria-label', ANIMALS[k].name);
  b.onclick = async () => {
    $('library').open && $('library').close();
    await sound.wake();
    choose(k);
  };
  return b;
}
for (const k of KINDS) $('pick').append(face(k));
GROUPS.forEach((g, i) => {
  const h = document.createElement('h3'),
    d = document.createElement('div');
  h.textContent = g;
  d.className = 'grid';
  for (const k of KINDS) if (ANIMALS[k].group === i) d.append(face(k, true));
  $('shelves').append(h, d);
});
function tally() {
  $('count').textContent = friends.size ? `Friends: ${friends.size} of ${KINDS.length}` : 'Feed an animal to make a friend';
  for (const b of document.querySelectorAll('[data-k]')) b.classList.toggle('friend', friends.has(b.dataset.k));
}
tally();
$('all').onclick = () => {
  hush();
  $('library').showModal();
  const b = $('library').querySelector(`[data-k=${kind}]`);
  b && b.scrollIntoView({ block: 'center' });
};
$('close').onclick = () => $('library').close();
$('star').onclick = async () => {
  await sound.wake();
  trick();
};

// ---- beginning ----
document.addEventListener('visibilitychange', async () => {
  if (!awake) return;
  if (document.hidden) {
    hush();
    sound.ctx && sound.ctx.suspend();
  } else {
    await sound.wake();
    stayOn();
  }
});
async function stayOn() {
  try {
    await navigator.wakeLock.request('screen');
  } catch {
    /* the screen may dim, nothing breaks */
  }
}
$('go').onclick = async () => {
  if (!actor) return;
  awake = true;
  $('start').classList.add('gone');
  $('controls').hidden = false;
  paint(kind);
  say();
  frame();
  await sound.wake();
  stayOn();
  sound.prepare(kind);
  if (!actor.path) {
    greet();
    serve();
  }
};

(async () => {
  paint(kind);
  frame(true);
  aim(0);
  try {
    const [a, w] = await Promise.all([getActor(kind), getWorld(kind)]);
    enter(kind, a, w);
  } catch (e) {
    console.error(e);
    $('intro').textContent = 'The animals couldn’t load. Check the connection and open the page again.';
    $('go').textContent = 'Try again';
    $('go').disabled = false;
    $('go').onclick = () => location.reload();
    return;
  }
  $('go').textContent = 'Meet the animals';
  $('go').disabled = false;
  if (manual)
    manual({
      tick,
      render,
      sound,
      choose,
      under,
      react,
      trick,
      eat,
      serve,
      mouthAt,
      toScreen,
      bits,
      friends,
      get snack() {
        return snack;
      },
      get actor() {
        return actor;
      },
      get world() {
        return world;
      },
      get kind() {
        return kind;
      },
      get busy() {
        return busy;
      },
      get zoom() {
        return zoom;
      },
      get F() {
        return F;
      },
      get dist() {
        return dist;
      },
      frame,
      quality,
      camera,
      scene,
      renderer,
      cast,
      worlds,
    });
  else
    requestAnimationFrame((t) => {
      prev = t;
      loop(t);
    });
})();
