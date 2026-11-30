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
