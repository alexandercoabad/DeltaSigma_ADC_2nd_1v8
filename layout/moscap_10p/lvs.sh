#!/usr/bin/env bash
# LVS (Netgen, sky130A setup) of the extracted layout against moscap_10p_sch.spice plus negative tests that must FAIL.
cd "$(dirname "$0")"; : ${PDK_ROOT:=$HOME/openeda/pdk/share/pdk}
S=$PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl
run() { netgen-lvs -batch lvs "moscap_10p_ext.spice moscap_10p" "$1 moscap_10p" $S $2 > /dev/null 2>&1
        if grep -qiE "mismatch|property error|do not match|Netlists do not|Pin lists.*differ" $2 || ! grep -q "Circuits match uniquely" $2; then echo "$2: FAIL"; return 1; else echo "$2: MATCH"; fi; }
run moscap_10p_sch.spice lvs.out; rc=$?
for n in gate_gnd bulk_vcm one_finger_less; do run ref/neg_$n.spice lvs_neg_$n.out >/dev/null && { echo "negative test ($n) NOT detected"; rc=1; } || echo "negative test ($n) detected"; done
exit $rc
