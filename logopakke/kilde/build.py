import math, os, sys, json
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
S=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT=sys.argv[1]
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from tracedlib import word, aspect, orig
ASC=99/127  # andel av «sykkel» over grunnlinjen (målt i originalen)
_f={}
def font(name):
    if name not in _f:
        p={"orb":"Orbitron[wght].ttf","exo":"Exo2-Italic[wght].ttf"}[name]
        f=instantiateVariableFont(TTFont(f"{S}/fonts/{p}"),{"wght":900},overlap=OverlapMode.REMOVE)
        _f[name]=f
    return _f[name]
def text(name, s, x, y, size, ext=1.0, skew=0.0, track=0.0, measure=False):
    """Tekst som sti. (x,y) = venstre grunnlinje. size = versalhøyde i px. Returnerer (d, bredde)."""
    f=font(name); gs=f.getGlyphSet(); cm=f.getBestCmap(); cap=f["OS/2"].sCapHeight or 700
    sc=size/cap; t=math.tan(math.radians(skew)); cx=0; parts=[]
    for ch in s:
        g=cm[ord(ch)]; adv=f["hmtx"][g][0]
        if ch!=" ":
            pen=SVGPathPen(gs)
            gs[g].draw(TransformPen(pen,(sc*ext,0,sc*t,-sc,x+cx,y)))
            parts.append(pen.getCommands())
        cx+=adv*sc*ext+track
    return " ".join(parts), cx-track
def ink(name,s,size,ext=1.0,skew=0.0,track=0.0):
    f=font(name); gs=f.getGlyphSet(); cm=f.getBestCmap(); cap=f["OS/2"].sCapHeight or 700
    sc=size/cap; t=math.tan(math.radians(skew)); cx=0; bp=BoundsPen(gs)
    for ch in s:
        g=cm[ord(ch)]
        if ch!=" ": gs[g].draw(TransformPen(bp,(sc*ext,0,sc*t,-sc,cx,0)))
        cx+=f["hmtx"][g][0]*sc*ext+track
    return bp.bounds  # xmin,ymin,xmax,ymax (y ned)

# Fargesett
PURPLE="#7B2FBE"; PURPLE_HI="#A040F0"; BLACK="#000000"; INK="#0B0B12"; WHITE="#FFFFFF"; SILVER="#B9BCC4"; SILVER_DK="#8A8F9A"
SCHEMES={
 "farge-mork":dict(word=WHITE,accent=PURPLE,banner=PURPLE,btext=WHITE,line=PURPLE,snow=WHITE,shade=SILVER,body=BLACK,metal=SILVER,bg=BLACK,mono=False),
 "farge-lys": dict(word=INK,accent=PURPLE,banner=PURPLE,btext=WHITE,line=PURPLE,snow=SILVER_DK,shade=SILVER_DK,body=WHITE,metal=SILVER_DK,bg=WHITE,mono=False),
 "hvit":      dict(word=WHITE,accent=WHITE,banner=WHITE,btext=None,line=WHITE,snow=WHITE,shade=WHITE,body=None,metal=WHITE,bg="#1a1a22",mono=True),
 "sort":      dict(word=BLACK,accent=BLACK,banner=BLACK,btext=None,line=BLACK,snow=BLACK,shade=BLACK,body=None,metal=BLACK,bg=WHITE,mono=True),
 "lilla":     dict(word=PURPLE,accent=PURPLE,banner=PURPLE,btext=None,line=PURPLE,snow=PURPLE,shade=PURPLE,body=None,metal=PURPLE,bg=WHITE,mono=True),
}
# Fjellet: enhetsboks 220 x 120, med vegger ned til y=wall (0 = uten vegger)
def xat(a,b,y): (x1,y1),(x2,y2)=a,b; return x1+(x2-x1)*(y-y1)/(y2-y1)
def mountain(c, ox, oy, s, wall=0, sw=5.0):
    P=lambda x,y:f"{ox+x*s:.2f},{oy+y*s:.2f}"
    L0=(4,116); A=(52,58); V1=(66,72); B=(104,8); V2=(130,46); C=(146,32); V3=(186,82); R0=(216,116)
    ridge=[L0,A,V1,B,V2,C,V3,R0]
    pts=([(4,wall)] if wall else [])+ridge+([(216,wall)] if wall else [])
    caps=[
     [B,(xat(B,V2,40),40),(115,36),(107,50),(97,38),(xat(B,V1,46),46)],
     [A,(xat(A,V1,68),68),(56,66),(50,74),(xat(A,L0,70),70)],
     [C,(xat(C,V3,54),54),(154,49),(147,57),(141,45),(xat(C,V2,44),44)],
    ]
    g=[]
    if c["body"] and wall:
        g.append(f'<polygon points="{" ".join(P(*p) for p in pts)}" fill="{c["body"]}"/>')
    for cp in caps:
        g.append(f'<polygon points="{" ".join(P(*p) for p in cp)}" fill="{c["snow"]}"/>')
    # skygge på sørsiden av toppene
    for sh in ([B,(xat(B,V2,40),40),(115,36)],[C,(xat(C,V3,54),54),(154,49)]):
        if not c["mono"]: g.append(f'<polygon points="{" ".join(P(*p) for p in sh)}" fill="{c["shade"]}"/>')
    g.append(f'<polyline points="{" ".join(P(*p) for p in pts)}" fill="none" stroke="{c["line"]}" stroke-width="{sw*s:.2f}" stroke-linejoin="miter" stroke-miterlimit="8" stroke-linecap="square"/>')
    # lyn-strek på hovedtoppen
    g.append(f'<polyline points="{P(110,42)} {P(118,55)} {P(113,57)} {P(122,70)}" fill="none" stroke="{c["accent"]}" stroke-width="{sw*0.8*s:.2f}" stroke-linejoin="miter"/>')
    return "\n".join(g)

