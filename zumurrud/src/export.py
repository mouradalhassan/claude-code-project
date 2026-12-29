"""ملفات التسليم: كل نسخة شعار SVG + PDF + PNG شفاف، والزخارف القابلة للتكرار."""
import json, subprocess, shutil
from system import *
G,K="#EEF0E8","#16211D"
def _f(b): 
    if isinstance(b,str): b=[float(v) for v in b.split()]
    return b
V={"1-الشعار-الكامل/ملوّن":lambda:logo("full"),"1-الشعار-الكامل/على-غامق":lambda:logo("full",True),"1-الشعار-الكامل/أسود":lambda:logo("full",mono="#000000"),"1-الشعار-الكامل/زمردي":lambda:logo("full",mono=C["em"]),"1-الشعار-الكامل/أبيض":lambda:logo("full",mono="#ffffff"),
 "2-الشعار-المبسط/ملوّن":lambda:logo("simple"),"2-الشعار-المبسط/على-غامق":lambda:logo("simple",True),"2-الشعار-المبسط/أسود":lambda:logo("simple",mono="#000000"),"2-الشعار-المبسط/أبيض":lambda:logo("simple",mono="#ffffff"),
 "3-الطراز/ملوّن":lambda:wordmark(),"3-الطراز/على-غامق":lambda:wordmark(True),"3-الطراز/بدون-توريق":lambda:wordmark(vines=False),
 "4-الاسم/زمردي":lambda:word(C["em"]),"4-الاسم/أسود":lambda:word("#000000"),"4-الاسم/أبيض":lambda:word("#ffffff"),
 "5-الأيقونة/زمردي":lambda:icon(C["em"],G),"5-الأيقونة/كركديه":lambda:icon(C["kark"],G),"5-الأيقونة/فاتح":lambda:icon(G,C["em"])}
def one(n):
    d,vb=V[n](); x,y,w,h=_f(vb); k=1000/max(w,h); p=ROOT/"logo"/f"{n}.svg"; p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:g} {y:g} {w:g} {h:g}" width="{w*k:.0f}" height="{h*k:.0f}">{d}</svg>'); return str(p)
def patterns():
    P=ROOT/"patterns"; P.mkdir(exist_ok=True); (d,t),(h,w)=cached("vtile2",vine_tile); o=[]
    for n,c,b in (("توريق-زمردي",C["em2"],C["em"]),("توريق-كركديه","#8D2541",C["kark"]),("توريق-نحاسي","#AB8149","#9A7038"),("توريق-شفاف",C["em"],None)):
        o.append((n,f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w/4:.0f}" height="{h/4:.0f}">'+(f'<rect width="{w}" height="{h}" fill="{b}"/>' if b else "")+f'<path transform="{t}" d="{d}" fill="{c}"/></svg>'))
    (d,t),(h,w)=cached("orn",orn); w//=2; o.append(("إفريز",f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w/4:.0f}" height="{h/4:.0f}"><path transform="{t}" d="{d}" fill="{C["em"]}"/></svg>'))
    for n,l,a,b in (("زليج-فاتح",C["em"],C["kark"],G),("زليج-غامق","#4A8B76","#C2995A",C["em"])):
        z=zellige(400,400,l,1,"q",a); body=z[z.index("<path"):z.index("</pattern>")]; o.append((n,f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200" width="400" height="400"><rect width="200" height="200" fill="{b}"/>{body}</svg>'))
    for n,s in o: (P/f"{n}.svg").write_text(s)
    return [n for n,_ in o]
if __name__=="__main__":
    for f in (ROOT/"logo").glob("*.svg"): f.unlink()                     # أسماء قديمة، صارت بمجلدات مرتبة
    cached("neg_full",lambda:__import__("logo")._neg("full")); cached("neg_simple",lambda:__import__("logo")._neg("simple"))
    with ProcessPoolExecutor(4) as p: fs=list(p.map(one,V))
    print(len(fs),patterns()); subprocess.run(["node","export.js",*fs],check=True)
