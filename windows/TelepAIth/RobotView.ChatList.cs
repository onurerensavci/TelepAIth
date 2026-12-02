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

/// <summary>RobotView'in sohbet listesi çizimi (kafaya tıklayınca; Mac'te ChatListView.swift).</summary>
internal sealed partial class RobotView
{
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
            // Sürüklenirken satır fareyle kayar ve solar; yeterince çekilince bırakılırsa listeden çıkar
            var dragDx = _avatar.RowDrag is { } rd && rd.Key == row.Source + "/" + row.SessionId ? rd.Dx : 0;
            dc.PushTransform(new TranslateTransform(dragDx, 0));
            dc.PushOpacity(Math.Max(0.2, 1 - Math.Abs(dragDx) / (RobotAvatar.RowDismissDistance * 1.6)));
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
            dc.Pop();
            dc.Pop();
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
}
