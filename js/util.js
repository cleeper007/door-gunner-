// Shared helpers: seeded random, noise, geometry building, canvas textures.
window.G = {};
{
  const mulberry = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  G.seeded = mulberry;
  G.rand = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
  G.pick = a => a[Math.floor(Math.random() * a.length)];
  G.clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
  G.lerp = (a, b, t) => a + (b - a) * t;
  G.smooth = (a, b, v) => { const t = G.clamp((v - a) / (b - a)); return t * t * (3 - 2 * t); };
  // Draw order of the solid things, nearest first, so the costly ground shader never runs on a pixel that something nearer will cover: the ship, then plants, houses and men (0), then ground, river, and the sky last of all
  G.ORDER = { ship: -5, land: 3, river: 4, sky: 10 }; G.drawFirst = g => g.traverse(o => { if (o.isMesh && !o.material.transparent) o.renderOrder = G.ORDER.ship; });
  G.damp = (a, b, k, dt) => G.lerp(a, b, 1 - Math.exp(-k * dt));

  const hash = (x, y) => { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) | 0; h = Math.imul(h ^ h >>> 13, 1274126177); return ((h ^ h >>> 16) >>> 0) / 4294967296; };
  G.noise = (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y); let u = x - xi, v = y - yi; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    const a = hash(xi, yi), b = hash(xi + 1, yi), c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
  };
  G.fbm = (x, y, o = 4) => { let s = 0, a = .5, n = 0; for (let i = 0; i < o; i++) { s += a * G.noise(x, y); n += a; x = x * 2.03 + 17.1; y = y * 2.03 + 9.7; a *= .5; } return s / n; };

  // Geometry builder: merges primitives into one non-indexed, vertex-coloured mesh.
  const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), E = new THREE.Euler(), V = new THREE.Vector3(), S = new THREE.Vector3(), N3 = new THREE.Matrix3(), C = new THREE.Color();
  G.Builder = class {
    constructor(flag) { this.p = []; this.n = []; this.c = []; this.u = []; this.flag = flag; } // flag: keep an edge-wear mask in uv.x
    // o: {at:[x,y,z], rot:[x,y,z], scale:n|[x,y,z], color, uv:[u0,v0,u1,v1], shade:fn(pos,normal)->multiplier}
    add(geo, o = {}) {
      const g = geo.index ? geo.toNonIndexed() : geo, wr = g.attributes.wear;
      const at = o.at || [0, 0, 0], r = o.rot || [0, 0, 0], s = o.scale === undefined ? [1, 1, 1] : typeof o.scale === 'number' ? [o.scale, o.scale, o.scale] : o.scale;
      M.compose(V.set(...at), Q.setFromEuler(E.set(r[0], r[1], r[2], o.order || 'XYZ')), S.set(...s));
      if (o.matrix) M.premultiply(o.matrix);
      N3.getNormalMatrix(M);
      const p = g.attributes.position, n = g.attributes.normal, uv = g.attributes.uv, col = g.attributes.color;
      const uvb = o.uv; C.set(o.color === undefined ? 0xffffff : o.color);
      const pv = new THREE.Vector3(), nv = new THREE.Vector3();
      for (let i = 0; i < p.count; i++) {
        pv.fromBufferAttribute(p, i).applyMatrix4(M); nv.fromBufferAttribute(n, i).applyMatrix3(N3).normalize();
        this.p.push(pv.x, pv.y, pv.z); this.n.push(nv.x, nv.y, nv.z);
        let k = o.shade ? o.shade(pv, nv) : 1, cr = C.r, cg = C.g, cb = C.b;
        if (col && o.color === undefined) { cr = col.getX(i); cg = col.getY(i); cb = col.getZ(i); }
        this.c.push(cr * k, cg * k, cb * k);
        let a = uv ? uv.getX(i) : 0, b = uv ? uv.getY(i) : 0;
        if (uvb) { a = uvb[0] + (uvb[2] - uvb[0]) * a; b = uvb[1] + (uvb[3] - uvb[1]) * b; }
        if (this.flag) { a = wr ? wr.getX(i) : o.wear || 0; b = o.tag || 0; } this.u.push(a, b);
      }
      return this;
    }
    box(w, h, d, o) { return this.add(new THREE.BoxGeometry(w, h, d), o); }
    cyl(r1, r2, h, seg, o) { return this.add(new THREE.CylinderGeometry(r1, r2, h, seg || 8), o); }
    ball(r, o, a = 10, b = 7) { return this.add(new THREE.SphereGeometry(r, a, b), o); }
    cap(r, h, o, cs = 3, rs = 7) { return this.add(new THREE.CapsuleGeometry(r, h, cs, rs), o); }
    // a tube through points
    tube(pts, r, o, seg = 12, rs = 6) { return this.add(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p => new THREE.Vector3(...p))), seg, r, rs), o); }
    // rounded box: real bevels catch the light
    rbox(w, h, d, r, o) {
      const g = new THREE.BoxGeometry(w, h, d, 4, 4, 4), p = g.attributes.position, n = g.attributes.normal, hx = w / 2 - r, hy = h / 2 - r, hz = d / 2 - r;
      const wear = new Float32Array(p.count); const snap = (v, hh, full) => { const t = v / (full / 2); return Math.abs(t) > .99 ? Math.sign(t) * (hh + r) : Math.abs(t) > .4 ? Math.sign(t) * hh : 0; };
      for (let i = 0; i < p.count; i++) {
        const x = snap(p.getX(i), hx, w), y = snap(p.getY(i), hy, h), z = snap(p.getZ(i), hz, d);
        const cx = G.clamp(x, -hx, hx), cy = G.clamp(y, -hy, hy), cz = G.clamp(z, -hz, hz);
        let dx = x - cx, dy = y - cy, dz = z - cz; wear[i] = (Math.abs(dx) > 1e-6) + (Math.abs(dy) > 1e-6) + (Math.abs(dz) > 1e-6) > 1 ? 1 : 0; const l = Math.hypot(dx, dy, dz) || 1; dx /= l; dy /= l; dz /= l;
        p.setXYZ(i, cx + dx * r, cy + dy * r, cz + dz * r); n.setXYZ(i, dx, dy, dz);
      }
      g.setAttribute('wear', new THREE.BufferAttribute(wear, 1)); return this.add(g, o);
    }
    build() {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(this.n, 3));
      g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3));
      g.setAttribute('uv', new THREE.Float32BufferAttribute(this.u, 2));
      return g;
    }
  };

  // Lofted hull through rounded cross-sections. rings: [{x, y, w, h, e}] along +X; colour(ring t, angle, pos) -> hex
  G.loft = (rings, seg, colour, sub = 5) => {
    const R = [], cr = (a, b, c, d, t) => .5 * ((2 * b) + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (-a + 3 * b - 3 * c + d) * t * t * t);
    for (let i = 0; i < rings.length - 1; i++) for (let k = 0; k < sub; k++) {
      const a = rings[Math.max(0, i - 1)], b = rings[i], c = rings[i + 1], d = rings[Math.min(rings.length - 1, i + 2)], t = k / sub, o = {};
      for (const f of ['x', 'y', 'w', 'h']) o[f] = f === 'x' ? G.lerp(b.x, c.x, t) : cr(a[f], b[f], c[f], d[f], t);
      o.e = G.lerp(b.e || 2, c.e || 2, t); R.push(o);
    }
    R.push({ e: 2, ...rings[rings.length - 1] });
    const pos = [], col = [], idx = [], c = new THREE.Color();
    R.forEach((r, i) => { for (let j = 0; j <= seg; j++) {
      const a = j / seg * Math.PI * 2, ca = Math.cos(a), sa = Math.sin(a), z = Math.sign(ca) * Math.abs(ca) ** (2 / r.e) * r.w / 2, y = r.y + Math.sign(sa) * Math.abs(sa) ** (2 / r.e) * r.h / 2;
      pos.push(r.x, y, z); c.set(colour ? colour(r.x, y - r.y, z, i / R.length) : 0xffffff); col.push(c.r, c.g, c.b);
    } });
    for (let i = 0; i < R.length - 1; i++) for (let j = 0; j < seg; j++) { const a = i * (seg + 1) + j, b = a + seg + 1; idx.push(a, b, a + 1, b, b + 1, a + 1); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3));
    g.setAttribute('uv', new THREE.Float32BufferAttribute(new Float32Array(pos.length / 3 * 2), 2)); g.setIndex(idx); g.computeVertexNormals();
    // weld the normals along the seam
    const n = g.attributes.normal; for (let i = 0; i < R.length; i++) { const a = i * (seg + 1), b = a + seg; const x = n.getX(a) + n.getX(b), y = n.getY(a) + n.getY(b), z = n.getZ(a) + n.getZ(b), l = Math.hypot(x, y, z) || 1; n.setXYZ(a, x / l, y / l, z / l); n.setXYZ(b, x / l, y / l, z / l); }
    return g;
  };

  G.canvas = (w, h, draw, opt = {}) => {
    const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
    const t = new THREE.CanvasTexture(c); t.colorSpace = opt.linear ? THREE.NoColorSpace : THREE.SRGBColorSpace; t.anisotropy = 4;
    if (opt.repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
  };

  // ---------- baked files: textures from tools/bake.js, sculpted meshes from tools/sculpt.js ----------
  const TEX = { gun_c: 1, gun_r: 0, arms_c: 1, arms_r: 0, arms_n: 0, cb_decal: 1, cb_light: 0, cb_edge: 0, round_c: 1, round_r: 0, sky_dusk: 0, sky_haze: 0, sky_monsoon: 0, sky_night: 0, sky_dawn: 0, fol_n: 0, wave_n: 0, props_c: 1, huey_c: 1, huey_r: 0, hub_c: 1, hub_r: 0, phantom_c: 1, phantom_r: 0, crew_head_c: 1, crew_head_r: 0, crew_head_n: 0, crew_body_c: 1, crew_body_r: 0, crew_body_n: 0, smoke: 0, flash: 0 }, RAW = ['boom', 'napalm', 'flame', 'burst', 'fol_c', 'fol_a', 'land_h', 'land_f', 'land_o', ...['grass', 'litter', 'mud', 'dirt', 'rice'].flatMap(k => [`gr_${k}_c`, `gr_${k}_n`]), ...['paint', 'quilt', 'floor', 'canvas', 'crackle', 'metal', 'wood', 'card'].flatMap(k => [`cb_${k}_c`, `cb_${k}_n`]), 'camp_c', 'camp_n'];
  G.tex = {}; G.sculpt = {}; G.blobs = {};
  G.unpack = m => { const b = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer, q = new Uint16Array(b(m.p)), P = new Float32Array(q.length), g = new THREE.BufferGeometry(); for (let i = 0; i < q.length; i++) P[i] = q[i] / 65535 * m.s + m.lo[i % 3]; g.setAttribute('position', new THREE.BufferAttribute(P, 3)); const n8 = new Int8Array(b(m.nm)), N = new Int8Array(m.n * 4); for (let i = 0; i < m.n; i++) { N[i * 4] = n8[i * 3]; N[i * 4 + 1] = n8[i * 3 + 1]; N[i * 4 + 2] = n8[i * 3 + 2]; } g.setAttribute('normal', new THREE.InterleavedBufferAttribute(new THREE.InterleavedBuffer(N, 4), 3, 0, true)); g.setAttribute('uv', new THREE.BufferAttribute(new Uint16Array(b(m.uv)), 2, true)); const I = m.w ? new Uint32Array(b(m.i)) : new Uint16Array(b(m.i));
    // some baked parts (sleeve cuffs) carry triangles wound the wrong way: turn any that disagree with their own normals
    let bad = 0; for (let t = 0; t < I.length; t += 3) { const i = I[t] * 3, j = I[t + 1] * 3, k = I[t + 2] * 3, ax = P[j] - P[i], ay = P[j + 1] - P[i + 1], az = P[j + 2] - P[i + 2], bx = P[k] - P[i], by = P[k + 1] - P[i + 1], bz = P[k + 2] - P[i + 2]; let d = 0; for (const v of [i, j, k]) d += (ay * bz - az * by) * n8[v] + (az * bx - ax * bz) * n8[v + 1] + (ax * by - ay * bx) * n8[v + 2]; if (d < 0) { const q = I[t + 1]; I[t + 1] = I[t + 2]; I[t + 2] = q; bad++; } } g.userData.flipped = [bad, I.length / 3];
    g.setIndex(new THREE.BufferAttribute(I, 1)); return g; };
  // the .bin files arrive gzipped (tools/check.js --fix packs them). Browsers from before 2023 cannot unpack that themselves, so this does it for them
  const inflate = z => { const out = new Uint8Array(new DataView(z.buffer, z.byteOffset).getUint32(z.length - 4, true)), CL = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15]; let p = 10, o = 0, B = 0, n = 0, last;
    const bits = k => { while (n < k) { B |= z[p++] << n; n += 8; } const v = B & (1 << k) - 1; B >>>= k; n -= k; return v; }, tree = L => { const c = new Uint16Array(16), f = new Uint16Array(16), s = new Uint16Array(L.length); for (const l of L) c[l]++; c[0] = 0; for (let i = 1; i < 16; i++) f[i] = f[i - 1] + c[i - 1]; L.forEach((l, i) => { if (l) s[f[l]++] = i; }); return { c, s }; };
    const sym = t => { let code = 0, first = 0, i = 0; for (let l = 1; l < 16; l++) { code |= bits(1); const c = t.c[l]; if (code - c < first) return t.s[i + code - first]; i += c; first = first + c << 1; code <<= 1; } throw new Error('damaged file'); };
    do { last = bits(1); const type = bits(2); if (!type) { p -= n >> 3; B = n = 0; const l = z[p] | z[p + 1] << 8; out.set(z.subarray(p + 4, p + 4 + l), o); o += l; p += 4 + l; continue; }
      let L = [], nl = 288; if (type === 1) for (let i = 0; i < 320; i++) L.push(i < 144 ? 8 : i < 256 ? 9 : i < 280 ? 7 : i < 288 ? 8 : 5); else { nl = bits(5) + 257; const nd = bits(5) + 1, nc = bits(4) + 4, C = Array(19).fill(0); for (let i = 0; i < nc; i++) C[CL[i]] = bits(3); const ct = tree(C); while (L.length < nl + nd) { const s = sym(ct); if (s < 16) L.push(s); else { const v = s === 16 ? L[L.length - 1] : 0; for (let r = s === 16 ? 3 + bits(2) : s === 17 ? 3 + bits(3) : 11 + bits(7); r--;) L.push(v); } } }
      const lt = tree(L.slice(0, nl)), dt = tree(L.slice(nl)); for (let s; (s = sym(lt)) !== 256;) { if (s < 256) { out[o++] = s; continue; } s -= 257; let e = s < 4 || s === 28 ? 0 : (s >> 2) - 1, len = (s < 4 ? s + 3 : s === 28 ? 258 : ((4 + (s & 3)) << e) + 3) + bits(e); s = sym(dt); e = s < 2 ? 0 : (s >> 1) - 1; const d = (s < 2 ? s + 1 : ((2 + (s & 1)) << e) + 1) + bits(e); for (; len--; o++) out[o] = out[o - d]; }
    } while (!last); return out; };
  G.gunzip = async (blob, own) => { const h = new Uint8Array(await blob.slice(0, 2).arrayBuffer()); if (h[0] !== 0x1f || h[1] !== 0x8b) return blob; if (own || !window.DecompressionStream) return new Blob([inflate(new Uint8Array(await blob.arrayBuffer()))]); return new Response(blob.stream().pipeThrough(new DecompressionStream('gzip'))).blob(); };
  // phones get the big maps at half size: their screen cannot show the rest, and full size is more memory than some will give a page
  const phone = matchMedia('(pointer:coarse)').matches, HALVE = /^(gun|arms|huey|crew|fol|cb)_/;
  const halved = im => { const c = document.createElement('canvas'); c.width = im.naturalWidth >> 1; c.height = im.naturalHeight >> 1; c.getContext('2d').drawImage(im, 0, 0, c.width, c.height); return c; };
  G.loadFiles = async (total, onP) => {
    let got = 0, lane = Promise.resolve(); const get = async u => { const r = await fetch(u); if (!r.ok) throw new Error(u + ' ' + r.status); const rd = r.body.getReader(), parts = []; for (; ;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onP(Math.min(1, got / total)); } const b = new Blob(parts, { type: r.headers.get('content-type') || '' }); return u.endsWith('.bin') ? G.gunzip(b) : b; };
    await Promise.all([...Object.entries(TEX).map(async ([k, srgb]) => { const url = URL.createObjectURL(await get(`tex/${k}.webp`)), im = new Image(); im.src = url; const shrink = phone && HALVE.test(k); /* one at a time, or a phone holds every big picture at full size at once */ const src = shrink ? await (lane = lane.then(async () => { await im.decode(); return im.naturalWidth > 1024 ? halved(im) : im; })) : (await im.decode(), im), small = src !== im, t = new THREE.Texture(src); if (small) t.onUpdate = () => { src.width = src.height = 1; }; /* drawn from the graphics card from here on */ t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; if (k.startsWith('sky')) { t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 1; } t.needsUpdate = true; G.tex[k] = t; URL.revokeObjectURL(url); }),
      ...RAW.map(async k => { G.blobs[k] = await get(`tex/${k}.webp`); }), (async () => { G.blobs.fol = await get('models/fol.json'); })(), (async () => { G.blobs.cabin = await get('models/cabin.bin'); })(), (async () => { G.blobs.camp = await get('models/camp.bin'); })(), (async () => { G.fxW = JSON.parse(await (await get('models/fx.json')).text()); })(), (async () => { const j = JSON.parse(await (await get('models/props.json')).text()); for (const k in j) G.sculpt['p_' + k] = G.unpack(j[k]); })(), (async () => { const j = JSON.parse(await (await get('models/karst.json')).text()), b = s => Uint8Array.from(atob(s), c => c.charCodeAt(0)); G.karst = {}; for (const k in j) { const m = j[k], n = m.n, q = new Uint16Array(b(m.p).buffer), nn = new Int8Array(b(m.nm).buffer), c = b(m.c), v = b(m.g), P = new Float32Array(n * 3), C = new Float32Array(n * 3), N = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) { P[i] = q[i] / 65535 * m.s + m.lo[i % 3]; N[i] = nn[i] / 127; C[i] = (c[i] / 255) ** 2; } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('aVeg', new THREE.BufferAttribute(v, 1, true)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(b(m.i).buffer), 1)); G.karst[k] = g; } })(), (async () => { G.men(JSON.parse(await (await get('models/men.json')).text())); })(), (async () => { const j = JSON.parse(await (await get('models/view.json')).text()); for (const k in j) G.sculpt[k] = G.unpack(j[k]); })(),
      (async () => { const j = JSON.parse(await (await get('models/craft.json')).text()); for (const k in j) G.sculpt[k] = G.unpack(j[k]); })(),
      (async () => { const j = JSON.parse(await (await get('models/crew.json')).text()); G.crewDrop = j.drop; for (const k of ['crew_head', 'crew_body']) G.sculpt[k] = G.unpack(j[k]); })()]);
    await G.prepLand(); await G.prepFlora(); await G.prepFx(); await G.prepCabin(); await G.prepCamp(); G.blobs = {};
  };
}
