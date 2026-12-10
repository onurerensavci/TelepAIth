using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace TelepAIth.Core;

public static class AppInfo
{
    public const string Name = "TelepAIth";
    public const string HookMarker = "__telepaith_hook";
    public const int DefaultPort = 19850;
    public const string Repo = "onurerensavci/TelepAIth";

    /// <summary>Kullanıcıya açık klasör: config.json, port, kostümler, algılama günlüğü (Mac ile aynı: ~/.telepaith)</summary>
    public static string SupportDir
    {
        get
        {
            var dir = Environment.GetEnvironmentVariable("TELEPAITH_HOME")
                      ?? Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.UserProfile), ".telepaith");
            Directory.CreateDirectory(dir);
            return dir;
        }
    }

    public static string PortFile => Path.Combine(SupportDir, "port");
    public static string ConfigFile => Path.Combine(SupportDir, "config.json");
    public static string SkinsDir => Path.Combine(SupportDir, "skins");
    public static string DebugFile => Path.Combine(SupportDir, "watch-debug.txt");

    /// <summary>Uygulamanın iç ayarları ve sayaçları</summary>
    public static string PrefsFile => Path.Combine(SupportDir, "settings.json");
    public static string StatsFile => Path.Combine(SupportDir, "daily-stats.json");
    public static string ProgressFile => Path.Combine(SupportDir, "progress.json");

    public static string Version
    {
        get
        {
            var v = typeof(AppInfo).Assembly.GetName().Version;
            return v == null ? "0.0.0" : $"{v.Major}.{v.Minor}.{v.Build}";
        }
    }
}

public enum Language { Tr, En }

public static class Lang
{
    public static Language Current
    {
        get
        {
            var raw = Prefs.GetString("language");
            if (raw == "tr") return Language.Tr;
            if (raw == "en") return Language.En;
            return CultureInfo.CurrentUICulture.TwoLetterISOLanguageName.Equals("tr", StringComparison.OrdinalIgnoreCase)
                ? Language.Tr : Language.En;
        }
    }

    public static void Set(Language lang) => Prefs.Set("language", lang == Language.Tr ? "tr" : "en");

    public static string DisplayName(Language l) => l == Language.Tr ? "Türkçe" : "English";
}

public static class Text
{
    /// <summary>İki dilli metin: L("Bitti!", "Done!")</summary>
    public static string L(string tr, string en) => Lang.Current == Language.Tr ? tr : en;

    /// <summary>Metni tek satıra indirip kısaltır.</summary>
    public static string Clip(string s, int max)
    {
        var flat = s.Replace("\r", "").Replace("\n", " ").Trim();
        var info = new StringInfo(flat);
        if (info.LengthInTextElements <= max) return flat;
        var keep = Math.Max(1, max - 1);
        var cut = info.SubstringByTextElements(0, keep);
        // Kelimenin ortasından kesme: kesilen yer bir kelimenin içindeyse (ve yakında boşluk varsa) son boşluğa dön
        var next = info.SubstringByTextElements(keep, 1);
        var space = cut.LastIndexOf(' ');
        if (!char.IsWhiteSpace(next, 0) && space > 0 && cut.Length - space <= Math.Max(4, max / 3)) cut = cut[..space];
        // "…" öncesinde boşluk ya da yarım kalmış noktalama kalmasın: "geldi, …" değil "geldi…"
        cut = cut.TrimEnd(ClipTail);
        return (cut.Length > 0 ? cut : info.SubstringByTextElements(0, keep)) + "…";
    }

    private static readonly char[] ClipTail = { ' ', ',', ';', ':', '.', '…', '-', '–', '—', '(', '[', '{', '«', '"', '\'', '/', '·', '!', '?' };

    /// <summary>Kısa süre: 40 → "40 sn", 200 → "3 dk", 4000 → "1 sa 6 dk"</summary>
    private static readonly HashSet<string> SmallWords = new(StringComparer.Ordinal)
    {
        "ve", "ile", "ya", "da", "de", "ki", "mi",
        "a", "an", "the", "and", "or", "of", "to", "in", "on", "at", "for", "by", "with", "from",
    };

