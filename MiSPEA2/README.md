# MiSPEA2 P7.11 source code

**Copyright © 2026 Fam Deng Fong**

The Microgrid-informed Strength Pareto Evolutionary Algorithm 2 (MiSPEA2) selects PV, inverter and battery ratings for residential AC microgrids. These four MATLAB files implement part of the P7.11 study.

## How to credit the software

Under the [research and teaching licence](LICENSE), you may use, adapt and share the covered code free of charge for non-commercial research and teaching. Keep the notice on copies and include the licence when sharing them. Cite the software in public results obtained using these files or modified versions. Commercial use requires separate written permission.

> **Fam Deng Fong** (2026). *MiSPEA2 P7.11 for Residential AC Microgrid Sizing*. MATLAB source code, version P7.11. [GitHub, original revision 522f4ea](https://github.com/FMAY24/MiSPEA2-Paper2/tree/522f4ea49647b5dd5523ea7e34041778968aa5b1).

[BibTeX](MiSPEA2.bib) · [Citation File Format](CITATION.cff) · [Licence](LICENSE)

For example, a methods section could read “We used the MiSPEA2 P7.11 MATLAB implementation by Fam Deng Fong (2026) to benchmark the sizing methods.” State any changes you made. Cite the wider study and dependencies separately when applicable.

## Files covered by this licence

| Source file | Role |
|---|---|
| [`MiSPEA2P711.m`](MiSPEA2P711.m) | Search loop, initialisation and evaluation accounting |
| [`p711_source_balanced_seed_bank.m`](p711_source_balanced_seed_bank.m) | Selection of source-balanced equipment designs |
| [`p711_hybrid_schedule.m`](p711_hybrid_schedule.m) | Allocation of genetic, differential evolution and local proposals |
| [`p711_repair_design.m`](p711_repair_design.m) | Repair of ratings under physical equipment constraints |

The archived files first appeared in [MATLAB/Study.zip](https://github.com/FMAY24/MiSPEA2-Paper2/blob/522f4ea49647b5dd5523ea7e34041778968aa5b1/MATLAB/Study.zip) under `workspace/Priority7_11_Converter_And_Feasibility_Correction_2026-09-08/code/`. These copies add four MATLAB comment lines to each file. Removing those lines recovers the original bytes. Compare the originals with the [study inventory](https://github.com/FMAY24/MiSPEA2-Paper2/blob/522f4ea49647b5dd5523ea7e34041778968aa5b1/MATLAB/Study_inventory.csv).

## Reproduction

These four files depend on the study configuration, physical evaluator, variation and selection helpers, MATLAB and [PlatEMO](https://github.com/BIMK/PlatEMO). Follow the [full reproduction instructions](https://github.com/FMAY24/MiSPEA2-Paper2/tree/522f4ea49647b5dd5523ea7e34041778968aa5b1#inspect-the-matlab-study) to run the benchmark. Use one copy of each function on your MATLAB path. For exact file verification use the unchanged archive.

The licence covers only the four named files. The broader study, other authors’ contributions, PlatEMO and other third-party code retain their respective rights and attribution requirements.
