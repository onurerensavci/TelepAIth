import AppKit
import SwiftUI
import UniformTypeIdentifiers

/// Ayarlar penceresinin ve kurulum sihirbazının uygulamadan istedikleri (AppController sağlar).
protocol SettingsHost: AnyObject {
    var robotVisible: Bool { get set }
    var robotLocked: Bool { get }
    var serverPort: UInt16 { get }
    var watcherStatus: [String: String] { get }
    func setRobotLocked(_ value: Bool)
    func setAlwaysOnTop(_ value: Bool)
    /// Ekran sabitleme: 0 otomatik, 1, 2…: o ekran
    func setPinnedScreen(_ n: Int)
    func setRobotScale(_ value: Double)
    func followSettingChanged()
    func setWatchApps(_ value: Bool)
    /// quiet: bilgi pencerelerini gösterme (sihirbazda)
    func setHook(_ target: HookTarget, on: Bool, quiet: Bool)
    func setNarrator(on: Bool)
    func setUsageLine(on: Bool)
    func setShield(_ on: Bool)
    func focusChanged()
    func showClaudeBarHelp()
    func showSummary()
    func settingsChanged()
}

/// Ayarlar ve sihirbaz için canlı durum: pencere açıkken saniyede bir yenilenir
/// (izin verildi mi, hook bağlı mı, bildirim izni…).
final class SettingsModel: ObservableObject {
    weak var host: SettingsHost?
    @Published private(set) var revision = 0
    private var timer: Timer?

    init(host: SettingsHost) {
        self.host = host
    }

    func startRefreshing() {
        guard timer == nil else { return }
        Notifier.shared.refreshStatus()
        let t = Timer(timeInterval: 1, repeats: true) { [weak self] _ in
            Notifier.shared.refreshStatus()
            self?.revision += 1
        }
        RunLoop.main.add(t, forMode: .common)
        timer = t
    }

    func stopRefreshing() {
        timer?.invalidate()
        timer = nil
    }

    func changed() {
        revision += 1
        host?.settingsChanged()
    }

    /// Preferences'a bağlı bir anahtar; değişince menü de yenilenir.
    func toggle(_ get: @escaping () -> Bool, _ set: @escaping (Bool) -> Void) -> Binding<Bool> {
        Binding(get: get, set: { [weak self] value in
            set(value)
            self?.changed()
        })
    }
}

// MARK: - Ayarlar

struct SettingsView: View {
    @ObservedObject var model: SettingsModel

    @State private var page = 0
    /// Kenar çubuğundaki arama: ayarın adını yaz, bulunduğu sayfaya git
    @State private var query = ""

    /// Kenar çubuğundaki sayfalar (Windows'taki ayarlarla aynı sıra; yeni macOS'ta sekmeler "»" içine saklanıyordu)
    private var pages: [(title: String, icon: String)] {
        [(loc("Genel", "General"), "gearshape"),
         (loc("Bildirimler", "Notifications"), "bell"),
         (loc("Ses", "Sound"), "speaker.wave.2"),
         (loc("Odak ve özet", "Focus & summary"), "moon"),
         (loc("Bağlantılar", "Connections"), "link"),
         (loc("Sağ tık menüsü", "Right-click menu"), "filemenu.and.selection")]
    }

