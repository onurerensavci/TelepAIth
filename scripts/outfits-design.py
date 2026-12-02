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
    d["group"]=""
    d["shapes"]=shapes; items.append(d)

# --- BAŞ: kafanın şekline oturan parçalar; ışık için küçük delik (r 3.4) ve ince halka ---
import math, re
def circ(cx,cy,r):
    k=0.5523*r
    return (f" M {cx+r},{cy} C {cx+r},{cy+k} {cx+k},{cy+r} {cx},{cy+r} C {cx-k},{cy+r} {cx-r},{cy+k} {cx-r},{cy}"
            f" C {cx-r},{cy-k} {cx-k},{cy-r} {cx},{cy-r} C {cx+k},{cy-r} {cx+r},{cy-k} {cx+r},{cy} Z")
# Alındaki ışık (50, 22.5) yeşil yuvarlağı r 2.5: baş parçalarını uygulama bu dairede keser (Outfits.ledHole), delik ışığa birebir oturur.
# Işığı örten şapkalarda deliğin hemen dışında ince metal halka (iç kenarı ışığın kenarında)
LED_R=2.5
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
  P("M 25.6,87.6 C 31.6,83.2 41,82.2 50,82.2 C 59,82.2 68.4,83.2 74.4,87.6 C 66.4,91.2 58,92.2 50,92.2 C 42,92.2 33.6,91.2 25.6,87.6 Z",fill=lin(0,82,0,92,(0,"#FFFFFF"),(0.45,"#C9C6D6"),(1,"#6E6A88"))),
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


# ---------- kıyafet yapı taşları (eski koordinatlarda çizilir; en sonda hepsi CLOTH_DY kadar aşağı alınır) ----------
WIDE="M 4,108 C 7,94.6 19,86.4 33,83.6 L 67,83.6 C 81,86.4 93,94.6 96,108 Z"
def fab(c1,c2,c3,cx=42,cy=90,r=52): return rad(cx,cy,r,(0,c1),(0.55,c2),(1,c3))
def vgrad(c1,c2,y1=84,y2=108): return lin(0,y1,0,y2,(0,c1),(1,c2))
def body(fill,sil=None,light=True):
    out=[P(sil or TORSO,fill=fill)]
    if light: out.append(shoulder_light())
    return out
def crew(color,w=2.2,inner="#00000030"):
    return [P("M 32.6,84.4 C 40,89.8 60,89.8 67.4,84.4",stroke=color,w=w),
            P("M 34.4,85.4 C 41,89.6 59,89.6 65.6,85.4",stroke=inner,w=0.6)]
def vneck(fill,edge=None,depth=96,wtop=10):
    out=[P(f"M {50-wtop},84.2 L {50+wtop},84.2 L 50,{depth} Z",fill=fill)]
    if edge: out.append(P(f"M {50-wtop},84.2 L 50,{depth} L {50+wtop},84.2",stroke=edge,w=1.4))
    return out
def shirtcollar(fill,stroke="#00000044"):
    c=[P("M 33,83.8 L 43.4,84.2 L 46.2,93.8 L 39.4,89.6 Z",fill=fill,stroke=stroke,w=0.6)]
    return c+mirror(c)
def lapels(fill,stroke="#00000030",low=103.8):
    l=[P(f"M 33.4,84 L 41.4,84 L 48.6,{low} L 45.2,{low+0.8} L 37.6,95 L 39.8,92.2 L 34.6,90.2 Z",fill=fill,stroke=stroke,w=0.6)]
    return l+mirror(l)
def zipper(color="#8C88AA",top=86.6,x=50):
    return [P(f"M {x},{top} L {x},107.4",stroke=color,w=0.9),R(x-1.2,top+1,2.4,3.6,0.8,fill=SILVER(x-1,top,x+1,top+4))]
def buttons(pts,fill="#F4EFE6",r=0.9,stroke=None):
    return [E(x,y,r,r,fill=fill,stroke=stroke,w=0.4) if stroke else E(x,y,r,r,fill=fill) for x,y in pts]
def pocket(x,y,w,h,fill="#00000022",line="#00000044"):
    return [R(x,y,w,h,1.2,fill=fill),P(f"M {x},{y+2.2} L {x+w},{y+2.2}",stroke=line,w=0.8)]
def stripes_h(ys,color,w,sil=None,pad=1.3): return P(hlines(sil or TORSO,ys,pad=pad),stroke=color,w=w)
def stripes_v(xs,color,w,sil=None,pad=1.3): return P(vlines(sil or TORSO,xs,pad=pad),stroke=color,w=w)
def _inside(poly,x,y):
    c=False
    for (x1,y1),(x2,y2) in zip(poly,poly[1:]+poly[:1]):
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
def grid_in(sil,step,off=(0,0),margin=1.6,stagger=True,y0=85,x0=2):
    poly=_poly(sil); pts=[]
    j=0; y=y0+off[1]
    while y<108:
        x=x0+off[0]+(step/2 if stagger and j%2 else 0)
        while x<98:
            if all(_inside(poly,x+dx,y+dy) for dx,dy in((margin,0),(-margin,0),(0,margin),(0,-margin))): pts.append((round(x,2),round(y,2)))
            x+=step
        y+=step*0.86; j+=1
    return pts
def heart(x,y,s):
    return f"M {x},{y+s*0.9} C {x-s*1.6},{y-s*0.1} {x-s*0.9},{y-s*1.3} {x},{y-s*0.45} C {x+s*0.9},{y-s*1.3} {x+s*1.6},{y-s*0.1} {x},{y+s*0.9} Z"
def bolt(x,y,s):
    return f"M {x+s*0.3},{y-s} L {x-s*0.6},{y+s*0.15} L {x-s*0.05},{y+s*0.15} L {x-s*0.35},{y+s} L {x+s*0.6},{y-s*0.2} L {x+s*0.05},{y-s*0.2} Z"
def smiley(x,y,r,face,ink):
    return [E(x,y,r,r,fill=face,stroke=ink,w=0.5),E(x-r*0.35,y-r*0.25,r*0.12,r*0.2,fill=ink),E(x+r*0.35,y-r*0.25,r*0.12,r*0.2,fill=ink),
            P(f"M {x-r*0.55},{y+r*0.15} C {x-r*0.3},{y+r*0.65} {x+r*0.3},{y+r*0.65} {x+r*0.55},{y+r*0.15}",stroke=ink,w=r*0.16)]
def peace(x,y,r,col,w=0.9):
    return [E(x,y,r,r,stroke=col,w=w),P(f"M {x},{y-r} L {x},{y+r} M {x},{y} L {x-r*0.7},{y+r*0.7} M {x},{y} L {x+r*0.7},{y+r*0.7}",stroke=col,w=w)]
def flower(x,y,r,petal,center):
    out=[]
    for k in range(5):
        a=math.radians(-90+72*k); out.append(E(round(x+math.cos(a)*r*0.62,2),round(y+math.sin(a)*r*0.62,2),r*0.5,r*0.5,fill=petal))
    out.append(E(x,y,r*0.32,r*0.32,fill=center)); return out
def snowflake(x,y,r,col,w=0.6):
    d=""
    for k in range(3):
        a=math.radians(90+60*k); dx,dy=math.cos(a)*r,math.sin(a)*r; d+=f"M {x-dx:.2f},{y-dy:.2f} L {x+dx:.2f},{y+dy:.2f} "
    return P(d.strip(),stroke=col,w=w)
SEG={"0":"abcdef","1":"bc","2":"abged","3":"abgcd","4":"fgbc","5":"afgcd","6":"afgedc","7":"abc","8":"abcdefg","9":"abcdfg"}
def digits(txt,x,y,h,col,w=1.6,gap=None):
    # 7 bölmeli rakamlar (forma numarası); x sol üst, h yükseklik
    ww=h*0.5; gap=gap or h*0.28; d=""
    for i,ch in enumerate(txt):
        X=x+i*(ww+gap); m=y+h/2; segs={"a":(X,y,X+ww,y),"b":(X+ww,y,X+ww,m),"c":(X+ww,m,X+ww,y+h),"d":(X,y+h,X+ww,y+h),"e":(X,m,X,y+h),"f":(X,y,X,m),"g":(X,m,X+ww,m)}
        for s in SEG[ch]:
            a,b,c,e=segs[s]; d+=f"M {a:.2f},{b:.2f} L {c:.2f},{e:.2f} "
    return P(d.strip(),stroke=col,w=w)
def pixheart(x,y,c,col):
    rows=["0110110","1111111","1111111","0111110","0011100","0001000"]
    return [R(round(x+i*c,2),round(y+j*c,2),c,c,0,fill=col) for j,row in enumerate(rows) for i,v in enumerate(row) if v=="1"]
def wing(x,y,s,fill,stroke,flip=False):
    k=-1 if flip else 1
    d=(f"M {x},{y} C {x-k*4*s},{y-6*s} {x-k*12*s},{y-7*s} {x-k*14*s},{y-2*s} C {x-k*11*s},{y-1*s} {x-k*12*s},{y+2*s} {x-k*9*s},{y+3.4*s} "
       f"C {x-k*10*s},{y+5*s} {x-k*6*s},{y+6.4*s} {x},{y+3*s} Z")
    return P(d,fill=fill,stroke=stroke,w=0.6)
def stud(x,y,r=0.9): return E(x,y,r,r,fill=rad(x-r*0.4,y-r*0.4,r*1.6,(0,"#FFFFFF"),(0.5,"#C9C6D6"),(1,"#5A5674")))
def cl(id,tr,en,shapes,level): item(id,"neck",tr,en,shapes,level=level)

# ======================= 50 YENİ KIYAFET (0.30.0) =======================
CL=[]   # (id, tr, en, shapes) sırayla; seviye sırası 2, 3, 4…
def C(id,tr,en,shapes): CL.append((id,tr,en,shapes))
WHITE=lambda: vgrad("#FFFFFF","#DCD6E6")
def band(top=81.8,bot=89,fill=None):
    return P(f"M 30.4,{bot-3.8} C 30.6,{top+0.6} 40,{top} 50,{top} C 60,{top} 69.4,{top+0.6} 69.6,{bot-3.8} L 69.4,{bot} C 61,{bot+2.2} 39,{bot+2.2} 30.6,{bot} Z",fill=fill)
