import sys, json
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
f=instantiateVariableFont(TTFont(sys.argv[1]),{"wght":900},overlap=OverlapMode.REMOVE)
gs=f.getGlyphSet(); cmap=f.getBestCmap(); upm=f["head"].unitsPerEm
def text(s, track=0):
    sc=100/upm; x=0; parts=[]; bp=BoundsPen(gs)
    for ch in s:
        if ch==" ": x+=f["hmtx"][cmap[32]][0]*sc+track; continue
        g=cmap[ord(ch)]; pen=SVGPathPen(gs); m=(sc,0,0,-sc,x,0)
        gs[g].draw(TransformPen(pen,m)); gs[g].draw(TransformPen(bp,m))
        parts.append(pen.getCommands()); x+=f["hmtx"][g][0]*sc+track
    return {"d":" ".join(parts),"bounds":bp.bounds}
out={k:text(s,t) for k,(s,t) in {"GV":("GV",2),"sykkel":("sykkel",1),"SYKKEL":("SYKKEL",4),"GVSYKKEL":("GV SYKKEL",4)}.items()}
json.dump(out,open(sys.argv[2],"w"))
for k,v in out.items(): print(k,[round(b,1) for b in v["bounds"]])
