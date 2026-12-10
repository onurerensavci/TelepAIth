using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Linq;
using System.Windows;
using System.Windows.Threading;
using TelepAIth.Core;
using static TelepAIth.Core.Text;

namespace TelepAIth;

/// <summary>AI başına durum modeli tutar, ekrandaki tek robotun hangisini göstereceğine karar verir.</summary>
internal sealed class RobotManager
{
    private readonly Dictionary<string, RobotModel> _models = new();
    private readonly List<string> _order = new();
    private RobotAvatar? _avatar;
    private RobotWindow? _window;
    private string? _pinnedSource;
    private IntPtr _dockWindow;            // robotun peşinden gittiği AI penceresi
    private IntPtr _lastForeground;
    private readonly DispatcherTimer _timer = new(DispatcherPriority.Render) { Interval = TimeSpan.FromMilliseconds(33) };
    private readonly Stopwatch _clock = Stopwatch.StartNew();
    private double _lastTick, _lastForegroundCheck, _lastDockCheck, _lastMiniCheck, _lastSlowCheck, _lastUpdateAnnounce = -1e9;
    // Otomatik güncelleme: en son ne zaman bakıldı ve hangi sürüm denendi (kurulum olmazsa aynı sürümü tekrar tekrar denemesin)
    private double _lastAutoUpdateCheck;
    private string? _autoUpdateTried;
    private bool _wasFocused = FocusMode.IsActive;
    private readonly AppWatcher _watcher = new();
    private readonly Dictionary<int, (int? Pid, DateTime At)> _ancestorCache = new();
    /// <summary>Takıldı, çakışma, CI, commit hatırlatması ve kullanım sınırları</summary>
    public readonly Insights Insights = new();
    /// <summary>Şu an gösterilen AI (oda onun renginde)</summary>
    public string CurrentSource => _avatar?.Current.Source ?? "claude";
    // Sakin çizim
    private bool _calm;
    private double _calmSince, _calmFrom, _pointerMovedAt;
    private (int X, int Y) _lastCursor;

    public Dictionary<string, string> WatcherStatus { get; private set; } = new();
    public string WatcherDiagnostics => _watcher.Diagnostics;

    public event Action? Changed;
    public Func<System.Windows.Controls.ContextMenu>? BuildRobotMenu;

    private bool _visible = Prefs.RobotsVisible;

    public bool Visible
    {
        get => _visible;
        set
        {
            _visible = value;
            Prefs.RobotsVisible = value;
            if (_window == null) return;
            if (value) _window.Show(); else _window.Hide();
            Changed?.Invoke();
        }
    }

    public IEnumerable<RobotModel> AllModels => _order.Select(s => _models[s]);
    public RobotModel? Current => _avatar?.Current;
    public bool IsLocked => Prefs.RobotLocked;

    private double Now => _clock.Elapsed.TotalSeconds;

    // MARK: Başlat

    public void Start()
    {
        Outfits.MigrateWorn();
        var known = KnownSources;
        if (known.Count == 0) known.Add("claude");
        foreach (var s in known) Model(s);

        var avatar = new RobotAvatar(Model(known[0]));
        avatar.UserMoved += () => _dockWindow = IntPtr.Zero;
        avatar.Focus = FocusMode.IsActive;
        _avatar = avatar;

        var window = new RobotWindow(avatar);
        window.Clicked += RobotClicked;
        window.DoubleClicked += OpenCurrentApp;
        // Minik kafaya tıklayınca o AI büyük kafaya geçer ve uygulaması öne gelir
        window.MiniClicked += source =>
        {
            if (!_models.TryGetValue(source, out var m)) return;
            _pinnedSource = source;
            Show(m);
            m.Wake();
            OpenCurrentApp();
        };
        // Art arda hızlı tıklanınca başı döner
        window.RapidClicked += () => _avatar?.Current.React(Mood.Dizzy, 2.5, WithEmoji("😵‍💫", L("Başım döndü!", "I'm dizzy!")));
        window.BubbleClicked += BubbleClicked;
        window.ChatRowClicked += OpenChat;
        window.ChatRowDismissed += row =>
        {
            // Biten sohbet listeden çıkar (yeniden çalışırsa geri gelir); liste açık kalır
            if (_models.TryGetValue(row.Source, out var owner)) owner.Dismiss(row.SessionId, DateTime.Now);
            if (_avatar != null) _avatar.ChatList = DisplayPicker.AllChatRows(AllModels, DateTime.Now);
        };
        window.FilesDropped += DropFiles;
        window.ApprovalClicked += Choose;
        window.BuildMenu = () => BuildRobotMenu!();
        _window = window;

        RobotModel.PlaySound = name => Application.Current.Dispatcher.BeginInvoke(() => Sounds.Play(name));
        Notifier.OnClick = Activate;

        _watcher.EventFound += e => Application.Current.Dispatcher.BeginInvoke(() => Handle(e));
        // Listeden seçilen sohbet açılamadıysa söyle (sessizce yanlış sohbette kalmasın)
        _watcher.OpenChatFailed += _ => _avatar?.Current.Say(WithEmoji("🔎", L("Bu sohbeti uygulamanın yan menüsünde bulamadım, uygulamayı öne getirdim. Yan menü açık mı?",
            "I couldn't find this chat in the app's sidebar, so I brought the app forward. Is the sidebar open?")), 7);
        // Claude/ChatGPT (yeniden) açıldı: robot uyansın ve söylesin
        _watcher.AppOpened += (source, name) => Application.Current.Dispatcher.BeginInvoke(() =>
        {
            Model(source).Wake(WithEmoji("👋", L($"{name} açıldı, buradayım!", $"{name} is open, I'm here!")), always: true);
            ChooseDisplay();
            Changed?.Invoke();
        });
        _watcher.StatusChanged += st => Application.Current.Dispatcher.BeginInvoke(() =>
        {
            WatcherStatus = st;
            Changed?.Invoke();
        });
        if (Prefs.WatchApps) _watcher.Start();

        Microsoft.Win32.SystemEvents.DisplaySettingsChanged += (_, _) => Application.Current.Dispatcher.BeginInvoke(() =>
        {
            // Ekranlar değişti (yeniden dizildi, ana ekran değişti, söküldü/takıldı): sabit ekran kimliğiyle yeniden bulunur
            Native.MonitorsChanged();
            if (_dockWindow != IntPtr.Zero) RefreshDock(); else _avatar?.GoHome();
            // Windows ekran bilgisini bazen biraz geç günceller: bir kez daha yerleş
            var again = new System.Windows.Threading.DispatcherTimer { Interval = TimeSpan.FromSeconds(1) };
            again.Tick += (_, _) =>
            {
                again.Stop();
                if (!RobotAvatar.IsPinned) return;
                Native.MonitorsChanged();
                if (_dockWindow != IntPtr.Zero) RefreshDock(); else _avatar?.GoHome();
            };
            again.Start();
        });

        _timer.Tick += (_, _) => Tick();
        _timer.Start();

        if (_visible) window.Show();
        ForegroundChanged(Native.GetForegroundWindow());
    }

