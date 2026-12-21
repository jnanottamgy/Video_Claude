"""The Dubai edit's sound: the song edit plus sound design on every cut, flicker and title, mastered for Instagram.

  python3 tools/mix_dubai.py
    -> renders/audio/mix.wav        song + effects, -14 LUFS integrated, -1.2 dBTP
    -> renders/audio/sfx_only.wav   the effects alone (to post with the song added in the Instagram app instead)

Effects: the SFX library (library/sfx, placed by their hit points), the media-use bundle, and three made here: @zap,
a fluorescent tube catching (a burst of mains buzz with crackle), for every light flicker; @hum, the neon sign's
steady 100 Hz buzz; and @shutter, a camera on burst under the strobe of glimpses before the drop. Levels are set against the song's short-term level at each moment, so a whoosh in the quiet
intro and one under the drums both sit just under the beat (an effect's own level is its loudest 100 ms).
"""
import json
import os
import subprocess
import sys

import numpy as np
import pyloudnorm as pyln
import soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "../mountain-edit/tools"))
sys.path.insert(0, os.path.join(HERE, "../../library/tools"))
from mix import limit  # noqa: E402  (4x-oversampled peak limiter)
import sfx as lib  # noqa: E402

SR = 48000
FPS = 30
MEDIA = os.path.join(HERE, "../../.agents/skills/media-use/audio/assets/sfx")
BT = json.load(open(os.path.join(HERE, "tools/beats.json")))
DROP, Q = BT["drop"], BT["beat"]


def B(n):
    return DROP + Q * n


def cut(n):
    """The frame a cut on beat n falls on (the picture cuts there)."""
    return np.floor(B(n) * FPS + 1e-6) / FPS


def fr(f):
    return f / FPS


_cache = {}


def load(name):
    """(stereo array, hit seconds)."""
    if name in _cache:
        return _cache[name]
    if name.startswith("@zap"):                      # a tube light catching: mains buzz bursts with crackle
        seed = int(name[4:] or 0)
        rng = np.random.default_rng(seed)
        dur = 0.075 + 0.04 * rng.random()
        t = np.arange(int(dur * SR)) / SR
        f0 = 100.0 * (1 + 0.01 * rng.standard_normal())
        saw = sum(np.sin(2 * np.pi * f0 * k * t + rng.random() * 6) / k ** 0.8 for k in range(1, 24))
        gate = (np.sin(2 * np.pi * f0 * t) > rng.uniform(-0.3, 0.3)).astype(float)       # the arc strikes on half-cycles
        env = np.clip(t / 0.002, 0, 1) * np.exp(-t / (dur * 0.45))
        crack = (rng.random(len(t)) < 0.03) * rng.uniform(0.5, 1.5, len(t))
        crack = np.convolve(crack, np.exp(-np.arange(30) / 4), "same")
        hi = sosfilt(butter(2, 2500, "high", fs=SR, output="sos"), rng.standard_normal(len(t)) * crack)
        y = saw * gate * env * 0.6 + hi * env * 1.2
        y = sosfilt(butter(2, 90, "high", fs=SR, output="sos"), y)
        y /= np.abs(y).max() + 1e-9
        _cache[name] = (np.stack([y, np.roll(y, 23 + seed % 11)], 1), 0.003)
        return _cache[name]
    if name.startswith("@shutter"):                  # a camera shutter on burst: click-clack, a dry mechanical pair
        seed = int(name[8:] or 0)
        rng = np.random.default_rng(100 + seed)
        n = int(0.09 * SR)
        t = np.arange(n) / SR
        y = np.zeros(n)
        for t0, a in ((0.0, 1.0), (0.026 + 0.006 * rng.random(), 0.7)):
            i = int(t0 * SR)
            m = n - i
            tt = t[:m]
            click = rng.standard_normal(m) * np.exp(-tt / 0.0025)
            click = sosfilt(butter(2, [1800, 9000], "band", fs=SR, output="sos"), click)
            thunk = np.sin(2 * np.pi * (380 + 80 * rng.random()) * tt) * np.exp(-tt / 0.008) * 0.5
            y[i:] += a * (click * 1.4 + thunk)
        y /= np.abs(y).max() + 1e-9
        _cache[name] = (np.stack([y, np.roll(y, 9)], 1), 0.001)
        return _cache[name]
    if name.startswith("@hum"):                      # a neon sign's hum, ~2.5 s, looped by the cue length
        t = np.arange(int(2.6 * SR)) / SR
        y = sum(np.sin(2 * np.pi * 100 * k * t + k) * a for k, a in ((1, 1.0), (2, 0.6), (3, 0.35), (4, 0.25), (6, 0.12), (8, 0.06)))
        y *= 1 + 0.15 * np.sin(2 * np.pi * 0.7 * t)
        y += sosfilt(butter(2, [3000, 9000], "band", fs=SR, output="sos"), np.random.default_rng(1).standard_normal(len(t))) * 0.05
        y /= np.abs(y).max() + 1e-9
        _cache[name] = (np.stack([y, np.roll(y, 41)], 1), 0.0)
        return _cache[name]
    p = os.path.join(MEDIA, name + ".mp3")
    if os.path.exists(p):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"],
                             capture_output=True, check=True).stdout
        x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
        env = np.convolve(np.abs(x).max(1), np.ones(240) / 240, "same")
        hit = int(np.argmax(env)) / SR
    else:
        x, hit = lib.load(name, SR)
    x = x / (np.abs(x).max() + 1e-9)
    _cache[name] = (x, hit)
    return x, hit


