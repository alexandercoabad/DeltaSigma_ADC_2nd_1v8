"""Net and pin inventory of the 1.8 V second-order tile (2x2 analog tile), 30 Dec 2026.
Reads placement.csv, blocks/*.gds (pin labels), tile_template.lef.  Writes pins.csv, nets.csv, inventory.md.   python3 -I netlist_top.py
Netlist: sim/dsm2_fd.py (differential loop), Set Q capacitors.  One supply net (vdd = VDPWR, 1.8 V), no level shifters (the macro clock generator and the comparator are 1.8 V).
Comparator pins of the cell comp18: cin = inp (out2p), vcm = inn (out2n; the name is historic, it is the second input), pl = clock.
CMFB: each of the four halves = cmfb_inv (input g, output out) + res_sense_1M (a = output node, b = sense node cm_i); the vcm replica is one more cmfb_inv with g joined to out.
ASSUMPTION A: CMFB halves xcf1..4 = (integrator 1 p), (1 n), (2 p), (2 n) (the placement does not say).
Tie-offs: the 22 unused tile outputs uo_out[2..7], uio_out[0..7], uio_oe[0..7] are on the gnd net (analog spec)."""
import csv, re, os, collections
import klayout.db as db
D = os.path.dirname(os.path.abspath(__file__)); B = D + '/blocks/'
SRC = {'dec': 'tt_um_cic3_decimator', 'ota': 'ota_core', 'cmp': 'comp18', 'cmfb': 'cmfb_inv', 'res': 'res_sense_1M', 'tg': 'tg_x16', 'capside': 'cap_side', 'mc': 'moscap_10p'}
LAYER = {(67, 5): 'li1', (68, 5): 'met1', (69, 5): 'met2', (70, 5): 'met3', (71, 5): 'met4', (72, 5): 'met5'}
blk = {}
for b, f in SRC.items():
    l = db.Layout(); l.read(B + f + '.gds'); c = l.top_cell(); bb = c.bbox(); pins = collections.defaultdict(list)
    for li in l.layer_indexes():
        i = l.get_info(li)
        for s in c.shapes(li).each():
            if s.is_text() and (i.layer, i.datatype) in LAYER: pins[s.text.string].append((LAYER[(i.layer, i.datatype)], s.text.x / 1000, s.text.y / 1000))
    blk[b] = (bb.left / 1000, bb.bottom / 1000, pins)
place = {}
for r in csv.DictReader(open(D + '/placement.csv')): place[r['name']] = (r['block'], float(r['x']), float(r['y']), float(r['w']), float(r['h']))
def pinpos(inst, pin):
    b, x, y, w, h = place[inst]; l0, b0, pins = blk[b]
    if pin not in pins: raise KeyError(f'{inst} ({b}) has no pin {pin}: {sorted(pins)}')
    return [(ly, x + px - l0, y + py - b0) for ly, px, py in pins[pin]]
TOP = {}
t = open(D + '/tile_template.lef').read()
for m in re.finditer(r'PIN (\S+)(.*?)END \1', t, re.S):
    r = re.findall(r'RECT ([-\d. ]+);', m.group(2))[0].split(); x1, y1, x2, y2 = map(float, r); TOP[m.group(1)] = ('met4', (x1 + x2) / 2, (y1 + y2) / 2)
N = collections.OrderedDict()
def add(net, *pins): N.setdefault(net, []).extend(pins)
macro = {'p1a': 'uio_out[2]', 'p1ab': 'uio_out[3]', 'p1': 'uio_out[4]', 'p1b': 'uio_out[5]', 'p2': 'uio_out[6]', 'p2b': 'uio_out[7]', 'cc': 'uio_oe[7]'}
INT = {'xcf1': (1, 'p'), 'xcf2': (1, 'n'), 'xcf3': (2, 'p'), 'xcf4': (2, 'n')}   # A
for n, (b, *_r) in place.items():
    if b == 'ota' or b == 'cmfb': add('vdd', (n, 'vdda'), (n, 'en')); add('gnd', (n, 'gnd'), (n, 'enb'))
    if b == 'cmp': add('vdd', (n, 'vdda')); add('gnd', (n, 'gnd'))
    if b == 'tg': add('vdd', (n, 'vdd')); add('gnd', (n, 'vss'))
    if b == 'mc': add('gnd', (n, 'gnd'))
