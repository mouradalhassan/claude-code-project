"""محرك القصبة: يحاكي قلم الخطاط (مسار + زاوية قلم + سماكة) ويطلع مسار بيزييه نظيف."""
import math, numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, MultiPoint
from shapely.ops import unary_union
from shapely import affinity

# ---------- spline ----------
def spline(pts, n=160):
    """C2 natural spline, chord-length parameterised, any number of channels."""
    P = np.array(pts, float); xy = P[:, :2]
    d = np.sqrt(np.linalg.norm(np.diff(xy, axis=0), axis=1)) + 1e-6
    t = np.r_[0, np.cumsum(d)]; m = len(t)
    if m == 2:
        u = np.linspace(0, 1, n)[:, None]; return P[0]*(1-u)+P[1]*u
    h = np.diff(t); A = np.zeros((m, m)); B = np.zeros((m, P.shape[1])); A[0, 0] = A[-1, -1] = 1
    for i in range(1, m-1):
        A[i, i-1], A[i, i], A[i, i+1] = h[i-1], 2*(h[i-1]+h[i]), h[i]
        B[i] = 6*((P[i+1]-P[i])/h[i]-(P[i]-P[i-1])/h[i-1])
    M = np.linalg.solve(A, B); u = np.linspace(0, t[-1], n); out = []
    for x in u:
        i = min(max(np.searchsorted(t, x)-1, 0), m-2); a, b = t[i+1]-x, x-t[i]; hi = h[i]
        out.append(M[i]*a**3/(6*hi)+M[i+1]*b**3/(6*hi)+(P[i]/hi-M[i]*hi/6)*a+(P[i+1]/hi-M[i+1]*hi/6)*b)
    out = np.array(out)
    if P.shape[1] > 2:                      # width/angle: monotone linear, no overshoot
        for c in range(2, P.shape[1]): out[:, c] = np.interp(u, t, P[:, c])
    return out

def nib_poly(x, y, w, a, t):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); w, t = w/2, t/2
    return [(x+c*i*w-s*j*t, y+s*i*w+c*j*t) for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]

def stroke(pts, w=100, a=50, t=16, n=160):
    """pts: (x, y[, width-factor[, nib angle]])"""
    P = [(p[0], p[1], (p[2] if len(p) > 2 else 1)*w, p[3] if len(p) > 3 else a) for p in pts]
    S = spline(P, n); nibs = [nib_poly(*s[:2], max(s[2], 3), s[3], min(t, max(s[2], 3))) for s in S]
    return unary_union([MultiPoint(nibs[i]+nibs[i+1]).convex_hull for i in range(len(nibs)-1)])

def brush(pts, w=100, n=160):
    """variable round brush for even strokes"""
    P = [(p[0], p[1], (p[2] if len(p) > 2 else 1)*w) for p in pts]; S = spline(P, n)
    c = [Point(s[0], s[1]).buffer(max(s[2], 2)/2, 24) for s in S]
    return unary_union([MultiPoint(list(c[i].exterior.coords)+list(c[i+1].exterior.coords)).convex_hull for i in range(len(c)-1)])

def dot(x, y, w=100, a=50, k=.92):
    return Polygon(nib_poly(x, y, w, a, w*k))

def soften(g, r=5, fill=9):
    g = g.buffer(fill, 16).buffer(-fill, 16)            # fill ink traps in the crotches
    return g.buffer(-r, 16).buffer(2*r, 16).buffer(-r, 16)

# ---------- polygon -> cubic bezier (Schneider) ----------
def _bez(c, t): t = np.asarray(t)[:, None]; return (1-t)**3*c[0]+3*(1-t)**2*t*c[1]+3*(1-t)*t*t*c[2]+t**3*c[3]
def _gen(p, u, t1, t2):
    b0, b1, b2, b3 = (1-u)**3, 3*u*(1-u)**2, 3*u*u*(1-u), u**3
    A1, A2 = t1*b1[:, None], t2*b2[:, None]
    C = np.array([[np.sum(A1*A1), np.sum(A1*A2)], [np.sum(A1*A2), np.sum(A2*A2)]])
    r = p-(p[0]*(b0+b1)[:, None]+p[-1]*(b2+b3)[:, None]); X = np.array([np.sum(A1*r), np.sum(A2*r)])
    L = np.linalg.norm(p[-1]-p[0]); D = np.linalg.det(C)
    a1, a2 = (np.linalg.solve(C, X) if abs(D) > 1e-9 else (L/3, L/3))
    if a1 < 1e-3*L or a2 < 1e-3*L: a1 = a2 = L/3
    return np.array([p[0], p[0]+t1*a1, p[-1]+t2*a2, p[-1]])
