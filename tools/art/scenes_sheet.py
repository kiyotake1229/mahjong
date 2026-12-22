# 一覧 sheets/scenes.jpg（書き出した場所12枚。上: タイトル・ホームの横、中: 縦、下: 物語の場所8）
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
from PIL import Image,ImageDraw,ImageFont
f=ImageFont.truetype('/System/Library/Fonts/ヒラギノ明朝 ProN.ttc',18)
NAME={'title_l':'タイトル 横','home_l':'ホーム 横','title_p':'タイトル 縦','home_p':'ホーム 縦','store':'店','storeNight':'閉店後','alley':'路地','tower':'塔','kurohai':'黒牌','hisui':'翠','hall':'会館','hospital':'病院'}
def lab(im,t):
    d=ImageDraw.Draw(im);d.rectangle((0,im.height-28,im.width,im.height),fill=(236,226,198));d.text((8,im.height-25),t,font=f,fill=(42,34,22));return im
cells=[]
def cell(k,w):
    im=Image.open('s/%s.png'%k).convert('RGB');h=round(im.height*w/im.width);return lab(im.resize((w,h),Image.LANCZOS),NAME[k]+'  '+'%dx%d'%Image.open('s/%s.png'%k).size)
G=10;W=1900
top=[cell('title_l',940),cell('home_l',940)]
mid=[cell('title_p',300),cell('home_p',300)]
bot=[cell(k,400) for k in ('store','storeNight','alley','tower','kurohai','hisui','hall','hospital')]
H=G+max(i.height for i in top)+G+max(i.height for i in mid)+G+2*(bot[0].height+G)
S=Image.new('RGB',(W,H),(32,30,28));y=G
x=G
for i in top: S.paste(i,(x,y));x+=i.width+G
y+=max(i.height for i in top)+G
# 縦2枚は左、物語の場所8枚はその右に3列
x=G
for i in mid: S.paste(i,(x,y));x+=i.width+G
y2=y
for n,i in enumerate(bot):
    S.paste(i,(640+(n%3)*(i.width+G),y2+(n//3)*(i.height+G)))
S=S.crop((0,0,W,max(y2+3*(bot[0].height+G),y+mid[0].height+G)))
S.save('sheets/scenes.jpg',quality=88);print(S.size)
