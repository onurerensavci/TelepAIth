import AppKit
import SwiftUI

// RobotView.swift'ten ayrıldı: kabuk, vizör, gardırop çizimi ve kar (Windows'ta RobotView.Outfit.cs).

// MARK: - Kış kostümü

/// Kulak cıvataları, kabuk (parlama, üst kenar ışığı, alt gölge) ve çerçeveli vizör. (Windows'ta RobotView.DrawShell)
struct RobotShell: View {
    var body: some View {
        Canvas { ctx, _ in
            func c(_ r: Double, _ g: Double, _ b: Double, _ a: Double = 1) -> Color { Color(red: r, green: g, blue: b).opacity(a) }
            for (x, hx) in [(6.0, 4.6), (94.0, 92.6)] {
                ctx.fill(Path(ellipseIn: CGRect(x: x - 6.2, y: 43.8, width: 12.4, height: 12.4)),
                         with: .radialGradient(Gradient(colors: [c(0.945, 0.929, 0.973), c(0.584, 0.549, 0.706)]),
                                               center: CGPoint(x: x - 2, y: 47), startRadius: 0, endRadius: 8))
                ctx.fill(Path(ellipseIn: CGRect(x: hx - 1.5, y: 46.5, width: 3, height: 3)), with: .color(.white.opacity(0.8)))
            }
            let shell = Path(roundedRect: CGRect(x: 7, y: 15, width: 86, height: 70), cornerRadius: 24)
            ctx.fill(shell, with: .linearGradient(Gradient(stops: [
                .init(color: c(0.992, 0.984, 0.969), location: 0), .init(color: c(0.925, 0.906, 0.949), location: 0.55),
                .init(color: c(0.812, 0.78, 0.886), location: 1)]), startPoint: CGPoint(x: 0, y: 15), endPoint: CGPoint(x: 0, y: 85)))
            ctx.fill(shell, with: .radialGradient(Gradient(colors: [.white.opacity(0.9), .white.opacity(0)]),
                                                  center: CGPoint(x: 34, y: 24), startRadius: 0, endRadius: 34))
            ctx.stroke(SVGPath.parse("M 17,24 C 22,18 30,16.5 40,16.5 L 60,16.5"), with: .color(.white.opacity(0.95)),
                       style: StrokeStyle(lineWidth: 1.6, lineCap: .round))
            ctx.stroke(SVGPath.parse("M 12,68 C 14,78 22,83.5 31,83.5 L 69,83.5 C 78,83.5 86,78 88,68"),
                       with: .color(c(0.557, 0.518, 0.698, 0.35)), lineWidth: 2)
            ctx.stroke(Path(roundedRect: CGRect(x: 7.5, y: 15.5, width: 85, height: 69), cornerRadius: 23.5),
                       with: .color(c(0.655, 0.624, 0.769, 0.5)), lineWidth: 1)
            ctx.fill(Path(roundedRect: CGRect(x: 14, y: 29, width: 72, height: 46), cornerRadius: 19),
                     with: .linearGradient(Gradient(colors: [c(0.725, 0.694, 0.816), .white]),
                                           startPoint: CGPoint(x: 0, y: 29), endPoint: CGPoint(x: 0, y: 75)))
            ctx.fill(Path(roundedRect: CGRect(x: 15, y: 30, width: 70, height: 44), cornerRadius: 18),
                     with: .linearGradient(Gradient(stops: [
                        .init(color: c(0.043, 0.035, 0.086), location: 0), .init(color: c(0.114, 0.098, 0.196), location: 0.25),
                        .init(color: c(0.071, 0.059, 0.133), location: 1)]), startPoint: CGPoint(x: 0, y: 30), endPoint: CGPoint(x: 0, y: 74)))
        }
        .frame(width: 100, height: 100)
        .allowsHitTesting(false)
    }
}

