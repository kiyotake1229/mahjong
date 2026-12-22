# fjobs.jsonl を上から1本ずつ klein で生成する（できている物は飛ばす）。STOP_F があれば止まる。PID は gen.pid
import json,os,sys,time,shutil
T=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,T);os.chdir(T)   # gen.py は同じ所に置く
from gen import k
open(T+'gen.pid','w').write(str(os.getpid()))
bad=set()
while not os.path.exists(T+'STOP_F'):
    if shutil.disk_usage(T).free<5*2**30: open(T+'times.log','a').write('DISK LOW stop\n');break
    js=[json.loads(l) for l in open(T+'fjobs.jsonl') if l.strip()]
    j=next((j for j in js if not os.path.exists(T+j['o']) and j['o'] not in bad),None)
    if not j: time.sleep(15); continue
    t=time.time()
    ok=k(j['p'],T+j['o'],[T+r for r in j['refs']],j.get('w',608),j.get('h',720),j.get('seed',7),j.get('steps',4))
    if not ok: bad.add(j['o'])
    open(T+'times.log','a').write('%s %s %.1fs seed=%s\n'%('OK' if ok else 'NG',j['o'],time.time()-t,j.get('seed',7)))
