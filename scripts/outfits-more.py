# Gardırobun kıyafet dışındaki yuvaları için ek parçalar (0.32.0): baş, gözlük, yüz ve yan yuvası 50'şer parçaya çıkar.
# outfits-design.py bu dosyayı kendi ad alanında çalıştırır (P, E, R, A, lin, rad… oradan gelir).
# Parçalar listeye yazıldıkları sırayla açılır: seviyeler 2…30 arasına eşit yayılır.
MORE={"head":[],"eyes":[],"face":[],"side":[]}
def _mk(slot): return lambda id,tr,en,shapes: MORE[slot].append((id,tr,en,shapes))
hh=_mk("head"); ey=_mk("eyes"); fa=_mk("face"); sd=_mk("side")

def g3(x1,y1,x2,y2,c1,c2,c3): return lin(x1,y1,x2,y2,(0,c1),(0.5,c2),(1,c3))
def ball(x,y,r,c1,c2,c3,ry=None): return E(x,y,r,ry or r,fill=rad(round(x-r*0.35,2),round(y-(ry or r)*0.4,2),round(r*1.5,2),(0,c1),(0.55,c2),(1,c3)))
def ell(cx,cy,rx,ry):
    kx=0.5523*rx; ky=0.5523*ry
    return (f"M {cx+rx:.2f},{cy:.2f} C {cx+rx:.2f},{cy+ky:.2f} {cx+kx:.2f},{cy+ry:.2f} {cx:.2f},{cy+ry:.2f} C {cx-kx:.2f},{cy+ry:.2f} {cx-rx:.2f},{cy+ky:.2f} {cx-rx:.2f},{cy:.2f} "
            f"C {cx-rx:.2f},{cy-ky:.2f} {cx-kx:.2f},{cy-ry:.2f} {cx:.2f},{cy-ry:.2f} C {cx+kx:.2f},{cy-ry:.2f} {cx+rx:.2f},{cy-ky:.2f} {cx+rx:.2f},{cy:.2f} Z")
def poly(pts): return "M "+" L ".join(f"{x:.2f},{y:.2f}" for x,y in pts)+" Z"
def ngon(cx,cy,r,n,rot=-90): return poly([(cx+r*math.cos(math.radians(rot+360*i/n)),cy+r*math.sin(math.radians(rot+360*i/n))) for i in range(n)])
def tw(x,y,r,c="#FFFFFF",o=0): return A(P(sparkle(x,y,r),fill=c),"twinkle",1,0.4,p=[x,y],o=o)
def M2(shapes): return shapes+mirror(shapes)
WHT=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#FFFFFF"),(1,"#D8D2E8"))
INK="#1A1826"

# =================================== BAŞ (38) ===================================
# Filiz: tepede iki yapraklı minik fidan
hh("sprout","Filiz","Sprout",[
  A(P("M 50,15.4 C 50,10 50,6 50,1.6",stroke="#3E9A4E",w=1.6),"sway",4,0.5,p=[50,15.4]),
  A(P("M 50,3 C 44,2.6 39,-2 39.4,-8 C 46,-7.6 50,-3 50,3 Z",fill=g3(39,-8,50,3,"#B8F28A","#5CC85A","#2E8A3E")),"sway",4,0.5,p=[50,15.4]),
  A(P("M 50,1.6 C 55,1.6 61,-2.4 61.4,-9 C 54.6,-8.6 50,-4 50,1.6 Z",fill=g3(50,-9,61,2,"#D0FFA0","#6ED866","#2E8A3E")),"sway",4,0.5,p=[50,15.4]),
  E(50,15,5,1.6,fill="#6A4A2E"),
])
# Kedi kulakları: AI renginde kulaklar, içi pembe
hh("catears","Kedi kulakları","Cat ears",M2([
  P("M 15.4,22 C 15,12 17,2 20.6,-3.4 C 28,2 35.6,9 40.6,15.6 Z",fill=g3(15,-3,40,22,"theme-light","theme","theme-dark")),
  P("M 19.6,17.4 C 19.4,10.6 20.4,5 22,1.6 C 26.6,5.6 31,10 34.4,14.4 Z",fill=g3(19,2,34,17,"#FFC4D2","#FF94B0","#E0608A")),
]))
# Fiyonk: tepede kocaman puantiyeli kurdele
hh("bow","Fiyonk","Bow",[
  *M2([P("M 50,5 C 40,-9 22,-11 20,-1 C 18.6,9 21,17.6 27,18.6 C 37,17 46,13 50,9 Z",fill=g3(20,-10,50,18,"#FF8AA8","#F0406A","#A81A44")),
       P("M 47,6.6 C 40,2 33,0 27,0.6",stroke="#00000030",w=0.8),
       E(30,5,1.5,1.5,fill="#FFFFFFCC"), E(36,11,1.3,1.3,fill="#FFFFFFCC"), E(38.6,2.4,1.2,1.2,fill="#FFFFFFCC"), E(27,12.6,1.2,1.2,fill="#FFFFFFCC")]),
  R(44.6,1.4,10.8,11.6,4,fill=g3(44,1,56,13,"#FF9AB4","#E83866","#98143C")),
  P("M 47,4 C 48.4,2.8 51,2.6 52.6,3.4",stroke="#FFFFFF88",w=0.9),
])
# Balıkçı şapkası
hh("bucket","Balıkçı şapkası","Bucket hat",[
  P("M 7,17.6 C 18,9.6 82,9.6 93,17.6 C 80,20 20,20 7,17.6 Z",fill=g3(7,10,93,20,"#F4E6BE","#D9C088","#A68848")),
  P("M 24,13.4 C 25,-7 75,-7 76,13.4 C 62,10.8 38,10.8 24,13.4 Z",fill=rad(42,-1,42,(0,"#FFF6DA"),(0.6,"#E8D29E"),(1,"#B4945A"))),
  P("M 24.6,9.2 C 38,6.4 62,6.4 75.4,9.2",stroke="theme",w=2.6),
  P("M 13,16.6 C 30,13.6 70,13.6 87,16.6",stroke="#8A6E3A55",w=0.6),
  P("M 31,8.6 C 32,4 37,1.4 44,1",stroke="#FFFFFF77",w=1.1),
])
# Uyku külahı: ucu yana sarkan çizgili külah
hh("nightcap","Uyku külahı","Nightcap",[
  P("M 15,18 C 20,-4 46,-16 64,-10 C 78,-5.6 90,2 97,13.4 C 90,8 82,5.6 74,6.4 C 80,10 84,14 85,18 C 62,13.6 38,13.6 15,18 Z",fill=g3(15,-12,97,18,"#9AB8FF","#4A6EDC","#22388E")),
  P("M 26,5.6 C 30,9 32,12 33,15 M 40,-3.4 C 45,2 48,8 49,13.6 M 56,-8.6 C 61,-2 64,6 65,14.4 M 72,-5.6 C 76,-1 78.6,3 80,7",stroke="#FFFFFF66",w=1.6),
  P("M 14.6,17.6 C 36,12.6 64,12.6 85.4,17.6",stroke=WHT(14,12,86,19),w=5),
  A(ball(98,16,4.6,"#FFFFFF","#F0ECF8","#B8B0CC"),"sway",5,0.6,p=[90,6]),
])
# Kulak ısıtıcı: tüylü kulaklıklar
hh("earmuffs","Kulak ısıtıcı","Earmuffs",[
  P("M 6,44 C 4,6 96,6 94,44",stroke=g3(6,8,94,44,"#8C88AA","#5A5674","#3C3954"),w=3),
  *M2([ball(4.6,49,9.6,"#FFFFFF","theme-light","theme"),
       P("M -1,44 C 1,41.6 4,40.6 7,41",stroke="#FFFFFFAA",w=1.2),
       E(4.6,49,9.6,9.6,stroke="#FFFFFF55",w=1.4)]),
])
# Ayıcık kulakları
hh("bearears","Ayıcık kulakları","Bear ears",M2([
  ball(22,9,10,"#C89A6A","#9A6A3E","#5E3C1E"),
  ball(22.6,10.4,5.6,"#FFE0C0","#F0BE94","#C88E62"),
]))
# Tavşan kulakları: biri hafif kıvrık
hh("bunnyears","Tavşan kulakları","Bunny ears",[
  A(P("M 27,16 C 20,-2 24,-24 33,-26 C 41,-24 41,-4 39,15 Z",fill=g3(22,-26,41,16,"#FFFFFF","#F2EEF8","#C8C0DC")),"sway",3,0.4,p=[33,16]),
  A(P("M 30.6,12 C 27,-2 29,-17 33,-20 C 36.6,-17 37,-2 36,11.6 Z",fill=g3(28,-20,37,12,"#FFD0DC","#FF9EB8","#E86A90")),"sway",3,0.4,p=[33,16]),
  P("M 61,15 C 59,0 62,-12 70,-17 C 80,-21 90,-15 92,-7 C 86,-8 80,-7 75,-3 C 73,2 73.6,10 73,16 Z",fill=g3(59,-20,92,16,"#FFFFFF","#F2EEF8","#C8C0DC")),
  P("M 64.6,11.6 C 63.6,1 66,-8 72,-12 C 77,-14.6 83,-13 86.6,-10 C 80,-10 74.6,-7 71.6,-2.6 C 69.6,2 70,8 69.6,12.4 Z",fill=g3(63,-14,87,12,"#FFD0DC","#FF9EB8","#E86A90")),
])
# Şeytan boynuzları
hh("horns","Şeytan boynuzları","Devil horns",M2([
  P("M 19,19.4 C 12,10 12,-4 19,-13 C 20,-3 25,6 33,12.4 Z",fill=g3(12,-13,33,19,"#FF8A7A","#D8282E","#6E0A14")),
  P("M 18.6,-7 C 17.6,-1 18.6,5 21.6,10",stroke="#FFFFFF66",w=1),
]))
# Yapraklı elma: tepede kırmızı elma (hedef tahtası gibi)
hh("apple","Elma","Apple",[
  E(50,14.6,9,1.8,fill="#00000026"),
  P("M 50,-6 C 43,-10.4 35.4,-5 36,3.6 C 36.6,11.6 44,16.4 50,14 C 56,16.4 63.4,11.6 64,3.6 C 64.6,-5 57,-10.4 50,-6 Z",fill=rad(44,-3,22,(0,"#FF9A8A"),(0.5,"#E0303A"),(1,"#7E0C1A"))),
  P("M 50,-6 C 50,-9 51,-11.6 53,-13.4",stroke="#5A3A1E",w=1.4),
  P("M 52.4,-10.6 C 56,-15.4 62,-15.4 64.6,-12.6 C 61,-9 56,-8.6 52.4,-10.6 Z",fill=g3(52,-15,65,-9,"#B8F28A","#5CC85A","#2E8A3E")),
  P("M 40,-1.6 C 40.6,-4.4 42.6,-6 45,-6.4",stroke="#FFFFFFAA",w=1.3),
])
# Pervaneli şapka: renkli dilimler, tepede dönen pervane
PROP="M 18,17 C 18,-6 82,-6 82,17 C 66,13.6 34,13.6 18,17 Z"
hh("propeller","Pervaneli şapka","Propeller cap",[
  P(PROP,fill="#F0C02E"),
  P("M 18,17 C 18,4 26,-3.4 36,-6 C 34,2 33.6,8 34,14.4 C 28,15 22.6,16 18,17 Z",fill="#E5484D"),
  P("M 82,17 C 82,4 74,-3.4 64,-6 C 66,2 66.4,8 66,14.4 C 72,15 77.4,16 82,17 Z",fill="#3E7BEA"),
  P("M 36,-6 C 44,-9 56,-9 64,-6 C 66,2 66.4,8 66,14.4 C 56,13.4 44,13.4 34,14.4 C 33.6,8 34,2 36,-6 Z",fill="#3CB86A"),
  P(PROP,fill=rad(40,-2,50,(0,"#FFFFFF44"),(0.6,"#FFFFFF00"),(1,"#00000038"))),
  P("M 61,14 C 78,13.4 96,15.6 104,20.6 C 92,20.4 76,18.6 62,17.6 Z",fill=g3(60,13,104,21,"#F56A6E","#D8343A","#8E141C")),
  R(49,-13.6,2,6.4,0.6,fill="#6E6A88"),
  A(E(41.6,-14,8.6,2.2,fill=g3(33,-16,50,-12,"#FF9AA0","#E5484D","#9A1A24")),"sway",16,2.4,p=[50,-14]),
  A(E(58.4,-14,8.6,2.2,fill=g3(50,-16,67,-12,"#A8D4FF","#3E9BFF","#1A55A8")),"sway",16,2.4,p=[50,-14]),
  ball(50,-14,2.2,"#FFF6C8","#F7CC4A","#A8701A"),
])
# Hasır şapka: düz tepeli, lacivert-kırmızı şeritli
hh("boater","Hasır şapka","Straw boater",[
  E(50,14,35,4.2,fill=g3(15,10,85,18,"#FFF0B8","#E8C870","#A8822E")),
  P("M 16,14 C 30,16.4 70,16.4 84,14",stroke="#8A6A2255",w=0.7),
  R(31,-1,38,14,2,fill=g3(31,0,69,0,"#FFF4C8","#EBCF7C","#B89038")),
  E(50,-1,19,2.6,fill=g3(31,-3,69,1,"#FFF8D8","#F0D88A","#C8A248")),
  R(31,6,38,6.4,0,fill=lin(0,6,0,12.4,(0,"#22377A"),(0.48,"#22377A"),(0.5,"#D8343A"),(1,"#D8343A"))),
  P(vlines("M 31,-1 L 69,-1 L 69,6 L 31,6 Z",[36,41,46,54,59,64],pad=0.6),stroke="#8A6A2244",w=0.5),
  P("M 34,1 L 34,5",stroke="#FFFFFF77",w=1.2),
])
# Bandana: düğümlü kırmızı bandana, beyaz desenli
hh("bandana","Bandana","Bandana",[
  P("M 86,17 C 96,13 104,15 106,21 C 100,20 95,21 91,23.6 Z M 87,19 C 95,23 99,29 98,35 C 93,31 89,27 85,24 Z",fill=g3(85,13,106,35,"#F0585E","#C8242E","#7A0E18")),
  P("M 12.6,24 C 13,-1 87,-1 87.4,24 C 70,16.6 30,16.6 12.6,24 Z",fill=rad(40,6,50,(0,"#FF7A7E"),(0.55,"#D8303A"),(1,"#84101C"))),
  *[s for x,y in [(26,11),(38,6),(50,4.6),(62,6),(74,11),(32,15),(44,11.6),(56,11.6),(68,15)] for s in [E(x,y,1.5,1.5,stroke="#FFFFFFCC",w=0.6),E(x,y,0.5,0.5,fill="#FFFFFF")]],
  ball(87,19.6,3,"#F0585E","#C8242E","#7A0E18"),
])
# Hemşire kepi
hh("nursecap","Hemşire kepi","Nurse cap",[
  P("M 27,15.4 L 30.6,-1 C 42,-5 58,-5 69.4,-1 L 73,15.4 C 60,12.4 40,12.4 27,15.4 Z",fill=g3(27,-4,73,16,"#FFFFFF","#F2EFF8","#C4BEDA")),
  P("M 29,10 C 42,7 58,7 71,10",stroke="#00000022",w=0.7),
  P("M 47.6,-0.6 L 52.4,-0.6 L 52.4,2.2 L 55.2,2.2 L 55.2,6.2 L 52.4,6.2 L 52.4,9 L 47.6,9 L 47.6,6.2 L 44.8,6.2 L 44.8,2.2 L 47.6,2.2 Z",fill=g3(44,-1,56,9,"#FF7A7E","#E0303A","#A0141E")),
])
# Denizci beresi
hh("sailorhat","Denizci beresi","Sailor hat",[
  P("M 29,6 C 31,-8 69,-8 71,6 Z",fill=g3(29,-6,71,6,"#FFFFFF","#F4F1FA","#CFC9E0")),
  P("M 21,15.6 C 20,7 24,3 29,2.6 C 42,5.4 58,5.4 71,2.6 C 76,3 80,7 79,15.6 C 62,12.4 38,12.4 21,15.6 Z",fill=g3(20,2,80,16,"#FFFFFF","#EFECF6","#BDB6D2")),
  P("M 21.4,11.6 C 38,8.6 62,8.6 78.6,11.6",stroke="#22377A",w=1.6),
  P("M 50,-4.6 L 50,2.4 M 47,-2.6 L 53,-2.6 M 46,0.4 C 47,3.4 53,3.4 54,0.4",stroke="#22377A",w=1), E(50,-5.4,1,1,stroke="#22377A",w=0.8),
])
# Fes
hh("fez","Fes","Fez",[
  P("M 33,15 L 36.6,-9 L 63.4,-9 L 67,15 C 56,12.6 44,12.6 33,15 Z",fill=g3(33,0,67,0,"#F0585E","#C01E2A","#6E0A14")),
  E(50,-9,13.4,2.4,fill=g3(36,-11,64,-7,"#F87A7E","#D0303A","#8E1420")),
  P("M 50,-9 C 58,-10 66,-8 69,-4 L 70,6",stroke="#1A1826",w=0.9),
  A(P("M 68.6,6 L 71.4,6 L 72.4,14 L 67.6,14 Z",fill=g3(67,6,73,14,"#3C3954","#1A1826","#0A0A12")),"sway",6,0.6,p=[70,-4]),
  E(50,-9,1.4,0.8,fill="#1A1826"),
  P("M 37.6,-5 L 35.4,10",stroke="#FFFFFF44",w=1.2),
])
# Melon şapka
hh("bowler","Melon şapka","Bowler hat",[
  E(50,13.6,31,3.8,fill=g3(19,10,81,17,"#4A4A5A","#22222C","#0A0A10")),
  P("M 28,13 C 27,-13 73,-13 72,13 C 60,10.6 40,10.6 28,13 Z",fill=rad(42,-3,34,(0,"#5E5E72"),(0.5,"#26262E"),(1,"#0A0A10"))),
  P("M 28.2,8.4 C 40,6 60,6 71.8,8.4 L 72,12.6 C 60,10.4 40,10.4 28,12.6 Z",fill=g3(28,6,72,13,"theme-light","theme","theme-dark")),
  P("M 33,4.6 C 34,-1 39,-4.2 46,-4.8",stroke="#FFFFFF44",w=1.2),
  P("M 21,12.4 C 32,10.4 44,9.8 52,9.8",stroke="#FFFFFF2A",w=0.8),
])
# Fötr şapka: çukur tepeli, kuş tüylü
hh("fedora","Fötr şapka","Fedora",[
  P("M 12,13 C 22,18.6 78,18.6 88,13 C 84,9.4 74,9.6 68,10.4 L 32,10.4 C 26,9.6 16,9.4 12,13 Z",fill=g3(12,9,88,18,"#9A8E84","#6A5E56","#3A322C")),
  P("M 29,12 C 27,2 30,-10 40,-10.6 C 44,-10.6 47,-8 50,-8 C 53,-8 56,-10.6 60,-10.6 C 70,-10 73,2 71,12 C 60,9.6 40,9.6 29,12 Z",fill=rad(42,-4,34,(0,"#B4A89E"),(0.55,"#7A6E64"),(1,"#3E3630"))),
  P("M 50,-8 C 49,-4 49,0 50,4",stroke="#00000030",w=1.2),
  P("M 28.4,6.4 C 40,4 60,4 71.6,6.4 L 71.2,11.6 C 60,9.4 40,9.4 28.8,11.6 Z",fill="#2A2420"),
  P("M 64,7 C 68,0 74,-5 80,-6 C 78,0 73,6 66,9 Z",fill=g3(64,-6,80,9,"theme-light","theme","theme-dark")),
  P("M 65,8 C 69,3 73,-1 78,-4.6",stroke="#FFFFFF77",w=0.6),
])
# Kovboy şapkası
hh("cowboyhat","Kovboy şapkası","Cowboy hat",[
  P("M -5,10 C 4,20 28,17.4 50,17.4 C 72,17.4 96,20 105,10 C 96,7 84,12.4 70,13.4 L 30,13.4 C 16,12.4 4,7 -5,10 Z",fill=g3(-5,7,105,19,"#C8935A","#96602E","#5A3414")),
  P("M 29,15 C 26,-1 31,-12 41,-11 C 45,-10.4 47.6,-7 50,-7 C 52.4,-7 55,-10.4 59,-11 C 69,-12 74,-1 71,15 C 60,12.6 40,12.6 29,15 Z",fill=rad(42,-4,36,(0,"#E0AE74"),(0.55,"#A8703A"),(1,"#5E3616"))),
  P("M 50,-7 C 49,-3 49,1 50,5",stroke="#00000030",w=1.2),
  P("M 28.2,8.4 C 40,6 60,6 71.8,8.4 L 71.4,13.4 C 60,11.2 40,11.2 28.6,13.4 Z",fill="#3A2412"),
  P(star(50,9.6,2.6),fill=GOLD(47,7,53,12)),
  P("M 2,11.6 C 12,15 24,15.6 34,15.6",stroke="#FFFFFF33",w=0.9),
])
# Aşçı kepi
hh("toque","Aşçı kepi","Chef's hat",[
  ball(37,-5,12,"#FFFFFF","#F4F1FA","#C4BEDA"), ball(63,-5,12,"#FFFFFF","#F4F1FA","#C4BEDA"), ball(50,-11,13,"#FFFFFF","#F8F6FC","#CFC9E0"),
  R(31,1,38,14,2,fill=g3(31,0,69,0,"#FFFFFF","#F0EDF6","#BDB6D2")),
  P("M 37,3 L 37,13 M 43.4,3 L 43.4,13.6 M 50,3 L 50,13.8 M 56.6,3 L 56.6,13.6 M 63,3 L 63,13",stroke="#00000018",w=0.7),
  P("M 31,2 C 40,4 60,4 69,2",stroke="#00000022",w=0.8),
])
# Mezuniyet kepi
hh("gradcap","Mezuniyet kepi","Graduation cap",[
  P("M 30,15.4 L 30,6 C 40,9.4 60,9.4 70,6 L 70,15.4 C 58,12.6 42,12.6 30,15.4 Z",fill=g3(30,6,70,16,"#3C3954","#22202E","#0E0C16")),
  P("M 50,-9 L 93,2 L 50,12 L 7,2 Z",fill=g3(7,-9,93,12,"#4A4764","#26243A","#0E0C16")),
  P("M 50,-9 L 93,2 L 50,3.4 L 7,2 Z",fill="#FFFFFF14"),
  E(50,1.6,2.4,1.3,fill=GOLD(47,0,53,3)),
  P("M 50,1.6 L 81,5 L 81,15",stroke=GOLD(50,1,81,15),w=1),
  A(P("M 79.4,15 L 82.6,15 L 83.6,23 L 78.4,23 Z",fill=GOLD(78,15,84,23)),"sway",5,0.6,p=[81,5]),
])
# Baret
hh("hardhat","Baret","Hard hat",[
  P("M 9,15.6 C 28,11.6 72,11.6 91,15.6 C 92,18 90,19 87,19 C 62,15.6 38,15.6 13,19 C 10,19 8,18 9,15.6 Z",fill=g3(9,12,91,19,"#FFE46B","#F2B81E","#B07A0A")),
  P("M 18,15 C 18,-9 82,-9 82,15 C 62,11.8 38,11.8 18,15 Z",fill=rad(40,-2,46,(0,"#FFF1A0"),(0.55,"#F7C52E"),(1,"#B8820E"))),
  P("M 44.6,-2.6 C 46,-5 54,-5 55.4,-2.6 L 56,12 L 44,12 Z",fill=g3(44,-4,56,12,"#FFF6C0","#FFD84A","#D8A01E")),
  P("M 27,10 C 27,2 31,-2.4 36,-4 M 73,10 C 73,2 69,-2.4 64,-4",stroke="#00000022",w=1),
  P("M 25,9 C 26,3.6 30,0.4 36,-0.8",stroke="#FFFFFF88",w=1.2),
])
# İtfaiyeci miğferi
hh("firehat","İtfaiyeci miğferi","Fire helmet",[
  P("M -4,19 C 6,13 22,13 34,14 L 88,14 C 92,14.6 94,16.6 93,18.6 C 70,15.6 30,16.4 -4,19 Z",fill=g3(-4,13,93,19,"#F0585E","#C01E2A","#6E0A14")),
  P("M 19,15 C 19,-9 81,-9 81,15 C 62,11.8 38,11.8 19,15 Z",fill=rad(40,-2,46,(0,"#FF8A8E"),(0.55,"#D0242E"),(1,"#70101A"))),
  P("M 46,-3 C 47.6,-6 52.4,-6 54,-3 L 54.6,12 L 45.4,12 Z",fill=g3(45,-5,55,12,"#FF9A9E","#E0343E","#901420")),
  P("M 50,-1 L 57.4,1.6 C 57.4,8 54.6,11.6 50,13.4 C 45.4,11.6 42.6,8 42.6,1.6 Z",fill=GOLD(42,-1,58,13),stroke="#8F641866",w=0.5),
  digits("1",48.8,3.4,5.6,"#8E1424",1.3),
  P("M 25,9 C 26,3.6 30,0.4 36,-0.8",stroke="#FFFFFF77",w=1.2),
])
# Polis değil: postacı/kasket yerine — Viking miğferi
hh("viking","Viking miğferi","Viking helmet",[
  *M2([P("M 20,9 C 8,8 -3,-2 -2,-15 C 4,-7 11,-2 22,0 Z",fill=g3(-2,-15,22,9,"#FFFBEA","#E8DCB8","#A89468")),
       P("M 2,-8 C 6,-2 12,2 19,4",stroke="#00000022",w=0.8)]),
  P("M 18,16 C 18,-10 82,-10 82,16 C 62,12.6 38,12.6 18,16 Z",fill=rad(40,-2,46,(0,"#F4F2FA"),(0.5,"#A8A4BC"),(1,"#5A5674"))),
  P("M 46,-3.4 L 54,-3.4 L 54.6,13 L 45.4,13 Z",fill=g3(45,0,55,0,"#E8C25A","#C08A2A","#7A5214")),
  P("M 18.4,11.6 C 38,8.4 62,8.4 81.6,11.6 L 82,16 C 62,12.6 38,12.6 18,16 Z",fill=g3(18,8,82,16,"#F0D07A","#C08A2A","#7A5214")),
  *[stud(x,y,1.1) for x,y in [(24,12.6),(34,11),(66,11),(76,12.6),(50,-0.6),(50,5),(50,10.4)]],
  P("M 25,9 C 26,3.6 30,0 36,-1.4",stroke="#FFFFFF99",w=1.2),
])
# Noel şapkası
hh("santahat","Noel Baba şapkası","Santa hat",[
  P("M 15,18 C 18,-7 52,-19 76,-9 C 90,-3 98,8 99,18 L 94,19 C 91,10 84,5.6 76,5.6 C 82,9.4 85,14 85,18 C 62,13.6 38,13.6 15,18 Z",fill=g3(15,-14,99,19,"#FF7A7E","#D8242E","#84101C")),
  P("M 26,6 C 34,-4 48,-9 62,-9",stroke="#FFFFFF44",w=1.2),
  P("M 14.4,17.6 C 36,12.4 64,12.4 85.6,17.6",stroke=WHT(14,12,86,20),w=6.4),
  A(ball(97,21,5,"#FFFFFF","#F4F1FA","#B8B0CC"),"sway",5,0.6,p=[90,6]),
])
# Ren geyiği boynuzları
ANT="M 26,16 C 24,8 22,2 18,-4 M 21.6,3 C 16,3.4 11,1 8,-4 M 19.4,-1.6 C 20,-7 23,-11 27,-14 M 12.6,-0.4 C 9.6,-3.4 8.6,-7 9.4,-11"
hh("antlers","Ren geyiği boynuzları","Reindeer antlers",[
  *M2([P(ANT,stroke=g3(8,-14,27,16,"#C89A6A","#8E5E34","#4E3018"),w=3.2), P("M 25,13 C 23.6,7 21.6,2 18.6,-2.6",stroke="#FFFFFF44",w=0.8),
       P("M 24,20 C 16,17 11,12 10,6 C 17,7.6 23,11.6 27,17 Z",fill=g3(10,6,27,20,"#C89A6A","#9A6A3E","#5E3C1E"))]),
  A(ball(50,13,3.6,"#FFB0B0","#F0303E","#8E1018"),"beat",0.12,0.8,p=[50,13]),
])
# Lale devri değil: defne çelengi
def _leaf(x,y,a,l=7,w=2.6,c=("#D8F0A0","#6EBE5A","#2E7A3A")):
    return rotshape(P(f"M {x},{y} C {x+l*0.3},{y-w} {x+l*0.75},{y-w} {x+l},{y} C {x+l*0.75},{y+w} {x+l*0.3},{y+w} {x},{y} Z",fill=g3(x,y-w,x+l,y+w,*c)),a,x,y)
