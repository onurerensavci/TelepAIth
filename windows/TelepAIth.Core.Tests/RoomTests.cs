using TelepAIth.Core;

public static partial class Tests
{
    public static void OutfitsParseAndColors()
    {
        A.Eq(269, Outfits.All.Count);
        // Kıyafetler 5 grupta, hepsi bir grupta; diğer yuvalar grupsuz; en geç kıyafet seviye 28
        A.Eq(5, Outfits.Sections("neck").Count);
        A.Eq(61, Outfits.Sections("neck").Sum(x => x.Items.Count));
        A.True(Outfits.Sections("head").Count == 1 && Outfits.Sections("head")[0].Items.Count == 56);
        foreach (var slot in new[] { "eyes", "side" }) A.Eq(50, Outfits.All.Count(i => i.Slot == slot));
        A.Eq(52, Outfits.All.Count(i => i.Slot == "face"));
        A.Eq(28, Outfits.All.Where(i => i.Slot == "neck").Max(i => i.Level));
        // Kıyafetler: kraliyet pelerini + 60 (0.29: 10, 0.30: 50); eski boyunluklar yerine gelen kıyafete gider
        A.Eq(61, Outfits.All.Count(i => i.Slot == "neck"));
        A.Eq("flannel", Outfits.Find("scarf")!.Id);
        A.Eq("neonjacket", Outfits.Find("camera")!.Id);
        A.Eq(234, Outfits.All.Count(i => i.Type == "" || i.Type == null));
        A.Eq("Kıyafet", Outfits.SlotName("neck"));
        // Şapka deliği alındaki ışığa birebir oturur (yeşil yuvarlak r 2,5)
        A.True(Outfits.LedHole == (50, 22.5, 2.5));
        A.True(Outfits.All.All(i => Outfits.Slots.Contains(i.Slot) && i.Shapes.Count > 0 && i.Name.Length > 0));
        A.True(Outfits.All.Select(i => i.Id).Distinct().Count() == Outfits.All.Count);
        // Başarımla açılan parçaların başarımı var
        A.True(Outfits.All.Where(i => i.Achievement != null).All(i => Achievements.Find(i.Achievement!) != null));
        var (c, a) = Outfits.Color("#FF8FB180", new Rgb(0, 0, 0));
        A.True(c == new Rgb(0xFF, 0x8F, 0xB1) && Math.Abs(a - 0x80 / 255.0) < 0.001);
        A.True(Outfits.Color("theme", new Rgb(10, 20, 30)).Color == new Rgb(10, 20, 30));
        A.True(Outfits.Color("theme-dark", new Rgb(100, 100, 100)).Color == new Rgb(72, 72, 72));
        // Işık geçişleri (3B görünüm) okunuyor
        A.True(Outfits.Find("beanie")!.Shapes.Any(sh => sh.Fill?.Radial is { Length: 3 } && sh.Fill.Stops.Count >= 2));
        A.True(Outfits.Find("crown")!.Shapes.Any(sh => sh.Fill?.Linear is { Length: 4 }));
        // Hareketler: ponpon sallanır, buhar yükselip söner
        var sway = Outfits.Find("beanie")!.Shapes.First(sh => sh.Anim != null).Anim!;
        A.Eq("sway", sway.Kind);
        A.True(Math.Abs(sway.At(0.25 / sway.Speed).Rotate - sway.Amount) < 0.001);
        var rise = Outfits.Find("gramophone")!.Shapes.First(sh => sh.Anim?.Kind == "rise").Anim!;
        A.True(Math.Abs(rise.At(0.5 / rise.Speed).Dy + rise.Amount / 2) < 0.001 && Math.Abs(rise.At(0.5 / rise.Speed).Opacity - 1) < 0.001);
        var twinkle = new OutfitAnim("twinkle", 1, 1, 0, null);
        A.True(twinkle.At(0.1).Opacity > 0.99 && twinkle.At(0.5).Opacity == 0);
    }

