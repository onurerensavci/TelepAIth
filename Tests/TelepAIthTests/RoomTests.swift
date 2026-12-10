import XCTest
@testable import TelepAIth

/// Windows'taki RoomTests.cs'in aynısı.
final class RoomTests: XCTestCase {
    override func setUp() {
        super.setUp()
        Language.set(.tr)
    }

    func testOutfitsParseAndColors() {
        XCTAssertEqual(Outfits.all.count, 269)
        // Kıyafetler 5 grupta, hepsi bir grupta; diğer yuvalar grupsuz; en geç kıyafet seviye 28
        XCTAssertEqual(Outfits.sections("neck").count, 5)
        XCTAssertEqual(Outfits.sections("neck").reduce(0) { $0 + $1.items.count }, 61)
        XCTAssertEqual(Outfits.sections("head").count, 1)
        XCTAssertEqual(Outfits.sections("head").first?.items.count, 56)
        XCTAssertEqual(Outfits.all.filter { $0.slot == "face" }.count, 52)
        for slot in ["eyes", "side"] { XCTAssertEqual(Outfits.all.filter { $0.slot == slot }.count, 50) }
        XCTAssertEqual(Outfits.all.filter { $0.slot == "neck" }.map { $0.level }.max(), 28)
        // Kıyafetler: kraliyet pelerini + 60 (0.29: 10, 0.30: 50); eski boyunluklar yerine gelen kıyafete gider
        XCTAssertEqual(Outfits.all.filter { $0.slot == "neck" }.count, 61)
        XCTAssertEqual(Outfits.find("scarf")?.id, "flannel")
        XCTAssertEqual(Outfits.find("camera")?.id, "neonjacket")
        XCTAssertEqual(Outfits.all.filter { $0.type.isEmpty }.count, 234)
        // Şapka deliği alındaki ışığa birebir oturur (yeşil yuvarlak r 2,5)
        XCTAssertTrue(Outfits.ledHole == (50, 22.5, 2.5))
        XCTAssertTrue(Outfits.all.allSatisfy { Outfits.slots.contains($0.slot) && !$0.shapes.isEmpty && !$0.name.isEmpty })
        XCTAssertEqual(Set(Outfits.all.map(\.id)).count, Outfits.all.count)
        XCTAssertTrue(Outfits.all.compactMap(\.achievement).allSatisfy { Achievements.find($0) != nil })
        let c = Outfits.color("#FF8FB180", theme: (0, 0, 0))
        XCTAssertEqual(c.r, 1, accuracy: 0.001)
        XCTAssertEqual(c.a, 128.0 / 255, accuracy: 0.001)
        XCTAssertEqual(Outfits.color("theme-dark", theme: (100.0 / 255, 100.0 / 255, 100.0 / 255)).r, 72.0 / 255, accuracy: 0.001)
        XCTAssertTrue(Outfits.find("beanie")!.shapes.contains { $0.fill?.radial?.count == 3 && ($0.fill?.stops.count ?? 0) >= 2 })
        XCTAssertTrue(Outfits.find("crown")!.shapes.contains { $0.fill?.linear?.count == 4 })
        let sway = Outfits.find("beanie")!.shapes.compactMap(\.anim).first!
        XCTAssertEqual(sway.kind, "sway")
        XCTAssertEqual(sway.at(0.25 / sway.speed).rotate, sway.amount, accuracy: 0.001)
        let rise = Outfits.find("gramophone")!.shapes.compactMap(\.anim).first { $0.kind == "rise" }!
        XCTAssertEqual(rise.at(0.5 / rise.speed).dy, -rise.amount / 2, accuracy: 0.001)
        XCTAssertEqual(OutfitAnim(kind: "twinkle", amount: 1, speed: 1, offset: 0, pivot: nil).at(0.5).opacity, 0)
        // Her yol okunabiliyor
        for item in Outfits.all { for s in item.shapes { if let d = s.path { XCTAssertFalse(SVGPath.parse(d).isEmpty, item.id) } } }
    }

