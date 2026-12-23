# calm と新しい絵を並べた比べ絵（上の段＝切り抜いた絵、下の段＝calm と半分ずつ重ねた絵）。 python3 v2/cmp.py 出力.jpg <人>...
import os,sys
from PIL import Image
os.chdir(os.path.expanduser('~/.cache/mj-art/anime'));A=os.path.expanduser('~/.cache/mj-art/anime/out/')
F='calm smile laugh angry sad shock serious'.split();s=300,350;G=(47,74,60,255)
P=sys.argv[2:];S=Image.new('RGBA',(7*s[0],len(P)*2*s[1]),G)
for r,i in enumerate(P):
    c=Image.open(A+i+'-calm.webp').convert('RGBA').resize(s,3)
    for k,f in enumerate(F):
        p='v2/out/%s-%s.webp'%(i,f);p=p if os.path.exists(p) else A+'%s-%s.webp'%(i,f)
        if not os.path.exists(p): continue
        im=Image.open(p).convert('RGBA').resize(s,3);S.alpha_composite(im,(k*s[0],r*2*s[1]))
        S.alpha_composite(Image.blend(c,im,.5),(k*s[0],(r*2+1)*s[1]))
S.convert('RGB').save(sys.argv[1],quality=88)