    var body: some View {
        HStack(spacing: 0) {
            VStack(alignment: .leading, spacing: 2) {
                TextField(loc("Ayarlarda ara", "Search settings"), text: $query)
                    .textFieldStyle(.roundedBorder)
                    .padding(.bottom, 6)
                if !query.trimmingCharacters(in: .whitespaces).isEmpty {
                    let hits = SettingsIndex.search(query)
                    if hits.isEmpty {
                        Text(loc("Bulunamadı", "Nothing found")).font(.caption).foregroundColor(.secondary).padding(.leading, 10)
                    }
                    ForEach(Array(hits.enumerated()), id: \.offset) { _, hit in
                        Button {
                            page = hit.page
                            query = ""
                        } label: {
                            VStack(alignment: .leading, spacing: 1) {
                                Text(hit.title).font(.system(size: 12)).lineLimit(2)
                                Text(pages[hit.page].title).font(.caption2).foregroundColor(.secondary)
                            }
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.vertical, 3)
                            .padding(.horizontal, 10)
                            .contentShape(Rectangle())
                        }
                        .buttonStyle(.plain)
                    }
                    Divider().padding(.vertical, 4)
                }
                ForEach(Array(pages.enumerated()), id: \.offset) { i, p in
                    Button {
                        page = i
                    } label: {
                        Label(p.title, systemImage: p.icon)
                            .frame(maxWidth: .infinity, alignment: .leading)
                            .padding(.vertical, 6)
                            .padding(.horizontal, 10)
                            .foregroundColor(page == i ? .white : .primary)
                            .background(RoundedRectangle(cornerRadius: 7).fill(page == i ? Color.accentColor : Color.clear))
                            .contentShape(Rectangle())
                    }
                    .buttonStyle(.plain)
                }
                Spacer()
                Text("\(AppInfo.name) \(Updater.shared.currentVersion)").font(.caption).foregroundColor(.secondary).padding(.leading, 10)
            }
            .padding(12)
            .frame(width: 190)
            Divider()
            Group {
                switch page {
                case 1: notifications
                case 2: sound
                case 3: focus
                case 4: connections
                case 5: menuPage
                default: general
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
        }
        .frame(width: 720, height: 520)
        .id(model.revision >= 0 ? Language.current.rawValue : "")   // dil değişince yeniden çiz
    }

    // MARK: Sağ tık menüsü

    private var menuPage: some View {
        ScrollView {
            VStack(alignment: .leading, spacing: 10) {
                Text(loc("Satırları ve çizgileri sürükleyip sırala. İşaretini kaldırdıkların Diğer'in içine gider; hiçbiri kaybolmaz.",
                         "Drag rows and lines to reorder them. Unchecked items move under More; nothing disappears."))
                    .font(.callout).foregroundColor(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
                MenuEditor(model: model, listHeight: 300)
            }
            .padding(20)
        }
    }

    // MARK: Genel

    private var general: some View {
        Form {
            Section {
                Picker(loc("Dil", "Language"), selection: Binding(get: { Language.current }, set: { lang in
                    Language.set(lang)
                    model.changed()
                })) {
                    ForEach(Language.allCases, id: \.self) { Text($0.displayName).tag($0) }
                }
                Picker(loc("Robot boyutu", "Robot size"), selection: Binding(get: { Preferences.robotScale }, set: { value in
                    model.host?.setRobotScale(value)
                    model.changed()
                })) {
                    ForEach(Layout.scaleOptions, id: \.0) { option in
                        Text(loc(option.1, option.2) + " (%\(Int(option.0 * 100)))").tag(option.0)
                    }
                }
                Toggle(loc("Mac açılınca başlasın", "Open at login"),
                       isOn: model.toggle({ LaunchAtLogin.isEnabled || LaunchAtLogin.needsApproval }, { LaunchAtLogin.set($0) }))
                if LaunchAtLogin.needsApproval {
                    HStack {
                        Text(loc("macOS onayını bekliyor: Giriş Öğeleri'nde TelepAIth'i aç.", "Waiting for macOS approval: turn on TelepAIth in Login Items."))
                            .font(.caption).foregroundColor(.secondary)
                        Button(loc("Giriş Öğeleri", "Login Items")) { LaunchAtLogin.openSystemSettings() }
                    }
                    .padding(.leading, 16)
                }
                Toggle(loc("Robotu göster", "Show the robot"), isOn: model.toggle({ model.host?.robotVisible ?? true },
                                                                                  { model.host?.robotVisible = $0 }))
                Toggle(loc("Her zaman üstte", "Always on top"), isOn: model.toggle({ Preferences.alwaysOnTop },
                                                                                  { model.host?.setAlwaysOnTop($0) }))
                if NSScreen.screens.count > 1 || (RobotAvatar.pinnedNumber != 0 && !NSScreen.screens.isEmpty) {
                    // Ekran sabitleme: robot yalnızca seçilen ekranda durur, başka ekrandaki sohbetin peşinden gitmez;
                    // ekranlar yeniden dizilse, ana ekran değişse, söküp takılsa da aynı ekranı bulur
                    Picker(loc("Ekran", "Display"), selection: Binding(get: { RobotAvatar.pinnedNumber }, set: { value in
                        guard value >= 0 else { return }
                        model.host?.setPinnedScreen(value)
                        model.changed()
                    })) {
                        Text(loc("Otomatik (sohbet hangi ekrandaysa)", "Automatic (wherever the chat is)")).tag(0)
                        ForEach(1...NSScreen.screens.count, id: \.self) { n in
                            Text(RobotAvatar.screenTitle(n)).tag(n)
                        }
                        if RobotAvatar.pinnedNumber == -1 {
                            Text(RobotAvatar.missingTitle).tag(-1)
                        }
                    }
                    .frame(maxWidth: 380)
                }
                Toggle(loc("Kilitli (yerinde kalsın, AI pencerelerine gitmesin)", "Locked (stay put, don't follow AI windows)"),
                       isOn: model.toggle({ model.host?.robotLocked ?? false }, { model.host?.setRobotLocked($0) }))
                Toggle(loc("Claude/ChatGPT'ye geçince o pencerenin köşesine gitsin", "Fly to the Claude/ChatGPT window corner"),
                       isOn: model.toggle({ Preferences.followAppWindow }, { value in
                           Preferences.followAppWindow = value
                           model.host?.followSettingChanged()
                       }))
                VStack(alignment: .leading, spacing: 2) {
                    Toggle(loc("Güncellemeleri otomatik kur", "Install updates automatically"),
                           isOn: model.toggle({ Preferences.autoUpdate }, { Preferences.autoUpdate = $0 }))
                    Text(loc("Yeni sürüm çıkınca, hiçbir sohbet çalışmıyor ya da seni beklemiyorken kendini günceller ve neyin yeni olduğunu söyler.",
                             "When a new version is out, it updates itself while no chat is working or waiting for you, then tells you what's new."))
                        .font(.caption).foregroundColor(.secondary)
                }
            }
            Section(header: Text(loc("Balon ve sohbetler", "Bubble & chats"))) {
                Toggle(loc("Robota bırakılan dosyayı sohbete ekle", "Add files dropped on the robot to the chat"),
                       isOn: model.toggle({ Preferences.dropToChat }, { Preferences.dropToChat = $0 }))
                Toggle(loc("Düzenlemelerde satır sayısını göster (+12 −3)", "Show line counts for edits (+12 −3)"),
                       isOn: model.toggle({ Preferences.diffCounts }, { Preferences.diffCounts = $0 }))
                Toggle(loc("Aynı anda çalışan oturumları minik kafalarla göster", "Show other running sessions as mini heads"),
                       isOn: model.toggle({ Preferences.miniHeads }, { Preferences.miniHeads = $0 }))
                Toggle(loc("Eyleme göre emojiler", "Emojis for each action"),
                       isOn: model.toggle({ Preferences.emojiEnabled }, { Preferences.emojiEnabled = $0 }))
                Toggle(loc("Boştayken ara sıra laf atsın", "Idle chatter"),
                       isOn: model.toggle({ Preferences.idleChatter }, { Preferences.idleChatter = $0 }))
            }
        }
        .formStyle(.grouped)
    }

    // MARK: Ses

    private var sound: some View {
        Form {
            Section {
                Toggle(loc("Sessize al (hiçbir şey ses çıkarmaz, bildirimler sessiz gelir)", "Mute (nothing makes a sound, notifications arrive silently)"),
                       isOn: model.toggle({ Preferences.muted }, { Preferences.muted = $0 }))
            }
            Section(loc("Neye ses çıksın", "What makes a sound")) {
                ForEach(Preferences.soundKinds) { k in
                    Toggle(isOn: model.toggle({ Preferences.sound(k.id) }, { Preferences.setSound(k.id, $0) })) {
                        VStack(alignment: .leading, spacing: 2) {
                            Text(k.title)
                            Text(k.detail).font(.caption).foregroundColor(.secondary)
                        }
                    }
                }
                Text(Preferences.muted
                     ? loc("Sessize alındığı için şu an hiçbiri çalmaz.", "Muted, so none of these play right now.")
                     : loc("Kapattıkların bildirim olarak yine gelir, sadece sessiz gelir.", "The ones you turn off still notify, just silently."))
                    .font(.callout).foregroundColor(.secondary)
            }
            Section(loc("Ses türleri", "Kinds of sound")) {
                Toggle(loc("Robotun kısa sesleri (bitince, beklerken, hata verince)", "Robot's short sounds (done, waiting, errors)"),
                       isOn: model.toggle({ Preferences.sounds }, { Preferences.sounds = $0 }))
                Toggle(loc("Önemli anları sesli söylesin", "Say important moments out loud"),
                       isOn: model.toggle({ Preferences.speak }, { value in
                           Preferences.speak = value
                           if value { Speech.say(loc("Merhaba, ben TelepAIth.", "Hi, I'm TelepAIth.")) }
                       }))
            }
        }
        .formStyle(.grouped)
    }

    // MARK: Bildirimler

    private var notifications: some View {
        let status = Notifier.shared.status
        return Form {
            Section {
                Text(loc("Robot önemli anları balonunda söyler ve kısa bir ses çalar; hangi anlarda ses çıkacağını Ses sekmesinden seçersin. Biten sohbetler için bildirim gelmez.",
                         "The robot says important moments in its bubble and plays a short sound; pick which moments make a sound in the Sound tab. Finished chats don't notify."))
                    .font(.callout).foregroundColor(.secondary)
                Toggle(loc("Uzun süre onay beklerse ısrar etsin (sallansın, 2 dk sonra hatırlatsın)",
                           "Nag when it waits a long time for approval (wiggle, remind after 2 min)"),
                       isOn: model.toggle({ Preferences.waitReminders }, { Preferences.waitReminders = $0 }))
            }
            Section(header: Text(loc("macOS bildirimleri", "macOS notifications"))) {
                Toggle(loc("Seni bekleyenler ve hatalar macOS bildirimi olarak da gelsin", "Also send waiting and errors as macOS notifications"),
                       isOn: model.toggle({ Preferences.notificationsEnabled }, { value in
                           Preferences.notificationsEnabled = value
                           if value && Notifier.shared.status == .notDetermined { Notifier.shared.requestPermission { _ in model.changed() } }
                       }))
                Text(loc("Robot başka bir masaüstündeyken ya da gizliyken işe yarar. Kapalıyken her şeyi robot söyler.",
                         "Useful when the robot is on another desktop or hidden. When off, the robot tells you everything."))
                    .font(.caption).foregroundColor(.secondary)
                if Preferences.notificationsEnabled {
                    HStack {
                        Text(loc("macOS izni", "macOS permission"))
                        Spacer()
                        Circle().fill(status == .authorized ? Color.green : (status == .denied ? Color.red : Color.orange))
                            .frame(width: 8, height: 8)
                        Text(status.text).foregroundColor(.secondary)
                    }
                    if status == .denied {
                        Text(loc("Bildirimler macOS'ta kapalı. Sistem Ayarları → Bildirimler → TelepAIth'te \"Bildirimlere izin ver\"i aç.",
                                 "Notifications are turned off in macOS. Turn on \"Allow notifications\" in System Settings → Notifications → TelepAIth."))
                            .font(.callout).foregroundColor(.secondary)
                    }
                    HStack {
                        if status == .notDetermined {
                            Button(loc("İzin iste", "Ask for permission")) { Notifier.shared.requestPermission { _ in model.changed() } }
                        }
                        Button(loc("Sistem Ayarları'nı aç", "Open System Settings")) { Notifier.openSettings() }
                        Spacer()
                        Button(loc("Test bildirimi gönder", "Send a test notification")) { Notifier.shared.sendTest() }
                    }
                    Toggle(loc("O uygulamaya bakarken de bildir", "Notify even while I'm looking at that app"),
                           isOn: model.toggle({ Preferences.notifyWhenFrontmost }, { Preferences.notifyWhenFrontmost = $0 }))
                    if let error = Notifier.shared.lastError {
                        Text(loc("Son hata: ", "Last error: ") + error).font(.caption).foregroundColor(.secondary)
                    }
                }
            }
            Section {
                Text(loc("Robotun balonuna ya da bildirime tıklayınca o sohbete gidersin (Claude, ChatGPT ya da terminal).",
                         "Click the robot's bubble or a notification to jump to that chat (Claude, ChatGPT or your terminal)."))
                    .font(.callout).foregroundColor(.secondary)
            }
        }
        .formStyle(.grouped)
    }

    // MARK: Odak ve özet

    private var focus: some View {
        Form {
            Section {
                HStack {
                    Text(loc("Odak modu", "Focus mode"))
                    Spacer()
                    Text(FocusMode.statusText).foregroundColor(.secondary)
                }
                HStack {
                    Button(loc("1 saat", "1 hour")) { FocusMode.turnOn(for: 3600); after() }
                    Button(loc("Kapatana kadar", "Until I turn it off")) { FocusMode.turnOn(for: nil); after() }
                    Button(loc("Kapat", "Turn off")) { FocusMode.turnOff(); after() }.disabled(!FocusMode.manualActive)
                }
                Toggle(loc("Toplantıdayken kendiliğinden aç (Zoom/Teams öndeyken ya da mikrofon kullanımdayken)",
                           "Turn on automatically in meetings (Zoom/Teams in front, or microphone in use)"),
                       isOn: model.toggle({ Preferences.autoFocusInMeetings }, { value in
                           Preferences.autoFocusInMeetings = value
                           model.host?.focusChanged()
                       }))
                Text(loc("Odak modunda robot soluk durur ve susar; sadece seni bekleyen şeyleri ve hataları söyler.",
                         "In focus mode the robot dims and stays quiet; it only tells you what needs you, and errors."))
                    .font(.callout).foregroundColor(.secondary)
            }
            Section {
                Toggle(loc("Akşam günün özetini söylesin", "Tell me a summary of the day in the evening"),
                       isOn: model.toggle({ Preferences.dailySummary }, { Preferences.dailySummary = $0 }))
                Picker(loc("Saat", "Time"), selection: Binding(get: { Preferences.dailySummaryHour }, set: { value in
                    Preferences.dailySummaryHour = value
                    model.changed()
                })) {
                    ForEach(15..<23, id: \.self) { Text(String(format: "%02d:00", $0)).tag($0) }
                }
                .disabled(!Preferences.dailySummary)
                Button(loc("Bugünün özetini şimdi göster", "Show today's summary now")) { model.host?.showSummary() }
            }
            Section {
                Toggle(loc("Pazartesi sabahı haftanın özeti", "Weekly recap on Monday morning"),
                       isOn: model.toggle({ Preferences.weeklyRecap }, { Preferences.weeklyRecap = $0 }))
            }
        }
        .formStyle(.grouped)
    }

    private func after() {
        model.host?.focusChanged()
        model.changed()
    }

    // MARK: Bağlantılar

    private var connections: some View {
        Form {
            Section(header: Text(loc("Masaüstü uygulamaları", "Desktop apps"))) {
                Toggle(loc("Claude ve ChatGPT uygulamalarını izle", "Watch the Claude and ChatGPT apps"),
                       isOn: model.toggle({ Preferences.watchApps }, { model.host?.setWatchApps($0) }))
                if Preferences.watchApps {
                    if AppWatcher.isTrusted {
                        let status = model.host?.watcherStatus ?? [:]
                        if status.isEmpty {
                            Text(loc("Claude ya da ChatGPT açık değil.", "Claude or ChatGPT isn't open."))
                                .foregroundColor(.secondary)
                        }
                        ForEach(status.sorted(by: { $0.key < $1.key }), id: \.key) { item in
                            HStack { Text(item.key); Spacer(); Text(item.value).foregroundColor(.secondary) }
                        }
                    } else {
                        HStack {
                            Text("⚠︎ " + loc("Erişilebilirlik izni gerekli", "Accessibility permission needed"))
                            Spacer()
                            Button(loc("Ayarları aç", "Open Settings")) {
                                AppWatcher.requestTrust()
                                AppWatcher.openAccessibilitySettings()
                            }
                            Button(loc("Sıfırla", "Reset")) { AppWatcher.resetAndRequestTrust() }
                        }
                    }
                }
            }
            Section(header: Text(loc("Kodlama ajanları", "Coding agents"))) {
                Toggle("Claude Code", isOn: model.toggle({ HookInstaller.isInstalled(.claude) },
                                                         { model.host?.setHook(.claude, on: $0, quiet: false) }))
                if HookInstaller.isInstalled(.claude) {
                    Toggle(loc("Kalkan: tehlikeli komutlarda onay iste", "Shield: ask before risky commands"),
                           isOn: model.toggle({ Preferences.shield }, { model.host?.setShield($0) }))
                        .padding(.leading, 16)
                    Toggle(loc("Robottan onay ver (balonda İzin ver / Reddet)", "Approve from the robot (Allow / Deny in the bubble)"),
                           isOn: model.toggle({ Preferences.approveFromRobot }, { Preferences.approveFromRobot = $0 }))
                        .padding(.leading, 16)
                        .help(loc("Terminale bakıyorsan soru terminalde sorulur.", "If you're looking at the terminal, it asks there."))
                }
                Toggle("Codex", isOn: model.toggle({ HookInstaller.isInstalled(.codex) },
                                                   { model.host?.setHook(.codex, on: $0, quiet: false) }))
                Toggle(loc("Kullanım sınırları (robotun altında iki halka)", "Usage limits (two rings under the robot)"),
                       isOn: model.toggle({ UsageLine.isConnected }, { model.host?.setUsageLine(on: $0) }))
                    .help(loc("Oturum ve haftalık limit; %80'de, %95'te ve yenilenince haber verir. Claude Code'un durum satırını kullanır, seninki görünmeye devam eder.",
                              "Session and weekly limits; tells you at 80%, 95% and when they reset. Uses Claude Code's status line; yours keeps showing."))
                if UsageLine.isConnected {
                    Toggle(loc("Sohbet listesinde oturum ve hafta satırı", "Session and week lines in the chat list"),
                           isOn: model.toggle({ Preferences.usageInList }, { Preferences.usageInList = $0 }))
                        .padding(.leading, 16)
                }
                Toggle(loc("Akıllı uyarılar: takıldı, aynı dosya, CI, commit", "Smart alerts: stuck, same file, CI, commit"),
                       isOn: model.toggle({ Preferences.insights }, { Preferences.insights = $0 }))
                    .help(loc("Aynı adımda takılınca, iki sohbet aynı dosyayı düzenleyince, push'tan sonra CI bitince, uzun süre commit'lenmemiş iş kalınca söyler.",
                              "Tells you when a chat is stuck on the same step, two chats edit one file, CI finishes after a push, or work stays uncommitted for long."))
            }
            Section(header: Text(loc("Ekstralar", "Extras"))) {
                Toggle(loc("Anlatıcı (Claude ne yaptığını kendisi söylesin)", "Narrator (Claude tells it in its own words)"),
                       isOn: model.toggle({ NarratorInstaller.isInstalled() }, { model.host?.setNarrator(on: $0) }))
                HStack {
                    Text(loc("ClaudeBar kota uyarıları", "ClaudeBar quota alerts"))
                    Spacer()
                    Button(loc("Nasıl bağlanır?", "How to connect")) { model.host?.showClaudeBarHelp() }
                }
            }
        }
        .formStyle(.grouped)
    }
}

final class SettingsWindow: NSObject, NSWindowDelegate {
    static let shared = SettingsWindow()
    private var window: NSWindow?
    private var model: SettingsModel?

    func show(host: SettingsHost) {
        if window == nil {
            let model = SettingsModel(host: host)
            let w = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 720, height: 520),
                             styleMask: [.titled, .closable, .miniaturizable],
                             backing: .buffered, defer: false)
            w.isReleasedWhenClosed = false
            w.contentView = NSHostingView(rootView: SettingsView(model: model))
            w.delegate = self
            w.center()
            window = w
            self.model = model
        }
        window?.title = AppInfo.name + " — " + loc("Ayarlar", "Settings")
        model?.startRefreshing()
        NSApp.activate(ignoringOtherApps: true)
        window?.makeKeyAndOrderFront(nil)
    }