GV_FONT=("orb",1.30,10.0,1.5)   # navn, ekstra bredde, skråstilling, sperring per versalpx
def gv(c, x, y, cap):
    d,w=word("GV",x,y,cap,"bottom")
    return f'<path d="{d}" fill="{c["word"]}" fill-rule="evenodd"/>', w
def gv_w(cap): return (0,-cap,aspect("GV")*cap,0)
def syk(c, x, base, asc, color):
    """«sykkel» fra originalen med grunnlinje base og høyde over grunnlinjen asc."""
    h=asc/ASC; d,w=word("sykkel",x,base-asc,h,"top")
    return f'<path d="{d}" fill="{color}" fill-rule="evenodd"/>', w

def banner(c, x0, y0, x1, y1, wd, stripes=True, notch=True, sides=(-1,1), tsize=0.56, inner=False):
    """Lilla bånd med «sykkel» i. Skrått som kursiv. Returnerer svg."""
    h=y1-y0; sk=h*0.21
    poly=[(x0+sk,y0),(x1+sk,y0),(x1,y1),(x0,y1)]
    th=h*tsize*1.42; tw=aspect("sykkel")*th
    tx=(x0+x1)/2+sk/2-tw/2; ty=y0+(h-th)/2
    d_t,_=word("sykkel",tx,ty,th,"top")
    poly_d="M"+" L".join(f"{px:.2f},{py:.2f}" for px,py in poly)+" Z"
    g=[]
    if c["btext"]:
        g.append(f'<path d="{poly_d}" fill="{c["banner"]}"/>')
        g.append(f'<path d="{d_t}" fill="{c["btext"]}"/>')
    else:
        g.append(f'<path d="{poly_d} {d_t}" fill="{c["banner"]}" fill-rule="evenodd"/>')
    if inner and not c["mono"]:
        for side in (-1,1):
            for off,len_ in ((0.22,0.9),(0.44,1.25),(0.66,0.9)):
                sh=h*0.09; yy=y0+h*off; t=sk*sh/h; dx=sk*(1-(off*h+sh/2)/h)
                if side<0: xs=x0+dx+h*0.05; xe=min(xs+h*len_, tx-h*0.18)
                else: xe=x1+dx-h*0.05; xs=max(xe-h*len_, tx+tw+h*0.18)
                if xe-xs<h*0.25: continue
                g.append(f'<polygon points="{xs+t:.2f},{yy:.2f} {xe+t:.2f},{yy:.2f} {xe:.2f},{yy+sh:.2f} {xs:.2f},{yy+sh:.2f}" fill="{c["bg"]}"/>')
    if stripes:
        for side in sides:
            for i,(len_,off) in enumerate(((h*0.9,h*0.16),(h*0.62,h*0.44),(h*0.36,h*0.72))):
                sh=h*0.13; yy=y0+off
                if side<0: xe=x0-h*0.12+ (sk*(1-(off+sh/2)/h)); xs=xe-len_
                else: xs=x1+h*0.12+(sk*(1-(off+sh/2)/h)); xe=xs+len_
                t=sk*sh/h
                g.append(f'<polygon points="{xs+t:.2f},{yy:.2f} {xe+t:.2f},{yy:.2f} {xe:.2f},{yy+sh:.2f} {xs:.2f},{yy+sh:.2f}" fill="{c["banner"]}"/>')
    return "\n".join(g), tw

