using System;
using System.Collections.Generic;
using System.Linq;
using TelepAIth.Core;

namespace TelepAIth;

public enum Corner { BottomLeft, BottomRight, TopLeft, TopRight }

public enum Health { Ok, Update, Broken }

/// <summary>Balonda gösterilecek izin sorusu (düğmeler)</summary>
/// <summary>CanAllow: "İzin ver" sadece tamamı okunabilen kısa kabuk komutunda (yoksa balondan sadece reddedilir)</summary>
public sealed record ApprovalPrompt(int Id, bool HasAlways, bool CanAllow = true, ApprovalCard? Card = null);

/// <summary>
/// Robotun yeri: köşeye yapışma, sürükleme, AI penceresine uçma. Konumlar fiziksel piksel (ekran), kafanın merkezi.
/// Ölçüler %100 boyutta DIP olarak tanımlı; ekranın DPI'ı ve ayardaki robot boyutuyla çarpılır.
/// </summary>
internal sealed class RobotAvatar
{
    // %100 boyuttaki ölçüler (DIP) — Mac'tekiyle aynı
    /// <summary>Robotun penceresi: kafa ve balon (sohbet listesinde 6 satır sığsın diye 340 yüksek; boş kısmı tıklamaları geçirir)</summary>
    public const double BaseWindowW = 280, BaseWindowH = 340, BaseHead = 100, BaseMargin = 16, EdgeInset = 14;
    private const double SnapDistance = 260, DockOffsetX = 95, DockOffsetY = 100;

    public RobotModel Current { get; private set; }
    public DateTime CurrentSince { get; private set; } = DateTime.Now;
    public bool AlignLeft { get; private set; }
    public bool BubbleBelow { get; private set; }
    public Health Health { get; private set; } = Health.Ok;
    public string HealthText { get; private set; } = "";
    public bool Locked => Prefs.RobotLocked;
    public bool IsDragging { get; private set; }
    public List<RobotModel.MiniSession> Minis { get; set; } = new();
    /// <summary>Kafaya tıklayınca açılan sohbet listesi (null: kapalı) ve ne zamana kadar açık kalacağı</summary>
    public List<RobotModel.ChatRow>? ChatList
    {
        get => _chatList;
        set
        {
            _chatList = value;
            if (value == null) ChatScroll = 0;
            // Liste kısaldıysa kaydırma taşmasın
            ChatScroll = Math.Min(ChatScroll, Math.Max(0, (value?.Count ?? 0) - ChatListVisible));
        }
    }
    private List<RobotModel.ChatRow>? _chatList;
    public DateTime ChatListUntil { get; set; }
    /// <summary>Balonda aynı anda görünen satır sayısı; fazlası fare tekerleğiyle kaydırılır</summary>
    public const int ChatListVisible = 6;
    /// <summary>Listede en üstte görünen satır</summary>
    public int ChatScroll { get; set; }

    /// <summary>Listede sürüklenen satır ("kaynak/oturum") ve kayması (çizim birimi): biten sohbet yana çekilip bırakılınca listeden çıkar</summary>
    public (string Key, double Dx)? RowDrag { get; set; }
    /// <summary>Bu kadar çekilip bırakılırsa satır silinir (Mac'te RowDrag.dismissDistance)</summary>
    public const double RowDismissDistance = 56;
    /// <summary>Sürükleyip silinebilir mi: biten (yeni, bakılmış, hata) satırlar ve anlatıcının satırı</summary>
    public static bool RowDragAllowed(RobotModel.ChatRow row) => row.SessionId == "mcp" || row.Tone is not ("working" or "waiting");

