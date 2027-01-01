# A flat picture of each side from the finished board file (front.png, back.png), for the page and for looking at it
import subprocess, sys, numpy as np, cv2, tempfile, pcbnew, design as d
P = '../' + d.NAME + '.kicad_pcb'; PX = int(sys.argv[1]) if len(sys.argv) > 1 else 10; OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/sieve'; T = tempfile.mkdtemp()
b = pcbnew.LoadBoard(P); mm = pcbnew.ToMM; W0, H0 = d.BW + .1, d.BH + .1; W, H = int(round(W0 * PX)), int(round(H0 * PX)); c0 = (50 - .05, 40 - .05)
def layer(name):
    f = f'{T}/{name}'; subprocess.run(['kicad-cli', 'pcb', 'export', 'svg', P, '-o', f + '.svg', '-l', name + ',Edge.Cuts', '--black-and-white', '--page-size-mode', '2', '--exclude-drawing-sheet', '--drill-shape-opt', '0'], capture_output=True)
    subprocess.run(['rsvg-convert', '-w', str(2 * W), '-h', str(2 * H), '-b', 'white', '--unlimited', f + '.svg', '-o', f + '.png']); return 1 - cv2.resize(cv2.imread(f + '.png', 0), (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255
holes = np.zeros((2 * H, 2 * W), np.uint8); k2 = 2 * PX; Q = lambda x, y: (int(round((x - c0[0]) * k2 * 32)), int(round((y - c0[1]) * k2 * 32)))
for f in b.GetFootprints():
    for a in f.Pads():
        s = a.GetDrillSize()
        if not s.x: continue
        p = a.GetPosition(); x, y, dx, dy = mm(p.x), mm(p.y), mm(s.x), mm(s.y); t = np.radians(a.GetOrientationDegrees())
        if dx < dy: dx, dy, t = dy, dx, t + np.pi / 2
        e = (dx - dy) / 2; cv2.line(holes, tuple(v // 32 for v in Q(x - e * np.cos(t), y + e * np.sin(t))), tuple(v // 32 for v in Q(x + e * np.cos(t), y - e * np.sin(t))), 255, max(1, int(round(dy * k2))), cv2.LINE_AA) if e > .01 else cv2.circle(holes, Q(x, y), int(dy / 2 * k2 * 32), 255, -1, cv2.LINE_AA, 5)
holes = cv2.resize(holes, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None] / 255; mix = lambda a, c, m: a * (1 - m) + np.array(c[::-1], np.float32) * m
yy, xx = np.mgrid[0:H, 0:W]; r = d.RAD * PX; ex = np.maximum(np.abs(xx - W / 2 + .5) - (d.BW * PX / 2 - r), 0); ey = np.maximum(np.abs(yy - H / 2 + .5) - (d.BH * PX / 2 - r), 0); body = np.clip(r - np.hypot(ex, ey) + .5, 0, 1)[..., None]
def side(s, mirror):
    c, m, k = layer(s + '.Cu'), layer(s + '.Mask'), layer(s + '.Silkscreen'); im = np.zeros((H, W, 3), np.float32) + np.array((226, 196, 70)[::-1], np.float32)
    im = mix(im, (247, 219, 84), c); im = mix(im, (206, 190, 140), m * (1 - c)); im = mix(im, (232, 190, 104), m * c); im = mix(im, (26, 25, 26), k * (1 - m)); im = mix(im, (60, 54, 40), holes); return np.dstack([im, body * 255])
for s, n in (('F', 'front'), ('B', 'back')): a = side(s, 0); cv2.imwrite(f'{OUT}/{n}.png', cv2.flip(a, 1) if s == 'B' else a)
print('pictures', W, H)
