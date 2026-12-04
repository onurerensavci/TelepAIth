import AppKit
import Combine

/// Bir AI'ın (kaynağın) durumu: oturumları takip eder, robotun ne söyleyeceğini hesaplar.
/// Ekrandaki tek robot, o an gösterilen kaynağın modelini çizer.
/// Robotun el hareketleri

final class RobotModel: ObservableObject {
    struct Session {
        var state: RobotState
        var text: String?
        var emoji: String?
        var project: String?
        var updated: Date
        var turnStart: Date?
        var lastWaitNotice: Date?
        var tools = 0
        var edits = 0
        var errors = 0
        var errorRun = 0
        var target: AppTarget?
        var waitingSince: Date?
        var reminded = false
        /// Kullanıcı bu sohbete en son ne zaman baktı (listeden açtı, uygulamada öndeydi)
        var seenAt = Date.distantPast
        /// Yalnız Anlatıcı ("mcp"): cümlenin hangi sohbetten geldiği (tahmin: o an çalışan tek sohbet ya da açık olan)
        var linked: String?
    }

    struct Notice {
        let title: String
        let body: String
        /// Odak modunda da gösterilsin mi (seni bekliyor, hata, kota bitti)
        var important = false
        var target: AppTarget?
        /// Hangi ses ayarına bağlı: done, waiting, reminder, error, usage, alert, summary
        var kind = "done"
        /// Bildirime tıklayınca açılacak sohbet (hangi AI, hangi oturum)
        var source: String? = nil
        var sessionID: String? = nil
    }

    /// Kafaya tıklayınca açılan listedeki bir sohbet: ad, durum, "çalışıyor · 3 dk" gibi durum yazısı
    struct ChatRow: Equatable {
        let source: String
        let sessionID: String
        let title: String
        let state: RobotState
        let status: String
        let target: AppTarget?
        /// 0 seni bekliyor, 1 yeni bitti (bakılmadı), 2 çalışıyor, 3 bitti (bakıldı)
        let rank: Int
        /// O hâle girdiği an (süre bundan)
        let at: Date
        /// "2 dk" / "5 dk önce"
        var time = ""
        /// Bildirim gelmiş ama sohbete bakılmamış (listede nokta)
        var unread = false
        /// Listede sağda: "bekliyor · 2 dk", "6 sn" (çalışıyor), "5 dk önce" (bitti), "hata · 5 dk önce"
        var label: String {
            if rank == 0 { return loc("bekliyor · ", "waiting · ") + time }
            if state == .error { return loc("hata · ", "error · ") + time }
            return time
        }
        /// Renk kodu: waiting (turuncu), working (AI rengi), error (kırmızı), fresh (yeşil: yeni bitti), seen (gri: bakılmış)
        var tone: String {
            if rank == 0 { return "waiting" }
            if rank == 2 { return "working" }
            if state == .error { return "error" }
            return rank == 1 ? "fresh" : "seen"
        }
    }

    /// Ön plandaki uygulamanın açık sohbeti ("app-{pid}-…") görülüyor sayılır
    func markSeen(prefix: String, now: Date = Date()) {
        for id in sessions.keys where id.hasPrefix(prefix) { sessions[id]?.seenAt = now }
        if let l = sessions["mcp"]?.linked, l.hasPrefix(prefix) { narratorSeen(now) }
    }

    /// Sohbete bakıldı: okunmamış noktası söner
    func markSeen(_ sessionID: String, now: Date = Date()) {
        sessions[sessionID]?.seenAt = now
        if sessionID == "mcp" || sessions["mcp"]?.linked == sessionID { narratorSeen(now) }
    }

    /// Anlatıcının "bekliyorum" dediği sohbete bakıldı: bekleme söner
    private func narratorSeen(_ now: Date) {
        guard let n = sessions["mcp"], n.state == .waiting, now > n.updated else { return }
        sessions.removeValue(forKey: "mcp")
    }

    /// Masaüstü uygulamasından izlenen sohbet mi (açık: "app-", arkada: "bg-")
    static func isDesktopChat(_ id: String) -> Bool { id.hasPrefix("app-") || id.hasPrefix("bg-") }

    /// Anlatıcının cümlesi hangi sohbetten: o an çalışan tek sohbet; birden çoksa çalışan tek açık sohbet; yoksa önceki tahmin
    private func narratorLink(previous: String?, now: Date) -> String? {
        let working = sessions.filter { $0.key != "mcp" && effectiveState($0.value, id: $0.key, now: now).isWorking }.map { $0.key }
        if working.count == 1 { return working[0] }
        let open = working.filter { $0.hasPrefix("app-") }
        if open.count == 1 { return open[0] }
        if let p = previous, sessions[p] != nil { return p }
        // Hiçbiri çalışmıyor: az önce (2 dk içinde) hareket eden son sohbet
        return sessions.filter { $0.key != "mcp" && now.timeIntervalSince($0.value.updated) <= 120 }
            .max { $0.value.updated < $1.value.updated }?.key
    }

