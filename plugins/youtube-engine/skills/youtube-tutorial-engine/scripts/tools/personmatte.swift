// personmatte <video> <t0> <t1> <outDir> <outW> <outH> [fps=30] [choke=0.22]
// Per-frame person matte (Vision VNGeneratePersonSegmentationRequest, .accurate) for a talking-head span, written as
// RGBA PNGs (white, alpha = matte) named m_<sequence frame>.png, so a composition can lay graphics BEHIND the host:
// base frame → graphics → the same frame masked by this matte. A 3-tap temporal blend (¼ ½ ¼) calms edge flicker.
import AVFoundation
import AppKit
import Vision
import ImageIO
import UniformTypeIdentifiers

let a = CommandLine.arguments
let asset = AVURLAsset(url: URL(fileURLWithPath: a[1]))
let t0 = Double(a[2])!, t1 = Double(a[3])!
let outDir = a[4], OW = Int(a[5])!, OH = Int(a[6])!
let fps = a.count > 7 ? Double(a[7])! : 30
// choke: alpha below `choke` → 0, rescaled above, so the semi-transparent hair fringe (wall colour) doesn't halo over graphics behind her
let choke = a.count > 8 ? Double(a[8])! : 0.22
try? FileManager.default.createDirectory(atPath: outDir, withIntermediateDirectories: true)

let track = asset.tracks(withMediaType: .video)[0]
let reader = try! AVAssetReader(asset: asset)
reader.timeRange = CMTimeRange(start: CMTime(seconds: t0, preferredTimescale: 600), end: CMTime(seconds: t1, preferredTimescale: 600))
let out = AVAssetReaderTrackOutput(track: track, outputSettings: [kCVPixelBufferPixelFormatTypeKey as String: kCVPixelFormatType_32BGRA])
out.alwaysCopiesSampleData = false
reader.add(out); reader.startReading()

let request = VNGeneratePersonSegmentationRequest()
request.qualityLevel = .accurate
request.outputPixelFormat = kCVPixelFormatType_OneComponent8

// mask buffer → OW×OH 8-bit array
func resized(_ buf: CVPixelBuffer) -> [UInt8] {
  CVPixelBufferLockBaseAddress(buf, .readOnly); defer { CVPixelBufferUnlockBaseAddress(buf, .readOnly) }
  let w = CVPixelBufferGetWidth(buf), h = CVPixelBufferGetHeight(buf), bpr = CVPixelBufferGetBytesPerRow(buf)
  let src = CGContext(data: CVPixelBufferGetBaseAddress(buf), width: w, height: h, bitsPerComponent: 8, bytesPerRow: bpr, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
  let img = src.makeImage()!
  var outBuf = [UInt8](repeating: 0, count: OW * OH)
  outBuf.withUnsafeMutableBytes { p in
    let ctx = CGContext(data: p.baseAddress, width: OW, height: OH, bitsPerComponent: 8, bytesPerRow: OW, space: CGColorSpaceCreateDeviceGray(), bitmapInfo: CGImageAlphaInfo.none.rawValue)!
    ctx.interpolationQuality = .high
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: OW, height: OH))
  }
  return outBuf
}

func write(_ m: [UInt8], frame: Int) {
  var rgba = [UInt8](repeating: 0, count: OW * OH * 4)
  for i in 0..<(OW * OH) { let v = m[i]; rgba[i * 4] = v; rgba[i * 4 + 1] = v; rgba[i * 4 + 2] = v; rgba[i * 4 + 3] = v } // premultiplied white
  rgba.withUnsafeMutableBytes { p in
    let ctx = CGContext(data: p.baseAddress, width: OW, height: OH, bitsPerComponent: 8, bytesPerRow: OW * 4, space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    let img = ctx.makeImage()!
    let url = URL(fileURLWithPath: "\(outDir)/m_\(frame).png") as CFURL
    let dest = CGImageDestinationCreateWithURL(url, UTType.png.identifier as CFString, 1, nil)!
    CGImageDestinationAddImage(dest, img, nil); CGImageDestinationFinalize(dest)
  }
}

var hist: [(Int, [UInt8])] = []
var n = 0
func flush(_ i: Int) { // write hist[i] blended with its neighbours
  let (f, m) = hist[i]
  let p = i > 0 ? hist[i - 1].1 : m, q = i + 1 < hist.count ? hist[i + 1].1 : m
  var o = [UInt8](repeating: 0, count: m.count)
  for k in 0..<m.count { let v = Double(Int(p[k]) + 2 * Int(m[k]) + Int(q[k])) / 1020.0; o[k] = UInt8(max(0, min(1, (v - choke) / (1 - choke))) * 255) }
  write(o, frame: f)
}
while let sb = out.copyNextSampleBuffer() {
  guard let pb = CMSampleBufferGetImageBuffer(sb) else { continue }
  let f = Int((CMSampleBufferGetPresentationTimeStamp(sb).seconds * fps).rounded())
  autoreleasepool {
    try? VNImageRequestHandler(cvPixelBuffer: pb, options: [:]).perform([request])
    if let m = request.results?.first?.pixelBuffer { hist.append((f, resized(m))) }
  }
  if hist.count >= 3 { flush(hist.count - 2); if hist.count > 3 { hist.removeFirst() } }
  n += 1
  if n % 60 == 0 { print("frame \(f)") }
}
if hist.count >= 2 { flush(hist.count - 1) }
if hist.count == 1 { flush(0) }
print("done \(n) frames")
