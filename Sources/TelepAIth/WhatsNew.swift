import Foundation

/// Yenilikler (Windows'ta TelepAIth.Core/WhatsNew.cs, aynı kurallar): assets/whatsnew.json'dan gömülü liste ve GitHub sürüm notları.
/// Güncellemeye basınca kısaca ne geldiğini, güncellemeden sonra da yeni bir özelliği robot söyler.
enum WhatsNew {
    struct Entry {
        let version: String
        let tr: [String]
        let en: [String]
        /// whatsnew.json'da "screen": true — güncellemeden sonra "Neler yeni" penceresi açılır (sadece istenen sürümlerde)
        var screen = false
        var items: [String] { Language.current == .tr ? tr : en }
    }

    /// Güncellemeden sonra pencere açılacak mı: last'tan sonraki, current'a kadarki sürümler (yeniden eskiye);
    /// aralarında "screen" işaretlisi yoksa boş (o zaman robot sadece balonda söyler). (Windows'ta WhatsNew.ScreenEntries)
    static func screenEntries(after last: String, upTo current: String) -> [Entry] {
        let range = all.filter { Updater.isNewer($0.version, than: last) && !Updater.isNewer($0.version, than: current) && !$0.items.isEmpty }
        return range.contains(where: \.screen) ? range : []
    }

    /// Menüden "Neler yeni": en son pencereli sürüm, yoksa en son sürüm
    static var latestScreen: Entry? { all.first(where: \.screen) ?? all.first }

    /// Maddenin başındaki emoji (varsa) ve kalan metin: "📎 Dosya…" → ("📎", "Dosya…")
    static func splitIcon(_ item: String) -> (icon: String?, text: String) {
        let t = item.trimmingCharacters(in: .whitespaces)
        guard let space = t.firstIndex(of: " "), t.distance(from: t.startIndex, to: space) <= 4, space > t.startIndex else { return (nil, t) }
        let head = String(t[..<space])
        if head.contains(where: { $0.isLetter || $0.isNumber }) { return (nil, t) }
        return (head, String(t[t.index(after: space)...]).trimmingCharacters(in: .whitespaces))
    }

    static let all: [Entry] = parse(WhatsNewData.json)

    static func parse(_ json: String) -> [Entry] {
        guard let arr = (try? JSONSerialization.jsonObject(with: Data(json.utf8))) as? [[String: Any]] else { return [] }
        return arr.map { n in
            Entry(version: n["version"] as? String ?? "", tr: (n["tr"] as? [String] ?? []).filter { !$0.isEmpty },
                  en: (n["en"] as? [String] ?? []).filter { !$0.isEmpty }, screen: n["screen"] as? Bool ?? false)
        }
    }

    static func entry(for version: String) -> Entry? {
        let v = version.hasPrefix("v") ? String(version.dropFirst()) : version
        return all.first { $0.version == v }
    }

    /// Sürümün kısa özeti: GitHub notlarındaki "<!-- tr -->" / "<!-- en -->" bölümü, yoksa gömülü liste,
    /// o da yoksa notlardaki "- " maddeleri ("Full Changelog" gibi satırlar atlanır).
    static func summary(_ version: String, notes: String?, max: Int = 4) -> [String] {
        let lines = (notes ?? "").replacingOccurrences(of: "\r", with: "").components(separatedBy: "\n")
            .map { $0.trimmingCharacters(in: .whitespaces) }
        let marker = Language.current == .tr ? "<!-- tr -->" : "<!-- en -->"
        var items: [String] = []
        if let start = lines.firstIndex(of: marker) {
            items = lines[(start + 1)...].prefix { !$0.hasPrefix("<!--") }.filter { $0.hasPrefix("- ") }
                .map { String($0.dropFirst(2)).trimmingCharacters(in: .whitespaces) }
        }
        if items.isEmpty, let e = entry(for: version) { items = e.items }
        if items.isEmpty {
            items = lines.filter { $0.hasPrefix("- ") || $0.hasPrefix("* ") }.map { String($0.dropFirst(2)).trimmingCharacters(in: .whitespaces) }
                .filter { !$0.contains("http") && !$0.contains("@") }
        }
        return Array(items.prefix(max))
    }

    /// Balonda madde listesi: "\n• …\n• …" (boşsa boş)
    static func bullets(_ items: [String]) -> String {
        items.isEmpty ? "" : "\n• " + items.joined(separator: "\n• ")
    }

    /// Güncellemeden sonra robotun söylediği: "🎁 0.24.0 geldi! Neler var:" ve ilk üç madde
    static func afterUpdate(_ version: String) -> String? {
        guard let e = entry(for: version), !e.items.isEmpty else { return nil }
        return "🎁 " + loc("\(version) geldi! Neler var:", "\(version) is here! What's new:") + bullets(Array(e.items.prefix(3)))
    }
}