    /// Listeden kaldır (satırı sürükleyip bırakınca): biten sohbet listeden çıkar; yeniden çalışırsa geri gelir.
    /// Çalışan ya da seni bekleyen sohbet kaldırılmaz. Anlatıcı satırı ("mcp") her zaman kaldırılır.
    @discardableResult
    func dismiss(_ sessionID: String, now: Date = Date()) -> Bool {
        guard let s = sessions[sessionID] else { return false }
        if sessionID != "mcp" {
            let st = effectiveState(s, id: sessionID, now: now)
            guard !st.isWorking && st != .waiting else { return false }
            // Aynı sohbetin ikiz kaydı (açık + arkada) varsa o da gider
            if let title = s.project, RobotModel.isDesktopChat(sessionID) {
                for (id, x) in sessions where id != sessionID && RobotModel.isDesktopChat(id) && x.project == title {
                    let xs = effectiveState(x, id: id, now: now)
                    if !xs.isWorking && xs != .waiting { sessions.removeValue(forKey: id) }
                }
            }
            if sessions["mcp"]?.linked == sessionID { sessions.removeValue(forKey: "mcp") }
        }
        sessions.removeValue(forKey: sessionID)
        refresh(now: now)
        return true
    }

    /// Robotun yanındaki minik kafalar: aynı anda çalışan diğer oturumlar.
    struct MiniSession: Equatable, Identifiable {
        let id: String
        let source: String
        let state: RobotState
        let label: String
    }

    let source: String
    @Published private(set) var theme: SourceTheme
    @Published private(set) var state: RobotState = .idle
    @Published private(set) var bubbleText: String?
    @Published private(set) var bubbleSubtitle: String?
    @Published private(set) var celebrateStart: Date?
    @Published private(set) var errorStart: Date?
    @Published private(set) var mood: Mood?
    /// Seni bekleyen şey bir soru mu (onay değil)? Gözlerde "?" çıkar.
    private(set) var isAsking = false

    /// Gözde çıkan simge: ? soru, ! onay bekliyor, ✓ yeni bitti (1,4 sn), % kota azaldı (10 sn'de bir yanıp söner)
    func eyeGlyph(at now: Date) -> Character? {
        // Seni bekliyorsa (başka bir oturumun ruh hâli olsa bile) önce o görünsün
        if state == .waiting { return isAsking ? "?" : "!" }
        guard mood == nil else { return nil }
        let age = now.timeIntervalSince(visualChangedAt)
        switch state {
        case .done where age < 1.4: return "✓"
        case .idle where (quotaLeft ?? usageLeft ?? 100) <= 20
            && now.timeIntervalSinceReferenceDate.truncatingRemainder(dividingBy: 10) < 1.6: return "%"
        default: return nil
        }
    }

    /// Dışarıdan kısa bir ruh hâli (ör. art arda tıklanınca başı döner)
    func react(_ mood: Mood, for seconds: Double, say: String? = nil) {
        let now = Date()
        setMood(mood, for: seconds, now: now)
        if let say = say { showOverride(say, for: seconds, now: now) }
        refresh(now: now)
    }
    /// Balona tıklayınca gidilecek yer (gösterilen oturumun uygulaması)
    @Published private(set) var target: AppTarget?
    /// Gösterilen oturum ne zamandan beri seni bekliyor
    @Published private(set) var waitingSince: Date?
    /// ClaudeBar'dan son bilinen kalan kota (%)
    @Published private(set) var quotaLeft: Int?
    /// Claude Code'un durum satırından kalan kullanım (%); yönetici her yarım saniyede günceller
    var usageLeft: Int?
    private var quotaAt: Date?
    /// Balondaki yazı robotun kendi söylediği bir şey mi (güncelleme, kilit, odak…)? Odak modunda da gösterilir.
    @Published private(set) var bubbleIsExplicit = false
    private var explicitUntil: Date?
    private var moodUntil: Date?
    private(set) var bestSessionID: String?
    /// Zamanlayıcıdan gelen bildirimler (bekleme hatırlatması); RobotManager boşaltır
    var pendingNotices: [Notice] = []

    var onStateChange: (() -> Void)?

    /// Bu kaynaktan gelen son gerçek olay (kimi göstereceğimize karar verirken kullanılır).
    private(set) var lastRealEvent: Date?
    /// Şu anki hâline (çalışıyor / seni bekliyor / ikisi de değil) ne zaman girdi. Sadece bu geçişlerde değişir;
    /// her aşama mesajında değişmediği için iki AI aynı anda çalışırken hangisinin gösterileceği bununla seçilir.
    private(set) var activeSince: Date = .distantPast
    /// Herhangi bir oturumu en son ne zaman çalışıyor / seni bekliyor / hatadaydı (gösterilmeyen sohbetler dahil)
    private(set) var lastBusyAt: Date = .distantPast
    private var activeKind = 0
    private(set) var history: [String] = []
    private var sessions: [String: Session] = [:]
    private var lastEventAt = Date()
    private var lastCleanup = Date()
    private var overrideText: String?
    private var overrideUntil: Date?
    private var nextIdleThought = Date().addingTimeInterval(Double.random(in: 60...120))

