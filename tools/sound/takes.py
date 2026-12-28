"""Repairs the recorded effects and makes the ones that were missing: audio/sfx/*.
python3 takes.py [names ...]     needs numpy, scipy and ffmpeg. No names: everything. --out DIR writes somewhere else

The untouched recordings are read from git, as they were in commit a65e6a0, so running this twice never repairs a repair.

  m60 heavy     the takes were cut out of a faster burst, with the next round still in them 70 ms on. That is taken out, the squared tops are rebuilt, and heads and tails are crossed for more takes
  ak            10 dB louder with the peaks held, and a crack on top, so rifles are heard over the rotor
  rotor         only beats that land where they should, the 605 Hz whine taken down, more slap for small speakers
  air rain      wind past an open door, rain on the roof. rocket, boat: motors that run for as long as they are needed
  tick kill     a small dry click for a hit, two for a kill. wood water dirt: our own rounds landing
  the rest      second takes of the jet and napalm, more near misses, the crack of near lightning, a horn, a flare, a hot barrel, a menu click

Loops are mp3 files a little longer than one turn and exactly periodic, so the game can loop them from LEAD to LEAD + turn (LOOPS in js/audio.js) whatever a browser does with the ends of the file."""
import os, subprocess, sys
import numpy as np
from scipy import signal
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../..'); argv = sys.argv[1:]; OUT = os.path.join(ROOT, 'audio/sfx')
if '--out' in argv: i = argv.index('--out'); OUT = argv[i + 1]; del argv[i:i + 2]
SR, REV, LEAD = 44100, 'a65e6a0', .15
TURN = dict(rotor=96 * 4083 / SR, air=9.0, rain=7.0, rocket=2.0, boat=2.4)  # seconds in one turn of each loop
db = lambda v: 10 ** (v / 20); ms = lambda t: int(round(t * SR / 1000)); rms = lambda x: np.sqrt(np.mean(np.square(x)) + 1e-20)
def src(f):
    raw = subprocess.run(['git', '-C', ROOT, 'show', f'{REV}:audio/sfx/{f}'], capture_output=True, check=True).stdout
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', '-', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], input=raw, capture_output=True, check=True).stdout, np.float32).astype(float)
def put(name, x, rate=None):
    """wav for anything that has to start on time, mp3 (rate in kbit/s) for long ones. Two columns are stereo"""
    os.makedirs(OUT, exist_ok=True); x = np.clip(x, -1, 1); ch = 1 if x.ndim == 1 else x.shape[1]; f = os.path.join(OUT, name + ('.mp3' if rate else '.wav'))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-map_metadata', '-1', '-bitexact', *(['-b:a', f'{rate}k'] if rate else ['-c:a', 'pcm_s16le']), f], input=x.astype(np.float32).tobytes(), check=True)
    print(f'{os.path.basename(f):16s} {len(x) / SR:5.2f} s  {os.path.getsize(f) / 1024:5.0f} KB  peak {20 * np.log10(np.abs(x).max()):5.1f}  loudest tenth {20 * np.log10(max(rms(x[i:i + 4410]) for i in range(0, max(1, len(x) - 4410), 441))):5.1f}')
def sos(kind, f, n=2): return signal.butter(n, f, kind, fs=SR, output='sos')
def filt(x, kind, f, n=2): return signal.sosfilt(sos(kind, f, n), x, axis=0)
def bell(x, f, q, g):
    A = db(g / 2); w = 2 * np.pi * f / SR; a = np.sin(w) / 2 / q; b = np.array([1 + a * A, -2 * np.cos(w), 1 - a * A]); c = np.array([1 + a / A, -2 * np.cos(w), 1 - a / A]); return signal.lfilter(b / c[0], c / c[0], x, axis=0)
def env(x, t): n = ms(t) | 1; return np.sqrt(np.convolve(x * x, np.hanning(n) / np.hanning(n).sum(), 'same') + 1e-14)
def hold(x, top):  # round off what goes over, leave the rest alone
    k = top * .7; a = np.abs(x); return np.where(a < k, x, np.sign(x) * (k + (top - k) * np.tanh((a - k) / (top - k))))