    /// <summary>
    /// Menü başlığı: her kelime büyük harfle ("Robotun Odası", "Güncellemeleri Denetle"), bağlaçlar küçük, içinde büyük
    /// harf olan kelime (macOS, GPT) olduğu gibi, sondaki üç nokta yok. (Mac'te menuTitle, aynı kural)
    /// </summary>
    public static string MenuTitle(string text)
    {
        var t = text.Replace("…", "").Replace("...", "").TrimEnd();
        var culture = Lang.Current == Language.Tr ? new System.Globalization.CultureInfo("tr-TR") : System.Globalization.CultureInfo.InvariantCulture;
        var words = t.Split(' ');
        for (var i = 0; i < words.Length; i++)
        {
            var w = words[i];
            var letter = -1;
            for (var j = 0; j < w.Length; j++)
                if (char.IsLetter(w[j])) { letter = j; break; }
            if (letter < 0 || !char.IsLower(w[letter]) || w.Any(char.IsUpper)) continue;
            var core = new string(w.Where(char.IsLetter).ToArray());
            if (i > 0 && SmallWords.Contains(core)) continue;
            words[i] = w[..letter] + char.ToUpper(w[letter], culture) + w[(letter + 1)..];
        }
        return string.Join(' ', words);
    }

    /// <summary>
    /// Ses sekmesindeki olay türleri (Mac'te SoundKinds, aynı liste): her biri bildirim sesini, robotun kısa sesini
    /// ve sesli okumayı birlikte açar/kapatır.
    /// </summary>
    public static readonly (string Id, Func<string> Title, Func<string> Detail)[] SoundKinds =
    {
        ("done", () => L("İş bitince", "When a task finishes"), () => L("Bir sohbet işini bitirdiğinde", "A chat finished its work")),
        ("waiting", () => L("Seni bekleyince", "When it needs you"), () => L("Onay ya da cevap beklerken", "Waiting for an approval or an answer")),
        ("reminder", () => L("Hatırlatma", "Reminders"), () => L("Bir süredir hâlâ seni bekliyorsa", "Still waiting for you after a while")),
        ("background", () => L("Arkada çalışınca", "Working in the background"), () => L("Yan menüdeki bir sohbet arkada çalışmaya başlayınca", "A chat in the sidebar starts working in the background")),
        ("error", () => L("Hata verince", "On errors"), () => L("Bir sohbet hata verdiğinde", "A chat hit an error")),
        ("usage", () => L("Kullanım sınırı", "Usage limits"), () => L("%80, %95 ve limit yenilenince", "At 80%, 95% and when the limit resets")),
        ("alert", () => L("Akıllı uyarılar", "Smart alerts"), () => L("Takıldı, aynı dosya, CI sonucu, commit hatırlatması", "Stuck, same file, CI result, commit reminder")),
        ("summary", () => L("Günün özeti ve diğerleri", "Daily summary and others"), () => L("Günün özeti, güncelleme, kutlamalar", "Daily summary, updates, celebrations")),
    };

    public static string ShortDuration(double seconds)
    {
        var total = Math.Max(0, (int)seconds);
        if (total < 60) return $"{total} {L("sn", "s")}";
        var minutes = total / 60;
        if (minutes < 60) return $"{minutes} {L("dk", "min")}";
        var rest = minutes % 60;
        return rest == 0 ? $"{minutes / 60} {L("sa", "h")}" : $"{minutes / 60} {L("sa", "h")} {rest} {L("dk", "min")}";
    }

    /// <summary>75 → "1 dk 15 sn" / "1 min 15 s"</summary>
    public static string FormatDuration(double seconds)
    {
        var s = L("sn", "s");
        var m = L("dk", "min");
        var h = L("sa", "h");
        var total = (int)Math.Round(seconds);
        if (total < 60) return $"{total} {s}";
        var minutes = total / 60;
        if (minutes < 60)
        {
            var sec = total % 60;
            return sec == 0 ? $"{minutes} {m}" : $"{minutes} {m} {sec} {s}";
        }
        var hours = minutes / 60;
        var rest = minutes % 60;
        return rest == 0 ? $"{hours} {h}" : $"{hours} {h} {rest} {m}";
    }

    /// <summary>Emoji açıksa metnin başına ekler.</summary>
    public static string WithEmoji(string? emoji, string text)
    {
        if (!Prefs.EmojiEnabled || string.IsNullOrEmpty(emoji)) return text;
        return emoji + " " + text;
    }

