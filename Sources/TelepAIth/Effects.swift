import Foundation

/// Efektler (Windows'ta TelepAIth.Core/Effects.cs, aynı kurallar): robotun çevresinde kar, güneş, gökkuşağı…
/// Robot ses çıkaran bir an yaşayınca (bitti, seni bekliyor, hata, kutlama) efekt canlanır; çalışırken hafifçe atar.
/// Otomatik mod: gösterilen sohbetin konusuna göre seçer (kod → kod yağmuru, video → sahne ışıkları…), konusu belli değilse
/// sohbete özgü bir efekt ya da mevsiminki; sohbette bir duygu geçerse (aşk, kutlama…) ona göre tepki verir.
/// Robot bir şey yaparken görünür, boşta kalınca yavaşça söner (sakin çizim bozulmasın). Efekt değişince yumuşakça geçer.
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

    static var isAuto: Bool { ["auto", ""].contains(Preferences.costume) }

    // MARK: Mevsim ve özel günler

    /// Mevsim: winter, spring, summer, autumn
    static func seasonKey(_ now: Date) -> String {
        switch Calendar.current.component(.month, from: now) {
        case 12, 1, 2: return "winter"
        case 3, 4, 5: return "spring"
        case 6, 7, 8: return "summer"
        default: return "autumn"
        }
    }

    /// Otomatik modda günün efekti: yılbaşı konfeti, sevgililer günü kalp, yoksa mevsimi (kar, gökkuşağı, güneş, yaprak)
    static func season(_ now: Date) -> String {
        let c = Calendar.current.dateComponents([.month, .day], from: now)
        if (c.month == 12 && c.day == 31) || (c.month == 1 && c.day == 1) { return "confetti" }
        if c.month == 2 && c.day == 14 { return "hearts" }
        switch seasonKey(now) {
        case "winter": return "winter"
        case "spring": return "rainbow"
        case "summer": return "sun"
        default: return "leaves"
        }
    }

    /// Mevsim geçişinde robotun söylediği
    static func seasonGreeting(_ key: String) -> String {
        switch key {
        case "winter": return "❄️ " + loc("Kış geldi! Kar yağdırıyorum.", "Winter is here! Let it snow.")
        case "spring": return "🌈 " + loc("Bahar geldi! Gökkuşağı çıktı.", "Spring is here! Rainbow's out.")
        case "summer": return "☀️ " + loc("Yaz geldi! Güneş açtı.", "Summer is here! The sun is out.")
        default: return "🍂 " + loc("Sonbahar geldi! Yapraklar dökülüyor.", "Autumn is here! Leaves are falling.")
        }
    }

    /// Kış beresi: elle "Kış" seçildiyse ya da otomatikte kış mevsimiyse (şapka takılı değilken)
    static func winterCostume(_ now: Date = Date()) -> Bool {
        Preferences.costume == "winter" || (isAuto && seasonKey(now) == "winter")
    }

    // MARK: Duygular (otomatik mod)

    private static let feelings: [(effect: String, words: [String])] = [
        ("hearts", ["aşk", "aşık", "seviyorum", "sevgilim", "sevgilime", "romantik", "evlilik teklifi", "❤", "💕", "💖", "😍", "🥰",
                    "i love you", "love you", "my love", "valentine", "sweetheart", "romantic", "girlfriend", "boyfriend"]),
        ("confetti", ["tebrik", "kutlu olsun", "doğum günü", "yaşasın", "başardık", "başardım", "yayına aldık", "🎉", "🥳",
                      "congrat", "birthday", "hooray", "we did it", "celebrat", "we shipped", "launched"]),
        ("rain", ["üzgünüm", "çok üzgün", "üzüldüm", "ağlıyorum", "moralim bozuk", "kötü hissediyorum", "😢", "😭",
                  "i'm sad", "so sad", "crying", "heartbroken", "depressed"]),
        ("stars", ["harika", "muhteşem", "mükemmel", "efsane", "şahane", "bravo", "✨", "🤩",
                   "amazing", "awesome", "wonderful", "brilliant", "fantastic"]),
        ("fireflies", ["iyi geceler", "tatlı rüyalar", "good night", "sweet dreams"]),
    ]

    /// Metinde bir duygu geçiyor mu? (aşk → kalpler, kutlama → konfeti, üzüntü → yağmur, övgü → yıldızlar)
    static func feeling(_ text: String?) -> String? {
        guard let text = text, !text.trimmingCharacters(in: .whitespaces).isEmpty else { return nil }
        let low = text.lowercased()
        return feelings.first { f in f.words.contains { low.contains($0) } }?.effect
    }


    // MARK: Sohbetin konusu (otomatik mod)

    /// Konu → efekt. Sohbetin adında, isteğinde, araç yazılarında ve son mesajında geçen kelimeler sayılır.
    /// Baştaki/sondaki boşluk kelime sınırı demek (" api" "rapid" içinde eşleşmesin). Eşitlikte listede önce gelen kazanır.
    /// Windows'ta Effects.Topics (aynı liste, aynı sıra).
    static let topics: [(effect: String, words: [String])] = [
        ("code", [" kod", "yazılım", "code", "coding", " bug", "debug", "refactor", "fonksiyon", "function", "derle", "compile", " build", "commit", " merge", "pull request", "github", "python", "swift", "javascript", "typescript", " react", " html", " css", " sql", " api", " script", "terminal", " npm", ".swift", ".py", ".js", ".ts", ".cs", ".json", ".yml", "xcode", "backend", "frontend", "database", "veritabanı", "regex", "algoritma", "algorithm", "düzenliyor:", "yazıyor:", "komut:", "command:", "testler", " tests", "programla", "programming", "developer", "geliştirici"]),
        ("spotlights", ["video", " film", "sinema", "kurgu", "montaj", "render", "youtube", "reels", "tiktok", "shorts", "senaryo", "sahne", "çekim", "kamera", "camera", "vlog", "premiere", "after effects", "davinci", "belgesel", "trailer", "fragman", "thumbnail", "movie", "cinema", "footage", " scene", "storyboard", "stüdyo", "yönetmen", "director", "netflix", "animasyon", "animation", "sunum", "presentation"]),
        ("notes", ["müzik", "şarkı", "melodi", "beste", "albüm", "spotify", "playlist", "podcast", "gitar", "piyano", "konser ", "konseri", "nota ", "notalar", "music", " song", "melody", "lyrics", "album", "guitar", "piano", "concert", "singer", "şarkıcı", " beat", "soundtrack", "müzisyen", "remix", " dj ", " rap ", "🎵", "🎶"]),
        ("pixels", [" oyun", "game", "gaming", "playable", " unity", "unreal", "godot", "roblox", "minecraft", "fortnite", "steam ", "playstation", "xbox", "nintendo", "konsol", "8-bit", "piksel", "pixel", "sprite", " rpg", " fps", "gamer", "oyuncu", " skor", "puzzle", "bulmaca", "satranç", "chess", "tetris", "arcade", "🎮", "👾"]),
        ("coins", [" para ", " parayı", " parası", "kazanç", "satış", "fiyat", "bütçe", "maaş", "fatura", "yatırım", "borsa", "kripto", "bitcoin", "dolar", " euro ", " tl ", "₺", " ciro", "muhasebe", "vergi", "harcama", "abonelik", "ödeme", "money", "revenue", " sales", "price", "pricing", "budget", "salary", "invoice", "invest", "stock market", "crypto", "profit", "income", "finance", "finans", "banka", " bank", "€", "💰", "💸"]),
        ("paint", ["tasarım", "dizayn", "design", "çizim", "resim", " boya", " renk", "palet", "logo ", "logosu", "logoyu", "illüstrasyon", "illustration", "figma", "photoshop", "illustrator", "canva", "poster", "afiş", " font", "tipografi", "typography", " ui ", " ux", "mockup", "sanat", " art ", "artwork", "painting", "drawing", "sketch", "eskiz", " color", " colour", "branding", "marka", "görsel", "banner", "🎨"]),
        ("ideas", ["fikir", "fikr", "beyin fırtınası", "brainstorm", " idea", "ilham", "inspiration", "yaratıcı", "creative", "konsept", "concept", "strateji", "strategy", "inovasyon", "innovation", " icat", "invent ", "invention", "aklıma", "ne yapsak", "girişim", "startup", "💡"]),
        ("atoms", ["bilim", "science", "fizik", "physics", "kimya", "chemistry", "biyoloji", "biology", "matematik", " math", "formül", "formula", " deney ", "experiment", "araştırma", "research", " atom", "molekül", "molecule", "kuantum", "quantum", "nöron", "neural", "yapay zeka", "yapay zekâ", "machine learning", "makine öğrenme", " ai ", " llm", " dna", "genetik", "genetic", "laboratuvar", " lab ", "teori", "theory", "denklem", "equation", "istatistik", "statistics", "veri analizi", "data science", "🔬", "🧪"]),
        ("meteors", ["uzay", "roket", "gezegen", "astronomi", "astronomy", " nasa", "spacex", "galaksi", "galaxy", " space ", "rocket", "planet", "astronot", "astronaut", "yörünge", " orbit", "lansman", " launch", "kayan yıldız", "shooting star", "dilek tut", "make a wish", "🚀", "🌠"]),
        ("steam", ["kahve", "coffee", " çay", "espresso", "latte", "cappuccino", "yemek", "tarif", "recipe", "cooking", "pişir", "mutfak", "kitchen", "çorba", " soup", "kahvaltı", "breakfast", "yorgun", " tired", "uykusuz", "sleepy", "günaydın", "good morning", "restoran", "restaurant", " food", "baking", "pizza", "burger", "☕"]),
        ("clouds", ["seyahat", "tatil", "uçak", "uçuş", "travel", " trip ", "vacation", "holiday", "flight", "airport", "havalimanı", " otel", "hotel", "hava durumu", "weather", "bulut", "clouds", "gökyüzü", " sky ", " vize", " visa", "pasaport", "passport", "valiz", "bavul", "itinerary", "✈", "☁"]),
        ("sakura", ["çiçek", "flower", "ilkbahar", "baharda", " bahar ", "japon", "japan", "sakura", " doğa", "nature", "bahçe", "garden", "bitki", " plant", "meditasyon", "meditation", " yoga", "huzur", " calm", "relax", "rahatla", " lale", "tulip", "anime", "manga ", "tokyo", "kyoto", " zen", "🌸", "🌷"]),
        ("sparks", ["acil", "urgent", "yangın", " alev", " ateş", " fire ", "flame", "emergency", " asap", "çöktü", "crash", "kriz", "patladı", "kıvılcım", "spark", "elektrik", "electric", "enerji", "energy", " hype", "⚡", "🔥"]),
        ("bubbles", ["deniz", "okyanus", "ocean", " sea ", "yüzme", " swim", "balık", " fish", "akvaryum", "aquarium", "su altı", "underwater", "dalış", "diving", "sabun", " soap", "köpük", "banyo", "🐠", "🌊"]),
        ("sun", ["güneş", "summer", "yaz tatili", "sıcak", "sunny", "sunshine", "solar", "plaj", "beach", "☀"]),
        ("winter", [" kar ", "kayak", " ski ", "skiing", "snow", " kış", "winter", "noel", "christmas", "kardan adam", "soğuk", " cold", "❄", "⛄"]),
        ("rainbow", ["gökkuşağı", "rainbow", "unicorn", "renkli", "colorful", "🌈", "🦄"]),
        ("aurora", ["kuzey ışıkları", "aurora", "norveç", "norway", "izlanda", "iceland", "finlandiya", "finland", "laponya", "lapland", "arktik", "arctic", "kutup", " polar"]),
        ("stars", ["yıldız", " stars", "starry", "gece gökyüzü", "night sky", "astroloji", "astrology", " burç", "zodiac", "takımyıldız", "constellation", "teleskop", "telescope", "⭐"]),
        ("hearts", ["sevgili", "düğün", "wedding", "nişan", "evlilik", "marriage", "ilişki", "relationship", "flört", "dating", "romantik", "romance", "valentine", "anneler günü", "mother's day", "bebek", " baby"]),
        ("fireflies", [" kamp ", "kamping", "camping", " gece", "night", "uyku", " sleep", "rüya", "dream", "masal", "bedtime", "ninni", "lullaby", "🌙"]),
        ("rain", ["yağmur", "rainy", "raining", " rain ", "fırtına", " storm", "şemsiye", "umbrella", "hüzün", "melankoli", "melancholy"]),
        ("leaves", ["sonbahar", "autumn", "yaprak", " leaf", "leaves", " orman", "forest", "halloween", "cadılar bayramı", "balkabağı", "pumpkin", "thanksgiving", "🍂", "🍁"]),
        ("confetti", [" parti ", "partisi", " party", "kutlama", "celebration", "doğum günü", "birthday", "yılbaşı", "new year", "festival", "mezuniyet", "graduation", "davet", "invitation", "🎉", "🥳"]),
    ]

    /// Karşılaştırma için: küçük harf, Türkçe İ düzeltmesi, bazı noktalama boşluk, başta ve sonda boşluk
    static func fold(_ text: String) -> String {
        let blank = Set("«»\"()[]{}<>,;!?|*#_/\n\t\r".unicodeScalars)
        var scalars = String.UnicodeScalarView()
        for u in text.replacingOccurrences(of: "İ", with: "i").lowercased().unicodeScalars where u != "\u{307}" {
            scalars.append(blank.contains(u) ? " " : u)
        }
        return " " + String(scalars) + " "
    }

    /// Metinde her konudan kaç farklı kelime geçiyor
    static func topicScores(_ text: String?) -> [String: Double] {
        guard let text = text, !text.trimmingCharacters(in: .whitespacesAndNewlines).isEmpty else { return [:] }
        let low = fold(text)
        var out: [String: Double] = [:]
        for t in topics {
            let n = t.words.filter { low.contains($0) }.count
            if n > 0 { out[t.effect, default: 0] += Double(n) }
        }
        return out
    }

    /// En yüksek puanlı konu (eşitlikte listede önce gelen)
    private static func best(_ scores: [String: Double]) -> String? {
        var pick: String?
        var top = 0.0
        for t in topics {
            let v = scores[t.effect] ?? 0
            if v > top { top = v; pick = t.effect }
        }
        return pick
    }

    /// Metnin konusu (efekt kimliği) ya da nil
    static func topic(_ text: String?) -> String? { best(topicScores(text)) }

    private static var chatScores: [String: [String: Double]] = [:]
    private static var chatTopics: [String: String] = [:]
    private static var chatOrder: [String] = []

    /// Bir sohbette geçen metni dinle (anahtar "kaynak/oturum"; başlık iki kat sayılır). Puanlar birikir, eskiler yavaşça söner;
    /// konu ancak yenisi belirgin öne geçince değişir (efekt titreşmesin).
    static func learn(_ chat: String, title: String?, text: String?) {
        var scores = chatScores[chat] ?? [:]
        for k in Array(scores.keys) { scores[k] = (scores[k] ?? 0) * 0.9 }
        for (k, v) in topicScores(title) { scores[k, default: 0] += 2 * v }
        for (k, v) in topicScores(text.map { String($0.prefix(400)) }) { scores[k, default: 0] += v }
        chatScores[chat] = scores
        if !chatOrder.contains(chat) {
            chatOrder.append(chat)
            if chatOrder.count > 80 {
                let old = chatOrder.removeFirst()
                chatScores[old] = nil
                chatTopics[old] = nil
            }
        }
        guard let top = best(scores) else { return }
        let value = scores[top] ?? 0
        if let current = chatTopics[chat] {
            if top != current && value >= (scores[current] ?? 0) + 1.5 { chatTopics[chat] = top }
        } else if value >= 1 {
            chatTopics[chat] = top
        }
    }

    /// Öğrenilmiş konu (test ve hata ayıklama için)
    static func chatTopic(_ chat: String) -> String? { chatTopics[chat] }

    /// Konu bulunmayan sohbetlere sabit bir seçim için: UTF-8 baytları üzerinde djb2 (Windows'ta aynı sonuç)
    static func stableHash(_ s: String) -> UInt32 {
        var h: UInt32 = 5381
        for b in s.utf8 { h = h &* 33 &+ UInt32(b) }
        return h
    }

    /// Sohbete göre efekt: konusu bilinen sohbette konunun efekti; bilinmiyorsa o sohbete özgü sabit bir seçim
    /// (mevsiminki daha sık). Ayar kapalıysa ya da sohbet yoksa nil (mevsim).
    static func chatEffect(_ chat: String?, now: Date = Date()) -> String? {
        guard Preferences.topicEffects, let chat = chat, !chat.isEmpty else { return nil }
        if let t = chatTopics[chat] { return t }
        let s = season(now)
        let pool = [s, s, "stars", "fireflies", "bubbles", "aurora", "clouds", "meteors"]
        return pool[Int(stableHash(chat) % UInt32(pool.count))]
    }

    private static let reactSeconds = 30.0, staySeconds = 25.0, fadeSeconds = 10.0
    private static var reaction: String?
    private static var reactionAt: Date?
    private static var lastActive: Date?

    /// Sohbette geçen metni dinle (sadece otomatik modda): bir duygu varsa 30 sn o efekt
    @discardableResult
    static func hear(_ text: String?, now: Date = Date()) -> String? {
        guard isAuto, let f = feeling(text) else { return nil }
        reaction = f
        reactionAt = now
        kick(1, now: now)
        return f
    }

    /// Şu an çizilecek efekt ve görünürlüğü (0…1). working: robot çalışıyor (otomatik modda efekt açık kalır).
    /// chat: gösterilen sohbet ("kaynak/oturum"); otomatik modda efekt onun konusuna göre seçilir.
    static func visible(_ now: Date = Date(), working: Bool, chat: String? = nil) -> (id: String, alpha: Double)? {
        let mode = Preferences.costume
        if mode == "off" { return nil }
        if !isAuto { return all.contains { $0.id == mode } ? (mode, 1) : nil }
        if working { lastActive = now }
        if let r = reaction, let at = reactionAt, now.timeIntervalSince(at) >= 0, now.timeIntervalSince(at) < reactSeconds { return (r, 1) }
        guard let last = [lastActive, kickAt, reactionAt].compactMap({ $0 }).max() else { return nil }
        let idle = now.timeIntervalSince(last)
        let alpha = Swift.min(1, Swift.max(0, 1 - (idle - staySeconds) / fadeSeconds))
        return alpha <= 0 ? nil : (chatEffect(chat, now: now) ?? season(now), alpha)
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

    /// Çizilecek katmanlar: efekt değişince (sohbet değişti, duygu geçti, elle seçildi) yenisi yavaşça belirir,
    /// önceki yavaşça söner. Sadece robotun çizimi çağırır (her karede bir kez).
    static func layers(_ now: Date = Date(), working: Bool, chat: String? = nil) -> [Layer] {
        let v = visible(now, working: working, chat: chat)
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

    /// Test için: tepki ve etkinlik geçmişini sil
    static func reset() {
        reaction = nil
        reactionAt = nil
        lastActive = nil
        kickAt = nil
        kickStrength = 0
        chatScores = [:]
        chatTopics = [:]
        chatOrder = []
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
