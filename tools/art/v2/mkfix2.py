# 点検（RV1）の指摘で勝負顔を作り直す仕事を extra.jsonl に足す。シズカの作り直しと同じ書き方（したい顔だけを書く・眉は元のまま）
#  python3 v2/mkfix2.py && python3 v2/mkjobs.py
import json,os,sys
T=os.path.expanduser('~/.cache/mj-art/anime/');os.chdir(T);sys.path[:0]=[T+'v2',T]
import FV,FK
B={
'hayato':"he looks quietly intent on the game, focused and self-assured: both eyes open with a steady gaze looking straight at the viewer, small closed lips in a straight line. Keep his eyebrows exactly as they are, soft and relaxed, keep his clean smooth cheeks and chin and his two-tone reddish brown and black hair with the same highlights",
'tome':"she looks quietly intent on the game, a wise kindly grandmother thinking about her next move: eyelids slightly lowered, soft steady gaze looking straight at the viewer, small closed lips in a straight line. Keep her thin gray eyebrows exactly as they are, keep the two wrinkle lines on her forehead, the wrinkles at her eyes, the deep smile lines beside her mouth, her full sagging cheeks and round old face, about eighty years old",
'nao':"she looks quietly intent on the game, a bright girl fully concentrating on her next move: big round eyes open with a soft steady gaze looking straight at the viewer, small closed lips in a straight line. Keep her thin eyebrows exactly as they are, soft and relaxed, keep her freckles and her gentle young face",
'master':"he looks quietly intent on the game, a composed old shop owner thinking about his next move: eyelids slightly lowered, soft steady gaze looking straight at the viewer, closed lips under his mustache. Keep his gray eyebrows exactly as they are, relaxed, keep his wrinkles and his gentle old face",
'shino':"she looks quietly intent on the game, a composed professional thinking about her next move: eyelids slightly lowered, soft steady gaze looking straight at the viewer, small closed lips. Keep her eyebrows exactly as they are, relaxed, keep her calm adult face",
'hero_student':"he looks quietly intent on the game, an honest young man fully concentrating on his next move: both eyes open with a steady gaze looking straight at the viewer, small closed lips in a straight line. Keep his eyebrows exactly as they are, soft and relaxed, keep his gentle young face",
'hero_clerk':"he looks quietly intent on the game, an honest man fully concentrating on his next move: both eyes open with a steady gaze looking straight at the viewer, small closed lips in a straight line. Keep his eyebrows exactly as they are, soft and relaxed, keep his gentle face",
}
have={json.loads(l)['o'] for l in open('v2/extra.jsonl') if l.strip()}
with open('v2/extra.jsonl','a') as f:
    for s in (0,1):
        for i,t in B.items():
            n=4+s;o='v2/face/%s-serious_%d.png'%(i,n)
            if o in have: continue
            p="Change only the facial expression: "+t+"."+FK.U+FK.K+FV.D.get(i,"")
            f.write(json.dumps(dict(name='%s-serious_%d'%(i,n),g='7 点検の直し',o=o,m='k',p=p,seed=(7,23)[s],refs=['b/%s.png'%i],w=608,h=720,use='リーチ・ロン'),ensure_ascii=False)+'\n')
