# Pads and outlines of all parts at their places (from design.py), and whether anything overlaps. The back is mirrored
import math, fplib
from design import *
from shapely.geometry import Polygon, Point, box
def turn(x, y, r): a = math.radians(r); return (x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a))
def geom(p):
    f = fplib.fp(p['fp']); s = -1 if p['side'] == 'B' else 1
    def tr(x, y): x, y = turn(x, y, p['rot']); return s * x + p['pos'][0], y + p['pos'][1]
    c = f['crt']
    if p['kind'] == 'HOLE': c = (-3.2, -3.2, 3.2, 3.2)
    poly = Polygon([tr(c[0], c[1]), tr(c[2], c[1]), tr(c[2], c[3]), tr(c[0], c[3])]); pads = []
    for q in f['pads']:
        if not q['n'] and q['t'] == 'smd': continue
        x, y = tr(q['x'], q['y']); h, k = q['w'] / 2, q['h'] / 2
        pads.append(dict(n=q['n'], t=q['t'], s=q['s'], x=x, y=y, w=q['w'], h=q['h'], d=q['d'], poly=Point(x, y).buffer(h) if q['s'] == 'circle' else Polygon([tr(q['x'] + a * h, q['y'] + b * k) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), square=abs(p['rot'] % 90) < 1e-6))
    return dict(crt=poly, pads=pads)
for p in PARTS: p['g'] = geom(p)
if __name__ == '__main__':
    err = []; board = box(0, 0, BW, BH)
    for i, a in enumerate(PARTS):
        A = a['g']['crt']
        if a['kind'] not in ('USB', 'HOLE') and not box(.5, .5, BW - .5, BH - .5).contains(A): err.append(('edge', a['ref'], a['value']))
        for b in PARTS[i + 1:]:
            if a['side'] == b['side'] and A.intersection(b['g']['crt']).area > .02: err.append((a['ref'], a['value'], b['ref'], b['value'], a['side'], round(A.intersection(b['g']['crt']).area, 2)))
        for q in a['g']['pads']:
            if q['t'] == 'smd': continue
            for b in PARTS:
                if b['side'] != a['side'] and q['poly'].buffer(.15).intersects(b['g']['crt']): err.append(('leg', a['ref'], a['value'], q['n'], b['ref'], b['value'], round(q['x'], 1), round(q['y'], 1)))
    print('parts', len(PARTS), 'overlaps', len(err)); [print('  ', e) for e in err[:60]]
