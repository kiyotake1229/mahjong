# 表情の絵が calm と重なるかを測る（顔が跳ばないか）。 python3 v2/align.py [絵のフォルダ=v2/out]
#  頭の外形の 上端・左端・右端 の差と、輪郭を重ねた時にいちばん合うずれ（目・口は外す）を、絵の幅 600 に対する画素と%で出す
import os,sys,glob
from PIL import Image,ImageFilter,ImageChops,ImageStat,ImageDraw
os.chdir(os.path.expanduser('~/.cache/mj-art/anime'));D=sys.argv[1] if len(sys.argv)>1 else 'v2/out'
CALM=os.path.expanduser('~/.cache/mj-art/anime/out/%s-calm.webp')
MASK=Image.new('L',(600,700),255);ImageDraw.Draw(MASK).ellipse((170,190,430,430),fill=0);ImageDraw.Draw(MASK).rectangle((0,0,16,700),fill=0);ImageDraw.Draw(MASK).rectangle((583,0,600,700),fill=0)
def ld(p): return Image.open(p).convert('RGBA')
def edge(a):
    b=Image.new('RGBA',a.size,(128,128,128,255));b.alpha_composite(a)
    return ImageChops.multiply(b.convert('L').filter(ImageFilter.GaussianBlur(1)).filter(ImageFilter.FIND_EDGES).point(lambda v:min(255,v*5)).filter(ImageFilter.GaussianBlur(1)),MASK)
def box(a):
    m=a.getchannel('A').point(lambda v:255 if v>128 else 0);t=m.getbbox()[1];x=m.crop((0,120,600,266)).getbbox();return t,x[0],x[2]
def score(ea,eb,dx,dy): return ImageStat.Stat(ImageChops.multiply(ea,ImageChops.offset(eb,dx,dy))).sum[0]
for p in sorted(glob.glob(D+'/*-*.webp')):
    n=os.path.basename(p)[:-5];i,f=n.rsplit('-',1)
    if n.startswith(('sn-','ev-','s-','title','home')) or f=='calm' or not os.path.exists(CALM%i): continue
    a=ld(CALM%i);b=ld(p);A=box(a);B=box(b);ea=edge(a);eb=edge(b)
    best=max((score(ea,eb,dx,dy),dx,dy) for dx in range(-12,13,2) for dy in range(-12,13,2))
    best=max((score(ea,eb,dx,dy),dx,dy) for dx in range(best[1]-1,best[1]+2) for dy in range(best[2]-1,best[2]+2))
    d=[B[k]-A[k] for k in range(3)];m=max(map(abs,d+[best[1],best[2]]))
    ma=ImageChops.multiply(a.getchannel('A'),b.getchannel('A')).point(lambda v:255 if v>250 else 0)
    c=[round(y-x) for x,y in zip(ImageStat.Stat(a.convert('RGB'),ma).mean,ImageStat.Stat(b.convert('RGB'),ma).mean)]
    print('%-22s 上%+d 左%+d 右%+d  合うずれ(%+d,%+d)  最大 %.1f%%  色の差 %s%s'%(n,*d,best[1],best[2],m/6,c,'' if m<=12 else ' <<'))
