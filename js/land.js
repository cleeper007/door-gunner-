// The valley: baked height and field maps, terrain, river and paddy water with mirror reflections.
{
  const { clamp, lerp, smooth, fbm, noise } = G;
  const river = G.river = z => 46 * Math.sin(z * .0095) + 22 * Math.sin(z * .021 + 1.3);
  G.camps = [{ x: 86, z: 14, a: .4 }, { x: -72, z: -20, a: 2.2 }, { x: -26, z: 152, a: 4 }, { x: 18, z: -168, a: 1.2 }, { x: -118, z: 34, a: .05 }];
  const TOWN = G.town = G.camps[4], TW = 55, TD = 47; // half as long and half as wide as the ground levelled for it
  // the ways between the camps, a point every 7 m or so, in tenths of a metre: x, z, x, z. w: half width. cart: two wheel ruts, or else a footpath
  const TRAILS = [
    { w: 1.6, cart: 1, p: [919,-108,945,-172,965,-239,968,-308,971,-378,989,-445,1005,-512,1017,-581,1041,-646,1075,-706,1112,-765,1137,-830,1134,-899,1125,-968,1129,-1037,1151,-1103,1173,-1169,1187,-1238,1200,-1306,1215,-1374,1242,-1438,1280,-1496,1319,-1554,1352,-1615,1373,-1681,1375,-1750,1371,-1820,1381,-1889,1401,-1955,1428,-2019,1450,-2085,1464,-2153,1480,-2221,1496,-2289] },
    { w: 1.6, cart: 1, p: [792,382,757,444,733,511,728,582,722,652,700,720,680,788,663,857,634,922,599,984,567,1046,550,1115,544,1186,535,1256,538,1327,569,1390,600,1454,627,1520,655,1585,674,1653,689,1723,722,1785,764,1842,793,1907,793,1978,790,2049,811,2116,853,2173,900,2227,937,2287,961,2354] },
    { w: 1.55, cart: 1, p: [-477,-128,-412,-103,-341,-99,-271,-99,-203,-82,-135,-64,-65,-51,1,-27,65,1,133,20,203,33,271,48,340,62,411,64,481,59,549,74,612,105] },
    { w: 1.5, cart: 1, p: [-2484,115,-2431,162,-2373,203,-2304,216,-2233,213,-2163,218,-2099,249,-2045,295,-1993,342,-1933,380,-1864,378,-1802,343,-1739,311,-1672,289,-1606,262,-1552,216,-1504,164,-1452,115,-1390,82,-1320,78,-1249,81,-1179,70,-1116,39,-1061,-6,-1005,-49,-942,-83] },
    { w: 0.95, cart: 0, p: [-591,-418,-555,-478,-528,-544,-505,-610,-466,-669,-413,-717,-354,-755,-297,-797,-259,-856,-243,-925,-232,-995,-215,-1063,-171,-1118,-119,-1166,-76,-1221,-57,-1289,-45,-1359,-13,-1422,30,-1478] },
    { w: 0.95, cart: 0, p: [-654,42,-635,110,-606,173,-575,236,-558,303,-556,373,-569,442,-583,510,-567,578,-532,638,-490,694,-451,751,-435,818,-440,888,-435,958,-402,1018,-357,1072,-325,1134,-315,1203,-308,1272] }];
  const N = 1024, S = 512, ON = 512, OS = 4800; let HI, HO, JU, ED, PL, DI, PA, PI, PX, PW, PK;
  // plot kinds, from the baked map: 0 mirror water, 1 seedlings in water, 2 green rice, 3 ripe rice, 4 fallow mud, -1 not a paddy
  const at = (a, n, s, x, z) => { const u = clamp((x / s + .5) * n - .5, 0, n - 1.001), v = clamp((z / s + .5) * n - .5, 0, n - 1.001), i = u | 0, j = v | 0, p = u - i, q = v - j, k = j * n + i; return (a[k] * (1 - p) + a[k + 1] * p) * (1 - q) + (a[k + n] * (1 - p) + a[k + n + 1] * p) * q; };
  const inside = (x, z) => Math.abs(x) < 255 && Math.abs(z) < 255;
  G.h = (x, z) => inside(x, z) ? at(HI, N, S, x, z) : at(HO, ON, OS, x, z);
  G.jungle = (x, z) => inside(x, z) ? at(JU, N, S, x, z) : 1;
  G.plot = (x, z) => { if (!inside(x, z)) return null; const k = ((z / S + .5) * N | 0) * N + ((x / S + .5) * N | 0), c = PL[k]; return c < 30 ? null : { kind: Math.min(4, (c - 40) / 40 | 0), rnd: ((c - 40) % 40) / 24, edge: ED[k] / 255 * 4, id: PI[k], ang: PA[k] / 256 * Math.PI }; };
  G.dirt = (x, z) => inside(x, z) ? at(DI, N, S, x, z) / 255 : 0;
  // metres from the middle of the nearest path, 9 where there is none
  G.path = (x, z) => inside(x, z) ? Math.abs(at(PX, N, S, x, z)) : 9;
  // PX: metres to the left or right of the middle. PW: how worn. PK: how much of a track it still is, which dies away inside a camp. Where a path meets a stream its banks are cut down to a ford
  const layTrails = () => {
    const n = N * N, m = S / N, bx = river(4); PX = new Float32Array(n).fill(9); PW = new Float32Array(n); PK = new Float32Array(n); G.trails = [];
    for (const { w, cart, p } of TRAILS) {
      const k = []; for (let i = 0; i < p.length; i += 2) k.push([p[i] / 10, p[i + 1] / 10]);
      // on into the camp at either end, nearly to the middle
      for (const e of [0, 1]) { const q = e ? k[k.length - 1] : k[0]; for (const c of G.camps) { const r = Math.hypot(q[0] - c.x, q[1] - c.z); if (r > 30) continue; for (const d of [18, 11, 5]) { const v = [c.x + (q[0] - c.x) * d / r, c.z + (q[1] - c.z) * d / r]; e ? k.push(v) : k.unshift(v); } } }
      const line = [], cr = (a, b, c, d, t) => .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t * t * t);
      for (let i = 0; i + 1 < k.length; i++) { const a = k[Math.max(0, i - 1)], b = k[i], c = k[i + 1], d = k[Math.min(k.length - 1, i + 2)], s = Math.ceil(Math.hypot(c[0] - b[0], c[1] - b[1]) / .7); for (let j = 0; j < s; j++) line.push([cr(a[0], b[0], c[0], d[0], j / s), cr(a[1], b[1], c[1], d[1], j / s)]); }
      let s = 0; line.forEach((q, i) => { if (i) s += Math.hypot(q[0] - line[i - 1][0], q[1] - line[i - 1][1]); q[2] = s; const c = Math.min(...G.camps.map(c => Math.hypot(q[0] - c.x, q[1] - c.z))); q[3] = smooth(13, 25, c); q[4] = w * (.84 + .5 * (fbm(s * .06 + w * 50, cart * 9 + 2, 3) - .18)); });
      const wet = line.filter(q => G.h(q[0], q[1]) < .15 && Math.hypot(q[0] - bx, q[1] - 4) > 32); for (const q of line) q[5] = Math.min(...wet.map(v => Math.abs(v[2] - q[2])), 99);
      G.trails.push({ w, cart, line });
      const cut = new Map(), R = 5; for (let i = 0; i + 1 < line.length; i++) { const a = line[i], b = line[i + 1], dx = b[0] - a[0], dz = b[1] - a[1], l = Math.hypot(dx, dz) || 1, I = v => (v / S + .5) * N - .5;
        for (let gz = Math.max(0, Math.ceil(I(Math.min(a[1], b[1]) - R))); gz <= Math.min(N - 1, I(Math.max(a[1], b[1]) + R)); gz++) for (let gx = Math.max(0, Math.ceil(I(Math.min(a[0], b[0]) - R))); gx <= Math.min(N - 1, I(Math.max(a[0], b[0]) + R)); gx++) {
          const x = ((gx + .5) / N - .5) * S, z = ((gz + .5) / N - .5) * S, u = clamp(((x - a[0]) * dx + (z - a[1]) * dz) / (l * l)), ex = x - a[0] - dx * u, ez = z - a[1] - dz * u, d = Math.hypot(ex, ez), id = gz * N + gx, o = cut.get(id); if (d > R || o && o[0] <= d) continue; cut.set(id, [d, dx * ez - dz * ex < 0 ? -d : d, lerp(a[4], b[4], u), lerp(a[3], b[3], u), lerp(a[5], b[5], u)]); } }
      for (const [id, [d, sd, hw, kp, fd]] of cut) { const x = ((id % N + .5) / N - .5) * S, z = ((id / N | 0) + .5) / N * S - S / 2, bite = (noise(x * .8 + 5, z * .8) - .5) * .5, k = PL[id] >= 30 ? 0 : smooth(hw + .65, hw - .35, d + bite);
        if (d < Math.abs(PX[id])) { PX[id] = sd; PK[id] = kp * (cart ? 1 : -1); } PW[id] = Math.max(PW[id], k);
        if (PL[id] < 30 && HI[id] > .1) { HI[id] -= .13 * k * kp * smooth(.8, 1.6, HI[id]); if (fd < 14) HI[id] = lerp(HI[id], Math.min(HI[id], .12 + Math.max(0, fd - .5) * .21), smooth(hw + 2.6, hw + .2, d)); } }
    }
    // the map came with paths of its own, wide and all alike. Only the camps' round patches are kept, for wearCamps to cut to shape
    for (let i = 0; i < n; i++) { const x = ((i % N + .5) / N - .5) * S, z = ((i / N | 0) + .5) / N * S - S / 2; if (G.camps.every(c => Math.hypot(x - c.x, z - c.z) > 22)) DI[i] = PW[i] * 235; }
  };
  // the map came with a crop picked blindly for every plot, which looked like a chequerboard. Neighbours flood, plant and cut together, so here some plots are joined
  // into bigger ones, the bank between them levelled, and crops are dealt out in the order of the season: fallow, ripe, green, seedlings, open water. Next to ripe rice the green is already yellowing
  const layFarms = () => {
    const n = N * N, id = new Int32Array(n), st = new Int32Array(n), P = [], R = G.seeded(77), m = S / N;
    for (let s0 = 0; s0 < n; s0++) { const c = PL[s0]; if (c < 30 || id[s0]) continue; const k = P.length + 1; let t = 0, e = 0, x = 0, z = 0, y = 0, w = 0; st[t++] = s0; id[s0] = k; while (e < t) { const q = st[e++]; x += q % N; z += q / N | 0; if (ED[q] > 90) { y += HI[q]; w++; } for (const o of [q - 1, q + 1, q - N, q + N]) if (PL[o] === c && !id[o]) { id[o] = k; st[t++] = o; } } P.push({ up: P.length, a: t, x: x / t, z: z / t, y: w ? y / w : HI[s0], n: 1, w }); }
    const side = new Map(); for (let q = 0; q < n - N; q++) if (id[q]) for (const o of [q + 1, q + N]) if (id[o] && id[o] !== id[q]) { const a = Math.min(id[q], id[o]) - 1, b = Math.max(id[q], id[o]) - 1, k = a * 4096 + b; side.set(k, (side.get(k) || 0) + 1); }
    const top = i => { while (P[i].up !== i) i = P[i].up; return i; };
    for (const [k, len] of [...side].map(v => [R(), v]).sort((a, b) => a[0] - b[0]).map(v => v[1])) { const i = top(k / 4096 | 0), j = top(k % 4096); if (i === j) continue; const a = P[i], b = P[j], t = a.a + b.a; if (R() > .62 || !a.w || !b.w || Math.abs(a.y - b.y) > .22 || a.n + b.n > 4 || t * m * m > 1000 || len < .7 * Math.sqrt(Math.min(a.a, b.a))) continue;
      for (const v of ['x', 'z', 'y']) a[v] = (a[v] * a.a + b[v] * b.a) / t; a.a = t; a.n += b.n; b.up = i; }
    const own = P.map((p, i) => top(i)), L = P.filter((p, i) => p.up === i); for (const p of L) { const x = p.x * m - S / 2, z = p.z * m - S / 2; p.v = fbm(x * .013 + 3.7, z * .013 + 8.2, 2) + (R() - .5) * .16 + .16 * smooth(100, 25, Math.abs(x - river(z))); /* the low ground by the river is flooded first */ p.near = new Set(); } L.sort((a, b) => a.v - b.v);
    for (const k of side.keys()) { const a = P[own[k / 4096 | 0]], b = P[own[k % 4096]]; if (a !== b) { a.near.add(b); b.near.add(a); } }
    const to = [[4, .08], [3, .18], [2, .60], [1, .83], [0, 1.01]]; L.forEach((p, i) => { const u = (i + .5) / L.length, k = to.findIndex(t => u < t[1]), lo = k ? to[k - 1][1] : 0; let r = to[k][0] === 2 ? Math.round(23 * clamp(1 - (u - lo) / (to[k][1] - lo) + (R() - .5) * .25)) : R() * 24 | 0;
      // two plots side by side may not carry the same number, or they would be taken for one
      const used = new Set([...p.near].map(o => o.c)); for (let q = 0; q < 24; q++) { p.c = 40 + to[k][0] * 40 + (r + q) % 24; if (!used.has(p.c)) break; } });
    // how far in from the edge every cell now is, in cells: once down the map and once back up
    const D = new Float32Array(n); for (let q = 0; q < n; q++) { if (id[q]) id[q] = own[id[q] - 1] + 1; D[q] = 99; }
    for (let q = N + 1; q < n - N - 1; q++) { const k = id[q]; if (!k) continue; for (const [o, d] of [[-1, 1], [1, 1], [-N, 1], [N, 1]]) if (id[q + o] !== k) D[q] = .5; for (const [o, d] of [[-1, 1], [-N, 1], [-N - 1, 1.41], [-N + 1, 1.41]]) if (id[q + o] === k) D[q] = Math.min(D[q], D[q + o] + d); }
    for (let q = n - N - 2; q > N; q--) { const k = id[q]; if (!k) continue; for (const [o, d] of [[1, 1], [N, 1], [N + 1, 1.41], [N - 1, 1.41]]) if (id[q + o] === k) D[q] = Math.min(D[q], D[q + o] + d);
      const p = P[k - 1]; PL[q] = p.c; if (p.n < 2) continue; const d = D[q] * m, was = ED[q], now = Math.min(255, d / 4 * 255); if (now > was) ED[q] = now; const f = smooth(.5, 1.1, d); HI[q] = lerp(HI[q], p.y, f); JU[q] *= 1 - f; }
  };
  // the town stands on level ground: every paddy it reaches is filled in, and the scrub cleared
  const layTown = () => { const n = N * N, m = S / N, ca = Math.cos(TOWN.a), sa = Math.sin(TOWN.a), out = i => { const x = ((i % N + .5) / N - .5) * S - TOWN.x, z = ((i / N | 0) + .5) / N * S - S / 2 - TOWN.z; return Math.max(Math.abs(x * ca + z * sa) - TW, Math.abs(z * ca - x * sa) - TD); }, st = []; let y = 0, k = 0;
    for (let i = 0; i < n; i++) if (out(i) < 0) { y += Math.max(.9, HI[i]); k++; if (PL[i] >= 30) st.push(i); } y /= k;
    while (st.length) { const q = st.pop(), c = PL[q]; if (c < 30) continue; PL[q] = 0; ED[q] = 0; for (const o of [q - 1, q + 1, q - N, q + N]) if (PL[o] === c) st.push(o); }
    for (let i = 0; i < n; i++) { const d = out(i); if (d > 12) continue; const f = smooth(12, 0, d); HI[i] = lerp(HI[i], y + .12, f * smooth(-.4, .5, HI[i])); JU[i] *= 1 - smooth(9, -2, d); } };
  G.wetAt = (x, z) => { const p = G.plot(x, z); return G.h(x, z) < .1 || !!p && p.kind < 2 && p.edge > .9; };
  G.isOpen = (x, z) => G.h(x, z) > .7 && Math.hypot(x, z) < 225;

  const pixels = async name => { const b = await createImageBitmap(G.blobs[name], { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }), c = document.createElement('canvas'); c.width = b.width; c.height = b.height; const k = c.getContext('2d', { willReadFrequently: true }); k.drawImage(b, 0, 0); return k.getImageData(0, 0, b.width, b.height); };
  G.pixels = pixels;
  G.prepLand = async () => {
    const [h, f, o] = await Promise.all(['land_h', 'land_f', 'land_o'].map(pixels)), n = N * N; HI = new Float32Array(n); JU = new Float32Array(n); ED = new Uint8Array(n); PL = new Uint8Array(n); DI = new Uint8Array(n); HO = new Float32Array(ON * ON);
    for (let i = 0; i < n; i++) { HI[i] = (h.data[i * 4] * 256 + h.data[i * 4 + 1]) / 65535 * 80 - 8; JU[i] = h.data[i * 4 + 2] / 255; ED[i] = f.data[i * 4]; PL[i] = f.data[i * 4 + 1]; DI[i] = f.data[i * 4 + 2]; }
    for (let i = 0; i < ON * ON; i++) HO[i] = (o.data[i * 4] * 256 + o.data[i * 4 + 1]) / 65535 * 600 - 8;
    layTown(); layTrails(); G.wearCamps(DI, N, S, PW);
    layFarms();
    // which way each plot lies: the bunds give two directions a right angle apart, the long side picks one. Rows of rice follow it
    PA = new Uint8Array(n); PI = new Uint16Array(n); G.plots = []; const st = new Int32Array(n); for (let s0 = 0; s0 < n; s0++) { const c = PL[s0]; if (c < 30 || PI[s0]) continue; const id = G.plots.length + 1; let t = 0, e = 0, C = 0, D = 0, mx = 0, mz = 0, xx = 0, zz = 0, xz = 0; st[t++] = s0; PI[s0] = id; while (e < t) { const k = st[e++], i = k % N, j = k / N | 0; mx += i; mz += j; if (i > 0 && j > 0 && i < N - 1 && j < N - 1) { const gx = ED[k + 1] - ED[k - 1], gz = ED[k + N] - ED[k - N], m = gx * gx + gz * gz; if (m > 200 && ED[k] < 250) { const x2 = (gx * gx - gz * gz) / m, y2 = 2 * gx * gz / m; C += x2 * x2 - y2 * y2; D += 2 * x2 * y2; } for (const q of [k - 1, k + 1, k - N, k + N]) if (PL[q] === c && !PI[q]) { PI[q] = id; st[t++] = q; } } }
      mx /= t; mz /= t; let r = 0; for (let q = 0; q < t; q++) { const x = st[q] % N - mx, z = (st[q] / N | 0) - mz; xx += x * x; zz += z * z; xz += x * z; r = Math.max(r, x * x + z * z); } const a = Math.atan2(D, C) / 4, l = Math.atan2(2 * xz, xx - zz) / 2; let g = Math.abs(Math.cos(a - l)) > .707 ? a : a + Math.PI / 2; g = (g + 2 * Math.PI) % Math.PI; const b = Math.round(g / Math.PI * 256) & 255; for (let q = 0; q < t; q++) PA[st[q]] = b; G.plots.push({ id, kind: Math.min(4, (c - 40) / 40 | 0), x: ((mx + .5) / N - .5) * S, z: ((mz + .5) / N - .5) * S, r: Math.sqrt(r) * S / N + .5, ang: b / 256 * Math.PI, area: t * (S / N) ** 2 }); }
    // ground textures go into two array textures: colour (alpha = occlusion) and normal
    const names = ['grass', 'litter', 'mud', 'dirt', 'rice'], C = [], M = []; for (const k of names) { C.push((await pixels('gr_' + k + '_c')).data); M.push((await pixels('gr_' + k + '_n')).data); }
    // the shade between blades, leaves and clods is kept in the blue of the normal map. It goes into the colour's alpha, every layer brought to the same middle so that none wins everywhere, and trodden earth kept the flattest
    C.forEach((c, j) => { const m = M[j]; let a = 0, v = 0; const n = c.length / 4; for (let i = 0; i < n; i++) a += m[i * 4 + 2]; a /= n; for (let i = 0; i < n; i++) v += (m[i * 4 + 2] - a) ** 2; const k = [40, 40, 30, 9, 40][j] / Math.max(12, Math.sqrt(v / n)); for (let i = 0; i < n; i++) c[i * 4 + 3] = clamp(153 + (m[i * 4 + 2] - a) * k, 8, 255); });
    const w = Math.round(Math.sqrt(C[0].length / 4)), pack = (L, srgb) => { const d = new Uint8Array(w * w * 4 * L.length); L.forEach((a, i) => d.set(a, i * w * w * 4)); const t = new THREE.DataArrayTexture(d, w, w, L.length); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.needsUpdate = true; return t; };
    G.gndC = pack(C, true); G.gndN = pack(M, false);
  };

  // broad ground colour, baked once; grass and rice read it so tufts always match the soil or crop around them
  G.bakeTint = r => { const U = G.U, rt = new THREE.WebGLRenderTarget(512, 512, { depthBuffer: false, type: THREE.HalfFloatType }), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, uniforms: { uLand: U.uLand, uPlot: U.uPlot, uGC: U.uGC }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `varying vec2 u;uniform sampler2D uLand,uPlot;uniform mediump sampler2DArray uGC;${G.NOISE}vec3 av(float i){return textureLod(uGC,vec3(.5,.5,i),9.).rgb;}
    void main(){vec2 q=(u-.5)*512.;vec4 L=texture2D(uLand,u);float mac=fb(q*.031),mid=fb(q*.13+7.),dry=smoothstep(.42,.68,mac*.7+mid*.3);vec3 cg=av(0.)*mix(vec3(.86,.98,.8),vec3(1.62,1.24,.98),dry)*(.72+.56*mid);
      cg=mix(cg,av(1.)*vec3(.8,.95,.62),smoothstep(.35,.8,L.a)*.5);float wm=smoothstep(1.5,.4,L.r);cg=mix(cg,av(0.)*vec3(.95,1.05,.7)*.85,wm*.6);
      float code=texture2D(uPlot,u).r*255.;if(code>30.&&L.g>.6){float kind=floor((code-40.)/40.),rn=fract((code-40.)/40.)*1.6;vec3 r=av(4.);if(kind<1.5)cg=r*vec3(1.45,1.5,.75);else if(kind<2.5)cg=r*mix(vec3(.98,1.02,.66),vec3(1.34,1.18,.70),rn)*(.75+.5*mid);else if(kind<3.5)cg=(r*.55+dot(r,vec3(.5)))*vec3(1.28,.98,.42)*(.85+.4*mid);}
      gl_FragColor=vec4(cg,1.);}` })); m.frustumCulled = false; sc.add(m); const o = r.getRenderTarget(); r.setRenderTarget(rt); r.render(sc, cam); r.setRenderTarget(o); U.uTint = { value: rt.texture }; };

  G.buildLand = (scene, low) => {
    const U = G.U, half = THREE.DataUtils.toHalfFloat;
    { const d = new Uint16Array(N * N * 4); for (let i = 0; i < N * N; i++) { d[i * 4] = half(HI[i]); d[i * 4 + 1] = half(ED[i] / 255 * 4); d[i * 4 + 2] = half(DI[i] / 255); d[i * 4 + 3] = half(JU[i]); } const t = new THREE.DataTexture(d, N, N, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.uLand = { value: t }; }
    { const d = new Uint8Array(N * N * 2); for (let i = 0; i < N * N; i++) { d[i * 2] = PL[i]; d[i * 2 + 1] = PA[i]; } const t = new THREE.DataTexture(d, N, N, THREE.RGFormat); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; U.uPlot = { value: t }; }
    { const d = new Uint16Array(N * N * 2); for (let i = 0; i < N * N; i++) { d[i * 2] = half(PX[i]); d[i * 2 + 1] = half(PK[i]); } const t = new THREE.DataTexture(d, N, N, THREE.RGFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.uPath = { value: t }; }
    U.uGC = { value: G.gndC }; U.uGN = { value: G.gndN }; U.uCan = { value: null }; U.uFar = { value: null }; U.uRefl = { value: null }; U.uReflM = { value: new THREE.Matrix4() }; U.uReflOn = { value: 0 }; U.uFocus = { value: new THREE.Vector3() }; U.uWave = { value: G.tex.wave_n };

    // ---------- shared water look ----------
    const WATER = G.WATERLIB = `uniform sampler2D uRefl,uWave;uniform mat4 uReflM;uniform float uReflOn;
    vec2 rings(vec2 p,float t){vec2 s=vec2(0.);for(int k=0;k<2;k++){vec2 q=p*(k==0?1.35:2.3)+float(k)*7.3,c=floor(q),f=fract(q)-.5;float r=fract(sin(dot(c,vec2(127.1,311.7)))*43758.5),a=fract(t*(1.1+.5*r)+r*17.);vec2 o=(vec2(fract(r*91.7),fract(r*47.3))-.5)*.4;f-=o;float d=length(f),w=d-a*.30;s+=f/max(d,.01)*sin(w*70.)*exp(-w*w*900.)*(1.-a)*step(d,.3);}return s;}
    vec2 wv(vec2 p){return texture2D(uWave,p).xy*2.-1.;}
    // look the mirrored scene up along the actual reflected ray, so ripples bend it the right way and paddies at any height still line up
    vec4 mirror(vec3 P,vec3 R,float blur){if(uReflOn<.5){vec3 sk=skyBase(R);float tr=smoothstep(.015,.24,R.y+.05*sin(P.z*.21+sin(P.x*.13)*2.));return vec4(mix(sk*vec3(.17,.20,.11),sk,tr),0.);} /* no mirror pass: low rays meet the tree line, not the sky */vec4 q=uReflM*vec4(P+R*46.,1.);vec2 uv=q.xy/q.w;vec4 r=textureLod(uRefl,clamp(uv,.002,.998),blur);/* past the edge of the mirror picture its last row is drawn out and let go slowly, or a tall tree ends in a ruled line */ float in_=smoothstep(-.10,.01,min(uv.x,1.-uv.x))*smoothstep(-.42,.0,min(uv.y,1.-uv.y))*step(0.,q.w);if(in_<1.)r.rgb=mix(skyBase(R),r.rgb,in_); /* the sky is only worked out where the mirror picture runs out */ return vec4(r.rgb,r.a*in_);}
    // ripples too small to draw still tilt the surface every which way: the reflection smears up and down, hardly sideways. sg is the spread of those slopes
    vec4 mirrorSoft(vec3 P,vec3 V,vec3 n,float sg,float blur){vec3 h=normalize(vec3(V.x,0.,V.z)+1e-4);vec4 a=vec4(0.);float w=0.;for(int i=0;i<7;i++){float k=(float(i)-3.)*.55,g=exp(-k*k*.5);vec3 m=normalize(n+h*(k*sg));float c=dot(m,V);g*=smoothstep(-.02,.12,c);vec3 R=reflect(-V,m);R.y=abs(R.y)+.004;a+=min(mirror(P,normalize(R),blur),vec4(9.))*g;w+=g;}return a/max(w,1e-3);}`;

    // ---------- terrain mesh: an even grid on the valley floor, growing rings outside ----------
    const M = low ? 256 : 384, step = S / M, pos = [], nor = [], e = 1.2, vn = (x, z) => { const r = Math.hypot(x, z), d = r > 250 ? 9 : e, a = G.h(x + d, z) - G.h(x - d, z), b = G.h(x, z + d) - G.h(x, z - d), l = 1 / Math.hypot(a, 2 * d, b); return [-a * l, 2 * d * l, -b * l]; };
    const vert = (x, z) => { pos.push(x, G.h(x, z), z); nor.push(...vn(x, z)); };
    for (let j = 0; j <= M; j++) for (let i = 0; i <= M; i++) vert(clamp(-S / 2 + i * step, -255.4, 255.4), clamp(-S / 2 + j * step, -255.4, 255.4));
    const per = M * 4, edge = []; for (let i = 0; i < M; i++) edge.push([i, 0]); for (let i = 0; i < M; i++) edge.push([M, i]); for (let i = M; i > 0; i--) edge.push([i, M]); for (let i = M; i > 0; i--) edge.push([0, i]);
    // rings never stand more than 14 m apart out to 1100 m, or the hills lose the shape their trees were planted on. Past 400 m every second point round the ring is left out to pay for it. Phones keep wide rings
    const rings = []; for (let r = 255.4, d = step * 1.3; r < 2350; d = low ? d * 1.16 : r < 1100 ? Math.min(d * 1.1, 14) : d * 1.12) { r += d; rings.push(r); } const HALF = low ? 1e9 : rings.findIndex(r => r > 400), ringAt = []; for (let q = 0, a = pos.length / 3; q < rings.length; q++) { ringAt.push(a); a += q < HALF ? per : per / 2; }
    rings.forEach((r, q) => { for (let t = 0; t < per; t += q < HALF ? 1 : 2) { const [i, j] = edge[t], x = -1 + 2 * i / M, z = -1 + 2 * j / M, l = Math.hypot(x, z), k = lerp(1, 1 / l, smooth(260, 900, r)); vert(x * r * k, z * r * k); } });
    const P = new THREE.Float32BufferAttribute(pos, 3), NN = new THREE.Float32BufferAttribute(nor, 3), idx = [];
    const chunk = (list) => { const g = new THREE.BufferGeometry(); g.setAttribute('position', P); g.setAttribute('normal', NN); g.setIndex(list); const b = new THREE.Box3(), v = new THREE.Vector3(); for (const i of list) b.expandByPoint(v.fromBufferAttribute(P, i)); g.boundingBox = b; g.boundingSphere = b.getBoundingSphere(new THREE.Sphere()); return g; };
    const CN = 6, cs = M / CN | 0; for (let cj = 0; cj < CN; cj++) for (let ci = 0; ci < CN; ci++) { const l = []; for (let j = cj * cs; j < (cj === CN - 1 ? M : (cj + 1) * cs); j++) for (let i = ci * cs; i < (ci === CN - 1 ? M : (ci + 1) * cs); i++) { const a = j * (M + 1) + i, b = a + 1, c = a + M + 1, d = c + 1; l.push(a, c, b, b, c, d); } idx.push(l); }
    const ringI = (r, k) => r < 0 ? edge[k % per][1] * (M + 1) + edge[k % per][0] : ringAt[r] + (r < HALF ? k % per : (k % per) >> 1); for (let q = 0; q < 8; q++) { const l = []; for (let r = -1; r < rings.length - 1; r++) for (let k = q * per / 8, w = r + 1 < HALF ? 1 : 2; k < (q + 1) * per / 8; k += w) { const a = ringI(r, k), b = ringI(r, k + w), c = ringI(r + 1, k), d = ringI(r + 1, k + w); if (w > 1 && r < HALF) { const m = ringI(r, k + 1); l.push(a, m, c, m, d, c, m, b, d); } else l.push(a, b, c, b, d, c); } idx.push(l); }
    // the ground as it is drawn, rather than as it is mapped: far trees stand on this, so none hangs in the air or sinks where the rings are wide apart
    G.hMesh = (x, z) => { const ax = Math.abs(x), az = Math.abs(z), m = Math.max(ax, az); if (m <= 255.4) return G.h(x, z); const D = Math.hypot(x, z), l = D / m, far = r => r * lerp(l, 1, smooth(260, 900, r)); let a = -1, b = rings.length - 1; if (D >= far(rings[b])) return G.h(x, z); while (b - a > 1) { const c = a + b >> 1; if (far(rings[c]) < D) a = c; else b = c; }
      const u = x / m, v = z / m, on = r => { const R = far(r) / l; return G.h(u * R, v * R); }, r0 = a < 0 ? 255.4 : rings[a], d0 = far(r0), t = (D - d0) / (far(rings[b]) - d0); return lerp(on(r0), on(rings[b]), t); };

    const mat = G.mat(new THREE.MeshLambertMaterial({}), function landHook(s) {
      for (const k of ['uLand', 'uPlot', 'uPath', 'uGC', 'uGN', 'uCan', 'uFar', 'uRefl', 'uReflM', 'uReflOn', 'uFocus', 'uWave', 'uGlow', 'uFlash', 'uSunL', 'uAmbL']) s.uniforms[k] = U[k];
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW,vNw;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;vNw=normal;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
        varying vec3 vW,vNw;uniform sampler2D uLand,uPlot,uPath,uCan,uFar;uniform mediump sampler2DArray uGC,uGN;uniform float uRain,uFlash,uGlow;uniform vec3 uFocus,uSunL,uAmbL;
        vec3 gNw;float gWet,gOcc,gFarS;${G.NOISE}
        // treetops from above: how domed, which way the dome leans, and a number for each tree
        vec4 crowns(vec2 p){vec2 i=floor(p);vec4 b=vec4(-1.);for(int y=-1;y<2;y++)for(int x=-1;x<2;x++){vec2 c=i+vec2(x,y);float r=h21(c),s=.62+.42*fract(r*57.3);vec2 d=(p-c-.2-.6*vec2(r,fract(r*91.7)))/s;float h=(1.-dot(d,d))*s;if(h>b.x)b=vec4(h,d,fract(r*13.7));}return b;}${G.BURNLIB}`).replace('#include <fog_pars_fragment>', `#include <fog_pars_fragment>\n${G.SKYFN}${WATER}${G.FLARELIB}
        // each layer is sampled twice at different turns and sizes so the tile never shows
        // the same for soils that are only fetched where they show: the slopes are measured beforehand (gX, gY), because a graphics card cannot measure them inside a branch. Past 230 m the grain is not lit, so it is not fetched
        vec3 gX,gY;bool gNear;const mat2 LT=mat2(.809,.588,-.588,.809);
        vec4 layIf(float i,vec2 q,vec2 qx,vec2 qy,float s,float k,out vec2 n){n=vec2(0.);vec2 a=q/s,b=LT*q/(s*1.73)+.37,ax=qx/s,ay=qy/s,bx=LT*qx/(s*1.73),by=LT*qy/(s*1.73);vec4 A=textureGrad(uGC,vec3(a,i),ax,ay),B=textureGrad(uGC,vec3(b,i),bx,by);float m=smoothstep(.35,.65,k+(A.a-B.a)*.5);if(gNear){vec2 na=textureGrad(uGN,vec3(a,i),ax,ay).xy*2.-1.,nb=mat2(.809,-.588,.588,.809)*(textureGrad(uGN,vec3(b,i),bx,by).xy*2.-1.);n=mix(na,nb,m);}return mix(A,B,m);}`)
        .replace('#include <color_fragment>', `{
        vec2 q=vW.xz,uv=q/${S}.+.5;bool in_=max(abs(q.x),abs(q.y))<255.;vec4 L=in_?texture2D(uLand,uv):vec4(vW.y,0.,0.,1.);float dist=length(vFogV);
        float mid=fb(q*.13+7.),hill=smoothstep(215.,300.,length(q));gX=dFdx(vW);gY=dFdy(vW);gNear=dist<230.;gWet=0.;vec3 c=vec3(0.);vec2 pc=in_?texture2D(uPlot,uv).rg:vec2(0.);float fp=max(length(gX.xz),length(gY.xz)); /* how much ground one pixel covers */
        // relief straight from the height map, so banks and bunds stay crisp
        gNw=normalize(vNw);if(in_){float e=.5/${S}.;float hx=texture2D(uLand,uv+vec2(e,0.)).r-texture2D(uLand,uv-vec2(e,0.)).r,hz=texture2D(uLand,uv+vec2(0.,e)).r-texture2D(uLand,uv-vec2(0.,e)).r;gNw=normalize(mix(gNw,normalize(vec3(-hx,.5,-hz)),smoothstep(190.,60.,dist)*.9));}
        // far hills are treetops and nothing else: none of the soil below would be seen
        if(in_||gNear||hill<1.||vW.y<=1.4){
        float mac=fb(q*.031),mic=vn(q*.37),steep=1.-gNw.y;float wj=smoothstep(.25,.7,L.a+(mid-.5)*.5);
        float wd=L.b<=0.?0.:smoothstep(.28,.72,L.b+(mid-.5)*.34+(vn(q*1.7)-.5)*.46+(vn(q*5.1)-.5)*.34)*smoothstep(.0,.2,L.b);
        float wm=max(smoothstep(1.7,.5,vW.y+(mid-.5)*1.2),smoothstep(.16,.34,steep)*step(vW.y,4.));if(!in_)wm=smoothstep(1.4,.3,vW.y);
        // is this a paddy, and are we so far inside it that the open ground round it does not show?
        float code=pc.r*255.;bool pad=code>30.&&L.g>.35;float kind=9.,ed=0.,inn=0.;if(pad){kind=floor((code-40.)/40.);ed=L.g+(mic-.5)*.22+(vn(q*1.45+5.)-.5)*.26+(vn(q*4.7)-.5)*.10;inn=kind<1.5?smoothstep(.86-fp*.25,.93+fp*.25,ed):smoothstep(.74,1.,ed);}
        bool full=inn>=1.&&uRain<=0.,muddy=pad&&(kind<1.5||kind>3.5);
        float worn=smoothstep(.60,.74,vn(q*.33+40.)*.7+(vn(q*.85+3.)*.5+vn(q*2.1)*.32+vn(q*5.3)*.18)*.4);
        vec2 nG=vec2(0.),nL=nG,nM=nG,nD=nG,nR=nG;vec4 g=vec4(0.),l=g,m=g,d=g;if(!full||kind>3.5)g=layIf(0.,q,gX.xz,gY.xz,5.,mic,nG);if((wj>0.||steep>.10&&vW.y<6.)&&!full)l=layIf(1.,q,gX.xz,gY.xz,4.6,mic,nL);if(muddy||wm>0.&&!full)m=layIf(2.,q,gX.xz,gY.xz,7.,mic,nM);if((wd>0.||worn>0.)&&(!full||kind>3.5))d=layIf(3.,q,gX.xz,gY.xz,6.5,mic,nD);
        float dry=smoothstep(.42,.68,mac*.7+mid*.3);vec3 cg=g.rgb*mix(vec3(.86,.98,.8),vec3(1.62,1.24,.98),dry)*(.72+.56*mid);
        vec3 cl=l.rgb*mix(vec3(.62,.72,.5),vec3(.95,.95,.8),mid),cm=m.rgb*mix(vec3(.85),vec3(1.12,1.06,.95),mid),cd=d.rgb*(.62+.5*mid)*vec3(.92,.86,.82);
        // where most feet go the red is worn off it and it lies pale and dusty
        if(wd>0.)cd=mix(cd,dot(cd,vec3(.36,.44,.2))*vec3(1.42,1.02,.70),.25+.5*smoothstep(.35,.65,fb(q*.19+31.)));
        float grit=1.;
        vec4 w=vec4(1.,wj*1.6,wm*2.4,wd*2.2);w*=vec4(.3+g.a,.3+l.a,.3+m.a,.4+d.a);w.x*=(1.-wj*.8)*(1.-wm)*(1.-wd);w=max(w-max(max(w.x,w.y),max(w.z,w.w))*.45,0.);w/=max(w.x+w.y+w.z+w.w,1e-5);grit=dot(w,vec4(g.a,l.a,m.a,d.a));
        { // open ground: tussocks, straw and worn earth, so it never reads as lawn from the air
          float tu=vn(q*.85+3.)*.5+vn(q*2.1)*.32+vn(q*5.3)*.18,pt=fb(q*.055+20.);cg*=mix(.52,1.32,smoothstep(.30,.68,tu));cg=mix(cg,dot(cg,vec3(.4))*vec3(1.45,1.12,.55),smoothstep(.46,.70,pt+(tu-.5)*.5)*.55);cg=mix(cg,cd*.85,worn*.55);}
        c=cg*w.x+cl*w.y+cm*w.z+cd*w.w;vec2 nn=nG*w.x*.8+nL*w.y+nM*w.z*1.2+nD*w.w*1.2;
        // paths: two wheel ruts with a green strip between them, or one smooth hollow where people walk in file
        if(in_&&wd>0.&&!full){vec2 pt=texture2D(uPath,uv).rg;float kc=max(pt.g,0.)*wd,kf=max(-pt.g,0.)*wd;if(kc+kf>.01){
          float ax=pt.r+(vn(q*.45+60.)-.5)*.34,aa=abs(ax),e=.5/${S}.;vec2 ac=vec2(texture2D(uPath,uv+vec2(e,0.)).r-texture2D(uPath,uv-vec2(e,0.)).r,texture2D(uPath,uv+vec2(0.,e)).r-texture2D(uPath,uv-vec2(0.,e)).r);ac/=max(length(ac),.2);
          // too thin to draw from far off, a rut is spread wider and fainter instead, so it never crawls
          float rw=max(.21,fp*.8),t=(aa-.76)/rw,dep=.55+.65*vn(q*.31+13.),rut=exp(-t*t)*.21/rw*dep*kc,rim=exp(-pow((aa-1.12)/max(.16,fp*.8),2.))*min(1.,.16/max(fp*.8,.01))*kc;
          float mane=smoothstep(.50+fp,.16-fp*.2,aa)*kc*smoothstep(.30,.48,fb(q*.16+3.)+(vn(q*3.1)-.5)*.40);
          float mid2=exp(-ax*ax*3.2)*kf;
          c=mix(c,c*vec3(1.22,1.20,1.14),clamp(rim*.8+mid2,0.,1.));c=mix(c,cg*.95,mane*.80);c*=1.-min(rut*.52,.7);
          float sl=(rut*t*.62*sign(ax)+ax*mid2*.35)*smoothstep(.5,.15,fp);nn=nn*(1.-.4*max(mid2,min(rut,1.)))+vec2(-ac.x,ac.y)*sl;
          // rain lies in the ruts where the ground is low
          float pu=smoothstep(.0,.10,fb(q*.17+77.+sign(ax)*9.)+(vn(q*1.6)-.5)*.16-mix(.66,.47,uRain))*smoothstep(.40,.80,rut+(vn(q*3.7)-.5)*.55);c*=1.-.45*pu;gWet=max(gWet,pu*mix(.55,.8,uRain));}}
        // damp and darker toward the waterline
        c*=mix(1.,.5,smoothstep(.75,.02,vW.y));gWet=max(gWet,smoothstep(.45,.0,vW.y)*.6);
        // cut banks: rain grooves down the face, bedding bands, a dark undercut below the turf
        {float bank=smoothstep(.10,.30,steep)*step(vW.y,6.);if(bank>.01&&!full){
          // the face is textured from the side, whichever way it looks, and never from above, which would drag every grain down it
          vec3 aw=pow(abs(gNw)+.001,vec3(4.));aw/=aw.x+aw.y+aw.z;vec2 nx,nz,ny;vec4 kx=layIf(2.,vec2(vW.z,vW.y*1.25),gX.zy*vec2(1.,1.25),gY.zy*vec2(1.,1.25),3.4,mic,nx),kz=layIf(2.,vec2(vW.x+17.,vW.y*1.25),gX.xy*vec2(1.,1.25),gY.xy*vec2(1.,1.25),3.4,mic,nz),ky=layIf(3.,q,gX.xz,gY.xz,3.1,mic,ny),k1=kx*aw.x+kz*aw.z+ky*aw.y;float ka=mix(1.,k1.a*1.67,.6);vec2 kn=nx*aw.x+nz*aw.z+ny*aw.y;
          // it falls away in slabs: wide bays and shoulders, thin bedding that wanders, short gullies that start and stop, and wet earth low down
          float along=q.x*.8+q.y*.6,sl=fb(q*.16+vec2(3.,vW.y*.10)),bd=vn(vec2(vW.y*3.1+fb(q*.12)*5.,along*.10))*.6+vn(vec2(vW.y*8.5+fb(q*.2+5.)*6.,along*.22))*.4,gu=smoothstep(.55,.80,vn(vec2(along*.85+vW.y*.5,vW.y*.55+sl*4.)))*smoothstep(.42,.62,sl),pk=vn(q*2.3+vW.y*2.7)*.5+vn(q*5.9-vW.y*6.1)*.5;
          vec3 clay=mix(vec3(.070,.044,.026),vec3(.165,.110,.064),clamp(sl*1.5-.25,0.,1.));clay=mix(clay,vec3(.120,.098,.070),smoothstep(.55,.75,bd)*.55);clay*=.62*(.18+1.65*ka*ka+.35*ka)*(.42+1.15*pk)*(1.-.6*gu)*mix(.55,1.,smoothstep(.25,1.5,vW.y+sl));
          float turf=smoothstep(.44,.62,vn(q*.75+9.)*.40+pk*.30+sl*.42+(vW.y-1.3)*.16-steep*.12);clay=mix(clay,mix(cg*.7,cl*.8,smoothstep(.4,.6,sl))*(.40+.9*pk),turf*.94);c=mix(c,clay,bank*.92);nn=mix(nn,kn*2.2+vec2(pk-.5,bd-.5)*1.1,bank*.85);}}
        c*=mix(1.,.55,smoothstep(.55,.04,vW.y)*step(vW.y,1.));
        // paddies
        if(kind<1.5)c*=mix(1.,.34,smoothstep(.40,.84,ed));if(pad&&inn>0.){float rn=fract((code-40.)/40.)*1.6;
          float pa=pc.g*3.2125;vec2 pd=vec2(cos(pa),sin(pa));float rowc=dot(q,vec2(-pd.y,pd.x));vec3 fc;vec2 fn;vec4 r=vec4(0.);if(!muddy)r=layIf(4.,q,gX.xz,gY.xz,4.,mic,nR);grit=mix(grit,kind<1.5||kind>3.5?m.a:r.a,inn);
          if(kind<1.5){ // still water over a puddled bed. The bed is uneven: shallows turn pale, and in some plots a few smears of mud stand clear
            float bed=fb(q*.15+rn*40.)*.72+vn(q*.85+rn*9.)*.18+vn(q*3.3)*.10,lo=rn>.55?.57:.66,mudl=smoothstep(lo-fp*.10,lo+.03+fp*.10,bed),shal=smoothstep(lo-.16,lo,bed);
            // stirred silt hangs in clouds, brown where it is thick, and the harrow leaves soft lines along the plot
            float cl1=smoothstep(.28,.72,fb(q*.11+rn*20.+fb(q*.06+rn*7.)*1.6)),hr=vn(vec2(rowc*1.9,dot(q,pd)*.16)+rn*30.);
            vec3 silt=mix(vec3(.070,.052,.028),vec3(.165,.116,.063),cl1*.8+hr*.22-.03);fc=mix(mix(silt,cm*.50,shal*.6),cm*vec3(.92,.84,.70)*.62,mudl);fn=nM*.8*mudl;gWet=max(gWet,inn*(1.-mudl*.55));
            // seedlings too far off to draw one by one: rows of green haze over the water, thin or drowned in places
            float stand=smoothstep(.30,.52,fb(q*.085+rn*31.)*.72+fb(q*.33+rn*9.)*.28);float cov=kind>.5?stand*(1.-mudl*.6)*.42*smoothstep(60.,118.,dist)*(.8+.5*(sin(rowc*12.566)*.5+.5)*smoothstep(170.,70.,dist)):0.;
            float weed=rn>.3&&rn<.7?smoothstep(.62,.70,fb(q*.13+rn*77.)*.7+vn(q*1.9)*.3)*smoothstep(1.9,.9,ed+vn(q*.4)*1.2)*.75:0.;cov=max(cov,weed);if(cov>0.)r=layIf(4.,q,gX.xz,gY.xz,4.,mic,nR);fc=mix(fc,mix(r.rgb*vec3(1.05,1.10,.66),vec3(.070,.098,.024),.45),cov);gWet*=1.-cov*.72;}
          else if(kind<2.5){fc=r.rgb*mix(vec3(.98,1.02,.66),vec3(1.34,1.18,.70),rn)*(.75+.5*mid);fn=nR;float pat=fb(q*.055+rn*50.);fc*=mix(vec3(.74,.80,.82),vec3(1.24,1.10,.88),smoothstep(.32,.68,pat));fc*=1.-(.5-.5*sin(rowc*14.96))*.34*smoothstep(150.,60.,dist);float thin=smoothstep(.40,.27,fb(q*.11+rn*17.)*.65+vn(q*.9)*.35);fc=mix(fc,vec3(.075,.062,.038),thin*.75);gWet=max(gWet,inn*thin*.75);}
          else if(kind<3.5){fc=(r.rgb*.55+dot(r.rgb,vec3(.5)))*vec3(1.28,.98,.42)*(.85+.4*mid);fn=nR;}
          else{fc=mix(cm*vec3(1.15,1.05,.95),cg*vec3(1.12,1.02,.8),smoothstep(.30,.58,mid*.6+vn(q*.55+rn*20.)*.4)*.9);fn=nM;}
          c=mix(c,fc,inn);nn=mix(nn,fn,inn);if(kind<1.5)gNw=normalize(mix(gNw,vec3(0.,1.,0.),inn*.96));}
        {float wr=uRain*(w.z+w.w*.8);c*=mix(vec3(1.),vec3(.82,.62,.50),wr*.8);gWet=max(gWet,wr*mix(.30,.70,smoothstep(.50,.36,mid)));}gWet*=1.-smoothstep(.06,.22,steep);
        // the hills: canopy colour shows between the trees
        c=mix(c,vec3(.022,.034,.011)*(.6+.8*mid),hill*wj*.92*step(hill,.01));
        // close to, every hollow between blades and clods is in shade
        c*=mix(1.,mix(.52,1.32,grit),smoothstep(140.,50.,dist)*(1.-gWet));
        {float bn=burnAt(q,(mic-.5)*6.+(vn(q*1.3)-.5)*4.+(vn(q*3.1)-.5)*2.);if(bn>.01)c=mix(c,vec3(.020,.017,.014)*(.6+.9*vn(q*2.3))+c*.10,bn*.92*(1.-min(gWet*1.4,1.)));}
        nn*=smoothstep(230.,40.,dist)*.9;gNw=normalize(gNw+vec3(nn.x,0.,-nn.y)*(1.-gWet));}
        {float hw=hill*smoothstep(.25,.7,L.a+(mid-.5)*.5);if(hw>.01){vec4 cr=crowns(q/7.5);float top=smoothstep(0.,.75,cr.x);vec3 lf=mix(vec3(.034,.056,.017),vec3(.082,.098,.034),cr.w*.6+mid*.4);c=mix(c,lf*(.16+1.05*top)*(.75+.5*vn(q*1.1)),hw);gNw=normalize(gNw+vec3(cr.y,0.,cr.z)*1.5*hw);}}
        vec4 cn=in_?texture2D(uCan,uv):vec4(0.);gOcc=1.-.62*cn.r;gFarS=in_?mix(1.,texture2D(uFar,uv).r,smoothstep(88.,106.,max(abs(q.x-uFocus.x),abs(q.y-uFocus.z)))):mix(.5,1.,hill*0.+.5);
        diffuseColor.rgb=c;}`).replace('#include <normal_fragment_maps>', 'normal=normalize((viewMatrix*vec4(gNw,0.)).xyz);')
        .replace('#include <lights_fragment_begin>', '#include <lights_fragment_begin>\nreflectedLight.directDiffuse*=gFarS;').replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\nreflectedLight.indirectDiffuse*=gOcc;')
        .replace('#include <opaque_fragment>', `if(gWet>.01){vec3 V=-normalize((vec4(vFogV,0.)*viewMatrix).xyz);vec2 p=vW.xz;float br=smoothstep(.35,.7,vn(p*.04+uTime*.05));vec2 rp=(wv(p*.21+uTime*vec2(.012,.02))*.6+wv(p*.53-uTime*vec2(.02,.013))*.4)*(.005+.016*br+uRain*.03);vec2 rq=vec2(0.);if(uRain>.5){rq=rings(p,uTime);rp+=rq*.40*smoothstep(95.,25.,length(vFogV));}
          vec3 n=normalize(vec3(rp.x,1.,rp.y)+(gNw-vec3(0.,1.,0.))*.25);vec3 R=reflect(-V,n);R.y=abs(R.y)+.004;R=normalize(R);float F=.02+.98*pow(1.-max(dot(n,V),0.),5.);
          vec4 rf=mirrorSoft(vW,V,n,.007+.026*br+.03*uRain,.5+br*1.6);float s=max(dot(R,uSun),0.);vec3 sp=uSunCol*(pow(s,900.)*14.+pow(s,90.)*.5)*uGlow*(1.-rf.a)*gFarS;
          sp+=flareGlint(vW,R,260.);vec3 body=outgoingLight*.72;outgoingLight=mix(outgoingLight,mix(body,rf.rgb,clamp(F*2.3+.09,0.,.97)*(1.-.25*step(.5,uRain)))+sp+uAmbL*rq.x*.16*smoothstep(110.,30.,length(vFogV)),gWet);}\n#include <opaque_fragment>`);
    });
    idx.forEach((l, i) => { const m = new THREE.Mesh(chunk(l), mat); m.receiveShadow = i < CN * CN; m.renderOrder = G.ORDER.land; m.matrixAutoUpdate = false; scene.add(m); });
    // the mirror picture is half size and rippled, so it gets the same ground from every second point: a quarter of the triangles
    if (!low) { const two = []; for (let cj = 0; cj < CN; cj++) for (let ci = 0; ci < CN; ci++) { const l = []; for (let j = cj * cs; j < (cj === CN - 1 ? M : (cj + 1) * cs); j += 2) for (let i = ci * cs; i < (ci === CN - 1 ? M : (ci + 1) * cs); i += 2) { const a = j * (M + 1) + i, b = a + 2, c = a + 2 * (M + 1), d = c + 2; l.push(a, c, b, b, c, d); } two.push(l); }
      const last = rings.length - 1; for (let q = 0; q < 8; q++) { const l = []; for (let r = -1, w; r < last; r += w) { w = r < HALF ? 2 : 4; for (let k = q * per / 8, s = Math.min(r + w, last); k < (q + 1) * per / 8; k += 2) { const a = ringI(r, k), b = ringI(r, k + 2), c = ringI(s, k), d = ringI(s, k + 2); l.push(a, b, c, b, d, c); } } two.push(l); }
      two.forEach((l, i) => { const m = new THREE.Mesh(chunk(l), mat); m.receiveShadow = i < CN * CN; m.renderOrder = G.ORDER.land; m.layers.set(2); m.matrixAutoUpdate = false; scene.add(m); }); }

    // ---------- river ----------
    const wm = new THREE.ShaderMaterial({
      uniforms: U, vertexShader: 'varying vec3 vW;void main(){vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}',
      fragmentShader: `varying vec3 vW;uniform float uTime,uAmb,uRain,uFlash,uGlow;uniform vec3 uWater,uSunL,uAmbL,uSun,uSunCol;uniform sampler2D uLand,uFar,uCan;${G.NOISE}${G.FOGLIB}${G.SKYFN}${WATER}${G.FLARELIB}
      void main(){vec3 V=cameraPosition-vW;float d=length(V);V/=d;vec2 q=vW.xz,uv=q/${S}.+.5;bool in_=max(abs(q.x),abs(q.y))<255.;vec4 L=in_?texture2D(uLand,uv):vec4(-2.4,0.,0.,0.);float dep=max(-L.r,0.);
        // current runs along the bends; ripples ride on it, broken up by slick patches
        float dx=46.*.0095*cos(q.y*.0095)+22.*.021*cos(q.y*.021+1.3);vec2 fl=normalize(vec2(dx,1.)),sd=vec2(fl.y,-fl.x);float rx=q.x-(46.*sin(q.y*.0095)+22.*sin(q.y*.021+1.3));vec2 f=vec2(rx*.96,q.y*1.12);
        float t=uTime;float sl=fb(vec2(rx*.045,q.y*.014-t*.018)+3.),sl2=fb(vec2(rx*.13,q.y*.036-t*.04)+9.);float ru=smoothstep(.34,.68,sl*.6+sl2*.4)*mix(.35,1.,smoothstep(.1,1.6,dep));
        // slow boils and upwellings, then two sizes of wind ripple; whatever is too fine for the distance goes into the spread instead
        vec2 n1=wv(f*.036+vec2(.0,-t*.014)),n2=wv(f.yx*.094+vec2(t*.022,-t*.010)),n3=wv(f*vec2(.21,.30)+vec2(t*.035,-t*.05)),n4=wv(f.yx*vec2(.80,.55)-vec2(t*.085,t*.04)),n5=wv(f*vec2(1.15,1.7)+vec2(t*.05,-t*.13));
        float wn=.35+.65*ru,k3=exp(-d*.006),k4=exp(-d*.014),k5=exp(-d*.026);vec2 g=n1*.016+n2*.020*wn+n3*.044*wn*k3+n4*.056*wn*k4+n5*.066*wn*k5*(1.+uRain);vec2 rn=vec2(0.);if(uRain>.5){rn=rings(q,t);g+=rn*.42*smoothstep(95.,25.,d);}
        float sg=(.012+.048*ru+.03*uRain)*sqrt(1.-.8*k4);
        vec3 n=normalize(vec3(g.x*sd.x+g.y*fl.x,1.,g.x*sd.y+g.y*fl.y));vec3 R=reflect(-V,n);R.y=abs(R.y)+.006;R=normalize(R);float c1=max(dot(n,V),0.);float F=.02+.98*pow(1.-c1,5.)/(1.+9.*sg);
        vec4 rf=mirrorSoft(vW,V,n,sg,1.4+sg*24.);float far_=in_?texture2D(uFar,uv).r:1.;vec4 cn=in_?texture2D(uCan,uv):vec4(0.);
        vec3 lt=uAmbL*1.25*(1.-.55*cn.r)+uSunL*max(uSun.y,.12)*1.15*mix(.45,1.,far_);
        // thick with silt: broad plumes of paler and greener water, lit through the faces of the ripples
        float pl=fb(vec2(rx*.075,q.y*.02-t*.022)+31.),pf=fb(vec2(rx*.4+n2.x*.6,q.y*.11-t*.07));vec3 silt=uWater*mix(vec3(.62,.72,.60),vec3(.98,.90,.78),smoothstep(.3,.7,pl))*(.84+.30*pf);vec2 ws=n2*.35*wn+n3*.55*wn*k3+(n4+n5)*.5*wn*k4;silt*=clamp(1.-dot(ws,normalize(uSun.xz+1e-3))*.30,.6,1.5);vec3 bed=vec3(.075,.052,.031)*(.6+.8*vn(q*1.7));vec3 body=mix(bed,silt,1.-exp(-dep*3.2))*lt;
        float s=max(dot(R,uSun),0.);vec3 sp;{float sw=1./(1.+sg*14.);sp=uSunCol*(pow(s,700.*sw)*15.*sw*sw+pow(s,60.)*.5)*uGlow*(1.-rf.a)*far_;}
        {/* the sun breaks into points on the ripples that happen to face it */float gw=pow(s,14.)*k4;if(gw>.004){float q1=wv(f*.63+vec2(t*.11,-t*.07)).x+wv(f.yx*.47-vec2(t*.06,t*.09)).y+(n4.x+n5.y)*.5;sp+=uSunCol*uGlow*far_*(1.-rf.a*.7)*gw*smoothstep(.16,.46,q1)*9.;}}
        body+=mix(bed,silt,1.-exp(-dep*3.2))*flareAt(vW,vec3(0.,1.,0.),0.);sp+=flareGlint(vW,R,420.);vec3 c=mix(body,rf.rgb,clamp(F*1.45+mix(.085,.17,rf.a),0.,.97))+sp;
        // the bridge posts: a dark line where each one stands in the water and a short broken wake below it
        {vec2 b=q-vec2(${(G.river(4)).toFixed(3)},4.);if(abs(b.x)<25.&&abs(b.y)<9.){float pi_=floor((b.x+23.)/5.111+.5);float py=b.y>0.?1.35:-1.35;vec2 a1=vec2(b.x+23.-pi_*5.111,b.y-1.35),a2=vec2(a1.x,b.y+1.35);float rg=min(length(a1),length(a2));c*=1.-.55*exp(-max(rg-.12,0.)*6.);for(int i=0;i<2;i++){vec2 a=i==0?a1:a2;float al=dot(a,fl),ac=dot(a,sd)+(n3.x+n4.y)*.16*smoothstep(0.,.8,al);if(al>0.&&al<3.){float w=.11+al*.15+.05*vn(vec2(al*3.-t*1.3,pi_)),e=abs(abs(ac)-w);float k=exp(-e*e*mix(190.,50.,min(al,1.)))*exp(-al*1.5)*smoothstep(.25,.75,vn(vec2(ac*6.+pi_*7.,al*5.-t*2.8)));c+=lt*vec3(.30,.27,.21)*k*.6;}}}}
        // scum lines that drift with the current, and a thin lapping edge
        float st=vn(vec2(rx*1.4+n1.x*.7,q.y*.11-t*.055))*vn(vec2(rx*.35+3.,q.y*.05-t*.05));float fm=smoothstep(.52,.72,st)*(.4+.6*vn(q*4.));float lap=smoothstep(.10,.02,dep+(vn(q*1.1+t*.4)-.5)*.10)*smoothstep(.45,.75,vn(q*3.1-t*.25));c=mix(c,vec3(.5,.45,.34)*lt,min(.5,(fm*.05+lap*.13))*smoothstep(260.,60.,d));
        if(uRain>.5)c+=uAmbL*rn.x*.16*smoothstep(110.,30.,d);gl_FragColor=vec4(airFog(c,-V,d),1.);}`
    });
    const wg = new THREE.PlaneGeometry(700, 4600, 1, 24).rotateX(-Math.PI / 2), rm = new THREE.Mesh(wg, wm); rm.frustumCulled = false; rm.renderOrder = G.ORDER.river; scene.add(rm); G.riverMesh = rm;

    // ---------- mirror pass: the scene flipped about the water, drawn small, only what matters at a distance ----------
    const rt = new THREE.WebGLRenderTarget(8, 8, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, samples: 0 }), vc = new THREE.PerspectiveCamera(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), rq = new THREE.Matrix4(), pl = new THREE.Plane(), cp = new THREE.Vector4(), qv = new THREE.Vector4();
    vc.layers.set(2); U.uRefl.value = rt.texture; G.reflect = { on: !low, rt, size: (w, h) => { U.uReflOn.value = 0; rt.setSize(Math.max(2, w >> 1), Math.max(2, h >> 1)); } }; U.uReflPass = { value: 0 };
    // the mirror takes turns with the shadow map, so no single frame pays for both; a cut or a fast turn redraws it at once
    const lastP = new THREE.Vector3(1e9, 0, 0), lastD = new THREE.Vector3(), nowD = new THREE.Vector3(); let lastF = 0;
    G.preRender = (r, sc, cam) => { if (!G.reflect.on) { U.uReflOn.value = 0; return; } cam.updateWorldMatrix(true, false); a.setFromMatrixPosition(cam.matrixWorld); if (a.y < .5) { U.uReflOn.value = 0; return; } rq.extractRotation(cam.matrixWorld); nowD.set(0, 0, -1).applyMatrix4(rq);
      if (r.shadowMap.needsUpdate && U.uReflOn.value > .5 && a.distanceToSquared(lastP) < 9 && nowD.dot(lastD) > .9988 && Math.abs(cam.fov - lastF) < 2) return; lastP.copy(a); lastD.copy(nowD); lastF = cam.fov; b.copy(nowD).add(a); c.set(0, 1, 0).applyMatrix4(rq);
      vc.position.set(a.x, -a.y, a.z); vc.up.set(c.x, -c.y, c.z); vc.lookAt(b.x, -b.y, b.z); vc.near = cam.near; vc.far = cam.far; vc.updateMatrixWorld(); vc.projectionMatrix.copy(cam.projectionMatrix); vc.projectionMatrix.elements[0] *= .9; vc.projectionMatrix.elements[5] *= .94; // a little wider than the view, so ripples at the edge still find something to reflect
      U.uReflM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(vc.projectionMatrix).multiply(vc.matrixWorldInverse);
      pl.setFromNormalAndCoplanarPoint(c.set(0, 1, 0), b.set(0, -.3, 0)).applyMatrix4(vc.matrixWorldInverse); cp.set(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant); const m = vc.projectionMatrix.elements; qv.set((Math.sign(cp.x) + m[8]) / m[0], (Math.sign(cp.y) + m[9]) / m[5], -1, (1 + m[10]) / m[14]); cp.multiplyScalar(2 / cp.dot(qv)); m[2] = cp.x; m[6] = cp.y; m[10] = cp.z + 1; m[14] = cp.w; vc.projectionMatrixInverse.copy(vc.projectionMatrix).invert();
      const au = r.shadowMap.needsUpdate; r.shadowMap.needsUpdate = false; U.uReflPass.value = 1; U.uRefl.value = null; const o = r.getRenderTarget(); r.setRenderTarget(rt); r.clear(); r.render(sc, vc); r.setRenderTarget(o); U.uReflPass.value = 0; U.uRefl.value = rt.texture; U.uReflOn.value = 1; r.shadowMap.needsUpdate = au; };

    // ---------- canopy map: how much sky the ground loses, and how high the trees stand ----------
    const CNn = 512, top = new Float32Array(CNn * CNn), occ = new Float32Array(CNn * CNn);
    G.stamp = (x, z, rad, y, k = 1) => { const r = rad / S * CNn, ci = (x / S + .5) * CNn, cj = (z / S + .5) * CNn, R = r * 1.5; for (let j = Math.max(0, cj - R | 0); j <= Math.min(CNn - 1, cj + R); j++) for (let i = Math.max(0, ci - R | 0); i <= Math.min(CNn - 1, ci + R); i++) { const d = Math.hypot(i + .5 - ci, j + .5 - cj) / r, m = j * CNn + i; if (d < 1) top[m] = Math.max(top[m], y * (1 - .3 * d * d)); occ[m] = 1 - (1 - occ[m]) * (1 - k * .72 * smooth(1.5, .2, d)); } };
    G.cover = (x, z) => { const i = (x / S + .5) * CNn | 0, j = (z / S + .5) * CNn | 0; return i < 0 || j < 0 || i >= CNn || j >= CNn ? 1 : occ[j * CNn + i]; };
    G.finishCanopy = renderer => { const d = new Uint8Array(CNn * CNn * 4); for (let i = 0; i < CNn * CNn; i++) { d[i * 4] = occ[i] * 255; d[i * 4 + 1] = clamp((top[i] + 4) / 60) * 255; d[i * 4 + 3] = 255; } const t = new THREE.DataTexture(d, CNn, CNn, THREE.RGBAFormat); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.uCan.value = t;
      // long soft shadows beyond the shadow map: march the canopy toward the sun once per mission
      const frt = new THREE.WebGLRenderTarget(low ? 512 : 1024, low ? 512 : 1024, { depthBuffer: false }), sh = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, uniforms: { uLand: U.uLand, uCan: U.uCan, uL: { value: new THREE.Vector3() } }, vertexShader: 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 u;uniform sampler2D uLand,uCan;uniform vec3 uL;float hs(vec2 p){return fract(sin(dot(p,vec2(12.9,78.2)))*43758.5);}void main(){float h=texture2D(uLand,u).r+.4,s=0.;for(int k=0;k<5;k++){vec3 l=normalize(uL+vec3(float(k)-2.,0.,2.-float(k))*.018);float v=1.;for(int i=1;i<70;i++){float t=float(i)*(.7+.02*float(i));vec2 p=u+l.xz*t/${S}.;float y=h+l.y*t;vec4 c=texture2D(uCan,p);float tp=c.g*60.-4.;v=min(v,1.-smoothstep(-.8,1.4,tp-y)*.94);if(y>42.)break;}s+=v;}gl_FragColor=vec4(s/5.);}` }));
      const sc2 = new THREE.Scene(), oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); sh.frustumCulled = false; sc2.add(sh); U.uFar.value = frt.texture;
      G.bakeFar = r => { sh.material.uniforms.uL.value.copy(G.lightDir); const o = r.getRenderTarget(); r.setRenderTarget(frt); r.render(sc2, oc); r.setRenderTarget(o); }; };
  };
}
