import Foundation

/// Odak turu (pomodoro): 25 dakika çalış, 5 dakika mola. Robot başında ve sonunda söyler. (Windows'ta FocusTimer)
final class FocusTimer {
    static let workSeconds: TimeInterval = 25 * 60
    static let breakSeconds: TimeInterval = 5 * 60
    enum Phase { case off, work, rest }
    enum Change { case none, workDone, breakDone }

    private(set) var phase: Phase = .off
    private(set) var endsAt = Date.distantPast

    func start(now: Date = Date()) { phase = .work; endsAt = now.addingTimeInterval(FocusTimer.workSeconds) }
    func stop() { phase = .off }
    func remaining(now: Date = Date()) -> TimeInterval { phase == .off ? 0 : max(0, endsAt.timeIntervalSince(now)) }
    func minutesLeft(now: Date = Date()) -> Int { Int((remaining(now: now) / 60).rounded(.up)) }

    /// Süre dolduysa sonraki adıma geçer: çalışma bitince mola başlar, mola bitince tur kapanır.
    func tick(now: Date = Date()) -> Change {
        guard phase != .off, now >= endsAt else { return .none }
        if phase == .work {
            phase = .rest
            endsAt = now.addingTimeInterval(FocusTimer.breakSeconds)
            return .workDone
        }
        phase = .off
        return .breakDone
    }

    /// Menüdeki satır: "🍅 Odak turu (25 dk)" ya da "🍅 Odak turu: 18 dk kaldı · durdur"
    func menuTitle(now: Date = Date()) -> String {
        switch phase {
        case .work: return "🍅 " + loc("Odak turu: \(minutesLeft(now: now)) dk kaldı · durdur", "Focus round: \(minutesLeft(now: now)) min left · stop")
        case .rest: return "☕ " + loc("Mola: \(minutesLeft(now: now)) dk kaldı · durdur", "Break: \(minutesLeft(now: now)) min left · stop")
        case .off: return "🍅 " + loc("Odak turu (25 dk)", "Focus round (25 min)")
        }
    }
}

/// Pazartesi sabahı geçen haftanın özeti (Windows'ta WeeklyRecap)
enum WeeklyRecap {
    /// Pazartesi, saat 9'dan sonra ve bu hafta henüz söylenmediyse
    static func due(_ now: Date, lastShown: String?) -> Bool {
        let c = Calendar.current
        return c.component(.weekday, from: now) == 2 && c.component(.hour, from: now) >= 9 && lastShown != DailyStats.dayKey(now)
    }

    private static let daysTr = ["pazar", "pazartesi", "salı", "çarşamba", "perşembe", "cuma", "cumartesi"]
    private static let daysEn = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]

    /// "Geçen hafta AI'ların 14 sa çalıştı, 63 iş bitti.\nEn çok: TelepAIth (%42) · En yoğun gün: perşembe"
    static func text(_ e: Effort) -> String? {
        guard e.totalSeconds >= 60 else { return nil }
        let dur = shortDuration(e.totalSeconds)
        let text = loc("Geçen hafta AI'ların \(dur) çalıştı, \(e.totalTurns) iş bitti.",
                       "Last week your AIs worked \(dur) and finished \(e.totalTurns) tasks.")
        var parts: [String] = []
        if let top = e.projects.first {
            let pct = Int((top.share * 100).rounded())
            parts.append(loc("En çok: \(top.name) (%\(pct))", "Top project: \(top.name) (\(pct)%)"))
        }
        let f = DateFormatter()
        f.locale = Locale(identifier: "en_US_POSIX")
        f.dateFormat = "yyyy-MM-dd"
        if let busiest = e.days.max(by: { $0.secondsBySource.values.reduce(0, +) < $1.secondsBySource.values.reduce(0, +) }),
           busiest.secondsBySource.values.reduce(0, +) > 0, let date = f.date(from: busiest.day) {
            let i = Calendar.current.component(.weekday, from: date) - 1
            parts.append(loc("En yoğun gün: \(daysTr[i])", "Busiest day: \(daysEn[i])"))
        }
        return parts.isEmpty ? text : text + "\n" + parts.joined(separator: " · ")
    }
}

/// Robotun sağ tık menüsü: hangi satırlar ana menüde ve hangi sırayla; işaretsizler "Diğer"in içinde.
/// Ayarlar → Sağ tık menüsü'nden ve kurulum sihirbazında düzenlenir. Güncelle (varsa) en üstte, Ayarlar her zaman menüde. (Windows'ta RobotMenu)
enum RobotMenu {
    struct Item {
        let id: String
        let emoji: String
        let tr: String
        let en: String
        let group: Int
        let defaultMain: Bool
        var title: String { loc(tr, en) }
    }

