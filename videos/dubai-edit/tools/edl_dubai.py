"""NIGHTS LIKE THIS: a 38.5 s vertical (1080x1920) aura edit of the Dubai trip, cut to The Kid LAROI's
"NIGHTS LIKE THIS" (tools/music_edit.py, tools/beats.json).

  tools/render.sh [--stills ..|--sheet t0 t1 fps]     (the mountain-edit compositor with this edit)

The music (reel seconds): pads, then a dead stop at 1.00; the beat and the vocal drop together at 1.711; a beat
every 0.84176 s (kick on 1, snare on 2 and 4), bars from 1.711; the pre-chorus at 21.91 ("I think about you and
nothing else" 22.76-24.44, "so if you would just come over" 25.00-26.12); the chorus at 28.65 ("It's nights like
this" 28.36-29.48); the last line "It's nights like this." 35.16-36.20, then the echo to 38.5.

The story: arriving over Dubai at night, a neon sign flickering on, the main character strobing past in the
silence -> the drop: the city at night, and the main character all over it -> the days (drives, the sea, the steps,
the mirror) -> golden hour slows everything down (the aura) -> the chorus: the Burj's lasers switch on with the
title -> the face, the neon dies, black.
"""
import functools
import json
import math
import os

import cv2
import numpy as np

import aura as A
import fx2
import gfx
import look
import media
from fx2 import speedmap
from media import FPS, H, W, frame_of, path

DURATION = 38.50
OUT = "renders/picture"
BEATS = json.load(open(os.path.join(media.ROOT, "tools/beats.json")))
DROP, Q = BEATS["drop"], BEATS["beat"]
PULSE = [b for b in BEATS["beats"] if b >= DROP - 1e-3]          # a small zoom pulse on every beat


def B(n):
    return DROP + Q * n


def snap(t):
    return frame_of(t) / FPS


def cut(n):
    """The frame boundary for beat n (fractions for the half beats)."""
    return snap(B(n))


look.LOOKS.update({
    # night city: inky blue-teal shadows, warm sodium highlights, neon saturated
    "night": dict(black=0.035, white=0.92, gamma=1.0, contrast=1.24, sat=1.14, vib=0.22,
                  shadow=(-0.022, 0.0, 0.045), high=(0.04, 0.012, -0.02)),
    # the Burj and its lasers: deeper and bluer
    "neon": dict(black=0.04, white=0.9, gamma=0.98, contrast=1.3, sat=1.22, vib=0.25,
                 shadow=(-0.03, -0.005, 0.06), high=(0.035, 0.01, -0.01)),
    # skin in daylight: soft contrast, warm and clean
    "skin": dict(black=0.022, white=0.96, gamma=1.03, contrast=1.14, sat=1.04, vib=0.1,
                 shadow=(-0.008, 0.0, 0.02), high=(0.03, 0.012, -0.014)),
    # golden hour
    "gold": dict(black=0.03, white=0.95, gamma=1.0, contrast=1.2, sat=1.1, vib=0.12,
                 shadow=(-0.004, -0.006, 0.022), high=(0.05, 0.02, -0.03)),
    # daytime city: crisp, a touch of teal-orange
    "day": dict(black=0.035, white=0.95, gamma=0.98, contrast=1.24, sat=1.06, vib=0.16,
                shadow=(-0.022, 0.0, 0.032), high=(0.035, 0.014, -0.02)),
    # warm bathroom light: take the yellow out of the walls, keep the skin
    "mirror": dict(black=0.03, white=0.95, gamma=1.0, contrast=1.18, sat=0.9, vib=0.1,
                   shadow=(-0.014, 0.0, 0.028), high=(0.02, 0.01, -0.012)),
})

SHOTS, SPECS = [], {}


def shot(sid, t0, t1, **kw):
    s = dict(id=sid, t0=t0, t1=t1, F0=frame_of(t0), F1=frame_of(t1), **kw)
    s.setdefault("layout", "full")
    s.setdefault("fx", [])
    SHOTS.append(s)
    SPECS[sid] = s
    return s


def sub(sid, parent, **kw):
    s = dict(id=sid, t0=parent["t0"], t1=parent["t1"], F0=parent["F0"], F1=parent["F1"], **kw)
    s.setdefault("fx", [])
    SPECS[sid] = s
    return sid