def band_d(top=81.8,bot=89): return f"M 30.4,{bot-3.8} C 30.6,{top+0.6} 40,{top} 50,{top} C 60,{top} 69.4,{top+0.6} 69.6,{bot-3.8} L 69.4,{bot} C 61,{bot+2.2} 39,{bot+2.2} 30.6,{bot} Z"
def hood(fill,shade="#00000026"):
    return [P("M 21,89.4 C 27,83.6 38,82.2 50,82.2 C 62,82.2 73,83.6 79,89.4 C 71,93.8 61,95 50,95 C 39,95 29,93.8 21,89.4 Z",fill=fill),
            P("M 30,88.8 C 36,86.2 43,85.6 50,85.6 C 57,85.6 64,86.2 70,88.8 C 63.6,91.2 57,91.8 50,91.8 C 43,91.8 36.4,91.2 30,88.8 Z",fill=shade)]
def zigzag(sil,y,amp,step,col,w):
    c=_cuts(_poly(sil),True,y)
    if len(c)<2: return P("M 0,0",stroke=col,w=w)
    x=c[0]+1.4; d=f"M {x:.2f},{y}"; up=True
    while x+step<c[-1]-1.4:
        x+=step; d+=f" L {x:.2f},{y-amp if up else y+amp}"; up=not up
    return P(d,stroke=col,w=w)
def star6(x,y,r):
    pts=[]
    for i in range(12):
        a=math.radians(-90+30*i); rr=r if i%2==0 else r*0.55
        pts.append(f"{x+rr*math.cos(a):.2f},{y+rr*math.sin(a):.2f}")
    return "M "+" L ".join(pts)+" Z"

# 1 Basic tişört
C("tee","Basic tişört","Basic tee",[*body(WHITE()),*crew("#E4DFEE"),P(heart(28.6,96.4,1.9),fill="theme")])
# 2 Rock tişörtü
C("rocktee","Rock tişörtü","Rock tee",[*body(fab("#3A3A48","#1E1E28","#0A0A10")),*crew("#2E2E3A"),
  P(bolt(50,98.4,5.8),fill=lin(44,92,56,104,(0,"#FFF06A"),(1,"#F2A10F")),stroke="#0A0A10",w=0.4),
  P("M 43.4,93.2 L 45.6,92.6 M 55.4,102.4 L 57.6,101.6 M 41,101 L 42.6,100.8",stroke="#0A0A10",w=0.7),
  A(P(sparkle(58.6,93.4,1.8),fill="#FFF6C8"),"twinkle",1,0.4,p=[58.6,93.4])])
# 3 Gülen yüz tişörtü
C("smiletee","Gülen yüz tişörtü","Smiley tee",[*body(fab("#FFD0E0","#F59ABC","#B8507A")),*crew("#F7B8CE"),*smiley(50,98.6,5.2,"#FFD84A","#3A2A1A")])
# 4 Batik tişört
C("tiedye","Batik tişört","Tie-dye tee",[*body(rad(50,98,44,(0,"#FF5FA2"),(0.22,"#FFB84A"),(0.42,"#FFF06A"),(0.62,"#5FE0A0"),(0.8,"#4AA8FF"),(1,"#9A6AFF"))),
  P("M 50,98 C 56,92 65,96 61,102.6 C 57,108 42,106.4 40,98 C 38.4,90.6 50,85.6 60.6,87",stroke="#FFFFFF55",w=1.3),
  *crew("#FFFFFF99"),*peace(50,98.2,3.8,"#FFFFFFEE",0.9)])
# 5 Hawaii gömleği
hfl=[(15.6,101.6,2.7,"#FF6A8A"),(26.6,93.4,2.4,"#FFD84A"),(33.6,104.2,2.3,"#FF6A8A"),(66.6,93.8,2.4,"#FF6A8A"),(74,102.4,2.7,"#FFD84A"),(85,100,2.2,"#FF6A8A"),(58.4,106,1.8,"#FFD84A")]
C("hawaii","Hawaii gömleği","Hawaiian shirt",[*body(fab("#3FD0C8","#16A3A0","#0A6A70")),
  *[E(x+2.4,y+1.6,1.4,0.8,fill="#0E8A5A") for x,y,r,c in hfl],
  *[s for x,y,r,c in hfl for s in flower(x,y,r,c,"#FFF6C8")],
  *vneck(vgrad("#FFFFFF","#DDD6E8",84,96),depth=95,wtop=8),*shirtcollar(lin(33,84,46,94,(0,"#6AEAE2"),(1,"#1A8A88"))),
  *buttons([(50,99),(50,103.4)])])
# 6 Polo tişört
C("polo","Polo tişört","Polo shirt",[*body(fab("theme-light","theme","theme-dark")),
  R(48.4,84.6,3.2,9.4,0.8,fill="theme-dark"),*buttons([(50,87.4),(50,91.2)],fill="#FFFFFF"),
  *shirtcollar(lin(33,84,46,94,(0,"theme-light"),(1,"theme")),stroke="#00000040"),
  P("M 35,85 L 42.8,85.3 M 65,85 L 57.2,85.3",stroke="#FFFFFF66",w=0.7),P(star(28.6,95.6,1.7),fill="#FFFFFF")])
# 7 Balıkçı yaka
C("turtleneck","Balıkçı yaka","Turtleneck",[*body(fab("#3A3850","#1E1C2C","#0A0914")),
  band(fill=vgrad("#4A4760","#1A1826",81.8,91)),P(vlines(band_d(),[33.5+2.6*i for i in range(14)],pad=0.8),stroke="#00000044",w=0.7),
  P("M 32,83.6 C 38,82.6 44,82.4 50,82.4",stroke="#FFFFFF2E",w=0.8),
  P("M 40,90 Q 50,101 60,90",stroke=GOLD(40,90,60,100),w=0.5),E(50,95.6,1.4,1.4,fill=rad(49.4,95,1.8,(0,"#FFF6C8"),(0.6,"#E8B83A"),(1,"#8A5A12")))])
# 8 Örgü kazak
def cable(x):
    c=_cuts(_poly(TORSO),False,x); top=(c[0] if c else 86)+1.6; d=f"M {x},{top:.2f}"; y=top; k=1
    while y+2.6<106.6:
        d+=f" C {x+2*k},{y+0.9:.2f} {x+2*k},{y+1.7:.2f} {x},{y+2.6:.2f}"; y+=2.6; k=-k
    return d
cabs=[cable(x) for x in (20,35,65,80)]
C("sweater","Örgü kazak","Cable-knit sweater",[*body(fab("#FFF6E6","#EADBC0","#B8A27A")),
  P(" ".join(cabs),stroke="#B8A27A",w=1.5),P(" ".join(_map_d(c,lambda x,y:(x+0.5,y-0.4)) for c in cabs),stroke="#FFFFFF88",w=0.6),
  P(vlines(TORSO,[27.5,42.5,57.5,72.5],pad=2),stroke="#C9B48A88",w=0.7),*crew("#E2D2B4",w=2.8)])
# 9 Yılbaşı kazağı
xs_tree=[(30.6,96),(43,96),(57,96),(69.4,96)]
C("xmas","Yılbaşı kazağı","Holiday sweater",[*body(fab("#E2475E","#B8202E","#6E0E18")),
  stripes_h([96],"#FFF4F4",5),zigzag(TORSO,93.2,0.9,2,"#2FA35A",0.8),zigzag(TORSO,98.8,0.9,2,"#2FA35A",0.8),
  *[P(f"M {x},{y-2} L {x+1.8},{y+1.4} L {x-1.8},{y+1.4} Z",fill="#2FA35A") for x,y in xs_tree],
  *[snowflake(x,y,1.7,"#FFFFFF") for x,y in [(20.4,102.6),(79.6,102.6),(36,105),(64,105),(50,104)]],
  *crew("#2FA35A",w=2.6),A(P(sparkle(50,91.4,1.5),fill="#FFF6C8"),"twinkle",1,0.4,p=[50,91.4])])
# 10 Hırka
C("cardigan","Hırka","Cardigan",[*body(fab("#F2C14E","#D9A12A","#8A5A12")),
  *vneck(WHITE(),depth=106,wtop=9.4),P("M 40.6,84.2 L 49,107.4 M 59.4,84.2 L 51,107.4",stroke="#B8861E",w=2.2),
  *buttons([(45.6,94.6),(46.8,98.6),(48,102.6)],fill="#6E4A1A",r=0.95),
  P(vlines(TORSO,[18,26,34,66,74,82],pad=2),stroke="#B8861E66",w=0.7),*pocket(19,100,9,6.4,fill="#00000018"),*pocket(72,100,9,6.4,fill="#00000018")])
# 11 Kolej ceketi
rag=[P("M 6,107.5 C 9,95 20,87 33,84.2 L 36.6,84.2 C 28,90.4 22.4,98.4 21.4,107.5 Z",fill=vgrad("#FFF6E6","#DCCDB0"))]
C("varsity","Kolej ceketi","Varsity jacket",[*body(fab("theme-light","theme","theme-dark")),*rag,*mirror(rag),
  P("M 32.6,84.6 C 40,90 60,90 67.4,84.6",stroke="#1A1826",w=2.8),P("M 33.4,86.2 C 40.4,90.8 59.6,90.8 66.6,86.2",stroke="#FFF6E6",w=0.6),
  *[stud(50,y,1) for y in (93.4,98.4,103.4)],
  P("M 24,93 L 34,93 L 34,95.6 L 30.4,95.6 L 30.4,104 L 27.6,104 L 27.6,95.6 L 24,95.6 Z",fill="#FFF6E6",stroke="theme-dark",w=0.8),
  P(star(70.6,96.4,2),fill="#FFF6E6")])
# 12 Bomber ceket
C("bomber","Bomber ceket","Bomber jacket",[*body(fab("#8A9A5A","#55632E","#2A3214")),
  P("M 30.6,85.2 C 38,90.6 62,90.6 69.4,85.2",stroke="#1E2410",w=3),P("M 44,87.4 L 50,89.2 L 56,87.4",stroke="#F07A2A",w=0.8),
  *zipper(top=88.6),R(13.6,94,6,8.6,1.2,fill="#00000030"),P("M 14.6,95.6 L 18.6,95.6",stroke="#C9C6D6",w=0.6),
  E(69,96.6,3.2,3.2,fill=THEME(68,95.6,4)),P(star(69,96.8,1.9),fill="#FFFFFF")])
# 13 Kot ceket
dp=[R(21.4,95.4,10,7.4,1.2,fill="#00000022"),P("M 21,95 L 31.8,95 L 31.4,98.4 L 26.4,99.6 L 21.4,98.4 Z",fill=lin(21,95,32,100,(0,"#7AAAE8"),(1,"#3A6AB0"))),E(26.4,98.2,0.8,0.8,fill="#C88A4A")]
C("denim","Kot ceket","Denim jacket",[*body(fab("#6A9AD8","#3A6AB0","#1A3A70")),
  P("M 11.6,98.4 C 24,94 40,93.6 47,94.6 M 53,94.6 C 60,93.6 76,94 88.4,98.4",stroke="#F2C14E99",w=0.5),
  *dp,*mirror(dp),P("M 50,88 L 50,107.4",stroke="#1A3A70",w=1),*buttons([(50,92),(50,97),(50,102)],fill="#C88A4A"),
  *shirtcollar(lin(33,84,46,94,(0,"#8ABAF0"),(1,"#3A6AB0")),stroke="#1A3A7088")])
