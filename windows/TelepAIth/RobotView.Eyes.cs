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

/// <summary>RobotView'in nokta matris gözleri ve göz simgeleri (Mac'te DotEyes).</summary>
internal sealed partial class RobotView
{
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
}