def svg(w,h,body,title):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" width="{w:.0f}" height="{h:.0f}"><title>{title}</title>\n{body}\n</svg>\n'

# ---------- Varianter ----------
def stablet(c):
    # fjell med vegger, GV under taket, bånd under. Enhet: fjellskala 2.0
    s=2.0; ox=40; oy=10; wall=186
    g=[mountain(c,ox,oy,s,wall=wall)]
    cap=100; b=gv_w(cap); w=b[2]-b[0]
    gx=ox+110*s-w/2-b[0]; gy=oy+178*s
    p,_=gv(c,gx,gy,cap); g.append(p)
    by0=oy+wall*s-10; bh=78
    bn,_=banner(c,ox-10,by0,ox+220*s+10,by0+bh,"sykkel"); g.append(bn)
    W=ox*2+220*s; H=by0+bh+14
    return W,H,"\n".join(g)
def ikon(c):
    s=2.0; ox=30; oy=12; wall=150
    g=[mountain(c,ox,oy,s,wall=0 if c["mono"] else 0)]
    cap=112; b=gv_w(cap); w=b[2]-b[0]
    gx=ox+110*s-w/2-b[0]; gy=oy+122*s+cap+22
    p,_=gv(c,gx,gy,cap); g.append(p)
    W=ox*2+220*s; H=gy+20
    side=max(W,H); dx=(side-W)/2; dy=(side-H)/2
    return side,side,f'<g transform="translate({dx:.1f},{dy:.1f})">'+"\n".join(g)+"</g>"
def liggende(c):
    cap=100; s=1.2; ox=10; oy=0
    g=[mountain(c,ox,oy,s,sw=6)]
    base=oy+116*s
    b=gv_w(cap); gx=ox+220*s+34-b[0]; p,w=gv(c,gx,base,cap); g.append(p)
    bx0=gx+b[2]+30; bh=cap*0.98; by1=base+2; by0=by1-bh
    tw=aspect("sykkel")*bh*0.56*1.42
    bn,tw=banner(c,bx0,by0,bx0+tw+bh*0.75,by1,"sykkel",stripes=True,sides=(1,))
    g.append(bn)
    W=bx0+tw+bh*0.75+bh*1.35; H=base+14
    return W,H,"\n".join(g)
def ordmerke(c):
    cap=100; base=cap+10
    p1,w1=gv(c,10,base,cap); p2,w2=syk(c,10+w1+cap*0.22,base,cap*0.80,c["accent"])
    g=p1+"\n"+p2
    y=base+cap*0.36; x1=10+w1+cap*0.22+w2
    g+=f'\n<polygon points="{10+cap*0.05:.1f},{y:.1f} {x1:.1f},{y:.1f} {x1-4:.1f},{y+cap*0.09:.1f} {10:.1f},{y+cap*0.09:.1f}" fill="{c["accent"]}"/>'
    return x1+16, y+cap*0.09+10, g
def fjellinje(c):
    # rett linje som reiser seg til fjellene, og ordmerket til høyre
    s=0.85; mw=220*s; lx0=0; lx_m=200; y=116*s+4
    sw=5.5*s
    ridge=mountain(c,lx_m,4,s,sw=5.5)
    g=[f'<rect x="{lx0}" y="{y-sw/2:.2f}" width="{lx_m+4*s-lx0:.2f}" height="{sw:.2f}" fill="{c["line"]}"/>',ridge,
       f'<rect x="{lx_m+216*s:.2f}" y="{y-sw/2:.2f}" width="180" height="{sw:.2f}" fill="{c["line"]}"/>']
    cap=62; tx=lx_m+216*s+180+26; base=y+cap/2
    p1,w1=gv(c,tx,base,cap); p2,w2=syk(c,tx+w1+cap*0.22,base,cap*0.80,c["accent"])
    g.append(p1+p2)
    W=tx+w1+cap*0.22+w2+8; H=base+cap*0.8*(1/ASC-1)+8
    return W,H,"\n".join(g)
