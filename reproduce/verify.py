"""Verify the finite-budget P7.11 results, independent of MATLAB (Python 3.10+, standard library)."""
import csv
import hashlib
import itertools
import json
import math
import statistics
from collections import defaultdict
from pathlib import Path
from statistics import median

if not __debug__:
    raise RuntimeError('Run this verification script with assertions enabled.')
base=Path(__file__).resolve().parent
source=base/'inputs'
out=base/'results'
out.mkdir(exist_ok=True)
def rows(stem):
    with (source/(stem+'.csv')).open(encoding='utf-8-sig',newline='')as f:
        return list(csv.DictReader(f))
def write(stem,data):
    with (out/(stem+'.csv')).open('w',encoding='utf-8',newline='')as f:
        wr=csv.DictWriter(f,fieldnames=data[0].keys(),lineterminator='\n')
        wr.writeheader()
        wr.writerows(data)
def kmap(data,*keys):
    obj={tuple(r[k]for k in keys):r for r in data}
    assert len(obj)==len(data)
    return obj
def runs(name):
    records=rows(name)
    result={r['RunID']:r for r in records}
    assert len(result)==len(records)==540,name
    return result
def close(a,b,tol=1e-10):
    assert abs(float(a)-float(b))<tol,(a,b,tol)
def group(t):return t.split('_')[0]
def ranks(values):
    """Average ranks and sum of t^3−t over tie groups."""
    ordered=sorted(range(len(values)),key=lambda i:values[i])
    result=[0.]*len(values)
    ties=0
    for _,parts in itertools.groupby(enumerate(ordered,1),key=lambda iv:values[iv[1]]):
        part=list(parts)
        ties+=len(part)**3-len(part)
        for _,i in part: result[i]=(part[0][0]+part[-1][0])*.5
    return result,ties
def friedman(matrix):
    """Asymptotic upper-tail probability, six treatments (five df)."""
    n=len(matrix)
    totals=[0.]*6
    tie=0
    for line in matrix:
        assert len(line)==6
        rr,t=ranks(line)
        totals=[x+y for x,y in zip(totals,rr)]
        tie+=t
    chi=(12*sum(t*t for t in totals)/(n*6*7)-21*n)/(1-tie/(n*210))
    a=chi/2
    upper=math.erfc(math.sqrt(a))+math.exp(-a)*math.sqrt(a/math.pi)*(2+4*a/3)
    return chi,upper
def signed(diffs):
    """Two-sided paired signed-rank test, tie-aware normal approximation without continuity shift."""
    dz=[x for x in diffs if x!=0]
    if not dz:return 0.,0.,0.,1.,0.,0.,0
    weights,_=ranks(list(map(abs,dz)))
    wp=sum(w for x,w in zip(dz,weights)if x>0)
    wm=sum(weights)-wp
    z=(wp-wm)/math.sqrt(sum(w*w for w in weights))
    return wp,wm,z,math.erfc(abs(z)/math.sqrt(2)),(wp-wm)/(wp+wm),median(dz),len(dz)
def holm(p):
    idx=sorted(range(len(p)),key=p.__getitem__)
    values=[None]*len(p)
    prev=0.
    for i,j in enumerate(idx):
        prev=max(prev,min(1.,(len(p)-i)*p[j]))
        values[j]=prev
    return values
def indicators(cloud,elsewhere,ideal,ref):
    """Both coordinates are minimised. SSR enters as a negative fraction."""
    sx,sy=ref[0]-ideal[0],ref[1]-ideal[1]
    area=0.
    last=ref[1]
    for x,y in sorted(cloud):
        if x<ref[0] and y<last:
            area+=(ref[0]-x)*(last-y)
            last=y
    nearest=[]
    last=math.inf
    # Sorted sweep collapses duplicates and drops dominated observations.
    for x,y in sorted(elsewhere):
        if y>=last:continue
        last=y
        nearest.append(min(math.hypot(max(0,a-x)/sx,max(0,b-y)/sy)for a,b in cloud))
    return area/(sx*sy),sum(nearest)/len(nearest),len(nearest)
