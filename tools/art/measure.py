# measure.json を作る。看板の枠（外側の縁）を、書き出した s/<id>.png の画素で手で読んだ数字（grid.py の目盛り）から割合にする
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
import json
from PIL import Image,ImageDraw
SIGN={  # 書き出した絵の画素: x, y, 幅, 高さ（外側の枠。紐・ランプは含めない）
 'title_l':(498,115,566,170),
 'title_p':(140,383,532,185),
 'home_l':(563*1536/1466,183*1536/1466,335*1536/1466,123*1536/1466),     # 元の絵 home_l_1 の (563,183,335,123) を切り出し (0,0,1466,733)→1536x768 に直した
 'home_p':(347*800/730,(565-66)*800/730,243*800/730,85*800/730),          # 元の絵 home_p_4 の (347,565,243,85) を切り出し (0,66,730,1323)→800x1378 に直した
}
out={'_about':'割合はすべて、書き出した絵（s/<id>.png・いまの art/ と同じ大きさ）に対する値。sign.x・y は看板の外側の枠の左上（絵の左上から）、w・h は枠の幅・高さ。'
     'css の -sx・-sy（字の真ん中）は cx・cy を％にした値。sw_suggest は字の列の幅（絵の幅の％。看板の幅の約7割）。'
     'counter_from_bottom は、カウンターの奥の縁（店主が立つ線）の高さを絵の下から測った割合（css の --home-l-cl・--home-p-cl と同じ測り方）。ar は 幅÷高さ。'}
CLY={'home_l':584,'home_p':924}   # edge.py で測った縁の y（書き出した絵の画素。左右でずれ 1px 以内。左端の物のある所は除く）
for k,(x,y,w,h) in SIGN.items():
    im=Image.open('s/%s.png'%k);W,H=im.size
    d={'size':[W,H],'ar':round(W/H,4),'sign':{'x':round(x/W,4),'y':round(y/H,4),'w':round(w/W,4),'h':round(h/H,4),
       'cx':round((x+w/2)/W,4),'cy':round((y+h/2)/H,4),'sw_suggest':round(w/W*100*.7)}}
    d['css']={'sx':'%.1f%%'%((x+w/2)/W*100),'sy':'%.1f%%'%((y+h/2)/H*100),'sw':d['sign']['sw_suggest']}
    if k in CLY: d['counter_from_bottom']=round((H-CLY[k])/H,4);d['counter_y_px']=CLY[k]
    out[k]=d
    v=im.convert('RGB');dr=ImageDraw.Draw(v);dr.rectangle((x,y,x+w,y+h),outline=(255,0,0),width=2)
    if k in CLY: dr.line((0,CLY[k],W,CLY[k]),fill=(255,0,0),width=2)
    v.thumbnail((900,900));v.save('tmp/m_%s.jpg'%k)
json.dump(out,open('measure.json','w'),ensure_ascii=False,indent=1);print(json.dumps(out,ensure_ascii=False,indent=1))
