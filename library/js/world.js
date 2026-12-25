// The places the animals live. Backdrops and grounds are painted pictures (places/*.jpg); everything near the animal is real geometry.
import * as THREE from 'three';
import { WATER_DECL } from './creature.js';

const TAU = Math.PI * 2,
  V3 = THREE.Vector3,
  rnd = (a, b) => a + Math.random() * (b - a);
let seed = 5;
const r01 = () => (seed = (seed * 16807) % 2147483647) / 2147483647,
  R = (a, b) => a + r01() * (b - a),
  pick = (L) => L[Math.floor(r01() * L.length)];
const canvas = (w, h) => {
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    return c;
  },
  C = (c) => new THREE.Color(c);
const tex = (c, srgb = true) => {
  const t = new THREE.CanvasTexture(c);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 4;
  return t;
};

const day = { sun: ['#fff0d2', 3.1, [2.6, 4.2, 3.2]], hemi: ['#cfe8ff', '#7d9150', 1.45], rim: '#ffffff' };
const sea = (deep, fog, caus, o) => ({
  water: { deep, fog, caus },
  sun: ['#eaffff', 3.0, [0.9, 5, 2.2]],
  hemi: ['#a9ecff', '#3f7f8c', 1.75],
  rim: '#bff3ff',
  ...o,
});
export const PLACES = {
  farm: { ...day, g: 'grass', ink: '#173a1c', accent: '#3f8f2e', sky: '#6fb2e0' },
  meadow: { ...day, g: 'grass', ink: '#173a1c', accent: '#3f8f2e', sky: '#5fa8dc' },
  savanna: {
    g: 'dirt',
    ink: '#4b2a0d',
    accent: '#b8621a',
    sky: '#e2a35c',
    sun: ['#ffd9a0', 3.5, [-3.0, 3.1, 3.0]],
    hemi: ['#ffe9c8', '#9a7a48', 1.35],
    rim: '#ffcf8a',
  },
  beach: {
    g: 'sand',
    ink: '#0b3f4c',
    accent: '#d9482f',
    sky: '#3f97d2',
    sun: ['#fff3da', 3.3, [2.4, 4.4, 3.0]],
    hemi: ['#d8f1ff', '#d8b982', 1.55],
    rim: '#fff6df',
  },
  room: {
    g: 'wood',
    ink: '#4d2413',
    accent: '#2b7480',
    sky: '#e2b18a',
    sun: ['#ffe2b6', 3.0, [-2.6, 3.6, 3.0]],
    hemi: ['#fff0dc', '#a56f49', 1.35],
    rim: '#ffe0b0',
  },
  autumn: {
    g: 'leaves',
    ink: '#4a200a',
    accent: '#b5491a',
    sky: '#eac37e',
    sun: ['#ffe0ac', 3.3, [2.8, 3.6, 2.8]],
    hemi: ['#ffeccb', '#8a5a2c', 1.3],
    rim: '#ffd89a',
  },
  jungle: {
    g: 'forest',
    ink: '#12331a',
    accent: '#2f7d3a',
    sky: '#86ae78',
    sun: ['#fff6d0', 3.0, [-2.2, 4.6, 2.8]],
    hemi: ['#d9f0c4', '#3f5228', 1.45],
    rim: '#e6ffc4',
  },
  bamboo: {
    g: 'forest',
    ink: '#1c3a14',
    accent: '#4a8a2c',
    sky: '#a9c896',
    sun: ['#fffbe0', 3.0, [2.4, 4.6, 2.8]],
    hemi: ['#e8f5d4', '#5d7234', 1.5],
    rim: '#f4ffd8',
  },
  peaks: {
    g: 'snow',
    ink: '#14294a',
    accent: '#2f62a8',
    sky: '#3f7cbd',
    sun: ['#fff6ea', 3.2, [2.8, 3.8, 2.8]],
    hemi: ['#cfe2ff', '#c3d2e6', 1.45],
    rim: '#e6f1ff',
  },
  wetland: {
    g: 'mud',
    ink: '#2c3414',
    accent: '#73812c',
    sky: '#8db8c8',
    sun: ['#fff0cc', 3.1, [2.6, 3.8, 3.0]],
    hemi: ['#dcebe6', '#8a7a4a', 1.4],
    rim: '#fff2cc',
  },
  ice: {
    g: 'ice',
    ink: '#0f3350',
    accent: '#1f78a8',
    sky: '#5c9fd0',
    sun: ['#fffaf0', 3.0, [2.4, 4.0, 3.0]],
    hemi: ['#d8ecff', '#cfe0ee', 1.45],
    rim: '#ffffff',
  },
  reef: sea('#2f9fbe', 0.15, 0.6, {
    g: 'seabed',
    sun: ['#f2fff6', 2.5, [0.9, 5, 2.2]],
    hemi: ['#d2eef0', '#5a8a8c', 1.5],
    tone: '#c8c4b0',
    ink: '#04384a',
    accent: '#c4532a',
    sky: '#49c0d8',
  }),
  ocean: sea('#155a94', 0.16, 0.55, { ink: '#f2fbff', accent: '#1668a8', sky: '#2f94c8', shadeInk: 1 }),
  lake: sea('#4b8a74', 0.19, 0.55, {
    g: 'gravel',
    ink: '#12361f',
    accent: '#2f7a5c',
    sky: '#93bb86',
    sun: ['#fbffdc', 2.9, [0.9, 5, 2.2]],
    hemi: ['#dff5c8', '#4a6e58', 1.7],
    rim: '#e8ffc8',
  }),
};
export const HOME = {
  cow: 'farm',
  horse: 'meadow',
  sheep: 'meadow',
  pig: 'farm',
  rabbit: 'meadow',
  dog: 'beach',
  cat: 'room',
  elephant: 'savanna',
  lion: 'savanna',
  giraffe: 'savanna',
  zebra: 'savanna',
  tiger: 'jungle',
  okapi: 'jungle',
  pangolin: 'jungle',
  panda: 'bamboo',
  redpanda: 'bamboo',
  fox: 'autumn',
  snowleopard: 'peaks',
  rhino: 'wetland',
  gharial: 'wetland',
  shoebill: 'wetland',
  penguin: 'ice',
  axolotl: 'lake',
  octopus: 'reef',
  turtle: 'reef',
  clownfish: 'reef',
  manta: 'reef',
  dolphin: 'ocean',
  orca: 'ocean',
  humpback: 'ocean',
  whaleshark: 'ocean',
};
export const placeOf = (k) => PLACES[HOME[k]];

const waters = {}; // one set of water settings per place, shared by the animal and the scenery
export function waterOf(k) {
  const P = placeOf(k),
    id = HOME[k];
  if (!P.water) return null;
  return (
    waters[id] ||
    (waters[id] = {
      wTime: { value: 0 },
      wDeep: { value: C(P.water.deep) },
      wFog: { value: P.water.fog },
      wCaus: { value: P.water.caus },
      wNear: { value: 4 },
    })
  );
}

// puts a material under water
function wet(m, W) {
  if (!W) return m;
  const old = m.onBeforeCompile;
  m.onBeforeCompile = (s, r) => {
    old && old.call(m, s, r);
    Object.assign(s.uniforms, W);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWorldP;')
      .replace(
        '#include <project_vertex>',
        '#include <project_vertex>\n#ifdef USE_INSTANCING\nvWorldP = (modelMatrix * instanceMatrix * vec4(transformed, 1.)).xyz;\n#else\nvWorldP = (modelMatrix * vec4(transformed, 1.)).xyz;\n#endif',
      );
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWorldP;' + WATER_DECL)
      .replace(
        '#include <opaque_fragment>',
        'outgoingLight = underwater(outgoingLight, vWorldP, normal, vViewPosition);\n#include <opaque_fragment>',
      );
  };
  m.customProgramCacheKey = () => 'wet' + (m.userData.k || '');
  return m;
}
const sway = (m, time, amt, sp = 1.5) => {
  m.userData.k = 's' + amt;
  m.onBeforeCompile = (s) => {
    s.uniforms.uT = time;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nuniform float uT;').replace(
      '#include <begin_vertex>',
      `#include <begin_vertex>
  { vec3 o = instanceMatrix[3].xyz; float h = position.y; float s = sin(uT * ${sp.toFixed(2)} + o.x * 2.1 + o.z * 1.7 + h * 1.6) + .4 * sin(uT * ${(sp * 2.3).toFixed(2)} + o.x * 5. + h * 3.); transformed.xz += vec2(s, s * .5) * ${amt.toFixed(3)} * h * h; }`,
    );
  };
  return m;
};

