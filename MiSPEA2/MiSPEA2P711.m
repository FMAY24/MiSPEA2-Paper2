classdef MiSPEA2P711 < ALGORITHM
    %MISPEA2P711 Source-balanced SPEA2 with scheduled GA-DE-local variation.
    % Copyright (c) 2026 Fam Deng Fong. MiSPEA2 P7.11.
    % Non-commercial research and teaching only under the accompanying LICENSE.
    % Retain this notice. Cite Fam Deng Fong in public results using this code.
    % Citation and terms: https://github.com/FMAY24/MiSPEA2-Paper2/tree/main/MiSPEA2
    properties (SetAccess = private)
        InitializationTrace = table()
        CycleTrace = table()
    end
    methods
        function main(algorithm,problem)
            cfg = p711_config();
            contract = p711_load_contract(cfg);
            parameters = cfg.Improved;
            lower = reshape(problem.lower,1,problem.D);
            upper = reshape(problem.upper,1,problem.D);
            sourceCount = round(parameters.SeedFraction*problem.N);
            randomCount = problem.N-sourceCount;
            sourceDecisions = p711_source_balanced_seed_bank( ...
                sourceCount,cfg,contract);
            randomDecisions = lower+rand(randomCount,problem.D).*(upper-lower);
            population = problem.Evaluation([sourceDecisions;randomDecisions]);
            fitness = p74_spea2_fitness(population.objs);
            algorithm.InitializationTrace = table(sourceCount,randomCount, ...
                problem.FE,length(population), ...
                'VariableNames',{'SourceCount','RandomCount','InitialFE', ...
                'InitialPopulationCount'});
            while algorithm.NotTerminated(population)
                schedule = p711_hybrid_schedule(problem.FE,problem.maxFE, ...
                    problem.N,parameters);
                trial = zeros(schedule.Remainder,problem.D);
                nextRow = 1;
                if schedule.GACount>0
                    mating = TournamentSelection(2,schedule.GACount,fitness);
                    rows = nextRow:nextRow+schedule.GACount-1;
                    trial(rows,:) = OperatorGA(problem,population(mating).decs);
                    nextRow = rows(end)+1;
                end
                if schedule.DECount>0
                    mating = TournamentSelection(2,max(schedule.DECount,3),fitness);
                    state = struct('GAMix',0,'DifferentialWeight', ...
                        parameters.DifferentialWeight, ...
                        'CrossoverRate',parameters.CrossoverRate);
                    rows = nextRow:nextRow+schedule.DECount-1;
                    trial(rows,:) = p74_mixed_variation(population(mating).decs, ...
                        lower,upper,schedule.DECount,state);
                    nextRow = rows(end)+1;
                end
                if schedule.LocalCount>0
                    rows = nextRow:nextRow+schedule.LocalCount-1;
                    trial(rows,:) = p74_local_proposals(population.decs, ...
                        population.objs,lower,upper,schedule.LocalCount, ...
                        schedule.LocalSigma);
                end
                assert(size(trial,1)==schedule.Remainder,"P711:ExactFE", ...
                    "MiSPEA2 did not generate the exact FE remainder.");
                parentCount = length(population);
                offspring = problem.Evaluation(trial);
                combinedCount = length([population,offspring]);
                [population,fitness] = p74_spea2_environmental_selection( ...
                    [population,offspring],problem.N);
                traceRow = table(schedule.CycleIndex,schedule.FEBefore,problem.FE, ...
                    parentCount,length(offspring),combinedCount,length(population), ...
                    schedule.GACount,schedule.DECount,schedule.LocalCount, ...
                    schedule.DETargetFraction,schedule.LocalSigma,true, ...
                    'VariableNames',{'Cycle','FEBefore','FEAfter','ParentCount', ...
                    'OffspringCount','CombinedCount','RetainedCount','GACount', ...
                    'DECount','LocalCount','DETargetFraction','LocalSigma', ...
                    'ParentArchiveRetained'});
                algorithm.CycleTrace = [algorithm.CycleTrace;traceRow];
            end
        end
    end
end
