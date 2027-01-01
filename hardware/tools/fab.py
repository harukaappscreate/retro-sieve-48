# Files for the factory: Gerbers, drill files, places, parts list
import subprocess, os, csv, shutil, glob, zipfile
from collections import OrderedDict
import design as d
P = '../'; N = d.NAME; O = P + 'manufacturing/'; shutil.rmtree(O, ignore_errors=True); os.makedirs(O + 'gerber')
r = lambda *a: subprocess.run(['kicad-cli', *a], capture_output=True, text=True)
r('pcb', 'export', 'gerbers', P + N + '.kicad_pcb', '-o', O + 'gerber/', '-l', 'F.Cu,B.Cu,F.Paste,B.Paste,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts')
r('pcb', 'export', 'drill', P + N + '.kicad_pcb', '-o', O + 'gerber/', '--format', 'excellon', '--excellon-separate-th', '--generate-map', '--map-format', 'gerberx2')
r('pcb', 'export', 'pos', P + N + '.kicad_pcb', '-o', O + N + '_positions.csv', '--format', 'csv', '--units', 'mm', '--side', 'both')
SRC = {x['MPN']: (x['Shop'] + ' ' + x['Link']).strip() for x in csv.DictReader(open('sources.csv'))}
MAKER = {'USB4105': 'GCT', 'RC0': 'YAGEO', 'CC0805': 'YAGEO', 'MF-MSMF': 'Bourns', 'SMF5': 'Littelfuse', 'LTST': 'Lite-On', 'JS20': 'C&K', '1N4148': 'BORN'}
NOTE = {'JS202011JCQN': 'Front. Slide switch. Either way round fits; only the side to slide to changes', 'LTST-C171TBKT': 'Front. Cathode to the left. Take all from one reel, so that they look alike', '1N4148WT': 'Any 1N4148WT in SOD-523. Cathode on the line', 'RC0402FR-072K2L': 'Any 0402 resistor of 2.2k will do. Less is brighter, but takes more current'}
g = OrderedDict(); maker = lambda m: next(q for k, q in MAKER.items() if m.startswith(k))
for p in d.PARTS:
    if not p['nobom']: g.setdefault((p['mpn'], p['side']), []).append(p)
with open(O + N + '_bom.csv', 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['Refs', 'Qty', 'Value', 'Package', 'Manufacturer', 'MPN', 'Side', 'Source', 'Notes'])
    for (m, s), x in g.items():
        v = {p['value'] for p in x}; v = v.pop() if len(v) == 1 else 'slide switch'
        w.writerow([' '.join(p['ref'] for p in x), len(x), v, x[0]['fp'].split(':')[1], maker(m), m, 'bottom' if s == 'B' else 'top', SRC[m], NOTE.get(m, '')])
z = zipfile.ZipFile(O + N + '_gerbers.zip', 'w', zipfile.ZIP_DEFLATED); [z.write(x, os.path.basename(x)) for x in sorted(glob.glob(O + 'gerber/*'))]; z.close()
print(len(os.listdir(O + 'gerber')), 'Gerber and drill files,', len(g), 'kinds of parts,', sum(len(x) for x in g.values()), 'parts')
