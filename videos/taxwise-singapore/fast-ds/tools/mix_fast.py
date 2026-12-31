"""The FAST-DS reel's sound: the voiceover on top, a ticking-clock bed under it (it is a deadline reel), and
sound effects on every slam, card and cut, mastered for Instagram.

  python3 tools/mix_fast.py   ->  audio/mix.wav (-14 LUFS integrated, -1.2 dBTP)

The bed is made here: a low drone, a clock ticking every half second that doubles its pace (with a heartbeat)
through the Black Money Act section and stops for the call to action, which resolves onto a warm chord and a bell.
Effects: the SFX library (library/sfx, by hit points), the media-use bundle, and a few made here (@tick, @bell,
@coin, @thump, @stamp). Every level is set against the voiceover's speech level; the bed ducks under the voice.
Times come from timing.js (the Whisper word times), so the hits land with the graphics. The deadline moved to
31 January 2027 on 30 December 2026: the clock now strikes out DEC 31 and turns to JAN 31, 2027.
"""
import json, os, re, subprocess, sys
import numpy as np, pyloudnorm as pyln, soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
sys.path.insert(0, os.path.join(ROOT, "library/tools"))
import sfx as lib  # noqa: E402

SR = 48000


def limit(x, ceiling_db=-1.0, look=0.002, rel=0.08):
    """A 4x-oversampled peak limiter (smooth gain, lookahead); the mountain-edit mix's, copied so this script
    does not pull in that project's OpenCV-based edit modules."""
    from scipy.ndimage import minimum_filter1d
    from scipy.signal import resample_poly
    up = resample_poly(x, 4, 1, axis=0)
    need = np.minimum(1.0, 10 ** (ceiling_db / 20) / np.maximum(np.abs(up).max(1), 1e-9))
    g = minimum_filter1d(need, 2 * int(look * SR * 4) + 1)
    a = np.exp(-1 / (rel * SR * 4))
    out = np.empty_like(g)
    cur = 1.0
    for i in range(len(g)):
        cur = g[i] if g[i] < cur else a * cur + (1 - a) * g[i]
        out[i] = cur
    return resample_poly(up * out[:, None], 1, 4, axis=0)[:len(x)]
MEDIA = os.path.join(ROOT, ".agents/skills/media-use/audio/assets/sfx")
T = json.loads(re.search(r"window\.FAST_T = (\{.*\});", open(os.path.join(HERE, "timing.js")).read(), re.S).group(1))
W, S, DUR = T["w"], T["scenes"], T["duration"]


def sos(kind, f):
    return butter(2, f, kind, fs=SR, output="sos")


_cache = {}


def load(name):
    """(stereo float array, hit seconds)."""
    if name in _cache:
        return _cache[name]
    t = lambda d: np.arange(int(d * SR)) / SR
    if name in ("@tick", "@tock"):                     # a mechanical clock: a click plus a short ring
        tt = t(0.08); f = 2600 if name == "@tick" else 1900
        click = np.random.default_rng(5).standard_normal(len(tt)) * np.exp(-tt / 0.0015)
        ring = np.sin(2 * np.pi * f * tt) * np.exp(-tt / 0.012) * 0.6 + np.sin(2 * np.pi * f * 1.58 * tt) * np.exp(-tt / 0.006) * 0.3
        y = sosfilt(sos("high", 900), click * 0.8 + ring); x, hit = np.stack([y, y], 1), 0.001
    elif name == "@bell":                              # a low bell strike for midnight
        tt = t(3.4); f0 = 130.8
        parts = [(0.5, 1.0, 2.6), (1.0, 1.0, 2.0), (1.19, 0.55, 1.5), (1.5, 0.45, 1.2), (2.0, 0.5, 1.0), (2.51, 0.3, 0.7), (3.0, 0.22, 0.5)]
        y = sum(a * np.sin(2 * np.pi * f0 * r * tt) * np.exp(-tt / d) for r, a, d in parts) * (1 - np.exp(-tt / 0.002))
        x, hit = np.stack([y, np.roll(y, 53)], 1), 0.004
    elif name == "@coin":                              # a coin landing: a short metallic clink
        tt = t(0.2)
        y = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt / d) for f, a, d in [(3150, 1.0, 0.035), (4730, 0.6, 0.025), (6310, 0.45, 0.018)])
        y += np.random.default_rng(9).standard_normal(len(tt)) * np.exp(-tt / 0.002) * 0.3
        x, hit = np.stack([y, np.roll(y, 17)], 1), 0.001
    elif name == "@thump":                             # a heartbeat
        tt = t(0.32); ph = 2 * np.pi * np.cumsum(44 + 18 * np.exp(-tt / 0.05)) / SR
        y = (np.sin(ph) + 0.55 * np.sin(2.4 * ph) + 0.25 * np.sin(3.7 * ph)) * np.exp(-tt / 0.075) * (1 - np.exp(-tt / 0.004))
        x, hit = np.stack([y, y], 1), 0.012
    elif name == "@stamp":                             # a rubber stamp slammed on paper: a thud and a slap
        tt = t(0.3); rng = np.random.default_rng(31)
        thud = np.sin(2 * np.pi * (95 + 40 * np.exp(-tt / 0.02)) * tt) * np.exp(-tt / 0.06)
        slap = sosfilt(sos("band", [600, 5000]), rng.standard_normal(len(tt))) * np.exp(-tt / 0.012)
        y = thud * 1.0 + slap * 0.8; x, hit = np.stack([y, np.roll(y, 11)], 1), 0.002
    else:
        p = os.path.join(MEDIA, name + ".mp3")
        if os.path.exists(p):
            raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
            x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
            hit = int(np.argmax(np.convolve(np.abs(x).max(1), np.ones(240) / 240, "same"))) / SR
        else:
            x, hit = lib.load(name, SR)
    x = x / (np.abs(x).max() + 1e-9)
    _cache[name] = (x, hit)
    return x, hit


