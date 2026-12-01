using TelepAIth.Core;

public static partial class Tests
{
    public static void EffectsPickAndReact()
    {
        A.Eq(24, Effects.All.Length);
        A.True(Effects.All.Select(e => e.Id).Distinct().Count() == Effects.All.Length);
        // Otomatik: mevsim ve özel günler
        A.Eq("winter", Effects.Season(new DateTime(2026, 12, 10)));
        A.Eq("rainbow", Effects.Season(new DateTime(2027, 4, 2)));
        A.Eq("sun", Effects.Season(new DateTime(2027, 7, 1)));
        A.Eq("leaves", Effects.Season(new DateTime(2026, 11, 26)));
        A.Eq("confetti", Effects.Season(new DateTime(2026, 12, 31)));
        A.Eq("hearts", Effects.Season(new DateTime(2027, 2, 14)));
        A.True(Effects.IsBackground("sun") && !Effects.IsBackground("hearts"));
        // Duygular
        A.Eq("hearts", Effects.Feeling("Sevgilime bir aşk mektubu yaz"));
        A.Eq("confetti", Effects.Feeling("Tebrikler, başardık!"));
        A.Eq("rain", Effects.Feeling("bugün moralim bozuk"));
        A.True(Effects.Feeling("README'yi düzelt") == null);

        var t0 = new DateTime(2027, 7, 1, 12, 0, 0);
        Effects.Reset();
        // Seçilen efekt her zaman görünür; kapalı hiç
        Prefs.Costume = "rainbow";
        A.Eq("rainbow", Effects.Visible(t0, false)!.Value.Id);
        Prefs.Costume = "off";
        A.True(Effects.Visible(t0, true) == null);
        A.True(Effects.Hear("seni seviyorum", t0) == null);   // otomatik değilken dinlemez
        // Otomatik: boştayken görünmez, bir şey olunca mevsimin efekti, boşta kalınca söner
        Prefs.Costume = "auto";
        A.True(Effects.Visible(t0, false) == null);
        A.Eq("sun", Effects.Visible(t0, true)!.Value.Id);
        A.Eq(1.0, Effects.Visible(t0.AddSeconds(20), false)!.Value.Alpha);
        A.True(Effects.Visible(t0.AddSeconds(30), false)!.Value.Alpha is > 0.4 and < 0.6);
        A.True(Effects.Visible(t0.AddSeconds(40), false) == null);
        // Sohbette aşk geçti: 30 sn kalpler
        A.Eq("hearts", Effects.Hear("Sevgilim için şiir", t0.AddSeconds(100))!);
        A.Eq("hearts", Effects.Visible(t0.AddSeconds(110), false)!.Value.Id);
        A.Eq("sun", Effects.Visible(t0.AddSeconds(131), false)!.Value.Id);
        A.True(Effects.WinterCostume(new DateTime(2027, 1, 10)) && !Effects.WinterCostume(new DateTime(2027, 7, 1)));
        // Ses çıkaran an: efekt canlanır, sonra söner
        Effects.Reset();
        Effects.Kick(1, t0);
        A.True(Effects.Energy(t0, false) > 0.99);
        A.True(Effects.Energy(t0.AddSeconds(1), false) is > 0.1 and < 0.3);
        A.True(Effects.Energy(t0.AddSeconds(5), false) < 0.01);
        A.True(Effects.Energy(t0.AddSeconds(60), true) is >= 0.1 and <= 0.34);
        A.Eq(1.0, Effects.Strength("Glass"));
        Effects.Reset();
    }

    public static void EffectsByChatTopic()
    {
        // Her konunun efekti listede var
        A.True(Effects.Topics.All(t => Effects.All.Any(e => e.Id == t.Effect)));
        A.Eq(" istanbul  kod  ", Effects.Fold("İSTANBUL (Kod)"));
        A.Eq("spotlights", Effects.Topic("SCAM OR LEGIT video konsepti"));
        A.Eq("code", Effects.Topic("Düzenliyor: RobotView.swift +12 −3"));
        A.Eq("notes", Effects.Topic("Yeni şarkı sözleri ve melodi"));
        A.Eq("pixels", Effects.Topic("Spark playable oyun reklamı"));
        A.Eq("coins", Effects.Topic("Aylık bütçe ve fiyat tablosu"));
        A.Eq("atoms", Effects.Topic("Kuantum fiziği nedir?"));
        A.True(Effects.Topic("performans ve description") == null);   // "orman", "script" kelime içinde eşleşmez
        A.True(Effects.Topic("README'yi düzelt") == null);

        var t0 = new DateTime(2027, 7, 1, 12, 0, 0);
        var oldCostume = Prefs.Costume;
        var oldTopic = Prefs.TopicEffects;
        Effects.Reset();
        Prefs.TopicEffects = true;
        // Sohbetin adı ve araç yazıları: konu birikir, tek bir araç yazısı konuyu değiştirmez
        Effects.Learn("claude/a", "SCAM OR LEGIT video konsepti", "Düşünüyor…");
        A.Eq("spotlights", Effects.ChatTopic("claude/a"));
        Effects.Learn("claude/a", null, "Düzenliyor: main.swift");
        A.Eq("spotlights", Effects.ChatTopic("claude/a"));
        Effects.Learn("claude/a", null, "Komut: swift build && git commit");
        A.Eq("code", Effects.ChatTopic("claude/a"));
        // Konusu belli olmayan sohbet: kendine özgü sabit seçim (Mac'te aynı)
        A.Eq(2383811112u, Effects.StableHash("claude/abc"));
        A.Eq("sun", Effects.ChatEffect("claude/abc", t0));
        A.Eq("aurora", Effects.ChatEffect("chatgpt/x-1", t0));
        A.Eq("code", Effects.ChatEffect("claude/a", t0));
        Prefs.Costume = "auto";
        A.Eq("code", Effects.Visible(t0, true, "claude/a")!.Value.Id);
        A.Eq("sun", Effects.Visible(t0, true)!.Value.Id);
        Prefs.TopicEffects = false;
        A.True(Effects.ChatEffect("claude/a", t0) == null);
        A.Eq("sun", Effects.Visible(t0, true, "claude/a")!.Value.Id);
        Prefs.TopicEffects = true;

        // Yumuşak geçiş: yeni efekt belirir, eskisi söner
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

        Prefs.Costume = oldCostume;
        Prefs.TopicEffects = oldTopic;
        Effects.Reset();
    }
}
