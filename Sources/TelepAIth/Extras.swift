import Foundation
import SwiftUI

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

/// Robotun sağ tık menüsü: ana menüdeki satırlar ve çizgiler, sırasıyla; işaretsizler "Diğer"in içinde.
/// Ayarlar → Sağ tık menüsü'nden ve kurulum sihirbazında sürükle-bırakla düzenlenir.
/// "-" bir çizgi, "settings" Ayarlar satırı (her zaman menüde, yeri değişebilir). Güncelle (varsa) en üstte. (Windows'ta RobotMenu)
/// Kurulum sihirbazının bir kez yeniden gösterilmesi: `version` sürümüne (ya da sonrasına) güncelleyen herkes sihirbazı bir kez
/// daha görür; yeni kuranlar zaten görür. seen: sihirbazın en son gösterildiği "yeniden gösterme" sürümü. (Windows'ta OnboardingReplay)
/// Ekran sabitleme. Preferences.pinnedDisplay: boş otomatik (robot Claude/GPT penceresi hangi ekrandaysa oraya gider), dolu: o
/// ekranın kalıcı kimliği (UUID); robot o ekrandan çıkmaz. Kimlik ekranın kendisine bağlı: ekranlar yeniden dizilse, ana ekran
/// değişse, söküp takılsa da aynı ekranı bulur. Sabit ekran takılı değilken geçici olarak ana ekranda durur, takılınca geri döner.
/// Numara yalnızca menüde ve Ayarlar'da gösterilir: 1 ana ekran, sonra soldan sağa. (Windows'ta ScreenPin, aynı kurallar)
enum ScreenPin {
    typealias Screen = (x: Double, primary: Bool)

    /// Ekranların numara sırası: verilen listenin indeksleri (ana ekran önce, sonra soldan sağa)
    static func order(_ screens: [Screen]) -> [Int] {
        screens.indices.sorted { a, b in
            if screens[a].primary != screens[b].primary { return screens[a].primary }
            if screens[a].x != screens[b].x { return screens[a].x < screens[b].x }
            return a < b
        }
    }

    /// Sabitlenen ekranın listedeki indeksi; otomatikse ya da o numarada ekran yoksa nil
    static func pinned(_ pin: Int, _ screens: [Screen]) -> Int? {
        let o = order(screens)
        return pin >= 1 && pin <= o.count ? o[pin - 1] : nil
    }

    /// Listedeki bir ekranın numarası (1'den)
    static func number(_ index: Int, _ screens: [Screen]) -> Int { (order(screens).firstIndex(of: index) ?? 0) + 1 }

    /// Sabit ekranın listedeki indeksi: kimliği eşleşen ekran; takılı değilse geçici olarak ana ekran (yoksa ilk ekran);
    /// otomatikse ya da hiç ekran yoksa nil
    static func resolve(_ id: String, _ ids: [String], _ screens: [Screen]) -> Int? {
        guard !id.isEmpty, !screens.isEmpty else { return nil }
        if let i = ids.firstIndex(of: id), i < screens.count { return i }
        return screens.firstIndex { $0.primary } ?? 0
    }

    /// Menüde ve Ayarlar'da işaretli numara: 0 otomatik, -1 sabit ekran takılı değil, 1, 2…: o ekran
    static func selectedNumber(_ id: String, _ ids: [String], _ screens: [Screen]) -> Int {
        guard !id.isEmpty else { return 0 }
        guard let i = ids.firstIndex(of: id), i < screens.count else { return -1 }
        return number(i, screens)
    }
}

