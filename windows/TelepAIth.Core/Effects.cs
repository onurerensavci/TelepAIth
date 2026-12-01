using static TelepAIth.Core.Text;

namespace TelepAIth.Core;

/// <summary>
/// Efektler (Mac'te Effects.swift, aynı kurallar): robotun çevresinde kar, güneş, gökkuşağı…
/// Robot ses çıkaran bir an yaşayınca (bitti, seni bekliyor, hata, kutlama) efekt canlanır; çalışırken hafifçe atar.
/// Otomatik mod: gösterilen sohbetin konusuna göre seçer (kod → kod yağmuru, video → sahne ışıkları…), konusu belli değilse
/// sohbete özgü bir efekt ya da mevsiminki; sohbette bir duygu geçerse (aşk, kutlama…) ona göre tepki verir.
/// Robot bir şey yaparken görünür, boşta kalınca yavaşça söner (sakin çizim bozulmasın). Efekt değişince yumuşakça geçer.
/// </summary>
public static class Effects
{
    public static readonly (string Id, Func<string> Name)[] All =
    {
        ("winter", () => L("Kış (kar ve bere)", "Winter (snow and beanie)")),
        ("sun", () => L("Güneş", "Sun")),
        ("rainbow", () => L("Gökkuşağı", "Rainbow")),
        ("aurora", () => L("Kuzey ışıkları", "Northern lights")),
        ("stars", () => L("Yıldızlar", "Stars")),
        ("hearts", () => L("Kalpler", "Hearts")),
        ("bubbles", () => L("Baloncuklar", "Bubbles")),
        ("fireflies", () => L("Ateş böcekleri", "Fireflies")),
        ("rain", () => L("Yağmur", "Rain")),
        ("leaves", () => L("Sonbahar yaprakları", "Autumn leaves")),
        ("confetti", () => L("Konfeti", "Confetti")),
        ("code", () => L("Kod yağmuru", "Code rain")),
        ("notes", () => L("Müzik notaları", "Music notes")),
        ("coins", () => L("Altın paralar", "Gold coins")),
        ("meteors", () => L("Kayan yıldızlar", "Shooting stars")),
        ("pixels", () => L("Pikseller", "Pixels")),
        ("spotlights", () => L("Sahne ışıkları", "Spotlights")),
        ("paint", () => L("Boya damlaları", "Paint splashes")),
        ("ideas", () => L("Fikir ampulleri", "Light bulbs")),
        ("sparks", () => L("Kıvılcımlar", "Sparks")),
        ("steam", () => L("Kahve buharı", "Coffee steam")),
        ("clouds", () => L("Bulutlar", "Clouds")),
        ("atoms", () => L("Atom", "Atoms")),
        ("sakura", () => L("Sakura", "Cherry blossoms")),
    };

    public static string Name(string id) => All.FirstOrDefault(e => e.Id == id).Name?.Invoke() ?? id;

    /// <summary>Arkada çizilenler (robotun arkasında parlar); diğerleri önünde uçuşur.</summary>
    public static bool IsBackground(string id) => id is "sun" or "rainbow" or "aurora" or "spotlights" or "clouds" or "atoms";

    public static bool IsAuto => Prefs.Costume is "auto" or "";

    // MARK: Mevsim ve özel günler

    /// <summary>Mevsim: winter, spring, summer, autumn</summary>
    public static string SeasonKey(DateTime now) => now.Month switch
    {
        12 or 1 or 2 => "winter",
        3 or 4 or 5 => "spring",
        6 or 7 or 8 => "summer",
        _ => "autumn",
    };

    /// <summary>Otomatik modda günün efekti: yılbaşı konfeti, sevgililer günü kalp, yoksa mevsimi (kar, gökkuşağı, güneş, yaprak)</summary>
    public static string Season(DateTime now) => now switch
    {
        { Month: 12, Day: 31 } or { Month: 1, Day: 1 } => "confetti",
        { Month: 2, Day: 14 } => "hearts",
        _ => SeasonKey(now) switch { "winter" => "winter", "spring" => "rainbow", "summer" => "sun", _ => "leaves" },
    };

