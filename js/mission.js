// The story missions: a ship that can be steered anywhere, and the scripts that fly it. js/game.js calls make(), begin(), fly() and step().
{
  const { rand, clamp, damp } = G, PI = Math.PI, wrap = a => { a %= 6.2832; return a > PI ? a - 6.2832 : a < -PI ? a + 6.2832 : a; };

  // ---------- flying ----------
  // heli.th is the heading: the ship moves towards (sin th, -cos th) and the gunner looks out at (-cos th, -sin th), always to the left of the way it is going
  const pilot = () => { const f = { on: false, x: 0, y: 27.5, z: 0, w: 0, sp: 11.5, alt: 27.5, orbit: null, path: null, i: 0,
    ring(x, z, r) { f.orbit = [x, z, r]; f.path = null; },
    // pts: a point every 4 m. from: skip ahead to the nearest point at or after this one
    follow(pts, from = 0) { f.path = pts; f.orbit = null; let b = from, bd = 1e9; for (let i = from; i < Math.min(pts.length, from + 40); i++) { const d = Math.hypot(pts[i][0] - f.x, pts[i][1] - f.z); if (d < bd) { bd = d; b = i; } } f.i = b; },
    get left() { return f.path ? (f.path.length - 1 - f.i) * 4 : 0; },
    fly(h, dt) {
      if (!f.on) { f.on = true; f.x = h.p.x; f.z = h.p.z; f.y = h.p.y; f.w = -.19; }
      let want = h.th, ff = 0;
      if (f.orbit) { const [x, z, r] = f.orbit, dx = f.x - x, dz = f.z - z; want = Math.atan2(dz, dx) - clamp((Math.hypot(dx, dz) - r) / 30, -1, 1) * 1.2; ff = -f.sp / r; }
      else if (f.path) { const P = f.path, D = i => (P[i][0] - f.x) ** 2 + (P[i][1] - f.z) ** 2; for (let n = 0; n < 8 && f.i + 1 < P.length && D(f.i + 1) <= D(f.i); n++) f.i++; const c = P[Math.min(f.i + 8, P.length - 1)]; want = Math.atan2(c[0] - f.x, f.z - c[1]); }
      f.w = damp(f.w, clamp(ff + wrap(want - h.th) * 1.1, -.4, .4), 1.7, dt); h.th += f.w * dt; f.x += Math.sin(h.th) * f.sp * dt; f.z -= Math.cos(h.th) * f.sp * dt;
      const g = Math.max(0, G.h(f.x, f.z), G.h(f.x + Math.sin(h.th) * 30, f.z - Math.cos(h.th) * 30)); f.y = damp(f.y, f.alt + Math.max(0, g - 3), .7, dt);
      const px = h.p.x, py = h.p.y, pz = h.p.z; h.p.set(f.x, f.y + 1.1 * Math.sin(h.t * .37) + .25 * Math.sin(h.t * 1.9) - h.drop, f.z); if (dt > .002) h.v.set((h.p.x - px) / dt, (h.p.y - py) / dt, (h.p.z - pz) / dt);
      h.C.set(f.x - Math.cos(h.th) * 62, 0, f.z - Math.sin(h.th) * 62); return clamp(.1 - f.w * .4, -.02, .25); } }; return f; };
  const walk = P => { const o = []; for (let i = 1; i < P.length; i++) { const [a, b] = [P[i - 1], P[i]], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / 4)); for (let k = 0; k < n; k++) o.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); } o.push(P[P.length - 1]); return o; };

  // ---------- mission 1: get out ----------
  const WRECK = [-45, 30];
  // down the west bank, round the south bend, then up the east bank to the ridge. The far bank is always out of the door
  const homeward = () => { const P = [], r = G.river; for (let z = 40; z <= 175; z += 15) P.push([r(z) - 44, z]); const c = r(178) - 3, R = 41; for (let a = .3; a < PI; a += .3) P.push([c - Math.cos(a) * R, 178 + Math.sin(a) * R]); for (let z = 172; z >= -190; z -= 14) P.push([r(z) + 37, z]); return walk(P); };
  const out = g => { const { S, heli, talk, say, after } = g, f = pilot(), way = homeward(), at = z => { let b = 0; way.forEach((p, i) => { if (i > way.length / 3 && Math.abs(p[1] - z) < Math.abs(way[b][1] - z)) b = i; }); return b; }, BRIDGE = at(52), PAST = at(20);
    const HOLD = 24; let k = 0, t = 0, k0 = 0, told = {}; const once = (n, c) => c && !told[n] && (told[n] = true), gun = () => g.foes().find(q => q.type === 'aa' && q.state !== 'dead');
    const M = { f, track: way, way: 'Way home', marks: [[...WRECK, 13, 'Lead went down']], n: HOLD, unit: 'enemies left', tip: '', tipT: 0, lead: 0, note: 'Lost on the river, short of the ridge.', soft: .6 /* the first mission forgives */,
      goal(tip, unit) { M.tip = tip; M.tipT = 5; M.unit = unit; },
      begin() { f.fly(heli, .001); f.ring(...WRECK, 66); g.wreck(...WRECK); k0 = S.kills; S.left = 99; const a = gun(); if (a) a.t = 1e6; /* he holds his fire until we come up the river */ M.next(1); },
      next(n) { k = n; t = 0;
        if (n === 1) { S.ward = { route: [WRECK], keep: 15, aim: { x: WRECK[0], y: G.h(...WRECK) + 1.2, z: WRECK[1] }, share: .35 }; M.goal('Keep them off the wreck', 'enemies left'); after(1, () => talk('Pilot', 'Lead’s down in the trees. Keep them off that wreck!', 1)); }
        if (n === 2) { S.ward = null; g.struck(); S.smoke = true; M.lead = 26; f.alt = 24; f.follow(way); M.n = f.left; M.goal('Get to the ridge', 'meters to the ridge'); after(1.3, () => talk('Pilot', 'We’re hit! I’m losing oil pressure. We can’t stay here!', 3)); after(6, () => talk('Pilot', 'I’m sorry, Lead. Swinging south to pick up the river.', 4)); S.def.rpg = .08; }
        if (n === 3) { const a = gun(); if (!a) return M.next(4); M.lead = 0; f.ring(a.pos.x, a.pos.z, 63); a.t = 1.6; S.def.max = 5; M.n = 1; M.goal('Kill the heavy gun', 'heavy gun'); say('aa'); after(5.5, () => { if (k === 3) talk('Pilot', 'I can’t get past him! Put a grenade in that pit!', 6); }); }
        if (n === 4) { M.lead = 26; f.follow(way, PAST); M.n = f.left; f.sp = 12; S.def.max = 7; S.def.rpg = .2; M.goal('Get to the ridge', 'meters to the ridge'); if (!gun()) after(.8, () => talk('Pilot', 'Gun’s down! Going through. Hang on!', 8)); if (S.nap < 1) after(5, () => { if (S.nap < 1) { S.nap = 1; say('nap'); } }); g.boat(f.z + 34, -1, 12.6); after(3.2, () => say('boat')); after(9, () => { if (k === 4) g.boat(f.z + 40, -1, 13.2); }); }
        if (n === 5) { S.done = true; S.score += 500 * S.n; M.unit = 'clear of the valley'; M.n = ''; g.quiet(); g.pillar(60); f.alt = 62; f.sp = 14; f.ring(-62, -150, 100);
          after(.8, () => talk('Pilot', 'That’s the ridge. They can’t reach us up here.', 9, 3.6)); after(5.4, () => talk('Radio', 'Any station... any station, this is Lead...', 10, 3.8)); after(9.8, () => talk('Lead', 'Three of us made it. We’re in the trees, west bank.', 11, 4)); after(14.4, () => talk('Pilot', 'Hang on, Lead. We’re coming back for you.', 12, 3.6)); after(18.6, g.finish); } },
      step(dt) { t += dt; M.tipT -= dt;
        if (k === 1) { M.n = Math.max(0, HOLD - (S.kills - k0)); if (once('push', t > 17)) { talk('Pilot', 'More of them coming up the trail!', 2); M.unit = 'enemies left'; } if (M.n <= 0) { M.unit = 'hold them off'; M.n = ''; } if (!M.n && t > 36 || t > 62) M.next(2); }
        else if (k === 2) { M.n = f.left; if (once('boat', f.i > way.length * .3)) { g.boat(f.z - 62, 1, 4.2); say('boat'); } if (once('low', f.i > way.length * .42)) talk('Pilot', 'Staying low on the water. Watch that far bank!', 5); if (f.i >= BRIDGE) M.next(3); }
        else if (k === 3) { if (!gun()) M.next(4); else if (t > 50) { talk('Pilot', 'She won’t take much more. We’re going past him!', 7); M.next(4); } }
        else if (k === 4) { M.n = f.left; if (f.left < 14) M.next(5); } } };
    return M; };

  // ---------- what missions 2 to 5 share ----------
  // L: every line of the story, [who, words, seconds]. The order is the order of the voice files: audio/voice/<name>_1.mp3 and so on. A line with no file yet is shown and not heard
  // stages: a list of { go(), step(dt, t) }, played in order. M.next() moves on
  const story = (g, name, L, o) => { const { S, heli, after } = g, f = pilot(), keys = Object.keys(L); let k = -1, t = 0;
    const M = { f, get k() { return k; }, track: [], way: 'Our track', marks: [], n: '', unit: '', tip: '', tipT: 0, lead: 0, soft: .6, stages: [], ...o,
      goal(tip, unit) { M.tip = tip; M.tipT = 5; M.unit = unit; },
      // a line, after a wait. It is dropped if the mission has moved on by then, unless keep
      tell(id, wait = 0, keep) { const at = k; after(Math.max(.01, wait), () => { if (at === k || keep) { const [who, text, secs] = L[id]; g.talk(who, text, keys.indexOf(id) + 1, secs || 4.2, name); } }); },
      // on station before the card lifts: on the ring, looking in
      place(x, z, r) { Object.assign(f, { on: true, x: x + r, z, y: f.alt, w: -f.sp / r }); heli.th = 0; heli.p.set(x + r, f.alt, z); f.ring(x, z, r); },
      begin() { S.boats = 0; S.left = 99; M.next(); },
      next() { k++; t = 0; S.left = 99; if (k) S.hull = Math.min(100, S.hull + 8); /* the crew chief gets something patched between one job and the next */ M.aim = null; M.stages[k].go(); },
      step(dt) { t += dt; M.tipT -= dt; if (!S.done) S.left = Math.max(S.left, 40); for (const q of g.foes()) if (q.type === 'aa' && Math.hypot(q.pos.x - heli.p.x, q.pos.z - heli.p.z) > 125) q.t = Math.max(q.t, .6); /* a heavy gun holds its fire until we are close */ if (M.ship) M.ship.step(dt); if (M.stages[k].step) M.stages[k].step(dt, t); },
      // things to be marked on the screen: [{ o, p, h, look }]
      aims() { const L = M.aim ? M.aim() : []; if (M.ship && M.ship.st) L.push({ o: M.ship, p: g.wing.position, h: 1, look: true, friend: true, name: 'Dustoff' }); return L; } };
    M.near = (x, z, r) => g.foes().reduce((n, q) => n + (q.state !== 'dead' && !q.static && q.vis > .6 && Math.hypot(q.pos.x - x, q.pos.z - z) < r), 0);
    M.guns = () => g.foes().filter(q => q.type === 'aa' && q.state !== 'dead');
    // circle one heavy gun after another until they are gone, or until we have hung about too long
    M.gunHunt = (tip, late, max = 5) => { let at = null, t0 = 0; return { go() { S.def.max = max; M.goal(tip, 'heavy guns'); M.n = M.guns().length; after(3, () => { if (M.guns().length) g.say('aa'); }); },
      step(dt, t) { const L = M.guns(); M.n = L.length; M.unit = L.length === 1 ? 'heavy gun' : 'heavy guns'; if (!L.length) { if (t > 3) M.next(); return; } if (!L.includes(at)) { const d = q => Math.hypot(q.pos.x - f.x, q.pos.z - f.z); at = L.sort((a, b) => d(a) - d(b))[0]; t0 = t; f.ring(at.pos.x, at.pos.z, 63); } if (t - t0 > 55) { M.tell(late, 0, true); M.next(); } } }; };
    // somebody on the ground they are after: nobody comes nearer than keep to the line of points he is on or will run along, and some of them shoot at him and not at us. See js/brain.js
    M.guard = (route, keep, aim, o = {}) => { S.ward = { route, keep, aim, share: .4, ...o }; };
    // hold a landing zone. The clock only runs while fewer than four of them are close to the ship on the ground
    // how many of them have a clear shot at him and are not keeping their heads down. Rounds close by are enough to stop a man, so a poor shot can still help
    M.eyes = () => g.foes().reduce((n, q) => n + (q.state === 'aim' && !q.static && q.far === false && q.fear < .55), 0);
    M.hold = (x, z, secs, unit, r = 25, eyes) => { let left = secs, stuck = 0; return (dt, t) => { const n = eyes ? M.eyes() + 1 : M.near(x, z, r); stuck = n > 3 ? .5 : stuck - dt; if (stuck <= 0 || t > secs * 1.7) left -= dt; M.n = Math.max(0, Math.ceil(left)); M.unit = stuck > 0 ? 'pinned down' : unit; return left <= 0; }; };
    M.end = (list, secs) => { S.done = true; S.score += 500 * S.n; M.n = ''; g.quiet(); for (const [id, w] of list) M.tell(id, w, true); after(secs, g.finish); };
    return M; };

  // the other Huey: it comes in, sits on the ground, and flies out again. Nose along +x
  const slick = g => { const w = g.wing, s = { st: '', t: 0, x: 0, z: 0 }; let T = 0, a, b, y0 = 0, yaw = 0; const put = (x, y, z, dx, dz, tilt, bank = 0) => { if (dx * dx + dz * dz > 1e-6) yaw = Math.atan2(-dz, dx); w.position.set(x, y, z); w.rotation.set(0, yaw, 0); w.rotateX(bank); w.rotateZ(tilt); };
    return Object.assign(s, {
      come(x, z, fx, fz) { s.st = 'in'; s.t = 0; s.x = x; s.z = z; a = [fx, fz]; y0 = G.h(x, z) + 1.85; w.visible = true; },
      // up and off towards a point, then gone
      leave(x, z) { s.st = 'out'; s.t = 0; b = [x, z]; },
      // or ahead of us, where the gunner can see it: at() gives the spot
      with(at) { s.st = 'with'; s.t = 0; s.at = at; },
      // purple smoke on the ground, so everybody knows where to put down
      smoke(x, z, dt) { if (Math.random() < dt * 7) G.emit({ p: { x: x + rand(-.4, .4), y: Math.max(0, G.h(x, z)) + .4, z: z + rand(-.4, .4) }, v: { x: rand(.6, 1.8), y: rand(1.6, 2.8), z: rand(-.5, .5) }, s0: .7, s1: rand(4.5, 7), life: rand(4, 6), c0: '#8d3fb0', a: .5, drag: .25 }); },
      step(dt) { if (!s.st) return; T += dt; s.t += dt; w.userData.spin(T); const u = Math.min(1, s.t / 10);
        if (s.st === 'in') { const e = 1 - (1 - u) ** 2.2, x = a[0] + (s.x - a[0]) * e, z = a[1] + (s.z - a[1]) * e; put(x, y0 + 38 * (1 - u) ** 1.7, z, s.x - a[0], s.z - a[1], .16 * Math.sin(u * PI) * u); if (u >= 1) s.st = 'down'; }
        else if (s.st === 'out') { const e = u * u, x = s.x + (b[0] - s.x) * e, z = s.z + (b[1] - s.z) * e; put(x, y0 + 46 * u ** 1.5, z, b[0] - s.x, b[1] - s.z, -.14 * Math.sin(u * PI)); if (u >= 1) { s.st = ''; w.visible = false; } }
        else if (s.st === 'with') { const [x, z] = s.at(), p = w.position, k = Math.min(1, s.t / 5), px = p.x, pz = p.z, mv = Math.min(1, dt * (.3 + k * .9)), nx = px + (x - px) * mv, nz = pz + (z - pz) * mv, want = Math.max(0, G.h(nx, nz)) + 25; let dy = wrap(Math.atan2(-(nz - pz), nx - px) - yaw); yaw += dy * Math.min(1, dt * 1.6); p.set(nx, p.y + (want - p.y) * Math.min(1, dt * .8), nz); w.rotation.set(0, yaw, 0); w.rotateX(Math.max(-.3, Math.min(.3, -dy * .5))); w.rotateZ(-.08); }
        const h = w.position.y - y0; if (h < 9 && s.st !== 'with' && Math.random() < dt * 34 * (1 - h / 9)) { const q = rand(6.28), c = Math.cos(q), n = Math.sin(q); G.emit({ p: { x: w.position.x + c * 5, y: y0 - 1.5, z: w.position.z + n * 5 }, v: { x: c * rand(6, 11), y: rand(.3, 1.6), z: n * rand(6, 11) }, s0: .8, s1: rand(2.6, 4.6), life: rand(.7, 1.4), c0: G.U.uRain.value > .5 ? '#a9aca6' : '#a08a66', a: .2, drag: 1.5 }); } } }); };
  // down the west bank, looking across the river
  const bank = (z0, z1) => { const P = []; for (let z = z0; z < z1; z += 15) P.push([G.river(z) - 44, z]); P.push([G.river(z1) - 44, z1]); return walk(P); };
  // the other ship keeps to a place ahead of us and out over the water
  const ahead = (f, m = 30, side = 34) => () => { const P = f.path, c = P[Math.min(P.length - 1, f.i + Math.round(m / 4))], d = P[Math.min(P.length - 1, f.i + Math.round(m / 4) + 2)], e = P[Math.max(0, Math.min(P.length - 3, f.i + Math.round(m / 4) - 1))], dx = d[0] - e[0], dz = d[1] - e[1], l = Math.hypot(dx, dz) || 1; return [c[0] + dz / l * side, c[1] - dx / l * side]; };

  // ---------- mission 2: river traffic ----------
  const river = g => { const { S, after } = g, r = z => G.river(z), M = story(g, 'river', {
      brief: ['Pilot', 'Four sampans, running rifles down to the men hunting Lead.'], bridge: ['Pilot', 'Sink them before they reach the bridge!'], through: ['Pilot', 'One got under the bridge! Stay on the others!'], sunk: ['Pilot', 'River’s clean. Now let’s find where they load up.'],
      dump: ['Pilot', 'Fuel and ammo under those trees. Light it up!'], homes: ['Pilot', 'Those are farmhouses! Watch your fire!'], north: ['Pilot', 'More of it upriver, in the burnt village.'], leave: ['Pilot', 'We’ve been here too long. Moving on!'],
      trap: ['Pilot', 'It’s a trap! Rocket teams in the trees!'], hang: ['Pilot', 'Shoot the rockets first! I’ll keep her moving!'], calm: ['Pilot', 'That’s all of them. Nice shooting, gunner.'],
      lead1: ['Lead', 'We heard that all the way up here. Beautiful.', 4], lead2: ['Lead', 'My crew chief’s bleeding bad. He won’t last another night.', 4.4], end: ['Pilot', 'Then we bring a medevac. Weather or no weather.', 4] },
      { note: 'Lost over the river, chasing the gun boats.', marks: [[74, 10, 24, 'Supply dumps'], [18, -168, 24]] }), { f } = M; let through = 0, homes = 0;
    M.track = walk([-190, -160, -130, -100, -70, -40, -10].map(z => [r(z) + 6, z])); M.way = 'Their run to the bridge'; f.sp = 14; M.place(r(-160), -160, 60);
    const boats = () => g.boats().filter(b => b.alive && !b.gone);
    const dump = (c, line, tip) => { const live = () => g.props().filter(q => q.alive && (q.type === 'crates' || q.type === 'drums') && Math.hypot(q.p.x - c.x, q.p.z - c.z) < 34); return { go() { f.ring(c.x, c.z, 63); S.def.max = 6; homes = S.homes; M.goal(tip, 'dumps left'); M.tell(line, 1); M.aim = () => live().map(q => ({ o: q, p: q.p, h: .9, k: 6 })); M.n = live().length; },
      step(dt, t) { M.n = live().length; M.unit = M.n === 1 ? 'dump left' : 'dumps left'; if (S.homes > homes) { homes = S.homes; M.tell('homes'); } if (!M.n && t > 4) M.next(); else if (t > 75) { M.tell('leave', 0, true); M.next(); } } }; };
    M.stages = [
      { go() { S.def.max = 4; S.def.rpg = 0; for (const z of [-206, -186, -164, -142]) g.boat(z, 1, 4.1); M.aim = () => boats().map(b => ({ o: b, p: b.p, h: .7, k: 9 })); M.goal('Sink the sampans', 'sampans left'); M.n = 4; M.tell('brief', .8); M.tell('bridge', 6); },
        step(dt, t) { const L = boats(); M.n = L.length; M.unit = L.length === 1 ? 'sampan left' : 'sampans left'; for (const b of L) if (b.p.z > -6) { through++; S.def.rpg += .08; g.lose(b); M.tell('through'); } if (L.length) f.ring(L.reduce((s, b) => s + b.p.x, 0) / L.length, L.reduce((s, b) => s + b.p.z, 0) / L.length, 58); else if (t > 2) { M.tell('sunk', .6, true); M.next(); } } },
      dump(G.camps[0], 'dump', 'Blow up the supplies, spare the houses'),
      dump(G.camps[3], 'north', 'Blow up the supplies in the burnt village'),
      (() => { const need = 8, mine = []; let t0 = 0; return { go() { const c = G.camps[3]; f.ring(c.x, c.z, 64); f.sp = 15; S.def.max = 5; S.def.rpg = 0; M.goal('Kill the rocket teams', 'rocket men left'); M.n = need; M.tell('trap', .4); M.tell('hang', 6); },
        step(dt, t) { const c = G.camps[3], dead = mine.filter(q => q.state === 'dead').length, up = mine.filter(q => q.state !== 'dead' && !q.gone).length; M.n = Math.max(0, need - dead); M.unit = M.n === 1 ? 'rocket man left' : 'rocket men left'; t0 -= dt; if (up < Math.min(3, M.n) && t0 < 0) { t0 = 1.6; const q = g.foe('rpg', c.x, c.z, 8, 42); if (q) mine.push(q); } if (!M.n || t > 80) M.next(); } }; })(),
      { go() { f.alt = 52; M.unit = 'the river is ours'; M.end([['calm', .8], ['lead1', 5.4], ['lead2', 9.8], ['end', 14.6]], 18.8); } }];
    return M; };

  // ---------- mission 3: black rain ----------
  const rain = g => { const { S, after } = g, LZ = [-97, -90], M = story(g, 'rain', {
      brief: ['Pilot', 'Dustoff’s ten minutes out. Two heavy guns between him and Lead.'], blind: ['Pilot', 'Can’t see a thing up high. I’m staying under the cloud.'], late: ['Pilot', 'No more time. Dustoff’s coming in, gun or no gun!'],
      in: ['Dustoff', 'Dustoff inbound. I see your smoke. Going in.', 3.8], down: ['Dustoff', 'We’re down! Keep them off me!', 3.4], close: ['Pilot', 'They’re all over him! Clear that landing zone!'], half: ['Dustoff', 'One aboard! Going back for the other!', 3.6], up: ['Dustoff', 'Two aboard. We’re coming up!', 3.4],
      out: ['Pilot', 'Stay on his wing. Anything that shoots at him, you kill.'], safe: ['Dustoff', 'We’re clear. They’re both going to make it.', 4], third: ['Pilot', 'Both? There were three of them.', 3.4], gone: ['Dustoff', 'Lead led them off so we could land. He’s still down there.', 4.6], end: ['Pilot', 'Then we’re not done.', 3.4] },
      { note: 'Lost in the rain, covering the medevac.', soft: .48, marks: [[...LZ, 15, 'Landing zone']], way: 'Escort out' }), { f } = M, out = bank(-88, 172); let hold, told = {};
    M.track = out; f.alt = 24; f.sp = 12.5; M.place(-10, 135, 62); const ship = M.ship = slick(g), once = n => !told[n] && (told[n] = true);
    const hunt = M.gunHunt('Kill the heavy guns', 'late', 5), go = hunt.go; hunt.go = () => { go(); M.tell('brief', .8); M.tell('blind', 7.5); };
    M.stages = [hunt,
      { go() { M.guard([LZ], 14, null); f.ring(...LZ, 62); S.def.max = 6; M.goal('Clear the landing zone', 'seconds to landing'); M.n = 14; },
        step(dt, t) { ship.smoke(LZ[0] + 12, LZ[1] + 7, dt); M.n = Math.max(0, Math.ceil(16 - t)); if (t > 6 && once('in')) { ship.come(...LZ, -60, -230); M.tell('in'); } if (ship.st === 'down') M.next(); } },
      { go() { M.guard([LZ], 14, { x: LZ[0], y: G.h(...LZ) + 2, z: LZ[1] }); S.def.max = 8; S.def.rpg = .06; hold = M.hold(...LZ, 38, 'seconds to load'); M.goal('Keep them off the medevac', 'seconds to load'); M.tell('down', .2); },
        step(dt, t) { ship.smoke(LZ[0] + 12, LZ[1] + 7, dt); const over = hold(dt, t); if (M.unit[0] === 'p' && t > 5 && once('close')) M.tell('close'); if (M.n < 20 && once('half')) M.tell('half'); if (over) { M.tell('up', 0, true); M.next(); } } },
      { go() { S.ward = null; f.follow(out); f.sp = 12.5; M.lead = 30; S.def.max = 7; S.def.rpg = .28; ship.with(ahead(f)); M.goal('Escort him out', 'meters to go'); M.n = f.left; M.tell('out', 4); after(8, () => g.boat(f.z + 70, -1, 3)); },
        step() { M.n = f.left; if (f.left < 12) M.next(); } },
      { go() { f.alt = 48; f.ring(G.river(172) + 16, 150, 62); ship.x = g.wing.position.x; ship.z = g.wing.position.z; ship.with(() => [ship.x + 40, ship.z += .35]); M.unit = 'Dustoff is clear'; M.end([['safe', .8], ['third', 5.2], ['gone', 9], ['end', 14]], 17.6); } }];
    return M; };

  // ---------- mission 4: flare ship ----------
  const night = g => { const { S, after } = g, SPOT = [[-97, -88], [-130, -58], [-62, 42]], BANK = [-6, 22], M = story(g, 'night', {
      brief: ['Pilot', 'Lead’s out there with a strobe light. Find it before they do.'], how: ['Pilot', 'Little white flash, down in the dark. Put your sight on it.'], see1: ['Lead', 'I see you, I see you! They’re right behind me. Moving!', 4], see2: ['Lead', 'Still here. Don’t lose me!', 3.4], see3: ['Lead', 'That’s me. I can’t run much further.', 3.6], there: ['Pilot', 'There! I’ve got his strobe. Look where I marked!'],
      walk: ['Pilot', 'Lead, head for the river. We’ll walk you in.'], stuck: ['Lead', 'I’m pinned! They’re right on top of me!', 3.4], go: ['Pilot', 'He’s moving. Keep them off him!', 3.6], bank: ['Lead', 'I’m at the river. I can hear the bridge.', 3.8],
      gun: ['Pilot', 'Heavy gun! We can’t land with that thing up!'], late: ['Pilot', 'I can’t stay on him. We’re running on fumes!'], boats: ['Pilot', 'Boats, both ways! They’re closing in on him!'], fuel: ['Pilot', 'Lead, we’re out of gas. I can’t get to you tonight.', 4.2], ok: ['Lead', 'There’s a town past the paddies. I’ll hide in the church till daylight.', 4.6], end: ['Pilot', 'Daylight. We’re bringing everybody.', 3.8] },
      { note: 'Lost in the dark, looking for Lead.', soft: .6, marks: [[-94, -35, 58, 'Lead is in here'], [...BANK, 12, 'The river']], way: 'Search track' }), { f } = M, L = { x: 0, z: 0, n: 0 }; let i = 0, ts = 0, on = 0, told = {}; const once = n => !told[n] && (told[n] = true);
    const lead = g.man('lead'), at = {}; // he is down there in the dark: on his knees behind something, or running
    M.track = walk([[-60, -140], [-140, -70], [-140, -20], [-70, 40], [-20, 30]]); f.sp = 12.5; M.place(-84, -84, 62);
    // the strobe: a hard white wink, seen from anywhere
    const wink = dt => { L.n -= dt; if (L.n > 0) return; L.n = 1.05; const p = { x: L.x, y: Math.max(0, G.h(L.x, L.z)) + 1.7, z: L.z }; for (const d of [0, .12]) G.emit({ kind: 2, delay: d, p, s0: 3.4, s1: 1.2, life: .1, c0: '#e8f2ff', add: 1, hdr: 13, spin: 0 }); G.foeLight(p); };
    const mark = { type: 'lead' }, spot = () => [{ o: mark, p: { x: L.x, y: G.h(L.x, L.z), z: L.z }, h: 1.7, look: true, hide: ts < 13 }], set = () => { [L.x, L.z] = SPOT[i]; const a = rand(6.28); f.ring(L.x + Math.cos(a) * 18, L.z + Math.sin(a) * 18, 62); ts = on = 0; };
    const walkTo = () => Math.hypot(BANK[0] - L.x, BANK[1] - L.z);
    const hunt = M.gunHunt('Kill the heavy gun', 'late', 7), go = hunt.go, st = hunt.step; hunt.go = () => { go(); M.tell('gun', .5); }; hunt.step = (dt, t) => { wink(dt); lead.fight(dt, 34, .25); st(dt, t); };
    M.stages = [
      { go() { S.def.max = 5; S.def.rpg = .05; set(); M.aim = spot; M.goal('Find Lead’s strobe light', 'sightings to go'); M.n = 3; M.tell('brief', .8); M.tell('how', 6.5); },
        step(dt) { ts += dt; wink(dt); if (ts > 13 && !told['there' + i]) { told['there' + i] = true; M.tell('there'); } on = ts > 2 && g.off({ x: L.x, y: G.h(L.x, L.z) + 1.7, z: L.z }) < .07 ? on + dt : Math.max(0, on - dt); if (on > .9 || ts > 45) { i++; S.score += 500; M.n = 3 - i; M.unit = M.n === 1 ? 'sighting to go' : 'sightings to go'; M.tell('see' + i, .2, true); if (i > 2) M.next(); else { set(); S.def.max++; } } } },
      { go() { S.def.max = 8; M.aim = () => [{ o: mark, p: { x: L.x, y: G.h(L.x, L.z), z: L.z }, h: 1.7, look: true, friend: true }]; at.x = L.x; at.z = L.z; at.y = G.h(L.x, L.z) + 1.2; lead.show(L.x, L.z, 0); M.guard([[L.x, L.z]], 14, at, { share: .3 }); M.goal('Cover Lead to the river', 'meters to the river'); M.tell('walk', 4.4); after(9, () => { if (!told.go) { told.go = true; M.tell('go'); } }); on = 0; },
        step(dt, t) { let moved = false; wink(dt); on = M.near(L.x, L.z, 24) > 2 && t < 95 ? .6 : on - dt; const d = walkTo(); if (on > 0) { if (t > 6 && once('stuck')) M.tell('stuck'); } else if (t > 4) { lead.go(...BANK, 2.6, dt); moved = true; L.x = lead.p.x; L.z = lead.p.z; S.ward.route[0] = [L.x, L.z]; at.x = L.x; at.z = L.z; at.y = lead.p.y + 1.2; } if (!moved) lead.fight(dt, 34, .25); f.ring(L.x, L.z, 61); M.n = Math.ceil(d); M.unit = on > 0 ? 'pinned down' : 'meters to the river'; if (d < 2) { M.tell('bank', 0, true); after(4.4, () => { }); M.next(); } } },
      hunt,
      { go() { M.guard([BANK], 14, { x: BANK[0], y: G.h(...BANK) + 1.2, z: BANK[1] }); S.def.max = 7; f.ring(...BANK, 62); for (const [z, d] of [[-62, 1], [96, -1], [-96, 1]]) g.boat(z, d, 3.6); M.aim = () => g.boats().filter(b => b.alive && !b.gone).map(b => ({ o: b, p: b.p, h: .7, k: 9 })); M.goal('Sink the patrol boats', 'patrol boats left'); M.n = 3; M.tell('boats', .5); },
        step(dt, t) { wink(dt); lead.fight(dt, 34, .25); const A = g.boats().filter(b => b.alive && !b.gone); M.n = A.length; M.unit = A.length === 1 ? 'patrol boat left' : 'patrol boats left'; for (const b of A) if (Math.abs(b.p.z - BANK[1]) < 9) b.sp = 0; /* they stop where he went to ground */ if (!A.length && t > 2 || t > 75) M.next(); } },
      { go() { S.ward = null; lead.hide(); f.alt = 50; M.unit = 'out of fuel'; M.end([['fuel', 1], ['ok', 5.8], ['end', 11]], 15); }, step: wink }];
    return M; };

  // ---------- mission 5: red dawn ----------
  const dawn = g => { const { S, after } = g, sq = (x, z) => G.campAt(G.town, x, z), LZ = sq(0, 10), way = walk([[-72, 62], [-44, 46], ...homeward()]), M = story(g, 'dawn', {
      brief: ['Pilot', 'Lead’s holed up in the church. They’ve got the whole town surrounded.', 4.8], first: ['Pilot', 'Heavy guns first. Then we shut the door.'], late: ['Pilot', 'Leave it! Lead’s out of time!'],
      bridge: ['Pilot', 'They’re pouring over that bridge. Drop it!'], bags: ['Pilot', 'Grenades or napalm, I don’t care. Put it in the water!'], fell: ['Lead', 'Ha! I heard that from in here!', 3.4],
      town: ['Pilot', 'There’s the town. That’s Lead, up in the bell tower!'], alone: ['Lead', 'They’re coming up every street! I can’t hold them all!', 3.6], roofs: ['Pilot', 'Watch the rooftops! They’re up on the shops!'], in: ['Dustoff', 'Dustoff inbound. I’m putting down in the square.', 3.8], run: ['Lead', 'I see him! I’m coming down. Cover me!', 3.4], close: ['Dustoff', 'They’re all round the square! Push them back!', 3.4], stuck: ['Lead', 'I’m pinned! Get their heads down!', 3.2], move: ['Lead', 'Moving!', 1.8], wait: ['Pilot', 'Hold them, gunner. Just a little longer!'], got: ['Dustoff', 'I’ve got him! I’ve got Lead! Go, go, go!', 3.8],
      out: ['Pilot', 'Everything they’ve got left is on that river. Hang on!'], last: ['Pilot', 'Last bend! Keep that gun talking!'], clear: ['Pilot', 'That’s the ridge. We’re clear.', 3.6], lead1: ['Lead', 'Took you long enough.', 3.2], lead2: ['Pilot', 'Traffic was bad.', 3], lead3: ['Lead', 'Tell your gunner he’s buying nothing tonight. Ever.', 4.2], end: ['Pilot', 'You hear that, gunner? Let’s go home.', 4] },
      { note: 'Lost over the town, with Lead almost home.', soft: .42, marks: [[...sq(0, 6), 44, 'Lead is in the town'], [23, 4, 17, 'Drop the bridge']], way: 'Way home' }), { f } = M; let hold, told = {}, nap = 0, up_ = 4;
    M.track = way; f.sp = 13; M.place(-20, 140, 62); const ship = M.ship = slick(g), once = n => !told[n] && (told[n] = true), jet = dt => { nap -= dt; if (S.nap < 1 && nap < 0) { nap = 20; S.nap = 1; g.say('nap'); } };
    // men come up on the flat roofs, a few at a time
    const roofs = (dt, most) => { up_ -= dt; if (up_ > 0 || g.foes().filter(q => q.roof && q.state !== 'dead').length >= most) return; up_ = 5; if (g.roof(Math.random() < .2 ? 'rpg' : 'vc', ...LZ, 46) && once('roofs')) M.tell('roofs', .6); };
    const hunt = M.gunHunt('Kill the heavy guns', 'late', 4), go = hunt.go; hunt.go = () => { go(); M.tell('brief', .8); M.tell('first', 7.4); };
    // Lead's run: out of the church door, down behind one wall of sandbags, then the next, and round to the open side of the ship. He only gets up while they are not on top of us
    const lead = g.man('lead'), mark = { type: 'lead' }, RUN = [[-4.4, 21.9], [5.2, 18.9], [2.5, 16.3], [2.2, 10.6]].map(p => sq(...p)), AT = [33, 21, 8, 8], DOOR = sq(0, 24.8), TOWER = sq(-.1, 26.5), aim = {};
    // where they come from: the ends of the streets and the lanes behind the shops, never the square itself
    const GATES = [[-50, 0], [50, 0], [-49, 19.4], [49, 19.4], [0, -34], [-46, 36], [46, 36], [47, -19.3], [-41, -20.5], [-32.5, 18], [31, 18.5], [-12, -19], [22, -19], [-19, 36], [20, 37]].map(p => sq(...p));
    const SPOTS = [[-15.5, -2.5], [-16, 3], [-18.6, 18], [-18.4, 20.8], [16, -2.6], [17, 3], [20, 18.2], [20, 20.8], [-3.5, -8], [3.5, -9], [-23, 1], [-31, -1], [-39, 1], [24, 1], [32, -1], [41, 1], [-26, 19.4], [-34, 19.4], [-42, 19.4], [28, 19.4], [36, 19.4], [43, 19.4], [0, -16], [1, -25], [-10, -20], [11, -19]].map(p => sq(...p));
    const point = h => { aim.x = lead.p.x; aim.y = lead.p.y + h; aim.z = lead.p.z; }, guard = () => M.guard([DOOR, ...RUN], 13, aim, { gates: GATES, spots: SPOTS }); let leg = 0, dashing = false;
    let late = false; const dash = (dt, t) => { point(1.2); if (!told.out) { /* down the stairs */ if (t < 1.5) lead.fight(dt); else if (t < 4) lead.hide(); else if (once('out')) lead.show(...DOOR, PI); return; } if (!lead.on) return; if (!dashing && leg < 4 && M.n <= AT[leg] && (late || M.unit[0] !== 'p')) { dashing = true; if (leg) M.tell('move'); } if (!dashing) { if (M.unit[0] === 'p' && leg && once('stuck')) M.tell('stuck'); return lead.fight(dt, 40); } if (lead.go(...RUN[leg], 5, dt)) { leg++; dashing = leg === 3; if (leg === 4) lead.hide(); } };
    const mine = () => lead.on ? [{ o: mark, p: lead.p, h: 2.1, look: true, friend: true, name: 'Lead' }] : [];
    const spans = G.bridgeSpans().map(b => ({ type: 'aa', b })), up = () => spans.filter(s => !s.b.down), NEED = 5, smoke = dt => ship.smoke(...sq(-9, -1), dt);
    M.stages = [hunt,
      { go() { f.ring(23, 4, 62); S.nap = 1; S.def.max = 6; S.def.rpg = .06; M.goal('Drop the bridge', 'spans to drop'); M.aim = () => up().filter((_, i) => i % 2 === 0).map(s => ({ o: s, p: { x: s.b.px, y: s.b.y, z: s.b.pz }, h: .3, k: 12 })); M.tell('bridge', .6); M.tell('bags', 9); },
        step(dt, t) { jet(dt); const n = spans.length - up().length; M.n = Math.max(0, NEED - n); M.unit = M.n === 1 ? 'span to drop' : 'spans to drop'; if (!M.n || t > 70) { M.tell('fell', .8, true); M.next(); } } },
      { go() { G.keepStanding('church'); lead.show(...TOWER, PI, G.h(...TOWER) + 10.1); point(1.3); guard(); f.alt = 36; f.sp = 14.5; f.ring(...LZ, 60); S.def.max = 5; S.def.rpg = .04; M.aim = mine; M.goal('Keep them out of the square', 'seconds to landing'); M.tell('town', 5.4); },
        step(dt, t) { lead.fight(dt); const near = Math.hypot(f.x - LZ[0], f.z - LZ[1]) < 85; if (!near && !told.at) { M.n = 20; return; } if (once('at')) told.t = t; const s = t - told.t; smoke(dt); roofs(dt, 2); if (s > 4.5 && once('alone')) M.tell('alone'); M.n = Math.max(0, Math.ceil(20 - s)); if (s > 10 && once('in')) { ship.come(...LZ, LZ[0] + 4, -110); M.tell('in'); } if (ship.st === 'down') M.next(); } },
      { go() { S.nap = 1; nap = 16; S.def.max = 9; S.def.rpg = .06; hold = M.hold(...LZ, 38, 'seconds to load', 0, true); M.aim = mine; M.goal('Hold the square while Lead gets aboard', 'seconds to load'); M.tell('run', .4); after(1.5, () => { if (S.nap >= 1) g.say('nap'); }); },
        step(dt, t) { jet(dt); smoke(dt); roofs(dt, 3); late = hold(dt, t); dash(dt, t); const over = late && told.out && !lead.on; if (M.unit[0] === 'p' && t > 6 && once('close')) M.tell('close'); if (M.n < 18 && once('wait')) M.tell('wait'); if (over) { lead.hide(); S.ward = null; M.tell('got', 0, true); M.next(); } } },
      { go() { f.alt = 28; f.follow(way); f.sp = 13.5; M.lead = 30; S.def.max = 6; S.def.rpg = .15; ship.with(ahead(f)); M.goal('Run the river home', 'meters to the ridge'); M.n = f.left; M.tell('out', 4.4); after(14, () => g.boat(f.z + 60, -1, 3)); },
        step(dt) { jet(dt); M.n = f.left; if (f.i > way.length * .55 && once('boat')) g.boat(f.z - 66, 1, 4); if (f.left < 170 && once('last')) M.tell('last'); if (f.left < 14) M.next(); } },
      { go() { S.smoke = false; M.unit = 'everybody is out'; f.alt = 64; f.sp = 14; f.ring(-62, -150, 100); ship.with(() => { const a = Math.atan2(f.z + 150, f.x + 62) - .32; return [-62 + Math.cos(a) * 66, -150 + Math.sin(a) * 66]; }); M.end([['clear', .8], ['lead1', 5], ['lead2', 8.6], ['lead3', 12], ['end', 16.8]], 22); } }];
    return M; };

  G.missions = { out, river, rain, night, dawn };
}
