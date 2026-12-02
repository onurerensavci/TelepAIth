using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Windows;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using Microsoft.Win32;
using TelepAIth.Core;
using static TelepAIth.Core.Text;

namespace TelepAIth;

/// <summary>
/// Robotun çizimi. Her şey %100 boyutta 280 × 340 birimlik alanda çizilir, ayardaki robot boyutuyla ölçeklenir
/// (ekranın DPI'ını WPF zaten uygular). Mac'teki SwiftUI çizimiyle aynı ölçüler.
/// </summary>
internal sealed class RobotView : FrameworkElement
{
    private const double W = RobotAvatar.BaseWindowW, H = RobotAvatar.BaseWindowH, M = RobotAvatar.BaseMargin, Head = RobotAvatar.BaseHead;
    private const double BubbleMaxW = 220, TailW = 14, TailH = 8, Gap = 2;

    /// <summary>Alttaki balonun ucu (kafa alanında): kıyafet yoksa kafaya yakın, kıyafet varsa onun altında (Mac'te de 92 / 110)</summary>
    private double BelowTip => _avatar.Outfit.Any(i => i.Slot == "neck") ? 110 : 92;

    private readonly RobotAvatar _avatar;
    private static readonly DateTime Epoch = new(2001, 1, 1, 0, 0, 0, DateTimeKind.Utc);

    /// <summary>Son çizimde balonun ve kafanın yeri (pencere içi DIP) — tıklama ve tıklama-geçirgenlik için.</summary>
    public Rect BubbleRect { get; private set; } = Rect.Empty;
    public Rect HeadRect { get; private set; } = Rect.Empty;
    /// <summary>Minik kafaların yeri (AI adıyla): tıklayınca o AI'a geçmek için</summary>
    public List<(string Source, Rect Rect)> MiniRects { get; private set; } = new();
    private double _drawScale = 1;

    /// <summary>Bu noktada minik kafa var mı (hangi AI'ın)?</summary>
    public string? MiniAt(Point p) => MiniRects.FirstOrDefault(m => m.Rect.Contains(p)).Source;

    private RichLayout? _body;
    private string? _bodyKey;
    private double _hover, _lastFaceTime;

    public RobotView(RobotAvatar avatar)
    {
        _avatar = avatar;
        SnapsToDevicePixels = false;
        RenderOptions.SetEdgeMode(this, EdgeMode.Unspecified);
    }

    internal static double Seconds(DateTime d) => (d.ToUniversalTime() - Epoch).TotalSeconds;

    // MARK: Fırçalar (önbellekli; her karede yeniden oluşturmamak için)

    private static readonly Dictionary<uint, SolidColorBrush> BrushCache = new();

    private static SolidColorBrush B(Color c, double opacity = 1)
    {
        var a = (byte)Math.Round(Math.Clamp(opacity, 0, 1) * c.A);
        var key = ((uint)a << 24) | ((uint)c.R << 16) | ((uint)c.G << 8) | c.B;
        if (BrushCache.TryGetValue(key, out var b)) return b;
        b = new SolidColorBrush(Color.FromArgb(a, c.R, c.G, c.B));
        b.Freeze();
        if (BrushCache.Count > 4000) BrushCache.Clear();
        BrushCache[key] = b;
        return b;
    }

    private static Color C(double r, double g, double b) => Color.FromRgb((byte)(r * 255), (byte)(g * 255), (byte)(b * 255));
    private static Color C(Rgb c) => Color.FromRgb(c.R, c.G, c.B);

    private static readonly Brush ShellBrush = Frozen(new LinearGradientBrush(C(0.98, 0.97, 0.95), C(0.86, 0.84, 0.92), 90));
    private static readonly Color Visor = C(0.09, 0.08, 0.16);
    private static readonly Color Bolt = C(0.74, 0.71, 0.84);
    private static readonly Color Orange = C(1.0, 0.6, 0.2);
    private static readonly Color Muted = C(0.55, 0.52, 0.66);
    private static readonly Typeface Ui = new(new FontFamily("Segoe UI Variable Text, Segoe UI"), FontStyles.Normal, FontWeights.Normal, FontStretches.Normal);
    private static readonly Typeface UiSemi = new(new FontFamily("Segoe UI Variable Text, Segoe UI"), FontStyles.Normal, FontWeights.SemiBold, FontStretches.Normal);
    private static readonly Typeface UiBold = new(new FontFamily("Segoe UI"), FontStyles.Normal, FontWeights.Black, FontStretches.Normal);

    private static T Frozen<T>(T f) where T : Freezable { f.Freeze(); return f; }

    // MARK: Koyu tema (balon rengi)

    private static bool _dark;
    private static DateTime _darkChecked = DateTime.MinValue;

    private static bool Dark
    {
        get
        {
            if ((DateTime.Now - _darkChecked).TotalSeconds < 5) return _dark;
            _darkChecked = DateTime.Now;
            try
            {
                using var key = Registry.CurrentUser.OpenSubKey(@"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize");
                _dark = key?.GetValue("AppsUseLightTheme") is int v && v == 0;
            }
            catch { _dark = false; }
            return _dark;
        }
    }

    // MARK: Çizim

    protected override void OnRender(DrawingContext dc)
    {
        // Pencere hangi ekranın ölçeğiyle çiziliyorsa ona göre: robot, kafanın bulunduğu ekranın ölçeğinde görünsün
        // (iki farklı ölçekli ekran arasında geçerken kesilmesin)
        var scale = _avatar.PixelScale / VisualTreeHelper.GetDpi(this).DpiScaleX;
        dc.PushTransform(new ScaleTransform(scale, scale));
        // Görünmez zemin yok: boş alanlar tamamen saydam (tıklamalar alttaki pencereye geçer)

        var model = _avatar.Current;
        var time = Seconds(DateTime.Now);
        var alignLeft = _avatar.AlignLeft;
        var below = _avatar.BubbleBelow;
        var urgent = model.State == RobotState.Waiting || model.State == RobotState.Error || model.BubbleIsExplicit;
        var focus = _avatar.Focus;

        var headX = alignLeft ? M : W - M - Head;
        var headY = below ? M : H - M - Head;
        HeadRect = new Rect(headX * scale, headY * scale, Head * scale, Head * scale);
        _drawScale = scale;
        MiniRects = new();

        // Yeni robota geçerken küçük bir "belirme"
        var pop = Math.Min(1, (DateTime.Now - _avatar.CurrentSince).TotalSeconds / 0.25);
        var popScale = 0.4 + 0.6 * EaseOut(pop);

        dc.PushOpacity(focus && !urgent ? 0.5 : 1);
        dc.PushOpacity(pop);

        // Balon
        BubbleRect = Rect.Empty;
        ChatRowRects.Clear();
        if (_avatar.ChatList is { } chats)
        {
            var r = DrawChatList(dc, chats, alignLeft, below, headY);
            BubbleRect = new Rect(r.X * scale, r.Y * scale, r.Width * scale, r.Height * scale);
        }
        else if (model.BubbleText is { } text && (!focus || urgent))
        {
            var r = DrawBubble(dc, model, text, alignLeft, below, headY);
            BubbleRect = new Rect(r.X * scale, r.Y * scale, r.Width * scale, r.Height * scale);
        }

        // Kafa ve yanında minik kafalar
        dc.PushTransform(new ScaleTransform(popScale, popScale, headX + 50, headY + 50));
        dc.PushTransform(new TranslateTransform(headX, headY));
        DrawHead(dc, model, time, alignLeft ? 2.5 : -2.5);
        if (_avatar.Locked) DrawLock(dc);
        dc.Pop();
        dc.Pop();

        if (Prefs.MiniHeads && _avatar.Minis.Count > 0)
            DrawMinis(dc, _avatar.Minis, time, alignLeft ? headX + Head + 6 : headX - 6, headY + Head - 14, alignLeft);

        // Kafa ve balon her pikselinde tıklanabilir olsun (saydam pencerede tamamen saydam noktalar tıklamayı geçirir)
        var hit = B(Colors.Black, 0.004);
        dc.DrawRectangle(hit, null, new Rect(headX + 4, headY + 4, Head - 8, Head - 8));
        if (!BubbleRect.IsEmpty)
            dc.DrawRectangle(hit, null, new Rect(BubbleRect.X / scale, BubbleRect.Y / scale, BubbleRect.Width / scale, BubbleRect.Height / scale));

        dc.Pop();
        dc.Pop();
        dc.Pop();
    }

    private static double EaseOut(double t) => 1 - (1 - t) * (1 - t) * (1 - t);

    // MARK: Balon

    private Rect DrawBubble(DrawingContext dc, RobotModel model, string text, bool alignLeft, bool below, double headY)
    {
        if (_avatar.Approval is { Card: { } approvalCard } prompt)
            return DrawApprovalBubble(dc, model, prompt, approvalCard, alignLeft, below, headY);
        var dpi = VisualTreeHelper.GetDpi(this).PixelsPerDip;
        var dark = Dark;
        var fill = dark ? Color.FromRgb(0x2B, 0x2A, 0x33) : Color.FromRgb(0xFB, 0xFA, 0xF8);
        var primary = dark ? Colors.White : Color.FromRgb(0x1E, 0x1C, 0x26);
        var secondary = dark ? Color.FromRgb(0xA8, 0xA5, 0xB8) : Color.FromRgb(0x77, 0x74, 0x86);
        var color = C(model.Theme.Color);
        var clickable = model.Target is { IsEmpty: false };

        const double padX = 10, padY = 7, titleH = 14;
        var maxCardH = H - 2 * M - Head - Gap - TailH;
        // İzin sorusu: altta düğme satırı (balon biraz genişler)
        var approval = _avatar.Approval;
        var buttons = approval == null ? null : ApprovalButtons(approval, dpi);
        var rowW = buttons?.Sum(b => b.W) + (buttons?.Count - 1) * ButtonGap ?? 0;
        if (buttons != null) maxCardH -= ButtonRowH + 6;
        var innerMax = Math.Max(BubbleMaxW - 2 * padX, Math.Min(W - 2 * M - 2 * padX, rowW));

        // Gövde: kelime kaydırmalı, renkli emojili yerleşim (yazı değişmedikçe yeniden hesaplanmaz)
        var maxBodyH = Math.Max(15, maxCardH - 2 * padY - titleH - 2);
        var key = $"{text}|{dark}|{_avatar.PixelScale}";
        if (_bodyKey != key || _body == null)
        {
            var lineH = 15.0;
            _body = RichLayout.Create(text, Ui, 11, B(primary), innerMax, Math.Max(1, (int)(maxBodyH / lineH)), _avatar.PixelScale);
            _bodyKey = key;
        }
        var body = _body;
        var title = new FormattedText(model.Theme.DisplayName, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, UiSemi, 10, B(color), dpi);
        FormattedText? sub = null;
        if (model.BubbleSubtitle is { } s)
        {
            sub = new FormattedText("· " + s, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, Ui, 10, B(secondary), dpi)
            {
                MaxTextWidth = Math.Max(10, innerMax - 11 - title.Width - 4 - (clickable ? 14 : 0)),
                MaxLineCount = 1,
                Trimming = TextTrimming.CharacterEllipsis,
            };
        }
        var titleW = 11 + title.Width + (sub != null ? 4 + sub.WidthIncludingTrailingWhitespace : 0) + (clickable ? 16 : 0);
        var innerW = Math.Min(innerMax, Math.Max(Math.Max(body.Width, titleW), rowW));
        var cardW = Math.Max(innerW + 2 * padX, 2 * 50 + 4);
        var cardH = padY + titleH + 2 + body.Height + padY + (buttons != null ? ButtonRowH + 6 : 0);

        var cardX = alignLeft ? M : W - M - cardW;
        double cardY;
        if (below)
            cardY = headY + BelowTip + TailH;
        else
            cardY = headY - Gap - TailH - cardH;

        var card = new Rect(cardX, cardY, cardW, cardH);
        var full = DrawCard(dc, card, alignLeft, below, fill, color);

        // Başlık satırı: renkli nokta, uygulama adı, alt başlık, (tıklanabilirse) ↗
        var tx = cardX + padX;
        var ty = cardY + padY;
        dc.DrawEllipse(B(color), null, new Point(tx + 3.5, ty + titleH / 2), 3.5, 3.5);
        dc.DrawText(title, new Point(tx + 11, ty + (titleH - title.Height) / 2));
        if (sub != null) dc.DrawText(sub, new Point(tx + 11 + title.Width + 4, ty + (titleH - sub.Height) / 2));
        if (clickable)
        {
            // Küçük "dışarı git" işareti
            var ix = cardX + cardW - padX - 9;
            var iy = ty + 3;
            var pen = new Pen(B(secondary), 1.2) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round };
            dc.DrawRoundedRectangle(null, pen, new Rect(ix, iy + 1, 7, 7), 1.5, 1.5);
            dc.DrawLine(pen, new Point(ix + 4, iy + 4), new Point(ix + 9, iy - 1));
            dc.DrawLine(pen, new Point(ix + 6, iy - 1), new Point(ix + 9, iy - 1));
            dc.DrawLine(pen, new Point(ix + 9, iy - 1), new Point(ix + 9, iy + 2));
        }
        body.Draw(dc, new Point(tx, ty + titleH + 2));
        // Düğmeler: İzin ver · Hep izin ver · Reddet
        ButtonRects.Clear();
        if (buttons != null)
        {
            var scale = _avatar.PixelScale / VisualTreeHelper.GetDpi(this).DpiScaleX;
            var bx = tx;
            var by = ty + titleH + 2 + body.Height + 6;
            var hover = Mouse.GetPosition(this);
            foreach (var b in buttons)
            {
                var r = new Rect(bx, by, b.W, ButtonRowH);
                var screenRect = new Rect(r.X * scale, r.Y * scale, r.Width * scale, r.Height * scale);
                ButtonRects[b.Choice] = screenRect;
                var over = screenRect.Contains(hover);
                var (bg, fg, border) = b.Choice switch
                {
                    ApprovalChoice.Allow => (Allow, Colors.White, Allow),
                    ApprovalChoice.Deny => (Colors.Transparent, Deny, Deny),
                    _ => (Colors.Transparent, color, color),
                };
                dc.DrawRoundedRectangle(bg == Colors.Transparent ? B(border, over ? 0.16 : 0.07) : B(bg, over ? 0.85 : 1),
                    new Pen(B(border, 0.75), 1), r, ButtonRowH / 2, ButtonRowH / 2);
                var label = new FormattedText(b.Label, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, UiSemi, 10.5, B(fg), dpi);
                dc.DrawText(label, new Point(r.X + (r.Width - label.Width) / 2, r.Y + (r.Height - label.Height) / 2));
                bx += b.W + ButtonGap;
            }
        }