def hp(x, f):
    return sosfilt(butter(2, f, "high", fs=SR, output="sos"), x, axis=0)


def loudest(x, win=0.1):
    """An effect's level: its loudest 100 ms (a riser is measured at its peak, not at the silence where it ends)."""
    p = (x ** 2).mean(1)
    n = int(win * SR)
    if len(p) <= n:
        return 10 * np.log10(p.mean() + 1e-12)
    c = np.convolve(p, np.ones(n) / n, "valid")
    return 10 * np.log10(c.max() + 1e-12)


def short_db(m, t, win=0.4):
    a, b = int(max(0, t - win / 2) * SR), int(min(len(m) / SR, t + win / 2) * SR)
    seg = m[a:b]
    return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9) if len(seg) else -60.0


# (time, effect, dB relative to the song's short-term RMS there, options)
#   opts: hp=Hz, len=seconds kept, rev=True (reversed, its end on `end`), abs=dB absolute (for the silences),
#         pitch=semitones, fade=seconds faded in
CUES = []
BOOST = 3.0          # every effect a little more forward than the house style: this edit is meant to hit


def cue(t, name, rel=-8.0, **o):
    CUES.append((t, name, rel, o))


def zaps(frames, rel=-9.0, seed=0, **o):
    for k, f in enumerate(frames):
        cue(fr(f), "@zap%d" % (seed + k), rel, **o)


