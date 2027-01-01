# What is printed in black on the yellow board, as shapes (shapely). Front: a page of a writing pad with the spiral drawn on it by hand. Back: the 295 diodes as notes on lines.
# Typeface: Gochi Hand (SIL Open Font License)
import math, os, random, design as d
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, linemerge
from shapely import affinity
class Face:
    def __init__(s, file):
        f = TTFont(os.path.join(os.path.dirname(os.path.abspath(__file__)), file)); s.g, s.c = f.getGlyphSet(), f.getBestCmap(); s.k = 1 / f['head'].unitsPerEm; s.k = 1 / s.shape('H')[0].bounds[3] * s.k; s.m = {}      # size 1 = the height of a capital
    def shape(s, ch):
        q0 = s.g[s.c[ord(ch)]]; p = DecomposingRecordingPen(s.g); q0.draw(p); rings = []; cur = []
        for op, a in p.value:
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur.append(a[0])
            elif op == 'qCurveTo':
                pts = [cur[-1], *a]; q = pts[0]
                for i in range(1, len(pts) - 1):
                    c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((c[0] + pts[i + 1][0]) / 2, (c[1] + pts[i + 1][1]) / 2); cur += [tuple((1 - t) ** 2 * q[j] + 2 * t * (1 - t) * c[j] + t * t * e[j] for j in (0, 1)) for t in (.25, .5, .75, 1)]; q = e
            elif op == 'curveTo': q, c1, c2, e = cur[-1], *a; cur += [tuple((1 - t) ** 3 * q[i] + 3 * t * (1 - t) ** 2 * c1[i] + 3 * t * t * (1 - t) * c2[i] + t ** 3 * e[i] for i in (0, 1)) for t in (.25, .5, .75, 1)]
            elif op in ('closePath', 'endPath'): rings.append(cur); cur = []
        o = Polygon()
        for r in rings:
            if len(r) > 2: o = o.symmetric_difference(Polygon(r).buffer(0))
        return affinity.scale(o, s.k, s.k, origin=(0, 0)), q0.width * s.k
HAND = Face('GochiHand-Regular.ttf')
def word(s, x, y, h, al='c', F=HAND, bold=.02, sp=.04, back=False, turn=0):       # x, y: the middle of the words (al 'l': their left end). back: written so that it reads right from behind
    o = []; at = 0
    for ch in s:
        g, a = F.shape(ch)
        if not g.is_empty: o.append(affinity.translate(affinity.scale(g, h, -h, origin=(0, 0)), at, h / 2))
        at += (a + sp) * h
    g = unary_union(o); b = g.bounds; g = g.buffer(bold).simplify(.008); g = affinity.translate(g, {'c': -(b[0] + b[2]) / 2, 'l': -b[0], 'r': -b[2]}[al], 0)
    if turn: g = affinity.rotate(g, turn, origin=(0, 0))
    if back: g = affinity.scale(g, -1, 1, origin=(0, 0))
    return affinity.translate(g, x, y)
A = []; B = []; BW, BH = d.BW, d.BH; R = random.Random(1963); X0, Y0 = d.MX, d.MY; X1, Y1 = X0 + d.N * d.S, Y0 + d.N * d.S
# ---- a hand is never quite straight
_w = [(R.uniform(.05, .5), R.uniform(0, 6.3), R.uniform(0, 6.3)) for _ in range(6)]
def sway(x, y, a=.34): return (x + a * sum(math.sin(k * y + p + .7 * k * x) for k, p, _ in _w) / 2.4, y + a * sum(math.sin(k * x + q - .6 * k * y) for k, _, q in _w) / 2.4)
def pen(pts, w, step=1.0, a=.34, soft=2, close=False):                       # a line drawn by hand through points
    o = []
    for p, q in zip(pts, pts[1:]):
        n = max(1, int(math.dist(p, q) / step)); o += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    o.append(pts[-1])
    for _ in range(soft): o = [o[0]] + [((u[0] + 2 * v[0] + t[0]) / 4, (u[1] + 2 * v[1] + t[1]) / 4) for u, v, t in zip(o, o[1:], o[2:])] + [o[-1]]
    return LineString([sway(*p, a) for p in o]).buffer(w / 2, quad_segs=6)