    /// <summary>Mevsim geçişinde robotun söylediği</summary>
    public static string SeasonGreeting(string key) => key switch
    {
        "winter" => "❄️ " + L("Kış geldi! Kar yağdırıyorum.", "Winter is here! Let it snow."),
        "spring" => "🌈 " + L("Bahar geldi! Gökkuşağı çıktı.", "Spring is here! Rainbow's out."),
        "summer" => "☀️ " + L("Yaz geldi! Güneş açtı.", "Summer is here! The sun is out."),
        _ => "🍂 " + L("Sonbahar geldi! Yapraklar dökülüyor.", "Autumn is here! Leaves are falling."),
    };

    /// <summary>Kış beresi: elle "Kış" seçildiyse ya da otomatikte kış mevsimiyse (şapka takılı değilken)</summary>
    public static bool WinterCostume(DateTime now) => Prefs.Costume == "winter" || (IsAuto && SeasonKey(now) == "winter");

    // MARK: Duygular (otomatik mod)

    private static readonly (string Effect, string[] Words)[] Feelings =
    {
        ("hearts", new[] { "aşk", "aşık", "seviyorum", "sevgilim", "sevgilime", "romantik", "evlilik teklifi", "❤", "💕", "💖", "😍", "🥰",
                           "i love you", "love you", "my love", "valentine", "sweetheart", "romantic", "girlfriend", "boyfriend" }),
        ("confetti", new[] { "tebrik", "kutlu olsun", "doğum günü", "yaşasın", "başardık", "başardım", "yayına aldık", "🎉", "🥳",
                             "congrat", "birthday", "hooray", "we did it", "celebrat", "we shipped", "launched" }),
        ("rain", new[] { "üzgünüm", "çok üzgün", "üzüldüm", "ağlıyorum", "moralim bozuk", "kötü hissediyorum", "😢", "😭",
                         "i'm sad", "so sad", "crying", "heartbroken", "depressed" }),
        ("stars", new[] { "harika", "muhteşem", "mükemmel", "efsane", "şahane", "bravo", "✨", "🤩",
                          "amazing", "awesome", "wonderful", "brilliant", "fantastic" }),
        ("fireflies", new[] { "iyi geceler", "tatlı rüyalar", "good night", "sweet dreams" }),
    };

    /// <summary>Metinde bir duygu geçiyor mu? (aşk → kalpler, kutlama → konfeti, üzüntü → yağmur, övgü → yıldızlar)</summary>
    public static string? Feeling(string? text)
    {
        if (string.IsNullOrWhiteSpace(text)) return null;
        var low = text.ToLowerInvariant();
        foreach (var (effect, words) in Feelings)
            if (words.Any(low.Contains)) return effect;
        return null;
    }


    // MARK: Sohbetin konusu (otomatik mod)

