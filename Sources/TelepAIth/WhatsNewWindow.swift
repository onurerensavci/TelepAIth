import AppKit
import SwiftUI

/// "Bu sürümde neler var" penceresi: güncellemeden sonra, whatsnew.json'da "screen": true işaretli sürümlerde açılır;
/// sağ tık → Diğer → Neler yeni ile her zaman yeniden açılır. (Windows'ta WhatsNewWindow)
enum WhatsNewWindow {
    private static var window: NSWindow?

    static func show(_ entries: [WhatsNew.Entry]) {
        guard !entries.isEmpty else { return }
        window?.close()
        let w = NSWindow(contentRect: NSRect(x: 0, y: 0, width: 540, height: 580),
                         styleMask: [.titled, .closable, .fullSizeContentView], backing: .buffered, defer: false)
        w.titlebarAppearsTransparent = true
        w.title = loc("Neler yeni", "What's new")
        w.isReleasedWhenClosed = false
        w.contentView = NSHostingView(rootView: WhatsNewView(entries: entries) {
            window?.close()
            window = nil
        })
        w.center()
        window = w
        NSApp.activate(ignoringOtherApps: true)
        w.makeKeyAndOrderFront(nil)
    }
}

private struct WhatsNewView: View {
    let entries: [WhatsNew.Entry]
    let close: () -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack(spacing: 14) {
                Text("🎁").font(.system(size: 44))
                VStack(alignment: .leading, spacing: 3) {
                    Text(loc("TelepAIth \(entries[0].version) geldi!", "TelepAIth \(entries[0].version) is here!"))
                        .font(.title2.weight(.bold))
                    Text(loc("Bu sürümde neler var", "What's in this version")).foregroundColor(.secondary)
                }
            }
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    ForEach(entries, id: \.version) { e in
                        VStack(alignment: .leading, spacing: 10) {
                            if entries.count > 1 {
                                Text(e.version).font(.headline).foregroundColor(.secondary)
                            }
                            ForEach(Array(e.items.enumerated()), id: \.offset) { _, item in
                                let parts = WhatsNew.splitIcon(item)
                                HStack(alignment: .top, spacing: 12) {
                                    Text(parts.icon ?? "✨").font(.system(size: 18)).frame(width: 26)
                                    Text(parts.text).fixedSize(horizontal: false, vertical: true)
                                    Spacer(minLength: 0)
                                }
                                .padding(.vertical, 8)
                                .padding(.horizontal, 12)
                                .background(RoundedRectangle(cornerRadius: 8).fill(Color.primary.opacity(0.05)))
                            }
                        }
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
            }
            HStack {
                Text(loc("Bunu sağ tık → Diğer → Neler yeni'den yeniden açabilirsin.",
                         "Open this again from right-click → More → What's new."))
                    .font(.caption).foregroundColor(.secondary)
                Spacer()
                Button(loc("Harika!", "Great!")) { close() }
                    .keyboardShortcut(.defaultAction)
            }
        }
        .padding(.horizontal, 26)
        .padding(.top, 34)
        .padding(.bottom, 22)
        .frame(width: 540, height: 580)
    }
}
