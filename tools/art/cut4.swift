// アニメ絵の切り抜き（本番・表情用。cut3 の色合わせを「人物の内側だけ」で求めるように直した）
// 色合わせ: 表情の絵と基準の絵の両方で Vision の前景を取り、両方とも人物の内側（0.95 以上）の画素だけで最小二乗。背景の灰色で線が薄くなるのを防ぐ
// 無地の背景を色で抜く／Vision の前景で抜く、を選べる
// 使い方: cut4 出力 画像 [基準の画像|-] [key|vision] [顔 x,y,幅,目の高さ（元の画素）|auto] [出力の幅=600]
import AppKit
import Vision
import CoreImage
let a=CommandLine.arguments
func load(_ p:String)->CGImage{let s=CGImageSourceCreateWithURL(URL(fileURLWithPath:p) as CFURL,nil)!;return CGImageSourceCreateImageAtIndex(s,0,nil)!}
func face(_ im:CGImage)->(CGRect,CGFloat)?{
  let r=VNDetectFaceLandmarksRequest();try? VNImageRequestHandler(cgImage:im).perform([r])
  var res=r.results ?? [];var how="landmarks"
  if res.isEmpty{let r2=VNDetectFaceRectanglesRequest();try? VNImageRequestHandler(cgImage:im).perform([r2]);res=r2.results ?? [];how="rect"}  // アニメの顔は目鼻の検出が通らないことがある。顔の枠だけ取る
  guard let f=res.max(by:{$0.boundingBox.width<$1.boundingBox.width}) else{return nil};print("face by \(how)")
  let W=CGFloat(im.width),H=CGFloat(im.height);let b=f.boundingBox
  let R=CGRect(x:b.minX*W,y:(1-b.maxY)*H,width:b.width*W,height:b.height*H)
  var ey=R.minY+R.height*0.38
  if let l=f.landmarks,let e1=l.leftEye,let e2=l.rightEye{
    let p=(e1.normalizedPoints+e2.normalizedPoints);let m=p.map{$0.y}.reduce(0,+)/CGFloat(p.count)
    ey=(1-(b.minY+m*b.height))*H}
  return (R,ey)}
let im=load(a[2]);let ref=(a.count>3 && a[3] != "-") ? load(a[3]):im
let mode=a.count>4 ? a[4]:"key"
let OW=a.count>6 ? Int(a[6])!:600,OH=OW*7/6
let W=CGFloat(im.width),H=CGFloat(im.height),w=im.width,h=im.height
var R:CGRect,ey:CGFloat
if a.count>5 && a[5] != "auto"{let v=a[5].split(separator:",").map{CGFloat(Double($0)!)};let kx=W/CGFloat(ref.width),ky=H/CGFloat(ref.height);R=CGRect(x:v[0]*kx,y:v[1]*ky,width:v[2]*kx,height:v[2]*ky);ey=v[3]*ky;print("face manual (基準の画像の画素で)")}
else{guard let (R0,e0)=face(ref) else{print("NOFACE \(a[2])");exit(2)}
  let kx=W/CGFloat(ref.width),ky=H/CGFloat(ref.height);R=CGRect(x:R0.minX*kx,y:R0.minY*ky,width:R0.width*kx,height:R0.height*ky);ey=e0*ky
  print("face vision x=\(Int(R.minX)) y=\(Int(R.minY)) w=\(Int(R.width)) eye=\(Int(ey))")}
// 表情違いは、元の絵に色を合わせ直す（cut.swift と同じ最小二乗）
func px(_ im:CGImage,_ w:Int,_ h:Int)->(CGContext,UnsafeMutablePointer<UInt8>){
  let c=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
  c.interpolationQuality = .high;c.draw(im,in:CGRect(x:0,y:0,width:w,height:h));return (c,c.data!.assumingMemoryBound(to:UInt8.self))}
func fgmask(_ im:CGImage,_ w:Int,_ h:Int)->[Float]{
  let q=VNGenerateForegroundInstanceMaskRequest();let hd=VNImageRequestHandler(cgImage:im)
  guard (try? hd.perform([q])) != nil,let o=q.results?.first,let b=try? o.generateScaledMaskForImage(forInstances:o.allInstances,from:hd) else{return [Float](repeating:1,count:w*h)}
  CVPixelBufferLockBaseAddress(b,.readOnly);let bw=CVPixelBufferGetWidth(b),bh=CVPixelBufferGetHeight(b),rb=CVPixelBufferGetBytesPerRow(b)
  let bp=CVPixelBufferGetBaseAddress(b)!.assumingMemoryBound(to:UInt8.self);var m=[Float](repeating:0,count:w*h)
  // 小さくした時の1画素ぶんの中の最小（人物のふちを含めない）
  for y in 0..<h{for x in 0..<w{var mn:Float=1;let fx0=x*bw/w,fx1=max(fx0+1,(x+1)*bw/w),fy0=y*bh/h,fy1=max(fy0+1,(y+1)*bh/h)
    for fy in stride(from:fy0,to:fy1,by:2){let row=bp.advanced(by:fy*rb).withMemoryRebound(to:Float32.self,capacity:bw){$0};for fx in stride(from:fx0,to:fx1,by:2){mn=min(mn,row[fx])}}
    m[y*w+x]=mn}}   // CGContext の画素も Vision の mask も上から
  return m}
