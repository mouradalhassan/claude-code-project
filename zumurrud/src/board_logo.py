"""يبني نسخ الشعار الأربعة ولوحة العرض."""
import subprocess
from paths import ROOT, BUILD, FONTS
from logo import *
for n,a in dict(a=("full",),b=("full",True),c=("simple",),d=("simple",True)).items(): open(BUILD/f"L{n}.svg","w").write(svg(*a))
for f,n in {"الشعار-الكامل":"a","الشعار-الكامل-على-غامق":"b","الشعار-المبسط":"c","الشعار-المبسط-على-غامق":"d"}.items(): open(ROOT/"logo"/f"{f}.svg","w").write(open(BUILD/f"L{n}.svg").read())
open(BUILD/"board.html","w").write(f'''<meta charset=utf8><style>@font-face{{font-family:M;src:url({FONTS}/Amiri-Regular.ttf)}}body{{margin:0;width:1600px;height:1560px;display:grid;grid-template:1090px 470px/1fr 1fr;background:{C["gyp"]};font:24px/1.4 M;color:{C["em"]};direction:rtl}}div{{display:flex;align-items:center;justify-content:center;gap:56px;position:relative}}span{{position:absolute;right:26px;bottom:14px;opacity:.75}}.g{{background:{C["em"]};color:{C["gyp"]}}}</style>
<div><img src=La.svg height=960><span>الشعار الكامل</span></div><div class=g><img src=Lb.svg height=960><span>على خلفية غامقة</span></div>
<div class=g style="align-items:end;padding-bottom:64px"><img src=Ld.svg height=340><img src=Ld.svg height=120><span>المبسّط على غامق</span></div><div style="align-items:end;padding-bottom:64px"><img src=Lc.svg height=340><img src=Lc.svg height=160><img src=Lc.svg height=80><span>المبسّط للقياسات الصغيرة</span></div>''')

subprocess.run(["node",str(ROOT/"src/shot.js"),str(BUILD/"board.html"),str(ROOT/"شعار-زمرد.png"),"1600","1560","2"],check=True)
