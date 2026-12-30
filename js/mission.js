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
    const M = { f, track: way, wreck: WRECK, n: HOLD, unit: 'enemies left', tip: '', tipT: 0, lead: 0, note: 'Lost on the river, short of the ridge.', soft: .6 /* the first mission forgives */,
      goal(tip, unit) { M.tip = tip; M.tipT = 5; M.unit = unit; },
      begin() { f.fly(heli, .001); f.ring(...WRECK, 66); g.wreck(...WRECK); k0 = S.kills; S.left = 99; const a = gun(); if (a) a.t = 1e6; /* he holds his fire until we come up the river */ M.next(1); },
      next(n) { k = n; t = 0;
        if (n === 1) { M.goal('Keep them off the wreck', 'enemies left'); after(1, () => talk('Pilot', 'Lead’s down in the trees. Keep them off that wreck!', 1)); }
        if (n === 2) { g.struck(); S.smoke = true; M.lead = 26; f.alt = 24; f.follow(way); M.n = f.left; M.goal('Get to the ridge', 'meters to the ridge'); after(1.3, () => talk('Pilot', 'We’re hit! I’m losing oil pressure. We can’t stay here!', 3)); after(6, () => talk('Pilot', 'I’m sorry, Lead. Swinging south to pick up the river.', 4)); S.def.rpg = .08; }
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

  G.missions = { out };
}
