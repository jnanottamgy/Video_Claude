"""Party graphics for the birthday edit (drawn at the output size, vertical 1080x1920 here): confetti that obeys
gravity and drag, glossy balloons, hearts, sparkles, colour emoji stickers, bouncy sticker words in playful fonts,
a crown that tracks her head, callouts, polaroids that get tossed onto the frame, a comic burst, iris wipes, a
happy grade.

Overlays are premultiplied RGBA float images (gfx.blank / gfx.place / gfx.over conventions).
"""
import functools
import json
import math
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

import gfx
import look
from media import FPS, H, W

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(HERE, "renders/fonts")
F_ROUND = os.path.join(FONTS, "fredoka-latin-700-normal.ttf")
F_ROUND5 = os.path.join(FONTS, "fredoka-latin-500-normal.ttf")
F_COMIC = os.path.join(FONTS, "luckiest-guy-latin-400-normal.ttf")
F_SCRIPT = os.path.join(FONTS, "pacifico-latin-400-normal.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

PINK = (1.0, 0.30, 0.62)
YELLOW = (1.0, 0.83, 0.22)
CYAN = (0.20, 0.80, 0.95)
LILAC = (0.66, 0.52, 1.0)
MINT = (0.30, 0.92, 0.72)
ORANGE = (1.0, 0.52, 0.18)
RED = (0.98, 0.18, 0.32)
WHITE = (1.0, 1.0, 1.0)
INK = (0.16, 0.08, 0.22)
PARTY = (PINK, YELLOW, CYAN, LILAC, MINT, ORANGE, WHITE)


# ----------------------------------------------------------------------------------------- easing

def clamp(u):
    return 0.0 if u < 0 else (1.0 if u > 1 else u)


def pop(t, t0, k=7.0, w=13.0):
    """A bouncy scale from 0 to 1 with overshoot (a damped spring), starting at t0."""
    u = t - t0
    if u <= 0:
        return 0.0
    return 1.0 - math.exp(-k * u) * math.cos(w * u)


def wobble(t, t0, amp=12.0, k=5.0, w=15.0):
    u = t - t0
    if u <= 0:
        return 0.0
    return amp * math.exp(-k * u) * math.sin(w * u)


def ease_out(u):
    u = clamp(u)
    return 1 - (1 - u) ** 3


def ease_in(u):
    u = clamp(u)
    return u ** 3


# ----------------------------------------------------------------------------------------- sprites

def _premul(rgba_u8):
    a = rgba_u8[..., 3:4].astype(np.float32) / 255
    rgb = rgba_u8[..., :3].astype(np.float32) / 255
    out = np.concatenate([rgb * a, a], 2)
    out.setflags(write=False)
    return out


@functools.lru_cache(maxsize=96)
def emoji(ch, size=160):
    """A colour emoji as a premultiplied RGBA sprite, size px tall (Noto Color Emoji, drawn at its 109 px strike)."""
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (220, 160), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), ch, font=f, embedded_color=True)
    a = np.asarray(im)
    ys, xs = np.nonzero(a[..., 3] > 8)
    a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    k = size / a.shape[0]
    a = cv2.resize(a, (max(1, int(a.shape[1] * k)), size), interpolation=cv2.INTER_CUBIC if k > 1 else cv2.INTER_AREA)
    return _premul(a)


