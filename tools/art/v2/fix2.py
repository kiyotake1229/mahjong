# 点検（RV1）の後の小さな直し。v2/c2/ に書く（元の c/ は触らない）
#  1. 主人公3人の髪の先に残った白い地と、ナオの驚きの離れた毛を消す  2. 点棒の箱を細い点棒に描き直す  3. 翡翠の額に色あせた写真を入れる  4. クロダの勝負顔の額の濃い影を肌の色に
import os,sys
from PIL import Image,ImageDraw,ImageFilter,ImageChops
os.chdir(os.path.expanduser('~/.cache/mj-art/anime'));os.makedirs('v2/c2',exist_ok=True)
F='calm smile laugh angry sad shock serious'.split()
def src(n): return 'v2/c/%s.png'%n if os.path.exists('v2/c/%s.png'%n) else 'c/%s.png'%n
def fringe(n,H=330,D=15):
    a=Image.open(src(n)).convert('RGBA');A=a.getchannel('A');W,h=a.size;px=a.load()
    solid=A.point(lambda v:255 if v>40 else 0)
    # 頭の外形の内側 D 画素のふちだけを見る
    rim=ImageChops.subtract(solid,solid.filter(ImageFilter.MinFilter(2*D+1)));rp=rim.load();cnt=0
    P=[(x,y) for y in range(H) for x in range(W) if rp[x,y]]
    hit={}
    for x,y in P:
        r,g,b,al=px[x,y]
        if max(r,g,b)-min(r,g,b)<48 and min(r,g,b)>92: hit[(x,y)]=1
    # 白い地のまわりの半端な画素も含める。色は近くの暗い髪から取る
    grow=set(hit)
    for x,y in hit:
        for dx in(-1,0,1):
            for dy in(-1,0,1):
                q=(x+dx,y+dy)
                if 0<=q[0]<W and 0<=q[1]<H and rp[q]and min(px[q][:3])>62 and max(px[q][:3])-min(px[q][:3])<48: grow.add(q)
    out={}
    for x,y in grow:
        c=[]
        for R in range(2,13):
            c=[px[x+dx,y+dy] for dx in range(-R,R+1) for dy in range(-R,R+1) if max(abs(dx),abs(dy))==R and 0<=x+dx<W and 0<=y+dy<h]
            c=[p for p in c if p[3]>240 and max(p[:3])<98]
            if len(c)>=3: break
        if len(c)>=3: out[(x,y)]=tuple(sum(p[k] for p in c)//len(c) for k in range(3))
    for (x,y),c in out.items(): px[x,y]=c+(px[x,y][3],)
    if n=='nao-shock':   # 左上に離れて見える毛を消す
        for y in range(98,120):
            for x in range(100,162): px[x,y]=(0,0,0,0)
    a.save('v2/c2/%s.png'%n);print(n,len(out))
def kuroda():
    a=Image.open(src('kuroda-serious')).convert('RGBA');px=a.load();n=0
    for y in range(120,215):
        for x in range(205,345):
            r,g,b,al=px[x,y]
            if al>250 and r>150 and r-b>62 and g<172 and r-g>38: px[x,y]=KS+(al,);n+=1
    a.save('v2/c2/kuroda-serious.png');print('kuroda',n)
ART=os.path.expanduser('~/.cache/sui-v2/main/art/')
def webp(n):   # 背景は、選んだ元の絵（fixed/ があればそちら）から
    for q in ('v2/fixed/%s_1.png'%n,'v2/ev/%s_1.png'%n,'v2/sn/%s_2.png'%n): 
        if os.path.exists(q): return Image.open(q).convert('RGB')
    return Image.open('s/%s.png'%n[2:]).convert('RGB')
def sticks():   # 点棒: 細い棒の真ん中に点（1000点＝赤1つ、100点＝黒8つ、5000点＝赤5つ）
    import random
    R=random.Random(4);im=webp('ev-sticks');K=4;W,H=im.size;L=Image.new('RGBA',(W*K,H*K),(0,0,0,0));d=ImageDraw.Draw(L)
    B0,B1,F0,F1=(276,291),(613,179),(514,506),(889,370)
    at=lambda u,t:((B0[0]+(B1[0]-B0[0])*u)*(1-t)+(F0[0]+(F1[0]-F0[0])*u)*t,(B0[1]+(B1[1]-B0[1])*u)*(1-t)+(F0[1]+(F1[1]-F0[1])*u)*t)
    q=lambda P:[(x*K,y*K) for x,y in P]
    d.polygon(q([(262,288),(300,268),(625,168),(893,370),(514,508)]),fill=(52,36,34,255))
    kind=[1]*6+[8]*7+[5]*3;n=len(kind);LN=(74,52,40,255)
    for k,m in enumerate(kind):
        a=k/n+.004;b=(k+1)/n-.004;s=a+(b-a)*.80;t0=R.uniform(-.012,.035);u=R.uniform(-.004,.004);a+=u;b+=u;s+=u
        dn=lambda P,h:[(x,y+h) for x,y in P]
        d.polygon(q([at(s,t0),at(b,t0+.012),at(b,1.02),at(s,1.02)]),fill=(178,158,118,255),outline=LN)
        d.polygon(q([at(a,t0),at(s,t0),at(s,1.02),at(a,1.02)]),fill=(228,216,180,255))
        for P in ((at(a,t0),at(s,t0)),(at(a,t0),at(a,1.02)),(at(s,t0),at(s,1.02)),(at(b,t0+.012),at(b,1.02))): d.line(q(P),fill=LN,width=5)
        c=(a+s)/2;w=(s-a);red=(190,48,40,255);blk=(48,40,38,255)
        def dot(cu,ct,r,col):
            x,y=at(cu,ct);d.ellipse([(x-r)*K,(y-r*.86)*K,(x+r)*K,(y+r*.86)*K],fill=col)
        T=.52+R.uniform(-.022,.022)
        if m==1: dot(c,T,3.7,red)
        if m==5:
            dot(c,T,2.5,red)
            for sx in(-1,1):
                for sy in(-1,1): dot(c+sx*w*.24,T+sy*.030,2.2,red)
        if m==8:
            for sx in(-1,1):
                for r in range(4): dot(c+sx*w*.19,T+(r-1.5)*.026,1.75,blk)
    L=L.resize((W,H),Image.LANCZOS)
    M=Image.new('L',(W*K,H*K),0);ImageDraw.Draw(M).polygon(q([(268,291),(262,270),(600,150),(660,185),(888,371),(513,507)]),fill=255);M=M.resize((W,H),Image.LANCZOS)
    L.putalpha(ImageChops.multiply(L.getchannel('A'),M));im=im.convert('RGBA');im.alpha_composite(L);im.convert('RGB').save('v2/c2/ev-sticks.png')
def photo(im,box,three=True,k=1.0):   # 額の中に色あせた写真。光の当たり方は、もとの額の中の明るさをそのまま使う
    x0,y0,x1,y1=box;w,h=x1-x0,y1-y0;S=6;P=Image.new('RGB',(w*S,h*S),(196,184,152));d=ImageDraw.Draw(P);U=w*S/100
    r=lambda a,b,c,e,f:d.rectangle((a*U,b*U,c*U,e*U),fill=f)
    HH=h*100/w
    r(0,0,100,HH,(206,196,166));r(7,7,93,HH-7,(150,136,108))
    r(7,7,93,HH*.24,(116,102,80));r(14,HH*.11,86,HH*.20,(172,158,126))        # 店の看板（字は無い）
    for i in range(5): r(14+i*14.6,HH*.24,27.4+i*14.6,HH*.36,(104,106,84))   # のれん
    r(14,HH*.36,86,HH*.80,(132,118,92))
    for i in range(1,6): r(14+i*12-.5,HH*.36,14+i*12+.5,HH*.80,(108,94,74))
    r(7,HH*.80,93,HH-7,(164,150,120))
    if three:
        for cx,top,c,hair in ((27,HH*.44,(88,80,66),(60,50,42)),(73,HH*.45,(186,176,148),(66,56,46)),(50,HH*.40,(72,64,54),(52,44,38))):
            d.rounded_rectangle(((cx-13)*U,(top+17)*U,(cx+13)*U,(HH-7)*U),radius=7*U,fill=c)
            d.rectangle(((cx-3.4)*U,(top+12)*U,(cx+3.4)*U,(top+20)*U),fill=(176,154,120))
            d.ellipse(((cx-7.4)*U,(top-3)*U,(cx+7.4)*U,(top+16)*U),fill=(196,174,138))
            d.pieslice(((cx-8.4)*U,(top-5)*U,(cx+8.4)*U,(top+13)*U),178,362,fill=hair)
        r(7,HH-7,93,HH,(206,196,166))
    P=P.resize((w,h),Image.LANCZOS).filter(ImageFilter.GaussianBlur(.5));g=im.crop(box).filter(ImageFilter.GaussianBlur(1.5));a=P.load();b=g.load();o=im.load()
    for y in range(h):
        for x in range(w):
            q=b[x,y];l=(q[0]*.3+q[1]*.59+q[2]*.11)/150*k
            o[x0+x,y0+y]=tuple(min(255,round((a[x,y][c]*l*.86+q[c]*.14*k)*(1.04,1,.90)[c])) for c in range(3))
def hisui():
    im=webp('sn-hisui');photo(im,(151,196,275,360),False,1.05);photo(im,(467,196,583,360),True,1.15);im.save('v2/c2/sn-hisui.png')
def shino():   # 作り直した勝負顔の口紅が濃い紫 → calm の口紅の色へ寄せる
    def lip(a): return [(x,y) for y in range(340,415) for x in range(255,375) if a.getpixel((x,y))[0]-a.getpixel((x,y))[1]>62 and a.getpixel((x,y))[1]<120 and a.getpixel((x,y))[3]>250]
    a=Image.open(src('shino-serious')).convert('RGBA');c=Image.open('c/shino-calm.png').convert('RGBA');A=lip(a);C=lip(c)
    m=lambda im,P:[sum(im.getpixel(q)[k] for q in P)/len(P) for k in range(3)]
    x,y=m(a,A),m(c,C);print('shino',len(A),len(C),x,y)
    for q in A: v=a.getpixel(q);a.putpixel(q,tuple(max(0,min(255,round(v[k]+(y[k]-x[k])*.85))) for k in range(3))+(v[3],))
    a.save('v2/c2/shino-serious.png')
if __name__=='__main__':
    shino()
    for h in ('hero_student','hero_clerk','hero_gambler'):
        for f in F: fringe('%s-%s'%(h,f))
    fringe('nao-shock')
    a=Image.open(src('kuroda-serious')).convert('RGBA');KS=a.getpixel((325,195))[:3];print(KS)
    kuroda()
    sticks();hisui()