hh("laurel","Defne çelengi","Laurel wreath",M2([
  P("M 12,26 C 12,10 26,3 44,3",stroke="#A8822E",w=1),
  *[_leaf(x,y,a,7.4,2.4,("#FFF6C8","#F2C84A","#A8741A")) for x,y,a in [(12.4,23,-110),(13.4,16.6,-95),(16,11,-70),(20.6,7.4,-50),(26,5,-35),(32,3.8,-22),(38,3.2,-12)]],
  *[_leaf(x,y,a,6.4,2.2,("#FFFBE0","#F7D45A","#B8841E")) for x,y,a in [(13,20,-10),(15,13.6,10),(19,9.6,30),(24.6,6.6,50),(30.6,4.8,62),(36.6,3.8,72)]],
]))
# Tüylü saç bandı
hh("feather","Tüylü saç bandı","Feather headband",[
  P("M 70,15 C 68,0 74,-16 86,-22 C 90,-10 86,4 76,16 Z",fill=g3(68,-22,90,16,"#FFFFFF","#F0ECF8","#B8B0CC")),
  P("M 80.6,-14 C 86,-18 88,-20 86,-22 C 82.6,-20.4 80.6,-17.6 80.6,-14 Z",fill="#E5484D"), P("M 86,-22 C 89,-16 88.4,-9 85.6,-3 C 83,-6.6 81.4,-10.6 80.6,-14 C 83.6,-15.6 85.6,-18.6 86,-22 Z",fill="#2A1F4A"),
  P("M 73,15 C 75,2 79,-10 85,-20",stroke="#8C88AA",w=0.7),
  P("M 9.8,27 C 12,19.4 20,17 31,17 L 69,17 C 80,17 88,19.4 90.2,27",stroke=g3(10,15,90,27,"#F0D07A","#B8782A","#6E4414"),w=4.4),
  P("M 14,21.4 L 17.6,18.4 L 21.6,19.4 L 25.6,16.6 L 30,18 L 34,16 L 38,18 L 42,16 L 46,18 L 50,16 L 54,18 L 58,16 L 62,18 L 66,16 L 70,18 L 74.4,16.6 L 78.4,19.4 L 82.4,18.4 L 86,21.4",stroke="#4AE6D6",w=0.9),
  ball(73,17,2.4,"#A8FFF0","#2EC8B8","#0E6E66"),
])
# Taç değil: prenses tacı (tiara)
hh("tiara","Prenses tacı","Tiara",[
  P("M 22,16 C 30,10 40,8 50,8 C 60,8 70,10 78,16",stroke=SILVER(22,8,78,16),w=2),
  P("M 26,13.4 C 28,5 34,3 36,10 C 38,0 46,-5 50,-9 C 54,-5 62,0 64,10 C 66,3 72,5 74,13.4",stroke=SILVER(26,-9,74,14),w=1.5),
  gem(50,1.4,3.4,*SAPPH), gem(36.4,8.6,2,"#FFD0F0","#FF6AC8","#A0207A"), gem(63.6,8.6,2,"#FFD0F0","#FF6AC8","#A0207A"),
  E(50,-9.6,1.5,1.5,fill="#FFFFFF"), E(28,11.6,1.1,1.1,fill="#FFFFFF"), E(72,11.6,1.1,1.1,fill="#FFFFFF"),
  tw(57,-6,2.2), tw(41,2,1.5,"#FFFFFF",0.5),
])
# Tek boynuz
hh("unicorn","Tek boynuz","Unicorn horn",[
  *M2([P("M 24,17 C 22,10 24,5 28,2 C 32,6 34,11 33.6,15.4 Z",fill=g3(22,2,34,17,"#FFFFFF","#F2EEF8","#C8C0DC")), P("M 26.6,14.4 C 26,10.6 27,7.6 28.6,5.6 C 30.6,8.4 31,11.4 30.8,14 Z",fill="#FFB8D0")]),
  P("M 43.6,16 L 50,-24 L 56.4,16 C 54,14.6 46,14.6 43.6,16 Z",fill=lin(44,-24,56,16,(0,"#FFF6C8"),(0.35,"#FFC8E0"),(0.7,"#C8B0FF"),(1,"#9AD8FF"))),
  P("M 45,9.6 L 55.6,5.6 M 46.2,2.6 L 54.4,-1.4 M 47.4,-4.4 L 53.2,-7.4 M 48.6,-11.4 L 52,-13.4",stroke="#FFFFFFCC",w=1),
  *flower(41,15,2.6,"#FF9EC0","#FFE46B"), *flower(59,15,2.6,"#B8A0FF","#FFE46B"),
  tw(60,-14,2.4,"#FFFFFF"), tw(40,-6,1.6,"#FFF6C8",0.5),
])
# Mohikan: AI renginde dik saç
hh("mohawk","Mohikan","Mohawk",[
  P("M 33,16.6 L 35,0 L 39.6,7 L 42.4,-9 L 46.6,4 L 50,-15 L 53.4,4 L 57.6,-9 L 60.4,7 L 65,0 L 67,16.6 C 58,14.2 42,14.2 33,16.6 Z",fill=lin(0,-15,0,17,(0,"theme-light"),(0.5,"theme"),(1,"theme-dark"))),
  P("M 42.6,-5 L 44,10 M 50,-10 L 50,11 M 57.4,-5 L 56,10",stroke="#FFFFFF55",w=0.9),
  P("M 36,3 L 37,12 M 64,3 L 63,12",stroke="#00000026",w=0.9),
])
# Mantar şapkası
hh("mushroom","Mantar şapkası","Mushroom cap",[
  P("M 4,18 C 4,-19 96,-19 96,18 C 80,12.6 20,12.6 4,18 Z",fill=rad(38,-6,62,(0,"#FF8A7A"),(0.5,"#E0303A"),(1,"#84101C"))),
  P("M 4,18 C 20,12.6 80,12.6 96,18 C 80,16.4 20,16.4 4,18 Z",fill="#FFF1DC"),
  *[E(x,y,rx,ry,fill="#FFFFFFF0") for x,y,rx,ry in [(30,-2,6,5),(52,-8.6,5,3.6),(70,0.6,6.6,5),(16,8,4,3.4),(48,6,4.6,3.6),(86,9,3.6,3),(36,-11,3,2)]],
  P("M 14,8 C 18,0.6 27,-4.4 38,-6.4",stroke="#FFFFFF55",w=1.3),
])
# Ananas tepesi
hh("pineapple","Ananas tepesi","Pineapple top",[
  *[_leaf(50,16,a,l,w,c) for a,l,w,c in [(-150,22,4,("#7EC85A","#3E9A4E","#1E5A2E")),(-30,22,4,("#7EC85A","#3E9A4E","#1E5A2E")),(-130,28,4.4,("#9EDC6A","#4EAE52","#226A32")),(-50,28,4.4,("#9EDC6A","#4EAE52","#226A32")),
                                           (-112,33,4.6,("#B8F28A","#5CC85A","#2E8A3E")),(-68,33,4.6,("#B8F28A","#5CC85A","#2E8A3E")),(-90,38,5,("#D0FFA0","#6ED866","#2E8A3E"))]],
  P("M 50,14 L 50,-16",stroke="#FFFFFF44",w=0.8),
  E(50,15.4,9,2.4,fill=g3(41,13,59,18,"#FFE46B","#E8A82E","#A86A0E")),
])
# Sahanda yumurta
hh("egg","Sahanda yumurta","Fried egg",[
  P("M 17,19 C 9,9 26,1 35,6 C 42,-3 62,-3 68,5 C 80,0 93,10 84,19 C 76,13.6 66,20.6 58,16 C 50,12.6 40,20.6 32,16 C 26,13.6 21,19.6 17,19 Z",fill=g3(10,-3,90,20,"#FFFFFF","#FAF7FF","#D4CEE4")),
  E(52,7.6,9.4,6.6,fill=rad(49,5,11,(0,"#FFE98A"),(0.55,"#FFB81E"),(1,"#D8780A"))),
  E(48.6,5,3,1.8,fill="#FFFFFFCC"),
  E(30,9.6,1,0.7,fill="#1A182666"), E(72,10,0.9,0.7,fill="#1A182666"), E(64,2.6,0.8,0.6,fill="#1A182666"),
])
# Kremalı kiraz
hh("cherry","Kremalı kiraz","Cherry on top",[
  E(50,11.4,23,6,fill=g3(27,6,73,17,"#FFFFFF","#FFF4E4","#E0CDB4")), E(50,5,17,5.6,fill=g3(33,0,67,10,"#FFFFFF","#FFF6EA","#E6D4BC")), E(50,-0.6,11,4.6,fill=g3(39,-5,61,4,"#FFFFFF","#FFF8EE","#EADAC4")),
  P("M 30,9 C 38,12 46,12.4 54,11.6 M 36,3 C 42,5.6 50,5.6 58,4.4",stroke="#C8A88255",w=0.8),
  P("M 51,-8 C 52,-14 56,-18 61,-19",stroke="#5A8A2E",w=1.1),
  ball(50,-6.4,5,"#FF9AA0","#D81E34","#70081A"),
  E(48.2,-8.4,1.5,1,fill="#FFFFFFCC"),
  *[R(x,y,2.2,0.9,0.4,fill=c) for x,y,c in [(34,8,"#FF6A8A"),(62,9,"#4AA8FF"),(44,13,"#FFD84A"),(58,2.4,"#4AE6A0"),(40,1.6,"#B06AFF"),(66,13.4,"#FF6A8A")]],
])
# Doğum günü pastası
hh("cake","Doğum günü pastası","Birthday cake",[
  R(29,3,42,12.4,3,fill=g3(29,3,71,16,"#FFD0E0","#FF8AB0","#D8507E")),
  P("M 29,7 C 29,3.6 31,3 33,3 L 67,3 C 69,3 71,3.6 71,7 C 69,10.6 66,10.6 64,7.6 C 62,11.6 58,11.6 56,7.6 C 54,11 50,11 48,7.6 C 46,11.6 42,11.6 40,7.6 C 38,10.6 34,10.6 32,7.6 C 31,9 29.6,8.6 29,7 Z",fill=g3(29,3,71,11,"#FFFFFF","#FFF6EA","#E6D4BC")),
  *[s for i,x in enumerate([38,50,62]) for s in [R(x-1,-5,2,8.4,0.6,fill=["#4AA8FF","#FFD84A","#4AE6A0"][i]),
        A(P(f"M {x},-10.6 C {x+2},-8 {x+1.6},-5.6 {x},-5.4 C {x-1.6},-5.6 {x-2},-8 {x},-10.6 Z",fill=g3(x,-10.6,x,-5.4,"#FFF6C8","#FFB81E","#F0602A")),"beat",0.18,1.6,p=[x,-5.4],o=i*0.3)]],
  *[E(x,13,1,1,fill=c) for x,c in [(34,"#FFFFFF"),(42,"#FFE46B"),(50,"#FFFFFF"),(58,"#FFE46B"),(66,"#FFFFFF")]],
])
# Soytarı şapkası
hh("jester","Soytarı şapkası","Jester hat",[
  P("M 50,6 C 36,-8 14,-13 -3,-7 C 8,-3 15,5 21,17 C 30,14.6 40,13.6 50,13.4 Z",fill=g3(-3,-12,50,17,"#FF7A7E","#D8242E","#84101C")),
  P("M 50,6 C 64,-8 86,-13 103,-7 C 92,-3 85,5 79,17 C 70,14.6 60,13.6 50,13.4 Z",fill=g3(50,-12,103,17,"theme-light","theme","theme-dark")),
  P("M 38,14 C 40,0 45,-14 50,-23 C 55,-14 60,0 62,14 C 56,13 44,13 38,14 Z",fill=g3(38,-23,62,14,"#FFF1A0","#F7C52E","#B8820E")),
  P(poly([(21,17),(26,11),(31,15.4),(36,10),(41,14.2),(46,9.4),(50,13.6),(54,9.4),(59,14.2),(64,10),(69,15.4),(74,11),(79,17),(62,14),(38,14)]),fill="#2A1F4A"),
  A(ball(-4,-6.4,3,"#FFF6C8","#F7CC4A","#A8701A"),"sway",8,1,p=[21,17]),
  A(ball(104,-6.4,3,"#FFF6C8","#F7CC4A","#A8701A"),"sway",8,1,p=[79,17],o=0.5),
  A(ball(50,-24,3,"#FFF6C8","#F7CC4A","#A8701A"),"sway",6,1,p=[50,14],o=0.25),
])
# Korsan şapkası
hh("piratehat","Korsan şapkası","Pirate hat",[
  P("M 3,17 C 8,2 30,-13 50,-15 C 70,-13 92,2 97,17 C 82,10.6 66,8.6 50,8.6 C 34,8.6 18,10.6 3,17 Z",fill=g3(3,-15,97,17,"#4A4764","#22202E","#0A0A12")),
  P("M 3,17 C 18,10.6 34,8.6 50,8.6 C 66,8.6 82,10.6 97,17",stroke=GOLD(3,8,97,17),w=1.8),
  P("M 41,-8 L 59,4 M 59,-8 L 41,4",stroke="#F4F1FA",w=1.6),
  E(50,-3.6,5.4,4.8,fill="#F4F1FA"), R(47,0,6,3.6,1,fill="#F4F1FA"),
  E(47.8,-4,1.5,1.7,fill=INK), E(52.2,-4,1.5,1.7,fill=INK), P("M 48.6,1 L 48.6,3 M 50,1 L 50,3 M 51.4,1 L 51.4,3",stroke=INK,w=0.5),
])
# Büyücü külahı
hh("wizardhat","Büyücü külahı","Wizard hat",[
  E(50,14,37,4.6,fill=g3(13,10,87,18,"#8A6AE0","#5A3AB0","#2A1668")),
  P("M 25,13.4 C 35,2 40,-12 43,-27 C 50,-21 57,-19 66,-23 C 60,-12 66,2 75,13.4 C 60,10.6 40,10.6 25,13.4 Z",fill=g3(25,-27,75,14,"#A88AF8","#6A46C8","#30187A")),
  P("M 26.6,9.6 C 40,7 60,7 73.4,9.6 L 75,13.4 C 60,10.6 40,10.6 25,13.4 Z",fill=GOLD(25,7,75,14)),
  P(star(48,-2,3.6),fill="#FFE46B"), P(star(58,-11,2.2),fill="#FFF6C8"), P(star(40,-9,1.8),fill="#FFF6C8"),
  P("M 60,2 C 62,0.6 64.6,1 65.4,3 C 63.4,2.6 62,3.6 62,5.6 C 60.4,5 59.6,3.4 60,2 Z",fill="#FFE46B"),
  tw(52,-19,2.2,"#FFFFFF"), tw(34,3,1.6,"#FFFFFF",0.5),
])
# Cadı şapkası
hh("witch","Cadı şapkası","Witch hat",[
  E(50,14,41,4.8,fill=g3(9,10,91,18,"#3C3954","#1A1826","#06060A")),
  P("M 27,13.4 C 36,0 44,-14 52,-22 C 60,-27 68,-26 72,-21 C 66,-21 62,-18 60,-13 C 62,-4 68,6 73,13.4 C 60,10.6 40,10.6 27,13.4 Z",fill=g3(27,-27,73,14,"#4A4764","#201E2E","#06060A")),
  P("M 29,10 C 40,7.2 60,7.2 71,10 L 73,13.4 C 60,10.6 40,10.6 27,13.4 Z",fill=g3(27,7,73,14,"#B06AFF","#7A3AD0","#3E1680")),
  R(45.6,6.6,8.8,7,1.2,fill=GOLD(45,6,55,14)), R(47.6,8.4,4.8,3.4,0.6,fill="#201E2E"),
  P("M 36,4 C 41,-4 46,-11 52,-17",stroke="#FFFFFF33",w=1.1),
  tw(76,-10,2,"#C8FF6A"), tw(26,-2,1.5,"#C8FF6A",0.5),
])
# Meksika şapkası
hh("sombrero","Sombrero","Sombrero",[
  P("M -8,9 C -6,20 30,19.6 50,19.6 C 70,19.6 106,20 108,9 C 100,12.6 84,14 68,13 L 32,13 C 16,14 0,12.6 -8,9 Z",fill=g3(-8,9,108,20,"#FFE9A8","#E8BC5A","#A87A22")),
  P("M -2,14.4 L 4,16.6 L 10,15.6 L 16,17.6 L 22,16.4 L 28,18 L 34,16.6 L 40,18 L 46,16.8 L 52,18 L 58,16.8 L 64,18 L 70,16.6 L 76,17.6 L 82,16.4 L 88,17.6 L 94,15.6 L 100,16.6 L 104,14.4",stroke="#E5484D",w=1.2),
  P("M 32,14 C 34,2 40,-14 50,-16 C 60,-14 66,2 68,14 C 58,11.8 42,11.8 32,14 Z",fill=rad(44,-6,34,(0,"#FFF4C8"),(0.55,"#EBC466"),(1,"#A87A22"))),
  P("M 33.4,8.6 C 42,6.4 58,6.4 66.6,8.6",stroke="#2EB872",w=2.2), P("M 35.6,2.6 C 43,0.8 57,0.8 64.4,2.6",stroke="#E5484D",w=1.6),
  *[ball(x,y,1.5,"#FFFFFF","#FF8AB0","#D8507E") for x,y in [(-3,13.4),(8,17.6),(92,17.6),(103,13.4)]],
])
# Yağmur bulutu
def cloud(x,y,s,c1,c2,c3):
    return [P(f"M {x-11*s},{y+4*s} C {x-16*s},{y+4*s} {x-16*s},{y-3*s} {x-10*s},{y-3*s} C {x-10*s},{y-9*s} {x-1*s},{y-10*s} {x+1*s},{y-5*s} C {x+5*s},{y-9*s} {x+12*s},{y-6*s} {x+11*s},{y-1*s} C {x+16*s},{y-1*s} {x+16*s},{y+4*s} {x+11*s},{y+4*s} Z",fill=g3(x,y-10*s,x,y+4*s,c1,c2,c3))]
