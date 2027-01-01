# The library ../lib with a copy of every symbol and footprint of this board, so that it looks the same in every version of KiCad.
import os, shutil, copy, uuid, random as _r
from sexp import *
import libinfo, design as d
OUT = '../lib/'; N = 'SieveParts'; PT = OUT + N + '.pretty/'; shutil.rmtree(PT, ignore_errors=True); os.makedirs(PT); S = Sym; G = 2.54
_R = _r.Random(17); U = lambda: str(uuid.UUID(int=_R.getrandbits(128), version=4))
font = lambda h=False: [S('effects'), [S('font'), [S('size'), 1.27, 1.27]]] + ([S('hide')] if h else [])
pr = lambda k, v, x, y, h=False: [S('property'), k, v, [S('at'), x, y, 0], font(h)]
def symbol(name, ref, left, right, w, fp, desc, url=''):
    n = max(len(left), len(right)); top = round((n - 1) / 2) * G
    body = [S('symbol'), name + '_0_1', [S('rectangle'), [S('start'), -w / 2, top + G], [S('end'), w / 2, top - n * G], [S('stroke'), [S('width'), .254], [S('type'), S('default')]], [S('fill'), [S('type'), S('background')]]]]
    ps = [S('symbol'), name + '_1_1']
    for sd, lst in ((0, left), (1, right)):
        for i, p in enumerate(lst):
            if not p: continue
            num, nm, ty = p; ps.append([S('pin'), S(ty), S('line'), [S('at'), (-w / 2 - G) if sd == 0 else (w / 2 + G), top - i * G, 0 if sd == 0 else 180], [S('length'), G], [S('name'), nm, font()], [S('number'), str(num), font()]])
    return [S('symbol'), name, [S('pin_names'), [S('offset'), 1.016]], [S('in_bom'), S('yes')], [S('on_board'), S('yes')], pr('Reference', ref, 0, top + 2 * G), pr('Value', name, 0, top - (n + 1) * G), pr('Footprint', fp, 0, 0, True), pr('Datasheet', url, 0, 0, True), pr('ki_description', desc, 0, 0, True), body, ps]
own = []
for l, n in d.SRC_SYM:
    if l == N: continue
    q = copy.deepcopy(libinfo.resolve(l, n))
    for p in find(q, 'property'):
        if p[1] == 'Footprint' and p[2]: p[2] = N + ':' + p[2].split(':')[-1]
    own.append(q)
open(OUT + N + '.kicad_sym', 'w').write(dump([S('kicad_symbol_lib'), [S('version'), S('20220914')], [S('generator'), S('kicad_symbol_editor')], *own]) + '\n')
ismodel = lambda x: isinstance(x, list) and x and x[0] == 'model'
M = lambda n, x=0, y=0, z=0: [S('model'), '${KIPRJMOD}/lib/' + N + '.3dshapes/' + n + '.wrl', [S('offset'), [S('xyz'), x, y, z]], [S('scale'), [S('xyz'), 1, 1, 1]], [S('rotate'), [S('xyz'), 0, 0, 0]]]
def take(l, n, nosilk=False):
    q = parse(open(f'/usr/share/kicad/footprints/{l}.pretty/{n}.kicad_mod').read())[0]
    if nosilk: q = [x for x in q if not (isinstance(x, list) and x and str(x[0]).startswith('fp_') and x[0] != 'fp_text' and find1(x, 'layer')[1] == 'F.SilkS')]
    for x in q:                                      # lines of print are at least 0.15 mm wide at the factory
        if isinstance(x, list) and x and str(x[0]).startswith('fp_') and x[0] != 'fp_text' and find1(x, 'layer')[1] == 'F.SilkS':
            w = find1(find1(x, 'stroke'), 'width') if find1(x, 'stroke') else find1(x, 'width')
            if w and 0 < float(w[1]) < .15: w[1] = .15
            if n == 'TestPoint_Pad_D1.5mm' and x[0] == 'fp_circle': find1(x, 'end')[1:] = [0, 1.1]
    if n.startswith(('Fuse_1812', 'SW_')): q = [x for x in q if not ismodel(x)]
    if n.startswith('SW_'): q.append(M('Slide_switch'))
    open(PT + n + '.kicad_mod', 'w').write(dump(q) + '\n')
for f in d.SRC_FP:
    l, n = f.split(':')
    if l != N: take(l, n, nosilk=n.startswith(('LED_0805', 'R_0402', 'D_SOD-523', 'SW_', 'MountingHole', 'USB_C')))
for k, h, x in (('sym', '.kicad_sym', 'sym'), ('fp', '.pretty', 'fp')): open(f'../{k}-lib-table', 'w').write(f'({x}_lib_table\n  (version 7)\n  (lib (name "{N}")(type "KiCad")(uri "${{KIPRJMOD}}/lib/{N}{h}")(options "")(descr "{d.TITLE}"))\n)\n')
print(len(os.listdir(PT)), 'footprints', len(own), 'symbols')
