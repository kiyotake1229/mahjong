# v2 会話用の近い背景（sn-<場所>）の指示文
BG="Hand-painted Japanese TV anime background art, as used behind a talking character in a hand-drawn cel animation dialogue shot. "
TAIL=(" Close conversation-distance background seen straight on at eye level: only what is directly behind a person standing one and a half meters away, large simple shapes, "
"slightly soft edges as if gently out of focus. Soft painterly brush texture with slight watercolor unevenness inside flat areas, very few lines. "
"Quiet uncluttered middle of the image. Muted, slightly desaturated palette, matte flat colors, no glow, no bloom, no light rays, no lens flare, no sparkles. "
"No tables, no chairs, no floor visible. Empty scene with no people, no human figures, no silhouettes. No text, no letters, no numbers, no writing anywhere, no posters, no logos.")
# 場所: (今の背景 1152x720 から切り出す所 x0,y0,x1,y1（16:10）, 近づいた絵の説明)
P={
'store':((598,44,1150,389),"Inside an old small mahjong parlor at night: an aged jade green plaster wall with faint stains, a dark wooden shelf with a few plain brown glass bottles without any labels and white tea cups on one side, a dark wooden pillar and window frame on the right, one green enamel pendant lamp hanging high at the upper left giving warm yellow lamplight. "),
'storeNight':((200,50,680,350),"The same old mahjong parlor after closing time, almost dark: a wooden sliding door with frosted glass panes on the right through which pale blue moonlight comes in, a dark jade green plaster wall in deep blue shadow, a dark wood pillar and wainscot, one green enamel pendant lamp hanging high near the top of the image, dimly lit. "),
'alley':((560,150,1040,450),"A narrow old back alley at night in the rain: the wall of an old wooden building very close, a wooden lattice window with dim warm yellow light behind frosted glass on the left, a closed gray metal shutter on the right, a drain pipe and a utility pole, dark blue-gray wet surfaces. "),
'hall':((0,60,480,360),"A plain community center hall in the daytime: a cream painted wall and a square pillar, a large bright window with pale yellow-green curtains on the left, the edge of a wide plain red banner with nothing on it high at the upper right, bright slightly dull daylight. "),
'hisui':((420,70,880,357),"Inside an immaculate cold quiet mahjong parlor at night: a dark teal wall with two small plain empty dark picture frames, a dark wood wainscot along the bottom, one slim pale hanging lamp high at the upper right giving cold greenish white light. "),
'hospital':((470,230,950,530),"Right in front of a city hospital entrance at dusk: a pale violet-gray concrete wall and pillar, large glass doors with thin frames glowing soft cream yellow on the left, a strip of orange and purple evening sky with a bare tree branch on the right. "),
'kurohai':((640,30,1072,300),"Inside a sinister windowless underground mahjong den: a dark red wall with old peeling paint, a black pillar on the right, one hard gray metal lamp shade hanging high at the upper left lighting a patch of the red wall, a flat pale band of cigarette smoke, everything else in dark shadow. "),
'tower':((40,170,400,395),"Penthouse office on the top floor of a skyscraper at night: a tall floor-to-ceiling window right behind with thick dark vertical window frames, beyond the glass a big city at night far below painted as small flat dots of warm and cool light, dark navy sky, a dark stone pillar on the right. "),
}
# 新しく描く方（z）は「mahjong」「table」と書くと、否定でも卓と椅子を描く（試し1で確かめた）→ 家具の言葉を一切入れず、壁の上半分だけを写す
TAILZ=(TAIL.replace(" No tables, no chairs, no floor visible."," ").replace("No tables, no chairs, no floor visible. ","")
 .replace("only what is directly behind a person standing one and a half meters away, ","only the upper half of the wall, from chest height up to the ceiling, the bottom edge of the image cuts across the wall at chest height, "))
def zp(i):
    t=P[i][1]
    for a,b in (("mahjong parlor","shop"),("mahjong den","room"),("Penthouse office","A room"),("floor-to-ceiling window","full-height window"),("community center hall","community center"),(" and wainscot",""),(", a dark wood wainscot along the bottom","")): t=t.replace(a,b)
    return BG+t+TAILZ
def kp(i): return ("Repaint this image as a finished clean anime background. Keep the same place, the same overall brightness, the same warm and cool colors, the same lighting and the same soft painterly style with thin faint lines. "
 "It shows: "+P[i][1]+TAIL)