# 14 Deri ceket
llap=[P("M 33,83.8 L 42,84 L 44.4,92 L 38.4,97.6 L 30.6,90 Z",fill=lin(30,84,44,98,(0,"#4A4A56"),(1,"#121216")),stroke="#FFFFFF2A",w=0.6)]
C("leather","Deri ceket","Leather jacket",[*body(fab("#4A4A56","#22222A","#0A0A0E")),P("M 11,103 C 14,95.6 21,90 29.6,87.4",stroke="#FFFFFF44",w=1.6),
  *llap,*mirror(llap),P("M 56,88 L 46.6,107.4",stroke="#C9C6D6",w=1),R(53.4,90,2.4,3.6,0.8,fill=SILVER(53,90,56,94)),
  P("M 62,96 L 74,94.4",stroke=SILVER(62,94,74,96),w=0.9),*[stud(x,y,0.75) for x,y in [(34.6,88.6),(37.2,92.4),(65.4,88.6),(62.8,92.4)]]])
# 15 Şişme mont
C("puffer","Şişme mont","Puffer jacket",[P(WIDE,fill=fab("theme-light","theme","theme-dark")),
  stripes_h([90.6,95.6,100.6,105.6],"#00000038",0.9,sil=WIDE),stripes_h([88.4,93.2,98.2,103.2],"#FFFFFF33",2.4,sil=WIDE),
  band(fill=vgrad("theme","theme-dark",81.8,91)),P("M 32,83.6 C 38,82.6 44,82.4 50,82.4",stroke="#FFFFFF44",w=0.8),*zipper(top=90.4)])
# 16 Rüzgârlık
C("windbreaker","Rüzgârlık","Windbreaker",[*body(fab("#9A7AF0","#6A48C8","#3A2290")),
  P("M 6,107.5 C 9,95 20,87 33,84.2 L 46,84.2 L 22.4,107.5 Z",fill=lin(10,90,40,107,(0,"#4AE6D6"),(1,"#12908A"))),
  P("M 94,107.5 C 91,95 80,87 67,84.2 L 62,88.4 L 77.6,107.5 Z",fill=lin(60,88,94,107,(0,"#FFE46B"),(1,"#E0A526"))),
  P("M 46,84.2 L 22.4,107.5 M 62,88.4 L 77.6,107.5",stroke="#FFFFFF",w=0.8),band(top=82.2,bot=88.4,fill=vgrad("#6A48C8","#3A2290",82,90)),
  *zipper(top=88.6),E(45.6,90.6,0.8,1.3,fill="#1A1826"),E(54.4,90.6,0.8,1.3,fill="#1A1826")])
# 17 Yağmurluk
C("raincoat","Yağmurluk","Raincoat",[*body(fab("#FFE46B","#F7C21A","#B8860A")),*hood(lin(0,82,0,95,(0,"#F7C21A"),(1,"#B8860A"))),
  P("M 50.4,92 L 48.6,107.4",stroke="#B8860A",w=1),
  *[R(43.6,y,3.2,1.4,0.6,fill="#7A4A1E") for y in (96,101)],*[P(f"M 46.8,{y+0.7} L 51,{y+0.7}",stroke="#3A2A1A",w=0.5) for y in (96,101)],
  P("M 14,100 C 17,94 22,90.6 27,89",stroke="#FFFFFF77",w=1.4),
  *[A(E(x,y,0.7,1,fill="#BFE0FF"),"rise",-6,0.6,o=o) for x,y,o in [(30,96,0),(66,95,0.4),(74,100,0.7)]]])
# 18 Dedektif trençkotu
ep2=[P("M 13.4,95 L 24.6,89.6 L 26.4,92 L 15.4,97.8 Z",fill="#B89A6A"),E(24.4,91,0.8,0.8,fill="#5A3E1E")]
C("trench","Dedektif trençkotu","Detective trench coat",[*body(fab("#E8D2AA","#C2A272","#7A5E36")),
  *vneck(WHITE(),depth=99,wtop=7.4),P("M 48.6,88 L 51.4,88 L 52.6,98 L 50,100.4 L 47.4,98 Z",fill="#5A3E1E"),
  *lapels(lin(33,84,48,105,(0,"#F0DCB6"),(1,"#A88A5A")),low=100),*ep2,*mirror(ep2),
  *buttons([(41.6,99.4),(41.6,104.4),(58.4,99.4),(58.4,104.4)],fill="#5A3E1E",r=1)])
# 19 Salopet
strap=[P("M 36,93 L 26.6,85.8 L 31.2,85.2 L 39.6,92.4 Z",fill=lin(26,85,40,93,(0,"#5A8AD0"),(1,"#2A4A8A")))]
C("overalls","Salopet","Overalls",[*body(WHITE()),stripes_h([88,91.6,95.2,98.8,102.4,106],"#E5484D",1.5),*crew("#E4DFEE"),
  P("M 35,92.4 L 65,92.4 L 66.6,107.5 L 33.4,107.5 Z",fill=fab("#6A9AD8","#3A6AB0","#1A3A70",50,96,26)),*strap,*mirror(strap),
  R(35.8,92.4,3.2,2.6,0.6,fill=GOLD(35,92,39,95)),R(61,92.4,3.2,2.6,0.6,fill=GOLD(61,92,64,95)),
  R(44,96.4,12,7,1.2,fill="#00000022"),P("M 44.4,97.6 L 55.6,97.6",stroke="#F2C14E99",w=0.5)])
# 20 Oyuncu kapüşonlusu
RGB=lin(20,0,80,0,(0,"#FF4A6A"),(0.25,"#FFD84A"),(0.5,"#4AE6A0"),(0.75,"#4AA8FF"),(1,"#B06AFF"))
C("gamer","Oyuncu kapüşonlusu","Gamer hoodie",[*body(fab("#3A3850","#1E1C2C","#0A0914")),*hood(lin(0,82,0,95,(0,"#2E2C3E"),(1,"#121119"))),
  A(P("M 21,89.4 C 27,83.6 38,82.2 50,82.2 C 62,82.2 73,83.6 79,89.4",stroke=RGB,w=0.9),"twinkle",1,0.5),
  P("M 21,89.4 C 27,83.6 38,82.2 50,82.2 C 62,82.2 73,83.6 79,89.4",stroke=RGB,w=0.5),
  *pixheart(23.4,95,1.1,"#FF4A6A"),P("M 45.2,91.6 L 44.4,101 M 54.8,91.6 L 55.6,101",stroke=RGB,w=1)])
# 21 Futbol forması
C("soccer","Futbol forması","Soccer jersey",[*body(fab("theme-light","theme","theme-dark")),
  P("M 9.6,104.6 C 12,96.4 18.6,90.6 26.4,87.6 M 90.4,104.6 C 88,96.4 81.4,90.6 73.6,87.6",stroke="#FFFFFF",w=1.4),
  *vneck("theme-dark","#FFFFFF",depth=91,wtop=7),digits("10",44.3,94,9,"#FFFFFF",w=1.9),
  P("M 22.6,93 L 28.4,93 L 28.4,96 C 28.4,98.4 26.6,99.6 25.5,100.2 C 24.4,99.6 22.6,98.4 22.6,96 Z",fill="#FFFFFF",stroke="theme-dark",w=0.4)])
# 22 Basketbol forması
C("basket","Basketbol forması","Basketball jersey",[*body(fab("#F05A5A","#C8202E","#6E0E18")),
  P("M 30,84.6 C 36,94.6 64,94.6 70,84.6",stroke="#FFFFFF",w=2.6),P("M 13.4,98 C 18.6,92.6 24.6,88.6 30,85.4 M 86.6,98 C 81.4,92.6 75.4,88.6 70,85.4",stroke="#FFFFFF",w=2.2),
  digits("23",44.3,95.4,9,"#FFFFFF",w=2),P("M 16,107.4 L 22,99 M 84,107.4 L 78,99",stroke="#FFD84A",w=1.4)])
# 23 Denizci üstü
sail=[P("M 31,84 L 41.4,84 L 50,99.6 L 47.6,101.4 L 30,91.6 Z",fill=vgrad("#2A4A9A","#16285A",84,101)),P("M 32.4,86.4 L 46.8,98.8",stroke="#FFFFFF",w=0.6),P("M 31.4,89.4 L 45.4,100.4",stroke="#FFFFFF",w=0.6)]
C("sailor","Denizci üstü","Sailor top",[*body(WHITE()),*sail,*mirror(sail),
  P("M 49.2,101.4 L 46.6,106.6 L 48.8,106.8 L 50,102.6 Z M 50.8,101.4 L 53.4,106.6 L 51.2,106.8 L 50,102.6 Z",fill="#E5484D"),
  E(50,100.8,2.2,1.6,fill=rad(49.4,100.2,2.6,(0,"#FF8A8A"),(1,"#B8202E"))),
  P("M 25.6,96 L 25.6,101.6 M 23.2,97.4 L 28,97.4 M 22.8,100 C 23.6,102.4 27.6,102.4 28.4,100",stroke="#2A4A9A",w=0.8)])
# 24 Panço
PON="M 0,108 C 6,98 18,88 33,84 L 67,84 C 82,88 94,98 100,108 Z"
C("poncho","Panço","Poncho",[P(PON,fill=fab("#E2475E","#C8323A","#7A1018")),
  stripes_h([91.4],"#FFD84A",2.2,sil=PON),stripes_h([94.4],"#2FA35A",1.2,sil=PON),zigzag(PON,98,1.2,2.2,"#FFFFFF",0.9),
  stripes_h([101.8],"#2FC8D0",2.2,sil=PON),stripes_h([104.8],"#FFD84A",1.2,sil=PON),
  P("M 34,84.4 C 40,88.6 60,88.6 66,84.4",stroke="#5A0C14",w=1.6)])
# 25 Kimono
kfl=[(18.6,101.4),(25.6,94.6),(31.4,104.6),(70.4,98),(78,103.6),(83.4,97.2),(66,105.6)]
C("kimono","Kimono","Kimono",[*body(fab("#4A5AB0","#22307A","#101A44")),
  *[s for i,(x,y) in enumerate(kfl) for s in flower(x,y,1.6,"#FFB0C8" if i%2==0 else "#FFFFFF","#FFD84A")],
  P("M 55,84 L 62,84 L 50.6,99.4 L 46.8,94.2 Z",fill="#F4F1FA"),P("M 38,84 L 45,84 L 60.4,107.5 L 53.4,107.5 Z",fill=lin(38,84,61,108,(0,"#F07A86"),(1,"#B8202E"))),
  P("M 45,84 L 60.4,107.5",stroke="#FFFFFF66",w=0.5)])
