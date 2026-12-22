# 表情替えの指示文（画風 A。FLUX.2 klein で元の絵 b/<id>.png から作る）
# 元: 写真版の faces.py と、試し描きで決めた表情の言い方。calm は元の絵をそのまま使う（ナオだけ例外。下の SMILEBASE）
#  python3 FK.py            → fjobs.jsonl に足りない仕事を足す（ある物は足さない）
#  python3 FK.py --print id face → 指示文を見る
import json,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__)))   # このファイルのある所（作業場所）で動く
HE=set('master hayato gen kuroda domoto karasu washio yakumo fukuju hero_gambler hero_student hero_clerk'.split())
K=(" Keep exactly the same character, same age, same face shape, same eye color, same hair, same clothes, same accessories, same pose, same camera framing"
   " and the same plain flat light warm gray background. Keep the same drawing style: same dark brown hand-drawn line art with the same thin line weight,"
   " same flat two-tone cel shading with hard-edged shadows, same muted colors and the same brightness as the original image, no gradients, no blush effects,"
   " no sweat drops, no comic symbols. The head stays in exactly the same position, size and angle as in the original image.")
U=" Understated, natural acting as in a calm TV drama, not exaggerated."
G={
'smile':"gives a warm natural smile",
'laugh':"laughs happily with an open mouth, both eyes narrowed equally, no wink",
'angry':"is quietly angry: eyebrows only slightly lowered and drawn together, a hard steady look, lips pressed together",
'sad':"looks sad and discouraged: inner ends of the eyebrows slightly raised, eyes cast slightly down, corners of the mouth a little down",
'shock':"is caught off guard: eyebrows a little raised, eyes slightly wider than usual but not bulging, lips just parted",
'calm':"has a relaxed pleasant expression with closed lips and only a faint smile",
}
X={
('master','smile'):"gives a gentle warm smile with closed lips, eyes softened",
('master','angry'):"looks serious and stern: eyebrows slightly lowered, sharp focused eyes, lips pressed tight",
('shizuka','laugh'):"laughs softly and gracefully: a gentle open smile, eyes slightly narrowed",
('shizuka','sad'):"looks quietly sad: eyes lowered, lips closed, mouth relaxed",
('shizuka','smile'):"gives a small gentle smile with closed lips, eyes softened",
('shizuka','angry'):"has a cold displeased look: level eyebrows, a cool hard stare, lips closed in a straight line",
('shizuka','shock'):"has just noticed something unexpected: eyes opened a little wider, lips slightly parted",
('hayato','smile'):"grins confidently showing a little of his teeth",
('gen','smile'):"gives a satisfied crooked grin with the toothpick still in his mouth",
('gen','laugh'):"laughs out loud with an open mouth, the toothpick still in his mouth",
('gen','angry'):"is angry: mouth pressed hard on the toothpick, eyebrows slightly lowered above the tinted glasses",
('ren','laugh'):"laughs brightly with a genuine open smile, eyes narrowed",
('nao','sad'):"looks sad and discouraged: eyes cast down, lips closed and the corners of the mouth a little down, inner ends of the eyebrows slightly raised",
('nao','angry'):"pouts angrily: cheeks a little puffed, eyebrows slightly lowered, lips pressed together",
('kuroda','smile'):"gives a thin cold superior smile with closed lips",
('domoto','smile'):"gives a cruel contemptuous smirk with one corner of the mouth raised",
('domoto','angry'):"is furious but controlled: cold glare, lips drawn back a little showing clenched teeth",
('karasu','smile'):"gives a nasty sneering grin showing uneven teeth",
('karasu','shock'):"is frightened: eyes a little widened, inner ends of the eyebrows raised, mouth slightly open",
('washio','smile'):"gives a smug refined smile with closed lips and cold eyes",
('washio','angry'):"has dropped his polite mask: cold hateful stare, eyebrows slightly lowered, lips pressed thin",
('minato','smile'):"gives a subtle confident smile with closed lips",
('yakumo','smile'):"gives a faint satisfied smile with closed lips",
('shino','smile'):"gives a very slight confident smile with closed lips",
('fukuju','smile'):"beams with a big happy open-mouthed smile, eyes narrowed into curved lines behind the glasses",
('fukuju','angry'):"is cross like a grumpy old man: his eyes are open behind the glasses, eyebrows slightly lowered, mouth turned down",
('fukuju','shock'):"is surprised: his eyes are open and round behind the glasses, eyebrows raised, mouth a little open",
('tome','smile'):"smiles happily with a soft open mouth, eyes narrowed kindly",
('tome','angry'):"scolds sternly like a strict grandmother: eyebrows slightly lowered, lips pressed together",
('tome','shock'):"is surprised: eyes open a little wider, eyebrows raised, mouth a little open",
('hero_gambler','smile'):"gives a wry but genuine half smile",
('hero_student','smile'):"gives a bright honest smile",
('hero_clerk','smile'):"gives a relieved shy smile",
('nao','calm'):"has a relaxed pleasant expression: mouth closed, only a faint gentle smile, eyes calm",
}
D={ # 表情を変えると消えやすい特徴
'master':" Keep his gray mustache and short gray beard, crow's-feet lines, nasolabial lines and brown eyes.",
'hayato':" Keep his two-tone hair with black inner hair and faded orange tips, the stubble strokes on his chin and the headphones around his neck.",
'shizuka':" Keep her red lacquer hairpin, low chignon, faint lines under the eyes and dark eyes.",
'gen':" Keep his amber tinted sunglasses, the toothpick, gray stubble, forehead lines and short gray hair.",
'ren':" Keep her thin round gold-rimmed glasses, bob haircut with bangs and brown eyes.",
'kuroda':" Keep his black rectangular glasses and slicked side part.",
'domoto':" Keep his gray temples, heavy upper eyelid lines, deep nasolabial lines and gold chain.",
'karasu':" Keep the long lock of hair covering his right eye, gaunt cheeks and thin stubble.",
'washio':" Keep his half-rim gold glasses, swept-back silver hair, crow's-feet lines and nasolabial lines.",
'minato':" Keep her arms folded, short asymmetrical blue-black hair and silver earring.",
'nao':" Keep her short messy dark brown hair, freckles, mustard hoodie and denim apron.",
'yakumo':" Keep his glasses, thick bushy eyebrows, gray stubble, forehead lines and iron-gray hair.",
'shino':" Keep her long light brown hair and the plain name badge.",
'fukuju':" Keep his round wire glasses, bald head with thin white hair, big ears and many wrinkle lines.",
'tome':" Keep her white hair bun and many wrinkle lines at the eyes and mouth.",
'hero_gambler':" Keep his stubble, dark circles under the eyes and loosened dark red tie.",
'hero_student':" Keep his bag strap over the shoulder.",
'hero_clerk':" Keep his small blank white name tag.",
}
SEED={}        # (id,face): 種。作り直した物は変える
SAME={('nao','smile')}   # 元の絵をそのまま使う表情（ナオは元の絵が笑顔）
SMILEBASE=('nao',)       # 元の絵が笑顔の人。calm を klein で作る
MAIN='master hayato shizuka gen nao ren'.split();SUB='kuroda domoto karasu washio minato yakumo shino'.split();OLD='fukuju tome'.split();HERO='hero_gambler hero_student hero_clerk'.split()
def faces(i):
    if i in MAIN: return ['calm' if i in SMILEBASE else None,'smile','laugh','angry','sad','shock']
    if i in SUB or i in OLD: return ['smile','angry','shock']
    return ['smile']
def prompt(i,f):
    return "Change only the facial expression: "+('he ' if i in HE else 'she ')+X.get((i,f),G[f])+"."+U+K+D.get(i,"")
ORDER=MAIN+SUB+OLD+HERO
if __name__=='__main__':
    if sys.argv[1:2]==['--print']: print(prompt(sys.argv[2],sys.argv[3]));sys.exit()
    have={json.loads(l)['o'] for l in open('fjobs.jsonl')} if os.path.exists('fjobs.jsonl') else set()
    n=0
    with open('fjobs.jsonl','a') as fp:
        for i in ORDER:
            for f in faces(i):
                if not f or (i,f) in SAME: continue
                o='f/try/%s-%s_1.png'%(i,f)
                if o in have: continue
                fp.write(json.dumps({'o':o,'p':prompt(i,f),'refs':['b/%s.png'%i],'seed':SEED.get((i,f),7)},ensure_ascii=False)+'\n');n+=1
    print('added',n)