        return full;
    }

    /// <summary>Balon kartı: yumuşak gölge, kart ve kafaya bakan kuyruk. Kuyruk dahil tüm alanı döner.</summary>
    private static Rect DrawCard(DrawingContext dc, Rect card, bool alignLeft, bool below, Color fill, Color color)
    {
        var cardY = card.Y;
        var cardH = card.Height;
        var tailCx = alignLeft ? M + 50 : W - M - 50;
        var tail = new StreamGeometry();
        using (var g = tail.Open())
        {
            if (below)
            {
                g.BeginFigure(new Point(tailCx - TailW / 2, cardY + 0.5), true, true);
                g.LineTo(new Point(tailCx + TailW / 2, cardY + 0.5), true, false);
                g.LineTo(new Point(tailCx, cardY - TailH), true, false);
            }
            else
            {
                g.BeginFigure(new Point(tailCx - TailW / 2, cardY + cardH - 0.5), true, true);
                g.LineTo(new Point(tailCx + TailW / 2, cardY + cardH - 0.5), true, false);
                g.LineTo(new Point(tailCx, cardY + cardH + TailH), true, false);
            }
        }
        tail.Freeze();

        // Yumuşak gölge
        for (var i = 3; i >= 1; i--)
        {
            var sh = card;
            sh.Inflate(i, i);
            sh.Offset(0, 2);
            dc.DrawRoundedRectangle(B(Colors.Black, 0.045), null, sh, 12 + i, 12 + i);
        }
        dc.DrawRoundedRectangle(B(fill, 0.97), new Pen(B(color, 0.35), 1), card, 12, 12);
        dc.DrawGeometry(B(fill, 0.97), null, tail);

        var full = card;
        full.Union(below ? new Point(tailCx, cardY - TailH) : new Point(tailCx, cardY + cardH + TailH));
        return full;
    }

    // MARK: Sohbet listesi (kafaya tıklayınca)

    private const int ChatListMax = RobotAvatar.ChatListVisible;
    private const double ChatRowH = 20;

    /// <summary>Listedeki satırların yeri (DIP) — tıklama için</summary>
    public List<(int Index, Rect Rect)> ChatRowRects { get; } = new();

    public RobotModel.ChatRow? ChatRowAt(Point p)
    {
        if (_avatar.ChatList is not { } list) return null;
        foreach (var (i, r) in ChatRowRects)
            if (r.Contains(p) && i < list.Count) return list[i];
        return null;
    }

    /// <summary>Sohbetler: her satırda AI rengi, sohbetin adı ve "çalışıyor · 3 dk" gibi durum. Satıra tıklayınca o sohbete gidilir.</summary>
    private Rect DrawChatList(DrawingContext dc, List<RobotModel.ChatRow> rows, bool alignLeft, bool below, double headY)
    {
        var dpi = VisualTreeHelper.GetDpi(this).PixelsPerDip;
        var dark = Dark;
        var fill = dark ? Color.FromRgb(0x2B, 0x2A, 0x33) : Color.FromRgb(0xFB, 0xFA, 0xF8);
        var primary = dark ? Colors.White : Color.FromRgb(0x1E, 0x1C, 0x26);
        var secondary = dark ? Color.FromRgb(0xA8, 0xA5, 0xB8) : Color.FromRgb(0x77, 0x74, 0x86);
        var accent = C(_avatar.Current.Theme.Color);
        const double padX = 10, padY = 7, titleH = 15;
        // 6 satır görünür; fazlası kaydırılır (üstte/altta "▲ 2 sohbet daha · kaydır" işareti)
        var start = Math.Clamp(_avatar.ChatScroll, 0, Math.Max(0, rows.Count - ChatListMax));
        var shown = rows.Skip(start).Take(ChatListMax).ToList();
        var above = start;
        var more = rows.Count - start - shown.Count;
        const double moreH = 13;
        var usage = Prefs.UsageInList ? _avatar.Usage : new List<UsageWindow>();
        const double usageH = 14;
        var cardW = Math.Min(W - 2 * M, 250.0);
        const double emptyH = 40;
        var cardH = padY + titleH + usage.Count * usageH + 3 + (rows.Count == 0 ? emptyH : shown.Count * ChatRowH)
                    + (above > 0 ? moreH : 0) + (more > 0 ? moreH : 0) + padY - 2;
        var cardX = alignLeft ? M : W - M - cardW;
        var cardY = below ? headY + BelowTip + TailH : headY - Gap - TailH - cardH;
        var full = DrawCard(dc, new Rect(cardX, cardY, cardW, cardH), alignLeft, below, fill, accent);

        // Başlık: "Sohbetler" ve özet ("1 bekliyor · 1 yeni · 2 çalışıyor")
        var tx = cardX + padX;
        var ty = cardY + padY;
        var header = new FormattedText(L("Sohbetler", "Chats"), CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, UiBoldText, 10.5, B(primary), dpi);
        dc.DrawText(header, new Point(tx, ty + (titleH - header.Height) / 2));
        var summary = new FormattedText(rows.Count == 0 ? "" : DisplayPicker.ChatSummary(rows), CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, Ui, 9.5, B(secondary), dpi)
        {
            MaxTextWidth = Math.Max(20, cardW - 2 * padX - header.Width - 8), MaxLineCount = 1, Trimming = TextTrimming.CharacterEllipsis,
        };
        dc.DrawText(summary, new Point(cardX + cardW - padX - summary.Width, ty + (titleH - summary.Height) / 2));

        // Kullanım sınırları: "Oturum %42 · 16:40'ta dolar" ve küçük bir çubuk
        var uy = ty + titleH;
        foreach (var w in usage)
        {
            var line = new FormattedText(UsageLimits.Line(w, DateTime.Now), CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, Ui, 9.5, B(secondary), dpi);
            const double barW = 34;
            var bar = new Rect(cardX + cardW - padX - barW, uy + usageH / 2 - 2, barW, 4);
            dc.DrawRoundedRectangle(B(secondary, 0.25), null, bar, 2, 2);
            dc.DrawRoundedRectangle(B(UsageColor(w.Percent, accent)), null, new Rect(bar.X, bar.Y, barW * w.Percent / 100.0, 4), 2, 2);
            dc.DrawText(line, new Point(tx, uy + (usageH - line.Height) / 2));
            uy += usageH;
        }

        var scale = _drawScale;
        var hover = Mouse.GetPosition(this);
        var time = Seconds(DateTime.Now);
        var y = uy + 3;
        if (rows.Count == 0)
        {
            // Hiç sohbet yok: boş liste yerine ne olacağını söyle
            var none = new FormattedText(L("Şu an sohbet yok", "No chats right now"), CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, UiSemi, 10.5, B(primary), dpi);
            dc.DrawText(none, new Point(tx, y + 1));
            var hint = new FormattedText(L("Bir sohbet çalışınca, seni bekleyince ya da bitince burada görünür.", "Chats show up here when they work, need you or finish."),
                CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, Ui, 9.5, B(secondary), dpi)
            {
                MaxTextWidth = cardW - 2 * padX, MaxLineCount = 2, Trimming = TextTrimming.CharacterEllipsis,
            };
            dc.DrawText(hint, new Point(tx, y + 1 + none.Height));
        }
        if (above > 0)
        {
            var up = new FormattedText("▲ " + L($"{above} sohbet daha · kaydır", $"{above} more · scroll"), CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, Ui, 9.5, B(secondary), dpi);
            dc.DrawText(up, new Point(tx, y));
            y += moreH;
        }
        for (var i = 0; i < shown.Count; i++)
        {
            var row = shown[i];
            var rr = new Rect(cardX + 4, y, cardW - 8, ChatRowH);
            var screen = new Rect(rr.X * scale, rr.Y * scale, rr.Width * scale, rr.Height * scale);
            ChatRowRects.Add((start + i, screen));   // listedeki gerçek sırası (tıklama için)
            var aiColor = C(Themes.Shared.Theme(row.Source).Color);
            var tone = ToneColor(row.Tone, aiColor, secondary);
            var seen = row.Tone == "seen";
            var hovered = screen.Contains(hover);
            // Renk kodu: turuncu seni bekliyor, AI rengi çalışıyor (üstünden ışık geçer), yeşil yeni bitti, kırmızı hata, gri bakılmış
            var box = new Rect(rr.X, rr.Y + 1, rr.Width, rr.Height - 2);
            dc.DrawRoundedRectangle(B(tone, (seen ? 0.07 : 0.15) + (hovered ? 0.14 : 0)), null, box, 6, 6);
            if (row.Tone == "working")
            {
                var phase = time * 0.55 % 1;
                var bandW = box.Width * 0.45;
                var bx = box.X + (phase * 1.45 - 0.45) * box.Width;
                var sweep = new LinearGradientBrush { MappingMode = BrushMappingMode.Absolute, StartPoint = new Point(bx, 0), EndPoint = new Point(bx + bandW, 0) };
                sweep.GradientStops.Add(new GradientStop(Color.FromArgb(0, tone.R, tone.G, tone.B), 0));
                sweep.GradientStops.Add(new GradientStop(Color.FromArgb(0x66, tone.R, tone.G, tone.B), 0.5));
                sweep.GradientStops.Add(new GradientStop(Color.FromArgb(0, tone.R, tone.G, tone.B), 1));
                dc.PushClip(new RectangleGeometry(box, 6, 6));
                dc.DrawRectangle(sweep, null, new Rect(bx, box.Y, bandW, box.Height));
                dc.Pop();
            }
            else if (row.Tone == "waiting")
                dc.DrawRoundedRectangle(null, new Pen(B(tone, 0.35 + 0.35 * (0.5 + 0.5 * Math.Sin(time * 4))), 1), box, 6, 6);
            var mid = y + ChatRowH / 2;
            // Hangi AI: solda ince şerit (Claude turuncu, GPT mavi)
            dc.DrawRoundedRectangle(B(aiColor), null, new Rect(tx - 1, mid - 6, 3, 12), 1.5, 1.5);
            DrawChatStateIcon(dc, row.State, aiColor, new Point(tx + 10, mid), time, dpi);
            // Sağda: durum ve süre (durumun renginde) ve okunmamış noktası (bildirim gelmiş ama bakılmamış)
            var right = cardX + cardW - padX;
            if (row.Unread) dc.DrawEllipse(B(Unread), null, new Point(right - 3, mid), 3, 3);
            var timeText = new FormattedText(row.Label, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, seen ? Ui : UiSemi, 9.5, B(seen ? secondary : tone), dpi);
            var timeX = right - (row.Unread ? 10 : 0) - timeText.Width;
            dc.DrawText(timeText, new Point(timeX, mid - timeText.Height / 2));
            var name = new FormattedText(row.Title, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, row.Unread ? UiBoldText : UiSemi, 10.5, B(seen ? secondary : primary), dpi)
            {
                MaxTextWidth = Math.Max(20, timeX - 6 - (tx + 19)),
                MaxLineCount = 1,
                Trimming = TextTrimming.CharacterEllipsis,
            };
            dc.DrawText(name, new Point(tx + 19, mid - name.Height / 2));
            y += ChatRowH;
        }
        if (more > 0)
        {
            var m = new FormattedText("▼ " + L($"{more} sohbet daha · kaydır", $"{more} more · scroll"), CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, Ui, 9.5, B(secondary), dpi);
            dc.DrawText(m, new Point(tx, y));
        }
        return full;
    }

    private static readonly Color Unread = Color.FromRgb(0x0A, 0x84, 0xFF);

    /// <summary>Satırın renk kodu (Mac'te ChatListBubble.toneColor, aynı renkler)</summary>
    private static Color ToneColor(string tone, Color ai, Color gray) => tone switch
    {
        "waiting" => Color.FromRgb(0xF5, 0x8C, 0x1A),
        "working" => ai,
        "error" => Color.FromRgb(0xE6, 0x4D, 0x4D),
        "fresh" => Color.FromRgb(0x33, 0xB8, 0x66),
        _ => gray,
    };
    private static readonly Typeface UiBoldText = new(new FontFamily("Segoe UI Variable Text, Segoe UI"), FontStyles.Normal, FontWeights.Bold, FontStretches.Normal);

    /// <summary>
    /// Sohbetin durumu tek bakışta (Mac'te ChatStateIcon): dönen halka (çalışıyor, AI renginde), turuncu ! (seni bekliyor),
    /// yeşil ✓ (bitti), kırmızı ✕ (hata).
    /// </summary>
    private static void DrawChatStateIcon(DrawingContext dc, RobotState state, Color ai, Point c, double time, double dpi)
    {
        const double r = 5;
        if (state == RobotState.Waiting)
        {
            dc.DrawEllipse(B(Color.FromRgb(0xF5, 0x8C, 0x1A)), null, c, r, r);
            var bang = new FormattedText("!", CultureInfo.InvariantCulture, FlowDirection.LeftToRight, UiBoldText, 8.5, Brushes.White, dpi);
            dc.DrawText(bang, new Point(c.X - bang.Width / 2, c.Y - bang.Height / 2));
        }
        else if (state.IsWorking())
        {
            dc.DrawEllipse(null, new Pen(B(ai, 0.25), 2), c, r - 1, r - 1);
            var a0 = time * 2 * Math.PI;
            var a1 = a0 + 0.3 * 2 * Math.PI;
            var g = new StreamGeometry();
            using (var ctx = g.Open())
            {
                ctx.BeginFigure(new Point(c.X + (r - 1) * Math.Sin(a0), c.Y - (r - 1) * Math.Cos(a0)), false, false);
                ctx.ArcTo(new Point(c.X + (r - 1) * Math.Sin(a1), c.Y - (r - 1) * Math.Cos(a1)), new Size(r - 1, r - 1), 0, false, SweepDirection.Clockwise, true, false);
            }
            dc.DrawGeometry(null, new Pen(B(ai), 2) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round }, g);
        }
        else
        {
            var error = state == RobotState.Error;
            dc.DrawEllipse(B(error ? Color.FromRgb(0xE6, 0x4D, 0x4D) : Color.FromRgb(0x33, 0xB8, 0x66)), null, c, r, r);
            var pen = new Pen(Brushes.White, 1.5) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round, LineJoin = PenLineJoin.Round };
            if (error)
            {
                dc.DrawLine(pen, new Point(c.X - 2, c.Y - 2), new Point(c.X + 2, c.Y + 2));
                dc.DrawLine(pen, new Point(c.X + 2, c.Y - 2), new Point(c.X - 2, c.Y + 2));
            }
            else
            {
                var g = new StreamGeometry();
                using (var ctx = g.Open())
                {
                    ctx.BeginFigure(new Point(c.X - 2.3, c.Y + 0.2), false, false);
                    ctx.LineTo(new Point(c.X - 0.6, c.Y + 1.9), true, true);
                    ctx.LineTo(new Point(c.X + 2.4, c.Y - 1.8), true, true);
                }
                dc.DrawGeometry(null, pen, g);
            }
        }
    }

    // MARK: Onay düğmeleri

    private const double ButtonRowH = 22, ButtonGap = 6;
    private static readonly Color Allow = Color.FromRgb(0x23, 0x9B, 0x56);
    private static readonly Color Deny = Color.FromRgb(0xE0, 0x4F, 0x4F);
    private static readonly Typeface Mono = new(new FontFamily("Cascadia Mono, Consolas"), FontStyles.Normal, FontWeights.Normal, FontStretches.Normal);

    /// <summary>
    /// Onay balonu (Mac'te ApprovalBubble): "‘shop’ seni bekliyor", "Bash kullanmak istiyor", kod kutusunda komut
    /// (en fazla iki satır) ve eşit genişlikte büyük düğmeler: İzin ver (AI renginde) · Hep izin ver · Reddet.
    /// </summary>
    private Rect DrawApprovalBubble(DrawingContext dc, RobotModel model, ApprovalPrompt approval, ApprovalCard info,
                                    bool alignLeft, bool below, double headY)
    {
        var dpi = VisualTreeHelper.GetDpi(this).PixelsPerDip;
        var dark = Dark;
        var fill = dark ? Color.FromRgb(0x2B, 0x2A, 0x33) : Color.FromRgb(0xFB, 0xFA, 0xF8);
        var primary = dark ? Colors.White : Color.FromRgb(0x1E, 0x1C, 0x26);
        var color = C(model.Theme.Color);
        const double padX = 12, padY = 8, titleH = 15, actionH = 14, buttonH = 23, gap = 6;
        var cardW = W - 2 * M;
        var innerW = cardW - 2 * padX;

        var title = new FormattedText(info.Title, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, UiSemi, 11.5, B(primary), dpi)
            { MaxTextWidth = innerW - 12, MaxLineCount = 1, Trimming = TextTrimming.CharacterEllipsis };
        var action = new FormattedText(info.Action, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, UiSemi, 10.5, B(primary, 0.92), dpi)
            { MaxTextWidth = innerW - 12, MaxLineCount = 1, Trimming = TextTrimming.CharacterEllipsis };
        FormattedText? code = null;
        if (info.Code is { } c)
            code = new FormattedText(c, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, Mono, 9.5, B(primary), dpi)
                { MaxTextWidth = innerW - 14, MaxLineCount = 2, Trimming = TextTrimming.CharacterEllipsis };
        var codeH = code != null ? Math.Ceiling(code.Height) + 10 : 0;
        var cardH = padY + titleH + actionH + (code != null ? 5 + codeH : 0) + gap + 1 + buttonH + padY;

        var cardX = alignLeft ? M : W - M - cardW;
        var cardY = below ? headY + BelowTip + TailH : Math.Max(2, headY - Gap - TailH - cardH);
        var full = DrawCard(dc, new Rect(cardX, cardY, cardW, cardH), alignLeft, below, fill, color);

        var tx = cardX + padX;
        var y = cardY + padY;
        dc.DrawEllipse(B(color), null, new Point(tx + 4, y + titleH / 2), 4, 4);
        dc.DrawText(title, new Point(tx + 13, y + (titleH - title.Height) / 2));
        y += titleH;
        dc.DrawText(action, new Point(tx + 13, y + (actionH - action.Height) / 2));
        y += actionH;
        if (code != null)
        {
            y += 5;
            var box = new Rect(tx, y, innerW, codeH);
            dc.DrawRoundedRectangle(B(dark ? Colors.White : Colors.Black, dark ? 0.07 : 0.05), null, box, 6, 6);
            dc.DrawText(code, new Point(tx + 7, y + 5));
            y += codeH;
        }
        y += gap + 1;

        // Düğmeler: eşit genişlik; İzin ver AI renginde, diğerleri sade
        ButtonRects.Clear();
        var choices = new List<(ApprovalChoice Choice, string Label)>();
        if (approval.CanAllow) choices.Add((ApprovalChoice.Allow, L("İzin ver", "Allow")));
        if (approval.CanAllow && approval.HasAlways) choices.Add((ApprovalChoice.Always, L("Hep izin ver", "Always")));
        choices.Add((ApprovalChoice.Deny, L("Reddet", "Deny")));
        var bw = (innerW - (choices.Count - 1) * gap) / choices.Count;
        var scale = _avatar.PixelScale / VisualTreeHelper.GetDpi(this).DpiScaleX;
        var hover = Mouse.GetPosition(this);
        var allowFill = C(model.Theme.Color.Mix(Rgb.White, 0.12));
        var allowText = Luma(allowFill) > 150 ? Color.FromRgb(0x1E, 0x1C, 0x26) : Colors.White;
        var neutral = dark ? Color.FromArgb(0x24, 0xFF, 0xFF, 0xFF) : Color.FromArgb(0x14, 0, 0, 0);
        for (var i = 0; i < choices.Count; i++)
        {
            var (choice, label) = choices[i];
            var r = new Rect(tx + i * (bw + gap), y, bw, buttonH);
            var screenRect = new Rect(r.X * scale, r.Y * scale, r.Width * scale, r.Height * scale);
            ButtonRects[choice] = screenRect;
            var over = screenRect.Contains(hover);
            var isAllow = choice == ApprovalChoice.Allow;
            var bg = isAllow ? allowFill : neutral;
            dc.DrawRoundedRectangle(new SolidColorBrush(bg) { Opacity = over ? 0.8 : 1 }, null, r, 7, 7);
            var text = new FormattedText(label, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, UiSemi, 11,
                B(isAllow ? allowText : choice == ApprovalChoice.Deny ? primary : color), dpi)
                { MaxTextWidth = bw - 6, MaxLineCount = 1, Trimming = TextTrimming.CharacterEllipsis };
            dc.DrawText(text, new Point(r.X + (r.Width - text.Width) / 2, r.Y + (r.Height - text.Height) / 2));
        }
        return full;
    }

    private static double Luma(Color c) => 0.299 * c.R + 0.587 * c.G + 0.114 * c.B;

    /// <summary>Düğmelerin pencere içindeki yeri (DIP) — tıklama için</summary>
    public Dictionary<ApprovalChoice, Rect> ButtonRects { get; } = new();

    public ApprovalChoice? ButtonAt(Point p)
    {
        foreach (var (choice, r) in ButtonRects)
            if (r.Contains(p)) return choice;
        return null;
    }

    private sealed record ButtonSpec(ApprovalChoice Choice, string Label, double W);

    private static List<ButtonSpec> ApprovalButtons(ApprovalPrompt approval, double dpi)
    {
        // "İzin ver" sadece tamamı balonda okunabilen kısa kabuk komutunda; gerisi balondan sadece reddedilir
        var list = new List<(ApprovalChoice, string)>();
        if (approval.CanAllow) list.Add((ApprovalChoice.Allow, L("İzin ver", "Allow")));
        if (approval.CanAllow && approval.HasAlways) list.Add((ApprovalChoice.Always, L("Hep izin ver", "Always")));
        list.Add((ApprovalChoice.Deny, L("Reddet", "Deny")));
        return list.Select(x =>
        {
            var w = new FormattedText(x.Item2, CultureInfo.CurrentUICulture, FlowDirection.LeftToRight, UiSemi, 10.5, Brushes.Black, dpi).Width;
            return new ButtonSpec(x.Item1, x.Item2, Math.Ceiling(w) + 22);
        }).ToList();
    }

    // MARK: Kafa

    private void DrawHead(DrawingContext dc, RobotModel model, double time, double look)
    {
        var state = model.State;
        var mood = model.Mood;
        var baseColor = model.Theme.Color;
        var eyeColor = C(baseColor.Mix(Rgb.White, 0.18));
        var accent = C(baseColor.Mix(Rgb.White, 0.55));

        // Yüz değişince (ör. düşünüyor → bitti) 0,35 sn'de yumuşak geçiş
        var blend = IdleMotion.Smooth((time - Seconds(model.VisualChangedAt == DateTime.MinValue ? Epoch : model.VisualChangedAt)) / 0.35);
        // Dinginlik (sakin çizim ya da "hareketi azalt"): süzülme ve sallanma durur, duruş (uyurken eğik baş) kalır
        var still = _avatar.Stillness;
        var idle = state == RobotState.Idle && mood == null && still <= 0 ? IdleMotion.At(time) : default;
        var hop = HopHeight(model, time) * (1 - still);
        var flt = Mix(Mix(FloatOffset(model.PreviousState, model.PreviousMood, time), FloatOffset(state, mood, time), blend), FloatOffset(state, mood, 0), still);
        var shake = (ShakeOffset(model, time) + NudgeOffset(model, time)) * (1 - still) + idle.Dx;
        var lift = hop - flt + idle.Lift;
        var tilt = Mix(Mix(HeadTilt(model.PreviousState, model.PreviousMood, time), HeadTilt(state, mood, time), blend), HeadTilt(state, mood, 0), still) + idle.Tilt;

        // Gözde simge: ? soru, ! onay bekliyor, ✓ yeni bitti, % kota azaldı
        var glyph = model.EyeGlyph(DateTime.Now);
        var prevGlyph = model.PreviousState == RobotState.Waiting ? '!' : '\0';

        // Hiçbir sohbet çalışmıyorken ve son iş biteli 20 sn olunca imlece bak; üstüne gelince gözlerini kısıp gülümse
        var dt = Math.Clamp(time - _lastFaceTime, 0, 0.1);
        _lastFaceTime = time;
        double lookU = look / 2.5, lookV = 0, hoverTarget = 0;
        if (_avatar.GazeAllowed && state is RobotState.Idle or RobotState.Done or RobotState.Error && mood is null)
        {
            var c = Native.Cursor();
            var px = _avatar.PixelScale;
            double cdx = c.X - _avatar.HeadX, cdy = c.Y - _avatar.HeadY;
            var dist = Math.Sqrt(cdx * cdx + cdy * cdy);
            if (dist < 900 * px)
            {
                lookU = Math.Clamp(cdx / (220 * px), -1, 1) * 1.6;
                lookV = Math.Clamp(cdy / (220 * px), -1, 1) * 0.9;
            }
            if (dist < _avatar.HeadPx * 0.45) hoverTarget = 1;
        }
        _hover += (hoverTarget - _hover) * Math.Min(1, dt * 8);
        var winter = WinterActive;
        // Efektler (kar, güneş, kalpler…): görünürlüğüyle; robot ses çıkaran bir an yaşayınca canlanır
        // Otomatikte gösterilen sohbetin konusuna göre; efekt değişince eskisi söner, yenisi belirir
        var chat = model.BestSessionId is { } sid ? model.Source + "/" + sid : null;
        var layers = Effects.Layers(DateTime.Now, state.IsWorking(), chat);
        var snow = layers.Where(l => l.Id == "winter").Sum(l => l.Alpha);
        var effects = layers.Where(l => l.Id != "winter").ToList();
        var energy = effects.Count == 0 ? 0 : Effects.Energy(DateTime.Now, state.IsWorking());
        var face = new FaceCtx(state, mood, model.PreviousState, model.PreviousMood, blend, idle, glyph, prevGlyph, lookU, lookV, _hover, winter);

        // Gölge
        dc.DrawEllipse(B(Colors.Black, 0.14), null, new Point(50, 96), Math.Max(24, 58 - lift * 1.5) / 2, 3);
        foreach (var fx in effects.Where(l => Effects.IsBackground(l.Id)))
        {
            dc.PushOpacity(Math.Clamp(fx.Alpha, 0, 1));
            DrawEffect(dc, fx.Id, time, energy);
            dc.Pop();
        }
        // Kullanım sınırları: ayaklarının dibinde iki küçük halka (solda oturum, sağda hafta)
        foreach (var w in _avatar.Usage)
        {
            var center = new Point(w.Kind == "five_hour" ? 14 : 86, 94);
            DrawRing(dc, center, 5.5, w.Percent / 100.0, UsageColor(w.Percent, baseColor.Mix(Rgb.White, 0.2)));
        }
        // Gardırop: yanındaki parça (kaktüs, kahve…) kafayla birlikte sallanmaz
        DrawOutfit(dc, _avatar.Outfit.Where(i => i.Slot == "side"), baseColor, _avatar.Stillness >= 0.999 ? 0.3 : time);

        dc.PushTransform(new TranslateTransform(shake, -lift));

        if (model.QuotaLeft is { } left) DrawQuota(dc, left, C(baseColor.Mix(Rgb.White, 0.25)));

        dc.PushTransform(new RotateTransform(tilt, 50, 90));
        var skin = Skins.Image(model.Source, state);
        if (skin != null)
            dc.DrawImage(skin, FitRect(skin, new Rect(2, 3, 96, 90)));
        else
            DrawFace(dc, time, eyeColor, face, C(baseColor));
        // Bu AI'ın diğer sohbetleri: ekranın altında AI renginde küçük ışıklar (bekleyen hızlı yanıp söner)
        if (skin == null) DrawExtraLights(dc, _avatar.Extras, time, (DateTime.Now - _avatar.ExtrasPoppedAt).TotalSeconds, C(baseColor));

        dc.Pop();

        if (state is RobotState.Thinking or RobotState.Delegating or RobotState.Reading or RobotState.Searching)
            DrawWaves(dc, time, C(baseColor.Mix(Rgb.White, 0.08)));   // yayılan çizgiler AI'ın renginde (Claude turuncu, GPT mavi)
        dc.Pop();

        var celebrating = model.CelebrateStart is { } cs && Seconds(DateTime.Now) - Seconds(cs) is >= 0 and <= 1.6;
        if (celebrating || state == RobotState.Editing || mood is Mood.Party or Mood.Proud)
        {
            dc.PushTransform(new TranslateTransform(0, -lift));
            DrawSparkles(dc, time, accent, state == RobotState.Editing ? 40 : 50);
            dc.Pop();
        }
        if (state == RobotState.Sleeping) DrawZzz(dc, time);

        if (snow > 0)
        {
            dc.PushOpacity(snow);
            DrawSnow(dc, time);
            dc.Pop();
        }
        foreach (var fx in effects.Where(l => !Effects.IsBackground(l.Id)))
        {
            dc.PushOpacity(Math.Clamp(fx.Alpha, 0, 1));
            DrawEffect(dc, fx.Id, time, energy);
            dc.Pop();
        }

        if (IsNudging(model, time))
        {
            dc.PushTransform(new TranslateTransform(shake, -lift));
            var s = 1 + 0.12 * Math.Sin(time * 6);
            dc.DrawEllipse(B(Orange), null, new Point(12, 16), 8.5 * s, 8.5 * s);
            var bang = Txt("!", UiBold, 11, Colors.White);
            dc.DrawText(bang, new Point(12 - bang.Width / 2, 16 - bang.Height / 2));
            dc.Pop();
        }
    }

    private static Rect FitRect(ImageSource img, Rect box)
    {
        var r = Math.Min(box.Width / img.Width, box.Height / img.Height);
        var w = img.Width * r;
        var h = img.Height * r;
        return new Rect(box.X + (box.Width - w) / 2, box.Y + (box.Height - h) / 2, w, h);
    }

    private FormattedText Txt(string s, Typeface face, double size, Color color) =>
        new(s, CultureInfo.InvariantCulture, FlowDirection.LeftToRight, face, size, B(color), VisualTreeHelper.GetDpi(this).PixelsPerDip);

    private static double Mix(double a, double b, double t) => a + (b - a) * t;

    /// <summary>Yüzü çizmek için gereken her şey (durum, geçiş, boştaki hareket, göz simgesi, imlece bakış, kostüm)</summary>
    private readonly record struct FaceCtx(
        RobotState State, Mood? Mood, RobotState PrevState, Mood? PrevMood, double Blend, IdleMotion Idle,
        char Glyph, char PrevGlyph, double LookU, double LookV, double Hover, bool Winter);

    private void DrawFace(DrawingContext dc, double time, Color eyeColor, FaceCtx f, Color theme)
    {
        DrawShell(dc);
        DrawEyes(dc, time, eyeColor, f);
        DrawGlass(dc);
        var themeRgb = new Rgb(theme.R, theme.G, theme.B);
        var worn = _avatar.Outfit;
        var hasHat = worn.Any(i => i.Slot == "head");
        // Parça hareketleri: robot dinginken (sakin çizim, "hareketi azalt") durur
        var itemTime = _avatar.Stillness >= 0.999 ? 0.3 : time;
        DrawOutfit(dc, worn.Where(i => i.Slot is "neck" or "face" or "eyes"), themeRgb, itemTime);

        // Baş parçası (kışın şapka takılı değilse bere); alındaki sağlık ışığı her zaman üstte görünür:
        // şapkalarda ışığın yeri, ışığın halkasıyla birebir aynı delik (DrawOutfit kesiyor)
        if (hasHat) DrawOutfit(dc, worn.Where(i => i.Slot == "head"), themeRgb, itemTime);
        else if (f.Winter && Outfits.Find("beanie") is { } beanie) DrawOutfit(dc, new[] { beanie }, themeRgb, itemTime);
        var (led, op) = _avatar.Health switch
        {
            Health.Update => (C(1.0, 0.6, 0.2), 0.6 + 0.4 * Math.Sin(time * 3)),
            Health.Broken => (C(0.97, 0.3, 0.3), Math.Sin(time * 6) > 0 ? 1.0 : 0.3),
            _ => (C(0.2, 0.83, 0.47), f.State == RobotState.Sleeping ? 0.45 : 0.85 + 0.15 * Math.Sin(time * 2)),
        };
        dc.DrawEllipse(B(led, 0.3 * op), null, new Point(50, 22.5), 5.5, 5.5);
        dc.DrawEllipse(B(led, op), null, new Point(50, 22.5), 2.5, 2.5);
    }

    // MARK: Kabuk ve vizör (hacimli: parlama, kenar ışığı, cam yansıması; Mac'te RobotShell/VisorGlass)

    private static readonly Brush ShellFill = Frozen(new LinearGradientBrush(new GradientStopCollection
    {
        new(C(0.992, 0.984, 0.969), 0), new(C(0.925, 0.906, 0.949), 0.55), new(C(0.812, 0.78, 0.886), 1),
    }, new Point(0, 15), new Point(0, 85)) { MappingMode = BrushMappingMode.Absolute });
    private static readonly Brush ShellGloss = Frozen(new RadialGradientBrush(new GradientStopCollection
    {
        new(Color.FromArgb(0xE6, 0xFF, 0xFF, 0xFF), 0), new(Color.FromArgb(0, 0xFF, 0xFF, 0xFF), 1),
    }) { MappingMode = BrushMappingMode.Absolute, Center = new Point(34, 24), GradientOrigin = new Point(34, 24), RadiusX = 34, RadiusY = 34 });
    private static readonly Brush VisorFill = Frozen(new LinearGradientBrush(new GradientStopCollection
    {
        new(C(0.043, 0.035, 0.086), 0), new(C(0.114, 0.098, 0.196), 0.25), new(C(0.071, 0.059, 0.133), 1),
    }, new Point(0, 30), new Point(0, 74)) { MappingMode = BrushMappingMode.Absolute });
    private static readonly Brush VisorLip = Frozen(new LinearGradientBrush(C(0.725, 0.694, 0.816), Colors.White, new Point(0, 29), new Point(0, 75)) { MappingMode = BrushMappingMode.Absolute });
    private static Brush BoltFill(double cx) => new RadialGradientBrush(C(0.945, 0.929, 0.973), C(0.584, 0.549, 0.706))
        { MappingMode = BrushMappingMode.Absolute, Center = new Point(cx - 2, 47), GradientOrigin = new Point(cx - 2, 47), RadiusX = 8, RadiusY = 8 };
    private static readonly Brush BoltLeft = Frozen(BoltFill(6)), BoltRight = Frozen(BoltFill(94));
    private static readonly Pen ShellRim = Frozen(new Pen(B(Colors.White, 0.95), 1.6) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round });
    private static readonly Pen ShellShade = Frozen(new Pen(B(C(0.557, 0.518, 0.698), 0.35), 2));
    private static readonly Pen ShellEdge = Frozen(new Pen(B(C(0.655, 0.624, 0.769), 0.5), 1));
    private static readonly Geometry RimPath = Frozen(Geometry.Parse("M 17,24 C 22,18 30,16.5 40,16.5 L 60,16.5"));
    private static readonly Geometry ShadePath = Frozen(Geometry.Parse("M 12,68 C 14,78 22,83.5 31,83.5 L 69,83.5 C 78,83.5 86,78 88,68"));
    private static readonly Geometry GlassBand = Frozen(Geometry.Parse("M 22,33 L 44,33 L 30,71 L 20,71 C 17,66 16,60 16,52 L 16,46 C 16,39 18,35 22,33 Z"));
    private static readonly Geometry GlassTop = Frozen(Geometry.Parse("M 25,33.5 C 38,31.5 62,31.5 75,33.5"));
    private static readonly Pen GlassTopPen = Frozen(new Pen(B(Colors.White, 0.22), 1.6) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round });

    /// <summary>Kulak cıvataları, kabuk (parlama, üst kenar ışığı, alt gölge) ve çerçeveli vizör</summary>
    internal static void DrawShell(DrawingContext dc)
    {
        dc.DrawEllipse(BoltLeft, null, new Point(6, 50), 6.2, 6.2);
        dc.DrawEllipse(BoltRight, null, new Point(94, 50), 6.2, 6.2);
        dc.DrawEllipse(B(Colors.White, 0.8), null, new Point(4.6, 48), 1.5, 1.5);
        dc.DrawEllipse(B(Colors.White, 0.8), null, new Point(92.6, 48), 1.5, 1.5);
        var shell = new Rect(7, 15, 86, 70);
        dc.DrawRoundedRectangle(ShellFill, null, shell, 24, 24);
        dc.DrawRoundedRectangle(ShellGloss, null, shell, 24, 24);
        dc.DrawGeometry(null, ShellRim, RimPath);
        dc.DrawGeometry(null, ShellShade, ShadePath);
        dc.DrawRoundedRectangle(null, ShellEdge, new Rect(7.5, 15.5, 85, 69), 23.5, 23.5);
        dc.DrawRoundedRectangle(VisorLip, null, new Rect(14, 29, 72, 46), 19, 19);
        dc.DrawRoundedRectangle(VisorFill, null, new Rect(15, 30, 70, 44), 18, 18);
    }

    /// <summary>Vizör camı: gözlerin üstünde hafif çapraz yansıma ve üst parlama</summary>
    internal static void DrawGlass(DrawingContext dc)
    {
        dc.DrawGeometry(B(Colors.White, 0.06), null, GlassBand);
        dc.DrawGeometry(null, GlassTopPen, GlassTop);
    }

    // MARK: Gardırop

    private static readonly Dictionary<string, Geometry> OutfitPaths = new();

    /// <summary>Gardırop parçalarını çizer (100×100 kafa alanı; Mac'te OutfitView, aynı veri: assets/outfits.json)</summary>
    internal static void DrawOutfit(DrawingContext dc, IEnumerable<OutfitItem> items, Rgb theme, double time = 0.3)
    {
        Color Tone(string token)
        {
            var (c, a) = Outfits.Color(token, theme);
            return Color.FromArgb((byte)Math.Round(a * 255), c.R, c.G, c.B);
        }
        Brush Paint(OutfitPaint p)
        {
            if (p.Color is { } solid) return new SolidColorBrush(Tone(solid));
            var stops = new GradientStopCollection(p.Stops.Select(s => new GradientStop(Tone(s.Color), s.Offset)));
            if (p.Linear is { Length: 4 } l)
                return new LinearGradientBrush(stops, new Point(l[0], l[1]), new Point(l[2], l[3])) { MappingMode = BrushMappingMode.Absolute };
            if (p.Radial is { Length: 3 } r)
                return new RadialGradientBrush(stops)
                {
                    MappingMode = BrushMappingMode.Absolute, Center = new Point(r[0], r[1]), GradientOrigin = new Point(r[0], r[1]),
                    RadiusX = r[2], RadiusY = r[2],
                };
            return Brushes.Transparent;
        }
        foreach (var item in items)
        {
            // Baş parçalarında alındaki ışığın yeri boş kalır: delik ışığın halkasıyla birebir aynı (Outfits.LedHole)
            var holed = item.Slot == "head";
            if (holed) dc.PushClip(LedHoleClip);
            foreach (var s in item.Shapes)
            {
                var fill = s.Fill is { } f ? Paint(f) : null;
                var pen = s.Stroke is { } st
                    ? new Pen(Paint(st), s.Width) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round, LineJoin = PenLineJoin.Round }
                    : null;
                // Hareket: ponpon sallanır, buhar yükselir, yıldız parlar… (pivot etrafında)
                var moved = false;
                if (s.Anim is { } anim)
                {
                    var m = anim.At(time);
                    if (m.Opacity <= 0.01) continue;
                    var px = anim.Pivot is { Length: 2 } pv ? pv[0] : 50;
                    var py = anim.Pivot is { Length: 2 } pv2 ? pv2[1] : 50;
                    var tg = new TransformGroup();
                    tg.Children.Add(new ScaleTransform(m.Scale, m.Scale, px, py));
                    tg.Children.Add(new RotateTransform(m.Rotate, px, py));
                    tg.Children.Add(new TranslateTransform(m.Dx, m.Dy));
                    dc.PushTransform(tg);
                    dc.PushOpacity(m.Opacity);
                    moved = true;
                }
                if (s.Path is { } d)
                {
                    if (!OutfitPaths.TryGetValue(d, out var g))
                    {
                        try { g = Frozen(Geometry.Parse(d)); } catch { g = Geometry.Empty; }
                        OutfitPaths[d] = g;
                    }
                    dc.DrawGeometry(fill, pen, g);
                }
                else if (s.Ellipse is { Length: 4 } e)
                    dc.DrawEllipse(fill, pen, new Point(e[0], e[1]), e[2], e[3]);
                else if (s.Rect is { Length: 5 } r)
                    dc.DrawRoundedRectangle(fill, pen, new Rect(r[0], r[1], r[2], r[3]), r[4], r[4]);
                if (moved)
                {
                    dc.Pop();
                    dc.Pop();
                }
            }
            if (holed) dc.Pop();
        }
    }

    /// <summary>Şapka çizilirken ışığın olduğu daire dışında her yer (ışığın halkasıyla aynı ölçü)</summary>
    private static readonly Geometry LedHoleClip = Frozen(new CombinedGeometry(GeometryCombineMode.Exclude,
        new RectangleGeometry(new Rect(-80, -80, 260, 260)),
        new EllipseGeometry(new Point(Outfits.LedHole.X, Outfits.LedHole.Y), Outfits.LedHole.R, Outfits.LedHole.R)));

    // MARK: Efektler (Mac'te EffectView.swift, aynı şekiller; kafa alanında, -20…120 × -25…125)

    /// <summary>Robotun penceresi kafanın her yanında ancak ~14 nokta yer bırakıyor: efektler -12…112 içinde kalır,
    /// kenarlara yaklaşınca yumuşakça söner (sert kesik görünmesin)</summary>
    private static double Edge(double x, double y)
    {
        static double C(double v) => Math.Clamp(v, 0, 1);
        return C((x + 12) / 10) * C((112 - x) / 10) * C((y + 12) / 10) * C((112 - y) / 16);
    }

    private static Pen RoundPen(Color c, double a, double w) =>
        new(B(c, Math.Clamp(a, 0, 1)), w) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round, LineJoin = PenLineJoin.Round };

    private static StreamGeometry Poly(IEnumerable<Point> points)
    {
        var g = new StreamGeometry();
        using (var ctx = g.Open())
        {
            var first = true;
            foreach (var p in points)
            {
                if (first) { ctx.BeginFigure(p, false, false); first = false; }
                else ctx.LineTo(p, true, true);
            }
        }
        g.Freeze();
        return g;
    }

    internal static void DrawEffect(DrawingContext dc, string id, double t, double e)
    {
        const double Tau = Math.PI * 2;
        switch (id)
        {
            case "sun":
            {
                double cx = 50, cy = 48, r = 50 + 6 * e;
                var glow = new RadialGradientBrush
                {
                    MappingMode = BrushMappingMode.Absolute, Center = new Point(cx, cy), GradientOrigin = new Point(cx, cy), RadiusX = r, RadiusY = r,
                };
                glow.GradientStops.Add(new GradientStop(Color.FromArgb((byte)(255 * Math.Min(1, 0.42 + 0.3 * e)), 255, 219, 89), 30 / r));
                glow.GradientStops.Add(new GradientStop(Color.FromArgb(0, 255, 191, 76), 1));
                dc.DrawEllipse(glow, null, new Point(cx, cy), r, r);
                for (var i = 0; i < 12; i++)
                {
                    var a = t * 0.25 % Tau + i * Tau / 12;
                    double r1 = 44, r2 = 50 + 5 * e + 2 * Math.Sin(t * 2 % Tau + i);
                    dc.DrawLine(RoundPen(C(1, 0.8, 0.3), 0.45 + 0.35 * e, i % 2 == 1 ? 2 : 3),
                        new Point(cx + Math.Cos(a) * r1, cy + Math.Sin(a) * r1), new Point(cx + Math.Cos(a) * r2, cy + Math.Sin(a) * r2));
                }
                break;
            }
            case "rainbow":
            {
                (double R, double G, double B)[] cols = { (1, 0.35, 0.35), (1, 0.62, 0.25), (1, 0.88, 0.3), (0.4, 0.85, 0.45), (0.35, 0.65, 1), (0.65, 0.45, 1) };
                for (var i = 0; i < cols.Length; i++)
                {
                    var r = 58 - i * 3.2 + 2 * e;
                    var arc = Poly(Enumerable.Range(0, 33).Select(s =>
                    {
                        var a = Math.PI * (1.04 + 0.92 * s / 32.0);
                        return new Point(50 + Math.Cos(a) * r, 64 + Math.Sin(a) * r);
                    }));
                    var k = cols[i];
                    dc.DrawGeometry(null, RoundPen(C(k.R, k.G, k.B), (0.5 + 0.35 * e) * (0.85 + 0.15 * Math.Sin(t * 2 % Tau + i)), 3.2), arc);
                }
                break;
            }
            case "aurora":
            {
                // Kafanın üstünde kavis yapan ışık şeritleri; uçlarda saydamlaşır
                (double R, double G, double B)[] cols = { (0.3, 1, 0.6), (0.3, 0.85, 1), (0.75, 0.45, 1) };
                for (var k = 0; k < 3; k++)
                {
                    var kk = k;
                    var band = Poly(Enumerable.Range(0, 31).Select(j =>
                    {
                        var x = -10.0 + j * 4;
                        return new Point(x, 6 + kk * 6 + 0.0045 * (x - 50) * (x - 50)
                                            + Math.Sin(x * 0.07 + t * (0.8 + 0.25 * kk) % Tau + kk * 1.3) * (2.5 + 3 * e));
                    }));
                    var c = C(cols[k].R, cols[k].G, cols[k].B);
                    Brush Fade(double a)
                    {
                        var g = new LinearGradientBrush { MappingMode = BrushMappingMode.Absolute, StartPoint = new Point(-10, 0), EndPoint = new Point(110, 0) };
                        var on = Color.FromArgb((byte)(255 * Math.Clamp(a, 0, 1)), c.R, c.G, c.B);
                        var off = Color.FromArgb(0, c.R, c.G, c.B);
                        g.GradientStops.Add(new GradientStop(off, 0));
                        g.GradientStops.Add(new GradientStop(on, 0.22));
                        g.GradientStops.Add(new GradientStop(on, 0.78));
                        g.GradientStops.Add(new GradientStop(off, 1));
                        return g;
                    }
                    Pen Band(double a, double w) => new(Fade(a), w) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round, LineJoin = PenLineJoin.Round };
                    dc.DrawGeometry(null, Band(0.14 * (1 + 0.9 * e), 9 + 3 * e), band);
                    dc.DrawGeometry(null, Band(0.34 * (1 + 0.9 * e), 3.5 + 1.5 * e), band);
                }
                break;
            }
            case "stars":
                for (var i = 0; i < 9; i++)
                {
                    var a = (i * 40 + 10) * Math.PI / 180;
                    var r = 52 + i % 3 * 3;
                    double x = 50 + Math.Cos(a) * r, y = 48 + Math.Sin(a) * r * 0.92;
                    var s = 0.5 + 0.5 * Math.Sin(t * (1.5 + i * 0.3) % Tau + i * 2);
                    var size = (1.8 + 1.6 * s) * (1 + 0.7 * e);
                    var g = new StreamGeometry();
                    using (var ctx = g.Open())
                    {
                        var mid = new Point(x, y);
                        ctx.BeginFigure(new Point(x, y - size), true, true);
                        ctx.QuadraticBezierTo(mid, new Point(x + size, y), true, true);
                        ctx.QuadraticBezierTo(mid, new Point(x, y + size), true, true);
                        ctx.QuadraticBezierTo(mid, new Point(x - size, y), true, true);
                        ctx.QuadraticBezierTo(mid, new Point(x, y - size), true, true);
                    }
                    dc.DrawGeometry(B(C(1, 0.95, 0.7), (0.35 + 0.65 * s) * Edge(x, y)), null, g);
                }
                break;
            case "hearts":
                for (var i = 0; i < 7; i++)
                {
                    var ph = (t * 0.13 + i / 7.0) % 1;
                    double y = 104 - ph * 112, x = 8 + i * 37 % 84 + Math.Sin(t * 1.2 % Tau + i) * 6;
                    var s = (3 + 1.2 * (i % 3)) * (1 + 0.6 * e);
                    var g = new StreamGeometry();
                    using (var ctx = g.Open())
                    {
                        ctx.BeginFigure(new Point(x, y + s * 0.9), true, true);
                        ctx.BezierTo(new Point(x - s * 1.4, y - s * 0.1), new Point(x - s * 0.7, y - s * 1.1), new Point(x, y - s * 0.35), true, true);
                        ctx.BezierTo(new Point(x + s * 0.7, y - s * 1.1), new Point(x + s * 1.4, y - s * 0.1), new Point(x, y + s * 0.9), true, true);
                    }
                    dc.DrawGeometry(B(C(1, 0.42, 0.62), Math.Clamp(Math.Sin(ph * Math.PI) * (0.55 + 0.4 * e) * Edge(x, y), 0, 1)), null, g);
                }
                break;
            case "bubbles":
                for (var i = 0; i < 8; i++)
                {
                    var ph = (t * 0.11 + i / 8.0) % 1;
                    double y = 104 - ph * 112, x = 6 + i * 41 % 88 + Math.Sin(t * 1.5 % Tau + i * 2) * 5;
                    var r = (1.8 + i % 3) * (1 + 0.5 * e);
                    var a = Math.Clamp(Math.Sin(ph * Math.PI) * (0.55 + 0.4 * e) * Edge(x, y), 0, 1);
                    dc.DrawEllipse(B(C(0.7, 0.9, 1), a * 0.18), new Pen(B(C(0.85, 0.95, 1), a), 0.8), new Point(x, y), r, r);
                    dc.DrawEllipse(B(Colors.White, a * 0.9), null, new Point(x - r * 0.35, y - r * 0.35), r * 0.25, r * 0.25);
                }
                break;
            case "fireflies":
                for (var i = 0; i < 8; i++)
                {
                    var x = 50 + Math.Cos(t * 0.4 * (1 + i % 3 * 0.3) % Tau + i * 1.7) * 56;
                    var y = 50 + Math.Sin(t * 0.5 * (1 + i % 2 * 0.4) % Tau + i * 2.3) * 50;
                    var b = (0.5 + 0.5 * Math.Sin(t * 3 % Tau + i * 1.3)) * Edge(x, y);
                    dc.DrawEllipse(B(C(0.8, 1, 0.4), Math.Min(1, 0.18 * b * (1 + 1.2 * e))), null, new Point(x, y), 4 + 2 * e, 4 + 2 * e);
                    dc.DrawEllipse(B(C(0.9, 1, 0.55), Math.Min(1, 0.45 + 0.55 * b)), null, new Point(x, y), 1.2 + 0.5 * e, 1.2 + 0.5 * e);
                }
                break;
            case "rain":
                for (var i = 0; i < 14; i++)
                {
                    var y = (t * 75 + i * 29) % 124 - 12;
                    var x = 4 + i * 41 % 108 - (y + 12) * 0.12;
                    var len = 5 + 3 * e;
                    dc.DrawLine(RoundPen(C(0.6, 0.8, 1), (0.45 + 0.35 * e) * Edge(x, y + len), 1.1), new Point(x, y), new Point(x - len * 0.12, y + len));
                }
                break;
            case "leaves":
            {
                (double R, double G, double B)[] cols = { (0.95, 0.5, 0.2), (0.85, 0.3, 0.2), (0.95, 0.75, 0.25) };
                for (var i = 0; i < 8; i++)
                {
                    var y = (t * (10 + i % 3 * 3) + i * 43) % 124 - 12;
                    var x = i * 47 % 108 - 4 + Math.Sin(t * 1.1 % Tau + i) * 5 * (1 + 0.6 * e);
                    var rot = Math.Sin(t * 1.5 % Tau + i) * 0.8 + i;
                    var s = 1 + 0.4 * e;
                    var g = new StreamGeometry();
                    using (var ctx = g.Open())
                    {
                        ctx.BeginFigure(new Point(-3.2 * s, 0), true, true);
                        ctx.QuadraticBezierTo(new Point(0, -2.4 * s), new Point(3.2 * s, 0), true, true);
                        ctx.QuadraticBezierTo(new Point(0, 2.4 * s), new Point(-3.2 * s, 0), true, true);
                    }
                    var k = cols[i % 3];
                    dc.PushTransform(new TranslateTransform(x, y));
                    dc.PushTransform(new RotateTransform(rot * 180 / Math.PI));
                    dc.DrawGeometry(B(C(k.R, k.G, k.B), 0.85 * Edge(x, y)), null, g);
                    dc.Pop();
                    dc.Pop();
                }
                break;
            }
            case "confetti":
            {
                (double R, double G, double B)[] cols = { (1, 0.4, 0.45), (1, 0.8, 0.3), (0.4, 0.8, 1), (0.5, 0.9, 0.5), (0.8, 0.5, 1) };
                for (var i = 0; i < 14; i++)
                {
                    var y = (t * (18 + i % 4 * 4) + i * 31) % 124 - 12;
                    var x = i * 59 % 110 - 5 + Math.Sin(t * 2 % Tau + i) * 4;
                    var rot = (t * (2 + i % 3) + i) % Tau;
                    var s = 1 + 0.5 * e;
                    var k = cols[i % 5];
                    dc.PushTransform(new TranslateTransform(x, y));
                    dc.PushTransform(new RotateTransform(rot * 180 / Math.PI));
                    dc.DrawRectangle(B(C(k.R, k.G, k.B), 0.9 * Edge(x, y)), null, new Rect(-1.3 * s, -0.7 * s, 2.6 * s, 1.4 * s));
                    dc.Pop();
                    dc.Pop();
                }
                break;
            }
            case "code":
            {
                // Kod yağmuru: sütunlar hâlinde düşen 1 ve 0'lar (başı parlak, kuyruğu söner)
                for (var i = 0; i < 10; i++)
                {
                    var x = 1 + i * 10.8;
                    var y = (t * (20 + i % 3 * 7) + i * 37) % 136 - 12;
                    for (var j = 0; j < 4; j++)
                    {
                        var yj = y - j * 7.5;
                        var a = (1 - j * 0.27) * (0.5 + 0.4 * e) * Edge(x, yj);
                        if (a <= 0.01) continue;
                        var col = j == 0 ? C(0.8, 1, 0.85) : C(0.3, 0.95, 0.5);
                        var bit = (i * 3 + j + (long)Math.Floor(t * 2 + i)) % 2;
                        if (bit == 0) dc.DrawLine(RoundPen(col, a, 1.3), new Point(x, yj - 2.4), new Point(x, yj + 2.4));
                        else dc.DrawEllipse(null, RoundPen(col, a, 1), new Point(x, yj), 1.5, 2.4);
                    }
                }
                break;
            }
            case "notes":
            {
                // Müzik notaları: sekizlik notalar sallanarak yükselir
                (double R, double G, double B)[] cols = { (1, 0.55, 0.75), (0.55, 0.75, 1), (1, 0.82, 0.35), (0.55, 0.92, 0.6) };
                for (var i = 0; i < 7; i++)
                {
                    var ph = (t * 0.12 + i / 7.0) % 1;
                    double y = 106 - ph * 114, x = 4 + i * 43 % 90 + Math.Sin(t * 1.3 % Tau + i) * 7;
                    var s = (i % 2 == 0 ? 1.0 : 0.85) * (1 + 0.5 * e);
                    var k = cols[i % 4];
                    var col = C(k.R, k.G, k.B);
                    var a = Math.Clamp(Math.Sin(ph * Math.PI) * (0.65 + 0.35 * e) * Edge(x, y), 0, 1);
                    dc.PushTransform(new TranslateTransform(x, y));
                    dc.PushTransform(new RotateTransform(-20));
                    dc.DrawEllipse(B(col, a), null, new Point(0, 0), 2.6 * s, 1.9 * s);
                    dc.Pop();
                    dc.Pop();
                    var pen = RoundPen(col, a, 1.1 * s);
                    dc.DrawLine(pen, new Point(x + 2.3 * s, y - 0.6 * s), new Point(x + 2.3 * s, y - 9 * s));
                    var flag = new StreamGeometry();
                    using (var ctx = flag.Open())
                    {
                        ctx.BeginFigure(new Point(x + 2.3 * s, y - 9 * s), false, false);
                        ctx.QuadraticBezierTo(new Point(x + 5.8 * s, y - 7.6 * s), new Point(x + 5.6 * s, y - 4.6 * s), true, true);
                    }
                    dc.DrawGeometry(null, pen, flag);
                }
                break;
            }
            case "coins":
            {
                // Altın paralar: dönerek düşer (dönüşte incelir), parlak kenarlı
                for (var i = 0; i < 8; i++)
                {
                    var y = (t * (16 + i % 3 * 5) + i * 41) % 124 - 12;
                    var x = 6 + i * 47 % 90 + Math.Sin(t * 0.9 % Tau + i) * 3;
                    var spin = Math.Cos(t * (3 + i % 3) % Tau + i);
                    var r = 3.2 * (1 + 0.4 * e);
                    var w = r * Math.Max(0.18, Math.Abs(spin));
                    var a = 0.92 * Edge(x, y);
                    dc.DrawEllipse(B(C(1, 0.8, 0.25), a), new Pen(B(C(0.85, 0.58, 0.1), a), 0.7), new Point(x, y), w, r);
                    if (Math.Abs(spin) > 0.45)
                        dc.DrawEllipse(null, new Pen(B(C(1, 0.93, 0.6), a), 0.6), new Point(x, y), w * 0.55, r * 0.55);
                }
                break;
            }
            case "meteors":
            {
                // Kayan yıldızlar: çapraz kayar, kuyruğu söner; arkada soluk yıldızlar göz kırpar
                for (var i = 0; i < 5; i++)
                {
                    double x = 50 + Math.Cos(i * 1.9 + 0.4) * 54, y = 46 + Math.Sin(i * 1.9 + 0.4) * 50;
                    var tw = 0.5 + 0.5 * Math.Sin(t * 2 % Tau + i * 1.7);
                    dc.DrawEllipse(B(C(1, 0.97, 0.85), (0.25 + 0.4 * tw) * Edge(x, y)), null, new Point(x, y), 0.9, 0.9);
                }
                for (var i = 0; i < 4; i++)
                {
                    var period = 3.2 + i * 0.7;
                    var ph = (t + i * 1.37) % period / period;
                    if (ph >= 0.5) continue;
                    var q = ph / 0.5;
                    double sx = -14 + i * 37 % 70, sy = -12 + i * 23 % 44;
                    double hx = sx + q * 76, hy = sy + q * 50;
                    var len = 16 + 8 * e;
                    double tx = hx - 76 / 91.0 * len, ty = hy - 50 / 91.0 * len;
                    var a = Math.Clamp(Math.Sin(q * Math.PI) * (0.75 + 0.25 * e) * Edge(hx, hy), 0, 1);
                    var tail = new LinearGradientBrush { MappingMode = BrushMappingMode.Absolute, StartPoint = new Point(tx, ty), EndPoint = new Point(hx, hy) };
                    tail.GradientStops.Add(new GradientStop(Color.FromArgb(0, 255, 242, 204), 0));
                    tail.GradientStops.Add(new GradientStop(Color.FromArgb((byte)(255 * a), 255, 247, 224), 1));
                    dc.DrawLine(new Pen(tail, 1.6) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round }, new Point(tx, ty), new Point(hx, hy));
                    dc.DrawEllipse(B(Colors.White, a), null, new Point(hx, hy), 1.4, 1.4);
                }
                break;
            }
            case "pixels":
            {
                // Pikseller: 8-bit kareler ızgaraya oturarak yükselir ve yanıp söner
                (double R, double G, double B)[] cols = { (1, 0.35, 0.45), (0.35, 0.85, 1), (1, 0.85, 0.3), (0.45, 0.95, 0.5), (0.8, 0.5, 1) };
                for (var i = 0; i < 12; i++)
                {
                    var ph = (t * 0.1 + i / 12.0) % 1;
                    double y = Math.Floor((106 - ph * 114) / 4) * 4, x = Math.Floor((2.0 + i * 29 % 94) / 4) * 4;
                    var size = (i % 3 == 0 ? 4.0 : 3.0) * (1 + 0.4 * e);
                    var blink = (long)Math.Floor(t * 4 + i) % 3 == 0 ? 0.4 : 1.0;
                    var k = cols[i % 5];
                    var a = Math.Sin(ph * Math.PI) * blink * (0.7 + 0.3 * e) * Edge(x, y);
                    dc.DrawRectangle(B(C(k.R, k.G, k.B), a), null, new Rect(x - size / 2, y - size / 2, size, size));
                }
                break;
            }
            case "spotlights":
            {
                // Sahne ışıkları: üst köşelerden iki ışık robotun üstüne düşer ve hafifçe gezinir; yerde ışık halkası, havada toz
                for (var k = 0; k < 2; k++)
                {
                    double ox = k == 0 ? -8.0 : 108.0, oy = -16;
                    double tx = 50 + (k == 0 ? -6.0 : 6.0) + Math.Sin(t * 0.6 % Tau + k * 2.1) * 14, ty = 104;
                    var a = Math.Atan2(ty - oy, tx - ox);
                    double len = 140, spread = 0.13 + 0.03 * e;
                    var cone = new StreamGeometry();
                    using (var ctx = cone.Open())
                    {
                        ctx.BeginFigure(new Point(ox, oy), true, true);
                        ctx.LineTo(new Point(ox + Math.Cos(a - spread) * len, oy + Math.Sin(a - spread) * len), true, false);
                        ctx.LineTo(new Point(ox + Math.Cos(a + spread) * len, oy + Math.Sin(a + spread) * len), true, false);
                    }
                    var col = k == 0 ? C(1, 0.95, 0.75) : C(0.8, 0.9, 1);
                    var beam = new LinearGradientBrush
                    {
                        MappingMode = BrushMappingMode.Absolute, StartPoint = new Point(ox, oy), EndPoint = new Point(ox + Math.Cos(a) * len, oy + Math.Sin(a) * len),
                    };
                    beam.GradientStops.Add(new GradientStop(Color.FromArgb((byte)(255 * Math.Clamp(0.3 + 0.25 * e, 0, 1)), col.R, col.G, col.B), 0));
                    beam.GradientStops.Add(new GradientStop(Color.FromArgb((byte)(255 * 0.06), col.R, col.G, col.B), 1));
                    dc.DrawGeometry(beam, null, cone);
                }
                dc.DrawEllipse(B(C(1, 0.95, 0.8), 0.12 + 0.08 * e), null, new Point(50, 98), 44, 6);
                dc.DrawEllipse(B(C(1, 0.95, 0.8), 0.16 + 0.1 * e), null, new Point(50, 98), 28, 4);
                for (var i = 0; i < 7; i++)
                {
                    var x = 10 + i * 37 % 80 + Math.Sin(t * 0.5 % Tau + i) * 6;
                    var y = 20 + i * 23 % 70 + Math.Cos(t * 0.4 % Tau + i * 1.3) * 5;
                    var tw = 0.5 + 0.5 * Math.Sin(t * 1.8 % Tau + i * 2.1);
                    dc.DrawEllipse(B(C(1, 0.97, 0.85), 0.5 * tw * Edge(x, y)), null, new Point(x, y), 0.8, 0.8);
                }
                break;
            }
            case "paint":
            {
                // Boya damlaları: kafanın çevresinde renkli lekeler belirip yayılır, etrafına damlacık sıçrar
                (double R, double G, double B)[] cols = { (1, 0.4, 0.45), (1, 0.75, 0.25), (0.35, 0.75, 1), (0.5, 0.88, 0.45), (0.78, 0.5, 1) };
                for (var i = 0; i < 6; i++)
                {
                    var cycle = (t + i * 0.83) / 2.6;
                    var n = (long)Math.Floor(cycle);
                    var ph = cycle - Math.Floor(cycle);
                    var ang = n % 1000 * 2.4 + i * 1.05;
                    var rr = 48 + (n + i) % 3 * 4;
                    double x = 50 + Math.Cos(ang) * rr, y = 48 + Math.Sin(ang) * rr * 0.92;
                    var grow = 1 - Math.Pow(1 - Math.Min(1, ph * 2.2), 3);
                    var r = (1.6 + 3 * grow) * (1 + 0.4 * e);
                    var a = (1 - ph) * 0.85 * Edge(x, y);
                    var k = cols[(int)((n + i) % 5)];
                    var brush = B(C(k.R, k.G, k.B), a);
                    dc.DrawEllipse(brush, null, new Point(x, y), r, r);
                    for (var j = 0; j < 3; j++)
                    {
                        var da = ang + j * 2.1 + 0.6;
                        var dist = r * (1.3 + 0.5 * grow);
                        dc.DrawEllipse(brush, null, new Point(x + Math.Cos(da) * dist, y + Math.Sin(da) * dist), r * 0.28, r * 0.28);
                    }
                }
                break;
            }
            case "ideas":
            {
                // Fikir ampulleri: kafanın çevresinde süzülür, sırayla yanar (yanınca ışık saçar)
                for (var i = 0; i < 5; i++)
                {
                    var ang = i * Tau / 5 + t * 0.14 % Tau - 0.3;
                    double x = 50 + Math.Cos(ang) * 54, y = 46 + Math.Sin(ang) * 48 + Math.Sin(t * 1.5 % Tau + i) * 2;
                    var b = Math.Max(0, Math.Sin(t * 1.6 % Tau + i * 1.7));
                    var ed = Edge(x, y);
                    dc.DrawEllipse(B(C(1, 0.9, 0.4), 0.22 * b * (1 + e) * ed), null, new Point(x, y), 6 + 3 * e, 6 + 3 * e);
                    dc.DrawEllipse(B(C(1, 0.93, 0.5), (0.45 + 0.55 * b) * ed), null, new Point(x, y - 0.6), 2.9, 2.9);
                    dc.DrawRoundedRectangle(B(C(0.72, 0.75, 0.84), 0.85 * ed), null, new Rect(x - 1.4, y + 1.9, 2.8, 2.2), 0.6, 0.6);
                    if (b > 0.6)
                        for (var j = -1; j <= 1; j++)
                        {
                            var ra = -Math.PI / 2 + j * 0.7;
                            dc.DrawLine(RoundPen(C(1, 0.9, 0.45), (b - 0.6) * 2.2 * ed, 0.9),
                                new Point(x + Math.Cos(ra) * 4.6, y - 0.6 + Math.Sin(ra) * 4.6), new Point(x + Math.Cos(ra) * 6.4, y - 0.6 + Math.Sin(ra) * 6.4));
                        }
                }
                break;
            }
            case "sparks":
            {
                // Kıvılcımlar: çevrede patlayan kısa ışık çizgileri, hafifçe aşağı düşer
                for (var i = 0; i < 5; i++)
                {
                    var cycle = (t + i * 0.47) / 1.9;
                    var n = (long)Math.Floor(cycle);
                    var ph = cycle - Math.Floor(cycle);
                    var ang = n % 1000 * 2.7 + i * 1.3;
                    double cx = 50 + Math.Cos(ang) * 50, cy = 46 + Math.Sin(ang) * 46 + ph * ph * 7;
                    var a = Math.Pow(1 - ph, 1.5) * (0.75 + 0.25 * e) * Edge(cx, cy);
                    var pen = RoundPen(C(1, 0.88 - 0.4 * ph, 0.35 - 0.2 * ph), a, 1.1);
                    for (var j = 0; j < 7; j++)
                    {
                        var ra = j * Tau / 7 + n % 7;
                        var r1 = 1 + ph * 7 * (1 + 0.4 * e);
                        var r2 = r1 + 3.2 * (1 - ph) + 0.8;
                        dc.DrawLine(pen, new Point(cx + Math.Cos(ra) * r1, cy + Math.Sin(ra) * r1), new Point(cx + Math.Cos(ra) * r2, cy + Math.Sin(ra) * r2));
                    }
                }
                break;
            }
            case "steam":
            {
                // Kahve buharı: iki yanda yumuşak buhar bulutçukları kıvrılarak yükselir
                for (var i = 0; i < 10; i++)
                {
                    var ph = (t * 0.15 + i / 10.0) % 1;
                    double off = i / 2 * 6 % 18;
                    var baseX = i % 2 == 0 ? 2 + off : 98 - off;
                    double x = baseX + Math.Sin(t * 1.2 % Tau + i + ph * 4) * 5, y = 106 - ph * 104;
                    var r = 2 + ph * 6 * (1 + 0.3 * e);
                    var a = Math.Sin(ph * Math.PI) * 0.3 * (1 + 0.6 * e) * Edge(x, y);
                    dc.DrawEllipse(B(C(0.95, 0.95, 1), a), null, new Point(x, y), r, r);
                }
                break;
            }
            case "clouds":
            {
                // Bulutlar: robotun arkasından yavaşça geçer (altta hafif gölge)
                double[] rows = { 2, 34, 70, 100 };
                for (var k = 0; k < 4; k++)
                {
                    var x = (t * (5 + k * 1.3) + k * 41) % 150 - 25;
                    var y = rows[k];
                    var s = (k % 2 == 1 ? 1.1 : 0.9) * (1 + 0.15 * e);
                    var cloud = new GeometryGroup { FillRule = FillRule.Nonzero };
                    cloud.Children.Add(new EllipseGeometry(new Point(x - 5 * s, y), 4.5 * s, 4.5 * s));
                    cloud.Children.Add(new EllipseGeometry(new Point(x, y - 2.5 * s), 6 * s, 6 * s));
                    cloud.Children.Add(new EllipseGeometry(new Point(x + 6 * s, y), 4.5 * s, 4.5 * s));
                    cloud.Children.Add(new RectangleGeometry(new Rect(x - 10 * s, y - 1 * s, 21 * s, 5 * s), 2.5 * s, 2.5 * s));
                    var a = (0.72 + 0.2 * e) * Edge(x, y);
                    dc.PushTransform(new TranslateTransform(0, 1.2));
                    dc.DrawGeometry(B(C(0.62, 0.7, 0.85), 0.35 * a), null, cloud);
                    dc.Pop();
                    dc.DrawGeometry(B(C(0.97, 0.98, 1), a), null, cloud);
                }
                break;
            }
            case "atoms":
            {
                // Atom: kafanın çevresinde üç yörünge ve dönen elektronlar
                for (var k = 0; k < 3; k++)
                {
                    var rot = k * Math.PI / 3 + 0.2;
                    double rx = 60 + 2 * e, ry = 17;
                    dc.PushTransform(new TranslateTransform(50, 48));
                    dc.PushTransform(new RotateTransform(rot * 180 / Math.PI));
                    dc.DrawEllipse(null, new Pen(B(C(0.55, 0.85, 1), 0.2 * (1 + e)), 0.9), new Point(0, 0), rx, ry);
                    dc.Pop();
                    dc.Pop();
                    var th = t * (1.1 + k * 0.3) % Tau + k * 2.1;
                    double px = Math.Cos(th) * rx, py = Math.Sin(th) * ry;
                    double x = 50 + px * Math.Cos(rot) - py * Math.Sin(rot), y = 48 + px * Math.Sin(rot) + py * Math.Cos(rot);
                    var ed = Edge(x, y);
                    dc.DrawEllipse(B(C(0.5, 0.85, 1), 0.28 * ed), null, new Point(x, y), 3.2 + 1.2 * e, 3.2 + 1.2 * e);
                    dc.DrawEllipse(B(C(0.85, 0.97, 1), 0.95 * ed), null, new Point(x, y), 1.5, 1.5);
                }
                break;
            }
            case "sakura":
            {
                // Sakura: pembe çiçek yaprakları dönerek, rüzgârla yana kayarak düşer
                (double R, double G, double B)[] cols = { (1, 0.75, 0.85), (1, 0.64, 0.78), (1, 0.86, 0.92) };
                for (var i = 0; i < 9; i++)
                {
                    var y = (t * (9 + i % 3 * 3) + i * 41) % 124 - 12;
                    var x = i * 43 % 112 - 10 + Math.Sin(t * 0.9 % Tau + i) * 6 + (y + 12) * 0.1;
                    var rot = (t * (0.8 + i % 3 * 0.3) + i) % Tau;
                    var s = 1 + 0.4 * e;
                    var g = new StreamGeometry();
                    using (var ctx = g.Open())
                    {
                        ctx.BeginFigure(new Point(0, -2.8 * s), true, true);
                        ctx.QuadraticBezierTo(new Point(2.6 * s, -2.2 * s), new Point(2.2 * s, 0.8 * s), true, true);
                        ctx.QuadraticBezierTo(new Point(1.6 * s, 2.6 * s), new Point(0, 2.8 * s), true, true);
                        ctx.QuadraticBezierTo(new Point(-1.6 * s, 2.6 * s), new Point(-2.2 * s, 0.8 * s), true, true);
                        ctx.QuadraticBezierTo(new Point(-2.6 * s, -2.2 * s), new Point(0, -2.8 * s), true, true);
                    }
                    var k = cols[i % 3];
                    dc.PushTransform(new TranslateTransform(x, y));
                    dc.PushTransform(new RotateTransform(rot * 180 / Math.PI));
                    dc.DrawGeometry(B(C(k.R, k.G, k.B), 0.9 * Edge(x, y)), null, g);
                    dc.Pop();
                    dc.Pop();
                }
                break;
            }
        }
    }

    // MARK: Kış kostümü

    internal static void DrawSnow(DrawingContext dc, double time)
    {
        for (var i = 0; i < 12; i++)
        {
            var speed = 9 + i % 4 * 3;
            // Pencere kenarında kesilmesin: -12…112 içinde, kenara yaklaşınca söner
            var y = (time * speed + i * 37) % 124 - 12;
            var x = (i * 53 % 112) - 6 + Math.Sin(time * 0.9 + i) * 4;
            var r = 0.9 + i % 3 * 0.4;
            dc.DrawEllipse(B(Colors.White, 0.75 * Math.Clamp(Math.Min((112 - y) / 24, (y + 12) / 10), 0, 1)), null, new Point(x, y), r, r);
        }
    }

    public static bool WinterActive => Effects.WinterCostume(DateTime.Now);

    // MARK: Nokta matris gözler (her göz 14 × 18 nokta)

    private const int Cols = 14, Rows = 18;
    private const double Spacing = 1.75, Dot = 1.3;

    private static void DrawEyes(DrawingContext dc, double time, Color color, FaceCtx f)
    {
        var tint = f.State == RobotState.Error && f.Mood == null ? C(1, 0.42, 0.42) : color;
        var dim = B(tint, 0.09);
        double[] centers = { 50 - 14, 50 + 14 };
        const double cy = 52;
        var midC = (Cols - 1) / 2.0;
        var midR = (Rows - 1) / 2.0;
        var blinking = f.State != RobotState.Waiting && f.Mood == null && f.Idle.Kind == IdleKind.None && f.Hover < 0.5 && (time % 4.2) < 0.12;
        for (var eye = 0; eye < 2; eye++)
        {
            for (var r = 0; r < Rows; r++)
            {
                for (var c = 0; c < Cols; c++)
                {
                    var x = centers[eye] + (c - midC) * Spacing;
                    var y = cy + (r - midR) * Spacing;
                    var u = (c - midC) / 2 + 3;
                    var v = (r - midR) / 2 + 4;
                    var b = Brightness(f.State, f.Mood, u, v, eye, time, blinking, f.Idle, f.Glyph, f.LookU, f.LookV, f.Hover);
                    // Yüz değiştiyse eskisiyle yenisi arasında yumuşak geçiş
                    if (f.Blend < 1) b = Mix(Brightness(f.PrevState, f.PrevMood, u, v, eye, time, false, default, f.PrevGlyph, f.LookU, f.LookV, 0), b, f.Blend);
                    if (b > 0.05)
                    {
                        dc.DrawEllipse(B(tint, 0.25 * b), null, new Point(x, y), Dot / 2 + 0.8, Dot / 2 + 0.8);
                        dc.DrawEllipse(B(tint, b), null, new Point(x, y), Dot / 2, Dot / 2);
                    }
                    else
                    {
                        dc.DrawEllipse(dim, null, new Point(x, y), Dot / 2, Dot / 2);
                    }
                }
            }
        }
    }

    private static double Brightness(RobotState state, Mood? mood, double u, double v, int eye, double time, bool blinking,
        IdleMotion idle, char glyph, double lookU, double lookV, double hover)
    {
        // Gözde simge: ? soru soruyor, ! onay bekliyor, ✓ bitti, % kota azaldı
        if (glyph != '\0') return Glyph(glyph, u, v) * (0.85 + 0.15 * Math.Sin(time * 6));
        var lookShift = lookU + idle.Look;
        if (mood is { } m)
        {
            return m switch
            {
                Mood.Pleased => Heart(u, v) * (0.8 + 0.2 * Math.Sin(time * 6)),
                Mood.Shocked => Capsule(u, v, 3, 4, 2.9, 4.2),
                Mood.Nervous => Capsule(u, v, 3 + Math.Sin(time * 14) * 1.1, 4.5, 1.2, 2),
                Mood.Scared => Capsule(u, v, 3 + Math.Sin(time * 40) * 0.4, 4, 1.4, 3.8),
                Mood.Proud or Mood.Party => Arc(u, v, 3, 6.2, 2.7),
                Mood.Tired => Capsule(u, v, 3, 5.2, 2.1, 1.1) * 0.8,
                Mood.Dizzy => Spiral(u, v, eye, time),
                _ => Capsule(u, v, 3, 6, 1.7, 1.3),
            };
        }
        if (blinking) return Capsule(u, v, 3 + lookShift, 4.5, 2, 0.5);
        return state switch
        {
            // Bitti / hata yüzü de (kimse çalışmıyorken) imlece doğru bakar
            RobotState.Done => Arc(u, v, 3 + lookShift * 0.6, 6.2 + lookV * 0.5, 2.7),
            RobotState.Error => Cross(u - lookShift * 0.6, v - lookV * 0.5),
            RobotState.Sleeping => Math.Abs(v - 6) < 0.3 && Math.Abs(u - 3) <= 2.2 ? 0.5 : 0,
            RobotState.Thinking => Capsule(u, v, 3.9, 2.8, 1.5, 2.6),
            RobotState.Reading or RobotState.Searching => Capsule(u, v, 3 + Math.Sin(time * 3) * 1.5, 4.4, 1.5, 2.3),
            RobotState.Editing => Capsule(u, v, 3 + lookShift * 0.5, 5, 1.9, 1.5),
            RobotState.Running or RobotState.Delegating =>
                Capsule(u, v, 3, 4, 1.6, 2.8) * (0.75 + 0.25 * Math.Sin(time * 18 + u * 2.6 + v * 1.4)),
            RobotState.Waiting => Capsule(u, v, 3, 4, 2.5, 3.9) * (0.75 + 0.25 * Math.Sin(time * 6)),
            _ => Mix(IdleEyes(u, v, eye, lookShift, lookV, idle), Arc(u, v, 3, 6.2, 2.7), hover),
        };
    }

    /// <summary>Boştayken gözler: imlece bakan kapsül + o anki küçük hareket (göz kırpma, tarama, esneme)</summary>
    private static double IdleEyes(double u, double v, int eye, double lookShift, double lookV, IdleMotion idle)
    {
        var b = Capsule(u, v, 3 + lookShift, 4 + lookV, 1.7, 3.3);
        switch (idle.Kind)
        {
            case IdleKind.Wink when eye == idle.Side:
                return Mix(b, Capsule(u, v, 3 + lookShift, 4.6, 1.9, 0.45), idle.Env);
            case IdleKind.Scan:
            {
                var gx = eye * 7 + u;
                var bar = Math.Abs(gx - (-0.5 + 14 * idle.P)) < 0.7 && Math.Abs(v - 4) < 3.4 ? 1.0 : 0.0;
                return Mix(b, Math.Max(bar, b * 0.25), idle.Env);
            }
            case IdleKind.Yawn:
                return Mix(b, Capsule(u, v, 3, 4.9, 2.0, 0.9 + 0.4 * Math.Sin(idle.P * Math.PI)), idle.Env);
            default:
                return b;
        }
    }

    // MARK: Göz simgeleri (nokta matriste çizilen işaretler)

    private static double Seg(double u, double v, double ax, double ay, double bx, double by, double w)
    {
        double dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy;
        var t = l > 0 ? Math.Clamp(((u - ax) * dx + (v - ay) * dy) / l, 0, 1) : 0;
        double px = ax + t * dx - u, py = ay + t * dy - v;
        return px * px + py * py <= w * w ? 1 : 0;
    }

    private static double DotAt(double u, double v, double cx, double cy, double r) => (u - cx) * (u - cx) + (v - cy) * (v - cy) <= r * r ? 1 : 0;

    private static double Glyph(char g, double u, double v)
    {
        switch (g)
        {
            case '!':
                return Math.Max(Seg(u, v, 3, 0.8, 3, 5.0, 0.62), DotAt(u, v, 3, 6.9, 0.72));
            case '?':
            {
                var d = Math.Sqrt((u - 3) * (u - 3) + (v - 2.4) * (v - 2.4));
                var ring = Math.Abs(d - 1.55) < 0.55 && (v <= 2.4 || (u >= 3 && v <= 3.3)) ? 1 : 0;
                return new[] { ring, Seg(u, v, 4.3, 3.3, 3.0, 4.4, 0.58), Seg(u, v, 3.0, 4.4, 3.0, 5.1, 0.58), DotAt(u, v, 3, 6.9, 0.72) }.Max();
            }
            case '✓':
                return Math.Max(Seg(u, v, 0.9, 4.4, 2.5, 6.1, 0.6), Seg(u, v, 2.5, 6.1, 5.3, 1.9, 0.6));
            case '%':
            {
                var a = Math.Abs(Math.Sqrt((u - 1.6) * (u - 1.6) + (v - 1.9) * (v - 1.9)) - 0.75) < 0.4 ? 1 : 0;
                var b = Math.Abs(Math.Sqrt((u - 4.4) * (u - 4.4) + (v - 6.1) * (v - 6.1)) - 0.75) < 0.4 ? 1 : 0;
                return new[] { a, b, Seg(u, v, 5.0, 1.0, 1.0, 7.0, 0.45) }.Max();
            }
            default:
                return 0;
        }
    }

    private static double Capsule(double u, double v, double cx, double cy, double rx, double ry)
    {
        var dx = (u - cx) / rx;
        var dy = (v - cy) / ry;
        var d = dx * dx + dy * dy;
        return d <= 1 ? 1 : d <= 1.22 ? 0.35 : 0;
    }

    private static double Arc(double u, double v, double cx, double cy, double radius)
    {
        if (v > cy) return 0;
        var d = Math.Sqrt((u - cx) * (u - cx) + (v - cy) * (v - cy));
        return Math.Abs(d - radius) < 0.45 ? 1 : 0;
    }

    private static double Cross(double u, double v)
    {
        var x = u - 3;
        var y = v - 4;
        if (Math.Abs(x) > 2.6 || Math.Abs(y) > 2.6) return 0;
        return Math.Abs(x - y) < 0.4 || Math.Abs(x + y) < 0.4 ? 1 : 0;
    }

    private static double Heart(double u, double v)
    {
        var x = (u - 3) / 2.6;
        var y = -(v - 4.3) / 2.6;
        var a = x * x + y * y - 1;
        return a * a * a - x * x * y * y * y <= 0 ? 1 : 0;
    }

    private static double Spiral(double u, double v, int eye, double time)
    {
        var x = u - 3;
        var y = v - 4;
        var d = Math.Sqrt(x * x + y * y);
        if (Math.Abs(d - 2.4) >= 0.5) return d < 0.45 ? 1 : 0;
        var angle = Math.Atan2(y, x);
        var phase = time * (eye == 0 ? 6 : -6);
        return 0.35 + 0.65 * Math.Max(0, Math.Cos(angle - phase));
    }

    // MARK: Hareketler

    private static double FloatOffset(RobotState state, Mood? mood, double t)
    {
        if (mood == Mood.Scared) return Math.Sin(t * 40) * 1.2;
        return state switch
        {
            RobotState.Idle => Math.Sin(t * 1.6) * 2.5,
            RobotState.Running => Math.Sin(t * 9) * 1.5,
            RobotState.Waiting => Math.Sin(t * 5) * 3,
            RobotState.Sleeping => -2 + Math.Sin(t * 0.8) * 1.2,
            RobotState.Done or RobotState.Error => 0,
            _ => Math.Sin(t * 3.2) * 3,
        };
    }

    private static double HeadTilt(RobotState state, Mood? mood, double t)
    {
        switch (mood)
        {
            case Mood.Dizzy: return Math.Sin(t * 6) * 9;
            case Mood.Tired: return 6;
            case Mood.Pleased: return Math.Sin(t * 3) * 4;
        }
        return state switch
        {
            RobotState.Thinking => Math.Sin(t * 1.2) * 5,
            RobotState.Reading or RobotState.Searching => Math.Sin(t * 2) * 3,
            RobotState.Sleeping => 8,
            _ => 0,
        };
    }

    private static double HopHeight(RobotModel m, double now)
    {
        if (m.CelebrateStart is not { } start) return 0;
        var t = now - Seconds(start);
        if (t < 0 || t > 1.3) return 0;
        return Math.Abs(Math.Sin(t * Math.PI * 2.3)) * 14;
    }

    private static double ShakeOffset(RobotModel m, double now)
    {
        if (m.ErrorStart is not { } start) return 0;
        var t = now - Seconds(start);
        if (t < 0 || t > 0.6) return 0;
        return Math.Sin(t * 45) * (1 - t / 0.6) * 5;
    }

    private static double? WaitAge(RobotModel m, double now)
    {
        if (!Prefs.WaitReminders || m.State != RobotState.Waiting || m.WaitingSince is not { } since) return null;
        return now - Seconds(since);
    }

    private static bool IsNudging(RobotModel m, double now) => (WaitAge(m, now) ?? 0) > 30;

    private static double NudgeOffset(RobotModel m, double now)
    {
        if (WaitAge(m, now) is not { } age || age <= 30) return 0;
        var phase = age % 4;
        if (phase >= 0.6) return 0;
        return Math.Sin(phase * 40) * (1 - phase / 0.6) * 4;
    }

    // MARK: Diğer sohbetlerin ışıkları

    // Açık renkli yüzde çerçevesiz de seçilsin diye koyu tonlar
    private static readonly Color ExtraWorking = C(0.13, 0.47, 0.95);
    private static readonly Color ExtraWaiting = C(0.95, 0.45, 0.05);

    /// <summary>
    /// Büyük kafadaki AI'ın diğer her sohbeti için ekranın altında bir nokta (en fazla 4), AI'ın renginde;
    /// 4'ten fazla sohbet varsa 4. noktanın üstünde "+" olur. Seni bekleyen hızlı yanıp söner,
    /// yeni sohbet gelince kısa bir zıplamayla belirir. (Mac'te ExtraLightsView)
    /// </summary>
    private static void DrawExtraLights(DrawingContext dc, List<RobotState> extras, double time, double popAge, Color aiColor)
    {
        var (n, plus) = DisplayPicker.ExtrasDots(extras.Count);
        if (n == 0) return;
        const double gap = 9, cy = 80;
        var bump = popAge is >= 0 and < 0.45 ? Math.Sin(popAge / 0.45 * Math.PI) : 0;
        dc.PushTransform(new ScaleTransform(1 + 0.3 * bump, 1 + 0.3 * bump, 50, cy));
        for (var i = 0; i < n; i++)
        {
            // Son noktada "+": 4'ten fazla sohbet var; o noktaya kalan sohbetlerden biri seni bekliyorsa o yanıp söner
            var isPlus = plus && i == n - 1;
            var waiting = isPlus ? extras.Skip(i).Any(s => s == RobotState.Waiting) : extras[i] == RobotState.Waiting;
            var pulse = waiting ? 0.3 + 0.7 * (0.5 + 0.5 * Math.Sin(time * 9)) : 0.65 + 0.35 * (0.5 + 0.5 * Math.Sin(time * 3.2 + i * 1.3));
            var center = new Point(50 + (i - (n - 1) / 2.0) * gap, cy);
            if (isPlus)
            {
                dc.DrawEllipse(B(aiColor, Math.Max(pulse, 0.85)), null, center, 3.4, 3.4);
                var pen = new Pen(B(Colors.White, 0.95), 1.0) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round };
                dc.DrawLine(pen, new Point(center.X - 1.7, center.Y), new Point(center.X + 1.7, center.Y));
                dc.DrawLine(pen, new Point(center.X, center.Y - 1.7), new Point(center.X, center.Y + 1.7));
                continue;
            }
            dc.DrawEllipse(B(aiColor, pulse), null, center, 3.0, 3.0);
            dc.DrawEllipse(B(Colors.White, 0.55 * pulse), null, new Point(center.X - 0.8, center.Y - 0.8), 0.9, 0.9);
        }
        dc.Pop();
    }

    // MARK: Efektler

    private static void DrawWaves(DrawingContext dc, double time, Color color)
    {
        for (var i = 0; i < 2; i++)
        {
            var p = (time * 0.7 + i * 0.5) % 1;
            var size = 96 + p * 50;
            dc.DrawEllipse(null, new Pen(B(color, (1 - p) * 0.5), 1.3), new Point(50, 50), size / 2, size / 2);
        }
    }

    private static readonly Geometry SparkleShape = Frozen(Geometry.Parse("M0,-5 C0.6,-1.2 1.2,-0.6 5,0 C1.2,0.6 0.6,1.2 0,5 C-0.6,1.2 -1.2,0.6 -5,0 C-1.2,-0.6 -0.6,-1.2 0,-5 Z"));

    private static void DrawSparkles(DrawingContext dc, double time, Color color, double radius)
    {
        for (var i = 0; i < 3; i++)
        {
            var angle = time * 2 + i * 2.09;
            var x = 50 + Math.Cos(angle) * radius;
            var y = 50 + Math.Sin(angle) * radius * 0.6;
            dc.PushTransform(new TranslateTransform(x, y));
            dc.DrawGeometry(B(color, 0.5 + 0.5 * Math.Sin(time * 5 + i)), null, SparkleShape);
            dc.Pop();
        }
    }

    private void DrawZzz(DrawingContext dc, double time)
    {
        for (var i = 0; i < 3; i++)
        {
            var p = (time * 0.6 + i / 3.0) % 1;
            var z = new FormattedText("z", CultureInfo.InvariantCulture, FlowDirection.LeftToRight, UiSemi, 10 + i * 2,
                B(Muted, 1 - p), VisualTreeHelper.GetDpi(this).PixelsPerDip);
            dc.DrawText(z, new Point(82 + p * 12 - z.Width / 2, 22 - p * 22 - z.Height / 2));
        }
    }

    /// <summary>Kullanım rengi: rahat → AI rengi, %60 sarı, %85 kırmızı</summary>
    private static Color UsageColor(int percent, Color normal) =>
        percent >= 85 ? C(0.95, 0.33, 0.33) : percent >= 60 ? C(0.96, 0.66, 0.2) : normal;

    private static Color UsageColor(int percent, Rgb normal) => UsageColor(percent, C(normal));

    /// <summary>Küçük dolum halkası (saat yönünde, tepeden başlar)</summary>
    private static void DrawRing(DrawingContext dc, Point c, double r, double fraction, Color color)
    {
        dc.DrawEllipse(null, new Pen(B(Color.FromRgb(0x80, 0x7C, 0x90), 0.35), 2), c, r, r);
        fraction = Math.Clamp(fraction, 0, 1);
        if (fraction <= 0) return;
        var pen = new Pen(B(color), 2) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round };
        if (fraction >= 0.999) { dc.DrawEllipse(null, pen, c, r, r); return; }
        var angle = fraction * 2 * Math.PI;
        var end = new Point(c.X + r * Math.Sin(angle), c.Y - r * Math.Cos(angle));
        var g = new StreamGeometry();
        using (var ctx = g.Open())
        {
            ctx.BeginFigure(new Point(c.X, c.Y - r), false, false);
            ctx.ArcTo(end, new Size(r, r), 0, fraction > 0.5, SweepDirection.Clockwise, true, false);
        }
        g.Freeze();
        dc.DrawGeometry(null, pen, g);
    }

    private static void DrawQuota(DrawingContext dc, int left, Color color)
    {
        var fraction = Math.Clamp(left, 0, 100) / 100.0;
        var tint = left <= 20 ? C(0.97, 0.35, 0.35) : color;
        const double r = 49;
        dc.DrawEllipse(null, new Pen(B(Colors.White, 0.18), 2.5), new Point(50, 50), r, r);
        if (fraction <= 0) return;
        var pen = new Pen(B(tint), 2.5) { StartLineCap = PenLineCap.Round, EndLineCap = PenLineCap.Round };
        if (fraction >= 0.999)
        {
            dc.DrawEllipse(null, pen, new Point(50, 50), r, r);
            return;
        }
        var angle = fraction * 2 * Math.PI;
        var end = new Point(50 + r * Math.Sin(angle), 50 - r * Math.Cos(angle));
        var g = new StreamGeometry();
        using (var ctx = g.Open())
        {
            ctx.BeginFigure(new Point(50, 50 - r), false, false);
            ctx.ArcTo(end, new Size(r, r), 0, fraction > 0.5, SweepDirection.Clockwise, true, false);
        }
        g.Freeze();
        dc.DrawGeometry(null, pen, g);
    }

    private static void DrawLock(DrawingContext dc)
    {
        var c = new Point(89.5, 16.5);
        dc.DrawEllipse(B(C(0.97, 0.96, 0.94)), null, c, 8.5, 8.5);
        var pen = new Pen(B(Muted), 1.4);
        dc.DrawRoundedRectangle(B(Muted), null, new Rect(c.X - 3.5, c.Y - 1, 7, 5.5), 1, 1);
        var g = new StreamGeometry();
        using (var ctx = g.Open())
        {
            ctx.BeginFigure(new Point(c.X - 2.2, c.Y - 0.5), false, false);
            ctx.LineTo(new Point(c.X - 2.2, c.Y - 2.5), true, false);
            ctx.ArcTo(new Point(c.X + 2.2, c.Y - 2.5), new Size(2.2, 2.2), 0, false, SweepDirection.Clockwise, true, false);
            ctx.LineTo(new Point(c.X + 2.2, c.Y - 0.5), true, false);
        }
        g.Freeze();
        dc.DrawGeometry(null, pen, g);
    }

    // MARK: Minik kafalar

    private void DrawMinis(DrawingContext dc, List<RobotModel.MiniSession> minis, double time, double edgeX, double bottomY, bool growRight)
    {
        var shown = minis.Take(4).ToList();
        var extra = minis.Count - shown.Count;
        const double w = 22, h = 18, gap = 4;
        var x = growRight ? edgeX : edgeX - (shown.Count * (w + gap) - gap) - (extra > 0 ? 18 : 0);
        var rects = new List<(string, Rect)>();
        for (var i = 0; i < shown.Count; i++)
        {
            var rx = x + i * (w + gap) - 3;
            rects.Add((shown[i].Source, new Rect(rx * _drawScale, (bottomY - h - 5) * _drawScale, (w + 6) * _drawScale, (h + 8) * _drawScale)));
        }
        MiniRects = rects;
        for (var i = 0; i < shown.Count; i++)
        {
            var mini = shown[i];
            var t = time + i * 0.7;
            var waiting = mini.State == RobotState.Waiting;
            var bob = Math.Sin(t * (waiting ? 5 : 3)) * (waiting ? 2 : 1.2);
            var cx = x + i * (w + gap) + w / 2;
            var cy = bottomY - h / 2 - bob;
            var color = C(Themes.Shared.Theme(mini.Source).Color.Mix(Rgb.White, 0.18));
            dc.DrawRoundedRectangle(B(Colors.Black, 0.1), null, new Rect(cx - w / 2, cy - h / 2 + 1, w, h), 6, 6);
            dc.DrawRoundedRectangle(ShellBrush, null, new Rect(cx - w / 2, cy - h / 2, w, h), 6, 6);
            dc.DrawRoundedRectangle(B(Visor), null, new Rect(cx - 8.5, cy - 4, 17, 10), 4, 4);
            var eh = waiting ? 6 : 5;
            dc.DrawRoundedRectangle(B(color), null, new Rect(cx - 3.5 - 1.5, cy + 1 - eh / 2.0, 3, eh), 1.5, 1.5);
            dc.DrawRoundedRectangle(B(color), null, new Rect(cx + 3.5 - 1.5, cy + 1 - eh / 2.0, 3, eh), 1.5, 1.5);
            if (waiting) dc.DrawEllipse(B(Orange), null, new Point(cx + 10, cy - 8), 3, 3);
        }
        if (extra > 0)
        {
            var more = Txt("+" + extra, UiBold, 9, Muted);
            var mx = growRight ? x + shown.Count * (w + gap) : x + shown.Count * (w + gap);
            dc.DrawText(more, new Point(mx, bottomY - h / 2 - more.Height / 2));
        }
    }
}

