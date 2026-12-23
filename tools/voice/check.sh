#!/bin/bash
# 声（voice/*.m4a）が、アプリ（index.html の VOICE_PACK）と控え（sw.js の VOICES）の一覧と合っているかを突き合わせる
#   bash tools/voice/check.sh      （終了コード 0＝合っている／1＝足りない・余る物がある）
# ファイルの名前が「だれの・何の声か」と合っているか（取り違え）、空やこわれたファイルが無いかも見る。中身の声そのものは、聞かないと分からない
# 吹き出しの台詞の数・文が、声を作った時（tools/voice/cast.json）と同じかも見る。台詞の文だけ直して、声が古いまま残るのを防ぐため
cd "$(dirname "$0")/../.." || exit 1
node -e '
const fs=require("fs"),have=new Set(fs.readdirSync("voice").filter(f=>!f.startsWith(".")));
const sw=new Function(fs.readFileSync("sw.js","utf8").split("const ASSETS")[0]+";return VOICES")().map(u=>u.replace("./voice/",""));
const html=fs.readFileSync("index.html","utf8");
const grab=(name)=>{const m=html.match(new RegExp("const "+name+"=(\\{[\\s\\S]*?\\n\\});"));if(!m)throw new Error("index.html に "+name+" が見つかりません");return new Function("return "+m[1])();};
const P=grab("VOICE_PACK"),B=grab("BANTER"),cast=JSON.parse(fs.readFileSync("tools/voice/cast.json","utf8"));
let ng=0;const say=(t,a)=>{a=[...new Set(a)];if(a.length){ng++;console.log("NG "+t+": "+a.join(" "));}};
const CALLS="riichi ron tsumo pon chi kan".split(" "),OTHER=["cut","win","lose"];
const app=[],key=[],num=[],txt=[],name=[];
for(const who in P){
  for(const k in P[who])if(k!=="b"){if(!CALLS.concat(OTHER).includes(k))key.push(who+"."+k);const F=[].concat(P[who][k]);app.push(...F);F.forEach((f,i)=>{if(f!==who+"-"+k+".m4a"&&!(Array.isArray(P[who][k])&&f===who+"-"+k+i+".m4a"))name.push(who+"."+k+"→"+f);});}
  for(const ev in P[who].b||{}){const a=P[who].b[ev],L=B[who]&&B[who][ev],C=cast[who]&&cast[who].banter[ev];app.push(...a.filter(Boolean));a.forEach((f,i)=>{if(f&&f!==who+"-"+ev+i+".m4a")name.push(who+"."+ev+i+"→"+f);});
    if(!L){key.push(who+".b."+ev);continue;}
    if(a.length!==L.length)num.push(who+"."+ev+"（声 "+a.length+"・台詞 "+L.length+"）");
    a.forEach((f,i)=>{if(f&&(!C||!C[i]||C[i][0]!==L[i]))txt.push(who+"."+ev+i);});}
}
say("sw.js にあるが voice/ に無い",sw.filter(f=>!have.has(f)));
say("voice/ にあるが sw.js に無い",[...have].filter(f=>!sw.includes(f)));
say("アプリが使うが voice/ に無い",app.filter(f=>!have.has(f)));
say("voice/ にあるがアプリが使わない",[...have].filter(f=>!app.includes(f)));
say("名前が、だれの・何の声かと合わない（取り違え）",name);
say("空・小さすぎる（1KB 未満）・m4a でない",[...have].filter(f=>{const b=fs.readFileSync("voice/"+f);return b.length<1024||b.toString("latin1",4,8)!=="ftyp";}));
say("アプリが知らない鍵",key);
say("台詞の数と合わない",num);
say("声を作った時と台詞の文が違う（cast.json と比べた）",txt);
let kb=0;for(const f of have)kb+=fs.statSync("voice/"+f).size/1024;
console.log((ng?"NG":"OK")+"  "+have.size+" 本  "+Math.round(kb)+" KB（アプリの一覧 "+new Set(app).size+" 本・sw.js "+sw.length+" 本・人物 "+Object.keys(P).length+" 人）");process.exit(ng?1:0);'