// thousands of single blades, bent by the wind or the water
function grass(n, o, time, W) {
  const g = new THREE.InstancedBufferGeometry(),
    p = [],
    h = [0, 0.45, 0.8, 1],
    w = [1, 0.82, 0.5, 0];
  for (let i = 0; i < 3; i++) {
    p.push(-w[i], h[i], 0, w[i], h[i], 0);
  }
  p.push(0, 1, 0);
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(Array(7).fill([0, 1, 0.35]).flat(), 3));
  g.setIndex([0, 1, 2, 1, 3, 2, 2, 3, 4, 3, 5, 4, 4, 5, 6]);
  const a = new Float32Array(n * 4),
    b = new Float32Array(n * 4),
    c1 = C(o.a),
    c2 = C(o.b),
    c = C();
  const near = o.near ?? 2.6,
    far = o.far ?? 7.6,
    wd = o.wide || 1;
  for (let i = 0; i < n; i++) {
    let x,
      z,
      k,
      tr = 0;
    do {
      const q = Math.pow(r01(), o.pow || 0.62);
      x = R(-1, 1) * (1.2 + q * 3.2) * wd;
      z = near - q * far;
      k = Math.hypot(x, z);
    } while (
      tr++ < 40 &&
      ((o.clump && Math.sin(x * 3.1 + 1) * Math.sin(z * 2.7 + 2) + R(-0.35, 0.35) < o.clump) ||
        (o.keep && k < o.keep) ||
        (o.edge && Math.abs(x) < o.edge && z > -2.4))
    );
    const hh = R(o.h[0], o.h[1]) * (k < 0.85 && !o.keep ? 0.55 : 1);
    a.set([x, z, R(0, TAU), hh], i * 4);
    c.copy(c1).lerp(c2, r01());
    b.set([c.r, c.g, c.b, R(0.6, 1.3)], i * 4);
  }
  g.setAttribute('iA', new THREE.InstancedBufferAttribute(a, 4));
  g.setAttribute('iB', new THREE.InstancedBufferAttribute(b, 4));
  g.instanceCount = n;
  const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }),
    sw = o.sway || 1,
    sp = o.speed || 1.6;
  m.userData.k = 'g';
  m.onBeforeCompile = (s) => {
    s.uniforms.uT = time;
    s.uniforms.uW = { value: o.w };
    s.uniforms.uS = { value: new THREE.Vector2(sw, sp) };
    s.vertexShader = s.vertexShader
      .replace(
        '#include <common>',
        '#include <common>\nattribute vec4 iA; attribute vec4 iB; uniform float uT, uW; uniform vec2 uS; varying vec3 vC;',
      )
      .replace(
        '#include <begin_vertex>',
        `
    float ca = cos(iA.z), sa = sin(iA.z), y = position.y; vec3 transformed = vec3(position.x * uW * ca, y * iA.w, position.x * uW * sa);
    float sway = (sin(uT * uS.y + iA.x * 1.7 + iA.y * 1.1 + y * .8) * .16 + sin(uT * uS.y * 2.3 + iA.x * 4.) * .05) * uS.x; transformed.xz += (vec2(sa, -ca) * .35 * iB.w + vec2(sway, sway * .4)) * y * y * iA.w; transformed.xz += iA.xy; vC = iB.rgb * mix(.42, 1.18, y);`,
      );
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vC;')
      .replace('#include <color_fragment>', 'diffuseColor.rgb = vC;')
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;');
  };
  const mesh = new THREE.Mesh(g, wet(m, W));
  mesh.frustumCulled = false;
  mesh.receiveShadow = true;
  return mesh;
}

const merge = (L) => {
  let n = 0,
    m = 0;
  for (const g of L) {
    n += g.attributes.position.count;
    m += g.index ? g.index.count : g.attributes.position.count;
  }
  const p = new Float32Array(n * 3),
    q = new Float32Array(n * 3),
    c = new Float32Array(n * 3).fill(1),
    ix = new Uint32Array(m);
  let o = 0,
    k = 0;
  for (const g of L) {
    p.set(g.attributes.position.array, o * 3);
    q.set(g.attributes.normal.array, o * 3);
    if (g.attributes.color) c.set(g.attributes.color.array, o * 3);
    const N = g.attributes.position.count;
    if (g.index) for (const i of g.index.array) ix[k++] = i + o;
    else for (let i = 0; i < N; i++) ix[k++] = i + o;
    o += N;
    g.dispose();
  }
  const G = new THREE.BufferGeometry();
  G.setAttribute('position', new THREE.BufferAttribute(p, 3));
  G.setAttribute('normal', new THREE.BufferAttribute(q, 3));
  G.setAttribute('color', new THREE.BufferAttribute(c, 3));
  G.setIndex(new THREE.BufferAttribute(ix, 1));
  return G;
};
const tint = (g, f) => {
  const p = g.attributes.position,
    n = g.attributes.normal,
    a = new Float32Array(p.count * 3),
    c = C();
  for (let i = 0; i < p.count; i++) {
    f(c, p.getX(i), p.getY(i), p.getZ(i), n.getX(i), n.getY(i), n.getZ(i), i);
    a.set([c.r, c.g, c.b], i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3));
  return g;
};
export const tube = (pts, r0, r1, seg = 10, rad = 7) => {
  const cv = new THREE.CatmullRomCurve3(pts.map((p) => new V3(...p))),
    g = new THREE.TubeGeometry(cv, seg, 1, rad, false),
    p = g.attributes.position;
  for (let i = 0; i <= seg; i++) {
    const c = cv.getPointAt(i / seg),
      r = typeof r0 === 'function' ? r0(i / seg) : r0 + ((r1 - r0) * i) / seg;
    for (let j = 0; j <= rad; j++) {
      const k = i * (rad + 1) + j;
      p.setXYZ(k, c.x + (p.getX(k) - c.x) * r, c.y + (p.getY(k) - c.y) * r, c.z + (p.getZ(k) - c.z) * r);
    }
  }
  g.deleteAttribute('uv');
  return g;
};
const hash = (x, y, z) => {
    const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453;
    return s - Math.floor(s);
  },
  sm = (t) => t * t * (3 - 2 * t);
const vn = (x, y, z) => {
  const i = Math.floor(x),
    j = Math.floor(y),
    k = Math.floor(z),
    u = sm(x - i),
    v = sm(y - j),
    w = sm(z - k),
    l = (a, b, t) => a + (b - a) * t;
  return l(
    l(l(hash(i, j, k), hash(i + 1, j, k), u), l(hash(i, j + 1, k), hash(i + 1, j + 1, k), u), v),
    l(l(hash(i, j, k + 1), hash(i + 1, j, k + 1), u), l(hash(i, j + 1, k + 1), hash(i + 1, j + 1, k + 1), u), v),
    w,
  );
};
const fb = (x, y, z) => vn(x, y, z) * 0.55 + vn(x * 2.1, y * 2.1, z * 2.1) * 0.28 + vn(x * 4.3, y * 4.3, z * 4.3) * 0.17;

