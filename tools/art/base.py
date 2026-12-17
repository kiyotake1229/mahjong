import os,sys
from cast import *; from scenes import S; from gen import *
os.makedirs('b',exist_ok=True)
order=['master','hayato','shizuka','nao','ren','gen','title_l','home_l','kuroda','domoto','karasu','washio','minato','yakumo','shino','fukuju','tome','hero_gambler','hero_student','hero_clerk','store','title_p','home_p','storeNight','alley','tower','kurohai','hisui','hall','hospital','table']
for n in order:
    o='b/%s.png'%n
    if os.path.exists(o): continue
    if n in S: w,h,p=S[n];z(p,o,w,h,5)
    else: z(LOOK+C[n],o,704,832,11)
print('all done')
