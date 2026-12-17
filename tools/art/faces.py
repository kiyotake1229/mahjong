import os,sys,shutil
from gen import *
HE=set('master hayato gen kuroda domoto karasu washio yakumo fukuju hero_gambler hero_student hero_clerk'.split())
K=" Keep exactly the same person, same age, same face, same hair, same clothes, same accessories, same pose, same camera framing, same background and same lighting as in the photo. Realistic photograph."
G={ # 表情の指示（人ごとの書き分けは下の X）
'smile':"gives a warm natural smile, lips slightly parted",
'laugh':"laughs out loud happily with an open mouth showing teeth, eyes narrowed and crinkled",
'angry':"is angry in a restrained, natural way like in a serious film: eyebrows lowered, hard steady stare, jaw tense, lips pressed together",
'sad':"looks sad and discouraged: eyebrows raised at the inner ends, eyes cast slightly down, corners of the mouth turned down",
'calm':"has a relaxed neutral expression, lips closed, no smile",
'shock':"is caught off guard, restrained natural film acting: eyebrows a little raised, eyes slightly wider than usual but not bulging, lips just parted",
}
X={
('master','angry'):"looks very serious and determined: eyebrows lowered, sharp focused eyes, lips pressed tight",
('shizuka','laugh'):"laughs softly and gracefully: a gentle open smile showing a little of her upper teeth, eyes still open and slightly narrowed, completely smooth forehead",
('shizuka','sad'):"looks quietly sad: eyes lowered, completely smooth forehead, lips closed, mouth relaxed",
('shizuka','shock'):"has just noticed something unexpected: relaxed face, level eyebrows, eyes opened a little wider, lips slightly parted",
('shizuka','smile'):"gives a small gentle smile with closed lips, eyes softened",
('gen','smile'):"gives a satisfied crooked grin with the toothpick still in his mouth",
('ren','laugh'):"laughs brightly with a genuine smile showing teeth, eyes narrowed",
('kuroda','smile'):"gives a thin cold superior smile with closed lips",
('domoto','smile'):"gives a cruel contemptuous smirk with one corner of the mouth raised",
('domoto','angry'):"is furious but controlled: eyebrows pulled down, cold glare, teeth slightly visible",
('karasu','smile'):"gives a nasty sneering grin showing uneven teeth",
('karasu','shock'):"is frightened, natural film acting: eyes a little widened, eyebrows raised at the inner ends, mouth slightly open, light sweat on the forehead",
('washio','smile'):"gives a smug refined smile with closed lips and cold eyes",
('washio','angry'):"has dropped his polite mask: cold hateful stare, eyebrows lowered, lips pressed thin",
('minato','smile'):"gives a subtle confident smile with closed lips",
('yakumo','smile'):"gives a faint satisfied smile with closed lips",
('shino','smile'):"gives a very slight confident smile with closed lips",
('fukuju','laugh'):"laughs heartily",
}
D={ # 表情を変えると消えやすい特徴
'hayato':" Keep his light stubble on the chin and upper lip, his narrow wide-set eyes, and his natural uneven skin texture with pores.",
}
SEED={('shizuka','shock'):21}   # 作り直した物は種を変えてある
SAME={('shizuka','angry')}   # 元の絵をそのまま使う表情（シズカは、ふだんの静かな顔がそのまま怒りの顔。作ると別人に見えた）
SMILEBASE=('nao','hayato')   # 元の絵が笑顔の人。ふつうの顔のほうを作る
MAIN='master hayato shizuka gen nao ren'.split();SUB='kuroda domoto karasu washio minato yakumo shino fukuju tome'.split()
def jobs(ids):
    for i in ids:
        for f in (['calm' if i in SMILEBASE else 'smile','laugh','angry','sad','shock'] if i in MAIN else ['smile'] if i.startswith('hero') else ['angry','shock'] if i in ('fukuju','tome') else ['smile','angry','shock']): yield i,f
if __name__=='__main__':
    os.makedirs('f',exist_ok=True)
    for i,f in jobs(sys.argv[1:]):
        o='f/%s-%s.png'%(i,f)
        if os.path.exists(o): continue
        if (i,f) in SAME: shutil.copy('b/%s.png'%i,o); continue
        k("Change only the facial expression: "+('he ' if i in HE else 'she ')+X.get((i,f),G[f])+"."+K+D.get(i,""),o,['b/%s.png'%i],608,720,SEED.get((i,f),7))
    print('faces done')
