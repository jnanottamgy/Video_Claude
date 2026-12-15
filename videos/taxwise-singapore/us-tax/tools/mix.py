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
    if name.startswith("@tear"):                       # a calendar page ripping off (fibre crackle over torn noise)
        seed = int(name[5:] or 0)
        rng = np.random.default_rng(seed)
        dur = 0.22; n = int(dur * SR); t = np.arange(n) / SR
        env = np.clip(t / 0.012, 0, 1) * np.exp(-np.clip(t - 0.03, 0, None) / 0.06)
        noise = rng.standard_normal(n)
        crack = (rng.random(n) < 0.05 * env) * (0.4 + rng.random(n)) * 6
        crack = np.convolve(crack, np.exp(-np.arange(40) / 6), "same")
        hi = sosfilt(butter(2, [1500, 10000], "bandpass", fs=SR, output="sos"), noise * crack + noise * env * 0.35)
        body = sosfilt(butter(2, [300, 1600], "bandpass", fs=SR, output="sos"), rng.standard_normal(n)) * env * 0.7
        y = hi + body; y /= np.abs(y).max() + 1e-9
        _cache[name] = (np.stack([y, np.roll(y, 29)], 1), 0.02)
        return _cache[name]
    if name == "@coin":                                # a coin landing on a stack: a short metallic clink
        t = np.arange(int(0.18 * SR)) / SR
        parts = [(3150, 1.0, 0.035), (4730, 0.6, 0.025), (6310, 0.45, 0.018), (8200, 0.25, 0.012)]
        y = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t / d) for f, a, d in parts)
        y += np.random.default_rng(9).standard_normal(len(t)) * np.exp(-t / 0.002) * 0.3
        y /= np.abs(y).max() + 1e-9
        _cache[name] = (np.stack([y, np.roll(y, 17)], 1), 0.001)
        return _cache[name]
    if name == "@tick":                                # a mechanical clock tick: a click plus a short ring at ~2.6 kHz
        t = np.arange(int(0.08 * SR)) / SR
        click = np.random.default_rng(5).standard_normal(len(t)) * np.exp(-t / 0.0015)
        ring = np.sin(2 * np.pi * 2600 * t) * np.exp(-t / 0.012) * 0.6 + np.sin(2 * np.pi * 4100 * t) * np.exp(-t / 0.006) * 0.3
        y = sosfilt(butter(2, 900, "high", fs=SR, output="sos"), click * 0.8 + ring); y /= np.abs(y).max() + 1e-9
        _cache[name] = (np.stack([y, y], 1), 0.001)
        return _cache[name]
    if name == "@bell":                                # a low bell strike for midnight (inharmonic partials, long decay)
        t = np.arange(int(3.2 * SR)) / SR; f0 = 130.8
        parts = [(0.5, 1.0, 2.6), (1.0, 1.0, 2.0), (1.19, 0.55, 1.5), (1.5, 0.45, 1.2), (2.0, 0.5, 1.0), (2.51, 0.3, 0.7), (3.0, 0.22, 0.5), (4.07, 0.15, 0.3)]
        y = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t / d) for r, a, d in parts) * (1 - np.exp(-t / 0.002))
        y /= np.abs(y).max() + 1e-9
        _cache[name] = (np.stack([y, np.roll(y, 53)], 1), 0.004)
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
    hook_cues()
    moves_cues()
    brand_cues()


