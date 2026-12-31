#!/usr/bin/env bash
# Tile-level LVS (decimator macro hollowed) and wire-capacitance extraction. The scripts were run in a scratch folder: edit the absolute paths at the top of prep.py and build_ref.py first.
# 1 prep.py      finalized GDS -> tile_hollow.gds (labels removed except the tile pins and the macro pins; macro stripped to metal; net labels N_<net> added)
# 2 ext.tcl      Magic: flatten, extract (devices) -> tile_x.spice ; strip the "dec_0." prefix of the macro port names (sed) -> tile_x2.spice
# 3 build_ref.py reference netlist from netlist_top.py and the block schematics: tile_sch.spice, and three faulty copies tile_neg1..3.spice
# 4 netgen-lvs -batch lvs "tile_x2.spice tile_flat" "tile_sch.spice tile" $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl tile_sch.out   (the negatives must NOT match)
# 5 par.tcl      Magic: parasitic capacitance (no resistance) -> par.spice (1.2 MB, not kept); net_caps.csv is the per-net summary
python3 -I prep.py && magic -dnull -noconsole -rcfile $PDK_ROOT/sky130A/libs.tech/magic/sky130A.magicrc ext.tcl && sed 's/dec_0\.//g' tile_x.spice > tile_x2.spice && python3 -I build_ref.py
for r in tile_sch tile_neg1 tile_neg2 tile_neg3; do netgen-lvs -batch lvs "tile_x2.spice tile_flat" "$r.spice tile" $PDK_ROOT/sky130A/libs.tech/netgen/sky130A_setup.tcl $r.out >/dev/null; grep -m1 -E "Netlists (do not )?match" $r.out; done
