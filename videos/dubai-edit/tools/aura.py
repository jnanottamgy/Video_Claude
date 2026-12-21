"""The Dubai edit's own effects, on top of the mountain-edit compositor: light-flicker cuts, neon signs, the aura
(a glow that follows the main character's silhouette while the world around them dims), sparkles, lyric
captions, location tags, a strobe and a light-burn transition.

Everything works on float RGB 0..1 images at the output size (1080x1920); overlays are premultiplied RGBA.
"""
import functools
import math
import os

import cv2
import numpy as np

import fx2
import gfx
import look
from media import FPS, H, ROOT, W

FONTS = os.path.join(ROOT, "renders/fonts")
F_SCRIPT = os.path.join(FONTS, "great-vibes-latin-400-normal.ttf")
F_PLAY = os.path.join(FONTS, "playfair-display-latin-400-italic.ttf")
F_PLAYB = os.path.join(FONTS, "playfair-display-latin-600-italic.ttf")
F_SERIF = os.path.join(FONTS, "instrument-serif-latin-400-italic.ttf")
F_SERIFR = os.path.join(FONTS, "instrument-serif-latin-400-normal.ttf")
F_ANTON = os.path.join(FONTS, "anton-latin-400-normal.ttf")
F_MONO = os.path.join(FONTS, "jetbrains-mono-latin-400-normal.ttf")
F_MONOB = os.path.join(FONTS, "jetbrains-mono-latin-700-normal.ttf")
F_THIN = os.path.join(FONTS, "inter-latin-300-normal.ttf")
F_SEMI = os.path.join(FONTS, "inter-latin-600-normal.ttf")

PINK = (1.0, 0.24, 0.62)
MAGENTA = (0.95, 0.15, 0.85)
GOLD = (1.0, 0.76, 0.45)
WARM = (1.0, 0.86, 0.7)
ICE = (0.62, 0.82, 1.0)


def clamp(u):
    return max(0.0, min(1.0, u))


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def screen(img, light):
    return 1 - (1 - img) * (1 - np.clip(light, 0, 1))


# ----------------------------------------------------------------------------------------- light-flicker cuts

def burn(img, g, seed=0):
    """Over-expose a frame by g: the highlights bloom and split a little, like a light flaring up in the lens."""
    if g <= 1.0:
        return img * g
    out = look.halation(np.clip(img * g, 0, 1), 0.55, min(1.6, 0.7 * (g - 1)), (1.0, 0.86, 0.78), 34)
    out = look.rgb_split(out, 7 * (g - 1) * (1 if seed % 2 else -1))
    return np.clip(out, 0, 1)


def flicker(pattern):
    """A cut through a flickering light. One entry per frame around the cut: ("A"|"B", gain) shows the outgoing or
    incoming shot exposed by gain (above 1 it flares), ("K", level) is a dark frame, ("W", level) a white one.
    Use with tx=dict(kind="fn", d=frames_before / FPS, e=frames_after / FPS, fn=flicker(...))."""
    n = len(pattern)

    def fn(a, b, u, t):
        k = min(n - 1, int(u * n))
        kind, g = pattern[k]
        if kind == "K":
            return np.zeros_like(a) + g * np.array((1.0, 0.92, 0.95), np.float32)
        if kind == "W":
            return np.zeros_like(a) + g
        if kind == "M":                                    # both at once: a double exposure caught in the flash
            return burn(np.maximum(a, b), g, k)
        return burn(a if kind == "A" else b, g, k)
    return fn


FLICK = [("A", 1.8), ("K", 0.0), ("B", 2.4), ("K", 0.03), ("B", 1.35)]                 # d=2, e=3 frames
FLICK_SOFT = [("A", 1.45), ("M", 1.2), ("B", 1.7), ("B", 1.12)]                       # d=1, e=3
FLICK_HARD = [("A", 2.2), ("K", 0.0), ("A", 1.6), ("K", 0.0), ("B", 2.8), ("K", 0.0), ("B", 1.8), ("B", 1.2)]  # d=4, e=4


def tx_flick(pattern=FLICK, before=2):
    return dict(kind="fn", d=before / FPS, e=(len(pattern) - before) / FPS, fn=flicker(pattern))


def zoom_through(a, b, u, t):
    """A punches in through a radial blur; B arrives from the other side of it, settling from a slight zoom."""
    if u < 0.5:
        k = (u / 0.5) ** 2.2
        img = fx2.scale_about(a, 1 + 0.55 * k, W / 2, H / 2)
        return fx2.radial_blur(img, W / 2, H / 2, 0.22 * k)
    k = ((1 - u) / 0.5) ** 2.2
    img = fx2.scale_about(b, 1 + 0.35 * k, W / 2, H / 2)
    return fx2.radial_blur(img, W / 2, H / 2, 0.18 * k)


