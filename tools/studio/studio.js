#!/usr/bin/env node
/* Studio: looks at the game without a person at the keyboard.

   It keeps the game loaded in warm headless browsers, so a picture takes seconds instead of a full load each time.
   When a file in js/, css/, models/, tex/ or index.html changes, the warm pages reload on their own before the next shot.

     node tools/studio/studio.js run OUTDIR job [job ...]      take pictures. Jobs run side by side, one per warm page
     node tools/studio/studio.js run OUTDIR job ... --sheet [--cols 2] [--wide 960]    the same, and lays them all out on OUTDIR/sheet.png
     node tools/studio/studio.js sheet OUT.png a.png b.png@x/y/w/h ...    lay out any pictures; @x/y/w/h zooms in on part of one
     node tools/studio/studio.js look [--save] [--only WORD]    the look book: retakes the pictures in book.txt and compares them with the saved ones
     node tools/studio/studio.js play [--sorties 1,2,3] [--runs 4] [--skill .6]    a bot flies the sorties and reports how hard they are
     node tools/studio/studio.js stop                           close the browsers
     node tools/studio/studio.js serve [--pages 4] [--size 960x540] [--port 8300] [--root DIR]   start it by hand

   run, look and play start the studio on their own if it is not up (about 40 seconds). It closes itself after 40 idle minutes.

   A job is a comma-separated list of words:
     free:MOOD            free camera, no gunner. MOOD: dusk haze monsoon night dawn
     cam:NAME:px/py/pz/tx/ty/tz/fov     take a picture from there (negative py or ty = metres above the ground)
     sortie:N             start sortie N (1 dusk, 2 haze, 3 monsoon, 4 night, 5 dawn)
     intro                play the opening film; then at:SECONDS[:NAME] takes a frame of it
     aim:NAME:yaw/pitch   point the gun and take a picture
     skip:SECONDS         let the game run on without drawing
     shot:NAME            take a picture as it stands
     strip:NAME:COUNT[:ms]   COUNT frames in a row (default 33 ms apart) plus NAME_diff.png, and prints how much each pixel flickers
     cost:NAME                 how heavy this view is to draw: calls, triangles, shaders. The one measure of speed that means anything in here
     shimmer:NAME:px/py/pz/tx/ty/tz/fov   after free: six frames from a camera that drifts 1 cm a frame, so whatever jumps is true shimmer
     fire | hold          squeeze or let go of the trigger;   zoom | zoom:0;   nade  throws a grenade;   napalm  calls the jet
     boom:KIND[:AWAY[:SIZE]]   sets off a burst where the camera can see it. KIND is air, water, land or fuel
     clip:NAME:SECONDS[:FPS]   film it to NAME.mp4 (no sound). Roughly a second of waiting per frame, so keep it short
     page:NAME            picture of the whole page, menus included
     js:CODE              run anything in the page (write commas as ;; )
     size:WxH             change the picture size
     touch                pretend to be a phone (reloads the page)
     dev                  open the game with its dev panel, as ?dev does (reloads the page)
     press:TEXT           click or tap the button that says TEXT;   drag:X/Y/X/Y   drag from one point to another
     key:CODE[:SECONDS]   hold a key down while the game runs on, for example key:KeyW:1
   Example:  run out free:haze,cam:a:-20/28/20/-60/0/60/54  sortie:1,skip:5,aim:left:.8/-.1,strip:still:6

   Needs playwright with a Chromium. Nothing here is used by the game itself. */
const http = require('http'), fs = require('fs'), path = require('path');
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i < 0 ? d : process.argv[i + 1]; };
const PORT = +arg('port', 8300), ROOT = path.resolve(arg('root', path.join(__dirname, '../..')));
const TYPES = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json', webp: 'image/webp', mp3: 'audio/mpeg', ogg: 'audio/ogg', m4a: 'audio/mp4', wav: 'audio/wav', png: 'image/png', svg: 'image/svg+xml', woff2: 'font/woff2' };

