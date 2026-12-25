// Loads a sculpted animal (animals/*.txt: the mesh and skeleton, packed as base64) and dresses it: skin, fur shells, eyes, horns, whiskers.
import * as THREE from 'three';

const V3 = THREE.Vector3;
let noiseTex;

// A small tiling block of random values. One read gives both the hair strands and the skin grain.
function noise3D() {
  if (noiseTex) return noiseTex;
  const n = 64,
    a = new Uint8Array(n * n * n);
  let s = 12345;
  for (let i = 0; i < a.length; i++) {
    s = (s * 1664525 + 1013904223) >>> 0;
    a[i] = s >>> 24;
  }
  noiseTex = new THREE.Data3DTexture(a, n, n, n);
  noiseTex.format = THREE.RedFormat;
  noiseTex.type = THREE.UnsignedByteType;
  noiseTex.wrapS = noiseTex.wrapT = noiseTex.wrapR = THREE.RepeatWrapping;
  noiseTex.minFilter = noiseTex.magFilter = THREE.LinearFilter;
  noiseTex.unpackAlignment = 1;
  noiseTex.needsUpdate = true;
  return noiseTex;
}

const col = (c) => new THREE.Color(c);

function parse(buf) {
  const dv = new DataView(buf),
    jl = dv.getUint32(4, true);
  const head = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 8, jl)));
  let o = 8 + jl;
  const N = head.verts,
    take = (T, n) => {
      const a = new T(buf, o, n);
      o += a.byteLength;
      return a;
    };
  const spread = (q, n) => {
    const p = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) p[i * 3 + k] = (q[i * 4 + k] / 65535) * head.scale + head.lo[k];
    return p;
  };
  const q = take(Uint16Array, N * 4),
    nr = take(Int8Array, N * 4),
    cb = take(Int8Array, N * 4),
    si = take(Uint8Array, N * 4),
    sw = take(Uint8Array, N * 4),
    cl = take(Uint8Array, N * 4),
    ex = take(Uint8Array, N * 4);
  let hair = null;
  if (head.info.hair) {
    const n = head.info.hair.n;
    hair = {
      n,
      p: spread(take(Uint16Array, n * 4), n),
      d: take(Int8Array, n * 4),
      si: take(Uint8Array, n * 4),
      sw: take(Uint8Array, n * 4),
      c: take(Uint8Array, n * 4),
      g: take(Uint8Array, n * 4),
      len: head.info.hair.len,
      w: head.info.hair.w,
    };
  }
  const idx = take(Uint16Array, head.tris * 3),
    ao = new Uint8Array(N);
  for (let i = 0; i < N; i++) {
    ao[i] = q[i * 4 + 3] >> 8;
    ex[i * 4 + 3] = Math.max(0, nr[i * 4 + 3]) * 2;
  }
  const attrs = {
    position: new THREE.BufferAttribute(spread(q, N), 3),
    normal: new THREE.BufferAttribute(nr, 4, true),
    aComb: new THREE.BufferAttribute(cb, 4, true), // which way hair lies; w: wetness
    skinIndex: new THREE.BufferAttribute(si, 4),
    skinWeight: new THREE.BufferAttribute(sw, 4, true),
    aCol: new THREE.BufferAttribute(cl, 4, true),
    aExt: new THREE.BufferAttribute(ex, 4, true),
    aAO: new THREE.BufferAttribute(ao, 1, true), // paint + pattern; fur, thinness, spare, wrinkles
  };
  return { head, attrs, hair, index: new THREE.BufferAttribute(idx, 1) };
}

const VERT_DECL = `
attribute vec4 aCol; attribute vec4 aComb; attribute vec4 aExt; attribute float aAO;
#ifdef SHELLS
attribute float aShell; varying float vShell; uniform float uFur; uniform vec3 uWind;
#endif
varying vec4 vCol; varying vec3 vBind; varying vec4 vExt; varying vec3 vComb; varying vec3 vCombB; varying vec3 vSkin;
`;
const VERT_BODY = `
vCol = vec4(pow(aCol.rgb, vec3(2.2)), aCol.a); vBind = position; vExt = vec4(aExt.x, aExt.y, aExt.z, aAO); vCombB = aComb.xyz; vSkin = vec3(aExt.w, aComb.w, 0.);
#ifdef SHELLS
  vShell = aShell; float len = uFur * aExt.x;
  transformed += normalize(normal.xyz) * len * aShell * (1.0 - .42 * aShell) + (aComb.xyz * .95 + uWind * aShell) * len * pow(aShell, 1.3);
#endif
`;
const FRAG_DECL = `
precision highp sampler3D;
uniform sampler3D uNoise; uniform vec3 cSecond; uniform float uEdge, uGrain, uDeep, uClump, uSpec, uTime, uTint; uniform vec3 uRim, uSpecCol, cTint;
varying vec4 vCol; varying vec3 vBind; varying vec4 vExt; varying vec3 vComb; varying vec3 vCombB; varying vec3 vSkin;
#ifdef SHELLS
varying float vShell;
#endif
float N3(vec3 p) { return texture(uNoise, p).r; }
// hairs are drawn as short streaks: a random field averaged along the direction the hair lies
float streak(vec3 p, vec3 d) { return ((N3(p - d * 1.8) + N3(p - d * .6) + N3(p + d * .6) + N3(p + d * 1.8)) * .25 - .5) * 1.75 + .5; }
`;