def rundt(c):
    R=300; cx=cy=320; g=[]
    if c["body"]: g.append(f'<circle cx="{cx}" cy="{cy}" r="{R+9}" fill="{c["body"]}"/>')
    g.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{c["accent"]}" stroke-width="12"/>')
    if not c["mono"]: g.append(f'<circle cx="{cx}" cy="{cy}" r="{R-36}" fill="none" stroke="{c["metal"]}" stroke-width="7"/>')
    # kjedehjul nederst
    ro,ri,rb=252,234,214; n=26; a0,a1=18,162; gear=[]
    for i in range(n):
        a=math.radians(a0+(a1-a0)*(i+0.5)/n); da=math.radians((a1-a0)/n)
        for k,(r,f) in enumerate(((ri,-0.5),(ro,-0.28),(ro,0.28),(ri,0.5))):
            gear.append((cx+r*math.cos(a+f*da),cy+r*math.sin(a+f*da)))
    inner=[(cx+rb*math.cos(math.radians(a)),cy+rb*math.sin(math.radians(a))) for a in [a1-(a1-a0)*i/60 for i in range(61)]]
    gd="M"+" L".join(f"{x:.1f},{y:.1f}" for x,y in gear+inner)+" Z"
    if c["body"]: g.append(f'<circle cx="{cx}" cy="{cy}" r="{R-41}" fill="{c["body"]}"/>')
    g.append(f'<path d="{gd}" fill="{c["metal"]}"/>')
    if c["body"]: g.append(f'<circle cx="{cx}" cy="{cy}" r="{rb}" fill="{c["body"]}"/>')
    # fjell
    s=1.85; ox=cx-110*s; oy=24-8*s; by0=334; bh=76; wall=(by0+12-oy)/s
    g.append(mountain(c,ox,oy,s,wall=wall,sw=5.2))
    cap=104; b=gv_w(cap); w=b[2]-b[0]
    p,_=gv(c,cx-w/2-b[0],by0-16,cap); g.append(p)
    bn,_=banner(c,cx-R+48,by0,cx+R-62,by0+bh,"sykkel",stripes=False,tsize=0.64,inner=True); g.append(bn)
    # sykkel
    st=f'fill="none" stroke="{c["metal"]}" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"'
    yW=522; Rr=(250,yW); Fr=(390,yW); BB=(316,yW+4); Sa=(298,448); Hd=(370,444); Hb=(375,466)
    def L(*pts): return " ".join(f"{x},{y}" for x,y in pts)
    g.append(f'<circle cx="{Rr[0]}" cy="{yW}" r="46" {st}/><circle cx="{Fr[0]}" cy="{yW}" r="46" {st}/>')
    g.append(f'<polyline points="{L(Rr,BB,Sa,Rr)}" {st}/><polyline points="{L(Sa,Hd,Hb,BB)}" {st}/><polyline points="{L(Hb,Fr)}" {st}/>')
    g.append(f'<polyline points="{L(Sa,(294,434))}" {st}/><polyline points="{L((280,432),(306,432))}" {st}/>')
    g.append(f'<path d="M370,444 L372,434 Q376,428 388,431 Q398,437 393,452" {st}/>')
    g.append(f'<circle cx="{BB[0]}" cy="{BB[1]}" r="11" {st}/>')
    for h in (Rr,Fr): g.append(f'<circle cx="{h[0]}" cy="{h[1]}" r="5" fill="{c["metal"]}"/>')
    return 640,640,"\n".join(g)


# ---------- Kjedehjul (tannform som i originalen: flate tenner, runde daler) ----------
def _arc(cx,cy,r,a0,a1,n=6):
    return [(cx+r*math.cos(a0+(a1-a0)*k/n),cy+r*math.sin(a0+(a1-a0)*k/n)) for k in range(n+1)]