    public void Stop()
    {
        _watcher.Stop();
        _timer.Stop();
    }

    private static List<string> KnownSources
    {
        get => (Prefs.GetString("knownSources") ?? "").Split(',', StringSplitOptions.RemoveEmptyEntries).ToList();
        set => Prefs.Set("knownSources", string.Join(",", value));
    }

    public RobotModel Model(string source)
    {
        if (_models.TryGetValue(source, out var existing)) return existing;
        var m = new RobotModel(source);
        m.StateChanged += () =>
        {
            ChooseDisplay();
            Changed?.Invoke();
        };
        _models[source] = m;
        _order.Add(source);
        var known = KnownSources;
        if (!known.Contains(source))
        {
            known.Add(source);
            KnownSources = known;
        }
        return m;
    }

    public void SetWatchApps(bool on)
    {
        Prefs.WatchApps = on;
        if (on) _watcher.Start(); else _watcher.Stop();
        if (!on) WatcherStatus = new();
        Changed?.Invoke();
    }

    // MARK: Olaylar

    private readonly Queue<string> _recent = new();

    public void Handle(AgentEvent e)
    {
        // Claude Code'un son klasörü: menüden yeni Claude Code oturumu orada açılır
        if (e.Source == "claude" && !string.IsNullOrEmpty(e.Cwd) && e.Cwd != Prefs.LastProjectDir) Prefs.LastProjectDir = e.Cwd;
        _recent.Enqueue($"{DateTime.Now:HH:mm:ss.fff} {e.Source}/{e.SessionId} {e.Kind} {e.State}");
        while (_recent.Count > 30) _recent.Dequeue();
        // Claude devam etti (izin verildi, reddedildi, yeni istek…): o oturumun bekleyen sorusunu bırak
        if (e.Kind != EventKind.Waiting && e.Kind != EventKind.Insight)
            foreach (var p in _approvals.Where(p => p.Event.Source == e.Source && p.Event.SessionId == e.SessionId).ToList())
                p.Release();
        // Terminaldeki Claude Code / Codex: hook'u çalıştıran sürecin penceresi olan atası (terminal, VS Code…)
        if (e.AppPid == null && e.HookParentPid is { } ppid) e.AppPid = WindowedAncestor(ppid);
        var m = Model(e.Source);
        if (m.Apply(e) is { } notice) Deliver(notice, e.QuietIfForegroundPid);
        ChooseDisplay();
        Changed?.Invoke();
    }

    /// <summary>Ham istek: hook olayından ya da durum satırından çıkan uyarılar; işler (CI, commit) arka planda.</summary>
    public void HandleRaw(string path, IReadOnlyDictionary<string, string> query, string body)
    {
        var (events, jobs) = Insights.Handle(path, query, body, DateTime.Now);
        if (!Prefs.Insights) return;
        foreach (var e in events) Handle(e);
        foreach (var job in jobs)
            InsightJobs.Run(job, Insights, e => Application.Current?.Dispatcher.BeginInvoke(() => Handle(e)));
    }

    private int? WindowedAncestor(int pid)
    {
        if (_ancestorCache.TryGetValue(pid, out var c) && (DateTime.Now - c.At).TotalMinutes < 10) return c.Pid;
        var found = Native.WindowedAncestor(pid);
        if (_ancestorCache.Count > 200) _ancestorCache.Clear();
        _ancestorCache[pid] = (found, DateTime.Now);
        return found;
    }

    // MARK: Robottan onay

    private readonly List<PendingApproval> _approvals = new();

    /// <summary>Claude Code izin istiyor: robot bekliyor durumuna geçer, balonda düğmeler çıkar.</summary>
    public void OnPermission(PendingApproval p)
    {
        Model(p.Event.Source).ClearSay();   // önceki "izin verdim" yeni soruyu örtmesin
        Handle(p.Event);   // bekliyor durumu, bildirim; terminal penceresi (AppPid) de burada bulunur
        // Ayar kapalıysa ya da zaten terminale bakıyorsan soru terminalde çıksın
        if (!Prefs.ApproveFromRobot || TerminalInFront(p))
        {
            p.Release();
            return;
        }
        _approvals.Add(p);
        UpdateApproval();
    }

    private static bool TerminalInFront(PendingApproval p) =>
        p.Event.AppPid is { } pid && Native.WindowPid(Native.GetForegroundWindow()) == pid;

    /// <summary>Ekrandaki robotun cevaplayabileceği soru (gösterilen AI'ın en yeni sorusu)</summary>
    private PendingApproval? CurrentApproval()
    {
        if (_avatar == null) return null;
        var mine = _approvals.Where(p => !p.Finished && p.Event.Source == _avatar.Current.Source).ToList();
        return mine.FirstOrDefault(p => p.Event.SessionId == _avatar.Current.BestSessionId) ?? mine.LastOrDefault();
    }

    private void UpdateApproval()
    {
        _approvals.RemoveAll(p => p.Finished);
        if (_avatar == null) return;
        var current = CurrentApproval();
        _avatar.Approval = current == null ? null : new ApprovalPrompt(current.Id, current.Suggestions != null, current.CanAllow, current.Card);
    }