def build():
    # ---------------------------------------------------------------- the cold open: arriving, the neon, the burst
    zaps([2, 5, 7], None, 0, abs=-24)                                   # the picture flickers on
    cue(0.32, "digital-text", None, abs=-31, len=0.45)                  # DUBAI, UAE types on
    zaps([14, 16, 17, 19, 22, 23, 26], None, 10, abs=-27)               # the neon sign stutters to life
    cue(0.62, "@hum", None, abs=-36, len=1.1, fade=0.25)                # ...and hums
    for k, f in enumerate([30, 34, 38, 41, 44, 46]):                    # the burst: a shutter on every glimpse
        cue(fr(f), "@shutter%d" % k, None, abs=-19 - 0.5 * k)
        cue(fr(f), "@zap%d" % (20 + k), None, abs=-26)
    cue(fr(47), "old-flash", None, abs=-21)                             # the white frame
    cue(0.95, "cinematic-woosh", None, abs=-24, rev=True, end=DROP - 0.01, hp=120)   # the inhale into the drop
    # ---------------------------------------------------------------- the drop
    cue(DROP, "cinematic-electric-hit", -3, hp=50)
    cue(DROP, "sword-impact", -9, hp=120)
    cue(DROP + 0.02, "shine", -14)                                      # DUBAI lights up
    zaps([76 - 2, 76, 76 + 2], -10, 30)                                 # flicker into the mirror pout
    cue(cut(2) - 0.02, "fast-swoosh", -10, hp=200)                      # whip up to the marina
    zaps([127 - 4, 127 - 2, 127, 127 + 2], -10, 40)                     # the hard flicker into the desert
    cue(4.44, "sword-impact", -7, hp=110)                               # PASSION
    cue(4.44, "cinematic-electric-hit", -10, hp=80)
    cue(4.46, "slow-motion", -12, hp=100, len=1.0)                      # time slows on "passion"
    cue(4.50, "shine", -13)
    cue(5.42, "woosh-5", -12, hp=250)                                   # speeding back up
    cue(cut(5), "bass-woosh-1", -10, hp=70)                             # zoom through to the museum
    # ---------------------------------------------------------------- the verse
    cue(cut(5) + 0.08, "digital-text", -18, len=0.45)                   # MUSEUM OF THE FUTURE types on
    zaps([202 - 2, 202, 202 + 2], -10, 50)                              # flicker into the lift
    zaps([215, 216, 218], -14, 55)                                      # the lift's lights blink
    cue(cut(7), "glitch-2", -10)                                        # glitch cut to the tower
    cue(cut(7.5), "click", -14)
    cue(cut(8) - 0.03, "old-flash", -8)                                 # camera flash into the steps
    cue(B(9) - 0.02, "camera-click", -6)                                # the flash freezes the pose
    cue(B(9), "old-flash", -9)
    for k, t in enumerate([cut(10), cut(10.5), cut(11)]):
        cue(t - 0.02, "fast-swoosh", -10 + k, hp=200, pitch=k * 1.5)    # three whips: jet ski, drive, bench
    zaps([354 - 2, 354, 354 + 2], -10, 60)                              # flicker into the mirror outfit
    cue(B(13) - 0.02, "camera-click", -6)                               # flash-freeze
    cue(B(13), "old-flash", -9)
    cue(cut(14), "shine", -10)                                          # light into the mosque
    cue(cut(14) - 0.08, "woosh-5", -15, hp=300)
    zaps([430 - 2, 430, 430 + 2], -10, 70)                              # flicker into the robe selfie
    cue(cut(16), "woosh-2", -11, hp=250)                                # the triptych: sea slides down...
    cue(cut(16.5), "pop", -11)                                          # ...the mirror pops...
    cue(cut(17), "woosh-2", -11, hp=250, pitch=3)                       # ...the marina slides up
    cue(cut(16), "shine", -16)
    for k, t in enumerate([cut(18), cut(19)]):
        cue(t - 0.02, "fast-swoosh", -10, hp=200, pitch=k * 2)          # drive, drive
    cue(cut(19) + 0.08, "digital-text", -18, len=0.45)                  # ATLANTIS THE PALM
    cue(cut(20), "bass-woosh-2", -10, hp=70)                            # zoom through to the top of the Burj
    cue(cut(20) + 0.17, "digital-text", -18, len=0.45)                  # BURJ KHALIFA
    zaps([606 - 2, 606, 606 + 2], -10, 80)                              # flicker into the waterfall
    cue(cut(22) + 0.08, "digital-text", -18, len=0.45)                  # THE DUBAI MALL
    cue(cut(23), "slow-woosh", -16, hp=250)                             # the palm lights
    cue(cut(23) + 0.25, "shine", -15)
    cue(cut(23) + 0.6, "sparkle", -17)
    # ---------------------------------------------------------------- the pre-chorus: golden hour
    cue(cut(24) - 0.15, "slow-motion", -13, hp=100)                     # the lights turn into the sunset; time slows
    cue(cut(24) + 0.2, "shine", -15)                                    # the sun flares
    cue(B(25), "shine", -19)
    cue(B(27), "shine", -19)
    cue(cut(28), "shine", -12)                                          # light into the flag selfie
    cue(cut(28) + 1.25, "sparkle", -13)                                 # the wink
    cue(cut(28) + 1.27, "shine", -15)
    zaps([808 - 2, 808, 808 + 2], -10, 90)                              # flicker into the outfit
    cue(cut(32) - 0.02, "build-up-2", -9, hp=120)                       # the build into the chorus
    zaps([835, 838, 841, 843, 845, 847, 849, 851, 853, 855], -12, 100)  # the strobe speeding up
    # ---------------------------------------------------------------- the chorus
    cue(cut(32), "cinematic-electric-hit", -2, hp=45)
    cue(cut(32), "lightning-strike", -9, hp=200)
    cue(cut(32), "sword-impact", -9, hp=120)
    for k, t in enumerate([28.76, 29.16, 29.48]):                       # NIGHTS / LIKE / THIS light up
        cue(t, "@zap%d" % (120 + k), -6)
        cue(t + 0.01, "@zap%d" % (130 + k), -9)
    cue(28.76, "sword-slash-3", -11, hp=300)
    cue(29.48, "impact-bass-2", -10, hp=70)
    cue(cut(32) + 0.1, "@hum", -24, len=1.6, fade=0.1)                  # the title's neon hum
    zaps([909 - 2, 909, 909 + 2], -10, 140)                             # flicker into the desert
    cue(cut(35) - 0.02, "fast-swoosh", -10, hp=200, pitch=2)            # whip to the lift
    cue(cut(35.5), "glitch-1", -9)                                      # glitch to the museum
    cue(cut(36) - 0.03, "old-flash", -8)                                # flash into the steps
    cue(cut(36), "impact-bass-1", -10, hp=70)
    zaps([985 - 1, 985, 985 + 1], -11, 150)                             # flicker to the tower
    cue(cut(37.5), "glitch-3", -10)
    cue(cut(38) - 0.02, "woosh-3", -10, hp=220)                         # whip up to the mirror
    cue(cut(39), "shine", -11)                                          # light into the sunset smile
    # ---------------------------------------------------------------- the end: the neon relights, then dies
    zaps([1061 - 1, 1061, 1061 + 1], -12, 160)
    for k, t in enumerate([35.48, 35.88, 36.20]):
        cue(t, "@zap%d" % (170 + k), -8)
    cue(35.5, "@hum", None, abs=-33, len=2.3, fade=0.15)
    cue(36.20, "shine", -10)                                            # "this."
    cue(36.21, "impact-bass-1", -14, hp=70)
    zaps([int(37.75 * FPS) + k for k in (0, 2, 3, 6, 8)], None, 180, abs=-26)        # the neon dies
    zaps([int(37.80 * FPS) + k for k in (2, 5, 9, 14)], None, 190, abs=-24)          # the picture flickers out


