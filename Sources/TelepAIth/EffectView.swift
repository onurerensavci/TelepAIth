import SwiftUI

/// Efektlerin çizimi (Windows'ta RobotView.DrawEffect, aynı şekiller). Alan 140 × 150: kafa alanına göre -20, -25'ten başlar.
/// energy (0…1): robot ses çıkaran bir an yaşayınca yükselir, efekt büyür ve parlar.
struct EffectView: View {
    let id: String
    let time: TimeInterval
    let energy: Double

    var body: some View {
        Canvas { ctx, _ in
            ctx.translateBy(x: 20, y: 25)
            EffectView.draw(id, in: ctx, t: time, e: energy)
        }
        .frame(width: 140, height: 150)
        .position(x: 50, y: 50)
        .allowsHitTesting(false)
    }

    private static func c(_ r: Double, _ g: Double, _ b: Double, _ a: Double) -> Color {
        Color(red: r, green: g, blue: b).opacity(Swift.max(0, Swift.min(1, a)))
    }

    /// Robotun penceresi kafanın her yanında ancak ~14 nokta yer bırakıyor: efektler -12…112 içinde kalır,
    /// kenarlara yaklaşınca yumuşakça söner (sert kesik görünmesin)
    private static func edge(_ x: Double, _ y: Double) -> Double {
        func c(_ v: Double) -> Double { Swift.max(0, Swift.min(1, v)) }
        return c((x + 12) / 10) * c((112 - x) / 10) * c((y + 12) / 10) * c((112 - y) / 16)
    }

    private static func circle(_ x: Double, _ y: Double, _ r: Double) -> Path {
        Path(ellipseIn: CGRect(x: x - r, y: y - r, width: r * 2, height: r * 2))
    }

    private static func line(_ x1: Double, _ y1: Double, _ x2: Double, _ y2: Double) -> Path {
        var p = Path()
        p.move(to: CGPoint(x: x1, y: y1))
        p.addLine(to: CGPoint(x: x2, y: y2))
        return p
    }

