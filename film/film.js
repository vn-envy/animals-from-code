// The launch film, drawn frame by frame. film/render.py opens this page, calls open(scene), then draw(t) for every frame.
import * as THREE from 'three';
import { loadCreature } from '../library/js/creature.js';
import { Actor, BODY } from '../library/js/motion.js';
import { Swimmer, Octo } from '../library/js/swim.js';
import { makeWorld, waterOf } from '../library/js/world.js';
import { ANIMALS } from '../library/js/animals.js';

const W = 1920, H = 1080, D = Math.PI / 180, V3 = THREE.Vector3, M4 = THREE.Matrix4;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); }, inout = (t) => { t = clamp(t); return t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2; }, out = (t) => 1 - (1 - clamp(t)) ** 4;
const span = (t, a, b) => clamp((t - a) / (b - a)), pop = (t) => { t = clamp(t); return t === 0 ? 0 : 1 + 2.4 * (t - 1) ** 3 + 1.4 * (t - 1) ** 2; };
let seed = 11; Math.random = () => ((seed = (seed * 48271) % 2147483647) / 2147483647); // the same film every time

const cv = document.getElementById('c'), x = cv.getContext('2d'), gl = document.getElementById('gl');
const R = new THREE.WebGLRenderer({ canvas: gl, antialias: true, preserveDrawingBuffer: true });
R.setPixelRatio(1); R.setSize(W, H, false); R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFShadowMap; R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.06; R.localClippingEnabled = true;

const facts = await (await fetch('data/facts.json')).json(), num = (n) => Math.round(n).toLocaleString('en-US');
await Promise.all([document.fonts.load('800 80px Bric'), document.fonts.load('400 30px Mart')]);

// ---- lettering ----
function word(s, px, py, size, { a = 1, w = 700, c = '#fff', f = 'Bric', al = 'left', ls = 0 } = {}) {
  if (a <= 0) return 0; x.save(); x.globalAlpha *= a; x.fillStyle = c; x.font = `${w} ${size}px ${f}`; x.textAlign = al; x.letterSpacing = ls + 'px'; x.fillText(s, px, py); const m = x.measureText(s).width; x.restore(); return m;
}
// a line that rises into place and leaves by fading
function line(s, px, py, size, t, t0, t1, o = {}) { const i = out(span(t, t0, t0 + 0.45)), e = 1 - span(t, t1 - 0.22, t1); word(s, px, py + (1 - i) * 26, size, { ...o, a: ease(span(t, t0, t0 + 0.25)) * e * (o.a ?? 1) }); }

// ---- one animal, in every way the film shows it ----
const INK = { body: '#ff8d3f', f: '#ffd34f', h: '#ff7a9c', tail: '#7ad3ff', jaw: '#ff5f57', ear: '#8ce0b0', nose: '#40363a', rest: '#fff0d8' };
const inkOf = (g) => (/^body|^belly/.test(g) ? INK.body : /^f[LRn]|^arm/.test(g) ? INK.f : /^h[LRn]/.test(g) ? INK.h : /^tail/.test(g) ? INK.tail : /^jaw/.test(g) ? INK.jaw : /^ear/.test(g) ? INK.ear : /^nose/.test(g) ? INK.nose : INK.rest);
function solid(p) {
  let g;
  if (p.t === 0) g = new THREE.SphereGeometry(1, 28, 20).applyMatrix4(new M4().makeScale(...p.rad));
  else {
    const b = new V3(...p.b), L = b.length() || 1e-6, [r0, r1] = p.r, s = clamp((r0 - r1) / L, -1, 1), f = Math.asin(s), pts = [];
    if (L > Math.abs(r0 - r1)) { for (let i = 0; i <= 10; i++) { const a = lerp(-Math.PI / 2, f, i / 10); pts.push(new THREE.Vector2(Math.max(1e-5, r0 * Math.cos(a)), r0 * Math.sin(a))); } for (let i = 0; i <= 10; i++) { const a = lerp(f, Math.PI / 2, i / 10); pts.push(new THREE.Vector2(Math.max(1e-5, r1 * Math.cos(a)), L + r1 * Math.sin(a))); } g = new THREE.LatheGeometry(pts, 28); }
    else g = new THREE.SphereGeometry(Math.max(r0, r1), 24, 16).translate(0, r0 > r1 ? 0 : L, 0);
    g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new V3(0, 1, 0), b.clone().normalize()));
  }
  const mid = p.t === 0 ? new V3() : new V3(...p.b).multiplyScalar(0.5), inv = new THREE.Matrix3().set(...p.M).invert(); // out of the primitive's own space
  g.translate(-mid.x, -mid.y, -mid.z); g.applyMatrix4(new M4().setFromMatrix3(inv)); g.computeVertexNormals();
  return { g, at: mid.applyMatrix3(inv).add(new V3(...p.c)) };
}
const bin = (s, T) => new T(Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer);