def ends(x, a=1, z=30): x = x.copy(); n = ms(a); x[:n] *= np.linspace(0, 1, n); n = ms(z); x[-n:] *= np.cos(np.linspace(0, np.pi / 2, n)) ** 2; return x
def speed(x, r):  # r may be one number or a curve, for a pitch that bends
    pos = np.arange(0, len(x) - 1, r) if np.isscalar(r) else np.cumsum(np.interp(np.linspace(0, 1, int(len(x) * 1.6)), np.linspace(0, 1, len(r)), r)); pos = pos[pos < len(x) - 2]
    up = signal.resample_poly(x, 2, 1); return np.interp(pos * 2, np.arange(len(up)), up)

# ---------- guns ----------
def declip(x, lim=.985):
    """The squared tops drawn back in as curves that leave and rejoin the wave at its own slope"""
    x = x.copy(); top = np.abs(x).max() * lim; hot = np.where(np.abs(x) >= top)[0]
    if not len(hot): return x
    for run in np.split(hot, np.where(np.diff(hot) > 2)[0] + 1):
        a, z = run[0] - 1, run[-1] + 1
        if z - a < 4 or a < 2: continue
        n = z - a; u = np.linspace(0, 1, n + 1); s0, s1 = (x[a] - x[a - 2]) / 2 * n, (x[z + 2] - x[z]) / 2 * n; s0, s1 = np.clip([s0, s1], -3, 3)
        x[a:z + 1] = x[a] * (2 * u ** 3 - 3 * u ** 2 + 1) + s0 * (u ** 3 - 2 * u ** 2 + u) + x[z] * (3 * u ** 2 - 2 * u ** 3) + s1 * (u ** 3 - u ** 2)
    return x
def one_bang(x, a, z, take, seed):
    """Lifts out a..z ms, where the next round went off, and fills it with the sound's own dying roar, taken from `take` ms on, faded to run straight from before to after"""
    r = np.random.default_rng(seed); A, Z, f = ms(a), ms(z), ms(6); n = Z - A; e = env(x, 9); e0, e1 = np.median(e[A - ms(14):A - ms(1)]), np.median(e[Z + ms(2):Z + ms(26)])
    t = x[ms(take):ms(take) + n]; w = t / env(t, 9)  # evened out, so only the grain of it is used
    fill = w * np.exp(np.linspace(np.log(e0), np.log(min(e1, e0)), n)); m = np.ones(len(x)); up = np.linspace(0, np.pi / 2, f); m[A:A + f] = np.cos(up); m[Z - f:Z] = np.sin(up); m[A + f:Z - f] = 0
    y = x * m; g = np.ones(n); g[:f] = np.sin(up); g[-f:] = np.cos(up); y[A:Z] += fill * g; return y
def cross(a, b, at, wide=14):  # the start of one shot with the tail of another
    n = min(len(a), len(b)); A, w = ms(at), ms(wide); u = np.zeros(n); u[A:A + w] = np.linspace(0, 1, w); u[A + w:] = 1; k = rms(a[A:A + w]) / rms(b[A:A + w]); return a[:n] * np.cos(u * np.pi / 2) + b[:n] * np.sin(u * np.pi / 2) * np.clip(k, .5, 2)
def rattle(n, seed, amp):  # belt links and brass: a few tiny dull clinks, never the same twice
    r = np.random.default_rng(seed); y = np.zeros(n); t = np.arange(ms(14)) / SR
    for _ in range(5):
        i = ms(r.uniform(22, 95)); c = sum(r.uniform(.4, 1) * np.sin(6.283 * f * t + r.uniform(0, 6)) for f in r.uniform(3200, 7800, 4)) + r.normal(0, 1.2, len(t)); y[i:i + len(t)] += c * np.exp(-t * r.uniform(330, 600)) * r.uniform(.3, 1)
    return y * amp / 3
