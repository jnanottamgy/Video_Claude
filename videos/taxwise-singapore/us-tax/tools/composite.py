"""The US year-end reel's picture: the four scenes joined, the top bar, the beat-locked hits, the film finish.

Each scene is a HyperFrames project (slots/us_*/renders/png); this script adds on top:
  - the top bar: the TaxWise watermark from the drop to 24.0 s, and a five-segment progress bar for the moves;
  - hits on the music: the drop and the final hit (flash, shake, chromatic kick, zoom punch, zoom blur), a punch and
    a small chromatic kick on every downbeat, a flicker of light on every scene cut, a tick on the snares;
  - the finish: a gold bloom on the highlights, a vignette and fine grain.

    python3 us-tax/tools/composite.py --part 0/4 ... ; python3 us-tax/tools/composite.py --join 4
    -> renders/us_reel/picture/picture.mp4 (1080x1920, 30 fps, 1158 frames)
"""
import argparse, glob, json, os, subprocess, sys
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # us-tax/
PROJ = os.path.dirname(HERE)                                          # videos/taxwise-singapore/
sys.path.insert(0, os.path.join(PROJ, "tools"))
import fx  # noqa: E402  (the earlier TaxWise reel's effects: warp, shake_offset, chroma, flash, zoom_blur, grain, vignette)

W, H, FPS, N = 1080, 1920, 30, 1158
SCENES = [("us_open", 0, 180), ("us_moves", 180, 720), ("us_brand", 720, 1008), ("us_end", 1008, 1158)]
BEATS = json.load(open(os.path.join(HERE, "beats.json")))
DROP, DROP2, FINAL = BEATS["drop1"], BEATS["drop2"], BEATS["final"]
PLAYING = [(DROP, BEATS["breakdown"]), (DROP2, FINAL)]
DOWNBEATS = [t for t in BEATS["bars"] if any(a + 0.01 < t < b for a, b in PLAYING)]
SNARES = [t for t in BEATS["claps"]]
CUTS = [6.0, 24.0] + [6.0 + 3.6 * k for k in range(1, 5)]       # into the moves, between moves, into the breakdown
REASONS = [(180 + 108 * k, 180 + 108 * (k + 1)) for k in range(5)]
WM = (4.95, 24.0)                                                  # the watermark's window
OUT = os.path.join(PROJ, "renders/us_reel/picture")
WARM = np.array([1.0, 0.95, 0.85], np.float32)


def scene_frame(n):
    for name, f0, f1 in SCENES:
        if f0 <= n < f1:
            p = os.path.join(PROJ, "slots", name, "renders/png", "frame_%06d.png" % (n - f0 + 1))
            im = cv2.imread(p, cv2.IMREAD_COLOR)
            if im is None:
                raise SystemExit("missing " + p)
            return cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    raise SystemExit("frame out of range %d" % n)


def env(t, t0, decay):
    return float(np.exp(-(t - t0) / decay)) if t >= t0 else 0.0


def hits(t):
    """(punch scale, shake dx, dy, rot, chroma px, flash alpha, zoom-blur k) at time t."""
    s, dx, dy, rot, ca, fl, zb = 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0
    for t0, fa in ((DROP, 0.85), (DROP2, 0.62), (FINAL, 0.25)):   # the scenes' own light bursts carry part of it
        t1 = t0 - 0.020                                      # land on the frame the hit sounds in (picture a hair early)
        big = t0 != FINAL                                    # the last hit only blooms: the logo is already up
        e = env(t, t1, 0.30)
        s += (0.055 if big else 0.02) * e; ca += (9.0 if big else 4.0) * env(t, t1, 0.22); fl += fa * env(t, t1, 0.11)
        zb += (0.75 if big else 0.0) * env(t, t1, 0.09)
        ox, oy, orot = fx.shake_offset(t, t1, 26.0 if big else 8.0, 0.30, seed=int(t0 * 10))
        dx += ox; dy += oy; rot += orot
    for t0 in DOWNBEATS:
        if min(abs(t0 - DROP), abs(t0 - DROP2)) < 0.05:
            continue
        s += 0.018 * env(t, t0 - 0.010, 0.22); ca += 3.0 * env(t, t0 - 0.010, 0.16)
        ox, oy, orot = fx.shake_offset(t, t0 - 0.010, 5.0, 0.18, seed=int(t0 * 10))
        dx += ox; dy += oy; rot += orot
    for t0 in SNARES:
        s += 0.007 * env(t, t0 - 0.010, 0.14); ca += 1.2 * env(t, t0 - 0.010, 0.10)
    for t0 in CUTS:
        fl += 0.16 * env(t, t0, 0.07)
    return s, dx, dy, rot, ca, min(fl, 0.95), min(zb, 1.0)


_wm = None
def watermark():
    global _wm
    if _wm is None:
        im = cv2.imread(os.path.join(PROJ, "renders/sg_reel/overlay/watermark.png"), cv2.IMREAD_UNCHANGED)
        rgba = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255.0
        _wm = rgba
    return _wm


def paste(img, rgba, x, y, alpha):
    h, w = rgba.shape[:2]
    a = rgba[..., 3:4] * alpha
    img[y:y + h, x:x + w] = img[y:y + h, x:x + w] * (1 - a) + rgba[..., :3] * a


