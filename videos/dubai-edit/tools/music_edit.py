"""The Dubai edit's music: 38.5 s of "NIGHTS LIKE THIS" (The Kid LAROI), from the end of the intro to the end of
the first chorus, with the last word left to echo out.

The song (measured): 142.56 BPM in eighths, so a quarter-note beat of 0.84176 s (half-time feel): kick on 1, snare
on 2 and 4. The intro pads stop dead at 12.80, silence until the drop at 13.511, where the beat and the vocal come in
together ("Hold my hand until you turn to ashes", 14.24-16.3). The chorus "It's nights like this" lands at 40.08
and its last line "It's nights like this." ends at about 48.4.
  reel  0.00-36.75  <- song 11.80-48.55   (the drop at reel 1.711)
  reel 36.75-38.50  the last half-second ("...this") echoing away in a dark hall
    python3 tools/music_edit.py  ->  renders/audio/music.wav, tools/beats.json
"""
import json, os
import numpy as np, soundfile as sf
from scipy.signal import fftconvolve, butter, sosfiltfilt

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR, S0, S1, END = 48000, 11.80, 48.55, 38.50
DROP, Q = 13.511, 0.84176


def main():
    y, sr = sf.read(os.path.join(HERE, "renders/analysis/song.wav"), always_2d=True)
    assert sr == SR
    out = np.zeros((int(END * SR), 2))
    a, b = int(S0 * SR), int(S1 * SR)
    seg = y[a:b].copy()
    seg[:480] *= np.linspace(0, 1, 480)[:, None]
    n = int(0.12 * SR); seg[-n:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, n)))[:, None]
    out[:len(seg)] = seg
    # the echo: the last 0.7 s through a long dark hall, mid/high only, fading over 1.7 s
    src = y[b - int(0.7 * SR):b].copy()
    src *= np.hanning(len(src) * 2)[len(src):, None] ** 0.3
    src = sosfiltfilt(butter(2, 200, "high", fs=SR, output="sos"), src, axis=0)
    rng = np.random.default_rng(21); L = int(2.6 * SR); tt = np.arange(L) / SR
    ir = rng.standard_normal((L, 2)) * np.exp(-tt / 0.8)[:, None]
    ir = sosfiltfilt(butter(2, 4500, "low", fs=SR, output="sos"), ir, axis=0); ir[:int(0.03 * SR)] = 0
    wet = np.stack([fftconvolve(src[:, c], ir[:, c]) for c in range(2)], 1)
    wet *= 0.5 * np.sqrt((y[b - int(0.7 * SR):b] ** 2).mean()) / (np.sqrt((wet[:int(0.8 * SR)] ** 2).mean()) + 1e-12)
    i0 = len(seg) - int(0.7 * SR)
    m = min(len(wet), len(out) - i0); out[i0:i0 + m] += wet[:m]
    out[-int(0.08 * SR):] *= np.linspace(1, 0, int(0.08 * SR))[:, None]
    os.makedirs(os.path.join(HERE, "renders/audio"), exist_ok=True)
    sf.write(os.path.join(HERE, "renders/audio/music.wav"), out.astype(np.float32), SR, subtype="FLOAT")
    d = DROP - S0
    beats = [round(d + Q * k, 4) for k in range(-1, 44) if d + Q * k < END]
    lyr = {"hold_my_hand": 14.24, "ashes": 16.08, "passion": 16.24, "casket": 19.44, "basket": 22.88, "asking": 26.32,
           "purpose": 29.52, "down_for_you": 30.32, "forget_it": 32.72, "think_about_you": 34.56, "nothing_else": 36.24,
           "come_over": 37.6, "for_myself": 39.44, "chorus_its": 40.08, "nights": 40.56, "like_this": 41.0,
           "soul": 46.24, "its2": 46.96, "nights2": 47.28, "this2": 48.0}
    json.dump(dict(fps=30, duration=END, song_start=S0, drop=round(d, 4), beat=Q,
                   beats=beats, snares=[b for k, b in enumerate(beats) if (k - 1) % 2 == 1], bars=beats[1::4],
                   silence=[round(12.80 - S0, 3), round(d, 3)], chorus=round(40.08 - S0, 3),
                   lyrics={k: round(v - S0, 3) for k, v in lyr.items()}), open(os.path.join(HERE, "tools/beats.json"), "w"), indent=1)
    print("music", END, "s; drop at reel", round(d, 3), "; chorus at", round(40.08 - S0, 3))


if __name__ == "__main__":
    main()
