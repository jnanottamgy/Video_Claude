"""The soundtrack: the family's own singing (the clip's audio), a music-box waltz of the Happy Birthday melody
under the second half, and the sound design for every animation.

  python3 tools/mix_bday.py [-v]   ->  renders/audio/mix.wav  (-14 LUFS integrated, -1 dBTP)

- 0-17.6 s: the clip's audio as recorded (the singing, then the chatter), lightly cleaned (high-pass, de-rumble).
- 17.6-20.1 s: the selfie's own audio (the "Woo!").
- From 16.63 s: the melody (public domain) on a synthesised music box, in B-flat like the family sang it, with an
  oom-pah-pah of soft plucks and a bass, a little shaker, a room; it lands its last note on the end card and
  finishes with a glissando and a ringing chord.
- Pops on every word and sticker, chimes and sparkles on the crown and the hearts, party poppers on the confetti,
  shutters and flashes on the selfie and the polaroids, whooshes on the moves.
"""
import os
import subprocess
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import butter, fftconvolve, sosfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "/home/user/Video_Claude/videos/mountain-edit/tools")
sys.path.insert(0, "/home/user/Video_Claude/library/tools")
from mix import limit, rms_db  # noqa: E402

SR = 48000
DUR = 29.60
N = int(DUR * SR)
CLIP = os.path.join(HERE, "renders/audio/clip.wav")
MEDIA_SFX = "/home/user/Video_Claude/.agents/skills/media-use/audio/assets/sfx"


