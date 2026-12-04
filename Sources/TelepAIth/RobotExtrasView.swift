import AppKit
import SwiftUI

// RobotView.swift'ten ayrıldı: kota halkası, minik kafalar, imlece bakış ve diğer sohbetlerin ışıkları.

// MARK: - Kota halkası

struct QuotaRing: View {
    let left: Int
    let color: Color

    var body: some View {
        let fraction = CGFloat(Swift.max(0, Swift.min(100, left))) / 100
        let tint = left <= 20 ? Color(red: 0.97, green: 0.35, blue: 0.35) : color
        ZStack {
            Circle().stroke(Color.white.opacity(0.18), lineWidth: 2.5)
            Circle()
                .trim(from: 0, to: fraction)
                .stroke(tint, style: StrokeStyle(lineWidth: 2.5, lineCap: .round))
                .rotationEffect(.degrees(-90))
        }
    }
}

// MARK: - Minik kafalar (aynı anda çalışan diğer oturumlar)

struct MiniHeadsView: View {
    let minis: [RobotModel.MiniSession]
    var lively = true

    var body: some View {
        TimelineView(.animation(minimumInterval: lively ? 1.0 / 15.0 : 1.0 / 8.0, paused: false)) { context in
            let time = context.date.timeIntervalSinceReferenceDate
            HStack(spacing: 4) {
                ForEach(Array(minis.prefix(4).enumerated()), id: \.element.id) { index, mini in
                    MiniHead(mini: mini, time: time + Double(index) * 0.7)
                        .background(GeometryReader { g in
                            Color.clear.preference(key: MiniFramesKey.self,
                                                   value: [mini.source: g.frame(in: .named("avatar")).insetBy(dx: -3, dy: -3)])
                        })
                        .help(mini.label)
                }
                if minis.count > 4 {
                    Text("+\(minis.count - 4)")
                        .font(.system(size: 9, weight: .bold))
                        .foregroundColor(Color(red: 0.55, green: 0.52, blue: 0.66))
                }
            }
        }
    }
}

struct MiniHead: View {
    let mini: RobotModel.MiniSession
    let time: TimeInterval

    var body: some View {
        let color = Color(nsColor: Themes.shared.theme(for: mini.source).color.mix(.white, 0.18))
        let waiting = mini.state == .waiting
        let bob = CGFloat(sin(time * (waiting ? 5 : 3))) * (waiting ? 2 : 1.2)
        ZStack {
            RoundedRectangle(cornerRadius: 6)
                .fill(LinearGradient(colors: [Color(red: 0.98, green: 0.97, blue: 0.95),
                                              Color(red: 0.86, green: 0.84, blue: 0.92)],
                                     startPoint: .top, endPoint: .bottom))
                .frame(width: 22, height: 18)
            RoundedRectangle(cornerRadius: 4)
                .fill(Color(red: 0.09, green: 0.08, blue: 0.16))
                .frame(width: 17, height: 10)
                .offset(y: 1)
            HStack(spacing: 4) {
                Capsule().fill(color).frame(width: 3, height: waiting ? 6 : 5)
                Capsule().fill(color).frame(width: 3, height: waiting ? 6 : 5)
            }
            .offset(y: 1)
            if waiting {
                Circle().fill(Color(red: 1.0, green: 0.6, blue: 0.2))
                    .frame(width: 6, height: 6)
                    .offset(x: 10, y: -8)
            }
        }
        .offset(y: -bob)
        .shadow(color: Color.black.opacity(0.12), radius: 1.5, x: 0, y: 1)
    }
}

// MARK: - İmlece bakış

/// Gözlerin bakışı: u/v imlece doğru kayma (nil: ekranın ortasına bak), hover: imleç kafanın üstünde (0…1)
struct Gaze {
    var u: Double? = nil
    var v: Double = 0
    var hover: Double = 0
}

/// İmlecin kafaya göre yeri: boştayken gözler imleci izler, üstüne gelince gözlerini kısıp gülümser.
/// Kareler arasında yumuşak geçiş için durum tutar (RobotAvatar'da bir tane).
final class PointerTracker {
    weak var avatar: RobotAvatar?
    private var hover = 0.0
    private var last = 0.0