class Subject {
  static async make(kind, { shells = 14, water = null, ink = false, line = '#ffffff', fill = '#0d5c63' } = {}) {
    const s = new Subject(), cr = await loadCreature(kind, '../library/animals/' + kind + '.txt', shells, water), S = BODY[kind];
    s.data = await (await fetch('data/' + kind + '.json')).json(); s.kind = kind; s.cr = cr; s.S = S; s.sea = S.fam === 'swim' || S.fam === 'octo';
    const a = (s.actor = new ({ swim: Swimmer, octo: Octo }[S.fam] || Actor)(cr)); a.phase = 0;
    if (a.home) { Object.assign(a.home, { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0 }); Object.assign(a.pose, a.home); } else a.place(0, 0, 0);
    s.root = cr.group; s.root.position.set(0, 0, 0); s.root.rotation.set(0, 0, 0);
    // the primitives
    s.shapes = new THREE.Group(); s.root.add(s.shapes);
    s.prims = s.data.prims.map((p) => {
      const { g, at } = solid(p), cut = p.op !== 0, m = new THREE.Mesh(g, cut ? new THREE.MeshBasicMaterial({ color: '#ffd34f', wireframe: true, transparent: true, opacity: 0.8 }) : new THREE.MeshStandardMaterial({ color: ink ? inkOf(s.data.groups[p.g]) : '#fff6e8', roughness: 0.62 }));
      m.position.copy(at); m.castShadow = m.receiveShadow = !cut; m.userData.cut = cut; s.shapes.add(m); return m;
    });
    // the bare skin, coloured from here, and its wires
    const g = new THREE.BufferGeometry(), A = cr.skin.geometry.attributes, n = A.position.count; s.n = n;
    for (const k of ['position', 'skinIndex', 'skinWeight']) g.setAttribute(k, A[k]);
    const nr = new Float32Array(n * 3); for (let i = 0; i < n; i++) nr.set([A.normal.getX(i), A.normal.getY(i), A.normal.getZ(i)], i * 3);
    g.setAttribute('normal', new THREE.BufferAttribute(nr, 3)); s.col = new Float32Array(n * 3).fill(0.85); g.setAttribute('color', new THREE.BufferAttribute(s.col, 3)); g.setIndex(cr.skin.geometry.index);
    const on = (m) => { m.frustumCulled = false; s.root.add(m); m.bind(cr.skeleton, new M4()); return m; };
    s.bare = on(new THREE.SkinnedMesh(g, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.7 }))); s.bare.castShadow = s.bare.receiveShadow = true;
    s.back = on(new THREE.SkinnedMesh(g, new THREE.MeshBasicMaterial({ color: fill, toneMapped: false, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 })));
    s.wire = on(new THREE.SkinnedMesh(g, new THREE.MeshBasicMaterial({ color: line, wireframe: true, toneMapped: false, transparent: true, opacity: 0.55 })));
    s.rest = cr.list.map((b) => b.position.clone()); s.k = 0;
    // what grows on it: eyes, lids, claws, whiskers, horns
    s.trim = []; for (const b of cr.list) for (const o of b.children) if (!o.isBone) s.trim.push(o);
    s.trim.forEach((o) => (o.userData.s = o.scale.clone()));
    s.show({ shapes: 1 }); s.root.updateMatrixWorld(true);
    const box = new THREE.Box3(); for (let i = 0; i < n; i += 3) box.expandByPoint(new V3().fromBufferAttribute(A.position, i)); s.box = new THREE.Box3(box.min.clone().multiplyScalar(S.scale), box.max.clone().multiplyScalar(S.scale));
    return s;
  }
  show(o) { this.shapes.visible = !!o.shapes; this.bare.visible = !!o.bare; this.back.visible = this.wire.visible = !!o.wire; this.back.visible = !!o.wire && !o.clear; this.cr.skin.visible = !!o.real; if (this.cr.fur) this.cr.fur.visible = !!o.real || !!o.fur; if (this.cr.mane) this.cr.mane.visible = !!o.real || !!o.fur; this.trim.forEach((t) => (t.visible = !!o.trim)); }
  // k: 0 is the shape it was sculpted in, 1 is alive
  step(dt, k = 1) {
    const n = Math.max(1, Math.round(dt * 60)); for (let i = 0; i < n; i++) this.actor.update(dt / n);
    if (k < 1) { const q = new THREE.Quaternion(); this.cr.list.forEach((b, i) => { b.quaternion.slerpQuaternions(q.identity(), b.quaternion.clone(), k); b.position.lerpVectors(this.rest[i], b.position.clone(), k); b.scale.setScalar(1).lerp(new V3(1, 1, 1), 1); }); const r = this.root; r.position.multiplyScalar(k); r.quaternion.slerpQuaternions(new THREE.Quaternion(), r.quaternion.clone(), k); }
    this.root.updateMatrixWorld(true);
  }
  paint(f) { const c = [0, 0, 0], P = this.bare.geometry.attributes.position; for (let i = 0; i < this.n; i++) { f(i, c, P.getX(i), P.getY(i), P.getZ(i)); this.col.set(c, i * 3); } this.bare.geometry.attributes.color.needsUpdate = true; }
  clip(planes, ...ms) { for (const m of ms) if (m) m.material.clippingPlanes = planes; }
}
const lin = (h) => { const c = new THREE.Color(h); return [c.r, c.g, c.b]; };
function studio(scene, { sun = 3.1, sky = 1.5, at = [2.4, 4, 3.2], size = 1.7, map = 1024, floor = true, shadow = 0.26 } = {}) {
  const l = new THREE.DirectionalLight('#fff3e0', sun); l.position.set(...at); l.castShadow = true; l.shadow.mapSize.set(map, map); Object.assign(l.shadow.camera, { left: -size, right: size, top: size, bottom: -size, near: 0.5, far: 12 }); l.shadow.normalBias = 0.02; scene.add(l, new THREE.HemisphereLight('#e8f4ff', '#8a8070', sky));
  if (floor) { const g = new THREE.Mesh(new THREE.PlaneGeometry(40, 40), new THREE.ShadowMaterial({ opacity: shadow })); g.rotation.x = -Math.PI / 2; g.receiveShadow = true; scene.add(g); scene.userData.floor = g; }
  return l;
}
const cams = (keys, t) => { let i = 0; while (i < keys.length - 2 && t > keys[i + 1][0]) i++; const a = keys[i], b = keys[i + 1], u = inout(span(t, a[0], b[0])); return a.slice(1).map((v, j) => lerp(v, b[j + 1], u)); };
function aim(cam, [yaw, pitch, dist, tx, ty, tz, shift = 0, fov = 26]) { const y = yaw * D, p = pitch * D; cam.fov = fov; cam.position.set(tx + Math.sin(y) * Math.cos(p) * dist, ty + Math.sin(p) * dist, tz + Math.cos(y) * Math.cos(p) * dist); cam.lookAt(tx, ty, tz); if (shift) cam.setViewOffset(W, H, -shift * W, 0, W, H); else cam.clearViewOffset(); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
const v = new V3(), at2 = (cam, p) => { v.copy(p).project(cam); return [(v.x + 1) / 2 * W, (1 - v.y) / 2 * H, v.z]; };
const paper = (c) => { x.fillStyle = c; x.fillRect(0, 0, W, H); };

const SCENES = {};

// ==================== the tiger, from nothing to alive (film time 4 to 32) ====================
const TEAL = '#0b5f66', SUN = '#ffd34f';
SCENES.tiger = async () => {
  const s = await Subject.make('tiger', { shells: 20, ink: true, fill: TEAL }), sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(26, W / H, 0.05, 60); studio(sc); sc.add(s.root);
  const F = facts.tiger, cr = s.cr, A = cr.skin.geometry.attributes, look = cr.look, full = cr.info.fur;
  const layers = cr.fur.geometry.instanceCount;
  // one mesh for each step of the blend
  const pal = s.data.groups.map((g) => lin(inkOf(g))), clay = lin('#f3e9d8'), blend = new THREE.Mesh(new THREE.BufferGeometry(), new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.62 })); blend.castShadow = blend.receiveShadow = true; s.root.add(blend); blend.visible = false;
  const steps = s.data.blend.map((b, k) => { const g = new THREE.BufferGeometry(), id = bin(b.g, Uint8Array), c = new Float32Array(id.length * 3); g.setAttribute('position', new THREE.BufferAttribute(bin(b.v, Float32Array), 3)); g.setAttribute('normal', new THREE.BufferAttribute(bin(b.n, Float32Array), 3)); g.setIndex(new THREE.BufferAttribute(bin(b.t, Uint32Array), 1)); const m = ease(span(k, 14, 35)); for (let i = 0; i < id.length; i++) for (let j = 0; j < 3; j++) c[i * 3 + j] = lerp(pal[id[i]][j], clay[j], m); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g; }); s.data.blend = null;
  // colours of the bones, for the skin weights
  const hue = cr.list.map((b, i) => { const c = new THREE.Color().setHSL((i * 0.381) % 1, 0.72, 0.60); return [c.r, c.g, c.b]; }), wt = new Float32Array(s.n * 3); for (let i = 0; i < s.n; i++) for (let k = 0; k < 4; k++) { const w = A.skinWeight.getComponent(i, k), h = hue[A.skinIndex.getComponent(i, k)]; for (let j = 0; j < 3; j++) wt[i * 3 + j] += h[j] * w; }
  const second = lin(look.second), smooth = (a, b, q) => ease((q - a) / (b - a));
  const LW = 104, code = (t, t0, t1, L) => L.forEach((q, i) => { const a = t0 + i * (L.gap ?? 0.26), n = Math.floor(span(t, a, a + 0.24) * q.length), e = 1 - span(t, t1 - 0.22, t1); if (n) word(q.slice(0, n), LW, 124 + i * 44, 24, { f: 'Mart', w: 400, a: 0.94 * e, c: i ? '#fff' : '#9fd6d2', ls: -0.8 }); });
  const stage = (t, t0, t1, big, small, small2) => { line(big, LW - 6, 880, 168, t, t0, t1, { w: 800, ls: -4 }); line(small, LW, 944, 38, t, t0 + 0.12, t1, { w: 500 }); if (small2) line(small2, LW, 992, 38, t, t0 + 0.2, t1, { w: 500 }); };
  const L1 = ['# sculpt/cats.py', 'A = Beast("tiger")', 'b("chest", (0, .71, .21), (.170, .215, .24))', 'b("spine", (0, .735, -.08), (.155, .165, .30))', 'b("belly", (0, .685, -.19), (.142, .145, .24))', 'b("pelvis", (0, .765, -.46), (.145, .150, .21))', 'front(A, shoulder, elbow, wrist, foot)', 'hind(A, hip, knee, hock, foot)', 'tail(A, T, R)', 'B = HeadB(A, (0, 1.055, .695))']; L1.gap = 0.3;
  const L2 = ['// sculpt/field.c', 'g[j] = smin(g[j], d, P[i].k);'], L4 = ['# sculpt/kit.py', 'A.bone("chest", "spine", (0, *ch))', 'w = np.exp(-(D - D.min(1)) / sig)'], L5 = ['# sculpt/cats.py', 'A.base("#bf6d28")', 'st = np.sin(z * 2 * np.pi / 0.120 + w2 * 2.2)'], L6 = ['// library/js/creature.js', 'cut = strand - mix(.06, .90, vShell);', 'if (a < .32) discard;'], L7 = ['// library/js/creature.js', 'fib = hh(a * 11.) * .5 + hh(a * 27. + 3.) * .3;'];
  //            t     yaw pitch dist  tx   ty    tz   shift fov
  const K = [[4, 62, 9, 5.6, 0, 0.60, -0.08, 0.235], [8, 48, 8, 5.4, 0, 0.60, -0.08, 0.235], [11, 40, 7, 5.3, 0, 0.60, -0.08, 0.235], [13, 58, 6, 5.3, 0, 0.60, -0.08, 0.235], [16, 74, 6, 5.3, 0, 0.60, -0.08, 0.235], [19, 58, 8, 5.2, 0, 0.60, -0.04, 0.225], [20.3, 46, 9, 2.25, 0.05, 0.84, 0.42, 0.20], [22.0, 38, 7, 2.0, 0.04, 0.88, 0.46, 0.20], [22.9, 16, 3, 1.55, 0.0, 1.08, 0.75, 0.17], [25.49, 6, 2, 1.42, 0.0, 1.08, 0.75, 0.17], [25.5, 36, 9, 6.6, 0, 0.62, -0.2, 0.02], [28, 27, 6, 5.5, 0, 0.60, 0.0, 0.10], [29.6, 24, 5, 5.1, 0, 0.66, 0.0, 0.12], [32, 20, 4, 4.5, 0, 0.72, 0.05, 0.10]];
  // the place it lives in, and the roar
  let world = null; const sc2 = new THREE.Scene(); world = await makeWorld('tiger', R); sc2.add(world.group); sc2.environment = world.env; sc2.environmentIntensity = 0.55;
  const ac = new OfflineAudioContext(1, 32000, 32000), snd = await ac.decodeAudioData(await (await fetch('../library/snd/tiger1.mp3')).arrayBuffer()), wave = snd.getChannelData(0), ROAR = 30.0;
  const lev = (t) => { const i = Math.floor((t - ROAR) * snd.sampleRate), n = 900; let q = 0; if (i < 0 || i > wave.length - n) return 0; for (let k = 0; k < n; k++) q += wave[i + k] ** 2; return clamp(Math.sqrt(q / n) * 3.2); };
  let last = 4, started = 0; s.actor.idleAt = 1e9; s.actor.gaze.set(3, 1, 5);
  const P0 = s.prims.length, bones = cr.list, off = document.createElement('canvas'); off.width = W; off.height = H;
  const trimAt = (i) => 19.5 + (i / s.trim.length) * 0.9;
  return (t) => {
    const dt = t - last; last = t; aim(cam, cams(K, t)); paper(TEAL);
    // ---- the animal ----
    blend.visible = false;
    if (t < 8.0) { s.show({ shapes: 1 }); s.prims.forEach((m, i) => { const k = pop(span(t, 4.35 + (i / P0) * 2.75, 4.35 + (i / P0) * 2.75 + 0.36)); m.visible = k > 0; m.scale.setScalar(Math.max(1e-3, k)); }); }
    else if (t < 11) { s.show({}); s.shapes.visible = false; const k = Math.round(inout(span(t, 8.15, 10.4)) * 35); blend.geometry = steps[k]; blend.visible = true; blend.material.clippingPlanes = []; }
    else if (t < 13.2) { const z = lerp(-1.35, 1.15, inout(span(t, 11.05, 12.75))); s.show({ wire: 1 }); blend.visible = z < 1.1; blend.geometry = steps[35]; const a = new THREE.Plane(new V3(0, 0, 1), -z), b = new THREE.Plane(new V3(0, 0, -1), z); blend.material.clippingPlanes = [a]; s.clip([b], s.wire, s.back); s.cut = z; }
    else if (t < 19.2) {
      s.clip([], s.wire, s.back); const live = ease(span(t, 13.6, 14.6)); if (!started) { started = 1; } if (t > 14.2 && started === 1) { started = 2; s.actor.act('lookback', 1); } s.actor.gaze.set(2.2 + Math.sin(t * 1.4) * 2.5, 1.0, 4); s.step(dt, live);
      const show = span(t, 13.2, 13.9), pz = lerp(-1.4, 1.2, inout(span(t, 16.15, 17.2))), st = inout(span(t, 17.2, 18.4));
      s.show(t < 16.1 ? { wire: 1, bare: 1, clear: 1 } : { bare: 1, wire: 1, clear: 1 }); s.wire.material.opacity = 0.55 * (1 - span(t, 13.2, 13.9) * 0.75) * (1 - span(t, 16.1, 17.2)); s.wire.visible = s.wire.material.opacity > 0.01;
      const teal = lin(TEAL);
      s.paint((i, c, X, Y, Z) => { const ao = 0.5 + 0.5 * A.aAO.getX(i), base = ease((pz - Z) / 0.10), al = A.aCol.getW(i), e = look.edge, k = al > 0.02 ? smooth(0.5 - e, 0.5 + e, al * lerp(0.35, 1, st)) * smooth(0, 0.25, st) : 0; for (let j = 0; j < 3; j++) { const w = lerp(teal[j] * 1.1, wt[i * 3 + j] * 0.95, show), p = lerp(A.aCol.getComponent(i, j) ** 2.2, second[j], k) * ao * 1.25; c[j] = lerp(w, p, base); } });
      s.scan = t > 16.1 && t < 17.25 ? pz : null;
    } else if (t < 28 || true) {
      s.show(t < 21 ? { bare: 1, fur: 1, trim: 1 } : { real: 1, trim: 1 }); const g = inout(span(t, 19.9, 21.3)); if (cr.fur) cr.fur.visible = t > 19.9; cr.shared.fur.value = full * g * (1 + 0.55 * Math.sin(Math.PI * span(t, 20.3, 21.9)) * (1 - span(t, 20.3, 21.9)));
      s.trim.forEach((o, i) => { const k = t > 21.5 ? 1 : Math.max(1e-3, pop(span(t, trimAt(i), trimAt(i) + 0.3))); o.scale.copy(o.userData.s).multiplyScalar(k); });
      if (t < 25.49) { s.actor.gaze.set(0.4, 1.05, 6); s.actor.blinkAt = t > 24.55 && !s.b1 ? ((s.b1 = 1), 0) : Math.max(s.actor.blinkAt, 0.5); }
      else { if (!s.w1) { s.w1 = 1; s.actor.walkIn(); const pth = s.actor.path; s.path = Array.from({ length: 40 }, (_, i) => { const p = pth.at(i / 39); return new V3(p.x, 0, p.z); }); } s.actor.gaze.lerp(t < 29.4 ? cam.position : new V3(1.2, 1.2, 5), 0.06); }
      if (t > ROAR - 0.35 && !s.r1) { s.r1 = 1; s.actor.act('roar', 1, 0.75); } s.actor.talking = t > ROAR - 0.1 && t < ROAR + snd.duration ? 1 : 0; s.actor.level = lev(t);
      s.step(dt, 1);
      if (t < 25.49) for (const e of cr.eyes) { const u = e.m.uniforms, k = inout(span(t, 22.85, 23.7)); u.size.value = Math.max(0.02, (look.irisSize || 0.86) * k); const pu = 0.9 - 0.75 * ease(span(t, 23.6, 24.0)) + 0.45 * ease(span(t, 24.1, 24.6)); u.open.value = pu; }
    }
    // ---- draw it, first on flat colour, then in its place ----
    const wide = inout(span(t, 28.0, 28.9)); sc2.visible = true;
    if (wide < 1) { if (s.root.parent !== sc) sc.add(s.root); sc.userData.floor.visible = true; R.setClearColor(TEAL, 1); R.render(sc, cam); x.drawImage(gl, 0, 0); }
    if (wide > 0) { sc2.add(s.root); cr.shared.rim.value.set(world.place.rim).multiplyScalar(0.42); world.update(t); const d = cam.position.length(), q = Math.max(1, (9 + d) / 14) * 1.6; world.back.scale.setScalar(q); world.back.position.y = 1.17 * q - 0.5; world.back.position.x = -0.6; world.shade.position.set(s.root.position.x, world.shade.position.y, s.root.position.z); world.steps.forEach((m) => (m.visible = false)); R.render(sc2, cam); if (wide < 1) { const [cx, cy] = at2(cam, new V3(0, 0.5, 0)); x.save(); x.beginPath(); x.arc(cx, cy, wide * 1500, 0, 7); x.clip(); x.drawImage(gl, 0, 0); x.restore(); x.lineWidth = 10; x.strokeStyle = SUN; x.beginPath(); x.arc(cx, cy, wide * 1500, 0, 7); x.stroke(); } else x.drawImage(gl, 0, 0); }
    // ---- the drawing on top ----
    const zline = s.cut != null && t > 11.05 && t < 12.8 ? s.cut : t > 16.1 && t < 17.25 ? s.scan : null;
    if (zline != null) { const q = [[-0.42, 0], [0.42, 0], [0.42, 1.36], [-0.42, 1.36]].map(([a, b]) => at2(cam, new V3(a, b, zline))); x.beginPath(); q.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); x.closePath(); x.fillStyle = 'rgba(255,211,79,.10)'; x.fill(); x.lineWidth = 4; x.strokeStyle = SUN; x.stroke(); }
    const ba = span(t, 13.2, 13.7) * (1 - span(t, 16.0, 16.4));
    if (ba > 0) { x.save(); x.globalAlpha = ba; x.lineCap = 'round'; const pt = bones.map((b) => at2(cam, b.getWorldPosition(new V3()))); bones.forEach((b, i) => { const p = bones.indexOf(b.parent), g = ease(span(t, 13.25 + i * 0.014, 13.6 + i * 0.014)); if (p < 0 || !g) return; x.lineWidth = 7; x.strokeStyle = '#fff'; x.beginPath(); x.moveTo(pt[p][0], pt[p][1]); x.lineTo(lerp(pt[p][0], pt[i][0], g), lerp(pt[p][1], pt[i][1], g)); x.stroke(); }); pt.forEach((p, i) => { x.fillStyle = TEAL; x.strokeStyle = SUN; x.lineWidth = 5; x.beginPath(); x.arc(p[0], p[1], 9 * pop(span(t, 13.3 + i * 0.014, 13.6 + i * 0.014)), 0, 7); x.fill(); x.stroke(); }); x.restore(); }
    const mv = ease(span(t, 25.5, 25.8)) * (1 - ease(span(t, 28.0, 28.4)));
    if (mv > 0 && s.path) { x.save(); x.globalAlpha = mv; const P = s.path.map((p) => at2(cam, p)); x.lineWidth = 4; x.strokeStyle = 'rgba(255,255,255,.55)'; x.setLineDash([14, 14]); x.beginPath(); P.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); x.stroke(); x.setLineDash([]);
      for (const l of s.actor.legs) { const down = l.u < 0, c = down ? l.p : l.to, pts = Array.from({ length: 25 }, (_, i) => at2(cam, new V3(c.x + Math.sin(i / 24 * 6.2832) * 0.11, 0.004, c.z + Math.cos(i / 24 * 6.2832) * 0.11))); x.beginPath(); pts.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); x.lineWidth = down ? 6 : 3; x.strokeStyle = SUN; x.fillStyle = 'rgba(255,211,79,.28)'; if (down) x.fill(); x.stroke(); } x.restore(); }
    // ---- words ----
    if (t > 28.4) { const g = x.createLinearGradient(0, H, 0, H * 0.55); g.addColorStop(0, `rgba(4,26,20,${0.72 * span(t, 28.4, 29)})`); g.addColorStop(1, 'rgba(4,26,20,0)'); x.fillStyle = g; x.fillRect(0, H * 0.5, W, H * 0.5); }
    const n = s.prims.filter((m) => m.visible).length;
    code(t, 4.3, 8, L1); stage(t, 4.2, 8, 'Shapes', t < 8 ? `${n} ellipsoids and rounded cones,` : '', 'typed in as numbers.');
    code(t, 8.1, 11, L2); if (t > 8.2 && t < 11) word('k = ' + (0.09 * inout(span(t, 8.15, 10.4))).toFixed(3), LW, 124 + 2 * 44, 24, { f: 'Mart', w: 400, ls: -0.8, c: SUN, a: 1 - span(t, 10.78, 11) });
    stage(t, 8.1, 11, 'Blend', 'A distance field melts them', 'into one body.');
    stage(t, 11.05, 13.2, 'Mesh', `${num(F.raw)} triangles,`, `cut down to ${num(F.tris)}.`);
    code(t, 13.3, 16.1, L4); stage(t, 13.25, 16.1, 'Bones', `${F.bones} of them. Skin follows`, 'the shape it grew from.');
    code(t, 16.2, 19.2, L5); stage(t, 16.15, 19.2, 'Paint', 'The stripes are a sine wave', 'with noise in it.');
    code(t, 19.5, 22.4, L6); stage(t, 19.3, 22.4, 'Fur', `${layers} copies of the skin, one above`, 'the other. A shader cuts the hairs.');
    code(t, 22.7, 25.3, L7); stage(t, 22.55, 25.3, 'Eyes', 'No picture of an eye anywhere.', 'The iris is maths too.');
    stage(t, 25.5, 28.3, 'Movement', 'No keyframes. Each foot picks', 'its own spot and stays there.');
    stage(t, 28.6, 32.2, 'Place', t < 30 ? 'The jungle is painted in NumPy.' : 'The jungle is painted in NumPy.', t > ROAR - 0.05 ? '' : '');
    if (t > ROAR - 0.1) { line('So is the roar.', LW, 992, 38, t, ROAR - 0.05, 32.2, { w: 500 }); const n2 = 150, w0 = 980, a = span(t, ROAR, ROAR + 0.15) * (1 - span(t, 31.8, 32)); x.save(); x.globalAlpha = a; x.fillStyle = SUN; for (let i = 0; i < n2; i++) { const u = i / n2 * snd.duration; if (u > t - ROAR) break; let q = 0; const j = Math.floor(u * snd.sampleRate); for (let k = 0; k < 300; k++) q = Math.max(q, Math.abs(wave[j + k] || 0)); const h = 6 + q * 120; x.fillRect(w0 + i * 5.6, 960 - h / 2, 3.4, h); } x.restore(); }
  };
};

