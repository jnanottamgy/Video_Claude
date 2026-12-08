"""Ajji's birthday: a 28.8 s vertical edit (1080x1920) of the family singing her Happy Birthday while she cuts
the cake, with the graphics bouncing along to the song.

  tools/render.sh ...   (runs the mountain-edit compositor with this edit, vertical, into renders/picture/)

The song (from the clip's own audio; word onsets measured):
  L1 2.04 HAPPY / 3.20 BIRTHDAY / 4.12 TO / 4.85 YOU
  L2 6.57 HAPPY / 7.08 BIRTHDAY / 8.11 TO / 8.50 YOU
  L3 9.82 HAPPY / 10.29 BIRTHDAY / 11.20 dear / 11.68 AJJI (held to 12.9)
  L4 13.43 HAPPY / 14.08 BIRTHDAY / 15.04 TO / 15.36 YOU (held to 16.2)
  then chatter; the grandson's selfie "Woo!" at 21.5 in the clip.
"""
import functools
import math
import os

import cv2
import numpy as np

import gfx
import look
import media
import party as P
from fx2 import speedmap
from media import FPS, H, W, frame_of

DURATION = 29.60
OUT = "renders/picture"
CLIP = "0660"
TRACK = os.path.join(media.ROOT, "renders/cache/track/face.json")

look.LOOKS["happy"] = dict(black=-0.02, white=0.94, gamma=1.06, contrast=1.12, sat=1.22, vib=0.12,
                           shadow=(-0.01, 0.0, 0.02), high=(0.035, 0.015, -0.02))


def snap(t):
    return frame_of(t) / FPS


SHOTS, SPECS = [], {}


def shot(sid, t0, t1, **kw):
    s = dict(id=sid, t0=t0, t1=t1, F0=frame_of(t0), F1=frame_of(t1), **kw)
    s.setdefault("layout", "full")
    s.setdefault("fx", [])
    SHOTS.append(s)
    SPECS[sid] = s
    return s


def new_layers():
    return gfx.blank(), np.zeros((H, W, 4), np.uint8)


def merge(img, ov, ov8=None):
    if ov8 is not None and ov8.any():
        img = gfx.over(img, ov8.astype(np.float32) / 255)
    return gfx.over(img, ov)


def crown(ov, track, s, t, t_in, size_k=0.95):
    """The crown drops onto her head at t_in, bounces, then rides her head (face track)."""
    if t < t_in:
        return None
    fc = P.face_at(track, s)
    if fc is None:
        return None
    cx, cy, sz = fc
    spr = P.emoji("👑", 150)
    sc = sz * size_k / spr.shape[1]
    ty = cy - sz * 0.62 - spr.shape[0] * sc * 0.42
    drop = 1 - P.pop(t, t_in, 6.0, 11.0)
    y = ty - drop * 700
    gfx.place(ov, spr, cx + sz * 0.02, y, sc, 1.0, 0, angle=-6 + 4 * math.sin(t * 2.2) + P.wobble(t, t_in + 0.25, 10))
    return cx, ty


# =========================================================================================== B01: the song

L1 = [(2.04, "HAPPY", P.PINK, P.WHITE, 520, 1440), (3.20, "BIRTHDAY", P.YELLOW, P.INK, 540, 1600),
      (4.12, "TO", P.CYAN, P.WHITE, 300, 1770), (4.85, "YOU!", P.LILAC, P.WHITE, 680, 1770)]
L2 = [(6.57, "HAPPY", P.PINK), (7.08, "BIRTHDAY", P.CYAN), (8.11, "TO YOU", P.LILAC)]
L4 = [(13.43, "HAPPY", P.YELLOW, P.INK, 520, 1450), (14.08, "BIRTHDAY", P.PINK, P.WHITE, 540, 1610),
      (15.04, "TO", P.MINT, P.INK, 270, 1780), (15.36, "YOU!!", P.CYAN, P.WHITE, 690, 1780)]
TITLE = "HAPPY BIRTHDAY"