    public static string LastPathComponent(string path)
    {
        var trimmed = path.TrimEnd('/', '\\');
        var i = trimmed.LastIndexOfAny(new[] { '/', '\\' });
        return i >= 0 ? trimmed[(i + 1)..] : trimmed;
    }
}

/// <summary>Kalıcı ayarlar (~/.telepaith/settings.json). Anahtarlar Mac sürümündekilerle aynı.</summary>
public static class Prefs
{
    private static readonly object Gate = new();
    private static JsonObject? _data;
    private static string? _pathOverride;

    /// <summary>Testler için: ayar dosyasını başka bir yere yönlendir</summary>
    public static void UseFile(string? path)
    {
        lock (Gate)
        {
            _pathOverride = path;
            _data = null;
        }
    }

    private static string FilePath => _pathOverride ?? AppInfo.PrefsFile;

    private static JsonObject Data
    {
        get
        {
            if (_data != null) return _data;
            try
            {
                if (File.Exists(FilePath) && JsonNode.Parse(File.ReadAllText(FilePath)) is JsonObject o)
                {
                    _data = o;
                    return o;
                }
            }
            catch { /* bozuk dosya: baştan başla */ }
            _data = new JsonObject();
            return _data;
        }
    }

    private static void Save()
    {
        try
        {
            var dir = Path.GetDirectoryName(FilePath);
            if (!string.IsNullOrEmpty(dir)) Directory.CreateDirectory(dir);
            var tmp = FilePath + ".tmp";
            File.WriteAllText(tmp, Data.ToJsonString(new JsonSerializerOptions { WriteIndented = true }));
            File.Move(tmp, FilePath, true);
        }
        catch { /* ayar yazılamadı: bellekte kalsın */ }
    }

    public static bool GetBool(string key, bool fallback)
    {
        lock (Gate)
        {
            return Data[key] is JsonValue v && v.TryGetValue<bool>(out var b) ? b : fallback;
        }
    }

    public static double GetDouble(string key, double fallback)
    {
        lock (Gate)
        {
            if (Data[key] is JsonValue v)
            {
                if (v.TryGetValue<double>(out var d)) return d;
                if (v.TryGetValue<int>(out var i)) return i;
                if (v.TryGetValue<long>(out var l)) return l;
            }
            return fallback;
        }
    }

    public static string? GetString(string key)
    {
        lock (Gate)
        {
            return Data[key] is JsonValue v && v.TryGetValue<string>(out var s) ? s : null;
        }
    }

    public static void Set(string key, bool value) { lock (Gate) { Data[key] = value; Save(); } }
    public static void Set(string key, double value) { lock (Gate) { Data[key] = value; Save(); } }
    public static void Set(string key, string? value) { lock (Gate) { Data[key] = value; Save(); } }

