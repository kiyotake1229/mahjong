#!/bin/bash
# art/ の写真が、アプリ（index.html）と控え（sw.js）の一覧と合っているかを突き合わせる
cd "$(dirname "$0")/../.." || exit 1
node -e '
const fs=require("fs"),have=new Set(fs.readdirSync("art").filter(f=>f.endsWith(".webp")));
const sw=new Function(fs.readFileSync("sw.js","utf8").split("const ASSETS")[0]+";return ART")().map(u=>u.replace("./art/",""));
const html=fs.readFileSync("index.html","utf8"),used=new Set([...html.matchAll(/art\/([a-zA-Z_-]+\.webp)/g)].map(m=>m[1]));
let ng=0;const say=(t,a)=>{if(a.length){ng++;console.log("NG "+t+": "+a.join(" "));}};
say("sw.js にあるが art/ に無い",sw.filter(f=>!have.has(f)));
say("art/ にあるが sw.js に無い",[...have].filter(f=>!sw.includes(f)));
say("index.html が使うが art/ に無い",[...used].filter(f=>!have.has(f)));
let kb=0;for(const f of have)kb+=fs.statSync("art/"+f).size/1024;
console.log((ng?"NG":"OK")+"  "+have.size+" 枚  "+Math.round(kb)+" KB");process.exit(ng?1:0);'
