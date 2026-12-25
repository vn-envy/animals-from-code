// Filming the real page: a clock that only moves when told to, a finger that presses on it, and a name in the corner.
(() => {
  const real = window.setTimeout.bind(window), due = []; let clock = 0, seed = 5; window.film = {};
  window.setTimeout = (f, ms = 0, ...a) => (film.on ? (due.push({ t: clock + ms / 1000, f: () => f(...a) }), -due.length) : real(f, ms, ...a));
  Math.random = () => ((seed = (seed * 48271) % 2147483647) / 2147483647);
  window.__manual = (a) => { window.app = a; };
  const W = 1920, H = 1080, cv = document.createElement('canvas'), x = cv.getContext('2d'); cv.width = W; cv.height = H;
  const ease = (t) => { t = Math.min(1, Math.max(0, t)); return t * t * (3 - 2 * t); }, span = (t, a, b) => Math.min(1, Math.max(0, (t - a) / (b - a)));
  const run = (s) => { for (let i = 0; i < Math.round(s * 60); i++) { clock += 1 / 60; for (const d of due.splice(0)) d.t <= clock ? d.f() : due.push(d); app.tick(1 / 60); } };
  const stage = () => document.getElementById('stage'), ev = (n, p) => stage().dispatchEvent(new PointerEvent(n, { pointerId: 1, isPrimary: true, pointerType: 'touch', clientX: p[0], clientY: p[1], buttons: n === 'pointerup' ? 0 : 1, bubbles: true, cancelable: true }));
  const bone = (n) => app.toScreen(app.actor.b[n].getWorldPosition(app.camera.position.clone()));
  let finger = null, P = null, T = 0;
  // the star button of the page, drawn where the camera can see it
  const STAR = [1770, 930];
  const acts = {
    star: (t) => { finger = { at: STAR, down: t > 0.25 && t < 0.5, a: 1 - span(t, 0.9, 1.2) }; if (t > 0.28 && !P.s) { P.s = 1; app.trick(); } },
    tap: (n, d = 0.25, dx = 0, dy = 0) => (t) => { const q = bone(n); P.at = P.at || [q[0] + dx, q[1] + dy]; finger = { at: P.at, down: t > d && t < d + 0.25, a: 1 - span(t, d + 0.5, d + 0.8) }; if (t > d && !P.s) { P.s = 1; ev('pointerdown', P.at); } if (t > d + 0.12 && !P.u) { P.u = 1; ev('pointerup', P.at); } },
    stroke: (a, b, up = 40) => (t) => { const A = bone(a), B = bone(b), k = 0.5 - 0.5 * Math.cos(Math.max(0, t - 0.2) * 5.2), q = [A[0] + (B[0] - A[0]) * k, A[1] + (B[1] - A[1]) * k - up]; finger = { at: q, down: t > 0.15, a: 1 }; if (t > 0.15 && !P.s) { P.s = 1; ev('pointerdown', q); } else if (P.s) ev('pointermove', q); },
    feed: (t) => { if (!P.a) P.a = app.toScreen(app.snack.pos); const m = app.toScreen(app.mouthAt()), k = ease(span(t, 0.2, 1.25)), q = [P.a[0] + (m[0] - P.a[0]) * k, P.a[1] + (m[1] + 38 - P.a[1]) * k - Math.sin(k * 3.14) * 60]; if (P.e) { finger = { at: P.e, down: false, a: 1 - span(t, P.t + 0.1, P.t + 0.4) }; return; } finger = { at: q, down: t > 0.15, a: 1 }; if (t > 0.15 && !P.s) { P.s = 1; ev('pointerdown', P.a); } else if (P.s) ev('pointermove', q); if (P.s && app.snack && app.snack.state !== 'held') { P.e = q; P.t = t; ev('pointerup', q); } },
  };
  film.acts = acts;
  film.start = async (kind, before = 6.5) => { film.on = false; if (kind !== app.kind) await app.choose(kind); film.on = true; run(before); app.actor.acts = []; app.actor.idleAt = 9; run(0.5); P = {}; T = 0; finger = null; };
  film.frame = (act, name, what, q = 0.92) => {
    act(T); run(1 / 30); // both in the page's own camera, so the finger lands where it should
    const cam = app.camera, from = cam.position.clone(); let mark = finger && finger.at;
    if (film.back) {
      const touched = mark && mark !== STAR && cam.position.clone().set((mark[0] / W) * 2 - 1, 1 - (mark[1] / H) * 2, 0.5).unproject(cam).sub(from).normalize().multiplyScalar(app.dist * 0.85).add(from);
      cam.translateZ(film.back[0]); cam.position.y += film.back[1]; cam.updateMatrixWorld();
      if (touched) mark = app.toScreen(touched);
    }
    if (q) app.render();
    cam.position.copy(from); cam.updateMatrixWorld();
    if (!q) { T += 1 / 30; return null; } x.drawImage(stage(), 0, 0, W, H);
    const g = x.createLinearGradient(0, H, 0, H * 0.72); g.addColorStop(0, 'rgba(0,0,0,.55)'); g.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = g; x.fillRect(0, H * 0.7, W, H * 0.3);
    const a = ease(span(T, 0, 0.25)); x.save(); x.globalAlpha = a; x.fillStyle = '#fff'; x.textAlign = 'left'; x.font = '800 96px Bric'; x.letterSpacing = '-2.5px'; x.fillText(name, 98, 968); x.font = '500 38px Bric'; x.letterSpacing = '0px'; x.fillText(what, 102, 1022); x.restore();
    if (act === acts.star) { x.save(); x.fillStyle = getComputedStyle(document.documentElement).getPropertyValue('--accent'); const d = finger.down ? 5 : 0; x.beginPath(); x.arc(STAR[0], STAR[1] + d, 62, 0, 7); x.fill(); x.fillStyle = '#fff'; x.beginPath(); for (let i = 0; i < 10; i++) { const r = i % 2 ? 15 : 34, t = i * Math.PI / 5 - Math.PI / 2; x.lineTo(STAR[0] + Math.cos(t) * r, STAR[1] + d + Math.sin(t) * r); } x.closePath(); x.fill(); x.restore(); }
    if (finger && finger.a > 0) { const r = finger.down ? 34 : 44; x.save(); x.globalAlpha = finger.a; x.beginPath(); x.arc(mark[0], mark[1], r, 0, 7); x.fillStyle = finger.down ? 'rgba(255,255,255,.55)' : 'rgba(255,255,255,.25)'; x.fill(); x.lineWidth = 5; x.strokeStyle = '#fff'; x.shadowColor = 'rgba(0,0,0,.4)'; x.shadowBlur = 12; x.stroke(); x.restore(); }
    T += 1 / 30; return q ? cv.toDataURL('image/jpeg', q).slice(23) : null;
  };
})();