def loudest(x, win=0.1):
    p = (x ** 2).mean(1); n = int(win * SR)
    return 10 * np.log10((np.convolve(p, np.ones(n) / n, "valid").max() if len(p) > n else p.mean()) + 1e-12)


CUES = []


def cue(t, name, rel, **o):
    CUES.append((t, name, rel, o))


def build():
    later, sl = W["later"] + 0.02, lambda k: S[k][0]
    # S1: the hook
    cue(W["now"], "woosh-5", -14, hp=250)                       # ₹1,00,000 flies in...
    cue(W["now"], "impact-bass-1", -11, hp=60)                  # ...and lands
    cue(W["ten"] - 0.08, "counter", -15, len=0.6)               # the meter races to ₹10,00,000
    cue(later, "cinematic-electric-hit", -5, hp=55)             # LATER
    # S2: who it's for
    cue(sl("s2") - 0.02, "fast-swoosh", -12, hp=200)
    for t in (W["got"], W["rsu"] - 0.1, W["bank"] - 0.15):
        cue(t, "woosh-5", -18, hp=300); cue(t + 0.08, "click-soft", -15)
    cue(W["esop"] - 0.05, "click", -17)
    cue(W["itr"] - 0.02, "@stamp", -6); cue(W["itr"] - 0.02, "impact-bass-2", -10, hp=60)   # NOT IN YOUR ITR
    # S3: the scheme, the deadline
    cue(sl("s3") - 0.02, "glitchy-woosh", -14, hp=200)
    for k, t in enumerate((W["india"], W["india"] + 0.48, W["scheme"] - 0.5)):
        cue(t, "digital-text", -19, len=0.45, pitch=k)          # the name types out
    cue(W["fastds"], "build-up-1", -15, hp=150)                 # the build into FAST-DS (its end lands on the slam)
    cue(W["fastds"], "sword-impact", -8, hp=110)                # FAST-DS
    cue(W["fastds"] + 0.06, "shine", -12)
    cue(W["has"] - 0.1, "woosh-5", -15, hp=300)                 # the clock appears: DEC 31...
    cue(W["has"], "bicycle-chain", -15, len=0.5)                # ...the hands sweep to 11:59
    cue(W["extended"] + 0.05, "@stamp", -9)                     # "extended": the old date struck out
    cue(W["jan"] - 0.05, "shine", -10); cue(W["jan"], "@bell", -10)   # JAN 31, 2027: time back on the clock
    cue(W["jan"] - 0.05, "bicycle-chain", -17, len=0.6, pitch=-3)
    # S4: two ways in
    cue(sl("s4") - 0.02, "fast-swoosh", -12, hp=200)
    cue(W["already"] - 0.05, "woosh-5", -17, hp=300)
    cue(W["pay1"] + 0.1, "impact-bass-1", -10, hp=60); cue(W["pay1"] + 0.12, "@coin", -13); cue(W["pay1"] + 0.15, "shine", -15)
    cue(W["never2"] - 0.05, "woosh-5", -17, hp=300)
    cue(W["pay2"], "counter", -15, len=0.55)                    # 0 to 60%
    cue(W["immunity"] - 0.1, "chime", -13)                      # IMMUNITY
    # S5: miss it
    cue(sl("s5"), "cinematic-woosh", -10, hp=120)
    cue(W["miss"], "glitch-1", -15)
    cue(W["black"], "cinematic-electric-hit", -5, hp=55); cue(W["black"], "glitch-2", -13)   # BLACK MONEY ACT
    cue(W["p120"] - 0.05, "sword-impact", -8, hp=110)           # 120%
    cue(W["ten2"] - 0.1, "impact-bass-2", -8, hp=60); cue(W["ten2"] - 0.1, "@thump", -10)    # ₹10 LAKH
    cue(W["prosecution"] - 0.05, "sword-impact", -6, hp=100); cue(W["prosecution"] - 0.05, "@thump", -9)   # PROSECUTION
    # S6: comment FAST
    cue(sl("s6"), "bass-woosh-1", -9, hp=70)                    # the release into the call to action
    cue(W["comment"] + 0.15, "impact-bass-1", -12, hp=60)       # COMMENT
    cue(W["comment"] + 0.32, "pop", -10); cue(W["comment"] + 0.34, "shine", -10); cue(W["comment"] + 0.4, "sparkle", -15)   # FAST
    cue(W["taxwise"], "chime", -15)
    cue(W["deadline"] + 0.05, "@bell", -11)                     # "...before the deadline": the clock strikes


