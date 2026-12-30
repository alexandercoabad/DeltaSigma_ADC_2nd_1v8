#!/usr/bin/env bash
# MOS capacitor for the 1.8 V vcm node: nfet_01v8, gate = vcm, S = D = B = gnd. env CW (finger width um), CL (length), CNF (fingers).
set -e; cd "$(dirname "$0")"
export PDK=sky130A; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT
MAGIC="magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc"
export CW=${CW:-20} CL=${CL:-2.0} CNF=${CNF:-41}
cat > moscap_10p_sch.spice <<EOF
* vcm MOS capacitor: nfet_01v8 W=$CW L=$CL, $CNF fingers, gate vcm, S/D/B gnd
.subckt moscap_10p vcm gnd
XM0 gnd vcm gnd gnd sky130_fd_pr__nfet_01v8 w=$CW l=$CL m=$CNF
.ends
EOF
mkdir -p ref
sed 's/XM0 gnd vcm gnd gnd/XM0 gnd gnd gnd gnd/' moscap_10p_sch.spice > ref/neg_gate_gnd.spice
sed 's/XM0 gnd vcm gnd gnd/XM0 gnd vcm gnd vcm/' moscap_10p_sch.spice > ref/neg_bulk_vcm.spice
python3 - <<P
import re
s=open('moscap_10p_sch.spice').read()
open('ref/neg_one_finger_less.spice','w').write(re.sub(r'm=\d+', 'm=%d' % (int("$CNF")-1), s))
P
rm -rf build; mkdir build
cp gen.tcl drc_ota.tcl ext_ota.tcl gds_ota.tcl build/
(cd build && $MAGIC gen.tcl < /dev/null > gen.log 2>&1)
python3 -I gen_moscap.py > build/gen_moscap.log
for s in drc_ota ext_ota gds_ota; do (cd build && $MAGIC $s.tcl < /dev/null > $s.log 2>&1); done
cp build/moscap_10p.mag build/moscap_10p.gds ./
cp build/moscap_10p_layout.spice moscap_10p_ext.spice
grep -h "DRC_COUNT" build/drc_ota.log
