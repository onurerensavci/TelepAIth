import AppKit
import SwiftUI

enum Corner: String, CaseIterable {
    case bottomLeft, bottomRight, topLeft, topRight
}

/// Alındaki ışık: yeşil her şey yolunda, turuncu güncelleme var, kırmızı bir şey çalışmıyor.
enum Health: Equatable {
    case ok
    case update(String)
    case broken(String)
}

/// Ekrandaki tek robot: hangi AI'ı gösterdiği, nerede durduğu, köşelere yapışma,
/// AI uygulamasının penceresine uçma.
final class RobotAvatar: ObservableObject {
    @Published private(set) var current: RobotModel
    @Published private(set) var alignLeft = false     // kafa pencerenin solunda, balon sağa uzar
    @Published private(set) var bubbleBelow = false   // ekranın üst yarısında: balon kafanın altında
    @Published private(set) var health: Health = .ok
    @Published private(set) var locked = Preferences.robotLocked
    /// Aynı anda çalışan diğer oturumlar (minik kafalar)
    @Published private(set) var minis: [RobotModel.MiniSession] = []
    /// Kafadaki küçük ışıklar: kafalarda görünmeyen diğer çalışan/bekleyen sohbetler (bekleyenler önce)
    @Published private(set) var extras: [RobotState] = []
    /// Yeni sohbet ışığı eklendiği an (nokta zıplayarak belirsin)
    private(set) var extrasPoppedAt: Date = .distantPast
    /// Odak modu: robot soluk durur, sadece seni bekleyen şeyleri söyler
    @Published private(set) var focus = FocusMode.isActive
    /// Balonun pencere içindeki yeri (SwiftUI, sol-üst köken, %100 boyuttaki ölçüyle). Tıklamayı yakalamak için.
    var bubbleFrame: CGRect = .zero
    /// Gösterilen AI'ın cevap bekleyen izin sorusu varsa balonda İzin ver / Reddet düğmeleri
    @Published private(set) var approval: ApprovalPrompt?
    /// Düğmelerin pencere içindeki yeri (bubbleFrame gibi)
    var approvalFrames: [ApprovalChoice: CGRect] = [:]

    func setApproval(_ value: ApprovalPrompt?) {
        if approval != value { approval = value }
        if value == nil { approvalFrames = [:] }
    }

    var miniFrames: [String: CGRect] = [:]

    /// Kafaya tıklayınca açılan sohbet listesi (nil: kapalı) ve ne zamana kadar açık kalacağı
    @Published private(set) var chatList: [RobotModel.ChatRow]?
    var chatListUntil: Date = .distantPast
    var chatRowFrames: [Int: CGRect] = [:]

    /// Listede en üstte görünen satır (balonda 6 satır görünür, fazlası fare tekerleğiyle kaydırılır)
    @Published var chatScroll = 0

    /// Listede sürüklenen satır: biten sohbet yana çekilip bırakılınca listeden çıkar (Windows'ta RobotAvatar.RowDrag)
    struct RowDrag: Equatable {
        let key: String      // "kaynak/oturum"
        var dx: CGFloat      // kafa alanı biriminde
        /// Bu kadar çekilip bırakılırsa satır silinir
        static let dismissDistance: CGFloat = 56
        /// Sürükleyip silinebilir mi: biten (yeni, bakılmış, hata) satırlar ve anlatıcının satırı
        static func allowed(_ row: RobotModel.ChatRow) -> Bool {
            row.sessionID == "mcp" || !["working", "waiting"].contains(row.tone)
        }
    }
    var rowDrag: RowDrag?

    func setChatList(_ rows: [RobotModel.ChatRow]?) {
        if chatList != rows { chatList = rows }
        if rows == nil { chatRowFrames = [:]; chatScroll = 0 }
        // Liste kısaldıysa kaydırma taşmasın
        let maxScroll = Swift.max(0, (rows?.count ?? 0) - ChatListBubble.maxRows)
        if chatScroll > maxScroll { chatScroll = maxScroll }
    }

    /// Fare tekerleği: listeyi satır satır kaydır (açık kalma süresi de uzar)
    func scrollChatList(by steps: Int) {
        guard let rows = chatList, rows.count > ChatListBubble.maxRows, steps != 0 else { return }
        let next = Swift.min(Swift.max(0, chatScroll + steps), rows.count - ChatListBubble.maxRows)
        if next != chatScroll {
            chatScroll = next
            chatRowFrames = [:]
        }
        chatListUntil = Swift.max(chatListUntil, Date().addingTimeInterval(8))
    }

    /// Ekrandaki bu noktada sohbet listesinin bir satırı var mı?
    func chatRow(at point: NSPoint) -> RobotModel.ChatRow? {
        guard let list = chatList, let index = chatRowIndex(at: point), index < list.count else { return nil }
        return list[index]
    }

    /// Bu noktadaki satırın sırası (fare üstündeyken koyulaşması için)
    func chatRowIndex(at point: NSPoint) -> Int? {
        guard let list = chatList else { return nil }
        let origin = windowOrigin
        let s = Layout.scale
        for (index, f) in chatRowFrames where index < list.count {
            let r = NSRect(x: origin.x + f.minX * s, y: origin.y + Layout.windowSize.height - f.maxY * s,
                           width: f.width * s, height: f.height * s)
            if r.contains(point) { return index }
        }
        return nil
    }

    /// Ekrandaki bu noktada bir minik kafa var mı? (hangi AI'ın)
    func miniSource(at point: NSPoint) -> String? {
        guard Preferences.miniHeads, !minis.isEmpty else { return nil }
        let origin = windowOrigin
        let s = Layout.scale
        for (source, f) in miniFrames where minis.contains(where: { $0.source == source }) {
            let r = NSRect(x: origin.x + f.minX * s, y: origin.y + Layout.windowSize.height - f.maxY * s,
                           width: f.width * s, height: f.height * s)
            if r.contains(point) { return source }
        }
        return nil
    }

    /// Ekrandaki bu noktada bir onay düğmesi var mı?
    func approvalChoice(at point: NSPoint) -> ApprovalChoice? {
        guard approval != nil else { return nil }
        let origin = windowOrigin
        let s = Layout.scale
        for (choice, f) in approvalFrames {
            let r = NSRect(x: origin.x + f.minX * s, y: origin.y + Layout.windowSize.height - f.maxY * s,
                           width: f.width * s, height: f.height * s)
            if r.contains(point) { return choice }
        }
        return nil
    }
    /// Robotun boyutu (ayarlardan)
    @Published private(set) var scale = Layout.scale