def ring_outline(cx,cy,Ro,n,depth=0.13):
    Rr=Ro*(1-depth); P=2*math.pi/n; pts=[]
    for i in range(n):
        a=-math.pi/2+i*P
        pts+=_arc(cx,cy,Ro,a-0.21*P,a+0.21*P,3)
        # flanke ned, rund dal, flanke opp
        mid=a+0.5*P; vr=(Ro-Rr)
        pts.append((cx+(Rr+vr*0.35)*math.cos(a+0.29*P),cy+(Rr+vr*0.35)*math.sin(a+0.29*P)))
        pts+=_arc(cx,cy,Rr,a+0.34*P,a+0.66*P,4)
        pts.append((cx+(Rr+vr*0.35)*math.cos(a+0.71*P),cy+(Rr+vr*0.35)*math.sin(a+0.71*P)))
    return "M"+" L".join(f"{x:.2f},{y:.2f}" for x,y in pts)+" Z"
def circle_d(cx,cy,r):
    return f"M{cx+r:.2f},{cy:.2f} A{r:.2f},{r:.2f} 0 1 0 {cx-r:.2f},{cy:.2f} A{r:.2f},{r:.2f} 0 1 0 {cx+r:.2f},{cy:.2f} Z"
def chainring(c, cx, cy, Ro, n=32, band=0.16, arms=5, color=None):
    """Kjedehjul som én sammensatt sti (evenodd), så det virker i én farge."""
    col=color or c["accent"]; d=[ring_outline(cx,cy,Ro,n)]
    Ri=Ro*(1-0.13-band)
    if not arms:
        d.append(circle_d(cx,cy,Ri))
    else:
        hub=Ro*0.26; aw=math.radians(9)  # armbredde i grader ved innerkanten
        for k in range(arms):
            a0=-math.pi/2+k*2*math.pi/arms+aw; a1=-math.pi/2+(k+1)*2*math.pi/arms-aw
            # «vindu» mellom armene: fra navet ut til ringen
            inner=_arc(cx,cy,hub+Ro*0.06,a0+0.12,a1-0.12,8); outer=_arc(cx,cy,Ri,a1,a0,12)
            d.append("M"+" L".join(f"{x:.2f},{y:.2f}" for x,y in inner+outer)+" Z")
        d.append(circle_d(cx,cy,Ro*0.15))
        for k in range(arms):
            a=-math.pi/2+(k+0.5)*2*math.pi/arms+math.pi/arms
            a=-math.pi/2+k*2*math.pi/arms
            d.append(circle_d(cx+(Ri-Ro*0.06)*math.cos(a),cy+(Ri-Ro*0.06)*math.sin(a),Ro*0.045))
    return f'<path d="{" ".join(d)}" fill="{col}" fill-rule="evenodd"/>'

def ikon_kjede(c):
    W=H=560; cx=cy=280; Ro=250
    g=[chainring(c,cx,cy,Ro,n=36,band=0.10,arms=0)]
    Ri=Ro*(1-0.13-0.10); w=Ri*1.62; h=w/aspect("GV")
    p,_=gv(c,cx-w/2,cy+h/2,h); g.append(p)
    return W,H,"\n".join(g)
def liggende_kjede(c):
    cap=100; Ro=82; cx=Ro+6; cy=Ro+6; base=cy+cap/2
    g=[chainring(c,cx,cy,Ro,n=40,band=0.12,arms=5,color=c["metal"] if not c["mono"] else None)]
    gx=cx+Ro+30; p,w=gv(c,gx,base,cap); g.append(p)
    bx0=gx+w+24; bh=cap*0.98; by1=base+2; by0=by1-bh
    tw=aspect("sykkel")*bh*0.56*1.42
    bn,_=banner(c,bx0,by0,bx0+tw+bh*0.75,by1,"sykkel",stripes=True,sides=(1,)); g.append(bn)
    W=bx0+tw+bh*0.75+bh*1.35; H=max(base+14,cy+Ro+6)
    return W,H,"\n".join(g)