hh("raincloud","Yağmur bulutu","Rain cloud",[
  *cloud(50,-10,1.5,"#C4C0D6","#8C88AA","#5A5674"),
  P("M 36,-17 C 40,-21 46,-22 50,-20",stroke="#FFFFFF66",w=1.1),
  *[A(P(f"M {x},{y} C {x+1.6},{y+2.6} {x+1.4},{y+4.6} {x},{y+4.8} C {x-1.4},{y+4.6} {x-1.6},{y+2.6} {x},{y} Z",fill=g3(x,y,x,y+5,"#C8ECFF","#4AA8FF","#1A6AD8")),"twinkle",1,0.9,o=o) for x,y,o in [(36,0,0),(46,4,0.3),(56,0.6,0.6),(64,5,0.15),(41,8,0.75),(60,9.6,0.45)]],
  A(P(bolt(52,-8,4.4),fill="#FFE46B"),"twinkle",1,0.5,p=[52,-8]),
])
# Gökkuşağı
hh("rainbow","Gökkuşağı","Rainbow",[
  *[P(f"M {16+i*2.9},12 C {16+i*2.9},{-32+i*4} {84-i*2.9},{-32+i*4} {84-i*2.9},12",stroke=c,w=3) for i,c in enumerate(["#F0484E","#FF9A3A","#FFD84A","#3CC878","#3E9BFF","#9A6AF0"])],
  *cloud(20,10,0.75,"#FFFFFF","#F4F1FA","#CFC9E0"), *cloud(80,10,0.75,"#FFFFFF","#F4F1FA","#CFC9E0"),
  tw(50,-24,2,"#FFFFFF"),
])
# UFO: başın üstünde süzülen uçan daire
hh("ufo","UFO","UFO",[
  A(P("M 39,-3 L 30,15 L 70,15 L 61,-3 Z",fill=lin(0,-3,0,15,(0,"#B8FFD899"),(1,"#B8FFD800"))),"twinkle",1,0.6),
  P("M 39,-11 C 39,-23 61,-23 61,-11 Z",fill=g3(39,-22,61,-11,"#D8F4FF","#7AC8F0","#3E8AC8")),
  E(46,-17,2.4,1.6,fill="#FFFFFFAA"),
  E(50,-9,27,6.2,fill=g3(23,-15,77,-3,"#FFFFFF","#B4B0C8","#5A5674")),
  E(50,-10.6,19,3,fill="#FFFFFF44"),
  *[A(E(x,y,1.5,1.2,fill=c),"twinkle",1,0.9,o=o) for x,y,c,o in [(29,-8,"#FF6A8A",0),(39,-5.4,"#FFE46B",0.25),(50,-4.4,"#4AE6A0",0.5),(61,-5.4,"#4AA8FF",0.75),(71,-8,"#B06AFF",0.4)]],
])

