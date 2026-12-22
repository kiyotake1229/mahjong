# なじみの見本を作る（アプリの CSS と同じ置き方を PIL でまねる）
#  python3 compose.py  → sheets/fit_home.jpg（ホーム横 932x430・縦 390x844 に店主＋看板の字）、sheets/fit_title.jpg（タイトル横・縦に看板の字）、sheets/fit_talk.jpg（会話の大きさ 960x540、背景の色を落とした状態）
import json,os
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
M=json.load(open('measure.json'))
FONT='/System/Library/Fonts/ヒラギノ明朝 ProN.ttc'
def sign(img,box_w,sx,sy,sw,ox=0,oy=0):
    # .sign-tx: 真ん中 (sx,sy)（箱＝絵の左上から、割合）、幅 sw%、字の大きさ bw*sw*.0022、3字を両端そろえ
    d=ImageDraw.Draw(img);fs=int(box_w*sw*.0022);f=ImageFont.truetype(FONT,fs,index=0)
    W=box_w*sw/100
    cx,cy=ox+sx,oy+sy
    for k,ch in enumerate('雀荘翠'):
        x=cx-W/2+k*(W-fs)/2
        d.text((x,cy-fs/2+2),ch,font=f,fill=(58,42,34))
        d.text((x,cy-fs/2),ch,font=f,fill=(236,226,198))
def home(key,vw,vh,portrait):
    im=Image.open('s/%s.png'%key).convert('RGB');ar=im.width/im.height
    ph=max(vh,vw/ar);pw=ph*ar;bg=im.resize((round(pw),round(ph)),Image.LANCZOS)
    scr=Image.new('RGB',(vw,vh),(38,48,42));scr.paste(bg,(0,round(vh-ph)))
    m=M[key];cl=m['counter_from_bottom'];ct=ph*cl
    # 看板の字
    s=m['sign'];sign(scr,pw,(s['x']+s['w']/2)*pw,(s['y']+s['h']/2)*ph,s['sw_suggest'],0,vh-ph)
    # 店主
    hh=min(.29*vh,.46*vw) if portrait else min(.6*vh,430);ww=hh*120/128
    p=Image.open('c/master-calm.png').convert('RGBA');pwid=ww;phh=pwid*p.height/p.width
    p=p.resize((round(pwid),round(phh)),Image.LANCZOS).crop((0,round(phh-hh),round(pwid),round(phh)))
    left=16+.01*vw;scr.paste(p,(round(left),round(vh-(ct-2)-hh)),p)
    d=ImageDraw.Draw(scr);d.line([(0,vh-ct),(vw,vh-ct)],fill=(255,60,60),width=1)
    return scr
def title(key,vw,vh):
    im=Image.open('s/%s.png'%key).convert('RGB');ar=im.width/im.height
    bw=max(vw,vh*ar);bh=max(vh,vw/ar);bg=im.resize((round(bw),round(bh)),Image.LANCZOS)
    ox=(vw-bw)/2;oy=(vh-bh)*.3
    scr=Image.new('RGB',(vw,vh));scr.paste(bg,(round(ox),round(oy)))
    s=M[key]['sign'];sign(scr,bw,(s['x']+s['w']/2)*bw,(s['y']+s['h']/2)*bh,s['sw_suggest'],ox,oy)
    return scr
def row(ims,bg=(20,20,20),gap=12):
    H=max(i.height for i in ims);W=sum(i.width for i in ims)+gap*(len(ims)+1)
    S=Image.new('RGB',(W,H+2*gap),bg);x=gap
    for i in ims: S.paste(i,(x,gap));x+=i.width+gap
    return S
row([home('home_l',932,430,False),home('home_p',390,844,True),home('home_l',1280,800,False),home('home_p',820,1180,True)]).save('sheets/fit_home.jpg',quality=88)
row([title('title_l',932,430),title('title_p',390,844),title('title_l',1280,800)]).save('sheets/fit_title.jpg',quality=88)
TALK={'store':'master','storeNight':'shizuka','alley':'karasu','tower':'washio','kurohai':'domoto','hisui':'shino','hall':'fukuju','hospital':'nao'}
FILT={'alley':(.72,.82,1),'tower':(.72,.82,1),'kurohai':(1,.8,1.06),'storeNight':(1,.8,1.06),'hisui':(.76,.92,1)}
ims=[]
for k,who in TALK.items():
    vw,vh=960,540
    bg=Image.open('s/%s.png'%k).convert('RGB').resize((vw,vh),Image.LANCZOS)
    bg=ImageEnhance.Brightness(bg).enhance(.62);bg=ImageEnhance.Color(bg).enhance(.55)
    p=Image.open('c/%s-calm.png'%who).convert('RGBA');h=round(min(1.14*vh,900));w=round(h*120/140)
    p=p.resize((w,h),Image.LANCZOS);sat,bri,con=FILT.get(k,(1,1,1))
    rgb=p.convert('RGB');rgb=ImageEnhance.Color(rgb).enhance(sat);rgb=ImageEnhance.Brightness(rgb).enhance(bri);rgb=ImageEnhance.Contrast(rgb).enhance(con)
    p=Image.merge('RGBA',(*rgb.split(),p.split()[3]))
    bg.paste(p,((vw-w)//2,round(vh+.09*vh-h)),p)
    ImageDraw.Draw(bg).text((10,8),k+' / '+who,fill=(240,230,210))
    ims.append(bg.resize((480,270),Image.LANCZOS))
S=Image.new('RGB',(4*480+5*8,2*270+3*8),(20,20,20))
for n,i in enumerate(ims): S.paste(i,(8+(n%4)*488,8+(n//4)*278))
S.save('sheets/fit_talk.jpg',quality=88);print('ok')
