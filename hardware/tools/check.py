# Checks the connections in design.py: does every pin exist, and has every net at least two ends?
from collections import defaultdict
import libinfo, design as d, fplib
from sexp import *
nl = parse(open('../lib/SieveParts.kicad_sym').read())[0]; err = []; nets = defaultdict(list)
for p in d.PARTS:
    ps = libinfo.pins(next(s for s in find(nl, 'symbol') if s[1] == p['sym'])); nums = {q['num'] for q in ps}
    err += [(p['ref'], 'the symbol has no pin', k) for k in p['pins'] if k not in nums] + [(p['ref'], 'nothing said about pin', q['num'], q['name']) for q in ps if q['num'] not in p['pins'] and q['type'] != 'no_connect']
    pads = {q['n'] for q in fplib.fp(p['fp'])['pads'] if q['n']}
    for k, n in p['pins'].items():
        if k not in pads: err.append((p['ref'], 'the footprint has no pad', k, n))
        if n: nets[n].append((p['ref'], k))
err += [('net', n, 'has one end only', v) for n, v in nets.items() if len(v) < 2]
assert len({p['ref'] for p in d.PARTS}) == len(d.PARTS)
print('parts', len(d.PARTS), 'nets', len(nets), 'pins', sum(map(len, nets.values())), 'errors', len(err)); [print('  ', e) for e in err]
