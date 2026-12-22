# grid.py in.png out.png : 50px ごとの目盛りを描く（顔の数字を手で読むため）
import sys
from PIL import Image,ImageDraw
im=Image.open(sys.argv[1]).convert('RGB');d=ImageDraw.Draw(im)
for x in range(0,im.width,50):
    d.line([(x,0),(x,im.height)],fill=(255,0,0) if x%100==0 else (0,160,255),width=1);d.text((x+2,2),str(x),fill=(200,0,0))
for y in range(0,im.height,50):
    d.line([(0,y),(im.width,y)],fill=(255,0,0) if y%100==0 else (0,160,255),width=1);d.text((2,y+2),str(y),fill=(200,0,0))
im.save(sys.argv[2])