def qstats(seq):
    # At n = 30 the MATLAB plotting positions (i−0.5)/n assign .25 and .75 to ranks 8 and 23.
    assert len(seq)==30
    a=sorted(seq)
    return a[7],median(a),a[22]

def run():
    entries=(base/'SHA256SUMS.txt').read_text(encoding='utf-8').splitlines()
    for e in entries:
        digest,relative=e.split('  ',1)
        assert hashlib.sha256((base/relative).read_bytes()).hexdigest()==digest,relative
    production=rows('production_hashes')
    assert len(production)==596 and all(q['Registered_SHA256']==q['Read_SHA256'] for q in production)
    gates=rows('validation')
    assert len(gates)==33 and all(q['Passed']=='1' and q['Failed']==q['Incomplete']=='0' for q in gates)
    validation_note=(source/'validation_note.md').read_text(encoding='utf-8-sig')
    assert validation_note.count('| 12 | 0 | 0 | 0 |')==3
    settings={q['Field']:q['Value'] for q in rows('protocol')}
    assert settings['ProductionContractID']=='P7_11_CORRECTED_CONFIRMATORY_540_V1'
    tariffs=settings['Scenarios'].split('|')
    methods=settings['Algorithms'].split('|')
    names=dict(zip(methods,['NSGA-II','PESA-II','MOPSO','SPEA2','MiSPEA2','Seeded-SPEA2']))
    parent,mi,seeded=methods[3:]
    assert (parent,mi,seeded)==('SPEA2','MiSPEA2P711','SeededSPEA2P711')
    seeds=list(range(75201,75231))
    met=['NormalizedHV','LOO_IGDPlus','Runtime_s']
    ledger=runs('ledger')
    observed=runs('scores')
    checks=runs('checks')
    checkpoint=defaultdict(dict)
    data=defaultdict(list)
    for q in rows('fronts'):data[q['RunID']].append(q)
    for q in rows('checkpoints'):
        fe=int(q['FunctionEvaluations'])
        assert fe not in checkpoint[q['RunID']]
        checkpoint[q['RunID']][fe]=float(q['NormalizedHV'])
    byid={(r['ScenarioID'],r['AlgorithmID'],int(r['Seed'])):u for u,r in ledger.items()}
    budget=list(range(24,193,24))
    assert set(byid)==set(itertools.product(tariffs,methods,seeds))
    assert set(ledger)==set(data)==set(observed)==set(checks)==set(checkpoint)
    for u,r in ledger.items():
        assert r['Status']=='COMPLETE' and r['PopulationSize']=='24' and r['CompletedFE']==r['MaximumFE']=='192'
        assert r['HourlyStatesPerFE']=='87600' and len(data[u])==int(r['FinalParetoCount'])
        assert sorted(checkpoint[u])==budget
        q=checks[u]
        assert q['EvaluationAuditRows']==q['FeasibleCandidateEvaluations']=='192'
        assert q['SourceInitialCount']==('12' if r['AlgorithmID'] in (mi,seeded) else '0')
        assert int(q['SourceInitialCount'])+int(q['RandomInitialCount'])==24
        for k in 'ExactFE ExactBatchEndpoints EightCheckpoints PhysicalContractPassed EnergyBalancePassed ZeroFeasibleConstraints UnalteredFeasibleObjectives SharedConverterPassed SOCBoundsPassed'.split():
            assert q[k]=='1',(u,k)
        assert float(q['MaximumConstraintViolation'])==int(q['FalselyPenalizedCandidates'])==0
        close(checkpoint[u][192],observed[u]['NormalizedHV'])
        close(r['Runtime_s'],observed[u]['Runtime_s'])
    for t,seed in itertools.product(tariffs,seeds):
        for k in ['InitialRawSHA256','InitialPhysicalSHA256']:
            for subset in [methods[:4],methods[4:]]:
                assert len({ledger[byid[t,a,seed]][k] for a in subset})==1
    assert sum(map(len,data.values()))==12801
    check={'release':settings['ProductionContractID'],'matched_seed_blocks':90,'runs':len(ledger),
           'evaluations':sum(int(q['FeasibleCandidateEvaluations'])for q in checks.values()),
           'false_penalties':0,'final_points':sum(map(len,data.values())),'checkpoints':sum(map(len,checkpoint.values())),
           'recorded_gate_passes':len(gates),'recorded_fast_vs_full_cases':36,
           'archived_hash_matches_at_extraction':len(production)}
    for k in ['MaximumEnergyResidual_kW','MaximumConverterViolation_kW','MaximumSOCViolation_kWh']:
        check[k]=max(float(q[k]) for q in checks.values())
    assert check['MaximumEnergyResidual_kW']<1e-8 and check['MaximumConverterViolation_kW']<1e-10 and check['MaximumSOCViolation_kWh']<1e-10
    hourly=rows('hourly')
    assert len(hourly)==8760
    demand=math.fsum(float(q['Load_kW'])for q in hourly)
    pvref=math.fsum(float(q['PVAvailable_kW'])for q in hourly)
    close(demand,6858.349996,1e-8)
    close(pvref,11498.7511854,1e-8)
    check.update(Annual_demand_kWh=demand,Annual_DC_PV_kWh=pvref)
    c=rows('cost_model')
    coef=[float(q[key])*float(q['QuotationScaleQ50']) for q,key in zip([c[0],c[0],c[1],c[1]],
            ['CoefPV_RM_per_kWp','CoefInverter_RM_per_kW','CoefBESSEnergy_RM_per_kWh','CoefBESSPower_RM_per_kW'])]
    check['cost_coefficients']=coef
    values=[]
    replay=kmap(rows('replay'),'ScenarioID','Selection')
    sizes=['PV_DC_kWp','Inverter_AC_kW','BESS_UsableEnergy_kWh','BESS_ContinuousPower_kW']
    def xy(q):return float(q['NPC_adjusted_RM']),-float(q['SSR'])
    def design(q):return list(map(float,[q[k]for k in sizes]))
    allruns=[]
    errors=defaultdict(float)
    representatives=[]
    scale=[]
    summary=[]
    trajectory=[]
    progress=[]
    winners=[]
    pairs=[]
    omnibus=[]
    refs=kmap(rows('summary'),'ScenarioID','AlgorithmID')
    fref=kmap(rows('omnibus'),'ScenarioID','Metric')
    pref=kmap(rows('tests'),'ScenarioID','Metric','AlgorithmAID','AlgorithmBID')
    assert (len(refs),len(fref),len(pref))==(18,9,135)
    for ti,t in enumerate(tariffs,1):
        tag=group(t)
        ids=[u for u in ledger if ledger[u]['ScenarioID']==t]
        cloud={u:list(map(xy,data[u]))for u in ids}
        pool=[q for u in ids for q in data[u]]
        coords=list(zip(*map(xy,pool)))
        lo=list(map(min,coords))
        hi=list(map(max,coords))
        ref=[b+.05*(b-a)for a,b in zip(lo,hi)]
        scale.append(dict(Tariff=tag,Points=len(pool),Min_cost=lo[0],Min_neg_SSR=lo[1],Max_cost=hi[0],Max_neg_SSR=hi[1],
                          Ref_cost=ref[0],Ref_neg_SSR=ref[1]))
        for u in ids:
            point=observed[u]
            for k,value in zip('IdealNPC_adjusted_RM IdealNegativeSSR ReferenceNPC_adjusted_RM ReferenceNegativeSSR'.split(),lo+ref):
                close(point[k],value,1e-8)
            elsewhere={v for other in ids if other!=u for v in cloud[other]}
            hv,igd,m=indicators(cloud[u],elsewhere,lo,ref)
            allruns.append(dict(RunID=u,Tariff=tag,Method=names[ledger[u]['AlgorithmID']],Seed=ledger[u]['Seed'],
                                Final_points=len(cloud[u]),LOO_reference_points=m,HV=hv,IGDplus=igd,Runtime_s=ledger[u]['Runtime_s']))
            for k,x in zip(met,[hv,igd]):
                errors[k]=max(errors[k],abs(float(point[k])-x))
                close(point[k],x)
        def distance(q):
            return sum(((f-a)/(b-a))**2 for f,a,b in zip(xy(q),lo,hi))
        # Use the released first-match selection order. Verify the chosen run and four ratings.
        for sel,func in [('MinimumNPC',lambda q:xy(q)[0]),('NormalisedCompromise',distance),('MaximumSSR',lambda q:xy(q)[1])]:
            q=min(pool,key=func)
            x,y=xy(q)
            u=q['RunID']
            r=replay[t,sel]
            assert u==r['RunID'] and r['Feasible']=='1',(u,r['RunID'],sel)
            for a,b in zip(design(q),map(float,r['PhysicalDecision'][1:-1].split())):close(a,b,1e-10)
            annual=rows('Annual_'+str(ti)+'_'+sel)
            assert [int(a['ProjectYear'])for a in annual]==list(range(1,11))
            close(-y,statistics.mean(float(a['SSR'])for a in annual))
            close(-y,1-sum(float(a['GridImport_kWh'])for a in annual)/(10*demand),1e-8)
            # Rebuild adjusted cost from the frozen cost surface and ten recorded annual bills.
            pv,inv,b,powb=design(q)
            cpi=pv*coef[0]+inv*coef[1]
            cb=b*coef[2]+powb*coef[3]
            om=86*pv/7.08+215*b/5
            discount=1.06/1.02
            bills=maint=replacements=throughput=0.
            for year,line in enumerate(annual,1):
                bills+=float(line['AnnualBill_RM'])/discount**year
                maint+=om/discount**year
                throughput+=float(line['BatteryDischarge_kWh'])
                soh=max(0.,1-.40/13170*5/b*throughput-.01*year) if b else 1.
                close(soh,line['EndSOHBeforeReplacement_pu'])
                # None of the nine released trajectories reaches a nonterminal replacement event.
                assert (year==10 or soh>.60) and float(line['Replacement_RM'])==0
            credit=(cpi*(18200/23700)*15/25 + cb*max(0.,min(1.,(soh-.60)/.40)))/discount**10
            total=cpi+cb+bills+maint+replacements-credit
            errors['NPC_cashflow_RM']=max(errors['NPC_cashflow_RM'],abs(total-x))
            close(total,x,1e-6)
            values.append(dict(Tariff=tag,Selection=sel,RunID=u,Initial_PV_inverter_RM=cpi,Initial_battery_RM=cb,
                               Annual_OM_RM=om,Present_bills_RM=bills,Present_OM_RM=maint,Present_replacements_RM=replacements,
                               Present_terminal_credit_RM=credit,Rebuilt_NPC_adjusted_RM=total,Archive_RM=x,Difference_RM=total-x))
            also=sorted({names[ledger[h['RunID']]['AlgorithmID']]for h in pool if abs(func(h)-func(q))<=1e-12})
            representatives.append(dict(Tariff=tag,Selection=sel,RunID=u,Seed=ledger[u]['Seed'],Method=names[ledger[u]['AlgorithmID']],
                  PV_kWp=design(q)[0],Inverter_kW_AC=design(q)[1],BESS_catalogue_kWh=design(q)[2],BESS_kW_DC=design(q)[3],
                  NPC_adjusted_RM=x,SSR_pct=-100*y,Year1_SSR_pct=100*float(annual[0]['SSR']),Year10_SSR_pct=100*float(annual[-1]['SSR']),
                  Replacement_RM=sum(float(v['Replacement_RM'])for v in annual),Methods_at_selection_value_within_1e_12='|'.join(also),
                  NPC_replay_abs_error_RM=r['NPCAbsoluteError_RM'],SSR_replay_abs_error=r['SSRAbsoluteError']))
        series={}
        for a in methods:
            subset=[byid[t,a,seed]for seed in seeds]
            line=dict(Tariff=tag,Method=names[a])
            for k,mkey,qkey in zip(met,['MedianNormalizedHV','MedianLOO_IGDPlus','MedianRuntime_s'],['HV','IGDPlus','Runtime']):
                series[a,k]=[float(observed[u][k])for u in subset]
                q1,med,q3=qstats(series[a,k])
                for col,value in [(mkey,med),(qkey+'_Q25',q1),(qkey+'_Q75',q3)]:
                    if col.startswith('Runtime_Q'):col+='_s'
                    line[col]=value
                    close(value,refs[t,a][col])
            summary.append(line)
            for fe in budget:
                low,med,high=qstats([checkpoint[u][fe]for u in subset])
                trajectory.append(dict(Tariff=tag,Method=names[a],FE=fe,HV_Q25=low,Median_HV=med,HV_Q75=high))
            change=[checkpoint[u][192]-checkpoint[u][24]for u in subset]
            last=[checkpoint[u][192]-checkpoint[u][168]for u in subset]
            progress.append(dict(Tariff=tag,Method=names[a],Median_paired_gain_24_to_192=median(change),
                                 Median_paired_gain_168_to_192=median(last),Negative_last_changes=sum(k<0 for k in last)))
        for fe in budget:
            q=[v for v in trajectory if v['Tariff']==tag and v['FE']==fe]
            best=max(a['Median_HV']for a in q)
            winners.append(dict(Tariff=tag,FE=fe,Best_median_HV=best,Leading_methods='|'.join(v['Method']for v in q if v['Median_HV']==best)))
        for k in met:
            chi,p=friedman(list(zip(*(series[a,k] for a in methods))))
            close(chi,fref[t,k]['ChiSquare'])
            assert math.isclose(p,float(fref[t,k]['PValue']),rel_tol=1e-9)
            omnibus.append(dict(Tariff=tag,Metric=k,ChiSquare=chi,DF=5,P=p))
            group_pairs=[]
            for a,b in itertools.combinations(methods,2):
                factor=1. if k==met[0]else -1.
                delta=[factor*(x-y) for x,y in zip(series[a,k],series[b,k])]
                wp,wm,z,pr,rb,med,n=signed(delta)
                archived=pref[t,k,a,b]
                for nm,got in [('PValue',pr),('DirectionalRankBiserial',rb),('MedianPreferredDifference',med)]:
                    errors[nm]=max(errors[nm],abs(got-float(archived[nm])))
                    close(got,archived[nm])
                group_pairs.append(dict(Tariff=tag,Metric=k,A=names[a],B=names[b],Pairs=30,Nonzero=n,Wplus=wp,Wminus=wm,
                                        Signed_z=z,P=pr,Effect_A=rb,Median_preferred_nonzero_A=med))
            adjusted=holm([q['P'] for q in group_pairs])
            for (a,b),row,padj in zip(itertools.combinations(methods,2),group_pairs,adjusted):
                expected=pref[t,k,a,b]
                close(padj,expected['HolmAdjustedPValue'])
                errors['Holm']=max(errors['Holm'],abs(padj-float(expected['HolmAdjustedPValue'])))
                assert (padj<.05)==(expected['HolmSignificant']=='1')
                row['P_Holm']=padj
                row['Favoured']=('No significant difference' if padj>=.05 else row['A']if row['Effect_A']>0 else row['B'])
                pairs.append(row)
    check['max_discrepancy_vs_archive']=errors
    check['max_NPC_replay_error_RM']=max(float(q['NPCAbsoluteError_RM'])for q in replay.values())
    check['max_SSR_replay_error']=max(float(q['SSRAbsoluteError'])for q in replay.values())
    assert check['max_NPC_replay_error_RM']<1e-7 and check['max_SSR_replay_error']<1e-11
    for tab in ['dispatch','settlement']:
        records=rows(tab)
        assert len(records)==90 and {(r['ScenarioID'],r['Selection'],int(r['ProjectYear']))for r in records}=={(s,k,y)for s,k in replay for y in range(1,11)}
        worst={k:max(abs(float(r[k]))for r in records)for k in list(records[0])[3:]}
        assert max(worst.values())<1e-8
        check[tab+'_recorded_maxima']=worst
    focal=[]
    tally=[]
    for key,primary,controls,metrics in [('Main',mi,methods[:4],met[:2]),('Added package',mi,[seeded],met[:2]),
            ('Initialisation',seeded,[parent],met[:2]),('Runtime',mi,methods[:4]+[seeded],met[2:])]:
        for rec in pairs:
            if rec['Metric']not in metrics or names[primary]not in (rec['A'],rec['B']):continue
            direction=1 if rec['A']==names[primary] else -1
            control=rec['B']if direction==1 else rec['A']
            if control not in [names[a] for a in controls]:continue
            focal.append(dict(Contrast=key,Tariff=rec['Tariff'],Metric=rec['Metric'],Method=names[primary],Control=control,
                              Median_preferred=direction*rec['Median_preferred_nonzero_A'],Effect=direction*rec['Effect_A'],
                              P=rec['P'],P_Holm=rec['P_Holm'],Favoured=rec['Favoured']))
        for t in [group(x)for x in tariffs]+['All']:
            subset=[q for q in focal if q['Contrast']==key and t in ('All',q['Tariff'])]
            outcomes=[q['Favoured']for q in subset]
            win=outcomes.count(names[primary])
            ns=outcomes.count('No significant difference')
            tally.append(dict(Contrast=key,Tariff=t,Primary=names[primary],Total=len(subset),Primary_wins=win,Other_wins=len(subset)-win-ns,Not_significant=ns))
    check['matched_tests']=[q for q in tally if q['Tariff']=='All']
    assert [(v['Total'],v['Primary_wins'],v['Other_wins'])for v in check['matched_tests']]==[(24,19,0),(6,2,0),(6,1,0),(15,0,3)]
    schedule=[]
    for g in range(7):
        rho=.35-.25*g/6
        sigma=.20-.16*g/6
        local=math.floor(.15*24+.5)
        de=math.floor(rho*(24-local)+.5)
        de+=(24-local-de)%2
        schedule.append(dict(Cycle=g+1,GA=24-local-de,DE=de,Local=local,DE_target=rho,Sigma=sigma,FE_after=24*(g+2)))
    assert [sum(q[k]for q in schedule)for k in ('GA','DE','Local')]==[104,36,28]
    check['range_Friedman_quality_p']=[fn(v['P']for v in omnibus if v['Metric']!=met[2])for fn in (min,max)]
    for key,table in [('recalculated_metrics',allruns),('reference_boxes',scale),('scheduled_proposals',schedule),
                      ('algorithm_summary',summary),('checkpoint_HV',trajectory),('paired_HV_progress',progress),
                      ('checkpoint_leaders',winners),('friedman',omnibus),('all_pairs',pairs),('focal_comparisons',focal),
                      ('tally',tally),('representative_designs',representatives),('cost_reconstruction',values)]:
        write(key,table)
    (out/'verification.json').write_text(json.dumps(check,indent=2,allow_nan=False)+'\n',encoding='utf-8')
    print('PASS. Reconciled 540 runs, 12,801 points, nine designs, nine omnibus and 135 pairwise tests.')
    for q in check['matched_tests']:print(q)
if __name__=='__main__':run()
