# 一覧: sheets/faces_<id>.jpg（人ごとの表情。暗い地）、sheets/small.jpg（全員の calm を名札の 64px・32px）、sheets/all.jpg（全部の表情＋場所）
import os,subprocess
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
import FK
from A import NAME
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/System/Library/Fonts/ヒラギノ明朝 ProN.ttc',13)
ALT={}
for l in open('fpick.txt'):
    l=l.split('#')[0].split()
    if l and l[2].startswith('alt:'): ALT[(l[0],l[1])]=l[2][4:]
def faces(i): return ['calm']+[x for x in FK.faces(i) if x and x!='calm']
allL=[]
for i in FK.ORDER:
    L=[]
    for x in faces(i):
        if (i,x) in ALT: L.append('c/%s-%s.png|%s → %s で代える'%(i,ALT[(i,x)],x,ALT[(i,x)]))
        else: L.append('c/%s-%s.png|%s'%(i,x,x))
    subprocess.run(['./sheetL','sheets/faces_%s.jpg'%i,'6','300','350','#2a2622']+L)
    allL+=[s.replace('|','|%s '%NAME[i][:5],1) for s in L]
subprocess.run(['./sheetL','sheets/all_people.jpg','12','160','187','#2a2622']+allL)
W=len(FK.ORDER)*96;S=Image.new('RGB',(W,130),(42,38,34));d=ImageDraw.Draw(S)
for k,i in enumerate(FK.ORDER):
    im=Image.open('c/%s-calm.png'%i).crop((165,140,435,410))
    for sz,y in ((64,8),(32,78)):
        t=Image.new('RGBA',(sz,sz),(236,226,198,255));t.alpha_composite(im.resize((sz,sz),Image.LANCZOS));S.paste(t.convert('RGB'),(k*96+(96-sz)//2,y))
    d.text((k*96+4,114),NAME[i][:6],font=f,fill=(236,226,198))
S.save('sheets/small.jpg',quality=92)
# all.jpg: 人物の一覧の下に場所の一覧
a=Image.open('sheets/all_people.jpg');b=Image.open('sheets/scenes.jpg');b=b.resize((a.width,round(b.height*a.width/b.width)))
c=Image.new('RGB',(a.width,a.height+b.height));c.paste(a,(0,0));c.paste(b,(0,a.height));c.save('sheets/all.jpg',quality=86)
print('sheets ok')
