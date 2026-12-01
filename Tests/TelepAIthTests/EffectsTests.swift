import XCTest
@testable import TelepAIth

/// Windows'taki EffectsTests.cs'in aynısı.
final class EffectsTests: XCTestCase {
    func testEffectsPickAndReact() {
        let old = Preferences.costume
        defer { Preferences.costume = old; Effects.reset() }
        Language.set(.tr)
        XCTAssertEqual(Effects.all.count, 24)
        let cal = Calendar.current
        func day(_ y: Int, _ m: Int, _ d: Int, _ h: Int = 12) -> Date { cal.date(from: DateComponents(year: y, month: m, day: d, hour: h))! }
        XCTAssertEqual(Effects.season(day(2026, 12, 10)), "winter")
        XCTAssertEqual(Effects.season(day(2027, 4, 2)), "rainbow")
        XCTAssertEqual(Effects.season(day(2027, 7, 1)), "sun")
        XCTAssertEqual(Effects.season(day(2026, 11, 26)), "leaves")
        XCTAssertEqual(Effects.season(day(2026, 12, 31)), "confetti")
        XCTAssertEqual(Effects.season(day(2027, 2, 14)), "hearts")
        XCTAssertEqual(Effects.feeling("Sevgilime bir aşk mektubu yaz"), "hearts")
        XCTAssertEqual(Effects.feeling("Tebrikler, başardık!"), "confetti")
        XCTAssertNil(Effects.feeling("README'yi düzelt"))

        let t0 = day(2027, 7, 1)
        Effects.reset()
        Preferences.costume = "rainbow"
        XCTAssertEqual(Effects.visible(t0, working: false)?.id, "rainbow")
        Preferences.costume = "off"
        XCTAssertNil(Effects.visible(t0, working: true))
        XCTAssertNil(Effects.hear("seni seviyorum", now: t0))
        Preferences.costume = "auto"
        XCTAssertNil(Effects.visible(t0, working: false))
        XCTAssertEqual(Effects.visible(t0, working: true)?.id, "sun")
        XCTAssertEqual(Effects.visible(t0.addingTimeInterval(20), working: false)?.alpha, 1)
        let half = Effects.visible(t0.addingTimeInterval(30), working: false)?.alpha ?? 0
        XCTAssertTrue(half > 0.4 && half < 0.6)
        XCTAssertNil(Effects.visible(t0.addingTimeInterval(40), working: false))
        XCTAssertEqual(Effects.hear("Sevgilim için şiir", now: t0.addingTimeInterval(100)), "hearts")
        XCTAssertEqual(Effects.visible(t0.addingTimeInterval(110), working: false)?.id, "hearts")
        XCTAssertEqual(Effects.visible(t0.addingTimeInterval(131), working: false)?.id, "sun")
        XCTAssertTrue(Effects.winterCostume(day(2027, 1, 10)) && !Effects.winterCostume(day(2027, 7, 1)))
        Effects.reset()
        Effects.kick(1, now: t0)
        XCTAssertGreaterThan(Effects.energy(t0, working: false), 0.99)
        let later = Effects.energy(t0.addingTimeInterval(1), working: false)
        XCTAssertTrue(later > 0.1 && later < 0.3)
        XCTAssertLessThan(Effects.energy(t0.addingTimeInterval(5), working: false), 0.01)
    }

    func testEffectsByChatTopic() {
        let oldCostume = Preferences.costume, oldTopic = Preferences.topicEffects
        defer { Preferences.costume = oldCostume; Preferences.topicEffects = oldTopic; Effects.reset() }
        XCTAssertTrue(Effects.topics.allSatisfy { t in Effects.all.contains { $0.id == t.effect } })
        XCTAssertEqual(Effects.fold("İSTANBUL (Kod)"), " istanbul  kod  ")
        XCTAssertEqual(Effects.topic("SCAM OR LEGIT video konsepti"), "spotlights")
        XCTAssertEqual(Effects.topic("Düzenliyor: RobotView.swift +12 −3"), "code")
        XCTAssertEqual(Effects.topic("Yeni şarkı sözleri ve melodi"), "notes")
        XCTAssertEqual(Effects.topic("Spark playable oyun reklamı"), "pixels")
        XCTAssertEqual(Effects.topic("Aylık bütçe ve fiyat tablosu"), "coins")
        XCTAssertEqual(Effects.topic("Kuantum fiziği nedir?"), "atoms")
        XCTAssertNil(Effects.topic("performans ve description"))
        XCTAssertNil(Effects.topic("README'yi düzelt"))

        let t0 = Calendar.current.date(from: DateComponents(year: 2027, month: 7, day: 1, hour: 12))!
        Effects.reset()
        Preferences.topicEffects = true
        Effects.learn("claude/a", title: "SCAM OR LEGIT video konsepti", text: "Düşünüyor…")
        XCTAssertEqual(Effects.chatTopic("claude/a"), "spotlights")
        Effects.learn("claude/a", title: nil, text: "Düzenliyor: main.swift")
        XCTAssertEqual(Effects.chatTopic("claude/a"), "spotlights")
        Effects.learn("claude/a", title: nil, text: "Komut: swift build && git commit")
        XCTAssertEqual(Effects.chatTopic("claude/a"), "code")
        XCTAssertEqual(Effects.stableHash("claude/abc"), 2383811112)
        XCTAssertEqual(Effects.chatEffect("claude/abc", now: t0), "sun")
        XCTAssertEqual(Effects.chatEffect("chatgpt/x-1", now: t0), "aurora")
        XCTAssertEqual(Effects.chatEffect("claude/a", now: t0), "code")
        Preferences.costume = "auto"
        XCTAssertEqual(Effects.visible(t0, working: true, chat: "claude/a")?.id, "code")
        XCTAssertEqual(Effects.visible(t0, working: true)?.id, "sun")
        Preferences.topicEffects = false
        XCTAssertNil(Effects.chatEffect("claude/a", now: t0))
        XCTAssertEqual(Effects.visible(t0, working: true, chat: "claude/a")?.id, "sun")
        Preferences.topicEffects = true

        Effects.reset()
        Preferences.costume = "rainbow"
        let l0 = Effects.layers(t0, working: false)
        XCTAssertTrue(l0.count == 1 && l0[0].id == "rainbow" && l0[0].alpha < 0.01)
        XCTAssertEqual(Effects.layers(t0.addingTimeInterval(2), working: false).first?.alpha, 1)
        Preferences.costume = "sun"
        let l2 = Effects.layers(t0.addingTimeInterval(3), working: false)
        XCTAssertTrue(l2.count == 2 && l2[0].id == "rainbow" && l2[0].alpha > 0.99 && l2[1].id == "sun")
        let l3 = Effects.layers(t0.addingTimeInterval(3.8), working: false)
        XCTAssertTrue(l3.count == 2 && abs(l3[0].alpha - 0.5) < 0.01 && abs(l3[1].alpha - 0.5) < 0.01)
        let l4 = Effects.layers(t0.addingTimeInterval(5), working: false)
        XCTAssertTrue(l4.count == 1 && l4[0].id == "sun" && l4[0].alpha > 0.99)
    }
}
