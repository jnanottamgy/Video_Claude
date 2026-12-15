"""Map the supplied instrumental: tempo, beat grid, bar phase, and per-beat energy in three bands.

    python3 why-singapore/tools/music_map.py      ->  renders/us_reel/analysis/music_map.json, music_map.png
"""
import json, os, sys
import numpy as np, soundfile as sf, librosa
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A = os.path.join(HERE, "renders/us_reel/analysis")
y, sr = sf.read(os.path.join(A, "song.wav"), always_2d=True)
mono = y.mean(1).astype(np.float32)
y22 = librosa.resample(mono, orig_sr=sr, target_sr=22050); sr2 = 22050
hop = 256
oenv = librosa.onset.onset_strength(y=y22, sr=sr2, hop_length=hop, aggregate=np.median)
tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr2, hop_length=hop, tightness=400)
bt = librosa.frames_to_time(beats, sr=sr2, hop_length=hop)
tempo = float(np.atleast_1d(tempo)[0])
# band energies (dB) on a 10 ms grid
S = np.abs(librosa.stft(y22, n_fft=2048, hop_length=220)) ** 2
f = librosa.fft_frequencies(sr=sr2, n_fft=2048)
tt = librosa.frames_to_time(np.arange(S.shape[1]), sr=sr2, hop_length=220)
def band(lo, hi):
    return 10 * np.log10(S[(f >= lo) & (f < hi)].sum(0) + 1e-10)
low, mid, high = band(20, 150), band(150, 2000), band(2000, 11000)
rms = 10 * np.log10((S.sum(0)) + 1e-10)
def at(sig, t0, t1):
    m = (tt >= t0) & (tt < t1)
    return float(np.mean(sig[m])) if m.any() else -120.0
per = []
for i, b in enumerate(bt):
    e = bt[i + 1] if i + 1 < len(bt) else b + 60 / tempo
    per.append(dict(i=i, t=round(float(b), 3), low=round(at(low, b, e), 1), mid=round(at(mid, b, e), 1),
                    high=round(at(high, b, e), 1), all=round(at(rms, b, e), 1)))
json.dump(dict(tempo=tempo, beats=[round(float(b), 4) for b in bt], per_beat=per),
          open(os.path.join(A, "music_map.json"), "w"), indent=0)
print("tempo", round(tempo, 3), "beats", len(bt), "first", bt[:6].round(3), "median ibi", np.median(np.diff(bt)).round(4))
fig, ax = plt.subplots(4, 1, figsize=(30, 12), sharex=True)
ax[0].plot(tt, low, lw=0.4); ax[0].set_ylabel("low <150")
ax[1].plot(tt, mid, lw=0.4); ax[1].set_ylabel("mid")
ax[2].plot(tt, high, lw=0.4); ax[2].set_ylabel("high")
ax[3].plot(librosa.frames_to_time(np.arange(len(oenv)), sr=sr2, hop_length=hop), oenv, lw=0.4); ax[3].set_ylabel("onset")
for a in ax:
    for b in bt[::4]:
        a.axvline(b, color="r", lw=0.3, alpha=0.5)
ax[3].set_xticks(np.arange(0, tt[-1], 5))
plt.tight_layout(); plt.savefig(os.path.join(A, "music_map.png"), dpi=60)