    /// <summary>
    /// Konu → efekt. Sohbetin adında, isteğinde, araç yazılarında ve son mesajında geçen kelimeler sayılır.
    /// Baştaki/sondaki boşluk kelime sınırı demek (" api" "rapid" içinde eşleşmesin). Eşitlikte listede önce gelen kazanır.
    /// Mac'te Effects.topics (aynı liste, aynı sıra).
    /// </summary>
    public static readonly (string Effect, string[] Words)[] Topics =
    {
        ("code", new[] { " kod", "yazılım", "code", "coding", " bug", "debug", "refactor", "fonksiyon", "function", "derle", "compile", " build", "commit", " merge", "pull request", "github", "python", "swift", "javascript", "typescript", " react", " html", " css", " sql", " api", " script", "terminal", " npm", ".swift", ".py", ".js", ".ts", ".cs", ".json", ".yml", "xcode", "backend", "frontend", "database", "veritabanı", "regex", "algoritma", "algorithm", "düzenliyor:", "yazıyor:", "komut:", "command:", "testler", " tests", "programla", "programming", "developer", "geliştirici" }),
        ("spotlights", new[] { "video", " film", "sinema", "kurgu", "montaj", "render", "youtube", "reels", "tiktok", "shorts", "senaryo", "sahne", "çekim", "kamera", "camera", "vlog", "premiere", "after effects", "davinci", "belgesel", "trailer", "fragman", "thumbnail", "movie", "cinema", "footage", " scene", "storyboard", "stüdyo", "yönetmen", "director", "netflix", "animasyon", "animation", "sunum", "presentation" }),
        ("notes", new[] { "müzik", "şarkı", "melodi", "beste", "albüm", "spotify", "playlist", "podcast", "gitar", "piyano", "konser ", "konseri", "nota ", "notalar", "music", " song", "melody", "lyrics", "album", "guitar", "piano", "concert", "singer", "şarkıcı", " beat", "soundtrack", "müzisyen", "remix", " dj ", " rap ", "🎵", "🎶" }),
        ("pixels", new[] { " oyun", "game", "gaming", "playable", " unity", "unreal", "godot", "roblox", "minecraft", "fortnite", "steam ", "playstation", "xbox", "nintendo", "konsol", "8-bit", "piksel", "pixel", "sprite", " rpg", " fps", "gamer", "oyuncu", " skor", "puzzle", "bulmaca", "satranç", "chess", "tetris", "arcade", "🎮", "👾" }),
        ("coins", new[] { " para ", " parayı", " parası", "kazanç", "satış", "fiyat", "bütçe", "maaş", "fatura", "yatırım", "borsa", "kripto", "bitcoin", "dolar", " euro ", " tl ", "₺", " ciro", "muhasebe", "vergi", "harcama", "abonelik", "ödeme", "money", "revenue", " sales", "price", "pricing", "budget", "salary", "invoice", "invest", "stock market", "crypto", "profit", "income", "finance", "finans", "banka", " bank", "€", "💰", "💸" }),
        ("paint", new[] { "tasarım", "dizayn", "design", "çizim", "resim", " boya", " renk", "palet", "logo ", "logosu", "logoyu", "illüstrasyon", "illustration", "figma", "photoshop", "illustrator", "canva", "poster", "afiş", " font", "tipografi", "typography", " ui ", " ux", "mockup", "sanat", " art ", "artwork", "painting", "drawing", "sketch", "eskiz", " color", " colour", "branding", "marka", "görsel", "banner", "🎨" }),
        ("ideas", new[] { "fikir", "fikr", "beyin fırtınası", "brainstorm", " idea", "ilham", "inspiration", "yaratıcı", "creative", "konsept", "concept", "strateji", "strategy", "inovasyon", "innovation", " icat", "invent ", "invention", "aklıma", "ne yapsak", "girişim", "startup", "💡" }),
        ("atoms", new[] { "bilim", "science", "fizik", "physics", "kimya", "chemistry", "biyoloji", "biology", "matematik", " math", "formül", "formula", " deney ", "experiment", "araştırma", "research", " atom", "molekül", "molecule", "kuantum", "quantum", "nöron", "neural", "yapay zeka", "yapay zekâ", "machine learning", "makine öğrenme", " ai ", " llm", " dna", "genetik", "genetic", "laboratuvar", " lab ", "teori", "theory", "denklem", "equation", "istatistik", "statistics", "veri analizi", "data science", "🔬", "🧪" }),
        ("meteors", new[] { "uzay", "roket", "gezegen", "astronomi", "astronomy", " nasa", "spacex", "galaksi", "galaxy", " space ", "rocket", "planet", "astronot", "astronaut", "yörünge", " orbit", "lansman", " launch", "kayan yıldız", "shooting star", "dilek tut", "make a wish", "🚀", "🌠" }),
        ("steam", new[] { "kahve", "coffee", " çay", "espresso", "latte", "cappuccino", "yemek", "tarif", "recipe", "cooking", "pişir", "mutfak", "kitchen", "çorba", " soup", "kahvaltı", "breakfast", "yorgun", " tired", "uykusuz", "sleepy", "günaydın", "good morning", "restoran", "restaurant", " food", "baking", "pizza", "burger", "☕" }),
        ("clouds", new[] { "seyahat", "tatil", "uçak", "uçuş", "travel", " trip ", "vacation", "holiday", "flight", "airport", "havalimanı", " otel", "hotel", "hava durumu", "weather", "bulut", "clouds", "gökyüzü", " sky ", " vize", " visa", "pasaport", "passport", "valiz", "bavul", "itinerary", "✈", "☁" }),
        ("sakura", new[] { "çiçek", "flower", "ilkbahar", "baharda", " bahar ", "japon", "japan", "sakura", " doğa", "nature", "bahçe", "garden", "bitki", " plant", "meditasyon", "meditation", " yoga", "huzur", " calm", "relax", "rahatla", " lale", "tulip", "anime", "manga ", "tokyo", "kyoto", " zen", "🌸", "🌷" }),
        ("sparks", new[] { "acil", "urgent", "yangın", " alev", " ateş", " fire ", "flame", "emergency", " asap", "çöktü", "crash", "kriz", "patladı", "kıvılcım", "spark", "elektrik", "electric", "enerji", "energy", " hype", "⚡", "🔥" }),
        ("bubbles", new[] { "deniz", "okyanus", "ocean", " sea ", "yüzme", " swim", "balık", " fish", "akvaryum", "aquarium", "su altı", "underwater", "dalış", "diving", "sabun", " soap", "köpük", "banyo", "🐠", "🌊" }),
        ("sun", new[] { "güneş", "summer", "yaz tatili", "sıcak", "sunny", "sunshine", "solar", "plaj", "beach", "☀" }),
        ("winter", new[] { " kar ", "kayak", " ski ", "skiing", "snow", " kış", "winter", "noel", "christmas", "kardan adam", "soğuk", " cold", "❄", "⛄" }),
        ("rainbow", new[] { "gökkuşağı", "rainbow", "unicorn", "renkli", "colorful", "🌈", "🦄" }),
        ("aurora", new[] { "kuzey ışıkları", "aurora", "norveç", "norway", "izlanda", "iceland", "finlandiya", "finland", "laponya", "lapland", "arktik", "arctic", "kutup", " polar" }),
        ("stars", new[] { "yıldız", " stars", "starry", "gece gökyüzü", "night sky", "astroloji", "astrology", " burç", "zodiac", "takımyıldız", "constellation", "teleskop", "telescope", "⭐" }),
        ("hearts", new[] { "sevgili", "düğün", "wedding", "nişan", "evlilik", "marriage", "ilişki", "relationship", "flört", "dating", "romantik", "romance", "valentine", "anneler günü", "mother's day", "bebek", " baby" }),
        ("fireflies", new[] { " kamp ", "kamping", "camping", " gece", "night", "uyku", " sleep", "rüya", "dream", "masal", "bedtime", "ninni", "lullaby", "🌙" }),
        ("rain", new[] { "yağmur", "rainy", "raining", " rain ", "fırtına", " storm", "şemsiye", "umbrella", "hüzün", "melankoli", "melancholy" }),
        ("leaves", new[] { "sonbahar", "autumn", "yaprak", " leaf", "leaves", " orman", "forest", "halloween", "cadılar bayramı", "balkabağı", "pumpkin", "thanksgiving", "🍂", "🍁" }),
        ("confetti", new[] { " parti ", "partisi", " party", "kutlama", "celebration", "doğum günü", "birthday", "yılbaşı", "new year", "festival", "mezuniyet", "graduation", "davet", "invitation", "🎉", "🥳" }),

    };