function dress(mat, kind, look, shared, shells) {
  const u = {
    uNoise: { value: noise3D() },
    cSecond: { value: col(look.second || '#000') },
    uEdge: { value: look.edge || 0.2 },
    uDeep: { value: look.deep || 0.5 },
    uClump: { value: look.clump ?? 0.55 },
    uGrain: { value: (look.grain || 300) / 64 },
    uSpec: { value: look.spec ?? 0.6 },
    uSpecCol: { value: col(look.specCol || '#fff1d8') },
    uFur: shared.fur,
    uWind: shared.wind,
    uRim: shared.rim,
    uTint: shared.tint,
    cTint: shared.tintCol,
    uTime: shared.time,
    ...shared.water,
  };
  mat.defines = Object.assign(
    mat.defines || {},
    shells ? { SHELLS: 1 } : {},
    look.hide ? { HIDE: look.hide.toFixed(2) } : {},
    look.feather ? { FEATHER: 1 } : {},
    shared.wet ? { WET: 1 } : {},
  );
  mat.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, u);
    s.vertexShader = s.vertexShader
      .replace('#include <common>', '#include <common>\n' + VERT_DECL + 'varying vec3 vWorldP;')
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = normalize(normal.xyz);')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\n' + VERT_BODY)
      .replace(
        '#include <skinnormal_vertex>',
        '#include <skinnormal_vertex>\n#ifdef USE_SKINNING\n vComb = normalize((modelViewMatrix * vec4((skinMatrix * vec4(aComb.xyz, 0.)).xyz, 0.)).xyz + 1e-5);\n#else\n vComb = aComb.xyz;\n#endif',
      )
      .replace('#include <project_vertex>', '#include <project_vertex>\n vWorldP = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader
      .replace('#include <common>', '#include <common>\n' + FRAG_DECL + 'varying vec3 vWorldP;' + (shared.wet ? WATER_DECL : ''))
      .replace(
        '#include <color_fragment>',
        `
        vec3 pB = vBind * uGrain, cB = normalize(vCombB + 1e-4) / 64.;
        float n1 = N3(vBind * .23) - .5, n2 = N3(vBind * .9 + .37) - .5;
        #ifdef SHELLS
          float hair = streak(pB, cB), clump = N3(vBind * uGrain * .11 + .3);
        #else
          float hair = N3(pB), clump = .5;
        #endif
        vec3 c = vCol.rgb;
        c = mix(c, cSecond, smoothstep(.5 - uEdge, .5 + uEdge, vCol.a + (hair - .5) * uEdge * 1.1 + n2 * uEdge * .5) * step(.02, vCol.a));
        c *= 1. + n1 * .14 + n2 * .10;
        c = mix(c, cTint * (.75 + n2 * .7 + hair * .3), uTint * (1. - vSkin.y * .5));
        float ao = mix(.30, 1., vExt.w);
        #ifdef SHELLS
          float strand = clamp((hair - .5) * 1.5 + .5 + (clump - .5) * uClump, 0., 1.);
          float cut = strand - mix(.06, .90, vShell), w = max(fwidth(hair) * 1.3, .025), a = smoothstep(-w, w, cut);
          if (a < .32 || vExt.x < .03) discard;
          diffuseColor.a = a; c *= 1. + (hair - .5) * .55 * (1. - uDeep) + (clump - .5) * .4 * uClump;
          c *= mix(uDeep, 1.10, pow(vShell, .75)) * mix(.72, 1., ao);
        #else
          c *= ao * mix(1., uDeep * .9, step(.03, vExt.x) * smoothstep(.03, .3, vExt.x));
          #ifndef HIDE
          c *= 1. + (hair - .5) * .10;
          #endif
        #endif
        diffuseColor.rgb = c;`,
      )
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = mix(roughness, .24, clamp(vSkin.y, 0., 1.));')
      .replace(
        '#include <normal_fragment_maps>',
        `
        #ifdef HIDE
          // folds and creases: bend the normal by the slope of layered noise
          { vec3 pw = vBind * vec3(1., 1.5, 1.) * HIDE; float e = .008;
          #define HN(p) (abs(N3((p) * .34) - .5) * 1.5 + abs(N3((p) * .95 + .2) - .5) * .9 + abs(N3((p) * 2.3 + .1) - .5) * .5)
          float h0 = HN(pw); vec3 g = vec3(HN(pw + vec3(e,0,0)), HN(pw + vec3(0,e,0)), HN(pw + vec3(0,0,e))) - h0;
          vec3 gv = (viewMatrix * vec4(g, 0.)).xyz; normal = normalize(normal - (gv - dot(gv, normal) * normal) * 1.05 * vSkin.x);
          diffuseColor.rgb *= mix(1., mix(.70, 1.10, smoothstep(.05, .75, h0)), vSkin.x); }
        #endif
        #ifdef SHELLS
          normal = normalize(normal + vComb * .22 + (hair - .5) * .30);
        #endif`,
      )
      .replace(
        '#include <opaque_fragment>',
        `
        vec3 Vv = normalize(vViewPosition), Lv = directionalLights[0].direction; float nv = clamp(dot(Vv, normal), 0., 1.);
        #ifdef SHELLS
          // two bands of shine along each hair
          vec3 Th = normalize(vComb * (.55 + vShell) + normal * (1. - .7 * vShell)), Hh = normalize(Lv + Vv); float th1 = dot(normalize(Th + normal * (hair - .5) * .5), Hh), th2 = dot(normalize(Th - normal * .22), Hh);
          vec3 lit = reflectedLight.directDiffuse / max(diffuseColor.rgb, vec3(.03));
          outgoingLight += lit * vShell * uSpec * (uSpecCol * .13 * pow(max(1. - th1 * th1, 0.), 34.) + diffuseColor.rgb * .75 * pow(max(1. - th2 * th2, 0.), 9.));
        #endif
        // light coming through ears, fins and nostrils
        outgoingLight += diffuseColor.rgb * vec3(1.25, .55, .42) * directionalLights[0].color * vExt.y * (max(-dot(normal, Lv), 0.) * .42 + pow(max(dot(-Vv, Lv), 0.), 3.) * .5);
        outgoingLight += diffuseColor.rgb * uRim * pow(1. - nv, 3.);
        #ifdef WET
          outgoingLight = underwater(outgoingLight, vWorldP, normal, vViewPosition);
        #endif
        #include <opaque_fragment>`,
      );
  };
  mat.customProgramCacheKey = () => [shells ? 'F' : 'S', look.hide || 0, shared.wet ? 1 : 0].join('/');
  return mat;
}

