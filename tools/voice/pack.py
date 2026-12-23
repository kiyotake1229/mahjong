# できた候補から1つ選び、前後の無音を切り、音量をそろえ、m4a にする
#   入力: out/lines/<id>/<鍵>_<n>.wav, out/design/<id>_<n>.wav
#   出力: out/pack/<id>-<鍵>.m4a, out/pack/design/<id>_<n>.m4a, out/pack/pack.json（選んだ候補と数字）
# 選び方（耳の代わりにはならない）: 音割れ・無音・声の高さがその人の幅から外れた物を外し、
#   残りのうち「声の出ている長さ」が候補の真ん中に近い物（短すぎ＝途切れ、長すぎ＝言い足し を避ける）
import json, math, subprocess, sys, shutil
from pathlib import Path
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).parent))
from measure import measure  # noqa: E402
from segs import segs  # noqa: E402

ROOT = Path.home() / ".cache/sui-voice"
OUT = ROOT / "out/pack"
TARGET_DB = -20.0   # 声の出ている所の大きさ（RMS）
PEAK = 10 ** (-1.0 / 20)


def active_rms(x, sr):
    fr = int(sr * 0.02)
    env = np.array([np.sqrt((x[i:i + fr] ** 2).mean()) for i in range(0, max(1, len(x) - fr), fr)])
    thr = max(env.max() * 0.06, 1e-4)
    a = env[env > thr]
    return float(np.sqrt((a ** 2).mean())) if len(a) else 1e-6


def trim(x, sr, pre=0.03, post=0.09):
    fr = int(sr * 0.01)
    env = np.array([np.sqrt((x[i:i + fr] ** 2).mean()) for i in range(0, max(1, len(x) - fr), fr)])
    thr = max(env.max() * 0.04, 1e-4)
    on = np.where(env > thr)[0]
    if not len(on):
        return x
    s = max(0, int(on[0] * fr - pre * sr)); e = min(len(x), int((on[-1] + 1) * fr + post * sr))
    y = x[s:e].copy()
    fi = int(sr * 0.006); fo = int(sr * 0.04)
    y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo)
    return y


