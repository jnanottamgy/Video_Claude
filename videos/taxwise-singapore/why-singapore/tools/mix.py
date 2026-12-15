"""The "Why Singapore" reel's sound: the music edit plus sound design on every move, mastered for Instagram.

  python3 why-singapore/tools/mix.py
    -> renders/sg_reel/audio/mix.wav        music + effects, -14 LUFS integrated, -1.2 dBTP
    -> renders/sg_reel/audio/sfx_only.wav   the effects alone (for posting with the song added in the app)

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
DROP, STOP, FINAL = B["drop"], B["stop"], B["final_hit"]

_cache = {}
def load(name):
    """(stereo array, hit seconds): library effects by id (hit = manifest hit_s), media-use ones by file (hit = peak)."""
    if name in _cache:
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
    b = B["beats"]
    # ---- HOOK (intro, no drums)
    cue(0.02, "woosh-5", -10, hp=200)                      # line 1 rising in
    cue(0.514, "woosh-5", -11, hp=200)                     # line 2
    cue(1.028, "woosh-3", -10, hp=200)                     # line 3 (2026?)
    cue(1.542, "fast-swoosh", -9, hp=150)                  # the question flies up
    cue(2.056, "sword-slash-3", -9, hp=180)                # #3 SWITZERLAND slams
    cue(2.571, "sword-slash-3", -9, hp=180, pitch=2)       # #2 HONG KONG
    cue(3.085, "sword-impact", -9, hp=160)                 # #1 card slams
    cue(3.10, "digital-text", -11, len=0.5)                # the scramble starts
    cue(3.599, "lowpass-woosh", None, abs=-24, rev=True, end=DROP)   # suck-in through the silence
    cue(3.62, "bicycle-chain", None, abs=-30, len=0.45)    # the slot machine slowing
    # ---- THE DROP: SINGAPORE
    cue(DROP, "cinematic-electric-hit", -3, hp=60)
    cue(DROP, "sword-impact", -7, hp=120)
    cue(DROP + 0.12, "shine", -10)                         # #1 medallion pops
    cue(4.70, "shine", -12)                                # medallion shine
    cue(4.35, "slow-woosh", -16, hp=200)                   # skyline drawing on
    cue(5.141, "woosh-5", -12, hp=250)                     # #1 MOST COMPETITIVE ECONOMY
    cue(6.169, "woosh-5", -12, hp=250)                     # #1 FREEST ECONOMY
    cue(7.198, "pop", -11)                                 # 5 REASONS WHY pill
    cue(7.95, "woosh-4", -10, hp=150)                      # collapse into the ring
    cue(8.20, "shine", -12)                                # the ring forms
    # ---- 01 LOW TAX
    cue(8.30, "counter", -12, len=0.95)                    # 0 -> 17 roll
    cue(9.254, "click", -8)                                # 17% lands
    cue(9.254, "impact-bass-1", -12, hp=90)
    cue(10.282, "woosh-3", -11, hp=200)                    # head flips: JUST STARTING UP?
    cue(10.36, "bicycle-chain", -15, len=0.9)              # gauge drains 17 -> 6.4
    cue(11.311, "click", -8)                               # 6.4% lands
    cue(11.85, "fast-swoosh", -11, hp=200)                 # roll down toward 0
    # ---- 02 KEEP WHAT YOU EARN
    cue(12.339, "sword-impact", -6, hp=120)                # 0% SLAM
    cue(12.339, "impact-bass-2", -10, hp=80)
    cue(13.367, "woosh-5", -13, hp=250)                    # label
    cue(14.395, "woosh-2", -10, hp=180)                    # the 3D flip
    cue(14.42, "click", -10)
    cue(15.424, "shine", -12)                              # sweep on the second 0%
    cue(15.95, "slow-woosh", -15, hp=200)                  # gauge starts to fill
    # ---- 03 START FAST
    cue(16.50, "counter", -12, len=0.95)                   # 0 -> 100 roll
    cue(17.480, "chime", -10)                              # the circle closes: 100%
    cue(17.480, "shine", -12)
    cue(18.508, "gun-reload", -12, hp=200)                 # the ring becomes a stopwatch (crown out)
    cue(18.62, "bicycle-chain", -15, len=0.85)             # hand sweeping
    cue(19.537, "ping", -9)                                # 15 MIN lands
    cue(20.08, "woosh-3", -12, hp=200)                     # stopwatch retracts
    # ---- 04 GO GLOBAL (builder C's cue list)
    cue(20.60, "digital-text", -13, len=0.45)              # dots fill the globe from the centre out
    cue(20.80, "sparkle", -15)
    cue(20.70, "woosh-5", -15, hp=300)                     # kicker + head rise
    cue(20.917, "pop", -14)                                # Singapore pin
    cue(20.99, "click-soft", -14)                          # SINGAPORE pill
    for k, t in enumerate([21.03, 21.18, 21.33, 21.46]):
        cue(t, "woosh-5", -16, hp=300, pitch=k)            # first wave of arcs (21.017-21.467)
    cue(21.02, "counter", -14, len=0.58)                   # 0 -> 100
    cue(21.45, "sparkle", -16)                             # landing pings
    cue(21.593, "click", -9)                               # ~100 lands
    cue(21.95, "shine", -14)                               # sweep across ~100
    cue(22.621, "woosh-1", -12, hp=200)                    # second wave + camera tilt
    cue(22.63, "counter", -14, len=0.50)                   # 0 -> 29
    cue(23.132, "ping", -10)                               # 29 lands
    cue(23.152, "sparkle", -13)                            # every arc head flashes
    cue(23.650, "shine", -12)                              # the network glows
    cue(24.164, "slow-woosh", -15, hp=200, rev=True, end=24.56)   # arcs retract into Singapore
    # ---- 05 ROCK-SOLID (builder C's cue list)
    cue(24.72, "woosh-3", -11, hp=200)                     # AAA drops in from 2.2x
    cue(24.733, "old-flash", -6)                           # the stamp: flash inside the seal
    cue(24.733, "impact-bass-1", -8, hp=80)
    cue(24.76, "bicycle-chain", -17, len=0.5)              # the teeth grow and turn
    cue(25.15, "woosh-5", -15, hp=300)                     # kicker + head
    for k, t in enumerate([25.706, 25.963, 26.220]):
        cue(t, "pop", -11, pitch=k * 2)                    # agency chips
        cue(t + 0.08, "click-soft", -16)                   # their check marks
    cue(26.90, "shine", -11)                               # tilt + sweep across AAA (26.755-27.705)
    cue(27.249, "sparkle", -15)                            # glint on the last A
    cue(28.35, "woosh-4", -11, hp=150)                     # AAA lifts toward the camera, the seal retracts
    # ---- TAXWISE (builder D's cue list)
    cue(29.22, "slow-woosh", -17, hp=250)                  # a spark runs round the ring as it tightens
    cue(29.05, "woosh-5", -12, hp=250)                     # T drops in through the ring
    cue(29.15, "woosh-5", -13, hp=250, pitch=-2)           # W rises in
    cue(29.305, "shine", -8)                               # diamond pops: glint, lens streak
    cue(29.305, "chime", -12)
    cue(29.305, "impact-bass-1", -16, hp=90)               # its little shockwave
    cue(29.819, "notification", -11)                       # NOW IN SINGAPORE chip (snare)
    cue(29.86, "woosh-5", -16, hp=300, pitch=3)            # TAXWISE letters rise
    cue(29.95, "pop", -16, pitch=4)                        # the pin bounces
    cue(30.39, "shine", -13)                               # shine across the mark (30.08-30.70)
    cue(30.85, "cinematic-woosh", -12, hp=150)             # fly-up into the header + the card rises
    for k, t in enumerate([31.361, 31.875, 32.390, 32.904, 33.418]):
        cue(t, "click-soft", -8)
        cue(t, "pop", -13, pitch=k)                        # each tick climbs a semitone
    cue(33.932, "shine", -9)                               # all checks flash + the badge
    cue(33.94, "pop", -11, pitch=5)
    cue(34.45, "woosh-3", -12, hp=200)                     # the card tips away
    cue(34.82, "fast-swoosh", -9, hp=180)                  # whip past the camera (34.70-34.915)
    # ---- CTA + LOGO (builder D's cue list)
    cue(35.00, "woosh-5", -12, hp=250)                     # CTA lines rise
    cue(35.989, "sword-slash-3", -12, hp=250)              # the DM pill slams in on the snare
    cue(35.989, "nextel", -12)                             # ...a message chirp
    cue(36.10, "woosh-5", -15, hp=400, pitch=4)            # the paper plane swishes in
    cue(36.503, "cinematic-woosh", None, abs=-22, rev=True, end=FINAL)  # the inhale in the stop
    cue(FINAL, "cinematic-electric-hit", -2, hp=40)        # THE FINAL HIT
    cue(FINAL, "sword-impact", -8, hp=120)
    for k, t in enumerate([37.227, 37.277, 37.327]):
        cue(t, "click-soft", -16, pitch=k * 2)             # BANGALORE · CHENNAI · SINGAPORE
    cue(37.407, "pop", -17, pitch=7)                       # the pin
    cue(37.85, "shine", -10)                               # shine across the mark (37.57-38.19)
    cue(38.00, "chime", -17)                               # the share line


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
    music, sr = sf.read(os.path.join(PROJ, "renders/sg_reel/audio/music.wav"), always_2d=True)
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
    sf.write(os.path.join(PROJ, "renders/sg_reel/audio/mix.wav"), out.astype(np.float32), SR, subtype="FLOAT")
    fo = master(fx, -16.0, -1.5)
    sf.write(os.path.join(PROJ, "renders/sg_reel/audio/sfx_only.wav"), fo.astype(np.float32), SR, subtype="FLOAT")
    print("cues", len(CUES), "mix LUFS", round(meter.integrated_loudness(out), 2), "peak", round(20 * np.log10(np.abs(out).max()), 2),
          "| sfx-only LUFS", round(meter.integrated_loudness(fo), 2))


if __name__ == "__main__":
    main()