    /// <summary>Balondaki düğme: kararı Claude Code'a gönder</summary>
    public void Choose(ApprovalChoice choice)
    {
        var p = CurrentApproval();
        if (p == null) return;
        if (choice != ApprovalChoice.Deny && !p.CanAllow) return;   // balonda tamamı görünmeyen şeye izin verilmez
        p.Answer(Approval.Decision(choice, p.Suggestions));
        var m = Model(p.Event.Source);
        m.Say(choice == ApprovalChoice.Deny
            ? WithEmoji("🚫", L("Reddettim.", "Declined."))
            : WithEmoji("✅", choice == ApprovalChoice.Always ? L("İzin verdim, bundan sonra sormayacak.", "Allowed; it won't ask again.") : L("İzin verdim.", "Allowed.")), 2.5);
        UpdateApproval();
        Changed?.Invoke();
    }

    /// <summary>Bekleyen sorular: terminale geçtiysen, Claude vazgeçtiyse ya da çok beklediyse bırak</summary>
    private void CheckApprovals()
    {
        foreach (var p in _approvals.ToList())
        {
            if (p.Finished) continue;
            if (TerminalInFront(p) || (DateTime.Now - p.Created).TotalSeconds > 580 || !Prefs.ApproveFromRobot) p.Release();
        }
        UpdateApproval();
    }

    public bool HasApproval => _avatar?.Approval != null;

    /// <summary>Bildirimi gönderir: odak modunda sadece önemliler, kullanıcı o pencereye bakıyorsa hiç (ayara göre).</summary>
    private void Deliver(RobotModel.Notice notice, int? quietPid)
    {
        if (FocusMode.IsActive && !notice.Important) return;
        if (!Prefs.NotifyWhenFrontmost && quietPid is { } pid && Native.WindowPid(Native.GetForegroundWindow()) == pid) return;
        // Robotun kısa sesi: bitti, bekliyor ve hata zaten çaldı; hatırlatma, kullanım sınırı ve uyarılar burada
        switch (notice.Kind)
        {
            case "reminder": RobotModel.Play("Ping", notice.Kind); break;
            case "usage": RobotModel.Play("Purr", notice.Kind); break;
            case "alert": RobotModel.Play("Pop", notice.Kind); break;
        }
        if (!FocusMode.IsActive) Speech.Say(notice.Title, notice.Kind);
        // Sistem bildirimi: biten sohbetler hiç (robot zaten söylüyor); diğerleri sadece ayarda açıksa.
        // Tıklayınca o sohbet açılır (listeden seçmek gibi)
        if (notice.Kind == "done") return;
        Action? open = notice is { Source: { } src, SessionId: { } sid } ? () => OpenChat(src, sid, notice.Target) : null;
        Notifier.Notify(notice.Title, notice.Body, notice.Target, open, notice.Kind);
    }

    /// <summary>Bir uygulamayı öne getirir (süreç kimliğiyle ya da süreç adıyla).</summary>
    public static void Activate(AppTarget target)
    {
        try
        {
            if (target.Pid is { } pid)
            {
                using var p = Process.GetProcessById(pid);
                if (p.MainWindowHandle != IntPtr.Zero)
                {
                    Native.Activate(p.MainWindowHandle);
                    return;
                }
            }
        }
        catch { }
        if (string.IsNullOrEmpty(target.ProcessName)) return;
        foreach (var p in Process.GetProcessesByName(target.ProcessName.Replace(".exe", "")))
        {
            using (p)
            {
                if (p.MainWindowHandle == IntPtr.Zero) continue;
                Native.Activate(p.MainWindowHandle);
                return;
            }
        }
    }

    /// <summary>Balona tıklayınca: seni bekleyen bir sohbet varsa tam o sohbeti aç (önce büyük kafadaki AI'ınki),
    /// yoksa büyük kafanın gösterdiği sohbeti; o da yoksa oturumun penceresine git (Mac'te bubbleClicked)</summary>
    private void BubbleClicked()
    {
        if (_avatar == null) return;
        var now = DateTime.Now;
        var rows = _avatar.Current.ChatRows(now);
        var row = rows.FirstOrDefault(r => r.Tone == "waiting")
                  ?? DisplayPicker.AllChatRows(AllModels, now).FirstOrDefault(r => r.Tone == "waiting")
                  ?? rows.FirstOrDefault(r => r.SessionId == _avatar.Current.BestSessionId);
        if (row != null) { OpenChat(row); return; }
        if (_avatar.Current.Target is { IsEmpty: false } t) Activate(t);
        else OpenCurrentApp();
    }

