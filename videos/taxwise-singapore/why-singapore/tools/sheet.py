"""Contact sheets for review: frames of the finished picture (or of one scene's PNGs) at given reel times.

    python3 why-singapore/tools/sheet.py OUT.jpg 0.0 1.5 4.1 ...          frames of renders/sg_reel/picture/picture.mp4
    python3 why-singapore/tools/sheet.py OUT.jpg --scene why_tax 8.3 9.3   frames of slots/why_tax/renders/png (reel times)
Each tile is labelled with its reel time; tiles are 270x480 (quarter size), 6 per row.
"""
import os, subprocess, sys
import cv2
import numpy as np

PROJ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SCENES = {"why_hook": 0, "why_reveal": 123, "why_tax": 247, "why_zero": 370, "why_start": 494, "why_global": 617,
          "why_aaa": 740, "why_taxwise": 864, "why_end": 1049}
TW, TH, PER = 270, 480, 6


def from_video(t):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.4f" % t, "-i", os.path.join(PROJ, "renders/sg_reel/picture/picture.mp4"),
                          "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(1920, 1080, 3)


def from_scene(name, t):
    n = int(round(t * 30)) - SCENES[name] + 1
    return cv2.imread(os.path.join(PROJ, "slots", name, "renders/png", "frame_%06d.png" % n))


def main():
    out, args = sys.argv[1], sys.argv[2:]
    scene = None
    if args and args[0] == "--scene":
        scene, args = args[1], args[2:]
    tiles = []
    for a in args:
        t = float(a)
        im = from_scene(scene, t) if scene else from_video(t)
        if im is None:
            im = np.zeros((1920, 1080, 3), np.uint8)
        tile = cv2.resize(im, (TW, TH), interpolation=cv2.INTER_AREA)
        cv2.putText(tile, "%.2f" % t, (6, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2, cv2.LINE_AA)
        tiles.append(tile)
    while len(tiles) % PER:
        tiles.append(np.zeros((TH, TW, 3), np.uint8))
    rows = [np.hstack(tiles[i:i + PER]) for i in range(0, len(tiles), PER)]
    cv2.imwrite(out, np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 88])


if __name__ == "__main__":
    main()