def curve(f, n=40): return [f(i / n) for i in range(n + 1)]
# ---- the head of the pad: a black band, the name cut out of it, two staples
band = box(1.4, 1.4, BW - 1.4, 16.4).buffer(-2.4).buffer(2.4, quad_segs=10)
STAPLES = [box(x - 8, 3.6, x + 8, 4.8).buffer(-.3).buffer(.3) for x in (46, BW - 46)]
A.append(band.difference(unary_union([word(d.TITLE, BW / 2, 11.9, 6.3, sp=.1, bold=.06)] + [Point(x, y).buffer(4.3) for x, y in d.HOLES])))
A += [LineString([(x, 18.5), (x + 1.3, 18.5)]).buffer(.1) for x in (2.2 + 2.6 * i for i in range(76))]                      # here the sheet tears off
# ---- the ruled lines, and the line of the margin (bare gold, see make_pcb.py)
RULES = [Y0 + d.S * i for i in range(18)]; A += [LineString([(1.4, y), (BW - 1.4, y)]).buffer(.075) for y in RULES]
MARGIN = [box(x - .16, 19.8, x + .16, BH - 1.6) for x in (11.3, 12.3)]
# ---- the spiral: a wall wherever two squares side by side are not neighbours in counting
at = {v: k for k, v in d.WHERE.items()}; E = []
for (c, r), n in at.items():
    x, y = X0 + d.S * c, Y0 + d.S * r
    for dc, dr, e in ((1, 0, ((1, 0), (1, 1))), (0, 1, ((0, 1), (1, 1)))):
        m = at.get((c + dc, r + dr))
        if m is None or abs(m - n) != 1: E.append(tuple((x + d.S * u, y + d.S * v) for u, v in e))
    if c == 0: E.append(((x, y), (x, y + d.S)))
    if r == 0: E.append(((x, y), (x + d.S, y)))
WALL = linemerge([LineString(e) for e in E]); WALL = list(WALL.geoms) if hasattr(WALL, 'geoms') else [WALL]
A += [pen(list(l.coords), .55, soft=3) for l in WALL]
# ---- the numbers
def circle(x, y, r, w=.3): a0 = R.uniform(0, 6.3); return pen(curve(lambda t: (x + (r + .25 * t) * 1.08 * math.cos(a0 + 6.9 * t), y + (r + .25 * t) * math.sin(a0 + 6.9 * t)), 50), w, a=.1, soft=0)
for n in d.WHERE:
    x, y = d.CELL(n); j = lambda: R.uniform(-.18, .18)
    if n == 1: A += [word('1', x, y + .5, 2.9), word('not a prime,', x, y + 3.0, 1.1), word('no lamp', x, y + 4.3, 1.1)]
    elif n in d.PRIMES: A += [word(str(n), x - 3.85, y - 2.3, 2.7 if n < 10 else 2.4, bold=.05), circle(x - 3.85, y - 2.3, 1.75)]
    else: A.append(word(str(n), x + j(), y + 2.0 + j(), 2.9, turn=R.uniform(-4, 4), bold=.03))
ONE = Point(d.CELL(1)[0], d.CELL(1)[1] + d.LAMP_Y).buffer(.9)                       # a dot of bare gold in place of a lamp
# ---- notes below
A += [word('Slide a switch: all multiples of its number go dark.', 15.5, Y1 + 8.7, 3.5, 'l'), word('After six switches 48 lights are left: the primes.', 15.5, Y1 + 20.7, 3.5, 'l')]
A += [word('Look at the diagonals. Nobody can fully explain them yet.', 15.5, Y1 + 28.9, 2.2, 'l', bold=.02)]
# ---- doodles: a cup stood here, somebody has fallen asleep, and a paper plane is on its way
CX, CY = 178.5, 221.0
def ring(r, w, t0, t1): return pen(curve(lambda t: (CX + (r + .25 * math.sin(5 * t)) * math.cos(t0 + (t1 - t0) * t), CY + (r + .2 * math.cos(7 * t)) * math.sin(t0 + (t1 - t0) * t)), 90), w, a=.12, soft=0)
A += [ring(14.2, .5, .3, 5.6), ring(13.5, .2, 1.2, 6.6), ring(14.9, .18, 3.0, 5.2)] + [Point(CX + u, CY + v).buffer(s) for u, v, s in ((-16.8, 5.0, .45), (-17.9, 2.2, .3), (-15.9, 8.4, .25))]
DX, DY = CX - .5, CY + 3.2
hx, hy = DX - 3.0, DY - 3.4
head = Point(hx, hy).buffer(3.3); back_ = pen([(DX + 9.3, DY + .9), (DX + 8.6, DY - 2.4), (DX + 6.0, DY - 4.9), (DX + 2.6, DY - 5.2), (DX - .5, DY - 3.6)], .42, a=.1, soft=5)
A += [back_.difference(head), pen(curve(lambda t: (hx + 3.3 * math.cos(6.5 * t + .2), hy + 3.1 * math.sin(6.5 * t + .2)), 40), .42, a=.1, soft=0), pen([(DX - 11.0, DY + 2.4), (DX + 11.0, DY + 2.4)], .42, a=.12)]
A += [pen(curve(lambda t: (DX - 9.0 + 12.5 * t, DY + .2 - .25 * math.sin(3 * t)), 20), .42, a=.06), pen([(DX - 9.0, DY + .2), (DX - 9.7, DY + 1.2), (DX - 9.0, DY + 2.2)], .42, a=0), pen([(DX + 3.5, DY + .2), (DX + 5.0, DY - 1.4)], .42, a=.05)]
A += [pen(curve(lambda t: (hx + o + 1.3 * t, hy + .3 + .55 * math.sin(math.pi * t)), 10), .3, a=0) for o in (-2.1, .4)] + [pen(curve(lambda t: (hx - .6 + .7 * t, hy + 1.6 + .25 * math.sin(math.pi * t)), 8), .26, a=0)]
A += [pen([(hx + u, hy - 2.9 + abs(u) * .3), (hx + u * 1.7 - .5, hy - 4.5 + abs(u) * .5)], .3, a=.05, soft=0) for u in (-1.5, -.5, .5, 1.4)]
A += [pen([(DX + u - z, DY + v - z), (DX + u + z, DY + v - z), (DX + u - z, DY + v + z), (DX + u + z, DY + v + z)], .34, step=.5, a=.06, soft=1) for u, v, z in ((1.6, -7.6, .75), (4.0, -9.6, 1.05), (7.2, -11.7, 1.35))]
PX, PY = 144.0, 230.5; plane = [[(0, 0), (11, -4.6), (4.4, 1.7), (0, 0)], [(11, -4.6), (4.4, 1.7), (5.2, 4.2), (6.6, 2.2)], [(11, -4.6), (6.6, 2.2), (8.6, 3.0), (11, -4.6)]]
A += [pen([(PX + u, PY + v) for u, v in l], .36, a=.1, soft=0) for l in plane]
tr = curve(lambda t: (PX - 2 - 19 * t, PY + 2.0 - 4.2 * math.sin(math.pi * 1.35 * t) + 1.5 * t), 60); A += [LineString(tr[i:i + 2]).buffer(.14) for i in range(0, 60, 3)]
# ==== behind: a page of music. Each square is a bar, each diode a note on the line of its prime. A bar without a note is a prime
T = lambda *a, **k: B.append(word(*a, back=True, **k))
for r in range(d.N):
    y = Y0 + d.S * (r + .5); top, low = y + d.LY(13), y + d.LY(2)
    for q in d.PRIMES: B.append(LineString([(X0 - .6, y + d.LY(q)), (X1, y + d.LY(q))]).buffer(.12)); T(str(q), X1 + 1.9, y + d.LY(q), 1.15, bold=.03)
    for c in range(d.N + 1): B.append(LineString([(X0 + d.S * c, top), (X0 + d.S * c, low)]).buffer(.3 if c == d.N else .1))
    B.append(LineString([(X0 - .6, top), (X0 - .6, low)]).buffer(.3 if r == d.N - 1 else .075))