// Under the sea: rippling light from above, and distance fading to blue. Shared by animals, sand and coral.
export const WATER_DECL = `
uniform float wTime; uniform vec3 wDeep; uniform float wFog, wCaus, wNear;
float ripple(vec2 p) { float t = wTime * .55; mat2 m = mat2(.8, -.6, .6, .8); float v = 1.; for (int i = 0; i < 3; i++) { p = m * p * 1.35 + vec2(t * .31, -t * .22); vec2 q = p + vec2(sin(p.y * 1.7 + t), cos(p.x * 1.6 - t * 1.1)); v = min(v, abs(sin(q.x * 1.5) + cos(q.y * 1.5)) * .5); } return pow(1. - v, 7.); }
vec3 underwater(vec3 c, vec3 wp, vec3 n, vec3 vp) { float upN = clamp((vec4(n, 0.) * viewMatrix).y * .8 + .35, 0., 1.); c *= 1. + ripple(wp.xz * 2.1 + wp.y * .6) * wCaus * upN; float f = 1. - exp(-max(length(vp) - wNear, 0.) * wFog); return mix(c * vec3(.93, 1., 1.02), wDeep, f); }
`;

// Long hair: every strand is a thin tapering ribbon that hangs from its root and sways.
function growHair(h, look, shared, segs = 5) {
  const n = h.n,
    V = segs * 2 + 1,
    pos = new Float32Array(n * V * 3),
    dir = new Float32Array(n * V * 3),
    a = new Float32Array(n * V * 4),
    si = new Uint8Array(n * V * 4),
    sw = new Uint8Array(n * V * 4),
    c = new Uint8Array(n * V * 4),
    idx = [];
  for (let i = 0; i < n; i++) {
    const L = (h.d[i * 4 + 3] / 127) * h.len,
      W = (h.c[i * 4 + 3] / 255) * h.w,
      g = h.g[i * 4] / 255;
    for (let k = 0; k < V; k++) {
      const o = i * V + k,
        t = Math.min(1, (k >> 1) / segs),
        side = k === V - 1 ? 0 : k & 1 ? 1 : -1;
      for (let j = 0; j < 3; j++) {
        pos[o * 3 + j] = h.p[i * 3 + j];
        dir[o * 3 + j] = (h.d[i * 4 + j] / 127) * L;
      }
      a.set([t, side * W * (1 - t * t * 0.85), g * L, (i * 0.618) % 1], o * 4);
      for (let j = 0; j < 4; j++) {
        si[o * 4 + j] = h.si[i * 4 + j];
        sw[o * 4 + j] = h.sw[i * 4 + j];
        c[o * 4 + j] = h.c[i * 4 + j];
      }
    }
    const q = i * V;
    for (let s = 0; s < segs - 1; s++)
      idx.push(q + s * 2, q + s * 2 + 1, q + s * 2 + 2, q + s * 2 + 1, q + s * 2 + 3, q + s * 2 + 2);
    idx.push(q + segs * 2 - 2, q + segs * 2 - 1, q + segs * 2);
  }
  const G = new THREE.BufferGeometry();
  G.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  G.setAttribute('normal', new THREE.BufferAttribute(dir, 3));
  G.setAttribute('aH', new THREE.BufferAttribute(a, 4));
  G.setAttribute('aCol', new THREE.BufferAttribute(c, 4, true));
  G.setAttribute('skinIndex', new THREE.BufferAttribute(si, 4));
  G.setAttribute('skinWeight', new THREE.BufferAttribute(sw, 4, true));
  G.setIndex(idx);
  const m = new THREE.MeshLambertMaterial({ side: THREE.DoubleSide });
  m.defines = shared.wet ? { WET: 1 } : {};
  m.onBeforeCompile = (s) => {
    Object.assign(s.uniforms, {
      uTime: shared.time,
      uWind: shared.wind,
      uSway: { value: look.sway ?? 0.06 },
      uRim: shared.rim,
      ...shared.water,
    });
    s.vertexShader = s.vertexShader
      .replace(
        '#include <common>',
        '#include <common>\nattribute vec4 aH; attribute vec4 aCol; uniform float uTime, uSway; uniform vec3 uWind; varying vec4 vC; varying vec3 vT; varying vec3 vWorldP;',
      )
      .replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(0., 1., 0.);')
      .replace('#include <begin_vertex>', 'vec3 transformed = position;')
      .replace(
        '#include <skinning_vertex>',
        `
        vec4 r4 = bindMatrix * vec4(position, 1.); mat4 bm = boneMatX * skinWeight.x + boneMatY * skinWeight.y + boneMatZ * skinWeight.z + boneMatW * skinWeight.w; vec3 rp = (bindMatrixInverse * (bm * r4)).xyz, dr = (bindMatrixInverse * (bm * vec4(normal, 0.))).xyz;
        float t = aH.x, L = length(normal); vec3 sw = vec3(sin(uTime * 1.7 + aH.w * 6. + rp.y * 3.), 0., cos(uTime * 1.3 + aH.w * 5. + rp.x * 3.)) * uSway * L + uWind * L * .5;
        vec3 p1 = rp + dr * t + vec3(0., -aH.z, 0.) * t * t + sw * t * t, tg = normalize(dr + vec3(0., -2. * aH.z, 0.) * t + sw * 2. * t + 1e-5);
        vec3 toEye = normalize((inverse(modelMatrix) * vec4(cameraPosition, 1.)).xyz - p1), sd = normalize(cross(tg, toEye) + 1e-5); transformed = p1 + sd * aH.y;
        vT = normalize((modelViewMatrix * vec4(tg, 0.)).xyz); vNormal = normalize((modelViewMatrix * vec4(normalize(toEye * .55 + normalize(dr) * .6 + vec3(0., .35, 0.)), 0.)).xyz); vC = vec4(pow(aCol.rgb, vec3(2.2)) * mix(.42, 1.12, pow(t, .6)) * (.85 + aH.w * .3), t);`,
      )
      .replace('#include <project_vertex>', '#include <project_vertex>\n vWorldP = (modelMatrix * vec4(transformed, 1.)).xyz;');
    s.fragmentShader = s.fragmentShader
      .replace(
        '#include <common>',
        '#include <common>\nvarying vec4 vC; varying vec3 vT; varying vec3 vWorldP; uniform vec3 uRim;' +
          (shared.wet ? WATER_DECL : ''),
      )
      .replace('#include <color_fragment>', 'diffuseColor.rgb = vC.rgb;')
      .replace('#include <normal_fragment_begin>', 'vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;')
      .replace(
        '#include <opaque_fragment>',
        `vec3 Vv = normalize(vViewPosition), Hh = normalize(directionalLights[0].direction + Vv); float th = dot(normalize(vT), Hh); vec3 lit = reflectedLight.directDiffuse / max(diffuseColor.rgb, vec3(.03)); outgoingLight += lit * (vec3(1., .94, .82) * .10 * pow(max(1. - th * th, 0.), 40.) + diffuseColor.rgb * .6 * pow(max(1. - th * th, 0.), 10.)); outgoingLight += diffuseColor.rgb * uRim * .35;
        #ifdef WET
        outgoingLight = underwater(outgoingLight, vWorldP, normal, vViewPosition);
        #endif
        #include <opaque_fragment>`,
      );
  };
  m.customProgramCacheKey = () => 'H' + (shared.wet ? 1 : 0);
  const mesh = new THREE.SkinnedMesh(G, m);
  mesh.frustumCulled = false;
  mesh.receiveShadow = true;
  return mesh;
}