    func setScale(_ value: CGFloat) {
        if scale != value { scale = value }
    }

    /// Kafanın merkezi (ekran koordinatı, ana ekranın sol-alt köşesi köken)
    private(set) var head: CGPoint = .zero
    /// Gözler imleci izleyebilir mi (hiçbir sohbet çalışmıyor ve son iş biteli 20 sn oldu)
    var gazeAllowed = false
    /// Boştayken gözlerin imleci izlemesi için
    lazy var pointer: PointerTracker = {
        let p = PointerTracker()
        p.avatar = self
        return p
    }()
    private(set) var isDragging = false
    private var dragStartHead: CGPoint = .zero
    private var target: CGPoint?

    /// Kullanıcı robotu elle taşıyınca (pencere takibini bırakmak için)
    var onUserMoved: (() -> Void)?

    private static let snapDistance: CGFloat = 260
    /// AI penceresinin sağ-alt köşesinden kafa merkezine uzaklık
    private static let dockOffset = CGPoint(x: 95, y: 100)
    private static let fallbackFrame = NSRect(x: 0, y: 0, width: 1440, height: 900)

    init(model: RobotModel) {
        current = model
    }

    func setHealth(_ value: Health) {
        if health != value { health = value }
    }

    func setMinis(_ value: [RobotModel.MiniSession]) {
        if minis != value { minis = value }
    }

    func setExtras(_ value: [RobotState]) {
        if value.count > extras.count { extrasPoppedAt = Date() }
        if extras != value { extras = value }
    }

    func setFocus(_ value: Bool) {
        if focus != value { focus = value }
    }

    /// Balonun ekrandaki yeri (görünüyorsa)
    var bubbleScreenRect: NSRect? {
        guard bubbleFrame.width > 0, bubbleFrame.height > 0 else { return nil }
        let origin = windowOrigin
        let s = Layout.scale
        return NSRect(x: origin.x + bubbleFrame.minX * s,
                      y: origin.y + Layout.windowSize.height - bubbleFrame.maxY * s,
                      width: bubbleFrame.width * s, height: bubbleFrame.height * s)
    }

    func setLocked(_ value: Bool) {
        Preferences.robotLocked = value
        if locked != value { locked = value }
        if value { target = nil }
    }

    /// Gösterilen AI'ı değiştirir (küçük bir "puf" animasyonuyla).
    func show(_ model: RobotModel) {
        guard model !== current else { return }
        currentSince = Date()
        withAnimation(.spring(response: 0.35, dampingFraction: 0.6)) {
            current = model
        }
    }

    /// Gösterilen AI'ın değiştiği an (geçiş animasyonu bitmeden sakin çizime geçilmez)
    private(set) var currentSince = Date()
    /// Kullanım sınırları (Claude Code durum satırı): kafanın altında iki küçük halka
    @Published private(set) var usage: [UsageWindow] = []
    /// Sakin çizim: hiçbir şey olmuyorken kafa yeniden çizilmez (paused); calm süzülmenin yumuşakça durmasını taşır
    @Published private(set) var paused = false
    @Published private(set) var calm = CalmState()
    /// Kafa uçuyor ya da sürükleniyor mu
    var isMoving: Bool { isDragging || target != nil }

    func setUsage(_ value: [UsageWindow]) { if usage != value { usage = value } }
    /// Gardırop: takılı parçalar (kafada çizilir)
    @Published private(set) var outfit: [OutfitItem] = []
    func setOutfit(_ value: [OutfitItem]) { if outfit.map(\.id) != value.map(\.id) { outfit = value } }
    func setPaused(_ value: Bool) { if paused != value { paused = value } }
    func setCalm(_ value: CalmState) { if calm != value { calm = value } }

    // MARK: Ekranlar

    private static func screen(containing p: CGPoint) -> NSScreen? {
        let screens = NSScreen.screens
        if let s = screens.first(where: { $0.frame.contains(p) }) { return s }
        return screens.min { distance(p, $0.frame) < distance(p, $1.frame) }
    }

    /// Kafanın kenara uzaklığı: robotun penceresi de ekranın dışına (komşu ekrana) taşmasın
    private static var inset: CGFloat { Swift.max(Layout.edgeInset, Layout.margin) }

    /// Bir dikdörtgenin en çok üstünde durduğu ekran (iki ekrana yayılan pencere için)
    private static func screen(for rect: NSRect) -> NSScreen? {
        NSScreen.screens.max { a, b in
            let ia = a.frame.intersection(rect), ib = b.frame.intersection(rect)
            return ia.width * ia.height < ib.width * ib.height
        } ?? screen(containing: CGPoint(x: rect.midX, y: rect.midY))
    }

    /// Balon tarafı ekranın dışına taşacaksa öbür yöne aç (Cocoa: y yukarı doğru)
    private static func fitSides(_ p: CGPoint, left: Bool, below: Bool, in frame: NSRect) -> (Bool, Bool) {
        let size = Layout.windowSize
        let near = Layout.margin + Layout.headSize.width / 2
        var left = left, below = below
        if left && p.x - near + size.width > frame.maxX { left = false }
        else if !left && p.x + near - size.width < frame.minX { left = true }
        if below && p.y + near - size.height < frame.minY { below = false }
        else if !below && p.y - near + size.height > frame.maxY { below = true }
        return (left, below)
    }

    private static func distance(_ p: CGPoint, _ r: NSRect) -> CGFloat {
        let dx = Swift.max(r.minX - p.x, 0, p.x - r.maxX)
        let dy = Swift.max(r.minY - p.y, 0, p.y - r.maxY)
        return hypot(dx, dy)
    }

    private static func displayID(of screen: NSScreen) -> Int {
        (screen.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as? NSNumber)?.intValue ?? 0
    }

    private static func screen(withID id: Int) -> NSScreen? {
        NSScreen.screens.first { displayID(of: $0) == id }
    }

    /// Ekranın kalıcı kimliği: ekranın kendisine bağlı UUID (yeniden dizilince, ana ekran değişince, söküp takınca aynı kalır)
    static func uuid(of screen: NSScreen) -> String {
        let id = CGDirectDisplayID(UInt32(truncatingIfNeeded: displayID(of: screen)))
        if let cached = uuidCache[id] { return cached }
        var text = "id-\(id)"
        if let u = CGDisplayCreateUUIDFromDisplayID(id)?.takeRetainedValue(), let cf = CFUUIDCreateString(nil, u) {
            text = cf as String
        }
        uuidCache[id] = text
        return text
    }

