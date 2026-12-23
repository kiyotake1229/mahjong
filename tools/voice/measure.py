# できた声を数字で見る（耳の代わりにはならない。長さ・音量・声の高さ・無音・音割れだけ）
# 使い方: python measure.py <フォルダ または wav>...   → 表を出す。 --json で JSON
import sys, json, math
from pathlib import Path
import numpy as np
import soundfile as sf


def f0_track(x, sr, fmin=60, fmax=420):
    """自己相関で、声の高さ（Hz）を 10ms ごとに出す。声でない所は 0"""
    win = int(sr * 0.04); hop = int(sr * 0.01)
    lo = int(sr / fmax); hi = int(sr / fmin)
    out = []
    for s in range(0, max(1, len(x) - win), hop):
        f = x[s:s + win]
        if len(f) < win: break
        f = f - f.mean()
        e = float((f * f).sum())
        if e < 1e-4 * win:   # 小さすぎる
            out.append(0.0); continue
        ac = np.correlate(f, f, mode="full")[win - 1:]
        ac = ac / (ac[0] + 1e-12)
        seg = ac[lo:hi]
        k = int(seg.argmax()); v = float(seg[k])
        out.append(sr / (k + lo) if v > 0.45 else 0.0)
    return np.array(out)


def measure(p):
    x, sr = sf.read(str(p), always_2d=True)
    x = x.mean(axis=1).astype(np.float64)
    n = len(x)
    if n == 0:
        return dict(file=str(p), sr=sr, dur=0)
    # 16k に落として高さを見る（速くするため）
    step = max(1, sr // 16000)
    xs = x[::step]; srs = sr / step
    peak = float(np.abs(x).max())
    rms = float(np.sqrt((x * x).mean()))
    fr = int(sr * 0.02)
    env = np.array([np.sqrt((x[i:i + fr] ** 2).mean()) for i in range(0, n - fr, fr)]) if n > fr else np.array([rms])
    thr = max(env.max() * 0.06, 1e-4)
    on = np.where(env > thr)[0]
    lead = float(on[0] * 0.02) if len(on) else 0.0
    tail = float((len(env) - 1 - on[-1]) * 0.02) if len(on) else 0.0
    voiced = float(len(on) * 0.02)
    gaps = 0; g = 0   # 途中の長い無音（0.35秒より長い）
    if len(on):
        for v in env[on[0]:on[-1] + 1]:
            if v <= thr: g += 1
            else:
                if g * 0.02 > 0.35: gaps += 1
                g = 0
    f0 = f0_track(xs, srs)
    v = f0[f0 > 0]
    return dict(file=Path(p).name, sr=sr, dur=round(n / sr, 2), lead=round(lead, 2), tail=round(tail, 2),
                sound=round(voiced, 2), gaps=gaps, peak=round(peak, 3),
                rms_db=round(20 * math.log10(rms + 1e-9), 1),
                clip=int((np.abs(x) > 0.999).sum()),
                f0=round(float(np.median(v)), 0) if len(v) else 0,
                f0_lo=round(float(np.percentile(v, 10)), 0) if len(v) else 0,
                f0_hi=round(float(np.percentile(v, 90)), 0) if len(v) else 0,
                voiced_pct=round(100 * len(v) / max(1, len(f0))))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    files = []
    for a in args:
        p = Path(a)
        files += sorted(p.rglob("*.wav")) if p.is_dir() else [p]
    rows = [measure(p) for p in files]
    if "--json" in sys.argv:
        print(json.dumps(rows, ensure_ascii=False)); return
    cols = ["file", "dur", "lead", "tail", "sound", "gaps", "peak", "rms_db", "clip", "f0", "f0_lo", "f0_hi", "voiced_pct"]
    print("\t".join(cols))
    for r in rows:
        print("\t".join(str(r.get(c, "")) for c in cols))


if __name__ == "__main__":
    main()