# =================================== GÖZLÜK (38) ===================================
# Gözler (36,52) ve (64,52); ekran koyu olduğu için koyu çerçevelerin kenarı açık tonla başlar.
L2=(36,64)
DARKF=lambda x1,y1,x2,y2: g3(x1,y1,x2,y2,"#9A96B8","#3C3954","#1A1826")
def glint(cx,y=47.4,c="#FFFFFF99"): return P(f"M {cx-8},{y+1.6} C {cx-7},{y-0.6} {cx-4.6},{y-1.6} {cx-2},{y-1.4}",stroke=c,w=1)
def _way(cx): return f"M {cx-11.6},44.6 L {cx+11.6},44.6 L {cx+10},57.6 C {cx+5},60.6 {cx-5},60.6 {cx-10},57.6 Z"
def _tear(cx): return f"M {cx-11.6},45.6 C {cx-6},43.4 {cx+6},43.4 {cx+11.6},45.6 C {cx+12.6},54 {cx+7},62 {cx},62 C {cx-7},62 {cx-12.6},54 {cx-11.6},45.6 Z"
# İnce çerçeve: AI renginde köşeli
ey("squares","Köşeli gözlük","Square frames",[
  arms("theme",1.8), bridge("theme",2),
  *[R(cx-11.2,41.6,22.4,21,4.6,fill="#FFFFFF10",stroke=g3(cx-11,41,cx+11,63,"theme-light","theme","theme-dark"),sw=2.4) for cx in L2],
  *[glint(cx,45.6) for cx in L2],
])
ey("rimless","Çerçevesiz gözlük","Rimless glasses",[
  arms("#C9C6D6",1.2), bridge("#E4DFEE",1.4),
  *[R(cx-11.4,44.6,22.8,14.6,5.4,fill="#BFE4FF26",stroke="#FFFFFF66",sw=0.6) for cx in L2],
  *[glint(cx,48) for cx in L2],
  E(25.4,50,0.8,0.8,fill="#FFFFFF"), E(74.6,50,0.8,0.8,fill="#FFFFFF"),
])
ey("wayfarer","Klasik siyah gözlük","Wayfarers",[
  arms("#5A5674",2.6),
  *[P(_way(cx),fill="#0A0A1296",stroke=DARKF(cx-12,44,cx+12,60),w=2.8) for cx in L2],
  P("M 47.4,46.4 L 52.6,46.4",stroke="#6E6A88",w=2.8),
  *[P(f"M {cx-8},47.6 L {cx-1},47.6",stroke="#FFFFFF77",w=1) for cx in L2],
  E(26,46.2,0.8,0.8,fill="#E4DFEE"), E(74,46.2,0.8,0.8,fill="#E4DFEE"),
])
ey("tinted","Turuncu camlı gözlük","Tinted rounds",[
  arms("#B88A2E",1.4), bridge("#D9A93A",1.6),
  *[E(cx,52,11.8,11.8,fill=rad(cx-3,48,15,(0,"#FFC86A66"),(1,"#FF7A1A66")),stroke=GOLD(cx-12,40,cx+12,64),w=1.5) for cx in L2],
  *[glint(cx,46) for cx in L2],
])
ey("hexa","Altıgen gözlük","Hexagon glasses",[
  arms("#B88A2E",1.4), bridge("#D9A93A",1.6),
  *[P(ngon(cx,52,13,6,0),fill="#FFFFFF10",stroke=GOLD(cx-13,40,cx+13,64),w=1.8) for cx in L2],
  *[glint(cx,46.6) for cx in L2],
])
ey("browline","Kaş çerçeveli gözlük","Browline glasses",[
  arms("#8A5A32",2.2),
  *[E(cx,52.6,11.6,10,fill="#FFFFFF12",stroke=GOLD(cx-12,42,cx+12,63),w=1) for cx in L2],
  *[P(f"M {cx-12.6},50 C {cx-12.6},41.4 {cx+12.6},41.4 {cx+12.6},50 C {cx+8},46.6 {cx-8},46.6 {cx-12.6},50 Z",fill=g3(cx-12,42,cx+12,50,"#C8935A","#7A4A26","#3A2010")) for cx in L2],
  P("M 47.6,47.6 C 49.4,46.2 50.6,46.2 52.4,47.6",stroke=GOLD(47,46,53,48),w=1.4),
  *[P(f"M {cx-8},45.4 C {cx-4},44 {cx+2},43.8 {cx+6},44.4",stroke="#FFFFFF55",w=0.8) for cx in L2],
])
ey("tinyoval","Minik oval gözlük","Tiny ovals",[
  arms("#C9C6D6",1.1), bridge("#C9C6D6",1.3),
  *[E(cx,52,9.6,5.6,fill="#0A0A12B0",stroke=SILVER(cx-10,46,cx+10,58),w=1.3) for cx in L2],
  *[P(f"M {cx-6},50.4 C {cx-4},49 {cx-1},48.6 {cx+2},49",stroke="#FFFFFF88",w=0.8) for cx in L2],
])
ey("halfmoon","Okuma gözlüğü","Reading glasses",[
  P("M 25,55 L 7,49 M 75,55 L 93,49",stroke="#B88A2E",w=1.4),
  *[P(f"M {cx-11},54 L {cx+11},54 C {cx+11},61.6 {cx+6},64.4 {cx},64.4 C {cx-6},64.4 {cx-11},61.6 {cx-11},54 Z",fill="#FFFFFF20",stroke=GOLD(cx-11,54,cx+11,65),w=1.5) for cx in L2],
  P("M 47,55.4 C 49,53.6 51,53.6 53,55.4",stroke=GOLD(47,53,53,56),w=1.5),
  *[P(f"M {cx-7},57 L {cx-1},57",stroke="#FFFFFF77",w=0.9) for cx in L2],
])
# Panjur gözlük
ey("shutter","Panjur gözlük","Shutter shades",[
  arms("theme",2.6),
  *[P(hlines(_way(cx),[47.6,51,54.4,57.6],pad=0.4),stroke=g3(cx-12,0,cx+12,0,"theme-light","theme","theme-dark"),w=1.9) for cx in L2],
  *[P(_way(cx),stroke=g3(cx-12,44,cx+12,60,"theme-light","theme","theme-dark"),w=2.4) for cx in L2],
  P("M 47.4,46.4 L 52.6,46.4",stroke="theme",w=2.6),
])
ey("diamond","Karo gözlük","Diamond frames",[
  arms("#3EC8E8",1.6),
  *[s for cx in L2 for s in [P(poly([(cx,39.6),(cx+12.6,52),(cx,64.4),(cx-12.6,52)]),fill="#7AE6FF2E",stroke=g3(cx-12,40,cx+12,64,"#E0FBFF","#5AD8F0","#1E88B8"),w=2),
      P(f"M {cx-6.3},45.8 L {cx},48.6 L {cx+6.3},45.8 M {cx},48.6 L {cx},39.6",stroke="#FFFFFF66",w=0.6)]],
  tw(47,41,2,"#FFFFFF"),
])
ey("triangle","Neon üçgen gözlük","Neon triangles",[
  arms("#4AFF9A",1.6), P("M 46,44.6 L 54,44.6",stroke="#4AFF9A",w=1.8),
  *[s for cx in L2 for s in [P(poly([(cx-12.8,43.4),(cx+12.8,43.4),(cx,64.4)]),stroke="#4AFF9A44",w=4.6),
      P(poly([(cx-12.8,43.4),(cx+12.8,43.4),(cx,64.4)]),fill="#4AFF9A1A",stroke="#B8FFD8",w=1.6)]],
])
ey("daisy","Papatya gözlük","Daisy glasses",[
  arms("#3EAE5E",1.6), bridge("#3EAE5E",1.8),
  *[E(round(cx+12.6*math.cos(math.radians(36*i)),2),round(52+12.6*math.sin(math.radians(36*i)),2),3.7,3.7,fill=rad(cx,52,17,(0.55,"#FFE8F0"),(1,"#FFFFFF"))) for cx in L2 for i in range(10)],
  *[E(cx,52,9.6,9.6,fill="#FFE46B26",stroke=g3(cx-10,42,cx+10,62,"#FFF1A0","#F7C52E","#C8901E"),w=2.6) for cx in L2],
])
ey("butterfly","Kelebek gözlük","Butterfly glasses",[
  *M2([P("M 47,50 C 40,37 21,35 19.6,46 C 19,52 26,55 33,54 C 27,57 27,64.4 34,64.4 C 41,64.4 46,58 47,53 Z",fill=lin(19,36,47,64,(0,"#FF8AD877"),(0.5,"#B06AFF77"),(1,"#4AA8FF77")),stroke=g3(19,36,47,64,"#FFC8F0","#C88AFF","#6A4AE0"),w=1.6),
       E(26,45,1.6,1.6,fill="#FFFFFFAA"), E(32.6,60,1.2,1.2,fill="#FFFFFFAA"),
       P("M 49.4,47 C 48,43 46,41 43.6,40.4",stroke="#E4DFEE",w=0.8)]),
  E(50,52,1.7,5.4,fill=g3(48,47,52,57,"#9A96B8","#5A5674","#2A2838")),
])
ey("flameglasses","Alev gözlük","Flame glasses",[
  *M2([P("M 25,47 C 17,45 12,38 14.6,30 C 17.6,35 21,35.6 22,32 C 26,36 31,39 31,46 Z",fill=g3(14,30,31,47,"#FFE46B","#FF8A1E","#D8301E")),
       P("M 25,46.6 C 21,44.6 19,41 20,37 C 22.6,40 26,40.6 27.6,45.6 Z",fill="#FFF6C8")]),
  arms("#D8301E",1.8), bridge("#FF8A1E",2),
  *[R(cx-11.6,44.8,23.2,15,5.4,fill="#FF6A1A2E",stroke=g3(cx-12,44,cx+12,60,"#FFD84A","#FF7A1E","#C8201E"),sw=2.4) for cx in L2],
  *[glint(cx,48.4) for cx in L2],
])
ey("frost","Buz gözlük","Frost glasses",[
  arms("#A8DCFF",1.8), bridge("#D8F0FF",2),
  *[P(poly([(x-1.6,59),(x+1.6,59),(x,59+l)]),fill=g3(x,59,x,59+l,"#FFFFFF","#BFE8FF","#6AB8F0")) for cx in L2 for x,l in [(cx-7,5),(cx-2.6,7.6),(cx+2,4.4),(cx+6.6,6.4)]],
  *[R(cx-11.6,44.6,23.2,15,5.4,fill="#BFE8FF30",stroke=g3(cx-12,44,cx+12,60,"#FFFFFF","#A8DCFF","#5AA8E8"),sw=2.4) for cx in L2],
  snowflake(27.6,47.6,2.2,"#FFFFFF",0.6), snowflake(72.6,56.6,1.8,"#FFFFFF",0.6),
  tw(78,42.6,1.8,"#FFFFFF"),
])
ey("rainbowlens","Gökkuşağı gözlük","Rainbow lenses",[
  arms("#F4F1FA",2), bridge("#F4F1FA",2.2),
  *[E(cx,52,12,12,fill=lin(0,40,0,64,(0,"#FF4A6A88"),(0.25,"#FFD84A88"),(0.5,"#4AE6A088"),(0.75,"#4AA8FF88"),(1,"#B06AFF88")),stroke=WHT(cx-12,40,cx+12,64),w=2.4) for cx in L2],
  *[glint(cx,46.4,"#FFFFFFCC") for cx in L2],
])
ey("sunset","Gün batımı gözlüğü","Sunset shades",[
  arms("#D9A93A",1.2), P("M 46,46 C 48.6,44.6 51.4,44.6 54,46",stroke=GOLD(46,44,54,46),w=1.3),
  *[E(cx,52,13,13,fill=lin(0,39,0,65,(0,"#FFD84AA0"),(0.5,"#FF6A8AA0"),(1,"#7A4AE0A0")),stroke=GOLD(cx-13,39,cx+13,65),w=1.2) for cx in L2],
  *[glint(cx,45.6,"#FFFFFFAA") for cx in L2],
])
ey("mirrored","Aynalı gözlük","Mirrored shades",[
  P("M 20,46 L 6,46.6 M 80,46 L 94,46.6",stroke=SILVER(0,45,100,48),w=1.5),
  *[P(_tear(cx),fill=lin(cx-12,44,cx+12,62,(0,"#F4FBFFD0"),(0.45,"#8AB4D8C0"),(0.55,"#4A6E98C0"),(1,"#C8E4F8C8")),stroke=SILVER(cx-12,44,cx+12,62),w=1.4) for cx in L2],
  P("M 45,44 C 48,42.6 52,42.6 55,44 M 47,48 C 49,47.2 51,47.2 53,48",stroke=SILVER(45,42,55,48),w=1.2),
  A(P("M 46,41 L 52,41 L 44,63 L 38,63 Z",fill="#FFFFFF33"),"slide",22,0.25),
])
# Yüzücü gözlüğü
ey("swim","Yüzücü gözlüğü","Swim goggles",[
  P("M 25,52 L 6,50 M 75,52 L 94,50",stroke=g3(0,48,0,54,"theme-light","theme","theme-dark"),w=3.6),
  *[E(cx,52,11,8.8,fill=rad(cx-3,49,13,(0,"#A8ECFF77"),(1,"#1E88D877")),stroke=g3(cx-11,43,cx+11,61,"#6AB8F0","#2A6EC8","#143C80"),w=2.6) for cx in L2],
  P("M 46.6,52 C 48.6,49.4 51.4,49.4 53.4,52",stroke="#2A6EC8",w=2.2),
  *[glint(cx,48.6) for cx in L2],
])
ey("lab","Laboratuvar gözlüğü","Lab goggles",[
  P("M 19,50 L 6,48.6 M 81,50 L 94,48.6",stroke="#E4DFEE",w=2),
  P(rrect(17.6,41.4,64.8,21.6,8),fill="#FFE98A2A",stroke="#FFFFFF88",w=0.9),
  R(17.6,40.4,64.8,3.4,1.7,fill=g3(17,40,82,44,"theme-light","theme","theme-dark")),
  P("M 46,63 C 47,58.6 53,58.6 54,63",stroke="#FFFFFF88",w=0.9),
  P("M 23,46.6 C 30,45 40,44.8 48,45.2",stroke="#FFFFFFAA",w=1.2),
  E(20.6,52,1,3.4,fill="#FFFFFF55"), E(79.4,52,1,3.4,fill="#FFFFFF55"),
])
ey("steampunk","Steampunk gözlük","Steampunk goggles",[
  P("M 24,52 L 6,49.6 M 76,52 L 94,49.6",stroke=g3(0,47,0,55,"#A8703A","#6E4420","#3A2010"),w=4.4),
  R(45.6,49.6,8.8,4.8,1.2,fill=BRASS(45,49,55,55)),
  *[s for cx in L2 for s in [E(cx,52,11,11,fill=rad(cx-3,48,14,(0,"#B8FFE866"),(1,"#1E9A7A66")),stroke=BRASS(cx-12,40,cx+12,64),w=4),
      E(cx,52,8.8,8.8,stroke="#3A201088",w=0.6),
      *[stud(round(cx+11*math.cos(math.radians(45+60*i)),2),round(52+11*math.sin(math.radians(45+60*i)),2),0.8) for i in range(6)],
      glint(cx,47.6)]],
  R(21.4,49.6,3,4.8,0.8,fill=BRASS(21,49,25,55)), R(75.6,49.6,3,4.8,0.8,fill=BRASS(75,49,79,55)),
])
ey("nightvision","Gece görüş gözlüğü","Night vision",[
  P("M 23,51 L 6,48.6 M 77,51 L 94,48.6",stroke=DARKF(0,46,0,54),w=4.4),
  R(43.6,39.6,12.8,8,2.4,fill=DARKF(43,39,57,48)),
  *[s for cx in L2 for s in [E(cx,52,12.2,12.2,fill=DARKF(cx-12,40,cx+12,64)),
      E(cx,52,8.8,8.8,fill=rad(cx-2,49,11,(0,"#D8FFE0C0"),(0.5,"#2EE07AA0"),(1,"#0A6A30A0")),stroke="#0A0A12",w=1.2),
      A(E(cx,52,8.8,8.8,fill="#B8FFD044"),"twinkle",1,0.5,o=0.3 if cx>50 else 0),
      P(f"M {cx-5.6},49 C {cx-4.6},47 {cx-2.6},46 {cx-0.6},46",stroke="#FFFFFFAA",w=0.9)]],
  A(E(50,43.6,1.2,1.2,fill="#FF4A4A"),"twinkle",1,0.8),
])
# Tek göz parçaları
ey("eyepatch","Korsan göz bandı","Eye patch",[
  P("M 9,37 L 55,47.6 M 74.6,51 L 91.6,55.6",stroke="#8C88AA",w=1.5),
  P("M 52.6,45 C 58,42.4 70,42.4 75.4,45 C 77,54.6 71,63 64,64 C 57,63 51,54.6 52.6,45 Z",fill=g3(52,43,76,64,"#6E6A88","#2A2838","#12101C"),stroke="#9A96B866",w=0.7),
  P("M 55.6,47.4 C 60,45.6 68,45.6 72.4,47.4",stroke="#FFFFFF33",w=0.9),
  E(64,53,2.4,2.2,fill="#E4DFEE"), R(62.6,54.4,2.8,1.8,0.5,fill="#E4DFEE"), E(63,52.8,0.7,0.8,fill=INK), E(65,52.8,0.7,0.8,fill=INK),
  P("M 59.6,50 L 68.4,57.6 M 68.4,50 L 59.6,57.6",stroke="#E4DFEE66",w=0.9),
])
ey("loupe","Kuyumcu büyüteci","Jeweler's loupe",[
  P("M 9,41 C 18,36 28,37 33,42",stroke="#8C88AA",w=1.5),
  E(36,52,11.4,11.4,fill=DARKF(24,40,48,64)),
  E(36,52,8,8,fill=rad(33,49,10,(0,"#E8FBFFB0"),(0.55,"#7AC8F090"),(1,"#2E7AB890")),stroke=SILVER(28,44,44,60),w=1.3),
  P("M 30.6,49.6 C 31.6,47 34,45.6 36.6,45.6",stroke="#FFFFFFCC",w=1.1),
  E(36,52,11.4,11.4,stroke="#C9C6D655",w=0.6),
  tw(45.6,43,2,"#FFFFFF"),
])
ey("scouter","Güç ölçer","Scouter",[
  R(84.4,44,9.6,15,3,fill=DARKF(84,44,94,59)), E(89.2,51.5,2.4,2.4,fill="#4AFF9A"), A(E(89.2,51.5,3.8,3.8,fill="#4AFF9A44"),"twinkle",1,0.8),
  P("M 84.6,50 L 78,50",stroke="#6E6A88",w=2.2),
  P(rrect(50.6,42.6,28,18.4,4.6),fill="#4AFF9A40",stroke="#B8FFD8",w=1),
  E(64,52,5.4,5.4,stroke="#B8FFD8AA",w=0.6), P("M 64,45 L 64,48 M 64,56 L 64,59 M 57,52 L 60,52 M 68,52 L 71,52",stroke="#B8FFD8AA",w=0.6),
  A(digits("90",70.6,44.6,3.4,"#E0FFEE",0.6),"twinkle",1,0.7),
  P("M 53,57.6 L 58,57.6 M 53,55.6 L 56,55.6",stroke="#E0FFEE99",w=0.6),
])
ey("crosshair","Nişangah","Crosshair",[
  A(E(64,52,12.4,12.4,stroke="#FF5A5A",w=1.3),"beat",0.06,0.8,p=[64,52]),
  E(64,52,6.8,6.8,stroke="#FF8A8ACC",w=0.8),
  P("M 64,36.6 L 64,45.6 M 64,58.4 L 64,67.4 M 48.6,52 L 57.6,52 M 70.4,52 L 79.4,52",stroke="#FF5A5A",w=1.1),
  A(E(64,52,1.3,1.3,fill="#FFFFFF"),"twinkle",1,0.8),
  P("M 22,44 L 22,41.6 L 25,41.6 M 50,41.6 L 47,41.6 M 22,60 L 22,62.4 L 25,62.4",stroke="#FF8A8A88",w=0.7),
  P("M 24,58 L 31,58 M 24,56 L 28,56",stroke="#FF8A8A88",w=0.6),
])
ey("lorgnette","Saplı opera gözlüğü","Lorgnette",[
  *[E(cx,52,10.8,10.8,fill=rad(cx-3,48,13,(0,"#FFFFFF26"),(1,"#FFFFFF08")),stroke=GOLD(cx-11,41,cx+11,63),w=1.7) for cx in L2],
  P("M 46.8,50 C 49,47.6 51,47.6 53.2,50",stroke=GOLD(46,47,54,50),w=1.6),
  P("M 73.6,57.6 C 79,61 83.6,67 86,74.6",stroke=GOLD(73,57,86,75),w=2.4),
  ball(86.4,76,2.2,"#FFF6C8","#F7CC4A","#A8701A"),
  gem(74.4,57,1.6,*RUBY),
  *[glint(cx,46.4) for cx in L2],
])
# Vizörler
ey("laser","Lazer vizör","Laser visor",[
  P("M 18,52 L 6,50.6 M 82,52 L 94,50.6",stroke=SILVER(0,49,0,54),w=2.6),
  R(16.6,47.4,66.8,9.2,4.6,fill=g3(0,47,0,57,"#FFFFFF","#B4B0C8","#5A5674")),
  A(E(50,52,30,6.4,fill=rad(50,52,30,(0,"#FF4A4A55"),(1,"#FF4A4A00"))),"twinkle",1,0.6),
  R(20,50,60,4,2,fill=lin(20,0,80,0,(0,"#8E0A14D8"),(0.5,"#FF5A5AD8"),(1,"#8E0A14D8"))),
  A(P("M 46,49.6 L 52,49.6 L 50,54.4 L 44,54.4 Z",fill="#FFFFFFAA"),"slide",24,0.5),
])
ey("scanner","Tarayıcı vizör","Scanner visor",[
  R(15.6,46.8,68.8,10.4,5.2,fill="#0A0A12D8",stroke=SILVER(15,46,85,58),sw=1),
  *[E(x,52,0.9,0.9,fill="#FF4A4A44") for x in range(22,80,4)],
  A(E(50,52,8,2.8,fill=rad(50,52,8,(0,"#FFB0B0"),(0.4,"#FF3A3A"),(1,"#FF3A3A00"))),"slide",24,0.5),
  P("M 21,49 C 30,48 42,47.8 52,48",stroke="#FFFFFF33",w=0.8),
])
ey("holo","Hologram vizör","Holo visor",[
  P("M 18,50 L 6,48.6 M 82,50 L 94,48.6",stroke="theme-light",w=1.2),
  P(rrect(16.6,42.6,66.8,19,9.5),fill=lin(0,42,0,62,(0,"#B8ECFF3A"),(1,"#B8ECFF12")),stroke="theme-light",w=1.1),
  *[E(cx,52,10.4,10.4,stroke="theme-light",w=0.5) for cx in L2],
  P("M 36,39.6 L 36,43.6 M 64,39.6 L 64,43.6 M 46,52 L 54,52 M 50,50 L 50,54",stroke="theme-light",w=0.6),
  A(P("M 22,58 L 30,58 M 70,46 L 78,46 M 72,48 L 78,48",stroke="#FFFFFFCC",w=0.6),"twinkle",1,0.7),
  A(P("M 46,43 L 52,43 L 46,61.4 L 40,61.4 Z",fill="#FFFFFF26"),"slide",22,0.3),
])
# Maskeler (göz delikli)
ey("heromask","Kahraman maskesi","Hero mask",[
  P("M 15,45.6 C 20,40.6 40,40.6 50,46 C 60,40.6 80,40.6 85,45.6 C 84,57 77,63.6 64,63.2 C 57,63 53,58.6 50,56.6 C 47,58.6 43,63 36,63.2 C 23,63.6 16,57 15,45.6 Z"+" "+ell(36,52,7.6,9.4)+" "+ell(64,52,7.6,9.4),
    fill=g3(15,40,85,64,"theme-light","theme","theme-dark")),
  P("M 20,45.6 C 26,43.2 36,43.2 46,46.6 M 54,46.6 C 64,43.2 74,43.2 80,45.6",stroke="#FFFFFF66",w=1),
  *[P(ell(cx,52,7.6,9.4),stroke="#00000044",w=0.8) for cx in L2],
])
ey("masquerade","Balo maskesi","Masquerade mask",[
  P("M 80,45 C 82,36 88,29 96,26 C 95,34 91,42 85,47 Z",fill=g3(80,26,96,47,"#FFD0F0","#FF6AC8","#A0207A")),
  P("M 78,44 C 78,35 82,27 88,23 C 89,31 87,39 83,45 Z",fill=g3(78,23,89,45,"#C8B0FF","#8A5AE0","#4A2A98")),
  P("M 76,44 C 74,36 76,29 80,25 C 82.6,32 82.6,39 80,45 Z",fill=g3(74,25,83,45,"#A8FFF0","#2EC8B8","#0E6E66")),
  P("M 15.6,47 C 20,37 44,38 50,44 C 56,38 80,37 84.4,47 C 86,58 76,65 64,64.4 C 57,64 53,59.6 50,56.6 C 47,59.6 43,64 36,64.4 C 24,65 14,58 15.6,47 Z"+" "+ell(36,52,7.6,8.4)+" "+ell(64,52,7.6,8.4),
    fill=g3(15,38,85,65,"#B88AF8","#6A3AC8","#2E147A")),
  *[P(ell(cx,52,7.6,8.4),stroke=GOLD(cx-8,43,cx+8,61),w=1.1) for cx in L2],
  P("M 17.6,47 C 22,39.6 43,40 50,45.6 C 57,40 78,39.6 82.4,47",stroke=GOLD(17,39,83,47),w=1),
  gem(50,48.6,2.2,*RUBY),
  *[E(x,y,0.8,0.8,fill="#FFF6C8") for x,y in [(22,55),(25.6,59.6),(78,55),(74.4,59.6),(43,45.6),(57,45.6)]],
  tw(26,42,1.8,"#FFFFFF"),
])
ey("sleepmask","Uyku maskesi","Sleep mask",[
  P("M 22.6,37.4 L 15.6,36.4 M 77.4,37.4 L 84.4,36.4",stroke="#C8A8FF",w=2),
  P("M 22,38 C 22,31.4 40,31.6 50,34 C 60,31.6 78,31.4 78,38 C 78,44.6 60,45 50,42.6 C 40,45 22,44.6 22,38 Z",fill=g3(22,31,78,45,"#D8C0FF","#8A5AE0","#4A2A98")),
  P("M 29.6,37.4 C 32.6,40.6 39.4,40.6 42.4,37.4 M 57.6,37.4 C 60.6,40.6 67.4,40.6 70.4,37.4",stroke="#FFFFFFE0",w=1.2),
  P("M 31,39.6 L 29.6,41.4 M 34.4,40.8 L 33.8,42.8 M 38,40.6 L 38.6,42.6 M 41,39.4 L 42.6,41 M 59,39.6 L 57.6,41.4 M 62.4,40.8 L 61.8,42.8 M 66,40.6 L 66.6,42.6 M 69,39.4 L 70.6,41",stroke="#FFFFFFB0",w=0.7),
  P("M 26,35.4 C 32,33 40,33 47,34.8",stroke="#FFFFFF55",w=0.8),
  A(P("M 79,30 L 83,30 L 79,34 L 83,34",stroke="#FFFFFFCC",w=0.9),"rise",5,0.4),
  A(P("M 85,24.6 L 88,24.6 L 85,27.6 L 88,27.6",stroke="#FFFFFFAA",w=0.7),"rise",5,0.4,o=0.5),
])
# Kaş, kirpik, ışıltı
ey("brows","Çatık kaşlar","Bushy brows",M2([
  A(P("M 23,38.6 C 30,38 40,40.6 47,45 C 47.4,47 46.4,48.4 45,48.6 C 38,45 30,43.4 23.4,43.6 C 21.6,42 21.6,40 23,38.6 Z",fill=g3(22,38,47,49,"#E0AE74","#9A6236","#4E3018")),"bob",0.7,0.5),
  A(P("M 26,40.6 C 32,40.6 38,42.2 43,44.8",stroke="#FFFFFF44",w=0.8),"bob",0.7,0.5),
]))
ey("lashes","Uzun kirpikler","Long lashes",M2([
  E(36,42.6,9.4,3.6,fill=rad(36,43,9.6,(0,"#FF6AC866"),(1,"#FF6AC800"))),
  P("M 27,45.4 C 31,41.4 41,41.4 45,45.4",stroke="#FFFFFF",w=1.3),
  P("M 28,44.4 L 23.6,41 M 31,42.8 L 28.4,38 M 35,42.2 L 34.4,36.8 M 39.4,42.6 L 41,37.6 M 43,44 L 46.6,40.4",stroke="#FFFFFF",w=1.1),
]))
ey("sparkleeyes","Işıltılı gözler","Sparkly eyes",[
  *[s for cx in L2 for s in [P(sparkle(cx+3.6,47,4),fill="#FFFFFF"), tw(cx-3.4,56.6,2.2,"#FFFFFF",0.5 if cx>50 else 0), E(cx+3.6,47,5.4,5.4,fill="#FFFFFF22")]],
  tw(50,42,1.6,"#FFF6C8",0.25), tw(22,46,1.5,"#FFFFFF",0.7), tw(78,46,1.5,"#FFFFFF",0.2),
])
ey("groucho","Şakacı gözlüğü","Groucho glasses",[
  arms("#8C88AA",2), 
  *[E(cx,52,11.6,11.6,fill="#FFFFFF10",stroke=DARKF(cx-12,40,cx+12,64),w=2.6) for cx in L2],
  *[P(f"M {cx-11.6},41 C {cx-6},35.4 {cx+6},35.4 {cx+11.6},41 C {cx+5},38.8 {cx-5},38.8 {cx-11.6},41 Z",fill=g3(cx-12,35,cx+12,41,"#C8935A","#7A4A26","#3A2010"),stroke="#7A4A26",w=1.6) for cx in L2],
  P("M 50,48 C 45.6,55 44.6,61 47,63.6 C 49,65 51,65 53,63.6 C 55.4,61 54.4,55 50,48 Z",fill=g3(45,48,55,65,"#FFD8BC","#F0A47A","#B8683E")),
  P("M 48.6,54 C 48,57 47.6,59.6 48.2,61.4",stroke="#FFFFFF77",w=0.9),
])
def _spiral(cx,cy,r,turns=2.6,n=70):
    pts=[(cx+r*i/n*math.cos(2*math.pi*turns*i/n),cy+r*i/n*math.sin(2*math.pi*turns*i/n)) for i in range(n+1)]
    return "M "+" L ".join(f"{x:.2f},{y:.2f}" for x,y in pts)
ey("hypno","Hipnoz gözlüğü","Hypno glasses",[
  arms("#E5484D",2), bridge("#E5484D",2.2),
  *[s for cx in L2 for s in [E(cx,52,12,12,fill="#FFFFFFC0",stroke=g3(cx-12,40,cx+12,64,"#FF8A8E","#E0303A","#8E1018"),w=2.4),
      A(P(_spiral(cx,52,10.4),stroke="#1A1826",w=1.5),"sway",170,0.35,p=[cx,52],o=0 if cx<50 else 0.5)]],
])

