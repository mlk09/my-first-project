"""Aurora audio pack: a chill future-bass / lo-fi music bed and a fresh, softer SFX palette.

All functions return mono float numpy arrays at SR = 48 kHz.
music(total, drop)        -> pads + sub bass + pluck arpeggio + soft drums, filter-swept intro, drop at `drop`
key(seed)                 -> soft glassy typing tick
whoosh(dur, seed)         -> airy filtered-noise sweep with a reverb tail
impact()                  -> cinematic sub hit + noise burst
chime(f0)                 -> FM bell
sparkle(seed)             -> cluster of tiny high bells
bubble(f0)                -> bubbly pop (pitch rises)
riser(dur)                -> noise + tone riser
success()                 -> rising three-note bell arpeggio
place(buf, snd, t, gain)  -> mix a sound into a buffer at time t
"""
import math

import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

SR = 48000


def _t(dur):
    return np.arange(int(dur * SR)) / SR


def _noise(n, seed):
    return np.random.default_rng(seed).uniform(-1, 1, n)


def _bp(x, lo, hi, order=2):
    return sosfilt(butter(order, [lo, hi], "bandpass", fs=SR, output="sos"), x)


def _lp(x, f, order=2):
    return sosfilt(butter(order, f, "lowpass", fs=SR, output="sos"), x)


def _hp(x, f, order=2):
    return sosfilt(butter(order, f, "highpass", fs=SR, output="sos"), x)


_IR_CACHE = {}


def reverb(x, size=1.6, mix=0.3, seed=5):
    key = (size, seed)
    if key not in _IR_CACHE:
        tt = _t(size)
        ir = _noise(len(tt), seed) * np.exp(-tt * 6.0 / size)
        ir = _lp(ir, 7000)
        _IR_CACHE[key] = ir / np.sqrt(np.sum(ir ** 2))
    wet = fftconvolve(x, _IR_CACHE[key])[: len(x)]
    return x * (1 - mix) + wet * mix * 1.4


def place(buf, snd, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf) or i + len(snd) <= 0:
        return
    s = snd[max(0, -i):]
    i = max(i, 0)
    n = min(len(s), len(buf) - i)
    buf[i:i + n] += s[:n] * gain


# ------------------------------------------------------------------ SFX
def key(seed=0):
    rng = np.random.default_rng(seed)
    tt = _t(0.045)
    f = rng.uniform(2600, 3600)
    s = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 140) * 0.5
    s += _bp(_noise(len(tt), seed), 3000, 9000) * np.exp(-tt * 220) * 0.6
    return s


def type_run(buf, t0, n, cps, seed=0, gain=0.35):
    rng = np.random.default_rng(seed)
    for k in range(n):
        place(buf, key(seed * 100 + k), t0 + k / cps + rng.uniform(-0.006, 0.006), gain * rng.uniform(0.7, 1.0))


def whoosh(dur=0.45, seed=1):
    tt = _t(dur + 0.6)
    n = len(tt)
    x = _noise(n, seed)
    env = np.clip(tt / dur, 0, 1) ** 2 * np.exp(-np.clip(tt - dur * 0.8, 0, None) * 18)
    out = np.zeros(n)
    for k, (lo, hi) in enumerate(((300, 900), (900, 2500), (2500, 6000))):
        band = _bp(x, lo, hi)
        sweep = 0.4 + 0.6 * np.clip(tt / dur, 0, 1) ** (1 + k)
        out += band * sweep
    return reverb(out * env * 0.8, 1.0, 0.35, seed + 3)


def impact():
    tt = _t(1.4)
    f = 55 + 70 * np.exp(-tt * 18)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3.2)
    burst = _lp(_noise(len(tt), 77), 2500) * np.exp(-tt * 14) * 0.6
    return reverb(sub * 0.9 + burst, 2.0, 0.3, 11)


def chime(f0=1318.5, dur=1.2):
    tt = _t(dur)
    mod = np.sin(2 * np.pi * f0 * 1.41 * tt) * 2.2 * np.exp(-tt * 5)
    s = np.sin(2 * np.pi * f0 * tt + mod) * np.exp(-tt * 4.5)
    s += 0.35 * np.sin(2 * np.pi * f0 * 2 * tt) * np.exp(-tt * 7)
    return reverb(s * 0.45, 1.4, 0.35, 21)


def sparkle(seed=3, dur=0.9):
    rng = np.random.default_rng(seed)
    out = np.zeros(int((dur + 1.0) * SR))
    for k in range(9):
        f = rng.choice([2093, 2349, 2637, 3136, 3520, 4186])
        tt = _t(0.35)
        s = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 16) * 0.25
        place(out, s, rng.uniform(0, dur * 0.7), rng.uniform(0.5, 1))
    return reverb(out, 1.2, 0.4, 31)


