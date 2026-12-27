# python layout.py "LINE 1." "LINE 2." <turn frame> : caption letters -> edit/captions.json (both lines <= 32 characters)
import json,sys
l1,l2,turn=sys.argv[1],sys.argv[2],int(sys.argv[3])
from fontTools.ttLib import TTFont
f=TTFont('edit/NovaSquare.ttf'); u=f['head'].unitsPerEm; cm=f.getBestCmap(); hm=f['hmtx']; cap=f['OS/2'].sCapHeight or 0
gs=f.getGlyphSet()
from fontTools.pens.boundsPen import BoundsPen
b=BoundsPen(gs); gs[cm[ord('H')]].draw(b); cap=b.bounds[3]; hh=f['hhea']; asc=hh.ascent; desc=-hh.descent; gap=hh.lineGap
print('upm',u,'cap',cap,'asc',asc,desc,gap)
def line(t,cappx,track,base):
    size=cappx*u/cap; w=[hm[cm[ord(c)]][0]/u*size+track for c in t]; tot=sum(w)-track; x=540-tot/2; out=[]
    for c,a in zip(t,w):
        if c!=' ': out.append(dict(c=c,x=round(x,2),w=round(a+20,1),i=len(out)))
        x+=a
    k=[i for i,c in enumerate(t) if c!=' ']
    for o,i in zip(out,k): o['i']=i
    print(t,round(tot),'px size',round(size,1)); return dict(size=round(size,2),base=base,chars=out)
json.dump(dict(asc=asc/u,desc=desc/u,turn=turn,fade=412,l1=line(l1,29,8,356),l2=line(l2,29,8,414),wm=line('UNSAID',17,30,1572)),open('edit/captions.json','w'))