async function serve() {
  const { chromium } = require('playwright'), N = +arg('pages', 4), [W0, H0] = arg('size', '960x540').split('x').map(Number);
  const files = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html')); if (!f.startsWith(ROOT) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPES[f.split('.').pop()] || 'application/octet-stream', 'cache-control': 'no-store' }); fs.createReadStream(f).pipe(r); });
  await new Promise(k => files.listen(PORT + 1, k));
  // the page side: a seeded Math.random, and a clock that only moves when told to
  const hook = () => {
    localStorage.setItem('doorgunner.gfx', JSON.stringify('high')); let s = 7; Math.random = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; window.__seed = v => { s = v; };
    const raf = window.requestAnimationFrame.bind(window); window.__q = []; window.__man = false; window.__now = 0; window.requestAnimationFrame = f => window.__man ? (window.__q.push(f), 0) : raf(f);
    window.__fr = ms => { window.__now += ms; const q = window.__q; window.__q = []; for (const f of q) f(window.__now); };
    window.__skip = (sec, step = 1 / 30) => { const r = G.post.render; G.post.render = () => {}; for (let t = 0; t < sec; t += step) window.__fr(step * 1000); G.post.render = r; };
    window.__pic = (type = 'image/png', q) => { const v = document.getElementById('view'), h = document.getElementById('hud'), c = document.createElement('canvas'); c.width = v.width; c.height = v.height; const k = c.getContext('2d'); k.drawImage(v, 0, 0); if (!window.__nohud) k.drawImage(h, 0, 0, c.width, c.height); return c.toDataURL(type, q); };
    window.__free = m => { __skip(.5); const D = G.debug; D.mode = 'free'; G.setMood(m, D.renderer); const c = G.post.comp.uniforms; c.uExp.value = G.mood.exp; c.uSat.value = G.mood.sat || .94; c.uNt.value = G.mood.stars; D.scene.children.filter(o => o.userData.isTitle).forEach(o => o.visible = false); document.getElementById('title').hidden = true; window.__nohud = true; };
    window.__cam = (a, i = 0) => { const D = G.debug, c = window.__c || (window.__c = new THREE.PerspectiveCamera(50, 1, .1, 2600)), gy = (x, y, z) => y < 0 ? -y + Math.max(0, G.h(x, z)) : y; D.scene.add(c); c.aspect = innerWidth / innerHeight; c.position.set(a[0], gy(a[0], a[1], a[2]), a[2]); c.fov = a[6] || 50; c.updateProjectionMatrix(); c.lookAt(a[3], gy(a[3], a[4], a[5]), a[5]); if (i) c.translateX(i * .01); c.updateMatrixWorld(); G.camPos = c.position.clone(); if (G.rain) G.rain.material.uniforms.uCam.value.copy(c.position); G.focusLight(a[3], a[5]); G.U.uTime.value = 20 + i / 30; for (let i = 0; i < 2; i++) { D.renderer.shadowMap.needsUpdate = true; G.post.render(D.scene, c); } return __pic(); };
    // the playtest bot. skill 0 to 1: how quickly it sees a man, how steady the gun is, how well it minds the barrel
    window.__play = async (n, seed, skill) => {
      const D = G.debug, S = D.S, V3 = THREE.Vector3, wait = ms => new Promise(r => setTimeout(r, ms)), dt = 1 / 30, draw = G.post.render; D.renderer.domElement.requestPointerLock = () => {}; /* losing it would pause the game */ document.getElementById('title').hidden = true; __seed(seed * 977 + n * 31); D.newRun(n, 0); await wait(620); const go = document.getElementById('cGo'); go.disabled = false; go.click(); G.post.render = () => {};
      let t = 0, foe = null, see = 0, low = 100, jams = 0, was = 0, nades = 0, naps = 0, rockets = 0, wy = 0, wp = 0, cool = false, took = {}; const seen = new Map(), v = new V3(), old = new V3(), r = () => Math.random(), S0 = { ...S }; const rig = D.camera.parent;
      const local = p => { rig.updateMatrixWorld(); const q = rig.worldToLocal(v.copy(p)).sub(D.camera.position); return [Math.atan2(-q.x, -q.z), Math.atan2(q.y, Math.hypot(q.x, q.z)), q.length()]; };
      while (!S.done && !S.over && t < 420) {
        const list = [...D.rockets().filter(o => !o.dead).map(o => ({ o, p: o.p, h: 0, k: 40 })), ...D.foes().filter(f => f.state !== 'dead' && f.vis > .6).map(f => ({ o: f, p: f.pos, h: 1.2, k: { rpg: 25, aa: 30, crew: 8, tower: 4 }[f.type] || 0 }))];
        for (const c of list) { const a = c.a = local({ x: c.p.x, y: c.p.y + c.h, z: c.p.z }); c.ok = Math.abs(a[0]) < 1.2 && a[1] < .32 && a[1] > -.84 && a[2] < 190; c.s = c.k - a[2] * .25 - Math.abs(a[0] - D.aim.y) * 22 + (c.o === foe ? 14 : 0); }
        const best = list.filter(c => c.ok).sort((a, b) => b.s - a.s)[0]; if (best?.o !== foe) { foe = best?.o || null; see = .22 + (1 - skill) * (.5 + r() * .7); } see -= dt;
        const k = 1 - Math.exp(-dt * 1.7), wob = .006 + (1 - skill) * .045; wy += ((r() - .5) * 2 * wob * 3 - wy) * k; wp += ((r() - .5) * 2 * wob * 2 - wp) * k; let on = false;
        if (best && see < 0) { const p = best.p, l = seen.get(foe), vel = l ? new V3((p.x - l.x) / dt, (p.y - l.y) / dt, (p.z - l.z) / dt) : new V3(), T = best.a[2] / 400 * (.4 + .6 * skill), a = local({ x: p.x + vel.x * T, y: p.y + best.h + vel.y * T, z: p.z + vel.z * T }), m = (2.2 + skill * 4) * dt, cl = x => Math.max(-m, Math.min(m, x)); D.aim.ty += cl((a[0] + wy - D.aim.ty) * .35); D.aim.tp += cl((a[1] + wp - D.aim.tp) * .35); on = Math.hypot(a[0] - D.aim.y, a[1] - D.aim.p) < .045 + 1.6 / best.a[2]; }
        seen.clear(); for (const c of list) seen.set(c.o, { x: c.p.x, y: c.p.y, z: c.p.z });
        if (S.heat > .55 + skill * .33) cool = true; if (S.heat < .3) cool = false; D.inp.fire = on && !(cool && skill > .3);
        if (on && S.nadeT <= 0 && (foe.type === 'aa' || (best.a[2] > 45 && list.filter(c => c.p.distanceTo(best.p) < 9).length > 2)) && r() < skill * dt * 5) { D.nade(); nades++; }
        if (on && S.nap >= 1 && list.length > 4 && r() < dt * .8) { D.napalm(); naps++; }
        if (S.jam > 0 && !was) jams++; was = S.jam > 0; const h0 = S.hull; __fr(dt * 1000); if (S.hull < h0) { const c = h0 - S.hull > 9 ? 'rocket' : 'gunfire'; took[c] = (took[c] || 0) + h0 - S.hull; } low = Math.min(low, Math.max(0, S.hull)); t += dt; if (Math.round(t / dt) % 300 === 0) await wait(0);
      }
      D.inp.fire = false; const out = { n, won: !!S.done && !S.over, t, hull: Math.max(0, S.hull), low, left: Math.max(0, S.left), kills: S.kills, shots: S.shots, acc: S.shots ? S.hits / S.shots : 0, score: S.score, jams, nades, naps, took }; if (t >= 420) out.stuck = { mode: D.mode + (document.getElementById('pause').hidden ? '' : ', paused'), left: S.left, boats: S.boats, men: D.foes().filter(f => f.state !== 'dead').map(f => `${f.type} ${f.state} vis ${(+f.vis).toFixed(2)} at ${f.pos.x.toFixed()}/${f.pos.y.toFixed(1)}/${f.pos.z.toFixed()}, ${f.pos.distanceTo(D.heli.p).toFixed()} m, hp ${f.hp}`) }; for (let i = 0; i < 400 && S.over && D.mode !== 'over'; i++) { __fr(33); if (S.hitGround) await wait(100); } /* the crash fades out in real time */ G.post.render = draw; return out; };
    // the look book: how much of picture b differs from picture a, and a before | after | difference strip
    window.__cmp = async (a, b, lab) => { const load = u => new Promise((k, x) => { const i = new Image(); i.onload = () => k(i); i.onerror = x; i.src = u; }), A = await load(a), B = await load(b), w = 480, h = 270, c = document.createElement('canvas'); c.width = w * 3; c.height = h; const k = c.getContext('2d', { willReadFrequently: true }); k.drawImage(A, 0, 0, w, h); k.drawImage(B, w, 0, w, h); const P = k.getImageData(0, 0, w, h).data, Q = k.getImageData(w, 0, w, h).data, o = k.createImageData(w, h); let sum = 0, big = 0;
      for (let p = 0; p < P.length; p += 4) { const d = Math.max(Math.abs(P[p] - Q[p]), Math.abs(P[p + 1] - Q[p + 1]), Math.abs(P[p + 2] - Q[p + 2])); sum += d; if (d > 30) big++; const g = Q[p + 1] * .25; o.data[p] = Math.min(255, g + d * 4); o.data[p + 1] = g; o.data[p + 2] = g; o.data[p + 3] = 255; } k.putImageData(o, w * 2, 0); k.font = '13px sans-serif'; k.fillStyle = '#ff0'; [lab + ': saved', 'now', 'difference'].forEach((t, i) => k.fillText(t, i * w + 6, 16)); return { mean: sum / w / h, big: big / w / h, png: c.toDataURL('image/webp', .85) }; };
    window.__small = async u => { const i = new Image(); await new Promise(k => { i.onload = k; i.src = u; }); const c = document.createElement('canvas'); c.width = 640; c.height = Math.round(640 * i.height / i.width); c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); return c.toDataURL('image/webp', .82); };
    window.__diff = L => new Promise(async done => { // how far each pixel strays from the mean of its neighbours in time: slow motion passes, flicker shows
      const I = await Promise.all(L.map(u => new Promise(k => { const i = new Image(); i.onload = () => k(i); i.src = u; }))), w = I[0].width, h = I[0].height, c = document.createElement('canvas'); c.width = w; c.height = h; const k = c.getContext('2d', { willReadFrequently: true }), D = I.map(i => { k.drawImage(i, 0, 0); return k.getImageData(0, 0, w, h).data; }), o = k.createImageData(w, h); let sum = 0, big = 0;
      for (let p = 0; p < w * h * 4; p += 4) { let m = 0; for (let f = 1; f < D.length - 1; f++) { let d = 0; for (let e = 0; e < 3; e++) d = Math.max(d, Math.abs(D[f][p + e] - (D[f - 1][p + e] + D[f + 1][p + e]) / 2)); m = Math.max(m, d); } sum += m; if (m > 24) big++; o.data[p] = Math.min(255, m * 5); o.data[p + 1] = Math.min(255, m * 2); o.data[p + 2] = 0; o.data[p + 3] = 255; } k.putImageData(o, 0, 0); done({ png: c.toDataURL(), mean: sum / w / h, hot: big / w / h }); });
  };
  // one browser each: pages that share a browser also share its one drawing thread
  const launch = () => chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  let stamp = 1; const pool = [];
  const load = async (s, touch = false, query = '') => {
    if (s.ctx) await s.ctx.close(); if (!s.b) s.b = await launch(); const b = s.b; s.stamp = stamp; s.log = []; s.used = false; s.touch = touch; s.ctx = await b.newContext({ viewport: touch ? { width: 844, height: 390 } : { width: W0, height: H0 }, deviceScaleFactor: 1, hasTouch: touch, isMobile: touch }); const p = s.p = await s.ctx.newPage(); p.setDefaultTimeout(600000);
    p.on('console', m => { const t = m.text(); if (!['error', 'warning'].includes(m.type()) || /GPU stall|deprecated/.test(t)) return;
      if (/Shader Error|ERROR: 0:/.test(t)) { const what = [...new Set(t.match(/ERROR: 0:\d+:[^\n]*/g) || [])].slice(0, 3), at = (t.match(/^> \d+:.*$/m) || [''])[0].trim(); s.log.unshift('SHADER ERROR ' + (what.join('\n      ') || t.slice(0, 300)) + (at ? '\n      the line: ' + at.slice(0, 700) : '')); return; }
      s.log.push(m.type() + ': ' + t.slice(0, 500)); }); p.on('pageerror', e => s.log.push('PAGE ERROR ' + e.message)); await p.addInitScript(hook);
    s.query = query; await p.goto(`http://localhost:${PORT + 1}/${query}`); await p.waitForFunction(() => window.G && G.ready, null, { polling: 200, timeout: 120000 }); await p.evaluate(() => { window.__man = true; return new Promise(r => setTimeout(r, 300)); }); await p.evaluate(() => { window.__now = performance.now() + 1e5; });
  };
  const fresh = s => { s.busy = true; return s.ready = load(s).catch(e => { s.log.push('LOAD FAILED ' + e.message); s.stamp = 0; }).then(() => { s.busy = false; }); };
  for (let i = 0; i < N; i++) { const s = {}; pool.push(s); fresh(s); }
  // files changed: reload every idle page, once things have been quiet for a moment
  let tm; const poke = () => { stamp++; /* stale at once, so a job sent straight after a save cannot get an old page */ clearTimeout(tm); tm = setTimeout(() => { for (const s of pool) if (!s.busy) fresh(s); }, 500); };
  for (const d of ['js', 'css', 'models', 'tex', '.']) if (fs.existsSync(path.join(ROOT, d))) fs.watch(path.join(ROOT, d), (e, f) => { if (d !== '.' || f === 'index.html') poke(); });
  let idle = Date.now(); setInterval(() => { if (!pool.some(s => s.busy) && Date.now() - idle > 24e5) Promise.all(pool.map(s => s.b && s.b.close())).finally(() => process.exit(0)); }, 60000);
  const save = (f, u) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); };
  // the same complaint a thousand times is one complaint
  const tally = L => { const c = new Map(); for (const x of L) c.set(x, (c.get(x) || 0) + 1); return [...c].slice(0, 12).map(([x, n]) => n > 1 ? `${x}  (${n} times)` : x); };
  const steps = async (s, out, job) => {
    const say = [], t0 = Date.now(), f = n => path.join(out, n + '.png'), num = v => v.split('/').map(Number); let p = s.p; s.used = true;
    for (const w of job.split(',')) { const i = w.indexOf(':'), k = i < 0 ? w : w.slice(0, i), v = i < 0 ? '' : w.slice(i + 1), [n, ...r] = v.split(':');
      const frame = (ms = 33.3) => p.evaluate(ms => { __fr(ms); return __pic(); }, ms);
      if (k === 'free') await p.evaluate(m => __free(m), v); else if (k === 'cam') save(f(n), await p.evaluate(a => __cam(a), num(r[0])));
      else if (k === 'sortie') { await p.evaluate(n => { __skip(1); __seed(20 + n); document.getElementById('title').hidden = true; G.debug.newRun(n, 0); }, +v); await p.waitForTimeout(1700); await p.evaluate(() => { const D = G.debug, g = document.getElementById('cGo'); g.disabled = false; g.click(); D.heli.t = 60; D.heli.th = 1.2; __skip(.1); }); await p.waitForTimeout(500); }
      else if (k === 'aim') { const [y, q] = num(r[0]); await p.evaluate(([y, q]) => { const a = G.debug.aim; a.ty = a.y = y; a.tp = a.p = q; }, [y, q]); save(f(n), await frame()); }
      else if (k === 'skip') await p.evaluate(t => __skip(t), +v); else if (k === 'shot') save(f(n), await frame());
      else if (k === 'strip') { const L = [], c = +r[0] || 6; for (let j = 0; j < c; j++) { const u = await frame(+r[1] || 33.3); L.push(u); save(f(n + '_' + j), u); } const d = await p.evaluate(L => __diff(L), L); save(f(n + '_diff'), d.png); say.push(`${n}: flicker mean ${d.mean.toFixed(2)}/255, ${(d.hot * 100).toFixed(2)}% of pixels jump`); }
      else if (k === 'shimmer') { const L = []; for (let j = 0; j < 6; j++) L.push(await p.evaluate(a => __cam(...a), [num(r[0]), j + 1])); save(f(n), L[0]); const d = await p.evaluate(L => __diff(L), L); save(f(n + '_diff'), d.png); say.push(`${n}: shimmer mean ${d.mean.toFixed(2)}/255, ${(d.hot * 100).toFixed(2)}% of pixels jump`); }
      else if (k === 'intro') { await p.evaluate(() => { __seed(5); G.debug.begin(true); }); await p.waitForTimeout(900); await p.evaluate(() => { for (let i = 0; i < 12; i++) __fr(33); }); }
      else if (k === 'at') { await p.evaluate(t => { const r = G.post.render; G.post.render = () => {}; let n = 0; while (G.debug.intro.t < t - .034 && n++ < 2000) __fr(33.33); G.post.render = r; }, +n); fs.mkdirSync(out, { recursive: true }); await p.evaluate(() => __fr(33.33)); await p.screenshot({ path: f(r[0] || 'i' + n) }); }
      else if (k === 'cost') say.push(`${v || 'here'}: ` + await p.evaluate(() => { const R = G.debug.renderer, I = R.info; I.autoReset = false; const one = () => { I.reset(); __fr(33.33); return [I.render.calls, I.render.triangles]; }, a = one(), b = one(); I.autoReset = true; const hi = a[1] > b[1] ? a : b, lo = a[1] > b[1] ? b : a, m = n => (n / 1e6).toFixed(2) + ' million';
        return `${hi[0]} draw calls and ${m(hi[1])} triangles on a frame that redraws shadows, ${lo[0]} and ${m(lo[1])} on one that does not. ${I.programs.length} shaders, ${I.memory.textures} textures, ${I.memory.geometries} meshes`; }));
      else if (k === 'js') { const o = await p.evaluate(c => { const v = (0, eval)(c); return v === undefined ? null : JSON.stringify(v); }, v.replace(/;;/g, ',')); if (o) say.push(o); }
      else if (k === 'fire' || k === 'hold') await p.evaluate(on => { G.debug.inp.fire = on; }, k === 'fire');
      else if (k === 'zoom') await p.evaluate(on => { G.debug.inp.zoom = !!on; }, +(v || 1)); else if (k === 'nade') await p.evaluate(() => { G.debug.S.nadeT = 0; G.debug.nade(); }); else if (k === 'napalm') await p.evaluate(() => { G.debug.S.nap = 1; G.debug.napalm(); });
      else if (k === 'boom') { const o = await p.evaluate(([kind, D, R]) => { // a burst where the camera can see it: in the air ahead, or on the nearest land or water in the middle of the picture
          const c = G.debug.camera, d = new THREE.Vector3(); c.updateMatrixWorld(); const cp = c.getWorldPosition(new THREE.Vector3()); if (kind === 'air') { c.getWorldDirection(d); d.y = Math.max(d.y, -.02); d.normalize().multiplyScalar(D).add(cp); G.boomFx({ x: d.x, y: d.y, z: d.z }, R); return 'air'; }
          let best = null, bs = 9; for (let r = D * .6; r < D * 1.8; r += 2) for (let a = 0; a < 6.28; a += .03) { const x = cp.x + Math.sin(a) * r, z = cp.z + Math.cos(a) * r, h = G.h(x, z); if (kind === 'water' ? h > -.5 : h < .4) continue; d.set(x, Math.max(h, 0), z).project(c); if (d.z > 1) continue; const q = Math.hypot(d.x, d.y - .25); if (q < bs) { bs = q; best = [x, Math.max(h, 0), z]; } }
          if (!best) return 'nothing in view'; G.boomFx({ x: best[0], y: best[1], z: best[2] }, R, kind === 'water', kind === 'fuel'); return kind + ' ' + bs.toFixed(2); }, [n, +r[0] || 45, +r[1] || 8]); say.push(o); }
      else if (k === 'play') { const [runs, skill, from] = [+r[0] || 3, r[1] === undefined ? .6 : +r[1], +r[2] || 0]; for (let i = 0; i < runs; i++) say.push('PLAY ' + JSON.stringify(await p.evaluate(a => __play(...a), [+n, from + i + 1, skill]))); }
      else if (k === 'clip') { const fps = +r[1] || 24, N = Math.round((+r[0] || 3) * fps), dir = fs.mkdtempSync(path.join(require('os').tmpdir(), 'clip-')); for (let i = 0; i < N; i++) fs.writeFileSync(path.join(dir, String(i).padStart(5, '0') + '.jpg'), Buffer.from((await p.evaluate(ms => { __fr(ms); return __pic('image/jpeg', .95); }, 1000 / fps)).split(',')[1], 'base64')); fs.mkdirSync(out, { recursive: true });
        const x = require('child_process').spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', fps, '-i', path.join(dir, '%05d.jpg'), '-c:v', 'libx264', '-crf', '17', '-pix_fmt', 'yuv420p', '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-movflags', '+faststart', path.join(out, n + '.mp4')], { encoding: 'utf8' }); if (x.status === 0) { fs.rmSync(dir, { recursive: true }); say.push(`${n}.mp4, ${N} frames`); } else say.push(`ffmpeg failed, the frames are in ${dir}: ${x.error ? x.error.message : x.stderr}`); }
      else if (k === 'size') { const [a, c] = v.split('x').map(Number); await p.setViewportSize({ width: a, height: c }); await p.waitForTimeout(150); } else if (k === 'touch' || k === 'dev') { await load(s, k === 'touch' || s.touch, k === 'dev' ? '?dev' : s.query); p = s.p; if (s.query) await p.waitForSelector('#dev'); }
      else if (k === 'press') { const b = p.getByRole('button', { name: v, exact: true }).first(); if (!await b.count()) say.push('no button says ' + v); else { await b.evaluate(e => e.scrollIntoView({ block: 'center' })); const q = await b.boundingBox(); if (!q) say.push('hidden button: ' + v); else { const x = q.x + q.width / 2, y = q.y + q.height / 2, top = await p.evaluate(([x, y]) => document.elementFromPoint(x, y)?.closest('button')?.textContent.trim(), [x, y]); if (top !== (await b.textContent()).trim()) say.push(`${v} is covered by ${top || 'something else'}`); if (q.width < 32 || q.height < 32) say.push(`${v} is small: ${q.width.toFixed()}x${q.height.toFixed()}`); if (s.touch) await p.touchscreen.tap(x, y); else await p.mouse.click(x, y); } } await p.evaluate(() => { for (let i = 0; i < 3; i++) __skip(.034); }); }
      else if (k === 'drag') { const [a, b, c, d] = num(v); await p.mouse.move(a, b); await p.mouse.down(); await p.mouse.move((a + c) / 2, (b + d) / 2); await p.mouse.move(c, d); await p.mouse.up(); await p.evaluate(() => __skip(.1)); }
      else if (k === 'key') { await p.keyboard.down(n); await p.evaluate(t => __skip(t), +r[0] || .1); await p.keyboard.up(n); await p.evaluate(() => __skip(.05)); }
      else if (k === 'page') { fs.mkdirSync(out, { recursive: true }); await p.evaluate(() => __fr(33.3)); await p.screenshot({ path: f(n) }); } else if (k) say.push('unknown word ' + k); }
    return `${job.slice(0, 60)}  ${((Date.now() - t0) / 1000).toFixed(1)}s\n` + [...say, ...tally(s.log)].map(x => '   ' + x).join('\n');
  };
  const take = async () => { for (;;) { const s = pool.find(s => !s.busy); if (s) { s.busy = true; if (s.stamp !== stamp || s.used) { await load(s).catch(e => s.log.push('LOAD FAILED ' + e.message)); } return s; } await new Promise(r => setTimeout(r, 100)); } };
  const desk = http.createServer((q, r) => { let d = ''; q.on('data', c => d += c).on('end', async () => { if (q.url === '/stop') { desk.close(); files.close(); files.closeAllConnections(); r.end('Stopped.'); await Promise.all(pool.map(s => s.b && s.b.close())); process.exit(0); } let ask; try { ask = JSON.parse(d); } catch { return r.end('The studio only takes jobs from studio.js.\n'); } const { out, jobs, book } = ask; idle = Date.now();
      if (book) { const dir = path.join(__dirname, 'book'), L = []; await Promise.all(jobs.map(async j => { const s = await take(); try { const said = await steps(s, out, j); if (/ERROR|FAILED|error:/.test(said)) L.push(said); for (const [, n] of j.matchAll(/(?:^|,)(?:cam|shot|aim|at:[\d.]+):([\w-]+)/g)) { const f = path.join(out, n + '.png'), was = path.join(dir, n + '.webp'), now = 'data:image/png;base64,' + fs.readFileSync(f, 'base64'); if (book === 'save') { save(was, await s.p.evaluate(u => __small(u), now)); L.push(`${n}: saved`); continue; } if (!fs.existsSync(was)) { L.push(`${n}: NEW, nothing saved to compare with`); continue; } const c = await s.p.evaluate(a => __cmp(...a), ['data:image/webp;base64,' + fs.readFileSync(was, 'base64'), now, n]), v = c.big > .12 ? 'CHANGED' : c.big > .03 ? 'a little different' : 'same'; if (v !== 'same') save(path.join(out, n + '_compare.webp'), c.png); L.push(`${n}: ${v} (${(c.big * 100).toFixed(1)}% of the picture, mean ${c.mean.toFixed(1)}/255)`); } } catch (e) { L.push(j + '  FAILED ' + e.message.slice(0, 400)); } finally { fresh(s); } })); return r.end(L.sort().join('\n') + '\n'); }
      const R = await Promise.all(jobs.map(async j => { const s = await take(); try { return await steps(s, out, j); } catch (e) { return j + '  FAILED ' + e.message.slice(0, 600) + '\n' + s.log.join('\n'); } finally { fresh(s); } })); r.end(R.join('\n') + '\n'); }); }); desk.setTimeout(0).listen(PORT, () => console.log(`studio on ${PORT}, showing ${ROOT}`));
}

