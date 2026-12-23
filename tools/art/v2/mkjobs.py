# v2/v2jobs.jsonl を作り直す（並び＝流す順）。できている絵（出力の png がある物）は grun.py が飛ばす
#  python3 v2/mkjobs.py
import json,os,sys
T=os.path.expanduser('~/.cache/mj-art/anime/');os.chdir(T);sys.path[:0]=[T+'v2',T]
import SN,EV,FV
from PIL import Image
J=[]
def add(o,g,m,p,seed,refs=(),w=0,h=0,use=''): J.append(dict(name=os.path.basename(o)[:-4],g=g,o=o,m=m,p=p,seed=seed,refs=list(refs),w=w,h=h,use=use))
# 1. 会話用の近い背景（1か所2枚。先に全部の1枚目、次に2枚目）
MODE=json.load(open('v2/sn_mode.json'))   # 作り方（k＝klein で今の絵から・z＝新しく描く）
for n in (1,2):
    for i in SN.P:
        m,seed=MODE[i][n-1]
        if m=='k':
            r='v2/ref/%s.png'%i
            if not os.path.exists(r): Image.open('s/%s.png'%i).convert('RGB').crop(SN.P[i][0]).resize((1152,720),Image.LANCZOS).save(r)
        add('v2/sn/sn-%s_%d.png'%(i,n),'1 近い背景',m,SN.kp(i) if m=='k' else SN.zp(i),seed,[r] if m=='k' else [],1152,720,'会話の背景')
# 2. 足りない表情
L=[(i,f) for i in 'domoto fukuju karasu kuroda minato tome washio yakumo'.split() for f in ('laugh','sad')]
S=[('shino',f) for f in ('smile','laugh','sad')]
H=[(i,f) for i in ('hero_clerk','hero_gambler','hero_student') for f in ('angry','sad','shock','laugh')]
def face(i,f,n,seed,g,use): add('v2/face/%s-%s_%d.png'%(i,f,n),g,'k',FV.prompt(i,f),seed,['b/%s.png'%i],608,720,use)
SMILE_SEED=int(os.environ.get('SMILE_SEED','17'))
for i,f in S[:1]+L+S[1:]+H: face(i,f,1,SMILE_SEED if (i,f)==('shino','smile') else 7,'2 足りない表情','会話・対局の表情')
# 3. 勝負顔
for i in 'master hayato shizuka gen nao ren kuroda domoto karasu washio minato yakumo shino fukuju tome hero_gambler hero_student hero_clerk'.split():
    face(i,'serious',1,7,'3 勝負顔','リーチ・ロン')
# 4. 情景
for i,(d,u,p) in EV.E.items(): add('v2/ev/ev-%s_1.png'%i,'4 情景','z',p,11,[],1152,720,d+'／'+u)
# 5. 表情の2枚目の候補（laugh・sad の 8人分だけ。いちばん後）
for i,f in L: face(i,f,2,8,'5 表情の2枚目','1枚目が合わない時の代わり')
add('v2/face/shino-smile_2.png','5 表情の2枚目','k',FV.prompt('shino','smile2'),23,['b/shino.png'],608,720,'1枚目より小さな笑み')
have={j['o'] for j in J}
if os.path.exists('v2/extra.jsonl'):   # 作り直しを足す所（1行1件。同じ形）
    J+=[j for j in map(json.loads,filter(str.strip,open('v2/extra.jsonl'))) if j['o'] not in have]
open('v2/v2jobs.jsonl.new','w').write(''.join(json.dumps(j,ensure_ascii=False)+'\n' for j in J));os.replace('v2/v2jobs.jsonl.new','v2/v2jobs.jsonl')
from collections import Counter
print(len(J),dict(Counter(j['g'] for j in J)),'済み',sum(os.path.exists(j['o']) for j in J))