    func windowWillClose(_ notification: Notification) {
        model?.stopRefreshing()
    }
}

// MARK: - İlk açılış sihirbazı

struct OnboardingView: View {
    @State private var launchAtLogin = LaunchAtLogin.isEnabled || LaunchAtLogin.needsApproval
    @ObservedObject var model: SettingsModel
    let onFinish: () -> Void
    @State private var step = 0

    private let steps = 9

    var body: some View {
        VStack(spacing: 0) {
            // Üstte ilerleme: ince çubuk, "Adım 3 / 9" ve Atla
            VStack(spacing: 6) {
                GeometryReader { g in
                    ZStack(alignment: .leading) {
                        Capsule().fill(Color.secondary.opacity(0.18))
                        Capsule().fill(Color.accentColor)
                            .frame(width: g.size.width * CGFloat(step + 1) / CGFloat(steps))
                            .animation(.easeOut(duration: 0.25), value: step)
                    }
                }
                .frame(height: 4)
                HStack {
                    Text(loc("Adım \(step + 1) / \(steps)", "Step \(step + 1) of \(steps)"))
                        .font(.caption).foregroundColor(.secondary)
                    Spacer()
                    if step < steps - 1 {
                        Button(loc("Atla", "Skip")) { onFinish() }
                            .buttonStyle(.plain).font(.caption).foregroundColor(.secondary)
                    }
                }
            }
            .padding(.horizontal, 28)
            .padding(.top, 14)

            Group {
                switch step {
                case 0: welcome
                case 1: notificationsStep
                case 2: accessibilityStep
                case 3: connectionsStep
                case 4: lookStep
                case 5: menuStep
                case 6: roomStep
                case 7: shortcutsStep
                default: doneStep
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity, alignment: .topLeading)
            .padding(.horizontal, 28)
            .padding(.top, 14)
            .padding(.bottom, 20)

            Divider()
            HStack {
                // Noktalar: hangi adımda olduğun; tıklayınca o adıma gider
                HStack(spacing: 6) {
                    ForEach(0..<steps, id: \.self) { i in
                        Circle().fill(i == step ? Color.accentColor : Color.secondary.opacity(0.3))
                            .frame(width: i == step ? 9 : 7, height: i == step ? 9 : 7)
                            .contentShape(Rectangle().inset(by: -3))
                            .onTapGesture { step = i }
                    }
                }
                Spacer()
                if step > 0 && step < steps - 1 {
                    Button(loc("Geri", "Back")) { step -= 1 }
                }
                if step < steps - 1 {
                    Button(step == 0 ? loc("Başlayalım", "Let's go") : loc("İleri", "Next")) { step += 1 }
                        .keyboardShortcut(.defaultAction)
                } else {
                    Button(loc("Bitir", "Finish")) { onFinish() }
                        .keyboardShortcut(.defaultAction)
                }
            }
            .padding(16)
        }
        .frame(width: 600, height: 560)
    }

    /// Robotunu ayarla: boyut, efekt, davranış. Her değişiklik ekrandaki robotta anında görünür.
    private var lookStep: some View {
        VStack(alignment: .leading, spacing: 11) {
            title(loc("Robotunu ayarla 🎛️", "Tune your robot 🎛️"))
            para(loc("Burada değiştirdiğin her şey ekrandaki robotta anında görünür. Dene, beğenmezsen geri al.",
                     "Everything you change here shows on the robot right away. Try things; undo what you don't like."))
            Picker(loc("Boyut", "Size"), selection: Binding(get: { Preferences.robotScale }, set: { value in
                model.host?.setRobotScale(value)
                model.changed()
            })) {
                ForEach(Layout.scaleOptions, id: \.0) { option in Text(loc(option.1, option.2)).tag(option.0) }
            }
            .pickerStyle(.segmented)
            .padding(.top, 4)
            Picker(loc("Efekt", "Effect"), selection: Binding(get: { Effects.selected ?? "off" }, set: { value in
                Preferences.costume = value
                model.changed()
            })) {
                Text(loc("Kapalı", "Off")).tag("off")
                ForEach(Effects.all) { fx in Text(fx.name).tag(fx.id) }
            }
            .frame(maxWidth: 320)
            Divider().padding(.vertical, 2)
            Toggle(loc("Her zaman üstte: diğer pencereler robotu örtmesin", "Always on top: other windows won't cover the robot"),
                   isOn: model.toggle({ Preferences.alwaysOnTop }, { model.host?.setAlwaysOnTop($0) }))
            Toggle(loc("Kilitli: yerinde kalsın, Claude ve ChatGPT pencerelerinin peşinden gitmesin", "Locked: stay put, don't follow the Claude and ChatGPT windows"),
                   isOn: model.toggle({ model.host?.robotLocked ?? false }, { model.host?.setRobotLocked($0) }))
            Toggle(loc("Minik kafalar: aynı anda çalışan diğer sohbetler robotun yanında görünsün", "Mini heads: show other running chats next to the robot"),
                   isOn: model.toggle({ Preferences.miniHeads }, { Preferences.miniHeads = $0 }))
            Toggle(loc("Boştayken arada bir laf atsın", "Say little things when idle"),
                   isOn: model.toggle({ Preferences.idleChatter }, { Preferences.idleChatter = $0 }))
            Spacer(minLength: 0)
            para(loc("Hepsi sonra Ayarlar → Genel'de; kıyafet ve efektlerin tamamı Robotun Odası'nda.",
                     "All of this is in Settings → General later; every outfit and effect is in the Robot's Room."))
                .font(.callout)
        }
    }

    /// Sağ tık menüsünü burada kur: solda satırları aç kapa, sağda menünün alacağı hâl
    private var menuStep: some View {
        let layout = RobotMenu.current()
        return VStack(alignment: .leading, spacing: 9) {
            title(loc("Sağ tık menüsü 🖱️", "Right-click menu 🖱️"))
            para(loc("Robota sağ tıklayınca açılan menüyü sen kurarsın. Açık olanlar ana menüde, kapalılar \"Diğer\" altında durur. Aç kapa, sağda nasıl göründüğüne bak; sonra robota sağ tıklayıp dene.",
                     "You build the menu that opens when you right-click the robot. Rows that are on sit in the main menu, the rest go under \"More\". Flip them, watch the preview on the right, then right-click the robot to try it."))
            HStack(alignment: .top, spacing: 18) {
                ScrollView {
                    VStack(alignment: .leading, spacing: 6) {
                        ForEach(RobotMenu.all.filter { $0.id != RobotMenu.settingsID }, id: \.id) { item in
                            Toggle(item.emoji + "  " + item.title,
                                   isOn: model.toggle({ RobotMenu.current().main.contains(item.id) }, { RobotMenu.setShown(item.id, $0) }))
                        }
                    }
                    .frame(maxWidth: .infinity, alignment: .leading)
                    .padding(.trailing, 6)
                }
                menuPreview(layout)
            }
            .padding(.top, 2)
            HStack(spacing: 10) {
                Button(loc("Varsayılana dön", "Reset to default")) {
                    RobotMenu.reset()
                    model.changed()
                }
                Text(loc("Sırayı ve çizgileri sonra Ayarlar → Sağ tık menüsü'nde sürükleyerek değiştirirsin.",
                         "Change the order and dividers later by dragging in Settings → Right-click menu."))
                    .font(.callout).foregroundColor(.secondary).fixedSize(horizontal: false, vertical: true)
            }
        }
    }

    /// Menünün o anki hâli (gerçek menü gibi: çizgiler, Diğer, Ayarlar, Kapat)
    private func menuPreview(_ layout: (main: [String], more: [String])) -> some View {
        let rows = RobotMenu.normalize(layout.main)
        return VStack(alignment: .leading, spacing: 4) {
            ForEach(Array(rows.enumerated()), id: \.offset) { entry in
                if entry.element == RobotMenu.separator {
                    Divider()
                } else if let info = RobotMenu.find(entry.element) {
                    Text(info.emoji + "  " + menuTitle(info.title)).font(.system(size: 12)).lineLimit(1)
                }
            }
            if !layout.more.isEmpty {
                HStack {
                    Text("🧰  " + menuTitle(loc("Diğer", "More"))).font(.system(size: 12))
                    Spacer()
                    Image(systemName: "chevron.right").font(.system(size: 9, weight: .semibold)).foregroundColor(.secondary)
                }
            }
            Divider()
            Text("🚪  " + menuTitle(loc("TelepAIth'i kapat", "Quit TelepAIth"))).font(.system(size: 12))
        }
        .padding(11)
        .frame(width: 232, alignment: .leading)
        .background(RoundedRectangle(cornerRadius: 10).fill(Color(nsColor: .controlBackgroundColor))
            .shadow(color: Color.black.opacity(0.22), radius: 9, x: 0, y: 3))
        .overlay(RoundedRectangle(cornerRadius: 10).stroke(Color.secondary.opacity(0.25)))
        .animation(.easeOut(duration: 0.18), value: rows)
    }

    private func title(_ text: String) -> some View {
        Text(text).font(.system(size: 22, weight: .bold)).padding(.bottom, 6)
    }

    private func para(_ text: String) -> some View {
        Text(text).font(.body).foregroundColor(.secondary).fixedSize(horizontal: false, vertical: true)
    }

    private func statusRow(_ ok: Bool, _ okText: String, _ badText: String) -> some View {
        HStack(spacing: 8) {
            Image(systemName: ok ? "checkmark.circle.fill" : "exclamationmark.circle.fill")
                .foregroundColor(ok ? .green : .orange)
            Text(ok ? okText : badText).font(.headline)
        }
        .padding(.vertical, 10)
    }

    private var welcome: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 16) {
                Image(nsImage: NSApp.applicationIconImage).resizable().frame(width: 72, height: 72)
                VStack(alignment: .leading, spacing: 4) {
                    title(loc("TelepAIth'e hoş geldin", "Welcome to TelepAIth"))
                    para(loc("Claude ve GPT o an ne yapıyorsa ekranının köşesindeki robot söyler.",
                             "A little robot in your screen corner tells you what Claude and GPT are doing."))
                }
            }
            para(loc("Birkaç adımda izinleri ve bağlantıları kuralım, robotu ve sağ tık menüsünü sana göre ayarlayalım. Hepsini sonra Ayarlar'dan değiştirebilirsin.",
                     "In a few steps we'll set up permissions and connections, then tune the robot and its right-click menu for you. You can change all of it later in Settings."))
                .padding(.top, 8)
            VStack(alignment: .leading, spacing: 9) {
                tip("bell.badge", loc("Bildirimler ve ses: iş bitince ya da seni bekleyince haber", "Notifications and sound: hear when a task finishes or needs you"))
                tip("link", loc("Bağlantılar: Claude, ChatGPT, Claude Code ve Codex", "Connections: Claude, ChatGPT, Claude Code and Codex"))
                tip("slider.horizontal.3", loc("Robotunu ayarla: boyut, efekt, davranış", "Tune your robot: size, effect, behaviour"))
                tip("contextualmenu.and.cursorarrow", loc("Sağ tık menüsünü kendin kur", "Build your own right-click menu"))
                tip("tshirt", loc("Robotun odası ve kısayollar", "The robot's room and shortcuts"))
            }
            .padding(.top, 10)
        }
    }

    private var notificationsStep: some View {
        let status = Notifier.shared.status
        return VStack(alignment: .leading, spacing: 10) {
            title(loc("Bildirimler ve ses 🔔", "Notifications & sound 🔔"))
            para(loc("Bir iş bitince, AI seni beklerken ya da hata verince robot balonunda söyler ve kısa bir ses çalar. Hangi anlarda ses çıkacağını sonra Ayarlar → Ses'ten tek tek seçebilirsin.",
                     "When a task finishes, the AI needs you or something fails, the robot says it in its bubble and plays a short sound. Later you can pick each moment in Settings → Sound."))
            Toggle(loc("Robotun kısa sesleri", "Robot's short sounds"),
                   isOn: model.toggle({ Preferences.sounds }, { Preferences.sounds = $0 }))
                .padding(.top, 4)
            Toggle(loc("Önemli anları sesli söylesin", "Say important moments out loud"),
                   isOn: model.toggle({ Preferences.speak }, { value in
                       Preferences.speak = value
                       if value { Speech.say(loc("Merhaba, ben TelepAIth.", "Hi, I'm TelepAIth.")) }
                   }))
            Toggle(loc("Seni bekleyenler ve hatalar macOS bildirimi olarak da gelsin", "Also send waiting and errors as macOS notifications"),
                   isOn: model.toggle({ Preferences.notificationsEnabled }, { value in
                       Preferences.notificationsEnabled = value
                       if value && Notifier.shared.status == .notDetermined { Notifier.shared.requestPermission { _ in model.changed() } }
                   }))
            if Preferences.notificationsEnabled && status == .denied {
                HStack {
                    Text(loc("Bildirimler macOS'ta kapalı", "Notifications are off in macOS")).font(.callout).foregroundColor(.secondary)
                    Button(loc("Sistem Ayarları'nı aç", "Open System Settings")) { Notifier.openSettings() }
                }
            }
        }
    }

    /// Yeni kısayollar: dosya bırak, yeni sohbet, ekran görüntüsü, odak turu, haftalık özet, satır sayısı, otomatik güncelleme
    private var shortcutsStep: some View {
        VStack(alignment: .leading, spacing: 12) {
            title(loc("Kısayollar ✨", "Shortcuts ✨"))
            para(loc("Robot sadece izlemiyor, işini de kolaylaştırıyor:", "The robot doesn't just watch, it saves you steps too:"))
            VStack(alignment: .leading, spacing: 10) {
                tip("doc.badge.plus", loc("Bir dosyayı robota sürükle bırak: o sohbete eklenir. Listedeki bir satıra bırakırsan o sohbete.",
                                          "Drop a file on the robot and it's added to the chat. Drop it on a row in the list for that chat."))
                tip("plus.bubble", loc("Sağ tık → Yeni sohbet: Claude, ChatGPT ya da son klasörde Claude Code.",
                                       "Right-click → New chat: Claude, ChatGPT, or Claude Code in the last folder."))
                tip("camera.viewfinder", loc("Sağ tık → Ekran görüntüsünü sohbete gönder: seçtiğin alan sohbete yapıştırılır.",
                                             "Right-click → Send a screenshot: the area you select is pasted into the chat."))
                tip("timer", loc("Sağ tık → Odak turu: 25 dakika çalış, 5 dakika mola; başında ve sonunda haber veririm.",
                                 "Right-click → Focus round: 25 minutes of work, a 5-minute break; I tell you when each starts and ends."))
                tip("calendar", loc("Pazartesi sabahı geçen haftanın özeti; Claude Code düzenlerken satır sayısı (+12 −3).",
                                    "A weekly recap on Monday morning; line counts while Claude Code edits (+12 −3)."))
                tip("arrow.down.circle", loc("İstersen güncellemeleri kendim kurarım: Ayarlar → Genel → Güncellemeleri otomatik kur.",
                                             "I can install updates myself: Settings → General → Install updates automatically."))
            }
            Spacer(minLength: 0)
        }
    }

    private var roomStep: some View {
        let theme = Themes.shared.theme(for: "claude").color
        return VStack(alignment: .leading, spacing: 10) {
            title(loc("Robotun odası 🎒", "The robot's room 🎒"))
            para(loc("Sen çalıştıkça robot seviye atlar ve gardıropta yeni parçalar açılır. Robota sağ tıkla → Robotun Odası.",
                     "As you work, the robot levels up and new pieces open in the wardrobe. Right-click the robot → Robot's Room."))
            HStack(spacing: 4) {
                ForEach(["coder", "police", "king"], id: \.self) { type in
                    RoomMiniRobot(theme: theme, items: Outfits.items(of: type).filter { !$0.legendary })
                        .scaleEffect(1.25)
                        .frame(width: 110, height: 90)
                }
            }
            .frame(maxWidth: .infinity)
            VStack(alignment: .leading, spacing: 7) {
                tip("tshirt", loc("269 parça: baş, gözlük, yüz, kıyafet ve yanına. Her yuvadan istediğini giy, kendi kombinini yap.",
                                  "269 pieces for the head, eyes, face, clothes and side. Wear anything per slot and make your own combo."))
                tip("sparkles", loc("Bazı parçalar parıltılı gizli ödül; belli bir seviyede açılır.",
                                    "Some pieces are shiny secret rewards that open at a certain level."))
                tip("snowflake", loc("Efektler: 24 efektten birini seç (kar, güneş, kod yağmuru, sakura…); iş bitince ya da seni bekleyince canlanır.",
                                     "Effects: pick one of 24 (snow, sun, code rain, cherry blossoms…); it livens up when a task finishes or needs you."))
            }
        }
    }

    private var accessibilityStep: some View {
        let trusted = AppWatcher.isTrusted
        return VStack(alignment: .leading, spacing: 10) {
            title(loc("Claude ve ChatGPT uygulamaları", "The Claude and ChatGPT apps"))
            para(loc("Masaüstü uygulamalarının ne zaman çalıştığını, onay beklediğini ve bitirdiğini görebilmem için Erişilebilirlik izni gerekiyor. Ekrandan okuduklarım hiçbir yere gönderilmez.",
                     "To see when the desktop apps are working, waiting or done, I need Accessibility permission. Nothing I read from the screen leaves your Mac."))
            statusRow(trusted, loc("Erişilebilirlik izni var", "Accessibility allowed"),
                      loc("Erişilebilirlik izni yok", "No Accessibility permission"))
            if !trusted {
                para(loc("Açılan pencerede TelepAIth'i aç. Listede açık görünüyorsa kapatıp yeniden aç ya da Sıfırla'ya bas.",
                         "Turn on TelepAIth in the window that opens. If it already looks on, toggle it off and on, or press Reset."))
                HStack {
                    Button(loc("İzin ver", "Allow")) {
                        if !Preferences.watchApps { model.host?.setWatchApps(true) }
                        AppWatcher.requestTrust()
                        AppWatcher.openAccessibilitySettings()
                    }
                    Button(loc("Sıfırla", "Reset")) { AppWatcher.resetAndRequestTrust() }
                }
            }
            Toggle(loc("Claude ve ChatGPT uygulamalarını izle", "Watch the Claude and ChatGPT apps"),
                   isOn: model.toggle({ Preferences.watchApps }, { model.host?.setWatchApps($0) }))
                .padding(.top, 6)
        }
    }

    private var connectionsStep: some View {
        VStack(alignment: .leading, spacing: 10) {
            title(loc("Kodlama ajanları", "Coding agents"))
            para(loc("Terminalde Claude Code ya da Codex kullanıyorsan bağla; her adımı anında görürüm.",
                     "If you use Claude Code or Codex in the terminal, connect them and I'll see every step."))
            Toggle("Claude Code", isOn: model.toggle({ HookInstaller.isInstalled(.claude) },
                                                     { model.host?.setHook(.claude, on: $0, quiet: true) }))
                .padding(.top, 6)
            Toggle("Codex", isOn: model.toggle({ HookInstaller.isInstalled(.codex) },
                                               { model.host?.setHook(.codex, on: $0, quiet: true) }))
            para(loc("Yeni açacağın oturumlar bağlanır. Codex'te bir kere /hooks yazıp onaylaman gerekir.",
                     "New sessions connect. In Codex, type /hooks once and approve."))
                .font(.callout)
        }
    }

    private var doneStep: some View {
        VStack(alignment: .leading, spacing: 10) {
            title(loc("Hazırız 🎉", "All set 🎉"))
            VStack(alignment: .leading, spacing: 8) {
                tip("cursorarrow.rays", loc("Robotu sürükleyip bir köşeye bırak, oraya yapışır.", "Drag the robot near a corner and it snaps there."))
                tip("text.bubble", loc("Balona tıkla: o işin penceresine gidersin.", "Click the bubble to jump to that task's window."))
                tip("hand.tap", loc("Robota tıkla: son olaylar. Çift tıkla: AI uygulamasını aç.", "Click the robot for recent events. Double-click to open the AI app."))
                tip("contextualmenu.and.cursorarrow", loc("Sağ tık: seçtiğin kısayollar; menüyü Ayarlar → Sağ tık menüsü'nden değiştirebilirsin.", "Right-click: the shortcuts you picked; change the menu in Settings → Right-click menu."))
                tip("menubar.rectangle", loc("Menü çubuğundaki robot ikonu → Ayarlar.", "Menu bar robot icon → Settings."))
            }
            .padding(.top, 4)
            Toggle(loc("Mac açılınca başlasın", "Open at login"),
                   isOn: Binding(get: { launchAtLogin }, set: { value in
                       LaunchAtLogin.set(value)
                       launchAtLogin = LaunchAtLogin.isEnabled || LaunchAtLogin.needsApproval
                   }))
                .padding(.top, 8)
        }
    }

    private func tip(_ symbol: String, _ text: String) -> some View {
        HStack(alignment: .top, spacing: 10) {
            Image(systemName: symbol).frame(width: 20).foregroundColor(.accentColor)
            Text(text).fixedSize(horizontal: false, vertical: true)
        }
    }
}

