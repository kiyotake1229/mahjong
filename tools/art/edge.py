# edge.py img y0 y1 : 縦の明るさの差がいちばん大きい行（上が暗く下が明るい境）を、x の位置ごとに探す（カウンターの奥の縁）
import sys
from PIL import Image
im=Image.open(sys.argv[1]).convert('L');W,H=im.size;px=im.load();y0,y1=int(sys.argv[2]),int(sys.argv[3])
for x0 in range(0,W-40,W//12):
    best=max(range(y0,y1),key=lambda y:sum(px[x,y+2]-px[x,y-2] for x in range(x0,x0+40)))
    print(x0,best,'from_bottom=%.4f'%((H-best)/H))
