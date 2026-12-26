// All sound: the music tape, plus recorded-style takes of the guns, rotor, explosions and radio from audio/sfx.
{
  const { rand, clamp } = G; let ctx, master, sfx, music, hp, lp, mGain, rotor, rotorG, rotorR = 1, tape, tapeEl; const buf = {};
  const make = (dur, fn, vol = 1) => { const n = ctx.sampleRate * dur | 0, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0), sr = ctx.sampleRate; fn(d, n, sr); let m = 0; for (let i = 0; i < n; i++) m = Math.max(m, Math.abs(d[i])); if (m) for (let i = 0; i < n; i++) d[i] *= vol / m; return b; };
  const nz = () => Math.random() * 2 - 1, LP = () => { let y = 0; return (x, f, sr) => y += (1 - Math.exp(-6.283 * f / sr)) * (x - y); };
  // how many takes there are of each sound; several are shuffled so nothing repeats like a machine
  const TAKES = { m60: 4, ak: 3, heavy: 2, boom: 4, crash: 1, napalm: 1, jet: 1, thunder: 2, ping: 3, whiz: 3, rpg: 2, thump: 2, hiss: 1, clack: 2, squelch: 2, tick: 3 }, LONG = ['boom', 'crash', 'napalm', 'jet', 'thunder', 'rpg', 'hiss']; // long ones are mp3, short ones wav so they start on time
  const decode = async url => { const r = await fetch(url); if (!r.ok) throw 0; const d = await r.arrayBuffer(), O = window.OfflineAudioContext || window.webkitOfflineAudioContext; return new Promise((ok, no) => { const p = new O(2, 1, 44100).decodeAudioData(d, ok, no); if (p && p.catch) p.catch(no); }); };
  const stock = () => { for (const [k, n] of Object.entries(TAKES)) { buf[k] = []; for (let i = 1; i <= n; i++) decode(`audio/sfx/${k}_${i}.${LONG.includes(k) ? 'mp3' : 'wav'}`).then(b => buf[k].push(b)).catch(() => { }); } decode('audio/sfx/rotor.wav').then(b => { buf.rotor = b; blades(); }).catch(() => { }); };
  const blades = () => { if (!ctx || rotor || !buf.rotor) return; rotor = ctx.createBufferSource(); rotor.buffer = buf.rotor; rotor.loop = true; rotor.playbackRate.value = rotorR; rotor.connect(rotorG); rotor.start(); };
  // far = metres away: the air takes the top end off distant sounds
  const play = (b, vol = 1, rate = 1, pan = 0, delay = 0, far = 0) => { if (!ctx || ctx.state !== 'running' || !b || !b.length) return; let i = Math.random() * b.length | 0; if (i === b.last && b.length > 1) i = (i + 1) % b.length; b.last = i; const s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b[i]; s.playbackRate.value = rate; g.gain.value = vol; let o = s; if (far > 15) { const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 500 + 19000 * Math.exp(-far / 75); f.Q.value = .5; o = s.connect(f); } o.connect(g); if (pan && ctx.createStereoPanner) { const p = ctx.createStereoPanner(); p.pan.value = clamp(pan, -1, 1); g.connect(p); p.connect(sfx); } else g.connect(sfx); s.start(ctx.currentTime + delay); };
  let raw = null, failed = false, vol = { music: .7, sfx: .8 }, mode = 'radio';
  // cut dead air off both ends, even out the level, and round the ends off so the loop does not click
  const spool = b => { const n = b.length, sr = b.sampleRate, ch = []; for (let c = 0; c < b.numberOfChannels; c++) ch.push(b.getChannelData(c)); const loud = i => { for (const d of ch) if (Math.abs(d[i]) > .006) return true; return false; }; let a = 0, z = n - 1; while (a < z && !loud(a)) a++; while (z > a && !loud(z)) z--; if (z - a < sr * 2) return b; const m = z - a + 1, o = ctx.createBuffer(ch.length, m, sr), f = Math.min(sr * .02 | 0, m >> 1); let e = 0; for (let i = a; i <= z; i += 7) e += ch[0][i] * ch[0][i]; const k = clamp(.17 / Math.sqrt(e / (m / 7) + 1e-9), .3, 6);
    ch.forEach((d, c) => { const q = o.getChannelData(c); for (let i = 0; i < m; i++) q[i] = d[a + i] * k * Math.min(1, i / f, (m - 1 - i) / f); }); return o; };
  let reelBuf = null; const spin = () => { tape = ctx.createBufferSource(); tape.buffer = reelBuf; tape.loop = true; tape.connect(hp); tape.start(); };
  const roll = b => { reelBuf = spool(b); spin(); };
  // the opening scene has its own song, played clean; the tape stays silent until the player takes the gun
  const CUE = 0, OPEN = 1.35; // where in audio/opening.mp3 the scene starts, and how loud
  let opener = null, film = false, song = null; // opener = decoded clip; song = { at, src, g } while it is wanted
  const level = () => film ? 0 : LEVEL[mode] || LEVEL.radio;
  const cue = () => { if (!song || song.src || !opener || !ctx) return; const p = song.at + (song.t ? ctx.currentTime - song.t : 0); if (p >= opener.duration) return; const s = song.src = ctx.createBufferSource(), g = song.g = ctx.createGain(); s.buffer = opener; s.connect(g); g.connect(music); g.gain.setValueAtTime(0, ctx.currentTime); g.gain.linearRampToValueAtTime(OPEN, ctx.currentTime + .015); song.at = p; song.t = ctx.currentTime; s.start(0, p); };
  const lift = s => { if (!s || !s.src) return; const t = ctx.currentTime; s.g.gain.cancelScheduledValues(t); s.g.gain.setTargetAtTime(0, t, .012); s.src.stop(t + .1); s.src = null; };
  const thread = async () => { try { opener = await decode('audio/opening.mp3'); cue(); } catch { opener = false; } };
  // some phones will not unpack a video's sound directly, so play it through a hidden player instead
  const reel = file => new Promise((ok, no) => { const v = document.createElement('video'); v.playsInline = true; v.loop = true; v.src = URL.createObjectURL(file); v.onerror = () => no(new Error('unplayable')); v.oncanplay = () => { v.oncanplay = null; try { ctx.createMediaElementSource(v).connect(hp); } catch (e) { no(e); return; } eject(); reelEl = v; v.play().then(ok, no); }; v.load(); }); let reelEl = null, ownBlob = null;
  const startTape = () => { if (!ctx || tape || !raw) return; const r = raw; raw = null; ctx.decodeAudioData(r).then(b => { if (!tape) roll(b); }).catch(() => { if (ownBlob) reel(ownBlob).catch(() => fallback()); else fallback(); }); };
  const db = fn => new Promise((ok, no) => { const r = indexedDB.open('doorgunner', 1); r.onupgradeneeded = () => r.result.createObjectStore('tape'); r.onerror = () => no(r.error); r.onsuccess = () => { const q = fn(r.result.transaction('tape', 'readwrite').objectStore('tape')); q.onsuccess = () => ok(q.result); q.onerror = () => no(q.error); }; });
  const eject = () => { if (tape) { try { tape.stop(); } catch { } tape.disconnect(); tape = null; } if (reelEl) { reelEl.pause(); URL.revokeObjectURL(reelEl.src); reelEl = null; } if (tapeEl) { tapeEl.pause(); tapeEl = null; } };
  const fallback = () => { failed = true; if (tapeEl || !ctx) return; tapeEl = new Audio('audio/theme.mp3'); tapeEl.loop = true; tapeEl.volume = vol.music * .6; if (!film) tapeEl.play().catch(() => { }); };
  // a flight helmet on the intercom: mono, narrow band, honky, pushed a little too hard, static underneath, chopped by the rotor
  const LEVEL = { radio: .4, full: .66 };
  const headset = () => { const F = (type, f, q, g) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; if (q) b.Q.value = q; if (g) b.gain.value = g; return b; };
    hp.channelCount = 1; hp.channelCountMode = 'explicit'; hp.frequency.value = 340; hp.Q.value = .8; lp.frequency.value = 3300; lp.Q.value = .9;
    const drive = ctx.createGain(), sq = ctx.createDynamicsCompressor(), sh = ctx.createWaveShaper(), cv = new Float32Array(1025); drive.gain.value = 1.9; sq.threshold.value = -24; sq.ratio.value = 7; sq.attack.value = .006; sq.release.value = .12; for (let i = 0; i < 1025; i++) { const x = i / 512 - 1; cv[i] = Math.tanh(x * 2.3 + .12) - Math.tanh(.12); } sh.curve = cv; sh.oversample = '2x';
    const chop = ctx.createGain(), lfo = ctx.createOscillator(), dep = ctx.createGain(); chop.gain.value = .92; lfo.frequency.value = 10.8; dep.gain.value = .075; lfo.connect(dep); dep.connect(chop.gain); lfo.start();
    [hp, F('highpass', 320, .7), F('peaking', 1150, .9, 4), F('peaking', 2300, 1.6, 6), sq, drive, sh, lp, F('lowpass', 3700, .7), chop, mGain].reduce((a, b) => (a.connect(b), b));
    const st = ctx.createBufferSource(), sg = ctx.createGain(); st.buffer = make(4, (d, n, sr) => { const a = LP(); let k = 0; for (let i = 0; i < n; i++) { if (Math.random() < 5 / sr) k = rand(.4, 1); k *= .985; d[i] = a(nz(), 3000, sr) * .32 + nz() * k; } }, .5); st.loop = true; sg.gain.value = .022; st.connect(sg); sg.connect(lp); st.start(); };
  const A = G.audio = {
    vol, get ready() { return !!ctx; },
    // fetch the tape with real byte progress
    async load(onP) { if (opener === null) { thread(); stock(); } try { const own = await db(o => o.get('own')); if (own) { this.own = own.name; ownBlob = own; raw = await own.arrayBuffer(); startTape(); onP(1); return; } } catch { }
      try { const r = await fetch('audio/theme.mp3'); if (!r.ok) throw 0; const total = 5283144, rd = r.body.getReader(), parts = []; let n = 0; for (; ;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); n += value.length; onP(Math.min(1, n / total)); } const u = new Uint8Array(n); let o = 0; for (const p of parts) { u.set(p, o); o += p.length; } raw = u.buffer; startTape(); } catch (e) { failed = true; if (ctx) fallback(); } onP(1); },
    own: '',
    // file = the player's own song, or nothing to go back to the built-in one
    async swap(file) { this.start(); if (file) { let b = null; try { b = await ctx.decodeAudioData(await file.arrayBuffer()); } catch { } if (b) { eject(); roll(b); } else await reel(file); failed = false; ownBlob = file; this.own = file.name; try { await db(o => o.put(file, 'own')); } catch { } } else { this.own = ''; ownBlob = null; try { await db(o => o.delete('own')); } catch { } eject(); await this.load(() => { }); } },
    start() { if (ctx) { ctx.resume(); return; } const AC = window.AudioContext || window.webkitAudioContext; if (!AC) return; ctx = new AC(); const cp = ctx.createDynamicsCompressor(); cp.threshold.value = -13; cp.ratio.value = 5; cp.attack.value = .004; cp.release.value = .16; master = ctx.createGain(); master.connect(cp); { const g = ctx.createGain(), w = ctx.createWaveShaper(), c = new Float32Array(2049); g.gain.value = 1 / 3; for (let i = 0; i < 2049; i++) { const x = (i / 1024 - 1) * 3, m = Math.abs(x); c[i] = m < .7 ? x : Math.sign(x) * (.7 + .27 * Math.tanh((m - .7) / .27)); } w.curve = c; cp.connect(g); g.connect(w); w.connect(ctx.destination); } // rounds off peaks when everything goes up at once
      sfx = ctx.createGain(); sfx.connect(master); music = ctx.createGain(); mGain = ctx.createGain(); hp = ctx.createBiquadFilter(); hp.type = 'highpass'; lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; headset(); mGain.connect(music); music.connect(master);
      mGain.gain.value = LEVEL.radio; rotorG = ctx.createGain(); rotorG.gain.value = 0; rotorG.connect(sfx); blades(); this.volume(); ctx.resume(); startTape(); if (failed) fallback(); },
    // 'radio' = helmet hanging on its hook, 'full' = helmet on
    tape(m) { const was = film; mode = m; film = false; lift(song); song = null; if (!ctx) return; const t = ctx.currentTime; mGain.gain.cancelScheduledValues(t);
      if (was) { if (tapeEl) tapeEl.play().catch(() => { }); if (m === 'full') { if (tape) { try { tape.stop(); } catch { } tape.disconnect(); spin(); } for (const e of [reelEl, tapeEl]) if (e) e.currentTime = 0; } } // from the top
      mGain.gain.setTargetAtTime(level(), t, was ? .06 : .3); },
    // opening scene: hush the tape, bring its own song in, and cut it dead
    film() { if (opener === false) return; film = true; if (!ctx) return; const t = ctx.currentTime; mGain.gain.cancelScheduledValues(t); mGain.gain.setTargetAtTime(0, t, .12); if (tapeEl) tapeEl.pause(); },
    opening() { if (!film || !ctx) return; song = { at: CUE, t: ctx.currentTime }; cue(); },
    cut() { lift(song); song = null; },
    get song() { return { film, on: !!(song && song.src), at: song && song.t ? song.at + ctx.currentTime - song.t : 0, tape: ctx ? mGain.gain.value : 0 }; },
    volume() { if (!ctx) return; const t = ctx.currentTime; music.gain.setTargetAtTime(vol.music, t, .05); sfx.gain.setTargetAtTime(vol.sfx, t, .05); if (tapeEl) tapeEl.volume = vol.music * .6; },
    // the rotors sit back under the opening song and swell when it cuts
    rotor(v, r = 1) { if (!ctx) return; rotorG.gain.setTargetAtTime(film && song ? v * .4 : v, ctx.currentTime, .2); rotorR = r; if (rotor) rotor.playbackRate.setTargetAtTime(r, ctx.currentTime, .25); },
    duck(d = .45, T = 1) { if (!ctx || film) return; const t = ctx.currentTime, b = level(); mGain.gain.cancelScheduledValues(t); mGain.gain.setTargetAtTime(b * d, t, .03); mGain.gain.setTargetAtTime(b, t + T * .4, T * .5); },
    suspend() { if (!ctx) return; this.rotor(0); if (song && song.t) { song.at += ctx.currentTime - song.t; song.t = 0; lift(song); } },
    wake() { if (song && !song.src) { cue(); if (!song.t) song.t = ctx.currentTime; } },
    shot() { play(buf.m60, .7, rand(.97, 1.03)); }, ak(d, pan) { play(buf.ak, clamp(1.1 - d / 150, .12, .8) * .55, rand(.9, 1.1), pan, d / 340); }, heavy(d, pan) { play(buf.heavy, clamp(1.3 - d / 170, .3, 1) * .85, rand(.94, 1.04), pan, d / 340, d); },
    boom(d, pan, k = 1) { play(buf.boom, clamp(1.25 - d / 210, .25, 1.1) * 1.3 * k, rand(.88, 1.08) / Math.sqrt(k), pan, d / 600, d); }, crash(d = 2, pan = 0) { play(buf.crash, clamp(1.3 - d / 160, .3, 1.2), rand(.95, 1.04), pan, d / 600, d); }, thunder(pan) { play(buf.thunder, .9, rand(.85, 1.1), pan); }, napalm() { play(buf.napalm, 1.2); this.duck(.35, 3); }, jet() { play(buf.jet, 1.4); this.duck(.5, 3); },
    ping() { play(buf.ping, .55, rand(.85, 1.2), rand(-.6, .6)); }, whiz(pan) { play(buf.whiz, .5, rand(.8, 1.3), pan); }, rpg(d, pan) { play(buf.rpg, clamp(1.2 - d / 180, .3, .9), rand(.9, 1.1), pan); }, thump() { play(buf.thump, .9); }, hiss() { play(buf.hiss, .8); }, clack() { play(buf.clack, .6); }, radio() { play(buf.squelch, .75); }, tick(k) { play(buf.tick, k ? .8 : .5, k ? .8 : rand(.95, 1.15)); }
  };
}