// ==================== the opening (0 to 4) ====================
SCENES.hook = async () => {
  const s = await Subject.make('tiger', { shells: 18 }), sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, W / H, 0.05, 60), world = await makeWorld('tiger', R), a = s.actor;
  sc.add(world.group, s.root); sc.environment = world.env; sc.environmentIntensity = 0.55; s.cr.shared.rim.value.set(world.place.rim).multiplyScalar(0.42); world.steps.forEach((m) => (m.visible = false)); s.show({ real: 1, trim: 1 }); a.idleAt = 1e9; a.gaze.set(0.4, 1.05, 6); a.blinkAt = 1.4; for (let i = 0; i < 90; i++) a.update(1 / 60);
  a.blinkAt = 1.25; let last = 0;
  return (t) => {
    const dt = Math.max(1e-4, t - last); last = t; if (t > 2.3 && !s.e) { s.e = 1; a.twitch('L'); a.act('tilt', 1); } if (t > 1.7) a.blinkAt = 5; a.update(dt); s.root.updateMatrixWorld(true);
    const u = span(t, 0, 4.2); aim(cam, [lerp(24, 13, u), lerp(4, 2, u), lerp(1.95, 1.55, ease(u)), 0, 1.03, 0.72, 0.20, 24]); const q = 1.5; world.back.scale.setScalar(q); world.back.position.set(0, 1.17 * q - 0.5, -9); world.shade.position.x = world.shade.position.z = 0; world.update(t + 20); R.setClearColor('#000', 1); R.render(sc, cam); x.drawImage(gl, 0, 0);
    const g = x.createLinearGradient(0, 0, W * 0.62, 0); g.addColorStop(0, 'rgba(3,22,17,.82)'); g.addColorStop(1, 'rgba(3,22,17,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
    line('Nobody modelled,', 104, 440, 112, t, 0.15, 9, { w: 750, ls: -3 }); line('scanned or drew', 104, 556, 112, t, 0.3, 9, { w: 750, ls: -3 }); line('this tiger.', 104, 672, 112, t, 0.45, 9, { w: 750, ls: -3 }); line('It was typed.', 104, 830, 112, t, 2.0, 9, { w: 800, ls: -3, c: SUN });
    const k = inout(span(t, 3.5, 4.0)); if (k > 0) { x.fillStyle = TEAL; x.beginPath(); x.arc(1290, 560, k * 1500, 0, 7); x.fill(); x.lineWidth = 10; x.strokeStyle = SUN; if (k < 1) x.stroke(); }
  };
};