final class OnboardingWindow: NSObject, NSWindowDelegate {
    static let shared = OnboardingWindow()
    private var window: NSWindow?
    private var model: SettingsModel?

    func show(host: SettingsHost) {
        if window == nil {
            let model = SettingsModel(host: host)
            let w = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 600, height: 560),
                             styleMask: [.titled, .closable],
                             backing: .buffered, defer: false)
            w.title = AppInfo.name
            w.isReleasedWhenClosed = false
            w.contentView = NSHostingView(rootView: OnboardingView(model: model, onFinish: { [weak self] in
                Preferences.onboardingDone = true
                self?.window?.close()
            }))
            w.delegate = self
            w.center()
            window = w
            self.model = model
        }
        model?.startRefreshing()
        NSApp.activate(ignoringOtherApps: true)
        window?.makeKeyAndOrderFront(nil)
    }

    func windowWillClose(_ notification: Notification) {
        model?.stopRefreshing()
        // Pencereyi kapatmak da "tamam" sayılır; sihirbaz menüden yeniden açılabilir
        Preferences.onboardingDone = true
    }
}

/// Sağ tık menüsünü düzenle: satırlar ve çizgiler sürükle-bırakla sıralanır, işaretsizler "Diğer"in içinde.
/// Her satır kendi sürükle-bırakını taşır (List'in onMove'u çizgi satırlarını taşımıyordu). Ayarlar'da ve kurulumda kullanılır.
/// (Windows'ta MenuEditor)
struct MenuEditor: View {
    @ObservedObject var model: SettingsModel
    var listHeight: CGFloat = 300
    @State private var dropTarget: Int?