    func testLevelsGrow() {
        XCTAssertEqual(Levels.level(xp: 0), 1)
        XCTAssertEqual(Levels.level(xp: 39), 1)
        XCTAssertEqual(Levels.level(xp: 40), 2)
        XCTAssertEqual(Levels.level(xp: 120), 3)
        XCTAssertEqual(Levels.level(xp: 1800), 10)
        XCTAssertEqual(Levels.level(xp: 1799), 9)
        XCTAssertEqual(Levels.level(xp: 17400), 30)
        var p = ProgressData()
        p.turns = 18
        XCTAssertEqual(Levels.level(p), 3)
        XCTAssertEqual(Levels.next(p).left, 60)
        XCTAssertEqual(Levels.next(p).fraction, 0.5, accuracy: 0.001)
    }

    func testProgressStreaksAndNews() {
        let pr = Progress(defaultsKey: nil)
        let day = Calendar.current.date(from: DateComponents(year: 2026, month: 11, day: 20, hour: 1, minute: 30))!
        pr.turn(source: "claude", seconds: 120, tools: 5, edits: 2, at: day, todayTurns: 1)
        pr.turn(source: "gpt", seconds: 30, tools: 0, edits: 0, at: day.addingTimeInterval(3600), todayTurns: 2)
        pr.turn(source: "claude", seconds: 60, tools: 1, edits: 1, at: day.addingTimeInterval(86400 + 36000), todayTurns: 1)
        pr.turn(source: "claude", seconds: 60, tools: 1, edits: 1, at: day.addingTimeInterval(3 * 86400 + 36000), todayTurns: 1)
        pr.parallel(3)
        pr.parallel(2)
        let d = pr.snapshot()
        XCTAssertEqual(d.turns, 4)
        XCTAssertEqual(d.activeDays, 3)
        XCTAssertEqual(d.streak, 1)
        XCTAssertEqual(d.bestStreak, 2)
        XCTAssertEqual(d.nightTurns, 2)
        XCTAssertEqual(d.maxParallel, 3)
        XCTAssertEqual(d.sources.count, 2)
        let news = pr.takeNews()
        XCTAssertTrue(news.achievements.contains { $0.id == "hello" } && news.achievements.contains { $0.id == "lead" })
        XCTAssertTrue(pr.takeNews().achievements.isEmpty)
        let cap = Outfits.find("beanie")!
        XCTAssertFalse(Outfits.unlocked(cap, ProgressData()))
        var rich = ProgressData()
        rich.turns = 30
        XCTAssertTrue(Outfits.unlocked(cap, rich))
        XCTAssertTrue(Outfits.unlockHint(Outfits.find("flannel")!).contains("Erkenci"))
        // Eski kayıt (eksik alanlar) okunur
        let old = try! JSONDecoder().decode(ProgressData.self, from: Data(#"{"turns":5}"#.utf8))
        XCTAssertEqual(old.turns, 5)
        XCTAssertEqual(old.toldLevel, 1)
    }

    func testOutfitTypesAndNews() {
        // 7 tip × 5 parça: her yuvadan bir tane; ilk altısında biri gizli ödül, Teknolog'da gizli ödül yok
        XCTAssertEqual(Outfits.types.count, 7)
        for t in Outfits.types {
            let items = Outfits.items(of: t.id)
            XCTAssertEqual(Set(items.map(\.slot)), Set(Outfits.slots), t.id)
            if t.id == "techie" { XCTAssertEqual(items.filter(\.legendary).count, 0); continue }
            XCTAssertEqual(items.filter(\.legendary).count, 1, t.id)
            XCTAssertNil(items.first(where: \.legendary)?.achievement, t.id)   // gizli ödül seviyeyle açılır
        }
        var p = ProgressData()
        XCTAssertEqual(Outfits.displayName(Outfits.find("crown")!, p), "Gizli ödül")
        XCTAssertFalse(Outfits.typeComplete("coder", p))
        // Yeni açılanlar: ilk seferde sessizce kaydedilir, sonra yeni açılanlar bir kez söylenir
        let pr = Progress(defaultsKey: nil)
        XCTAssertTrue(pr.takeOutfitNews().items.isEmpty)
        for _ in 0..<30 { pr.turn(source: "claude", seconds: 60, tools: 1, edits: 1, at: Date(), todayTurns: 1) }
        let news = pr.takeOutfitNews()
        XCTAssertTrue(news.items.contains { $0.id == "beanie" } && news.items.contains { $0.id == "hoodie" })
        XCTAssertTrue(pr.takeOutfitNews().items.isEmpty)
        let lines = Outfits.newsLines(news.items, [Outfits.findType("king")!])
        XCTAssertTrue(lines.first!.hasPrefix("🎉 Gardıropta açıldı: "))
        XCTAssertTrue(lines.last!.contains("Kral tipi tamamlandı"))
        XCTAssertTrue(Outfits.newsLines([Outfits.find("crown")!], []).first!.contains("Gizli ödül açıldı: Taç"))
        p.turns = 5000; p.edits = 5000; p.ciPassed = 30; p.earlyTurns = 10; p.maxParallel = 3; p.sources = ["claude", "gpt"]
        XCTAssertTrue(Outfits.typeComplete("coder", p))
    }

    func testEffortByProject() {
        let st = DailyStats()
        let today = Date()
        // Benzersiz proje adlarıyla (gerçek kayıtlar karışmasın)
        let tag = UUID().uuidString.prefix(6)
        st.recordTurn(source: "claude", seconds: 3600, tools: 1, edits: 1, at: today, project: "shop-\(tag)")
        st.recordTurn(source: "claude", seconds: 1800, tools: 1, edits: 1, at: today.addingTimeInterval(-86400), project: "api-\(tag)")
        let e = st.effort(today: today, days: 7)
        XCTAssertEqual(e.days.count, 7)
        XCTAssertEqual(e.days.last?.day, DailyStats.dayKey(today))
        XCTAssertNotNil(e.projects.first { $0.name == "shop-\(tag)" })
        XCTAssertGreaterThanOrEqual(e.totalSeconds, 5400)
    }

    func testSpeechPunctuation() {
        let old = UserDefaults.standard.string(forKey: "language")
        defer { UserDefaults.standard.set(old, forKey: "language") }
        UserDefaults.standard.set("tr", forKey: "language")
        XCTAssertEqual(Phrasing.sentence("incelemeye başlıyorum"), "İncelemeye başlıyorum.")
        XCTAssertEqual(Phrasing.sentence("Testler geçti!"), "Testler geçti!")
        XCTAssertEqual(Phrasing.sentence("bekliyorum ..."), "Bekliyorum…")
        XCTAssertEqual(Phrasing.sentence("dosyaları okudum,şimdi düzeltiyorum ,"), "Dosyaları okudum, şimdi düzeltiyorum.")
        XCTAssertEqual(Phrasing.sentence("npm test çalışıyor"), "npm test çalışıyor.")
        XCTAssertEqual(Phrasing.sentence("0.32.1 yayında: sapsız gözlükler"), "0.32.1 yayında: sapsız gözlükler.")
        XCTAssertEqual(Phrasing.sentence("  Bitti   (3 dosya) "), "Bitti (3 dosya).")
        XCTAssertEqual(Phrasing.sentence("**Önemli** nokta `burada`"), "Önemli nokta burada.")
        UserDefaults.standard.set("en", forKey: "language")
        XCTAssertEqual(Phrasing.sentence("installing packages"), "Installing packages.")
        XCTAssertEqual(Phrasing.tidy("Kod düzenliyor"), "Kod düzenliyor")
        XCTAssertEqual(Phrasing.tidy("💻 Komut: go test ./... -run x,y"), "💻 Komut: go test ./... -run x,y")
        XCTAssertEqual(Phrasing.tidy("Tamam , bitti !!"), "Tamam, bitti!")
        XCTAssertEqual(Phrasing.tidy("Düşünüyor...\n\n«merhaba»"), "Düşünüyor…\n«merhaba»")
        XCTAssertEqual(Phrasing.tidy("Okuyor: Room.swift"), "Okuyor: Room.swift")
        XCTAssertEqual(Phrasing.finish("🔄 Arkada çalışıyor"), "🔄 Arkada çalışıyor.")
        XCTAssertEqual(Phrasing.finish("Kod düzenliyor "), "Kod düzenliyor.")
        XCTAssertEqual(Phrasing.finish("Bitti!"), "Bitti!")
        XCTAssertEqual(Phrasing.finish("Düşünüyor..."), "Düşünüyor…")
        XCTAssertEqual(Phrasing.finish("Sıradaki:"), "Sıradaki:")
        XCTAssertEqual(Phrasing.finish("+12 −3"), "+12 −3")
        XCTAssertEqual(Phrasing.finish("Harika 🎉"), "Harika 🎉")
        XCTAssertEqual(Phrasing.finish("🏅 Yeni başarım: Gece kuşu\n⭐ Seviye 3!"), "🏅 Yeni başarım: Gece kuşu.\n⭐ Seviye 3!")
        XCTAssertEqual(Phrasing.finish("«Merhaba dünya»"), "«Merhaba dünya».")
        XCTAssertEqual(clip("Dosyaları okudum, şimdi düzeltiyorum", 22), "Dosyaları okudum…")
        XCTAssertEqual(clip("kısa", 22), "kısa")
        XCTAssertEqual(clip("abcdefghijklmnopqrstuvwxyz", 20), "abcdefghijklmnopqrs…")
        XCTAssertEqual(RobotModel.narratorTitle("Merhaba dünya."), "Merhaba dünya.")
    }

    func testScreenPin() {
        let screens: [ScreenPin.Screen] = [(x: 1920, primary: false), (x: 0, primary: true), (x: -1440, primary: false)]
        XCTAssertEqual(ScreenPin.order(screens), [1, 2, 0])
        XCTAssertEqual(ScreenPin.pinned(1, screens), 1)
        XCTAssertEqual(ScreenPin.pinned(3, screens), 0)
        XCTAssertNil(ScreenPin.pinned(0, screens))
        XCTAssertNil(ScreenPin.pinned(4, screens))
        XCTAssertEqual(ScreenPin.number(2, screens), 2)
        // Kimlikle sabitleme: ekranlar yeniden dizilse de aynı ekran; takılı değilse geçici olarak ana ekran
        let ids = ["B", "A", "C"]
        XCTAssertEqual(ScreenPin.resolve("C", ids, screens), 2)
        let moved: [ScreenPin.Screen] = [(x: 0, primary: true), (x: 2560, primary: false), (x: -1920, primary: false)]
        XCTAssertEqual(ScreenPin.resolve("A", ["A", "B", "C"], moved), 0)
        XCTAssertEqual(ScreenPin.resolve("X", ids, screens), 1)
        XCTAssertNil(ScreenPin.resolve("", ids, screens))
        XCTAssertNil(ScreenPin.resolve("A", ids, []))
        XCTAssertEqual(ScreenPin.selectedNumber("C", ids, screens), 2)
        XCTAssertEqual(ScreenPin.selectedNumber("", ids, screens), 0)
        XCTAssertEqual(ScreenPin.selectedNumber("X", ids, screens), -1)
        let main = RobotMenu.parse("2|lock,mute,focus,ontop,-,room,-,settings|lock,mute,focus,ontop,room,settings").main
        XCTAssertEqual(main.firstIndex(of: "screen"), (main.firstIndex(of: "ontop") ?? -9) + 1)
    }

    func testOnboardingReplayOnce() {
        XCTAssertTrue(OnboardingReplay.due(done: false, seen: nil))
        XCTAssertTrue(OnboardingReplay.due(done: true, seen: nil))
        XCTAssertFalse(OnboardingReplay.due(done: true, seen: OnboardingReplay.version))
    }

    func testMenuTitlesCapitalized() {
        XCTAssertEqual(menuTitle("Robotun odası…"), "Robotun Odası")
        XCTAssertEqual(menuTitle("Güncellemeleri denetle…"), "Güncellemeleri Denetle")
        XCTAssertEqual(menuTitle("İzni sıfırla ve yeniden iste"), "İzni Sıfırla ve Yeniden İste")
        XCTAssertEqual(menuTitle("⚠︎ Bildirimler macOS'ta kapalı — aç…"), "⚠︎ Bildirimler macOS'ta Kapalı — Aç")
        XCTAssertEqual(menuTitle("Claude: izin istesin (İzin ver / Reddet)"), "Claude: İzin İstesin (İzin Ver / Reddet)")
        Language.set(.en)
        XCTAssertEqual(menuTitle("Bring robot to this desktop"), "Bring Robot to This Desktop")
        Language.set(.tr)
    }

    func testSidebarIgnoresConversationJunk() {
        // Sohbetin içindeki yazılar (mesaj, mesaj düğmesi, kenar çubuğu düğmesi) sohbet sayılmaz: sadece bağlantısı olan satırlar
        let junk = SidebarChats.parse([
            SidebarItem(name: "", help: "running", url: nil, rect: CGRect(x: 300, y: 200, width: 8, height: 8)),
            SidebarItem(name: "You said: /Volumes/LaCie/spark", help: "", url: nil, rect: CGRect(x: 320, y: 196, width: 300, height: 20)),
            SidebarItem(name: "", help: "running", url: nil, rect: CGRect(x: 10, y: 10, width: 8, height: 8)),
            SidebarItem(name: "Sidebar", help: "", url: nil, rect: CGRect(x: 30, y: 6, width: 30, height: 20)),
        ])
        XCTAssertTrue(junk.isEmpty)
        XCTAssertEqual(SidebarChats.stripStatus("You said: merhaba"), "")
        XCTAssertEqual(SidebarChats.stripStatus("Copywriting fikirleri"), "Copywriting fikirleri")
        // Düzenlemelerde satır farkı (+N −M), odak turu
        let d = ToolDescriber.diffCounts(tool: "Edit", input: ["old_string": "a\nb\nc", "new_string": "a\nB\nB2\nc"])
        XCTAssertEqual(d?.added, 2)
        XCTAssertEqual(d?.removed, 1)
        XCTAssertEqual(ToolDescriber.diffCounts(tool: "Write", input: ["content": "x\ny\nz\n"])?.added, 3)
        let ft = FocusTimer()
        let f0 = Date()
        ft.start(now: f0)
        XCTAssertEqual(ft.minutesLeft(now: f0), 25)
        XCTAssertEqual(ft.tick(now: f0.addingTimeInterval(25 * 60)), .workDone)
        XCTAssertEqual(ft.tick(now: f0.addingTimeInterval(30 * 60)), .breakDone)
        XCTAssertEqual(ft.phase, .off)
        // Çenedeki noktalar: en fazla 4, fazlası varsa 4. noktada "+"
        XCTAssertEqual(RobotModel.extrasDots(3).dots, 3)
        XCTAssertFalse(RobotModel.extrasDots(4).plus)
        XCTAssertEqual(RobotModel.extrasDots(7).dots, 4)
        XCTAssertTrue(RobotModel.extrasDots(7).plus)
        // Claude'un biçimi: durum sadece boşlukla, büyük harfle eklenir (kullanıcının günlüğündeki gerçek adlar)
        XCTAssertEqual(SidebarChats.statusOf("SCAM OR LEGIT video konsepti Running"), .running)
        XCTAssertEqual(SidebarChats.statusOf("TelepAIth Running Includes an artifact"), .running)
        XCTAssertEqual(SidebarChats.statusOf("Spark Win Cash video Needs input"), .waiting)
        XCTAssertNil(SidebarChats.statusOf("marathon running"))
        XCTAssertEqual(SidebarChats.stripStatus("SCAM OR LEGIT video konsepti Running"), "SCAM OR LEGIT video konsepti")
        XCTAssertEqual(SidebarChats.stripStatus("TelepAIth Running Includes an artifact"), "TelepAIth")
        // Claude'un adın sonuna eklediği işaretler temizlenir
        XCTAssertEqual(SidebarChats.stripStatus("TelepAIth Includes an artifact"), "TelepAIth")
        XCTAssertEqual(SidebarChats.stripStatus("Tarif, Starred · running"), "Tarif")
        // Claude sohbetleri resmî bağlantıyla açılır
        XCTAssertEqual(SidebarChats.deepLink("https://claude.ai/chat/0b6a5e2c-1d2f-4c3b-9a8e-123456789abc?x=1")?.absoluteString,
                       "claude://claude.ai/chat/0b6a5e2c-1d2f-4c3b-9a8e-123456789abc")
        XCTAssertNil(SidebarChats.deepLink("https://claude.ai/recents"))
        XCTAssertNil(SidebarChats.deepLink("https://chatgpt.com/c/0b6a5e2c-1d2f"))
        // Açık sohbetin adı: adresi eşleşen bağlantı; yoksa seçili bağlantı; yoksa seçili satır (sekmeler sayılmaz)
        let side = [
            SidebarItem(name: "Chats", help: "", url: "https://claude.ai/recents", rect: CGRect(x: 0, y: 0, width: 100, height: 20), current: true),
            SidebarItem(name: "Code", help: "", url: nil, rect: CGRect(x: 0, y: 30, width: 100, height: 20), current: true),
            SidebarItem(name: "Video kurgusu", help: "", url: "https://claude.ai/chat/aaa", rect: CGRect(x: 0, y: 60, width: 100, height: 20)),
        ]
        XCTAssertEqual(SidebarChats.currentTitle(side, currentChat: "https://claude.ai/chat/aaa"), "Video kurgusu")
        XCTAssertNil(SidebarChats.currentTitle(side, currentChat: nil))
        // Gerçek hata (günlükten): Claude'un "…bekliyor" diye biten cevabı sohbet satırı sanılıyordu
        let reply = SidebarItem(name: "içinde üç versiyonu kurdum: bir T, iki Spark. Hepsi 1080×1920, 30 fps, tam 60 sn. Render almadım, onay bekliyor",
                                help: "", url: nil, rect: CGRect(x: 300, y: 400, width: 500, height: 20))
        XCTAssertTrue(SidebarChats.parse([reply]).isEmpty)
        let navRow = SidebarItem(name: "Spark videoları · running", help: "", url: nil, rect: CGRect(x: 10, y: 100, width: 200, height: 20))
        let picked = SidebarChats.pickSidebar([(navRow, true, false), (reply, false, true)])
        XCTAssertTrue(picked.viaNav && picked.items == [navRow])
        let noNav = SidebarChats.pickSidebar([(navRow, false, false), (reply, false, true)])
        XCTAssertTrue(!noNav.viaNav && noNav.items == [navRow])
        XCTAssertTrue(SidebarChats.isNavigation(kind: "AXLandmarkNavigation", name: "") && SidebarChats.isNavigation(kind: "", name: "Sidebar"))
        XCTAssertTrue(SidebarChats.isMainContent(kind: "AXLandmarkMain"))
        let code = [SidebarItem(name: "Klasördeki üç versiyonu karşılaştır", help: "", url: nil,
                                rect: CGRect(x: 0, y: 0, width: 200, height: 20), current: true)]
        XCTAssertEqual(SidebarChats.currentTitle(code, currentChat: nil), "Klasördeki üç versiyonu karşılaştır")
    }
}
