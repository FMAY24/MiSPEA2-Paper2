# P7.11 validation observations

The MATLAB validation execution returned `P7.11 validation gate: 33/33 passed.` The corresponding machine-readable test outcomes are in `P711_Complete_Validation_Gate.csv` and `P711_Validation_Results.mat`.

The fast/full equivalence tests printed the following observed maxima:

| Scenario index | Designs | Maximum NPC difference | Maximum SSR difference | Maximum common annual-field difference |
|---:|---:|---:|---:|---:|
| 1: legacy NEM counterfactual | 12 | 0 | 0 | 0 |
| 2: SELCO counterfactual | 12 | 0 | 0 | 0 |
| 3: ATAP counterfactual | 12 | 0 | 0 | 0 |

These are observations from the executed validation suite, not estimates of accuracy against a measured installation. The suite also passed the positive-roundoff regression, genuine-violation rejection, full 192-FE runs of all six algorithms and twelve shared-converter/controller tests. Production and final-point replay checks are recorded separately.