    /// <summary>Robota çift tıklayınca: gösterdiği AI'ın uygulamasını öne getir (açık değilse aç).</summary>
    private void OpenCurrentApp()
    {
        if (_avatar == null) return;
        var source = _avatar.Current.Source;
        foreach (var p in Process.GetProcesses())
        {
            using (p)
            {
                try
                {
                    if (p.Id == Environment.ProcessId || p.MainWindowHandle == IntPtr.Zero) continue;
                    if (AppMatcher.Source(p.ProcessName) != source) continue;
                    Native.Activate(p.MainWindowHandle);
                    return;
                }
                catch { }
            }
        }
        // Açık değil: kurulu uygulamayı başlatmayı dene
        var local = Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData);
        var candidates = source switch
        {
            "claude" => new[] { System.IO.Path.Combine(local, "AnthropicClaude", "claude.exe"), "claude:" },
            "gpt" => new[] { "chatgpt:" },
            _ => Array.Empty<string>(),
        };
        foreach (var c in candidates)
        {
            if (c.EndsWith(".exe") && !System.IO.File.Exists(c)) continue;
            Shell.Open(c);
            return;
        }
    }

    /// <summary>Robota tıklayınca: güncelleme varsa kur, bir sorun varsa söyle, yoksa son olayları göster.</summary>
    private void RobotClicked()
    {
        if (_avatar == null) return;
        // Ekranın altında saklanıyorsa önce geri çıksın
        if (_avatar.Peeking) { _avatar.Unpeek(); return; }
        switch (_avatar.Health)
        {
            case Health.Update:
                ShowUpdate();
                break;
            case Health.Broken:
                _avatar.Current.Say(WithEmoji("🔴", _avatar.HealthText), 8);
                break;
            default:
                _avatar.Current.Wake();
                // Tıklayınca balonda sohbetler: açıksa kapat, değilse aç (sohbet yoksa "şu an sohbet yok" yazar).
                // 6 satır görünür, fazlası balonun içinde fare tekerleğiyle kaydırılır
                if (_avatar.ChatList != null)
                {
                    _avatar.ChatList = null;
                    break;
                }
                _avatar.ChatScroll = 0;
                _avatar.ChatList = DisplayPicker.AllChatRows(AllModels, DateTime.Now);
                _avatar.ChatListUntil = DateTime.Now.AddSeconds(15);
                break;
        }
    }

    /// <summary>Listeden bir sohbet seçildi: o AI'a geç ve sohbeti aç</summary>
    // MARK: Sohbete gönder, yeni sohbet, odak turu, haftalık özet (Mochi'den esinlendi; Mac'te aynısı)

    /// <summary>Odak turu (pomodoro)</summary>
    public FocusTimer FocusTimer { get; } = new();

    /// <summary>Uygulamadaki sohbet mi (Claude/ChatGPT penceresi), yoksa terminaldeki Claude Code oturumu mu?</summary>
    private static bool IsAppChat(string sessionId) => sessionId.StartsWith("app-") || sessionId.StartsWith("bg-");

    /// <summary>Dosya ya da ekran görüntüsü hangi sohbete gitsin: üstüne bırakılan satır, yoksa büyük kafadaki AI'ın en önemli sohbeti</summary>
    private RobotModel.ChatRow? SendTarget(RobotModel.ChatRow? row)
    {
        if (row != null) return row;
        if (_avatar == null) return null;
        var m = _avatar.Current;
        var rows = m.ChatRows(DateTime.Now);
        return rows.FirstOrDefault(r => r.SessionId == m.BestSessionId) ?? rows.FirstOrDefault();
    }

    private void OpenTarget(RobotModel.ChatRow? target)
    {
        if (target != null) OpenChat(target); else OpenCurrentApp();
    }

    private static void After(double seconds, Action action)
    {
        var t = new DispatcherTimer { Interval = TimeSpan.FromSeconds(seconds) };
        t.Tick += (_, _) => { t.Stop(); action(); };
        t.Start();
    }

    /// <summary>Robota bırakılan dosyayı sohbete ekle: sohbeti aç, dosyayı yapıştır (terminaldeki Claude Code'a yolunu)</summary>
    public void DropFiles(string[] files, RobotModel.ChatRow? row)
    {
        if (!Prefs.DropToChat || files.Length == 0) return;
        var target = SendTarget(row);
        var terminal = target != null && !IsAppChat(target.SessionId);
        var name = files.Length == 1 ? System.IO.Path.GetFileName(files[0]) : L($"{files.Length} dosya", $"{files.Length} files");
        _avatar?.Current.React(Mood.Pleased, 2, WithEmoji("📎", L($"{Clip(name, 30)} sohbete gidiyor…", $"Taking {Clip(name, 30)} to the chat…")));
        OpenTarget(target);
        After(1.0, () => ChatSender.Paste(files, terminal));
    }

    /// <summary>Ekran alıntısı al ve büyük kafadaki AI'ın sohbetine yapıştır</summary>
    public void SendScreenshot()
    {
        var target = SendTarget(null);
        _avatar?.Current.Say(WithEmoji("📸", L("Göndermek istediğin yeri seç (Esc: vazgeç).", "Select the area to send (Esc to cancel).")), 4);
        ChatSender.CaptureScreenshot(ok =>
        {
            if (!ok) return;
            OpenTarget(target);
            After(1.0, ChatSender.PasteClipboard);
        });
    }

    /// <summary>Yeni sohbet: "claude", "gpt" ya da "code" (Claude Code, son klasörde terminalde)</summary>
    public void NewChat(string kind)
    {
        if (kind == "code")
        {
            ChatSender.StartClaudeCode(Prefs.LastProjectDir);
            _avatar?.Current.Say(WithEmoji("💻", L("Claude Code'u terminalde açıyorum.", "Opening Claude Code in a terminal.")), 4);
        }
        else ChatSender.NewChat(kind);
    }

    public void ToggleFocusTimer()
    {
        if (FocusTimer.Current == FocusTimer.Phase.Off)
        {
            FocusTimer.Start(DateTime.Now);
            _avatar?.Current.Say(WithEmoji("🍅", L("25 dakikalık odak turu başladı. Bitince haber veririm.", "A 25-minute focus round started. I'll tell you when it's done.")), 5);
        }
        else
        {
            FocusTimer.Stop();
            _avatar?.Current.Say(WithEmoji("🍅", L("Odak turunu durdurdum.", "Focus round stopped.")), 4);
        }
    }

    private void CheckFocusTimer()
    {
        switch (FocusTimer.Tick(DateTime.Now))
        {
            case FocusTimer.Change.WorkDone:
                RobotModel.Play("Ping", "reminder");
                _avatar?.Current.React(Mood.Proud, 3, WithEmoji("☕", L("25 dakika bitti, harika! 5 dakika mola ver.", "25 minutes done, great job! Take a 5-minute break.")));
                break;
            case FocusTimer.Change.BreakDone:
                RobotModel.Play("Ping", "reminder");
                _avatar?.Current.Say(WithEmoji("🍅", L("Mola bitti. Yeni tur için sağ tık → Odak turu.", "Break's over. Right-click → Focus round for another.")), 8);
                break;
        }
    }

    /// <summary>Pazartesi sabahı geçen haftanın özeti (Ayarlar → Genel → Yeni özellikler)</summary>
    private void CheckWeeklyRecap()
    {
        var now = DateTime.Now;
        if (!Prefs.WeeklyRecap || FocusMode.IsActive || !WeeklyRecap.Due(now, Prefs.WeeklyRecapShown)) return;
        Prefs.WeeklyRecapShown = DailyStats.DayKey(now);
        if (WeeklyRecap.Text(DailyStats.Shared.Effort(now.AddDays(-1), 7)) is { } text)
            _avatar?.Current.Say(WithEmoji("🗓️", text), 16);
    }

    private void OpenChat(RobotModel.ChatRow row)
    {
        if (_avatar != null) _avatar.ChatList = null;
        if (_models.TryGetValue(row.Source, out var seen)) seen.MarkSeen(row.SessionId, DateTime.Now);   // bakıldı: nokta söner
        if (_models.TryGetValue(row.Source, out var m))
        {
            _pinnedSource = row.Source;
            Show(m);
        }
        // Masaüstü uygulamasındaki sohbet (açık, önceden açılmış ya da arkadaki): uygulamayı öne getir, yan menüde o sohbete bas
        if (_watcher.OpenChat(row.SessionId)) return;
        // Claude Code: çalıştığı terminal; uygulama sohbeti: uygulamanın penceresi
        if (row.Target is { IsEmpty: false } target)
        {
            Activate(target);
            return;
        }
        OpenCurrentApp();
    }

    /// <summary>Bildirimine tıklanan sohbeti aç (listeden seçmekle aynı yol).</summary>
    private void OpenChat(string source, string sessionId, AppTarget? fallback)
    {
        if (_avatar != null) _avatar.ChatList = null;
        if (_models.TryGetValue(source, out var m))
        {
            m.MarkSeen(sessionId, DateTime.Now);
            _pinnedSource = source;
            Show(m);
        }
        if (_watcher.OpenChat(sessionId)) return;
        if (fallback is { IsEmpty: false } target)
        {
            Activate(target);
            return;
        }
        OpenCurrentApp();
    }

    public void ShowHistory(string source)
    {
        if (!_models.TryGetValue(source, out var m) || _avatar == null) return;
        Show(m);
        m.ShowHistory();
    }

    // MARK: Sağlık ışığı

    public void SetHealth(Health health, string text)
    {
        if (_avatar == null) return;
        var wasUpdate = _avatar.Health == Health.Update;
        if (_avatar.Health == health && _avatar.HealthText == text) return;
        _avatar.SetHealth(health, text);
        if (health == Health.Update && !wasUpdate) AnnounceUpdate(text);
    }

    /// <summary>Güncelle (robota ya da menüye tıklayınca): sormadan indirir ve yeniden başlatır; ilerlemeyi robot söyler</summary>
    public void ShowUpdate()
    {
        if (Updater.Shared.Available == null) return;
        _avatar?.Unpeek();
        Updater.Shared.InstallNow();
    }

    /// <summary>Güncellemeden sonraki ilk açılış: robot yeni bir özelliği söyler ("🎁 0.23.0 geldi! Şuna bakabilirsin: …")</summary>
    private bool _whatsNewChecked;
    private void CheckWhatsNew()
    {
        if (_whatsNewChecked || _avatar == null || FocusMode.IsActive) return;
        _whatsNewChecked = true;
        var current = AppInfo.Version;
        var last = Prefs.LastRunVersion;
        Prefs.LastRunVersion = current;
        if (last == null || last == current || !VersionCompare.IsNewer(current, last)) return;
        // İşaretli sürümlerde ("screen": true) yenilikleri pencerede anlat; diğerlerinde robot balonda söyler
        var screens = WhatsNew.ScreenEntries(last, current);
        if (screens.Count > 0)
        {
            _avatar.Current.Celebrate("🎁 " + L($"{current} geldi! Yenilikleri açtığım pencerede anlattım.", $"{current} is here! I've listed what's new in a window."), 8);
            WhatsNewWindow.Show(screens);
            return;
        }
        if (WhatsNew.AfterUpdate(current) is not { } text) return;
        _avatar.Current.Celebrate(text, 15);
    }

    private void AnnounceUpdate(string version)
    {
        _lastUpdateAnnounce = Now;
        var text = Prefs.AutoUpdate
            ? L($"Güncelleme var: {version}! Sohbetler sakinleşince kendimi güncelleyeceğim.", $"Update available: {version}! I'll update myself once the chats are quiet.")
            : L($"Güncelleme var: {version}! Bana tıkla, kurayım.", $"Update available: {version}! Click me to install.");
        // Balonda kısaca ne geldiği de yazar
        var items = WhatsNew.Summary(version, Updater.Shared.Available?.Notes, 2);
        _avatar?.Current.Say(WithEmoji("⬆️", text) + WhatsNew.Bullets(items), items.Count == 0 ? 10 : 14);
        Speech.Say(text, "summary");
    }

    // MARK: Ayarlar

    public void SetRobotScale(double value)
    {
        Prefs.RobotScale = value;
        if (_avatar is { IsDragging: false } a)
        {
            if (_dockWindow != IntPtr.Zero) RefreshDock(); else a.GoHome();
        }
        Changed?.Invoke();
    }

    public void SetAlwaysOnTop(bool on)
    {
        _window?.SetAlwaysOnTop(on);
        Changed?.Invoke();
    }

    public void SetLocked(bool on)
    {
        Prefs.RobotLocked = on;
        if (on) _dockWindow = IntPtr.Zero;
        else
        {
            _lastForeground = IntPtr.Zero;
            ForegroundChanged(Native.GetForegroundWindow());
        }
        Changed?.Invoke();
    }

    /// <summary>Ekran sabitleme (menüden ve Ayarlar'dan): 0 otomatik, 1, 2…: o ekran</summary>
    public void SetPinnedScreen(int n)
    {
        if (RobotAvatar.DisplayKey(n) is not { } key) return;
        Prefs.PinnedScreen = 0;
        Prefs.PinnedDisplay = key;
        _avatar?.GoHome();
        FollowSettingChanged();
        Current?.Say(n == 0
            ? WithEmoji("🖥️", L("Otomatik: sohbet hangi ekrandaysa oraya giderim.", "Automatic: I'll go to whichever display the chat is on."))
            : WithEmoji("🖥️", L($"Sabitlendim: Ekran {n}. Ekranlar yer değiştirse de sohbetler başka ekranda olsa da buradan ayrılmam.", $"Pinned to Display {n}; I'll stay here even if displays are rearranged or chats are on another display.")), 4);
        Changed?.Invoke();
    }

    public void FollowSettingChanged()
    {
        if (Prefs.FollowAppWindow)
        {
            _lastForeground = IntPtr.Zero;
            ForegroundChanged(Native.GetForegroundWindow());
        }
        else
        {
            _dockWindow = IntPtr.Zero;
            _avatar?.GoHome();
        }
    }

    /// <summary>Robotu şu anki masaüstüne ve ekrana getir.</summary>
    public void BringHere()
    {
        if (!Visible) Visible = true;
        _window?.MoveToDesktopOf(Native.GetForegroundWindow());
        _avatar?.GoHome();
    }

    public void ReloadAppearance()
    {
        Themes.Shared.Reload();
        Skins.Reload();
        foreach (var m in _models.Values) m.ReloadTheme();
    }

    // MARK: Odak modu ve günlük özet

    public void FocusChanged()
    {
        var on = FocusMode.IsActive;
        if (_avatar != null) _avatar.Focus = on;
        if (on != _wasFocused)
        {
            _wasFocused = on;
            Changed?.Invoke();
        }
    }

    private void UpdateMeeting()
    {
        var fg = Native.GetForegroundWindow();
        var name = AppMatcher.ProcessName(Native.WindowPid(fg));
        var frontIsAI = AppMatcher.Source(name) != null;
        var meeting = FocusMode.IsMeetingProcess(name) ||
                      (!frontIsAI && Native.MicrophoneInUse(app => app.Contains("TelepAIth", StringComparison.OrdinalIgnoreCase)));
        FocusMode.MeetingActive = meeting;
        FocusChanged();
    }

    public string? TodaySummaryText() =>
        DailyStats.Shared.Summary(s => _models.TryGetValue(s, out var m) ? m.Theme.DisplayName : Themes.Shared.Theme(s).DisplayName, DateTime.Now);

    public void ShowSummary()
    {
        if (_avatar == null) return;
        if (!Visible) Visible = true;
        if (TodaySummaryText() is { } text)
            _avatar.Current.Say(WithEmoji("📊", L("Bugün:\n", "Today:\n") + text), 14);
        else
            _avatar.Current.Say(WithEmoji("📊", L("Bugün henüz bitmiş bir iş yok.", "No finished tasks yet today.")), 5);
    }

    private void CheckDailySummary()
    {
        if (!Prefs.DailySummary || DailyStats.Shared.ShownToday || FocusMode.IsActive || DateTime.Now.Hour < Prefs.DailySummaryHour) return;
        if (TodaySummaryText() is not { } text) return;
        DailyStats.Shared.ShownToday = true;
        _avatar?.Current.Say(WithEmoji("📊", L("Günün özeti:\n", "Your day:\n") + text), 14);
        Notifier.Notify(WithEmoji("📊", L("TelepAIth · günün özeti", "TelepAIth · your day")), text, kind: "summary");
    }

    // MARK: Hangi AI gösterilsin?

    private void ForegroundChanged(IntPtr hwnd)
    {
        if (hwnd == IntPtr.Zero || hwnd == _lastForeground) return;
        if (_window != null && hwnd == _window.Handle) return;
        _lastForeground = hwnd;
        var pid = Native.WindowPid(hwnd);
        if (pid == Environment.ProcessId) return;   // kendi pencerelerimiz (ayarlar, menü)
        var name = AppMatcher.ProcessName(pid);
        _pinnedSource = AppMatcher.Source(name);
        // AI uygulamasına geçince robot uyuyorsa uyansın
        if (_pinnedSource != null) Model(_pinnedSource).Wake(WithEmoji("👋", L("Uyandım!", "I'm up!")));
        ChooseDisplay();
        if (Prefs.WatchApps) _watcher.Kick(pid);

        // Sadece AI uygulamasına geçince robot o pencerenin sağ-alt köşesine uçsun; başka yerde olduğu yerde kalsın.
        if (_pinnedSource != null && Prefs.FollowAppWindow && !Prefs.RobotLocked)
        {
            _dockWindow = hwnd;
            RefreshDock();
        }
        else
        {
            _dockWindow = IntPtr.Zero;
        }
        // AI başka bir sanal masaüstündeyse robot da oraya geçsin
        if (_pinnedSource != null && Visible && !Prefs.RobotLocked && _window is { IsOnCurrentDesktop: false })
            _window.MoveToDesktopOf(hwnd);
    }

    private void RefreshDock()
    {
        if (_dockWindow == IntPtr.Zero || _avatar == null) return;
        if (Native.IsWindowVisible(_dockWindow) && !Native.IsIconic(_dockWindow) &&
            Native.WindowFrame(_dockWindow) is { } frame && frame.Width >= 320 && frame.Height >= 240)
            _avatar.Dock(frame);
        else
            _avatar.GoHome();   // pencere küçültülmüş ya da kapalı
    }

    /// <summary>Öndeki uygulama bir AI'sa onu göster. Değilse en acil olanı (seni bekleyen > çalışan), eşitlikte en son hareket edeni.</summary>
    private void ChooseDisplay()
    {
        if (_avatar == null) return;
        // Öndeki AI uygulaması (tıkladığın) her zaman büyük kafada; öteki çalışıyorsa yanında minik kafa olur
        if (_pinnedSource != null && _models.TryGetValue(_pinnedSource, out var pinned))
        {
            Show(pinned);
            return;
        }
        if (DisplayPicker.Pick(AllModels, _avatar.Current, DateTime.Now) is { } next) Show(next);
    }

    /// <summary>Büyük kafayı değiştir ve minik kafaları hemen yenile (aynı AI hem büyük hem minik görünmesin)</summary>
    private void Show(RobotModel model)
    {
        if (_avatar == null || ReferenceEquals(model, _avatar.Current)) return;
        _avatar.Show(model);
        _avatar.Minis = DisplayPicker.Minis(AllModels, model, DateTime.Now);
        _avatar.Extras = DisplayPicker.Extras(model, DateTime.Now);
    }

    /// <summary>Robotun o anki durumu (JSON) — teşhis ve otomatik testler için</summary>
    public string StateJson()
    {
        var o = new System.Text.Json.Nodes.JsonObject
        {
            ["visible"] = Visible,
            ["windowVisible"] = _window?.IsVisible ?? false,
            ["source"] = _avatar?.Current.Source,
            ["state"] = _avatar?.Current.State.ToString(),
            ["bubble"] = _avatar?.Current.BubbleText,
            ["subtitle"] = _avatar?.Current.BubbleSubtitle,
            ["minis"] = _avatar?.Minis.Count ?? 0,
            ["extras"] = _avatar?.Extras.Count ?? 0,
            ["chatList"] = _avatar?.ChatList is { } cl
                ? new System.Text.Json.Nodes.JsonArray(cl.Select(r => (System.Text.Json.Nodes.JsonNode?)$"{r.Source}/{r.Title}: {r.Status}").ToArray())
                : null,
            ["health"] = _avatar?.Health.ToString(),
            ["alignLeft"] = _avatar?.AlignLeft,
            ["bubbleBelow"] = _avatar?.BubbleBelow,
            ["focus"] = FocusMode.IsActive,
            ["approval"] = _avatar?.Approval is { } ap ? new System.Text.Json.Nodes.JsonObject
            {
                ["always"] = ap.HasAlways,
                ["canAllow"] = ap.CanAllow,
                ["buttons"] = _window?.ApprovalButtonsJson(),
            } : null,
            ["gazeAllowed"] = _avatar?.GazeAllowed ?? false,
            ["paused"] = _avatar?.Paused ?? false,
            ["peeking"] = _avatar?.Peeking ?? false,
            ["room"] = RoomWindow.IsOpen ? RoomWindow.CurrentTab : null,
            ["outfit"] = _avatar is { Outfit.Count: > 0 } ao ? string.Join(",", ao.Outfit.Select(i => i.Id)) : null,
            ["level"] = Levels.Level(Progress.Shared.Snapshot()),
            ["usage"] = _avatar is { Usage.Count: > 0 } ua
                ? new System.Text.Json.Nodes.JsonArray(ua.Usage.Select(w => (System.Text.Json.Nodes.JsonNode?)$"{w.Kind}={w.Percent}").ToArray())
                : null,
            ["glyph"] = _avatar?.Current.EyeGlyph(DateTime.Now) is { } g && g != '\0' ? g.ToString() : "",
            ["mood"] = _avatar?.Current.Mood?.ToString(),
            ["celebrating"] = _avatar?.Current.CelebrateStart is { } cs && (DateTime.Now - cs).TotalSeconds is >= 0 and <= 2.4,
            ["recent"] = new System.Text.Json.Nodes.JsonArray(_recent.Select(r => (System.Text.Json.Nodes.JsonNode?)r).ToArray()),
            ["sessions"] = new System.Text.Json.Nodes.JsonArray(AllModels.SelectMany(m => m.SessionStates.Select(x => (System.Text.Json.Nodes.JsonNode?)$"{m.Source}/{x.Id}={x.State}")).ToArray()),
        };
        if (_avatar != null)
        {
            var r = _avatar.WindowRect;
            o["window"] = new System.Text.Json.Nodes.JsonObject { ["x"] = r.X, ["y"] = r.Y, ["w"] = r.W, ["h"] = r.H };
            o["head"] = new System.Text.Json.Nodes.JsonObject { ["x"] = Math.Round(_avatar.HeadX), ["y"] = Math.Round(_avatar.HeadY), ["size"] = Math.Round(_avatar.HeadPx) };
        }
        return o.ToJsonString();
    }

    // MARK: Döngü

    private void Tick()
    {
        var now = Now;
        var dt = Math.Min(0.1, now - _lastTick);
        _lastTick = now;
        var date = DateTime.Now;
        foreach (var m in _models.Values) m.Refresh(date);
        if (_avatar != null) _avatar.GazeAllowed = DisplayPicker.CanGaze(_models.Values, date);

        // Öndeki pencere değişti mi? (saniyede 10 kez)
        if (now - _lastForegroundCheck > 0.1)
        {
            _lastForegroundCheck = now;
            ForegroundChanged(Native.GetForegroundWindow());
            if (_approvals.Count > 0 || _avatar?.Approval != null) CheckApprovals();
        }
        // Takip edilen pencere taşındı mı? (saniyede 5 kez)
        if (_dockWindow != IntPtr.Zero && now - _lastDockCheck > 0.2)
        {
            _lastDockCheck = now;
            RefreshDock();
        }
        // Güncelleme hâlâ bekliyorsa, robot boştayken arada bir hatırlatsın
        if (_avatar is { Health: Health.Update } a && now - _lastUpdateAnnounce > 30 * 60 && a.Current.State == RobotState.Idle)
            AnnounceUpdate(a.HealthText);
        // Otomatik güncelleme: açıksa ve yeni sürüm hazırsa, hiçbir sohbet çalışmıyor / seni beklemiyorken
        // (2 dakikadır sakin, açık onay sorusu yok) kendini günceller; açılınca neyin yeni olduğunu söyler
        if (Prefs.AutoUpdate && now - _lastAutoUpdateCheck > 5)
        {
            _lastAutoUpdateCheck = now;
            if (Updater.Shared.Available is { } release && release.Version != _autoUpdateTried && !Updater.Shared.IsBusy
                && _approvals.Count == 0 && _avatar?.Approval == null && DisplayPicker.QuietForUpdate(_models.Values, date))
            {
                _autoUpdateTried = release.Version;
                _avatar?.Current.Say(WithEmoji("⬆️", L($"Ortalık sakin, kendimi {release.Version} sürümüne güncelliyorum.",
                                                       $"All quiet, updating myself to {release.Version}.")), 10);
                Updater.Shared.InstallNow();
            }
        }
        // Bekleme hatırlatmaları gibi zamanlayıcı bildirimleri
        foreach (var m in _models.Values.Where(m => m.PendingNotices.Count > 0))
        {
            var notices = m.PendingNotices.ToList();
            m.PendingNotices.Clear();
            foreach (var n in notices) Deliver(n, n.Target?.Pid);
        }
        // Minik kafalar: gösterilenin dışında çalışan/bekleyen tüm oturumlar
        if (now - _lastMiniCheck > 0.5 && _avatar != null)
        {
            _lastMiniCheck = now;
            ChooseDisplay();   // bitiş kutlaması bitince sıradaki çalışana geç
            _avatar.Minis = DisplayPicker.Minis(AllModels, _avatar.Current, date);
            // Açık sohbet listesi canlı kalsın (süreler ilerler), süresi dolunca kapansın
            if (_avatar.ChatList != null)
            {
                // Fare listenin üstündeyken kapanmasın
                if (_window?.BubbleHovered == true && _avatar.ChatListUntil < date.AddSeconds(4)) _avatar.ChatListUntil = date.AddSeconds(4);
                _avatar.ChatList = date > _avatar.ChatListUntil ? null : DisplayPicker.AllChatRows(AllModels, date);
            }
            _avatar.Extras = DisplayPicker.Extras(_avatar.Current, date);
            // Kullanım sınırları: halkalar, gözdeki "%", yenilenme bildirimi
            foreach (var e in Insights.Usage.Tick(date)) if (Prefs.Insights) Handle(e);
            _avatar.Usage = Insights.Usage.Current(date);
            if (_models.TryGetValue("claude", out var claude)) claude.UsageLeft = Insights.Usage.Left(date);
            // Öndeki uygulamanın açık sohbeti görülüyor: okunmamış noktası sönsün
            var fg = Native.WindowPid(Native.GetForegroundWindow());
            if (fg > 0) foreach (var m in _models.Values) m.MarkSeenPrefix($"app-{fg}-", date);
            // Oda: sayaçlar, gardırop, yeni başarım / seviye
            Progress.Shared.Parallel(_models.Values.Sum(m => m.WorkingCount(date)));
            var worn = Outfits.Worn(Progress.Shared.Snapshot());
            if (!worn.Select(i => i.Id).SequenceEqual(_avatar.Outfit.Select(i => i.Id))) _avatar.Outfit = worn;
            AnnounceProgress();
        }
        // Saklanırken haber gelirse (balon, onay, sohbet listesi) geri çıksın
        if (_avatar is { Peeking: true } pk && (pk.Current.BubbleText != null || pk.Approval != null || pk.ChatList != null
                                                || pk.Current.State == RobotState.Waiting))
            pk.Unpeek();
        UpdateCalm(now);
        // Toplantı, odak süresi, günlük özet (5 sn'de bir)
        if (now - _lastSlowCheck > 5)
        {
            _lastSlowCheck = now;
            UpdateMeeting();
            CheckDailySummary();
            CheckWeeklyRecap();
            CheckFocusTimer();
            CheckWhatsNew();
        }
        _window?.Frame(dt, render: !(_avatar?.Paused ?? false));
    }

    /// <summary>Yeni başarım, seviye ya da gardırop parçası: robot balonda söyler (bildirim atmaz); parça açıldıysa sevinir. Odak modunda bekler.</summary>
    private void AnnounceProgress()
    {
        if (FocusMode.IsActive || _avatar == null) return;
        // Seni bekleyen bir şey varken balonu kapatma: haber sonra söylenir
        if (_avatar.Approval != null || _models.Values.Any(m => m.State is RobotState.Waiting or RobotState.Error)) return;
        var (achievements, level) = Progress.Shared.TakeNews();
        var (items, types) = Progress.Shared.TakeOutfitNews();
        var lines = achievements.Take(2).Select(a => "🏅 " + L("Yeni başarım: ", "New achievement: ") + a.Title).ToList();
        if (level is { } lv) lines.Add("⭐ " + L($"Seviye {lv}!", $"Level {lv}!"));
        lines.AddRange(Outfits.NewsLines(items, new()));
        if (lines.Count == 0) return;
        var text = string.Join("\n", lines);
        if (items.Count == 0) _avatar.Current.Say(text, 8);
        else _avatar.Current.Celebrate(text);
    }


    /// <summary>
    /// Sakin çizim: robot boşta ve hiçbir şey olmuyorken (balon, ruh hâli, sohbet, imleç hareketi yok) kafa yavaşça
    /// durur ve yeniden çizilmez; sadece göz kırpma anlarında birkaç kare çizilir. Zamanlayıcı da seyrekleşir.
    /// </summary>
    private void UpdateCalm(double now)
    {
        if (_avatar == null) return;
        var c = Native.Cursor();
        if (c.X != _lastCursor.X || c.Y != _lastCursor.Y)
        {
            _lastCursor = (c.X, c.Y);
            double dx = c.X - _avatar.HeadX, dy = c.Y - _avatar.HeadY;
            if (dx * dx + dy * dy < Math.Pow(900 * _avatar.PixelScale, 2)) _pointerMovedAt = now;
        }
        var m = _avatar.Current;
        var date = DateTime.Now;
        var calm = m.State is RobotState.Idle or RobotState.Sleeping or RobotState.Done
                   && m.Mood == null && m.BubbleText == null && m.EyeGlyph(date) == '\0' && m.QuotaLeft == null
                   && (m.CelebrateStart is not { } cs || (date - cs).TotalSeconds > 3)
                   && _avatar.Minis.Count == 0 && _avatar.ChatList == null && _avatar.Extras.Count == 0 && _avatar.Approval == null
                   && _avatar.Health == Health.Ok && !_avatar.Moving && Effects.Visible(false) == null
                   && (date - _avatar.CurrentSince).TotalSeconds > 1 && now - _pointerMovedAt > 1.5;
        var time = RobotView.Seconds(date);
        if (calm != _calm)
        {
            _calmFrom = _avatar.Stillness;
            _calm = calm;
            _calmSince = time;
        }
        var reduce = !SystemParameters.ClientAreaAnimation;   // Windows'ta "animasyonları göster" kapalı
        _avatar.Stillness = reduce ? 1 : Calm.Stillness(calm, _calmSince, time, _calmFrom);
        // Uyurken gözler kapalı: kırpma için de uyanmasın
        _avatar.Paused = calm && time - _calmSince >= Calm.Settle && (m.State != RobotState.Idle || !Calm.InBlink(time));
        var interval = _avatar.Paused ? 100 : 33;
        if ((int)_timer.Interval.TotalMilliseconds != interval) _timer.Interval = TimeSpan.FromMilliseconds(interval);
    }
}