    private static var uuidCache: [CGDirectDisplayID: String] = [:]

    /// Ekranlar değişti: kimlik önbelleğini boşalt
    static func screensChanged() { uuidCache.removeAll() }

    private static func screen(withUUID uuid: String) -> NSScreen? {
        guard !uuid.isEmpty else { return nil }
        return NSScreen.screens.first { self.uuid(of: $0) == uuid }
    }

    // MARK: Ekran sabitleme (ScreenPin: kimlikle; numara 1 ana ekran, sonra soldan sağa)

    private static var screenList: [ScreenPin.Screen] {
        NSScreen.screens.enumerated().map { (x: Double($0.element.frame.minX), primary: $0.offset == 0) }
    }

    private static var screenIDs: [String] { NSScreen.screens.map { uuid(of: $0) } }

    /// 0.34.0'ın numarayla sabitlemesini bir kez ekran kimliğine taşı
    private static func migratePin() {
        guard Preferences.pinnedScreen > 0 else { return }
        if Preferences.pinnedDisplay.isEmpty, let i = ScreenPin.pinned(Preferences.pinnedScreen, screenList) {
            Preferences.pinnedDisplay = uuid(of: NSScreen.screens[i])
        }
        Preferences.pinnedScreen = 0
    }

    static var isPinned: Bool {
        migratePin()
        return !Preferences.pinnedDisplay.isEmpty
    }

    /// Sabitlenen ekran; takılı değilse geçici olarak ana ekran; otomatikse nil
    static var pinnedScreen: NSScreen? {
        guard isPinned else { return nil }
        return ScreenPin.resolve(Preferences.pinnedDisplay, screenIDs, screenList).map { NSScreen.screens[$0] }
    }

    /// Menüde ve Ayarlar'da işaretli numara: 0 otomatik, -1 sabit ekran takılı değil, 1, 2…
    static var pinnedNumber: Int {
        _ = isPinned
        return ScreenPin.selectedNumber(Preferences.pinnedDisplay, screenIDs, screenList)
    }

    /// Numaradan (menü, Ayarlar) ekran kimliği: 0 otomatik (boş)
    static func displayKey(forNumber n: Int) -> String? {
        if n == 0 { return "" }
        return ScreenPin.pinned(n, screenList).map { uuid(of: NSScreen.screens[$0]) }
    }

    /// Ekranın numarası (1'den)
    static func number(of screen: NSScreen) -> Int {
        ScreenPin.number(NSScreen.screens.firstIndex(of: screen) ?? 0, screenList)
    }

    /// Sabit ekran takılı değilken menüde ve Ayarlar'da
    static var missingTitle: String {
        loc("Sabit ekran takılı değil (geçici olarak ana ekrandayım)", "Pinned display not connected (on the main display for now)")
    }

    /// Menüde ve Ayarlar'da gösterilen ad: "Ekran 2 · DELL U2720Q"
    static func screenTitle(_ number: Int) -> String {
        let base = loc("Ekran \(number)", "Display \(number)")
        guard let index = ScreenPin.pinned(number, screenList) else { return base }
        return base + " · " + NSScreen.screens[index].localizedName
    }

    private static func cornerPoint(_ corner: Corner, in frame: NSRect) -> CGPoint {
        let hw = Layout.headSize.width / 2 + inset
        let hh = Layout.headSize.height / 2 + inset
        switch corner {
        case .bottomLeft: return CGPoint(x: frame.minX + hw, y: frame.minY + hh)
        case .bottomRight: return CGPoint(x: frame.maxX - hw, y: frame.minY + hh)
        case .topLeft: return CGPoint(x: frame.minX + hw, y: frame.maxY - hh)
        case .topRight: return CGPoint(x: frame.maxX - hw, y: frame.maxY - hh)
        }
    }

    private static func clamp(_ p: CGPoint, to frame: NSRect) -> CGPoint {
        let hw = Layout.headSize.width / 2 + inset
        let hh = Layout.headSize.height / 2 + inset
        let x = Swift.min(Swift.max(p.x, frame.minX + hw), frame.maxX - hw)
        let y = Swift.min(Swift.max(p.y, frame.minY + hh), frame.maxY - hh)
        return CGPoint(x: x, y: y)
    }

    /// Serbest konum: üstte menü çubuğunun üstüne de çıkabilir (kafanın tepesi ekranın tepesine kadar)
    private static func clampFree(_ p: CGPoint, on screen: NSScreen?) -> CGPoint {
        let visible = screen?.visibleFrame ?? fallbackFrame
        var q = clamp(p, to: visible)
        if p.y > q.y {
            let top = (screen?.frame ?? visible).maxY - Layout.headSize.height / 2 - 2
            q.y = Swift.max(q.y, Swift.min(p.y, top))
        }
        return q
    }

    /// Kafa menü çubuğunun üstüne çıktı mı? (pencere menü çubuğunun da üstünde çizilmeli)
    var overMenuBar: Bool {
        guard let screen = RobotAvatar.screen(containing: head) else { return false }
        return head.y + Layout.headSize.height / 2 > screen.visibleFrame.maxY + 1
    }

    // MARK: Ev konumu (kullanıcının bıraktığı köşe ya da nokta, hangi ekranda olursa)

    /// Ekranın altına itildi: sadece kafasının üstü görünür; tıklayınca ya da haber gelince geri çıkar
    private(set) var peeking = false
    private var peekPoint = CGPoint.zero

    /// Saklanmaktan çık, eski yerine dön
    func unpeek() {
        guard peeking else { return }
        peeking = false
        moveTo(homePoint)
    }

    private var homePoint: CGPoint {
        if peeking { return peekPoint }
        let p = savedHomePoint
        // Ekran sabitliyse ev o ekranda: kayıtlı yer başka ekrandaysa aynı köşe (yoksa sağ alt) sabit ekranda
        if let pinned = RobotAvatar.pinnedScreen, !pinned.frame.contains(p) {
            let corner = UserDefaults.standard.string(forKey: "avatarCorner").flatMap(Corner.init(rawValue:)) ?? .bottomRight
            return RobotAvatar.cornerPoint(corner, in: pinned.visibleFrame)
        }
        return p
    }