    private static let clock: DateFormatter = {
        let f = DateFormatter()
        f.dateFormat = "HH:mm"
        return f
    }()

    init(source: String) {
        self.source = source
        self.theme = Themes.shared.theme(for: source)
    }

    func reloadTheme() {
        theme = Themes.shared.theme(for: source)
    }

    var statusLine: String {
        clip(bubbleText ?? withEmoji(state.emoji, state.label), 48)
    }

    // MARK: - Konuşma

    private static func donePhrase() -> String {
        let phrases = Language.current == .tr
            ? ["Bitti!", "Tamamdır!", "Hallettim!", "İş bitti!"]
            : ["Done!", "All set!", "Finished!", "Nailed it!"]
        return phrases.randomElement() ?? phrases[0]
    }

    private static func doneEmoji() -> String {
        ["🎉", "✨", "✅", "🪄"].randomElement() ?? "🎉"
    }

    private func setMood(_ mood: Mood, for seconds: Double, now: Date) {
        self.mood = mood
        moodUntil = now.addingTimeInterval(seconds)
    }

    static func play(_ name: String, _ kind: String) {
        Effects.kick(Effects.strength(name))
        guard Preferences.sounds, Preferences.soundOn(kind), !FocusMode.isActive else { return }
        NSSound(named: NSSound.Name(name))?.play()
    }

    private static func idleThought() -> String {
        let thoughts: [(String, String, String)] = [
            ("🪄", "Bir büyü yapalım mı?", "Shall we cast a spell?"),
            ("✨", "Hazırım, ne yapıyoruz?", "Ready when you are."),
            ("🔮", "Kristal küreme bakıyorum…", "Gazing into my crystal ball…"),
            ("🙂", "Buradayım.", "I'm right here."),
            ("📚", "Yeni bir şey öğrenmek isterdim.", "I'd love to learn something new."),
            ("☕️", "Kahve molası mı?", "Coffee break?"),
            ("👀", "Noktalarım parlıyor mu?", "Are my dots glowing?"),
        ]
        let pick = thoughts.randomElement() ?? thoughts[0]
        return withEmoji(pick.0, loc(pick.1, pick.2))
    }

    // MARK: - Olaylar

