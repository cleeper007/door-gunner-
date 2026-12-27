// Opening scene: a black title, five Hueys down the river, lead ship lost to a rocket, then through the cabin into the gunner's own eyes.
// All of it runs off one clock, so it can be stepped, skipped or tested frame by frame.
{
  const { rand, clamp, lerp, smooth } = G, V3 = THREE.Vector3, PI = Math.PI, $ = id => document.getElementById(id);
  const UP = 3.3, CUT = 11, LAUNCH = 14.2, HIT = 15.9, CRASH = 19.3, JOIN = 26.3; // seconds
  const SEAT = new V3(.62, -.385, .81); // the airframe's centre in the space of the player's cabin, so both heads line up
  const HEAD = new V3(-.62, .43, -.80);
  // the other ships: ahead, up, right of ours, then which way each one breaks
  const FORM = [{ o: [35, .5, -7] }, { o: [19, 3.5, -25], b: [-1.7, 2.4] }, { o: [27, 4, 21], b: [1.5, .8] }, { o: [66, 7, 13], b: [1.0, 1.3] }];
  const herm = (p0, v0, p1, v1, s) => { const a = s * s, b = a * s; return p0 * (2 * b - 3 * a + 1) + v0 * (b - 2 * a + s) + p1 * (3 * a - 2 * b) + v1 * (b - a); };
  // smooth path through timed keys: [t, ...values]
  const path = (K, t, out) => { let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const a = K[i], b = K[i + 1], h = b[0] - a[0], s = clamp((t - a[0]) / h), tan = (j, c) => { const p = K[Math.max(0, j - 1)], n = K[Math.min(K.length - 1, j + 1)]; return (n[c] - p[c]) / (n[0] - p[0]); }; for (let c = 1; c < 4; c++) out[c - 1] = herm(a[c], tan(i, c) * h, b[c], tan(i + 1, c) * h, s); return out; };
  // camera for the air shot, relative to our own ship: ahead, up, right
  const CAM = [[CUT, -31, 4.4, -16], [HIT, -26, 3.4, -12.5], [CRASH, -22, 4.2, -9.5], [20.9, -16, 5.2, .5], [22.3, -4.5, 3.0, 8.6], [23.6, 2.4, 1.15, 6.7], [24.8, 1.2, .66, 3.1], [25.6, -.1, .46, 1.05], [JOIN - .15, -.62, .41, -.30], [JOIN + .4, -.62, .39, -.1]];

  const PEEK = [4.5, 7.5, 9.3, CUT + .1, 17.5, 21.5, 25.5]; // moments drawn once behind the black title, so no shader or mesh loads mid-shot

  G.makeIntro = ({ scene, camera, heli, rig, eye, done, A, shake }) => {
    const ships = FORM.map(() => G.models.huey()), mine = G.models.crewed(), grp = new THREE.Group(); grp.add(mine, ...ships); grp.visible = false; scene.add(grp);
    const rocket = G.models.rocket(); rocket.visible = false; scene.add(rocket);
    const char = m => { const c = m.clone(); c.color.set('#3a332c'); c.onBeforeCompile = m.onBeforeCompile; c.customProgramCacheKey = m.customProgramCacheKey; return c; }; let clean, burnt;

    let t = 0, live = false, told = {}, sh = 0, smokeN = 0, pillar = 0, wreck = false; const P0 = new V3(), C0 = new V3(), hold = new V3(), a = new V3(), b = new V3(), c = new V3(), look = new V3(), q = new THREE.Quaternion(), q2 = new THREE.Quaternion(), eu = new THREE.Euler(), m4 = new THREE.Matrix4(), arr = [0, 0, 0];
    const hitP = new V3(), fireP = new V3(), lead = new V3(), downP = new V3(), cen = new V3(), T0 = 205.3; // the moment on the orbit where the circle runs straight up the valley
    const once = (k, at) => t >= at && !told[k] && (told[k] = true);
    const line = (who, s, k) => { const e = $('sub'); e.textContent = ''; const w = document.createElement('b'); w.textContent = who + ': '; e.append(w, s); e.style.opacity = 1; A.say(k); };
    const black = v => { $('iBlack').style.opacity = clamp(v).toFixed(3); };
    // our own ship: a straight run up the valley that slides into the first turn of the orbit
    const flyMine = () => { const k = Math.min(0, t - JOIN), u = -k; heli.t = T0 + k; heli.th = 0; heli.C.copy(C0); heli.p.set(P0.x, 27.5 + 3 * Math.sin(heli.t * .17) + .25 * Math.sin(heli.t * 1.9), P0.z + 13.5 * u + 5 * (u - 2 * (1 - Math.exp(-u / 2)))); heli.v.set(0, 0, -13.5 - 5 * (1 - Math.exp(-u / 2)));
      const w = smooth(-3.2, 0, k), h = heli.t; eu.set(-(.17 + .03 * Math.sin(h * .31)) * w + .008 * Math.sin(h * 2.3) + .02 * (1 - w) * Math.sin(h * .7), 0, .02 * Math.sin(h * .43) * w - .05 * (1 - w), 'YXZ'); rig.position.copy(heli.p); rig.quaternion.setFromAxisAngle(a.set(0, 1, 0), PI / 2).multiply(q.setFromEuler(eu)); rig.updateMatrixWorld(true); mine.position.copy(SEAT).applyMatrix4(rig.matrixWorld); mine.quaternion.copy(rig.quaternion); mine.updateMatrixWorld(true); mine.userData.spin(t); };
    const place = (h, x, y, z, yaw, roll, pitch) => { h.position.set(x, y, z); h.rotation.set(0, PI / 2 + yaw, 0); h.rotateX(roll); h.rotateZ(pitch); };
    const slot = (i, o) => { const f = FORM[i].o, s = i * 1.9; return o.set(heli.p.x + f[2] + .5 * Math.sin(t * .8 + s), 27.5 + f[1] + .6 * Math.sin(t * 1.1 + s * 2), hold.z - f[0]); };
    const others = () => { const s = t - HIT - .5; for (let i = 1; i < 4; i++) { slot(i, a); const h = ships[i]; if (s > 0) { const br = FORM[i].b, e = s * s / (1 + s * .12); a.x += br[0] * e; a.y += br[1] * e * .8; const w = smooth(0, 1.6, s); place(h, a.x, a.y, a.z - s * 2, -Math.atan(br[0] * s * .09), br[0] * .26 * w, -.02 + .16 * w); } else place(h, a.x, a.y, a.z, 0, .03 * Math.sin(t * .9 + i), -.07); h.userData.spin(t + i); } };
    const wreckPose = () => { const h = ships[0]; h.children[1].visible = h.children[2].visible = false; h.children[0].material = burnt; h.position.set(downP.x, downP.y + .9, downP.z); h.rotation.set(0, 2.5, 0); h.rotateX(.95); h.rotateZ(-.16); };
    // burning fuel stands up as a black column that leans downwind, over flames rather than wrapped round them
    const plume = k => G.emit({ p: { x: downP.x + rand(-1, 1), y: downP.y + 7, z: downP.z + rand(-1, 1) }, v: { x: rand(.8, 2), y: rand(4.5, 6.5), z: rand(-.5, .5) }, s0: 5, s1: rand(15, 21), life: rand(7, 10), c0: '#0c0a09', c1: '#2e2925', a: .6 * k, drag: .12 });
    const down = dry => { wreck = true; wreckPose(); pillar = 75; G.fires.push({ x: downP.x, y: downP.y + .4, z: downP.z, s: 3.4, t: 75, n: 0 }, { x: downP.x + 3.5, y: downP.y, z: downP.z - 2.5, s: 2.2, t: 48, n: 0 }); G.scorch(downP.x, downP.z, 11); if (dry) return; G.boomFx(downP, 15, false, true); A.boom(70, -.5, 1.5); A.crash(70, -.5); A.duck(.4, 2); sh = Math.max(sh, .5); };
    // lead ship from the hit to the trees
    const falling = dt => { const h = ships[0], s = clamp((t - HIT) / (CRASH - HIT)), d = CRASH - HIT; lead.set(herm(hitP.x, 0, downP.x, -17 * d, s), herm(hitP.y, 1.5 * d, downP.y + 1, -19 * d, s), herm(hitP.z, -18 * d, downP.z, -15 * d, s)); const e = t - HIT; place(h, lead.x, lead.y, lead.z, e * e * .95 + e * .25, .34 * Math.sin(e * 2.6) * Math.min(1, e), -.07 - .28 * s * s); h.userData.spin(HIT + e * (1 - .28 * s)); h.children[2].visible = false;
      h.updateMatrixWorld(true); smokeN += dt * 46; while (smokeN > 1) { smokeN--; a.set(rand(-4.2, -2.6), rand(1.0, 1.7), rand(-.4, .4)).applyMatrix4(h.matrixWorld); G.emit({ p: a, v: { x: rand(-1, 1), y: rand(.5, 2), z: rand(-6, -3) }, s0: 1.6, s1: rand(4.5, 7.5), life: rand(2.2, 3.8), c0: '#0d0b0a', c1: '#2e2a27', a: .5, drag: .9 }); if (Math.random() < .62) G.emit({ kind: 4, p: a, v: { x: 0, y: 1, z: -11 }, s0: rand(3, 4.6), s1: 4, life: .42, f0: rand(1), f1: rand(2, 3), fade: .4, c0: '#fff' }); if (Math.random() < .3) G.sparks(a, 1, '#ffd27a', 7, .7); } };
    const shot = dt => { // the rocket: a straight-ish run with a little corkscrew
      const s = (t - LAUNCH) / (HIT - LAUNCH); if (s < 0 || s >= 1) { rocket.visible = false; return; } const at = (s, o) => { const w = Math.sin(s * PI) * .9; return o.lerpVectors(fireP, hitP, s * (.72 + .28 * s)).add(c.set(w * Math.sin(s * 15), Math.sin(s * PI) * 2.6 + w * Math.cos(s * 15), 0)); }; rocket.visible = true; at(s, rocket.position); at(Math.min(1, s + .02), a); rocket.lookAt(a); const n = Math.ceil(dt * 150); for (let i = 0; i < n; i++) { at(Math.max(0, s - (i + Math.random()) / n * dt / (HIT - LAUNCH)), b); G.emit({ p: b, v: { x: rand(-.5, .5), y: rand(-.2, .8), z: rand(-.5, .5) }, s0: .55, s1: rand(2.2, 3.2), life: rand(2.2, 3.4), c0: '#ece6d8', c1: '#a39a8a', a: .5, drag: .8 }); } G.emit({ kind: 2, p: rocket.position, s0: 1.5, s1: .5, life: .06, c0: '#ff9a3c', add: 1, hdr: 6 }); };

    // where the river camera points: easy on the pan, and averaged over a moment either side so it swings under the ships instead of whipping round
    const aimA = (t, o) => { const z = 25 * (9.3 - t), x = -11, w = smooth(3.7, 7, t); let az = Math.atan2(z, x); if (az < 0) az += 2 * PI; o.yaw = lerp(-.32 + .05 * t, az, w); o.pit = lerp(.012, Math.atan2(22.6, Math.hypot(x, z)) * .90 + .02, smooth(4.7, 7.3, t)); return o; }, tmp = {}, aimed = {};
    const softA = t => { let y = 0, p = 0, n = 0; for (let i = -10; i <= 10; i++) { const w = 1 + Math.cos(i / 11 * PI); aimA(t + i * .15, tmp); y += tmp.yaw * w; p += tmp.pit * w; n += w; } aimed.yaw = y / n; aimed.pit = p / n; return aimed; };
    const shotA = dt => { // on the water: across the river, round to meet them, then follow them into the sun
      const cz = 104, cx = G.river(cz) - 2, z = cz + 25 * (9.3 - t); cen.set(cx - 11, 25, z);
      ships.forEach((h, i) => { const f = FORM[i].o, x = cen.x + f[2] * .72 + 2, y = 24 + f[1] * .8 + .5 * Math.sin(t * 1.1 + i * 3), hz = z - (f[0] - 32) * .85; place(h, x, y, hz, .02 * Math.sin(t * .7 + i), .05 * Math.sin(t * .8 + i * 2), -.08); h.userData.spin(t + i); }); place(mine, cen.x + 4, 23, z + 27, 0, .03 * Math.sin(t), -.08); mine.userData.spin(t);
      if (t < CUT) for (const h of [mine, ...ships]) if (Math.abs(h.position.z - cz) < 60 && Math.random() < dt * 7) { const x = h.position.x + rand(-7, 7), zz = h.position.z + rand(-6, 6); if (G.h(x, zz) < 0) { G.ripple && G.ripple(x, zz, 0, 1.2); G.emit({ p: { x, y: .3, z: zz }, v: { x: rand(-4, 4), y: .6, z: rand(-6, 2) }, s0: .8, s1: 4, life: 1.6, c0: '#e6dcc4', a: .13, drag: 1 }); } }
      const { yaw, pit } = softA(t); camera.position.set(cx + .3 * Math.sin(t * .5), 2.4 + .08 * Math.sin(t * .9), cz - (t - UP) * .5); look.set(Math.cos(yaw) * Math.cos(pit), Math.sin(pit), Math.sin(yaw) * Math.cos(pit)).add(camera.position); camera.fov = lerp(38, 60, smooth(5.6, 8.8, t) * (1 - .45 * smooth(9, 11, t))); camera.lookAt(look); G.focusLight(cx, cz); const near = Math.abs(9.3 - t); A.rotor(clamp(1.05 - near * .17, .1, 1.0), t < 9.3 ? 1.04 : .95); sh = Math.max(sh, .20 * smooth(1.25, 0, near)); };
    const shotB = dt => { path(CAM, t, arr); const roll = smooth(22.6, 24.4, t); // keep level until the camera is nearly aboard, then ride with the airframe
      a.set(arr[0], arr[1], arr[2]); c.copy(a).applyQuaternion(mine.quaternion); a.applyQuaternion(q.setFromAxisAngle(b.set(0, 1, 0), PI / 2)).lerp(c, roll).add(mine.position); eye(b, q2); camera.position.copy(a);
      // where it looks: the formation, the tree line and lead together, lead all the way down, then out of the door
      look.set(heli.p.x - 6, 27.5, heli.p.z - 38); a.copy(lead).lerp(fireP, .20); a.y += 2; look.lerp(a, smooth(12.8, 14.5, t)); look.lerp(c.copy(lead).setY(lead.y * .8 + 4), smooth(15.2, 16.1, t)); if (t > CRASH) look.lerp(c.copy(downP).setY(downP.y + 13), smooth(CRASH, 20.6, t)); look.lerp(c.copy(HEAD).applyMatrix4(mine.matrixWorld), smooth(20.4, 22.6, t) * .85); m4.lookAt(camera.position, look, a.set(0, 1, 0)); camera.quaternion.setFromRotationMatrix(m4).slerp(q2, smooth(23.8, JOIN - .4, t));
      const fit = camera.aspect < 1 ? 14 : 0, base = camera.aspect < .8 ? 72 : camera.aspect < 1.2 ? 62 : 54; camera.fov = lerp(lerp(lerp(44, 32, smooth(13.2, 15.8, t)), 23, smooth(16.4, 18.4, t)) + fit, base, smooth(19.0, 23.2, t)); G.focusLight(lerp(heli.p.x - 30, C0.x, smooth(21, JOIN, t)), lerp(heli.p.z - 34, C0.z, smooth(21, JOIN, t))); A.rotor(lerp(.42, .62, smooth(21.5, 25, t)), 1); };

    // put every ship and the camera where they belong at time t
    const pose = dt => { flyMine(); hold.copy(heli.p); if (t < CUT) shotA(dt); else { others(); shot(dt); if (t < HIT) { slot(0, lead); place(ships[0], lead.x, lead.y, lead.z, 0, .02 * Math.sin(t), -.07); ships[0].userData.spin(t); } else if (t < CRASH) falling(dt); shotB(dt); } };
    const aboard = () => { if (camera.parent !== scene) { scene.add(camera); rig.visible = false; grp.visible = true; } };

    let peek = 0; const I = { get active() { return live; }, get t() { return t; }, JOIN,
      start() { t = 0; peek = 0; live = true; told = {}; sh = 0; wreck = false; pillar = 0; document.body.classList.add('cine'); $('intro').hidden = false; $('intro').className = 'layer'; $('sub').style.opacity = 0; $('iYear').style.opacity = 0; $('skip').style.opacity = 0; black(1); clean = clean || ships[0].children[0].material; burnt = burnt || char(clean); for (const h of ships) for (const o of h.children) o.visible = true; ships[0].children[0].material = clean; ships.forEach(h => h.visible = true); mine.visible = true;
        heli.t = T0; heli.th = 0; heli.drop = heli.spin = 0; heli.C.set(-58, 0, 0); I.fly(.001); C0.copy(heli.C); P0.copy(heli.p); heli.far = 0; downP.set(-45, G.h(-45, 30), 30); fireP.set(-60, G.h(-60, 92) + 1.7, 92); t = HIT; flyMine(); hold.copy(heli.p); slot(0, hitP); t = 0; },
      fly: () => { }, // set by the game
      step(dt) { if (peek < PEEK.length) { t = PEEK[peek++]; aboard(); pose(0); camera.updateProjectionMatrix(); t = 0; if (peek === PEEK.length) { G.clearFx(); sh = 0; rocket.visible = false; ships[0].children[2].visible = true; } return; } if (peek++ === PEEK.length) { I.warm(dt); grp.visible = false; return; } // the clock starts once everything has been seen
        t += dt; if (t < .7) { I.warm(dt); grp.visible = false; } else { aboard(); { const c = mine.userData.crew.userData, l = c.left.userData.head.rotation, r = c.right.userData.head.rotation, q = smooth(24.6, 26, t), j = Math.sin(t * 34) * .0035; r.y = -.38 + .20 * Math.sin(t * .9 + 2.2) + .06 * Math.sin(t * 2.3); r.x = -.05 + .03 * Math.sin(t * 1.4) + j; l.y = .42 * (1 - q); l.x = .02 * Math.sin(t * 1.7) + j; } pose(dt); }
        // sound, words and picture cues
        if (t < UP) A.rotor(.05 + .1 * smooth(.6, UP, t), 1); $('iYear').style.opacity = (smooth(.5, 1.2, t) * (1 - smooth(2.6, 3.2, t))).toFixed(3); $('skip').style.opacity = t > 1.2 && t < JOIN - 1 ? 1 : 0; black(Math.max(1 - smooth(UP, UP + 1.3, t), smooth(JOIN - .34, JOIN - .03, t)));
        if (once('song', 0)) A.opening(); if (once('year', .5)) A.boom(150, 0, .9); if (once('talk', 11.5)) line('Lead', 'All ships, keep it tight! Two minutes out!', 'talk');
        if (once('launch', LAUNCH)) { A.rpg(70, -.5); G.flashLight({ x: fireP.x, y: fireP.y + 2, z: fireP.z }, 900, .3); G.emit({ kind: 2, p: fireP, s0: 3.4, s1: 6, life: .13, c0: '#ffb060', add: 1, hdr: 5 }); for (let i = 0; i < 14; i++) G.emit({ p: fireP, v: { x: rand(-7, 3), y: rand(0, 3), z: rand(-4, 4) }, s0: 1, s1: rand(4, 7), life: rand(2, 3.6), c0: '#ddd4c2', c1: '#9a9080', a: .5, drag: 2 }); }
        if (once('warn', LAUNCH + .05)) line('Pilot', 'RPG! Nine o’clock low! Break, break!', 'warn');
        if (once('hit', HIT)) { A.cut(); rocket.visible = false; G.boomFx(a.copy(hitP).add(b.set(-.5, .6, 3)), 10); G.sparks(a, 26, '#ffd27a', 18); A.boom(34, -.1, 1.4); A.ping(); A.duck(.35, 2.4); sh = .8; }
        if (once('may', 16.95)) line('Lead', 'We’re hit, we’re hit! Lead’s going down!', 'may'); if (once('crash', CRASH)) down(); if (t > CRASH + .7 && Math.random() < dt * 7) plume(1); if (once('pop', CRASH + 1.7)) { G.boomFx(b.set(downP.x - 3, downP.y + .5, downP.z + 3), 6, false, true); A.boom(75, -.5, .9); } if (once('go', 22.6)) line('Pilot', 'Gunner, get on that sixty!', 'go'); if (once('clack', JOIN - .5)) A.clack();
        sh = Math.max(0, sh - dt * .9); if (camera.parent === scene) { const k = sh * sh * shake * .05 * camera.fov / 54; camera.rotateX(k * Math.sin(t * 53)); camera.rotateY(k * Math.sin(t * 47 + 1)); camera.rotateZ(k * .7 * Math.sin(t * 31)); camera.updateProjectionMatrix(); }
        if (t >= JOIN) I.finish(); },
      // hand the player the gun; also where skipping lands
      finish(skipped) { if (skipped) { A.hush(); G.clearFx(); t = JOIN; $('iYear').style.opacity = 0; } if (!wreck) down(true); flyMine(); rocket.visible = false; mine.visible = false; if (skipped) for (let i = 1; i < 4; i++) ships[i].visible = false; grp.visible = true; heli.far = 190; $('intro').className = 'layer out'; $('sub').style.opacity = 0; document.body.classList.remove('cine'); black(1); done(skipped); },
      // after the hand-over: open the eyes, let the others fly off, keep the smoke column standing
      after(dt) { t += dt; const s = t - JOIN; if (s < 1) black(1 - smooth(.03, .7, s)); else if (!$('intro').hidden) $('intro').hidden = true; if (s < 14) { hold.z -= 17 * dt; others(); if (s + dt >= 14) for (let i = 1; i < 4; i++) ships[i].visible = false; }
        if (pillar > 0) { pillar -= dt; if (Math.random() < dt * 5) plume(clamp(pillar / 12)); } },
      clear() { live = false; grp.visible = rocket.visible = false; heli.far = 0; $('intro').hidden = true; document.body.classList.remove('cine'); } };
    return I; };
}
