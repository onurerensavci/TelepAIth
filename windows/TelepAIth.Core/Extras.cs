using static TelepAIth.Core.Text;

namespace TelepAIth.Core;

/// <summary>
/// Odak turu (pomodoro): 25 dakika çalış, 5 dakika mola. Robot başında ve sonunda söyler. (Mac'te FocusTimer)
/// </summary>
public sealed class FocusTimer
{
    public const double WorkSeconds = 25 * 60, BreakSeconds = 5 * 60;
    public enum Phase { Off, Work, Break }
    public enum Change { None, WorkDone, BreakDone }

    public Phase Current { get; private set; } = Phase.Off;
    public DateTime EndsAt { get; private set; }

    public void Start(DateTime now) { Current = Phase.Work; EndsAt = now.AddSeconds(WorkSeconds); }
    public void Stop() => Current = Phase.Off;
    public double Remaining(DateTime now) => Current == Phase.Off ? 0 : Math.Max(0, (EndsAt - now).TotalSeconds);
    public int MinutesLeft(DateTime now) => (int)Math.Ceiling(Remaining(now) / 60);

    /// <summary>Süre dolduysa sonraki adıma geçer: çalışma bitince mola başlar, mola bitince tur kapanır.</summary>
    public Change Tick(DateTime now)
    {
        if (Current == Phase.Off || now < EndsAt) return Change.None;
        if (Current == Phase.Work) { Current = Phase.Break; EndsAt = now.AddSeconds(BreakSeconds); return Change.WorkDone; }
        Current = Phase.Off;
        return Change.BreakDone;
    }

    /// <summary>Menüdeki satır: "🍅 Odak turu (25 dk)" ya da "🍅 Odak turu: 18 dk kaldı · durdur"</summary>
    public string MenuTitle(DateTime now) => Current switch
    {
        Phase.Work => "🍅 " + L($"Odak turu: {MinutesLeft(now)} dk kaldı · durdur", $"Focus round: {MinutesLeft(now)} min left · stop"),
        Phase.Break => "☕ " + L($"Mola: {MinutesLeft(now)} dk kaldı · durdur", $"Break: {MinutesLeft(now)} min left · stop"),
        _ => "🍅 " + L("Odak turu (25 dk)", "Focus round (25 min)"),
    };
}

/// <summary>Pazartesi sabahı geçen haftanın özeti (Mac'te WeeklyRecap)</summary>
public static class WeeklyRecap
{
    /// <summary>Pazartesi, saat 9'dan sonra ve bu hafta henüz söylenmediyse</summary>
    public static bool Due(DateTime now, string? lastShown) =>
        now.DayOfWeek == DayOfWeek.Monday && now.Hour >= 9 && lastShown != DailyStats.DayKey(now);

    private static readonly string[] DaysTr = { "pazar", "pazartesi", "salı", "çarşamba", "perşembe", "cuma", "cumartesi" };
    private static readonly string[] DaysEn = { "Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday" };

    /// <summary>"Geçen hafta AI'ların 14 sa çalıştı, 63 iş bitti.\nEn çok: TelepAIth (%42) · En yoğun gün: perşembe"</summary>
    public static string? Text(Effort e)
    {
        if (e.TotalSeconds < 60) return null;
        var dur = ShortDuration(e.TotalSeconds);
        var text = L($"Geçen hafta AI'ların {dur} çalıştı, {e.TotalTurns} iş bitti.",
                     $"Last week your AIs worked {dur} and finished {e.TotalTurns} tasks.");
        var parts = new List<string>();
        if (e.Projects.Count > 0)
        {
            var top = e.Projects[0];
            var pct = (int)Math.Round(top.Share * 100);
            parts.Add(L($"En çok: {top.Name} (%{pct})", $"Top project: {top.Name} ({pct}%)"));
        }
        var busiest = e.Days.OrderByDescending(d => d.SecondsBySource.Values.Sum()).FirstOrDefault();
        if (busiest != null && busiest.SecondsBySource.Values.Sum() > 0
            && DateTime.TryParseExact(busiest.Day, "yyyy-MM-dd", System.Globalization.CultureInfo.InvariantCulture,
                                      System.Globalization.DateTimeStyles.None, out var date))
        {
            var i = (int)date.DayOfWeek;
            parts.Add(L($"En yoğun gün: {DaysTr[i]}", $"Busiest day: {DaysEn[i]}"));
        }
        return parts.Count > 0 ? text + "\n" + string.Join(" · ", parts) : text;
    }
}

