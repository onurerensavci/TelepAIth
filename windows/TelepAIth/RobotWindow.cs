using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Interop;
using System.Windows.Media;
using TelepAIth.Core;

namespace TelepAIth;

/// <summary>
/// Robotun saydam, her zaman üstte, odak çalmayan penceresi. Konumu ve boyutu fiziksel piksel olarak
/// <see cref="RobotAvatar"/>'dan gelir; boş alanlar tıklamayı alttaki pencereye geçirir.
/// </summary>
internal sealed class RobotWindow : Window
{
    private readonly RobotAvatar _avatar;
    private readonly RobotView _view;
    private IntPtr _hwnd;
    private (int X, int Y, int W, int H) _lastRect;
    private bool _lastTop;
    private bool _menuOpen;

    // Fare
    private Point? _pressAt;
    private bool _dragging;

    public event Action? Clicked;
    public event Action? DoubleClicked;
    /// <summary>Kafaya art arda hızlıca (1,5 sn'de 4 kez) tıklandı</summary>
    public event Action? RapidClicked;
    private readonly List<DateTime> _presses = new();
    public event Action? BubbleClicked;
    public event Action<ApprovalChoice>? ApprovalClicked;
    /// <summary>Minik kafaya tıklandı: o AI'a geç</summary>
    public event Action<string>? MiniClicked;
    /// <summary>Sohbet listesinde bir satıra tıklandı: o sohbete git</summary>
    public event Action<RobotModel.ChatRow>? ChatRowClicked;
    /// <summary>Biten sohbet listeden sürüklenip atıldı</summary>
    public event Action<RobotModel.ChatRow>? ChatRowDismissed;
    private RobotModel.ChatRow? _rowPressed;
    /// <summary>Robota (ya da listedeki bir sohbete) dosya bırakıldı (Mac'te onDropFiles)</summary>
    public event Action<string[], RobotModel.ChatRow?>? FilesDropped;
    public Func<ContextMenu>? BuildMenu;

    public IntPtr Handle => _hwnd;

    public RobotWindow(RobotAvatar avatar)
    {
        _avatar = avatar;
        _view = new RobotView(avatar);
        Title = "TelepAIth";
        WindowStyle = WindowStyle.None;
        AllowsTransparency = true;
        Background = Brushes.Transparent;
        ResizeMode = ResizeMode.NoResize;
        ShowInTaskbar = false;
        ShowActivated = false;
        Focusable = false;
        Topmost = Prefs.AlwaysOnTop;
        Content = _view;
        Width = RobotAvatar.BaseWindowW;
        Height = RobotAvatar.BaseWindowH;
        Left = -10000;
        Top = -10000;

        SourceInitialized += (_, _) =>
        {
            _hwnd = new WindowInteropHelper(this).Handle;
            Native.MakeToolWindow(_hwnd);
            HwndSource.FromHwnd(_hwnd)?.AddHook(WndProc);
            ApplyRect(force: true);
        };

        _view.MouseLeftButtonDown += OnDown;
        _view.MouseMove += OnMove;
        _view.MouseLeftButtonUp += OnUp;
        _view.MouseRightButtonUp += OnRightUp;
        // Robota dosya bırakma: sohbete eklenir (Ayarlar → Genel → Yeni özellikler)
        AllowDrop = true;
        _view.AllowDrop = true;
        _view.DragEnter += OnDragOver;
        _view.DragOver += OnDragOver;
        _view.Drop += OnDrop;
    }

    private bool AcceptsDrop(DragEventArgs e) =>
        FilesDropped != null && Prefs.DropToChat && e.Data.GetDataPresent(DataFormats.FileDrop);

    private void OnDragOver(object sender, DragEventArgs e)
    {
        e.Effects = AcceptsDrop(e) ? DragDropEffects.Copy : DragDropEffects.None;
        e.Handled = true;
    }

    private void OnDrop(object sender, DragEventArgs e)
    {
        if (!AcceptsDrop(e) || e.Data.GetData(DataFormats.FileDrop) is not string[] files || files.Length == 0) return;
        e.Handled = true;
        FilesDropped?.Invoke(files, _view.ChatRowAt(e.GetPosition(_view)));
    }

    private const int WM_MOUSEACTIVATE = 0x0021, MA_NOACTIVATE = 3, WM_DPICHANGED = 0x02E0, WM_MOUSEWHEEL = 0x020A;