// ==================== every animal, built side by side (32 to 50) ====================
const PAGES = {
  farm: [['cow', '#2f7a3d'], ['horse', '#e9b23a'], ['sheep', '#2a5fa8'], ['pig', '#17665f'], ['rabbit', '#b8433a'], ['dog', '#3d4f9e'], ['cat', '#7a3b69']],
  wild: [['elephant', '#c9542f'], ['lion', '#1f6f78'], ['tiger', '#24543a'], ['giraffe', '#3b6fb5'], ['zebra', '#e0a02c'], ['panda', '#b23a48'], ['fox', '#2b4a6f']],
  rare: [['redpanda', '#1d6b57'], ['snowleopard', '#38558f'], ['pangolin', '#d08a2a'], ['okapi', '#8b3a4e'], ['rhino', '#c65a35'], ['gharial', '#1f5d7a'], ['shoebill', '#a8486b'], ['axolotl', '#23435f']],
  sea: [['dolphin', '#e08a2e'], ['orca', '#d1495b'], ['humpback', '#c9a02c'], ['whaleshark', '#b5523b'], ['turtle', '#1b4f8a'], ['octopus', '#0f6e6a'], ['manta', '#d97a4a'], ['clownfish', '#1a4c86'], ['penguin', '#2f8f83']],
};
const TALL = { redpanda: 1.5, elephant: 1.22, pangolin: 1.3, shoebill: 1.08, penguin: 1.12, rabbit: 1.06 }, PITCH = { manta: 38, turtle: 30, gharial: 24, axolotl: 20, octopus: 16, whaleshark: 14, humpback: 12 };
const TITLE = { farm: 'Home and farm', wild: 'Wild', rare: 'Rare', sea: 'Sea and ice' }, LEN = 4.5;
const grid = (page) => async () => {
  const L = PAGES[page], rows = L.length === 9 ? [3, 3, 3] : L.length === 8 ? [4, 4] : [4, 3], cells = [], hh = H / rows.length; let k = 0;
  rows.forEach((n, r) => { for (let i = 0; i < n; i++, k++) cells.push({ kind: L[k][0], c: L[k][1], x: Math.round(i * W / n), y: r * hh, w: Math.round((i + 1) * W / n) - Math.round(i * W / n), h: hh, i: k }); });
  for (const c of cells) {
    c.s = await Subject.make(c.kind, { shells: 8, fill: c.c }); c.sc = new THREE.Scene(); studio(c.sc, { map: 512, floor: !c.s.sea, sky: 1.7 }); c.sc.add(c.s.root); c.cam = new THREE.PerspectiveCamera(24, c.w / c.h, 0.05, 60);
    c.mid = c.s.box.getCenter(new V3()); c.pitch = PITCH[c.kind] ?? 7; if (TALL[c.kind]) c.mid.y += (TALL[c.kind] - 1) * 0.5 * c.s.box.max.y; const z = c.s.box.getSize(new V3()); c.yaw = c.s.S.fam === 'bird' ? 34 : c.s.sea ? 58 : 48; const y = c.yaw * D, wide = z.z * Math.sin(y) + z.x * Math.cos(y), tall = z.y + 0.25 * (z.z * Math.cos(y) + z.x * Math.sin(y)) * 0.35; c.dist = Math.max(wide / 0.92 / (c.w / c.h), tall * (TALL[c.kind] || 1) / 0.74) / 2 / Math.tan(12 * D) + z.z * 0.2;
    c.a = -c.s.box.max.z * 1.05 - 0.1; c.b = c.s.box.max.z * 1.1 + 0.15; c.lo = c.s.box.min.z - 0.1; c.s.actor.idleAt = 1e9; if (c.s.sea) c.s.actor.gaze.set(1.2, 0, 9); else c.s.actor.gaze.set(Math.sin(y) * 4, 0.6, Math.cos(y) * 4); c.t0 = 0.05 + c.i * 0.045;
  }
  let last = 0; const T0 = { farm: 32, wild: 36.5, rare: 41, sea: 45.5 }[page];
  return (tt) => {
    const t = tt - T0, dt = Math.max(1e-4, t - last); last = t; paper('#000');
    for (const c of cells) {
      const s = c.s, u = t - c.t0, n = s.prims.length; R.setScissorTest(true); const yy = H - c.y - c.h; R.setViewport(c.x, yy, c.w, c.h); R.setScissor(c.x, yy, c.w, c.h);
      const p1 = lerp(c.b, c.lo, inout(span(u, 1.05, 1.85))), p2 = lerp(c.b, c.lo, inout(span(u, 1.85, 2.65))), ahead = (z) => new THREE.Plane(new V3(0, 0, 1), -z), behind = (z) => new THREE.Plane(new V3(0, 0, -1), z);
      const wire = u > 1.05 && u < 2.65, real = u > 1.85; s.show({ shapes: u < 1.85, wire, real, trim: real }); s.bare.visible = false;
      if (u < 1.85) s.prims.forEach((m, i) => { const k = pop(span(u, (i / n) * 0.62, (i / n) * 0.62 + 0.3)); m.visible = k > 0 && !(m.userData.cut && u > 1.05); m.scale.setScalar(Math.max(1e-3, k)); m.material.clippingPlanes = u > 1.05 ? [behind(p1)] : []; });
      s.clip([ahead(p1), behind(p2)], s.wire, s.back); const R2 = real && u < 2.7 ? [ahead(p2)] : []; s.clip(R2, s.cr.skin, s.cr.fur, s.cr.mane);
      if (real) { s.trim.forEach((o) => { const z = o.getWorldPosition(v).z; o.visible = z > p2 || u > 2.65; }); if (u > 2.3 && !c.go) { c.go = 1; } if (u > 2.62 && !c.tr) { c.tr = 1; if (GREET[c.kind] !== 0) s.actor.act(GREET[c.kind] || s.S.trick, 1); } s.step(dt, ease(span(u, 2.35, 2.9))); }
      const turn = lerp(12, -8, out(span(u, 0, 4.4))); aim2(c.cam, c.yaw + turn, c.pitch, c.dist, c.mid, c.w / c.h); R.setClearColor(new THREE.Color(c.c), 1); R.toneMapping = THREE.ACESFilmicToneMapping; R.render(c.sc, c.cam);
    }
    R.setScissorTest(false); R.setViewport(0, 0, W, H); x.drawImage(gl, 0, 0);
    for (const c of cells) {
      const f = facts[c.kind], u = t - c.t0, a = ease(span(u, 0.05, 0.3)), nm = ANIMALS[c.kind].name, big = c.w < 400 ? 40 : 46; x.save(); x.beginPath(); x.rect(c.x, c.y, c.w, c.h); x.clip();
      // the two sweeps
      for (const [a0, b0] of [[1.05, 1.85], [1.85, 2.65]]) if (u > a0 && u < b0) { const z = lerp(c.b, c.lo, inout(span(u, a0, b0))), S = c.s.box, q = [[S.min.x, S.min.y], [S.max.x, S.min.y], [S.max.x, S.max.y], [S.min.x, S.max.y]].map(([p, r]) => { v.set(p * 1.15, r * 1.03, z).project(c.cam); return [c.x + (v.x + 1) / 2 * c.w, c.y + (1 - v.y) / 2 * c.h]; }); x.beginPath(); q.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); x.closePath(); x.lineWidth = 3; x.strokeStyle = '#fff'; x.stroke(); }
      word(nm, c.x + 28, c.y + 58, big, { a, w: 750, ls: -0.6 }); const cnt = u < 1.05 ? `${Math.round(f.shapes * span(u, 0, 0.8))} shapes` : u < 1.85 ? `${num(f.tris)} triangles` : u < 2.65 ? `${f.bones} bones` : ''; word(cnt, c.x + 28, c.y + c.h - 28, 28, { a: a * 0.95, w: 500 }); x.restore();
    }
  };
};
const aim2 = (cam, yaw, pitch, dist, m, asp) => { const y = yaw * D, p = pitch * D; cam.aspect = asp; cam.position.set(m.x + Math.sin(y) * Math.cos(p) * dist, m.y + Math.sin(p) * dist, m.z + Math.cos(y) * Math.cos(p) * dist); cam.lookAt(m.x, m.y - 0.0, m.z); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); };
const GREET = { cow: 'moo', dog: 'jump', cat: 'arch', elephant: 'trumpet', horse: 'nod', sheep: 'nod', pig: 'wiggle', rabbit: 'groom2', lion: 'roar', tiger: 'lookback', giraffe: 'longtongue', zebra: 'nod', panda: 'tilt', fox: 'tilt', redpanda: 'standup', snowleopard: 'tilt', pangolin: 'standup', okapi: 'longtongue', rhino: 'nod', shoebill: 'wings', penguin: 'wings', axolotl: 'gillflick', gharial: 'glance', dolphin: 'yes', orca: 'yes', humpback: 0, whaleshark: 0, turtle: 0, manta: 0, clownfish: 0, octopus: 'armwave' };
for (const p in PAGES) SCENES['grid_' + p] = grid(p);