# 26 Yarış tulumu
C("racer","Yarış tulumu","Racing suit",[*body(fab("#F05A5A","#C8202E","#6E0E18")),stripes_v([44.6,55.4],"#FFFFFF",2.2),
  band(top=82.4,bot=87.6,fill=WHITE()),*zipper(top=88.4),R(19.4,93,10,4,1.2,fill="#FFD84A"),R(67.6,92.6,11,3.4,1.2,fill="#3E8BFF"),
  R(64.6,98.4,8,3,1,fill="#FFFFFF"),*[R(20+i*1.6,99.6+j*1.6,1.6,1.6,0,fill="#1A1826" if (i+j)%2==0 else "#FFFFFF") for i in range(5) for j in range(2)]])
# 27 Aşçı ceketi
C("chef","Aşçı ceketi","Chef jacket",[*body(WHITE()),P("M 58,86.6 C 60,92 60,100 58.4,107.4",stroke="#C9C4D8",w=0.9),
  band(top=82.6,bot=87.6,fill=vgrad("#FFFFFF","#E6E2EE",82,90)),
  *buttons([(42,93),(42,98.6),(42,104.2),(64,93),(64,98.6),(64,104.2)],fill="#2A2838",r=1.1),
  E(50,88.8,2.6,1.9,fill=rad(49.4,88.2,3,(0,"#FF8A8A"),(1,"#B8202E"))),P("M 49,90.2 L 47.4,94 L 49.6,93.8 Z M 51,90.2 L 52.6,94 L 50.4,93.8 Z",fill="#B8202E"),
  R(25,92.6,1.3,4.8,0.5,fill="#3E8BFF")])
# 28 Doktor önlüğü
C("doctor","Doktor önlüğü","Doctor's coat",[*body(WHITE()),*vneck(vgrad("#4AC8B8","#1A8A7A",84,100),depth=100,wtop=9),
  *lapels(lin(33,84,48,105,(0,"#FFFFFF"),(1,"#CFC8DC"))),
  P("M 38.4,85.4 C 30,92 31.6,100.6 40,102.4 C 46,103.6 48.4,100.4 48.4,97.4",stroke="#3A3850",w=1.3),P("M 61.6,85.4 C 66,90 64.4,96 58.6,98",stroke="#3A3850",w=1.3),
  E(48.4,96.6,1.9,1.9,fill=SILVER(46.6,94.8,50.2,98.4)),*pocket(64,97.6,9,7,fill="#00000014"),
  R(65.4,95,1,3.4,0.4,fill="#3E8BFF"),R(67.2,95.4,1,3,0.4,fill="#E5484D"),R(21.6,95.4,8,3,0.8,fill="theme")])
# 29 İtfaiyeci ceketi
C("firefighter","İtfaiyeci ceketi","Firefighter coat",[*body(fab("#6A6052","#3E362C","#1A1612")),
  stripes_h([100.6],"#FFE46B",3.2),stripes_h([100.6],"#E4E0EE",1.1),P("M 42.6,88.4 L 42.6,107.4 M 57.4,88.4 L 57.4,107.4",stroke="#FFE46B",w=3),
  P("M 42.6,88.4 L 42.6,107.4 M 57.4,88.4 L 57.4,107.4",stroke="#E4E0EE",w=1.1),band(top=82.2,bot=88.6,fill=vgrad("#4A4238","#1A1612",82,90)),
  *[R(48,y,4,1.6,0.5,fill="#121119") for y in (92.4,97.4,102.4)]])
# 30 İnşaat yeleği
vest=[P("M 6,107.5 C 9,95 20,87 33,84.2 L 40.4,84.2 L 46,107.5 Z",fill=lin(10,86,46,107,(0,"#FFA24A"),(1,"#E0601A")))]
VESTD="M 6,107.5 C 9,95 20,87 33,84.2 L 40.4,84.2 L 46,107.5 Z"
C("hivis","İnşaat yeleği","Hi-vis vest",[*body(fab("#9C98AE","#6E6A88","#3A3850")),*crew("#5A5674"),*vest,*mirror(vest),
  P(hlines(VESTD,[98.6,103.6],pad=1),stroke="#E4E0EE",w=1.8),P(_map_d(hlines(VESTD,[98.6,103.6],pad=1),lambda x,y:(100-x,y)),stroke="#E4E0EE",w=1.8),
  R(27.6,92.4,1.1,4.4,0.4,fill="#FFD84A")])
# 31 Pilot üniforması
pe=[P("M 12.6,95.4 L 24.6,89.2 L 27.2,92.6 L 15.4,99.2 Z",fill="#1A1826"),
    *[P(f"M {14.4+i*2.6},{96.6-i*1.35} L {15.6+i*2.6},{98.4-i*1.35}",stroke=GOLD(14,90,27,99),w=0.8) for i in range(4)]]
pw=[P("M 28.6,92.4 C 26,91.4 22.6,91.4 20.4,92.6 C 22.6,92.8 25,93.4 26.6,94.2 C 25,94 23.4,94.2 22.4,94.8 C 24.6,95 27,95.2 28.6,94.4 Z",fill=GOLD(20,91,29,95))]
C("pilot","Pilot üniforması","Pilot uniform",[*body(WHITE()),*pe,*mirror(pe),
  P("M 47.6,88.4 L 52.4,88.4 L 54.2,102.8 L 50,106.8 L 45.8,102.8 Z",fill=lin(0,88,0,107,(0,"#2E2E3A"),(1,"#08080C"))),P("M 46.6,84.4 L 53.4,84.4 L 52.4,88.8 L 47.6,88.8 Z",fill="#14141C"),
  *shirtcollar(WHITE(),stroke="#9C98AE"),*[_map_shape(s,lambda x,y:(x+2,y)) for s in pw],E(30.6,93.4,1.1,1.1,fill=GOLD(29.6,92.4,31.6,94.4)),
  *pocket(22,96.4,9,6,fill="#00000010"),*pocket(69,96.4,9,6,fill="#00000010")])
# 32 Kaptan üniforması
anchor="M 27,93.4 L 27,100.6 M 25,94.8 L 29,94.8 M 24.2,98.4 C 24.6,100.6 26,101.4 27,101.4 C 28,101.4 29.4,100.6 29.8,98.4"
C("captain","Kaptan üniforması","Captain's uniform",[*body(fab("#3A5AA8","#1A2A60","#0A1230")),
  *vneck(WHITE(),depth=97,wtop=7),P("M 48.6,88 L 51.4,88 L 52.4,96 L 50,98 L 47.6,96 Z",fill="#14141C"),
  *lapels(lin(33,84,48,105,(0,"#4A6BC0"),(1,"#101A40")),low=98),*buttons([(40,98.4),(40,103.4),(60,98.4),(60,103.4)],fill=GOLD(39,97,61,104),r=1.1),
  P(anchor,stroke=GOLD(24,93,30,102),w=0.9),E(27,92.6,0.9,0.9,stroke=GOLD(26,91,28,94),w=0.6),
  P("M 12.6,95.4 L 24.6,89.2 L 27.2,92.6 L 15.4,99.2 Z M 87.4,95.4 L 75.4,89.2 L 72.8,92.6 L 84.6,99.2 Z",fill="#0A1230",stroke=GOLD(12,89,88,99),w=0.6)])
# 33 Tamirci tulumu
C("mechanic","Tamirci tulumu","Mechanic coveralls",[*body(fab("#8A9AB8","#56668A","#2A3450")),*shirtcollar(lin(33,84,46,94,(0,"#9AAACA"),(1,"#56668A"))),
  *zipper(top=88),E(27.4,96,4.6,2.3,fill="#FFFFFF",stroke="#E5484D",w=0.7),P("M 24.6,96 L 30.2,96",stroke="#3A3850",w=0.6),
  *pocket(63,97,10,8,fill="#00000022"),P("M 67,97.2 L 69,90.6",stroke=SILVER(66,90,70,97),w=1.3),E(69.2,90,1.6,1.6,fill=SILVER(67.6,88.4,70.8,91.6)),E(69.6,89.4,0.7,0.7,fill="#56668A"),
  P(blob(36,104,1.8,5),fill="#1A182666"),P(blob(76,104.6,1.3,9),fill="#1A182655")])
# 34 Barista önlüğü
cup=[R(46.4,97.4,7.2,5.4,1.6,fill="#FFFFFF"),E(54.4,99.6,1.4,1.4,stroke="#FFFFFF",w=0.8),
     A(P("M 48.4,96 C 47.6,95 49.2,94.4 48.4,93.4 M 51.6,96 C 50.8,95 52.4,94.4 51.6,93.4",stroke="#FFFFFFAA",w=0.6),"rise",2,0.5)]
C("barista","Barista önlüğü","Barista apron",[*body(fab("#3A3850","#1E1C2C","#0A0914")),*crew("#2E2C3E"),
  P("M 34,90.4 L 66,90.4 L 68,107.5 L 32,107.5 Z",fill=fab("#B07848","#7A4E28","#4A2A10",48,96,24)),
  P("M 35,90.8 C 36,86 40,84.8 44,84.6 M 65,90.8 C 64,86 60,84.8 56,84.6",stroke="#5E3A1C",w=1.6),
  *[stud(x,91.6,0.8) for x in (35.6,64.4)],R(44,95.4,12,9,1.4,fill="#00000026"),*cup])
# 35 Kovboy yeleği
cv=[P("M 6,107.5 C 9,95 20,87 33,84.2 L 41,84.2 L 45,107.5 Z",fill=fab("#A8784A","#7A4E28","#3A2210",24,96,30))]
C("cowboy","Kovboy yeleği","Cowboy vest",[*body(fab("#6A8AD0","#3A5AA8","#1A2A60")),stripes_v([46,50,54],"#FFFFFF44",0.8),*cv,*mirror(cv),
  P("M 36.6,84.2 L 63.4,84.2 L 50,95.4 Z",fill=lin(36,84,64,95,(0,"#F05A5A"),(1,"#9A1420"))),*[E(x,y,0.45,0.45,fill="#FFFFFF") for x,y in [(42,86),(47,88.6),(53,88.6),(58,86),(50,92)]],
  P(star6(24,97.4,3.6),fill=GOLD(20,93,28,101),stroke="#9A6516",w=0.4),*[E(round(24+3.6*math.cos(math.radians(-90+60*i)),2),round(97.4+3.6*math.sin(math.radians(-90+60*i)),2),0.5,0.5,fill="#FFF1A8") for i in range(6)]])