// weathered stone, with moss or snow lying on top
function rock(sx, sy, sz, cols, cap, detail = 4) {
  const g = new THREE.IcosahedronGeometry(1, detail * 5),
    p = g.attributes.position,
    o = R(0, 90),
    v = new V3();
  g.deleteAttribute('uv');
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const k = 0.62 + 0.62 * fb(v.x * 1.3 + o, v.y * 1.3, v.z * 1.3) + 0.14 * Math.abs(fb(v.x * 5 + o, v.y * 5, v.z * 5) - 0.5);
    p.setXYZ(i, v.x * k * sx, Math.max(-0.2, v.y) * k * sy, v.z * k * sz);
  }
  g.computeVertexNormals();
  {
    const n = g.attributes.normal,
      m = new Map();
    for (let i = 0; i < p.count; i++) {
      const k = p.getX(i).toFixed(4) + p.getY(i).toFixed(4) + p.getZ(i).toFixed(4),
        a = m.get(k) || new V3();
      a.add(v.fromBufferAttribute(n, i));
      m.set(k, a);
    }
    for (let i = 0; i < p.count; i++) {
      const k = p.getX(i).toFixed(4) + p.getY(i).toFixed(4) + p.getZ(i).toFixed(4);
      v.copy(m.get(k)).normalize();
      n.setXYZ(i, v.x, v.y, v.z);
    }
  }
  const a = C(cols[0]),
    b = C(cols[1]),
    cc = cap && C(cap[0]),
    th = cap ? cap[1] : 2;
  return tint(g, (c, x, y, z, nx, ny, nz) => {
    const f = fb(x * 6 + o, y * 6, z * 6),
      h = Math.min(1, Math.max(0, y / (sy * 0.5)));
    c.copy(a)
      .lerp(b, f)
      .multiplyScalar(0.5 + 0.55 * h + (f - 0.5) * 0.4);
    if (cc) c.lerp(cc, Math.min(1, Math.max(0, (ny + (f - 0.5) * 0.8 - th) * 6)));
  });
}
// a fern: curved fronds with paired leaflets
function fern(fr, L, cols, droop = 1) {
  const p = [],
    c = [],
    ix = [],
    a = C(cols[0]),
    b = C(cols[1]),
    k = C();
  for (let f = 0; f < fr; f++) {
    const an = (f / fr) * TAU + R(-0.25, 0.25),
      l = L * R(0.75, 1.1),
      up = R(0.55, 0.95),
      ca = Math.cos(an),
      sa = Math.sin(an),
      at = (t) => {
        const r = l * t * (0.95 - 0.15 * t),
          y = l * (up * t - droop * 0.78 * t * t);
        return [ca * r, y, sa * r];
      };
    for (let i = 2; i < 17; i++) {
      const t = i / 17,
        [x, y, z] = at(t),
        ln = l * 0.26 * Math.sin(Math.PI * Math.min(1, t * 0.9 + 0.12)) + 0.004,
        w = l * 0.034;
      for (const s of [-1, 1]) {
        const o = p.length / 3,
          dx = -sa * s,
          dz = ca * s,
          [x2, y2, z2] = at(Math.min(1, t + 0.13)),
          q = [(x2 - x) * 0.7, (y2 - y) * 0.7, (z2 - z) * 0.7];
        p.push(
          x - ca * w,
          y,
          z - sa * w,
          x + ca * w,
          y,
          z + sa * w,
          x + dx * ln + q[0],
          y + q[1] - ln * 0.22,
          z + dz * ln + q[2],
        );
        k.copy(a).lerp(b, t * 0.7 + R(0, 0.3));
        for (let j = 0; j < 3; j++) c.push(k.r * (j < 2 ? 0.7 : 1.1), k.g * (j < 2 ? 0.7 : 1.1), k.b * (j < 2 ? 0.7 : 1.1));
        ix.push(o, o + 1, o + 2);
      }
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute(
    'normal',
    new THREE.Float32BufferAttribute(
      p.map((_, i) => (i % 3 === 1 ? 0.9 : 0.25)),
      3,
    ),
  );
  g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3));
  g.setIndex(ix);
  return g;
}
// broad leaves on stalks
function broad(n, L, cols) {
  const p = [],
    c = [],
    ix = [],
    a = C(cols[0]),
    b = C(cols[1]),
    k = C();
  for (let f = 0; f < n; f++) {
    const an = (f / n) * TAU + R(-0.4, 0.4),
      h = L * R(0.5, 1),
      ca = Math.cos(an),
      sa = Math.sin(an),
      l = L * R(0.55, 0.85),
      w = l * 0.33,
      o0 = p.length / 3;
    for (let i = 0; i <= 8; i++) {
      const t = i / 8,
        r = 0.1 * L + l * t,
        y = h * (1 + 0.25 * t - 0.75 * t * t),
        ww = w * Math.sin(Math.PI * Math.pow(t, 0.75) * 0.985 + 0.02);
      for (const s of [-1, 0, 1]) {
        p.push(ca * r - sa * ww * s, y + Math.abs(s) * ww * 0.28, sa * r + ca * ww * s);
        k.copy(a).lerp(b, 0.3 + t * 0.5 + (s ? 0.1 : -0.2));
        c.push(k.r, k.g, k.b);
      }
    }
    for (let i = 0; i < 8; i++)
      for (let j = 0; j < 2; j++) {
        const q = o0 + i * 3 + j;
        ix.push(q, q + 1, q + 3, q + 1, q + 4, q + 3);
      }
    const s0 = p.length / 3,
      sw = 0.006;
    p.push(-sw, 0, 0, sw, 0, 0, ca * 0.1 * L, h, sa * 0.1 * L);
    for (let j = 0; j < 3; j++) c.push(a.r, a.g, a.b);
    ix.push(s0, s0 + 1, s0 + 2);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(c, 3));
  g.setIndex(ix);
  g.computeVertexNormals();
  return g;
}
const many = (g, m, L) => {
  const I = new THREE.InstancedMesh(g, m, L.length),
    M = new THREE.Matrix4(),
    q = new THREE.Quaternion(),
    e = new THREE.Euler();
  L.forEach((o, i) => {
    e.set(o.rx || 0, o.ry ?? R(0, TAU), o.rz || 0);
    q.setFromEuler(e);
    M.compose(
      new V3(o.x, o.y || 0, o.z),
      q,
      new V3(1, 1, 1).multiplyScalar(o.s || 1).multiply(o.sv ? new V3(...o.sv) : new V3(1, 1, 1)),
    );
    I.setMatrixAt(i, M);
    if (o.c) I.setColorAt(i, C(o.c));
  });
  I.castShadow = I.receiveShadow = true;
  I.frustumCulled = false;
  return I;
};
const spots = (n, o = {}) => {
  const L = [];
  let tr = 0;
  while (L.length < n && tr++ < n * 60) {
    const x = R(-1, 1) * (o.w || 3),
      z = R(o.z0 ?? -4.2, o.z1 ?? 1.4);
    if (Math.hypot(x, z * 0.9) < (o.keep ?? 1.25)) continue;
    if (z > 0.2 && Math.abs(x) < (o.edge ?? 1.0)) continue;
    L.push({ x, z, s: R(o.s0 || 0.7, o.s1 || 1.25) });
  }
  return L;
};

function flowers(n, o) {
  const pg = new THREE.CircleGeometry(1, 10),
    pos = pg.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i),
      y = pos.getY(i);
    pos.setXYZ(i, x, Math.hypot(x, y) * 0.22, y);
  }
  pg.computeVertexNormals();
  const grp = new THREE.Group(),
    L = [];
  for (let i = 0; i < n; i++) {
    let x, z;
    do {
      x = R(-1, 1) * 2.6;
      z = R(-4.2, 1.7);
    } while (Math.hypot(x, z) < 0.8);
    L.push({
      x,
      z,
      y: R(0.1, 0.17),
      s: R(0.016, 0.028),
      rx: R(-0.1, 0.6),
      ry: 0,
      rz: R(-0.35, 0.35),
      c: o.petals[i % o.petals.length],
    });
  }
  const A = many(pg, new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }), L),
    B = many(
      new THREE.SphereGeometry(0.36, 8, 6),
      new THREE.MeshLambertMaterial({ color: o.heart }),
      L.map((l) => ({ ...l, c: 0 })),
    );
  A.castShadow = B.castShadow = false;
  grp.add(A, B);
  return grp;
}
function fence() {
  const g = new THREE.Group(),
    m = new THREE.MeshStandardMaterial({ color: '#b08a62', roughness: 0.95 }),
    box = (w, h, d, x, y, z, r = 0) => {
      const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m);
      b.position.set(x, y, z);
      b.rotation.z = r;
      b.castShadow = true;
      g.add(b);
    };
  for (let i = -4; i <= 4; i++) box(0.09, 0.82, 0.07, i * 0.95, 0.4, 0, R(-0.03, 0.03));
  box(7.8, 0.085, 0.035, 0, 0.62, 0.05, 0.008);
  box(7.8, 0.085, 0.035, 0, 0.34, 0.05, -0.006);
  g.position.set(0, 0, -3.5);
  g.rotation.y = 0.1;
  return g;
}
function ball(r, cols, x, z) {
  const c = canvas(256, 128),
    g = c.getContext('2d');
  for (let i = 0; i < 6; i++) {
    g.fillStyle = cols[i % cols.length];
    g.fillRect((i * 256) / 6, 0, 256 / 6 + 1, 128);
  }
  g.fillStyle = '#fff';
  g.fillRect(0, 0, 256, 9);
  g.fillRect(0, 119, 256, 9);
  const m = new THREE.Mesh(new THREE.SphereGeometry(r, 32, 24), new THREE.MeshStandardMaterial({ map: tex(c), roughness: 0.38 }));
  m.position.set(x, r, z);
  m.rotation.set(0.5, 0.4, 0.5);
  m.castShadow = m.receiveShadow = true;
  return m;
}
function yarn(r, x, z) {
  const g = new THREE.Group(),
    m = new THREE.MeshStandardMaterial({ color: '#c33f63', roughness: 0.9 });
  g.add(new THREE.Mesh(new THREE.SphereGeometry(r * 0.93, 20, 14), m));
  for (let i = 0; i < 26; i++) {
    const t = new THREE.Mesh(new THREE.TorusGeometry(r * 0.93, r * 0.062, 5, 36), m);
    t.rotation.set(R(0, 3), R(0, 3), R(0, 3));
    g.add(t);
  }
  g.children.forEach((o) => {
    o.castShadow = true;
  });
  g.add(
    new THREE.Mesh(
      tube(
        [
          [0, -r * 0.9, r * 0.3],
          [-0.1, -r * 0.93, 0.12],
          [-0.02, -r * 0.93, 0.26],
          [0.14, -r * 0.93, 0.24],
          [0.22, -r * 0.93, 0.36],
        ],
        r * 0.055,
        r * 0.055,
        30,
        5,
      ),
      m,
    ),
  );
  g.position.set(x, r, z);
  return g;
}
function rug() {
  const c = canvas(512, 512),
    g = c.getContext('2d'),
    ring = (r, col) => {
      g.fillStyle = col;
      g.beginPath();
      g.arc(256, 256, r, 0, TAU);
      g.fill();
    };
  ring(254, '#2c6b76');
  ring(238, '#f0dfc0');
  ring(226, '#2c6b76');
  ring(180, '#d9785a');
  ring(170, '#34808b');
  ring(104, '#f0dfc0');
  ring(95, '#2c6b76');
  g.fillStyle = '#f0dfc0';
  for (let i = 0; i < 24; i++) {
    const a = (i / 24) * TAU;
    g.save();
    g.translate(256 + Math.cos(a) * 203, 256 + Math.sin(a) * 203);
    g.rotate(a + 0.785);
    g.fillRect(-8, -8, 16, 16);
    g.restore();
  }
  for (let i = 0; i < 26000; i++) {
    g.globalAlpha = 0.1;
    g.fillStyle = r01() < 0.5 ? '#000' : '#fff';
    const a = R(0, TAU),
      q = Math.sqrt(r01()) * 254;
    g.fillRect(256 + Math.cos(a) * q, 256 + Math.sin(a) * q, 2, 2);
  }
  const m = new THREE.Mesh(new THREE.CylinderGeometry(1.12, 1.13, 0.018, 64), [
    new THREE.MeshStandardMaterial({ color: '#2c6b76', roughness: 1 }),
    new THREE.MeshStandardMaterial({ map: tex(c), roughness: 1 }),
    new THREE.MeshStandardMaterial({ color: '#333' }),
  ]);
  m.position.y = -0.004;
  m.receiveShadow = true;
  return m;
}