enum OnboardingReplay {
    static let version = "0.33.1"
    static func due(done: Bool, seen: String?) -> Bool { !done || seen != version }
}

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

    static let separator = "-"
    static let settingsID = "settings"

    static let all: [Item] = [
        Item(id: "lock", emoji: "🔒", tr: "Kilitle", en: "Lock", group: 0, defaultMain: true),
        Item(id: "mute", emoji: "🔇", tr: "Sessize al", en: "Mute", group: 0, defaultMain: true),
        Item(id: "focus", emoji: "🌙", tr: "Odak modu (1 saat)", en: "Focus mode (1 hour)", group: 0, defaultMain: true),
        Item(id: "ontop", emoji: "📌", tr: "Her zaman üstte", en: "Always on top", group: 0, defaultMain: true),
        Item(id: "screen", emoji: "🖥️", tr: "Ekran", en: "Display", group: 0, defaultMain: true),
        Item(id: "room", emoji: "🏠", tr: "Robotun odası", en: "Robot's room", group: 1, defaultMain: true),
        Item(id: "summary", emoji: "📊", tr: "Bugünün özeti", en: "Today's summary", group: 1, defaultMain: true),
        Item(id: "newchat", emoji: "✨", tr: "Yeni sohbet", en: "New chat", group: 2, defaultMain: true),
        Item(id: "screenshot", emoji: "📸", tr: "Ekran görüntüsünü sohbete gönder", en: "Send a screenshot to the chat", group: 2, defaultMain: true),
        Item(id: "pomodoro", emoji: "🍅", tr: "Odak turu (25 dk)", en: "Focus round (25 min)", group: 2, defaultMain: true),
        Item(id: "checkupdates", emoji: "🔄", tr: "Güncellemeleri denetle", en: "Check for updates", group: 3, defaultMain: true),
        Item(id: "history", emoji: "🕘", tr: "Son olaylar", en: "Recent events", group: 4, defaultMain: false),
        Item(id: "diagnostics", emoji: "🩺", tr: "Teşhis", en: "Diagnostics", group: 4, defaultMain: false),
        Item(id: "bug", emoji: "🐞", tr: "Hata bildir", en: "Report a problem", group: 4, defaultMain: false),
        Item(id: "whatsnew", emoji: "🎁", tr: "Neler yeni", en: "What's new", group: 4, defaultMain: false),
        Item(id: "hide", emoji: "🙈", tr: "Robotu gizle", en: "Hide robot", group: 5, defaultMain: false),
        Item(id: settingsID, emoji: "⚙️", tr: "Ayarlar", en: "Settings", group: 9, defaultMain: true),
    ]

    private static let extras: Set<String> = ["newchat", "screenshot", "pomodoro"]

    static func find(_ id: String) -> Item? { all.first { $0.id == id } }

    /// Gruplara göre çizgili liste (varsayılan düzen ve eski kayıtların çevrilmesi için)
    private static func withGroupSeparators(_ ids: [String]) -> [String] {
        var list: [String] = []
        var last: Int?
        for id in ids {
            guard let info = find(id) else { continue }
            if let g = last, g != info.group { list.append(separator) }
            list.append(id)
            last = info.group
        }
        return list
    }

    /// Yeni bir satırı Ayarlar'dan (ve üstündeki çizgiden) önceye koy
    /// Kayıtta olmayan yeni bir satır: kendi grubunun son satırının arkasına; grubu menüde yoksa Ayarlar'dan önce
    private static func insertNew(_ main: inout [String], _ item: Item) {
        if let at = main.lastIndex(where: { t in find(t).map { $0.group == item.group && $0.id != settingsID } ?? false }) {
            main.insert(item.id, at: at + 1)
        } else {
            insertBeforeSettings(&main, item.id)
        }
    }

    private static func insertBeforeSettings(_ main: inout [String], _ id: String) {
        guard var at = main.firstIndex(of: settingsID) else { main.append(id); return }
        if at > 0 && main[at - 1] == separator { at -= 1 }
        main.insert(id, at: at)
    }

    /// Kayıttan menü düzeni: ana menü (satırlar ve "-" çizgiler, sırasıyla) ve Diğer'dekiler (katalog sırasıyla).
    /// Kayıt yoksa varsayılan; eski biçim (çizgisiz) gruplara göre çizgiyle çevrilir; kayıtta bilinmeyen yeni satırlar
    /// varsayılan yerine (Ayarlar'dan önce) gider. extrasOff: eski "Sağ tık menüsünde yeni sohbet…" anahtarı kapalıydı.
    static func parse(_ raw: String?, extrasOff: Bool = false) -> (main: [String], more: [String]) {
        var main: [String] = []
        var known = Set<String>()
        if let raw = raw, !raw.trimmingCharacters(in: .whitespaces).isEmpty {
            let parts = raw.split(separator: "|", omittingEmptySubsequences: false).map(String.init)
            let v2 = parts[0] == "2"
            let tokenPart = v2 ? (parts.count > 1 ? parts[1] : "") : parts[0]
            let knownPart = v2 ? (parts.count > 2 ? parts[2] : "") : (parts.count > 1 ? parts[1] : "")
            for t in tokenPart.split(separator: ",").map(String.init) where t == separator || (find(t) != nil && !main.contains(t)) {
                main.append(t)
            }
            if !v2 {
                main = withGroupSeparators(main.filter { $0 != separator })
                if !main.contains(settingsID) { main += [separator, settingsID] }
                known.insert(settingsID)
            }
            known.formUnion(knownPart.split(separator: ",").map(String.init))
            known.formUnion(main)
        } else {
            main = withGroupSeparators(all.filter { $0.defaultMain && !(extrasOff && extras.contains($0.id)) }.map(\.id))
            known.formUnion(all.map(\.id))
        }
        for i in all where !known.contains(i.id) && !main.contains(i.id) && i.defaultMain { insertNew(&main, i) }
        if !main.contains(settingsID) { main += [separator, settingsID] }
        return (main, all.map(\.id).filter { $0 != settingsID && !main.contains($0) })
    }

    static func serialize(_ main: [String]) -> String {
        "2|" + main.joined(separator: ",") + "|" + all.map(\.id).joined(separator: ",")
    }

    /// Menüde gösterilecek hâl: art arda, en baştaki ve en sondaki çizgiler atılır
    static func normalize(_ tokens: [String]) -> [String] {
        var list: [String] = []
        for t in tokens {
            if t == separator && (list.isEmpty || list.last == separator) { continue }
            list.append(t)
        }
        while list.last == separator { list.removeLast() }
        return list
    }

    static func current() -> (main: [String], more: [String]) { parse(Preferences.robotMenu, extrasOff: !Preferences.extraMenu) }
    private static func save(_ main: [String]) { Preferences.robotMenu = serialize(main) }

    /// Satırı ana menüye al (Ayarlar'dan önce) ya da Diğer'e gönder; Ayarlar her zaman menüde kalır
    static func setShown(_ id: String, _ shown: Bool) {
        guard id != settingsID, find(id) != nil else { return }
        var list = current().main.filter { $0 != id }
        if shown { insertBeforeSettings(&list, id) }
        save(list)
    }

    /// Sürükle-bırak: from'daki satırı (ya da çizgiyi) to'nun yerine taşı (Windows'ta MoveTo)
    static func moveTo(from: Int, to: Int) {
        var list = current().main
        guard list.indices.contains(from), list.indices.contains(to), from != to else { return }
        let t = list.remove(at: from)
        list.insert(t, at: to)
        save(list)
    }

    /// Çizgi ekle (Ayarlar'dan önce; sonra sürükleyip yerine koyulur)
    static func addSeparator() {
        var list = current().main
        list.insert(separator, at: list.firstIndex(of: settingsID) ?? list.count)
        save(list)
    }

    /// Bir çizgiyi sil
    static func remove(at index: Int) {
        var list = current().main
        guard list.indices.contains(index), list[index] == separator else { return }
        list.remove(at: index)
        save(list)
    }

    static func reset() {
        Preferences.robotMenu = nil
        Preferences.extraMenu = true
    }
}

