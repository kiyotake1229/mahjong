# b/<id>.png と FACE.py から c/<id>-calm.png（600x700 透明）と out/<id>-calm.webp を作る。引数で id を絞れる
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
import sys,subprocess,os
from FACE import FACE
ids=sys.argv[1:] or list(FACE)
for i in ids:
    if not os.path.exists('b/%s.png'%i): print('skip',i);continue
    v=','.join(map(str,FACE[i]))
    r=subprocess.run(['./cut3','c/%s-calm.png'%i,'b/%s.png'%i,'-','vision',v],capture_output=True,text=True);print(i,r.stdout.strip().splitlines()[-2:],r.stderr[-200:])
    subprocess.run(['cwebp','-q','86','-alpha_q','100','-quiet','c/%s-calm.png'%i,'-o','out/%s-calm.webp'%i])