    static let all: [Item] = [
        Item(id: "lock", emoji: "🔒", tr: "Kilitle", en: "Lock", group: 0, defaultMain: true),
        Item(id: "mute", emoji: "🔇", tr: "Sessize al", en: "Mute", group: 0, defaultMain: true),
        Item(id: "focus", emoji: "🌙", tr: "Odak modu (1 saat)", en: "Focus mode (1 hour)", group: 0, defaultMain: true),
        Item(id: "ontop", emoji: "📌", tr: "Her zaman üstte", en: "Always on top", group: 0, defaultMain: true),
        Item(id: "room", emoji: "🏠", tr: "Robotun odası", en: "Robot's room", group: 1, defaultMain: true),
        Item(id: "summary", emoji: "📊", tr: "Bugünün özeti", en: "Today's summary", group: 1, defaultMain: true),
        Item(id: "newchat", emoji: "✨", tr: "Yeni sohbet", en: "New chat", group: 2, defaultMain: true),
        Item(id: "screenshot", emoji: "📸", tr: "Ekran görüntüsünü sohbete gönder", en: "Send a screenshot to the chat", group: 2, defaultMain: true),
        Item(id: "pomodoro", emoji: "🍅", tr: "Odak turu (25 dk)", en: "Focus round (25 min)", group: 2, defaultMain: true),
        Item(id: "checkupdates", emoji: "🔄", tr: "Güncellemeleri denetle", en: "Check for updates", group: 3, defaultMain: true),
        Item(id: "history", emoji: "🕘", tr: "Son olaylar", en: "Recent events", group: 4, defaultMain: false),
        Item(id: "diagnostics", emoji: "🩺", tr: "Teşhis", en: "Diagnostics", group: 4, defaultMain: false),
        Item(id: "bug", emoji: "🐞", tr: "Hata bildir", en: "Report a problem", group: 4, defaultMain: false),
        Item(id: "hide", emoji: "🙈", tr: "Robotu gizle", en: "Hide robot", group: 5, defaultMain: false),
    ]

    private static let extras: Set<String> = ["newchat", "screenshot", "pomodoro"]

    static func find(_ id: String) -> Item? { all.first { $0.id == id } }

    /// Kayıttan menü düzeni: ana menüdekiler (sırasıyla) ve Diğer'dekiler (katalog sırasıyla).
    /// Kayıtta bilinmeyen yeni satırlar varsayılan yerine gider. extrasOff: eski "Sağ tık menüsünde yeni sohbet…" anahtarı kapalıydı.
    static func parse(_ raw: String?, extrasOff: Bool = false) -> (main: [String], more: [String]) {
        var main: [String] = []
        var known = Set<String>()
        if let raw = raw, !raw.trimmingCharacters(in: .whitespaces).isEmpty {
            let parts = raw.split(separator: "|", omittingEmptySubsequences: false).map(String.init)
            for id in parts[0].split(separator: ",").map(String.init) where find(id) != nil && !main.contains(id) { main.append(id) }
            if parts.count > 1 { known.formUnion(parts[1].split(separator: ",").map(String.init)) }
            known.formUnion(main)
        }
        for i in all where !known.contains(i.id) && !main.contains(i.id) {
            if i.defaultMain && !(raw == nil && extrasOff && extras.contains(i.id)) { main.append(i.id) }
        }
        return (main, all.map(\.id).filter { !main.contains($0) })
    }

    static func serialize(_ main: [String]) -> String { main.joined(separator: ",") + "|" + all.map(\.id).joined(separator: ",") }

    static func current() -> (main: [String], more: [String]) { parse(Preferences.robotMenu, extrasOff: !Preferences.extraMenu) }

    /// Satırı ana menüye al (sona) ya da Diğer'e gönder
    static func setShown(_ id: String, _ shown: Bool) {
        var list = current().main.filter { $0 != id }
        if shown && find(id) != nil { list.append(id) }
        Preferences.robotMenu = serialize(list)
    }

    /// Ana menüde bir satırı yukarı (-1) ya da aşağı (+1) taşı
    static func move(_ id: String, _ delta: Int) {
        var list = current().main
        guard let i = list.firstIndex(of: id), list.indices.contains(i + delta) else { return }
        list.swapAt(i, i + delta)
        Preferences.robotMenu = serialize(list)
    }

    static func reset() {
        Preferences.robotMenu = nil
        Preferences.extraMenu = true
    }
}
