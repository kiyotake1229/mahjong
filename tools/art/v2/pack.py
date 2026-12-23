# 選んだ絵を切り抜いて webp にする（v2/ の中だけに書く。今までの c/・out/ には触らない）
#  python3 v2/pack.py          v2/pick.txt に書いた物だけ作る（「名前 番号」1行ずつ。例: shino-smile 1 ／ sn-store 0 ／ ev-tile 1）
#  人物: cut4 で切り抜き（元の絵 b/ と顔の位置・色を合わせる）→ 600x700 透明、cwebp -q 86。背景と情景: 1152x720、-q 88（78 では暗い壁の濃淡に段が見えた）
import os,sys,subprocess
T=os.path.expanduser('~/.cache/mj-art/anime/');os.chdir(T);sys.path.insert(0,T)
from FACE import FACE
from PIL import Image,ImageStat
def tone(src,ref,a=.8):   # klein の背景は元の絵より明るく出る → 色ごとの平均とばらつきを、元の絵の切り出し（v2/ref/）へ a の割合で寄せる
    im=Image.open(src).convert('RGB');x=ImageStat.Stat(im);y=ImageStat.Stat(Image.open(ref).convert('RGB'));ch=[]
    for c,m,d,m2,d2 in zip(im.split(),x.mean,x.stddev,y.mean,y.stddev):
        g=1+a*(d2/d-1);t=m+a*(m2-m);ch.append(c.point([max(0,min(255,round((v-m)*g+t))) for v in range(256)]))
    o='v2/c/'+os.path.basename(src);Image.merge('RGB',ch).save(o);return o
# 色合わせ（1次の式）は髪・服・肌に合うように決まるので、面積の小さい口紅と歯の色がずれる（ミナト: 口紅が消え、歯が青くなった。シノ: 口紅が茶色に）
#  → 口のまわり（600x700 の枠での四角）だけ、色合わせをしない切り抜きから「赤い所・白い所」を戻す
MOUTH={'minato-laugh':(240,350,375,412),'shino-smile':(250,362,365,410),'shino-laugh':(260,350,368,410),'shino-sad':(272,368,330,402),'shino-serious':(272,368,345,402)}
def mouth(n,c,src,i):
    from PIL import ImageFilter
    w=Image.open(src).width;k=w/704;r='v2/c/raw.png'
    subprocess.run(['./cut4',r,src,'-','vision',','.join(str(v*k) for v in FACE[i])],check=True,capture_output=True)
    a=Image.open(c).convert('RGBA');b=Image.open(r).convert('RGBA');B=MOUTH[n];x=b.crop(B);m=Image.new('L',x.size)
    m.putdata([255 if (p[0]-p[1]>75 and p[0]-p[2]>25) or (n.endswith('laugh') and min(p[:3])>205) else 0 for p in x.getdata()])
    m=m.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8));y=a.crop(B);y.paste(x,(0,0),m);a.paste(y,B[:2]);a.save(c)
ONLY=set(sys.argv[1:])   # 名前を書くと、その絵だけ作り直す
tot=0
for l in open('v2/pick.txt'):
    l=l.split('#')[0].split()
    if not l: continue
    n,v=l
    if ONLY and n not in ONLY: continue
    o='v2/out/%s.webp'%n;kind=n.split('-')[0]
    src='v2/%s/%s_%s.png'%(kind if kind in('sn','ev') else 'face',n,v)
    if not os.path.exists(src): print('まだ無い',src);continue
    fx='v2/fixed/%s_%s.png'%(n,v)   # 小さな直しを入れた物（v2/fix.py）があれば、そちらを使う
    if os.path.exists(fx): src=fx
    if kind=='sn' and v in ('0','1'): src=tone(src,'v2/ref/%s.png'%n[3:])
    if kind in ('sn','ev'): subprocess.run(['cwebp','-q','88','-m','6','-quiet',src,'-o',o],check=True)
    else:
        i=n.rsplit('-',1)[0];c='v2/c/%s.png'%n
        r=subprocess.run(['./cut4',c,src,'b/%s.png'%i,'vision',','.join(map(str,FACE[i]))],capture_output=True,text=True)
        if r.returncode or not os.path.exists(c): print('NG',n,r.stderr[-300:]);continue
        if n in MOUTH: mouth(n,c,src,i)
        subprocess.run(['cwebp','-q','86','-alpha_q','100','-m','6','-quiet',c,'-o',o],check=True)
    s=os.path.getsize(o)//1024;tot+=s;print(o,s,'KB')
print('合計',tot,'KB')
