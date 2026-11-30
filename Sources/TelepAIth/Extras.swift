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