def render_cues(music):
    bus = np.zeros_like(music)
    for t, name, rel, o in CUES:
        x, hit = load(name)
        x = x.copy()
        if o.get("pitch"):
            k = 2 ** (o["pitch"] / 12)
            idx = np.arange(0, len(x) - 1, k)
            x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1)
            hit = hit / k
        if o.get("len"):
            n = int(o["len"] * SR)
            if n > len(x):                                   # loop (the hum)
                x = np.concatenate([x] * (n // len(x) + 1))
            x = x[:n].copy()
            f = min(len(x), int(0.06 * SR))
            x[-f:] *= np.linspace(1, 0, f)[:, None]
        if o.get("fade"):
            f = min(len(x), int(o["fade"] * SR))
            x[:f] *= np.linspace(0, 1, f)[:, None]
        if o.get("hp"):
            x = hp(x, o["hp"])
        if o.get("rev"):
            x = x[::-1].copy()
            i = int(round(o.get("end", t) * SR)) - len(x)
        else:
            i = int(round((t - hit) * SR))
        if "abs" in o:
            g = 10 ** (o["abs"] / 20) / (np.sqrt((x[np.abs(x).max(1) > 0.05 * np.abs(x).max()] ** 2).mean()) + 1e-9)
        else:
            ref = short_db(music, t + 0.05)
            g = 10 ** ((ref + rel + BOOST - loudest(x)) / 20)
        if i < 0:
            x, i = x[-i:], 0
        j = min(len(bus), i + len(x))
        if j > i:
            bus[i:j] += x[:j - i] * g
    return bus


def main():
    music, sr = sf.read(os.path.join(HERE, "renders/audio/music.wav"), always_2d=True)
    assert sr == SR
    build()
    fx = render_cues(music)
    mix = music + fx
    meter = pyln.Meter(SR)

    def master(x, target, ceiling):
        g = 10 ** ((target - meter.integrated_loudness(x)) / 20)
        for _ in range(5):                                   # the limiter shaves loudness: iterate onto the target
            y = limit(x * g, ceiling)
            err = target - meter.integrated_loudness(y)
            if abs(err) < 0.05:
                break
            g *= 10 ** (err / 20)
        return y

    out = master(mix, -14.0, -1.2)
    sf.write(os.path.join(HERE, "renders/audio/mix.wav"), out.astype(np.float32), SR, subtype="FLOAT")
    fo = master(fx, -16.0, -1.5)
    sf.write(os.path.join(HERE, "renders/audio/sfx_only.wav"), fo.astype(np.float32), SR, subtype="FLOAT")
    print("cues", len(CUES), "mix LUFS", round(meter.integrated_loudness(out), 2), "peak dBFS",
          round(20 * np.log10(np.abs(out).max()), 2), "| sfx-only LUFS", round(meter.integrated_loudness(fo), 2))


if __name__ == "__main__":
    main()