    private const string Blank = "«»\"()[]{}<>,;!?|*#_/\n\t\r";

    /// <summary>Karşılaştırma için: küçük harf, Türkçe İ düzeltmesi, bazı noktalama boşluk, başta ve sonda boşluk</summary>
    public static string Fold(string text)
    {
        var low = text.Replace("İ", "i").ToLowerInvariant();
        var sb = new System.Text.StringBuilder(low.Length + 2).Append(' ');
        foreach (var ch in low)
        {
            if (ch == '\u0307') continue;
            sb.Append(Blank.IndexOf(ch) >= 0 ? ' ' : ch);
        }
        return sb.Append(' ').ToString();
    }

    /// <summary>Metinde her konudan kaç farklı kelime geçiyor</summary>
    public static Dictionary<string, double> TopicScores(string? text)
    {
        var output = new Dictionary<string, double>();
        if (string.IsNullOrWhiteSpace(text)) return output;
        var low = Fold(text);
        foreach (var (effect, words) in Topics)
        {
            var n = words.Count(w => low.Contains(w, StringComparison.Ordinal));
            if (n > 0) output[effect] = output.GetValueOrDefault(effect) + n;
        }
        return output;
    }

    /// <summary>En yüksek puanlı konu (eşitlikte listede önce gelen)</summary>
    private static string? Best(Dictionary<string, double> scores)
    {
        string? pick = null;
        var top = 0.0;
        foreach (var (effect, _) in Topics)
        {
            var v = scores.GetValueOrDefault(effect);
            if (v > top) { top = v; pick = effect; }
        }
        return pick;
    }

