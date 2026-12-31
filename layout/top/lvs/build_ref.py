import sys,re,os,collections
sys.path.insert(0,'/home/claude/t18/top'); os.chdir('/home/claude/t18/top')
import netlist_top as T
os.chdir('/home/claude/t18/tlvs')
SCH={'ota':'/home/claude/t18/ota10/ota_core_sch.spice','cmfb':'/home/claude/t18/cminv/cmfb_inv_sch.spice','tg':'/home/claude/new18/repo/layout/tg16/tg_x16_sch.spice','cmp':'/home/claude/new18/repo/layout/latch/comp_sch.spice','mc':'/home/claude/t18/moscap/moscap_10p_sch.spice','capside':'/home/claude/drop/layout/cap_side/lvs_met4/cap_side_sch.spice'}
def parse(p):
    L=[x.strip() for x in open(p) if x.strip() and not x.startswith('*')]
    ports=L[0].split()[2:]; body=[x for x in L[1:] if not x.startswith('.ends')]; return ports,body
sch={k:parse(v) for k,v in SCH.items()}
sch['res']=(['a','b'],[f'XR{i} '+(['a']+[f'n{j}' for j in range(1,10)]+['b'])[i]+' '+(['a']+[f'n{j}' for j in range(1,10)]+['b'])[i+1]+' gnd sky130_fd_pr__res_xhigh_po_0p35 l=17.43' for i in range(10)])
RENAME={'vdd':'VDPWR','gnd':'VGND','vinp':'ua[0]','vinn':'ua[1]','vrp':'ua[2]','vrn':'ua[3]','clk':'clk','clkg':'ui_in[1]','ena':'ena','rst_n':'rst_n','sdo':'uo_out[0]','fs':'uo_out[1]','q':'ui_in[0]','p1a':'uio_out[2]','p1ab':'uio_out[3]','p1':'uio_out[4]','p1b':'uio_out[5]','p2':'uio_out[6]','p2b':'uio_out[7]','cc':'uio_oe[7]'}
def netname(n): return RENAME.get(n,n)
pin2net={}
for net,pins in T.N.items():
    for inst,pin in pins:
        if inst!='TOP': pin2net[(inst,pin)]=netname(net)
def build(swap=None):
    out=['.subckt tile VGND VDPWR clk ena rst_n ua[0] ua[1] ua[2] ua[3] ui_in[0] ui_in[1] uo_out[0] uo_out[1] uio_out[2] uio_out[3] uio_out[4] uio_out[5] uio_out[6] uio_out[7] uio_oe[7]']
    for inst,(blk,*_r) in T.place.items():
        if blk=='dec': continue
        ports,body=sch[blk]; m={}
        for p in ports:
            q=pin2net.get((inst,p))
            if swap and (inst,p) in swap: q=swap[(inst,p)]
            m[p]=q or f'{inst}_{p}_nc'
        m['gnd']=m.get('gnd','VGND') if blk in('res','mc') else m.get('gnd')
        if blk=='res': m['gnd']='VGND'
        for line in body:
            t=line.split(); name=t[0]+'_'+inst; nodes=[]
            # devices: Xname n1..nk model ... ; caps: n1 n2 model
            k=3 if t[2].startswith('sky130') or False else None
            # find model token index
            mi=next(i for i,x in enumerate(t) if x.startswith('sky130_fd_pr__'))
            nodes=[m.get(x,f'{inst}_{x}') for x in t[1:mi]]
            out.append(' '.join([name]+nodes+t[mi:]))
    out.append('.ends'); return '\n'.join(out)+'\n'
open('tile_sch.spice','w').write(build())
# negative: swap the enable of one DAC switch to the wrong phase net
open('tile_neg1.spice','w').write(build({('xdpp','en'):'qb'}))
# negative 2: swap OTA output of o1p to out1n
open('tile_neg2.spice','w').write(build({('xo1p','out'):'out1n'}))
open('tile_neg3.spice','w').write(build({('xsin1p','en'):'uio_out[5]',('xsin1p','enb'):'uio_out[4]'}))
print(len(open('tile_sch.spice').read().splitlines()),'lines')
