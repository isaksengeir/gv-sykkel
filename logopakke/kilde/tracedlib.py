import json, os
T=json.load(open(os.path.join(os.path.dirname(__file__),"traced.json")))
def word(name, x, y, height, anchor="baseline"):
    """Sporet ord plassert med venstre kant x, og bunn (anchor=bottom) eller topp (top) ved y, skalert til gitt høyde."""
    t=T[name]; bx0,by0,bx1,by1=t["bounds"]; s=height/(by1-by0)
    oy = y-height if anchor in ("bottom","baseline") else y
    F=lambda p: f"{x+(p[0]-bx0)*s:.2f},{oy+(p[1]-by0)*s:.2f}"
    d=[]
    for c in t["curves"]:
        d.append("M"+F(c["start"]))
        for sg in c["segs"]:
            d.append(("L"+F(sg[1])+" L"+F(sg[2])) if sg[0]=="L" else ("C"+F(sg[1])+" "+F(sg[2])+" "+F(sg[3])))
        d.append("Z")
    return " ".join(d), (bx1-bx0)*s
def aspect(name): b=T[name]["bounds"]; return (b[2]-b[0])/(b[3]-b[1])
def orig(name, ox=0.0, oy=0.0, s=1.0):
    """Sporet form i originalens koordinater, flyttet (ox,oy) og skalert s."""
    F=lambda p: f"{ox+p[0]*s:.2f},{oy+p[1]*s:.2f}"; d=[]
    for c in T[name]["curves"]:
        d.append("M"+F(c["start"]))
        for sg in c["segs"]:
            d.append(("L"+F(sg[1])+" L"+F(sg[2])) if sg[0]=="L" else ("C"+F(sg[1])+" "+F(sg[2])+" "+F(sg[3])))
        d.append("Z")
    return " ".join(d)
