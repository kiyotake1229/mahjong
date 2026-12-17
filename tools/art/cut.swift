// 人物を切り抜き、顔の大きさと位置をそろえて 600x700 の透過PNGにする
// 使い方: cut 出力先 画像 [位置をそろえる基準の画像]
import AppKit
import Vision
import CoreImage
let a=CommandLine.arguments
func load(_ p:String)->CGImage{let s=CGImageSourceCreateWithURL(URL(fileURLWithPath:p) as CFURL,nil)!;return CGImageSourceCreateImageAtIndex(s,0,nil)!}
func face(_ im:CGImage)->(CGRect,CGFloat)?{
  let r=VNDetectFaceLandmarksRequest();try? VNImageRequestHandler(cgImage:im).perform([r])
  guard let f=r.results?.max(by:{$0.boundingBox.width<$1.boundingBox.width}) else{return nil}
  let W=CGFloat(im.width),H=CGFloat(im.height);let b=f.boundingBox
  let R=CGRect(x:b.minX*W,y:(1-b.maxY)*H,width:b.width*W,height:b.height*H)
  var ey=R.minY+R.height*0.38
  if let l=f.landmarks,let e1=l.leftEye,let e2=l.rightEye{
    let p=(e1.normalizedPoints+e2.normalizedPoints);let m=p.map{$0.y}.reduce(0,+)/CGFloat(p.count)
    ey=(1-(b.minY+m*b.height))*H}
  return (R,ey)}
let im=load(a[2]);let ref=a.count>3 ? load(a[3]):im
guard let (R0,ey0)=face(ref) else{print("NOFACE \(a[2])");exit(2)}
let W=CGFloat(im.width),H=CGFloat(im.height)
// 基準の画像と大きさが違う時は、比率を合わせる
let kx=W/CGFloat(ref.width),ky=H/CGFloat(ref.height)
let R=CGRect(x:R0.minX*kx,y:R0.minY*ky,width:R0.width*kx,height:R0.height*ky),ey=ey0*ky
// 切り抜き
// 顔の明るさを人物どうしでそろえる（基準の画像で測り、表情違いにも同じ補正をかける）
func luma(_ im:CGImage,_ r:CGRect)->CGFloat{
  let c=CGContext(data:nil,width:1,height:1,bitsPerComponent:8,bytesPerRow:4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
  c.interpolationQuality = .high;let s=im.cropping(to:r.insetBy(dx:r.width*0.2,dy:r.height*0.15))!
  // 段階的に縮めて平均を取る
  var m=s;for n in [64,16,4]{let d=CGContext(data:nil,width:n,height:n,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!;d.interpolationQuality = .high;d.draw(m,in:CGRect(x:0,y:0,width:n,height:n));m=d.makeImage()!}
  c.draw(m,in:CGRect(x:0,y:0,width:1,height:1));let p=c.data!.assumingMemoryBound(to:UInt8.self)
  return (0.2126*CGFloat(p[0])+0.7152*CGFloat(p[1])+0.0722*CGFloat(p[2]))/255}
// 表情違いは、作った時に色が鮮やかになりがち。元の絵と同じ場所どうしを比べて、色の変換（3x3＋ずらし）を最小二乗で求めて戻す
func px(_ im:CGImage,_ w:Int,_ h:Int)->(CGContext,UnsafeMutablePointer<UInt8>){
  let c=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:w*4,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
  c.interpolationQuality = .high;c.draw(im,in:CGRect(x:0,y:0,width:w,height:h));return (c,c.data!.assumingMemoryBound(to:UInt8.self))}
func matched(_ im:CGImage,_ ref:CGImage)->CGImage{
  let w=76,h=90,(c1,p)=px(im,w,h),(c2,q)=px(ref,w,h);var A=[[Double]](repeating:[Double](repeating:0,count:7),count:4)
  for i in 0..<w*h{let v=[Double(p[i*4]),Double(p[i*4+1]),Double(p[i*4+2]),255.0]
    for r in 0..<4{for k in 0..<4{A[r][k]+=v[r]*v[k]};for o in 0..<3{A[r][4+o]+=v[r]*Double(q[i*4+o])}}}
  for r in 0..<4{let d=A[r][r];for k in 0..<7{A[r][k]/=d};for s in 0..<4 where s != r{let f=A[s][r];for k in 0..<7{A[s][k]-=f*A[r][k]}}}
  let (c,d)=px(im,im.width,im.height);_=(c1,c2)
  for i in 0..<im.width*im.height{let v=[Double(d[i*4]),Double(d[i*4+1]),Double(d[i*4+2]),255.0]
    for o in 0..<3{var t=0.0;for k in 0..<4{t+=A[k][4+o]*v[k]};d[i*4+o]=UInt8(max(0,min(255,t.rounded())))}}
  return c.makeImage()!}
let im2=a.count>3 ? matched(im,ref) : im
let Y=luma(ref,R0),ev=max(-0.75,min(0.6,log2(pow(0.44,2.2)/pow(max(Y,0.05),2.2))*0.75))
let ci=CIImage(cgImage:im2).applyingFilter("CIExposureAdjust",parameters:["inputEV":ev]);var mask:CIImage?
let q=VNGenerateForegroundInstanceMaskRequest();let h=VNImageRequestHandler(cgImage:im)
try h.perform([q]);if let o=q.results?.first,let b=try? o.generateScaledMaskForImage(forInstances:o.allInstances,from:h){mask=CIImage(cvPixelBuffer:b)}
guard var m=mask else{print("NOMASK \(a[2])");exit(3)}
m=m.transformed(by:CGAffineTransform(scaleX:W/m.extent.width,y:H/m.extent.height))
// ふちに残る背景の色を減らすため、わずかに内側へ寄せてぼかす
m=m.applyingFilter("CIMorphologyMinimum",parameters:["inputRadius":1.0]).applyingGaussianBlur(sigma:0.9).cropped(to:ci.extent)
let cut=ci.applyingFilter("CIBlendWithMask",parameters:["inputBackgroundImage":CIImage.empty(),"inputMaskImage":m]).cropped(to:ci.extent)
// 顔の幅を枠の 34%、目の高さを枠の 40% に
var cw=R.width/0.37
// 画の外（左右・下）にはみ出さない大きさに抑える
cw=min(cw,2*min(R.midX,W-R.midX),(H-ey)/(0.60*140/120))
let ch=cw*140/120
let x0=R.midX-cw/2,y0=ey-ch*0.40
let s=600/cw
let ctx=CIContext();let full=ctx.createCGImage(cut,from:ci.extent)!
let c=CGContext(data:nil,width:600,height:700,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
c.interpolationQuality = .high
c.draw(full,in:CGRect(x:-x0*s,y:700-(H-y0)*s,width:W*s,height:H*s))
let rep=NSBitmapImageRep(cgImage:c.makeImage()!)
try rep.representation(using:.png,properties:[:])!.write(to:URL(fileURLWithPath:a[1]))
print("ok \(a[1]) Y=\(String(format:"%.2f",Y)) ev=\(String(format:"%.2f",ev)) face=\(Int(R.width)) crop=\(Int(x0)),\(Int(y0)),\(Int(cw))x\(Int(ch)) of \(Int(W))x\(Int(H)) bottom=\(Int(y0+ch-H))")