def top_bar(img, n):
    t = n / FPS
    # the watermark: in after the drop's flash, out as the brand scene takes over
    a = np.clip((t - WM[0]) / 0.35, 0, 1) * np.clip((WM[1] - t) / 0.25, 0, 1)
    if a > 0:
        paste(img, watermark(), 64, 259, 0.85 * a)
    # the progress bar: five segments, filled with gold as each reason plays
    f0, f1 = REASONS[0][0], REASONS[-1][1]
    if not (f0 - 8 <= n < f1 + 8):
        return img
    va = np.clip((n - (f0 - 8)) / 8, 0, 1) * np.clip((f1 + 8 - n) / 8, 0, 1)
    x0, x1, y0, hgt, gap = 318, 1012, 280, 8, 14
    seg = (x1 - x0 - gap * 4) / 5
    S = 4                                                       # supersampled for clean round ends
    layer = np.zeros(((hgt + 8) * S, (x1 - x0 + 8) * S, 4), np.float32)
    for i, (a0, a1) in enumerate(REASONS):
        fill = np.clip((n - a0) / (a1 - a0), 0, 1)
        sx = int((4 + i * (seg + gap)) * S); ex = int(sx + seg * S); yy0, yy1 = 4 * S, (4 + hgt) * S
        track = np.zeros_like(layer[..., 0])
        cv2.rectangle(track, (sx + hgt * S // 2, yy0), (ex - hgt * S // 2, yy1), 1.0, -1)
        cv2.circle(track, (sx + hgt * S // 2, (yy0 + yy1) // 2), hgt * S // 2, 1.0, -1)
        cv2.circle(track, (ex - hgt * S // 2, (yy0 + yy1) // 2), hgt * S // 2, 1.0, -1)
        fx_end = sx + (ex - sx) * fill
        cols = np.arange(layer.shape[1])[None, :]
        gold = track * (cols <= fx_end)
        base = track * 0.20
        layer[..., :3] += base[..., None] * np.array([0.96, 0.94, 0.89]) * (1 - gold[..., None])
        layer[..., 3] = np.maximum(layer[..., 3], base)
        g = gold[..., None] * np.array([0.95, 0.80, 0.50])
        layer[..., :3] = layer[..., :3] * (1 - gold[..., None]) + g
        layer[..., 3] = np.maximum(layer[..., 3], gold * 0.95)
    small = cv2.resize(layer, (x1 - x0 + 8, hgt + 8), interpolation=cv2.INTER_AREA)
    al = small[..., 3:4]
    rgb = np.where(al > 1e-4, small[..., :3] / np.maximum(al, 1e-4), 0)
    rgba = np.concatenate([np.clip(rgb, 0, 1), al], -1)
    paste(img, rgba, x0 - 4, y0 - 4, va)
    # a soft glow on the active segment's head
    return img


def bloom(img, amount=0.16):
    L = fx.luma(img)[..., 0]
    hi = np.clip((L - 0.62) / 0.38, 0, 1)[..., None] * img
    small = cv2.resize(hi, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    small = cv2.GaussianBlur(small, (0, 0), 7)
    return img + amount * cv2.resize(small, (W, H), interpolation=cv2.INTER_LINEAR) * np.array([1.0, 0.92, 0.78], np.float32)


def frame(n):
    t = n / FPS
    img = scene_frame(n)
    img = top_bar(img, n)
    s, dx, dy, rot, ca, fl, zb = hits(t)
    if zb > 0.01:
        img = fx.zoom_blur(img, zb, cx=540, cy=880)
    if abs(s - 1) > 1e-4 or abs(dx) + abs(dy) > 0.05:
        img = fx.warp(img, fx.camera_matrix(scale=s, cx=540, cy=880, dx=dx, dy=dy, rot=rot))
    if ca > 0.3:
        img = fx.chroma(img, ca)
    img = bloom(img)
    if fl > 0.004:
        img = fx.flash(img, WARM, fl)
    img = fx.vignette(img, 0.20)
    img = fx.grain(img, n, 0.011)
    return np.clip(img, 0, 1)


def part(i, k):
    os.makedirs(OUT, exist_ok=True)
    lo, hi = N * i // k, N * (i + 1) // k
    path = os.path.join(OUT, "part%d.mp4" % i)
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS),
           "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "10", "-pix_fmt", "yuv420p", "-colorspace", "bt709",
           "-color_primaries", "bt709", "-color_trc", "bt709", path]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for n in range(lo, hi):
        p.stdin.write((frame(n) * 255 + 0.5).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait()
    print("part", i, lo, hi, "done")


def join(k):
    lst = os.path.join(OUT, "parts.txt")
    open(lst, "w").write("".join("file 'part%d.mp4'\n" % i for i in range(k)))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    os.path.join(OUT, "picture.mp4")], check=True)
    print("joined", os.path.join(OUT, "picture.mp4"))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--part"); ap.add_argument("--join", type=int); ap.add_argument("--still", type=int, nargs="*")
    a = ap.parse_args()
    if a.part:
        i, k = map(int, a.part.split("/")); part(i, k)
    elif a.join:
        join(a.join)
    elif a.still is not None:
        os.makedirs(OUT, exist_ok=True)
        for n in a.still:
            cv2.imwrite(os.path.join(OUT, "still_%04d.jpg" % n), cv2.cvtColor((frame(n) * 255).astype(np.uint8), cv2.COLOR_RGB2BGR))
