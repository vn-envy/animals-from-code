// The snacks: small models that lie in front of the animal and can be dragged to its mouth. About one unit across; main.js sizes them.
import * as THREE from 'three';
import { tube } from './world.js';
const C = (c) => new THREE.Color(c),
  TAU = Math.PI * 2,
  V2 = THREE.Vector2,
  V3 = THREE.Vector3,
  R = (a, b) => a + Math.random() * (b - a);
const mat = (c, r = 0.6, o = {}) => new THREE.MeshStandardMaterial({ color: c, roughness: r, envMapIntensity: 0.8, ...o }),
  mesh = (g, m, p, rot, s) => {
    const o = new THREE.Mesh(g, m);
    if (p) o.position.set(...p);
    if (rot) o.rotation.set(...rot);
    if (s) o.scale.set(...[].concat(s, s, s).slice(0, 3));
    o.castShadow = o.receiveShadow = true;
    return o;
  };
const paint = (g, f) => {
  const p = g.attributes.position,
    a = new Float32Array(p.count * 3),
    c = C();
  for (let i = 0; i < p.count; i++) {
    f(c, p.getX(i), p.getY(i), p.getZ(i));
    a.set([c.r, c.g, c.b], i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(a, 3));
  return g;
};
const bend = (g, f) => {
  const p = g.attributes.position,
    v = new V3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    f(v);
    p.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals();
  return g;
};
const leaf = (l, w, m, p, rot) =>
  mesh(
    bend(new THREE.PlaneGeometry(w, l, 4, 8).translate(0, l / 2, 0), (v) => {
      const t = v.y / l;
      v.x *= Math.sin(Math.PI * Math.min(1, Math.pow(Math.max(0, t), 0.8) * 0.97 + 0.03));
      v.z = Math.abs(v.x) * 0.4 - t * t * l * 0.35;
    }),
    m,
    p,
    rot,
  );
const blade = (l, w, c, a, b) =>
  mesh(
    bend(new THREE.PlaneGeometry(w, l, 1, 7).translate(0, l / 2, 0), (v) => {
      const t = v.y / l;
      v.x *= 1 - t * 0.9;
      v.z += t * t * b;
      v.x += t * t * a;
    }),
    mat(c, 0.7, { side: THREE.DoubleSide }),
  );
const G = (...o) => {
  const g = new THREE.Group();
  g.add(...o.flat());
  return g;
};

export const FOOD = {
  apple() {
    const pts = [];
    for (let i = 0; i <= 26; i++) {
      const a = (i / 26) * Math.PI,
        r = 0.46 * Math.sin(a) * (1 + 0.1 * Math.cos(a)),
        y = -0.42 * Math.cos(a) + 0.1 * Math.exp(-(((a - Math.PI) / 0.55) ** 2)) * -1.9 + 0.09 * Math.exp(-((a / 0.4) ** 2));
      pts.push(new V2(Math.max(0.001, r), y));
    }
    const g = paint(new THREE.LatheGeometry(pts, 36), (c, x, y, z) => {
      const n = Math.sin(Math.atan2(z, x) * 13 + y * 3) * 0.5 + 0.5;
      c.set('#b91f22')
        .lerp(C('#e8b23c'), Math.max(0, 0.75 * Math.exp(-(((y - 0.3) / 0.16) ** 2)) - n * 0.3))
        .lerp(C('#7a1016'), n * 0.25);
    });
    return G(
      mesh(g, mat('#fff', 0.28, { vertexColors: true })),
      mesh(
        tube(
          [
            [0, 0.24, 0],
            [0.02, 0.42, 0],
            [0.08, 0.56, 0.02],
          ],
          0.028,
          0.035,
          8,
          6,
        ),
        mat('#5a3a20'),
      ),
      leaf(0.34, 0.2, mat('#5f9a34', 0.5, { side: THREE.DoubleSide }), [0.05, 0.46, 0], [0.4, 0, -1.1]),
    );
  },
  carrot() {
    const g = paint(
        tube(
          [
            [0, 0, 0.55],
            [0.01, 0, 0.2],
            [0, 0.01, -0.2],
            [0.02, 0, -0.62],
          ],
          (t) => 0.19 * (1 - Math.pow(Math.max(0, t), 2.2)) + 0.012,
          0,
          40,
          18,
        ),
        (c, x, y, z) => {
          c.set('#ef7a1c').lerp(C('#c9560e'), Math.max(0, Math.sin(z * 46 + Math.sin(z * 17) * 2)) * 0.45);
        },
      ),
      tops = Array.from({ length: 11 }, (_, i) => {
        const b = blade(R(0.4, 0.62), 0.05, i % 2 ? '#5a9a34' : '#7ab848', R(-0.2, 0.2), R(-0.05, 0.25));
        b.position.set(0, 0, 0.53);
        b.rotation.set(Math.PI / 2 + R(-0.35, 0.35), R(-0.4, 0.4), 0);
        return b;
      });
    const w = G(
      mesh(g, mat('#fff', 0.5, { vertexColors: true })),
      mesh(new THREE.SphereGeometry(0.19, 16, 10), mat('#e06f18', 0.5), [0, 0, 0.54], null, [1, 1, 0.4]),
      tops,
    );
    w.rotation.set(0.12, 1.25, 0.1);
    return G(w);
  },
  grass() {
    return G(
      Array.from({ length: 46 }, (_, i) => {
        const a = R(0, TAU),
          q = R(0, 0.16),
          b = blade(R(0.5, 0.95), 0.045, ['#5f9a2c', '#7fb83c', '#a3cc54', '#4a7f26'][i % 4], R(-0.32, 0.32), R(-0.3, 0.3));
        b.position.set(Math.cos(a) * q, -0.42, Math.sin(a) * q);
        b.rotation.set(R(-0.28, 0.28), a, R(-0.28, 0.28));
        return b;
      }),
      mesh(new THREE.TorusGeometry(0.13, 0.035, 8, 18), mat('#c9b45a', 0.8), [0, -0.14, 0], [Math.PI / 2, 0, 0]),
    );
  },
  greens() {
    const m = mat('#6aa53a', 0.5, { side: THREE.DoubleSide }),
      n = mat('#8cc04e', 0.5, { side: THREE.DoubleSide });
    return G(
      Array.from({ length: 9 }, (_, i) =>
        leaf(R(0.6, 0.9), R(0.24, 0.36), i % 2 ? m : n, [0, -0.35, 0], [R(-0.2, 0.75), (i / 9) * TAU, 0]),
      ),
      mesh(new THREE.SphereGeometry(0.12, 12, 8), mat('#f3c62f', 0.8), [0, 0.34, 0.1], null, [1, 0.55, 1]),
    );
  },
  leaves() {
    const m = ['#4f8a2e', '#6fa83c', '#8cc04e'].map((c) => mat(c, 0.5, { side: THREE.DoubleSide }));
    return G(
      mesh(
        tube(
          [
            [-0.5, -0.2, 0],
            [-0.1, -0.02, 0.04],
            [0.35, 0.12, 0],
            [0.6, 0.26, -0.04],
          ],
          0.035,
          0.014,
          12,
          6,
        ),
        mat('#6b4a2c', 0.9),
      ),
      Array.from({ length: 17 }, (_, i) => {
        const t = i / 16,
          x = -0.28 + t * 0.86;
        return leaf(
          R(0.26, 0.4),
          R(0.12, 0.17),
          m[i % 3],
          [x, -0.1 + t * 0.33, 0],
          [R(-0.8, 0.8), R(-0.4, 0.4), i % 2 ? R(0.7, 1.3) : R(-1.9, -1.2)],
        );
      }),
    );
  },
  bamboo() {
    const g = [];
    for (const [a, b, l] of [
      [0, 0, 1.15],
      [0.35, 0.09, 0.9],
    ]) {
      const s = G(
        [0, 1, 2].map((i) =>
          mesh(new THREE.CylinderGeometry(0.075, 0.078, l / 3 - 0.015, 16), mat('#8fbf4c', 0.38), [0, ((i - 1) * l) / 3, 0]),
        ),
        [0, 1].map((i) =>
          mesh(new THREE.CylinderGeometry(0.088, 0.088, 0.03, 16), mat('#6d9a3a', 0.5), [0, ((i - 0.5) * l) / 3, 0]),
        ),
      );
      s.rotation.set(Math.PI / 2 - 0.2 + a * 0.3, 0, 0.5 + a);
      s.position.set(b, b, 0);
      g.push(s);
    }
    return G(
      g,
      Array.from({ length: 6 }, (_, i) =>
        leaf(
          R(0.42, 0.62),
          0.13,
          mat(i % 2 ? '#7db544' : '#a3d060', 0.5, { side: THREE.DoubleSide }),
          [-0.18, 0.06, 0.18],
          [R(0.4, 1.4), i * 1.1, 0],
        ),
      ),
    );
  },
  banana() {
    const cols = ['#f3cf3a', '#eec02c', '#f7d94e'],
      g = [-0.42, 0, 0.42].map((a, i) => {
        const m = mesh(
          paint(
            tube(
              [
                [-0.42, 0.24, 0],
                [-0.3, -0.02, 0],
                [0, -0.18, 0],
                [0.32, -0.06, 0],
                [0.47, 0.18, 0],
              ],
              (t) => 0.035 + 0.115 * Math.pow(Math.max(0, Math.sin(Math.PI * Math.min(1, t * 0.96 + 0.02))), 0.55),
              0,
              30,
              9,
            ),
            (c, x, y) => c.set(cols[i]).lerp(C('#6b5a22'), Math.max(0, Math.abs(x + 0.02) * 6 - 2.35)),
          ),
          mat('#fff', 0.5, { vertexColors: true }),
        );
        m.position.set(0, 0.1 + Math.abs(a) * 0.05, a * 0.3);
        m.rotation.set(a * 0.9, a * 0.12, 0);
        return m;
      });
    return G(g, mesh(new THREE.SphereGeometry(0.09, 12, 8), mat('#5a4a20', 0.8), [-0.44, 0.36, 0], null, [1, 1, 1.9]));
  },
  meat() {
    const s = new THREE.Shape();
    s.moveTo(-0.46, 0.02);
    s.bezierCurveTo(-0.5, 0.34, -0.1, 0.42, 0.14, 0.34);
    s.bezierCurveTo(0.46, 0.28, 0.58, 0.02, 0.42, -0.18);
    s.bezierCurveTo(0.24, -0.4, -0.08, -0.22, -0.22, -0.3);
    s.bezierCurveTo(-0.42, -0.36, -0.46, -0.16, -0.46, 0.02);
    const K = document.createElement('canvas'),
      n = (K.width = K.height = 256),
      g = K.getContext('2d'),
      q = s.getPoints(30),
      path = (k) => {
        g.beginPath();
        q.forEach((p, i) => g[i ? 'lineTo' : 'moveTo']((p.x * k + 0.5) * n, (0.5 - p.y * k) * n));
        g.closePath();
      };
    g.fillStyle = '#efd9c0';
    g.fillRect(0, 0, n, n);
    path(0.9);
    g.fillStyle = '#a8433c';
    g.fill();
    g.save();
    g.clip();
    for (let i = 0; i < 260; i++) {
      g.strokeStyle = i % 3 ? 'rgba(122,38,34,.30)' : 'rgba(222,140,122,.28)';
      g.lineWidth = R(1, 3);
      const x = R(0, n),
        y = R(0, n);
      g.beginPath();
      g.moveTo(x, y);
      g.quadraticCurveTo(x + R(4, 14), y + R(-6, 6), x + R(14, 34), y + R(-8, 8));
      g.stroke();
    }
    g.strokeStyle = 'rgba(244,220,200,.75)';
    for (let i = 0; i < 9; i++) {
      g.lineWidth = R(1.5, 3.5);
      const x = R(20, n - 40),
        y = R(50, n - 60);
      g.beginPath();
      g.moveTo(x, y);
      g.bezierCurveTo(x + R(10, 26), y + R(-14, 14), x + R(24, 40), y + R(-14, 14), x + R(40, 66), y + R(-18, 18));
      g.stroke();
    }
    g.restore();
    const t = new THREE.CanvasTexture(K);
    t.colorSpace = THREE.SRGBColorSpace;
    const e = new THREE.ExtrudeGeometry(s, {
        depth: 0.13,
        bevelSize: 0.05,
        bevelThickness: 0.05,
        bevelSegments: 5,
        curveSegments: 26,
        UVGenerator: {
          generateTopUV: (G, v, a, b, c) => [a, b, c].map((i) => new V2(v[i * 3] + 0.5, v[i * 3 + 1] + 0.5)),
          generateSideWallUV: () => [0, 1, 2, 3].map(() => new V2(0.02, 0.02)),
        },
      }).translate(0, 0, -0.065),
      m = mesh(e, mat('#fff', 0.42, { map: t }));
    m.rotation.x = -0.95;
    const bone = mesh(new THREE.TorusGeometry(0.075, 0.036, 10, 20), mat('#f3ead8', 0.5), [0.2, 0.13, 0.105]);
    m.add(bone);
    return G(m);
  },
  fish() {
    const g = paint(
        bend(new THREE.SphereGeometry(1, 34, 20), (v) => {
          const t = v.x,
            w = Math.sqrt(Math.max(0, 1 - t * t));
          const k = t < 0 ? 1 - 0.35 * t * t : 1;
          v.x *= 0.52;
          v.y *= 0.21 * k;
          v.z *= 0.1 * k * (0.4 + 0.6 * w);
        }),
        (c, x, y) =>
          c
            .set('#dfe9ee')
            .lerp(C('#3f6f8c'), Math.min(1, Math.max(0, y * 11 + 0.25 + Math.sin(x * 46) * 0.22)))
            .lerp(C('#f3b9a8'), Math.exp(-(((x + 0.28) / 0.07) ** 2)) * 0.35),
      ),
      sh = (pts) => {
        const s = new THREE.Shape();
        s.moveTo(...pts[0]);
        for (const p of pts.slice(1)) p.length > 2 ? s.quadraticCurveTo(...p) : s.lineTo(...p);
        return new THREE.ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: false }).translate(0, 0, -0.006);
      },
      fm = mat('#5f8ca4', 0.4, { side: THREE.DoubleSide }),
      e = (z) => [
        mesh(new THREE.SphereGeometry(0.038, 14, 10), mat('#f6f3dc', 0.2), [-0.37, 0.045, z], null, [1, 1, 0.5]),
        mesh(new THREE.SphereGeometry(0.022, 12, 8), mat('#101418', 0.1), [-0.375, 0.046, z * 1.25], null, [1, 1, 0.5]),
      ];
    return G(
      mesh(g, mat('#fff', 0.22, { vertexColors: true, metalness: 0.25, envMapIntensity: 1.3 })),
      mesh(
        sh([
          [0.46, 0],
          [0.66, 0.1, 0.78, 0.24],
          [0.66, 0.0, 0.78, -0.24],
          [0.62, -0.08, 0.46, 0],
        ]),
        fm,
      ),
      mesh(
        sh([
          [-0.12, 0.18],
          [0.05, 0.38, 0.22, 0.15],
        ]),
        fm,
      ),
      mesh(
        sh([
          [0.02, -0.18],
          [0.12, -0.32, 0.22, -0.14],
        ]),
        fm,
      ),
      e(0.062),
      e(-0.062),
    );
  },
  berries() {
    const L = [];
    for (let i = 0; i < 19; i++) {
      const y = 1 - ((i + 0.5) / 19) * 1.5,
        r = Math.sqrt(Math.max(0, 1 - y * y)),
        a = i * 2.4;
      L.push(
        mesh(new THREE.SphereGeometry(0.13, 16, 12), mat(i % 5 ? '#3b2a63' : '#5a3a86', 0.24), [
          Math.cos(a) * r * 0.27,
          y * 0.27 - 0.02,
          Math.sin(a) * r * 0.27,
        ]),
      );
    }
    return G(
      L,
      [0, 1, 2].map((i) => leaf(0.42, 0.26, mat('#5f9a34', 0.5, { side: THREE.DoubleSide }), [0, 0.24, 0], [0.9, i * 2.1, 0])),
      mesh(
        tube(
          [
            [0, 0.2, 0],
            [0.02, 0.42, 0.02],
            [0.1, 0.56, 0.02],
          ],
          0.02,
          0.02,
          8,
          5,
        ),
        mat('#6b8a34'),
      ),
    );
  },
  biscuit() {
    const s = new THREE.Shape(),
      k = [
        [-0.34, 0.12],
        [0.34, 0.12],
      ];
    s.moveTo(-0.26, -0.1);
    s.lineTo(0.26, -0.1);
    s.bezierCurveTo(0.26, -0.34, 0.56, -0.3, 0.5, -0.02);
    s.bezierCurveTo(0.56, 0.3, 0.26, 0.34, 0.26, 0.1);
    s.lineTo(-0.26, 0.1);
    s.bezierCurveTo(-0.26, 0.34, -0.56, 0.3, -0.5, 0.02);
    s.bezierCurveTo(-0.56, -0.3, -0.26, -0.34, -0.26, -0.1);
    const g = new THREE.ExtrudeGeometry(s, {
      depth: 0.1,
      bevelSize: 0.04,
      bevelThickness: 0.04,
      bevelSegments: 5,
      curveSegments: 14,
    }).translate(0, 0, -0.05);
    paint(g, (c, x, y, z) => {
      const n = Math.sin(x * 61) * Math.sin(y * 53 + x * 20) * 0.5 + 0.5;
      c.set('#c98a48').lerp(C('#8f5a28'), n * 0.5 * (z > 0.05 ? 1 : 0.6));
    });
    const m = mesh(g, mat('#fff', 0.85, { vertexColors: true }));
    m.rotation.x = -0.8;
    const d = k
      .concat([
        [0, 0],
        [-0.14, 0],
        [0.14, 0],
      ])
      .map(([x, y]) => {
        const q = mesh(new THREE.CylinderGeometry(0.022, 0.022, 0.01, 10), mat('#5a3818', 0.9));
        q.rotation.x = Math.PI / 2;
        q.position.set(x > 0.2 || x < -0.2 ? Math.sign(x) * 0.36 : x, 0, 0.088);
        return q;
      });
    m.add(...d);
    return G(m);
  },
  ants() {
    const L = [
      mesh(
        new THREE.CircleGeometry(0.46, 26).scale(0.72, 1, 1).rotateX(-Math.PI / 2 + 0.12),
        mat('#7fb548', 0.55, { side: THREE.DoubleSide }),
        [0, -0.13, 0],
      ),
    ];
    for (let i = 0; i < 11; i++) {
      const a = G(
        [
          [0, 0.05, 0.036],
          [0.075, 0.055, 0.03],
          [-0.09, 0.055, 0.048],
        ].map(([x, y, r], j) =>
          mesh(
            new THREE.SphereGeometry(r, 10, 8),
            mat(j === 2 ? '#2b1712' : '#5a2a1a', 0.25),
            [x, y, 0],
            null,
            j === 2 ? [1.35, 1, 1] : 1,
          ),
        ),
        [-1, 1].flatMap((s) =>
          [-0.04, 0, 0.04].map((x) =>
            mesh(
              tube(
                [
                  [x, 0.05, 0],
                  [x * 1.6, 0.075, s * 0.05],
                  [x * 2.2, 0, s * 0.1],
                ],
                0.006,
                0.004,
                4,
                4,
              ),
              mat('#3a1c12'),
            ),
          ),
        ),
      );
      a.position.set(R(-0.18, 0.18), -0.1 + R(0, 0.02), R(-0.34, 0.36));
      a.rotation.y = R(0, 6);
      a.scale.setScalar(1.25);
      a.userData.ant = R(0, 6);
      L.push(a);
    }
    const g = G(L);
    g.userData.tick = (t) => {
      for (const a of L)
        if (a.userData.ant !== undefined) {
          a.position.x += Math.cos(-a.rotation.y) * 0.0009;
          a.rotation.y += Math.sin(t * 3 + a.userData.ant) * 0.05;
          if (Math.hypot(a.position.x / 0.2, a.position.z / 0.4) > 1) a.rotation.y = Math.atan2(a.position.z, -a.position.x);
        }
    };
    return g;
  },
  worm() {
    const g = tube(
      [
        [-0.5, -0.08, 0.1],
        [-0.28, 0.12, -0.04],
        [0, -0.04, 0.06],
        [0.26, 0.12, -0.06],
        [0.5, -0.04, 0.04],
      ],
      (t) =>
        0.07 * Math.pow(Math.max(0, Math.sin(Math.PI * Math.min(1, t * 0.94 + 0.03))), 0.35) * (1 + 0.09 * Math.sin(t * 150)),
      0,
      110,
      12,
    );
    return G(
      mesh(
        paint(g, (c, x) => c.set('#d98a86').lerp(C('#b8605e'), Math.exp(-(((x - 0.16) / 0.07) ** 2)))),
        mat('#fff', 0.24, { vertexColors: true }),
      ),
    );
  },
  seagrass() {
    const g = FOOD.grass();
    g.children.forEach((b, i) => {
      if (b.material) b.material.color.set(i === 46 ? '#8fae4a' : ['#3f8a4a', '#5aa45a', '#7cc06a', '#2f7440'][i % 4]);
    });
    return g;
  },
  shrimp() {
    const L = [];
    for (let i = 0; i < 8; i++) {
      const a = -0.5 + i * 0.43,
        r = 0.3;
      L.push(
        mesh(
          new THREE.SphereGeometry(0.155 - i * 0.011, 16, 12),
          mat(i % 2 ? '#f08a62' : '#f7ab84', 0.3),
          [Math.cos(a) * r - 0.02, Math.sin(a) * r - 0.06, 0],
          [0, 0, a],
          [0.72, 1, 0.8],
        ),
      );
    }
    const e = [-1, 1].flatMap((s) => [
        mesh(new THREE.SphereGeometry(0.034, 10, 8), mat('#15110f', 0.1), [0.32, -0.1, s * 0.1]),
        mesh(
          tube(
            [
              [0.3, -0.2, s * 0.05],
              [0.55, -0.1, s * 0.14],
              [0.62, 0.24, s * 0.24],
            ],
            0.011,
            0.005,
            10,
            4,
          ),
          mat('#e0724a'),
        ),
      ]),
      legs = [0, 1, 2, 3].flatMap((i) =>
        [-1, 1].map((s) =>
          mesh(
            tube(
              [
                [0.14 - i * 0.07, 0.02 + i * 0.02, s * 0.06],
                [0.05 - i * 0.07, -0.1, s * 0.1],
              ],
              0.014,
              0.007,
              4,
              4,
            ),
            mat('#e88a66'),
          ),
        ),
      );
    return G(
      L,
      e,
      legs,
      [-0.4, 0, 0.4].map((a) => leaf(0.22, 0.13, mat('#ef7f58', 0.4, { side: THREE.DoubleSide }), [-0.3, -0.12, 0], [a, 0, 2.5])),
    );
  },
  crab() {
    const m = mat('#c8452a', 0.34),
      d = mat('#e87a50', 0.4),
      L = [
        mesh(new THREE.SphereGeometry(0.3, 26, 16), m, [0, 0.02, 0], null, [1.25, 0.52, 0.9]),
        mesh(new THREE.SphereGeometry(0.28, 20, 12), mat('#f3d2b0', 0.6), [0, -0.03, 0], null, [1.2, 0.4, 0.86]),
      ];
    for (const s of [-1, 1]) {
      for (let i = 0; i < 4; i++) {
        const z = -0.16 + i * 0.1;
        L.push(
          mesh(
            tube(
              [
                [s * 0.28, 0, z],
                [s * 0.48, 0.14, z * 1.5],
                [s * 0.62, -0.16, z * 1.9],
              ],
              0.032,
              0.01,
              10,
              6,
            ),
            d,
          ),
        );
      }
      L.push(
        mesh(
          tube(
            [
              [s * 0.26, 0.02, 0.18],
              [s * 0.42, 0.08, 0.34],
              [s * 0.34, 0.1, 0.48],
            ],
            0.045,
            0.05,
            8,
            8,
          ),
          m,
        ),
        mesh(new THREE.SphereGeometry(0.12, 16, 12), m, [s * 0.3, 0.12, 0.54], [0, s * -0.5, 0], [0.8, 0.7, 1.3]),
        mesh(new THREE.ConeGeometry(0.045, 0.2, 10), d, [s * 0.24, 0.14, 0.7], [1.4, 0, s * 0.35]),
        mesh(new THREE.ConeGeometry(0.036, 0.17, 10), d, [s * 0.33, 0.12, 0.7], [1.4, 0, s * -0.2]),
        mesh(
          tube(
            [
              [s * 0.09, 0.1, 0.22],
              [s * 0.1, 0.24, 0.26],
            ],
            0.016,
            0.016,
            3,
            6,
          ),
          m,
        ),
        mesh(new THREE.SphereGeometry(0.034, 12, 8), mat('#120d0b', 0.08), [s * 0.1, 0.26, 0.265]),
      );
    }
    const g = G(L);
    g.userData.tick = (t) => {
      g.children[0].position.y = 0.02 + Math.sin(t * 5) * 0.008;
    };
    return g;
  },
  krill() {
    return cloud(26, 'krill');
  },
  plankton() {
    return cloud(46, 'dot');
  },
};
// a drifting cloud of tiny food
function cloud(n, kind) {
  const L = [],
    ms =
      kind === 'krill'
        ? [mat('#f07a5a', 0.3), mat('#f7a684', 0.3)]
        : ['#d8ff8a', '#8affd0', '#fff0a0', '#a8e8ff'].map((c) => mat(c, 0.3, { emissive: c, emissiveIntensity: 0.45 })),
    gk = tube(
      [
        [-0.1, 0.02, 0],
        [-0.03, 0.035, 0],
        [0.05, 0.02, 0],
        [0.1, -0.03, 0],
      ],
      (t) => 0.02 * Math.sin(Math.PI * Math.min(1, t * 0.8 + 0.18)),
      0,
      10,
      7,
    ),
    gd = new THREE.SphereGeometry(0.026, 9, 7);
  for (let i = 0; i < n; i++) {
    const a = R(0, TAU),
      b = Math.acos(R(-1, 1)),
      q = Math.cbrt(R(0.05, 1)) * 0.5,
      m = mesh(
        kind === 'krill' ? gk : gd,
        ms[i % ms.length],
        [Math.sin(b) * Math.cos(a) * q, Math.cos(b) * q * 0.75, Math.sin(b) * Math.sin(a) * q],
        [R(0, 6), R(0, 6), 0],
        kind === 'krill' ? R(1, 1.6) : R(0.7, 1.7),
      );
    m.castShadow = false;
    m.userData = { p: m.position.clone(), s: R(0, 6) };
    L.push(m);
  }
  const g = G(L);
  g.userData.tick = (t) => {
    for (const m of L) {
      const { p, s } = m.userData;
      m.position.set(
        p.x + Math.sin(t * 1.3 + s) * 0.05,
        p.y + Math.sin(t * 1.7 + s * 2) * 0.04,
        p.z + Math.cos(t * 1.1 + s) * 0.05,
      );
      if (kind === 'krill') m.rotation.z = Math.sin(t * 9 + s) * 0.3;
    }
  };
  return g;
}
export const CRUMB = {
  apple: '#f6eec8',
  carrot: '#f08a2c',
  grass: '#8fc04c',
  greens: '#7ab848',
  leaves: '#7ab848',
  bamboo: '#a3d060',
  banana: '#f6e9b0',
  meat: '#b8343a',
  fish: '#c9dbe4',
  berries: '#5a3a86',
  biscuit: '#c98a48',
  ants: '#5a2a1a',
  worm: '#d98a86',
  seagrass: '#6ab45c',
  shrimp: '#f7ab84',
  crab: '#e87a50',
  krill: '#f7a684',
  plankton: '#d8ff8a',
};
export const DRY = new Set(['apple', 'carrot', 'bamboo', 'biscuit']);