@functools.lru_cache(maxsize=256)
def sticker_text(s, font=F_COMIC, size=150, fill=PINK, stroke=WHITE, sw=None, shadow=0.35, tracking=0.02):
    """Text with a thick outline and a soft drop shadow: a sticker. Returns premultiplied RGBA."""
    sw = int(size * 0.09) if sw is None else sw
    f = ImageFont.truetype(font, size)
    pad = sw * 2 + int(size * 0.35)
    widths = [f.getlength(c) for c in s]
    tw = int(sum(widths) + tracking * size * (len(s) - 1)) + 2 * pad
    asc, desc = f.getmetrics()
    th = asc + desc + 2 * pad
    ol = Image.new("L", (tw, th), 0)
    fi = Image.new("L", (tw, th), 0)
    d1, d2 = ImageDraw.Draw(ol), ImageDraw.Draw(fi)
    x = pad
    for c, w_ in zip(s, widths):
        d1.text((x, pad), c, font=f, fill=255, stroke_width=sw, stroke_fill=255)
        d2.text((x, pad), c, font=f, fill=255)
        x += w_ + tracking * size
    o = np.asarray(ol).astype(np.float32) / 255
    i = np.asarray(fi).astype(np.float32) / 255
    rgb = o[..., None] * np.array(stroke, np.float32)
    rgb = rgb * (1 - i[..., None]) + i[..., None] * np.array(fill, np.float32)
    a = o
    if shadow:
        sh = cv2.GaussianBlur(np.roll(np.roll(o, int(size * 0.05), 0), int(size * 0.03), 1), (0, 0), size * 0.04) * shadow
        rgb = rgb * a[..., None]                                     # premultiply before compositing over the shadow
        a2 = a + sh * (1 - a)
        rgb = rgb + np.zeros_like(rgb) * sh[..., None] * (1 - a[..., None])
        a = a2
    else:
        rgb = rgb * a[..., None]
    out = np.concatenate([rgb, a[..., None]], 2).astype(np.float32)
    ys, xs = np.nonzero(a > 0.01)
    out = out[max(0, ys.min() - 2):ys.max() + 3, max(0, xs.min() - 2):xs.max() + 3]
    out.setflags(write=False)
    return out


@functools.lru_cache(maxsize=32)
def balloon_sprite(color, r=70, seed=0):
    """A glossy balloon with a knot and a curly string, premultiplied RGBA (anchor: the knot)."""
    h = int(r * 2.4 + r * 2.6)
    w = int(r * 2.6)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, r * 1.25
    nx, ny = (xx - cx) / r, (yy - cy) / (r * 1.18)
    d = nx ** 2 + ny ** 2 * (1 + 0.12 * np.clip(ny, 0, None))          # a little pear-shaped at the bottom
    body = np.clip((1.0 - d) * r * 0.6, 0, 1)
    col = np.array(color, np.float32)
    shade = np.clip(1.15 - 0.55 * np.sqrt(np.clip(d, 0, 1)) - 0.25 * ny, 0.45, 1.2)
    rgb = col * shade[..., None]
    hl = np.exp(-(((xx - (cx - 0.38 * r)) / (0.17 * r)) ** 2 + ((yy - (cy - 0.45 * r)) / (0.28 * r)) ** 2))
    rgb = rgb + hl[..., None] * 0.75
    rgb = np.clip(rgb, 0, 1) * body[..., None]
    a = body
    img = np.concatenate([rgb, a[..., None]], 2)
    # knot and string drawn with cv2 on a uint8 layer
    lay = np.zeros((h, w, 4), np.uint8)
    ky = int(cy + r * 1.18)
    c8 = tuple(int(v * 200) for v in color) + (255,)
    cv2.fillConvexPoly(lay, np.array([[cx - 9, ky + 12], [cx + 9, ky + 12], [cx, ky - 2]], np.int32), c8, cv2.LINE_AA)
    rng = np.random.default_rng(seed)
    pts = []
    for k in range(60):
        u = k / 59
        pts.append([cx + 10 * math.sin(u * 9 + rng.random()) * (0.4 + u), ky + 12 + u * r * 2.4])
    cv2.polylines(lay, [np.array(pts, np.int32)], False, (235, 235, 235, 230), 2, cv2.LINE_AA)
    lf = lay.astype(np.float32) / 255
    lf[..., :3] *= lf[..., 3:4]
    out = lf + img * (1 - lf[..., 3:4])
    out = out.astype(np.float32)
    out.setflags(write=False)
    return out


