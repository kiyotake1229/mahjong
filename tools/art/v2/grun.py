# v2/v2jobs.jsonl を上から1本ずつ作る。できている物は飛ばす（途中から再開できる）。STOP_V2 があれば次の1枚の前に止まる
#  nohup caffeinate -i nice -n 10 python3 ~/.cache/mj-art/anime/v2/grun.py >> ~/.cache/mj-art/anime/v2/grun.out 2>&1 &
import json,os,sys,time,shutil,subprocess
T=os.path.expanduser('~/.cache/mj-art/anime/');A=T+'v2/';os.chdir(T);sys.path.insert(0,os.path.expanduser('~/.cache/mj-art/'))
from gen import z,k
def st(s): open(A+'STATUS.md','a').write(time.strftime('- %m-%d %H:%M ')+s+'\n')
try:   # 二重に始めない
    p=int(open(A+'gen.pid').read())
    if p!=os.getpid() and 'grun.py' in subprocess.run(['ps','-p',str(p),'-o','command='],capture_output=True,text=True).stdout: print('もう動いている',p);sys.exit(1)
except (OSError,ValueError): pass
open(A+'gen.pid','w').write(str(os.getpid()))
st('開始（PID %d）'%os.getpid())
fail={}
while True:
    if os.path.exists(T+'STOP_V2'): st('STOP_V2 があるので止まった');break
    if shutil.disk_usage(T).free<5*2**30: st('空き容量が 5GB を切ったので止まった');break
    js=[json.loads(l) for l in open('v2/v2jobs.jsonl') if l.strip()]
    j=next((j for j in js if not os.path.exists(j['o']) and fail.get(j['o'],0)<2),None)
    if not j: st('全部終わった。できなかった物: '+('・'.join(o for o,n in fail.items() if n>=2) or 'なし'));break
    t=time.time();tmp='v2/tmp/now.png'
    if os.path.exists(tmp): os.remove(tmp)
    ok=k(j['p'],T+tmp,[T+r for r in j['refs']],j['w'],j['h'],j['seed'],4) if j['m']=='k' else z(j['p'],T+tmp,j['w'],j['h'],j['seed'],8)
    if ok: os.replace(tmp,j['o'])
    else: fail[j['o']]=fail.get(j['o'],0)+1
    s=time.time()-t;n=sum(os.path.exists(x['o']) for x in js)
    st('%d/%d枚　%s　%s　%.0f秒'%(n,len(js),j['name'],'できた' if ok else '失敗（%d回目）'%fail[j['o']],s))