def light_burn(a, b, u, t, color=(1.0, 0.55, 0.2)):
    """A film burn: a warm light floods across from one corner, B is underneath when it clears."""
    xx, yy = fx2._grid()
    d = (xx / W * 0.6 + (H - yy) / H * 0.8) / 1.4
    front = 1.25 * u - 0.1
    m = np.clip((front - d) / 0.25 + 0.5, 0, 1)[..., None]
    out = a * (1 - m) + b * m
    glow = np.exp(-((d - front) / 0.18) ** 2)[..., None] * math.sin(math.pi * u)
    return screen(out, glow * np.array(color, np.float32) * 1.4 + glow ** 3 * 0.8)


# ----------------------------------------------------------------------------------------- neon signs

@functools.lru_cache(maxsize=48)
def neon_sprite(text, font, size, color, tracking=0.0):
    """(glow RGB light, tube alpha, tube RGB, pad): a neon sign. The tube is near-white tinted with its colour; the
    glow is three blurred copies (tight, mid, wide) in the colour, meant to be screen-blended."""
    spr = gfx.text(text, font, size, (1.0, 1.0, 1.0), tracking)
    a = spr[..., 3]
    pad = int(size * 0.7)
    A = np.pad(a, pad)
    col = np.array(color, np.float32)
    h, w = A.shape
    q = cv2.resize(A, (max(1, w // 4), max(1, h // 4)), interpolation=cv2.INTER_AREA)   # the wide glows at 1/4 res
    wide = (cv2.GaussianBlur(q, (0, 0), size * 0.11 / 4) * 0.95 + cv2.GaussianBlur(q, (0, 0), size * 0.32 / 4) * 0.55)
    g = (cv2.GaussianBlur(A, (0, 0), size * 0.035) * 1.3 + cv2.resize(wide, (w, h), interpolation=cv2.INTER_LINEAR))
    g = g[..., None] * col
    tube = (0.55 + 0.45 * col) * 0 + np.array((1.0, 0.93, 0.97), np.float32) * 0.82 + col * 0.18
    return g.astype(np.float32), A.astype(np.float32), tube.astype(np.float32), pad


def neon(img, text, x, y, alpha, font=F_SCRIPT, size=170, color=PINK, tracking=0.0, glow=1.0):
    """Light a neon sign centred at (x, y) onto img with brightness alpha (0 = off)."""
    if alpha <= 0.01:
        return img
    size = max(8, int(round(size / 4)) * 4)               # quantised, so a growing sign reuses its sprites
    g, A, tube, pad = neon_sprite(text, font, size, tuple(color), tracking)
    h, w = A.shape
    x0, y0 = int(round(x - w / 2)), int(round(y - h / 2))
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return img
    sl = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    reg = img[ya:yb, xa:xb]
    reg = screen(reg, g[sl] * alpha * glow)
    aa = A[sl][..., None] * min(1.0, alpha)
    reg = reg * (1 - aa) + tube * aa
    img = img.copy()
    img[ya:yb, xa:xb] = reg
    return img


def neon_level(t, t_on, seed=1, warm=0.5, t_off=None, off_dur=0.4):
    """A neon tube starting up at t_on: a stutter of on/off frames, a couple of half-lit buzzes, then steady with a
    faint hum (and the odd dropout); switching off at t_off with a dying stutter."""
    if t < t_on:
        return 0.0
    f = int(round((t - t_on) * FPS))
    rng = np.random.default_rng(seed * 1009 + f)
    if t_off is not None and t >= t_off:
        u = (t - t_off) / off_dur
        if u >= 1:
            return 0.0
        return float(rng.random() > u ** 0.6) * (0.9 - 0.5 * u)
    if t - t_on < warm:
        p = 0.25 + 0.75 * ((t - t_on) / warm) ** 1.5
        return float(rng.random() < p) * (0.55 + 0.45 * rng.random())
    hum = 0.93 + 0.07 * math.sin(t * 2 * math.pi * 11.0)
    return 0.35 if rng.random() < 0.025 else hum


# ----------------------------------------------------------------------------------------- the aura

@functools.lru_cache(maxsize=4)
def _beats():
    import json
    return json.load(open(os.path.join(ROOT, "tools/beats.json")))["beats"]


def beat_env(t, decay=0.32):
    """1 on every beat, decaying: drives the aura's breathing and the strobes."""
    bs = _beats()
    i = int(np.searchsorted(bs, t, side="right")) - 1
    if i < 0:
        return 0.0
    return look.env_hit(t, bs[i], 0.0, decay, 2.0)


def aura(color=GOLD, strength=0.85, dim=0.2, rim=0.55, t0=None, t1=None, breathe=0.25):
    """An overlay: the main character glows. A soft halo hugs the silhouette (two widths), a thin bright rim light
    traces the edge, and everything that is not them dims a little, so they pop out of the frame. Pulses on the beat."""
    col = np.array(color, np.float32)

    def fx(img, spec, t, f, m, R):
        if m is None or (t0 is not None and t < t0) or (t1 is not None and t >= t1):
            return img
        a = 1.0
        if t0 is not None:
            a = min(a, clamp((t - t0) / 0.25))
        if t1 is not None:
            a = min(a, clamp((t1 - t) / 0.2))
        s = strength * a * (1 - breathe + breathe * beat_env(t))
        q = cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
        near = cv2.resize(cv2.GaussianBlur(q, (0, 0), 6), (W, H), interpolation=cv2.INTER_LINEAR)
        far = cv2.resize(cv2.GaussianBlur(q, (0, 0), 20), (W, H), interpolation=cv2.INTER_LINEAR)
        halo = np.clip(near * 1.25 + far * 0.75, 0, 1) * (1 - m)               # outside them only
        edge = np.clip(m - cv2.GaussianBlur(m, (0, 0), 5), 0, 1) * 2.0        # just inside the outline
        out = img * (1 - dim * a * (1 - m[..., None]))
        out = screen(out, halo[..., None] * col * s)
        out = screen(out, edge[..., None] * np.array((1.0, 0.97, 0.92), np.float32) * rim * s)
        return out
    return fx


# ----------------------------------------------------------------------------------------- sparkles

def twinkles(img, t, n=8, seed=13, area=(0, 0, W, H), scale=0.45, color=(1.0, 0.96, 0.9), speed=(2.5, 4.5)):
    """Little four-point stars twinkling at random spots in an area (the cute sparkle)."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(area[0], area[2])
        y = rng.uniform(area[1], area[3])
        ph = rng.uniform(0, 6.28)
        e = max(0.0, math.sin(t * rng.uniform(*speed) + ph)) ** 8
        if e > 0.05:
            img = gfx.add_star(img, x, y, scale * (0.45 + e), 1.1 * e, color, angle=25 * math.sin(t + ph))
    return img


def sparkle_burst(img, t, t0, cx, cy, n=8, radius=200, seed=11, scale=0.8, color=(1.0, 0.95, 0.85)):
    """Star glints popping out around a point at t0 (a wink, a flash, a hit)."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        st = t0 + rng.uniform(0, 0.2)
        e = math.exp(-((t - st - 0.1) / 0.09) ** 2) if t >= st - 0.1 else 0.0
        if e < 0.03:
            continue
        a = rng.uniform(0, 6.28)
        r = radius * rng.uniform(0.35, 1.0) * (0.7 + 0.5 * clamp((t - st) / 0.3))
        img = gfx.add_star(img, cx + math.cos(a) * r, cy + math.sin(a) * r, scale * rng.uniform(0.4, 1.0) * (0.5 + e),
                           1.2 * e, color, angle=rng.uniform(0, 45))
    return img


# ----------------------------------------------------------------------------------------- type

@functools.lru_cache(maxsize=128)
def _soft_shadow(text, font, size, tracking):
    spr = word_sprite(text, font, size, (0.0, 0.0, 0.0))
    sh = np.zeros_like(spr)
    sh[..., 3] = spr[..., 3]
    sh = cv2.GaussianBlur(sh, (0, 0), size * 0.12)
    sh.setflags(write=False)
    return sh


@functools.lru_cache(maxsize=128)
def word_sprite(text, font, size, color):
    """A word as a premultiplied RGBA sprite cropped only left and right, so words of a line share a baseline."""
    from PIL import Image, ImageDraw
    f = gfx.font(font, size)
    asc, desc = f.getmetrics()
    pad = int(size * 0.3)
    w = int(f.getlength(text)) + 2 * pad
    im = Image.new("L", (w, asc + desc + 2 * pad), 0)
    ImageDraw.Draw(im).text((pad, pad), text, font=f, fill=255)
    a = np.asarray(im).astype(np.float32) / 255
    xs = np.nonzero(a.max(0) > 0.01)[0]
    if len(xs):
        a = a[:, max(0, xs.min() - 4):xs.max() + 5]
    out = np.zeros(a.shape + (4,), np.float32)
    out[..., :3] = a[..., None] * np.array(color, np.float32)
    out[..., 3] = a
    out.setflags(write=False)
    return out


def caption(ov, t, words, y, size=84, font=F_SERIF, color=(1.0, 1.0, 1.0), until=None, out=0.35, x=W / 2,
            space=0.34, rise=16, shadow=0.8):
    """A lyric line laid out centred, each word floating up out of a blur at its own time; the line dissolves away
    over `out` seconds before `until`. words: [(t_in, "word"), ...]."""
    if not words or t < words[0][0] or (until is not None and t >= until):
        return
    k_out = 1.0 if until is None else clamp((until - t) / out)
    sprs = [word_sprite(w, font, size, tuple(color)) for _, w in words]
    gap = size * space
    widths = [s.shape[1] for s in sprs]
    total = sum(widths) + gap * (len(sprs) - 1)
    xx = x - total / 2
    for (t_in, w), s, wd in zip(words, sprs, widths):
        u = (t - t_in) / 0.28
        if u > 0:
            e = ease_out(u)
            a = e * k_out
            cx, cy = xx + wd / 2, y + (1 - e) * rise - (1 - k_out) * 10
            if shadow:
                gfx.place(ov, _soft_shadow(w, font, size, 0.0), cx + 3, cy + 6, 1.0, shadow * a)
            gfx.place(ov, s, cx, cy, 1.0, a, blur=(1 - e) * 7 + (1 - k_out) * 6)
        xx += wd + gap


def loc_tag(ov, t, t_in, title, sub, x=88, y=330, until=None, size=40, color=(1.0, 1.0, 1.0)):
    """A travel tag typing itself on: a short line grows, the place types out in tracked mono caps with a block
    cursor, the coordinates type beneath it; it all dissolves before `until`."""
    if t < t_in or (until is not None and t >= until):
        return
    a = 1.0 if until is None else clamp((until - t) / 0.25)
    d = t - t_in
    h = gfx.Hud()
    ln = int(70 * ease_out(d / 0.2))
    h.line((x, y), (x + ln, y), color, 0.9 * a, 3)
    n1 = int(clamp((d - 0.05) / 0.3) * len(title) + 0.999)
    s1 = title[:n1]
    if s1:
        h.text(s1, x, y + 18, size, color, 0.98 * a, F_MONOB)
    n2 = int(clamp((d - 0.25) / 0.35) * len(sub) + 0.999)
    s2 = sub[:n2]
    if s2:
        h.text(s2, x, y + 18 + size * 1.35, int(size * 0.72), color, 0.8 * a, F_MONO)
    if d < 0.75 and int(d * 8) % 2 == 0:                    # the cursor blinks while typing
        line, row = (s2, 1) if s2 else (s1, 0)
        fnt = gfx.font(F_MONOB if row == 0 else F_MONO, size if row == 0 else int(size * 0.72))
        cx = x + int(fnt.getlength(line)) + 6
        cy = y + 18 + (0 if row == 0 else int(size * 1.35))
        hh = size if row == 0 else int(size * 0.72)
        h.rect(cx, cy + 4, cx + int(hh * 0.55), cy + hh + 2, color, 0.85 * a, fill=True)
    o = h.overlay()
    ov[...] = o + ov * (1 - o[..., 3:4])


def strobe_gain(t, t0, t1, rate0=4.0, rate1=16.0, depth=0.85, seed=3):
    """A strobe that speeds up from rate0 to rate1 flashes per second over [t0, t1): per-frame exposure gain."""
    if not (t0 <= t < t1):
        return 1.0
    u = (t - t0) / (t1 - t0)
    rate = rate0 + (rate1 - rate0) * u ** 1.5
    ph = (t0 * 0 + (rate0 * (t - t0) + (rate1 - rate0) * (t1 - t0) * u ** 2.5 / 2.5)) % 1.0
    on = ph < 0.5
    return (1.0 + 0.9 * depth * u) if on else (1.0 - depth * (0.4 + 0.6 * u))


def photo_flash(img, u, warm=(1.0, 0.97, 0.94)):
    """The frame caught by a camera flash (u: 0..1 after it): blown white, bloom, then a cool crisp settle."""
    if u < 0 or u >= 1:
        return img
    e = (1 - u) ** 2.4
    out = look.halation(img, 0.45, 1.3 * e, (1.0, 0.95, 0.9), 26)
    out = out * (1 - 0.85 * e) + np.array(warm, np.float32) * 0.85 * e
    return np.clip(out, 0, 1)


def shade_band(img, y0, y1, k, feather=140):
    """Darken a horizontal band (behind captions) by k, fading out over `feather` px above and below."""
    if k <= 0.005:
        return img
    yy = np.arange(H, dtype=np.float32)
    w = np.clip(np.minimum(yy - (y0 - feather), (y1 + feather) - yy) / feather, 0, 1) ** 1.5
    return img * (1 - k * w)[:, None, None]