@functools.lru_cache(maxsize=8)
def heart_sprite(size=120, color=PINK):
    """A shiny heart, premultiplied RGBA."""
    s = size
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float32)
    x = (xx - s / 2) / (s * 0.42)
    y = -(yy - s * 0.47) / (s * 0.42)
    f = (x ** 2 + y ** 2 - 1) ** 3 - x ** 2 * y ** 3
    a = np.clip(-f * 40, 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), 0.8)
    col = np.array(color, np.float32)
    shade = np.clip(1.15 + 0.35 * y - 0.1 * np.abs(x), 0.55, 1.25)
    rgb = col * shade[..., None]
    hl = np.exp(-(((xx - s * 0.33) / (s * 0.08)) ** 2 + ((yy - s * 0.32) / (s * 0.11)) ** 2))
    rgb = np.clip(rgb + hl[..., None] * 0.8, 0, 1)
    out = np.concatenate([rgb * a[..., None], a[..., None]], 2).astype(np.float32)
    out.setflags(write=False)
    return out


# ----------------------------------------------------------------------------------------- particles

def _poly(ov8, pts, color, alpha):
    c = (int(color[0] * 255 * alpha), int(color[1] * 255 * alpha), int(color[2] * 255 * alpha), int(255 * alpha))
    cv2.fillConvexPoly(ov8, np.round(pts).astype(np.int32), c, cv2.LINE_AA)


def confetti(ov8, t, t0, origin, angle, spread=0.6, speed=(1600, 2900), n=160, seed=1, life=3.2, g=1500.0,
             drag=1.6, size=(13, 26), colors=PARTY):
    """A cannon burst of confetti fired at t0 from origin (px) toward angle (radians, 0 = right, -pi/2 = up),
    with gravity, air drag, spin and tumbling. Drawn into a uint8 premultiplied RGBA canvas."""
    u = t - t0
    if u <= 0 or u > life:
        return
    rng = np.random.default_rng(seed)
    a = angle + rng.uniform(-spread, spread, n)
    v = rng.uniform(speed[0], speed[1], n)
    vx, vy = v * np.cos(a), v * np.sin(a)
    k = drag * rng.uniform(0.7, 1.4, n)
    e = np.exp(-k * u)
    x = origin[0] + vx / k * (1 - e) + 60 * np.sin(u * rng.uniform(2, 5, n) + rng.uniform(0, 6, n)) * u
    y = origin[1] + vy / k * (1 - e) + g / k * (u - (1 - e) / k)
    rot = rng.uniform(0, 6.28, n) + rng.uniform(-9, 9, n) * u
    flip = np.cos(rng.uniform(0, 6.28, n) + rng.uniform(6, 16, n) * u)
    w = rng.uniform(size[0], size[1], n)
    hgt = w * rng.uniform(0.35, 0.6, n)
    fade = clamp((life - u) / 0.6)
    cols = [colors[i % len(colors)] for i in rng.integers(0, 64, n)]
    shape = rng.random(n)
    for i in range(n):
        if not (-60 < x[i] < W + 60 and -60 < y[i] < H + 60):
            continue
        c, s_ = math.cos(rot[i]), math.sin(rot[i])
        hw, hh = w[i] / 2, hgt[i] / 2 * abs(flip[i]) + 1
        if shape[i] < 0.18:                                     # round dots
            r = max(2, int(w[i] * 0.3))
            col = cols[i]
            cv2.circle(ov8, (int(x[i]), int(y[i])), r, (int(col[0] * 255 * fade), int(col[1] * 255 * fade),
                                                        int(col[2] * 255 * fade), int(255 * fade)), -1, cv2.LINE_AA)
            continue
        pts = np.array([[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]])
        R = np.array([[c, -s_], [s_, c]])
        p = pts @ R.T + [x[i], y[i]]
        shade = 0.65 + 0.35 * abs(flip[i])
        _poly(ov8, p, tuple(v_ * shade for v_ in cols[i]), fade)