    private var savedHomePoint: CGPoint {
        let defaults = UserDefaults.standard
        if let raw = defaults.string(forKey: "avatarCorner"), let corner = Corner(rawValue: raw) {
            let screen = RobotAvatar.screen(withUUID: defaults.string(forKey: "avatarScreenUUID") ?? "")
                ?? RobotAvatar.screen(withID: defaults.integer(forKey: "avatarScreen")) ?? NSScreen.main ?? NSScreen.screens.first
            return RobotAvatar.cornerPoint(corner, in: screen?.visibleFrame ?? RobotAvatar.fallbackFrame)
        }
        // Serbest konum bırakıldığı ekrana göre: ekranlar yeniden dizilse de o ekranda aynı yerde
        if let screen = RobotAvatar.screen(withUUID: defaults.string(forKey: "avatarRelScreen") ?? ""),
           let rx = defaults.object(forKey: "avatarRelX") as? Double, let ry = defaults.object(forKey: "avatarRelY") as? Double {
            let p = CGPoint(x: screen.frame.minX + rx, y: screen.frame.minY + ry)
            return RobotAvatar.clampFree(p, on: screen)
        }
        if let x = defaults.object(forKey: "avatarX") as? Double, let y = defaults.object(forKey: "avatarY") as? Double {
            let p = CGPoint(x: x, y: y)
            return RobotAvatar.clampFree(p, on: RobotAvatar.screen(containing: p))
        }
        let frame = (NSScreen.main ?? NSScreen.screens.first)?.visibleFrame ?? RobotAvatar.fallbackFrame
        return RobotAvatar.cornerPoint(.bottomRight, in: frame)
    }

    func restorePosition() {
        head = homePoint
        target = nil
        updateSides(for: head)
    }

    func goHome() {
        guard !isDragging else { return }
        if locked {
            // Kilitliyken yerinde kalır; sadece ekran söküldüyse görünür bir yere taşınır, iki ekrana taşıyorsa içeri alınır
            if !NSScreen.screens.contains(where: { $0.frame.contains(head) }) { moveTo(homePoint); return }
            // Ekran sabitliyse kilitliyken de o ekranda (ekranlar yeniden dizilince başka ekrana düşmesin)
            if let pinned = RobotAvatar.pinnedScreen, !pinned.frame.contains(head) { moveTo(homePoint); return }
            let p = RobotAvatar.clampFree(head, on: RobotAvatar.screen(containing: head))
            if hypot(p.x - head.x, p.y - head.y) > 0.5 { moveTo(p) }
            return
        }
        moveTo(homePoint)
    }

    /// AI uygulamasının penceresinin sağ-alt köşesine uç (pencere taşınırsa tekrar çağrılır).
    func dock(to window: NSRect) {
        guard !isDragging, !locked, !peeking else { return }
        var p = CGPoint(x: window.maxX - RobotAvatar.dockOffset.x, y: window.minY + RobotAvatar.dockOffset.y)
        p.x = Swift.max(p.x, window.minX + Layout.headSize.width / 2)
        p.y = Swift.min(p.y, window.maxY - Layout.headSize.height / 2)
        // Ekran sabitliyse başka ekrandaki pencerenin peşinden gitmez: kendi ekranındaki evinde bekler
        if let pinned = RobotAvatar.pinnedScreen, RobotAvatar.screen(for: window) != pinned {
            let home = homePoint, reference = target ?? head
            if hypot(reference.x - home.x, reference.y - home.y) >= 1 { moveTo(home) }
            return
        }
        // Pencere iki ekrana yayılmışsa çoğunun durduğu ekran; robot hep o ekranın içinde kalır
        let frame = RobotAvatar.screen(for: window)?.visibleFrame ?? RobotAvatar.fallbackFrame
        p = RobotAvatar.clamp(p, to: frame)
        // Balon pencerenin içine doğru açılsın (sağ-alt köşede: yukarı ve sola); ekrandan taşacaksa öbür yöne
        let (left, below) = RobotAvatar.fitSides(p, left: p.x < window.midX, below: p.y > window.midY, in: frame)
        let reference = target ?? head
        if hypot(reference.x - p.x, reference.y - p.y) < 1 && left == alignLeft && below == bubbleBelow { return }
        target = p
        if alignLeft != left { alignLeft = left }
        if bubbleBelow != below { bubbleBelow = below }
    }

    private func moveTo(_ p: CGPoint) {
        target = p
        updateSides(for: p)
    }

    private func updateSides(for p: CGPoint) {
        let screen = RobotAvatar.screen(containing: p)
        let frame = screen?.frame ?? RobotAvatar.fallbackFrame
        let (left, below) = RobotAvatar.fitSides(p, left: p.x < frame.midX, below: p.y > frame.midY,
                                                 in: screen?.visibleFrame ?? RobotAvatar.fallbackFrame)
        if alignLeft != left { alignLeft = left }
        if bubbleBelow != below { bubbleBelow = below }
    }

    // MARK: Sürükleme (ekrandan ekrana serbest)

    func beginDrag() {
        guard !locked else { return }
        isDragging = true
        peeking = false
        target = nil
        dragStartHead = head
    }

    func drag(dx: CGFloat, dy: CGFloat) {
        guard isDragging else { return }
        head = CGPoint(x: dragStartHead.x + dx, y: dragStartHead.y + dy)
    }