    var body: some View {
        let layout = RobotMenu.current()
        return VStack(alignment: .leading, spacing: 8) {
            ScrollView {
                VStack(spacing: 2) {
                    ForEach(Array(layout.main.enumerated()), id: \.offset) { i, token in
                        row(token, index: i)
                            .padding(.horizontal, 8)
                            .padding(.vertical, 5)
                            .background(RoundedRectangle(cornerRadius: 6)
                                .fill(dropTarget == i ? Color.accentColor.opacity(0.18) : Color.primary.opacity(0.04)))
                            .overlay(RoundedRectangle(cornerRadius: 6)
                                .stroke(dropTarget == i ? Color.accentColor : Color.clear, lineWidth: 1.5))
                            .contentShape(Rectangle())
                            .onDrag { NSItemProvider(object: String(i) as NSString) }
                            .onDrop(of: [.text], delegate: RowDrop(index: i, target: $dropTarget) { from in
                                RobotMenu.moveTo(from: from, to: i)
                                model.changed()
                            })
                    }
                }
                .padding(4)
            }
            .frame(height: listHeight)
            .background(RoundedRectangle(cornerRadius: 8).stroke(Color.secondary.opacity(0.25)))
            HStack {
                Button {
                    RobotMenu.addSeparator()
                    model.changed()
                } label: { Label(loc("Çizgi ekle", "Add a line"), systemImage: "minus") }
                Spacer()
                Button(loc("Varsayılana dön", "Reset to default")) {
                    RobotMenu.reset()
                    model.changed()
                }
            }
            if !layout.more.isEmpty {
                Text(loc("Diğer'in içinde · işaretlersen menüye eklenir", "Under More · check to add to the menu"))
                    .font(.caption).foregroundColor(.secondary).padding(.top, 4)
                ForEach(layout.more, id: \.self) { id in
                    let info = RobotMenu.find(id)
                    Toggle(isOn: Binding(get: { false }, set: { value in
                        guard value else { return }
                        RobotMenu.setShown(id, true)
                        model.changed()
                    })) { Text((info?.emoji ?? "") + "  " + (info?.title ?? id)) }
                    .toggleStyle(.checkbox)
                }
            }
        }
        .id(model.revision)
    }

