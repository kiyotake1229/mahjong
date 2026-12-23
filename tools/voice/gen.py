# 声を作る（Irodori-TTS v5-Small）。モデルは1回だけ読み込む
#   design          : 人物ごとに、説明文から声の候補を N 個作る（out/design/<id>_<n>.wav）
#   lines           : 選んだ声（out/ref/<id>.wav）を手本に、宣言と台詞を作る（out/lines/<id>/<鍵>_<候補>.wav）
# 使い方: python gen.py design|lines [--only master,gen] [--cands 3] [--seed 1000]
import argparse, json, os, sys, time
from pathlib import Path

ROOT = Path.home() / ".cache/sui-voice"
REPO = ROOT / "dl/repo/Irodori-TTS"
sys.path.insert(0, str(REPO))

from irodori_tts.inference_runtime import InferenceRuntime, RuntimeKey  # noqa: E402
from irodori_tts.request import SamplingRequest  # noqa: E402
from irodori_tts.checkpoint import download_hf_checkpoint  # noqa: E402
from irodori_tts.audio_io import save_wav  # noqa: E402


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def load():
    ck = download_hf_checkpoint("Aratako/Irodori-TTS-v5-Small")
    dev = os.environ.get("VOICE_DEVICE", "mps")
    key = RuntimeKey(checkpoint=ck, model_device=dev, codec_device=os.environ.get("VOICE_CODEC", dev))
    t = time.time()
    rt = InferenceRuntime.from_key(key)
    log("loaded", dev, f"{time.time()-t:.1f}s")
    return rt


def synth(rt, req, outs):
    t = time.time()
    r = rt.synthesize(req, log_fn=None)
    for a, o in zip(r.audios, outs):
        save_wav(o, a, r.sample_rate)
    for m in r.messages:
        log("  msg:", m)
    log("  ->", Path(outs[0]).name, f"x{len(r.audios)}", f"{time.time()-t:.1f}s", "seed", r.used_seed,
        "len", ",".join(f"{a.shape[-1]/r.sample_rate:.2f}" for a in r.audios))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["design", "lines"])
    ap.add_argument("--only", default="")
    ap.add_argument("--cands", type=int, default=3)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--keys", default="")   # lines の時、作る鍵をしぼる（例: riichi,start0）
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--fixed", action="store_true")   # 長さを決め打ちにした物（宣言と短い言葉）だけ作る
    a = ap.parse_args()
    cast = json.loads((ROOT / "work/cast.json").read_text(encoding="utf-8"))
    ids = [k for k in cast if not k.startswith("_") and (not a.only or k in a.only.split(","))]
    rt = load()
    if a.mode == "design":
        for i, cid in enumerate(ids):
            c = cast[cid]
            outs = [str(ROOT / f"out/design/{cid}_{n+1}.wav") for n in range(a.cands)]
            if all(os.path.exists(o) for o in outs) and not a.force:
                continue
            log("design", cid)
            synth(rt, SamplingRequest(text=c["ref"], voice_caption=c["voice"], style_caption=c["style"],
                                      num_candidates=a.cands, seed=a.seed + 7 * i), outs)
        return
    want = set(a.keys.split(",")) if a.keys else None
    for i, cid in enumerate(ids):
        c = cast[cid]
        ref = ROOT / f"out/ref/{cid}.wav"
        if not ref.exists():
            log("no ref for", cid, "- skip")
            continue
        jobs = []   # (鍵, 読む文, 話し方)
        for k, v in c["calls"].items():
            jobs.append((k, v[0], v[1], v[2] if len(v) > 2 else None))
        for ev, arr in c["banter"].items():
            for n, v in enumerate(arr):
                if v[1]:
                    jobs.append((f"{ev}{n}", v[1], c["mood"].get(ev, ""), v[2] if len(v) > 2 else None))
        for j, (k, txt, mood, sec) in enumerate(jobs):
            if a.fixed and sec is None:
                continue
            if want and k not in want:
                continue
            outs = [str(ROOT / f"out/lines/{cid}/{k}_{n+1}.wav") for n in range(a.cands)]
            if all(os.path.exists(o) for o in outs) and not a.force:
                continue
            log("line", cid, k, txt)
            synth(rt, SamplingRequest(text=txt, ref_wav=str(ref), style_caption=(c["style"] + mood) if mood else c["style"],
                                      seconds=sec, num_candidates=a.cands, seed=a.seed + 1000 * (i + 1) + j), outs)


if __name__ == "__main__":
    main()
