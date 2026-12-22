// sheet.swift に名前の帯を足した物: sheetL 出力 列数 幅 高さ 背景(dark|色 #rrggbb|画像) 画像[|名前]...
import AppKit
let a=CommandLine.arguments;let cols=Int(a[2])!,w=Int(a[3])!,h=Int(a[4])!;let fs=Array(a[6...]);let rows=(fs.count+cols-1)/cols
let L=30,W=cols*w,H=rows*(h+L)
let c=CGContext(data:nil,width:W,height:H,bitsPerComponent:8,bytesPerRow:0,space:CGColorSpace(name:CGColorSpace.sRGB)!,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
func ld(_ p:String)->CGImage?{guard let s=CGImageSourceCreateWithURL(URL(fileURLWithPath:p) as CFURL,nil) else{return nil};return CGImageSourceCreateImageAtIndex(s,0,nil)}
c.setFillColor(CGColor(red:0.16,green:0.2,blue:0.18,alpha:1));c.fill(CGRect(x:0,y:0,width:W,height:H));c.interpolationQuality = .high
var tile:CGImage?=nil
if a[5].hasPrefix("#"){let v=Int(a[5].dropFirst(),radix:16)!;c.setFillColor(CGColor(red:CGFloat(v>>16&255)/255,green:CGFloat(v>>8&255)/255,blue:CGFloat(v&255)/255,alpha:1));c.fill(CGRect(x:0,y:0,width:W,height:H))}
else if a[5] != "dark"{tile=ld(a[5])}
NSGraphicsContext.current=NSGraphicsContext(cgContext:c,flipped:false)
for (i,f0) in fs.enumerated(){let parts=f0.split(separator:"|",maxSplits:1).map(String.init);let x=(i%cols)*w,y=H-(i/cols+1)*(h+L)
 if let t=tile{c.saveGState();c.clip(to:CGRect(x:x,y:y+L,width:w,height:h));let k=max(CGFloat(w)/CGFloat(t.width),CGFloat(h)/CGFloat(t.height));let tw=CGFloat(t.width)*k,th=CGFloat(t.height)*k;c.draw(t,in:CGRect(x:CGFloat(x)+(CGFloat(w)-tw)/2,y:CGFloat(y+L)+(CGFloat(h)-th)/2,width:tw,height:th));c.restoreGState()}
 if let im=ld(parts[0]){let k=min(CGFloat(w)/CGFloat(im.width),CGFloat(h)/CGFloat(im.height));let iw=CGFloat(im.width)*k,ih=CGFloat(im.height)*k
  c.draw(im,in:CGRect(x:CGFloat(x)+(CGFloat(w)-iw)/2,y:CGFloat(y+L)+(CGFloat(h)-ih),width:iw,height:ih))}
 c.setFillColor(CGColor(red:0.93,green:0.89,blue:0.78,alpha:1));c.fill(CGRect(x:x,y:y,width:w,height:L))
 let s=parts.count>1 ? parts[1]:(parts[0] as NSString).lastPathComponent
 NSAttributedString(string:s,attributes:[.font:NSFont(name:"Hiragino Mincho ProN",size:17) ?? NSFont.systemFont(ofSize:17),.foregroundColor:NSColor(red:0.23,green:0.16,blue:0.13,alpha:1)]).draw(at:NSPoint(x:x+8,y:y+5))}
try NSBitmapImageRep(cgImage:c.makeImage()!).representation(using:.jpeg,properties:[.compressionFactor:0.86])!.write(to:URL(fileURLWithPath:a[1]))