    /// <summary>Metnin konusu (efekt kimliği) ya da null</summary>
    public static string? Topic(string? text) => Best(TopicScores(text));

    private static readonly Dictionary<string, Dictionary<string, double>> ChatScores = new();
    private static readonly Dictionary<string, string> ChatTopics = new();
    private static readonly List<string> ChatOrder = new();

    /// <summary>
    /// Bir sohbette geçen metni dinle (anahtar "kaynak/oturum"; başlık iki kat sayılır). Puanlar birikir, eskiler yavaşça söner;
    /// konu ancak yenisi belirgin öne geçince değişir (efekt titreşmesin).
    /// </summary>
    public static void Learn(string chat, string? title, string? text)
    {
        if (!ChatScores.TryGetValue(chat, out var scores)) scores = new Dictionary<string, double>();
        foreach (var k in scores.Keys.ToList()) scores[k] *= 0.9;
        foreach (var (k, v) in TopicScores(title)) scores[k] = scores.GetValueOrDefault(k) + 2 * v;
        var clipped = text != null && text.Length > 400 ? text[..400] : text;
        foreach (var (k, v) in TopicScores(clipped)) scores[k] = scores.GetValueOrDefault(k) + v;
        ChatScores[chat] = scores;
        if (!ChatOrder.Contains(chat))
        {
            ChatOrder.Add(chat);
            if (ChatOrder.Count > 80)
            {
                var old = ChatOrder[0];
                ChatOrder.RemoveAt(0);
                ChatScores.Remove(old);
                ChatTopics.Remove(old);
            }
        }
        if (Best(scores) is not { } top) return;
        var value = scores.GetValueOrDefault(top);
        if (ChatTopics.TryGetValue(chat, out var current))
        {
            if (top != current && value >= scores.GetValueOrDefault(current) + 1.5) ChatTopics[chat] = top;
        }
        else if (value >= 1) ChatTopics[chat] = top;
    }

    /// <summary>Öğrenilmiş konu (test ve hata ayıklama için)</summary>
    public static string? ChatTopic(string chat) => ChatTopics.TryGetValue(chat, out var t) ? t : null;

    /// <summary>Konu bulunmayan sohbetlere sabit bir seçim için: UTF-8 baytları üzerinde djb2 (Mac'te aynı sonuç)</summary>
    public static uint StableHash(string s)
    {
        uint h = 5381;
        foreach (var b in System.Text.Encoding.UTF8.GetBytes(s)) h = unchecked(h * 33 + b);
        return h;
    }

    /// <summary>
    /// Sohbete göre efekt: konusu bilinen sohbette konunun efekti; bilinmiyorsa o sohbete özgü sabit bir seçim
    /// (mevsiminki daha sık). Ayar kapalıysa ya da sohbet yoksa null (mevsim).
    /// </summary>
    public static string? ChatEffect(string? chat, DateTime now)
    {
        if (!Prefs.TopicEffects || string.IsNullOrEmpty(chat)) return null;
        if (ChatTopics.TryGetValue(chat, out var t)) return t;
        var s = Season(now);
        string[] pool = { s, s, "stars", "fireflies", "bubbles", "aurora", "clouds", "meteors" };
        return pool[(int)(StableHash(chat) % (uint)pool.Length)];
    }

    private const double ReactSeconds = 30, StaySeconds = 25, FadeSeconds = 10;
    private static string? _reaction;
    private static DateTime _reactionAt = DateTime.MinValue;
    private static DateTime _lastActive = DateTime.MinValue;

    /// <summary>Sohbette geçen metni dinle (sadece otomatik modda): bir duygu varsa 30 sn o efekt</summary>
    public static string? Hear(string? text, DateTime now)
    {
        if (!IsAuto || Feeling(text) is not { } feeling) return null;
        _reaction = feeling;
        _reactionAt = now;
        Kick(1, now);
        return feeling;
    }

