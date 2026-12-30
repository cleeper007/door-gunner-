"""Turns the clean ElevenLabs takes in raw/ into the radio calls the game plays (audio/voice/*.mp3).
python3 radio.py [out dir]      needs numpy, scipy and ffmpeg

Three people, three different sets:
  pilot    the ship's own intercom: close mike, fairly wide, the rotor thumping through his voice
  lead     flight lead on an FM set: narrow, overdriven, static under it, squelch tail; breaks up as he goes in
  phantom  jet lead on UHF: talking into an oxygen mask, air rushing behind him
"""
import os, subprocess, sys
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, iirpeak, lfilter
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../../audio/voice'); SR = 16000
# "Lead" has to be sent to the voice as /liːdz/ and "Lead" as /liːd/, or they come back as the metal
# name: (take, start, end, who). Times are roughly the gaps between lines, in seconds
LINES = dict(
    start_1=('start', 0, 2.38, 'pilot'), start_2=('start', 2.38, 4.46, 'pilot'), start_3=('start', 4.46, 9, 'pilot'),
    rpg_1=('rpg', 0, 2.16, 'pilot'), rpg_2=('rpg', 2.16, 4.96, 'pilot'), rpg_3=('rpg', 4.96, 6.90, 'pilot'), rpg_4=('rpg', 6.90, 12, 'pilot'),
    aa_1=('guns', 0, 2.22, 'pilot'), aa_2=('guns', 2.22, 5.10, 'pilot'), boat_1=('guns', 5.10, 7.20, 'pilot'), boat_2=('guns', 7.20, 12, 'pilot'),
    low_1=('low', 0, 2.94, 'pilot'), low_2=('low', 2.94, 4.86, 'pilot'), crash_1=('low', 4.86, 7.42, 'pilot'), crash_2=('low', 7.42, 12, 'pilot'),
    warn_1=('alarm', .3, 3.5, 'pilot'), go_1=('alarm', 3.5, 5.12, 'pilot'), hit_1=('alarm', 5.12, 7.0, 'pilot'), hit_2=('alarm', 7.0, 12, 'pilot'),
    clear_1=('clear', 0, 2.56, 'pilot'), clear_2=('clear', 2.56, 9, 'pilot'),
    talk_1=('lead', 0, 3.0, 'lead'), may_1=('lead_down', 0, 12, 'lead'),
    nap_1=('phantom', 0, 2.70, 'phantom'), nap_2=('phantom', 2.70, 5.62, 'phantom'), run_1=('phantom', 5.62, 7.84, 'phantom'), run_2=('phantom_in', 0, 12, 'phantom'),
    # mission 1, in the order they are heard
    out_1=('out_fight', 0, 2.98, 'pilot'), out_2=('out_fight', 2.98, 4.69, 'pilot'), out_3=('out_fight', 4.69, 8.36, 'pilot'), out_4=('out_flight', 0, 3.30, 'pilot'),
    out_5=('out_flight', 3.30, 6.27, 'pilot'), out_6=('out_fight', 8.36, 11.29, 'pilot'), out_7=('out_fight', 11.29, 99, 'pilot'), out_8=('out_flight', 6.27, 9.10, 'pilot'),
    out_9=('out_flight', 9.10, 11.88, 'pilot'), out_10=('out_lead', 0, 3.70, 'lead'), out_11=('out_lead', 3.70, 99, 'lead'), out_12=('out_flight', 11.88, 99, 'pilot'))
db = lambda v: 10 ** (v / 20)
def load(f): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).astype(float)
def band(x, lo, hi, n=4): return sosfilt(butter(n, [lo, hi], 'band', fs=SR, output='sos'), x)
def peak(x, f, q, g):
    b, a = iirpeak(f, q, fs=SR); return x + lfilter(b, a, x) * (db(g) - 1)
def env(x, ms): return np.sqrt(np.maximum(sosfiltfilt(butter(1, 1000 / ms / 6.283, fs=SR, output='sos'), x * x), 1e-12))
def trim(x):
    e = env(x, 8); on = np.where(e > e.max() * .03)[0]; a, z = max(0, on[0] - int(.012 * SR)), min(len(x), on[-1] + int(.05 * SR)); x = x[a:z].copy(); f = int(.006 * SR); x[:f] *= np.linspace(0, 1, f); x[-f * 3:] *= np.linspace(1, 0, f * 3); return x
def cut(x, s):  # slide a cut to the quietest instant nearby, so no line keeps a piece of the next
    a, z = int(max(0, s - .13) * SR), int((s + .13) * SR)
    if s <= 0 or z >= len(x): return int(min(s * SR, len(x)))
    return a + int(np.argmin(env(x, 12)[a:z]))