# =================================== YÜZ (40) ===================================
# Ağız çevresi (50,66); çenedeki noktalara (y 76+) değmez. Ekran koyu: çizgiler açık renk.
_GRIN="M 37.6,62.6 L 62.4,62.6 C 62.4,70 56.6,73.6 50,73.6 C 43.4,73.6 37.6,70 37.6,62.6 Z"
fa("smile","Gülümseme","Smile",[
  P("M 39.6,63.4 C 43.4,71 56.6,71 60.4,63.4",stroke="theme-light",w=2.4),
  P("M 41.6,65.6 C 45,69.6 55,69.6 58.4,65.6",stroke="#FFFFFF77",w=0.6),
])
fa("tongue","Dil çıkarma","Tongue out",[
  P("M 40.6,63.4 C 46,65.8 54,65.8 59.4,63.4",stroke="#FFD0DC",w=1.5),
  P("M 45.2,64.8 L 54.8,64.8 L 54.8,69 C 54.8,74.6 45.2,74.6 45.2,69 Z",fill=g3(45,64,55,74,"#FFB0C4","#FF7A9A","#D84A70")),
  P("M 50,65.6 L 50,70.6",stroke="#C83A60",w=0.8), E(47.4,67,1,1.4,fill="#FFFFFF66"),
])
fa("grin","Dişlek gülüş","Toothy grin",[
  P(_GRIN,fill=g3(37,62,62,74,"#FFFFFF","#F4F1FA","#C4BEDA"),stroke="#9A96B8",w=0.8),
  P(vlines(_GRIN,[42,46,50,54,58],pad=0.5),stroke="#B4AECB",w=0.6),
  P("M 38.4,67.4 C 46,69 54,69 61.6,67.4",stroke="#B4AECB",w=0.6),
])
fa("catmouth","Kedi ağzı","Cat mouth",[
  *M2([P("M 39.6,64 L 26,61.6 M 39.4,66.6 L 25,67.2 M 40,69 L 27,72.4",stroke="#FFFFFFAA",w=0.7),
       P("M 50,65.4 C 49.6,68.8 45.4,69.8 43.4,67.4",stroke="#FFFFFF",w=1.2)]),
  P("M 47.2,62.4 C 48.6,61.8 51.4,61.8 52.8,62.4 C 52.4,64 51,65.6 50,65.8 C 49,65.6 47.6,64 47.2,62.4 Z",fill=g3(47,62,53,66,"#FFC4D2","#FF8AA8","#D8507E")),
])
fa("lips","Kırmızı ruj","Red lips",[
  P("M 39,66 C 44,67.4 56,67.4 61,66 C 58,72 42,72 39,66 Z",fill=g3(39,66,61,72,"#F0485E","#C81E38","#7E0C1E")),
  P("M 39,66 C 43,61.4 47.6,61.4 50,63.4 C 52.4,61.4 57,61.4 61,66 C 56,64.8 44,64.8 39,66 Z",fill=g3(39,61,61,66,"#FF7A8A","#E0303E","#9A1424")),
  P("M 44,69 C 47,70.4 52,70.4 55,69.4",stroke="#FFFFFF88",w=0.9),
])
def _drop(x,y,h,w): return f"M {x},{y} C {x+w},{y+h*0.5} {x+w*0.9},{y+h} {x},{y+h} C {x-w*0.9},{y+h} {x-w},{y+h*0.5} {x},{y} Z"
_PX=["100000001","010000010","001111100"]
fa("pixelsmile","Piksel gülüş","Pixel smile",[R(round(38.3+i*2.6,2),round(63+j*2.6,2),2.6,2.6,0,fill="theme-light") for j,row in enumerate(_PX) for i,v in enumerate(row) if v=="1"]
  +[R(round(38.3+i*2.6,2),round(63+j*2.6,2),1.1,1.1,0,fill="#FFFFFF88") for j,row in enumerate(_PX) for i,v in enumerate(row) if v=="1"])
fa("bunnyteeth","Tavşan dişleri","Bunny teeth",[
  *M2([E(x,y,0.8,0.8,fill="#FFFFFFAA") for x,y in [(42,64.6),(39.6,67),(43.4,68.4)]]),
  E(50,62.4,2.4,1.6,fill=g3(47,61,53,64,"#FFC4D2","#FF8AA8","#D8507E")), P("M 50,64 L 50,65.6",stroke="#FFFFFF",w=0.9),
  R(46.2,65.6,3.6,6.6,0.9,fill=g3(46,65,50,72,"#FFFFFF","#F4F1FA","#CFC9E0")), R(50.2,65.6,3.6,6.6,0.9,fill=g3(50,65,54,72,"#FFFFFF","#F4F1FA","#CFC9E0")),
])
fa("goatee","Keçi sakalı","Goatee",[
  P("M 43.6,67.6 C 46.6,69.6 53.4,69.6 56.4,67.6 C 56,72.4 52.8,75.4 50,75.6 C 47.2,75.4 44,72.4 43.6,67.6 Z",fill=g3(43,67,57,76,"#E8BC8A","#B07A44","#6E4420")),
  P("M 47,70.4 L 47.8,73.4 M 50,70.6 L 50,74.4 M 53,70.4 L 52.2,73.4",stroke="#FFFFFF44",w=0.6),
  P("M 43,64 C 46,65.8 54,65.8 57,64",stroke="#FFFFFFAA",w=1.1),
])
fa("pignose","Domuz burnu","Pig snout",[
  E(50.4,71,8,1.6,fill="#00000033"),
  P(ell(50,66,8.8,6.4),fill=rad(47,63.6,11,(0,"#FFD8E4"),(0.55,"#FF9AB6"),(1,"#D0587A"))),
  E(46.8,66.2,1.5,2.5,fill="#A03858"), E(53.2,66.2,1.5,2.5,fill="#A03858"),
  P("M 43.6,62.6 C 45.6,61.2 48.6,60.8 51,61",stroke="#FFFFFF99",w=1),
])
fa("handlebar","Burma bıyık","Handlebar mustache",[
  *M2([P("M 50,65.8 C 46,62.4 40,63 36,66 C 32,69 27.6,67.8 27,63.8 C 26.6,61 29.2,59.6 30.8,61.2",stroke=g3(27,60,50,68,"#E8BC8A","#B07A44","#6E4420"),w=2.8),
       P("M 47,64.6 C 43.6,63.6 40,64.4 37,66.6",stroke="#FFFFFF44",w=0.7)]),
  E(50,65.6,2,1.6,fill="#8E5E34"),
])
fa("braces","Diş teli","Braces",[
  R(37.6,62.4,24.8,7.8,3.6,fill=g3(37,62,62,70,"#FFFFFF","#F4F1FA","#C4BEDA"),stroke="#9A96B8",sw=0.8),
  P("M 42.4,62.8 L 42.4,69.8 M 46.2,62.6 L 46.2,70 M 50,62.6 L 50,70 M 53.8,62.6 L 53.8,70 M 57.6,62.8 L 57.6,69.8",stroke="#B4AECB",w=0.5),
  P("M 38.6,66.3 L 61.4,66.3",stroke="theme",w=0.8),
  *[R(x-1,65.2,2,2.2,0.4,fill=SILVER(x-1,65,x+1,67.4),stroke="#5A567488",sw=0.3) for x in [40.5,44.3,48.1,51.9,55.7,59.5]],
])
fa("medmask","Cerrahi maske","Face mask",[
  *M2([P("M 27.4,61 C 21,58.6 15,58.6 10,60.6 M 27.4,70.6 C 21,70.6 15,67 10,62.6",stroke="#FFFFFFAA",w=0.8)]),
  P("M 27,60 C 40,57 60,57 73,60 L 73,71 C 60,75.6 40,75.6 27,71 Z",fill=g3(27,57,73,75,"#E4F8FF","#9AD4F0","#5A9EC8")),
  P("M 28,63.6 C 40,61 60,61 72,63.6 M 28,67.4 C 40,65.4 60,65.4 72,67.4",stroke="#FFFFFF88",w=0.7),
  P("M 27.6,60.2 C 40,57.2 60,57.2 72.4,60.2",stroke="#FFFFFF",w=1.1),
])
fa("dogsnout","Köpek burnu","Dog snout",[
  P(ell(50,67.4,10.6,7),fill=rad(46,64,14,(0,"#FFF6E6"),(0.55,"#F0D4AC"),(1,"#B88A58"))),
  P("M 47.4,70.4 L 52.6,70.4 L 52.6,72.4 C 52.6,75.2 47.4,75.2 47.4,72.4 Z",fill=g3(47,70,53,75,"#FFB0C4","#FF7A9A","#D84A70")),
  P("M 50,66.4 L 50,69 M 50,69 C 48.6,71 45.6,71 44.6,69.4 M 50,69 C 51.4,71 54.4,71 55.4,69.4",stroke="#7A5230",w=0.8),
  P("M 46.2,62.6 C 47.6,61.4 52.4,61.4 53.8,62.6 C 53.6,65 51.6,66.6 50,66.6 C 48.4,66.6 46.4,65 46.2,62.6 Z",fill=g3(46,61,54,67,"#5A4636","#2A1E14","#0E0A06")),
  E(48.6,62.8,1.2,0.7,fill="#FFFFFF88"),
  *M2([E(x,y,0.6,0.6,fill="#7A523088") for x,y in [(43,66.4),(41.6,68.4),(44.4,68.6)]]),
])
fa("beak","Ördek gagası","Duck bill",[
  P("M 39.6,66.6 C 44,75 56,75 60.4,66.6 C 56,69 44,69 39.6,66.6 Z",fill=g3(39,66,61,75,"#F09A2E","#D06A0E","#8E4206")),
  P("M 35.6,64 C 40,59 60,59 64.4,64 C 62,67.6 56,68.6 50,68.6 C 44,68.6 38,67.6 35.6,64 Z",fill=rad(46,61.6,18,(0,"#FFE98A"),(0.55,"#FFB01E"),(1,"#E0780A"))),
  E(46.8,62.4,0.8,1.2,fill="#A8500A"), E(53.2,62.4,0.8,1.2,fill="#A8500A"),
  P("M 40,63.4 C 43,61.4 47,60.8 50,60.8",stroke="#FFFFFF88",w=1),
])
fa("zipper","Fermuarlı ağız","Zipped lips",[
  R(35.6,64.2,27,3.6,1.8,fill=g3(35,64,63,68,"#6E6A88","#3C3954","#1A1826")),
  P(" ".join(f"M {x},{64.6 if i%2 else 65.2} L {x},{67.4 if i%2 else 66.8}" for i,x in enumerate([37.6+1.9*k for k in range(13)])),stroke="#E4DFEE",w=0.9),
  A(R(61.4,62.6,4,6.6,1.2,fill=SILVER(61,62,66,70),stroke="#5A5674",sw=0.4),"sway",5,0.6,p=[63.4,63]),
  A(E(63.4,67.2,1,1.2,fill="#3C3954"),"sway",5,0.6,p=[63.4,63]),
])
fa("walrus","Pala bıyık","Walrus mustache",[
  P("M 50,62.4 C 44,60.8 37,63 34,68 C 32,71.6 33,74.6 35,75.4 C 39,74 42,71 45,69.6 C 47,68.8 49,68.6 50,69 C 51,68.6 53,68.8 55,69.6 C 58,71 61,74 65,75.4 C 67,74.6 68,71.6 66,68 C 63,63 56,60.8 50,62.4 Z",fill=g3(33,61,67,76,"#FFFFFF","#D8D2E8","#8E88AA")),
  P("M 40,65.6 C 38,68 36.6,70.6 36,73 M 44.6,64.6 C 43,66.6 41.6,69 41,71 M 60,65.6 C 62,68 63.4,70.6 64,73 M 55.4,64.6 C 57,66.6 58.4,69 59,71 M 50,63.6 L 50,68",stroke="#6E6A8866",w=0.7),
])
fa("facebandana","Haydut bandanası","Bandit bandana",[
  P("M 21,62.4 C 40,59.4 60,59.4 79,62.4 L 64,73.4 C 58,75.8 42,75.8 36,73.4 Z",fill=g3(20,59,80,76,"#F0585E","#C8242E","#7A0E18")),
  P("M 22,63 C 40,60.2 60,60.2 78,63",stroke="#FFFFFF55",w=0.9),
  *[s for x,y in [(32,65),(41,63.6),(50,63.2),(59,63.6),(68,65),(36.6,69),(45.6,68),(54.4,68),(63.4,69),(43,72.4),(50,72),(57,72.4)] for s in [E(x,y,1.3,1.3,stroke="#FFFFFFCC",w=0.5),E(x,y,0.45,0.45,fill="#FFFFFF")]],
])
fa("grill","Hoparlör ağız","Speaker grille",[
  R(35.6,61.4,28.8,10.8,3.6,fill=g3(0,61,0,72.4,"#C9C6D6","#8C88AA","#4A4764"),stroke="#E4DFEE88",sw=0.7),
  *[R(x,63.6,2.2,6.4,1.1,fill="#0A0A12") for x in [38.6,42.8,47,51.2,55.4,59.6]],
  *[A(R(x+0.5,66,1.2,1.8,0.6,fill="theme-light"),"twinkle",1,1.2,o=i*0.17) for i,x in enumerate([38.6,42.8,47,51.2,55.4,59.6])],
  P("M 38,62.4 L 62,62.4",stroke="#FFFFFF77",w=0.5),
])
fa("fangs","Vampir dişleri","Fangs",[
  P("M 39.6,63.4 C 45,66.2 55,66.2 60.4,63.4",stroke="#FF6A7A",w=1.5),
  *M2([P("M 42.4,64.8 L 46.4,65.6 L 44.6,71.6 Z",fill=g3(42,64,47,72,"#FFFFFF","#F4F1FA","#C4BEDA")), P("M 47.6,65.8 L 49.6,66 L 48.6,68.4 Z",fill="#F4F1FA")]),
  A(P(_drop(55.4,71,3.4,1.4),fill="#E0303A"),"twinkle",1,0.5),
])
fa("equalizer","Ekolayzer ağız","Equalizer mouth",[
  *[A(R(x,round(67-h/2,2),3,h,1.5,fill=lin(0,61,0,73,(0,"theme-light"),(1,"theme"))),"beat",0.3,1.3,p=[x+1.5,67],o=i*0.14) for i,(x,h) in enumerate([(34.6,4),(39.2,7.4),(43.8,10.6),(48.4,6.4),(53,9.6),(57.6,5.4),(62.2,3.4)])],
])
fa("grillz","Altın dişler","Gold grillz",[
  P(_GRIN,fill=GOLD(37,62,62,74),stroke="#8F6418",w=0.8),
  P(vlines(_GRIN,[42,46,50,54,58],pad=0.5),stroke="#8F641899",w=0.6),
  P("M 38.4,67.4 C 46,69 54,69 61.6,67.4",stroke="#8F641899",w=0.6),
  gem(48,65,1.1,"#FFFFFF","#D8F4FF","#7AC8F0"),
  tw(57,64.6,2.2,"#FFFFFF"), tw(42.6,69.6,1.4,"#FFF6C8",0.5),
])
fa("firebreath","Ateş püskürtme","Fire breath",[
  A(P("M 53,66 C 60,57.6 70,58 76,51.6 C 77,58 82,60 86.6,57.6 C 84.6,66 78,72.4 70,73.4 C 63,74.2 57,71 53,66 Z",fill=g3(53,52,87,74,"#FFE46B","#FF8A1E","#D8301E")),"beat",0.07,1.8,p=[53,66]),
  A(P("M 56,66 C 61,61.6 67,61.6 72,58.6 C 73,62 76,63.6 79,63 C 77,67.6 72,70.6 67,70.6 C 62.6,70.6 58.6,68.6 56,66 Z",fill=g3(56,58,79,71,"#FFFFFF","#FFF1A0","#FFB81E")),"beat",0.1,1.8,p=[53,66],o=0.3),
  A(E(88,52,1.1,1.1,fill="#FFD84A"),"rise",6,0.6), A(E(82,49,0.9,0.9,fill="#FF8A1E"),"rise",6,0.6,o=0.5),
  P("M 46,65.6 C 48,67.4 51,67.4 53,65.6",stroke="#FFB81E",w=1.4),
])

