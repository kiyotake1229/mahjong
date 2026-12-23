# 人物の声の作り方（試し）

`voice/*.m4a`（75本。マスター・ゲン・トメ）を作った時の道具と手順。2026-12-24（docs #0083）。

**この声は、作った側も点検した側も、耳では聞いていない。** 選んだ根拠は数字（長さ・音量・声の高さ・無音・音割れ）だけ。読み間違い・変な抑揚・年齢に合わない声が残っているかもしれない。

## 何で作ったか

Mac（Apple シリコン）の中だけで作った。文や音を外へ送っていない（ダウンロードだけ、ネットを使う）。

| 物 | 入手先 | 大きさ |
|---|---|---|
| uv 0.14.0（Python の道具箱） | GitHub `astral-sh/uv` | |
| Irodori-TTS のコード | GitHub `Aratako/Irodori-TTS`（コミット `92a16b7`） | |
| 声のモデル | Hugging Face `Aratako/Irodori-TTS-v5-Small` | 4.7GB |
| 音に戻す部品 | Hugging Face `Aratako/Semantic-DACVAE-Japanese-32dim` | 約430MB |
| 透かしの部品 | Hugging Face `sony/silentcipher` | 約70MB |

合わせて約7.4GB。置き場は `~/.cache/sui-voice/`（Dropbox にもリポジトリにも入れない。消しても、アプリは困らない）。

- **ライセンス**：コードは MIT（中の `LICENSE` で確かめた）。モデルも MIT（作った時の記録による。モデルのページは、この文書を書く時に見直していない）。作った声は、アプリに入れて配れる
- **透かし**：作った音には、聞こえない印（SilentCipher。「合成した音」と分かる物）が入る。外していない。切り詰め・音量の調整・m4a への変換の後も読み取れるかは、確かめていない
- 声は説明文だけから作った。実在の人の声を手本にしていない

## ファイル

| ファイル | 中身 |
|---|---|
| `cast.json` | 人物ごとの声の説明文・話し方・台詞（画面の文と、実際に読む文）・長さの決め打ち |
| `gen.py` | 声を作る。`design`＝声の候補、`lines`＝選んだ声で全部の台詞 |
| `measure.py`・`segs.py` | できた声の長さ・音量・高さ・無音・音割れ、音のかたまりを数字で見る |
| `pack.py` | 候補から1本ずつ選び、前後の無音を切り、大きさを −20dBFS にそろえて m4a（AAC 56kbps・モノラル・48kHz）にする |
| `page.py`・`picks.json` | 試聴ページを作る。`picks.json` は、今使っている声の候補の番号 |
| `locked.sh` | `gen.py` を、ほかの重いテストと重ならないように順番待ちして流す |
| `check.sh` | `voice/`・`index.html` の `VOICE_PACK`・`sw.js` の一覧・台詞の文が合っているか、名前の取り違え・空のファイルが無いかを確かめる（声の中身は聞かないと分からない） |

`check.sh` のほかは作業場の写しで、中のパスは `~/.cache/sui-voice/` を指している（`cast.json` は `~/.cache/sui-voice/work/cast.json` を読む）。使う時は、そこへ写してから動かす。

## 入れ方

```bash
mkdir -p ~/.cache/sui-voice/{work,dl/repo,out/ref}
cp tools/voice/*.py tools/voice/*.sh tools/voice/*.json ~/.cache/sui-voice/work/
cd ~/.cache/sui-voice/dl/repo
git clone https://github.com/Aratako/Irodori-TTS.git && cd Irodori-TTS && git checkout 92a16b7
uv sync --extra cpu          # Mac は cpu を選ぶ（中で GPU も使える）
```

モデルは、初めて動かした時に自動で取る。**初回だけ**、`locked.sh` の `HF_HUB_OFFLINE=1` を外す（外さないと取りに行けずに止まる）。置き場は同じ行の `HF_HOME` で決まる。

## 作る順

```bash
W=~/.cache/sui-voice/work; O=~/.cache/sui-voice/out; PY=~/.cache/sui-voice/dl/repo/Irodori-TTS/.venv/bin/python
$W/locked.sh design --cands 3                       # 1. 声の候補を3つずつ → out/design/
cp $O/design/master_1.wav $O/ref/master.wav         # 2. 声を選ぶ（全員分。写していない人は、次で飛ばされる。番号は picks.json にも書く）
cp $O/design/gen_1.wav    $O/ref/gen.wav
cp $O/design/tome_3.wav   $O/ref/tome.wav
$W/locked.sh lines --cands 3                        # 3. 選んだ声で全部の台詞 → out/lines/（人物をしぼる: --only gen）
$W/locked.sh lines --fixed --cands 5 --seed 2000    #    短い言葉だけ、候補を増やして作る（作り直しは --force）
$PY $W/pack.py                                      # 4. 1本ずつ選んで m4a に → out/pack/
$PY $W/page.py                                      # 5. 試聴ページ → out/声の試聴.html
```

今の声の番号：マスター 1、ゲン 1、トメ 3。

- **短い言葉は、長さを決め打ちにした**（`cast.json` の3つ目の数字。秒）。モデルに任せると「ロン」などの長さを長く見積もり、後ろに余計な音が付くため
- **選び方**（`pack.py`）：音割れ・ほぼ無音・声の高さがその人の幅から外れた物を外し、残りのうち長さが真ん中の物。短い言葉は、音のかたまりの数と、終わりが切れていないかも見る
- 読み間違えそうな語は、読む文だけ仮名にした（河→かわ、流局→りゅうきょく、南場→ナンバ など）
- リーチの台詞とトメの「ポン！ 好きなのよ。」は、頭の「リーチ。」「ポン！」を抜いて読んでいる。宣言の声に続けて鳴り、1つの文になる

## アプリへ入れる・差し替える

1. m4a を `voice/` へ写す（`<人物>-<鍵>.m4a`。鍵は宣言が `riichi ron tsumo pon chi kan`、台詞が `<出来事><番号>`）
   ```bash
   cp ~/.cache/sui-voice/out/pack/*.m4a voice/
   ```
2. 増やした・減らした時は、`index.html` の `VOICE_PACK` と `sw.js` の `VOICE_KEYS` を直す。**同じ名前で差し替えるだけなら、どちらも直さなくてよい**
3. `sw.js` の `CACHE`（`mahjong-vNN`）を1つ上げる。上げないと、前に開いた端末では古い声のまま
4. `~/.cache/sui-voice/work/cast.json` を `tools/voice/cast.json` へ写す
5. `bash tools/voice/check.sh` が OK になることを確かめる

## 人を足す時

1. `cast.json` に人物を足す。`voice`＝だれの声か、`style`＝話し方、`ref`＝声を決める時に読む文（8〜10秒）、`f0`＝声の高さの幅、`calls`＝宣言、`banter`＝`index.html` の `BANTER` と同じ並びの台詞（`[画面の文, 読む文]`。読む文を空にすると声なし）、`mood`＝場面ごとの言い方
2. 名前（`{n}`）が入る文は、読む文を空にする。`VOICE_PACK` では `null`
3. 上の「作る順」を `--only <人物>` で流し、「アプリへ入れる」をする。設定の説明に出る名前は、`VOICE_PACK` にいる人から自動で作られる