const [, , cmd, ...rest] = process.argv, words = rest.filter((x, i) => !x.startsWith('--') && !((rest[i - 1] || '').startsWith('--') && !['--save', '--sheet'].includes(rest[i - 1])));
const ask = (what, body, tries = 0) => new Promise((ok, no) => { const q = http.request({ port: PORT, method: 'POST', path: '/' + what, timeout: 0 }, r => { let d = ''; r.setEncoding('utf8').on('data', c => d += c).on('end', () => ok(d)); }); q.on('error', no); q.end(body ? JSON.stringify(body) : ''); });
const call = async body => { // start the studio if nobody is home
  try { return await ask('run', body); } catch (e) { if (e.code !== 'ECONNREFUSED') throw e; }
  const log = path.join(require('os').tmpdir(), 'door-gunner-studio.log'), fd = fs.openSync(log, 'w'); console.log('Starting the studio, its log is ' + log); require('child_process').spawn(process.execPath, [__filename, 'serve', '--port', PORT, '--root', ROOT, '--pages', arg('pages', 4), '--size', arg('size', '960x540')], { detached: true, stdio: ['ignore', fd, fd] }).unref();
  for (let i = 0; i < 60; i++) { await new Promise(r => setTimeout(r, 500)); try { return await ask('run', body); } catch (e) { if (e.code !== 'ECONNREFUSED') throw e; } } throw new Error('It did not start. ' + fs.readFileSync(log, 'utf8').slice(0, 800)); };