    /// Bırakıldığı ekranda en yakın köşeye yapışır; köşeden uzaksa olduğu yerde kalır.
    func endDrag() {
        guard isDragging else { return }
        isDragging = false
        let defaults = UserDefaults.standard
        let screen = RobotAvatar.screen(containing: head)
            ?? NSScreen.screens.first { $0.frame.minX <= head.x && head.x < $0.frame.maxX }
        let frame = screen?.visibleFrame ?? RobotAvatar.fallbackFrame
        // Sabit ekranlıyken başka ekrana taşındıysa sabit ekran da oraya geçer (kullanıcı onu orada istiyor)
        if RobotAvatar.isPinned, let s = screen, s != RobotAvatar.pinnedScreen {
            let n = RobotAvatar.number(of: s)
            Preferences.pinnedDisplay = RobotAvatar.uuid(of: s)
            current.say(withEmoji("🖥️", loc("Artık şu ekrana sabitim: Ekran \(n).", "I'm now pinned to Display \(n).")), for: 4)
        }
        // Ekranın altına itildiyse saklan: sadece kafasının üstü görünsün (kayıtlı yeri değişmez)
        if head.y < frame.minY + Layout.headSize.height * 0.1 {
            peeking = true
            peekPoint = CGPoint(x: RobotAvatar.clamp(head, to: frame).x, y: frame.minY - Layout.headSize.height * 0.2)
            moveTo(peekPoint)
            onUserMoved?()
            return
        }

        // Menü çubuğunun üstüne bırakıldıysa köşeye yapışmaz, orada kalır
        let intoMenuBar = head.y + Layout.headSize.height / 2 > frame.maxY
        var nearest: (corner: Corner, distance: CGFloat)?
        for corner in Corner.allCases where !intoMenuBar {
            let p = RobotAvatar.cornerPoint(corner, in: frame)
            let d = hypot(p.x - head.x, p.y - head.y)
            if nearest == nil || d < nearest!.distance { nearest = (corner: corner, distance: d) }
        }
        if let n = nearest, n.distance < RobotAvatar.snapDistance {
            defaults.set(n.corner.rawValue, forKey: "avatarCorner")
            defaults.set(screen.map { RobotAvatar.displayID(of: $0) } ?? 0, forKey: "avatarScreen")
            defaults.set(screen.map { RobotAvatar.uuid(of: $0) } ?? "", forKey: "avatarScreenUUID")
        } else {
            let p = RobotAvatar.clampFree(head, on: screen)
            defaults.removeObject(forKey: "avatarCorner")
            defaults.set(Double(p.x), forKey: "avatarX")
            defaults.set(Double(p.y), forKey: "avatarY")
            if let s = screen {
                defaults.set(RobotAvatar.uuid(of: s), forKey: "avatarRelScreen")
                defaults.set(Double(p.x - s.frame.minX), forKey: "avatarRelX")
                defaults.set(Double(p.y - s.frame.minY), forKey: "avatarRelY")
            } else {
                defaults.removeObject(forKey: "avatarRelScreen")
            }
        }
        moveTo(homePoint)
        onUserMoved?()
    }

    /// Yapışma ve uçma animasyonu (saniyede 30 kez).
    func step(dt: CGFloat) {
        guard !isDragging, let t = target else { return }
        let k = Swift.min(1, dt * 9)
        head = CGPoint(x: head.x + (t.x - head.x) * k, y: head.y + (t.y - head.y) * k)
        if hypot(t.x - head.x, t.y - head.y) < 0.5 {
            head = t
            target = nil
        }
    }

    /// Pencerenin sol-alt köşesi: kafa pencerenin hangi köşesindeyse ona göre.
    var windowOrigin: CGPoint {
        let size = Layout.windowSize
        let localX = alignLeft
            ? Layout.margin + Layout.headSize.width / 2
            : size.width - Layout.margin - Layout.headSize.width / 2
        let localY = bubbleBelow
            ? size.height - Layout.margin - Layout.headSize.height / 2
            : Layout.margin + Layout.headSize.height / 2
        return CGPoint(x: head.x - localX, y: head.y - localY)
    }

    var headRect: NSRect {
        NSRect(x: head.x - Layout.headSize.width / 2,
               y: head.y - Layout.headSize.height / 2,
               width: Layout.headSize.width,
               height: Layout.headSize.height)
    }
}

/// Odak almayan, şeffaf, her masaüstünde görünen panel.
final class RobotPanel: NSPanel {
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }
    /// macOS pencereyi menü çubuğunun altına itmesin: robot menü çubuğunun üstüne de çıkabilir
    override func constrainFrameRect(_ frameRect: NSRect, to screen: NSScreen?) -> NSRect { frameRect }
}

/// Robotun üstüne tıklama ve sürükleme.
final class AvatarHostingView: NSHostingView<AvatarView> {
    var onClick: (() -> Void)?
    var onDragStart: (() -> Void)?
    var onDrag: ((CGFloat, CGFloat) -> Void)?
    var onDragEnd: (() -> Void)?
    var onRightClick: ((NSEvent) -> Void)?
    var onDoubleClick: (() -> Void)?
    /// Kafaya art arda hızlıca (1,5 sn'de 4 kez) tıklandı
    var onRapidClick: (() -> Void)?
    var onBubbleClick: (() -> Void)?
    var onApproval: ((ApprovalChoice) -> Void)?
    /// Tıklanan nokta balonun üstünde mi (kafanın değil)?
    var isOverBubble: ((NSPoint) -> Bool)?
    /// Tıklanan noktada onay düğmesi var mı?
    var approvalAt: ((NSPoint) -> ApprovalChoice?)?
    /// Bu noktada minik kafa var mı (hangi AI'ın)?
    var miniAt: ((NSPoint) -> String?)?
    var onMiniClick: ((String) -> Void)?
    /// Bu noktada sohbet listesinin bir satırı var mı?
    var chatRowAt: ((NSPoint) -> RobotModel.ChatRow?)?
    var onChatRow: ((RobotModel.ChatRow) -> Void)?
    /// Biten sohbetin satırı sürükleniyor (yatay kayma, ekran noktası) / bırakıldı
    var onRowDrag: ((RobotModel.ChatRow, CGFloat) -> Void)?
    var onRowDragEnd: ((RobotModel.ChatRow, CGFloat) -> Void)?
    /// Balonun üstünde fare tekerleği: sohbet listesini kaydır (+1 aşağı, -1 yukarı)
    var onChatScroll: ((Int) -> Void)?