// ==================== all of them together (50 to 55) ====================
SCENES.herd = async () => {
  const BG = '#f0b429', sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(20, W / H, 0.1, 90), sun = studio(sc, { size: 7.5, map: 2048, at: [4, 7, 6], shadow: 0.22, sky: 1.7 }); sun.shadow.camera.far = 30; sun.shadow.normalBias = 0.04;
  //        kind        x      y     z    yaw
  const L = [['giraffe', -6.6, 0, -4.2, 30], ['elephant', -4.0, 0, -4.4, 28], ['rhino', -1.35, 0, -4.4, 18], ['okapi', 1.2, 0, -4.3, -14], ['horse', 3.75, 0, -4.4, -26], ['zebra', 6.4, 0, -4.2, -32],
    ['cow', -5.1, 0, -2.2, 34], ['tiger', -2.75, 0, -2.3, 26], ['lion', -0.2, 0, -2.4, 10], ['panda', 2.35, 0, -2.3, -16], ['snowleopard', 4.75, 0, -2.2, -28],
    ['sheep', -5.4, 0, -0.1, 34], ['shoebill', -3.85, 0, -0.3, 18], ['redpanda', -1.55, 0, -0.3, 16], ['fox', 0.95, 0, -0.3, -4], ['penguin', 3.3, 0, -0.4, -20], ['pig', 5.1, 0, -0.1, -34],
    ['dog', -2.85, 0, 1.2, 26], ['cat', -0.45, 0, 1.2, 8], ['rabbit', 2.0, 0, 1.2, -16], ['pangolin', 4.0, 0, 1.4, -38],
    ['gharial', -3.7, 0, 2.6, 60], ['axolotl', -0.9, 0, 2.6, 30], ['octopus', 1.6, 0, 2.6, -8],
    ['humpback', -5.0, 2.25, -4.2, 58], ['orca', -1.8, 2.35, -4.0, 58], ['whaleshark', 1.6, 2.35, -4.1, 58], ['manta', 5.0, 2.25, -3.8, -50], ['dolphin', -3.1, 1.62, -3.4, 60], ['turtle', 2.9, 1.66, -3.4, -56], ['clownfish', -0.1, 1.68, -3.4, 58]];
  const S = []; for (const [k, X, Y, Z, yaw] of L) { const s = await Subject.make(k, { shells: 6 }); s.root.remove(s.shapes, s.bare, s.back, s.wire); s.show({ real: 1, trim: 1 }); const a = s.actor; a.idleAt = 0.4 + Math.random() * 3; if (a.home) { Object.assign(a.home, { x: X, y: Y, z: Z, yaw: yaw * D }); Object.assign(a.pose, a.home); } else a.place(X, Z, yaw * D); s.g = a.home ? new V3(X + Math.sin(yaw * D) * 9 + 1.5, Y, Z + Math.cos(yaw * D) * 9) : new V3(0, 1.2, 14); a.gaze.copy(s.g); a.t = Math.random() * 40; sc.add(s.root); s.t0 = 0; for (let i = 0; i < 40; i++) a.update(1 / 60); S.push(s); }
  let last = 50;
  return (t) => { const dt = t - last; last = t; for (const s of S) { s.actor.gaze.copy(s.g); s.actor.update(Math.max(1e-4, dt)); } const u = span(t, 50, 55); aim(cam, [lerp(-6, 5, inout(u)), lerp(14, 12.5, u), lerp(20.2, 18.8, out(u)), 0, 1.22, -0.6, 0, 22]); R.setClearColor(BG, 1); R.render(sc, cam); x.drawImage(gl, 0, 0);
    line('31 animals', 96, 176, 140, t, 50.2, 55.3, { w: 800, c: '#2b1a05', ls: -4 }); line('2,365 shapes', 1824, 176, 140, t, 51.2, 55.3, { w: 800, c: '#2b1a05', ls: -4, al: 'right' }); };
};

