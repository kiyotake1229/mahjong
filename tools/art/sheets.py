# 一覧を作る: sheets/people.jpg（元の絵18人・名前入り）、people_cut.jpg（切り抜きを店内の上）、people_cut_dark.jpg（暗い地）、people_tag.jpg（名札の大きさ 64px・32px）
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
import subprocess,os
from A import ORDER,NAME
from PIL import Image,ImageDraw,ImageFont
ST='s/store.png'   # 店の中の絵（切り抜きのなじみを見る地）
b=['b/%s.png|%s'%(i,NAME[i]) for i in ORDER]
c=['c/%s-calm.png|%s'%(i,NAME[i]) for i in ORDER]
subprocess.run(['./sheetL','sheets/people.jpg','6','300','354','#d8d4cc']+b)
subprocess.run(['./sheetL','sheets/people_cut.jpg','6','300','350',ST]+c)
subprocess.run(['./sheetL','sheets/people_cut_dark.jpg','6','300','350','#2a2622']+c)
# 名札: 顔のまわりの正方形（600x700 の切り抜きで 顔の中心 x=300・目の高さ 280）
f=ImageFont.truetype('/System/Library/Fonts/ヒラギノ明朝 ProN.ttc',13)
W=len(ORDER)*96;S=Image.new('RGB',(W,200),(42,38,34));d=ImageDraw.Draw(S)
for k,i in enumerate(ORDER):
    im=Image.open('c/%s-calm.png'%i).crop((165,140,435,410))
    for sz,y in ((64,10),(32,90)):
        t=Image.new('RGBA',(sz,sz),(236,226,198,255));t.alpha_composite(im.resize((sz,sz),Image.LANCZOS));S.paste(t.convert('RGB'),(k*96+(96-sz)//2,y))
    st=Image.open(ST).convert('RGB').crop((300,100,570,370)).resize((64,64));t=st.convert('RGBA');t.alpha_composite(im.resize((64,64),Image.LANCZOS));S.paste(t.convert('RGB'),(k*96+16,128))
    d.text((k*96+4,186),NAME[i][:6],font=f,fill=(236,226,198))
S.save('sheets/people_tag.jpg',quality=90)
print('ok')