// many pictures on one: name.png, or name.png@x/y/w/h for a close-up of part of it
const sheet = async (to, files, cols, wide) => { const b = await require('playwright').chromium.launch(), p = await b.newPage(); const L = files.map(f => { const [n, r] = f.split('@'); return { name: path.basename(n).replace(/\.\w+$/, ''), url: `data:image/${path.extname(n).slice(1).replace('jpg', 'jpeg')};base64,` + fs.readFileSync(n, 'base64'), r: r && r.split('/').map(Number) }; });
  const u = await p.evaluate(async ([L, cols, wide]) => { const I = await Promise.all(L.map(l => new Promise((k, no) => { const i = new Image(); i.onload = () => k(i); i.onerror = no; i.src = l.url; }))); let x = 0, y = 0, row = 0; const at = I.map((im, i) => { const r = L[i].r || [0, 0, im.width, im.height], h = Math.round(wide * r[3] / r[2]); if (x === cols) { x = 0; y += row; row = 0; } const o = [r, x++ * wide, y, h]; row = Math.max(row, h); return o; });
    const c = document.createElement('canvas'); c.width = wide * Math.min(cols, L.length); c.height = y + row; const k = c.getContext('2d'); k.fillStyle = '#000'; k.fillRect(0, 0, c.width, c.height); k.imageSmoothingQuality = 'high'; k.font = '14px sans-serif'; at.forEach(([r, X, Y, h], i) => { k.drawImage(I[i], ...r, X, Y, wide, h); k.fillStyle = '#000a'; k.fillRect(X, Y, k.measureText(L[i].name).width + 10, 20); k.fillStyle = '#ff0'; k.fillText(L[i].name, X + 5, Y + 15); }); return c.toDataURL(); }, [L, cols, wide]);
  fs.writeFileSync(to, Buffer.from(u.split(',')[1], 'base64')); await b.close(); return to; };
