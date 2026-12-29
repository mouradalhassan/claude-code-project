"""تركيب الهوية على صور المنتجات الفاضية: منظور، لفّة أسطوانية، وضل حقيقي من الصورة نفسها."""
import cv2, numpy as np
from paths import ROOT, SOURCES, BUILD
from concurrent.futures import ProcessPoolExecutor
BX=(610,3822,2732,1354)                                             # مكان الطراز جوّا الشعار الكامل
K=2                                                                       # تكبير الناتج
OUT=ROOT/"mockups"; OUT.mkdir(exist_ok=True)
def bg(n): 
    m=cv2.imread(str(SOURCES/f"blank-{n}.webp")); return cv2.resize(m,None,fx=K,fy=K,interpolation=cv2.INTER_LANCZOS4).astype(np.float32)/255
def art(n):
    m=cv2.imread(str(BUILD/"png"/f"{n}.png"),cv2.IMREAD_UNCHANGED).astype(np.float32)/255
    if m.shape[2]==3: m=np.dstack([m,np.ones(m.shape[:2],np.float32)])
    m[...,:3]*=m[...,3:]; return m                                         # premultiplied
def persp(a,quad,shape):
    h,w=a.shape[:2]; q=np.float32(quad)*K; M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),q)
    s=max(1,w/np.linalg.norm(q[1]-q[0])); a=cv2.GaussianBlur(a,(0,0),max(.01,s*.42)) if s>1.2 else a
    return cv2.warpPerspective(a,M,(shape[1],shape[0]),flags=cv2.INTER_LINEAR)