# ---- Bıyıklar ----
def HAIR(c1,c2,c3): return lambda x1,y1,x2,y2: g3(x1,y1,x2,y2,c1,c2,c3)
BROWNH=HAIR("#E0AE74","#9A6236","#4E3018"); DARKH=HAIR("#9A8E84","#5A4E46","#2A2420"); GINGER=HAIR("#FFC08A","#E0782A","#8A3E0C"); WHITEH=HAIR("#FFFFFF","#E4DFEE","#9A94B4")
fa("pencilstache","İnce bıyık","Pencil mustache",M2([
  P("M 50,64.6 C 46,63 41,63.4 36.6,66.6 C 41,65.8 46,66 50,66.8 Z",fill=BROWNH(36,63,50,67)),
  P("M 47.6,65 C 45,64.4 42.6,64.6 40.6,65.4",stroke="#FFFFFF44",w=0.5),
]))
fa("chevron","Kalın bıyık","Chevron mustache",[
  P("M 50,62.4 C 44,62.4 37.6,65 34.6,70.4 C 40,69.2 46,68.6 50,68.6 C 54,68.6 60,69.2 65.4,70.4 C 62.4,65 56,62.4 50,62.4 Z",fill=DARKH(34,62,66,71)),
  P("M 40,66.4 L 38.6,69 M 44,64.8 L 43.2,68.4 M 48,64 L 47.8,68 M 52,64 L 52.2,68 M 56,64.8 L 56.8,68.4 M 60,66.4 L 61.4,69",stroke="#FFFFFF2E",w=0.6),
  P("M 42,64.6 C 45,63.4 48,63.2 50,63.2",stroke="#FFFFFF55",w=0.7),
])
fa("english","Sivri bıyık","English mustache",M2([
  P("M 50,64.4 C 44,62.6 34,64.8 25.6,62.4 C 32.6,68 44,67.2 50,66.8 Z",fill=GINGER(25,62,50,68)),
  P("M 47,65 C 42,64.4 36,65.2 31,64.8",stroke="#FFFFFF55",w=0.6),
]))
fa("dali","Dali bıyığı","Dalí mustache",[
  *M2([P("M 50,66 C 45,64.4 40,66.4 35.6,66.2 C 30,66 26.6,61 27.4,54.6",stroke=DARKH(27,54,50,67),w=1.9),
       P("M 50,66 C 46.6,64.8 43,65.6 40,66.2",stroke=DARKH(40,64,50,67),w=3)]),
  E(50,65.8,1.8,1.5,fill="#5A4E46"),
])
fa("horseshoe","At nalı bıyık","Horseshoe mustache",M2([
  P("M 50,62.6 C 45,62 39.6,63 38.2,67 L 37.6,75.4 L 41.4,75.4 L 42.2,68.6 C 44,67 47,66.6 50,66.8 Z",fill=BROWNH(37,62,50,76)),
  P("M 39.6,68 L 39.2,74",stroke="#FFFFFF44",w=0.6),
]))
fa("imperial","Kıvrık pala bıyık","Imperial mustache",[
  *M2([P("M 50,66.2 C 46,62.4 39,62.4 35,65.8 C 31.4,68.8 27.6,66.4 28.2,61.4 C 24.4,65.6 26,71.8 32,71.8 C 38,71.8 43,68.8 50,68.8 Z",fill=WHITEH(24,61,50,72)),
       P("M 46,65 C 42,64 38.6,65 36,67.4 M 31,69.6 C 28.6,69 27.4,67 27.6,64.8",stroke="#6E6A8866",w=0.6)]),
])
fa("santastache","Noel Baba bıyığı","Santa mustache",[
  *M2([P("M 50,63.4 C 46,60.4 40,61.4 37,64.4 C 32.4,64.4 29.6,68 31.4,71.2 C 34,74.2 40,73.2 43,70.6 C 46,70.6 48.6,69.6 50,68 Z",fill=WHITEH(30,60,50,74)),
       P("M 44,64 C 41,64 38.6,65.6 37.6,68 M 35,67.4 C 33.6,68.4 33.4,70 34.4,71.2",stroke="#8E88AA77",w=0.6)]),
  ball(50,62,2.6,"#FFC0B0","#F0808A","#C8505E"),
])
fa("colorstache","Renkli bıyık","Colour mustache",[
  *M2([P("M 50,65.8 C 46,62.4 40,62.8 36.6,66 C 33.6,68.8 29.6,68.4 27.4,65.6 C 29.4,72.6 38,74 44,70.4 C 47,68.8 49,68 50,68 Z",fill=g3(27,62,50,74,"theme-light","theme","theme-dark")),
       P("M 46.6,65 C 43.6,64 40.6,64.6 38,66.6",stroke="#FFFFFF77",w=0.8)]),
  tw(68,61,1.8,"#FFFFFF"),
])
# ---- Gagalar ve burunlar ----
fa("chickbeak","Civciv gagası","Chick beak",[
  P("M 45.2,67 L 54.8,67 L 50,72.8 Z",fill=g3(45,67,55,73,"#F09A2E","#D06A0E","#8E4206")),
  P("M 46.4,67 L 53.6,67 L 50,69.6 Z",fill="#A8202E"),
  P("M 43.6,63.4 C 46,62.4 54,62.4 56.4,63.4 L 50,68.4 Z",fill=g3(43,62,57,69,"#FFE98A","#FFB01E","#E0780A")),
  P("M 45.6,63.8 C 47.6,63.2 50,63 52,63.2",stroke="#FFFFFF88",w=0.7),
])
fa("parrotbeak","Papağan gagası","Parrot beak",[
  P("M 45,69.6 C 46.4,75.4 53.6,75.4 55,69.6 Z",fill=g3(45,69,55,76,"#5A5674","#2A2838","#12101C")),
  P("M 41.6,61.4 C 44,58.4 56,58.4 58.4,61.4 C 59.4,66.4 55.6,71 51.6,72.4 C 51.4,74 50.6,75 49.6,75.4 C 49.8,73.6 49.2,72.6 48.4,72.4 C 44.4,71 40.6,66.4 41.6,61.4 Z",fill=rad(47,62,16,(0,"#FFE98A"),(0.5,"#FF9A1E"),(1,"#D8401E"))),
  E(46.4,62.4,0.9,0.7,fill="#8E3A0A"), E(53.6,62.4,0.9,0.7,fill="#8E3A0A"),
  P("M 44.4,63.6 C 44.6,66 46,68.4 48,70",stroke="#FFFFFF88",w=0.9),
])
fa("eaglebeak","Kartal gagası","Eagle beak",[
  P("M 40.6,61.6 C 46,58.6 54,58.6 59.4,61.6 C 58.4,66 54.6,68 52.4,69.8 C 52.6,72.8 51,75 49,75.4 C 49.6,72.8 48.6,70.8 47,69.6 C 44,67.6 41.4,65 40.6,61.6 Z",fill=g3(40,59,60,76,"#FFF1A0","#F7C52E","#C8820E")),
  P("M 41.6,61.8 C 46.4,59.6 53.6,59.6 58.4,61.8 C 54,63 46,63 41.6,61.8 Z",fill="#FFFBE0AA"),
  E(46.6,63.8,1,0.6,fill="#8A5A0A"), E(53.4,63.8,1,0.6,fill="#8A5A0A"),
  P("M 50,66 C 50.6,69 50.6,72 49.6,74.4",stroke="#8A5A0A66",w=0.6),
])
fa("toucan","Tukan gagası","Toucan beak",[
  P("M 44,61.6 C 52,56.6 72,57.6 82.6,66 C 76,72.6 56,74.4 44,70.4 C 42.6,67.6 42.6,64.4 44,61.6 Z",fill=lin(44,0,83,0,(0,"#FFE46B"),(0.45,"#FF9A1E"),(0.8,"#E0303A"),(0.9,"#1A1826"),(1,"#1A1826"))),
  P("M 44,66.4 C 56,68.4 70,68.4 81.6,66.4",stroke="#1A182699",w=0.8),
  P("M 47,62.4 C 54,59.6 64,59.8 72,62.4",stroke="#FFFFFF99",w=1.1),
  P("M 44,61.6 C 42.6,64.4 42.6,67.6 44,70.4",stroke="#3EAE5E",w=1.6),
])
fa("bearsnout","Ayı burnu","Bear snout",[
  P(ell(50,67.2,9.4,7),fill=rad(46.6,64,13,(0,"#F4D4A8"),(0.55,"#C8935A"),(1,"#7A4A26"))),
  P("M 45.4,62.6 C 47,61 53,61 54.6,62.6 C 54.6,65.6 52,67.4 50,67.4 C 48,67.4 45.4,65.6 45.4,62.6 Z",fill=g3(45,61,55,68,"#5A4636","#2A1E14","#0E0A06")),
  E(48.4,62.8,1.4,0.8,fill="#FFFFFF88"),
  P("M 50,67.4 L 50,69.6 M 50,69.6 C 48.4,71.8 45.6,71.6 44.6,70 M 50,69.6 C 51.6,71.8 54.4,71.6 55.4,70",stroke="#4E3018",w=0.9),
])
fa("koalanose","Koala burnu","Koala nose",[
  P(ell(50,65.6,4.8,6.4),fill=rad(48,62.6,8,(0,"#6E6A88"),(0.5,"#2A2838"),(1,"#0A0A12")),stroke="#8C88AA66",w=0.5),
  E(48.2,62.4,1.4,2,fill="#FFFFFF66"),
  P("M 45,73.6 C 47.6,75.2 52.4,75.2 55,73.6",stroke="#FFFFFFAA",w=1),
  *M2([E(24,66.6,4.6,2.8,fill=rad(24,66.6,4.8,(0,"#FF9AB4AA"),(1,"#FF9AB400")))]),
])
fa("foxsnout","Tilki burnu","Fox snout",[
  *M2([P("M 40,61.6 C 34,61.4 28.6,64.6 26.6,69.6 C 31.6,68.6 36,70 40.6,67 Z",fill=g3(26,61,41,70,"#FFB46A","#F0802E","#A84A0E"))]),
  P("M 38.6,61.6 C 44,63.6 56,63.6 61.4,61.6 C 60.4,69 55,74.6 50,75.2 C 45,74.6 39.6,69 38.6,61.6 Z",fill=g3(38,61,62,76,"#FFFFFF","#F8F5FF","#CFC9E0")),
  P("M 47,68.6 C 48.4,67.6 51.6,67.6 53,68.6 C 52.6,70.6 51,71.8 50,71.8 C 49,71.8 47.4,70.6 47,68.6 Z",fill=g3(47,67,53,72,"#5A4636","#2A1E14","#0E0A06")),
  P("M 50,71.8 L 50,73.2 M 50,73.2 C 49,74.2 47.8,74 47.4,73.2 M 50,73.2 C 51,74.2 52.2,74 52.6,73.2",stroke="#5A4E46",w=0.6),
  *M2([E(x,y,0.5,0.5,fill="#8C88AA") for x,y in [(43.6,66),(42.6,68),(45,68.4)]]),
])
fa("tigermuzzle","Kaplan ağzı","Tiger muzzle",[
  *M2([P("M 26.6,61.6 L 34,63.8 M 25.6,66.4 L 33,67.2 M 27.6,71.4 L 34,70.4",stroke=g3(25,61,34,72,"#FFC06A","#FF8A1E","#C8500A"),w=1.6),
       P("M 39.6,65.6 L 27,63.4 M 39.4,68 L 26,69",stroke="#FFFFFF88",w=0.5),
       P(ell(45.4,68,5.8,4.8),fill=rad(43.6,66,7.6,(0,"#FFFFFF"),(0.6,"#F8F5FF"),(1,"#C8C0DC"))),
       *[E(x,y,0.5,0.5,fill="#5A4E46") for x,y in [(43,67),(41.6,69),(44.6,69.6)]]]),
  P("M 46.6,62.4 C 48,61.6 52,61.6 53.4,62.4 C 53,64.6 51.2,65.8 50,65.8 C 48.8,65.8 47,64.6 46.6,62.4 Z",fill=g3(46,61,54,66,"#FFB0C4","#F0708A","#B83A5A")),
  P("M 50,65.8 L 50,68.4",stroke="#5A4E46",w=0.8),
  P("M 47.6,72.4 C 48.6,74.6 51.4,74.6 52.4,72.4 Z",fill="#B83A5A"),
])
fa("bullnose","Boğa burnu","Bull nose",[
  P(ell(50,66,12.6,6.6),fill=rad(45.6,63,17,(0,"#FFE0D4"),(0.55,"#F0A89A"),(1,"#B8685E"))),
  E(44.4,65.6,1.9,2.6,fill="#7A3A34"), E(55.6,65.6,1.9,2.6,fill="#7A3A34"),
  P("M 40,62.6 C 43,61 47,60.6 50,60.6",stroke="#FFFFFF88",w=1),
  P("M 47.2,69 C 45.6,74.6 54.4,74.6 52.8,69",stroke=GOLD(46,69,54,75),w=1.5),
  tw(55,73.6,1.3,"#FFFFFF"),
])
fa("sharkteeth","Köpekbalığı dişleri","Shark teeth",[
  P("M 33.6,62.6 C 44,60.2 56,60.2 66.4,62.6 C 64.6,71 57,75.2 50,75.2 C 43,75.2 35.4,71 33.6,62.6 Z",fill=g3(33,60,67,76,"#C8243A","#8E0C1E","#4A0410"),stroke="#FFFFFF55",w=0.6),
  P(poly([(35,62.8),(37.6,67),(40.2,62.2),(42.8,67.2),(45.4,61.8),(48,67.4),(50.6,61.6),(53.2,67.4),(55.8,61.8),(58.4,67.2),(61,62.2),(63.6,67),(65,62.8),(56,61),(44,61)]),fill=g3(35,61,65,68,"#FFFFFF","#F8F5FF","#CFC9E0")),
  P(poly([(39.6,71.6),(42,68.6),(44.6,73.2),(47.2,69.4),(50,74.2),(52.8,69.4),(55.4,73.2),(58,68.6),(60.4,71.6),(55,74.6),(50,75.2),(45,74.6)]),fill="#F4F1FA"),
])

# =================================== YAN (38) ===================================
# Kafanın sağında, yerde duran eşyalar: x 99…119, zemin y 101.
def SH(w=7.4,x=108): return E(x,101,w,1.5,fill="#00000026")
def mir(shapes): return [_map_shape(s,lambda x,y:(216-x,y),flip=True) for s in shapes]
def S2(shapes): return shapes+mir(shapes)
def pot(c=("#F0A27A","#C8683E","#84381C")):
    return [P("M 103,92.6 L 113,92.6 L 111.8,100.2 C 111.6,101 104.4,101 104.2,100.2 Z",fill=g3(103,0,113,0,*c)), R(102.2,90.6,11.6,2.6,1.2,fill=g3(102,0,114,0,*c)), P("M 104.6,93.6 L 105.2,99.4",stroke="#FFFFFF55",w=0.8)]
GRN=("#B8F28A","#5CC85A","#2E8A3E")
sd("plant","Saksı bitkisi","Potted plant",[SH(),
  *[A(_leaf(108,91.4,a,l,w,GRN),"sway",3,0.4,p=[108,91.4],o=o) for a,l,w,o in [(-160,9,2.6,0),(-20,9,2.6,0.5),(-130,12.6,3.2,0.2),(-50,12.6,3.2,0.7),(-90,15.4,3.6,0.4)]],
  *pot(),
])
sd("shroom","Mantar","Mushroom",[SH(),
  P("M 100.6,101 C 100.4,98.6 101,97.4 101.2,96.4 L 103.2,96.4 C 103.4,97.4 104,98.6 103.8,101 Z",fill="#FFF1DC"), P("M 98.6,96.8 C 98.6,91.6 105.8,91.6 105.8,96.8 C 104,97.6 100.4,97.6 98.6,96.8 Z",fill=g3(98,92,106,98,"#FFB46A","#F0802E","#A84A0E")),
  P("M 106.2,101 C 105.6,95.6 106.6,92.6 107,90.4 L 112,90.4 C 112.4,92.6 113.4,95.6 112.8,101 Z",fill=g3(106,0,113,0,"#FFFFFF","#FFF1DC","#D8C4A4")),
  P("M 100.4,91 C 100.4,76.6 118.6,76.6 118.6,91 C 114,93 105,93 100.4,91 Z",fill=rad(106,81,14,(0,"#FF9A8A"),(0.55,"#E0303A"),(1,"#84101C"))),
  *[E(x,y,rx,ry,fill="#FFFFFFF0") for x,y,rx,ry in [(106,84,1.9,1.5),(112.6,82.6,1.6,1.3),(110,88,1.5,1.2),(115.6,87.4,1.2,1),(103.4,88.4,1.1,0.9)]],
  P("M 107.6,92.6 C 109,93.2 110.6,93.2 112,92.6",stroke="#C8B08A",w=0.5),
])
def _penta(cx,cy,r,rot=-90): return ngon(cx,cy,r,5,rot)
sd("soccerball","Futbol topu","Soccer ball",[SH(6.4),
  ball(108,94.6,6.4,"#FFFFFF","#F0ECF8","#B0A8C8"),
  P(_penta(108,94.2,2.3),fill="#22202E"),
  P("M 108,91.9 L 108,89 M 110.2,93.5 L 113,92.2 M 109.35,96.05 L 111.2,98.6 M 106.65,96.05 L 104.8,98.6 M 105.8,93.5 L 103,92.2",stroke="#22202E",w=0.7),
  P("M 105.6,88.8 C 107,88.2 109,88.2 110.4,88.8 L 108,89.6 Z M 113.6,91 C 114.2,92.4 114.4,94 114.2,95.4 L 112.8,92.4 Z M 102.4,91 C 101.8,92.4 101.6,94 101.8,95.4 L 103.2,92.4 Z M 111.4,98.4 L 112.6,99.4 C 111.4,100.4 110,100.8 108.6,101 Z M 104.6,98.4 L 103.4,99.4 C 104.6,100.4 106,100.8 107.4,101 Z",fill="#22202E"),
  E(105.4,91.6,1.6,1,fill="#FFFFFFCC"),
])
def flame(x,y,h,w,o=0,amt=0.14):
    return [A(P(f"M {x},{y-h} C {x+w},{y-h*0.55} {x+w*0.9},{y} {x},{y} C {x-w*0.9},{y} {x-w},{y-h*0.55} {x},{y-h} Z",fill=g3(x,y-h,x,y,"#FFF6C8","#FFB81E","#F0602A")),"beat",amt,1.6,p=[x,y],o=o),
            A(P(f"M {x},{y-h*0.55} C {x+w*0.45},{y-h*0.3} {x+w*0.4},{y} {x},{y} C {x-w*0.4},{y} {x-w*0.45},{y-h*0.3} {x},{y-h*0.55} Z",fill="#FFFBE0"),"beat",amt,1.6,p=[x,y],o=o+0.2)]
sd("candle","Mum","Candle",[SH(6),
  A(E(108,80,7,7,fill=rad(108,80,7,(0,"#FFE46B55"),(1,"#FFE46B00"))),"twinkle",1,0.7),
  E(108,99.6,6.2,1.6,fill=BRASS(102,98,114,101)),
  R(105.2,85.6,5.6,14,1.4,fill=g3(105,0,111,0,"#FFFFFF","#FFF4DC","#D8C8A8")),
  P("M 105.2,87 C 105.2,85.4 110.8,85.4 110.8,87 C 110.8,89.6 109.8,90 109.6,88.4 C 109,91.6 107.6,91.6 107.4,88.6 C 107,90.4 105.2,90.4 105.2,87 Z",fill="#FFFFFF"),
  P("M 108,85.6 L 108,83.6",stroke="#3C3954",w=0.7),
  *flame(108,84,6.6,2.6),
])
sd("frog","Kurbağa","Frog",[SH(7.6),
  P(ell(108,96,7.6,5.2),fill=rad(105,93.6,10,(0,"#C8F28A"),(0.55,"#5CC85A"),(1,"#2A7A36"))),
  E(108,97.6,4.6,2.8,fill="#E8FFC8"),
  *S2([ball(104.2,90.6,2.7,"#C8F28A","#5CC85A","#2A7A36"), E(104.2,90.4,1.7,1.7,fill="#FFFFFF"), A(E(104.5,90.5,0.9,1,fill=INK),"twinkle",1,0.25),
       E(102.4,100.2,2.6,1.1,fill="#3E9A4E")]),
  P("M 104.4,95 C 106.4,96.6 109.6,96.6 111.6,95",stroke="#1E5A2E",w=0.8),
  E(103.6,95.6,1,0.6,fill="#FF9AB4AA"), E(112.4,95.6,1,0.6,fill="#FF9AB4AA"),
])
def book(y,x,w,h,c,rot=0):
    out=[R(x,y,w,h,0.7,fill=g3(0,y,0,y+h,*c)), R(x+w-2.4,y+0.7,2,h-1.4,0.3,fill="#FFFBEA"), P(f"M {x+1.6},{y+0.5} L {x+1.6},{y+h-0.5}",stroke="#FFFFFF55",w=0.5)]
    return [rotshape(s,rot,x+w/2,y+h/2) for s in out] if rot else out
