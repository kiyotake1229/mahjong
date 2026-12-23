# v2 表情の指示文。FK.py の決まり（K・U・D）をそのまま使い、足りない表情と勝負顔（serious）を足す
import os,sys
sys.path.insert(0,os.path.expanduser('~/.cache/mj-art/anime'))
import FK
HE=FK.HE
# 勝負顔。試し2回（「眉を下げる・じっと見る」「怒りではない・眉間のしわなし」）は、どちらも怒り顔（angry）に近い絵になった。
# このモデルは否定の言葉（not angry, no frown）にも引っぱられる → 怒り・しわ・下げた眉の言葉を一切書かず、「落ち着いた・水平の眉・細めた目」だけで書く（この文は試していない）
def ser(he,extra=''):
    h='his' if he else 'her'
    return ("is a calm master gambler at the decisive moment, fully composed and confident: "+extra+"both eyes narrowed to a sharp, piercing, steady gaze looking straight at the viewer, "
     "eyebrows relaxed, level and horizontal, smooth forehead, lips closed in a firm straight line. "
     "One flat hard-edged shadow shape falls from the hair over "+h+" forehead")
X={
('domoto','laugh'):"laughs out loud arrogantly with an open mouth, eyes narrowed and cold",
('domoto','sad'):"looks defeated and hollow: eyes cast down, forehead relaxed, corners of the mouth down",
('fukuju','laugh'):"laughs heartily with his mouth wide open showing his upper teeth, eyebrows raised high, eyes narrowed into curved lines behind the glasses",
('fukuju','sad'):"looks sad: his eyes are open behind the glasses and look down, inner ends of the eyebrows raised, mouth closed and turned down",
('karasu','laugh'):"cackles with a wide open mouth, the visible eye narrowed slyly",
('karasu','sad'):"looks beaten and ashamed: the visible eye cast down, eyebrow raised at the inner end, mouth closed and turned down",
('kuroda','laugh'):"gives a short dry laugh with the mouth a little open showing the upper teeth, both eyes slightly narrowed",
('kuroda','sad'):"looks quietly regretful: eyes cast down behind the glasses, eyebrows relaxed, lips closed",
('minato','laugh'):"laughs softly and genuinely with a small open smile, both eyes narrowed equally",
('minato','sad'):"looks quietly sad: eyes lowered, inner ends of the eyebrows slightly raised, lips closed",
('tome','laugh'):"laughs merrily with an open mouth, both eyes closed into gentle curved lines",
('tome','sad'):"looks sad and worried: inner ends of the eyebrows raised, eyes cast down, lips closed and turned down",
('washio','laugh'):"laughs in a refined but condescending way, mouth a little open, both eyes narrowed equally and cold",
('washio','sad'):"looks tired and defeated: eyes cast down behind the glasses, eyebrows relaxed, lips closed, corners of the mouth down",
('yakumo','laugh'):"laughs gruffly with an open mouth, both eyes narrowed equally behind the glasses",
('yakumo','sad'):"looks quietly sorrowful: eyes cast down behind the glasses, inner ends of the thick eyebrows slightly raised, lips closed",
('shino','smile'):"has a tiny cool smile: only the corners of her closed lips turn up very slightly, eyes stay cool and unchanged",
('shino','laugh'):"laughs quietly, a small open smile showing a little of the upper teeth, both eyes slightly narrowed",
('shino','sad'):"looks quietly disappointed: eyes lowered to one side, eyebrows slightly raised at the inner ends, lips closed",
('hero_clerk','angry'):"is upset and holds back anger: eyebrows drawn together, a hard direct look, lips pressed tight",
('hero_clerk','laugh'):"laughs openly and honestly with an open mouth, both eyes narrowed equally",
('hero_gambler','laugh'):"laughs out loud with an open mouth, both eyes narrowed equally, tired but really amused",
('hero_gambler','sad'):"looks bitter and discouraged: eyes cast down, eyebrows slightly raised at the inner ends, lips closed",
('hero_student','laugh'):"laughs brightly with an open mouth, both eyes narrowed equally",
}
SX={ # 勝負顔の人ごとの足し
'gen':"the toothpick held still in the closed mouth, eyes clearly visible through the tinted glasses, ",
'nao':"she has stopped smiling and her mouth is closed, ",
'fukuju':"he has stopped smiling, his eyes are open and keen behind the round glasses, ",
'tome':"she has stopped smiling, her eyes are open and keen, ",
'karasu':"the sneer is gone, only the uncovered eye is visible, ",
'washio':"the polite smile is gone, cold eyes behind the glasses, ",
'hayato':"the grin is gone, ",
}
D=dict(FK.D)
EYE=" The eyes stay dark brown."
# shino の smile が別人に見えた主な原因: 指示文の「light brown hair」で髪が金茶になり、口紅も消えた → 実際の絵の色に合わせる
D['shino']=" Keep her long dark reddish chestnut brown hair exactly the same dark color, muted berry red lips, slim pale adult face with a narrow chin, dark reddish brown eyes and the plain gray name badge."
D['minato']=" Keep her arms folded, short asymmetrical blue-black hair, silver earring and crimson red lips."+EYE
D['ren']=D['ren']+" Keep her red lips."
D['tome']=D['tome']+" Keep her muted red lips."+EYE
D['yakumo']=" Keep his thin oval glasses, thick black eyebrows, short gray stubble around the mouth, forehead lines and iron-gray swept-back hair."
for i in ('domoto','washio','kuroda','karasu','hero_clerk','hero_gambler','hero_student'): D[i]+=EYE
X[('shino','smile2')]="keeps her cool neutral expression, with only the faintest hint of a smile at the corners of her small closed lips"
def prompt(i,f):
    t=X.get((i,f)) or (ser(i in HE,SX.get(i,'')) if f=='serious' else FK.G[f])
    return "Change only the facial expression: "+('he ' if i in HE else 'she ')+t+"."+FK.U+FK.K+D.get(i,"")
