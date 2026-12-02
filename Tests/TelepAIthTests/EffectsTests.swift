import XCTest
@testable import TelepAIth

/// Windows'taki EffectsTests.cs'in aynısı.
final class EffectsTests: XCTestCase {
    func testEffectsPick() {
        let old = Preferences.costume
        defer { Preferences.costume = old; Effects.reset() }
        Language.set(.tr)
        XCTAssertEqual(Effects.all.count, 24)
        let t0 = Calendar.current.date(from: DateComponents(year: 2027, month: 7, day: 1, hour: 12))!
        Effects.reset()
        // Efekti kişi seçer: seçili olan hep görünür, "off" ve eski "auto" kapalı
        Preferences.costume = "rainbow"
        XCTAssertEqual(Effects.visible(t0, working: false)?.id, "rainbow")
        XCTAssertEqual(Effects.visible(t0, working: false)?.alpha, 1)
        Preferences.costume = "off"
        XCTAssertNil(Effects.visible(t0, working: true))
        Preferences.costume = "auto"
        XCTAssertNil(Effects.visible(t0, working: true))
        XCTAssertNil(Effects.selected)
        XCTAssertFalse(Effects.winterCostume(t0))
        Preferences.costume = "winter"
        XCTAssertTrue(Effects.winterCostume(t0))
        Effects.reset()
        Effects.kick(1, now: t0)
        XCTAssertGreaterThan(Effects.energy(t0, working: false), 0.99)
        let later = Effects.energy(t0.addingTimeInterval(1), working: false)
        XCTAssertTrue(later > 0.1 && later < 0.3)
        XCTAssertLessThan(Effects.energy(t0.addingTimeInterval(5), working: false), 0.01)
    }

    func testEffectsCrossfade() {
        let old = Preferences.costume
        defer { Preferences.costume = old; Effects.reset() }
        let t0 = Calendar.current.date(from: DateComponents(year: 2027, month: 7, day: 1, hour: 12))!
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
