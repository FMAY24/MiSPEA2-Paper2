# Paper 2 • Independent numerical verification

## Run the check

Extract the folder to a writable directory and run `python verify.py` with Python 3.10 or later. Only the standard library is required. The script uses paths relative to its own location. Keep assertions enabled and preserve the supplied CSV precision. Do not save the inputs through Excel. The check fails if an input hash or numerical comparison fails. On success it prints PASS and writes 13 CSV files plus verification.json under results.

This package reproduces numerical analyses from saved benchmark outputs. It does not launch a new optimisation or simulate new operating data. A full search rerun requires the separate P7.11 MATLAB code, inputs and environment described in Supporting Information S2, including its historical dependency limitations.

## Guide to the results

| File in results | Evidence |
|---|---|
| verification.json | Counts, physical residuals, validation observations, input totals and numerical discrepancies |
| scheduled_proposals.csv | Seven cycles after the first 24 evaluations, with odd GA counts transferred to DE |
| recalculated_metrics.csv and reference_boxes.csv | Final HV and leave-one-run-out IGD+ from 12,801 full-precision points, with reference sizes, bounds and 540 run IDs |
| algorithm_summary.csv | Medians and quartiles for the six method variants and three scenarios |
| checkpoint_HV.csv, paired_HV_progress.csv and checkpoint_leaders.csv | Eight recorded checkpoints, paired changes and median leaders |
| friedman.csv, all_pairs.csv and focal_comparisons.csv | Nine omnibus tests, all 135 paired tests, then 51 paper-specific contrasts in the reporting direction |
| tally.csv | Corrected outcomes by scenario and comparison group |
| representative_designs.csv | All nine selected vectors, objectives, producing runs, ties, first- and last-year SSR, replacement cost and recorded replay discrepancies |
| cost_reconstruction.csv | Rebuilt initial and discounted cost terms using the dated cost model and archived annual bills |

## Checks and boundaries

1. This is contract P7_11_CORRECTED_CONFIRMATORY_540_V1. There are five methods in the main comparison and a sixth, seeded-SPEA2, for attribution. Each method uses 30 matched seeds (75201–75230) in each fixed scenario, population 24 and 192 evaluations, including the first 24. Matching one seed across methods does not imply identical initial designs across the two initialisation groups. The release hashes confirm equality within each group. The archived SPEA2 label identifies the reported implementation.
2. The analysis minimises adjusted NPC in RM and negative lifetime SSR as a fraction. It scales each axis using all final retained run-front points within the same tariff. The upper reference is the observed worst coordinate plus 5% of its observed range. The HV check sums disjoint rectangles in the original coordinates and divides by the reference-box area. IGD+ removes the focal run before rebuilding the unique nondominated reference set and uses the same scales for all runs. Reference points from the same study provide an empirical comparison only.
3. inputs/scores.csv contains the original archived scores. The script independently recomputes all final HV and IGD+ values from inputs/fronts.csv before calculating ranks from the archived scores. The comparison tolerance is 1e-10. Earlier checkpoint summaries use the recorded HV values in inputs/checkpoints.csv. The 192-evaluation endpoint is checked against the released final indicators. At n = 30, the archived quartiles follow the MATLAB midpoint plotting positions with ordered values 8 and 23.
4. Each scenario–metric family contains all 15 unordered method pairs. The script uses a tie-corrected Friedman statistic with five degrees of freedom and the chi-square reference distribution. For the paired signed-rank calculations it discards zero differences, assigns tied average ranks and uses the two-sided normal approximation without continuity correction. This reproduces the recorded MATLAB probabilities. Holm adjustment controls each family at 0.05. The focal counts summarise dependent tests across families. They are not independent probabilities of winning. For IGD+ and runtime, signs are reversed so that positive effects favour the first named method. An insignificant result does not demonstrate equivalence.
5. Representative vectors are the first minima of adjusted NPC, negative SSR or squared Euclidean distance from the coordinatewise ideal, after min–max scaling by the full observed ranges. The choice is made across all final retained run-front records for the tariff. The search uses a prescribed PV-first policy. The records are continuous planning points rather than approved product combinations. The legacy BESS_UsableEnergy_kWh column denotes the catalogue rating before the state-of-charge window is imposed. SSR_pct is a percentage in the design table and the raw SSR in fronts.csv is a fraction.
6. The independent financial check uses the Q50 PV–inverter and battery cost coefficients in inputs/cost_model.csv. Year-zero capital is separated from discounted bills, maintenance, replacements and terminal credits. The real rate is 1.06/1.02 − 1. Annual maintenance is 86 times PV kWp divided by 7.08 plus 215 times catalogue kWh divided by 5. The terminal PV credit uses (18,200/23,700) × (15/25) of PV–inverter capital, and battery credit uses remaining service above 60% SOH divided by 40%. No replacement occurs in the nine archived annual trajectories. For storage, SOH is reconstructed from cumulative discharge using (0.40/13,170) × (5/catalogue kWh) and a calendar loss of 0.01 per year. The zero-storage branch bypasses this division. Ten-year SSR is checked against cumulative grid import and ten repetitions of the 8,760-hour load total. The annual bills come from the saved replay. This module does not reproduce tariff calculations from raw intervals.
7. Separate original records cover the 33-test MATLAB validation gate, the 36 fast/full cases in validation_note.md, nine chronological replays and 90 annual checks each for dispatch and settlement. The verifier reads those results and tests their coverage and tolerances. It does not repeat the original MATLAB tests or validate actual household bills.

## Provenance

SHA256SUMS.txt covers the compact inputs and source_map.csv lists source digests and exported columns. The linked hourly data are the frozen two-column series used by the thesis Chapter 4 benchmark. The linked cost table is the exact empirical input matched against the P7.11 code/input manifest. The private source records are not required to run verify.py.

The 596 entries in inputs/production_hashes.csv describe the original local verification. Public files include 595 exact matches and one code/input manifest with paths made relative. See the release README for details.