def letters(ov, t, t0, text, y, size, colors, font=None, step=0.05, spacing=0.02, until=None):
    """A word whose letters bounce in one by one (each its own sticker and colour)."""
    font = font or P.F_COMIC
    sprs = [P.sticker_text(c, font, size, colors[i % len(colors)], P.WHITE if colors[i % len(colors)] != P.WHITE else P.PINK)
            for i, c in enumerate(text)]
    widths = [s.shape[1] * 0.78 if c != " " else size * 0.35 for s, c in zip(sprs, text)]
    total = sum(widths)
    x = W / 2 - total / 2
    for i, (s, c) in enumerate(zip(sprs, text)):
        if c != " ":
            P.word_pop(ov, t, t0 + i * step, s, x + widths[i] / 2, y + 6 * math.sin(t * 6 + i), 1.0, until,
                       angle=4 * math.sin(i * 1.7), from_y=-120)
        x += widths[i]


def b01_gfx(img, spec, t, f, m, R):
    tr = P.face_track(TRACK)
    ov, ov8 = new_layers()
    # balloons drifting up through the whole song (behind the words)
    P.balloons(ov, t, 0.15, 1.6, n=4, seed=5)
    P.balloons(ov, t, 6.4, 7.6, n=3, seed=8)
    P.balloons(ov, t, 13.4, 14.6, n=3, seed=12)
    img = merge(img, ov)
    ov, ov8 = new_layers()
    # the intro: confetti falling in from the top, the title bouncing in, gone as the singing starts
    P.confetti(ov8, t, 0.0, (W * 0.3, -40), math.pi / 2, 0.9, (300, 900), 110, 21, 3.5, 900, 1.4)
    P.confetti(ov8, t, 0.08, (W * 0.7, -40), math.pi / 2, 0.9, (300, 900), 110, 22, 3.5, 900, 1.4)
    P.word_pop(ov, t, 0.15, P.sticker_text("IT'S", P.F_ROUND, 96, P.WHITE, P.PINK), 540, 250, 1.0, 1.95)
    P.word_pop(ov, t, 0.32, P.sticker_text("AJJI'S", P.F_COMIC, 190, P.YELLOW, P.INK), 540, 420, 1.0, 1.95, angle=-3)
    P.word_pop(ov, t, 0.5, P.sticker_text("BIRTHDAY!", P.F_COMIC, 160, P.PINK, P.WHITE), 540, 600, 1.0, 1.95, angle=2)
    P.word_pop(ov, t, 0.75, P.emoji("🎂", 210), 540, 1560, 1.0, 1.95)
    P.word_pop(ov, t, 0.9, P.emoji("🎉", 150), 200, 1430, 1.0, 1.95, angle=-12)
    P.word_pop(ov, t, 1.0, P.emoji("🥳", 150), 880, 1430, 1.0, 1.95, angle=12)
    # L1: karaoke words along the bottom
    for (t0, w_, fill, stroke, x, y) in L1:
        P.word_pop(ov, t, t0, P.sticker_text(w_, P.F_COMIC, 170, fill, stroke), x, y, 1.0, 5.95, angle=-3 + 6 * (x > 540))
    # L2: the crown lands on her head on HAPPY; the words arrive as pills from the sides
    hd = crown(ov, tr, t, t, 6.57)
    for i, (t0, w_, col) in enumerate(L2):
        if 6.1 <= t < 9.3:
            dx = (1 - P.ease_out((t - t0) / 0.3)) * (700 if i % 2 else -700)
            P.pill(ov, w_, 540 + dx, 1440 + i * 165, t, t0, col, 98, 9.3, P.F_COMIC)
    # L3: BIRTHDAY QUEEN tag with an arrow at her, then "dear AJJI" with hearts bursting out
    fc = P.face_at(tr, t)
    if fc is not None and 9.82 <= t < 12.95:
        P.pill(ov, "BIRTHDAY QUEEN", 330, 250, t, 9.82, P.PINK, 58, 12.95)
        P.doodle_arrow(ov8, (420, 320), (fc[0] - fc[2] * 0.55, fc[1] - fc[2] * 0.4), t, 10.0, P.WHITE)
    if 11.68 <= t < 12.95:
        P.hearts_rise(ov, t, 11.68, 11.9, 16, 31, origin=(540, 1600), spread=(-math.pi * 0.95, -math.pi * 0.05))
    P.word_pop(ov, t, 11.2, P.sticker_text("dear", P.F_SCRIPT, 130, P.WHITE, P.PINK, None, 0.3, 0.0), 540, 1400, 1.0, 12.95)
    P.word_pop(ov, t, 11.68, P.sticker_text("AJJI", P.F_ROUND, 300, P.PINK, P.WHITE), 540, 1610, 1.0, 12.95)
    if fc is not None:
        P.word_pop(ov, t, 11.75, P.emoji("💖", 130), fc[0] - fc[2] * 1.15, fc[1] - fc[2] * 0.1, 1.0, 12.95, angle=-14)
        P.word_pop(ov, t, 11.85, P.emoji("💖", 110), fc[0] + fc[2] * 1.15, fc[1] + fc[2] * 0.2, 1.0, 12.95, angle=14)
    # L4: the last line, then the confetti cannons on the final YOU
    for (t0, w_, fill, stroke, x, y) in L4:
        P.word_pop(ov, t, t0, P.sticker_text(w_, P.F_COMIC, 170 if w_ != "YOU!!" else 200, fill, stroke), x, y, 1.0, 16.3,
                   angle=3 - 6 * (x > 540))
    P.confetti(ov8, t, 15.36, (20, H - 40), -1.05, 0.38, (1900, 3200), 220, 41, 3.2, 1500, 1.5)
    P.confetti(ov8, t, 15.36, (W - 20, H - 40), -math.pi + 1.05, 0.38, (1900, 3200), 220, 42, 3.2, 1500, 1.5)
    P.word_pop(ov, t, 15.36, P.emoji("🎉", 190), 130, H - 170, 1.0, None, angle=-20)
    P.word_pop(ov, t, 15.40, P.emoji("🎉", 190), W - 130, H - 170, 1.0, None, angle=20)
    # the title assembles over her once the song is sung
    letters(ov, t, 15.9, "HAPPY", 190, 150, (P.PINK, P.YELLOW, P.CYAN, P.LILAC, P.MINT))
    letters(ov, t, 16.15, "BIRTHDAY", 350, 130, (P.YELLOW, P.CYAN, P.PINK, P.MINT, P.LILAC, P.ORANGE))
    P.word_pop(ov, t, 16.45, P.sticker_text("AJJI!", P.F_ROUND, 210, P.PINK, P.WHITE), 540, 1560, 1.0)
    P.confetti_rain(ov8, t, 16.0, 18.0, 60, 51)
    img = merge(img, ov, ov8)
    # sparkles last, over everything
    if hd is not None:
        img = P.sparkle_burst(img, t, 6.72, hd[0], hd[1], 9, 170, 61, 0.9)
    img = P.sparkle_burst(img, t, 4.85, 640, 1770, 7, 150, 62, 0.7)
    img = P.sparkle_burst(img, t, 11.68, 540, 1600, 10, 260, 63, 1.0)
    img = P.sparkle_burst(img, t, 15.36, 540, 1700, 12, 380, 64, 1.0)
    img = P.twinkles(img, t, 6, 65, (0, 0, W, 700), 0.45)
    return img