sd("books","Kitap yığını","Stack of books",[SH(8),
  *book(97.2,100.6,15,3.6,("#7AA8FF","#3E6EDC","#1E3E98")),
  *book(93.6,102,13,3.6,("#FF8A8E","#D8343A","#8E141C")),
  *book(90,101,14.4,3.6,("#8AE6A8","#2EAE62","#146A38")),
  *book(86,102.6,12,3.6,("#FFE98A","#F2B81E","#B07A0A"),-8),
  P("M 106,89.6 L 106,93.2 L 107,92.4 L 108,93.2 L 108,89.6",fill="#E5484D"),
])
sd("sunflower","Ayçiçeği","Sunflower",[SH(),
  A(P("M 108,91.6 C 107,84 109,78 108,72",stroke="#3E9A4E",w=1.6),"sway",3,0.4,p=[108,91.6]),
  A(_leaf(108,86,-160,6.4,2.4,GRN),"sway",3,0.4,p=[108,91.6]), A(_leaf(108,82,-20,6.4,2.4,GRN),"sway",3,0.4,p=[108,91.6]),
  *[A(E(round(108+6*math.cos(math.radians(30*i)),2),round(70+6*math.sin(math.radians(30*i)),2),2.3,2.3,fill=g3(102,64,114,76,"#FFF1A0","#FFC81E","#E08A0A")),"sway",3,0.4,p=[108,91.6]) for i in range(12)],
  A(ball(108,70,4,"#B8824A","#7A4A1E","#3A200A"),"sway",3,0.4,p=[108,91.6]),
  *pot(),
])
sd("gift","Hediye paketi","Gift box",[SH(7.6),
  R(102,89,12,12,1.2,fill=g3(102,89,114,101,"theme-light","theme","theme-dark")),
  R(100.8,85.8,14.4,4.2,1.2,fill=g3(100,85,116,90,"theme-light","theme","theme-dark")), P("M 100.8,90 L 115.2,90",stroke="#00000033",w=0.6),
  R(106.7,85.8,2.6,15.2,0,fill=GOLD(106,85,110,101)), 
  *S2([P("M 108,85.6 C 105,80 99.6,80.4 101,84.4 C 102,86.4 105.6,86.4 108,85.6 Z",fill=GOLD(100,80,108,86),stroke="#8F641866",w=0.4)]),
  ball(108,85.2,1.5,"#FFF6C8","#F7CC4A","#A8701A"),
  P("M 103.4,91.6 L 103.4,99",stroke="#FFFFFF44",w=0.8),
  tw(116,82,1.8,"#FFFFFF"),
])
sd("puppy","Yavru köpek","Puppy",[SH(7.6),
  A(P("M 113.4,97 C 117,96 118.4,92.4 117,90",stroke=g3(113,90,118,97,"#E8BC8A","#B07A44","#6E4420"),w=2.2),"sway",12,1.4,p=[113.4,97]),
  P(ell(108,95.4,6,5.6),fill=rad(106,93,8,(0,"#F4D4A8"),(0.6,"#C8935A"),(1,"#7A4A26"))),
  E(108,97.4,3.2,3.2,fill="#FFF1DC"),
  E(105.4,100,1.9,1.1,fill="#FFF1DC"), E(110.6,100,1.9,1.1,fill="#FFF1DC"),
  P(ell(108,86.2,5.8,5),fill=rad(106.4,84,7.6,(0,"#F4D4A8"),(0.6,"#C8935A"),(1,"#8A5830"))),
  *S2([P("M 103.2,82.6 C 100,83 99,88.6 100.6,91.4 C 102.8,90.6 104,87 104.4,84 Z",fill=g3(99,82,105,92,"#A8703A","#6E4420","#3A2010")),
       A(E(105.8,85.6,0.9,1.1,fill=INK),"twinkle",1,0.25)]),
  E(108,88.4,2.9,2.2,fill="#FFF1DC"), E(108,87.4,1.1,0.8,fill=INK),
  P("M 107.2,89.6 L 108.8,89.6 L 108.8,90.6 C 108.8,91.8 107.2,91.8 107.2,90.6 Z",fill="#FF7A9A"),
])
sd("cupcake","Cupcake","Cupcake",[SH(6.6),
  P("M 102.6,92.6 L 113.4,92.6 L 111.8,100.4 C 111.6,101 104.4,101 104.2,100.4 Z",fill=g3(102,0,114,0,"theme-light","theme","theme-dark")),
  P("M 105,93 L 105.6,100.4 M 108,93 L 108,100.6 M 111,93 L 110.4,100.4",stroke="#FFFFFF66",w=0.8),
  E(108,91.6,6.8,2.8,fill=g3(101,89,115,94,"#FFE6F0","#FF9EC0","#D85A8A")), E(108,88.4,5,2.6,fill=g3(103,86,113,91,"#FFE6F0","#FFA8C8","#E06A96")), E(108,85.6,3.2,2.2,fill=g3(105,83,111,88,"#FFF0F6","#FFB4D0","#E87AA2")),
  ball(108,82.6,2,"#FF9AA0","#D81E34","#70081A"), P("M 108.4,81 C 109,79.4 110,78.6 111.4,78.4",stroke="#5A8A2E",w=0.6),
  *[R(x,y,1.6,0.6,0.3,fill=c) for x,y,c in [(103.6,91,"#4AA8FF"),(110.6,91.6,"#FFE46B"),(106,88,"#4AE6A0"),(110,87.6,"#FFFFFF")]],
])
sd("basketball","Basketbol topu","Basketball",[SH(5.6),
  A(ball(108,92,6.6,"#FFC08A","#F07A1E","#9A3E06"),"bob",3,0.9),
  A(P("M 101.4,92 L 114.6,92 M 108,85.4 L 108,98.6 M 103,87.6 C 105.6,90 105.6,94 103,96.4 M 113,87.6 C 110.4,90 110.4,94 113,96.4",stroke="#3A1E0A",w=0.7),"bob",3,0.9),
  A(E(105.4,88.8,1.6,1,fill="#FFFFFF88"),"bob",3,0.9),
])
sd("bunny","Tavşancık","Bunny",[SH(7),
  ball(113,97.6,2,"#FFFFFF","#F4F1FA","#C8C0DC"),
  P(ell(108,95.6,5.6,5.4),fill=rad(106,93,8,(0,"#FFFFFF"),(0.6,"#F0ECF8"),(1,"#B8B0CC"))),
  E(105.6,100,1.9,1.1,fill="#FFFFFF"), E(110.4,100,1.9,1.1,fill="#FFFFFF"),
  *S2([A(P("M 104,84 C 102,78 102.6,71.6 105,70.6 C 107.4,71.6 107.4,78 107,84 Z",fill=g3(102,70,108,84,"#FFFFFF","#F0ECF8","#C8C0DC")),"sway",3,0.5,p=[105.6,84]),
       A(P("M 104.8,82.6 C 103.8,78 104,74 105,73 C 106,74 106.2,78 106,82.6 Z",fill="#FFB8D0"),"sway",3,0.5,p=[105.6,84]),
       ]),
  P(ell(108,87.4,5.4,4.6),fill=rad(106.4,85.4,7,(0,"#FFFFFF"),(0.6,"#F4F1FA"),(1,"#C8C0DC"))),
  A(E(105.8,87,0.9,1.1,fill=INK),"twinkle",1,0.25), A(E(110.2,87,0.9,1.1,fill=INK),"twinkle",1,0.25),
  E(104.4,89.2,1.1,0.7,fill="#FF9AB4AA"), E(111.6,89.2,1.1,0.7,fill="#FF9AB4AA"),
  P("M 107.4,88.6 L 108.6,88.6 L 108,89.4 Z",fill="#FF7A9A"), P("M 108,89.4 L 108,90.2 M 108,90.2 C 107.4,91 106.6,90.8 106.4,90.2 M 108,90.2 C 108.6,91 109.4,90.8 109.6,90.2",stroke="#8C88AA",w=0.4),
])
sd("snowman","Kardan adam","Snowman",[SH(7.4),
  P("M 103.4,90 L 99,86.6 M 100.6,87.8 L 99.6,89.4 M 112.6,90 L 117,86.6 M 115.4,87.8 L 116.4,89.4",stroke="#6E4420",w=0.8),
  ball(108,95,6.4,"#FFFFFF","#F4F8FF","#B4C4E0"), ball(108,85.4,4.6,"#FFFFFF","#F4F8FF","#B4C4E0"),
  P("M 103.8,88 C 106,89.8 110,89.8 112.2,88 L 112.4,90 C 110,91.6 106,91.6 103.6,90 Z",fill=g3(103,88,113,92,"theme-light","theme","theme-dark")), P("M 110.6,90.4 L 111.6,94.6 L 109.4,94.4 Z",fill="theme"),
  E(106.4,84.4,0.7,0.8,fill=INK), E(109.6,84.4,0.7,0.8,fill=INK), P("M 108,85.6 L 112,86.4 L 108,87 Z",fill="#FF8A1E"),
  E(108,93,0.7,0.7,fill=INK), E(108,95.6,0.7,0.7,fill=INK), E(108,98.2,0.7,0.7,fill=INK),
  R(104.6,76,6.8,5.4,0.8,fill=g3(104,0,112,0,"#4A4A5A","#22222C","#0A0A10")), R(103,80.8,10,1.4,0.7,fill="#22222C"), R(104.6,79.2,6.8,1.3,0,fill="#E5484D"),
])
sd("desklamp","Masa lambası","Desk lamp",[SH(6,110),
  A(P("M 100.6,84.6 L 97,99.6 L 110,97 L 106,82.6 Z",fill=lin(103,83,103,100,(0,"#FFE98A88"),(1,"#FFE98A00"))),"twinkle",1,0.5),
  E(110.6,99.8,5.2,1.5,fill=g3(105,98,116,101,"#8C88AA","#5A5674","#2A2838")),
  P("M 111,99 L 114.6,88 L 106.4,80.4",stroke=g3(106,80,115,99,"#C9C6D6","#8C88AA","#5A5674"),w=1.5),
  ball(114.6,88,1.3,"#FFFFFF","#C9C6D6","#5A5674"),
  P("M 109.6,78 L 106.6,83.6 C 104.6,85.6 100,84.4 99.4,82 C 100.6,78.6 105,76.4 109.6,78 Z",fill=g3(99,76,110,86,"theme-light","theme","theme-dark")),
  E(103,83.6,2.4,1.4,fill="#FFF6C8"),
])
sd("fishbowl","Akvaryum","Fish bowl",[SH(7.4),
  P(ell(108,92.4,8.4,8.2),fill="#BFE8FF2A",stroke="#FFFFFF77",w=0.7),
  P("M 100.2,90 C 104,88.6 112,88.6 115.8,90 C 117,96 113,100.6 108,100.6 C 103,100.6 99,96 100.2,90 Z",fill=g3(100,89,116,101,"#8AD8FF99","#3EA8F099","#1A6AC899")),
  E(104.4,99,1.2,0.8,fill="#F0D4AC"), E(107.6,99.8,1.4,0.8,fill="#D8B48A"), E(111.4,99.2,1.2,0.8,fill="#F0D4AC"),
  P("M 112.6,99.6 C 112,97 113.4,95.6 112.8,93.4",stroke="#3EAE5E",w=0.8),
  A(P("M 110.6,94 C 109,91.6 105.6,91.6 104,94 C 105.6,96.4 109,96.4 110.6,94 Z M 110.2,94 L 113,92 L 113,96 Z",fill=g3(104,92,113,96,"#FFD08A","#FF8A1E","#D8500A")),"bob",1.2,0.5),
  A(E(105.8,93.6,0.5,0.5,fill=INK),"bob",1.2,0.5),
  E(108,84.6,5.2,1.3,stroke="#FFFFFFAA",w=0.8),
  P("M 102,90 C 102.4,87.6 103.6,86 105,85.2",stroke="#FFFFFFAA",w=0.8),
  A(E(104.6,90.4,0.7,0.7,stroke="#FFFFFFCC",w=0.4),"rise",3,0.5),
])
sd("penguin","Penguen","Penguin",[SH(6.6),
  E(105.2,100.2,2.4,1.1,fill="#FF9A1E"), E(110.8,100.2,2.4,1.1,fill="#FF9A1E"),
  P(ell(108,91.6,6.6,9),fill=rad(105.6,87,11,(0,"#5A6E98"),(0.55,"#26324E"),(1,"#0E1424"))),
  *S2([P("M 101.8,89 C 99.6,91.6 99.4,95 100.6,97 C 102,95.6 102.6,92.6 102.6,90 Z",fill="#1A2238")]),
  P(ell(108,93.6,4.5,6.6),fill=g3(103,87,113,100,"#FFFFFF","#F4F8FF","#C4D0E4")),
  E(105.8,86.4,1.5,1.7,fill="#FFFFFF"), E(110.2,86.4,1.5,1.7,fill="#FFFFFF"),
  A(E(106,86.6,0.7,0.9,fill=INK),"twinkle",1,0.25), A(E(110,86.6,0.7,0.9,fill=INK),"twinkle",1,0.25),
  P("M 106.6,88.4 L 109.4,88.4 L 108,90.4 Z",fill=g3(106,88,110,90.4,"#FFD84A","#FF9A1E","#D8640A")),
  E(104.2,89.6,1,0.6,fill="#FF9AB488"), E(111.8,89.6,1,0.6,fill="#FF9AB488"),
])
sd("teddy","Oyuncak ayı","Teddy bear",[SH(7.4),
  *S2([ball(103.6,80.8,2.6,"#D8A878","#9A6A3E","#5E3C1E"), E(103.8,81,1.3,1.3,fill="#F4D4A8"),
       E(102.6,93,2.2,3,fill=g3(100,90,105,96,"#C8935A","#9A6A3E","#5E3C1E")), ball(104.4,99.4,2.5,"#D8A878","#9A6A3E","#5E3C1E"), E(104.2,99.6,1.3,1.3,fill="#F4D4A8")]),
  P(ell(108,94.6,5.6,5.8),fill=rad(106,92,8,(0,"#E0B484"),(0.6,"#A8743E"),(1,"#5E3C1E"))),
  E(108,95.6,3.2,3.6,fill="#F4D4A8"),
  P(ell(108,85.4,5.6,5),fill=rad(106.4,83.4,7.4,(0,"#E0B484"),(0.6,"#A8743E"),(1,"#6A4424"))),
  E(108,87.2,2.6,2,fill="#F4D4A8"), E(108,86.4,1,0.7,fill=INK), P("M 108,87 L 108,88 M 108,88 C 107.4,88.8 106.8,88.6 106.6,88.2 M 108,88 C 108.6,88.8 109.2,88.6 109.4,88.2",stroke="#5E3C1E",w=0.4),
  E(105.8,84.6,0.8,0.9,fill=INK), E(110.2,84.6,0.8,0.9,fill=INK),
  P("M 108,90.6 L 104.6,89 L 104.6,92.2 Z M 108,90.6 L 111.4,89 L 111.4,92.2 Z",fill=g3(104,89,112,92,"theme-light","theme","theme-dark")), E(108,90.6,1,0.9,fill="theme-dark"),
])
sd("bubbletea","Bubble tea","Bubble tea",[SH(6),
  P("M 112,76 L 108.6,92",stroke=g3(108,76,112,92,"theme-light","theme","theme-dark"),w=1.6),
  P("M 103,85 L 113,85 L 111.8,100 C 111.6,101 104.4,101 104.2,100 Z",fill=g3(103,85,113,101,"#FFE8D0C8","#E8B88AC8","#B8804EC8"),stroke="#FFFFFF77",w=0.6),
  *[E(x,y,1,1,fill="#2A1A12") for x,y in [(105.4,99),(107.6,99.4),(109.8,99),(106.4,97.2),(108.8,97.4),(110.6,97.2),(105.2,95.6),(107.6,95.6)]],
  P("M 102.4,85 C 102.4,81 113.6,81 113.6,85 Z",fill="#FFFFFF55",stroke="#FFFFFF99",w=0.6), R(102,84.4,12,1.6,0.8,fill="#FFFFFFCC"),
  P("M 104.4,87 L 105,94",stroke="#FFFFFF88",w=0.8),
  E(106.6,90.2,0.6,0.7,fill=INK), E(109.6,90.2,0.6,0.7,fill=INK), P("M 107.2,91.6 C 107.8,92.4 108.4,92.4 109,91.6",stroke=INK,w=0.4),
])
sd("pumpkin","Balkabağı feneri","Jack-o'-lantern",[SH(8),
  A(E(108,94,10,8,fill=rad(108,94,10,(0,"#FFB81E44"),(1,"#FFB81E00"))),"twinkle",1,0.6),
  P("M 107.4,87.6 C 107,85 108,83.4 110,82.6 L 110.8,84 C 109.6,84.8 109.2,86 109.4,87.6 Z",fill=g3(107,82,111,88,"#7EC85A","#3E8A3E","#1E5A2E")),
  P(ell(103.6,94,4.4,6.6),fill=g3(99,88,108,101,"#FFB46A","#F07A1E","#A8480A")), P(ell(112.4,94,4.4,6.6),fill=g3(108,88,117,101,"#FFA85A","#E86E14","#9A4006")),
  P(ell(108,94,5,7),fill=rad(106.4,90.6,9,(0,"#FFC88A"),(0.55,"#F5861E"),(1,"#B8500A"))),
  A(P("M 103.4,91.4 L 106.2,92.8 L 103.6,93.6 Z M 112.6,91.4 L 109.8,92.8 L 112.4,93.6 Z M 103,96 L 105,97.4 L 106.6,96.2 L 108,97.6 L 109.4,96.2 L 111,97.4 L 113,96 C 111.6,99.4 104.4,99.4 103,96 Z",fill=g3(103,91,113,99,"#FFF6C8","#FFD84A","#FF9A1E")),"twinkle",1,0.6),
])
sd("lantern","Kamp feneri","Camp lantern",[SH(6.6),
  A(E(108,92,9,9,fill=rad(108,92,9,(0,"#FFD84A55"),(1,"#FFD84A00"))),"twinkle",1,0.6),
  P("M 104.6,83 C 104.6,76.6 111.4,76.6 111.4,83",stroke=METAL(104,77,112,83),w=1),
  R(104.4,82.6,7.2,2.6,1,fill=g3(104,82,112,85,"theme-light","theme","theme-dark")),
  R(104,85,8,11.6,2,fill=rad(108,91,8,(0,"#FFFBE0"),(0.5,"#FFD84AD0"),(1,"#F0902EA0"))),
  P("M 106,85.2 L 106,96.4 M 110,85.2 L 110,96.4",stroke="#5A567488",w=0.6),
  *flame(108,93.6,4.4,1.6),
  R(103.2,96.4,9.6,4.4,1.2,fill=g3(103,96,113,101,"theme-light","theme","theme-dark")),
])
sd("owl","Baykuş","Owl",[SH(6.6),
  P("M 102.6,82 L 103.4,78 L 106.4,80.6 Z M 113.4,82 L 112.6,78 L 109.6,80.6 Z",fill="#6A4424"),
  P(ell(108,91.4,6.6,9),fill=rad(105.6,87,11,(0,"#D8A878"),(0.55,"#9A6A3E"),(1,"#4E3018"))),
  P(ell(108,94.6,4.2,5.4),fill="#F4D4A8"),
  P("M 105.6,92.6 C 106.2,93.4 107,93.4 107.6,92.6 M 108.4,92.6 C 109,93.4 109.8,93.4 110.4,92.6 M 107,95.4 C 107.6,96.2 108.4,96.2 109,95.4 M 105.6,97.6 C 106.2,98.4 107,98.4 107.6,97.6 M 108.4,97.6 C 109,98.4 109.8,98.4 110.4,97.6",stroke="#B8824A",w=0.5),
  *S2([P("M 102,89 C 100.2,92 100.2,96 101.6,98.6 C 103,96.6 103.4,92.6 103,89.6 Z",fill="#6A4424"),
       E(105.2,86.4,2.8,2.8,fill="#FFFBEA",stroke="#6A4424",w=0.5), A(E(105.4,86.4,1.3,1.4,fill=INK),"twinkle",1,0.25), E(105,85.8,0.45,0.45,fill="#FFFFFF"),
       E(105.6,100.2,1.6,0.9,fill="#FF9A1E")]),
  P("M 107.2,88 L 108.8,88 L 108,89.8 Z",fill="#FF9A1E"),
])
sd("hourglass","Kum saati","Hourglass",[SH(6.6),
  P("M 103.4,81.4 L 103.4,99 M 112.6,81.4 L 112.6,99",stroke=BRASS(103,81,113,99),w=1),
  P("M 104.4,81.6 L 111.6,81.6 C 111.6,86.6 108.8,88.6 108.5,90.2 C 108.8,91.8 111.6,94 111.6,98.8 L 104.4,98.8 C 104.4,94 107.2,91.8 107.5,90.2 C 107.2,88.6 104.4,86.6 104.4,81.6 Z",fill="#BFE8FF2E",stroke="#FFFFFF88",w=0.6),
  P("M 105.4,84.6 L 110.6,84.6 C 110,87 108.6,88.4 108,89.4 C 107.4,88.4 106,87 105.4,84.6 Z",fill=g3(105,84,111,90,"theme-light","theme","theme-dark")),
  P("M 104.8,98.6 C 105.4,95.6 107,94.6 108,94.6 C 109,94.6 110.6,95.6 111.2,98.6 Z",fill=g3(104,94,112,99,"theme-light","theme","theme-dark")),
  A(P("M 108,89.6 L 108,94.6",stroke="theme-light",w=0.6),"twinkle",1,1.4),
  R(102.4,79.4,11.2,2.4,1,fill=BRASS(102,79,114,82)), R(102.4,98.6,11.2,2.4,1,fill=BRASS(102,98,114,101)),
  P("M 105.6,83 C 105.8,85 106.4,86.4 107,87.4",stroke="#FFFFFFAA",w=0.6),
])
sd("guitar","Gitar","Guitar",[SH(6.6,107),
  P("M 109.4,84.6 L 113.6,66.6",stroke=g3(109,66,114,85,"#5A4636","#3A2412","#1E1208"),w=2.2),
  P("M 112.6,66.8 L 115,67.4 L 115.8,63.4 L 113.4,62.8 Z",fill="#2A1E14"), E(112.6,64,0.5,0.5,fill="#C9C6D6"), E(116,65.6,0.5,0.5,fill="#C9C6D6"),
  P(ell(106.6,94,6.4,6.6),fill=rad(104.6,91,9,(0,"#F4C88A"),(0.55,"#D08A3A"),(1,"#7A4212"))), P(ell(108.4,86.6,4.4,4.2),fill=rad(107,85,6,(0,"#F4C88A"),(0.55,"#D08A3A"),(1,"#7A4212"))),
  E(107.6,90.6,2.1,2.1,fill="#2A1608",stroke="#F4D4A8",w=0.4),
  R(104,95.6,5.6,1.3,0.4,fill="#3A2412"),
  P("M 106.4,96 L 112.9,66.8 M 107.4,96 L 113.8,67",stroke="#FFFFFFAA",w=0.3),
  P("M 102,91 C 102.6,88.6 104,87.6 105,87.4",stroke="#FFFFFF66",w=0.7),
])
sd("globe","Küre","Globe",[SH(6.6),
  R(103.6,99,8.8,2,1,fill=BRASS(103,99,113,101)), R(107.2,95,1.6,4.4,0.4,fill=BRASS(107,95,109,99)),
  P("M 114.4,80.6 C 118.6,86 117.4,93 111.4,95.6",stroke=BRASS(111,80,118,96),w=1.1),
  ball(108,86.6,7.4,"#A8E0FF","#3E9BFF","#1A4AA8"),
  P("M 103.4,82.6 C 105,81 107.4,81.4 108,83 C 108.6,84.6 107,85.4 106.6,87 C 106.2,88.6 104.4,88.6 103.4,87 C 102.6,85.6 102.4,83.8 103.4,82.6 Z M 109.6,86 C 111.4,85 113.6,85.6 114,87.6 C 114.4,89.6 113,91.6 111,91.6 C 109.6,91.6 109,89.6 109.4,88 Z M 105.4,90.6 C 106.6,90 107.6,91 107.4,92.4 C 106.6,93 105.4,92.4 105.4,90.6 Z M 110,80.6 C 111.4,80.2 112.6,81 112.6,82 C 111.6,82.6 110.2,82 110,80.6 Z",fill=g3(102,80,114,93,"#B8F28A","#4EBE5A","#1E7A3A")),
  P("M 103,84 C 103.6,81.6 105.4,80.2 107.4,79.8",stroke="#FFFFFFAA",w=0.9),
])
sd("minibot","Minik robot","Mini robot",[SH(6.6),
  P("M 108,79.6 L 108,76",stroke="#8C88AA",w=0.8), A(ball(108,75,1.4,"theme-light","theme","theme-dark"),"beat",0.2,1,p=[108,75]),
  *S2([E(101.6,84.6,1.2,1.6,fill="#BDB5D6"), P("M 103.6,91.6 C 101.4,92.6 100.6,94.6 101,96.4",stroke="#BDB5D6",w=1.4), R(104.4,98,3,3,1.2,fill="#8C88AA")]),
  R(102.4,79.6,11.2,10,3.6,fill=g3(0,79,0,90,"#FAF7F2","#EDE8F4","#CFC8E2")),
  R(103.8,81.8,8.4,5.6,2.2,fill="#17142A"),
  A(E(106,84.6,0.9,1.3,fill="theme-light"),"twinkle",1,0.25), A(E(110,84.6,0.9,1.3,fill="theme-light"),"twinkle",1,0.25),
  R(103.6,90.4,8.8,8.4,2.6,fill=g3(0,90,0,99,"#F4F0F8","#DCD6EA","#B8B0D0")),
  A(P(heart(108,94.4,1.5),fill="theme"),"beat",0.18,1,p=[108,94.4]),
])
def _dollar(x,y,s,c,w=0.9):
    return P(f"M {x+1.6*s},{y-1.6*s} C {x+1*s},{y-2.8*s} {x-1.8*s},{y-2.6*s} {x-1.8*s},{y-1.2*s} C {x-1.8*s},{y+0.4*s} {x+1.8*s},{y-0.4*s} {x+1.8*s},{y+1.2*s} C {x+1.8*s},{y+2.6*s} {x-1*s},{y+2.8*s} {x-1.6*s},{y+1.6*s} M {x},{y-3.4*s} L {x},{y+3.4*s}",stroke=c,w=w)