    public static void LevelsGrow()
    {
        A.Eq(1, Levels.Level(0));
        A.Eq(1, Levels.Level(39));
        A.Eq(2, Levels.Level(40));
        A.Eq(3, Levels.Level(120));
        A.Eq(10, Levels.Level(1800));
        A.Eq(9, Levels.Level(1799));
        A.Eq(30, Levels.Level(17400));
        var p = new ProgressData { Turns = 18 };   // 180 XP: seviye 3 (120), sonrakine (240) 60
        A.Eq(3, Levels.Level(p));
        A.Eq(60L, Levels.Next(p).Left);
        A.Eq(0.5, Levels.Next(p).Fraction);
    }

    public static void ProgressStreaksAndNews()
    {
        var file = Path.Combine(Path.GetTempPath(), "tp-progress-" + Guid.NewGuid() + ".json");
        var pr = new Progress(file);
        var day = new DateTime(2026, 11, 20, 1, 30, 0);
        pr.Turn("claude", 120, 5, 2, day, 1);
        pr.Turn("gpt", 30, 0, 0, day.AddHours(1), 2);
        pr.Turn("claude", 60, 1, 1, day.AddDays(1).AddHours(10), 1);
        pr.Turn("claude", 60, 1, 1, day.AddDays(3).AddHours(10), 1);   // seri bozuldu
        pr.Parallel(3);
        pr.Parallel(2);
        var d = pr.Snapshot();
        A.Eq(4, d.Turns);
        A.Eq(3, d.ActiveDays);
        A.Eq(1, d.Streak);
        A.Eq(2, d.BestStreak);
        A.Eq(2, d.NightTurns);
        A.Eq(3, d.MaxParallel);
        A.Eq(2, d.Sources.Count);
        var news = pr.TakeNews();
        A.True(news.Achievements.Any(a => a.Id == "hello") && news.Achievements.Any(a => a.Id == "lead") && news.Achievements.Any(a => a.Id == "polyglot"));
        A.True(pr.TakeNews().Achievements.Count == 0);   // bir kez
        // Kayıttan geri okunur
        A.Eq(4, new Progress(file).Snapshot().Turns);
        File.Delete(file);
        // Parça açılması
        var cap = Outfits.Find("beanie")!;
        A.True(!Outfits.Unlocked(cap, new ProgressData()));
        A.True(Outfits.Unlocked(cap, new ProgressData { Turns = 30 }));   // 300 XP = seviye 3
        A.True(Outfits.UnlockHint(Outfits.Find("flannel")!).Contains("Erkenci"));
    }

    public static void OutfitTypesAndNews()
    {
        // 7 tip × 5 parça: her yuvadan bir tane; ilk altısında biri gizli ödül, Teknolog'da gizli ödül yok
        A.Eq(7, Outfits.Types.Length);
        foreach (var t in Outfits.Types)
        {
            var items = Outfits.ItemsOf(t.Id);
            A.True(items.Select(i => i.Slot).OrderBy(x => x).SequenceEqual(Outfits.Slots.OrderBy(x => x)), t.Id);
            if (t.Id == "techie") { A.Eq(0, items.Count(i => i.Legendary)); A.True(items.All(i => i.Achievement == null && i.Level > 0), "teknolog seviyeyle"); continue; }
            A.Eq(1, items.Count(i => i.Legendary));
            A.True(items.First(i => i.Legendary).Achievement == null, t.Id);   // gizli ödül seviyeyle açılır
        }
        var p = new ProgressData();
        A.Eq("Gizli ödül", Outfits.DisplayName(Outfits.Find("crown")!, p));
        A.True(!Outfits.TypeComplete("coder", p));
        // Yeni açılanlar: ilk seferde sessizce kaydedilir, sonra yeni açılanlar bir kez söylenir
        var file = Path.Combine(Path.GetTempPath(), "tp-progress-" + Guid.NewGuid() + ".json");
        var pr = new Progress(file);
        A.True(pr.TakeOutfitNews().Items.Count == 0);
        for (var i = 0; i < 30; i++) pr.Turn("claude", 60, 1, 1, DateTime.Now, 1);
        var news = pr.TakeOutfitNews();
        A.True(news.Items.Any(i => i.Id == "beanie") && news.Items.Any(i => i.Id == "hoodie"));
        A.True(pr.TakeOutfitNews().Items.Count == 0);
        File.Delete(file);
        var lines = Outfits.NewsLines(news.Items, new List<OutfitType> { Outfits.FindType("king")! });
        A.True(lines[0].StartsWith("🎉 Gardıropta açıldı: "));
        A.True(lines[^1].Contains("Kral tipi tamamlandı"));
        A.True(Outfits.NewsLines(new List<OutfitItem> { Outfits.Find("crown")! }, new()).First().Contains("Gizli ödül açıldı: Taç"));
        p = new ProgressData { Turns = 5000, Edits = 5000, CiPassed = 30, EarlyTurns = 10, MaxParallel = 3, Sources = new() { "claude", "gpt" } };
        A.True(Outfits.TypeComplete("coder", p));
    }