    // Mac sürümüyle aynı ayarlar
    /// <summary>Windows bildirimleri de gelsin mi (varsayılan kapalı: robot balonda söyler ve ses çalar)</summary>
    public static bool NotificationsEnabled { get => GetBool("systemNotifications", false); set => Set("systemNotifications", value); }
    public static bool EmojiEnabled { get => GetBool("emojiEnabled", true); set => Set("emojiEnabled", value); }
    public static bool RobotsVisible { get => GetBool("robotsVisible", true); set => Set("robotsVisible", value); }
    public static double LongTurnSeconds { get => GetDouble("longTurnSeconds", 20); set => Set("longTurnSeconds", value); }
    public static bool IdleChatter { get => GetBool("idleChatter", true); set => Set("idleChatter", value); }
    public static bool Shield { get => GetBool("shield", true); set => Set("shield", value); }
    /// <summary>Akıllı uyarılar: takıldı, iki sohbet aynı dosyada, push sonrası CI, commit'lenmemiş iş, kullanım sınırları</summary>
    public static bool Insights { get => GetBool("insights", true); set => Set("insights", value); }
    /// <summary>Seçili efekt: bir efekt kimliği ya da "off" (eski "auto" da kapalı sayılır; otomatik mod 0.31.0'da kalktı)</summary>
    public static string Costume { get => GetString("costume") ?? "off"; set => Set("costume", value); }
    /// <summary>Gardırop: yuvaya (head, eyes, face, side) takılı parça; yoksa null</summary>
    public static string? Outfit(string slot) => GetString("outfit." + slot) is { Length: > 0 } s ? s : null;
    public static void SetOutfit(string slot, string? id) => Set("outfit." + slot, id ?? "");
    /// <summary>Claude Code izin isteyince robotun balonunda İzin ver / Reddet düğmeleri</summary>
    public static bool ApproveFromRobot { get => GetBool("approveFromRobot", true); set => Set("approveFromRobot", value); }
    public static bool Speak { get => GetBool("speak", false); set => Set("speak", value); }
    public static bool Sounds { get => GetBool("sounds", true); set => Set("sounds", value); }
    /// <summary>Sessize al (robota sağ tık): bildirim sesi, kısa sesler ve sesli söyleme susar; bildirimler sessiz gelir</summary>
    public static bool Muted { get => GetBool("muted", false); set => Set("muted", value); }
    /// <summary>Bu tür olayda ses çıksın mı (bildirim sesi, robotun kısa sesi, sesli okuma); bkz. SoundKinds</summary>
    public static bool Sound(string kind) => GetBool("sound." + kind, kind != "background");
    public static void SetSound(string kind, bool on) => Set("sound." + kind, on);
    /// <summary>Ses açık mı: sessize alınmamış ve bu tür açık</summary>
    public static bool SoundOn(string kind) => !Muted && Sound(kind);
    public static bool WatchApps { get => GetBool("watchApps", true); set => Set("watchApps", value); }
    public static bool AlwaysOnTop { get => GetBool("alwaysOnTop", true); set => Set("alwaysOnTop", value); }
    public static bool RobotLocked { get => GetBool("robotLocked", false); set => Set("robotLocked", value); }
    public static bool FollowAppWindow { get => GetBool("followAppWindow", true); set => Set("followAppWindow", value); }
    public static bool NotifyWhenFrontmost { get => GetBool("notifyWhenFrontmost", false); set => Set("notifyWhenFrontmost", value); }
    public static bool WaitReminders { get => GetBool("waitReminders", true); set => Set("waitReminders", value); }
    /// <summary>Güncellemeleri otomatik kur: yeni sürüm hazır olunca, hiçbir sohbet çalışmıyor/beklemiyorken (2 dk sakin)
    /// kendini günceller. Varsayılan kapalı: isteyen açar. (Mac'te Preferences.autoUpdate)</summary>
    public static bool AutoUpdate { get => GetBool("autoUpdate", false); set => Set("autoUpdate", value); }
    public static bool MiniHeads { get => GetBool("miniHeads", true); set => Set("miniHeads", value); }
    public static double FocusUntil { get => GetDouble("focusUntil", 0); set => Set("focusUntil", value); }
    public static bool AutoFocusInMeetings { get => GetBool("autoFocusInMeetings", true); set => Set("autoFocusInMeetings", value); }
    public static bool DailySummary { get => GetBool("dailySummary", true); set => Set("dailySummary", value); }

    // Mochi'den esinlenen özellikler: hepsi Ayarlar → Genel → Yeni özellikler'den kapatılabilir (Mac'te Preferences)
    /// <summary>Düzenlemelerde satır farkı: "Düzenliyor: a.cs +12 −3"</summary>
    public static bool DiffCounts { get => GetBool("diffCounts", true); set => Set("diffCounts", value); }
    /// <summary>Robota bırakılan dosya sohbete eklenir</summary>
    public static bool DropToChat { get => GetBool("dropToChat", true); set => Set("dropToChat", value); }
    /// <summary>Pazartesi sabahı geçen haftanın özeti</summary>
    public static bool WeeklyRecap { get => GetBool("weeklyRecap", true); set => Set("weeklyRecap", value); }
    /// <summary>Sağ tık menüsünde yeni sohbet, ekran görüntüsü gönder ve odak turu</summary>
    public static bool ExtraMenu { get => GetBool("extraMenu", true); set => Set("extraMenu", value); }
    /// <summary>Claude Code'un en son çalıştığı klasör (yeni Claude Code oturumu orada açılır)</summary>
    public static string? LastProjectDir { get => GetString("lastProjectDir"); set => Set("lastProjectDir", value ?? ""); }
    public static string? WeeklyRecapShown { get => GetString("weeklyRecapShown"); set => Set("weeklyRecapShown", value ?? ""); }
    /// <summary>Sohbet listesinin başında oturum ve hafta kullanım satırı; Ayarlar → Bağlantılar → Kullanım sınırları altında (Mac'te usageInList)</summary>
    public static bool UsageInList { get => GetBool("usageInList", true); set => Set("usageInList", value); }
    /// <summary>Sağ tık menüsünün düzeni (RobotMenu): "lock,mute,…|bilinen satırlar"; boşsa varsayılan</summary>
    public static string? RobotMenu { get => GetString("robotMenu") is { Length: > 0 } s ? s : null; set => Set("robotMenu", value ?? ""); }
    public static int DailySummaryHour { get => (int)GetDouble("dailySummaryHour", 18); set => Set("dailySummaryHour", value); }
    public static bool OnboardingDone { get => GetBool("onboardingDone", false); set => Set("onboardingDone", value); }
    /// <summary>Kurulum sihirbazının en son gösterildiği "yeniden gösterme" sürümü (OnboardingReplay)</summary>
    public static string? OnboardingReplaySeen { get => GetString("onboardingReplaySeen") is { Length: > 0 } v ? v : null; set => Set("onboardingReplaySeen", value ?? ""); }
    /// <summary>En son çalışan sürüm (güncellemeden sonra yeniliği söylemek için)</summary>
    public static string? LastRunVersion { get => GetString("lastRunVersion") is { Length: > 0 } v ? v : null; set => Set("lastRunVersion", value ?? ""); }
    public static bool StartWithWindows { get => GetBool("startWithWindows", true); set => Set("startWithWindows", value); }