    /// <summary>Fare tekerleği: listeyi satır satır kaydır (açık kalma süresi de uzar)</summary>
    public void ScrollChatList(int steps)
    {
        if (_chatList is not { } rows || rows.Count <= ChatListVisible || steps == 0) return;
        ChatScroll = Math.Clamp(ChatScroll + steps, 0, rows.Count - ChatListVisible);
        if (ChatListUntil < DateTime.Now.AddSeconds(8)) ChatListUntil = DateTime.Now.AddSeconds(8);
    }
    /// <summary>Kafadaki küçük ışıklar: kafalarda görünmeyen diğer çalışan/bekleyen sohbetler (bekleyenler önce)</summary>
    public List<RobotState> Extras
    {
        get => _extras;
        set
        {
            if (value.Count > _extras.Count) ExtrasPoppedAt = DateTime.Now;   // yeni sohbet: nokta zıplayarak belirsin
            _extras = value;
        }
    }
    private List<RobotState> _extras = new();
    public DateTime ExtrasPoppedAt { get; private set; } = DateTime.MinValue;
    /// <summary>Gözler imleci izleyebilir mi (hiçbir sohbet çalışmıyor ve son iş biteli 20 sn oldu)</summary>
    public bool GazeAllowed { get; set; }
    /// <summary>Kullanım sınırları (Claude Code durum satırı): kafanın altında iki küçük halka</summary>
    public List<UsageWindow> Usage { get; set; } = new();
    /// <summary>Gardırop: takılı parçalar (kafada çizilir)</summary>
    public List<OutfitItem> Outfit { get; set; } = new();
    /// <summary>Sakin çizim: 0 normal hareket, 1 tamamen dingin; Paused iken yeniden çizilmez</summary>
    public double Stillness { get; set; }
    public bool Paused { get; set; }
    /// <summary>Kafa uçuyor ya da sürükleniyor mu (sakin çizime geçilmez)</summary>
    public bool Moving => IsDragging || _target != null;
    /// <summary>Ekranın altına itildi: sadece kafasının üstü görünür; tıklayınca ya da haber gelince geri çıkar</summary>
    public bool Peeking { get; private set; }
    private (double X, double Y) _peekPoint;

    /// <summary>Saklanmaktan çık, eski yerine dön</summary>
    public void Unpeek()
    {
        if (!Peeking) return;
        Peeking = false;
        MoveTo(HomePoint);
    }
    public bool Focus { get; set; }
    /// <summary>Gösterilen AI'ın cevap bekleyen izin sorusu varsa balonda İzin ver / Reddet düğmeleri</summary>
    public ApprovalPrompt? Approval { get; set; }

    /// <summary>Kafanın merkezi (fiziksel piksel)</summary>
    public double HeadX { get; private set; }
    public double HeadY { get; private set; }
    private (double X, double Y)? _target;
    private double _dragStartX, _dragStartY, _dragCursorX, _dragCursorY;

    public event Action? UserMoved;

    public RobotAvatar(RobotModel initial)
    {
        Current = initial;
        RestorePosition();
    }

    public void Show(RobotModel model)
    {
        if (ReferenceEquals(model, Current)) return;
        Current = model;
        CurrentSince = DateTime.Now;
    }

    public void SetHealth(Health h, string text)
    {
        Health = h;
        HealthText = text;
    }

    /// <summary>Kafanın bulunduğu ekranın DPI çarpanı × robot boyutu</summary>
    public double PixelScale => Native.MonitorAt((int)HeadX, (int)HeadY).Scale * Prefs.RobotScale;

    public double HeadPx => BaseHead * PixelScale;

    public (int X, int Y, int W, int H) WindowRect
    {
        get
        {
            var s = PixelScale;
            var w = BaseWindowW * s;
            var h = BaseWindowH * s;
            var localX = AlignLeft ? (BaseMargin + BaseHead / 2) * s : w - (BaseMargin + BaseHead / 2) * s;
            var localY = BubbleBelow ? (BaseMargin + BaseHead / 2) * s : h - (BaseMargin + BaseHead / 2) * s;
            return ((int)Math.Round(HeadX - localX), (int)Math.Round(HeadY - localY), (int)Math.Round(w), (int)Math.Round(h));
        }
    }

    public Native.RECT HeadRect
    {
        get
        {
            var half = HeadPx / 2;
            return new Native.RECT { Left = (int)(HeadX - half), Top = (int)(HeadY - half), Right = (int)(HeadX + half), Bottom = (int)(HeadY + half) };
        }
    }

    // MARK: Ekranlar ve köşeler

    private static Native.Monitor MonitorFor(double x, double y) => Native.MonitorAt((int)x, (int)y);

    /// <summary>Kafanın merkezi ekran kenarından en az bu kadar içeride: robotun penceresi de ekranın dışına taşmaz.</summary>
    private static double Inset(Native.Monitor m) => (BaseHead / 2 + Math.Max(EdgeInset, BaseMargin)) * m.Scale * Prefs.RobotScale;