def load_mp3(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def sfx(name):
    """An effect from the media-use bundle (pop, sparkle, chime, ...) or the project's SFX library."""
    p = os.path.join(MEDIA_SFX, name + ".mp3")
    if os.path.exists(p):
        return load_mp3(p)
    import sfx as lib
    x, _ = lib.load(name, SR)
    return x


def place(bus, x, t, gain_db, align="peak"):
    """Add x into bus so that its loudest moment (or its start) lands on t."""
    if align == "peak":
        env = np.abs(x).max(1)
        k = int(np.argmax(np.convolve(env, np.ones(240) / 240, "same")))
    else:
        k = 0
    i = int(t * SR) - k
    a, b = max(0, i), min(len(bus), i + len(x))
    if b > a:
        bus[a:b] += x[a - i:b - i] * 10 ** (gain_db / 20) / (np.abs(x).max() + 1e-9)


# ----------------------------------------------------------------------------------------- the music box

Q = 60 / 140.0                                     # 140 BPM, 3/4
SEMI = -2                                          # C major written, B-flat sounded


def hz(midi):
    return 440.0 * 2 ** ((midi + SEMI - 69) / 12)


# the melody in C (MIDI), as (beat, length in beats, note); beat 0 = the first "Hap-"
C5, D5, E5, F5, G5, A5, B5, C6, D6, E6, F6, G6 = 72, 74, 76, 77, 79, 81, 83, 84, 86, 88, 89, 91
MEL = [(0, .75, G5), (.75, .25, G5), (1, 1, A5), (2, 1, G5), (3, 1, C6), (4, 2, B5),
       (6, .75, G5), (6.75, .25, G5), (7, 1, A5), (8, 1, G5), (9, 1, D6), (10, 2, C6),
       (12, .75, G5), (12.75, .25, G5), (13, 1, G6), (14, 1, E6), (15, 1, C6), (16, 1, B5), (17, 1, A5),
       (18, .75, F6), (18.75, .25, F6), (19, 1, E6), (20, 1, C6), (21, 1, D6), (22, 3, C6)]
# chords per bar: (first beat, root MIDI, triad intervals)
MAJ, DOM7 = (0, 4, 7), (0, 4, 7, 10)
BARS = [(-5, 48, MAJ), (-2, 48, MAJ), (1, 48, MAJ), (4, 43, DOM7), (7, 43, DOM7), (10, 48, MAJ), (13, 48, DOM7), (16, 41, MAJ),
        (19, 48, MAJ), (22, 48, MAJ)]


def tone(f, dur, partials, decays, attack=0.003, sr=SR):
    t = np.arange(int(dur * sr)) / sr
    y = np.zeros_like(t)
    for (k, a), d in zip(partials, decays):
        y += a * np.sin(2 * np.pi * f * k * t + k) * np.exp(-t / d)
    y *= np.clip(t / attack, 0, 1)
    return y


def bell(f, dur=2.2):
    return tone(f, dur, [(1, 1.0), (2.0, 0.38), (3.0, 0.14), (4.07, 0.10), (6.2, 0.04)], [1.4, 0.7, 0.35, 0.12, 0.06])


def pluck(f, dur=0.9):
    return tone(f, dur, [(1, 1.0), (2, 0.25), (3, 0.08)], [0.45, 0.2, 0.1], 0.006)


def bassnote(f, dur=1.0):
    return tone(f, dur, [(1, 1.0), (2, 0.22)], [0.55, 0.25], 0.008)


def music_box(start):
    """The waltz from `start` (s): a two-bar intro vamp, the melody, a glissando and a final chord."""
    n = int(13.5 * SR)
    mel, acc, bass, shk = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)

    def add(bus, y, beat):
        i = int((beat + 5) * Q * SR)               # beat -5 = the start of the two-bar intro
        j = min(n, i + len(y))
        if 0 <= i < n:
            bus[i:j] += y[:j - i]
    for (b, ln, m) in MEL:
        add(mel, bell(hz(m)) * (0.9 if ln < 0.5 else 1.0), b)
    for k, (b0, root, chord) in enumerate(BARS):
        nbeats = 3 if k < len(BARS) - 1 else 1
        for j in range(nbeats):
            bb = b0 + j
            if j == 0:
                add(bass, bassnote(hz(root - 12)), bb)
            else:
                for iv in chord[:3]:
                    add(acc, pluck(hz(root + 12 + iv)) * 0.33, bb)
    rng = np.random.default_rng(4)
    for bb in np.arange(-5, 22, 1.0):
        s = rng.standard_normal(int(0.05 * SR)) * np.exp(-np.arange(int(0.05 * SR)) / (0.012 * SR))
        add(shk, sosfilt(butter(2, 6000, "highpass", fs=SR, output="sos"), s) * (0.5 if bb % 3 else 0.8), bb)
    # the flourish after the last note: a glissando up, then a ringing B-flat chord with everything
    for i, m in enumerate([C6, E6, G6, C6 + 12, E6 + 12]):
        add(mel, bell(hz(m), 1.6) * 0.7, 22.3 + i * 0.12)
    for iv in (0, 4, 7, 12):
        add(mel, bell(hz(C6 + iv), 3.0) * 0.6, 23.25)
        add(acc, pluck(hz(60 + iv), 2.0) * 0.4, 23.25)
    add(bass, bassnote(hz(36), 2.5), 23.25)
    y = mel * 0.55 + acc * 0.35 + bass * 0.45 + shk * 0.05
    # a small room: stereo decaying noise, low-passed
    ir_n = int(1.3 * SR)
    t = np.arange(ir_n) / SR
    irs = []
    for seed in (1, 2):
        r = np.random.default_rng(seed).standard_normal(ir_n) * np.exp(-t / 0.32)
        irs.append(sosfilt(butter(2, 5500, "lowpass", fs=SR, output="sos"), r))
    wet = np.stack([fftconvolve(y, irs[0])[:n], fftconvolve(y, irs[1])[:n]], 1)
    wet /= np.abs(wet).max() + 1e-9
    dry = np.stack([y, y], 1) / (np.abs(y).max() + 1e-9)
    out = dry * 0.8 + wet * 0.35
    return out, start


# ----------------------------------------------------------------------------------------- party popper

def popper(seed=0):
    """A party popper: a sharp crack, then a crackle of paper settling."""
    rng = np.random.default_rng(seed)
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    crack = rng.standard_normal(n) * np.exp(-t / 0.012)
    crack = sosfilt(butter(2, [700, 9000], "bandpass", fs=SR, output="sos"), crack) * 1.2
    body = sosfilt(butter(2, [90, 400], "bandpass", fs=SR, output="sos"), rng.standard_normal(n)) * np.exp(-t / 0.04) * 1.5
    crk = (rng.random(n) < 0.015 * np.exp(-t / 0.35)) * rng.random(n) * 3
    crk = np.convolve(crk, np.exp(-np.arange(30) / 5), "same")
    rustle = sosfilt(butter(2, [2500, 11000], "bandpass", fs=SR, output="sos"), rng.standard_normal(n) * crk) * 0.6
    y = crack + body + rustle
    return np.stack([y, np.roll(y, 23)], 1)


# ----------------------------------------------------------------------------------------- the cue list

