#!/bin/bash
# art/ の絵が、アプリ（index.html）と控え（sw.js）の一覧と合っているかを突き合わせる
#   bash tools/art/check.sh      （終了コード 0＝合っている／1＝足りない・余る物がある）
# アプリの一覧は index.html の PT_FACES（人物と表情）・SCENE_NAME・VN_NEAR（物語の場所。引いた絵と近い絵）・ev:（一枚絵）と、title-l/p・home-l/p から作る
cd "$(dirname "$0")/../.." || exit 1
node -e '
const fs=require("fs"),have=new Set(fs.readdirSync("art").filter(f=>f.endsWith(".webp")));
const sw=new Function(fs.readFileSync("sw.js","utf8").split("const ASSETS")[0]+";return ART")().map(u=>u.replace("./art/",""));
const html=fs.readFileSync("index.html","utf8");
const grab=(name)=>{const m=html.match(new RegExp("const "+name+"=(\\{[\\s\\S]*?\\});"));if(!m)throw new Error("index.html に "+name+" が見つかりません");return new Function("return "+m[1])();};
const PT=grab("PT_FACES"),SC=grab("SCENE_NAME");
const app=[];for(const f in PT)for(const id of PT[f].split(" "))for(const x of f.split(" "))app.push(id+"-"+x+".webp");
for(const k in SC)app.push("s-"+k+".webp");
const nm=html.match(/const VN_NEAR=(.+?);/);if(!nm)throw new Error("index.html に VN_NEAR が見つかりません");
for(const k of new Function("return "+nm[1])()){if(!SC[k])throw new Error("VN_NEAR の "+k+" が SCENE_NAME にありません");app.push("sn-"+k+".webp");}
// 物語の一枚絵：index.html が名前で呼ぶ物（ev:"名前"）。まだ物語で使っていない物は、不合格にせず知らせるだけ
const ev=[...html.matchAll(/\bev:["\x27]([a-z]+)["\x27]/g)].map(m=>"ev-"+m[1]+".webp");app.push(...ev);
for(const n of ["title-l","title-p","home-l","home-p"])app.push(n+".webp");
const lit=[...html.matchAll(/art\/([a-zA-Z_-]+\.webp)/g)].map(m=>m[1]);   // index.html にそのまま書いてある名前
let ng=0;const say=(t,a)=>{a=[...new Set(a)];if(a.length){ng++;console.log("NG "+t+": "+a.join(" "));}};
say("sw.js にあるが art/ に無い",sw.filter(f=>!have.has(f)));
say("art/ にあるが sw.js に無い",[...have].filter(f=>!sw.includes(f)));
say("アプリが使うが art/ に無い",app.concat(lit).filter(f=>!have.has(f)));
const idle=[...have].filter(f=>!app.includes(f)&&!lit.includes(f));
say("art/ にあるがアプリが使わない",idle.filter(f=>!f.startsWith("ev-")));
const ie=idle.filter(f=>f.startsWith("ev-"));if(ie.length)console.log("注意 物語でまだ使っていない一枚絵: "+ie.join(" "));
let kb=0;for(const f of have)kb+=fs.statSync("art/"+f).size/1024;
console.log((ng?"NG":"OK")+"  "+have.size+" 枚  "+Math.round(kb)+" KB（アプリの一覧 "+new Set(app).size+" 枚・sw.js "+sw.length+" 枚）");process.exit(ng?1:0);'
