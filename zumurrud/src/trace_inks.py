"""يفصل حبرين (زمردي / كركديه) من الرسمة ويحوّل كل حبر لفيكتور عبر potrace."""
import subprocess, re, numpy as np
from paths import BUILD
from PIL import Image, ImageFilter
def inks(path, up=3, blur=.6, tg=None,full=False):
    m=Image.open(path).convert("RGB"); m=m.resize((m.width*up,m.height*up),Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur*up/2))
    a=np.asarray(m).astype(float); r,g,b=a[...,0],a[...,1],a[...,2]
    lum=.3*r+.59*g+.11*b; bg=np.median(lum[:60*up//3,:60*up//3]); dark=1-lum/bg
    red=(r-g)>45; red_ink=red&(((r-g)>70)|(full&(dark>.36)))
    green_ink=(~red)&(dark>(tg or .36))
    return green_ink,red_ink,m.size
def trace(mask, size, name, turd=14, scale=1.0):
    p=str(BUILD/name); Image.fromarray((~mask*255).astype("uint8")).convert("1").save(p+".pbm")
    subprocess.run(["potrace",p+".pbm","-s","--flat","-t",str(turd),"-a","1.1","-O",".5","-u","10","-o",p+".svg"],check=True)
    s=open(p+".svg").read(); d=re.search(r'<path d="([^"]+)"',s,re.S).group(1).replace("\n"," "); t=re.search(r'transform="([^"]+)"',s).group(1); return d,t