    func apply(_ e: AgentEvent, now: Date = Date()) -> Notice? {
        lastEventAt = now
        if e.kind != .heartbeat && e.kind != .toolDone { lastRealEvent = now }
        if let t = e.text, !t.isEmpty { remember(withEmoji(e.emoji, t), now: now) }
        if let m = e.mood { setMood(m, for: e.moodSeconds, now: now) }
        var notice: Notice?

        switch e.kind {
        case .quota:
            let text = withEmoji(e.emoji, e.text ?? "")
            showOverride(text, for: 10, now: now)
            if e.state == .error { errorStart = now }
            if let left = e.quotaLeft {
                quotaLeft = max(0, min(100, left))
                quotaAt = now
            } else if e.state == .error {
                quotaLeft = 0
                quotaAt = now
            }
            if e.forceNotify {
                notice = Notice(title: theme.displayName + loc(" kota", " quota"), body: text,
                                important: e.state == .error || (e.quotaLeft ?? 100) <= 10, kind: "usage")
            }

        case .heartbeat:
            sessions[e.sessionID]?.updated = now
            // Sohbetin adı sonradan öğrenilebilir
            if let project = e.project { sessions[e.sessionID]?.project = project }

        case .say:
            showOverride(withEmoji(e.emoji, e.text ?? ""), for: 4, now: now)

        case .insight:
            // Takıldı, çakışma, CI, commit, kullanım sınırı: balonda söyle ve bildir
            let text = withEmoji(e.emoji, e.text ?? "")
            showOverride(text, for: 8, now: now)
            if let left = e.usageLeft { usageLeft = left }
            notice = Notice(title: theme.displayName, body: text, important: e.important, target: sessions[e.sessionID]?.target,
                            kind: e.sessionID == "usage" ? "usage" : "alert")

        case .toolDone:
            if var s = sessions[e.sessionID] {
                if s.state == .waiting {
                    s.state = .thinking
                    s.text = loc("Devam ediyor…", "Back to work…")
                    s.emoji = "🔮"
                    s.waitingSince = nil
                    s.reminded = false
                }
                if e.state == .error {
                    s.errors += 1
                    s.errorRun += 1
                    if s.errorRun >= 3 {
                        setMood(.dizzy, for: 6, now: now)
                        showOverride(withEmoji("😵‍💫", loc("Üst üste \(s.errorRun) hata", "\(s.errorRun) errors in a row")), for: 5, now: now)
                        RobotModel.play("Basso", "error")
                    }
                } else {
                    s.errorRun = 0
                }
                s.updated = now
                sessions[e.sessionID] = s
            }
            if let t = e.text, !(e.state == .error && (sessions[e.sessionID]?.errorRun ?? 0) >= 3) {
                showOverride(withEmoji(e.emoji, t), for: 4, now: now)
                if e.mood == .party { RobotModel.play("Hero", "summary") }
            }

        case .sessionEnd:
            sessions.removeValue(forKey: e.sessionID)

        default:
            var s = sessions[e.sessionID]
                ?? Session(state: .idle, text: nil, emoji: nil, project: e.project, updated: now, turnStart: nil, lastWaitNotice: nil)
            let wasWorking = s.state.isWorking
            if let st = e.state { s.state = st }
            // Yan menüdeki bir sohbet arkada çalışmaya başladı (Ses sekmesinden açılırsa kısa ses)
            if !wasWorking && s.state.isWorking && e.emoji == "🔄" { RobotModel.play("Tink", "background") }
            if let t = e.text {
                s.text = e.sessionID == "mcp" ? Phrasing.sentence(t) : t   // Anlatıcı serbest cümle söyler: büyük harf, sonda nokta
                s.emoji = e.emoji ?? s.state.emoji
            }
            if let p = e.project { s.project = p }
            if let pid = e.appPID ?? e.quietIfFrontmostPID {
                s.target = AppTarget(pid: pid, bundleID: nil)
            } else if let id = e.appBundleID {
                s.target = AppTarget(pid: nil, bundleID: id)
            }
            if s.state == .waiting {
                if s.waitingSince == nil { s.waitingSince = now }
            } else {
                s.waitingSince = nil
                s.reminded = false
            }
            s.updated = now
            if e.kind == .prompt {
                s.turnStart = now
                s.tools = 0
                s.edits = 0
                s.errors = 0
                s.errorRun = 0
            }
            if s.state.isWorking && s.turnStart == nil { s.turnStart = now }
            if e.kind == .tool {
                s.tools += 1
                if s.state == .editing { s.edits += 1 }
            }
            let place = s.project.map { " · \($0)" } ?? ""

            switch e.kind {
            case .stop:
                let duration = s.turnStart.map { now.timeIntervalSince($0) } ?? 0
                // Mochi gibi tur özeti: süre, araç ve düzenleme sayısı
                var parts = [RobotModel.donePhrase()]
                if duration >= 1 { parts.append(formatDuration(duration)) }
                if s.tools > 0 { parts.append(loc("\(s.tools) araç", "\(s.tools) tools")) }
                if s.edits > 0 { parts.append(loc("\(s.edits) düzenleme", "\(s.edits) edits")) }
                var text = e.text ?? parts.joined(separator: " · ")
                if let m = e.lastMessage, !m.isEmpty { text += "\n" + clip(m, 110) }
                s.text = text
                if duration > 180 || s.tools > 25 {
                    s.emoji = e.emoji ?? "😮‍💨"
                    setMood(.tired, for: 6, now: now)
                } else if s.edits > 0 && s.errors == 0 {
                    s.emoji = e.emoji ?? RobotModel.doneEmoji()
                    setMood(.proud, for: 6, now: now)
                } else {
                    s.emoji = e.emoji ?? RobotModel.doneEmoji()
                }
                if duration >= 1 || s.tools > 0 {
                    DailyStats.shared.recordTurn(source: source, seconds: duration, tools: s.tools, edits: s.edits, at: now, project: s.project)
                    Progress.shared.turn(source: source, seconds: duration, tools: s.tools, edits: s.edits, at: now,
                                         todayTurns: DailyStats.shared.turnsOn(now))
                }
                s.turnStart = nil
                celebrateStart = now
                // Gurur/parti anında alkış (normal bitişte el hareketi yok: zıplama ve parıltı yeter)
                RobotModel.play("Glass", "done")
                remember(withEmoji(s.emoji, text), now: now)
                // Anlatıcının "bitti"si bildirim atmaz (izleyici ya da hook zaten haber veriyor)
                if e.sessionID != "mcp" && (e.forceNotify || duration >= Preferences.longTurnSeconds) {
                    var body = (s.project ?? loc("Görev", "Task")) + " — " + formatDuration(duration)
                    if let m = e.lastMessage, !m.isEmpty { body += "\n" + clip(m, 140) }
                    notice = Notice(title: withEmoji(s.emoji, theme.displayName + loc(" bitirdi", " is done")), body: body,
                                    target: s.target)
                }
            case .waiting:
                let canNotify = s.lastWaitNotice.map { now.timeIntervalSince($0) > 20 } ?? true
                if canNotify {
                    s.lastWaitNotice = now
                    DailyStats.shared.recordWait(source: source, at: now)
                    Progress.shared.wait()
                    RobotModel.play("Ping", "waiting")
                    notice = Notice(title: withEmoji(s.emoji, theme.displayName + loc(" seni bekliyor", " needs you") + place),
                                    body: s.text ?? loc("Cevabını bekliyor", "Waiting for your reply"),
                                    important: true, target: s.target, kind: "waiting")
                }
            case .failure:
                errorStart = now
                RobotModel.play("Basso", "error")
                notice = Notice(title: withEmoji(s.emoji, theme.displayName + loc(" hata verdi", " hit an error") + place),
                                body: s.text ?? "", important: true, target: s.target, kind: "error")
            case .interrupt:
                s.turnStart = nil
            default:
                break
            }
            if e.sessionID == "mcp" { s.linked = narratorLink(previous: s.linked, now: now) }
            sessions[e.sessionID] = s
            // Uygulama işi bitirdiyse anlatıcının son cümlesi ekranda asılı kalmasın; "bekliyorum" dediyse kalır
            // (o sohbete bakılınca ya da yarım saatte söner), başka sohbetin bitişi de anlatıcıyı silmez
            if e.kind == .stop && e.sessionID != "mcp", let n = sessions["mcp"], n.state != .waiting,
               n.linked == nil || n.linked == e.sessionID {
                sessions.removeValue(forKey: "mcp")
            }
        }

        refresh(now: now)
        if notice != nil {
            notice?.source = source
            notice?.sessionID = e.sessionID
        }
        return e.noNotice ? nil : notice
    }

