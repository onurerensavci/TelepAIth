using System;
using System.Collections.Generic;
using System.Collections.Specialized;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Threading;
using TelepAIth.Core;

namespace TelepAIth;

/// <summary>
/// Sohbete dosya ya da ekran görüntüsü bırakma ve yeni sohbet başlatma (Mochi'den esinlendi).
/// Yapıştırmak için öndeki pencereye Ctrl+V gönderir. (Mac'te ChatSender.swift)
/// </summary>
internal static class ChatSender
{
    [DllImport("user32.dll")] private static extern void keybd_event(byte vk, byte scan, uint flags, UIntPtr extra);
    [DllImport("user32.dll")] private static extern uint GetClipboardSequenceNumber();
    private const uint KEYUP = 0x0002;
    private const byte VK_CONTROL = 0x11, VK_SHIFT = 0x10, VK_V = 0x56, VK_O = 0x4F;

    private static void Press(byte key, params byte[] modifiers)
    {
        foreach (var m in modifiers) keybd_event(m, 0, 0, UIntPtr.Zero);
        keybd_event(key, 0, 0, UIntPtr.Zero);
        keybd_event(key, 0, KEYUP, UIntPtr.Zero);
        foreach (var m in Enumerable.Reverse(modifiers)) keybd_event(m, 0, KEYUP, UIntPtr.Zero);
    }

    /// <summary>Panodakini öndeki pencereye yapıştır (Ctrl+V)</summary>
    public static void PasteClipboard() => Press(VK_V, VK_CONTROL);

    private static void After(double seconds, Action action)
    {
        var t = new DispatcherTimer { Interval = TimeSpan.FromSeconds(seconds) };
        t.Tick += (_, _) => { t.Stop(); action(); };
        t.Start();
    }

    /// <summary>
    /// Dosyaları panoya koy ve yapıştır; 1,5 sn sonra panoyu eski hâline getir.
    /// Terminaldeki Claude Code'a dosyanın kendisi değil yolu yapıştırılır.
    /// </summary>
    public static void Paste(IReadOnlyList<string> files, bool asText)
    {
        // Eski panoyu biçim biçim kopyala (okunamayan biçim atlanır)
        DataObject? saved = null;
        try
        {
            if (Clipboard.GetDataObject() is { } old)
            {
                saved = new DataObject();
                foreach (var f in old.GetFormats(false))
                {
                    try { if (old.GetData(f, false) is { } d) saved.SetData(f, d); } catch { }
                }
            }
        }
        catch { saved = null; }
        try
        {
            if (asText) Clipboard.SetText(string.Join(" ", files.Select(f => f.Contains(' ') ? "\"" + f + "\"" : f)) + " ");
            else
            {
                var list = new StringCollection();
                list.AddRange(files.ToArray());
                Clipboard.SetFileDropList(list);
            }
        }
        catch { return; }
        PasteClipboard();
        After(1.5, () =>
        {
            try { if (saved != null) Clipboard.SetDataObject(saved, true); else Clipboard.Clear(); } catch { }
        });
    }

    /// <summary>Ekran alıntısı aracını aç (Win+Shift+S gibi); panoya resim gelirse true, 60 sn içinde gelmezse false</summary>
    public static void CaptureScreenshot(Action<bool> done)
    {
        var before = GetClipboardSequenceNumber();
        try { Process.Start(new ProcessStartInfo("ms-screenclip:") { UseShellExecute = true }); }
        catch { done(false); return; }
        var started = DateTime.Now;
        var t = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(400) };
        t.Tick += (_, _) =>
        {
            bool image = false;
            try { image = GetClipboardSequenceNumber() != before && Clipboard.ContainsImage(); } catch { }
            if (image) { t.Stop(); done(true); }
            else if ((DateTime.Now - started).TotalSeconds > 60) { t.Stop(); done(false); }
        };
        t.Start();
    }

    /// <summary>Yeni sohbet: Claude'da resmî claude://claude.ai/new bağlantısı, ChatGPT'de pencereyi öne getirip Ctrl+Shift+O</summary>
    public static void NewChat(string source)
    {
        if (source == "claude")
        {
            try { Process.Start(new ProcessStartInfo("claude://claude.ai/new") { UseShellExecute = true }); }
            catch { Open("https://claude.ai/new"); }
            return;
        }
        foreach (var p in Process.GetProcessesByName("ChatGPT"))
        {
            using (p)
            {
                if (p.MainWindowHandle == IntPtr.Zero) continue;
                Native.Activate(p.MainWindowHandle);
                After(0.5, () => Press(VK_O, VK_CONTROL, VK_SHIFT));
                return;
            }
        }
        Open("https://chatgpt.com/");
    }

    private static void Open(string url)
    {
        try { Process.Start(new ProcessStartInfo(url) { UseShellExecute = true }); } catch { }
    }

    /// <summary>Claude Code'u son çalıştığı klasörde terminalde başlat (yoksa kullanıcı klasöründe)</summary>
    public static void StartClaudeCode(string? dir)
    {
        var folder = dir != null && Directory.Exists(dir) ? dir : Environment.GetFolderPath(Environment.SpecialFolder.UserProfile);
        var wt = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Microsoft", "WindowsApps", "wt.exe");
        try
        {
            if (File.Exists(wt))
                Process.Start(new ProcessStartInfo(wt, $"-d \"{folder}\" cmd /k claude") { UseShellExecute = true });
            else
                Process.Start(new ProcessStartInfo("cmd.exe", "/k claude") { WorkingDirectory = folder, UseShellExecute = true });
        }
        catch (Exception e) { AppWatcher.Log("Claude Code başlatılamadı: " + e.Message); }
    }
}