// living coral, four ways of growing
function coral(kind, cols) {
  const a = C(cols[0]),
    b = C(cols[1]);
  if (kind === 'branch') {
    const L = [];
    const grow = (p, d, r, l, k) => {
      const q = [p[0] + d[0] * l, p[1] + d[1] * l, p[2] + d[2] * l];
      L.push(tube([p, [(p[0] + q[0]) / 2 + R(-0.01, 0.01), (p[1] + q[1]) / 2, (p[2] + q[2]) / 2], q], r, r * 0.72, 4, 6));
      if (!k) {
        const s = new THREE.SphereGeometry(r * 0.74, 6, 5);
        s.deleteAttribute('uv');
        s.translate(...q);
        L.push(s);
        return;
      }
      for (let i = 0; i < (k > 2 ? 4 : 3); i++) {
        const v = new V3(d[0] + R(-0.75, 0.75), d[1] + R(-0.1, 0.5), d[2] + R(-0.75, 0.75)).normalize();
        grow(q, v.toArray(), r * 0.72, l * R(0.68, 0.9), k - 1);
      }
    };
    grow([0, 0, 0], [0, 1, 0], 0.034, 0.09, 3);
    return tint(merge(L), (c, x, y) => c.copy(a).lerp(b, Math.min(1, Math.max(0, (y - 0.1) * 4))));
  }
  if (kind === 'brain') {
    const g = new THREE.SphereGeometry(0.24, 56, 34, 0, TAU, 0, Math.PI * 0.56),
      p = g.attributes.position,
      v = new V3(),
      H = [];
    g.deleteAttribute('uv');
    for (let i = 0; i < p.count; i++) {
      v.fromBufferAttribute(p, i);
      const q = fb(v.x * 5, v.y * 5, v.z * 5) * 9,
        s = Math.sin(v.x * 44 + q * 2) * Math.cos(v.z * 40 - q * 1.7),
        k = 1 + s * 0.045 + (fb(v.x * 3, v.y * 3, v.z * 3) - 0.5) * 0.25;
      H.push(s);
      p.setXYZ(i, v.x * k, v.y * k * 0.8, v.z * k);
    }
    g.computeVertexNormals();
    return tint(g, (c, x, y, z, nx, ny, nz, i) => c.copy(a).lerp(b, 0.5 + 0.5 * H[i]));
  }
  if (kind === 'pipes') {
    const L = [];
    for (let i = 0; i < 8; i++) {
      const h = R(0.14, 0.42),
        r = R(0.03, 0.05),
        x = R(-0.12, 0.12),
        z = R(-0.1, 0.1),
        pts = [
          [r * 0.7, 0],
          [r * 0.85, h * 0.4],
          [r, h * 0.85],
          [r * 1.06, h],
          [r * 0.8, h * 1.01],
          [r * 0.7, h * 0.7],
        ].map((q) => new THREE.Vector2(...q)),
        g = new THREE.LatheGeometry(pts, 14);
      g.deleteAttribute('uv');
      g.rotateZ(x * -1.6);
      g.rotateX(z * 1.6);
      g.translate(x, 0, z);
      L.push(g);
    }
    return tint(merge(L), (c, x, y) => c.copy(a).lerp(b, Math.min(1, y * 2.6)));
  }
  const L = [];
  const br = (x, y, an, l, r, k) => {
    const x2 = x + Math.sin(an) * l,
      y2 = y + Math.cos(an) * l;
    L.push(
      tube(
        [
          [x, y, 0],
          [(x + x2) / 2, (y + y2) / 2, 0.006],
          [x2, y2, 0],
        ],
        r,
        r * 0.8,
        2,
        4,
      ),
    );
    if (k) for (const s of [-1, 1]) br(x2, y2, an + s * R(0.22, 0.5), l * R(0.74, 0.92), r * 0.76, k - 1);
  };
  br(0, 0, 0, 0.11, 0.012, 6);
  return tint(merge(L), (c, x, y) => c.copy(a).lerp(b, Math.min(1, y * 2))); // a sea fan
}
// a clownfish's home: hundreds of soft tentacles
function anemone(n, r, cols, time, W) {
  const g = tube(
    [
      [0, 0, 0],
      [0, 0.33, 0],
      [0, 0.66, 0],
      [0, 1, 0],
    ],
    (t) => 0.03 * (1 - 0.25 * t) + 0.016 * Math.exp(-(((t - 0.93) / 0.07) ** 2)),
    0,
    12,
    6,
  );
  const a = C(cols[0]),
    b = C(cols[1]);
  tint(g, (c, x, y) => c.copy(a).lerp(b, y * y));
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.55 });
  sway(m, time, 0.28, 1.3);
  const L = [];
  for (let i = 0; i < n; i++) {
    const q = Math.sqrt((i + 0.5) / n),
      an = i * 2.39996,
      t = q * 0.95;
    L.push({
      x: Math.cos(an) * q * r,
      z: Math.sin(an) * q * r,
      y: 0.02 + 0.07 * (1 - q * q),
      rx: Math.sin(an) * t,
      rz: -Math.cos(an) * t,
      ry: 0,
      s: R(0.22, 0.31),
      sv: [1, 1, 1],
    });
  }
  const I = many(g, wet(m, W), L);
  I.castShadow = false;
  return I;
}
// a shoal, circling far off
function shoal(n, W, cols) {
  const g = new THREE.SphereGeometry(1, 10, 6),
    p = g.attributes.position;
  g.deleteAttribute('uv');
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i),
      z = p.getZ(i),
      y = p.getY(i);
    p.setXYZ(i, x * 0.16, y * 0.34 * (1 - Math.max(0, -z) * 0.55), z);
  }
  g.computeVertexNormals();
  const t = new THREE.BufferGeometry();
  t.setAttribute('position', new THREE.Float32BufferAttribute([0, 0, -0.8, 0, 0.42, -1.55, 0, -0.42, -1.55], 3));
  t.setAttribute('normal', new THREE.Float32BufferAttribute([1, 0, 0, 1, 0, 0, 1, 0, 0], 3));
  const G = tint(merge([g, t]), (c, x, y) => c.set(cols[0]).lerp(C(cols[1]), y > 0.05 ? 0.15 : 0.9));
  const I = new THREE.InstancedMesh(
      G,
      wet(new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.4, side: THREE.DoubleSide }), W),
      n,
    ),
    F = Array.from({ length: n }, () => ({
      a: R(0, TAU),
      r: R(2.1, 3.0),
      y: R(-0.45, 0.45),
      w: R(0.9, 1.15),
      p: R(0, 6),
      s: R(0.035, 0.055),
    })),
    M = new THREE.Matrix4(),
    q = new THREE.Quaternion(),
    e = new THREE.Euler();
  I.frustumCulled = false;
  I.userData.tick = (t) => {
    F.forEach((f, i) => {
      const a = f.a * 0.32 + t * 0.16 * f.w,
        r = f.r + Math.sin(t * 0.4 + f.p) * 0.2;
      e.set(0, -a + Math.sin(t * 9 + f.p) * 0.16, 0);
      q.setFromEuler(e);
      M.compose(
        new V3(Math.cos(a) * r, 1.75 + f.y + Math.sin(t * 0.5 + f.p) * 0.1, -3.2 + Math.sin(a) * r * 0.55),
        q,
        new V3(f.s, f.s, f.s),
      );
      I.setMatrixAt(i, M);
    });
    I.instanceMatrix.needsUpdate = true;
  };
  return I;
}
// two butterflies
function butterflies(time) {
  const g = new THREE.Group(),
    all = [];
  for (const [c1, c2, o] of [
    ['#f2a13a', '#4a2410', 0],
    ['#7fb6ee', '#22365e', 9],
  ]) {
    const c = canvas(64, 64),
      x = c.getContext('2d');
    x.translate(2, 32);
    x.fillStyle = c2;
    x.beginPath();
    x.moveTo(0, 0);
    x.bezierCurveTo(10, -34, 58, -34, 56, -10);
    x.bezierCurveTo(54, 2, 30, 2, 0, 0);
    x.bezierCurveTo(30, 2, 46, 10, 38, 24);
    x.bezierCurveTo(28, 34, 8, 22, 0, 0);
    x.fill();
    x.fillStyle = c1;
    x.beginPath();
    x.moveTo(4, -3);
    x.bezierCurveTo(14, -26, 48, -28, 48, -12);
    x.bezierCurveTo(46, -3, 26, -3, 4, -3);
    x.moveTo(5, 4);
    x.bezierCurveTo(26, 5, 38, 12, 32, 20);
    x.bezierCurveTo(24, 26, 12, 18, 5, 4);
    x.fill();
    const m = new THREE.MeshLambertMaterial({ map: tex(c), alphaTest: 0.5, side: THREE.DoubleSide }),
      w = new THREE.PlaneGeometry(0.1, 0.1).translate(0.048, 0, 0).rotateX(-Math.PI / 2),
      b = new THREE.Group(),
      L = new THREE.Mesh(w, m),
      Rr = new THREE.Mesh(w, m);
    Rr.scale.x = -1;
    b.add(L, Rr);
    g.add(b);
    all.push({ b, L, Rr, o });
  }
  g.userData.tick = (t) => {
    for (const { b, L, Rr, o } of all) {
      const s = t * 0.42 + o,
        x = Math.sin(s) * 1.15 + Math.sin(s * 2.7) * 0.22,
        z = Math.cos(s * 0.8) * 0.55 - 0.95,
        y = 0.85 + Math.sin(s * 1.9) * 0.28 + Math.sin(t * 7 + o) * 0.02;
      b.rotation.y = Math.atan2(x - b.position.x, z - b.position.z) + Math.PI;
      b.position.set(x, y, z);
      const f = Math.abs(Math.sin(t * 13 + o)) * 1.25;
      L.rotation.z = f;
      Rr.rotation.z = -f;
    }
  };
  return g;
}
// things carried by the air or the water: snow, leaves, dust in a sunbeam, plankton
const DRIFT = {
  snow: [220, '#ffffff', '#ffffff', 0.022, -0.26, 0.16, 0],
  leaf: [34, '#c9591c', '#eaa23a', 0.055, -0.24, 0.34, 1],
  mote: [70, '#fff3cc', '#ffffff', 0.012, 0.03, 0.1, 0],
  dust: [60, '#ffe6b0', '#fff6dc', 0.012, 0.02, 0.22, 0],
  plankton: [130, '#d8fbff', '#ffffff', 0.01, 0.02, 0.07, 0],
  green: [90, '#eaffc8', '#ffffff', 0.011, 0.02, 0.06, 0],
  petal: [16, '#ffffff', '#ffe0ea', 0.022, -0.1, 0.3, 1],
};
function drift(kind, time) {
  const [n, a, b, size, fall, sw, leaf] = DRIFT[kind],
    g = new THREE.InstancedBufferGeometry(),
    c = C();
  g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3));
  g.setIndex([0, 1, 2, 0, 2, 3]);
  const A = new Float32Array(n * 4),
    B = new Float32Array(n * 4);
  for (let i = 0; i < n; i++) {
    A.set([R(-2.4, 2.4), R(0, 3.2), R(-3.4, 1.9), R(0, 1)], i * 4);
    c.set(a).lerp(C(b), r01());
    B.set([c.r, c.g, c.b, size * R(0.55, 1.3)], i * 4);
  }
  g.setAttribute('iA', new THREE.InstancedBufferAttribute(A, 4));
  g.setAttribute('iB', new THREE.InstancedBufferAttribute(B, 4));
  g.instanceCount = n;
  const m = new THREE.ShaderMaterial({
    transparent: true,
    depthWrite: false,
    side: THREE.DoubleSide,
    uniforms: { uT: time },
    vertexShader: `attribute vec4 iA, iB; uniform float uT; varying vec2 vP; varying vec4 vK; void main(){ vP = position.xy; vec3 p = iA.xyz; float t = uT; p.y = mod(p.y + t * ${fall.toFixed(3)} * (.7 + iA.w * .6), 3.2); p.x += sin(t * (.5 + iA.w) + iA.w * 40.) * ${sw.toFixed(3)}; p.z += cos(t * (.4 + iA.w * .7) + iA.w * 70.) * ${(sw * 0.7).toFixed(3)}; float f = 1.; ${leaf ? 'float r = t * (1.1 + iA.w) + iA.w * 30.; vec3 ax = vec3(cos(r), sin(r) * .4, 0.), ay = vec3(-sin(r) * .3, cos(r * .7) * .6, sin(r * .7)); vec4 v = modelViewMatrix * vec4(p + (ax * position.x + ay * position.y * .55) * iB.w, 1.); f = .75 + .35 * abs(sin(r));' : 'vec4 v = modelViewMatrix * vec4(p, 1.); v.xy += position.xy * iB.w;'} vK = vec4(iB.rgb * f, smoothstep(0., .3, p.y) * smoothstep(3.2, 2.7, p.y) * smoothstep(-1.2, -2., v.z)); gl_Position = projectionMatrix * v; }`,
    fragmentShader: `varying vec2 vP; varying vec4 vK; void main(){ float a; ${leaf ? 'a = 1. - smoothstep(.78, .92, abs(vP.y) + vP.x * vP.x * .9); vec3 c = vK.rgb * (abs(vP.y) < .06 ? .75 : 1.);' : `a = (1. - smoothstep(.2, 1., length(vP))) * ${kind === 'snow' ? '.95' : '.6'}; vec3 c = vK.rgb;`} gl_FragColor = vec4(c, a * vK.a); if (gl_FragColor.a < .01) discard; }`,
  });
  const o = new THREE.Mesh(g, m);
  o.frustumCulled = false;
  o.renderOrder = 10;
  return o;
}
// still water in front of the far bank
function pond(z0, z1, time, P) {
  const m = new THREE.MeshStandardMaterial({
    color: '#7f9a92',
    roughness: 0.12,
    metalness: 0.15,
    envMapIntensity: 1.5,
    transparent: true,
  });
  m.userData.k = 'p';
  m.onBeforeCompile = (s) => {
    s.uniforms.uT = time;
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vW;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvW = (modelMatrix * vec4(position, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vW; uniform float uT;')
      .replace(
        '#include <normal_fragment_maps>',
        'normal = normalize(normal + .035 * vec3(sin(vW.x * 5. + vW.z * 9. + uT * 1.1) + sin(vW.x * -8. + vW.z * 14. - uT * 1.4), 0., cos(vW.z * 23. + sin(vW.x * 4.) * 2. + uT * 1.7) + cos(vW.z * 37. - vW.x * 9. - uT * 2.1) * .7));',
      )
      .replace(
        '#include <dithering_fragment>',
        `#include <dithering_fragment>\nfloat e = sin(vW.x * 1.7) * .16 + sin(vW.x * 4.1 + 1.) * .06; gl_FragColor.a *= smoothstep(${z1.toFixed(2)}, ${(z1 - 0.35).toFixed(2)}, vW.z + e) * smoothstep(${z0.toFixed(2)}, ${(z0 + 1.4).toFixed(2)}, vW.z) * .92;`,
      );
  };
  const o = new THREE.Mesh(new THREE.PlaneGeometry(16, z1 - z0), m);
  o.rotation.x = -Math.PI / 2;
  o.position.set(0, 0.006, (z0 + z1) / 2);
  o.receiveShadow = true;
  o.renderOrder = -4.5;
  return o;
}

const loader = new THREE.TextureLoader(),
  grab = (n) =>
    new Promise((ok, no) =>
      loader.load(
        new URL('../places/' + n + '.jpg', import.meta.url).href,
        (t) => {
          t.colorSpace = THREE.SRGBColorSpace;
          t.anisotropy = 4;
          ok(t);
        },
        undefined,
        no,
      ),
    );
const std = (o) => new THREE.MeshStandardMaterial({ roughness: 0.9, ...o });

export async function makeWorld(kind, renderer) {
  const id = HOME[kind],
    P = PLACES[id],
    W = waterOf(kind),
    group = new THREE.Group(),
    time = { value: 0 },
    tick = [];
  const [bd, gt] = await Promise.all([grab(id), P.g ? grab('g_' + P.g) : null]);
  const back = new THREE.Mesh(
    new THREE.PlaneGeometry(19, 13),
    new THREE.MeshBasicMaterial({ map: bd, toneMapped: false, depthWrite: false, fog: false }),
  );
  back.position.set(0, 1.08, -9);
  back.renderOrder = -10;
  group.add(back);
  const add = (...o) => {
    for (const x of o) {
      group.add(x);
      if (x.userData.tick) tick.push(x.userData.tick);
    }
  };
  if (gt) {
    const rep = { wood: 5, seabed: 5, gravel: 6, sand: 5 }[P.g] || 7;
    gt.wrapS = gt.wrapT = THREE.RepeatWrapping;
    gt.repeat.set(rep, rep);
    const gm = new THREE.MeshStandardMaterial({
        map: gt,
        color: P.tone || '#ffffff',
        roughness: P.g === 'wood' ? 0.55 : P.g === 'ice' ? 0.32 : 1,
        transparent: true,
        envMapIntensity: { wood: 0.5, ice: 0.7 }[P.g] || 0.2,
      }),
      z = P.g === 'wood' ? [-4.6, -4.4] : [-7.5, -3.6];
    if (P.g !== 'wood') {
      gm.bumpMap = gt;
      gm.bumpScale = 0.8;
    }
    gm.userData.k = 'ground' + id;
    gm.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader
        .replace('#include <common>', '#include <common>\nvarying float vZ;')
        .replace('#include <begin_vertex>', '#include <begin_vertex>\nvZ = (modelMatrix * vec4(position, 1.)).z;');
      s.fragmentShader = s.fragmentShader
        .replace('#include <common>', '#include <common>\nvarying float vZ;')
        .replace(
          '#include <dithering_fragment>',
          `#include <dithering_fragment>\ngl_FragColor.a *= smoothstep(${z[0]}, ${z[1]}, vZ);`,
        );
    };
    wet(gm, W);
    if (!W) gm.customProgramCacheKey = () => 'ground' + id;
    const ground = new THREE.Mesh(new THREE.PlaneGeometry(18, 18), gm);
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    ground.renderOrder = -5;
    group.add(ground);
  }
  seed = 11 + kind.length * 7 + kind.charCodeAt(0);
  const G2 = { side: THREE.DoubleSide, vertexColors: true },
    rocks = (n, cols, cap, o, sz = [0.18, 0.34]) => {
      for (const p of spots(n, o)) {
        const s = R(...sz),
          m = new THREE.Mesh(
            rock(s * R(0.9, 1.5), s * R(0.7, 1.1), s, cols, cap, 3),
            wet(std({ vertexColors: true, roughness: 0.92 }), W),
          );
        m.position.set(p.x, 0, p.z);
        m.rotation.y = R(0, 6);
        m.castShadow = m.receiveShadow = true;
        group.add(m);
      }
    };
  const ferns = (n, cols, L, o) => add(many(fern(9, L, cols), sway(new THREE.MeshLambertMaterial(G2), time, 0.1), spots(n, o))),
    leafy = (n, cols, L, o) =>
      add(many(broad(8, L, cols), sway(new THREE.MeshStandardMaterial({ ...G2, roughness: 0.5 }), time, 0.08), spots(n, o)));
  if (id === 'farm' || id === 'meadow') {
    const hop = kind === 'rabbit' || kind === 'sheep';
    add(
      grass(hop ? 7500 : 6500, { a: '#4a7a26', b: '#93b34a', h: hop ? [0.05, 0.13] : [0.05, 0.15], w: 0.0062 }, time),
      flowers(hop ? 170 : 110, {
        petals: ['#ffffff', '#ffffff', '#f7d23c', kind === 'rabbit' ? '#b79be8' : '#f4a9c4'],
        heart: '#f0b429',
      }),
      butterflies(time),
    );
    if (kind === 'cow' || kind === 'pig' || kind === 'horse') add(fence());
    else rocks(4, ['#6d6a60', '#a8a496'], ['#6f8f3c', 0.75], { z0: -3.6, z1: -1.2 }, [0.2, 0.4]);
  }
  if (kind === 'pig') {
    const c = canvas(256, 256),
      g = c.getContext('2d');
    for (let i = 0; i < 90; i++) {
      const a = R(0, TAU),
        q = R(0, 74),
        gr = g.createRadialGradient(
          128 + Math.cos(a) * q,
          128 + Math.sin(a) * q,
          0,
          128 + Math.cos(a) * q,
          128 + Math.sin(a) * q,
          46,
        );
      gr.addColorStop(0, 'rgba(70,48,32,.5)');
      gr.addColorStop(1, 'rgba(70,48,32,0)');
      g.fillStyle = gr;
      g.fillRect(0, 0, 256, 256);
    }
    const m = new THREE.Mesh(
      new THREE.PlaneGeometry(3.1, 2.7),
      new THREE.MeshStandardMaterial({ map: tex(c), transparent: true, roughness: 0.16, envMapIntensity: 1.1 }),
    );
    m.rotation.x = -Math.PI / 2;
    m.position.set(0, 0.012, 0.05);
    m.receiveShadow = true;
    m.renderOrder = -4.4;
    add(m);
    group.children.forEach((o) => {
      if (o.geometry && o.geometry.attributes.iA) {
        const a = o.geometry.attributes.iA;
        for (let i = 0; i < a.count; i++) {
          if (Math.hypot(a.getX(i) / 1.15, a.getY(i) - 0.05) < R(0.85, 1.02)) a.setW(i, 0);
        }
      }
    });
  }
  if (id === 'savanna') {
    add(
      grass(4600, { a: '#a8843c', b: '#dcbf6e', h: [0.08, 0.26], w: 0.0065, clump: 0.12 }, time),
      grass(1500, { a: '#7f8f3e', b: '#b1ac52', h: [0.05, 0.14], w: 0.007, clump: 0.25 }, time),
      grass(1100, { a: '#a08040', b: '#e2c878', h: [0.34, 0.62], w: 0.008, keep: 1.5, edge: 1.3 }, time),
      drift('dust', time),
    );
    rocks(4, ['#7a5c3e', '#b8946a'], null, { z0: -3.8, z1: -0.8 }, [0.16, 0.36]);
  }
  if (id === 'beach') {
    const b = ball(0.17, ['#e23d2e', '#ffffff', '#f3b52c', '#ffffff', '#2a86c8', '#ffffff'], -0.66, 0.3);
    add(b);
    tick.push((t) => {
      b.position.y = 0.17 + Math.abs(Math.sin(t * 0.9)) ** 8 * 0.02;
    });
    add(
      many(
        new THREE.SphereGeometry(1, 10, 8),
        std({ roughness: 0.6 }),
        Array.from({ length: 22 }, () => ({
          x: R(-1.6, 1.6),
          z: R(-1.9, 1.5),
          y: 0.004,
          s: R(0.012, 0.026),
          sv: [1, 0.5, 1.2],
          c: pick(['#f6e6d2', '#e9b79a', '#fff6ea', '#c99a86']),
        })),
      ),
      grass(420, { a: '#7f9a4c', b: '#c2c274', h: [0.16, 0.38], w: 0.006, keep: 1.7, edge: 1.4, clump: 0.3 }, time),
    );
  }
  if (id === 'room') add(rug(), yarn(0.13, -0.6, 0.5), drift('mote', time));
  if (id === 'autumn') {
    const lg = broad(1, 0.1, ['#ffffff', '#ffffff']);
    add(
      many(
        lg,
        new THREE.MeshLambertMaterial({ side: THREE.DoubleSide }),
        Array.from({ length: 420 }, () => {
          const q = Math.pow(r01(), 0.6);
          return {
            x: R(-1, 1) * (1 + q * 3),
            z: 2 - q * 6,
            y: R(-0.028, 0.0),
            rx: R(-0.4, 0.4),
            rz: R(-0.4, 0.4),
            s: R(0.5, 1.05),
            c: pick(['#b4531a', '#dd7d22', '#e8a03a', '#8f3d14', '#d8b04c', '#a34418']),
          };
        }),
      ),
    );
    ferns(9, ['#7a6a24', '#c9a23c'], 0.42, { z0: -3.4, z1: -0.6 });
    rocks(3, ['#5c5348', '#8f8474'], ['#7f8f34', 0.6], { z0: -3.2, z1: -1 });
    const cap = new THREE.SphereGeometry(1, 20, 10, 0, TAU, 0, Math.PI * 0.5).scale(1, 0.72, 1),
      L = Array.from({ length: 7 }, (_, i) => ({ x: 0.98 + R(-0.2, 0.2), z: -0.75 + R(-0.22, 0.22), s: R(0.035, 0.075) }));
    add(
      many(
        cap,
        std({ color: '#c8442c', roughness: 0.42 }),
        L.map((l) => ({ ...l, y: l.s * 1.7 })),
      ),
      many(new THREE.CylinderGeometry(0.34, 0.44, 1.8, 10).translate(0, 0.9, 0), std({ color: '#efe2c8' }), L),
    );
    add(drift('leaf', time), drift('mote', time));
  }
  if (id === 'jungle') {
    ferns(22, ['#1f5a2a', '#6fae44'], 0.55, { z0: -4, z1: 0.9, edge: 1.15, keep: 1.35 });
    leafy(12, ['#1c5230', '#4f9a48'], 0.62, { z0: -4, z1: -0.4, keep: 1.7 });
    rocks(4, ['#3f4238', '#74786a'], ['#4f7a30', 0.35], { z0: -3.4, z1: -0.8 });
    add(grass(2600, { a: '#2f5a24', b: '#6c9a3c', h: [0.03, 0.11], w: 0.007, clump: 0.05 }, time), drift('mote', time));
  }
  if (id === 'bamboo') {
    const L = [];
    for (let i = 0; i < 46; i++) {
      const x = R(-3.6, 3.6),
        z = R(-4.4, -1.7);
      if (Math.abs(x) < 0.75 && z > -2.6) continue;
      L.push({
        x,
        z,
        s: 1,
        sv: [R(0.8, 1.35), 1, R(0.8, 1.35)],
        rz: R(-0.05, 0.05),
        rx: R(-0.03, 0.03),
        c: pick(['#8fbf4c', '#7aa83c', '#a5c95c', '#6d9a3a']),
      });
    }
    const seg = [];
    for (let i = 0; i < 17; i++) {
      const c = new THREE.CylinderGeometry(0.03, 0.031, 0.26, 10, 1).translate(0, i * 0.28 + 0.13, 0),
        r = new THREE.CylinderGeometry(0.036, 0.036, 0.02, 10, 1).translate(0, i * 0.28 + 0.27, 0);
      c.deleteAttribute('uv');
      r.deleteAttribute('uv');
      tint(c, (k) => k.set('#ffffff'));
      tint(r, (k) => k.set('#a8b088'));
      seg.push(c, r);
    }
    add(many(merge(seg), std({ vertexColors: true, roughness: 0.42 }), L));
    leafy(9, ['#3f7a2c', '#8fbf4c'], 0.34, { z0: -3.6, z1: -0.6 });
    ferns(12, ['#356a28', '#8ab84c'], 0.42, { z0: -3.6, z1: 0.8, edge: 1.15 });
    rocks(3, ['#565a4c', '#8a8f7c'], ['#6f9a38', 0.3], { z0: -3, z1: -0.9 });
    add(grass(2200, { a: '#4a7a2c', b: '#93b84e', h: [0.03, 0.1], w: 0.007, clump: 0 }, time), drift('mote', time));
  }
  if (id === 'peaks') {
    rocks(9, ['#4e525c', '#8f949e'], ['#ffffff', 0.3], { z0: -4, z1: -0.7, keep: 1.4 }, [0.24, 0.62]);
    add(
      grass(160, { a: '#a89868', b: '#d8c898', h: [0.08, 0.2], w: 0.006, keep: 1.4, edge: 1.1, clump: 0.3 }, time),
      drift('snow', time),
    );
  }
  if (id === 'wetland') {
    add(
      pond(-6.4, kind === 'shoebill' ? 1.15 : kind === 'gharial' ? -0.35 : -1.3, time, P),
      grass(1500, { a: '#5f7030', b: '#b0aa58', h: [0.6, 1.5], w: 0.013, keep: 2.1, edge: 1.7, near: -1.2, far: 3.6 }, time),
      grass(2200, { a: '#6a7a34', b: '#a9ab58', h: [0.05, 0.2], w: 0.007, clump: 0.22, keep: kind === 'rhino' ? 0 : 1.1 }, time),
    );
    rocks(3, ['#5d5442', '#948a70'], null, { z0: -3, z1: -0.8 }, [0.1, 0.24]);
    const pad = new THREE.CircleGeometry(1, 22, 0.18, TAU - 0.36).rotateX(-Math.PI / 2);
    add(
      many(
        pad,
        std({ color: '#ffffff', roughness: 0.5, side: THREE.DoubleSide }),
        spots(15, { z0: -3.4, z1: -1.5, keep: 1.4 }).map((p) => ({
          ...p,
          y: 0.014 + R(0, 0.004),
          s: R(0.1, 0.2),
          c: pick(['#5d8a3a', '#7aa348', '#4a7a3a']),
        })),
      ),
    );
    add(drift('dust', time));
  }
  if (id === 'ice') {
    const cols = ['#a9cbe6', '#e6f3fc'];
    for (const p of spots(8, { z0: -4, z1: -1.2, keep: 1.7 })) {
      const s = R(0.25, 0.62),
        g = new THREE.IcosahedronGeometry(1, 1),
        q = g.attributes.position,
        v = new V3(),
        o = R(0, 50);
      for (let i = 0; i < q.count; i++) {
        v.fromBufferAttribute(q, i);
        const k = 0.7 + 0.5 * vn(v.x * 1.6 + o, v.y * 1.6, v.z * 1.6);
        q.setXYZ(i, v.x * k * s * 1.2, Math.max(-0.1, v.y) * k * s * 1.3, v.z * k * s);
      }
      g.deleteAttribute('uv');
      g.computeVertexNormals();
      tint(g, (c, x, y, z, nx, ny) => c.set(cols[0]).lerp(C(cols[1]), 0.5 + 0.5 * ny));
      const m = new THREE.Mesh(
        g,
        new THREE.MeshPhysicalMaterial({ vertexColors: true, roughness: 0.22, clearcoat: 0.5, envMapIntensity: 0.9 }),
      );
      m.position.set(p.x, 0, p.z);
      m.castShadow = m.receiveShadow = true;
      add(m);
    }
    add(drift('snow', time));
  }
  if (id === 'reef') {
    const cm = () => wet(std({ vertexColors: true, roughness: 0.75, side: THREE.DoubleSide }), W),
      put = (g, x, z, s, ry = R(0, 6)) => {
        const m = new THREE.Mesh(g, cm());
        m.position.set(x, -0.01, z);
        m.scale.setScalar(s);
        m.rotation.y = ry;
        m.castShadow = m.receiveShadow = true;
        add(m);
      };
    rocks(6, ['#6a5a62', '#a08a8a'], ['#a86f9c', 0.45], { z0: -3.8, z1: -0.8, keep: 1.5 }, [0.24, 0.5]);
    const K = [
      ['branch', ['#c4567a', '#ffd3dc']],
      ['brain', ['#7a8f3c', '#c9d47a']],
      ['pipes', ['#8a4a9c', '#e6a9f0']],
      ['fan', ['#b04a2c', '#f0965a']],
      ['branch', ['#4a7ac0', '#d8ecff']],
      ['branch', ['#c98a34', '#fff0c0']],
      ['brain', ['#a8583c', '#eab08a']],
    ];
    const sp = spots(15, { z0: -3.6, z1: 0.6, keep: 1.45, edge: 1.05 });
    sp.forEach((p, i) => {
      const [k, c] = K[i % K.length];
      put(coral(k, c), p.x, p.z, R(0.9, 1.6) * (p.z > 0 ? 0.7 : 1), k === 'fan' ? R(-0.5, 0.5) : R(0, 6));
    });
    if (kind === 'clownfish') {
      const a = anemone(330, 0.5, ['#7a4a62', '#f0c4e0'], time, W);
      a.position.set(0.02, 0.02, -0.25);
      add(a);
      const b = new THREE.Mesh(rock(0.52, 0.16, 0.5, ['#6a5a62', '#9a8488'], null, 3), cm());
      b.position.set(0.02, -0.03, -0.25);
      add(b);
    }
    add(
      grass(
        kind === 'turtle' ? 2600 : 700,
        {
          a: '#3f7a3c',
          b: '#8fbf5a',
          h: kind === 'turtle' ? [0.08, 0.26] : [0.1, 0.3],
          w: 0.008,
          sway: 2.6,
          speed: 1.0,
          clump: kind === 'turtle' ? 0.0 : 0.3,
          keep: kind === 'octopus' ? 1.2 : 0,
        },
        time,
        W,
      ),
      shoal(26, W, ['#f0c23a', '#fff3c0']),
      drift('plankton', time),
    );
  }
  if (id === 'ocean') add(shoal(kind === 'whaleshark' ? 54 : 34, W, ['#6f9ab8', '#e6f4fa']), drift('plankton', time));
  if (id === 'lake') {
    add(
      grass(
        1500,
        { a: '#2f6a34', b: '#8abf4c', h: [0.2, 0.85], w: 0.011, sway: 2.4, speed: 0.9, keep: 1.35, edge: 1.15, clump: 0.02 },
        time,
        W,
      ),
      grass(700, { a: '#3f7a3c', b: '#9ac45a', h: [0.05, 0.14], w: 0.009, sway: 2, speed: 0.9, clump: 0.2, keep: 0.9 }, time, W),
    );
    rocks(5, ['#5c6250', '#959a80'], ['#6f9a48', 0.5], { z0: -3, z1: -0.6, keep: 1.4 }, [0.18, 0.36]);
    const lg = new THREE.Mesh(
      tint(
        tube(
          [
            [-1.9, 0.05, -1.7],
            [-0.6, 0.16, -1.45],
            [0.8, 0.12, -1.55],
            [1.9, 0.34, -1.9],
          ],
          0.13,
          0.08,
          40,
          14,
        ),
        (c, x, y, z) => c.set('#4a3a28').lerp(C('#8a7450'), fb(x * 4, y * 18, z * 18)),
      ),
      wet(std({ vertexColors: true }), W),
    );
    lg.castShadow = lg.receiveShadow = true;
    add(lg, drift('green', time));
  }

  const sun = new THREE.DirectionalLight(P.sun[0], P.sun[1]);
  sun.position.set(...P.sun[2]);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  Object.assign(sun.shadow.camera, { left: -1.8, right: 1.8, top: 2.1, bottom: -1.4, near: 0.5, far: 11 });
  sun.shadow.normalBias = 0.012;
  sun.shadow.bias = -0.0006;
  sun.shadow.radius = 3;
  group.add(sun, new THREE.HemisphereLight(...P.hemi));
  // a soft pool of shade under the body and under each foot
  const sc = canvas(64, 64),
    sg = sc.getContext('2d'),
    gr = sg.createRadialGradient(32, 32, 2, 32, 32, 32),
    dark = id === 'peaks' || id === 'ice' ? '40,62,96' : W ? '8,40,52' : '20,12,6';
  gr.addColorStop(0, `rgba(${dark},.55)`);
  gr.addColorStop(1, `rgba(${dark},0)`);
  sg.fillStyle = gr;
  sg.fillRect(0, 0, 64, 64);
  const shade = new THREE.Mesh(
    new THREE.PlaneGeometry(1, 1),
    new THREE.MeshBasicMaterial({ map: tex(sc), transparent: true, depthWrite: false, toneMapped: false }),
  );
  shade.rotation.x = -Math.PI / 2;
  shade.position.y = id === 'room' ? 0.012 : kind === 'pig' ? 0.016 : 0.009;
  shade.renderOrder = -4;
  shade.visible = !!gt;
  group.add(shade);
  const steps = [0, 1, 2, 3].map(() => {
    const m = new THREE.Mesh(shade.geometry, shade.material.clone());
    m.rotation.x = -Math.PI / 2;
    m.renderOrder = -3;
    m.position.y = shade.position.y + 0.002;
    m.visible = !!gt;
    group.add(m);
    return m;
  });
  // what shines in wet noses and eyes is the place itself
  const ec = canvas(128, 64),
    eg = ec.getContext('2d');
  for (const m of [0, 1]) {
    eg.save();
    if (m) {
      eg.translate(128, 0);
      eg.scale(-1, 1);
    }
    eg.drawImage(bd.image, 304, 0, 608, 490, 0, 0, 64, 33);
    eg.restore();
  }
  eg.fillStyle = W
    ? P.water.deep
    : {
        grass: '#6f9238',
        dirt: '#b98f55',
        sand: '#ecd2a0',
        wood: '#b77a4a',
        leaves: '#8a5324',
        forest: '#4a5a2a',
        snow: '#dce8f4',
        mud: '#85703f',
        ice: '#d2e6f4',
      }[P.g];
  eg.fillRect(0, 32, 128, 32);
  const eg2 = eg.createLinearGradient(0, 32, 0, 64);
  eg2.addColorStop(0, 'rgba(0,0,0,0)');
  eg2.addColorStop(1, 'rgba(0,0,0,.55)');
  eg.fillStyle = eg2;
  eg.fillRect(0, 32, 128, 32);
  eg.fillStyle = '#fff';
  eg.fillRect(24, 10, 14, 11);
  const et = tex(ec);
  et.mapping = THREE.EquirectangularReflectionMapping;
  const pm = new THREE.PMREMGenerator(renderer),
    rt = pm.fromEquirectangular(et);
  pm.dispose();
  et.dispose();
  return {
    kind,
    id,
    group,
    env: rt.texture,
    place: P,
    shade,
    steps,
    back,
    floor: !!gt,
    water: W,
    update(t) {
      time.value = t;
      if (W) W.wTime.value = t;
      tick.forEach((f) => f(t));
    },
    dispose() {
      rt.dispose();
      group.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        for (const m of [].concat(o.material || [])) {
          for (const k of ['map', 'bumpMap']) m[k] && m[k].dispose();
          m.dispose();
        }
        if (o.shadow && o.shadow.map) o.shadow.map.dispose();
        if (o.isInstancedMesh) o.dispose();
      });
    },
  };
}

