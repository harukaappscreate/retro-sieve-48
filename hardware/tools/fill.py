# Fills the areas and runs KiCad's design rule check (from Python, KiCad 7)
import pcbnew,sys,re,collections
p='../'+__import__('design').NAME+'.kicad_pcb'; b=pcbnew.LoadBoard(p); pcbnew.ZONE_FILLER(b).Fill(b.Zones()); b.Save(p)
b=pcbnew.LoadBoard(p); pcbnew.WriteDRCReport(b,'/tmp/sieve/drc.txt',pcbnew.EDA_UNITS_MILLIMETRES,True)
s=open('/tmp/sieve/drc.txt').read(); c=collections.Counter(re.findall(r'^\[(\w+)\]',s,re.M)); print(dict(c)); print(re.findall(r'\*\* Found.*',s))
