# Makes the KiCad 7 board from design.py, the wires of wires.py, and the print of pad.py. Two layers. Yellow solder mask, black print, a little bare gold
import json, math, pcbnew
from pcbnew import ToMM, VECTOR2I
import design, place, wires, pad
from shapely.geometry import box, Point, Polygon, LineString
from shapely.ops import unary_union
OUT = '../'; NAME = design.NAME; OX, OY = 50.0, 40.0; LIB = OUT + 'lib/SieveParts.pretty'
rec = json.load(open(OUT + 'symbol_records.json')); BW, BH = design.BW, design.BH; MM = lambda v: pcbnew.FromMM(float(v))
def V(x, y): return VECTOR2I(MM(round(float(OX + x), 4)), MM(round(float(OY + y), 4)))
F, B = pcbnew.F_Cu, pcbnew.B_Cu; FS, BS, E = pcbnew.F_SilkS, pcbnew.B_SilkS, pcbnew.Edge_Cuts
b = pcbnew.BOARD(); b.SetCopperLayerCount(2)
ds = b.GetDesignSettings(); ds.SetBoardThickness(MM(1.6)); ds.m_TrackMinWidth = MM(.15); ds.m_ViasMinSize = MM(.6); ds.m_MinThroughDrill = MM(.2); ds.m_MinClearance = MM(.15); ds.m_CopperEdgeClearance = MM(.3); ds.m_HoleToHoleMin = MM(.25); ds.m_SilkClearance = 0; ds.m_NetSettings.m_DefaultNetClass.SetClearance(MM(.15)); ds.m_HoleClearance = MM(.18); ds.m_MinResolvedSpokes = 1
nets = {}
for p in design.PARTS:
    for n in p['pins'].values():
        if n and n not in nets: nets[n] = pcbnew.NETINFO_ITEM(b, n); b.Add(nets[n])
mx = 0; WIN = {'F': [], 'B': []}                                    # openings of the solder mask, for the print
for p in place.PARTS:
    lib, name = p['fp'].split(':'); f = pcbnew.FootprintLoad(LIB, name); f.SetFPID(pcbnew.LIB_ID(lib, name)); f.SetReference(p['ref']); f.SetValue(p['value'])
    b.Add(f); f.SetPosition(V(*p['pos'])); f.SetOrientationDegrees(p['rot'])
    if p['side'] == 'B': f.Flip(V(*p['pos']), True)
    r = rec[p['ref']]; f.SetPath(pcbnew.KIID_PATH('/' + r['sheet'] + '/' + r['sym'])); f.SetProperty('Sheetname', r['sheetname']); f.SetProperty('Sheetfile', r['sheetfile'])
    if p['mpn']: f.SetProperty('MPN', p['mpn'])
    if p['nobom']: f.SetAttributes(f.GetAttributes() | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES)
    for a in f.Pads():
        n = p['pins'].get(a.GetNumber())
        if n: a.SetNet(nets[n])
    H = [(ToMM(a.GetPosition().x) - OX, ToMM(a.GetPosition().y) - OY, a.GetNumber()) for a in f.Pads()]
    for q in p['g']['pads']: mx = max(mx, min(math.hypot(q['x'] - u[0], q['y'] - u[1]) for u in H if u[2] == q['n']))
    for q in p['g']['pads']:
        for s in 'FB':
            if q['t'] != 'smd' or s == p['side']: WIN[s].append(q['poly'])
    f.Reference().SetVisible(False); f.Value().SetVisible(False)
print('places: KiCad and the plan differ by at most %.3f mm' % mx)
def shp(layer, w, kind): s = pcbnew.PCB_SHAPE(b); s.SetLayer(layer); s.SetWidth(MM(w)); s.SetShape(kind); return s
def line(x0, y0, x1, y1, layer, w): s = shp(layer, w, pcbnew.SHAPE_T_SEGMENT); s.SetStart(V(x0, y0)); s.SetEnd(V(x1, y1)); b.Add(s)
def arc3(p, m, q, layer=E, w=.1): k = shp(layer, w, pcbnew.SHAPE_T_ARC); k.SetArcGeometry(V(*p), V(*m), V(*q)); b.Add(k)
def geo(g, layer):
    for g_ in (g.geoms if hasattr(g, 'geoms') else [g]):
        if g_.is_empty or g_.geom_type != 'Polygon' or g_.area < .02: continue
        ps = pcbnew.SHAPE_POLY_SET(); ps.NewOutline(); [ps.Append(MM(round(OX + x, 4)), MM(round(OY + y, 4))) for x, y in list(g_.exterior.coords)[:-1]]
        for h in g_.interiors: hi = ps.NewHole(0); [ps.Append(MM(round(OX + x, 4)), MM(round(OY + y, 4)), 0, hi) for x, y in list(h.coords)[:-1]]
        ps.Fracture(pcbnew.SHAPE_POLY_SET.PM_FAST)
        for i in range(ps.OutlineCount()): one = pcbnew.SHAPE_POLY_SET(); one.AddOutline(ps.Outline(i)); s = shp(layer, 0, pcbnew.SHAPE_T_POLY); s.SetFilled(True); s.SetPolyShape(one); b.Add(s)