    public static void EffortByProject()
    {
        var file = Path.Combine(Path.GetTempPath(), "tp-stats-" + Guid.NewGuid() + ".json");
        var st = new DailyStats(file);
        var today = new DateTime(2026, 11, 26, 12, 0, 0);
        st.RecordTurn("claude", 3600, 3, 2, today, "shop");
        st.RecordTurn("claude", 1800, 3, 2, today.AddDays(-1), "api");
        st.RecordTurn("gpt", 1800, 0, 0, today.AddDays(-2), null);
        st.RecordTurn("claude", 999, 0, 0, today.AddDays(-40), "old");
        var e = new DailyStats(file).Effort(today, 30);   // kayıttan okununca projeler kalır
        A.Eq(30, e.Days.Count);
        A.Eq("2026-11-26", e.Days[^1].Day);
        A.Eq(7200.0, e.TotalSeconds);
        A.Eq(3, e.TotalTurns);
        A.Eq("shop", e.Projects[0].Name);
        A.Eq(2, e.Projects.Count);
        A.True(Math.Abs(e.Projects[0].Share - 2.0 / 3) < 0.001);
        A.True(e.Headline(30).Contains("2 sa"), e.Headline(30));
        A.True(e.TopLine!.Contains("shop"));
        A.Eq(5400.0, e.BySource["claude"]);
        // Tüm zamanlar: ilk kayıtlı günden (40 gün önce) bugüne
        var all = st.Effort(today, 0);
        A.Eq(41, all.Days.Count);
        A.Eq(3, all.Projects.Count);
        A.True(all.Headline(0).StartsWith("Şimdiye kadar"), all.Headline(0));
        File.Delete(file);
    }
}

