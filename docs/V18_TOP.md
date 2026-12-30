# 1.8 V second-order tile, top layout (31 Dec 2026)

Tile `tt_um_alexandercoabad_dsm2_1v8_adc`, 2x2 analog (3v3 template, VAPWR not connected), 319.24 x 225.76 um.

## What is in it
Set Q capacitors (0.875 / 2.5 / 0.5 / 1 pF per side, 10 pF on vcm), 38 blocks, 42,048 um2 of block boxes = 58.3 % of the die:
decimator macro 17,955; 2 cap_side arrays; 4 OTAs (L 1.0, 34.3 x 40.6 um); 4 CMFB halves + 1 vcm replica (cmfb_inv, 18.8 x 38.1 um) with 4 sense resistors (1 Mohm, 8.2 x 22.3 um);
10 pF nfet MOS capacitor on vcm (95.6 x 22.1 um); StrongARM comparator (comp18); 20 x tg_x16 switches. No level shifters. One supply net (VDPWR).
Pin map: ua[0..3] = vinp, vinn, vrp, vrn; ui_in[1] clock generator input; uo_out[0] SDO; uo_out[1] FS. The 22 unused outputs uo_out[2..7], uio_out[0..7], uio_oe[0..7] are tied to VGND.

## Flow (layout/top)
`place.py` -> `netlist_top.py` -> `route_top.py` (or `iterate.py`, route + check + DRC repair) -> `check_conn.py` -> `rundrc.sh` -> `tools/finalize_tile.py`.
`helpers.json` holds met1 pin helpers (pads next to the CMFB g and en pins and the OTA en pins, which a via could not reach). They are added at top level; the cells are unchanged.
Comparator cell pins: cin = out2p, vcm = out2n (historic name, it is the second input), pl = comparator clock (cc from the macro).
ASSUMPTION A: CMFB halves xcf1..4 = integrator 1 p, 1 n, 2 p, 2 n.

## Checked here
- Router: 42 nets, 0 failed connections, 0 terminals without access.
- `check_conn.py`: 0 opens, 0 shorts (metal only). It reports 42 opens on the unrouted placement, so it can fail.
- KLayout sky130A_mr (feol, beol, offgrid) on the routed top: 0 / 0 / 0 after the repair loop (4 beol markers before).
- Whole-tile Magic DRC (drc(full)) on the finalized GDS: no errors. The same run on a copy with a 0.1 um met2 sliver added reports met2.1, so the check can fail.
- No met5 or via4. Top cell renamed, pin shapes and labels added for 54 pins by finalize_tile.py (one met4 shape clipped by 10 nm at the top edge).

## NOT checked
- Tiny Tapeout precheck and the GitHub run (the user's Actions decide).
- LVS of the whole tile with devices, extraction, any simulation of the laid-out loop. Connectivity was checked on metal only.
- Net lengths: OTA output nets are 180 to 300 um half-perimeter (out1p 301, out2p 279, out1n 184, out2n 233). At an assumed 0.1 fF/um that is roughly 20 to 30 fF per net, not in the v18m simulations. Capacitors are 0.5 to 2.5 pF, so this is a few percent on integrator 2 (0.5 pF Cs, 1 pF Ci per side); needs a simulation with these loads.
- Power: wires are routed as thin nets to the stripes, no straps (IR drop, electromigration unchecked).
- The resistor cell res_sense_1M has had extraction topology checked but no Netgen LVS yet.
- Phase wires from the macro (p1, p2: about 360 um half-perimeter) drive 8 to 10 switch gates each; clock skew and macro drive strength unchecked.

## Verilog files
`src/project.v` stays the decimator RTL (module `tt_um_cic3_decimator`), which the cocotb test in `test/` needs. The tile port stub is `src/tile_stub.v`; `info.yaml` (`source_files`) and `gds.yaml` (`verilog_path`) point to it.