def hook_cues():
    # ---- us_open (builder E's cue list): the breakdown, the silence, midnight on the drop
    cue(0.02, "woosh-5", -12, hp=250)                      # MOST TAX-SAVING already rising
    cue(0.45, "shine", -17)                                # sweep across DECEMBER 2026
    cue(0.58, "woosh-5", -13, hp=250)                      # MOVES EXPIRE ON lands
    cue(0.95, "shine", -17)                                # sweep across EXPIRE ON
    tears = [0.0, 0.6, 1.2, 1.467, 1.667, 1.833, 1.967, 2.1, 2.2, 2.3, 2.4, 2.467, 2.533, 2.6, 2.667, 2.733, 2.8, 2.867, 2.9]
    for k, t in enumerate(tears):
        cue(t, "@tear%d" % k, -9 - (3 if k < 3 else 0), pitch=(k % 4) * 0.7)   # every page rips off, faster and faster
    cue(1.22, "click-soft", -16)                           # US TAX YEAR 2026
    cue(3.000, "impact-bass-2", -8, hp=70)                 # the 31 punch
    cue(3.000, "sword-slash-3", -12, hp=300)
    cue(3.17, "shine", -12)                                # sweep across DEC 31
    cue(3.40, "woosh-3", -11, hp=200)                      # the head whips out, the calendar shrinks back
    cue(3.45, "bicycle-chain", None, abs=-30, len=0.35)    # the clock's ticks pop on, the hands spin to 11:59
    cue(3.600, "@tick", None, abs=-21)                     # tick... (the music is silent)
    cue(4.200, "@tick", None, abs=-21)                     # ...tick
    cue(3.60, "@thump", None, abs=-25)                     # a heartbeat under the ticks
    cue(4.20, "@thump", None, abs=-25)
    cue(4.25, "lowpass-woosh", None, abs=-26, rev=True, end=DROP)   # the suck into midnight
    cue(DROP, "@bell", -6)                                 # MIDNIGHT: the bell strikes...
    cue(DROP, "cinematic-electric-hit", -4, hp=60)         # ...with the drop
    cue(DROP, "sword-impact", -9, hp=120)                  # 5 MOVES slams
    cue(5.00, "woosh-5", -15, hp=300)                      # TO MAKE BEFORE MIDNIGHT rises
    cue(5.20, "shine", -13)                                # sweep across the 5
    cue(5.85, "woosh-2", -10, hp=180)                      # whip out (up)


def moves_cues():
    # ---- us_moves (builder F's cue list): five moves of 3.6 s on the beat
    cue(6.02, "woosh-5", -12, hp=250)                      # whip in from below (continuing the opener's whip)
    for S in (9.6, 13.2, 16.8, 20.4):
        cue(S - 0.02, "fast-swoosh", -10, hp=180)          # whip out / whip in, light-streak flash on the cut
    for S in (9.6, 13.2, 16.8, 20.4):
        cue(S, "@tick", -12)                               # the kicker clock's minute hand snaps a notch
    # move 1: MAX YOUR 401(k), $24,500
    cue(6.06, "counter", -13, len=0.55)                    # odometer roll
    for k in range(6):
        cue(6.16 + 0.08 * k, "@coin", -16, pitch=k * 0.8)  # coins stacking
    cue(6.60, "click", -8)                                 # $24,500 lands (sparks, flare)
    cue(6.60, "shine", -13)
    cue(7.20, "woosh-5", -16, hp=300)                      # label
    cue(7.80, "@coin", -12, pitch=3)                       # the 13th coin lands with a glint
    cue(7.82, "sparkle", -15)
    cue(8.40, "sparkle", -18)
    cue(9.20, "shine", -14)                                # sweep across the number
    # move 2: HARVEST YOUR LOSSES, $3,000
    cue(9.70, "beat-slowing", -17, hp=200, len=0.5)        # the falling chart line draws
    cue(10.20, "impact-bass-2", -10, hp=70)                # $3,000 drops in and lands (squash, dust)
    cue(10.20, "click", -10)
    cue(10.46, "pop", -17, pitch=-3)                       # its bounce
    cue(10.80, "woosh-5", -16, hp=300)                     # label
    cue(11.40, "woosh-5", -13, hp=300, pitch=5)            # the line turns up, rising
    cue(11.70, "ping", -12)                                # the arrowhead pops
    cue(12.00, "sparkle", -17)
    cue(12.80, "shine", -14)
    # move 3: GIVE BEFORE DEC 31, $1,000
    cue(13.77, "pop", -13, pitch=4)                        # the heart pops
    cue(13.80, "sword-impact", -8, hp=140)                 # $1,000 slams (shockwave, sparks, shake)
    cue(13.80, "impact-bass-1", -11, hp=80)
    cue(14.40, "woosh-5", -16, hp=300)                     # label
    cue(15.00, "@thump", -12)                              # the heart beats: lub...
    cue(15.20, "@thump", -14)                              # ...dub
    cue(15.60, "sparkle", -17)
    cue(16.40, "shine", -14)
    # move 4: PAY YOUR Q4 ESTIMATE, JAN 15
    cue(16.86, "pop", -14)                                 # calendar icon
    cue(17.20, "woosh-3", -13, hp=250)                     # JAN 15 flips in, hinged at the top
    cue(17.40, "click", -8)                                # ...and slams flat
    cue(18.00, "woosh-5", -16, hp=300)                     # label
    cue(18.42, "@tear7", -12)                              # the calendar page flips away
    cue(18.60, "ping", -12)                                # 15 pops with a glow
    cue(19.20, "sparkle", -16)
    cue(20.00, "shine", -14)
    # move 5: ACCOUNTS OUTSIDE THE US?, $10,000
    cue(20.60, "slow-woosh", -15, hp=250)                  # the globe spins in
    cue(20.44, "counter", -13, len=0.56)                   # roll; wheels land 20.76-21.00
    cue(21.00, "click", -8)                                # $10,000 lands, rim flash
    cue(21.00, "shine", -13)
    cue(21.60, "woosh-5", -16, hp=300)                     # label
    cue(22.05, "woosh-3", -15, hp=300)                     # the globe slides left
    cue(22.20, "pop", -13)                                 # the bank pops
    cue(22.80, "sparkle", -17)
    cue(23.60, "shine", -14)
    cue(23.79, "fast-swoosh", -9, hp=180)                  # final whip out, into the breakdown


