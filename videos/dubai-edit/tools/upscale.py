"""4x AI upscale (Real-ESRGAN realesr-general-x4v3, on the CPU) of the shots that only survive as small letterboxed
strips in the uploaded edit (the mirror selfies and the flag selfie are 720x408), so their full-screen vertical crops
stay sharp instead of a 4.7x blur.

  python3 tools/upscale.py S21 0.0 3.4 S21X     ->  renders/src/in/IMG_S21X.mp4  (2880x1632, the range from 0)
A little of a plain bicubic upscale is mixed back in (15%) so hair keeps some natural texture instead of the
model's painted strands; the render adds grain on top.
Weights: /root/sr-models/realesr-general-x4v3.pth (github.com/xinntao/Real-ESRGAN, release v0.2.5.0).
"""
import os, subprocess, sys, time
import numpy as np, torch, torch.nn as nn, torch.nn.functional as F

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "renders/src/in")
WEIGHTS = "/root/sr-models/realesr-general-x4v3.pth"


class SRVGGNetCompact(nn.Module):
    """The compact Real-ESRGAN network: 32 conv+PReLU layers at low resolution, then a pixel shuffle, learning the
    residual over a nearest-neighbour upscale."""
    def __init__(self, feat=64, convs=32, up=4):
        super().__init__()
        self.up = up
        body = [nn.Conv2d(3, feat, 3, 1, 1), nn.PReLU(feat)]
        for _ in range(convs):
            body += [nn.Conv2d(feat, feat, 3, 1, 1), nn.PReLU(feat)]
        body += [nn.Conv2d(feat, 3 * up * up, 3, 1, 1)]
        self.body = nn.ModuleList(body)
        self.ps = nn.PixelShuffle(up)

    def forward(self, x):
        out = x
        for m in self.body:
            out = m(out)
        return self.ps(out) + F.interpolate(x, scale_factor=self.up, mode="nearest")


def model():
    net = SRVGGNetCompact()
    net.load_state_dict(torch.load(WEIGHTS, map_location="cpu", weights_only=True)["params"])
    return net.eval()


def main():
    clip, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
    name = sys.argv[4] if len(sys.argv) > 4 else clip + "X"
    src = os.path.join(SRC, f"IMG_{clip}.mp4")
    w, h = [int(v) for v in subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                            "stream=width,height", "-of", "csv=p=0", src], capture_output=True, text=True).stdout.split(",")]
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-i", src, "-t", f"{t1 - t0:.3f}", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)
    out = os.path.join(SRC, f"IMG_{name}.mp4")
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w * 4}x{h * 4}",
                            "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "12", "-pix_fmt", "yuv420p",
                            "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", out], stdin=subprocess.PIPE)
    torch.set_num_threads(int(os.environ.get("SR_THREADS", "4")))
    net = model()
    t = time.time()
    with torch.inference_mode():
        for i, fr in enumerate(frames):
            x = torch.from_numpy(fr.astype(np.float32) / 255).permute(2, 0, 1)[None]
            y = net(x).clamp(0, 1)
            y = (0.85 * y + 0.15 * F.interpolate(x, scale_factor=4, mode="bicubic", align_corners=False)).clamp(0, 1)
            y = y[0].permute(1, 2, 0).numpy()
            enc.stdin.write((y * 255 + 0.5).astype(np.uint8).tobytes())
            if i % 10 == 0:
                print(f"{name}: {i + 1}/{len(frames)} frames, {(time.time() - t) / (i + 1):.1f} s/frame", flush=True)
    enc.stdin.close(); enc.wait()
    print(out, len(frames), "frames")


if __name__ == "__main__":
    main()
