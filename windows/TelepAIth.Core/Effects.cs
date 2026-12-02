using static TelepAIth.Core.Text;

namespace TelepAIth.Core;

/// <summary>
/// Efektler (Mac'te Effects.swift, aynı kurallar): robotun çevresinde kar, güneş, gökkuşağı…
/// Robot ses çıkaran bir an yaşayınca (bitti, seni bekliyor, hata, kutlama) efekt canlanır; çalışırken hafifçe atar.
/// Efekti kişi kendi seçer (otomatik mod 0.31.0'da kalktı); efekt değişince yumuşakça geçer.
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

    /// <summary>Seçili efekt (Robotun odası → Efektler): bir efekt kimliği ya da null (kapalı). Eski "otomatik" seçimi kapalı sayılır.</summary>
    public static string? Selected => All.Any(e => e.Id == Prefs.Costume) ? Prefs.Costume : null;

    /// <summary>Kış beresi: "Kış" efekti seçiliyken (şapka takılı değilse)</summary>
    public static bool WinterCostume(DateTime now) => Prefs.Costume == "winter";

    /// <summary>Şu an çizilecek efekt ve görünürlüğü: seçili efekt hep görünür</summary>
    public static (string Id, double Alpha)? Visible(DateTime now, bool working) => Selected is { } id ? (id, 1.0) : null;

    public static (string Id, double Alpha)? Visible(bool working) => Visible(DateTime.Now, working);

    // MARK: Yumuşak geçiş

    public const double CrossfadeSeconds = 1.6;
    private static string? _shownId;
    private static string? _fadingId;
    private static double _fadingAlpha;
    private static double _lastAlpha;
    private static DateTime _switchedAt = DateTime.MinValue;

    /// <summary>
    /// Çizilecek katmanlar: efekt değişince yenisi yavaşça belirir, önceki yavaşça söner.
    /// Sadece robotun çizimi çağırır (her karede bir kez).
    /// </summary>
    public static List<(string Id, double Alpha)> Layers(DateTime now, bool working)
    {
        var v = Visible(now, working);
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
        _kickAt = DateTime.MinValue;
        _kickStrength = 0;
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