def bubble(f0=500):
    tt = _t(0.14)
    f = f0 * (1 + 1.6 * tt / 0.14)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.14) ** 0.6
    return s * 0.6


def riser(dur=0.8):
    tt = _t(dur)
    q = tt / dur
    nz = _hp(_noise(len(tt), 41), 1500) * q ** 2 * 0.5
    f = 300 + 1500 * q ** 2
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * q ** 2 * 0.25
    return reverb(nz + tone, 1.0, 0.3, 43)


def success():
    out = np.zeros(int(1.8 * SR))
    for k, f in enumerate((1046.5, 1318.5, 1568.0)):
        place(out, chime(f, 1.0), k * 0.07, 0.8)
    return out


# ------------------------------------------------------------------ music
BPM = 92
BEAT = 60 / BPM
# Fmaj7 - G6 - Em7 - Am9 (lush, "night drive")
CHORDS = [(53, [65, 69, 72, 76]), (55, [67, 71, 74, 76]), (52, [64, 67, 71, 74]), (57, [64, 67, 71, 72])]


def _mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _supersaw(f, tt):
    s = np.zeros_like(tt)
    for d in (-0.12, -0.05, 0.0, 0.06, 0.11):
        ff = f * 2 ** (d / 12)
        ph = (tt * ff + np.random.default_rng(int(ff)).random()) % 1.0
        s += 2 * ph - 1
    return s / 5


def music(total, drop=None):
    n = int(total * SR)
    pad = np.zeros(n)
    bass = np.zeros(n)
    arp = np.zeros(n)
    drums = np.zeros(n)
    bar = BEAT * 4
    tt_all = np.arange(n) / SR
    # pads + bass, one chord per bar
    for b in range(int(total / bar) + 2):
        root, notes = CHORDS[b % 4]
        t0 = b * bar
        seg = _t(bar + 0.5)
        env = np.clip(seg / 0.25, 0, 1) * np.exp(-np.clip(seg - bar, 0, None) * 8)
        chord = sum(_supersaw(_mtof(m), seg) for m in notes) / len(notes)
        place(pad, chord * env, t0)
        sub = np.sin(2 * np.pi * _mtof(root - 12) * seg) * env
        place(bass, sub, t0)
        # pluck arpeggio in 16ths
        pat = notes + notes[::-1][1:3]
        for k in range(16):
            m = pat[k % len(pat)] + 12
            tt = _t(0.3)
            pl = (np.sin(2 * np.pi * _mtof(m) * tt) + 0.3 * np.sin(2 * np.pi * _mtof(m) * 2 * tt)) * np.exp(-tt * 14)
            place(arp, pl, t0 + k * BEAT / 4, 0.8 if k % 4 == 0 else 0.5)
    pad = _lp(pad, 2200)
    # drums: soft kick 1 & 3, clap 2 & 4, shaker 8ths
    kt = _t(0.35)
    kick = np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-kt * 30)) / SR) * np.exp(-kt * 9)
    clap = _bp(_noise(int(0.25 * SR), 12), 900, 5000) * np.exp(-_t(0.25) * 22)
    shk = _hp(_noise(int(0.06 * SR), 13), 6000) * np.exp(-_t(0.06) * 70)
    beats = int(total / BEAT) + 1
    duck = np.ones(n)
    for k in range(beats):
        t0 = k * BEAT
        if k % 2 == 0:
            place(drums, kick, t0, 0.9)
            i = int(t0 * SR)
            m = min(n - i, int(0.3 * SR))
            if m > 0:
                duck[i:i + m] = np.minimum(duck[i:i + m], 0.45 + 0.55 * (np.arange(m) / (0.3 * SR)) ** 0.7)
        else:
            place(drums, clap, t0, 0.35)
        place(drums, shk, t0, 0.18)
        place(drums, shk, t0 + BEAT / 2, 0.12)
    # arrangement: filtered intro, fuller after the drop
    d = drop if drop is not None else 3.0
    build = np.clip(tt_all / 1.2, 0, 1)
    full = 0.55 + 0.45 * np.clip((tt_all - d) / 0.3, 0, 1)
    pad = reverb(pad, 2.5, 0.45, 51)
    arp = reverb(_hp(arp, 400), 1.8, 0.4, 52)
    mix = (pad * 0.55 * duck + bass * 0.5 * duck + arp * 0.22 * build * full
           + drums * 0.55 * np.clip((tt_all - 0.4) / 0.6, 0, 1) * full)
    fade = np.clip((total - tt_all) / 1.2, 0, 1)
    mix *= fade
    return mix / (np.max(np.abs(mix)) + 1e-9) * 0.9
