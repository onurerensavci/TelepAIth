#!/usr/bin/env python3
# Gardırobun kaynağı: python3 scripts/outfits-design.py → assets/outfits.json, sonra python3 scripts/gen-outfits.py
# 3B görünümlü gardırop: gradyanlar, parlamalar ve temas gölgeleri (100x100 kafa alanı; ışık sol üstten)
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
def lin(x1,y1,x2,y2,*stops): return {"lin":[x1,y1,x2,y2],"stops":[[o,c] for o,c in stops]}
def rad(cx,cy,r,*stops): return {"rad":[cx,cy,r],"stops":[[o,c] for o,c in stops]}
def P(d,fill=None,stroke=None,w=1):
    s={"d":d}
    if fill: s["fill"]=fill
    if stroke: s["stroke"]=stroke; s["w"]=w
    return s
def E(cx,cy,rx,ry,fill=None,stroke=None,w=1):
    s={"ellipse":[cx,cy,rx,ry]}
    if fill: s["fill"]=fill
    if stroke: s["stroke"]=stroke; s["w"]=w
    return s
def R(x,y,w,h,r,fill=None,stroke=None,sw=1):
    s={"rect":[x,y,w,h,r]}
    if fill: s["fill"]=fill
    if stroke: s["stroke"]=stroke; s["w"]=sw
    return s
def A(shape,k,a,s,p=None,o=0):
    # Hareket: sway (p etrafında ±a derece), bob (±a nokta yukarı-aşağı), beat (1±a ölçek), rise (a nokta yükselip söner),
    # twinkle (arada bir parlayıp söner), slide (±a nokta kayan parlama); s: saniyedeki tur, o: faz
    shape["anim"]={"k":k,"a":a,"s":s,"o":o}
    if p: shape["anim"]["p"]=p
    return shape
THEME=lambda cx,cy,r: rad(cx,cy,r,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark"))
GOLD=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#FFF1A8"),(0.35,"#F7CC4A"),(0.75,"#E0A526"),(1,"#A8701A"))
CREAM=lin(0,14,0,28,(0,"#FFFFFF"),(1,"#DCD5E6"))
SHADOW="#2A1F4A33"
items=[]
def item(id,slot,tr,en,shapes,level=None,ach=None,type=None,legendary=False):
    # type: hangi tipin parçası (polis, hipster…); legendary: tipin gizli ödülü (parıltılı, seviyeyle açılır)
    d={"id":id,"slot":slot,"tr":tr,"en":en,"type":type}
    if legendary: d["legendary"]=True
    if level is not None: d["level"]=level
    if ach: d["achievement"]=ach
    d["shapes"]=shapes; items.append(d)

# --- BAŞ: kafanın şekline oturan parçalar; ışık için küçük delik (r 3.4) ve ince halka ---
import math, re
def circ(cx,cy,r):
    k=0.5523*r
    return (f" M {cx+r},{cy} C {cx+r},{cy+k} {cx+k},{cy+r} {cx},{cy+r} C {cx-k},{cy+r} {cx-r},{cy+k} {cx-r},{cy}"
            f" C {cx-r},{cy-k} {cx-k},{cy-r} {cx},{cy-r} C {cx+k},{cy-r} {cx+r},{cy-k} {cx+r},{cy} Z")
# Alındaki ışık (50, 22.5) halkasıyla r 5.5: baş parçalarını uygulama bu dairede keser (Outfits.ledHole), delik ışığa birebir oturur.
# Işığı örten şapkalarda deliğin hemen dışında ince metal halka (iç kenarı tam 5.5)
LED_R=5.5
def grommet(): return [E(50,22.5,LED_R+0.55,LED_R+0.55,stroke=lin(43,16,57,29,(0,"#FFFFFF"),(0.5,"#C9C4D8"),(1,"#7E7896")),w=1.1)]
def _rp(x,y,a,cx,cy):
    r=math.radians(a); dx,dy=x-cx,y-cy
    return round(cx+dx*math.cos(r)-dy*math.sin(r),2), round(cy+dx*math.sin(r)+dy*math.cos(r),2)
def rotd(d,a,cx,cy):
    out=[];nums=[]
    for tok in re.findall(r"[MLCQZ]|-?\d+(?:\.\d+)?",d):
        if tok.isalpha():
            out.append(tok)
        else:
            nums.append(float(tok))
            if len(nums)==2:
                x,y=_rp(nums[0],nums[1],a,cx,cy); out.append(f"{x},{y}"); nums=[]
    return " ".join(out)
def rotshape(s,a,cx,cy):
    s=dict(s)
    if "d" in s: s["d"]=rotd(s["d"],a,cx,cy)
    if "ellipse" in s:
        e=s["ellipse"]; x,y=_rp(e[0],e[1],a,cx,cy); s["ellipse"]=[x,y,e[2],e[3]]
    for key in ("fill","stroke"):
        v=s.get(key)
        if isinstance(v,dict):
            v=dict(v)
            if "lin" in v:
                x1,y1=_rp(v["lin"][0],v["lin"][1],a,cx,cy); x2,y2=_rp(v["lin"][2],v["lin"][3],a,cx,cy); v["lin"]=[x1,y1,x2,y2]
            if "rad" in v:
                x,y=_rp(v["rad"][0],v["rad"][1],a,cx,cy); v["rad"]=[x,y,v["rad"][2]]
            s[key]=v
    if "anim" in s and "p" in s["anim"]:
        an=dict(s["anim"]); x,y=_rp(an["p"][0],an["p"][1],a,cx,cy); an["p"]=[x,y]; s["anim"]=an
    return s
DARK_A="#00000026"

# ---------- yardımcılar: kaydır, aynala, leke ----------
def _map_d(d,f):
    out=[];nums=[]
    for tok in re.findall(r"[MLCQZ]|-?\d+(?:\.\d+)?",d):
        if tok.isalpha(): out.append(tok)
        else:
            nums.append(float(tok))
            if len(nums)==2:
                x,y=f(nums[0],nums[1]); out.append(f"{round(x,2)},{round(y,2)}"); nums=[]
    return " ".join(out)
def _map_shape(s,f,flip=False):
    s=dict(s)
    if "d" in s: s["d"]=_map_d(s["d"],f)
    if "ellipse" in s:
        e=s["ellipse"]; x,y=f(e[0],e[1]); s["ellipse"]=[round(x,2),round(y,2),e[2],e[3]]
    if "rect" in s:
        r=s["rect"]; x,y=f(r[0],r[1])
        if flip: x-=r[2]
        s["rect"]=[round(x,2),round(y,2),r[2],r[3],r[4]]
    for key in ("fill","stroke"):
        v=s.get(key)
        if isinstance(v,dict):
            v=dict(v)
            if "lin" in v:
                x1,y1=f(v["lin"][0],v["lin"][1]); x2,y2=f(v["lin"][2],v["lin"][3]); v["lin"]=[round(x1,2),round(y1,2),round(x2,2),round(y2,2)]
            if "rad" in v:
                x,y=f(v["rad"][0],v["rad"][1]); v["rad"]=[round(x,2),round(y,2),v["rad"][2]]
            s[key]=v
    if "anim" in s and "p" in s["anim"]:
        an=dict(s["anim"]); x,y=f(an["p"][0],an["p"][1]); an["p"]=[round(x,2),round(y,2)]; s["anim"]=an
    return s
def shift(shapes,dx,dy): return [_map_shape(s,lambda x,y:(x+dx,y+dy)) for s in shapes]
def mirror(shapes): return [_map_shape(s,lambda x,y:(100-x,y),flip=True) for s in shapes]
def blob(cx,cy,r,seed,n=8,j=0.28):
    import random
    rnd=random.Random(seed); pts=[]
    for i in range(n):
        a=2*math.pi*i/n+rnd.uniform(-0.2,0.2); rr=r*(1+rnd.uniform(-j,j))
        pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)*0.85))
    mids=[((pts[i][0]+pts[(i+1)%n][0])/2,(pts[i][1]+pts[(i+1)%n][1])/2) for i in range(n)]
    d=f"M {mids[-1][0]:.2f},{mids[-1][1]:.2f}"
    for i in range(n): d+=f" Q {pts[i][0]:.2f},{pts[i][1]:.2f} {mids[i][0]:.2f},{mids[i][1]:.2f}"
    return d+" Z"
def star(x,y,r,k=0.32):
    pts=[]
    for i in range(10):
        a=math.radians(-90+36*i); rr=r if i%2==0 else r*k*1.4
        pts.append(f"{x+rr*math.cos(a):.2f},{y+rr*math.sin(a):.2f}")
    return "M "+" L ".join(pts)+" Z"
def sparkle(x,y,r): return f"M {x},{y-r} L {x+r*0.25},{y-r*0.25} L {x+r},{y} L {x+r*0.25},{y+r*0.25} L {x},{y+r} L {x-r*0.25},{y+r*0.25} L {x-r},{y} L {x-r*0.25},{y-r*0.25} Z"
SILVER=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#FFFFFF"),(0.45,"#C9C6D6"),(1,"#6E6A88"))
NAVY=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#4A6BC0"),(0.55,"#22377A"),(1,"#101A40"))
GOLDR=lin(22,40,50,64,(0,"#FFF1A8"),(0.5,"#D9A93A"),(1,"#8F6418"))
def gem(x,y,r,c1,c2,c3): return E(x,y,r,r,fill=rad(x-r*0.35,y-r*0.4,r*1.3,(0,c1),(0.5,c2),(1,c3)))
RUBY=("#FFA0A8","#E5484D","#8E1424"); SAPPH=("#A8D4FF","#3E9BFF","#1A55A8"); EMER=("#B8FFD8","#2FBF71","#14713E")