def freeze(t0, src0, at, hold=0.13, speed=1.0, after=None):
    """Play at `speed` from (t0, src0), hold the frame at `at` for `hold` seconds (a camera flash catching the
    pose), then carry on at `after` (default speed)."""
    after = speed if after is None else after
    return speedmap((t0, src0), [(t0, speed), (at - 0.01, speed), (at, 0.0), (at + hold - 0.01, 0.0),
                                 (at + hold, after), (at + 10, after)])


def behind(draw):
    """An overlay drawn behind the subject: draw(img, t) returns img with something lit on it; where the shot's matte
    says the subject is, the original pixels stay on top."""
    def fx(img, spec, t, f, m, R):
        out = draw(img, t)
        if out is img:
            return img
        if m is not None:
            mm = m[..., None]
            out = out * (1 - mm) + img * mm
        return out
    return fx


def slam_scale(t, t0, dur=0.1, frm=1.45):
    u = A.clamp((t - t0) / dur)
    return frm + (1 - frm) * (1 - (1 - u) ** 3)


def gain_at(seq, f, default=1.0):
    return seq.get(f, default)


def exposure(seq):
    """An overlay: per-frame exposure gains {frame: gain} (a light flickering); above 1 it flares."""
    def fx(img, spec, t, f, m, R):
        g = seq.get(f)
        if g is None:
            return img
        return A.burn(img, g, f) if g > 1 else img * g
    return fx


def leak(strength=0.35, seed=1, colors=((1.0, 0.45, 0.25), (1.0, 0.2, 0.45), (1.0, 0.78, 0.5)), t0=None, t1=None):
    def fx(img, spec, t, f, m, R):
        s = strength
        if t0 is not None:
            s *= A.clamp((t - t0) / 0.3)
        if t1 is not None:
            s *= A.clamp((t1 - t) / 0.3)
        return gfx.light_leak(img, t, s, seed, colors) if s > 0.01 else img
    return fx


def sparkle(area, n=6, seed=5, scale=0.4):
    def fx(img, spec, t, f, m, R):
        return A.twinkles(img, t, n, seed, area, scale)
    return fx


