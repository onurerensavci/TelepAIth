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

/// <summary>RobotView'in efekt ve kar çizimi (Mac'te EffectView.swift).</summary>
internal sealed partial class RobotView
{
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
}