def confetti_rain(ov8, t, t0, t1, n=70, seed=3, speed=260, colors=PARTY):
    """Confetti drifting down across the frame between t0 and t1 (fading in and out)."""
    if not (t0 <= t < t1):
        return
    a = clamp((t - t0) / 0.4) * clamp((t1 - t) / 0.5)
    rng = np.random.default_rng(seed)
    x0 = rng.uniform(0, W, n)
    ph = rng.uniform(0, H + 200, n)
    v = speed * rng.uniform(0.7, 1.4, n)
    y = (ph + v * (t - t0)) % (H + 200) - 100
    sway = 40 * np.sin(t * rng.uniform(1.5, 3.5, n) + rng.uniform(0, 6, n))
    rot = rng.uniform(0, 6, n) + rng.uniform(-4, 4, n) * t
    flip = np.cos(rng.uniform(0, 6, n) + rng.uniform(4, 10, n) * t)
    w = rng.uniform(12, 22, n)
    for i in range(n):
        c, s_ = math.cos(rot[i]), math.sin(rot[i])
        hw, hh = w[i] / 2, w[i] * 0.25 * abs(flip[i]) + 1
        pts = np.array([[-hw, -hh], [hw, -hh], [hw, hh], [-hw, hh]]) @ np.array([[c, -s_], [s_, c]]).T + [x0[i] + sway[i], y[i]]
        _poly(ov8, pts, colors[i % len(colors)], a * (0.75 + 0.25 * abs(flip[i])))


def balloons(ov, t, t0, t1, n=6, seed=5, speed=330, r=(55, 85), colors=(PINK, YELLOW, CYAN, LILAC, MINT, ORANGE, RED)):
    """Balloons rising from below the frame and swaying, released one after another between t0 and t1."""
    rng = np.random.default_rng(seed)
    starts = np.sort(rng.uniform(t0, t1, n))
    for i in range(n):
        u = t - starts[i]
        if u < 0:
            continue
        rad = rng.uniform(*r)
        x = rng.uniform(80, W - 80) + 50 * math.sin(u * rng.uniform(1.2, 2.2) + i)
        y = H + rad * 1.5 - speed * rng.uniform(0.8, 1.25) * u
        if y < -rad * 6:
            continue
        spr = balloon_sprite(colors[i % len(colors)], 70, i)
        gfx.place(ov, spr, x, y + spr.shape[0] * 0.25 * rad / 70, rad / 70, 0.97, 0, angle=8 * math.sin(u * 1.7 + i))


def hearts_rise(ov, t, t0, t1, n=18, seed=7, origin=None, spread=None):
    """Hearts floating up and swaying (from the bottom, or bursting out of origin)."""
    if t < t0:
        return
    rng = np.random.default_rng(seed)
    cols = (PINK, RED, (1.0, 0.45, 0.7), LILAC)
    for i in range(n):
        st = t0 + rng.uniform(0, max(0.01, t1 - t0))
        u = t - st
        if u < 0 or u > 3.0:
            continue
        s = rng.uniform(0.35, 0.8)
        if origin is None:
            x = rng.uniform(60, W - 60) + 40 * math.sin(u * 2.5 + i)
            y = H + 80 - rng.uniform(380, 650) * u
        else:
            ang = rng.uniform(-math.pi, 0) if spread is None else rng.uniform(*spread)
            v = rng.uniform(500, 1100)
            x = origin[0] + math.cos(ang) * v * (1 - math.exp(-2.2 * u)) / 2.2
            y = origin[1] + math.sin(ang) * v * (1 - math.exp(-2.2 * u)) / 2.2 - 60 * u
        a = clamp(u / 0.15) * clamp((3.0 - u) / 0.6)
        sc = s * (0.85 + 0.15 * math.sin(u * 9 + i)) * min(1.0, pop(t, st))
        gfx.place(ov, heart_sprite(120, cols[i % len(cols)]), x, y, sc, a, angle=12 * math.sin(u * 3 + i))


