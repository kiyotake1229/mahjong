# 使い方: python3 add_s.py <id> <try番号> <seed> [追加の文]  → sjobs.jsonl に1本足す（出力 s/try/<id>_<n>.png）
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
import json,sys
from S import S,scene
i,n,s=sys.argv[1],sys.argv[2],int(sys.argv[3]);ex=sys.argv[4] if len(sys.argv)>4 else ''
w,h=S[i][0],S[i][1]
open('sjobs.jsonl','a').write(json.dumps({'o':'s/try/%s_%s.png'%(i,n),'id':i,'seed':s,'w':w,'h':h,'extra':ex,'p':scene(i,ex)},ensure_ascii=False)+'\n')
