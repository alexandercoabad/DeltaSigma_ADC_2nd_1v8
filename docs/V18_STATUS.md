# 1.8 V top layout: status (30 December 2026)

Not started as a layout, on purpose: the area budget (`V18_AREA.md`) says the loop as simulated (about 39 pF of loop capacitors and 50 pF on vcm) needs about 90 % of the area left next to the decimator macro, so it would not route.

Done
- `layout/ota100/`: OTA core 80 / 80 um at L 1.0 (header 60, footer 20 at L 0.5), the OTA of the differential loop. 34.31 x 40.60 um = 1,393 um2. `bash layout/ota100/check.sh` prints OTA CHECK: PASS (Magic DRC clean, Netgen LVS match, KLayout 0 items, both fault injections detected). The earlier `layout/ota80` is the L 0.5 single-ended OTA and does not match the differential loop.
- `.github/workflows/dsm2-v18c.yml`: 14 jobs, loop capacitors x0.5 and x0.25 with 10 pF on vcm (and 20 pF at two corners), 1 MOhm sense resistors.

Decision after the run: pick the smallest capacitor set that keeps the decimated output above 74 dB at the five corners and at ss/-40 with 1.74 V; then draw cap arrays, MOS vcm capacitor, CMFB and sense resistor, place, route, finalize (the flow of the 3.3 V tile).
