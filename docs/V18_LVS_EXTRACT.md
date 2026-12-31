# 1.8 V tile: LVS and wire capacitance (31 December 2026)

## Sense resistor `res_sense_1M` (closes the open item)
Netgen LVS against 10 series `res_xhigh_po_0p35` (a to b): **match**. An open-circuit reference (one node moved) does not match. A reference with one resistor of the wrong length (15 instead of 17.43 um) still matches: the sky130 Netgen setup does not compare resistor length. So the length was checked directly: all 10 extracted resistors have l = 17.43. Files: `layout/res_sense_1M/lvs/`.

## Tile LVS (`layout/top/lvs/`)
Method: the finalized tile GDS, with every block label removed and the decimator macro stripped to its metal (devices, diffusion, poly, li1 and the contacts below met1 removed), flattened and extracted in Magic with devices (559 extracted devices, merged to 112 by Netgen). The reference is flat and built from `netlist_top.py` and the schematics of the blocks (OTA, CMFB inverter, switch, comparator, MOS capacitor, capacitor array, resistor). The tile pins and the 14 macro pins used (clock, enable, reset, `ui_in[0..1]`, SDO, FS, the six phases, `cc`) are ports, so the macro pins are compared by name.

Result: **Netlists match uniquely** (112 devices, 63 nets, pin lists equivalent). Three faulty references must not match, and none does: a DAC-switch enable on the wrong net, the p1 OTA output on the other side's net, and two macro phase pins swapped on a switch.

What this covers: the wiring of the 42 nets at device level, including all taps and substrate connections, the supply nets, and the connection of every net to the right macro pin. What it does not cover: the inside of the decimator macro (its own flow checks it; here it is only metal) and the unused tile outputs (tied to VGND, unlabelled). The 559 versus 112 count is only finger splitting.

## Wire capacitance (`layout/top/lvs/net_caps.csv`)
Magic parasitic extraction (capacitance only, no resistance) of the same flat tile. Values in fF, per labelled net: to VGND (substrate), to VDPWR, to other labelled signals, to unlabelled nodes.

| net | to VGND | to signals | total | comment |
|---|---|---|---|---|
| out1p / out1n | 51.1 / 47.8 | 207.8 / 192.5 | 284.7 / 264.1 | integrator 1 output; Ci1 is 2.5 pF |
| out2p / out2n | 35.1 / 36.3 | 103.9 / 84.2 | 168.1 / 147.2 | integrator 2 output, also the comparator input; Ci2 is 1 pF |
| g1p / g2p | 18.1 / 14.0 | 177.0 / 84.9 | 218.0 / 122.5 | OTA inputs |
| t1p / b1p | 6.1 / 17.1 | 76.6 / 74.0 | 85.0 / 94.2 | Cs1 plates (0.875 pF) |
| t2p / b2p | 4.6 / 8.9 | 47.2 / 52.1 | 53.2 / 61.7 | Cs2 plates (0.5 pF) |
| vcm | 197.2 | 61.1 | 274.7 | 10 pF capacitor node |
| p1, p1a, p2, q, cc (clock nets) | 16 to 24 | 36 to 54 | 62 to 95 | macro outputs drive 8 to 10 switch gates |

The partner list of out1p shows that most of its coupling to signals, 157 fF, is to g1p, and out2p to g2p is 72 fF. That is the coupling between the interleaved lanes of the capacitor array. I do not know whether Magic counts it on top of the capacitance of the MIM devices; if it does, it is double counted. It is a capacitor-ratio error (up to about 6 to 7 % of Ci1 and Ci2) rather than a load on the OTA, and the first guess is that a delta-sigma loop tolerates it, but that was not simulated. The part that loads the OTA is the capacitance to VGND, 35 to 51 fF on the outputs, which is 2 % of Ci1 and 3.5 % of Ci2. It is higher than my earlier estimate (20 to 30 fF at an assumed 0.1 fF/um).

## Not done
- Resistance of the wires (not extracted), so no RC and no IR drop.
- Simulation of the loop with these capacitances (the next step; the lumped values above can be added per net to `sim/dsm2_fd.py`).
- Parasitic extraction does not include the hollowed macro (its output drivers are not modelled).
- Tile pins unused (22 outputs) are not compared.
