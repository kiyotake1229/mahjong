// 確認用に並べた1枚を作る: sheet 出力 列数 幅 高さ 背景(dark|scene画像) 画像...
import AppKit
let a=CommandLine.arguments;let cols=Int(a[2])!,w=Int(a[3])!,h=Int(a[4])!;let fs=Array(a[6...]);let rows=(fs.count+cols-1)/cols
let W=cols*w,H=rows*h
let c=CGContext(data:nil,width:W,height:H,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
func ld(_ p:String)->CGImage?{guard let s=CGImageSourceCreateWithURL(URL(fileURLWithPath:p) as CFURL,nil) else{return nil};return CGImageSourceCreateImageAtIndex(s,0,nil)}
c.setFillColor(CGColor(red:0.16,green:0.2,blue:0.18,alpha:1));c.fill(CGRect(x:0,y:0,width:W,height:H));c.interpolationQuality = .high
if a[5] != "dark",let b=ld(a[5]){c.draw(b,in:CGRect(x:0,y:0,width:W,height:H))}
for (i,f) in fs.enumerated(){guard let im=ld(f) else{continue};let x=(i%cols)*w,y=H-(i/cols+1)*h
 let k=min(CGFloat(w)/CGFloat(im.width),CGFloat(h)/CGFloat(im.height));c.draw(im,in:CGRect(x:CGFloat(x),y:CGFloat(y),width:CGFloat(im.width)*k,height:CGFloat(im.height)*k))}
try NSBitmapImageRep(cgImage:c.makeImage()!).representation(using:.jpeg,properties:[.compressionFactor:0.85])!.write(to:URL(fileURLWithPath:a[1]))