    private var rowPressed: RobotModel.ChatRow?
    private var mouseStart: NSPoint = .zero
    private var scrollAccum: CGFloat = 0
    private var dragging = false
    private var presses: [Date] = []
    private var swallowUp = false

    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }

    override func mouseDown(with event: NSEvent) {
        mouseStart = NSEvent.mouseLocation
        dragging = false
        swallowUp = false
        // Biten sohbetin satırından başlayan sürükleme robotu değil satırı taşır
        rowPressed = chatRowAt?(mouseStart).flatMap { RobotAvatar.RowDrag.allowed($0) ? $0 : nil }
        guard approvalAt?(mouseStart) == nil, isOverBubble?(mouseStart) != true, miniAt?(mouseStart) == nil,
              chatRowAt?(mouseStart) == nil else { return }
        let now = Date()
        presses.append(now)
        presses.removeAll { now.timeIntervalSince($0) > 1.5 }
        if presses.count >= 4 {
            presses.removeAll()
            swallowUp = true
            onRapidClick?()
        }
    }

    override func mouseDragged(with event: NSEvent) {
        let p = NSEvent.mouseLocation
        let dx = p.x - mouseStart.x
        let dy = p.y - mouseStart.y
        if let row = rowPressed {
            if !dragging {
                guard hypot(dx, dy) >= 3 else { return }
                dragging = true
            }
            onRowDrag?(row, dx)
            return
        }
        if !dragging {
            guard hypot(dx, dy) >= 3 else { return }
            dragging = true
            onDragStart?()
        }
        onDrag?(dx, dy)
    }

    override func mouseUp(with event: NSEvent) {
        if swallowUp {
            swallowUp = false
            return
        }
        if dragging, let row = rowPressed {
            dragging = false
            rowPressed = nil
            onRowDragEnd?(row, NSEvent.mouseLocation.x - mouseStart.x)
            return
        }
        rowPressed = nil
        if dragging {
            dragging = false
            onDragEnd?()
        } else if let choice = approvalAt?(NSEvent.mouseLocation) {
            onApproval?(choice)
        } else if let source = miniAt?(NSEvent.mouseLocation) {
            onMiniClick?(source)
        } else if let row = chatRowAt?(NSEvent.mouseLocation) {
            onChatRow?(row)
        } else if isOverBubble?(NSEvent.mouseLocation) == true {
            onBubbleClick?()
        } else if event.clickCount == 2 {
            onDoubleClick?()
        } else if event.clickCount == 1 {
            onClick?()
        }
    }

    override func rightMouseDown(with event: NSEvent) {
        onRightClick?(event)
    }

    /// Fare tekerleği / iz paneli: balonun üstündeyken sohbet listesini satır satır kaydır
    override func scrollWheel(with event: NSEvent) {
        guard isOverBubble?(NSEvent.mouseLocation) == true, let scroll = onChatScroll else { return }
        if event.hasPreciseScrollingDeltas {
            // İz paneli: küçük adımları biriktir, her ~16 noktada bir satır
            scrollAccum += event.scrollingDeltaY
            while abs(scrollAccum) >= 16 {
                scroll(scrollAccum > 0 ? -1 : 1)
                scrollAccum += scrollAccum > 0 ? -16 : 16
            }
            if event.phase == .ended || event.momentumPhase == .ended { scrollAccum = 0 }
        } else if event.scrollingDeltaY != 0 {
            scroll(event.scrollingDeltaY > 0 ? -1 : 1)
        }
    }
}

final class AvatarWindowController: NSObject {
    let avatar: RobotAvatar
    var onHide: (() -> Void)?
    var onClick: (() -> Void)?
    var onDoubleClick: (() -> Void)?
    var onRapidClick: (() -> Void)?
    /// Minik kafaya tıklandı: o AI'a geç
    var onMiniClick: ((String) -> Void)?
    /// Sohbet listesinde bir satıra tıklandı: o sohbete git
    var onChatRow: ((RobotModel.ChatRow) -> Void)?
    /// Biten sohbet listeden sürüklenip atıldı
    var onChatDismiss: ((RobotModel.ChatRow) -> Void)?
    var onLockChanged: ((Bool) -> Void)?
    var onAlwaysOnTopChanged: ((Bool) -> Void)?
    var onBubbleClick: (() -> Void)?
    var onApproval: ((ApprovalChoice) -> Void)?
    var onFocusChanged: (() -> Void)?
    var onOpenSettings: (() -> Void)?
    var onOpenRoom: (() -> Void)?
    var onShowSummary: (() -> Void)?
    var onReportBug: (() -> Void)?
    /// Hazır güncellemenin sürümü (yoksa nil); menüden güncelle / denetle
    var updateVersion: (() -> String?)?
    var onUpdate: (() -> Void)?
    var onCheckUpdates: (() -> Void)?
    /// Robota (ya da listedeki bir sohbete) dosya bırakıldı
    var onDropFiles: (([URL], RobotModel.ChatRow?) -> Void)?
    /// Menüden: yeni sohbet ("claude", "gpt", "code"), ekran görüntüsü gönder, odak turu
    var onNewChat: ((String) -> Void)?
    var onScreenshot: (() -> Void)?
    var onFocusTimer: (() -> Void)?
    var focusTimerTitle: (() -> String)?
    var focusTimerActive: (() -> Bool)?
    /// Menüden "Neler yeni" penceresi
    var onWhatsNew: (() -> Void)?

    private let panel: RobotPanel
    private let host: AvatarHostingView

    init(avatar: RobotAvatar) {
        self.avatar = avatar

        let panel = RobotPanel(contentRect: NSRect(origin: .zero, size: Layout.windowSize),
                               styleMask: [.borderless, .nonactivatingPanel],
                               backing: .buffered,
                               defer: false)
        panel.isOpaque = false
        panel.backgroundColor = .clear
        panel.hasShadow = false
        panel.level = Preferences.alwaysOnTop ? .statusBar : .normal
        // Her masaüstünde değil: Claude/GPT hangi masaüstündeyse orada kalır.
        // Öne getirildiğinde o anki masaüstüne taşınır (moveToActiveSpace).
        panel.collectionBehavior = [.moveToActiveSpace, .fullScreenAuxiliary, .ignoresCycle]
        panel.hidesOnDeactivate = false
        panel.isReleasedWhenClosed = false
        panel.ignoresMouseEvents = true

        let host = AvatarHostingView(rootView: AvatarView(avatar: avatar))
        host.frame = NSRect(origin: .zero, size: Layout.windowSize)
        host.autoresizingMask = [.width, .height]
        // Kök görünüm üstüne bırakılan dosyaları yakalar (robota ya da listedeki bir sohbete dosya bırakma)
        let root = DropRootView(frame: host.frame)
        root.addSubview(host)
        root.registerForDraggedTypes([.fileURL])
        panel.contentView = root

        self.panel = panel
        self.host = host
        super.init()

        root.accepts = { [weak self] in self?.onDropFiles != nil && Preferences.dropToChat }
        root.onDropFiles = { [weak self] urls, _ in
            guard let self = self else { return }
            self.onDropFiles?(urls, self.avatar.chatRow(at: NSEvent.mouseLocation))
        }

        host.onClick = { [weak self] in
            guard let self = self else { return }
            if let handler = self.onClick { handler() } else { self.avatar.current.showHistory() }
        }
        host.onRapidClick = { [weak self] in self?.onRapidClick?() }
        host.onDragStart = { [weak self] in self?.avatar.beginDrag() }
        host.onDrag = { [weak self] dx, dy in
            guard let self = self else { return }
            self.avatar.drag(dx: dx, dy: dy)
            self.syncFrame()
        }
        host.onDragEnd = { [weak self] in self?.avatar.endDrag() }
        host.onRightClick = { [weak self] event in self?.showMenu(event) }
        host.onDoubleClick = { [weak self] in self?.onDoubleClick?() }
        host.onBubbleClick = { [weak self] in self?.onBubbleClick?() }
        host.onApproval = { [weak self] choice in self?.onApproval?(choice) }
        host.approvalAt = { [weak self] point in self?.avatar.approvalChoice(at: point) }
        host.miniAt = { [weak self] point in self?.avatar.miniSource(at: point) }
        host.onMiniClick = { [weak self] source in self?.onMiniClick?(source) }
        host.chatRowAt = { [weak self] point in self?.avatar.chatRow(at: point) }
        host.onChatRow = { [weak self] row in self?.onChatRow?(row) }
        host.onRowDrag = { [weak self] row, dx in
            guard let self = self else { return }
            self.avatar.rowDrag = RobotAvatar.RowDrag(key: row.source + "/" + row.sessionID, dx: dx / Layout.scale)
            self.avatar.chatListUntil = Swift.max(self.avatar.chatListUntil, Date().addingTimeInterval(8))
        }
        host.onRowDragEnd = { [weak self] row, dx in
            guard let self = self else { return }
            self.avatar.rowDrag = nil
            if abs(dx / Layout.scale) >= RobotAvatar.RowDrag.dismissDistance { self.onChatDismiss?(row) }
        }
        host.onChatScroll = { [weak self] steps in self?.avatar.scrollChatList(by: steps) }
        host.isOverBubble = { [weak self] point in
            guard let self = self, !self.avatar.headRect.contains(point) else { return false }
            return self.avatar.bubbleScreenRect?.contains(point) ?? false
        }
    }

