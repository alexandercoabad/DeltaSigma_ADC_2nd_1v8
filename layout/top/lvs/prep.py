import klayout.db as db, csv
SRC='/home/claude/t18/tile18/gds/tt_um_alexandercoabad_dsm2_1v8_adc.gds'
MAC={'ui_in[0]','ui_in[1]','clk','ena','rst_n','uo_out[0]','uo_out[1]','uio_out[2]','uio_out[3]','uio_out[4]','uio_out[5]','uio_out[6]','uio_out[7]','uio_oe[7]'}
KEEP_PINS={'VGND','VDPWR','ua[0]','ua[1]','ua[2]','ua[3]','ui_in[1]','clk','ena','rst_n','uo_out[0]','uo_out[1]'}
l=db.Layout(); l.read(SRC); top=l.top_cell()
for c in l.each_cell():
    for li in l.layer_indexes():
        s=c.shapes(li)
        for sh in list(s.each()):
            if sh.is_text():
                if c==top and sh.text.string in KEEP_PINS and l.get_info(li).layer==71 and l.get_info(li).datatype==5: continue
                if c.name in ('dec','tt_um_cic3_decimator') and sh.text.string in MAC and l.get_info(li).layer in (68,69,70,71) and l.get_info(li).datatype==5: continue
                s.erase(sh)
METAL={(68,20),(68,44),(69,20),(69,44),(70,20),(70,44),(71,20),(68,5),(69,5),(70,5),(71,5)}
d=l.cell('dec'); n=0
for li in l.layer_indexes():
    i=l.get_info(li)
    if (i.layer,i.datatype) not in METAL:
        n+=d.shapes(li).size(); d.shapes(li).clear()
print('hollowed dec: removed',n,'shapes; cells',l.cells())
# dec may contain subcells (std cells): hollow them too
for c in l.each_cell():
    if c.name.startswith('sky130_fd_sc_hd') or c.name.startswith('tt_um_cic3') :
        for li in l.layer_indexes():
            i=l.get_info(li)
            if (i.layer,i.datatype) not in METAL: c.shapes(li).clear()
NETLAB={'met1':(68,5),'met2':(69,5),'met3':(70,5),'met4':(71,5),'li1':(67,5)}
seen={}
for r in csv.DictReader(open('/home/claude/t18/top/pins.csv')):
    n=r['net']
    if r['inst'] in ('TOP','xdec') or n in ('vdd','gnd') or r['layer'] not in NETLAB: continue
    if n in seen: continue
    seen[n]=(r['layer'],float(r['x_um']),float(r['y_um']))
for n,(ly,x,y) in seen.items():
    top.shapes(l.layer(*NETLAB[ly])).insert(db.Text('N_'+n,db.Trans(int(round(x*1000)),int(round(y*1000)))))
print('net labels',len(seen))
l.write('tile_hollow.gds')