def level(x, k):  # a radio's AGC: quiet syllables come up, shouts get squashed
    e = env(x, 28); return x * (np.maximum(e, e.max() * .05) / e.max()) ** (k - 1)
def crisp(x): return x + .9 * lfilter([1, -.9], [1], x)  # lift the consonants before the set squashes them
def rms(x): e = env(x, 30); return x / np.sqrt(np.mean(x[e > e.max() * .2] ** 2))
def clip(x, k, bias=.0): return np.tanh(x * k + bias) - np.tanh(bias)
def crackle(n, rate, r):
    d = np.zeros(n); i = r.random(n) < rate / SR; d[i] = r.uniform(-1, 1, i.sum()); return lfilter([1], [1, -.6], d)
def quicken(x, k):  # same voice, talking faster
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', f'atempo={k}', '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout, np.float32).astype(float)
PACE = dict(warn_1=1.08, may_1=1.12)  # these two have to land between the rocket and the crash in the opening scene
def radio(x, who, r, dying=False):
    pre, post = {'pilot': (.05, .07), 'lead': (.09, .16), 'phantom': (.09, .17)}[who]; x = np.concatenate([np.zeros(int(pre * SR)), rms(trim(x)), np.zeros(int(post * SR))]); n = len(x); t = np.arange(n) / SR; w = r.normal(0, 1, n)
    if who == 'pilot':
        y = level(band(crisp(x), 320, 4200, 3), .6); y = rms(peak(peak(y, 1250, 1.1, 4), 2500, 1.5, 5)); beat = (.5 + .5 * np.sin(6.283 * 10.8 * t + r.uniform(0, 6))) ** 3
        y = clip(y, 1.15, .1) * (1 - .14 * beat); bed = band(w, 300, 1500, 2) * (.018 + .085 * beat) + band(w[::-1], 1800, 3600, 2) * .016  # engine and blades leaking into the mike
        y = band(y + bed, 300, 4300, 3)
    elif who == 'lead':
        y = level(band(crisp(x), 430, 3300, 3), .55); y = rms(peak(y, 1500, 1.0, 5)); y = clip(y, 1.9, .18); hiss = band(w, 700, 3200, 2) * .055 + band(crackle(n, 26, r), 500, 3200, 2) * .6
        if dying:  # signal drops out in ragged bites and the static comes up to fill them
            g = np.ones(n)
            for a, d in ((.47, .055), (.70, .05), (.93, .3)):
                i = int(a * n); g[i:i + int(d * SR)] = .06
            g = sosfiltfilt(butter(1, 55, fs=SR, output='sos'), g); y = y * g; hiss = hiss * (1 + 2.6 * (1 - g)) * (1 + 1.2 * t / t[-1])
        y = band(y + hiss, 430, 3300, 3)
    else:
        m = x.copy()  # a rubber cup over the mouth: two short reflections and a boxy hump
        for ms, g in ((.62, .3), (1.35, -.2)):
            k = int(ms * SR / 1000); m[k:] += x[:-k] * g
        y = level(band(crisp(m), 360, 3400, 3), .6); y = rms(peak(peak(y, 760, 1.6, 4), 1900, 2.2, 5)); y = clip(y, 1.4, .12)
        y = band(y + band(w, 900, 3000, 2) * (.075 + .02 * np.sin(6.283 * .7 * t)) + band(crackle(n, 9, r), 500, 3000, 2) * .4, 380, 3400, 3)
    # keying up and letting go: a tick, then for the far sets a burst of open squelch
    f = int(.004 * SR); y[:f] *= np.linspace(0, 1, f)
    if who != 'pilot':
        q = int((post - .06) * SR); s = band(r.normal(0, 1, n), 700, 3100, 2) * .42; g = np.zeros(n); g[-q:] = np.exp(-np.linspace(0, 3.2, q)); g[:int(.028 * SR)] = np.linspace(.7, 0, int(.028 * SR)); y = y + s * g
    y[-f:] *= np.linspace(1, 0, f); y = rms(y) * .2; return np.tanh(y / .8) * .8
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); takes = {}; total = 0
    for i, (name, (take, a, z, who)) in enumerate(LINES.items()):
        if take not in takes: takes[take] = load(os.path.join(HERE, 'raw', take + '.mp3'))
        x = takes[take][cut(takes[take], a):cut(takes[take], z)]; y = radio(quicken(x, PACE[name]) if name in PACE else x, who, np.random.default_rng(100 + i), name == 'may_1'); f = os.path.join(OUT, name + '.mp3')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', '48k', f], input=y.astype(np.float32).tobytes(), check=True); total += os.path.getsize(f)
        print(f'{name:9s}{who:9s}{len(y) / SR:5.2f}s peak {np.abs(y).max():.2f}')
    print(total, 'bytes')