internal enum IdleKind { None, LookAround, Wink, Sway, Bounce, Scan, Yawn }

/// <summary>
/// Boştayken arada bir yapılan küçük hareketler: etrafa bakma, göz kırpma, sallanma, zıplama, tarama, esneme.
/// 8 sn'lik dilimlerin çoğunda bir tane; başı ve sonu yumuşak (Env), süzülmenin üstüne eklenir. Mac'teki IdleMotion'un aynısı.
/// </summary>
internal readonly record struct IdleMotion(IdleKind Kind, double P, double Env, int Side)
{
    public static double Smooth(double x)
    {
        var t = Math.Clamp(x, 0, 1);
        return t * t * (3 - 2 * t);
    }

    public static IdleMotion At(double time)
    {
        const double slot = 8;
        var n = (long)Math.Floor(time / slot);
        var local = time - n * slot;
        uint x;
        unchecked
        {
            x = (uint)(n * 2654435761L);
            x ^= x >> 15;
            x *= 2246822519u;
            x ^= x >> 13;
        }
        var h = (int)(x & 0x7fffffff);
        if (h / 3 % 10 < 3) return default;   // bazı dilimler sakin geçsin
        var kinds = new[] { IdleKind.LookAround, IdleKind.Wink, IdleKind.Sway, IdleKind.Bounce, IdleKind.Scan, IdleKind.Yawn };
        var kind = kinds[h % kinds.Length];
        var dur = kind switch { IdleKind.Wink => 1.2, IdleKind.Bounce => 1.6, IdleKind.Scan => 2.2, IdleKind.Yawn => 2.6, _ => 3.0 };
        var start = 2.0 + h / 7 % 3;
        if (local < start || local > start + dur) return default;
        var p = (local - start) / dur;
        var env = kind == IdleKind.Wink ? Smooth((p - 0.2) / 0.15) * Smooth((0.8 - p) / 0.15) : Smooth(p / 0.2) * Smooth((1 - p) / 0.2);
        return new IdleMotion(kind, p, env, h / 13 % 2);
    }

    public double Dx => Kind == IdleKind.Sway ? Math.Sin(P * Math.PI * 4) * 2.5 * Env : 0;
    public double Lift => Kind switch
    {
        IdleKind.Bounce => Math.Abs(Math.Sin(P * Math.PI * 3)) * 7 * Env,
        IdleKind.Yawn => -3 * Env,
        _ => 0,
    };
    public double Tilt => Kind switch
    {
        IdleKind.LookAround => Math.Sin(P * Math.PI * 2) * 4 * Env,
        IdleKind.Wink => (Side == 0 ? -5 : 5) * Env,
        IdleKind.Sway => Math.Sin(P * Math.PI * 4) * 6 * Env,
        IdleKind.Yawn => Math.Sin(P * Math.PI) * 3 * Env,
        _ => 0,
    };
    public double Look => Kind == IdleKind.LookAround ? Math.Sin(P * Math.PI * 2) * 1.6 * Env : 0;
}