/// <summary>
/// Robotun sağ tık menüsü: ana menüdeki satırlar ve çizgiler, sırasıyla; işaretsizler "Diğer"in içinde.
/// Ayarlar → Sağ tık menüsü'nden ve kurulum sihirbazında sürükle-bırakla düzenlenir.
/// "-" bir çizgi, "settings" Ayarlar satırı (her zaman menüde, yeri değişebilir). Güncelle (varsa) en üstte. (Mac'te RobotMenu)
/// </summary>
/// <summary>
/// Kurulum sihirbazının bir kez yeniden gösterilmesi: Version sürümüne (ya da sonrasına) güncelleyen herkes sihirbazı bir kez
/// daha görür; yeni kuranlar zaten görür. seen: sihirbazın en son gösterildiği "yeniden gösterme" sürümü. (Mac'te OnboardingReplay)
/// </summary>
/// <summary>
/// Ekran sabitleme. Prefs.PinnedDisplay: boş otomatik (robot Claude/GPT penceresi hangi ekrandaysa oraya gider), dolu: o ekranın
/// kalıcı kimliği; robot o ekrandan çıkmaz. Kimlik ekranın kendisine bağlı: ekranlar yeniden dizilse, ana ekran değişse, söküp
/// takılsa da aynı ekranı bulur. Sabit ekran takılı değilken geçici olarak ana ekranda durur, takılınca geri döner.
/// Numara yalnızca menüde ve Ayarlar'da gösterilir: 1 ana ekran, sonra soldan sağa. (Mac'te ScreenPin, aynı kurallar)
/// </summary>
public static class ScreenPin
{
    /// <summary>Ekranların numara sırası: verilen listenin indeksleri (ana ekran önce, sonra soldan sağa)</summary>
    public static List<int> Order(IReadOnlyList<(double X, bool Primary)> screens) =>
        Enumerable.Range(0, screens.Count).OrderBy(i => screens[i].Primary ? 0 : 1).ThenBy(i => screens[i].X).ThenBy(i => i).ToList();

    /// <summary>Sabitlenen ekranın listedeki indeksi; otomatikse ya da o numarada ekran yoksa null</summary>
    public static int? Pinned(int pin, IReadOnlyList<(double X, bool Primary)> screens)
    {
        var order = Order(screens);
        return pin >= 1 && pin <= order.Count ? order[pin - 1] : null;
    }

    /// <summary>Listedeki bir ekranın numarası (1'den)</summary>
    public static int Number(int index, IReadOnlyList<(double X, bool Primary)> screens) => Order(screens).IndexOf(index) + 1;

    /// <summary>Sabit ekranın listedeki indeksi: kimliği eşleşen ekran; takılı değilse geçici olarak ana ekran (yoksa ilk ekran);
    /// otomatikse ya da hiç ekran yoksa null</summary>
    public static int? Resolve(string? id, IReadOnlyList<string> ids, IReadOnlyList<(double X, bool Primary)> screens)
    {
        if (string.IsNullOrEmpty(id) || screens.Count == 0) return null;
        for (var i = 0; i < ids.Count && i < screens.Count; i++) if (ids[i] == id) return i;
        for (var i = 0; i < screens.Count; i++) if (screens[i].Primary) return i;
        return 0;
    }

    /// <summary>Menüde ve Ayarlar'da işaretli numara: 0 otomatik, -1 sabit ekran takılı değil, 1, 2…: o ekran</summary>
    public static int SelectedNumber(string? id, IReadOnlyList<string> ids, IReadOnlyList<(double X, bool Primary)> screens)
    {
        if (string.IsNullOrEmpty(id)) return 0;
        var i = ids.ToList().IndexOf(id);
        return i >= 0 && i < screens.Count ? Number(i, screens) : -1;
    }
}

