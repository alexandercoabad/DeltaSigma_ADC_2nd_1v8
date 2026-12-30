# 1.8 V top layout: status (30 December 2026, after dsm2-v18m)

Decision: the 1.8 V loop uses the small capacitors of the 3.3 V tile (set Q: Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF per side, 10 pF on vcm). At its first sizing (19.5 pF per side, 50 pF on vcm) it needs about 85 to 90 % of the area left next to the decimator macro and would not route (`V18_AREA.md`). With set Q the 20 simulation runs of `dsm2-v18m` (OTA noise stand-in, random mismatch, three draws, no solver reruns) give 79.0 to 83.2 dB at the decimated output, 5.0 dB above the 74 dB target in the worst run (`V18M_RESULTS.md`). Set H (x0.5) is the margin option.

Area with set Q (partly estimated): decimator 17,955 + capacitors 9,650 (the 3.3 V `cap_side` array) + OTAs 5,572 (drawn) + vcm capacitor 10 pF about 1,400 + vcm replica about 900 + CMFB inverters about 1,400 + sense resistors about 2,400 + switches 1,140 + latch 1,317 = about 41,700 um2, 58 % of the 72,073 um2 tile.

Done
- `layout/ota100/`: OTA core 80 / 80 um at L 1.0 (header 60, footer 20 at L 0.5), 34.31 x 40.60 um = 1,393 um2; `bash layout/ota100/check.sh` prints OTA CHECK: PASS (Magic DRC clean, Netgen LVS match, KLayout 0 items, both fault injections detected).
- `dsm2-v18c` (14 jobs) and `dsm2-v18m` (20 jobs) have run.

To draw (nothing of this exists yet)
- capacitor arrays: reuse the 3.3 V `cap_side` (met4 lanes, LVS match);
- 10 pF MOS vcm capacitor (01v8 devices), vcm replica at L 1.0, CMFB inverter (the OTA generator at 20 um) and 1 MOhm sense resistor, 8/24 switches (`layout/tg16`), latch (`layout/latch`);
- then place, route, finalize and run the precheck, as for the 3.3 V tile. The unused outputs have to be tied to VGND from the start.

Open: layout parasitics, CMFB device noise, ff corners, more mismatch draws, the integrator 2 headroom of set Q at ss/-40 C and 1.62 V (swing 1.43 to 1.54 Vref).
