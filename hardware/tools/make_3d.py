# 3D shape of the slide switch: KiCad has no model for it. Sizes from the maker's drawing, details simplified
import math, os
K = 1 / 2.54; OUT = '../lib/SieveParts.3dshapes/'; os.makedirs(OUT, exist_ok=True); v = '%.3f %.3f %.3f'
def solid(p, f, c): return 'Shape { appearance Appearance { material Material { diffuseColor ' + v % c + ' specularColor .3 .3 .3 shininess .3 } } geometry IndexedFaceSet { solid FALSE coord Coordinate { point [ ' + ', '.join(v % tuple(a * K for a in q) for q in p) + ' ] } coordIndex [ ' + ' '.join(' '.join(map(str, q)) + ' -1' for q in f) + ' ] } }\n'
def box(x0, y0, z0, x1, y1, z1, c): return solid([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], c)
ME = (.74, .74, .76); BK = (.07, .07, .08); BL = (.13, .27, .52); WH = (.93, .92, .88); NI = (.78, .78, .76)
save = lambda n, s: open(OUT + n + '.wrl', 'w').write('#VRML V2.0 utf8\n# RETRO SIEVE 48, (c) 2027 haruka_apps, MIT License\n' + s)
# body 9 x 3.6 mm (the outline of KiCad's footprint), steel frame, knob 1.5 x 1.5 x 2 mm with 2 mm of travel; heights are about right. The knob stands on the side of pins 1 and 4
save('Slide_switch', box(-4.5, -1.8, .3, 4.5, 1.8, 2.9, BK) + box(-4.5, -1.8, 2.9, 4.5, 1.8, 3.5, NI) + box(-1.8, -.8, 3.45, 1.8, .8, 3.53, (.25, .25, .26)) + box(-1.75, -.75, 3.5, -.25, .75, 5.5, BK) + ''.join(box(x - .3, y - .35, 0, x + .3, y + .35, .5, ME) for x in (-2.5, 0, 2.5) for y in (-1.6, 1.6)))
print('1 shape')
