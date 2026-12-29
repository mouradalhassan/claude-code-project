"""الكمّ المطرّز (الطراز): توريق + اسم زمرد فوقه بهالة فاضية حواليه."""
from paths import FONTS
from nib import *
import uharfbuzz as hb, re
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.basePen import BasePen
class Flat(BasePen):
    def __init__(s,gs,t): super().__init__(gs); s.t=t; s.c=[]
    def f(s,p): return (s.t[0]+p[0],s.t[1]+p[1])
    def _moveTo(s,p): s.c.append([s.f(p)])
    def _lineTo(s,p): s.c[-1].append(s.f(p))
    def _curveToOne(s,a,b,c):
        p0=s.c[-1][-1]; a,b,c=map(s.f,(a,b,c))
        for i in range(1,25):
            t=i/24; s.c[-1].append(tuple((1-t)**3*p0[k]+3*(1-t)**2*t*a[k]+3*(1-t)*t*t*b[k]+t**3*c[k] for k in (0,1)))
def shape(P,text,sub={},feat={}):
    """كل حرف كشكل هندسي منفصل حتى نقدر نحركه ونعدّله"""
    f=TTFont(P); gs=f.getGlyphSet(); o=f.getGlyphOrder(); font=hb.Font(hb.Face(hb.Blob.from_file_path(P)))
    b=hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(font,b,feat); x=0; out=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        g=sub.get(o[i.codepoint],o[i.codepoint]); pen=Flat(gs,(x+p.x_offset,p.y_offset)); gs[g].draw(pen); x+=p.x_advance
        pos,neg=[],[]
        for c in pen.c:
            if len(c)>2:
                a=sum(p[0]*q[1]-q[0]*p[1] for p,q in zip(c,c[1:]+c[:1])); (pos if a>0 else neg).append(Polygon(c).buffer(0))
        U,D=(pos,neg) if sum(p.area for p in pos)>sum(p.area for p in neg) else (neg,pos)
        geo=unary_union(U).difference(unary_union(D)) if D else unary_union(U)
        out.append((g,geo))
    return out
def fit(gs,w,h,cx,cy):
    u=unary_union(gs); x0,y0,x1,y1=u.bounds; s=min(w/(x1-x0),h/(y1-y0))
    return [affinity.translate(affinity.scale(g,s,s,origin=(0,0)),cx-s*(x0+x1)/2,cy-s*(y0+y1)/2) for g in gs]

def name():
    """زمرد: ثلث جلي ممدود، الدال مرفوعة فوق ديل الراء، والزاي مقرّبة"""
    g=dict(zip("d r t m z".split(),[x[1] for x in shape(str(FONTS/"ThuluthJaliHur-Bold.ttf"),"زمــرد")]))
    mra=unary_union([g["r"],g["t"],g["m"]]).buffer(4).buffer(-4)
    return g,mra