// little floating things. 0 heart, 1 drop, 2 bubble, 3 crumb, 4 sparkle, 5 puff
export class Bits {
  constructor() {
    this.N = 180;
    this.p = [];
    const g = (this.g = new THREE.BufferGeometry());
    this.pos = new Float32Array(this.N * 3);
    this.dat = new Float32Array(this.N * 3);
    this.col = new Float32Array(this.N * 3);
    g.setAttribute('position', new THREE.BufferAttribute(this.pos, 3));
    g.setAttribute('d', new THREE.BufferAttribute(this.dat, 3));
    g.setAttribute('k', new THREE.BufferAttribute(this.col, 3));
    this.points = new THREE.Points(
      g,
      new THREE.ShaderMaterial({
        transparent: true,
        depthWrite: false,
        uniforms: { px: { value: 900 } },
        vertexShader:
          'attribute vec3 d, k; varying vec3 vD, vK; uniform float px; void main(){ vD = d; vK = k; vec4 m = modelViewMatrix * vec4(position, 1.); gl_Position = projectionMatrix * m; gl_PointSize = d.x * px / -m.z; }',
        fragmentShader: `varying vec3 vD, vK; void main(){ vec2 p = (gl_PointCoord - .5) * vec2(2., -2.); float a, r = length(p); vec3 c;
      if (vD.z < .5) { p *= 1.25; p.y += .15; float h = length(vec2(p.x, p.y - .72 * sqrt(abs(p.x)))); a = smoothstep(.86, .78, h); c = mix(vec3(.93, .23, .33), vec3(1., .55, .58), smoothstep(.0, .9, p.y + .2 - p.x * .4)); }
      else if (vD.z < 1.5) { a = smoothstep(1., .8, r) * .72; c = mix(vec3(.55, .80, .92), vec3(1.), smoothstep(.55, .0, length(p - vec2(-.3, .35)))); }
      else if (vD.z < 2.5) { float ring = smoothstep(.62, .92, r) * smoothstep(1., .94, r), hi = smoothstep(.24, .10, length(p - vec2(-.36, .40))); a = max(max(ring * .75, hi), .12 * smoothstep(1., .94, r)); c = vec3(.90, .99, 1.); }
      else if (vD.z < 3.5) { a = smoothstep(1., .75, r + .25 * sin(atan(p.y, p.x) * 3.)); c = vK * (1. + .35 * p.y); }
      else if (vD.z < 4.5) { float s = max(0., 1. - abs(p.x * p.y) * 26.) * smoothstep(1., .0, r); a = clamp(s + smoothstep(.3, .0, r), 0., 1.); c = mix(vec3(1., .86, .36), vec3(1.), smoothstep(.5, .0, r)); }
      else { a = smoothstep(1., .1, r) * .5; c = vK; }
      gl_FragColor = vec4(c, a * vD.y); if (gl_FragColor.a < .01) discard; }`,
      }),
    );
    this.points.frustumCulled = false;
    this.points.renderOrder = 20;
  }
  add(kind, at, v, size, life, c) {
    if (this.p.length >= this.N) this.p.shift();
    this.p.push({ kind, at: at.clone(), v: v.clone(), size, life, t: 0, s: rnd(0, 6), c: c ? C(c) : C('#fff') });
  }
  update(dt) {
    this.p = this.p.filter((o) => (o.t += dt) < o.life && ((o.kind !== 1 && o.kind !== 3) || o.at.y > 0.01));
    for (let i = 0; i < this.N; i++) {
      const o = this.p[i];
      if (!o) {
        this.dat[i * 3] = this.dat[i * 3 + 1] = 0;
        continue;
      }
      const k = o.kind,
        u = o.t / o.life;
      if (k === 1 || k === 3) o.v.y -= 2.6 * dt;
      else if (k === 0) {
        o.v.y += 0.1 * dt;
        o.at.x += Math.sin(o.t * 3 + o.s) * 0.0016;
      } else if (k === 2) {
        o.v.y += (0.55 - o.v.y) * dt * 1.6;
        o.v.x *= 1 - dt * 2;
        o.v.z *= 1 - dt * 2;
        o.at.x += Math.sin(o.t * 5 + o.s) * 0.0022;
      } else o.v.multiplyScalar(1 - dt * (k === 5 ? 3 : 1.6));
      o.at.addScaledVector(o.v, dt);
      this.pos.set([o.at.x, o.at.y, o.at.z], i * 3);
      this.dat.set(
        [
          o.size * (k === 1 || k === 3 ? 1 : k === 5 ? 0.4 + u * 1.2 : Math.min(1, u * 6)),
          k === 1 || k === 3 ? 1 : k === 5 ? 1 - u : 1 - Math.max(0, u - 0.6) / 0.4,
          k,
        ],
        i * 3,
      );
      this.col.set([o.c.r, o.c.g, o.c.b], i * 3);
    }
    for (const n of ['position', 'd', 'k']) this.g.attributes[n].needsUpdate = true;
  }
}