    /// Kutlama: sevinçle zıplar, parıltı saçar ve balonda söyler (gardıropta bir şey açıldı…)
    func celebrate(_ text: String, for seconds: TimeInterval = 9) {
        let now = Date()
        setMood(.party, for: 4, now: now)
        celebrateStart = now
        RobotModel.play("Hero", "summary")
        say(text, for: seconds)
    }

    /// Robotun balonda bir şey söylemesi (güncelleme haberi, uyarı…)
    func say(_ text: String, for seconds: TimeInterval = 8) {
        let now = Date()
        showOverride(text, for: seconds, now: now)
        explicitUntil = now.addingTimeInterval(seconds)
        refresh(now: now)
    }

    /// Uyuyorsa uyandır (AI uygulaması açıldı, öne geldi ya da robota tıklandı).
    /// greet: kısa bir balon; always değilse sadece uyuyorduysa gösterilir.
    func wake(greet: String? = nil, always: Bool = false) {
        let now = Date()
        let wasSleeping = state == .sleeping
        lastEventAt = now
        if wasSleeping || always, let greet = greet {
            showOverride(greet, for: 3, now: now)
        }
        refresh(now: now)
    }

    /// Balondaki geçici yazıyı kaldır (yeni bir soru geldiğinde eski "izin verdim" onu örtmesin)
    func clearSay() {
        overrideUntil = nil
        explicitUntil = nil
        refresh(now: Date())
    }

    func showHistory() {
        let lines = history.suffix(5)
        showOverride(lines.isEmpty ? loc("Henüz bir şey olmadı", "Nothing has happened yet") : lines.joined(separator: "\n"),
                     for: 6, now: Date())
        refresh(now: Date())
    }

    private func remember(_ text: String, now: Date) {
        let short = clip(text, 60)
        if let last = history.last, last.hasSuffix(short) { return }
        history.append("\(RobotModel.clock.string(from: now))  \(short)")
        if history.count > 30 { history.removeFirst(history.count - 30) }
    }

    private func showOverride(_ text: String, for seconds: TimeInterval, now: Date) {
        overrideText = text
        overrideUntil = now.addingTimeInterval(seconds)
        explicitUntil = nil
    }

    // MARK: - Durum hesaplama (saniyede 30 kez çağrılır)

    func refresh(now: Date) {
        if let until = moodUntil, until <= now {
            moodUntil = nil
            mood = nil
        }
        if now.timeIntervalSince(lastCleanup) > 5 {
            lastCleanup = now
            sessions = sessions.filter { now.timeIntervalSince($0.value.updated) < 3600 }
            // Kota bilgisi 6 saatte eskir
            if let at = quotaAt, now.timeIntervalSince(at) > 6 * 3600 {
                quotaAt = nil
                quotaLeft = nil
            }
            // Uzun süre onay bekleyen oturum: 2 dakika sonra bir kez daha hatırlat
            if Preferences.waitReminders {
                for (id, s) in sessions where s.state == .waiting && !s.reminded {
                    guard let since = s.waitingSince, now.timeIntervalSince(since) >= 120 else { continue }
                    sessions[id]?.reminded = true
                    let place = s.project.map { " · \($0)" } ?? ""
                    pendingNotices.append(Notice(title: withEmoji("⏰", theme.displayName + loc(" hâlâ seni bekliyor", " is still waiting for you") + place),
                                                 body: s.text ?? loc("Cevabını bekliyor", "Waiting for your reply"),
                                                 important: true, target: s.target, kind: "reminder", source: source, sessionID: id))
                    showOverride(withEmoji("⏰", loc("Hâlâ onayını bekliyorum!", "Still waiting for your OK!")), for: 6, now: now)
                }
            }
        }

        var bestSession: Session?
        var bestID: String?
        var bestState: RobotState = .idle
        for (id, s) in sessions {
            let st = effectiveState(s, id: id, now: now)
            if st.isWorking || st == .waiting || st == .error { lastBusyAt = now }
            if let b = bestSession {
                if st.priority > bestState.priority || (st.priority == bestState.priority && s.updated > b.updated) {
                    bestSession = s
                    bestID = id
                    bestState = st
                }
            } else {
                bestSession = s
                bestID = id
                bestState = st
            }
        }
        bestSessionID = bestID
        isAsking = bestState == .waiting && bestSession?.emoji == "❓"
        let newTarget = bestSession?.target
        if newTarget != target { target = newTarget }
        let newWaiting = bestState == .waiting ? bestSession?.waitingSince : nil
        if newWaiting != waitingSince { waitingSince = newWaiting }

        var newState = bestSession == nil ? RobotState.idle : bestState
        if newState == .idle && now.timeIntervalSince(lastEventAt) > 600 { newState = .sleeping }

        // Boştayken ara sıra laf at
        if newState == .idle && Preferences.idleChatter && !FocusMode.isActive && overrideUntil == nil && now >= nextIdleThought {
            showOverride(RobotModel.idleThought(), for: 5, now: now)
            nextIdleThought = now.addingTimeInterval(Double.random(in: 150...360))
        }

        var text: String?
        var subtitle: String?
        if let until = overrideUntil, until > now, let o = overrideText {
            text = o
        } else {
            overrideText = nil
            overrideUntil = nil
            if let b = bestSession, newState != .idle, newState != .sleeping {
                text = b.text.map { withEmoji(b.emoji, $0) } ?? withEmoji(newState.emoji, newState.label)
                subtitle = b.project
                if newState == .done && now.timeIntervalSince(b.updated) > 15 {
                    text = nil
                    subtitle = nil
                }
            }
        }

        let kind = newState == .waiting ? 2 : (newState.isWorking || newState == .error) ? 1 : 0
        if kind != activeKind {
            activeKind = kind
            activeSince = now
        }
        if newState != state {
            state = newState
            onStateChange?()
        }
        let explicit = (explicitUntil.map { $0 > now } ?? false) && text != nil
        if explicit != bubbleIsExplicit { bubbleIsExplicit = explicit }
        let tidy = text.map(Phrasing.finish)   // her cümle noktalamayla biter
        if tidy != bubbleText { bubbleText = tidy }
        if subtitle != bubbleSubtitle { bubbleSubtitle = subtitle }
        // Yüz değiştiyse (durum ya da ruh hâli) çizim eskisinden yenisine yumuşakça geçsin
        if state != visualState || mood != visualMood {
            previousState = visualState
            previousMood = visualMood
            visualChangedAt = now
            visualState = state
            visualMood = mood
        }
    }

