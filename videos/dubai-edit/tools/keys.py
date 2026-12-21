"""Keys for the Burj shots (D1, K1): the lit tower and the city are bright and warm against a dark sky, the lasers
bright but blue. Warm light, closed into solid shapes, stands in front of the words written into that sky; the
sky and the lasers stay behind them.
  python3 tools/keys.py [SHOT ...]   ->  renders/cache/matte/<shot>/<frame>.png
"""
import os
import sys

import cv2
import numpy as np

import edl_dubai as edl
import look
import render


def main():
    ids = sys.argv[1:] or [s["id"] for s in edl.SHOTS if s.get("matte") == "luma"]
    for sid in ids:
        spec = edl.SPECS[sid]
        d = os.path.join(render.CACHE, "matte", sid)
        os.makedirs(d, exist_ok=True)
        n = 0
        for f in range(spec["F0"] - spec.get("_pre", 0), spec["F1"] + spec.get("_post", 0)):
            out = os.path.join(d, f"{f:05d}.png")
            if os.path.exists(out):
                continue
            img = render.base(spec, f / render.FPS, f)
            L = look.luma(img)
            # lit and not laser-blue: the lasers stay behind the words, the tower and the city in front
            warm = np.clip(1 - (img[..., 2] - img[..., 0] - 0.06) / 0.12, 0, 1)
            m = (np.clip((L - 0.11) / 0.1, 0, 1) * warm > 0.5).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (41, 41)))
            # solid: whatever dark patch the sky cannot reach (from the top edge) is part of the tower
            sky = np.zeros((m.shape[0] + 2, m.shape[1] + 2), np.uint8)
            ff = m.copy()
            for x in range(0, m.shape[1], 8):
                if ff[0, x] == 0:
                    cv2.floodFill(ff, sky, (x, 0), 2)
            m = (ff != 2).astype(np.uint8)
            m = cv2.morphologyEx(m, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))
            m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.0)
            cv2.imwrite(out, (m * 255 + 0.5).astype(np.uint8))
            n += 1
        print(sid, n, "frames", flush=True)


if __name__ == "__main__":
    main()
