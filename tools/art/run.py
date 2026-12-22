# jobs.jsonl を上から1本ずつ生成する（できている物は飛ばす）。STOP があれば止まる。PID は gen.pid
import json,os,sys,time,shutil
T=os.path.dirname(os.path.abspath(__file__))+'/';sys.path.insert(0,T);os.chdir(T)   # gen.py は同じ所に置く
from gen import z
open(T+'gen.pid','w').write(str(os.getpid()))
bad=set()
while not os.path.exists(T+'STOP'):
    if shutil.disk_usage(T).free<5*2**30: open(T+'times.log','a').write('DISK LOW stop\n');break
    js=[json.loads(l) for l in open(T+'jobs.jsonl') if l.strip()]
    j=next((j for j in js if not os.path.exists(T+j['o']) and j['o'] not in bad),None)
    if not j: time.sleep(15); continue
    t=time.time()
    ok=z(j['p'],T+j['o'],j.get('w',704),j.get('h',832),j.get('seed',11),j.get('steps',8))
    if not ok: bad.add(j['o'])
    open(T+'times.log','a').write('%s %s %.1fs seed=%s\n'%('OK' if ok else 'NG',j['o'],time.time()-t,j.get('seed',11)))
