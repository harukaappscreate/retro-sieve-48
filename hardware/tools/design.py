# Every part of RETRO SIEVE 48, what it is wired to, and where it is. Everything else is made from this file.
# Millimetres seen from the front, 0,0 at the upper left. Parts on the back are written with their place seen from the front too.
import math
NAME = 'retro-sieve-48'; TITLE = 'RETRO SIEVE 48'; DATE = '2027-01-01'; REV = '0.1'; L = 'SieveParts'; N = 15
BW, BH = 200.0, 238.0; RAD = 4.0; S = 12.0; MX, MY = 13.4, 24.0       # 15 x 15 squares of 12 mm
PRIMES = (2, 3, 5, 7, 11, 13); LINE = lambda q: f'L{q}'; NODE = lambda n: f'N{n}'; TOP = N * N
def spiral():                                                         # Ulam's way: 1 in the middle, 2 to its right, then up and round against the clock. (column, row), row 0 at the top
    c = N // 2; x = y = c; o = {1: (x, y)}; n = 1; leg = 1; dx, dy = 1, 0
    while n < TOP:
        for _ in range(2):
            for _ in range(leg):
                if n < TOP: n += 1; x += dx; y += dy; o[n] = (x, y)
            dx, dy = dy, -dx
        leg += 1
    return o
WHERE = spiral(); CELL = lambda n: (MX + S * (WHERE[n][0] + .5), MY + S * (WHERE[n][1] + .5))
FACTORS = lambda n: [q for q in PRIMES if n % q == 0 and n != q]      # which lines can put this lamp out
ISPRIME = lambda n: n > 1 and all(n % q for q in range(2, int(n ** .5) + 1))
# ---- inside one square (from its middle, y down). Behind: six lines, one for each prime. A diode sits on its line like a note
LY = lambda q: 4.25 - 1.7 * PRIMES.index(q); BUS = lambda q: 3.6 + 1.0 * PRIMES.index(q)
LAMP_Y = -2.2; NX = 3.2; VY = -5.3; K0 = (1.2, 0.0); A0 = (K0[0] + 1.4 * math.cos(math.radians(30)), -.7); SW_Y = 3.3; R_X = -1.5; V5 = -2.9
V5BUS = 197.9; TRUNK = 18.2
HOLES = ((6.0, 6.0), (BW - 6.0, 6.0), (6.0, BH - 6.0), (BW - 6.0, BH - 6.0)); FID = ((17.0, 21.0, 'F'), (BW - 17.0, 21.0, 'F'), (6.2, 210.0, 'F'), (17.0, 20.0, 'B'), (BW - 5.4, 13.6, 'B'), (6.2, 210.0, 'B'))
PARTS = []; _g = ['']
def G(t): _g[0] = t
def add(ref, lib, sym, val, fp, pins, block, pos, rot=0, side='B', kind='', mpn='', nobom=False): PARTS.append(dict(ref=ref, lib=lib, sym=sym, value=val, fp=fp, pins={str(k): v for k, v in pins.items()}, block=block, pos=(round(pos[0], 3), round(pos[1], 3)), rot=round(rot % 360, 3), side=side, kind=kind or ref.rstrip('0123456789'), mpn=mpn, nobom=nobom, grp=_g[0]))
# ==== the 224 lamps. 1 is not a prime and has no lamp ====
SHOW = '2.2k'; VCC = '5V0'
for row in range(N):                                                  # one page of the schematic for each row of squares
    for n in sorted((n for n in WHERE if WHERE[n][1] == row and n > 1), key=lambda n: WHERE[n][0]):
        x, y = CELL(n); f = FACTORS(n); B = f'ROW{row + 1}'
        q = []; m = n
        for p_ in PRIMES:
            while m % p_ == 0: q.append(p_); m //= p_
        if m > 1: q.append(m)
        G(f'{n}: prime' if len(q) == 1 else f'{n} = ' + ' x '.join(map(str, q)))
        add(f'R{n}', 'Device', 'R', SHOW, 'Resistor_SMD:R_0402_1005Metric', {1: VCC, 2: NODE(n)}, B, (x + R_X, y - S / 2), 180, mpn='RC0402FR-072K2L')
        add(f'D{n}', 'Device', 'LED', 'blue', 'LED_SMD:LED_0805_2012Metric', {2: NODE(n), 1: 'GND'}, B, (x, y + LAMP_Y), 0, 'F', 'LAMP', 'LTST-C171TBKT')
        for q in f: add(f'D{1000 * (PRIMES.index(q) + 1) + n}', 'Device', 'D', '1N4148WT', 'Diode_SMD:D_SOD-523', {2: NODE(n), 1: LINE(q)}, B, (x + (K0[0] + A0[0]) / 2, y + LY(q) - .35), 150, kind='NOTE', mpn='1N4148WT')
        if n in PRIMES: add(f'SW{n}', 'Switch', 'SW_Slide_DPDT', f'sieve {n}', 'Button_Switch_SMD:SW_DPDT_CK_JS202011JCQN', {1: None, 2: LINE(n), 3: 'GND', 4: None, 5: LINE(n), 6: 'GND'}, B, (x, y + SW_Y), 0, 'F', 'SW', 'JS202011JCQN')
