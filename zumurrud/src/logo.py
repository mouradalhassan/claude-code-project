"""شعار زمرد: إيد لابسة خاتم الزمرد، طالعة من كمّ مطرّز عليه الاسم."""
from band import *; import trace_inks as T, pickle, os
from paths import BUILD, SOURCES
from PIL import Image, ImageDraw, ImageFilter
C=dict(em="#0E4436",em2="#1B5B49",kark="#7B1431",gyp="#EEF0E8",brass="#A67C41")
CUT={"full":("hand-full.webp",3828),"simple":("hand-simple.webp",3452)}
def cached(n,f):
    p=BUILD/f"{n}.pkl"
    if not os.path.exists(p): pickle.dump(f(),open(p,"wb"))
    return pickle.load(open(p,"rb"))
def _hand(kind):
    im,cut=CUT[kind]; g,r,sz=T.inks(SOURCES/im); g[cut:]=False; r[cut:]=False
    a=g|r; a[cut-14:cut,900:2950 if kind=="full" else 2300]=True if kind=="full" else a[cut-14:cut,900:2300]
    if kind=="simple": a[cut-14:cut,1330:2260]=True                      # سكّر المعصم للظل
    k=4; m=Image.fromarray((a*255).astype("uint8")).resize((sz[0]//k,sz[1]//k),Image.BOX).point(lambda v:255 if v>40 else 0).filter(ImageFilter.MaxFilter(5))
    ImageDraw.floodfill(m,(2,2),128); s=np.asarray(m)!=128
    s=Image.fromarray((s*255).astype("uint8")).filter(ImageFilter.MinFilter(9)).resize(sz,Image.LANCZOS); s=np.asarray(s)>128; s=s.copy(); s[cut:]=False; s|=r
    lf=None
    if kind=="simple":                                                    # الورقة والساق: بينقلبوا فاتح على الغامق
        q=[(1085,600),(1250,578),(1312,548),(1372,462),(1386,478),(1352,600),(1336,700),(1317,842),(1180,950),(1085,950)]
        z=Image.new("L",sz,0); ImageDraw.Draw(z).polygon([((x-980)*4.1354,y*4.1354) for x,y in q],fill=255); z=np.asarray(z)>0
        lf=T.trace(g&z,sz,"leaf",turd=30); s=s&~z
    return T.trace(g,sz,kind+"_g",turd=30),T.trace(r,sz,kind+"_r",turd=30),T.trace(s,sz,kind+"_s",turd=400),lf
def orn():
    m=np.asarray(Image.open(SOURCES/"vines.webp").convert("L").resize((2352*2,1008*2),Image.LANCZOS)); k=(m<128)[150:1870,:]
    return T.trace(k,(k.shape[1],k.shape[0]),"orn",turd=40),k.shape
def pose(dx=78,dy=92,zx=-30):
    g,mra=name(); return [affinity.translate(g["d"],dx,dy),mra,affinity.translate(g["z"],zx,0)]
def cutbox(x,y,w,h,c): return f"M{x+c} {y}H{x+w-c}L{x+w} {y+c}V{y+h-c}L{x+w-c} {y+h}H{x+c}L{x} {y+h-c}V{y+c}Z"
def band(x,y,w,h,vines=True,fill=None,ink=None,vine=None,c=190,k=.80,uid="b"):
    """قصّة الزمرد: مستطيل بزوايا مقصوصة"""
    fill,ink,vine=fill or C["em"],ink or C["gyp"],vine or C["em2"]; t8=.4142
    o=[f'<path d="{cutbox(x,y,w,h,c)}" fill="{fill}"/>']; ins=lambda q:cutbox(x+q,y+q,w-2*q,h-2*q,c-q*2*(1-1/2**.5)*1.0)
    if vines:
        (d,t),(oh,ow)=cached("orn",orn); s=h*.94/oh; ox=x+w/2-ow/2*s; oy=y+h/2-oh*s/2
        o.append(f'<clipPath id="{uid}"><path d="{ins(72)}"/></clipPath><g clip-path="url(#{uid})"><path transform="translate({ox:.1f} {oy:.1f}) scale({s:.4f}) {t}" d="{d}" fill="{vine}"/></g>')
        o.append(f'<path d="{ins(42)}" fill="none" stroke="{ink}" stroke-width="10"/><path d="{ins(66)}" fill="none" stroke="{ink}" stroke-width="4"/>')
    else: o.append(f'<path d="{ins(52)}" fill="none" stroke="{ink}" stroke-width="20"/>')
    P=fit(pose(),w*.82,h*k,x+w/2,-(y+h/2)-4); D="".join(to_path(p.buffer(0),step=5,err=.7,corner=30) for p in P)
    if vines: o.append(f'<path d="{D}" fill="{fill}" stroke="{fill}" stroke-width="70" stroke-linejoin="round"/>')
    o.append(f'<path d="{D}" fill="{ink}"/>'); return "".join(o)
def band_mono(x,y,w,h,fill,c=190,k=.80):
    ins=lambda q:cutbox(x+q,y+q,w-2*q,h-2*q,c-q*2*(1-1/2**.5)); P=unary_union([p.buffer(0) for p in fit(pose(),w*.82,h*k,x+w/2,-(y+h/2)-4)])
    return f'<path fill-rule="evenodd" d="{cutbox(x,y,w,h,c)}{ins(42)}{ins(62)}{to_path(P,step=5,err=.7,corner=30)}" fill="{fill}"/>'
def _neg(kind):
    """الظل ناقص الحبر: للنسخة البيضا على الغامق"""
    im,cut=CUT[kind]; g,r,sz=T.inks(SOURCES/im); g[cut:]=False; r[cut:]=False; (_,_),(_,_),(s,t),lf=cached("hand_"+kind,lambda:_hand(kind))
    import subprocess
    m=np.asarray(Image.open(BUILD/f"{kind}_s.pbm").convert("L"))<128
    if kind=="simple": z=np.asarray(Image.open(BUILD/"leaf.pbm").convert("L"))<128; return T.trace(((m|r)&~g)|z,sz,kind+"_n",turd=30)
    return T.trace(m&~g&~r,sz,kind+"_n",turd=30)
def logo(kind="full",dark=False,mono=None):
    (g,t),(r,_),(s,_),lf=cached("hand_"+kind,lambda:_hand(kind)); G,R=(mono,mono) if mono else (C["em"],C["kark"]); o=[]
    if dark: o.append(f'<path transform="{t}" d="{s}" fill="{C["gyp"]}"/>')
    o.append(f'<path transform="{t}" d="{g}" fill="{G}"/><path transform="{t}" d="{r}" fill="{R}"/>')
    if dark and lf: o.append(f'<path transform="{t}" d="{lf[0]}" fill="{C["gyp"]}"/>')
    bx=(610,3822,2732,1354) if kind=="full" else (430,3446,2810,1420)
    kw=dict(fill=C["gyp"],ink=C["em"],vine="#D3DBD0") if dark else {}
    if mono:
        if mono.lower() in ("#fff","#ffffff",C["gyp"].lower()): (n,t)=cached("neg_"+kind,lambda:_neg(kind)); o=[f'<path transform="{t}" d="{n}" fill="{mono}"/>']
        o.append(band_mono(*bx,mono,k=.80 if kind=="full" else .82))
    else: o.append(band(*bx,vines=kind=="full",k=.80 if kind=="full" else .82,uid=f"b{kind}{int(dark)}",**kw))
    vb="410 330 3132 4960" if kind=="full" else "350 330 2970 4640"
    return "".join(o),vb
def svg(*a,h=None,**k):
    d,vb=logo(*a,**k); return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{f" height={chr(34)}{h}{chr(34)}" if h else ""}>{d}</svg>'
