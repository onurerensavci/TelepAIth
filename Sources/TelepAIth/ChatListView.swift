import AppKit
import SwiftUI

// RobotView.swift'ten ayrıldı: kafaya tıklayınca açılan sohbet listesi (Windows'ta RobotView.ChatList.cs).

// MARK: - Sohbet listesi (kafaya tıklayınca)

/// Sohbetler: her satırda AI rengi, sohbetin adı ve "çalışıyor · 3 dk" gibi durum. Satıra tıklayınca o sohbete gidilir.
/// (Windows'taki DrawChatList'in aynısı; pencereye sığsın diye en fazla 4 satır.)
struct ChatListBubble: View {
    let rows: [RobotModel.ChatRow]
    let color: Color
    let tailOnTop: Bool
    let tailLeading: Bool
    /// Kullanım sınırları: listenin başında "Oturum %42 · 16:40'ta dolar"
    var usage: [UsageWindow] = []
    /// Farenin üstünde olduğu satır (koyulaşsın)
    var hoverIndex: () -> Int? = { nil }
    /// En üstte görünen satır (fare tekerleğiyle kaydırılır)
    var scroll = 0
    /// Sürüklenen satır ("kaynak/oturum") ve ne kadar kaydığı: biten sohbet yana sürüklenip bırakılınca listeden çıkar
    var drag: () -> RobotAvatar.RowDrag? = { nil }
    /// İmleç yakındayken ya da bir şey olurken sık (20 kare), yoksa seyrek (10 kare) çizilir
    var lively = true

    /// Aynı anda görünen satır sayısı; fazlası balonun içinde kaydırılır
    static let maxRows = 6
    private var fill: Color { Color(nsColor: .windowBackgroundColor).opacity(0.97) }

    var body: some View {
        VStack(alignment: tailLeading ? .leading : .trailing, spacing: 0) {
            if tailOnTop { tail.rotationEffect(.degrees(180)) }
            card
            if !tailOnTop { tail }
        }
        .shadow(color: Color.black.opacity(0.18), radius: 4, x: 0, y: 2)
    }

    private var tail: some View {
        BubbleTail()
            .fill(fill)
            .frame(width: 14, height: 8)
            .padding(tailLeading ? .leading : .trailing, 43)
    }

    private var card: some View {
        // Fare üstündeki satırı izlemek ve çalışan sohbetin dönen simgesi için kendi saati
        TimelineView(.animation(minimumInterval: lively ? 1.0 / 20.0 : 1.0 / 10.0, paused: false)) { context in
            cardContent(hover: hoverIndex(), drag: drag(), time: context.date.timeIntervalSinceReferenceDate)
        }
    }

