# ホーム縦の直し: 手前の下の丸椅子を、すぐ上の羽目板（縦の板）を上下に返して写して消す。y0 は丸椅子の上端より少し上
from PIL import Image
def fix_stools(im,y0=1192):
    h=im.height-y0
    im.paste(im.crop((0,y0-h,im.width,y0)).transpose(Image.FLIP_TOP_BOTTOM),(0,y0))
    return im
# 札を絵の上で動かす直し（壁の明るさの差で四角い継ぎが見えたので使わない）は PROGRESS に記録
