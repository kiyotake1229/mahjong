// 縦方向にだけずらして、傾いた横線（カウンター）を水平にする。使い方: shear out.png in.png 右端で持ち上げる画素数
import CoreImage
import Foundation
let a=CommandLine.arguments,im=CIImage(contentsOf:URL(fileURLWithPath:a[2]))!,w=im.extent.width,h=im.extent.height,d=CGFloat(Double(a[3])!)
let t=im.transformed(by:CGAffineTransform(a:1,b:d/w,c:0,d:1,tx:0,ty:0))   // 左端はそのまま、右端を d 上げる
let r=CGRect(x:0,y:max(0,d),width:w,height:h-abs(d))
try! CIContext().writePNGRepresentation(of:t.cropped(to:r).transformed(by:CGAffineTransform(translationX:0,y:-r.minY)),to:URL(fileURLWithPath:a[1]),format:.RGBA8,colorSpace:CGColorSpace(name:CGColorSpace.sRGB)!)