# 36 Mezuniyet cübbesi
stole=[P("M 35,84.2 L 41.4,84.2 L 44,107.5 L 37.6,107.5 Z",fill=fab("theme-light","theme","theme-dark",40,92,20)),P("M 35.4,85 L 38,107.4",stroke=GOLD(35,85,38,107),w=0.6)]
C("graduate","Mezuniyet cübbesi","Graduation gown",[*body(fab("#3A3850","#1A1826","#08070E")),stripes_v([22,30,70,78],"#FFFFFF14",0.8),
  *stole,*mirror(stole),P("M 50,86 L 50,107.4",stroke="#00000066",w=0.8),
  E(28.6,98.6,2,2,fill=GOLD(26.6,96.6,30.6,100.6)),P("M 28.6,96.6 L 27.6,93.6 M 28.6,96.6 L 29.6,93.6",stroke="theme",w=0.7)])
# 37 Smokin
bow="M 50,87 L 45,84.8 L 45,89.6 Z M 50,87 L 55,84.8 L 55,89.6 Z"
C("tuxedo","Smokin","Tuxedo",[*body(fab("#3A3850","#1A1826","#08070E")),*vneck(WHITE(),depth=104,wtop=9),
  P("M 47.6,90 L 47,103 M 52.4,90 L 53,103",stroke="#00000018",w=0.6),*[E(50,y,0.55,0.55,fill="#1A1826") for y in (93,97,101)],
  *lapels(lin(33,84,48,105,(0,"#5A5674"),(1,"#0A0910")),stroke="#FFFFFF22"),P(bow,fill="#121119"),E(50,87.2,1.1,1.1,fill="#2A2838"),
  P("M 24.4,97.6 L 26.2,94.4 L 28.2,96.4 L 30.2,93.8 L 31.8,97.2 Z",fill="#FFFFFF")])
# 38 Okul üniforması
C("school","Okul üniforması","School uniform",[*body(fab("#3A4A8A","#1E2A5A","#0A1230")),*vneck(WHITE(),depth=100,wtop=8),
  P("M 48.4,88.2 L 51.6,88.2 L 52.6,99.6 L 50,102.4 L 47.4,99.6 Z",fill=lin(0,88,0,102,(0,"#C8323A"),(1,"#7A1018"))),
  P("M 47.8,91.8 L 52,90 M 47.6,95.4 L 52.4,93.4 M 47.6,99 L 52.6,97",stroke="#1E2A5A",w=0.7),P("M 47.6,84.6 L 52.4,84.6 L 51.6,88.4 L 48.4,88.4 Z",fill="#7A1018"),
  *lapels(lin(33,84,48,105,(0,"#4A5A9A"),(1,"#101A40")),low=101),
  P("M 25.4,94 L 31.4,94 L 31.4,97 C 31.4,99.4 29.6,100.6 28.4,101.2 C 27.2,100.6 25.4,99.4 25.4,97 Z",fill=GOLD(25,94,32,101),stroke="#9A6516",w=0.4),P(star(28.4,97,1.2),fill="#1E2A5A")])
# 39 Şövalye zırhı
METALF=lambda x1,y1,x2,y2: lin(x1,y1,x2,y2,(0,"#FFFFFF"),(0.4,"#C9C6D6"),(1,"#5A5674"))
paul=[P("M 5.6,104.6 C 7.6,94 15.6,88 28,86.2 C 30.4,90.4 28.4,96.6 22,100.2 C 16,103.4 10,104.4 5.6,104.6 Z",fill=METALF(6,86,30,105),stroke="#3A3850",w=0.6),
      P("M 9,101.4 C 14,99.6 20,96.6 24,92",stroke="#FFFFFF88",w=0.7),stud(12,100.6,0.7),stud(19,97.6,0.7),stud(24.6,92.6,0.7)]
C("knight","Şövalye zırhı","Knight armor",[*body(fab("#C9C6D6","#8C88AA","#4A4760"),light=False),
  stripes_h([86+1.7*i for i in range(13)],"#3A385066",0.5),stripes_v([4+1.7*i for i in range(55)],"#3A385044",0.4),
  P("M 33,88.4 C 40,86.4 60,86.4 67,88.4 L 64.6,107.5 L 35.4,107.5 Z",fill=METALF(34,86,66,107),stroke="#3A3850",w=0.6),
  P("M 50,88 L 50,107.4",stroke="#FFFFFF99",w=0.8),*paul,*mirror(paul),band(top=82.2,bot=88,fill=METALF(30,82,70,90)),
  P("M 46,94 L 54,94 L 54,98 C 54,101 51.6,102.6 50,103.2 C 48.4,102.6 46,101 46,98 Z",fill="#C8323A",stroke=GOLD(46,94,54,103),w=0.6),
  P("M 46.6,98.6 L 50,96 L 53.4,98.6",stroke=GOLD(46,96,54,99),w=0.8)])
# 40 Samuray zırhı
SODE="M 5.6,105.4 C 7.6,94.6 15.6,88.4 28.4,86.4 C 30.6,91 29.4,97.6 23,101.4 C 17,104.6 10.6,105.4 5.6,105.4 Z"
sode=[P(SODE,fill=lin(6,86,30,106,(0,"#3A3040"),(1,"#0E0A12")),stroke="#E8B83A",w=0.6),
      P(hlines(SODE,[90.4,93.6,96.8,100,103.2],pad=0.6),stroke="#C8323A",w=0.7)]
C("samurai","Samuray zırhı","Samurai armor",[*body(fab("#D8404E","#9A1420","#3A060C"),light=False),
  stripes_h([89.4+3.6*i for i in range(5)],"#1A1218",2.4),stripes_h([91.2+3.6*i for i in range(5)],"#E8B83A",0.5),
  *sode,*mirror(sode),band(top=82.4,bot=88.2,fill=vgrad("#2A2030","#0E0A12",82,90)),
  E(50,96,3.4,3.4,fill=GOLD(46.6,92.6,53.4,99.4)),*flower(50,96,2.6,"#9A1420","#E8B83A")])
# 41 Ninja kıyafeti
nlap=[P("M 33,84 L 41,84 L 54,107.5 L 47,107.5 Z",fill=vgrad("#3A3E5A","#161A2E"),stroke="#5A5E7A",w=0.5)]
C("ninja","Ninja kıyafeti","Ninja outfit",[*body(fab("#2E3250","#161A2E","#080A14")),
  P("M 41,84 L 59,84 L 50,97 Z",fill="#2A2A36"),P(vlines("M 41,84 L 59,84 L 50,97 Z",[43,45,47,49,51,53,55,57],pad=0.4),stroke="#4A4A5A",w=0.4),
  P(hlines("M 41,84 L 59,84 L 50,97 Z",[86,88,90,92,94],pad=0.4),stroke="#4A4A5A",w=0.4),
  *nlap,P("M 59,84 L 67,84 L 53,107.5 L 46,107.5 Z",fill=vgrad("#3A3E5A","#161A2E"),stroke="#5A5E7A",w=0.5),
  P("M 70,96.6 L 70.8,98.2 L 72.4,99 L 70.8,99.8 L 70,101.4 L 69.2,99.8 L 67.6,99 L 69.2,98.2 Z",fill=SILVER(67,96,73,102))])
# 42 Vampir pelerini
vcol=[P("M 36.4,84.4 L 30.4,86.2 L 19.4,80.6 L 22.4,76.8 L 32,81.6 Z",fill=lin(19,77,36,86,(0,"#E2303E"),(1,"#5A0810")),stroke="#1A0A0E",w=0.6)]
C("vampire","Vampir pelerini","Vampire cape",[A(P("M -5,110 C -1,96 12,86.4 30,83.4 L 70,83.4 C 88,86.4 101,96 105,110 Z",fill=fab("#3A3040","#16101A","#060408",50,90,58)),"sway",1.4,0.3,p=[50,84]),
  P("M 15,108 C 17.6,96 26,88.4 36,85.6 L 64,85.6 C 74,88.4 82.4,96 85,108 Z",fill=fab("#3A3850","#1A1826","#08070E",44,92,40)),
  *vneck(lin(0,84,0,100,(0,"#C8202E"),(1,"#5A0810")),depth=100,wtop=8),*vcol,*mirror(vcol),
  P("M 40,86.6 C 44,89 56,89 60,86.6",stroke=GOLD(40,86,60,89),w=0.6),E(50,89.4,2.2,2.2,fill=GOLD(47.8,87.2,52.2,91.6)),gem(50,89.4,1.2,*RUBY)])
# 43 Korsan ceketi
skull=[E(28,94.6,2.2,2,fill="#FFFFFF"),R(26.8,95.8,2.4,1.6,0.4,fill="#FFFFFF"),E(27.2,94.6,0.55,0.6,fill="#1A1826"),E(28.8,94.6,0.55,0.6,fill="#1A1826"),
       P("M 24.6,97.6 L 31.4,100.8 M 31.4,97.6 L 24.6,100.8",stroke="#FFFFFF",w=0.8)]
C("pirate","Korsan ceketi","Pirate coat",[*body(fab("#D8404E","#8E1424","#4A0A12")),P("M 42,84.2 L 44,107.4 M 58,84.2 L 56,107.4",stroke=GOLD(42,84,58,108),w=1.6),
  P("M 42,84.2 L 58,84.2 L 56,107.4 L 44,107.4 Z",fill="#2A1A10"),
  *[E(50,y,rx,1.7,fill=vgrad("#FFFFFF","#DCD6E6",y-1.7,y+1.7),stroke="#B4AECB",w=0.4) for y,rx in [(87.6,4.4),(90.6,3.9),(93.4,3.4),(96,2.8)]],
  *buttons([(39.6,96),(39.4,101),(60.4,96),(60.6,101)],fill=GOLD(39,95,61,102),r=1.1),*skull])
# 44 Melek cübbesi
C("angel","Melek cübbesi","Angel robe",[wing(9,90,0.9,"#FFFFFF","#BFD4F0"),wing(91,90,0.9,"#FFFFFF","#BFD4F0",flip=True),
  P("M 6.4,92.4 C 3,91 0,91.6 -2,93 M 93.6,92.4 C 97,91 100,91.6 102,93",stroke="#D8E4F8",w=0.6),
  *body(vgrad("#FFFFFF","#E2DCF0")),P("M 32.6,84.4 C 40,89.8 60,89.8 67.4,84.4",stroke=GOLD(32,84,68,90),w=1.6),
  P("M 50,90 L 50,107.4",stroke="#DCD6EE",w=0.8),
  *[A(P(sparkle(x,y,r),fill="#FFF1B0"),"twinkle",1,0.35,p=[x,y],o=o) for x,y,r,o in [(30,98,1.6,0),(70,96,1.8,0.4),(62,104,1.3,0.7)]]])