shot("B01", 0.0, 17.6, clip=CLIP, src=(0.0, 1.0), view=(540, 960, 1080), look="happy", max_scale=1.0, margin=1.25,
     fx=[("punch", snap(2.04), 0.04, 0.35), ("punch", snap(6.57), 0.04, 0.35), ("punch", snap(9.82), 0.04, 0.35),
         ("zoom", 11.2, 12.95, 1.0, 1.07), ("zoom", 12.95, 13.3, 1.0, 1 / 1.07), ("punch", snap(13.43), 0.04, 0.35),
         ("shake", snap(15.36), 22, 0.5, 3)],
     overlays=[b01_gfx])


# =========================================================================================== B02: the selfie

def b02_gfx(img, spec, t, f, m, R):
    ov, ov8 = new_layers()
    P.pill(ov, "SELFIE WITH AJJI", 540, 210, t, 17.68, P.CYAN, 64, None, P.F_COMIC)
    P.word_pop(ov, t, 17.72, P.emoji("📸", 130), 900, 205, 1.0, None, angle=12)
    P.word_pop(ov, t, 17.85, P.emoji("✌", 150), 220, 640, 1.0, None, angle=-15)
    P.burst(ov, t, snap(18.1), 760, 560, "WOO!", 200)
    P.word_pop(ov, t, 18.3, P.emoji("😍", 120), 140, 1180, 1.0, None, angle=-10)
    P.word_pop(ov, t, 18.45, P.emoji("💖", 120), 940, 1300, 1.0, None, angle=12)
    P.confetti_rain(ov8, t, 17.6, 20.2, 40, 71)
    img = merge(img, ov, ov8)
    return P.twinkles(img, t, 8, 72, (0, 0, W, H), 0.5)


