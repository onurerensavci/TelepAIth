using TelepAIth.Core;

public static partial class Tests
{
    public static void EffectsPick()
    {
        var old = Prefs.Costume;
        A.Eq(24, Effects.All.Length);
        var t0 = new DateTime(2027, 7, 1, 12, 0, 0);
        Effects.Reset();
        // Efekti kişi seçer: seçili olan hep görünür, "off" ve eski "auto" kapalı
        Prefs.Costume = "rainbow";
        A.Eq("rainbow", Effects.Visible(t0, false)!.Value.Id);
        A.Eq(1.0, Effects.Visible(t0, false)!.Value.Alpha);
        Prefs.Costume = "off";
        A.True(Effects.Visible(t0, true) == null);
        Prefs.Costume = "auto";
        A.True(Effects.Visible(t0, true) == null && Effects.Selected == null);
        A.True(!Effects.WinterCostume(t0));
        Prefs.Costume = "winter";
        A.True(Effects.WinterCostume(t0));
        Effects.Reset();
        Effects.Kick(1, t0);
        A.True(Effects.Energy(t0, false) > 0.99);
        var later = Effects.Energy(t0.AddSeconds(1), false);
        A.True(later > 0.1 && later < 0.3);
        A.True(Effects.Energy(t0.AddSeconds(5), false) < 0.01);
        Prefs.Costume = old;
        Effects.Reset();
    }

    public static void EffectsCrossfade()
    {
        var old = Prefs.Costume;
        var t0 = new DateTime(2027, 7, 1, 12, 0, 0);
        Effects.Reset();
        Prefs.Costume = "rainbow";
        var l0 = Effects.Layers(t0, false);
        A.True(l0.Count == 1 && l0[0].Id == "rainbow" && l0[0].Alpha < 0.01);
        A.Eq(1.0, Effects.Layers(t0.AddSeconds(2), false)[0].Alpha);
        Prefs.Costume = "sun";
        var l2 = Effects.Layers(t0.AddSeconds(3), false);
        A.True(l2.Count == 2 && l2[0].Id == "rainbow" && l2[0].Alpha > 0.99 && l2[1].Id == "sun");
        var l3 = Effects.Layers(t0.AddSeconds(3.8), false);
        A.True(l3.Count == 2 && Math.Abs(l3[0].Alpha - 0.5) < 0.01 && Math.Abs(l3[1].Alpha - 0.5) < 0.01);
        var l4 = Effects.Layers(t0.AddSeconds(5), false);
        A.True(l4.Count == 1 && l4[0].Id == "sun" && l4[0].Alpha > 0.99);
        Prefs.Costume = old;
        Effects.Reset();
    }
}
