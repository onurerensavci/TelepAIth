import AppKit
import ApplicationServices
import Carbon.HIToolbox

/// Sohbete dosya ya da ekran görüntüsü bırakma ve yeni sohbet başlatma (Mochi'den esinlendi).
/// Yapıştırma için klavye kısayolu gönderir: Erişilebilirlik izni gerekir (sohbetleri izlemek için zaten veriliyor).
/// (Windows'ta ChatSender.cs)
enum ChatSender {
    /// Klavye kısayolu gönderebilir miyiz (Erişilebilirlik izni)?
    static var canType: Bool { AXIsProcessTrusted() }

    static func press(_ key: Int, _ flags: CGEventFlags) {
        let source = CGEventSource(stateID: .combinedSessionState)
        let down = CGEvent(keyboardEventSource: source, virtualKey: CGKeyCode(key), keyDown: true)
        let up = CGEvent(keyboardEventSource: source, virtualKey: CGKeyCode(key), keyDown: false)
        down?.flags = flags
        up?.flags = flags
        down?.post(tap: .cghidEventTap)
        up?.post(tap: .cghidEventTap)
    }

    /// Panodakini öndeki uygulamaya yapıştır: uygulamada ⌘V, terminaldeki Claude Code'da resim için ⌃V
    static func pastePasteboard(terminalImage: Bool = false) {
        press(kVK_ANSI_V, terminalImage ? .maskControl : .maskCommand)
    }

    /// Dosyaları panoya koy ve yapıştır; 1,5 sn sonra panoyu eski hâline getir.
    /// Terminaldeki Claude Code'a dosyanın kendisi değil yolu yapıştırılır.
    /// Yapıştıramıyorsak (izin yok) panoda bırakır: kullanıcı ⌘V'ye basar.
    static func paste(files: [URL], asText: Bool, press doPress: Bool) {
        let pb = NSPasteboard.general
        let saved: [NSPasteboardItem] = (pb.pasteboardItems ?? []).map { item in
            let copy = NSPasteboardItem()
            for t in item.types { if let d = item.data(forType: t) { copy.setData(d, forType: t) } }
            return copy
        }
        pb.clearContents()
        if asText {
            pb.setString(files.map { shellQuote($0.path) }.joined(separator: " ") + " ", forType: .string)
        } else {
            pb.writeObjects(files as [NSURL])
        }
        guard doPress else { return }
        pastePasteboard()
        DispatchQueue.main.asyncAfter(deadline: .now() + 1.5) {
            pb.clearContents()
            if !saved.isEmpty { pb.writeObjects(saved) }
        }
    }

    static func shellQuote(_ s: String) -> String {
        guard s.contains(where: { " '\"()&;$`\\*?[]{}<>|!#~".contains($0) }) else { return s }
        return "'" + s.replacingOccurrences(of: "'", with: "'\\''") + "'"
    }

    /// Seçerek ekran görüntüsü al (panoya, macOS'un ⌘⇧⌃4'ü gibi). Alındıysa true; Esc ile vazgeçilirse false.
    static func captureScreenshot(_ done: @escaping (Bool) -> Void) {
        let pb = NSPasteboard.general
        let before = pb.changeCount
        let p = Process()
        p.executableURL = URL(fileURLWithPath: "/usr/sbin/screencapture")
        p.arguments = ["-i", "-c"]
        p.terminationHandler = { _ in
            DispatchQueue.main.async {
                done(pb.changeCount != before && pb.canReadObject(forClasses: [NSImage.self], options: nil))
            }
        }
        do { try p.run() } catch { done(false) }
    }

    /// Yeni sohbet: Claude'da resmî claude://claude.ai/new bağlantısı (uygulama yoksa tarayıcıda claude.ai/new),
    /// ChatGPT'de uygulamayı öne getirip ⌘N
    static func newChat(source: String) {
        if source == "claude" {
            if let url = URL(string: "claude://claude.ai/new"), NSWorkspace.shared.urlForApplication(toOpen: url) != nil {
                NSWorkspace.shared.open(url)
            } else if let web = URL(string: "https://claude.ai/new") {
                NSWorkspace.shared.open(web)
            }
            return
        }
        let bundleID = "com.openai.chat"
        if let app = NSRunningApplication.runningApplications(withBundleIdentifier: bundleID).first {
            app.activate(options: [.activateAllWindows])
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.5) { if canType { press(kVK_ANSI_N, .maskCommand) } }
        } else if let url = NSWorkspace.shared.urlForApplication(withBundleIdentifier: bundleID) {
            // Yeni açılan ChatGPT zaten boş bir sohbetle başlar
            NSWorkspace.shared.openApplication(at: url, configuration: NSWorkspace.OpenConfiguration())
        } else if let web = URL(string: "https://chatgpt.com/") {
            NSWorkspace.shared.open(web)
        }
    }

    /// Claude Code'u son çalıştığı klasörde Terminal'de başlat (yoksa ev klasöründe)
    static func startClaudeCode(in dir: String?) {
        let fm = FileManager.default
        var isDir: ObjCBool = false
        let folder = dir.flatMap { fm.fileExists(atPath: $0, isDirectory: &isDir) && isDir.boolValue ? $0 : nil } ?? NSHomeDirectory()
        let folderURL = fm.homeDirectoryForCurrentUser.appendingPathComponent(".telepaith", isDirectory: true)
        try? fm.createDirectory(at: folderURL, withIntermediateDirectories: true)
        let script = folderURL.appendingPathComponent("yeni-claude-code.command")
        let body = "#!/bin/zsh -l\ncd \(shellQuote(folder)) || exit 1\nclear\nexec claude\n"
        do {
            try body.write(to: script, atomically: true, encoding: .utf8)
            try fm.setAttributes([.posixPermissions: 0o755], ofItemAtPath: script.path)
            NSWorkspace.shared.open(script)
        } catch {
            AppWatcher.log("Claude Code başlatılamadı: \(error.localizedDescription)")
        }
    }
}

/// Robot penceresinin kökü: üstüne bırakılan dosyaları yakalar (kafa ve balon içindeki SwiftUI görünümünde çizilir)
final class DropRootView: NSView {
    /// Bırakılan dosyalar ve bırakıldığı nokta (pencere koordinatında)
    var onDropFiles: (([URL], NSPoint) -> Void)?
    var accepts: (() -> Bool)?

    private func files(_ info: NSDraggingInfo) -> [URL] {
        (info.draggingPasteboard.readObjects(forClasses: [NSURL.self], options: [.urlReadingFileURLsOnly: true]) as? [URL]) ?? []
    }

    override func draggingEntered(_ sender: NSDraggingInfo) -> NSDragOperation {
        (accepts?() ?? false) && !files(sender).isEmpty ? .copy : []
    }

    override func draggingUpdated(_ sender: NSDraggingInfo) -> NSDragOperation {
        (accepts?() ?? false) && !files(sender).isEmpty ? .copy : []
    }

    override func performDragOperation(_ sender: NSDraggingInfo) -> Bool {
        let urls = files(sender)
        guard !urls.isEmpty else { return false }
        onDropFiles?(urls, sender.draggingLocation)
        return true
    }
}
