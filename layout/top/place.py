"""Top placement of the 2nd-order 1.8 V loop in the 2x2 analog tile (319.24 x 225.76 um): real block GDS, placed by the lower-left corner of the bounding box. NO routing here.
run: python3 -I place.py  -> top_placed.gds, placement.csv, placement.png, check_output.txt"""
import klayout.db as pya, csv, os, json
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'blocks') + '/'
SRC = {'dec': 'tt_um_cic3_decimator', 'ota': 'ota_core', 'cmp': 'comp18', 'cmfb': 'cmfb_inv', 'res': 'res_sense_1M', 'tg': 'tg_x16', 'capside': 'cap_side', 'mc': 'moscap_10p'}
SRC = {k: H + v + '.gds' for k, v in SRC.items()}
DIE = (319.24, 225.76); KEEP_X = 294.0; MINGAP = 2.0
HELP = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'helpers.json')))   # met1 pin helpers (pads next to pins that a via cannot reach), relative to the block bbox lower-left
HKEY = {'cmfb': ('en', 'g'), 'ota': ('en',)}
P = [('xdec', 'dec', 2.0, 105.0)]
TGN = ['sin1', 'dp', 'dn', 'sb21', 'st11', 'st21', 'sin2', 'sb22', 'st12', 'st22']
for s, x0 in (('p', 2.0), ('n', 149.0)):
    P += [(f'xo1{s}', 'ota', x0, 12.0), (f'xo2{s}', 'ota', x0 + 80.0, 12.0), (f'xcap{s}', 'capside', x0, 58.0)]
    for k, n in enumerate(TGN):
        P.append((f'x{n}{s}', 'tg', x0 + 38.0 + (k % 4) * 9.9, 12.0 + (k // 4) * 10.5))
for k in range(5): P.append((f'xcf{k+1}' if k < 4 else 'xvrep', 'cmfb', 168.0 + k * 22.0, 108.0))
for k in range(4): P.append((f'xrs{k+1}', 'res', 168.0 + k * 22.0 + 5.0, 149.0))
P += [('xcmp', 'cmp', 168.0, 174.0), ('xcapv', 'mc', 168.0, 200.0)]
if __name__ == '__main__':
    lay = pya.Layout(); lay.dbu = 0.001; top = lay.create_cell('tt_um_alexandercoabad_dsm_adc'); cells = {}; bb = {}
    for b, p in SRC.items():
        s = pya.Layout(); s.read(p); t = s.top_cell(); c = lay.create_cell(b); c.copy_tree(t); cells[b] = c; bb[b] = t.bbox()
    boxes = {}
    for n, b, x, y in P:
        r = bb[b]; dx = int(round(x * 1000)) - r.left; dy = int(round(y * 1000)) - r.bottom
        top.insert(pya.CellInstArray(cells[b].cell_index(), pya.Trans(dx, dy)))
        for pk in HKEY.get(b, ()):
            for (a, c, e, f) in HELP[b][pk]:
                if e > a and f > c: top.shapes(lay.layer(68, 20)).insert(pya.Box(int(round(x * 1000)) + a, int(round(y * 1000)) + c, int(round(x * 1000)) + e, int(round(y * 1000)) + f))
        boxes[n] = (x, y, x + r.width() / 1e3, y + r.height() / 1e3, b)
    out = []; names = list(boxes); mn = 1e9
    for i, a in enumerate(names):
        A = boxes[a]
        if A[0] < 0 or A[1] < 0 or A[2] > KEEP_X or A[3] > DIE[1] - 1.0: out.append(f'OUT {a} {A[:4]}')
        for c in names[i + 1:]:
            B = boxes[c]; gx = max(B[0] - A[2], A[0] - B[2]); gy = max(B[1] - A[3], A[1] - B[3]); g = max(gx, gy)
            if g < 0: out.append(f'OVERLAP {a} {c}')
            elif g < MINGAP: out.append(f'GAP<{MINGAP} {a} {c} {g:.2f}')
            mn = min(mn, g)
    area = sum((v[2] - v[0]) * (v[3] - v[1]) for v in boxes.values())
    out.append(f'blocks {len(boxes)}, sum {area:.0f} um2 = {100*area/(DIE[0]*DIE[1]):.1f} % of die, min gap {mn:.2f} um')
    m4 = lay.layer(71, 20); fr = lay.layer(235, 4)
    top.shapes(fr).insert(pya.Box(0, 0, int(DIE[0] * 1000), int(DIE[1] * 1000)))
    for x1, x2 in ((296, 298), (302, 304), (308, 310)): top.shapes(m4).insert(pya.Box(x1 * 1000, 5000, x2 * 1000, 220760))
    top.write('top_placed.gds'); open('check_output.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
    csv.writer(open('placement.csv', 'w')).writerows([('name', 'block', 'x', 'y', 'w', 'h')] + [(n, v[4], v[0], v[1], round(v[2] - v[0], 2), round(v[3] - v[1], 2)) for n, v in boxes.items()])
    col = {'dec': '#9ecae1', 'ota': '#a1d99b', 'cmp': '#fdd0a2', 'tg': '#d9d9d9', 'capside': '#fcbba1', 'cmfb': '#c7e9c0', 'mc': '#ffeda0', 'res': '#bcbddc'}
    fig, ax = plt.subplots(figsize=(13, 9.2)); ax.add_patch(plt.Rectangle((0, 0), *DIE, fill=False, lw=2))
    ax.add_patch(plt.Rectangle((KEEP_X, 0), DIE[0] - KEEP_X, DIE[1], color='#eeeeee', hatch='//'))
    for n, (x0, y0, x1, y1, b) in boxes.items():
        ax.add_patch(plt.Rectangle((x0, y0), x1 - x0, y1 - y0, fc=col[b], ec='k', lw=.7))
        if b != 'tg': ax.text((x0 + x1) / 2, (y0 + y1) / 2, n, ha='center', va='center', fontsize=6)
    ax.set_xlim(-3, DIE[0] + 3); ax.set_ylim(-9, DIE[1] + 3); ax.set_aspect('equal'); ax.set_title('1.8 V placement (real block boxes, no routing)')
    plt.savefig('placement.png', dpi=110, bbox_inches='tight')