# =====================================================================
# KODCU 💻 — kulaklık, mikrofon, kapüşonlu (kıyafetlerde), lastik ördek; gizli ödül: hacker vizörü
# =====================================================================
def cup(x,flip):
    return [
      R(x,31,18,38,9,fill=lin(x,31,x+18,69,(0,"#8C88AA"),(1,"#3C3954"))),
      R(x+2.5,35,13,30,6.5,fill=rad(x+6,40,18,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark"))),
      E(x+9,50,3.4,6.5,fill="#FFFFFF1F"),
      R(x+(15 if not flip else -2),36,5,28,2.5,fill="#2A283A"),
    ]
item("headphones","head","Kulaklık","Headphones",[
  P("M 3,40 C 3,-6 97,-6 97,40",stroke=lin(0,-2,0,40,(0,"#4A475E"),(1,"#2A283C")),w=8),
  P("M 3,40 C 3,-6 97,-6 97,40",stroke=lin(0,0,100,0,(0,"#6E6A88"),(0.5,"#B4B0CE"),(1,"#5A5674")),w=3.4),
  P("M 14,14 C 26,1 74,1 86,14",stroke="#FFFFFF40",w=1.1),
  R(-1,24,8,10,2.5,fill=lin(-1,24,7,34,(0,"#C9C4DA"),(1,"#6E6A88"))),
  R(93,24,8,10,2.5,fill=lin(93,24,101,34,(0,"#C9C4DA"),(1,"#6E6A88"))),
  *cup(-9,False),
  *cup(91,True),
],level=1,type="coder")

# Mikrofon: sol kulaktan ağza uzanan ince kol, süngerli mikrofon başı, AI renginde halka
item("mic","face","Yayın mikrofonu","Headset mic",[
  P("M 7,58 C 8,70 15,77.5 28,77.5",stroke=lin(6,58,28,78,(0,"#5A5674"),(1,"#2A283C")),w=2.4),
  P("M 8.2,59 C 9.4,69.5 15.8,76 27,76.4",stroke="#FFFFFF3A",w=0.8),
  E(28.6,77.5,1.3,2.4,fill="theme"),
  E(33.4,77.5,4.6,3.8,fill=rad(31.8,75.8,5.6,(0,"#6E6A88"),(0.55,"#2E2C3E"),(1,"#121119"))),
  P("M 30.6,76 L 31,79 M 33.2,74.6 L 33.4,80.4 M 35.8,75.2 L 35.6,79.8",stroke="#FFFFFF1C",w=0.7),
  E(31.8,75.7,1.5,0.9,fill="#FFFFFF55"),
  A(E(38.6,74.4,0.8,0.8,fill="#FF5A5F"),"twinkle",1,0.5),
],level=2,type="coder")


# Lastik ördek: hata ayıklamanın sırdaşı; hafifçe sallanır
DUCK=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#FFF3A0"),(0.5,"#FFD234"),(1,"#E09A12"))
item("duck","side","Lastik ördek","Rubber duck",[
  E(108,101,8.5,1.5,fill="#00000026"),
  *[A(sh,"sway",4,0.6,p=[108,100]) for sh in [
    P("M 113.5,92.5 L 117.5,88.5 L 116,95 Z",fill=DUCK(113,88,118,95)),
    E(108,95.6,8,5,fill=rad(105,92.5,10,(0,"#FFF6B8"),(0.55,"#FFD234"),(1,"#D98E10"))),
    P("M 105.5,95 C 107.5,92.6 111.6,92.8 113,95.6 C 111,97.6 107.5,97.6 105.5,95 Z",fill="#F2B4206E"),
    E(103.4,87.6,4.8,4.6,fill=rad(101.8,85.8,6,(0,"#FFF6B8"),(0.55,"#FFD234"),(1,"#D98E10"))),
    P("M 99.2,87.6 C 97,87.4 95.6,88.4 96,89.4 C 96.9,90.5 98.8,90.1 100,89.4 Z",fill=lin(96,87,100,90,(0,"#FFB070"),(1,"#E0641A"))),
    E(102.4,86.6,0.95,0.95,fill="#1A1826"),
    E(102.1,86.3,0.35,0.35,fill="#FFFFFF"),
    E(101.6,84.5,1.6,1,fill="#FFFFFF88"),
    P("M 103,93 C 105,91.6 109,91.4 112,92.2",stroke="#FFFFFF77",w=0.9),
  ]],
],ach="green",type="coder")

# Gizli ödül — Hacker vizörü: yeşil camda akan kod, tarama çizgisi, kayan parlama
code=[]
for k,(x,o,sp) in enumerate([(22,0,0.55),(27,0.4,0.7),(32,0.15,0.5),(38,0.65,0.62),(44,0.3,0.75),(56,0.8,0.58),(62,0.05,0.68),(68,0.5,0.52),(73,0.25,0.72),(78,0.7,0.6)]):
    y=44+(k*3)%8
    code.append(A(P(f"M {x},{y} L {x},{y+1.6} M {x},{y+3.4} L {x},{y+4.6} M {x},{y+6.6} L {x},{y+8.4}",stroke="#3DFF8F",w=1.2),"rise",-6,sp,o=o))
item("visor","eyes","Hacker vizörü","Hacker visor",[
  P("M 15,48 L 5,47 M 85,48 L 95,47",stroke="#26262F",w=2.6),
  E(50,51,40,16,fill=rad(50,51,40,(0,"#3DFF8F22"),(1,"#3DFF8F00"))),
  P("M 16,43 C 16,40.5 18,39.5 21,39.5 L 79,39.5 C 82,39.5 84,40.5 84,43 L 84,57 C 84,61 81,63 77,63 L 59,63 C 55,63 53,60 50,60 C 47,60 45,63 41,63 L 23,63 C 19,63 16,61 16,57 Z",
    fill=lin(0,39.5,0,63,(0,"#0E4A2EEE"),(1,"#02140AF5")),stroke=lin(16,39,84,63,(0,"#D8FFE8"),(0.5,"#5FB98A"),(1,"#1E5A3A")),w=1.6),
  *code,
  A(P("M 18,50 L 82,50",stroke="#9DFFC8AA",w=0.8),"bob",8,0.35),
  P("M 20,41.6 L 80,41.6",stroke="#FFFFFF40",w=0.8),
  A(P("M 40,40 L 46,40 L 38,62.5 L 32,62.5 Z",fill="#FFFFFF22"),"slide",24,0.22),
  A(E(80.5,43,1.1,1.1,fill="#3DFF8F"),"twinkle",1,0.6),
  A(P(sparkle(86,36,3),fill="#D8FFE8"),"twinkle",1,0.3,p=[86,36]),
],level=12,type="coder",legendary=True)

# =====================================================================
# HİPSTER ☕ — bere, yuvarlak gözlük, bıyık, oduncu gömleği (kıyafetlerde); gizli ödül: gramofon
# =====================================================================
cuff="M 12,16 L 88,16 C 92.5,16 95.5,19.5 95.5,23 C 95.5,27 92.5,30 88,30 C 70,31.6 30,31.6 12,30 C 7.5,30 4.5,27 4.5,23 C 4.5,19.5 7.5,16 12,16 Z"
ribs=" ".join(f"M {x},18.6 L {x},28.4" for x in [9,13.5,18,22.5,27,31.5,36,40.5,59.5,64,68.5,73,77.5,82,86.5,91])
dome=shift([
  P("M 8,22 C 8,3 27,-8 50,-8 C 73,-8 92,3 92,22 Z",fill=rad(34,-4,64,(0,"theme-light"),(0.5,"theme"),(1,"theme-dark"))),
  P("M 50,-6 L 50,17 M 39,-5 C 37,3 36.5,10 36.5,17 M 28.5,-2 C 25.5,5 24.5,11 24.5,17 M 19.5,4 C 16.5,9 15.5,13 15.5,17 M 61,-5 C 63,3 63.5,10 63.5,17 M 71.5,-2 C 74.5,5 75.5,11 75.5,17 M 80.5,4 C 83.5,9 84.5,13 84.5,17",stroke=DARK_A,w=2.6),
  P("M 51.3,-5 L 51.3,16 M 40.3,-4 C 38.4,3 37.9,10 37.9,16 M 29.8,-1 C 26.9,5 25.9,11 25.9,16 M 62.3,-4 C 64.3,3 64.8,10 64.8,16 M 72.8,-1 C 75.8,5 76.8,11 76.8,16",stroke="#FFFFFF24",w=0.9),
  P("M 18,6 C 25,-2 36,-6 46,-6.5",stroke="#FFFFFF66",w=2.6),
],0,5)
pomp=shift([
  A(E(50,-10,8.5,8.5,fill=rad(47,-13.4,10.6,(0,"#FFFFFF"),(0.6,"#F3EEF8"),(1,"#CFC6E0"))),"sway",7,0.9,p=[50,0]),
  A(E(50,-10,8.5,8.5,stroke="#FFFFFF66",w=1.4),"sway",7,0.9,p=[50,0]),
  A(P("M 45,-6 L 46,-7 M 53,-5.5 L 54.2,-6.4 M 49.5,-15 L 50.6,-15.8 M 55,-11 L 56.2,-11.6 M 44.5,-11.5 L 45.5,-12.5",stroke="#B9AFCF",w=1),"sway",7,0.9,p=[50,0]),
  A(E(46.6,-13.6,2.4,1.7,fill="#FFFFFFEE"),"sway",7,0.9,p=[50,0]),
],0,5)
band=shift([
  P(cuff,fill=lin(0,16,0,30,(0,"theme-light"),(0.5,"theme"),(1,"theme-dark"))),
  P(ribs,stroke="#00000024",w=1.7),
  P("M 11,17.4 L 89,17.4",stroke="#FFFFFF66",w=1.1),
  P("M 9,16.8 C 30,14.6 70,14.6 91,16.8",stroke="#00000026",w=1.2),
],0,2)
item("beanie","head","Örgü bere","Beanie",[E(50,32.5,41,3,fill=SHADOW),*dome,*band,*grommet(),*pomp],level=3,type="hipster")

item("round","eyes","Yuvarlak gözlük","Round glasses",[
  P("M 23.5,50 L 7,47 M 76.5,50 L 93,47",stroke="#B88A2E",w=2),
  E(36,52,12.5,12.5,fill=rad(32,47,15,(0,"#FFFFFF2A"),(1,"#FFFFFF08")),stroke=GOLDR,w=2.6),
  E(64,52,12.5,12.5,fill=rad(60,47,15,(0,"#FFFFFF2A"),(1,"#FFFFFF08")),stroke=GOLDR,w=2.6),
  P("M 28,46 C 30,43 33,42 36,42 M 56,46 C 58,43 61,42 64,42",stroke="#FFFFFF66",w=1.4),
  P("M 48.5,50 C 50,47 50,47 51.5,50",stroke="#B88A2E",w=2.2),
],level=5,type="hipster")

item("mustache","face","Gür bıyık","Bushy mustache",[
  P("M 50,66 C 46,62.5 40,62.5 37,65.5 C 34,68.5 30,68.5 27.5,65.5 C 29.5,72.5 38,74 44,70.5 C 47,69 49,68 50,68 C 51,68 53,69 56,70.5 C 62,74 70.5,72.5 72.5,65.5 C 70,68.5 66,68.5 63,65.5 C 60,62.5 54,62.5 50,66 Z",
    fill=lin(0,62,0,74,(0,"#9A6A42"),(0.5,"#6B4428"),(1,"#3E2414"))),
  P("M 40,65.5 C 43,64.5 46,65 48.5,66.5 M 60,65.5 C 57,64.5 54,65 51.5,66.5",stroke="#FFFFFF33",w=1),
  P("M 34,69 C 36,70.4 39,70.8 41.5,70 M 66,69 C 64,70.4 61,70.8 58.5,70",stroke="#00000033",w=0.8),
],level=7,type="hipster")

# Gizli ödül — Gramofon: ahşap kutu, pirinç boru, borudan yükselen notalar
BRASS=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#FFF1B0"),(0.35,"#E8C25A"),(0.75,"#C08A2A"),(1,"#7A5214"))
note=lambda x,y: [E(x,y,1.6,1.15,fill="theme-light"),P(f"M {x+1.4},{y} L {x+1.4},{y-5.2} L {x+3.6},{y-6.2}",stroke="theme-light",w=0.9)]
item("gramophone","side","Gramofon","Gramophone",[
  E(107,101,9.5,1.6,fill="#00000026"),
  R(98.5,92.5,17,8,1.6,fill=lin(98.5,92.5,115.5,100.5,(0,"#C89060"),(0.5,"#9A6438"),(1,"#5E3A1C"))),
  P("M 99.5,94.6 L 114.5,94.6",stroke="#FFFFFF33",w=0.7),
  R(103,96,8,2.6,1,fill="#00000033"),
  E(107,92.4,7.2,1.6,fill=rad(105,92,7.5,(0,"#4A4760"),(1,"#121119"))),
  E(107,92.3,2,0.6,fill="theme"),
  P("M 111,92 C 112,88 110.5,85.6 108,84",stroke=BRASS(108,84,112,92),w=1.8),
  P("M 107.4,84.6 L 99.4,74.6 C 101.5,70 112,69 114.8,72.6 L 109.2,84.6 Z",fill=BRASS(99,70,115,85)),
  E(107.1,73.4,7.4,2.9,fill=rad(107,73.4,7.6,(0,"#3A2408"),(0.7,"#6A4612"),(1,"#C08A2A"))),
  E(107.1,73.4,7.4,2.9,stroke="#FFF1B0AA",w=0.7),
  P("M 101,75.8 L 107.6,83.6",stroke="#FFFFFF55",w=0.8),
  *[A(sh,"rise",9,0.45) for sh in note(103,69)],
  *[A(sh,"rise",9,0.45,o=0.5) for sh in note(109.5,67)],
  A(P(sparkle(116,79,2.4),fill="#FFF1B0"),"twinkle",1,0.35,p=[116,79]),
],level=15,type="hipster",legendary=True)

# =====================================================================
# POLİS 🚓 — pilot gözlüğü, düdük, polis üniforması (kıyafetlerde), telsiz; gizli ödül: sirenli polis şapkası
# =====================================================================
AVI=lin(0,40,0,63,(0,"#5C8FD0F2"),(0.45,"#1E3550F5"),(1,"#B07A44F0"))
lens_l="M 19,44 C 19,41.5 21,40.5 24,40.5 L 41,40.5 C 44.5,40.5 46.5,42.5 46.5,46 C 46.5,54 43,62.5 34,62.5 C 25,62.5 19,56 19,48 Z"
avl=[P(lens_l,fill=AVI,stroke=GOLD(19,40,46,63),w=1.5), P("M 23,44 L 31,43.5 L 25,55 Z",fill="#FFFFFF2E")]
item("sunglasses","eyes","Pilot gözlüğü","Aviators",[
  P("M 19,45 L 6,46 M 81,45 L 94,46",stroke=GOLD(0,44,100,47),w=1.6),
  *avl, *mirror(avl),
  P("M 44,43.4 C 47,41.8 53,41.8 56,43.4",stroke=GOLD(44,42,56,44),w=1.5),
  P("M 46.6,47.6 C 48.5,46.7 51.5,46.7 53.4,47.6",stroke=GOLD(46,46,54,48),w=1.1),
  A(P("M 46,41 L 52,41 L 44,61 L 38,61 Z",fill="#FFFFFF2A"),"slide",22,0.25),
],level=4,type="police")

# Düdük: ağızda gümüş düdük, mavi kordon, ara sıra öten çizgiler
item("whistle","face","Düdük","Whistle",[
  P("M 72,73 C 80,71 86,75 89,82",stroke="#2E5CB8",w=1.3),
  P("M 52,70.4 L 64.5,70.4 C 65.8,69.4 67.4,68.8 69,68.8 C 72.8,68.8 75.6,71.6 75.6,75.4 C 75.6,79.2 72.8,82 69,82 C 66,82 63.4,80 62.6,77.4 L 52,75.6 Z",
    fill=SILVER(52,68,76,82),stroke="#6E6A88",w=0.6),
  R(60.4,69,3.6,1.8,0.8,fill="#2A283A"),
  E(69,75.4,3,3,fill=rad(68,74.4,3.6,(0,"#FFFFFF"),(1,"#9C98AE"))),
  P("M 53.5,71.6 L 62,71.6",stroke="#FFFFFFAA",w=0.8),
  E(72.6,72.4,1,1,fill="#6E6A88"),
  A(P("M 61.2,66.6 L 60.4,63.8 M 63.6,66.4 L 64.6,63.6 M 58.8,67.4 L 56.8,65.6",stroke="#FFFFFFCC",w=0.9),"twinkle",1,0.7),
],ach="chatty",type="police")

# Telsiz: siyah gövde, anten, yeşil ekran, yanıp sönen mavi ışık
item("radio","side","Telsiz","Walkie-talkie",[
  E(107.5,101,7.5,1.5,fill="#00000026"),
  R(110,69,2.4,12,1.2,fill=lin(110,69,112.4,81,(0,"#5A5674"),(1,"#1A1826"))),
  R(101.5,79.5,12,21,2.8,fill=lin(101.5,79.5,113.5,100.5,(0,"#4A4760"),(0.5,"#2A2838"),(1,"#121119"))),
  R(103.5,82,8,4.6,1,fill=lin(0,82,0,86.6,(0,"#B8FFD8"),(1,"#4FBF84"))),
  P("M 104.6,83.6 L 108.6,83.6 M 104.6,85 L 107,85",stroke="#14503088",w=0.7),
  P("M 104,90 L 111,90 M 104,92.2 L 111,92.2 M 104,94.4 L 111,94.4 M 104,96.6 L 111,96.6",stroke="#00000066",w=1),
  P("M 102.8,81 L 102.8,98",stroke="#FFFFFF2E",w=0.8),
  R(113.2,86,1.6,5,0.7,fill="#5A5674"),
  A(E(104.4,79.8,1.6,1.6,fill="#3E9BFF66"),"twinkle",1,0.8),
  A(E(104.4,79.8,0.8,0.8,fill="#BFE0FF"),"twinkle",1,0.8),
],ach="team",type="police")

# Gizli ödül — Sirenli polis şapkası: lacivert tepe, siyah bant (ışık bantta), parlak siper, altın rozet, kırmızı-mavi siren
siren_glow=lambda x,c,o: A(E(x,-11,9,7,fill=rad(x,-11,9,(0,c+"AA"),(1,c+"00"))),"twinkle",1,1.6,o=o)
item("sirencap","head","Sirenli polis şapkası","Siren police cap",[
  E(50,33,40,2.8,fill=SHADOW),
  P("M 13,12 C 30,17 70,17 87,12 L 85,20 C 70,23 30,23 15,20 Z",fill=NAVY(15,12,85,22)),
  P("M 9,11 C 5,3 22,-4 50,-4 C 78,-4 95,3 91,11 C 85,16.5 15,16.5 9,11 Z",fill=rad(40,0,52,(0,"#5A7CD0"),(0.55,"#22377A"),(1,"#101A40"))),
  P("M 14,6 C 24,0 38,-2 50,-2.4",stroke="#FFFFFF44",w=1.8),
  P("M 15,19 C 30,21.8 70,21.8 85,19 L 85,26 C 70,28.8 30,28.8 15,26 Z",fill=lin(0,19,0,28,(0,"#3A3A48"),(1,"#0E0E14"))),
  P("M 15.6,20.4 C 30,23.2 70,23.2 84.4,20.4",stroke=GOLD(15,20,85,23),w=1),
  P("M 15,26 C 30,28.8 70,28.8 85,26 C 88,28.6 86,31.6 80,33 C 65,35.4 35,35.4 20,33 C 14,31.6 12,28.6 15,26 Z",fill=lin(0,26,0,35,(0,"#4A4A5A"),(1,"#050508"))),
  P("M 24,30.4 C 38,32.4 62,32.4 76,30.4",stroke="#FFFFFF55",w=1),
  P("M 45.8,5.4 L 54.2,5.4 L 54.2,10 C 54.2,13.4 51.8,15 50,15.8 C 48.2,15 45.8,13.4 45.8,10 Z",fill=GOLD(45,5,55,16),stroke="#9A6516",w=0.6),
  P(star(50,10,2.6),fill="#FFF6D0"),
  *grommet(),
  siren_glow(45,"#FF3B3B",0), siren_glow(55,"#3E8BFF",0.5),
  R(42.5,-5.4,15,3.6,1.4,fill=SILVER(42,-5,58,-2)),
  P("M 43.6,-5.2 C 43.6,-11.6 46.6,-14.2 50,-14.2 L 50,-5.2 Z",fill=lin(43,-14,50,-5,(0,"#FF9A9A"),(0.5,"#E5262B"),(1,"#8E0E14"))),
  P("M 56.4,-5.2 C 56.4,-11.6 53.4,-14.2 50,-14.2 L 50,-5.2 Z",fill=lin(57,-14,50,-5,(0,"#A8CCFF"),(0.5,"#2E6FE0"),(1,"#0E2A7A"))),
  A(P("M 43.6,-5.2 C 43.6,-11.6 46.6,-14.2 50,-14.2 L 50,-5.2 Z",fill="#FFFFFFAA"),"twinkle",1,1.6),
  A(P("M 56.4,-5.2 C 56.4,-11.6 53.4,-14.2 50,-14.2 L 50,-5.2 Z",fill="#FFFFFFAA"),"twinkle",1,1.6,o=0.5),
  E(47.2,-11,1,1.8,fill="#FFFFFF77"),
],level=18,type="police",legendary=True)

# =====================================================================
# PAZARLAMACI 📣 — fikir ampulü, kalın çerçeve, megafon, takım elbise (kıyafetlerde); gizli ödül: roket
# =====================================================================
bulb=[
  E(50,-3,13,13,fill=rad(50,-3,13,(0,"#FFE46B66"),(1,"#FFE46B00"))),
  P("M 50,-13 C 55.4,-13 58.6,-9.2 58.6,-4.8 C 58.6,-1.6 56.6,0 55.4,2.2 C 54.8,3.2 54.6,4.2 54.6,5 L 45.4,5 C 45.4,4.2 45.2,3.2 44.6,2.2 C 43.4,0 41.4,-1.6 41.4,-4.8 C 41.4,-9.2 44.6,-13 50,-13 Z",
    fill=rad(47.4,-8,13,(0,"#FFFDE8"),(0.5,"#FFE46B"),(1,"#F2B90F"))),
  P("M 47.2,4.4 L 47.6,-1.4 L 48.8,-3.8 L 50,-1.4 L 51.2,-3.8 L 52.4,-1.4 L 52.8,4.4",stroke="#C27A0A",w=0.8),
  R(45.4,5,9.2,5,1.4,fill=SILVER(45,5,55,10)),
  P("M 45.6,6.7 L 54.4,6.7 M 45.6,8.4 L 54.4,8.4",stroke="#6E6A88",w=0.7),
  E(50,10.4,2.4,1.2,fill="#3A3850"),
  E(46.4,-7.8,1.6,2.6,fill="#FFFFFFCC"),
]
item("bulb","head","Fikir ampulü","Idea bulb",[
  *[A(sh,"bob",1.4,0.8) for sh in bulb],
  A(P("M 50,-17 L 50,-19.6 M 59.6,-13.6 L 61.6,-15.4 M 40.4,-13.6 L 38.4,-15.4 M 63,-5 L 65.8,-5 M 37,-5 L 34.2,-5",stroke="#FFD34E",w=1.5),"twinkle",1,0.7),
],level=6,type="marketing")

# Kalın çerçeve gözlük: siyah kalın çerçeve, menteşede AI rengi
bold=[R(18.5,41,28,20,6.5,fill="#FFFFFF14",stroke=lin(18,41,46,61,(0,"theme-light"),(0.5,"theme"),(1,"theme-dark")),sw=3.6),
      P("M 22,42.4 L 34,42.4",stroke="#FFFFFF88",w=1), R(14.6,43.8,4,3.6,1.2,fill="#16161E")]
item("boldframes","eyes","Kalın çerçeve","Bold frames",[
  P("M 17,46 L 6,45 M 83,46 L 94,45",stroke="#16161E",w=2.6),
  *bold, *mirror(bold),
  P("M 46.4,47 C 48.4,45.4 51.6,45.4 53.6,47",stroke="theme",w=3),
  A(P("M 40,42 L 45,42 L 39,60 L 34,60 Z",fill="#FFFFFF22"),"slide",24,0.22),
],level=8,type="marketing")

# Megafon: AI renginde huni, beyaz ağız, sırayla yayılan ses dalgaları
waves=[A(P(f"M {x},{70-h} C {x+2.6},{70-h*0.5} {x+2.6},{70+h*0.5} {x},{70+h}",stroke="theme-light",w=1.4),"twinkle",1,0.9,o=o)
       for x,h,o in [(90,6,0),(93.6,8.5,0.25),(97.2,11,0.5)]]
item("megaphone","face","Megafon","Megaphone",[
  P("M 66,74.5 L 64.6,80.6 L 68.2,81.2 L 69.6,75.2 Z",fill="#2A283A"),
  R(52.6,69.4,6.6,5.2,1.8,fill=lin(0,69,0,75,(0,"#5A5674"),(1,"#1A1826"))),
  P("M 58.6,69.6 L 82,61.2 C 85,60.6 86.6,63.4 86.6,70 C 86.6,76.6 85,79.4 82,78.8 L 58.6,74.4 Z",fill=lin(0,61,0,79,(0,"theme-light"),(0.5,"theme"),(1,"theme-dark"))),
  P("M 66,66.8 L 66,76 M 71.6,64.8 L 71.6,77",stroke="#FFFFFFCC",w=1.4),
  P("M 60,70.4 L 81.6,62.8",stroke="#FFFFFF55",w=0.9),
  E(84.6,70,3,9.2,fill=lin(82,61,88,79,(0,"#FFFFFF"),(1,"#B9B0CC"))),
  E(85.2,70,1.9,7.6,fill=rad(85,70,6,(0,"#3A3850"),(1,"#121119"))),
  *waves,
],ach="bigday",type="marketing")

# Gizli ödül — Roket: "aya kadar" büyüme; titreyen alev, duman, parıltılar
item("rocket","side","Roket","Rocket",[
  E(107,101,9,1.5,fill="#00000020"),
  E(102.6,98.6,3.2,1.8,fill="#CFC9DCAA"), E(111.6,99,3.6,1.9,fill="#CFC9DC99"), E(107,99.8,3,1.6,fill="#E6E2EEBB"),
  A(P("M 103.8,88.4 C 103.8,92 105.4,95.6 107,98 C 108.6,95.6 110.2,92 110.2,88.4 Z",fill=rad(107,88.4,9.4,(0,"#FFF6C2"),(0.5,"#FFB02E"),(1,"#FF5A1F00"))),"beat",0.16,5,p=[107,88.4]),
  P("M 101,80 L 97.4,88.4 L 101.6,87.4 Z",fill=lin(97,80,102,88,(0,"#FF7A7A"),(1,"#B0202A"))),
  P("M 113,80 L 116.6,88.4 L 112.4,87.4 Z",fill=lin(112,80,117,88,(0,"#FF7A7A"),(1,"#B0202A"))),
  P("M 107,65.6 C 111.6,69.6 113.2,76.6 113.2,86.2 L 100.8,86.2 C 100.8,76.6 102.4,69.6 107,65.6 Z",fill=lin(100.8,0,113.2,0,(0,"#FFFFFF"),(0.55,"#E6E2EE"),(1,"#9C98AE"))),
  P("M 107,65.6 C 109.6,67.8 111,70.2 111.8,72.8 L 102.2,72.8 C 103,70.2 104.4,67.8 107,65.6 Z",fill=lin(102,66,112,73,(0,"#FF8A8A"),(0.5,"#E5262B"),(1,"#8E0E14"))),
  E(107,78.2,2.8,2.8,fill=rad(106,77.2,3.4,(0,"#BFE0FF"),(0.6,"#3E8BFF"),(1,"#163E8A")),stroke="#C9C6D6",w=0.9),
  E(106.1,77.3,0.9,0.6,fill="#FFFFFFCC"),
  R(103.4,86,7.2,2.4,0.8,fill="#3A3850"),
  P("M 102.6,74.4 L 102.6,85",stroke="#FFFFFF99",w=0.9),
  A(P(sparkle(98.6,69,2.6),fill="#FFF1B0"),"twinkle",1,0.4,p=[98.6,69]),
  A(P(sparkle(116,64.6,2),fill="#FFFFFF"),"twinkle",1,0.4,p=[116,64.6],o=0.5),
],level=21,type="marketing",legendary=True)

# =====================================================================
# SANATÇI 🎨 — ressam beresi, kedi göz gözlük, boya lekeleri, çizgili tişört (kıyafetlerde); gizli ödül: sihirli palet
# =====================================================================
BERET=rad(36,4,64,(0,"#F07A7A"),(0.55,"#C8323A"),(1,"#701018"))
item("beret","head","Ressam beresi","Beret",[
  E(50,32.6,38,2.6,fill=SHADOW),
  P("M 8,18.6 C 4,8.6 20,-0.4 46,-0.4 C 74,-0.4 96,5.6 95,14.6 C 94.4,19.6 86,22 72,22.4 L 28,22.4 C 16,22.4 9,21.6 8,18.6 Z",fill=BERET),
  P("M 14,16.4 C 30,20 70,20 90,15",stroke="#00000030",w=2),
  P("M 18,7.6 C 28,2.6 40,1.4 50,1.4",stroke="#FFFFFF55",w=2.4),
  P("M 16,20.2 C 32,22.8 68,22.8 84,20.2 L 84.4,27.6 C 68,30.6 32,30.6 15.6,27.6 Z",fill=lin(0,20,0,30,(0,"#A8222C"),(1,"#5A0C14"))),
  P("M 17,21.4 C 32,24 68,24 83.4,21.4",stroke="#FFFFFF33",w=0.8),
  P("M 55,0 C 55.4,-3 57,-4.6 59.2,-5",stroke="#7A141C",w=2.4),
  *grommet(),
],level=10,type="artist")

# Kedi göz gözlük: dış köşeleri kalkık kırmızı çerçeve, uçlarında parlayan taşlar
cat=[P("M 16,41.4 C 23,39.6 34,40.4 44,42 C 46.6,42.5 47.6,44 47.1,47 C 46,55 42,61 34,61 C 26,61 21.6,56.4 20.6,50.4 C 18.4,48.2 15.4,45.6 13.6,40.6 C 14.4,40.6 15.2,41 16,41.4 Z",
       fill="#FFFFFF16",stroke=lin(14,40,47,61,(0,"#FF6A80"),(0.5,"#D02A44"),(1,"#7A1022")),w=2.6),
     P("M 19,43.4 C 26,42 34,42.4 41,43.4",stroke="#FFFFFF66",w=1),
     A(P(sparkle(15,41.4,2.4),fill="#FFFFFF"),"twinkle",1,0.45,p=[15,41.4])]
item("cateye","eyes","Kedi göz gözlük","Cat-eye glasses",[
  P("M 18,46 L 6,46.6 M 82,46 L 94,46.6",stroke="#9A1A2E",w=1.8),
  *cat, *mirror(cat),
  P("M 46.8,46 C 48.6,44.4 51.4,44.4 53.2,46",stroke="#B02236",w=2.2),
],ach="night",type="artist")

# Boya lekeleri: yanaklarda renkli lekeler, parlak boya
paints=[(22,69,6.4,1,"#6AB8FF","#1E5AB0"),(31.5,77,3.2,2,"#FF8ABE","#C2185B"),(77.5,67.5,6,3,"#FFE06A","#D9940F"),(69.5,76,3.6,4,"#7CEB9A","#1E8A44"),(82,77,2.2,5,"#C49AFF","#5A2CC4"),(16,61,1.8,6,"#FF8A6A","#D0402A")]
item("paint","face","Boya lekeleri","Paint splashes",[
  *[P(blob(x,y,r,sd),fill=rad(x-r*0.4,y-r*0.4,r*1.6,(0,c1),(1,c2))) for x,y,r,sd,c1,c2 in paints],
  *[E(x-r*0.35,y-r*0.35,r*0.32,r*0.22,fill="#FFFFFFAA") for x,y,r,sd,c1,c2 in paints],
  P("M 25.6,74 C 25.8,77 25.4,79 24.8,80.6",stroke="#4FA8FF",w=1.8),
  E(24.7,81.4,1.2,1.4,fill="#4FA8FF"),
  P("M 79.4,72.6 C 79.6,74.6 79.4,76 79,77",stroke="#F2C14E",w=1.4),
],level=11,type="artist")


# Gizli ödül — Sihirli palet: ahşap palet, gökkuşağı boyalar, sallanan fırçanın ucunda parıltı
pal_d=("M 100,84 C 104,79.5 113,79 116.5,84 C 119,88 118,95 113,98.5 C 109,101 101,100.5 98.5,96 C 97,93 99.5,91.5 101.5,92 C 103.5,92.5 104.5,90 103,88.5 C 101.5,87.2 99,87 100,84 Z")
dabs=[(106,83.6,"#FF8A8A","#D02A2A"),(111,83.4,"#FFE680","#E0A10F"),(115,87,"#9BF0B4","#22A050"),(115.2,92.6,"#9CC8FF","#2E6FE0"),(110.6,96.8,"#D2B0FF","#7A3CE0"),(104.6,96.6,"#FFFFFF","#C9C4DA")]
brush=[P("M 104,95 L 113.4,71.6",stroke=lin(104,95,113,72,(0,"#E8B07A"),(1,"#8E5A2A")),w=1.7),
       P("M 112.6,73.6 L 114.6,68.6",stroke=SILVER(112,69,115,74),w=2),
       P("M 114.4,69 C 115.2,66.6 116,65 117.2,63.4 C 116.4,65.4 116,67.2 115.4,69.4 Z",fill=lin(114,63,117,69,(0,"#FF6AD5"),(0.5,"#7A5CFF"),(1,"#3EC8FF")))]
item("palette","side","Sihirli palet","Magic palette",[
  E(107.5,101,9.5,1.5,fill="#00000024"),
  P(pal_d+circ(101.6,89.4,1.2),fill=lin(98,80,118,100,(0,"#F2CC96"),(0.5,"#D49A5C"),(1,"#9A6434"))),
  P("M 101.6,83.4 C 105,80.6 112,80.2 115.4,83.4",stroke="#FFFFFF66",w=0.9),
  *[E(x,y,2,1.6,fill=rad(x-0.6,y-0.6,2.4,(0,c1),(1,c2))) for x,y,c1,c2 in dabs],
  *[E(x-0.7,y-0.6,0.6,0.4,fill="#FFFFFFCC") for x,y,c1,c2 in dabs],
  *[A(sh,"sway",7,0.5,p=[104,95]) for sh in brush],
  A(P(sparkle(117.6,61,2.6),fill="#FFFFFF"),"twinkle",1,0.4,p=[117.6,61]),
  A(P(sparkle(112,62.4,1.6),fill="#FFE6FF"),"twinkle",1,0.4,p=[112,62.4],o=0.4),
  A(P(sparkle(118,70,1.4),fill="#CFF4FF"),"twinkle",1,0.4,p=[118,70],o=0.7),
],level=25,type="artist",legendary=True)

# =====================================================================
# KRAL 👑 — monokl, kraliyet bıyığı, kraliyet pelerini, asa; gizli ödül: taç
# =====================================================================
links=[]
for i in range(9):
    t=i/8; x=(1-t)**2*75+2*(1-t)*t*82+t*t*86; y=(1-t)**2*58+2*(1-t)*t*68+t*t*84
    links.append(E(round(x,2),round(y,2),0.9,0.7,stroke=GOLD(x-1,y-1,x+1,y+1),w=0.6))
item("monocle","eyes","Monokl","Monocle",[
  *links,
  E(64,52,11.5,11.5,fill=rad(60,47,14,(0,"#FFFFFF33"),(1,"#FFFFFF0A")),stroke=GOLDR,w=2.8),
  P("M 56,46 C 58,43.4 61,42.4 64,42.4",stroke="#FFFFFF77",w=1.4),
  gem(64,40.4,1.6,*RUBY),
  A(P(sparkle(71,45,2.2),fill="#FFFFFF"),"twinkle",1,0.35,p=[71,45]),
],level=13,type="king")

# Kraliyet bıyığı: ince, uçları yukarı kıvrık; uçlarında altın boncuk
stache=[P("M 50,67.6 C 45,65 40,66 35,67.6 C 30,69.2 26,67 25.5,63.6 C 25.2,61 27.5,59.4 29.6,60.4 C 28,61.6 28,63.6 29.6,64.4 C 31.6,65.4 34,63.6 37,63.6 C 42,63.6 46.6,64 50,65.6 Z",
          fill=lin(0,60,0,68,(0,"#E8C080"),(0.5,"#B07A3E"),(1,"#6E441E")),stroke="#FFE6B0AA",w=0.6),
        P("M 36,64.8 C 40,64.4 45,64.8 48.6,66",stroke="#FFFFFF88",w=0.8),
        gem(29.4,61,1.2,"#FFF6C8","#E8B83A","#9A6516")]
item("royalstache","face","Kraliyet bıyığı","Royal mustache",[*stache,*mirror(stache)],level=14,type="king")

# Kraliyet pelerini: kırmızı kadife omuzlar, benekli beyaz kürk yaka, altın toka
item("ermine","neck","Kraliyet pelerini","Royal cape",[
  P("M 4,106 C 8,93 20,85 34,82.6 L 66,82.6 C 80,85 92,93 96,106 Z",fill=rad(50,86,40,(0,"#E2475E"),(0.6,"#A81E36"),(1,"#4A0A12"))),
  P("M 10,101 C 14,93 22,88 30,86",stroke="#FFFFFF33",w=1.2),
  P("M 14,92.4 C 22,85.4 34,82.4 50,82.4 C 66,82.4 78,85.4 86,92.4 C 80,96.4 70,98 62,96.4 C 58,95.4 54,94.4 50,94.4 C 46,94.4 42,95.4 38,96.4 C 30,98 20,96.4 14,92.4 Z",
    fill=lin(0,82,0,98,(0,"#FFFFFF"),(1,"#DCD6E6"))),
  *[P(f"M {x},{y} L {x-0.8},{y+2.4} L {x+0.8},{y+2.4} Z",fill="#1A1826") for x,y in [(22,89.6),(31,87),(41,86),(59,86),(69,87),(78,89.6),(36,92.2),(64,92.2)]],
  P("M 40,90.6 C 44,92.6 56,92.6 60,90.6",stroke=GOLD(40,90,60,93),w=1.1),
  E(50,91.4,3,3,fill=rad(49,90.4,3.6,(0,"#FFF6C8"),(0.6,"#E8B83A"),(1,"#9A6516"))),
  gem(50,91.4,1.2,*RUBY),
  P("M 18,90 C 26,85.4 36,83.6 46,83.4",stroke="#FFFFFF",w=1),
],level=16,type="king")

# Asa: altın çubuk, tepesinde haçlı altın küre ve yakut, ara sıra parlar
item("scepter","side","Kraliyet asası","Royal scepter",[
  E(104,101.4,5,1.2,fill="#00000026"),
  P("M 103.4,100.4 L 111.4,72.6",stroke=GOLD(103,72,112,101),w=2.4),
  P("M 103.8,98.6 L 110.6,74.4",stroke="#FFFFFF66",w=0.7),
  E(107.6,86,2.2,1.2,fill=GOLD(105,85,110,87)), E(105.2,94.4,2,1.1,fill=GOLD(103,93,107,95)),
  E(103.1,101.2,1.8,1.2,fill=GOLD(101,100,105,102)),
  E(112.2,68.6,4.4,4.4,fill=rad(110.8,67,5.4,(0,"#FFF6C8"),(0.55,"#E8B83A"),(1,"#8A5A12"))),
  P("M 107.9,68.8 C 110,70.4 114.4,70.4 116.5,68.8",stroke="#9A6516",w=0.8),
  P("M 112.2,64.2 L 112.2,59.4 M 110.2,61.2 L 114.2,61.2",stroke=GOLD(110,59,114,64),w=1.5),
  gem(112.2,68.9,1.5,*RUBY),
  A(P(sparkle(116.6,63,2.4),fill="#FFFFFF"),"twinkle",1,0.35,p=[116.6,63]),
],ach="hundred",type="king")

# Gizli ödül — Taç: kadife iç, inciler, mücevherler, arkasında altın ışıltı
crown=[
  A(E(50,3,30,12,fill=rad(50,3,30,(0,"#FFE08A55"),(1,"#FFE08A00"))),"beat",0.08,0.6,p=[50,3]),
  E(50,17,23,2,fill=SHADOW),
  P("M 30,12 C 30,1 39,-3 50,-3 C 61,-3 70,1 70,12 Z",fill=rad(44,-1,24,(0,"#E2475E"),(0.6,"#A81E36"),(1,"#5E0F1E"))),
  P("M 28,11 L 26,-1 L 37,6 L 43.5,-4 L 50,-10 L 56.5,-4 L 63,6 L 74,-1 L 72,11 Z",fill=GOLD(28,-10,72,11),stroke="#9A6516",w=0.9),
  P("M 29.5,9 L 28.2,1.6 L 36.4,7.6 M 44.6,-2.8 L 50,-7.8",stroke="#FFFFFF80",w=1.1),
  R(27,10,46,7.5,2.5,fill=lin(0,10,0,17.5,(0,"#FFE786"),(0.5,"#E9B53A"),(1,"#B47A1C")),stroke="#9A6516",sw=0.8),
  *[E(x,10.3,1.15,1.15,fill=rad(x-0.4,9.9,1.5,(0,"#FFFFFF"),(1,"#CFC6DA"))) for x in [31,35,39,43,57,61,65,69]],
  E(50,13.8,3.4,2.8,fill=rad(49,12.8,3.8,(0,"#FFA0A8"),(0.5,"#E5484D"),(1,"#8E1424"))),
  gem(39,13.8,2.2,*SAPPH), gem(61,13.8,2.2,*SAPPH), gem(31.5,13.8,1.6,*EMER), gem(68.5,13.8,1.6,*EMER),
  E(49,12.9,1,0.8,fill="#FFFFFFDD"),
  *[E(x,y,r,r,fill=rad(x-r*0.35,y-r*0.4,r*1.3,(0,"#FFFFFF"),(0.6,"#F2EEF6"),(1,"#BDB4CC"))) for x,y,r in [(26,-1.5,2.4),(50,-10.6,2.7),(74,-1.5,2.4),(37,5.6,1.6),(63,5.6,1.6),(43.5,-4.4,1.5),(56.5,-4.4,1.5)]],
  A(P(sparkle(65,-2,3.2),fill="#FFFFFF"),"twinkle",1,0.35,p=[65,-2]),
  A(P(sparkle(33,2.7,2.4),fill="#FFFFFF"),"twinkle",1,0.35,p=[33,2.7],o=0.5),
  A(P(sparkle(50,-15.5,2),fill="#FFF6C8"),"twinkle",1,0.35,p=[50,-15.5],o=0.25),
]
# Taç başın tepesinde oturur, alındaki ışığa değmez
item("crown","head","Taç","Crown",shift(crown,0,-2),level=30,type="king",legendary=True)

# =====================================================================
# TEKNOLOG 📡 — kulaklık işçiliğinde cihazlar: metal gövde, AI renginde parlayan parçalar, üstten ışık
# çift anten, VR gözlüğü, neon maske, neon ceket (kıyafetlerde), boombox (gizli ödül yok; seviyeyle açılır)
# =====================================================================
METAL=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#8C88AA"),(1,"#3C3954"))
DARKM=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#5A5674"),(1,"#1A1826"))
def glowball(x,y,r,o=0):
    return [A(E(x,y,r*2.1,r*2.1,fill=rad(x,y,r*2.1,(0,"theme-light"),(1,"#FFFFFF00"))),"beat",0.18,0.9,p=[x,y],o=o),
            E(x,y,r,r,fill=rad(x-r*0.4,y-r*0.45,r*1.5,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark"))),
            E(x-r*0.35,y-r*0.4,r*0.38,r*0.28,fill="#FFFFFFCC")]

def rrect(x,y,w,h,r):
    # Yuvarlak köşeli dikdörtgen yolu (çerçeve yapmak için iki tanesi bir yolda: evenodd ile ortası boş kalır)
    k=0.5523*r; X=x+w; Y=y+h
    return (f"M {x+r},{y} L {X-r},{y} C {X-r+k},{y} {X},{y+r-k} {X},{y+r} L {X},{Y-r} C {X},{Y-r+k} {X-r+k},{Y} {X-r},{Y} "
            f"L {x+r},{Y} C {x+r-k},{Y} {x},{Y-r+k} {x},{Y-r} L {x},{y+r} C {x},{y+r-k} {x+r-k},{y} {x+r},{y} Z")

# Çift anten: başın üstünü saran metal bant, yaylı iki anten, uçlarında AI renginde parlayan toplar; hafifçe sallanır
def antenna(bx,tx,ty,o):
    sh=[P(f"M {bx},12.6 L {tx},{ty}",stroke=DARKM(bx,13,tx,ty),w=1.9),
        P(f"M {bx},12.6 L {tx},{ty}",stroke=SILVER(tx,ty,bx,13),w=0.9),
        *[P(f"M {bx+(tx-bx)*k-2.1},{12.6+(ty-12.6)*k+0.5} L {bx+(tx-bx)*k+2.1},{12.6+(ty-12.6)*k-0.5}",stroke=SILVER(bx-2,0,bx+2,4),w=1.1)
          for k in (0.1,0.18,0.26,0.34)],
        *glowball(tx,ty,3.3,o)]
    return [A(x,"sway",5,0.5,p=[bx,13],o=o) for x in sh]
item("antenna","head","Çift anten","Twin antennas",[
  P("M 9,38 C 9,6.6 91,6.6 91,38",stroke=DARKM(0,10,0,38),w=4.4),
  P("M 9,38 C 9,6.6 91,6.6 91,38",stroke=lin(0,0,100,0,(0,"#6E6A88"),(0.5,"#C9C4DA"),(1,"#5A5674")),w=2),
  P("M 18,22 C 28,14 72,14 82,22",stroke="#FFFFFF44",w=0.9),
  R(3.5,33,10,12,3.5,fill=METAL(3.5,33,13.5,45)), R(5.5,35.5,6,7,2,fill=THEME(7,37,8)),
  R(86.5,33,10,12,3.5,fill=METAL(86.5,33,96.5,45)), R(88.5,35.5,6,7,2,fill=THEME(90,37,8)),
  *antenna(32,22,-11,0), *antenna(68,78,-11,0.5),
  E(32,13.2,2.6,1.8,fill=SILVER(30,11,34,15)), E(68,13.2,2.6,1.8,fill=SILVER(66,11,70,15)),
],level=17,type="techie")

# VR gözlüğü: beyaz kasa, koyu yarı saydam cam (gözler arkadan seçilir), camda kayan AI renginde parlama, yan kayış, yanıp sönen ışık
item("vr","eyes","VR gözlüğü","VR headset",[
  R(0,44.5,16,10,4,fill=DARKM(0,44,0,55)), R(84,44.5,16,10,4,fill=DARKM(0,44,0,55)),
  P("M 2,46.4 L 14,46.4 M 86,46.4 L 98,46.4",stroke="theme",w=1),
  E(50,71.5,30,2.2,fill="#00000022"),
  P(rrect(11,35,78,34,14)+" "+rrect(15.5,39.5,69,25,10),fill=lin(0,35,0,69,(0,"#FFFFFF"),(0.6,"#E4DFEE"),(1,"#B4AECB"))),
  R(15.5,39.5,69,25,10,fill=lin(0,39,0,65,(0,"#1C193040"),(1,"#0B0A1470"))),
  R(15.5,39.5,69,25,10,stroke="theme",sw=0.9),
  A(P("M 22,63 L 34,41 L 41,41 L 29,63 Z",fill="#FFFFFF1E"),"slide",30,0.25),
  P("M 20,42.6 C 30,40.6 70,40.6 80,42.6",stroke="#FFFFFF40",w=0.8),
  P("M 42,69 C 44,64.6 56,64.6 58,69",fill="#CFC8DE"),
  P("M 22,36.6 C 36,35.2 64,35.2 78,36.6",stroke="#FFFFFFCC",w=0.9),
  A(E(83,38.6,1.1,1.1,fill="theme-light"),"twinkle",1,0.6),
],level=19,type="techie")

# Neon maske: ağzı örten metal maske, önde müzikle oynayan AI renginde ışık çubukları, yanlarda süzgeçler
bars=[A(R(x-1,71.5-h/2,2,h,1,fill="theme-light"),"beat",0.35,1.6,p=[x,71.5],o=o)
      for x,h,o in [(39,3,0),(43,5.5,0.3),(47,8,0.6),(50.5,9,0.15),(54,8,0.45),(58,5.5,0.75),(62,3,0.9)]]
def filt(x):
    return [E(x,72,5,5,fill=rad(x-1.6,70.2,6.6,(0,"#C9C4DA"),(0.55,"#6E6A88"),(1,"#2A283C"))),
            E(x,72,3.2,3.2,stroke="theme",w=0.9),
            P(f"M {x-2},{72} L {x+2},{72} M {x},{70} L {x},{74}",stroke="#1A182688",w=0.8),
            E(x-1.7,70.2,1.2,0.8,fill="#FFFFFF77")]
item("neonmask","face","Neon maske","Neon mask",[
  P("M 23,66 L 9,57 M 77,66 L 91,57",stroke="#2A283A",w=1.6),
  E(50,82.4,22,1.6,fill="#00000022"),
  P("M 24,64.6 C 34,61.4 66,61.4 76,64.6 C 78.4,71.6 72,80.6 62,82 L 38,82 C 28,80.6 21.6,71.6 24,64.6 Z",fill=DARKM(0,62,0,82)),
  P("M 34,66.6 L 66,66.6 C 67.4,66.6 68,67.4 68,68.6 L 68,74.4 C 68,75.6 67.4,76.4 66,76.4 L 34,76.4 C 32.6,76.4 32,75.6 32,74.4 L 32,68.6 C 32,67.4 32.6,66.6 34,66.6 Z",fill="#0E0C18"),
  *bars,
  P("M 27,65.6 C 36,63 64,63 73,65.6",stroke="#FFFFFF55",w=0.9),
  *filt(26.5), *filt(73.5),
],level=22,type="techie")


# Boombox: metal kasa, tutma kolu, AI renginde iki hoparlör (bas vurdukça büyür), ışıklı ekolayzer, yükselen notalar
def speaker(x,o):
    return [E(x,92.6,5.3,5.3,fill=rad(x,92.6,5.3,(0,"#2A283C"),(1,"#121119"))),
            A(E(x,92.6,4.2,4.2,fill=rad(x-1.2,91.2,5.6,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark"))),"beat",0.07,2,p=[x,92.6],o=o),
            A(E(x,92.6,1.5,1.5,fill=rad(x-0.5,92,2,(0,"#5A5674"),(1,"#121119"))),"beat",0.07,2,p=[x,92.6],o=o),
            E(x-1.6,90.8,1,0.7,fill="#FFFFFF66")]
item("boombox","side","Boombox","Boombox",[
  E(108.5,101.2,12,1.6,fill="#00000026"),
  P("M 100.6,80.4 L 100.6,75.6 C 100.6,74 101.8,73 103.4,73 L 113.6,73 C 115.2,73 116.4,74 116.4,75.6 L 116.4,80.4",stroke=DARKM(100,73,117,81),w=2.2),
  P("M 101.4,79.6 L 101.4,75.8 C 101.4,74.6 102.4,73.8 103.6,73.8 L 113.4,73.8",stroke="#FFFFFF55",w=0.6),
  R(96.5,79.5,24,21,3.6,fill=METAL(96.5,79.5,120.5,100.5)),
  R(101,81.6,15,4.6,1.2,fill="#0E0C18"),
  *[A(R(102.4+i*2.2,85.4-h,1.2,h,0.4,fill="theme-light"),"twinkle",1,1.4,o=i*0.17) for i,h in enumerate([1.6,2.6,3.4,2.2,3,1.8])],
  *speaker(102.6,0), *speaker(114.4,0.5),
  P("M 97.6,81.6 L 119.4,81.6",stroke="#FFFFFF44",w=0.7),
  *[A(sh,"rise",9,0.45) for sh in note(118,72)],
],level=27,type="techie")

# =====================================================================
# KIYAFETLER 👕 — kafanın altında omuzlara oturan giysiler (kraliyet pelerini gibi; 100×100 kafa alanında y 80…108)
# Altısı tiplerin parçası (eski boyunlukların yerine, aynı koşulla açılır), dördü tek başına seviyeyle açılır
# =====================================================================
TORSO="M 6,107.5 C 9,95 20,87 33,84.2 L 67,84.2 C 80,87 91,95 94,107.5 Z"
def _bez(p0,p1,p2,p3,n=24):
    return [((1-t)**3*p0[0]+3*(1-t)**2*t*p1[0]+3*(1-t)*t*t*p2[0]+t**3*p3[0],
             (1-t)**3*p0[1]+3*(1-t)**2*t*p1[1]+3*(1-t)*t*t*p2[1]+t**3*p3[1]) for t in [i/n for i in range(1,n+1)]]
def _poly(d):
    # M/L/C yolunu çokgene çevir (desen çizgilerini gövdenin içinde tutmak için)
    toks=re.findall(r"[MLCZ]|-?\d+(?:\.\d+)?",d); pts=[]; i=0; cmd=None
    while i<len(toks):
        t=toks[i]
        if t.isalpha(): cmd=t; i+=1; continue
        if cmd in("M","L"): pts.append((float(toks[i]),float(toks[i+1]))); i+=2
        elif cmd=="C":
            c=[(float(toks[i+k]),float(toks[i+k+1])) for k in (0,2,4)]; pts+=_bez(pts[-1],*c); i+=6
    return pts
def _cuts(poly,horizontal,v):
    out=[]
    for (x1,y1),(x2,y2) in zip(poly,poly[1:]+poly[:1]):
        a,b=(y1,y2) if horizontal else (x1,x2)
        if (a-v)*(b-v)<0:
            k=(v-a)/(b-a); out.append(x1+(x2-x1)*k if horizontal else y1+(y2-y1)*k)
    return sorted(out)
def hlines(d,ys,pad=1.2):
    # Gövdenin içinde kalan yatay çizgiler
    poly=_poly(d); seg=[]
    for y in ys:
        c=_cuts(poly,True,y)
        for a,b in zip(c[::2],c[1::2]):
            if b-a>2*pad: seg.append(f"M {round(a+pad,2)},{y} L {round(b-pad,2)},{y}")
    return " ".join(seg)
def vlines(d,xs,pad=1.2,top=None):
    poly=_poly(d); seg=[]
    for x in xs:
        c=_cuts(poly,False,x)
        for a,b in zip(c[::2],c[1::2]):
            if top is not None: a=max(a,top)
            if b-a>2*pad: seg.append(f"M {x},{round(a+pad,2)} L {x},{round(b-pad,2)}")
    return " ".join(seg)
def shoulder_light(): return P("M 11,103 C 14,95.6 21,90 29.6,87.4",stroke="#FFFFFF2E",w=1.3)

# Kapüşonlu (kodcu): AI renginde, ensede katlanmış kapüşon, sallanan bağcıklar, göğüste </>
lace=[A(P("M 45.2,91.6 C 44.8,95 44.6,98 44.2,101",stroke="#F4F1FA",w=1.1),"sway",4,0.6,p=[45.2,91.6]),
      A(R(43.4,100.6,1.6,3,0.6,fill=SILVER(43,100,45,104)),"sway",4,0.6,p=[45.2,91.6])]
item("hoodie","neck","Kapüşonlu","Hoodie",[
  P(TORSO,fill=rad(42,88,52,(0,"theme-light"),(0.5,"theme"),(1,"theme-dark"))),
  shoulder_light(),
  P("M 21,89.4 C 27,83.6 38,82.2 50,82.2 C 62,82.2 73,83.6 79,89.4 C 71,93.8 61,95 50,95 C 39,95 29,93.8 21,89.4 Z",fill=lin(0,82,0,95,(0,"theme"),(1,"theme-dark"))),
  P("M 30,88.8 C 36,86.2 43,85.6 50,85.6 C 57,85.6 64,86.2 70,88.8 C 63.6,91.2 57,91.8 50,91.8 C 43,91.8 36.4,91.2 30,88.8 Z",fill="#00000026"),
  P("M 23.6,88.4 C 30,84.4 40,83.4 50,83.4",stroke="#FFFFFF44",w=1),
  *lace, *mirror(lace),
  E(45.2,91.6,0.9,0.9,fill="#E6E2EE"), E(54.8,91.6,0.9,0.9,fill="#E6E2EE"),
  P("M 25.6,97.6 L 23.8,99.6 L 25.6,101.6 M 31.4,97.6 L 33.2,99.6 L 31.4,101.6 M 29.4,97.2 L 27.6,102",stroke="#FFFFFFCC",w=0.9),
  P("M 34,105.2 C 42,103.8 58,103.8 66,105.2",stroke="#00000030",w=1),
],ach="firsttouch",type="coder")

# Oduncu gömleği (hipster): kırmızı ekose, açık yaka, içinde beyaz tişört
FLANNEL=lin(0,84,0,108,(0,"#D9504E"),(0.5,"#B23A3A"),(1,"#7E2228"))
fcol=[P("M 33,83.8 L 43.4,84.2 L 46.2,93.8 L 39.4,89.6 Z",fill=lin(33,84,46,94,(0,"#E2605C"),(1,"#9A2C32")),stroke="#5A121A88",w=0.6)]
item("flannel","neck","Oduncu gömleği","Flannel shirt",[
  P(TORSO,fill=FLANNEL),
  P(vlines(TORSO,[13,20,27,34,66,73,80,87]),stroke="#4E101660",w=2.4),
  P(hlines(TORSO,[91,97,103]),stroke="#4E101660",w=2.2),
  P(vlines(TORSO,[16.5,23.5,30.5,69.5,76.5,83.5]),stroke="#F2C14E50",w=0.6),
  P(hlines(TORSO,[94,100,106]),stroke="#F2C14E44",w=0.6),
  shoulder_light(),
  P("M 40.6,84.2 L 59.4,84.2 L 54.6,99.4 C 52,101.8 48,101.8 45.4,99.4 Z",fill=lin(0,84,0,102,(0,"#FFFFFF"),(1,"#DDD6E8"))),
  P("M 43.2,85.4 C 46,87.4 54,87.4 56.8,85.4",stroke="#00000022",w=0.8),
  *fcol, *mirror(fcol),
  E(45.6,103.4,0.85,0.85,fill="#F4EFE6"), E(54.4,103.4,0.85,0.85,fill="#F4EFE6"),
  R(22.4,94.4,8.6,7.4,1.2,fill="#00000022"), P("M 22.4,96.6 L 31,96.6",stroke="#4E101688",w=0.8),
],ach="early",type="hipster")

# Polis üniforması: lacivert gömlek, apoletler, sivri yaka, siyah kravat, altın rozet, isimlik
ep=[P("M 12.6,95.4 L 24.6,89.2 L 27.2,92.6 L 15.4,99.2 Z",fill=lin(12,89,27,99,(0,"#22377A"),(1,"#0A1230"))),
    P("M 14.6,96.2 L 25.2,90.8",stroke=GOLD(14,90,25,96),w=0.8),
    E(24.6,91.6,0.95,0.95,fill=GOLD(23.6,90.6,25.6,92.6))]
pcol=[P("M 34,83.6 L 45.4,84.2 L 48.4,92.8 L 40.2,90.2 Z",fill=lin(34,84,48,93,(0,"#4A6BC0"),(1,"#1A2A60")),stroke="#0A123088",w=0.5)]
item("uniform","neck","Polis üniforması","Police uniform",[
  P(TORSO,fill=rad(40,88,54,(0,"#3E5CB0"),(0.55,"#22377A"),(1,"#0C1638"))),
  shoulder_light(),
  *ep, *mirror(ep),
  P("M 47.6,88.4 L 52.4,88.4 L 54.2,102.8 L 50,106.8 L 45.8,102.8 Z",fill=lin(0,88,0,107,(0,"#2E2E3A"),(1,"#08080C"))),
  P("M 46.6,84.4 L 53.4,84.4 L 52.4,88.8 L 47.6,88.8 Z",fill="#14141C"),
  *pcol, *mirror(pcol),
  R(45.6,96.6,8.8,1.3,0.6,fill=GOLD(45,96,55,98)),
  P("M 26.4,92.6 L 33.6,92.6 L 33.6,96.2 C 33.6,99 31.4,100.6 30,101.2 C 28.6,100.6 26.4,99 26.4,96.2 Z",fill=GOLD(26,92,34,101),stroke="#9A6516",w=0.5),
  P(star(30,96.2,2),fill="#FFF6D0"),
  R(64.4,94.8,10.4,2.8,0.8,fill=SILVER(64,94,75,98)),
  P("M 65.6,96.2 L 72.6,96.2",stroke="#3A385066",w=0.7),
  A(P(sparkle(33.4,93,1.8),fill="#FFFFFF"),"twinkle",1,0.35,p=[33.4,93]),
],level=9,type="police")

# Takım elbise (pazarlamacı): AI renginde ceket, çentikli yaka, beyaz gömlek, ince kravat, mendil
lap=[P("M 33.4,84 L 41.4,84 L 48.6,103.8 L 45.2,104.6 L 37.6,95 L 39.8,92.2 L 34.6,90.2 Z",
       fill=lin(33,84,48,105,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark")),stroke="#00000030",w=0.6)]
item("suit","neck","Takım elbise","Sharp suit",[
  P(TORSO,fill=rad(42,90,52,(0,"theme"),(0.6,"theme-dark"),(1,"#1A1826"))),
  shoulder_light(),
  P("M 41,84 L 59,84 L 52.6,101.4 L 50,104.4 L 47.4,101.4 Z",fill=lin(0,84,0,104,(0,"#FFFFFF"),(1,"#DCD6E6"))),
  P("M 48.4,88.2 L 51.6,88.2 L 52.6,99.8 L 50,103.2 L 47.4,99.8 Z",fill=lin(0,88,0,103,(0,"#3A3850"),(1,"#121119"))),
  P("M 47.6,84.6 L 52.4,84.6 L 51.6,88.4 L 48.4,88.4 Z",fill="#1A1826"),
  *lap, *mirror(lap),
  E(50,106,1.1,1.1,fill="#1A1826"),
  P("M 22.6,97.8 L 32.6,97.2",stroke="#00000040",w=0.8),
  P("M 24.4,97.6 L 26.2,94 L 28.2,96.2 L 30.2,93.4 L 31.8,97.2 Z",fill="#FFFFFF"),
  E(38.4,90.4,0.9,0.9,fill=GOLD(37.4,89.4,39.4,91.4)),
],ach="polyglot",type="marketing")

# Çizgili tişört (sanatçı): beyaz-lacivert çizgili kayık yaka, yanda düğümlü kırmızı fular, üstünde boya damlaları
kerchief=[A(P("M 64.4,90.4 L 70.4,99.6 L 66.8,100.2 L 62.8,91.6 Z",fill=lin(62,90,71,100,(0,"#E2475E"),(1,"#8E1424"))),"sway",4,0.5,p=[64,89.4]),
          A(P("M 63.2,91 L 61.4,100.6 L 58.4,99.2 L 61.6,90.6 Z",fill=lin(58,90,64,101,(0,"#E2475E"),(1,"#8E1424"))),"sway",4,0.5,p=[64,89.4],o=0.3)]
item("breton","neck","Çizgili tişört","Breton top",[
  P(TORSO,fill=lin(0,84,0,108,(0,"#FFFFFF"),(1,"#DDD8E8"))),
  P(hlines(TORSO,[89.5,93.5,97.5,101.5,105.5],pad=1.4),stroke="#22377A",w=1.9),
  shoulder_light(),
  P("M 30,83.4 C 40,86.6 60,86.6 70,83.4 L 69.2,87.6 C 60,90.4 40,90.4 30.8,87.6 Z",fill=lin(0,83,0,90,(0,"#E2475E"),(1,"#9A1E30"))),
  P("M 31.6,84.8 C 41,87.4 59,87.4 68.4,84.8",stroke="#FFFFFF44",w=0.7),
  *kerchief,
  E(64,89.4,2.7,2.3,fill=rad(63,88.6,3.2,(0,"#F07A86"),(0.6,"#C8323A"),(1,"#701018"))),
  P(blob(27,100.6,1.8,3),fill="#3E9BFF"), P(blob(74.6,104,1.5,7),fill="#FFC23E"), P(blob(36.4,105.2,1.2,11),fill="#E5484D"),
],ach="tenhours",type="artist")

# Neon ceket (teknolog): koyu teknik ceket, dik yaka, fermuar, AI renginde parlayan devre çizgileri ve ışıklı rozet
circ_l=[P("M 13.6,104.6 L 19.6,97 L 28.4,97 L 32.6,92.4",stroke="theme",w=1.1),
        A(P("M 13.6,104.6 L 19.6,97 L 28.4,97 L 32.6,92.4",stroke="theme-light",w=1.5),"twinkle",1,0.6),
        E(32.6,92.4,1.2,1.2,fill="theme-light"),
        P("M 24,107 L 26.6,101.6 L 36,101.6",stroke="theme",w=0.9),
        E(36,101.6,0.9,0.9,fill="theme-light")]
item("neonjacket","neck","Neon ceket","Neon jacket",[
  P(TORSO,fill=rad(42,90,52,(0,"#4A4760"),(0.6,"#24223A"),(1,"#0E0C18"))),
  P("M 11,103 C 14,95.6 21,90 29.6,87.4",stroke="#FFFFFF22",w=1.3),
  *circ_l, *[A(dict(x),"twinkle",1,0.6,o=0.5) if "anim" in x else x for x in mirror(circ_l)],
  P("M 29.6,84 C 38,82.2 46,81.8 50,81.8 C 54,81.8 62,82.2 70.4,84 L 71,87.8 C 62,90 38,90 29,87.8 Z",fill=lin(0,81,0,90,(0,"#5A5674"),(1,"#1A1826"))),
  P("M 31,84.8 C 38.6,83.2 45.6,82.9 50,82.9 C 54.4,82.9 61.4,83.2 69,84.8",stroke="#FFFFFF33",w=0.7),
  P("M 29.6,87 C 38,89 62,89 70.4,87",stroke="theme",w=0.6),
  P("M 50,87.6 L 50,107.4",stroke="#8C88AA",w=0.9),
  R(48.8,88.6,2.4,3.6,0.8,fill=SILVER(48,88,51,92)),
  R(61.8,95.4,9,4.4,1.2,fill="#0E0C18",stroke="theme",sw=0.6),
  *[A(R(63+i*1.6,98.6-h,0.9,h,0.3,fill="theme-light"),"twinkle",1,1.2,o=i*0.2) for i,h in enumerate([1.6,2.6,1.8,2.8,2])],
],level=24,type="techie")

# Hip-hop: bol siyah eşofman üstü, omuzlarda beyaz şerit, kalın altın zincir ve pırlantalı madalyon
def chain(qy,n,y0=85.2,x0=34,x1=66):
    out=[]
    for i in range(n+1):
        t=i/n; x=(1-t)**2*x0+2*(1-t)*t*50+t*t*x1; y=(1-t)**2*y0+2*(1-t)*t*qy+t*t*y0
        out.append(E(round(x,2),round(y,2),1.05,0.8,fill=GOLD(x-1,y-1,x+1,y+1),stroke="#8A5A12",w=0.3))
    return out
hstripe=[P("M 9.4,104.6 C 12,96.4 18.6,90.6 26.4,87.6",stroke="#FFFFFF",w=1.2),
         P("M 12.4,105.6 C 15,98 21.2,92.6 28.4,89.8",stroke="#FFFFFF",w=1.2)]
item("hiphop","neck","Hip-hop eşofmanı","Hip-hop tracksuit",[
  P("M 4,108 C 7,94.6 19,86.4 33,83.6 L 67,83.6 C 81,86.4 93,94.6 96,108 Z",fill=rad(42,90,54,(0,"#4A4A5A"),(0.55,"#24242E"),(1,"#0A0A10"))),
  *hstripe, *mirror(hstripe),
  P("M 33.4,84 C 40,88.8 60,88.8 66.6,84",stroke="#5A5A6E",w=1.8),
  P("M 50,88.4 L 50,107.6",stroke="#5A5A6E",w=0.8),
  *chain(98,16,x0=37,x1=63),
  *chain(110,20),
  R(48.8,95.6,2.4,2.6,0.8,fill=GOLD(48,95,51,98)),
  E(50,101.6,5.4,5.4,fill=rad(48.4,99.8,6.6,(0,"#FFF6C8"),(0.5,"#E8B83A"),(1,"#8A5A12"))),
  E(50,101.6,4.1,4.1,stroke="#9A6516",w=0.6),
  P("M 50,98.6 L 52.8,101.4 L 50,104.8 L 47.2,101.4 Z",fill=rad(49.2,100.4,4,(0,"#FFFFFF"),(0.5,"#BFE0FF"),(1,"#5A8AD0"))),
  P("M 47.2,101.4 L 52.8,101.4 M 50,98.6 L 48.8,101.4 L 50,104.8 L 51.2,101.4 Z",stroke="#FFFFFF88",w=0.4),
  A(P(sparkle(53.6,98.2,2.4),fill="#FFFFFF"),"twinkle",1,0.4,p=[53.6,98.2]),
  A(P(sparkle(41,91.4,1.6),fill="#FFF6C8"),"twinkle",1,0.4,p=[41,91.4],o=0.5),
],level=20)

# Kahraman pelerini: AI renginde dalgalanan pelerin, lacivert kostüm, altın tokalar, göğüste şimşekli arma
item("herocape","neck","Kahraman pelerini","Hero cape",[
  A(P("M -5,110 C -1,96 12,86.4 30,83.4 L 70,83.4 C 88,86.4 101,96 105,110 Z",fill=rad(50,88,58,(0,"theme-light"),(0.45,"theme"),(1,"theme-dark"))),"sway",1.6,0.35,p=[50,84]),
  A(P("M 4,106 C 8,98 14,92 22,88 M 96,106 C 92,98 86,92 78,88",stroke="#00000026",w=1.4),"sway",1.6,0.35,p=[50,84]),
  P("M 15,108 C 17.6,96 26,88.4 36,85.6 L 64,85.6 C 74,88.4 82.4,96 85,108 Z",fill=rad(44,92,40,(0,"#4A5E9E"),(0.55,"#26346A"),(1,"#121A3A"))),
  P("M 19.6,104 C 22,96.4 28,91 35,88.4",stroke="#FFFFFF2E",w=1.1),
  P("M 50,90.4 L 58.4,96.4 L 50,105.6 L 41.6,96.4 Z",fill=GOLD(42,90,58,106),stroke="#9A6516",w=0.6),
  P("M 51.6,92.8 L 46.4,98.4 L 49.8,98.4 L 48.2,103.6 L 53.8,97.2 L 50.4,97.2 Z",fill="theme-dark"),
  E(32.6,86.6,2.2,2.2,fill=rad(31.8,85.8,2.8,(0,"#FFF6C8"),(0.55,"#E8B83A"),(1,"#8A5A12"))),
  E(67.4,86.6,2.2,2.2,fill=rad(66.6,85.8,2.8,(0,"#FFF6C8"),(0.55,"#E8B83A"),(1,"#8A5A12"))),
  A(P(sparkle(57,92.4,1.8),fill="#FFFFFF"),"twinkle",1,0.4,p=[57,92.4]),
],level=23)

# Astronot giysisi: beyaz giysi, gümüş boyun halkası, AI renginde görev arması, yanıp sönen kontrol paneli, hortum
item("spacesuit","neck","Astronot giysisi","Space suit",[
  P(TORSO,fill=lin(0,84,0,108,(0,"#FFFFFF"),(0.6,"#E6E2EE"),(1,"#B4AECB"))),
  P("M 14,101 C 18,95 24,90.6 32,88.4 M 86,101 C 82,95 76,90.6 68,88.4 M 18,105.4 C 36,103.4 64,103.4 82,105.4",stroke="#9C98AE99",w=0.8),
  shoulder_light(),
  P("M 25.6,87.4 C 31.6,82.6 41,81.4 50,81.4 C 59,81.4 68.4,82.6 74.4,87.4 C 66.4,91.2 58,92.2 50,92.2 C 42,92.2 33.6,91.2 25.6,87.4 Z",fill=lin(0,81,0,92,(0,"#FFFFFF"),(0.45,"#C9C6D6"),(1,"#6E6A88"))),
  P("M 29,87 C 35,83.8 42,83 50,83 C 58,83 65,83.8 71,87",stroke="#FFFFFFCC",w=0.8),
  P("M 27.4,88.6 C 34,91.4 42,92.2 50,92.2 C 58,92.2 66,91.4 72.6,88.6",stroke="#5A5674",w=0.7),
  R(40.6,94.2,18.8,9.4,2,fill=lin(0,94,0,104,(0,"#E4E0EE"),(1,"#9C98AE")),stroke="#6E6A88",sw=0.5),
  A(E(44.4,97.4,1.15,1.15,fill="#FF5A5F"),"twinkle",1,0.7),
  A(E(48.2,97.4,1.15,1.15,fill="#3DDC84"),"twinkle",1,0.7,o=0.5),
  R(51.4,95.8,6,3.4,0.6,fill="#0E0C18"),
  *[A(R(52.2+i*1.3,98.6-h,0.8,h,0.2,fill="theme-light"),"twinkle",1,1.1,o=i*0.25) for i,h in enumerate([1.2,2.2,1.6,2.4])],
  E(44.8,100.8,1.3,1.3,stroke="#5A5674",w=0.6), P("M 44.8,100.8 L 45.6,100",stroke="#5A5674",w=0.5),
  P("M 49,101.6 L 57.6,101.6",stroke="#6E6A88",w=0.7),
  E(24,95.6,3.6,3.6,fill=THEME(23,94.6,4.4),stroke="#FFFFFF",w=0.6),
  P(star(24,95.8,1.9),fill="#FFFFFF"),
  P("M 60.4,104.4 C 66,107.4 72,106.6 76,102.6",stroke="#6E6A88",w=1.8),
  P("M 60.8,103.8 C 66,106.6 71.6,105.8 75.4,102.2",stroke="#FFFFFF66",w=0.6),
],level=26)

# Büyücü cübbesi: lacivert-mor cübbe, dik yaka, altın şerit ve toka, işlemeli ay ve parlayan yıldızlar
wcol=[P("M 30,84.4 L 45.4,84.4 L 39.4,95.6 C 34,94.6 27,93.2 21.4,91.4 Z",fill=lin(22,84,45,96,(0,"#8A6EE0"),(1,"#2A1A6A")),stroke=GOLD(22,84,45,96),w=0.7)]
item("wizard","neck","Büyücü cübbesi","Wizard robe",[
  P(TORSO,fill=rad(42,90,54,(0,"#6E52C8"),(0.55,"#3A2490"),(1,"#160C44"))),
  shoulder_light(),
  P("M 45.4,84.4 L 54.6,84.4 L 56.4,107.6 L 43.6,107.6 Z",fill=lin(0,84,0,108,(0,"#2A1A6A"),(1,"#0E0630"))),
  P("M 45.4,84.4 L 43.6,107.6 M 54.6,84.4 L 56.4,107.6",stroke=GOLD(44,84,56,108),w=1.4),
  *wcol, *mirror(wcol),
  P("M 42,86.6 C 45.4,88.4 54.6,88.4 58,86.6",stroke=GOLD(42,86,58,89),w=0.8),
  E(50,87.6,2.3,2.3,fill=rad(49.2,86.8,2.9,(0,"#FFF6C8"),(0.55,"#E8B83A"),(1,"#8A5A12"))),
  gem(50,87.6,1.1,*SAPPH),
  P("M 27.6,89.8 C 24.6,90.6 23.2,93.2 23.8,95.6 C 24.4,97.8 27,99.2 29.4,98.4 C 27,97.6 25.6,95.4 26.2,93 C 26.6,91.6 27.2,90.6 27.6,89.8 Z",fill=GOLD(23,89,30,99)),
  *[A(P(sparkle(x,y,r),fill="#FFF1B0"),"twinkle",1,0.35,p=[x,y],o=o) for x,y,r,o in [(33.6,101.6,1.8,0),(20.6,103.4,1.4,0.35),(70.4,93.6,1.9,0.15),(78.6,101.4,1.5,0.6),(64.6,104.6,1.3,0.8)]],
  *[E(x,y,0.55,0.55,fill="#FFF1B0AA") for x,y in [(38,95),(74,98.6),(29,105.6),(61,98)]],
],level=28)

order={"coder":0,"hipster":1,"police":2,"marketing":3,"artist":4,"king":5,"techie":6}
# Tipsiz parçalar (tek başına kıyafetler) en sonda, seviyeye göre
items.sort(key=lambda d:(order.get(d["type"] or "",7),d.get("legendary",False),d.get("level",0)))
json.dump(items,open(ROOT / 'assets/outfits.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(items))
