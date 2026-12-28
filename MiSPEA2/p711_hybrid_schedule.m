function schedule = p711_hybrid_schedule(feBefore,maxFE,populationSize,parameters)
%P711_HYBRID_SCHEDULE Allocate the exact offspring remainder by cycle.
% Copyright (c) 2026 Fam Deng Fong. MiSPEA2 P7.11.
% Non-commercial research and teaching only under the accompanying LICENSE.
% Retain this notice. Cite Fam Deng Fong in public results using this code.
% Citation and terms: https://github.com/FMAY24/MiSPEA2-Paper2/tree/main/MiSPEA2
arguments
    feBefore (1,1) double {mustBeInteger,mustBeNonnegative}
    maxFE (1,1) double {mustBeInteger,mustBePositive}
    populationSize (1,1) double {mustBeInteger,mustBePositive}
    parameters (1,1) struct
end

remaining = min(populationSize,maxFE-feBefore);
assert(remaining>0,"P711:NoEvaluationRemainder", ...
    "Hybrid allocation was requested after the FE budget was exhausted.");
totalCycles = ceil(max(0,maxFE-populationSize)/populationSize);
cycleIndex = floor((feBefore-populationSize)/populationSize)+1;
assert(cycleIndex>=1 && cycleIndex<=totalCycles,"P711:CycleIndex", ...
    "The FE value does not map to a valid offspring cycle.");
if totalCycles==1
    cycleProgress = 1;
else
    cycleProgress = (cycleIndex-1)/(totalCycles-1);
end
deFraction = parameters.DEMixStart+ ...
    (parameters.DEMixEnd-parameters.DEMixStart)*cycleProgress;
sigma = parameters.LocalSigmaStart+ ...
    (parameters.LocalSigmaEnd-parameters.LocalSigmaStart)*cycleProgress;
localCount = min(remaining,round(parameters.LocalFraction*remaining));
deCount = min(remaining-localCount, ...
    round(deFraction*(remaining-localCount)));
gaCount = remaining-localCount-deCount;
if mod(gaCount,2)==1
    assert(gaCount>=1 && deCount<remaining-localCount,"P711:EvenGAAllocation", ...
        "The GA branch cannot be made even within the exact FE remainder.");
    gaCount = gaCount-1;
    deCount = deCount+1;
end
assert(gaCount+deCount+localCount==remaining && mod(gaCount,2)==0, ...
    "P711:ExactAllocation","Hybrid allocation does not equal the FE remainder.");
schedule = struct('FEBefore',feBefore,'Remainder',remaining, ...
    'CycleIndex',cycleIndex,'TotalCycles',totalCycles, ...
    'CycleProgress',cycleProgress,'DETargetFraction',deFraction, ...
    'LocalSigma',sigma,'GACount',gaCount,'DECount',deCount, ...
    'LocalCount',localCount);
end