public static partial class Tests
{
    public static void SpeechPunctuation()
    {
        Lang.Set(Language.Tr);
        // Anlatıcı cümlesi: büyük harf, sonda nokta; var olan noktalama bozulmaz
        A.Eq("İncelemeye başlıyorum.", Phrasing.Sentence("incelemeye başlıyorum"));
        A.Eq("Testler geçti!", Phrasing.Sentence("Testler geçti!"));
        A.Eq("Bekliyorum…", Phrasing.Sentence("bekliyorum ..."));
        A.Eq("Dosyaları okudum, şimdi düzeltiyorum.", Phrasing.Sentence("dosyaları okudum,şimdi düzeltiyorum ,"));
        A.Eq("npm test çalışıyor.", Phrasing.Sentence("npm test çalışıyor"));
        A.Eq("0.32.1 yayında: sapsız gözlükler.", Phrasing.Sentence("0.32.1 yayında: sapsız gözlükler"));
        A.Eq("Bitti (3 dosya).", Phrasing.Sentence("  Bitti   (3 dosya) "));
        A.Eq("Önemli nokta burada.", Phrasing.Sentence("**Önemli** nokta `burada`"));
        Lang.Set(Language.En);
        A.Eq("Installing packages.", Phrasing.Sentence("installing packages"));
        Lang.Set(Language.Tr);
        // Balondaki her yazı: güvenli temizlik, etiketlere nokta eklenmez, komut ve dosya adları bozulmaz
        A.Eq("Kod düzenliyor", Phrasing.Tidy("Kod düzenliyor"));
        A.Eq("💻 Komut: go test ./... -run x,y", Phrasing.Tidy("💻 Komut: go test ./... -run x,y"));
        A.Eq("Tamam, bitti!", Phrasing.Tidy("Tamam , bitti !!"));
        A.Eq("Düşünüyor…\n«merhaba»", Phrasing.Tidy("Düşünüyor...\n\n«merhaba»"));
        A.Eq("Okuyor: Room.swift", Phrasing.Tidy("Okuyor: Room.swift"));
        // Balon: her satır noktalamayla biter; zaten bitenlere, emojilere ve sayılara dokunulmaz
        A.Eq("🔄 Arkada çalışıyor.", Phrasing.Finish("🔄 Arkada çalışıyor"));
        A.Eq("Kod düzenliyor.", Phrasing.Finish("Kod düzenliyor "));
        A.Eq("Bitti!", Phrasing.Finish("Bitti!"));
        A.Eq("Düşünüyor…", Phrasing.Finish("Düşünüyor..."));
        A.Eq("Sıradaki:", Phrasing.Finish("Sıradaki:"));
        A.Eq("+12 −3", Phrasing.Finish("+12 −3"));
        A.Eq("Harika 🎉", Phrasing.Finish("Harika 🎉"));
        A.Eq("🏅 Yeni başarım: Gece kuşu.\n⭐ Seviye 3!", Phrasing.Finish("🏅 Yeni başarım: Gece kuşu\n⭐ Seviye 3!"));
        A.Eq("«Merhaba dünya».", Phrasing.Finish("«Merhaba dünya»"));
        // Kısaltma: kelime ortasından kesmez, "…" öncesinde boşluk ya da virgül bırakmaz
        A.Eq("Dosyaları okudum…", Text.Clip("Dosyaları okudum, şimdi düzeltiyorum", 22));
        A.Eq("kısa", Text.Clip("kısa", 22));
        A.Eq("abcdefghijklmnopqrs…", Text.Clip("abcdefghijklmnopqrstuvwxyz", 20));
        A.Eq("Merhaba dünya.", RobotModel.NarratorTitle("Merhaba dünya."));
    }

    public static void OnboardingReplayOnce()
    {
        // Yeni kuran görür; 0.33.0'a güncelleyen (sihirbazı daha önce bitirmiş) bir kez daha görür; sonra bir daha çıkmaz
        A.True(OnboardingReplay.Due(false, null));
        A.True(OnboardingReplay.Due(true, null));
        A.True(!OnboardingReplay.Due(true, OnboardingReplay.Version));
    }

