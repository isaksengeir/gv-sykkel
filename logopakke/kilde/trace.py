# Sporer «GV» og «sykkel» fra originalmerket til vektor, uten å endre formen.
import sys, json, numpy as np, potrace
from PIL import Image
from scipy import ndimage as nd
src,out=sys.argv[1],sys.argv[2]; K=4
img=Image.open(src).convert("RGB"); im=np.array(img).astype(int)
r,g,b=im[...,0],im[...,1],im[...,2]
white=(r>170)&(g>170)&(b>170)&(abs(r-b)<40)
lab,_=nd.label(white)
groups={"GV":[1302,1303],"sykkel":[1459,1460,1456,1458,1461,1457]}
mx=im.max(2); mn=im.min(2); silver=(mx>110)&(mx-mn<35); silver[:800]=False
slab,_=nd.label(silver)
big=max(range(1,slab.max()+1),key=lambda i:(slab==i).sum())
lum=np.array(img.convert("L"))
res={}
groups["drivverk"]=None
for name,ids in groups.items():
    m=(slab==big) if ids is None else np.isin(lab,ids); ys,xs=np.where(m); pad=6
    x0,x1,y0,y1=xs.min()-pad,xs.max()+pad,ys.min()-pad,ys.max()+pad
    keep=nd.binary_dilation(m,iterations=3)[y0:y1,x0:x1]
    crop=Image.fromarray(lum[y0:y1,x0:x1]).resize(((x1-x0)*K,(y1-y0)*K),Image.BICUBIC)
    keepK=np.array(Image.fromarray(keep.astype(np.uint8)*255).resize(crop.size,Image.NEAREST))>0
    bm=np.array(crop)>(110 if ids is None else 165)
    bm&=keepK
    pl=potrace.Bitmap(~bm).trace(turdsize=8,alphamax=1.0,opticurve=True,opttolerance=0.2)
    curves=[]
    for c in pl:
        segs=[]
        for s in c.segments:
            if s.is_corner: segs.append(["L",[s.c.x,s.c.y],[s.end_point.x,s.end_point.y]])
            else: segs.append(["C",[s.c1.x,s.c1.y],[s.c2.x,s.c2.y],[s.end_point.x,s.end_point.y]])
        curves.append({"start":[c.start_point.x,c.start_point.y],"segs":segs})
    def fix(p): return [x0+p[0]/K, y0+p[1]/K]
    for c in curves:
        c["start"]=fix(c["start"]); c["segs"]=[[s[0]]+[fix(p) for p in s[1:]] for s in c["segs"]]
    allp=[c["start"] for c in curves]+[p for c in curves for s in c["segs"] for p in s[1:]]
    xs_=[p[0] for p in allp]; ys_=[p[1] for p in allp]
    res[name]={"curves":curves,"bounds":[min(xs_),min(ys_),max(xs_),max(ys_)]}
    print(name,len(curves),"kurver",[round(v) for v in res[name]["bounds"]])
json.dump(res,open(out,"w"))
