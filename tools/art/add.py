# 使い方: python3 add.py <id> <try番号> <seed> [追加の文]  → jobs.jsonl に1本足す（出力 b/try/<id>_<n>.png）
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
import json,sys
from A import person
i,n,s=sys.argv[1],sys.argv[2],int(sys.argv[3]);ex=sys.argv[4] if len(sys.argv)>4 else ''
open('jobs.jsonl','a').write(json.dumps({'o':'b/try/%s_%s.png'%(i,n),'id':i,'seed':s,'extra':ex,'p':person(i,ex)},ensure_ascii=False)+'\n')