def m60():
    raw = [declip(src(f'm60_{i}.wav')) for i in (1, 2, 3, 4)]
    A = [one_bang(x, a, z, 96, i) for i, (x, (a, z)) in enumerate(zip(raw, ((56, 92), (57, 92), (55, 96), (56, 92))))]
    A += [speed(cross(A[2], A[0], 26), 1.025), speed(cross(A[1], A[3], 28), .975)]  # two more, from heads and tails that have not met
    for i, x in enumerate(A):
        x = x[:ms(403 + i * 3)]; n = len(x); t = np.arange(n) / SR; first = np.exp(-np.maximum(0, t - .012) / .012)
        x = bell(x, 112, .9, 2.5); x = x + .22 * filt(x, 'bandpass', [2900, 6200]) * first + rattle(n, 40 + i, .022)  # chest, and a little snap at the front only
        x = hold(x / np.abs(x).max() * 1.12, .93); put(f'm60_{i + 1}', ends(x * db([0, -.3, .2, -.2, -.4, 0][i]), .4, 60))
def heavy():
    raw = [declip(src(f'heavy_{i}.wav')) for i in (1, 2)]
    A = [one_bang(raw[0], 55, 118, 128, 1), one_bang(raw[1], 62, 118, 130, 2)]; A += [speed(cross(A[0], A[1], 40), .97), speed(cross(A[1], A[0], 44), 1.03)]
    for i, x in enumerate(A): x = x[:ms(700 + i * 4)]; x = hold(x / np.abs(x).max() * 1.1, .93); put(f'heavy_{i + 1}', ends(x, .4, 160))
def ak():
    raw = [src(f'ak_{i}.wav') for i in (1, 2, 3)]; A = raw + [speed(cross(raw[0], raw[2], 45), 1.04), speed(cross(raw[2], raw[1], 45), .965)]
    for i, x in enumerate(A):
        x = x[:ms(500 + i * 5)]; n = len(x); r = np.random.default_rng(70 + i); at = np.argmax(np.abs(x)); t = np.arange(n) / SR - at / SR + .002
        crack = filt(r.normal(0, 1, n), 'bandpass', [1900, 5200]) * np.where(t > 0, np.exp(-t / .0065) + .10 * np.exp(-t / .05), 0) * np.clip(t / .0006, 0, 1)
        x = x / np.abs(x).max(); y = x + .9 * filt(x, 'bandpass', [1700, 5000]) + .55 * crack / np.abs(crack).max(); put(f'ak_{i + 1}', ends(hold(y * 1.75, .93), .4, 150))

# ---------- loops: everything here is a circle, so there is no join ----------
def ring(n, seed): return np.fft.rfft(np.random.default_rng(seed).normal(0, 1, n))
def tint(n, seed, pts):  # noise with a drawn spectrum: (Hz, dB) points, straight lines between them on a log scale
    f = np.fft.rfftfreq(n, 1 / SR); g = np.interp(np.log(np.maximum(f, 1)), np.log([p[0] for p in pts]), [p[1] for p in pts]); return np.fft.irfft(ring(n, seed) * db(g) * (f > 15), n)
def sway(n, seed, hz, lo, hi):  # slow random movement between two levels, in dB
    f = np.fft.rfftfreq(n, 1 / SR); y = np.fft.irfft(ring(n, seed) * np.exp(-(f / hz) ** 2) * (f > 0), n); y = np.clip(y / y.std() / 2, -1, 1) * .5 + .5; return db(lo + (hi - lo) * y)