    private static (double X, double Y) CornerPoint(Corner c, Native.Monitor m)
    {
        var hw = Inset(m);
        var w = m.Work;
        return c switch
        {
            Corner.BottomLeft => (w.Left + hw, w.Bottom - hw),
            Corner.BottomRight => (w.Right - hw, w.Bottom - hw),
            Corner.TopLeft => (w.Left + hw, w.Top + hw),
            _ => (w.Right - hw, w.Top + hw),
        };
    }

    private static (double X, double Y) Clamp(double x, double y, Native.Monitor m)
    {
        var hw = Inset(m);
        var w = m.Work;
        return (Math.Min(Math.Max(x, w.Left + hw), w.Right - hw), Math.Min(Math.Max(y, w.Top + hw), w.Bottom - hw));
    }

    /// <summary>Serbest konum: üstte görev çubuğu varsa onun da üstüne çıkabilir (kafanın tepesi ekranın tepesine kadar).</summary>
    private static (double X, double Y) ClampFree(double x, double y, Native.Monitor m)
    {
        var (cx, cy) = Clamp(x, y, m);
        if (y < cy)
        {
            var top = m.Bounds.Top + BaseHead / 2 * m.Scale * Prefs.RobotScale + 2 * m.Scale;
            cy = Math.Min(cy, Math.Max(y, top));
        }
        return (cx, cy);
    }

    /// <summary>Kafa üstteki görev çubuğunun üstüne çıktı mı? (pencere en üstte durmalı)</summary>
    public bool OverSystemBar
    {
        get
        {
            var m = MonitorFor(HeadX, HeadY);
            return HeadY - HeadPx / 2 < m.Work.Top - 1;
        }
    }

    /// <summary>Ev konumu: kullanıcının bıraktığı köşe ya da nokta, hangi ekranda olursa.</summary>
    private (double X, double Y) HomePoint
    {
        get
        {
            if (Peeking) return _peekPoint;
            var monitors = Native.Monitors();
            if (Enum.TryParse<Corner>(Prefs.AvatarCorner, out var corner))
            {
                var m = monitors.FirstOrDefault(x => x.Device == Prefs.AvatarScreen) ?? Native.MonitorAt(0, 0);
                return CornerPoint(corner, m);
            }
            var px = Prefs.AvatarX;
            var py = Prefs.AvatarY;
            if (!double.IsNaN(px) && !double.IsNaN(py)) return ClampFree(px, py, MonitorFor(px, py));
            return CornerPoint(Corner.BottomRight, Native.MonitorAt(0, 0));
        }
    }

    public void RestorePosition()
    {
        var (x, y) = HomePoint;
        HeadX = x;
        HeadY = y;
        _target = null;
        UpdateSides(x, y);
    }

    public void GoHome()
    {
        if (IsDragging) return;
        if (Locked)
        {
            // Kilitliyken yerinde kalır; sadece ekran söküldüyse görünür bir yere taşınır, iki ekrana taşıyorsa içeri alınır
            var m = MonitorFor(HeadX, HeadY);
            if (!m.Bounds.Contains((int)HeadX, (int)HeadY)) { MoveTo(HomePoint); return; }
            var (cx, cy) = ClampFree(HeadX, HeadY, m);
            if (Math.Abs(cx - HeadX) > 0.5 || Math.Abs(cy - HeadY) > 0.5) MoveTo((cx, cy));
            return;
        }
        MoveTo(HomePoint);
    }

    /// <summary>AI penceresinin sağ-alt köşesine uç; balon pencerenin içine doğru açılsın.</summary>
    public void Dock(Native.RECT window)
    {
        if (IsDragging || Locked || Peeking) return;
        // Pencere iki ekrana yayılmışsa çoğunun durduğu ekran; robot hep o ekranın içinde kalır
        var m = Native.MonitorOf(window);
        var s = m.Scale * Prefs.RobotScale;
        var x = window.Right - DockOffsetX * s;
        var y = window.Bottom - DockOffsetY * s;
        x = Math.Max(x, window.Left + BaseHead / 2 * s);
        y = Math.Max(y, window.Top + BaseHead / 2 * s);
        (x, y) = Clamp(x, y, m);
        var left = x < (window.Left + window.Right) / 2.0;
        var below = y < (window.Top + window.Bottom) / 2.0;
        (left, below) = FitSides(x, y, left, below, m);
        var (rx, ry) = _target ?? (HeadX, HeadY);
        if (Math.Abs(rx - x) < 1 && Math.Abs(ry - y) < 1 && left == AlignLeft && below == BubbleBelow) return;
        _target = (x, y);
        AlignLeft = left;
        BubbleBelow = below;
    }