func matched(_ im:CGImage,_ ref:CGImage)->CGImage{
  let w=152,h=180,(c1,p)=px(im,w,h),(c2,q)=px(ref,w,h);var A=[[Double]](repeating:[Double](repeating:0,count:7),count:4)
  let m1=fgmask(im,w,h),m2=fgmask(ref,w,h);var n=0
  for i in 0..<w*h where m1[i]>0.95 && m2[i]>0.95{n+=1;let v=[Double(p[i*4]),Double(p[i*4+1]),Double(p[i*4+2]),255.0]
    for r in 0..<4{for k in 0..<4{A[r][k]+=v[r]*v[k]};for o in 0..<3{A[r][4+o]+=v[r]*Double(q[i*4+o])}}}
  print("match pixels=\(n)")
  for r in 0..<4{let d=A[r][r];for k in 0..<7{A[r][k]/=d};for s in 0..<4 where s != r{let f=A[s][r];for k in 0..<7{A[s][k]-=f*A[r][k]}}}
  let (c,d)=px(im,im.width,im.height);_=(c1,c2)
  for i in 0..<im.width*im.height{let v=[Double(d[i*4]),Double(d[i*4+1]),Double(d[i*4+2]),255.0]
    for o in 0..<3{var t=0.0;for k in 0..<4{t+=A[k][4+o]*v[k]};d[i*4+o]=UInt8(max(0,min(255,t.rounded())))}}
  return c.makeImage()!}