def sparkle_burst(img, t, t0, cx, cy, n=8, radius=180, seed=11, scale=0.9, color=(1.0, 0.95, 0.75)):
    """Star glints popping out around a point."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        st = t0 + rng.uniform(0, 0.25)
        e = math.exp(-((t - st - 0.12) / 0.1) ** 2) if t >= st - 0.1 else 0
        if e < 0.02:
            continue
        a = rng.uniform(0, 6.28)
        r = radius * rng.uniform(0.4, 1.0)
        img = gfx.add_star(img, cx + math.cos(a) * r, cy + math.sin(a) * r, scale * rng.uniform(0.4, 1.0) * (0.5 + e),
                           1.2 * e, color, angle=rng.uniform(0, 45))
    return img


def twinkles(img, t, n=10, seed=13, area=(0, 0, W, H), scale=0.5):
    """Slow ambient twinkles scattered over an area."""
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = rng.uniform(area[0], area[2])
        y = rng.uniform(area[1], area[3])
        ph = rng.uniform(0, 6.28)
        e = max(0.0, math.sin(t * rng.uniform(2, 4) + ph)) ** 6
        if e > 0.05:
            img = gfx.add_star(img, x, y, scale * (0.5 + e), 0.9 * e, (1.0, 0.97, 0.85), angle=20 * t)
    return img


# ----------------------------------------------------------------------------------------- words and stickers

def word_pop(ov, t, t0, spr, x, y, scale=1.0, until=None, out_dur=0.18, angle=0.0, from_y=0.0):
    """Place a sticker with a bouncy pop-in (and a quick shrink-out before `until`)."""
    if t < t0 or (until is not None and t >= until):
        return
    s = pop(t, t0)
    if until is not None and t > until - out_dur:
        s *= ease_out((until - t) / out_dur)
    dy = from_y * (1 - ease_out((t - t0) / 0.25))
    gfx.place(ov, spr, x, y + dy, scale * s, 1.0, 0, angle=angle + wobble(t, t0))


def pill(ov, text, x, y, t, t0, color=PINK, size=54, until=None, font=F_ROUND, tc=WHITE, anchor="c"):
    """A rounded label (a pill) with text, popping in at t0."""
    if t < t0 or (until is not None and t >= until):
        return
    f = ImageFont.truetype(font, size)
    tw = int(f.getlength(text))
    pw, ph = tw + size, int(size * 1.55)
    im = Image.new("RGBA", (pw + 16, ph + 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 8, 8 + pw, 8 + ph), radius=ph // 2, fill=tuple(int(c * 255) for c in color) + (255,),
                        outline=(255, 255, 255, 255), width=6)
    d.text((8 + pw / 2, 8 + ph / 2), text, font=f, fill=tuple(int(c * 255) for c in tc) + (255,), anchor="mm")
    spr = _premul(np.asarray(im))
    s = pop(t, t0)
    if until is not None and t > until - 0.15:
        s *= ease_out((until - t) / 0.15)
    gfx.place(ov, spr, x, y, s, 1.0, 0, angle=wobble(t, t0, 8))


def doodle_arrow(ov8, p0, p1, t, t0, color=WHITE, th=7, bend=0.35, dur=0.22):
    """A hand-drawn curved arrow that draws itself from p0 to p1."""
    if t < t0:
        return
    u = ease_out((t - t0) / dur)
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    nx, ny = -(y1 - y0), (x1 - x0)
    cx, cy = mx + nx * bend, my + ny * bend
    pts = []
    for k in range(41):
        s = k / 40 * u
        pts.append(((1 - s) ** 2 * x0 + 2 * (1 - s) * s * cx + s * s * x1, (1 - s) ** 2 * y0 + 2 * (1 - s) * s * cy + s * s * y1))
    c8 = (int(color[0] * 255), int(color[1] * 255), int(color[2] * 255), 255)
    cv2.polylines(ov8, [np.array(pts, np.int32)], False, (0, 0, 0, 90), th + 4, cv2.LINE_AA)
    cv2.polylines(ov8, [np.array(pts, np.int32)], False, c8, th, cv2.LINE_AA)
    if u > 0.95:
        ex, ey = pts[-1]
        px, py = pts[-4]
        ang = math.atan2(ey - py, ex - px)
        for da in (2.6, -2.6):
            q = (ex + 36 * math.cos(ang + da), ey + 36 * math.sin(ang + da))
            cv2.line(ov8, (int(ex), int(ey)), (int(q[0]), int(q[1])), c8, th, cv2.LINE_AA)


def burst(ov, t, t0, x, y, text="WOO!", r=230, color=YELLOW, edge=ORANGE, until=None):
    """A comic starburst with a word on it, popping and spinning slowly."""
    if t < t0 or (until is not None and t >= until):
        return
    s = pop(t, t0, 8, 14)
    if until is not None and t > until - 0.15:
        s *= ease_out((until - t) / 0.15)
    n = 14
    sz = int(r * 2.6)
    im = np.zeros((sz, sz, 4), np.uint8)
    pts = []
    rot = (t - t0) * 0.6
    for k in range(n * 2):
        a = rot + k * math.pi / n
        rr = r if k % 2 == 0 else r * 0.68
        pts.append([sz / 2 + rr * math.cos(a), sz / 2 + rr * math.sin(a)])
    pts = np.array(pts, np.int32)
    cv2.fillPoly(im, [pts], tuple(int(c * 255) for c in edge) + (255,), cv2.LINE_AA)
    inner = ((pts - sz / 2) * 0.86 + sz / 2).astype(np.int32)
    cv2.fillPoly(im, [inner], tuple(int(c * 255) for c in color) + (255,), cv2.LINE_AA)
    spr = _premul(im)
    gfx.place(ov, spr, x, y, s, 1.0, 0, angle=wobble(t, t0, 10))
    txt = sticker_text(text, F_COMIC, int(r * 0.62), WHITE, INK, None, 0.3)
    gfx.place(ov, txt, x, y + r * 0.04, s, 1.0, 0, angle=-8 + wobble(t, t0, 10))


# ----------------------------------------------------------------------------------------- tracking

@functools.lru_cache(maxsize=2)
def face_track(path):
    d = json.load(open(path))
    return {int(k): v for k, v in d.items()}


def face_at(track, s):
    """Face (cx, cy, size) at source time s (30 fps track), linear between frames; None if untracked."""
    k = s * 30
    a, b = int(math.floor(k)), int(math.floor(k)) + 1
    if a not in track or b not in track:
        return track.get(a) or track.get(b)
    u = k - a
    return [track[a][i] * (1 - u) + track[b][i] * u for i in range(3)]


# ----------------------------------------------------------------------------------------- polaroids and wipes

def polaroid(frame, caption, w=600, border=26, bottom=150, center=None, span=None):
    """A photo card from an RGB float frame: white border, thick bottom with a handwritten caption. center/span
    crop a square of the frame (span px wide) around a point, e.g. her face."""
    ih = int(w * 1.0)
    fh, fw = frame.shape[:2]
    if center is not None:
        sp = int(min(span or fw, fw, fh))
        cx = int(min(max(center[0], sp / 2), fw - sp / 2))
        cy = int(min(max(center[1], sp / 2), fh - sp / 2))
        frame = frame[cy - sp // 2:cy - sp // 2 + sp, cx - sp // 2:cx - sp // 2 + sp]
        fh, fw = frame.shape[:2]
    k = max(w / fw, ih / fh)
    img = cv2.resize(frame, (int(fw * k), int(fh * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    y0 = max(0, (img.shape[0] - ih) // 3)
    x0 = (img.shape[1] - w) // 2
    img = img[y0:y0 + ih, x0:x0 + w]
    cw, ch = w + 2 * border, ih + border + bottom
    card = np.ones((ch, cw, 3), np.float32) * np.array([0.99, 0.98, 0.95], np.float32)
    card[border:border + ih, border:border + w] = img
    pil = Image.fromarray((card * 255).astype(np.uint8))
    d = ImageDraw.Draw(pil)
    f = ImageFont.truetype(F_SCRIPT, 54)
    d.text((cw / 2, border + ih + bottom / 2), caption, font=f, fill=(50, 30, 60), anchor="mm")
    card = np.asarray(pil).astype(np.float32) / 255
    a = np.ones((ch, cw, 1), np.float32)
    return np.concatenate([card, a], 2)


def toss(ov, card, t, t0, x, y, angle, from_xy=(None, None), from_angle=-35.0, dur=0.45, scale=1.0):
    """A card flying in from off-frame, spinning, landing at (x, y, angle) with a small bounce."""
    if t < t0:
        return
    u = clamp((t - t0) / dur)
    e = ease_out(u)
    fx = x if from_xy[0] is None else from_xy[0]
    fy = H + 500 if from_xy[1] is None else from_xy[1]
    px, py = fx + (x - fx) * e, fy + (y - fy) * e
    ang = from_angle + (angle - from_angle) * e
    s = scale * (1.25 - 0.25 * e) * (1 + 0.04 * math.sin(min(1.0, (t - t0 - dur) / 0.25) * math.pi) * (t > t0 + dur))
    sh = card.copy()
    sh[..., :3] = 0
    sh[..., 3] *= 0.4
    gfx.place(ov, sh, px + 14, py + 22, s, 1.0, 10, angle=ang)
    gfx.place(ov, card, px, py, s, 1.0, 0, angle=ang)


def iris(a, b, u, cx, cy, heart=False):
    """B revealed inside a growing circle (or heart) centred at (cx, cy); u 0..1."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    R = math.hypot(W, H) * 1.05 * ease_in(u) ** 0.8 if not heart else math.hypot(W, H) * 1.2 * ease_in(u) ** 0.8
    if heart:
        x = (xx - cx) / max(R, 1)
        y = -(yy - cy) / max(R, 1) + 0.1
        f = (x ** 2 + y ** 2 - 1) ** 3 - x ** 2 * y ** 3
        m = np.clip(-f * 60, 0, 1)
    else:
        d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        m = np.clip((R - d) / 3, 0, 1)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None]
    return a * (1 - m) + b * m


