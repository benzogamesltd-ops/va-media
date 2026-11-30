#!/usr/bin/env python3
"""Producer-grade music for reels (numpy only): fresh, modern styles with a real mix chain.

  python3 tools/producer.py OUT.wav --style afro_house --dur 24 --seed 123 [--bpm 122] [--drop 4.0] [--outro 21]
  python3 tools/producer.py --list

Styles:
  afro_house     — 120-124 bpm, shuffled shakers, congas/rim percussion, deep sub + log-drum bass, warm minor 9th pads,
                   marimba-like plucks, filtered intro that opens at --drop
  melodic_house  — 122-126 bpm, rolling offbeat bass, supersaw chords with sidechain pump, arpeggiated pluck lead,
                   riser into the drop, airy reverb
  liquid_dnb     — 172-176 bpm, two-step breakbeat, reese sub, lush pads, piano-like stabs
  deep_house     — 120-122 bpm, swung hats, offbeat open hat, rolling sub, Rhodes chord stabs, low pads;
                   --festive adds sleigh bells and a music-box (celesta) melody for the holiday season
  amapiano       — 112-114 bpm, signature log-drum slides, shaker 16ths, jazzy Rhodes-like chords
Mix chain: per-voice EQ, sidechain ducking from the kick, stereo chorus on pads, FFT convolution reverb,
bus glue compression, soft clip, -1 dBFS peak, seamless fade-in/out for looping reels.
Prints one line: style=… key=… bpm=… seed=…
"""
import argparse, wave, numpy as np

SR = 44100
STYLES = {"deep_house": (120, 122), "afro_house": (120, 124), "melodic_house": (122, 126), "liquid_dnb": (172, 176), "amapiano": (112, 114)}
NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def env(n, a=0.005, d=0.1, s=0.0, r=0.05, hold=None):
    t = np.arange(n) / SR
    a = max(a, 1e-4)
    e = np.where(t < a, t / a, s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    if hold is not None:
        rel = t > hold
        e[rel] *= np.exp(-(t[rel] - hold) / max(r, 1e-4))
    return e

def onepole_lp(x, fc):
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.empty_like(x); z = 0.0
    for i in range(len(x)):  # short buffers only
        z = (1 - a) * x[i] + a * z; y[i] = z
    return y

def fft_filter(x, lo=None, hi=None):
    X = np.fft.rfft(x, axis=0); f = np.fft.rfftfreq(len(x), 1 / SR)
    g = np.ones_like(f)
    if lo: g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 4)
    if hi: g *= 1 / np.sqrt(1 + (f / hi) ** 4)
    if x.ndim == 2: g = g[:, None]
    return np.fft.irfft(X * g, n=len(x), axis=0)

def saw(ph): return 2 * (ph % 1.0) - 1
def tri(ph): return 2 * np.abs(2 * (ph % 1.0) - 1) - 1

def place(buf, sig, t, pan=0.0, gain=1.0):
    i = int(t * SR)
    if i >= len(buf): return
    sig = sig[: len(buf) - i]
    l = np.cos((pan + 1) * np.pi / 4); r = np.sin((pan + 1) * np.pi / 4)
    if sig.ndim == 1:
        buf[i:i + len(sig), 0] += sig * gain * l * 1.414
        buf[i:i + len(sig), 1] += sig * gain * r * 1.414
    else:
        buf[i:i + len(sig)] += sig * gain

# ---------- instruments ----------
def kick(rng, punch=1.0):
    n = int(0.45 * SR); t = np.arange(n) / SR
    f = 46 + 110 * np.exp(-t * 38) * punch
    ph = np.cumsum(f) / SR
    body = np.sin(2 * np.pi * ph) * env(n, 0.001, 0.32)
    click = rng.standard_normal(n) * env(n, 0.0005, 0.004) * 0.35
    return np.tanh(1.6 * (body + click))

def clap(rng):
    n = int(0.3 * SR); x = rng.standard_normal(n)
    e = np.zeros(n)
    for k, off in enumerate([0, 0.011, 0.022]):
        i = int(off * SR); e[i:] += env(n - i, 0.0005, 0.012 if k < 2 else 0.11) * (0.8 if k < 2 else 1)
    return fft_filter(x * e, lo=900, hi=9000) * 0.9

def hat(rng, open_=False):
    n = int((0.22 if open_ else 0.05) * SR)
    x = fft_filter(rng.standard_normal(n), lo=7000)
    return x * env(n, 0.0005, 0.07 if open_ else 0.012)