    public static double RobotScale
    {
        get => Math.Clamp(GetDouble("robotScale", 1.0), 0.6, 1.8);
        set => Set("robotScale", value);
    }

    // Robotun yeri
    public static string? AvatarCorner { get => GetString("avatarCorner"); set => Set("avatarCorner", value); }
    /// <summary>Eski (0.34.0) ekran sabitleme numarası; açılışta PinnedDisplay'e taşınır</summary>
    public static int PinnedScreen { get => (int)GetDouble("pinnedScreen", 0); set => Set("pinnedScreen", (double)value); }
    /// <summary>Ekran sabitleme: boş otomatik, dolu: o ekranın kalıcı kimliği (ScreenPin)</summary>
    public static string? PinnedDisplay { get => GetString("pinnedDisplay"); set => Set("pinnedDisplay", value); }
    /// <summary>Serbest konum, bırakıldığı ekrana göre (ekranlar yeniden dizilince aynı yerde kalsın)</summary>
    public static string? AvatarRelScreen { get => GetString("avatarRelScreen"); set => Set("avatarRelScreen", value); }
    public static double AvatarRelX { get => GetDouble("avatarRelX", double.NaN); set => Set("avatarRelX", value); }
    public static double AvatarRelY { get => GetDouble("avatarRelY", double.NaN); set => Set("avatarRelY", value); }
    public static string? AvatarScreen { get => GetString("avatarScreen"); set => Set("avatarScreen", value); }
    public static double AvatarX { get => GetDouble("avatarX", double.NaN); set => Set("avatarX", value); }
    public static double AvatarY { get => GetDouble("avatarY", double.NaN); set => Set("avatarY", value); }
}

/// <summary>Odak modu: toplantıda ya da elle açılınca robot susar, sadece seni bekleyen şeyleri söyler.</summary>
public static class FocusMode
{
    /// <summary>Toplantı uygulaması öndeyken ya da mikrofon açıkken uygulama doldurur.</summary>
    public static bool MeetingActive { get; set; }

    public static double Now => DateTimeOffset.UtcNow.ToUnixTimeMilliseconds() / 1000.0;

    public static bool ManualActive => Prefs.FocusUntil > Now;

    public static bool IsActive => ManualActive || (Prefs.AutoFocusInMeetings && MeetingActive);

    public static void TurnOn(double? seconds) => Prefs.FocusUntil = seconds.HasValue ? Now + seconds.Value : 9e15;

    public static void TurnOff() => Prefs.FocusUntil = 0;

    /// <summary>Toplantı uygulamaları (süreç adı, küçük harf, .exe'siz)</summary>
    public static readonly string[] MeetingProcesses =
    {
        "zoom", "ms-teams", "teams", "msteams", "webex", "ciscocollabhost", "webexmta", "discord", "slack_huddle", "skype",
    };