def kjedelinje(c):
    # et kjede som rett linje, med «GV sykkel» til høyre (til topp og bunn av faktura og brev)
    cap=66; base=cap+10; cyc=base-cap*0.5; pitch=24; ph=cap*0.30; links=13; g=[]; x=4
    for i in range(links):
        L=pitch*1.55 if i%2==0 else pitch*1.2; h=ph if i%2==0 else ph*0.74
        r=h/2; x0=x; x1=x+L
        d=(f"M{x0+r:.2f},{cyc-r:.2f} L{x1-r:.2f},{cyc-r:.2f} A{r:.2f},{r:.2f} 0 0 1 {x1-r:.2f},{cyc+r:.2f} "
           f"L{x0+r:.2f},{cyc+r:.2f} A{r:.2f},{r:.2f} 0 0 1 {x0+r:.2f},{cyc-r:.2f} Z")
        if i%2==0: d+=" "+circle_d(x0+r,cyc,r*0.42)+" "+circle_d(x1-r,cyc,r*0.42)
        g.append(f'<path d="{d}" fill="{c["line"]}" fill-rule="evenodd"/>')
        x=x1-pitch*0.32
    tx=x+pitch*0.32+cap*0.45
    p1,w1=gv(c,tx,base,cap); p2,w2=syk(c,tx+w1+cap*0.22,base,cap*0.80,c["accent"])
    g.append(p1+p2)
    return tx+w1+cap*0.22+w2+8, base+cap*0.8*(1/ASC-1)+8, "\n".join(g)
def stablet_drivverk(c):
    W=760; g=[]; cap=170; w=aspect("GV")*cap; gx=(W-w)/2
    p,_=gv(c,gx,30+cap,cap); g.append(p)
    by0=30+cap+16; bh=104
    bn,_=banner(c,70,by0,W-90,by0+bh,"sykkel",stripes=False,tsize=0.64,inner=True); g.append(bn)
    dw=W-90; dh=dw/aspect("drivverk"); d,_=word("drivverk",(W-dw)/2,by0+bh+14,dh,"top")
    g.append(f'<path d="{d}" fill="{c["metal"]}" fill-rule="evenodd"/>')
    return W,by0+bh+14+dh+20,"\n".join(g)


def chain(col, x0, x1, cy, ph):
    """Rett kjede fra x0 til x1, sentrert på cy, med høyde ph. Antall ledd tilpasses bredden."""
    pitch=ph*1.15; step=lambda i:(pitch*1.55 if i%2==0 else pitch*1.2)-pitch*0.32
    n=1
    while sum(step(i) for i in range(n+2))+pitch*0.32<=x1-x0: n+=2
    tot=sum(step(i) for i in range(n))+pitch*0.32; k=(x1-x0)/tot
    g=[]; x=x0
    for i in range(n):
        L=(pitch*1.55 if i%2==0 else pitch*1.2)*k; h=ph if i%2==0 else ph*0.74; r=min(h/2,L/2)
        a,b=x,x+L
        d=(f"M{a+r:.2f},{cy-r:.2f} L{b-r:.2f},{cy-r:.2f} A{r:.2f},{r:.2f} 0 0 1 {b-r:.2f},{cy+r:.2f} "
           f"L{a+r:.2f},{cy+r:.2f} A{r:.2f},{r:.2f} 0 0 1 {a+r:.2f},{cy-r:.2f} Z")
        if i%2==0: d+=" "+circle_d(a+r,cy,r*0.42)+" "+circle_d(b-r,cy,r*0.42)
        g.append(f'<path d="{d}" fill="{col}" fill-rule="evenodd"/>')
        x=b-pitch*0.32*k
    return "\n".join(g)
def kjede_over(c):
    cap=100; base=cap+10; ph=cap*0.20; gap=cap*0.09
    p1,w1=gv(c,10,base,cap); sx=10+w1+cap*0.20
    A=cap-ph-gap; p2,w2=syk(c,sx,base,A,c["accent"])
    ch=chain(c["metal"] if not c["mono"] else c["line"], sx+A*0.10, sx+w2, base-cap+ph/2, ph)
    return sx+w2+10, base+A*(1/ASC-1)+10, p1+"\n"+p2+"\n"+ch
def kjede_under(c):
    cap=100; base=cap+10; ph=cap*0.20; gap=cap*0.05
    p1,w1=gv(c,10,base,cap); sx=10+w1+cap*0.20
    A=(cap-gap-ph)/(1/ASC); sb=base-cap+A
    p2,w2=syk(c,sx,sb,A,c["accent"])
    ch=chain(c["metal"] if not c["mono"] else c["line"], sx, sx+w2-A*0.10, base-ph/2, ph)
    return sx+w2+10, base+10, p1+"\n"+p2+"\n"+ch


