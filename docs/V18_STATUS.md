# 1.8 V second-order tile: status (31 December 2026)

Decision: the 1.8 V loop uses the small capacitors of the 3.3 V tile (set Q: Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF per side, 10 pF on vcm). The first sizing (19.5 pF per side, 50 pF on vcm) needed about 85 to 90 % of the area next to the decimator and would not route (`V18_AREA.md`). With set Q, the 20 runs of `dsm2-v18m` (OTA noise stand-in, random mismatch, three draws, no solver reruns) give 79.0 to 83.2 dB at the decimated output, 5.0 dB above the 74 dB target in the worst run (`V18M_RESULTS.md`). Set H (x0.5) is the margin option. These runs are at half scale (0.15 V per side) and do not include layout parasitics.

## Done
- Cells drawn and checked (Magic DRC, Netgen LVS, KLayout, deliberate faults detected): OTA core at L 1.0 (1,393 um2, `layout/ota100`), CMFB inverter / vcm replica (717 um2, `layout/cmfb_inv`), 10 pF nfet MOS capacitor (2,113 um2, extracted 9.96 to 12.72 pF over corners, `layout/moscap_10p`), 16x switch (`layout/tg16`), StrongARM latch (`layout/latch`), capacitor array `cap_side` (from the 3.3 V repository).
- Sense resistor `layout/res_sense_1M` (182 um2): DRC clean and extraction topology checked; **Netgen LVS not yet run**.
- Top: 38 blocks, 42,048 um2 = 58.3 % of the die, placed, routed (42 nets, 0 failed), 22 unused outputs tied to VGND, finalized as `tt_um_alexandercoabad_dsm2_1v8_adc` (2x2 analog, 3v3 template, VAPWR not connected). KLayout feol/beol/offgrid 0, whole-tile Magic DRC no errors. Details and the flow: `V18_TOP.md`.
- Tiny Tapeout precheck 19 of 19 (run #23, commit fb25b2c); ci run #24 passed.

## Open
- Whole-tile LVS with devices and parasitic extraction; simulation of the laid-out loop. The OTA output nets are 180 to 300 um long (about 20 to 30 fF each at an assumed 0.1 fF/um, not in `dsm2-v18m`).
- Power wiring: thin wires, no straps (IR drop, electromigration).
- Macro phase wires (about 360 um, 8 to 10 switch gates each): skew and drive strength.
- CMFB device noise, ff corners, more mismatch draws, integrator 2 headroom of set Q at ss/-40 C and 1.62 V (swing 1.43 to 1.54 Vref).
- CMFB half-to-integrator assignment is an assumption (A).
