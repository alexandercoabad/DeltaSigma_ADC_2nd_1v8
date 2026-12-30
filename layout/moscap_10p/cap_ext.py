import subprocess,os,re,sys,tempfile
sys.path.insert(0,'/home/claude/new18/repo/sim/common'); os.environ['SKY130PR']='/home/claude/openeda/skywater-pdk-libs-sky130_fd_pr'
import mylib
here=os.path.dirname(os.path.abspath(__file__))
def c(corner,temp,vg,freq=1e5):
    net=f"""* ext cap
{mylib.lib(corner)}
.include {here}/moscap_10p_ext.spice
.temp {temp}
Vg g 0 dc {vg} ac 1
X1 0 g moscap_10p
.control
ac lin 1 {freq} {freq}
let c = -imag(i(Vg))/(2*pi*{freq})
print c
.endc
.end
"""
    f=tempfile.mktemp(suffix='.sp'); open(f,'w').write(net)
    o=subprocess.run(['ngspice','-b',f],capture_output=True,text=True).stdout
    m=re.search(r'c = ([-+0-9.e]+)',o); return float(m.group(1))*1e12 if m else None
rows=[]
for corner,temp in (('tt',27),('ss',-40),('ss',125),('ff',-40),('ff',125),('tt',125),('tt',-40)):
    v=[c(corner,temp,vg) for vg in (0.6,0.7,0.8)]
    print(corner,temp,' '.join('%.2f pF'%x for x in v))
