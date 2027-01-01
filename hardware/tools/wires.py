# Every wire follows a rule, so no router is needed. SEG: (net, 0 front / 2 back, x0, y0, x1, y1, width). VIA: (net, x, y)
import math, design as d
SEG = []; VIA = []
def path(net, layer, w, *p): SEG.extend((net, layer, *a, *b, w) for a, b in zip(p, p[1:]))
def via(net, x, y): VIA.append((net, round(x, 3), round(y, 3)))
V = d.VCC; X0 = d.CELL(1)[0] - 7 * d.S; ROWS = range(d.N); YR = lambda r: d.MY + d.S * (r + .5)
# ---- 5 V: along the right edge, and from there one rail over each row of squares. On the front the rails are the ruled lines of the paper
for r in ROWS: path(V, 0, .5, (d.V5BUS, YR(r) - 6), (X0 + d.V5, YR(r) - 6))
path(V, 0, 1.5, (d.V5BUS, d.TRUNK), *((d.V5BUS, YR(r) - 6) for r in ROWS))
# ---- one square
for n in d.WHERE:
    if n == 1: continue
    x, y = d.CELL(n); f = d.FACTORS(n); m = d.NODE(n); at = lambda u, v: (x + u, y + v)
    via(V, *at(d.V5, -6)); path(V, 2, .3, at(d.V5, -6), at(d.R_X - .51, -6)); path(m, 2, .2, at(d.R_X + .51, -6), at(2.5, -6), at(d.NX, d.VY)); via(m, *at(d.NX, d.VY))
    path(m, 0, .25, at(.9375, d.LAMP_Y), at(d.NX, d.LAMP_Y)); ys = [d.LAMP_Y]
    for q in f:
        v = d.LY(q) + d.A0[1]
        if q == 13: path(m, 2, .25, at(d.A0[0], v), at(d.NX, d.VY))
        else: path(m, 2, .25, at(d.A0[0], v), at(d.NX, v)); via(m, *at(d.NX, v)); ys.append(v)
    ys = sorted({d.VY, *ys}); path(m, 0, .25, *(at(d.NX, v) for v in ys))
# ---- the six lines: a bus along the left edge on the front, and from there one line in each row behind, as far as the last diode of the row
for q in d.PRIMES:
    L = d.LINE(q); used = []
    for r in ROWS:
        xs = [d.CELL(n)[0] + d.K0[0] for n in d.WHERE if d.WHERE[n][1] == r and q in d.FACTORS(n)]; key = d.WHERE[q][1] == r; y = YR(r) + d.LY(q)
        if key:                                                      # the switch: its two middle contacts, and from there to the line
            x, yc = d.CELL(q); at = lambda u, v: (x + u, yc + v); s = d.SW_Y; path(L, 0, .5, at(0, s - 1.2), at(0, s + 1.2)); v = d.LY(q)
            k = {2: [(0, v), (1.25, v)], 3: [(0, v), (1.25, v)], 5: [(0, s - 1.2), (0, v)], 7: [(0, s - 1.2), (0, v)], 11: [(0, s - 1.2), (0, .2), (-2.0, -1.0), (-2.0, v)], 13: [(0, s - 1.2), (0, .2), (-2.0, -1.0), (-2.0, v)]}[q]
            path(L, 0, .4, *(at(*p) for p in k)); via(L, *at(*k[-1])); xs.append(x + k[-1][0])
        if xs: used.append(y); via(L, d.BUS(q), y); path(L, 2, .2, (d.BUS(q), y), *((u, y) for u in sorted(xs)))
    path(L, 0, .6, *((d.BUS(q), y) for y in used))
# ---- power, behind the head of the pad
path('VBUS', 2, .6, (97.6, 7.58), (97.6, 11.2), (97.6, 14.2)); path('VBUS', 2, .6, (102.4, 7.58), (102.4, 11.2), (97.6, 11.2))
path('CC1', 2, .25, (98.75, 7.58), (98.75, 9.3)); via('CC1', 98.75, 9.3); path('CC1', 0, .25, (98.75, 9.3), (97.63, 10.42), (94.2, 10.42)); via('CC1', 94.2, 10.42); path('CC1', 2, .25, (94.2, 10.42), (92.4, 10.42))
path('CC2', 2, .25, (101.75, 7.58), (101.75, 8.7), (101.25, 9.3)); via('CC2', 101.25, 9.3); path('CC2', 0, .25, (101.25, 9.3), (102.37, 10.42), (105.8, 10.42)); via('CC2', 105.8, 10.42); path('CC2', 2, .25, (105.8, 10.42), (107.6, 10.42))
T = d.TRUNK; path(V, 2, 1.1, (102.14, 15.2), (102.14, T)); path(V, 2, 1.2, (102.14, 15.2), (108.05, 15.2)); path(V, 2, 1.6, (102.14, T), (115.5, T), (119.5, T), (125.0, T), (d.V5BUS, T))
for x in (115.5, 119.5): path(V, 2, .8, (x, 17.35), (x, T))
path(V, 2, 1.5, (d.V5BUS, T), (d.V5BUS, T + 1.4), (d.V5BUS, T + 2.8)); [via(V, d.V5BUS, T + i) for i in (0, 1.4, 2.8)]
# ---- GND: the areas of both sides, joined at many places
for r in ROWS:
    for c in range(1, d.N, 3):
        x = X0 + d.S * c - 5.0; via('GND', x, YR(r) - 5.0)
        if r: via('GND', x, YR(r) - 7.0)
    via('GND', 195.3, YR(r) - 3); via('GND', 195.3, YR(r) + 3); via('GND', 10.0, YR(r) - 6)
for x in range(30, 190, 20): via('GND', x, 207.0)
for x in (40, 60, 80, 120, 140, 160, 180): via('GND', x, 3.0 if x not in (120,) else 12.0)
