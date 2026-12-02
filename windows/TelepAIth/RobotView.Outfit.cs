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

/// <summary>RobotView'in gardırop çizimi (Mac'te RobotShellView.swift içindeki OutfitView).</summary>
internal sealed partial class RobotView
{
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
            // Baş parçalarında alındaki ışığın yeri boş kalır: delik ışığın yeşil yuvarlağıyla birebir aynı (r 2,5; robotun beyazı görünmez) (Outfits.LedHole)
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
}