def render_cues(n, ref_db):
    bus = np.zeros((n, 2))
    for t, name, rel, o in CUES:
        x, hit = load(name); x = x.copy()
        if o.get("pitch"):
            k = 2 ** (o["pitch"] / 12); idx = np.arange(0, len(x) - 1, k)
            x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1); hit /= k
        if o.get("len"):
            m = int(o["len"] * SR); x = x[:m].copy(); f = min(len(x), int(0.04 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
        if o.get("hp"):
            x = sosfilt(sos("high", o["hp"]), x, axis=0)
        g = 10 ** ((ref_db + rel + 2.0 - loudest(x)) / 20)       # +2 dB: this house likes its effects forward
        i = int(round((t - hit) * SR))
        if i < 0:
            x, i = x[-i:], 0
        j = min(n, i + len(x))
        if j > i:
            bus[i:j] += x[:j - i] * g
    return bus


def bed(n):
    """The drone, the clock and, for the call to action, a warm chord."""
    tt = np.arange(n) / SR
    drone = (np.sin(2 * np.pi * 55 * tt) + 0.6 * np.sin(2 * np.pi * 82.41 * tt) + 0.35 * np.sin(2 * np.pi * 110 * tt + 1.0))
    drone *= 0.75 + 0.25 * np.sin(2 * np.pi * 0.21 * tt)
    s5a, s5b = S["s5"]
    dark = np.clip((tt - s5a + 0.3) / 0.4, 0, 1) * np.clip((s5b + 0.2 - tt) / 0.3, 0, 1)
    drone += dark * 0.5 * np.sin(2 * np.pi * 58.27 * tt)                 # a semitone of dread under the Black Money Act
    air = sosfilt(sos("band", [300, 2400]), np.random.default_rng(3).standard_normal(n)) * 0.08
    pad = drone * 0.55 + air
    pad *= np.clip(tt / 0.4, 0, 1) * np.clip((S["s6"][0] + 0.3 - tt) / 0.5, 0, 1)
    chord = sum(np.sin(2 * np.pi * f * tt + k) for k, f in enumerate((110, 138.59, 164.81, 220, 277.18)))
    chord = sosfilt(sos("low", 1800), chord) * np.clip((tt - S["s6"][0]) / 0.6, 0, 1) * np.clip((DUR - tt) / 1.2, 0, 1) * 0.16
    out = np.stack([pad + chord, pad + chord], 1)
    out = out / (np.abs(out).max() + 1e-9) * 0.35
    clock = np.zeros((n, 2))
    t, k = 0.0, 0
    while t < S["s6"][0]:
        fast = s5a <= t < s5b
        x, _ = load("@tick" if k % 2 == 0 else "@tock")
        i = int(t * SR); j = min(n, i + len(x)); clock[i:j] += x[:j - i] * (0.22 if fast else 0.16)
        t += 0.25 if fast else 0.5; k += 1
    hb = s5a
    while hb < s5b - 0.2:
        x, _ = load("@thump"); i = int(hb * SR); j = min(n, i + len(x)); clock[i:j] += x[:j - i] * 0.35; hb += 0.6
    return out + clock


def main():
    vo, sr = sf.read(os.path.join(HERE, "audio/vo.wav"), always_2d=True)
    assert sr == SR
    vo = np.repeat(vo[:, :1], 2, 1)
    n = len(vo)
    env = np.convolve(np.abs(vo[:, 0]), np.ones(int(0.05 * SR)) / int(0.05 * SR), "same")
    speech = env > 10 ** (-40 / 20)
    ref = 10 * np.log10((vo[speech] ** 2).mean() + 1e-12)       # the voice's speech level
    build()
    fx = render_cues(n, ref)
    b = bed(n)
    b *= 10 ** ((ref - 20 - 10 * np.log10((b ** 2).mean() + 1e-12)) / 20)   # the bed sits 20 dB under the voice...
    duck = np.convolve(speech.astype(float), np.ones(int(0.12 * SR)) / int(0.12 * SR), "same")
    b *= (1 - 0.45 * np.clip(duck, 0, 1))[:, None]                             # ...and ducks 5 dB more while it speaks
    mix = vo + fx + b
    meter = pyln.Meter(SR)
    g = 10 ** ((-14.0 - meter.integrated_loudness(mix)) / 20)
    for _ in range(5):
        y = limit(mix * g, -1.2)
        err = -14.0 - meter.integrated_loudness(y)
        if abs(err) < 0.05:
            break
        g *= 10 ** (err / 20)
    sf.write(os.path.join(HERE, "audio/mix.wav"), y.astype(np.float32), SR, subtype="FLOAT")
    print("cues", len(CUES), "| mix LUFS", round(meter.integrated_loudness(y), 2), "| peak dBFS", round(20 * np.log10(np.abs(y).max()), 2),
          "| voice", round(ref, 1), "dB")


if __name__ == "__main__":
    main()