@functools.lru_cache(maxsize=4)
def _blob_bank(seed=3):
    rng = np.random.default_rng(seed)
    return [(rng.uniform(0, W), rng.uniform(0, H), rng.uniform(240, 520), rng.uniform(0, 6.28), rng.uniform(0.3, 0.8),
             [PINK, YELLOW, CYAN, LILAC, MINT, ORANGE][k % 6]) for k in range(9)]


def party_bg(t):
    """A soft animated pastel background: a warm gradient with big blurred colour blobs drifting."""
    yy = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
    top = np.array([1.0, 0.86, 0.92], np.float32)
    bot = np.array([1.0, 0.93, 0.78], np.float32)
    img = np.ones((H, W, 3), np.float32) * (top * (1 - yy) + bot * yy)
    small = np.zeros((H // 8, W // 8, 3), np.float32)
    for (x, y, r, ph, sp, col) in _blob_bank():
        cx = (x + 120 * math.sin(t * sp + ph)) / 8
        cy = (y + 160 * math.cos(t * sp * 0.8 + ph)) / 8
        cv2.circle(small, (int(cx), int(cy)), int(r / 8), tuple(float(c) for c in col), -1, cv2.LINE_AA)
    small = cv2.GaussianBlur(small, (0, 0), 14)
    blobs = cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR)
    m = np.clip(blobs.max(2, keepdims=True), 0, 1)
    return img * (1 - 0.45 * m) + blobs * 0.45


# ----------------------------------------------------------------------------------------- the look

def happy(x):
    """Bright, warm and juicy: lifted shadows, a gentle S, more colour, warm highlights, cool-ish shadows."""
    y = look.levels(x, -0.02, 0.94, 1.06)
    y = look.scurve(y, 1.12, 0.45)
    y = look.saturate(y, 1.22, 0.12)
    y = look.split_tone(y, (-0.01, 0.0, 0.02), (0.035, 0.015, -0.02))
    return np.clip(y, 0, 1)