// MARK: - Ayarlarda arama

/// Ayarlar penceresindeki arama: ayarın adı → hangi sayfada (Windows'ta SettingsIndex, aynı liste)
enum SettingsIndex {
    struct Entry: Equatable {
        let tr: String
        let en: String
        /// 0 Genel, 1 Bildirimler, 2 Ses, 3 Odak ve özet, 4 Bağlantılar, 5 Sağ tık menüsü
        let page: Int
        var title: String { loc(tr, en) }
    }

    static let all: [Entry] = [
        Entry(tr: "Dil", en: "Language", page: 0),
        Entry(tr: "Robot boyutu", en: "Robot size", page: 0),
        Entry(tr: "Açılışta başlasın", en: "Start at login", page: 0),
        Entry(tr: "Robotu göster", en: "Show the robot", page: 0),
        Entry(tr: "Her zaman üstte", en: "Always on top", page: 0),
        Entry(tr: "Ekran sabitleme (Ekran 1, Ekran 2)", en: "Pin to a display (Display 1, Display 2)", page: 0),
        Entry(tr: "Kilitli", en: "Locked", page: 0),
        Entry(tr: "Pencereye uç", en: "Fly to the window", page: 0),
        Entry(tr: "Güncellemeleri otomatik kur", en: "Install updates automatically", page: 0),
        Entry(tr: "Robota bırakılan dosyayı sohbete ekle", en: "Add dropped files to the chat", page: 0),
        Entry(tr: "Düzenlemelerde satır sayısı (+12 −3)", en: "Line counts for edits (+12 −3)", page: 0),
        Entry(tr: "Minik kafalar", en: "Mini heads", page: 0),
        Entry(tr: "Eyleme göre emojiler", en: "Emojis for each action", page: 0),
        Entry(tr: "Boştayken laf atsın", en: "Idle chatter", page: 0),
        Entry(tr: "Uzun bekleyince ısrar ve hatırlatma", en: "Nudge and remind when waiting long", page: 1),
        Entry(tr: "Sistem bildirimleri", en: "System notifications", page: 1),
        Entry(tr: "Test bildirimi", en: "Test notification", page: 1),
        Entry(tr: "Sessize al", en: "Mute", page: 2),
        Entry(tr: "Neye ses çıksın", en: "What makes a sound", page: 2),
        Entry(tr: "Robotun kısa sesleri", en: "Robot's short sounds", page: 2),
        Entry(tr: "Önemli anları sesli söylesin", en: "Say important moments out loud", page: 2),
        Entry(tr: "Odak modu", en: "Focus mode", page: 3),
        Entry(tr: "Toplantıda kendiliğinden odak", en: "Automatic focus in meetings", page: 3),
        Entry(tr: "Günün özeti", en: "Daily summary", page: 3),
        Entry(tr: "Haftanın özeti (pazartesi)", en: "Weekly recap (Monday)", page: 3),
        Entry(tr: "Claude ve ChatGPT uygulamalarını izle", en: "Watch the Claude and ChatGPT apps", page: 4),
        Entry(tr: "Claude Code bağlantısı", en: "Claude Code connection", page: 4),
        Entry(tr: "Codex bağlantısı", en: "Codex connection", page: 4),
        Entry(tr: "Anlatıcı (telepaith_say)", en: "Narrator (telepaith_say)", page: 4),
        Entry(tr: "Kullanım sınırları ve halkalar", en: "Usage limits and rings", page: 4),
        Entry(tr: "Sohbet listesinde kullanım satırı", en: "Usage line in the chat list", page: 4),
        Entry(tr: "Sağ tık menüsünü düzenle", en: "Edit the right-click menu", page: 5),
    ]

    /// Karşılaştırma için: küçük harf, Türkçe ı/İ → i
    static func fold(_ s: String) -> String {
        s.replacingOccurrences(of: "İ", with: "i").replacingOccurrences(of: "I", with: "i").lowercased()
            .replacingOccurrences(of: "ı", with: "i").replacingOccurrences(of: "\u{307}", with: "")
    }

    /// Adında (Türkçe ya da İngilizce) arananı içeren ayarlar, listedeki sırayla
    static func search(_ query: String, limit: Int = 7) -> [Entry] {
        let q = fold(query.trimmingCharacters(in: .whitespaces))
        guard !q.isEmpty else { return [] }
        return Array(all.filter { fold($0.tr).contains(q) || fold($0.en).contains(q) }.prefix(limit))
    }
}
