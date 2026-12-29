"""الأعمال الفنية المسطّحة (اللي بتروح للمطبعة وبتتركب عالصور)."""
from system import *
B="#C2995A"                                                             # نحاس فاتح للخطوط عالغامق
def art(w,h,body,bg=None): return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'+(f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else "")+body+'</svg>'
def rule(y,w,c=B,t=5,x0=0): return f'<rect x="{x0}" y="{y}" width="{w-2*x0}" height="{t}" fill="{c}"/>'
def cup():
    w,h=2000,2560; d,vb=logo("full"); lh=1560; lw=lh*3132/4960
    f=430; y=h-f-70
    return art(w,h,at(d,vb,w/2-lw/2+20,250,h=lh)+f'<rect y="{y}" width="{w}" height="{h-y}" fill="{C["em"]}"/><g transform="translate(0 {y+44})">{vines(w,f-60,B,uid="cu",strip=True)}</g>'+rule(y+18,w,t=7)+rule(y+f,w,t=7),C["gyp"])
def glass():
    w,h=2000,1800; d,vb=wordmark(vines=False); ww=960
    return art(w,h,rule(150,w,C["em"],12)+rule(182,w,C["kark"],5)+f'<g transform="translate(0 300)">{vines(w,1040,C["em"],uid="gl",strip=True)}</g>'+rule(1440,w,C["kark"],5)+rule(1460,w,C["em"],12)
        +f'<path d="{cutbox(w/2-ww/2-46,820-ww*1354/2732/2-46,ww+92,ww*1354/2732+92,112)}" fill="{C["gyp"]}"/>'+at(d,vb,w/2-ww/2,820-ww*1354/2732/2,w=ww),C["gyp"])
TIN={"tea":("شاي بالنعناع",C["em"],C["em2"],C["gyp"],B),"kark":("كركديه",C["kark"],"#8D2541",C["gyp"],"#D9A9A0"),"coffee":("قهوة بالهال","#9A7038","#AB8149",C["gyp"],"#EBD5AC")}
def tin(k):
    n,bg,vn,ink,ln=TIN[k]; sc=same([v[0] for v in TIN.values()],250,770); w,h=1200,2180; d,vb=drink(k); px,py,pw,ph=150,640,900,980
    lw=min(pw-120,(ph-130)*vb[2]/vb[3]); lh=lw*vb[3]/vb[2]; wd,wb=word(ink)
    fr=lambda q,t:f'<path d="{cutbox(q,q+40,w-2*q,h-2*q-60,110)}" fill="none" stroke="{ln}" stroke-width="{t}"/>'
    return art(w,h,vines(w,h,vn,.17,uid="t"+k)+fr(56,8)+fr(78,3)
        +f'<path d="{cutbox(330,205,540,340,70)}" fill="{bg}"/>'+at(wd,wb,w/2-225,235,w=450)
        +f'<path d="{cutbox(px,py,pw,ph,150)}" fill="{C["gyp"]}"/><path d="{cutbox(px+24,py+24,pw-48,ph-48,136)}" fill="none" stroke="{bg}" stroke-width="7"/>'+at(d,vb,w/2-lw/2,py+ph/2-lh/2,w=lw)
        +f'<path d="{cutbox(170,1690,860,300,70)}" fill="{bg}"/>'+text(n,ink,k=sc,cx=w/2,cy=1842),bg)
def bag():
    w,h=1400,1766; d,vb=logo("full",True); lh=1010; lw=lh*3132/4960
    return art(w,h,vines(w,h,C["em2"],.15,uid="bg")+f'<path d="{cutbox(w/2-lw/2-60,700-40,lw+120,lh+60,120)}" fill="{C["em"]}"/>'+at(d,vb,w/2-lw/2,h-lh-70,h=lh),C["em"])
def sign():
    w,h=2740,300; wd,wb=word(C["gyp"]); ww=385; L_,R_="قهوة عربية","شاي وكركديه"; sc=same([L_,R_],150,400)
    side=lambda x,s: text(s,B,k=sc,cx=x,cy=h/2+4)
    fz=lambda x,wd_:f'<g transform="translate({x} 62)">{vines(wd_,176,B,uid=f"s{int(x)}",strip=True)}</g>'
    return art(w,h,at(wd,wb,w/2-ww/2,30,w=ww)+side(1880,R_)+side(860,L_)+fz(2179,481.3)+fz(80,481.3)
        +"".join(f'<path d="M{x} {h/2-22}l15 22l-15 22l-15 -22z" fill="{C["gyp"]}"/>' for x in (1622,1118,2136,604)))
def plaque_lines(): return art(1000,1440,at(*logo("full",mono="#000"),500-1180*3132/4960/2,130,h=1180)+f'<path d="{cutbox(52,52,896,1336,96)}" fill="none" stroke="#000" stroke-width="7"/><path d="{cutbox(70,70,860,1300,88)}" fill="none" stroke="#000" stroke-width="2.5"/>')
def table(n="7"): 
    wd,wb=word("#000"); return art(1000,960,f'<path d="{cutbox(70,70,860,820,118)}" fill="none" stroke="#000" stroke-width="9"/><path d="{cutbox(92,92,816,776,108)}" fill="none" stroke="#000" stroke-width="3"/>'+text(n,"#000",h=400,cx=500,cy=400)+f'<rect x="300" y="664" width="400" height="4"/>'+at(wd,wb,400,695,w=200))
def wax(): 
    wd,wb=word("#fff"); f=lambda q,t:f'<path d="{cutbox(q,q,1000-2*q,1000-2*q,(1000-2*q)*.2929)}" fill="none" stroke="#fff" stroke-width="{t}"/>'
    return art(1000,1000,f(120,20)+f(158,8)+at(wd,wb,240,345,w=520),"#000")
def mural(): d,vb=logo("full"); return art(3132,4960,at(d,vb,0,0,w=3132))
def sticker(k):
    n,bg,vn,ink,ln=TIN[k]; sc=same([v[0] for v in TIN.values()],150,540); d,vb=drink(k); lh=560; lw=lh*vb[2]/vb[3]
    if lw>640: lw=640; lh=lw*vb[3]/vb[2]
    f=lambda q:cutbox(q,q,1000-2*q,1000-2*q,(1000-2*q)*.27)
    return art(1000,1000,f'<path d="{f(6)}" fill="{bg}"/><path d="{f(52)}" fill="{C["gyp"]}"/><path d="{f(74)}" fill="none" stroke="{bg}" stroke-width="5"/>'+at(d,vb,500-lw/2,130,w=lw)+text(n,bg,k=sc,cx=500,cy=800))
ALL=dict(cup=cup,glass=glass,bag=bag,sign=sign,plaque=plaque_lines,table=table,wax=wax,mural=mural,**{f"tin-{k}":(lambda k=k:tin(k)) for k in TIN},**{f"sticker-{k}":(lambda k=k:sticker(k)) for k in TIN})
def save(n): s=ALL[n](); (ROOT/"packaging").mkdir(exist_ok=True); (ROOT/"packaging"/f"{n}.svg").write_text(s); return n
if __name__=="__main__":
    for n in TIN: drink(n)
    vines(10,10,"#000"); vines(10,10,"#000",strip=True); logo("full"); logo("full",mono="#ffffff")
    with ProcessPoolExecutor(4) as p: fs=list(p.map(save,ALL))
    import subprocess; from paths import BUILD; (BUILD/"png").mkdir(exist_ok=True)
    subprocess.run(["node","shots.js",str(BUILD/"png"),"1",*[str(ROOT/"packaging"/f"{n}.svg") for n in fs]],check=True); print(len(fs),"عمل فني")