    private var visualState: RobotState = .idle
    private var visualMood: Mood?
    /// Bir önceki yüz (durum + ruh hâli) ve değiştiği an: çizim aradaki geçişi yumuşatır
    private(set) var previousState: RobotState = .idle
    private(set) var previousMood: Mood?
    private(set) var visualChangedAt: Date = .distantPast

    /// Bu AI'ın, ekranda gösterilen dışında kalan çalışan/bekleyen oturumları.
    /// Masaüstü uygulamasından izlenen sohbet ("app-…") ile Anlatıcı'nın ("mcp") anlattığı aynı sohbettir:
    /// ikisi ayrı minik kafa olmasın.
    static func sessionGroup(_ id: String) -> String { id == "mcp" || id.hasPrefix("app-") ? "desktop" : id }

    // MARK: Hangi AI gösterilsin? (Windows'taki DisplayPicker'ın aynısı)

    /// Eşitlik bozucu: çalışıyor/bekliyorsa bu hâle giriş anı, değilse son gerçek olay
    var displayKey: Date {
        state.isWorking || state == .waiting || state == .error ? activeSince : (lastRealEvent ?? .distantPast)
    }

    /// Büyük kafada gösterilmesi gereken model; değişiklik gerekmiyorsa nil.
    /// Seni bekleyen > hata > çalışan > bitti > boşta; eşitlikte bu hâle en son giren.
    /// Aşama mesajları ("bakıyor", "yazıyor"…) sırayı değiştirmez, yoksa iki AI aynı anda çalışırken kafa gidip gelir.
    static func pickDisplay(_ models: [RobotModel], current: RobotModel, now: Date = Date()) -> RobotModel? {
        var best: RobotModel?
        for m in models where m.lastRealEvent != nil {
            if let b = best {
                if (m.state.priority, m.displayKey) > (b.state.priority, b.displayKey) { best = m }
            } else {
                best = m
            }
        }
        guard let candidate = best, candidate !== current else { return nil }
        // İşini yeni bitiren başparmağını göstersin; bu arada sadece seni bekleyen bir şey öne geçebilir
        if let start = current.celebrateStart, now.timeIntervalSince(start) < 2.4, candidate.state != .waiting { return nil }
        let higher = candidate.state.priority > current.state.priority
        let sameButNewer = candidate.state.priority == current.state.priority
            && candidate.state.priority >= RobotState.thinking.priority
            && candidate.displayKey > current.displayKey
        return higher || sameButNewer ? candidate : nil
    }

    /// Gözler imleci izlemeye başlamadan önce, son işin üstünden geçmesi gereken süre
    static let gazeDelay: TimeInterval = 20

    /// Otomatik güncelleme için sakin mi: hiçbir AI'ın hiçbir sohbeti en az 2 dakikadır çalışmıyor / seni beklemiyor / hata vermiyor.
    /// (Windows'ta DisplayPicker.QuietForUpdate)
    static let updateQuietSeconds: TimeInterval = 120
    static func quietForUpdate(_ models: [RobotModel], now: Date = Date()) -> Bool {
        models.allSatisfy { now.timeIntervalSince($0.lastBusyAt) >= updateQuietSeconds }
    }

