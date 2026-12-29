#!/usr/bin/env node
/* Preflight: run this before publishing.

     node tools/check.js            looks for broken things (a second or two)
     node tools/check.js --fix      also packs models/*.bin (gzip) and corrects the byte count behind the loading bar
     node tools/check.js --play     also loads the game in a browser and flies a few seconds of every sortie, listing any error

   Exits with 1 when something is wrong. */
const fs = require('fs'), path = require('path'), { spawnSync } = require('child_process');
const ROOT = path.join(__dirname, '..'), at = (...p) => path.join(ROOT, ...p), read = f => fs.readFileSync(at(f), 'utf8'), has = k => process.argv.includes('--' + k), bad = [], warn = [];
const walk = d => fs.readdirSync(at(d), { withFileTypes: true }).flatMap(e => e.isDirectory() ? walk(path.join(d, e.name)) : [path.join(d, e.name)]), size = f => fs.statSync(at(f)).size, mb = n => (n / 1e6).toFixed(2) + ' MB';

// 1. every script parses
const js = [...walk('js'), ...walk('tools').filter(f => f.endsWith('.js'))]; for (const f of js) { const r = spawnSync(process.execPath, ['--check', at(f)], { encoding: 'utf8' }); if (r.status) bad.push(`${f} does not parse:\n   ` + r.stderr.split('\n').slice(0, 4).join('\n   ')); }

// 2. everything the page, the style sheet and the loader ask for is there
const html = read('index.html'), need = new Set([...html.matchAll(/(?:src|href)="([^"#:?]+)"/g)].map(m => m[1])); for (const f of walk('css')) for (const m of read(f).replace(/url\(("|')data:.*?\1\)/g, '').matchAll(/url\(["']?([^"')#:]+)["']?\)/g)) need.add(path.join(path.dirname(f), m[1]));
const util = read('js/util.js'), tex = (util.match(/TEX = \{([^}]*)\}/) || [, ''])[1].match(/\w+(?=:)/g) || [], raw = (() => { try { return eval(util.match(/RAW = (\[.*?\]);/)[1]); } catch { bad.push('could not read the RAW list in js/util.js'); return []; } })();
const loaded = new Set([...tex, ...raw].map(k => `tex/${k}.webp`)); for (const m of util.matchAll(/'(models\/[\w.]+)'/g)) loaded.add(m[1]); for (const f of loaded) need.add(f);
for (const f of need) if (!fs.existsSync(at(f))) bad.push('missing file: ' + f);
for (const f of [...walk('tex'), ...walk('models')]) if (!loaded.has(f)) warn.push(`${f} is never loaded (${mb(size(f))})`);

// 3. the .bin models travel gzipped (js/util.js unpacks them). The bakers write them plain, --fix packs them, always to the same bytes
for (const f of loaded) if (f.endsWith('.bin') && fs.existsSync(at(f))) { const b = fs.readFileSync(at(f)); if (b[0] === 0x1f && b[1] === 0x8b) continue; if (!has('fix')) { bad.push(`${f} is not packed. Run with --fix`); continue; } const g = spawnSync('gzip', ['-9nc'], { input: b, maxBuffer: 1e9 }), z = g.status === 0 ? g.stdout : require('zlib').gzipSync(b, { level: 9 }); /* the gzip program packs a tenth tighter than node */ fs.writeFileSync(at(f), z); console.log(`packed: ${f} ${mb(b.length)} -> ${mb(z.length)}`); }

// 4. the loading bar knows how much is coming
const sum = [...loaded].filter(f => fs.existsSync(at(f))).reduce((a, f) => a + size(f), 0), game = read('js/game.js'), says = +(game.match(/FILES = (\d+)/) || [])[1];
if (says !== sum) { if (has('fix')) { fs.writeFileSync(at('js/game.js'), game.replace(/FILES = \d+/, 'FILES = ' + sum)); console.log(`fixed: FILES in js/game.js ${says} -> ${sum}`); } else bad.push(`FILES in js/game.js is ${says} but the files add up to ${sum}. Run with --fix`); }

// 5. what a visitor downloads
const pub = ['index.html', ...['js', 'css', 'fonts', 'img', 'lib', 'models', 'tex', 'audio'].flatMap(walk)].filter(f => f !== 'js/dev.js'), big = pub.map(f => [size(f), f]).sort((a, b) => b[0] - a[0]);
console.log(`Whole game ${mb(pub.reduce((a, f) => a + size(f), 0))}, before the title shows ${mb(sum)}. Biggest: ${big.slice(0, 5).map(([n, f]) => `${f} ${mb(n)}`).join(', ')}`);

// 6. fly it
if (has('play')) { const r = spawnSync(process.execPath, [at('tools/studio/studio.js'), 'run', at('shots/check'), ...[1, 2, 3, 4, 5].map(n => `sortie:${n},fire,skip:4,nade,skip:3,napalm,skip:4,hold,shot:s${n}`)], { encoding: 'utf8' }), T = r.stdout + r.stderr, e = T.split('\n').filter(l => /ERROR|FAILED|error:/.test(l)); if (r.status || e.length) bad.push('the browser run had trouble:\n   ' + (e.join('\n   ') || T.slice(0, 600))); else console.log('Flew all five sorties with no errors. Pictures are in shots/check'); }

for (const w of warn) console.log('note: ' + w); for (const b of bad) console.log('PROBLEM: ' + b); console.log(bad.length ? `${bad.length} problem${bad.length > 1 ? 's' : ''}` : 'All good.'); process.exit(bad.length ? 1 : 0);