    public static void MenuTitlesCapitalized()
    {
        Lang.Set(Language.Tr);
        A.Eq("Robotun Odası", Text.MenuTitle("Robotun odası…"));
        A.Eq("Güncellemeleri Denetle", Text.MenuTitle("Güncellemeleri denetle…"));
        A.Eq("Robotu Bu Masaüstüne Getir", Text.MenuTitle("Robotu bu masaüstüne getir"));
        A.Eq("İzni Sıfırla ve Yeniden İste", Text.MenuTitle("İzni sıfırla ve yeniden iste"));
        A.Eq("Renkleri ve Kostümleri Yeniden Yükle", Text.MenuTitle("Renkleri ve kostümleri yeniden yükle"));
        A.Eq("⚠︎ Bildirimler macOS'ta Kapalı — Aç", Text.MenuTitle("⚠︎ Bildirimler macOS'ta kapalı — aç…"));
        A.Eq("Claude: İzin İstesin (İzin Ver / Reddet)", Text.MenuTitle("Claude: izin istesin (İzin ver / Reddet)"));
        A.Eq("1 Saat", Text.MenuTitle("1 saat"));
        Lang.Set(Language.En);
        A.Eq("Bring Robot to This Desktop", Text.MenuTitle("Bring robot to this desktop"));
        A.Eq("Robot's Room", Text.MenuTitle("Robot's room…"));
        Lang.Set(Language.Tr);
        // Yan menüdeki simge yazıları sohbet adı sayılmaz
        A.Eq("", SidebarChats.StripStatus("Includes an artifact"));
        A.Eq("Tarif", SidebarChats.StripStatus("Tarif, running"));
        var rows = SidebarChats.Parse(new[]
        {
            new SidebarItem("", "running", null, new RectD(0, 100, 8, 8)),
            new SidebarItem("Includes an artifact", "", null, new RectD(150, 100, 12, 12)),
            new SidebarItem("UGC video akışı", "", "https://claude.ai/chat/u1", new RectD(20, 96, 120, 16)),
        });
        A.Eq("UGC video akışı", rows[0].Row.Title);
        // Sohbetin içindeki yazılar (mesaj, mesaj düğmesi, kenar çubuğu düğmesi) sohbet sayılmaz: sadece bağlantısı olan satırlar
        var junk = SidebarChats.Parse(new[]
        {
            new SidebarItem("", "running", null, new RectD(300, 200, 8, 8)),
            new SidebarItem("You said: /Volumes/LaCie/spark", "", null, new RectD(320, 196, 300, 20)),
            new SidebarItem("", "running", null, new RectD(300, 260, 8, 8)),
            new SidebarItem("Show message actions for Claude", "", null, new RectD(320, 256, 30, 20)),
            new SidebarItem("", "running", null, new RectD(10, 10, 8, 8)),
            new SidebarItem("Sidebar", "", null, new RectD(30, 6, 30, 20)),
        });
        A.Eq(0, junk.Count);
        A.Eq("", SidebarChats.StripStatus("You said: merhaba"));
        A.Eq("Copywriting fikirleri", SidebarChats.StripStatus("Copywriting fikirleri"));
        // Düzenlemelerde satır farkı (+N −M)
        var ed = new System.Text.Json.Nodes.JsonObject { ["file_path"] = "/x/a.cs", ["old_string"] = "a\nb\nc", ["new_string"] = "a\nB\nB2\nc" };
        A.Eq((2, 1), ToolDescriber.DiffCounts("Edit", ed)!.Value);
        A.True(ToolDescriber.Describe("Edit", ed).Text.EndsWith("a.cs +2 −1"), ToolDescriber.Describe("Edit", ed).Text);
        A.Eq((3, 0), ToolDescriber.DiffCounts("Write", new System.Text.Json.Nodes.JsonObject { ["content"] = "x\ny\nz\n" })!.Value);
        var me = new System.Text.Json.Nodes.JsonObject { ["edits"] = new System.Text.Json.Nodes.JsonArray(
            new System.Text.Json.Nodes.JsonObject { ["old_string"] = "a", ["new_string"] = "b" },
            new System.Text.Json.Nodes.JsonObject { ["old_string"] = "c\nd", ["new_string"] = "" }) };
        A.Eq((1, 3), ToolDescriber.DiffCounts("MultiEdit", me)!.Value);
        // Sağ tık menüsü: varsayılan (gruplar arası çizgiler, sonda Ayarlar), gizle/göster, sürükle, çizgi ekle/sil, eski kayıt
        var (rmMain, rmMore) = RobotMenu.Parse(null);
        A.Eq("lock", rmMain[0]);
        A.Eq("settings", rmMain[^1]);
        A.Eq("screen", rmMain[4]);
        A.Eq("-", rmMain[5]);
        // Yeni "Ekran" satırı eski kayıtlarda kendi grubunun (Kilitle… Her zaman üstte) arkasına gelir
        var withScreen = RobotMenu.Parse("2|lock,mute,focus,ontop,-,room,-,settings|lock,mute,focus,ontop,room,settings").Main;
        A.Eq(withScreen.IndexOf("ontop") + 1, withScreen.IndexOf("screen"));
        // Ekran sabitleme: 1 ana ekran, sonra soldan sağa; olmayan numara otomatik
        var screens = new List<(double X, bool Primary)> { (1920, false), (0, true), (-1440, false) };
        A.True(ScreenPin.Order(screens).SequenceEqual(new[] { 1, 2, 0 }), "ana ekran önce, sonra soldan sağa");
        A.Eq(1, ScreenPin.Pinned(1, screens));
        A.Eq(0, ScreenPin.Pinned(3, screens));
        A.True(ScreenPin.Pinned(0, screens) == null && ScreenPin.Pinned(4, screens) == null, "otomatik ya da ekran yok");
        A.Eq(2, ScreenPin.Number(2, screens));
        // Kimlikle sabitleme: ekranlar yeniden dizilse de aynı ekran; takılı değilse geçici olarak ana ekran
        var ids = new List<string> { "B", "A", "C" };
        A.Eq(2, ScreenPin.Resolve("C", ids, screens));
        var moved = new List<(double X, bool Primary)> { (0, true), (2560, false), (-1920, false) };
        A.Eq(0, ScreenPin.Resolve("A", new List<string> { "A", "B", "C" }, moved));
        A.Eq(1, ScreenPin.Resolve("X", ids, screens));
        A.True(ScreenPin.Resolve("", ids, screens) == null && ScreenPin.Resolve("A", ids, new List<(double X, bool Primary)>()) == null, "otomatik ya da ekran yok");
        A.Eq(2, ScreenPin.SelectedNumber("C", ids, screens));
        A.Eq(0, ScreenPin.SelectedNumber(null, ids, screens));
        A.Eq(-1, ScreenPin.SelectedNumber("X", ids, screens));
        A.True(rmMore.SequenceEqual(new[] { "history", "diagnostics", "bug", "whatsnew", "hide" }), string.Join(",", rmMore));
        A.True(RobotMenu.Parse("2|lock,-,settings|lock,mute,settings").More.Contains("whatsnew"), "yeni Diğer satırı Diğer'e");
        // Neler yeni: maddenin başındaki emoji ayrılır
        A.Eq(("📎", "Dosya bırak"), WhatsNew.SplitIcon("📎 Dosya bırak"));
        A.Eq(((string?)null, "Dosya bırak"), WhatsNew.SplitIcon("Dosya bırak"));
        // Pencere sadece işaretli ("screen") sürümlerde; arada atlanan sürümler de listelenir
        A.True(WhatsNew.ScreenEntries("0.26.3", "0.27.0").Any(e => e.Version == "0.27.0"), "0.27.0 pencereli");
        A.True(WhatsNew.ScreenEntries("0.26.1", "0.27.0").Any(e => e.Version == "0.26.2"), "atlanan sürüm de listede");
        A.Eq(0, WhatsNew.ScreenEntries("0.26.2", "0.26.3").Count);
        A.True(!RobotMenu.Parse(null, extrasOff: true).Main.Contains("newchat"), "eski anahtar kapalıysa Diğer'de");
        var rm2 = RobotMenu.SetShown(rmMain, "lock", false);
        A.True(!rm2.Contains("lock"), "gizlendi");
        A.True(RobotMenu.SetShown(rm2, "settings", false).Contains("settings"), "Ayarlar gizlenemez");
        rm2 = RobotMenu.SetShown(rm2, "hide", true);
        A.Eq("hide", rm2[rm2.IndexOf("settings") - 2]);
        rm2 = RobotMenu.MoveTo(rm2, rm2.IndexOf("hide"), 0);
        A.Eq("hide", rm2[0]);
        var seps = rm2.Count(x => x == "-");
        rm2 = RobotMenu.AddSeparator(rm2);
        A.Eq(seps + 1, rm2.Count(x => x == "-"));
        rm2 = RobotMenu.RemoveAt(rm2, rm2.IndexOf("-"));
        A.Eq(seps, rm2.Count(x => x == "-"));
        var rmBack = RobotMenu.Parse(RobotMenu.Serialize(rm2));
        A.True(rmBack.Main.SequenceEqual(rm2) && rmBack.More.Contains("lock"), "kaydedip geri okunur");
        A.True(RobotMenu.Normalize(new[] { "-", "a", "-", "-", "b", "-" }).SequenceEqual(new[] { "a", "-", "b" }), "fazla çizgiler atılır");
        var old = RobotMenu.Parse("lock,mute,room|lock,mute,room,newchat");
        A.True(old.Main.SequenceEqual(new[] { "lock", "mute", "-", "room", "-", "settings" }) || old.Main.Contains("focus"), string.Join(",", old.Main));
        A.True(old.Main.Contains("focus") && old.Main.IndexOf("focus") < old.Main.IndexOf("settings"), "eski kayıtta bilinmeyen yeni satır Ayarlar'dan önce");
        // Odak turu: 25 dk çalış → 5 dk mola → biter
        var ft = new FocusTimer();
        var f0 = new DateTime(2026, 11, 30, 10, 0, 0);
        ft.Start(f0);
        A.Eq(25, ft.MinutesLeft(f0));
        A.Eq(FocusTimer.Change.None, ft.Tick(f0.AddMinutes(10)));
        A.Eq(FocusTimer.Change.WorkDone, ft.Tick(f0.AddMinutes(25)));
        A.Eq(FocusTimer.Phase.Break, ft.Current);
        A.Eq(FocusTimer.Change.BreakDone, ft.Tick(f0.AddMinutes(30)));
        A.Eq(FocusTimer.Phase.Off, ft.Current);
        // Haftalık özet: pazartesi 9'dan sonra, haftada bir
        A.True(WeeklyRecap.Due(new DateTime(2026, 11, 30, 9, 5, 0), null), "pazartesi");
        A.True(!WeeklyRecap.Due(new DateTime(2026, 11, 30, 9, 5, 0), "2026-11-30"), "bir kez");
        A.True(!WeeklyRecap.Due(new DateTime(2026, 12, 1, 9, 5, 0), null), "salı değil");
        var wk = new Effort(new[] { new EffortDay("2026-11-26", new Dictionary<string, double> { ["claude"] = 7200 }),
                                    new EffortDay("2026-11-27", new Dictionary<string, double> { ["claude"] = 600 }) },
                            new[] { new EffortProject("TelepAIth", 5000, 30, 0.42) }, new Dictionary<string, double> { ["claude"] = 7800 }, 7800, 63, 10);
        var wt = WeeklyRecap.Text(wk)!;
        A.True(wt.Contains("63") && wt.Contains("TelepAIth") && wt.Contains("perşembe") || wt.Contains("Thursday"), wt);
        // Otomatik güncelleme: sohbet çalışırken değil, 2 dakikadır sakinken
        var um = new RobotModel("claude");
        var ut = DateTime.Now;
        A.True(DisplayPicker.QuietForUpdate(new[] { um }, ut), "hiç sohbet yok: sakin");
        um.Apply(new AgentEvent("claude", "term-9", EventKind.Tool, RobotState.Running, "npm test"));
        um.Refresh(ut);
        A.True(!DisplayPicker.QuietForUpdate(new[] { um }, ut), "çalışırken güncelleme yok");
        A.True(DisplayPicker.QuietForUpdate(new[] { um }, ut.AddSeconds(121)), "2 dk sakin: güncellenebilir");
        // Çenedeki noktalar: en fazla 4, fazlası varsa 4. noktada "+"
        A.Eq((0, false), DisplayPicker.ExtrasDots(0));
        A.Eq((3, false), DisplayPicker.ExtrasDots(3));
        A.Eq((4, false), DisplayPicker.ExtrasDots(4));
        A.Eq((4, true), DisplayPicker.ExtrasDots(7));
        // Claude'un biçimi: durum sadece boşlukla, büyük harfle eklenir (kullanıcının günlüğündeki gerçek adlar)
        A.Eq(RobotState.Running, SidebarChats.StatusOf("SCAM OR LEGIT video konsepti Running"));
        A.Eq(RobotState.Running, SidebarChats.StatusOf("TelepAIth Running Includes an artifact"));
        A.Eq(RobotState.Waiting, SidebarChats.StatusOf("Spark Win Cash video Needs input"));
        A.True(SidebarChats.StatusOf("marathon running") == null, "küçük harf: adın parçası");
        A.True(SidebarChats.StatusOf("SCAM OR LEGIT video konsepti") == null);
        A.Eq("SCAM OR LEGIT video konsepti", SidebarChats.StripStatus("SCAM OR LEGIT video konsepti Running"));
        A.Eq("TelepAIth", SidebarChats.StripStatus("TelepAIth Running Includes an artifact"));
        A.Eq("marathon running", SidebarChats.StripStatus("marathon running"));
        var claudeRows = SidebarChats.Parse(new[]
        {
            new SidebarItem("SCAM OR LEGIT video konsepti Running", "", null, new RectD(10, 100, 240, 28)),
            new SidebarItem("Spark Win Cash video", "", null, new RectD(10, 130, 240, 28)),
            new SidebarItem("TelepAIth Running Includes an artifact", "", null, new RectD(10, 160, 240, 28)),
        });
        A.Eq(2, claudeRows.Count);
        A.True(claudeRows.Any(r => r.Row.Title == "SCAM OR LEGIT video konsepti" && r.Row.State == RobotState.Running));
        A.True(claudeRows.Any(r => r.Row.Title == "TelepAIth" && r.Row.State == RobotState.Running));
        // Claude'un adın sonuna eklediği işaretler temizlenir
        A.Eq("TelepAIth", SidebarChats.StripStatus("TelepAIth Includes an artifact"));
        A.Eq("Tarif", SidebarChats.StripStatus("Tarif, Starred · running"));
        A.Eq("Includes an artifact", SidebarChats.StripDecorations("Includes an artifact"));   // tek başına: ad değil, dokunma (gürültü filtresi eler)
        // Claude sohbetleri resmî bağlantıyla açılır
        A.Eq("claude://claude.ai/chat/0b6a5e2c-1d2f-4c3b-9a8e-123456789abc", SidebarChats.DeepLink("https://claude.ai/chat/0b6a5e2c-1d2f-4c3b-9a8e-123456789abc?x=1"));
        A.True(SidebarChats.DeepLink("https://claude.ai/recents") == null);
        A.True(SidebarChats.DeepLink("https://chatgpt.com/c/0b6a5e2c-1d2f") == null);
        A.True(SidebarChats.DeepLink(null) == null);
        // Açık sohbetin adı: adresi eşleşen bağlantı; yoksa seçili bağlantı; yoksa seçili satır (sekmeler sayılmaz)
        var side = new[]
        {
            new SidebarItem("Chats", "", "https://claude.ai/recents", new RectD(0, 0, 100, 20), true),
            new SidebarItem("Code", "", null, new RectD(0, 30, 100, 20), true),
            new SidebarItem("Video kurgusu", "", "https://claude.ai/chat/aaa", new RectD(0, 60, 100, 20)),
        };
        A.Eq("Video kurgusu", SidebarChats.CurrentTitle(side, "https://claude.ai/chat/aaa"));
        A.True(SidebarChats.CurrentTitle(side, null) == null);
        // Gerçek hata (günlükten): Claude'un "…bekliyor" diye biten cevabı sohbet satırı sanılıyordu
        var reply = new SidebarItem("içinde üç versiyonu kurdum: bir T, iki Spark. Hepsi 1080×1920, 30 fps, tam 60 sn. Render almadım, onay bekliyor", "", null, new RectD(300, 400, 500, 20));
        A.Eq(0, SidebarChats.Parse(new[] { reply }).Count);   // uzun metin: mesaj, sohbet adı değil
        var navRow = new SidebarItem("Spark videoları · running", "", null, new RectD(10, 100, 200, 20));
        var picked = SidebarChats.PickSidebar(new[] { (navRow, true, false), (reply, false, true), (new SidebarItem("Sidebar", "", null, new RectD(0, 0, 10, 10)), false, false) });
        A.True(picked.ViaNav && picked.Items.Count == 1 && picked.Items[0].Name == navRow.Name);
        var noNav = SidebarChats.PickSidebar(new[] { (navRow, false, false), (reply, false, true) });
        A.True(!noNav.ViaNav && noNav.Items.Count == 1);   // gezinme bölümü yoksa sohbet içeriği yine sayılmaz
        A.True(SidebarChats.IsNavigation("AXLandmarkNavigation", "") && SidebarChats.IsNavigation("navigation", "") && SidebarChats.IsNavigation("", "Sidebar"));
        A.True(!SidebarChats.IsNavigation("group", "Mesajlar") && SidebarChats.IsMainContent("AXLandmarkMain") && SidebarChats.IsMainContent("main"));
        var code = new[] { new SidebarItem("Klasördeki üç versiyonu karşılaştır", "", null, new RectD(0, 0, 200, 20), true) };
        A.Eq("Klasördeki üç versiyonu karşılaştır", SidebarChats.CurrentTitle(code, null));
    }
}