def city_glints(n=7, strength=0.32, thresh=0.82, seed=0):
    """An overlay: thin anamorphic streaks and small stars on the brightest lights of a night shot (a lens catching
    the city), shimmering a little."""
    def fx(img, spec, t, f, m, R):
        L = look.luma(img)
        small = cv2.resize(L, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
        pts, s2 = [], small.copy()
        for _ in range(n):
            y, x = np.unravel_index(np.argmax(s2), s2.shape)
            if s2[y, x] < thresh:
                break
            pts.append((x * 8 + 4.0, y * 8 + 4.0))
            s2[max(0, y - 9):y + 10, max(0, x - 9):x + 10] = 0
        if not pts:
            return img
        sh = strength * (0.85 + 0.15 * math.sin(t * 9 + seed))
        img = fx2.flares(img, pts, sh, (0.75, 0.85, 1.0), 300)
        for i, (x, y) in enumerate(pts[:3]):
            e = 0.5 + 0.5 * math.sin(t * (4 + i) + i * 2.1 + seed)
            img = gfx.add_star(img, x, y, 0.3 + 0.2 * e, 0.55 * e, (1.0, 0.95, 0.88), angle=10 * i)
        return img
    return fx


def beat_flicker(times, depth=0.55):
    """Soft light flickers on the given times: a dip and a bloom over three frames."""
    fs = {}
    for tt in times:
        f0 = frame_of(tt)
        fs.update({f0: 1.35, f0 + 1: 1.0 - depth, f0 + 2: 1.12})
    return exposure(fs)


# ============================================================================================ COLD OPEN (0 - 1.71)
# Arriving: Dubai at night through the plane window, in a cinematic strip. The picture flickers on like a tube light
# and a neon sign stutters to life under it. In the silence before the drop the main character's best moments
# strobe past, full frame, like a camera on burst; then black, and only the neon is left.

def fr(f):
    return f / FPS


OPEN_GAIN = {0: 0.0, 1: 0.0, 2: 2.0, 3: 0.12, 4: 0.0, 5: 1.5, 6: 0.45, 7: 1.15}
STRIP = (735, 1185)                                          # the 2.4:1 strip, mid-frame
O1 = shot("O1", 0.0, fr(30), layout="panels", look="night", panels=[], bg=(0.0, 0.0, 0.0), pre=[("exposure", 1.75)],
          overlays=[city_glints(6, 0.3, 0.55, seed=9), exposure(OPEN_GAIN)])
O1["panels"].append(sub("O1a", O1, clip="S27X", src=(0.05, 1.0), view=path([(0.0, 1440, 600, 2880), (1.0, 1500, 620, 2560)]),
                        aspect=W / (STRIP[1] - STRIP[0]), rect=(0, STRIP[0], W, STRIP[1]), appear=-1.0, style="pop"))

# the burst: (first frame, frames, clip, source s, view, look, exposure per frame); black frames between them
GLIMPSES = [(30, 3, "S20", 1.90, (450, 712, 540), "gold", (1.7, 1.15, 1.0)),          # golden-hour smile
            (34, 3, "S21X", 1.28, (1528, 816, 918), "skin", (1.6, 1.1, 1.0)),        # the smirk by the flag
            (38, 2, "S03", 0.10, (360, 640, 720), "night", (1.6, 1.0)),              # the dune, the ring light
            (41, 2, "S00B", 1.60, (2030, 816, 918), "mirror", (1.6, 1.0)),           # the pout
            (44, 1, "S12", 0.50, (360, 853, 480), "skin", (1.5,)),                    # the steps
            (46, 1, "S05", 0.45, (280, 700, 560), "skin", (1.5,))]                    # the lift
f_ = 30
for k, (f0, n, clip, s0, view, lk, gains) in enumerate(GLIMPSES):
    if f0 > f_:
        shot(f"OK{k}", fr(f_), fr(f0), layout="black", look=None)
    shot(f"OG{k}", fr(f0), fr(f0 + n), clip=clip, src=(s0, 1.0), view=view, look=lk,
         overlays=[exposure({f0 + i: g for i, g in enumerate(gains)})])
    f_ = f0 + n
shot("OW", fr(f_), fr(f_ + 1), layout="custom", look=None, draw=lambda spec, t, f, R: np.full((H, W, 3), 0.92, np.float32))
shot("OK9", fr(f_ + 1), cut(0), layout="black", look=None)

# ============================================================================================ DROP (1.71 - 5.90)

def dubai_text(img, t):
    s = slam_scale(t, cut(0), 0.1, 1.6)
    a = A.clamp((t - cut(0)) / 0.04 + 0.2) * A.clamp((cut(1) + 0.05 - t) / 0.08)
    return A.neon(img, "DUBAI", 540, 880, a, A.F_ANTON, int(330 * s), (1.0, 0.85, 0.7), 0.06, 0.55)


shot("D1", cut(0), cut(1), clip="S11", src=(0.05, 1.0), view=(360, 640, 720), look="neon", matte="luma",
     fx=[("zoomo", cut(0), cut(0) + 0.5, 1.32, 1.0, 3.0), ("shake", cut(0), 22, 0.5, 2)],
     overlays=[behind(dubai_text)])

D2_VIEW = path([(cut(1), 1700, 816, 918), (cut(1) + 0.35, 1860, 816, 918), (cut(2), 2020, 816, 918)])
shot("D2", cut(1), cut(2), clip="S00B", src=(0.2, 1.0), view=D2_VIEW, look="mirror",
     fx=[("punch", cut(1), 0.05, 0.3)], overlays=[sparkle((200, 300, 1000, 1100), 6, 11, 0.4)], tx=A.tx_flick())

shot("D3", cut(2), cut(3), clip="S02", src=(0.5, 1.0), view=(360, 640, 720), look="night", overlays=[city_glints(seed=1)],
     fx=[("zoom", cut(2), cut(3), 1.0, 1.12)], tx=dict(kind="push", d=0.1, e=0.1, dir=-1, axis="y", blur=0.25))

D4_SRC = speedmap((cut(3), 0.3), [(cut(3), 1.0), (4.40, 1.0), (4.50, 0.28), (5.45, 0.28), (5.80, 1.5), (cut(5), 1.5)])


PASSION_SIZE = int(960 / (sum(gfx.font(A.F_ANTON, 100).getlength(c) for c in "PASSION") / 100 + 0.08 * 6))


def passion_text(img, t):
    """The lyric, sung right here: PASSION rises behind the main character on the dune as time slows."""
    if not (4.44 <= t < cut(5)):
        return img
    s = slam_scale(t, 4.44, 0.12, 1.7) * (1 + 0.04 * (t - 4.44))           # slams in, then keeps growing
    a = A.clamp((t - 4.44) / 0.05 + 0.2) * A.clamp((cut(5) - t) / 0.12)
    return A.neon(img, "PASSION", 540, 930, a, A.F_ANTON, int(PASSION_SIZE * s), A.GOLD, 0.08, 0.6)


shot("D4", cut(3), cut(5), clip="S03", src=D4_SRC, interp="flow", view=(360, 640, 720), look="night", matte="human",
     fx=[("zoom", 4.45, cut(5), 1.0, 1.1), ("punch", 4.44, 0.05, 0.35)],
     overlays=[behind(passion_text), A.aura(A.GOLD, 0.8, 0.22, 0.6, t0=4.40)], tx=A.tx_flick(A.FLICK_HARD, 4))

# ============================================================================================ VERSE (5.90 - 21.91)

shot("V1", cut(5), cut(6), clip="S06", src=(0.15, 1.0), view=(360, 640, 720), look="night", overlays=[city_glints(5, 0.28, seed=2)],
     fx=[("zoom", cut(5), cut(6), 1.05, 1.15)], tx=dict(kind="fn", d=0.1, e=0.1, fn=A.zoom_through))

V2_FLICK = {frame_of(7.18): 0.25, frame_of(7.18) + 1: 1.3, frame_of(7.18) + 3: 0.6}           # the lift's lights blink
shot("V2", cut(6), cut(7), clip="S05", src=(0.0, 1.0), view=(280, 700, 560), look="skin",
     fx=[("punch", cut(6), 0.04, 0.3)], overlays=[exposure(V2_FLICK)], tx=A.tx_flick())

shot("V3", cut(7), cut(7.5), clip="S04", src=(0.1, 1.0), view=(360, 640, 720), look="night", fx=[("punch", cut(7), 0.06, 0.3)],
     overlays=[city_glints(seed=3)])
shot("V4", cut(7.5), cut(8), clip="S18", src=(0.25, 1.0), view=(360, 480, 540), look="night", fx=[("punch", cut(7.5), 0.05, 0.3)],
     overlays=[city_glints(seed=4)])

shot("V5", cut(8), cut(10), clip="S12", src=freeze(cut(8), 0.0, snap(B(9))), view=path([(cut(8), 360, 640, 720), (cut(10), 370, 747, 600)]),
     look="skin", matte="human", fx=[("punch", snap(B(9)), 0.06, 0.35)],
     overlays=[A.aura(A.WARM, 0.7, 0.18, 0.5)], tx=dict(kind="flash", d=0.067, e=0.2))

shot("V6", cut(10), cut(10.5), clip="S10", src=(0.0, 1.4), view=(360, 640, 720), look="day", fx=[("rumble", cut(10), cut(10.5), 6)],
     tx=dict(kind="push", d=0.1, e=0.1, dir=-1, blur=0.28))
shot("V7", cut(10.5), cut(11), clip="S07", src=(0.5, 1.5), view=(360, 640, 720), look="day",
     tx=dict(kind="push", d=0.1, e=0.1, dir=-1, blur=0.28))
shot("V8", cut(11), cut(12), clip="S08", src=(0.15, 1.0), view=(290, 790, 540), look="skin",
     fx=[("punch", 11.08, 0.04, 0.3)], tx=dict(kind="push", d=0.1, e=0.1, dir=-1, blur=0.28))

shot("V9", cut(12), cut(14), clip="S00C", src=freeze(cut(12), 0.1, snap(B(13)), 0.13, 1.0, 0.8),
     view=path([(cut(12), 1690, 816, 918), (cut(14), 1690, 816, 830)]), look="mirror", matte="human",
     fx=[("punch", snap(B(13)), 0.06, 0.35)], overlays=[A.aura((1.0, 0.55, 0.75), 0.75, 0.2, 0.5)], tx=A.tx_flick())

shot("V10", cut(14), cut(15), clip="S15", src=(0.1, 1.0), view=(360, 640, 720), look="gold",
     fx=[("zoom", cut(14), cut(15), 1.0, 1.1)], tx=dict(kind="light", d=0.1, e=0.1))

shot("V11", cut(15), cut(16), clip="S14X", src=(0.0, 1.0), view=(1552, 1088, 1224), look="mirror",
     fx=[("punch", cut(15), 0.04, 0.3)], tx=A.tx_flick())

# the triptych: the sea, the mirror, the marina, landing on the half beats
V12 = shot("V12", cut(16), cut(18), layout="panels", look="skin", panels=[], bg=(0.0, 0.0, 0.0))
for i, (clip, s0, view, appear, style) in enumerate([("S01", 0.2, (360, 204, 688), cut(16), "slide_down"),
                                                     ("S00", 0.85, (345, 204, 688), cut(16.5), "pop"),
                                                     ("S16", 0.3, (360, 300, 720), cut(17), "slide_up")]):
    y0, y1 = i * 642, i * 642 + 636
    V12["panels"].append(sub(f"V12{'abc'[i]}", V12, clip=clip, src=(lambda t, s0=s0, a=appear: s0 + max(0.0, t - a)),
                             view=view, aspect=W / (y1 - y0), rect=(0, y0, W, y1), appear=appear, style=style, anim=0.14))

shot("V13", cut(18), cut(19), clip="S24", src=(0.5, 1.6), view=(360, 640, 720), look="day",
     tx=dict(kind="push", d=0.1, e=0.1, dir=-1, blur=0.28))
shot("V14", cut(19), cut(20), clip="S23", src=(0.6, 1.5), view=(360, 640, 720), look="day",
     tx=dict(kind="push", d=0.1, e=0.1, dir=-1, blur=0.28))
shot("V15", cut(20), cut(22), clip="S26", src=(0.2, 1.0), view=path([(cut(20), 360, 640, 720, 0.0), (cut(22), 360, 640, 720, 2.5)]),
     look="day", fx=[("zoom", cut(20), cut(22), 1.06, 1.22)], tx=dict(kind="fn", d=0.1, e=0.1, fn=A.zoom_through))
shot("V16", cut(22), cut(23), clip="S17", src=(0.1, 1.0), view=(360, 482, 542), look="day",
     fx=[("zoom", cut(22), cut(23), 1.0, 1.08)], tx=A.tx_flick())


def palm_stars(img, spec, t, f, m, R):
    """Star glints on the brightest lights in the palm trees, twinkling."""
    L = cv2.GaussianBlur(look.luma(img), (0, 0), 3)
    small = cv2.resize(L, (W // 8, H // 8), interpolation=cv2.INTER_AREA)
    pts = []
    s2 = small.copy()
    for _ in range(9):
        y, x = np.unravel_index(np.argmax(s2), s2.shape)
        if s2[y, x] < 0.45:
            break
        pts.append((x * 8 + 4, y * 8 + 4, float(s2[y, x])))
        s2[max(0, y - 6):y + 7, max(0, x - 6):x + 7] = 0
    for i, (x, y, v) in enumerate(pts):
        e = 0.5 + 0.5 * math.sin(t * (5 + i) + i * 1.7)
        img = gfx.add_star(img, x, y, 0.28 + 0.25 * e, 0.9 * e * min(1.0, v * 1.4), (1.0, 0.92, 0.75), angle=15 * i)
    return img


shot("V17", cut(23), cut(24), clip="S22", src=(3.15, 0.75), view=(360, 582, 655), look="night", pre=[("exposure", 1.8)],
     fx=[("zoom", cut(23), cut(24), 1.0, 1.06)], overlays=[palm_stars], tx=dict(kind="dissolve", d=0.067, e=0.067))

# ============================================================================================ PRE-CHORUS (21.91 - 28.65)
# Golden hour: everything slows, the aura glows gold, the sun flares, the lyrics float up.

SUN = os.path.join(media.ROOT, "renders/cache/track/sun.json")


@functools.lru_cache(maxsize=1)
def sun_track():
    if os.path.exists(SUN):
        return json.load(open(SUN))
    fr, ts = media.decode("S20", 0.0, 2.7)
    out = []
    for im, s in zip(fr, ts):
        g = cv2.GaussianBlur(cv2.cvtColor(im[:480], cv2.COLOR_RGB2GRAY).astype(np.float32), (0, 0), 6)
        y, x = np.unravel_index(np.argmax(g), g.shape)
        out.append((float(s), float(x), float(y)))
    os.makedirs(os.path.dirname(SUN), exist_ok=True)
    json.dump(out, open(SUN, "w"))
    return out


def sun_at(s):
    tr = sun_track()
    ts = [p[0] for p in tr]
    return float(np.interp(s, ts, [p[1] for p in tr])), float(np.interp(s, ts, [p[2] for p in tr]))


def sun_flare(img, spec, t, f, m, R):
    sx, sy = sun_at(R.src_of(spec, t))
    x, y = R.to_out(spec, t, sx, sy)
    s = 0.55 + 0.15 * math.sin(t * 2.1)
    img = fx2.flares(img, [(x, y)], s, (1.0, 0.62, 0.32), 520)
    return gfx.add_star(img, x, y, 1.1 + 0.1 * math.sin(t * 3), 0.55, (1.0, 0.85, 0.6), angle=8 * t)


P1_SRC = speedmap((cut(24), 0.05), [(cut(24), 0.72), (cut(28), 0.66)])
shot("P1", cut(24), cut(28), clip="S20", src=P1_SRC, interp="flow",
     view=path([(cut(24), 375, 650, 720), (cut(28), 440, 735, 560)]), look="gold", matte="human",
     overlays=[A.aura(A.GOLD, 0.8, 0.16, 0.4), sun_flare, leak(0.17, 9, ((1.0, 0.55, 0.2), (1.0, 0.3, 0.35), (1.0, 0.85, 0.55))),
               beat_flicker([B(25), B(27)], 0.35)],
     tx=dict(kind="luma", d=0.2, e=0.2, soft=0.14, bloom=0.7))

P2_SRC = speedmap((cut(28), 1.0), [(cut(28), 0.4), (cut(30), 0.4)])
WINK = cut(28) + 0.5 / 0.4                                   # the wink (source 1.5)


def p2_sparks(img, spec, t, f, m, R):
    img = A.twinkles(img, t, 7, 21, (120, 200, 960, 1100), 0.42)
    x, y = R.to_out(spec, t, 1490, 590)
    return A.sparkle_burst(img, t, WINK, x, y, 9, 230, 23, 0.8)


shot("P2", cut(28), cut(30), clip="S21X", src=P2_SRC, interp="flow",
     view=path([(cut(28), 1520, 816, 918), (cut(30), 1530, 790, 860)]), look="skin", matte="human",
     overlays=[A.aura((1.0, 0.6, 0.72), 0.6, 0.12, 0.35), p2_sparks, leak(0.12, 13)],
     tx=dict(kind="light", d=0.13, e=0.13))

P3_SRC = speedmap((cut(30), 2.15), [(cut(30), 0.45), (27.8, 0.6), (cut(32), 1.2)])
shot("P3", cut(30), cut(32), clip="S21X", src=P3_SRC, interp="flow", view=(1500, 816, 918), look="skin",
     fx=[("zoomi", cut(31), cut(32), 1.0, 1.12, 2.0)], tx=A.tx_flick())

# ============================================================================================ CHORUS (28.65 - 36.22)

def _width(w, size, tracking=0.08):
    f = gfx.font(A.F_ANTON, size)
    return sum(f.getlength(c) for c in w) + tracking * size * (len(w) - 1)


# NIGHTS high up behind the spire; LIKE and THIS either side of the tower further down (it stands in the gap)
TITLE = [("NIGHTS", 28.76, 572, 470, 260), ("LIKE", 29.16, 440 - _width("LIKE", 200) / 2, 715, 200),
         ("THIS", 29.48, 676 + _width("THIS", 200) / 2, 715, 200)]


def title_text(img, t):
    for i, (w, t_in, x, y, size) in enumerate(TITLE):
        if t < t_in:
            continue
        s = slam_scale(t, t_in, 0.1, 1.5)
        a = A.neon_level(t, t_in, 40 + i, 0.18) * A.clamp((cut(34) + 0.03 - t) / 0.1)
        img = A.neon(img, w, x, y, a, A.F_ANTON, int(size * s), A.PINK, 0.08, 1.0)
    return img


shot("K1", cut(32), cut(34), clip="S11", src=(0.80, 1.0), view=(380, 640, 720), look="neon", matte="luma",
     fx=[("zoom", cut(32), cut(34), 1.06, 1.12), ("shake", cut(32), 18, 0.5, 5)], overlays=[behind(title_text)],
     tx=dict(kind="flash", d=0.067, e=0.3))

shot("K2", cut(34), cut(35), clip="S03", src=(1.55, 1.0), view=(360, 640, 720), look="night", matte="human",
     fx=[("punch", cut(34), 0.05, 0.3)], overlays=[A.aura(A.GOLD, 0.75, 0.2, 0.5)], tx=A.tx_flick())
shot("K3", cut(35), cut(35.5), clip="S05", src=(0.85, 1.0), view=(280, 700, 560), look="skin",
     fx=[("punch", cut(35), 0.05, 0.3)], tx=dict(kind="push", d=0.1, e=0.1, dir=1, blur=0.28))
shot("K3b", cut(35.5), cut(36), clip="S06", src=(0.85, 0.9), view=(360, 640, 720), look="night", overlays=[city_glints(5, 0.28, seed=5)],
     fx=[("zoom", cut(35.5), cut(36), 1.15, 1.25)])
shot("K4", cut(36), cut(37), clip="S12", src=(1.0, 1.0), view=(395, 906, 420), look="skin",
     fx=[("punch", cut(36), 0.06, 0.3)], tx=dict(kind="flash", d=0.067, e=0.2))
shot("K5", cut(37), cut(37.5), clip="S04", src=(0.45, 1.0), view=(360, 640, 720), look="night", overlays=[city_glints(seed=6)],
     fx=[("punch", cut(37), 0.06, 0.3)], tx=A.tx_flick(A.FLICK_SOFT, 1))
shot("K5b", cut(37.5), cut(38), clip="S18", src=(0.6, 1.0), view=(360, 480, 540), look="night", fx=[("punch", cut(37.5), 0.05, 0.3)],
     overlays=[city_glints(seed=7)])
shot("K6", cut(38), cut(39), clip="S00C", src=(1.3, 1.0), view=(1700, 816, 860), look="mirror", matte="human",
     overlays=[A.aura((1.0, 0.55, 0.75), 0.7, 0.2, 0.5)], tx=dict(kind="push", d=0.1, e=0.1, dir=-1, axis="y", blur=0.25))
shot("K7", cut(39), cut(40), clip="S20", src=(1.55, 1.0), view=(455, 720, 480), look="gold",
     overlays=[leak(0.15, 17, ((1.0, 0.55, 0.2), (1.0, 0.3, 0.35), (1.0, 0.85, 0.55)))], tx=dict(kind="light", d=0.1, e=0.1))

# ============================================================================================ OUTRO (35.38 - 38.5)
# Back to the face: "It's nights like this." The neon relights word by word, the picture slows to almost nothing,
# the neon dies, the picture flickers out to black (and the reel loops onto the same face).

END_GAIN = {}
for k, g in enumerate([1.0, 0.35, 1.25, 1.0, 0.0, 1.5, 0.6, 0.0, 0.0, 1.3, 0.2, 0.0, 0.0, 0.0, 1.6, 0.0]):
    END_GAIN[frame_of(37.80) + k] = g
for f_ in range(frame_of(37.80) + 16, int(DURATION * FPS) + 1):
    END_GAIN[f_] = 0.0

O_SRC = speedmap((cut(40), 0.42), [(cut(40), 0.3), (36.1, 0.22), (36.3, 0.1), (DURATION, 0.08)])
shot("Z1", cut(40), DURATION, clip="S21X", src=O_SRC, interp="flow",
     view=path([(cut(40), 1704, 816, 918), (DURATION, 1665, 780, 780)]), look="skin", matte="human",
     overlays=[A.aura((1.0, 0.72, 0.62), 0.65, 0.14, 0.35), leak(0.16, 3), sparkle((300, 250, 1000, 1000), 7, 7, 0.38),
               exposure(END_GAIN)],
     tx=A.tx_flick(A.FLICK_SOFT, 1))

# ============================================================================================ the cut list

SHOTS.sort(key=lambda s: s["F0"])
for a, b in zip(SHOTS, SHOTS[1:]):
    assert a["F1"] == b["F0"], (a["id"], a["F1"], b["id"], b["F0"])
for i, s in enumerate(SHOTS):
    tx = s.get("tx")
    if tx and i:
        s["_pre"] = int(round(tx.get("d", 0) * FPS)) + 1
        SHOTS[i - 1]["_post"] = int(round(tx.get("e", 0) * FPS)) + 1
for s in SHOTS:                                  # panels decode the same extra frames as their shot
    for pk in s.get("panels", []):
        SPECS[pk]["_pre"], SPECS[pk]["_post"] = s.get("_pre", 0), s.get("_post", 0)

# ============================================================================================ across the cuts

NEON = [("nights", 300, 0.45, 35.48), ("like", 620, 0.62, 35.88), ("this", 850, 0.74, 36.20)]
NEON_Y = 1330
CAPTIONS = [([(22.76, "i"), (23.00, "think"), (23.24, "about"), (23.56, "you")], 1250, 25.0),
            ([(23.88, "and"), (24.12, "nothing"), (24.44, "else")], 1345, 25.0),
            ([(25.00, "so"), (25.24, "if"), (25.40, "you"), (25.56, "would")], 1250, 26.90),
            ([(25.80, "just"), (25.96, "come"), (26.12, "over")], 1345, 26.90)]
TAGS = [(0.30, 1.0, "DUBAI, UAE", "25.2048° N   55.2708° E", 560),                    # arriving
        (cut(5) + 0.03, cut(6) - 0.02, "MUSEUM OF THE FUTURE", "25.2192° N   55.2818° E", 300),
        (cut(19) + 0.03, cut(20) - 0.02, "ATLANTIS THE PALM", "25.1304° N   55.1171° E", 300),
        (cut(20) + 0.12, cut(22) - 0.04, "BURJ KHALIFA", "25.1972° N   55.2744° E", 300),
        (cut(22) + 0.03, cut(23) - 0.02, "THE DUBAI MALL", "25.1985° N   55.2796° E", 300)]


def neon_words(img, t):
    """The sign: "nights like this" in a pink script tube. The open lights it all at once; the end relights it word
    by word on the lyric and lets it die with the picture."""
    for i, (w, x, _, t_end) in enumerate(NEON):
        if t < 5.0:
            a = A.neon_level(t, 0.45, 7 + i, 0.5) * A.clamp((cut(0) - t) * FPS)
        elif t >= 35.0:
            a = A.neon_level(t, t_end, 17 + i, 0.22, t_off=37.75 + 0.07 * i, off_dur=0.45)
        else:
            a = 0.0
        if a > 0:
            img = A.neon(img, w, x, NEON_Y + (14 if w == "like" else 0), a, A.F_SCRIPT, 165, A.PINK, 0.0, 1.0)
    return img


def hud(img, t, f, spec, R):
    # the strobe building into the chorus, and the white frames right before it
    if cut(31) <= t < cut(32):
        g = A.strobe_gain(t, cut(31), cut(32) - 2 / FPS, 5.0, 15.0, 0.8)
        img = A.burn(img, g, f) if g > 1 else img * g
        if t >= cut(32) - 2 / FPS:
            img = img * 0.15 + 0.85
    ov = None
    for words, y, until in CAPTIONS:
        if words[0][0] <= t < until:
            ov = gfx.blank() if ov is None else ov
            k = 0.32 * A.clamp((t - words[0][0] + 0.1) / 0.3) * A.clamp((until - t) / 0.35)
            img = A.shade_band(img, y - 70, y + 60, k)
            A.caption(ov, t, words, y, 78, A.F_PLAYB, (1.0, 0.97, 0.94), until)
    for t0, t1, title, sub_, y in TAGS:
        if t0 <= t < t1:
            ov = gfx.blank() if ov is None else ov
            A.loc_tag(ov, t, t0, title, sub_, 86, y, t1)
    if ov is not None:
        img = gfx.over(img, ov)
    return neon_words(img, t)


GLOBAL = dict(
    flashes=[(cut(0), 0.32, 0.95), (4.44, 0.16, 0.4), (snap(B(9)), 0.28, 0.85), (snap(B(13)), 0.28, 0.85),
             (cut(16), 0.14, 0.45), (cut(32), 0.45, 1.0), (cut(36), 0.18, 0.55), (36.2, 0.35, 0.5, (1.0, 0.86, 0.92))],
    inverts=[],
    glitches=[(cut(7), cut(7) + 2 / FPS, 0.8), (cut(35.5), cut(35.5) + 2 / FPS, 0.7), (cut(37.5), cut(37.5) + 2 / FPS, 0.6)],
    hits=[(cut(0), 1.3, 0.4), (cut(1), 0.6), (cut(3), 0.7), (4.44, 0.9, 0.4), (cut(5), 0.7), (cut(8), 0.6),
          (cut(12), 0.7), (cut(16), 0.8), (cut(20), 0.6), (cut(32), 1.5, 0.45), (cut(34), 0.7), (cut(36), 0.9),
          (cut(38), 0.7), (cut(40), 0.6)],
    shocks=[(cut(0), 0.55, (600, 880), 45.0), (cut(32), 0.6, (600, 640), 50.0)],
    crt=[],
    hud=hud,
    halation=lambda t: 0.16 if 21.9 <= t < 28.65 else (0.15 if t < cut(0) or t >= cut(40) else 0.12),
    vignette=lambda t: 0.26 if t < cut(0) or t >= cut(40) else 0.2,
    grain=lambda t: 0.016,
    bars=lambda t: 0.0,
    fade=lambda t: 1.0,
)