r = design.RAD; k = r * (1 - math.sqrt(.5))
for q in ((r, 0, BW - r, 0), (BW, r, BW, BH - r), (BW - r, BH, r, BH), (0, BH - r, 0, r)): line(*q, E, .1)
arc3((BW - r, 0), (BW - k, k), (BW, r)); arc3((BW, BH - r), (BW - k, BH - k), (BW - r, BH)); arc3((r, BH), (k, BH - k), (0, BH - r)); arc3((0, r), (k, k), (r, 0))
# ---- wires
LY = [F, None, B]; seen = set()
def track(n, l, x0, y0, x1, y1, w): t = pcbnew.PCB_TRACK(b); t.SetStart(V(x0, y0)); t.SetEnd(V(x1, y1)); t.SetWidth(MM(w)); t.SetLayer(LY[l]); t.SetNet(nets[n]); b.Add(t)
for q in wires.SEG: track(*q)
for n, x, y in wires.VIA:
    if (x, y) in seen: continue
    seen.add((x, y)); v = pcbnew.PCB_VIA(b); v.SetPosition(V(x, y)); v.SetDrill(MM(.3)); v.SetWidth(MM(.6)); v.SetNet(nets[n]); b.Add(v)
print('wires', len(wires.SEG), 'vias', len(seen))
# ---- bare gold: two staples, the double line of the margin, and the dot in the square of number 1
for g in pad.STAPLES + pad.MARGIN + [pad.ONE]: geo(g, pcbnew.F_Mask); WIN['F'].append(g)
for x, y, s in design.FID: WIN[s].append(Point(x, y).buffer(1.0))
inner = lambda e, q: box(e + q, e + q, BW - e - q, BH - e - q).buffer(q, quad_segs=12)
# ---- print: kept 0.16 mm away from every opening
for s, L_, items in (('F', FS, pad.A), ('B', BS, pad.B)):
    ink = unary_union(items); cut = ink.difference(unary_union(WIN[s]).buffer(.2)).buffer(-.08).buffer(.08); print('print', s, 'area %.0f mm2, cut away %.1f mm2' % (cut.area, ink.area - cut.area)); geo(cut, L_)
t = pcbnew.PCB_TEXT(b); t.SetText('WayWayWay'); t.SetLayer(BS); t.SetMirrored(True); t.SetTextSize(VECTOR2I(MM(1.3), MM(1.3))); t.SetTextThickness(MM(.18)); t.SetPosition(V(28.0, 233.2)); b.Add(t)      # the factory puts its number here
for i, (x, y, sd) in enumerate(design.FID):
    f = pcbnew.FootprintLoad(LIB, 'Fiducial_1mm_Mask2mm'); f.SetFPID(pcbnew.LIB_ID('SieveParts', 'Fiducial_1mm_Mask2mm')); f.SetReference(f'FID{i + 1}'); b.Add(f); f.SetPosition(V(x, y))
    if sd == 'B': f.Flip(V(x, y), True)
    f.SetAttributes(f.GetAttributes() | pcbnew.FP_BOARD_ONLY | pcbnew.FP_EXCLUDE_FROM_BOM | pcbnew.FP_EXCLUDE_FROM_POS_FILES); f.Reference().SetVisible(False); f.Value().SetVisible(False)
# ---- areas
def zone(layer, net, g, pri=0, solid=False, clr=.2):
    z = pcbnew.ZONE(b); z.SetLayer(layer); z.SetNet(nets[net]); o = z.Outline(); o.NewOutline(); [o.Append(MM(OX + x), MM(OY + y)) for x, y in list(g.exterior.coords)[:-1]]
    for h in g.interiors: hi = o.NewHole(0); [o.Append(MM(OX + x), MM(OY + y), 0, hi) for x, y in list(h.coords)[:-1]]
    z.SetLocalClearance(MM(clr)); z.SetMinThickness(MM(.2)); z.SetThermalReliefGap(MM(.2)); z.SetThermalReliefSpokeWidth(MM(.3)); z.SetAssignedPriority(pri)
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL if solid else pcbnew.ZONE_CONNECTION_THERMAL); z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
zone(F, 'GND', inner(.5, 3.5)); zone(B, 'GND', inner(.5, 3.5).difference(unary_union([box(2.0, y + design.LY(13) - .5, pad.X1 + 1.0, y + design.LY(2) + .5) for y in (pad.Y0 + design.S * (r + .5) for r in range(design.N))])))      # behind: no copper between the lines of the music
b.Save(OUT + NAME + '.kicad_pcb'); print('saved')
