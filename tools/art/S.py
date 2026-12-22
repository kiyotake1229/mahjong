# 場所12枚（画風 A：テレビアニメの背景美術）の指示文
# 元: 写真版の scenes.py の場所の設定と、試し描きの画風 A の背景の文（BG）
# 出力: s/try/<id>_<n>.png、合格を s/<id>.png（書き出しの大きさに切った物）
BG="Hand-painted Japanese TV anime background art, as used behind hand-drawn cel animation characters. "
TAIL=(" Soft painterly brush texture with slight watercolor unevenness inside flat areas, very few thin dark lines only on the large shapes, "
"distant parts lighter and cooler with fewer details, everything in focus, no depth of field, no blur. Muted, slightly desaturated palette. "
"Matte flat colors, no glow, no bloom, no light rays, no lens flare, no sparkles, no particles. "
"Empty scene with no people, no human figures, no silhouettes, no shadows of people. No text, no letters, no numbers, no writing anywhere, no posters, no logos.")
LAMP="warm light from the green enamel pendant lamps above, slightly from the left"
SHOPFRONT=("a tiny old two-story wooden mahjong parlor storefront: above the entrance a wide horizontal signboard made of dark weathered wooden planks, "
"completely plain and blank with nothing written or carved on it, lit from above by two small gooseneck lamps; below it a short dark jade green cloth noren curtain without any marks, "
"and wooden lattice sliding doors with warm yellow light glowing through frosted glass. A potted plant on the left of the door and an umbrella stand on the right. ")
BAR=("a dark worn wooden bar counter, the top edge of the counter is one perfectly straight horizontal line across the whole width of the image, seen straight on at eye level. "
"Behind the counter an aged dark jade green plaster wall with faint stains, a dark wood wainscot along the lower part of the wall. ")
S={
'title_l':(1536,864,BG+"Rainy night in a narrow old back street. Straight-on eye-level view, "+SHOPFRONT+
 "The storefront is in the center of the frame and the blank signboard sits in the upper part of the frame, its top edge about one fifth down from the top of the image. "
 "Wet dark asphalt reflects the warm light as flat painted streaks. Dark closed shops with shutters on both sides, a utility pole and wires. Deep blue-gray night colors with warm lamplight. "),
'title_p':(800,1424,BG+"Rainy night in a narrow old back street. Vertical composition, straight-on eye-level view, "+SHOPFRONT+
 "The storefront fills the width of the frame; the blank signboard is about one third down from the top of the image. "
 "Above the building a dark night sky with utility wires. Wet dark asphalt in the foreground reflects the warm light as flat painted streaks. Deep blue-gray night colors with warm lamplight. "),
'home_l':(1536,768,BG+"Inside an old small mahjong parlor at night, seen from a customer's seat at the bar counter. "+BAR+
 "In the foreground "+"the counter fills the bottom quarter of the image. "
 "On the LEFT third, on the back wall behind the counter, wooden shelves with plain brown and green glass bottles without labels and white ceramic tea cups, one pendant lamp with a green enamel shade hanging above. "
 "High on the wall in the middle of the image hangs a small horizontal wooden plaque of dark weathered wood, completely plain and blank. "
 "The RIGHT half of the image is an empty plaster wall with nothing on it, softly lit by the lamp. "+LAMP+". "),
'home_p':(800,1424,BG+"Inside an old small mahjong parlor at night, seen from a customer's seat at the bar counter, vertical composition. "+BAR+
 "The upper half of the image is an empty plaster wall with nothing on it, softly lit by one pendant lamp with a green enamel shade hanging near the top left. "
 "In the middle of the image on the right, a small horizontal wooden plaque of dark weathered wood hangs on the wall, completely plain and blank. "
 "Below it on the left, a short wooden shelf on the back wall with plain brown and green glass bottles without labels and white ceramic tea cups. "
 "In the foreground the counter fills the bottom third of the image. "+LAMP+". "),
'store':(1152,720,BG+"Interior of an old small mahjong parlor near a train station at night, empty. Two square mahjong tables with jade green felt and a few white tiles on them, worn wooden chairs, "
 "low pendant lamps with green enamel shades casting warm pools of light from above, aged dark jade green plaster walls with faint stains, dark wood wainscot, "
 "a wooden bar counter with plain bottles and tea cups at the back. Palette of jade green, dark brown wood, off-white and warm lamplight, cool violet-gray shadows. "),
'storeNight':(1152,720,BG+"Interior of the same old small mahjong parlor after closing time, empty. Almost dark, wooden chairs placed upside down on the tables, "
 "only one low pendant lamp with a green enamel shade is still lit over one jade green mahjong table, the rest of the room in deep blue shadow, "
 "pale moonlight and street light coming through a frosted glass sliding door. Dark jade green plaster walls, dark wood wainscot. "),
'alley':(1152,720,BG+"A narrow back alley behind a small train station on a rainy night, empty. Wet asphalt with puddles reflecting a few dim lights as flat painted shapes, "
 "closed metal shutters, air conditioner units, tangled overhead wires, and far down the alley one small old wooden storefront with a faint warm light behind lattice doors. "
 "Cold blue-gray atmosphere. "),
'tower':(1152,720,BG+"Penthouse office on the top floor of a skyscraper at night, empty. Floor-to-ceiling windows with a wide view of a big city at night, city lights painted as small flat dots of warm and cool color, "
 "dark polished stone floor, a single mahjong table with dark green felt in the middle and four black leather chairs, cold minimal luxury, dim indirect lighting. "),
'kurohai':(1152,720,BG+"Interior of a sinister underground mahjong den at night, empty. One mahjong table with green felt under a single hard overhead lamp, a thin haze of cigarette smoke painted as flat pale shapes, "
 "dark red walls with peeling paint, black leather chairs, an ashtray on a small side table, everything else falls into dark shadow. "),
'hisui':(1152,720,BG+"Interior of an immaculate quiet mahjong parlor at night, empty. Two square mahjong tables with jade green felt, pale cold greenish light from slim hanging lamps, "
 "dark teal walls with a row of small plain picture frames, spotless polished floor, austere and cold atmosphere. "),
'hall':(1152,720,BG+"A plain community center hall prepared for a local mahjong tournament, daytime, empty. Rows of folding tables with green mats and white mahjong tiles, folding chairs, "
 "fluorescent ceiling lights, linoleum floor, a small stage at the far end with a wide plain red banner with nothing on it, cream curtains by the windows. Bright, slightly dull daytime colors. "),
'hospital':(1152,720,BG+"The front entrance of a city hospital at dusk after sunset, empty. A plain white mid-rise building with some lit windows, glowing automatic glass doors under a concrete canopy, "
 "an empty wooden bench and a bare tree, orange and purple evening sky, wet pavement, lonely mood. "),
}
ORDER=['store','home_l','title_l','home_p','title_p','storeNight','alley','tower','kurohai','hisui','hall','hospital']
# 書き出しの大きさ（いまの art/ と同じ）。縦は 800x1424 で作って上下を切る
OUTSIZE={'title_l':(1536,864),'title_p':(800,1390),'home_l':(1536,768),'home_p':(800,1378)}
def scene(i,extra=''): return S[i][2]+extra+TAIL
