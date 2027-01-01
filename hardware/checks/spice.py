#!/usr/bin/env python3
"""The sieve in ngspice. The circuit is read from ../tools/design.py, so what is calculated here is what is wired. All 64 ways to set the six switches are tried, and the question is:
are exactly the lamps lit that plain arithmetic says? Then the currents, and how much room there is for lamps that need less voltage and diodes that need more."""
import os, re, subprocess, sys, tempfile, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../tools'); import design as d
n0 = lambda x: '0' if x == 'GND' else x; NUM = [n for n in d.WHERE if n > 1]; Q = d.PRIMES; CASES = [tuple(i >> k & 1 for k in range(6)) for i in range(64)]
# blue lamp: 2.67 V at 1 mA, 3.3 V at 20 mA (the typical value of the data sheet). 1N4148: 0.62 V at 1 mA
MODELS = """.model blue D(IS=2.6e-21 N=2.5 RS=23 BV=50)
.model note D(IS=2.52e-9 N=1.752 RS=.568 BV=100 IBV=100u)
"""
def run(cases, lamp=0., diode=0., seed=None, vcc=5.0, rsw=.07):           # lamp, diode: volts more (or less) than usual. seed: every lamp a little different
    r = random.Random(seed); o = ['sieve', MODELS, f'VCC 5V0 0 {vcc}']
    for p in d.PARTS:
        q = {k: n0(v) for k, v in p['pins'].items() if v}; ref = p['ref']
        if ref.startswith('R') and ref[1:].isdigit() and int(ref[1:]) < 1000: o.append(f"R{ref} {q['1']} {q['2']} 2200")
        elif p['kind'] == 'LAMP': dv = lamp + (r.gauss(0, .05) if seed is not None else 0); o += [f"V{ref} {q['2']} a{ref} {dv:.4f}", f"D{ref} a{ref} {q['1']} blue"]
        elif p['kind'] == 'NOTE':                                          # the copper of each line counts as 0.6 ohm in one place, more than its longest way has
            o += [f"V{ref} {q['2']} a{ref} {diode:.4f}", f"D{ref} a{ref} W{q['1']} note"]
    for k in Q: o += [f'RW{k} WL{k} L{k} .6', f'VM{k} L{k} M{k} 0', f'RSW{k} M{k} 0 1e9']
    o += ['.options gmin=1e-13 reltol=1e-4', '.control', 'set noaskquit', 'set width=200']
    for c in cases:
        for k, v in zip(Q, c): o.append(f'alter RSW{k} = {rsw if v else "1e9"}')
        o += ['op', 'echo CASE'] + [f'print vd{n}#branch' for n in NUM] + [f'print vm{k}#branch' for k in Q] + ['print vcc#branch']
    o += ['quit', '.endc', '.end']; f = tempfile.NamedTemporaryFile('w', suffix='.cir', delete=False); f.write('\n'.join(o)); f.close(); t = subprocess.run(['ngspice', '-b', f.name], capture_output=True, text=True).stdout; os.unlink(f.name); res = []
    for b in t.split('CASE')[1:]:
        v = {m[1]: float(m[2]) * 1000 for m in re.finditer(r'^(v[^ =]+) = (\S+)', b, re.M)}; res.append(({n: v[f'vd{n}#branch'] for n in NUM}, {k: v[f'vm{k}#branch'] for k in Q}, -v['vcc#branch']))
    assert len(res) == len(cases), t[-800:]; return res
uA = lambda c: 'less than 0.001 uA' if c < 1e-6 else f'at most {c * 1e3:.3f} uA'
def judge(cases, res):                                                     # the dimmest lamp that should be lit, the brightest that should be dark (mA)
    lit, dark = [], [0.]
    for c, (I, _, _) in zip(cases, res):
        on = [q for q, v in zip(Q, c) if v]
        for n in NUM: (dark if any(n % q == 0 and n != q for q in on) else lit).append(I[n])
    return min(lit), max(lit), max(dark)
if __name__ == '__main__':
    out = []; say = lambda s: (print(s), out.append(s)); R = run(CASES); a, b, c = judge(CASES, R)
    say(f'all 64 ways to set the switches, {len(NUM)} lamps each: every lamp that should be lit carries {a:.2f} to {b:.2f} mA, every lamp that should be dark {uA(c)}'); say(f'lamps lit with all six on: {sum(i > .1 for i in R[63][0].values())}')
    say(f'current of the whole board: {R[0][2]:.0f} mA with all lamps lit, {R[63][2]:.0f} mA with all six switches on (the most of all 64: {max(r[2] for r in R):.0f} mA)'); w = {k: max(r[1][k] for r in R) for k in Q}; say('the most that each switch has to carry: ' + ', '.join(f'{k}: {v:.0f} mA' for k, v in w.items()) + ' (its contacts: 300 mA each, two side by side)')
    a, b, c = judge(CASES, run(CASES, seed=48)); say(f'lamps that differ by 50 mV (one sigma): lit {a:.2f} to {b:.2f} mA, dark {uA(c)}')
    a, b, c = judge(CASES, run(CASES, lamp=-.3, diode=.2, rsw=.3)); say(f'bad luck: lamps that need 0.3 V less, diodes that need 0.2 V more, switches with 0.3 ohm: lit {a:.2f} to {b:.2f} mA, dark {uA(c)}')
    a, b, c = judge(CASES, run(CASES, lamp=.5, vcc=4.6)); say(f'4.6 V, and lamps that need 0.5 V more: the lit lamps still carry {a:.2f} to {b:.2f} mA')
    open(HERE + '/spice.txt', 'w').write('\n'.join(out) + '\n')
