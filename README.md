# MiSPEA2 for residential AC microgrid sizing

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25777964.svg)](https://doi.org/10.5281/zenodo.25777964)

Reproducibility files for **Hybrid Strength Pareto Evolutionary Algorithm 2 for Finite-Budget Multi-Objective Sizing of Residential Alternating Current Microgrids under Malaysian Tariff Regimes**, manuscript v1.4.

## Cite the MiSPEA2 MATLAB code

**Copyright © 2026 Fam Deng Fong** applies to the [four MiSPEA2 P7.11 source files](MiSPEA2/). The Microgrid-informed Strength Pareto Evolutionary Algorithm 2 uses informed initialisation and scheduled variation for residential microgrid sizing.

The [licence](LICENSE) permits free non-commercial research and teaching. Retain attribution on copies. **Cite Fam Deng Fong in public results** obtained under this licence using the original or modified code. Commercial use requires separate written permission.

> **Fam Deng Fong** (2026). *MiSPEA2 P7.11 for Residential AC Microgrid Sizing*. MATLAB source code, version P7.11. [GitHub, original revision 522f4ea](https://github.com/FMAY24/MiSPEA2-Paper2/tree/522f4ea49647b5dd5523ea7e34041778968aa5b1).

[Cite the archived package](https://doi.org/10.5281/zenodo.25777964) · [Download the four files and licence](MATLAB/MiSPEA2-P711.zip) · [BibTeX](MiSPEA2/MiSPEA2.bib) · [Citation metadata](MiSPEA2/CITATION.cff)

The four files depend on the wider study. Their licence and authorship notice apply only to these modules, including their counterparts in `MATLAB/Study.zip`. Credit the broader research and PlatEMO separately. See [third-party notices](THIRD_PARTY_NOTICES.md). The [original benchmark](https://github.com/FMAY24/MiSPEA2-Paper2/tree/522f4ea49647b5dd5523ea7e34041778968aa5b1) remains available unchanged.

## Benchmark overview

The study compares MiSPEA2, four baseline algorithms and a seeded SPEA2 control. It uses three fixed settlement scenarios, 30 matched seeds per scenario, a population of 24 and 192 evaluations per run. The 540 runs contain 103,680 candidate evaluations. The objective pair is ten-year adjusted net present cost (RM, lower is better) and lifetime self-sufficiency (higher is better).

Read [S2 · Implementation](Supporting_information/S2.md) and [S3 · Complete results](Supporting_information/S3.md). The original [S2 Word file](Supporting_information/S2_original.docx) and [S3 Word file](Supporting_information/S3_original.docx) retain the historical v1.0 archive references. The Markdown editions update the access instructions. The data come from the corrected P7.11 experiment. Later sensitivity studies are outside this release.

## Verify the results

Download the repository with **Code → Download ZIP** or clone it. Extract the download to a short path, such as a new folder near the root of a drive. From the folder containing this README, run the following command with Python 3.10 or newer. Leave assertions enabled.

```sh
python verify_release.py
```

The check uses the standard library. It reads the ZIPs directly, verifies the checksums, checks the raw files against their original digests and rebuilds the analyses in a temporary folder. It compares 16 regenerated files with the released results. A successful run ends with a PASS message. No network access, MATLAB installation or private directory is required for this step.

For a separate comparison of the actual MAT contents against the compact front data, run the following in a Python environment with h5py and NumPy.

```sh
python -m pip install h5py numpy
python check_raw.py
```

This check reads final populations, retains feasible solutions, removes duplicate objective pairs in stable order and extracts each run's nondominated set. It compares every one of the 12,801 retained records, including all four equipment ratings and both objective values. MATLAB stores the second objective as negative SSR. The exported front uses positive SSR as a fraction. Preserve full precision when working with CSV files.

## Find the evidence

| Paper item | Files |
| --- | --- |
| Table 1 and reference equipment | [Bounds and evidence checks](Methods/input_checks.json) and [input audit](Methods/check_inputs.py) |
| Table 2 | [Seven offspring batches](reproduce/results/scheduled_proposals.csv) after the initial 24 evaluations |
| Tables 3–4 | [Algorithm summary](reproduce/results/algorithm_summary.csv), [all paired tests](reproduce/results/all_pairs.csv), [Friedman statistics](reproduce/results/friedman.csv) and [focal comparisons](reproduce/results/focal_comparisons.csv) |
| Matched starts | [Paired outcomes](Paired_results/summary.csv) and [seed-level differences](Paired_results/differences.csv) |
| Table 5 | [Nine selected designs](reproduce/results/representative_designs.csv) and [cash-flow reconstruction](reproduce/results/cost_reconstruction.csv) |
| Synthetic 8,760-hour inputs and run IDs | [Hourly profiles](reproduce/inputs/hourly.csv), [ledger](reproduce/inputs/ledger.csv) and [full-precision fronts](reproduce/inputs/fronts.csv) |
| Verification details | [Numerical method](reproduce/README.md), [verification script](reproduce/verify.py) and [discrepancies](reproduce/results/verification.json) |
| Figures 1–3 | [Vector PDFs and PNGs](Figures), [source data](Artwork_source/data) and [drawing script](Artwork_source/plot_paper.py) |
| MATLAB evidence | [Code, processed inputs, tests and production tables](MATLAB/Study.zip), [file index](MATLAB/Study_inventory.csv), [raw runs](MATLAB/raw) and [dependency map](MATLAB/runtime_dependency_map.csv) |

The comparison uses the same simulator and common dispatch policy. Each regime and metric has its own Holm family of 15 tests. The [19 of 24 main comparisons](reproduce/results/tally.csv) summarise the front-quality tests across six families. They do not establish a pooled significance level or the cheapest purchase for a household. The economic check uses archived annual bills. It cannot validate a physical installation or reproduce actual utility invoices.

## Regenerate the figures

```sh
python -m pip install reportlab pymupdf
python -B Artwork_source/plot_paper.py
```

Output goes to `Artwork_source/Figures`. The original figures use Arial regular and bold. Outside the Windows default font directory, set `PAPER2_FONT` and `PAPER2_FONT_BOLD` to locally licensed regular and bold TTF files. Different fonts and rendering libraries can change layout or file hashes. The original PDFs and PNGs remain in `Figures`.

## Inspect the MATLAB study

1. Extract [Study.zip](MATLAB/Study.zip) to a new folder. The study root is `workspace/Priority7_11_Converter_And_Feasibility_Correction_2026-09-08`. The other workspace folders supply the inherited model and processed inputs. The folder `audit` contains the reference-design replay and diagnostics.
2. To reconstruct the historical file layout, extract all 18 archives from `MATLAB/raw` into the study root's `results/p711_production/raw` directory. Each archive contains 30 original MAT files for one method and regime. Keep the MAT filenames unchanged. See the ledger for run IDs, algorithm IDs and seeds.
3. Inspect `code/MiSPEA2P711.m`, `code/SeededSPEA2P711.m`, `code/p711_config.m`, the physical evaluator and `tests/run_p711_tests.m`. The historical launch script is `scripts/run_p711_production.m`. Use a separate working copy and new output paths for any new simulation. The original launch and analysis routines can write or resume existing results.
4. The historical MATLAB environment used R2023b, Statistics and Machine Learning Toolbox and two process workers with Parallel Computing Toolbox. Obtain [PlatEMO from BIMK](https://github.com/BIMK/PlatEMO) separately. Follow the upstream terms and citation guidance. Set `PLATEMO_ROOT` to the directory containing `Problems/PROBLEM.m` and review the inherited path in `priority7_4_config.m` before testing. The dependency map names the 34 external files by relative path and records their hashes. Exact tournament and path resolution matter.

### Scope of verification

The analysis can be reproduced from the stored outputs. This release does not certify an identical new stochastic optimisation on another machine. Of 116 dependency entries, 70 match historical hashes and 46 are later captures. The latter include eight comparator-local helpers described in S2 and S3. Later captures cannot establish the exact files used in the original run.

The public package retains all 540 raw MAT files and 55 additional files byte-for-byte from the 596-entry production manifest. One code/input manifest has local paths replaced by relative paths. The original hashes remain in [production_hashes.csv](reproduce/inputs/production_hashes.csv) for provenance. Use [SHA256SUMS.txt](SHA256SUMS.txt) for the public files and [Study_inventory.csv](MATLAB/Study_inventory.csv) for the nested archive. The original machine paths, separate third-party distribution, author drafts and internal correspondence are excluded.

The frozen household inputs and tariff conventions are research assumptions. NEM, SELCO and Solar ATAP are alternative ten-year cases applied to the same profile. They do not form a sequential policy forecast. Equipment ratings are continuous model outputs. The benchmark establishes neither commercial availability nor approval to connect.

## Cite the reproducibility package

> Fam Deng Fong (2026). *MiSPEA2 P7.11 for Residential AC Microgrid Sizing (Manuscript v1.4 Reproducibility Package)*. Version [v7.11.0](https://github.com/FMAY24/MiSPEA2-Paper2/releases/tag/v7.11.0). Zenodo. [https://doi.org/10.5281/zenodo.25777964](https://doi.org/10.5281/zenodo.25777964)

[Download BibTeX](CITATION.bib) · [Citation metadata](CITATION.cff) · [Archived source revision](https://github.com/FMAY24/MiSPEA2-Paper2/tree/1ec6e396507cdbaddf45ddd8867b48402cd0a74e)

This citation identifies the software release. Credit the research article and third-party software separately when applicable.