B.append(LineString([(X1 + 3.6, Y0 + 6 + d.LY(13)), (X1 + 3.6, Y1 - 6 + d.LY(2))]).buffer(.35))
for n in d.WHERE:
    x, y = d.CELL(n); T(str(n), x - .4, y - 6.36, 1.45, 'r', bold=.03)
    f = d.FACTORS(n)
    if f:
        v = [d.LY(q) + d.A0[1] for q in f]; B.append(LineString([(x + d.NX, y + d.VY + .2), (x + d.NX, y + max(v))]).buffer(.15))
        B += [LineString([(x + d.NX, y + u), (x + d.A0[0], y + u)]).buffer(.15) for u in v]
T('The Sieve', BW - 15, 8.0, 6.0, 'l', bold=.05, sp=.07); T('for six switches and 224 lamps', BW - 15, 14.4, 2.4, 'l')
T('after Eratosthenes, about 240 BC,', 15, 6.6, 2.3, 'r'); T('and S. M. Ulam, 1963', 15, 10.2, 2.3, 'r')
M = BW / 2; T('Each bar is a number, each note is a diode. The line of the note is a prime factor.', BW - 15, Y1 + 6.6, 2.7, 'l'); T('A bar without a note is a prime. Nothing can put out its lamp.', BW - 15, Y1 + 12.6, 2.7, 'l')
T(f'{d.TITLE}   rev {d.REV}   {d.DATE[:4]}   MIT   haruka_apps', BW - 15, Y1 + 21.0, 2.0, 'l'); T(f'github.com/harukaappscreate/{d.NAME}', BW - 15, Y1 + 24.6, 2.0, 'l'); T('Notes: the bar of the diode lies on the line. Lamps: cathode to the left, seen from the front.', BW - 15, Y1 + 28.2, 2.0, 'l')
x, y = d.CELL(1); g = word('no lamp', x, y, 1.7, back=True, bold=.03); B = [b.difference(g.buffer(.45)) for b in B] + [g]
for p in d.PARTS:
    if p['kind'] == 'TP': T({'5V0': '5 V'}.get(p['value'], p['value']), p['pos'][0], p['pos'][1] - 2.3, 1.4)
T('USB-C, 5 V', 100.0 - 12.5, 4.0, 1.5)
A = [g.intersection(box(.7, .7, BW - .7, BH - .7)) for g in A]; B = [g.intersection(box(.7, .7, BW - .7, BH - .7)) for g in B]