    public static bool IsMeetingProcess(string? processName)
    {
        if (string.IsNullOrEmpty(processName)) return false;
        var p = processName.ToLowerInvariant().Replace(".exe", "");
        return MeetingProcesses.Contains(p);
    }

    public static string StatusText
    {
        get
        {
            if (ManualActive)
            {
                if (Prefs.FocusUntil > 4e9) return Text.L("açık (kapatana kadar)", "on (until you turn it off)");
                var until = DateTimeOffset.FromUnixTimeMilliseconds((long)(Prefs.FocusUntil * 1000)).ToLocalTime();
                return Text.L($"açık, {until:HH:mm}'e kadar", $"on until {until:HH:mm}");
            }
            if (Prefs.AutoFocusInMeetings && MeetingActive) return Text.L("açık (toplantıdasın)", "on (you're in a meeting)");
            return Text.L("kapalı", "off");
        }
    }
}

/// <summary>Sürüm karşılaştırma: "0.10.1" > "0.9.12"</summary>
public static class VersionCompare
{
    public static bool IsNewer(string candidate, string current)
    {
        static int[] Parts(string v) => v.TrimStart('v', 'V').Split('.', '-')
            .Select(p => int.TryParse(p, out var n) ? n : 0).ToArray();
        var a = Parts(candidate);
        var b = Parts(current);
        for (var i = 0; i < Math.Max(a.Length, b.Length); i++)
        {
            var x = i < a.Length ? a[i] : 0;
            var y = i < b.Length ? b[i] : 0;
            if (x != y) return x > y;
        }
        return false;
    }
}

/// <summary>
/// Windows güncellemesi: .NET çalışma zamanı değişmediyse sadece uygulama dosyalarını (küçük paket) indir,
/// değiştiyse ya da bilinmiyorsa tam paketi.
/// </summary>
public static class UpdatePlan
{
    public const string FullAsset = "Windows-TelepAIth-x64.zip";
    public const string SmallAsset = "Windows-TelepAIth-x64-update.zip";
    public const string RuntimeAsset = "Windows-TelepAIth-runtime.txt";
    public const string RuntimeFile = "runtime.txt";

    public static bool UseSmall(string? localRuntime, string? remoteRuntime, bool smallAvailable) =>
        smallAvailable && !string.IsNullOrWhiteSpace(localRuntime) && !string.IsNullOrWhiteSpace(remoteRuntime)
        && string.Equals(localRuntime.Trim(), remoteRuntime.Trim(), StringComparison.Ordinal);

    /// <summary>"12.3 / 61.8 MB" gibi</summary>
    public static string Progress(long done, long? total) =>
        total is > 0 ? $"{done / 1048576.0:0.0} / {total.Value / 1048576.0:0.0} MB" : $"{done / 1048576.0:0.0} MB";
}

/// <summary>Algılama günlüğünü kırpma (Mac'te AppWatcher.trimmedLog)</summary>
public static class LogTrim
{
    public const int Limit = 512 * 1024;

    /// <summary>Sınırı aşmışsa son yarısı, satır başından; aşmamışsa null</summary>
    public static byte[]? Tail(byte[] data, int limit)
    {
        if (data.Length <= limit) return null;
        var start = data.Length - limit / 2;
        var nl = Array.IndexOf(data, (byte)0x0A, start);
        if (nl >= 0) start = nl + 1;
        return data[start..];
    }
}

/// <summary>
/// Robotun balonda söylediği yazının noktalaması. Tidy: güvenli temizlik (boşluklar, "..." → "…", "!!" → "!", noktalamadan
/// önceki boşluk, Markdown işaretleri). Sentence: serbest cümle (Anlatıcı) için ayrıca virgülden sonra boşluk bırakır, büyük harfle
/// başlatır ve sonuna nokta koyar. Hazır durum etiketleri ("Kod düzenliyor", "Komut: git status") cümle sayılmaz, nokta almaz.
/// (Mac'te Phrasing, aynı kurallar)
/// </summary>
public static class Phrasing
{
    private static readonly System.Text.RegularExpressions.Regex Spaces = new(@"[ \t\u00A0]{2,}");
    private static readonly System.Text.RegularExpressions.Regex Dots = new(@"(?<=[\p{L}\p{Nd}\s]|^)\.{3,}(?![\w/])|…{2,}");
    private static readonly System.Text.RegularExpressions.Regex Repeats = new(@"(?<=\p{L})([!?,])\1+(?=\s|$)");
    private static readonly System.Text.RegularExpressions.Regex SpaceBefore = new(@"(?<=[\p{L}\p{Nd}])[ \t]+(?=[,!?…](?:\s|$)|[!?]+$)");
    private static readonly System.Text.RegularExpressions.Regex CommaJoin = new(@"(?<=\p{L}),(?=\p{L})");
    private static readonly System.Text.RegularExpressions.Regex Bold = new(@"\*\*(.+?)\*\*|__(.+?)__|`([^`\n]+)`");
    private static readonly System.Text.RegularExpressions.Regex Lead = new(@"^(?:#{1,6}[ \t]+|[-*•][ \t]+|>[ \t]+)");