    private func cardContent(hover: Int?, drag: RobotAvatar.RowDrag?, time: TimeInterval) -> some View {
        // 6 satır görünür; fazlası kaydırılır (üstte/altta "▲ 2 sohbet daha" gibi işaret)
        let start = Swift.min(Swift.max(0, scroll), Swift.max(0, rows.count - ChatListBubble.maxRows))
        let shown = Array(rows.dropFirst(start).prefix(ChatListBubble.maxRows))
        let above = start
        let below = Swift.max(0, rows.count - start - shown.count)
        return VStack(alignment: .leading, spacing: 0) {
            // Başlık: "Sohbetler" ve özet ("1 bekliyor · 1 yeni · 2 çalışıyor")
            HStack(spacing: 4) {
                Text(loc("Sohbetler", "Chats"))
                    .font(.system(size: 10.5, weight: .bold))
                    .foregroundColor(.primary)
                Spacer(minLength: 6)
                Text(rows.isEmpty ? "" : RobotModel.chatSummary(rows))
                    .font(.system(size: 9.5))
                    .foregroundColor(.secondary)
                    .lineLimit(1)
            }
            .padding(.horizontal, 6)
            .padding(.bottom, 4)
            ForEach(usage, id: \.kind) { w in
                HStack(spacing: 6) {
                    Text(UsageLimits.line(w, now: Date()))
                        .font(.system(size: 9.5))
                        .foregroundColor(.secondary)
                        .lineLimit(1)
                    Spacer(minLength: 6)
                    ZStack(alignment: .leading) {
                        Capsule().fill(Color.secondary.opacity(0.25))
                        Capsule().fill(UsageRing.tint(w.percent, normal: color)).frame(width: 34 * CGFloat(w.percent) / 100)
                    }
                    .frame(width: 34, height: 4)
                }
                .padding(.horizontal, 6)
                .frame(height: 14)
            }
            if rows.isEmpty {
                // Hiç sohbet yok: boş liste yerine ne olacağını söyle
                VStack(alignment: .leading, spacing: 2) {
                    Text(loc("Şu an sohbet yok", "No chats right now"))
                        .font(.system(size: 10.5, weight: .medium)).foregroundColor(.primary)
                    Text(loc("Bir sohbet çalışınca, seni bekleyince ya da bitince burada görünür.",
                             "Chats show up here when they work, need you or finish."))
                        .font(.system(size: 9.5)).foregroundColor(.secondary)
                        .fixedSize(horizontal: false, vertical: true)
                }
                .padding(.horizontal, 6)
                .padding(.vertical, 4)
            }
            if above > 0 { moreLine("▲", above) }
            ForEach(Array(shown.enumerated()), id: \.element.sessionID) { offset, row in
                let index = start + offset   // listedeki gerçek sırası (tıklama ve fare üstü için)
                let aiColor = Color(nsColor: Themes.shared.theme(for: row.source).color)
                let tone = ChatListBubble.toneColor(row.tone, ai: aiColor)
                let hovered = hover == index
                let working = row.tone == "working"
                HStack(spacing: 5) {
                    // Hangi AI: solda ince şerit (Claude turuncu, GPT mavi)
                    Capsule().fill(aiColor).frame(width: 3, height: 12)
                    ChatStateIcon(state: row.state, color: aiColor, time: time)
                        .frame(width: 12, height: 12)
                    Text(row.title)
                        .font(.system(size: 10.5, weight: row.unread ? .bold : .medium))
                        .foregroundColor(row.tone == "seen" ? .secondary : .primary)
                        .lineLimit(1)
                        .truncationMode(.tail)
                    Spacer(minLength: 6)
                    // Durum ve süre, durumun renginde: "bekliyor · 2 dk", "6 sn", "5 dk önce"
                    Text(row.label)
                        .font(.system(size: 9.5, weight: row.tone == "seen" ? .regular : .semibold))
                        .foregroundColor(row.tone == "seen" ? .secondary : tone)
                        .lineLimit(1)
                        .fixedSize()
                    // Bildirim gelmiş ama bakılmamış: mavi nokta (sohbete gidince söner)
                    if row.unread {
                        Circle().fill(ChatListBubble.unreadColor).frame(width: 6, height: 6)
                    }
                }
                .padding(.horizontal, 5)
                .frame(height: 20)
                // Renk kodu: turuncu seni bekliyor, AI rengi çalışıyor (üstünden ışık geçer), yeşil yeni bitti, kırmızı hata, gri bakılmış
                .background(
                    ZStack {
                        RoundedRectangle(cornerRadius: 6)
                            .fill(tone.opacity((row.tone == "seen" ? 0.07 : 0.15) + (hovered ? 0.14 : 0)))
                        if working {
                            GeometryReader { g in
                                let phase = (time * 0.55).truncatingRemainder(dividingBy: 1)
                                LinearGradient(colors: [tone.opacity(0), tone.opacity(0.4), tone.opacity(0)], startPoint: .leading, endPoint: .trailing)
                                    .frame(width: g.size.width * 0.45)
                                    .offset(x: (phase * 1.45 - 0.45) * g.size.width)
                            }
                            .clipShape(RoundedRectangle(cornerRadius: 6))
                        }
                        if row.tone == "waiting" {
                            RoundedRectangle(cornerRadius: 6)
                                .stroke(tone.opacity(0.35 + 0.35 * (0.5 + 0.5 * sin(time * 4))), lineWidth: 1)
                        }
                    }
                    .padding(.vertical, 1)
                )
                .contentShape(Rectangle())
                .background(GeometryReader { g in
                    Color.clear.preference(key: ChatRowFramesKey.self, value: [index: g.frame(in: .named("avatar"))])
                })
                // Sürüklenirken satır fareyle kayar ve solar; yeterince çekilince bırakılırsa listeden çıkar
                .offset(x: drag?.key == row.source + "/" + row.sessionID ? drag?.dx ?? 0 : 0)
                .opacity(drag?.key == row.source + "/" + row.sessionID
                         ? Swift.max(0.2, 1 - Double(abs(drag?.dx ?? 0)) / Double(RobotAvatar.RowDrag.dismissDistance * 1.6)) : 1)
            }
            if below > 0 { moreLine("▼", below) }
        }
        .padding(.horizontal, 6)
        .padding(.vertical, 7)
        .frame(width: 248, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 12).fill(fill))
        .overlay(RoundedRectangle(cornerRadius: 12).stroke(color.opacity(0.35), lineWidth: 1))
    }

    static let unreadColor = Color(red: 0.04, green: 0.52, blue: 1.0)

    /// "▼ 3 sohbet daha · kaydır"
    private func moreLine(_ arrow: String, _ count: Int) -> some View {
        Text("\(arrow) " + loc("\(count) sohbet daha · kaydır", "\(count) more · scroll"))
            .font(.system(size: 9.5))
            .foregroundColor(.secondary)
            .padding(.leading, 6)
            .frame(height: 13)
    }

    /// Satırın renk kodu (Windows'ta ToneColor, aynı renkler)
    static func toneColor(_ tone: String, ai: Color) -> Color {
        switch tone {
        case "waiting": return Color(red: 0.96, green: 0.55, blue: 0.1)
        case "working": return ai
        case "error": return Color(red: 0.9, green: 0.3, blue: 0.3)
        case "fresh": return Color(red: 0.2, green: 0.72, blue: 0.4)
        default: return Color.gray
        }
    }
}

/// Sohbetin durumu tek bakışta: dönen halka (çalışıyor, AI renginde), turuncu ! (seni bekliyor),
/// yeşil ✓ (bitti), kırmızı ✕ (hata). Windows'ta DrawChatStateIcon.
struct ChatStateIcon: View {
    let state: RobotState
    let color: Color
    let time: TimeInterval

    var body: some View {
        ZStack {
            if state == .waiting {
                Circle().fill(Color(red: 0.96, green: 0.55, blue: 0.1))
                Text("!").font(.system(size: 9, weight: .heavy)).foregroundColor(.white)
            } else if state.isWorking {
                Circle().stroke(color.opacity(0.25), lineWidth: 2)
                Circle()
                    .trim(from: 0, to: 0.3)
                    .stroke(color, style: StrokeStyle(lineWidth: 2, lineCap: .round))
                    .rotationEffect(.degrees((time * 360).truncatingRemainder(dividingBy: 360)))
            } else if state == .error {
                Circle().fill(Color(red: 0.9, green: 0.3, blue: 0.3))
                Image(systemName: "xmark").font(.system(size: 6.5, weight: .heavy)).foregroundColor(.white)
            } else {
                Circle().fill(Color(red: 0.2, green: 0.72, blue: 0.4))
                Image(systemName: "checkmark").font(.system(size: 6.5, weight: .heavy)).foregroundColor(.white)
            }
        }
        .padding(1)
    }
}