(async () => {
  if (cmd === 'serve') return serve();
  if (cmd === 'sheet' && words.length > 1) return console.log(await sheet(path.resolve(words[0]), words.slice(1), +arg('cols', 2), +arg('wide', 960)));
  if (cmd === 'stop') return console.log(await ask('stop').catch(() => 'It was not running.'));
  if (cmd === 'run' && words.length > 1) { const out = path.resolve(words[0]), jobs = words.slice(1), said = await call({ out, jobs }); console.log(said); if (/SHADER ERROR|FAILED|PAGE ERROR/.test(said)) process.exitCode = 1;
    if (rest.includes('--sheet')) { const L = jobs.flatMap(j => [...j.matchAll(/(?:^|,)(?:cam|shot|aim|page|shimmer|at:[\d.]+):([\w-]+)/g)].map(m => path.join(out, m[1] + '.png'))).filter(f => fs.existsSync(f)); if (L.length) console.log('All together: ' + await sheet(path.join(out, 'sheet.png'), L, +arg('cols', 2), +arg('wide', 960))); } return; }
  if (cmd === 'look') { const only = arg('only', ''), jobs = fs.readFileSync(path.join(__dirname, 'book.txt'), 'utf8').split('\n').map(l => l.trim()).filter(l => l && !l.startsWith('#') && l.includes(only)), out = path.join(ROOT, 'shots/look'); const said = await call({ out, jobs, book: rest.includes('--save') ? 'save' : 'check' }); console.log(said); if (/FAILED|ERROR/.test(said)) { process.exitCode = 1; return console.log('Something went wrong, see above.'); } return console.log(rest.includes('--save') ? 'Saved in tools/studio/book. Commit it so the next session compares with these.' : 'Pictures are in shots/look. Anything that changed has a NAME_compare.webp beside it. If you like the change: look --save'); }
  if (cmd === 'play') { const runs = +arg('runs', 4), skill = +arg('skill', .6), S = arg('sorties', '1,2,3,4,5').split(',').map(Number), jobs = S.flatMap(n => Array.from({ length: Math.ceil(runs / 2) }, (_, i) => `play:${n}:${Math.min(2, runs - i * 2)}:${skill}:${i * 2}`)), text = await call({ out: ROOT, jobs }), all = [...text.matchAll(/PLAY (\{.*\})/g)].map(m => JSON.parse(m[1])), av = (L, f) => L.length ? L.reduce((a, x) => a + f(x), 0) / L.length : 0, pad = (v, n) => String(v).padStart(n);
    console.log(`Bot skill ${skill}, ${runs} runs a sortie, each starting with a whole ship.\n\nsortie   won  seconds  hull left  lowest  kills  accuracy  jams  grenades  napalm  damage from`);
    for (const n of S) { const L = all.filter(x => x.n === n), g = av(L, x => x.took.gunfire || 0), k = av(L, x => x.took.rocket || 0); console.log(`${pad(n, 6)} ${pad(L.filter(x => x.won).length + '/' + L.length, 5)} ${pad(av(L, x => x.t).toFixed(0), 8)} ${pad(av(L, x => x.hull).toFixed(0), 10)} ${pad(Math.min(...L.map(x => x.low)).toFixed(0), 7)} ${pad(av(L, x => x.kills).toFixed(0), 6)} ${pad((av(L, x => x.acc) * 100).toFixed(0) + '%', 9)} ${pad(av(L, x => x.jams).toFixed(1), 5)} ${pad(av(L, x => x.nades).toFixed(1), 9)} ${pad(av(L, x => x.naps).toFixed(1), 7)}  gunfire ${g.toFixed(0)}, rockets ${k.toFixed(0)}`); }
    for (const x of all) if (x.stuck) console.log(`\nSortie ${x.n} never ended (${x.stuck.mode}): ${x.stuck.left} to go, ${x.stuck.boats} boats to come, still up: ${x.stuck.men.join('; ') || 'nobody'}`);
    const bad = text.split('\n').filter(l => /ERROR|FAILED|error:|warning:/.test(l)); console.log(bad.length ? '\nTrouble on the page:\n' + [...new Set(bad)].join('\n') : '\nNo errors on the page.'); return; }
  console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]);
})().catch(e => { console.error(e.message); process.exit(1); });
