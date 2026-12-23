# 声の「かたまり」を出す（0.01秒ごとの大きさで、0.18秒より長い無音で区切る）
import sys, json
from pathlib import Path
import numpy as np, soundfile as sf

def segs(p, gap=0.18, rel=0.05):
    x, sr = sf.read(str(p), always_2d=True); x = x.mean(axis=1)
    fr = int(sr * 0.01)
    env = np.array([np.sqrt((x[i:i+fr]**2).mean()) for i in range(0, max(1, len(x)-fr), fr)])
    thr = max(env.max() * rel, 1e-4)
    on = env > thr
    out = []; s = None; last = None
    for i, v in enumerate(on):
        if v:
            if s is None: s = i
            elif (i - last) * 0.01 > gap:
                out.append((s * 0.01, (last + 1) * 0.01)); s = i
            last = i
    if s is not None: out.append((s * 0.01, (last + 1) * 0.01))
    # かたまりごとの大きさ（最大に対する dB）
    res = []
    for a, b in out:
        e = env[int(a*100):int(b*100)]
        res.append((round(a, 2), round(b, 2), round(float(20*np.log10(e.max()/env.max()+1e-9)), 0)))
    return res, round(len(x)/sr, 2)

if __name__ == "__main__":
    for a in sys.argv[1:]:
        p = Path(a)
        for f in (sorted(p.rglob("*.wav")) if p.is_dir() else [p]):
            s, d = segs(f)
            print(f.parent.name + "/" + f.name, d, " ".join(f"[{a:.2f}-{b:.2f} {db:.0f}]" for a, b, db in s))