shot("B02", 17.6, 20.1, clip=CLIP, src=(21.0, 1.0), view=(540, 960, 1080), look="happy", max_scale=1.0,
     fx=[("punch", snap(18.1), 0.05, 0.3)], overlays=[b02_gfx], tx=dict(kind="flash", d=0.067, e=0.2))


# =========================================================================================== B03: the polaroids

@functools.lru_cache(maxsize=4)
def still(s):
    fr, _ = media.decode(CLIP, s, s + 0.05)
    return look.grade(fr[0].astype(np.float32) / 255, "happy")


@functools.lru_cache(maxsize=4)
def card(s, caption):
    fc = P.face_at(P.face_track(TRACK), s)
    return P.polaroid(still(s), caption, 560, 24, 140, center=(fc[0], fc[1] + fc[2] * 0.9), span=fc[2] * 4.2)


POLAROIDS = [(20.2, 7.0, "cake boss", 330, 690, -8.0, "🎂"), (20.85, 12.2, "that smile!", 750, 1060, 7.0, "😍"),
             (21.5, 16.95, "the queen", 400, 1440, -5.0, "👑")]


def draw_polaroids(spec, t, f, R):
    img = P.party_bg(t)
    ov, ov8 = new_layers()
    P.word_pop(ov, t, 20.15, P.sticker_text("best smiles", P.F_SCRIPT, 110, P.WHITE, P.PINK, None, 0.3, 0.0), 540, 190, 1.0)
    for (t0, s, cap, x, y, ang, em) in POLAROIDS:
        P.toss(ov, card(s, cap), t, t0, x, y, ang, (x + (300 if x < 540 else -300), H + 600), ang - 40)
        P.word_pop(ov, t, t0 + 0.45, P.emoji(em, 120), x + 250 * (1 if x < 540 else -1), y - 300, 1.0, None, angle=12)
    P.word_pop(ov, t, 22.2, P.sticker_text("100% LOVE", P.F_COMIC, 120, P.RED, P.WHITE), 760, 1730, 1.0, None, angle=-10)
    P.hearts_rise(ov, t, 22.2, 22.4, 10, 81, origin=(760, 1730), spread=(-math.pi * 0.9, -math.pi * 0.1))
    P.confetti_rain(ov8, t, 20.1, 23.2, 50, 82)
    img = merge(img, ov, ov8)
    for (t0, *_r) in POLAROIDS:
        img = P.sparkle_burst(img, t, t0 + 0.42, _r[2], _r[3], 6, 280, int(t0 * 10), 0.8)
    return img


shot("B03", 20.1, 23.0, layout="custom", draw=draw_polaroids, look=None,
     tx=dict(kind="push", d=0.1, e=0.13, dir=-1, blur=0.2))


# =========================================================================================== B04: the finale

B04_SRC = speedmap((23.0, 25.8), [(22.8, 0.78), (29.0, 0.78)])


def b04_gfx(img, spec, t, f, m, R):
    tr = P.face_track(TRACK)
    s = B04_SRC(t)
    ov, ov8 = new_layers()
    P.hearts_rise(ov, t, 23.0, 27.5, 22, 91)
    img = merge(img, ov)
    ov, ov8 = new_layers()
    hd = crown(ov, tr, s, t, 23.35, 0.9)
    letters(ov, t, 23.3, "HAPPY", 200, 150, (P.YELLOW, P.PINK, P.CYAN, P.MINT, P.LILAC))
    letters(ov, t, 23.6, "BIRTHDAY", 360, 130, (P.PINK, P.CYAN, P.YELLOW, P.LILAC, P.MINT, P.ORANGE))
    P.word_pop(ov, t, 24.0, P.sticker_text("AJJI", P.F_ROUND, 300, P.PINK, P.WHITE), 540, 1450, 1.0)
    P.word_pop(ov, t, 24.5, P.sticker_text("we love you", P.F_SCRIPT, 110, P.WHITE, P.PINK, None, 0.3, 0.0), 540, 1650, 1.0)
    P.word_pop(ov, t, 24.8, P.emoji("💖", 130), 870, 1650, 1.0, None, angle=12)
    P.word_pop(ov, t, 24.9, P.emoji("🎂", 140), 190, 1450, 1.0, None, angle=-12)
    P.confetti_rain(ov8, t, 23.0, 28.2, 70, 92)
    P.confetti(ov8, t, 27.1, (20, H - 40), -1.1, 0.4, (1700, 3000), 180, 93, 2.0, 1500, 1.5)
    P.confetti(ov8, t, 27.1, (W - 20, H - 40), -math.pi + 1.1, 0.4, (1700, 3000), 180, 94, 2.0, 1500, 1.5)
    img = merge(img, ov, ov8)
    if hd is not None:
        img = P.sparkle_burst(img, t, 23.5, hd[0], hd[1], 9, 170, 95, 0.9)
    img = P.sparkle_burst(img, t, 24.0, 540, 1450, 10, 280, 96, 1.0)
    return P.twinkles(img, t, 8, 97, (0, 0, W, H), 0.5)


