// How men on the ground decide where to go and when to keep their heads down. js/game.js moves and draws them; this only chooses.
// ward: somebody they are trying to get at (js/mission.js sets S.ward). { route: where he is or will be, as a line of points, keep: how close they dare come to it, aim: the point they shoot at, share: how many of them shoot at it and not at us, gates: where they come from, spots: streets to follow and corners to fight from }
{
  const { rand, clamp } = G, hyp = Math.hypot;
  const toLine = (x, z, L) => { let d = 1e9; for (let i = 0; i < L.length; i++) { const [a, b] = L[i], [c, e] = L[Math.min(i + 1, L.length - 1)], m = (c - a) ** 2 + (e - b) ** 2, u = m ? clamp(((x - a) * (c - a) + (z - b) * (e - b)) / m) : 0; d = Math.min(d, hyp(x - a - (c - a) * u, z - b - (e - b) * u)); } return d; };
  // how far a spot is from the man they are after
  G.wardDist = (w, x, z) => toLine(x, z, w.route);
  // does a run from one spot to another stay out of his reach? Somebody who is already too close may always run outwards
  const wide = (w, x0, z0, x1, z1) => { const d0 = toLine(x0, z0, w.route), d1 = toLine(x1, z1, w.route), lim = Math.min(d0, w.keep) - .6; if (d1 < w.keep) return false; for (let i = 1; i < 6; i++) if (toLine(x0 + (x1 - x0) * i / 6, z0 + (z1 - z0) * i / 6, w.route) < lim) return false; return true; };
  const open = (x, z) => G.isOpen(x, z) && !G.walled(x, z, .35);
  // the next place for this man. o: { men, ship: where our gun is, C: the middle of our view, ward, from: run from this, if he has had enough }
  G.nextSpot = (f, o) => { const { x, z } = f.pos, w = o.ward, L = [], eye = { x: o.ship.x, y: o.ship.y, z: o.ship.z };
    for (const [a, b] of G.posts(x, z, 21)) { const d = hyp(a - x, b - z); if (d > 2.5) L.push([a, b, d, 1]); }
    if (w && w.spots) for (const [a, b] of w.spots) { const m = rand(6.283), A = a + Math.cos(m) * rand(1.6), B = b + Math.sin(m) * rand(1.6), d = hyp(A - x, B - z); if (d > 3 && d < 24) L.push([A, B, d, 1]); }
    for (let i = 0; i < 9; i++) { const a = rand(6.283), d = rand(5, 16); L.push([x + Math.cos(a) * d, z + Math.sin(a) * d, d, 0]); }
    const mates = o.men.filter(m => m !== f && m.state !== 'dead' && hyp(m.pos.x - x, m.pos.z - z) < 30).map(m => m.state === 'run' && m.to ? m.to : [m.pos.x, m.pos.z]);
    for (const c of L) { const [a, b, d, post] = c; let s = rand(1.1) + post * .7 - Math.abs(d - 10) * .04; if (!post && G.cover(a, b) > .3) s -= .6; if (G.wetAt(a, b)) s -= .9; for (const m of mates) if (hyp(m[0] - a, m[1] - b) < 3) s -= 1.4;
      if (o.from) s += (hyp(a - o.from.x, b - o.from.z) - hyp(x - o.from.x, z - o.from.z)) * .12;
      else if (w) s -= Math.abs(toLine(a, b, w.route) - w.keep - 3) * .17; else s -= hyp(a - o.C.x, b - o.C.z) * .045; c.s = s; }
    L.sort((a, b) => b.s - a.s); let best = null, n = 0;
    for (const c of L) { const [a, b] = c; if (++n > 16 || best && n > 9) break; if (!open(a, b) || w && !wide(w, x, z, a, b) || !G.wayClear(x, z, a, b)) continue; const seen = G.clearLine(eye, { x: a, y: G.h(a, b) + 1.6, z: b }); let s = c.s; if (o.from) s += seen ? 0 : 2.2; else if (w && w.aim) s += G.clearLine(w.aim, { x: a, y: G.h(a, b) + 1.9, z: b }) ? 1.9 : 0; else s += seen ? .5 : 0; if (!best || s > best.s) best = { a, b, s }; }
    return best && [best.a, best.b]; };
  // where a new squad comes in: one of the gates, well away from him, behind something if there is anything to be behind
  G.gateFor = (w, ship) => { const L = (w.gates || []).map(([x, z]) => { const d = hyp(x - ship.x, z - ship.z), hid = !G.clearLine(ship, { x, y: G.h(x, z) + 1.4, z }); return { x, z, hid, s: rand(2) + (hid ? 2 : 0) - (d < 34 ? 9 : 0) - (toLine(x, z, w.route) < w.keep + 8 ? 9 : 0) }; }).sort((a, b) => b.s - a.s)[0]; return L && L.s > -4 ? L : null; };
}
