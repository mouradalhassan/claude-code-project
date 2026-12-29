"""النظام البصري: رسمات المشروبات، نسخ الشعار الباقية، الأيقونة، والزخارف."""
import numpy as np, math, sys
from PIL import Image, ImageDraw, ImageFilter
import trace_inks as T
from logo import C, cached, band, cutbox, pose, fit, to_path, svg, logo, orn, affinity, unary_union
from band import name
from paths import ROOT, SOURCES
from concurrent.futures import ProcessPoolExecutor
def _ink(src,up=2,close=5):
    g,r,sz=T.inks(SOURCES/src,up=up,full=True); a=g|r; k=4
    m=Image.fromarray((a*255).astype("uint8")).resize((sz[0]//k,sz[1]//k),Image.BOX).point(lambda v:255 if v>40 else 0).filter(ImageFilter.MaxFilter(close))
    ImageDraw.floodfill(m,(2,2),128); s=Image.fromarray(((np.asarray(m)!=128)*255).astype("uint8")).filter(ImageFilter.MinFilter(close+2)).resize(sz,Image.LANCZOS); s=(np.asarray(s)>128)|r
    ys,xs=np.where(a); p=30; vb=(int(xs.min())-p,int(ys.min())-p,int(xs.max()-xs.min())+2*p,int(ys.max()-ys.min())+2*p)
    n=str(src)[:-5]; return T.trace(g,sz,n+"_g",turd=18),T.trace(r,sz,n+"_r",turd=18),T.trace(s,sz,n+"_s",turd=300),vb
def drink(n,dark=False,G=None,K=None):
    (g,t),(r,_),(s,_),vb=cached("drink_"+n,lambda:_ink(f"drink-{n}.webp"))
    o=(f'<path transform="{t}" d="{s}" fill="{C["gyp"]}"/>' if dark else "")+f'<path transform="{t}" d="{g}" fill="{G or C["em"]}"/><path transform="{t}" d="{r}" fill="{K or C["kark"]}"/>'
    return o,vb
def wrap(d,vb,**k): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{" ".join(map(str,vb))}"{"".join(f" {a}={chr(34)}{b}{chr(34)}" for a,b in k.items())}>{d}</svg>'
# ---- نسخ الشعار الباقية
def wordmark(dark=False,vines=True):
    kw=dict(fill=C["gyp"],ink=C["em"],vine="#D3DBD0") if dark else {}
    return band(0,0,2732,1354,vines=vines,uid=f"w{int(dark)}{int(vines)}",**kw),(0,0,2732,1354)
def word(fill): 
    P=fit(pose(),1000,560,500,-290); D="".join(to_path(p.buffer(0),step=3,err=.35,corner=30) for p in P); u=unary_union(P).bounds
    return f'<path d="{D}" fill="{fill}"/>',(u[0]-6,-u[3]-6,u[2]-u[0]+12,u[3]-u[1]+12)
def icon(fill,ink):
    """الأيقونة: حرف الزاي جوّا حجر الزمرد"""
    z=[affinity.translate(name()[0]["z"],0,0)]; z=fit(z,300,600,500,-500); D="".join(to_path(p,step=3,err=.4,corner=30) for p in z)
    f=lambda q,c:cutbox(q,q,1000-2*q,1000-2*q,c)
    corner="".join(f'M{a} {b}L{c} {d}' for a,b,c,d in ((270,20,300,92),(730,20,700,92),(980,270,908,300),(980,730,908,700),(730,980,700,908),(270,980,300,908),(20,730,92,700),(20,270,92,300)))
    return f'<path d="{f(20,250)}" fill="{fill}"/><path d="{f(92,208)}" fill="none" stroke="{ink}" stroke-width="16"/><path d="{corner}" stroke="{ink}" stroke-width="12"/><path d="{D}" fill="{ink}"/>',(0,0,1000,1000)
# ---- الزخارف
def vine_tile():
    """توريق الكركديه: فترة كاملة من سعفة لسعفة، والصف التاني مزاح نص فترة"""
    m=np.asarray(Image.open(SOURCES/"vines.webp").convert("L").resize((4704,2016),Image.LANCZOS))<128
    q=m[150:1850,2352:4704].copy(); h,w=q.shape; ov=120
    q[:,:12]=q[:,:12]|q[:,-12:]; out=np.zeros((2*(h-ov),w),bool)
    for k in (0,1):
        r=np.roll(q,k*w//2,1); ys=(np.arange(h)+k*(h-ov))%out.shape[0]; out[ys]|=r
    return T.trace(out,(w,out.shape[0]),"vtile",turd=40),out.shape
def vines(w,h,color,scale=.12,uid="v",strip=False):
    """تعبئة مساحة بالتوريق"""
    if strip:                                                       # إفريز: صف واحد
        (d,t),(oh,ow)=cached("orn",orn); s=h/oh; pw=ow/2*s
        return f'<defs><pattern id="{uid}" width="{pw:.3f}" height="{h}" patternUnits="userSpaceOnUse" x="{w/2-pw/2:.2f}"><g transform="scale({s:.5f})"><path transform="{t}" d="{d}" fill="{color}"/></g></pattern></defs><rect width="{w}" height="{h}" fill="url(#{uid})"/>'
    (d,t),(th,tw)=cached("vtile2",vine_tile)
    return f'<defs><pattern id="{uid}" width="{tw}" height="{th}" patternUnits="userSpaceOnUse" patternTransform="translate({w/2-tw*scale/2:.2f} 0) scale({scale})"><path transform="{t}" d="{d}" fill="{color}"/></pattern></defs><rect width="{w}" height="{h}" fill="url(#{uid})"/>'
def zellige(w,h,line,scale=1.0,uid="z",acc=None):
    """زليج الخاتم بخط رفيع: نجمة ثمانية وصليب، وبقلب كل نجمة حجر الزمرد"""
    from geom import star, ngon
    P=lambda g,cx,cy:"M"+"L".join(f"{x+cx:.2f} {cy-y:.2f}" for x,y in list(g.exterior.coords)[:-1])+"Z"
    R=100; st=star(R); a,b="",""
    for cx,cy in ((0,0),(200,0),(0,200),(200,200)): a+=P(st,cx,cy); b+=P(st.buffer(-9,join_style=2),cx,cy)
    from shapely.geometry import box
    cr=box(0,0,200,200)
    for cx,cy in ((0,0),(200,0),(0,200),(200,200)): cr=cr.difference(affinity.translate(st,cx,cy))
    g=cr.buffer(-9,join_style=2); c=P(g,0,200)
    from shapely.geometry import Point
    petal=affinity.scale(Point(0,15).buffer(15,16),.52,1,origin=(0,0))      # زهرة رباعية بقلب الصليب
    c+="".join(P(affinity.rotate(affinity.translate(petal,0,5),90*k+45,origin=(0,0)),100,100) for k in range(4))+P(Point(0,0).buffer(4.2,12),100,100)
    o,i=ngon(8,52,22.5),ngon(8,40,22.5); f=""
    for cx,cy in ((0,0),(200,0),(0,200),(200,200)):
        f+=P(o,cx,cy)+P(i,cx,cy)+"".join(f"M{p[0]+cx:.2f} {cy-p[1]:.2f}L{q[0]+cx:.2f} {cy-q[1]:.2f}" for p,q in zip(list(o.exterior.coords)[:8],list(i.exterior.coords)[:8]))
    return f'<defs><pattern id="{uid}" width="200" height="200" patternUnits="userSpaceOnUse" patternTransform="translate({w/2:.1f} {h/2:.1f}) scale({scale})"><path d="{a}" fill="none" stroke="{line}" stroke-width="3.4"/><path d="{b}{c}" fill="none" stroke="{line}" stroke-width="1.3"/><path d="{f}" fill="none" stroke="{acc or line}" stroke-width="1.3"/></pattern></defs><rect width="{w}" height="{h}" fill="url(#{uid})"/>'
def text(s,fill,h=None,w=None,cx=0,cy=0,anchor="m",font="ThuluthJaliHur-Bold.ttf",k=None):
    """نص ثلث كمسارات؛ h/w حدود المساحة، والمركز cx,cy"""
    from band import shape, FONTS
    g=[x[1] for x in shape(str(FONTS/font),s) if not x[1].is_empty]; u=unary_union(g).bounds
    if fill is None: return u
    k=k or min((h or 1e9)/(u[3]-u[1]),(w or 1e9)/(u[2]-u[0])); ww=k*(u[2]-u[0]); dx={"m":-ww/2,"r":-ww,"l":0}[anchor]
    q=[affinity.translate(affinity.scale(x,k,k,origin=(0,0)),cx+dx-k*u[0],-cy-k*(u[1]+u[3])/2) for x in g]
    st=max(1.2,k*6); return f'<path d="{"".join(to_path(x,step=st,err=st/9,corner=30,prec=2) for x in q)}" fill="{fill}"/>'
def same(ss,h,w):
    """مقياس واحد لعدة كلمات، حتى تطلع كلها بنفس حجم الخط"""
    return min(min(h/(u[3]-u[1]),w/(u[2]-u[0])) for u in (text(x,None) for x in ss))
def at(d,vb,x,y,w=None,h=None):
    """يحط قطعة إلها viewBox جوّا مستطيل"""
    if isinstance(vb,str): vb=list(map(float,vb.split()))
    w=w or h*vb[2]/vb[3]; h=h or w*vb[3]/vb[2]
    return f'<svg x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" viewBox="{" ".join(map(str,vb))}">{d}</svg>'
