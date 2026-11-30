using System.Text.Json.Nodes;
using static TelepAIth.Core.Text;

namespace TelepAIth.Core;

/// <summary>
/// Yenilikler (Mac'te WhatsNew.swift, aynı kurallar): assets/whatsnew.json'dan gömülü liste ve GitHub sürüm notları.
/// Güncellemeye basınca kısaca ne geldiğini, güncellemeden sonra da yeni bir özelliği robot söyler.
/// </summary>
public static class WhatsNew
{
    /// <summary>Screen: whatsnew.json'da "screen": true — güncellemeden sonra "Neler yeni" penceresi açılır
    /// (sadece istenen sürümlerde işaretlenir; docs/GELISTIRME.md)</summary>
    public sealed record Entry(string Version, IReadOnlyList<string> Tr, IReadOnlyList<string> En, bool Screen = false)
    {
        public IReadOnlyList<string> Items => Lang.Current == Language.Tr ? Tr : En;
    }

    /// <summary>
    /// Güncellemeden sonra pencere açılacak mı: last'tan sonraki, current'a kadarki sürümler (yeniden eskiye);
    /// aralarında "screen" işaretlisi yoksa boş (o zaman robot sadece balonda söyler). (Mac'te WhatsNew.screenEntries)
    /// </summary>
    public static List<Entry> ScreenEntries(string last, string current)
    {
        var range = All.Where(e => VersionCompare.IsNewer(e.Version, last) && !VersionCompare.IsNewer(e.Version, current) && e.Items.Count > 0).ToList();
        return range.Any(e => e.Screen) ? range : new List<Entry>();
    }

    /// <summary>Menüden "Neler yeni": en son pencereli sürüm, yoksa en son sürüm</summary>
    public static Entry? LatestScreen => All.FirstOrDefault(e => e.Screen) ?? All.FirstOrDefault();

    /// <summary>Maddenin başındaki emoji (varsa) ve kalan metin: "📎 Dosya…" → ("📎", "Dosya…")</summary>
    public static (string? Icon, string Text) SplitIcon(string item)
    {
        var t = item.TrimStart();
        var space = t.IndexOf(' ');
        if (space <= 0 || space > 4) return (null, t);
        var head = t[..space];
        return head.Any(char.IsLetterOrDigit) ? (null, t) : (head, t[(space + 1)..].TrimStart());
    }

    private static List<Entry>? _all;

    public static IReadOnlyList<Entry> All => _all ??= Parse(WhatsNewData.Json);

    public static List<Entry> Parse(string json)
    {
        var list = new List<Entry>();
        if (JsonNode.Parse(json) is not JsonArray arr) return list;
        foreach (var n in arr.OfType<JsonObject>())
        {
            static List<string> Items(JsonNode? a) => (a as JsonArray)?.Select(x => x?.GetValue<string>() ?? "").Where(s => s.Length > 0).ToList() ?? new();
            list.Add(new Entry(n.Str("version") ?? "", Items(n["tr"]), Items(n["en"]), n["screen"]?.GetValue<bool>() ?? false));
        }
        return list;
    }

    public static Entry? For(string version) => All.FirstOrDefault(e => e.Version == version.TrimStart('v'));

    /// <summary>
    /// Sürümün kısa özeti: GitHub notlarındaki "&lt;!-- tr --&gt;" / "&lt;!-- en --&gt;" bölümü, yoksa gömülü liste,
    /// o da yoksa notlardaki "- " maddeleri ("Full Changelog" gibi satırlar atlanır).
    /// </summary>
    public static List<string> Summary(string version, string? notes, int max = 4)
    {
        var lines = (notes ?? "").Replace("\r", "").Split('\n').Select(l => l.Trim()).ToList();
        var marker = Lang.Current == Language.Tr ? "<!-- tr -->" : "<!-- en -->";
        var start = lines.IndexOf(marker);
        var items = new List<string>();
        if (start >= 0)
            items = lines.Skip(start + 1).TakeWhile(l => !l.StartsWith("<!--")).Where(l => l.StartsWith("- ")).Select(l => l[2..].Trim()).ToList();
        if (items.Count == 0 && For(version) is { } e) items = e.Items.ToList();
        if (items.Count == 0)
            items = lines.Where(l => l.StartsWith("- ") || l.StartsWith("* ")).Select(l => l[2..].Trim())
                .Where(l => !l.Contains("http") && !l.Contains("@")).ToList();
        return items.Take(max).ToList();
    }

    /// <summary>Balonda madde listesi: "\n• …\n• …" (boşsa boş)</summary>
    public static string Bullets(IReadOnlyList<string> items) => items.Count == 0 ? "" : "\n• " + string.Join("\n• ", items);

    /// <summary>Güncellemeden sonra robotun söylediği: "🎁 0.24.0 geldi! Neler var:" ve ilk üç madde</summary>
    public static string? AfterUpdate(string version) =>
        For(version) is { Items.Count: > 0 } e
            ? "🎁 " + L($"{version} geldi! Neler var:", $"{version} is here! What's new:") + Bullets(e.Items.Take(3).ToList())
            : null;
}
