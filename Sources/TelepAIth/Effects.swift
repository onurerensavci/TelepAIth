import Foundation

/// Efektler (Windows'ta TelepAIth.Core/Effects.cs, aynı kurallar): robotun çevresinde kar, güneş, gökkuşağı…
/// Robot ses çıkaran bir an yaşayınca (bitti, seni bekliyor, hata, kutlama) efekt canlanır; çalışırken hafifçe atar.
/// Efekti kişi kendi seçer (otomatik mod 0.31.0'da kalktı); efekt değişince yumuşakça geçer.
enum Effects {
    struct Effect: Identifiable {
        let id: String
        let name: String
    }

    static var all: [Effect] {
        [
            Effect(id: "winter", name: loc("Kış (kar ve bere)", "Winter (snow and beanie)")),
            Effect(id: "sun", name: loc("Güneş", "Sun")),
            Effect(id: "rainbow", name: loc("Gökkuşağı", "Rainbow")),
            Effect(id: "aurora", name: loc("Kuzey ışıkları", "Northern lights")),
            Effect(id: "stars", name: loc("Yıldızlar", "Stars")),
            Effect(id: "hearts", name: loc("Kalpler", "Hearts")),
            Effect(id: "bubbles", name: loc("Baloncuklar", "Bubbles")),
            Effect(id: "fireflies", name: loc("Ateş böcekleri", "Fireflies")),
            Effect(id: "rain", name: loc("Yağmur", "Rain")),
            Effect(id: "leaves", name: loc("Sonbahar yaprakları", "Autumn leaves")),
            Effect(id: "confetti", name: loc("Konfeti", "Confetti")),
            Effect(id: "code", name: loc("Kod yağmuru", "Code rain")),
            Effect(id: "notes", name: loc("Müzik notaları", "Music notes")),
            Effect(id: "coins", name: loc("Altın paralar", "Gold coins")),
            Effect(id: "meteors", name: loc("Kayan yıldızlar", "Shooting stars")),
            Effect(id: "pixels", name: loc("Pikseller", "Pixels")),
            Effect(id: "spotlights", name: loc("Sahne ışıkları", "Spotlights")),
            Effect(id: "paint", name: loc("Boya damlaları", "Paint splashes")),
            Effect(id: "ideas", name: loc("Fikir ampulleri", "Light bulbs")),
            Effect(id: "sparks", name: loc("Kıvılcımlar", "Sparks")),
            Effect(id: "steam", name: loc("Kahve buharı", "Coffee steam")),
            Effect(id: "clouds", name: loc("Bulutlar", "Clouds")),
            Effect(id: "atoms", name: loc("Atom", "Atoms")),
            Effect(id: "sakura", name: loc("Sakura", "Cherry blossoms")),
        ]
    }

    static func name(_ id: String) -> String { all.first { $0.id == id }?.name ?? id }

    /// Arkada çizilenler (robotun arkasında parlar); diğerleri önünde uçuşur.
    static func isBackground(_ id: String) -> Bool { ["sun", "rainbow", "aurora", "spotlights", "clouds", "atoms"].contains(id) }

    /// Seçili efekt (Robotun odası → Efektler): bir efekt kimliği ya da nil (kapalı). Eski "otomatik" seçimi kapalı sayılır.
    static var selected: String? {
        let mode = Preferences.costume
        return all.contains { $0.id == mode } ? mode : nil
    }

    /// Kış beresi: "Kış" efekti seçiliyken (şapka takılı değilse)
    static func winterCostume(_ now: Date = Date()) -> Bool { Preferences.costume == "winter" }

    /// Şu an çizilecek efekt ve görünürlüğü: seçili efekt hep görünür
    static func visible(_ now: Date = Date(), working: Bool) -> (id: String, alpha: Double)? {
        selected.map { ($0, 1) }
    }

    // MARK: Yumuşak geçiş

    struct Layer: Identifiable, Equatable {
        let id: String
        let alpha: Double
    }

    static let crossfadeSeconds = 1.6
    private static var shownID: String?
    private static var fadingID: String?
    private static var fadingAlpha = 0.0
    private static var lastAlpha = 0.0
    private static var switchedAt = Date.distantPast

    /// Çizilecek katmanlar: efekt değişince yenisi yavaşça belirir, önceki yavaşça söner.
    /// Sadece robotun çizimi çağırır (her karede bir kez).
    static func layers(_ now: Date = Date(), working: Bool) -> [Layer] {
        let v = visible(now, working: working)
        if v?.id != shownID {
            let p = Swift.min(1, Swift.max(0, now.timeIntervalSince(switchedAt) / crossfadeSeconds))
            if let old = shownID {
                fadingID = old
                fadingAlpha = lastAlpha * p
            }
            shownID = v?.id
            switchedAt = now
            if fadingID == shownID { fadingID = nil }
        }
        lastAlpha = v?.alpha ?? 0
        let p = Swift.min(1, Swift.max(0, now.timeIntervalSince(switchedAt) / crossfadeSeconds))
        var out: [Layer] = []
        if let f = fadingID, p < 1, fadingAlpha * (1 - p) > 0.001 { out.append(Layer(id: f, alpha: fadingAlpha * (1 - p))) }
        if let v = v { out.append(Layer(id: v.id, alpha: v.alpha * p)) }
        return out
    }

    /// Test için: geçiş ve vuruş durumunu sil
    static func reset() {
        kickAt = nil
        kickStrength = 0
        shownID = nil
        fadingID = nil
        fadingAlpha = 0
        lastAlpha = 0
        switchedAt = .distantPast
    }

    // MARK: Canlılık

    private static var kickAt: Date?
    private static var kickStrength = 0.0

    /// Robot ses çıkaran bir an yaşadı (ses kapalı olsa da): efekt bir an canlansın.
    static func kick(_ strength: Double, now: Date = Date()) {
        if strength >= energy(now, working: false) {
            kickAt = now
            kickStrength = Swift.min(1, Swift.max(0, strength))
        }
    }

    /// Efektin canlılığı 0…1: son andan beri sönen vuruş; çalışırken hafif nabız.
    static func energy(_ now: Date = Date(), working: Bool) -> Double {
        var pulse = 0.0
        if let at = kickAt {
            let age = now.timeIntervalSince(at)
            if age >= 0 { pulse = kickStrength * exp(-age * 1.6) }
        }
        let beat = working ? 0.22 + 0.12 * sin(now.timeIntervalSince1970 * 5) : 0
        return Swift.min(1, Swift.max(0, Swift.max(pulse, beat)))
    }

    /// Sesin adına göre vuruş gücü (Glass bitti, Hero kutlama, Ping bekliyor, Basso hata).
    static func strength(_ sound: String) -> Double {
        switch sound {
        case "Glass", "Hero": return 1
        case "Ping": return 0.8
        default: return 0.6
        }
    }
}