    /// <summary>
    /// Şu an çizilecek efekt ve görünürlüğü (0…1). working: robot çalışıyor (otomatik modda efekt açık kalır).
    /// chat: gösterilen sohbet ("kaynak/oturum"); otomatik modda efekt onun konusuna göre seçilir.
    /// </summary>
    public static (string Id, double Alpha)? Visible(DateTime now, bool working, string? chat = null)
    {
        var mode = Prefs.Costume;
        if (mode == "off") return null;
        if (!IsAuto) return All.Any(e => e.Id == mode) ? (mode, 1) : null;
        if (working) _lastActive = now;
        if ((now - _reactionAt).TotalSeconds is >= 0 and < ReactSeconds && _reaction != null) return (_reaction, 1);
        var last = new[] { _lastActive, _kickAt, _reactionAt }.Max();
        if (last == DateTime.MinValue) return null;
        var idle = (now - last).TotalSeconds;
        var alpha = Math.Clamp(1 - (idle - StaySeconds) / FadeSeconds, 0, 1);
        return alpha <= 0 ? null : (ChatEffect(chat, now) ?? Season(now), alpha);
    }

    public static (string Id, double Alpha)? Visible(bool working) => Visible(DateTime.Now, working);

    // MARK: Yumuşak geçiş

    public const double CrossfadeSeconds = 1.6;
    private static string? _shownId;
    private static string? _fadingId;
    private static double _fadingAlpha;
    private static double _lastAlpha;
    private static DateTime _switchedAt = DateTime.MinValue;

    /// <summary>
    /// Çizilecek katmanlar: efekt değişince (sohbet değişti, duygu geçti, elle seçildi) yenisi yavaşça belirir,
    /// önceki yavaşça söner. Sadece robotun çizimi çağırır (her karede bir kez).
    /// </summary>
    public static List<(string Id, double Alpha)> Layers(DateTime now, bool working, string? chat = null)
    {
        var v = Visible(now, working, chat);
        double Progress() => _switchedAt == DateTime.MinValue ? 1 : Math.Clamp((now - _switchedAt).TotalSeconds / CrossfadeSeconds, 0, 1);
        if (v?.Id != _shownId)
        {
            var p0 = Progress();
            if (_shownId != null)
            {
                _fadingId = _shownId;
                _fadingAlpha = _lastAlpha * p0;
            }
            _shownId = v?.Id;
            _switchedAt = now;
            if (_fadingId == _shownId) _fadingId = null;
        }
        _lastAlpha = v?.Alpha ?? 0;
        var p = Progress();
        var output = new List<(string Id, double Alpha)>();
        if (_fadingId != null && p < 1 && _fadingAlpha * (1 - p) > 0.001) output.Add((_fadingId, _fadingAlpha * (1 - p)));
        if (v is { } cur) output.Add((cur.Id, cur.Alpha * p));
        return output;
    }

    /// <summary>Test için: tepki ve etkinlik geçmişini sil</summary>
    public static void Reset()
    {
        _reaction = null;
        _reactionAt = _lastActive = _kickAt = DateTime.MinValue;
        _kickStrength = 0;
        ChatScores.Clear();
        ChatTopics.Clear();
        ChatOrder.Clear();
        _shownId = _fadingId = null;
        _fadingAlpha = _lastAlpha = 0;
        _switchedAt = DateTime.MinValue;
    }

    // MARK: Canlılık

    private static DateTime _kickAt = DateTime.MinValue;
    private static double _kickStrength;

    /// <summary>Robot ses çıkaran bir an yaşadı (ses kapalı olsa da): efekt bir an canlansın.</summary>
    public static void Kick(double strength, DateTime now)
    {
        if (strength >= Energy(now, false)) { _kickAt = now; _kickStrength = Math.Clamp(strength, 0, 1); }
    }

    public static void Kick(double strength) => Kick(strength, DateTime.Now);

    /// <summary>Efektin canlılığı 0…1: son andan beri sönen vuruş; çalışırken hafif nabız.</summary>
    public static double Energy(DateTime now, bool working)
    {
        var age = (now - _kickAt).TotalSeconds;
        var pulse = age < 0 || _kickAt == DateTime.MinValue ? 0 : _kickStrength * Math.Exp(-age * 1.6);
        var beat = working ? 0.22 + 0.12 * Math.Sin((now - DateTime.UnixEpoch).TotalSeconds * 5) : 0;
        return Math.Clamp(Math.Max(pulse, beat), 0, 1);
    }

    /// <summary>Sesin adına göre vuruş gücü (Glass bitti, Hero kutlama, Ping bekliyor, Basso hata).</summary>
    public static double Strength(string sound) => sound switch
    {
        "Glass" or "Hero" => 1,
        "Ping" => 0.8,
        _ => 0.6,
    };
}