def to_m4a(x, sr, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    g = (10 ** (TARGET_DB / 20)) / active_rms(x, sr)
    pk = float(np.abs(x).max()) * g
    if pk > PEAK:
        g *= PEAK / pk
    y = x * g
    tmp = dst.with_suffix(".tmp.wav")
    sf.write(str(tmp), y, sr, subtype="PCM_16")
    subprocess.run(["afconvert", "-f", "m4af", "-d", "aac", "-b", "56000", "-c", "1", str(tmp), str(dst)], check=True)
    tmp.unlink()
    return round(20 * math.log10(g), 1), round(len(y) / sr, 2)


def choose(rows, f0rng, is_call):
    ok = []
    for r in rows:
        why = []
        if r["clip"] > 2: why.append("音割れ")
        if r["sound"] < 0.12: why.append("ほぼ無音")
        if is_call and r["sound"] > 1.5: why.append("宣言にしては長い")
        if r["f0"] and not (f0rng[0] * 0.8 <= r["f0"] <= f0rng[1] * 1.25): why.append(f"声の高さ {r['f0']:.0f}Hz")
        r["why"] = why
        if not why: ok.append(r)
    pool = ok or rows
    med = float(np.median([r["sound"] for r in pool]))
    best = min(pool, key=lambda r: (abs(r["sound"] - med), -r["voiced_pct"]))
    return best, len(ok)


def choose_fixed(rows, files, f0rng):
    """長さを決めて作った短い言葉：かたまりが1つで、終わりが切れておらず、声の高さが合う物を選ぶ"""
    for r, f in zip(rows, files):
        sg, dur = segs(f)
        r["segs"] = sg; why = []
        if r["clip"] > 2: why.append("音割れ")
        # 2つまでは、間が 0.3秒より短ければ言葉の中の詰まり（「リー・チ」など）と見る
        if len(sg) > 2 or (len(sg) == 2 and sg[1][0] - sg[0][1] >= 0.3): why.append(f"かたまり{len(sg)}")
        if sg and dur - sg[-1][1] < 0.025: why.append("終わりが切れているかも")
        if sg and sg[0][0] > 0.4: why.append("出だしが遅い")
        if r["f0"] and not (f0rng[0] * 0.8 <= r["f0"] <= f0rng[1] * 1.25): why.append(f"声の高さ {r['f0']:.0f}Hz")
        r["why"] = why
    ok = [r for r in rows if not r["why"]]
    pool = ok or sorted(rows, key=lambda r: len(r["why"]))[:max(1, len(rows) // 2)]
    med = float(np.median([r["sound"] for r in pool]))
    best = min(pool, key=lambda r: (len(r["why"]), abs(r["sound"] - med), -r["voiced_pct"]))
    return best, len(ok)


def cut_first(x, sr, sg):
    """かたまりが2つ以上で、最初の後に 0.25秒より長い無音がある時は、最初のかたまりだけ残す"""
    if len(sg) > 1 and sg[1][0] - sg[0][1] >= 0.25 and sg[0][1] - sg[0][0] >= 0.2:
        return x[:int((sg[0][1] + 0.08) * sr)], True
    return x, False


def main():
    cast = json.loads((ROOT / "work/cast.json").read_text(encoding="utf-8"))
    if OUT.exists():
        shutil.rmtree(OUT)
    info = {}
    for cid, c in cast.items():
        if cid.startswith("_"): continue
        d = ROOT / f"out/lines/{cid}"
        if not d.exists(): continue
        keys = list(c["calls"].keys())
        texts = {k: (c["calls"][k][0], c["calls"][k][0]) for k in keys}
        fixed = {k for k in keys if len(c["calls"][k]) > 2}
        for ev, arr in c["banter"].items():
            for n, v in enumerate(arr):
                if v[1]:
                    keys.append(f"{ev}{n}"); texts[f"{ev}{n}"] = (v[0], v[1])
                    if len(v) > 2: fixed.add(f"{ev}{n}")
        info[cid] = {"name": c["name"], "ref": None, "design": [], "lines": []}
        for p in sorted((ROOT / "out/design").glob(f"{cid}_*.wav")):
            x, sr = sf.read(str(p)); x = x if x.ndim == 1 else x.mean(axis=1)
            m = measure(p); to_m4a(trim(x, sr), sr, OUT / "design" / (p.stem + ".m4a"))
            info[cid]["design"].append({"file": f"design/{p.stem}.m4a", "f0": m["f0"], "text": c["ref"]})
        for k in keys:
            files = sorted(d.glob(f"{k}_*.wav"))
            if not files:
                info[cid]["lines"].append({"key": k, "shown": texts[k][0], "say": texts[k][1], "file": None, "note": "まだ無い"}); continue
            rows = [measure(p) for p in files]
            if k in fixed:
                best, nok = choose_fixed(rows, files, c["f0"])
            else:
                best, nok = choose(rows, c["f0"], k in c["calls"])
            p = d / best["file"]
            x, sr = sf.read(str(p)); x = x if x.ndim == 1 else x.mean(axis=1)
            cut = False
            if k in fixed:
                x, cut = cut_first(x, sr, best["segs"])
            gain, dur = to_m4a(trim(x, sr), sr, OUT / f"{cid}-{k}.m4a")
            info[cid]["lines"].append({"key": k, "shown": texts[k][0], "say": texts[k][1], "file": f"{cid}-{k}.m4a",
                                       "picked": best["file"], "ok": nok, "of": len(rows), "dur": dur, "gain_db": gain,
                                       "f0": best["f0"], "sound": best["sound"], "fixed": k in fixed, "cut": cut,
                                       "cands": [{"file": r["file"], "sound": r["sound"], "f0": r["f0"], "why": r["why"]} for r in rows]})
    (OUT / "pack.json").write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    tot = sum(f.stat().st_size for f in OUT.glob("*.m4a"))
    for cid, v in info.items():
        bad = [l["key"] for l in v["lines"] if l.get("file") and l["ok"] == 0]
        print(cid, "lines", sum(1 for l in v["lines"] if l.get("file")), "全候補が外れ:", bad)
    print("m4a total KB", round(tot / 1024))


if __name__ == "__main__":
    main()