    static func draw(_ id: String, in ctx: GraphicsContext, t: Double, e: Double) {
        let tau = Double.pi * 2
        let round = StrokeStyle(lineWidth: 1, lineCap: .round, lineJoin: .round)
        func stroke(_ p: Path, _ color: Color, _ w: Double) {
            var s = round
            s.lineWidth = w
            ctx.stroke(p, with: .color(color), style: s)
        }
        switch id {
        case "sun":
            let cx = 50.0, cy = 48.0, r = 50 + 6 * e
            ctx.fill(circle(cx, cy, r), with: .radialGradient(
                Gradient(colors: [c(1, 0.86, 0.35, 0.42 + 0.3 * e), c(1, 0.75, 0.3, 0)]),
                center: CGPoint(x: cx, y: cy), startRadius: 30, endRadius: r))
            for i in 0..<12 {
                let a = t * 0.25 + Double(i) * tau / 12
                let r1 = 44.0, r2 = 50 + 5 * e + 2 * sin(t * 2 + Double(i))
                stroke(line(cx + cos(a) * r1, cy + sin(a) * r1, cx + cos(a) * r2, cy + sin(a) * r2),
                       c(1, 0.8, 0.3, 0.45 + 0.35 * e), i % 2 == 1 ? 2 : 3)
            }
        case "rainbow":
            let colors: [(Double, Double, Double)] = [(1, 0.35, 0.35), (1, 0.62, 0.25), (1, 0.88, 0.3),
                                                      (0.4, 0.85, 0.45), (0.35, 0.65, 1), (0.65, 0.45, 1)]
            for (i, k) in colors.enumerated() {
                let r = 58 - Double(i) * 3.2 + 2 * e
                var p = Path()
                for s in 0...32 {
                    let a = Double.pi * (1.04 + 0.92 * Double(s) / 32)
                    let pt = CGPoint(x: 50 + cos(a) * r, y: 64 + sin(a) * r)
                    if s == 0 { p.move(to: pt) } else { p.addLine(to: pt) }
                }
                stroke(p, c(k.0, k.1, k.2, (0.5 + 0.35 * e) * (0.85 + 0.15 * sin(t * 2 + Double(i)))), 3.2)
            }
        case "aurora":
            // Kafanın üstünde kavis yapan ışık şeritleri; uçlarda saydamlaşır
            let colors: [(Double, Double, Double)] = [(0.3, 1, 0.6), (0.3, 0.85, 1), (0.75, 0.45, 1)]
            for k in 0..<3 {
                var p = Path()
                var x = -10.0
                while x <= 110 {
                    let y = 6 + Double(k) * 6 + 0.0045 * (x - 50) * (x - 50)
                        + sin(x * 0.07 + t * (0.8 + 0.25 * Double(k)) + Double(k) * 1.3) * (2.5 + 3 * e)
                    if x == -10 { p.move(to: CGPoint(x: x, y: y)) } else { p.addLine(to: CGPoint(x: x, y: y)) }
                    x += 4
                }
                let col = colors[k]
                func band(_ a: Double) -> GraphicsContext.Shading {
                    .linearGradient(Gradient(stops: [.init(color: c(col.0, col.1, col.2, 0), location: 0),
                                                     .init(color: c(col.0, col.1, col.2, a), location: 0.22),
                                                     .init(color: c(col.0, col.1, col.2, a), location: 0.78),
                                                     .init(color: c(col.0, col.1, col.2, 0), location: 1)]),
                                    startPoint: CGPoint(x: -10, y: 0), endPoint: CGPoint(x: 110, y: 0))
                }
                var wide = round
                wide.lineWidth = 9 + 3 * e
                ctx.stroke(p, with: band(0.14 * (1 + 0.9 * e)), style: wide)
                var thin = round
                thin.lineWidth = 3.5 + 1.5 * e
                ctx.stroke(p, with: band(0.34 * (1 + 0.9 * e)), style: thin)
            }
        case "stars":
            for i in 0..<9 {
                let a = (Double(i) * 40 + 10) * .pi / 180, r = 52 + Double(i % 3) * 3
                let x = 50 + cos(a) * r, y = 48 + sin(a) * r * 0.92
                let s = 0.5 + 0.5 * sin(t * (1.5 + Double(i) * 0.3) + Double(i) * 2)
                let size = (1.8 + 1.6 * s) * (1 + 0.7 * e)
                var p = Path()
                let mid = CGPoint(x: x, y: y)
                p.move(to: CGPoint(x: x, y: y - size))
                p.addQuadCurve(to: CGPoint(x: x + size, y: y), control: mid)
                p.addQuadCurve(to: CGPoint(x: x, y: y + size), control: mid)
                p.addQuadCurve(to: CGPoint(x: x - size, y: y), control: mid)
                p.addQuadCurve(to: CGPoint(x: x, y: y - size), control: mid)
                ctx.fill(p, with: .color(c(1, 0.95, 0.7, (0.35 + 0.65 * s) * edge(x, y))))
            }
        case "hearts":
            for i in 0..<7 {
                let ph = (t * 0.13 + Double(i) / 7).truncatingRemainder(dividingBy: 1)
                let y = 104 - ph * 112, x = 8 + Double(i * 37 % 84) + sin(t * 1.2 + Double(i)) * 6
                let s = (3 + 1.2 * Double(i % 3)) * (1 + 0.6 * e)
                var p = Path()
                p.move(to: CGPoint(x: x, y: y + s * 0.9))
                p.addCurve(to: CGPoint(x: x, y: y - s * 0.35), control1: CGPoint(x: x - s * 1.4, y: y - s * 0.1),
                           control2: CGPoint(x: x - s * 0.7, y: y - s * 1.1))
                p.addCurve(to: CGPoint(x: x, y: y + s * 0.9), control1: CGPoint(x: x + s * 0.7, y: y - s * 1.1),
                           control2: CGPoint(x: x + s * 1.4, y: y - s * 0.1))
                ctx.fill(p, with: .color(c(1, 0.42, 0.62, sin(ph * .pi) * (0.55 + 0.4 * e) * edge(x, y))))
            }
        case "bubbles":
            for i in 0..<8 {
                let ph = (t * 0.11 + Double(i) / 8).truncatingRemainder(dividingBy: 1)
                let y = 104 - ph * 112, x = 6 + Double(i * 41 % 88) + sin(t * 1.5 + Double(i) * 2) * 5
                let r = (1.8 + Double(i % 3)) * (1 + 0.5 * e)
                let a = sin(ph * .pi) * (0.55 + 0.4 * e) * edge(x, y)
                ctx.fill(circle(x, y, r), with: .color(c(0.7, 0.9, 1, a * 0.18)))
                stroke(circle(x, y, r), c(0.85, 0.95, 1, a), 0.8)
                ctx.fill(circle(x - r * 0.35, y - r * 0.35, r * 0.25), with: .color(c(1, 1, 1, a * 0.9)))
            }
        case "fireflies":
            for i in 0..<8 {
                let d = Double(i)
                let x = 50 + cos(t * 0.4 * (1 + Double(i % 3) * 0.3) + d * 1.7) * 56
                let y = 50 + sin(t * 0.5 * (1 + Double(i % 2) * 0.4) + d * 2.3) * 50
                let b = (0.5 + 0.5 * sin(t * 3 + d * 1.3)) * edge(x, y)
                ctx.fill(circle(x, y, 4 + 2 * e), with: .color(c(0.8, 1, 0.4, 0.18 * b * (1 + 1.2 * e))))
                ctx.fill(circle(x, y, 1.2 + 0.5 * e), with: .color(c(0.9, 1, 0.55, 0.45 + 0.55 * b)))
            }
        case "rain":
            for i in 0..<14 {
                let y = (t * 75 + Double(i * 29)).truncatingRemainder(dividingBy: 124) - 12
                let x = 4 + Double(i * 41 % 108) - (y + 12) * 0.12
                let len = 5 + 3 * e
                stroke(line(x, y, x - len * 0.12, y + len), c(0.6, 0.8, 1, (0.45 + 0.35 * e) * edge(x, y + len)), 1.1)
            }
        case "leaves":
            let colors: [(Double, Double, Double)] = [(0.95, 0.5, 0.2), (0.85, 0.3, 0.2), (0.95, 0.75, 0.25)]
            for i in 0..<8 {
                let d = Double(i)
                let y = (t * (10 + Double(i % 3) * 3) + d * 43).truncatingRemainder(dividingBy: 124) - 12
                let x = Double(i * 47 % 108) - 4 + sin(t * 1.1 + d) * 5 * (1 + 0.6 * e)
                let rot = sin(t * 1.5 + d) * 0.8 + d
                let s = 1 + 0.4 * e
                var p = Path()
                p.move(to: CGPoint(x: -3.2 * s, y: 0))
                p.addQuadCurve(to: CGPoint(x: 3.2 * s, y: 0), control: CGPoint(x: 0, y: -2.4 * s))
                p.addQuadCurve(to: CGPoint(x: -3.2 * s, y: 0), control: CGPoint(x: 0, y: 2.4 * s))
                let k = colors[i % 3]
                ctx.fill(p.applying(CGAffineTransform(rotationAngle: rot).concatenating(CGAffineTransform(translationX: x, y: y))),
                         with: .color(c(k.0, k.1, k.2, 0.85 * edge(x, y))))
            }
        case "confetti":
            let colors: [(Double, Double, Double)] = [(1, 0.4, 0.45), (1, 0.8, 0.3), (0.4, 0.8, 1), (0.5, 0.9, 0.5), (0.8, 0.5, 1)]
            for i in 0..<14 {
                let d = Double(i)
                let y = (t * (18 + Double(i % 4) * 4) + d * 31).truncatingRemainder(dividingBy: 124) - 12
                let x = Double(i * 59 % 110) - 5 + sin(t * 2 + d) * 4
                let rot = t * (2 + Double(i % 3)) + d
                let s = 1 + 0.5 * e
                let p = Path(CGRect(x: -1.3 * s, y: -0.7 * s, width: 2.6 * s, height: 1.4 * s))
                let k = colors[i % 5]
                ctx.fill(p.applying(CGAffineTransform(rotationAngle: rot.truncatingRemainder(dividingBy: tau))
                    .concatenating(CGAffineTransform(translationX: x, y: y))),
                         with: .color(c(k.0, k.1, k.2, 0.9 * edge(x, y))))
            }
        case "code":
            // Kod yağmuru: sütunlar hâlinde düşen 1 ve 0'lar (başı parlak, kuyruğu söner)
            for i in 0..<10 {
                let d = Double(i)
                let x = 1 + d * 10.8
                let y = (t * (20 + Double(i % 3) * 7) + d * 37).truncatingRemainder(dividingBy: 136) - 12
                for j in 0..<4 {
                    let yj = y - Double(j) * 7.5
                    let a: Double = (1 - Double(j) * 0.27) * (0.5 + 0.4 * e) * edge(x, yj)
                    if a <= 0.01 { continue }
                    let col = j == 0 ? c(0.8, 1, 0.85, a) : c(0.3, 0.95, 0.5, a)
                    let bit = (i * 3 + j + Int(floor(t * 2 + d))) % 2
                    if bit == 0 {
                        stroke(line(x, yj - 2.4, x, yj + 2.4), col, 1.3)
                    } else {
                        stroke(Path(ellipseIn: CGRect(x: x - 1.5, y: yj - 2.4, width: 3, height: 4.8)), col, 1)
                    }
                }
            }
        case "notes":
            // Müzik notaları: sekizlik notalar sallanarak yükselir
            let colors: [(Double, Double, Double)] = [(1, 0.55, 0.75), (0.55, 0.75, 1), (1, 0.82, 0.35), (0.55, 0.92, 0.6)]
            for i in 0..<7 {
                let d = Double(i)
                let ph = (t * 0.12 + d / 7).truncatingRemainder(dividingBy: 1)
                let y = 106 - ph * 114, x = 4 + Double(i * 43 % 90) + sin(t * 1.3 + d) * 7
                let s = (i % 2 == 0 ? 1.0 : 0.85) * (1 + 0.5 * e)
                let k = colors[i % 4]
                let a: Double = sin(ph * .pi) * (0.65 + 0.35 * e) * edge(x, y)
                let col = c(k.0, k.1, k.2, a)
                let head = Path(ellipseIn: CGRect(x: -2.6 * s, y: -1.9 * s, width: 5.2 * s, height: 3.8 * s))
                ctx.fill(head.applying(CGAffineTransform(rotationAngle: -0.35).concatenating(CGAffineTransform(translationX: x, y: y))),
                         with: .color(col))
                stroke(line(x + 2.3 * s, y - 0.6 * s, x + 2.3 * s, y - 9 * s), col, 1.1 * s)
                var flag = Path()
                flag.move(to: CGPoint(x: x + 2.3 * s, y: y - 9 * s))
                flag.addQuadCurve(to: CGPoint(x: x + 5.6 * s, y: y - 4.6 * s), control: CGPoint(x: x + 5.8 * s, y: y - 7.6 * s))
                stroke(flag, col, 1.1 * s)
            }
        case "coins":
            // Altın paralar: dönerek düşer (dönüşte incelir), parlak kenarlı
            for i in 0..<8 {
                let d = Double(i)
                let y = (t * (16 + Double(i % 3) * 5) + d * 41).truncatingRemainder(dividingBy: 124) - 12
                let x = 6 + Double(i * 47 % 90) + sin(t * 0.9 + d) * 3
                let spin = cos(t * (3 + Double(i % 3)) + d)
                let r = 3.2 * (1 + 0.4 * e), w = r * Swift.max(0.18, abs(spin))
                let a: Double = 0.92 * edge(x, y)
                let coin = Path(ellipseIn: CGRect(x: x - w, y: y - r, width: w * 2, height: r * 2))
                ctx.fill(coin, with: .color(c(1, 0.8, 0.25, a)))
                stroke(coin, c(0.85, 0.58, 0.1, a), 0.7)
                if abs(spin) > 0.45 {
                    stroke(Path(ellipseIn: CGRect(x: x - w * 0.55, y: y - r * 0.55, width: w * 1.1, height: r * 1.1)), c(1, 0.93, 0.6, a), 0.6)
                }
            }
        case "meteors":
            // Kayan yıldızlar: çapraz kayar, kuyruğu söner; arkada soluk yıldızlar göz kırpar
            for i in 0..<5 {
                let d = Double(i)
                let x = 50 + cos(d * 1.9 + 0.4) * 54, y = 46 + sin(d * 1.9 + 0.4) * 50
                let tw = 0.5 + 0.5 * sin(t * 2 + d * 1.7)
                ctx.fill(circle(x, y, 0.9), with: .color(c(1, 0.97, 0.85, (0.25 + 0.4 * tw) * edge(x, y))))
            }
            for i in 0..<4 {
                let d = Double(i)
                let period = 3.2 + d * 0.7
                let ph = (t + d * 1.37).truncatingRemainder(dividingBy: period) / period
                if ph >= 0.5 { continue }
                let q = ph / 0.5
                let sx = -14 + Double(i * 37 % 70), sy = -12 + Double(i * 23 % 44)
                let hx = sx + q * 76, hy = sy + q * 50
                let len = 16 + 8 * e
                let tx = hx - 76 / 91.0 * len, ty = hy - 50 / 91.0 * len
                let a: Double = sin(q * .pi) * (0.75 + 0.25 * e) * edge(hx, hy)
                var style = round
                style.lineWidth = 1.6
                let tail = GraphicsContext.Shading.linearGradient(Gradient(colors: [c(1, 0.95, 0.8, 0), c(1, 0.97, 0.88, a)]),
                                                                  startPoint: CGPoint(x: tx, y: ty), endPoint: CGPoint(x: hx, y: hy))
                ctx.stroke(line(tx, ty, hx, hy), with: tail, style: style)
                ctx.fill(circle(hx, hy, 1.4), with: .color(c(1, 1, 1, a)))
            }
        case "pixels":
            // Pikseller: 8-bit kareler ızgaraya oturarak yükselir ve yanıp söner
            let colors: [(Double, Double, Double)] = [(1, 0.35, 0.45), (0.35, 0.85, 1), (1, 0.85, 0.3), (0.45, 0.95, 0.5), (0.8, 0.5, 1)]
            for i in 0..<12 {
                let d = Double(i)
                let ph = (t * 0.1 + d / 12).truncatingRemainder(dividingBy: 1)
                let y = floor((106 - ph * 114) / 4) * 4, x = floor((2 + Double(i * 29 % 94)) / 4) * 4
                let size = (i % 3 == 0 ? 4.0 : 3.0) * (1 + 0.4 * e)
                let blink = Int(floor(t * 4 + d)) % 3 == 0 ? 0.4 : 1.0
                let k = colors[i % 5]
                let a: Double = sin(ph * .pi) * blink * (0.7 + 0.3 * e) * edge(x, y)
                ctx.fill(Path(CGRect(x: x - size / 2, y: y - size / 2, width: size, height: size)), with: .color(c(k.0, k.1, k.2, a)))
            }
        case "spotlights":
            // Sahne ışıkları: üst köşelerden iki ışık robotun üstüne düşer ve hafifçe gezinir; yerde ışık halkası, havada toz
            for k in 0..<2 {
                let ox = k == 0 ? -8.0 : 108.0, oy = -16.0
                let tx = 50 + (k == 0 ? -6.0 : 6.0) + sin(t * 0.6 + Double(k) * 2.1) * 14, ty = 104.0
                let a = atan2(ty - oy, tx - ox)
                let len = 140.0, spread = 0.13 + 0.03 * e
                var p = Path()
                p.move(to: CGPoint(x: ox, y: oy))
                p.addLine(to: CGPoint(x: ox + cos(a - spread) * len, y: oy + sin(a - spread) * len))
                p.addLine(to: CGPoint(x: ox + cos(a + spread) * len, y: oy + sin(a + spread) * len))
                p.closeSubpath()
                let col: (Double, Double, Double) = k == 0 ? (1, 0.95, 0.75) : (0.8, 0.9, 1)
                let beam = GraphicsContext.Shading.linearGradient(
                    Gradient(colors: [c(col.0, col.1, col.2, 0.3 + 0.25 * e), c(col.0, col.1, col.2, 0.06)]),
                    startPoint: CGPoint(x: ox, y: oy), endPoint: CGPoint(x: ox + cos(a) * len, y: oy + sin(a) * len))
                ctx.fill(p, with: beam)
            }
            ctx.fill(Path(ellipseIn: CGRect(x: 6, y: 92, width: 88, height: 12)), with: .color(c(1, 0.95, 0.8, 0.12 + 0.08 * e)))
            ctx.fill(Path(ellipseIn: CGRect(x: 22, y: 94, width: 56, height: 8)), with: .color(c(1, 0.95, 0.8, 0.16 + 0.1 * e)))
            for i in 0..<7 {
                let d = Double(i)
                let x = 10 + Double(i * 37 % 80) + sin(t * 0.5 + d) * 6
                let y = 20 + Double(i * 23 % 70) + cos(t * 0.4 + d * 1.3) * 5
                let tw = 0.5 + 0.5 * sin(t * 1.8 + d * 2.1)
                ctx.fill(circle(x, y, 0.8), with: .color(c(1, 0.97, 0.85, 0.5 * tw * edge(x, y))))
            }
        case "paint":
            // Boya damlaları: kafanın çevresinde renkli lekeler belirip yayılır, etrafına damlacık sıçrar
            let colors: [(Double, Double, Double)] = [(1, 0.4, 0.45), (1, 0.75, 0.25), (0.35, 0.75, 1), (0.5, 0.88, 0.45), (0.78, 0.5, 1)]
            for i in 0..<6 {
                let d = Double(i)
                let cycle = (t + d * 0.83) / 2.6
                let n = Int(floor(cycle)), ph = cycle - floor(cycle)
                let ang = Double(n % 1000) * 2.4 + d * 1.05
                let rr = 48 + Double((n + i) % 3) * 4
                let x = 50 + cos(ang) * rr, y = 48 + sin(ang) * rr * 0.92
                let grow = 1 - pow(1 - Swift.min(1, ph * 2.2), 3)
                let r = (1.6 + 3 * grow) * (1 + 0.4 * e)
                let a: Double = (1 - ph) * 0.85 * edge(x, y)
                let k = colors[(n + i) % 5]
                ctx.fill(circle(x, y, r), with: .color(c(k.0, k.1, k.2, a)))
                for j in 0..<3 {
                    let da = ang + Double(j) * 2.1 + 0.6
                    let dist = r * (1.3 + 0.5 * grow)
                    ctx.fill(circle(x + cos(da) * dist, y + sin(da) * dist, r * 0.28), with: .color(c(k.0, k.1, k.2, a)))
                }
            }
        case "ideas":
            // Fikir ampulleri: kafanın çevresinde süzülür, sırayla yanar (yanınca ışık saçar)
            for i in 0..<5 {
                let d = Double(i)
                let ang = d * tau / 5 + t * 0.14 - 0.3
                let x = 50 + cos(ang) * 54, y = 46 + sin(ang) * 48 + sin(t * 1.5 + d) * 2
                let b = Swift.max(0, sin(t * 1.6 + d * 1.7))
                let ed = edge(x, y)
                ctx.fill(circle(x, y, 6 + 3 * e), with: .color(c(1, 0.9, 0.4, 0.22 * b * (1 + e) * ed)))
                ctx.fill(circle(x, y - 0.6, 2.9), with: .color(c(1, 0.93, 0.5, (0.45 + 0.55 * b) * ed)))
                ctx.fill(Path(roundedRect: CGRect(x: x - 1.4, y: y + 1.9, width: 2.8, height: 2.2), cornerRadius: 0.6),
                         with: .color(c(0.72, 0.75, 0.84, 0.85 * ed)))
                if b > 0.6 {
                    for j in -1...1 {
                        let ra = -Double.pi / 2 + Double(j) * 0.7
                        stroke(line(x + cos(ra) * 4.6, y - 0.6 + sin(ra) * 4.6, x + cos(ra) * 6.4, y - 0.6 + sin(ra) * 6.4),
                               c(1, 0.9, 0.45, (b - 0.6) * 2.2 * ed), 0.9)
                    }
                }
            }
        case "sparks":
            // Kıvılcımlar: çevrede patlayan kısa ışık çizgileri, hafifçe aşağı düşer
            for i in 0..<5 {
                let d = Double(i)
                let cycle = (t + d * 0.47) / 1.9
                let n = Int(floor(cycle)), ph = cycle - floor(cycle)
                let ang = Double(n % 1000) * 2.7 + d * 1.3
                let cx = 50 + cos(ang) * 50, cy = 46 + sin(ang) * 46 + ph * ph * 7
                let a: Double = pow(1 - ph, 1.5) * (0.75 + 0.25 * e) * edge(cx, cy)
                let col = c(1, 0.88 - 0.4 * ph, 0.35 - 0.2 * ph, a)
                for j in 0..<7 {
                    let ra = Double(j) * tau / 7 + Double(n % 7)
                    let r1 = 1 + ph * 7 * (1 + 0.4 * e), r2 = r1 + 3.2 * (1 - ph) + 0.8
                    stroke(line(cx + cos(ra) * r1, cy + sin(ra) * r1, cx + cos(ra) * r2, cy + sin(ra) * r2), col, 1.1)
                }
            }
        case "steam":
            // Kahve buharı: iki yanda yumuşak buhar bulutçukları kıvrılarak yükselir
            for i in 0..<10 {
                let d = Double(i)
                let ph = (t * 0.15 + d / 10).truncatingRemainder(dividingBy: 1)
                let off = Double((i / 2) * 6 % 18)
                let baseX = i % 2 == 0 ? 2 + off : 98 - off
                let x = baseX + sin(t * 1.2 + d + ph * 4) * 5, y = 106 - ph * 104
                let r = 2 + ph * 6 * (1 + 0.3 * e)
                let a: Double = sin(ph * .pi) * 0.3 * (1 + 0.6 * e) * edge(x, y)
                ctx.fill(circle(x, y, r), with: .color(c(0.95, 0.95, 1, a)))
            }
        case "clouds":
            // Bulutlar: robotun arkasından yavaşça geçer (altta hafif gölge)
            let rows = [2.0, 34, 70, 100]
            for k in 0..<4 {
                let d = Double(k)
                let x = (t * (5 + d * 1.3) + d * 41).truncatingRemainder(dividingBy: 150) - 25
                let y = rows[k]
                let s = (k % 2 == 1 ? 1.1 : 0.9) * (1 + 0.15 * e)
                var p = Path()
                p.addEllipse(in: CGRect(x: x - 9.5 * s, y: y - 4.5 * s, width: 9 * s, height: 9 * s))
                p.addEllipse(in: CGRect(x: x - 6 * s, y: y - 8.5 * s, width: 12 * s, height: 12 * s))
                p.addEllipse(in: CGRect(x: x + 1.5 * s, y: y - 4.5 * s, width: 9 * s, height: 9 * s))
                p.addRoundedRect(in: CGRect(x: x - 10 * s, y: y - 1 * s, width: 21 * s, height: 5 * s),
                                 cornerSize: CGSize(width: 2.5 * s, height: 2.5 * s))
                let a: Double = (0.72 + 0.2 * e) * edge(x, y)
                ctx.fill(p.applying(CGAffineTransform(translationX: 0, y: 1.2)), with: .color(c(0.62, 0.7, 0.85, 0.35 * a)))
                ctx.fill(p, with: .color(c(0.97, 0.98, 1, a)))
            }
        case "atoms":
            // Atom: kafanın çevresinde üç yörünge ve dönen elektronlar
            for k in 0..<3 {
                let d = Double(k)
                let rot = d * .pi / 3 + 0.2
                let rx = 60.0 + 2 * e, ry = 17.0
                let tr = CGAffineTransform(rotationAngle: rot).concatenating(CGAffineTransform(translationX: 50, y: 48))
                stroke(Path(ellipseIn: CGRect(x: -rx, y: -ry, width: rx * 2, height: ry * 2)).applying(tr), c(0.55, 0.85, 1, 0.2 * (1 + e)), 0.9)
                let th = t * (1.1 + d * 0.3) + d * 2.1
                let px = cos(th) * rx, py = sin(th) * ry
                let x = 50 + px * cos(rot) - py * sin(rot), y = 48 + px * sin(rot) + py * cos(rot)
                let ed = edge(x, y)
                ctx.fill(circle(x, y, 3.2 + 1.2 * e), with: .color(c(0.5, 0.85, 1, 0.28 * ed)))
                ctx.fill(circle(x, y, 1.5), with: .color(c(0.85, 0.97, 1, 0.95 * ed)))
            }
        case "sakura":
            // Sakura: pembe çiçek yaprakları dönerek, rüzgârla yana kayarak düşer
            let colors: [(Double, Double, Double)] = [(1, 0.75, 0.85), (1, 0.64, 0.78), (1, 0.86, 0.92)]
            for i in 0..<9 {
                let d = Double(i)
                let y = (t * (9 + Double(i % 3) * 3) + d * 41).truncatingRemainder(dividingBy: 124) - 12
                let x = Double(i * 43 % 112) - 10 + sin(t * 0.9 + d) * 6 + (y + 12) * 0.1
                let rot = (t * (0.8 + Double(i % 3) * 0.3) + d).truncatingRemainder(dividingBy: tau)
                let s = 1 + 0.4 * e
                var p = Path()
                p.move(to: CGPoint(x: 0, y: -2.8 * s))
                p.addQuadCurve(to: CGPoint(x: 2.2 * s, y: 0.8 * s), control: CGPoint(x: 2.6 * s, y: -2.2 * s))
                p.addQuadCurve(to: CGPoint(x: 0, y: 2.8 * s), control: CGPoint(x: 1.6 * s, y: 2.6 * s))
                p.addQuadCurve(to: CGPoint(x: -2.2 * s, y: 0.8 * s), control: CGPoint(x: -1.6 * s, y: 2.6 * s))
                p.addQuadCurve(to: CGPoint(x: 0, y: -2.8 * s), control: CGPoint(x: -2.6 * s, y: -2.2 * s))
                let k = colors[i % 3]
                ctx.fill(p.applying(CGAffineTransform(rotationAngle: rot).concatenating(CGAffineTransform(translationX: x, y: y))),
                         with: .color(c(k.0, k.1, k.2, 0.9 * edge(x, y))))
            }
        default:
            break
        }
    }
}