/// Vizör camı: gözlerin üstünde hafif çapraz yansıma ve üst parlama. (Windows'ta RobotView.DrawGlass)
struct VisorGlass: View {
    var body: some View {
        Canvas { ctx, _ in
            ctx.fill(SVGPath.parse("M 22,33 L 44,33 L 30,71 L 20,71 C 17,66 16,60 16,52 L 16,46 C 16,39 18,35 22,33 Z"),
                     with: .color(.white.opacity(0.06)))
            ctx.stroke(SVGPath.parse("M 25,33.5 C 38,31.5 62,31.5 75,33.5"), with: .color(.white.opacity(0.22)),
                       style: StrokeStyle(lineWidth: 1.6, lineCap: .round))
        }
        .frame(width: 100, height: 100)
        .allowsHitTesting(false)
    }
}

/// Gardırop parçasının çizime hazır hâli. Yollar ve boyalar bir kez hazırlanır: eskiden her karede (saniyede 30 kez) her şeklin
/// yolu metinden yeniden okunuyor, her boya yeniden kuruluyordu; çizimin en pahalı kısmı buydu.
enum OutfitRender {
    struct Shape {
        let path: Path
        let fill: GraphicsContext.Shading?
        let stroke: GraphicsContext.Shading?
        let width: Double
        let anim: OutfitAnim?
    }

    private static var cache: [String: [Shape]] = [:]
    private static var moving: [String: Bool] = [:]

    /// Parçalardan herhangi biri hareketli mi (ponpon, buhar, alev…). Değilse çizim her karede yenilenmez.
    static func animated(_ items: [OutfitItem]) -> Bool {
        items.contains { item in
            if let hit = moving[item.id] { return hit }
            let value = item.shapes.contains { $0.anim != nil }
            moving[item.id] = value
            return value
        }
    }

    static func shapes(_ item: OutfitItem, theme rgb: (r: Double, g: Double, b: Double)) -> [Shape] {
        let key = "\(item.id)|\(Int(rgb.r * 255)),\(Int(rgb.g * 255)),\(Int(rgb.b * 255))"
        if let hit = cache[key] { return hit }
        if cache.count > 1500 { cache.removeAll() }
        func color(_ token: String) -> Color {
            let c = Outfits.color(token, theme: rgb)
            return Color(red: c.r, green: c.g, blue: c.b).opacity(c.a)
        }
        func shading(_ p: OutfitPaint) -> GraphicsContext.Shading {
            if let solid = p.color { return .color(color(solid)) }
            let gradient = Gradient(stops: p.stops.map { Gradient.Stop(color: color($0.color), location: $0.offset) })
            if let l = p.linear, l.count == 4 {
                return .linearGradient(gradient, startPoint: CGPoint(x: l[0], y: l[1]), endPoint: CGPoint(x: l[2], y: l[3]))
            }
            if let r = p.radial, r.count == 3 {
                return .radialGradient(gradient, center: CGPoint(x: r[0], y: r[1]), startRadius: 0, endRadius: r[2])
            }
            return .color(.clear)
        }
        var list: [Shape] = []
        for s in item.shapes {
            let path: Path
            if let d = s.path {
                path = SVGPath.parse(d)
            } else if let e = s.ellipse, e.count == 4 {
                path = Path(ellipseIn: CGRect(x: e[0] - e[2], y: e[1] - e[3], width: e[2] * 2, height: e[3] * 2))
            } else if let r = s.rect, r.count == 5 {
                path = Path(roundedRect: CGRect(x: r[0], y: r[1], width: r[2], height: r[3]), cornerRadius: r[4])
            } else {
                continue
            }
            list.append(Shape(path: path, fill: s.fill.map(shading), stroke: s.stroke.map(shading), width: s.width, anim: s.anim))
        }
        cache[key] = list
        return list
    }
}

