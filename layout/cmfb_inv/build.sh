#!/usr/bin/env bash
# Generate the OTA core layout from scratch: PDK pcells (Magic) -> scripted wiring (gen_ota.py) -> DRC -> GDS -> extraction.
set -e; cd "$(dirname "$0")"
export PDK=sky130A; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}; export PDK_ROOT
MAGIC="magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc"
export OTA_DEV=01v8 MP_W=5 MP_L=1.0 MP_NF=4 MN_W=5 MN_L=1.0 MN_NF=4 HP_W=5 HP_L=0.5 HP_NF=3 HN_W=2.5 HN_L=0.5 HN_NF=2   # point D: core 80/80 um, header 60, footer 20
cat > cmfb_inv_sch.spice <<'E'
* CMFB inverter of the differential loop (cmfb_w = 20 um): core WN = WP = 20 um at L 1.0, header 15 um, footer 5 um at L 0.5 (01v8 devices) = the OTA scaled by 0.25; also the vcm replica when g and out are joined
.subckt cmfb_inv vdda gnd g out en enb
XMhp vcp enb vdda vdda sky130_fd_pr__pfet_01v8 w=15 l=0.5
XMp  out g   vcp  vcp  sky130_fd_pr__pfet_01v8 w=20 l=1.0
XMn  out g   vcn  gnd  sky130_fd_pr__nfet_01v8 w=20 l=1.0
XMhn vcn en  gnd  gnd  sky130_fd_pr__nfet_01v8 w=5 l=0.5
.ends
E
python3 - <<'P'     # negative references for lvs.sh: en/enb swapped, and a wrong core width
s = open('cmfb_inv_sch.spice').read()
open('ref/neg_en_enb_swap.spice', 'w').write(s.replace('XMhp vcp enb', 'XMhp vcp en ').replace('XMhn vcn en ', 'XMhn vcn enb'))
import re; open('ref/neg_wrong_width.spice', 'w').write(re.sub(r'(XMn .*w=)[0-9.]+', r'\g<1>16', s))
P
rm -rf build; mkdir build
cp gen.tcl drc_ota.tcl ext_ota.tcl gds_ota.tcl build/
(cd build && $MAGIC gen.tcl < /dev/null > gen.log 2>&1)
python3 -I gen_ota.py > build/gen_ota.log
for s in drc_ota ext_ota gds_ota; do (cd build && $MAGIC $s.tcl < /dev/null > $s.log 2>&1); done
cp build/cmfb_inv.mag build/cmfb_inv.gds ./
cp build/cmfb_inv_layout.spice cmfb_inv_ext.spice
grep -h "DRC_COUNT" build/drc_ota.log