    /// Gözler imleci izleyebilir mi? Hiçbir AI'ın hiçbir sohbeti çalışmıyor / seni beklemiyor olmalı ve
    /// son iş biteli en az 20 sn geçmiş olmalı. Çalışırken robot işine bakar.
    static func canGaze(_ models: [RobotModel], now: Date = Date()) -> Bool {
        models.allSatisfy { now.timeIntervalSince($0.lastBusyAt) >= gazeDelay }
    }

    /// Kafadaki küçük ışıklar: büyük kafadaki AI'ın, gösterilen dışında çalışan ya da seni bekleyen diğer sohbetleri
    /// (bekleyenler önce). Başka AI'ların sohbetleri karışmaz: onlar minik kafada. (Windows'taki DisplayPicker.Extras)
    static func extras(current: RobotModel, now: Date = Date()) -> [RobotState] {
        current.miniSessions(excluding: current.bestSessionID, now: now)
            .map { $0.state }
            .sorted { $0.priority > $1.priority }
    }

    /// Çenedeki noktalar: en fazla 4; 4'ten fazla sohbet varsa 4. noktanın üstünde "+" (Windows'ta DisplayPicker.ExtrasDots)
    static func extrasDots(_ count: Int) -> (dots: Int, plus: Bool) { (Swift.min(4, Swift.max(0, count)), count > 4) }

    /// Minik kafalar: büyük kafada gösterilmeyen her AI için en fazla bir tane (Claude büyükse GPT, GPT büyükse Claude).
    /// O AI'ın birden çok sohbeti çalışıyorsa en acil olanı gösterilir. Gösterilen AI'ın diğer sohbetleri
    /// ayrı kafa olmaz: büyük kafanın "çalışıyor" hâlinde ve bildirimlerde görünür.
    static func minis(_ models: [RobotModel], current: RobotModel, now: Date = Date()) -> [MiniSession] {
        models.compactMap { m -> MiniSession? in
            guard m !== current else { return nil }
            let all = m.miniSessions(excluding: nil, now: now)
            guard let best = all.max(by: { $0.state.priority < $1.state.priority }) else { return nil }
            let label = all.count > 1 ? best.label + loc(" · +\(all.count - 1) sohbet", " · +\(all.count - 1) more") : best.label
            // AI başına sabit kimlik: kafa yerinde kalsın
            return MiniSession(id: m.source, source: best.source, state: best.state, label: label)
        }
    }

    func miniSessions(excluding excluded: String?, now: Date = Date()) -> [MiniSession] {
        let excludedGroup = excluded.map(RobotModel.sessionGroup)
        var best: [String: (id: String, s: Session, st: RobotState)] = [:]
        for (id, s) in sessions {
            let group = RobotModel.sessionGroup(id)
            guard group != excludedGroup else { continue }
            let st = effectiveState(s, id: id, now: now)
            guard st.isWorking || st == .waiting else { continue }
            if let b = best[group], b.st.priority > st.priority || (b.st.priority == st.priority && b.s.updated >= s.updated) { continue }
            best[group] = (id, s, st)
        }
        return best.values.map { x in
            let label = [theme.displayName, x.s.project, x.s.text.map { clip($0, 40) }].compactMap { $0 }.joined(separator: " · ")
            return MiniSession(id: source + "/" + x.id, source: source, state: x.st, label: label)
        }
        .sorted { $0.id < $1.id }
    }