    /// <summary>Balon tarafı ekranın dışına taşacaksa öbür yöne aç.</summary>
    private static (bool Left, bool Below) FitSides(double x, double y, bool left, bool below, Native.Monitor m)
    {
        var s = m.Scale * Prefs.RobotScale;
        var w = BaseWindowW * s;
        var h = BaseWindowH * s;
        var near = (BaseMargin + BaseHead / 2) * s;   // kafanın merkezinden pencerenin yakın kenarına
        var b = m.Work;
        if (left && x - near + w > b.Right) left = false;
        else if (!left && x + near - w < b.Left) left = true;
        if (below && y - near + h > b.Bottom) below = false;
        else if (!below && y + near - h < b.Top) below = true;
        return (left, below);
    }

    private void MoveTo((double X, double Y) p)
    {
        _target = p;
        UpdateSides(p.X, p.Y);
    }

    private void UpdateSides(double x, double y)
    {
        var m = MonitorFor(x, y);
        var b = m.Bounds;
        (AlignLeft, BubbleBelow) = FitSides(x, y, x < (b.Left + b.Right) / 2.0, y < (b.Top + b.Bottom) / 2.0, m);
    }

    // MARK: Sürükleme (ekrandan ekrana serbest)

    public void BeginDrag()
    {
        if (Locked) return;
        IsDragging = true;
        Peeking = false;
        _target = null;
        _dragStartX = HeadX;
        _dragStartY = HeadY;
        var c = Native.Cursor();
        _dragCursorX = c.X;
        _dragCursorY = c.Y;
    }

    public void Drag()
    {
        if (!IsDragging) return;
        var c = Native.Cursor();
        HeadX = _dragStartX + (c.X - _dragCursorX);
        HeadY = _dragStartY + (c.Y - _dragCursorY);
    }

    /// <summary>Bırakınca: bir köşeye yakınsa oraya yapış, değilse olduğu yerde kal.</summary>
    public void EndDrag()
    {
        if (!IsDragging) return;
        IsDragging = false;
        var m = MonitorFor(HeadX, HeadY);
        // Ekranın altına itildiyse saklan: sadece kafasının üstü görünsün (kayıtlı yeri değişmez)
        if (HeadY > m.Work.Bottom - HeadPx * 0.1)
        {
            var (px, _) = Clamp(HeadX, HeadY, m);
            Peeking = true;
            _peekPoint = (px, m.Work.Bottom + HeadPx * 0.2);
            MoveTo(_peekPoint);
            UserMoved?.Invoke();
            return;
        }
        // Üstteki görev çubuğunun üstüne bırakıldıysa köşeye yapışmaz, orada kalır
        var intoBar = HeadY - HeadPx / 2 < m.Work.Top;
        Corner? nearest = null;
        var best = double.MaxValue;
        foreach (var c in intoBar ? Array.Empty<Corner>() : Enum.GetValues<Corner>())
        {
            var (px, py) = CornerPoint(c, m);
            var d = Math.Sqrt((px - HeadX) * (px - HeadX) + (py - HeadY) * (py - HeadY));
            if (d < best) { best = d; nearest = c; }
        }
        if (nearest != null && best < SnapDistance * m.Scale)
        {
            Prefs.AvatarCorner = nearest.Value.ToString();
            Prefs.AvatarScreen = m.Device;
        }
        else
        {
            var (x, y) = ClampFree(HeadX, HeadY, m);
            Prefs.AvatarCorner = null;
            Prefs.AvatarX = x;
            Prefs.AvatarY = y;
        }
        MoveTo(HomePoint);
        UserMoved?.Invoke();
    }

    /// <summary>Yapışma ve uçma animasyonu.</summary>
    public void Step(double dt)
    {
        if (IsDragging) { Drag(); return; }
        if (_target is not { } t) return;
        var k = Math.Min(1, dt * 9);
        HeadX += (t.X - HeadX) * k;
        HeadY += (t.Y - HeadY) * k;
        if (Math.Abs(t.X - HeadX) < 0.5 && Math.Abs(t.Y - HeadY) < 0.5)
        {
            HeadX = t.X;
            HeadY = t.Y;
            _target = null;
        }
    }
}