def heart_close(a, b, u, t):
    """The finale closes to a heart around her face, opening onto the end card."""
    fc = P.face_at(P.face_track(TRACK), B04_SRC(min(t, 28.0))) or (600, 760, 160)
    return P.iris(b, a, 1 - u, fc[0], fc[1], heart=True)


shot("B04", 23.0, 28.2, clip=CLIP, src=B04_SRC, view=(540, 960, 1080), look="happy", interp="flow", max_scale=1.0,
     fx=[("zoom", 23.0, 28.2, 1.0, 1.06), ("punch", 24.0, 0.04, 0.35), ("shake", snap(27.1), 16, 0.4, 4)],
     overlays=[b04_gfx], tx=dict(kind="fn", d=0.2, e=0.2, fn=lambda a, b, u, t: P.iris(a, b, u, 540, 960, heart=True)))


# =========================================================================================== B05: the end card

def draw_end(spec, t, f, R):
    img = P.party_bg(t)
    ov, ov8 = new_layers()
    letters(ov, t, 28.3, "HAPPY", 600, 170, (P.PINK, P.YELLOW, P.CYAN, P.LILAC, P.MINT), step=0.04)
    letters(ov, t, 28.45, "BIRTHDAY", 780, 150, (P.CYAN, P.PINK, P.YELLOW, P.MINT, P.LILAC, P.ORANGE), step=0.04)
    P.word_pop(ov, t, 28.7, P.sticker_text("AJJI", P.F_ROUND, 280, P.PINK, P.WHITE), 540, 1010, 1.0)
    P.word_pop(ov, t, 28.85, P.emoji("🎂", 220), 540, 1330, 1.0)
    P.word_pop(ov, t, 29.05, P.sticker_text("with love", P.F_SCRIPT, 100, P.WHITE, P.PINK, None, 0.3, 0.0), 540, 1560, 1.0)
    P.word_pop(ov, t, 29.15, P.emoji("💖", 110), 820, 1560, 1.0, None, angle=12)
    P.confetti(ov8, t, 28.2, (W / 2, H + 40), -math.pi / 2, 0.7, (1600, 2600), 200, 99, 2.0, 1400, 1.5)
    img = merge(img, ov, ov8)
    return P.sparkle_burst(img, t, 28.3, 540, 900, 12, 420, 98, 1.0)


shot("B05", 28.2, DURATION, layout="custom", draw=draw_end, look=None,
     tx=dict(kind="fn", d=0.27, e=0.1, fn=heart_close))

SHOTS.sort(key=lambda s: s["F0"])
for a, b in zip(SHOTS, SHOTS[1:]):
    assert a["F1"] == b["F0"], (a["id"], a["F1"], b["id"], b["F0"])
for i, s in enumerate(SHOTS):
    tx = s.get("tx")
    if tx and i:
        s["_pre"] = int(round(tx.get("d", 0) * FPS)) + 1
        SHOTS[i - 1]["_post"] = int(round(tx.get("e", 0) * FPS)) + 1

GLOBAL = dict(
    flashes=[(0.0, 0.35, 0.9), (snap(15.36), 0.25, 0.75), (snap(11.68), 0.12, 0.3), (snap(27.1), 0.2, 0.5)],
    inverts=[], glitches=[], hits=[], shocks=[], crt=[],
    halation=0.12, vignette=lambda t: 0.18, grain=lambda t: 0.008, bars=lambda t: 0.0,
    fade=lambda t: 1.0,
)