def cylinder(a,shape,y0,y1,L0,R0,L1,R1,s0,s1,cover=1.0):
    """يلف العمل الفني على مخروط: y0/y1 طرفي الحافة، s0/s1 نزلة القوس"""
    H,W=shape[:2]; Y,X=np.mgrid[0:H,0:W].astype(np.float32); X/=K; Y/=K; t=np.clip((Y-y0)/(y1-y0),0,1)
    for _ in range(6):
        L,R=L0+(L1-L0)*t,R0+(R1-R0)*t; u=np.clip((X-L)/(R-L)*2-1,-1,1); c=np.sqrt(1-u*u); t=(Y-(s0+(s1-s0)*np.clip(t,0,1))*c-y0)/(y1-y0)
    L,R=L0+(L1-L0)*t,R0+(R1-R0)*t; raw=(X-L)/(R-L)*2-1; h,w=a.shape[:2]
    s=max(1,h/((y1-y0)*K)); a=cv2.GaussianBlur(a,(0,0),max(.01,s*.42))
    mx=(.5+np.arcsin(np.clip(raw,-1,1))/np.pi*cover)*w; my=t*h
    o=cv2.remap(a,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    e=np.clip((1-np.abs(raw))*(R-L)/2*K/1.6,0,1)*np.clip(t*(y1-y0)*K/1.6,0,1)*np.clip((1-t)*(y1-y0)*K/1.6,0,1); return o*e[...,None]
def soft(m,s): return cv2.GaussianBlur(m,(0,0),s)
def multiply(b,a,white,keep=None,gain=1.0,spec=.10):
    """حبر على سطح أبيض: لون التصميم × ضل السطح، ومعه لمعة خفيفة"""
    al=a[...,3:]; al=al*(1-keep[...,None]) if keep is not None else al
    col=a[...,:3]/np.maximum(a[...,3:],1e-4); sh=b/white; lit=col*sh*gain
    hi=np.clip(sh.mean(2,keepdims=True)-.93,0,1)*spec; return b*(1-al)+(np.clip(lit+hi,0,1))*al
def paint(b,a,strength=.95,p=.9):
    """دهان على سطح ملوّن: لون التصميم × نسيج السطح"""
    al=a[...,3:]*strength; col=a[...,:3]/np.maximum(a[...,3:],1e-4); g=b.mean(2); m=al[...,0]>.05
    loc=soft(g,60); tex=np.clip(g/np.maximum(loc,1e-3),.45,1.7)**p; big=(loc/loc[m].mean())**.8
    return b*(1-al)+np.clip(col*(tex*big)[...,None],0,1)*al
def engrave(b,mask,dark=.72,tint=(.05,.07,.09),light=.30,off=2):
    """حفر بالنحاس: عمق غامق وحافة فاتحة من جهة الضو"""
    m=mask[...,None]; t=np.float32(tint); d=b*(1-m*dark)+t*m*dark*.6
    e=np.roll(np.roll(mask,off,0),off,1); rim=np.clip(e-mask,0,1); rim2=np.clip(np.roll(np.roll(mask,-off,0),-off,1)-mask,0,1)
    return np.clip(d+b*rim[...,None]*light*1.6-b*rim2[...,None]*light*.6,0,1)
def write(n,m,crop=None):
    m=np.clip(m,0,1)
    if crop: x0,y0,x1,y1=[int(v*K) for v in crop]; m=m[y0:y1,x0:x1]
    r=np.random.default_rng(3).normal(0,.006,m.shape[:2]).astype(np.float32)[...,None]
    cv2.imwrite(str(OUT/f"{n}.jpg"),(np.clip(m+r,0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90]); return n
def cup():
    b=bg("cup"); a=cylinder(art("cup"),b.shape,560,1402,451.5,957.5,532,880,6,32); return write("cup",multiply(b,a,np.float32([.86,.90,.92])))
def glass():
    b=bg("glass"); a=cylinder(art("glass"),b.shape,872,1392,423.5,995.5,478,936,44,52); return write("glass",multiply(b,a,np.float32([.88,.89,.90])))
def bag():
    b=bg("bag"); a=persp(art("bag"),[(346.5,560),(1057.5,558),(1054.5,1449),(352.5,1449)],b.shape); Y,X=np.indices(b.shape[:2])/K
    mx=soft(b.max(2),.8); red=soft(b[...,2]-b[...,1],1.2)>.05; zone=(Y<900)&(Y>515)&(abs(X-700)<172)
    rope=(((red&(mx<.35))|(mx<.17))&zone).astype(np.uint8); rope=cv2.morphologyEx(rope,cv2.MORPH_CLOSE,np.ones((15,15),np.uint8)); rope=cv2.morphologyEx(rope,cv2.MORPH_OPEN,np.ones((9,9),np.uint8))
    H=soft(rope.astype(np.float32),1.0); H=np.clip(H*1.6-.55,0,1); return write("bag",multiply(b,a,np.float32([.84,.85,.86]),keep=H))
def tins():
    b=bg("tins"); H,W=b.shape[:2]; g=soft(b.mean(2),1); sat=b.max(2)-b.min(2); Y,X=np.mgrid[0:H,0:W]/K
    for k,(x0,x1),q in (("tea",(405,741),(413,707)),("kark",(780,1112),(790,1101)),("coffee",(1144,1485),(1163,1474))):
        z=((g>.3)&(sat<.13)&(X>x0)&(X<x1)&(Y>502)&(Y<1121)).astype(np.uint8); z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((25,25),np.uint8)); z=cv2.morphologyEx(z,cv2.MORPH_OPEN,np.ones((41,41),np.uint8))
        n,l,st,_=cv2.connectedComponentsWithStats(z); z=(l==1+st[1:,4].argmax()).astype(np.uint8); hull=cv2.convexHull(np.vstack(cv2.findContours(z,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0])); z=cv2.fillConvexPoly(np.zeros_like(z),hull,1).astype(np.float32); m=soft(z,1.0)
        A=art("tin-"+k); base=A[6,6,:3]; full=np.zeros((H,W,4),np.float32); full[...,:3]=base*m[...,None]; full[...,3]=m
        a=persp(A[70:-40],[(q[0],577),(q[1],577),(q[1],1113),(q[0],1113)],b.shape); f=a[...,3:]*m[...,None]; al=np.concatenate([a[...,:3]*m[...,None]+full[...,:3]*(1-f),full[...,3:]],2)
        b=multiply(b,al,np.float32([.84,.85,.85]),gain=.92,spec=.30)
    return write("tins",b)
def shop():
    b=bg("shop"); a=persp(art("sign"),[(262,240),(1638,240),(1636,392),(264,392)],b.shape); return write("shop",paint(b,a,.94,.9))
def plaque():
    b=bg("plaque"); A=art("plaque"); ink=A[...,3]*(1-A[...,:3].mean(2)); F=np.dstack([np.zeros((*ink.shape,3),np.float32),ink])
    k=1180/4960; x,y,w,h=[int(v) for v in (500-1180*3132/4960/2+(BX[0]-410)*k,130+(BX[1]-330)*k,BX[2]*k,BX[3]*k)]
    E=np.zeros_like(F); E[y-1:y+h+2,x-1:x+w+2,3]=ink[y-1:y+h+2,x-1:x+w+2]
    q=[(262,205),(1152,203),(1150,1484),(262,1482)]; a=persp(F,q,b.shape)[...,3]; z=persp(E,q,b.shape)[...,3:]; o=engrave(b,a,.80)
    en=np.float32([.225,.285,.060])*(.45+soft(b.mean(2),3)[...,None]*1.5)                                   # مينا زمردي معبّي الحفر
    return write("plaque",o*(1-z*.9)+en*z*.9)
def table():
    b=bg("table"); a=persp(art("table"),[(332,556),(1064,560),(1050,1266),(326,1240)],b.shape)[...,3]; return write("table",engrave(b,a,.80))
def wax():
    b=bg("wax"); a=persp(art("wax"),[(604,622),(1004,622),(1004,1022),(604,1022)],b.shape)[...,:3].mean(2); h=soft(a,2.0)+soft(a,5)*.8
    s=(np.roll(np.roll(h,-3,0),-3,1)-np.roll(np.roll(h,3,0),3,1))[...,None]; body=soft(a,1.2)[...,None]                      # ضو من فوق اليسار
    o=b*(1+body*.55); o=np.where(s>0,o+s*np.float32([.13,.12,.30]),o*(1+np.clip(s*1.1,-.8,0))); return write("wax",np.clip(o,0,1),(100,150,1500,1450))
def wall():
    b=bg("wall"); a=persp(art("mural"),[(705,60),(1200,60),(1200,844),(705,844)],b.shape); g=b.mean(2,keepdims=True); tex=np.clip(g/soft(g[...,0],14)[...,None],.6,1.3); a[...,3:]*=.93; a[...,:3]*=.93
    al=a[...,3:]; col=a[...,:3]/np.maximum(al,1e-4); return write("wall",b*(1-al)+np.clip(col*soft(g[...,0],25)[...,None]*1.28*tex**1.6,0,1)*al)
F=dict(cup=cup,glass=glass,bag=bag,tins=tins,shop=shop,plaque=plaque,table=table,wax=wax,wall=wall)
def run(n): return F[n]()
if __name__=="__main__":
    import sys; n=sys.argv[1:] or list(F)
    with ProcessPoolExecutor(3) as p: print(list(p.map(run,n)))