    func sample(time: Double, active: Bool) -> Gaze {
        let dt = Swift.min(0.1, Swift.max(0, time - last))
        last = time
        var gaze = Gaze()
        var target = 0.0
        if active, let avatar = avatar {
            let mouse = NSEvent.mouseLocation
            let s = Double(avatar.scale)
            let dx = Double(mouse.x - avatar.head.x), dy = Double(mouse.y - avatar.head.y)
            let dist = (dx * dx + dy * dy).squareRoot()
            func clamp(_ x: Double) -> Double { Swift.min(1, Swift.max(-1, x)) }
            if dist < 900 * s {
                gaze.u = clamp(dx / (220 * s)) * 1.6
                gaze.v = -clamp(dy / (220 * s)) * 0.9   // ekran koordinatında y yukarı doğru artar
            }
            if dist < Double(Layout.baseHeadSize.width) * s * 0.45 { target = 1 }
        }
        hover += (target - hover) * Swift.min(1, dt * 8)
        gaze.hover = hover
        return gaze
    }
}

// MARK: - Diğer sohbetlerin ışıkları

/// Kafalarda görünmeyen her sohbet için ekranın altında bir nokta (en fazla 4; Windows'takinin aynısı).
/// 4'ten fazla sohbet varsa 4. noktanın üstünde "+" olur. Seni bekleyen hızlı yanıp söner; yeni sohbet gelince kısa bir zıplamayla belirir.
struct ExtraLightsView: View {
    let extras: [RobotState]
    let time: TimeInterval
    var popAge: Double = 99
    /// AI'ın rengi (Claude turuncu, GPT mavi)
    var color: Color = .orange

    var body: some View {
        Canvas { ctx, _ in
            let (n, plus) = RobotModel.extrasDots(extras.count)
            guard n > 0 else { return }
            let gap = 9.0, cy = 80.0
            let bump = popAge >= 0 && popAge < 0.45 ? sin(popAge / 0.45 * .pi) : 0
            var c = ctx
            c.translateBy(x: 50, y: cy)
            c.scaleBy(x: 1 + 0.3 * bump, y: 1 + 0.3 * bump)
            c.translateBy(x: -50, y: -cy)
            for i in 0..<n {
                // Son noktada "+": 4'ten fazla sohbet var; kalanlardan biri seni bekliyorsa o yanıp söner
                let isPlus = plus && i == n - 1
                let isWaiting = isPlus ? extras.dropFirst(i).contains(.waiting) : extras[i] == .waiting
                let pulse = isWaiting ? 0.3 + 0.7 * (0.5 + 0.5 * sin(time * 9))
                    : 0.65 + 0.35 * (0.5 + 0.5 * sin(time * 3.2 + Double(i) * 1.3))
                let cx = 50 + (Double(i) - Double(n - 1) / 2) * gap
                if isPlus {
                    c.fill(Path(ellipseIn: CGRect(x: cx - 3.4, y: cy - 3.4, width: 6.8, height: 6.8)),
                           with: .color(color.opacity(Swift.max(pulse, 0.85))))
                    var p = Path()
                    p.move(to: CGPoint(x: cx - 1.7, y: cy)); p.addLine(to: CGPoint(x: cx + 1.7, y: cy))
                    p.move(to: CGPoint(x: cx, y: cy - 1.7)); p.addLine(to: CGPoint(x: cx, y: cy + 1.7))
                    c.stroke(p, with: .color(.white.opacity(0.95)), style: StrokeStyle(lineWidth: 1, lineCap: .round))
                    continue
                }
                c.fill(Path(ellipseIn: CGRect(x: cx - 3.0, y: cy - 3.0, width: 6.0, height: 6.0)),
                       with: .color(color.opacity(pulse)))
                c.fill(Path(ellipseIn: CGRect(x: cx - 1.7, y: cy - 1.7, width: 1.8, height: 1.8)),
                       with: .color(Color.white.opacity(0.55 * pulse)))
            }
        }
        .frame(width: 100, height: 100)
        .allowsHitTesting(false)
    }
}
