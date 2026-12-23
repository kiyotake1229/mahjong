# 選んだ絵の小さな直し（v2/fixed/ に書く。pack.py は fixed/ にある物を先に使う）
#  python3 v2/fix.py
import os
from PIL import Image,ImageDraw,ImageFilter
os.chdir(os.path.expanduser('~/.cache/mj-art/anime'));os.makedirs('v2/fixed',exist_ok=True)
def op(p): return Image.open(p).convert('RGB')
def patch(im,box,dx,dy,f=2):   # box を、(dx,dy) だけずれた所の写しで隠す（ふちはぼかして継ぐ）
    x0,y0,x1,y1=box;m=Image.new('L',(x1-x0,y1-y0),0);ImageDraw.Draw(m).ellipse((1,1,x1-x0-2,y1-y0-2),fill=255)
    im.paste(im.crop((x0+dx,y0+dy,x1+dx,y1+dy)),(x0,y0),m.filter(ImageFilter.GaussianBlur(f)))
# 1. 一枚絵の同じ所（443,226）に出る小さな黒い点（モデルのくせ）を消す
for n in 'noren diary flag open tile'.split():
    im=op('v2/ev/ev-%s_1.png'%n);patch(im,(436,219,451,234),16,0)
    if n=='tile':   # 2. 牌の下側にもある緑の層を生成りに（牌は背だけが緑）。卓の緑は、アプリの卓に近い深い緑へ
        px=im.load()
        for x in range(499,680):
            y=round(492+(x-498)*(535-492)/(580-498)) if x<580 else round(535-(x-580)*(535-474)/(681-580))
            c=px[x,y-5]
            for v in range(y-3,y+8):
                if px[x,v][1]>px[x,v][0]+8: px[x,v]=c if v<y+6 else (70,60,45)
        for y in range(im.height):
            for x in range(im.width):
                r,g,b=px[x,y]
                k=max(0,min(1,(g-max(r,b)-8)/24))
                if k: px[x,y]=(round(r*(1-.28*k)),round(g*(1-.30*k)),round(b*(1-.06*k)))
    im.save('v2/fixed/ev-%s_1.png'%n)
# 3. 白い車: 全体の形が実在の高級車に見える → 車の後ろ半分と翠ののれんだけに切る。車輪のまん中の飾り・車体の丸い札も消す
im=op('v2/ev/ev-car_1.png');d=ImageDraw.Draw(im)
d.ellipse((873,582,917,626),fill=(176,176,176),outline=(90,90,92))
patch(im,(420,570,444,592),-0,-30)
im.crop((436,252,1152,700)).resize((1152,720),Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6,60,2)).save('v2/fixed/ev-car_1.png')
# 4. ゲンの色眼鏡: 黄色 → calm と同じ赤茶
im=op('v2/face/gen-serious_1.png');px=im.load()
for y in range(190,290):
    for x in range(260,475):
        r,g,b=px[x,y]
        if b<75 and r>40 and r-b>30: px[x,y]=(round(r*.80),round(g*.52),round(b*.6+18))
im.save('v2/fixed/gen-serious_1.png')
# 5. カラス: 眼帯の側に見えている白目のかけらを、肌の色に
for n in ('sad','serious'):
    im=op('v2/face/karasu-%s_1.png'%n);px=im.load()
    for y in range(203,228):
        for x in range(269,290):
            r,g,b=px[x,y]
            if min(r,g,b)>150 and r-b<62: px[x,y]=(206,158,126)
    im.save('v2/fixed/karasu-%s_1.png'%n)
# 6. 店員の驚き: 歯の中の黒い点
im=op('v2/face/hero_clerk-shock_1.png');ImageDraw.Draw(im).ellipse((326,337,330,340),fill=(240,238,232));im.save('v2/fixed/hero_clerk-shock_1.png')