    public static string Tidy(string text) => string.Join("\n", text.Replace("\r", "").Split('\n').Select(TidyLine).Where(l => l.Length > 0));

    private static string TidyLine(string line)
    {
        var t = line.Trim();
        t = Lead.Replace(t, "");
        t = Bold.Replace(t, m => m.Groups[1].Success ? m.Groups[1].Value : m.Groups[2].Success ? m.Groups[2].Value : m.Groups[3].Value);
        t = Dots.Replace(t, "…");
        t = SpaceBefore.Replace(t, "");
        t = Repeats.Replace(t, "$1");
        t = Spaces.Replace(t, " ");
        return t.Trim();
    }

    /// <summary>
    /// Balondaki yazı: temizlenir ve her satır noktalamayla biter ("Arkada çalışıyor" → "Arkada çalışıyor."). Zaten "!", "?", "…",
    /// ":" ya da emojiyle biten satırlara ve harf içermeyen satırlara ("+12 −3") dokunulmaz.
    /// </summary>
    public static string Finish(string text) => string.Join("\n", Tidy(text).Split('\n').Select(FinishLine));

    private static string FinishLine(string line)
    {
        var t = line.TrimEnd(' ', ',', ';', '-', '–', '—');
        if (t.Length == 0) return line;
        var words = 0;
        for (var i = 0; i < t.Length && words < 2; i++) words = char.IsLetter(t[i]) ? words + 1 : 0;
        if (words < 2) return line;   // iki harf yan yana hiç yoksa (sayı, simge) cümle değil
        var last = t[^1];
        return char.IsLetterOrDigit(last) || last is ')' or ']' or '"' or '»' or '%' or '\'' or '’' or '”' ? t + "." : t;
    }

    /// <summary>Küçük harfle yazılan araç adları cümle başında da küçük kalır ("npm test çalışıyor.")</summary>
    private static readonly HashSet<string> ToolWords = new(StringComparer.Ordinal)
    {
        "npm", "npx", "pnpm", "yarn", "bun", "node", "git", "gh", "pip", "uv", "python", "cargo", "go", "swift", "dotnet",
        "docker", "kubectl", "brew", "make", "curl", "ssh", "cd", "ls", "grep", "sed", "awk", "bash", "zsh", "sudo",
    };

    /// <summary>Serbest cümle: temizle, ilk harfi büyüt, sonunda noktalama yoksa nokta koy</summary>
    public static string Sentence(string text)
    {
        var t = CommaJoin.Replace(Tidy(text.Replace("\r", "").Replace("\n", " ")), ", ");
        if (t.Length == 0) return t;
        // İlk kelime düz bir kelimeyse (npm, v0.32, dosya.txt gibi değilse) büyük harfle başlar
        var end = t.IndexOf(' ');
        var word = end < 0 ? t : t[..end];
        word = word.TrimEnd(',', ':', ';', '.', '!', '?', '…');
        if (char.IsLower(t[0]) && word.All(char.IsLetter) && word.All(c => !char.IsUpper(c)) && !ToolWords.Contains(word))
        {
            var culture = Lang.Current == Language.Tr ? new CultureInfo("tr-TR") : CultureInfo.InvariantCulture;
            t = char.ToUpper(t[0], culture) + t[1..];
        }
        t = t.TrimEnd(' ', ',', ';', '-', '–', '—');
        if (t.Length == 0) return t;
        var last = t[^1];
        if (char.IsLetterOrDigit(last) || last is ')' or ']' or '"' or '»' or '%' or '\'' or '’' or '”') t += ".";
        return t;
    }
}