let imc=(a.count>3 && a[3] != "-") ? matched(im,ref):im
// 画素を取り出す
let cs=CGColorSpace(name:CGColorSpace.sRGB)!
let ctx=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
ctx.draw(imc,in:CGRect(x:0,y:0,width:W,height:H));let p=ctx.data!.assumingMemoryBound(to:UInt8.self)
var alpha=[Float](repeating:1,count:w*h)
if mode=="key"{
  // ふちの画素の中央値を背景の色とする
  var bs:[[Int]]=[[],[],[]]
  for x in stride(from:0,to:w,by:3){for y in [2,h-3]{for c in 0..<3{bs[c].append(Int(p[(y*w+x)*4+c]))}}}
  for y in stride(from:0,to:h,by:3){for x in [2,w-3]{for c in 0..<3{bs[c].append(Int(p[(y*w+x)*4+c]))}}}
  let bg=bs.map{$0.sorted()[$0.count/2]}.map{Float($0)}
  func d(_ i:Int)->Float{let r=Float(p[i*4])-bg[0],g=Float(p[i*4+1])-bg[1],b=Float(p[i*4+2])-bg[2];return (r*r+g*g+b*b).squareRoot()}
  let lo:Float=14,hi:Float=46
  // ふちからつながる「背景に近い色」だけを背景とする（服の中の灰色は残す）
  var isbg=[Bool](repeating:false,count:w*h);var st:[Int]=[]
  for x in 0..<w{st.append(x);st.append((h-1)*w+x)};for y in 0..<h{st.append(y*w);st.append(y*w+w-1)}
  while let i=st.popLast(){if isbg[i]||d(i)>hi{continue};isbg[i]=true;let x=i%w,y=i/w
    if x>0{st.append(i-1)};if x<w-1{st.append(i+1)};if y>0{st.append(i-w)};if y<h-1{st.append(i+w)}}
  for i in 0..<w*h where isbg[i]{let t=(d(i)-lo)/(hi-lo);alpha[i]=max(0,min(1,t))}
  // ふちの色から背景の色を引き戻す（ふちに灰色が残らないように）
  for i in 0..<w*h where alpha[i]<1{let al=alpha[i];if al<=0.02{alpha[i]=0;continue}
    for c in 0..<3{let v=(Float(p[i*4+c])-(1-al)*bg[c])/al;p[i*4+c]=UInt8(max(0,min(255,v)))}}
  print("bg=\(bg.map{Int($0)}) removed=\(isbg.filter{$0}.count*100/(w*h))%")
}else{
  let q=VNGenerateForegroundInstanceMaskRequest();let hd=VNImageRequestHandler(cgImage:im)
  try hd.perform([q]);guard let o=q.results?.first,let b=try? o.generateScaledMaskForImage(forInstances:o.allInstances,from:hd) else{print("NOMASK");exit(3)}
  CVPixelBufferLockBaseAddress(b,.readOnly);let bw=CVPixelBufferGetWidth(b),bh=CVPixelBufferGetHeight(b),rb=CVPixelBufferGetBytesPerRow(b)
  let bp=CVPixelBufferGetBaseAddress(b)!.assumingMemoryBound(to:UInt8.self)
  for y in 0..<h{for x in 0..<w{let fx=x*bw/w,fy=y*bh/h;alpha[y*w+x]=bp.advanced(by:fy*rb).withMemoryRebound(to:Float32.self,capacity:bw){$0[fx]}}}
  // ふちを1画素だけ内側へ（背景の灰色が縁に残らないように）。人物の外側の線はそのまま残る太さ
  var e=alpha;for y in 1..<h-1{for x in 1..<w-1{var m:Float=1;for dy in -1...1{for dx in -1...1{m=min(m,alpha[(y+dy)*w+x+dx])}};e[y*w+x]=m}};alpha=e
  // ふちの半透明の所は、背景の色（四辺の中央値）を引き戻す。暗い地に置いた時の白っぽいふちを消す
  var bs:[[Int]]=[[],[],[]]
  for x in stride(from:0,to:w,by:3){for y in [2]{for c in 0..<3{bs[c].append(Int(p[(y*w+x)*4+c]))}}}
  for y in stride(from:0,to:h,by:3){for x in [2,w-3]{for c in 0..<3{bs[c].append(Int(p[(y*w+x)*4+c]))}}}
  let bg=bs.map{Float($0.sorted()[$0.count/2])}
  for i in 0..<w*h where alpha[i]<0.98{let al=alpha[i];if al<=0.05{alpha[i]=0;continue}
    for c in 0..<3{let v=(Float(p[i*4+c])-(1-al)*bg[c])/al;p[i*4+c]=UInt8(max(0,min(255,v)))}}
}
// 透過の画像にする
let oc=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
let op=oc.data!.assumingMemoryBound(to:UInt8.self)
for i in 0..<w*h{let al=alpha[i];for c in 0..<3{op[i*4+c]=UInt8(Float(p[i*4+c])*al)};op[i*4+3]=UInt8(al*255)}
let full=oc.makeImage()!
// 顔の幅を枠の 37%、目の高さを枠の 40% に（cut.swift と同じ）
var cw=R.width/0.37 as CGFloat
cw=min(cw,(H-ey)/(0.60*140/120))  // 横ははみ出してよい（はみ出した所は透明）。縦は下が足りなくならないように
// 人物が画像の左右の端に触れている時は、その側へはみ出さない（はみ出すと肩が縦にまっすぐ切れて見える）
func touches(_ x:Int,_ ya:CGFloat,_ yb:CGFloat)->Bool{var n=0;for y in max(0,Int(ya))..<min(h,Int(yb)){if alpha[y*w+x]>0.5{n+=1}};return n>3}
var ch0=cw*140/120,y00=ey-ch0*0.40
let tl=touches(1,y00,y00+ch0),tr=touches(w-2,y00,y00+ch0)
if tl && tr && cw>W{cw=W}
var x0=R.midX-cw/2
if tl && x0<0{x0=0};if tr && x0+cw>W{x0=W-cw}
if tl && x0<0{x0=0}
if abs(x0-(R.midX-cw/2))>0.5 || cw<R.width/0.37-0.5{print("edge: left=\(tl) right=\(tr) shift=\(Int(x0-(R.midX-cw/2))) faceRatio=\(String(format:"%.2f",R.width/cw))")}
let ch=cw*140/120,y0=ey-ch*0.40,s=CGFloat(OW)/cw
let c=CGContext(data:nil,width:OW,height:OH,bitsPerComponent:8,bytesPerRow:0,space:cs,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
c.interpolationQuality = .high
c.draw(full,in:CGRect(x:-x0*s,y:CGFloat(OH)-(H-y0)*s,width:W*s,height:H*s))
try NSBitmapImageRep(cgImage:c.makeImage()!).representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:a[1]))
print("ok \(a[1]) crop=\(Int(x0)),\(Int(y0)),\(Int(cw))x\(Int(ch)) bottom=\(Int(y0+ch-H))")