public static class OnboardingReplay
{
    public const string Version = "0.33.1";
    public static bool Due(bool done, string? seen) => !done || seen != Version;
}

public static class RobotMenu
{
    public sealed record Item(string Id, string Emoji, string Glyph, string Tr, string En, int Group, bool DefaultMain)
    {
        public string Title => L(Tr, En);
    }

    public const string Separator = "-";
    public const string SettingsId = "settings";

    public static readonly Item[] All =
    {
        new("lock", "🔒", "\uE72E", "Kilitle", "Lock", 0, true),
        new("mute", "🔇", "\uE74F", "Sessize al", "Mute", 0, true),
        new("focus", "🌙", "\uE708", "Odak modu (1 saat)", "Focus mode (1 hour)", 0, true),
        new("ontop", "📌", "\uE718", "Her zaman üstte", "Always on top", 0, true),
        new("screen", "🖥️", "\uE7F4", "Ekran", "Display", 0, true),
        new("room", "🏠", "\uE80F", "Robotun odası", "Robot's room", 1, true),
        new("summary", "📊", "\uE787", "Bugünün özeti", "Today's summary", 1, true),
        new("newchat", "✨", "\uE710", "Yeni sohbet", "New chat", 2, true),
        new("screenshot", "📸", "\uE722", "Ekran görüntüsünü sohbete gönder", "Send a screenshot to the chat", 2, true),
        new("pomodoro", "🍅", "\uE916", "Odak turu (25 dk)", "Focus round (25 min)", 2, true),
        new("checkupdates", "🔄", "\uE895", "Güncellemeleri denetle", "Check for updates", 3, true),
        new("history", "🕘", "\uE81C", "Son olaylar", "Recent events", 4, false),
        new("diagnostics", "🩺", "\uE9D9", "Teşhis", "Diagnostics", 4, false),
        new("bug", "🐞", "\uEBE8", "Hata bildir", "Report a problem", 4, false),
        new("whatsnew", "🎁", "\uE789", "Neler yeni", "What's new", 4, false),
        new("hide", "🙈", "\uED1A", "Robotu gizle", "Hide robot", 5, false),
        new(SettingsId, "⚙️", "\uE713", "Ayarlar", "Settings", 9, true),
    };

    private static readonly string[] Extras = { "newchat", "screenshot", "pomodoro" };

    public static Item? Find(string id) => All.FirstOrDefault(i => i.Id == id);

    /// <summary>Gruplara göre çizgili liste (varsayılan düzen ve eski kayıtların çevrilmesi için)</summary>
    private static List<string> WithGroupSeparators(IEnumerable<string> ids)
    {
        var list = new List<string>();
        int? last = null;
        foreach (var id in ids)
        {
            if (Find(id) is not { } info) continue;
            if (last is { } g && g != info.Group) list.Add(Separator);
            list.Add(id);
            last = info.Group;
        }
        return list;
    }

    /// <summary>Kayıtta olmayan yeni bir satır: kendi grubunun son satırının arkasına; grubu menüde yoksa Ayarlar'dan önce</summary>
    private static void InsertNew(List<string> main, Item item)
    {
        var at = main.FindLastIndex(t => Find(t) is { } f && f.Group == item.Group && f.Id != SettingsId);
        if (at >= 0) main.Insert(at + 1, item.Id);
        else InsertBeforeSettings(main, item.Id);
    }

    /// <summary>Yeni bir satırı Ayarlar'dan (ve üstündeki çizgiden) önceye koy</summary>
    private static void InsertBeforeSettings(List<string> main, string id)
    {
        var at = main.IndexOf(SettingsId);
        if (at < 0) { main.Add(id); return; }
        if (at > 0 && main[at - 1] == Separator) at--;
        main.Insert(at, id);
    }