const EYE_VERT = `varying vec3 vP; varying vec3 vN; varying vec3 vV; varying vec3 vVo; varying vec3 vWorldP; void main(){ vP = normalize(position); vN = normalize(normalMatrix * normal); vec4 m = modelViewMatrix * vec4(position,1.); vV = -m.xyz; vVo = (inverse(modelViewMatrix) * vec4(0.,0.,0.,1.)).xyz - position; vWorldP = (modelMatrix * vec4(position, 1.)).xyz; gl_Position = projectionMatrix * m; }`;
const EYE_FRAG = `
uniform vec3 iris, iris2, white, skyC, groundC; uniform float pupil, open, bright, size; varying vec3 vP; varying vec3 vN; varying vec3 vV; varying vec3 vVo; varying vec3 vWorldP;
float h(float x){ return fract(sin(x * 91.7) * 4375.5); }
float hh(float x){ float i = floor(x), f = fract(x); f = f * f * (3. - 2. * f); return mix(h(i), h(i + 1.), f); }
void main(){
  vec3 V = normalize(vV), N = normalize(vN), vo = normalize(vVo), P = normalize(vP);
  // the iris sits a little way behind the clear front of the eye
  vec2 q = P.xy - vo.xy / max(vo.z + .35, .35) * .13 * smoothstep(.2, .9, P.z); if (P.z < 0.) q = normalize(P.xy + 1e-4) * 1.4;
  float r = length(q) / size, a = atan(q.y, q.x);
  float fib = hh(a * 11.) * .5 + hh(a * 27. + 3.) * .3 + hh(a * 61. + r * 3.) * .2;
  vec3 ir = mix(iris2, iris, smoothstep(.25, .80, r + (fib - .5) * .35)) * (.55 + .9 * fib); ir *= 1. - .85 * smoothstep(.80, 1.02, r); ir *= .75 + .7 * smoothstep(.5, -.7, q.y / size);
  vec2 pp = q / size; float pr;
  if (pupil < .5) pr = length(pp) / mix(.42, .66, open);
  else if (pupil < 1.5) pr = length(pp / vec2(.78, mix(.34, .50, open)));
  else if (pupil < 2.5) pr = length(pp / vec2(mix(.10, .52, open), .74));
  else pr = max(abs(pp.x) / .72, abs(pp.y + .12 * cos(pp.x * 3.)) / mix(.13, .30, open));
  vec3 c = mix(vec3(.006, .005, .006), ir, smoothstep(.90, 1.10, pr));
  c = mix(c, white * (.62 + .18 * P.y), smoothstep(1.02, 1.16, r));
  float lid = smoothstep(-.45, .72, N.y); c *= mix(1.12, .42, lid) * bright;
  // what a wet eye mirrors: sky above, ground below, and the sun's soft window
  vec3 R = reflect(-V, N); float f = .035 + .75 * pow(1. - max(dot(N, V), 0.), 4.5); vec3 env = mix(groundC, skyC, smoothstep(-.12, .30, R.y)); c = mix(c, env, clamp(f, 0., .6)) ;
  float win = smoothstep(.930, .962, dot(R, normalize(vec3(-.46, .60, .66)))); float fill = smoothstep(.90, 1., dot(R, normalize(vec3(.55, -.10, .82)))) * .10;
  win = max(win, smoothstep(.972, .984, dot(P, normalize(vec3(-.24, .36, .88)))) * .8);
  c += vec3(1., .985, .95) * (win * .92 + fill);
  gl_FragColor = vec4(c, 1.);
  #ifdef WET
  float ff = 1. - exp(-max(length(vV) - wNear, 0.) * wFog); gl_FragColor.rgb = mix(gl_FragColor.rgb, wDeep, ff);
  #endif
  #include <colorspace_fragment>
}`;

