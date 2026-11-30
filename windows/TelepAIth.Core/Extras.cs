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
/// Robotun sağ tık menüsü: hangi satırlar ana menüde ve hangi sırayla; işaretsizler "Diğer"in içinde.
/// Ayarlar → Sağ tık menüsü'nden ve kurulum sihirbazında düzenlenir. Güncelle (varsa) en üstte, Ayarlar her zaman menüde. (Mac'te RobotMenu)
/// </summary>
public static class RobotMenu
{
    public sealed record Item(string Id, string Emoji, string Glyph, string Tr, string En, int Group, bool DefaultMain)
    {
        public string Title => L(Tr, En);
    }

    public static readonly Item[] All =
    {
        new("lock", "🔒", "\uE72E", "Kilitle", "Lock", 0, true),
        new("mute", "🔇", "\uE74F", "Sessize al", "Mute", 0, true),
        new("focus", "🌙", "\uE708", "Odak modu (1 saat)", "Focus mode (1 hour)", 0, true),
        new("ontop", "📌", "\uE718", "Her zaman üstte", "Always on top", 0, true),
        new("room", "🏠", "\uE80F", "Robotun odası", "Robot's room", 1, true),
        new("summary", "📊", "\uE787", "Bugünün özeti", "Today's summary", 1, true),
        new("newchat", "✨", "\uE710", "Yeni sohbet", "New chat", 2, true),
        new("screenshot", "📸", "\uE722", "Ekran görüntüsünü sohbete gönder", "Send a screenshot to the chat", 2, true),
        new("pomodoro", "🍅", "\uE916", "Odak turu (25 dk)", "Focus round (25 min)", 2, true),
        new("checkupdates", "🔄", "\uE895", "Güncellemeleri denetle", "Check for updates", 3, true),
        new("history", "🕘", "\uE81C", "Son olaylar", "Recent events", 4, false),
        new("diagnostics", "🩺", "\uE9D9", "Teşhis", "Diagnostics", 4, false),
        new("bug", "🐞", "\uEBE8", "Hata bildir", "Report a problem", 4, false),
        new("hide", "🙈", "\uED1A", "Robotu gizle", "Hide robot", 5, false),
    };

    private static readonly string[] Extras = { "newchat", "screenshot", "pomodoro" };

    public static Item? Find(string id) => All.FirstOrDefault(i => i.Id == id);

    /// <summary>
    /// Kayıttan menü düzeni: ana menüdekiler (sırasıyla) ve Diğer'dekiler (katalog sırasıyla).
    /// Kayıtta bilinmeyen yeni satırlar varsayılan yerine gider. extrasOff: eski "Sağ tık menüsünde yeni sohbet…" anahtarı kapalıydı.
    /// </summary>
    public static (List<string> Main, List<string> More) Parse(string? raw, bool extrasOff = false)
    {
        var main = new List<string>();
        var known = new HashSet<string>();
        if (!string.IsNullOrWhiteSpace(raw))
        {
            var parts = raw.Split('|');
            foreach (var id in parts[0].Split(',', StringSplitOptions.RemoveEmptyEntries))
                if (Find(id) != null && !main.Contains(id)) main.Add(id);
            if (parts.Length > 1) known.UnionWith(parts[1].Split(',', StringSplitOptions.RemoveEmptyEntries));
            known.UnionWith(main);
        }
        foreach (var i in All)
        {
            if (known.Contains(i.Id) || main.Contains(i.Id)) continue;
            if (i.DefaultMain && !(raw == null && extrasOff && Extras.Contains(i.Id))) main.Add(i.Id);
        }
        var more = All.Select(i => i.Id).Where(id => !main.Contains(id)).ToList();
        return (main, more);
    }

    public static string Serialize(IEnumerable<string> main) => string.Join(",", main) + "|" + string.Join(",", All.Select(i => i.Id));

    /// <summary>Satırı ana menüye al (sona) ya da Diğer'e gönder</summary>
    public static List<string> SetShown(List<string> main, string id, bool shown)
    {
        var list = main.Where(x => x != id).ToList();
        if (shown && Find(id) != null) list.Add(id);
        return list;
    }

    /// <summary>Ana menüde bir satırı yukarı (-1) ya da aşağı (+1) taşı</summary>
    public static List<string> Move(List<string> main, string id, int delta)
    {
        var list = main.ToList();
        var i = list.IndexOf(id);
        var j = i + delta;
        if (i < 0 || j < 0 || j >= list.Count) return list;
        (list[i], list[j]) = (list[j], list[i]);
        return list;
    }

    public static (List<string> Main, List<string> More) Current => Parse(Prefs.RobotMenu, !Prefs.ExtraMenu);
    public static void SetShown(string id, bool shown) => Prefs.RobotMenu = Serialize(SetShown(Current.Main, id, shown));
    public static void Move(string id, int delta) => Prefs.RobotMenu = Serialize(Move(Current.Main, id, delta));
    public static void Reset() { Prefs.RobotMenu = null; Prefs.ExtraMenu = true; }
}