    /// Kafaya tıklayınca açılan liste: seni bekleyen, çalışan ve son 2 saatte biten sohbetler (Windows'taki ChatRows'un aynısı)
    func chatRows(now: Date = Date()) -> [ChatRow] {
        var rows: [ChatRow] = []
        var keys: [String] = []
        // Anlatıcı ("mcp") ayrı satır olmaz. "Bekliyorum" dediyse: hangi sohbetten geldiği biliniyorsa o sohbetin satırı
        // "seni bekliyor" olur; bilinmiyorsa (ve bekleyen başka masaüstü satırı yoksa) kendi cümlesiyle ayrı satır
        let narrator = sessions["mcp"]
        var narratorWaits = narrator.map { effectiveState($0, id: "mcp", now: now) == .waiting } == true
        var link: String?
        if narratorWaits, let n = narrator, let l = n.linked, let ls = sessions[l] {
            // O cümleden sonra sohbet yeniden çalışmaya başladıysa artık beklemiyor
            if effectiveState(ls, id: l, now: now).isWorking && ls.updated > n.updated { narratorWaits = false } else { link = l }
        }
        let narratorRow = narratorWaits && link == nil
            && !sessions.contains { $0.key.hasPrefix("app-") && effectiveState($0.value, id: $0.key, now: now) == .waiting }
        for (id, s) in sessions where id != "mcp" || narratorRow {
            var st = effectiveState(s, id: id, now: now)
            var waitAt = s.waitingSince ?? s.updated
            if id == link, st != .waiting, let n = narrator {
                st = .waiting
                waitAt = n.updated
            }
            let age = now.timeIntervalSince(s.updated)
            let status: String
            let time: String
            let rank: Int
            let at: Date
            var unread = false
            if st == .waiting {
                at = waitAt
                time = shortDuration(now.timeIntervalSince(at))
                status = loc("seni bekliyor · ", "waiting for you · ") + time
                rank = 0
                unread = s.seenAt < at
            } else if st.isWorking {
                at = s.turnStart ?? s.updated
                time = shortDuration(now.timeIntervalSince(at))
                status = loc("çalışıyor · ", "working · ") + time
                rank = 2
            } else if (s.state == .done || s.state == .error) && age < 2 * 3600 {   // biten sohbetler 2 saat listede kalır
                at = s.updated
                let ago = shortDuration(age)
                time = loc("\(ago) önce", "\(ago) ago")
                status = s.state == .error ? loc("hata verdi · \(ago) önce", "hit an error · \(ago) ago")
                    : loc("bitti · \(ago) önce", "done · \(ago) ago")
                unread = s.seenAt < at
                rank = unread ? 1 : 3
            } else {
                continue
            }
            let title = id == "mcp" ? RobotModel.narratorTitle(s.text)
                : s.project ?? (id.hasPrefix("app-") ? loc("Açık sohbet", "Open chat") : loc("Oturum", "Session"))
            let row = ChatRow(source: source, sessionID: id, title: title, state: st == .idle ? s.state : st, status: status,
                              target: s.target, rank: rank, at: at, time: time, unread: unread)
            // Aynı masaüstü sohbeti hem açık ("app-") hem arkada ("bg-") izleniyorsa tek satır: en acil olanı, eşitse en yenisi
            let key = s.project != nil && RobotModel.isDesktopChat(id) ? "chat:" + title : id
            if let i = keys.firstIndex(of: key) {
                // Öncelik: bekliyor, çalışıyor, yeni bitti, bakılmış
                func urgency(_ rank: Int) -> Int { rank == 2 ? 1 : rank == 1 ? 2 : rank }
                if urgency(row.rank) < urgency(rows[i].rank) || (row.rank == rows[i].rank && row.at > rows[i].at) { rows[i] = row }
            } else {
                keys.append(key)
                rows.append(row)
            }
        }
        return rows
    }

    /// Anlatıcının listedeki adı: söylediği cümle (ilk satır, en çok 48 harf), yoksa "Anlatıcı"
    static func narratorTitle(_ text: String?) -> String {
        let line = (text ?? "").split(separator: "\n").first.map(String.init)?.trimmingCharacters(in: .whitespaces) ?? ""
        if line.isEmpty { return loc("Anlatıcı", "Narrator") }
        return clip(line, 48)
    }

    /// Tüm AI'lardan sohbet listesi: seni bekleyenler, yeni bitenler (bakılmamış), çalışanlar (en eski önce),
    /// sonra bakılmış bitenler (en yeni önce)
    static func chatRows(_ models: [RobotModel], now: Date = Date(), max: Int = 6) -> [ChatRow] {
        Array(allChatRows(models, now: now).prefix(max))
    }

    static func allChatRows(_ models: [RobotModel], now: Date = Date()) -> [ChatRow] {
        models.flatMap { $0.chatRows(now: now) }.sorted { a, b in
            if a.rank != b.rank { return a.rank < b.rank }
            return a.rank == 1 || a.rank == 3 ? a.at > b.at : a.at < b.at
        }
    }

    /// Listenin başlığı: "1 bekliyor · 1 yeni · 2 çalışıyor"
    static func chatSummary(_ rows: [ChatRow]) -> String {
        var parts: [String] = []
        let waiting = rows.filter { $0.rank == 0 }.count
        let fresh = rows.filter { $0.rank == 1 }.count
        let working = rows.filter { $0.rank == 2 }.count
        if waiting > 0 { parts.append(loc("\(waiting) bekliyor", "\(waiting) waiting")) }
        if fresh > 0 { parts.append(loc("\(fresh) yeni", "\(fresh) new")) }
        if working > 0 { parts.append(loc("\(working) çalışıyor", "\(working) working")) }
        return parts.isEmpty ? loc("hepsi bitti", "all done") : parts.joined(separator: " · ")
    }

    /// Şu an çalışan sohbet sayısı (başarım: aynı anda 3 sohbet)
    func workingCount(now: Date) -> Int {
        sessions.filter { effectiveState($0.value, id: $0.key, now: now).isWorking }.count
    }

    private func effectiveState(_ s: Session, id: String, now: Date) -> RobotState {
        let age = now.timeIntervalSince(s.updated)
        if id == "mcp" && s.state.isWorking && age > 90 { return .idle }   // anlatıcı sustuysa
        if id == "mcp" && s.state == .waiting && age > 1800 { return .idle }   // anlatıcının "bekliyorum"u yarım saatte söner
        if s.state == .done && age > 90 { return .idle }
        if s.state == .error && age > 60 { return .idle }
        if s.state.isWorking && age > 300 { return .idle } // takılı kalan oturum
        return s.state
    }
}
