"""هندسة الخاتم: نجمة ثمانية من مربعين متشابكين، وحجر بقصة الزمرد."""
import math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
def pol(r, d): a=math.radians(d); return (r*math.cos(a), r*math.sin(a))
def ngon(n, r, rot=0): return Polygon([pol(r, rot+360*i/n) for i in range(n)])
def oct_ap(ap, rot=22.5): return ngon(8, ap/math.cos(math.pi/8), rot)       # by apothem
IR = math.cos(math.pi/4)/math.cos(math.pi/8)                                # inner/outer radius of {8/2}
def star(R, rot=0): return Polygon([pol(R if i%2==0 else R*IR, rot+22.5*i) for i in range(16)])
def ring(p, w):                                                             # band centred on outline
    return p.buffer(w/2, join_style=2, mitre_limit=5).difference(p.buffer(-w/2, join_style=2, mitre_limit=5))
def woven(R, w, gap):
    """two squares, over/under at the 16 crossings"""
    a, b = ngon(4, R, 0), ngon(4, R, 45); A, B = ring(a, w), ring(b, w)
    xs = a.exterior.intersection(b.exterior); pts = [(p.x, p.y) for p in xs.geoms]
    pts.sort(key=lambda p: math.atan2(p[1], p[0])); r = w*1.5
    for i, (x, y) in enumerate(pts):
        zone = Point(x, y).buffer(r*1.25)
        if i % 2: A = A.difference(B.buffer(gap, join_style=2).intersection(zone))
        else:     B = B.difference(A.buffer(gap, join_style=2).intersection(zone))
    return A, B
def facets(aps):
    """step cut: list of trapezoids [(ring index, side index, polygon)]"""
    out = []
    for k in range(len(aps)-1):
        o, i = oct_ap(aps[k]), oct_ap(aps[k+1]); O, I = list(o.exterior.coords), list(i.exterior.coords)
        for s in range(8): out.append((k, s, Polygon([O[s], O[s+1], I[s+1], I[s]])))
    return out
