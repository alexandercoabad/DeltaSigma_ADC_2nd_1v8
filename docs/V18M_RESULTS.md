# dsm2-v18m: the 1.8 V loop with small capacitors, OTA noise and mismatch (30 December 2026)

Question: can the 1.8 V differential loop use the small capacitors of the 3.3 V tile (set Q: Cs1 0.875, Ci1 2.5, Cs2 0.5, Ci2 1 pF per side, 10 pF on vcm) and still reach 74 dB at the decimated output? Set H (x0.5) is the fallback.

Setup: 20 jobs, one per row below. L 1.0 / W 80 OTA (header 60, footer 20), 16x switches, vref 0.3 V, 0.15 V per side (half scale), tone bin 7, N = 8192, 1 MOhm sense resistors, 20 um CMFB inverters. kT/C and 100 uV reference noise; OTA noise with `ota_vn=1` from a static-noise table of one self-biased stage (4.2 to 4.9 uV rms, 1 Hz to 2 kHz; a transient stand-in, not a noise model of the circuit; tables for ss and tt only); mismatch sigma 1 % on the capacitors at full size scaled by sqrt(C_ref/C) (H 1.414 %, Q 2 %), 2 % OTA, 0.5 % reference, 10 mV latch offset; each draw changes mismatch and both noise seeds. No solver reruns were needed (no `retry_log.txt` in the raw files).

| set | corner, supply | draw | in-band strict (dB) | output, median of 16 phases (dB) | worst / best phase (dB) | integrator 2 swing (Vref) | Idd (uA) |
|---|---|---|---|---|---|---|---|
| Q | ss/-40 C, 1.62 V | noise only | 80.3 | 82.4 | 81.1 / 84.6 | 1.44 | 8 |
| Q | ss/-40 C, 1.62 V | mismatch 1 | 78.4 | 79.0 | 77.9 / 79.8 | 1.43 | 8 |
| Q | ss/-40 C, 1.62 V | mismatch 2 | 78.6 | 79.5 | 78.9 / 80.9 | 1.54 | 8 |
| Q | ss/-40 C, 1.62 V | mismatch 3 | 81.7 | 82.1 | 80.6 / 84.0 | 1.43 | 7 |
| Q | ss/-40 C, 1.74 V | mismatch 1 | 81.6 | 82.1 | 80.9 / 83.2 | 1.13 | 33 |
| Q | ss/-40 C, 1.74 V | mismatch 2 | 81.3 | 81.9 | 80.5 / 83.9 | 1.20 | 33 |
| Q | ss/-40 C, 1.74 V | mismatch 3 | 81.1 | 82.3 | 81.2 / 83.1 | 1.17 | 32 |
| Q | ss/125 C, 1.62 V | mismatch 1 | 83.6 | 82.0 | 80.4 / 82.7 | 0.69 | 273 |
| Q | ss/125 C, 1.62 V | mismatch 2 | 80.0 | 81.6 | 80.9 / 82.7 | 0.67 | 275 |
| Q | ss/125 C, 1.62 V | mismatch 3 | 82.0 | 81.2 | 79.9 / 82.5 | 0.69 | 268 |
| Q | tt/125 C, 1.8 V | mismatch 1 | 82.4 | 81.4 | 80.8 / 82.7 | 0.67 | 812 |
| Q | tt/125 C, 1.8 V | mismatch 2 | 81.0 | 82.0 | 81.4 / 83.1 | 0.68 | 811 |
| Q | tt/125 C, 1.8 V | mismatch 3 | 83.1 | 81.8 | 80.8 / 83.0 | 0.68 | 795 |
| H | ss/-40 C, 1.62 V | noise only | 84.0 | 82.4 | 81.1 / 83.4 | 1.09 | 8 |
| H | ss/-40 C, 1.62 V | mismatch 1 | 81.8 | 80.9 | 80.1 / 82.9 | 1.09 | 8 |
| H | ss/-40 C, 1.62 V | mismatch 2 | 82.4 | 82.7 | 81.0 / 83.7 | 1.13 | 8 |
| H | ss/-40 C, 1.62 V | mismatch 3 | 81.1 | 80.4 | 79.1 / 82.5 | 1.09 | 8 |
| H | ss/-40 C, 1.74 V | mismatch 1 | 83.2 | 83.2 | 82.2 / 84.6 | 1.15 | 33 |
| H | ss/-40 C, 1.74 V | mismatch 2 | 81.0 | 82.2 | 80.9 / 82.9 | 1.28 | 34 |
| H | ss/-40 C, 1.74 V | mismatch 3 | 80.4 | 81.1 | 80.2 / 82.1 | 1.19 | 33 |

Reading
- All 20 runs are above 74 dB at the decimated output: 79.0 to 83.2 dB. Set Q alone, 12 mismatch draws: 79.0 to 82.3 dB, mean 81.4 dB. Set H, 6 draws: 80.4 to 83.2 dB, mean 81.8 dB.
- Worst run: Q at ss/-40 C and 1.62 V, draw 1: 79.0 dB (worst phase 77.9 dB, in-band strict 78.4 dB), 5.0 dB above the target. Draws 1 and 2 at that corner are about 3 dB below the noise-only control (82.4 dB) and draw 3 is not, so mismatch matters there and three draws do not give a spread.
- Integrator 2 swings 1.43 to 1.54 Vref for Q at ss/-40 C and 1.62 V, against 1.09 to 1.13 for H: Q has the least headroom at the weak corner. The mean difference between Q and H there is about 1 dB (80.2 against 81.3 dB), within the draw scatter.
- At 1.62 V and ss/-40 C the analog supply current is 7 to 8 uA (starved), at 1.74 V it is 32 to 34 uA, which is a large difference. These runs are at half scale (0.15 V per side); the 1.74 V minimum supply of the first design was found at 0.25 V per side and is not retested here.

Not covered: layout parasitics, CMFB device noise (`cm_vn`), noise of integrator 2 beyond the same stand-in, ff corners (no noise table), more than three draws (a screen, not a yield), solver settings (one setting per job), the corners not listed.

Decision supported by this: draw set Q in the 2x2 tile (same capacitor array as the 3.3 V tile). Set H stays as the margin option if the layout parasitics or a later run take away the 5 dB.