# 45 Arı kostümü
C("bee","Arı kostümü","Bee costume",[A(wing(10,90,0.85,"#D8ECFF99","#9CC4F0"),"sway",6,1.2,p=[10,90]),A(wing(90,90,0.85,"#D8ECFF99","#9CC4F0",flip=True),"sway",6,1.2,p=[90,90],o=0.5),
  *body(fab("#FFE46B","#F7C21A","#B8860A")),stripes_h([92.4,99,105.4],"#1A1826",3.4),
  *[E(round(50+18*math.cos(math.radians(a)),2),round(84.6+6*math.sin(math.radians(a)),2),2.2,2.2,fill=rad(49,84,4,(0,"#FFFFFF"),(1,"#E6DFC8"))) for a in range(0,181,20)]])
# 46 Dinozor tulumu
spk=[P(f"M {x1},{y1} L {tx},{ty} L {x2},{y2} Z",fill=lin(tx,ty,x1,y1,(0,"#FFC24A"),(1,"#F07A1A"))) for x1,y1,tx,ty,x2,y2 in
     [(10.4,99.4,6,94,14.2,94.6),(16.8,92,13.6,86.6,21.4,88.6),(24.4,87.4,22.6,82.2,29.6,85.4)]]
C("dino","Dinozor tulumu","Dino onesie",[*spk,*mirror(spk),*body(fab("#8EE060","#4CAF50","#1E6E2A")),
  P("M 38.6,107.5 C 38.6,98 43,92.6 50,92.6 C 57,92.6 61.4,98 61.4,107.5 Z",fill=vgrad("#E8F8C8","#B8E08A",92,108)),
  P(hlines("M 38.6,107.5 C 38.6,98 43,92.6 50,92.6 C 57,92.6 61.4,98 61.4,107.5 Z",[96.4,100.2,104],pad=0.8),stroke="#8EBE5A",w=0.8),
  *crew("#3E9E4A")])
# 47 Kaplan tulumu
ts=[P("M 9.6,100.6 C 13.4,99.6 16.4,97.6 17.6,94.4",stroke="#1A1218",w=1.7),P("M 13,105.4 C 17,104.6 20.6,102.4 22,99",stroke="#1A1218",w=1.6),
    P("M 20,90.6 C 23,91 26,90.2 28,88.4",stroke="#1A1218",w=1.4),P("M 30,107.4 C 31,104 33.6,102 36.6,101.4",stroke="#1A1218",w=1.3)]
C("tiger","Kaplan tulumu","Tiger onesie",[*body(fab("#FFB050","#F07A1A","#A8480A")),*ts,*mirror(ts),
  P("M 39.6,84.2 C 41.6,93 45.6,99.6 50,101.6 C 54.4,99.6 58.4,93 60.4,84.2 Z",fill=vgrad("#FFFFFF","#F0E6D8",84,102)),*crew("#E06A12")])
# 48 Mekanik zırh
C("mech","Mekanik zırh","Mech armor",[*body(fab("#6E6A88","#2E2C3E","#121119"),light=False),
  P("M 33,88.4 L 67,88.4 L 64,107.5 L 36,107.5 Z",fill=lin(0,88,0,108,(0,"#4A4760"),(1,"#1A1826")),stroke="#8C88AA",w=0.8),
  P("M 6,104 C 9,95 17,89 28,87 L 30,95 L 14,106 Z M 94,104 C 91,95 83,89 72,87 L 70,95 L 86,106 Z",fill=lin(6,87,30,106,(0,"#8C88AA"),(1,"#3C3954")),stroke="#B4B0CE",w=0.5),
  P("M 16,99.6 L 24,94.6 M 18,102 L 26,97 M 84,99.6 L 76,94.6 M 82,102 L 74,97",stroke="theme-light",w=0.8),
  band(top=82.2,bot=88.2,fill=METAL(30,82,70,90)),*glowball(50,98,3.2),P("M 40,104 L 46,104 M 54,104 L 60,104",stroke="theme",w=0.8),
  *[stud(x,y,0.7) for x,y in [(36,90.6),(64,90.6),(37.6,105.4),(62.4,105.4)]]])
# 49 Disko ceketi
seq=grid_in(TORSO,3.1,off=(0.4,1.2),margin=1.1)
C("disco","Disko ceketi","Disco jacket",[*body(fab("#FFE8A0","#E8B83A","#8A5A12"),light=False),
  *[E(x,y,0.7,0.7,fill="#FFF6C8" if (i*7)%3==0 else "#C8901E") for i,(x,y) in enumerate(seq)],
  *lapels(lin(33,84,48,105,(0,"#3A3850"),(1,"#0A0910")),stroke="#FFFFFF33"),*vneck("#121119",depth=100,wtop=7.6),
  *[A(P(sparkle(x,y,r),fill="#FFFFFF"),"twinkle",1,0.45,p=[x,y],o=o) for x,y,r,o in [(20,96,2,0),(76,93,1.8,0.3),(30,104,1.5,0.6),(70,104,1.6,0.8),(84,100,1.3,0.15)]]])
# 50 Punk yeleği
pv=[P("M 6,107.5 C 9,95 20,87 33,84.2 L 41,84.2 L 45,107.5 Z",fill=fab("#5A7AB8","#2E4A80","#14244A",22,96,30)),
    *[P(f"M {x-1.2},{y+1} L {x+0.4},{y-2.6} L {x+1.4},{y+1.2} Z",fill=SILVER(x-1,y-3,x+1,y+1)) for x,y in [(12,96),(17.6,91.6),(24,88),(30.4,86)]]]
C("punk","Punk yeleği","Punk vest",[*body(fab("#3A3850","#1E1C2C","#0A0914")),*crew("#2E2C3E"),*pv,*mirror(pv),
  R(20,97.4,8,6,1,fill="#E5484D"),P(bolt(24,100.4,2.4),fill="#1A1826"),E(74.6,99.4,3.4,3.4,fill="#FFD84A"),*smiley(74.6,99.4,3,"#FFD84A","#1A1826"),
  P("M 33.6,92 C 33.6,90.4 36.6,90.4 36.6,92 L 36.6,95.4",stroke=SILVER(33,90,37,96),w=0.6),P("M 33.6,92 L 33.6,95.4 L 36.6,95.4",stroke=SILVER(33,90,37,96),w=0.6)])

