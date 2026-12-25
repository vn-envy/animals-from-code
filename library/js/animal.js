// One animal in your own three.js scene. The page in this folder doesn't use this file; it is the short way in for everyone else.
//
//   import { addAnimal } from './library/js/animal.js';
//   const fox = await addAnimal(scene, 'fox', { x: 0, z: 0, facing: 20 });
//   renderer.setAnimationLoop((t) => { fox.update(clock.getDelta(), camera); renderer.render(scene, camera); });
//   fox.trick();            // the move it is known for
//   fox.touch(raycaster);   // answers a tap: { zone, at } or null
//
// The scene needs at least one DirectionalLight, because fur and ears are lit from its direction.
import * as THREE from 'three';
import { loadCreature } from './creature.js';
import { Actor, BODY } from './motion.js';
import { Swimmer, Octo, SWIMACTS } from './swim.js';
import { ACTS } from './acts.js';
import { waterOf } from './world.js';
import { ANIMALS, KINDS, TOUCH, TRICK_SOUND } from './animals.js';

export { KINDS, ANIMALS };

const V3 = THREE.Vector3,
  tmp = new V3();

export async function addAnimal(scene, kind, o = {}) {
  // a new animal can move, sound and react like one that is already here: addAnimal(scene, 'wolf', { like: 'fox' })
  const file = kind;
  if (o.like) kind = o.like;
  if (!ANIMALS[kind]) throw new Error(`No animal called "${kind}". There is: ${KINDS.join(', ')}`);
  const { x = 0, z = 0, facing, shells = 14, water = false, arrive = false, sound = null } = o,
    base = o.base || new URL('../animals/', import.meta.url),
    fam = BODY[kind].fam,
    W = water ? waterOf(kind) : null,
    cr = await loadCreature(kind, new URL(file + '.txt', base), shells, W),
    actor = new ({ swim: Swimmer, octo: Octo }[fam] || Actor)(cr);
  if (actor.home) Object.assign(actor.home, { x, z, yaw: facing === undefined ? actor.home.yaw : (facing * Math.PI) / 180 });
  if (arrive) actor.walkIn();
  else actor.place(x, z, facing === undefined ? actor.pose.yaw : (facing * Math.PI) / 180);
  scene.add(actor.root);
  const turns = {},
    list = fam === 'swim' || fam === 'octo' ? SWIMACTS : ACTS;
  let target = null,
    voice = null,
    due = [];

  const animal = {
    kind,
    ...ANIMALS[kind],
    actor,
    object: actor.root,
    acts: Object.keys(list),
    // call once a frame, with the seconds since the last one. It looks at the camera unless you gave it something else to look at.
    update(dt, camera) {
      const at = target || (camera && camera.position);
      if (at) actor.gaze.lerp(at, 1 - Math.exp(-dt * 4));
      actor.level = voice ? voice.level() : 0;
      actor.talking = voice && !voice.done ? 1 : 0;
      due = due.filter((d) => (d.t -= dt) > 0 || (d.f(), false));
      actor.update(dt);
      if (W) W.wTime.value = actor.t;
    },
    act(name, side = 1) {
      if (!list[name]) throw new Error(`${kind} has no act called "${name}". There is: ${animal.acts.join(', ')}`);
      actor.act(name, side);
      return animal;
    },
    trick() {
      actor.acts = [];
      actor.sitTo = 0;
      actor.act(BODY[kind].trick, 1);
      const s = TRICK_SOUND[kind] || [];
      for (let i = 0; sound && i < s.length; i += 2) due.push({ t: s[i + 1], f: () => animal.play(s[i]) });
      return animal;
    },
    // a call, if you passed { sound: new Sound() } and have called sound.wake() from a tap
    call(i = -1) {
      if (sound) voice = sound.call(kind, i);
      return animal;
    },
    play(name) {
      if (sound) voice = sound.play(name, { gain: 0.7 });
      return animal;
    },
    look(point) {
      target = point || null;
      return animal;
    },
    sit(on = true) {
      actor.sitTo = on ? 1 : 0;
      return animal;
    },
    // stroking: on while a finger moves over it
    pet(on = true, zone = 'back') {
      actor.petTo = on ? 1 : 0;
      actor.petZone = zone;
      return animal;
    },
    // which part a ray meets, without reacting
    hit(raycaster) {
      const r = raycaster.ray,
        s = actor.root.scale.x;
      let best = null,
        near = Infinity;
      for (const q of cr.zones) {
        q.bone.localToWorld(tmp.copy(q.pos)).sub(r.origin);
        const b = tmp.dot(r.direction),
          rad = q.r * s,
          d2 = tmp.lengthSq() - b * b,
          t = b - Math.sqrt(Math.max(0, rad * rad - d2));
        if (d2 < rad * rad && t < near) {
          near = t;
          best = { zone: q.name, bone: q.bone.name, side: /R(\d*|_\d)$/.test(q.bone.name) ? -1 : 1 };
        }
      }
      if (best) best.at = r.at(near, new V3());
      return best;
    },
    // answers a tap the way the page does
    touch(raycaster) {
      const h = animal.hit(raycaster);
      if (!h) return null;
      const zone = h.zone === 'leg' && /^(thigh|shin|hock|hfoot)/.test(h.bone) ? 'hind' : h.zone,
        T = TOUCH[kind],
        moves = T[zone] || T.back || T.head,
        n = (turns[zone] = (turns[zone] ?? -1) + 1),
        [move, snd] = moves[n % moves.length],
        arm = /^arm(\d)/.exec(h.bone);
      actor.happy = 1;
      if (zone === 'ear') actor.twitch(h.side > 0 ? 'L' : 'R');
      if (move === 'chase') actor.spin(1);
      else actor.act(move, move === 'lookback' ? 1 : h.side, 1, arm ? +arm[1] : undefined);
      if (typeof snd === 'string') animal.play(snd);
      else if (snd !== undefined) animal.call(snd);
      return h;
    },
    remove() {
      actor.root.removeFromParent();
      cr.dispose();
    },
  };
  return animal;
}