POPS = [0.15, 0.32, 0.5, 0.75, 0.9, 1.0, 2.04, 3.20, 4.12, 4.85, 6.57, 7.08, 8.11, 11.2, 11.68, 13.43, 14.08, 15.04,
        15.36, 16.45, 17.72, 17.85, 18.3, 18.45, 20.15, 20.65, 21.3, 21.95, 22.2, 24.0, 24.5, 24.8, 24.9, 28.7, 28.85,
        29.05]
CUES = [
    (1.88, "whoosh-short", -16), (6.68, "chime", -14), (6.72, "sparkle", -16), (9.85, "click-soft", -18),
    (11.72, "sparkle", -14), (15.36, "popper", -6), (15.37, "popper2", -8), (15.95, "sparkle", -16),
    (17.6, "camera-click", -10), (17.62, "old-flash", -14), (18.1, "pop", -10),
    (20.1, "whoosh", -15), (20.55, "camera-click", -13), (21.2, "camera-click", -13), (21.85, "camera-click", -13),
    (22.95, "whoosh-short", -16), (23.45, "chime", -14), (23.5, "sparkle", -16), (24.05, "sparkle", -15),
    (27.1, "popper", -9), (27.12, "popper2", -11), (27.9, "whoosh", -16), (28.2, "popper", -9), (28.75, "sparkle", -13),
]


def main():
    clip, sr = sf.read(CLIP, always_2d=True)
    assert sr == SR
    fx = np.zeros((N, 2))
    nat = np.zeros((N, 2))
    hpf = butter(2, 90, "highpass", fs=SR, output="sos")
    clip = sosfilt(hpf, clip, axis=0)

    def take(a, b, at, fade=0.03):
        seg = clip[int(a * SR):int(b * SR)].copy()
        k = int(fade * SR)
        seg[:k] *= np.linspace(0, 1, k)[:, None]
        seg[-k:] *= np.linspace(1, 0, k)[:, None]
        i = int(at * SR)
        j = min(N, i + len(seg))
        nat[i:j] += seg[:j - i]
    take(0.0, 17.6, 0.0)
    take(21.0, 23.5, 17.6)
    # after the song the chatter sits under the music; the selfie's "Woo!" stays up
    g = np.ones(N)
    a, b = int(16.4 * SR), int(17.6 * SR)
    g[a:b] = np.linspace(1, 0.45, b - a)
    g[b:] = 0.45
    w0, w1 = int(17.95 * SR), int(18.6 * SR)
    g[w0:w1] = 1.0
    nat *= g[:, None]
    song_lvl = rms_db(nat, 2.0, 16.0)
    # the music box
    mb, start = music_box(18.77 - 5 * Q)
    mbus = np.zeros((N, 2))
    i = int(start * SR)
    j = min(N, i + len(mb))
    mbus[i:j] = mb[:j - i]
    mbus *= 10 ** ((song_lvl - 4 - rms_db(mbus, 19, 27)) / 20)
    ramp = np.clip((np.arange(N) / SR - start) / 0.4, 0, 1)
    mbus *= ramp[:, None]
    # effects
    pop = sfx("pop")
    for k, t in enumerate(POPS):
        place(fx, pop, t, song_lvl + 3 - (k % 3), "peak")
    for t, name, gdb in CUES:
        x = popper(1) if name == "popper" else (popper(2) if name == "popper2" else sfx(name))
        place(fx, x, t, song_lvl + 15 + gdb, "peak")
    if "-v" in sys.argv:
        print(f"song {song_lvl:.1f} dB, music box {rms_db(mbus, 19, 27):.1f}, effects {rms_db(fx, 0, DUR):.1f}")
    mix = nat + mbus + fx
    meter = pyln.Meter(SR)
    lufs = meter.integrated_loudness(mix)
    out = limit(mix * 10 ** ((-14.0 - lufs) / 20), -1.2)
    e = int((DUR - 0.25) * SR)
    out[e:] *= np.linspace(1, 0, len(out) - e)[:, None]
    os.makedirs(os.path.join(HERE, "renders/audio"), exist_ok=True)
    sf.write(os.path.join(HERE, "renders/audio/mix.wav"), out.astype(np.float32), SR, subtype="FLOAT")
    print(f"mix: in {lufs:.1f} -> {meter.integrated_loudness(out):.1f} LUFS, peak {20 * np.log10(np.abs(out).max()):.2f} dBFS")


if __name__ == "__main__":
    main()