// ==================== the end card (77.5 to 84.5) ====================
SCENES.end = async () => {
  const BG = '#0b5f66', s = await Subject.make('redpanda', { shells: 20, fill: BG }), sc = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, W / H, 0.05, 60); studio(sc); sc.add(s.root); s.show({ real: 1, trim: 1 }); const a = s.actor; a.idleAt = 1e9; a.place(0, 0, 0); a.gaze.set(-1, 1, 6); for (let i = 0; i < 60; i++) a.update(1 / 60);
  let last = 77.5; const at = (t, k, n) => { if (t > k && !s[n]) { s[n] = 1; return true; } };
  return (t) => { const dt = Math.max(1e-4, t - last); last = t; if (at(t, 78.3, 'a')) a.act('standup', 1); if (at(t, 82.2, 'b')) a.act('tilt', 1); a.gaze.set(-1.2, 1, 6); a.update(dt); s.root.updateMatrixWorld(true); aim(cam, [24, 5, 6.7 - 0.35 * span(t, 77.5, 84.5), 0, 0.90, 0, 0.27, 24]); R.setClearColor(BG, 1); R.render(sc, cam); x.drawImage(gl, 0, 0);
    const X = 104; line('Take them.', X - 8, 330, 210, t, 77.7, 99, { w: 800, ls: -7 });
    line('MIT licensed. Use them for anything.', X, 424, 52, t, 78.2, 99, { w: 600 });
    ['31 animals, as Python source and as GLB files', '72 sounds and 25 backgrounds, also made in code', 'A skill, so Claude can use them or make new ones'].forEach((q, i) => line(q, X, 560 + i * 62, 40, t, 79.0 + i * 0.25, 99, { w: 500, c: '#d6efec' }));
    const p = out(span(t, 80.0, 80.5)); if (p > 0) { x.save(); x.globalAlpha = p; x.fillStyle = SUN; x.beginPath(); x.roundRect(X, 800 + (1 - p) * 30, 1120, 116, 20); x.fill(); word('github.com/vn-envy/animals-from-code', X + 40, 872 + (1 - p) * 30, 40, { f: 'Mart', w: 400, c: '#12363a', ls: -1.6 }); x.restore(); } };
};

let now = null;
window.open_ = async (name) => { seed = 11; now = await SCENES[name](); return Object.keys(SCENES); };
window.draw = (t, q = 0.92) => { now(t); return q ? cv.toDataURL('image/jpeg', q).slice(23) : null; };
window.ready = true;