    func show() {
        syncFrame()
        panel.orderFrontRegardless()
    }

    func hide() {
        panel.orderOut(nil)
    }

    /// Her zaman üstte açık/kapalı
    func setAlwaysOnTop(_ value: Bool) {
        Preferences.alwaysOnTop = value
        panel.level = value ? .statusBar : .normal
        if panel.isVisible { panel.orderFrontRegardless() }
    }

    /// Robotu şu an açık olan masaüstüne taşır.
    func bringToActiveSpace() {
        panel.orderFrontRegardless()
    }

    func tick(dt: CGFloat) {
        avatar.step(dt: dt)
        syncFrame()
    }

    /// Ayarlardan boyut değişince: pencereyi yeni boyuta getir, kafa yerinde kalsın.
    func applyScale() {
        let size = Layout.windowSize
        avatar.setScale(Layout.scale)
        host.frame = NSRect(origin: .zero, size: size)
        panel.setFrame(NSRect(origin: avatar.windowOrigin, size: size), display: true)
    }

    private func syncFrame() {
        let origin = avatar.windowOrigin
        if panel.frame.origin != origin { panel.setFrameOrigin(origin) }
        // Menü çubuğunun üstündeyken onun da üstünde çizilsin
        let level: NSWindow.Level = Preferences.alwaysOnTop || avatar.overMenuBar ? .statusBar : .normal
        if panel.level != level { panel.level = level }
        // Fare kafanın ya da balonun üstünde değilse tıklamalar arkadaki pencerelere geçsin
        let mouse = NSEvent.mouseLocation
        let over = avatar.isDragging || avatar.headRect.contains(mouse) || (avatar.bubbleScreenRect?.contains(mouse) ?? false)
            || avatar.miniSource(at: mouse) != nil
        if panel.ignoresMouseEvents == over { panel.ignoresMouseEvents = !over }
    }

