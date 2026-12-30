# MiSPEA2 P7.11 software and third-party notices

## Scope of the licence

Copyright (c) 2026 Fam Deng Fong applies to the original MATLAB source in the four files listed in the [MiSPEA2 Research and Teaching Licence](LICENSE). The [four-file directory](MiSPEA2/) and [source ZIP](MATLAB/MiSPEA2-P711.zip) separate these modules from the rest of the study. Each file adds four attribution comments to its counterpart in the unchanged [study archive](MATLAB/Study.zip).

The licence grants no rights to other source files, research data, figures, supporting documents or third-party software. Those materials retain their respective rights and attribution requirements. Public download does not grant permission to redistribute everything in the archive.

## PlatEMO and SPEA2

Obtain [PlatEMO from BIMK](https://github.com/BIMK/PlatEMO) separately. Follow the [upstream terms and citation instructions](https://github.com/BIMK/PlatEMO#readme). The [dependency map](MATLAB/runtime_dependency_map.csv) lists 34 external files with their paths and checksums. The four MiSPEA2 files depend on the study code and PlatEMO.

The study uses the strength, density and environmental selection mechanisms of SPEA2 by E. Zitzler, M. Laumanns and L. Thiele. The P7.4 study helpers `p74_spea2_fitness.m` and `p74_spea2_environmental_selection.m` follow structures closely related to PlatEMO's SPEA2 fitness and selection routines. Both helpers are outside the four-file licence. Credit the underlying method and PlatEMO separately when using them.

PlatEMO requests citation of Y. Tian, R. Cheng, X. Zhang and Y. Jin, “PlatEMO: A MATLAB Platform for Evolutionary Multi-Objective Optimization [Educational Forum],” *IEEE Computational Intelligence Magazine*, vol. 12, no. 4, pp. 73–87, 2017. [doi:10.1109/MCI.2017.2742868](https://doi.org/10.1109/MCI.2017.2742868).

## MATLAB

MATLAB and its toolboxes are separate MathWorks products. See the [reproduction instructions](README.md#inspect-the-matlab-study) for the historical environment. Use the software under its applicable terms.