def brand_cues():
    # ---- us_brand (builder G's cue list): the deadline, TaxWise, the CTA; a calm breakdown in the music
    cue(24.00, "pop", -14)                                 # calendar icon
    cue(24.06, "woosh-5", -13, hp=250)                     # APRIL 15 rises
    cue(24.10, "counter", -15, len=0.64)                   # 2027 odometer roll (digits land 24.54-24.74)
    cue(24.30, "woosh-3", -15, hp=300)                     # the calendar page tears off
    cue(24.60, "pop", -11)                                 # BONUS chip pops
    cue(24.72, "shine", -15)                               # sweep across BONUS
    cue(25.80, "shine", -13)                               # sweep across the date, chip pulse
    cue(26.20, "woosh-4", -13, hp=200)                     # the deadline card clears
    cue(26.30, "slow-woosh", -17, hp=300)                  # a comet draws the ring
    cue(26.45, "woosh-5", -13, hp=250)                     # T drops
    cue(26.55, "woosh-5", -14, hp=250, pitch=-2)           # W rises
    cue(27.00, "shine", -8)                                # the diamond pops: glint, streak, shockwave
    cue(27.00, "chime", -12)
    cue(27.00, "impact-bass-1", -16, hp=90)
    cue(27.30, "shine", -14)                               # big shine across the mark
    cue(27.55, "woosh-5", -16, hp=300, pitch=3)            # wordmark rises letter by letter
    cue(28.20, "cinematic-woosh", -12, hp=150)             # fly-up into the header, the card rises
    for k, t in enumerate([28.80, 29.40, 30.00, 30.60]):
        cue(t, "click-soft", -8)
        cue(t, "pop", -13, pitch=k)                        # each check climbs a semitone
    cue(30.72, "shine", -9)                                # flash-all
    cue(30.80, "woosh-3", -12, hp=200)                     # the card tips away
    cue(30.90, "sword-slash-3", -12, hp=250)               # DM US "TAX" pill slams in
    cue(30.90, "nextel", -12)                              # ...a message chirp
    cue(31.20, "click-soft", -16)                          # or visit twchartered.com
    cue(31.80, "woosh-5", -16, hp=400, pitch=4)            # the pill pulses, the plane "sends"
    cue(32.403, "cinematic-woosh", None, abs=-22, rev=True, end=DROP2)   # the inhale through the silence
    # ---- us_end: the logo explodes out of the point on the drop
    cue(DROP2, "cinematic-electric-hit", -2, hp=40)
    cue(DROP2, "sword-impact", -8, hp=120)
    cue(33.78, "shine", -11)                               # glint and streak on the diamond
    for k, t in enumerate([34.00, 34.05, 34.11]):
        cue(t, "click-soft", -16, pitch=k * 2)             # BANGALORE · CHENNAI · SINGAPORE
    cue(34.16, "pop", -17, pitch=7)                        # the pin
    cue(34.80, "shine", -15)                               # hairline flares
    cue(FINAL, "shine", -8)                                # big shine on the last 808 hit
    cue(FINAL, "chime", -15)
    cue(36.50, "chime", -18, pitch=5)                      # the share line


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