function eyeFrame(dir) {
  const z = new V3(...dir).normalize(),
    x = new V3(0, 1, 0).cross(z).normalize(),
    y = z.clone().cross(x);
  return new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().makeBasis(x, y, z));
}

// a curved cone along a list of points
function taper(path, r0, r1, seg = 14, rad = 9) {
  const c = new THREE.CatmullRomCurve3(path.map((p) => new V3(...p))),
    g = new THREE.TubeGeometry(c, seg, 1, rad, false),
    p = g.attributes.position;
  for (let i = 0; i <= seg; i++) {
    const q = c.getPointAt(i / seg),
      r = r0 + (r1 - r0) * Math.pow(i / seg, 0.9);
    for (let j = 0; j <= rad; j++) {
      const k = i * (rad + 1) + j;
      p.setXYZ(k, q.x + (p.getX(k) - q.x) * r, q.y + (p.getY(k) - q.y) * r, q.z + (p.getZ(k) - q.z) * r);
    }
  }
  g.computeVertexNormals();
  return g;
}

export async function loadCreature(kind, url, shells = 14, water = null) {
  const res = await fetch(url);
  if (!res.ok) throw new Error('model ' + res.status);
  const buf = Uint8Array.from(atob((await res.text()).trim()), (c) => c.charCodeAt(0)).buffer,
    { head, attrs, hair, index } = parse(buf),
    look = head.info.look;
  const bones = {},
    list = [];
  for (const [name, parent, pos] of head.bones) {
    const b = new THREE.Bone();
    b.name = name;
    b.userData.bind = new V3(...pos);
    const p = bones[parent];
    b.position.copy(b.userData.bind);
    if (p) {
      b.position.sub(p.userData.bind);
      p.add(b);
    }
    b.userData.rest = b.position.clone();
    bones[name] = b;
    list.push(b);
  }
  const group = new THREE.Group();
  group.add(list[0]);
  group.updateMatrixWorld(true);
  const skeleton = new THREE.Skeleton(list),
    junk = [];
  const shared = {
    fur: { value: head.info.fur || 0 },
    wind: { value: new V3() },
    rim: { value: new THREE.Color(0.5, 0.5, 0.5) },
    tint: { value: 0 },
    tintCol: { value: new THREE.Color() },
    time: { value: 0 },
    wet: !!water,
    water: water || {},
  };

  const geo = new THREE.BufferGeometry();
  for (const k in attrs) geo.setAttribute(k, attrs[k]);
  geo.setIndex(index);
  const skin = new THREE.SkinnedMesh(
    geo,
    dress(
      new THREE.MeshStandardMaterial({ roughness: look.rough ?? 0.8, metalness: 0, envMapIntensity: look.env ?? 0.55 }),
      kind,
      look,
      shared,
      false,
    ),
  );
  skin.castShadow = true;
  skin.receiveShadow = true;
  skin.frustumCulled = false;
  group.add(skin);
  skin.bind(skeleton, new THREE.Matrix4());
  junk.push(geo, skin.material);

  let fur = null,
    mane = null;
  if (head.info.fur) {
    const fg = new THREE.InstancedBufferGeometry();
    for (const k in attrs) fg.setAttribute(k, attrs[k]);
    fg.setIndex(index);
    const layers = new Float32Array(28);
    fg.setAttribute('aShell', new THREE.InstancedBufferAttribute(layers, 1));
    fur = new THREE.SkinnedMesh(
      fg,
      dress(
        new THREE.MeshLambertMaterial({
          alphaToCoverage: true,
          blending: THREE.CustomBlending,
          blendSrc: THREE.OneFactor,
          blendDst: THREE.ZeroFactor,
          blendSrcAlpha: THREE.ZeroFactor,
          blendDstAlpha: THREE.OneFactor,
        }),
        kind,
        look,
        shared,
        true,
      ),
    );
    fur.setShells = (n) => {
      n = Math.max(5, Math.round(n * (look.shells || 1) * Math.min(1, Math.max(0.6, head.info.fur / 0.03))));
      for (let i = 0; i < 28; i++) layers[i] = (i + 1) / n;
      fg.attributes.aShell.needsUpdate = true;
      fg.instanceCount = Math.min(28, n);
    };
    fur.setShells(shells);
    fur.receiveShadow = true;
    fur.frustumCulled = false;
    group.add(fur);
    fur.bind(skeleton, new THREE.Matrix4());
    junk.push(fg, fur.material);
  }
  if (hair) {
    mane = growHair(hair, look, shared);
    group.add(mane);
    mane.bind(skeleton, new THREE.Matrix4());
    junk.push(mane.geometry, mane.material);
  }

  const at = (bone, obj, pos) => {
    obj.position.set(...pos).sub(bones[bone].userData.bind);
    bones[bone].add(obj);
    return obj;
  };
  const matOf = (R) => {
    R = R.flat();
    return new THREE.Matrix4().set(R[0], R[1], R[2], 0, R[3], R[4], R[5], 0, R[6], R[7], R[8], 0, 0, 0, 0, 1);
  };
  const eyes = [],
    lids = [],
    extras = {},
    mats = {};
  const std = (c, r = 0.6, o = {}) => {
    const k = c + r + JSON.stringify(o);
    if (mats[k]) return mats[k];
    const m = (mats[k] = new THREE.MeshStandardMaterial({ color: c, roughness: r, envMapIntensity: 0.6, ...o }));
    if (water) {
      m.onBeforeCompile = (s) => {
        Object.assign(s.uniforms, water);
        s.vertexShader = s.vertexShader
          .replace('#include <common>', '#include <common>\nvarying vec3 vWorldP;')
          .replace(
            '#include <project_vertex>',
            '#include <project_vertex>\nvWorldP = (modelMatrix * vec4(transformed, 1.)).xyz;',
          );
        s.fragmentShader = s.fragmentShader
          .replace('#include <common>', '#include <common>\nvarying vec3 vWorldP;' + WATER_DECL)
          .replace(
            '#include <opaque_fragment>',
            'outgoingLight = underwater(outgoingLight, vWorldP, normal, vViewPosition);\n#include <opaque_fragment>',
          );
      };
      m.customProgramCacheKey = () => 'W';
    }
    junk.push(m);
    return m;
  };
  const put = (e, g, m) => {
    junk.push(g);
    const o = new THREE.Mesh(g, m);
    o.castShadow = true;
    return at(e.bone, o, [0, 0, 0]);
  };
  const two = (g, a, b, from = 0.45, rad = 9, seg = 14) => {
    const c = new Float32Array(g.attributes.position.count * 3);
    for (let i = 0; i < c.length / 3; i++) {
      const k = col(a).lerp(col(b), THREE.MathUtils.smoothstep(Math.floor(i / (rad + 1)) / seg, from, 1));
      c.set([k.r, k.g, k.b], i * 3);
    }
    g.setAttribute('color', new THREE.BufferAttribute(c, 3));
    return g;
  };
  for (const e of head.extras) {
    if (e.type === 'eye') {
      const holder = at(e.bone, new THREE.Group(), e.pos);
      holder.quaternion.copy(eyeFrame(e.dir));
      const m = new THREE.ShaderMaterial({
        defines: water ? { WET: 1 } : {},
        vertexShader: EYE_VERT,
        fragmentShader: (water ? 'uniform vec3 wDeep; uniform float wFog, wNear;' : '') + EYE_FRAG,
        uniforms: {
          iris: { value: col(look.iris || '#5a3216') },
          iris2: { value: col(look.iris2 || '#1c0f08') },
          white: { value: col(look.white || '#d8cfc4') },
          skyC: { value: new THREE.Color(0.55, 0.72, 0.85) },
          groundC: { value: new THREE.Color(0.05, 0.05, 0.03) },
          pupil: { value: { round: 0, wide: 1, slit: 2, bar: 3 }[look.pupil || 'round'] },
          open: { value: 0.5 },
          bright: { value: look.bright || 1.25 },
          size: { value: look.irisSize || 0.86 },
          ...(water || {}),
        },
      });
      const ball = new THREE.Mesh(new THREE.SphereGeometry(e.r, 32, 24), m);
      holder.add(ball);
      junk.push(m, ball.geometry);
      eyes.push({ holder, ball, side: e.side || 1, m, dir: e.dir });
      if (look.lids !== 0) {
        const lidM = std(look.lid || '#333333', 0.75, { side: THREE.DoubleSide });
        const up = new THREE.Mesh(new THREE.SphereGeometry(e.r * 1.075, 24, 10, 0, Math.PI * 2, 0, Math.PI / 2), lidM),
          lo = new THREE.Mesh(new THREE.SphereGeometry(e.r * 1.06, 24, 8, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), lidM);
        if (look.lash)
          for (let i = -4; i <= 4; i++) {
            const a = (i / 4) * 1.05,
              r = e.r * 1.07,
              p = [Math.sin(a) * r, 0, Math.cos(a) * r],
              l = e.r * (0.75 - 0.25 * Math.abs(i / 4)) * look.lash;
            up.add(
              new THREE.Mesh(
                taper(
                  [p, [p[0] * 1.25, -l * 0.12, p[2] * 1.0 + l * 0.55], [p[0] * 1.5, l * 0.28, p[2] + l]],
                  e.r * 0.045,
                  e.r * 0.008,
                  5,
                  4,
                ),
                std('#1d1512', 0.8),
              ),
            );
          }
        holder.add(up, lo);
        lids.push({ up, lo });
      }
    } else if (e.type === 'horn')
      put(
        e,
        two(taper(e.path, e.r0, e.r1), e.c0 || '#d9c7a4', e.c1 || '#3a2c22'),
        std('#ffffff', e.rough || 0.45, { vertexColors: true }),
      );
    else if (e.type === 'tusk') put(e, taper(e.path, e.r0, e.r1), std('#efe3c8', 0.35));
    else if (e.type === 'claw') put(e, taper(e.path, e.r0, e.r1, 6, 6), std(look.claw || '#2b2420', 0.4));
    else if (e.type === 'tongue') {
      const g = new THREE.SphereGeometry(1, 20, 14);
      {
        const p = g.attributes.position;
        for (let i = 0; i < p.count; i++) {
          const x = p.getX(i),
            y = p.getY(i);
          if (y > 0) p.setY(i, y - 0.55 * Math.exp(-x * x * 9));
        }
        g.computeVertexNormals();
      }
      const m = new THREE.Mesh(g, std(look.tongue || '#d98a8a', 0.38)),
        h = at(e.bone, new THREE.Group(), e.pos);
      junk.push(g);
      h.quaternion.setFromRotationMatrix(matOf(e.R));
      m.scale.set(...e.s);
      h.add(m);
      extras.tongue = { holder: h, mesh: m, s: e.s };
    } else if (e.type === 'tooth') {
      const m = put(e, taper(e.path, e.r0, e.r1, 6, 7), std('#f4ecd8', 0.3));
      if (!e.always) (extras.teeth || (extras.teeth = [])).push(m);
    } else if (e.type === 'teeth') {
      const G = e.list.map(([a, b, r]) => {
          const c = new THREE.ConeGeometry(r, 1, 6),
            A = new V3(...a),
            B = new V3(...b);
          c.translate(0, 0.5, 0);
          c.scale(1, A.distanceTo(B), 1);
          c.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(new V3(0, 1, 0), B.clone().sub(A).normalize()));
          c.translate(A.x, A.y, A.z);
          return c;
        }),
        n = G.reduce((s, g) => s + g.index.count, 0),
        p = new Float32Array(n * 3),
        nn = new Float32Array(n * 3);
      let o = 0;
      for (const g of G)
        for (let i = 0; i < g.index.count; i++, o++)
          for (let k = 0; k < 3; k++) {
            p[o * 3 + k] = g.attributes.position.array[g.index.array[i] * 3 + k];
            nn[o * 3 + k] = g.attributes.normal.array[g.index.array[i] * 3 + k];
          }
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.BufferAttribute(p, 3));
      g.setAttribute('normal', new THREE.BufferAttribute(nn, 3));
      put(e, g, std(e.color || '#f1e8d2', 0.35));
    } else if (e.type === 'whisker') {
      const m = put(e, taper(e.path, e.r0, e.r1, 8, 4), std(e.color || '#fffaf0', 0.5));
      m.castShadow = false;
    } else if (e.type === 'collar') {
      const h = at(e.bone, new THREE.Group(), e.pos);
      h.quaternion.setFromRotationMatrix(matOf(e.R));
      const t = new THREE.Mesh(new THREE.TorusGeometry(e.r, e.w, 10, 44), std(e.color, 0.5));
      t.scale.set(e.sx || 1, 1, 1.7);
      t.castShadow = true;
      h.add(t);
      if (e.bell) {
        const b = new THREE.Mesh(
          new THREE.SphereGeometry(e.bell, 18, 14),
          std('#e9b53c', 0.25, { metalness: 0.85, envMapIntensity: 1.2 }),
        );
        b.position.set(...e.bellAt);
        b.castShadow = true;
        h.add(b);
        extras.bell = b;
      }
    } else if (e.type === 'mouth')
      extras.mouthAt = { bone: bones[e.bone], pos: new V3(...e.pos).sub(bones[e.bone].userData.bind) };
  }
  const zones = head.zones.map((z) => ({
    name: z.name,
    r: z.r,
    bone: bones[z.bone],
    pos: new V3(...z.pos).sub(bones[z.bone].userData.bind),
  }));
  // where the ears are, for animals whose file doesn't say
  for (const n of ['earL', 'earR'])
    if (bones[n] && !zones.some((z) => z.bone === bones[n])) {
      const si = attrs.skinIndex.array,
        sw = attrs.skinWeight.array,
        p = attrs.position,
        ids = [list.indexOf(bones[n]), list.indexOf(bones[n.replace('ear', 'earTip')])],
        c = new V3(),
        v = new V3(),
        L = [];
      for (let i = 0; i < p.count; i++) {
        let w = 0;
        for (let k = 0; k < 4; k++) if (ids.includes(si[i * 4 + k])) w += sw[i * 4 + k];
        if (w > 170) {
          L.push(i);
          c.add(v.fromBufferAttribute(p, i));
        }
      }
      if (!L.length) continue;
      c.divideScalar(L.length);
      let r = 0;
      for (const i of L) r = Math.max(r, v.fromBufferAttribute(p, i).distanceTo(c));
      zones.push({ name: 'ear', r: r * 0.8, bone: bones[n], pos: c.sub(bones[n].userData.bind) });
    }
  return {
    kind,
    group,
    bones,
    list,
    skeleton,
    skin,
    fur,
    mane,
    shared,
    eyes,
    lids,
    extras,
    zones,
    info: head.info,
    look,
    dispose() {
      junk.forEach((j) => j.dispose());
      group.traverse((o) => {
        if (o.geometry) o.geometry.dispose();
        for (const m of [].concat(o.material || [])) m.dispose();
      });
      skeleton.dispose();
    },
  };
}