def _fit(p, t1, t2, err, depth=0):
    if len(p) <= 2:
        L = np.linalg.norm(p[-1]-p[0])/3; return [np.array([p[0], p[0]+t1*L, p[-1]+t2*L, p[-1]])]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = d/d[-1]
    for it in range(12):
        c = _gen(p, u, t1, t2); q = _bez(c, u); e = np.linalg.norm(q-p, axis=1); k = int(e.argmax())
        if e[k] < err: return [c]
        d1 = 3*(c[1:]-c[:-1]); d2 = 2*(d1[1:]-d1[:-1]); uu = u[:, None]
        q1 = (1-uu)**2*d1[0]+2*(1-uu)*uu*d1[1]+uu**2*d1[2]; q2 = (1-uu)*d2[0]+uu*d2[1]
        den = np.sum(q1*q1, 1)+np.sum((q-p)*q2, 1); den[abs(den) < 1e-9] = 1e-9
        u = np.clip(u-np.sum((q-p)*q1, 1)/den, 0, 1); u = np.maximum.accumulate(u)
    k = min(max(k, 1), len(p)-2); a, b = max(k-2, 0), min(k+2, len(p)-1); t = p[a]-p[b]; t = t/(np.linalg.norm(t)+1e-9)
    return _fit(p[:k+1], t1, t, err, depth+1)+_fit(p[k:], -t, t2, err, depth+1)

def ring_to_path(r, err=.9, step=5, corner=32, flip=True, prec=1):
    r = LineString(r.coords); n = max(12, int(r.length/step))
    p = np.array([r.interpolate(i/n, True).coords[0] for i in range(n)]); K = 3
    a, b = p-np.roll(p, K, 0), np.roll(p, -K, 0)-p
    ang = np.degrees(np.abs((np.arctan2(b[:, 1], b[:, 0])-np.arctan2(a[:, 1], a[:, 0])+np.pi) % (2*np.pi)-np.pi))
    cs = [i for i in range(n) if ang[i] > corner and ang[i] == max(ang[(i+j) % n] for j in range(-K-1, K+2))]
    if not cs: cs = [0]
    f = lambda v: f"{v[0]:.{prec}f} {(-v[1] if flip else v[1]):.{prec}f}"
    out = "M"+f(p[cs[0]])
    for i, s in enumerate(cs):
        e = cs[(i+1) % len(cs)]; e = e if e > s else e+n; q = p[[j % n for j in range(s, e+1)]]
        def tan(v): v = v/(np.linalg.norm(v)+1e-9); return v
        if len(cs) == 1 and ang[cs[0]] <= corner: t = tan(q[1]-q[-2]); t1, t2 = t, -t
        else: t1, t2 = tan(q[min(2, len(q)-1)]-q[0]), tan(q[-min(3, len(q))]-q[-1])
        for c in _fit(q, t1, t2, err): out += "C"+" ".join(f(v) for v in c[1:])
    return out+"Z"

def to_path(g, **k):
    gs = g.geoms if hasattr(g, "geoms") else [g]; o = ""
    for q in gs:
        if q.geom_type != "Polygon" or q.area < 20: continue
        o += ring_to_path(q.exterior, **k)+"".join(ring_to_path(h, **k) for h in q.interiors if Polygon(h).area > 10)
    return o

def poly_path(g, prec=2, flip=True):
    """exact straight-edged path (for geometry, not lettering)"""
    s = -1 if flip else 1; gs = g.geoms if hasattr(g, "geoms") else [g]; o = ""
    for q in gs:
        if q.geom_type != "Polygon": continue
        for r in [q.exterior, *q.interiors]: o += "M"+"L".join(f"{x:.{prec}f} {s*y:.{prec}f}" for x, y in list(r.coords)[:-1])+"Z"
    return o

# ---------- pen: explicit thickness along the normal, nib-cut terminals ----------
def _pchip(t, y, u):
    h = np.diff(t); d = np.diff(y)/h; m = np.zeros(len(t)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(t)-1):
        if d[i-1]*d[i] > 0: a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (a+b)/(a/d[i-1]+b/d[i])
    i = np.clip(np.searchsorted(t, u)-1, 0, len(h)-1); s = (u-t[i])/h[i]
    return y[i]*(1+2*s)*(1-s)**2+h[i]*m[i]*s*(1-s)**2+y[i+1]*s*s*(3-2*s)+h[i]*m[i+1]*s*s*(s-1)

def pen(pts, w=100, start=None, end=None, ds=.12, de=.12, t=10, n=260):
    """pts (x,y,thickness-factor). start/end = nib angle of the terminal cut (deg), blended into the normal."""
    P = np.array([(p[0], p[1]) for p in pts], float); W = np.array([p[2]*w for p in pts], float)
    d = np.sqrt(np.linalg.norm(np.diff(P, axis=0), axis=1)); T = np.r_[0, np.cumsum(d)]; T /= T[-1]
    u = np.linspace(0, 1, n); S = spline(P, n); wd = _pchip(T, W, u)
    g = np.gradient(S, axis=0); na = np.degrees(np.unwrap(np.arctan2(g[:, 1], g[:, 0])))+90
    def near(a, ref): return ref+((a-ref+90) % 180-90)
    a = na.copy(); sm = lambda x: x*x*(3-2*x)
    if start is not None:
        k = 1-sm(np.clip(u/ds, 0, 1)); a = a+(near(start, na[0])-na[0])*k
    if end is not None:
        k = sm(np.clip((u-(1-de))/de, 0, 1)); a = a+(near(end, na[-1])-na[-1])*k
    nibs = [nib_poly(S[i][0], S[i][1], max(wd[i], 3), a[i], min(t, max(wd[i], 3))) for i in range(n)]
    return unary_union([MultiPoint(nibs[i]+nibs[i+1]).convex_hull for i in range(n-1)])