    private func showMenu(_ event: NSEvent) {
        // Düzen Ayarlar → Sağ tık menüsü'nden: işaretliler ana menüde (seçilen sırayla), gerisi "Diğer" altında.
        // Güncelleme varsa en üstte, Ayarlar her zaman menüde.
        let menu = NSMenu()
        if let version = updateVersion?() {
            menu.addItem(menuItem("⬆️ " + loc("Güncelle: \(version) hazır", "Update: \(version) is ready"), #selector(updateAction)))
            menu.addItem(.separator())
        }
        let layout = RobotMenu.current()
        // Ana menü: kullanıcının sırası ve çizgileri (o an gösterilemeyen satırlar atlanır, fazla çizgiler toplanır)
        let shown = RobotMenu.normalize(layout.main.filter { $0 == RobotMenu.separator || $0 == RobotMenu.settingsID || robotMenuItem($0) != nil })
        for token in shown {
            if token == RobotMenu.separator { menu.addItem(.separator()) }
            else if token == RobotMenu.settingsID { menu.addItem(menuItem("⚙️ " + loc("Ayarlar", "Settings"), #selector(settingsAction))) }
            else if let item = robotMenuItem(token) { menu.addItem(item) }
        }
        // Diğer: işaretsizler, gruplara göre çizgili
        let more = NSMenu()
        var lastGroup: Int?
        for id in layout.more {
            guard let info = RobotMenu.find(id), let item = robotMenuItem(id) else { continue }
            if let g = lastGroup, g != info.group { more.addItem(.separator()) }
            more.addItem(item)
            lastGroup = info.group
        }
        if !more.items.isEmpty {
            let moreItem = NSMenuItem(title: "🧰 " + loc("Diğer", "More"), action: nil, keyEquivalent: "")
            moreItem.submenu = more
            menu.addItem(moreItem)
        }
        // En altta her zaman: uygulamayı kapat
        menu.addItem(.separator())
        menu.addItem(menuItem("🚪 " + loc("\(AppInfo.name)'i kapat", "Quit \(AppInfo.name)"), #selector(quitAction)))
        applyMenuTitles(menu)
        NSMenu.popUpContextMenu(menu, with: event, for: host)
    }

    private func menuItem(_ title: String, _ action: Selector, on: Bool? = nil) -> NSMenuItem {
        let item = NSMenuItem(title: title, action: action, keyEquivalent: "")
        item.target = self
        if let on = on { item.state = on ? .on : .off }
        return item
    }

    /// Sağ tık menüsünün bir satırı (RobotMenu kimliğiyle); o an gösterilmeyecekse nil
    private func robotMenuItem(_ id: String) -> NSMenuItem? {
        guard let info = RobotMenu.find(id) else { return nil }
        let title = info.emoji + " " + info.title
        switch id {
        case "lock": return menuItem(title, #selector(lockAction), on: avatar.locked)
        case "mute": return menuItem(title, #selector(muteAction), on: Preferences.muted)
        case "focus": return menuItem(title, #selector(focusAction), on: FocusMode.manualActive)
        case "ontop": return menuItem(title, #selector(alwaysOnTopAction), on: Preferences.alwaysOnTop)
        case "screen":
            // Ekran sabitleme: tek ekranda (ve sabit değilken) gösterilmez
            let count = NSScreen.screens.count
            let selected = RobotAvatar.pinnedNumber
            guard count > 1 || (selected != 0 && count >= 1) else { return nil }
            let screens = NSMenu()
            let auto = menuItem(loc("Otomatik (sohbet hangi ekrandaysa)", "Automatic (wherever the chat is)"), #selector(screenAction(_:)),
                                on: selected == 0)
            auto.tag = 0
            screens.addItem(auto)
            screens.addItem(.separator())
            for n in 1...count {
                let item = menuItem(RobotAvatar.screenTitle(n), #selector(screenAction(_:)), on: selected == n)
                item.tag = n
                screens.addItem(item)
            }
            if selected == -1 {
                // Sabit ekran takılı değil: geçici olarak ana ekrandayım, takılınca geri dönerim
                let item = NSMenuItem(title: RobotAvatar.missingTitle, action: nil, keyEquivalent: "")
                item.state = .on
                item.isEnabled = false
                screens.addItem(item)
            }
            let item = NSMenuItem(title: title, action: nil, keyEquivalent: "")
            item.submenu = screens
            return item
        case "room": return menuItem(title, #selector(roomAction))
        case "summary": return menuItem(title, #selector(summaryAction))
        case "newchat":
            let chats = NSMenu()
            chats.addItem(menuItem("Claude", #selector(newClaudeAction)))
            chats.addItem(menuItem("ChatGPT", #selector(newGPTAction)))
            let project = Preferences.lastProjectDir.map { URL(fileURLWithPath: $0).lastPathComponent }
            chats.addItem(menuItem(loc("Claude Code (Terminal'de)", "Claude Code (in Terminal)") + (project.map { " · \($0)" } ?? ""),
                                   #selector(newClaudeCodeAction)))
            let item = NSMenuItem(title: title, action: nil, keyEquivalent: "")
            item.submenu = chats
            return item
        case "screenshot": return menuItem(title, #selector(screenshotAction))
        case "pomodoro": return menuItem(focusTimerTitle?() ?? title, #selector(focusTimerAction), on: focusTimerActive?() ?? false)
        case "checkupdates": return updateVersion?() == nil ? menuItem(title, #selector(checkUpdatesAction)) : nil
        case "history": return menuItem(title, #selector(historyAction))
        case "diagnostics": return menuItem(title, #selector(diagnosticsAction))
        case "bug": return menuItem(title, #selector(bugAction))
        case "whatsnew": return menuItem(title, #selector(whatsNewAction))
        case "hide": return menuItem(title, #selector(hideAction))
        default: return nil
        }
    }

    @objc private func updateAction() { onUpdate?() }
    @objc private func quitAction() { NSApp.terminate(nil) }
    @objc private func newClaudeAction() { onNewChat?("claude") }
    @objc private func newGPTAction() { onNewChat?("gpt") }
    @objc private func newClaudeCodeAction() { onNewChat?("code") }
    @objc private func screenshotAction() { onScreenshot?() }
    @objc private func focusTimerAction() { onFocusTimer?() }
    @objc private func whatsNewAction() { onWhatsNew?() }
    @objc private func checkUpdatesAction() { onCheckUpdates?() }

    @objc private func historyAction() {
        avatar.current.showHistory()
    }

    @objc private func screenAction(_ sender: NSMenuItem) {
        setPinnedScreen(sender.tag)
    }

    /// Ekran sabitleme (Ayarlar'dan da): 0 otomatik, 1, 2…: o ekran
    func setPinnedScreen(_ n: Int) {
        guard let key = RobotAvatar.displayKey(forNumber: n) else { return }
        Preferences.pinnedScreen = 0
        Preferences.pinnedDisplay = key
        avatar.goHome()
        avatar.current.say(n == 0
            ? withEmoji("🖥️", loc("Otomatik: sohbet hangi ekrandaysa oraya giderim.", "Automatic: I'll go to whichever display the chat is on."))
            : withEmoji("🖥️", loc("Sabitlendim: Ekran \(n). Ekranlar yer değiştirse de sohbetler başka ekranda olsa da buradan ayrılmam.", "Pinned to Display \(n); I'll stay here even if displays are rearranged or chats are on another display.")),
            for: 4)
    }

    @objc private func alwaysOnTopAction() {
        let value = !Preferences.alwaysOnTop
        setAlwaysOnTop(value)
        avatar.current.say(value
            ? withEmoji("📌", loc("Her zaman en üstteyim.", "I'll stay on top of everything."))
            : withEmoji("🪟", loc("Artık diğer pencerelerin arkasında kalabilirim.", "Other windows can cover me now.")),
            for: 4)
        onAlwaysOnTopChanged?(value)
    }

    @objc private func lockAction() {
        let value = !avatar.locked
        avatar.setLocked(value)
        avatar.current.say(value
            ? withEmoji("🔒", loc("Kilitlendim, yerimden kıpırdamıyorum.", "Locked. I'm staying right here."))
            : withEmoji("🔓", loc("Kilidim açıldı, yine Claude ve GPT'nin peşinden gelirim.", "Unlocked. I'll follow Claude and GPT again.")),
            for: 4)
        onLockChanged?(value)
    }

    @objc private func muteAction() {
        Preferences.muted.toggle()
        avatar.current.say(Preferences.muted
            ? withEmoji("🔇", loc("Sessizim: bildirimler sessiz gelir, ses çıkarmam.", "Muted: notifications come silently, no sounds."))
            : withEmoji("🔊", loc("Sesim geri geldi.", "Sound is back.")),
            for: 4)
    }

    @objc private func focusAction() {
        if FocusMode.manualActive {
            FocusMode.turnOff()
            avatar.current.say(withEmoji("☀️", loc("Odak modu kapandı, yine konuşuyorum.", "Focus mode off, I'm chatty again.")), for: 4)
        } else {
            FocusMode.turnOn(for: 3600)
            avatar.current.say(withEmoji("🌙", loc("Bir saat sessizim; sadece seni bekleyen şeyleri söylerim.", "Quiet for an hour; I'll only tell you what needs you.")), for: 4)
        }
        onFocusChanged?()
    }

    @objc private func summaryAction() { onShowSummary?() }
    @objc private func settingsAction() { onOpenSettings?() }
    @objc private func roomAction() { onOpenRoom?() }
    @objc private func bugAction() { onReportBug?() }

    @objc private func diagnosticsAction() {
        DiagnosticsWindow.shared.show()
    }

    @objc private func hideAction() {
        onHide?()
    }
}
