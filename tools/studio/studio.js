#!/usr/bin/env node
/* Studio: looks at the game without a person at the keyboard.

   It keeps the game loaded in warm headless browsers, so a picture takes seconds instead of a full load each time.
   When a file in js/, css/, models/, tex/ or index.html changes, the warm pages reload on their own before the next shot.

     node tools/studio/studio.js serve [--pages 4] [--size 960x540] [--port 8300] [--root DIR]      leave this running
     node tools/studio/studio.js run OUTDIR job [job ...]      jobs run side by side, one per warm page
     node tools/studio/studio.js stop

   A job is a comma-separated list of words:
     free:MOOD            free camera, no gunner. MOOD: dusk haze monsoon night dawn
     cam:NAME:px/py/pz/tx/ty/tz/fov     take a picture from there (negative py or ty = metres above the ground)
     sortie:N             start sortie N (1 dusk, 2 haze, 3 monsoon, 4 night, 5 dawn)
     intro                play the opening film; then at:SECONDS[:NAME] takes a frame of it
     aim:NAME:yaw/pitch   point the gun and take a picture
     skip:SECONDS         let the game run on without drawing
     shot:NAME            take a picture as it stands
     strip:NAME:COUNT[:ms]   COUNT frames in a row (default 33 ms apart) plus NAME_diff.png, and prints how much each pixel flickers
     fire | hold          squeeze or let go of the trigger;   zoom | zoom:0;   nade  throws a grenade;   napalm  calls the jet
     page:NAME            picture of the whole page, menus included
     js:CODE              run anything in the page (write commas as ;; )
     size:WxH             change the picture size
     touch                pretend to be a phone (reloads the page)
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
    window.__pic = () => { const v = document.getElementById('view'), h = document.getElementById('hud'), c = document.createElement('canvas'); c.width = v.width; c.height = v.height; const k = c.getContext('2d'); k.drawImage(v, 0, 0); if (!window.__nohud) k.drawImage(h, 0, 0, c.width, c.height); return c.toDataURL('image/png'); };
    window.__free = m => { __skip(.5); const D = G.debug; D.mode = 'free'; G.setMood(m, D.renderer); const c = G.post.comp.uniforms; c.uExp.value = G.mood.exp; c.uSat.value = G.mood.sat || .94; c.uNt.value = G.mood.stars; D.scene.children.filter(o => o.userData.isTitle).forEach(o => o.visible = false); document.getElementById('title').hidden = true; window.__nohud = true; };
    window.__cam = a => { const D = G.debug, c = window.__c || (window.__c = new THREE.PerspectiveCamera(50, 1, .1, 2600)), gy = (x, y, z) => y < 0 ? -y + Math.max(0, G.h(x, z)) : y; D.scene.add(c); c.aspect = innerWidth / innerHeight; c.position.set(a[0], gy(a[0], a[1], a[2]), a[2]); c.fov = a[6] || 50; c.updateProjectionMatrix(); c.lookAt(a[3], gy(a[3], a[4], a[5]), a[5]); c.updateMatrixWorld(); G.camPos = c.position.clone(); G.focusLight(a[3], a[5]); G.U.uTime.value = 20; for (let i = 0; i < 2; i++) { D.renderer.shadowMap.needsUpdate = true; G.post.render(D.scene, c); } return __pic(); };
    window.__diff = L => new Promise(async done => { // how far each pixel strays from the mean of its neighbours in time: slow motion passes, flicker shows
      const I = await Promise.all(L.map(u => new Promise(k => { const i = new Image(); i.onload = () => k(i); i.src = u; }))), w = I[0].width, h = I[0].height, c = document.createElement('canvas'); c.width = w; c.height = h; const k = c.getContext('2d', { willReadFrequently: true }), D = I.map(i => { k.drawImage(i, 0, 0); return k.getImageData(0, 0, w, h).data; }), o = k.createImageData(w, h); let sum = 0, big = 0;
      for (let p = 0; p < w * h * 4; p += 4) { let m = 0; for (let f = 1; f < D.length - 1; f++) { let d = 0; for (let e = 0; e < 3; e++) d = Math.max(d, Math.abs(D[f][p + e] - (D[f - 1][p + e] + D[f + 1][p + e]) / 2)); m = Math.max(m, d); } sum += m; if (m > 24) big++; o.data[p] = Math.min(255, m * 5); o.data[p + 1] = Math.min(255, m * 2); o.data[p + 2] = 0; o.data[p + 3] = 255; } k.putImageData(o, 0, 0); done({ png: c.toDataURL(), mean: sum / w / h, hot: big / w / h }); });
  };
  // one browser each: pages that share a browser also share its one drawing thread
  const launch = () => chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'] });
  let stamp = 1; const pool = [];
  const load = async (s, touch = false) => {
    if (s.ctx) await s.ctx.close(); if (!s.b) s.b = await launch(); const b = s.b; s.stamp = stamp; s.log = []; s.used = false; s.touch = touch; s.ctx = await b.newContext({ viewport: touch ? { width: 844, height: 390 } : { width: W0, height: H0 }, deviceScaleFactor: 1, hasTouch: touch, isMobile: touch }); const p = s.p = await s.ctx.newPage(); p.setDefaultTimeout(600000);
    p.on('console', m => { if (['error', 'warning'].includes(m.type()) && !/GPU stall|deprecated/.test(m.text())) s.log.push(m.type() + ': ' + m.text().slice(0, 500)); }); p.on('pageerror', e => s.log.push('PAGE ERROR ' + e.message)); await p.addInitScript(hook);
    await p.goto(`http://localhost:${PORT + 1}/`); await p.waitForFunction(() => window.G && G.ready, null, { polling: 200, timeout: 120000 }); await p.evaluate(() => { window.__man = true; return new Promise(r => setTimeout(r, 300)); }); await p.evaluate(() => { window.__now = performance.now() + 1e5; });
  };
  const fresh = s => { s.busy = true; return s.ready = load(s).catch(e => { s.log.push('LOAD FAILED ' + e.message); s.stamp = 0; }).then(() => { s.busy = false; }); };
  for (let i = 0; i < N; i++) { const s = {}; pool.push(s); fresh(s); }
  // files changed: reload every idle page, once things have been quiet for a moment
  let tm; const poke = () => { clearTimeout(tm); tm = setTimeout(() => { stamp++; for (const s of pool) if (!s.busy) fresh(s); }, 500); };
  for (const d of ['js', 'css', 'models', 'tex', '.']) if (fs.existsSync(path.join(ROOT, d))) fs.watch(path.join(ROOT, d), (e, f) => { if (d !== '.' || f === 'index.html') poke(); });
  const save = (f, u) => { fs.mkdirSync(path.dirname(f), { recursive: true }); fs.writeFileSync(f, Buffer.from(u.split(',')[1], 'base64')); };
  const steps = async (s, out, job) => {
    const say = [], t0 = Date.now(), f = n => path.join(out, n + '.png'), num = v => v.split('/').map(Number); let p = s.p; s.used = true;
    for (const w of job.split(',')) { const i = w.indexOf(':'), k = i < 0 ? w : w.slice(0, i), v = i < 0 ? '' : w.slice(i + 1), [n, ...r] = v.split(':');
      const frame = (ms = 33.3) => p.evaluate(ms => { __fr(ms); return __pic(); }, ms);
      if (k === 'free') await p.evaluate(m => __free(m), v); else if (k === 'cam') save(f(n), await p.evaluate(a => __cam(a), num(r[0])));
      else if (k === 'sortie') { await p.evaluate(n => { __skip(1); __seed(20 + n); G.debug.newRun(n, 0); }, +v); await p.waitForTimeout(1700); await p.evaluate(() => { const D = G.debug, g = document.getElementById('cGo'); g.disabled = false; g.click(); D.heli.t = 60; D.heli.th = 1.2; __skip(.1); }); await p.waitForTimeout(500); }
      else if (k === 'aim') { const [y, q] = num(r[0]); await p.evaluate(([y, q]) => { const a = G.debug.aim; a.ty = a.y = y; a.tp = a.p = q; }, [y, q]); save(f(n), await frame()); }
      else if (k === 'skip') await p.evaluate(t => __skip(t), +v); else if (k === 'shot') save(f(n), await frame());
      else if (k === 'strip') { const L = [], c = +r[0] || 6; for (let j = 0; j < c; j++) { const u = await frame(+r[1] || 33.3); L.push(u); save(f(n + '_' + j), u); } const d = await p.evaluate(L => __diff(L), L); save(f(n + '_diff'), d.png); say.push(`${n}: flicker mean ${d.mean.toFixed(2)}/255, ${(d.hot * 100).toFixed(2)}% of pixels jump`); }
      else if (k === 'intro') { await p.evaluate(() => { __seed(5); G.debug.begin(true); }); await p.waitForTimeout(900); await p.evaluate(() => { for (let i = 0; i < 12; i++) __fr(33); }); }
      else if (k === 'at') { await p.evaluate(t => { const r = G.post.render; G.post.render = () => {}; let n = 0; while (G.debug.intro.t < t - .034 && n++ < 2000) __fr(33.33); G.post.render = r; }, +n); fs.mkdirSync(out, { recursive: true }); await p.evaluate(() => __fr(33.33)); await p.screenshot({ path: f(r[0] || 'i' + n) }); }
      else if (k === 'js') { const o = await p.evaluate(c => { const v = (0, eval)(c); return v === undefined ? null : JSON.stringify(v); }, v.replace(/;;/g, ',')); if (o) say.push(o); }
      else if (k === 'fire' || k === 'hold') await p.evaluate(on => { G.debug.inp.fire = on; }, k === 'fire');
      else if (k === 'zoom') await p.evaluate(on => { G.debug.inp.zoom = !!on; }, +(v || 1)); else if (k === 'nade') await p.evaluate(() => { G.debug.S.nadeT = 0; G.debug.nade(); }); else if (k === 'napalm') await p.evaluate(() => { G.debug.S.nap = 1; G.debug.napalm(); });
      else if (k === 'size') { const [a, c] = v.split('x').map(Number); await p.setViewportSize({ width: a, height: c }); await p.waitForTimeout(150); } else if (k === 'touch') { await load(s, true); p = s.p; }
      else if (k === 'page') { fs.mkdirSync(out, { recursive: true }); await p.screenshot({ path: f(n) }); } else if (k) say.push('unknown word ' + k); }
    return `${job.slice(0, 60)}  ${((Date.now() - t0) / 1000).toFixed(1)}s\n` + [...say, ...s.log].map(x => '   ' + x).join('\n');
  };
  const take = async () => { for (;;) { const s = pool.find(s => !s.busy); if (s) { s.busy = true; if (s.stamp !== stamp || s.used) { await load(s).catch(e => s.log.push('LOAD FAILED ' + e.message)); } return s; } await new Promise(r => setTimeout(r, 100)); } };
  http.createServer((q, r) => { let d = ''; q.on('data', c => d += c).on('end', async () => { if (q.url === '/stop') { r.end('bye\n'); await Promise.all(pool.map(s => s.b && s.b.close())); process.exit(0); } const { out, jobs } = JSON.parse(d); const R = await Promise.all(jobs.map(async j => { const s = await take(); try { return await steps(s, out, j); } catch (e) { return j + '  FAILED ' + e.message.slice(0, 600) + '\n' + s.log.join('\n'); } finally { fresh(s); } })); r.end(R.join('\n') + '\n'); }); }).setTimeout(0).listen(PORT, () => console.log(`studio on ${PORT}, showing ${ROOT}`));
}

const [, , cmd, ...rest] = process.argv;
if (cmd === 'serve') serve(); else if (cmd === 'run' || cmd === 'stop') {
  const a = rest.filter((x, i) => !x.startsWith('--') && !(rest[i - 1] || '').startsWith('--')), q = http.request({ port: PORT, method: 'POST', path: '/' + cmd, timeout: 0 }, r => r.pipe(process.stdout)); q.on('error', e => { console.error('Studio is not running? ' + e.message); process.exit(1); }); q.end(cmd === 'run' ? JSON.stringify({ out: path.resolve(a[0]), jobs: a.slice(1) }) : '');
} else console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]);
