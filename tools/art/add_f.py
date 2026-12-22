# 表情の作り直しを足す: python3 add_f.py <id> <face> <n> <seed> [指示の差し替え（表情の文）] [+足す文]
#  例: python3 add_f.py master angry 2 8 "looks stern" "+Keep his beard."
import json,sys,os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
import FK
i,f,n,s=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
if len(sys.argv)>5 and sys.argv[5] and not sys.argv[5].startswith('+'): FK.X[(i,f)]=sys.argv[5]
p=FK.prompt(i,f)+''.join(' '+a[1:] for a in sys.argv[5:] if a.startswith('+'))
open('fjobs.jsonl','a').write(json.dumps({'o':'f/try/%s-%s_%d.png'%(i,f,n),'p':p,'refs':['b/%s.png'%i],'seed':s},ensure_ascii=False)+'\n');print(p)