    /// Bir satırın üstüne bırakma: sürüklenen satırın sırasını okuyup oraya taşır
    private struct RowDrop: DropDelegate {
        let index: Int
        @Binding var target: Int?
        let move: (Int) -> Void

        func dropEntered(info: DropInfo) { target = index }
        func dropExited(info: DropInfo) { if target == index { target = nil } }
        func dropUpdated(info: DropInfo) -> DropProposal? { DropProposal(operation: .move) }
        func performDrop(info: DropInfo) -> Bool {
            target = nil
            guard let provider = info.itemProviders(for: [.text]).first else { return false }
            provider.loadObject(ofClass: NSString.self) { object, _ in
                guard let s = object as? String, let from = Int(s) else { return }
                DispatchQueue.main.async { if from != index { move(from) } }
            }
            return true
        }
    }

    @ViewBuilder
    private func row(_ token: String, index: Int) -> some View {
        HStack(spacing: 8) {
            Image(systemName: "line.3.horizontal").foregroundColor(.secondary)
            if token == RobotMenu.separator {
                Rectangle().fill(Color.secondary.opacity(0.6)).frame(height: 1)
                Text(loc("çizgi", "line")).font(.caption).foregroundColor(.secondary)
                Button {
                    RobotMenu.remove(at: index)
                    model.changed()
                } label: { Image(systemName: "xmark.circle.fill").foregroundColor(.secondary) }
                .buttonStyle(.borderless)
                .help(loc("Çizgiyi sil", "Remove line"))
            } else if token == RobotMenu.settingsID {
                Text("⚙️  " + loc("Ayarlar", "Settings"))
                Spacer()
                Text(loc("her zaman menüde", "always in the menu")).font(.caption).foregroundColor(.secondary)
            } else {
                let info = RobotMenu.find(token)
                Toggle(isOn: Binding(get: { true }, set: { value in
                    guard !value else { return }
                    RobotMenu.setShown(token, false)
                    model.changed()
                })) { Text((info?.emoji ?? "") + "  " + (info?.title ?? token)) }
                .toggleStyle(.checkbox)
                Spacer()
            }
        }
        .frame(minHeight: 22)
        .help(loc("Tutup sürükleyerek sırala", "Drag to reorder"))
    }
}
