"""MOS capacitor (nfet_01v8, gate = vcm, source = drain = bulk = gnd) from a Magic pcell + scripted wiring. Units: 1 = 5 nm.
Adapted from gen_ota.py (same helpers): all S and D strips to metal2 bars joined by straps, guard ring tied to gnd, gate pad on metal1 labelled vcm."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import magparse as mp
B = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'build')
DEV = {l.split()[1]: l.split()[2] for l in open(os.path.join(B, 'gen.log')) if l.startswith('PCELL') and len(l.split()) == 3 and l.split()[1] != 'warm'}
f = DEV['mn']; d = mp.parse(f'{B}/{f}.mag'); L = d['layers']; bb = mp.bbox(L)
R = []; LAB = []
def rect(layer, x1, y1, x2, y2): R.append((layer, int(x1), int(y1), int(x2), int(y2)))
def stack_m1_m2(cx, cy):
    rect('locali', cx-70, cy-70, cx+70, cy+70); rect('viali', cx-29, cy-29, cx+29, cy+29)
    rect('metal1', cx-60, cy-60, cx+60, cy+60); rect('via1', cx-26, cy-26, cx+26, cy+26); rect('metal2', cx-60, cy-60, cx+60, cy+60)
def via_on_strip(cx, cy):
    rect('metal1', cx-40, cy-40, cx+40, cy+40); rect('via1', cx-26, cy-26, cx+26, cy+26)
BARH = 200
dc = [k for k in L if k.endswith('diffc') and 'subdiff' not in k][0]
xs = sorted((r[0] + r[2]) // 2 for r in L[dc]); ys = (min(r[1] for r in L[dc]), max(r[3] for r in L[dc]))
ring = [k for k in L if 'subdiffcont' in k][0]; rr = mp.bbox({ring: L[ring]})
S = [x for i, x in enumerate(xs) if i % 2 == 1]; D = [x for i, x in enumerate(xs) if i % 2 == 0]
yt = ys[1] - 110; yb = ys[0] + 110
for x in S: via_on_strip(x, yt)
for x in D: via_on_strip(x, yb)
rect('metal2', min(S)-60, yt-BARH//2, max(S)+60, yt+BARH//2)     # S bar (top)
rect('metal2', min(D)-60, yb-BARH//2, max(D)+60, yb+BARH//2)     # D bar (bottom)
x1 = max(min(S), min(D)) + 150; x2 = min(max(S), max(D)) - 150; n = 5
for i in range(n):
    x = x1 + (x2 - x1) * i // (n - 1); rect('metal2', x-BARH//2, yb, x+BARH//2, yt)
# guard ring tie, top left, wired to the top bar
cx = rr[0] + 26; yc = rr[3] - 20
stack_m1_m2(cx, yc)
rect('metal2', cx-60, yt-BARH//2, min(S), yt+BARH//2); rect('metal2', cx-60, yt-BARH//2, cx+60, yc+60)
LAB.append(('metal2', (min(S)+max(S))//2, yt, 'gnd'))
# gate pin: pcell's own gate pad (metal1) closest to the centre on the top row
pcs = [((r[0]+r[2])//2, (r[1]+r[3])//2) for r in L['polycont']]
top = max(y for x, y in pcs); px = min([x for x, y in pcs if y == top], key=abs)
cand = [r for r in L['viali'] if r[0] <= px <= r[2] and r[1] <= top <= r[3]]
r = min(cand, key=lambda r: (r[2]-r[0])*(r[3]-r[1]))
rect('metal1', r[0], r[1], r[2], r[3]); LAB.append(('metal1', px, top, 'vcm'))
out = ['magic', 'tech sky130A', 'magscale 1 2', 'timestamp 0', '<< checkpaint >>', 'rect -2000 -2000 2000 2000']
bylayer = {}
for l, a, b, c, e in R: bylayer.setdefault(l, []).append((a, b, c, e))
for l, rs in bylayer.items():
    out.append(f'<< {l} >>'); out += [f'rect {a} {b} {c} {e}' for a, b, c, e in rs]
out.append('<< labels >>')
for i, (l, x, y, t) in enumerate(LAB):
    out.append(f'flabel {l} {x} {y} {x} {y} 0 FreeSans 120 0 0 0 {t}'); out.append(f'port {i+1} nsew')
out.append('<< end >>')
txt = '\n'.join(out) + '\n'
head, rest = txt.split('<< checkpaint >>', 1)
uses = f"use {f}  mn\ntimestamp 0\ntransform 1 0 0 0 1 0\nbox {bb[0]} {bb[1]} {bb[2]} {bb[3]}\n"
open(f'{B}/moscap_10p.mag', 'w').write(head + uses + '<< checkpaint >>' + rest)
print('bbox', bb, 'strips', len(xs), 'W', os.environ.get('CW'), 'NF', os.environ.get('CNF'))