    /// <summary>
    /// Kayıttan menü düzeni: ana menü (satırlar ve "-" çizgiler, sırasıyla) ve Diğer'dekiler (katalog sırasıyla).
    /// Kayıt yoksa varsayılan; eski biçim (çizgisiz) gruplara göre çizgiyle çevrilir; kayıtta bilinmeyen yeni satırlar
    /// varsayılan yerine (Ayarlar'dan önce) gider. extrasOff: eski "Sağ tık menüsünde yeni sohbet…" anahtarı kapalıydı.
    /// </summary>
    public static (List<string> Main, List<string> More) Parse(string? raw, bool extrasOff = false)
    {
        var main = new List<string>();
        var known = new HashSet<string>();
        if (!string.IsNullOrWhiteSpace(raw))
        {
            var parts = raw.Split('|');
            var v2 = parts[0] == "2";
            var tokens = (v2 ? (parts.Length > 1 ? parts[1] : "") : parts[0]).Split(',', StringSplitOptions.RemoveEmptyEntries);
            var knownPart = v2 ? (parts.Length > 2 ? parts[2] : "") : (parts.Length > 1 ? parts[1] : "");
            foreach (var t in tokens)
                if (t == Separator || (Find(t) != null && !main.Contains(t))) main.Add(t);
            if (!v2)
            {
                main = WithGroupSeparators(main.Where(t => t != Separator));
                if (!main.Contains(SettingsId)) { main.Add(Separator); main.Add(SettingsId); }
            }
            known.UnionWith(knownPart.Split(',', StringSplitOptions.RemoveEmptyEntries));
            known.UnionWith(main);
            if (!v2) known.Add(SettingsId);
        }
        else
        {
            main = WithGroupSeparators(All.Where(i => i.DefaultMain && !(extrasOff && Extras.Contains(i.Id))).Select(i => i.Id));
            known.UnionWith(All.Select(i => i.Id));
        }
        foreach (var i in All)
            if (!known.Contains(i.Id) && !main.Contains(i.Id) && i.DefaultMain) InsertNew(main, i);
        if (!main.Contains(SettingsId)) { main.Add(Separator); main.Add(SettingsId); }
        var more = All.Select(i => i.Id).Where(id => id != SettingsId && !main.Contains(id)).ToList();
        return (main, more);
    }

    public static string Serialize(IEnumerable<string> main) => "2|" + string.Join(",", main) + "|" + string.Join(",", All.Select(i => i.Id));

    /// <summary>Menüde gösterilecek hâl: art arda, en baştaki ve en sondaki çizgiler atılır</summary>
    public static List<string> Normalize(IEnumerable<string> tokens)
    {
        var list = new List<string>();
        foreach (var t in tokens)
        {
            if (t == Separator && (list.Count == 0 || list[^1] == Separator)) continue;
            list.Add(t);
        }
        while (list.Count > 0 && list[^1] == Separator) list.RemoveAt(list.Count - 1);
        return list;
    }

    /// <summary>Satırı ana menüye al (Ayarlar'dan önce) ya da Diğer'e gönder; Ayarlar her zaman menüde kalır</summary>
    public static List<string> SetShown(List<string> main, string id, bool shown)
    {
        if (id == SettingsId || Find(id) == null) return main.ToList();
        var list = main.Where(x => x != id).ToList();
        if (shown) InsertBeforeSettings(list, id);
        return list;
    }

    /// <summary>Sürükle-bırak: from'daki satırı to'nun yerine taşı</summary>
    public static List<string> MoveTo(List<string> main, int from, int to)
    {
        var list = main.ToList();
        if (from < 0 || from >= list.Count || to < 0 || to >= list.Count || from == to) return list;
        var t = list[from];
        list.RemoveAt(from);
        list.Insert(to, t);
        return list;
    }

    /// <summary>Çizgi ekle (Ayarlar'dan önce; sonra sürükleyip yerine koyulur)</summary>
    public static List<string> AddSeparator(List<string> main)
    {
        var list = main.ToList();
        var at = list.IndexOf(SettingsId);
        list.Insert(at < 0 ? list.Count : at, Separator);
        return list;
    }

    /// <summary>Bir çizgiyi sil</summary>
    public static List<string> RemoveAt(List<string> main, int index)
    {
        var list = main.ToList();
        if (index >= 0 && index < list.Count && list[index] == Separator) list.RemoveAt(index);
        return list;
    }