def shaker(rng, accent=1.0):
    n = int(0.08 * SR)
    x = fft_filter(rng.standard_normal(n), lo=5000, hi=14000)
    return x * env(n, 0.006, 0.02) * 0.5 * accent

def conga(rng, m):
    n = int(0.25 * SR); t = np.arange(n) / SR
    f = hz(m) * (1 + 0.6 * np.exp(-t * 60))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, 0.09)
    s += fft_filter(rng.standard_normal(n), lo=1500, hi=5000) * env(n, 0.0005, 0.006) * 0.3
    return s * 0.6

def rim(rng):
    n = int(0.06 * SR); t = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 1700 * t) + 0.5 * np.sin(2 * np.pi * 820 * t)) * env(n, 0.0003, 0.012)
    return s * 0.5

def sub(m, dur, slide_from=None):
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.full(n, hz(m))
    if slide_from is not None:
        f = hz(m) + (hz(slide_from) - hz(m)) * np.exp(-t * 18)
    ph = np.cumsum(f) / SR
    s = np.sin(2 * np.pi * ph) + 0.18 * np.sin(4 * np.pi * ph)
    return np.tanh(1.3 * s) * env(n, 0.004, 9, 1.0, 0.03, hold=dur - 0.03)

def log_drum(m, dur):  # amapiano / afro "log drum": pitched, woody, sliding
    n = int(dur * SR); t = np.arange(n) / SR
    f = hz(m) * (1 + 0.5 * np.exp(-t * 25))
    ph = np.cumsum(f) / SR
    s = np.sin(2 * np.pi * ph) + 0.35 * np.sin(2 * np.pi * 2.01 * ph) * np.exp(-t * 14) + 0.2 * tri(ph * 3) * np.exp(-t * 30)
    return np.tanh(1.8 * s) * env(n, 0.002, 0.35)

def pluck(m, dur, bright=1.0):  # marimba / pluck: FM-ish
    n = int(dur * SR); t = np.arange(n) / SR
    mod = np.sin(2 * np.pi * hz(m) * 3.5 * t) * 2.2 * np.exp(-t * 18) * bright
    s = np.sin(2 * np.pi * hz(m) * t + mod) * env(n, 0.002, 0.28)
    return s * 0.55

def keys(m, dur):  # Rhodes-like electric piano
    n = int(dur * SR); t = np.arange(n) / SR
    mod = np.sin(2 * np.pi * hz(m) * t) * 1.3 * np.exp(-t * 3)
    s = np.sin(2 * np.pi * hz(m) * t + mod) * env(n, 0.004, 0.9, 0.25, 0.2, hold=dur - 0.1)
    trem = 1 + 0.12 * np.sin(2 * np.pi * 4.5 * t)
    return s * trem * 0.35

def supersaw(m, dur, rng, voices=7, detune=0.18, cutoff=3200):
    n = int(dur * SR); t = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)
    for v in range(voices):
        d = (v - (voices - 1) / 2) / ((voices - 1) / 2) * detune
        f = hz(m) * 2 ** (d / 12)
        ph = f * t + rng.random()
        w = saw(ph)
        p = (v / (voices - 1)) * 2 - 1
        L += w * (1 - p) / 2; R += w * (1 + p) / 2
    st = np.stack([L, R], 1) / voices
    st = fft_filter(st, lo=120, hi=cutoff)
    return st * env(n, 0.03, 9, 1.0, 0.15, hold=dur - 0.15)[:, None] * 0.6

def pad(ms, dur, rng, cutoff=1800):
    n = int(dur * SR)
    out = np.zeros((n, 2))
    for m in ms:
        out += supersaw(m, dur, rng, voices=5, detune=0.12, cutoff=cutoff)
    e = env(n, 0.35, 9, 1.0, 0.4, hold=dur - 0.4)
    return out * e[:, None] * 0.45 / max(1, len(ms) ** 0.5)

def reese(m, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    s = saw(hz(m) * t) + saw(hz(m) * 1.007 * t)
    s = fft_filter(s, hi=420) + 0.6 * np.sin(2 * np.pi * hz(m) * t)
    return np.tanh(1.4 * s) * env(n, 0.01, 9, 1, 0.05, hold=dur - 0.05) * 0.5

def jingle(rng, accent=1.0):  # sleigh bells: metallic partials + noise
    n = int(0.12 * SR); t = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * t + rng.random() * 6) for f in (5200, 6870, 8120, 9650)) / 4
    s = s * env(n, 0.001, 0.035) + fft_filter(rng.standard_normal(n), lo=6000) * env(n, 0.001, 0.02) * 0.6
    return s * 0.35 * accent

