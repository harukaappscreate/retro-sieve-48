# What the page needs to know: places of the parts (../../page/data.json) and the two flat pictures of the board
import json, subprocess, cv2, numpy as np, design as d
O = '../../page/'; K = {'R_0603': 'r', 'C_0805': 'c8', 'D_SMF': 'df', 'Fuse_1812': 'f', 'USB_C': 'usb'}; f = lambda p: p['fp'].split(':')[1]
back = [[next(v for k, v in K.items() if f(p).startswith(k)), round(p['pos'][0], 2), round(p['pos'][1], 2), round(p['rot'], 1)] for p in d.PARTS if p['side'] == 'B' and any(f(p).startswith(k) for k in K)]
json.dump({'w': d.BW, 'h': d.BH, 'rad': d.RAD, 's': d.S, 'x0': d.MX, 'y0': d.MY, 'n': d.N, 'holes': d.HOLES, 'primes': d.PRIMES, 'lamp': d.LAMP_Y, 'sw': d.SW_Y, 'res': [d.R_X, -d.S / 2], 'note': [round((d.K0[0] + d.A0[0]) / 2, 3), -.35], 'line': [round(d.LY(q), 2) for q in d.PRIMES], 'gold': [[*d.CELL(1), .9]], 'back': back}, open(O + 'data.json', 'w'), separators=(',', ':'))
subprocess.run(['python3', 'picture.py', '11', '/tmp/sieve'], check=True, capture_output=True)
for n in ('front', 'back'):
    a = cv2.imread(f'/tmp/sieve/{n}.png', -1); im = a[..., :3].copy(); im[a[..., 3] < 250] = (84, 219, 247); cv2.imwrite(O + n + '.webp', im, [cv2.IMWRITE_WEBP_QUALITY, 86]); print(n, im.shape)