    private IntPtr WndProc(IntPtr hwnd, int msg, IntPtr wParam, IntPtr lParam, ref bool handled)
    {
        // Tıklayınca öne gelip başka pencerenin odağını çalmasın
        if (msg == WM_MOUSEACTIVATE)
        {
            handled = true;
            return new IntPtr(MA_NOACTIVATE);
        }
        if (msg == WM_DPICHANGED) _lastRect = default;   // yeni ekranın ölçüsüyle yeniden yerleştir
        // Balonun üstünde fare tekerleği: sohbet listesini satır satır kaydır
        if (msg == WM_MOUSEWHEEL && _avatar.ChatList != null)
        {
            var delta = (short)((wParam.ToInt64() >> 16) & 0xFFFF);
            var c = Native.Cursor();
            var dpi = VisualTreeHelper.GetDpi(this).DpiScaleX;
            var local = new Point((c.X - _lastRect.X) / dpi, (c.Y - _lastRect.Y) / dpi);
            if (Contains(_view.BubbleRect, local) && delta != 0)
            {
                _avatar.ScrollChatList(delta > 0 ? -1 : 1);
                handled = true;
            }
        }
        return IntPtr.Zero;
    }

    public void SetAlwaysOnTop(bool on)
    {
        Prefs.AlwaysOnTop = on;
        Topmost = on;
        ApplyRect(force: true);
    }

    // MARK: Kare (yönetici saniyede 30 kez çağırır)

    private bool _wasRendering = true;

    public void Frame(double dt, bool render = true)
    {
        if (!IsVisible) return;
        _avatar.Step(dt);
        ApplyRect(force: false);
        // Sakin çizim: hiçbir şey değişmiyorsa yeniden çizme (son kare ekranda kalır)
        if (render || _wasRendering) _view.InvalidateVisual();
        _wasRendering = render;
        UpdateClickThrough();
    }

    private void ApplyRect(bool force)
    {
        if (_hwnd == IntPtr.Zero) return;
        var r = _avatar.WindowRect;
        // Üstteki görev çubuğunun üstündeyken onun da üstünde dursun
        var top = Prefs.AlwaysOnTop || _avatar.OverSystemBar;
        if (!force && r == _lastRect && top == _lastTop) return;
        _lastRect = r;
        _lastTop = top;
        const uint SWP_NOACTIVATE = 0x0010, SWP_NOOWNERZORDER = 0x0200;
        var after = top ? Native.HWND_TOPMOST : Native.HWND_NOTOPMOST;
        Native.SetWindowPos(_hwnd, after, r.X, r.Y, r.W, r.H, SWP_NOACTIVATE | SWP_NOOWNERZORDER);
    }

    /// <summary>İmleç kafanın ya da balonun üstünde değilse tıklamalar alttaki pencereye geçsin.</summary>
    private void UpdateClickThrough()
    {
        if (_hwnd == IntPtr.Zero) return;
        if (_dragging || _menuOpen || _pressAt != null)
        {
            Native.SetClickThrough(_hwnd, false);
            return;
        }
        var c = Native.Cursor();
        var r = _lastRect;
        var dpi = VisualTreeHelper.GetDpi(this).DpiScaleX;
        var local = new Point((c.X - r.X) / dpi, (c.Y - r.Y) / dpi);
        BubbleHovered = Contains(_view.BubbleRect, local);
        var over = Contains(_view.HeadRect, local) || BubbleHovered || _view.MiniAt(local) != null;
        Native.SetClickThrough(_hwnd, !over);
    }

    /// <summary>İmleç balonun (sohbet listesinin) üstünde mi: üstündeyken liste kapanmaz</summary>
    public bool BubbleHovered { get; private set; }

    private static bool Contains(Rect r, Point p) => !r.IsEmpty && r.Contains(p);

    // MARK: Fare

    private void OnDown(object sender, MouseButtonEventArgs e)
    {
        if (Contains(_view.HeadRect, e.GetPosition(_view)))
        {
            var now = DateTime.Now;
            _presses.Add(now);
            _presses.RemoveAll(t => (now - t).TotalSeconds > 1.5);
            if (_presses.Count >= 4)
            {
                _presses.Clear();
                _pressAt = null;
                RapidClicked?.Invoke();
                return;
            }
        }
        if (e.ClickCount >= 3) { _pressAt = null; return; }
        if (e.ClickCount == 2)
        {
            _pressAt = null;
            if (Contains(_view.HeadRect, e.GetPosition(_view))) DoubleClicked?.Invoke();
            return;
        }
        _pressAt = e.GetPosition(_view);
        _dragging = false;
        // Biten sohbetin satırından başlayan sürükleme robotu değil satırı taşır
        _rowPressed = _view.ChatRowAt(_pressAt.Value) is { } pressed && RobotAvatar.RowDragAllowed(pressed) ? pressed : null;
        _view.CaptureMouse();
    }

