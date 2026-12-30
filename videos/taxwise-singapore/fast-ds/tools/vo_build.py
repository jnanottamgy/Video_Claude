"""The FAST-DS reel's voiceover: each line synthesised separately (Kokoro af_heart via `hyperframes tts`),
trimmed and laid out with chosen pauses, then word-timed with local Whisper.

  python3 tools/vo_build.py   ->  audio/vo.wav (48 kHz), vo_timing.json (line spans + Whisper words)
"""
import json, os, subprocess
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
START = 0.30                                    # first word inside half a second
GAP = {"L1a": 0.38, "L1b": 0.50, "L2": 0.32, "L3": 0.40, "L4": 0.28, "L5": 0.40, "L6": 0.40, "L7": 0.0}
TAIL = 2.2                                      # the end card holds after the last word


def load(p):
    x, sr = sf.read(p, always_2d=True)
    x = x.mean(1)
    if sr != SR:
        x = resample_poly(x, SR, sr)
    env = np.convolve(np.abs(x), np.ones(480) / 480, "same")
    on = np.nonzero(env > 10 ** (-42 / 20))[0]
    a, b = max(0, on[0] - int(0.03 * SR)), min(len(x), on[-1] + int(0.06 * SR))
    return x[a:b]


def main():
    lines = json.load(open(os.path.join(HERE, "vo_lines.json")))
    parts, t, spans = [], START, []
    for ln in lines:
        x = load(os.path.join(HERE, "audio/lines", ln["id"] + ".wav"))
        spans.append(dict(id=ln["id"], text=ln["text"], t0=round(t, 3), t1=round(t + len(x) / SR, 3)))
        parts.append((t, x))
        t += len(x) / SR + GAP[ln["id"]]
    total = t + TAIL
    out = np.zeros(int(total * SR))
    for t0, x in parts:
        i = int(t0 * SR)
        out[i:i + len(x)] += x
    out *= 0.89 / (np.abs(out).max() + 1e-9)
    sf.write(os.path.join(HERE, "audio/vo.wav"), out.astype(np.float32), SR, subtype="FLOAT")
    # word times from local Whisper (free; the model downloads from openaipublic.azureedge.net)
    subprocess.run(["whisper", os.path.join(HERE, "audio/vo.wav"), "--model", "small.en", "--word_timestamps", "True",
                    "--output_format", "json", "--output_dir", os.path.join(HERE, "audio"), "--language", "en", "--fp16", "False"],
                   check=True, capture_output=True)
    wj = json.load(open(os.path.join(HERE, "audio/vo.json")))
    words = [dict(w=w["word"].strip(), t0=round(w["start"], 3), t1=round(w["end"], 3)) for s in wj["segments"] for w in s["words"]]
    json.dump(dict(duration=round(total, 3), lines=spans, words=words), open(os.path.join(HERE, "vo_timing.json"), "w"), indent=1,
              ensure_ascii=False)
    print("vo", round(total, 2), "s")
    for s in spans:
        print(f'{s["t0"]:6.2f}-{s["t1"]:6.2f}  {s["text"]}')
    print(" ".join(f'{w["w"]}@{w["t0"]}' for w in words))


if __name__ == "__main__":
    main()
