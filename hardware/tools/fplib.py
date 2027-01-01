# Reads footprints (KiCad 7) and gives pads, holes and outlines
import re, math, functools
L = '/usr/share/kicad/footprints/'; NP = '../lib/SieveParts.pretty'
def parse(s):
    out = []; st = [out]
    for t in re.findall(r'"(?:[^"\\]|\\.)*"|\(|\)|[^\s()]+', s):
        if t == '(': n = []; st[-1].append(n); st.append(n)
        elif t == ')': st.pop()
        else: st[-1].append(t.strip('"'))
    return out[0]
def get(n, k): return [x for x in n if isinstance(x, list) and x and x[0] == k]
@functools.lru_cache(None)
def fp(full):
    lib, name = full.split(':'); r = parse(open((NP if lib == 'SieveParts' else L + lib + '.pretty') + f'/{name}.kicad_mod').read()); pads = []; crt = []
    for p in get(r, 'pad'):
        at = [float(v) for v in get(p, 'at')[0][1:]]; sz = [float(v) for v in get(p, 'size')[0][1:3]]; dr = get(p, 'drill'); d = None
        if dr: v = [x for x in dr[0][1:] if not isinstance(x, list) and x != 'oval']; d = float(v[0]) if v else None
        if len(at) > 2 and at[2] % 180 == 90: sz = sz[::-1]
        pads.append(dict(n=p[1], t=p[2], s=p[3], x=at[0], y=at[1], w=sz[0], h=sz[1], d=d))
    for n in r:
        if isinstance(n, list) and n and str(n[0]).startswith('fp_') and n[0] != 'fp_text' and 'CrtYd' in str(get(n, 'layer')):
            if n[0] == 'fp_circle': c = [float(v) for v in get(n, 'center')[0][1:]]; e = [float(v) for v in get(n, 'end')[0][1:]]; q = math.dist(c, e); crt += [(c[0] - q, c[1] - q), (c[0] + q, c[1] + q)]
            else: crt += [(float(q[1]), float(q[2])) for k in ('start', 'end') for q in get(n, k)]
    allp = [(p['x'] + s * p['w'] / 2, p['y'] + s * p['h'] / 2) for p in pads for s in (-1, 1)]; o = crt or allp
    return dict(pads=pads, crt=(min(a for a, _ in o), min(b for _, b in o), max(a for a, _ in o), max(b for _, b in o)))
