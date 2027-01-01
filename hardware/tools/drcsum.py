# A short list of the messages of KiCad's check
import re, sys
s = open('/tmp/sieve/drc.txt').read(); n = int(sys.argv[2]) if len(sys.argv) > 2 else 30
for k in sys.argv[1].split(','):
    it = re.findall(r'\[' + k + r'\]:.*?\n(?:    .*\n)+', s); print('==', k, len(it))
    for i in it[:n]:
        l = [re.sub(r'^\s+', '', x) for x in i.split('\n')[2:] if x.strip()]; h = i.split('\n')[0]; print('  ', h[len(k) + 3:][:70], '|', ' | '.join(re.sub(r'@\(([\d.]+) mm, ([\d.]+) mm\)', lambda m: '(%.2f,%.2f)' % (float(m[1]) - 50, float(m[2]) - 40), x)[:90] for x in l))
