# 表情の合格した物を f/ に置き、cut4 で切り抜いて c/、600x700 の透明 webp を out/ に書き出す
#  python3 packf.py          （fpick.txt を直して流し直せば作り直す。切り抜きは毎回やり直す＝1枚1秒）
#  fpick.txt: 「id face n」1行ずつ。書いていない表情は _1 を使う。n=0 は「元の絵をそのまま」、n=alt:<face> は「その表情の絵で代える」
import os,shutil,subprocess,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
import FK
from FACE import FACE
Q=os.environ.get('Q','86')
PICK={}
if os.path.exists('fpick.txt'):
    for l in open('fpick.txt'):
        l=l.split('#')[0].split()
        if l: PICK[(l[0],l[1])]=l[2]
ALT={}
def faces_of(i):
    fs=[f for f in FK.faces(i) if f]
    return ['calm']+[f for f in fs if f!='calm'] if i not in FK.SMILEBASE else ['calm']+[f for f in fs if f!='calm']
done=[]
for i in FK.ORDER:
    v=','.join(map(str,FACE[i]))
    for f in faces_of(i):
        o='c/%s-%s.png'%(i,f)
        n=PICK.get((i,f),'0' if (f=='calm' and i not in FK.SMILEBASE) or (i,f) in FK.SAME else '1')
        if n.startswith('alt:'): ALT[(i,f)]=n[4:];continue
        if n=='0':   # 元の絵そのまま（calm と、ナオの smile）
            src='b/%s.png'%i;shutil.copy(src,'f/%s-%s.png'%(i,f))
            r=subprocess.run(['./cut3',o,src,'-','vision',v],capture_output=True,text=True)
        else:
            src='f/try/%s-%s_%s.png'%(i,f,n)
            if not os.path.exists(src): print('MISSING',src);continue
            shutil.copy(src,'f/%s-%s.png'%(i,f))
            r=subprocess.run(['./cut4',o,src,'b/%s.png'%i,'vision',v],capture_output=True,text=True)
        if not os.path.exists(o) or r.returncode: print('NG',o,r.stdout[-200:],r.stderr[-200:]);continue
        subprocess.run(['cwebp','-q',Q,'-alpha_q','100','-m','6','-quiet',o,'-o','out/%s-%s.webp'%(i,f)])
        done.append((i,f))
print('written',len(done),'alt',ALT)
tot=sum(os.path.getsize('out/%s-%s.webp'%x) for x in done)
print('people total %.0f KB'%(tot/1024))
