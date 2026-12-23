#!/bin/bash
# 重いテストと重ならないように、順番待ちの札（~/.cache/sui-v2/LOCK_TEST）を取ってから声を作る。終わったら必ず返す
L=~/.cache/sui-v2/LOCK_TEST
mkdir -p "$(dirname "$L")"   # 札を置くフォルダが無いと、いつまでも取れない
n=0
until mkdir "$L" 2>/dev/null; do
  n=$((n+1)); [ $((n % 10)) = 1 ] && echo "$(date +%H:%M:%S) 順番待ち"
  sleep 30
done
echo "$(date +%H:%M:%S) 札を取った"
trap 'rmdir "$L" 2>/dev/null; echo "$(date +%H:%M:%S) 札を返した"' EXIT
cd ~/.cache/sui-voice/dl/repo/Irodori-TTS
HF_HOME=~/.cache/sui-voice/hf HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false \
  caffeinate -i .venv/bin/python ~/.cache/sui-voice/work/gen.py "$@"
echo "exit $?"