# Seviye: iki kıyafet bir seviyede (2…26), en geç kıyafet büyücü cübbesiyle seviye 28'de
for k,(cid,ctr,cen,csh) in enumerate(CL):
    item(cid,"neck",ctr,cen,csh,level=2+k//2)

# Kıyafet grupları (gardıropta alt başlık): günlük, ceketler, spor ve dünya, meslekler, kostümler
NEW_GROUPS=["everyday"]*10+["jackets"]*10+["sport"]*6+["jobs"]*12+["costumes"]*12
OLD_GROUPS={"hoodie":"everyday","flannel":"everyday","breton":"everyday","hiphop":"everyday","neonjacket":"jackets",
            "uniform":"jobs","suit":"jobs","spacesuit":"jobs","ermine":"costumes","herocape":"costumes","wizard":"costumes"}
_g={cid:g for (cid,_,_,_),g in zip(CL,NEW_GROUPS)}; _g.update(OLD_GROUPS)
for d in items:
    if d["slot"]=="neck": d["group"]=_g[d["id"]]

# ======================= DİĞER YUVALARA 20 YENİ PARÇA (0.31.0): tipsiz, seviyeyle açılır =======================
def ex(id,slot,tr,en,shapes,level): item(id,slot,tr,en,shapes,level=level)

# ---- BAŞ ----
# Beyzbol şapkası: AI renginde kubbe, yana uzanan siper, tepede düğme (alındaki ışığın üstünde biter)
ex("cap","head","Beyzbol şapkası","Baseball cap",[
  P("M 58,15.4 C 76,13 98,17 105,24 C 93,23.6 76,21.6 60,20.6 Z",fill=lin(58,14,105,24,(0,"theme"),(1,"theme-dark")),stroke="#00000030",w=0.5),
  P("M 13,20 C 13,-2 87,-2 87,20 C 70,15.6 30,15.6 13,20 Z",fill=rad(40,4,48,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark"))),
  P("M 50,3.6 C 50,8 50,12 50,16.6 M 32,6.6 C 30,10 29,13.6 28.6,17.4 M 68,6.6 C 70,10 71,13.6 71.4,17.4",stroke="#00000026",w=0.7),
  P("M 20,14 C 26,6.4 36,3.4 46,3",stroke="#FFFFFF55",w=1.2),
  E(50,3.4,2.4,1.5,fill="theme-dark"),
  R(45.4,7.4,9.2,5.6,1.2,fill="#FFFFFF"), P(star(50,10.2,2),fill="theme"),
],5)
# Parti külahı: çizgili külah, tepesinde ponpon, altında fırfır
PHAT="M 35,15 L 50,-22 L 65,15 Z"
ex("partyhat","head","Parti külahı","Party hat",[
  P(PHAT,fill=lin(35,-22,65,15,(0,"#FF7AB0"),(0.5,"#FF4A8A"),(1,"#B8205A"))),
  P(hlines(PHAT,[-12,-4,4,12],pad=0.2),stroke="#FFE46B",w=2.4),
  P(hlines(PHAT,[-8,0,8],pad=0.2),stroke="#4AE6D6",w=1.1),
  P("M 39,10 L 49,-16",stroke="#FFFFFF66",w=1),
  *[E(36.5+i*3.4,15.2+(0.7 if i%2 else 0),2.3,2.3,fill=rad(36+i*3.4,14.6,2.8,(0,"#FFFFFF"),(1,"#D8D2E8"))) for i in range(9)],
  A(E(50,-23,4,4,fill=rad(48.8,-24.2,5,(0,"#FFF6C8"),(0.6,"#FFD84A"),(1,"#C8901E"))),"sway",8,0.8,p=[50,15]),
  A(P(sparkle(62,-12,2.2),fill="#FFFFFF"),"twinkle",1,0.4,p=[62,-12]),
],9)
# Çiçek tacı: başın üstünü saran yapraklar ve renkli çiçekler
crownpts=[(17,17.4,2.9,"#FF8AB0"),(27,10.6,3.3,"#FFFFFF"),(38.4,6.8,3.5,"#FFD84A"),(50,5.4,3.9,"#FF6A8A"),(61.6,6.8,3.5,"#B88AFF"),(73,10.6,3.3,"#FFFFFF"),(83,17.4,2.9,"#FF8AB0")]
ex("flowercrown","head","Çiçek tacı","Flower crown",[
  P("M 14,20 C 22,8.4 36,4.4 50,4.4 C 64,4.4 78,8.4 86,20",stroke="#2E8A4A",w=2.2),
  *[E(x+(3.6 if i%2 else -3.6),y+1.6,2.4,1.3,fill="#3EAE5E") for i,(x,y,r,c) in enumerate(crownpts)],
  *[s for x,y,r,c in crownpts for s in flower(x,y,r,c,"#FFC23E" if c!="#FFD84A" else "#F07A2A")],
  A(P(sparkle(66,0.6,1.8),fill="#FFFFFF"),"twinkle",1,0.35,p=[66,0.6]),
],14)
# Silindir şapka: parlak siyah silindir, AI renginde kurdele
ex("tophat","head","Silindir şapka","Top hat",[
  E(50,13.4,31,3.4,fill=SHADOW),
  R(31,-19,38,31,3,fill=lin(31,0,69,0,(0,"#4A4A5A"),(0.35,"#22222C"),(1,"#0A0A10"))),
  E(50,-19,19,3.2,fill=lin(31,-22,69,-16,(0,"#5A5A6E"),(1,"#1A1A22"))),
  R(31,3.4,38,6,0,fill=lin(0,3,0,10,(0,"theme-light"),(1,"theme-dark"))),
  R(46.6,3,6.8,6.8,1.2,fill=GOLD(46,3,54,10)), R(48.4,4.8,3.2,3.2,0.6,fill="theme-dark"),
  E(50,11.6,30,4.6,fill=lin(20,8,80,16,(0,"#3A3A48"),(1,"#0A0A10"))),
  P("M 22,10.6 C 32,8.4 44,7.8 52,7.8",stroke="#FFFFFF33",w=0.9),
  P("M 35,-15 L 35,1",stroke="#FFFFFF2E",w=1.6),
],21)
# Hale: başın üstünde süzülen altın halka
ex("halo","head","Hale","Halo",[
  A(E(50,-5,24,7.5,fill="#FFE46B22"),"twinkle",1,0.5),
  A(E(50,-5,19,5.2,stroke=GOLD(31,-10,69,0),w=3.2),"bob",1.2,0.5),
  A(E(50,-5.6,19,5.2,stroke="#FFFFFFAA",w=0.8),"bob",1.2,0.5),
  A(P(sparkle(72,-9,2.2),fill="#FFF6C8"),"twinkle",1,0.4,p=[72,-9]),
  A(P(sparkle(29,-1,1.6),fill="#FFFFFF"),"twinkle",1,0.4,p=[29,-1],o=0.5),
],29)

# ---- GÖZLÜK ---- (gözler 36,52 ve 64,52; camlar yarı saydam, gözler görünür)
arms=lambda c,w=2: P("M 23,50 L 7,47 M 77,50 L 93,47",stroke=c,w=w)
bridge=lambda c,w=2: P("M 47.6,50.6 C 49.4,48.4 50.6,48.4 52.4,50.6",stroke=c,w=w)
# 3D gözlük: beyaz karton çerçeve, kırmızı ve mavi cam
ex("3d","eyes","3D gözlük","3D glasses",[
  arms("#E4DFEE",2.4),
  R(21,43,58,18,3.4,fill=lin(0,43,0,61,(0,"#FFFFFF"),(1,"#D8D2E8")),stroke="#B4AECB",sw=0.5),
  R(24.4,46,22,12,2.4,fill="#E5484D99"), R(53.6,46,22,12,2.4,fill="#2E7BFF99"),
  P("M 26.6,48 L 34,48 M 55.8,48 L 63.2,48",stroke="#FFFFFF88",w=0.9),
],6)
# Kalp gözlük: pembe kalp camlar, kırmızı çerçeve
ex("hearts","eyes","Kalp gözlük","Heart glasses",[
  arms("#C8202E"), bridge("#C8202E",2.2),
  P(heart(36,52.4,8.6),fill="#FF5A8A4D",stroke=lin(26,42,46,62,(0,"#FF8A9A"),(1,"#B8202E")),w=2.4),
  P(heart(64,52.4,8.6),fill="#FF5A8A4D",stroke=lin(54,42,74,62,(0,"#FF8A9A"),(1,"#B8202E")),w=2.4),
  P("M 29.4,47 C 30.4,45 32.4,44.4 34,45.4 M 57.4,47 C 58.4,45 60.4,44.4 62,45.4",stroke="#FFFFFFAA",w=1.1),
],10)
# Yıldız gözlük: altın yıldız çerçeveler
ex("stars","eyes","Yıldız gözlük","Star glasses",[
  arms("#B88A2E"), bridge("#B88A2E",2.2),
  P(star(36,52,13.4,0.52),fill="#FFD84A3D",stroke=GOLDR,w=2.4),
  P(star(64,52,13.4,0.52),fill="#FFD84A3D",stroke=lin(50,40,78,64,(0,"#FFF1A8"),(0.5,"#D9A93A"),(1,"#8F6418")),w=2.4),
  A(P(sparkle(45.4,42.4,2),fill="#FFFFFF"),"twinkle",1,0.4,p=[45.4,42.4]),
],16)
# Piksel gözlük: 8-bit siyah gözlük, beyaz parlama pikselleri
px=2.6
ex("pixel","eyes","Piksel gözlük","Pixel shades",[
  R(18,45.4,64,px,0,fill="#0A0A12"),
  R(18,45.4,px,px*2,0,fill="#0A0A12"), R(82-px,45.4,px,px*2,0,fill="#0A0A12"),
  R(23.2,48,25.8,px*2,0,fill="#0A0A12A8"), R(51,48,25.8,px*2,0,fill="#0A0A12A8"),
  R(25.8,53.2,20.6,px,0,fill="#0A0A12A8"), R(53.6,53.2,20.6,px,0,fill="#0A0A12A8"),
  R(28.4,55.8,15.4,px,0,fill="#0A0A12A8"), R(56.2,55.8,15.4,px,0,fill="#0A0A12A8"),
  R(25.8,48,px,px,0,fill="#FFFFFF"), R(28.4,50.6,px,px,0,fill="#FFFFFF"), R(53.6,48,px,px,0,fill="#FFFFFF"), R(56.2,50.6,px,px,0,fill="#FFFFFF"),
],23)
# Kayak gözlüğü: geniş tek cam (gökkuşağı yansıması), AI renginde kayış
ex("ski","eyes","Kayak gözlüğü","Ski goggles",[
  P("M 21,51 L 5,48.4 M 79,51 L 95,48.4",stroke=lin(0,46,0,54,(0,"theme-light"),(1,"theme-dark")),w=5.4),
  P("M 20.4,51.6 L 6,49.2 M 79.6,51.6 L 94,49.2",stroke="#FFFFFF55",w=0.8),
  P(rrect(19,39.6,62,25,11),fill=lin(19,40,81,64,(0,"#5A5674"),(1,"#1A1826"))),
  P(rrect(22,42.4,56,19.4,8.6),fill=lin(22,42,78,62,(0,"#FFB84A5E"),(0.35,"#FF4A8A5E"),(0.7,"#7A5AFF5E"),(1,"#2EC8FF5E"))),
  P("M 27.6,46.6 C 34,44.2 44,43.8 52,44.2",stroke="#FFFFFFB0",w=1.4),
  P("M 66,58.4 C 70,57.6 73,55.6 74.6,52.6",stroke="#FFFFFF55",w=1),
],26)

# ---- YÜZ ---- (ağız çevresi; çenedeki noktalara değmez)
# Pembe yanaklar: iki yanakta pembelik ve minik kalpler
ex("rosy","face","Pembe yanaklar","Rosy cheeks",[
  E(21.4,66,6.2,3.6,fill=rad(21.4,66,6.4,(0,"#FF6A8ACC"),(1,"#FF6A8A00"))),
  E(78.6,66,6.2,3.6,fill=rad(78.6,66,6.4,(0,"#FF6A8ACC"),(1,"#FF6A8A00"))),
  P("M 18.4,65.4 L 19.6,67 M 21,65 L 22.2,66.6 M 23.6,65.4 L 24.8,67 M 75.2,65.4 L 76.4,67 M 77.8,65 L 79,66.6 M 80.4,65.4 L 81.6,67",stroke="#E5486A99",w=0.6),
  A(P(heart(85.4,58.4,1.7),fill="#FF5A8A"),"rise",5,0.5),
  A(P(heart(14.6,59,1.4),fill="#FF8AB0"),"rise",5,0.5,o=0.5),
],4)
# Palyaço burnu: parlak kırmızı top
ex("clownnose","face","Palyaço burnu","Clown nose",[
  E(50.4,68.6,5.6,1.6,fill="#00000030"),
  E(50,64,5.6,5.6,fill=rad(48,61.8,7.4,(0,"#FFB0B0"),(0.45,"#F0303E"),(1,"#8E1018"))),
  E(48,61.6,1.7,1.2,fill="#FFFFFFCC"),
  A(P(sparkle(55.6,59,1.6),fill="#FFFFFF"),"twinkle",1,0.4,p=[55.6,59]),
],8)
# Lolipop: ağızdan çıkan çubuk, sarmal şeker
ex("lollipop","face","Lolipop","Lollipop",[
  P("M 55,70.6 L 73.4,63.4",stroke=lin(55,63,74,71,(0,"#FFFFFF"),(1,"#C9C4D8")),w=1.7),
  E(79,61,6.8,6.8,fill=rad(77,58.6,8.6,(0,"#FFD0E0"),(0.5,"#FF5A9A"),(1,"#B8205A"))),
  P("M 79,61 C 80.6,59.4 83,60.6 82.4,63 C 81.6,66 76.6,66 75.4,62.4 C 74.2,58.4 78.6,55.4 82.4,57.2 C 84.6,58.4 85.6,60.6 85.2,62.6",stroke="#FFFFFFD0",w=1.2),
  E(76.6,58,1.5,1,fill="#FFFFFFAA"),
],12)
# Sakız balonu: ağzın kenarında şişip inen pembe balon
ex("bubblegum","face","Sakız balonu","Bubble gum",[
  A(E(62,67.6,6.4,6.4,fill=rad(60,65.2,8,(0,"#FFE0EC"),(0.5,"#FF8AB8"),(1,"#D8508A"))),"beat",0.14,0.45,p=[55.6,69.6]),
  A(E(59.8,65,1.9,1.3,fill="#FFFFFFCC"),"beat",0.14,0.45,p=[55.6,69.6]),
  E(55.4,69.8,1.5,1.2,fill="#E0609A"),
],18)
# Yara bandı: yanakta çapraz yara bandı
ex("bandaid","face","Yara bandı","Band-aid",[
  P("M 66.6,64.6 L 79.6,59.6 C 81.2,59 82.8,59.8 83.4,61.4 L 84,63 C 84.6,64.6 83.8,66.2 82.2,66.8 L 69.2,71.8 C 67.6,72.4 66,71.6 65.4,70 L 64.8,68.4 C 64.2,66.8 65,65.2 66.6,64.6 Z",
    fill=lin(64,60,84,72,(0,"#FFE0BC"),(1,"#E0A878")),stroke="#B8824E",w=0.4),
  P("M 71.4,63.6 L 76.8,61.5 L 79,67.3 L 73.6,69.4 Z",fill="#FFF1DC"),
  *[E(x,y,0.4,0.4,fill="#B8824E99") for x,y in [(67.6,66.4),(68.6,69),(69.8,65.6),(70.6,68.2),(79.6,61.8),(80.6,64.4),(81.8,61),(82.6,63.6)]],
],24)

# ---- YANINDA ---- (kafanın sağında, yerde; gölgesiyle)
# Kahve bardağı: karton bardak, AI renginde kuşak, yükselen buhar
ex("coffee","side","Kahve bardağı","Coffee cup",[
  E(108,101,7.4,1.5,fill="#00000026"),
  P("M 102,85.4 L 114,85.4 L 112.4,100.4 L 103.6,100.4 Z",fill=lin(102,0,114,0,(0,"#FFFFFF"),(0.6,"#EDE8F4"),(1,"#C4BDD6"))),
  P("M 102.6,89.6 L 113.4,89.6 L 112.8,95.6 L 103.2,95.6 Z",fill=lin(102,0,114,0,(0,"theme-light"),(1,"theme-dark"))),
  E(108,92.6,1.9,1.9,fill="#FFFFFFCC"),
  R(100.8,82.6,14.4,3.4,1.4,fill=lin(0,82,0,86,(0,"#5A4636"),(1,"#2A1E14"))),
  R(104.6,81.2,6.8,1.8,0.9,fill="#3A2A1E"),
  A(P("M 105.6,79 C 104.4,77 106.8,75.6 105.6,73.4",stroke="#FFFFFFAA",w=0.9),"rise",4,0.4),
  A(P("M 110.4,79 C 109.2,77 111.6,75.6 110.4,73.4",stroke="#FFFFFF88",w=0.9),"rise",4,0.4,o=0.5),
],3)
# Kaktüs: saksıda minik kaktüs, tepesinde çiçek
ex("cactus","side","Kaktüs","Cactus",[
  E(108,101,7.4,1.5,fill="#00000026"),
  P("M 101.4,89 C 101.4,85 105.4,85 105.4,88",stroke=lin(0,84,0,90,(0,"#6ACF7A"),(1,"#2E8A4A")),w=3),
  P("M 114.6,86 C 114.6,82 110.6,82 110.6,85",stroke=lin(0,81,0,87,(0,"#6ACF7A"),(1,"#2E8A4A")),w=3),
  R(104.6,76.4,6.8,18,3.4,fill=lin(104,0,112,0,(0,"#7EDD8C"),(0.5,"#3EAE5E"),(1,"#1E6E3A"))),
  P("M 106.6,79 L 106.6,92 M 109.4,79 L 109.4,92",stroke="#1E6E3A66",w=0.5),
  *[P(f"M {x},{y} L {x+dx},{y-0.8}",stroke="#F4F1FA",w=0.4) for x,y,dx in [(104.8,80,-1.6),(111.2,82,1.6),(104.8,85,-1.6),(111.2,88,1.6),(104.8,90,-1.6)]],
  *flower(108,75.6,2.2,"#FF7AB0","#FFD84A"),
  P("M 102.4,92.6 L 113.6,92.6 L 112,100.6 L 104,100.6 Z",fill=lin(102,0,114,0,(0,"#E8946A"),(0.5,"#C86A3E"),(1,"#8A421E"))),
  R(101.6,91.4,12.8,2.6,1,fill=lin(0,91,0,94,(0,"#F0A47A"),(1,"#B85A2E"))),
],7)
# Balon: ipinde sallanan AI renginde balon
ex("balloon","side","Balon","Balloon",[
  E(108,101,4,1,fill="#00000020"),
  *[A(sh,"sway",5,0.35,p=[108,100.6]) for sh in [
    P("M 108,100.6 C 106.6,94 110,88 108.8,80.6",stroke="#C9C4D8",w=0.6),
    E(108.8,69.6,8,9.6,fill=rad(105.6,65.6,12,(0,"theme-light"),(0.55,"theme"),(1,"theme-dark"))),
    P("M 107.4,79 L 110.2,79 L 109.6,81.4 L 108,81.4 Z",fill="theme-dark"),
    E(105.4,65,2.2,3.2,fill="#FFFFFF66"),
  ]],
],11)
# Minik kedi: oturan turuncu kedi, kuyruğu sallanır, gözünü kırpar
ex("kitty","side","Minik kedi","Little cat",[
  E(108,101,7.6,1.5,fill="#00000026"),
  A(P("M 113.6,98.6 C 118.6,98 119.4,92.4 116.4,90",stroke=lin(113,90,119,99,(0,"#FFB868"),(1,"#D8782A")),w=2.2),"sway",9,0.5,p=[113.6,98.6]),
  E(108,95.4,6,5.6,fill=rad(106,93,8,(0,"#FFD09A"),(0.6,"#F59A3E"),(1,"#B8621A"))),
  E(108,97.4,3,3,fill="#FFF1DC"),
  P("M 102.8,84.4 L 103.6,79.4 L 107,82.6 Z M 113.2,84.4 L 112.4,79.4 L 109,82.6 Z",fill="#E8862E"),
  P("M 103.6,83.4 L 104.2,80.8 L 105.8,82.4 Z M 112.4,83.4 L 111.8,80.8 L 110.2,82.4 Z",fill="#FFB0B8"),
  E(108,86.6,5.6,4.6,fill=rad(106.4,84.6,7,(0,"#FFD09A"),(0.6,"#F59A3E"),(1,"#C06A1E"))),
  P("M 106.6,82.4 L 106.6,84 M 108,82.2 L 108,84 M 109.4,82.4 L 109.4,84",stroke="#B8621A",w=0.6),
  A(E(105.8,86.2,0.9,1.15,fill="#1A1826"),"twinkle",1,0.25),
  A(E(110.2,86.2,0.9,1.15,fill="#1A1826"),"twinkle",1,0.25),
  P("M 107.4,88 L 108.6,88 L 108,88.8 Z",fill="#E5486A"),
  P("M 108,88.8 C 107.6,89.8 106.6,89.8 106.2,89.2 M 108,88.8 C 108.4,89.8 109.4,89.8 109.8,89.2",stroke="#7A3E12",w=0.5),
  P("M 104.4,87.8 L 101,87 M 104.4,88.8 L 101.2,89.4 M 111.6,87.8 L 115,87 M 111.6,88.8 L 114.8,89.4",stroke="#FFFFFFAA",w=0.4),
  E(105.4,100,1.8,1.1,fill="#FFF1DC"), E(110.6,100,1.8,1.1,fill="#FFF1DC"),
],20)
# Kupa: parlayan altın kupa
ex("trophy","side","Altın kupa","Gold trophy",[
  E(108,101,7.4,1.5,fill="#00000026"),
  P("M 102.6,82.6 C 98,82.6 98,89.6 103.6,89.8 M 113.4,82.6 C 118,82.6 118,89.6 112.4,89.8",stroke=GOLD(98,82,118,90),w=1.5),
  P("M 102,80 L 114,80 C 114,88 111.4,92.4 108,92.4 C 104.6,92.4 102,88 102,80 Z",fill=lin(102,0,114,0,(0,"#FFF6C8"),(0.4,"#F7CC4A"),(1,"#A8701A"))),
  E(108,80,6,1.5,fill=lin(102,79,114,81,(0,"#FFFBE0"),(1,"#D9A93A"))),
  R(107,92,2,4.4,0.4,fill=GOLD(107,92,109,96)),
  R(103.6,96.2,8.8,2.2,0.8,fill=GOLD(103,96,113,98)),
  R(102.4,98,11.2,2.8,0.8,fill=lin(0,98,0,101,(0,"#5A4636"),(1,"#2A1E14"))),
  P(star(108,85.6,2.6),fill="#FFFBE0"),
  P("M 104,82 C 104,85 104.6,87.6 105.6,89.4",stroke="#FFFFFFAA",w=0.9),
  A(P(sparkle(114.6,77.6,2.2),fill="#FFFFFF"),"twinkle",1,0.4,p=[114.6,77.6]),
  A(P(sparkle(101,91.6,1.5),fill="#FFF6C8"),"twinkle",1,0.4,p=[101,91.6],o=0.5),
],28)

# Ek parçalar (baş, gözlük, yüz, yan): ayrı dosyada
exec(open(ROOT / "scripts" / "outfits-more.py",encoding="utf-8").read())

# Gözlüklerde sap ve kayış çizilmez, yalnızca çerçeve kalır: kulağa uzanan çizgiler (ve birkaç özel kayış) atılır
_ARM=re.compile(r"^M [\d.]+,[\d.]+ L [\d.]+,[\d.]+ M [\d.]+,[\d.]+ L [\d.]+,[\d.]+$")
_STRAPS={"vr":("rect",lambda r:r[2]==16 and r[3]==10),"eyepatch":("d",lambda d:d.startswith("M 9,37")),"loupe":("d",lambda d:d.startswith("M 9,41")),"sleepmask":("d",lambda d:d.startswith("M 22.6,37.4"))}
def _is_arm(it,s):
    if "d" in s and _ARM.match(s["d"]):
        xs=[float(v) for v in re.findall(r"-?\d+\.?\d*",s["d"])][0::2]
        if min(xs)<16 and max(xs)>84: return True
    key,f=_STRAPS.get(it["id"],(None,None))
    return bool(key and key in s and f(s[key]))
for d in items:
    if d["slot"]=="eyes":
        n=len(d["shapes"]); d["shapes"]=[s for s in d["shapes"] if not _is_arm(d,s)]


# Kıyafetler çene noktalarına (y 76…84,5) değmesin: hepsi kafanın biraz altına iner
CLOTH_DY=4.2
for d in items:
    if d["slot"]=="neck": d["shapes"]=shift(d["shapes"],0,CLOTH_DY)

order={"coder":0,"hipster":1,"police":2,"marketing":3,"artist":4,"king":5,"techie":6}
# Tipsiz parçalar (tek başına kıyafetler) en sonda, seviyeye göre
items.sort(key=lambda d:(order.get(d["type"] or "",7),d.get("legendary",False),d.get("level",0)))
json.dump(items,open(ROOT / 'assets/outfits.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(items))