def coin(x,y,r=2): return [E(x,y,r,r*0.5,fill=GOLD(x-r,y-r,x+r,y+r),stroke="#8F641888",w=0.3)]
sd("moneybag","Para kesesi","Money bag",[SH(8),
  *coin(101.6,100,2.2), *coin(115,100.2,2),
  P("M 105,83.6 C 103,81 104,79 105.6,79.6 C 106.4,78 107.6,78 108,79.4 C 108.4,78 109.6,78 110.4,79.6 C 112,79 113,81 111,83.6 Z",fill=g3(104,78,112,84,"#E8D0A0","#C8A468","#8A6A34")),
  P("M 108,83 C 100.4,86.6 99.4,97 103,100.4 C 105,101.2 111,101.2 113,100.4 C 116.6,97 115.6,86.6 108,83 Z",fill=rad(105.6,89,12,(0,"#F4E0B4"),(0.55,"#D0AC70"),(1,"#8A6A34"))),
  R(104.6,83,6.8,1.8,0.9,fill="#7A4A26"),
  _dollar(108,92.6,1.25,"#3E8A4E",1.1),
  P("M 103,90 C 103.4,88 104.6,86.6 106,86",stroke="#FFFFFF77",w=0.8),
  tw(116,84,1.8,"#FFF6C8"),
])
sd("tv","Retro televizyon","Retro TV",[SH(8),
  P("M 108,83 L 104,76 M 108,83 L 113,77",stroke="#8C88AA",w=0.8), E(104,76,0.8,0.8,fill="#C9C6D6"), E(113,77,0.8,0.8,fill="#C9C6D6"),
  P("M 102.6,96.6 L 101.6,100.8 M 113.4,96.6 L 114.4,100.8",stroke="#5A4636",w=1.2),
  R(100.4,83,15.2,13.6,2.6,fill=g3(100,83,116,97,"#F0A46A","#C8683E","#7A3418")),
  R(101.8,84.6,9.8,10.4,2.2,fill="#17142A"),
  A(R(102.6,85.4,8.2,8.8,1.6,fill=lin(0,85,0,94,(0,"theme-light"),(1,"theme-dark"))),"twinkle",1,0.3),
  *smiley(106.7,89.8,2.6,"#FFFFFF","#17142A"),
  P("M 102.8,86.6 C 104,85.6 106,85.4 108,85.6",stroke="#FFFFFF66",w=0.6),
  ball(113.4,86.6,1.1,"#FFF6C8","#E8C25A","#7A5214"), ball(113.4,89.8,1.1,"#FFF6C8","#E8C25A","#7A5214"),
  P("M 112.4,92.6 L 114.4,92.6 M 112.4,93.8 L 114.4,93.8 M 112.4,95 L 114.4,95",stroke="#3A1A0A",w=0.4),
])
sd("piggybank","Kumbara","Piggy bank",[SH(8),
  *[A(s,"bob",1.4,0.7) for s in coin(107,80.6,2.2)],
  E(103.6,99.8,1.6,1.4,fill="#D8607E"), E(111.4,99.8,1.6,1.4,fill="#D8607E"),
  P("M 100,92 C 98,91 98,88.6 99.6,88.4",stroke="#E87A9A",w=0.8),
  P(ell(107.4,93,8,6.6),fill=rad(104.6,90,11,(0,"#FFD8E4"),(0.55,"#FF9AB6"),(1,"#C8507A"))),
  P("M 110.6,86.6 L 112.6,83.6 L 114,87.6 Z",fill="#E87A9A"),
  P(ell(115.4,93,2.4,2.8),fill=g3(113,90,118,96,"#FFC8D8","#FF8AAA","#C8507A")), E(114.8,93,0.5,0.9,fill="#A03858"), E(116.2,93,0.5,0.9,fill="#A03858"),
  E(111.6,90.4,0.8,0.9,fill=INK),
  R(104.6,87.2,5,1,0.5,fill="#8E2E4E"),
  P("M 101.6,90 C 102.4,88 104,87 105.6,86.8",stroke="#FFFFFF88",w=0.8),
])
sd("campfire","Kamp ateşi","Campfire",[SH(8.4),
  A(E(108,92,10,9,fill=rad(108,93,10,(0,"#FF9A1E44"),(1,"#FF9A1E00"))),"twinkle",1,0.6),
  *[A(E(x,y,0.6,0.6,fill="#FFD84A"),"rise",8,0.5,o=o) for x,y,o in [(105,82,0),(111,80,0.4),(108,77,0.7)]],
  *flame(108,98,15,6), *flame(104.4,98.6,8.6,3.2,0.3), *flame(112,98.6,9.4,3.4,0.6),
  P("M 100.6,98 L 115,100.6 M 115.4,98 L 101,100.6",stroke=g3(100,97,116,101,"#A8703A","#6E4420","#3A2010"),w=2.4),
  E(100.6,98,1,1.2,fill="#E8BC8A"), E(115.4,98,1,1.2,fill="#E8BC8A"),
])
sd("xmastree","Yılbaşı ağacı","Christmas tree",[SH(7.4),
  R(106.6,97,2.8,4,0.4,fill=g3(106,0,110,0,"#A8703A","#6E4420","#3A2010")),
  P("M 108,84.6 L 116.4,97.6 L 99.6,97.6 Z",fill=g3(99,84,117,98,"#5CC85A","#2E8A3E","#14562A")),
  P("M 108,78.6 L 114.6,90.6 L 101.4,90.6 Z",fill=g3(101,78,115,91,"#7ADC6A","#3E9A4E","#1E6A32")),
  P("M 108,73 L 112.8,83.6 L 103.2,83.6 Z",fill=g3(103,73,113,84,"#9AEC7A","#4EAE52","#226A32")),
  P("M 103.6,88.6 C 106,90 110,90 112.4,88.4 M 102,95 C 106,96.6 110,96.6 114,94.8 M 105,81.6 C 106.6,82.4 109.4,82.4 111,81.4",stroke="#FFE46B",w=0.5),
  *[A(E(x,y,0.9,0.9,fill=c),"twinkle",1,0.9,o=o) for x,y,c,o in [(105,89.4,"#FF5A6A",0),(110.6,89,"#4AA8FF",0.3),(103.6,95.6,"#FFE46B",0.6),(108.4,96.2,"#FF5A6A",0.15),(112.6,95.2,"#4AE6D6",0.75),(107,82,"#FFFFFF",0.45),(109.6,86,"#FFE46B",0.9)]],
  A(P(star(108,72,2.6),fill=GOLD(105,69,111,75)),"beat",0.14,0.9,p=[108,72]),
])
sd("lavalamp","Lav lambası","Lava lamp",[SH(6),
  A(E(108,88,8,10,fill=rad(108,88,9,(0,"#B06AFF44"),(1,"#B06AFF00"))),"twinkle",1,0.4),
  P("M 104.4,96 L 105.8,78.6 L 110.2,78.6 L 111.6,96 Z",fill=lin(0,78,0,96,(0,"#6A3AC8C8"),(1,"#B06AFFC8")),stroke="#FFFFFF55",w=0.5),
  *[A(E(x,y,rx,ry,fill=g3(x,y-ry,x,y+ry,"#FFD0F0","#FF6AC8","#E0408A")),"bob",a,sp,o=o) for x,y,rx,ry,a,sp,o in [(107.4,92.6,1.9,2.3,1.6,0.3,0),(109,86.6,1.4,1.8,2,0.25,0.4),(107.6,82,1,1.2,1.2,0.35,0.7)]],
  E(108,95.2,2.6,0.9,fill="#FF6AC8"),
  P("M 105.6,78.8 L 106.4,75.6 L 109.6,75.6 L 110.4,78.8 Z",fill=SILVER(105,75,111,79)),
  P("M 104,95.8 L 112,95.8 L 113.2,100.6 C 113,101.2 103,101.2 102.8,100.6 Z",fill=SILVER(103,96,113,101)),
  P("M 106.6,80 L 105.8,93",stroke="#FFFFFF77",w=0.6),
])
sd("ghost","Hayalet","Ghost",[SH(5.4),
  A(P("M 101.4,95 C 101.4,77.6 114.6,77.6 114.6,95 L 114.6,98.6 C 113.4,96.8 112.4,96.8 111.4,98.6 C 110.2,96.8 109.2,96.8 108,98.6 C 106.8,96.8 105.8,96.8 104.6,98.6 C 103.6,96.8 102.6,96.8 101.4,98.6 Z",fill=g3(101,78,115,99,"#FFFFFF","#F4F1FA","#C8C0E0")),"bob",1.6,0.5),
  A(E(105.6,87.6,1.1,1.6,fill=INK),"bob",1.6,0.5), A(E(110.4,87.6,1.1,1.6,fill=INK),"bob",1.6,0.5),
  A(E(108,91.4,1.3,1.6,fill="#3C3954"),"bob",1.6,0.5),
  A(E(103.8,90.4,1.1,0.7,fill="#FF9AB4AA"),"bob",1.6,0.5), A(E(112.2,90.4,1.1,0.7,fill="#FF9AB4AA"),"bob",1.6,0.5),
  A(P("M 103.6,90 C 103.8,86.4 105.2,83.8 107,82.8",stroke="#FFFFFFCC",w=0.8),"bob",1.6,0.5),
])
sd("dinopal","Minik dinozor","Little dino",[SH(8),
  A(P("M 103.6,97.6 C 100,98.4 98,96 98.6,93",stroke=g3(98,93,104,98,"#9AEC7A","#4EBE5A","#1E7A3A"),w=2.6),"sway",8,0.6,p=[103.6,97.6]),
  P("M 104.4,88 L 103,85.6 L 105.6,86.4 L 105.4,83.4 L 107.6,85 Z",fill="#FF9A1E"),
  P(ell(107.4,94.6,6,6),fill=rad(105,92,9,(0,"#B8F28A"),(0.55,"#5CC85A"),(1,"#2A7A36"))),
  E(108.4,96.4,3.2,3.6,fill="#FFF6C8"),
  E(105,100,2,1.1,fill="#3E9A4E"), E(110.4,100,2,1.1,fill="#3E9A4E"),
  P(ell(110.4,85.4,5.6,4.6),fill=rad(108.6,83.4,7.6,(0,"#C8F89A"),(0.55,"#66D060"),(1,"#2E8A3E"))),
  E(109.4,84.4,1.4,1.5,fill="#FFFFFF"), A(E(109.8,84.6,0.7,0.9,fill=INK),"twinkle",1,0.25),
  E(114.6,84.8,0.4,0.4,fill="#1E5A2E"), P("M 111.6,87.6 C 113,88.4 114.6,88 115.4,87",stroke="#1E5A2E",w=0.5),
  E(111.4,86.8,1,0.6,fill="#FF9AB488"),
  P("M 111.6,92.6 L 113.6,93.6 M 111.8,94.4 L 113.4,95",stroke="#2A7A36",w=0.9),
])
sd("server","Sunucu kabini","Server rack",[SH(6.6),
  R(102.2,75.6,11.6,25.4,1.6,fill=g3(102,0,114,0,"#6E6A88","#3C3954","#1A1826")),
  *[s for i in range(5) for s in [R(103.4,77.4+i*4.6,9.2,3.6,0.8,fill="#12101C"),
      A(E(105,79.2+i*4.6,0.6,0.6,fill="#4AFF9A"),"twinkle",1,1.1,o=i*0.23), A(E(106.8,79.2+i*4.6,0.6,0.6,fill="theme-light"),"twinkle",1,0.7,o=i*0.37+0.2),
      P(f"M 108.6,{78.6+i*4.6} L 111.6,{78.6+i*4.6} M 108.6,{79.8+i*4.6} L 111.6,{79.8+i*4.6}",stroke="#5A5674",w=0.4)]],
  P("M 103,76.6 L 103,100",stroke="#FFFFFF33",w=0.5),
])
sd("arcade","Atari makinesi","Arcade cabinet",[SH(7.4),
  P("M 102,101 L 102,76 C 102,74 103.2,73 105,73 L 112.6,73 C 114,73 114.6,74 114.6,75.6 L 114.6,101 Z",fill=g3(102,73,115,101,"#8A6AE0","#4A2EA8","#1E1260")),
  R(103.2,74,10.2,3.4,1,fill=g3(103,74,114,78,"theme-light","theme","theme-dark")), P("M 105,75.7 L 111.6,75.7",stroke="#FFFFFFCC",w=0.7),
  R(103.4,78.6,9.8,8,1.2,fill="#0A0A12"),
  A(P(" ".join(f"M {106+i*0.9:.1f},{80.4+j*0.9:.1f} L {106.9+i*0.9:.1f},{80.4+j*0.9:.1f} L {106.9+i*0.9:.1f},{81.3+j*0.9:.1f} L {106+i*0.9:.1f},{81.3+j*0.9:.1f} Z" for j,row in enumerate(["01010","11111","10101","11111","01010"]) for i,v in enumerate(row) if v=="1"),fill="#4AFF9A"),"bob",0.7,0.8),
  A(E(111.6,85.4,0.5,0.5,fill="#FFE46B"),"twinkle",1,1.2), E(104.6,85.6,0.4,0.4,fill="#FF5A6A"),
  P("M 102.4,88 L 114.4,88 L 115.6,91.6 L 101.4,91.6 Z",fill=g3(101,88,116,92,"#C9C6D6","#8C88AA","#4A4764")),
  P("M 105.2,89.8 L 105.2,87.4",stroke="#C9C6D6",w=0.6), ball(105.2,87,0.9,"#FF9AA0","#E0303A","#8E1018"),
  E(109.6,89.6,0.8,0.5,fill="#FFE46B"), E(112,89.6,0.8,0.5,fill="#4AA8FF"),
  R(106.6,94.4,3,4,0.5,fill="#12101C"), R(107.6,95.4,1,2,0.3,fill="#FFE46B"),
  P("M 103,77 L 103,100",stroke="#FFFFFF33",w=0.5),
])
sd("crystalball","Kristal küre","Crystal ball",[SH(7),
  A(E(108,87,10,10,fill=rad(108,87,10,(0,"#B06AFF55"),(1,"#B06AFF00"))),"twinkle",1,0.5),
  P("M 102.6,100.6 C 103,97 105,95 108,95 C 111,95 113,97 113.4,100.6 Z",fill=g3(102,95,114,101,"#F0D07A","#B8782A","#6E4414")),
  ball(108,87,7.6,"#F0E0FF","#9A6AF0","#3A1A88"),
  A(P("M 104,88.6 C 105.6,85 108.6,85.6 109,87.6 C 109.4,89.6 107,90.4 106.6,89 M 109.6,91 C 111.6,90.6 112.6,88.6 112,86.6",stroke="#FFFFFF99",w=0.8),"sway",20,0.3,p=[108,87]),
  tw(105.4,84,1.6,"#FFFFFF"), tw(111,90.4,1.2,"#FFF6C8",0.5), tw(110.6,83,1,"#FFFFFF",0.25),
  P("M 103.2,84.6 C 103.8,82 105.6,80.6 107.6,80.2",stroke="#FFFFFFCC",w=0.9),
])
sd("chest","Hazine sandığı","Treasure chest",[SH(8.4),
  A(E(108,88,9,6,fill=rad(108,89,9,(0,"#FFE46B66"),(1,"#FFE46B00"))),"twinkle",1,0.6),
  P("M 100.6,91 C 100.6,81 115.4,81 115.4,91 Z",fill=g3(100,82,116,91,"#8A5A32","#5E3818","#2E1A0A")), P("M 104,83.6 L 104,91 M 112,83.6 L 112,91",stroke=GOLD(104,83,112,91),w=1),
  P("M 101.6,91.6 C 103,88.6 105,88 106.6,88.6 C 108,87 110.4,87.4 111,89 C 113,88.2 114.6,89.6 114.6,91.6 Z",fill=GOLD(101,87,115,92)),
  *coin(105,89.6,1.4), *coin(110.6,89.2,1.4), gem(108,88.4,1.2,*RUBY), gem(112.6,90.4,1,*EMER), gem(103.4,90.6,0.9,*SAPPH),
  R(100.6,91,14.8,10,1.2,fill=g3(100,91,116,101,"#B07A44","#7A4A26","#3A2010")),
  P("M 104,91 L 104,101 M 112,91 L 112,101",stroke=GOLD(104,91,112,101),w=1), R(100.6,91,14.8,1.6,0.6,fill=GOLD(100,91,116,93)),
  R(106.6,92.4,2.8,3.2,0.6,fill=GOLD(106,92,110,96)), E(108,93.8,0.5,0.7,fill="#3A2010"),
  tw(115,84,2,"#FFFFFF"), tw(101.6,86,1.4,"#FFF6C8",0.5),
])
sd("dragon","Yavru ejderha","Baby dragon",[SH(8),
  *S2([P("M 104,91 C 100,88 98.4,83.6 99.4,80 C 101,82.6 102.6,82.6 103.4,81.4 C 104,84 105.4,87 106.4,90 Z",fill=g3(99,80,107,91,"theme","theme-dark","theme-dark"))]),
  A(P("M 103.4,98 C 100,99 98,96.6 98.6,93.6",stroke=g3(98,93,104,98,"theme-light","theme","theme-dark"),w=2.4),"sway",8,0.6,p=[103.4,98]),
  P(ell(108,94.6,6,6),fill=rad(105.6,92,9,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark"))),
  P(ell(108,96.4,3.4,3.8),fill="#FFF1C8"), P("M 105.6,95 L 110.4,95 M 105.2,97 L 110.8,97 M 105.8,99 L 110.2,99",stroke="#E0B86A",w=0.4),
  E(105,100,2,1.1,fill="theme-dark"), E(111,100,2,1.1,fill="theme-dark"),
  *S2([P("M 104.6,81.6 L 103,77.4 L 106.6,80.2 Z",fill=g3(103,77,107,82,"#FFFBEA","#E8DCB8","#A89468"))]),
  P(ell(108,85,5.8,4.8),fill=rad(106.2,83,7.8,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark"))),
  E(105.6,84.2,1.5,1.6,fill="#FFFFFF"), E(110.4,84.2,1.5,1.6,fill="#FFFFFF"), A(E(105.8,84.4,0.7,1,fill=INK),"twinkle",1,0.25), A(E(110.2,84.4,0.7,1,fill=INK),"twinkle",1,0.25),
  E(108,87.6,2.8,1.8,fill="#FFFFFF33"), E(107,87.4,0.4,0.5,fill=INK), E(109,87.4,0.4,0.5,fill=INK),
  *[s for f in flame(114.6,86.4,4.6,1.7,0,0.3) for s in [rotshape(f,70,114.6,86.4)]],
])

# =================================== KAYIT ===================================
_FACE_ORDER=['smile', 'pencilstache', 'tongue', 'catmouth', 'grin', 'chickbeak', 'lips', 'pixelsmile', 'chevron', 'bunnyteeth', 'goatee', 'pignose', 'handlebar', 'beak', 'braces', 'english', 'dogsnout', 'medmask', 'bearsnout', 'horseshoe', 'zipper', 'koalanose', 'walrus', 'parrotbeak', 'facebandana', 'foxsnout', 'dali', 'grill', 'bullnose', 'imperial', 'eaglebeak', 'fangs', 'tigermuzzle', 'santastache', 'toucan', 'equalizer', 'colorstache', 'sharkteeth', 'grillz', 'firebreath']
def _flush():
    assert sorted(t[0] for t in MORE["face"])==sorted(_FACE_ORDER), set(t[0] for t in MORE["face"])^set(_FACE_ORDER)
    MORE["face"].sort(key=lambda t:_FACE_ORDER.index(t[0]))
    seen={d["id"] for d in items}
    for slot,lst in MORE.items():
        n=len(lst)
        for i,(id,tr,en,shapes) in enumerate(lst):
            assert id not in seen, "aynı kimlik: "+id
            seen.add(id); ex(id,slot,tr,en,shapes,2+round(i*28/max(1,n-1)))
_flush()