    public static (List<string> Main, List<string> More) Current => Parse(Prefs.RobotMenu, !Prefs.ExtraMenu);
    private static void Save(List<string> main) => Prefs.RobotMenu = Serialize(main);
    public static void SetShown(string id, bool shown) => Save(SetShown(Current.Main, id, shown));
    public static void MoveTo(int from, int to) => Save(MoveTo(Current.Main, from, to));
    public static void AddSeparator() => Save(AddSeparator(Current.Main));
    public static void RemoveAt(int index) => Save(RemoveAt(Current.Main, index));
    public static void Reset() { Prefs.RobotMenu = null; Prefs.ExtraMenu = true; }
}

/// <summary>Ayarlar penceresindeki arama: ayarın adı → hangi sayfada (Mac'te SettingsIndex, aynı liste)</summary>
public static class SettingsIndex
{
    /// <summary>Page: 0 Genel, 1 Bildirimler, 2 Ses, 3 Odak ve özet, 4 Bağlantılar, 5 Sağ tık menüsü</summary>
    public sealed record Entry(string Tr, string En, int Page)
    {
        public string Title => L(Tr, En);
    }

    public static readonly Entry[] All =
    {
        new("Dil", "Language", 0),
        new("Robot boyutu", "Robot size", 0),
        new("Açılışta başlasın", "Start at login", 0),
        new("Robotu göster", "Show the robot", 0),
        new("Her zaman üstte", "Always on top", 0),
        new("Ekran sabitleme (Ekran 1, Ekran 2)", "Pin to a display (Display 1, Display 2)", 0),
        new("Kilitli", "Locked", 0),
        new("Pencereye uç", "Fly to the window", 0),
        new("Güncellemeleri otomatik kur", "Install updates automatically", 0),
        new("Robota bırakılan dosyayı sohbete ekle", "Add dropped files to the chat", 0),
        new("Düzenlemelerde satır sayısı (+12 −3)", "Line counts for edits (+12 −3)", 0),
        new("Minik kafalar", "Mini heads", 0),
        new("Eyleme göre emojiler", "Emojis for each action", 0),
        new("Boştayken laf atsın", "Idle chatter", 0),
        new("Uzun bekleyince ısrar ve hatırlatma", "Nudge and remind when waiting long", 1),
        new("Sistem bildirimleri", "System notifications", 1),
        new("Test bildirimi", "Test notification", 1),
        new("Sessize al", "Mute", 2),
        new("Neye ses çıksın", "What makes a sound", 2),
        new("Robotun kısa sesleri", "Robot's short sounds", 2),
        new("Önemli anları sesli söylesin", "Say important moments out loud", 2),
        new("Odak modu", "Focus mode", 3),
        new("Toplantıda kendiliğinden odak", "Automatic focus in meetings", 3),
        new("Günün özeti", "Daily summary", 3),
        new("Haftanın özeti (pazartesi)", "Weekly recap (Monday)", 3),
        new("Claude ve ChatGPT uygulamalarını izle", "Watch the Claude and ChatGPT apps", 4),
        new("Claude Code bağlantısı", "Claude Code connection", 4),
        new("Codex bağlantısı", "Codex connection", 4),
        new("Anlatıcı (telepaith_say)", "Narrator (telepaith_say)", 4),
        new("Kullanım sınırları ve halkalar", "Usage limits and rings", 4),
        new("Sohbet listesinde kullanım satırı", "Usage line in the chat list", 4),
        new("Sağ tık menüsünü düzenle", "Edit the right-click menu", 5),
    };

    /// <summary>Karşılaştırma için: küçük harf, Türkçe ı/İ → i</summary>
    public static string Fold(string s) =>
        s.Replace("İ", "i").Replace("I", "i").ToLowerInvariant().Replace("ı", "i").Replace("\u0307", "");

    /// <summary>Adında (Türkçe ya da İngilizce) arananı içeren ayarlar, listedeki sırayla</summary>
    public static List<Entry> Search(string query, int limit = 7)
    {
        var q = Fold(query.Trim());
        if (q.Length == 0) return new List<Entry>();
        return All.Where(e => Fold(e.Tr).Contains(q, StringComparison.Ordinal) || Fold(e.En).Contains(q, StringComparison.Ordinal)).Take(limit).ToList();
    }
}
