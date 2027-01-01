# Reads the finished board file again and looks for the mistakes that would stop it from working
import math, pcbnew, design as d
from collections import defaultdict
from shapely.geometry import Polygon, Point, LineString, box
from shapely.strtree import STRtree
b = pcbnew.LoadBoard('../' + d.NAME + '.kicad_pcb'); T = pcbnew.ToMM; X = lambda p: (T(p.x) - 50, T(p.y) - 40); F = {f.GetReference(): f for f in b.GetFootprints()}; bad = 0
def ok(s, c):
    global bad; bad += not c; print('ok ' if c else 'NO ', s)
P = lambda r, n: next((*X(a.GetPosition()), a.GetNetname()) for a in F[r].Pads() if a.GetNumber() == str(n)); net = lambda r, *k: [P(r, n)[2] for n in k]
want = {(p['ref'], k): n or '' for p in d.PARTS for k, n in p['pins'].items()}; pads = [(p['ref'], a) for p in d.PARTS for a in F[p['ref']].Pads() if a.GetNumber()]
ok(f'{len(pads)} pads have the net of the plan', all(want.get((r, a.GetNumber()), '') == a.GetNetname() for r, a in pads)); ok('every part is on its side', all(F[p['ref']].IsFlipped() == (p['side'] == 'B') for p in d.PARTS))
# ---- where does the copper really lead? Everything that touches is one piece, whatever net it says it has
C = []                                                                # (front?, back?, shape, name)
def polys(ps):
    ps = pcbnew.SHAPE_POLY_SET(ps); o = []
    for i in range(ps.OutlineCount()):
        R = lambda c: [X(c.CPoint(k)) for k in range(c.PointCount())]; p = Polygon(R(ps.Outline(i)), [R(ps.Hole(i, h)) for h in range(ps.HoleCount(i))]).buffer(0)
        if not p.is_empty: o.append(p)
    return o
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T: C.append((1, 1, Point(X(t.GetPosition())).buffer(T(t.GetWidth()) / 2), 'via'))
    else: l = t.GetLayer() == pcbnew.F_Cu; C.append((l, not l, LineString([X(t.GetStart()), X(t.GetEnd())]).buffer(T(t.GetWidth()) / 2), 'wire'))
for r, a in pads:
    for p in polys(a.GetEffectivePolygon()): C.append((a.IsOnLayer(pcbnew.F_Cu), a.IsOnLayer(pcbnew.B_Cu), p, (r, a.GetNumber())))
for z in b.Zones():
    l = z.GetLayer() == pcbnew.F_Cu
    for p in polys(z.GetFilledPolysList(z.GetLayer())): C.append((l, not l, p, 'area'))