# ---------- Runde merker etter hovedkonseptet (GV, bånd, drivverk), med og uten fjell ----------
RCX,RCY,ROUT,RIN=624.2,622.6,517.8,495.0
def rundt_ny(c, fjell):
    g=[]; dy=0 if fjell else -158; X0=RCX-ROUT-4; Y0=RCY-ROUT-4
    T=lambda name: orig(name,-X0,-Y0+dy)
    cx,cy=RCX-X0,RCY-Y0
    if not c["mono"]: g.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{ROUT:.2f}" fill="{BLACK}"/>')
    g.append(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{(ROUT+RIN)/2:.2f}" fill="none" stroke="{c["accent"]}" stroke-width="{ROUT-RIN:.2f}"/>')
    if fjell:
        if c["mono"]:
            g.append(f'<path d="{T("fjell_lilla")} {T("fjell_solv")} {T("fjell_hvit")}" fill="{c["accent"]}" fill-rule="nonzero"/>')
        else:
            g.append(f'<path d="{T("fjell_lilla")}" fill="{PURPLE}" fill-rule="evenodd"/>')
            g.append(f'<path d="{T("fjell_solv")}" fill="{SILVER}" fill-rule="evenodd"/>')
            g.append(f'<path d="{T("fjell_hvit")}" fill="{WHITE}" fill-rule="evenodd"/>')
    gvd=orig("GV",-X0,-Y0+dy); syd=orig("sykkel",-X0,-Y0+dy); bd=orig("banner",-X0,-Y0+dy); dvd=orig("drivverk",-X0,-Y0+dy)
    if c["mono"]:
        g.append(f'<path d="{gvd}" fill="{c["accent"]}" fill-rule="evenodd"/>')
        g.append(f'<path d="{bd}" fill="{c["accent"]}" fill-rule="evenodd"/>')
        g.append(f'<path d="{dvd}" fill="{c["accent"]}" fill-rule="evenodd"/>')
    else:
        g.append(f'<path d="{gvd}" fill="{WHITE}" fill-rule="evenodd"/>')
        g.append(f'<path d="{bd}" fill="{PURPLE}" fill-rule="evenodd"/>')
        g.append(f'<path d="{syd}" fill="{WHITE}" fill-rule="evenodd"/>')
        g.append(f'<path d="{dvd}" fill="{SILVER}" fill-rule="evenodd"/>')
    side=2*ROUT+8
    return side,side,"\n".join(g)
ROUND_SCHEMES={"farge":dict(SCHEMES["farge-mork"]),"hvit":SCHEMES["hvit"],"sort":SCHEMES["sort"],"lilla":SCHEMES["lilla"]}

VARIANTS={"stablet":stablet,"stablet-drivverk":stablet_drivverk,"liggende":liggende_kjede,"ordmerke":ordmerke,"kjedelinje":kjedelinje,"kjede-over":kjede_over,"kjede-under":kjede_under,"ikon":ikon_kjede}
os.makedirs(OUT,exist_ok=True); index=[]
for vn,fn in VARIANTS.items():
    for sn,c in SCHEMES.items():
        W,H,body=fn(c); name=f"gv-sykkel-{vn}-{sn}"
        open(f"{OUT}/{name}.svg","w").write(svg(W,H,body,f"GV sykkel, {vn}, {sn}"))
        index.append({"name":name,"variant":vn,"scheme":sn,"w":round(W),"h":round(H),"bg":c["bg"]})
for vn,fj in (("rundt-drivverk-fjell",True),("rundt-drivverk",False)):
    for sn,c in ROUND_SCHEMES.items():
        W,H,body=rundt_ny(c,fj); name=f"gv-sykkel-{vn}-{sn}"
        open(f"{OUT}/{name}.svg","w").write(svg(W,H,body,f"GV sykkel, {vn}, {sn}"))
        index.insert(0,{"name":name,"variant":vn,"scheme":sn,"w":round(W),"h":round(H),"bg":"#1a1a22" if sn in ("farge","hvit") else WHITE})
json.dump(index,open(f"{OUT}/index.json","w"),indent=1)
print(len(index),"filer")
