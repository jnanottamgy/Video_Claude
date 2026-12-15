"""The US year-end reel's sound: the music edit plus sound design on every move, mastered for Instagram.

  python3 why-singapore/tools/mix.py
    -> renders/us_reel/audio/mix.wav        music + effects, -14 LUFS integrated, -1.2 dBTP
    -> renders/us_reel/audio/sfx_only.wav   the effects alone (for posting with the song added in the app)

Effects come from the SFX library (library/sfx, placed by their hit points) and the media-use bundle. Each cue's
level is set against the music's short-term level at that moment, so a whoosh in the quiet intro and one under
the 808s both sit just under the beat. Effects with sub are high-passed where the 808 plays.
"""
import json, os, subprocess, sys
import numpy as np, pyloudnorm as pyln, soundfile as sf
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ = os.path.dirname(HERE)
sys.path.insert(0, "/home/user/Video_Claude/videos/mountain-edit/tools")
sys.path.insert(0, "/home/user/Video_Claude/library/tools")
from mix import limit  # noqa: E402  (4x-oversampled peak limiter)
import sfx as lib  # noqa: E402

SR = 48000
MEDIA = "/home/user/Video_Claude/.agents/skills/media-use/audio/assets/sfx"
B = json.load(open(os.path.join(HERE, "beats.json")))
DROP, DROP2, FINAL = B["drop1"], B["drop2"], B["final"]

_cache = {}
def load(name):
    """(stereo array, hit seconds): library effects by id (hit = manifest hit_s), media-use ones by file (hit = peak)."""
    if name in _cache:
        return _cache[name]
    if name == "@thump":                               # a heartbeat beat: a 62->44 Hz sine body plus a soft click
        t = np.arange(int(0.32 * SR)) / SR
        f = 44 + 18 * np.exp(-t / 0.05)
        ph = 2 * np.pi * np.cumsum(f) / SR
        env = np.exp(-t / 0.075) * (1 - np.exp(-t / 0.004))
        body = (np.sin(ph) + 0.55 * np.sin(2.4 * ph) + 0.25 * np.sin(3.7 * ph)) * env   # partials up to ~230 Hz: a phone speaker hears it
        nz = sosfilt(butter(2, [90, 320], "band", fs=SR, output="sos"), np.random.default_rng(3).standard_normal(len(t)))
        thud = nz / (np.abs(nz).max() + 1e-9) * np.exp(-t / 0.03) * 0.35
        x = np.stack([body + thud] * 2, 1)
        x = x / np.abs(x).max()
        _cache[name] = (x, 0.012)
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


def short_db(m, t, win=0.4):
    a, b = int(max(0, t - win / 2) * SR), int(min(len(m) / SR, t + win / 2) * SR)
    seg = m[a:b]
    return 20 * np.log10(np.sqrt((seg ** 2).mean()) + 1e-9) if len(seg) else -60.0


# (time, effect, dB relative to the music's short-term RMS there, options)
#   opts: hp=Hz high-pass, len=seconds kept after the effect's start, rev=True (reversed: its end lands on time),
#         abs=dBFS-ish absolute level instead of relative (used in the silences), pitch=semitones
CUES = []
def cue(t, name, rel=-8.0, **o):
    CUES.append((t, name, rel, o))


def build_cues():
    pass                                                   # filled from the scene builders' cue lists


def render_cues(music):
    bus = np.zeros_like(music)
    for t, name, rel, o in CUES:
        x, hit = load(name)
        x = x.copy()
        if o.get("pitch"):
            k = 2 ** (o["pitch"] / 12)
            idx = np.arange(0, len(x) - 1, k)
            x = np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1); hit = hit / k
        if o.get("len"):
            n = int(o["len"] * SR); x = x[:n].copy(); f = min(len(x), int(0.04 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None]
        if o.get("hp"):
            x = hp(x, o["hp"])
        if o.get("rev"):
            x = x[::-1].copy()
            end = o.get("end", t)
            i = int(round(end * SR)) - len(x)
        else:
            i = int(round((t - hit) * SR))
        if "abs" in o:
            g = 10 ** (o["abs"] / 20) / (np.sqrt((x[np.abs(x).max(1) > 0.05 * np.abs(x).max()] ** 2).mean()) + 1e-9)
        else:
            ref = short_db(music, t + 0.05)
            peak_rms = 20 * np.log10(np.sqrt((x[max(0, int((hit - 0.05) * SR)):int((hit + 0.15) * SR)] ** 2).mean()) + 1e-9)
            g = 10 ** ((ref + rel - peak_rms) / 20)
        if i < 0:
            x, i = x[-i:], 0
        j = min(len(bus), i + len(x))
        if j > i:
            bus[i:j] += x[:j - i] * g
    return bus


def main():
    music, sr = sf.read(os.path.join(PROJ, "renders/us_reel/audio/music.wav"), always_2d=True)
    assert sr == SR
    build_cues()
    fx = render_cues(music)
    mix = music + fx
    meter = pyln.Meter(SR)

    def master(x, target, ceiling):
        g = 10 ** ((target - meter.integrated_loudness(x)) / 20)
        for _ in range(4):                                   # the limiter shaves loudness: iterate onto the target
            y = limit(x * g, ceiling)
            err = target - meter.integrated_loudness(y)
            if abs(err) < 0.05:
                break
            g *= 10 ** (err / 20)
        return y

    out = master(mix, -14.0, -1.2)
    sf.write(os.path.join(PROJ, "renders/us_reel/audio/mix.wav"), out.astype(np.float32), SR, subtype="FLOAT")
    fo = master(fx, -16.0, -1.5)
    sf.write(os.path.join(PROJ, "renders/us_reel/audio/sfx_only.wav"), fo.astype(np.float32), SR, subtype="FLOAT")
    print("cues", len(CUES), "mix LUFS", round(meter.integrated_loudness(out), 2), "peak", round(20 * np.log10(np.abs(out).max()), 2),
          "| sfx-only LUFS", round(meter.integrated_loudness(fo), 2))


if __name__ == "__main__":
    main()
