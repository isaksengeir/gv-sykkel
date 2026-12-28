# Sporer fjellene (tre fargelag) og båndet fra originalen.
import sys, json, numpy as np, potrace
from PIL import Image
from scipy import ndimage as nd
src,out=sys.argv[1],sys.argv[2]; K=4
img=Image.open(src).convert("RGB"); im=np.array(img).astype(float)
r,g,b=im[...,0],im[...,1],im[...,2]; mx=im.max(2); mn=im.min(2)
purple=(b>60)&(b>r+20)&(b>g+40)
white=(mn>200)
silver=(mx>95)&(mx-mn<35)&~white
blob=mx>70; blob[470:]=False
lab,_=nd.label(blob); sizes=nd.sum(blob,lab,range(1,lab.max()+1)); mid=int(np.argmax(sizes))+1
# fjellet er den største klumpen som ikke er den ytre ringen: velg klumpen som inneholder hovedtoppen
peak=lab[200,627] or mid
mount=nd.binary_dilation(lab==peak,iterations=2)
plab,_=nd.label(purple); ring_id=plab[110,627] if plab[110,627] else plab[623,110]
banner=purple.copy(); banner[:650]=False; banner[830:]=False
yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]]; banner&=np.hypot(xx-624.2,yy-622.6)<490
bl,_=nd.label(banner); bid=int(np.argmax(nd.sum(banner,bl,range(1,bl.max()+1))))+1
yy2,xx2=np.mgrid[0:im.shape[0],0:im.shape[1]]; rad=np.hypot(xx2-624.2,yy2-622.6)
pm=purple&(rad<490)&(yy2<662); pml,_=nd.label(pm); pid=int(np.argmax(nd.sum(pm,pml,range(1,pml.max()+1))))+1
layers={"fjell_lilla":(pml==pid),"fjell_solv":silver&mount,"fjell_hvit":white&mount,"banner":(bl==bid)}
# ringmål
cx,cy=624.2,622.6; rr=np.arange(380,540)
prof=[purple[int(cy),int(cx-x)] for x in rr]; inner=rr[np.argmax(prof)]; print("ring indre radius ca.",inner)
res={}
for name,m in layers.items():
    m=nd.binary_dilation(m,iterations=1) if name.startswith("fjell") else m
    ys,xs=np.where(m); pad=4; x0,x1,y0,y1=xs.min()-pad,xs.max()+pad,ys.min()-pad,ys.max()+pad
    big=Image.fromarray((m[y0:y1,x0:x1]*255).astype(np.uint8)).resize(((x1-x0)*K,(y1-y0)*K),Image.BICUBIC)
    bm=np.array(big)>127
    pl=potrace.Bitmap(~bm).trace(turdsize=12,alphamax=1.0,opticurve=True,opttolerance=0.2)
    curves=[]
    for c in pl:
        segs=[]
        for s in c.segments:
            if s.is_corner: segs.append(["L",[s.c.x,s.c.y],[s.end_point.x,s.end_point.y]])
            else: segs.append(["C",[s.c1.x,s.c1.y],[s.c2.x,s.c2.y],[s.end_point.x,s.end_point.y]])
        curves.append({"start":[c.start_point.x,c.start_point.y],"segs":segs})
    fix=lambda p:[x0+p[0]/K,y0+p[1]/K]
    for c in curves: c["start"]=fix(c["start"]); c["segs"]=[[s[0]]+[fix(p) for p in s[1:]] for s in c["segs"]]
    allp=[c["start"] for c in curves]+[p for c in curves for s in c["segs"] for p in s[1:]]
    res[name]={"curves":curves,"bounds":[min(p[0] for p in allp),min(p[1] for p in allp),max(p[0] for p in allp),max(p[1] for p in allp)]}
    print(name,len(curves),[round(v) for v in res[name]["bounds"]])
T=json.load(open(out)); T.update(res); json.dump(T,open(out,"w"))