# ==== power ====
K = 'PWR'; UX = 100.0
G('USB-C input, 5 V only: PTC and surge protection. No data lines are used')
add('J1', 'Connector', 'USB_C_Receptacle_USB2.0_16P', 'USB-C', 'Connector_USB:USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal', {**{a: 'GND' for a in ('A1', 'A12', 'B1', 'B12', 'S1')}, **{a: 'VBUS' for a in ('A4', 'A9', 'B4', 'B9')}, 'A5': 'CC1', 'B5': 'CC2', 'A6': None, 'B6': None, 'A7': None, 'B7': None, 'A8': None, 'B8': None}, K, (UX, 3.9), 180, kind='USB', mpn='USB4105-GF-A')
for n, c, s in ((1001, 'CC1', -1), (1002, 'CC2', 1)): add(f'R{n}', 'Device', 'R', '5.1k', 'Resistor_SMD:R_0603_1608Metric', {1: c, 2: 'GND'}, K, (UX + 7.6 * s, 9.6), 90, mpn='RC0603FR-075K1L')
add('F1', 'Device', 'Polyfuse', 'PTC 1.1A 16V', 'Fuse:Fuse_1812_4532Metric', {1: 'VBUS', 2: VCC}, K, (UX, 15.2), 180, mpn='MF-MSMF110/16X-2'); add('D1', 'Diode', 'SMF5V0A', 'SMF5.0A', 'Diode_SMD:D_SMF', {1: VCC, 2: 'GND'}, K, (UX + 9.5, 15.2), 180, kind='DP', mpn='SMF5.0A')
for i in (1, 2): add(f'C{i}', 'Device', 'C', '10u 10V', 'Capacitor_SMD:C_0805_2012Metric', {1: VCC, 2: 'GND'}, K, (UX + 11.5 + 4 * i, 16.4), 90, mpn='CC0805KRX5R6BB106')
G('Test points')
for i, (n, x, y) in enumerate(((VCC, UX + 25, TRUNK), ('GND', UX + 25, 12.6))): add(f'TP{i + 1}', 'Connector', 'TestPoint', n, 'TestPoint:TestPoint_Pad_D1.5mm', {1: n}, K, (x, y), kind='TP', nobom=True)
for i, h in enumerate(HOLES): add(f'H{i + 1}', 'Mechanical', 'MountingHole', 'M3', 'MountingHole:MountingHole_3.2mm_M3', {}, K, h, 0, 'F', 'HOLE', nobom=True)
PWR_FLAGS = ('GND', 'VBUS', VCC)
SRC_SYM = sorted({(p['lib'], p['sym']) for p in PARTS}); SRC_FP = sorted({p['fp'] for p in PARTS} | {'Fiducial:Fiducial_1mm_Mask2mm'})
for p in PARTS: p['lib'] = L; p['fp'] = L + ':' + p['fp'].split(':')[-1]
if __name__ == '__main__':
    from collections import Counter
    print(len(PARTS), 'parts', Counter(p['mpn'] for p in PARTS)); pr = [n for n in WHERE if ISPRIME(n)]; co = [n for n in WHERE if n > 1 and not ISPRIME(n)]
    print(len(pr), 'primes up to', max(pr), '|', len(co), 'others, all with a diode:', all(FACTORS(n) for n in co), '| no diode at a prime:', not any(FACTORS(n) for n in pr), '|', {q: sum(q in FACTORS(n) for n in WHERE) for q in PRIMES})