/// Gardırop parçalarını çizer (100×100 kafa alanı; parçalar dışarı taşabilir: tuval 140×140, 20 nokta kaydırılmış).
/// Windows'ta RobotView.DrawOutfit ile aynı veri (assets/outfits.json).
struct OutfitView: View {
    let items: [OutfitItem]
    let theme: NSColor
    /// Hareketlerin saati (ponpon sallanır, buhar yükselir…)
    var time: Double = 0.3

    var body: some View {
        // Hareketli parça yoksa saat sabit kalır: çizim değişmediği için SwiftUI her karede yeniden çizmez
        OutfitCanvas(items: items, theme: theme, time: OutfitRender.animated(items) ? time : 0.3)
            .equatable()
            .frame(width: 140, height: 140)
            .position(x: 50, y: 50)
            .allowsHitTesting(false)
    }
}

struct OutfitCanvas: View, Equatable {
    let items: [OutfitItem]
    let theme: NSColor
    let time: Double

    static func == (a: OutfitCanvas, b: OutfitCanvas) -> Bool {
        a.time == b.time && a.theme == b.theme && a.items.count == b.items.count && zip(a.items, b.items).allSatisfy { $0.id == $1.id }
    }

    var body: some View {
        Canvas { ctx, _ in
            ctx.translateBy(x: 20, y: 20)
            let t = theme.usingColorSpace(.sRGB) ?? .systemPurple
            let rgb = (r: Double(t.redComponent), g: Double(t.greenComponent), b: Double(t.blueComponent))
            for item in items {
                // Baş parçalarında alındaki ışığın yeri boş kalır: delik ışığın yeşil yuvarlağıyla birebir aynı (r 2,5; robotun beyazı görünmez) (Outfits.ledHole)
                var itemCtx = ctx
                if item.slot == "head" {
                    let h = Outfits.ledHole
                    itemCtx.clip(to: Path(ellipseIn: CGRect(x: h.x - h.r, y: h.y - h.r, width: h.r * 2, height: h.r * 2)),
                                 options: .inverse)
                }
                for s in OutfitRender.shapes(item, theme: rgb) {
                    var c = itemCtx
                    if let anim = s.anim {
                        // Hareket: pivot etrafında dönme/ölçek, kayma, saydamlık
                        let m = anim.at(time)
                        if m.opacity <= 0.01 { continue }
                        let px = anim.pivot?.first ?? 50, py = anim.pivot?.last ?? 50
                        c.translateBy(x: m.dx, y: m.dy)
                        c.translateBy(x: px, y: py)
                        c.rotate(by: .degrees(m.rotate))
                        c.scaleBy(x: m.scale, y: m.scale)
                        c.translateBy(x: -px, y: -py)
                        c.opacity = m.opacity
                    }
                    if let fill = s.fill { c.fill(s.path, with: fill, style: FillStyle(eoFill: true)) }
                    if let stroke = s.stroke {
                        c.stroke(s.path, with: stroke, style: StrokeStyle(lineWidth: s.width, lineCap: .round, lineJoin: .round))
                    }
                }
            }
        }
    }
}

/// Kafanın çevresinde yağan kar (alan 130 × 140; kafa alanına göre -15, -25'ten başlar)
struct SnowView: View {
    let time: TimeInterval

    var body: some View {
        Canvas { ctx, _ in
            for i in 0..<12 {
                let speed = Double(9 + i % 4 * 3)
                // Pencere kenarında kesilmesin: -12…112 içinde, kenara yaklaşınca söner
                let y = (time * speed + Double(i * 37)).truncatingRemainder(dividingBy: 124) - 12
                let x = Double(i * 53 % 112) - 6 + sin(time * 0.9 + Double(i)) * 4
                let r = 0.9 + Double(i % 3) * 0.4
                let o = 0.75 * Swift.max(0, Swift.min(1, (112 - y) / 24, (y + 12) / 10))
                ctx.fill(Path(ellipseIn: CGRect(x: x + 15 - r, y: y + 25 - r, width: r * 2, height: r * 2)),
                         with: .color(Color.white.opacity(o)))
            }
        }
        .allowsHitTesting(false)
    }
}