    private void OnMove(object sender, MouseEventArgs e)
    {
        if (_pressAt is not { } start || e.LeftButton != MouseButtonState.Pressed) return;
        var p = e.GetPosition(_view);
        if (_rowPressed is { } dragged)
        {
            if (!_dragging && (Math.Abs(p.X - start.X) > 4 || Math.Abs(p.Y - start.Y) > 4)) _dragging = true;
            if (_dragging)
            {
                _avatar.RowDrag = (dragged.Source + "/" + dragged.SessionId, (p.X - start.X) / _view.DrawScale);
                if (_avatar.ChatListUntil < DateTime.Now.AddSeconds(8)) _avatar.ChatListUntil = DateTime.Now.AddSeconds(8);
                _view.InvalidateVisual();
            }
            return;
        }
        if (!_dragging && (Math.Abs(p.X - start.X) > 4 || Math.Abs(p.Y - start.Y) > 4) && !_avatar.Locked)
        {
            _dragging = true;
            _avatar.BeginDrag();
        }
    }

    private void OnUp(object sender, MouseButtonEventArgs e)
    {
        _view.ReleaseMouseCapture();
        if (_pressAt is not { } start) return;
        _pressAt = null;
        if (_dragging && _rowPressed is { } dropped)
        {
            _dragging = false;
            _rowPressed = null;
            var moved = (e.GetPosition(_view).X - start.X) / _view.DrawScale;
            _avatar.RowDrag = null;
            if (Math.Abs(moved) >= RobotAvatar.RowDismissDistance) ChatRowDismissed?.Invoke(dropped);
            _view.InvalidateVisual();
            return;
        }
        _rowPressed = null;
        if (_dragging)
        {
            _dragging = false;
            _avatar.EndDrag();
            return;
        }
        if (_view.ButtonAt(start) is { } choice) ApprovalClicked?.Invoke(choice);
        else if (_view.ChatRowAt(start) is { } row) ChatRowClicked?.Invoke(row);
        else if (_view.MiniAt(start) is { } source) MiniClicked?.Invoke(source);
        else if (Contains(_view.BubbleRect, start)) BubbleClicked?.Invoke();
        else if (Contains(_view.HeadRect, start)) Clicked?.Invoke();
    }

    private void OnRightUp(object sender, MouseButtonEventArgs e)
    {
        if (BuildMenu == null) return;
        var menu = BuildMenu();
        menu.PlacementTarget = _view;
        menu.Placement = System.Windows.Controls.Primitives.PlacementMode.MousePoint;
        _menuOpen = true;
        menu.Closed += (_, _) => _menuOpen = false;
        menu.IsOpen = true;
        e.Handled = true;
    }

    /// <summary>Test için: düğmelerin ekrandaki yeri (fiziksel piksel)</summary>
    public System.Text.Json.Nodes.JsonObject ApprovalButtonsJson()
    {
        var o = new System.Text.Json.Nodes.JsonObject();
        var dpi = _hwnd == IntPtr.Zero ? 1 : VisualTreeHelper.GetDpi(this).DpiScaleX;
        foreach (var (choice, r) in _view.ButtonRects)
            o[choice.ToString().ToLowerInvariant()] = new System.Text.Json.Nodes.JsonArray(
                (int)(_lastRect.X + (r.X + r.Width / 2) * dpi), (int)(_lastRect.Y + (r.Y + r.Height / 2) * dpi));
        return o;
    }

    /// <summary>Robotu şu anki sanal masaüstüne getir (verilen pencerenin masaüstüne).</summary>
    public void MoveToDesktopOf(IntPtr other)
    {
        if (_hwnd != IntPtr.Zero) VirtualDesktops.MoveTo(_hwnd, other);
    }

    public bool IsOnCurrentDesktop => _hwnd == IntPtr.Zero || VirtualDesktops.IsOnCurrent(_hwnd);

    /// <summary>Her masaüstünde: masaüstü değiştiyse robotu yerinden oynatmadan yeni masaüstüne taşı</summary>
    public void FollowDesktop()
    {
        if (_hwnd == IntPtr.Zero || VirtualDesktops.IsOnCurrent(_hwnd)) return;
        var other = VirtualDesktops.WindowOnCurrent(_hwnd);
        if (other != IntPtr.Zero) VirtualDesktops.MoveTo(_hwnd, other);
    }
}