add('vdd', ('xdec', 'VPWR'), ('TOP', 'VDPWR')); add('gnd', ('xdec', 'VGND'), ('TOP', 'VGND'))
# vcm: replica output (its input joined to its output), the vcm capacitor, the st1 switches
add('vcm', ('xvrep', 'g'), ('xvrep', 'out'), ('xcapv', 'vcm'))
for s in 'pn':
    cap = 'xcap' + s
    for i in (1, 2):
        g, o, tt, bb_ = f'g{i}{s}', f'out{i}{s}', f't{i}{s}', f'b{i}{s}'
        add(g, (f'xo{i}{s}', 'g'), (f'xst2{i}{s}', 'b'), (cap, f'ci{i}_g'))
        add(o, (f'xo{i}{s}', 'out'), (cap, f'ci{i}_o'))
        add(tt, (f'xst1{i}{s}', 'b'), (f'xst2{i}{s}', 'a'), (cap, f'cs{i}_t'))
        add(bb_, (f'xsin{i}{s}', 'b'), (f'xsb2{i}{s}', 'b'), (cap, f'cs{i}_b'))
        add('vcm', (f'xst1{i}{s}', 'a'))
        add('dac' + s, (f'xsb2{i}{s}', 'a'))
        add('p1', (f'xsin{i}{s}', 'en')); add('p1b', (f'xsin{i}{s}', 'enb'))
        add('p1a', (f'xst1{i}{s}', 'en')); add('p1ab', (f'xst1{i}{s}', 'enb'))
        add('p2', (f'xsb2{i}{s}', 'en'), (f'xst2{i}{s}', 'en')); add('p2b', (f'xsb2{i}{s}', 'enb'), (f'xst2{i}{s}', 'enb'))
    add('vin' + s, (f'xsin1{s}', 'a')); add(f'out1{s}', (f'xsin2{s}', 'a'))
    add('dac' + s, (f'xdp{s}', 'b'), (f'xdn{s}', 'b'))
    qa, qb = ('q', 'qb') if s == 'p' else ('qb', 'q')
    add(qa, (f'xdp{s}', 'en'), (f'xdn{s}', 'enb')); add(qb, (f'xdp{s}', 'enb'), (f'xdn{s}', 'en'))
    add('vrp', (f'xdp{s}', 'a')); add('vrn', (f'xdn{s}', 'a'))
for k, (x, (i, s)) in enumerate(INT.items(), 1):
    add(f'out{i}{s}', (x, 'out'), (f'xrs{k}', 'a')); add(f'cm{i}', (x, 'g'), (f'xrs{k}', 'b'))
add('out2p', ('xcmp', 'cin')); add('out2n', ('xcmp', 'vcm'))
add('q', ('xcmp', 'q'), ('xdec', 'ui_in[0]')); add('qb', ('xcmp', 'qb'))
for ph, mp in macro.items(): add(ph, ('xdec', mp))
add('cc', ('xcmp', 'pl'))
add('vinp', ('TOP', 'ua[0]')); add('vinn', ('TOP', 'ua[1]')); add('vrp', ('TOP', 'ua[2]')); add('vrn', ('TOP', 'ua[3]'))
add('clk', ('xdec', 'clk'), ('TOP', 'clk')); add('clkg', ('xdec', 'ui_in[1]'), ('TOP', 'ui_in[1]')); add('ena', ('xdec', 'ena'), ('TOP', 'ena')); add('rst_n', ('xdec', 'rst_n'), ('TOP', 'rst_n'))
add('sdo', ('xdec', 'uo_out[0]'), ('TOP', 'uo_out[0]')); add('fs', ('xdec', 'uo_out[1]'), ('TOP', 'uo_out[1]'))
for pin in [f'uo_out[{k}]' for k in range(2, 8)] + [f'uio_out[{k}]' for k in range(8)] + [f'uio_oe[{k}]' for k in range(8)]: add('gnd', ('TOP', pin))
rows = []; errs = []
for net, pins in N.items():
    for inst, pin in pins:
        try:
            pp = [TOP[pin]] if inst == 'TOP' else pinpos(inst, pin)
        except KeyError as e:
            errs.append(str(e)); continue
        for ly, x, y in pp: rows.append((net, inst, place[inst][0] if inst != 'TOP' else 'tile', pin, ly, round(x, 2), round(y, 2)))
csv.writer(open(D + '/pins.csv', 'w')).writerows([('net', 'inst', 'block', 'pin', 'layer', 'x_um', 'y_um')] + rows)
agg = collections.OrderedDict()
for net, inst, b, pin, ly, x, y in rows: agg.setdefault(net, []).append((inst, pin, ly, x, y))
nrows = []
for net, L in agg.items():
    xs = [p[3] for p in L]; ys = [p[4] for p in L]; use = sorted({p[2] for p in L})
    nrows.append((net, len({(p[0], p[1]) for p in L}), round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1), round(max(xs) - min(xs) + max(ys) - min(ys), 1), '/'.join(use)))
csv.writer(open(D + '/nets.csv', 'w')).writerows([('net', 'pins', 'span_x_um', 'span_y_um', 'hpwl_um', 'pin_layers')] + nrows)
used = {(i, p) for pins in N.values() for i, p in pins}; unused = []
for n, (b, *_r) in place.items():
    if b == 'dec': continue
    for p in blk[b][2]:
        if (n, p) not in used: unused.append(f'{b}.{p}')
md = ['# Net and pin inventory, 1.8 V top (generated by netlist_top.py)', '', f'{len(N)} nets, {len(rows)} pin shapes, {len(errs)} missing-pin errors.', '']
if errs: md += ['## Missing pins'] + ['- ' + e for e in errs] + ['']
md += ['## Block pin labels not on any net (device-terminal labels are expected): ' + ', '.join(sorted(set(unused))), '']
md += ['## Nets by half-perimeter length (um), longest first', '', '| net | pins | span x | span y | HPWL | pin layers |', '|---|---|---|---|---|---|']
for r in sorted(nrows, key=lambda r: -r[4])[:45]: md.append('| ' + ' | '.join(map(str, r)) + ' |')
open(D + '/inventory.md', 'w').write('\n'.join(md) + '\n')
print('\n'.join(md[:6])); print('errors:', errs); print(len(N), 'nets')