/// <summary>Kendi robot görünüşü: ~/.telepaith/skins/&lt;kaynak&gt;/&lt;durum&gt;.png (yoksa skins/default).</summary>
internal static class Skins
{
    private static readonly Dictionary<string, Dictionary<RobotState, ImageSource>> Cache = new();

    public static void Reload()
    {
        lock (Cache) Cache.Clear();
    }

    public static bool HasSkin(string source) => Load(source).Count > 0;

    public static ImageSource? Image(string source, RobotState state)
    {
        var images = Load(source);
        if (images.Count == 0) return null;
        if (images.TryGetValue(state, out var img)) return img;
        if (state == RobotState.Delegating && images.TryGetValue(RobotState.Thinking, out img)) return img;
        return images.TryGetValue(RobotState.Idle, out img) ? img : null;
    }

    private static Dictionary<RobotState, ImageSource> Load(string source)
    {
        lock (Cache)
        {
            if (Cache.TryGetValue(source, out var cached)) return cached;
            var result = LoadFolder(Path.Combine(AppInfo.SkinsDir, source));
            if (result.Count == 0) result = LoadFolder(Path.Combine(AppInfo.SkinsDir, "default"));
            Cache[source] = result;
            return result;
        }
    }

    private static Dictionary<RobotState, ImageSource> LoadFolder(string folder)
    {
        var result = new Dictionary<RobotState, ImageSource>();
        if (!Directory.Exists(folder)) return result;
        foreach (var state in Enum.GetValues<RobotState>())
        {
            var file = Path.Combine(folder, state.ToString().ToLowerInvariant() + ".png");
            if (!File.Exists(file)) continue;
            try
            {
                var bmp = new BitmapImage();
                bmp.BeginInit();
                bmp.CacheOption = BitmapCacheOption.OnLoad;
                bmp.UriSource = new Uri(file);
                bmp.EndInit();
                bmp.Freeze();
                result[state] = bmp;
            }
            catch { }
        }
        return result;
    }
}
