# 1.8 V loop with small capacitors: simulation results and the 2x2 tile decision (30 December 2026)

Question: can the 1.8 V differential second-order loop be drawn in the 2x2 Tiny Tapeout tile? The area budget (`V18_AREA.md`) said not at the original capacitor sizes (3.5 / 10 / 2 / 4 pF per side and 50 pF on vcm: about 45,800 of 51,100 um2, 90 %). Two workflows tested smaller capacitors. Everything else as `dsm2-fd6`: OTA core 80 / 80 um at L 1.0 (header 60, footer 20), 16x switches, Vref 0.3 V, 0.15 V per side (half scale), tone bin 7, N = 8192, 1 MOhm sense resistor, 20 um CMFB inverters.

Sets (per side): H = loop capacitors x0.5 (Cs1 1.75, Ci1 5, Cs2 1, Ci2 2 pF), vcm 10 pF; Q = x0.25 (0.875 / 2.5 / 0.5 / 1 pF), vcm 10 pF; H20 = set H with vcm 20 pF.

## dsm2-v18c: kT/C and reference noise only, one seed (14 jobs, all finished, no reruns)
Output SNDR after the CIC3, median of 16 phases (74 dB is the target):

| set | tt/27 1.8 V | tt/125 1.8 V | ss/125 1.62 V | tt/-40 1.8 V | ss/-40 1.62 V | ss/-40 1.74 V |
|---|---|---|---|---|---|---|
| H | 84.3 | 84.5 | 83.9 | 82.8 | 82.4 | 84.5 |
| Q | 84.2 | 83.3 | 83.2 | 83.3 | 81.4 | 83.7 |
| H20 (vcm 20 pF) | | 82.6 | | | | 83.0 |

The full-size loop gave 82.4 to 84.9 dB at the warm corners and 76.9 dB at ss/-40 1.62 V (`FD4_FINDING.md`, `dsm2-fd6`). The ss/-40 difference is inside the earlier three-seed scatter (76.4 to 84.2 dB): it is not a demonstrated improvement. 20 pF on vcm gives nothing over 10 pF.

## dsm2-v18m: OTA noise, random mismatch, three draws (20 jobs, all finished)
OTA noise: `ota_vn=1` with a new table for the 1.8 V stage (static .noise of one self-biased stage, 01v8, L 1.0, W 80/80; 4.2 to 4.9 uV rms from 1 Hz to 2 kHz, 4.6 uV at ss/-40 1.62 V; `sim/ota_noise_psd.py`, made with `sim/v33_noise.py` and DEVSET=1v8; ss and tt only). It is a transient stand-in, not a noise model of the circuit. Mismatch as in `dsm2-fd6`: Cs 1 % at full size scaled by sqrt(C_ref/C) (H 1.41 %, Q 2.0 %), OTA 2 %, Vref 0.5 %, latch offset 10 mV, numpy default_rng(draw). Each draw also changes the kT/C seed and the OTA noise seed. The sigmas are assumptions, not extracted.

| set / corner | noise only | draw 1 | draw 2 | draw 3 |
|---|---|---|---|---|
| Q ss/-40 1.62 V | 82.4 | 79.0 | 79.5 | 82.1 |
| Q ss/-40 1.74 V | | 82.1 | 81.9 | 82.3 |
| Q ss/125 1.62 V | | 82.0 | 81.6 | 81.2 |
| Q tt/125 1.8 V | | 81.4 | 82.0 | 81.8 |
| H ss/-40 1.62 V | 82.4 | 80.9 | 82.7 | 80.4 |
| H ss/-40 1.74 V | | 83.2 | 82.2 | 81.1 |

Lowest output 79.0 dB (Q), 5 dB above 74; lowest strict in-band 78.4 dB (Q, ss/-40 1.62 V, draw 1), lowest single phase 77.9 dB. Noise and mismatch cost 0 to 3.4 dB against `dsm2-v18c`. Draw 3 is harsh (OTA mismatch -5.1 %, about 2.5 sigma; Q capacitor mismatch 4.1 %) and still gives 81 to 82 dB. One row (Q ss/125, draw 2) finished on the third attempt of the solver ladder inside `run_dsm2_fd.py` (trapezoidal); its 81.6 dB is in line with the others. No workflow-level rerun was needed.

Q at ss/-40 1.62 V has little headroom: integrator 2 swings 1.4 to 1.5 Vref and out1 reaches 0.03 V. That supply is below the specified minimum (VDD 1.74 V at low temperature); at 1.74 V Q and H are equal (81 to 83 dB).

## Decision
Draw set Q (loop capacitors 0.875 / 2.5 / 0.5 / 1 pF per side, 10 pF on vcm, 1 MOhm sense resistors). Estimated blocks about 24,000 um2 (loop capacitors 9,650 um2 on the model of the 3.3 V `cap_side`, vcm 10 pF MOS about 1,700 um2, rest about 12,700 um2), 47 % of the 51,100 um2 free next to the decimator (the 3.3 V tile was placed at 66 % of the die and routed). Set H would be about 57 %; use it only for 1 to 2 dB more margin at 1.62 V.

## What this does not show
One draw is not a yield: three draws per row, assumed sigmas, a static noise table used as a stand-in. No layout parasitics, no CMFB device noise, no ff corner (no noise table), no silicon. The CMFB (inverter + 1 MOhm resistor) and the 10 pF vcm MOS capacitor of the 1.8 V loop are not drawn yet: their areas are estimates. No placement, routing or precheck of a 1.8 V tile has been done.