def celesta(m, dur):  # bright music-box bell
    n = int(dur * SR); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * hz(m) * t) + 0.35 * np.sin(2 * np.pi * hz(m) * 4.0 * t) * np.exp(-t * 9) + 0.2 * np.sin(2 * np.pi * hz(m) * 2.76 * t) * np.exp(-t * 6)
    return s * env(n, 0.002, 0.7) * 0.4

def riser(rng, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    x = rng.standard_normal(n)
    out = np.zeros(n); seg = 2048
    for i in range(0, n, seg):
        fc = 400 + 9000 * (i / n) ** 2
        out[i:i + seg] = fft_filter(x[i:i + seg], lo=fc * 0.5, hi=fc * 1.5)
    return out * (t / dur) ** 2 * 0.5

# ---------- mix ----------
def reverb(x, rng, size=1.6, mix=0.22):
    n = int(size * SR); t = np.arange(n) / SR
    ir = rng.standard_normal((n, 2)) * np.exp(-t * 6 / size)[:, None]
    ir = fft_filter(ir, lo=250, hi=7000); ir /= np.sqrt((ir ** 2).sum(0))
    L = len(x) + n
    Y = np.fft.irfft(np.fft.rfft(x, L, axis=0) * np.fft.rfft(ir, L, axis=0), L, axis=0)[: len(x)]
    return x * (1 - mix) + Y * mix * 1.4

def chorus(x, depth=0.003, rate=0.6):
    n = len(x); t = np.arange(n) / SR
    out = x.copy()
    for ch, ph in ((0, 0), (1, np.pi / 2)):
        d = (0.012 + depth * np.sin(2 * np.pi * rate * t + ph)) * SR
        idx = np.clip(np.arange(n) - d, 0, n - 1)
        out[:, ch] = 0.7 * x[:, ch] + 0.3 * np.interp(idx, np.arange(n), x[:, ch])
    return out

def duck_curve(n, kicks, depth=0.75, rel=0.18):
    g = np.ones(n)
    for k in kicks:
        i = int(k * SR)
        if i >= n: continue
        m = min(n - i, int(rel * 3 * SR)); t = np.arange(m) / SR
        g[i:i + m] = np.minimum(g[i:i + m], 1 - depth * np.exp(-t / rel * 1.6) * (t < rel * 3))
    return g

def glue(x, thr=0.5, ratio=3.0):
    lvl = np.abs(x).max(1)
    a = np.exp(-1 / (0.005 * SR)); r = np.exp(-1 / (0.12 * SR))
    e = np.zeros_like(lvl); z = 0.0
    step = 64
    for i in range(0, len(lvl), step):
        v = lvl[i:i + step].max()
        z = a * z + (1 - a) * v if v > z else r ** step * z + (1 - r ** step) * v
        e[i:i + step] = z
    g = np.where(e > thr, (thr + (e - thr) / ratio) / np.maximum(e, 1e-9), 1.0)
    return x * g[:, None]

# ---------- arrangement ----------
def render(style, dur, seed, bpm=None, drop=None, outro=None, festive=False):
    rng = np.random.default_rng(seed)
    lo, hi = STYLES[style]
    bpm = bpm or int(rng.integers(lo, hi + 1))
    beat = 60 / bpm; bar = 4 * beat; s16 = beat / 4
    root = int(rng.integers(0, 12)); key_m = 36 + root  # bass octave
    minor = [0, 2, 3, 5, 7, 8, 10]
    progs = [[0, 5, 3, 6], [0, 3, 5, 4], [0, 6, 5, 3], [5, 3, 0, 6], [0, 4, 5, 3]]
    prog = progs[int(rng.integers(len(progs)))]
    drop = drop if drop is not None else min(4.0, dur * 0.2)
    outro = outro if outro is not None else dur - 2.0
    n = int((dur + 2) * SR)
    drums = np.zeros((n, 2)); bass = np.zeros((n, 2)); music = np.zeros((n, 2)); fx = np.zeros((n, 2))
    kicks = []
    nbars = int(np.ceil(dur / bar)) + 1

    def chord(deg, octave=60):
        tones = []
        for k in (0, 2, 4, 6, 8):  # 1 3 5 7 9
            d = deg + k
            tones.append(octave + root + minor[d % 7] + 12 * (d // 7))
        return tones

    k_s = kick(rng); cl = clap(rng)
    for b in range(nbars):
        t0 = b * bar
        if t0 > dur + 1: break
        deg = prog[b % 4]
        full = t0 >= drop - 1e-6 and t0 < outro
        ch = chord(deg)
        if style == "deep_house":
            for q in range(4):
                if full or q % 2 == 0:
                    place(drums, k_s, t0 + q * beat, 0, 0.95); kicks.append(t0 + q * beat)
            for q in (1, 3): place(drums, cl, t0 + q * beat, 0.05, 0.45 if full else 0.25)
            for i in range(16):
                ti = t0 + i * s16 + (0.018 if i % 2 else 0)
                if i % 4 == 2: place(drums, hat(rng, True), ti, 0.3, 0.2)
                elif full: place(drums, hat(rng), ti, -0.3, 0.06 + 0.03 * (i % 4 == 0))
                if festive and (full or i % 2 == 0): place(drums, jingle(rng, 1.2 if i % 4 == 0 else 0.7), ti, 0.45 * (1 if i % 2 else -1), 0.9)
        elif style in ("afro_house", "melodic_house", "amapiano"):
            for q in range(4):
                tq = t0 + q * beat
                if full or (style == "amapiano" and q % 2 == 0):
                    place(drums, k_s, tq, 0, 0.95); kicks.append(tq)
            for q in (1, 3):
                place(drums, cl, t0 + q * beat, 0.05, 0.55 if full else 0.3)
            swing = 0.022 if style != "melodic_house" else 0.0
            for i in range(16):
                ti = t0 + i * s16 + (swing if i % 2 else 0)
                if style == "melodic_house":
                    if i % 4 == 2: place(drums, hat(rng, True), ti, 0.3, 0.18)
                    elif full: place(drums, hat(rng), ti, -0.35, 0.07)
                else:
                    place(drums, shaker(rng, 1.3 if i % 4 == 2 else 0.8), ti, 0.6 * (1 if i % 2 else -1), 0.28)
            if style == "afro_house":
                pat = [0, 3, 6, 10, 11, 14]
                for j, i in enumerate(pat):
                    place(drums, 0.8 * conga(rng, 62 + (5 if j % 3 == 0 else 0) + (7 if j == 4 else 0)), t0 + i * s16 + swing, -0.4 + 0.15 * j, 0.55)
                for i in (5, 13): place(drums, rim(rng), t0 + i * s16, 0.45, 0.6)
        else:  # liquid dnb two-step
            for tq in (0, 2.5 * beat):
                place(drums, k_s, t0 + tq, 0, 0.9); kicks.append(t0 + tq)
            for tq in (beat, 3 * beat): place(drums, cl, t0 + tq, 0, 0.7)
            for i in range(8): place(drums, hat(rng), t0 + i * 2 * s16, 0.2, 0.18 if full else 0.1)

        bm = key_m + minor[deg % 7]
        if style == "deep_house":
            for tt, ln, oc in ((0.5, 0.4, 0), (1.5, 0.3, 0), (1.75, 0.2, 12), (2.5, 0.4, 0), (3.5, 0.3, 0), (3.75, 0.2, 7)):
                place(bass, sub(bm + oc, ln * beat), t0 + tt * beat, 0, 0.85)
        elif style == "melodic_house":
            for q in range(4):
                place(bass, sub(bm, beat * 0.45), t0 + q * beat + beat / 2, 0, 0.8)
        elif style == "afro_house":
            for tt, ln in ((0, 0.6), (0.75, 0.25), (1.5, 0.45), (2.5, 0.4), (3.25, 0.5)):
                ld = log_drum(bm + 12 if tt in (0.75, 3.25) else bm, ln * beat * 1.2) * 0.7
                sb = sub(bm, ln * beat) * 0.5; ld[:len(sb)] += sb
                place(bass, ld, t0 + tt * beat, 0, 0.75)
        elif style == "amapiano":
            for tt, ln, sl in ((0, 0.75, None), (1.5, 0.5, bm + 7), (2.75, 0.4, None), (3.5, 0.5, bm - 2)):
                place(bass, log_drum(bm, ln * beat * 1.6), t0 + tt * beat, 0, 0.85)
        else:
            place(bass, reese(bm, bar), t0, 0, 0.6)

        # harmony
        if style == "deep_house":
            place(music, pad(ch[:4], bar, rng, cutoff=900 if not full else 1500), t0, 0, 0.55)
            for tt in (0.75, 1.5, 2.75, 3.5):  # filtered chord stabs
                for m in ch[:4]:
                    place(music, keys(m, beat * 0.55), t0 + tt * beat, 0.15, 0.55)
            if festive:
                mel = [ch[2] + 24, ch[1] + 24, ch[0] + 24, ch[4] + 12, ch[2] + 24, ch[3] + 24]
                for j, tt in enumerate((0, 0.75, 1.5, 2, 3, 3.5)):
                    if full or j < 3:
                        place(music, celesta(mel[(j + b) % 6], beat * 1.5), t0 + tt * beat, 0.3 if j % 2 else -0.3, 0.55)
        elif style == "melodic_house":
            for q in range(4):
                place(music, supersaw(ch[0], beat * 0.9, rng, cutoff=2200 if not full else 4500)
                      + supersaw(ch[1], beat * 0.9, rng, cutoff=2200 if not full else 4500)
                      + supersaw(ch[2], beat * 0.9, rng, cutoff=2200 if not full else 4500), t0 + q * beat, 0, 0.5)
            arp = [ch[0] + 12, ch[2] + 12, ch[3] + 12, ch[4] + 12, ch[2] + 24, ch[3] + 12]
            for i in range(16):
                if full or i % 2 == 0:
                    place(music, pluck(arp[(i * 3 + b) % len(arp)], s16 * 2.5, 1.2), t0 + i * s16, 0.45 * (1 if i % 2 else -1), 0.4)
        elif style in ("afro_house", "amapiano"):
            place(music, pad(ch[:4], bar, rng, cutoff=1400 if not full else 2600), t0, 0, 1.0)
            if style == "amapiano":
                for tt in (0, 1.5, 2.5):
                    for m in ch[:4]: place(music, keys(m, beat * 0.9), t0 + tt * beat, 0.1, 0.5)
            mel_pat = [(0, 2), (0.75, 4), (1.5, 3), (2.25, 1), (3, 2), (3.5, 4)]
            if full:
                for tt, k in mel_pat:
                    place(music, pluck(ch[k % 5] + 12, beat * 0.8), t0 + tt * beat + 0.02, 0.3 if k % 2 else -0.3, 0.6)
        else:
            place(music, pad(ch[:4], bar, rng, cutoff=2400), t0, 0, 0.7)
            for tt in (0, 1.5, 2.75):
                for m in ch[1:4]: place(music, keys(m + 12, beat * 0.8), t0 + tt * beat, -0.1, 0.45)

    if drop > 2:
        place(fx, riser(rng, min(drop, 4.0)), drop - min(drop, 4.0), 0, 0.5)
        n_imp = int(0.8 * SR); imp = rng.standard_normal(n_imp) * env(n_imp, 0.001, 0.25)
        place(fx, fft_filter(imp, hi=3000), drop, 0, 0.35)

    # pre-drop filter on music + bass
    def sweep(x):
        out = x.copy(); i_drop = int(drop * SR)
        if i_drop > 0:
            out[:i_drop] = fft_filter(x[:i_drop], hi=900)
        return out
    bass = sweep(bass); music = sweep(music)

    g = duck_curve(n, kicks, depth=0.72 if style != "liquid_dnb" else 0.45)
    bass *= g[:, None]; music *= (0.35 + 0.65 * g)[:, None]
    music = chorus(music)
    wet = reverb(music + fx * 0.5 + drums * 0.15, rng, size=1.8, mix=0.25)
    mix = drums * 0.85 + fft_filter(bass, hi=2500) * 0.8 + wet * 1.6 + fx * 0.6
    mix = fft_filter(mix, lo=28, hi=12500)
    mid = mix.mean(1, keepdims=True); side = mix - mid
    mix = mid + side * 1.6
    mix = glue(mix, thr=0.55, ratio=2.5)
    mix = np.tanh(mix * 1.15) / np.tanh(1.15)
    mix = mix[: int(dur * SR)]
    fade_in = int(0.03 * SR); fade_out = int(0.6 * SR)
    mix[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]
    mix[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None] ** 1.5
    mix *= 0.891 / max(1e-9, np.abs(mix).max())
    key = NOTES[root] + " minor"
    return mix, bpm, key

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out", nargs="?"); ap.add_argument("--style", default="afro_house")
    ap.add_argument("--dur", type=float, default=24); ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--bpm", type=int); ap.add_argument("--drop", type=float); ap.add_argument("--outro", type=float)
    ap.add_argument("--list", action="store_true"); ap.add_argument("--festive", action="store_true")
    a = ap.parse_args()
    if a.list: print(" ".join(STYLES)); return
    mix, bpm, key = render(a.style, a.dur, a.seed, a.bpm, a.drop, a.outro, a.festive)
    pcm = (mix * 32767).astype("<i2")
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    print(f"style={a.style}{' festive' if a.festive else ''} engine=producer key={key} bpm={bpm} seed={a.seed}")

if __name__ == "__main__":
    main()
