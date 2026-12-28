function decisions = p711_source_balanced_seed_bank(count,cfg,contract)
%P711_SOURCE_BALANCED_SEED_BANK Select diverse, source-balanced seed designs.
% Copyright (c) 2026 Fam Deng Fong. MiSPEA2 P7.11.
% Non-commercial research and teaching only under the accompanying LICENSE.
% Retain this notice. Cite Fam Deng Fong in public results using this code.
% Citation and terms: https://github.com/FMAY24/MiSPEA2-Paper2/tree/main/MiSPEA2
arguments
    count (1,1) double {mustBeInteger,mustBeNonnegative}
    cfg (1,1) struct = p711_config()
    contract (1,1) struct = p711_load_contract(cfg)
end

if count==0
    decisions = zeros(0,4);
    return
end
seedTable = contract.Seeds;
assert(count<=height(seedTable),"P711:SeedCount", ...
    "Requested seeds exceed the frozen candidate bank.");
normalized = seedTable{:,{'PV_DC_kWp','Inverter_AC_kW', ...
    'BESS_UsableEnergy_kWh','BESS_ContinuousPower_kW'}}./cfg.Upper;
pvSources = unique(seedTable.PVSourceCode,'stable');
bessSources = unique(seedTable.BESSSourceCode,'stable');
[~,pvIndex] = ismember(seedTable.PVSourceCode,pvSources);
[~,bessIndex] = ismember(seedTable.BESSSourceCode,bessSources);
pvCount = zeros(numel(pvSources),1);
bessCount = zeros(numel(bessSources),1);
available = true(height(seedTable),1);
selected = zeros(count,1);
selected(1) = 1;
available(1) = false;
pvCount(pvIndex(1)) = 1;
bessCount(bessIndex(1)) = 1;
for selectionIndex = 2:count
    candidates = find(available);
    minimumDistance = inf(numel(candidates),1);
    for selectedIndex = 1:selectionIndex-1
        delta = normalized(candidates,:)-normalized(selected(selectedIndex),:);
        minimumDistance = min(minimumDistance,sqrt(sum(delta.^2,2)));
    end
    sourceBonus = 0.20./(1+pvCount(pvIndex(candidates)))+ ...
        0.20./(1+bessCount(bessIndex(candidates)));
    [~,bestIndex] = max(minimumDistance+sourceBonus);
    chosen = candidates(bestIndex);
    selected(selectionIndex) = chosen;
    available(chosen) = false;
    pvCount(pvIndex(chosen)) = pvCount(pvIndex(chosen))+1;
    bessCount(bessIndex(chosen)) = bessCount(bessIndex(chosen))+1;
end
decisions = seedTable{selected,{'PV_DC_kWp','Inverter_AC_kW', ...
    'BESS_UsableEnergy_kWh','BESS_ContinuousPower_kW'}};
end
