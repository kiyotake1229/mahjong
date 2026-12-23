# 試聴ページを作る（音は中に埋め込む。自動では鳴らない。押した物だけ鳴る）
#   出力: out/声の試聴.html
import json, base64, html
from pathlib import Path

ROOT = Path.home() / ".cache/sui-voice"
P = ROOT / "out/pack"
EV = {"start": "対局の始め", "myRiichi": "あなたがリーチした時", "riichi": "自分がリーチした時（「リーチ」の後に続けて）", "win": "あがった時",
      "winHero": "あなたからあがった時", "lose": "振り込んだ時", "heroTsumo": "あなたがツモった時", "call": "鳴いた時（宣言の後に続けて）",
      "draw": "流局", "south": "南場に入った時"}
CALL = {"riichi": "リーチ", "ron": "ロン", "tsumo": "ツモ", "pon": "ポン", "chi": "チー", "kan": "カン"}


def au(rel):
    b = base64.b64encode((P / rel).read_bytes()).decode()
    return f'<audio controls preload="none" src="data:audio/mp4;base64,{b}"></audio>'


def main():
    info = json.loads((P / "pack.json").read_text(encoding="utf-8"))
    picks = json.loads((ROOT / "work/picks.json").read_text(encoding="utf-8")) if (ROOT / "work/picks.json").exists() else {}
    h = ["""<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>雀荘「翠」 声の試聴</title>
<style>
body{margin:0;background:#efe6cf;color:#2b2118;font:16px/1.7 "Hiragino Mincho ProN","Yu Mincho",serif}
main{max-width:860px;margin:0 auto;padding:28px 20px 80px}
h1{font-size:26px;margin:0 0 6px}h2{font-size:22px;margin:44px 0 4px;padding-top:18px;border-top:2px solid #2b2118}
h3{font-size:16px;margin:26px 0 6px}
p{margin:6px 0}.memo{font-size:14px;color:#5a4a3a}
table{border-collapse:collapse;width:100%}td{padding:7px 6px;border-bottom:1px solid #cbbf9f;vertical-align:middle}
td.t{width:46%}td.k{width:20%;font-size:13px;color:#5a4a3a}
audio{height:34px;width:100%;max-width:300px}
.warn{color:#a3301f;font-size:13px}
</style><main>
<h1>雀荘「翠」 声の試聴</h1>
<p class="memo">音声合成（Irodori-TTS v5-Small）で作った試しの声です。再生の印を押した物だけ鳴ります。作った側は耳で聞けていないので、読み間違い・変な声がまじっているかもしれません。</p>
<p class="memo">見てほしい所：（1）3つの候補のうち、その人に合う声はどれか。（2）台詞の読み方・言い方でおかしい物はどれか。</p>"""]
    for cid, v in info.items():
        h.append(f'<h2>{html.escape(v["name"])}</h2>')
        h.append('<h3>声の候補（同じ文を、別の声で）</h3><table>')
        for i, d in enumerate(v["design"]):
            mark = "　← いま台詞に使っている声" if picks.get(cid) == i + 1 else ""
            h.append(f'<tr><td class="k">候補 {i+1}{mark}</td><td>{au(d["file"])}</td></tr>')
        h.append(f'</table><p class="memo">読んでいる文：{html.escape(v["design"][0]["text"]) if v["design"] else ""}</p>')
        calls = [l for l in v["lines"] if l["key"] in CALL]
        h.append('<h3>宣言</h3><table>')
        for l in calls:
            w = '<span class="warn">（数字の点検で引っかかった候補しか無い）</span>' if l.get("file") and l["ok"] == 0 else ""
            h.append(f'<tr><td class="t">{CALL[l["key"]]} {w}</td><td>{au(l["file"]) if l.get("file") else "まだ無い"}</td></tr>')
        h.append('</table><h3>吹き出しの台詞</h3><table>')
        for l in v["lines"]:
            if l["key"] in CALL: continue
            ev = l["key"].rstrip("0123456789")
            w = '<span class="warn">（数字の点検で引っかかった候補しか無い）</span>' if l.get("file") and l["ok"] == 0 else ""
            say = "" if l["say"] == l["shown"] else f'<br><span class="memo">読む文：{html.escape(l["say"])}</span>'
            h.append(f'<tr><td class="t">{html.escape(l["shown"])}{say} {w}</td><td class="k">{EV.get(ev, ev)}</td><td>{au(l["file"]) if l.get("file") else "まだ無い"}</td></tr>')
        h.append('</table>')
    h.append("</main></html>")
    out = ROOT / "out/声の試聴.html"
    out.write_text("\n".join(h), encoding="utf-8")
    print(out, round(out.stat().st_size / 1024), "KB")


if __name__ == "__main__":
    main()