def loop(name, x, rate): n = len(x); k = ms(LEAD * 1000 + 250); assert n == round(TURN[name] * SR), (name, n); put(name, np.concatenate([x, x[:k]]), rate)
def rotor():
    """96 beats, chained from the clean stretches of the take (beats 0, 1 and 56 to 58 of 64 are smeared doubles). Joins are half way between blades"""
    x = src('rotor.wav'); T = 4083.0; n = len(x); x = np.tile(x, 3)[n - 6000:2 * n + 6000]; o = 6000
    e = env(filt(x, 'highpass', 300), 5); ph = max(range(0, 4083, 20), key=lambda p: sum(e[o + int(p + k * T) - 60:o + int(p + k * T) + 60].sum() for k in range(5, 52)))
    def beat(k):  # where blade k really lands, near where it should
        c = o + int(ph + k * T); w = 330; return c - w + int(np.argmax(e[c - w:c + w]))
    B = {k: beat(k) for k in range(3, 55)}; half = 2041; f = ms(22)
    # runs of beats, each starting where the last left off in level. The same stretch never comes twice within three seconds
    runs = [(4, 28), (30, 54), (12, 36), (20, 44)]; out = np.zeros(int(96 * T) + 8000); pos = 0
    lv = lambda k: rms(x[B[k] - half:B[k] + half])
    base = np.median([lv(k) for k in range(4, 54)])
    for a, z in runs:
        for j, k in enumerate(range(a, z)):  # each blade is set exactly on the beat, bent by no more than the few ms it was off
            s = x[B[k] - half - f // 2:B[k] + half + f // 2 + 1] * np.clip(base / lv(k), .8, 1.25); w = np.ones(len(s)); up = np.sin(np.linspace(0, np.pi / 2, f)); w[:f] = up; w[-f:] = up[::-1]; i = int(round(pos * T)) ; out[i:i + len(s)] += s * w; pos += 1
    N = 96 * 4083; y = out[:N].copy(); y[:len(out) - N] += out[N:]
    F = np.fft.rfft(y); fr = np.fft.rfftfreq(N, 1 / SR)
    for c, wd, g in ((605.5, 16, -15), (1211, 22, -8)): F *= db(g * np.exp(-((fr - c) / wd) ** 2))
    y = np.fft.irfft(F * (fr > 22), N)
    # blade slap: the take's own middle, opened up where each blade passes, and a breath of new noise shaped by the same pulse
    t = (np.arange(N) % 4083 - half) / SR; slap = np.where(t > -.003, np.exp(-np.maximum(0, t) / .011), np.exp(t / .0035 + .857)); slap = np.clip(slap, 0, 1); C = lambda v, lo, hi: np.fft.irfft(np.fft.rfft(v) * (1 / np.sqrt(1 + (lo / np.maximum(fr, 1)) ** 6)) / np.sqrt(1 + (fr / hi) ** 6), N)
    r = np.random.default_rng(5); each = np.repeat(db(r.uniform(-2.5, 1.5, 96)), 4083); mid = C(y, 700, 3200); nz = C(r.normal(0, 1, N), 850, 2600)
    y = y + mid * (.6 + 2.6 * slap) + nz / rms(nz) * rms(y) * .42 * slap * each
    loop('rotor', hold(y / np.abs(y).max() * 1.5, .93), 112)
def air():  # wind past an open door: a broad rush that leans about, buffeting low down. Two ears, half alike
    n = round(TURN['air'] * SR); ear = []
    for c in (0, 1):
        y = 0
        for k, (pts, hz, lo) in enumerate([(((30, 0), (70, 0), (160, -14), (400, -40)), 1.6, -8), (((60, -40), (180, -4), (420, 0), (900, -9), (2200, -30)), .7, -5), (((400, -40), (1000, -3), (1900, 0), (4200, -10), (9000, -28)), .5, -6)]):
            both = tint(n, 200 + k, pts); own = tint(n, 210 + k + 10 * c, pts); v = both * .6 + own * .8; y = y + v / rms(v) * (.62, .55, .20)[k] * sway(n, 230 + k, hz, lo, 0)
        ear.append(y)
    x = np.stack(ear, 1); loop('air', x / np.abs(x).max() * .7, 80)
def rain():  # the wash of it all round, and drops on the roof skin and the deck
    n = round(TURN['rain'] * SR); r = np.random.default_rng(300); ear = []; drops = [np.zeros(n), np.zeros(n)]
    wash = ((90, -34), (300, -20), (900, -8), (2500, -1), (5000, 0), (9000, -7), (15000, -22))
    for i in range(int(TURN['rain'] * 1500)):  # each drop: a dull tap on thin metal, most of them tiny
        a = r.pareto(2.6) * .22 + .05; a = min(a, .62); f = np.exp(r.uniform(np.log(380), np.log(3400))); m = ms(r.uniform(5, 16) * (900 / f) ** .3); t = np.arange(m) / SR; s = (np.sin(6.283 * f * t * (1 - .25 * t / t[-1]) + r.uniform(0, 6)) * .7 + r.normal(0, .8, m)) * np.exp(-t * 6 * SR / m) * np.minimum(1, t / .0004) * a / (1 + f / 2600); p = r.uniform(.15, .85); at = (r.integers(n) + np.arange(m)) % n; drops[0][at] += s * np.sqrt(1 - p); drops[1][at] += s * np.sqrt(p)
    for c in (0, 1):
        w = tint(n, 310, wash) * .5 + tint(n, 311 + c, wash) * .85; low = tint(n, 320 + c, ((50, -20), (120, 0), (260, -2), (600, -20), (1500, -50))); ear.append(w / rms(w) * .30 * sway(n, 330, .8, -4, 0) + drops[c] / rms(drops[c]) * .30 * sway(n, 331, .5, -2.5, 0) + low / rms(low) * .13 * sway(n, 332, .6, -4, 0))
    x = filt(np.concatenate([np.stack(ear, 1)] * 2), 'lowpass', 11000, 1)[n:]; loop('rain', hold(x / np.abs(x).max() * 1.5, .9), 96)
def rocket():  # a solid motor: a tearing roar, rough at 40 to 90 Hz
    n = round(TURN['rocket'] * SR); y = tint(n, 400, ((50, -14), (140, 0), (420, -2), (1100, -4), (2800, -8), (6000, -18), (12000, -36))); g = tint(n, 401, ((15, 0), (45, 0), (90, -6), (200, -40))); g = 1 + .55 * np.clip(g / g.std(), -1.6, 2.2); tear = tint(n, 402, ((500, -30), (1600, 0), (3600, -4), (8000, -30))); k = tint(n, 403, ((15, 0), (120, 0), (300, -30))); k = np.clip(k / k.std(), 0, 3) ** 2
    y = y / rms(y) * g + tear / rms(tear) * k * .16; loop('rocket', hold(y / np.abs(y).max() * 1.4, .9), 64)
def boat():  # a one-cylinder sampan motor, 15 beats a second, each beat a little early or late
    n = round(TURN['boat'] * SR); r = np.random.default_rng(500); y = np.zeros(n); K = round(TURN['boat'] * 15); m = ms(60); t = np.arange(m) / SR
    for i in range(K):
        s = filt(r.normal(0, 1, m), 'bandpass', [170, 1500], 1) * np.exp(-t / .013) + .5 * np.sin(6.283 * (118 * t - 260 * t * t)) * np.exp(-t / .016) + .35 * filt(r.normal(0, 1, m), 'bandpass', [900, 3200], 1) * np.exp(-t / .005); y[(int((i + r.uniform(-.06, .06)) * n / K) + np.arange(m)) % n] += s * np.minimum(1, t / .0015) * db(r.uniform(-3, 0) - (3 if i % 2 else 0))
    wash = tint(n, 501, ((100, -20), (400, 0), (1200, -4), (4000, -24))); y = y + wash / rms(wash) * rms(y) * .28; loop('boat', hold(y / np.abs(y).max() * 1.4, .9), 64)

# ---------- small ones ----------
def click(r, parts, dur=26, noise=.8, dec=(500, 1100)):
    t = np.arange(ms(dur)) / SR; y = sum(a * np.sin(6.283 * f * r.uniform(.98, 1.02) * t + r.uniform(0, 6)) * np.exp(-t * r.uniform(*dec)) for f, a in parts); nz = filt(r.normal(0, 1, len(t)), 'bandpass', [2300, 5600]); return (y / 2 + noise * nz / np.abs(nz).max() * np.exp(-t / .0022)) * np.minimum(1, t / .00025)
def tick():
    for i in range(3): r = np.random.default_rng(600 + i); x = click(r, ((2700, .8), (3500, .9), (4600, .5)), 40); put(f'tick_{i + 1}', ends(x / np.abs(x).max() * .6, .1, 14))
def kill():
    for i in range(2):
        r = np.random.default_rng(620 + i); x = np.zeros(ms(150)); a = click(r, ((2500, .8), (3300, .9), (4200, .4)), 45, .7, (260, 520)); b = click(r, ((3700, .9), (4900, .7), (5900, .3)), 70, .8, (210, 380)); x[:len(a)] += a * .8; k = ms(58); x[k:k + len(b)] += b; put(f'kill_{i + 1}', ends(x / np.abs(x).max() * .65, .1, 30))
def wood():  # bamboo and timber taking a round: a dry knock and a splinter
    for i, f in enumerate((640, 820, 990)):
        r = np.random.default_rng(640 + i); t = np.arange(ms(190)) / SR; y = sum(a * np.sin(6.283 * f * k * t) * np.exp(-t * d) for k, a, d in ((1, 1, 95), (1.9, .5, 150), (2.83, .35, 210))); s = np.zeros(len(t))
        for _ in range(7): j = ms(r.uniform(0, 70)); m = ms(9); s[j:j + m] += r.normal(0, 1, m) * np.exp(-np.arange(m) / 90) * r.uniform(.15, .8)
        y = y * .6 + filt(s, 'bandpass', [1200, 4600]) * .9 + filt(r.normal(0, 1, len(t)), 'bandpass', [500, 3000]) * np.exp(-t / .007) * .7; put(f'wood_{i + 1}', ends(y / np.abs(y).max() * .7, .3, 50))
def water():  # a round into the river: a slap, then spray falling back
    for i in range(3):
        r = np.random.default_rng(660 + i); t = np.arange(ms(330)) / SR; a = filt(r.normal(0, 1, len(t)), 'bandpass', [260, 1900], 1) * np.exp(-t / .016); b = filt(r.normal(0, 1, len(t)), 'bandpass', [1500, 6500], 1) * np.minimum(1, t / .012) * np.exp(-t / .07); f = r.uniform(420, 560); c = np.sin(6.283 * (f * t + 700 * t * t)) * np.exp(-t / .02) * np.clip((t - .012) / .01, 0, 1); y = a / np.abs(a).max() + b / np.abs(b).max() * .55 + c * .25; put(f'water_{i + 1}', ends(y / np.abs(y).max() * .7, .3, 90))
def dirt():
    for i in range(2): r = np.random.default_rng(680 + i); t = np.arange(ms(160)) / SR; a = filt(r.normal(0, 1, len(t)), 'bandpass', [120, 900], 1) * np.exp(-t / .020); b = filt(r.normal(0, 1, len(t)), 'bandpass', [900, 3600], 1) * np.exp(-t / .035); y = a / np.abs(a).max() + b / np.abs(b).max() * .3; put(f'dirt_{i + 1}', ends(y / np.abs(y).max() * .7, .3, 50))
def whiz():
    A = [src(f'whiz_{i}.wav') for i in (1, 2, 3)]; bend = lambda a, b: a + (b - a) / (1 + np.exp(-np.linspace(-7, 7, 60)))
    A += [speed(A[2], bend(1.3, .92)), speed(A[0], bend(1.42, 1.12)), speed(filt(A[1], 'highpass', 500, 1), bend(.98, .70))]
    for i, x in enumerate(A): put(f'whiz_{i + 1}', ends(x / np.abs(x).max() * [.75, .75, .75, .7, .7, .7][i], 6, 60))
def crack():  # near lightning: the air tearing, before the roll
    for i in range(2):
        r = np.random.default_rng(700 + i); n = ms(1300); t = np.arange(n) / SR; y = np.zeros(n); at = 0
        for k in range(16):
            at += r.exponential(.026) * (1 + k * .12); j = int(at * SR); m = ms(r.uniform(18, 60))
            if j + m < n: s = filt(r.normal(0, 1, m), 'bandpass', [r.uniform(350, 900), r.uniform(4200, 8500)], 1); y[j:j + m] += s / rms(s) * np.exp(-np.arange(m) / m * 4.5) * np.minimum(1, np.arange(m) / 20) * r.uniform(.35, 1) * np.exp(-at / .30)
        tail = filt(r.normal(0, 1, n), 'bandpass', [140, 1500], 1) * np.exp(-t / .33) * np.minimum(1, t / .02); y = y + tail / rms(tail) * .10; y = hold(y / np.abs(y).max() * 1.6, .9); put(f'crack_{i + 1}', ends(y, .5, 400), 80)
def jet():
    x = src('jet_1.mp3'); y = speed(x, .90); y = bell(y, 420, .8, 2); r = np.random.default_rng(720); e = env(y, 90); nz = signal.sosfilt(sos('bandpass', [180, 1400], 1), r.normal(0, 1, len(y))); y = y + nz / rms(nz) * e * .35; y = y[:ms(5000)]; put('jet_2', ends(hold(y / np.abs(y).max() * 1.05, .95), 5, 500), 112)
def napalm():
    x = src('napalm_1.mp3'); b = src('boom_3.mp3'); y = speed(x, .88)[:ms(5300)]; b = filt(speed(b, .72), 'lowpass', 1800, 1); m = min(len(b), len(y)); y = bell(y, 300, .7, 2) * .8; y[:m] += b[:m] * .45 * np.exp(-np.arange(m) / SR / 1.1); y = y * (1 + .22 * np.sin(np.arange(len(y)) / SR * 6.283 * .9 + 1)); put('napalm_2', ends(hold(y / np.abs(y).max() * 1.1, .95), 2, 700), 112)
def horn():  # the low rotor speed warning in the helmet: starts low, climbs, .85 s. Through the same narrow set as the voices
    n = ms(850); t = np.arange(n) / SR; f = 430 * (1120 / 430) ** (t / .85); p = 6.283 * np.cumsum(f) / SR; y = sum(np.sin(p * k) / k ** 1.5 for k in range(1, 7)); r = np.random.default_rng(740); y = np.tanh(y * .9) + filt(r.normal(0, 1, n), 'bandpass', [500, 3000]) * .05; y = filt(filt(y, 'highpass', 340, 2), 'lowpass', 2600, 2); put('horn_1', ends(y / np.abs(y).max() * .5, 25, 60))
def flare():  # the shell opening overhead, then the candle catching
    r = np.random.default_rng(760); a = filt(src('thump_2.wav'), 'lowpass', 900, 1); n = ms(1700); t = np.arange(n) / SR; y = np.zeros(n); y[:len(a)] = a / np.abs(a).max(); fz = filt(r.normal(0, 1, n), 'bandpass', [1400, 5200], 1); g = np.interp(np.arange(n), np.linspace(0, n, 60), r.uniform(.4, 1, 60)); y = y + fz / rms(fz) * .07 * g * np.clip((t - .10) / .08, 0, 1) * np.exp(-np.maximum(0, t - .2) / .5); put('flare_1', ends(y / np.abs(y).max() * .8, .5, 500), 64)
def sizzle():  # oil on the barrel, just before it is too hot to fire
    r = np.random.default_rng(780); n = ms(1300); t = np.arange(n) / SR; x = filt(r.normal(0, 1, n), 'bandpass', [3000, 8000], 1); y = x / rms(x) * .10
    for _ in range(46): j = int(r.uniform(0, .93) * n); m = ms(r.uniform(2, 7)); y[j:j + m] += (r.normal(0, 1, m) * np.exp(-np.arange(m) / m * 5) * r.uniform(.1, .7))[:n - j]
    y = filt(y, 'highpass', 2200, 1) * np.minimum(1, t / .18) * np.exp(-np.maximum(0, t - .5) / .4); put('sizzle_1', ends(y / np.abs(y).max() * .6, 2, 300), 64)
def press():  # menus: the small half of the gun's latch, with the bottom and the ring taken off
    for i, a in ((1, 45), (2, 60)): x = src(f'clack_{i}.wav'); e = env(x, 3); p = int(np.argmax(e[:ms(150)])); x = filt(filt(x[max(0, p - ms(6)):p + ms(a)], 'highpass', 500, 1), 'lowpass', 5200, 1); put(f'press_{i}', ends(x / np.abs(x).max() * .5, 1, 25))

ALL = dict(m60=m60, heavy=heavy, ak=ak, rotor=rotor, air=air, rain=rain, rocket=rocket, boat=boat, tick=tick, kill=kill, wood=wood, water=water, dirt=dirt, whiz=whiz, crack=crack, jet=jet, napalm=napalm, horn=horn, flare=flare, sizzle=sizzle, press=press)
for k in argv or ALL: ALL[k]()