par = list(range(len(C)))
def root(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
tr = STRtree([c[2] for c in C])
for i, c in enumerate(C):
    for j in tr.query(c[2]):
        if j > i and (c[0] and C[j][0] or c[1] and C[j][1]) and c[2].intersects(C[j][2]): par[root(i)] = root(j)
G = defaultdict(set); of = {}
for i, c in enumerate(C):
    if isinstance(c[3], tuple) and want.get(c[3]): G[root(i)].add(want[c[3]]); of.setdefault(c[3], set()).add(root(i))
piece = defaultdict(set)
for g, n in G.items():
    for m in n: piece[m].add(g)
ok(f'{len(piece)} nets: the copper of each one is a single piece, and no piece belongs to two', all(len(n) == 1 for n in G.values()) and all(len(g) == 1 for g in piece.values()))
# ---- the sieve, read from the copper alone: which lamps hang on which switch?
at = lambda r, k: next(iter(of[(r, str(k))])); gnd = at('J1', 'S1'); v5 = at('F1', 2); num = [n for n in d.WHERE if n > 1]
diode = [p['ref'] for p in d.PARTS if p['kind'] == 'NOTE']; lamp = {at(f'D{n}', 2): n for n in num}; hit = defaultdict(set)
for r in diode: hit[at(r, 1)].add(lamp[at(r, 2)])
ok(f'{len(num)} lamps: resistor from 5 V to the anode, cathode to GND, and no lamp is joined to another', len(lamp) == len(num) and all(at(f'R{n}', 1) == v5 and at(f'R{n}', 2) == at(f'D{n}', 2) and at(f'D{n}', 1) == gnd for n in num))
ok(f'{len(diode)} diodes: each switch reaches exactly the multiples of its number, and not the number itself: ' + ', '.join(f'{q}: {len(hit[at(f"SW{q}", 2)])}' for q in d.PRIMES), all(hit[at(f'SW{q}', 2)] == {n for n in num if n % q == 0 and n != q} for q in d.PRIMES) and len(hit) == 6)
ok('6 switches: both middle contacts on the line, one end to GND, the other end free', all(at(f'SW{q}', 2) == at(f'SW{q}', 5) and at(f'SW{q}', 3) == at(f'SW{q}', 6) == gnd and net(f'SW{q}', 1, 4) == ['', ''] for q in d.PRIMES))
never = set(num) - set().union(*hit.values()); ok(f'{len(never)} lamps that no switch can reach: they are the primes up to 225', never == {n for n in num if all(n % k for k in range(2, n))})
# ---- places: counting along the spiral, each lamp is one square further
pos = {n: X(F[f'D{n}'].GetPosition()) for n in num}; ok('the lamps stand on the spiral: from each number to the next it is one square, and square numbers stand on a diagonal', all(abs(math.dist(pos[n], pos[n + 1]) - d.S) < .01 for n in num if n + 1 in pos) and all(abs(abs(pos[k * k][0] - pos[(k + 2) ** 2][0]) - d.S) < .01 for k in range(2, 14)))
ok('each diode lies with its cathode on the line of its prime', all(abs(P(r, 1)[1] - (d.CELL(int(r[1:]) % 1000)[1] + d.LY(d.PRIMES[int(r[1:]) // 1000 - 1]))) < .01 for r in diode))
# ---- power
ok('USB-C: the mouth points to the upper edge', P('J1', 'A5')[1] > 6); ok('USB-C: each CC pin has its own 5.1k to GND', {tuple(net(r, 1, 2)) for r in ('R1001', 'R1002')} == {('CC1', 'GND'), ('CC2', 'GND')}); ok('surge diode: cathode (1) at 5 V; fuse between VBUS and 5 V', net('D1', 1, 2) == ['5V0', 'GND'] and net('F1', 1, 2) == ['VBUS', '5V0'])
# ---- print against openings of the solder mask: 0.15 mm
def shape(g):
    k = g.GetShape(); w = T(g.GetWidth()) / 2
    if k == pcbnew.SHAPE_T_POLY: return [p.buffer(w) if w > 0 else p for p in polys(g.GetPolyShape())]
    if k == pcbnew.SHAPE_T_SEGMENT: return [LineString([X(g.GetStart()), X(g.GetEnd())]).buffer(w)]
    if k == pcbnew.SHAPE_T_CIRCLE: r = T(g.GetRadius()); c = Point(X(g.GetCenter())); return [c.buffer(r + w).difference(c.buffer(r - w))]
    raise Exception(k)
def tbox(g): q = g.GetBoundingBox(); return [box(T(q.GetLeft()) - 50, T(q.GetTop()) - 40, T(q.GetRight()) - 50, T(q.GetBottom()) - 40)]
for nm, si, ma in (('front', pcbnew.F_SilkS, pcbnew.F_Mask), ('back', pcbnew.B_SilkS, pcbnew.B_Mask)):
    S = []; W = []
    for g in b.GetDrawings():
        if g.GetLayer() == si: S += tbox(g) if g.Type() == pcbnew.PCB_TEXT_T else shape(g)
        if g.GetLayer() == ma: W += shape(g)
    for f in F.values():
        for g in f.GraphicalItems():
            if g.GetLayer() == si and not isinstance(g, pcbnew.FP_TEXT): S += shape(g)
        for a in f.Pads():
            if a.IsOnLayer(ma): W += [p.buffer(T(a.GetSolderMaskExpansion())) for p in polys(a.GetEffectivePolygon())]
    tr = STRtree(W); mn = min([s.distance(W[j]) for s in S for j in tr.query(s.buffer(.5))] + [9]); thin = [p for s in S for p in [s.difference(s.buffer(-.074).buffer(.078))] if p.area > .03]
    if mn < .15: print('      near', sorted({(round(s.centroid.x, 1), round(s.centroid.y, 1)) for s in S for j in tr.query(s.buffer(.2)) if s.distance(W[j]) < .15})[:12])
    ok(f'print, {nm}: {mn:.2f} mm away from every opening', mn >= .15); print('      narrower than 0.15 mm:', len(thin), 'places', [(round(p.centroid.x), round(p.centroid.y)) for p in thin[:6]])
L = defaultdict(float)
for t in b.GetTracks():
    if t.Type() != pcbnew.PCB_VIA_T: L[round(T(t.GetWidth()), 2)] += T(t.GetLength())
print('wires (width: mm)', {k: round(v) for k, v in sorted(L.items())}, 'holes', sum(t.Type() == pcbnew.PCB_VIA_T for t in b.GetTracks())); print('mistakes', bad)
