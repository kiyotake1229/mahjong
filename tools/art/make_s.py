# 合格した試しの絵から s/<id>.png（いまの art/ と同じ大きさ）を作る。小さな直し（字のような汚れ・映り込みを消す）もここで
#  python3 make_s.py  （PICK を直して流し直せば作り直す）
import os
from PIL import Image,ImageFilter
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
from S import OUTSIZE
PICK={'store':1,'home_l':1,'title_l':1,'home_p':1,'title_p':1,'storeNight':1,'alley':1,'tower':1,'kurohai':1,'hisui':1,'hall':1,'hospital':1}
if os.path.exists('pick.txt'):
    for l in open('pick.txt'):
        if l.strip(): k,v=l.split();PICK[k]=int(v)
def fill_row_gap(im,box,test):
    # box の中で test(r,g,b) の画素を、同じ行の左右の画素の間でつなぐ
    px=im.load();x0,y0,x1,y1=box;m=set()
    for y in range(y0,y1):
        for x in range(x0,x1):
            if test(*px[x,y]):
                for dx in range(-2,3):
                    for dy in range(-2,3): m.add((x+dx,y+dy))
    for y in range(y0-2,y1+2):
        xs=[x for x in range(x0-2,x1+2) if (x,y) in m]
        if not xs: continue
        a,b=min(xs)-1,max(xs)+1;ca,cb=px[a,y],px[b,y]
        for x in range(a+1,b):
            t=(x-a)/(b-a);px[x,y]=tuple(round(ca[k]*(1-t)+cb[k]*t) for k in range(3))
def flat(im,box):
    # box を中の色の中央値で塗る（字のような線のある小さな紙）
    r=im.crop(box);c=r.filter(ImageFilter.MedianFilter(7)).resize((1,1),Image.BOX).getpixel((0,0))
    im.paste(Image.new('RGB',(box[2]-box[0],box[3]-box[1]),c),box[:2])
FIX={
 ('alley',1):lambda im:fill_row_gap(im,(684,536,716,596),lambda r,g,b:g-r<5),   # 水たまりの赤い縦の形（人の映り込みに見える）
 ('title_l',1):lambda im:im.paste(im.crop((972,247,1004,271)),(1006,247)),     # 看板の右下の小さな落書き（署名のような線）
 ('hospital',1):lambda im:flat(im,(320,452,334,485)),                          # 戸の横の貼り紙の字のような線
 ('title_p',2):lambda im:(im.paste(im.crop((211,856,264,995)),(151,856)),      # 左の窓の奥の赤い物（人の背に見える）を、右の列のすりガラスで置き換え
                          flat(im,(79,856,107,909))),                           # 左の柱の小さな掛け札の字のような線
}
import fix_homep
FIX[('home_p',3)]=fix_homep.fix_stools
FIX[('home_p',4)]=lambda im:fix_homep.fix_stools(im,1236)
# 切り出す所（元の絵の画素で x0,y0,x1,y1。縦横の比は書き出しと同じにして、書き出しの大きさへ拡大）。
# ホームはカウンターの高さをいまの CSS の値に近づけるため、下と空いた壁を少し切る
CROP={('home_l',1):(0,0,1466,733),('home_p',4):(0,66,730,1323)}   # home_p_4 は右端の戸口も切る
for k,n in PICK.items():
    src='s/try/%s_%d.png'%(k,n);im=Image.open(src).convert('RGB')
    f=FIX.get((k,n))
    if f:
        r=f(im);im=r if isinstance(r,Image.Image) else im
    if (k,n) in CROP:
        im=im.crop(CROP[(k,n)]).resize(OUTSIZE[k],Image.LANCZOS)
    elif k in OUTSIZE:
        W,H=OUTSIZE[k];cut=im.height-H
        im=im.crop((0,cut,W,im.height))   # 縦の絵は上（空・天井）を切る
    im.save('s/%s.png'%k);print(k,n,im.size)
